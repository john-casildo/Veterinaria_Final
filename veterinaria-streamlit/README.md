Panel de Control de Clínica Veterinaria 🐾 (Frontend)

Este proyecto es un dashboard interactivo construido con **Streamlit** que sirve como interfaz gráfica (frontend) para la [API de la Clínica Veterinaria](http://localhost:8000/docs).

Permite a los usuarios realizar operaciones **CRUD** (Crear, Leer, Modificar y Eliminar) completas sobre los recursos de la API, así como visualizar reportes generados dinámicamente.

**Nota Importante:** Este proyecto es **completamente independiente** de la API. No contiene lógica de negocio ni acceso directo a la base de datos; solo consume los *endpoints* que la API expone.

## 🚀 Tecnologías Utilizadas

* **Framework Web:** Streamlit
* **Comunicaciones HTTP:** Requests
* **Manipulación de Datos:** Pandas

## ✨ Características Principales

* **Dashboard Multi-página:** Navegación lateral organizada por recursos (Veterinarios, Mascotas, Citas, Reportes).
* **Gestión CRUD Completa:** Formularios interactivos para **Crear**, **Modificar** y **Eliminar** todos los recursos principales.
* **Lógica de Negocio Integrada:**
    * **Creación Dueño+Mascota:** El formulario de "Registrar Dueño" crea al dueño y su primera mascota en una sola transacción, cumpliendo con los requisitos de negocio.
    * **Flujo de Citas a Pagos:** Permite marcar citas como "Completadas", lo que automáticamente genera una factura pendiente, la cual se puede pagar en la pestaña "Pagar Facturas".
* **Visualización de Reportes:** Consume y muestra los reportes de la API (`/reports`), incluyendo Ingresos por rango de fecha (con bloqueo de fechas futuras), Veterinarios Populares y Alertas de Vacunación.
* **Manejo de Errores Robusto:**
    * Utiliza un `helpers.py` centralizado que intercepta los errores de la API (ej. 409, 400, 500).
    * Muestra al usuario mensajes de error claros (ej. "No se puede eliminar: la mascota tiene citas asociadas") en lugar de crashear (ej. `Json Parse Error`).
* **Refresco de Datos:**
    * **Automático:** Después de cualquier operación (Crear, Modificar, Eliminar), el caché de datos de Streamlit se limpia (`st.cache_data.clear()`), forzando a la UI a recargar los datos frescos.
    * **Manual:** Se incluyen botones "Refrescar 🔄" en las vistas de tablas para que el usuario pueda recargar los datos cuando lo desee.
* **Herramienta de Prueba de API:** La página `5_Prueba_de_Endpoints.py` carga la colección `Veterinaria-Collection.json` y permite probar interactivamente cada endpoint (GET, POST, PUT, DELETE) directamente desde la interfaz.

---

## ⚙️ Cómo Empezar

Sigue estos pasos para ejecutar el dashboard en tu máquina local.

### 1. Prerrequisito: Ejecutar la API

Este dashboard no funcionará si la **API de Veterinaria** no se está ejecutando, ya que necesita consumir los datos desde `http://localhost:8000`.

1.  Abre una terminal en la carpeta `veterinaria-api`.
2.  Levanta los contenedores: `docker-compose up -d --build`
3.  Aplica las migraciones: `docker-compose exec api alembic upgrade head`
4.  (Opcional) Puebla la base de datos: `docker-compose exec api python scripts/seed_initial.py`

### 2. Configurar el Dashboard (Este proyecto)

1.  Abre una **segunda terminal** y navega a esta carpeta (`veterinaria-streamlit`).
2.  Crea un entorno virtual:
    python -m venv venv
3.  Activa el entorno virtual:
    * **En Windows:**
        source venv/Scripts/activate
    * **En macOS/Linux:**
        source venv/bin/activate
4.  Instala las dependencias necesarias:
    pip install -r requirements.txt

### 3. ¡Ejecutar Streamlit!

1.  Una vez que la API esté corriendo y tengas las dependencias instaladas, ejecuta:
    streamlit run app.py
2.  Streamlit abrirá automáticamente una pestaña en tu navegador web. ¡Listo para usar!

## 📂 Estructura de las Páginas

* `app.py`: Página principal de bienvenida.
* `helpers.py`: Funciones críticas para la comunicación con la API (GET, POST, PUT, DELETE), manejo de caché (`st.cache_data`) y la lógica centralizada de manejo de errores (`_handle_api_error`).
* `pages/1_Veterinarios.py`: Muestra la lista de veterinarios y permite el CRUD (Crear, Modificar, Desactivar).
* `pages/2_Mascotas_y_Dueños.py`: Muestra listas de dueños y mascotas, permite el CRUD de mascotas, y el formulario transaccional de Dueño+Mascota. También incluye el visor de Historial Médico y Vacunas.
* `pages/3_Citas.py`: Muestra citas pendientes y permite agendar nuevas. Es el centro del flujo de trabajo, permitiendo "Completar" o "Cancelar" citas.
* `pages/4_Reportes.py`: Consume y visualiza los 3 endpoints de reportes de la API.
* `pages/5_Prueba_de_Endpoints.py`: Herramienta avanzada para depurar la API cargando la colección de Postman.

## Historial de Cambios y Mejoras (Post-Entrega)

Esta aplicación de Streamlit ha sido depurada extensivamente para manejar correctamente la lógica de la API y proporcionar una experiencia de usuario fluida.

* **Manejo de Errores (`JsonParseError`):** Se corrigió el bug más crítico. Se refactorizó `helpers.py` con una función central `_handle_api_error` que ahora intercepta correctamente las respuestas de error de la API (4xx, 5xx). La app ya no crashea y, en su lugar, muestra mensajes claros al usuario (ej. "Detalle de la API: No se puede eliminar la mascota...").
* **Refresco de Datos (Caché):** Se solucionó el problema de refresco de datos.
    1.  **Automático:** `helpers.py` ahora llama a `st.cache_data.clear()` después de cualquier operación `POST`, `PUT` o `DELETE`, forzando a la UI a recargar los datos actualizados.
    2.  **Manual:** Se añadieron botones "Refrescar 🔄" a las vistas de tablas (`Veterinarios`, `Mascotas`, `Citas`).
* **Formularios Actualizados:**
    * **Crear Dueño:** El formulario en `2_Mascotas_y_Dueños.py` se actualizó para coincidir con la nueva API transaccional, pidiendo los datos del dueño y de su primera mascota.
    * **Modificar Veterinario:** El formulario en `1_Veterinarios.py` se actualizó para incluir los campos `rating` y `consultation_fee`.
* **Traducción y UI/UX:**
    * **Traducción:** Se tradujeron todas las cabeceras de columnas que se mostraban en inglés (ej. `appointment_id` ahora es "ID Cita") usando `pandas.rename()`.
    * **Reportes:** Se corrigió el `st.date_input` en la página de reportes para incluir `max_value=date.today()`, evitando que se consulten ingresos de fechas futuras.
    * **Warnings:** Se eliminaron todos los warnings de consola de Streamlit reemplazando `use_container_width=True` por el nuevo estándar `width='stretch'`.
* **Corrección de Endpoints (`307 Redirect`):** Se añadieron barras (`/`) al final de todas las llamadas a la API (ej. `fetch_data("pets/")`) para eliminar las redirecciones HTTP 307.


**Seguridad y Autenticación (Ejercicio 10)**
Esta aplicación ahora es 100% privada y requiere autenticación para acceder a cualquier módulo de gestión.

Portal de Login: La página principal (app.py) ahora funciona como el portal de inicio de sesión.

Rutas Protegidas: Todas las páginas de datos (Veterinarios, Mascotas, Citas, Reportes, etc.) son privadas. Si un usuario no autenticado intenta acceder, es redirigido automáticamente a la página de Login.

Gestión de Sesión: La sesión se maneja mediante un token JWT guardado en st.session_state. Un botón de Cerrar Sesión está siempre disponible en la barra lateral de las páginas privadas.

Gestión de Cuentas:

Recuperar Contraseña: Una página pública (0_Recuperar_Contraseña.py) permite a los usuarios solicitar un reseteo (la nueva contraseña aparece en la consola del servidor de la API).

Crear Usuarios: Una página privada (6_Administrar_Usuarios.py) permite a los usuarios autenticados crear nuevas cuentas para el personal.