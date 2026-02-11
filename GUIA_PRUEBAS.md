# 🧪 Guía de Pruebas - Sistema deUna

## 📋 Requisitos Previos

1. **Backend activo**: http://localhost:5000
2. **Frontend activo**: http://localhost:5002
3. **Base de datos**: PostgreSQL con datos de prueba cargados

---

## 🔑 Credenciales de Prueba

### Usuario 1: Juan Pérez
- **Cédula**: `1234567890`
- **Cuentas**: 
  - Ahorros 2201234567890 (saldo: $1,500)
  - Corriente 2209876543210 (saldo: $3,000)
- **Alias**: `@juan.perez`, `cel:0987654321`

### Usuario 2: María González
- **Cédula**: `0987654321`
- **Cuentas**:
  - Ahorros 2205555666677 (saldo: $2,500)
  - Corriente 2208888999900 (saldo: $5,000)
- **Alias**: `@maria.gonzalez`

### Usuario 3: Carlos Rodríguez
- **Cédula**: `1122334455`
- **Cuentas**:
  - Ahorros 2203333444455 (saldo: $1,000)
  - Corriente 2207777888899 (saldo: $4,500)
- **Alias**: `email:carlos.rodriguez@email.com`

---

## ✅ Pruebas por Funcionalidad

### 1️⃣ REGISTRO Y VINCULACIÓN (Alias deUna)

**Objetivo**: Crear y gestionar alias para cuentas

**Pasos**:
1. Acceder a http://localhost:5002
2. Clic en "Acceder" → Iniciar sesión con cédula `1234567890`
3. En el dashboard, ir a sección "deUna"
4. Clic en "Crear Alias"

**Casos de Prueba**:

| Prueba | Tipo Alias | Valor | Cuenta | Resultado Esperado |
|--------|-----------|-------|--------|-------------------|
| P1.1 | PERSONALIZADO | `@mitienda` | Cuenta Ahorros | ✅ Alias creado |
| P1.2 | CELULAR | `cel:0991234567` | Cuenta Corriente | ✅ Alias creado |
| P1.3 | EMAIL | `email:juan@test.com` | Cuenta Ahorros | ✅ Alias creado |
| P1.4 | PERSONALIZADO | `@juan.perez` | Cualquiera | ❌ Error: alias ya existe |
| P1.5 | PERSONALIZADO | `juan` | Cualquiera | ❌ Error: formato inválido (falta @) |

**Verificación**:
- Alias aparece en tabla de alias activos
- Estado = "ACTIVO"
- Se puede usar para recibir transferencias

---

### 2️⃣ PAGO/TRANSFERENCIA INMEDIATA

**Objetivo**: Realizar transferencias usando alias deUna

**Pasos**:
1. Iniciar sesión con cédula `1234567890` (Juan)
2. Dashboard → deUna → "Transferir"
3. Seleccionar cuenta origen
4. Ingresar alias destino
5. Ingresar monto
6. Confirmar operación

**Casos de Prueba**:

| Prueba | Cuenta Origen | Alias Destino | Monto | Resultado Esperado |
|--------|--------------|---------------|-------|-------------------|
| P2.1 | Ahorros Juan | `@maria.gonzalez` | $50 | ✅ Transferencia exitosa + comisión $0.30 |
| P2.2 | Corriente Juan | `cel:0987654321` | $100 | ❌ Error: transferencia a propia cuenta |
| P2.3 | Ahorros Juan | `@nosexiste` | $50 | ❌ Error: alias no encontrado |
| P2.4 | Ahorros Juan | `@maria.gonzalez` | $2000 | ❌ Error: saldo insuficiente ($1,500 disponible) |
| P2.5 | Corriente Juan | `email:carlos.rodriguez@email.com` | $25 | ✅ Transferencia exitosa + comisión $0.28 |

**Verificación**:
- Saldo descontado de cuenta origen (monto + comisión)
- Saldo acreditado en cuenta destino (monto exacto)
- Registro de comisión en tabla `comisiones`
- Estado = "CONFIRMADA"
- `fecha_confirmacion` = timestamp actual
- Campos de auditoría: `ip_origen`, `dispositivo`

