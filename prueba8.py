"""Ejemplo 8. Inspeccionar el corte recursivo del Markdown."""

from algoritmos.recursivo import recursivo
from convertir_md import PDF, convertir


if __name__ == "__main__":
    fragmentos = recursivo(convertir(), tamano=500, solapamiento=50)
    print(f"{PDF.name} · {len(fragmentos)} fragmentos")
    for numero, fragmento in enumerate(fragmentos, 1):
        print(f"\nFragmento {numero} ({len(fragmento)} caracteres)")
        print("-" * 60)
        print(fragmento)
