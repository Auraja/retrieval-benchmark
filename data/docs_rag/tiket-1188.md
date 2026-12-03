# Tiket #1188 — Check-in ditolak "waktu tidak valid"

**Tenant:** Toko Roti Ananda (Gratis, 9 karyawan)
**Dibuka:** 18 Februari 2026, 07.55 WIB
**Ditutup:** 18 Februari 2026, 08.35 WIB (40 menit)

## Keluhan

Semua check-in pagi ini ditolak dengan pesan "waktu tidak valid". Karyawan
mencoba lewat tablet kiosk di toko.

## Investigasi

1. Log server menunjukkan permintaan ditolak karena `waktu` lebih dari 5 menit
   di masa depan (aturan API v3).
2. Jam tablet kiosk menunjukkan **2023-11-02**, bukan 2026-02-18. Baterai tablet
   pernah dicabut dan jam kembali ke setelan pabrik.
3. Check-in lewat ponsel karyawan berjalan normal, jadi masalahnya di perangkat.

## Solusi

- Aktifkan sinkronisasi waktu otomatis (NTP) di tablet.
- Restart aplikasi kiosk.
- Check-in uji berhasil; data yang tertunda dikirim ulang dari antrean lokal.

## Tindak lanjut

- Tambahkan pemeriksaan jam perangkat saat kiosk pertama kali dibuka: jika
  selisih lebih dari 5 menit, tampilkan peringatan.
- Dokumentasikan di runbook: jam perangkat adalah penyebab umum penolakan.

## Pelajaran

Pesan error "waktu tidak valid" terlalu umum. Akan diubah menjadi "jam
perangkat tidak sinkron" pada rilis berikutnya.