**Comisiones esperadas**:
- $50: comisión = $0.25 fija + $0.05 (0.1%) = **$0.30**
- $100: comisión = $0.25 fija + $0.10 (0.1%) = **$0.35**

---

### 3️⃣ COBRO CON QR

**Objetivo**: Generar QR para cobrar y pagar escaneando

#### 3A. Generar QR para Cobrar

**Pasos**:
1. Iniciar sesión con cédula `0987654321` (María)
2. Dashboard → deUna → "Generar QR"
3. Seleccionar cuenta para recibir pago
4. Ingresar monto y concepto
5. Generar QR

**Casos de Prueba**:

| Prueba | Cuenta Cobrador | Monto | Concepto | Resultado Esperado |
|--------|----------------|-------|----------|-------------------|
| P3.1 | Ahorros María | $75 | "Venta producto" | ✅ QR generado, válido 15 min |
| P3.2 | Corriente María | $200 | "Servicio consultoría" | ✅ QR generado con código único |
| P3.3 | Ahorros María | $0 | "Test" | ❌ Error: monto debe ser mayor a 0 |

**Verificación**:
- QR image (base64) generado
- Código QR único (UUID)
- `fecha_expiracion` = `fecha_creacion` + 15 minutos
- Estado = "PENDIENTE"
- QR visible en página "Mostrar QR"

#### 3B. Pagar QR

**Pasos**:
1. Copiar código QR generado (ej: `QR-abc123...`)
2. Cerrar sesión
3. Iniciar sesión con cédula `1234567890` (Juan)
4. Dashboard → deUna → "Pagar QR"
5. Ingresar código QR
6. Seleccionar cuenta de pago
7. Confirmar

**Casos de Prueba**:

| Prueba | Código QR | Cuenta Pago | Resultado Esperado |
|--------|----------|-------------|-------------------|
| P3.4 | QR válido (P3.1) | Corriente Juan | ✅ Pago exitoso, saldos actualizados |
| P3.5 | QR ya pagado | Cualquiera | ❌ Error: QR ya utilizado |
| P3.6 | `QR-NOEXISTE` | Cualquiera | ❌ Error: QR no encontrado |
| P3.7 | QR expirado (+15 min) | Cualquiera | ❌ Error: QR expirado |

**Verificación**:
- Estado QR cambia: "PENDIENTE" → "PAGADO"
- `fecha_pago` = timestamp actual
- Transferencia creada y vinculada (`transferencia_id`)
- Saldo descontado de pagador + comisión
- Saldo acreditado a cobrador (monto exacto)

---

### 4️⃣ COMISIONES Y TRAZABILIDAD

**Objetivo**: Verificar cálculo automático de comisiones y auditoría

**Casos de Prueba**:

| Prueba | Operación | Monto | Comisión Esperada | Fórmula |
|--------|-----------|-------|------------------|---------|
| P4.1 | Transferencia deUna | $50 | $0.30 | $0.25 fijo + ($50 × 0.1%) |
| P4.2 | Transferencia deUna | $1000 | $1.25 | $0.25 fijo + ($1000 × 0.1%) |
| P4.3 | Recarga tarjeta | $100 | $1.00 | $100 × 1% |
| P4.4 | Transferencia interna | $500 | $0.00 | Sin comisión |

**Verificación de Trazabilidad**:
- **Tabla `transferencias`**:
  - `ip_origen`: dirección IP capturada
  - `dispositivo`: user agent del navegador
  - `fecha_transferencia`: timestamp creación
  - `fecha_confirmacion`: timestamp confirmación
  - `referencia`: código único
  
- **Tabla `comisiones`** (registro de comisión cobrada):
  - Crear transferencia → verificar en DB nueva fila en `comisiones`
  - Monto calculado correctamente

**Query SQL para verificar**:
```sql
SELECT t.referencia, t.monto, t.comision, t.ip_origen, 
       t.dispositivo, t.fecha_transferencia, t.estado
FROM transferencias t
ORDER BY t.fecha_transferencia DESC
LIMIT 5;
```

---

