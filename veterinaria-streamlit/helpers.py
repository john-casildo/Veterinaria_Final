import streamlit as st
import requests
import json
from typing import Optional, List, Dict, Any

# --- Constantes ---
API_URL = "http://localhost:8000"

# --- NUEVO: Helper para obtener cabeceras de Auth (Ejercicio 10) ---
def _get_auth_headers() -> Dict[str, str]:
    """Obtiene las cabeceras de autorización desde el session_state."""
    headers = {"Content-Type": "application/json"}
    if st.session_state.get('authenticated') and st.session_state.get('token'):
        headers["Authorization"] = f"Bearer {st.session_state['token']}"
    return headers

# --- FUNCIÓN HELPER DE ERROR ---
def _handle_api_error(e: requests.exceptions.RequestException):
    """Función interna para manejar y mostrar errores de API en Streamlit."""
    if e.response is not None:
        # --- NUEVO: Manejo de 401 Unauthorized (Ejercicio 10) ---
        if e.response.status_code == 401:
            st.error("Error de autenticación (401). Su sesión puede haber expirado.")
            st.info("Por favor, cierre sesión y vuelva a iniciarla.")
            st.session_state['authenticated'] = False # Forzar logout
            st.session_state['token'] = ""
            st.stop()
            
        try:
            error_json = e.response.json()
            st.error(f"Detalle de la API: {error_json.get('detail', e.response.text)}")
        except requests.exceptions.JSONDecodeError:
            st.error(f"Respuesta de la API (no-JSON): {e.response.text}")
    else:
        st.error(f"Error de conexión: {e}")

# --- Funciones Helper de API (CRUD) ---
# Todas las funciones ahora usan _get_auth_headers()

@st.cache_data(ttl=30) 
def fetch_data(endpoint: str) -> Optional[List[Dict[str, Any]]]:
    """(GET) Obtiene datos de un endpoint y usa el cache de Streamlit."""
    try:
        headers = _get_auth_headers() # Añadido
        response = requests.get(f"{API_URL}/{endpoint}", headers=headers) # Modificado
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        if e.response is not None and e.response.status_code == 404:
            st.warning(f"No se encontró el recurso en: {endpoint}")
        else:
            # st.error(f"Error al conectar (GET) con la API ({endpoint}): {e}")
            _handle_api_error(e) # Modificado para usar el helper de error
        return None 

def fetch_one_data(endpoint: str) -> Optional[Dict[str, Any]]:
    """(GET) Obtiene un solo registro, sin caché."""
    try:
        headers = _get_auth_headers() # Añadido
        response = requests.get(f"{API_URL}/{endpoint}", headers=headers) # Modificado
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None 

def post_data(endpoint: str, data: dict, cache_key_to_clear: str = "") -> bool:
    """(POST) Envía datos y limpia TODO el caché."""
    try:
        headers = _get_auth_headers() # Añadido
        response = requests.post(f"{API_URL}/{endpoint}", json=data, headers=headers) # Modificado
        response.raise_for_status()
        st.cache_data.clear()
        st.success("¡Registro creado exitosamente!")
        return True
    except requests.exceptions.RequestException as e:
        st.error(f"Error al crear (POST) en {endpoint}:")
        _handle_api_error(e) # Modificado
        return False

def put_data(endpoint: str, data: dict, cache_key_to_clear: str = "") -> bool:
    """(PUT) Envía actualizaciones y limpia TODO el caché."""
    try:
        headers = _get_auth_headers() # Añadido
        response = requests.put(f"{API_URL}/{endpoint}", json=data, headers=headers) # Modificado
        response.raise_for_status()
        st.cache_data.clear()
        st.success("¡Registro actualizado exitosamente!")
        return True
    except requests.exceptions.RequestException as e:
        st.error(f"Error al actualizar (PUT) en {endpoint}:")
        _handle_api_error(e) # Modificado
        return False

def put_action(endpoint: str, cache_key_to_clear: str = "") -> bool:
    """(PUT) Ejecuta una acción y limpia TODO el caché."""
    try:
        headers = _get_auth_headers() # Añadido
        response = requests.put(f"{API_URL}/{endpoint}", headers=headers) # Modificado
        response.raise_for_status() 
        
        st.cache_data.clear()
        st.success(f"Acción en {endpoint} completada exitosamente!")
        
        return True
        
    except requests.exceptions.RequestException as e:
        st.error(f"Error en la acción (PUT) en {endpoint}:")
        _handle_api_error(e)
        return False

