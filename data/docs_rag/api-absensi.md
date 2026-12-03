# API Absensi v3

Base URL: `https://api.arunika.id/v3`
Autentikasi: header `Authorization: Bearer <token tenant>`

## POST /absensi

Mencatat satu kejadian check-in atau check-out.

Body JSON:

```json
{
  "karyawan_id": "3171234567890001",
  "waktu": "2026-02-14T08:02:11+07:00",
  "tipe": "masuk",
  "lokasi_id": "jkt-01",
  "sumber": "fingerprint"
}
```

| Field | Wajib | Keterangan |
|---|---|---|
| karyawan_id | ya | NIK atau ID internal karyawan |
| waktu | ya | ISO 8601 dengan zona waktu; tanpa zona dianggap WIB |
| tipe | ya | `masuk` atau `keluar` |
| lokasi_id | tidak | wajib jika tenant memakai geofencing |
| sumber | tidak | `fingerprint`, `wajah`, `mobile`, `api` (default `api`) |

## Aturan penting

- **Idempotensi**: kirim header `Idempotency-Key`. Permintaan dengan kunci sama
  dalam 24 jam akan mengembalikan respons pertama, bukan membuat data ganda.
- **Rate limit**: 120 permintaan per menit per tenant. Melebihi batas
  menghasilkan HTTP 429 dengan header `Retry-After` dalam detik.
- **Batas waktu**: `waktu` tidak boleh lebih dari 5 menit di masa depan.
- **Duplikat**: check-in kedua pada menit yang sama untuk karyawan yang sama
  menghasilkan HTTP 409 dengan kode `ABSENSI_DUPLIKAT`.

## Respons sukses

```json
{"id": "abs_01HX...", "status": "tercatat", "terlambat_menit": 2}
```

`terlambat_menit` dihitung dari shift yang berlaku saat itu.

## Daftar kode error

| Kode HTTP | Kode | Arti |
|---|---|---|
| 400 | `FIELD_TIDAK_VALID` | format waktu atau tipe salah |
| 401 | `TOKEN_TIDAK_VALID` | token kedaluwarsa atau salah |
| 403 | `LOKASI_DITOLAK` | lokasi di luar radius geofencing |
| 409 | `ABSENSI_DUPLIKAT` | sudah ada catatan dalam menit yang sama |
| 429 | `TERLALU_BANYAK` | melebihi rate limit |

## Contoh batch

`POST /absensi/batch` menerima maksimal 500 kejadian per permintaan. Hasil
dikembalikan per item; kegagalan satu item tidak membatalkan item lain.

## Versi

API v2 dihentikan 30 Juni 2026. Perbedaan utama v3: `karyawan_id` memakai NIK
(sebelumnya `employee_code`), dan `waktu` wajib menyertakan zona waktu.