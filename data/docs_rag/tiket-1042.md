# Tiket #1042 — Check-in ditolak "di luar radius"

**Tenant:** Klinik Sehat Bersama (Bisnis, 34 karyawan)
**Dibuka:** 5 Februari 2026, 08.12 WIB
**Ditutup:** 5 Februari 2026, 10.05 WIB (1 jam 53 menit)

## Keluhan

Tiga karyawan shift pagi tidak bisa check-in lewat aplikasi ponsel. Muncul pesan
"lokasi di luar radius". Mereka berdiri di depan klinik.

## Investigasi

1. Lokasi `klb-02` (cabang Bekasi) terdaftar, radius 100 meter.
2. Titik pusat lokasi di peta bergeser sekitar 180 meter dari gedung sebenarnya
   — kemungkinan salah tarik pin saat pendaftaran.
3. Karyawan yang gagal memang berada di sisi gedung yang jauh dari pin.

## Solusi

- Radius lokasi `klb-02` diubah dari 100 m menjadi **250 m** (masih dalam batas
  50-500 m).
- Pin dipindahkan ke tengah gedung.
- Uji check-in ulang oleh admin: berhasil.

## Tindak lanjut

- Tambahkan petunjuk "letakkan pin di tengah gedung" pada panduan onboarding.
- Saran untuk tenant: mulai dengan radius 150 m, kecilkan setelah seminggu.

## Pelajaran

Radius default cocok untuk gedung kecil; untuk gedung bertingkat atau kampus,
radius perlu lebih besar. Tidak ada bug aplikasi.