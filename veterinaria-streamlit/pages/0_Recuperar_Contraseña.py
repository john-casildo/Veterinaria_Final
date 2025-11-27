import streamlit as st
import requests
from helpers import API_URL, inject_custom_css

st.set_page_config(page_title="Recuperar Contraseña", page_icon="🔑", layout="wide")
inject_custom_css()

st.title("🔑 Recuperación de Contraseña")
st.write("Esta herramienta generará una nueva contraseña y la imprimirá en la consola del servidor de la API.")

with st.form("recover_form"):
    email = st.text_input("Ingrese su Email (registrado en el sistema)", placeholder="ejemplo@correo.com")
    submitted = st.form_submit_button("Recuperar Contraseña")
    
    if submitted:
        if not email:
            st.warning("Por favor, ingrese un email.")
        else:
            try:
                payload = {"email": email}
                response = requests.post(f"{API_URL}/auth/recover-password", json=payload)
                response.raise_for_status()
                
                st.success(response.json().get("message"))
                st.info("Por favor, contacte al administrador del sistema para obtener su nueva contraseña.")
                
            except requests.exceptions.RequestException as e:
                if e.response is not None and e.response.status_code == 404:
                    st.error("Email no encontrado en el sistema.")
                else:
                    st.error(f"Error al conectar con la API: {e}")