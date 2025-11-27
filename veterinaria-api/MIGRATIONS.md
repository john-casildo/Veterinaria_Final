
# 🧩 Guía de Migraciones y Estructura del Proyecto — Veterinaria API

---

## 🐾 Manejo de Migraciones (Alembic)

Todas las migraciones se deben ejecutar **dentro del contenedor de la API**.

### 📦 Aplicar todas las migraciones (Recomendado)

docker-compose exec api alembic upgrade head

### 🧱 Crear una nueva migración (si cambias `app/models/`)

docker-compose exec api alembic revision --autogenerate -m "mi_nueva_migracion"

### ⏪ Revertir la última migración

docker-compose exec api alembic downgrade -1

### 🧨 Revertir todas las migraciones (volver a BD vacía)

docker-compose exec api alembic downgrade base

---

## 📁 Estructura del Proyecto

veterinaria-api/
├── alembic/                    # Archivos de migración de Alembic
│   └── versions/               # Scripts de migración (M1, M2, M3, M4, M5)
├── app/                        # Código fuente de la API
│   ├── models/                 # Modelos de SQLAlchemy (Tablas)
│   ├── routers/                # Endpoints (Controladores)
│   ├── schemas/                # Esquemas de Pydantic (Validación)
│   ├── database.py             # Configuración de la BD y sesión
│   └── main.py                 # Archivo principal de FastAPI
├── scripts/                    # Scripts de utilidad
│   ├── seed_initial.py         # Seeding de datos base (v1.0)
│   └── seed_after_migration.py # Seeding de datos post-migración (vacunas)
├── alembic.ini                 # Configuración de Alembic
├── docker-compose.yml          # Orquestación de Docker
├── Dockerfile                  # Definición del contenedor de la API
└── requirements.txt            # Dependencias de Python

---

# 🧠 Guía de Migraciones de la Base de Datos (Alembic)

Este documento detalla el propósito, orden y consideraciones de cada migración de **Alembic** en el proyecto `veterinaria-api`.

---

## 📜 Filosofía de Migraciones

Las migraciones gestionan la evolución del esquema de la base de datos a medida que la aplicación crece.
Cada archivo de migración es un *paso* en la historia de la base de datos, identificado por un `Revision ID` y vinculado al anterior mediante el campo `Revises`.

---

## ⚙️ Comandos Esenciales (Docker)

Todos los comandos de Alembic deben ejecutarse *dentro del contenedor de la API*.

### ✅ Aplicar todas las migraciones (actualizar a la última versión)

docker-compose exec api alembic upgrade head

### ⏪ Revertir la última migración

docker-compose exec api alembic downgrade -1

### 💣 Revertir todas las migraciones (volver al estado base)

docker-compose exec api alembic downgrade base

### 🧱 Crear una nueva migración (autogenerada)

Haz esto cuando modifiques modelos dentro de `app/models/`:

docker-compose exec api alembic revision --autogenerate -m "mi_mensaje_descriptivo"

---

## 📚 Historial y Orden de Migraciones

Las migraciones se aplican en el siguiente orden.
`upgrade head` se encarga automáticamente de ejecutarlas en secuencia.

---

### 🧩 Migración Base — `c6c8fc0df887_creacion_tablas_v1_0.py`

* **ID (Revisión):** `c6c8fc0df887`
* **Depende de (Revises):** None
* **Propósito:** Establece el esquema fundamental (v1.0) de la clínica.

**Tablas creadas:**

* `owners`
* `veterinarians`
* `pets`
* `appointments`

**Consideraciones:**

* Solo crea la estructura base.
* Si se revierte, eliminará estas cuatro tablas y todos sus datos.

---

### 🧬 Migración 1 — `3210582f302c_migracion_1_tabla_medical_records.py`

* **Depende de:** `c6c8fc0df887`
* **Propósito:** Añade el historial médico (`medical_records`), uno a uno con `appointments`.

**Tablas creadas:**

* `medical_records`

**Relaciones clave:**

* 1:1 entre `appointments` y `medical_records`.

**Migración de datos (upgrade):**

* Genera historiales médicos para citas completadas automáticamente.

**Downgrade:**

* Elimina `medical_records`.

---

### 💉 Migración 2 — `efdd95cd8547_migracion_2_sistema_de_vacunacion.py`

* **Depende de:** `3210582f302c`
* **Propósito:** Añade el sistema de registro de vacunación.

**Tablas creadas:**

* `vaccines`
* `vaccination_records`

**Relaciones clave:**

* `vaccination_records` → (N:1) `pets`, (N:1) `vaccines`, (N:1) `veterinarians`

**Datos:**

* Estructural.
* Se puede poblar con `scripts/seed_after_migration.py`.

---

