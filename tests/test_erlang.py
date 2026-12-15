import pytest

from telesim.casos import CASOS, Caso
from telesim.erlang import erlang_b, indicadores, tradicional


@pytest.mark.parametrize(
    "a,n,b",
    [(0, 3, 0), (1, 1, 0.5), (2, 2, 0.4), (10, 0, 1), (30, 30, 0.13245979049117947)],
)
def test_ambos_metodos(a, n, b):
    assert erlang_b(a, n) == pytest.approx(b)
    assert tradicional(a, n) == pytest.approx(b)


def test_unidades():
    assert CASOS[0].trafico == 30
    assert Caso("prueba", 10 * 60, 3 * 60, 30, 2).trafico == 30


@pytest.mark.parametrize(
    "datos",
    [
        (-1, 100, 1, 2),
        (3, 0, 2, 2),
        (4, 2, 0, 2),
        (5, 10, 2, 0),
        (5, 10, 2, 100),
        (1, 1, 1.2, 5),
    ],
)
def test_invalido(datos):
    with pytest.raises(ValueError):
        Caso("prueba", *datos)


def test_balance():
    for c in CASOS:
        x = indicadores(c)
        assert x["Perdido (E)"] + x["Cursado (E)"] == pytest.approx(c.trafico)
        assert x["Aceptadas/h"] + x["Bloqueadas/h"] == pytest.approx(c.tasa)
        assert 0 <= x["Uso (%)"] <= 100
