#!/bin/bash
# ============================================================
# SCRIPT DE HARDENING - Sistema Operativo Ubuntu/Debian
# Proyecto UTP - Gestión de Almacenamiento y Seguridad
# ============================================================

set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

LOG_FILE="/var/log/hardening_$(date +%Y%m%d_%H%M%S).log"
exec > >(tee -a "$LOG_FILE")
exec 2>&1

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  UTP SECUREUSER - HARDENING SCRIPT${NC}"
echo -e "${GREEN}========================================${NC}"
echo "Fecha: $(date)"
echo "Sistema: $(lsb_release -ds)"
echo "Kernel: $(uname -r)"
echo ""

# 1. ACTUALIZACIÓN DEL SISTEMA
echo -e "${YELLOW}[1/12] Actualizando sistema...${NC}"
apt-get update -y
apt-get upgrade -y
apt-get dist-upgrade -y
apt-get autoremove -y
apt-get autoclean -y
apt-get install -y unattended-upgrades apt-listchanges
# Configurar actualizaciones automáticas de seguridad
cat > /etc/apt/apt.conf.d/50unattended-upgrades << 'EOF'
Unattended-Upgrade::Allowed-Origins {
    "\${distro_id}:\${distro_codename}-security";
};
Unattended-Upgrade::AutoFixInterruptedDpkg "true";
Unattended-Upgrade::MinimalSteps "true";
Unattended-Upgrade::InstallOnShutdown "false";
Unattended-Upgrade::Remove-Unused-Dependencies "true";
Unattended-Upgrade::Remove-New-Unused-Dependencies "true";
Unattended-Upgrade::Automatic-Reboot "false";
EOF
echo -e "${GREEN}✅ Sistema actualizado${NC}\n"

# 2. ELIMINACIÓN DE SERVICIOS INNECESARIOS
echo -e "${YELLOW}[2/12] Eliminando servicios innecesarios...${NC}"
SERVICES_TO_DISABLE=(
    "telnet"
    "ftp"
    "nfs-server"
    "rpcbind"
    " cups"
    "bluetooth"
    "avahi-daemon"
)

for service in "\${SERVICES_TO_DISABLE[@]}"; do
    if systemctl is-active --quiet "$service" 2>/dev/null; then
        systemctl stop "$service" 2>/dev/null || true
        systemctl disable "$service" 2>/dev/null || true
        echo -e "${GREEN}  - $service deshabilitado${NC}"
    fi
done

# Eliminar paquetes innecesarios
apt-get remove -y telnet ftp nfs-common rpcbind cups bluetooth 2>/dev/null || true
apt-get autoremove -y
echo -e "${GREEN}✅ Servicios innecesarios eliminados${NC}\n"

# 3. DESHABILITAR CUENTAS NO UTILIZADAS
echo -e "${YELLOW}[3/12] Deshabilitando cuentas no utilizadas...${NC}"
UNUSED_USERS=("guest" "games" "www-data" "backup" "list" "irc" "gnats")

for user in "\${UNUSED_USERS[@]}"; do
    if id "$user" &>/dev/null; then
        usermod -s /usr/sbin/nologin "$user" 2>/dev/null || true
        usermod -L "$user" 2>/dev/null || true
        echo -e "${GREEN}  - $user deshabilitado${NC}"
    fi
done

# Bloquear cuenta root para login directo (solo sudo)
passwd -l root 2>/dev/null || true
echo -e "${GREEN}✅ Cuentas innecesarias deshabilitadas${NC}\n"

# 4. CONFIGURACIÓN DE POLÍTICAS DE CONTRASEÑAS
echo -e "${YELLOW}[4/12] Configurando políticas de contraseñas...${NC}"
apt-get install -y libpam-pwquality

# Configurar pwquality
cat > /etc/security/pwquality.conf << 'EOF'
minlen = 12
minclass = 4
maxrepeat = 2
ucredit = -1
lcredit = -1
dcredit = -1
ocredit = -1
difok = 5
dictcheck = 1
usercheck = 1
enforcing = 1
EOF

# Configurar PAM para login
cat > /etc/pam.d/common-password << 'EOF'
password requisite pam_pwquality.so retry=3
password [success=1 default=ignore] pam_unix.so obscure use_authtok try_first_pass sha512 minlen=12 remember=12
password requisite pam_deny.so
password required pam_permit.so
EOF

# Configurar expiración de contraseñas
chage --mindays 1 --maxdays 90 --warndays 7 root 2>/dev/null || true
cat > /etc/login.defs << 'EOF'
PASS_MAX_DAYS 90
PASS_MIN_DAYS 1
PASS_MIN_LEN 12
PASS_WARN_AGE 7
EOF
echo -e "${GREEN}✅ Políticas de contraseñas configuradas${NC}\n"

