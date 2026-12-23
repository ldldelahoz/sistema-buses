# arreglar_buses.py
import random
from app import create_app, db
from models import Bus, Ruta, PuntoRuta, User

BUSES_POR_EMPRESA = 5  # Cantidad mínima de buses activos por empresa

def obtener_ruta_valida(empresa):
    ruta = Ruta.query.filter_by(empresa=empresa, activa=True).first()
    if not ruta:
        ruta = Ruta.query.filter_by(empresa=empresa).first()

    if not ruta:
        # Crear ruta básica si no hay ninguna
        color = '#0066FF' if empresa == 'Costa Azul' else '#FF3333'
        ruta = Ruta(
            nombre=f'Ruta Principal - {empresa}',
            empresa=empresa,
            descripcion='Ruta creada automáticamente',
            color=color,
            activa=True
        )
        db.session.add(ruta)
        db.session.flush()

    # Si la ruta no tiene puntos, agregarle puntos base
    if not ruta.puntos:
        if empresa == 'Costa Azul':
            pts = [
                (10.9878, -74.7889),
                (10.9950, -74.8000),
                (11.0020, -74.8100),
                (11.0080, -74.8200),
                (10.9950, -74.8300),
                (10.9878, -74.7889),
            ]
        else:
            pts = [
                (10.9550, -74.7900),
                (10.9450, -74.7850),
                (10.9400, -74.7750),
                (10.9500, -74.7700),
                (10.9580, -74.7800),
                (10.9550, -74.7900),
            ]
        for i, (lat, lng) in enumerate(pts):
            db.session.add(PuntoRuta(
                ruta_id=ruta.id,
                latitud=lat,
                longitud=lng,
                orden=i,
                es_parada=(i in (0, len(pts)-1)),
                nombre_parada='Parada inicial' if i == 0 else None
            ))
        db.session.flush()

    return ruta

def arreglar():
    app = create_app()
    with app.app_context():
        print("🚌 REVISANDO BUSES Y RUTAS...")
        print("=" * 50)

        for empresa, prefijo in [('Costa Azul', 'CA'), ('Colombia Caribe', 'CC')]:
            ruta = obtener_ruta_valida(empresa)
            rutas_empresa = Ruta.query.filter_by(empresa=empresa).all()

            # Reactivar / asignar ruta a buses existentes
            existentes = Bus.query.filter_by(empresa=empresa).all()
            for bus in existentes:
                if not bus.activo:
                    bus.activo = True
                if not bus.ruta_id:
                    bus.ruta_id = ruta.id

            # Crear buses si faltan
            faltan = BUSES_POR_EMPRESA - len(existentes)
            if faltan > 0:
                print(f"➕ Faltan {faltan} buses de {empresa}. Creando...")
                for i in range(1, faltan + 1):
                    bus_id = f"{prefijo}{i:03d}"
                    # Si ya existe ese bus_id (inactivo o de otra empresa), actualizarlo
                    bus = Bus.query.filter_by(bus_id=bus_id).first()
                    if bus:
                        bus.empresa = empresa
                        bus.activo = True
                        bus.ruta_id = ruta.id
                    else:
                        # Asegurar placa única
                        placa = f"ARR-{prefijo}{i:02d}"
                        if Bus.query.filter_by(placa=placa).first():
                            placa = f"ARR-{prefijo}{random.randint(100,999)}"

                        primer_punto = sorted(ruta.puntos, key=lambda p: p.orden)[0] if ruta.puntos else None
                        lat = primer_punto.latitud if primer_punto else (10.9878 if empresa == 'Costa Azul' else 10.9550)
                        lng = primer_punto.longitud if primer_punto else (-74.7889 if empresa == 'Costa Azul' else -74.7900)

                        bus = Bus(
                            bus_id=bus_id,
                            placa=placa,
                            empresa=empresa,
                            ruta_id=ruta.id,
                            conductor=f"Conductor {prefijo}{i}",
                            conductor_telefono=f"300{prefix_num(empresa)}{i:04d}",
                            capacidad=40,
                            latitud=lat,
                            longitud=lng,
                            activo=True,
                            velocidad=30
                        )
                        db.session.add(bus)
                    db.session.flush()

                    # Opcional: crear usuario conductor si no existe
                    username = f"conductor.{bus_id.lower()}"
                    if not User.query.filter_by(username=username).first():
                        u = User(
                            username=username,
                            email=f"{username}@conductor.local",
                            is_driver=True,
                            driver_bus_id=bus.id,
                            is_active=True
                        )
                        u.set_password(bus.conductor_telefono or '123456')
                        db.session.add(u)

            print(f"✅ {empresa}: {Bus.query.filter_by(empresa=empresa, activo=True).count()} buses activos")

        db.session.commit()
        print("=" * 50)
        print("🎉 LISTO. Ahora reinicia Flask y el simulador.")

def prefix_num(empresa):
    return '1' if empresa == 'Costa Azul' else '2'

if __name__ == '__main__':
    arreglar()