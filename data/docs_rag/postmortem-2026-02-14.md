# Postmortem Insiden 14 Februari 2026

**Status:** selesai. **Durasi:** 6 jam 12 menit (07.40-13.52 WIB).
**Dampak:** 1.240 tenant mengalami keterlambatan sinkronisasi absensi;
payroll pagi di 43 tenant tertunda. Tidak ada data hilang.

## Ringkasan

Satu tenant mengirim 380.000 baris absensi lewat API batch dalam 40 menit.
Antrean `absensi.ingest` di Redis membengkak sampai 1,4 juta pesan dan
menghabiskan memori node; Redis mulai menolak penulisan, sehingga worker
berhenti memproses untuk semua tenant.

## Garis waktu

| Waktu | Kejadian |
|---|---|
| 07.40 | antrean naik dari 200 ke 60.000 |
| 07.52 | alert "antrean > 5.000" menyala (ambang lama) |
| 08.05 | on-call menyadari dampaknya lintas tenant |
| 08.20 | impor massal dihentikan manual |
| 09.10 | Redis ditambah memori darurat |
| 11.30 | antrean turun ke 200.000 |
| 13.52 | antrean normal, semua data terproses |

## Akar masalah

1. Tidak ada batas ukuran batch per tenant (API menerima 500 per permintaan,
   tetapi klien memanggil 760 permintaan berurutan tanpa jeda).
2. Satu antrean dipakai bersama semua tenant, jadi satu pelanggan bisa
   memblokir yang lain.
3. Ambang alert 5.000 terlalu tinggi untuk jam sibuk.

## Yang berjalan baik

- Data di mesin fingerprint tetap aman; tidak ada kehilangan data.
- Runbook sinkronisasi dipakai apa adanya dan akurat.

## Tindakan perbaikan

| Tindakan | Pemilik | Tenggat |
|---|---|---|
| batas 500 kejadian per batch dan 60 permintaan/menit per tenant | Platform | 28 Feb 2026 |
| antrean terpisah per tenant besar | Platform | 15 Mar 2026 |
| alert turun ke 1.000 dengan durasi 5 menit | SRE | 20 Feb 2026 |
| panduan kuota impor di dokumentasi | Docs | 25 Feb 2026 |

## Pelajaran

Antrean bersama adalah titik gagal bersama. Isolasi per tenant lebih penting
daripada menambah worker.