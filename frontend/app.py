from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
import requests
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'pichincha_secret_key_2024'

# URL del backend
BACKEND_URL = os.getenv('BACKEND_URL', 'http://localhost:5000/api')


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        cedula = request.form.get('cedula')
        
        try:
            # Buscar cliente por cédula
            response = requests.get(f'{BACKEND_URL}/clientes')
            clientes = response.json()
            
            cliente = next((c for c in clientes if c['cedula'] == cedula), None)
            
            if cliente:
                session['cliente_id'] = cliente['id']
                session['cliente_nombre'] = f"{cliente['nombre']} {cliente['apellido']}"
                return redirect(url_for('dashboard'))
            else:
                flash('Cliente no encontrado. Por favor, regístrese.', 'error')
                return redirect(url_for('registro'))
        except Exception as e:
            flash(f'Error al conectar con el servidor: {str(e)}', 'error')
    
    return render_template('login.html')


@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        data = {
            'cedula': request.form.get('cedula'),
            'nombre': request.form.get('nombre'),
            'apellido': request.form.get('apellido'),
            'email': request.form.get('email'),
            'telefono': request.form.get('telefono')
        }
        
        try:
            response = requests.post(f'{BACKEND_URL}/clientes', json=data)
            
            if response.status_code == 201:
                cliente = response.json()
                flash('Registro exitoso. Ahora puede iniciar sesión.', 'success')
                return redirect(url_for('login'))
            else:
                flash(response.json().get('error', 'Error al registrar cliente'), 'error')
        except Exception as e:
            flash(f'Error al conectar con el servidor: {str(e)}', 'error')
    
    return render_template('registro.html')


@app.route('/dashboard')
def dashboard():
    if 'cliente_id' not in session:
        return redirect(url_for('login'))
    
    try:
        # Obtener cuentas del cliente
        response = requests.get(f'{BACKEND_URL}/cuentas?cliente_id={session["cliente_id"]}')
        cuentas = response.json()
        
        return render_template('dashboard.html', 
                             cliente_nombre=session['cliente_nombre'],
                             cuentas=cuentas)
    except Exception as e:
        flash(f'Error al cargar datos: {str(e)}', 'error')
        return render_template('dashboard.html', 
                             cliente_nombre=session['cliente_nombre'],
                             cuentas=[])


@app.route('/transferir', methods=['GET', 'POST'])
def transferir():
    if 'cliente_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        data = {
            'cuenta_origen': request.form.get('cuenta_origen'),
            'cuenta_destino': request.form.get('cuenta_destino'),
            'monto': float(request.form.get('monto')),
            'tipo_transferencia': request.form.get('tipo_transferencia'),
            'concepto': request.form.get('concepto')
        }
        
        try:
            response = requests.post(f'{BACKEND_URL}/transferencias', json=data)
            
            if response.status_code == 201:
                transferencia = response.json()
                flash(f'Transferencia exitosa. Referencia: {transferencia["referencia"]}', 'success')
                return redirect(url_for('comprobante', id=transferencia['id']))
            else:
                flash(response.json().get('error', 'Error al realizar transferencia'), 'error')
        except Exception as e:
            flash(f'Error al conectar con el servidor: {str(e)}', 'error')
    
    try:
        # Obtener cuentas del cliente
        response = requests.get(f'{BACKEND_URL}/cuentas?cliente_id={session["cliente_id"]}')
        cuentas = response.json()
        
        return render_template('transferir.html', 
                             cliente_nombre=session['cliente_nombre'],
                             cuentas=cuentas)
    except Exception as e:
        flash(f'Error al cargar datos: {str(e)}', 'error')
        return render_template('transferir.html', 
                             cliente_nombre=session['cliente_nombre'],
                             cuentas=[])


@app.route('/historial')
def historial():
    if 'cliente_id' not in session:
        return redirect(url_for('login'))
    
    try:
        # Obtener cuentas del cliente
        response_cuentas = requests.get(f'{BACKEND_URL}/cuentas?cliente_id={session["cliente_id"]}')
        cuentas = response_cuentas.json()
        
        # Obtener transferencias de todas las cuentas del cliente
        todas_transferencias = []
        for cuenta in cuentas:
            response = requests.get(f'{BACKEND_URL}/transferencias?cuenta_id={cuenta["id"]}')
            transferencias = response.json()
            todas_transferencias.extend(transferencias)
        
        # Ordenar por fecha
        todas_transferencias.sort(key=lambda x: x['fecha_transferencia'], reverse=True)
        
        return render_template('historial.html', 
                             cliente_nombre=session['cliente_nombre'],
                             transferencias=todas_transferencias)
    except Exception as e:
        flash(f'Error al cargar historial: {str(e)}', 'error')
        return render_template('historial.html', 
                             cliente_nombre=session['cliente_nombre'],
                             transferencias=[])


