"""Contraste independiente de saturación, conservando el resultado original."""

import json
from pathlib import Path

import pandas as pd

from telesim.casos import CASOS
from telesim.validacion import validar

if __name__ == "__main__":
    carpeta = Path("resultados/experimentos")
    carpeta.mkdir(parents=True, exist_ok=True)
    res, filas, _ = validar(CASOS[3], 81001, 100000, 100, 1800)
    print(res)
    (carpeta / "control.json").write_text(
        json.dumps(res, ensure_ascii=False, indent=2), encoding="utf8"
    )
    pd.DataFrame(filas).to_csv(carpeta / "control.csv", index=False)
