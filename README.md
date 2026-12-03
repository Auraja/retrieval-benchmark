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
└── golden_set_sinonim.jsonl  26 query, kata-kata di query tidak ada di dokumen
bm25.py                    baseline BM25 (Okapi) + evaluator
perluas_golden.py          penambah query untuk dokumen baru (idempoten)
```

## Jalankan

```bash
python bm25.py
```

Tanpa dependensi eksternal. Tokenisasi: huruf kecil, ambil alfanumerik, buang
stopword Indonesia seadanya.

## Garis dasar sekarang

| Set uji | recall@1 | recall@3 | recall@5 | MRR | cakupan kata |
|---|---:|---:|---:|---:|---:|
| mudah (33 query) | 0.97 | 1.00 | 1.00 | 0.98 | 72% |
| sulit (36 query) | 0.94 | 0.97 | 1.00 | 0.97 | 92% |
| sinonim (26 query) | **0.65** | 0.96 | 1.00 | 0.80 | 58% |

"cakupan kata" = rata-rata persentase kata query yang benar-benar muncul di
dokumen kunci. Set sinonim sengaja memakai kata lain (parafrase), jadi angkanya
paling rendah — dan skornya ikut jatuh paling dalam.

Yang meleset di top-1:

```
#11  "Berapa kedalaman maksimum Danau Toba?"                 gold=danau-toba  dapat=singkarak
#116 "gunung api aktif yang wilayahnya mencakup 4 kabupaten" gold=bromo       dapat=merapi  (#4)
#121 "danau kaldera yang terbentuk sekitar 52.000 tahun lalu" gold=maninjau   dapat=danau-toba
```

Kenapa ini menarik: ketiganya bukan query rusak, tapi kegagalan BM25 yang khas.

- **#11**: kata "Toba" memang ada di dokumen Singkarak (sebagai pembanding
  "setelah Danau Toba"), dan Singkarak punya frasa "panjang maksimum". Query
  yang menyebut nama entitas pun bisa kalah kalau dokumen lain lebih padat
  memuat kata kuncinya.
- **#116**: hanya dokumen Bromo yang menyebut "empat wilayah kabupaten", tapi
  Merapi menang karena kata "kabupaten" lebih sering muncul di sana. BM25
  menghitung kemunculan, bukan kecocokan frasa.
- **#121**: tahun "52.000" hanya ada di dokumen Maninjau, dan tetap kalah dari
  Toba yang lebih kaya kata umum ("danau", "kaldera", "terbentuk"). Panjang
  dokumen dan banyaknya kata umum menutupi sinyal yang sebenarnya paling kuat.

## Temuan utama: BM25 jatuh saat kata diganti

Set sinonim (26 query) memakai kata yang **tidak ada** di dokumen, mis.
"genangan air raksasa bekas letusan gunung purba" untuk Danau Toba, atau
"boneka pipih yang dimainkan di balik layar" untuk wayang.

Hasilnya:

```
                     cakupan kata    recall@1    recall@3
mudah / sulit            72-92%        0.94-0.97    0.97-1.00
sinonim                     58%          0.65         0.96
```

Dua hal yang bisa dibaca dari angka ini:

1. **BM25 tidak paham makna.** Begitu kata kunci diganti parafrase, top-1
   kehilangan sepertiga jawabannya (0.94 -> 0.65). Yang gagal bukan query
   aneh: "puncak tertinggi di Jawa" dapat Sinabung, "letusan kolosal yang
   memicu gelombang laut" dapat Merapi.
2. **Tapi BM25 masih berguna sebagai penyaring tahap pertama.** recall@3 tetap
   0.96: jawaban benar hampir selalu ada di tiga teratas, hanya urutannya
   salah. Artinya arsitektur yang masuk akal adalah BM25 untuk mencari
   kandidat, lalu *reranker* (dense/cross-encoder) untuk mengurutkan.

## Catatan penting: skor tinggi belum berarti bagus

Dengan **8 dokumen** (sebelum korpus diperbesar), BM25 mendapat **1.00 di semua
metrik untuk dua set sekaligus**. Itu bukan prestasi — itu tanda set ujinya
terlalu mudah. Setiap dokumen membahas topik yang jauh berbeda, jadi satu kata
kunci sudah cukup.

Setelah korpus jadi 26 dokumen dengan topik yang sengaja berdekatan (4 gunung,
3 danau, 5 makanan, 4 warisan budaya, 2 sejarah) dan golden set diperluas ke
semua dokumen (33 + 36 query), skornya baru turun ke 0.97 / 0.94. Baru setelah
set sinonim ditambahkan, benchmark ini benar-benar menguji sesuatu.

Tahap berikutnya yang masuk akal:

- **chunking**: dokumen 5 KB dipotong 200-400 token, supaya dokumen panjang
  tidak menang hanya karena punya lebih banyak kata
- **dense retrieval**: embedding kalimat sebagai pembanding BM25 — sekarang
  baru masuk akal, karena baseline-nya sudah jujur (0.65, bukan 1.00)
- **reranker**: uji apakah kandidat top-10 dari BM25 bisa diurutkan lebih baik
  oleh model dense; ini yang paling mungkin menaikkan recall@1

## Batasan

- Korpus kecil dan hasil potong (6.000 karakter pertama tiap artikel). Bagian
  akhir artikel tidak ikut diuji.
- Golden set ditulis manual, jadi ada bias penulis. Set sinonim sudah menekan
  bias ini (hanya 58% kata query yang muncul di dokumen), tapi tetap bukan
  pengganti query dari pengguna asli.
- Cakupan kata mengukur kata yang sama persis, bukan sinonim yang tertangkap
  stemming — korpus berbahasa Indonesia dan belum ada stemmer.
- Belum ada chunking. Satu dokumen = satu unit retrieval.
- Belum mengukur latency dan biaya.