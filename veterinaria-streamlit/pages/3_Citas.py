import streamlit as st
import pandas as pd
from datetime import datetime, date, time, timedelta
from helpers import fetch_data, post_data, put_data, put_action, delete_data, fetch_one_data, post_action, inject_custom_css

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

st.set_page_config(page_title="Citas", page_icon="🗓️", layout="wide")
inject_custom_css()

st.title("🗓️ Gestión de Citas y Pagos")

tab_ver_citas, tab_crear_cita, tab_gest_cita, tab_calendario, tab_historial = st.tabs([
    "Ver Citas", 
    "Agendar Nueva Cita", 
    "Gestionar Cita Existente",
    "Calendario Semanal",
    "Historial Completo"
    ])

with tab_ver_citas:
    #Forzar a actualización de datos
    if st.button("Refrescar Citas 🔄", key="refresh_appts"):
        st.cache_data.clear()
    st.subheader("Citas Pendientes de Hoy")
    today_app_data = fetch_data("appointments/today/")
    if today_app_data:
        df_today = pd.DataFrame(today_app_data)
        df_today = df_today.rename(columns={
            'appointment_id': 'ID Cita', 'pet_id': 'ID Mascota',
            'veterinarian_id': 'ID Vet', 'appointment_date': 'Fecha y Hora',
            'reason': 'Razón', 'status': 'Estado'
        })
        st.dataframe(df_today[['ID Cita', 'ID Mascota', 'ID Vet', 'Fecha y Hora', 'Razón', 'Estado']], width='stretch')
    elif today_app_data == []: 
        st.success("No hay citas programadas para hoy.")
        
    st.subheader("Todas las Citas Pendientes (Programadas)")
    pending_app_data = fetch_data("appointments/pending/")
    if pending_app_data:
        df_pending = pd.DataFrame(pending_app_data)
        df_pending = df_pending.rename(columns={
            'appointment_id': 'ID Cita', 'pet_id': 'ID Mascota',
            'veterinarian_id': 'ID Vet', 'appointment_date': 'Fecha y Hora',
            'reason': 'Razón', 'status': 'Estado'
        })
        st.dataframe(df_pending[['ID Cita', 'ID Mascota', 'ID Vet', 'Fecha y Hora', 'Razón', 'Estado']], width='stretch')

with tab_crear_cita:
    st.subheader("Agendar Nueva Cita")
    
    # Cargar listas para los selectbox
    pets_list = fetch_data("pets/")
    vets_list = fetch_data("veterinarians/")
    
    if pets_list and vets_list:
        with st.form("form_crear_cita"):
            col_sel_1, col_sel_2 = st.columns(2)
            
            with col_sel_1:
                # Selector de Mascota
                pet_options = {f"{p['name']} ({p['species']}) - ID: {p['pet_id']}": p['pet_id'] for p in pets_list}
                selected_pet_label = st.selectbox("Seleccionar Mascota*", list(pet_options.keys()))
                pet_id_cita = pet_options[selected_pet_label]
            
            with col_sel_2:
                # Selector de Veterinario
                vet_options = {f"Dr. {v['first_name']} {v['last_name']} (ID: {v['veterinarian_id']})": v['veterinarian_id'] for v in vets_list}
                selected_vet_label = st.selectbox("Seleccionar Veterinario*", list(vet_options.keys()))
                vet_id_cita = vet_options[selected_vet_label]
            
            st.write("Fecha y Hora de la Cita*")
            col_fecha, col_hora = st.columns(2)
            with col_fecha:
                cita_fecha = st.date_input("Fecha", value=date.today(), label_visibility="collapsed")
            with col_hora:
                cita_hora = st.time_input("Hora", value=datetime.now().time(), label_visibility="collapsed")
            
            reason_cita = st.text_area("Razón de la Cita (Opcional)", placeholder="Ej: Vacunación anual, chequeo general...")
            
            submitted_cita = st.form_submit_button("Agendar Cita")
            if submitted_cita:
                combined_datetime = datetime.combine(cita_fecha, cita_hora)
                payload = {
                    "pet_id": pet_id_cita,
                    "veterinarian_id": vet_id_cita,
                    "appointment_date": combined_datetime.isoformat(),
                    "reason": reason_cita if reason_cita else None
                }
                post_data("appointments/", payload, cache_key_to_clear="appointments")
    else:
        st.error("No se pudieron cargar las listas de mascotas o veterinarios. Verifique la conexión con la API.")

