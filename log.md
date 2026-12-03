# Log

## 2026-12-03 — mulai

- Korpus awal 8 artikel Wikipedia Indonesia, dipotong 6.000 karakter pertama.
- Golden set 15 query. Hasil BM25: **1.00 di semua metrik** (recall@1, @3, @5, MRR).
- Curiga skornya palsu. Tambah set kedua (10 query tanpa nama entitas): **tetap 1.00**.
- Kesimpulan: masalahnya bukan nama entitas, tapi korpusnya terlalu mudah — tiap
  dokumen topiknya jauh, jadi satu kata kunci sudah menang.
- Korpus diperbesar ke 26 dokumen dengan topik berdekatan (4 gunung, 3 danau,
  5 makanan, 4 warisan budaya, 2 sejarah).
- Hasil sekarang: mudah recall@1 0.93, sulit 1.00. Yang meleset:
  "kedalaman maksimum Danau Toba" dapat Singkarak.
- Catatan untuk diri sendiri: skor 1.00 di korpus kecil itu jebakan. Kalau semua
  metode dapat 1.00, benchmark-nya yang belum selesai, bukan metode-nya yang hebat.

## Yang belum

- Query bersinonim (kata yang tidak muncul di dokumen).
- Chunking.
- Dense retrieval — sengaja ditunda sampai baseline ini jujur.