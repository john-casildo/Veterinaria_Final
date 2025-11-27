import streamlit as st
from helpers import API_URL

# --- Lógica de Autenticación (Ejercicio 10) ---

# Inicializar st.session_state si no existe
if 'authenticated' not in st.session_state:
    st.session_state['authenticated'] = False
if 'token' not in st.session_state:
    st.session_state['token'] = ""

# --- Función de Logout (Ejercicio 10) ---
def logout():
    st.session_state['authenticated'] = False
    st.session_state['token'] = ""
    # No es necesario llamar a /auth/logout de la API (JWT stateless)
    st.rerun()

# --- Páginas (Funciones) ---

def home_page():
    st.set_page_config(
        page_title="Peluditos",
        page_icon="🐶",
        layout="wide"
    )
    st.markdown("<h1 style='text-align: center;'>Bienvenido a Peluditos 🐶</h1>", unsafe_allow_html=True)
    
    
    # Botón de Logout en la barra lateral
    st.sidebar.button("Cerrar Sesión (Logout)", on_click=logout)
    
    st.write("")
    st.markdown("---")
    
    st.markdown("""
    <style>
        /* Estilo para el botón de Agendar Cita (verde) */
        section.main .stButton button {
            background-color: #238636 !important;
            color: white !important;
            border: none;
            padding: 10px 24px;
            font-size: 16px;
            border-radius: 8px;
        }
        section.main .stButton button:hover {
            background-color: #2ea043 !important;
            color: white !important;
        }
    </style>
    """, unsafe_allow_html=True)
    
    col_info, col_cita = st.columns(2)
    
    with col_info:
        st.subheader("Información de contacto")
        st.markdown("""
        📍 **Dirección:**  
        Km. al Norte de los Tribunales de Justicia La Ceiba, La Ceiba, 1.5, Provincia de Alajuela, Alajuela, 138-4050
        
        📞 **Teléfono:**  
        +506 2440 1010
        
        📱 **WhatsApp:**  
        +506 8427 8484
        
        🗺️ **Te compartimos nuestra ubicación**
        [Ver en Google Maps](https://www.google.com/maps/search/?api=1&query=Km.+al+Norte+de+los+Tribunales+de+Justicia+La+Ceiba%2C+La+Ceiba%2C+1.5%2C+Provincia+de+Alajuela%2C+Alajuela%2C+138-4050)
        """)

    with col_cita:
        st.subheader("Agenda tu Cita")
        st.write("Reserva un espacio para tu mascota de manera rápida y sencilla.")
        st.write("")
        if st.button("📅 Agendar Cita", use_container_width=True):
            st.switch_page("pages/3_Citas.py")
    st.markdown("---")

    st.header(f"Sobre Nosotros")
    
    col1, col2 = st.columns([2, 2])
    with col1:
        st.write("""
            En **Peluditos**, entendemos que las mascotas no son solo animales, son miembros irreemplazables de la familia. 
            Desde nuestra fundación, nos hemos dedicado incansablemente a proporcionar un cuidado veterinario de excelencia, 
            combinando la calidez humana con la más avanzada tecnología médica para garantizar el bienestar integral de tus compañeros.

            Nuestro equipo está conformado por veterinarios apasionados y altamente especializados en diversas áreas, 
            desde medicina interna y cirugía hasta dermatología y nutrición. Nos mantenemos en constante capacitación 
            para asegurar que tu compañero reciba los tratamientos más innovadores y efectivos disponibles en el campo de la salud animal.

            Contamos con instalaciones modernas equipadas con laboratorio propio, salas de cirugía de última generación 
            y áreas de hospitalización diseñadas para minimizar el estrés y maximizar el confort de nuestros pacientes. 
            Ofrecemos una gama completa de servicios que incluye consultas de bienestar, medicina preventiva, vacunación, 
            desparasitación, cirugías complejas y atención de urgencias, todo bajo un mismo techo.

            Pero más allá de la medicina, nos enorgullece el vínculo que construimos con cada dueño. Nos tomamos el tiempo 
            para escucharte, educarte y acompañarte en cada etapa de la vida de tu mascota, desde sus primeros pasos 
            hasta sus años dorados. Sabemos que la salud de tu mascota es tu tranquilidad, y por eso trabajamos con 
            transparencia y empatía en cada diagnóstico.

            En Peluditos, tu tranquilidad y la salud de tu mejor amigo son nuestra prioridad absoluta.
            ¡Gracias por permitirnos ser parte de su historia y confiar en nuestras manos el bienestar de quienes más amas!
        """)
    with col2:
        st.image("https://images.pexels.com/photos/1805164/pexels-photo-1805164.jpeg", caption="Cuidando a tus peluditos con amor y profesionalismo.")

    st.markdown("---")
    st.header("Especialidades")

    col_serv1, col_serv2, col_serv3 = st.columns(3)

    with col_serv1:
        st.markdown("### 🔬 Laboratorio Veterinario")
        st.write("En nuestro avanzado laboratorio veterinario, contamos con tecnología de vanguardia para pruebas y diagnósticos rápidos. Garantizamos la atención eficiente y precisa para su mascota.")
        
        st.markdown("### 🔪 Cirugías especializadas")
        st.write("Especialistas en cirugías oncológicas y ortopédicas con tecnología de punta para el mejor tratamiento y recuperación de nuestros pacientes.")

    with col_serv2:
        st.markdown("### 🏥 Servicios de hospitalización")
        st.write("Para la óptima recuperación de su mascota, disponemos de espacios diseñados para su comodidad y seguridad. Nuestro equipo supervisa cuidadosamente el proceso, con médicos atendiendo las 24 hrs.")
        
        st.markdown("### 🧶 Atención a Tejidos Blandos")
        st.write("Atención especializada para casos que requieren cuidados específicos en tejidos blandos. Proporcionamos el tratamiento preciso que su mascota necesita.")

    with col_serv3:
        st.markdown("### 🚑 Emergencias veterinarias 24/7")
        st.write("En Peluditos, estamos siempre listos para atender a su mascota, sin importar la hora. Nuestra ambulancia está disponible durante el día para asistirle oportunamente.")
        
        st.markdown("### ✂️ Grooming Profesional")
        st.write("Nuestros expertos brindan el cuidado y bienestar que necesita. ¡Mantenga a su mascota luciendo y sintiéndose genial con nuestro servicio especializado!")

    st.markdown("---")
    
    # --- NUEVAS SECCIONES ---
    
    # 1. Horarios
    st.header("🕒 Horarios de Atención")
    col_hor1, col_hor2, col_hor3 = st.columns(3)
    with col_hor1:
        st.info("**Lunes a Viernes**\n\n8:00 AM - 8:00 PM")
    with col_hor2:
        st.info("**Sábados**\n\n9:00 AM - 6:00 PM")
    with col_hor3:
        st.warning("**Domingos y Feriados**\n\n10:00 AM - 4:00 PM")
    st.caption("*Emergencias atendidas las 24 horas, los 365 días del año.*")
    
    st.write("")
    
    # 3. FAQ
    st.header("❓ Preguntas Frecuentes")
    with st.expander("¿Atienden emergencias fuera de horario?"):
        st.write("Sí, contamos con personal de guardia las 24 horas del día para atender cualquier emergencia que presente su mascota.")
    with st.expander("¿Realizan visitas a domicilio?"):
        st.write("Sí, ofrecemos servicio a domicilio con cita previa para chequeos generales y vacunación. Para emergencias graves recomendamos venir a la clínica.")
    with st.expander("¿Qué métodos de pago aceptan?"):
        st.write("Aceptamos efectivo, tarjetas de crédito/débito (Visa, MasterCard, Amex), transferencias SINPE y seguros veterinarios afiliados.")
    with st.expander("¿Necesito cita para el servicio de Grooming?"):
        st.write("Sí, para garantizar la mejor atención y evitar esperas prolongadas, recomendamos agendar el servicio de peluquería con al menos 24 horas de antelación.")

    st.write("")
    st.markdown("---")
    st.markdown("<h3 style='text-align: center;'>¡Tu mejor amigo en las mejores manos!</h3>", unsafe_allow_html=True)
    st.write("")
    
    # Imagen tipo banner
    st.image("https://images.pexels.com/photos/1350560/pexels-photo-1350560.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1", use_container_width=True)

   
    

    

