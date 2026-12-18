# Comparación de seis métodos de fragmentación para RAG

El experimento mide qué método permite recuperar mejor las indicaciones de una clínica. Parte de un PDF de una página, lo convierte a Markdown y busca la evidencia de diez preguntas. Evalúa la recuperación de pasajes antes de generar respuestas.

## Llama 3.2 1B desde la terminal

En este equipo puedes usar la API desde cualquier carpeta, sin activar `.venv` ni usar una clave.

**1. Inicia el servidor** después de reiniciar el equipo o si lo detuviste.

```bash
systemctl --user start llama-local
curl -fs --retry 10 --retry-connrefused --retry-delay 1 http://127.0.0.1:8080/health | jq -re .status || echo "Revisa el estado del servicio"
```

Cuando veas `ok`, puedes consultar el modelo en la misma terminal.

**2. Haz una pregunta.** Cambia el texto de `content` para hacer otra consulta.

```bash
curl -fsS http://127.0.0.1:8080/v1/chat/completions --json '{
  "model": "llama-3.2-1b",
  "messages": [{"role": "user", "content": "¿Cuál es la capital del Perú? Responde solo con el nombre."}],
  "temperature": 0
}' | jq -r '.choices[0].message.content'
```

La respuesta esperada es `Lima`. Para ver el JSON completo, quita la parte que empieza con `| jq`. También puedes abrir el [chat local](http://127.0.0.1:8080/).

**3. Detén el servidor** cuando termines.

```bash
systemctl --user stop llama-local
```

Si la API no responde, revisa el servicio con `systemctl --user status llama-local --no-pager`.

## Ejecutar el experimento con MiniLM

`main.py` evalúa la recuperación de fragmentos de forma independiente. Puedes ejecutarlo con Llama apagado. Las consultas a la API solo incluyen el texto que le envías.

Desde la raíz del proyecto, prepara el entorno una sola vez con uv y Bash.

```bash
uv venv --python 3.12 --seed .venv
.venv/bin/python -m pip install -r requirements.txt
```

Si ya tienes el entorno instalado, ejecuta directamente el experimento.

```bash
.venv/bin/python main.py
```

El primer inicio descarga unos 122 MiB de Hugging Face para el modelo multilingüe MiniLM. La inferencia se ejecuta en CPU. El PDF y las preguntas se procesan localmente. Una vez descargado el modelo, puedes ejecutar `HF_HUB_OFFLINE=1 .venv/bin/python main.py`.

### Reutilizar MiniLM en otros proyectos

El modelo se guarda fuera del repositorio en `~/ai/modelos/paraphrase-multilingual-MiniLM-L12-v2/`. La variable de entorno `MINILM_DIR` permite elegir otra carpeta para este proyecto.

Desde cualquier proyecto con `tokenizers` y `onnxruntime` instalados, puedes cargar los mismos archivos directamente.

```python
from pathlib import Path
from tokenizers import Tokenizer
import onnxruntime as ort

ruta = Path.home() / "ai" / "modelos" / "paraphrase-multilingual-MiniLM-L12-v2"
tokenizador = Tokenizer.from_file(str(ruta / "tokenizer.json"))
sesion = ort.InferenceSession(
    str(ruta / "onnx/model_quint8_avx2.onnx"), providers=["CPUExecutionProvider"]
)
```

Para obtener los mismos vectores de 384 dimensiones, sigue el ejemplo de [embeddings.py](embeddings.py), que promedia los vectores de los tokens sin relleno y normaliza el resultado.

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
