"""Cada réplica genera un estimador. La unidad de análisis es la réplica."""

import numpy as np
from scipy.stats import t

from .erlang import erlang_b
from .simulacion import simular


def validar(c, base, intentos, replicas, calor, segundos=None, avance=None):
    if replicas < 2:
        raise ValueError("Se necesitan al menos dos réplicas.")
    filas = []
    for i in range(replicas):
        # Secuencias reproducibles distintas, sin almacenar trazas de millones de eventos.
        s = base + i
        m = simular(c, s, intentos, segundos, calor)
        filas.append(
            {
                "Semilla": s,
                "Intentos": m.intentos,
                "Aceptadas": m.aceptadas,
                "Bloqueadas": m.perdidas,
                "Bloqueo (%)": m.bloqueo * 100 if m.intentos else None,
                "Uso (%)": 100 * m.uso(c.canales),
                "Tiempo (s)": m.segundos,
            }
        )
        if avance:
            avance((i + 1) / replicas)
        if i == 0:
            curva = m.curva
    if any(f["Intentos"] == 0 for f in filas):
        raise ValueError("Hay réplicas sin llamadas. Aumenta la duración o la tasa.")
    valores = [f["Bloqueo (%)"] for f in filas]
    media = float(np.mean(valores))
    desvio = float(np.std(valores, ddof=1))
    margen = float(t.ppf(0.975, replicas - 1) * desvio / np.sqrt(replicas))
    referencia = 100 * erlang_b(c.trafico, c.canales)
    error = abs(media - referencia)
    if (
        sum(f["Bloqueadas"] for f in filas) < 30
        or desvio == 0
        or margen > max(0.01, 0.2 * referencia)
    ):
        diagnostico = "Precisión insuficiente. Aumenta los intentos o las réplicas."
    elif error <= margen:
        diagnostico = "Compatible. El intervalo del 95 % contiene la referencia."
    else:
        diagnostico = "Revisar. La referencia cae fuera del intervalo. Repite con otra semilla y revisa el calentamiento."
    resumen = {
        "Caso": c.nombre,
        "Teoría (%)": referencia,
        "Media (%)": media,
        "Desvío (pp)": desvio,
        "IC inferior (%)": media - margen,
        "IC superior (%)": media + margen,
        "Error (pp)": error,
        "Error relativo (%)": 100 * error / referencia if referencia else None,
        "Uso teórico (%)": 100 * c.trafico * (1 - referencia / 100) / c.canales,
        "Uso medido (%)": float(np.mean([f["Uso (%)"] for f in filas])),
        "Calentamiento (s)": calor,
        "Diagnóstico": diagnostico,
    }
    return resumen, filas, curva
