# utils.py
from itsdangerous import URLSafeTimedSerializer
from flask_mail import Mail, Message
from flask import current_app, url_for

mail = Mail()

def generate_token(email):
    """Genera token único para invitación o reset de contraseña"""
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    return serializer.dumps(email, salt='email-confirm')

def verify_token(token, expiration=3600):
    """Verifica token y devuelve el email si es válido"""
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    try:
        email = serializer.loads(token, salt='email-confirm', max_age=expiration)
    except:
        return None
    return email

def send_invitation_email(email, token):
    """Envía correo con enlace para completar registro"""
    link = url_for('auth.completar_registro', token=token, _external=True)
    msg = Message('Invitación para crear tu cuenta',
                  sender=current_app.config['MAIL_DEFAULT_SENDER'],
                  recipients=[email])
    msg.body = f"""Hola,

Has sido invitado a registrarte en el Sistema de Buses.
Para completar tu registro, haz clic en el siguiente enlace (válido por 1 hora):

{link}

Si no solicitaste esta invitación, ignora este correo.

Saludos,
Equipo de Transporte"""
    mail.send(msg)

def send_reset_email(email, token):
    """Envía correo para restablecer contraseña"""
    link = url_for('auth.reset_password', token=token, _external=True)
    msg = Message('Recuperación de contraseña',
                  sender=current_app.config['MAIL_DEFAULT_SENDER'],
                  recipients=[email])
    msg.body = f"""Para restablecer tu contraseña, haz clic en el siguiente enlace (válido por 1 hora):

{link}

Si no solicitaste este cambio, ignora este correo.

Saludos,
Equipo de Transporte"""
    mail.send(msg)