# Contoh kata khusus Jowo

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


Folder ini berisi contoh baru untuk **57 kata khusus Jowo**. Komentar dan penjelasan memakai bahasa Indonesia; kode, nama, dan keluaran program memakai bahasa Jawa.

## Cara menjalankan

Di Ubuntu/Debian ARM64 HP, sesudah Jowo terpasang, salin satu perintah dari tabel, misalnya:

```bash
jowo contoh/01-inti/01-nulis-iki.jowo
jowo contoh/03-kontekstual/10-mandheg.jowo
jowo contoh/03-kontekstual/11-terusake.jowo
jowo contoh/03-kontekstual/12-tetep.jowo
jowo contoh/03-kontekstual/21-paket-dhewe/aplikasi/utama.jowo
```

Di Windows, buka terminal di folder paket Windows lalu jalankan bentuk yang sama dengan `jowo.exe`, misalnya:

```bat
jowo.exe contoh\01-inti\01-nulis-iki.jowo
jowo.exe contoh\03-kontekstual\10-mandheg.jowo
jowo.exe contoh\03-kontekstual\11-terusake.jowo
jowo.exe contoh\03-kontekstual\12-tetep.jowo
```

Folder `pustaka/` harus tetap di samping `jowo`/`jowo.exe` satu versi. Contoh FFI Linux (`njero`, `simbol`, `variadic`, `njaba`, dan `aman` dengan `libc.so.6`) khusus Linux dan tidak untuk Windows. Contoh `bebarengan`/`ngenteni` sejak v0.26.0 jalan di backend asli (runtime async inti, tanpa rustc). Contoh `dinamis` sejak v0.34.0 jalan di backend asli seperti contoh lain, tanpa rustc.

## Hitungan dan status

- **21 kata inti aktif** dipesan lexer.
- **27 kata resmi**: 21 inti + 6 resmi tambahan.
- **57 kata aktif/kontekstual**: 27 resmi + 30 kontekstual.
- **0 kata cadangan**: 17 kata yang dulu cadangan aktif kontekstual sejak v0.20.0 dan tidak dipesan lexer, jadi nama lama di posisi lain tetap jalan.
- Total **57 kata khusus**, bukan 57 kata kunci inti.

Kata pencocokan pola yang diterima kompiler dieja **`cocogake`**.

Sejak v0.42.0 kata lama `jembar` diganti **`wadah`**;
`wadah umom` adalah data bersama satu proses yang wajib
memakai pengaman (`atom_utuh`, `tandha_atom`, `kancing<T>`,
`kancing_waca<T>`, `kunci_waca<T>` lama, `sapisan<T>`,
`kancing_async<T>`); antarworker proses terpisah tetap
salinan masing-masing. Kata lama ditolak Hansip; ubah
proyek lama dengan `jowo migrasi`. Penjelasan lengkap tiap
kata ada di `dokumentasi/30-kata-kunci.md`.

## Kata inti aktif (21)

| Kata | Status | Berkas | Perintah |
|---|---|---|---|
| `nulis` | aktif | `contoh/01-inti/01-nulis-iki.jowo` | `jowo contoh/01-inti/01-nulis-iki.jowo` |
| `iki` | aktif | `contoh/01-inti/01-nulis-iki.jowo` | `jowo contoh/01-inti/01-nulis-iki.jowo` |
| `yen` | aktif | `contoh/01-inti/02-yen-liyane-logika.jowo` | `jowo contoh/01-inti/02-yen-liyane-logika.jowo` |
| `liyane` | aktif | `contoh/01-inti/02-yen-liyane-logika.jowo` | `jowo contoh/01-inti/02-yen-liyane-logika.jowo` |
| `nalika` | aktif | `contoh/01-inti/03-nalika-kanggo.jowo` | `jowo contoh/01-inti/03-nalika-kanggo.jowo` |
| `kanggo` | aktif | `contoh/01-inti/03-nalika-kanggo.jowo` | `jowo contoh/01-inti/03-nalika-kanggo.jowo` |
| `ing` | aktif | `contoh/01-inti/03-nalika-kanggo.jowo` | `jowo contoh/01-inti/03-nalika-kanggo.jowo` |
| `nganti` | aktif | `contoh/01-inti/03-nalika-kanggo.jowo` | `jowo contoh/01-inti/03-nalika-kanggo.jowo` |
| `upomo` | aktif | `contoh/01-inti/04-upomo-mbalekake.jowo` | `jowo contoh/01-inti/04-upomo-mbalekake.jowo` |
| `mbalekake` | aktif | `contoh/01-inti/04-upomo-mbalekake.jowo` | `jowo contoh/01-inti/04-upomo-mbalekake.jowo` |
| `bener` | aktif | `contoh/01-inti/02-yen-liyane-logika.jowo` | `jowo contoh/01-inti/02-yen-liyane-logika.jowo` |
| `salah` | aktif | `contoh/01-inti/02-yen-liyane-logika.jowo` | `jowo contoh/01-inti/02-yen-liyane-logika.jowo` |
| `lan` | aktif | `contoh/01-inti/02-yen-liyane-logika.jowo` | `jowo contoh/01-inti/02-yen-liyane-logika.jowo` |
| `utawa` | aktif | `contoh/01-inti/02-yen-liyane-logika.jowo` | `jowo contoh/01-inti/02-yen-liyane-logika.jowo` |
| `ora` | aktif | `contoh/01-inti/02-yen-liyane-logika.jowo` | `jowo contoh/01-inti/02-yen-liyane-logika.jowo` |
| `wangun` | aktif | `contoh/01-inti/05-wangun-pamilih-cocogake.jowo` | `jowo contoh/01-inti/05-wangun-pamilih-cocogake.jowo` |
| `pamilih` | aktif | `contoh/01-inti/05-wangun-pamilih-cocogake.jowo` | `jowo contoh/01-inti/05-wangun-pamilih-cocogake.jowo` |
| `cocogake` | aktif | `contoh/01-inti/05-wangun-pamilih-cocogake.jowo` | `jowo contoh/01-inti/05-wangun-pamilih-cocogake.jowo` |
| `owah` | aktif | `contoh/01-inti/06-owah.jowo` | `jowo contoh/01-inti/06-owah.jowo` |
| `nganggo` | aktif | `contoh/01-inti/07-nganggo-dadi/utama.jowo` | `jowo contoh/01-inti/07-nganggo-dadi/utama.jowo` |
| `dadi` | aktif | `contoh/01-inti/07-nganggo-dadi/utama.jowo` | `jowo contoh/01-inti/07-nganggo-dadi/utama.jowo` |

