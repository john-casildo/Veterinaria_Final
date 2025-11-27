import streamlit as st
import pandas as pd
from datetime import datetime, date
from helpers import fetch_data, inject_custom_css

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

st.set_page_config(page_title="Reportes", page_icon="📊", layout="wide")
inject_custom_css()

st.title("📊 Reportes de la Clínica")

# --- KPIs y Gráficos Generales ---
st.subheader("📈 Resumen General")

# Cargar datos generales
pets_all = fetch_data("pets/")
owners_all = fetch_data("owners/")
apps_all = fetch_data("appointments/")

# Métricas (KPIs)
kpi1, kpi2, kpi3 = st.columns(3)

if pets_all:
    kpi1.metric("🐾 Total Mascotas", len(pets_all))
else:
    kpi1.metric("🐾 Total Mascotas", 0)

if owners_all:
    kpi2.metric("👥 Total Dueños", len(owners_all))
else:
    kpi2.metric("👥 Total Dueños", 0)

if apps_all:
    kpi3.metric("📅 Total Citas Históricas", len(apps_all))
else:
    kpi3.metric("📅 Total Citas Históricas", 0)

st.write("")

# Gráficos
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.markdown("##### Distribución de Especies")
    if pets_all:
        df_pets_all = pd.DataFrame(pets_all)
        if 'species' in df_pets_all.columns:
            species_counts = df_pets_all['species'].value_counts()
            st.bar_chart(species_counts)
    else:
        st.info("No hay datos suficientes para graficar especies.")

with chart_col2:
    st.markdown("##### Estado de las Citas")
    if apps_all:
        df_apps_all = pd.DataFrame(apps_all)
        if 'status' in df_apps_all.columns:
            status_counts = df_apps_all['status'].value_counts()
            st.bar_chart(status_counts)
    else:
        st.info("No hay datos suficientes para graficar estados.")

st.divider()

col_rep_1, col_rep_2 = st.columns(2)

with col_rep_1:
    st.subheader("🏆 Veterinarios Populares")
    popular_vets_data = fetch_data("reports/popular-veterinarians?limit=5")
    if popular_vets_data:
        df_pop_vets = pd.DataFrame(popular_vets_data)
        
        # Ahora sí se recibe 'total_appointments' y 'rating'
        df_pop_vets = df_pop_vets.rename(columns={
            'first_name': 'Nombre',
            'last_name': 'Apellido',
            'specialization': 'Especialidad',
            'total_appointments': 'Total Citas',
            'rating': 'Rating'
        })
        # Se muestran las nuevas columnas
        st.dataframe(
            df_pop_vets[['Nombre', 'Apellido', 'Especialidad', 'Total Citas', 'Rating']], width='stretch'
        )

with col_rep_2:
    st.subheader("💉 Alertas de Vacunación (Próximos 90 días)")
    # Se elimina el st.error y st.info y se llama a la API
    alerts_data = fetch_data("reports/vaccination-alerts?days_ahead=90")
    if alerts_data:
        df_alerts = pd.DataFrame(alerts_data)
        df_alerts = df_alerts.rename(columns={
            'pet_name': 'Mascota',
            'vaccine_name': 'Vacuna',
            'next_dose_date': 'Próxima Dosis'
        })
        st.dataframe(df_alerts, width='stretch')
    elif alerts_data == []:
        st.success("No hay alertas de vacunación en los próximos 90 días.")
    else:
        st.error("Error al cargar las alertas de vacunación desde la API.")
        
st.divider()

st.subheader("💰 Reporte de Ingresos")
rep_col1, rep_col2 = st.columns(2)
today = date.today()

with rep_col1:
    start_date = st.date_input(
        "Fecha de Inicio", 
        datetime(2024, 1, 1),
        max_value=today  # Límite añadido
    )
with rep_col2:
    end_date = st.date_input(
        "Fecha de Fin", 
        today, # El valor por defecto es hoy
        max_value=today  # Límite añadido
    )
    
if st.button("Generar Reporte de Ingresos"):
    revenue_data = fetch_data(f"reports/revenue?start_date={start_date.isoformat()}&end_date={end_date.isoformat()}")
    if revenue_data:
        st.metric(
            label=f"Ingresos Totales (de {start_date} a {end_date})",
            value=f"$ {revenue_data.get('total_revenue', 0)}"
        )