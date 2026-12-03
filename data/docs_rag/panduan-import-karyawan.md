# Panduan Impor Karyawan (CSV)

## Batasan file

- Format: CSV, pemisah koma, encoding UTF-8 (tanpa BOM).
- Maksimal 5.000 baris per file.
- Ukuran maksimal 10 MB.
- Baris pertama wajib berisi nama kolom persis seperti tabel di bawah.

## Kolom wajib (12)

| Kolom | Contoh | Catatan |
|---|---|---|
| NIK | 3171234567890001 | unik; WNA pakai nomor paspor |
| nama | Siti Rahmawati | nama lengkap tanpa gelar |
| email | siti@contoh.co.id | dipakai untuk aktivasi akun |
| jabatan | Kasir | teks bebas |
| departemen | Operasional | harus sama dengan daftar departemen |
| tanggal_masuk | 2024-03-01 | format YYYY-MM-DD |
| gaji_pokok | 4500000 | angka tanpa titik/koma |
| tunjangan | 500000 | angka; isi 0 jika tidak ada |
| bank | BCA | kode bank 3 huruf |
| no_rekening | 1234567890 | angka, tanpa spasi |
| npwp | 091234567890000 | 15 digit; kosongkan jika belum ada |
| status_ptkp | TK/0 | TK/0, K/0, K/1, K/2, K/3 |

## Kolom opsional

`tanggal_keluar`, `status_karyawan` (tetap/kontrak/magang), `catatan`.

## Kesalahan yang sering muncul

| Pesan | Penyebab | Perbaikan |
|---|---|---|
| NIK ganda | NIK sudah ada di sistem | gabungkan atau nonaktifkan data lama |
| Format tanggal salah | 01/03/2024 | ubah ke 2024-03-01 |
| Bank tidak dikenal | kode bank salah | pakai kode 3 huruf yang terdaftar |
| Departemen tidak ditemukan | beda huruf besar/kecil | buat departemen dulu di menu Pengaturan |

## Setelah impor

Sistem menampilkan ringkasan: jumlah berhasil, gagal, dan dilewati. Data yang
gagal tidak masuk sama sekali; perbaiki lalu impor ulang hanya baris tersebut.
Impor tidak menghapus data lama — gunakan menu Nonaktifkan untuk karyawan yang
sudah keluar.