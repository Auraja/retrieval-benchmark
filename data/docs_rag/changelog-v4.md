# Changelog v4

Dirilis 20 Januari 2026.

## Fitur baru

- **Multi-lokasi hingga 5 lokasi** untuk paket Bisnis (sebelumnya 3).
- **API v3**: `karyawan_id` memakai NIK, `waktu` wajib berzona waktu, dan
  endpoint batch maksimal 500 kejadian.
- **Webhook signature v2**: HMAC-SHA256 atas `<timestamp>.<body>`, header
  `X-Arunika-Signature` heksadesimal.
- **Prorata harian**: karyawan masuk/keluar di tengah bulan dihitung per hari
  kalender, bukan pembulatan bulan.
- **Rekonsiliasi absensi**: alat untuk membandingkan data mesin dengan server
  per lokasi.

## Perbaikan

- Impor CSV kini menampilkan nomor baris yang gagal, bukan hanya jumlahnya.
- Check-in ganda dalam menit yang sama mengembalikan 409, bukan membuat dua
  catatan.
- Laporan lembur menghitung ulang dengan benar saat shift melewati tengah malam.

## Yang dihentikan (deprecation)

| Item | Berhenti |
|---|---|
| API v2 (`employee_code`) | 30 Juni 2026 |
| Signature webhook v1 (SHA1) | 31 Maret 2026 |
| Halaman laporan lama | 31 Desember 2026 |

Pelanggan yang masih memakai API v2 diminta menguji v3 di lingkungan sandbox
paling lambat 1 Mei 2026.

## Catatan pembaruan

Pembaruan dilakukan otomatis tanpa downtime. Tenant yang memakai integrasi
kustom perlu memeriksa header signature sebelum 31 Maret 2026.