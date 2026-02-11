# 🚀 Guía de Instalación y Ejecución - Sistema deUna

## ✅ Instalación Completada

Se ha instalado y configurado el proyecto completo con las siguientes características:

### Nuevas Funcionalidades deUna

✨ **TRANSFERIR**
- Transferencias instantáneas usando alias (@usuario)
- Transferencias con celular (cel:099...)
- Transferencias con email (email:usuario@mail.com)
- Cálculo automático de comisiones
- Estados: PENDIENTE → CONFIRMADA → FALLIDA/REVERSADA

✨ **RECARGA**
- Recarga de saldo mediante múltiples medios
- Comisiones configurables
- Confirmación instantánea
- Historial completo

✨ **Cobro con QR**
- Generación de QR con expiración
- Pago mediante escaneo
- Estados y trazabilidad

✨ **Sistema de Alias**
- Alias personalizados (@usuario)
- Vinculación con celular
- Vinculación con email

## 📦 Dependencias Instaladas

### Backend
- ✅ Flask 3.0.0
- ✅ Flask-SQLAlchemy 3.1.1
- ✅ Flask-CORS 4.0.0
- ✅ psycopg 3.2.3
- ✅ psycopg-binary 3.2.3
- ✅ python-dotenv 1.0.0
- ✅ qrcode 7.4.2
- ✅ Pillow 10.1.0

### Frontend
- ✅ Flask 3.0.0
- ✅ requests 2.31.0
- ✅ python-dotenv 1.0.0

## 🗄️ Configuración de Base de Datos

El archivo `.env` ya está creado en `backend/.env` con:
```
DATABASE_URL=postgresql+psycopg://postgres:root@localhost:5432/banco_pichincha
FLASK_ENV=development
FLASK_APP=app.py
```

## 📋 Pasos para Ejecutar

### 1. Instalar PostgreSQL (si no lo tienes)

**Fedora/RHEL:**
```bash
sudo dnf install postgresql postgresql-server postgresql-devel
sudo postgresql-setup --initdb
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib libpq-dev
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### 2. Configurar PostgreSQL

```bash
# Cambiar a usuario postgres
sudo -u postgres psql

