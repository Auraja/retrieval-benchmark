# Panduan Migrasi dari Aplikasi Peserta

Panduan ini untuk tenant yang pindah dari aplikasi absensi "Peserta" ke
Arunika. Migrasi harus selesai sebelum **30 Juni 2026** karena API lama
dihentikan.

## Ringkasan

| Tahap | Durasi | Downtime |
|---|---|---|
| ekspor data dari Peserta | 1 hari | tidak ada |
| pemetaan dan impor | 1 hari | tidak ada |
| uji paralel 2 periode payroll | 2 bulan | tidak ada |
| pemutusan Peserta | 1 hari | 1 hari (hanya untuk penguncian) |

## 1. Ekspor dari Peserta

Menu Laporan > Ekspor Data Karyawan. Hasilnya CSV dengan 12 kolom. Jangan ubah
nama kolom; ubah isinya saja bila perlu.

## 2. Pemetaan kolom

| Kolom Peserta | Kolom Arunika |
|---|---|
| `employee_code` | `NIK` |
| `full_name` | `nama` |
| `join_date` | `tanggal_masuk` |
| `basic_salary` | `gaji_pokok` |
| `fixed_allowance` | `tunjangan` |
| `bank_code` | `bank` |
| `account_no` | `no_rekening` |

Kolom `department`, `position`, `email`, `npwp`, dan `ptkp_status` namanya sama
dan bisa langsung dipakai.

## 3. Hal yang perlu diperiksa

- **NIK**: Peserta memakai kode internal, bukan NIK. Cocokkan lewat NIK asli
  dari data HR; jika tidak ada, gunakan nomor paspor untuk WNA.
- **Karyawan nonaktif**: jangan diimpor sebagai aktif. Set `tanggal_keluar`.
- **Gaji terakhir**: jika ada kenaikan setelah ekspor, perbarui sebelum payroll
  pertama di Arunika.
- **Pinjaman karyawan**: saldo pinjaman tidak ikut terekspor; masukkan manual
  lewat menu Pinjaman.

## 4. Uji paralel

Jalankan payroll di Arunika dan Peserta untuk 2 periode berturut-turut.
Bandingkan total per karyawan. Selisih harus nol sebelum memutuskan pindah.
Simpan kedua rekap sebagai bukti.

## 5. Pemutusan

Setelah 2 periode cocok: kunci periode terakhir di Peserta, ekspor arsip, lalu
nonaktifkan akun. Data absensi 5 tahun tetap bisa diminta ke Arunika.

## Bantuan

Sesi migrasi gratis 2 jam untuk paket Bisnis dan Enterprise. Ajukan lewat
dukungan@arunika.id dengan subjek "Migrasi Peserta".