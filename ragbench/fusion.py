"""Penggabungan beberapa retriever dengan Reciprocal Rank Fusion (RRF).

RRF tidak membandingkan skor mentah (skor BM25 dan cosine tidak sebanding),
hanya peringkat: setiap dokumen dapat 1/(k + peringkat) dari tiap daftar.
Hasilnya sederhana tapi sulit dikalahkan oleh pembobotan skor yang naif.
"""

from __future__ import annotations

from .metrics import FungsiRank


class GabunganRRF:
    def __init__(self, *retrievers: FungsiRank, kandidat: int = 10, k_rrf: int = 60):
        self.retrievers = retrievers
        self.kandidat = kandidat
        self.k_rrf = k_rrf

    def rank(self, query: str, k: int = 10) -> list[tuple[str, float]]:
        skor: dict[str, float] = {}
        for retriever in self.retrievers:
            for peringkat, (doc, _) in enumerate(retriever.rank(query, self.kandidat), start=1):
                skor[doc] = skor.get(doc, 0.0) + 1.0 / (self.k_rrf + peringkat)
        urut = sorted(skor.items(), key=lambda x: (-x[1], x[0]))
        return urut[:k]