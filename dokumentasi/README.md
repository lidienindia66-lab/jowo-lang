# Belajar Jowo — indeks dokumentasi

> Catatan versi: dokumen ini mengikuti Jowo v0.48.1, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


Folder ini berisi panduan belajar bahasa pemrograman
Jowo untuk pemula, ditulis dalam bahasa Indonesia. Sintaks, kata kunci, nama API, contoh kode, dan pesan
galat Hansip tetap bahasa Jawa seperti aslinya.

Versi yang didokumentasikan: Jowo v0.48.1, rilis terakhir
yang sudah final saat indeks ini dirapikan. Bab-babnya ditulis
bertahap mengikuti rilisnya masing-masing, jadi bab lama
menyebut versi masanya; keadaan sekarang diringkas di bagian
status di bawah dan di [README utama](../README.md).

## Cara memakai panduan ini

1. Baca bab berurutan dari 01 sampai 08. Setiap bab punya tujuan,
   konsep, kode lengkap yang bisa disalin, cara menjalankan satu
   per satu, keluaran yang diharapkan, penjelasan baris penting,
   latihan kecil, dan kesalahan umum.
2. Semua contoh di bab 01–08 jalan di backend asli, jadi
   bisa dijalankan dengan backend asli tanpa rustc:

   ```bash
   jowo --backend=asli halo.jowo
   ```

   Di Windows:

   ```powershell
   .\jowo.exe --backend=asli halo.jowo
   ```

3. Bila belum memasang Jowo, baca dulu bagian pemasangan di
   [README utama](../README.md). Di HP Linux ARM64 perintahnya
   satu baris: `bash pasang-jowo-0.48.1.sh && bash
   uji-jowo-0.48.1.sh`. Di Windows ekstrak paket
   `jowo-windows-amd64-v0.48.1.tar.gz`. Jangan memakai skrip
   atau paket versi lama untuk versi baru, dan jaga binari,
   folder `pustaka/`, serta folder aset editor tetap bersama
   satu versi.

## Bab dasar (01–08)

| Bab | Isi | Kamu bisa… |
|---|---|---|
| [01 — Mulai 15 menit](01-mulai-15-menit.md) | Program pertama, menjalankan, mengompile, Hansip pertama | Menjalankan dan mengompile program Jowo pertamamu |
| [02 — Dasar, tipe, dan variabel](02-dasar-tipe-variabel.md) | `iki`, `utuh`, `pecahan`, `tulisan`, `bolean`, operator, masukan `takon` | Menyimpan dan mengolah nilai dasar |
| [03 — Percabangan dan perulangan](03-percabangan-perulangan.md) | `yen`/`liyane`, `lan`/`utawa`/`ora`, `kanggo`, `nalika`, `mandheg`/`terusake`, `cocogake` dasar | Membuat program yang memilih dan mengulang |
| [04 — Fungsi](04-fungsi.md) | `fungsi`, parameter, `mbalekake`, rekursi | Memecah program jadi fungsi yang rapi |
| [05 — Dhaptar, peta, dan wangun](05-dhaptar-peta-wangun.md) | Daftar, peta kunci→isi, struktur buatan sendiri | Mengolah kumpulan data |
| [06 — Asil, mbokmenawa, dan pamilih](06-asil-mbokmenawa.md) | `asil`/`Kasil`/`Kliru`, `mbokmenawa`/`Ana`/`OraAna`, operator `?`, `pamilih` | Menangani kegagalan tanpa program runtuh |
| [07 — Pinjam dan memori](07-pinjam-dan-memori.md) | `&`, `&owah`, `*`, kepemilikan dasar | Memahami aturan memori yang dijaga Hansip |
| [08 — Modul, proyek, Hansip, dan galat](08-modul-proyek-hansip.md) | `nganggo`, proyek `jowo.proyek`, membaca pesan Bosok, `rapikake`, `peling` | Menyusun program banyak berkas dan memperbaiki galat |

## Referensi

- [referensi-perintah.md](referensi-perintah.md) — semua
  perintah dan flag CLI `jowo` dan `jowo-ngarep` satu per satu:
  menjalankan, mengompile, backend/target/ikon, proyek, Hansip,
  `rapikake`, `peling`, REPL, stdin, `-c`, cache, editor, dan
  `jowo-ngarep priksa`/`kompile`. Setiap perintah dijelaskan kapan
  dipakai, sintaksnya, contoh nyata, keluarannya, dan kode
  keluarnya.
- [referensi-modul.md](referensi-modul.md) — API penting
  tiga belas modul utama `web`, `gui`, `data`, `sistem`, `media`,
  `layanan`, `webkit`, `webview2`, `trapan`, `skrip`, `laras`,
  `gpu`, dan `zstd` satu per satu:
  kegunaan, bentuk panggilan, contoh, serta batas
  platform/backend.

## Bab lanjutan (09–30)

