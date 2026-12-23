# chat_ruta.py
from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from models import db, MensajeChat

chat_ruta_bp = Blueprint('chat_ruta', __name__, url_prefix='/chat/ruta')

@chat_ruta_bp.route('/api/enviar/<int:ruta_id>', methods=['POST'])
@login_required
def enviar_mensaje(ruta_id):
    try:
        data = request.get_json()
        mensaje = data.get('mensaje', '').strip()
        if not mensaje:
            return jsonify({'error': 'Mensaje vacío'}), 400
        if len(mensaje) > 500:
            return jsonify({'error': 'Máximo 500 caracteres'}), 400

        nuevo = MensajeChat(
            usuario_id=current_user.id,
            ruta_id=ruta_id,
            mensaje=mensaje,
            tipo='ruta'
        )
        db.session.add(nuevo)
        db.session.commit()
        return jsonify({'status': 'ok', 'id': nuevo.id})
    except Exception as e:
        print("Error en chat_ruta/enviar:", e)
        return jsonify({'error': str(e)}), 500

@chat_ruta_bp.route('/api/mensajes/<int:ruta_id>')
@login_required
def get_mensajes(ruta_id):
    desde = request.args.get('desde', 0, type=int)
    mensajes = MensajeChat.query.filter(
        MensajeChat.ruta_id == ruta_id,
        MensajeChat.tipo == 'ruta',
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
    return jsonify({'mensajes': resultado})