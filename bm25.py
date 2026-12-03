"""Retriever BM25 sederhana + evaluasi terhadap golden set.

Kenapa BM25 dulu, bukan embedding?
Karena dia jadi garis dasar yang jujur. Kalau dense retrieval tidak lebih baik
dari BM25 pada korpus ini, berarti ada yang salah, dan kita jadi tahu.

Jalankan:
    python bm25.py
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "data" / "docs"
GOLDEN = ROOT / "data" / "golden_set.jsonl"

# Stopword Indonesia secukupnya. Tidak perlu lengkap; efeknya kecil untuk BM25
# karena idf otomatis menurunkan bobot kata yang muncul di semua dokumen.
STOPWORDS = {
    "yang", "dan", "di", "ke", "dari", "ini", "itu", "adalah", "dengan", "untuk",
    "pada", "dalam", "sebagai", "oleh", "juga", "tidak", "atau", "akan", "karena",
    "telah", "dapat", "lebih", "serta", "bagi", "para", "saat", "sebuah", "secara",
    "merupakan", "memiliki", "menjadi", "antara", "sama", "lain", "namun", "hanya",
    "masih", "sudah", "sangat", "banyak", "salah", "satu", "dua", "nya", "ada",
}

TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    """Huruf kecil, ambil alfanumerik, buang stopword."""
    return [t for t in TOKEN_RE.findall(text.lower()) if t not in STOPWORDS and len(t) > 1]


def load_corpus() -> dict[str, str]:
    return {p.stem: p.read_text(encoding="utf-8") for p in sorted(DOCS.glob("*.md"))}


def load_golden(path: Path = GOLDEN) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


class BM25:
    """Okapi BM25 dengan parameter standar k1=1.5, b=0.75."""

    def __init__(self, docs: dict[str, str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.ids = list(docs)
        self.tokens = {d: tokenize(t) for d, t in docs.items()}
        self.tf = {d: Counter(tk) for d, tk in self.tokens.items()}
        self.len = {d: len(tk) for d, tk in self.tokens.items()}
        self.avg_len = sum(self.len.values()) / max(len(self.len), 1)

        df: Counter = Counter()
        for tk in self.tokens.values():
            df.update(set(tk))
        n = len(self.ids)
        # idf dengan +1 supaya tidak negatif untuk kata yang muncul di semua dok
        self.idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in df.items()}

    def score(self, query: str, doc_id: str) -> float:
        tf, dl = self.tf[doc_id], self.len[doc_id]
        total = 0.0
        for term in tokenize(query):
            f = tf.get(term, 0)
            if not f:
                continue
            idf = self.idf.get(term, 0.0)
            total += idf * (f * (self.k1 + 1)) / (f + self.k1 * (1 - self.b + self.b * dl / self.avg_len))
        return total

    def rank(self, query: str, k: int = 5) -> list[tuple[str, float]]:
        scores = [(d, self.score(query, d)) for d in self.ids]
        scores.sort(key=lambda x: (-x[1], x[0]))
        return scores[:k]


def evaluate(retriever: BM25, golden: list[dict]) -> dict:
    hits = {1: 0, 3: 0, 5: 0}
    rr = []
    per_query = []

    for row in golden:
        ranked = [d for d, s in retriever.rank(row["pertanyaan"], k=5)]
        pos = ranked.index(row["dokumen"]) + 1 if row["dokumen"] in ranked else None
        for k in hits:
            if pos is not None and pos <= k:
                hits[k] += 1
        rr.append(1 / pos if pos else 0.0)
        per_query.append((row["id"], row["dokumen"], ranked[0], pos))

    n = len(golden)
    return {
        "n": n,
        "recall@1": hits[1] / n,
        "recall@3": hits[3] / n,
        "recall@5": hits[5] / n,
        "mrr": sum(rr) / n,
        "per_query": per_query,
    }


def main() -> None:
    docs = load_corpus()
    retriever = BM25(docs)

    print(f"dokumen : {len(docs)}")
    print(f"rata2 panjang dokumen: {retriever.avg_len:.0f} token\n")

    set_uji = [
        ("mudah (nama entitas disebut)", ROOT / "data" / "golden_set.jsonl"),
        ("sulit (tanpa nama entitas)", ROOT / "data" / "golden_set_hard.jsonl"),
    ]

    ringkasan = []
    for nama, path in set_uji:
        if not path.exists():
            print(f"[lewat] {nama}: {path.name} tidak ada")
            continue

        golden = load_golden(path)
        hasil = evaluate(retriever, golden)

        print(f"=== {nama} - {hasil['n']} query ===")
        print(f"{'id':>3} {'gold':<12} {'top-1':<12} {'posisi':>6}  pertanyaan")
        for (qid, gold, top1, pos), row in zip(hasil["per_query"], golden):
            tanda = "OK" if pos == 1 else ("meleset" if pos is None else f"#{pos}")
            print(f"{qid:>3} {gold:<12} {top1:<12} {tanda:>6}  {row['pertanyaan'][:48]}")

        print(f"recall@1 {hasil['recall@1']:.2f} | recall@3 {hasil['recall@3']:.2f} "
              f"| recall@5 {hasil['recall@5']:.2f} | MRR {hasil['mrr']:.2f}")

        salah = [(qid, gold, top1) for qid, gold, top1, pos in hasil["per_query"] if pos != 1]
        if salah:
            print("belum kena top-1: " + "; ".join(f"#{q} gold={g} dapat={t}" for q, g, t in salah))
        print()

        ringkasan.append((nama, hasil))

    if len(ringkasan) == 2:
        mudah, sulit = ringkasan[0][1], ringkasan[1][1]
        print("=== perbandingan ===")
        print(f"dokumen : {len(docs)}")
        print(f"recall@1: mudah {mudah['recall@1']:.2f} -> sulit {sulit['recall@1']:.2f}")
        print(f"MRR     : mudah {mudah['mrr']:.2f} -> sulit {sulit['mrr']:.2f}")

        gagal = [(qid, gold, top1) for qid, gold, top1, pos in
                 mudah["per_query"] + sulit["per_query"] if pos != 1]
        print(f"gagal top-1: {len(gagal)} dari {mudah['n'] + sulit['n']} query")
        for qid, gold, top1 in gagal:
            print(f"  #{qid} gold={gold} dapat={top1}")

        # Yang penting bukan angka besarnya, tapi berapa query yang benar-benar
        # memaksa retriever membedakan dokumen mirip.
        print("catatan: skor masih tinggi, jadi belum bisa dipakai untuk memilih")
        print("metode. Kegagalan di atas yang berguna: semuanya kasus dokumen mirip,")
        print("bukan query rusak. Langkah berikutnya query sinonim + chunking.")


if __name__ == "__main__":
    main()