| Bab | Isi |
|---|---|
| [09 — Berkas, data, dan JSON](09-berkas-data-json.md) | Berkas teks/bita, modul `data`, JSON |
| [10 — GUI desktop](10-gui.md) | Modul `gui` GTK3/Win32 |
| [11 — Web dan server](11-web-server.md) | Modul `web`: HTML/CSS/JavaScript, HTTP, rute, socket |
| [12 — Layanan: SQLite, kripto, WebSocket, OAuth2](12-layanan-sqlite-kripto-websocket-oauth2.md) | Modul `layanan` (backend asli Linux/Windows) |
| [13 — Sistem, proses, dan media](13-sistem-proses-media.md) | Modul `sistem` dan `media` |
| [14 — FFI Linux dan Windows](14-ffi-linux-windows.md) | Memanggil pustaka C, `.so`, dan DLL |
| [15 — Backend asli dan PE](15-backend-asli-dan-pe.md) | Backend asli satu-satunya backend, kompile tanpa rustc |
| [16 — Windows](16-windows.md) | Paket Windows, Win32, WebView2, uji Windows |
| [17 — Editor Jowo](17-editor.md) | IDE Hitam Perak: mode Otomatis Raster sejak v0.36.0, HTML/CSS dan native cadangan manual, 5 tema satu button Tema, tanpa minimap, target Bangun 3 target, Jalan vs Bangun |
| [18 — Pengujian](18-pengujian.md) | Hansip, proyek uji, rapikake, peling, regresi |
| [19 — Keamanan](19-keamanan.md) | Batas aman, FFI, kripto, OAuth2, server |
| [20 — Tanya-jawab](20-tanya-jawab.md) | Masalah umum dan cara memperbaikinya |
| [21 — Kompiler Jowo dan bootstrap](kompiler-bootstrap.md) | Tahap 4A–4C `jowo-ngarep`: front-end + Hansip/typeck + backend ELF/PE ditulis Jowo, cara membangunnya, bootstrap gen2=gen3, peta Tahap 4A–4D |
| [22 — Trapan lintas platform](22-trapan-lintas-platform.md) | Modul `trapan` v0.18.0: aplikasi desktop HTML/CSS/JS lokal satu kode Linux/Windows, jembatan `timbali`/`rungokake`, prasyarat WebKitGTK/WebView2, batas proot |
| [23 — Tujuh belas kata v0.20.0](23-tujuh-belas-kata-v0200.md) | `tetep`/`publik`/`modul`/`makro`/`bebaya`/`njaba`/`ngasilake`/`coba`/`gabungan`/`paket`/`gawan`/`ngendi`/`dhewe`/`tandha`/`abstrak`/`warisan`/`aman`: sintaks, makna, galat Hansip, batas, migrasi nama lama |
| [24 — Fondasi server publik v0.21.0](24-server-publik.md) | Epoll/nonblocking, worker banyak inti, batas 10000, DNS/IPv6, backpressure, sendfile, streaming chunked, angka beban loopback VM, prasyarat deploy, keterbatasan |
| [25 — Server publik lanjutan v0.22.0](25-server-publik-lanjutan.md) | HTTP/2 h2/h2c, TLS SNI/ALPN/rotasi, ACME HTTP-01/TLS-ALPN-01, sesi/cache/antrean bersama SQLite WAL vs PostgreSQL, lockout/TOTP/reset/CSRF/CORS/CSP/HSTS, WebSocket event, ETag/Range/pra-kompresi, PostgreSQL pool/prepared/async/migrasi, operasi/proxy tepercaya/load balancer, batas Windows, bukti VM vs belum terbukti |
| [26 — Situs skrip v0.23.0](26-situs-skrip.md) | Mode scripting : `jowo layani`, routing berkas-kaca `[id]`, `layani.konfig`, API `nganggo skrip`, cithakan rangka/komponen/XSS, sesi/CSRF/pesen sapisan, unggahan aman, JSON API, mili, ajeg ETag, cache dev/produksi, deploy HP/server, migrasi `web.rute_*`, batas Windows |
| [27 — Laras](27-laras.md) | Framework aplikasi web: rute, pangolah, model, migrasi, antrean, jadwal, template `.cithakan` bertipe, keamanan login |
| [28 — Async inti](28-async-inti.md) | `bebarengan`/`ngenteni` milik inti Jowo, bukan Laras |
| [29 — Raster Jowo](29-raster-jowo.md) | HTML/CSS subset dirender Jowo sendiri ke framebuffer, tanpa JavaScript |
| [30 — Kata kunci Jowo](30-kata-kunci.md) | 57 kata aktif/kontekstual satu per satu: arti, contoh, fungsi, kegunaan, bedanya dengan kata terkait; termasuk `wadah` dan `wadah umom` berpengaman |
| [31 — Kompile inkremental, LSP, dan registry paket](31-inkremental-lsp-registry.md) | Cache kompile yang aman, server `jowo lsp` + autocomplete IDE, dependensi dari registry direktori/HTTP statis dengan kunci hash |
| [32 — GPU Vulkan](32-gpu-vulkan.md) | Modul `gpu` v0.46.0: kubus 3D berputar dengan kartu grafis lewat Vulkan, API Jawa sederhana, syarat driver, keterbatasan |
| [33 — Kompresi Zstandard dan Arsip Jowo](33-zstd-arsip.md) | Modul `zstd` v0.48.0: kompres/bukak tulisan base64url dengan wates anti bom, syarat pustaka Zstandard sistem, dan aplikasi contoh Arsip Jowo (arsip polos dan bersandi) |

