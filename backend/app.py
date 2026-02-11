from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import os
from decimal import Decimal
from dotenv import load_dotenv
import random
import string
import qrcode
import io
import base64

# Cargar variables de entorno
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configuración de la base de datos PostgreSQL
# Usar psycopg (versión 3) como driver
database_url = os.getenv(
    'DATABASE_URL',
    'postgresql+psycopg://root:root@localhost:5432/banco_pichincha'
)

app.config['SQLALCHEMY_DATABASE_URI'] = database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Modelos de Base de Datos
class Cliente(db.Model):
    __tablename__ = 'clientes'
    
    id = db.Column(db.Integer, primary_key=True)
    cedula = db.Column(db.String(10), unique=True, nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    apellido = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    telefono = db.Column(db.String(10))
    fecha_registro = db.Column(db.DateTime, default=datetime.utcnow)
    
    cuentas = db.relationship('Cuenta', backref='cliente', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'cedula': self.cedula,
            'nombre': self.nombre,
            'apellido': self.apellido,
            'email': self.email,
            'telefono': self.telefono,
            'fecha_registro': self.fecha_registro.strftime('%Y-%m-%d %H:%M:%S')
        }


class Cuenta(db.Model):
    __tablename__ = 'cuentas'
    
    id = db.Column(db.Integer, primary_key=True)
    numero_cuenta = db.Column(db.String(20), unique=True, nullable=False)
    tipo_cuenta = db.Column(db.String(20), nullable=False)  # Ahorros, Corriente
    saldo = db.Column(db.Numeric(12, 2), default=0.00)
    estado = db.Column(db.String(20), default='Activa')  # Activa, Bloqueada, Cerrada
    cliente_id = db.Column(db.Integer, db.ForeignKey('clientes.id'), nullable=False)
    fecha_apertura = db.Column(db.DateTime, default=datetime.utcnow)
    
    transferencias_enviadas = db.relationship('Transferencia', foreign_keys='Transferencia.cuenta_origen_id', backref='cuenta_origen', lazy=True)
    transferencias_recibidas = db.relationship('Transferencia', foreign_keys='Transferencia.cuenta_destino_id', backref='cuenta_destino', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'numero_cuenta': self.numero_cuenta,
            'tipo_cuenta': self.tipo_cuenta,
            'saldo': float(self.saldo),
            'estado': self.estado,
            'cliente_id': self.cliente_id,
            'fecha_apertura': self.fecha_apertura.strftime('%Y-%m-%d %H:%M:%S')
        }


class Transferencia(db.Model):
    __tablename__ = 'transferencias'
    
    id = db.Column(db.Integer, primary_key=True)
    cuenta_origen_id = db.Column(db.Integer, db.ForeignKey('cuentas.id'), nullable=False)
    cuenta_destino_id = db.Column(db.Integer, db.ForeignKey('cuentas.id'), nullable=True)
    alias_destino = db.Column(db.String(50), nullable=True)  # Alias deUna del destinatario
    monto = db.Column(db.Numeric(12, 2), nullable=False)
    comision = db.Column(db.Numeric(12, 2), default=0.00)
    monto_total = db.Column(db.Numeric(12, 2), nullable=False)  # monto + comision
    tipo_transferencia = db.Column(db.String(50), nullable=False)  # deUna, Interbancario, Interno
    concepto = db.Column(db.String(200))
    referencia = db.Column(db.String(50), unique=True)
    estado = db.Column(db.String(20), default='PENDIENTE')  # PENDIENTE, CONFIRMADA, FALLIDA, REVERSADA
    fecha_transferencia = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_confirmacion = db.Column(db.DateTime, nullable=True)
    fecha_expiracion = db.Column(db.DateTime, nullable=True)
    ip_origen = db.Column(db.String(45))  # Auditoría
    dispositivo = db.Column(db.String(200))  # Auditoría
    
    def to_dict(self):
        return {
            'id': self.id,
            'cuenta_origen': self.cuenta_origen.numero_cuenta if self.cuenta_origen else None,
            'cuenta_destino': self.cuenta_destino.numero_cuenta if self.cuenta_destino else None,
            'alias_destino': self.alias_destino,
            'monto': float(self.monto),
            'comision': float(self.comision),
            'monto_total': float(self.monto_total),
            'tipo_transferencia': self.tipo_transferencia,
            'concepto': self.concepto,
            'referencia': self.referencia,
            'estado': self.estado,
            'fecha_transferencia': self.fecha_transferencia.strftime('%Y-%m-%d %H:%M:%S'),
            'fecha_confirmacion': self.fecha_confirmacion.strftime('%Y-%m-%d %H:%M:%S') if self.fecha_confirmacion else None,
            'fecha_expiracion': self.fecha_expiracion.strftime('%Y-%m-%d %H:%M:%S') if self.fecha_expiracion else None
        }


class AliasDeUna(db.Model):
    __tablename__ = 'alias_deuna'
    
    id = db.Column(db.Integer, primary_key=True)
    alias = db.Column(db.String(50), unique=True, nullable=False)  # ej: @juan.perez, cel:0987654321
    tipo_alias = db.Column(db.String(20), nullable=False)  # CELULAR, EMAIL, PERSONALIZADO
    cuenta_id = db.Column(db.Integer, db.ForeignKey('cuentas.id'), nullable=False)
    cliente_id = db.Column(db.Integer, db.ForeignKey('clientes.id'), nullable=False)
    estado = db.Column(db.String(20), default='ACTIVO')  # ACTIVO, INACTIVO, BLOQUEADO
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_modificacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    cuenta = db.relationship('Cuenta', backref='aliases')
    cliente = db.relationship('Cliente', backref='aliases_deuna')
    
    def to_dict(self):
        return {
            'id': self.id,
            'alias': self.alias,
            'tipo_alias': self.tipo_alias,
            'cuenta_id': self.cuenta_id,
            'numero_cuenta': self.cuenta.numero_cuenta if self.cuenta else None,
            'cliente_id': self.cliente_id,
            'estado': self.estado,
            'fecha_creacion': self.fecha_creacion.strftime('%Y-%m-%d %H:%M:%S')
        }


class Recarga(db.Model):
    __tablename__ = 'recargas'
    
    id = db.Column(db.Integer, primary_key=True)
    cuenta_id = db.Column(db.Integer, db.ForeignKey('cuentas.id'), nullable=False)
    monto = db.Column(db.Numeric(12, 2), nullable=False)
    comision = db.Column(db.Numeric(12, 2), default=0.00)
    medio_pago = db.Column(db.String(50), nullable=False)  # EFECTIVO, TARJETA, TRANSFERENCIA, QR
    numero_operacion = db.Column(db.String(50), unique=True)
    estado = db.Column(db.String(20), default='PENDIENTE')  # PENDIENTE, CONFIRMADA, FALLIDA
    fecha_recarga = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_confirmacion = db.Column(db.DateTime, nullable=True)
    ip_origen = db.Column(db.String(45))
    
    cuenta = db.relationship('Cuenta', backref='recargas')
    
    def to_dict(self):
        return {
            'id': self.id,
            'cuenta_id': self.cuenta_id,
            'numero_cuenta': self.cuenta.numero_cuenta if self.cuenta else None,
            'monto': float(self.monto),
            'comision': float(self.comision),
            'medio_pago': self.medio_pago,
            'numero_operacion': self.numero_operacion,
            'estado': self.estado,
            'fecha_recarga': self.fecha_recarga.strftime('%Y-%m-%d %H:%M:%S'),
            'fecha_confirmacion': self.fecha_confirmacion.strftime('%Y-%m-%d %H:%M:%S') if self.fecha_confirmacion else None
        }


class CobroQR(db.Model):
    __tablename__ = 'cobros_qr'
    
    id = db.Column(db.Integer, primary_key=True)
    cuenta_cobrador_id = db.Column(db.Integer, db.ForeignKey('cuentas.id'), nullable=False)
    monto = db.Column(db.Numeric(12, 2), nullable=False)
    concepto = db.Column(db.String(200))
    codigo_qr = db.Column(db.String(200), unique=True, nullable=False)
    qr_image = db.Column(db.Text)  # Base64 encoded QR image
    estado = db.Column(db.String(20), default='PENDIENTE')  # PENDIENTE, PAGADO, EXPIRADO, CANCELADO
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_expiracion = db.Column(db.DateTime, nullable=False)
    fecha_pago = db.Column(db.DateTime, nullable=True)
    transferencia_id = db.Column(db.Integer, db.ForeignKey('transferencias.id'), nullable=True)
    
    cuenta_cobrador = db.relationship('Cuenta', backref='cobros_generados')
    transferencia = db.relationship('Transferencia', backref='cobro_qr')
    
    def to_dict(self):
        return {
            'id': self.id,
            'cuenta_cobrador_id': self.cuenta_cobrador_id,
            'monto': float(self.monto),
            'concepto': self.concepto,
            'codigo_qr': self.codigo_qr,
            'qr_image': self.qr_image,
            'estado': self.estado,
            'fecha_creacion': self.fecha_creacion.strftime('%Y-%m-%d %H:%M:%S'),
            'fecha_expiracion': self.fecha_expiracion.strftime('%Y-%m-%d %H:%M:%S'),
            'fecha_pago': self.fecha_pago.strftime('%Y-%m-%d %H:%M:%S') if self.fecha_pago else None
        }


class Comision(db.Model):
    __tablename__ = 'comisiones'
    
    id = db.Column(db.Integer, primary_key=True)
    tipo_operacion = db.Column(db.String(50), nullable=False)  # TRANSFERENCIA_DEUNA, TRANSFERENCIA_INTER, RECARGA
    monto_minimo = db.Column(db.Numeric(12, 2), default=0.00)
    monto_maximo = db.Column(db.Numeric(12, 2), nullable=True)
    comision_fija = db.Column(db.Numeric(12, 2), default=0.00)
    comision_porcentaje = db.Column(db.Numeric(5, 2), default=0.00)  # Porcentaje (ej: 0.50 = 0.5%)
    estado = db.Column(db.String(20), default='ACTIVO')
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    def calcular_comision(self, monto):
        """Calcula la comisión para un monto dado"""
        if self.estado != 'ACTIVO':
            return Decimal('0.00')
        
        if monto < self.monto_minimo:
            return Decimal('0.00')
        
        if self.monto_maximo and monto > self.monto_maximo:
            return Decimal('0.00')
        
        comision = self.comision_fija + (monto * self.comision_porcentaje / Decimal('100'))
        return comision
    
    def to_dict(self):
        return {
            'id': self.id,
            'tipo_operacion': self.tipo_operacion,
            'monto_minimo': float(self.monto_minimo),
            'monto_maximo': float(self.monto_maximo) if self.monto_maximo else None,
            'comision_fija': float(self.comision_fija),
            'comision_porcentaje': float(self.comision_porcentaje),
            'estado': self.estado
        }


# Rutas de la API

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'OK', 'message': 'Sistema Banco Pichincha funcionando correctamente'}), 200


