import pandas as pd
import streamlit as st

from telesim.erlang import capacidad, erlang_b, indicadores, tradicional
from telesim.graficas import barras

from .comun import descargas, fmt, grafica
from .inicio import mostrar as panel


def mostrar(c):
    panel(c, True)
    m, e = capacidad(c)
    st.subheader("Dimensionamiento de troncales")
    datos = pd.DataFrame(
        [
            {"Alternativa": tipo, **indicadores(c, n), "Reserva sobre mínimo": n - m}
            for tipo, n in [("Actual", c.canales), ("SIP", m), (f"{e} E1 PRI", e * 30)]
        ]
    )
    st.dataframe(datos, hide_index=True)
    descargas(
        "dimensionamiento", {"Comparación": datos, "Entradas": pd.DataFrame([vars(c)])}
    )
    a, b = st.columns(2)
    with a:
        st.subheader("Cálculo paso a paso")
        st.latex(
            rf"A=\frac{{{c.tasa:g}\cdot {c.duracion:g}}}{{3600}}={c.trafico:.6g}\ E"
        )
        st.latex(r"B_0=1,\quad B_i=\frac{A B_{i-1}}{i+A B_{i-1}}")
        st.latex(r"B_N=\frac{A^N/N!}{\sum_{i=0}^{N} A^i/i!}")
        p = erlang_b(c.trafico, c.canales)
        st.write(f"Recurrencia · {fmt(100 * p, 6)} %")
        if c.canales <= 120 and c.trafico <= 200:
            st.write(
                f"Factoriales · {fmt(100 * tradicional(c.trafico, c.canales), 6)} %"
            )
        else:
            st.caption(
                "La comprobación con factoriales se limita a 120 canales y 200 E."
            )
        st.latex(rf"A_c={c.trafico:.5g}(1-{p:.6g})={c.trafico * (1 - p):.5g}\ E")
        st.latex(
            rf"U=100\frac{{A_c}}{{{c.canales}}}={100 * c.trafico * (1 - p) / c.canales:.4f}\%"
        )
    with b:
        st.subheader("Capacidad instalada")
        grafica(
            barras(["Actual", "SIP", "E1 PRI"], [c.canales, m, 30 * e], "Canales"), "e1"
        )
        if m > 1:
            st.write(
                f"Con {m - 1} canales el bloqueo es {fmt(100 * erlang_b(c.trafico, m - 1), 6)} %. Con {m}, baja a {fmt(100 * erlang_b(c.trafico, m), 6)} %."
            )
        st.caption(
            f"Cada E1 PRI ofrece 30 canales. Redondear {m}/30 hacia arriba da {e} E1 en total. Se supone una sesión simultánea por canal SIP."
        )