# --- Navegación ---

if not st.session_state['authenticated']:
    pg = st.navigation([
        st.Page("pages/Login.py", title="Iniciar Sesión", icon="🔒"),
        st.Page("pages/0_Recuperar_Contraseña.py", title="Recuperar Contraseña", icon="🔑"),
        st.Page("pages/Registrarse.py", title="Registrarse", icon="👤", url_path="registrarse"),
    ])
else:
    pg = st.navigation({
        "Principal": [
            st.Page(home_page, title="Inicio", icon="🏠"),
        ],
        "Gestión": [
            st.Page("pages/1_Veterinarios.py", title="Veterinarios", icon="👨‍⚕️"),
            st.Page("pages/2_Mascotas_y_Dueños.py", title="Mascotas y Dueños", icon="🐾"),
            st.Page("pages/3_Citas.py", title="Citas", icon="📅"),
            st.Page("pages/10_Pagos.py", title="Pagos", icon="💳"),
            st.Page("pages/7_Inventario.py", title="Inventario / Farmacia", icon="📦"),
            st.Page("pages/8_Vacunacion.py", title="Vacunación", icon="💉"),
        ],
        "Administración": [
            st.Page("pages/4_Reportes.py", title="Reportes", icon="📊"),
            st.Page("pages/6_Administrar_Usuarios.py", title="Usuarios", icon="👥"),
        ]
    })

pg.run()