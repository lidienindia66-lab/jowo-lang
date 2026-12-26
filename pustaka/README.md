# Pustaka Jowo

> Catatan versi: dokumen ini mengikuti Jowo v0.38.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


> Keadaan sekarang: tiga belas modul utama (`web`, `gui`,
> `data`, `sistem`, `media`, `layanan`, `webkit`, `webview2`,
> `trapan`, `skrip`, `laras`, `gpu` sejak v0.46.0, dan `zstd`
> sejak v0.48.0), seluruh pustaka 63 berkas `.jowo`. Modul
> `zstd` memanggil pustaka Zstandard sistem (`libzstd.so.1`
> di Linux, `libzstd.dll` di Windows) lewat FFI di dalam
> `bebaya`; pustaka itu tidak dibundel, dan bila tidak ada
> program mendapat galat yang jelas, bukan berhenti
> mendadak. Riwayat status v0.18.2 di bawah ini adalah
> catatan masanya: sembilan modul utama dan 42 berkas. Deklarasi tetap satu
> sumber di `pustaka/*/utama.jowo` — `gui` 158, `webkit` 62,
> `webview2` 20, `trapan` 13 API — dan logika backend aslinya
> Jowo di berkas `asli*.jowo` tiap paket (Tahap 3A–3E selesai
> sejak v0.10.0; mode trapan `tp_*` di `webkit/asli.jowo`
> Linux dan `webview2/asli.jowo` Windows). Backend asli adalah
> bawaan sejak v0.14.0 dan kompiler utama `jowo` ditulis serta
> dibangun Jowo (bootstrap gen2=gen3 terbukti VM Linux x86_64);
> saat itu `--backend=rust` masih mode kompatibilitas lewat
> `jowo-rust` + rustc — dihapus di v0.34.0. GTK/Win32/WebKitGTK/WebView2 COM tetap
> pustaka sistem; mesin browser tidak dibuat sendiri, TLS
> tidak dilemahkan, tidak ada MITM/CA khusus. Trapan Windows
> butuh WebView2 Runtime + loader dan belum didukung tanpa WebView2 Runtime; trapan Linux berat di proot. Folder `pustaka/`
> wajib satu versi dengan binari `jowo`. v0.18.2 perombakan IDE
> (kaca teal glossy, struktur inti/tampilan/src/data), pustaka
> tidak berubah dari v0.18.0.
> Rincian rilis di catatan rilis versi itu dan
> catatan rilis versi itu; riwayat Tahap 3E v0.10.0 (41
> berkas, delapan modul) ada di catatan versi itu dan di bawah.

Folder `pustaka/` wajib di samping binari `jowo` (atau ditunjuk
`JOWO_PUSTAKA`). Jangan pisahkan keduanya: tanpa folder ini modul baku
tidak ketemu. Pengguna cukup menulis nama modulnya — jalur berkas di
bawah urusan kompiler, bukan kode pengguna:

```jowo
nganggo web
nganggo data
```

Penjelasan baris per baris:

- `nganggo web` — mengimpor modul utama `web` (framework web).
- `nganggo data` — mengimpor modul utama `data` (olah data).

**Jowo v0.2.0** (*Jowo, ditempa kaya wojo*) adalah rename final dari
Wojo v0.1.5: binari `jowo`/`jowo.exe`, editor `jowo-editor`, env
`JOWO_*` (fallback `WOJO_*` hanya kompatibilitas), dan folder
`pustaka/` ini wajib satu versi dengan binarinya — jangan campur
pustaka Wojo/Jawascript lama dengan binari versi lain atau sebaliknya.
Sintaks/modul/API selain nama tidak berubah dari Wojo v0.1.5.
Rincian rilis dan kompatibilitasnya di catatan rilis versi itu
di akar pohon/paket.

