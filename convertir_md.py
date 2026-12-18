"""Convierte las indicaciones numeradas de la clínica a Markdown."""

import re
from pathlib import Path

from pypdf import PdfReader

BASE = Path(__file__).resolve().parent
PDF = BASE / "ins_pacientes.pdf"


def cargar_paginas(ruta: Path = PDF) -> list[str]:
    paginas = [p.extract_text(extraction_mode="layout") for p in PdfReader(ruta).pages]
    if not paginas or any(not p.strip() for p in paginas):
        raise ValueError(
            "El PDF tiene páginas sin texto extraíble. Comprueba si requiere OCR."
        )
    return paginas


def a_markdown(paginas: list[str]) -> str:
    # En modo layout, las líneas de un mismo párrafo no tienen un renglón vacío.
    bloques = re.split(r"\n\s*\n", "\n\n".join(paginas).strip())
    titulo, *parrafos = [" ".join(b.split()) for b in bloques]
    # El título está impreso dos veces en la misma posición en este PDF.
    titulo = re.sub(r"^(.+?)\s*\1$", r"\1", titulo)
    salida = [f"# {titulo}"]
    for parrafo in parrafos:
        if re.match(r"^\d+\.\s", parrafo):
            parrafo = f"## {parrafo}"
        salida.append(parrafo)
    return "\n\n".join(salida) + "\n"


def secciones(texto: str) -> list[str]:
    return [s for s in re.split(r"\n\n(?=## )", texto.strip()) if s]


def convertir(ruta: Path = PDF) -> str:
    texto = a_markdown(cargar_paginas(ruta))
    ruta.with_suffix(".md").write_text(texto, encoding="utf-8")
    return texto


if __name__ == "__main__":
    convertir()
    print(f"Markdown guardado en {PDF.with_suffix('.md')}")
