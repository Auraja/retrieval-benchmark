# API Webhook

Webhook mengirim kejadian ke sistem pelanggan secara real-time, tanpa polling.

## Daftar kejadian

| Event | Kapan dikirim |
|---|---|
| `absensi.created` | setelah check-in/out tercatat |
| `absensi.dikoreksi` | setelah admin mengoreksi kehadiran |
| `payroll.selesai` | setelah transfer bank ditandai selesai |
| `karyawan.dinonaktifkan` | setelah karyawan keluar |

## Format permintaan

```http
POST https://sistem-anda/contoh
Content-Type: application/json
X-Arunika-Timestamp: 1771000000
X-Arunika-Signature: 5f2c...e91
```

Body:

```json
{"event": "absensi.created", "tenant": "tn_8842", "data": {"karyawan_id": "317...", "tipe": "masuk", "waktu": "2026-02-14T08:02:11+07:00"}, "kirim_id": "evt_01HX..."}
```

## Verifikasi tanda tangan

Signature = HMAC-SHA256 dengan secret tenant, atas string
`<timestamp>.<body mentah>`, dikodekan heksadesimal. Bandingkan dengan
perbandingan waktu-konstan. Tolak permintaan jika selisih timestamp lebih dari
5 menit (mencegah replay).

## Perilaku pengiriman

- **Timeout**: 10 detik. Endpoint harus menjawab 2xx dalam waktu itu.
- **Retry**: maksimal 5 kali dengan jeda 1, 2, 4, 8, dan 16 menit.
- **Urutan**: tidak dijamin. Gunakan `kirim_id` untuk mendeteksi duplikat.
- **Kegagalan permanen**: setelah 5 percobaan, event masuk daftar gagal dan
  bisa dikirim ulang manual dari dashboard (disimpan 7 hari).
- **Nonaktif otomatis**: endpoint yang gagal 100 kali berturut-turut selama 24
  jam akan dinonaktifkan; admin menerima email.

## Secret

Secret dibuat saat endpoint pertama kali didaftarkan dan bisa dirotasi di menu
Pengaturan > Webhook. Setelah rotasi, secret lama berlaku 24 jam agar tidak ada
event yang hilang saat migrasi.

## Batas

- Maksimal 5 endpoint per tenant.
- Ukuran body maksimal 64 KB.
- IP keluar webhook: 103.28.14.0/24 (bisa dipakai untuk allowlist).