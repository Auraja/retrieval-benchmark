# Changelog v3

Dirilis 14 Agustus 2025.

## Fitur baru

- **Geofencing**: batas radius lokasi kerja, default 100 meter, bisa diatur
  50-500 meter. Check-in di luar radius ditolak dan dicatat sebagai percobaan.
- **Mode kiosk**: tablet bisa dipakai sebagai mesin absensi wajah; layar tidak
  bisa ditutup tanpa PIN admin.
- **Koreksi kehadiran**: admin bisa memperbaiki jam masuk/keluar dengan alasan
  wajib; semua koreksi masuk audit log.
- **Ekspor rekap**: Excel dan CSV, filter per departemen dan rentang tanggal.

## Perbaikan

- Perhitungan lembur shift malam tidak lagi memotong 1 jam istirahat dua kali.
- Slip gaji PDF sekarang menampilkan potongan pinjaman secara terpisah.
- Impor CSV menolak file dengan kolom duplikat (sebelumnya diam-diam memakai
  kolom terakhir).

## Perubahan perilaku

- API v2: field `employee_code` masih diterima, tetapi sudah ditandai usang.
- Payroll yang disetujui tidak bisa dibatalkan; gunakan penyesuaian periode
  berikutnya.

## Catatan migrasi

Tidak ada langkah wajib. Tenant yang ingin memakai geofencing perlu mengisi
alamat dan radius di menu Lokasi sebelum fitur aktif.