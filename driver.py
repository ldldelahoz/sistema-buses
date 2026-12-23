# driver.py
import os
from flask import Blueprint, render_template, redirect, url_for, flash, jsonify, request
from flask_login import login_required, current_user
from models import db, Bus, SolicitudParada, Ruta, AlertaPanico
from datetime import datetime
from functools import wraps

driver_bp = Blueprint('driver', __name__, url_prefix='/driver')

def driver_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_driver:
            flash('Acceso denegado. Esta área es solo para conductores.')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

@driver_bp.route('/')
@login_required
@driver_required
def panel():
    bus = Bus.query.get(current_user.driver_bus_id)
    if not bus:
        flash('No tienes un bus asignado. Contacta al administrador.')
        return redirect(url_for('index'))
    
    ruta_id = bus.ruta_asignada.id if bus.ruta_asignada else 0
    solicitudes = SolicitudParada.query.filter_by(bus_id=bus.id, estado='pendiente').order_by(SolicitudParada.fecha_solicitud.desc()).all()
    historial = SolicitudParada.query.filter_by(bus_id=bus.id).filter(SolicitudParada.estado != 'pendiente').order_by(SolicitudParada.fecha_solicitud.desc()).limit(10).all()
    buses_empresa = Bus.query.filter_by(empresa=bus.empresa, activo=True).all()
    rutas = Ruta.query.filter_by(empresa=bus.empresa, activa=True).all()
    
    return render_template('driver/panel.html',
                           bus=bus,
                           solicitudes=solicitudes,
                           historial=historial,
                           buses_empresa=buses_empresa,
                           rutas=rutas,
                           empresa=bus.empresa,
                           google_maps_api_key=os.getenv('GOOGLE_MAPS_API_KEY', ''),
                           ruta_id=ruta_id)

@driver_bp.route('/responder/<int:solicitud_id>/<estado>')
@login_required
@driver_required
def responder_solicitud(solicitud_id, estado):
    solicitud = SolicitudParada.query.get_or_404(solicitud_id)
    if solicitud.bus_id != current_user.driver_bus_id:
        flash('No autorizado')
        return redirect(url_for('driver.panel'))
    solicitud.estado = estado
    solicitud.fecha_respuesta = datetime.utcnow()
    db.session.commit()
    flash(f'Solicitud #{solicitud_id} marcada como {estado}')
    return redirect(url_for('driver.panel'))

@driver_bp.route('/mapa')
@login_required
@driver_required
def ver_mapa():
    bus = Bus.query.get(current_user.driver_bus_id)
    if bus:
        return redirect(url_for('mapa', empresa=bus.empresa))
    return redirect(url_for('driver.panel'))

# ==================================================
#               BOTÓN DE PÁNICO
# ==================================================
@driver_bp.route('/api/panico', methods=['POST'])
@login_required
@driver_required
def enviar_alerta_panico():
    try:
        bus = Bus.query.get(current_user.driver_bus_id)
        if not bus:
            return jsonify({'error': 'No tienes un bus asignado'}), 400

        data = request.get_json()
        latitud = data.get('latitud', bus.latitud)
        longitud = data.get('longitud', bus.longitud)

        alerta = AlertaPanico(
            conductor_id=current_user.id,
            bus_id=bus.id,
            latitud=latitud,
            longitud=longitud
        )
        db.session.add(alerta)
        db.session.commit()

        print(f"🚨 Alerta de pánico de {current_user.username} (Bus {bus.bus_id})")
        return jsonify({'status': 'ok', 'alerta_id': alerta.id, 'mensaje': 'Alerta enviada. Recibirás ayuda pronto.'})
    except Exception as e:
        print("❌ Error en /driver/api/panico:", e)
        return jsonify({'error': str(e)}), 500

@driver_bp.route('/api/panico/estado')
@login_required
@driver_required
def verificar_estado_panico():
    alerta_activa = AlertaPanico.query.filter_by(conductor_id=current_user.id, atendida=False).first()
    return jsonify({'activa': alerta_activa is not None})


@driver_bp.route('/api/reverse_route', methods=['POST'])
@login_required
@driver_required
def reverse_route():
    bus = Bus.query.get(current_user.driver_bus_id)
    if not bus:
        return jsonify({'error': 'Bus no asignado'}), 400
    # Cambiar dirección: 0 -> 1, 1 -> 0
    bus.direccion = 1 - bus.direccion
    db.session.commit()
    return jsonify({'status': 'ok', 'direccion': bus.direccion})