"""Punto de entrada de TeleSim. Ejecutar con python -m streamlit run app.py."""

from pathlib import Path

import streamlit as st

from telesim.casos import CASOS
from vistas import calculadora, inicio, sensibilidad, simulador, validacion

st.set_page_config(
    page_title="TeleSim · Tráfico telefónico", page_icon="📶", layout="wide"
)
ruta = Path(__file__).parent / "assets"
st.markdown(
    "<style>" + (ruta / "estilos.css").read_text(encoding="utf8") + "</style>",
    unsafe_allow_html=True,
)
s = st.session_state
if "indice" not in s:
    s.indice = 0
    s.caso = CASOS[0]
    s.version = 0

a, b = st.columns([2.6, 1])
a.markdown(
    '<div class="brand">'
    + (ruta / "logo.svg").read_text()
    + " TeleSim <span>Laboratorio de tráfico telefónico</span></div>",
    unsafe_allow_html=True,
)
nombre = b.selectbox(
    "Escenario",
    [c.nombre for c in CASOS],
    index=s.indice,
    label_visibility="collapsed",
    key="escenario",
)
if nombre != CASOS[s.indice].nombre:
    s.indice = next(i for i, c in enumerate(CASOS) if c.nombre == nombre)
    s.caso = CASOS[s.indice]
    s.version += 1
if s.get("vigente") != s.version:
    s.vigente = s.version
    for campo in ("traza", "informe", "play"):
        s.pop(campo, None)
c = s.caso
nombres = ["Inicio", "Calculadora", "Simulación", "Sensibilidad", "Validación"]
pestanas = st.tabs(nombres, key="seccion", on_change="rerun")
for tab, modulo in zip(
    pestanas, [inicio, calculadora, simulador, sensibilidad, validacion]
):
    if tab.open:
        with tab:
            if modulo not in (inicio, calculadora):
                st.caption(
                    f"{c.nombre}   /   {c.tasa:g} llamadas por hora   /   {c.duracion:g} s   /   {c.canales} canales   /   Meta {c.objetivo:g} %"
                )
            if modulo != simulador:
                s.play = False
            modulo.mostrar(c)
st.divider()
st.caption(
    "TeleSim   ·   M/M/N/N   ·   Escenarios académicos hipotéticos   ·   Usa el icono de cámara de cada gráfica para guardar un PNG."
)