Sejak Wojo v0.1.3 pustaka dirapikan jadi paket. Di Wojo v0.1.4 tanda tangan API
`gui`/`webkit`/`webview2` sekarang terlihat di berkas pustakanya
sendiri, ada tiga komponen GUI Jowo, runtime berada di `native/` di
pohon sumber, dan modul utama menjadi delapan dengan browser Windows
`webview2`. Di Wojo v0.1.5 (tetap di Jowo v0.2.0) GUI Win32 jalan 121 dari 156 API yang sama
(tab/pohon/paned/RichEdit/subset CSS; 35 sisa gagal jelas, WINDOWS.md).
Di Jowo v0.2.2 (untuk Kasir Windows v1.1.0) `gui` menjadi 158 API — `busak_kelas(id, kelas)` melepas
kelas CSS dan `tombol_kapencet()` membaca id tombol terakhir
diklik supaya satu callback bersama bisa membedakan slot — Win32
jalan 123/158, dan subset CSS Win32 opt-in tombol/tandha memakai
`border`/`border-bottom`/`border-color`/`border-radius`/
`text-align` dari CSS yang sama dengan GTK (di GTK `text-align`
dibaca runtime sendiri karena bukan properti GTK3), `atur_isi`
kini juga mengganti tulisan tombol (chip dinamis; tombol_ikon
tooltip-nya) di GTK/Win32, dan halaman GTK yang disembunyikan
sebelum `mlaku()` tidak lagi menggelembungkan jendela awal)
dan `sistem` mendapat empat API jalur (`ing_windows`, `dalan_mutlak`,
`dalan_kanonik`, `dalan_padha`) plus Job Object Windows; source editor
yang sama jalan di Wine, bukan PC. Nama `nganggo` lama dan
semua nama lama tetap sama. Di Jowo v0.3.0 Tahap 1A `layanan`
mendapat API portabel kripto/WebSocket klien/HTTP aman/OAuth2
(Linux saja, Windows ditolak jelas, JWT belum ada;
`LAYANAN-KRIPTO-WEBSOCKET-OAUTH2.md`) dan backend asli opt-in
`--backend=asli` subset inti Linux tanpa rustc (backend bawaan
rust; `ABI-BACKEND-ASLI.md`). Di Jowo v0.4.0 Tahap 2A backend asli
Linux mendapat FFI C-ABI pengguna (`njero "soname":`/`njero dinamis`,
callback) dan sebagian runtime baru (Unicode/tanggal/socket TCP
IPv4/proses tanpa shell; catatan rilis versi itu), tetapi pustaka
baku ini tidak berubah susunannya saat itu: `gui` penuh/`webkit`/
`webview2`/`layanan`/web/bebarengan/media/JSON-papan belum pindah
ke backend asli (contoh GTK FFI langsung ke libgtk-3 bukan
`nganggo gui` penuh), dan blok `njero _gui:` pustaka baku tetap
beda dari fungsi FFI pengguna di berkas program sendiri.
JSON-papan, tanggal, dan Unicode pindah kemudian di v0.6.0
Tahap 3A; sistem/proses/media pindah di v0.7.0 Tahap 3B;
web/HTTP/TCP pindah di v0.8.0 Tahap 3C; layanan pindah di
v0.9.0 Tahap 3D; GUI/WebKit/WebView2 pindah di v0.10.0 Tahap
3E; susunan pustaka menjadi 41 berkas `.jowo` dan Tahap 3
selesai (sejak v0.18.0 menjadi 42 berkas dengan
`trapan/utama.jowo`, sembilan modul utama).

## Paket dan modul utama

Satu folder per kebutuhan, pintu masuknya `utama.jowo`:

- `web/utama.jowo` — satu framework web, plus berkas paketnya sendiri
  di folder yang sama: `web/html.jowo`, `web/css.jowo`,
  `web/javascript.jowo`, `web/situs.jowo`, dan sejak v0.8.0
  Tahap 3C logika backend asli `web/asli.jowo` +
  `web/ts_asli.jowo`. Berkas-berkas itu bukan modul yang diimpor
  pengguna langsung dengan jalur; `nganggo web` meneruskannya
  sebagai `web.html_…`, `web.css_…`, `web.js_…`, dan
  `web.rute_…`.
