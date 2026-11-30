# Terjemahan Indonesia — Ishin no Arashi: Bakumatsu Shishiden

Proyek ini menerjemahkan teks game dari **Inggris ke Indonesia**. Terjemahan Inggrisnya sendiri
dibuat oleh proyek [damon-daemon/ishin-no-arashi-bakumatsu-shishiden-english](https://github.com/damon-daemon/ishin-no-arashi-bakumatsu-shishiden-english)
(MIT); semua teks Inggris di `tl/` sekarang diganti teks Indonesia, dengan kunci (key) yang sama
supaya `tools/build.py` tetap bisa membangun patch dari disc Jepang milikmu.

- Status per file: [`PROGRESS.md`](PROGRESS.md)
- Glosarium dan aturan gaya: di bawah ini

## Gaya bahasa

| Hal | Keputusan |
|---|---|
| Register | **Campuran**: narasi bernuansa klasik/period, dialog sehari-hari semi-formal |
| Kata ganti | `aku`/`saya` untuk "I", `kau`/`kamu`/`engkau`/`Anda` untuk "you" (bervariasi mengikuti tingkat keformalan lawan bicara) |
| Sapaan | Akhiran Jepang dipertahankan: `-san`, `-dono`, `-kun`, `-han`, `-sama`, `-sensei` |
| Nama & istilah | Romanisasi dipertahankan apa adanya, termasuk makron: `Ryōma`, `Kyōto`, `Chōshū`, `dōjō` |
| Angka & satuan | `ryō`, `mon`, `koku` tidak diterjemahkan; angka memakai titik ribuan seperti aslinya (`100,000`) |
| Tanda baca | ASCII saja (`"` `'` `...`), karena `‘ ’ “ ” — …` otomatis dilipat oleh `tools/text.py` |

## Glosarium

| Inggris | Indonesia | Catatan |
|---|---|---|
| Drive (行動力) | Tenaga | stat harian; juga di bar tanggal |
| Funds | Dana | |
| Learning / Study | Ilmu | stat |
| Arms / martial training | bela diri / senjata | `Latih: Senjata`, `Latih: Ilmu` |
| Spirit, Strength, Stamina | Semangat, Kekuatan, Stamina | |
| Domestic / Foreign Insight | Wawasan Dalam Negeri / Luar Negeri | |
| Persuasion (説得) | Bujukan | perintah `Bujuk`, seni `Seni Bujuk`, latihan `Latihan Bujuk` |
| Debate card | kartu pendapat | |
| Mash (card battle) | adu cepat | `Kartu adu cepat bertahan` |
| Sonnō / Jōi / Sabaku | Sonnō / Jōi / Sabaku | tidak diterjemahkan |
| Shogunate | Keshogunan | |
| shōgun, tairō, rōjū, karō, kuge, gōshi, shishi, yoriki | tetap | jabatan/golongan sejarah |
| domain | domain | wilayah han |
| rōnin, shachū, dōjō, jin'ya, honjin, kaiseki, yōkan | tetap | |
| Inn | Penginapan | |
| Residence | Kediaman | |
| Castle | Kastil | |
| Tavern | Kedai | |
| Eatery | Warung | |
| Teahouse | Kedai Teh | |
| Sundries | Kelontong | |
| Magistrate | Kantor Magistrat | |
| Gaol | Penjara | |
| Shrine | Kuil | |
| Temple | Wihara | |
| Legation | Legasi | |
| The Union (海援隊) | Kaientai | di narasi MARCH dipakai `Kaientai` agar jelas |
| Persuasion Art | Seni Bujuk | 15 kartu dari para tayū/geisha |
| Pupil / Asst. Master / Mokuroku / Menkyo Kaiden | Murid / Asisten Guru / Mokuroku / Menkyo Kaiden | tingkat ilmu pedang |

Nama bangunan mengikuti pola **jenis dulu, nama kemudian** (`Mito Inn` → `Penginapan Mito`), sesuai
kebiasaan bahasa Indonesia. Pola itu diterapkan oleh `tools/id/places.py`, jadi semua penginapan,
kediaman, kastil dan kedai memakai kata yang sama.

## Batasan teknis yang harus dijaga

Font game hanya punya ASCII dan empat vokal bermakron (`ō ū Ō Ū`, ditulis lewat kode `^ ~ | \``).
Teks Indonesia aman, tetapi:

- **Jangan** memakai `^ ~ | \`` (dipakai sebagai makron), dan jangan memakai huruf beraksen lain.
- Escape `{C7}` `{M0}` `{N1}` `{T104}` `{b}` dan format `%s` `%d` `%c` harus sama jumlah dan
  urutannya dengan teks Inggris.
- `\n` adalah pindah baris paksa; jumlahnya sebaiknya sama (kecuali memang perlu dipecah ulang).
- Ada batas lebar piksel: label ikon **94 px**, judul muka kartu debat **115 px**. Teks lain di
  `tl/progstr` muat di kotaknya masing-masing pada versi Inggris, jadi usahakan jangan jauh lebih
  panjang. Teks Indonesia biasanya 10–20% lebih panjang; kalau bertambah, ringkas kalimatnya.
- `tl/names/persons.txt` (599 nama orang) **tidak** diterjemahkan; nama Jepang dipakai apa adanya.

## Alat bantu

```
python3 tools/idcheck.py                  # periksa semua tl/: kunci, charset, escape, format, lebar
python3 tools/idcheck.py --file tl/gfx/labels.txt
python3 tools/idcheck.py --widths         # string terlebar & yang paling memanjang dari Inggris
python3 tools/idcheck.py --progress       # progres per file
python3 tools/id/progress.py              # tulis ulang docs/id/PROGRESS.md
python3 tools/id/places.py                # terapkan pola nama bangunan (jenis + nama)
```

Pembanding selalu teks **Inggris di commit `dced384`** (dapat diganti dengan `--en-ref`), jadi
file Indonesia tetap bisa diperiksa walau sudah di-commit berkali-kali.

Alur kerja satu file:

1. `python3 tools/idcheck.py --file tl/progstr/20_com.txt` — lihat sisa yang masih Inggris.
2. Terjemahkan di berkasnya, jaga kunci dan urutan tetap sama.
3. `python3 tools/idcheck.py --file ...` sampai 0 error.
4. `python3 tools/id/progress.py` untuk memperbarui tabel progres.

## Urutan pengerjaan

1. **UI & menu** — selesai: `01_basic`, `02_menus`, `09`–`11` (nama tempat, makanan, aksi toko),
   `18_shops_a` (seni bujukan, pangkat, pesan sistem), `19_prog_rest` (save/load, kartu kebijakan),
   `20_com` (layar info, tujuan, hubungan, barang, status kota), `21_gate_hana` (pos jaga dan
   seluruh hanafuda), `22_init_march` (judul, pemilihan tokoh, pembuatan tokoh), `23_kaiwa`
   (obrolan dan kabar warga kota), `29_padding`, `90_columns`, `gfx/labels`, `stackstr`.
2. **UI lanjutan** — selesai: `24_mp_a`, `25_mp_b` (obrolan markas, patroli), `26_pers_a`,
   `27_pers_b` (perkenalan, reaksi debat, kartu pendapat), `28_mp2_staff_war` (akademi, dōjō, kuil,
   pelabuhan, dokter, kerja, kredit), `face_titles` (291 judul pendek kartu debat, ≤115 px),
   `03`–`06` (judul dan uraian topik debat), `07`–`08` (label rute, bab, barang, layar status).
   Sisa "still English" di berkas UI hampir semuanya nama diri: nama tempat, han, kuil, toko,
   pedang, buku, dan pola gelar (`%s-san`).
3. **Cerita** — `tl/ev/SEVAK` (Ryōma), `HEVIJ` (Hijikata), `FEVRE` (tokoh bebas), lalu `HEVIS`,
   `WEVAR`, `MEVAP`.

## Risiko yang belum bisa diuji di sini

Patch hanya bisa diuji dengan disc Jepang asli (tidak ada di repo ini), jadi:

- Beberapa teks panjang tumbuh dibanding Inggris (daftar teratas: `tools/idcheck.py --widths`).
  Kalau di emulator ada teks terpotong, ringkas baris itu.
- Kotak dialog memuat 3 baris; kalimat yang jauh lebih panjang dari Inggris bisa terpotong.
- Nama bangunan yang diubah urutannya ("Penginapan Mito") lebih panjang dari aslinya pada beberapa
  entri; kalau kolom daftar jadi sempit, pendekkan (mis. `Kediaman` → `Rumah`).
