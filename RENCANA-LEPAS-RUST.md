# Rencana Jowo lepas dari Rust

> **Arsip historis.** Dokumen kerja masa itu; isinya
> catatan perencanaan/pengukuran pada versinya, bukan
> petunjuk untuk Jowo sekarang. Keadaan sekarang ada di
> README.md dan dokumentasi/.

Jowo, ditempa kaya wojo.

> Penjelasan dokumen ini memakai bahasa Indonesia. Sintaks, kata
> kunci, nama API, dan contoh kode Jowo tetap seperti aslinya.
> Keadaan terakhir yang dicatat di sini adalah Jowo v0.14.0 Tahap 4D
> (CLI/REPL/proyek/`rapikake`/`peling`/ikon/editor/alat ditulis
> Jowo, binari utama dibangun kompiler Jowo, backend asli jadi
> bawaan, bootstrap gen2=gen3 byte-identik terbukti di VM Linux
> x86_64; codegen Rust jadi mode kompatibilitas `jowo-rust`).

## Ringkasan untuk pemula

Dokumen ini menjawab pertanyaan pemilik pada 17 Desember 2026: bisakah
Jowo lepas dari Rust? Jawabannya **bisa, bertahap** — dan sampai
v0.14.0 Tahap 4D jalur utamanya sudah lepas, dengan sisa Rust
persis mode kompatibilitas di bawah:

- **Sudah bisa:** mengompile subset inti `.jowo` menjadi program
  Linux (ELF) dan Windows (PE32+ `.exe`) dengan `--backend=asli`
  tanpa `rustc` saat mengompile, termasuk FFI C-ABI/DLL dan
  seluruh modul pustaka Tahap 3 dari logika Jowo pustaka di atas
  pustaka sistem: Tahap 3A data/JSON/tanggal/Unicode, Tahap 3B
  sistem/proses/media, Tahap 3C web/HTTP/TCP, Tahap 3D layanan
  (HTTPS/SQLite/kripto/WebSocket/OAuth2), dan Tahap 3E
  GUI/WebKit Linux serta GUI/WebView2 Windows. **Tahap 3
  pustaka selesai.** Front-end kompiler (lexer, parser, pemuat
  modul, diagnostik/Bosok, registry `njero`, validasi FFI)
  ditulis Jowo sejak v0.11.0 Tahap 4A, resolver/type checker/
  Hansip sejak v0.12.0 Tahap 4B, backend asli ELF/PE sejak
  v0.13.0 Tahap 4C, dan CLI/REPL/proyek/`rapikake`/`peling`/
  ikon/editor/alat sejak v0.14.0 Tahap 4D (delapan berkas baru
  6.250 baris; seluruh `kompiler/*.jowo` 22 berkas, 33.347
  baris). Binari utama `jowo` dibangun kompiler Jowo dan
  backend asli adalah bawaan, dengan bootstrap titik tetap
  gen2=gen3 byte-identik terbukti di VM Linux x86_64.
- **Sisa Rust persis:** codegen backend Rust tidak diporting;
  `--backend=rust`/`--rust` adalah mode kompatibilitas
  eksplisit lewat pendamping `jowo-rust` + `rustc` untuk fitur
  di luar subset backend asli (Linux GTK 158, Windows Win32
  123/158 dengan 35 gagal jelas, WebKit Linux, WebView2
  Windows), tanpa fallback diam-diam. Argon2id/PostgreSQL
  Windows backend asli ditolak jelas; bootstrap
  aarch64/Windows/HP belum terbukti.
- **Bukti:** backend asli terbukti di VM/Xvfb/Wine/qemu; Tahap
  4D terverifikasi di VM lewat suite `uji/tahap4d_e2e.py`
  (diferensial CLI lawan oracle Rust, cache, delegasi, REPL,
  PATH jebakan, bootstrap gen2=gen3 identik). Bukti di HP
  Redmi A5, PC Windows sungguhan,
  WebView2 Runtime/situs sungguhan, dan internet sungguhan
  belum dilaporkan; jangan membaca rencana ini sebagai klaim
  perangkat sungguhan.
- FFI adalah pagar pengaman, **bukan sandbox** (lihat
  [ABI-BACKEND-ASLI.md](ABI-BACKEND-ASLI.md)).

Jowo v0.2.0 belum lepas dari Rust. Rilis itu mengganti nama final
Wojo menjadi Jowo dan mengunci jalan keluarnya; ia tidak
berpura-pura backend native sudah menggantikan seluruh kompiler dan
runtime sekarang. Status tiap rilis sesudahnya dicatat berurutan di
bawah, lalu rencana tahap dan gerbangnya.

## Daftar isi

