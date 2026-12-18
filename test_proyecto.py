import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from algoritmos.fijo import fijo
from algoritmos.fijo_solapamiento import fijo_solapamiento
from algoritmos.hibrido import hibrido
from algoritmos.oracion import oracion
from algoritmos.recursivo import recursivo
from algoritmos.semantico import semantico
from convertir_md import PDF, a_markdown, cargar_paginas, secciones
from evaluacion import evaluar, medir_fragmentos, normalizar
from main import cargar_preguntas, comparar, guardar


class ModeloDePrueba:
    """Permite probar el flujo sin red ni descarga de pesos."""

    def codificar(self, textos):
        return np.ones((len(textos), 1))


class PruebasProyecto(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = a_markdown(cargar_paginas())

    def test_pdf_conserva_los_apartados_y_el_correo(self):
        self.assertEqual(self.texto, PDF.with_suffix(".md").read_text(encoding="utf-8"))
        self.assertEqual(self.texto.count("Indicaciones Generales para Pacientes"), 1)
        self.assertIn("correo electrónico: contacto@medisur.com.ar.", self.texto)
        for numero, apartado in enumerate(secciones(self.texto)[1:], 1):
            self.assertTrue(apartado.startswith(f"## {numero}. "))
        self.assertEqual(
            medir_fragmentos(self.texto, recursivo(self.texto))["secciones_completas"],
            11,
        )

    def test_fijo_no_repite_la_cola(self):
        self.assertEqual(fijo("abcdef", 3), ["abc", "def"])
        self.assertEqual(fijo_solapamiento("abcdef", 4, 2), ["abcd", "cdef"])
        self.assertEqual(fijo_solapamiento("abcdefg", 4, 2), ["abcd", "cdef", "efg"])
        self.assertEqual(fijo("", 1), [])
        for solapamiento in (-1, 4, 5):
            with self.assertRaises(ValueError):
                fijo_solapamiento("abc", 4, solapamiento)

    def test_oracion_mantiene_el_titulo_y_el_correo(self):
        self.assertEqual(
            oracion("## 1. Ayuda\n\nEscribe a a@b.es. Gracias."),
            ["## 1. Ayuda\n\nEscribe a a@b.es.", "Gracias."],
        )

    def test_semantico_usa_afinidad_entre_vecinos(self):
        def codificar(textos):
            return np.array([[1, 0], [1, 0], [0, 1]])

        self.assertEqual(semantico("A. B. C.", codificar), ["A.\n\nB.", "C."])

    def test_limite_en_oraciones_y_secciones_largas(self):
        texto = "## 1. Título\n\n" + "palabra " * 120
        for metodo in (semantico, hibrido):
            partes = metodo(texto, ModeloDePrueba().codificar, tamano=75)
            self.assertTrue(all(0 < len(p) <= 75 for p in partes))
            self.assertEqual(normalizar(" ".join(partes)), normalizar(texto))

    def test_metricas_con_evidencia_dividida_y_acierto_fuera_del_top(self):
        casos = [{"evidencia": t} for t in ("a", "b", "c", "a b")]
        filas = np.tile([0.9, 0.7, 0.1], (4, 1))
        m, detalles = evaluar(["a", "b", "c"], casos, filas, k=2)
        self.assertEqual([d["primera_posicion"] for d in detalles], [1, 2, 3, None])
        self.assertEqual(m["hit_1"], 0.25)
        self.assertEqual(m["hit_2"], 0.5)
        self.assertEqual(m["precision_2"], 0.25)
        self.assertAlmostEqual(m["mrr"], (1 + 1 / 2 + 1 / 3) / 4)

    def test_experimento_exporta_seis_metodos_y_diez_consultas(self):
        preguntas = cargar_preguntas(self.texto)
        self.assertEqual(len({p["pregunta"] for p in preguntas}), 10)
        filas, datos = comparar(self.texto, preguntas, ModeloDePrueba())
        self.assertEqual(len(filas), 6)
        with TemporaryDirectory() as carpeta:
            guardar(filas, datos, Path(carpeta))
            guardado = json.loads(
                (Path(carpeta) / "detalle.json").read_text(encoding="utf-8")
            )
            self.assertEqual(guardado, datos)
        for resultado in datos.values():
            self.assertTrue(all(0 < len(f) <= 500 for f in resultado["fragmentos"]))
            self.assertEqual(len(resultado["consultas"]), 10)
            self.assertTrue(all(len(c["top"]) == 3 for c in resultado["consultas"]))


if __name__ == "__main__":
    unittest.main()
