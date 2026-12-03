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

## 2026-12-03 — golden set diperluas ke 26 dokumen

- 18 dokumen baru (gunung, danau, makanan, warisan budaya, sejarah) dapat query:
  mudah 15 -> 33, sulit 10 -> 36. Dibuat lewat `perluas_golden.py` (idempoten).
- Hasil: mudah recall@1 0.97, sulit 0.94 (sebelumnya 0.93 / 1.00 dengan set
  yang cuma mencakup 8 dokumen — jadi angka lama itu tidak sebanding).
- Tiga kegagalan, semuanya query yang sah:
  - #11 Danau Toba -> Singkarak (kata "Toba" ada di dokumen Singkarak).
  - #116 Bromo (4 kabupaten) -> Merapi; Merapi menang karena kata "kabupaten"
    lebih sering muncul. Bukti BM25 tidak peka frasa.
  - #121 Maninjau (52.000 tahun) -> Danau Toba; tahun unik kalah oleh kata umum
    yang bertumpuk di dokumen panjang.
- Pelajaran: menambah dokumen mirip menurunkan skor jauh lebih efektif daripada
  menghapus nama entitas dari query. 1.00 -> 0.94.
- Catatan teknis: `append` ke jsonl tanpa newline di akhir file membuat JSON
  rusak; `perluas_golden.py` sekarang menjaganya.