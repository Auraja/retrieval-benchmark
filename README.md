# retrieval-benchmark

Mengukur retrieval untuk teks Indonesia, bukan memakai vector database lalu
berharap hasilnya bagus.

Tujuannya satu: **tahu metode mana yang benar-benar lebih baik, dan seberapa
besar bedanya.** Kalau tidak bisa diukur, berarti tidak tahu.

## Isi repo

```
data/
├── docs/                  26 dokumen (artikel Wikipedia Indonesia, ±5 KB masing-masing)
├── golden_set.jsonl       33 query, nama entitas disebut
├── golden_set_hard.jsonl  36 query, nama entitas tidak disebut
├── golden_set_sinonim.jsonl  26 query, kata di query tidak ada di dokumen
├── index/                 cache vektor (dibuat otomatis)
└── model/                 model ONNX (~470 MB per model, diunduh otomatis)
ragbench/
├── data.py                korpus, golden set, tokenisasi
├── bm25.py                Okapi BM25
├── dense.py               embedding kalimat + index cosine
├── fusion.py              penggabungan peringkat (RRF)
├── rerank.py              cross-encoder untuk mengurutkan ulang
├── hf_onnx.py             unduh model HF + jalankan onnxruntime
├── generate.py            LLM via API OpenAI-compatible (.env)
└── metrics.py             recall@k, MRR, nDCG, latency
bm25.py                    CLI baseline (tanpa dependensi)
benchmark.py               bandingkan semua metode
rag.py                     retrieval + jawaban LLM
results/                   benchmark.json + benchmark.md
perluas_golden.py          penambah query untuk dokumen baru (idempoten)
```

## Metode yang dibandingkan

| nama | cara kerja | biaya |
|---|---|---|
| `bm25` | cocokkan kata + idf, tanpa model | ~0 ms |
| `dense` | embedding kalimat, cosine similarity | satu forward pass per query |
| `hybrid` | gabung bm25 + dense dengan RRF (1/(60+peringkat)) | keduanya |
| `bm25+rerank` | 10 kandidat BM25 dibaca ulang berpasangan oleh cross-encoder | 10 forward pass |
| `hybrid+rerank` | idem, kandidatnya dari hybrid | 10 forward pass |

Model yang dipakai (keduanya kecil, ±470 MB) dijalankan lewat **onnxruntime**,
bukan torch. File ONNX + tokenizer diunduh sekali ke `data/model/<repo>/`.
Tidak perlu `transformers`, tidak perlu venv:

- embedding: `LazarusNLP/all-indo-e5-small-v4` (E5 kecil untuk bahasa Indonesia;
  wajib pakai awalan `query: ` / `passage: `)
- reranker: `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1`

Vektor dokumen disimpan di `data/index/<model>-<sidik>.npz`. Sidiknya hash isi
dokumen, jadi kalau korpus berubah, index lama otomatis tidak dipakai dan
dibuat ulang.

## Jawaban dengan LLM

Retrieval saja belum RAG. `rag.py` mengambil konteks lalu meminta LLM menjawab
dari konteks itu, dengan nomor sumber. Konfigurasi di `.env` (lihat
`.env.example`):

```
ALIBABA_TOKEN_PLAN_API_KEY=...
ALIBABA_TOKEN_PLAN_BASE_URL=https://token-plan.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1
LLM_MODEL=qwen3.7-plus
```

Endpoint-nya OpenAI-compatible, jadi kode ini juga jalan dengan OpenRouter,
Groq, atau server lokal — cukup ganti base URL dan nama model.

## Jalankan

```bash
python bm25.py                          # baseline, tanpa dependensi
pip install -r requirements-embed.txt   # sekali saja (onnxruntime + tokenizers)
python benchmark.py --tanpa-rerank      # bm25 + dense + hybrid
python benchmark.py                     # + reranker

python rag.py "kadal terbesar di dunia" --metode hybrid
python rag.py --uji                     # 3 contoh sekaligus
python rag.py "..." --tanpa-llm         # hanya retrieval
```

## Hasil

recall@1 (tabel lengkap dengan R@3/R@5/MRR/nDCG: `results/benchmark.md`):

| retriever | mudah | sulit | sinonim | ms/query |
|---|---:|---:|---:|---:|
| bm25 | 0.97 | 0.94 | 0.65 | 0.3 |
| bm25+chunk | 0.97 | 1.00 | 0.73 | 2.8 |
| dense | 1.00 | 0.64 | 0.58 | 30 |
| dense+chunk | 1.00 | 0.78 | 0.62 | 31 |
| hybrid | 1.00 | 0.81 | 0.65 | 31 |
| hybrid+chunk | 1.00 | 0.89 | 0.73 | 33 |
| **bm25+rerank** | **1.00** | **1.00** | **0.81** | 3000 |
| hybrid+chunk+rerank | 1.00 | 1.00 | 0.81 | 3200 |

