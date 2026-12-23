# asignar_buses_rutas_reales.py
from app import create_app, db
from models import Bus, Ruta

def asignar_buses():
    app = create_app()
    with app.app_context():
        print("🚌 ASIGNANDO BUSES A RUTAS REALES")
        print("="*70)
        
        # Buscar las nuevas rutas
        ruta_costa = Ruta.query.filter_by(
            nombre='Barranquilla ↔ Puerto Colombia (Vía al Mar)',
            empresa='Costa Azul'
        ).first()
        
        ruta_caribe = Ruta.query.filter_by(
            nombre='Barranquilla ↔ Puerto Colombia (Vía Universidades)',
            empresa='Colombia Caribe'
        ).first()
        
        if not ruta_costa or not ruta_caribe:
            print("❌ No se encontraron las rutas. Ejecuta primero 'agregar_rutas_reales_bq_pco.py'")
            return
        
        print(f"📊 Rutas encontradas:")
        print(f"   🔵 {ruta_costa.nombre} (ID: {ruta_costa.id})")
        print(f"   🔴 {ruta_caribe.nombre} (ID: {ruta_caribe.id})")
        
        # Asignar 10 buses de Costa Azul a la vía al mar
        buses_costa = Bus.query.filter_by(empresa='Costa Azul').limit(10).all()
        for bus in buses_costa:
            bus.ruta_id = ruta_costa.id
            print(f"   ✅ {bus.bus_id} ahora en ruta VÍA AL MAR")
        
        # Asignar 10 buses de Colombia Caribe a la vía universidades
        buses_caribe = Bus.query.filter_by(empresa='Colombia Caribe').limit(10).all()
        for bus in buses_caribe:
            bus.ruta_id = ruta_caribe.id
            print(f"   ✅ {bus.bus_id} ahora en ruta VÍA UNIVERSIDADES")
        
        db.session.commit()
        print("="*70)
        print(f"🎉 20 buses asignados (10 por empresa)")
        print("   🔵 Costa Azul → Vía al Mar (ruta rápida)")
        print("   🔴 Colombia Caribe → Vía Universidades (ruta panorámica)")

if __name__ == '__main__':
    asignar_buses()