"""Ejecutar desde la raíz con python experimentos.py para repetir la validación."""

import json
from pathlib import Path

import pandas as pd

from telesim.casos import CASOS
from telesim.erlang import capacidad, indicadores
from telesim.validacion import validar


def ejecutar():
    carpeta = Path("resultados/experimentos")
    carpeta.mkdir(parents=True, exist_ok=True)
    for factor in (10, 20):
        resumenes = []
        with pd.ExcelWriter(
            carpeta / f"validacion-{factor}H.xlsx", engine="xlsxwriter"
        ) as libro:
            for i, c in enumerate(CASOS):
                resumen, filas, curva = validar(
                    c, 27001 + i * 100, 100000, 30, factor * c.duracion
                )
                resumenes.append(resumen)
                print(resumen, flush=True)
                tabla = pd.DataFrame(filas)
                tabla.to_csv(carpeta / f"caso-{i + 1}-{factor}H.csv", index=False)
                tabla.to_excel(libro, sheet_name=c.nombre, index=False)
                if factor == 10:
                    (carpeta / f"curva-{i + 1}.json").write_text(json.dumps(curva))
            pd.DataFrame(resumenes).to_excel(
                libro, sheet_name="Comparación", index=False
            )
            pd.DataFrame(
                [
                    {
                        "Caso": c.nombre,
                        "Llamadas/h": c.tasa,
                        "H (s)": c.duracion,
                        "Meta (%)": c.objetivo,
                        **indicadores(c),
                        "SIP": capacidad(c)[0],
                        "E1": capacidad(c)[1],
                    }
                    for c in CASOS
                ]
            ).to_excel(libro, sheet_name="Parámetros", index=False)
        (carpeta / f"resumen-{factor}H.json").write_text(
            json.dumps(resumenes, ensure_ascii=False, indent=2), encoding="utf-8"
        )


if __name__ == "__main__":
    ejecutar()
