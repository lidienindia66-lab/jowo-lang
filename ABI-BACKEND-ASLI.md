# Backend Asli Jowo — ABI dan riwayat tahapnya

> Catatan versi: dokumen ini mengikuti Jowo v0.38.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


> Penjelasan dokumen ini memakai bahasa Indonesia. Sintaks, kata
> kunci, nama API, pesan Hansip, dan contoh kode Jowo tetap seperti
> aslinya.

## Ringkasan untuk pemula

Sejak v0.34.0 Jowo punya satu jalur mengubah berkas `.jowo`
menjadi program: **backend asli**. Kompiler Jowo (ditulis
dengan Jowo) menulis sendiri berkas program Linux (ELF
x86_64/aarch64) atau Windows (PE32+ x86_64 `.exe`) tanpa
memanggil `rustc`, compiler C, assembler, atau linker
eksternal. Tanpa flag pun backend ini yang jalan;
`--backend=asli` tetap diterima. Flag lama
`--backend=rust`/`--rust` dan `backend = rust` adalah galat
migrasi; paket/source tidak memuat `jowo-rust`, Cargo, atau
berkas `.rs`. `dinamis` jalan di backend asli; ulir sungguhan
dihapus berlabel migrasi async inti. Target hanya tiga di
atas; target lain ditolak jelas.

- GTK/Win32/WebKitGTK/WebView2 COM tetap pustaka sistem; mesin
  browser tidak dibuat sendiri, TLS tidak dilemahkan, tidak
  ada MITM/CA khusus.
- FFI (memanggil pustaka C/DLL) adalah pagar pengaman, **bukan
  sandbox**: pustaka yang dipanggil berjalan dengan hak proses
  yang sama. Panggilan FFI/penunjuk wajib di dalam `bebaya:`.

Riwayat singkatnya (keadaan versi lama, bukan petunjuk
v0.34.0):

- **Tahap 1 (v0.3.0):** backend asli lepas `rustc` untuk subset inti
  Linux.
- **Tahap 2A (v0.4.0, 19 Desember 2026):** menambah FFI pengguna, ELF
  dinamis, callback, dan sebagian runtime baru. Ini bukan Tahap 2
  penuh.
- **Backend PE (v0.5.0, 19 Desember 2026):** menambah target Windows
  x86_64 PE32+ yang ditulis sendiri (import, relokasi, ASLR, NX,
  resource, unwind), FFI DLL, dan subset GUI Win32.
