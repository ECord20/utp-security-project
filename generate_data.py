#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador de datos de prueba para el proyecto UTP
Crea 200+ usuarios con perfiles completos y datos realistas
"""

import random
import hashlib
import bcrypt
from datetime import datetime, timedelta
from faker import Faker
import psycopg2
from psycopg2.extras import execute_values

fake = Faker(['es_ES', 'en_US'])
Faker.seed(42)
random.seed(42)

# Configuración de conexión (ajustar según tu Supabase/PostgreSQL)
DB_CONFIG = {
    'host': 'your-db-host.supabase.co',
    'database': 'postgres',
    'user': 'postgres',
    'password': 'your-password',
    'port': 5432
}

# Listas de datos para Panamá y países latinoamericanos
PANAMA_CITIES = [
    'Panamá', 'San Miguelito', 'Colón', 'David', 'La Chorrera', 'Santiago',
    'Penonomé', 'Chitré', 'Las Tablas', 'Bocas del Toro', 'Portobelo',
    'El Valle de Antón', 'Boquete', 'Volcán', 'Pedasí', ' Aguadulce',
    'Antón', 'La Villa', 'Los Santos', 'Changuinola', 'Almirante',
    'Guabito', 'Dolega', 'Bugaba', 'Tolé', 'Remedios', 'Calobre',
    'Las Minas', 'Macaracas', 'Pesé', 'Parita', 'Ocú', 'Santa María',
    'Chiguirí Arriba', 'Nata', 'Capira', 'San Carlos', 'El Copé',
    'La Pintada', 'Olá', 'Tonosí', 'Pocrí', 'Los Asientos', 'Guararé',
    'Pedregal', 'David Este', 'Dolega District', 'Gualaca', 'Tierras Altas'
]

FIRST_NAMES_MALE = [
    'José', 'Luis', 'Carlos', 'Juan', 'Manuel', 'Antonio', 'Pedro', 'Miguel',
    'Jorge', 'Francisco', 'David', 'Fernando', 'Eduardo', 'Ricardo', 'Alberto',
    'Roberto', 'Daniel', 'Alejandro', 'Andrés', 'Diego', 'Gabriel', 'Hugo',
    'Iván', 'Javier', 'Leonardo', 'Marco', 'Nicolás', 'Óscar', 'Pablo',
    'Rafael', 'Santiago', 'Tomás', 'Víctor', 'Adrián', 'Bruno', 'César',
    'Damián', 'Emilio', 'Fabián', 'Gustavo', 'Héctor', 'Ignacio', 'Julio',
    'Kevin', 'Lorenzo', 'Mario', 'Nelson', 'Orlando', 'Patricio', 'Ramón'
]

FIRST_NAMES_FEMALE = [
    'María', 'Ana', 'Laura', 'Carmen', 'Rosa', 'Patricia', 'Isabel', 'Diana',
    'Gabriela', 'Andrea', 'Lucía', 'Sofía', 'Valentina', 'Camila', 'Mariana',
    'Daniela', 'Alejandra', 'Fernanda', 'Paula', 'Carolina', 'Natalia',
    'Victoria', 'Martina', 'Julieta', 'Emilia', 'Agustina', 'Morena',
    'Antonella', 'Romina', 'Milagros', 'Rocío', 'Jimena', 'Araceli',
    'Belén', 'Cecilia', 'Dolores', 'Elena', 'Florencia', 'Graciela',
    'Helena', 'Inés', 'Juana', 'Karina', 'Lorena', 'Magdalena', 'Nadia',
    'Octavia', 'Paloma', 'Renata', 'Salomé'
]

LAST_NAMES = [
    'García', 'Rodríguez', 'González', 'Fernández', 'López', 'Martínez',
    'Sánchez', 'Pérez', 'Gómez', 'Martín', 'Jiménez', 'Ruiz', 'Hernández',
    'Díaz', 'Moreno', 'Álvarez', 'Romero', 'Alonso', 'Gutiérrez', 'Navarro',
    'Torres', 'Domínguez', 'Vázquez', 'Ramos', 'Gil', 'Ramírez', 'Serrano',
    'Blanco', 'Molina', 'Morales', 'Ortega', 'Delgado', 'Castro', 'Ortiz',
    'Rubio', 'Marín', 'Sanz', 'Iglesias', 'Nuñez', 'Medina', 'Garrido',
    'Cortés', 'Castillo', 'Luna', 'Marques', 'Cano', 'Prieto', 'Méndez',
    'Calvo', 'Gallego', 'Vega', 'Herrera', 'Aguirre', 'Santos', 'Guerrero',
    'Peña', 'Vidal', 'Mora', 'Rojas', 'Campos', 'Soto', 'Arias', 'Cabrera',
    'Flores', 'Espinoza', 'Silva', 'Reyes', 'Bravo', 'Rivera', 'Paredes',
    'Maldonado', 'Vargas', 'Sandoval', 'Carrasco', 'Figueroa', 'Miranda',
    'Escobar', 'Valenzuela', 'Palacios', 'Tapia', 'Salazar', 'Araya',
    'Ponce', 'Bustos', 'Contreras', 'Riquelme', 'Fuentes', 'Cáceres',
    'Vera', 'Quintero', 'León', 'Arce', 'Barrios', 'Villalobos', 'Sosa',
    'Moya', 'Franco', 'Duarte', 'Quispe', 'Huerta', 'Pino', 'Orellana'
]

DOMAINS = ['gmail.com', 'hotmail.com', 'outlook.com', 'yahoo.com', 'utp.ac.pa', 'icloud.com']

def generate_password_hash(password="SecurePass123!"):
    """Genera hash bcrypt para contraseñas"""
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode(), salt).decode()

def generate_unique_username(first_name, last_name, existing):
    """Genera username único"""
    base = f"{first_name.lower()}{last_name.lower()[0]}"
    username = base
    counter = 1
    while username in existing:
        username = f"{base}{counter}"
        counter += 1
    existing.add(username)
    return username

def generate_birth_date(min_age=18, max_age=65):
    """Genera fecha de nacimiento válida"""
    today = datetime.now()
    max_date = today - timedelta(days=min_age*365)
    min_date = today - timedelta(days=max_age*365)
    return fake.date_between(start_date=min_date, end_date=max_date)

def calculate_age(birth_date):
    """Calcula edad exacta considerando si ya cumplió este año"""
    today = datetime.now().date()
    birth_date = birth_date if isinstance(birth_date, datetime) else datetime.strptime(birth_date, '%Y-%m-%d')
    birth_date = birth_date.date() if isinstance(birth_date, datetime) else birth_date

    age = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age

def generate_users(count=200):
    """Genera lista de usuarios completos"""
    users = []
    profiles = []
    existing_usernames = set()
    existing_emails = set()
    existing_id_numbers = set()

    # Hashes de contraseña (diferentes para demostrar seguridad)
    passwords = [
        "SecurePass123!", "MyP@ssw0rd2024", "Panama507!", "UtpStudent#1",
        "CloudSecure9$", "DataSafe2024&", "CyberProtect!7", "EncryptMe#99"
    ]

    for i in range(count):
        is_male = random.choice([True, False])
        first_name = random.choice(FIRST_NAMES_MALE if is_male else FIRST_NAMES_FEMALE)
        last_name = random.choice(LAST_NAMES)
        second_last = random.choice(LAST_NAMES)

        full_last = f"{last_name} {second_last}"

        username = generate_unique_username(first_name, last_name, existing_usernames)

        # Email único
        email_base = f"{first_name.lower()}.{last_name.lower()}{random.randint(1,999)}"
        email = f"{email_base}@{random.choice(DOMAINS)}"
        while email in existing_emails:
            email = f"{email_base}{random.randint(1,999)}@{random.choice(DOMAINS)}"
        existing_emails.add(email)

        # Contraseña hasheada
        pwd_hash = generate_password_hash(random.choice(passwords))

        # Rol (90% user, 7% moderator, 3% admin)
        role_roll = random.random()
        role_id = 2 if role_roll < 0.90 else (3 if role_roll < 0.97 else 1)

        is_active = random.random() > 0.05  # 5% inactivos
        is_verified = random.random() > 0.10  # 10% no verificados

        created_at = fake.date_time_between(start_date='-2y', end_date='now')

        user = {
            'username': username,
            'email': email,
            'password_hash': pwd_hash,
            'role_id': role_id,
            'is_active': is_active,
            'is_verified': is_verified,
            'failed_attempts': random.randint(0, 3) if random.random() > 0.8 else 0,
            'created_at': created_at,
            'last_login': fake.date_time_between(start_date=created_at, end_date='now') if is_active else None
        }
        users.append(user)

        # Perfil
        birth_date = generate_birth_date()
        age = calculate_age(birth_date)

        # Cédula panameña o ID único
        id_number = f"{random.randint(1,9)}-{random.randint(1000,9999)}-{random.randint(10000,99999)}"
        while id_number in existing_id_numbers:
            id_number = f"{random.randint(1,9)}-{random.randint(1000,9999)}-{random.randint(10000,99999)}"
        existing_id_numbers.add(id_number)

        # Cifrar ID (simulado - en producción usar AES-256)
        id_encrypted = hashlib.sha256(id_number.encode()).hexdigest()[:32].encode()

        profile = {
            'user_id': i + 3,  # +3 porque ya hay 2 usuarios iniciales
            'first_name': first_name,
            'last_name': full_last,
            'birth_date': birth_date.strftime('%Y-%m-%d'),
            'phone': f"+507 {random.randint(6000,6999)}-{random.randint(1000,9999)}",
            'address': fake.street_address(),
            'city': random.choice(PANAMA_CITIES),
            'department_id': random.randint(1, 6),  # Provincias de Panamá
            'country_id': 1,  # Panamá
            'bio': fake.text(max_nb_chars=200),
            'id_number': hashlib.sha256(id_number.encode()).hexdigest()[:20],  # Hash para búsqueda
            'id_number_encrypted': id_encrypted  # Simulación de cifrado
        }
        profiles.append(profile)

    return users, profiles

def insert_data(users, profiles):
    """Inserta datos en PostgreSQL"""
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()

    try:
        # Insertar usuarios
        user_sql = """
            INSERT INTO users (username, email, password_hash, role_id, is_active, is_verified, 
                             failed_attempts, created_at, last_login)
            VALUES %s
        """
        user_values = [
            (u['username'], u['email'], u['password_hash'], u['role_id'], u['is_active'],
             u['is_verified'], u['failed_attempts'], u['created_at'], u['last_login'])
            for u in users
        ]
        execute_values(cursor, user_sql, user_values)

        # Insertar perfiles
        profile_sql = """
            INSERT INTO user_profiles (user_id, first_name, last_name, birth_date, phone, 
                                     address, city, department_id, country_id, bio, id_number, id_number_encrypted)
            VALUES %s
        """
        profile_values = [
            (p['user_id'], p['first_name'], p['last_name'], p['birth_date'], p['phone'],
             p['address'], p['city'], p['department_id'], p['country_id'], p['bio'],
             p['id_number'], p['id_number_encrypted'])
            for p in profiles
        ]
        execute_values(cursor, profile_sql, profile_values)

        conn.commit()
        print(f"✅ Insertados {len(users)} usuarios y {len(profiles)} perfiles")

    except Exception as e:
        conn.rollback()
        print(f"❌ Error: {e}")
    finally:
        cursor.close()
        conn.close()

def generate_sql_insert_file(users, profiles, filename='seed_data.sql'):
    """Genera archivo SQL con inserts para fácil importación"""
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("-- Datos de prueba generados automáticamente\n")
        f.write(f"-- Total usuarios: {len(users)}\n")
        f.write(f"-- Fecha generación: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

        f.write("\n-- USUARIOS\n")
        for u in users:
            f.write(f"""INSERT INTO users (username, email, password_hash, role_id, is_active, is_verified, failed_attempts, created_at, last_login)
