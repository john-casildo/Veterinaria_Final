"""Migracion 3: Mejoras en pets y owners

Revision ID: 886f1b43163c
Revises: efdd95cd8547
Create Date: ...

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '886f1b43163c'
down_revision: Union[str, None] = 'efdd95cd8547' # ID de la Migración 2
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# Definición del Enum para 'preferred_payment_method'
# Lo definimos aquí para que la migración sea autocontenida
payment_method_enum = sa.Enum('cash', 'credit', 'debit', 'insurance', name='payment_method_enum')

# --- REQUISITO ESPECIAL: BACKUP ---
# Definimos los nombres de nuestras tablas de backup
_backup_pets_m3_table = '_backup_pets_m3'
_backup_owners_m3_table = '_backup_owners_m3'


def upgrade() -> None:
    print("M3: Ejecutando UPGRADE...")
    
    payment_method_enum.create(op.get_bind())
    
    # 1. Crear las nuevas columnas (Alembic las detectó como 'nullable=True')
    op.add_column('owners', sa.Column('emergency_contact', sa.String(length=20), nullable=True))
    op.add_column('owners', sa.Column('preferred_payment_method', payment_method_enum, nullable=True))
    
    op.add_column('pets', sa.Column('microchip_number', sa.String(length=50), nullable=True))
    op.add_column('pets', sa.Column('is_neutered', sa.Boolean(), nullable=True)) # Se crea como nullable
    op.add_column('pets', sa.Column('blood_type', sa.String(length=10), nullable=True))
    
    op.create_index(op.f('ix_pets_microchip_number'), 'pets', ['microchip_number'], unique=True)
    
    # 2. Requisito: 'is_neutered' debe tener default=False
    # Es más seguro hacerlo en dos pasos:
    # Primero, actualizamos las filas existentes que sean NULL a 'False'
    print("M3: Actualizando 'is_neutered' a 'False' para filas existentes...")
    op.execute('UPDATE pets SET is_neutered = FALSE WHERE is_neutered IS NULL')
    
    # Segundo, alteramos la columna para que no sea nullable y tenga un server_default
    op.alter_column('pets', 'is_neutered', nullable=False, server_default=sa.false())
    
    print("M3: Columnas nuevas añadidas a 'owners' y 'pets'.")

    # 3. Limpiar tablas de backup (si existieran de un downgrade fallido)
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if _backup_pets_m3_table in inspector.get_table_names():
        print(f"Limpiando tabla de backup: {_backup_pets_m3_table}")
        op.drop_table(_backup_pets_m3_table)
        
    if _backup_owners_m3_table in inspector.get_table_names():
        print(f"Limpiando tabla de backup: {_backup_owners_m3_table}")
        op.drop_table(_backup_owners_m3_table)
        
    print("M3: UPGRADE completado.")


def downgrade() -> None:
    print("M3: Ejecutando DOWNGRADE...")
    
    # --- REQUISITO ESPECIAL: Implementar backup de datos ---
    
    # 1. Crear tablas de backup temporales
    print("Creando tablas de backup...")
    op.create_table(_backup_pets_m3_table,
        sa.Column('pet_id', sa.Integer, primary_key=True),
        sa.Column('microchip_number', sa.String(50), nullable=True),
        sa.Column('is_neutered', sa.Boolean, nullable=True),
        sa.Column('blood_type', sa.String(10), nullable=True)
    )
    op.create_table(_backup_owners_m3_table,
        sa.Column('owner_id', sa.Integer, primary_key=True),
        sa.Column('emergency_contact', sa.String(20), nullable=True),
        sa.Column('preferred_payment_method', sa.String(50), nullable=True) # Guardamos como String
    )
    
    # 2. Copiar los datos que se perderán a las tablas de backup
    print("Copiando datos a tablas de backup...")
    
    # Usamos 'pet_id' y 'owner_id' para la copia
    op.execute(f"""
        INSERT INTO {_backup_pets_m3_table} (pet_id, microchip_number, is_neutered, blood_type)
        SELECT pet_id, microchip_number, is_neutered, blood_type
        FROM pets
        WHERE microchip_number IS NOT NULL OR is_neutered IS NOT FALSE OR blood_type IS NOT NULL
    """)
    op.execute(f"""
        INSERT INTO {_backup_owners_m3_table} (owner_id, emergency_contact, preferred_payment_method)
        SELECT owner_id, emergency_contact, CAST(preferred_payment_method AS VARCHAR)
        FROM owners
        WHERE emergency_contact IS NOT NULL OR preferred_payment_method IS NOT NULL
    """)
    
    # 3. Eliminar las columnas (Comandos autogenerados por Alembic)
    print("Eliminando columnas de 'owners' y 'pets'...")
    op.drop_index(op.f('ix_pets_microchip_number'), table_name='pets')
    op.drop_column('pets', 'blood_type')
    op.drop_column('pets', 'is_neutered')
    op.drop_column('pets', 'microchip_number')
    
    op.drop_column('owners', 'preferred_payment_method')
    op.drop_column('owners', 'emergency_contact')
    
    # 4. Eliminar el tipo Enum de la base de datos
    payment_method_enum.drop(op.get_bind())
    
    print(f"M3: DOWNGRADE completado. Datos respaldados en {_backup_pets_m3_table} y {_backup_owners_m3_table}.")