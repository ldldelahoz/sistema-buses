# actualizar_conductores_final.py
from app import create_app, db
from models import User, Bus

app = create_app()
with app.app_context():
    print("🔧 ACTUALIZANDO CONDUCTORES")
    print("="*50)
    
    # Buscar todos los buses
    buses = Bus.query.all()
    
    for bus in buses:
        if bus.conductor and bus.conductor_telefono:
            # Generar username
            username = bus.conductor.lower().replace(' ', '.')
            
            # Buscar si ya existe
            conductor = User.query.filter_by(username=username).first()
            
            if not conductor:
                # Crear nuevo conductor
                conductor = User(
                    username=username,
                    email=f"{username}@conductor.local",
                    is_driver=True,
                    driver_bus_id=bus.id,
                    is_active=True
                )
                conductor.set_password(bus.conductor_telefono)
                db.session.add(conductor)
                print(f"✅ CREADO: {username} - {bus.conductor} (Bus: {bus.bus_id})")
            else:
                # Actualizar conductor existente
                conductor.is_driver = True
                conductor.driver_bus_id = bus.id
                conductor.is_active = True
                conductor.set_password(bus.conductor_telefono)
                print(f"🔄 ACTUALIZADO: {username}")
    
    db.session.commit()
    print("="*50)
    
    # Verificar
    print("\n📋 CONDUCTORES EN BASE DE DATOS:")
    conductores = User.query.filter_by(is_driver=True).all()
    for c in conductores:
        bus = Bus.query.get(c.driver_bus_id)
        print(f"   👤 {c.username} - Bus: {bus.bus_id if bus else 'Ninguno'} - Activo: {c.is_active}")