### 5️⃣ RECARGA DE SALDO

**Objetivo**: Recargar saldo en cuenta deUna

**Pasos**:
1. Iniciar sesión con cédula `1122334455` (Carlos)
2. Dashboard → deUna → "Recargar"
3. Seleccionar cuenta a recargar
4. Ingresar monto
5. Seleccionar medio de pago
6. Confirmar

**Casos de Prueba**:

| Prueba | Cuenta | Monto | Medio Pago | Resultado Esperado |
|--------|--------|-------|------------|-------------------|
| P5.1 | Ahorros Carlos | $100 | Tarjeta débito | ✅ Recarga exitosa + comisión $1.00 |
| P5.2 | Corriente Carlos | $250 | Tarjeta crédito | ✅ Recarga exitosa + comisión $2.50 |
| P5.3 | Ahorros Carlos | $50 | Efectivo | ✅ Recarga exitosa + comisión $0.50 |
| P5.4 | Ahorros Carlos | $3 | Cualquiera | ❌ Error: monto mínimo $5 |
| P5.5 | Corriente Carlos | $600 | Cualquiera | ❌ Error: monto máximo $500 |

**Medios de Pago Disponibles**:
- Tarjeta débito
- Tarjeta crédito
- Transferencia bancaria
- Efectivo

**Verificación**:
- Saldo cuenta incrementa en monto exacto (sin comisión)
- Estado = "CONFIRMADA" (auto-confirmación)
- `fecha_confirmacion` = timestamp actual
- `numero_operacion` único generado
- Comisión: 1% del monto recargado

---

### 6️⃣ ESTADOS Y CONCILIACIÓN

**Objetivo**: Verificar transiciones de estado y conciliación

**Estados de Transferencia**:
```
PENDIENTE → CONFIRMADA → [FALLIDA/REVERSADA]
```

**Casos de Prueba**:

| Prueba | Estado Inicial | Acción | Estado Final |
|--------|---------------|--------|--------------|
| P6.1 | PENDIENTE | Transferencia exitosa | CONFIRMADA |
| P6.2 | PENDIENTE | Error en validación | FALLIDA |
| P6.3 | CONFIRMADA | Solicitud reversión | REVERSADA |

**Verificación Manual (Base de Datos)**:

```sql
-- Ver todas las transferencias con sus estados
SELECT t.id, t.referencia, t.monto, t.estado, 
       t.fecha_transferencia, t.fecha_confirmacion,
       c_origen.numero_cuenta AS cuenta_origen,
       c_destino.numero_cuenta AS cuenta_destino,
       a.alias AS alias_destino
FROM transferencias t
LEFT JOIN cuentas c_origen ON t.cuenta_origen_id = c_origen.id
LEFT JOIN cuentas c_destino ON t.cuenta_destino_id = c_destino.id
LEFT JOIN alias_deuna a ON t.alias_destino = a.alias
ORDER BY t.fecha_transferencia DESC;

-- Conciliación de saldos
SELECT c.numero_cuenta, c.saldo,
       (SELECT COALESCE(SUM(monto), 0) FROM transferencias WHERE cuenta_destino_id = c.id AND estado = 'CONFIRMADA') AS total_recibido,
       (SELECT COALESCE(SUM(monto_total), 0) FROM transferencias WHERE cuenta_origen_id = c.id AND estado = 'CONFIRMADA') AS total_enviado
FROM cuentas c;
```

**Verificación en Frontend**:
- Dashboard → Historial de transacciones
- Filtrar por estado
- Verificar badges de color:
  - 🟢 CONFIRMADA = verde
  - 🟡 PENDIENTE = amarillo
  - 🔴 FALLIDA = rojo
  - 🔄 REVERSADA = gris

---

## 🚀 Flujo de Prueba Completo (E2E)

### Escenario: "Compra en Tienda Online"

**Actores**:
- **Comprador**: Juan Pérez (cédula: 1234567890)
- **Vendedor**: María González (cédula: 0987654321)

**Pasos**:

1. **Vendedor crea alias** (si no tiene):
   - Login como María
   - Crear alias: `@mitienda.ec`

