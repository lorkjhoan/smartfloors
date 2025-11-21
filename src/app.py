# src/app.py
import streamlit as st
import pandas as pd
import time
from datetime import datetime, timedelta
from pathlib import Path
from predict import predict_all, load_data
from alerts import evaluate

st.set_page_config(layout="wide", page_title="SmartFloors - MVP")

DATA_PATH = Path(__file__).resolve().parents[1] / 'data' / 'sim_data.csv'

st.title("SmartFloors — Monitoreo por piso (Edificio A)")

# controles principales
col1, col2 = st.columns([1, 3])
with col1:
    refresh = st.checkbox("Auto-refresh (demo)", value=True)
    period = st.slider("Últimas horas (gráficas)", 1, 6, 2)
    piso_filter = st.multiselect("Filtrar por piso", [1, 2, 3], default=[1, 2, 3])
with col2:
    st.markdown("**Estado por piso**")

# cargar datos SIN cache para que siempre lea los nuevos valores
def load_df():
    if not DATA_PATH.exists():
        return pd.DataFrame(columns=["timestamp", "edificio", "piso", "temp_C", "humedad_pct", "energia_kW"])
    df = pd.read_csv(DATA_PATH, parse_dates=["timestamp"])
    return df

# --- Renderizado de secciones ---

def render_cards(df):
    """Tarjetas de estado por piso"""
    st.markdown("---")
    cols = st.columns(3)
    for i, piso in enumerate([1, 2, 3]):
        with cols[i]:
            sdf = df[df["piso"] == piso]
            if sdf.empty:
                st.metric(f"Piso {piso}", "Sin datos")
                continue
            last = sdf.sort_values("timestamp").iloc[-1]
            temp = last["temp_C"]
            hum = last["humedad_pct"]
            kw = last["energia_kW"]
            # Nivel simple
            level = "OK"
            if temp >= 29 or (temp >= 27.5 and kw >= 5.0):
                level = "Crítica"
            elif temp >= 27.5 or (kw >= 5.0):
                level = "Media"
            st.subheader(f"Piso {piso} — {level}")
            st.write(f"Temp: {temp:.2f} °C")
            st.write(f"Humedad: {hum:.2f} %")
            st.write(f"Energía: {kw:.3f} kW")

def render_graphs(df):
    """Gráficas de tendencias"""
    st.markdown("---")
    for var, title in [
        ("temp_C", "Temperatura (°C)"),
        ("humedad_pct", "Humedad (%)"),
        ("energia_kW", "Energía (kW)"),
    ]:
        st.subheader(title)
        sel = df[df["timestamp"] >= (datetime.now() - timedelta(hours=period))]
        if sel.empty:
            st.write("No hay datos para graficar.")
            continue
        chart_df = sel[sel["piso"].isin(piso_filter)].pivot(index="timestamp", columns="piso", values=var)
        st.line_chart(chart_df)

def render_alerts(lvl, piso_sel):
    """Tabla de alertas filtrable"""
    alerts = evaluate()
    alerts_df = pd.DataFrame(alerts)
    if not alerts_df.empty:
        af = alerts_df[alerts_df["nivel"].isin(lvl) & alerts_df["piso"].isin(piso_sel)]
        st.dataframe(af, use_container_width=True)
    else:
        st.write("No hay alertas actuales.")

# --- INTERFAZ PRINCIPAL ---
st.markdown("---")
st.subheader("Tabla de alertas (actualización automática)")

# Filtros globales para las alertas
lvl = st.multiselect("Filtrar nivel", ["Informativa", "Media", "Crítica"], default=["Informativa", "Media", "Crítica"])
piso_sel = st.multiselect("Filtrar piso", [1, 2, 3], default=[1, 2, 3])

# contenedores dinámicos para cada bloque
cards_placeholder = st.empty()
graph_placeholder = st.empty()
alert_placeholder = st.empty()

# --- ACTUALIZACIÓN AUTOMÁTICA ---
if refresh:
    while True:
        df = load_df()
        with cards_placeholder.container():
            render_cards(df)
        with graph_placeholder.container():
            render_graphs(df)
        with alert_placeholder.container():
            render_alerts(lvl, piso_sel)
        time.sleep(3)
else:
    df = load_df()
    with cards_placeholder.container():
        render_cards(df)
    with graph_placeholder.container():
        render_graphs(df)
    with alert_placeholder.container():
        render_alerts(lvl, piso_sel)
