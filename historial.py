"""Historial de evaluación en SQLite. Cada ejecución se guarda en una transacción."""

import csv
import json
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
SALIDA = BASE / "resultados"
BD = "historial.sqlite3"
ESQUEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS ejecuciones (
    id INTEGER PRIMARY KEY,
    fecha TEXT NOT NULL,
    documento TEXT NOT NULL,
    embeddings TEXT NOT NULL,
    parametros TEXT NOT NULL,
    preguntas INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS metodos (
    ejecucion INTEGER NOT NULL REFERENCES ejecuciones(id),
    metodo TEXT NOT NULL,
    metricas TEXT NOT NULL,
    fragmentos TEXT NOT NULL,
    PRIMARY KEY (ejecucion, metodo)
);
CREATE TABLE IF NOT EXISTS consultas (
    ejecucion INTEGER NOT NULL,
    metodo TEXT NOT NULL,
    numero INTEGER NOT NULL,
    pregunta TEXT NOT NULL,
    evidencia TEXT NOT NULL,
    primera_posicion INTEGER,
    relevantes TEXT NOT NULL,
    top TEXT NOT NULL,
    PRIMARY KEY (ejecucion, metodo, numero),
    FOREIGN KEY (ejecucion, metodo) REFERENCES metodos(ejecucion, metodo)
);
CREATE TABLE IF NOT EXISTS respuestas (
    ejecucion INTEGER NOT NULL,
    metodo TEXT NOT NULL,
    numero INTEGER NOT NULL,
    modelo TEXT NOT NULL,
    respuesta TEXT NOT NULL,
    PRIMARY KEY (ejecucion, metodo, numero, modelo),
    FOREIGN KEY (ejecucion, metodo, numero) REFERENCES consultas(ejecucion, metodo, numero)
);
"""


def _json(valor):
    return json.dumps(valor, ensure_ascii=False, allow_nan=False)


def _registrar(db, fecha, filas, detalles, parametros, documento, embeddings):
    cantidad = len(detalles[filas[0]["metodo"]]["consultas"])
    numero = db.execute(
        """INSERT INTO ejecuciones (fecha, documento, embeddings, parametros, preguntas)
           VALUES (?, ?, ?, ?, ?)""",
        (fecha.astimezone().isoformat(timespec="seconds"), documento, embeddings,
         _json(parametros), cantidad),
    ).lastrowid
    for fila in filas:
        metodo = fila["metodo"]
        resultado = detalles[metodo]
        db.execute("INSERT INTO metodos VALUES (?, ?, ?, ?)",
                   (numero, metodo, _json(fila), _json(resultado["fragmentos"])))
        for i, caso in enumerate(resultado["consultas"], 1):
            db.execute(
                "INSERT INTO consultas VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (numero, metodo, i, caso["pregunta"], caso["evidencia"],
                 caso["primera_posicion"], _json(caso["relevantes"]), _json(caso["top"])),
            )
            db.executemany(
                "INSERT INTO respuestas VALUES (?, ?, ?, ?, ?)",
                [(numero, metodo, i, modelo, respuesta)
                 for modelo, respuesta in caso.get("respuestas", {}).items()],
            )
    return numero


def archivar(destino, filas, detalles, parametros, documento, embeddings):
    anterior = destino / "detalle.json"
    csv_anterior = destino / "metricas.csv"
    with closing(sqlite3.connect(destino / BD)) as db, db:
        db.executescript(ESQUEMA)
        db.execute("BEGIN IMMEDIATE")
        if (not db.execute("SELECT 1 FROM ejecuciones LIMIT 1").fetchone()
                and anterior.exists() and csv_anterior.exists()):
            # El formato original no incluía parámetros ni generación.
            with csv_anterior.open(encoding="utf-8", newline="") as archivo:
                originales = [
                    {k: v if k == "metodo" else json.loads(v) for k, v in fila.items()}
                    for fila in csv.DictReader(archivo)
                ]
            _registrar(
                db, datetime.fromtimestamp(anterior.stat().st_mtime), originales,
                json.loads(anterior.read_text(encoding="utf-8")), {}, documento, embeddings,
            )
        return _registrar(db, datetime.now(), filas, detalles, parametros, documento, embeddings)


def historial(db):
    registros = []
    db.row_factory = sqlite3.Row
    for fila in db.execute("SELECT * FROM ejecuciones ORDER BY id DESC"):
        registro = dict(fila)
        registro["parametros"] = json.loads(fila["parametros"])
        registro["modelos"] = [r[0] for r in db.execute(
            "SELECT DISTINCT modelo FROM respuestas WHERE ejecucion = ?", (fila["id"],)
        )]
        registro["metricas"] = [json.loads(r[0]) for r in db.execute(
            "SELECT metricas FROM metodos WHERE ejecucion = ? ORDER BY rowid", (fila["id"],)
        )]
        registros.append(registro)
    return registros


def detalle(db, numero):
    datos = {}
    for metodo, fragmentos in db.execute(
        "SELECT metodo, fragmentos FROM metodos WHERE ejecucion = ? ORDER BY rowid", (numero,)
    ):
        datos[metodo] = {"fragmentos": json.loads(fragmentos), "consultas": []}
    for metodo, pregunta, evidencia, posicion, relevantes, top in db.execute(
        """SELECT metodo, pregunta, evidencia, primera_posicion, relevantes, top
           FROM consultas WHERE ejecucion = ? ORDER BY metodo, numero""", (numero,)
    ):
        datos[metodo]["consultas"].append({
            "pregunta": pregunta, "evidencia": evidencia, "primera_posicion": posicion,
            "relevantes": json.loads(relevantes), "top": json.loads(top),
        })
    for metodo, i, modelo, respuesta in db.execute(
        "SELECT metodo, numero, modelo, respuesta FROM respuestas WHERE ejecucion = ?", (numero,)
    ):
        caso = datos[metodo]["consultas"][i - 1]
        caso.setdefault("respuestas", {})[modelo] = respuesta
    return datos
