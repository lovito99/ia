def fijo(texto: str, tamano: int = 500, solapamiento: int = 0) -> list[str]:
    """Avanza por caracteres y termina al alcanzar el final del texto."""
    if not 0 <= solapamiento < tamano:
        raise ValueError("Se requiere 0 <= solapamiento < tamaño.")
    partes = []
    for inicio in range(0, len(texto), tamano - solapamiento):
        partes.append(texto[inicio : inicio + tamano])
        if inicio + tamano >= len(texto):
            break
    return partes