with tab_gest_cita:
    st.subheader("Gestionar Cita por ID")

    all_appointments = fetch_data("appointments/")
    cita_data = None
    
    if all_appointments:
        all_appointments.sort(key=lambda x: x['appointment_date'], reverse=True)
        
        # Cargar datos auxiliares para mostrar nombres en el selectbox
        pets_aux = fetch_data("pets/")
        vets_aux = fetch_data("veterinarians/")
        
        pet_map = {p['pet_id']: p['name'] for p in pets_aux} if pets_aux else {}
        vet_map = {v['veterinarian_id']: f"Dr. {v['first_name']} {v['last_name']}" for v in vets_aux} if vets_aux else {}

        def format_appt_option(app):
            dt_str = app.get('appointment_date', '').replace('T', ' ')[:16] # Cortar segundos
            p_name = pet_map.get(app.get('pet_id'), f"ID: {app.get('pet_id')}")
            v_name = vet_map.get(app.get('veterinarian_id'), f"ID: {app.get('veterinarian_id')}")
            return f"📅 {dt_str} | 🐾 {p_name} | 👨‍⚕️ {v_name} (ID: {app['appointment_id']})"

        cita_data = st.selectbox(
            "Seleccione una cita para gestionar:", 
            options=all_appointments,
            index=0,
            format_func=format_appt_option
        )
        
        app_id_manage = cita_data['appointment_id'] if cita_data else None
    else:
        st.info("No hay citas para gestionar. Registre una cita primero.")
        app_id_manage = None
    
    if cita_data:
        st.markdown("### Información de la Cita")
        pet_data = fetch_one_data(f"pets/{cita_data.get('pet_id')}")
        vet_data = fetch_one_data(f"veterinarians/{cita_data.get('veterinarian_id')}")

        col_info_1, col_info_2 = st.columns(2)
        with col_info_1:
            if pet_data:
                st.info(f"""
                **Mascota (ID: {pet_data.get('pet_id')})**\n
                Nombre: {pet_data.get('name')}\n
                Raza: {pet_data.get('breed')}
                """)
            else:
                st.error(f"No se encontró la mascota con ID: {cita_data.get('pet_id')}")
        
        with col_info_2:
            if vet_data:
                st.info(f"""
                **Veterinario (ID: {vet_data.get('veterinarian_id')})**\n
                Nombre: {vet_data.get('first_name')} {vet_data.get('last_name')}
                """)
            else:
                st.error(f"No se encontró el veterinario con ID: {cita_data.get('veterinarian_id')}")

        st.markdown("### Acciones Rápidas")
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("Marcar como Completada", key="btn_complete"):
                put_action(f"appointments/{app_id_manage}/complete", cache_key_to_clear="appointments")
        with col2:
            if st.button("Marcar como Cancelada", key="btn_cancel"):
                put_action(f"appointments/{app_id_manage}/cancel", cache_key_to_clear="appointments")
        with col3:
            if st.button("Eliminar Cita (Hard Delete)", type="primary", key="btn_delete"):
                st.warning("Fallará si la cita ya está 'completada'.")
                delete_data(f"appointments/{app_id_manage}", cache_key_to_clear="appointments")
        
        st.divider()
        
        st.markdown("### Modificar Detalles de la Cita")
        
        # Cargar listas para edición
        pets_list_edit = fetch_data("pets/")
        vets_list_edit = fetch_data("veterinarians/")
        
        if pets_list_edit and vets_list_edit:
            with st.form("form_modificar_cita"): 
                existing_datetime = datetime.fromisoformat(cita_data.get("appointment_date"))
                
                col_edit_1, col_edit_2 = st.columns(2)
                
                with col_edit_1:
                    # Pet Selection
                    pet_options_edit = {f"{p['name']} ({p['species']}) - ID: {p['pet_id']}": p['pet_id'] for p in pets_list_edit}
                    current_pet_id = cita_data.get("pet_id")
                    # Encontrar el label actual
                    current_pet_label = next((k for k, v in pet_options_edit.items() if v == current_pet_id), None)
                    pet_index = list(pet_options_edit.keys()).index(current_pet_label) if current_pet_label in pet_options_edit else 0
                    
                    selected_pet_label_edit = st.selectbox("Mascota", list(pet_options_edit.keys()), index=pet_index)
                    pet_id_cita_edit = pet_options_edit[selected_pet_label_edit]
                
                with col_edit_2:
                    # Vet Selection
                    vet_options_edit = {f"Dr. {v['first_name']} {v['last_name']} (ID: {v['veterinarian_id']})": v['veterinarian_id'] for v in vets_list_edit}
                    current_vet_id = cita_data.get("veterinarian_id")
                    current_vet_label = next((k for k, v in vet_options_edit.items() if v == current_vet_id), None)
                    vet_index = list(vet_options_edit.keys()).index(current_vet_label) if current_vet_label in vet_options_edit else 0
                    
                    selected_vet_label_edit = st.selectbox("Veterinario", list(vet_options_edit.keys()), index=vet_index)
                    vet_id_cita_edit = vet_options_edit[selected_vet_label_edit]
                
                st.write("Fecha y Hora de la Cita")
                col_fecha_edit, col_hora_edit = st.columns(2)
                with col_fecha_edit:
                    cita_fecha_edit = st.date_input("Fecha", value=existing_datetime.date(), label_visibility="collapsed")
                with col_hora_edit:
                    cita_hora_edit = st.time_input("Hora", value=existing_datetime.time(), label_visibility="collapsed")

                reason_cita_edit = st.text_area("Razón", value=cita_data.get("reason"), placeholder="Ej: Vacunación anual, chequeo general...")
                status_list = ["scheduled", "completed", "cancelled", "no_show"]
                status_index = status_list.index(cita_data.get("status")) if cita_data.get("status") in status_list else 0
                status_cita_edit = st.selectbox("Estado", options=status_list, index=status_index)
                
                submitted_cita_edit = st.form_submit_button("Actualizar Cita")
                if submitted_cita_edit:
                    combined_datetime_edit = datetime.combine(cita_fecha_edit, cita_hora_edit)
                    payload = {
                        "pet_id": pet_id_cita_edit, "veterinarian_id": vet_id_cita_edit,
                        "appointment_date": combined_datetime_edit.isoformat(),
                        "reason": reason_cita_edit, "status": status_cita_edit
                    }
                    put_data(f"appointments/{app_id_manage}", payload, cache_key_to_clear="appointments")
        else:
            st.error("No se pudieron cargar las listas para editar.")
    
    elif app_id_manage is not None:
        st.error(f"No se encontró una cita con el ID: {app_id_manage}")

