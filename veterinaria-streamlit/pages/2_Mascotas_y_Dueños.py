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

st.set_page_config(page_title="Mascotas y Dueños", page_icon="🐶", layout="wide")
inject_custom_css()

st.title("🐶 Gestión de Mascotas y Dueños 🐱")

tab_ver_listas, tab_expediente, tab_gest_mascota, tab_gest_dueño = st.tabs(["Ver Listas", "📂 Expediente Clínico", "Gestionar Mascotas", "Gestionar Dueños"])

with tab_ver_listas:
    #Forzar a actualización de datos
    if st.button("Refrescar Listas 🔄", key="refresh_lists"):
        st.cache_data.clear()
    
    # Buscadores
    col_search1, col_search2 = st.columns([3, 1])
    with col_search1:
        search_query = st.text_input("🔍 Buscar Mascota o Dueño", "", placeholder="Ej: Firulais, Juan Pérez...")
    with col_search2:
        search_species = st.selectbox("🔍 Filtrar por Especie", ["Todas", "dog", "cat", "bird", "rabbit", "other"])

    col1, col2 = st.columns(2)
    
    # Obtener datos
    pets_data = fetch_data("pets/")
    owners_data = fetch_data("owners/")
    
    if pets_data and owners_data:
        # Crear DataFrames
        df_pets = pd.DataFrame(pets_data)
        df_owners = pd.DataFrame(owners_data)
        
        # Crear mapa de dueños {id: "Nombre Apellido"}
        owners_map = {
            o['owner_id']: f"{o['first_name']} {o['last_name']}" 
            for o in owners_data
        }
        
        # Enriquecer DataFrame de Mascotas con Nombre del Dueño
        df_pets['Dueño'] = df_pets['owner_id'].map(owners_map).fillna("Desconocido")
        
        # Renombrar columnas para visualización
        df_display = df_pets.rename(columns={
            'pet_id': 'ID Mascota',
            'name': 'Mascota',
            'species': 'Especie',
            'breed': 'Raza',
            'owner_id': 'ID Dueño'
        })
        
        # Filtrar
        if search_query:
            # Buscar en Nombre Mascota O Nombre Dueño
            df_display = df_display[
                df_display['Mascota'].str.contains(search_query, case=False, na=False) |
                df_display['Dueño'].str.contains(search_query, case=False, na=False)
            ]
            
        if search_species and search_species != "Todas":
            df_display = df_display[df_display['Especie'] == search_species]
            
        # Mostrar Tabla Unificada
        st.subheader("Listado Unificado: Mascotas y sus Dueños")
        st.dataframe(
            df_display[['ID Mascota', 'Mascota', 'Especie', 'Raza', 'Dueño', 'ID Dueño']], 
            width='stretch',
            hide_index=True
        )
        
    else:
        st.warning("No se pudieron cargar los datos de mascotas o dueños.")

