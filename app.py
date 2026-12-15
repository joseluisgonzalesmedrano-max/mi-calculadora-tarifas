import streamlit as st
import pandas as pd

st.set_page_config(page_title="Calculadora de Ganancia Bruta", layout="wide")

st.title("📊 Calculadora y Visualizador de Tarifas de Vehículos")
st.write("Ajusta los parámetros para proyectar la ganancia bruta requerida hoy y con inflación.")

# 1. Cargar Base de Datos
@st.cache_data
def cargar_datos():
    try:
        return pd.read_excel('Base de datos.xlsx')
    except FileNotFoundError:
        return pd.read_excel('/content/Base de datos.xlsx')

try:
    df = cargar_datos()
except Exception as e:
    st.error(f"No se pudo cargar la base de datos: {e}")
    st.stop()

# 2. Barra Lateral / Sidebar para Controles
st.sidebar.header("⚙️ Parámetros de Simulación")

paises = sorted(df['País'].unique())
tipos_vehiculo = sorted(df['Tipo de vehículo'].unique())
propiedades = sorted(df['Propiedad del vehículo'].unique())

pais_sel = st.sidebar.selectbox("País:", paises)
vehiculo_sel = st.sidebar.selectbox("Tipo de Vehículo:", tipos_vehiculo)
propiedad_sel = st.sidebar.selectbox("Propiedad:", propiedades)

# Filtrar datos de forma preliminar para obtener los valores base por defecto
filtro = (
    (df['País'] == pais_sel) &
    (df['Tipo de vehículo'] == vehiculo_sel) &
    (df['Propiedad del vehículo'] == propiedad_sel)
)
datos_filtrados = df[filtro]

if not datos_filtrados.empty:
    fila_base = datos_filtrados.iloc[0]
    comision_def = float(fila_base['Comisión de la plataforma por viaje (%)']) * 100.0
    inflacion_def = float(fila_base['Inflación anual (%)']) * 100.0
else:
    comision_def = 15.0
    inflacion_def = 5.0

# Sliders interactivos con los valores por defecto automáticos
slider_comision = st.sidebar.slider("Comisión de la plataforma (%):", 0.0, 50.0, comision_def, step=0.5)
slider_inflacion = st.sidebar.slider("Inflación anual (%):", 0.0, 100.0, inflacion_def, step=0.1)

# 3. Lógica y Visualización de Resultados en la Pantalla Principal
if datos_filtrados.empty:
    st.warning("❌ No se encontraron datos para la combinación seleccionada en la base de datos.")
else:
    fila = datos_filtrados.iloc[0].copy()
    
    comision_usuario = slider_comision / 100.0
    inflacion_usuario = slider_inflacion / 100.0
    
    subtotal_usd = fila['Subtotal antes de comisión (USD/h)']
    tipo_cambio = fila['Tipo de cambio (moneda local por USD)']
    
    if comision_usuario < 1.0:
        ganancia_bruta_hoy_usd = subtotal_usd / (1.0 - comision_usuario)
    else:
        ganancia_bruta_hoy_usd = float('inf')
        
    ganancia_bruta_hoy_local = ganancia_bruta_hoy_usd * tipo_cambio
    
    factor_inflacion_usuario = 1.0 + inflacion_usuario
    ganancia_bruta_proyectada_usd = ganancia_bruta_hoy_usd * factor_inflacion_usuario
    ganancia_bruta_proyectada_local = ganancia_bruta_proyectada_usd * tipo_cambio
    
    # Diseño de la Interfaz
    st.subheader(f"📌 Análisis para {pais_sel}")
    st.info(f"**Vehículo:** {vehiculo_sel}  |  **Propiedad:** {propiedad_sel}")
    
    col_info, col_hoy, col_futuro = st.columns(3)
    
    with col_info:
        st.metric(label="Subtotal antes de comisión", value=f"{subtotal_usd:,.2f} USD/h")
        st.metric(label="Tipo de cambio aplicado", value=f"{tipo_cambio:,.2f} local/USD")
        
    with col_hoy:
        st.markdown("### 📊 GANANCIA HOY")
        st.metric(label="Ganancia bruta requerida (USD/h)", value=f"{ganancia_bruta_hoy_usd:,.2f} USD")
        st.metric(label="Ganancia bruta requerida (Local/h)", value=f"{ganancia_bruta_hoy_local:,.2f} ML")
        
    with col_futuro:
        st.markdown(f"### 📈 PROYECTADO ({slider_inflacion}% Inflación)")
        st.metric(label="Ganancia proyectada (USD/h)", value=f"{ganancia_bruta_proyectada_usd:,.2f} USD")
        st.metric(label="Ganancia proyectada (Local/h)", value=f"{ganancia_bruta_proyectada_local:,.2f} ML")
