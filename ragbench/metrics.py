"""Metrik evaluasi retrieval: recall@k, MRR, nDCG, plus waktu tempuh."""

from __future__ import annotations

import math
import time
from typing import Callable

import numpy as np

from .data import tokenize

FungsiRank = Callable[[str, int], list[tuple[str, float]]]


def evaluasi(rank: FungsiRank, golden: list[dict], k_max: int = 10) -> dict:
    posisi: list[int | None] = []
    latensi: list[float] = []

    for baris in golden:
        mulai = time.perf_counter()
        hasil = rank(baris["pertanyaan"], k_max)
        latensi.append((time.perf_counter() - mulai) * 1000)
        ids = [d for d, _ in hasil]
        posisi.append(ids.index(baris["dokumen"]) + 1 if baris["dokumen"] in ids else None)

    n = len(golden)

    def recall(k: int) -> float:
        return sum(1 for p in posisi if p is not None and p <= k) / n

    mrr = sum(1 / p for p in posisi if p is not None) / n
    # relevansi biner: 1 kalau dokumen kunci, 0 untuk sisanya
    ndcg = sum(1 / math.log2(p + 1) for p in posisi if p is not None and p <= k_max) / n

    return {
        "n": n,
        "recall@1": recall(1),
        "recall@3": recall(3),
        "recall@5": recall(5),
        "mrr": mrr,
        f"ndcg@{k_max}": ndcg,
        "ms_rata2": float(np.mean(latensi)),
        "ms_p95": float(np.percentile(latensi, 95)),
        "gagal": [golden[i]["id"] for i, p in enumerate(posisi) if p != 1],
    }


def cakupan_kata(golden: list[dict], token_dokumen: dict[str, list[str]]) -> float:
    """Persentase kata query yang muncul di dokumen kunci. Ukuran 'seberapa leksikal'."""
    semua = []
    for baris in golden:
        kata_q = set(tokenize(baris["pertanyaan"]))
        kata_d = set(token_dokumen[baris["dokumen"]])
        semua.append(len(kata_q & kata_d) / max(len(kata_q), 1))
    return float(np.mean(semua))