- `gui/utama.jowo` plus `gui/komponen.jowo`, `gui/asli.jowo`,
  dan `gui/asli_windows.jowo`; `data/utama.jowo`,
  `sistem/utama.jowo`, `media/utama.jowo`, `layanan/utama.jowo`,
  `webkit/utama.jowo` plus `webkit/asli.jowo`,
  `webview2/utama.jowo` plus `webview2/asli.jowo`, dan sejak
  v0.18.0 `trapan/utama.jowo` (tanpa berkas `asli` sendiri:
  badan backend aslinya mode `tp_*` di `webkit/asli.jowo` dan
  `webview2/asli.jowo`), ditambah `skrip/utama.jowo`,
  `laras/utama.jowo`, `gpu/utama.jowo` beserta berkas
  platformnya, dan `zstd/utama.jowo` beserta berkas
  platformnya. Tiga belas modul utama; seluruh pustaka
  63 berkas `.jowo` (termasuk
  `data/papan.jowo`, `data/asli.jowo`, `sistem/asli.jowo`,
  `media/asli.jowo`, `web/asli.jowo`, `web/ts_asli.jowo`, empat
  berkas `layanan/*asli.jowo`, empat berkas logika Tahap 3E
  di atas, dan `trapan/utama.jowo`).
- Paket `webview2/` juga memuat `loader/x64/WebView2Loader.dll`
  resmi Microsoft beserta `LICENSE.txt`, `NOTICE.txt`, dan `webview2/loader/x64/ASAL.md`
  (versi, URL NuGet resmi, dan hash). Itu hanya loader x64, bukan
  Microsoft Edge WebView2 Runtime Evergreen; Runtime harus terpasang
  di Windows pengguna.

Kompiler memetakan nama utama secara eksplisit ke
`pustaka/<nama>/utama.jowo`. Tidak ada pencarian coba-coba dan tidak
ada fallback ke susunan datar lama (`pustaka/<nama>.jowo` sudah tidak
ada), jadi instalasi lama yang tercampur gagal dengan pesan yang
menyebut jalur baru yang hilang.

## Nama lama: `lawas/`

Empat belas nama lama tetap jalan persis, di `pustaka/lawas/<nama>.jowo`:
`html`, `css`, `javascript`, `situs`, `http`, `socket`, `jagad_maya`,
`pandeleng`, `dhata`, `json`, `unicode`, `proses`, `tanggal`,
`gambar_swara`. Kode baru sebaiknya memakai modul utama, tetapi kode
lama tidak perlu diubah.

Jujur soal isinya: tidak semuanya shim tipis. `html`/`css`/
`javascript`/`situs` memang hanya meneruskan berkas paket `web/` yang
sama, `pandeleng` meneruskan paket `gui` yang sama, tetapi `http`,
`socket`, `jagad_maya`, `json`, `unicode`, dan
`tanggal` juga masih bahan yang diimpor modul utama sendiri (`web`
memakai http/socket/jagad_maya, `data` memakai json/unicode, `sistem`
memakai tanggal). Jadi folder `lawas/` bukan folder sampah yang aman
dibuang, dan berkas yang sama tidak dimuat dua kali walau nama utama
dan nama lama dipakai bersamaan.

## Extension native internal `_*`

Sebagian modul `.jowo` di sini mengimpor extension native internal kompiler
seperti `nganggo _gui` atau `nganggo _css`. Itu lapisan dalam kompiler
, bukan API pengguna: hanya boleh diimpor
dari berkas pustaka baku sendiri, dan ditolak dari kode pengguna.
Tulis nama bakunya tanpa `_`.

## Mana yang API-terlihat, mana yang internal

Jujur per paket, supaya berkas `.jowo` yang tipis tidak dikira
seluruh implementasinya:

- **`gui` API-terlihat dan logika backend aslinya Jowo.**
  `gui/utama.jowo` memuat blok `njero _gui:` berisi tanda tangan
  158 fungsi — itu satu-satunya sumber kebenarannya, dibaca
  kompiler, tanpa tabel salinan di kompiler. Nama baku di depan,
  `lawas <nama>` di akhir berarti nama lama tetap jalan dan
  itulah simbol runtime-nya. `gui/komponen.jowo` adalah logika
  yang memang bisa ditulis Jowo (`panyurung`, `isian_katandha`,
  `bilah_kahanan`; tanpa callback, karena callback native harus
  nama fungsi). Sejak v0.10.0 Tahap 3E badan backend asli
  ada di `gui/asli.jowo` (5.458 baris, GTK3 Linux) dan
  `gui/asli_windows.jowo` (6.772 baris, Win32, termasuk 35 API
  yang di backend Rust Windows gagal jelas) di atas pustaka
  sistem. (Riwayat: badan backend Rust lama
  `native/gui_linux.rs`/`native/gui_windows.rs` hanya di
  arsip oracle, tidak di source v0.34.0.) Karena komponen memanggil
  `_gui`, **`nganggo gui` di Linux menautkan GTK3 bila diimpor**,
  walau hanya membaca `gui.JEMBAR_BAKU` — GTK3 harus ada saat kompile,
  walau linker bisa membuang ketergantungannya dari binari yang tidak
  memanggil GUI sama sekali; membuang fungsi modul yang
  tidak dipakai (DCE) pekerjaan masa depan. Program tanpa GUI tetap
  tidak menautkan GTK.