@app.route('/api/clientes', methods=['GET', 'POST'])
def clientes():
    if request.method == 'GET':
        clientes = Cliente.query.all()
        return jsonify([cliente.to_dict() for cliente in clientes]), 200
    
    elif request.method == 'POST':
        data = request.get_json()
        
        # Validar que la cédula no exista
        if Cliente.query.filter_by(cedula=data['cedula']).first():
            return jsonify({'error': 'La cédula ya está registrada'}), 400
        
        nuevo_cliente = Cliente(
            cedula=data['cedula'],
            nombre=data['nombre'],
            apellido=data['apellido'],
            email=data['email'],
            telefono=data.get('telefono', '')
        )
        
        db.session.add(nuevo_cliente)
        db.session.commit()
        
        return jsonify(nuevo_cliente.to_dict()), 201


@app.route('/api/clientes/<int:id>', methods=['GET'])
def obtener_cliente(id):
    cliente = Cliente.query.get_or_404(id)
    return jsonify(cliente.to_dict()), 200


@app.route('/api/cuentas', methods=['GET', 'POST'])
def cuentas():
    if request.method == 'GET':
        cliente_id = request.args.get('cliente_id')
        if cliente_id:
            cuentas = Cuenta.query.filter_by(cliente_id=int(cliente_id)).all()
        else:
            cuentas = Cuenta.query.all()
        return jsonify([cuenta.to_dict() for cuenta in cuentas]), 200
    
    elif request.method == 'POST':
        data = request.get_json()
        
        # Generar número de cuenta único
        import random
        numero_cuenta = f"220{random.randint(1000000000, 9999999999)}"
        
        while Cuenta.query.filter_by(numero_cuenta=numero_cuenta).first():
            numero_cuenta = f"220{random.randint(1000000000, 9999999999)}"
        
        nueva_cuenta = Cuenta(
            numero_cuenta=numero_cuenta,
            tipo_cuenta=data['tipo_cuenta'],
            saldo=data.get('saldo', 0.00),
            cliente_id=data['cliente_id']
        )
        
        db.session.add(nueva_cuenta)
        db.session.commit()
        
        return jsonify(nueva_cuenta.to_dict()), 201


