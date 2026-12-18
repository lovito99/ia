"""Ejemplo 7. Cargar un PDF y ver los primeros 500 caracteres."""

from convertir_md import cargar_paginas


if __name__ == "__main__":
    paginas = cargar_paginas()
    print(f"Páginas cargadas: {len(paginas)}")
    print("Primeros 500 caracteres sin limpiar:")
    print(paginas[0][:500])