with tab_expediente:
    st.header("📂 Expediente Clínico Digital")
    
    # Cargar lista de mascotas para búsqueda
    pets_list_search = fetch_data("pets/")
    owners_list_search = fetch_data("owners/")
    
    if pets_list_search and owners_list_search:
        # Crear mapa de dueños para mostrar info extra
        owners_map_details = {o['owner_id']: o for o in owners_list_search}
        
        # Crear opciones de búsqueda: "Nombre (Especie) - Dueño: Nombre Dueño"
        pet_options = {}
        for p in pets_list_search:
            owner_name = "Desconocido"
            if p['owner_id'] in owners_map_details:
                o = owners_map_details[p['owner_id']]
                owner_name = f"{o['first_name']} {o['last_name']}"
            
            label = f"{p['name']} ({p['species']}) - Dueño: {owner_name}"
            pet_options[label] = p

        selected_pet_label = st.selectbox(
            "🔍 Buscar Paciente", 
            options=list(pet_options.keys()), 
            index=None,
            placeholder="Escriba para buscar paciente...",
            key="search_expediente"
        )
        
        if selected_pet_label and selected_pet_label != "":
            selected_pet = pet_options[selected_pet_label]
            pet_id_hist = selected_pet['pet_id']
            owner_details = owners_map_details.get(selected_pet['owner_id'], {})
            
            st.divider()
            
            # --- ENCABEZADO DEL EXPEDIENTE ---
            col_header_pet, col_header_owner = st.columns([1, 1])
            
            with col_header_pet:
                st.subheader(f"🐾 {selected_pet['name']}")
                st.caption(f"ID Mascota: {selected_pet['pet_id']}")
                
                c1, c2 = st.columns(2)
                c1.markdown(f"**Especie:** {selected_pet['species'].capitalize()}")
                c1.markdown(f"**Raza:** {selected_pet.get('breed', 'No especificada')}")
                
                # Edad
                age_display = "Desconocida"
                if selected_pet.get('birth_date'):
                    try:
                        b_date = date.fromisoformat(selected_pet['birth_date'])
                        today = date.today()
                        age = today.year - b_date.year - ((today.month, today.day) < (b_date.month, b_date.day))
                        age_display = f"{age} años"
                    except:
                        pass
                c2.markdown(f"**Edad:** {age_display}")
                c2.markdown(f"**Nacimiento:** {selected_pet.get('birth_date', 'N/A')}")

            with col_header_owner:
                st.subheader(f"👤 Propietario: {owner_details.get('first_name', '')} {owner_details.get('last_name', '')}")
                st.caption(f"ID Dueño: {selected_pet['owner_id']}")
                
                st.markdown(f"📧 **Email:** {owner_details.get('email', 'N/A')}")
                st.markdown(f"📞 **Teléfono:** {owner_details.get('phone', 'N/A')}")
                st.markdown(f"🏠 **Dirección:** {owner_details.get('address', 'N/A')}")

            st.divider()
            
            # --- PESTAÑAS DE INFORMACIÓN ---
            tab_hist, tab_vacs = st.tabs(["📜 Historial Médico", "💉 Registro de Vacunas"])
            
            with tab_hist:
                history_data = fetch_data(f"pets/{pet_id_hist}/medical-history")
                if history_data:
                    # Ordenar por fecha descendente (si hay fecha)
                    # Asumimos que created_at es ISO string
                    try:
                        history_data.sort(key=lambda x: x.get('created_at', ''), reverse=True)
                    except:
                        pass

                    for record in history_data:
                        with st.container():
                            st.markdown(f"#### 📅 {record.get('created_at', 'Fecha desconocida')}")
                            col_diag, col_treat = st.columns(2)
                            with col_diag:
                                st.info(f"**Diagnóstico:**\n\n{record.get('diagnosis')}")
                            with col_treat:
                                st.success(f"**Tratamiento:**\n\n{record.get('treatment')}")
                            
                            if record.get('prescription'):
                                st.markdown(f"**💊 Prescripción:** {record.get('prescription')}")
                            
                            if record.get('follow_up_required'):
                                st.warning("⚠️ **Requiere seguimiento**")
                            st.divider()
                else:
                    st.info("No hay historial médico registrado para este paciente.")

            with tab_vacs:
                vaccines_data = fetch_data(f"pets/{pet_id_hist}/vaccinations")
                if vaccines_data:
                    df_vaccines = pd.DataFrame(vaccines_data)
                    # Limpiar y mostrar tabla
                    st.dataframe(
                        df_vaccines,
                        use_container_width=True,
                        column_config={
                            "vaccination_date": st.column_config.DateColumn("Fecha Aplicación"),
                            "next_dose_date": st.column_config.DateColumn("Próxima Dosis"),
                            "vaccine_id": st.column_config.NumberColumn("ID Vacuna"),
                            "veterinarian_id": st.column_config.NumberColumn("ID Vet")
                        },
                        hide_index=True
                    )
                else:
                    st.info("No hay vacunas registradas.")
    else:
        st.error("No se pudieron cargar los datos para la búsqueda.")

