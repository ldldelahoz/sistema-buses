# migrar_final.py
import sqlite3
import os

print("🔧 MIGRACIÓN DE CONTROL DE CHAT")
print("="*50)

# Buscar la base de datos
posibles_rutas = [
    'buses.db',
    'instance/buses.db',
    'instance\\buses.db',
    'sistema-buses.db'
]

db_path = None
for ruta in posibles_rutas:
    if os.path.exists(ruta):
        db_path = ruta
        print(f"✅ Base de datos encontrada: {ruta}")
        break

if not db_path:
    print("❌ No se encontró la base de datos")
    print("Buscando en todo el directorio...")
    
    # Buscar cualquier archivo .db
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith('.db'):
                db_path = os.path.join(root, file)
                print(f"✅ Encontrada: {db_path}")
                break
        if db_path:
            break

if not db_path:
    print("❌ No se encontró ningún archivo .db")
    exit()

print(f"\n📁 Usando base de datos: {db_path}")

# Conectar
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Ver tablas existentes
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tablas = [t[0] for t in cursor.fetchall()]
print(f"📊 Tablas en la base de datos: {tablas}")

if 'users' not in tablas:
    print("❌ La tabla 'users' no existe en esta base de datos")
    conn.close()
    exit()

# Ver columnas de users
cursor.execute("PRAGMA table_info(users)")
columnas = [col[1] for col in cursor.fetchall()]
print(f"📊 Columnas actuales en users: {columnas}")

# Agregar columnas faltantes
cambios = 0

if 'chat_baneado' not in columnas:
    cursor.execute("ALTER TABLE users ADD COLUMN chat_baneado BOOLEAN DEFAULT 0")
    print("✅ Columna 'chat_baneado' agregada")
    cambios += 1
else:
    print("⏭️ Columna 'chat_baneado' ya existe")

if 'chat_baneado_hasta' not in columnas:
    cursor.execute("ALTER TABLE users ADD COLUMN chat_baneado_hasta DATETIME")
    print("✅ Columna 'chat_baneado_hasta' agregada")
    cambios += 1
else:
    print("⏭️ Columna 'chat_baneado_hasta' ya existe")

if 'motivo_baneo' not in columnas:
    cursor.execute("ALTER TABLE users ADD COLUMN motivo_baneo VARCHAR(200)")
    print("✅ Columna 'motivo_baneo' agregada")
    cambios += 1
else:
    print("⏭️ Columna 'motivo_baneo' ya existe")

if cambios == 0:
    print("\n✅ Todas las columnas ya existían. No se requirieron cambios.")

# Guardar
conn.commit()

# Verificar resultado
cursor.execute("PRAGMA table_info(users)")
columnas_finales = [col[1] for col in cursor.fetchall()]
print(f"\n📊 Columnas finales: {columnas_finales}")

conn.close()
print("="*50)
print(f"✅ MIGRACIÓN COMPLETADA en: {db_path}")
print("🎯 Ahora reinicia el servidor con: python app.py")