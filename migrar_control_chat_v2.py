# migrar_control_chat_v2.py
import sqlite3
import os

print("🔧 AGREGANDO COLUMNAS DE CONTROL DE CHAT A LA TABLA USERS...")
print("="*50)

# Buscar la base de datos
posibles_rutas = [
    'buses.db',
    'instance/buses.db',
    'instance\\buses.db'
]

db_path = None
for ruta in posibles_rutas:
    if os.path.exists(ruta):
        db_path = ruta
        print(f"✅ Base de datos encontrada: {ruta}")
        break

if not db_path:
    print("❌ No se encontró la base de datos")
    exit()

# Conectar a la base de datos
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Verificar que la tabla users existe
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
if not cursor.fetchone():
    print("❌ La tabla 'users' no existe en la base de datos")
    exit()

# Ver columnas actuales
cursor.execute("PRAGMA table_info(users)")
columnas = [col[1] for col in cursor.fetchall()]
print(f"📊 Columnas actuales: {columnas}")

# Agregar columna chat_baneado
if 'chat_baneado' not in columnas:
    cursor.execute("ALTER TABLE users ADD COLUMN chat_baneado BOOLEAN DEFAULT 0")
    print("✅ Columna 'chat_baneado' agregada")
else:
    print("⏭️ Columna 'chat_baneado' ya existe")

# Agregar columna chat_baneado_hasta
if 'chat_baneado_hasta' not in columnas:
    cursor.execute("ALTER TABLE users ADD COLUMN chat_baneado_hasta DATETIME")
    print("✅ Columna 'chat_baneado_hasta' agregada")
else:
    print("⏭️ Columna 'chat_baneado_hasta' ya existe")

# Agregar columna motivo_baneo
if 'motivo_baneo' not in columnas:
    cursor.execute("ALTER TABLE users ADD COLUMN motivo_baneo VARCHAR(200)")
    print("✅ Columna 'motivo_baneo' agregada")
else:
    print("⏭️ Columna 'motivo_baneo' ya existe")

# Guardar cambios
conn.commit()

# Verificar resultado final
cursor.execute("PRAGMA table_info(users)")
columnas_finales = [col[1] for col in cursor.fetchall()]
print(f"\n📊 Columnas finales: {columnas_finales}")

conn.close()
print("="*50)
print(f"✅ MIGRACIÓN COMPLETADA en: {db_path}")
print("🎯 Ahora reinicia el servidor con: python app.py")
