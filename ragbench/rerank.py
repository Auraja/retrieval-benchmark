"""Reranker cross-encoder: query dan dokumen dibaca BERSAMA.

Lebih mahal daripada dense (satu forward pass per pasangan), tapi biasanya
paling jujur soal urutan. Dipakai sebagai tahap kedua: ambil 10 kandidat dari
BM25/dense/hybrid, lalu cross-encoder mengurutkan ulang.

Model: cross-encoder/mmarco-mMiniLMv2-L12-H384-v1 (~470 MB, multilingual).
"""

from __future__ import annotations

import numpy as np

from .hf_onnx import ModelONNX
from .metrics import FungsiRank

MODEL_RERANK = "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1"


class CrossEncoder:
    def __init__(self, nama: str = MODEL_RERANK, verbose: bool = True):
        self.nama = nama
        self.model = ModelONNX(nama, verbose=verbose)

    def skor(self, query: str, teks: list[str], batch: int = 8) -> np.ndarray:
        hasil = []
        for i in range(0, len(teks), batch):
            pasangan = [(query, t) for t in teks[i:i + batch]]
            enc = self.model.tok.encode_batch(pasangan)
            keluaran = self.model.jalankan(enc)
            logits = next((a for a in keluaran if a.ndim == 2), keluaran[0])
            hasil.append(np.asarray(logits, dtype=np.float32).reshape(-1))
        return np.concatenate(hasil)


class RerankRetriever:
    def __init__(self, dasar: FungsiRank, reranker: CrossEncoder, dokumen: dict[str, str],
                 kandidat: int = 10):
        self.dasar = dasar
        self.reranker = reranker
        self.dokumen = dokumen
        self.kandidat = kandidat

    def rank(self, query: str, k: int = 10) -> list[tuple[str, float]]:
        kandidat = self.dasar.rank(query, self.kandidat)
        if not kandidat:
            return []
        skor = self.reranker.skor(query, [self.dokumen[d] for d, _ in kandidat])
        urut = np.argsort(-skor)
        return [(kandidat[i][0], float(skor[i])) for i in urut[:k]]