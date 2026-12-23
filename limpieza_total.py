# limpieza_total.py
from app import create_app, db
from models import AlertaPanico, MensajeChat, SolicitudParada, Bus

app = create_app()
with app.app_context():
    print("🚀 Iniciando limpieza total de la base de datos...\n")

    # 1. Eliminar todas las alertas de pánico
    alertas = AlertaPanico.query.all()
    for a in alertas:
        db.session.delete(a)
    print(f"✅ Alertas de pánico eliminadas: {len(alertas)}")

    # 2. Eliminar todos los mensajes de chat
    mensajes = MensajeChat.query.all()
    for m in mensajes:
        db.session.delete(m)
    print(f"✅ Mensajes de chat eliminados: {len(mensajes)}")

    # 3. Eliminar todas las solicitudes de parada
    solicitudes = SolicitudParada.query.all()
    for s in solicitudes:
        db.session.delete(s)
    print(f"✅ Solicitudes de parada eliminadas: {len(solicitudes)}")

    # 4. Eliminar todos los buses
    buses = Bus.query.all()
    for b in buses:
        db.session.delete(b)
    print(f"✅ Buses eliminados: {len(buses)}")

    # Guardar los cambios
    db.session.commit()
    print("\n🎉 ¡LIMPIEZA COMPLETADA! Ahora puedes agregar nuevos buses sin errores.")