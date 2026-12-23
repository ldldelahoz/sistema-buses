# migrar_control_chat.py
import sqlite3

print("🔧 AGREGANDO COLUMNAS DE CONTROL DE CHAT A LA TABLA USERS...")
print("="*50)

# Conectar a la base de datos
conn = sqlite3.connect('buses.db')
cursor = conn.cursor()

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

# Verificar resultado
cursor.execute("PRAGMA table_info(users)")
columnas_finales = [col[1] for col in cursor.fetchall()]
print(f"\n📊 Columnas finales: {columnas_finales}")

conn.close()
print("="*50)
print("✅ MIGRACIÓN COMPLETADA")
print("🎯 Ahora reinicia el servidor con: python app.py")