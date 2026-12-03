"""Bandingkan beberapa cara retrieval pada golden set yang sama.

Yang diuji:
  bm25            - pencocokan kata (baseline, tanpa dependensi)
  dense           - embedding kalimat dari model HuggingFace kecil
  hybrid          - gabungan BM25 + dense dengan Reciprocal Rank Fusion
  bm25+rerank     - cross-encoder mengurutkan ulang kandidat BM25
  hybrid+rerank   - kandidat hybrid, diurutkan ulang cross-encoder

Jalankan:
    python benchmark.py                 # semua
    python benchmark.py --tanpa-rerank  # lewati cross-encoder (lebih cepat)
    python benchmark.py --tanpa-dense   # hanya BM25
"""

from __future__ import annotations

import argparse
import json
import time
from datetime import datetime
from pathlib import Path

from ragbench.bm25 import BM25
from ragbench.data import KORPUS, FOLDER_HASIL, muat_dokumen, muat_semua_set, tokenize
from ragbench.metrics import cakupan_kata, evaluasi


def bentuk_retriever(dokumen: dict[str, str], pakai_dense: bool, pakai_rerank: bool):
    """Kembalikan dict nama -> objek yang punya .rank(query, k)."""
    from ragbench.chunk import potong_dokumen
    from ragbench.chunked import AgregasiDokumen

    chunk, peta = potong_dokumen(dokumen)
    print(f"[chunk] {len(dokumen)} dokumen -> {len(chunk)} potongan")

    bm25 = BM25(dokumen)
    bm25_chunk = AgregasiDokumen(BM25(chunk), peta)
    retriever = {"bm25": bm25, "bm25+chunk": bm25_chunk}
    if not pakai_dense:
        return retriever

    from ragbench.dense import DenseIndex, Encoder

    encoder = Encoder()
    print(f"[dense] model {encoder.nama} (onnxruntime, CPU)")
    dense = DenseIndex(dokumen, encoder)
    dense_chunk = AgregasiDokumen(DenseIndex(chunk, encoder), peta)
    retriever["dense"] = dense
    retriever["dense+chunk"] = dense_chunk

    from ragbench.fusion import GabunganRRF

    hybrid = GabunganRRF(bm25, dense, kandidat=10)
    hybrid_chunk = GabunganRRF(bm25_chunk, dense_chunk, kandidat=10)
    retriever["hybrid"] = hybrid
    retriever["hybrid+chunk"] = hybrid_chunk

    if pakai_rerank:
        from ragbench.rerank import CrossEncoder, RerankRetriever

        reranker = CrossEncoder()
        print(f"[rerank] model {reranker.nama} (onnxruntime, CPU)")
        retriever["bm25+rerank"] = RerankRetriever(bm25, reranker, dokumen)
        retriever["hybrid+chunk+rerank"] = RerankRetriever(hybrid_chunk, reranker, dokumen)

    return retriever


def cetak_set(nama: str, golden: list[dict], semua: dict[str, dict], token_dok: dict) -> None:
    cov = cakupan_kata(golden, token_dok)
    print(f"\n=== {nama} - {len(golden)} query, cakupan kata {cov:.0%} ===")
    print(f"{'retriever':<18}{'R@1':>7}{'R@3':>7}{'R@5':>7}{'MRR':>7}{'nDCG@10':>9}{'ms/query':>10}")
    for nama_r, h in semua.items():
        print(f"{nama_r:<18}{h['recall@1']:>7.2f}{h['recall@3']:>7.2f}{h['recall@5']:>7.2f}"
              f"{h['mrr']:>7.2f}{h['ndcg@10']:>9.2f}{h['ms_rata2']:>10.1f}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--korpus", default="wiki", choices=list(KORPUS),
                        help="wiki (ensiklopedia) atau rag (dokumen operasional)")
    parser.add_argument("--tanpa-dense", action="store_true", help="hanya BM25")
    parser.add_argument("--tanpa-rerank", action="store_true", help="lewati cross-encoder")
    parser.add_argument("--set", default=None, help="nama set saja: mudah/sulit/sinonim/campuran")
    args = parser.parse_args()

    dokumen = muat_dokumen(args.korpus)
    semua_set = muat_semua_set(args.korpus)
    if args.set:
        semua_set = {k: v for k, v in semua_set.items() if k == args.set}
        if not semua_set:
            raise SystemExit(f"set '{args.set}' tidak ada di korpus {args.korpus}")

    token_dok = {d: tokenize(t) for d, t in dokumen.items()}
    print(f"korpus: {args.korpus} | dokumen: {len(dokumen)}")

    mulai = time.perf_counter()
    retriever = bentuk_retriever(dokumen, not args.tanpa_dense, not args.tanpa_rerank)

    hasil: dict[str, dict[str, dict]] = {}
    for nama_set, golden in semua_set.items():
        hasil[nama_set] = {}
        for nama_r, r in retriever.items():
            h = evaluasi(r.rank, golden)
            hasil[nama_set][nama_r] = h
        cetak_set(nama_set, golden, hasil[nama_set], token_dok)

    if len(semua_set) > 1:
        print("\n=== ringkasan recall@1 ===")
        print(f"{'retriever':<18}" + "".join(f"{n:>10}" for n in semua_set))
        for nama_r in retriever:
            baris = "".join(f"{hasil[n][nama_r]['recall@1']:>10.2f}" for n in semua_set)
            print(f"{nama_r:<18}{baris}")

    # Simpan hasil mentah + tabel markdown, supaya bisa dibandingkan antar-run.
    FOLDER_HASIL.mkdir(exist_ok=True)
    jejak = {
        "waktu": datetime.now().isoformat(timespec="seconds"),
        "korpus": args.korpus,
        "dokumen": len(dokumen),
        "model_dense": getattr(retriever.get("dense"), "encoder", None).nama
        if retriever.get("dense") else None,
        "detik": round(time.perf_counter() - mulai, 1),
        "hasil": hasil,
    }
    nama_berkas = f"benchmark_{args.korpus}"
    (FOLDER_HASIL / f"{nama_berkas}.json").write_text(
        json.dumps(jejak, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    baris_md = [f"# Hasil benchmark {args.korpus} ({jejak['waktu']})", "",
                f"Dokumen: {len(dokumen)}. Model dense: `{jejak['model_dense']}`.", ""]
    for nama_set, golden in semua_set.items():
        baris_md += [f"## {nama_set} ({len(golden)} query, cakupan kata "
                     f"{cakupan_kata(golden, token_dok):.0%})", "",
                     "| retriever | R@1 | R@3 | R@5 | MRR | nDCG@10 | ms/query |",
                     "|---|---:|---:|---:|---:|---:|---:|"]
        for nama_r, h in hasil[nama_set].items():
            baris_md.append(
                f"| {nama_r} | {h['recall@1']:.2f} | {h['recall@3']:.2f} | {h['recall@5']:.2f} "
                f"| {h['mrr']:.2f} | {h['ndcg@10']:.2f} | {h['ms_rata2']:.1f} |"
            )
        baris_md.append("")
    (FOLDER_HASIL / f"{nama_berkas}.md").write_text("\n".join(baris_md), encoding="utf-8")
    print(f"\nhasil disimpan: results/{nama_berkas}.json, results/{nama_berkas}.md "
          f"({jejak['detik']}s)")


if __name__ == "__main__":
    main()