with tab_calendario:
    st.subheader("📅 Calendario Semanal de Citas")
    
    # Selector de fecha para la semana
    d = st.date_input("Selecciona una fecha para ver su semana", date.today())
    start_of_week = d - timedelta(days=d.weekday())  # Lunes
    end_of_week = start_of_week + timedelta(days=6)  # Domingo
    
    st.write(f"Mostrando semana del **{start_of_week.strftime('%d/%m/%Y')}** al **{end_of_week.strftime('%d/%m/%Y')}**")
    
    # Fetch appointments
    all_apps = fetch_data("appointments/")
    
    if all_apps:
        # Convertir a objetos datetime y filtrar
        apps_in_week = []
        for app in all_apps:
            try:
                app_dt = datetime.fromisoformat(app['appointment_date'])
                if start_of_week <= app_dt.date() <= end_of_week:
                    app['dt_object'] = app_dt
                    apps_in_week.append(app)
            except ValueError:
                continue
        
        # Crear columnas para los 7 días
        cols = st.columns(7)
        days_names = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
        
        for i, col in enumerate(cols):
            current_day = start_of_week + timedelta(days=i)
            with col:
                st.markdown(f"<div style='text-align: center;'><b>{days_names[i]}</b><br>{current_day.day}/{current_day.month}</div>", unsafe_allow_html=True)
                st.divider()
                
                # Filtrar citas de este día
                day_apps = [a for a in apps_in_week if a['dt_object'].date() == current_day]
                day_apps.sort(key=lambda x: x['dt_object'])
                
                if not day_apps:
                    st.markdown("<div style='text-align: center; color: gray;'>-</div>", unsafe_allow_html=True)
                
                for app in day_apps:
                    time_str = app['dt_object'].strftime("%H:%M")
                    status_icon = "🟢" if app['status'] == 'scheduled' else "🔴" if app['status'] == 'cancelled' else "✅" if app['status'] == 'completed' else "❓"
                    
                    # Card simple
                    st.markdown(f"""
                    <div style="border: 1px solid #444; border-radius: 5px; padding: 5px; margin-bottom: 5px; background-color: #222;">
                        <small><b>{time_str}</b> {status_icon}</small><br>
                        <small>Vet: {app['veterinarian_id']}</small>
                    </div>
                    """, unsafe_allow_html=True)
    else:
        st.info("No hay citas registradas en el sistema.")

