# auth.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import or_
from datetime import datetime
from models import db, User, Invitacion
from utils import generate_token, verify_token, send_invitation_email, send_reset_email
from session_manager import generate_session_token

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.is_driver:
            return redirect(url_for('driver.panel'))
        return redirect(url_for('index'))

    if request.method == 'POST':
        login_input = request.form.get('email', '').strip()
        password = request.form.get('password')
        remember = True if request.form.get('remember') else False

        # Buscar por email o por nombre de usuario
        user = User.query.filter(
            or_(User.email == login_input.lower(), User.username == login_input)
        ).first()

        if not user or not user.check_password(password):
            flash('Credenciales incorrectas')
            return redirect(url_for('auth.login'))

        if not user.is_active:
            flash('Tu cuenta está pendiente de aprobación. Revisa tu correo para activarla.')
            return redirect(url_for('auth.login'))

        # Generar token único de sesión (esto cierra sesiones anteriores)
        token = generate_session_token()
        user.session_token = token
        user.last_login_at = datetime.utcnow()
        user.last_login_ip = request.remote_addr
        db.session.commit()

        # Guardar el token también en la sesión de Flask
        session['session_token'] = token
        login_user(user, remember=remember)

        if user.is_driver:
            return redirect(url_for('driver.panel'))
        return redirect(url_for('index'))

    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()

        if User.query.filter_by(email=email).first():
            flash('El correo ya está registrado. Si olvidaste tu contraseña, usa la recuperación.')
            return redirect(url_for('auth.login'))

        # Generar username único temporal
        base_username = email.split('@')[0]
        username = base_username
        counter = 1
        while User.query.filter_by(username=username).first():
            username = f"{base_username}{counter}"
            counter += 1

        # Crear usuario pendiente (inactivo)
        user = User(email=email,
                    username=username,
                    is_active=False,
                    is_driver=False)
        user.set_password('')
        db.session.add(user)
        db.session.commit()

        flash('Registro solicitado. Espera la aprobación del administrador.')
        return redirect(url_for('auth.login'))

    return render_template('register.html')

@auth_bp.route('/completar-registro/<token>', methods=['GET', 'POST'])
def completar_registro(token):
    email = verify_token(token, expiration=3600)
    if not email:
        flash('El enlace ha expirado o es inválido. Solicita una nueva invitación.')
        return redirect(url_for('auth.login'))

    user = User.query.filter_by(email=email).first()
    if not user or user.is_active:
        flash('Usuario ya activado o no existe.')
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if not username or not password:
            flash('Debes completar todos los campos.')
            return render_template('completar_registro.html', token=token)

        user.username = username
        user.set_password(password)
        user.is_active = True
        db.session.commit()

        flash('Cuenta activada. Ya puedes iniciar sesión.')
        return redirect(url_for('auth.login'))

    return render_template('completar_registro.html', token=token)

@auth_bp.route('/reset-password', methods=['GET', 'POST'])
def reset_password_request():
    if request.method == 'POST':
        email = request.form.get('email')
        user = User.query.filter_by(email=email).first()
        if user:
            token = generate_token(email)
            send_reset_email(email, token)
            flash('Se ha enviado un enlace de recuperación a tu correo.')
        else:
            flash('Si el correo está registrado, recibirás un enlace de recuperación.')
        return redirect(url_for('auth.login'))
    return render_template('solicitar_reset.html')

@auth_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    email = verify_token(token, expiration=3600)
    if not email:
        flash('El enlace ha expirado o es inválido.')
        return redirect(url_for('auth.reset_password_request'))

    user = User.query.filter_by(email=email).first()
    if not user:
        flash('Usuario no encontrado.')
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        password = request.form.get('password')
        if not password:
            flash('La contraseña no puede estar vacía.')
            return render_template('reset_password.html', token=token)
        user.set_password(password)
        db.session.commit()
        flash('Contraseña actualizada. Ya puedes iniciar sesión.')
        return redirect(url_for('auth.login'))

    return render_template('reset_password.html', token=token)

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    session.clear()
    return redirect(url_for('index'))