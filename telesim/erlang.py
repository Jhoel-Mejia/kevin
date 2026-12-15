"""Modelo de pérdidas. Todas las probabilidades internas son fracciones."""

from math import ceil, factorial, fsum, isfinite


def serie(a, n):
    """Devuelve el bloqueo desde cero hasta n canales en una sola pasada."""
    if not isfinite(a) or a < 0 or not isinstance(n, int) or n < 0:
        raise ValueError(
            "Se requiere tráfico no negativo y canales enteros no negativos."
        )
    valores = [1.0]
    for i in range(1, n + 1):
        producto = a * valores[-1]
        valores.append(producto / (i + producto))
    return valores


def erlang_b(a, n):
    return serie(a, n)[-1]


def tradicional(a, n):
    """Cálculo directo para cotejar valores que admiten potencias pequeñas."""
    if not 0 <= n <= 120 or not 0 <= a <= 200:
        raise ValueError("Verificación directa limitada a 120 canales y 200 E.")
    pesos = [float(a) ** i / factorial(i) for i in range(n + 1)]
    return pesos[-1] / fsum(pesos)


def minimo(a, objetivo):
    """Busca el primer entero positivo que cumple la meta, sin redondeo."""
    if not 0 < objetivo < 1 or not 0 <= a <= 5000:
        raise ValueError("Tráfico u objetivo fuera de rango.")
    b = 1.0
    n = 0
    while b > objetivo:
        n += 1
        b = a * b / (n + a * b)
    return n


def capacidad(c):
    m = minimo(c.trafico, c.objetivo / 100)
    return m, ceil(m / 30)


def indicadores(c, n=None):
    n = c.canales if n is None else n
    a = c.trafico
    b = erlang_b(a, n)
    cursado = a * (1 - b)
    return {
        "Canales": n,
        "Bloqueo (%)": 100 * b,
        "Uso (%)": 100 * cursado / n,
        "Ofrecido (E)": a,
        "Cursado (E)": cursado,
        "Perdido (E)": a * b,
        "Aceptadas/h": c.tasa * (1 - b),
        "Bloqueadas/h": c.tasa * b,
        "Libres promedio": n - cursado,
    }