2. **Vendedor genera QR de cobro**:
   - deUna → Generar QR
   - Monto: $85 por producto
   - Concepto: "Compra auriculares Bluetooth"
   - Copiar código QR generado

3. **Comprador paga el QR**:
   - Login como Juan
   - deUna → Pagar QR
   - Pegar código QR
   - Seleccionar cuenta Corriente
   - Confirmar pago

4. **Verificaciones**:
   - ✅ Juan: saldo reducido en $85.30 ($85 + $0.30 comisión)
   - ✅ María: saldo aumentado en $85.00 (sin comisión)
   - ✅ QR estado = "PAGADO"
   - ✅ Transferencia estado = "CONFIRMADA"
   - ✅ Historial de ambos muestra la operación

---

## 📊 Checklist de Funcionalidades

Marcar cada funcionalidad probada:

- [ ] **F1**: Crear alias personalizado
- [ ] **F2**: Crear alias con celular
- [ ] **F3**: Crear alias con email
- [ ] **F4**: Transferir usando alias
- [ ] **F5**: Validación saldo insuficiente
- [ ] **F6**: Validación alias inexistente
- [ ] **F7**: Generar QR de cobro
- [ ] **F8**: Pagar QR válido
- [ ] **F9**: Validación QR expirado
- [ ] **F10**: Validación QR ya pagado
- [ ] **F11**: Recargar saldo con tarjeta
- [ ] **F12**: Validación monto mínimo recarga
- [ ] **F13**: Cálculo correcto de comisiones
- [ ] **F14**: Registro de auditoría (IP, dispositivo)
- [ ] **F15**: Estados de transferencia (PENDIENTE → CONFIRMADA)
- [ ] **F16**: Historial de transacciones

---

## 🔍 Consultas SQL Útiles

```sql
-- Ver todos los alias activos
SELECT a.alias, a.tipo_alias, c.numero_cuenta, cl.nombre, cl.apellido
FROM alias_deuna a
JOIN cuentas c ON a.cuenta_id = c.id
JOIN clientes cl ON a.cliente_id = cl.id
WHERE a.estado = 'ACTIVO';

-- Balance de cuenta con movimientos
SELECT 
    c.numero_cuenta,
    c.saldo AS saldo_actual,
    COUNT(DISTINCT t_origen.id) AS transferencias_enviadas,
    COUNT(DISTINCT t_destino.id) AS transferencias_recibidas,
    COUNT(DISTINCT r.id) AS recargas
FROM cuentas c
LEFT JOIN transferencias t_origen ON c.id = t_origen.cuenta_origen_id
LEFT JOIN transferencias t_destino ON c.id = t_destino.cuenta_destino_id
LEFT JOIN recargas r ON c.id = r.cuenta_id
WHERE c.numero_cuenta = '2201234567890'
GROUP BY c.id;

-- Comisiones generadas hoy
SELECT tipo_operacion, COUNT(*) AS cantidad, SUM(comision_fija) AS total_comisiones
FROM comisiones
WHERE DATE(fecha_creacion) = CURRENT_DATE
GROUP BY tipo_operacion;

-- QR codes pendientes
SELECT codigo_qr, monto, concepto, fecha_creacion, fecha_expiracion,
       CASE 
           WHEN fecha_expiracion < NOW() THEN 'EXPIRADO'
           ELSE 'VIGENTE'
       END AS validez
FROM cobros_qr
WHERE estado = 'PENDIENTE';
```

---

## ⚠️ Problemas Comunes

| Problema | Solución |
|----------|----------|
| "Alias no encontrado" | Verificar que el alias exista y esté ACTIVO en DB |
| "Saldo insuficiente" | Recordar incluir comisión en el cálculo |
| "QR expirado" | QR válido por 15 min, generar uno nuevo |
| Comisión incorrecta | Verificar tabla `comisiones` con reglas actuales |
| Estado PENDIENTE no cambia | Verificar lógica de confirmación automática |

---

## 📞 Contacto

Si encuentras errores o tienes dudas:
1. Revisar logs en terminal del backend
2. Verificar base de datos con queries SQL
3. Consultar documentación en README.md
