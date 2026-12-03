"""Korpus, golden set, dan tokenisasi sederhana untuk bahasa Indonesia."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER_DOKUMEN = ROOT / "data" / "docs"
FOLDER_DOKUMEN_RAG = ROOT / "data" / "docs_rag"
FOLDER_HASIL = ROOT / "results"
FOLDER_INDEX = ROOT / "data" / "index"

# Dua korpus dengan karakter berbeda:
# - wiki: 26 artikel ensiklopedia, panjang seragam, satu topik per dokumen.
# - rag : 26 dokumen operasional (FAQ, SOP, tabel harga, tiket, postmortem,
#         changelog, email) dengan panjang 400-4.000 karakter. Ini bentuk yang
#         lebih mirip isi knowledge base perusahaan.
KORPUS = {
    "wiki": {
        "folder": FOLDER_DOKUMEN,
        "set": [
            ("mudah", "golden_set.jsonl"),
            ("sulit", "golden_set_hard.jsonl"),
            ("sinonim", "golden_set_sinonim.jsonl"),
        ],
    },
    "rag": {
        "folder": FOLDER_DOKUMEN_RAG,
        "set": [("campuran", "golden_rag.jsonl")],
    },
}

SET_UJI = KORPUS["wiki"]["set"]

# Stopword seadanya. Efeknya kecil untuk BM25 (idf sudah menurunkan kata umum),
# tapi membantu dense retrieval karena kalimat jadi lebih padat.
STOPWORDS = {
    "yang", "dan", "di", "ke", "dari", "ini", "itu", "adalah", "dengan", "untuk",
    "pada", "dalam", "sebagai", "oleh", "juga", "tidak", "atau", "akan", "karena",
    "telah", "dapat", "lebih", "serta", "bagi", "para", "saat", "sebuah", "secara",
    "merupakan", "memiliki", "menjadi", "antara", "sama", "lain", "namun", "hanya",
    "masih", "sudah", "sangat", "banyak", "salah", "satu", "dua", "nya", "ada",
}

POLA_TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(teks: str) -> list[str]:
    return [t for t in POLA_TOKEN.findall(teks.lower()) if t not in STOPWORDS and len(t) > 1]


def muat_dokumen(nama_korpus: str = "wiki") -> dict[str, str]:
    """id dokumen = nama file tanpa .md."""
    folder = KORPUS[nama_korpus]["folder"]
    return {p.stem: p.read_text(encoding="utf-8") for p in sorted(folder.glob("*.md"))}


def muat_golden(nama: str, nama_korpus: str = "wiki") -> list[dict]:
    folder = KORPUS[nama_korpus]["folder"].parent
    path = folder / nama
    with path.open(encoding="utf-8") as f:
        return [json.loads(baris) for baris in f if baris.strip()]


def muat_semua_set(nama_korpus: str = "wiki") -> dict[str, list[dict]]:
    return {nama: muat_golden(nama_file, nama_korpus)
            for nama, nama_file in KORPUS[nama_korpus]["set"]}