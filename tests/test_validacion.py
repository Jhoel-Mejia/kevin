import pytest

from telesim.casos import CASOS
from telesim.validacion import validar


def test_estadistica():
    res, datos, curva = validar(CASOS[0], 200, 5000, 6, 1800)
    assert len(datos) == 6 and len(curva) == 200
    assert res["Error (pp)"] < 2
    assert res["IC inferior (%)"] < res["Media (%)"] < res["IC superior (%)"]
    assert len({x["Semilla"] for x in datos}) == 6
    assert abs(res["Uso teórico (%)"] - res["Uso medido (%)"]) < 2


def test_poca_informacion():
    assert "insuficiente" in validar(CASOS[2], 10, 5, 3, 0)[0]["Diagnóstico"]
    with pytest.raises(ValueError):
        validar(CASOS[2], 10, 5, 3, 0, segundos=0.00001)
