# agregar_rutas_reales_bq_pco.py
from app import create_app, db
from models import Ruta, PuntoRuta

def crear_rutas_reales():
    app = create_app()
    with app.app_context():
        print("🛤️ CREANDO RUTAS REALES BARRANQUILLA ↔ PUERTO COLOMBIA")
        print("="*70)
        
        # ===== RUTA 1: VÍA AL MAR (COSTA AZUL) =====
        # Más rápida, por la Autopista Paralela al Mar
        puntos_via_mar = [
            # Barranquilla (salida)
            {'lat': 10.9878, 'lng': -74.7889, 'nombre': 'Barranquilla Centro (Carrera 46)', 'parada': True},
            {'lat': 10.9920, 'lng': -74.7950, 'nombre': 'Calle 30 con Carrera 46', 'parada': False},
            {'lat': 11.0000, 'lng': -74.8100, 'nombre': 'Entrada a Vía al Mar', 'parada': False},
            {'lat': 11.0050, 'lng': -74.8250, 'nombre': 'Mirador', 'parada': False},
            {'lat': 11.0080, 'lng': -74.8500, 'nombre': 'La Playa (punto medio)', 'parada': False},
            {'lat': 11.0080, 'lng': -74.8800, 'nombre': 'Intersección con vía antigua', 'parada': False},
            {'lat': 11.0080, 'lng': -74.9100, 'nombre': 'Entrada a Puerto Colombia', 'parada': False},
            {'lat': 11.0080, 'lng': -74.9300, 'nombre': 'Malecón', 'parada': False},
            {'lat': 11.0080, 'lng': -74.9500, 'nombre': 'Puerto Colombia Muelle', 'parada': True},
        ]
        
        ruta_costa = Ruta(
            nombre='Barranquilla ↔ Puerto Colombia (Vía al Mar)',
            empresa='Costa Azul',
            descripcion='Ruta rápida por la Autopista Paralela al Mar. Recorrido: 21 km, ~28 minutos',
            color='#0066FF',  # Azul para Costa Azul
            activa=True
        )
        db.session.add(ruta_costa)
        db.session.flush()  # Para obtener el ID
        
        for i, punto in enumerate(puntos_via_mar):
            p = PuntoRuta(
                ruta_id=ruta_costa.id,
                latitud=punto['lat'],
                longitud=punto['lng'],
                orden=i,
                es_parada=punto['parada'],
                nombre_parada=punto['nombre'] if punto['parada'] else None
            )
            db.session.add(p)
        
        print(f"✅ Ruta VÍA AL MAR (Costa Azul) creada con {len(puntos_via_mar)} puntos")
        
        # ===== RUTA 2: VÍA ANTIGUA / UNIVERSIDADES (COLOMBIA CARIBE) =====
        # Pasa por el Corredor Universitario
        puntos_via_antigua = [
            # Barranquilla (salida)
            {'lat': 10.9878, 'lng': -74.7889, 'nombre': 'Barranquilla Centro', 'parada': True},
            {'lat': 10.9950, 'lng': -74.8000, 'nombre': 'Calle 30 con Carrera 38', 'parada': False},
            {'lat': 11.0020, 'lng': -74.8150, 'nombre': 'Intersección con Circunvalar', 'parada': False},
            {'lat': 11.0080, 'lng': -74.8300, 'nombre': 'Monte Carmelo', 'parada': False},
            
            # CORREDOR UNIVERSITARIO
            {'lat': 11.0120, 'lng': -74.8450, 'nombre': 'Universidad Antonio Nariño', 'parada': True},
            {'lat': 11.0150, 'lng': -74.8500, 'nombre': 'Universidad del Norte', 'parada': True},
            {'lat': 11.0140, 'lng': -74.8600, 'nombre': 'Otras universidades', 'parada': False},
            
            # Salida hacia Puerto Colombia
            {'lat': 11.0120, 'lng': -74.8750, 'nombre': 'Pradomar', 'parada': False},
            {'lat': 11.0100, 'lng': -74.8900, 'nombre': 'Salgar', 'parada': True},
            {'lat': 11.0090, 'lng': -74.9100, 'nombre': 'Intersección con autopista', 'parada': False},
            {'lat': 11.0080, 'lng': -74.9300, 'nombre': 'Malecón', 'parada': False},
            {'lat': 11.0080, 'lng': -74.9500, 'nombre': 'Puerto Colombia Muelle', 'parada': True},
        ]
        
        ruta_caribe = Ruta(
            nombre='Barranquilla ↔ Puerto Colombia (Vía Universidades)',
            empresa='Colombia Caribe',
            descripcion='Ruta panorámica por el Corredor Universitario y balnearios. Pasa por universidades, Pradomar y Salgar',
            color='#FF3333',  # Rojo para Colombia Caribe
            activa=True
        )
        db.session.add(ruta_caribe)
        db.session.flush()
        
        for i, punto in enumerate(puntos_via_antigua):
            p = PuntoRuta(
                ruta_id=ruta_caribe.id,
                latitud=punto['lat'],
                longitud=punto['lng'],
                orden=i,
                es_parada=punto['parada'],
                nombre_parada=punto['nombre'] if punto['parada'] else None
            )
            db.session.add(p)
        
        print(f"✅ Ruta VÍA UNIVERSIDADES (Colombia Caribe) creada con {len(puntos_via_antigua)} puntos")
        
        db.session.commit()
        print("="*70)
        print("🎉 RUTAS REALES CREADAS EXITOSAMENTE")
        print("   🔵 Costa Azul: Vía al Mar (rápida, por la costa)")
        print("   🔴 Colombia Caribe: Vía Universidades (pasa por universidades y balnearios)")
        print("="*70)
        print("\n📊 DATOS REALES:")
        print("   - Distancia total: 21 km")
        print("   - Tiempo estimado: 28 minutos")
        print("   - Vía principal: Ruta 90A")

if __name__ == '__main__':
    crear_rutas_reales()