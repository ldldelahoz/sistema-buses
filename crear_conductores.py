# crear_conductores.py
from app import create_app, db
from models import User, Bus

app = create_app()
with app.app_context():
    print("🔧 Creando usuarios para conductores...")
    
    # Buscar buses existentes
    buses = Bus.query.all()
    
    conductores_creados = 0
    for bus in buses:
        if bus.conductor and bus.conductor_telefono:
            # Generar username (ej: "juan.perez")
            username = bus.conductor.lower().replace(' ', '.')
            
            # Verificar si ya existe
            existe = User.query.filter_by(username=username).first()
            if not existe:
                # Crear usuario conductor
                conductor = User(
                    username=username,
                    email=f"{username}@conductor.local",
                    is_driver=True,
                    driver_bus_id=bus.id,
                    is_active=True
                )
                conductor.set_password(bus.conductor_telefono)
                db.session.add(conductor)
                conductores_creados += 1
                print(f"✅ Creado: {username} - {bus.conductor} (Bus: {bus.bus_id})")
            else:
                print(f"⏭️ Ya existe: {username}")
    
    db.session.commit()
    print(f"\n✅ {conductores_creados} conductores creados")