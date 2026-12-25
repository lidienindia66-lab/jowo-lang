# 20 — Tanya Jawab

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


## Tujuan

Menjawab singkat pertanyaan yang sering muncul, supaya kamu cepat tahu
bab mana yang perlu dibaca lebih dalam.

## Konsep

Jawaban di bab ini ringkas dan jujur soal batas: backend asli
bukan semua fitur, Hansip aman bukan berarti semua platform mendukung,
dan bukti VM/Wine beda dari bukti HP/PC Windows. Rinciannya di bab yang
dirujuk; sintaks, nama API, dan pesan Hansip tetap apa adanya.

## Umum

**Jowo itu apa?**
Bahasa pemrograman dengan kata kunci bahasa Jawa, berkas `.jowo`, perintah
`jowo`, editor `jowo-editor`, proyek `jowo.proyek`. Slogannya “Jowo,
ditempa kaya wojo”. Nama finalnya Jowo; Wojo dan Jawascript adalah nama
lama untuk riwayat dan migrasi.

**Versi sekarang berapa?**
Jowo v0.34.0 (lepas Rust 100%: backend asli satu-satunya
backend, flag lama galat migrasi).
Versi bahasa beda dari versi aplikasi di atasnya, misalnya Kasir.

**Saya hanya punya HP Android. Bisa apa?**
Linux ARM64 di HP (Ubuntu/Debian proot) untuk kompile dan menjalankan
program Linux, dan Windows untuk `.exe` x86_64. Paket dibuat
untuk itu: `.deb`/zip ARM64, zip Windows, dan uji satu klik Windows.
Perintah di dokumentasi ini siap salin-tempel tanpa placeholder yang
harus diisi.

**Kenapa folder `pustaka/` tidak boleh dipisah dari `jowo`?**
Modul baku dibaca dari `pustaka/<nama>/utama.jowo` di samping binari
kompiler, satu versi. Tanpa folder itu impor modul baku gagal jelas.
Program hasil kompile tidak butuh `pustaka/` saat jalan, kecuali
`WebView2Loader.dll` untuk program `webview2` dan DLL pengguna seperti
`sqlite3.dll` untuk FFI.

**Berkas `.jawa` lama saya ditolak. Kenapa?**
Sejak rename final hanya `.jowo` yang dibaca. Alat
`piranti/migrasi-jowo.py` mengubah `*.jawa` menjadi `*.jowo` termasuk
rujukan impor, dan berkas proyek lama menjadi `jowo.proyek`, dengan
pilihan rencana saja (`--dry-run`) dan hapus lama (`--hapus-lama`).
Sintaks dan kata kunci tidak diubah rename.

## Kompile dan backend

**Apakah Jowo sudah lepas Rust?**
Ya, sejak v0.34.0 untuk paket/source/build pengguna: backend
asli satu-satunya backend, kompiler ditulis Jowo, dan paket/
source tidak memuat `jowo-rust`, rustc, Cargo, atau berkas
`.rs`. Arsip oracle Rust lama terpisah di luar paket, bukan
prasyarat. Lihat bab 15.

**Kapan memakai `--backend=asli`?**
Kapan saja boleh; tanpa flag pun backend asli yang jalan.
Flag itu dipertahankan supaya perintah/skrip lama tetap jalan.

**Kenapa perintah lama saya kena galat migrasi?**
Karena perintah itu memakai `--backend=rust`, `--rust`, atau
`backend = rust`. Hapus flag/baris itu lalu jalankan lagi.
Ulir sungguhan juga dihapus: migrasikan ke async inti
`bebarengan`/`ngenteni`. `dinamis` sekarang jalan di backend
asli.

**Binari ARM64 HP bisa jalan di PC?**
Tidak. Kode yang sama dikompile ulang dengan kompiler/target arsitektur
tujuan; kode tidak ditulis ulang. ELF Linux juga tidak jalan sebagai
Win32, dan `.exe` Windows tidak jalan langsung di Linux.

**Hansip aman, kenapa kompile tetap ditolak?**
Hansip memeriksa bahasa (sintaks, modul, nama, tipe, memori), bukan
target dan pustaka sistem. `layanan`/`webkit` di Windows, fitur di luar
subset backend asli, dan 35 API GUI Win32 yang belum ada ditolak/gagal
jelas di tahap kompile/jalan. Lihat bab 18.

**Apa arti `Bosok! Kode mu bosok!`?**
Hansip menolak kodemu. Baca tempatnya, `Sebabe:` (sebab), dan
`Ndandani:` (cara memperbaiki). Galat lingkungan seperti berkas hilang
atau `rustc` tidak ada bukan Bosok.

## GUI dan Windows

**`.exe` saya diklik langsung keluar. Crash?**
Bila programnya konsol (`halo.jowo`), itu selesai normal: mencetak lalu
keluar dan jendela konsol ikut tutup. Untuk siap klik buat jendela GUI
yang menunggu (`uji/fixtures/contoh-lama/halo_windows/`), jalankan dari terminal, atau
pakai `.bat` yang `pause`.

**GUI apa yang jalan di perangkat pengguna?**
Subset `gui` backend asli PE untuk kompile di Windows, dan 123 dari 158
API Win32 untuk `.exe` backend asli. `gui_jowo.exe` terbukti jalan
normal di perangkat pengguna untuk kontrol yang dipakainya. Gambar,
grafik, grid, edit sel tabel, popover, animasi, dan kanvas belum jalan
di Win32 dan gagal jelas.

