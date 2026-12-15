"""Crea las figuras de la entrega a partir de los archivos experimentales."""

from pathlib import Path
import json
from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter
from matplotlib.patches import FancyBboxPatch, Ellipse
import numpy as np
from telesim.casos import CASOS
from telesim.erlang import erlang_b, capacidad
from telesim.simulacion import simular

Path("resultados/graficas").mkdir(parents=True, exist_ok=True)
Path("documentacion/diagramas").mkdir(parents=True, exist_ok=True)
base = Path("resultados/experimentos")


def leer(archivo):
    return json.loads((base / (archivo + ".json")).read_text(encoding="utf8"))


R = leer("resumen-10H")
navy = "#12364E"
teal = "#007B72"
blue = "#275DC4"
orange = "#BB4B18"
gray = "#526C80"
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "axes.labelcolor": navy,
        "text.color": navy,
        "xtick.color": gray,
        "ytick.color": gray,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#ADC2D0",
        "font.size": 13,
    }
)


def plot(t, x, y):
    fig, ax = plt.subplots(figsize=(10, 5.1))
    fig.subplots_adjust(top=0.83, bottom=0.17, left=0.11, right=0.96)
    fig.text(0.045, 0.915, t, weight="bold", fontsize=18)
    ax.set_xlabel(x, labelpad=8)
    ax.set_ylabel(y)
    ax.grid(axis="y", color="#DAE6ED", lw=0.85)
    ax.set_axisbelow(True)
    return ax


def guardar(i):
    plt.savefig(f"resultados/graficas/{i:02}.png", dpi=140)
    plt.close()


c = CASOS[0]
n = np.arange(20, 51)
B = np.array([erlang_b(30, int(i)) for i in n])
ax = plot("Umbral de capacidad del call center", "Canales simultáneos", "Bloqueo (%)")
ax.plot(n, B * 100, lw=3, color=blue)
ax.axhline(2, color=orange, ls="--")
ax.scatter([30, 39], [B[10] * 100, B[19] * 100], s=90, color=teal, zorder=3)
ax.text(30.5, 14.3, "Actual · 13,246 %")
ax.text(39, 5, "39 canales · 1,949 %", color=teal)
ax.set_ylim(0, 40)
guardar(1)
ax = plot("Efecto de la demanda con 30 canales", "Tráfico ofrecido (E)", "Bloqueo (%)")
x = np.arange(1, 101)
ax.plot(x, [100 * erlang_b(float(a), 30) for a in x], color=blue, lw=3)
ax.scatter(
    [30, 90], [R[0]["Teoría (%)"], R[3]["Teoría (%)"]], color=orange, s=80, zorder=3
)
ax.text(32, 10, "Demanda habitual")
ax.text(82, 68, "Pico", ha="right")
guardar(2)
m = simular(c, 42, 150, registro=True)
ax = plot(
    "Ocupación de la central durante la demostración",
    "Tiempo (min)",
    "Canales ocupados",
)
ax.step(
    [0] + [v[0] / 60 for v in m.eventos],
    [0] + [v[-1] for v in m.eventos],
    where="post",
    color=teal,
    lw=2,
)
ax.axhline(30, ls="--", color=orange)
ax.set_ylim(0, 33)
guardar(3)
ax = plot(
    "Convergencia del bloqueo en la primera réplica",
    "Intentos acumulados (miles)",
    "Bloqueo (%)",
)
x, y = zip(*leer("curva-1"))
ax.plot(np.array(x) / 1000, y, color=blue, lw=2.5, label="Simulación")
ax.axhline(R[0]["Teoría (%)"], ls="--", color=orange, label="Erlang-B")
ax.legend(frameon=False)
guardar(4)
ax = plot("Resultado de los 150 intentos de la demostración", "", "Intentos")
ax.bar_label(
    ax.bar(
        ["Aceptados", "Bloqueados"],
        [m.aceptadas, m.perdidas],
        color=[teal, orange],
        width=0.55,
    ),
    padding=5,
    weight="bold",
)
ax.set_ylim(0, 160)
guardar(5)
ax = plot(
    "Más canales reducen el porcentaje de ocupación",
    "Canales simultáneos",
    "Utilización (%)",
)
u = 3000 * (1 - B) / n
ax.plot(n, u, color=teal, lw=3)
for j in (10, 19):
    ax.scatter(n[j], u[j], color=blue, s=80, zorder=4)
    ax.text(n[j] + 0.6, u[j] + 1, f"{u[j]:.2f} %".replace(".", ","))
