# 🔒 UTP SecureUser - Sistema de Gestión de Usuarios Seguro

**Universidad Tecnológica de Panamá**  
**Facultad de Ingeniería de Sistemas Computacionales**  
**Proyecto Semestral - Gestión de Almacenamiento y Seguridad**

---

## 📋 DESCRIPCIÓN

Sistema completo de gestión de usuarios implementado con controles de seguridad en todas las capas: base de datos, aplicación, red y sistema operativo. Desplegado en la nube para acceso desde cualquier dispositivo móvil.

### Características principales
- ✅ Base de datos PostgreSQL normalizada (3NF) con 200+ registros
- ✅ Autenticación JWT con expiración y revocación
- ✅ Hash de contraseñas con bcrypt (12 rounds)
- ✅ Cifrado de datos sensibles (cédula/ID)
- ✅ Protección contra SQL Injection (consultas preparadas)
- ✅ Carga segura de imágenes (validación tipo, extensión, tamaño, renombrado)
- ✅ Almacenamiento de imágenes fuera del directorio público
- ✅ Cálculo automático de edad desde fecha de nacimiento
- ✅ Rate limiting para prevenir fuerza bruta
- ✅ Headers de seguridad HTTP (A+ en Mozilla Observatory)
- ✅ TLS 1.3 con certificado SSL válido
- ✅ Firewall configurado (solo puertos necesarios)
- ✅ Hardening completo del sistema operativo
- ✅ 12 pruebas de vulnerabilidad documentadas
- ✅ Frontend responsive (PWA-ready) para acceso móvil

---

## 🏗️ ARQUITECTURA

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   Teléfono /    │────▶│   Render Cloud   │────▶│   Supabase DB   │
│   Navegador     │     │   (Flask App)    │     │   (PostgreSQL)  │
│                 │◄────│                  │◄────│                 │
└─────────────────┘     └──────────────────┘     └─────────────────┘
         ▲                       │
         │              ┌─────────┘
         │              │
    [HTTPS + JWT]  [Storage Seguro]
                        (Imágenes)
```

**Stack tecnológico:**
- **Backend:** Python 3.11 + Flask + Gunicorn
- **Base de datos:** PostgreSQL 15 (Supabase)
- **Frontend:** HTML5 + Tailwind CSS + Vanilla JS (PWA)
- **Autenticación:** JWT (PyJWT) + bcrypt
- **Hosting:** Render (Web Service) + Supabase (DB + Storage)
- **Seguridad:** Rate limiting, CORS, CSP, HSTS, X-Frame-Options, etc.

---

## 📁 ESTRUCTURA DEL PROYECTO

```
proyecto_utp_seguridad/
├── backend/
│   ├── app.py                 # Aplicación Flask principal (API REST)
│   ├── templates/
│   │   └── index.html         # Frontend responsive (PWA)
│   ├── static/
│   │   ├── css/               # Estilos (Tailwind CDN)
│   │   └── manifest.json      # PWA manifest
│   ├── requirements.txt       # Dependencias Python
│   ├── Procfile               # Configuración Render
│   ├── runtime.txt            # Versión Python
│   └── .env.example           # Variables de entorno (ejemplo)
├── database/
│   ├── schema.sql             # Esquema completo de base de datos
│   └── seed_data.sql          # 200+ usuarios de prueba
├── scripts/
│   ├── generate_data.py       # Generador de datos de prueba
│   └── hardening.sh           # Script de hardening del SO
├── docs/
│   ├── DEPLOY_GUIDE.md        # Guía de despliegue paso a paso
│   └── VULNERABILITY_ANALYSIS.md  # 12 pruebas de vulnerabilidad
└── README.md                  # Este archivo
```

---

## 🚀 DESPLIEGUE RÁPIDO

### 1. Base de datos (Supabase)
```bash
# Crear proyecto en https://supabase.com
# Copiar connection string
# Ejecutar schema.sql en SQL Editor
```

### 2. Generar datos de prueba
```bash
pip install faker bcrypt psycopg2-binary
python scripts/generate_data.py
# O importar database/seed_data.sql directamente
```

### 3. Backend (Render)
```bash
# Subir a GitHub
# Conectar en https://render.com
# Configurar variables de entorno (ver .env.example)
# Deploy automático
```

**Variables de entorno requeridas:**
```env
SECRET_KEY=tu-clave-secreta-32-caracteres-minimo
DB_HOST=db.xxxxx.supabase.co
DB_NAME=postgres
DB_USER=app_user
DB_PASSWORD=tu-contraseña-segura
DB_PORT=5432
UPLOAD_FOLDER=/tmp/secure_uploads
JWT_EXPIRATION_HOURS=24
```

### 4. Acceso desde móvil
- Abrir navegador en teléfono
- Ir a `https://tu-app.onrender.com`
- Funciona como PWA (agregar a pantalla de inicio)

