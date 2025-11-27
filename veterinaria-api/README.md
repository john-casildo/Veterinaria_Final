# Sistema de Gestión de Clínica Veterinaria 🐾 (API Backend)

Este proyecto es una API RESTful completa para la gestión de una clínica veterinaria, construida con **FastAPI**. Está diseñada para ser ejecutada íntegramente con **Docker** y utiliza **PostgreSQL** como base de datos.

El sistema gestiona veterinarios, dueños, mascotas, citas, historiales médicos, vacunas y facturación, con un sistema de evolución de base de datos controlado por **Alembic**.

## 🚀 Tecnologías Utilizadas

* **Backend:** FastAPI
* **Base de Datos:** PostgreSQL 14
* **Contenerización:** Docker & Docker Compose
* **ORM:** SQLAlchemy
* **Migraciones:** Alembic
* **Validación de Datos:** Pydantic
* **Servidor:** Uvicorn

## ✨ Características Principales

* **Endpoints CRUD completos** para todos los recursos principales (Veterinarios, Mascotas, Dueños, Citas, etc.).
* **Sistema de Migraciones Progresivo** que evoluciona el esquema de la base de datos en 6 etapas controladas (incluyendo la preparación para citas de emergencia).
* **Lógica de Negocio Automatizada:**
    * **Citas → Facturas/Historial:** Al marcar una cita como "Completada" (vía `PUT /appointments/{id}` o `PUT /appointments/{id}/complete`), la API genera automáticamente una **Factura** (`Invoice`) con estado `pending` y un **Historial Médico** (`MedicalRecord`) de marcador de posición.
    * **Protección de Datos:** Los endpoints `DELETE` para Dueños y Mascotas están protegidos; devolverán un error `409 Conflict` si existen dependencias (mascotas o citas asociadas), previniendo la corrupción de datos.
* **Endpoints de Reportes** para análisis de negocio (Ingresos, Veterinarios Populares, Alertas de Vacunación).
* **Preparada para Autenticación:** La estructura (ej. Citas de Emergencia, Creación de Dueño+Mascota) fue modificada para cumplir con los requisitos del Ejercicio 10.

---

## ⚡ Instalación y Ejecución

### 1. Prerrequisitos

* Tener **Docker** y **Docker Compose** instalados.

### 2. Levantar los Servicios

En la raíz del proyecto (donde está `docker-compose.yml`), ejecuta:

# El --build es importante la primera vez o si cambias requirements.txt
docker-compose up -d --build
Esto creará e iniciará dos contenedores: veterinaria_db (PostgreSQL) y veterinaria_api (FastAPI).

3. Ejecutar las Migraciones (¡Paso Crítico!)
Una vez que los contenedores estén corriendo, debes aplicar todas las migraciones de Alembic para crear la estructura completa de la base de datos.

# "api" es el nombre del servicio en docker-compose.yml
docker-compose exec api alembic upgrade head
Esto ejecutará las 6 migraciones en orden, dejando tu base de datos lista.

4. Poblar la Base de Datos (Seeding)
Para llenar la base de datos con datos de prueba iniciales (en español):

# 1. Ejecuta el seeding de la v1.0 (Veterinarios, Dueños, Mascotas, Citas)
docker-compose exec api python scripts/seed_initial.py

# 2. Ejecuta el seeding post-migración (Catálogo de vacunas, etc.)
docker-compose exec api python scripts/seed_after_migration.py
5. ¡Listo!
La API ya está funcionando y accesible.

📖 Uso de la API
La API expone automáticamente la documentación interactiva:

Swagger UI: http://localhost:8000/docs

ReDoc: http://localhost:8000/redoc

🔗 Endpoints Principales
(Basados en los requisitos de los Ejercicios 8 y 10)

GET, POST /veterinarians

GET, PUT, DELETE /veterinarians/{id}

GET /veterinarians/{id}/appointments

GET /veterinarians/{id}/schedule?date={date}

GET, POST /owners

Nota: POST /owners ahora requiere un objeto OwnerWithPetCreate (dueño + mascota) como preparación para el Ejercicio 10.

GET, PUT, DELETE /owners/{id}

GET /owners/{id}/pets

GET /owners/{id}/appointments

GET, POST /pets

GET, PUT, DELETE /pets/{id}

GET /pets/{id}/medical-history

GET /pets/{id}/vaccinations

GET /pets/{id}/vaccination-schedule

GET, POST /appointments

Nota: POST /appointments ahora permite pet_id y veterinarian_id nulos para citas de emergencia (Ejercicio 10).

GET, PUT, DELETE /appointments/{id}

PUT /appointments/{id}/complete

PUT /appointments/{id}/cancel

GET /appointments/today

GET /appointments/pending

GET, POST /medical-records

GET, PUT /medical-records/{id}

GET, POST /vaccines

GET, POST /vaccination-records

GET /invoices

GET /invoices/{id}

GET /invoices/pending

POST /invoices/{id}/pay

GET /reports/revenue

GET /reports/popular-veterinarians