@app.route('/comprobante/<int:id>')
def comprobante(id):
    if 'cliente_id' not in session:
        return redirect(url_for('login'))
    
    try:
        response = requests.get(f'{BACKEND_URL}/transferencias/{id}')
        transferencia = response.json()
        
        return render_template('comprobante.html', 
                             cliente_nombre=session['cliente_nombre'],
                             transferencia=transferencia)
    except Exception as e:
        flash(f'Error al cargar comprobante: {str(e)}', 'error')
        return redirect(url_for('dashboard'))


@app.route('/crear-cuenta', methods=['GET', 'POST'])
def crear_cuenta():
    if 'cliente_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        data = {
            'cliente_id': session['cliente_id'],
            'tipo_cuenta': request.form.get('tipo_cuenta'),
            'saldo': float(request.form.get('saldo', 0))
        }
        
        try:
            response = requests.post(f'{BACKEND_URL}/cuentas', json=data)
            
            if response.status_code == 201:
                cuenta = response.json()
                flash(f'Cuenta creada exitosamente. Número: {cuenta["numero_cuenta"]}', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Error al crear cuenta', 'error')
        except Exception as e:
            flash(f'Error al conectar con el servidor: {str(e)}', 'error')
    
    return render_template('crear_cuenta.html', cliente_nombre=session['cliente_nombre'])


@app.route('/logout')
def logout():
    session.clear()
    flash('Sesión cerrada exitosamente', 'success')
    return redirect(url_for('index'))


# ============================================
# RUTAS DEUNA
# ============================================

@app.route('/deuna')
def deuna_index():
    if 'cliente_id' not in session:
        return redirect(url_for('login'))
    
    try:
        # Obtener cuentas y alias del cliente
        response_cuentas = requests.get(f'{BACKEND_URL}/cuentas?cliente_id={session["cliente_id"]}')
        cuentas = response_cuentas.json()
        
        response_alias = requests.get(f'{BACKEND_URL}/deuna/alias?cliente_id={session["cliente_id"]}')
        aliases = response_alias.json()
        
        return render_template('deuna/index.html',
                             cliente_nombre=session['cliente_nombre'],
                             cuentas=cuentas,
                             aliases=aliases)
    except Exception as e:
        flash(f'Error al cargar información: {str(e)}', 'error')
        return redirect(url_for('dashboard'))


@app.route('/deuna/alias', methods=['GET', 'POST'])
def deuna_alias():
    if 'cliente_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        data = {
            'alias': request.form.get('alias'),
            'tipo_alias': request.form.get('tipo_alias'),
            'cuenta_id': request.form.get('cuenta_id'),
            'cliente_id': session['cliente_id']
        }
        
        try:
            response = requests.post(f'{BACKEND_URL}/deuna/alias', json=data)
            
            if response.status_code == 201:
                flash('Alias deUna creado exitosamente', 'success')
                return redirect(url_for('deuna_index'))
            else:
                flash(response.json().get('error', 'Error al crear alias'), 'error')
        except Exception as e:
            flash(f'Error al conectar con el servidor: {str(e)}', 'error')
    
    try:
        response = requests.get(f'{BACKEND_URL}/cuentas?cliente_id={session["cliente_id"]}')
        cuentas = response.json()
        
        return render_template('deuna/crear_alias.html',
                             cliente_nombre=session['cliente_nombre'],
                             cuentas=cuentas)
    except Exception as e:
        flash(f'Error al cargar datos: {str(e)}', 'error')
        return redirect(url_for('deuna_index'))


@app.route('/deuna/transferir', methods=['GET', 'POST'])
def deuna_transferir():
    if 'cliente_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        data = {
            'cuenta_origen': request.form.get('cuenta_origen'),
            'alias_destino': request.form.get('alias_destino'),
            'monto': float(request.form.get('monto')),
            'concepto': request.form.get('concepto'),
            'ip_origen': request.remote_addr,
            'dispositivo': request.headers.get('User-Agent', 'Desconocido')
        }
        
        try:
            response = requests.post(f'{BACKEND_URL}/deuna/transferir', json=data)
            
            if response.status_code == 201:
                resultado = response.json()
                transferencia = resultado['transferencia']
                flash(f'Transferencia deUna exitosa. Ref: {transferencia["referencia"]}', 'success')
                return redirect(url_for('comprobante', id=transferencia['id']))
            else:
                error_data = response.json()
                flash(error_data.get('error', 'Error al realizar transferencia'), 'error')
        except Exception as e:
            flash(f'Error al conectar con el servidor: {str(e)}', 'error')
    
    try:
        response = requests.get(f'{BACKEND_URL}/cuentas?cliente_id={session["cliente_id"]}')
        cuentas = response.json()
        
        return render_template('deuna/transferir.html',
                             cliente_nombre=session['cliente_nombre'],
                             cuentas=cuentas)
    except Exception as e:
        flash(f'Error al cargar datos: {str(e)}', 'error')
        return redirect(url_for('deuna_index'))


