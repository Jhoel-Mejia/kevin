"""Reproductor de una traza precalculada. La velocidad no modifica la muestra."""

import time
from bisect import bisect_right
from math import ceil
from secrets import randbelow

import pandas as pd
import streamlit as st

from telesim.graficas import barras, trazas
from telesim.simulacion import simular

from .comun import descargas, grafica, reloj


def generar(c, sem, cantidad, seg):
    s = st.session_state
    m = simular(c, sem, cantidad, seg, registro=True, limite=5000)
    s.traza = m
    s.semilla = sem
    s.pos = 0
    s.t = 0.0
    s.play = False
    s.instantes = [e[0] for e in m.eventos]


def controles(c, m):
    s = st.session_state
    a, b, x, y, z = st.columns([1, 1, 1, 1, 1.4])
    vel = z.selectbox(
        "Velocidad",
        [1, 5, 10, 50, 100],
        index=2,
        format_func=lambda n: f"{n}×",
        label_visibility="collapsed",
    )
    if a.button("Iniciar", type="primary", width="stretch"):
        if s.t >= m.segundos:
            s.t = s.pos = 0
        s.play = True
        s.antes = time.monotonic()
    if b.button("Pausar", width="stretch"):
        s.play = False
    if x.button("Siguiente", width="stretch"):
        s.play = False
        if s.pos < len(m.eventos):
            s.t = s.instantes[s.pos]
            s.pos += 1
        else:
            s.t = m.segundos
    if y.button("Reiniciar", width="stretch"):
        s.play = False
        s.t = s.pos = 0
    pagina = 1
    if c.canales > 24:
        pagina = st.number_input("Página de canales", 1, ceil(c.canales / 24), 1)

    @st.fragment(run_every=0.45 if s.play else None)
    def reproducir():
        if s.play:
            ahora = time.monotonic()
            s.t = min(m.segundos, s.t + (ahora - s.antes) * vel)
            s.antes = ahora
            s.pos = bisect_right(s.instantes, s.t)
            if s.t >= m.segundos:
                s.play = False
                st.rerun()
        activos = {}
        recibidas = bloqueadas = 0
        for _, tipo, ident, canal, fin, _ in m.eventos[: s.pos]:
            if tipo == "Salida":
                activos.pop(canal)
            else:
                recibidas += 1
                if tipo == "Bloqueada":
                    bloqueadas += 1
                else:
                    activos[canal] = (ident, fin)
        st.progress(
            min(1.0, s.t / m.segundos),
            text=f"{reloj(s.t)} / {reloj(m.segundos)}   ·   Evento {s.pos} de {len(m.eventos)}",
        )
        st.write(
            f"**{len(activos)}/{c.canales} ocupados** · {100 * len(activos) / c.canales:.1f} % instantáneo · {recibidas} intentos · {recibidas - bloqueadas} aceptados · {bloqueadas} bloqueados"
        )
        tarjetas = []
        for i in range((pagina - 1) * 24 + 1, min(c.canales, pagina * 24) + 1):
            info = "Libre<small>Disponible</small>"
            if i in activos:
                ident, fin = activos[i]
                info = f"Ocupado · #{ident}<small>Restan {reloj(fin - s.t)}</small>"
            estilo = "busy" if i in activos else ""
            tarjetas.append(
                f'<div class="channel {estilo}"><b>Canal {i:02}</b>{info}</div>'
            )
        st.markdown(
            '<div class="grid">' + "".join(tarjetas) + "</div>", unsafe_allow_html=True
        )
        st.subheader("Últimos eventos")
        if s.pos:
            st.dataframe(
                historial(m).iloc[max(0, s.pos - 6) : s.pos][::-1], hide_index=True
            )
        else:
            st.caption("Pulsa Siguiente para procesar la primera llegada.")

    reproducir()


def historial(m):
    return pd.DataFrame(
        m.eventos,
        columns=[
            "Tiempo (s)",
            "Evento",
            "Llamada",
            "Canal (0 = sin canal)",
            "Fin (s)",
            "Ocupados",
        ],
    )


def mostrar(c):
    s = st.session_state
    st.title("Central en funcionamiento")
    a, b, x, y = st.columns(4)
    tipo = a.selectbox("Finalizar por", ["Intentos", "Tiempo"], key="fin")
    cantidad = 150
    seg = None
    if tipo == "Intentos":
        cantidad = b.number_input("Llamadas", 1, 5000, 150)
    else:
        seg = b.number_input("Minutos", 0.01, 1440.0, 30.0) * 60
    sem = x.number_input("Semilla", 0, 2147483647, 42)
    azar = y.checkbox("Aleatoria")
    if st.button("Preparar secuencia") or "traza" not in s:
        try:
            generar(c, randbelow(2**31) if azar else sem, cantidad, seg)
        except ValueError as e:
            st.error(str(e))
            return
    m = s.traza
    st.caption(
        f"Secuencia preparada · semilla {s.semilla} · {m.intentos} intentos · sin calentamiento. Límite visual de 5.000 intentos."
    )
    controles(c, m)
    with st.expander("Resultado de la secuencia completa y descargas"):
        a, b = st.columns(2)
        with a:
            st.subheader("Ocupación en el tiempo")
            grafica(trazas(m, c.canales), "tiempo")
        with b:
            st.subheader("Resultado de llamadas")
            grafica(
                barras(
                    ["Aceptadas", "Bloqueadas"], [m.aceptadas, m.perdidas], "Llamadas"
                ),
                "aceptadas",
            )
        descargas(
            "historial",
            {
                "Eventos": historial(m),
                "Caso": pd.DataFrame([{**vars(c), "semilla": s.semilla}]),
            },
        )
