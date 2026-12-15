import pytest

from telesim.casos import CASOS, Caso
from telesim.erlang import capacidad, erlang_b, serie


@pytest.mark.parametrize("c,m,e", list(zip(CASOS, [39, 18, 10, 103], [2, 1, 1, 4])))
def test_minimo(c, m, e):
    assert capacidad(c) == (m, e)
    assert erlang_b(c.trafico, m) <= c.objetivo / 100 < erlang_b(c.trafico, m - 1)


@pytest.mark.parametrize("n,e", [(30, 1), (31, 2)])
def test_salto(n, e):
    meta = 50 * (erlang_b(30, n - 1) + erlang_b(30, n))
    assert capacidad(Caso("salto", 600, 180, 30, meta)) == (n, e)


def test_monotonia():
    p = serie(80, 120)
    assert all(a > b for a, b in zip(p, p[1:]))
