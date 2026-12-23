# admin.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, User, Bus, Ruta, PuntoRuta, SolicitudParada, AlertaPanico
from datetime import datetime
from functools import wraps
from app import check_session
from utils import generate_token, send_invitation_email   # ← Añade esta línea al inicio del archivo

admin = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Acceso denegado. Se requieren privilegios de administrador.')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

@admin.route('/')
@login_required
@check_session
@admin_required
def index():
    stats = {
        'usuarios_activos': User.query.filter_by(is_active=True).count(),
        'usuarios_pendientes': User.query.filter_by(is_active=False).count(),
        'buses_activos': Bus.query.filter_by(activo=True).count(),
        'rutas': Ruta.query.count(),
        'solicitudes_pendientes': SolicitudParada.query.filter_by(estado='pendiente').count()
    }
    return render_template('admin/dashboard.html', stats=stats)

@admin.route('/usuarios')
@login_required
@check_session
@admin_required
def usuarios():
    pendientes = User.query.filter_by(is_active=False).all()
    activos = User.query.filter_by(is_active=True).all()
    return render_template('admin/usuarios.html', pendientes=pendientes, activos=activos)

@admin.route('/activar-usuario/<int:user_id>')
@login_required
@check_session
@admin_required
def activar_usuario(user_id):
    user = User.query.get_or_404(user_id)
    user.is_active = True
    db.session.commit()
    flash(f'Usuario {user.email} activado')
    return redirect(url_for('admin.usuarios'))

@admin.route('/buses')
@login_required
@check_session
@admin_required
def buses():
    buses = Bus.query.all()
    rutas = Ruta.query.all()
    return render_template('admin/buses.html', buses=buses, rutas=rutas)

@admin.route('/buses/guardar', methods=['POST'])
@login_required
@check_session
@admin_required
def guardar_bus():
    bus_id = request.form.get('id')
    placa = request.form.get('placa', '').strip().upper()
    empresa = request.form.get('empresa')
    ruta_id = request.form.get('ruta_id') or None
    conductor_nombre = request.form.get('conductor')
    conductor_telefono = request.form.get('conductor_telefono')
    capacidad = request.form.get('capacidad', 40)
    activo = 'activo' in request.form

    # Validar campos obligatorios
    if not placa or not empresa:
        flash('La placa y la empresa son obligatorias.', 'error')
        return redirect(url_for('admin.buses'))

    # Verificar placa duplicada
    if bus_id:
        otro_bus = Bus.query.filter(Bus.placa == placa, Bus.id != int(bus_id)).first()
        if otro_bus:
            flash(f'La placa "{placa}" ya está registrada en el bus {otro_bus.bus_id}.', 'error')
            return redirect(url_for('admin.buses'))
    else:
        existe = Bus.query.filter_by(placa=placa).first()
        if existe:
            flash(f'La placa "{placa}" ya está registrada en el bus {existe.bus_id}.', 'error')
            return redirect(url_for('admin.buses'))

    # Crear o actualizar bus
    if bus_id:
        bus = Bus.query.get(int(bus_id))
        if not bus:
            flash('Bus no encontrado.', 'error')
            return redirect(url_for('admin.buses'))
        flash('Bus actualizado')

        # Si cambió el conductor, actualizar usuario conductor
        if bus.conductor != conductor_nombre:
            old_driver = User.query.filter_by(driver_bus_id=bus.id).first()
            if old_driver:
                old_driver.is_driver = False
                old_driver.driver_bus_id = None
    else:
        ultimo = Bus.query.order_by(Bus.id.desc()).first()
        nuevo_id = f"BUS{(ultimo.id + 1) if ultimo else 1:03d}"
        bus = Bus(bus_id=nuevo_id)
        db.session.add(bus)
        flash('Bus creado')

    # Guardar datos del bus
    bus.placa = placa
    bus.empresa = empresa
    bus.ruta_id = ruta_id
    bus.conductor = conductor_nombre
    bus.conductor_telefono = conductor_telefono
    bus.capacidad = capacidad
    bus.activo = activo

    db.session.flush()  # Obtener ID del bus

    # Crear o actualizar usuario conductor
    if conductor_nombre and conductor_telefono:
        username = conductor_nombre.lower().replace(' ', '.')
        driver_user = User.query.filter_by(driver_bus_id=bus.id).first()

        if not driver_user:
            base_username = username
            counter = 1
            while User.query.filter_by(username=username).first():
                username = f"{base_username}{counter}"
                counter += 1
            driver_user = User(
                username=username,
                email=f"{username}@conductor.local",
                is_driver=True,
                driver_bus_id=bus.id,
                is_active=True
            )
            db.session.add(driver_user)

        driver_user.set_password(conductor_telefono)

    db.session.commit()
    return redirect(url_for('admin.buses'))

@admin.route('/buses/eliminar/<int:bus_id>')
@login_required
@check_session
@admin_required
def eliminar_bus(bus_id):
    bus = Bus.query.get_or_404(bus_id)
    db.session.delete(bus)
    db.session.commit()
    flash('Bus eliminado')
    return redirect(url_for('admin.buses'))

@admin.route('/rutas')
@login_required
@check_session
@admin_required
def rutas():
    rutas = Ruta.query.all()
    print("\n" + "="*50)
    print(f"📌 RUTAS ENCONTRADAS: {len(rutas)}")
    print("="*50)
    for ruta in rutas:
        print(f"  🔹 ID: {ruta.id} - Nombre: {ruta.nombre} - Empresa: {ruta.empresa}")
        print(f"     Puntos: {len(ruta.puntos)}")
    print("="*50 + "\n")
    return render_template('admin/rutas.html', rutas=rutas)