- [Status v0.14.0 (19 Desember 2026) — Tahap 4D CLI/editor/alat ditulis Jowo](#status-v0140-19-desember-2026--tahap-4d-clieditoralat-ditulis-jowo)
- [Status v0.13.0 (19 Desember 2026) — Tahap 4C backend asli ELF/PE kompiler](#status-v0130-19-desember-2026--tahap-4c-backend-asli-elfpe-kompiler)
- [Status v0.12.0 (19 Desember 2026) — Tahap 4B Hansip/typeck kompiler](#status-v0120-19-desember-2026--tahap-4b-hansiptypeck-kompiler)
- [Status v0.11.0 (19 Desember 2026) — Tahap 4A front-end kompiler](#status-v0110-19-desember-2026--tahap-4a-front-end-kompiler)
- [Status v0.10.0 (19 Desember 2026) — Tahap 3E GUI/WebKit/WebView2](#status-v0100-19-desember-2026--tahap-3e-guiwebkitwebview2)
- [Status v0.9.0 (19 Desember 2026) — Tahap 3D layanan](#status-v090-19-desember-2026--tahap-3d-layanan)
- [Status v0.8.0 (19 Desember 2026) — Tahap 3C web/HTTP/TCP](#status-v080-19-desember-2026--tahap-3c-webhttptcp)
- [Status v0.7.0 (19 Desember 2026) — Tahap 3B sistem/proses/media](#status-v070-19-desember-2026--tahap-3b-sistemprosesmedia)
- [Status v0.6.0 (19 Desember 2026) — Tahap 3A data/JSON/tanggal/Unicode](#status-v060-19-desember-2026--tahap-3a-datajsontanggalunicode)
- [Status v0.5.2 (19 Desember 2026) — perbaikan satuan batas waktu proses](#status-v052-19-desember-2026--perbaikan-satuan-batas-waktu-proses)
- [Status v0.5.1 (19 Desember 2026) — perbaikan FFI DLL Windows](#status-v051-19-desember-2026--perbaikan-ffi-dll-windows)
- [Status v0.5.0 (19 Desember 2026) — Backend PE Windows](#status-v050-19-desember-2026--backend-pe-windows)
- [Status v0.4.0 (19 Desember 2026) — Tahap 2A](#status-v040-19-desember-2026--tahap-2a)
- [Status v0.3.0 (18 Desember 2026) — Tahap 1A](#status-v030-18-desember-2026--tahap-1a)
- [Keadaan v0.2.0 (baseline sebelum Tahap 1A)](#keadaan-v020-baseline-sebelum-tahap-1a)
- [Tiga arti "lepas Rust"](#tiga-arti-lepas-rust)
- [Aset self-hosting lama](#aset-self-hosting-lama)
- [Keputusan yang harus dibekukan sebelum backend besar](#keputusan-yang-harus-dibekukan-sebelum-backend-besar)
- [Tahap dan gerbang terukur](#tahap-dan-gerbang-terukur)
- [Yang sengaja tidak dikerjakan](#yang-sengaja-tidak-dikerjakan)
- [Risiko terbesar](#risiko-terbesar)
- [Kesimpulan](#kesimpulan)

## Perintah yang disebut dalam rencana ini

Dijelaskan satu per satu supaya tidak tertukar:

### `--backend=rust`

- **Tujuan:** jalur bawaan fitur penuh; kompiler Jowo menghasilkan
  Rust lalu memanggil `rustc`.
- **Contoh:** `jowo halo.jowo -o halo --backend=rust`
- **Hasil:** program dengan semua fitur yang didukung target.
- **Batas/kesalahan umum:** membutuhkan `rustc` saat mengompile
  (di Windows toolchain gnu). FFI pengguna ditolak jelas di jalur
  ini.

### `--backend=asli`

- **Tujuan:** jalur subset tanpa `rustc` saat mengompile; kompiler
  menulis ELF Linux atau PE Windows sendiri.
- **Contoh:** `jowo halo.jowo -o halo --backend=asli`
- **Hasil:** program subset inti + FFI + seluruh modul Tahap 3
  (gui/webkit di Linux, gui/webview2 di Windows).
- **Batas/kesalahan umum:** fitur di luar subset — misalnya
  kebersamaan thread/async, `webkit` di Windows, `webview2` di
  Linux, `gui`+`webview2` — ditolak jelas tanpa binari, bukan
  diam-diam jatuh ke backend Rust. Kompilernya sendiri masih
  Rust. Rincian: [ABI-BACKEND-ASLI.md](ABI-BACKEND-ASLI.md).

### `jowo hansip`

- **Tujuan:** memeriksa kode (sintaks/modul/nama/tipe/pinjam) tanpa
  membuat binari dan tanpa `rustc`.
- **Contoh:** `jowo hansip halo.jowo`
- **Hasil:** lulus, atau penolakan diawali `Bosok! Kode mu bosok!`
  dengan sebab dan cara memperbaikinya.
- **Batas/kesalahan umum:** lulus Hansip tidak berarti semua fitur
  lulus backend asli; gerbang subset backend tetap berlaku saat
  mengompile.

### `jowo-ngarep priksa`

- **Tujuan:** memeriksa program dengan front-end + pemeriksa
  kompiler yang ditulis Jowo (Tahap 4A–4B): lexer, parser,
  pemuat modul, diagnostik/Bosok, registry `njero`, validasi
  FFI, resolver nama/impor, type checker, dan Hansip
  ownership/pinjam + peling bocor. Hanya memeriksa/mengurai,
  tidak membuat binari.
- **Contoh:** `jowo-ngarep priksa halo.jowo [--ringkes|--ast|--token] [--siji-berkas] [--sintaks]`,
  `jowo-ngarep --help`, `jowo-ngarep --version` (melaporkan
  0.13.0).
- **Hasil:** `priksa` bawaan pemeriksaan penuh, hanya menerima
  yang diterima `jowo hansip` Rust; ringkasan AST deterministik
  (bawaan/`--ringkes`), pohon AST (`--ast`), atau daftar token
  (`--token`); `--sintaks` front-end saja tanpa
  nama/jinising/memori; `--siji-berkas` lex+parse satu berkas
  tanpa pemuat modul (fragmen sintaks saja); mode weton dobel
  kode keluar 2. Kode metu 0 kasil, 1 Bosok (kategori, lokasi,
  cuplikan, `Sebabe:`, `Ndandani:`), 2 galat
  lingkungan/argumen tidak dibosokkan.
- **Batas/kesalahan umum:** lulus `priksa` bukan jaminan backend
  mendukung programnya; kompiler utama Rust tetap
  bawaan/jaring pengaman. Dibangun dari source dengan kompiler
  yang sudah ada: `jowo --backend=asli -o jowo-ngarep
  kompiler/utama.jowo` (varian `--target
  aarch64-unknown-linux-gnu` dan `--target
  x86_64-pc-windows-gnu` mengikuti pola backend asli yang sudah
  ada; hasil keduanya belum terbukti di HP/PC Windows).

### `jowo-ngarep kompile`

- **Tujuan:** mengompile program dengan seluruh kompiler yang
  ditulis Jowo (Tahap 4A–4C): front-end + pemeriksa, lalu
  backend asli Jowo menulis ELF/PE sendiri tanpa
  rustc/cc/as/ld/linker eksternal.
- **Contoh:** `jowo-ngarep kompile halo.jowo -o halo`,
  `jowo-ngarep kompile halo.jowo -o halo-arm --target linux-aarch64`,
  `jowo-ngarep kompile halo.jowo -o halo.exe --target windows-x86_64 [--ikon ikon.png]`.
- **Hasil:** binari subset yang sama dengan `jowo
  --backend=asli` (inti + modul Tahap 3 sesuai platform, FFI/
  callback, ikon/manifest PE, subsystem console/GUI),
  deterministik; target/fitur yang belum setara ditolak jelas
  kode keluar 2 tanpa binari setengah jadi dan tanpa fallback
  diam-diam ke Rust. Kode metu 0 kasil, 1 Bosok, 2 galat
  lingkungan/argumen/target/fitur backend.
- **Batas/kesalahan umum:** jauh lebih lambat dari Rust
  (kompile halo sekitar 2 detik, kompiler sendiri 216–295 detik
  di VM); kompiler utama Rust tetap bawaan/jaring pengaman
  fitur penuh sampai Tahap 4D. Debug backend ter-gate env
  `JOWO_DEBUG_IR`/`JOWO_DEBUG_TUGAS`/`JOWO_DEBUG_EXPR`/
  `JOWO_DEBUG_VAR`/`JOWO_DEBUG_RUNTIME`/`JOWO_DEBUG_ALAMAT`.

## Status v0.14.0 (19 Desember 2026) — Tahap 4D CLI/editor/alat ditulis Jowo

Tahap 4 selesai: CLI utama, REPL, proyek, `rapikake`, `peling`,
dan ikon pindah ke Jowo (`kompiler/cli.jowo` 994 baris,
`cli_dhasar.jowo` 993, `repl.jowo` 832, `rapikake.jowo` 986,
`peling.jowo` 1.185, `ikon.jowo` 701, `proyek.jowo` 542,
`ngarep.jowo` 17; total baru **6.250 baris**, seluruh
`kompiler/*.jowo` 22 berkas, 33.347 baris). Binari utama
`jowo`/`jowo.exe` dibangun kompiler Jowo, backend bawaan
menjadi backend asli, dan editor/hex editor dibangun kompiler
Jowo dengan tombol memanggil CLI baru. Keputusan codegen Rust:
tidak diporting — `--backend=rust`/`--rust` mendelegasikan
eksplisit ke pendamping `jowo-rust` (tetap butuh rustc, bukan
jalur mandiri, tanpa fallback diam-diam). Suite permanen
`uji/tahap4d_e2e.py` menguji diferensial CLI lawan oracle Rust,
cache, delegasi, REPL, kompatibilitas `priksa`/`kompile`, PATH
jebakan toolchain, dan bootstrap gen2=gen3 byte-identik binari
utama di VM Linux x86_64. Sisa Rust persisnya mode
kompatibilitas itu; bootstrap aarch64/Windows/HP dan bukti
HP/PC Windows v0.14.0 belum terbukti. Rincian:
catatan rilis versi itu dan
[dokumentasi/kompiler-bootstrap.md](dokumentasi/kompiler-bootstrap.md).

## Status v0.13.0 (19 Desember 2026) — Tahap 4C backend asli ELF/PE kompiler

Tahap 4 berlanjut: backend asli pindah ke Jowo. Source barunya
`kompiler/backend.jowo` (penurunan AST+jinising ke IR tumpukan:
register/stack, panggilan internal/C/FFI/callback,
refcount/COW/allocator, trap, semua tipe inti, generik
monomorf, modul, builtin/runtime, extension registry + logika
pustaka Tahap 3, 7.536 baris), `kompiler/mesin.jowo` (emitter
x86_64/aarch64 + penulis ELF64 statis W^X dan dinamis
`PT_INTERP`/`DT_NEEDED`/GOT/dlopen serta PE32+ import/IAT/
reloc/rsrc ikon+manifest/pdata/xdata/ASLR/NX/W^X deterministik,
2.186 baris), `kompiler/ir.jowo` (91 baris), dan
`kompiler/runtime.jowo` (runtime inti + overlay Windows persis
backend Rust, 71 baris), total baru **9.979 baris** termasuk
mode `kompile` di `utama.jowo` (205 baris); seluruh
`kompiler/*.jowo` kini 14 berkas, 27.243 baris. Binari
pendamping `jowo-ngarep` kini `kompile` sesudah `priksa`:
target `linux-x86_64`/`linux-aarch64`/`windows-x86_64`, `--ikon`
PNG untuk PE, tanpa toolchain eksternal, fitur belum setara
ditolak jelas tanpa binari setengah jadi. Suite diferensial
permanen `uji/tahap4c_e2e.py` (terdaftar `uji/kabeh.py`)
membandingkan stdout/stderr/kode keluar lawan backend asli Rust
(inti, trap, pustaka, FFI libc + SQLite), determinisme ELF/PE,
W^X, struktur PE ASLR/NX, PATH jebakan toolchain bersih,
kompile contoh gui/editor/webkit/layanan, halo aarch64 jalan di
qemu-aarch64, halo PE jalan di Wine, dan bootstrap: generasi 1
mengompile `kompiler/utama.jowo` menjadi generasi 2 (295,48 detik),
generasi 2 `priksa`+`kompile` halo jalan, generasi 2
mengompile `kompiler/utama.jowo` menjadi generasi 3 (215,80 detik,
VM berbagi beban) yang **byte-identik** dengan generasi 2
(7.397.600 bita) — gerbang stage2=stage3 terbukti di VM Linux
x86_64. Regresi: tahap4a 453/453, tahap4b 770/771 sebelum cek
versi suite diperbarui, ffi 21/21, backend asli 46/46, typeck
94/94, modul 40/40, struktur 43/43, cargo 12/12; suite backend
PE lama timeout GUI Wine dan suite editor timeout di VM ini,
dicatat apa adanya. Kompiler utama **tetap Rust** dan
bawaan/jaring pengaman — sisa Rust codegen backend Rust dan
CLI/REPL/proyek/`rapikake`/`peling`/ikon/editor/alat (4D),
bootstrap platform lain — jadi belum lepas Rust total. Bukti 4C
baru VM/Wine/qemu; HP ARM64 dan PC Windows v0.13.0
belum terbukti, dan paket/skrip v0.12.0 jangan dipakai untuk
v0.13.0. Rincian: catatan rilis versi itu
dan
[dokumentasi/kompiler-bootstrap.md](dokumentasi/kompiler-bootstrap.md).

## Status v0.12.0 (19 Desember 2026) — Tahap 4B Hansip/typeck kompiler

Tahap 4 berlanjut: pemeriksa kompiler pindah ke Jowo. Source
barunya `kompiler/jinising.jowo` (resolver nama/impor +
registry/validasi, 4.149 baris), `kompiler/priksa.jowo` (type
checker, 4.391 baris), dan `kompiler/hansip.jowo` (Hansip
ownership/pinjam + peling bocor, 4.358 baris), total baru
**12.898 baris**; seluruh `kompiler/*.jowo` kini 10 berkas,
17.242 baris (`ast` 146, `diagnostik` 325, `lexer` 406, `modul`
1.272, `parser` 1.911, `unicode` 185, `utama` 99, ditambah tiga
berkas 4B). Cakupannya scope/modul/alias/terusan,
deklarasi/`wangun`/`pamilih`/`cara`/`watak`/`nglakoni`,
generik/trait/batas/jinising gandheng/dinamis,
`asil`/`mbokmenawa`/`?`, `cekelan`, `dhaptar`/`peta`/
`gandhengan`, literal/operator tanpa promosi liar,
panggilan/argumen/callback, akses/indeks, pola `cocogake`
tuntas, `ngenteni`/`bebarengan`, `njero`/FFI/registry
extension, builtin/pustaka, pinjam `&`/`&owah`/deref/reborrow/
two-phase, pindah/salinan/perangan, NLL, konflik pinjam, pakai
sesudah pindah, mutasi saat dipinjam, return pinjam lokal, dan
peling bocor `nalika bener`. Binari pendamping `jowo-ngarep`
kini `priksa` bawaan pemeriksaan penuh (front-end +
resolver/typeck/Hansip Jowo), hanya menerima yang diterima
`jowo hansip` Rust; Bosok kategori/lokasi/cuplikan/`Sebabe:`/
`Ndandani:`, galat lingkungan kode keluar 2 tidak dibosokkan,
`--ringkes`/`--ast`/`--token` dipertahankan, `--sintaks` baru
untuk front-end saja, `--siji-berkas` fragmen sintaks saja,
mode weton dobel kode keluar 2, `--version` melaporkan
`jowo-ngarep 0.12.0 — front-end + Hansip/typeck kompiler Jowo (Tahap 4B)`.
Suite diferensial permanen `uji/tahap4b_e2e.py` (1.659 baris,
terdaftar `uji/kabeh.py`) lulus **771/771**, 1 dilewati opsional
(kasir tidak ada di repo): CLI, korpus 110 berkas
`--siji-berkas`, 45 program utuh (editor, hex editor,
`kompiler/utama.jowo` sendiri, impor 8 modul utama + 8 nama
lama + alias, contoh `galat-*` ditolak sama), sintetis 218+4,
fuzz deterministik wiji 20261220 360 kasus (oracle terima 65,
tolak 295), benchmark. Enam beda Tahap 4A tertutup: kategori
jeneng/jinising/memori kini wajib sama oracle. Benchmark VM
(median 3x): binari Linux x86_64 4.968.672 bita; `priksa`
editor 3,03 detik lawan Hansip Rust 0,06, kompiler sendiri
47,69 lawan 0,97 (memeriksa dirinya sendiri lulus, jauh lebih
lambat dari Rust), hex editor 3,28 lawan 0,04, pengimpor `gui`
0,28 lawan 0,01; fase Hansip dioptimasi dari >91 detik menjadi
5,1 detik untuk kompiler sendiri, sisa waktu terutama
front-end/registry/typeck. Kompiler utama **tetap Rust** dan
bawaan/jaring pengaman — sisa Rust backend asli ELF/PE (4C),
codegen Rust, CLI/REPL/proyek/`rapikake`/`peling`/ikon/editor/
alat (4D), bootstrap stage1/2/3 identik (4D) — jadi belum
self-hosting/bootstrap dan belum lepas Rust total. Bukti 4B
baru VM: Wine dan qemu-aarch64 tidak ada di VM saat ini
(kandidat apt kosong) sehingga verifikasi PE/Wine dan
aarch64/qemu ekstraksi bersih tidak bisa diulang seperti
v0.11.0; HP ARM64 dan PC Windows v0.12.0 belum
terbukti, dan paket/skrip v0.11.0 jangan dipakai untuk
v0.12.0. Rincian: catatan rilis versi itu
dan
[dokumentasi/kompiler-bootstrap.md](dokumentasi/kompiler-bootstrap.md).

## Status v0.11.0 (19 Desember 2026) — Tahap 4A front-end kompiler

Tahap 4 dimulai: front-end kompiler pindah ke Jowo. Source-nya
`kompiler/ast.jowo` (146 baris), `diagnostik.jowo` (325),
`unicode.jowo` (185), `lexer.jowo` (406), `parser.jowo` (1.911),
`modul.jowo` (1.272), dan `utama.jowo` (72), total **4.317
baris**. Cakupannya lexer (indentasi, identifier Unicode tabel
rentang rustc, literal dan batasnya), parser seluruh sintaks
v0.10.0 (`wangun`/`pamilih`/`cocogake`, generik,
`watak`/`nglakoni`, `cekelan`, pola `asil`/`mbokmenawa`,
`njero`/FFI), pemuat modul (impor kutip/nama baku/lokal/
`JOWO_DALAN`/extension `njero`, siklus, alias, isi modul, batas
kedalaman 128/4.096 modul/8 MiB per berkas/32 MiB total, UTF-8),
diagnostik/Bosok, registry API `njero`, dan validasi FFI.
Hasilnya binari pendamping `jowo-ngarep`
(`priksa [--ringkes|--ast|--token] [--siji-berkas]`, `--help`,
`--version` 0.11.0; kode metu 0 kasil, 1 Bosok, 2 galat
lingkungan/argumen), dikompile kompiler Jowo v0.10.0 backend
asli tanpa `rustc` menjadi binari mandiri Linux x86_64 sebesar
1.192.160 byte. Terverifikasi di VM: suite Tahap 4A 453/453 (korpus 110 berkas,
45 program utuh, fuzz 200), editor 6 modul/6.323 simpul,
aarch64/qemu dan PE/Wine lulus. Performa awal jujur: `priksa` editor sekitar
0,9 detik dan berkas pustaka terbesar sekitar 6,2 detik di VM,
jauh lebih lambat dari Hansip Rust (editor sekitar 0,03 detik).
Kompiler utama **masih Rust** — typeck/Hansip, codegen Rust,
backend asli, CLI, editor, dan alat belum pindah — jadi belum
self-hosting/bootstrap dan belum lepas Rust total. Berikutnya
rencana: Hansip/typeck (4B), backend asli ELF/PE ditulis Jowo
(4C), CLI/editor/alat + bootstrap stage1/2/3 identik (4D).
Suite `uji/tahap4a_e2e.py` lulus 453/453 dan paket v0.11.0
tersedia; HP ARM64,
PC Windows untuk v0.11.0 belum terbukti. Rincian:
catatan rilis versi itu dan
[dokumentasi/kompiler-bootstrap.md](dokumentasi/kompiler-bootstrap.md).

## Status v0.10.0 (19 Desember 2026) — Tahap 3E GUI/WebKit/WebView2

Modul terakhir Tahap 3 — GUI/WebKit Linux dan GUI/WebView2
Windows — sudah pindah, sehingga **Tahap 3 pustaka selesai**
(3A–3E semua modul pindah). Deklarasi tetap satu sumber di
`pustaka/gui/utama.jowo` (158 API), `pustaka/webkit/utama.jowo`
(62 API), dan `pustaka/webview2/utama.jowo` (20 API); API publik
tidak berubah. Logika backend asli ditulis Jowo di
`pustaka/gui/asli.jowo` (5.458 baris, GTK3 Linux),
`pustaka/gui/asli_windows.jowo` (6.772 baris, Win32, termasuk 35
API yang di backend Rust Windows gagal jelas kini
diimplementasikan di backend asli), `pustaka/webkit/asli.jowo`
(4.281 baris, WebKitGTK Linux), dan `pustaka/webview2/asli.jowo`
(1.808 baris, WebView2 COM Windows), total 18.319 baris.
GTK/Win32/WebKitGTK/WebView2 COM tetap pustaka sistem; primitif
FFI/callback/trampolin kecil di kompiler; tidak ada `unsafe`
bebas pengguna, TLS tidak dilemahkan, tidak ada MITM/CA khusus,
mesin browser tidak dibuat sendiri. Backend asli Linux:
gui+webkit tanpa rustc; Windows PE: gui+webview2 tanpa rustc,
loader WebView2 disalin di samping `.exe` juga untuk backend
asli. `webkit` di Windows ditolak mengarah `webview2`,
`webview2` di Linux ditolak mengarah `webkit`, `gui`+`webview2`
ditolak. Backend Rust tetap bawaan/fitur penuh (Linux GTK 158,
Windows Win32 123/158 dengan 35 gagal jelas, WebKit Linux,
WebView2 Windows). Editor yang sama dikompile backend asli
Linux+PE (screenshot Xvfb/Wine 1180x760 dan 1024x640 di
`uji/bukti-tahap3e/`; ukuran awal editor 960x700 menjadi
960x620 agar muat 1024x640) dan kasir Windows dikompile backend
asli PE dan tampil di Wine. Uji: Tahap 3E 23/23, struktur 43/43
(41 berkas pustaka), Hansip 69/69, typeck 94/94, modul 40/40,
gui_native 61, webview2 52/52 (mock COM+Wine tanpa Runtime),
webkit_e2e lulus, cargo test 12/12; contoh `contoh/tahap3e_gui/`
lulus Xvfb dan Wine berhenti sendiri; WebKit lokal
`momot_html`+JS+`asil_js` lulus Xvfb (WebKitGTK 2.52.6 di VM).
Bukti baru VM/Xvfb/Wine; HP ARM64 dan PC Windows,
WebView2 Runtime/situs sungguhan, dan internet sungguhan belum
terbukti. Kompiler sendiri tetap Rust; tahap berikutnya Tahap 4
kompiler ditulis Jowo dan bootstrap identik, belum dikerjakan,
jadi ini bukan lepas Rust total. Rincian:
catatan rilis versi itu.

## Status v0.9.0 (19 Desember 2026) — Tahap 3D layanan

Modul Tahap 3 berikutnya — layanan — sudah pindah. Deklarasi
101 API tetap satu sumber di `pustaka/layanan/utama.jowo`;
logika backend asli ditulis Jowo di `pustaka/layanan/asli.jowo`,
`db_asli.jowo`, `sesi_asli.jowo`, dan `net_asli.jowo`, di atas
pustaka sistem OpenSSL/SQLite/Argon2/libpq Linux dan
BCrypt/Schannel/SQLite DLL Windows. Backend asli Linux
x86_64/aarch64 dan PE Windows bisa memakai `layanan` tanpa
rustc dan tanpa `native/layanan.rs` pada jalur itu; Argon2id
dan PostgreSQL Windows backend asli ditolak jelas. Baseline API
tidak berubah dan backend Rust tetap fitur penuh Linux. Uji
v0.9.0: Tahap 3D 27/27 (1 dilewati sysroot aarch64), layanan
portabel 65/65, PostgreSQL 51/51 dan PostgreSQL 16 sungguhan
pool/migrasi lulus, Hansip 69/69, typeck 94/94, struktur 43/43,
cargo test 12/12; bukti VM/Wine/qemu. HP/PC Windows/internet/
OAuth sungguhan belum terbukti. Modul berikutnya yang belum
pindah saat itu: GUI/WebKit Linux, GUI/WebView2 Windows (pindah
di v0.10.0 Tahap 3E). Kompiler sendiri tetap Rust. Rincian:
catatan rilis versi itu.

## Status v0.8.0 (19 Desember 2026) — Tahap 3C web/HTTP/TCP

Modul Tahap 3 berikutnya — web/HTTP/TCP — sudah pindah.
Deklarasi `_web` 7, `_socket` 9, `_http` 49, `_situs` 13, dan
`_css` 2 kini satu sumber kebenaran di berkas `.jowo` pustaka
(`lawas/jagad_maya.jowo`, `lawas/socket.jowo`, `lawas/http.jowo`,
`web/situs.jowo`, `web/css.jowo`); tabel statis Rust terkait
dihapus. Logika backend asli ditulis Jowo di
`pustaka/web/asli.jowo` (parser HTTP, rute, statis, unggahan,
log, metrik, batas per-IP, putaran server, situs, cache CSS)
dan `pustaka/web/ts_asli.jowo` (`ts_` Node/Bun eksternal), di
atas primitif `web_os_*` runtime tertanam. Backend asli Linux
x86_64/aarch64 dan PE Windows bisa memakai `web` tanpa rustc
dan tanpa `native/web.rs`/`native/dhasar.rs` pada jalur itu.
Baseline API tidak berubah dan backend Rust tetap fitur penuh.
Keterbatasannya: alamat backend asli hanya IPv4/`localhost`
tanpa DNS/IPv6, concurrency putaran peristiwa `poll` satu ulir
(penangan yang memblokir menahan sambungan lain; beda dari
backend Rust satu ulir per sambungan), graceful sinyal hanya
Linux, dan TLS tetap di `layanan`. Contoh
`contoh/tahap3c_web` menguji dirinya sendiri tanpa browser.
Uji v0.8.0: suite Tahap 3C 95/95, backend asli 47/47, backend PE/Wine 47/47, struktur pustaka 43/43, njero 49/49, modul ringkas 30/30, Hansip 69/69, typeck 94/94, modul 40/40, Tahap 3A 14/14, Tahap 3B 14/14, situs 36/36, html/css/js 38/38, produksi server 34/34, web (ts_) lulus, dan cargo test 12/12; beban loopback VM 200 permintaan keep-alive: backend Rust 0,011 detik (sekitar 18.565 permintaan/detik), backend asli 0,147 detik (sekitar 1.364 permintaan/detik) — angka loopback VM bersama, bukan janji internet. Bukti baru
VM/Wine/qemu; HP/PC Windows untuk v0.8.0 belum terbukti. Modul
Tahap 3 berikutnya yang belum pindah: layanan, GUI/WebKit,
GUI/WebView2. Kompiler sendiri tetap Rust. Rincian:
catatan rilis versi itu.

## Status v0.7.0 (19 Desember 2026) — Tahap 3B sistem/proses/media

Modul Tahap 3 berikutnya — sistem/proses/media — sudah pindah.
Deklarasi `proses` 23 API dan `media` 15 API kini satu sumber
kebenaran di berkas `.jowo`; tabel statis Rust untuk keduanya
dihapus. Logika backend asli ditulis Jowo di
`pustaka/sistem/asli.jowo` dan `pustaka/media/asli.jowo`, di atas
primitif OS kecil untuk spawn tanpa shell, pipa, grup proses
Linux/Job Object Windows, dan jalur/lingkungan/isi folder mentah.
Backend asli Linux x86_64/aarch64 dan PE Windows bisa memakai
proses biasa, proses latar 7 API, jalur, lingkungan aman, isi
folder, dan media ffmpeg/ffprobe eksternal tanpa rustc dan tanpa
`native/proses.rs`/`native/media.rs` pada jalur itu. Baseline API
tidak berubah dan backend Rust tetap fitur penuh. Suite
diferensial `uji/tahap3b_e2e.py` membandingkan program yang sama
di kedua backend, termasuk contoh `contoh/tahap3b_sistem_media`
di Wine dan qemu. Bukti baru VM/Wine/qemu; HP/PC Windows dan
ffmpeg Windows sungguhan untuk v0.7.0 belum terbukti. Modul Tahap 3
berikutnya yang belum pindah: web/HTTP/TCP, layanan, GUI/WebKit,
GUI/WebView2. Kompiler sendiri tetap Rust. Rincian:
catatan rilis versi itu.

## Status v0.6.0 (19 Desember 2026) — Tahap 3A data/JSON/tanggal/Unicode

Tahap 3 dimulai sebagai rilis multi-modul, bukan selesai sekaligus.
Modul pertama sesuai urutan rencana — JSON, tanggal, Unicode, dan
data/papan — sudah pindah: deklarasi API terlihat di berkas `.jowo`
pustaka satu sumber kebenaran, logika backend asli ditulis Jowo di
`pustaka/data/asli.jowo` dan `pustaka/sistem/asli.jowo`, dan jalur
backend asli Linux x86_64/aarch64 + PE Windows tidak memakai
`native/data.rs`/`json.rs`/`tanggal.rs`/`unicode.rs`. Baseline API
tidak berubah dan backend Rust tetap fitur penuh. Suite diferensial
`uji/tahap3a_e2e.py` membandingkan program yang sama di kedua
backend, termasuk contoh `contoh/tahap3a_data` di Wine dan qemu.
Bukti baru VM/Wine/qemu; HP/PC Windows untuk v0.6.0 belum terbukti.
Modul Tahap 3 berikutnya yang belum pindah saat itu:
sistem/proses/media, web/HTTP/TCP, layanan, GUI/WebKit,
GUI/WebView2. Kompiler sendiri tetap Rust. Rincian:
catatan rilis versi itu.

## Status v0.5.2 (19 Desember 2026) — perbaikan satuan batas waktu proses

Patch kecil di atas v0.5.1, tanpa mengubah tahap rencana ini.
Runtime backend asli Linux/PE sebelumnya salah membaca
`wates_detik` `sistem.lakokake` sebagai milidetik; sejak v0.5.2
satuannya detik 1..3600 dan batas byte 1024..16 MiB, sama seperti
backend Rust. Program lama `5000` untuk maksud 5 detik harus diubah
menjadi `5`; `5000` kini ditolak `-1`. Bukti baru VM/Wine/qemu;
HP/PC Windows untuk v0.5.2 belum terbukti. Rincian:
catatan rilis versi itu. Tahap 3 tetap belum
dimulai dan kompiler sendiri tetap Rust.

## Status v0.5.1 (19 Desember 2026) — perbaikan FFI DLL Windows

Patch kecil di atas v0.5.0, tanpa perubahan sintaks/API dan tanpa
mengubah tahap rencana ini. Bug runtime v0.5.0 membuat
`LoadLibraryExW` menolak basename DLL pengguna dengan galat 87,
sehingga DLL di samping `.exe` (misalnya `sqlite3.dll` yang
dilaporkan pemilik dari perangkat pengguna) tidak pernah dicari. Di v0.5.1 DLL
pengguna dicari di folder aplikasi + System32 (tanda 2560), DLL
sistem dikenal tetap System32 saja (2048), folder kerja tetap tidak
dicari diam-diam. Bukti Wine dari ekstraksi bersih paket penuh
v0.5.1: regresi backend PE 46/46, uji Windows di Wine lulus
termasuk memuat `sqlite3.dll` di samping `sqlite.exe`, SHA-256 semua
paket OK. **Belum terbukti di perangkat pemilik dan PC Windows
sungguhan untuk v0.5.1**; paket v0.5.0 jangan dipakai lagi untuk FFI
DLL pengguna. Rincian: catatan rilis versi itu.
Tahap 3 (pustaka pindah) tetap belum dimulai, kompiler sendiri tetap
Rust, dan `layanan` tetap belum didukung di Windows/backend asli.

## Status v0.5.0 (19 Desember 2026) — Backend PE Windows

Sesudah v0.4.0, pemilik mencoba mengompile di Windows dan masih
diminta Rust, lalu memutuskan backend asli Windows PE dimajukan
sebelum Tahap 3. Hasilnya **Jowo v0.5.0 Backend PE**
(catatan rilis versi itu): `--backend=asli` target
`x86_64-pc-windows-gnu` menulis PE32+ `.exe` sendiri tanpa
rustc/cc/as/ld/link, cross dari Linux maupun oleh `jowo.exe` di
Windows/Wine; subset inti + FFI DLL + subset gui Win32,
editor Windows Kompile/Lakokake tanpa rustc. `layanan`/`webkit`/
`webview2`/gui lengkap belum pindah dan ditolak jelas; backend
rust tetap bawaan semua fitur; kompiler sendiri masih Rust.
Bukti Wine (`uji/backend_pe_e2e.py`); PC/HP belum
terbukti. Tahap 3 (pustaka pindah) belum dimulai.

## Status v0.4.0 (19 Desember 2026) — Tahap 2A

Sesudah v0.3.0 Tahap 1A, pemilik memilih lanjut Tahap 2 (runtime dan
FFI) sebelum hasil uji HP v0.3.0 dilaporkan. Hasilnya **Jowo v0.4.0
Tahap 2A** (catatan rilis versi itu, `ABI-BACKEND-ASLI.md`) — sebagian
Tahap 2, **bukan Tahap 2 penuh**:

- **FFI C-ABI pengguna jalan di backend asli Linux**: deklarasi
  `njero "soname":` (DT_NEEDED) dan `njero dinamis "soname":`
  (dlopen panggilan pertama), tipe skalar/`penunjuk`/`tulisan_c`/
  silihan terbatas, variadic khusus `g_`/`gtk_`/`gdk_`/`glib_`,
  Hansip soname/simbol/denylist (pagar, bukan sandbox), builtin
  `ffi_*`/`penunjuk_*`, dan callback cekelan dengan konteks
  tombstone permanen + pembatalan tervalidasi. Backend rust tetap
  bawaan dan menolak FFI jelas; pada v0.4.0 Windows backend
  asli/layanan/FFI masih ditolak jelas (backend PE Windows baru
  datang di v0.5.0, `layanan` Windows tetap belum).
- **ELF dinamis ditulis sendiri** tanpa rustc/cc/as/ld (ET_EXEC
  non-PIE, PT_INTERP glibc, PT_DYNAMIC, DT_NEEDED, DT_HASH SysV,
  GLOB_DAT ke GOT tanpa PLT, W^X, deterministik; belum
  PLT/BIND_NOW/RELRO/`__libc_start_main`/DT_DEBUG, halaman 4K, musl
  murni tidak menemukan interpreter). Program statis Tahap 1 tetap
  tanpa INTERP.
- **Sebagian runtime pindah**: Unicode `aksara_*` terbatas,
  tanggal/wektu ISO8601/TZif, socket TCP IPv4 literal/localhost,
  proses `lakokake` tanpa shell, `isi_wadhah` getdents,
  `dalan_*` sebagian tekstual; allocator size-class bins. Belum
  pindah: `gui` penuh (contoh GTK FFI langsung libgtk-3),
  `webkit`, `webview2`, `layanan`, bebarengan, server HTTP,
  JSON/papan, media, proses latar.
- **Bukti**: `uji/ffi_e2e.py` 21/21 dan regresi 7 suite di VM
  x86_64 (libc, libm, SQLite dinamis bind berparameter, dlopen,
  Hansip denylist, GTK callback Xvfb, RSS stabil, PATH jebakan
  toolchain); contoh `ffi_libc`/`ffi_sqlite`/`ffi_gtk`/
  `runtime_asli` jalan x86_64. Aarch64 `ffi_libc`/`ffi_sqlite`
  jalan di qemu-aarch64 sysroot glibc ARM; variadic/GTK aarch64
  belum dibuktikan dan berisiko.
  HP/PC Windows belum terbukti, termasuk gerbang HP v0.3.0 yang
  masih terbuka.
- **Sisa Tahap 2**: buktikan aarch64 di HP, variadic/GTK aarch64, thread asing/destroy-notify callback, `ffi_errno`,
  tipe tak bertanda/struct, pengerasan ELF dinamis, runtime yang
  belum pindah di atas. Lalu Tahap 3 pustaka per modul, Tahap 4
  kompiler Jowo + bootstrap identik, Tahap 5 paritas
  GUI/web/data/Windows, Tahap 6 optimasi/keamanan — urutan dan
  gerbang di bawah tidak berubah. Kompiler sendiri masih Rust.

## Status v0.3.0 (18 Desember 2026) — Tahap 1A

Sesudah v0.2.0 (dan patch Windows v0.2.1/v0.2.2), pemilik memilih
mulai Tahap 1 dengan API kriptografi/WebSocket/OAuth2 disiapkan
portabel. Hasilnya rilis **Jowo v0.3.0 Tahap 1A**
(catatan rilis versi itu):

- **Tahap 0 selesai**: pilihan `--backend=rust|asli` eksplisit
  (rust tetap bawaan), dokumen ABI/representasi nilai
  `ABI-BACKEND-ASLI.md`, korpus diferensial
  `uji/backend_asli_e2e.py`, dan backend asli menolak API yang belum
  pindah secara jelas tanpa jatuh diam-diam ke `rustc`.
- **Tahap 1 sebagian besar jalan di VM**: backend asli menulis
  ELF64 Linux x86_64/aarch64 sendiri (W^X, deterministik, hanya
  syscall) untuk subset inti penuh bahasa (pecahan, wangun,
  pamilih/cocogake, asil/mbokmenawa, peta, generik monomorf,
  cekelan, modul, jembar, silihan, overflow/galap runtime
  diperiksa, builtin inti berkas/bita), tanpa memanggil
  rustc/cc/as/ld, dibuktikan korpus diferensial x86_64 native +
  aarch64 qemu dengan PATH jebakan. Runtime-nya ditulis subset
  Jowo sendiri. Model memori yang dipilih: refcount + copy-on-write
  (bukan arena murni, bukan GC); siklus bocor, tidak pernah
  penunjuk menggantung — keputusan ini dicatat di
  `ABI-BACKEND-ASLI.md` dan menyimpang dari rekomendasi awal
  kepemilikan/drop deterministik di bawah.
- **Gerbang Tahap 1 yang masih terbuka**: binari aarch64 backend
  asli **belum dibuktikan di HP Redmi A5 sungguhan** (baru qemu di
  VM). Skrip satu perintah `uji-backend-asli-jowo-0.3.0.sh`
  disiapkan untuk gerbang itu. Selama belum lulus di HP, klaimnya
  tetap "Tahap 1A terbukti VM", bukan Tahap 1 tuntas.
- **API layanan portabel disiapkan** di modul `layanan` yang sama
  (kripto, WebSocket klien/biner, klien HTTP aman, OAuth2 tanpa
  JWT; `LAYANAN-KRIPTO-WEBSOCKET-OAUTH2.md`), tetapi backend-nya
  masih Linux native OpenSSL/libargon2 lewat runtime Rust dan
  Windows belum didukung — ini persiapan bentuk API yang tidak
  mengikat Rust, bukan pemindahan pustaka Tahap 3.
- Yang **belum** berubah: kompiler Jowo sendiri masih Rust,
  backend rust bawaan dan satu-satunya untuk gui/webkit/webview2/
  layanan/web/data/media/bebarengan, belum ada FFI C-ABI umum
  (Tahap 2), belum self-hosting/bootstrap (Tahap 4), dan pada v0.3.0 Windows
  belum punya backend asli maupun layanan (backend PE datang di
  v0.5.0; layanan Windows tetap belum). Sisa jalan persis tahap-tahap
  di bawah; urutan dan gerbangnya tidak berubah oleh v0.3.0.

## Keadaan v0.2.0 (baseline sebelum Tahap 1A)

Alur kompile sekarang:

```text
berkas .jowo
  -> lexer, parser, modul, pemeriksa jinising, Hansip
  -> codegen menghasilkan satu berkas Rust
  -> runtime native/*.rs yang dipakai disisipkan
  -> rustc -O -C strip=symbols
  -> binari mesin
```

Ukuran source yang diaudit dari v0.1.5:

| Bagian | Berkas | Baris |
|---|---:|---:|
| Kompiler `src/*.rs` | 17 | 21.806 |
| Runtime `native/*.rs` | 15 | 31.998 |
| `build.rs` | 1 | 17 |
| Total Rust | 33 | sekitar 53.821 |
| Pustaka `pustaka/**/*.jowo` | 27 | 2.114 |
| Contoh `contoh/**/*.jowo` | 55 | 6.533 |
| Kompiler self-hosting lama `jawa.jawa` | 1 | 4.508 |

Kabar baiknya, `Cargo.toml` mempunyai **nol dependensi crate**.
Ketergantungan Rust adalah `rustc`, pustaka standar Rust, dan source
Rust proyek sendiri. Tidak ada crate eksternal yang harus dicari
penggantinya.

Bagian frontend—lexer, parser, resolver modul, pemeriksa jinising,
Hansip, Rapikake, dan Peling—sudah berjalan tanpa memanggil `rustc`;
`jowo hansip` membuktikannya. Yang masih mengikat Jowo ke Rust adalah:

1. `src/codegen.rs`, yang memetakan semantik Jowo ke semantik Rust:
   kepemilikan dan drop, `String`/`Vec`/`HashMap`, `Option`/`Result`,
   generik dan trait, cekelan, async, overflow `utuh` yang diperiksa,
   dan panic.
2. Runtime `native/*.rs`, terutama GUI Linux/Windows, WebKitGTK,
   WebView2, HTTP/TCP, layanan, proses, data, dan media. Runtime ini
   memakai banyak `String`, `Vec`, `Mutex`, berkas, thread, socket, dan
   `catch_unwind` dari pustaka standar Rust.
3. Penautan dan format binari, yang sekarang diserahkan kepada `rustc`
   dan linker target.
4. Cache CLI langsung dan REPL, yang identitasnya ikut mengunci keluaran
   `rustc -vV`; kompile pertama program pun membutuhkan `rustc`.

Pustaka `.jowo` yang sekarang ada belum berarti seluruh pustaka sudah
ditulis Jowo. Logika web HTML/CSS/JavaScript/situs dan tiga komponen
GUI memang `.jowo`; sebagian besar badan GUI, WebKit, WebView2, web,
layanan, data, sistem, media, JSON, tanggal, dan Unicode masih native
Rust di balik deklarasi API.

## Tiga arti "lepas Rust"

Tiga hal ini tidak boleh dicampur.

### 1. Lepas `rustc` saat pengguna mengompile

Pengguna dapat mengompile `.jowo` menjadi binari tanpa memasang Rust.
Ini hasil yang paling terasa, terutama di HP. Pada tahap ini source
kompiler pengembang masih boleh Rust, asal backend Jowo sendiri
menghasilkan binari langsung dan tidak memanggil `rustc`, compiler C,
assembler, atau linker eksternal untuk jalur yang dinyatakan didukung.

### 2. Lepas source Rust dari proyek

Kompiler dan runtime ditulis Jowo, lalu bootstrap membuktikan kompiler
Jowo dapat mengompile dirinya sendiri dengan hasil stage2 dan stage3
identik setiap byte. Sesudah gerbang ini lulus, source Rust boleh
diarsipkan dari pohon rilis. Ini self-hosting penuh dan tidak harus
menunggu seluruh GUI/web/data selesai sebelum dimulai, tetapi juga
tidak boleh diklaim hanya karena subset inti bisa bootstrap.

### 3. Tetap memakai pustaka sistem C

GTK, WebKitGTK, OpenSSL, SQLite, Argon2, libpq, Win32, dan WebView2
bukan ketergantungan Rust. Jowo tidak perlu menulis ulang semuanya.
Yang harus dibangun adalah FFI C-ABI yang aman, callback dari C ke
Jowo, dan penautan dinamis ELF/PE atau `dlopen`/`dlsym` yang benar.

Program inti Linux dapat tetap statis dan hanya memakai syscall.
Program GUI, HTTPS, SQLite, atau PostgreSQL memang akan tetap dinamis
ke glibc dan pustaka sistemnya, sama seperti sekarang. Itu bukan gagal
lepas Rust.

## Aset self-hosting lama

Proyek lama `~/workspace/jawa/` adalah bukti penting, bukan jalan
pintas.

Kompiler lama satu berkas `jawa.jawa` berukuran 4.508 baris. Sesudah
bootstrap sekali memakai kompiler lama yang memanggil Rust, ia dapat
mengompile dirinya menjadi ELF64 Linux x86_64 dan aarch64 langsung,
tanpa `rustc`, Cargo, compiler C, assembler, linker, atau libc.

Bukti VM 12 Desember 2026:

- x86_64: 34/34, stage2 = stage3 = stage4, 162.135 byte.
- aarch64 di qemu: 33/33, arm1 = arm2 = arm3, 349.383 byte.
- Berjalan dengan lingkungan kosong dan tidak memanggil program lain.
- HP ARM64 sungguhan belum membuktikan kompiler lama ini.

Batasnya tegas:

- Hanya subset Jawa Inti lama, dengan kata kunci pra-rename.
- Menolak antara lain `wangun`, `pamilih`/`cocogake`,
  `asil`/`mbokmenawa`, `peta`, `pecahan`, pinjam, modul `nganggo`,
  akses titik, HTTP, GUI, WebKit, SQLite, dan pustaka besar.
- Satu berkas per program dan Linux saja.
- Heap arena `mmap` bump 512 MiB tanpa `free` atau GC.
- ELF satu segmen RWX, alamat tetap, tanpa PIE/ASLR dan tanpa W^X.
- Alias `dhaptar` dapat basi bila penambahan memindahkan alokasi.
- Overflow `utuh` membungkus diam-diam.
- Nama lokal unik per deklarasi; tidak ada shadowing.

Nilai asetnya adalah emitter instruksi x86_64/aarch64, penulis ELF,
struktur AST, dan pola bootstrap stage identik yang sudah pernah
bekerja. Itu fondasi backend, bukan fondasi bahasa dan pustaka Jowo
modern.

## Keputusan yang harus dibekukan sebelum backend besar

### Representasi nilai

Layout tetap harus ditulis dan diuji untuk:

- `utuh` sebagai i64 dan `pecahan` sebagai f64;
- `kabeneran`;
- `tulisan` Unicode dengan panjang dan kapasitas;
- `dhaptar`, `peta`, `wangun`, `pamilih`, `asil`, dan `mbokmenawa`;
- cekelan dan lingkungan tangkapannya;
- handle bersama seperti socket, widget, proses, dan callback;
- nilai generik sesudah monomorfisasi.

### Model memori

Rekomendasi: kepemilikan dan drop deterministik mengikuti Hansip,
bukan arena bump lama. Arena lama tidak cukup untuk server, editor,
atau GUI yang berjalan lama.

Refcount hanya dipakai untuk handle yang memang bersama. Siklus
kepemilikan harus ditolak Hansip, diputus eksplisit, atau dibuktikan
tidak dapat terbentuk pada API yang bersangkutan. Tidak ada GC penuh
pada rencana awal.

### IR dan ABI

Mulai dengan IR bertipe sederhana, boleh berbasis tumpukan seperti
backend lama. Alokasi register dan optimasi datang sesudah semantik
benar.

Batas berikut harus terpisah jelas:

- ABI internal Jowo;
- C-ABI untuk `njero`;
- konversi `tulisan` ke dan dari string C;
- kepemilikan penunjuk yang melewati FFI;
- trampolin callback C ke Jowo;
- pembatalan dan pembersihan callback;
- galat runtime untuk overflow, bagi nol, indeks, dan alokasi gagal.

Pesan galat runtime tetap bahasa Jawa dan kode keluarnya terdefinisi.
Backend baru tidak boleh bergantung pada panic Rust atau `catch_unwind`
untuk handler HTTP dan callback GUI.

## Tahap dan gerbang terukur

### Tahap 0 — Kontrak dan baseline (selesai di v0.3.0)

Pekerjaan:

- Tambahkan pilihan backend eksplisit, misalnya
  `--backend=rust|asli`; backend Rust tetap bawaan selama masa pindah.
- Tulis dokumen ABI/IR dan representasi nilai.
- Buat korpus diferensial: program yang sama dikompile backend Rust dan
  backend asli, lalu keluaran, berkas hasil, dan kode keluar dibandingkan.
- Daftarkan contoh CLI serta suite fondasi, ownership/Hansip, jinising,
  modul, generik, cekelan, dan galat runtime sebagai korpus wajib.

Gerbang:

- Dokumen ABI/IR selesai dan dapat diuji.
- Korpus inti terdaftar dengan hasil yang diharapkan.
- Backend asli menolak API yang belum pindah secara jelas; tidak ada
  jalan diam-diam kembali ke `rustc` sambil mengaku native.

### Tahap 1 — Backend inti tanpa `rustc` (Tahap 1A v0.3.0; gerbang HP terbuka)

Target pertama Linux x86_64 dan aarch64 untuk bahasa inti penuh tanpa
pustaka besar:

- `pecahan`, `wangun`, `pamilih`/`cocogake`, `asil`/`mbokmenawa`/`?`;
- `peta`, generik monomorf, cekelan, modul, dan `jembar`;
- overflow dan galat runtime yang diperiksa;
- ELF ditulis sendiri dengan W^X;
- keluaran deterministik.

Gerbang:

- Korpus Tahap 0 lulus 100% di x86_64 dan aarch64.
- Program berjalan dengan lingkungan kosong dan tanpa PATH.
- Bukti proses menunjukkan tidak ada eksekusi `rustc`, compiler C,
  assembler, atau linker eksternal.
- Kompile dua kali menghasilkan byte identik.
- Binari aarch64 dibuktikan di HP Redmi A5, bukan hanya qemu.
- API pustaka yang belum pindah ditolak jelas.

Tahap ini adalah **lepas `rustc` untuk subset inti**, belum lepas
seluruh Rust.

### Tahap 2 — Runtime Jowo dan FFI C-ABI (Tahap 2A v0.4.0; sisa di status di atas)

Pekerjaan:

- Runtime berkas, tulisan Unicode, `dhaptar`/`peta`, waktu, proses, dan
  socket TCP ditulis Jowo di atas syscall.
- Penautan dinamis ELF, `dlopen`/`dlsym`, dan callback C ke Jowo.
- Kepemilikan handle dan pembersihan callback diuji.

Gerbang:

- Program contoh memanggil libc dan satu pustaka C nyata, misalnya
  SQLite, lewat deklarasi `njero`.
- Loop alokasi/drop panjang mempunyai RSS stabil; tidak ada pertumbuhan
  arena tanpa batas seperti backend lama.
- Callback GUI sederhana, misalnya hello-world GTK, jalan.
- Galat FFI dan callback yang dibatalkan tidak meninggalkan penunjuk
  basi.

### Tahap 3 — Pustaka pindah satu per satu (selesai di v0.10.0)

Tahap ini selesai: 3A data/JSON/tanggal/Unicode (v0.6.0), 3B
sistem/proses/media (v0.7.0), 3C web/HTTP/TCP (v0.8.0), 3D
layanan (v0.9.0), dan 3E GUI/WebKit/WebView2 (v0.10.0) semua
sudah pindah ke logika backend asli Jowo di atas pustaka
sistem. Urutan yang disarankan waktu itu:

1. JSON, tanggal, Unicode, dan data.
2. Sistem, proses, dan media.
3. Web dan HTTP/TCP.
4. Layanan: OpenSSL, SQLite, Argon2, dan libpq.
5. GUI dan WebKitGTK di Linux.
6. GUI dan WebView2 di Windows, termasuk penulis PE dan import table.
   (Penulis PE/import table sudah dimajukan dan selesai untuk subset
   di v0.5.0; paritas GUI/WebView2 backend asli selesai di
   v0.10.0 Tahap 3E.)

Deklarasi yang sudah ada menjadi daftar kerja: GUI 158, WebKit 62,
WebView2 20, layanan 101, ditambah tabel API data/media/web/layanan/proses/JSON/
tanggal/Unicode/socket/HTTP/situs/CSS. Sebagian besar deklarasi FFI
dapat menjadi deklarasi `njero`; logika runtime-nya yang ditulis ulang.

Gerbang setiap modul:

- Baseline API tidak berubah kecuali rename yang disetujui.
- Suite e2e modul lulus di backend asli.
- Berkas `native/<modul>.rs` tidak lagi dipakai jalur backend asli.
- Modul yang belum pindah tetap jalan lewat backend Rust, sehingga
  tidak ada rilis yang kehilangan fitur demi migrasi backend.

Resource Windows yang sekarang ditulis sendiri sebagai obyek COFF dapat
dipakai ulang untuk penulis PE. Target Windows tetap
`x86_64-pc-windows-gnu` pada rencana awal; MSVC dan ARM64 Windows tidak
dijanjikan.

### Tahap 4 — Kompiler ditulis Jowo dan bootstrap identik

Port bertahap, dipecah 4A–4D:

- **4A — front-end (selesai di v0.11.0):** lexer, parser, pemuat
  modul, diagnostik/Bosok, registry API `njero`, dan validasi
  FFI ditulis Jowo di `kompiler/*.jowo` (4.317 baris) menjadi
  binari pendamping `jowo-ngarep`, dikompile kompiler v0.10.0
  backend asli tanpa `rustc`. Terverifikasi awal Linux x86_64
  VM (halo, editor, impor `gui`, berkas pustaka terbesar);
  HP/PC Windows belum.
- **4B — Hansip/typeck (selesai di v0.12.0):** resolver
  nama/impor + registry/validasi (`kompiler/jinising.jowo`),
  type checker (`kompiler/priksa.jowo`), dan Hansip
  ownership/pinjam + peling bocor (`kompiler/hansip.jowo`)
  ditulis Jowo, baru 12.898 baris; `jowo-ngarep priksa` bawaan
  pemeriksaan penuh hanya menerima yang diterima `jowo hansip`
  Rust, `--sintaks` front-end saja. Suite diferensial 771/771
  di VM; Wine/qemu tidak ada di VM saat ini sehingga
  verifikasi PE/Wine dan aarch64/qemu tidak bisa diulang
  seperti v0.11.0; HP/PC Windows belum.
- **4C — backend asli ELF/PE ditulis Jowo (selesai di
  v0.13.0):** penurunan IR, emitter x86_64/aarch64, penulis
  ELF64/PE32+, runtime, FFI/callback pindah ke Jowo
  (`kompiler/backend.jowo`, `mesin.jowo`, `ir.jowo`,
  `runtime.jowo`, baru 9.979 baris); `jowo-ngarep kompile`
  diferensial perilakunya lawan backend asli Rust, dan
  bootstrap gen2=gen3 byte-identik terbukti di VM Linux x86_64.
- **4D — CLI/editor/alat + keputusan backend Rust (selesai di
  v0.14.0):** CLI, REPL, proyek, `rapikake`, `peling`, ikon,
  editor, dan alat ditulis Jowo; backend asli jadi bawaan;
  codegen Rust tidak diporting dan dipertahankan sadar sebagai
  mode kompatibilitas `jowo-rust`; bootstrap gen2=gen3
  byte-identik binari utama terbukti di VM Linux x86_64.

Tahap 4A–4D selesai: jalur utama lepas Rust/rustc. Sisa Rust
persisnya mode kompatibilitas `--backend=rust` lewat
`jowo-rust`; bootstrap aarch64/Windows/HP belum terbukti.

Bootstrap:

```text
gen1 = backend asli Rust mengompile source kompiler Jowo
gen2 = gen1 mengompile source kompiler Jowo
gen3 = gen2 mengompile source kompiler Jowo
```

Gerbang:

- Gen2 dan gen3 identik setiap byte di x86_64 — **terbukti
  v0.13.0 (`jowo-ngarep`) dan v0.14.0 (binari utama) di VM**;
  aarch64 dan Windows belum terbukti.
- Tidak ada timestamp, urutan hash acak, atau dalan mesin yang masuk
  ke binari.
- Gen2 lulus suite uji yang sama dengan kompiler sebelumnya.
- Bootstrap diulang di HP ARM64.
- Sesudah gerbang platform lain dan keputusan 4D, source Rust
  boleh diarsipkan dari pohon rilis.

Inilah titik **lepas source Rust**, bukan sebelumnya.

### Tahap 5 — Paritas GUI, web, data, dan Windows

Pekerjaan:

- Editor `.jowo` yang sama dikompile backend asli di Linux dan Windows.
  (Sudah terbukti di Xvfb/Wine sejak v0.10.0 Tahap 3E; bukti
  HP/PC Windows tetap gerbang di bawah.)
- Kasir dan contoh produksi jalan di backend asli. (Kasir
  Windows backend asli PE sudah tampil di Wine sejak v0.10.0;
  bukti PC belum.)
- GUI Linux/Windows, WebKit/WebView2, web, layanan, SQLite, dan
  PostgreSQL mencapai paritas yang dinyatakan.

Gerbang:

- Suite editor, GUI, web, layanan, dan PostgreSQL yang ada lulus.
- Bukti HP dan PC Windows dinyatakan apa adanya; Wine dan
  qemu tidak disebut bukti perangkat sungguhan.
- Batas API yang belum didukung tetap gagal jelas sebelum atau saat
  jalan, sesuai kontraknya.

### Tahap 6 — Optimasi dan keamanan

Pekerjaan:

- Alokasi register, inlining, dan dead-code elimination.
- DCE modul, termasuk masalah `nganggo gui` yang sekarang menautkan
  GTK walau hanya membaca tetepan.
- PIE/ASLR, RELRO, dan pengerasan ELF/PE.
- Fuzzing kompiler dan backend dengan korpus yang ada.
- Benchmark jujur melawan `rustc -O`.

Target awal harus dinyatakan sebelum benchmark, misalnya waktu jalan
dalam kisaran 2–3 kali backend Rust dan ukuran binari sebanding. Itu
target pengukuran, bukan klaim menyamai LLVM.

Hansip tetap gerbang sebelum backend apa pun.

## Yang sengaja tidak dikerjakan

- Menulis ulang GTK, WebKitGTK, OpenSSL, SQLite, Argon2, libpq, Win32,
  atau WebView2.
- Mendukung MSVC atau ARM64 Windows pada tahap awal.
- GC penuh, kecuali keputusan Tahap 0 berubah berdasarkan bukti.
- Menghapus backend Rust sebelum backend asli mencapai paritas modul
  yang bersangkutan.
- Mengklaim v0.2.0 sudah lepas Rust.

## Risiko terbesar

Risiko terbesar bukan menulis instruksi mesin. Emitter lama sudah
membuktikan bagian itu mungkin. Risiko terbesar adalah mereplikasi
semantik yang sekarang diam-diam disediakan Rust:

- drop dan pembersihan saat galat;
- alias dan umur `dhaptar`/`peta`/`tulisan`;
- cekelan dan callback yang hidup lebih lama dari pemanggil;
- generik, trait, dan async;
- thread, socket, dan handler yang gagal di tengah jalan;
- FFI GUI/WebKit/WebView2 dengan kepemilikan penunjuk yang rumit;
- determinisme bootstrap di dua arsitektur.

Karena itu backend asli harus masuk sebagai pilihan opt-in, diuji
diferensial melawan backend Rust, dan mengambil alih modul satu per
satu. Backend Rust adalah jaring pengaman selama migrasi, bukan musuh
yang harus dibuang dalam satu rilis.

## Kesimpulan

Jowo bisa lepas dari Rust karena:

- tidak ada dependensi crate eksternal;
- frontend dan Hansip sudah mandiri dari `rustc`;
- FFI sistem sudah C-ABI tulisan tangan;
- emitter ELF x86_64/aarch64 dan bootstrap subset inti pernah bekerja;
- pustaka sistem C boleh tetap dipakai.

Sampai v0.13.0, yang sudah terbukti adalah lepas `rustc` saat
mengompile **subset inti + seluruh modul pustaka Tahap 3** di
Linux dan Windows (backend asli opt-in: data/JSON/tanggal/
Unicode 3A, sistem/proses/media 3B, web/HTTP/TCP 3C, layanan
3D, GUI/WebKit/WebView2 3E, FFI, penulis ELF/PE sendiri; bukti
VM/Xvfb/Wine/qemu), ditambah **front-end + Hansip/typeck +
backend asli kompiler ditulis Jowo** (Tahap 4A v0.11.0, 4B
v0.12.0, 4C v0.13.0, `jowo-ngarep kompile`, `kompiler/*.jowo`
14 berkas 27.243 baris, diferensial perilaku lawan backend
Rust, bootstrap gen2=gen3 byte-identik di VM Linux x86_64).
**Tahap 3 pustaka selesai; Tahap 4 baru 4A–4C.** Jowo belum
lepas dari Rust sepenuhnya karena kompiler utamanya masih Rust
dan bawaan/jaring pengaman (codegen Rust, CLI/REPL/proyek/
`rapikake`/`peling`/ikon/editor/alat), backend Rust tetap
bawaan/fitur penuh, dan bootstrap platform lain belum. Jalan
yang aman tetap: CLI/REPL/proyek/`rapikake`/`peling`/ikon/
editor/alat + keputusan akhir backend Rust (4D), paritas
(Tahap 5), dan optimasi/keamanan (Tahap 6). Itu pekerjaan
multi-rilis, dan setiap tahap harus membuktikan gerbangnya —
termasuk bukti HP/PC Windows sungguhan, WebView2
Runtime/situs sungguhan, dan internet sungguhan yang sampai
v0.13.0 belum dilaporkan — sebelum klaimnya naik.

---

## Penutup v0.34.0 (berlabel: rencana ini selesai, isinya riwayat)

Dokumen di atas adalah riwayat rencana sampai tahap-tahap
lama; jangan dipakai sebagai petunjuk aktif. Keadaan yang
berlaku sejak **Jowo v0.34.0 — lepas Rust 100%**:

- Backend asli satu-satunya backend; tanpa flag pun ia yang
  jalan dan `--backend=asli` tetap diterima.
- `--backend=rust`, `--rust`, dan `backend = rust` di
  `jowo.proyek` adalah galat migrasi jelas (hapus flag/baris
  itu), bukan mode kompatibilitas lagi.
- Paket, source, dan build pengguna tidak memuat
  `jowo-rust`, rustc, Cargo, atau berkas `.rs`. Source
  v0.34.0 tanpa `.rs`, jadi `ekspansi.rs`/`manifest.rs`
  tidak lagi wajib (tidak ada source Rust yang dikirim).
- `dinamis` disamakan ke backend asli. Ulir sungguhan
  dihapus berlabel migrasi ke async inti
  `bebarengan`/`ngenteni`. Target hanya Linux x86_64,
  Linux aarch64, dan Windows x86_64 (PE); target lain
  ditolak jelas.
- Arsip oracle Rust lama disimpan terpisah di luar paket
  untuk riwayat/diferensial, bukan prasyarat memasang,
  mengompile, atau menjalankan Jowo.
- Batas bukti tetap apa adanya: bootstrap/bukti VM/qemu/Wine
  bukan bukti HP/PC Windows/internet publik sampai ada
  laporan uji nyata.