### 🧾 Migración 3 — `886f1b43163c_migracion_3_mejoras_en_pets_y_owners.py`

* **Depende de:** `efdd95cd8547`
* **Propósito:** Añade campos a `pets` y `owners`.

**Cambios en tablas:**

* `owners`: `emergency_contact`, `preferred_payment_method`
* `pets`: `microchip_number`, `is_neutered`, `blood_type`

**Migración de datos:**

* Establece `is_neutered=False` por defecto.
* Crea backups antes del downgrade.

---

### 💰 Migración 4 — `2091e3fe9524_migracion_4_sistema_de_facturacion.py`

* **Depende de:** `886f1b43163c`
* **Propósito:** Implementa facturación (`invoices`), 1:1 con `appointments`.

**Tablas creadas:**

* `invoices`

**Migración de datos (upgrade):**

* Genera facturas históricas para citas completadas.

**Downgrade:**

* Elimina `invoices` y `payment_status_enum`.

---

### 📊 Migración 5 — `5bb4a87f4276_migracion_5_optimizacion_y_metricas.py`

* **Depende de:** `2091e3fe9524`
* **Propósito:** Añade campos de métricas y optimización.

**Cambios en tablas:**

* `pets`: `last_visit_date`, `visit_count`
* `veterinarians`: `consultation_fee`, `rating`, `total_appointments`

**Migración de datos:**

* Calcula métricas iniciales con CTEs.

**Downgrade:**

* Elimina las columnas añadidas.


# 🧭 Diagrama de Entidad–Relación (Evolución)

*(Relaciones expresadas como `(1:N)` o `(1:1)` para mayor claridad.)*

---

### 🩺 Estado 0 — Tras Migración Base (`c6c8fc0df887_v1_0`)

OWNERS (1:N)→ PETS (1:N)→ APPOINTMENTS ←(1:N) VETERINARIANS

Tablas iniciales del sistema: dueños, mascotas, veterinarios y citas.

---

### 🧫 Estado 1 — Tras Migración 1 (`3210582f302c_medical_records`)

APPOINTMENTS (1:1)→ MEDICAL_RECORDS

Se añade historial médico vinculado a cada cita completada.

---

### 💉 Estado 2 — Tras Migración 2 (`efdd95cd8547_vacunacion`)

VETERINARIANS (1:N)→ VACCINATION_RECORDS ←(1:N) PETS
                                   ↓
                                (N:1)
                                VACCINES


Nuevo sistema de vacunación y catálogo de vacunas.

---

### 🧬 Estado 3 — Tras Migración 3 (`886f1b43163c_mejoras`)

Sin nuevos vínculos; solo campos adicionales en `owners` y `pets`.

---

### 💰 Estado 4 — Tras Migración 4 (`2091e3fe9524_facturacion`)


APPOINTMENTS (1:1)→ INVOICES


Sistema de facturación vinculado a cada cita.

---

### 📈 Estado 5 — Tras Migración 5 (`5bb4a87f4276_metricas`)

Último estado del esquema: se añaden campos de métricas a `pets` y `veterinarians`.

---

✅ **Estado final:**
Estructura optimizada, con historiales médicos, registros de vacunación, facturación y métricas calculadas automáticamente.

---

# 💡 Consejos para Crear Migraciones Seguras

1. **Valida los modelos antes de migrar:**
   Ejecuta el proyecto localmente con `uvicorn app.main:app` antes de generar migraciones para detectar errores de importación o conflictos de modelos.

2. **Usa nombres descriptivos en los mensajes:**
   Ejemplo:

   alembic revision --autogenerate -m "add_invoice_table_with_foreign_key"

3. **No modifiques manualmente migraciones ya aplicadas en producción:**
   Si hay errores, crea una nueva migración correctiva en lugar de editar las anteriores.

4. **Haz respaldo de la base de datos antes de un downgrade:**
   Utiliza pg_dump o una copia temporal antes de revertir migraciones en entornos productivos.

5. **Verifica los cambios generados automáticamente:**
   Alembic puede omitir relaciones o constraints si no están bien definidas.
   Abre los archivos en `alembic/versions` y revisa el código SQL generado.

6. **Prueba siempre en un entorno de staging o Docker aislado:**
   Nunca ejecutes una migración nueva directamente sobre producción sin probarla primero.

7. **Incluye migraciones de datos cuidadosamente:**
   Si una migración realiza operaciones sobre registros (p. ej. popular historiales), encapsula esas acciones dentro de funciones `upgrade()` controladas.

---

🧾 **Conclusión:**
El sistema de migraciones de Alembic permite mantener sincronizada la base de datos con los modelos de la aplicación.
Siguiendo estas buenas prácticas, podrás evolucionar el esquema de forma segura, reproducible y sin pérdida de datos.