@app.route('/api/cuentas/<string:numero_cuenta>', methods=['GET'])
def obtener_cuenta(numero_cuenta):
    cuenta = Cuenta.query.filter_by(numero_cuenta=numero_cuenta).first_or_404()
    return jsonify(cuenta.to_dict()), 200


@app.route('/api/transferencias', methods=['GET', 'POST'])
def transferencias():
    if request.method == 'GET':
        cuenta_id = request.args.get('cuenta_id')
        if cuenta_id:
            transferencias = Transferencia.query.filter(
                (Transferencia.cuenta_origen_id == cuenta_id) | 
                (Transferencia.cuenta_destino_id == cuenta_id)
            ).order_by(Transferencia.fecha_transferencia.desc()).all()
        else:
            transferencias = Transferencia.query.order_by(Transferencia.fecha_transferencia.desc()).all()
        
        return jsonify([transferencia.to_dict() for transferencia in transferencias]), 200
    
    elif request.method == 'POST':
        data = request.get_json()
        
        # Validar cuentas
        cuenta_origen = Cuenta.query.filter_by(numero_cuenta=data['cuenta_origen']).first()
        cuenta_destino = Cuenta.query.filter_by(numero_cuenta=data['cuenta_destino']).first()
        
        if not cuenta_origen:
            return jsonify({'error': 'Cuenta de origen no encontrada'}), 404
        
        if not cuenta_destino:
            return jsonify({'error': 'Cuenta de destino no encontrada'}), 404
        
        if cuenta_origen.estado != 'Activa':
            return jsonify({'error': 'La cuenta de origen no está activa'}), 400
        
        if cuenta_destino.estado != 'Activa':
            return jsonify({'error': 'La cuenta de destino no está activa'}), 400
        
        monto = Decimal(str(data['monto']))
        
        if monto <= 0:
            return jsonify({'error': 'El monto debe ser mayor a cero'}), 400
        
        if cuenta_origen.saldo < monto:
            return jsonify({'error': 'Saldo insuficiente'}), 400
        
        # Generar referencia única
        import random
        referencia = f"TRF{datetime.now().strftime('%Y%m%d')}{random.randint(100000, 999999)}"
        
        while Transferencia.query.filter_by(referencia=referencia).first():
            referencia = f"TRF{datetime.now().strftime('%Y%m%d')}{random.randint(100000, 999999)}"
        
        # Calcular comisión
        comision_obj = Comision.query.filter_by(
            tipo_operacion='TRANSFERENCIA_INTERNA', 
            estado='ACTIVO'
        ).first()
        
        comision = comision_obj.calcular_comision(monto) if comision_obj else Decimal('0.00')
        monto_total = monto + comision
        
        # Validar saldo incluyendo comisión
        if cuenta_origen.saldo < monto_total:
            return jsonify({'error': 'Saldo insuficiente (incluye comisión)'}), 400
        
        # Realizar la transferencia
        cuenta_origen.saldo -= monto_total
        cuenta_destino.saldo += monto
        
        nueva_transferencia = Transferencia(
            cuenta_origen_id=cuenta_origen.id,
            cuenta_destino_id=cuenta_destino.id,
            monto=monto,
            comision=comision,
            monto_total=monto_total,
            tipo_transferencia=data['tipo_transferencia'],
            concepto=data.get('concepto', ''),
            referencia=referencia,
            estado='CONFIRMADA',
            fecha_confirmacion=datetime.now()
        )
        
        db.session.add(nueva_transferencia)
        db.session.commit()
        
        return jsonify(nueva_transferencia.to_dict()), 201


