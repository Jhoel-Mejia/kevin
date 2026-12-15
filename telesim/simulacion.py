"""Simulación M/M/N/N. El motor desconoce por completo la fórmula Erlang-B."""

from dataclasses import dataclass
from heapq import heappop, heappush
from math import inf, isfinite
from random import Random


@dataclass
class Muestra:
    intentos: int
    aceptadas: int
    segundos: float
    area: float
    eventos: list
    curva: list

    @property
    def perdidas(self):
        return self.intentos - self.aceptadas

    @property
    def bloqueo(self):
        return self.perdidas / self.intentos if self.intentos else None

    def uso(self, n):
        return self.area / (n * self.segundos) if self.segundos else None


def simular(
    c, semilla, intentos=10000, segundos=None, calor=0, registro=False, limite=2000000
):
    """Medir por intentos o segundos. El calentamiento conserva las llamadas activas.

    Solo en reproducción se guarda el detalle. Los eventos ocurridos antes de
    la medición se omiten, pero se registra el estado inicial de cada canal activo.
    """
    if segundos is None and (intentos < 1 or not c.tasa):
        raise ValueError(
            "Para medir por intentos se necesita demanda y un límite positivo."
        )
    if (
        calor < 0
        or not isfinite(calor)
        or segundos is not None
        and (segundos <= 0 or not isfinite(segundos))
    ):
        raise ValueError("Revisa la duración y el calentamiento.")
    azar = Random(semilla)
    tasa = c.tasa / 3600
    fin = calor + segundos if segundos is not None else inf
    llegada = azar.expovariate(tasa) if tasa else inf
    ocupados = []  # Elementos ordenados por (instante de salida, canal, llamada).
    libres = list(range(1, c.canales + 1))
    anterior = area = 0.0
    total = aceptadas = numero = 0
    eventos = []
    curva = []
    paso = max(1, int((intentos if segundos is None else segundos * tasa) / 200))
    while True:
        salida = ocupados[0][0] if ocupados else inf
        reloj = min(llegada, salida, fin)
        # La altura de cada rectángulo es la ocupación ANTES del evento.
        area += len(ocupados) * max(0, reloj - max(calor, anterior))
        if registro and anterior < calor <= reloj:
            for termina, canal, ident in sorted(ocupados):
                eventos.append(
                    (0.0, "Inicial", ident, canal, termina - calor, len(ocupados))
                )
        anterior = reloj
        if reloj >= fin:
            break
        medido = reloj >= calor
        if salida <= llegada:
            _, canal, ident = heappop(ocupados)
            heappush(libres, canal)
            tipo = "Salida"
            termina = reloj
        else:
            numero += 1
            if numero > limite:
                raise ValueError(
                    "Demasiados eventos. Reduce la duración, demanda o calentamiento."
                )
            ident = numero
            if medido:
                total += 1
            if libres:
                canal = heappop(libres)
                termina = reloj + azar.expovariate(1 / c.duracion)
                heappush(ocupados, (termina, canal, ident))
                tipo = "Aceptada"
                if medido:
                    aceptadas += 1
            else:
                canal = 0
                termina = reloj
                tipo = "Bloqueada"
            llegada = reloj + azar.expovariate(tasa)
            if medido and total % paso == 0:
                curva.append((total, 100 * (total - aceptadas) / total))
        if registro and medido:
            eventos.append(
                (reloj - calor, tipo, ident, canal, termina - calor, len(ocupados))
            )
        if segundos is None and total == intentos:
            break
    if total and (not curva or curva[-1][0] != total):
        curva.append((total, 100 * (total - aceptadas) / total))
    return Muestra(total, aceptadas, reloj - calor, area, eventos, curva)