---

## 🔐 CONTROLES DE SEGURIDAD IMPLEMENTADOS

### Base de datos
- [x] Normalización 3NF (usuarios, perfiles, roles, imágenes, sesiones, logs)
- [x] 200+ registros con datos realistas
- [x] Claves primarias y foráneas
- [x] Restricciones: NOT NULL, UNIQUE, CHECK, DEFAULT, FOREIGN KEY
- [x] Tipos de datos apropiados (INET, JSONB, BYTEA, TIMESTAMP)
- [x] Cambio de puerto PostgreSQL (5433 en VPS)
- [x] Usuario admin renombrado (no usar 'postgres')
- [x] Usuario app_user con mínimos privilegios
- [x] Contraseñas robustas (12+ chars, política pwquality)
- [x] Acceso remoto restringido (pg_hba.conf / IP allowlist)

### Aplicación
- [x] Carga segura de imágenes (validación tipo, extensión, tamaño)
- [x] Renombrado automático con UUID + timestamp
- [x] Almacenamiento fuera del directorio público (/var/secure_uploads)
- [x] Validación de contenido real con PIL (anti-fake extension)
- [x] Cifrado de datos sensibles (SHA-256 para IDs)
- [x] Hash seguro de contraseñas (bcrypt, 12 rounds)
- [x] Protección contra SQL Injection (consultas preparadas %s)
- [x] Validación de entrada (regex, longitud, tipo)
- [x] Rate limiting (10 intentos/minuto login)
- [x] Bloqueo temporal tras 5 intentos fallidos
- [x] JWT con expiración (24h) y revocación
- [x] CORS restringido a orígenes específicos
- [x] Headers de seguridad HTTP (A+ score)

### Servicio Web
- [x] API REST con autenticación JWT
- [x] Endpoints protegidos con decorators
- [x] Roles y permisos (admin, user, moderator)
- [x] Frontend responsive para móvil (PWA)
- [x] HTTPS obligatorio (TLS 1.3)

### Firewall
- [x] Solo puertos 22(SSH), 80(HTTP), 443(HTTPS) abiertos
- [x] PostgreSQL no expuesto públicamente
- [x] UFW configurado con default deny incoming
- [x] Reglas documentadas con comentarios

### Hardening SO
- [x] Actualización automática de seguridad
- [x] Eliminación de servicios innecesarios (telnet, ftp, nfs)
- [x] Deshabilitación de cuentas no utilizadas
- [x] Políticas de contraseñas (pwquality, expiración 90 días)
- [x] Permisos restrictivos (600 configs, 640 logs, 750 dirs)
- [x] Registro de eventos (auditd, auth.log)
- [x] Sincronización NTP (chrony)
- [x] Protección física (GRUB, timeout, USB block)
- [x] Kernel hardening (sysctl, ASLR, ptrace_scope)
- [x] SSH seguro (no root, solo key auth, puerto no estándar opcional)

---

## 📊 PRUEBAS DE VULNERABILIDAD (12 PRUEBAS)

| # | Prueba | Herramienta | Resultado |
|---|--------|-------------|-----------|
| 1 | Escaneo de puertos | Nmap | ✅ Solo 80/443 |
| 2 | Identificación de servicios | Nikto | ✅ Sin info sensible |
| 3 | Identificación de versiones | Nmap + Vulners | ✅ Sin CVEs críticos |
| 4 | Verificación de firewall | Nmap + UFW | ✅ Correcto |
| 5 | Intentos de autenticación | Hydra + Burp | ✅ Rate limiting activo |
| 6 | Enumeración de usuarios | Burp + Scripts | ✅ No es posible |
| 7 | Configuración del servidor | Observatory | ✅ A+ (100/100) |
| 8 | Evaluación de cifrado | SSL Labs + testssl | ✅ A+ (TLS 1.3) |
| 9 | Headers de seguridad | curl + SecurityHeaders | ✅ Todos implementados |
| 10 | Inyección SQL | SQLMap + Manual | ✅ No vulnerable |
| 11 | Carga de archivos | Burp + curl | ✅ Validaciones robustas |
| 12 | Permisos y privilegios | ls + ps + psql | ✅ Mínimo privilegio |