# 5. CONFIGURACIÓN DE PERMISOS
echo -e "${YELLOW}[5/12] Configurando permisos seguros...${NC}"

# Permisos de archivos críticos
chmod 600 /etc/shadow
chmod 600 /etc/gshadow
chmod 644 /etc/passwd
chmod 644 /etc/group
chmod 700 /root
chmod 750 /home

# Permisos de logs
chmod 640 /var/log/auth.log 2>/dev/null || true
chmod 640 /var/log/syslog 2>/dev/null || true
chmod 640 /var/log/kern.log 2>/dev/null || true

# Umask restrictivo
echo "umask 027" >> /etc/profile
echo "umask 027" >> /etc/bash.bashrc
echo -e "${GREEN}✅ Permisos configurados${NC}\n"

# 6. REGISTRO DE EVENTOS (AUDIT)
echo -e "${YELLOW}[6/12] Configurando registro de eventos...${NC}"
apt-get install -y auditd audispd-plugins

# Configurar reglas de auditoría
cat > /etc/audit/rules.d/utp-security.rules << 'EOF'
# Monitorear archivos de autenticación
-w /etc/passwd -p wa -k identity_changes
-w /etc/group -p wa -k identity_changes
-w /etc/shadow -p wa -k identity_changes
-w /etc/gshadow -p wa -k identity_changes

# Monitorear logs de autenticación
-w /var/log/auth.log -p wa -k auth_logs
-w /var/log/wtmp -p wa -k auth_logs
-w /var/log/btmp -p wa -k auth_logs

# Monitorear cambios de permisos
-a always,exit -F arch=b64 -S chmod -S fchmod -S fchmodat -k permission_changes
-a always,exit -F arch=b32 -S chmod -S fchmod -S fchmodat -k permission_changes

# Monitorear ejecución de comandos privilegiados
-a always,exit -F arch=b64 -S setuid -S setgid -S setreuid -S setregid -k privilege_escalation

# Monitorear conexiones de red
-a always,exit -F arch=b64 -S connect -S accept -S bind -k network_connections
EOF

# Reiniciar auditd
systemctl restart auditd
systemctl enable auditd
echo -e "${GREEN}✅ Registro de eventos configurado${NC}\n"

# 7. SINCRONIZACIÓN DE FECHA Y HORA (NTP)
echo -e "${YELLOW}[7/12] Configurando sincronización NTP...${NC}"
apt-get install -y chrony

cat > /etc/chrony/chrony.conf << 'EOF'
pool time.google.com iburst
pool pool.ntp.org iburst

# Permitir solo localhost
allow 127.0.0.1

# Logs
track
log tracking measurements statistics
EOF

systemctl restart chrony
systemctl enable chrony
chronyc tracking
echo -e "${GREEN}✅ NTP configurado${NC}\n"

# 8. PROTECCIÓN DEL ACCESO FÍSICO
echo -e "${YELLOW}[8/12] Configurando protección física...${NC}"

# Configurar GRUB con contraseña (requiere interacción manual)
echo -e "${YELLOW}  NOTA: Configurar contraseña de GRUB manualmente:${NC}"
echo -e "${YELLOW}  1. grub-mkpasswd-pbkdf2${NC}"
echo -e "${YELLOW}  2. Editar /etc/grub.d/40_custom${NC}"
echo -e "${YELLOW}  3. update-grub${NC}"

# Bloquear consolas TTY sin autenticación
for i in {2..6}; do
    systemctl disable getty@tty$i 2>/dev/null || true
    systemctl mask getty@tty$i 2>/dev/null || true
done

# Configurar timeout de pantalla
cat > /etc/profile.d/timeout.sh << 'EOF'
TMOUT=300
readonly TMOUT
export TMOUT
EOF

# Bloquear USB (opcional - descomentar si es necesario)
# cat > /etc/modprobe.d/usb-block.conf << 'EOF'
# install usb-storage /bin/true
# blacklist usb-storage
# EOF
echo -e "${GREEN}✅ Protección física configurada${NC}\n"

# 9. CONFIGURACIÓN DE FIREWALL
echo -e "${YELLOW}[9/12] Configurando firewall...${NC}"
apt-get install -y ufw

ufw --force reset
ufw default deny incoming
ufw default allow outgoing

# Permitir solo servicios necesarios
ufw allow 22/tcp comment 'SSH'
ufw allow 80/tcp comment 'HTTP'
ufw allow 443/tcp comment 'HTTPS'

