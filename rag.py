"""RAG: ambil potongan dokumen yang relevan, lalu minta LLM menjawab dari itu.

    python rag.py "siapa yang menandatangani naskah proklamasi?"
    python rag.py "kadal terbesar di dunia" --metode hybrid --top 4
    python rag.py --uji            # beberapa contoh sekaligus

Konfigurasi LLM di .env (lihat .env.example). Tanpa .env, mode ekstraktif:
program menampilkan potongan paling relevan tanpa menyusun jawaban.
"""

from __future__ import annotations

import argparse
import textwrap

from ragbench.data import KORPUS, muat_dokumen
from ragbench.generate import LLM

SISTEM = (
    "Anda asisten yang menjawab hanya berdasarkan konteks yang diberikan. "
    "Jawab dalam bahasa Indonesia, singkat (1-3 kalimat), sebutkan nomor sumber "
    "seperti [1], dan jangan menuliskan proses berpikir. "
    "Kalau konteks tidak memuat jawabannya, katakan tidak ada di konteks."
)


class PencariRAG:
    """Cari di tingkat chunk, lalu ambil satu chunk terbaik per dokumen.

    Konteks untuk LLM sebaiknya potongan yang relevan, bukan seluruh dokumen
    5 KB: lebih murah, lebih fokus, dan tidak tenggelam.
    """

    def __init__(self, metode: str, dokumen: dict[str, str]):
        from ragbench.bm25 import BM25
        from ragbench.chunk import potong_dokumen

        self.metode = metode
        self.chunk, self.peta = potong_dokumen(dokumen)
        bm25 = BM25(self.chunk)

        if metode == "bm25":
            self.dasar = bm25
            return

        from ragbench.dense import DenseIndex, Encoder

        dense = DenseIndex(self.chunk, Encoder(verbose=True), verbose=True)
        if metode == "dense":
            self.dasar = dense
            return

        from ragbench.fusion import GabunganRRF

        self.dasar = GabunganRRF(bm25, dense, kandidat=10)

    def cari(self, query: str, k: int = 4) -> list[tuple[str, str, float]]:
        dipakai, keluaran = set(), []
        for cid, skor in self.dasar.rank(query, k=k * 4):
            doc = self.peta[cid]
            if doc in dipakai:
                continue
            dipakai.add(doc)
            keluaran.append((doc, self.chunk[cid], skor))
            if len(keluaran) == k:
                break
        return keluaran


def susun_konteks(hasil: list[tuple[str, str, float]]) -> str:
    blok = []
    for i, (doc, teks, skor) in enumerate(hasil, start=1):
        isi = teks.replace("\n", " ")
        blok.append(f"[{i}] {doc} (skor {skor:.2f})\n{isi}")
    return "\n\n".join(blok)


def jawab(pencari: "PencariRAG", pertanyaan: str, top: int, pakai_llm: bool,
          llm: LLM | None = None) -> None:
    hasil = pencari.cari(pertanyaan, k=top)

    print(f"\npertanyaan : {pertanyaan}")
    print(f"metode     : {pencari.metode} + chunk (top {top})")
    print("dokumen    : " + ", ".join(f"{d} ({s:.2f})" for d, _, s in hasil))

    konteks = susun_konteks(hasil)
    if not pakai_llm:
        print("\n--- mode ekstraktif (tanpa LLM) ---")
        print(textwrap.shorten(konteks, width=700, placeholder=" ..."))
        return

    llm = llm or LLM()
    if not llm.siap:
        print("\n[!] .env belum diisi (API key / base URL). Menampilkan konteks saja.\n")
        print(textwrap.shorten(konteks, width=700, placeholder=" ..."))
        return

    pesan = f"Konteks:\n{konteks}\n\nPertanyaan: {pertanyaan}\nJawaban:"
    try:
        keluaran = llm.tanya(pesan, sistem=SISTEM, suhu=0.1, maks_token=400)
    except RuntimeError as exc:
        print(f"\n[!] gagal memanggil LLM: {exc}")
        return

    print(f"\n--- jawaban ({keluaran['model']}) ---")
    print(keluaran["teks"])
    if keluaran["token_masuk"] is not None:
        print(f"\ntoken: masuk {keluaran['token_masuk']}, keluar {keluaran['token_keluar']}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("pertanyaan", nargs="?", help="pertanyaan yang mau dijawab")
    parser.add_argument("--korpus", default="rag", choices=list(KORPUS),
                        help="rag (dokumen operasional) atau wiki (ensiklopedia)")
    parser.add_argument("--metode", default="hybrid", choices=["bm25", "dense", "hybrid"])
    parser.add_argument("--top", type=int, default=4)
    parser.add_argument("--tanpa-llm", action="store_true")
    parser.add_argument("--uji", action="store_true", help="jalankan 3 contoh pertanyaan")
    args = parser.parse_args()

    dokumen = muat_dokumen(args.korpus)
    llm = None if args.tanpa_llm else LLM()
    if llm is not None and llm.siap:
        print(f"LLM: {llm.model} via {llm.base}")

    pencari = PencariRAG(args.metode, dokumen)

    if args.uji:
        contoh = [
            "reptil raksasa pemakan bangkai yang hidup di pulau kering",
            "kain bermotif yang dibuat dengan menorehkan lilin panas",
            "siapa saja yang menandatangani naskah proklamasi?",
        ]
        for q in contoh:
            jawab(pencari, q, args.top, not args.tanpa_llm, llm)
        return

    if not args.pertanyaan:
        parser.error("isi pertanyaan atau pakai --uji")
    jawab(pencari, args.pertanyaan, args.top, not args.tanpa_llm, llm)


if __name__ == "__main__":
    main()