## Kata resmi tambahan aktif (6)

| Kata | Status | Berkas | Perintah |
|---|---|---|---|
| `watak` | aktif | `contoh/02-resmi/01-watak-nglakoni-awake.jowo` | `jowo contoh/02-resmi/01-watak-nglakoni-awake.jowo` |
| `nglakoni` | aktif | `contoh/02-resmi/01-watak-nglakoni-awake.jowo` | `jowo contoh/02-resmi/01-watak-nglakoni-awake.jowo` |
| `awake` | aktif | `contoh/02-resmi/01-watak-nglakoni-awake.jowo` | `jowo contoh/02-resmi/01-watak-nglakoni-awake.jowo` |
| `Awake` | aktif | `contoh/02-resmi/02-Awake.jowo` | `jowo contoh/02-resmi/02-Awake.jowo` |
| `kosong` | aktif | `contoh/02-resmi/03-kosong.jowo` | `jowo contoh/02-resmi/03-kosong.jowo` |
| `wadah` | aktif | `contoh/02-resmi/04-wadah.jowo` | `jowo contoh/02-resmi/04-wadah.jowo` |
| `umom` (pengubah `wadah`, bukan kata ke-58) | aktif | `contoh/02-resmi/05-wadah-umom.jowo` | `jowo contoh/02-resmi/05-wadah-umom.jowo` |

## Kata kontekstual aktif (30)

