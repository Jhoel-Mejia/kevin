import streamlit as st

from telesim.exportacion import excel


def fmt(x, d=2):
    if 0 < abs(x) < 10 ** (-d):
        return f"{x:.2e}".replace(".", ",")
    return f"{x:,.{d}f}".translate(str.maketrans(",.", ".,"))


def grafica(fig, clave):
    st.plotly_chart(
        fig,
        theme=None,
        key=clave,
        config={
            "displaylogo": False,
            "displayModeBar": "hover",
            "toImageButtonOptions": {
                "format": "png",
                "filename": "TeleSim-" + clave,
                "scale": 2,
            },
        },
    )


def descargas(nombre, hojas):
    col1, col2 = st.columns(2)
    datos = next(iter(hojas.values()))
    col1.download_button(
        "Descargar CSV",
        datos.to_csv(index=False).encode("utf-8-sig"),
        nombre + ".csv",
        "text/csv",
        key=nombre + "csv",
        on_click="ignore",
    )
    col2.download_button(
        "Descargar Excel",
        excel(hojas),
        nombre + ".xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key=nombre + "xls",
        on_click="ignore",
    )


def reloj(t):
    return f"{int(t // 3600):02}:{int(t % 3600 // 60):02}:{int(t % 60):02}"
