# SOP Payroll Bulanan

Pemilik proses: HR Admin. Penanggung jawab akhir: Pemilik Akun.

## Kalender tetap

| Tanggal | Aktivitas |
|---|---|
| 1-24 | koreksi kehadiran berjalan; karyawan mengajukan cuti/lembur |
| 25, 23.59 | **cut-off**: data kehadiran dikunci untuk periode berjalan |
| 26 | HR memeriksa rekap: absen tanpa keterangan, lembur belum disetujui |
| 27 | payroll dihitung sistem; HR memeriksa sampel 10% slip |
| 28 | transfer bank dijalankan dan slip dikirim ke email karyawan |
| 1 bulan berikutnya | arsip periode ditutup permanen |

Jika tanggal 28 jatuh pada hari libur atau akhir pekan, transfer dimajukan ke
hari kerja terakhir sebelum tanggal tersebut.

## Langkah rinci

1. **Sebelum cut-off** — pastikan semua pengajuan cuti dan lembur sudah
   disetujui. Pengajuan yang masih menggantung tidak dihitung.
2. **Hitung** — menu Payroll > Jalankan Periode. Sistem memakai data kehadiran
   yang terkunci pada cut-off.
3. **Periksa anomali** — sistem menandai: gaji negatif, potongan pinjaman
   melebihi sisa, karyawan tanpa rekening, dan karyawan masuk/keluar di
   tengah bulan (prorata).
4. **Setujui** — hanya Pemilik Akun yang bisa menyetujui. Setelah disetujui,
   angka tidak bisa diubah; koreksi harus lewat periode berikutnya.
5. **Transfer** — unduh file transfer bank, unggah ke internet banking. File
   berisi nama penerima, bank, nomor rekening, dan nominal.
6. **Slip gaji** — dikirim otomatis setelah status transfer ditandai selesai.
   Slip bisa diunduh karyawan dari aplikasi.
7. **Arsip** — simpan file transfer dan rekap payroll minimal 10 tahun.

## Kesalahan umum

- **Payroll dijalankan sebelum cut-off** → data kehadiran masih berubah; batalkan
  periode lalu jalankan ulang.
- **Karyawan baru belum punya rekening** → sistem memblokir transfer untuk
  karyawan tersebut, payroll lain tetap jalan.
- **Koreksi setelah approval** → buat penyesuaian (adjustment) di periode
  berikutnya, jangan mengubah periode yang sudah ditutup.
- **Tanggal masuk di tengah bulan** → gaji dihitung prorata berdasarkan hari
  kalender, bukan hari kerja.

## Peran dan izin

| Peran | Bisa |
|---|---|
| HR Admin | menyiapkan, menghitung, memeriksa |
| Pemilik Akun | menyetujui, membuka kunci periode (maksimal 1x per periode) |
| Auditor | melihat, mengunduh, tidak bisa mengubah |