| Kata | Status | Berkas | Perintah |
|---|---|---|---|
| `bebarengan` | kontekstual aktif | `contoh/03-kontekstual/01-bebarengan-ngenteni.jowo` | `jowo contoh/03-kontekstual/01-bebarengan-ngenteni.jowo` |
| `ngenteni` | kontekstual aktif | `contoh/03-kontekstual/01-bebarengan-ngenteni.jowo` | `jowo contoh/03-kontekstual/01-bebarengan-ngenteni.jowo` |
| `njero` | kontekstual aktif | `contoh/03-kontekstual/02-njero-simbol.jowo` | `jowo contoh/03-kontekstual/02-njero-simbol.jowo` |
| `turunan` | kontekstual aktif | `contoh/03-kontekstual/03-turunan.jowo` | `jowo contoh/03-kontekstual/03-turunan.jowo` |
| `jinising` | kontekstual aktif | `contoh/03-kontekstual/04-jinising.jowo` | `jowo contoh/03-kontekstual/04-jinising.jowo` |
| `nyekel` | kontekstual aktif | `contoh/03-kontekstual/05-nyekel.jowo` | `jowo contoh/03-kontekstual/05-nyekel.jowo` |
| `pindhah` | kontekstual aktif | `contoh/03-kontekstual/06-pindhah.jowo` | `jowo contoh/03-kontekstual/06-pindhah.jowo` |
| `dinamis` | kontekstual aktif | `contoh/03-kontekstual/07-dinamis.jowo` | `jowo contoh/03-kontekstual/07-dinamis.jowo` |
| `simbol` | kontekstual aktif | `contoh/03-kontekstual/02-njero-simbol.jowo` | `jowo contoh/03-kontekstual/02-njero-simbol.jowo` |
| `variadic` | kontekstual aktif | `contoh/03-kontekstual/08-variadic.jowo` | `jowo contoh/03-kontekstual/08-variadic.jowo` |
| `selawase` | kontekstual aktif | `contoh/03-kontekstual/09-selawase.jowo` | `jowo contoh/03-kontekstual/09-selawase.jowo` |
| `mandheg` | kontekstual aktif | `contoh/03-kontekstual/10-mandheg.jowo` | `jowo contoh/03-kontekstual/10-mandheg.jowo` |
| `terusake` | kontekstual aktif | `contoh/03-kontekstual/11-terusake.jowo` | `jowo contoh/03-kontekstual/11-terusake.jowo` |
| `tetep` | kontekstual aktif | `contoh/03-kontekstual/12-tetep.jowo` | `jowo contoh/03-kontekstual/12-tetep.jowo` |
| `publik` | kontekstual aktif | `contoh/03-kontekstual/13-publik.jowo` | `jowo contoh/03-kontekstual/13-publik.jowo` |
| `modul` | kontekstual aktif | `contoh/03-kontekstual/14-modul.jowo` | `jowo contoh/03-kontekstual/14-modul.jowo` |
| `makro` | kontekstual aktif | `contoh/03-kontekstual/15-makro.jowo` | `jowo contoh/03-kontekstual/15-makro.jowo` |
| `bebaya` | kontekstual aktif | `contoh/03-kontekstual/16-bebaya.jowo` | `jowo contoh/03-kontekstual/16-bebaya.jowo` |
| `njaba` | kontekstual aktif | `contoh/03-kontekstual/17-njaba.jowo` | `jowo contoh/03-kontekstual/17-njaba.jowo` |
| `ngasilake` | kontekstual aktif | `contoh/03-kontekstual/18-ngasilake.jowo` | `jowo contoh/03-kontekstual/18-ngasilake.jowo` |
| `coba` | kontekstual aktif | `contoh/03-kontekstual/19-coba.jowo` | `jowo contoh/03-kontekstual/19-coba.jowo` |
| `gabungan` | kontekstual aktif | `contoh/03-kontekstual/20-gabungan.jowo` | `jowo contoh/03-kontekstual/20-gabungan.jowo` |
| `paket` | kontekstual aktif | `contoh/03-kontekstual/21-paket-dhewe/aplikasi/utama.jowo` | `jowo contoh/03-kontekstual/21-paket-dhewe/aplikasi/utama.jowo` |
| `gawan` | kontekstual aktif | `contoh/03-kontekstual/23-gawan.jowo` | `jowo contoh/03-kontekstual/23-gawan.jowo` |
| `ngendi` | kontekstual aktif | `contoh/03-kontekstual/24-ngendi.jowo` | `jowo contoh/03-kontekstual/24-ngendi.jowo` |
| `dhewe` | kontekstual aktif | `contoh/03-kontekstual/21-paket-dhewe/aplikasi/dhewe.jowo` | `jowo contoh/03-kontekstual/21-paket-dhewe/aplikasi/dhewe.jowo` |
| `tandha` | kontekstual aktif | `contoh/03-kontekstual/25-tandha.jowo` | `jowo contoh/03-kontekstual/25-tandha.jowo` |
| `abstrak` | kontekstual aktif | `contoh/03-kontekstual/26-abstrak.jowo` | `jowo contoh/03-kontekstual/26-abstrak.jowo` |
| `warisan` | kontekstual aktif | `contoh/03-kontekstual/27-warisan.jowo` | `jowo contoh/03-kontekstual/27-warisan.jowo` |
| `aman` | kontekstual aktif | `contoh/03-kontekstual/28-aman.jowo` | `jowo contoh/03-kontekstual/28-aman.jowo` |

## Catatan platform dan backend

- Backend asli satu-satunya backend dan tidak membutuhkan Rust; `--backend=asli` tetap diterima. Flag lama `--backend=rust`/`--rust` adalah galat migrasi (hapus flag itu).
- `njero`/`simbol` memakai `libc.so.6` Linux glibc. `variadic` memakai `libglib-2.0.so.0` Linux; aarch64 untuk contoh variadic ini belum terbukti.
- IDE Jowo v0.20.0 mengenal pewarnaan dan struktur sintaks baru; source-nya terpisah di `ide-jowo/` dan zip source IDE, bukan di folder contoh ini.
- `mandheg` dan `terusake` aktif kontekstual sejak v0.18.4; sejak v0.20.0 `tandha label:` serta `mandheg label`/`terusake label` menunjuk perulangan berlabel. Nama lama seperti `mandheg(...)` tetap berfungsi sebagai nama biasa.
- Contoh `paket`/`dhewe` adalah proyek lokal banyak berkas di `21-paket-dhewe/`; dependensi `itungan` jalur lokal dan versi `^0.2.0` dinyatakan di `aplikasi/jowo.proyek`, tanpa registry internet.
- Contoh lama sebelum v0.18.3 tidak lagi ada di folder ini. Fixture uji lama berada di `uji/fixtures/contoh-lama/` untuk regresi dan tidak ikut paket pengguna.
