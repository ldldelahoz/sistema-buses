# models.py
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    session_token = db.Column(db.String(100), unique=True)
    last_login_ip = db.Column(db.String(50))
    last_login_at = db.Column(db.DateTime)
    is_driver = db.Column(db.Boolean, default=False)
    driver_bus_id = db.Column(db.Integer, db.ForeignKey('buses.id'), nullable=True)
    chat_baneado = db.Column(db.Boolean, default=False)
    chat_baneado_hasta = db.Column(db.DateTime, nullable=True)
    motivo_baneo = db.Column(db.String(200), nullable=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Bus(db.Model):
    __tablename__ = 'buses'
    id = db.Column(db.Integer, primary_key=True)
    bus_id = db.Column(db.String(50), unique=True, nullable=False)
    placa = db.Column(db.String(20), unique=True, nullable=False)
    empresa = db.Column(db.String(50), nullable=False)
    ruta_id = db.Column(db.Integer, db.ForeignKey('rutas.id'), nullable=True)
    conductor = db.Column(db.String(100))
    conductor_telefono = db.Column(db.String(20))
    capacidad = db.Column(db.Integer, default=40)
    latitud = db.Column(db.Float, default=10.9878)
    longitud = db.Column(db.Float, default=-74.7889)
    last_update = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    activo = db.Column(db.Boolean, default=True)
    velocidad = db.Column(db.Float, default=0)
    direccion = db.Column(db.Integer, default=0)   # NUEVO: 0=normal, 1=invertida

class Ruta(db.Model):
    __tablename__ = 'rutas'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    empresa = db.Column(db.String(50), nullable=False)
    descripcion = db.Column(db.Text)
    color = db.Column(db.String(20), default='#3388ff')
    activa = db.Column(db.Boolean, default=True)
    puntos = db.relationship('PuntoRuta', backref='ruta', cascade='all, delete-orphan')
    buses = db.relationship('Bus', backref='ruta_asignada', lazy=True)

class PuntoRuta(db.Model):
    __tablename__ = 'puntos_ruta'
    id = db.Column(db.Integer, primary_key=True)
    ruta_id = db.Column(db.Integer, db.ForeignKey('rutas.id'), nullable=False)
    latitud = db.Column(db.Float, nullable=False)
    longitud = db.Column(db.Float, nullable=False)
    orden = db.Column(db.Integer, nullable=False)
    es_parada = db.Column(db.Boolean, default=False)
    nombre_parada = db.Column(db.String(100))

class SolicitudParada(db.Model):
    __tablename__ = 'solicitudes_parada'
    id = db.Column(db.Integer, primary_key=True)
    bus_id = db.Column(db.Integer, db.ForeignKey('buses.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    latitud = db.Column(db.Float, nullable=False)
    longitud = db.Column(db.Float, nullable=False)
    fecha_solicitud = db.Column(db.DateTime, default=datetime.utcnow)
    estado = db.Column(db.String(20), default='pendiente')
    fecha_respuesta = db.Column(db.DateTime)
    bus = db.relationship('Bus', backref='solicitudes')
    usuario = db.relationship('User', backref='solicitudes')

class MensajeChat(db.Model):
    __tablename__ = 'mensajes_chat'
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    ruta_id = db.Column(db.Integer, db.ForeignKey('rutas.id'), nullable=True)
    mensaje = db.Column(db.Text, nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    tipo = db.Column(db.String(20), default='publico')
    destinatario_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    usuario = db.relationship('User', foreign_keys=[usuario_id], backref='mensajes_enviados')
    destinatario = db.relationship('User', foreign_keys=[destinatario_id], backref='mensajes_recibidos')
    ruta = db.relationship('Ruta', backref='mensajes_chat')

class AlertaPanico(db.Model):
    __tablename__ = 'alertas_panico'
    id = db.Column(db.Integer, primary_key=True)
    conductor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    bus_id = db.Column(db.Integer, db.ForeignKey('buses.id'), nullable=False)
    latitud = db.Column(db.Float, nullable=False)
    longitud = db.Column(db.Float, nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    atendida = db.Column(db.Boolean, default=False)
    atendida_por = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    fecha_atencion = db.Column(db.DateTime, nullable=True)
    notas = db.Column(db.Text, nullable=True)
    conductor = db.relationship('User', foreign_keys=[conductor_id], backref='alertas_enviadas')
    bus = db.relationship('Bus', backref='alertas')
    admin = db.relationship('User', foreign_keys=[atendida_por], backref='alertas_atendidas')
class Invitacion(db.Model):
    __tablename__ = 'invitaciones'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=False)
    token = db.Column(db.String(200), nullable=False)
    expiracion = db.Column(db.DateTime, default=datetime.utcnow)
    usado = db.Column(db.Boolean, default=False)