# En psql, ejecutar:
ALTER USER postgres WITH PASSWORD 'root';
CREATE DATABASE banco_pichincha;
\q
```

### 3. Inicializar la Base de Datos

```bash
cd /home/diego/Descargas/ConjuntaDatos/ProyectoBaseAvanzada/backend
/home/diego/Descargas/ConjuntaDatos/ProyectoBaseAvanzada/.venv/bin/python init_db.py
```

Este script creará:
- ✅ 10 clientes de prueba
- ✅ 20 cuentas bancarias
- ✅ 12 alias deUna
- ✅ 4 tipos de comisiones
- ✅ 15 transferencias de ejemplo
- ✅ 10 recargas de ejemplo

### 4. Ejecutar Backend (Terminal 1)

```bash
cd /home/diego/Descargas/ConjuntaDatos/ProyectoBaseAvanzada/backend
/home/diego/Descargas/ConjuntaDatos/ProyectoBaseAvanzada/.venv/bin/python app.py
```

El backend estará disponible en: http://localhost:5000

### 5. Ejecutar Frontend (Terminal 2)

```bash
cd /home/diego/Descargas/ConjuntaDatos/ProyectoBaseAvanzada/frontend
/home/diego/Descargas/ConjuntaDatos/ProyectoBaseAvanzada/.venv/bin/python app.py
```

El frontend estará disponible en: http://localhost:5001

### 6. Acceder a la Aplicación

Abre tu navegador en: **http://localhost:5001**

## 👤 Credenciales de Prueba

Usar la **cédula** para iniciar sesión:

| Cédula | Nombre | Alias deUna |
|--------|--------|-------------|
| 1234567890 | Juan Pérez | @juan.perez, cel:0987654321 |
| 0987654321 | María González | @maria.gonzalez |
| 1122334455 | Carlos Rodríguez | email:carlos.rodriguez@email.com |

## 🎯 Funcionalidades Principales

### En el Dashboard
1. Ver banner de **deUna** con acceso directo
2. Ver todas tus cuentas y saldos
3. Acceso rápido a operaciones

### En deUna
1. **Transferir con deUna**
   - Usa alias como @usuario, cel:099... o email:...
   - Comisión: $0.25 + 0.10% del monto
   - Instantáneo

2. **Recargar Saldo**
   - Monto mínimo: $5.00
   - Máximo: $500.00
   - Comisión: 1%
   - Medios: Tarjeta, Transferencia, Efectivo

3. **Generar QR de Cobro**
   - Monto personalizado
   - Expiración configurable (15 min - 24h)
   - Código QR automático

4. **Pagar QR**
   - Ingresa el código del QR
   - Confirmación instantánea

5. **Crear Alias**
   - Personalizado (@usuario)
   - Celular (cel:099...)
   - Email (email:...)

## 🗂️ Estructura de Archivos Creados/Modificados

### Backend
- ✅ `backend/app.py` - Modelos y API REST completa
- ✅ `backend/init_db.py` - Script de inicialización con datos de prueba
- ✅ `backend/requirements.txt` - Dependencias actualizadas
- ✅ `backend/.env` - Variables de entorno

### Frontend
- ✅ `frontend/app.py` - Rutas deUna
- ✅ `frontend/templates/deuna/index.html` - Portal principal deUna
- ✅ `frontend/templates/deuna/transferir.html` - Transferir con alias
- ✅ `frontend/templates/deuna/recargar.html` - Recargar saldo
- ✅ `frontend/templates/deuna/generar_qr.html` - Generar QR
- ✅ `frontend/templates/deuna/mostrar_qr.html` - Mostrar QR generado
- ✅ `frontend/templates/deuna/pagar_qr.html` - Pagar QR
- ✅ `frontend/templates/deuna/crear_alias.html` - Crear alias
- ✅ `frontend/templates/dashboard.html` - Dashboard actualizado con banner deUna

### Base de Datos
- ✅ `database_setup.sql` - Script SQL actualizado

### Documentación
- ✅ `README.md` - Documentación completa del proyecto

## 📊 Nuevas Tablas en Base de Datos

1. **alias_deuna** - Alias para transferencias
2. **recargas** - Historial de recargas
3. **cobros_qr** - QR generados
4. **comisiones** - Configuración de comisiones
5. **transferencias** (actualizada) - Con campos para deUna

## 🔌 API Endpoints

### deUna
- `GET/POST /api/deuna/alias` - Gestión de alias
- `GET /api/deuna/alias/<alias>` - Buscar alias
- `POST /api/deuna/transferir` - Transferir con alias
- `POST /api/deuna/recargar` - Recargar saldo
- `GET /api/deuna/recargas` - Listar recargas
- `POST /api/deuna/generar-qr` - Generar QR
- `POST /api/deuna/pagar-qr` - Pagar QR
- `GET/POST /api/deuna/comisiones` - Gestión de comisiones

### Tradicionales
- `GET/POST /api/clientes`
- `GET/POST /api/cuentas`
- `GET/POST /api/transferencias`

## 🎨 Características del Sistema

- ✅ Estados de transacción auditable
- ✅ Comisiones configurables por operación
- ✅ QR con expiración temporal
- ✅ Validación de saldo antes de transferir
- ✅ Referencias únicas por transacción
- ✅ Auditoría completa (IP, dispositivo, fechas)
- ✅ Interfaz moderna y responsive
- ✅ Animaciones y feedback visual

## 🐛 Solución de Problemas

### Error de conexión a PostgreSQL
Verifica que PostgreSQL esté corriendo:
```bash
sudo systemctl status postgresql
```

Si está apagado:
```bash
sudo systemctl start postgresql
```

### Error de autenticación
Verifica la contraseña en `backend/.env` y en PostgreSQL

### Error libpq
Instala las librerías de desarrollo:
```bash
# Fedora
sudo dnf install libpq-devel

# Ubuntu
sudo apt install libpq-dev
```

## 📞 Soporte

Este proyecto está listo para ejecutarse. Si tienes problemas:
1. Verifica que PostgreSQL esté instalado y corriendo
2. Verifica las credenciales en `backend/.env`
3. Asegúrate de ejecutar `init_db.py` antes de usar la aplicación

## 🎉 ¡Listo!

El proyecto está completamente configurado y listo para usar. Solo necesitas:
1. Iniciar PostgreSQL
2. Ejecutar `init_db.py`
3. Iniciar backend y frontend
4. Acceder a http://localhost:5001

**¡Disfruta del sistema deUna!** 🚀
