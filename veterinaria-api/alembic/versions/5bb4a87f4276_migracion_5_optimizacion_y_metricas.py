"""Migracion 5: Optimizacion y Metricas

Revision ID: 5bb4a87f4276 
Revises: 2091e3fe9524
Create Date: ...

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import table, column, text

# revision identifiers, used by Alembic.
revision: str = '5bb4a87f4276'
down_revision: Union[str, None] = '2091e3fe9524'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def populate_historical_metrics():
    """
    Calcula y actualiza las métricas históricas para pets y veterinarians
    basado en las citas 'completed'.
    """
    bind = op.get_bind()
    
    print("M5: Calculando métricas históricas (esto puede tardar)...")
    
    # 1. Actualizar Pets (visit_count y last_visit_date)
    # Usamos SQL directo para eficiencia
    
    # CTE (Common Table Expression) para calcular métricas por mascota
    pet_metrics_sql = """
    WITH PetMetrics AS (
        SELECT 
            pet_id,
            COUNT(appointment_id) AS visit_count,
            MAX(appointment_date) AS last_visit
        FROM appointments
        WHERE status = 'completed'
        GROUP BY pet_id
    )
    UPDATE pets
    SET 
        visit_count = COALESCE(pm.visit_count, 0),
        last_visit_date = pm.last_visit::date
    FROM PetMetrics pm
    WHERE pets.pet_id = pm.pet_id;
    """
    
    # 2. Actualizar Veterinarians (total_appointments)
    vet_metrics_sql = """
    WITH VetMetrics AS (
        SELECT
            veterinarian_id,
            COUNT(appointment_id) AS total_appts
        FROM appointments
        GROUP BY veterinarian_id
    )
    UPDATE veterinarians
    SET
        total_appointments = COALESCE(vm.total_appts, 0)
    FROM VetMetrics vm
    WHERE veterinarians.veterinarian_id = vm.veterinarian_id;
    """
    
    try:
        bind.execute(text(pet_metrics_sql))
        print("M5: Métricas de 'pets' (visit_count, last_visit_date) actualizadas.")
        
        bind.execute(text(vet_metrics_sql))
        print("M5: Métricas de 'veterinarians' (total_appointments) actualizadas.")
        
    except Exception as e:
        print(f"Error al popular métricas históricas: {e}")
        print("Continuando... Es posible que deba ejecutar los cálculos manualmente.")


def upgrade() -> None:
    print("M5: Ejecutando UPGRADE...")
    
    # --- 1. Añadir columnas a 'pets' ---
    op.add_column('pets', sa.Column('last_visit_date', sa.Date(), nullable=True))
    op.add_column('pets', sa.Column('visit_count', sa.Integer(), nullable=True))
    
    # Actualizar NULLs a 0 antes de poner NOT NULL
    op.execute('UPDATE pets SET visit_count = 0 WHERE visit_count IS NULL')
    op.alter_column('pets', 'visit_count', nullable=False, server_default=sa.text('0'))

    
    # --- 2. Añadir columnas a 'veterinarians' ---
    op.add_column('veterinarians', sa.Column('consultation_fee', sa.Numeric(precision=8, scale=2), nullable=True))
    op.add_column('veterinarians', sa.Column('rating', sa.Numeric(precision=3, scale=2), nullable=True))
    op.add_column('veterinarians', sa.Column('total_appointments', sa.Integer(), nullable=True))

    # Actualizar NULLs a 0 antes de poner NOT NULL
    op.execute('UPDATE veterinarians SET total_appointments = 0 WHERE total_appointments IS NULL')
    op.alter_column('veterinarians', 'total_appointments', nullable=False, server_default=sa.text('0'))

    print("M5: Columnas estructurales añadidas.")

    # --- 3. Ejecutar migración de datos (Requisito Especial) ---
    try:
        populate_historical_metrics()
        print("M5: Migración de datos (métricas) completada.")
    except Exception as e:
        print(f"Error durante la migración de datos (upgrade M5): {e}")
        print("Continuando sin poblar métricas...")

    print("M5: UPGRADE completado.")


def downgrade() -> None:
    # En un downgrade, simplemente eliminamos las columnas.
    # El requisito de backup no se especificó para esta migración (a dif de la M3).
    
    print("M5: Ejecutando DOWNGRADE...")
    
    # --- 1. Revertir 'veterinarians' ---
    op.drop_column('veterinarians', 'total_appointments')
    op.drop_column('veterinarians', 'rating')
    op.drop_column('veterinarians', 'consultation_fee')
    
    # --- 2. Revertir 'pets' ---
    op.drop_column('pets', 'visit_count')
    op.drop_column('pets', 'last_visit_date')
    
    print("M5: DOWNGRADE completado. Columnas de métricas eliminadas.")