"""Evalúa la recuperación independiente de la segmentación elegida."""

from statistics import mean

import numpy as np

from convertir_md import secciones


def normalizar(texto):
    return " ".join(texto.split())


def evaluar(fragmentos, preguntas, similitudes, k=3):
    """Las filas son preguntas, las columnas son fragmentos."""
    if similitudes.shape != (len(preguntas), len(fragmentos)):
        raise ValueError(
            "La matriz de similitudes no coincide con las preguntas y fragmentos."
        )
    if not 1 <= k <= len(fragmentos):
        raise ValueError("K debe estar entre 1 y la cantidad de fragmentos.")

    textos = [normalizar(f) for f in fragmentos]
    detalles = []
    for caso, fila in zip(preguntas, similitudes):
        evidencia = normalizar(caso["evidencia"])
        relevantes = {i for i, f in enumerate(textos) if evidencia in f}
        orden = np.argsort(-fila, kind="stable").tolist()
        posicion = next((n for n, i in enumerate(orden, 1) if i in relevantes), None)
        detalles.append(
            {
                **caso,
                "primera_posicion": posicion,
                "relevantes": [i + 1 for i in sorted(relevantes)],
                "top": [
                    {
                        "fragmento": i + 1,
                        "coseno": round(float(fila[i]), 5),
                        "relevante": i in relevantes,
                    }
                    for i in orden[:k]
                ],
            }
        )

    posiciones = [d["primera_posicion"] for d in detalles]
    metricas = {
        "hit_1": mean(p == 1 for p in posiciones),
        f"hit_{k}": mean(p is not None and p <= k for p in posiciones),
        f"precision_{k}": mean(
            sum(f["relevante"] for f in d["top"]) / k for d in detalles
        ),
        "mrr": mean(1 / p if p else 0 for p in posiciones),
        "evidencias_divididas": posiciones.count(None),
    }
    return metricas, detalles


def medir_fragmentos(texto, fragmentos):
    apartados = [normalizar(s) for s in secciones(texto) if s.startswith("## ")]
    textos = [normalizar(f) for f in fragmentos]
    completas = sum(any(a in f for f in textos) for a in apartados)
    return {
        "fragmentos": len(fragmentos),
        "media_caracteres": mean(map(len, fragmentos)),
        "max_caracteres": max(map(len, fragmentos)),
        "secciones_completas": completas,
        "integridad": completas / len(apartados) if apartados else None,
    }
