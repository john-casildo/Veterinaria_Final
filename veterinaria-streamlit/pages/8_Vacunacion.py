import streamlit as st
import pandas as pd
from datetime import date, timedelta, datetime
from helpers import fetch_data, post_data, inject_custom_css

# --- GUARDIÁN DE AUTENTICACIÓN ---
if 'authenticated' not in st.session_state or not st.session_state['authenticated']:
    st.error("⛔ No tiene autorización para ver esta página.")
    st.info("Por favor, inicie sesión desde la página principal.")
    st.stop()

def logout():
    st.session_state['authenticated'] = False
    st.session_state['token'] = ""
    st.rerun()
st.sidebar.button("Cerrar Sesión (Logout)", on_click=logout, key="logout_vaccine")

st.set_page_config(page_title="Control de Vacunación", page_icon="💉", layout="wide")
inject_custom_css()

st.title("💉 Control de Vacunación")

tab_calendario, tab_registrar, tab_historial, tab_catalogo = st.tabs(["📅 Próximos Vencimientos", "➕ Registrar Vacuna", "📜 Historial de Vacunación", "📋 Catálogo de Vacunas"])

with tab_calendario:
    st.subheader("Próximas Vacunas a Vencer (Este Mes)")
    
    # Nota: En un escenario real, deberíamos tener un endpoint /vaccinations/upcoming
    # Aquí simularemos obteniendo todas las mascotas y sus vacunas (puede ser lento con muchos datos)
    
    if st.button("Consultar Vencimientos 🔄"):
        pets = fetch_data("pets/")
        upcoming_vaccines = []
        
        if pets:
            today = date.today()
            next_month = today + timedelta(days=30)
            
            progress_bar = st.progress(0)
            for i, pet in enumerate(pets):
                # Actualizar barra de progreso
                progress_bar.progress((i + 1) / len(pets))
                
                # Obtener vacunas de cada mascota
                vax_data = fetch_data(f"pets/{pet['pet_id']}/vaccinations")
                if vax_data:
                    for vax in vax_data:
                        try:
                            next_dose = datetime.strptime(vax['next_dose_date'], "%Y-%m-%d").date()
                            if today <= next_dose <= next_month:
                                upcoming_vaccines.append({
                                    "Mascota": pet['name'],
                                    "Especie": pet['species'],
                                    "Vacuna ID": vax['vaccine_id'],
                                    "Fecha Vencimiento": next_dose,
                                    "Días Restantes": (next_dose - today).days
                                })
                        except (ValueError, TypeError):
                            continue
            progress_bar.empty()
            
            if upcoming_vaccines:
                df_upcoming = pd.DataFrame(upcoming_vaccines)
                df_upcoming = df_upcoming.sort_values(by="Fecha Vencimiento")
                
                # Mostrar métricas
                col1, col2 = st.columns(2)
                col1.metric("Vacunas por Vencer", len(upcoming_vaccines))
                col2.metric("Mascota más próxima", df_upcoming.iloc[0]['Mascota'])
                
                # Mostrar tabla con formato de color para urgencia
                st.dataframe(
                    df_upcoming,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.success("¡Todo en orden! No hay vacunas que venzan en los próximos 30 días.")
        else:
            st.error("No se pudieron recuperar las mascotas.")

with tab_registrar:
    st.subheader("Registrar Nueva Vacunación")
    
    # Cargar listas para los selectbox
    pets_list = fetch_data("pets/")
    vets_list = fetch_data("veterinarians/")
    
    if pets_list and vets_list:
        with st.form("form_vaccine"):
            col1, col2 = st.columns(2)
            
            with col1:
                # Selector de Mascota
                pet_options = {f"{p['name']} ({p['species']}) - ID: {p['pet_id']}": p['pet_id'] for p in pets_list}
                selected_pet_label = st.selectbox("Seleccionar Mascota*", list(pet_options.keys()))
                selected_pet_id = pet_options[selected_pet_label]
                
                # Datos de la vacuna
                # Intentar cargar catálogo de vacunas
                vaccines_catalog = fetch_data("vaccines/")
                if vaccines_catalog:
                     vax_options = {f"{v.get('name', 'Sin Nombre')} (ID: {v.get('vaccine_id')})": v.get('vaccine_id') for v in vaccines_catalog}
                     selected_vax_label = st.selectbox("Vacuna (Catálogo)*", list(vax_options.keys()))
                     vaccine_id = vax_options[selected_vax_label]
                else:
                     vaccine_id = st.number_input("ID de Vacuna (Catálogo)*", min_value=1, step=1, help="ID interno del tipo de vacuna", placeholder="1")
                
                batch_number = st.text_input("Número de Lote*", placeholder="Lote-12345")
                
            with col2:
                # Selector de Veterinario
                vet_options = {f"Dr. {v['first_name']} {v['last_name']}": v['veterinarian_id'] for v in vets_list}
                selected_vet_label = st.selectbox("Veterinario Responsable*", list(vet_options.keys()))
                selected_vet_id = vet_options[selected_vet_label]
                
                # Fechas
                vaccination_date = st.date_input("Fecha de Aplicación*", date.today())
                next_dose_date = st.date_input("Fecha Próxima Dosis*", date.today() + timedelta(days=365))
            
            submitted = st.form_submit_button("Registrar Vacunación")
            
            if submitted:
                payload = {
                    "pet_id": selected_pet_id,
                    "vaccine_id": vaccine_id,
                    "veterinarian_id": selected_vet_id,
                    "vaccination_date": vaccination_date.isoformat(),
                    "next_dose_date": next_dose_date.isoformat(),
                    "batch_number": batch_number
                }
                
                # POST a /vaccination-records (según Veterinaria-Collection.json)
                post_data("vaccination-records/", payload, cache_key_to_clear="pets")
                
    else:
        st.warning("No se pudieron cargar las listas de mascotas o veterinarios. Verifique la conexión con la API.")

with tab_historial:
    st.subheader("📜 Historial Completo de Vacunaciones")
    
    # Botón para refrescar
    if st.button("Refrescar Historial 🔄"):
        st.cache_data.clear()
        
    # Obtener todos los registros de vacunación
    all_vax_records = fetch_data("vaccination-records/")
    
    if all_vax_records:
        df_vax_hist = pd.DataFrame(all_vax_records)
        
        # Enriquecer datos con nombres de mascotas y vacunas si es posible
        pets_data = fetch_data("pets/")
        vaccines_data = fetch_data("vaccines/")
        vets_data = fetch_data("veterinarians/")
        
        if pets_data:
            pet_map = {p['pet_id']: p['name'] for p in pets_data}
            df_vax_hist['Mascota'] = df_vax_hist['pet_id'].map(pet_map).fillna("ID: " + df_vax_hist['pet_id'].astype(str))
        else:
            df_vax_hist['Mascota'] = df_vax_hist['pet_id']
            
        if vaccines_data:
            vax_map = {v['vaccine_id']: v['name'] for v in vaccines_data}
            df_vax_hist['Vacuna'] = df_vax_hist['vaccine_id'].map(vax_map).fillna("ID: " + df_vax_hist['vaccine_id'].astype(str))
        else:
            df_vax_hist['Vacuna'] = df_vax_hist['vaccine_id']
            
        if vets_data:
            vet_map = {v['veterinarian_id']: f"{v['first_name']} {v['last_name']}" for v in vets_data}
            df_vax_hist['Veterinario'] = df_vax_hist['veterinarian_id'].map(vet_map).fillna("ID: " + df_vax_hist['veterinarian_id'].astype(str))
        else:
            df_vax_hist['Veterinario'] = df_vax_hist['veterinarian_id']

        # Filtros
        col_fil_1, col_fil_2 = st.columns(2)
        with col_fil_1:
            search_pet_vax = st.text_input("🔍 Buscar por Mascota", placeholder="Nombre de la mascota...")
        with col_fil_2:
            search_vax_name = st.text_input("🔍 Buscar por Vacuna", placeholder="Nombre de la vacuna...")
            
        # Aplicar filtros
        if search_pet_vax:
            df_vax_hist = df_vax_hist[df_vax_hist['Mascota'].astype(str).str.contains(search_pet_vax, case=False)]
        if search_vax_name:
            df_vax_hist = df_vax_hist[df_vax_hist['Vacuna'].astype(str).str.contains(search_vax_name, case=False)]

        # Mostrar tabla
        st.dataframe(
            df_vax_hist,
            use_container_width=True,
            column_config={
                "vaccination_date": st.column_config.DateColumn("Fecha Aplicación"),
                "next_dose_date": st.column_config.DateColumn("Próxima Dosis"),
                "batch_number": "Lote"
            },
            hide_index=True,
            column_order=["vaccination_date", "Mascota", "Vacuna", "Veterinario", "batch_number", "next_dose_date"]
        )
    else:
        st.info("No hay registros de vacunación disponibles.")

with tab_catalogo:
    st.subheader("Catálogo de Tipos de Vacunas")
    st.markdown("Gestión de los tipos de vacunas disponibles en el sistema.")

    # Formulario para agregar nueva vacuna
    with st.expander("➕ Agregar Nuevo Tipo de Vacuna"):
        with st.form("form_new_vaccine_type"):
            new_vax_name = st.text_input("Nombre de la Vacuna*", placeholder="Ej: Rabia, Parvovirus")
            new_vax_desc = st.text_area("Descripción", placeholder="Descripción de la vacuna...")
            submitted_new_vax = st.form_submit_button("Guardar Tipo de Vacuna")
            
            if submitted_new_vax:
                if new_vax_name:
                    payload_vax = {
                        "name": new_vax_name,
                        "description": new_vax_desc
                    }
                    post_data("vaccines/", payload_vax, cache_key_to_clear="vaccines")
                else:
                    st.error("El nombre de la vacuna es obligatorio.")

    # Listado de vacunas
    vaccines_data = fetch_data("vaccines/")
    
    if vaccines_data:
        df_vaccines = pd.DataFrame(vaccines_data)
        
        # Configurar columnas para mejor visualización
        column_config = {
            "vaccine_id": st.column_config.NumberColumn("ID", width="small"),
            "name": st.column_config.TextColumn("Nombre", width="medium"),
            "description": st.column_config.TextColumn("Descripción", width="large")
        }
        
        # Filtrar columnas si hay muchas extras que no conocemos
        cols_to_show = [c for c in ["vaccine_id", "name", "description"] if c in df_vaccines.columns]
        
        st.dataframe(
            df_vaccines[cols_to_show],
            use_container_width=True,
            hide_index=True,
            column_config=column_config
        )
    else:
        st.info("No hay tipos de vacunas registrados o no se pudo conectar con el catálogo.")