Rujukan teknis pendampingnya adalah dokumen akar repo: `SPESIFIKASI.md` (spesifikasi bahasa),
`KAMUS.md` (kamus kata kunci dan API), `WINDOWS.md`,
`ABI-BACKEND-ASLI.md`, `LAYANAN-KRIPTO-WEBSOCKET-OAUTH2.md`,
`PRODUKSI.md`, dan `pustaka/README.md`.

## Status jujur yang berlaku di semua bab

- Jowo adalah kompiler, bukan interpreter.
- Backend asli satu-satunya backend sejak v0.34.0, tanpa
  rustc; `--backend=asli` tetap diterima dan flag lama
  `--backend=rust`/`--rust`/`backend = rust` adalah galat
  migrasi. `dinamis` jalan backend asli; ulir sungguhan
  dihapus berlabel migrasi async inti. Target hanya Linux
  x86_64/aarch64 dan Windows x86_64. Kompiler utama `jowo`
  ditulis dan dibangun Jowo; paket/source tanpa `jowo-rust`,
  Cargo, atau `.rs`. Bootstrap aarch64/Windows/HP belum
  terbukti sampai ada laporan uji nyata.
- Modul `layanan` jalan di backend asli Linux/Windows
  (Argon2id/PostgreSQL Windows ditolak jelas).
- Modul `trapan` (v0.18.0, bab 22) satu kode Linux/Windows:
  Linux butuh WebKitGTK 4.1, Windows butuh WebView2 Runtime
  Evergreen + `WebView2Loader.dll` di samping `.exe`; HTML
  tidak jalan tanpa WebView2 Runtime dan berat di proot HP. Windows satu
  jendela trapan per proses; aset masih folder di samping
  binari, belum ditanam, dan `pustaka/` wajib di samping
  kompiler satu versi. Sejak v0.19.0 `gui` + `trapan` Windows
  sah berurutan satu putaran pesan; `gui` + `webview2` dan
  `trapan` + `webview2` tetap ditolak.
- IDE Hitam Perak (bab 17): mode Otomatis memakai renderer
  raster buatan Jowo sendiri sejak v0.36.0, tanpa WebKit,
  WebView2, GTK, atau JavaScript; mode HTML/CSS dan native
  tetap bisa dipilih manual. Target Bangun Linux
  aarch64/Linux x86_64/Windows x86_64, Jalan hanya mesin saat
  ini, aset editor masih folder terpisah di samping binari.
- Modul `zstd` (v0.48.0, bab 33) mengompres dan membuka
  tulisan lewat pustaka Zstandard sistem (`libzstd.so.1` di
  Linux, `libzstd.dll` di Windows) yang tidak dibundel Jowo;
  paket Linux menyatakannya sebagai Suggests/Recommends,
  bukan syarat pasang. Bila pustakanya tidak ada, program
  mendapat galat yang jelas lewat `zstd.kasedhiya()` dan
  `zstd.galat()`. Aplikasi contohnya Arsip Jowo ada di
  folder `contoh-arsip/` dan ikut paket contoh.
- Angka hasil uji inti v0.43.0 yang berlaku adalah angka
  versi itu, bukan angka versi lama di bab-bab ini. Sebagai
  riwayat, uji inti v0.42.0 (VM Linux x86_64, 24 Desember
  2026) mencatat `wadah_umom` 20/20, registry builtin 43 OK,
  async inti 14/14, Hansip 69/69, Laras async 44/44, dan
  contoh kata 278/278. Bukti VM tidak sama dengan bukti di
  HP atau PC Windows sungguhan; batas tiap versi disebut di
  catatan rilisnya. Contoh di bab 01–08 jalan di backend
  asli.

Contoh pengguna (57 kata aktif/kontekstual + 0 cadangan)
ada di `../contoh/README.md`; contoh server publik di
`../contoh-server-publik/utama.jowo`, contoh lanjutan di
`../contoh-server-publik-lanjutan/utama.jowo`, contoh
deploy di `../deploy/`, contoh situs skrip di
`../contoh-situs-skrip/` (jalankan `jowo layani` di folder itu). Path `uji/fixtures/contoh-lama/...` di bab-bab adalah fixture regresi lama di source repo, bukan contoh pengguna dan tidak ikut paket pengguna.
