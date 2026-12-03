"""Tambah query untuk 18 dokumen baru (yang masuk saat korpus diperbesar).

Dua jenis:
- mudah: nama entitas disebut -> menguji apakah BM25 bisa "menemukan" saja.
- sulit: tanpa nama entitas, dan sengaja memakai ciri yang dimiliki beberapa
  dokumen sekaligus (gunung/danau/makanan) -> menguji apakah dia bisa MEMBEDAKAN.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"

mudah = [
    (16, "Berapa ketinggian Gunung Bromo?", "bromo", "2.614 meter"),
    (17, "Apa nama puncak tertinggi Gunung Semeru?", "semeru", "Mahameru"),
    (18, "Di dataran tinggi mana Gunung Sinabung berada?", "sinabung", "Karo"),
    (19, "Pada tahun berapa Krakatau meletus dahsyat?", "krakatau", "1883"),
    (20, "Danau Singkarak terletak di provinsi mana?", "singkarak", "Sumatera Barat"),
    (21, "Danau Maninjau berada di kabupaten mana?", "maninjau", "Agam"),
    (22, "Di pulau mana Danau Kelimutu berada?", "kelimutu", "Flores"),
    (23, "Sate berasal dari pulau mana?", "sate", "Jawa"),
    (24, "Nasi goreng populer sebagai bagian dari masakan kawasan mana?", "nasi-goreng", "Asia Timur dan Tenggara"),
    (25, "Soto terbuat dari kaldu apa?", "soto", "daging dan sayuran"),
    (26, "Pempek disajikan dengan kuah yang disebut apa?", "pempek", "cuko"),
    (27, "Gudeg terbuat dari buah apa?", "gudeg", "nangka muda"),
    (28, "Pada tanggal berapa UNESCO menetapkan wayang sebagai warisan dunia?", "wayang", "7 November 2003"),
    (29, "Angklung dibuat dari bahan apa?", "angklung", "bambu"),
    (30, "Keris termasuk senjata tajam golongan apa?", "keris", "belati"),
    (31, "Tari Saman berasal dari suku apa?", "tari-saman", "Gayo"),
    (32, "Sumpah Pemuda diucapkan pada tanggal berapa?", "sumpah-pemuda", "28 Oktober 1928"),
    (33, "Berapa rasio ukuran bendera Indonesia?", "bendera-indonesia", "2:3"),
]

sulit = [
    # gunung: empat dokumen gunung, tiga di antaranya "gunung api aktif"
    (111, "gunung berapi tertinggi di Pulau Jawa", "semeru", "Gunung Semeru"),
    (112, "kawah gunung di Jawa Timur yang dikelilingi lautan pasir", "bromo", "Gunung Bromo"),
    (113, "gunung api di Dataran Tinggi Karo yang lama tidak meletus", "sinabung", "Gunung Sinabung"),
    (114, "kaldera di Selat Sunda yang hancur pada letusan 1883", "krakatau", "Krakatau"),
    # dua jebakan silang: ciri yang menempel di lebih dari satu dokumen gunung
    (115, "gunung tertinggi ketiga di Indonesia setelah Kerinci dan Rinjani", "semeru", "Gunung Semeru"),
    (116, "gunung api aktif yang wilayahnya mencakup empat kabupaten", "bromo", "Gunung Bromo"),
    # danau: Toba, Singkarak, Maninjau, Kelimutu semuanya danau vulkanik
    (117, "danau terluas ketiga di pulau Sumatra", "singkarak", "Danau Singkarak"),
    (118, "danau kaldera di Kabupaten Agam, Sumatera Barat", "maninjau", "Danau Maninjau"),
    (119, "danau tiga warna di puncak gunung di Flores", "kelimutu", "Danau Kelimutu"),
    (120, "danau yang menjadi hulu Sungai Ombilin", "singkarak", "Danau Singkarak"),
    (121, "danau kaldera yang terbentuk sekitar 52.000 tahun lalu", "maninjau", "Danau Maninjau"),
    # makanan: lima dokumen makanan, semuanya "khas Indonesia"
    (122, "daging dipotong kecil lalu ditusuk lidi dan dipanggang di atas bara", "sate", "Sate"),
    (123, "nasi yang digoreng dengan bawang putih dan kecap manis", "nasi-goreng", "Nasi goreng"),
    (124, "sup berkuah kaldu daging yang punya banyak versi daerah", "soto", "Soto"),
    (125, "makanan dari ikan tenggiri yang digiling lalu dicampur tepung sagu", "pempek", "Pempek"),
    (126, "hidangan manis dari nangka muda yang dimasak berjam-jam", "gudeg", "Gudeg"),
    (127, "kuah asam manis pedas yang disajikan bersama makanan khas Palembang", "pempek", "Pempek"),
    # warisan budaya: batik, gamelan, wayang, angklung, keris, tari saman
    (128, "pertunjukan boneka bayangan asli Jawa", "wayang", "Wayang"),
    (129, "alat musik dari bambu yang dibunyikan dengan digoyangkan", "angklung", "Angklung"),
    (130, "senjata belati berkelok dengan serat logam pada bilahnya", "keris", "Keris"),
    (131, "tarian massal dari suku Gayo sebagai media dakwah", "tari-saman", "Tari Saman"),
    (132, "pertunjukan tradisional yang diakui UNESCO tahun 2003 sebagai seni bertutur", "wayang", "Wayang"),
    # sejarah
    (133, "ikrar satu tanah air, satu bangsa, satu bahasa pada 1928", "sumpah-pemuda", "Sumpah Pemuda"),
    (134, "bendera dua warna dengan julukan Sang Saka Merah Putih", "bendera-indonesia", "Bendera Indonesia"),
    (135, "naskah yang dibacakan di Jalan Pegangsaan Timur", "proklamasi", "Proklamasi"),
    (136, "menyerahkan kekuasaan negara kepada presiden dan wakil presiden terpilih", "proklamasi", "Proklamasi"),
]


def tambah(path: Path, rows) -> None:
    ada = set()
    if path.exists():
        # WAJIB: kalau baris terakhir tidak diakhiri newline, baris baru akan
        # menempel dan file jadi JSON rusak ("Extra data").
        teks = path.read_text(encoding="utf-8")
        for line in teks.splitlines():
            if line.strip():
                ada.add(json.loads(line)["id"])
        if teks and not teks.endswith("\n"):
            path.write_text(teks + "\n", encoding="utf-8", newline="\n")
    with path.open("a", encoding="utf-8", newline="\n") as f:
        for qid, tanya, dok, jawab in rows:
            if qid in ada:
                print(f"lewati id {qid} (sudah ada)")
                continue
            f.write(json.dumps(
                {"id": qid, "pertanyaan": tanya, "dokumen": dok, "jawaban": jawab},
                ensure_ascii=False,
            ) + "\n")
    print(f"{path.name}: total id {len(ada) + len([r for r in rows if r[0] not in ada])}")


tambah(DATA / "golden_set.jsonl", mudah)
tambah(DATA / "golden_set_hard.jsonl", sulit)