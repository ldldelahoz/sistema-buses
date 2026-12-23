# asignar_rutas.py
from app import create_app, db
from models import Bus, Ruta
import random

def asignar_rutas_a_buses():
    app = create_app()
    with app.app_context():
        print("🚌 ASIGNANDO RUTAS A BUSES...")
        print("="*50)
        
        # Obtener todas las rutas por empresa
        rutas_costa = Ruta.query.filter_by(empresa='Costa Azul').all()
        rutas_caribe = Ruta.query.filter_by(empresa='Colombia Caribe').all()
        
        if not rutas_costa:
            print("❌ No hay rutas para Costa Azul. Ejecuta init_db.py primero.")
            return
        if not rutas_caribe:
            print("❌ No hay rutas para Colombia Caribe. Ejecuta init_db.py primero.")
            return
        
        # Obtener todos los buses
        buses = Bus.query.all()
        
        if not buses:
            print("❌ No hay buses. Ejecuta init_db.py primero.")
            return
        
        print(f"📊 Rutas disponibles:")
        print(f"   Costa Azul: {len(rutas_costa)} rutas")
        print(f"   Colombia Caribe: {len(rutas_caribe)} rutas")
        print(f"📊 Buses a asignar: {len(buses)}")
        print("-"*50)
        
        contador = 0
        for bus in buses:
            # Elegir ruta según la empresa del bus
            if bus.empresa == 'Costa Azul':
                ruta = random.choice(rutas_costa)
            else:
                ruta = random.choice(rutas_caribe)
            
            # Asignar ruta y un conductor genérico
            bus.ruta_id = ruta.id
            if not bus.conductor:  # Solo si no tiene conductor
                bus.conductor = f"Conductor {bus.bus_id}"
                bus.conductor_telefono = f"300{random.randint(1000000, 9999999)}"
            
            db.session.add(bus)
            contador += 1
            print(f"✅ {bus.bus_id} → {ruta.nombre}")
        
        db.session.commit()
        print("="*50)
        print(f"✅ {contador} buses actualizados con rutas asignadas")
        print("🎯 Ahora ejecuta el simulador: python simulador.py")

if __name__ == '__main__':
    asignar_rutas_a_buses()