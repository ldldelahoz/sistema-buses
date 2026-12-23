# migrar_chat.py
from app import create_app, db
from models import MensajeChat

print("🔧 CREANDO TABLA DE CHAT...")
print("="*50)

app = create_app()
with app.app_context():
    # Crear la tabla
    db.create_all()
    print("✅ Tabla 'mensajes_chat' creada correctamente")

print("="*50)
print("🎯 Ahora reinicia el servidor")