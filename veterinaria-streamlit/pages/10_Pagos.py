import streamlit as st
import pandas as pd
from helpers import fetch_data, post_action, fetch_one_data, inject_custom_css

# --- GUARDIÁN DE AUTENTICACIÓN ---
if 'authenticated' not in st.session_state or not st.session_state['authenticated']:
    st.error("⛔ No tiene autorización para ver esta página.")
    st.info("Por favor, inicie sesión desde la página principal.")
    st.stop()

def logout():
    st.session_state['authenticated'] = False
    st.session_state['token'] = ""
    st.rerun()
st.sidebar.button("Cerrar Sesión (Logout)", on_click=logout, key="logout_pagos")

st.set_page_config(page_title="Pagos", page_icon="💳", layout="wide")
inject_custom_css()

st.title("💳 Pagos y Facturación")

tab_pendientes, tab_historial = st.tabs(["💰 Pagos Pendientes", "🧾 Historial de Facturas"])

with tab_pendientes:
    st.subheader("Facturas Pendientes de Pago")
    
    if st.button("Actualizar Lista 🔄"):
        st.cache_data.clear()
        
    pending_invoices = fetch_data("invoices/pending")
    
    if pending_invoices:
        # Mostrar tabla resumen
        df_pending = pd.DataFrame(pending_invoices)
        
        # Configurar columnas para mostrar si existen
        cols_available = [c for c in ['invoice_number', 'issue_date', 'total_amount', 'appointment_id'] if c in df_pending.columns]
        
        # Renombrar para display
        rename_map = {
            'invoice_number': 'N° Factura',
            'issue_date': 'Fecha Emisión',
            'total_amount': 'Monto ($)',
            'appointment_id': 'ID Cita'
        }
        
        df_display = df_pending[cols_available].rename(columns=rename_map)
        
        st.dataframe(df_display, use_container_width=True, hide_index=True)
        
        st.divider()
        
        col_pay_1, col_pay_2 = st.columns([1, 2])
        
        with col_pay_1:
            st.markdown("### 💸 Realizar Pago")
            # Selector de factura
            invoice_options = {f"#{inv['invoice_number']} (${inv['total_amount']})": inv for inv in pending_invoices}
            selected_inv_label = st.selectbox("Seleccione Factura", list(invoice_options.keys()))
            selected_inv = invoice_options[selected_inv_label]
            
        with col_pay_2:
            st.markdown("### Detalles")
            
            # Obtener detalles adicionales de la cita si existe
            appt_info = ""
            if selected_inv.get('appointment_id'):
                appt = fetch_one_data(f"appointments/{selected_inv['appointment_id']}")
                if appt:
                    # Intentar obtener nombre de mascota
                    pet_info = f"ID Mascota: {appt.get('pet_id')}"
                    pet = fetch_one_data(f"pets/{appt.get('pet_id')}")
                    if pet:
                        pet_info = f"Mascota: {pet.get('name')} ({pet.get('species')})"
                    
                    appt_info = f"""
                    ---
                    **Servicio:** {appt.get('reason', 'Consulta General')}
                    **{pet_info}**
                    """

            st.info(f"""
            **Factura:** {selected_inv.get('invoice_number')}  
            **Fecha:** {selected_inv.get('issue_date')}  
            **Total a Pagar:** ${selected_inv.get('total_amount')}
            {appt_info}
            """)
            
            # Botón de pago
            if st.button("Confirmar Pago", type="primary", use_container_width=True):
                post_action(f"invoices/{selected_inv['invoice_id']}/pay", cache_key_to_clear="invoices")
                st.success(f"La factura {selected_inv.get('invoice_number')} ha sido pagada.")
                
    else:
        st.success("🎉 No hay facturas pendientes de pago.")

with tab_historial:
    st.subheader("Historial de Transacciones")
    all_invoices = fetch_data("invoices/")
    
    if all_invoices:
        df_all = pd.DataFrame(all_invoices)
        
        # Filtros
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            status_opts = df_all['payment_status'].unique() if 'payment_status' in df_all.columns else []
            if len(status_opts) > 0:
                selected_status = st.multiselect("Filtrar por Estado", options=status_opts, default=status_opts)
            else:
                selected_status = []
        
        if 'payment_status' in df_all.columns and selected_status:
            df_filtered = df_all[df_all['payment_status'].isin(selected_status)]
        else:
            df_filtered = df_all
            
        st.dataframe(
            df_filtered, 
            use_container_width=True,
            column_config={
                "total_amount": st.column_config.NumberColumn("Monto", format="$%.2f"),
                "payment_status": st.column_config.TextColumn("Estado")
            }
        )
    else:
        st.info("No hay historial de facturas.")
