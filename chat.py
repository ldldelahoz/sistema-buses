# chat.py
from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
from models import db, User, MensajeChat
from datetime import datetime, timedelta

chat_bp = Blueprint('chat', __name__, url_prefix='/chat')

@chat_bp.route('/')
@login_required
def index():
    """Página principal del chat general"""
    mensajes = MensajeChat.query.filter_by(tipo='general').order_by(MensajeChat.fecha.desc()).limit(50).all()
    mensajes.reverse()
    
    ultimos_5min = datetime.utcnow() - timedelta(minutes=5)
    usuarios_online = User.query.filter(
        User.last_login_at > ultimos_5min,
        User.is_active == True
    ).all()
    
    return render_template('chat/index.html', 
                         mensajes=mensajes,
                         usuarios_online=usuarios_online)

@chat_bp.route('/api/mensajes', methods=['GET'])
@login_required
def get_mensajes():
    desde = request.args.get('desde', 0, type=int)
    
    mensajes = MensajeChat.query.filter(
        MensajeChat.tipo == 'general',
        MensajeChat.id > desde
    ).order_by(MensajeChat.fecha.asc()).limit(50).all()
    
    resultado = []
    for m in mensajes:
        resultado.append({
            'id': m.id,
            'usuario': m.usuario.username,
            'mensaje': m.mensaje,
            'fecha': m.fecha.strftime('%H:%M:%S'),
            'rol': 'admin' if m.usuario.is_admin else 'conductor' if m.usuario.is_driver else 'usuario'
        })
    
    ultimo_id = mensajes[-1].id if mensajes else desde
    return jsonify({'mensajes': resultado, 'ultimo_id': ultimo_id})

@chat_bp.route('/api/enviar', methods=['POST'])
@login_required
def enviar_mensaje():
    data = request.json
    mensaje = data.get('mensaje', '').strip()
    
    if not mensaje:
        return jsonify({'error': 'Mensaje vacío'}), 400
    
    if len(mensaje) > 500:
        return jsonify({'error': 'Mensaje muy largo (máx 500 caracteres)'}), 400
    
    nuevo = MensajeChat(
        usuario_id=current_user.id,
        mensaje=mensaje,
        tipo='general'
    )
    
    db.session.add(nuevo)
    db.session.commit()
    
    current_user.last_login_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({
        'status': 'ok',
        'id': nuevo.id,
        'fecha': nuevo.fecha.strftime('%H:%M:%S')
    })

@chat_bp.route('/api/usuarios-online')
@login_required
def usuarios_online():
    ultimos_5min = datetime.utcnow() - timedelta(minutes=5)
    usuarios = User.query.filter(
        User.last_login_at > ultimos_5min,
        User.is_active == True
    ).all()
    
    resultado = []
    for u in usuarios:
        resultado.append({
            'username': u.username,
            'rol': 'admin' if u.is_admin else 'conductor' if u.is_driver else 'usuario'
        })
    
    return jsonify({'usuarios': resultado})