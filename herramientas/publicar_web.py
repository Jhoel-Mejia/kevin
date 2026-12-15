"""Empaqueta los mismos módulos de Python para el intérprete de Stlite."""

import json
from pathlib import Path

archivos = [Path("app.py"), Path(".streamlit/config.toml")]
for carpeta in ["assets", "telesim", "vistas"]:
    archivos.extend(
        x
        for x in Path(carpeta).iterdir()
        if x.is_file() and x.suffix in {".svg", ".css", ".py"}
    )
Path("docs").mkdir(exist_ok=True)
Path("docs/python.json").write_text(
    json.dumps(
        {x.as_posix(): x.read_text(encoding="utf8") for x in sorted(archivos)},
        ensure_ascii=False,
        indent=1,
    ),
    encoding="utf8",
)
