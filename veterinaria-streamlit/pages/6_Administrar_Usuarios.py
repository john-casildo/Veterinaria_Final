import streamlit as st
from helpers import post_data, inject_custom_css

# --- 1. GUARDIÁN DE AUTENTICACIÓN ---
# (Debe estar en todas las páginas protegidas)
if 'authenticated' not in st.session_state or not st.session_state['authenticated']:
    st.error("⛔ No tiene autorización para ver esta página.")
    st.info("Por favor, inicie sesión desde la página principal.")
    st.stop()
# --- FIN DEL GUARDIÁN ---

st.set_page_config(page_title="Administrar Usuarios", page_icon="👥", layout="wide")
inject_custom_css()

# --- 2. BOTÓN DE LOGOUT ---
def logout():
    st.session_state['authenticated'] = False
    st.session_state['token'] = ""
    st.rerun()
st.sidebar.button("Cerrar Sesión (Logout)", on_click=logout, key="logout_admin")


# --- 3. LÓGICA DE LA PÁGINA ---
st.title("👥 Panel de Administración de Usuarios")
st.info("Desde aquí puede crear nuevas cuentas de usuario para el personal.")

with st.form("form_crear_usuario", clear_on_submit=True):
    st.subheader("Crear Nuevo Usuario")
    
    email = st.text_input("Email del nuevo usuario", placeholder="ejemplo@veterinaria.com")
    password = st.text_input("Contraseña temporal para el usuario", type="password", placeholder="********")
    
    submitted = st.form_submit_button("Crear Usuario")
    
    if submitted:
        if not email or not password:
            st.warning("Por favor, ingrese email y contraseña.")
        else:
            payload = {
                "email": email,
                "password": password
            }
            # Reutilizamos el helper post_data.
            # La API retornará el nuevo usuario creado.
            # (El cache_key 'users' no existe, pero es inofensivo)
            post_data("auth/sign-up", payload, cache_key_to_clear="users")