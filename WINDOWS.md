# Jowo di Windows

> Catatan versi: dokumen ini mengikuti Jowo v0.38.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


## Ringkasan untuk pemula

Dokumen ini menjelaskan dukungan Windows pada Jowo.
Keadaan v0.34.0: backend asli satu-satunya backend untuk
target Windows x86_64 (PE), tanpa rustc; flag lama
`--backend=rust`/`--rust` adalah galat migrasi dan tidak ada
`jowo-rust` di paket. Kode `.jowo` yang sama dipakai di Linux
dan Windows: di Linux `nganggo gui` memakai GTK3, di Windows
Win32 asli; kamu tidak menulis kode Win32 sendiri. Modul
`layanan` jalan backend asli Windows (kripto BCrypt/CNG,
HTTPS Schannel, WebSocket, OAuth2, SQLite lewat `sqlite3.dll`
di samping `.exe`; Argon2id/PostgreSQL Windows ditolak
jelas). `webkit` di Windows ditolak mengarah `webview2`;
`webview2` butuh Microsoft Edge WebView2 Runtime dan belum
didukung di Windows. Catatan versi lama di bawah ini adalah
riwayat; bukti Wine/VM bukan bukti HP/PC.
Sintaks, kata kunci, nama API, pesan Hansip, dan contoh kode
Jowo tetap seperti aslinya; yang berbahasa Indonesia adalah
penjelasannya.

## Daftar isi

