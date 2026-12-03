# retrieval-benchmark

Mengukur retrieval untuk teks Indonesia, bukan memakai vector database lalu
berharap hasilnya bagus.

Tujuannya satu: **tahu metode mana yang benar-benar lebih baik, dan seberapa
besar bedanya.** Kalau tidak bisa diukur, berarti tidak tahu.

## Isi repo

```
data/
├── docs/               26 dokumen (artikel Wikipedia Indonesia, ±5 KB masing-masing)
├── golden_set.jsonl    15 query, nama entitas disebut
└── golden_set_hard.jsonl  10 query, nama entitas tidak disebut
bm25.py                 baseline BM25 (Okapi) + evaluator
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
| mudah (15 query) | 0.93 | 1.00 | 1.00 | 0.97 |
| sulit (10 query) | 1.00 | 1.00 | 1.00 | 1.00 |

Satu-satunya yang meleset di top-1:

```
#11 "Berapa kedalaman maksimum Danau Toba?"  gold=danau-toba  dapat=singkarak
```

Wajar: keduanya danau, dan kata "kedalaman"/"meter" muncul di dua dokumen.
BM25 tidak tahu bahwa pertanyaannya tentang Toba, bukan Singkarak.

## Catatan penting: skor tinggi belum berarti bagus

Dengan **8 dokumen** (sebelum korpus diperbesar), BM25 mendapat **1.00 di semua
metrik untuk dua set sekaligus**. Itu bukan prestasi — itu tanda set ujinya
terlalu mudah. Setiap dokumen membahas topik yang jauh berbeda, jadi satu kata
kunci sudah cukup.

Setelah korpus jadi 26 dokumen dengan topik yang sengaja berdekatan (4 gunung,
3 danau, 5 makanan, 4 warisan budaya), baru muncul satu kesalahan. Artinya
benchmark ini **masih terlalu mudah**, dan itu dicatat di sini supaya tidak
terbaca sebagai "BM25 sudah cukup untuk semua kasus".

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