def post_action(endpoint: str, cache_key_to_clear: str = "") -> bool:
    """(POST) Ejecuta una acción (como 'pay') y limpia TODO el caché."""
    try:
        headers = _get_auth_headers() # Añadido
        response = requests.post(f"{API_URL}/{endpoint}", headers=headers) # Modificado
        response.raise_for_status()
        
        st.cache_data.clear()
        st.success(f"Acción en {endpoint} completada exitosamente!")
        return True
    except requests.exceptions.RequestException as e:
        st.error(f"Error en la acción (POST) en {endpoint}:")
        _handle_api_error(e) # Modificado
        return False

def delete_data(endpoint: str, cache_key_to_clear: str = "") -> bool:
    """(DELETE) Elimina un recurso y limpia TODO el caché."""
    try:
        headers = _get_auth_headers() # Añadido
        response = requests.delete(f"{API_URL}/{endpoint}", headers=headers) # Modificado
        response.raise_for_status()
        
        st.cache_data.clear() 
        st.success(f"Recurso en {endpoint} eliminado exitosamente!")
        return True
        
    except requests.exceptions.RequestException as e:
        st.error(f"Error al eliminar (DELETE) en {endpoint}:")
        _handle_api_error(e) # Modificado
        return False

def inject_custom_css():
    """Inyecta CSS personalizado para los botones."""
    st.markdown("""
    <style>
        /* Green Buttons (Save/Register/Create/Schedule/Pay) */
        button:has(p:contains("Guardar")),
        button:has(p:contains("Registrar")),
        button:has(p:contains("Crear")),
        button:has(p:contains("Agendar")),
        button:has(p:contains("Confirmar Pago")) {
            background-color: #28a745 !important;
            color: white !important;
            border-color: #28a745 !important;
        }
        button:has(p:contains("Guardar")):hover,
        button:has(p:contains("Registrar")):hover,
        button:has(p:contains("Crear")):hover,
        button:has(p:contains("Agendar")):hover,
        button:has(p:contains("Confirmar Pago")):hover {
            background-color: #218838 !important;
            border-color: #1e7e34 !important;
            color: white !important;
        }

        /* Red Buttons (Delete/Cancel/Logout) */
        button:has(p:contains("Eliminar")),
        button:has(p:contains("Borrar")),
        button:has(p:contains("Cancelar")),
        button:has(p:contains("Cerrar Sesión")) {
            background-color: #dc3545 !important;
            color: white !important;
            border-color: #dc3545 !important;
        }
        button:has(p:contains("Eliminar")):hover,
        button:has(p:contains("Borrar")):hover,
        button:has(p:contains("Cancelar")):hover,
        button:has(p:contains("Cerrar Sesión")):hover {
            background-color: #c82333 !important;
            border-color: #bd2130 !important;
            color: white !important;
        }

        /* White Buttons (Update/Modify) */
        button:has(p:contains("Actualizar")),
        button:has(p:contains("Modificar")) {
            background-color: #ffffff !important;
            color: #333333 !important;
            border: 1px solid #cccccc !important;
        }
        button:has(p:contains("Actualizar")):hover,
        button:has(p:contains("Modificar")):hover {
            background-color: #e6e6e6 !important;
            border-color: #adadad !important;
            color: #333333 !important;
        }
    </style>
    """, unsafe_allow_html=True)

def login(email, password):
    """Maneja el inicio de sesión contra la API."""
    try:
        # FastAPI espera los datos de login como 'form data', no JSON
        login_data = {
            'username': email,
            'password': password
        }
        response = requests.post(f"{API_URL}/auth/login", data=login_data)
        
        response.raise_for_status() # Lanza error si es 4xx o 5xx
        
        token_data = response.json()
        
        # Guardar estado en la sesión de Streamlit
        st.session_state['authenticated'] = True
        st.session_state['token'] = token_data['access_token']
        st.rerun() # Re-ejecutar el script para mostrar la app
        
    except requests.exceptions.RequestException as e:
        if e.response is not None and e.response.status_code == 401:
            st.error("Email o contraseña incorrectos.")
        else:
            st.error(f"Error al conectar con la API: {e}")