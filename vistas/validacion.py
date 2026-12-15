from secrets import randbelow

import pandas as pd
import streamlit as st

from telesim.casos import MODOS
from telesim.graficas import convergencia, intervalo
from telesim.validacion import validar

from .comun import descargas, fmt, grafica


def mostrar(c):
    st.title("Validación experimental")
    st.caption(
        "Cada réplica empieza vacía, conserva las llamadas activas al terminar el calentamiento y mide solo el periodo siguiente."
    )
    a, b, x = st.columns(3)
    modo = a.selectbox("Modalidad", list(MODOS))
    tipo = b.selectbox("Finalizar por", ["Intentos", "Tiempo"])
    sem = x.number_input(
        "Semilla base",
        0,
        2147483647,
        27001 + 100 * st.session_state.indice,
        key="base" + str(st.session_state.indice),
    )
    cantidad, r = MODOS[modo]
    a, b, x = st.columns(3)
    segundos = None
    if tipo == "Intentos":
        cantidad = a.number_input(
            "Intentos por réplica", 1, 200000, cantidad, key="q" + modo
        )
    else:
        segundos = a.number_input("Minutos por réplica", 0.01, 100000.0, 60.0) * 60
    r = b.number_input("Réplicas", 2, 50, r, key="r" + modo)
    calor = x.number_input(
        "Calentamiento (s)", 0.0, value=float(10 * c.duracion), key=f"calor{c.duracion}"
    )
    azar = st.checkbox("Generar semilla nueva")
    if st.button("Ejecutar validación", type="primary"):
        barra = st.progress(0.0)
        st.session_state.pop("informe", None)
        try:
            if (
                segundos is not None and segundos * c.tasa / 3600 > 200000
            ) or calor * c.tasa / 3600 > 100000:
                raise ValueError("Reduce la ventana temporal o el calentamiento.")
            base = randbelow(2**31) if azar else sem
            st.session_state.informe = (
                validar(c, base, cantidad, r, calor, segundos, barra.progress),
                modo,
            )
        except ValueError as error:
            st.error(str(error))
        finally:
            barra.empty()
    if "informe" in st.session_state:
        (res, filas, curva), etiqueta = st.session_state.informe
        st.caption(
            f"Último resultado · {etiqueta} · {len(filas)} réplicas · semilla {filas[0]['Semilla']} · calentamiento {res['Calentamiento (s)']:g} s"
        )
        a, b, x = st.columns(3)
        for col, n in zip((a, b, x), ("Teoría (%)", "Media (%)", "Error (pp)")):
            col.metric(n, fmt(res[n], 5))
        st.info(res["Diagnóstico"])
        st.write(
            f"IC del 95 % · {fmt(res['IC inferior (%)'], 5)} % a {fmt(res['IC superior (%)'], 5)} %"
        )
        st.caption(
            "Se señala precisión insuficiente con menos de 30 bloqueos, desvío nulo o semiancho superior al mayor entre 0,01 pp y 20 % del bloqueo teórico. Es una regla del laboratorio."
        )
        a, b = st.columns(2)
        with a:
            st.subheader("Convergencia")
            grafica(convergencia(curva, res["Teoría (%)"]), "conv")
        with b:
            st.subheader("Comparación e intervalo del 95 %")
            grafica(intervalo(res), "ic")
        hojas = {
            "Réplicas": pd.DataFrame(filas),
            "Resumen": pd.DataFrame([res]),
            "Caso": pd.DataFrame([vars(c)]),
        }
        st.dataframe(hojas["Resumen"], hide_index=True)
        st.dataframe(hojas["Réplicas"], hide_index=True)
        descargas("experimento", hojas)