with tab_gest_mascota:
    st.subheader("Gestión de Mascotas")
    crud_mascota_tabs = st.tabs(["Registrar", "Modificar", "Eliminar (Hard Delete)"])
    
    with crud_mascota_tabs[0]: # Registrar
        with st.form("form_crear_pet"):
            owner_id_pet = st.number_input("ID del Dueño*", min_value=1, step=1)
            name_pet = st.text_input("Nombre de la Mascota*", placeholder="Ej: Firulais")
            species_pet = st.selectbox("Especie*", ["dog", "cat", "bird", "rabbit", "other"])
            breed_pet = st.text_input("Raza (Opcional)", placeholder="Ej: Labrador")
            birth_date_pet_val = st.date_input("Fecha de Nacimiento (Opcional)", min_value=date(2000,1,1), value=None)
            
            submitted_pet = st.form_submit_button("Registrar Mascota")
            if submitted_pet:
                payload = {
                    "name": name_pet, "species": species_pet,
                    "breed": breed_pet if breed_pet else None,
                    "birth_date": birth_date_pet_val.isoformat() if birth_date_pet_val else None,
                    "owner_id": owner_id_pet
                }
                post_data("pets/", payload, cache_key_to_clear="pets")

    with crud_mascota_tabs[1]: # Modificar
        pet_id_to_edit = st.number_input("ID de la Mascota a modificar:", min_value=1, step=1, key="edit_pet_id")
        pet_data = None
        if pet_id_to_edit > 0:
            pet_data = fetch_one_data(f"pets/{pet_id_to_edit}")
        
        if pet_data:
            st.info(f"Mostrando datos para: {pet_data.get('name')} (Especie: {pet_data.get('species')})")
            with st.form("form_modificar_pet"):
                owner_id_pet_edit = st.number_input("ID del Dueño*", value=pet_data.get("owner_id"))
                name_pet_edit = st.text_input("Nombre de la Mascota*", value=pet_data.get("name"), placeholder="Ej: Firulais")
                
                species_list = ["dog", "cat", "bird", "rabbit", "other"]
                species_index = species_list.index(pet_data.get("species")) if pet_data.get("species") in species_list else 0
                species_pet_edit = st.selectbox("Especie*", species_list, index=species_index)
                
                breed_pet_edit = st.text_input("Raza (Opcional)", value=pet_data.get("breed"), placeholder="Ej: Labrador")
                
                birth_date_val = pet_data.get("birth_date")
                birth_date_pet_edit_val = st.date_input("Fecha de Nacimiento (Opcional)", 
                                                        value=date.fromisoformat(birth_date_val) if birth_date_val else None, 
                                                        min_value=date(2000,1,1))

                submitted_pet_edit = st.form_submit_button("Actualizar Mascota")
                if submitted_pet_edit:
                    payload = {
                        "name": name_pet_edit, "species": species_pet_edit,
                        "breed": breed_pet_edit if breed_pet_edit else None,
                        "birth_date": birth_date_pet_edit_val.isoformat() if birth_date_pet_edit_val else None,
                        "owner_id": owner_id_pet_edit
                    }
                    put_data(f"pets/{pet_id_to_edit}", payload, cache_key_to_clear="pets")
        elif pet_id_to_edit > 0:
            st.error("No se encontró una mascota con ese ID.")

    with crud_mascota_tabs[2]: # Eliminar
        st.subheader("Eliminar Mascota")
        st.warning("Advertencia: Esta acción es permanente y fallará si la mascota tiene citas asociadas.")
        pet_id_to_delete = st.number_input("ID de la Mascota a eliminar:", min_value=1, step=1, key="del_pet")
        
        pet_data_del = None
        if pet_id_to_delete > 0:
            pet_data_del = fetch_one_data(f"pets/{pet_id_to_delete}")
            
        if pet_data_del:
            st.error(f"Se eliminará a: **{pet_data_del.get('name')}** (ID: {pet_id_to_delete})")
            if st.button("Confirmar Eliminación", type="primary", key="btn_confirm_del_pet"):
                delete_data(f"pets/{pet_id_to_delete}", cache_key_to_clear="pets")
        elif pet_id_to_delete > 0:
            st.info("Ingrese un ID válido para ver la información.")