@admin.route('/rutas/guardar', methods=['POST'])
@login_required
@check_session
@admin_required
def guardar_ruta():
    try:
        ruta_id = request.form.get('id')
        if ruta_id:
            ruta = Ruta.query.get(int(ruta_id))
            flash('Ruta actualizada correctamente')
        else:
            ruta = Ruta()
            db.session.add(ruta)
            flash('Ruta creada correctamente')
        ruta.nombre = request.form.get('nombre')
        ruta.empresa = request.form.get('empresa')
        ruta.descripcion = request.form.get('descripcion')
        ruta.color = request.form.get('color', '#3388ff')
        ruta.activa = 'activa' in request.form
        db.session.flush()
        if ruta_id:
            PuntoRuta.query.filter_by(ruta_id=ruta.id).delete()
        i = 0
        while f'punto_lat_{i}' in request.form:
            lat = float(request.form.get(f'punto_lat_{i}'))
            lng = float(request.form.get(f'punto_lng_{i}'))
            nombre = request.form.get(f'punto_nombre_{i}', '')
            es_parada = f'punto_parada_{i}' in request.form
            punto = PuntoRuta(
                ruta_id=ruta.id,
                latitud=lat,
                longitud=lng,
                orden=i,
                es_parada=es_parada,
                nombre_parada=nombre if nombre else None
            )
            db.session.add(punto)
            i += 1
        db.session.commit()
        return redirect(url_for('admin.rutas'))
    except Exception as e:
        db.session.rollback()
        flash(f'Error al guardar la ruta: {str(e)}')
        return redirect(url_for('admin.rutas'))

@admin.route('/rutas/eliminar/<int:ruta_id>')
@login_required
@check_session
@admin_required
def eliminar_ruta(ruta_id):
    ruta = Ruta.query.get_or_404(ruta_id)
    db.session.delete(ruta)
    db.session.commit()
    flash('Ruta eliminada correctamente')
    return redirect(url_for('admin.rutas'))

@admin.route('/api/ruta/<int:ruta_id>')
@login_required
@check_session
@admin_required
def get_ruta(ruta_id):
    ruta = Ruta.query.get_or_404(ruta_id)
    puntos = []
    for punto in ruta.puntos:
        puntos.append({
            'lat': punto.latitud,
            'lng': punto.longitud,
            'nombre': punto.nombre_parada,
            'es_parada': punto.es_parada,
            'orden': punto.orden
        })
    return jsonify({
        'id': ruta.id,
        'nombre': ruta.nombre,
        'empresa': ruta.empresa,
        'descripcion': ruta.descripcion,
        'color': ruta.color,
        'activa': ruta.activa,
        'puntos': puntos
    })

@admin.route('/solicitudes')
@login_required
@check_session
@admin_required
def solicitudes():
    solicitudes = SolicitudParada.query.order_by(SolicitudParada.fecha_solicitud.desc()).all()
    return render_template('admin/solicitudes.html', solicitudes=solicitudes)

@admin.route('/solicitud/<int:solicitud_id>/<estado>')
@login_required
@check_session
@admin_required
def actualizar_solicitud(solicitud_id, estado):
    solicitud = SolicitudParada.query.get_or_404(solicitud_id)
    solicitud.estado = estado
    solicitud.fecha_respuesta = datetime.utcnow()
    db.session.commit()
    flash(f'Solicitud #{solicitud_id} marcada como {estado}')
    return redirect(url_for('admin.solicitudes'))

@admin.route('/alertas-panico')
@login_required
@admin_required
def ver_alertas_panico():
    alertas = AlertaPanico.query.order_by(AlertaPanico.fecha.desc()).all()
    return render_template('admin/alertas_panico.html', alertas=alertas)

@admin.route('/alerta-panico/<int:alerta_id>/atender', methods=['POST'])
@login_required
@admin_required
def atender_alerta_panico(alerta_id):
    alerta = AlertaPanico.query.get_or_404(alerta_id)
    alerta.atendida = True
    alerta.atendida_por = current_user.id
    alerta.fecha_atencion = datetime.utcnow()
    alerta.notas = request.form.get('notas', '')
    db.session.commit()
    flash(f'Alerta #{alerta_id} marcada como atendida')
    return redirect(url_for('admin.ver_alertas_panico'))

@admin.route('/api/alertas-panico/nuevas')
@login_required
@admin_required
def api_nuevas_alertas():
    ultimo_id = request.args.get('ultimo_id', 0, type=int)
    nuevas = AlertaPanico.query.filter(
        AlertaPanico.atendida == False,
        AlertaPanico.id > ultimo_id
    ).order_by(AlertaPanico.id.asc()).all()
    return jsonify([{
        'id': a.id,
        'conductor': a.conductor.username,
        'bus': a.bus.bus_id,
        'fecha': a.fecha.strftime('%H:%M:%S'),
        'lat': a.latitud,
        'lng': a.longitud
    } for a in nuevas])



@admin.route('/enviar-invitacion/<int:user_id>')
@login_required
@check_session
@admin_required
def enviar_invitacion(user_id):
    user = User.query.get_or_404(user_id)
    if user.is_active:
        flash('El usuario ya está activo.')
        return redirect(url_for('admin.usuarios'))
    
    token = generate_token(user.email)
    send_invitation_email(user.email, token)
    flash(f'Invitación enviada a {user.email}.')
    return redirect(url_for('admin.usuarios'))