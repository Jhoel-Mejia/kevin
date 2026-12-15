"""Figuras de Plotly y sus datos de origen."""

import pandas as pd
import plotly.graph_objects as go

from .erlang import capacidad, erlang_b, serie

AZUL = "#235ed3"
VERDE = "#008477"
NARANJA = "#ce541e"


def base(fig, x, y):
    fig.update_layout(
        height=320,
        margin=dict(t=32, r=20, b=38, l=30),
        template="plotly_white",
        font=dict(color="#425c76", size=12),
        xaxis_title=x,
        yaxis_title=y,
        legend=dict(orientation="h", y=1.16),
        hovermode="x unified",
        paper_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_yaxes(gridcolor="#e6edf2", rangemode="tozero")
    fig.update_xaxes(showgrid=False)
    return fig


def linea(x, y, nombre, color=AZUL):
    return go.Figure(
        go.Scatter(
            x=x,
            y=y,
            name=nombre,
            mode="lines",
            line=dict(width=3, color=color),
            fill="tozeroy",
            fillcolor="rgba(40,110,190,.065)",
        )
    )


def tabla(c):
    m, _ = capacidad(c)
    p = serie(c.trafico, max(m, c.canales) + max(5, int(m * 0.15)))
    return pd.DataFrame(
        [
            {
                "Canales": i,
                "Bloqueo (%)": 100 * b,
                "Uso (%)": 100 * c.trafico * (1 - b) / i,
                "Cumple": b <= c.objetivo / 100,
            }
            for i, b in enumerate(p)
            if i
        ]
    )


def sensibilidad(c, datos, uso=False):
    m, _ = capacidad(c)
    inferior = max(1, min(m, c.canales) - max(5, int(m * 0.23)))
    col = "Uso (%)" if uso else "Bloqueo (%)"
    vista = datos.loc[datos.Canales >= inferior]
    fig = linea(vista.Canales, vista[col], col, VERDE if uso else AZUL)
    if not uso:
        fig.add_hline(
            y=c.objetivo,
            line_dash="dot",
            line_color=NARANJA,
            annotation_text=f"Meta {c.objetivo:g} %",
            annotation_position="top left",
        )
    for n, nombre, color in [(c.canales, "Actual", AZUL), (m, "Mínimo", VERDE)]:
        fig.add_scatter(
            x=[n],
            y=[datos.iloc[n - 1][col]],
            mode="markers",
            marker=dict(size=12, color=color, line=dict(color="white", width=2)),
            name=f"{nombre} · {n}",
        )
    return base(fig, "Canales", col)


def demanda(c):
    x = [max(1, c.trafico) * i / 50 for i in range(101)]
    return base(
        linea(x, [100 * erlang_b(a, c.canales) for a in x], "Bloqueo"),
        "Tráfico ofrecido (E)",
        "Bloqueo (%)",
    )


def barras(x, y, nombre):
    return base(
        go.Figure(
            go.Bar(
                x=x,
                y=y,
                text=y,
                textposition="auto",
                marker_color=[AZUL, VERDE, NARANJA][: len(x)],
            )
        ),
        "",
        nombre,
    )


def trazas(m, n):
    x = [0] + [v[0] for v in m.eventos] + [m.segundos]
    y = [0] + [v[-1] for v in m.eventos]
    fig = linea(x, y + [y[-1]], "Ocupados", VERDE)
    fig.update_traces(line_shape="hv")
    fig.add_hline(y=n, line_dash="dot", line_color=NARANJA)
    return base(fig, "Segundos", "Canales ocupados")


def convergencia(curva, ref):
    fig = linea(*zip(*curva), "Medición")
    fig.add_hline(y=ref, line_dash="dash", line_color=VERDE, annotation_text="Erlang-B")
    return base(fig, "Intentos · réplica 1", "Bloqueo acumulado (%)")


def intervalo(r):
    valor = r["Media (%)"]
    fig = go.Figure()
    for i, (nombre, color, y) in enumerate(
        [("Erlang-B", VERDE, r["Teoría (%)"]), ("Simulación", AZUL, valor)]
    ):
        fig.add_scatter(
            x=[nombre],
            y=[y],
            name=nombre,
            mode="markers",
            marker=dict(size=13, color=color),
            error_y=dict(
                type="data", array=[r["IC superior (%)"] - valor if i else 0], width=12
            ),
        )
    return base(fig, "", "Bloqueo (%)")