"cakupan kata" per set: mudah 72%, sulit 92%, sinonim 58%.

### Lima hal yang bisa dibaca dari angka ini

1. **Chunking paling murah, paling konsisten.** Memotong dokumen 700 karakter
   menaikkan BM25 di set sulit (0.94 -> 1.00) dan sinonim (0.65 -> 0.73),
   dengan biaya 2.8 ms/query. Tanpa model, tanpa GPU. Sebelum ini, dokumen
   5 KB dipaksa jadi satu vektor/satu unit skor, jadi kalimat yang menjawab
   tenggelam oleh ratusan kalimat lain.

2. **Dense TIDAK mengalahkan BM25 di korpus ini — dan itu hasil yang sah.**
   `all-indo-e5-small-v4` hanya 0.62 di sinonim, di bawah BM25+chunk (0.73).
   Chunking menaikkannya (0.58 -> 0.62; set sulit 0.64 -> 0.78), jadi sebagian
   masalahnya memang pemotongan, bukan modelnya. Tapi sisanya menunjukkan
   model 118 juta parameter tanpa fine-tuning retrieval masih kalah dari
   pencocokan kata pada korpus 26 dokumen yang topiknya sudah berdekatan.

3. **Hybrid tidak menambah di atas komponen terbaiknya.** Hybrid+chunk = 0.73,
   sama persis dengan BM25+chunk. RRF hanya berguna kalau kedua retriever
   membuat kesalahan yang berbeda; di sini dense jarang menang, jadi
   kontribusinya nyaris nol.

4. **Reranker adalah satu-satunya lompatan besar.** Sinonim 0.73 -> 0.81,
   set sulit 0.89 -> 1.00. Harganya 3 detik/query di CPU (10 pasangan
   query-dokumen, 512 token masing-masing) — sekitar 1.000x BM25. Di GPU
   angkanya akan turun drastis, tapi tetap bukan gratis.

5. **recall@3 hampir semua 1.00.** Artinya kandidat yang benar hampir selalu
   sudah terambil; yang salah adalah urutannya. Maka uang paling efektif
   dibelanjakan di tahap pengurutan (reranker), bukan di retriever yang lebih
   mahal.

Contoh kegagalan BM25 tingkat dokumen (sebelum chunking):

```
#11  "Berapa kedalaman maksimum Danau Toba?"                 gold=danau-toba  dapat=singkarak
#116 "gunung api aktif yang wilayahnya mencakup 4 kabupaten" gold=bromo       dapat=merapi  (#4)
#121 "danau kaldera yang terbentuk sekitar 52.000 tahun lalu" gold=maninjau   dapat=danau-toba
```

- **#11**: kata "Toba" ada di dokumen Singkarak (dipakai sebagai pembanding
  "setelah Danau Toba"), dan Singkarak punya frasa "panjang maksimum".
- **#116**: hanya Bromo yang menyebut "empat wilayah kabupaten", tapi Merapi
  menang karena kata "kabupaten" lebih sering muncul.
- **#121**: tahun "52.000" hanya ada di Maninjau, tapi kalah oleh tumpukan kata
  umum di dokumen Toba.

## Catatan penting: skor tinggi belum berarti bagus

Dengan **8 dokumen**, BM25 dulu mendapat **1.00 di semua metrik**. Itu bukan
prestasi — set ujinya terlalu mudah. Setelah korpus jadi 26 dokumen bertopik
berdekatan dan set sinonim ditambahkan, baru benchmark ini menguji sesuatu.

Yang belum masuk akal untuk dikerjakan berikutnya:

- **model embedding kedua** (`intfloat/multilingual-e5-small`) untuk memastikan
  kekalahan dense bukan kebetulan satu model
- **ukuran chunk** (300/700/1200 karakter) — sekarang hanya satu angka yang
  dicoba, tanpa tuning
- **stemming / normalisasi** bahasa Indonesia; sekarang hanya pencocokan persis
- **evaluasi jawaban**, bukan cuma dokumen: apakah jawaban LLM benar dan
  bersumber pada konteks yang diberikan (butuh penilai, bukan hanya recall)

## Batasan

- Korpus kecil dan terpotong (6.000 karakter pertama tiap artikel). Bagian
  akhir artikel tidak ikut diuji.
- Golden set ditulis manual, jadi ada bias penulis. Set sinonim sudah menekan
  bias ini (hanya 58% kata query yang muncul di dokumen).
- Cakupan kata mengukur kata persis, bukan sinonim yang tertangkap stemming.
- Dense hanya diuji dengan satu model kecil, CPU, tanpa fine-tuning retrieval.
- Latency diukur di CPU (12 core, tanpa GPU) — angka reranker 3 detik/query
  bukan angka GPU.