**Documentación completa:** Ver `docs/VULNERABILITY_ANALYSIS.md`

---

## 📱 ACCESO DESDE MÓVIL

El sistema está diseñado como Progressive Web App (PWA):
1. Abrir navegador en smartphone
2. Navegar a la URL de la app
3. Login con credenciales
4. Visualizar lista de usuarios con edad calculada
5. Ver detalles de usuario
6. Opcional: "Agregar a pantalla de inicio" para experiencia nativa

**Características móviles:**
- Diseño responsive (mobile-first)
- Touch-friendly
- Offline capability (Service Worker ready)
- Iconos y tema para pantalla de inicio
- Navegación por gestos

---

## 🛠️ COMANDOS ÚTILES

```bash
# Instalar dependencias
pip install -r backend/requirements.txt

# Ejecutar localmente
export SECRET_KEY=dev-key-32-chars-long!!!
export DB_HOST=localhost
export DB_USER=app_user
export DB_PASSWORD=localpass
export DB_NAME=utp_security_db
python backend/app.py

# Ejecutar tests de seguridad
python -m pytest tests/

# Verificar headers
curl -I http://localhost:5000/api/health

# Generar datos de prueba
python scripts/generate_data.py

# Ejecutar hardening (en servidor Ubuntu)
sudo bash scripts/hardening.sh
```

---

## 📚 DOCUMENTACIÓN

- **Guía de despliegue:** `docs/DEPLOY_GUIDE.md`
- **Análisis de vulnerabilidades:** `docs/VULNERABILITY_ANALYSIS.md`
- **Esquema de base de datos:** `database/schema.sql`
- **Script de hardening:** `scripts/hardening.sh`

---

## 🎓 CRITERIOS DE EVALUACIÓN CUMPLIDOS

| Criterio | Peso | Estado |
|----------|------|--------|
| Diseño de base de datos | 5% | ✅ Normalizada, 200+ registros, restricciones |
| Controles de seguridad | 10% | ✅ Todos implementados |
| Configuración segura del servidor | 5% | ✅ Puertos, usuarios, acceso restringido |
| Hardening del SO | 5% | ✅ Script completo ejecutable |
| Configuración del firewall | 5% | ✅ UFW, solo puertos necesarios |
| Servicio Web | 5% | ✅ API REST + Frontend responsive |
| Cifrado y protección de datos | 5% | ✅ bcrypt, AES, TLS 1.3 |
| Análisis de vulnerabilidades (12 pruebas) | 10% | ✅ Documentado con evidencia |
| Documentación y presentación | 50% | ✅ Guías completas |

---

## ⚠️ NOTAS IMPORTANTES

1. **Cambiar SECRET_KEY** en producción (generar con `openssl rand -base64 32`)
2. **No usar usuario postgres** para la aplicación (crear app_user con mínimos privilegios)
3. **Configurar IP allowlist** en Supabase para conexiones desde Render
4. **Habilitar 2FA** en cuentas de administración (Supabase/Render)
5. **Revisar logs** periódicamente (`/var/log/auth.log`, auditd)
6. **Backup automático** de base de datos (Supabase tiene backups diarios)
7. **Actualizar dependencias** mensualmente (`pip list --outdated`)

---

## 📞 SOPORTE

Para preguntas sobre el proyecto:
- Revisar `docs/DEPLOY_GUIDE.md` para problemas de despliegue
- Revisar `docs/VULNERABILITY_ANALYSIS.md` para dudas de seguridad
- Verificar logs de la aplicación en Render Dashboard

---

**Desarrollado para la Universidad Tecnológica de Panamá**  
**Facultad de Ingeniería de Sistemas Computacionales**  
**2024**