GET /reports/vaccination-alerts

🔄 Sistema de Migraciones (Alembic)
Este proyecto se basa en la evolución del esquema de la BD. Para una guía detallada de cada migración, consulta el archivo MIGRATIONS.md.

M1: 3210582f302c - Añade medical_records.

M2: efdd95cd8547 - Añade vaccines y vaccination_records.

M3: 886f1b43163c - Añade campos a pets y owners (con backup en downgrade).

M4: 2091e3fe9524 - Añade invoices y genera facturas históricas.

M5: 5bb4a87f4276 - Añade campos de métricas (rating, visit_count) y los calcula.

M6: (nueva migración) - Modifica appointments para permitir pet_id y veterinarian_id nulos.


Esta API ha sido actualizada significativamente desde su versión inicial para corregir bugs de lógica de negocio y mejorar la integración con el frontend.

* **Lógica de Negocio (Citas):** Se implementó la lógica de negocio central que faltaba. Ahora, al marcar una cita como **"completada"** (ya sea por el endpoint `.../complete` o el `PUT` general), la API **genera automáticamente** la `Invoice` (factura) y el `MedicalRecord` (historial médico) correspondientes.
* **Modificaciones (Ejercicio 10):** Se refactorizó la API para cumplir con requisitos futuros:
    * **Citas:** `pet_id` y `veterinarian_id` en el modelo `Appointment` ahora son **opcionales (`nullable=True`)** para permitir "citas de emergencia". Esto requirió una nueva migración (M6).
    * **Dueños:** El endpoint `POST /owners` ahora es **transaccional** y requiere la creación de la primera mascota del dueño en la misma llamada (`OwnerWithPetCreate`), asegurando que no existan dueños sin mascotas.
* **Corrección de Reportes (Bug):** Se corrigió el endpoint `GET /reports/revenue`. El bug original comparaba un `datetime` (fecha de pago) con un `date` (fecha de fin), causando que los ingresos del día final siempre dieran $0.0. La consulta ahora usa `time.max` para incluir el día completo.
* **Corrección de Errores HTTP:** Se mejoró el manejo de errores:
    * Los endpoints `DELETE` (`/pets`, `/owners`) se corrigieron para devolver un `status_code=204` (Sin Contenido) y `None` como cuerpo, siguiendo el estándar HTTP.
    * Los mensajes de error de `detail` para `409 Conflict` (ej. "no se puede eliminar mascota con citas") y `400 Bad Request` (ej. "no se puede cancelar cita completada") se mejoraron y tradujeron a español.
* **Corrección de Schemas:** Se actualizaron los schemas de Pydantic (ej. `Veterinarian`) para incluir campos de métricas (`rating`, `total_appointments`) en las respuestas `GET`, permitiendo que el frontend los muestre.

* **Ejercicio 10: Autenticación y Seguridad**
Se ha implementado una capa de autenticación y seguridad en la API.

1. **Autenticación (Auth)**
Estrategia: Se utiliza JSON Web Tokens (JWT). Las rutas de autenticación (/auth/...) son públicas (con rate limiting), mientras que todas las demás rutas de la API (/veterinarians, /pets, etc.) ahora requieren un token Bearer válido en la cabecera Authorization.

Rutas Habilitadas:

POST /auth/sign-up: Pública. Permite registrar un nuevo usuario (email y contraseña).

POST /auth/login: Pública. Acepta un formulario (username (email) y password) y retorna un JWT.

POST /auth/logout: Pública. Endpoint simbólico; el logout de JWT es stateless y debe ser manejado por el cliente (borrando el token).

POST /auth/recover-password: Pública. Recibe un email, genera una nueva contraseña aleatoria, actualiza el hash en la BD y la imprime en la consola del servidor de la API.

Middleware (Dependencia):

Se utiliza una dependencia get_current_active_user basada en OAuth2PasswordBearer(tokenUrl="/auth/login").

Esta dependencia se inyecta en todos los APIRouter en main.py, protegiendo así todos los endpoints de datos.

Valida que el token JWT sea válido, no haya expirado, y que el usuario (sub del token) exista y esté activo en la tabla users.

Si el token falta o no es válido, la API retorna un error 401 UNAUTHORIZED.

2. **Rate Limiting**
Cómo: Se utiliza la librería fastapi-limiter en conjunto con un servicio Redis (definido en docker-compose.yml).

Por qué: Se aplica un rate limit estricto (10 peticiones por minuto) específicamente al router de /auth. Esto previene ataques de fuerza bruta en /auth/login y /auth/recover-password, y evita el abuso de creación de cuentas en /auth/sign-up, protegiendo la API de ataques DDoS o de sobrecarga. Las rutas de datos (protegidas por JWT) no tienen rate limiting general, asumiendo que el JWT es suficiente control de acceso.

3. **Migraciones**
Se creó una nueva migración (ej: ..._add_users_table_for_auth.py) que añade la tabla users (user_id, email, hashed_password, is_active) para gestionar las credenciales de acceso.