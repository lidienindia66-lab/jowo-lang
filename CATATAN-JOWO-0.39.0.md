# Catatan Jowo v0.39.0

Rilis ini mengganti tiga kata atas keputusan pembuat Jowo:

| Lama | Baru | Untuk apa |
|---|---|---|
| `deklarasi` | `upomo` | membuat fungsi, fungsi tanpa nama (cekelan), cara di `watak`/`nglakoni`, dan jinising fungsi `upomo(...) -> ...` |
| `kabeneran` | `bolean` | jinising benar/salah, termasuk `dhaptar<bolean>`, `mbokmenawa<bolean>`, dan API seperti `json_saka_bolean` |
| `penangan` | `pangolah` | pengolah rute Laras: folder `pangolah/`, perintah `jowo laras gawe-pangolah`, medan konfigurasi `pangolah_kerja` dan kawan-kawannya, serta nama fungsi pengolah |

`panjaluk` tidak berubah: kata itu tetap berarti permintaan HTTP
yang diterima pengolah.

Contoh sebelum dan sesudah:

```jowo
# lama
deklarasi aktif(x: kabeneran) -> kabeneran:
    mbalekake x
iki f: deklarasi(kabeneran) -> kabeneran = aktif
```

```jowo
# baru
upomo aktif(x: bolean) -> bolean:
    mbalekake x
iki f: upomo(bolean) -> bolean = aktif
```

## Kode lama dan alat migrasi

Kode lama tidak diterima diam-diam. `deklarasi` dan `kabeneran`
ditolak dengan pesan yang menyebut kata barunya dan mengarahkan ke
alat migrasi. Perintah Laras lama `gawe-penangan` juga ditolak
dengan arahan ke `gawe-pangolah`, dan `jowo laras priksa`
menyebut folder lama `penangan/` bila folder itu masih ada.

Untuk memindahkan proyek lama, jalankan:

```bash
jowo migrasi --priksa folder-proyek
jowo migrasi folder-proyek
```

`--priksa` hanya melaporkan, tidak menulis apa pun. Tanpa
`--priksa`, berkas `.jowo` yang berubah mendapat cadangan `.bak`
(kecuali `--tanpa-cadangan`), dan folder `penangan/` diganti
menjadi `pangolah/` bila folder tujuan belum ada.

Alat ini memahami perbedaan kode, komentar, dan string:

- kata lama di kode diganti, termasuk nama majemuk seperti
  `json_kabeneran` menjadi `json_bolean` dan `penangan_kerja`
  menjadi `pangolah_kerja`;
- komentar tidak diubah;
- isi string hanya diubah untuk pola yang memang membawa kode
  atau jalur, misalnya impor `"penangan/omah.jowo"` menjadi
  `"pangolah/omah.jowo"` dan spesifikasi jinising model
  `aktif:kabeneran` menjadi `aktif:bolean`; string biasa yang
  kebetulan memuat kata lama tetap apa adanya;
- bila nama `pangolah` sudah dipakai sebagai variabel dan
  `penangan` juga ada, alat berhenti tanpa menulis apa pun dan
  menjelaskan tabrakannya;
- menjalankan alat ini dua kali aman: jalan kedua melaporkan
  0 berkas, 0 ganti, 0 folder.

`upomo` adalah kata kunci, jadi tidak bisa menjadi nama variabel.
`bolean` dan `pangolah` sebagai nama variabel biasa tetap boleh,
selama tidak menabrak hasil migrasi.

## Yang ikut berubah

- Kompiler, pustaka, editor, contoh, uji, dan dokumentasi aktif
  memakai kata baru di semua tempat: lexer, parser, Hansip,
  backend, registry builtin, pewarnaan sintaks dan pelengkapan
  otomatis editor, contoh Laras dan Ruang Jowo, serta template
  bertipe (`aktif: bolean`).
- Bab dokumentasi `04-deklarasi.md` menjadi `04-upomo.md`, dan
  contoh `04-deklarasi-mbalekake.jowo` menjadi
  `04-upomo-mbalekake.jowo`.
- Contoh Laras dan Ruang Jowo memakai folder `pangolah/`;
  template terkompile-nya dibuat ulang lewat `jowo laras priksa`.
- Catatan rilis lama tidak ditulis ulang; kata lama di sana adalah
  sejarah versi tersebut.

## Memasang

Di HP (Ubuntu/Debian ARM64), letakkan paket dan skripnya di satu
folder, lalu:

```bash
bash pasang-jowo-0.39.0.sh && bash uji-jowo-0.39.0.sh
```

Membangun kompiler dari source di HP:

```bash
bash bootstrap-jowo-0.39.0.sh
```

dengan `jowo-0.39.0-source.tar.gz` di folder yang sama. Kompiler, editor, dan alat Jowo dibangun
dengan Jowo sendiri; memakai dan membangun Jowo tidak
membutuhkan Rust (nol Rust di paket dan source rilis).

## Hasil uji

Angka hasil uji rilis ini ditulis di README dan ringkasan hasil
uji yang menyertai paket. Batasnya tetap sama seperti rilis
sebelumnya: bukti utama dari VM Linux x86_64 (loopback dan
Xvfb), belum terbukti di HP Android dan PC Windows sungguhan
untuk versi ini, dan belum ada audit keamanan independen.
