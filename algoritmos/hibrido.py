from convertir_md import secciones

from .recursivo import recursivo
from .semantico import agrupar


def hibrido(
    texto: str, codificar, tamano: int = 500, umbral: float = 0.35
) -> list[str]:
    """Prioriza secciones, subdivide las largas y agrupa por afinidad."""
    unidades = []
    for seccion in secciones(texto):
        if len(seccion) > tamano:
            unidades.extend(recursivo(seccion, tamano, 0))
        else:
            unidades.append(seccion)
    return agrupar(unidades, codificar, tamano, umbral)
