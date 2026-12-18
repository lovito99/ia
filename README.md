# Comparación de seis métodos de fragmentación para RAG

El experimento mide qué método permite recuperar mejor las indicaciones de una clínica. Parte de un PDF de una página, lo convierte a Markdown y busca la evidencia de diez preguntas. Evalúa la recuperación de pasajes antes de generar respuestas.

## Ejecución

Desde la raíz del proyecto, prepara el entorno una sola vez con uv y Bash.

```bash
uv venv --python 3.12 --seed .venv
.venv/bin/python -m pip install -r requirements.txt
```

Si ya tienes el entorno instalado, ejecuta directamente el experimento.

```bash
.venv/bin/python main.py
```

El primer inicio descarga unos 122 MiB de Hugging Face para el modelo multilingüe MiniLM. La inferencia se ejecuta en CPU. El PDF y las preguntas se procesan localmente. Con el modelo en caché puedes ejecutar `HF_HUB_OFFLINE=1 .venv/bin/python main.py`.

Abre [el resumen](resultados/resumen.md) en la vista previa de Markdown para comparar los métodos y consultar la posición de cada respuesta. [El CSV](resultados/metricas.csv) incluye tamaños y tiempos. [El detalle JSON](resultados/detalle.json) contiene los fragmentos, las referencias y los tres primeros resultados por consulta. Los números de fragmento empiezan en 1.

Cada ejecución vuelve a generar `ins_pacientes.md` y los tres archivos locales de `resultados/`. El PDF original se conserva. Para cambiar las referencias, edita [preguntas.json](preguntas.json). Cada evidencia debe aparecer literalmente en el documento una vez normalizados los espacios.

## Cómo se forman los fragmentos

Los seis métodos reciben el mismo Markdown y un límite de 500 caracteres. El conversor está adaptado al título duplicado y los apartados numerados de este PDF.

| Método | Regla de corte |
|---|---|
| Fijo | Avanza 500 caracteres por vez. |
| Fijo con solapamiento | Avanza 450 y repite 50 caracteres entre ventanas completas. |
| Por oración | Usa puntuación final o separación de párrafos. Conserva cada título con la primera frase. |
| Recursivo | Prioriza apartados, párrafos, líneas, palabras y caracteres. Admite hasta 50 caracteres de solapamiento. |
| Semántico | Agrupa oraciones vecinas si su similitud coseno es al menos 0,35 y caben juntas. |
| Híbrido | Separa por encabezados, divide recursivamente los apartados largos y aplica el mismo umbral semántico a los bloques vecinos. |

El umbral de 0,35 es un parámetro experimental. Para buscar, se promedian los vectores de los tokens de cada texto, se normalizan y se ordenan los fragmentos por similitud coseno con la pregunta. Las referencias solo se usan para evaluar el orden obtenido.

## Cómo interpretar los resultados

- **Hit@1 y Hit@3** indican la proporción de preguntas con evidencia completa en el primer resultado o entre los tres primeros, respectivamente.
- **Precisión@3** mide qué proporción de esos tres fragmentos contiene la evidencia. Con un único fragmento relevante por consulta, el máximo es 33,3 %.
- **MRR** promedia el inverso de la primera posición relevante en la lista completa. Si ningún fragmento conserva la evidencia, la pregunta aporta cero.
- **Integridad** cuenta cuántos de los 11 apartados, incluido el encabezado, se conservan completos dentro de algún fragmento.
- **Tiempos** separan el corte de la codificación de fragmentos y búsqueda. Excluyen la carga del modelo y la codificación común de preguntas. Una sola ejecución sirve como referencia aproximada.

La evaluación exige el pasaje completo, aunque una respuesta parcial pudiera ser útil. Cada pregunta equivale a diez puntos porcentuales de Hit@1. Conviene repetir la comparación con más documentos antes de generalizar los resultados.

## Ejemplos y pruebas

```bash
.venv/bin/python prueba7.py      # Muestra los primeros 500 caracteres extraídos
.venv/bin/python convertir_md.py # Regenera el Markdown
.venv/bin/python prueba8.py      # Muestra los cortes recursivos
.venv/bin/python -m unittest -v  # Pruebas locales sin descargar el modelo
```
