"""Casos hipotéticos. H siempre está en segundos y Pb en porcentaje."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Caso:
    nombre: str
    tasa: float
    duracion: float
    canales: int
    objetivo: float

    def __post_init__(self):
        if not all(map(isfinite, (self.tasa, self.duracion, self.objetivo))):
            raise ValueError("Ingresa números finitos.")
        if (
            self.tasa < 0
            or self.duracion <= 0
            or self.canales < 1
            or not isinstance(self.canales, int)
        ):
            raise ValueError(
                "Revisa la tasa, la duración y la cantidad entera de canales."
            )
        if not 0 < self.objetivo < 100:
            raise ValueError(
                "El objetivo debe estar entre 0 y 100 %, sin incluir los extremos."
            )
        if self.trafico > 5000 or self.canales > 10000:
            raise ValueError("El laboratorio admite hasta 5.000 E y 10.000 canales.")

    @property
    def trafico(self):
        return self.tasa * self.duracion / 3600


CASOS = (
    Caso("Call center", 600, 180, 30, 2),
    Caso("Universidad", 240, 150, 20, 1),
    Caso("Emergencias", 120, 90, 10, 0.1),
    Caso("Saturación", 1800, 180, 30, 2),
)
MODOS = {"Rápida": (10000, 5), "Estándar": (100000, 10), "Exhaustiva": (100000, 30)}
