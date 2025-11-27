import streamlit as st
import pandas as pd
from datetime import date
from helpers import fetch_data, post_data, put_data, delete_data, fetch_one_data, inject_custom_css

# --- GUARDIÁN DE AUTENTICACIÓN (Ejercicio 10) ---
if 'authenticated' not in st.session_state or not st.session_state['authenticated']:
    st.error("⛔ No tiene autorización para ver esta página.")
    st.info("Por favor, inicie sesión desde la página principal.")
    st.stop() # Detiene la ejecución de la página

def logout():
    st.session_state['authenticated'] = False
    st.session_state['token'] = ""
    st.rerun()
st.sidebar.button("Cerrar Sesión (Logout)", on_click=logout, key="logout_admin")

st.set_page_config(page_title="Veterinarios", page_icon="🧑‍⚕️", layout="wide")
inject_custom_css()

st.title("🧑‍⚕️ Gestión de Veterinarios")

tab_ver, tab_crear, tab_modificar, tab_eliminar = st.tabs(["Ver Todos", "Registrar Nuevo", "Modificar", "Desactivar"])

with tab_ver:
    st.subheader("Veterinarios Registrados")
    
    #Forzar a actualización de datos
    if st.button("Refrescar Datos 🔄", key="refresh_vets"):
        st.cache_data.clear()
    
    # Buscador
    col_search1, col_search2 = st.columns(2)
    with col_search1:
        search_vet = st.text_input("🔍 Buscar Veterinario por Nombre o Especialidad", "", placeholder="Ej: Juan Pérez o Cirugía")
    with col_search2:
        min_rating = st.slider("⭐ Filtrar por Rating Mínimo", 0.0, 5.0, 0.0, 0.5)

    vets_data = fetch_data("veterinarians/")
    
    if vets_data:
        df_vets = pd.DataFrame(vets_data)
        
        df_vets = df_vets.rename(columns={
            'veterinarian_id': 'ID',
            'first_name': 'Nombre',
            'last_name': 'Apellido',
            'specialization': 'Especialidad',
            'email': 'Email',
            'phone': 'Teléfono',
            'is_active': 'Activo',
            'rating': 'Rating'
        })
        
        # Asegurar que Rating sea numérico
        df_vets['Rating'] = pd.to_numeric(df_vets['Rating'], errors='coerce').fillna(0.0)
        
        # Filtrar por búsqueda
        if search_vet:
            df_vets = df_vets[
                df_vets['Nombre'].str.contains(search_vet, case=False, na=False) | 
                df_vets['Apellido'].str.contains(search_vet, case=False, na=False) |
                df_vets['Especialidad'].str.contains(search_vet, case=False, na=False)
            ]
            
        # Filtrar por rating
        if min_rating > 0:
            df_vets = df_vets[df_vets['Rating'] >= min_rating]

        columnas_traducidas = ['ID', 'Nombre', 'Apellido', 'Especialidad', 'Email', 'Teléfono', 'Activo', 'Rating']
        st.dataframe(df_vets[columnas_traducidas], width='stretch')
    else:
        st.info("No se encontraron veterinarios o la API no está disponible.")

with tab_crear:
    st.subheader("Registrar un Nuevo Veterinario")
    with st.form("form_crear_vet"):
        st.write("Ingrese los datos (schema `VeterinarianCreate`):")
        licencia = st.text_input("Número de Licencia*", help="Ej: VET-9999", placeholder="VET-12345")
        nombre = st.text_input("Nombre*", placeholder="Juan")
        apellido = st.text_input("Apellido*", placeholder="Pérez")
        email = st.text_input("Email*", help="Ej: dr.nuevo@clinic.com", placeholder="juan.perez@clinic.com")
        especialidad = st.text_input("Especialización (Opcional)", placeholder="Cirugía General")
        telefono = st.text_input("Teléfono (Opcional)", placeholder="+506 8888-8888")
        is_active = st.checkbox("Está Activo", value=True)
        
        submitted = st.form_submit_button("Registrar Veterinario")
        if submitted:
            if not all([licencia, nombre, apellido, email]):
                st.error("Por favor, complete todos los campos obligatorios (*).")
            else:
                payload = {
                    "license_number": licencia, "first_name": nombre,
                    "last_name": apellido, "email": email,
                    "specialization": especialidad if especialidad else None,
                    "phone": telefono if telefono else None,
                    "is_active": is_active
                }
                post_data("veterinarians/", payload, cache_key_to_clear="veterinarians")

