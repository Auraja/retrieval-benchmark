# retrieval-benchmark

Mengukur retrieval untuk teks Indonesia, bukan memakai vector database lalu
berharap hasilnya bagus.

Tujuannya satu: **tahu metode mana yang benar-benar lebih baik, dan seberapa
besar bedanya.** Kalau tidak bisa diukur, berarti tidak tahu.

## Isi repo

```
data/
├── docs/               26 dokumen (artikel Wikipedia Indonesia, ±5 KB masing-masing)
├── golden_set.jsonl    33 query, nama entitas disebut
└── golden_set_hard.jsonl  36 query, nama entitas tidak disebut
bm25.py                 baseline BM25 (Okapi) + evaluator
perluas_golden.py       penambah query untuk dokumen baru (idempoten)
```

## Jalankan

```bash
python bm25.py
```

Tanpa dependensi eksternal. Tokenisasi: huruf kecil, ambil alfanumerik, buang
stopword Indonesia seadanya.

## Garis dasar sekarang

| Set uji | recall@1 | recall@3 | recall@5 | MRR |
|---|---:|---:|---:|---:|
| mudah (33 query) | 0.97 | 1.00 | 1.00 | 0.98 |
| sulit (36 query) | 0.94 | 0.97 | 1.00 | 0.97 |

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

## Catatan penting: skor tinggi belum berarti bagus

Dengan **8 dokumen** (sebelum korpus diperbesar), BM25 mendapat **1.00 di semua
metrik untuk dua set sekaligus**. Itu bukan prestasi — itu tanda set ujinya
terlalu mudah. Setiap dokumen membahas topik yang jauh berbeda, jadi satu kata
kunci sudah cukup.

Setelah korpus jadi 26 dokumen dengan topik yang sengaja berdekatan (4 gunung,
3 danau, 5 makanan, 4 warisan budaya) dan golden set diperluas ke semua dokumen
(33 + 36 query), skornya baru turun ke 0.97 / 0.94. Artinya benchmark ini
**masih terlalu mudah**, dan itu dicatat di sini supaya tidak terbaca sebagai
"BM25 sudah cukup untuk semua kasus".

Tahap berikutnya yang masuk akal:

- tambah query yang memakai **sinonim** (kata yang tidak ada di dokumen), bukan
  cuma menghapus nama entitas
- tambah dokumen yang benar-benar mirip (mis. dua artikel tentang danau yang
  sama-sama punya bagian "kedalaman")
- baru setelah itu bandingkan dengan dense retrieval; kalau BM25 sudah 1.00,
  dense tidak akan kelihatan manfaatnya

## Batasan

- Korpus kecil dan hasil potong (6.000 karakter pertama tiap artikel). Bagian
  akhir artikel tidak ikut diuji.
- Golden set ditulis manual, jadi ada bias penulis: pertanyaannya cenderung
  memakai kata yang ada di dokumen.
- Belum ada chunking. Satu dokumen = satu unit retrieval.
- Belum mengukur latency dan biaya.