@app.route('/api/transferencias/<int:id>', methods=['GET'])
def obtener_transferencia(id):
    transferencia = Transferencia.query.get_or_404(id)
    return jsonify(transferencia.to_dict()), 200


@app.route('/api/saldo/<string:numero_cuenta>', methods=['GET'])
def consultar_saldo(numero_cuenta):
    cuenta = Cuenta.query.filter_by(numero_cuenta=numero_cuenta).first_or_404()
    cliente = Cliente.query.get(cuenta.cliente_id)
    
    return jsonify({
        'numero_cuenta': cuenta.numero_cuenta,
        'tipo_cuenta': cuenta.tipo_cuenta,
        'saldo': float(cuenta.saldo),
        'estado': cuenta.estado,
        'titular': f"{cliente.nombre} {cliente.apellido}"
    }), 200


# Inicializar base de datos
@app.route('/api/init-db', methods=['POST'])
def init_db():
    try:
        db.create_all()
        return jsonify({'message': 'Base de datos inicializada correctamente'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================
# RUTAS DEUNA - TRANSFERENCIAS Y RECARGAS
# ============================================

@app.route('/api/deuna/alias', methods=['GET', 'POST'])
def gestionar_alias():
    """Crear o listar alias deUna"""
    if request.method == 'GET':
        cliente_id = request.args.get('cliente_id')
        if cliente_id:
            aliases = AliasDeUna.query.filter_by(cliente_id=int(cliente_id)).all()
        else:
            aliases = AliasDeUna.query.all()
        return jsonify([alias.to_dict() for alias in aliases]), 200
    
    elif request.method == 'POST':
        data = request.get_json()
        
        # Validar si alias ya existe
        if AliasDeUna.query.filter_by(alias=data['alias']).first():
            return jsonify({'error': 'El alias ya está en uso'}), 400
        
        # Validar cuenta
        cuenta = Cuenta.query.get(data['cuenta_id'])
        if not cuenta:
            return jsonify({'error': 'Cuenta no encontrada'}), 404
        
        nuevo_alias = AliasDeUna(
            alias=data['alias'],
            tipo_alias=data['tipo_alias'],
            cuenta_id=data['cuenta_id'],
            cliente_id=data['cliente_id']
        )
        
        db.session.add(nuevo_alias)
        db.session.commit()
        
        return jsonify(nuevo_alias.to_dict()), 201


@app.route('/api/deuna/alias/<string:alias>', methods=['GET'])
def buscar_alias(alias):
    """Buscar información de un alias"""
    alias_obj = AliasDeUna.query.filter_by(alias=alias, estado='ACTIVO').first()
    
    if not alias_obj:
        return jsonify({'error': 'Alias no encontrado o inactivo'}), 404
    
    return jsonify(alias_obj.to_dict()), 200


@app.route('/api/deuna/transferir', methods=['POST'])
def transferir_deuna():
    """Transferencia usando alias deUna"""
    data = request.get_json()
    
    # Validar cuenta origen
    cuenta_origen = Cuenta.query.filter_by(numero_cuenta=data['cuenta_origen']).first()
    if not cuenta_origen:
        return jsonify({'error': 'Cuenta de origen no encontrada'}), 404
    
    if cuenta_origen.estado != 'Activa':
        return jsonify({'error': 'La cuenta de origen no está activa'}), 400
    
    # Buscar cuenta destino por alias
    alias_destino = AliasDeUna.query.filter_by(alias=data['alias_destino'], estado='ACTIVO').first()
    if not alias_destino:
        return jsonify({'error': 'Alias destino no encontrado o inactivo'}), 404
    
    cuenta_destino = alias_destino.cuenta
    if cuenta_destino.estado != 'Activa':
        return jsonify({'error': 'La cuenta destino no está activa'}), 400
    
    # Validar que no sea la misma cuenta
    if cuenta_origen.id == cuenta_destino.id:
        return jsonify({'error': 'No puede transferir a la misma cuenta'}), 400
    
    monto = Decimal(str(data['monto']))
    if monto <= 0:
        return jsonify({'error': 'El monto debe ser mayor a cero'}), 400
    
    # Calcular comisión
    comision_obj = Comision.query.filter_by(
        tipo_operacion='TRANSFERENCIA_DEUNA',
        estado='ACTIVO'
    ).first()
    
    comision = comision_obj.calcular_comision(monto) if comision_obj else Decimal('0.00')
    monto_total = monto + comision
    
    # Validar saldo
    if cuenta_origen.saldo < monto_total:
        return jsonify({
            'error': 'Saldo insuficiente',
            'saldo_disponible': float(cuenta_origen.saldo),
            'monto_requerido': float(monto_total),
            'comision': float(comision)
        }), 400
    
    # Generar referencia única
    referencia = f"DUN{datetime.now().strftime('%Y%m%d')}{random.randint(100000, 999999)}"
    while Transferencia.query.filter_by(referencia=referencia).first():
        referencia = f"DUN{datetime.now().strftime('%Y%m%d')}{random.randint(100000, 999999)}"
    
    # Realizar transferencia
    cuenta_origen.saldo -= monto_total
    cuenta_destino.saldo += monto
    
    nueva_transferencia = Transferencia(
        cuenta_origen_id=cuenta_origen.id,
        cuenta_destino_id=cuenta_destino.id,
        alias_destino=data['alias_destino'],
        monto=monto,
        comision=comision,
        monto_total=monto_total,
        tipo_transferencia='deUna',
        concepto=data.get('concepto', 'Transferencia deUna'),
        referencia=referencia,
        estado='CONFIRMADA',
        fecha_confirmacion=datetime.now(),
        ip_origen=data.get('ip_origen'),
        dispositivo=data.get('dispositivo')
    )
    
    db.session.add(nueva_transferencia)
    db.session.commit()
    
    return jsonify({
        'transferencia': nueva_transferencia.to_dict(),
        'mensaje': 'Transferencia deUna exitosa'
    }), 201


@app.route('/api/deuna/recargar', methods=['POST'])
def recargar_saldo():
    """Recarga de saldo en cuenta"""
    data = request.get_json()
    
    # Validar cuenta
    cuenta = Cuenta.query.get(data['cuenta_id'])
    if not cuenta:
        return jsonify({'error': 'Cuenta no encontrada'}), 404
    
    if cuenta.estado != 'Activa':
        return jsonify({'error': 'La cuenta no está activa'}), 400
    
    monto = Decimal(str(data['monto']))
    if monto <= 0:
        return jsonify({'error': 'El monto debe ser mayor a cero'}), 400
    
    # Calcular comisión
    comision_obj = Comision.query.filter_by(
        tipo_operacion='RECARGA',
        estado='ACTIVO'
    ).first()
    
    comision = comision_obj.calcular_comision(monto) if comision_obj else Decimal('0.00')
    
    # Generar número de operación
    numero_operacion = f"REC{datetime.now().strftime('%Y%m%d')}{random.randint(100000, 999999)}"
    while Recarga.query.filter_by(numero_operacion=numero_operacion).first():
        numero_operacion = f"REC{datetime.now().strftime('%Y%m%d')}{random.randint(100000, 999999)}"
    
    # Crear recarga (pendiente de confirmación en método real)
    nueva_recarga = Recarga(
        cuenta_id=cuenta.id,
        monto=monto,
        comision=comision,
        medio_pago=data['medio_pago'],
        numero_operacion=numero_operacion,
        estado='PENDIENTE',
        ip_origen=data.get('ip_origen')
    )
    
    db.session.add(nueva_recarga)
    db.session.commit()
    
    # En simulación, confirmar inmediatamente
    if data.get('auto_confirmar', True):
        nueva_recarga.estado = 'CONFIRMADA'
        nueva_recarga.fecha_confirmacion = datetime.now()
        cuenta.saldo += monto
        db.session.commit()
    
    return jsonify({
        'recarga': nueva_recarga.to_dict(),
        'mensaje': 'Recarga procesada exitosamente'
    }), 201


@app.route('/api/deuna/recargas', methods=['GET'])
def listar_recargas():
    """Listar recargas de una cuenta"""
    cuenta_id = request.args.get('cuenta_id')
    if cuenta_id:
        recargas = Recarga.query.filter_by(cuenta_id=int(cuenta_id)).order_by(Recarga.fecha_recarga.desc()).all()
    else:
        recargas = Recarga.query.order_by(Recarga.fecha_recarga.desc()).all()
    
    return jsonify([recarga.to_dict() for recarga in recargas]), 200


@app.route('/api/deuna/generar-qr', methods=['POST'])
def generar_qr_cobro():
    """Generar QR de cobro"""
    data = request.get_json()
    
    # Validar cuenta
    cuenta = Cuenta.query.get(data['cuenta_id'])
    if not cuenta:
        return jsonify({'error': 'Cuenta no encontrada'}), 404
    
    monto = Decimal(str(data['monto']))
    if monto <= 0:
        return jsonify({'error': 'El monto debe ser mayor a cero'}), 400
    
    # Generar código QR único
    codigo_qr = ''.join(random.choices(string.ascii_uppercase + string.digits, k=16))
    while CobroQR.query.filter_by(codigo_qr=codigo_qr).first():
        codigo_qr = ''.join(random.choices(string.ascii_uppercase + string.digits, k=16))
    
    # Generar imagen QR (base64)
    qr_data = f"deUna://pay?code={codigo_qr}&amount={float(monto)}"
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(qr_data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convertir a base64
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    qr_image_base64 = base64.b64encode(buffer.getvalue()).decode()
    
    # Fecha de expiración (30 minutos por defecto)
    minutos_expiracion = data.get('minutos_expiracion', 30)
    fecha_expiracion = datetime.now() + timedelta(minutes=minutos_expiracion)
    
    nuevo_cobro = CobroQR(
        cuenta_cobrador_id=cuenta.id,
        monto=monto,
        concepto=data.get('concepto', 'Cobro deUna'),
        codigo_qr=codigo_qr,
        qr_image=qr_image_base64,
        fecha_expiracion=fecha_expiracion
    )
    
    db.session.add(nuevo_cobro)
    db.session.commit()
    
    return jsonify({
        'cobro': nuevo_cobro.to_dict(),
        'mensaje': 'QR de cobro generado exitosamente'
    }), 201


@app.route('/api/deuna/pagar-qr', methods=['POST'])
def pagar_qr():
    """Pagar un QR de cobro"""
    data = request.get_json()
    
    # Buscar QR
    cobro_qr = CobroQR.query.filter_by(codigo_qr=data['codigo_qr']).first()
    if not cobro_qr:
        return jsonify({'error': 'Código QR no encontrado'}), 404
    
    # Validar estado
    if cobro_qr.estado != 'PENDIENTE':
        return jsonify({'error': f'El QR ya fue {cobro_qr.estado.lower()}'}), 400
    
    # Validar expiración
    if datetime.now() > cobro_qr.fecha_expiracion:
        cobro_qr.estado = 'EXPIRADO'
        db.session.commit()
        return jsonify({'error': 'El QR ha expirado'}), 400
    
    # Validar cuenta origen
    cuenta_origen = Cuenta.query.filter_by(numero_cuenta=data['cuenta_origen']).first()
    if not cuenta_origen:
        return jsonify({'error': 'Cuenta de origen no encontrada'}), 404
    
    cuenta_destino = cobro_qr.cuenta_cobrador
    monto = cobro_qr.monto
    
    # Validar saldo
    if cuenta_origen.saldo < monto:
        return jsonify({'error': 'Saldo insuficiente'}), 400
    
    # Generar referencia
    referencia = f"QR{datetime.now().strftime('%Y%m%d')}{random.randint(100000, 999999)}"
    
    # Realizar transferencia
    cuenta_origen.saldo -= monto
    cuenta_destino.saldo += monto
    
    nueva_transferencia = Transferencia(
        cuenta_origen_id=cuenta_origen.id,
        cuenta_destino_id=cuenta_destino.id,
        monto=monto,
        comision=Decimal('0.00'),
        monto_total=monto,
        tipo_transferencia='deUna-QR',
        concepto=cobro_qr.concepto,
        referencia=referencia,
        estado='CONFIRMADA',
        fecha_confirmacion=datetime.now()
    )
    
    db.session.add(nueva_transferencia)
    
    # Actualizar QR
    cobro_qr.estado = 'PAGADO'
    cobro_qr.fecha_pago = datetime.now()
    cobro_qr.transferencia_id = nueva_transferencia.id
    
    db.session.commit()
    
    return jsonify({
        'transferencia': nueva_transferencia.to_dict(),
        'mensaje': 'Pago de QR exitoso'
    }), 201


@app.route('/api/deuna/comisiones', methods=['GET', 'POST'])
def gestionar_comisiones():
    """Gestionar comisiones"""
    if request.method == 'GET':
        comisiones = Comision.query.filter_by(estado='ACTIVO').all()
        return jsonify([com.to_dict() for com in comisiones]), 200
    
    elif request.method == 'POST':
        data = request.get_json()
        
        nueva_comision = Comision(
            tipo_operacion=data['tipo_operacion'],
            monto_minimo=Decimal(str(data.get('monto_minimo', 0))),
            monto_maximo=Decimal(str(data['monto_maximo'])) if data.get('monto_maximo') else None,
            comision_fija=Decimal(str(data.get('comision_fija', 0))),
            comision_porcentaje=Decimal(str(data.get('comision_porcentaje', 0)))
        )
        
        db.session.add(nueva_comision)
        db.session.commit()
        
        return jsonify(nueva_comision.to_dict()), 201


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
