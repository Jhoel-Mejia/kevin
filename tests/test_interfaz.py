"""Comprueba que las cinco secciones admiten interacción sin un navegador."""

from io import BytesIO

import pandas as pd
from streamlit.testing.v1 import AppTest

from telesim.exportacion import excel


def test_interfaz():
    a = AppTest.from_file("app.py", default_timeout=25).run()
    assert len(a.tabs) == 5 and len(a.metric) == 3
    a.selectbox[0].select("Universidad").run()
    assert a.session_state["caso"].canales == 20
    a.number_input[2].set_value(18)
    a.button[0].click().run()
    assert a.session_state["caso"].canales == 18
    for titulo in ["Calculadora", "Sensibilidad", "Simulación", "Validación"]:
        a.session_state["seccion"] = titulo
        a.run()
        assert not a.exception
        if titulo == "Simulación":
            # AppTest no conserva la pestaña activa al enviar un botón.
            a.session_state["seccion"] = titulo
            a.button[3].click().run()
            assert a.session_state["pos"] == 1
        if titulo == "Validación":
            a.session_state["seccion"] = titulo
            a.button[0].click().run()
            assert len(a.session_state["informe"][0][1]) == 5
        assert not a.exception


def test_excel():
    archivo = excel({"Prueba": pd.DataFrame([{"Canales": 39}])})
    assert pd.read_excel(BytesIO(archivo)).iloc[0, 0] == 39
