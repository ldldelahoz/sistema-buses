# crear_conductores_manual.py
from app import create_app, db
from models import User, Bus

app = create_app()
with app.app_context():
    print("🔧 CREANDO CONDUCTORES MANUALMENTE")
    print("="*50)
    
    # Datos de los conductores
    conductores = [
        {'username': 'juan.perez', 'nombre': 'Juan Pérez', 'telefono': '3001234567', 'bus_id': 1},
        {'username': 'maria.gomez', 'nombre': 'María Gómez', 'telefono': '3001234567', 'bus_id': 2},
        {'username': 'carlos.lopez', 'nombre': 'Carlos López', 'telefono': '3001234567', 'bus_id': 3},
        {'username': 'ana.martinez', 'nombre': 'Ana Martínez', 'telefono': '3001234567', 'bus_id': 4}
    ]
    
    creados = 0
    for data in conductores:
        # Verificar si ya existe
        existe = User.query.filter_by(username=data['username']).first()
        if not existe:
            # Crear nuevo conductor
            conductor = User(
                username=data['username'],
                email=f"{data['username']}@conductor.local",
                is_driver=True,
                driver_bus_id=data['bus_id'],
                is_active=True
            )
            conductor.set_password(data['telefono'])
            db.session.add(conductor)
            creados += 1
            print(f"✅ CREADO: {data['username']} - Tel: {data['telefono']}")
        else:
            print(f"⏭️ YA EXISTE: {data['username']}")
    
    db.session.commit()
    print("="*50)
    print(f"✅ {creados} conductores creados")
    
    # Verificar
    print("\n📋 VERIFICACIÓN:")
    usuarios = User.query.filter_by(is_driver=True).all()
    for u in usuarios:
        print(f"   👤 {u.username} - Bus ID: {u.driver_bus_id}")