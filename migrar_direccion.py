# migrar_direccion.py
import sqlite3
import os

# Lista de rutas posibles donde podría estar la base de datos
posibles_rutas = ['instance/buses.db', 'buses.db']
db_path = None

for ruta in posibles_rutas:
    if os.path.exists(ruta):
        db_path = ruta
        print(f"✅ Base de datos encontrada: {ruta}")
        break

if not db_path:
    print("❌ No se encontró la base de datos (busqué en instance/buses.db y buses.db).")
    exit(1)

# Conectar y alterar la tabla
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Verificar si la tabla 'buses' existe
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='buses'")
if not cursor.fetchone():
    print("❌ La tabla 'buses' no existe en la base de datos. Asegúrate de haber ejecutado 'python init_db.py' o que el servidor haya creado las tablas.")
    conn.close()
    exit(1)

# Verificar si la columna 'direccion' ya existe
cursor.execute("PRAGMA table_info(buses)")
columnas = [col[1] for col in cursor.fetchall()]
if 'direccion' not in columnas:
    try:
        cursor.execute("ALTER TABLE buses ADD COLUMN direccion INTEGER DEFAULT 0")
        print("✅ Columna 'direccion' agregada correctamente.")
    except Exception as e:
        print(f"❌ Error al agregar la columna: {e}")
else:
    print("⏭️ La columna 'direccion' ya existe. No se requieren cambios.")

conn.commit()
conn.close()