- [`jowo-ngarep` di Windows (Tahap 4A)](#jowo-ngarep-di-windows-tahap-4a)
- [Jowo v0.2.1: contoh siap klik](#jowo-v021-contoh-siap-klik-patch-sesudah-v020)
- [Jowo v0.2.2: perluasan GUI umum](#jowo-v022-perluasan-gui-umum-untuk-kasir-windows-v110)
- [Target yang didukung](#target-yang-didukung)
- [Di PC Windows (nanti): prasyarat persis](#di-pc-windows-nanti-prasyarat-persis)
- [Cross-compile dari Linux](#cross-compile-dari-linux)
- [Manifest dan ikon](#manifest-dan-ikon-ditanam-kompiler-tanpa-alat-luar)
- [API `gui` backend asli 158](#api-gui-backend-asli-158-riwayat-backend-rust-lama-123-jalan-35-belum)
- [Editor Jowo di Windows/Wine](#editor-jowo-di-windowswine-v015)
- [Modul non-GUI](#modul-non-gui)
- [Browser `webview2`](#browser-webview2-sejak-v014-tetap-eksperimental)
- [Hansip dan isi zip](#hansip-dan-isi-zip)


> **v0.5.0 Backend PE (19 Desember 2026):** `--backend=asli`
> target `x86_64-pc-windows-gnu` menulis PE32+ `.exe` sendiri
> tanpa rustc/cc/as/ld/link, cross dari Linux maupun oleh
> `jowo.exe` di Windows/Wine (tanpa `--target` di host
> Windows memilih PE). Subset inti + FFI DLL (`njero "….dll":`)
> + subset `nganggo gui` Win32; `layanan`/`webkit`/`webview2`
> dan gui di luar subset ditolak jelas, tidak jatuh diam-diam ke
> backend rust. Editor Windows Kompile/Lakokake memakai backend
> asli PE. Backend rust semua fitur tetap bawaan dan di Windows
> tetap butuh rustc gnu. Bukti Wine (`uji/backend_pe_e2e.py`);
> PC sungguhan belum terbukti. Rincian
> [CATATAN-JOWO-0.5.0.md](CATATAN-JOWO-0.5.0.md).
>
> **v0.5.1 (19 Desember 2026)** adalah patch kecil di atas v0.5.0
> tanpa perubahan sintaks/API: memperbaiki pemuatan DLL pengguna
> (mis. `sqlite3.dll`) yang ditaruh di samping `.exe` hasil backend
> asli. Pemilik melaporkan di Windows kompile backend asli berhasil
> dan FFI konsol mengeluarkan `42 9 true`, tetapi `sqlite3.dll` di
> folder yang sama gagal dimuat; sebabnya bug runtime v0.5.0 (tanda
> `LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR` untuk nama DLL pendek membuat
> `LoadLibraryExW` galat 87), bukan nama/arsitektur berkas pemilik.
> Perbaikannya memakai `APPLICATION_DIR|SYSTEM32` untuk DLL pengguna
> (DLL sistem tetap System32 saja, folder kerja tetap tidak dicari).
> Bukti v0.5.1 baru Wine/VM/qemu; PC Windows
> sungguhan untuk v0.5.1 **belum** terbukti. Paket v0.5.0 jangan
> dipakai lagi untuk FFI DLL pengguna. Rincian
> [CATATAN-JOWO-0.5.1.md](CATATAN-JOWO-0.5.1.md).
>
> **v0.5.2 (19 Desember 2026)** menyamakan batas waktu
> `sistem.lakokake` backend asli PE ke kontrak publik: `wates_detik`
> 1..3600 **detik** dan `wates_bita` 1024..16 MiB, sama seperti
> backend Rust. Sebelumnya runtime PE salah membacanya sebagai
> milidetik. Program lama yang menulis `5000` untuk maksud 5 detik
> harus diubah menjadi `5`; `5000` kini ditolak `-1`. Bukti v0.5.2
> baru VM/Wine/qemu; PC sungguhan belum terbukti. Pakai
> paket v0.5.2. Rincian
> [CATATAN-JOWO-0.5.2.md](CATATAN-JOWO-0.5.2.md).

> **v0.11.0 Tahap 4A (19 Desember 2026):** front-end kompiler
> ditulis Jowo (`kompiler/*.jowo`, 4.317 baris) menjadi binari
> pendamping `jowo-ngarep`, dikompile kompiler v0.10.0 backend
> asli tanpa `rustc`. Sintaks/API Windows tidak berubah dan
> kompiler utama `jowo.exe` masih Rust. `jowo-ngarep.exe` untuk
> Windows dibangun dari source dengan pola `--target
> x86_64-pc-windows-gnu` backend asli yang sudah ada, tetapi
> belum terbukti di PC Windows; bukti awal baru Linux
> x86_64 VM (halo, editor 6 modul/6.323 simpul, impor `gui`,
> berkas pustaka terbesar `--siji-berkas`). Paket v0.11.0
> menyusul. Rincian
> [CATATAN-JOWO-0.11.0.md](CATATAN-JOWO-0.11.0.md).
>
> **v0.10.0 Tahap 3E (19 Desember 2026):** GUI dan WebView2
> Windows pindah ke logika backend asli Jowo
> (`pustaka/gui/asli_windows.jowo` 6.772 baris Win32,
> `pustaka/webview2/asli.jowo` 1.808 baris WebView2 COM; bersama
> GUI/WebKit Linux total 18.319 baris). Deklarasi tetap satu
> sumber `gui` 158 dan `webview2` 20 API di `pustaka/*/utama.jowo`,
> API publik tidak berubah. Backend asli PE kini mengompile
> `gui` 158 API — termasuk 35 API yang di backend Rust Windows
> gagal jelas — dan `webview2` tanpa rustc; loader WebView2
> disalin di samping `.exe` juga untuk backend asli. Backend
> Rust tetap bawaan/fitur penuh Win32 123/158. Editor yang sama
> dikompile backend asli PE (ukuran awal 960x620) dan kasir
> Windows backend asli PE tampil di Wine; screenshot di
> `uji/bukti-tahap3e/`. Bukti baru VM/Xvfb/Wine; PC
> Windows, dan WebView2 Runtime/situs sungguhan belum terbukti.
> Rincian [CATATAN-JOWO-0.10.0.md](CATATAN-JOWO-0.10.0.md).
>
> **v0.9.0 Tahap 3D (19 Desember 2026):** `layanan` pindah ke
> logika backend asli Jowo; backend asli PE memakai
> BCrypt/Schannel/SQLite DLL untuk kripto/HTTPS/WebSocket/HTTP
> aman/OAuth2, Argon2id/PostgreSQL Windows ditolak jelas.
> Rincian [CATATAN-JOWO-0.9.0.md](CATATAN-JOWO-0.9.0.md).

Kode pengguna tidak berubah: program `.jowo` yang sama, `nganggo gui`
yang sama. Di Linux runtime GUI-nya GTK3 asli; di Windows runtime
GUI-nya **Win32 asli** (FFI langsung ke user32/gdi32/comctl32/
comdlg32/shell32, Unicode, tanpa GTK, tanpa WebKit, tanpa crate).
Pengguna tidak menulis `win32.CreateWindow` sendiri.

**Jowo v0.2.0** (*Jowo, ditempa kaya wojo*) adalah rename final dari
Wojo v0.1.5 atas keputusan pemilik 17 Desember 2026: `jowo.exe`,
`jowo-editor.exe` di akar zip Windows bersama `pustaka/` satu versi,
env `JOWO_*` (env `WOJO_*` hanya fallback kompatibilitas), cache
`%LOCALAPPDATA%\jowo\cache`, ikon J baja berpamor, API
`warnani_jowo`. Sintaks/modul/API selain nama tidak berubah: Win32
tetap 121/156 dengan 35 sisa gagal jelas, `webview2` tetap
eksperimental dan belum terbukti situs/PC Windows, kompile
`.jowo` baru di Windows tetap butuh `rustc` toolchain gnu, dan Jowo
v0.2.0 belum lepas Rust ([RENCANA-LEPAS-RUST.md](RENCANA-LEPAS-RUST.md)). Profil WebView2 lama
`wojo` dipindah ke `jowo` hanya bila profil baru belum ada. Paket/
skrip Wojo lama jangan dipakai untuk v0.2.0. Rincian rilis di
[CATATAN-JOWO-0.2.0.md](CATATAN-JOWO-0.2.0.md); blok riwayat di bawah adalah catatan Wojo
v0.1.0–v0.1.5 apa adanya, bukan klaim baru v0.2.0.

## `jowo-ngarep` di Windows (Tahap 4A)

`jowo-ngarep` adalah binari pendamping front-end kompiler yang
ditulis Jowo sejak v0.11.0 Tahap 4A (lexer, parser, pemuat
modul, diagnostik/Bosok, registry `njero`, validasi FFI;
`kompiler/*.jowo` 4.317 baris). Ia hanya memeriksa dan mengurai
program — tidak membuat `.exe`, tidak menggantikan
`jowo.exe hansip` (Hansip/typeck masih Rust, rencana Tahap 4B).
Paket v0.11.0 tersedia termasuk jowo-ngarep.exe; ia juga bisa
dibangun sendiri dari source.

Membangunnya untuk Windows dari Linux (cross-compile, pola
`--target` backend asli yang sudah ada), dari akar source
memakai kompiler lama v0.10.0 (`jowo` dan `pustaka/` satu versi
bersama) tanpa `rustc`:

```bash
jowo --backend=asli --target x86_64-pc-windows-gnu -o jowo-ngarep kompiler/utama.jowo
```

Hasilnya `jowo-ngarep.exe`. Di host Windows, backend
asli tanpa `--target` memilih PE, jadi dari folder source:

```powershell
.\jowo.exe --backend=asli -o jowo-ngarep kompiler\utama.jowo
.\jowo-ngarep.exe --version
.\jowo-ngarep.exe priksa contoh\halo.jowo
```

Cara memakai di Windows sama seperti Linux:

```powershell
.\jowo-ngarep.exe priksa <berkas.jowo> [--ringkes|--ast|--token] [--siji-berkas]
.\jowo-ngarep.exe --help
.\jowo-ngarep.exe --version
```

`priksa` menampilkan ringkasan AST deterministik (bawaan),
pohon AST (`--ast`), atau daftar token (`--token`) untuk
program beserta modul yang diimpor; `--siji-berkas` hanya
lex+parse satu berkas tanpa pemuat modul. `--version`
melaporkan 0.11.0. Kode metu: 0 kasil, 1 kode ditolak Bosok, 2
galat lingkungan/argumen. Ia program konsol: jalankan dari
PowerShell/terminal Windows supaya keluarannya terlihat, bukan
diklik dua kali.

Jujur soal bukti: `jowo-ngarep` terverifikasi awal baru di
Linux x86_64 VM (ukuran binari Linux 1.192.160 byte; `priksa`
editor sekitar 0,9 detik, berkas pustaka terbesar sekitar 6,2
detik, lawan Hansip Rust editor sekitar 0,03 detik).
`jowo-ngarep.exe` hasil perintah di atas mengikuti pola target
PE backend asli yang sudah ada, tetapi **belum terbukti**
dijalankan di Windows atau PC Windows sungguhan. Peta Tahap
4A–4D (Hansip/typeck 4B, backend asli ELF/PE ditulis Jowo 4C,
CLI/editor/alat + bootstrap stage1/2/3 identik 4D) ada di
[RENCANA-LEPAS-RUST.md](RENCANA-LEPAS-RUST.md) dan
[dokumentasi/kompiler-bootstrap.md](dokumentasi/kompiler-bootstrap.md).

## Jowo v0.2.1: contoh siap klik (patch sesudah v0.2.0)

Laporan pemilik 18 Desember 2026 dari HP-nya:
`gui_jowo.exe` jalan normal, sedangkan `halo.exe` dan
`browser_windows.exe` langsung keluar begitu diklik. Sebabnya beda
dan keduanya bukan crash Win32:

- **`gui_jowo.exe` normal adalah bukti Win32 di Windows** untuk
  jendela/kontrol `gui` yang dipakainya (menu, tabel, pilihan,
  isian angka, centhang, papan tulisan, dialog). Itu bukti contoh
  itu di Windows, bukan bukti semua 121 API Win32, bukan PC
  Windows, dan bukan bukti browser.
- **`halo.exe` memang program konsol.** Source-nya
  `uji/fixtures/contoh-lama/halo.jowo`: mencetak `Sugeng rawuh, donya!`, `Halo, Arin`,
  `10 + 32 = 42`, lalu selesai — jendela konsolnya ikut tutup
  begitu diklik dua kali. Contoh konsol itu dipertahankan untuk
  CLI/uji (jalankan dari PowerShell/terminal supaya keluarannya
  terlihat). Untuk diklik, contoh barunya
  **`uji/fixtures/contoh-lama/halo_windows/utama.jowo`**: hasil yang sama di jendela
  GUI native (`jendela`, `judhul`, `tandha`, `tombol` Tutup,
  `mlaku`, `tutup` — semua jalan di Win32 maupun GTK) dan menunggu
  sampai ditutup pengguna, tidak keluar sendiri. Kompile:
  `jowo uji/fixtures/contoh-lama/halo_windows/utama.jowo -o halo_windows --target x86_64-pc-windows-gnu`
  menjadi `halo_windows.exe`.
- **`browser_windows.exe` berhenti karena prasyaratnya tidak ada.**
  Browser itu butuh Microsoft Edge WebView2 Runtime Evergreen
  terpasang di Windows sungguhan plus `WebView2Loader.dll` di
  samping `.exe`-nya; Runtime tidak dibundel Jowo dan **browser ini
  belum didukung tanpa WebView2 Runtime**. Dulu kegagalan itu hanya ditulis ke
  stderr lalu `metu(1)`, jadi dari klik kelihatan hilang diam-diam.
  Sekarang semua kegagalan contoh browser (prasyarat Runtime/loader,
  jendela, `bukak`, `mlaku`) menampilkan **dialog Win32 bahasa
  Indonesia** dulu — menyebut kebutuhan Runtime, URL resminya,
  loader di samping `.exe`, dan bahwa tanpa WebView2 Runtime belum didukung —
  baru keluar kode 1; pesan yang sama tetap ditulis ke stderr untuk
  log. Dialognya API baru **`webview2.dialog_pesen(judhul, pesen)`**
  (MessageBoxW modal, OK, ikon galat; induk jendela browser bila
  masih hidup, selain itu tanpa induk). API itu terpaksa ditambah di
  modul `webview2` — satu-satunya penambahan API di patch ini,
  19 menjadi 20 — karena `gui`+`webview2` ditolak kompiler (dua
  putaran pesan Win32), jadi `gui.dialog_pesen` tidak bisa dipakai
  program browser; melonggarkan larangan itu jauh lebih besar
  risikonya daripada satu dialog modal di runtime yang sudah punya
  jendelanya sendiri. Semantik/API lama tidak berubah.

Status bukti patch ini apa adanya: Hansip/Rapikake/Peling lulus,
`halo_windows.exe` dan `browser_windows.exe` baru ter-cross-compile
PE32+ x86-64 (browser mengimpor `MessageBoxW` dari USER32), dan kode
halo yang sama membuka jendela GTK di Linux/Xvfb dan menunggu
(`screenshot/halo-jowo-linux-xvfb.png`). **Belum** Wine (tidak ada
di VM saat patch dibuat; uji Wine-nya sudah disiapkan di
`uji/windows_e2e.py` dan `uji/webview2_e2e.py`), **belum** terbukti di PC Windows
untuk binari baru ini, belum PC Windows. Paket v0.2.0 yang sudah
terbit tidak diubah; memasukkannya ke paket patch/0.2.1 keputusan
koordinator rilis (daftar perubahan paket di
[CATATAN-PATCH-WINDOWS-KLIK.md](CATATAN-PATCH-WINDOWS-KLIK.md)).

## Jowo v0.2.2: perluasan GUI umum (untuk Kasir Windows v1.1.0)

Di Jowo v0.2.2, `gui` naik 156 menjadi **158 API** dan
Win32 jalan **123 dari 158** (35 sisa yang sama tetap gagal jelas).
Paket v0.2.2 di [CATATAN-JOWO-0.2.2.md](CATATAN-JOWO-0.2.2.md); angka v0.1.5/v0.2.0 di
riwayat bawah tetap angka rilis itu.

- **`gui.busak_kelas(id, kelas) -> bolean`** — melepas kelas
  yang dipasang `atur_kelas` (kelas `jowo-*` sekalian alias lama
  `wojo-*`/`jawa-*`/`jawac-*`), lalu widget digambar dan ditata
  ulang, di Win32 maupun GTK. Id tidak ada atau nama kelas tidak
  sah (bukan 1..=64 karakter/angka/`-`/`_`) mengembalikan `salah`;
  kelas sah yang memang tidak ada tetap `bener` (idempoten, persis
  `atur_kelas` dobel). Kelas bawaan `jowo-*` juga bisa dilepas.
- **`gui.tombol_kapencet() -> tulisan`** — id tombol terakhir yang
  diklik (`tombol`/`tombol_ikon`, termasuk `nutul()` dan papan
  ketik), `""` sebelum ada klik. Id dicatat sebelum callback
  pengguna jalan dan mutex registry tidak dipegang saat callback
  jalan, jadi satu callback bersama bisa membedakan slot dan
  `nutul()` nested di dalam callback tidak deadlock. Nested
  mengubah id terakhir dan **tidak** dikembalikan ke tombol luar
  sesudahnya — simpan dulu bila masih dibutuhkan. Item menu dan
  callback lain tidak mengubahnya.
- **Subset CSS opt-in tombol/tandha** — `border`,
  `border-bottom`, `border-color`, `border-radius`, dan
  `text-align` kini dipakai Win32 untuk tombol (termasuk ikon) dan
  label, dari CSS yang sama dengan GTK. Tanpa properti baru itu
  rupa lama persis. Rincian persis di bagian subset CSS di bawah.
  Jujur soal GTK: border/radius memang CSS GTK asli, tetapi
  `text-align` **bukan** properti GTK3 (diperingatkan dan
  diabaikan GTK), jadi runtime Linux membacanya sendiri untuk
  tombol/tandha — pemilih terakhir `label`/`button` (atau tanpa
  jenis) berkelas, tanpa semu/id/atribut, leluhur diabaikan —
  dan mencopot upomonya dari CSS yang diberikan ke GTK
  supaya tidak ada peringatan. Satu CSS yang sama jalan di
  keduanya.
- **`gui.atur_isi(id, teks)` untuk tombol** — di Win32 maupun GTK
  tulisan tombol biasa kini bisa diganti sesudah dibuat (chip
  kategori dinamis) dan ukurannya ditata ulang mengikuti tulisan
  baru; `gui.isine(id)` membacanya kembali. Untuk `tombol_ikon`
  yang diganti tooltip-nya, ikon tetap. Id tidak ada/jenis lain
  tetap `salah`. Di GTK, widget yang disembunyikan
  `atur_katon(false)` sebelum `mlaku()` kini diberi `no-show-all`
  sebelum jendela ditampilkan, jadi ukuran jendela awal tidak
  lagi ikut menghitung isi halaman tersembunyi; halaman itu
  tetap bisa ditampilkan `atur_katon(true)` sesudahnya.

> **Bukti Win32 adalah cross-compile dari Linux + Wine di Xvfb,
> bukan PC Windows sungguhan.** Pengguna belum punya PC, jadi belum
> ada yang boleh mengklaim lebih. Rupa, huruf, dan perilaku kontrol
> bisa berbeda di Windows 10/11 sungguhan. Angka v0.1.0 di
> `CATATAN-WOJO-0.1.md` tetap angka rilis itu; pohon v0.1.1: hansip
> 69/69, editor 197, `cargo test` 9/9, regresi 46 lulus, 0 gagal,
> 0 dilewati (VM/Xvfb/qemu/Wine/PostgreSQL sesuai suite-nya), dan
> sesudah penyesuaian `jowo uji` hansip diverifikasi lagi 69/69 +
> proyek. Paket final terpisah dan tidak diklaim terverifikasi di
> sini. Perubahan v0.1.1 di `CATATAN-WOJO-0.1.1.md` dan
> SPESIFIKASI §12a: gerbang **Hansip** (pemuat sintaks/modul,
> nama/impor+tipe, ownership/pinjam, codegen in-memory, peling
> bocor) sebelum `rustc`/binari, dengan batasan target/ikon
> diperiksa sebelum gerbang saat kompile; `jowo hansip`
> berkas/proyek/`-` memeriksa tanpa binari, `rustc`, dan cache, dan
> tidak memeriksa target/pustaka sistem. Galat kode diawali persis
> `Bosok! Kode mu bosok!` (kategori, lokasi, cuplikan, Sebabe,
> Ndandani); target tak didukung, pustaka hilang, dan galat
> lingkungan lain bukan Bosok. Galat sisa `rustc` ditangkap dan
> dibungkus dengan Detail rustc aslinya. Peling bocor hanya pola
> wadah di `nalika bener` yang dibatasi persis di §12a, bukan jaminan
> semua bocor terdeteksi. Prasyarat Windows di bawah sama seperti
> v0.1.0. Pohon v0.1.2 (16 Desember 2026, VM yang sama):
> regresi penuh 47 lulus, 0 gagal, 0 dilewati dari 47, termasuk
> suite `windows` 38/38 yang benar-benar jalan — toolchain-nya
> `x86_64-w64-mingw32-gcc` di PATH dan Wine di
> `/usr/lib/wine/wine64` (catatan larian sebelumnya yang menyebut
> mingw/Wine tidak ada itu keliru), cross-compile + Wine di Xvfb,
> bukan PC Windows sungguhan. Suite itu tidak membuktikan cache
> gaya v0.1.2 sendiri di Windows (server ujinya tidak memakai
> `css_gaya`); benchmark v0.1.2 loopback Linux di
> `CATATAN-WOJO-0.1.2.md`, dan SHA-256 paket di
> `wojo-0.1.2-SHA256SUMS.txt` di samping paket. Label dan angka
> v0.1.2 itu tetap v0.1.2. v0.1.3 hanya merapikan `pustaka/` jadi
> paket modul utama ber-`utama.jowo` plus `lawas/` dengan resolver
> eksplisit tanpa fallback datar, semua nama `nganggo` sama, dan
> runtime native Rust/Win32 tetap extension internal kompiler;
> pemilik mengonfirmasi v0.1.2 di HP Redmi A5 lancar sekali tanpa
> kendala pada 16 Desember 2026 malam, tetapi v0.1.3 belum dicoba
> di HP dan PC Windows sungguhan tetap belum. Regresi pohon v0.1.3 di VM:
> `uji/kabeh.py` penuh 48 lulus, 0 gagal, 0 dilewati tingkat suite;
> jujurnya di awal larian itu WebKit/mingw/Wine/PostgreSQL belum ada
> di VM sehingga bagian internal terkait dilewati, lalu sesudah
> prasyarat tersedia suite itu diulangi — suite `windows` 38/38
> cross-compile + Wine di Xvfb (juga `cli` 78 OK termasuk WebKit
> native, `modul_ringkas` 30/30, `postgres` 48/48 sungguhan 16.16,
> `contoh_produksi` 18/18; 8 suite WebKit jalan di larian penuh,
> WebKitGTK 2.52.6), `struktur_pustaka` 41/41, `cargo test` 10/10.
> Itu cross-compile + Wine, bukan PC Windows sungguhan. Status
> verifikasi paket final dilaporkan bersama paketnya. Rincian struktur di
> `CATATAN-WOJO-0.1.3.md`, SHA-256 paket di
> `wojo-0.1.3-SHA256SUMS.txt` di samping paket. **v0.1.4:** upomo
> `njero` `gui` 156/`webkit` 62/`webview2` 19 terlihat di pustakanya,
> tiga komponen GUI Jowo, runtime di `native/`, modul utama kedelapan
> `webview2` (browser Microsoft Edge WebView2, eksperimental), dan
> zip Windows allowlist rapi — contoh Linux-saja (browser GTK, editor,
> hex editor, galeri, dasbor, layanan/produksi) tidak lagi ikut.
> Bukti WebView2: cross-compile, Wine tanpa DLL gagal jelas, DLL resmi
> tanpa Runtime `0x80070002` rapi, mock COM untuk uji 52/52 — **belum
> PC Windows, belum Runtime sungguhan, belum situs tampil**; pemilik
> belum punya PC, dan v0.1.3/v0.1.4 juga belum di HP (v0.1.2 lancar).
> Angka regresi final v0.1.4 di CATATAN-WOJO-0.1.4.md, SHA-256 paket
> di `wojo-0.1.4-SHA256SUMS.txt` di samping paket. **v0.1.5:** atas
> pilihan pemilik melengkapi Win32 supaya editor yang sama bisa jalan
> (bukan IDE Windows ringan terpisah) — GUI Win32 88 menjadi **121 dari
> 156** (tab dinamis digambar sendiri, pohon `SysTreeView32`, paned
> seret, papan RichEdit bernomor baris/pewarnaan, subset CSS nyata,
> ikon owner-draw; 35 sisa gagal jelas), empat API jalur `sistem`,
> `golek_program` sadar PATHEXT, Job Object, dan source editor yang
> sama persis jalan di Wine (`uji/editor_windows_e2e.py`). Tetap
> cross-compile + Wine di Xvfb: **bukan PC Windows, 
> bukan WebView2 sungguhan**; pemilik hanya punya HP Redmi A5, kode
> Rust terkompile dilaporkan jalan di perangkat pengguna HP-nya tetapi GUI/IDE
> Jowo di sana belum, dan v0.1.3/v0.1.4/v0.1.5 belum di HP (v0.1.2
> lancar). Angka regresi final v0.1.5 di CATATAN-WOJO-0.1.5.md,
> SHA-256 paket di `wojo-0.1.5-SHA256SUMS.txt` di samping paket.
> Dokumen ini yang mengatur ketersediaan modul/API di Windows.

## Target yang didukung

Satu saja: **`x86_64-pc-windows-gnu`** (Windows 64-bit AMD64).

- **MSVC (`x86_64-pc-windows-msvc`) ditolak jelas.** Target
  Windows hanya x86_64 PE yang ditulis backend asli sendiri;
  tidak perlu Visual Studio, MinGW, rustc, atau windres.
- **ARM64 Windows dan 32-bit ditolak jelas** juga.
- `.exe` hasil kompile hanya mengimpor DLL sistem Windows
  (KERNEL32, USER32, GDI32, COMCTL32, comdlg32, SHELL32, bcrypt,
  WS2_32, msvcrt, ntdll, USERENV, bcryptprimitives,
  api-ms-win-core-synch). Tidak ada DLL mingw yang harus dibundel.

## Di PC Windows (nanti): prasyarat persis

1. `jowo.exe` + folder `pustaka/` utuh satu versi di sampingnya
   (paket modul utama ber-`utama.jowo`, `pustaka/lawas/`, dan
   `pustaka/README.md`; 8 modul utama, 41 berkas `.jowo`
   termasuk logika backend asli Tahap 3 dan loader WebView2),
   sama seperti Linux. Paket Windows v0.10.0 bernama
   `jowo-windows-amd64-v0.10.0.zip` . Resolvernya eksplisit tanpa fallback
   datar, jadi pustaka lama di samping `jowo.exe` baru gagal
   jelas.
2. Tidak perlu Rust/rustc/Cargo sama sekali: backend asli
   satu-satunya backend dan menulis `.exe` sendiri. Flag lama
   `--backend=rust`/`--rust` memberi galat migrasi.
3. Tidak perlu yang lain untuk CLI/data/web/GUI: manifest dan ikon
   ditanam kompiler sendiri (di bawah). `media` butuh `ffmpeg.exe`
   di PATH yang dipasang sendiri; TypeScript di `web` butuh Node.js
   atau Bun di PATH.

Lalu, dari PowerShell di folder program:

```powershell
.\jowo.exe --version
.\jowo.exe halo.jowo
.\jowo.exe halo.jowo -o halo
.\halo.exe
.\jowo.exe contoh\gui_jowo\utama.jowo -o barang --ikon aset\jowo-icon-256.png
.\barang.exe
```

Penjelasan perintah satu per satu:

- `.\jowo.exe --version` — tujuan: memastikan kompiler jalan dan
  melihat versinya. Hasil: nomor versi tercetak. Kesalahan umum:
  folder `pustaka/` tidak di samping `jowo.exe` (baru terasa saat
  mengompile program yang memakai modul), atau berkas belum diekstrak.
- `.\jowo.exe halo.jowo` — tujuan: mengompile lalu langsung
  menjalankan `halo.jowo`. Hasil: keluaran program tercetak di
  terminal. Ini program konsol; bila `.exe`-nya diklik dua kali,
  jendelanya langsung tertutup sesudah selesai (lihat bagian v0.2.1).
- `.\jowo.exe halo.jowo -o halo` — tujuan: mengompile menjadi
  berkas `halo.exe` tanpa langsung menjalankannya. Flag `-o halo`
  menentukan nama keluaran; ekstensi `.exe` ditambahkan sendiri
  untuk target Windows.
- `.\halo.exe` — tujuan: menjalankan hasil kompile tadi.
- `.\jowo.exe contoh\gui_jowo\utama.jowo -o barang --ikon aset\jowo-icon-256.png`
  — tujuan: mengompile contoh GUI menjadi `barang.exe` dengan ikon
  berkas/jendela dari PNG tersebut. Flag `--ikon` menerima jalur PNG
  (256×256 disarankan).
- `.\barang.exe` — tujuan: menjalankan aplikasi GUI hasil kompile.
  Jendela konsol pendamping ikut terbuka; itu disengaja (lihat
  bagian manifest dan ikon).
- Flag `--backend=asli` (tidak ada di contoh di atas)
  menegaskan backend asli tanpa `rustc`; tanpa flag itu pun
  backend asli yang jalan.
- Flag `--target x86_64-pc-windows-gnu` memilih target Windows
  secara eksplisit; wajib saat cross-compile dari Linux, tidak wajib
  di Windows sendiri.

Tanpa `--target` di Windows targetnya Windows sendiri: runtime
Win32, ekstensi `.exe`, cache di `%LOCALAPPDATA%\jowo\cache`,
binari cache `binari.exe`, hasil proyek `asil\<nama>.exe`.

**Yang belum terbukti:** v0.34.0 di PC sungguhan
sampai ada laporan uji nyata; bukti Wine/VM bukan bukti itu.

## Cross-compile dari Linux

Backend asli menulis `.exe` sendiri dari Linux, tanpa
rustc, linker mingw, atau Cargo:

```bash
jowo program.jowo -o program --target x86_64-pc-windows-gnu   # -> program.exe
jowo uji/fixtures/contoh-lama/gui_jowo/utama.jowo -o barang --target x86_64-pc-windows-gnu
```

Penjelasan perintah satu per satu:

- `jowo program.jowo -o program --target x86_64-pc-windows-gnu` —
  tujuan: cross-compile `program.jowo` dari Linux menjadi
  `program.exe`. Flag `-o program` nama keluaran, `--target ...`
  target Windows x86_64 (satu-satunya target Windows).
  Kesalahan umum: program memakai `webkit` (ditolak jelas
  untuk Windows, diarahkan `webview2`), atau `pustaka/` tidak
  satu versi dengan binari `jowo`.
- Perintah kedua sama untuk contoh GUI, hasilnya `barang.exe`.

Membangun kompiler Windows sendiri dari source memakai
kompiler Jowo yang sudah ada, juga tanpa Rust:

```bash
jowo --target x86_64-pc-windows-gnu -o jowo kompiler/utama.jowo
# hasil jowo.exe; salin pustaka/ satu versi di sampingnya
```

`-o` tanpa ekstensi, keluaran bawaan, cache, dan proyek semuanya
sadar `.exe` menurut **target**, bukan host: `-o aplikasi.v1`
menjadi `aplikasi.v1.exe`, `-o aplikasi.exe` tetap.

### Kesalahan umum di Windows

- **`.exe` konsol langsung tertutup saat diklik.** Itu bukan crash:
  program konsol selesai lalu jendelanya tutup. Jalankan dari
  PowerShell/terminal, atau pakai contoh GUI `halo_windows` yang
  menunggu sampai ditutup.
- **Galat migrasi flag lama.** Perintah memakai
  `--backend=rust`/`--rust`; hapus flag itu. Jowo v0.34.0
  tidak membutuhkan rustc sama sekali.
- **DLL pengguna tidak ketemu.** Sejak v0.5.1 DLL pengguna dicari di
  folder aplikasi (di samping `.exe`) dan System32, bukan folder
  kerja. Taruh DLL x64 di samping `.exe`; paket v0.5.0 punya bug
  galat 87 untuk kasus ini, jadi jangan dipakai lagi.
- **Browser `webview2` langsung keluar.** Biasanya Microsoft Edge
  WebView2 Runtime belum terpasang atau `WebView2Loader.dll` tidak
  di samping `.exe`; sejak v0.2.1 kegagalan ini menampilkan dialog
  bahasa Indonesia. Di Windows browser ini belum didukung.
- **Modul tidak ditemukan.** Folder `pustaka/` harus utuh dan satu
  versi di samping `jowo.exe`/`jowo-editor.exe`.

## Manifest dan ikon: ditanam kompiler, tanpa alat luar

Setiap `.exe` — termasuk `jowo.exe` sendiri — mendapat manifest
**Common Controls 6** dan ikon berkas. Manifest itu wajib, bukan
hiasan: tanpa itu kontrol rupa lama dan `gui.pituduh` (cue banner
`EM_SETCUEBANNER`) gagal, terbukti di Wine.

Kompiler menulis objek COFF AMD64 `.rsrc` sendiri
(`src/resource_windows.rs`, dipakai `src/windows.rs` dan `build.rs`):
`RT_ICON` (PNG), `RT_GROUP_ICON`, `RT_MANIFEST`, bentuk yang sama
dengan keluaran windres. Jadi **tidak butuh windres, tidak butuh
rc.exe, tidak butuh Windows SDK**, di Linux maupun di PC nanti.
Tanpa `--ikon` ikonnya ikon Jowo 256×256 yang ditanam di kompiler;
`--ikon ikon.png` memakai PNG pengguna apa adanya (256×256
disarankan untuk ikon berkas; yang lebih besar tetap diterima
kompiler, Windows yang mengubah skala — belum diuji di PC sungguhan)
dan ikon yang sama dipasang ke jendela GUI. `--ikon` dengan target
Windows tidak menulis `.desktop`.

Subsystem tetap **konsol**, juga untuk GUI dan IDE editor: keluaran
`nulis`, pesan "durung didhukung", dan diagnosis tetap terlihat.
Akibat jujurnya: aplikasi GUI membuka jendela konsol pendamping juga.
Itu pilihan sejak Wojo v0.1.0, bukan kecelakaan.

## API `gui` backend asli 158 (riwayat: backend Rust lama 123 jalan 35 belum)

Sejak v0.10.0 Tahap 3E ada dua keadaan yang harus dibedakan.
**Backend asli PE:** 158 API `gui` diimplementasikan dari logika
Jowo `pustaka/gui/asli_windows.jowo` (6.772 baris) di atas Win32
sistem, termasuk 35 API di daftar "Belum (35)" di bawah.
**Backend Rust lama (riwayat ≤v0.33.0):** simbol runtime Win32 persis 158 yang sama
dengan GTK, jadi kode yang sama terkompile; 123 jalan dan 35
yang belum didukung **gagal jelas** saat jalan: menulis
`jowo gui: gui.<nama> durung didhukung ing Windows (Win32
v0.1.5)` ke stderr dan mengembalikan false/""/-1 menurut kontrak
GTK. Tidak crash, tidak pura-pura berhasil. Hansip masih belum
menolak per-API target. Daftar jalan/belum di bawah adalah
keadaan backend Rust (dan riwayatnya); untuk backend asli
daftar "Belum (35)" itu sudah diimplementasikan.

Jalan sejak v0.1.0 (88): jendela, label/tandha, isian, centhang,
tombol, nilai, klik/nutul, katon, sawise, saben/mandheg_saben,
judhul, pituduh, tema/gaya, mlaku, tutup, baris, kolom, gulung,
atur_ngembang, atur_ukuran, tabel + baris/sel/pilihan tabel,
papan_tulisan, pilihan, isian_angka, tandha_maju, nalika_owah,
bilah_menu, menu, menu_tumindak, pamisah_menu, dialog berkas
(termasuk saringan), dialog_pesen, dialog_takon, papan_kode,
atur_bisa_diowahi, kursor baris/kolom/byte, nalika_arep_tutup,
atur_judhul_jendela, fokus, anyarake_layar, pilih_tulisan,
atur_ukuran_aksara, atur_katon, atur_jarak, atur_pinggir,
atur_ngembang_arah, tombol_ikon, atur_judhul_tabel, cendhakake_tandha,
pintasan, atur_kothak_tabel, seretan berkas, clipboard, menu_konteks,
tooltip, slider, saklar, kalender, pilihan_warna.

Baru v0.1.5 (33, jadi 121):

- **Tab dinamis digambar sendiri (15):** `tab`, `kaca_tab`,
  `cacah_tab`, `tab_aktif`, `pilih_tab`, `kaca_tab_bisa_tutup`,
  `kaca_arep_tutup`, `tutup_kaca_tab`, `atur_tandha_tab`,
  `tandha_tab`, `atur_reged_tab`, `reged_tab`, `nomer_kaca_tab`,
  `pilih_kaca_tab`, `kaca_tab_aktif`. Bukan `SysTabControl32`: Win32
  klasik tidak punya tombol tutup/penanda kotor, jadi kepala tab
  digambar runtime — tombol tutup yang boleh dibatalkan callback-nya,
  titik kotor, tab luber digulung tombol ‹ ›, aksen tab aktif CSS.
- **Pohon berkas `SysTreeView32` asli (9):** `wit_berkas`,
  `dalan_wit_kapilih`, `anyarake_wit`, `atur_oyod_wit`,
  `bukak_simpul_wit`, `tutup_simpul_wit`, `simpul_wit_kabukak`,
  `pilih_wit`, `nalika_aktif_wit`. Dimuat malas seperti GTK.
- **Paned seret (4):** `paned`, `bageyan_paned`,
  `atur_panggonan_paned`, `panggonan_paned`.
- **RichEdit, nomor baris, pewarnaan, kursor (3):**
  `atur_nomer_baris`, `nalika_kursor_owah`, `warnani_jowo`. Papan
  tulisan/kode RichEdit asli (`RICHEDIT50W`, cadangan `RichEdit20W`;
  tidak bisa dimuat = membuat papan gagal jelas, EDIT polos tidak
  pernah diklaim bisa warna), Consolas tidak membungkus, nomor baris
  56 piksel digambar sendiri dengan cadangan hitung tinggi baris bila
  `EM_POSFROMCHAR` tidak dijawab (perlu di Wine), token/warna sama
  dengan GTK, batas pewarnaan 500.000 karakter, 100.000 karakter terbukti
  di Wine. Ganti baris dinormalkan ke `\n` (`\r\n`/`\r` masuk dibaca
  kembali `\n`; berkas editor tersimpan LF). `atur_isi` dengan isi
  lama lebih dari 50.000 unit UTF-16 membuat ulang kontrol di tempat
  yang sama — menghapus isi sangat besar di RichEdit Wine tidak
  selesai dalam puluhan detik — jadi riwayat undo isi lama hilang,
  selebihnya (ID, gaya, fokus, callback, pinggir) tetap.
- **Subset CSS (2):** `gaya_css`, `atur_kelas`, persis di bawah.
- **Perluasan v0.2.2 (2, jadi 123):**
  `busak_kelas`, `tombol_kapencet` (bagian perluasan di atas).
- Ikon `tombol_ikon` delapan nama yang dikenal kini owner-draw GDI
  (API-nya sudah jalan sebelumnya; nama lain jadi tulisan).

**Subset CSS persis** (bukan mesin CSS GTK, bukan no-op): aturan
sebelum atau sesudah jendela; urutan panggilan, yang terakhir menang;
di dalam satu panggilan pemilih lebih jelas menang; daftar pemilih
koma; jenis GTK (`window`/`box`/`label`/`button`/`entry`/`textview`/
`treeview`/`notebook`/`paned` dan kawan-kawannya) dengan kelas ganda;
kelas bawaan `jowo-*` dengan alias lama `wojo-*`/`jawa-*`/`jawac-*`; turunan dan `>`
(dianggap sama); bagian dalam editor `textview text`,
`paned>separator`, `notebook>header>tabs>tab` dengan `:checked` dan
`label`-nya, `button.jowo-tab-tutup`, `notebook>stack`,
`treeview:selected`. Properti yang dipakai: `background`/
`background-color` (`#rgb`/`#rrggbb`/`#rrggbbaa`, `rgb()`/`rgba()`,
nama warna umum, `transparent`), `color`, `font-size` px/pt,
`font-weight`, `border-top` untuk aksen tab, dan opt-in
tombol/tandha saja: `border`/`border-bottom` (lebar px atau
`thin`/`medium`/`thick` dijepit 16, gaya
`solid`/`dashed`/`dotted`/`none`/`hidden` — gaya lain dianggap
solid — dan warna; tanpa gaya tidak terlihat persis CSS, tanpa
lebar `medium`, tanpa warna mengikuti warna tulisan),
`border-color` (satu warna semua sisi; mengganti warna pinggir yang
sudah ada, atau pinggir bawaan tombol tulisan bila belum ada
border; `transparent` menyembunyikan garis), `border-radius`
(satu nilai px atau % sisi terkecil, dijepit separuh sisi terkecil;
sudut beda-beda dan bentuk `/` diabaikan), dan `text-align`
`left`/`center`/`right` (`start`/`end`/`justify` dianggap
kiri/kanan/kiri; kiri/kanan diberi longan 8 piksel karena
`padding` diabaikan). Shorthand `border` mereset sisi/warna
pinggir aturan sebelumnya persis CSS; `border-bottom:none` dan
kawan-kawannya mematikan sisi itu saja. Tanpa properti opt-in itu
tombol/tandha digambar persis seperti sebelumnya (tombol tulisan
garis tipis abu, teks tengah; tandha STATIC asli). Diabaikan
dengan jelas, bukan ditebak: `padding`, `margin`,
`border-left`/`border-right`/`border-width`/`border-style`,
`background-image`/gradient, `box-shadow`, `caret-color`,
`min-width`, properti `-Gtk*`, semu `:hover`/`:focus`, saudara
`+`/`~`, border/radius/rata untuk wadah/isian/tabel/pohon/tab
(selain aksen `border-top` tab), dan rupa menu asli/bilah
gulung/centhang. Salah bila CSS kosong, lebih dari 65.536 byte,
mengandung NUL, atau sintaksnya rusak (kurung tidak imbang,
upomo tanpa titik dua, komentar tidak ditutup). `atur_kelas`
dan `busak_kelas` 1..=64 karakter/angka/`-`/`_`, persis GTK.

Sebagian, jujur: `tema`/CSS mengatur latar/tulisan jendela, wadah,
tandha, isian, papan, tabel, pohon, tab, pemisah paned, dan tombol
owner-draw; menu asli, centhang, bilah gulung, dan bilah judul tetap
rupa Windows. `gulung` wadah satu anak dan gulungnya dari anaknya;
`saklar` kotak centhang "Urip"; `pilihan_warna` tombolnya bertulisan
`#rrggbb`; `tandha_maju` tanpa tulisan persen; `slider` tanpa nilai
tampil; `bilah_menu` menempel jendela pucuk; `atur_kalender`
1753..=9999; piksel apa adanya, tidak DPI-aware sendiri (Windows yang
mengubah skala jendela).

Belum (35): **gambar 6** (`gambar`, `atur_gambar`,
`kosongake_gambar`, `atur_ukuran_gambar`, `jembar_gambar`,
`dhuwur_gambar`), **grafik 3** (`grafik`, `atur_rupa_grafik`,
`atur_dhata_grafik`), **grid 3** (`grid`, `kothak_grid`,
`atur_grid_ajeg`), **edit sel tabel di tempat 4**
(`atur_tabel_bisa_diowahi`, `nalika_kothak_tabel_owah`,
`baris_kothak_owah`, `kolom_kothak_owah`), **popover 3** (`popover`,
`tampilake_popover`, `tutup_popover`), **animasi 2** (`animasi_katon`,
`kabeningan`), **kanvas 14** (`kanvas`, `atur_warna_kanvas`,
`atur_kandel_kanvas`, `latar_kanvas`, `garis_kanvas`,
`kothak_kanvas`, `bunder_kanvas`, `tulisan_kanvas`,
`kosongake_kanvas`, `nalika_mouse_kanvas`, `mouse_kanvas_x`,
`mouse_kanvas_y`, `mouse_kanvas_kapencet`, `kadadeyan_mouse_kanvas`).

Akibat nyata: **editor Jowo yang sama kini jalan di Wine** (di bawah),
dan sejak v0.10.0 dikompile backend asli PE maupun Linux.
Hex editor tetap tidak masuk Windows, dan sebabnya bukan kanvas — ia
memakai `papan_kode` dan tidak memakai satu pun dari 35 API di atas,
tetapi source-nya masih jalur POSIX sendiri dan perilaku GtkTextView,
belum diport/diuji Windows. Galeri GUI memang memakai
kanvas/grid/popover/edit sel, jadi tetap Linux.

## Editor Jowo di Windows/Wine (v0.1.5)

Source struktur `ide-jowo/` (inti.jowo + tampilan.jowo +
src/data.jowo sejak v0.18.2), bukan fork. Tata letak
zip Windows: **`jowo-editor.exe` di akar zip**, bersama `jowo.exe` dan
`pustaka/`, tanpa variabel lingkungan apa pun. Editor mencari kompiler
urut: `JOWO_BIN` (fallback kompatibilitas `WOJO_BIN` bila
`JOWO_BIN` tidak disetel; yang terpilih tetapi tidak bisa dijalankan
itu galat),
`jowo.exe` di samping editor, di folder induknya, lalu PATH
(`.exe`/`.com` menurut PATHEXT, tidak pernah menebak `.bat`/`.cmd`).
Subsystem tetap konsol: IDE membuka jendela konsol pendamping dan
diagnosis terlihat.

Terbukti di Wine + Xvfb (`uji/editor_windows_e2e.py`, XTEST sungguhan;
screenshot `screenshot/editor-jowo-wine.png`): dua tab dan berkas sama
beda huruf besar/kecil tidak dibuka dua kali, edit/kotor/kursor,
simpan LF + Unicode persis, pohon, paned seret, Ctrl+B/J, cari/ganti
semua, dialog tutup tab kotor, tema/ukuran karakter, Hansip Bosok
lompat ke baris galat, Rapikake/Peling, dan Kompile backend
asli tanpa rustc (riwayat uji Wine saat itu). Belum diuji di
Windows/Wine: dialog buka/simpan manusia, seret-culik berkas, menu
konteks klik kanan, clipboard/undo editor, DPI sungguhan — dan tetap
belum PC Windows,  belum WebView2 Runtime.
Keadaan pada masa itu (v0.10.0 Tahap 3E): editor yang sama dikompile
backend asli Linux dan PE tanpa rustc, termasuk GUI 158 API;
screenshot Xvfb/Wine 1180x760 dan 1024x640 di
`uji/bukti-tahap3e/` dan ukuran awal jendela editor diubah
960x700 menjadi 960x620 agar muat 1024x640. Kompile/Lakokake di
editor Windows memakai backend asli PE. Bukti tetap Wine, bukan
PC v0.10.0.

## Modul non-GUI

| Modul | Windows pada v0.10.0 |
|---|---|
| CLI, modul lokal/paket, proyek, REPL | Jalan; `JOWO_DALAN` pemisah `;`, cache `%LOCALAPPDATA%\jowo\cache`. Ctrl+C REPL membunuh REPL (belum `SetConsoleCtrlHandler`) |
| `data` (CSV/JSON/Unicode), byte mentah | Jalan; penulisan atomik memakai `BCryptGenRandom`, semua byte 0..255 persis |
| `sistem` (tanggal/proses/jalur) | Tanggal lokal `_localtime64_s` (zona sistem, bukan `TZ` POSIX utuh). Empat API jalur v0.1.5: `ing_windows`, `dalan_mutlak` tekstual (drive `C:\`, UNC `\\server\share`, verbatim `\\?\`, relatif-akar, relatif-drive; `..` tidak lewat akar/share), `dalan_kanonik` sistem tanpa awalan `\\?\` (`""` bila tidak ada), `dalan_padha` tekstual tanpa peduli huruf besar/kecil. `golek_program`: backslash/drive itu jalur, `.exe`/`.com` menurut PATHEXT, `.bat`/`.cmd` tidak pernah ditebak. Proses di Job Object `KILL_ON_JOB_CLOSE`: batas waktu/pembatalan membunuh anak dan cucunya, cucu yang ditinggal sesudah anak selesai normal ikut mati; jendela balapan kecil tanpa `CREATE_SUSPENDED` (cucu yang dibuat sebelum anak masuk Job Object bisa lolos), dan bila Job Object gagal yang dibunuh hanya anak langsung |
| `web`/socket | Jalan: server HTTP lokal, rute, berkas statis. Cache badan `css_gaya` v0.1.2 hanya `OnceLock` pustaka standar di runtime dasar, tanpa pustaka sistem baru; belum dibuktikan di PC Windows sungguhan. `\` dan `:` di URL statis ditolak, `..\`/`../` ditolak. Belum berhenti rapi saat Ctrl+C (proses mati apa adanya). Tetap hanya lokal/proxy tepercaya. Buka browser `ShellExecuteW`. TypeScript butuh Node/Bun di PATH |
| `media` | **Bersyarat:** `ffmpeg.exe`+`ffprobe.exe` di PATH (tidak dibundel, belum diuji dengan ffmpeg Windows) |
| `layanan` (HTTPS/SQLite/kripto/WebSocket/OAuth2) | **Backend asli jalan sejak v0.9.0 Tahap 3D:** BCrypt/CNG + Schannel/SSPI + `sqlite3.dll` resmi di samping `.exe` untuk SQLite; Argon2id/PostgreSQL ditolak jelas. Backend Rust lama (riwayat ≤v0.33.0) dulu menolak `layanan` di Windows. Bukti baru Wine, belum PC v0.10.0 |
| `webkit` | **Ditolak jelas saat kompile** (pesan menunjuk `webview2`). WebKitGTK Linux saja; berkas pustakanya di zip Windows stub berkomentar agar penolakannya jelas, bukan galat instalasi |
| `webview2` | **Backend asli sejak v0.10.0 Tahap 3E** (logika Jowo `pustaka/webview2/asli.jowo`), backend Rust lama (riwayat ≤v0.33.0) dulu ada. Browser Microsoft Edge WebView2, 20 API, satu jendela/proses; butuh Evergreen Runtime terpasang + loader resmi di samping `.exe` (disalin juga untuk backend asli), belum didukung tanpa WebView2 Runtime karena Runtime tidak ada. Belum PC/Runtime/situs sungguhan (di bawah) |

Batas lain yang jujur:

- Izin berkas Unix tidak ada artinya: berkas hasil penulisan atomik
  menerima ACL bawaan folder, **bukan 0600**. Nama berkas yang
  ditolak Windows (`<>:"/\|?*`, `CON`, `NUL`, titik/spasi di ujung)
  diteruskan sebagai galat sistem.
- Konsol lama (conhost codepage) bisa menampilkan karakter Jawa/é
  keliru; Windows Terminal benar. Jowo tidak mengubah codepage
  diam-diam.
- Dialog buka/simpan berkas dan pilih warna belum diuji dengan
  interaksi manusia (modal, tidak ada orang di Xvfb); klik tetikus
  sungguhan, seretan berkas sungguhan, dan DPI juga belum.
- GUI tidak thread-safe, hanya thread utama — sama dengan GTK.

## Browser `webview2` (sejak v0.1.4, tetap eksperimental)

Mesinnya **Microsoft Edge WebView2 Runtime Evergreen** milik
Microsoft yang harus terpasang di Windows pengguna
(https://developer.microsoft.com/en-us/microsoft-edge/webview2/) —
bukan mesin buatan Jowo, bukan GTK, bukan MSHTML/IE, bukan membuka
Edge luar. Yang dibundel hanya `WebView2Loader.dll` x64 resmi
Microsoft (`Microsoft.Web.WebView2` 1.0.4402.50, 195.424 byte,
SHA-256 di `[pustaka/webview2/loader/x64/ASAL.md](pustaka/webview2/loader/x64/ASAL.md)`) beserta lisensinya;
kompiler memeriksa hash+lisensi lalu menyalin DLL +
`WebView2Loader-LICENSE.txt` + `WebView2Loader-NOTICE.txt` ke samping
`.exe` untuk backend asli. Runtime memuat
DLL hanya dari folder `.exe` sendiri. Logika backend aslinya
Jowo di `pustaka/webview2/asli.jowo` (1.808 baris) di atas
WebView2 COM sistem; mesin browser tidak dibuat sendiri, TLS
tidak dilemahkan, tidak ada MITM/CA khusus.

20 API terlihat di `pustaka/webview2/utama.jowo` (19 sampai v0.2.0,
ditambah `dialog_pesen` sesudahnya untuk calon patch di atas):
`kasedhiya`, `nomer_undhakan`, `galat_pungkasan`, `dialog_pesen`,
`jendela`, `bukak`, `momot_html`, `bali`, `maju`, `momot_maneh`,
`mandheg`, `bisa_bali`, `bisa_maju`, `lagi_momot`, `alamat`,
`judhul_kaca`, `kahanan`, `galat`, `mlaku`, `tutup`.
`dialog_pesen(judhul, pesen)` adalah MessageBoxW modal (OK, ikon
galat, `MB_SETFOREGROUND`) supaya program browser yang diklik tidak
hilang diam-diam saat Runtime/loader tidak ada; ia ada di modul ini
karena `gui`+`webview2` ditolak (dua putaran pesan), jadi
`gui.dialog_pesen` tidak bisa dipakai program browser. Satu jendela Win32 ber-toolbar native per
proses, tanpa tab/unduhan sendiri/ekstensi/DPI sendiri/callback Jowo;
popup gestur pengguna dibuka di jendela yang sama, jadi masuk akun
yang butuh `window.open` terpisah bisa rusak. Profil di
`%LOCALAPPDATA%\jowo\webview2\<profil>`; `bukak()` harus http/https
jelas. Linux menolak `webview2` menunjuk `webkit`; `gui`+`webview2`
ditolak (dua putaran pesan). Contoh `uji/fixtures/contoh-lama/browser_windows/`, dan
`binari/browser_windows.exe` siap coba di zip Windows — **label
tegas: cross-compile + Wine galat/mock, belum PC/Runtime sungguhan,
butuh Evergreen Runtime.**

Bukti persisnya sampai v0.10.0: `uji/webview2_e2e.py` 52/52 — Wine tanpa DLL gagal
jelas, DLL resmi tanpa Runtime `0x80070002` rapi tanpa crash, dan
mock loader COM buatan uji untuk environment/controller/toolbar/
popup/teardown. Mock bukan WebView2: belum ada situs yang pernah
tampil, belum JavaScript/kuki/formulir sungguhan, belum DPI/klik
manusia di PC.

## Hansip dan isi zip

Hansip aman **bukan** berarti didukung target: `jowo hansip`
tidak memeriksa target, jadi program `webkit` bisa "aman"
lalu ditolak jelas saat kompile Windows mengarah `webview2`,
tanpa `.exe`; `gui`+`webview2` juga ditolak saat kompile.
Flag lama `--rust` kini galat migrasi, bukan jalan pintas
melewati penolakan target. `gui` backend asli PE
mengimplementasikan 158 API. Isi paket Windows v0.34.0 tidak
memuat `jowo-rust`, rustc, Cargo, atau berkas `.rs`.