- **v0.5.1 (19 Desember 2026):** patch kecil di atas v0.5.0 yang
  memperbaiki pemuatan DLL pengguna di samping `.exe` (lihat
  [Backend PE Windows](#backend-pe-windows-v050--v051)). Tidak ada
  perubahan sintaks atau API. Paket v0.5.0 jangan dipakai lagi untuk
  FFI DLL pengguna di Windows.
- **v0.5.2 (19 Desember 2026):** patch kecil di atas v0.5.1 yang
  menyamakan satuan batas waktu `sistem.lakokake` runtime backend
  asli Linux/PE ke kontrak publik detik (`wates_detik` 1..3600,
  `wates_bita` 1024..16 MiB). Sebelumnya runtime asli salah
  membacanya sebagai milidetik. Program lama `5000` untuk maksud
  5 detik harus menjadi `5`; `5000` kini ditolak `-1`.
- **v0.6.0 Tahap 3A (19 Desember 2026):** modul pustaka pertama
  pindah per modul — JSON, tanggal, Unicode, dan data/papan.
  Deklarasi API terlihat di berkas `.jowo` pustaka dan logika
  backend asli ditulis Jowo di `pustaka/data/asli.jowo` +
  `pustaka/sistem/asli.jowo`, dimuat kompiler hanya bila extension
  atau tipe terkait dipakai. Jalur backend asli tidak memakai
  `native/data.rs`/`json.rs`/`tanggal.rs`/`unicode.rs`; backend
  Rust tetap memakai runtime native itu dengan perilaku lama.
  Modul berikutnya yang belum pindah saat itu: sistem/proses/media,
  web/HTTP/TCP, layanan, GUI/WebKit, GUI/WebView2.
- **v0.8.0 Tahap 3C (19 Desember 2026):** web/HTTP/TCP pindah.
  Deklarasi `_web` 7 (`pustaka/lawas/jagad_maya.jowo`), `_socket`
  9 (`pustaka/lawas/socket.jowo`), `_http` 49
  (`pustaka/lawas/http.jowo`), `_situs` 13
  (`pustaka/web/situs.jowo`), dan `_css` 2 (`pustaka/web/css.jowo`)
  menjadi satu sumber kebenaran; tabel statis Rust terkait
  dihapus. Logika backend asli ditulis Jowo di
  `pustaka/web/asli.jowo` (parser HTTP, rute, statis, unggahan,
  log, metrik, batas per-IP, putaran server, situs, cache CSS)
  dan `pustaka/web/ts_asli.jowo` (`ts_` Node/Bun eksternal), di
  atas primitif `web_os_*` runtime tertanam (soket
  listen/accept/connect/read/write/close/shutdown, `poll`,
  alamat peer/lokal, nonblok, timeout, signalfd SIGINT/SIGTERM
  Linux, acak, buka browser). Jalur backend asli Linux
  x86_64/aarch64 dan PE Windows tidak memakai `native/web.rs`/
  `native/dhasar.rs`; backend Rust lama (riwayat ≤v0.33.0) dulu fitur penuh dan API
  publik/shim lama tidak berubah. Concurrency backend asli
  putaran peristiwa `poll` satu ulir — pangolah yang memblokir
  menahan sambungan lain — beda dari backend Rust satu ulir per
  sambungan dan tidak diklaim setara; batas sambungan 1..512
  bawaan 64 tetap. Alamat backend asli hanya IPv4/`localhost`
  tanpa DNS/IPv6 (backend Rust menerima hostname/IPv6);
  graceful SIGTERM/SIGINT hanya Linux, Windows Ctrl+C mematikan
  proses. Modul berikutnya yang belum pindah: layanan,
  GUI/WebKit, GUI/WebView2. Kompiler Jowo sendiri tetap Rust.
- **v0.9.0 Tahap 3D (19 Desember 2026):** layanan pindah.
  Deklarasi 101 API tetap satu sumber di
  `pustaka/layanan/utama.jowo`; logika backend asli ditulis Jowo
  di `pustaka/layanan/asli.jowo` (kripto/encoding),
  `db_asli.jowo` (SQLite/Argon2id/PostgreSQL), `sesi_asli.jowo`
  (multipart/sesi/CSRF/WebSocket), dan `net_asli.jowo`
  (TLS/HTTPS/klien HTTP aman/OAuth2), dimuat kompiler hanya bila
  `layanan` atau tipe `panyimpen` dipakai. Intrinsik internal
  `__asli_timbali_c` memanggil fungsi C dari alamat pustaka
  sistem yang dimuat dinamis (OpenSSL/libargon2/libsqlite3/libpq
  Linux; BCrypt/Schannel/`sqlite3.dll` Windows) — bukan `unsafe`
  bebas pengguna. Jalur backend asli Linux x86_64/aarch64 dan PE
  Windows tidak memakai `native/layanan.rs`; backend Rust lama (riwayat ≤v0.33.0) dulu
  fitur penuh Linux dan target Windows backend Rust lama (riwayat ≤v0.33.0) dulu
  menolak `layanan`. Argon2id dan PostgreSQL Windows backend
  asli ditolak jelas. Modul berikutnya yang belum pindah:
  GUI/WebKit Linux, GUI/WebView2 Windows. Kompiler tetap Rust.
- **v0.7.0 Tahap 3B (19 Desember 2026):** sistem/proses/media
  pindah. Deklarasi `proses` 23 API di `pustaka/lawas/proses.jowo`
  dan `media` 15 API di `pustaka/media/utama.jowo` menjadi satu
  sumber kebenaran; tabel statis Rust untuk keduanya dihapus.
  Logika backend asli ditulis Jowo di `pustaka/sistem/asli.jowo`
  (proses, proses latar 7 API, jalur, lingkungan aman, isi folder)
  dan `pustaka/media/asli.jowo` (validasi, urai ffprobe, operasi
  ffmpeg, berkas sementara). Primitif OS yang tersisa kecil:
  spawn tanpa shell, pipa stdin/stdout/stderr, grup proses Linux/
  Job Object Windows, lingkungan/jalur/isi folder mentah, dan
  mkdir/rename/unlink. Jalur backend asli tidak memakai
  `native/proses.rs`/`native/media.rs`; backend Rust lama (riwayat ≤v0.33.0) dulu memakai
  runtime native itu dengan perilaku lama. ffmpeg/ffprobe tetap
  eksternal dan tidak dibundel. Modul berikutnya yang belum
  pindah: web/HTTP/TCP, layanan, GUI/WebKit, GUI/WebView2.
  Kompiler Jowo sendiri tetap Rust.

- **v0.10.0 Tahap 3E (19 Desember 2026):** GUI/WebKit/WebView2
  pindah, modul terakhir Tahap 3. Deklarasi tetap satu sumber di
  `pustaka/gui/utama.jowo` (158 API), `pustaka/webkit/utama.jowo`
  (62 API), dan `pustaka/webview2/utama.jowo` (20 API); logika
  backend asli ditulis Jowo di `pustaka/gui/asli.jowo` (5.458
  baris, GTK3 Linux), `pustaka/gui/asli_windows.jowo` (6.772
  baris, Win32, termasuk 35 API yang di backend Rust Windows
  gagal jelas kini diimplementasikan), `pustaka/webkit/asli.jowo`
  (4.281 baris, WebKitGTK Linux), dan
  `pustaka/webview2/asli.jowo` (1.808 baris, WebView2 COM
  Windows), total 18.319 baris, di atas pustaka sistem itu dan
  primitif FFI/callback/trampolin kecil kompiler. Jalur backend
  asli tidak memakai `native/gui_linux.rs`/`gui_windows.rs`/
  `webkit_linux.rs`/`webview2_windows.rs`; backend Rust lama (riwayat ≤v0.33.0) dulu
  bawaan/fitur penuh. Loader WebView2 disalin di samping `.exe`
  juga untuk backend asli. Editor yang sama dikompile backend
  asli Linux+PE (screenshot Xvfb/Wine 1180x760 dan 1024x640 di
  `uji/bukti-tahap3e/`; ukuran awal editor 960x700 menjadi
  960x620), kasir Windows dikompile backend asli PE dan tampil
  di Wine, contoh `uji/fixtures/contoh-lama/tahap3e_gui/` lulus Xvfb dan Wine.
  Uji: Tahap 3E 23/23, struktur 43/43 (41 berkas pustaka),
  Hansip 69/69, typeck 94/94, modul 40/40, gui_native 61,
  webview2 52/52 (mock COM+Wine tanpa Runtime), webkit_e2e
  lulus, cargo test 12/12; WebKit lokal `momot_html`+JS+
  `asil_js` lulus Xvfb (WebKitGTK 2.52.6 di VM). **Tahap 3
  pustaka selesai**, tetapi kompiler tetap Rust dan
  self-hosting/bootstrap belum. HP ARM64 dan PC Windows,
  WebView2 Runtime/situs sungguhan, dan internet sungguhan
  belum terbukti.

- **v0.11.0 Tahap 4A (19 Desember 2026):** front-end kompiler
  ditulis Jowo (`kompiler/{ast,diagnostik,unicode,lexer,parser,
  modul,utama}.jowo`, 4.317 baris) menjadi `jowo-ngarep`
  (`priksa [--ringkes|--ast|--token] [--siji-berkas]`, `--help`,
  `--version` 0.11.0; kode metu 0 kasil, 1 Bosok, 2 galat
  lingkungan/argumen), dikompile kompiler v0.10.0 backend asli
  tanpa `rustc` (Linux x86_64: 1.192.160 byte; `priksa` editor
  sekitar 0,9 detik dan berkas pustaka terbesar sekitar 6,2
  detik di VM, lawan Hansip Rust editor sekitar 0,03 detik).
  Terverifikasi awal Linux x86_64 VM: halo, editor (6 modul,
  6.323 simpul), impor `gui`, berkas pustaka terbesar
  `--siji-berkas`. Ini tidak mengubah ABI/subset backend asli
  di dokumen ini: kompiler utama masih Rust (typeck/Hansip,
  codegen, backend asli, CLI, editor, alat), belum
  self-hosting/bootstrap. Berikutnya rencana Hansip/typeck
  (4B), backend asli ELF/PE ditulis Jowo (4C), CLI/editor/alat
  + bootstrap stage1/2/3 identik (4D). HP/PC Windows untuk
  v0.11.0 belum terbukti; paket menyusul.

Dokumen ini menjelaskan representasi nilai, ABI internal, FFI C-ABI,
ELF dinamis, model memori, galat, serta subset yang lulus atau
ditolak. Rincian PE ada juga di
[CATATAN-JOWO-0.5.0.md](CATATAN-JOWO-0.5.0.md) dan
[CATATAN-JOWO-0.6.0.md](CATATAN-JOWO-0.6.0.md) dan
[CATATAN-JOWO-0.7.0.md](CATATAN-JOWO-0.7.0.md) dan
[CATATAN-JOWO-0.8.0.md](CATATAN-JOWO-0.8.0.md) dan
[CATATAN-JOWO-0.9.0.md](CATATAN-JOWO-0.9.0.md) dan
[CATATAN-JOWO-0.10.0.md](CATATAN-JOWO-0.10.0.md) dan
[CATATAN-JOWO-0.11.0.md](CATATAN-JOWO-0.11.0.md); jalan bertahap lepas
Rust ada di [RENCANA-LEPAS-RUST.md](RENCANA-LEPAS-RUST.md).

## Daftar isi

- [Cara memakai](#cara-memakai)
- [Target](#target)
- [Backend PE Windows (v0.5.0 + v0.5.1)](#backend-pe-windows-v050--v051)
- [Representasi nilai](#representasi-nilai)
- [ABI internal](#abi-internal)
- [Model memori](#model-memori)
- [Galat runtime](#galat-runtime)
- [Yang jalan di backend asli](#subset-yang-lulus)
- [Yang ditolak jelas](#yang-ditolak-jelas)
- [Perbedaan jujur dari backend Rust lama (riwayat)](#perbedaan-jujur-dari-backend-rust-lama-riwayat)
- [FFI C-ABI (Tahap 2A, v0.4.0; DLL Windows v0.5.0)](#ffi-c-abi-tahap-2a-v040-dll-windows-v050)

## Cara memakai

Setiap perintah di bawah dijelaskan satu per satu: tujuannya, hasil
yang diharapkan, dan batas atau kesalahan umumnya.

### 1. Mengompile untuk komputer ini

```sh
jowo halo.jowo -o halo --backend=asli
```

- **Tujuan:** mengompile `halo.jowo` menjadi program bernama `halo`
  untuk target bawaan komputer yang dipakai.
- **Hasil:** berkas program `halo` yang bisa dijalankan langsung,
  tanpa `rustc` saat mengompile.
- **Batas/kesalahan umum:** fitur/target yang belum didukung
  ditolak jelas dan tidak menghasilkan binari; ikuti saran
  migrasinya (misalnya ulir sungguhan ke async inti).

### 2. Mengompile silang ke Linux ARM64 (aarch64)

```sh
jowo halo.jowo -o halo --backend=asli --target aarch64-unknown-linux-gnu
```

- **Tujuan:** membuat program Linux aarch64, misalnya untuk HP
  ARM64, dari komputer x86_64.
- **Hasil:** binari ELF aarch64.
- **Batas/kesalahan umum:** binari aarch64 tidak bisa dijalankan di
  komputer x86_64 tanpa emulator seperti qemu. Bukti di VM memakai
  qemu-aarch64; bukti di HP Redmi A5 sungguhan belum dilaporkan.

### 3. Mengompile silang ke Windows

```sh
jowo halo.jowo -o halo --backend=asli --target x86_64-pc-windows-gnu
```

- **Tujuan:** membuat program Windows x86_64 dari Linux.
- **Hasil:** berkas `halo.exe` (akhiran `.exe` ditambahkan bila `-o`
  tanpa ekstensi).
- **Batas/kesalahan umum:** hanya target
  `x86_64-pc-windows-gnu`. MSVC, ARM64 Windows, dan Windows 32-bit
  ditolak jelas. `webkit` di Windows ditolak mengarah
  `webview2` dan `gui`+`webview2` ditolak, tanpa `.exe`
  setengah jadi; `gui` 158 API, `webview2`, dan `layanan`
  (Argon2id/PostgreSQL Windows ditolak jelas) jalan di backend
  asli PE sejak Tahap 3D/3E.

### 4. Mengompile di Windows

```sh
jowo.exe --backend=asli halo.jowo -o halo
```

- **Tujuan:** mengompile langsung di Windows. Tanpa
  `--target`, target PE Windows dipilih.
- **Hasil:** `halo.exe` di samping berkas sumber.
- **Batas/kesalahan umum:** folder `pustaka/` satu versi wajib ada di
  samping `jowo.exe`. Bukti kompile backend asli v0.10.0 baru
  VM/Xvfb/Wine; PC Windows sungguhan belum terbukti
  untuk v0.10.0 (pengguna
  melaporkan kompile dan FFI konsol jalan di perangkat pengguna pada v0.5.0,
  tetapi `sqlite3.dll` di samping `.exe` gagal dimuat karena bug
  yang diperbaiki v0.5.1; hasil v0.5.1 di Windows belum
  dilaporkan).

### 5. Menjalankan langsung tanpa berkas keluaran

```sh
jowo --backend=asli halo.jowo [argumen...]
```

- **Tujuan:** mengompile lalu menjalankan programnya langsung
  (memakai cache), argumen sesudah nama berkas diteruskan ke program.
- **Hasil:** keluaran program tampil di terminal.
- **Batas/kesalahan umum:** argumen yang
  diawali tanda hubung sebaiknya dipisah sesuai aturan CLI proyek
  (lihat perintah `lakokake` di bawah).

### 6. Menjalankan potongan kode dari baris perintah

```sh
jowo --backend=asli -c 'nulis "halo"'
```

- **Tujuan:** mencoba kode pendek tanpa membuat berkas.
- **Hasil:** mencetak `halo`.
- **Batas/kesalahan umum:** kode di dalam tanda kutip mengikuti
  sintaks Jowo yang sama; kesalahan sintaks tetap ditolak Hansip.

### 7. Membangun proyek

```sh
jowo bangun --backend=asli
```

- **Tujuan:** mengompile proyek yang dinyatakan di `jowo.proyek`
  memakai backend asli.
- **Hasil:** binari proyek sesuai pengaturan proyek.
- **Batas/kesalahan umum:** bendera `--backend` mengalahkan berkas
  proyek. Di `jowo.proyek` juga boleh ditulis `backend = asli`.

### 8. Menjalankan proyek dengan argumen

```sh
jowo lakokake --backend=asli -- argumen
```

- **Tujuan:** menjalankan proyek; semua sesudah `--` adalah argumen
  program, bukan pilihan kompiler.
- **Hasil:** keluaran program proyek.
- **Batas/kesalahan umum:** tanpa `--`, argumen yang mirip pilihan
  kompiler bisa salah ditafsirkan.

### 9. Menguji proyek

```sh
jowo uji --backend=asli
```

- **Tujuan:** menjalankan uji proyek memakai backend asli.
- **Hasil:** laporan lulus/gagal uji proyek.
- **Batas/kesalahan umum:** uji yang memakai fitur/target
  yang belum didukung akan ditolak jelas.

### 10. Membangun dan memakai `jowo-ngarep` (kompiler Jowo Tahap 4C) dari source

```sh
jowo --backend=asli -o jowo-ngarep kompiler/utama.jowo
./jowo-ngarep priksa uji/fixtures/contoh-lama/halo.jowo
./jowo-ngarep kompile uji/fixtures/contoh-lama/halo.jowo -o halo
./halo
./jowo-ngarep kompile uji/fixtures/contoh-lama/halo.jowo -o halo.exe --target windows-x86_64
```

- **Tujuan:** membangun binari pendamping kompiler Jowo
  (v0.13.0 Tahap 4C) dari akar source memakai kompiler yang ada
  (`jowo` dan `pustaka/` satu versi bersama) tanpa `rustc`, lalu
  memeriksa dan mengompile program dengannya.
- **Hasil:** binari mandiri `jowo-ngarep` (Linux x86_64:
  7.397.600 byte) dengan `priksa
  [--ringkes|--ast|--token] [--siji-berkas] [--sintaks]`,
  `kompile [-o metu] [--target linux-x86_64|linux-aarch64|
  windows-x86_64] [--ikon ikon.png]`, `--help`, `--version`
  0.13.0; kode metu 0 kasil, 1 Bosok, 2 galat
  lingkungan/argumen/target/fitur backend. `kompile` menulis
  ELF/PE sendiri dengan backend asli,
  tanpa toolchain eksternal, deterministik.
- **Batas/kesalahan umum:** varian target membangun
  `jowo-ngarep` mengikuti pola `--target` backend asli di atas —
  `--target aarch64-unknown-linux-gnu` untuk Linux ARM64 dan
  `--target x86_64-pc-windows-gnu` untuk Windows x86_64 (hasil
  `jowo-ngarep.exe`); di host Windows tanpa `--target` backend
  asli memilih PE. Bukti VM: diferensial perilaku lawan backend
  Rust, halo aarch64 jalan di qemu, halo PE jalan di Wine,
  bootstrap gen2=gen3 byte-identik; hasil aarch64/Windows belum
  terbukti di HP/PC Windows. Performa jauh lebih lambat dari
  Rust (kompile halo sekitar 2 detik, kompiler sendiri 216–295
  detik di VM).

Catatan umum:

- `--backend=asli` tetap diterima; tanpa flag pun backend
  asli jalan. `--backend=rust`/`--rust`/`backend = rust`
  adalah galat migrasi.
- Hansip tetap gerbang sebelum kompile: kode yang ditolak
  mendapat pesan `Bosok! Kode mu bosok!` dan tidak ada binari
  yang dibuat.
- Backend asli menulis ELF64/PE32+ sendiri dari kompiler
  Jowo (`kompiler/backend.jowo` + `kompiler/mesin.jowo`) dan
  tidak pernah memanggil `rustc`, `cc`, `as`, atau `ld`.
  Hanya upomo yang terjangkau dari program utama yang
  dikompile (monomorfisasi menurut kebutuhan), termasuk
  fungsi runtime yang dipakai.

## Target

Yang didukung:

- Linux x86_64 (`x86_64-unknown-linux-gnu`/`-musl`, atau tanpa
  `--target` di host x86_64)
- Linux aarch64 (`aarch64-unknown-linux-gnu`/`-musl`, atau tanpa
  `--target` di host aarch64) — termasuk kompile silang dari x86_64
- Windows x86_64 (`x86_64-pc-windows-gnu`, atau tanpa `--target` di
  host Windows) sejak v0.5.0 — lihat bagian PE di bawah

Yang ditolak jelas: macOS, Android, arsitektur lain, target
Windows selain x86_64 (MSVC/ARM64/32-bit), dan `--ikon` di
Linux (launcher/resource belum didukung; di target Windows
`--ikon` didukung resource PE, lihat bagian PE). Flag lama
`--backend=rust`/`--rust` adalah galat migrasi.

ELF statis (program tanpa FFI `njero "…":`): ET_EXEC basis tetap
`0x400000` (bukan PIE), segmen RX (kepala + kode), R (rodata), RW
(`wadah` global; kata lama `jembar` sampai v0.41.0), dan `PT_GNU_STACK` RW non-exec, tanpa PT_INTERP. Tidak
ada segmen W+X (W^X). Tidak ada timestamp atau jalur mesin di binari:
mengompile dua kali hasilnya byte sama persis (deterministik).
Binari statis tidak menautkan pustaka apa pun (hanya syscall Linux),
jadi tidak butuh runtime glibc/musl.

ELF dinamis (bila ada upomo FFI): ditulis sendiri
tanpa rustc/cc/as/ld — PIE ET_DYN basis 0, PT_PHDR, PT_INTERP
(`/lib64/ld-linux-x86-64.so.2` untuk x86_64;
`/lib/ld-linux-aarch64.so.1` untuk aarch64), PT_LOAD RX, PT_LOAD RW
yang menjadi PT_GNU_RELRO penuh, PT_LOAD RW jembar, PT_DYNAMIC,
PT_GNU_STACK non-exec, DT_NEEDED (dari `njero "soname":`),
DT_RUNPATH `$ORIGIN`, DT_BIND_NOW/FLAGS BIND_NOW/FLAGS_1 NOW,
DT_HASH SysV, dynsym, relokasi GLOB_DAT ke GOT dan RELATIVE
penunjuk rodata (tanpa PLT), W^X, deterministik. Belum ada
PLT/`__libc_start_main`/DT_DEBUG; halaman 4K. Butuh
loader glibc di jalur interpreter itu; musl murni tidak menemukan
interpreter dan binari dinamis tidak jalan di sana. Deklarasi
`njero dinamis` tidak menjadi DT_NEEDED: pustakanya dibuka dengan
dlopen RTLD_NOW|RTLD_LOCAL saat panggilan pertama; bila gagal,
pesan `dlerror` berbahasa Jawa keluar dengan kode 101, bukan
segfault.

## Backend PE Windows (v0.5.0 + v0.5.1)

Bagian ini merangkum fakta dari
[CATATAN-JOWO-0.5.0.md](CATATAN-JOWO-0.5.0.md) dan
[CATATAN-JOWO-0.5.1.md](CATATAN-JOWO-0.5.1.md) supaya dokumen ABI
tidak bertentangan dengan keadaan sekarang.

Yang ditulis kompiler sendiri: PE32+ x86_64 dengan kepala DOS/PE,
section `.text` RX, `.rdata` R (rodata + import directory/ILT +
`.pdata`/`.xdata` unwind), `.data` RW (IAT + global), `.rsrc` R
(ikon Jowo/`--ikon` + manifest Common Controls 6), dan `.reloc` R
(DIR64 untuk penunjuk deskriptor). ASLR (dynamic base + high-entropy
VA), NX, W^X (tidak ada section W+X), subsystem console (3) atau GUI
(2) bila subset GUI dipakai, timestamp nol, dan keluaran
deterministik byte-for-byte. Tanpa `rustc`, compiler C, assembler,
atau linker eksternal saat mengompile program pengguna. ABI Windows
x64: RCX/RDX/R8/R9/XMM0-3, shadow space 32 byte, argumen tumpukan,
variadic float diduplikasi ke register integer, callback Win32 dan
WNDPROC mesin, unwind `.pdata` untuk entry/fungsi/trampolin/WNDPROC.
Editor Windows (`jowo-editor.exe`) tombol Kompile/Lakokake memakai
backend asli PE ini tanpa rustc; fitur/target yang belum
didukung ditolak jelas di panel keluaran. Sejak v0.10.0 Tahap 3E editor
yang sama juga dikompile backend asli Linux dan PE.

Subset yang lulus di PE:

- Bahasa inti sama seperti backend asli Linux: `utuh`, `pecahan`,
  `tulisan`, `dhaptar`, `peta`, `wangun`, `pamilih`, `asil`,
  `mbokmenawa`, generik, cekelan, modul berkas lokal, silihan.
- Argumen Unicode + spasi (`CommandLineToArgvW`), lingkungan tidak
  peka huruf besar/kecil, masukan/keluaran console UTF-8, berkas
  teks/bita atomik, direktori, rename, hapus, stat, waktu/tanggal,
  tidur, acak aman (`BCryptGenRandom`), proses tanpa shell
  (`CreateProcessW`, kutip argumen Windows, pipe, timeout), socket
  TCP IPv4/localhost (Winsock).
- Galat runtime berbahasa Jawa ke stderr dengan kode keluar 101.
- FFI DLL: `njero "msvcrt.dll":` menjadi import table,
  `njero dinamis "kernel32.dll":` dimuat `LoadLibraryExW` saat
  panggilan pertama. Nama DLL hanya basename aman; DLL sistem yang
  dikenal hanya dari System32, DLL pengguna dari folder aplikasi +
  System32, tidak pernah folder kerja diam-diam
  (`SetDllDirectoryW("")` + flag pencarian aman). Tipe sama seperti
  FFI Linux, callback cekelan tombstone, denylist Hansip Windows
  (proses/shell, LoadLibrary/GetProcAddress, VirtualAlloc/Protect,
  injeksi, format-string Win32, alokasi heap mentah). Contoh
  `uji/fixtures/contoh-lama/ffi_windows`; `sqlite3.dll` tidak dibundel di paket
  kompiler — bila tidak ada di samping `.exe`/System32 contoh gagal
  jelas. (Paket uji v0.5.1 menyertakan `sqlite3.dll` x64 resmi untuk
  uji Windows.)
- GUI `nganggo gui` Win32: sejak v0.10.0 Tahap 3E **158 API
  penuh** dari logika Jowo `pustaka/gui/asli_windows.jowo`
  (6.772 baris) di atas Win32 sistem, termasuk 35 API yang di
  backend Rust Windows gagal jelas (gambar, grafik, grid, edit
  sel tabel di tempat, popover, animasi, kanvas). Sebelumnya
  (v0.5.0–v0.9.0) backend asli PE hanya subset GUI Win32 —
  jendela, label, isian, tombol, papan, pilihan, dialog, wadah
  sederhana, timer, `mlaku`, `tutup` — cukup untuk
  `uji/fixtures/contoh-lama/halo_windows` dan editor kecil. Backend Rust Windows
  tetap 123/158 dengan 35 gagal jelas.
- Browser `nganggo webview2` sejak v0.10.0 Tahap 3E: 20 API
  dari logika Jowo `pustaka/webview2/asli.jowo` (1.808 baris)
  di atas WebView2 COM sistem; loader `WebView2Loader.dll`
  disalin di samping `.exe` juga untuk backend asli, dan
  Microsoft Edge WebView2 Evergreen Runtime tetap harus
  terpasang di Windows pengguna (belum terbukti Runtime/situs
  sungguhan; di Windows Runtime tidak ada).

Yang ditolak jelas di PE: `webkit` (diarahkan ke
`webview2`), `gui`+`webview2` bersamaan, ulir sungguhan
(dihapus v0.34.0), Argon2id dan PostgreSQL Windows pada
`layanan`, FFI `.so` di target Windows dan `.dll` di target
Linux, serta target Windows selain x86_64. Async inti dan
`dinamis` jalan. Penolakan tidak membuat `.exe` setengah
jadi.
(Di v0.5.0–v0.8.0 `layanan`/`webview2`/GUI penuh memang ditolak
di PE; `layanan` dibuka v0.9.0 Tahap 3D dan GUI/WebView2 penuh
v0.10.0 Tahap 3E.)

Perbaikan v0.5.1: runtime v0.5.0 memanggil `LoadLibraryExW` untuk DLL
pengguna dengan tanda 2816 = `LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR`
(256) + `LOAD_LIBRARY_SEARCH_APPLICATION_DIR` (512) +
`LOAD_LIBRARY_SEARCH_SYSTEM32` (2048). Tanda `DLL_LOAD_DIR` hanya sah
bila nama DLL berupa jalur lengkap; untuk basename seperti
`sqlite3.dll` Windows/Wine menolaknya dengan galat 87
(`Invalid parameter`), sehingga DLL di samping `.exe` tidak pernah
sempat dicari. Di v0.5.1 DLL pengguna memakai tanda 2560 =
`LOAD_LIBRARY_SEARCH_APPLICATION_DIR |
LOAD_LIBRARY_SEARCH_SYSTEM32`, DLL sistem yang dikenal tetap 2048
(System32 saja), dan folder kerja tetap tidak dicari diam-diam.
Regresi `ffi-dll-pangguna-jejer-exe` di `uji/backend_pe_e2e.py`
membangun DLL pengguna kecil, menaruhnya di samping `.exe`, lalu
memuatnya lewat `ffi_bukak_pustaka` dan `njero dinamis`.

Bukti dan batas PE: bukti VM/Wine 9.0 lewat `uji/backend_pe_e2e.py`
(korpus diferensial 22 kasus backend asli Linux vs PE di Wine, 5
galat runtime 101, FFI DLL, proses, socket, argumen Unicode, GUI
tombol callback + timer di Xvfb, determinisme, struktur PE dengan
objdump, PATH jebakan
rustc/cargo/cc/gcc/clang/as/ld/link/mingw/wine, dan `jowo.exe`
mengompile di Wine prefix tanpa `rustc.exe` lalu hasilnya jalan);
regresi backend PE v0.5.1 46/46 lulus di Wine, dan di Wine program
dengan `sqlite3.dll` di samping `.exe` mengeluarkan `42 9 true`,
`sqlite3.dll ketemu true`, `versi SQLite: 3.50.4`,
`isi database: Arin 17`, dan `HASIL: LULUS`. **PC
Windows sungguhan belum terbukti untuk v0.5.2**, dan HP ARM64 untuk
`.deb` v0.5.0/v0.5.1 juga belum dilaporkan. Ini bukti VM/Wine/qemu,
bukan HP dan PC sungguhan. Batas yang sama berlaku
untuk v0.10.0: bukti Tahap 3E baru VM/Xvfb/Wine (lihat riwayat
v0.10.0 di atas).

## Representasi nilai

Setiap nilai Jowo adalah satu kata (word) 64-bit:

| Tipe | Representasi |
|---|---|
| `utuh` | i64 langsung |
| `bolean` | 0 atau 1 |
| `pecahan` | bit f64 |
| `kosong` | 0 |
| `tulisan`, `dhaptar`, `peta`, `wangun`, `pamilih`, `asil`, `mbokmenawa`, `gandhengan`, cekelan | penunjuk objek heap |
| silihan `&T` / `&owah T` | alamat slot/perangan/elemen yang memuat nilai T |

Kepala objek heap (semua kata 64-bit):

```text
[0]  jumlah rujukan (refcount)
[8]  penunjuk deskriptor tipe (rodata)
[16] panjang / tag varian / alamat upomo cekelan
[24] kapasitas / jumlah muatan / jumlah tangkapan
[32] isi...
```

- tulisan: `[rc, desk, panjang_bita, kapasitas_bita, bita...]`
  (panjang adalah byte UTF-8, sama seperti `dawa(tulisan)` di backend
  Rust)
- dhaptar: `[rc, desk, panjang, kapasitas, elemen...]`
- peta: `[rc, desk, panjang_pasangan, kapasitas, (kunci, nilai)...]`,
  dicari linear, urutan sisip (lihat perbedaan di bawah)
- wangun/gandhengan: `[rc, desk, jumlah_perangan, jumlah_perangan,
  perangan...]`
- varian (pamilih/asil/mbokmenawa): `[rc, desk, tag, jumlah_muatan,
  muatan...]`
- cekelan: `[rc, desk, alamat_upomo, jumlah_tangkapan,
  tangkapan..., deskriptor_tangkapan...]` (deskriptor 0 untuk
  tangkapan skalar/silihan)

Deskriptor tipe ada di rodata; kata pertamanya adalah jenisnya:
0 utuh, 1 pecahan, 2 bolean, 3 tulisan, 4 dhaptar, 5 peta,
6 wangun, 7 varian, 8 gandhengan, 9 cekelan, 10 kosong, dan -2
tidak langsung (placeholder untuk tipe rekursif; runtime mengikuti
penunjuknya setiap membaca deskriptor). Berikutnya menurut jenis:
dhaptar menyimpan deskriptor elemen; peta menyimpan deskriptor kunci
dan nilai; gandhengan menyimpan jumlah + deskriptor tiap elemen;
wangun menyimpan penunjuk nama tampil (`JowoM<modul><Nama>`, seperti
Debug backend Rust), jumlah perangan, dan pasangan (nama perangan,
deskriptor); varian menyimpan jumlah varian dan tiap varian (nama,
jumlah muatan, deskriptor muatan). Nama di rodata berbentuk
`[panjang, bita..., padding rata 8]`.

## ABI internal

- Argumen upomo ada di tumpukan (stack), arg0 paling dalam;
  hasil kembali di `rax` (x86_64) / `x0` (aarch64); pemanggil
  membersihkan argumen.
- Cekelan dipanggil dengan argumen tersembunyi pertama berupa
  penunjuk cekelan, lalu argumen pengguna; alamat upomo diambil
  dari kepala cekelan. Deklarasi bernama yang dipakai sebagai nilai
  dibungkus wrapper yang menerima cekelan tersembunyi lalu memanggil
  upomo aslinya.
- Metode menerima `awake` sebagai silihan ke receiver.
- `_start` menyimpan argc/argv/envp di `wadah` runtime 0/1/2,
  memanggil runtime `wiwitan_runtime` (mmap arena), lalu program
  utama, lalu `exit_group(0)`. `wadah` runtime 16 kata pertama
  dicadangkan (argc/argv/envp, arena sekarang/akhir, kepala free
  list, deskriptor tulisan/pecahan, cadangan); `wadah` pengguna
  (termasuk `wadah umom` berpengaman, obyek bersama satu proses;
  antarworker proses terpisah tetap salinan)
  sesudahnya.
- x86_64: rangka `rbp`, lokal `[rbp-8*(slot+1)]`, ekspresi push/pop.
  ABI internal sendiri tidak butuh rata 16, tetapi panggilan C FFI
  diratakan 16 sebelum `call` (SysV) — terbukti untuk register
  int/xmm, argumen tumpukan, dan AL variadic.
- aarch64 FFI AAPCS64: kompile silang dan contoh `ffi_libc`/
  `ffi_sqlite` jalan di qemu-aarch64 sysroot glibc ARM. Argumen
  variadic AAPCS64 Linux dilewatkan seperti argumen bernama
  (register), bukan di tumpukan seperti Darwin. Callback GTK
  aarch64 sempat rusak sampai v0.15.0: epilog trampolin varian
  `add sp,sp,#20` seharusnya `#80` (imm12 bit 21..10), sehingga
  editor SIGBUS di HP/qemu saat callback `row-expanded` wit
  berkas pertama; diperbaiki v0.15.1 di mesin Jowo dan cermin
  Rust, regresi `uji/aarch64_trampolin_e2e.py`, editor aarch64
  tampil di qemu/Xvfb. Editor HP baru terbukti sesudah pengguna
  menjalankan v0.15.1 di HP.
- aarch64: rangka `x29`/`x30`, lokal di bawah `x29`, push/pop
  langkah 16 byte supaya `sp` selalu rata 16.
- Windows x64: lihat ABI PE di
  [Backend PE Windows](#backend-pe-windows-v050--v051).

## Model memori

Refcount + copy-on-write (COW), bukan arena murni dan bukan GC:

- Membaca variabel heap menaikkan refcount; nilai hasil ekspresi
  adalah rujukan milik sendiri di tumpukan; menyimpan ke variabel
  memindahkan rujukan itu. Keluar scope, menimpa nilai, mengonsumsi
  nilai sementara, dan kembali dari upomo menurunkan refcount.
- Yang dipanggil memiliki parameternya; pemanggil memindahkan
  argumen. Nilai kembali dipindah; lokal/parameter lain di-decref
  sebelum kembali.
- Mutasi tempat (`tambah`, `lebokake`, `busak`, penetapan
  perangan/indeks, silihan `&owah`, receiver metode `&owah`,
  `wadah`) bila refcount > 1 mengkloning dalam dulu (COW), supaya
  mutasi tidak bocor lewat alias — meniru semantik kloning backend
  Rust. Deref silihan `&owah` adalah alias yang disengaja; COW
  dilakukan saat silihan dibuat dari tempat yang akarnya
  variabel/perangan/indeks.
- Cekelan: tangkapan di-incref saat cekelan dibuat; setiap panggilan
  menyalin tangkapan ke lokal (mutasi tangkapan tidak awet antar
  panggilan, seperti backend Rust).
- Allocator: arena virtual 1 GiB dari `mmap`
  (`PROT_READ|PROT_WRITE`,
  `MAP_PRIVATE|MAP_ANONYMOUS|MAP_NORESERVE`), bump allocation +
  size-class bins (kelas 48..1MiB; di atas 1MiB exact free list)
  supaya loop alokasi/drop tidak tumbuh tanpa batas; blok yang
  dipakai ulang dinolkan. Halaman arena RSS tidak kembali ke OS
  (tanpa munmap). Arena habis adalah galat berbahasa Jawa + keluar
  101. (Bug refcount `__asli_kata` diperbaiki di v0.4.0.)
- Siklus refcount bocor (tidak dibebaskan) tetapi tidak pernah
  menjadi penunjuk menggantung. Tidak ada GC dan tidak ada penjaga
  tumpukan: rekursi sangat dalam bisa segfault seperti program
  native lain.

## Galat runtime

Galat runtime menulis pesan berbahasa Jawa ke stderr lalu keluar
dengan kode **101** (seperti panic backend Rust), tanpa backtrace:

- overflow utuh / dibagi nol / sisa nol / negasi i64::MIN:
  `galat: etungan utuh kebak utawa dipara nol`
- indeks dhaptar di luar batas: `galat: indeks ... njaba wates
  dhaptar sing dawane ...`
- kunci peta tidak ada: `galat: kunci peta ora ana`
- pecahan tidak muat ke utuh, `cocogake` tanpa cabang cocok, arena
  habis: pesan berbahasa Jawa yang menyebut sebabnya

Pesan panic backend Rust tidak identik persis (backend Rust mencetak
pesan panic Rust + lokasi); stdout dan kode keluar program normal
sama, dan korpus diferensial memeriksa substring pesan Jawa di sini.

## Subset yang lulus

Dibuktikan korpus diferensial `uji/backend_asli_e2e.py` (program yang
sama di backend Rust vs asli: stdout/kode keluar/berkas dibandingkan;
x86_64 dijalankan, aarch64 lewat qemu-aarch64; kompile asli memakai
PATH berisi wrapper jebakan rustc/cc/gcc/clang/as/ld dan binari
dijalankan dengan lingkungan kosong):

- `utuh`, `pecahan`, `bolean`, `tulisan`, `dhaptar`, `peta`,
  `gandhengan`, `kosong`
- upomo, rekursi, percabangan (`yen`/`liyane`), perulangan
  (`nalika`, `kanggo ... nganti` inklusif, `kanggo ... ing` dhaptar
  snapshot)
- `wangun` + perangan + metode inherent, `watak` + metode bawaan +
  `nglakoni ... kanggo ...`
- `pamilih`/`cocogake` (pola literal, varian, ikatan, penjaga)
- `asil`/`mbokmenawa`/`?` (`Kasil`/`Kliru`/`Ana`/`OraAna`)
- generik monomorf: upomo, wangun, pamilih, metode
- cekelan (tangkapan salinan, upomo bernama sebagai nilai,
  `owahi_saben`/`saring`/`lipet`)
- modul berkas lokal (`nganggo "..." dadi ...`, konstanta modul,
  re-export yang terjangkau upomo berkas)
- `wadah` (utuh/tulisan/dhaptar, mutasi + COW) dan `wadah umom`
  berpengaman (`atom_utuh`/`tandha_atom`/`kancing<T>`/
  `kancing_waca<T>`/`kunci_waca<T>` lama/`sapisan<T>`/
  `kancing_async<T>`; bersama satu proses saja)
- silihan `&`/`&owah`, deref, perangan terpisah, `pindhah` perangan,
  `salinan`
- aritmetika utuh checked (overflow/dibagi nol trap), pecahan
  (format Display shortest round-trip tanpa eksponen, Debug memakai
  `.0`/eksponen pada ambang Rust, parse correctly rounded, sisa fmod
  eksak, `rakit_tulisan` rata/lebar/presisi termasuk presisi tetap
  pecahan yang dibulatkan eksak)
- banding/sama dalam untuk dhaptar/peta/wangun/varian/gandhengan
- builtin inti: `nulis`, `dawa`, `tambah`, `lebokake`, `jupuk`,
  `ana_kunci`, `busak`, `kunci_kabeh`, `dadi_tulisan`, `dadi_utuh`,
  `dadi_pecahan`, `tulisan_dadi_utuh`, `tulisan_dadi_pecahan`/
  `dadi_angka`, `rakit_tulisan`, `ngandhut`, `wiwitan`, `aksara`,
  `potong_tulisan` (lossy UTF-8), `metode`, `jalur`, `json_lolos`,
  `cacah_argumen`, `argumen`, `lingkungan`/`sakubeng`,
  `lingkungan_angka`/`sakubeng_pecahan`, `takon`, `nulis_galat`,
  `metu`, `turu`, `mesin_iki`, `berkas_ana`, `waca_berkas`,
  `nulis_berkas` (atomik), `nambah_berkas`, `nulis_bita`,
  `waca_bita`, `ukuran_berkas`, `waca_bita_bageyan`, `simpen_bita`
  (atomik, izin lama dibawa, symlink ditolak), `ganti_bita_bageyan`

Runtime baru Tahap 2A + Tahap 3A + Tahap 3B (perbedaan jujur dalam kurung):

- Data/papan, JSON bertipe, Unicode, dan tanggal (Tahap 3A):
  upomo di `pustaka/data/papan.jowo`, `pustaka/lawas/json.jowo`,
  `pustaka/lawas/tanggal.jowo`, `pustaka/lawas/unicode.jowo`;
  logika backend asli di `pustaka/data/asli.jowo` (3.391 baris) dan
  bagian tanggal `pustaka/sistem/asli.jowo` (645 baris pertama).
  Representasi internal
  `__Json`/`__Papan`/`__Tanggal` menjaga tampilan Debug sama
  backend Rust. Unicode titik kode, kasus/spasi penuh (ß menjadi
  SS, sigma akhir, NBSP/spasi Unicode), bukan grapheme dan tanpa
  normalisasi.
- tanggal/waktu: ISO8601, TZif `/etc/localtime` atau TZ jalur
  mutlak di Linux dan overlay Win32 di Windows; POSIX TZ dan nama
  zona (`Asia/Jakarta`) belum di Linux backend asli.
- Web/HTTP/TCP (Tahap 3C): server HTTP, rute `:param`, statis
  anti-traversal, unggahan mengalir >1 MiB, log JSON aman,
  metrik/kesehatan, batas per-IP, cache CSS, dan `ts_` Node/Bun
  eksternal dari logika Jowo `pustaka/web/asli.jowo` +
  `ts_asli.jowo` di atas primitif `web_os_*`. Alamat hanya IPv4
  literal/`localhost` tanpa DNS/IPv6 (backend Rust menerima
  hostname/IPv6). Concurrency putaran peristiwa `poll` satu
  ulir: banyak sambungan bergantian, pangolah yang memblokir
  menahan yang lain (backend Rust satu ulir per sambungan);
  batas sambungan 1..512 bawaan 64. Keep-alive,
  anti-slowloris/tenggat header/isi, galat
  400/404/405/413/431/500/503, tolak `Content-Length` +
  `Transfer-Encoding`, dan galat pangolah tidak menjatuhkan
  server dipertahankan. Graceful SIGTERM/SIGINT hanya Linux
  (signalfd); Windows tidak ada graceful sinyal, Ctrl+C
  mematikan proses. TLS tetap di `layanan`.
- Sistem/proses (Tahap 3B): `lakokake` dan proses latar 7 API
  tanpa shell di Linux x86_64/aarch64 dan PE Windows; argumen
  spasi/Unicode tetap satu argumen, stdin/stdout/stderr lewat pipa,
  cwd dan PATH mengikuti kontrak backend Rust, `wates_detik`
  1..3600 detik, `wates_bita` 1024..16 MiB per aliran, timeout
  membunuh grup proses Linux/Job Object Windows, hasil terakhir
  dan kode latar `-3/-2/-4/-1` sama. `.bat`/`.cmd` Windows yang
  ditulis eksplisit berjalan lewat `cmd.exe`; `golek_program`
  tidak pernah menebak `.bat`/`.cmd`. Logika jalur
  mutlak/kanonik/padha, lingkungan aman, dan `isi_wadhah`
  (folder dulu, urut nama, maks 2.000) ditulis Jowo di atas
  primitif OS mentah.
- Media (Tahap 3B): `kasedhiya`, `katrangan/info`,
  `jembar`/`dhuwur`, `suwene/durasi`, `rupane/jenis`, dan semua
  operasi berkas gambar/audio/video memanggil ffmpeg/ffprobe
  eksternal tanpa shell dengan validasi jalur/argumen/batas yang
  sama seperti backend Rust, berkas sementara sefolder, dan
  output lama tidak dirusak kegagalan. ffmpeg tidak dibundel;
  bila tidak ada, galatnya jelas sesuai kontrak.

- GUI/browser (Tahap 3E): `gui` 158 API di backend asli Linux
  (GTK3, `pustaka/gui/asli.jowo`) dan PE Windows (Win32,
  `pustaka/gui/asli_windows.jowo`, termasuk 35 API yang di
  backend Rust Windows gagal jelas), `webkit` 62 API di backend
  asli Linux (WebKitGTK, `pustaka/webkit/asli.jowo`), dan
  `webview2` 20 API di backend asli PE (WebView2 COM,
  `pustaka/webview2/asli.jowo`, loader disalin di samping
  `.exe`). Pustaka sistem tetap GTK/Win32/WebKitGTK/WebView2
  COM; editor backend asli Linux+PE dan kasir Windows backend
  asli PE tampil di Xvfb/Wine, contoh `uji/fixtures/contoh-lama/tahap3e_gui/`
  lulus Xvfb dan Wine.

Contoh inti yang ada (`uji/fixtures/contoh-lama/halo.jowo`, `fondasi`, `fungsi`,
`daftar`, `cocogake`, `kondisi`, `loop`, `pinjam`) juga jalan di
backend asli. Subset PE Windows dirinci di
[Backend PE Windows](#backend-pe-windows-v050--v051).

## Yang ditolak jelas

Pesan penolakan menyebut sebab dan cara memperbaikinya;
tidak ada binari yang dibuat dan tidak ada backend lain
untuk beralih:

- ulir sungguhan (dihapus v0.34.0; migrasi ke async inti
  `bebarengan`/`ngenteni`) dan upomo/holder/cara
  berlifetime bernama yang belum didukung. Modul di platform
  yang salah juga ditolak: `webkit` di Windows (mengarah
  `webview2`), `webview2` di Linux (mengarah `webkit`), dan
  `gui`+`webview2`.
- target di luar Linux x86_64/aarch64 dan Windows x86_64,
  `--ikon` di Linux
- blok `njero _alias:` pustaka baku di kode pengguna (beda
  dari upomo FFI `njero "soname":` di bawah), intrinsik
  `__asli_*` di kode pengguna
- generik yang isian umumnya tidak bisa disimpulkan dari
  turbofish, argumen, atau tipe kembali yang diharapkan
- `Kasil`/`Kliru`/`Ana`/`OraAna`/`[]`/`{}` tanpa konteks tipe
  (berikan anotasi)

`dinamis` dan async inti jalan di backend asli sejak
v0.34.0/v0.26.0, bukan lagi penolakan.

Mengimpor pustaka baku `.jowo` sendiri tidak ditolak: hanya upomo
yang terjangkau dari program utama yang dikompile, dan panggilan yang
terjangkau extension native yang ditolak. Program yang
`nganggo web` tetapi tidak memakai API-nya tetap bisa dikompile
backend asli.

## Perbedaan jujur dari backend Rust lama (riwayat)

- Pesan galat runtime bukan panic Rust (lihat di atas).
- Urutan Debug `peta` adalah urutan sisip; backend Rust urutan
  HashMap yang tidak deterministik. `kunci_kabeh` juga urutan sisip
  di sini.
- Binari Linux dinamis PIE ET_DYN full RELRO; binari statis tetap
  ET_EXEC non-PIE. (PE Windows memakai ASLR/NX, CFG tidak diklaim.)
- Siklus refcount bocor; backend Rust membebaskan lewat drop/Rc.
- `bolean` ditampilkan `true`/`false` di kedua backend (Display
  dan Debug), sama seperti backend Rust sekarang.
- Belum dibuktikan di HP Redmi A5 pengguna. Bukti Tahap 1 aarch64
  adalah kompile silang + qemu-aarch64 di VM; bukti FFI Tahap 2A
  aarch64 `ffi_libc`/`ffi_sqlite` jalan di qemu sysroot glibc ARM,
  variadic/GTK aarch64 belum. Binari aarch64 harus diuji di
  Ubuntu/Debian ARM64 HP sebelum diklaim jalan di HP; gerbang HP
  v0.3.0 juga masih terbuka. Bukti PE baru Wine; PC belum
  terbukti untuk v0.10.0, begitu juga HP ARM64, WebView2
  Runtime/situs sungguhan, dan internet sungguhan; ffmpeg
  Windows sungguhan juga belum
  diuji (logika pemanggilan PE diuji dengan program pengganti
  `.exe`, bukan ffmpeg sungguhan).

## FFI C-ABI (Tahap 2A, v0.4.0; DLL Windows v0.5.0)

FFI pengguna jalan di backend asli Linux x86_64/aarch64 dan
Windows x86_64 PE (DLL), wajib di dalam `bebaya:`.
`layanan` jalan di backend asli Linux/Windows sejak v0.9.0
Tahap 3D (Argon2id/PostgreSQL Windows ditolak jelas).

Contoh Linux:

```jowo
njero "libc.so.6":
    upomo abs_c(n: utuh32) -> utuh32 simbol "abs"

njero dinamis "libsqlite3.so.0":
    upomo sqlite3_libversion() -> tulisan_c simbol "sqlite3_libversion"
```

Contoh Windows memakai nama DLL, misalnya `njero "msvcrt.dll":`
menjadi import table dan `njero dinamis "kernel32.dll":` dimuat saat
panggilan pertama (lihat bagian PE). FFI `.so` di target Windows dan
`.dll` di target Linux ditolak jelas.

Penjelasan satu per satu:

- `njero "libc.so.6":` — **tujuan:** menyatakan pustaka C yang
  ditautkan langsung. **Hasil:** di Linux menjadi DT_NEEDED; di
  Windows bentuk DLL menjadi import table. **Batas:** nama hanya
  basename aman; pustaka harus ada saat program jalan, kalau tidak
  program gagal dimuat oleh loader.
- `njero dinamis "libsqlite3.so.0":` — **tujuan:** menyatakan
  pustaka yang dibuka belakangan. **Hasil:** dlopen
  RTLD_NOW|RTLD_LOCAL (Linux) atau `LoadLibraryExW` (Windows) saat
  panggilan pertama. **Batas:** bila pustaka/simbol tidak ketemu,
  pesan galat berbahasa Jawa keluar dengan kode 101, bukan segfault.
  Di Windows sejak v0.5.1 DLL pengguna dicari di folder aplikasi
  (di samping `.exe`) + System32, tidak pernah folder kerja.
- `upomo abs_c(n: utuh32) -> utuh32 simbol "abs"` — **tujuan:**
  memberi nama Jowo `abs_c` untuk simbol C `abs` dengan tanda tangan
  yang dijanjikan pengguna. **Hasil:** `abs_c(0 - 42)` menghasilkan
  `42` (contoh `uji/fixtures/contoh-lama/ffi_libc`). **Batas/kesalahan umum:** tanda
  tangan yang salah bisa merusak memori; upomo FFI adalah janji
  pengguna kepada kompiler, bukan pemeriksaan keamanan.
- Parameter terakhir `sisa: variadic` — **tujuan:** memanggil fungsi
  C variadic khusus. **Batas:** hanya simbol
  `g_`/`gtk_`/`gdk_`/`glib_`, paling banyak tetap+8 argumen sisa.
  Variadic pecahan aarch64 didukung (AAPCS64 Linux: argumen
  variadic seperti argumen bernama, pecahan dipromosikan double);
  bukti jalan aarch64 tetap qemu/HP.
- Paling banyak 12 parameter tetap. Nama FFI hanya terlihat di modul
  pengumum; tabrakan ditolak.

### Tipe FFI

| Tempat | Tipe dan makna |
|---|---|
| parameter | `utuh` i64, `utuh32` i32, `utuh8` i8, `pecahan` double, `pecahan32` float |
| parameter/kembali | `bolean` dikirim 0/1, nilai kembali `_Bool` dibaca byte rendah saja (`gboolean` int32 bukan 0/1 pakai `utuh32` + `!= 0`) |
| parameter/kembali | `penunjuk` void* buram, tanpa aritmetika |
| parameter | `&tulisan`/`&owah tulisan` const char* sementara berakhiran NUL (NUL di tengah trap; C tidak boleh menyimpan sesudah panggilan; `&owah` salin-masuk saja, tulisan C ke buffer tidak terlihat Jowo) |
| parameter | `mbokmenawa<tulisan>` NULL atau Ana |
| parameter | `&dhaptar<utuh>`/`&owah dhaptar<utuh>` uint8_t* sementara, elemen 0..255; perubahan C **tidak** disalin kembali |
| parameter | `&owah penunjuk`/`utuh`/`utuh32`/`pecahan` alamat tempat Jowo (`utuh32` dinormalisasi sign-extend sesudah panggilan) |
| kembali | `kosong`, `utuh`, `utuh32`, `utuh8`, `pecahan`, `pecahan32`, `bolean`, `penunjuk` |
| kembali | `tulisan_c` const char* disalin (NULL/UTF-8 rusak trap; kepemilikan C tidak dibebaskan Jowo) |
| kembali | `mbokmenawa<tulisan>` NULL menjadi OraAna |

Ditolak: struct by value/kembali, long double, cekelan langsung
sebagai parameter FFI, heap umum, `&owah bolean`; tipe tak
bertanda `cacah*`/`utuh16` belum ada.

### Hansip dan pagar keamanan

Soname hanya basename aman yang memuat `.so` (di Windows basename
DLL aman), paling banyak 128, tanpa `/`/`..` (pustaka dari jalur
tidak tepercaya ditolak); simbol identifier paling banyak 256.
Denylist Linux: keluarga format-string printf/scanf, `system`,
`popen`, `fork`, `exec*`, `clone`, `posix_spawn`, `malloc`, `calloc`,
`realloc`, `free`, `strdup`, `memcpy`, `memmove`, `memset`,
`strcpy`, `strcat`, `gets`, `exit`, `abort`, `atexit`, `signal`,
`sigaction`, `ptrace`, `mmap`, `munmap`, `mprotect`, `dlopen`,
`dlsym`, `dlclose`, `dlerror`, `dladdr`, `sqlite3_mprintf`,
`g_strdup_printf` dan sejenisnya, awalan `exec`, akhiran
`_printf`/`_vprintf`. Denylist Windows mencakup proses/shell,
LoadLibrary/GetProcAddress, VirtualAlloc/Protect, injeksi,
format-string Win32, dan alokasi heap mentah.

Denylist itu pagar untuk kecelakaan, **bukan sandbox**: pustaka C/DLL
yang dipanggil berjalan dengan hak proses yang sama dan bisa merusak
memori bila tanda tangannya salah — upomo FFI adalah janji
pengguna kepada kompiler. Jangan memanggil pustaka yang tidak
dipercaya dengan harapan FFI menahannya.

### Builtin FFI

Dijelaskan satu per satu. Contoh pemakaian nyata ada di
`uji/fixtures/contoh-lama/ffi_libc`, `uji/fixtures/contoh-lama/ffi_sqlite`, dan `uji/fixtures/contoh-lama/ffi_gtk`.

- `ffi_bukak_pustaka(&tulisan) -> asil<penunjuk,tulisan>` —
  **tujuan:** membuka pustaka dinamis dari nama basename.
  **Hasil:** `Kasil(handle)` atau `Kliru(pesan)`. **Batas:** handle
  hanya untuk `ffi_simbol_ana`/`ffi_tutup_pustaka`; panggilan
  bertipe lewat upomo dinamis.
- `ffi_tutup_pustaka(penunjuk) -> asil<kosong,tulisan>` —
  **tujuan:** menutup handle pustaka. **Hasil:** `Kasil(kosong)`
  atau `Kliru(pesan)`. **Kesalahan umum:** menutup pustaka yang
  upomo dinamisnya sudah ter-cache atau callback-nya aktif bisa
  meninggalkan penunjuk basi — jangan dilakukan.
- `ffi_simbol_ana(penunjuk, &tulisan) -> bolean` — **tujuan:**
  memeriksa simbol ada di handle. **Hasil:** `true`/`false`.
  **Batas:** ini pemeriksaan keberadaan, bukan panggilan bertipe.
- `ffi_galat_pungkasan() -> tulisan` — **tujuan:** membaca pesan
  galat FFI terakhir. **Hasil:** tulisan pesan (bisa kosong).
  **Batas:** `ffi_errno` belum ada.
- `ffi_batal_bali(penunjuk) -> bolean` — **tujuan:** membatalkan
  callback dari konteksnya. **Hasil:** `true` bila pembatalan sah.
  **Batas:** sesudah batal callback tidak memanggil cekelan.
- `ffi_bali_aktif(penunjuk) -> bolean` — **tujuan:** memeriksa
  keadaan callback. **Hasil:** `true` bila masih aktif.
- `penunjuk_kosong() -> penunjuk` — **tujuan:** membuat penunjuk
  NULL, misalnya untuk parameter keluaran SQLite yang belum diisi.
  **Hasil:** penunjuk kosong. **Kesalahan umum:** meneruskannya ke
  fungsi C yang mengharapkan penunjuk sah tetap bisa crash di C.
- `penunjuk_ana(penunjuk) -> bolean` — **tujuan:** memeriksa
  penunjuk bukan NULL. **Hasil:** `true`/`false`. **Batas:** bukan
  bukti penunjuk masih sah (tidak memeriksa use-after-free).
- `penunjuk_saka_utuh(utuh) -> penunjuk` — **tujuan:** mengubah utuh
  menjadi penunjuk, misalnya `penunjuk_saka_utuh(-1)` untuk
  SQLITE_TRANSIENT. **Batas:** escape **dipercaya**, bukan aman;
  nilai sembarang bisa merusak memori.
- `utuh_saka_penunjuk(penunjuk) -> utuh` — **tujuan:** mengubah
  penunjuk menjadi utuh. **Batas:** escape dipercaya yang sama;
  jangan dipakai untuk aritmetika penunjuk sembarang.
- `tulisan_c_saka_penunjuk(penunjuk) ->
  asil<mbokmenawa<tulisan>,tulisan>` — **tujuan:** menyalin string C
  dari penunjuk. **Hasil:** `Kasil(Ana(teks))`, `Kasil(OraAna)`
  untuk NULL, atau `Kliru(pesan)`. **Batas:** penunjuk harus benar
  menunjuk string C berakhiran NUL yang sah.
- `dadi_utuh32(utuh) -> utuh32`, `dadi_utuh8(utuh) -> utuh8`,
  `dadi_pecahan32(pecahan) -> pecahan32` — **tujuan:** mengubah nilai
  Jowo ke tipe FFI yang lebih kecil. **Hasil:** nilai tipe tujuan.
  **Kesalahan umum:** nilai di luar jangkauan tipe tujuan tidak
  menjadi lebih aman hanya karena dikonversi; periksa jangkauan di
  kode sendiri.
- `utuh32_dadi_utuh(utuh32) -> utuh`,
  `utuh8_dadi_utuh(utuh8) -> utuh`,
  `pecahan32_dadi_pecahan(pecahan32) -> pecahan` — **tujuan:**
  mengubah hasil FFI kembali ke tipe Jowo biasa, misalnya
  `utuh32_dadi_utuh(getpid_c()) > 0`. **Hasil:** nilai Jowo biasa.

### Callback

`ffi_daftar_bali(cekelan)` menghasilkan (penunjuk trampolin,
penunjuk konteks); cekelan 0–2 parameter `penunjuk`, kembali
`kosong`/`utuh32`/`bolean`. Konteks boleh di argumen C ke-1..ke-4;
cekelan menerima `(0,0)`/`(arg1,konteks)`/`(arg1,arg2)`/`(arg1,arg2)`
menurut posisi. Konteks tombstone permanen: tidak
dibebaskan dan tidak dipakai ulang (bocor terbatas setiap
pendaftaran, anti use-after-free/ABA). `ffi_batal_bali` memvalidasi
daftar; sesudah batal callback tidak memanggil cekelan dan memberi
peringatan stderr sekali (konteks asing juga);
`ffi_bali_aktif` memeriksa keadaan. Tanpa destroy-notify khusus,
thread asing belum aman, galat runtime callback trap keluar 101 dan
tidak unwind melewati C. GTK Xvfb terbukti: klik pertama
`callback-mlaku`, batal true, klik kedua tidak memanggil,
`gtk-rampung`.

### Bukti Tahap 2A

`uji/ffi_e2e.py` 21/21 lulus di VM x86_64: libc, libm pecahan,
SQLite dinamis bind berparameter (Arin/17), dlopen builtin+galat,
runtime contoh, statis tetap, PATH jebakan rustc/cc/gcc/clang/as/ld,
ELF dinamis/deterministik/statis tanpa interp, Hansip
printf/jalur/system, backend Rust menolak FFI, dinamis gagal jelas,
GTK callback Xvfb, RSS stabil. Regresi 7 suite lulus: cli, hansip,
backend_asli, ffi, modul_ringkas, struktur_pustaka, njero (sebagian
webkit/mingw dilewati dengan alasan). Contoh `uji/fixtures/contoh-lama/ffi_libc`,
`ffi_sqlite`, `ffi_gtk`, `runtime_asli` jalan x86_64 (GTK Xvfb).
Aarch64 `ffi_libc`/`ffi_sqlite` jalan qemu-aarch64 sysroot glibc ARM;
variadic/GTK aarch64 belum. HP/PC Windows belum terbukti untuk
Tahap 2A; bukti PE Windows (Wine) dan batas v0.5.1 ada di
[Backend PE Windows](#backend-pe-windows-v050--v051).
