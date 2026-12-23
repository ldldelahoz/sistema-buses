# init_db.py
from app import create_app, db
from models import User, Bus, Ruta, PuntoRuta
import random

def init_database():
    app = create_app()
    with app.app_context():
        print("🚀 Inicializando base de datos...")
        
        # Crear tablas
        db.drop_all()
        db.create_all()
        print("✅ Tablas creadas")
        
        # Crear admin
        admin = User(
            email='admin@buses.com',
            username='admin',
            is_admin=True,
            is_active=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
        print("✅ Admin creado: admin@buses.com / admin123")
        
        # Crear usuario de prueba
        usuario = User(
            email='usuario@test.com',
            username='usuario',
            is_active=True
        )
        usuario.set_password('usuario123')
        db.session.add(usuario)
        print("✅ Usuario creado: usuario@test.com / usuario123")
        
        # Crear rutas (4 rutas existentes)
        rutas_data = [
            {
                'nombre': 'Ruta Centro - Costa Azul',
                'empresa': 'Costa Azul',
                'color': '#0066FF',
                'puntos': [
                    (10.9878, -74.7889, 'Centro', True),
                    (10.9950, -74.8000, 'Calle 30', False),
                    (11.0020, -74.8100, 'Universidad', True),
                    (11.0080, -74.8200, 'Terminal', True),
                    (11.0020, -74.8250, 'Hospital', False),
                    (10.9950, -74.8300, 'Mall', True),
                    (10.9878, -74.7889, 'Centro', True),
                ]
            },
            {
                'nombre': 'Ruta Norte - Costa Azul',
                'empresa': 'Costa Azul',
                'color': '#3399FF',
                'puntos': [
                    (11.0150, -74.8200, 'Norte', True),
                    (11.0220, -74.8250, 'Plaza', False),
                    (11.0280, -74.8300, 'Centro Comercial', True),
                    (11.0250, -74.8400, 'Colegio', False),
                    (11.0180, -74.8450, 'Parada Norte', True),
                    (11.0100, -74.8350, 'Estadio', False),
                    (11.0050, -74.8250, 'Mercado', True),
                    (11.0150, -74.8200, 'Norte', True),
                ]
            },
            {
                'nombre': 'Ruta Sur - Colombia Caribe',
                'empresa': 'Colombia Caribe',
                'color': '#FF3333',
                'puntos': [
                    (10.9550, -74.7900, 'Sur', True),
                    (10.9450, -74.7850, 'Parque Sur', False),
                    (10.9400, -74.7750, 'Mercado', True),
                    (10.9350, -74.7650, 'Hospital Sur', False),
                    (10.9420, -74.7600, 'Estación', True),
                    (10.9500, -74.7700, 'Colegio Sur', False),
                    (10.9580, -74.7800, 'Plaza Sur', True),
                    (10.9550, -74.7900, 'Sur', True),
                ]
            },
            {
                'nombre': 'Ruta Oriente - Colombia Caribe',
                'empresa': 'Colombia Caribe',
                'color': '#FF6666',
                'puntos': [
                    (10.9800, -74.7600, 'Oriente', True),
                    (10.9880, -74.7500, 'Universidad Oriente', False),
                    (10.9950, -74.7450, 'Centro Comercial', True),
                    (11.0020, -74.7400, 'Parque Oriente', False),
                    (11.0080, -74.7500, 'Hospital', True),
                    (11.0050, -74.7600, 'Estadio', False),
                    (10.9950, -74.7700, 'Mercado', True),
                    (10.9850, -74.7650, 'Plaza', False),
                    (10.9800, -74.7600, 'Oriente', True),
                ]
            }
        ]
        
        # Crear rutas primero
        for ruta_data in rutas_data:
            ruta = Ruta(
                nombre=ruta_data['nombre'],
                empresa=ruta_data['empresa'],
                color=ruta_data['color']
            )
            db.session.add(ruta)
            db.session.flush()
            
            for i, (lat, lng, nombre, es_parada) in enumerate(ruta_data['puntos']):
                punto = PuntoRuta(
                    ruta_id=ruta.id,
                    latitud=lat,
                    longitud=lng,
                    orden=i,
                    es_parada=es_parada,
                    nombre_parada=nombre if es_parada else None
                )
                db.session.add(punto)
        
        db.session.commit()  # Guardar rutas antes de usarlas
        print("✅ Rutas creadas")
        
        # ===== AHORA CREAR 40 BUSES (YA CON RUTAS DISPONIBLES) =====
        print("🚌 Creando 40 buses...")
        
        # Obtener rutas después de crearlas
        rutas_por_empresa = {
            'Costa Azul': Ruta.query.filter_by(empresa='Costa Azul').all(),
            'Colombia Caribe': Ruta.query.filter_by(empresa='Colombia Caribe').all()
        }
        
        # 20 buses para Costa Azul
        for i in range(1, 21):
            bus = Bus(
                bus_id=f'CA{i:03d}',
                placa=f'ABC-{100+i}',
                empresa='Costa Azul',
                ruta_id=random.choice(rutas_por_empresa['Costa Azul']).id,
                conductor=f'Conductor Costa {i}',
                conductor_telefono=f'300{1000000+i}',
                capacidad=40,
                activo=True
            )
            db.session.add(bus)
        
        # 20 buses para Colombia Caribe
        for i in range(1, 21):
            bus = Bus(
                bus_id=f'CC{i:03d}',
                placa=f'XYZ-{200+i}',
                empresa='Colombia Caribe',
                ruta_id=random.choice(rutas_por_empresa['Colombia Caribe']).id,
                conductor=f'Conductor Caribe {i}',
                conductor_telefono=f'301{2000000+i}',
                capacidad=40,
                activo=True
            )
            db.session.add(bus)
        
        db.session.commit()
        print("✅ 40 buses creados (20 por empresa)")
        
        print("\n" + "="*50)
        print("✅ BASE DE DATOS INICIALIZADA CORRECTAMENTE")
        print("="*50)

if __name__ == '__main__':
    init_database()