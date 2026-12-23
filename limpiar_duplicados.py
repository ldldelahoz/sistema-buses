# limpiar_duplicados.py
from app import create_app, db
from models import User

app = create_app()
with app.app_context():
    print("🔍 BUSCANDO CONDUCTORES DUPLICADOS...")
    print("="*50)
    
    # Lista de usuarios con acentos (los que queremos eliminar)
    usuarios_con_acentos = [
        'juan.pérez',
        'maría.gómez', 
        'carlos.lópez',
        'ana.martínez'
    ]
    
    eliminados = 0
    for username in usuarios_con_acentos:
        user = User.query.filter_by(username=username).first()
        if user:
            db.session.delete(user)
            eliminados += 1
            print(f"🗑️ Eliminado: {username}")
    
    db.session.commit()
    print("="*50)
    print(f"✅ {eliminados} conductores duplicados eliminados")
    
    # Mostrar los que quedan
    print("\n📋 CONDUCTORES ACTIVOS:")
    conductores = User.query.filter_by(is_driver=True).all()
    for c in conductores:
        print(f"   👤 {c.username} - Bus ID: {c.driver_bus_id}")