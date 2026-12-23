# session_manager.py
from flask import session
from flask_login import current_user
from models import db, User, Bus  # ← Agregamos Bus aquí
from datetime import datetime
import secrets
import logging
from datetime import datetime, timedelta

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def generate_session_token():
    """Genera un token único para la sesión"""
    return secrets.token_urlsafe(32)

def check_duplicate_session(user_id, new_token):
    """
    Verifica si ya hay una sesión activa para el usuario
    Retorna True si hay conflicto (otra sesión activa)
    """
    user = User.query.get(user_id)
    
    if not user:
        return False
    
    if user.session_token and user.session_token != new_token:
        logger.warning(f"⚠️ Conflicto de sesión detectado para usuario {user.username}")
        return True
    return False

def notify_session_conflict(user, old_ip, new_ip):
    """
    Envía notificaciones sobre sesión duplicada
    Por ahora solo registra en consola, después implementaremos emails/SMS
    """
    print("\n" + "="*60)
    print("🚨 ALERTA DE SEGURIDAD: SESIÓN DUPLICADA")
    print("="*60)
    print(f"👤 Usuario: {user.username} ({user.email})")
    print(f"📱 Es conductor: {'Sí' if user.is_driver else 'No'}")
    if user.is_driver and user.driver_bus_id:
        bus = Bus.query.get(user.driver_bus_id)
        if bus:
            print(f"🚌 Bus: {bus.bus_id} - {bus.placa}")
    print(f"🖥️  IP anterior: {old_ip}")
    print(f"🖥️  IP nueva: {new_ip}")
    print(f"⏰ Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60 + "\n")
    
    # TODO: Enviar email al conductor
    # TODO: Enviar SMS al conductor
    # TODO: Notificar al admin por WebSocket
    # TODO: Guardar en base de datos para auditoría
    
    logger.info(f"Notificación de sesión duplicada enviada para {user.username}")

def notify_admin_session_conflict(user, old_ip, new_ip):
    """Notifica al administrador sobre el conflicto de sesión"""
    print("\n" + "="*60)
    print("👮 NOTIFICACIÓN PARA ADMINISTRADOR")
    print("="*60)
    print(f"👤 Usuario con sesión duplicada: {user.username}")
    print(f"📧 Email: {user.email}")
    print(f"🖥️  IP anterior: {old_ip}")
    print(f"🖥️  IP nueva: {new_ip}")
    print(f"⏰ Hora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60 + "\n")
    
    # TODO: Guardar en tabla de auditoría
    # TODO: Enviar email al admin
    # TODO: Mostrar en panel de admin

def cleanup_expired_sessions():
    """
    Limpia tokens de sesión expirados (más de 24 horas sin actividad)
    Debería ejecutarse periódicamente
    """
    try:
        cutoff = datetime.utcnow() - timedelta(hours=24)
        expired = User.query.filter(
            User.last_login_at < cutoff,
            User.session_token.isnot(None)
        ).all()
        
        for user in expired:
            logger.info(f"Limpiando sesión expirada de {user.username}")
            user.session_token = None
        
        if expired:
            db.session.commit()
            logger.info(f"✅ {len(expired)} sesiones expiradas limpiadas")
    except Exception as e:
        logger.error(f"Error limpiando sesiones expiradas: {e}")
        db.session.rollback()

def get_active_sessions():
    """Retorna lista de usuarios con sesión activa (últimas 24 horas)"""
    from datetime import timedelta
    
    cutoff = datetime.utcnow() - timedelta(hours=24)
    active_users = User.query.filter(
        User.session_token.isnot(None),
        User.last_login_at > cutoff
    ).all()
    
    return active_users

def invalidate_user_sessions(user_id):
    """Invalida todas las sesiones de un usuario (útil para cambios de contraseña)"""
    user = User.query.get(user_id)
    if user:
        old_token = user.session_token
        user.session_token = None
        db.session.commit()
        logger.info(f"✅ Sesiones invalidadas para {user.username} (token anterior: {old_token})")
        return True
    return False

# Para pruebas rápidas
if __name__ == "__main__":
    print("🧪 Probando módulo de gestión de sesiones...")
    print(f"Token de prueba: {generate_session_token()}")
    print("✅ Módulo cargado correctamente")