with tab_gest_dueño:
    st.subheader("Gestión de Dueños")
    crud_dueño_tabs = st.tabs(["Registrar", "Modificar", "Eliminar (Hard Delete)"])
    
    with crud_dueño_tabs[0]: # Registrar
        st.info("De acuerdo al Ejercicio 10, un Dueño no puede ser creado sin al menos una Mascota.")
        with st.form("form_crear_owner_with_pet"):
            
            st.subheader("Datos del Dueño (Owner)")
            fname_owner = st.text_input("Nombre del Dueño*", placeholder="Ej: Juan")
            lname_owner = st.text_input("Apellido del Dueño*", placeholder="Ej: Pérez")
            email_owner = st.text_input("Email del Dueño*", placeholder="ejemplo@correo.com")
            phone_owner = st.text_input("Teléfono (Opcional)", placeholder="+506 8888-8888")
            
            st.divider()
            
            st.subheader("Datos de la Primera Mascota (Pet)")
            name_pet = st.text_input("Nombre de la Mascota*", placeholder="Ej: Firulais")
            species_pet = st.selectbox("Especie*", ["dog", "cat", "bird", "rabbit", "other"])
            breed_pet = st.text_input("Raza (Opcional)", placeholder="Ej: Labrador")
            birth_date_pet_val = st.date_input("Fecha de Nacimiento (Opcional)", min_value=date(2000,1,1), value=None)
            
            submitted_owner = st.form_submit_button("Registrar Dueño y Mascota")
            if submitted_owner:
                # 1. Preparar payload del Dueño
                owner_payload = {
                    "first_name": fname_owner, "last_name": lname_owner,
                    "email": email_owner, "phone": phone_owner if phone_owner else None
                }
                
                # 2. Preparar payload de la Mascota (sin owner_id, la API lo asigna)
                pet_payload = {
                    "name": name_pet, "species": species_pet,
                    "breed": breed_pet if breed_pet else None,
                    "birth_date": birth_date_pet_val.isoformat() if birth_date_pet_val else None,
                    "owner_id": 0 # Placeholder, la API lo ignora y asigna el correcto
                }
                
                # 3. Preparar el payload combinado
                combined_payload = {
                    "owner": owner_payload,
                    "pet": pet_payload
                }
                
                # 4. Enviar a POST /owners/
                # Se limpia caché de dueños Y de mascotas
                post_data("owners/", combined_payload, cache_key_to_clear="owners")

    with crud_dueño_tabs[1]: # Modificar
        owner_id_to_edit = st.number_input("ID del Dueño a modificar:", min_value=1, step=1, key="edit_owner_id")
        owner_data = None
        if owner_id_to_edit > 0:
            owner_data = fetch_one_data(f"owners/{owner_id_to_edit}")
            
        if owner_data:
            st.info(f"Mostrando datos para: {owner_data.get('first_name')} {owner_data.get('last_name')}")
            with st.form("form_modificar_owner"):
                fname_owner_edit = st.text_input("Nombre del Dueño*", value=owner_data.get("first_name"), placeholder="Ej: Juan")
                lname_owner_edit = st.text_input("Apellido del Dueño*", value=owner_data.get("last_name"), placeholder="Ej: Pérez")
                email_owner_edit = st.text_input("Email del Dueño*", value=owner_data.get("email"), placeholder="ejemplo@correo.com")
                phone_owner_edit = st.text_input("Teléfono (Opcional)", value=owner_data.get("phone"), placeholder="+506 8888-8888")
                address_owner_edit = st.text_input("Dirección (Opcional)", value=owner_data.get("address"), placeholder="Ej: San José, Costa Rica")
                
                submitted_owner_edit = st.form_submit_button("Actualizar Dueño")
                if submitted_owner_edit:
                    payload = {
                        "first_name": fname_owner_edit, "last_name": lname_owner_edit,
                        "email": email_owner_edit, "phone": phone_owner_edit if phone_owner_edit else None,
                        "address": address_owner_edit if address_owner_edit else None
                    }
                    put_data(f"owners/{owner_id_to_edit}", payload, cache_key_to_clear="owners")
        elif owner_id_to_edit > 0:
            st.error("No se encontró un dueño con ese ID.")
            
    with crud_dueño_tabs[2]: # Eliminar
        st.subheader("Eliminar Dueño")
        st.warning("Advertencia: Esta acción es permanente y fallará si el dueño tiene mascotas asociadas.")
        owner_id_to_delete = st.number_input("ID del Dueño a eliminar:", min_value=1, step=1, key="del_owner")
        
        owner_data_del = None
        if owner_id_to_delete > 0:
            owner_data_del = fetch_one_data(f"owners/{owner_id_to_delete}")
        
        if owner_data_del:
            st.error(f"Se eliminará a: **{owner_data_del.get('first_name')} {owner_data_del.get('last_name')}** (ID: {owner_id_to_delete})")
            if st.button("Confirmar Eliminación", type="primary", key="btn_confirm_del_owner"):
                delete_data(f"owners/{owner_id_to_delete}", cache_key_to_clear="owners")
        elif owner_id_to_delete > 0:
            st.info("Ingrese un ID válido para ver la información.")