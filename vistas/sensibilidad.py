import streamlit as st

from telesim.graficas import demanda, sensibilidad, tabla

from .comun import descargas, grafica


def mostrar(c):
    st.title("Análisis de sensibilidad")
    datos = tabla(c)
    for titulo, fig, k in [
        ("Bloqueo por canal", sensibilidad(c, datos), "pb"),
        ("Utilización por canal", sensibilidad(c, datos, True), "uso"),
        ("Saturación por demanda", demanda(c), "demanda"),
    ]:
        with st.container(border=True):
            st.subheader(titulo)
            grafica(fig, k)
    st.subheader("Tabla de sensibilidad")
    st.caption(
        "Cada fila evalúa el mismo tráfico con una capacidad diferente. Las curvas de capacidad se centran en el rango de decisión."
    )
    st.dataframe(datos, hide_index=True)
    descargas("sensibilidad", {"Sensibilidad": datos})