ax.set_ylim(50, 100)
guardar(6)
ax = plot(
    "Diferencia entre la simulación y Erlang-B",
    "Media menos teoría (puntos porcentuales)",
    "",
)
ax.figure.subplots_adjust(left=0.24, bottom=0.19)
ax.axvline(0, ls="--", color=gray)
for i, v in enumerate(R + [leer("control")]):
    ax.errorbar(
        v["Media (%)"] - v["Teoría (%)"],
        4 - i,
        xerr=v["IC superior (%)"] - v["Media (%)"],
        fmt="o",
        ms=9,
        color=orange if i == 3 else teal,
        capsize=6,
        lw=2.3,
    )
ax.set_yticks(
    [4, 3, 2, 1, 0],
    ["Call center", "Universidad", "Emergencias", "Saturación", "Control del pico"],
)
ax.set_ylim(-0.6, 4.6)
guardar(7)
ax = plot("Canales mínimos y capacidad instalada con E1", "", "Canales")
i = np.arange(4)
for x, tipo, col, v in [
    (i - 0.18, "SIP", blue, [capacidad(c)[0] for c in CASOS]),
    (i + 0.18, "E1 PRI", teal, [30 * capacidad(c)[1] for c in CASOS]),
]:
    ax.bar_label(ax.bar(x, v, 0.34, color=col, label=tipo), padding=3)
ax.legend(frameon=False)
ax.set_xticks(i, [c.nombre for c in CASOS])
ax.set_ylim(0, 143)
guardar(8)


def diagrama(num, title, bloques, enlaces):
    fig, ax = plt.subplots(figsize=(11, 4.6))
    ax.set_position([0.01, 0.01, 0.98, 0.98])
    ax.axis("off")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5)
    ax.text(0.25, 4.55, title, weight="bold", size=19)
    for i, (x, y, t) in enumerate(bloques):
        fc = navy if i == 0 else "#D6F1EB" if i % 2 else "#E4EDFE"
        pos = (
            Ellipse((x, y), 3.45, 1)
            if num == 7 and i
            else FancyBboxPatch(
                (x - 1.65, y - 0.48),
                3.3,
                0.96,
                boxstyle="round,pad=.015,rounding_size=.12",
            )
        )
        pos.set_facecolor(fc)
        pos.set_edgecolor("none")
        ax.add_patch(pos)
        ax.text(
            x,
            y,
            t,
            ha="center",
            va="center",
            color="white" if i == 0 else navy,
            weight="bold",
            size=12,
        )
    for origen, destino, et in enlaces:
        x, y = origen
        u, v = destino
        ax.annotate(
            "",
            xy=(u, v),
            xytext=(x, y),
            arrowprops=dict(arrowstyle="->", lw=1.7, color=teal),
        )
        if et:
            ax.text(
                (x + u) / 2 + (0.15 if x == u else 0),
                (y + v) / 2 + (0.12 if y == v else 0),
                et,
                color=teal,
                ha="left" if x == u else "center",
                size=11,
                weight="bold",
                bbox=dict(boxstyle="round,pad=.1", fc="white", ec="none"),
            )
    plt.savefig(f"documentacion/diagramas/{num:02}.png", dpi=135)
    plt.close()


def flujo(i, t, etiquetas, ramas):
    xy = [
        (1.95, 3.35),
        (6, 3.35),
        (10.05, 3.35),
        (1.95, 1.08),
        (6, 1.08),
        (10.05, 1.08),
    ]
    edges = []
    for a, b, k in ramas:
        x, y = xy[a]
        u, v = xy[b]
        dx = np.sign(u - x) * 1.67
        dy = np.sign(v - y) * 0.51
        if u == x and i == 4:
            x = u = x + (0.95 if b == 2 else -0.95)
        if i == 2 and a == 3:
            edges.extend(
                [
                    ((x - 0.8, y + 0.5), (x - 0.8, 2.45), ""),
                    ((x - 0.8, 2.45), (u + 1, 2.45), ""),
                    ((u + 1, 2.45), (u + 1, v - 0.5), ""),
                ]
            )
        else:
            edges.append(((x + dx, y + dy), (u - dx, v - dy), k))
    diagrama(i, t, [(x, y, e) for (x, y), e in zip(xy, etiquetas)], edges)


