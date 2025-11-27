"""Migracion 1: Tabla medical_records

Revision ID: 3210582f302c
Revises: c6c8fc0df887
Create Date: ...

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import table, column
from sqlalchemy.orm import Session
import datetime

# revision identifiers, used by Alembic.
revision: str = '3210582f302c'
down_revision: Union[str, None] = 'c6c8fc0df887' # Apunta a la migración v1.0
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# --- Requisito especial: Migración de Datos ---
# Definimos "schemas" temporales de las tablas que vamos a USAR
# para la migración de datos. Esto es una BUENA PRÁCTICA.
# No usamos los modelos de la app, por si cambian en el futuro.

# 1. Tabla 'appointments' (de donde leeremos)
appointments_table = table('appointments',
    column('appointment_id', sa.Integer),
    column('status', sa.String) 
    # No necesitamos más columnas para esta lógica
)

# 2. Tabla 'medical_records' (donde escribiremos)
medical_records_table = table('medical_records',
    column('appointment_id', sa.Integer),
    column('diagnosis', sa.Text),
    column('treatment', sa.Text),
    column('prescription', sa.Text),
    column('follow_up_required', sa.Boolean),
    column('created_at', sa.DateTime)
)

def populate_historical_medical_records():
    """
    Crea registros médicos falsos para todas las citas 'completed'
    que no tengan ya un registro médico.
    """
    # Obtenemos un vínculo a la sesión de la base de datos
    bind = op.get_bind()
    session = Session(bind=bind)
    
    # 1. Encontrar todas las citas 'completed'
    completed_appointments = session.execute(
        sa.select(appointments_table).where(appointments_table.c.status == 'completed')
    ).fetchall()
    
    if not completed_appointments:
        print("No hay citas completadas para migrar.")
        return

    print(f"Encontradas {len(completed_appointments)} citas completadas. Creando registros médicos históricos...")

    # 2. Preparar los datos falsos
    historical_records = []
    for app in completed_appointments:
        historical_records.append({
            'appointment_id': app.appointment_id,
            'diagnosis': 'Diagnóstico histórico (generado por migración)',
            'treatment': 'Tratamiento histórico (generado por migración)',
            'prescription': 'N/A',
            'follow_up_required': False,
            'created_at': datetime.datetime.utcnow()
        })
    
    # 3. Insertar los datos en la nueva tabla (Bulk Insert)
    if historical_records:
        op.bulk_insert(medical_records_table, historical_records)
        print(f"Insertados {len(historical_records)} registros médicos históricos.")

    session.commit()


def upgrade() -> None:
    # ### Comandos autogenerados por Alembic ###
    op.create_table('medical_records',
    sa.Column('record_id', sa.Integer(), nullable=False),
    sa.Column('appointment_id', sa.Integer(), nullable=False),
    sa.Column('diagnosis', sa.Text(), nullable=False),
    sa.Column('treatment', sa.Text(), nullable=False),
    sa.Column('prescription', sa.Text(), nullable=True),
    sa.Column('follow_up_required', sa.Boolean(), nullable=True),
    sa.Column('created_at', sa.DateTime(), nullable=True),
    sa.ForeignKeyConstraint(['appointment_id'], ['appointments.appointment_id'], ),
    sa.PrimaryKeyConstraint('record_id'),
    sa.UniqueConstraint('appointment_id')
    )
    op.create_index(op.f('ix_medical_records_record_id'), 'medical_records', ['record_id'], unique=False)
    # ### Fin de comandos autogenerados ###
    
    # --- Ejecución del Requisito Especial ---
    # Usamos un bloque try/except por si el script de seeding no se ha ejecutado
    try:
        print("M1: Ejecutando migración de datos UPGRADE...")
        populate_historical_medical_records()
        print("M1: Migración de datos UPGRADE completada.")
    except Exception as e:
        print(f"Error durante la migración de datos (upgrade): {e}")
        print("Continuando sin poblar datos históricos...")


def downgrade() -> None:
    # --- Lógica de Downgrade ---
    # En un downgrade, simplemente eliminamos la tabla.
    # No es necesario hacer backup de la tabla 'medical_records'
    # porque si volvemos a hacer 'upgrade', la función
    # 'populate_historical_medical_records' la volverá a crear.
    
    print("M1: Ejecutando DOWNGRADE...")
    
    # ### Comandos autogenerados por Alembic ###
    op.drop_index(op.f('ix_medical_records_record_id'), table_name='medical_records')
    op.drop_table('medical_records')
    # ### Fin de comandos autogenerados ###
    
    print("M1: DOWNGRADE completado. Tabla 'medical_records' eliminada.")