@app.route('/deuna/recargar', methods=['GET', 'POST'])
def deuna_recargar():
    if 'cliente_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        data = {
            'cuenta_id': request.form.get('cuenta_id'),
            'monto': float(request.form.get('monto')),
            'medio_pago': request.form.get('medio_pago'),
            'ip_origen': request.remote_addr,
            'auto_confirmar': True
        }
        
        try:
            response = requests.post(f'{BACKEND_URL}/deuna/recargar', json=data)
            
            if response.status_code == 201:
                resultado = response.json()
                recarga = resultado['recarga']
                flash(f'Recarga exitosa. Número: {recarga["numero_operacion"]}', 'success')
                return redirect(url_for('deuna_index'))
            else:
                flash(response.json().get('error', 'Error al realizar recarga'), 'error')
        except Exception as e:
            flash(f'Error al conectar con el servidor: {str(e)}', 'error')
    
    try:
        response = requests.get(f'{BACKEND_URL}/cuentas?cliente_id={session["cliente_id"]}')
        cuentas = response.json()
        
        return render_template('deuna/recargar.html',
                             cliente_nombre=session['cliente_nombre'],
                             cuentas=cuentas)
    except Exception as e:
        flash(f'Error al cargar datos: {str(e)}', 'error')
        return redirect(url_for('deuna_index'))


@app.route('/deuna/generar-qr', methods=['GET', 'POST'])
def deuna_generar_qr():
    if 'cliente_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        data = {
            'cuenta_id': request.form.get('cuenta_id'),
            'monto': float(request.form.get('monto')),
            'concepto': request.form.get('concepto'),
            'minutos_expiracion': int(request.form.get('minutos_expiracion', 30))
        }
        
        try:
            response = requests.post(f'{BACKEND_URL}/deuna/generar-qr', json=data)
            
            if response.status_code == 201:
                resultado = response.json()
                cobro = resultado['cobro']
                return render_template('deuna/mostrar_qr.html',
                                     cliente_nombre=session['cliente_nombre'],
                                     cobro=cobro)
            else:
                flash(response.json().get('error', 'Error al generar QR'), 'error')
        except Exception as e:
            flash(f'Error al conectar con el servidor: {str(e)}', 'error')
    
    try:
        response = requests.get(f'{BACKEND_URL}/cuentas?cliente_id={session["cliente_id"]}')
        cuentas = response.json()
        
        return render_template('deuna/generar_qr.html',
                             cliente_nombre=session['cliente_nombre'],
                             cuentas=cuentas)
    except Exception as e:
        flash(f'Error al cargar datos: {str(e)}', 'error')
        return redirect(url_for('deuna_index'))


@app.route('/deuna/pagar-qr', methods=['GET', 'POST'])
def deuna_pagar_qr():
    if 'cliente_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        data = {
            'codigo_qr': request.form.get('codigo_qr'),
            'cuenta_origen': request.form.get('cuenta_origen')
        }
        
        try:
            response = requests.post(f'{BACKEND_URL}/deuna/pagar-qr', json=data)
            
            if response.status_code == 201:
                resultado = response.json()
                transferencia = resultado['transferencia']
                flash(f'Pago QR exitoso. Ref: {transferencia["referencia"]}', 'success')
                return redirect(url_for('comprobante', id=transferencia['id']))
            else:
                flash(response.json().get('error', 'Error al pagar QR'), 'error')
        except Exception as e:
            flash(f'Error al conectar con el servidor: {str(e)}', 'error')
    
    try:
        response = requests.get(f'{BACKEND_URL}/cuentas?cliente_id={session["cliente_id"]}')
        cuentas = response.json()
        
        return render_template('deuna/pagar_qr.html',
                             cliente_nombre=session['cliente_nombre'],
                             cuentas=cuentas)
    except Exception as e:
        flash(f'Error al cargar datos: {str(e)}', 'error')
        return redirect(url_for('deuna_index'))


if __name__ == '__main__':
    app.run(debug=True, port=5002)
