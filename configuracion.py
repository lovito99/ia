"""Parámetros compartidos por el experimento y el informe."""

import json

from convertir_md import BASE


def cargar_parametros(respuestas=False, ruta=BASE / "parametros.json"):
    opciones = json.loads(ruta.read_text(encoding="utf-8"))
    tamano = opciones["tamano"]
    solapamiento = opciones["solapamiento"]
    if (type(tamano) is not int or type(solapamiento) is not int
            or not 0 <= solapamiento < tamano):
        raise ValueError("Se requiere 0 <= solapamiento < tamaño, ambos enteros.")
    if not -1 <= opciones["umbral"] <= 1:
        raise ValueError("El umbral debe estar entre -1 y 1.")
    if not respuestas:
        opciones.pop("generacion", None)
        return opciones

    gen = opciones["generacion"]
    for clave, limite in (("puerto", 65535), ("fragmentos", 3), ("max_tokens", 4096)):
        if type(gen[clave]) is not int or not 1 <= gen[clave] <= limite:
            raise ValueError(f"{clave} debe ser un entero entre 1 y {limite}.")
    if not 0 <= gen["temperatura"] <= 2:
        raise ValueError("La temperatura debe estar entre 0 y 2.")
    modelos = gen["modelos"]
    if (not isinstance(modelos, list) or not modelos
            or not all(isinstance(m, str) and m.strip() for m in modelos)
            or len(set(modelos)) != len(modelos)):
        raise ValueError("Indica una lista de modelos sin duplicados.")
    if not isinstance(gen["instruccion"], str) or not gen["instruccion"].strip():
        raise ValueError("Escribe una instrucción para el modelo.")
    return opciones
