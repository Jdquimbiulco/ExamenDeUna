# Script de inicialización de la base de datos
# Ejecutar este script para crear datos de prueba para deUna

from app import app, db, Cliente, Cuenta, Transferencia, AliasDeUna, Recarga, Comision, CobroQR
from decimal import Decimal
from datetime import datetime, timedelta
import random

def init_database():
    with app.app_context():
        # Crear todas las tablas
        print("Creando tablas...")
        db.create_all()
        
        # Verificar si ya existen datos
        if Cliente.query.first():
            print("La base de datos ya contiene datos.")
            respuesta = input("¿Desea eliminar y recrear los datos? (s/n): ")
            if respuesta.lower() != 's':
                return
            else:
                # Limpiar tablas en orden correcto
                print("Limpiando datos existentes...")
                CobroQR.query.delete()
                Recarga.query.delete()
                Transferencia.query.delete()
                AliasDeUna.query.delete()
                Comision.query.delete()
                Cuenta.query.delete()
                Cliente.query.delete()
                db.session.commit()
        
        print("\n" + "="*60)
        print("INICIALIZANDO BASE DE DATOS DEUNA")
        print("="*60 + "\n")
        
        # Crear clientes de prueba (10 clientes)
        print("📝 Creando clientes...")
        clientes_data = [
            {'cedula': '1234567890', 'nombre': 'Juan', 'apellido': 'Pérez', 'email': 'juan.perez@email.com', 'telefono': '0987654321'},
            {'cedula': '0987654321', 'nombre': 'María', 'apellido': 'González', 'email': 'maria.gonzalez@email.com', 'telefono': '0991234567'},
            {'cedula': '1122334455', 'nombre': 'Carlos', 'apellido': 'Rodríguez', 'email': 'carlos.rodriguez@email.com', 'telefono': '0998877665'},
            {'cedula': '2233445566', 'nombre': 'Ana', 'apellido': 'Martínez', 'email': 'ana.martinez@email.com', 'telefono': '0987123456'},
            {'cedula': '3344556677', 'nombre': 'Luis', 'apellido': 'López', 'email': 'luis.lopez@email.com', 'telefono': '0991987654'},
            {'cedula': '4455667788', 'nombre': 'Carmen', 'apellido': 'Sánchez', 'email': 'carmen.sanchez@email.com', 'telefono': '0998765432'},
            {'cedula': '5566778899', 'nombre': 'Pedro', 'apellido': 'Ramírez', 'email': 'pedro.ramirez@email.com', 'telefono': '0987456789'},
            {'cedula': '6677889900', 'nombre': 'Laura', 'apellido': 'Torres', 'email': 'laura.torres@email.com', 'telefono': '0991876543'},
            {'cedula': '7788990011', 'nombre': 'Miguel', 'apellido': 'Flores', 'email': 'miguel.flores@email.com', 'telefono': '0998123456'},
            {'cedula': '8899001122', 'nombre': 'Sofia', 'apellido': 'Castro', 'email': 'sofia.castro@email.com', 'telefono': '0987876543'}
        ]
        
        clientes = []
        for data in clientes_data:
            cliente = Cliente(**data)
            db.session.add(cliente)
            clientes.append(cliente)
        
        db.session.commit()
        print(f"✓ {len(clientes)} clientes creados")
        
        # Crear cuentas de prueba (2 cuentas por cliente = 20 cuentas)
        print("💳 Creando cuentas...")
        cuentas = []
        for cliente in clientes:
            # Cuenta de Ahorros
            cuenta_ahorro = Cuenta(
                numero_cuenta=f"220{random.randint(1000000000, 9999999999)}",
                tipo_cuenta='Ahorros',
                saldo=Decimal(str(random.randint(1000, 10000))),
                estado='Activa',
                cliente_id=cliente.id
            )
            cuentas.append(cuenta_ahorro)
            db.session.add(cuenta_ahorro)
            
            # Cuenta Corriente
            cuenta_corriente = Cuenta(
                numero_cuenta=f"220{random.randint(1000000000, 9999999999)}",
                tipo_cuenta='Corriente',
                saldo=Decimal(str(random.randint(2000, 15000))),
                estado='Activa',
                cliente_id=cliente.id
            )
            cuentas.append(cuenta_corriente)
            db.session.add(cuenta_corriente)
        
        db.session.commit()
        print(f"✓ {len(cuentas)} cuentas creadas")
        
        # Crear alias deUna (mínimo 10 alias)
        print("🔖 Creando alias deUna...")
        alias_data = [
            {'alias': '@juan.perez', 'tipo': 'PERSONALIZADO'},
            {'alias': 'cel:0987654321', 'tipo': 'CELULAR'},
            {'alias': '@maria.gonzalez', 'tipo': 'PERSONALIZADO'},
            {'alias': 'cel:0991234567', 'tipo': 'CELULAR'},
            {'alias': '@carlos.rodriguez', 'tipo': 'PERSONALIZADO'},
            {'alias': 'email:ana.martinez@email.com', 'tipo': 'EMAIL'},
            {'alias': '@luis.lopez', 'tipo': 'PERSONALIZADO'},
            {'alias': 'cel:0991987654', 'tipo': 'CELULAR'},
            {'alias': '@carmen.sanchez', 'tipo': 'PERSONALIZADO'},
            {'alias': 'email:pedro.ramirez@email.com', 'tipo': 'EMAIL'},
            {'alias': '@laura.torres', 'tipo': 'PERSONALIZADO'},
            {'alias': 'cel:0998123456', 'tipo': 'CELULAR'},
        ]
        
        aliases = []
        for i, data in enumerate(alias_data):
            if i < len(cuentas):
                alias = AliasDeUna(
                    alias=data['alias'],
                    tipo_alias=data['tipo'],
                    cuenta_id=cuentas[i].id,
                    cliente_id=cuentas[i].cliente_id
                )
                db.session.add(alias)
                aliases.append(alias)
        
        db.session.commit()
        print(f"✓ {len(aliases)} alias deUna creados")
        
        # Crear comisiones
        print("💰 Configurando comisiones...")
        comisiones_data = [
            {
                'tipo_operacion': 'TRANSFERENCIA_DEUNA',
                'monto_minimo': Decimal('0.00'),
                'monto_maximo': Decimal('5000.00'),
                'comision_fija': Decimal('0.25'),
                'comision_porcentaje': Decimal('0.10')
            },
            {
                'tipo_operacion': 'TRANSFERENCIA_INTER',
                'monto_minimo': Decimal('0.00'),
                'monto_maximo': None,
                'comision_fija': Decimal('0.50'),
                'comision_porcentaje': Decimal('0.20')
            },
            {
                'tipo_operacion': 'RECARGA',
                'monto_minimo': Decimal('5.00'),
                'monto_maximo': Decimal('500.00'),
                'comision_fija': Decimal('0.00'),
                'comision_porcentaje': Decimal('1.00')
            },
            {
                'tipo_operacion': 'TRANSFERENCIA_INTERNA',
                'monto_minimo': Decimal('0.00'),
                'monto_maximo': None,
                'comision_fija': Decimal('0.00'),
                'comision_porcentaje': Decimal('0.00')
            }
        ]
        
        for data in comisiones_data:
            comision = Comision(**data)
            db.session.add(comision)
        
        db.session.commit()
        print(f"✓ {len(comisiones_data)} comisiones configuradas")
        
        # Crear transferencias de ejemplo
        print("💸 Creando transferencias de ejemplo...")
        transferencias_count = 0
        for i in range(15):
            origen = random.choice(cuentas)
            destino = random.choice([c for c in cuentas if c.id != origen.id])
            monto = Decimal(str(random.randint(10, 500)))
            
            if origen.saldo >= monto:
                referencia = f"TRF202602{random.randint(10000000, 99999999)}"
                
                transferencia = Transferencia(
                    cuenta_origen_id=origen.id,
                    cuenta_destino_id=destino.id,
                    monto=monto,
                    comision=Decimal('0.25'),
                    monto_total=monto + Decimal('0.25'),
                    tipo_transferencia=random.choice(['deUna', 'Interna', 'Interbancaria']),
                    concepto='Transferencia de prueba',
                    referencia=referencia,
                    estado='CONFIRMADA',
                    fecha_confirmacion=datetime.now()
                )
                
                origen.saldo -= (monto + Decimal('0.25'))
                destino.saldo += monto
                
                db.session.add(transferencia)
                transferencias_count += 1
        
        db.session.commit()
        print(f"✓ {transferencias_count} transferencias creadas")
        
        # Crear recargas de ejemplo
        print("🔋 Creando recargas de ejemplo...")
        recargas_count = 0
        for i in range(10):
            cuenta = random.choice(cuentas)
            monto = Decimal(str(random.randint(20, 200)))
            
            recarga = Recarga(
                cuenta_id=cuenta.id,
                monto=monto,
                comision=Decimal('0.00'),
                medio_pago=random.choice(['EFECTIVO', 'TARJETA', 'TRANSFERENCIA']),
                numero_operacion=f"REC202602{random.randint(10000000, 99999999)}",
                estado='CONFIRMADA',
                fecha_confirmacion=datetime.now()
            )
            
            cuenta.saldo += monto
            db.session.add(recarga)
            recargas_count += 1
        
        db.session.commit()
        print(f"✓ {recargas_count} recargas creadas")
        
        print("\n" + "="*60)
        print("✅ BASE DE DATOS DEUNA INICIALIZADA EXITOSAMENTE!")
        print("="*60 + "\n")
        
        print("📊 RESUMEN:")
        print(f"   • Clientes: {len(clientes)}")
        print(f"   • Cuentas: {len(cuentas)}")
        print(f"   • Alias deUna: {len(aliases)}")
        print(f"   • Comisiones: {len(comisiones_data)}")
        print(f"   • Transferencias: {transferencias_count}")
        print(f"   • Recargas: {recargas_count}")
        
        print("\n🔐 CREDENCIALES DE PRUEBA (usar cédula para login):")
        print("-" * 60)
        for i, cliente in enumerate(clientes[:5]):  # Mostrar solo los primeros 5
            print(f"   {i+1}. {cliente.nombre} {cliente.apellido}")
            print(f"      Cédula: {cliente.cedula}")
            cuentas_cliente = [c for c in cuentas if c.cliente_id == cliente.id]
            for cuenta in cuentas_cliente:
                print(f"      └─ {cuenta.tipo_cuenta}: {cuenta.numero_cuenta} (${float(cuenta.saldo):.2f})")
            alias_cliente = [a for a in aliases if a.cliente_id == cliente.id]
            for alias in alias_cliente:
                print(f"         Alias deUna: {alias.alias}")
            print()

if __name__ == '__main__':
    init_database()
