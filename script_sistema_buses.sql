
CREATE DATABASE IF NOT EXISTS sistema_buses
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE sistema_buses;

SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS invitaciones;
DROP TABLE IF EXISTS alertas_panico;
DROP TABLE IF EXISTS mensajes_chat;
DROP TABLE IF EXISTS solicitudes_parada;
DROP TABLE IF EXISTS puntos_ruta;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS buses;
DROP TABLE IF EXISTS rutas;

SET FOREIGN_KEY_CHECKS = 1;


-- 1. TABLA: rutas

CREATE TABLE rutas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    empresa VARCHAR(50) NOT NULL,
    descripcion TEXT NULL,
    color VARCHAR(20) NOT NULL DEFAULT '#3388ff',
    activa BOOLEAN NOT NULL DEFAULT TRUE,

    CONSTRAINT chk_ruta_empresa
        CHECK (empresa IN ('Costa Azul', 'Colombia Caribe')),
    CONSTRAINT chk_ruta_color
        CHECK (color REGEXP '^#[0-9A-Fa-f]{6}$')
) ENGINE=InnoDB;

CREATE INDEX idx_rutas_empresa_activa ON rutas (empresa, activa);


-- 2. TABLA: buses

CREATE TABLE buses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bus_id VARCHAR(50) NOT NULL UNIQUE,
    placa VARCHAR(20) NOT NULL UNIQUE,
    empresa VARCHAR(50) NOT NULL,
    ruta_id INT NULL,
    conductor VARCHAR(100) NULL,
    conductor_telefono VARCHAR(20) NULL,
    capacidad INT NOT NULL DEFAULT 40,
    latitud DECIMAL(10,8) NOT NULL DEFAULT 10.98780000,
    longitud DECIMAL(11,8) NOT NULL DEFAULT -74.78890000,
    last_update DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    velocidad FLOAT NOT NULL DEFAULT 0,
    direccion INT NOT NULL DEFAULT 0,

    CONSTRAINT fk_buses_ruta
        FOREIGN KEY (ruta_id) REFERENCES rutas(id)
        ON UPDATE CASCADE ON DELETE SET NULL,
    CONSTRAINT chk_bus_empresa
        CHECK (empresa IN ('Costa Azul', 'Colombia Caribe')),
    CONSTRAINT chk_bus_capacidad
        CHECK (capacidad > 0 AND capacidad <= 100),
    CONSTRAINT chk_bus_velocidad
        CHECK (velocidad >= 0),
    CONSTRAINT chk_bus_direccion
        CHECK (direccion IN (0, 1)),
    CONSTRAINT chk_bus_latitud
        CHECK (latitud BETWEEN -90 AND 90),
    CONSTRAINT chk_bus_longitud
        CHECK (longitud BETWEEN -180 AND 180)
) ENGINE=InnoDB;

CREATE INDEX idx_buses_empresa_activo ON buses (empresa, activo);
CREATE INDEX idx_buses_ruta ON buses (ruta_id);


-- 3. TABLA: users

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(120) NOT NULL UNIQUE,
    username VARCHAR(80) NOT NULL UNIQUE,
    password_hash VARCHAR(200) NOT NULL,
    is_admin BOOLEAN NOT NULL DEFAULT FALSE,
    is_active BOOLEAN NOT NULL DEFAULT FALSE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    session_token VARCHAR(100) NULL UNIQUE,
    last_login_ip VARCHAR(50) NULL,
    last_login_at DATETIME NULL,
    is_driver BOOLEAN NOT NULL DEFAULT FALSE,
    driver_bus_id INT NULL UNIQUE,
    chat_baneado BOOLEAN NOT NULL DEFAULT FALSE,
    chat_baneado_hasta DATETIME NULL,
    motivo_baneo VARCHAR(200) NULL,

    CONSTRAINT fk_users_bus
        FOREIGN KEY (driver_bus_id) REFERENCES buses(id)
        ON UPDATE CASCADE ON DELETE SET NULL,
    CONSTRAINT chk_users_email
        CHECK (email LIKE '%@%.%')
) ENGINE=InnoDB;

CREATE INDEX idx_users_driver ON users (is_driver, driver_bus_id);
CREATE INDEX idx_users_active ON users (is_active);


-- 4. TABLA: puntos_ruta