**Browser Windows kok tidak jalan tanpa WebView2 Runtime?**
`webview2` butuh Microsoft Edge WebView2 Runtime Evergreen yang tidak
ada di Windows, jadi belum didukung di sana. Contohnya menampilkan
dialog bahasa Indonesia yang menjelaskan itu, bukan hilang diam-diam.
Di Windows sungguhan Runtime harus terpasang dan
`WebView2Loader.dll` tetap di samping `.exe`.

**`sqlite3.dll` sudah di folder yang sama tetapi gagal dimuat.**
Di v0.5.0 itu bug runtime galat Windows 87; pakai v0.6.0. Pastikan juga
DLL-nya x64 resmi dan di samping `.exe` hasil kompile, bukan hanya di
folder kerja lain. Lihat bab 14.

**Kasir SQLite bisa jadi `.exe` lewat `layanan`?**
Belum. `layanan` ditolak di Windows. Jalan yang ada: FFI `sqlite3.dll`
backend asli, atau data JSON/berkas untuk aplikasi Windows.

## Web, data, layanan

**Server `web` siap internet publik?**
Belum diklaim begitu. Untuk lokal atau di belakang proxy tepercaya;
maks 512 sambungan satu thread per sambungan, belum HTTP/2. Baca
`PRODUKSI.md` dan bab 19.

**SQLite ada di modul apa?**
Di `layanan` backend asli, dan lewat FFI
`libsqlite3.so.0`/`sqlite3.dll` backend asli. Bukan di `data`, supaya
`data` tetap ringan tanpa OpenSSL/SQLite/Argon2.

**Kripto/WebSocket/OAuth2 jalan di Windows?**
Ya, lewat backend asli (BCrypt + Schannel). Argon2id dan
PostgreSQL Windows ditolak jelas.

**OAuth2 bisa memeriksa `id_token`?**
Tidak ada API JWT-nya dengan sengaja, karena verifikasi JWK belum
terbukti. Jangan percaya isi `id_token`; pakai userinfo lewat https.

**JSON angka besar aman?**
Ya untuk `utuh` i64 persis lewat `data.json_...`, misalnya
`9007199254740993`. Jangan lewatkan lewat `pecahan` bila ketepatan
penting.

## Editor dan pengujian

**Editor butuh pengaturan lingkungan?**
Tidak untuk paket yang benar: editor menemukan `jowo`/`jowo.exe` di
sampingnya dan kompiler menemukan `pustaka/` di samping dirinya.
Pengaturan tampilan ada di dalam aplikasi.

**Kompile dari editor di Windows butuh Rust?**
Tidak. Tombol Bangun/Jalan editor Windows memakai backend
asli PE; fitur/target yang belum didukung ditolak jelas di
panel keluaran.

**Uji dilewati berarti lulus?**
Tidak. Di `uji/kabeh.py` dilewati berarti prasyarat hilang dan sebabnya
ditulis. Bukti VM/Wine/qemu juga beda dari bukti HP/PC Windows; bab 18
menjelaskan cara membacanya.

**Skrip pasang versi lama boleh dipakai?**
Tidak. Setiap skrip hanya untuk versinya, misalnya
`pasang-jowo-0.6.0.sh` hanya untuk v0.6.0. Paket v0.5.0 jangan dipakai
lagi untuk FFI DLL pengguna, dan paket v0.5.1 jangan dipakai lagi
untuk `sistem.lakokake` backend asli.

## Kode lengkap penutup

Program kecil yang merangkum bab 09 dan 15 — berkas, JSON tidak dipakai,
backend asli tanpa `rustc`. Simpan sebagai `penutup.jowo`:

```jowo
nulis "nulis berkas:", nulis_berkas("cathetan.txt", "halo berkas\n")
nulis "isi:", waca_berkas("cathetan.txt")
cocogake simpen_bita("bita.bin", [0, 65, 255]):
    Kasil(n): nulis "bita kasimpen:", n
    Kliru(e): nulis "galat:", e
```

### Cara menjalankan satu per satu

1. `jowo hansip penutup.jowo`
2. `jowo penutup.jowo -o penutup --backend=asli`
3. `./penutup`

### Keluaran

```text
nulis berkas: true
isi: halo berkas

bita kasimpen: 3
```

Penjelasan baris penting ada di bab 09; pilihan backend di bab 15.

## Latihan kecil

1. Tulis pertanyaanmu sendiri yang belum terjawab, lalu cari jawabnya
   di `SPESIFIKASI.md`, `WINDOWS.md`, atau bab terkait sebelum bertanya.
2. Jalankan satu contoh dari tiap bab 09–17 dengan Hansip dulu.
3. Catat mana hasil yang terbukti di mesinmu dan mana yang baru
   terbukti di VM/Wine.

## Kesalahan umum

- **Mencampur versi bahasa dan versi aplikasi**, atau binari dan
  `pustaka/` antarversi.
- **Menganggap contoh konsol siap klik**, atau browser WebView2 jalan tanpa Runtime-nya.
- **Menganggap semua fitur/target pasti didukung**, atau Hansip
  aman berarti semua platform mendukung.
- **Memakai paket/skrip lama** untuk versi baru.
