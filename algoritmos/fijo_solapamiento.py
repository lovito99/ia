from .fijo import fijo


def fijo_solapamiento(
    texto: str, tamano: int = 500, solapamiento: int = 50
) -> list[str]:
    return fijo(texto, tamano, solapamiento)