- **`webkit` API-terlihat dan logika backend aslinya Jowo.**
  Blok `njero _webkit:` di `webkit/utama.jowo`, 62 fungsi;
  sejak v0.10.0 Tahap 3E badan backend asli di
  `webkit/asli.jowo` (4.281 baris) di atas WebKitGTK sistem
  (Linux saja, tanpa rustc), badan backend Rust lama (riwayat ≤v0.33.0, hanya di arsip oracle) dulu
  `native/webkit_linux.rs`. Tanpa komponen, jadi impor tanpa
  panggilan tidak menyisipkan runtime-nya. Di Windows ditolak
  mengarah `webview2`.
- **`webview2` API-terlihat dan logika backend aslinya Jowo.**
  Blok `njero _webview2:` di `webview2/utama.jowo`, 20 fungsi
  (19 sampai v0.2.0, ditambah `dialog_pesen` MessageBoxW
  sesudahnya supaya kegagalan Runtime/loader program browser
  yang diklik tampil sebagai dialog, bukan hilang diam-diam;
  `gui.dialog_pesen` tidak bisa dipakai karena `gui`+`webview2`
  ditolak dua putaran pesan); sejak v0.10.0 Tahap 3E badan
  backend asli di `webview2/asli.jowo` (1.808 baris) di atas
  WebView2 COM sistem (Windows x64 saja, tanpa rustc), badan
  backend Rust lama (riwayat ≤v0.33.0) dulu `native/webview2_windows.rs`. Tidak ada
  komponen `.jowo` pengisi. Impor tanpa panggilan tidak
  menyisipkan runtime dan tidak menyalin loader; program yang
  benar-benar memanggilnya membuat kompiler memeriksa hash
  loader+lisensi lalu menyalin `WebView2Loader.dll`,
  `WebView2Loader-LICENSE.txt`, dan `WebView2Loader-NOTICE.txt`
  ke samping `.exe` — juga untuk backend asli. Satu jendela
  browser per proses, tanpa tab/callback Jowo/DPI sendiri;
  contohnya `uji/fixtures/contoh-lama/browser_windows/utama.jowo`. Bukti sampai
  v0.10.0: cross-compile, Wine tanpa Runtime, dan mock loader
  COM untuk uji (webview2 52/52), bukan PC Windows, Runtime,
  atau situs sungguhan; di Windows Runtime tidak ada. Di Linux
  ditolak mengarah `webkit`.
- **`trapan` API-terlihat, badannya mode di paket webkit/webview2.**
  Blok `njero _trapan:` di `trapan/utama.jowo`, 13 fungsi
  (sejak v0.18.0, modul utama ke-9); tidak ada komponen `.jowo`
  dan tidak ada berkas `trapan/asli.jowo` — jujur lapisannya:
  badan backend asli adalah mode `tp_*` di
  `webkit/asli.jowo` (Linux, di atas logika `wk_*` WebKitGTK
  yang sudah terbukti) dan di `webview2/asli.jowo` (Windows,
  jendela Win32 tanpa toolbar di atas WebView2 COM sistem),
  (riwayat: cermin Rust lama `__trapan_*` hanya di arsip
  oracle).
  Satu kode pengguna yang sama persis di kedua platform;
  JavaScript hanya `window.jowo.timbali`/`rungokake`, perintah
  allowlist, aset folder lokal belum ditanam ke binari.
  Impor tanpa panggilan tidak menyisipkan runtime dan tidak
  menyalin `WebView2Loader.dll`; loader hanya disalin untuk
  program trapan/webview2 Windows yang benar-benar memanggil
  API-nya. Windows satu jendela trapan per proses di v0.18.0,
  butuh WebView2 Runtime dan belum didukung tanpa WebView2 Runtime;
  Linux butuh WebKitGTK 4.1 dan berat di proot. Sejak
  v0.19.0 `gui`+`trapan` boleh di Windows hanya berurutan
  (satu putaran pesan pada satu waktu, satu thread UI;
  `mlaku()` bersarang ditolak jelas); `trapan`+`webview2`
  tetap ditolak di Windows. Contohnya
  `uji/fixtures/contoh-lama/absensi_desktop/`, babnya
  `../dokumentasi/22-trapan-lintas-platform.md`.
