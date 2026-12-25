# 18 — Pengujian: Hansip, Rapikake, Peling, Proyek, dan Uji

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


## Tujuan

Setelah bab ini kamu bisa memeriksa kode sebelum jadi binari, merapikan
dan melint kode, membuat proyek dengan uji, dan membaca hasil uji dengan
jujur: mana bukti VM/Wine/qemu, mana yang menunggu HP.

## Konsep: Hansip

**Hansip** adalah penjaga sebelum kode menjadi binari, istilah pengguna
Hansip memeriksa sintaks, modul/impor, nama,
tipe, dan memori (kepemilikan, silihan, silihan menggantung), ditambah
peling bocor untuk wadah yang terus tumbuh dalam `nalika bener` tanpa
batas/keluar. Peling bocor hanya peringatan dan tidak menggagalkan
kompile.

Kode yang ditolak diawali persis:

```text
Bosok! Kode mu bosok!
```

lalu kategori, tempat, cuplikan, `Sebabe:` (sebabnya), dan `Ndandani:`
(cara memperbaikinya) dalam bahasa Jawa. Galat lingkungan — berkas
hilang, target tidak didukung, pustaka sistem hilang —
**bukan** Bosok dan pesannya menyebut sebab lingkungannya.

Semua jalan masuk melewati gerbang Hansip yang sama: kompile, jalankan
langsung, `-c`, stdin, proyek, REPL, dan editor.

Hansip tidak memeriksa target dan pustaka sistem. Program `layanan`
bisa lolos Hansip lalu ditolak jelas saat kompile Windows/backend asli.
Hansip aman berarti kode lolos pemeriksaan bahasa, bukan berarti semua
API jalan di semua platform.

## Kode lengkap: contoh ditolak dan contoh lulus

Simpan sebagai `bosok.jowo`:

```jowo
iki x: tulisan = 42
nulis x
```

### Cara menjalankan satu per satu

1. `jowo hansip bosok.jowo`
2. Baca tempat, `Sebabe:`, dan `Ndandani:`.
3. Perbaiki menjadi `iki x: tulisan = "42"` atau `iki x: utuh = 42`.
4. `jowo hansip bosok.jowo` lagi sampai aman.
5. `jowo bosok.jowo`

### Keluaran

```text
Bosok! Kode mu bosok!
Hansip nolak kodene: jinisinge ora cocog.
.../bosok.jowo:1:1: galat jinising: anotasi iki 'x' mbutuhake tulisan, diwenehi utuh
  | iki x: tulisan = 42
  | ^
Sebabe: jinising nilai sing diwenehi ora cocog karo sing dikarepake ing panggonan iki. ...
Ndandani: owahana nilaine supaya jinisinge cocog ...
```

Kode keluar `1` dan tidak ada binari/cache yang dibuat. Sesudah
diperbaiki:

```text
Hansip: aman. 'bosok.jowo' lolos sintaks, modul, jeneng, jinising, lan memori. Ora ana rustc sing dilakokake lan ora ana binari sing digawe.
```

`jowo hansip` tanpa berkas memeriksa proyek di folder saat ini;
`jowo hansip -` memeriksa program dari stdin; `jowo hansip --help`
menampilkan keterangan.

## Rapikake dan Peling

- `jowo rapikake berkas.jowo` — formatter, merapikan di tempatnya.
  `jowo rapikake --priksa berkas.jowo` tidak menulis dan keluar `1` bila
  belum rapi. `jowo rapikake --cithak berkas.jowo` mencetak hasil ke
  stdout.
- `jowo peling berkas.jowo` — linter, peringatan J001–J010, keluar `0`.
  `jowo peling --kenceng berkas.jowo` keluar `1` bila ada peringatan.
- Keduanya bekerja per berkas tanpa mengikuti impor; tipe dan memori
  tetap pekerjaan Hansip. Keduanya tidak butuh `rustc`.

```bash
jowo rapikake --priksa utama.jowo
jowo peling utama.jowo
```

## Proyek dan uji proyek

### Cara menjalankan satu per satu

1. Buat proyek:

   ```bash
   jowo anyar conto-uji
   cd conto-uji
   ```

2. Lihat isinya: `jowo.proyek`, `utama.jowo`, dan `uji/tuladha.jowo`.
3. Jalankan uji backend asli (tanpa `rustc`; suite v0.34.0 berjalan tanpa Rust, dengan PATH jebakan rustc/Cargo untuk membuktikan tidak dipanggil):

   ```bash
   jowo uji --backend=asli
   ```

4. Jalankan programnya:

   ```bash
   jowo lakokake --backend=asli
   ```

5. Bangun saja: `jowo bangun --backend=asli` menghasilkan
   `asil/conto-uji`.

