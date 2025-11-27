import streamlit as st
import pandas as pd
from datetime import date
from helpers import inject_custom_css

# --- GUARDIÁN DE AUTENTICACIÓN ---
if 'authenticated' not in st.session_state or not st.session_state['authenticated']:
    st.error("⛔ No tiene autorización para ver esta página.")
    st.info("Por favor, inicie sesión desde la página principal.")
    st.stop()

def logout():
    st.session_state['authenticated'] = False
    st.session_state['token'] = ""
    st.rerun()
st.sidebar.button("Cerrar Sesión (Logout)", on_click=logout, key="logout_inventory")

st.set_page_config(page_title="Inventario y Farmacia", page_icon="📦", layout="wide")
inject_custom_css()

st.title("📦 Gestión de Inventario y Farmacia")

# --- SIMULACIÓN DE DATOS (MOCK) ---
# En una implementación real, esto vendría de la API (GET /inventory)
if 'inventory_data' not in st.session_state:
    st.session_state['inventory_data'] = [
        {"id": 1, "nombre": "Amoxicilina 500mg", "categoria": "Medicamento", "stock": 50, "precio": 15.00, "vencimiento": "2025-12-01"},
        {"id": 2, "nombre": "Pipeta Antipulgas", "categoria": "Medicamento", "stock": 20, "precio": 25.50, "vencimiento": "2024-08-15"},
        {"id": 3, "nombre": "Alimento Premium Perro 20kg", "categoria": "Alimento", "stock": 10, "precio": 60.00, "vencimiento": "2024-06-30"},
        {"id": 4, "nombre": "Collar Isabelino M", "categoria": "Accesorio", "stock": 5, "precio": 12.00, "vencimiento": None},
        {"id": 5, "nombre": "Vacuna Rabia", "categoria": "Vacuna", "stock": 100, "precio": 10.00, "vencimiento": "2025-01-20"},
    ]

tab_ver, tab_agregar, tab_movimientos = st.tabs(["Ver Inventario", "Agregar Producto", "Registrar Entrada/Salida"])

with tab_ver:
    st.subheader("Stock Actual")
    
    # Filtros
    col_filter1, col_filter2 = st.columns(2)
    with col_filter1:
        search_prod = st.text_input("🔍 Buscar Producto", "", placeholder="Nombre del producto...")
    with col_filter2:
        filter_cat = st.selectbox("📂 Filtrar por Categoría", ["Todas", "Medicamento", "Alimento", "Accesorio", "Vacuna"])
    
    # Convertir a DataFrame
    df_inv = pd.DataFrame(st.session_state['inventory_data'])
    
    # Aplicar filtros
    if search_prod:
        df_inv = df_inv[df_inv['nombre'].str.contains(search_prod, case=False)]
    if filter_cat != "Todas":
        df_inv = df_inv[df_inv['categoria'] == filter_cat]
        
    # Alerta de Stock Bajo
    st.write("")
    low_stock = df_inv[df_inv['stock'] < 10]
    if not low_stock.empty:
        st.warning(f"⚠️ Hay {len(low_stock)} productos con stock bajo (menos de 10 unidades).")
    
    # Mostrar Tabla con formato
    st.dataframe(
        df_inv,
        column_config={
            "precio": st.column_config.NumberColumn("Precio ($)", format="$%.2f"),
            "stock": st.column_config.ProgressColumn("Nivel de Stock", min_value=0, max_value=100, format="%d"),
        },
        use_container_width=True,
        hide_index=True
    )

with tab_agregar:
    st.subheader("Registrar Nuevo Producto")
    with st.form("form_add_product", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            new_name = st.text_input("Nombre del Producto*", placeholder="Ej: Amoxicilina 500mg")
            new_cat = st.selectbox("Categoría*", ["Medicamento", "Alimento", "Accesorio", "Vacuna", "Otro"])
            new_price = st.number_input("Precio Unitario ($)*", min_value=0.0, step=0.5, placeholder="0.00")
        with col2:
            new_stock = st.number_input("Stock Inicial*", min_value=0, step=1, placeholder="0")
            new_date = st.date_input("Fecha de Vencimiento (Opcional)", value=None)
        
        submitted = st.form_submit_button("Guardar Producto")
        if submitted:
            if new_name:
                new_id = len(st.session_state['inventory_data']) + 1
                new_item = {
                    "id": new_id,
                    "nombre": new_name,
                    "categoria": new_cat,
                    "stock": new_stock,
                    "precio": new_price,
                    "vencimiento": new_date.isoformat() if new_date else None
                }
                st.session_state['inventory_data'].append(new_item)
                st.success(f"Producto '{new_name}' agregado correctamente.")
            else:
                st.error("El nombre es obligatorio.")

with tab_movimientos:
    st.subheader("Registrar Movimiento de Stock")
    
    col_mov1, col_mov2 = st.columns(2)
    with col_mov1:
        # Seleccionar producto
        prod_options = {p['nombre']: p['id'] for p in st.session_state['inventory_data']}
        selected_prod_name = st.selectbox("Seleccionar Producto", list(prod_options.keys()))
        selected_prod_id = prod_options[selected_prod_name]
        
        # Buscar el producto seleccionado
        current_prod = next((p for p in st.session_state['inventory_data'] if p['id'] == selected_prod_id), None)
        st.info(f"Stock Actual: **{current_prod['stock']}** unidades")
        
    with col_mov2:
        tipo_mov = st.radio("Tipo de Movimiento", ["Entrada (Compra)", "Salida (Venta/Uso)"])
        cantidad = st.number_input("Cantidad", min_value=1, step=1, placeholder="1")
        
    if st.button("Registrar Movimiento"):
        if tipo_mov == "Salida (Venta/Uso)":
            if current_prod['stock'] >= cantidad:
                current_prod['stock'] -= cantidad
                st.success(f"✅ Se retiraron {cantidad} unidades de {current_prod['nombre']}. Nuevo Stock: {current_prod['stock']}")
            else:
                st.error("❌ No hay suficiente stock para realizar esta salida.")
        else:
            current_prod['stock'] += cantidad
            st.success(f"✅ Se agregaron {cantidad} unidades a {current_prod['nombre']}. Nuevo Stock: {current_prod['stock']}")
