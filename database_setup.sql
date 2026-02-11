-- Script SQL para crear la base de datos y estructura inicial deUna
-- Ejecutar en PostgreSQL

-- Crear la base de datos (si no existe)
CREATE DATABASE banco_pichincha;

-- Conectar a la base de datos
\c banco_pichincha;

-- Tabla de clientes
CREATE TABLE IF NOT EXISTS clientes (
    id SERIAL PRIMARY KEY,
    cedula VARCHAR(10) UNIQUE NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    telefono VARCHAR(10),
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de cuentas
CREATE TABLE IF NOT EXISTS cuentas (
    id SERIAL PRIMARY KEY,
    numero_cuenta VARCHAR(20) UNIQUE NOT NULL,
    tipo_cuenta VARCHAR(20) NOT NULL,
    saldo NUMERIC(12, 2) DEFAULT 0.00,
    estado VARCHAR(20) DEFAULT 'Activa',
    cliente_id INTEGER REFERENCES clientes(id) ON DELETE CASCADE,
    fecha_apertura TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de transferencias (actualizada para deUna)
CREATE TABLE IF NOT EXISTS transferencias (
    id SERIAL PRIMARY KEY,
    cuenta_origen_id INTEGER REFERENCES cuentas(id) ON DELETE CASCADE,
    cuenta_destino_id INTEGER REFERENCES cuentas(id) ON DELETE CASCADE,
    alias_destino VARCHAR(50),
    monto NUMERIC(12, 2) NOT NULL,
    comision NUMERIC(12, 2) DEFAULT 0.00,
    monto_total NUMERIC(12, 2) NOT NULL,
    tipo_transferencia VARCHAR(50) NOT NULL,
    concepto VARCHAR(200),
    referencia VARCHAR(50) UNIQUE,
    estado VARCHAR(20) DEFAULT 'PENDIENTE',
    fecha_transferencia TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_confirmacion TIMESTAMP,
    fecha_expiracion TIMESTAMP,
    ip_origen VARCHAR(45),
    dispositivo VARCHAR(200)
);

-- Tabla de alias deUna
CREATE TABLE IF NOT EXISTS alias_deuna (
    id SERIAL PRIMARY KEY,
    alias VARCHAR(50) UNIQUE NOT NULL,
    tipo_alias VARCHAR(20) NOT NULL,
    cuenta_id INTEGER REFERENCES cuentas(id) ON DELETE CASCADE,
    cliente_id INTEGER REFERENCES clientes(id) ON DELETE CASCADE,
    estado VARCHAR(20) DEFAULT 'ACTIVO',
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de recargas
CREATE TABLE IF NOT EXISTS recargas (
    id SERIAL PRIMARY KEY,
    cuenta_id INTEGER REFERENCES cuentas(id) ON DELETE CASCADE,
    monto NUMERIC(12, 2) NOT NULL,
    comision NUMERIC(12, 2) DEFAULT 0.00,
    medio_pago VARCHAR(50) NOT NULL,
    numero_operacion VARCHAR(50) UNIQUE,
    estado VARCHAR(20) DEFAULT 'PENDIENTE',
    fecha_recarga TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_confirmacion TIMESTAMP,
    ip_origen VARCHAR(45)
);

-- Tabla de cobros QR
CREATE TABLE IF NOT EXISTS cobros_qr (
    id SERIAL PRIMARY KEY,
    cuenta_cobrador_id INTEGER REFERENCES cuentas(id) ON DELETE CASCADE,
    monto NUMERIC(12, 2) NOT NULL,
    concepto VARCHAR(200),
    codigo_qr VARCHAR(200) UNIQUE NOT NULL,
    qr_image TEXT,
    estado VARCHAR(20) DEFAULT 'PENDIENTE',
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_expiracion TIMESTAMP NOT NULL,
    fecha_pago TIMESTAMP,
    transferencia_id INTEGER REFERENCES transferencias(id)
);

-- Tabla de comisiones
CREATE TABLE IF NOT EXISTS comisiones (
    id SERIAL PRIMARY KEY,
    tipo_operacion VARCHAR(50) NOT NULL,
    monto_minimo NUMERIC(12, 2) DEFAULT 0.00,
    monto_maximo NUMERIC(12, 2),
    comision_fija NUMERIC(12, 2) DEFAULT 0.00,
    comision_porcentaje NUMERIC(5, 2) DEFAULT 0.00,
    estado VARCHAR(20) DEFAULT 'ACTIVO',
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Índices para mejorar el rendimiento
CREATE INDEX idx_clientes_cedula ON clientes(cedula);
CREATE INDEX idx_cuentas_numero ON cuentas(numero_cuenta);
CREATE INDEX idx_cuentas_cliente ON cuentas(cliente_id);
CREATE INDEX idx_transferencias_origen ON transferencias(cuenta_origen_id);
CREATE INDEX idx_transferencias_destino ON transferencias(cuenta_destino_id);
CREATE INDEX idx_transferencias_fecha ON transferencias(fecha_transferencia);
CREATE INDEX idx_alias_deuna_alias ON alias_deuna(alias);
CREATE INDEX idx_alias_deuna_cuenta ON alias_deuna(cuenta_id);
CREATE INDEX idx_recargas_cuenta ON recargas(cuenta_id);
CREATE INDEX idx_cobros_qr_codigo ON cobros_qr(codigo_qr);

-- Datos de prueba
INSERT INTO clientes (cedula, nombre, apellido, email, telefono) VALUES
('1234567890', 'Juan', 'Pérez', 'juan.perez@email.com', '0987654321'),
('0987654321', 'María', 'González', 'maria.gonzalez@email.com', '0991234567'),
('1122334455', 'Carlos', 'Rodríguez', 'carlos.rodriguez@email.com', '0998877665');

INSERT INTO cuentas (numero_cuenta, tipo_cuenta, saldo, estado, cliente_id) VALUES
('2201234567890', 'Ahorros', 1500.00, 'Activa', 1),
('2209876543210', 'Corriente', 3000.00, 'Activa', 1),
('2205555666677', 'Ahorros', 2500.00, 'Activa', 2),
('2208888999900', 'Corriente', 5000.00, 'Activa', 2),
('2203333444455', 'Ahorros', 1000.00, 'Activa', 3),
('2207777888899', 'Corriente', 4500.00, 'Activa', 3);

-- Insertar alias deUna
INSERT INTO alias_deuna (alias, tipo_alias, cuenta_id, cliente_id) VALUES
('@juan.perez', 'PERSONALIZADO', 1, 1),
('cel:0987654321', 'CELULAR', 1, 1),
('@maria.gonzalez', 'PERSONALIZADO', 3, 2),
('email:carlos.rodriguez@email.com', 'EMAIL', 5, 3);

-- Insertar comisiones
INSERT INTO comisiones (tipo_operacion, monto_minimo, monto_maximo, comision_fija, comision_porcentaje) VALUES
('TRANSFERENCIA_DEUNA', 0.00, 5000.00, 0.25, 0.10),
('TRANSFERENCIA_INTER', 0.00, NULL, 0.50, 0.20),
('RECARGA', 5.00, 500.00, 0.00, 1.00),
('TRANSFERENCIA_INTERNA', 0.00, NULL, 0.00, 0.00);

SELECT 'Base de datos deUna inicializada correctamente' AS mensaje;
