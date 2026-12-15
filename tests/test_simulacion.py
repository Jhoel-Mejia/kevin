import pytest

from telesim.casos import CASOS, Caso
from telesim.simulacion import simular


def test_repeticion():
    assert simular(CASOS[0], 23, 300) == simular(CASOS[0], 23, 300)


@pytest.mark.parametrize("c", CASOS)
def test_traza(c):
    m = simular(c, 44, 1000, registro=True)
    activas = {}
    for t, tipo, llamada, canal, fin, n in m.eventos:
        if tipo == "Aceptada":
            assert canal not in activas and fin >= t
            activas[canal] = llamada
        elif tipo == "Salida":
            assert activas.pop(canal) == llamada
        else:
            assert len(activas) == c.canales
        assert 0 <= len(activas) == n <= c.canales
    assert m.aceptadas + m.perdidas == m.intentos == 1000


def test_tiempo_sin_demanda():
    c = Caso("vacío", 0, 8, 2, 5)
    m = simular(c, 5, segundos=200)
    assert m.uso(2) == 0 and m.bloqueo is None
    with pytest.raises(ValueError):
        simular(c, 5)


def test_calentamiento(monkeypatch):
    # Llamada [1, 9], segunda llegada en 6. Medición [3, 11].
    tiempos = iter([1, 8, 5, 12])
    monkeypatch.setattr("random.Random.expovariate", lambda *args: next(tiempos))
    m = simular(Caso("prueba", 1, 1, 1, 1), 7, segundos=8, calor=3, registro=True)
    assert m.uso(1) == 0.75 and m.intentos == m.perdidas == 1
    assert [e[1] for e in m.eventos] == ["Inicial", "Bloqueada", "Salida"]
