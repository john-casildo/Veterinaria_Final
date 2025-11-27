import streamlit as st
import requests
from helpers import API_URL, inject_custom_css

st.set_page_config(page_title="Crear Cuenta", page_icon="👤", layout="centered")
inject_custom_css()

st.title("👤 Crear una cuenta")

with st.form("signup_form"):
    email = st.text_input("Email", placeholder="ejemplo@correo.com")
    password = st.text_input("Contraseña", type="password", placeholder="********")
    confirm_password = st.text_input("Confirmar Contraseña", type="password", placeholder="********")
    
    submitted = st.form_submit_button("Registrarse")
    
    if submitted:
        if not email or not password:
            st.warning("Por favor, complete todos los campos.")
        elif password != confirm_password:
            st.error("Las contraseñas no coinciden.")
        else:
            try:
                payload = {"email": email, "password": password}
                response = requests.post(f"{API_URL}/auth/sign-up", json=payload)
                response.raise_for_status()
                
                st.success("Cuenta creada exitosamente. Ahora puede iniciar sesión.")
                
            except requests.exceptions.RequestException as e:
                if e.response is not None:
                    try:
                        detail = e.response.json().get('detail', e.response.text)
                        st.error(f"Error: {detail}")
                    except:
                        st.error(f"Error: {e.response.text}")
                else:
                    st.error(f"Error al conectar con la API: {e}")

if st.button("Volver al Inicio de Sesión", type="secondary"):
    st.switch_page("pages/Login.py")
