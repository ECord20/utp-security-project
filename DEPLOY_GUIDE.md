# 🚀 GUÍA DE DESPLIEGUE - UTP SecureUser
## Proyecto de Gestión de Almacenamiento y Seguridad

---

## 1. PREPARACIÓN DEL ENTORNO

### 1.1 Crear cuenta en Supabase (Base de Datos)
1. Ir a https://supabase.com y crear cuenta gratuita
2. Crear nuevo proyecto → nombre: `utp-security-db`
3. Guardar la contraseña del proyecto (la necesitarás)
4. En **Settings > Database**, copiar:
   - Host: `db.xxxxx.supabase.co`
   - Puerto: `5432`
   - Database: `postgres`
   - User: `postgres` (para setup inicial)

### 1.2 Crear cuenta en Render (Hosting)
1. Ir a https://render.com e iniciar sesión con GitHub
2. Crear **New Web Service**
3. Conectar repositorio de GitHub o subir manualmente

---

## 2. CONFIGURACIÓN DE LA BASE DE DATOS

### 2.1 Ejecutar el esquema SQL
```bash
# Conectar a Supabase usando psql o la consola SQL del dashboard
psql -h db.xxxxx.supabase.co -p 5432 -U postgres -d postgres -f database/schema.sql
```

O usar la consola SQL de Supabase Dashboard → SQL Editor → New Query → pegar contenido de `schema.sql`

### 2.2 Crear usuario de aplicación (PRINCIPIO DE MÍNIMO PRIVILEGIO)
```sql
-- Ejecutar como superusuario (postgres)
CREATE USER app_user WITH PASSWORD 'TuContraseñaSegura123!';

-- Solo permisos necesarios
GRANT CONNECT ON DATABASE postgres TO app_user;
GRANT USAGE ON SCHEMA public TO app_user;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app_user;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO app_user;

-- Logs solo lectura
REVOKE ALL ON TABLE audit_logs FROM app_user;
GRANT SELECT ON TABLE audit_logs TO app_user;

-- Revocar permisos peligrosos
REVOKE CREATE ON SCHEMA public FROM app_user;
```

### 2.3 Cambiar puerto de PostgreSQL (en VPS propio)
```bash
# Si usas VPS propio, editar postgresql.conf
sudo nano /etc/postgresql/15/main/postgresql.conf
# Cambiar: port = 5432 → port = 5433
sudo systemctl restart postgresql
```
> En Supabase el puerto ya está protegido por la infraestructura cloud.

### 2.4 Generar datos de prueba (200+ usuarios)
```bash
pip install faker bcrypt psycopg2-binary
python scripts/generate_data.py
```
O importar `database/seed_data.sql` directamente en Supabase SQL Editor.

---

## 3. CONFIGURACIÓN DE SEGURIDAD DEL SERVIDOR DB

### 3.1 Cambiar nombre de usuario administrador
```sql
-- Crear nuevo superusuario y eliminar/renombrar postgres
CREATE USER dbadmin WITH SUPERUSER PASSWORD 'NuevaPassSegura!2024';
ALTER USER postgres RENAME TO postgres_disabled;
ALTER USER postgres_disabled WITH PASSWORD 'DISABLED_' || NOW();
```

### 3.2 Eliminar usuarios innecesarios
```sql
-- Listar usuarios
SELECT usename FROM pg_user;

-- Eliminar usuarios no necesarios
DROP USER IF EXISTS guest;
DROP USER IF EXISTS test_user;
```

### 3.3 Restringir acceso remoto
```bash
# En pg_hba.conf (solo VPS propio)
sudo nano /etc/postgresql/15/main/pg_hba.conf

# Solo permitir IPs específicas:
host    all    app_user    0.0.0.0/0    scram-sha-256
# Cambiar a:
host    all    app_user    TU_IP_RENDER/32    scram-sha-256
```
> En Supabase: Settings > Database > IPv4 → agregar IP de Render.

### 3.4 Contraseñas robustas
- Mínimo 16 caracteres
- Mayúsculas, minúsculas, números, símbolos
- Cambiar cada 90 días
- Usar gestor de contraseñas

---

## 4. DESPLIEGUE EN RENDER

### 4.1 Variables de entorno (Dashboard → Environment)
```
SECRET_KEY=genera-con-openssl-rand-base64-32
DB_HOST=db.xxxxx.supabase.co
DB_NAME=postgres
DB_USER=app_user
DB_PASSWORD=TuContraseñaSegura123!
DB_PORT=5432
UPLOAD_FOLDER=/tmp/secure_uploads
JWT_EXPIRATION_HOURS=24
```

### 4.2 Build Command
```bash
pip install -r requirements.txt
```

### 4.3 Start Command
```bash
gunicorn -w 4 -b 0.0.0.0:$PORT app:app
```

### 4.4 Auto-Deploy
- Activar "Auto-Deploy" para actualizaciones automáticas desde GitHub

---

## 5. VERIFICACIÓN POST-DESPLIEGUE

### 5.1 Health Check
```bash
curl https://tu-app.onrender.com/api/health
```
Debe responder:
```json
{
  "status": "ok",
  "timestamp": "2024-...",
  "version": "1.0.0",
  "secure": true
}
```

### 5.2 Verificar headers de seguridad
```bash
curl -I https://tu-app.onrender.com/api/health
```
Debe incluir:
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Strict-Transport-Security: max-age=31536000`
- `Content-Security-Policy: ...`

### 5.3 Probar desde móvil
1. Abrir navegador del teléfono
2. Ir a `https://tu-app.onrender.com`
3. Registrar usuario de prueba
4. Verificar login y visualización de usuarios

---

## 6. CONFIGURACIÓN DE FIREWALL

