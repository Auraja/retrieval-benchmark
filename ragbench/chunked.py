"""Ubah hasil retrieval tingkat chunk menjadi peringkat tingkat dokumen.

Golden set menilai dokumen, bukan chunk. Jadi skor dokumen = skor chunk
terbaiknya ("max"). Alternatif lain (jumlah skor, rata-rata) membuat dokumen
panjang menang hanya karena punya lebih banyak chunk — itu bias yang mau
dihindari.
"""

from __future__ import annotations

from .metrics import FungsiRank


class AgregasiDokumen:
    def __init__(self, dasar: FungsiRank, peta: dict[str, str], kandidat: int = 40):
        self.dasar = dasar
        self.peta = peta
        self.kandidat = kandidat

    def rank(self, query: str, k: int = 10) -> list[tuple[str, float]]:
        skor: dict[str, float] = {}
        for cid, nilai in self.dasar.rank(query, self.kandidat):
            doc = self.peta[cid]
            if nilai > skor.get(doc, float("-inf")):
                skor[doc] = nilai
        return sorted(skor.items(), key=lambda x: (-x[1], x[0]))[:k]