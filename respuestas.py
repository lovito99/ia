"""Generación opcional con la API local compatible con llama.cpp."""

import json
from urllib.error import URLError
from urllib.request import Request, urlopen


def consultar(api, ruta, datos=None):
    cuerpo = json.dumps(datos).encode() if datos is not None else None
    peticion = Request(api + ruta, cuerpo, {"Content-Type": "application/json"})
    try:
        with urlopen(peticion, timeout=120) as respuesta:
            return json.load(respuesta)
    except (URLError, TimeoutError, ValueError) as error:
        raise RuntimeError(f"Revisa el servidor local en {api}. {error}") from error


def responder(api, opciones, modelo, pregunta, contexto):
    datos = consultar(api, "/chat/completions", {
        "model": modelo,
        "messages": [
            {"role": "system", "content": opciones["instruccion"]},
            {"role": "user", "content": f"{contexto}\n\nSegún el texto, {pregunta}"},
        ],
        "temperature": opciones["temperatura"],
        "max_tokens": opciones["max_tokens"],
    })
    try:
        texto = datos["choices"][0]["message"]["content"]
    except (KeyError, TypeError, IndexError) as error:
        raise RuntimeError(f"Respuesta inesperada de {modelo}.") from error
    if not isinstance(texto, str) or not texto.strip():
        raise RuntimeError(f"Respuesta vacía de {modelo}.")
    return texto.strip()


def generar(detalles, opciones):
    api = f"http://127.0.0.1:{opciones['puerto']}/v1"
    modelos = opciones["modelos"]
    try:
        disponibles = {m["id"] for m in consultar(api, "/models")["data"]}
    except (KeyError, TypeError) as error:
        raise RuntimeError(f"Lista de modelos inesperada en {api}.") from error
    for modelo in modelos:
        if modelo not in disponibles:
            raise RuntimeError(f"{modelo} no está disponible en {api}.")
    for metodo, resultado in detalles.items():
        print(f"Generando respuestas para {metodo}…", flush=True)
        for caso in resultado["consultas"]:
            contexto = "\n---\n".join(
                resultado["fragmentos"][item["fragmento"] - 1]
                for item in caso["top"][:opciones["fragmentos"]]
            )
            caso["respuestas"] = {
                modelo: responder(api, opciones, modelo, caso["pregunta"], contexto)
                for modelo in modelos
            }