with tab_historial:
    st.subheader("📜 Historial Completo de Citas")
    
    # Fetch all appointments
    all_history_apps = fetch_data("appointments/")
    
    # Fetch auxiliary data for mapping names
    pets_data = fetch_data("pets/")
    vets_data = fetch_data("veterinarians/")
    
    if all_history_apps:
        df_history = pd.DataFrame(all_history_apps)
        
        # Map IDs to Names
        if pets_data:
            pet_map = {p['pet_id']: f"{p['name']} ({p['species']})" for p in pets_data}
            df_history['pet_name'] = df_history['pet_id'].map(pet_map).fillna("Desconocido")
        else:
            df_history['pet_name'] = df_history['pet_id']
            
        if vets_data:
            vet_map = {v['veterinarian_id']: f"Dr. {v['first_name']} {v['last_name']}" for v in vets_data}
            df_history['vet_name'] = df_history['veterinarian_id'].map(vet_map).fillna("Desconocido")
        else:
            df_history['vet_name'] = df_history['veterinarian_id']
        
        # Filtros
        col_filter_1, col_filter_2 = st.columns(2)
        
        with col_filter_1:
            # Filtro por Estado
            status_options = df_history['status'].unique() if 'status' in df_history.columns else []
            selected_status_history = st.multiselect("Filtrar por Estado", options=status_options, default=status_options)
            
        with col_filter_2:
            # Filtro por Fecha (Rango)
            today = date.today()
            last_month = today - timedelta(days=30)
            date_range = st.date_input("Rango de Fechas", [last_month, today])
        
        # Aplicar filtros
        if 'status' in df_history.columns and selected_status_history:
            df_history = df_history[df_history['status'].isin(selected_status_history)]
            
        if len(date_range) == 2:
            start_date, end_date = date_range
            # Convertir columna de fecha a datetime para comparar
            df_history['dt_temp'] = pd.to_datetime(df_history['appointment_date'], format='mixed').dt.date
            df_history = df_history[(df_history['dt_temp'] >= start_date) & (df_history['dt_temp'] <= end_date)]
            df_history = df_history.drop(columns=['dt_temp'])
            
        # Mostrar tabla
        st.dataframe(
            df_history,
            use_container_width=True,
            column_config={
                "appointment_id": st.column_config.NumberColumn("ID", width="small"),
                "appointment_date": st.column_config.DatetimeColumn("Fecha y Hora", format="D MMM YYYY, h:mm a"),
                "status": st.column_config.TextColumn("Estado"),
                "reason": st.column_config.TextColumn("Motivo"),
                "pet_name": st.column_config.TextColumn("Mascota"),
                "vet_name": st.column_config.TextColumn("Veterinario")
            },
            hide_index=True,
            column_order=["appointment_id", "appointment_date", "pet_name", "vet_name", "reason", "status"]
        )
        st.caption(f"Mostrando {len(df_history)} registros.")
    else:
        st.info("No hay historial de citas disponible.")