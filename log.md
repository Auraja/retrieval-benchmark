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

## 2026-12-03 — set sinonim

- `data/golden_set_sinonim.jsonl`: 26 query yang kata-katanya sengaja tidak
  muncul di dokumen (parafrase, bukan hapus nama entitas).
- Evaluator sekarang menghitung **cakupan kata**: persentase kata query yang ada
  di dokumen kunci. Ini yang membuat ketiga set bisa dibandingkan adil.
- Hasil: mudah 0.97 | sulit 0.94 | sinonim **0.65** (cakupan 72% / 92% / 58%).
- recall@3 sinonim tetap 0.96 -> BM25 masih layak jadi penyaring kandidat,
  yang lemah adalah pengurutannya. Ini memberi alasan konkret untuk mencoba
  reranker, bukan dense retrieval buta-buta.
- Dua query terasa terlalu mudah (cakupan 100%) dan diganti supaya set-nya
  homogen: wayang dan bendera.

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

## 2026-12-03 — dense, chunking, reranker, generator LLM

- Harness baru: `ragbench/` (bm25, dense, fusion, rerank, chunk, chunked,
  metrics, hf_onnx, generate) + `benchmark.py` + `rag.py`.
- Model dijalankan lewat **ONNX** (`onnxruntime` + `tokenizers`), bukan torch.
  Alasan: `transformers` global (4.41) bentrok dengan `huggingface-hub` 2.4,
  dan venv cuma menambah kerja. Vektor disimpan di `data/index/*.npz`, model di
  `data/model/`.
- Embedding yang dipakai: `LazarusNLP/all-indo-e5-small-v4` (384 dim, BERT 12
  layer, awalan `query:`/`passage:`, mean pooling + L2).
- Reranker: `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1`.
- Generator: `qwen3.7-plus` lewat Token Plan (`ALIBABA_TOKEN_PLAN_*` di .env).

### Hasil recall@1

| retriever | mudah | sulit | sinonim | ms/query |
|---|---:|---:|---:|---:|
| bm25 | 0.97 | 0.94 | 0.65 | 0.3 |
| bm25+chunk | 0.97 | 1.00 | 0.73 | 2.8 |
| dense | 1.00 | 0.64 | 0.58 | 30 |
| dense+chunk | 1.00 | 0.78 | 0.62 | 31 |
| hybrid | 1.00 | 0.81 | 0.65 | 31 |
| hybrid+chunk | 1.00 | 0.89 | 0.73 | 33 |
| bm25+rerank | 1.00 | 1.00 | 0.81 | 3000 |
| hybrid+chunk+rerank | 1.00 | 1.00 | 0.81 | 3200 |

- Chunking 700/200 menaikkan semua retriever dan praktis gratis.
- Dense TIDAK mengalahkan BM25 di korpus ini (0.62 vs 0.73 di sinonim). Dugaan
  sementara: model kecil tanpa fine-tuning retrieval + dokumen Wikipedia
  panjang. Ini dicatat sebagai hasil, bukan disembunyikan.
- Hybrid = komponen terbaiknya, tidak menambah (0.73 = bm25+chunk).
- Reranker satu-satunya lompatan besar (0.73 -> 0.81 sinonim, 0.89 -> 1.00
  sulit), tapi 3 detik/query di CPU.
- recall@3 hampir semua 1.00: kandidat sudah benar, urutan yang salah.

### Catatan

- `transformers` 4.57.6 + `huggingface-hub` 0.36.2 sempat dicoba di venv; akhirnya
  dibuang karena ONNX bebas dari konflik versi dan tidak butuh torch.
- `diagnosa_dense.py` membuktikan masalahnya: R@1 set sulit 0.64 (dokumen utuh)
  -> 0.78 (potongan 700 karakter).

## 2026-12-03 — korpus kedua: dokumen operasional (`rag`)

- 26 dokumen baru di `data/docs_rag/` (Arunika fiktif): FAQ, SOP, tabel harga
  versi 2025 & 2026, tiket, postmortem, changelog, email, kebijakan, runbook.
  Panjang 0,4-4 KB, format campuran.
- Golden set 46 query campuran (`data/golden_rag.jsonl`). 10 query awal tidak
  adil (gold-nya ambigu, dijawab beberapa dokumen) dan diganti.
- `benchmark.py --korpus rag`, `rag.py --korpus rag`, hasil di
  `results/benchmark_rag.*`.

### Hasil recall@1

| retriever | rag | wiki (sinonim) |
|---|---:|---:|
| bm25 | 0.80 | 0.65 |
| bm25+chunk | 0.80 | 0.73 |
| dense | 0.74 | 0.58 |
| dense+chunk | 0.76 | 0.62 |
| hybrid | 0.87 | 0.65 |
| hybrid+chunk | 0.89 | 0.73 |
| rerank (bm25) | 1.00 | 0.81 |

- Chunking datar di dokumen pendek; justru R@3 turun 1.00 -> 0.96.
- Hybrid baru terasa di sini (+0.07), karena kesalahan BM25 dan dense berbeda.
- Reranker 1.00 pada 46 query = set uji jenuh, bukan bukti sempurna.

### Bersih-bersih

- Log run dihapus; hasil ringkas tetap di `results/benchmark_{wiki,rag}.md`.
- File `.part` sisa unduhan dibersihkan.

## Yang belum

- Model embedding kedua sebagai pembanding (multilingual-e5-small).
- Tuning ukuran chunk (300/700/1200) per jenis dokumen.
- Stemming Indonesia.
- Evaluasi kualitas jawaban LLM (sekarang baru evaluasi retrieval).