CREATE TABLE puntos_ruta (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ruta_id INT NOT NULL,
    latitud DECIMAL(10,8) NOT NULL,
    longitud DECIMAL(11,8) NOT NULL,
    orden INT NOT NULL,
    es_parada BOOLEAN NOT NULL DEFAULT FALSE,
    nombre_parada VARCHAR(100) NULL,

    CONSTRAINT fk_puntos_ruta
        FOREIGN KEY (ruta_id) REFERENCES rutas(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT uq_punto_ruta_orden
        UNIQUE (ruta_id, orden),
    CONSTRAINT chk_punto_latitud
        CHECK (latitud BETWEEN -90 AND 90),
    CONSTRAINT chk_punto_longitud
        CHECK (longitud BETWEEN -180 AND 180),
    CONSTRAINT chk_punto_orden
        CHECK (orden >= 0)
) ENGINE=InnoDB;

CREATE INDEX idx_puntos_ruta ON puntos_ruta (ruta_id, orden);


-- 5. TABLA: solicitudes_parada

CREATE TABLE solicitudes_parada (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bus_id INT NOT NULL,
    usuario_id INT NOT NULL,
    latitud DECIMAL(10,8) NOT NULL,
    longitud DECIMAL(11,8) NOT NULL,
    fecha_solicitud DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    estado VARCHAR(20) NOT NULL DEFAULT 'pendiente',
    fecha_respuesta DATETIME NULL,

    CONSTRAINT fk_solicitud_bus
        FOREIGN KEY (bus_id) REFERENCES buses(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_solicitud_usuario
        FOREIGN KEY (usuario_id) REFERENCES users(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT chk_solicitud_estado
        CHECK (estado IN ('pendiente', 'aceptada', 'rechazada', 'completada')),
    CONSTRAINT chk_solicitud_latitud
        CHECK (latitud BETWEEN -90 AND 90),
    CONSTRAINT chk_solicitud_longitud
        CHECK (longitud BETWEEN -180 AND 180)
) ENGINE=InnoDB;

CREATE INDEX idx_solicitudes_bus_estado ON solicitudes_parada (bus_id, estado);
CREATE INDEX idx_solicitudes_fecha ON solicitudes_parada (fecha_solicitud);


-- 6. TABLA: mensajes_chat

CREATE TABLE mensajes_chat (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario_id INT NOT NULL,
    ruta_id INT NULL,
    mensaje TEXT NOT NULL,
    fecha DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    tipo VARCHAR(20) NOT NULL DEFAULT 'publico',
    destinatario_id INT NULL,

    CONSTRAINT fk_chat_usuario
        FOREIGN KEY (usuario_id) REFERENCES users(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_chat_ruta
        FOREIGN KEY (ruta_id) REFERENCES rutas(id)
        ON UPDATE CASCADE ON DELETE SET NULL,
    CONSTRAINT fk_chat_destinatario
        FOREIGN KEY (destinatario_id) REFERENCES users(id)
        ON UPDATE CASCADE ON DELETE SET NULL,
    CONSTRAINT chk_chat_tipo
        CHECK (tipo IN ('publico', 'general', 'ruta', 'privado')),
    CONSTRAINT chk_chat_mensaje_largo
        CHECK (CHAR_LENGTH(mensaje) > 0 AND CHAR_LENGTH(mensaje) <= 500)
) ENGINE=InnoDB;

CREATE INDEX idx_chat_tipo_ruta ON mensajes_chat (tipo, ruta_id, id);
CREATE INDEX idx_chat_fecha ON mensajes_chat (fecha);


-- 7. TABLA: alertas_panico

CREATE TABLE alertas_panico (
    id INT AUTO_INCREMENT PRIMARY KEY,
    conductor_id INT NOT NULL,
    bus_id INT NOT NULL,
    latitud DECIMAL(10,8) NOT NULL,
    longitud DECIMAL(11,8) NOT NULL,
    fecha DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    atendida BOOLEAN NOT NULL DEFAULT FALSE,
    atendida_por INT NULL,
    fecha_atencion DATETIME NULL,
    notas TEXT NULL,

    CONSTRAINT fk_alerta_conductor
        FOREIGN KEY (conductor_id) REFERENCES users(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_alerta_bus
        FOREIGN KEY (bus_id) REFERENCES buses(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_alerta_admin
        FOREIGN KEY (atendida_por) REFERENCES users(id)
        ON UPDATE CASCADE ON DELETE SET NULL,
    CONSTRAINT chk_alerta_latitud
        CHECK (latitud BETWEEN -90 AND 90),
    CONSTRAINT chk_alerta_longitud
        CHECK (longitud BETWEEN -180 AND 180)
) ENGINE=InnoDB;

CREATE INDEX idx_alertas_atendida ON alertas_panico (atendida, id);
CREATE INDEX idx_alertas_bus ON alertas_panico (bus_id);


-- 8. TABLA: invitaciones

CREATE TABLE invitaciones (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(120) NOT NULL,
    token VARCHAR(200) NOT NULL UNIQUE,
    expiracion DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    usado BOOLEAN NOT NULL DEFAULT FALSE
) ENGINE=InnoDB;

CREATE INDEX idx_invitaciones_email ON invitaciones (email);


-- DATOS INICIALES DE PRUEBA

INSERT INTO rutas (nombre, empresa, descripcion, color, activa) VALUES
('Barranquilla ↔ Puerto Colombia (Vía al Mar)', 'Costa Azul',
 'Ruta rápida por la Autopista Paralela al Mar', '#0066FF', TRUE),
('Barranquilla ↔ Puerto Colombia (Vía Universidades)', 'Colombia Caribe',
 'Ruta panorámica por el Corredor Universitario', '#FF3333', TRUE);

INSERT INTO buses (bus_id, placa, empresa, ruta_id, conductor, conductor_telefono, capacidad, activo)
VALUES
('CA001', 'ARR-CA01', 'Costa Azul', 1, 'Conductor Costa 1', '3001000001', 40, TRUE),
('CC001', 'ARR-CC01', 'Colombia Caribe', 2, 'Conductor Caribe 1', '3012000001', 40, TRUE);

INSERT INTO users (email, username, password_hash, is_admin, is_active, is_driver, driver_bus_id)
VALUES
('admin@buses.com', 'admin', 'pbkdf2:sha256:hash_ejemplo_admin', TRUE, TRUE, FALSE, NULL),
('conductor.cc001@conductor.local', 'conductor.cc001', 'pbkdf2:sha256:hash_ejemplo_driver', FALSE, TRUE, TRUE, 2);