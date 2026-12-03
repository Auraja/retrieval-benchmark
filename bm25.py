"""Hanya BM25: baseline tanpa dependensi eksternal.

Dipakai untuk melihat angka dasar sebelum menyentuh model embedding.
Harness lengkap ada di benchmark.py.

    python bm25.py
"""

from __future__ import annotations

from ragbench.bm25 import BM25
from ragbench.data import SET_UJI, muat_dokumen, muat_golden, tokenize
from ragbench.metrics import cakupan_kata, evaluasi


def main() -> None:
    dokumen = muat_dokumen()
    retriever = BM25(dokumen)
    token_dok = {d: tokenize(t) for d, t in dokumen.items()}

    print(f"dokumen : {len(dokumen)}")
    print(f"rata2 panjang dokumen: {retriever.rata2:.0f} token\n")

    ringkasan = []
    for nama, nama_file in SET_UJI:
        golden = muat_golden(nama_file)
        hasil = evaluasi(retriever.rank, golden)

        print(f"=== {nama} - {hasil['n']} query, cakupan kata "
              f"{cakupan_kata(golden, token_dok):.0%} ===")
        print(f"{'id':>3} {'gold':<12} {'top-1':<12} {'posisi':>6}  pertanyaan")

        rank = {b["id"]: retriever.rank(b["pertanyaan"], 5) for b in golden}
        for baris in golden:
            ids = [d for d, _ in rank[baris["id"]]]
            pos = ids.index(baris["dokumen"]) + 1 if baris["dokumen"] in ids else None
            tanda = "OK" if pos == 1 else ("meleset" if pos is None else f"#{pos}")
            print(f"{baris['id']:>3} {baris['dokumen']:<12} {ids[0]:<12} {tanda:>6}  "
                  f"{baris['pertanyaan'][:48]}")

        print(f"recall@1 {hasil['recall@1']:.2f} | recall@3 {hasil['recall@3']:.2f} "
              f"| recall@5 {hasil['recall@5']:.2f} | MRR {hasil['mrr']:.2f}")

        salah = [b["id"] for b in golden if b["id"] in hasil["gagal"]]
        if salah:
            print("belum kena top-1: " + ", ".join(f"#{i}" for i in salah))
        print()
        ringkasan.append((nama, hasil))

    print("=== ringkasan ===")
    print(f"{'set':<12}{'n':>4}{'R@1':>7}{'R@3':>7}{'R@5':>7}{'MRR':>7}")
    for nama, h in ringkasan:
        print(f"{nama:<12}{h['n']:>4}{h['recall@1']:>7.2f}{h['recall@3']:>7.2f}"
              f"{h['recall@5']:>7.2f}{h['mrr']:>7.2f}")


if __name__ == "__main__":
    main()