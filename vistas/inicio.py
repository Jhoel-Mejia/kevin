import streamlit as st

from telesim.casos import CASOS, Caso
from telesim.erlang import capacidad, indicadores
from telesim.graficas import sensibilidad, tabla

from .comun import fmt, grafica


def formulario(c):
    s = st.session_state
    with st.container(border=True):
        st.subheader("Parámetros de la central")
        a, b = st.columns(2)
        u = a.selectbox("Llegadas", ["Por hora", "Por minuto"], key="ul")
        v = b.selectbox("Duración", ["Segundos", "Minutos"], key="uh")
        f = 60 if u == "Por minuto" else 1
        g = 60 if v == "Minutos" else 1
        llave = f"{s.version}-{f}-{g}"
        tasa = st.number_input(
            "Tasa de llegada · λ",
            0.0,
            value=float(c.tasa / f),
            format="%.3f",
            key="t" + llave,
        )
        h = st.number_input(
            "Duración media · H",
            0.0,
            value=float(c.duracion / g),
            format="%.3f",
            key="h" + llave,
        )
        a, b = st.columns(2)
        n = a.number_input("Canales · N", 1, 10000, c.canales, key="n" + llave)
        p = b.number_input(
            "Meta Pb (%)",
            0.0,
            100.0,
            float(c.objetivo),
            step=0.1,
            format="%.3f",
            key="p" + llave,
        )
        if st.button("Aplicar parámetros", type="primary", width="stretch"):
            try:
                s.caso = Caso(c.nombre, tasa * f, h * g, n, p)
            except ValueError as e:
                st.error(str(e))
            else:
                s.version += 1
                st.rerun()
        if (tasa * f, h * g, n, p) != (c.tasa, c.duracion, c.canales, c.objetivo):
            st.caption(
                "Hay cambios pendientes. Aplícalos antes de cambiar las unidades."
            )
        if st.button("Restaurar escenario", width="stretch"):
            s.caso = CASOS[s.indice]
            s.version += 1
            st.rerun()


def mostrar(c, editar=False):
    st.title("Calculadora Erlang-B" if editar else "Tráfico telefónico")
    a, b = st.columns([1, 2.2], gap="medium")
    with a:
        formulario(c)
    with b:
        k = indicadores(c)
        m, e = capacidad(c)
        x, y, z = st.columns(3)
        x.metric("Tráfico ofrecido", fmt(c.trafico) + " E")
        y.metric("Bloqueo", fmt(k["Bloqueo (%)"], 3) + " %")
        z.metric("Utilización", fmt(k["Uso (%)"]) + " %")
        with st.container(border=True):
            st.subheader("Bloqueo según número de canales")
            grafica(sensibilidad(c, tabla(c)), "capacidad")
        texto = (
            f"Faltan {m - c.canales} canales"
            if m > c.canales
            else (
                "Capacidad mínima exacta"
                if m == c.canales
                else f"Cumple con {c.canales - m} canales de reserva"
            )
        )
        st.markdown(
            f'<div class="summary"><b>{texto}</b> &nbsp; · &nbsp; Mínimo de {m} canales SIP o {e} E1 ({30 * e} canales).</div>',
            unsafe_allow_html=True,
        )
