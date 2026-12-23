# migrar_buses.py
import sqlite3

print("🔧 MIGRANDO BASE DE DATOS buses.db")
print("="*40)

# Conectar a la base de datos
conn = sqlite3.connect('buses.db')
cursor = conn.cursor()

# Ver qué columnas tiene actualmente
cursor.execute("PRAGMA table_info(users)")
columnas = [col[1] for col in cursor.fetchall()]
print(f"📊 Columnas actuales: {columnas}")

# Agregar las columnas que faltan UNA POR UNA
if 'session_token' not in columnas:
    cursor.execute("ALTER TABLE users ADD COLUMN session_token VARCHAR(100)")
    print("✅ session_token agregada")
else:
    print("⏭️ session_token ya existe")

if 'last_login_ip' not in columnas:
    cursor.execute("ALTER TABLE users ADD COLUMN last_login_ip VARCHAR(50)")
    print("✅ last_login_ip agregada")
else:
    print("⏭️ last_login_ip ya existe")

if 'last_login_at' not in columnas:
    cursor.execute("ALTER TABLE users ADD COLUMN last_login_at DATETIME")
    print("✅ last_login_at agregada")
else:
    print("⏭️ last_login_at ya existe")

if 'is_driver' not in columnas:
    cursor.execute("ALTER TABLE users ADD COLUMN is_driver BOOLEAN DEFAULT 0")
    print("✅ is_driver agregada")
else:
    print("⏭️ is_driver ya existe")

if 'driver_bus_id' not in columnas:
    cursor.execute("ALTER TABLE users ADD COLUMN driver_bus_id INTEGER")
    print("✅ driver_bus_id agregada")
else:
    print("⏭️ driver_bus_id ya existe")

# Guardar cambios
conn.commit()

# Verificar resultado
cursor.execute("PRAGMA table_info(users)")
columnas_finales = [col[1] for col in cursor.fetchall()]
print(f"\n📊 Columnas finales: {columnas_finales}")
conn.close()

print("="*40)
print("✅ MIGRACIÓN COMPLETADA")
print("🎯 Ahora reiniciá el servidor: python app.py")