VALUES ('{u['username']}', '{u['email']}', '{u['password_hash']}', {u['role_id']}, 
        {str(u['is_active']).lower()}, {str(u['is_verified']).lower()}, {u['failed_attempts']}, 
        '{u['created_at'].strftime('%Y-%m-%d %H:%M:%S')}', 
        {f"'{u['last_login'].strftime('%Y-%m-%d %H:%M:%S')}'" if u['last_login'] else 'NULL'});\n""")

        f.write("\n\n-- PERFILES\n")
        for p in profiles:
            f.write(f"""INSERT INTO user_profiles (user_id, first_name, last_name, birth_date, phone, address, city, department_id, country_id, bio, id_number, id_number_encrypted)
VALUES ({p['user_id']}, '{p['first_name']}', '{p['last_name']}', '{p['birth_date']}', 
        '{p['phone']}', '{p['address'].replace("'", "''")}', '{p['city']}', 
        {p['department_id']}, {p['country_id']}, '{p['bio'].replace("'", "''")}', 
        '{p['id_number']}', '\\x{p['id_number_encrypted'].hex()}');\n""")

    print(f"✅ Archivo SQL generado: {filename}")

if __name__ == '__main__':
    print("🚀 Generando 200+ usuarios de prueba...")
    users, profiles = generate_users(200)

    # Mostrar muestra
    print(f"\n📊 Muestra de datos generados:")
    print(f"   Usuario: {users[0]['username']} | Email: {users[0]['email']}")
    print(f"   Perfil: {profiles[0]['first_name']} {profiles[0]['last_name']}")
    print(f"   Edad calculada: {calculate_age(profiles[0]['birth_date'])} años")

    # Generar archivo SQL
    generate_sql_insert_file(users, profiles, f'{base_dir}/database/seed_data.sql')

    print(f"\n✅ Generación completada. Total registros: {len(users)}")
    print("📁 Archivo guardado: database/seed_data.sql")
