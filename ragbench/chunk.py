"""Potong dokumen jadi bagian kecil.

Kenapa chunking? Dokumen 5 KB (~1.500 token) dipaksa jadi SATU vektor 384
dimensi: semua topik di dalamnya dirata-ratakan, dan kalimat yang menjawab
pertanyaan tenggelam oleh ratusan kalimat lain. Buktinya ada di
diagnosa_dense.py: R@1 naik 0.64 -> 0.78 hanya dengan memotong dokumen.

Ukuran 700 karakter (~175 token) dengan tumpang tindih 200 karakter supaya
kalimat yang terpotong di batas tetap utuh di salah satu chunk.
"""

from __future__ import annotations

UKURAN = 700
TUMPANG = 200


def potong(teks: str, ukuran: int = UKURAN, tumpang: int = TUMPANG) -> list[str]:
    if len(teks) <= ukuran:
        return [teks]
    bagian, i = [], 0
    while i < len(teks):
        bagian.append(teks[i:i + ukuran])
        if i + ukuran >= len(teks):
            break
        i += ukuran - tumpang
    return bagian


def potong_dokumen(dokumen: dict[str, str], ukuran: int = UKURAN,
                   tumpang: int = TUMPANG) -> tuple[dict[str, str], dict[str, str]]:
    """Kembalikan (chunk_id -> teks, chunk_id -> doc_id)."""
    chunk: dict[str, str] = {}
    peta: dict[str, str] = {}
    for doc, teks in dokumen.items():
        for i, bagian in enumerate(potong(teks, ukuran, tumpang)):
            cid = f"{doc}#{i}"
            chunk[cid] = bagian
            peta[cid] = doc
    return chunk, peta