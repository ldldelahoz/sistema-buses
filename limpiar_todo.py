# limpiar_todo.py
from app import create_app, db
from models import Bus, AlertaPanico

app = create_app()
with app.app_context():
    # 1. Eliminar todas las alertas de pánico (ya que impiden eliminar buses)
    alertas = AlertaPanico.query.all()
    for a in alertas:
        db.session.delete(a)
    db.session.commit()
    print(f"✅ Se eliminaron {len(alertas)} alertas de pánico.")

    # 2. Eliminar todos los buses
    buses = Bus.query.all()
    for b in buses:
        db.session.delete(b)
    db.session.commit()
    print(f"✅ Se eliminaron {len(buses)} buses.")

    # 3. Opcional: crear los buses que quieras mantener (uno por ruta)
    # Ajusta los ruta_id según los IDs reales de tus rutas (consúltalos en Admin→Rutas)
    nuevos_buses = [
        {'bus_id': 'CA001', 'placa': 'ABC-101', 'empresa': 'Costa Azul', 'ruta_id': 1,
         'conductor': 'Juan Pérez', 'conductor_telefono': '3001111111', 'capacidad': 40, 'activo': True},
        {'bus_id': 'CA002', 'placa': 'ABC-102', 'empresa': 'Costa Azul', 'ruta_id': 2,
         'conductor': 'María Gómez', 'conductor_telefono': '3002222222', 'capacidad': 40, 'activo': True},
        {'bus_id': 'CC001', 'placa': 'XYZ-201', 'empresa': 'Colombia Caribe', 'ruta_id': 3,
         'conductor': 'Carlos López', 'conductor_telefono': '3003333333', 'capacidad': 40, 'activo': True},
        {'bus_id': 'CC002', 'placa': 'XYZ-202', 'empresa': 'Colombia Caribe', 'ruta_id': 4,
         'conductor': 'Ana Martínez', 'conductor_telefono': '3004444444', 'capacidad': 40, 'activo': True},
    ]

    for datos in nuevos_buses:
        bus = Bus(**datos)
        db.session.add(bus)
    db.session.commit()
    print(f"✅ Se crearon {len(nuevos_buses)} buses nuevos (uno por ruta).")