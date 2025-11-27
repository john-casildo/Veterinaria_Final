"""Migracion 4: Sistema de facturacion

Revision ID: 2091e3fe9524
Revises: 886f1b43163c
Create Date: ...

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import table, column
from sqlalchemy.orm import Session
import datetime
import random

# revision identifiers, used by Alembic.
revision: str = '2091e3fe9524' 
down_revision: Union[str, None] = '886f1b43163c' # Apunta a la Migración 3
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# Definición del Enum para 'payment_status'
payment_status_enum = sa.Enum('pending', 'partial', 'paid', 'overdue', name='payment_status_enum')


# --- Requisito especial: Migración de Datos ---

# 1. Tabla 'appointments' (de donde leeremos)
appointments_table = table('appointments',
    column('appointment_id', sa.Integer),
    column('status', sa.String),
    column('appointment_date', sa.DateTime) # Usamos la fecha para 'issue_date'
)

# 2. Tabla 'invoices' (donde escribiremos)
invoices_table = table('invoices',
    column('appointment_id', sa.Integer),
    column('invoice_number', sa.String),
    column('issue_date', sa.Date),
    column('subtotal', sa.Numeric),
    column('tax_amount', sa.Numeric),
    column('total_amount', sa.Numeric),
    column('payment_status', sa.String),
    column('payment_date', sa.DateTime)
)

def populate_historical_invoices():
    """
    Genera facturas retroactivas para todas las citas 'completed'.
    """
    bind = op.get_bind()
    session = Session(bind=bind)
    
    # 1. Encontrar todas las citas 'completed'
    completed_apps = session.execute(
        sa.select(appointments_table).where(appointments_table.c.status == 'completed')
    ).fetchall()
    
    if not completed_apps:
        print("No hay citas completadas para generar facturas retroactivas.")
        return

    print(f"M4: Encontradas {len(completed_apps)} citas completadas. Generando facturas...")
    
    # 2. Preparar los datos falsos
    invoices_to_create = []
    invoice_counter = 1
    
    for app in completed_apps:
        # Lógica de facturación simple
        subtotal = round(random.uniform(50.0, 300.0), 2)
        tax_rate = 0.13 # 13% de impuesto (ejemplo)
        tax = round(subtotal * tax_rate, 2)
        total = subtotal + tax
        
        # Asumimos que la mayoría de facturas históricas están 'paid'
        status = 'paid' if random.random() > 0.1 else 'pending' # 90% pagadas
        payment_date = app.appointment_date + datetime.timedelta(days=random.randint(1, 5)) if status == 'paid' else None
        
        invoices_to_create.append({
            'appointment_id': app.appointment_id,
            'invoice_number': f"INV-HIST-{invoice_counter:05d}",
            'issue_date': app.appointment_date.date(), # La fecha de la factura es la fecha de la cita
            'subtotal': subtotal,
            'tax_amount': tax,
            'total_amount': total,
            'payment_status': status,
            'payment_date': payment_date
        })
        invoice_counter += 1
    
    # 3. Insertar los datos en la nueva tabla
    if invoices_to_create:
        op.bulk_insert(invoices_table, invoices_to_create)
        print(f"M4: Insertadas {len(invoices_to_create)} facturas retroactivas.")

    session.commit()


def upgrade() -> None:
    print("M4: Ejecutando UPGRADE...")
    
    # 1. Crear el tipo Enum en la BD, con 'checkfirst=True'
    # Esto es robusto: lo crea si no existe, y no falla si ya existe.
    #payment_status_enum.create(op.get_bind(), checkfirst=True)
    
    # 2. Crear la tabla 'invoices'
    op.create_table('invoices',
    sa.Column('invoice_id', sa.Integer(), nullable=False),
    sa.Column('appointment_id', sa.Integer(), nullable=False),
    sa.Column('invoice_number', sa.String(length=50), nullable=False),
    sa.Column('issue_date', sa.Date(), nullable=False),
    sa.Column('subtotal', sa.Numeric(precision=10, scale=2), nullable=False),
    sa.Column('tax_amount', sa.Numeric(precision=10, scale=2), nullable=False),
    sa.Column('total_amount', sa.Numeric(precision=10, scale=2), nullable=False),

    # !! MALDITA LINEA !!
    sa.Column('payment_status', payment_status_enum, nullable=False),

    sa.Column('payment_date', sa.DateTime(), nullable=True),
    sa.ForeignKeyConstraint(['appointment_id'], ['appointments.appointment_id'], ),
    sa.PrimaryKeyConstraint('invoice_id'),
    sa.UniqueConstraint('appointment_id')
    )
    op.create_index(op.f('ix_invoices_invoice_id'), 'invoices', ['invoice_id'], unique=False)
    op.create_index(op.f('ix_invoices_invoice_number'), 'invoices', ['invoice_number'], unique=True)
    
    print("M4: Tabla 'invoices' creada.")

    # 3. Ejecución del Requisito Especial (sin cambios)
    try:
        print("M4: Ejecutando migración de datos (Facturas retroactivas)...")
        populate_historical_invoices()
        print("M4: Migración de datos UPGRADE completada.")
    except Exception as e:
        print(f"Error durante la migración de datos (upgrade M4): {e}")
        print("Continuando sin poblar facturas...")
        
    print("M4: UPGRADE completado.")


def downgrade() -> None:
    print("M4: Ejecutando DOWNGRADE...")
    
    # 1. Eliminar la tabla (esto elimina datos, pero es esperado en un downgrade)
    op.drop_index(op.f('ix_invoices_invoice_number'), table_name='invoices')
    op.drop_index(op.f('ix_invoices_invoice_id'), table_name='invoices')
    op.drop_table('invoices')
    
    # 2. Eliminar el tipo Enum de la BD
    payment_status_enum.drop(op.get_bind())
    
    print("M4: DOWNGRADE completado. Tabla 'invoices' y tipo Enum eliminados.")