"""Diagnosa: kenapa dense kalah dari BM25?

Tiga dugaan:
A. dokumen 5 KB dipotong 512 token, lalu mean pooling -> vektor "encer"
B. awalan E5 tidak terpasang / pooling salah
C. modelnya memang lemah untuk bahasa Indonesia

Uji: bandingkan pencarian memakai (1) dokumen utuh, (2) 1.000 karakter pertama,
(3) potongan 700 karakter dengan skor maksimum (chunking kasar).
"""

import numpy as np

from ragbench.data import muat_dokumen, muat_golden
from ragbench.dense import Encoder

dokumen = muat_dokumen()
enc = Encoder(verbose=False)
ids = list(dokumen)
golden = muat_golden("golden_set_hard.jsonl")

# --- cek awalan benar-benar masuk ---
contoh = enc.model.tok.encode_batch(["query: kadal terbesar"])[0]
print("token contoh:", contoh.tokens[:8], "| jumlah:", len(contoh.tokens))

# --- tiga cara membuat vektor dokumen ---
def vec_utuh():
    return enc.encode([dokumen[k] for k in ids], "passage")

def vec_awal(n=1000):
    return enc.encode([dokumen[k][:n] for k in ids], "passage")

def potong(teks, ukuran=700, tumpang=200):
    hasil, i = [], 0
    while i < len(teks):
        hasil.append(teks[i:i + ukuran])
        if i + ukuran >= len(teks):
            break
        i += ukuran - tumpang
    return hasil

def vec_chunk():
    semua = []
    for k in ids:
        potongan = potong(dokumen[k])
        v = enc.encode(potongan, "passage")
        semua.append(v)
    return semua

v_utuh = vec_utuh()
v_awal = vec_awal()
v_chunk = vec_chunk()

def evaluasi(nama, matriks):
    tepat, rr = 0, []
    for baris in golden:
        q = enc.encode([baris["pertanyaan"]], "query")[0]
        if isinstance(matriks, list):
            skor = np.array([float((m @ q).max()) for m in matriks])
        else:
            skor = matriks @ q
        urut = np.argsort(-skor)
        pos = list(urut).index(ids.index(baris["dokumen"])) + 1
        tepat += pos == 1
        rr.append(1 / pos)
    print(f"{nama:<24} R@1 {tepat / len(golden):.2f} | MRR {np.mean(rr):.2f}")

print(f"\nset sulit ({len(golden)} query)")
evaluasi("dokumen utuh", v_utuh)
evaluasi("1000 karakter pertama", v_awal)
evaluasi("potongan 700 (max)", v_chunk)

# --- contoh nyata: satu query, lihat skornya ---
q = "puncak tertinggi di Jawa yang menyemburkan abu tiap setengah jam"
vq = enc.encode([q], "query")[0]
skor = v_utuh @ vq
print("\ncontoh query:", q)
for i in np.argsort(-skor)[:4]:
    print(f"  {ids[i]:<12} {skor[i]:.3f}")