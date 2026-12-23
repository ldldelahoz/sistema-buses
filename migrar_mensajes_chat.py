# migrar_mensajes_chat.py
import sqlite3
import os

print("🔧 MIGRACIÓN DE TABLA MENSAJES_CHAT")
print("="*50)

# Usar la base de datos de instance
db_path = 'instance/buses.db'

if not os.path.exists(db_path):
    print(f"❌ No se encuentra: {db_path}")
    exit()

print(f"✅ Usando base de datos: {db_path}")

# Conectar
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Ver tablas existentes
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tablas = [t[0] for t in cursor.fetchall()]
print(f"📊 Tablas encontradas: {tablas}")

if 'mensajes_chat' not in tablas:
    print("❌ La tabla 'mensajes_chat' no existe")
    # Crear la tabla si no existe
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS mensajes_chat (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER NOT NULL,
            ruta_id INTEGER,
            mensaje TEXT NOT NULL,
            fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
            tipo VARCHAR(20) DEFAULT 'publico',
            destinatario_id INTEGER,
            FOREIGN KEY (usuario_id) REFERENCES users (id),
            FOREIGN KEY (ruta_id) REFERENCES rutas (id),
            FOREIGN KEY (destinatario_id) REFERENCES users (id)
        )
    ''')
    print("✅ Tabla 'mensajes_chat' creada")
else:
    # Ver columnas de mensajes_chat
    cursor.execute("PRAGMA table_info(mensajes_chat)")
    columnas = [col[1] for col in cursor.fetchall()]
    print(f"📊 Columnas actuales en mensajes_chat: {columnas}")
    
    # Agregar columna ruta_id si no existe
    if 'ruta_id' not in columnas:
        cursor.execute("ALTER TABLE mensajes_chat ADD COLUMN ruta_id INTEGER")
        print("✅ Columna 'ruta_id' agregada")
    else:
        print("⏭️ Columna 'ruta_id' ya existe")
    
    # Agregar columna tipo si no existe
    if 'tipo' not in columnas:
        cursor.execute("ALTER TABLE mensajes_chat ADD COLUMN tipo VARCHAR(20) DEFAULT 'publico'")
        print("✅ Columna 'tipo' agregada")
    else:
        print("⏭️ Columna 'tipo' ya existe")

# Guardar cambios
conn.commit()

# Verificar resultado final
cursor.execute("PRAGMA table_info(mensajes_chat)")
columnas_finales = [col[1] for col in cursor.fetchall()]
print(f"\n📊 Columnas finales en mensajes_chat: {columnas_finales}")

conn.close()
print("="*50)
print("✅ MIGRACIÓN DE MENSAJES_CHAT COMPLETADA")
print("🎯 Ahora reinicia el servidor con: python app.py")