### 6.1 En VPS (UFW - Ubuntu)
```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw allow 5433/tcp  # PostgreSQL (puerto cambiado)
sudo ufw enable
sudo ufw status verbose
```

### 6.2 En Render (Cloud Firewall)
- Render maneja firewall automáticamente
- Solo puertos 80/443 expuestos públicamente
- Puerto interno 5000/10000 no expuesto

### 6.3 En Supabase (Network Restrictions)
- Dashboard → Settings → Database → IPv4
- Agregar IP de Render
- Deshabilitar "Allow public access" si es posible

---

## 7. HARDENING DEL SISTEMA OPERATIVO

### 7.1 Actualización del sistema
```bash
sudo apt update && sudo apt upgrade -y
sudo apt autoremove -y
sudo apt autoclean
```

### 7.2 Eliminar servicios innecesarios
```bash
sudo systemctl disable telnet
sudo systemctl disable ftp
sudo apt remove telnet ftp -y
sudo systemctl list-units --type=service --state=running
```

### 7.3 Deshabilitar cuentas no utilizadas
```bash
sudo passwd -l guest
sudo usermod -s /usr/sbin/nologin games
sudo usermod -s /usr/sbin/nologin www-data
```

### 7.4 Políticas de contraseñas
```bash
sudo apt install libpam-pwquality
sudo nano /etc/security/pwquality.conf

# Configurar:
minlen = 12
minclass = 4
maxrepeat = 2
ucredit = -1
lcredit = -1
dcredit = -1
ocredit = -1
```

### 7.5 Configuración de permisos
```bash
# Permisos de archivos de configuración
sudo chmod 600 /etc/postgresql/15/main/pg_hba.conf
sudo chmod 600 /etc/postgresql/15/main/postgresql.conf
sudo chown postgres:postgres /etc/postgresql/15/main/*.conf

# Directorio de uploads
chmod 750 /tmp/secure_uploads
chown www-data:www-data /tmp/secure_uploads
```

### 7.6 Registro de eventos (Logs)
```bash
# Habilitar auditd
sudo apt install auditd
sudo auditctl -w /etc/passwd -p wa -k identity_changes
sudo auditctl -w /etc/group -p wa -k identity_changes
sudo auditctl -w /var/log/auth.log -p wa -k auth_logs

# Ver logs
sudo ausearch -k identity_changes
sudo tail -f /var/log/auth.log
```

### 7.7 Sincronización de fecha y hora (NTP)
```bash
sudo timedatectl set-ntp true
sudo apt install chrony
sudo systemctl enable chrony
sudo systemctl start chrony
chronyc tracking
```

### 7.8 Protección del acceso físico
```bash
# Configurar GRUB con contraseña
sudo grub-mkpasswd-pbkdf2
# Editar /etc/grub.d/40_custom y agregar:
# set superusers="admin"
# password_pbkdf2 admin grub.pbkdf2.sha512.10000...

# Bloquear consola
sudo nano /etc/init/tty1.conf
# Agregar: exec /sbin/getty -8 38400 tty1 -o '-p -- \u'
```

---

## 8. CHECKLIST FINAL ✅

| Requisito | Estado | Evidencia |
|-----------|--------|-----------|
| Base de datos con 200+ registros | ⬜ | Captura de tabla users |
| Base de datos normalizada (3NF) | ⬜ | Diagrama ER |
| Claves primarias y foráneas | ⬜ | Schema SQL |
| Restricciones NOT NULL, UNIQUE, CHECK, DEFAULT, FK | ⬜ | Schema SQL |
| Cambio de puerto DB | ⬜ | postgresql.conf |
| Cambio de usuario admin | ⬜ | SQL de usuarios |
| Eliminación de usuarios innecesarios | ⬜ | SQL de usuarios |
| Contraseñas robustas | ⬜ | Política pwquality |
| Acceso remoto restringido | ⬜ | pg_hba.conf / UFW |
| Principio de mínimo privilegio | ⬜ | Permisos app_user |
| Carga segura de imágenes | ⬜ | Código app.py |
| Validación tipo, extensión, tamaño | ⬜ | Código app.py |
| Renombrado automático de archivos | ⬜ | Código app.py |
| Imágenes fuera de directorio público | ⬜ | Config uploads |
| Cifrado de datos sensibles | ⬜ | Código app.py |
| Hash seguro de contraseñas (bcrypt) | ⬜ | Código app.py |
| Protección contra SQL Injection | ⬜ | Consultas preparadas |
| Validación de entrada | ⬜ | Código app.py |
| Fecha de nacimiento + edad calculada | ⬜ | Vista SQL + Frontend |
| Servicio Web con autenticación | ⬜ | API JWT + Frontend |
| Firewall configurado | ⬜ | UFW / Cloud rules |
| Hardening del SO | ⬜ | Script hardening.sh |
| 12 pruebas de vulnerabilidad | ⬜ | Informe PDF |
| Documentación (50% de nota) | ⬜ | Este documento |

---

## 9. COMANDOS ÚTILES

```bash
# Verificar conexión a base de datos
psql -h db.xxxxx.supabase.co -U app_user -d postgres -c "SELECT COUNT(*) FROM users;"

# Ver logs de la aplicación
render logs --tail

# Backup de base de datos
pg_dump -h db.xxxxx.supabase.co -U postgres -d postgres > backup_$(date +%Y%m%d).sql

# Restaurar backup
psql -h db.xxxxx.supabase.co -U postgres -d postgres < backup_20240101.sql
```

---

**Universidad Tecnológica de Panamá**
**Facultad de Ingeniería de Sistemas Computacionales**
**Proyecto Semestral - Gestión de Almacenamiento**
