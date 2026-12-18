"""Ejecuta los seis algoritmos sobre el mismo Markdown y las mismas preguntas."""

import csv
import json
from time import perf_counter

from algoritmos.fijo import fijo
from algoritmos.fijo_solapamiento import fijo_solapamiento
from algoritmos.hibrido import hibrido
from algoritmos.oracion import oracion
from algoritmos.recursivo import recursivo
from algoritmos.semantico import semantico
from convertir_md import BASE, convertir
from embeddings import MODELO, Embeddings
from evaluacion import evaluar, medir_fragmentos, normalizar
from informe import informe

SALIDA = BASE / "resultados"


def cargar_preguntas(texto):
    preguntas = json.loads((BASE / "preguntas.json").read_text(encoding="utf-8"))
    fuente = normalizar(texto)
    for caso in preguntas:
        evidencia = normalizar(caso["evidencia"])
        if not evidencia or evidencia not in fuente:
            raise ValueError(f"Revisa la evidencia de «{caso['pregunta']}» en el PDF.")
    return preguntas


def comparar(texto, preguntas, modelo):
    codificar = modelo.codificar
    consultas = codificar([p["pregunta"] for p in preguntas])
    metodos = {
        "fijo": fijo,
        "fijo_solapamiento": fijo_solapamiento,
        "oracion": oracion,
        "recursivo": recursivo,
        "semantico": lambda t: semantico(t, codificar),
        "hibrido": lambda t: hibrido(t, codificar),
    }
    filas, detalles = [], {}
    for nombre, dividir in metodos.items():
        inicio = perf_counter()
        fragmentos = dividir(texto)
        corte = perf_counter()
        # Los vectores son unitarios. Su producto escalar es el coseno.
        similitudes = consultas @ codificar(fragmentos).T
        fin = perf_counter()
        metricas, casos = evaluar(fragmentos, preguntas, similitudes)
        fila = {
            "metodo": nombre,
            **medir_fragmentos(texto, fragmentos),
            **metricas,
            "corte_ms": (corte - inicio) * 1000,
            "indexacion_y_busqueda_ms": (fin - corte) * 1000,
        }
        filas.append(
            {k: round(v, 5) if isinstance(v, float) else v for k, v in fila.items()}
        )
        detalles[nombre] = {"fragmentos": fragmentos, "consultas": casos}
    return filas, detalles


def guardar(filas, detalles, destino=SALIDA):
    destino.mkdir(exist_ok=True)
    (destino / "resumen.md").write_text(informe(filas, detalles), encoding="utf-8")
    with (destino / "metricas.csv").open("w", encoding="utf-8", newline="") as archivo:
        tabla = csv.DictWriter(archivo, fieldnames=filas[0].keys())
        tabla.writeheader()
        tabla.writerows(filas)
    (destino / "detalle.json").write_text(
        json.dumps(detalles, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def main():
    texto = convertir()
    preguntas = cargar_preguntas(texto)
    print(f"Modelo local: {MODELO} · {len(preguntas)} preguntas")
    filas, detalles = comparar(texto, preguntas, Embeddings())
    guardar(filas, detalles)
    print(
        f"{'Método':20} {'Chunks':>6} {'Hit@1':>7} {'Hit@3':>7} {'P@3':>7} {'MRR':>7} {'Íntegras':>9}"
    )
    for f in filas:
        print(
            f"{f['metodo']:20} {f['fragmentos']:6} {f['hit_1']:7.0%} {f['hit_3']:7.0%} "
            f"{f['precision_3']:7.1%} {f['mrr']:7.3f} {f['integridad']:9.1%}"
        )
    print(f"Resultados en {SALIDA}")


if __name__ == "__main__":
    main()
