from .oracion import oracion


def agrupar(unidades, codificar, tamano, umbral):
    """Une unidades contiguas si su similitud coseno alcanza el umbral."""
    if not unidades:
        return []
    vectores = codificar(unidades)
    grupos = [unidades[0]]
    for i, unidad in enumerate(unidades[1:], 1):
        candidato = grupos[-1] + "\n\n" + unidad
        if len(candidato) <= tamano and vectores[i - 1] @ vectores[i] >= umbral:
            grupos[-1] = candidato
        else:
            grupos.append(unidad)
    return grupos


def semantico(
    texto: str, codificar, tamano: int = 500, umbral: float = 0.35
) -> list[str]:
    return agrupar(oracion(texto, tamano), codificar, tamano, umbral)
