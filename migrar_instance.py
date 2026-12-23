# migrar_instance.py
import sqlite3
import os

print("🔧 MIGRACIÓN DE CONTROL DE CHAT (INSTANCE)")
print("="*50)

# Usar la base de datos de instance
db_path = 'instance/buses.db'

if not os.path.exists(db_path):
    print(f"❌ No se encuentra: {db_path}")
    exit()

print(f"✅ Usando base de datos: {db_path}")
print(f"📁 Tamaño: {os.path.getsize(db_path)} bytes")

# Conectar
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Ver tablas existentes
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tablas = [t[0] for t in cursor.fetchall()]
print(f"📊 Tablas encontradas: {tablas}")

if 'users' not in tablas:
    print("❌ La tabla 'users' no existe")
    exit()

# Ver columnas de users
cursor.execute("PRAGMA table_info(users)")
columnas = [col[1] for col in cursor.fetchall()]
print(f"📊 Columnas actuales: {columnas}")

# Agregar columnas faltantes
cambios = 0

campos_nuevos = {
    'chat_baneado': 'BOOLEAN DEFAULT 0',
    'chat_baneado_hasta': 'DATETIME',
    'motivo_baneo': 'VARCHAR(200)'
}

for campo, tipo in campos_nuevos.items():
    if campo not in columnas:
        try:
            cursor.execute(f"ALTER TABLE users ADD COLUMN {campo} {tipo}")
            print(f"✅ Columna '{campo}' agregada")
            cambios += 1
        except Exception as e:
            print(f"❌ Error al agregar '{campo}': {e}")
    else:
        print(f"⏭️ Columna '{campo}' ya existe")

if cambios == 0:
    print("\n✅ Todas las columnas ya existían")

# Guardar cambios
conn.commit()

# Verificar resultado
cursor.execute("PRAGMA table_info(users)")
columnas_finales = [col[1] for col in cursor.fetchall()]
print(f"\n📊 Columnas finales: {columnas_finales}")

conn.close()
print("="*50)
print(f"✅ MIGRACIÓN COMPLETADA")
print("🎯 Ahora reinicia el servidor con: python app.py")