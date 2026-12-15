"""Construcción de archivos en memoria, independientes por sesión."""

from io import BytesIO

import pandas as pd


def excel(hojas):
    archivo = BytesIO()
    with pd.ExcelWriter(archivo, engine="xlsxwriter") as libro:
        for nombre, datos in hojas.items():
            datos.to_excel(libro, sheet_name=nombre, index=False)
            hoja = libro.sheets[nombre]
            hoja.freeze_panes(1, 0)
            hoja.set_column(0, len(datos.columns) - 1, 21)
            hoja.autofilter(0, 0, len(datos), len(datos.columns) - 1)
    return archivo.getvalue()
