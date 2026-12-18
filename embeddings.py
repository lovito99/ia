"""Embeddings multilingües en CPU con el modelo cuantizado de MiniLM."""

import os
from pathlib import Path

import numpy as np
import onnxruntime as ort
from huggingface_hub import hf_hub_download
from tokenizers import Tokenizer

MODELO = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
REVISION = "e8f8c211226b894fcb81acc59f3b34ba3efd5f42"
DIRECTORIO_MODELO = Path(
    os.getenv("MINILM_DIR", f"~/ai/modelos/{MODELO.split('/')[-1]}")
).expanduser()


class Embeddings:
    def __init__(self):
        def descargar(archivo):
            return hf_hub_download(
                MODELO, archivo, revision=REVISION, local_dir=DIRECTORIO_MODELO
            )

        self.tokenizador = Tokenizer.from_file(descargar("tokenizer.json"))
        self.tokenizador.no_truncation()
        self.tokenizador.no_padding()
        opciones = ort.SessionOptions()
        opciones.intra_op_num_threads = 2
        self.sesion = ort.InferenceSession(
            descargar("onnx/model_quint8_avx2.onnx"),
            sess_options=opciones,
            providers=["CPUExecutionProvider"],
        )

    def _vector(self, texto: str) -> np.ndarray:
        # Una entrada sin relleno permite promediar todos sus tokens.
        tokens = self.tokenizador.encode(texto)
        if len(tokens.ids) > 512:
            raise ValueError(
                "El fragmento supera los 512 tokens. Reduce el tamaño de corte."
            )
        entradas = {
            "input_ids": np.array([tokens.ids], dtype=np.int64),
            "attention_mask": np.array([tokens.attention_mask], dtype=np.int64),
            "token_type_ids": np.array([tokens.type_ids], dtype=np.int64),
        }
        vector = self.sesion.run(None, entradas)[0][0].mean(axis=0)
        return vector / np.linalg.norm(vector)

    def codificar(self, textos: list[str]) -> np.ndarray:
        return np.stack([self._vector(t) for t in textos])
