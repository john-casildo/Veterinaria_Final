import streamlit as st
from helpers import login

st.set_page_config(
    page_title="Iniciar sesión en Peluditos",
    page_icon="🐶",
    layout="centered"
)

# CSS para estilo GitHub Dark
st.markdown("""
<style>
    .stApp {
        background-color: #0d1117;
        background-image: linear-gradient(rgba(13, 17, 23, 0.8), rgba(13, 17, 23, 0.8)), url("https://images.pexels.com/photos/45170/cat-gJapones-cat-man-45170.jpeg");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }
    [data-testid="stHeader"] {
        background-color: rgba(0,0,0,0); /* Transparente para ver el fondo */
    }

    /* Ajustar padding superior para subir todo */
    .block-container {
        padding-top: 50px !important;
    }

    [data-testid="stSidebar"] {
        display: none;
    }
    
    /* Logo */
    .logo-icon {
        font-size: 48px;
        text-align: center;
        display: block;
        margin-bottom: 20px;
        margin-top: 20px;
    }
    
    /* Título */
    h1 {
        color: #ffffff;
        font-family: -apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif,"Apple Color Emoji","Segoe UI Emoji";
        font-weight: 300;
        font-size: 24px !important;
        text-align: center;
        margin-bottom: 15px !important;
        padding: 0 !important;
    }
    
    /* Formulario (Card) */
    [data-testid="stForm"] {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 6px;
        padding: 20px;
        margin-top: 20px;
        max-width: 350px;
        margin-left: auto;
        margin-right: auto;
    }
    
    /* Inputs */
    .stTextInput label {
        color: #ffffff !important;
        font-size: 14px;
        font-weight: 400;
    }
    .stTextInput input {
        background-color: #0d1117;
        border: 1px solid #30363d;
        color: #ffffff;
        border-radius: 6px;
    }
    .stTextInput input:focus {
        border-color: #58a6ff;
        box-shadow: 0 0 0 3px rgba(88, 166, 255, 0.3);
    }
    
    /* Botón Sign In y Recuperar */
    .stButton button {
        background-color: #238636 !important;
        color: #ffffff !important;
        border: 1px solid rgba(240,246,252,0.1) !important;
        border-radius: 6px !important;
        font-weight: 600 !important;
        width: 100%;
    }
    .stButton button:hover {
        background-color: #2ea043 !important;
        border-color: rgba(240,246,252,0.1) !important;
    }
    
    /* Links inferiores */
    .create-account {
        text-align: center;
        margin-top: 15px;
        padding: 15px;
        border: 1px solid #30363d;
        border-radius: 6px;
        font-size: 14px;
        color: #ffffff;
        max-width: 350px;
        margin-left: auto;
        margin-right: auto;
    }
    .create-account a {
        color: #58a6ff;
        text-decoration: none;
    }
    
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="logo-icon">🐶</div>', unsafe_allow_html=True)
st.markdown('<h1>Iniciar sesión en Peluditos</h1>', unsafe_allow_html=True)

with st.form("login_form"):
    st.markdown('<label style="color:white; font-size:14px;">Nombre de usuario o correo electrónico</label>', unsafe_allow_html=True)
    email = st.text_input("Nombre de usuario o correo electrónico", label_visibility="collapsed", placeholder="ejemplo@correo.com")
    
    st.markdown('<div style="display:flex; justify-content:space-between;"><label style="color:white; font-size:14px;">Contraseña</label></div>', unsafe_allow_html=True)
    password = st.text_input("Contraseña", type="password", label_visibility="collapsed", placeholder="********")
    
    # Centrar el botón de inicio de sesión
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        submitted = st.form_submit_button("Iniciar sesión", use_container_width=True)
    
    if submitted:
        if not email or not password:
            st.warning("Nombre de usuario o contraseña incorrectos.")
        else:
            login(email, password)

st.markdown("""
    <div class="create-account">
        ¿Nuevo en Peluditos? <a href="/registrarse" target="_self">Crear una cuenta</a>.
    </div>
""", unsafe_allow_html=True)

# Espacio vertical
st.write("")

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    if st.button("Recuperar contraseña", type="secondary", use_container_width=True):
        st.switch_page("pages/0_Recuperar_Contraseña.py")