### Keluaran

```text
lulus  uji/tuladha.jowo
uji: 1 lulus, 0 gagal (saka 1)
```

dan

```text
Sugeng rawuh saka conto-uji!
```

Uji proyek adalah program `.jowo` biasa di `uji/*.jowo`: lulus bila
keluar kode `0`, gagal bila bukan. Tulis ujimu sendiri dengan pola
yang sama:

```jowo
iki asil = 2 + 3
yen asil != 5:
    nulis_galat("2 + 3 kudune 5")
    metu(1)
nulis "tuladha lulus"
```

`jowo.proyek` berisi `jeneng = ...` dan `utama = utama.jowo`, boleh
ditambah `target = ...`, `backend = asli`, dan `ikon = ikon.png`.
Berkas proyek lama `wojo.proyek`/`jawa.proyek` ditolak dengan petunjuk
migrasi `piranti/migrasi-jowo.py`; berkas `.jawa` lama juga ditolak
jelas dengan alat migrasi yang sama.

## Uji pohon Jowo sendiri

Untuk pengembang bahasa, rangkaian regresi di `uji/`:

```bash
python3 uji/kabeh.py --dhaptar
python3 uji/kabeh.py hansip
python3 uji/backend_pe_e2e.py
python3 uji/layanan_portabel_e2e.py
```

`uji/kabeh.py` membangun `jowo` sekali lalu menjalankan rangkaian E2E.
Rangkaian yang prasyaratnya hilang (WebKitGTK, Xvfb, ffmpeg, Node/Bun,
pustaka layanan, PostgreSQL, Wine/mingw) **dilewati dengan sebab jelas**,
bukan dianggap lulus atau gagal. Keluar `0` hanya bila tidak ada yang
gagal; bacalah sebab lewatinya, karena di mesin tanpa prasyarat yang
diuji memang lebih sedikit.

Di HP, skrip uji paket hanya untuk versinya sendiri, misalnya
`uji-jowo-0.6.0.sh` hanya untuk v0.6.0 dan `pasang-jowo-0.6.0.sh` hanya
untuk .deb v0.6.0. Skrip versi lama jangan dipakai untuk versi baru.
Zip uji Windows v0.6.0 berisi `UJI-JOWO.bat` satu klik yang mengompile
contoh termasuk FFI `sqlite3.dll` di samping `.exe`, menjalankannya, dan
menulis hasil `HASIL: LULUS` atau kegagalannya.

## Membaca bukti dengan jujur

Bedakan selalu:

- **Terbukti di VM/Wine/qemu/Xvfb** — kompile dan jalan di mesin
  pengembangan, Wine untuk `.exe`, qemu untuk aarch64, Xvfb untuk GUI
  tanpa layar sungguhan.
- **Terbukti di HP pengguna** — hanya yang benar-benar
  dilaporkan pengguna, misalnya `gui_jowo.exe` dan Kasir Windows jalan
  normal di perangkat pengguna, kompile backend asli dan FFI konsol di Windows.
- **Belum terbukti** — PC Windows sungguhan, WebView2 Runtime sungguhan,
  banyak pemasangan versi baru di HP, Wayland, internet sungguhan.

Angka uji di catatan rilis adalah angka rilis itu dan mesin itu; jangan
dipindah menjadi klaim HP. Versi bahasa (Jowo v0.6.0) juga beda dari
versi aplikasi di atasnya (misalnya Kasir); jangan dicampur.

## Latihan kecil

1. Buat tiga berkas Bosok berbeda: tipe salah, nama tidak dikenal, dan
   silihan menggantung dari contoh `uji/fixtures/contoh-lama/galat-*.jowo`; baca
   `Sebabe:`/`Ndandani:`-nya.
2. Tambahkan uji proyek kedua yang memeriksa fungsimu sendiri.
3. Jalankan `jowo rapikake --priksa` dan `jowo peling --kenceng` pada
   berkas yang sengaja dibuat berantakan.

## Kesalahan umum

- **Mengira Hansip memeriksa target.** Tidak; penolakan platform terjadi
  saat kompile.
- **Mengira dilewati berarti lulus.** Di `uji/kabeh.py` lewati berarti
  prasyarat hilang; baca sebabnya.
- **Memakai skrip pasang/uji versi lama.** Setiap skrip hanya untuk
  versinya; v0.5.0 juga jangan dipakai lagi untuk FFI DLL pengguna.
- **Mengubah kode sampai Hansip diam tanpa membaca sebabnya.** Pesan
  Hansip menyebut sebab dan cara memperbaiki; ikuti itu, jangan akali
  dengan mengubah tipe sembarangan.
