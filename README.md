# TeleSim · Laboratorio de tráfico telefónico
Simulador educativo en español para dimensionar un grupo de troncales sin espera mediante Erlang-B. Emplea Python 3.12 y Streamlit. Los casos son hipotéticos. La central de emergencias es un ejercicio académico.

## Inicio
Descarga y descomprime el proyecto o clona este repositorio. Con Python 3.12, su módulo venv y pip instalados, abre **iniciar.bat** en Windows (con el lanzador py) o ejecuta **bash iniciar.sh** en Linux. La primera instalación descarga las dependencias. Para detener el servidor usa Ctrl+C.

Instalación manual en Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

En Windows usa `py -3.12 -m venv .venv` y activa con `.venv\Scripts\activate.bat` desde cmd. Mantén la terminal abierta. Después de instalar se puede ejecutar sin internet.

## Recorrido
1. Elige el escenario en la parte superior. En Inicio o Calculadora elige primero las unidades, edita y aplica los datos. Cambiar de escenario restaura sus valores base.
2. Compara bloqueo, utilización y capacidad mínima. Se suponen 30 canales por E1 PRI y una sesión por canal SIP. Se muestran totales, no una orden de compra.
3. En Simulación prepara una secuencia, avanza evento a evento o reproduce. El historial se exporta en la sección del resultado completo. Con tasa cero usa una ventana temporal.
4. En Sensibilidad exporta la tabla en CSV o Excel. El icono de cámara de cada gráfica descarga un PNG.
5. En Validación ejecuta un caso individual. Selecciona modo, tamaño, semilla y calentamiento. La demostración breve comienza vacía. El experimento conserva el estado al acabar el calentamiento, pero excluye el periodo inicial de los estimadores.

## Reproducción de resultados
Dentro del entorno activado utiliza los siguientes comandos.

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python experimentos.py
python control.py
```

Los experimentos escriben en resultados/experimentos. El primero compara 10H y 20H con las mismas semillas, 30 réplicas de 100.000 intentos por escenario. El segundo repite saturación con 100 semillas nuevas. La interfaz limita las réplicas a 50 por ejecución para moderar el costo en la nube. Los diagnósticos son orientativos. La variabilidad del muestreo puede excluir el valor teórico de un intervalo individual.

## Versión pública
[Ejecutar TeleSim en GitHub Pages](https://jhoel-mejia.github.io/kevin/). Esta edición carga Stlite, el intérprete de Python en el navegador y las dependencias por internet. La primera carga puede tardar. Para regenerar el paquete de la web después de cambiar los módulos, ejecutar `python herramientas/publicar_web.py`. Los datos de los experimentos académicos y los documentos personales no se incluyen en el despliegue.

Para regenerar los PNG tras ejecutar ambos lotes instala matplotlib y utiliza `python -m herramientas.figuras`. Las figuras se escriben en resultados/graficas y los diagramas en documentacion/diagramas.
