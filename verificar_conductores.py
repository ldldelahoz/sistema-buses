# verificar_conductores.py
from app import create_app, db
from models import User

print("🔍 Verificando conductores en la base de datos...")
print("="*50)

app = create_app()
with app.app_context():
    conductores = User.query.filter_by(is_driver=True).all()
    
    if not conductores:
        print("❌ No hay conductores registrados en la base de datos.")
        print("   Puedes crearlos ejecutando 'python crear_conductores.py' después.")
    else:
        print(f"✅ Se encontraron {len(conductores)} conductores:")
        for d in conductores:
            print(f"   👤 Usuario: {d.username}")
            print(f"      Email: {d.email}")
            print(f"      Activo: {d.is_active}")
            print(f"      Bus ID: {d.driver_bus_id}")
            print("-"*30)

print("="*50)
print("🎯 Verificación completada.")