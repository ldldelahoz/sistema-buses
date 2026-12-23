# agregar_conductor_manual.py
from app import create_app, db
from models import User, Bus

app = create_app()
with app.app_context():
    # Buscar el primer bus activo (puedes cambiar el ID si quieres)
    bus = Bus.query.first()
    if not bus:
        print("❌ No hay buses en la base de datos. Ejecuta primero 'python init_db.py'")
        exit(1)
    
    username = f"conductor_{bus.bus_id.lower()}"
    password = "123456"
    
    # Verificar si ya existe
    existing = User.query.filter_by(username=username).first()
    if existing:
        print(f"⚠️ El usuario {username} ya existe. Se actualizará su contraseña y rol.")
        existing.is_driver = True
        existing.driver_bus_id = bus.id
        existing.is_active = True
        existing.set_password(password)
        db.session.commit()
        print(f"✅ Usuario {username} actualizado. Contraseña: {password}")
    else:
        driver = User(
            username=username,
            email=f"{username}@conductor.local",
            is_driver=True,
            driver_bus_id=bus.id,
            is_active=True
        )
        driver.set_password(password)
        db.session.add(driver)
        db.session.commit()
        print(f"✅ Conductor creado:")
        print(f"   Usuario: {username}")
        print(f"   Contraseña: {password}")
        print(f"   Bus asignado: {bus.bus_id} ({bus.placa})")