flujo(
    1,
    "Arquitectura de TeleSim",
    [
        "Estudiante",
        "Interfaz Streamlit",
        "Erlang-B",
        "CSV, Excel y PNG",
        "Validación",
        "Motor de eventos",
    ],
    [
        (0, 1, ""),
        (1, 2, ""),
        (1, 4, ""),
        (5, 4, ""),
        (4, 3, ""),
        (2, 4, ""),
        (1, 5, ""),
    ],
)
flujo(
    2,
    "Recurrencia de Erlang-B",
    [
        "Ingresar A y N",
        "B = 1, i = 0",
        "¿i < N?",
        "B = A B / (i + A B)",
        "i = i + 1",
        "Devolver B",
    ],
    [(0, 1, ""), (1, 2, ""), (2, 5, "No"), (2, 4, "Sí"), (4, 3, ""), (3, 2, "")],
)
flujo(
    3,
    "Procesamiento de un evento",
    [
        "Próximo instante",
        "Acumular área",
        "¿Es llegada?",
        "Asignar canal\no bloquear",
        "Comprobar\ndisponibilidad",
        "Liberar el canal",
    ],
    [(0, 1, ""), (1, 2, ""), (2, 5, "No"), (2, 4, "Sí"), (4, 3, "")],
)
flujo(
    4,
    "Búsqueda de capacidad",
    [
        "Ingresar A y Pb",
        "Probar n = 1",
        "¿B ≤ Pb?",
        "E1 = techo(n / 30)",
        "SIP = n",
        "Probar n + 1",
    ],
    [(0, 1, ""), (1, 2, ""), (2, 4, "Sí"), (4, 3, ""), (2, 5, "No"), (5, 2, "")],
)
diagrama(
    5,
    "Estados de un canal",
    [(2.5, 2.55, "Libre"), (9.5, 2.55, "Ocupado")],
    [
        ((4.15, 2.85), (7.85, 2.85), "Llamada admitida"),
        ((7.85, 2.2), (4.15, 2.2), "Fin de la llamada"),
    ],
)
fig, ax = plt.subplots(figsize=(11, 4.6))
ax.axis("off")
ax.set_xlim(-0.5, 3.5)
ax.set_ylim(0, 6)
for x, label in enumerate(["Generador", "Motor", "Canal único", "Contadores"]):
    ax.text(x, 5.5, label, ha="center", weight="bold", fontsize=14)
    ax.plot([x, x], [0.3, 5.2], ls="--", c="#9FB6C8")
for y, (a, b, t) in enumerate(
    [
        (0, 1, "Llega A"),
        (1, 2, "Asignar A"),
        (0, 1, "Llega B"),
        (1, 3, "B bloqueada"),
        (2, 1, "Termina A"),
        (1, 3, "Actualizar uso"),
    ]
):
    v = 4.65 - y * 0.83
    ax.annotate(
        "", xy=(b, v), xytext=(a, v), arrowprops=dict(arrowstyle="->", lw=2, color=teal)
    )
    ax.text((a + b) / 2, v + 0.11, t, ha="center", size=12)
fig.tight_layout()
plt.savefig("documentacion/diagramas/06.png", dpi=135)
plt.close()
diagrama(
    7,
    "Casos de uso del laboratorio",
    [
        (2, 2.5, "Estudiante"),
        (6.3, 3.65, "Editar escenario"),
        (6.3, 2.4, "Simular llamadas"),
        (6.3, 1.15, "Validar resultados"),
        (10.1, 3.65, "Dimensionar"),
        (10.1, 1.15, "Exportar"),
    ],
    [
        ((3.7, 2.7), (4.65, 3.6), ""),
        ((3.7, 2.5), (4.65, 2.4), ""),
        ((3.7, 2.32), (4.65, 1.15), ""),
        ((8, 3.65), (8.45, 3.65), ""),
        ((8, 1.15), (8.45, 1.15), ""),
    ],
)
print(m.aceptadas, m.perdidas, m.segundos)
