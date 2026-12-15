@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -3.12 -m venv .venv
  if errorlevel 1 goto fallo
)
.venv\Scripts\python.exe -c "import streamlit,pandas,scipy,numpy,plotly,xlsxwriter" 2>nul
if errorlevel 1 (
  .venv\Scripts\python.exe -m pip install -r requirements.txt
  if errorlevel 1 goto fallo
)
.venv\Scripts\python.exe -m streamlit run app.py
if errorlevel 1 goto fallo
exit /b 0
:fallo
echo Verifica que Python 3.12 y el iniciador py esten instalados. La primera instalacion necesita internet.
pause
exit /b 1