with tab_modificar:
    st.subheader("Modificar un Veterinario Existente")
    
    # Cargar lista para el selectbox
    vets_list_mod = fetch_data("veterinarians/")
    
    if vets_list_mod:
        vet_options_mod = {f"{v['first_name']} {v['last_name']} (ID: {v['veterinarian_id']})": v['veterinarian_id'] for v in vets_list_mod}
        
        selected_vet_label_mod = st.selectbox(
            "🔍 Seleccionar Veterinario", 
            options=list(vet_options_mod.keys()), 
            index=None,
            placeholder="Seleccione un veterinario para editar...",
            key="sel_vet_mod"
        )
        
        vet_id_to_edit = 0
        if selected_vet_label_mod:
            vet_id_to_edit = vet_options_mod[selected_vet_label_mod]
    
        vet_data = None
        if vet_id_to_edit > 0:
            vet_data = fetch_one_data(f"veterinarians/{vet_id_to_edit}")
        
        if vet_data:
            st.info(f"Mostrando datos para: {vet_data.get('first_name')} {vet_data.get('last_name')}")
            with st.form("form_modificar_vet"):
                st.write("Modifique los campos deseados (schema `VeterinarianUpdate`):")
                licencia = st.text_input("Número de Licencia", value=vet_data.get("license_number"), placeholder="VET-12345")
                nombre = st.text_input("Nombre", value=vet_data.get("first_name"), placeholder="Juan")
                apellido = st.text_input("Apellido", value=vet_data.get("last_name"), placeholder="Pérez")
                email = st.text_input("Email", value=vet_data.get("email"), placeholder="juan.perez@clinic.com")
                especialidad = st.text_input("Especialización", value=vet_data.get("specialization"), placeholder="Cirugía General")
                telefono = st.text_input("Teléfono", value=vet_data.get("phone"), placeholder="+506 8888-8888")
                default_rating = vet_data.get("rating")
                rating_val = float(default_rating) if default_rating is not None else 0.0
                rating = st.number_input("Rating (0.0 a 5.0)", min_value=0.0, max_value=5.0, value=rating_val, step=0.1)
                default_fee = vet_data.get("consultation_fee")
                fee_val = float(default_fee) if default_fee is not None else 50.0
                fee = st.number_input("Tarifa de Consulta", min_value=0.0, value=fee_val, step=5.0)
                is_active = st.checkbox("Está Activo", value=vet_data.get("is_active", True))
                
                submitted_edit = st.form_submit_button("Actualizar Veterinario")
                if submitted_edit:
                    payload = {
                        "license_number": licencia, "first_name": nombre,
                        "last_name": apellido, "email": email,
                        "phone": telefono if telefono else None,
                        "specialization": especialidad if especialidad else None,
                        "is_active": is_active,
                        "rating": rating,
                        "consultation_fee": fee
                    }
                    put_data(f"veterinarians/{vet_id_to_edit}", payload, cache_key_to_clear="veterinarians")
    else:
        st.warning("No se pudieron cargar los veterinarios para modificar.")

with tab_eliminar:
    st.subheader("Desactivar un Veterinario (Soft Delete)")
    st.warning("Esta acción marca al veterinario como 'inactivo' (Soft Delete en la API).")
    
    # Cargar lista para el selectbox
    vets_list_del = fetch_data("veterinarians/")
    
    if vets_list_del:
        vet_options_del = {f"{v['first_name']} {v['last_name']} (ID: {v['veterinarian_id']})": v['veterinarian_id'] for v in vets_list_del}
        
        selected_vet_label_del = st.selectbox(
            "🔍 Seleccionar Veterinario a Desactivar", 
            options=list(vet_options_del.keys()), 
            index=None,
            placeholder="Seleccione un veterinario para desactivar...",
            key="sel_vet_del"
        )
        
        vet_id_to_delete = 0
        if selected_vet_label_del:
            vet_id_to_delete = vet_options_del[selected_vet_label_del]
        
        vet_data_del = None
        if vet_id_to_delete > 0:
            vet_data_del = fetch_one_data(f"veterinarians/{vet_id_to_delete}")
            
        if vet_data_del:
            st.error(f"Se desactivará a: **{vet_data_del.get('first_name')} {vet_data_del.get('last_name')}** (ID: {vet_id_to_delete})")
            if st.button("Confirmar Desactivación", type="primary"):
                delete_data(f"veterinarians/{vet_id_to_delete}", cache_key_to_clear="veterinarians")
    else:
        st.warning("No se pudieron cargar los veterinarios para desactivar.")