# Runbook: Sinkronisasi Mesin Tertunda

Gejala: data check-in di mesin fingerprint belum muncul di dashboard lebih dari
10 menit, sementara check-in lewat ponsel normal.

## Dampak

Karyawan tetap bisa check-in di mesin (data tersimpan lokal), tetapi rekap
kehadiran dan payroll bisa terlambat. Data tidak hilang selama mesin menyala.

## Pemeriksaan cepat (5 menit)

1. Buka menu Pengaturan > Perangkat. Status mesin harus `online`. Jika `offline`,
   masalahnya jaringan di lokasi, bukan server.
2. Buka dashboard internal > Antrean. Lihat panjang antrean `absensi.ingest`.
   Normal: di bawah 500. Waspada: di atas 5.000. Kritis: di atas 50.000.
3. Cek waktu server mesin. Jam mesin yang meleset lebih dari 5 menit membuat
   data ditolak sebagai "masa depan".
4. Cek halaman status: https://status.arunika.id.

## Tindakan

| Kondisi | Tindakan |
|---|---|
| Antrean < 5.000 | tunggu 15 menit; biasanya selesai sendiri |
| Antrean 5.000-50.000 | tambah worker ingest (maksimal 8 worker) |
| Antrean > 50.000 | hentikan impor massal jika ada, eskalasi ke on-call platform |
| Mesin offline | minta pelanggan restart jaringan; data lokal tetap aman |
| Jam mesin meleset | sinkronkan NTP di mesin, lalu kirim ulang data |

## Yang TIDAK boleh dilakukan

- Jangan menghapus antrean `absensi.ingest`. Data yang belum diproses akan
  hilang permanen dan tidak bisa dipulihkan dari mesin.
- Jangan menaikkan worker lebih dari 8 tanpa persetujuan platform; database
  akan kehabisan koneksi.
- Jangan menjalankan ulang payroll saat antrean masih panjang.

## Setelah pulih

1. Pastikan panjang antrean turun di bawah 500.
2. Bandingkan jumlah check-in hari itu di mesin dengan dashboard.
3. Jika ada selisih, jalankan alat `rekonsiliasi` per lokasi (butuh izin
   platform).
4. Catat kejadian di log insiden, termasuk penyebab dan durasi.

## Kontak eskalasi

On-call platform: kanal #incident di Slack internal. P1: telepon piket
(+62-21-5000-1234). Sertakan tenant, lokasi, dan panjang antrean saat melapor.