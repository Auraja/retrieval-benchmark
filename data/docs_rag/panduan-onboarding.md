# Panduan Onboarding (Paket Bisnis)

Target: akun siap dipakai dalam 3 hari kerja.

## Hari 1 — Siapkan data

1. Tentukan admin utama (satu orang) dan satu admin cadangan.
2. Kumpulkan data karyawan: NIK, nama, jabatan, departemen, tanggal masuk,
   gaji pokok, tunjangan tetap, bank, nomor rekening, NPWP, status PTKP.
3. Unduh template CSV dari menu Karyawan > Impor. Jangan mengubah nama kolom.
4. Impor maksimal 5.000 baris per file. Jika lebih, pecah menjadi beberapa file.
5. Periksa laporan hasil impor: baris yang gagal akan ditandai beserta alasannya
   (NIK ganda, kolom kosong, format tanggal salah).

## Hari 2 — Atur kebijakan

1. **Lokasi kerja**: tambahkan alamat dan radius geofencing. Default radius
   100 meter; radius bisa diubah 50-500 meter per lokasi.
2. **Shift**: buat shift reguler dan shift malam bila ada. Shift malam
   melewati tengah malam dan dihitung sebagai satu hari kerja.
3. **Cuti**: isi kuota cuti tahunan (default 12 hari) dan aturan carry-over.
4. **Lembur**: pilih pengali lembur (1,5x hari kerja; 2x hari libur).
5. **Potongan**: tambahkan potongan tetap (BPJS Kesehatan 1% karyawan,
   BPJS Ketenagakerjaan 2%, PPh 21 otomatis).

## Hari 3 — Uji dan go-live

1. Jalankan **payroll percobaan** untuk 3 karyawan contoh. Periksa slip gaji.
2. Bandingkan hasil dengan perhitungan manual. Selisih harus nol.
3. Aktifkan mesin fingerprint atau kiosk. Uji check-in dan check-out.
4. Kunci periode uji coba dan mulai periode payroll resmi.
5. Undang karyawan lewat email; mereka akan menerima tautan aktivasi.

## Setelah go-live

- Dua periode pertama sebaiknya dijalankan paralel dengan cara lama.
- Jadwalkan review 30 hari bersama tim dukungan.
- Simpan berita acara serah terima (disediakan otomatis setelah onboarding).

## Hal yang sering terlewat

- NIK karyawan asing (WNA) memakai nomor paspor, bukan NIK 16 digit.
- Karyawan dengan dua jabatan cukup dicatat satu kali; gunakan kolom catatan.
- Bank yang belum terdaftar di daftar transfer harus ditambahkan manual oleh
  admin sebelum payroll dijalankan.