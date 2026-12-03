"""Okapi BM25. Tanpa dependensi, cepat, dan tetap jadi garis dasar yang jujur."""

from __future__ import annotations

import math
from collections import Counter

from .data import tokenize


class BM25:
    def __init__(self, dokumen: dict[str, str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.ids = list(dokumen)
        self.token = {d: tokenize(t) for d, t in dokumen.items()}
        self.tf = {d: Counter(tk) for d, tk in self.token.items()}
        self.panjang = {d: len(tk) for d, tk in self.token.items()}
        self.rata2 = sum(self.panjang.values()) / max(len(self.panjang), 1)

        df: Counter = Counter()
        for tk in self.token.values():
            df.update(set(tk))
        n = len(self.ids)
        # +1 supaya idf tidak negatif untuk kata yang muncul di semua dokumen
        self.idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in df.items()}

    def skor(self, query: str, doc: str) -> float:
        tf, dl = self.tf[doc], self.panjang[doc]
        total = 0.0
        for term in tokenize(query):
            f = tf.get(term, 0)
            if not f:
                continue
            total += self.idf.get(term, 0.0) * (f * (self.k1 + 1)) / (
                f + self.k1 * (1 - self.b + self.b * dl / self.rata2)
            )
        return total

    def rank(self, query: str, k: int = 10) -> list[tuple[str, float]]:
        skor = [(d, self.skor(query, d)) for d in self.ids]
        skor.sort(key=lambda x: (-x[1], x[0]))
        return skor[:k]