# Denegar explícitamente otros servicios
ufw deny 21/tcp comment 'FTP blocked'
ufw deny 23/tcp comment 'Telnet blocked'
ufw deny 25/tcp comment 'SMTP blocked'
ufw deny 110/tcp comment 'POP3 blocked'
ufw deny 143/tcp comment 'IMAP blocked'
ufw deny 3306/tcp comment 'MySQL blocked'
ufw deny 5432/tcp comment 'PostgreSQL default blocked'

ufw --force enable
ufw status verbose
echo -e "${GREEN}✅ Firewall configurado${NC}\n"

# 10. CONFIGURACIÓN DE SSH SEGURO
echo -e "${YELLOW}[10/12] Configurando SSH seguro...${NC}"
cat > /etc/ssh/sshd_config.d/utp-hardening.conf << 'EOF'
# Deshabilitar login root
PermitRootLogin no

# Solo autenticación por clave
PasswordAuthentication no
PubkeyAuthentication yes

# Puerto no estándar (opcional)
# Port 2222

# Protocolo solo versión 2
Protocol 2

# Límites de intentos
MaxAuthTries 3
MaxSessions 2
LoginGraceTime 30

# Timeout de inactividad
ClientAliveInterval 300
ClientAliveCountMax 2

# Solo usuarios específicos
AllowUsers tu-usuario-admin

# Deshabilitar forwarding
X11Forwarding no
AllowTcpForwarding no
PermitTunnel no
EOF

systemctl restart sshd
echo -e "${GREEN}✅ SSH configurado${NC}\n"

# 11. CONFIGURACIÓN DE KERNEL (SYSCTL)
echo -e "${YELLOW}[11/12] Configurando parámetros de kernel...${NC}"
cat > /etc/sysctl.d/99-security.conf << 'EOF'
# Deshabilitar IP forwarding
net.ipv4.ip_forward = 0
net.ipv6.conf.all.forwarding = 0

# Protección contra SYN floods
net.ipv4.tcp_syncookies = 1
net.ipv4.tcp_max_syn_backlog = 2048
net.ipv4.tcp_synack_retries = 2
net.ipv4.tcp_syn_retries = 5

# Ignorar pings broadcast
net.ipv4.icmp_echo_ignore_broadcasts = 1
net.ipv4.icmp_ignore_bogus_error_responses = 1

# Protección contra source routing
net.ipv4.conf.all.accept_source_route = 0
net.ipv6.conf.all.accept_source_route = 0

# No aceptar redirecciones ICMP
net.ipv4.conf.all.accept_redirects = 0
net.ipv4.conf.all.secure_redirects = 0
net.ipv6.conf.all.accept_redirects = 0

# Protección contra martian packets
net.ipv4.conf.all.log_martians = 1

# Randomizar memory layout (ASLR)
kernel.randomize_va_space = 2

# Restringir dmesg
kernel.dmesg_restrict = 1

# Restringir ptrace
kernel.yama.ptrace_scope = 1

# Protección contra buffer overflows
kernel.exec-shield = 1
EOF

sysctl --system
echo -e "${GREEN}✅ Kernel configurado${NC}\n"

# 12. VERIFICACIÓN FINAL
echo -e "${YELLOW}[12/12] Verificación final...${NC}"
echo ""
echo "=== RESUMEN DE HARDENING ==="
echo ""
echo "Actualizaciones automáticas: $(systemctl is-active unattended-upgrades 2>/dev/null || echo 'N/A')"
echo "Firewall: $(ufw status | head -1)"
echo "SSH: $(systemctl is-active ssh 2>/dev/null || echo 'N/A')"
echo "Audit: $(systemctl is-active auditd 2>/dev/null || echo 'N/A')"
echo "NTP: $(systemctl is-active chrony 2>/dev/null || echo 'N/A')"
echo ""
echo "Usuarios activos: $(awk -F: '$3 >= 1000 && $3 < 65534 {print $1}' /etc/passwd | tr '\n' ', ')"
echo ""
echo "Puertos abiertos:"
ss -tlnp | grep LISTEN
echo ""
echo "Permisos críticos:"
ls -la /etc/shadow /etc/passwd /var/log/auth.log 2>/dev/null || true
echo ""

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  HARDENING COMPLETADO EXITOSAMENTE${NC}"
echo -e "${GREEN}========================================${NC}"
echo "Log guardado en: $LOG_FILE"
echo ""
echo -e "${YELLOW}RECOMENDACIONES:${NC}"
echo -e "${YELLOW}1. Reiniciar el sistema para aplicar todos los cambios${NC}"
echo -e "${YELLOW}2. Verificar conectividad SSH antes de cerrar sesión${NC}"
echo -e "${YELLOW}3. Configurar backup automático de configuraciones${NC}"
echo -e "${YELLOW}4. Programar revisiones mensuales de seguridad${NC}"
echo ""
