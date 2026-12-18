"""Resumen legible de una ejecución a partir de los resultados de búsqueda."""


def informe(filas, detalles, tamano=500):
    nombres = [f["metodo"] for f in filas]
    consultas = detalles[nombres[0]]["consultas"]
    lineas = [
        "# Comparación de métodos de fragmentación",
        "",
        f"Se evaluaron {len(consultas)} preguntas sobre las indicaciones de la Clínica Medisur.",
        f"Cada método usa el mismo Markdown, un máximo de {tamano} caracteres y el mismo modelo multilingüe.",
        "",
        "## Recuperación y conservación de apartados",
        "",
        "| Método | Fragmentos | Hit@1 | Hit@3 | Precisión@3 | MRR | Integridad |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for f in filas:
        lineas.append(
            f"| {f['metodo']} | {f['fragmentos']} | {f['hit_1']:.0%} | {f['hit_3']:.0%} "
            f"| {f['precision_3']:.1%} | {f['mrr']:.3f} | {f['integridad']:.1%} |"
        )
    lineas += [
        "",
        "## Posición del primer fragmento que contiene la evidencia completa",
        "",
        (
            "Un **1** indica un acierto en el primer resultado. Una raya indica que ningún "
            "fragmento conservó la evidencia completa. Las posiciones mayores que 3 quedan fuera de Hit@3."
        ),
        "",
        "| Pregunta | " + " | ".join(nombres) + " |",
        "|---|" + "---:|" * len(nombres),
    ]
    for i, caso in enumerate(consultas):
        posiciones = [detalles[n]["consultas"][i]["primera_posicion"] for n in nombres]
        celdas = ["**1**" if p == 1 else str(p or "—") for p in posiciones]
        lineas.append(f"| {caso['pregunta']} | " + " | ".join(celdas) + " |")
    lineas += [
        "",
        (
            "Los resultados corresponden a un solo documento. La medida de acierto exige que "
            "el fragmento incluya el pasaje de referencia tras normalizar los espacios."
        ),
        "",
        "Consulta [las métricas y los tiempos](metricas.csv) o [los fragmentos y sus puntuaciones](detalle.json).",
    ]
    return "\n".join(lineas) + "\n"
