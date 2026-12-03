# Postmortem Insiden 3 Desember 2025

**Status:** selesai. **Durasi:** 4 jam 5 menit (09.15-13.20 WIB).
**Dampak:** 380 tenant gagal membuat file transfer bank pada payroll; slip gaji
tertunda. Tidak ada transfer ganda.

## Ringkasan

API bank mitra utama mengalami pemeliharaan mendadak tanpa pemberitahuan.
Permintaan pembuatan file transfer menggantung sampai timeout 60 detik, lalu
gagal. Sistem mencoba ulang otomatis 3 kali, tetapi semuanya kena periode
pemeliharaan yang sama.

## Garis waktu

| Waktu | Kejadian |
|---|---|
| 09.15 | tingkat kegagalan pembuatan file transfer naik ke 62% |
| 09.22 | alert error rate menyala |
| 09.40 | bank mengonfirmasi pemeliharaan sampai 12.30 |
| 10.05 | jalur cadangan (bank mitra kedua) diaktifkan manual |
| 12.30 | API bank utama kembali |
| 13.20 | semua antrean payroll selesai diproses |

## Akar masalah

1. Tidak ada jalur cadangan otomatis ke bank mitra kedua.
2. Status pemeliharaan bank tidak dipantau; baru diketahui lewat telepon.
3. Retry otomatis memakai jeda pendek (10 detik) sehingga menghabiskan kuota.

## Yang berjalan baik

- Tidak ada transfer ganda: file yang gagal tidak pernah terkirim.
- Tenant diberi notifikasi dalam 45 menit.

## Tindakan perbaikan

| Tindakan | Pemilik | Tenggat |
|---|---|---|
| failover otomatis ke bank mitra kedua | Integrasi | 15 Jan 2026 |
| pemantauan halaman status bank tiap 5 menit | SRE | 20 Des 2025 |
| retry dengan jeda eksponensial (1, 2, 4 menit) | Integrasi | 10 Jan 2026 |
| tombol " kirim ulang payroll" di dashboard admin | Produk | 31 Jan 2026 |

## Pelajaran

Ketergantungan pada satu penyedia eksternal harus punya jalur kedua yang sudah
diuji, bukan hanya didokumentasikan.