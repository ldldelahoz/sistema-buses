# app.py
from flask import Flask, render_template, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, current_user, login_required
from dotenv import load_dotenv
import os
from datetime import datetime
from functools import wraps
from flask import session, flash, redirect, url_for
from flask_login import current_user, logout_user

load_dotenv()

# Importar modelos
from models import db, User, Bus, Ruta, PuntoRuta, SolicitudParada

# Inicializar extensiones
login_manager = LoginManager()

# Decorador para verificar sesiones activas
def check_session(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.is_authenticated:
            session_token = session.get('session_token')
            if session_token != current_user.session_token:
                print(f"⚠️ Conflicto de sesión detectado para {current_user.username}")
                logout_user()
                session.clear()
                flash('⚠️ Tu sesión fue cerrada porque alguien más inició sesión con tu cuenta desde otro dispositivo.')
                return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def create_app():
    app = Flask(__name__)
    
    # Configuración general
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///buses.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Inicializar extensiones
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    
    # Cargar usuario
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Contexto para templates
    @app.context_processor
    def inject_google_maps_key():
        return dict(google_maps_api_key=os.getenv('GOOGLE_MAPS_API_KEY', ''))
    
    # Registrar blueprints
    from auth import auth_bp
    app.register_blueprint(auth_bp)
    
    from admin import admin as admin_blueprint
    app.register_blueprint(admin_blueprint)

    from driver import driver_bp
    app.register_blueprint(driver_bp)

    from chat import chat_bp
    app.register_blueprint(chat_bp)
    
    from chat_ruta import chat_ruta_bp
    app.register_blueprint(chat_ruta_bp)
    
    # Ruta principal
    @app.route('/')
    def index():
        return render_template('index.html')
    
    # Ruta del mapa
    @app.route('/mapa/<empresa>')
    @login_required
    @check_session
    def mapa(empresa):
        if empresa not in ['Costa Azul', 'Colombia Caribe']:
            return "Empresa no válida", 404
        return render_template('mapa.html', empresa=empresa)
    
    # API Endpoints
    @app.route('/api/buses')
    def api_buses():
        empresa = request.args.get('empresa', 'todas')
        
        if empresa != 'todas':
            buses = Bus.query.filter_by(empresa=empresa, activo=True).all()
        else:
            buses = Bus.query.filter_by(activo=True).all()
        
        resultado = []
        for bus in buses:
            resultado.append({
                'id': bus.id,
                'bus_id': bus.bus_id,
                'placa': bus.placa,
                'empresa': bus.empresa,
                'lat': bus.latitud,
                'lng': bus.longitud,
                'last_update': bus.last_update.strftime('%H:%M:%S'),
                'velocidad': bus.velocidad,
                'conductor': bus.conductor,
                'ruta_nombre': bus.ruta_asignada.nombre if bus.ruta_asignada else None,
                'ruta_id': bus.ruta_id,
                'conductor_telefono': bus.conductor_telefono,
                'capacidad': bus.capacidad,
                'activo': bus.activo,
                'direccion': bus.direccion
            })
        
        return jsonify({'buses': resultado})
    
    @app.route('/api/actualizar-ubicacion', methods=['POST'])
    def actualizar_ubicacion():
        data = request.json
        
        bus = Bus.query.filter_by(bus_id=data['bus_id']).first()
        if not bus:
            return jsonify({'error': 'Bus no encontrado'}), 404
        
        bus.latitud = data['lat']
        bus.longitud = data['lng']
        bus.velocidad = data.get('velocidad', 0)
        bus.last_update = datetime.utcnow()
        
        db.session.commit()
        return jsonify({'status': 'ok'})
    
    @app.route('/api/rutas')
    def api_rutas():
        empresa = request.args.get('empresa')
        
        if empresa and empresa != 'todas':
            rutas = Ruta.query.filter_by(empresa=empresa, activa=True).all()
        else:
            rutas = Ruta.query.filter_by(activa=True).all()
        
        resultado = []
        for ruta in rutas:
            puntos = []
            for punto in ruta.puntos:
                puntos.append({
                    'lat': punto.latitud,
                    'lng': punto.longitud,
                    'orden': punto.orden,
                    'es_parada': punto.es_parada,
                    'nombre_parada': punto.nombre_parada
                })
            
            resultado.append({
                'id': ruta.id,
                'nombre': ruta.nombre,
                'empresa': ruta.empresa,
                'color': ruta.color,
                'puntos': puntos
            })
        
        return jsonify({'rutas': resultado})
    
    @app.route('/api/solicitar-parada', methods=['POST'])
    @login_required
    @check_session
    def solicitar_parada():
        try:
            print("\n" + "="*50)
            print("📩 SOLICITUD RECIBIDA")
            print("="*50)

            data = request.json
            print("📦 Datos completos:", data)
            
            if not data:
                print("❌ No se recibieron datos")
                return jsonify({'error': 'No data received'}), 400
                
            bus_id = data.get('bus_id')
            latitud = data.get('latitud')
            longitud = data.get('longitud')
            
            print(f"🚌 bus_id: {bus_id}")
            print(f"📍 latitud: {latitud}, longitud: {longitud}")
            print(f"👤 usuario_id: {current_user.id}")
            
            if not all([bus_id, latitud, longitud]):
                print("❌ Faltan datos requeridos")
                return jsonify({'error': 'Missing required data'}), 400
            
            solicitud = SolicitudParada(
                bus_id=bus_id,
                usuario_id=current_user.id,
                latitud=latitud,
                longitud=longitud,
                estado='pendiente'
            )
            
            print("📝 Solicitud creada, guardando en BD...")
            db.session.add(solicitud)
            db.session.commit()
            
            print(f"✅ Solicitud guardada con ID: {solicitud.id}")
            print("="*50 + "\n")
            
            return jsonify({
                'status': 'ok',
                'solicitud_id': solicitud.id
            })
            
        except Exception as e:
            print(f"❌ ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
            return jsonify({'error': str(e)}), 500

    @app.route('/api/conductor/solicitudes')
    @login_required
    def conductor_solicitudes():
        bus_id = request.args.get('bus_id')
        if not bus_id:
            return jsonify({'error': 'bus_id requerido'}), 400
    
        solicitudes = SolicitudParada.query.filter_by(
            bus_id=bus_id,
            estado='pendiente'
        ).all()
    
        resultado = []
        for sol in solicitudes:
            resultado.append({
                'id': sol.id,
                'usuario': sol.usuario.username,
                'lat': sol.latitud,
                'lng': sol.longitud,
                'fecha': sol.fecha_solicitud.strftime('%H:%M:%S')
            })
    
        return jsonify({'solicitudes': resultado})
    
    # ========== CONFIGURACIÓN DE CORREO ==========
    app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
    app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS', 'True') == 'True'
    app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
    app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_DEFAULT_SENDER')
    
    from utils import mail
    mail.init_app(app)
    # ============================================
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)