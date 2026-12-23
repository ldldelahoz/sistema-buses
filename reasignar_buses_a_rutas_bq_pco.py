# reasignar_buses_a_rutas_bq_pco.py
from app import create_app, db
from models import Bus, Ruta

def reasignar_buses():
    app = create_app()
    with app.app_context():
        print("🔄 REASIGNANDO BUSES A RUTAS BARRANQUILLA ↔ PUERTO COLOMBIA")
        print("="*70)

        # Buscar las rutas de Barranquilla ↔ Puerto Colombia
        ruta_costa = Ruta.query.filter_by(
            nombre='Barranquilla ↔ Puerto Colombia (Vía al Mar)',
            empresa='Costa Azul'
        ).first()

        ruta_caribe = Ruta.query.filter_by(
            nombre='Barranquilla ↔ Puerto Colombia (Vía Universidades)',
            empresa='Colombia Caribe'
        ).first()

        if not ruta_costa:
            print("❌ No se encontró la ruta de Costa Azul (Vía al Mar)")
            print("   Ejecuta primero 'agregar_rutas_reales_bq_pco.py'")
            return

        if not ruta_caribe:
            print("❌ No se encontró la ruta de Colombia Caribe (Vía Universidades)")
            print("   Ejecuta primero 'agregar_rutas_reales_bq_pco.py'")
            return

        print(f"✅ Rutas encontradas:")
        print(f"   🔵 Costa Azul (ID: {ruta_costa.id}) - {ruta_costa.nombre}")
        print(f"   🔴 Colombia Caribe (ID: {ruta_caribe.id}) - {ruta_caribe.nombre}")
        print("-"*70)

        # Reasignar TODOS los buses de Costa Azul
        buses_costa = Bus.query.filter_by(empresa='Costa Azul').all()
        for bus in buses_costa:
            bus.ruta_id = ruta_costa.id
            print(f"   ✅ {bus.bus_id} → Ruta VÍA AL MAR")

        # Reasignar TODOS los buses de Colombia Caribe
        buses_caribe = Bus.query.filter_by(empresa='Colombia Caribe').all()
        for bus in buses_caribe:
            bus.ruta_id = ruta_caribe.id
            print(f"   ✅ {bus.bus_id} → Ruta VÍA UNIVERSIDADES")

        db.session.commit()

        print("="*70)
        print(f"🎉 {len(buses_costa) + len(buses_caribe)} buses reasignados correctamente")
        print("   🔵 Costa Azul → Vía al Mar")
        print("   🔴 Colombia Caribe → Vía Universidades")
        print("="*70)

if __name__ == '__main__':
    reasignar_buses()