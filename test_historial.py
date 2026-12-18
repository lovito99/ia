import json
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from configuracion import cargar_parametros
from convertir_md import a_markdown, cargar_paginas
from historial import BD, detalle, historial
from main import cargar_preguntas, comparar, guardar
from respuestas import generar
from test_proyecto import ModeloDePrueba


class PruebasHistorial(unittest.TestCase):
    def setUp(self):
        carpeta = TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.destino = Path(carpeta.name)
        self.base = self.destino / BD
        self.texto = a_markdown(cargar_paginas())
        self.preguntas = cargar_preguntas(self.texto)
        self.opciones = cargar_parametros(True)
        self.filas, self.datos = comparar(
            self.texto, self.preguntas, ModeloDePrueba(), self.opciones
        )

    def test_importa_salida_anterior_una_vez_y_conserva_respuestas(self):
        guardar(self.filas, self.datos, self.destino)
        self.base.unlink()  # Simular el formato original en el directorio temporal.
        for valor in self.datos.values():
            for caso in valor["consultas"]:
                caso["respuestas"] = {"uno": "a", "dos": "b"}
        self.opciones["generacion"]["modelos"] = ["uno", "dos"]
        guardar(self.filas, self.datos, self.destino, self.opciones)
        guardar(self.filas, self.datos, self.destino, self.opciones)
        with closing(sqlite3.connect(self.base)) as db:
            registros = historial(db)
            self.assertEqual([r["id"] for r in registros], [3, 2, 1])
            self.assertEqual(registros[-1]["modelos"], [])
            self.assertEqual(registros[1]["parametros"], self.opciones)
            self.assertEqual(registros[1]["metricas"], self.filas)
            self.assertNotIn("respuestas", detalle(db, 1)["fijo"]["consultas"][0])
            self.assertEqual(detalle(db, 2), self.datos)
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_fallo_no_deja_una_ejecucion_incompleta(self):
        guardar(self.filas, self.datos, self.destino)
        del self.datos["hibrido"]["consultas"][-1]["evidencia"]
        with self.assertRaises(KeyError):
            guardar(self.filas, self.datos, self.destino)
        with closing(sqlite3.connect(self.base)) as db:
            self.assertEqual(len(historial(db)), 1)
            self.assertEqual(len(detalle(db, 1)["hibrido"]["consultas"]), 10)

    @patch("respuestas.consultar")
    def test_modelos_y_contexto_sin_referencia(self, api):
        opciones = self.opciones["generacion"]
        opciones.update(modelos=["uno", "dos"], fragmentos=1)
        api.side_effect = [
            {"data": [{"id": "uno"}, {"id": "dos"}]},
            {"choices": [{"message": {"content": "a"}}]},
            {"choices": [{"message": {"content": "b"}}]},
        ]
        caso = {"pregunta": "¿Qué dice?", "evidencia": "secreto",
                "top": [{"fragmento": 2}, {"fragmento": 1}]}
        generar({"fijo": {"consultas": [caso], "fragmentos": ["otro", "texto"]}}, opciones)
        self.assertEqual(caso["respuestas"], {"uno": "a", "dos": "b"})
        solicitud = api.call_args.args[2]
        self.assertEqual(solicitud["temperature"], opciones["temperatura"])
        self.assertEqual(solicitud["max_tokens"], opciones["max_tokens"])
        self.assertEqual(solicitud["messages"][1]["content"], "texto\n\nSegún el texto, ¿Qué dice?")

    def test_parametros_de_fragmentacion_y_validacion(self):
        self.opciones.update(tamano=300, solapamiento=20)
        filas, _ = comparar(self.texto, self.preguntas, ModeloDePrueba(), self.opciones)
        self.assertTrue(all(f["max_caracteres"] <= 300 for f in filas))
        ruta = self.destino / "parametros.json"
        self.opciones["generacion"]["fragmentos"] = 4
        ruta.write_text(json.dumps(self.opciones), encoding="utf-8")
        with self.assertRaises(ValueError):
            cargar_parametros(True, ruta)
        self.assertNotIn("generacion", cargar_parametros(False, ruta))
        self.opciones["solapamiento"] = 300
        ruta.write_text(json.dumps(self.opciones), encoding="utf-8")
        with self.assertRaises(ValueError):
            cargar_parametros(False, ruta)