- **`web` API-terlihat dan logika backend aslinya Jowo.**
  HTML/CSS/JavaScript/situs memang logika `.jowo` di paketnya.
  Sejak v0.8.0 Tahap 3C fungsi extension-nya satu sumber
  kebenaran di berkas `.jowo`: `_web` 7 di `lawas/jagad_maya.jowo`,
  `_socket` 9 di `lawas/socket.jowo`, `_http` 49 di
  `lawas/http.jowo`, `_situs` 13 di `web/situs.jowo`, `_css` 2 di
  `web/css.jowo`; tabel statis Rust terkait dihapus. Logika
  backend asli ada di `web/asli.jowo` (parser HTTP, rute, statis,
  unggahan, log, metrik, batas per-IP, putaran server, situs,
  cache CSS) dan `web/ts_asli.jowo` (`ts_` Node/Bun eksternal),
  di atas primitif `web_os_*` runtime tertanam; jalur asli tidak
  memakai berkas Rust lama mana pun. Batas lama backend asli
  (alamat IPv4/`localhost` tanpa DNS/IPv6, `poll` satu ulir)
  sudah digantikan server publik/async inti versi sesudahnya;
  lihat bab 24, 25, dan 28.
- **Data/sistem/media juga sudah pindah** (Tahap 3A/3B):
  fungsinya terlihat di berkas pustaka dan logika backend
  aslinya Jowo di `data/asli.jowo`, `sistem/asli.jowo`, dan
  `media/asli.jowo`.
- **Layanan sudah pindah** (Tahap 3D v0.9.0): fungsi 101 API
  di `layanan/utama.jowo`, logika backend asli Jowo di
  `layanan/asli.jowo`, `db_asli.jowo`, `sesi_asli.jowo`, dan
  `net_asli.jowo` di atas pustaka sistem (OpenSSL/libargon2/
  libsqlite3/libpq Linux; BCrypt/Schannel/`sqlite3.dll`
  Windows). Backend Rust lama (riwayat ≤v0.33.0) dulu memakai `native/layanan.rs`
  Linux. GUI/WebKit/WebView2 pindah kemudian di v0.10.0 Tahap
  3E, sehingga Tahap 3 selesai. Blok `njero` hanya untuk
  extension yang fungsinya memang satu sumber di pustaka,
  supaya tidak ada dua sumber kebenaran.

Blok `njero` hanya sah di tingkat atas berkas pustaka baku sendiri,
bukan kode pengguna, REPL, `-c`, atau stdin. Pustaka yang diutak-atik
— blok hilang, nama ganda, tipe di luar whitelist, fungsi tanpa
simbol runtime — gagal dengan pesan pustaka rusak, bukan menyalahkan
kode yang sedang dikompile. Bentuk persisnya di `../SPESIFIKASI.md` §10.

Hansip aman bukan berarti didukung target: `jowo hansip` tidak
memeriksa target, penolakan `webkit` di Windows (mengarah
`webview2`), `webview2` di Linux (mengarah `webkit`),
`gui`+`webview2` serta `trapan`+`webview2` di Windows
terjadi saat kompile (`gui`+`trapan` Windows sejak v0.19.0
boleh berurutan). (Riwayat: `--rust` lama hanya
mencetak kode sehingga melewati penolakan itu.
Ketersediaan di Windows diatur `../WINDOWS.md` di akar pohon/paket.
