# migrar_chat_ruta.py
from app import create_app, db
from models import MensajeChat
import sqlite3

print("🔧 AGREGANDO CAMPO RUTA_ID A MENSAJES_CHAT...")
print("="*50)

app = create_app()
with app.app_context():
    conn = sqlite3.connect('buses.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute('ALTER TABLE mensajes_chat ADD COLUMN ruta_id INTEGER')
        print("✅ Columna 'ruta_id' agregada")
    except Exception as e:
        print(f"⏭️ Columna 'ruta_id' ya existe o error: {e}")
    
    conn.commit()
    conn.close()
    
    print("="*50)
    print("✅ MIGRACIÓN COMPLETADA")
    print("🎯 Ahora reinicia el servidor con: python app.py")