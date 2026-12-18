import re

from .recursivo import recursivo


def oracion(texto: str, tamano: int = 500) -> list[str]:
    """Une cada encabezado a su primera oración y respeta los correos."""
    partes = []
    for seccion in re.split(r"\n\n(?=## )", texto.strip()):
        titulo, _, cuerpo = seccion.partition("\n\n")
        if titulo.startswith("#") and cuerpo:
            frases = re.split(r"(?<=[.!?])\s+|\n\n", cuerpo)
            frases[0] = titulo + "\n\n" + frases[0]
        else:
            frases = re.split(r"(?<=[.!?])\s+|\n\n", seccion)
        for frase in frases:
            if frase:
                partes.extend(recursivo(frase, tamano, 0) if len(frase) > tamano else [frase])
    return partes
