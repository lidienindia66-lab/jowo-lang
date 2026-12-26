# Spesifikasi Jowo — `jowo` (v0.37.0; catatan lama berlabel riwayat)

> Catatan versi: dokumen ini mengikuti Jowo v0.38.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


> **Riwayat status dokumen lama:** penjelasan memakai bahasa Indonesia;
> sintaks, kata kunci, nama API, pesan Hansip, dan contoh kode
> tetap bahasa Jawa. Keadaan pada masa itu, **Jowo
> v0.18.2**: perombakan IDE kaca teal glossy (gaya
> Glossy/Terang/Gelap tersimpan + migrasi aman dari
> kaca-perak/padhang/peteng, pencarian Ctrl+P, STRUKTUR, minimap,
> panel Jalan/Weton/Masalah/Hansip, struktur source resmi
> inti.jowo + tampilan.jowo + src/data.jowo; blur/transparansi
> sejati tidak ada — Linux gradasi CSS, proot buram terbaca,
> Windows warna solid teal/perak) — bahasa, Hansip,
> backend tidak berubah dan fungsi API pustaka tidak
> bertambah dari v0.18.0 (`gui.gaya("kaca-perak")` diterima).
> Sesudah
> **Jowo v0.18.0**: modul utama ke-9 `trapan` (13 fungsi di
> `pustaka/trapan/utama.jowo`, pustaka 42 berkas `.jowo`),
> aplikasi desktop HTML/CSS/JavaScript lokal satu kode yang
> sama persis di Linux (GTK3 + WebKitGTK 4.1) dan Windows
> (Win32 + Microsoft Edge WebView2), jembatan perintah
> allowlist `window.jowo.timbali`/`rungokake`, validasi di
> Jowo, aset folder lokal tanpa CDN (§10b, §11); batasnya:
> Windows butuh WebView2 Runtime + loader dan belum didukung
> di Windows, Linux berat di proot, Windows satu jendela
> trapan per proses, aset belum ditanam ke binari. API
> `webkit` 62 dan `webview2` 20 tidak berubah. Sesudah
> **Jowo v0.17.0**: Hansip lifetime bernama dan analisis aliran
> MIR/CFG, kelas cekelan Fn/FnMut/FnOnce dengan tangkapan
> eksplisit `nyekel(...)`, async berlifetime, `BisaBareng` di
> samping `BisaKirim`, ulir lingkup, drop deterministik watak
> `Pungkasan`, mutasi interior aman
> `kothak`/`owah_njero`/`kunci_waca`/`tandha_atom`, dead
> stripping runtime yang tidak terjangkau, dan korpus
> diferensial terstruktur melawan rustc (§6, §6a, §6b, §6c,
> §9, §12a). Program lama tetap jalan dengan elision lifetime
> lama. Keterbatasannya masih ada;
> async/ulir/`dinamis` dan fungsi/holder/cara berlifetime
> bernama ditolak jelas di backend asli, `tembe`
> tidak `BisaKirim`, cekelan tersimpan berpinjaman ditolak,
> drop pada trap backend asli tidak menjalankan `Pungkasan`
> (panik backend rust menjalankannya), siklus refcount tidak
> dijanjikan dipungkasi dan `ringkih<T>` belum ada, hapus
> massal `peta` masih O(n²). Bukti v0.17.0 baru
> VM/qemu/Wine; HP ARM64/PC Windows belum terbukti.
> Paket pengguna tanpa hex editor: IDE berikon desktop dan
> `jowo` inti, pendamping `jowo-ngarep`/`jowo-rust` dijelaskan
> terus terang, `.deb`/source terpisah, zip berversi,
> paket/skrip v0.18.1 jangan dipakai untuk v0.18.2. Rincian di
> catatan rilis versi itu,
> catatan rilis versi itu, dan
> [dokumentasi/22-trapan-lintas-platform.md](dokumentasi/22-trapan-lintas-platform.md);
> riwayat v0.17.0 di catatan rilis versi itu dan
> [PROFIL-HANSIP-OPTIMASI-0.17.0.md](PROFIL-HANSIP-OPTIMASI-0.17.0.md),
> riwayat v0.16.0 di
> catatan rilis versi itu. Blok
> status lama di bawah ini adalah riwayat sampai v0.13.0,
> bukan keadaan sekarang.
>
> **Riwayat status sampai v0.13.0:** keadaan ketika itu
> **v0.13.0 Tahap 4C**:
> backend asli ELF/PE ditulis Jowo (`kompiler/backend.jowo`
> 7.525 baris, `kompiler/mesin.jowo` 2.186, `kompiler/ir.jowo`
> 91, `kompiler/runtime.jowo` 71 — baru 9.979 baris; seluruh
> `kompiler/*.jowo` 14 berkas, 27.243 baris) melanjutkan
> front-end Tahap 4A (§20) dan Hansip/typeck Tahap 4B (§21)
> menjadi binari pendamping `jowo-ngarep` yang memeriksa penuh
> (`priksa`) dan mengompile (`kompile`) subset yang sama dengan
> `jowo --backend=asli` tanpa rustc/cc/as/ld, dengan bootstrap
> gen2=gen3 byte-identik terbukti di VM Linux x86_64; lihat
> §22. Sintaks dan API publik tidak berubah. Kompiler utama
> tetap Rust dan bawaan/jaring pengaman (codegen Rust,
> CLI/REPL/proyek/`rapikake`/`peling`/ikon/editor/alat dan
> bootstrap platform lain 4D), jadi belum lepas Rust total.
> Bukti Tahap 4C baru VM/Wine/qemu (suite diferensial
> `uji/tahap4c_e2e.py`); bukti HP ARM64/PC Windows
> v0.13.0 belum ada; paket/skrip v0.12.0 jangan dipakai untuk
> v0.13.0. Rincian di
> catatan rilis versi itu; riwayat
> Tahap 4B di catatan rilis versi itu
> dan §21. Isi rinci
> §1–§19 dibakukan sampai v0.4.0 Tahap 2A;
> sesudah itu v0.5.0 menambah backend asli PE Windows x86_64,
> FFI DLL, dan subset GUI Win32, lalu v0.5.1 memperbaiki
> pemuatan DLL pengguna di samping `.exe`, v0.5.2 menyamakan
> satuan `wates_detik` `sistem.lakokake` backend asli ke detik
> (1..3600) seperti kontrak publik di §11, v0.6.0 Tahap 3A
> memindahkan JSON, tanggal, Unicode, dan data/papan, v0.7.0
> Tahap 3B memindahkan sistem/proses/media, v0.8.0 Tahap 3C
> memindahkan web/HTTP/TCP, v0.9.0 Tahap 3D memindahkan
> layanan, dan v0.10.0 Tahap 3E memindahkan GUI/WebKit Linux
> serta GUI/WebView2 Windows ke logika Jowo pustaka untuk
> backend asli — **Tahap 3 pustaka selesai**. Sintaks dan API
> publik tidak berubah di v0.10.0: `gui` 158, `webkit` 62, dan
> `webview2` 20 fungsi tetap satu sumber di
> `pustaka/*/utama.jowo`; logika backend aslinya di
> `pustaka/gui/asli.jowo` (5.458 baris, GTK3),
> `pustaka/gui/asli_windows.jowo` (6.772 baris, Win32, termasuk
> 35 API yang di backend Rust Windows gagal jelas),
> `pustaka/webkit/asli.jowo` (4.281 baris, WebKitGTK), dan
> `pustaka/webview2/asli.jowo` (1.808 baris, WebView2 COM),
> total 18.319 baris. GTK/Win32/WebKitGTK/WebView2 COM tetap
> pustaka sistem; primitif FFI/callback/trampolin kecil di
> kompiler; tidak ada `unsafe` bebas pengguna, TLS tidak
> dilemahkan, tidak ada MITM/CA khusus, mesin browser tidak
> dibuat sendiri. Backend Rust lama (riwayat ≤v0.33.0) dulu bawaan/fitur penuh (Linux
> GTK 158, Windows Win32 123/158 dengan 35 gagal jelas, WebKit
> Linux, WebView2 Windows). Backend asli Linux: gui+webkit
> tanpa rustc; Windows PE: gui+webview2 tanpa rustc, loader
> WebView2 disalin di samping `.exe` juga untuk backend asli.
> `webkit` di Windows ditolak mengarah `webview2`, `webview2`
> di Linux ditolak mengarah `webkit`, `gui`+`webview2` ditolak.
> Untuk keadaan v0.10.0 yang berlaku, baca
> [README.md](README.md),
> [ABI-BACKEND-ASLI.md](ABI-BACKEND-ASLI.md),
> [WINDOWS.md](WINDOWS.md), dan
> catatan rilis versi itu. Pernyataan
> di §18–§19 bahwa Windows/FFI Windows dan modul pustaka
> ditolak backend asli adalah keadaan versi yang disebut di
> di sana, bukan keadaan sekarang. Bukti v0.10.0: Tahap 3E 23/23, struktur
> 43/43 (41 berkas pustaka), Hansip 69/69, typeck 94/94, modul
> 40/40, gui_native 61, webview2 52/52 (mock COM+Wine tanpa
> Runtime), webkit_e2e lulus, cargo test 12/12; editor backend
> asli Linux+PE dan kasir Windows backend asli PE tampil di
> Xvfb/Wine (screenshot `uji/bukti-tahap3e/`, ukuran awal editor
> 960x620). Belum terbukti: HP ARM64 dan PC Windows,
> WebView2 Runtime/situs sungguhan, internet sungguhan.
> (Keadaan v0.10.0 di atas dilanjutkan v0.11.0 Tahap 4A di §20,
> v0.12.0 Tahap 4B di §21, dan v0.13.0 Tahap 4C di awal blok
> ini dan §22; kompiler utama tetap Rust, bukan lepas Rust
> total.)

Dokumen ini adalah referensi rinci bahasa Jowo: sintaks, tipe, Hansip
(pemeriksa sebelum binari dibuat), modul, pustaka dan API standar, pesan
galat, alat proyek, CLI, serta backend asli. Penjelasannya memakai bahasa
Indonesia, sedangkan sintaks, kata kunci, nama API, pesan Hansip, dan contoh
kode Jowo tetap apa adanya. Istilah teknis bahasa Inggris dipakai bila memang
itu nama konsepnya, dan dijelaskan pada pemakaian pertamanya.

## Cara membaca dokumen ini

**Untuk pemula**, baca berurutan mulai dari §1 sampai §8: ejaan dan nama,
kata kunci, tipe dan literal, operator, kontrol alur, fungsi/`wangun`/
`pamilih`, lalu `asil`/`mbokmenawa` dan `dhaptar`/`peta`. Sesudah itu §10
(modul dan `nganggo`) dan §14 (contoh standar) cukup untuk menulis program
kecil. §6a–§6c (closure, generik/trait, async inti; ulir sungguhan dihapus v0.34.0) dan §9 (Hansip:
peminjaman) bisa dibaca menyusul ketika contoh yang lebih besar mulai
membutuhkannya.

**Untuk referensi**, lompat langsung lewat daftar isi di bawah: §11 adalah
daftar pustaka dan API standar, §12–§12a pesan galat dan perintah
`jowo hansip`, §15–§17 alat proyek, CLI, formatter/linter/ikon, dan
§18–§19 backend asli beserta FFI. Catatan riwayat versi dan batas bukti di
awal dokumen ini penting dibaca sebelum mengutip angka uji atau mengklaim
suatu fitur sudah terbukti di HP/PC Windows: yang tertulis "terverifikasi di
VM" berarti baru terbukti di VM, bukan di perangkat sungguhan.

Beberapa istilah Jowo yang dipakai terus di dokumen ini: `jinising` = tipe,
`cekelan` = closure (fungsi sebagai nilai), `gandhengan` = tuple,
`silihan` = pinjaman (borrow), `perangan` = field/bagian, `cara` = method,
`watak` = trait, `nglakoni` = impl, `wangun` = struct, `pamilih` = enum,
`dhaptar` = daftar (list), `wadhah` = folder, `dalan` = jalur (path),
`gawan` = bawaan (default), `baku` = standar, `pranyatan` = pernyataan
(statement), `weton` = keluaran (output), `isian` = argumen, `celukan` =
panggilan (call), `bita` = byte, `ulir` = thread, `layang` = berkas sumber.

## Daftar isi

- [Catatan versi dan riwayat verifikasi](#catatan-versi-dan-riwayat-verifikasi)
- [1. Ejaan dan nama (identifier)](#1-ejaan-dan-nama-identifier)
- [2. Kata kunci](#2-kata-kunci)
- [3. Tipe dan literal](#3-tipe-dan-literal)
- [4. Operator](#4-operator)
- [5. Kontrol alur](#5-kontrol-alur)
- [6. Deklarasi, `wangun`, `pamilih`](#6-fungsi-wangun-pamilih)
- [6a. Fitur v0.14.0: `cekelan`, fungsi umum, `watak`, `gandhengan`, rakitan](#6a-fitur-v0140-cekelan-fungsi-umum-watak-gandhengan-rakitan)
- [6b. Generik dan trait (v0.16.0)](#6b-generik-dan-trait-v0160)
- [6c. Async inti; ulir sungguhan dihapus v0.34.0 (riwayat v0.16.0)](#6c-ulir-thread-dan-async-v0160)
- [7. `asil`, `mbokmenawa`, `?`](#7-asil-mbokmenawa-)
- [8. `dhaptar` (daftar) dan `peta`](#8-dhaptar-daftar-dan-peta)
- [9. Hansip: peminjaman dan `owah` (NLL, v0.16.0; nama Hansip v0.1.1)](#9-hansip-peminjaman-dan-owah-nll-v0160-nama-hansip-v011)
- [9a. `wadah`, `wadah umom`, dan bawaan bootstrap (v0.42.0; dulu `jembar` v0.10.2)](#9a-wadah-wadah-umom-dan-bawaan-bootstrap-v0420-dulu-jembar-v0102)
- [9b. `bita` mentah (v0.25.0)](#9b-bita-mentah-v0250)
- [10. Modul dan `nganggo` (v0.20.0, seperti Python)](#10-modul-dan-nganggo-v0200-seperti-python)
- [10a. Berkas bawaan (`gawan`)](#10a-berkas-bawaan-gawan)
- [10b. Tujuh modul utama (v0.22.0; v0.1.4 delapan dengan `webview2`)](#10b-tujuh-modul-utama-v0220-v014-delapan-dengan-webview2)
- [10c. Produksi besar tahap 1 (v0.23.0): server kuat, operasional, PostgreSQL](#10c-produksi-besar-tahap-1-v0230-server-kuat-operasional-postgresql)
- [10d. GUI lengkap, proses latar, editor banyak tab (v0.24.0)](#10d-gui-lengkap-proses-latar-editor-banyak-tab-v0240)
- [10e. Win32 editor, jalur native, Job Object (v0.1.5)](#10e-win32-editor-jalur-native-job-object-v015)
- [11. Pustaka dan API standar](#11-pustaka-dan-api-standar)
- [12. Pesan galat dengan nomor baris](#12-pesan-galat-dengan-nomor-baris)
- [12a. Hansip dan perintah `jowo hansip` (v0.1.1)](#12a-hansip-dan-perintah-jowo-hansip-v011)
- [13. Kata lama (deprecated)](#13-kata-lama-deprecated)
- [14. Contoh standar](#14-contoh-standar)
- [15. Alat proyek dan pengujian (v0.13.0, nama v0.14.0)](#15-alat-proyek-dan-pengujian-v0130-nama-v0140)
- [16. CLI langsung, `-c`, REPL, cache (v0.14.0)](#16-cli-langsung--c-repl-cache-v0140)
- [17. `rapikake`, `peling`, ikon (v0.17.0)](#17-rapikake-peling-ikon-v0170)
- [18. Backend asli dan layanan portabel (v0.3.0, Tahap 1A)](#18-backend-asli-dan-layanan-portabel-v030-tahap-1a)
- [19. FFI C-ABI dan runtime backend asli (v0.4.0, Tahap 2A)](#19-ffi-c-abi-dan-runtime-backend-asli-v040-tahap-2a)
- [20. Front-end kompiler ditulis Jowo: `jowo-ngarep` (v0.11.0, Tahap 4A)](#20-front-end-kompiler-ditulis-jowo-jowo-ngarep-v0110-tahap-4a)
- [21. Hansip/typeck kompiler ditulis Jowo: `jowo-ngarep priksa` penuh (v0.12.0, Tahap 4B)](#21-hansiptypeck-kompiler-ditulis-jowo-jowo-ngarep-priksa-penuh-v0120-tahap-4b)
- [22. Backend asli ELF/PE kompiler ditulis Jowo: `jowo-ngarep kompile` (v0.13.0, Tahap 4C)](#22-backend-asli-elfpe-kompiler-ditulis-jowo-jowo-ngarep-kompile-v0130-tahap-4c)

## Catatan versi dan riwayat verifikasi

> **Jowo v0.2.0** — *Jowo, ditempa kaya wojo.* Pada 17 Desember 2026
> pemilik memutuskan nama final bahasa ini **Jowo**, menggantikan
> **Wojo**; rilis pertamanya v0.2.0. Sejarahnya tidak ditulis ulang:
> **Jawascript** sampai v0.25.0, **Wojo v0.1.0–v0.1.5**, lalu **Jowo
> mulai v0.2.0** — tidak ada rilis "Jowo v0.1.x". Identitas aktif
> v0.2.0: bahasa Jowo, perintah `jowo` (`jowo.exe` di Windows), editor
> `jowo-editor`, berkas `.jowo`, proyek `jowo.proyek`, variabel
> lingkungan `JOWO_*`, cache `jowo`, MIME `text/x-jowo`, ikon huruf J
> baja berpamor, Hansip tetap, linter `jowo peling` J001–J010, dan API
> `warnani_jowo`. Sintaks, modul, dan API selain nama tidak berubah
> dari Wojo v0.1.5: GUI Linux 156 API, Win32 121/156 dengan 35 sisa
> gagal jelas, `webview2` eksperimental (belum terbukti situs/PC
> Windows), mengompile `.jowo` baru masih butuh `rustc`, dan
> folder `pustaka/` satu versi wajib di samping binari. **Jowo v0.2.0
> belum lepas dari Rust** dan belum terbukti di HP sungguhan; jalan
> bertahapnya di `RENCANA-LEPAS-RUST.md`. Nama lama hanya hidup
> sebagai riwayat/migrasi/alias kompatibilitas yang terlabel:
> `wojo.proyek`/`jawa.proyek`/`jawac.proyek` ditolak dengan pesan
> migrasi `piranti/migrasi-jowo.py`, env `WOJO_*` hanya fallback,
> kelas CSS `wojo-*`/`jawa-*`/`jawac-*` alias dari `jowo-*`. Rincian
> rilis, migrasi, kompatibilitas, dan batasnya di
> catatan rilis versi itu; riwayat Wojo di catatan rilis versi itu
> sampai catatan rilis versi itu tetap catatan rilis lamanya, angka uji
> lama tetap angka rilis lamanya. Paket/skrip Wojo dan Jawascript lama
> jangan dipakai untuk v0.2.0.

Perilaku dalam dokumen ini terverifikasi di VM sesudah migrasi contoh
(fondasi 23, backend 18, serbaguna 40, web 49, deteksi 12, layanan 64,
layanan_jowo 27 pemeriksaan; E2E WebKit v0.9 belum karena libwebkit2gtk
tidak ada di VM, hanya --rust + metadata). HP sungguhan belum diuji untuk
v0.9.0. Yang belum ada ditulis sebagai keterbatasan, bukan janji. Nama
standar dan akarnya di KAMUS.md; perubahan dari v0.8 di
catatan migrasi lama; keamanan layanan di AUDIT-KEAMANAN.md (audit
internal, bukan independen). Catatan di atas adalah keadaan v0.9.0; bagian
berikutnya sudah ditambah v0.10.2 (`jembar`), v0.11 (webkit), v0.12.0
(pemeriksa tipe), dan v0.13.0 (batas masukan kompiler, alat proyek §15,
pengerasan backend §11). v0.13.0 terverifikasi di VM (fuzz deterministik
bawaan 9.217 kasus, `uji/proyek_e2e.py`, `uji/pengerasan_e2e.py`; regresi
penuh lewat `python3 uji/kabeh.py`, yang prasyaratnya hilang dilewati
dengan sebab); HP sungguhan belum v0.13.0. v0.14.0: nama binari `jawac`
(lama, sampai v0.13.0) menjadi `jawa` saja (sekarang `jowo`), CLI
langsung/`-c`/REPL/cache (§16), dan closure, fungsi umum,
`watak`/`nglakoni`/`cara`, `gandhengan`/`kosong`, penjaga `cocogake`,
`pamilih` antar modul, `rakit_tulisan`, `owahi_saben`/`saring`/`lipet`,
`kanggo x ing d` (§6a). Ini kompiler berbasis Rust dalam proyek ini, bukan
kompiler self-hosting di proyek lain yang ditunda. Terverifikasi di VM
(`uji/cli_e2e.py`, `uji/fitur_rust_e2e.py`, fuzz 9.220 kasus, regresi
`uji/kabeh.py` 22/22 lulus, 0 dilewati, WebKitGTK 2.52.6); HP sungguhan
belum v0.14.0. v0.15.0: kata kunci `iki` untuk variabel (bukan `ayo`) dan
`fungsi` untuk fungsi, closure, tipe fungsi, dan cara
`watak`/`nglakoni` (bukan `kriya`, juga bukan alias v0.8 `fungsi`); kata
lamanya adalah galat migrasi yang menyebut penggantinya, dan
`piranti/migrasi-tembung-kunci.py` memigrasikan berkas lama tanpa menyentuh
tulisan/komentar (catatan migrasi lama, §2, §13), ditambah berkas bawaan
`wadhah_gawan`/`dalan_gawan` (§10a). Terverifikasi di VM
(`uji/tembung_kunci_e2e.py` 29/29, `uji/gawan_e2e.py`, fuzz 9.220 kasus,
regresi `uji/kabeh.py` 24/24 lulus, 0 dilewati); **v0.15.0 terverifikasi di
HP sungguhan** 13 Desember 2026 (Redmi A5, Ubuntu ARM64 Andronix/proot,
skrip uji 10/10: `jowo 0.15.0`, rustc ARM 1.100.1, Node v26.15.0,
`jowo -c` `fungsi`/`iki` menghasilkan 42, `kriya` lama ditolak,
pemeriksa tipe menolak `&jalur`, `web_absensi` dari cwd `/tmp`
mengembalikan HTML dan API ringkasan yang benar; fitur v0.15.0 lainnya
belum semua di HP). v0.16.0: pemeriksaan pinjam NLL yang sekarang inti
Hansip (§9), generik dan trait lebih utuh (§6b), thread dan async (§6c),
contoh gabungan `uji/fixtures/contoh-lama/pangolah_laporan/`. Terverifikasi di VM
(`uji/ownership_e2e.py` 54/54, `uji/umum_watak_e2e.py` 50/50,
`uji/bebarengan_e2e.py` 41/41, regresi `uji/kabeh.py` 27/27 lulus,
0 dilewati); **v0.16.0 terverifikasi di HP sungguhan** 13 Desember 2026 jam
22:16 WIB (Redmi A5, Ubuntu ARM64 Andronix/proot, skrip uji 8/8), dan
aplikasi kasir Jowo berjalan normal di HP itu; fitur v0.16.0 lainnya belum
semua di HP. Crash video WebKitGTK 2.52.6 di proot terbukti bug WebKit
sendiri (`SIGSEGV`, bukan RAM habis atau codec kurang); Firefox ESR untuk
video di HP itu. v0.17.0: GUI native GTK3 lengkap tanpa WebKit (§11, 30 API
baru, contoh `uji/fixtures/contoh-lama/gui_barang/`), formatter `rapikake`, linter `peling`
J001–J010, dan ikon Linux `--ikon` (§17). Terverifikasi di VM
(`uji/gui_native_e2e.py` Xvfb/XTEST 61 pemeriksaan,
`uji/rapikake_peling_e2e.py` 96/96, 41/41 contoh idempoten ketika diuji);
**HP sungguhan belum v0.17.0** (angka gui_native dalam dokumen v0.17.0
tertulis 59; keluaran harness-nya yang sebenarnya 61, dibetulkan di sini).
v0.18.0: tab `GtkNotebook`, gambar lokal PNG/JPG `GtkImage`/GdkPixbuf,
grafik batang/garis/lingkaran Cairo di `GtkDrawingArea` (§11, 14 API baru
`pandeleng`, jumlah 60, contoh `uji/fixtures/contoh-lama/dasbor_toko/`). Terverifikasi di
VM/Xvfb (`uji/gui_tab_grafik_e2e.py` 61/61, gui_native lama 61, typeck 94,
ownership 54, rapikake/peling 96, ikon 52, cargo test 9). Regresi penuh
`python3 uji/kabeh.py` 31/31 lulus, 0 gagal, 0 dilewati di VM perakit ini
(WebKitGTK ada, fuzz 9.226 kasus); itu bukti VM, bukan HP. **HP sungguhan
dan Wayland belum v0.18.0**. v0.19.0: pustaka ketat `json` umum bertipe
RFC 8259 (26 API), `tanggal` ISO 8601 lokal libc (32 API), `unicode` titik
kode (13 API), `proses` tanpa shell (8 API), 11 API papan kode/kursor/cegat
tutup `pandeleng` (jumlah 71) dan Editor Jowo native GTK3 (§11, contoh
`uji/fixtures/contoh-lama/json_tanggal_unicode/` dan `ide-jowo/`). Terverifikasi di
VM (`uji/json_tanggal_unicode_e2e.py` 39/39, `uji/editor_e2e.py`
Xvfb/XTEST 83/83). Regresi penuh `python3 uji/kabeh.py` 25 lulus, 0 gagal,
8 dilewati dari 33 di VM perakit ini (delapan harness WebKit dilewati
karena libwebkit2gtk-4.1 tidak ada, bukan dihitung lulus; fuzz 9.228
kasus); **HP sungguhan dan Wayland belum v0.19.0**. v0.20.0: modul seperti
Python (§10) — pustaka standar terpisah di folder `pustaka/` di samping
binari `jowo`, ketika itu satu berkas `.jowo` per modul (`gui`,
`pandeleng`, `socket`, `http`, `dhata`, `data` lama, `gambar_swara`,
`media` lama, `jagad_maya`, `web` lama, `webkit`, `layanan`, `proses`,
`json`, `tanggal`, `unicode`), nama polos tanpa jalur/kutip, modul sendiri
dan paket folder `<nama>/utama.jowo`, `JOWO_DALAN` seperti `PYTHONPATH`,
dan modul `socket`/`http` baru (§11; nama global lama tetap berjalan).
Berkas `pustaka/*.jowo` ketika itu benar-benar dibaca kompiler (sejak
v0.1.3 tata letak paket modul utama ditambah `lawas/`, §10), runtime
native Rust/FFI tetap extension internal `_gui`/`_socket`/dan sebagainya.
Contoh `uji/fixtures/contoh-lama/modul_proyek/`. Diuji awal; **HP sungguhan belum v0.20.0**.
v0.21.0: framework situs kecil (§11) — `html` 40 API, `css` 6 API +
4 konstanta, `javascript` 20 API Jowo utuh tanpa extension native ketika
itu (sejak v0.1.2 `css` memakai extension tipis `_css` hanya untuk satu
tempat badan gaya per proses), plus `situs` di atas `http` memakai
extension native tipis (daftar jalur dan header mentah), contoh
`uji/fixtures/contoh-lama/absensi_situs/` semua `.jowo`. `javascript` bukan transpiler,
`html` API tulisan bukan tipe `Html`, `situs` HTTP polos lokal atau di
belakang proxy yang dipercaya, bukan klaim internet publik. Terverifikasi
di VM (`uji/html_css_js_e2e.py`, `uji/situs_e2e.py` 36/36 di `127.0.0.1`,
regresi penuh `python3 uji/kabeh.py` 36 lulus 0 gagal 0 dilewati, fuzz
9.235); **HP sungguhan belum v0.21.0**. Tingkat produksi yang layak di
PRODUKSI.md. Mengompile — termasuk jalur langsung, `-c`, REPL, dan cache
hit — tetap butuh `rustc`; ini kompiler, bukan interpreter.

Jowo adalah bahasa pemrograman dengan kata kunci, tipe, dan pustaka bahasa
Jawa ngoko. Yang tetap bukan Jawa hanya nama diri dan protokol: `http`,
`https`, `html`, `js`, `ts`, `csv`, `json`, `webkit`, `websocket`,
`sqlite`, `cpu`, `gpu`, `zstd` (sejak v0.48.0 juga nama modul
kompresi Zstandard, `nganggo zstd`), metode HTTP (`"GET"`), nama
lingkungan, dan sejak
v0.20.0 serapan teknis yang diakui `socket` dan `gui` sebagai nama modul
(bukan kata Jawa lama; KAMUS.md §10i), jalur berkas, dan isi tulisan buatan
pengguna sendiri. Serapan lama yang sudah lama menjadi kata Jawa
(`jendela`, `kolom`, `tombol`, `berkas`, `alamat`, `dhata`) tetap dipakai;
itu kata Jawa, bukan campuran baru. Satu pengecualian yang diakui sejak
v0.15.0: `fungsi` adalah serapan teknis Indonesia (bukan kata Jawa
lama), dipilih pengguna proyek sendiri untuk mengganti `kriya`; `iki` kata
Jawa umum (ini) yang makna teknisnya — variabel — ciptaan proyek. Lihat
KAMUS.md dan catatan migrasi lama. Kata teknis ciptaan proyek ini
ditegaskan maknanya di sini, tidak diklaim dari kamus: `papan` (tabel),
`pamilih` (enum), `titipan` (cookie), `sirah` (header), `ajeg` (statis),
`panggonan` (situs), `tontonan` (video), `wadhah` (folder), `sakubeng`
(lingkungan), `rerembugan` (transaksi), `bageyan` (bagian multipart).

## 1. Ejaan dan nama (identifier)

- Nama: huruf atau `_`, lalu huruf/angka/`_`. Tanpa diakritik:
  `e` untuk é/è (`sawise`, `liyane`). `dh` dan `th` ditulis utuh
  (`dhaptar`, `mandheg`, `judhul`, `sithik`, `kothak`).
- Blok memakai indentasi (spasi; tab dihitung 4). Komentar mulai `#`
  sampai akhir baris. Baris kosong dan baris komentar tidak mengubah
  indentasi.
- Tulisan (string) dalam `"..."` satu baris; `\n`, `\t`, `\"`, `\\`
  ditegaskan maknanya (escape).
- Nama yang sama dengan kata kunci Rust diberi akhiran `_jawa` dalam kode
  hasil; pengguna tidak perlu tahu.
- Nama Unicode diterima (huruf menurut Unicode, termasuk aksara Jawa;
  berikutnya huruf/angka/`_`, termasuk `x²`); nama yang lebih lebar
  daripada nama Rust dikodekan heksadesimal dalam kode hasil, nama ASCII
  biasa tidak berubah. Emoji bukan huruf, ditolak. BOM UTF-8 di awal berkas
  sumber dilewati. Berkas sumber harus UTF-8 sah; yang rusak menjadi galat
  yang menyebut posisi byte pertama yang rusak (v0.13.0).

## 2. Kata kunci

`nulis` (cetak), `iki` (variabel), `yen` (jika), `liyane` (selain itu),
`nalika` (ketika), `kanggo … ing … nganti …` (untuk … dalam … sampai …,
inklusif), `fungsi` (fungsi), `mbalekake` (mengembalikan), `bener`,
`salah`, `lan` (dan), `utawa` (atau), `ora` (tidak), `wangun` (struktur),
`pamilih` (enum), `cocogake` (cocokkan/match), `owah` (berubah, dalam
`&owah`), `nganggo` (memakai/impor), `dadi` (menjadi/sebagai). `watak`
(trait), `nglakoni` (impl), `awake`/`Awake` (`&Self`/`Self`), `kosong`
(unit) sejak v0.14.0 (§6a); `kosong` dan `watak` masih boleh menjadi nama
variabel lokal. `wadah` (v0.42.0, menggantikan `jembar` v0.10.2–v0.41.0)
kata resmi kontekstual untuk variabel global: hanya di awal pernyataan
tingkat atas yang diikuti nama, jadi `iki wadah`, `iki umom`, dan nama
lebar `gambar_swara.jembar(...)` tetap berjalan; deklarasi global kata
lama `jembar` ditolak dengan pesan migrasi (`jowo migrasi`). Pengubah
`umom` sesudah `wadah` menandai data bersama satu proses berpengaman
(§9a); `umom` bukan kata ke-58, jadi hitungan tetap 57 kata
aktif/kontekstual. Sejak v0.15.0 `iki` (variabel
dan `iki (a, b) = ...`) dan `fungsi` (fungsi, closure
`fungsi (x: utuh) -> utuh: ...`, tipe `fungsi(A) -> B`, cara
`watak`/`nglakoni`) dipesan seperti kata kunci lain: tidak bisa menjadi
nama variabel, field, cara, atau alias. Kata lamanya `ayo`, `kriya`, dan
alias v0.8 `fungsi` bukan bahasa lagi — di luar tulisan dan komentar itu
galat migrasi yang menyebut penggantinya dengan berkas:baris:kolom;
`piranti/migrasi-tembung-kunci.py` memigrasikan berkas lama
(catatan migrasi lama).

### Tujuh belas kata kontekstual v0.20.0

Hitungan kata khusus Jowo v0.20.0: **21** kata kunci inti yang
dipesan lexer, **27** kata kunci resmi dalam spesifikasi, dan
seluruhnya **57** kata aktif/kontekstual + **0** cadangan.
Ini **bukan** 57 kata inti: 30 kata kontekstual tidak dipesan
lexer, hanya bermakna khusus pada posisi sintaksnya, dan nama
lama di posisi lain tetap boleh dipakai sebagai nama biasa.
`asinkron` dan `enteni` tidak dihitung, karena Jowo memakai
`bebarengan` dan `ngenteni`.

Tujuh belas kata yang dulu cadangan dan aktif kontekstual
sejak v0.20.0 atas pilihan pemilik bahasa pada 21 Desember
2026. Sintaks dan semantik persisnya di
[dokumentasi/23-tujuh-belas-kata-v0200.md](dokumentasi/23-tujuh-belas-kata-v0200.md).

| Kata kontekstual | Makna aktif | Asal |
|---|---|---|
| `tetep` | konstanta/nilai tetap | Jawa umum (tetap) |
| `publik` | penanda boleh dipakai modul lain (`pub`) | serapan teknis modern yang diakui |
| `modul` | fungsi modul sebaris | serapan teknis modern yang diakui |
| `makro` | makro pembangkit kode | serapan teknis modern yang diakui |
| `bebaya` | blok berisiko (`unsafe`) | Jawa umum (bahaya) |
| `njaba` | fungsi dari luar/FFI (`extern`), pasangan `njero` | Jawa umum (luar) |
| `ngasilake` | menghasilkan nilai bertahap (`yield`) | Jawa umum (menghasilkan) |
| `coba` | blok percobaan gaya `try` | Jawa umum/serapan yang sudah Jawa (mencoba) |
| `gabungan` | union tingkat rendah | Jawa umum (gabungan) |
| `paket` | paket/crate antarproyek | serapan teknis modern yang diakui |
| `gawan` | nilai/cara/cabang bawaan (default) | Jawa umum (bawaan) |
| `ngendi` | batas generik rumit (`where`) | Jawa umum (di mana) |
| `dhewe` | akar modul/paket sendiri | Jawa umum (sendiri) |
| `tandha` | label perulangan | Jawa umum (tanda) |
| `abstrak` | bentuk dasar abstrak | serapan teknis modern yang diakui |
| `warisan` | pewarisan (`inheritance`) | Jawa umum (warisan) |
| `aman` | penanda aman (`safe`), pasangan `bebaya` | Jawa umum (aman) |

`mandheg` dan `terusake` (aktif kontekstual sejak v0.18.4):
pernyataan tersendiri di dalam perulangan. `mandheg` keluar
seketika dari perulangan terdalam; `terusake` melewati sisa
putaran ini dan lanjut ke putaran berikutnya (pada `kanggo`
rentang indeks tetap naik, pada `kanggo` koleksi lanjut ke
isi berikutnya). Tanpa label keduanya hanya berlaku untuk perulangan
terdalam; sejak v0.20.0 `tandha label:` memungkinkan
`mandheg label`/`terusake label`. Di luar perulangan —
termasuk di dalam fungsi tanpa perulangan dan di dalam
closure di dalam perulangan — keduanya ditolak Hansip dengan
pesan Bosok dan tidak menghasilkan binari. Karena
kontekstual, nama lama tetap jalan di posisi lain: variabel
`mandheg`/`terusake`, fungsi `mandheg()`, tetepan
`mandheg = bener` di dalam `nalika`, dan pemakaian sebagai
nilai. Contoh aktif: `contoh/03-kontekstual/10-mandheg.jowo`
dan `contoh/03-kontekstual/11-terusake.jowo`; suite
`uji/mandheg_terusake_e2e.py`.

Ketujuh belas kata diaktifkan sebagai fitur nyata berbentuk
kontekstual. Suite membuktikan nama lama di posisi lain tetap
jalan, Hansip memberi pesan Bosok sebab+Ndandani, dokumentasi
Indonesia dan contoh aktifnya ada di `contoh/03-kontekstual/`
serta bab 23. Yang berubah hanya posisi khusus: `mandheg label`/
`terusake label`, panggilan makro `nama!(...)`,
`nganggo paket.x`/`nganggo dhewe.x`, dan akses privat modul
sebaris/paket dependensi.

## 3. Tipe dan literal

| Tipe | Makna |
|---|---|
| `utuh` | bilangan bulat (integer) 64 bit bertanda |
| `pecahan` | bilangan pecahan (float) 64 bit |
| `tulisan` | tulisan (string) |
| `bolean` | `bener` atau `salah` |
| `sambungan` | sambungan TCP |
| `panjaluk` | permintaan HTTP yang sudah diurai |
| `papan` | tabel data CSV/JSON dalam memori |
| `panyimpen` | penyimpan SQLite (pustaka `layanan`) |
| `dhaptar<T>` | daftar (list); boleh bersusun, mis. `dhaptar<dhaptar<tulisan>>` |
| `peta<K,V>` | peta kunci→isi |
| `asil<T,E>` | `Kasil(x)` atau `Kliru(e)` |
| `mbokmenawa<T>` | `Ana(x)` atau `OraAna` |
| `&T`, `&owah T` | pinjaman (borrow), pinjaman berubah (mutable) |
| nama `wangun`, `alias.Jeneng` | `wangun` sendiri atau dari modul |
| `(A, B)`, `kosong` | `gandhengan` (tuple), unit `()` (v0.14.0) |
| `fungsi(A) -> B` | closure/fungsi sebagai nilai (v0.14.0) |
| `Wadhah<T>`, `dinamis<Watak>`, `T.Asil` | `wangun`/`pamilih` umum, obyek trait, tipe terkait/associated (v0.16.0, §6b) |
| `ulir<T>`, `pangirim<T>`, `panampa<T>`, `bareng<T>`, `atom_utuh`, `tembe<T>`, `gaweyan<T>` | thread dan async (v0.16.0, §6c) |
| `json`, `tanggal` | nilai JSON umum bersarang; tanggal/waktu Copy (v0.19.0, §11) |

Literal: `1`, `8080`, `-3` adalah `utuh` i64; `1.0`, `3.5` adalah
`pecahan` f64. Titik hanya menjadi pecahan bila diikuti angka.
`9007199254740993` utuh persis (tidak hilang seperti f64); literal melebihi
i64 ditolak dengan nomor baris, tetapi `-9223372036854775808` sah. Literal
`pecahan` yang melebihi f64 (akan menjadi tak hingga) ditolak dengan nomor
baris sejak v0.13.0, bukan `inff64` dalam kode hasil. **Tidak ada promosi
literal dan tidak ada perubahan otomatis utuh↔pecahan dalam bahasa**:
campuran yang terdeteksi (`a + 2.5` untuk `a` utuh, `f(1)` untuk parameter
`pecahan`) ditolak. Satu-satunya adaptasi adalah argumen API runtime lama
yang f64 (mis. `turu(0)`, port `layani_http(8080, …)`). Konversi eksplisit:
`dadi_utuh`, `dadi_pecahan`, `utuh_dadi_pecahan`, `pecahan_dadi_utuh`,
`tulisan_dadi_utuh`, `tulisan_dadi_pecahan`, `dadi_tulisan`, `json_utuh`,
`sakubeng_utuh`. Pecahan→utuh memotong menuju nol (`7.9`→7, `-7.9`→-7);
NaN atau melebihi i64 panik Jowo dengan pesan jelas. Tulisan yang tidak bisa
dibaca menjadi 0. Catatan: `json_utuh` dan `sakubeng_utuh` masih melewati
jalur lama f64 dalam codegen, jadi jangan dipakai untuk bilangan >2^53.
`[1, 2, 3]` daftar, `{"a": 1}` peta, `Jeneng { bageyan: isi }` `wangun`,
`_` pola lainnya dalam `cocogake`. Anotasi `iki` boleh:
`iki kosong: dhaptar<utuh> = []`. `Kasil(1)`, `OraAna`, `[]`, `{}` tanpa
konteks tipe ditolak dengan nomor baris; `Ana(1)` boleh.

## 4. Operator

Dari yang paling longgar (prioritas paling rendah): `utawa`, `lan`, `==`
`!=`, `<` `>` `<=` `>=`, `+` `-`, `*` `/` `%`, unary `ora` dan `-`, lalu
panggilan/indeks/akses `f(x)` `d[i]` `u.jeneng`, pinjaman `&x` `&owah x`,
dereferensi `*r`. `+` juga menyambung tulisan dengan isi lain seperti v0.8.
`?` adalah postfix dalam ekspresi (`para(84, 2)?`). `utuh` dibagi `utuh`
hasilnya `utuh` bulat (`7 / 2` = 3, `7 % 3` = 1). Perhitungan utuh checked
(diperiksa): luapan (overflow) panik Jowo dengan pesan jelas saat runtime,
tidak membungkus (wrap) diam-diam.

## 5. Kontrol alur

```jowo
yen umur >= 18:
    nulis "Wis diwasa"
liyane:
    nulis "Isih bocah"

nalika i < 5:
    i = i + 1

kanggo j ing 1 nganti 5:      # inklusif: 1 2 3 4 5
    nulis j

kanggo x ing 1 nganti 10:
    yen x == 3:
        terusake              # lewati sisa putaran ini
    yen x == 6:
        mandheg               # keluar dari perulangan ini
    nulis x

cocogake jalur:
    "/": nulis "omah"
    _: nulis "404"
```

Cabang `cocogake` boleh satu perintah sebaris atau blok. Pola literal
utuh/pecahan/tulisan/bolean, `_`, dan pola `pamilih`/`asil`/`mbokmenawa`
dengan ikatan nama. Untuk `pamilih`/`asil`/`mbokmenawa` harus semua varian
atau `_`; varian yang hilang ditolak dengan nomor baris. Penjaga (guard)
v0.14.0: `Gagal(e) yen dawa(e) > 3: ...` — cabang dengan penjaga tidak
menutup variannya; cabang tanpa penjaga atau `_` tetap harus ada.
`kanggo x ing d:` (v0.14.0) melewati daftar; yang dilewati adalah salinan
ketika perulangan dimulai, jadi mengubah daftar di dalam tidak
memperpanjang perulangan. Pengecualian yang disengaja: daftar
ber-isi tidak-`BisaSalin` (`Pungkasan`/interior/`fungsi_owah`/
`fungsi_siji`) tidak bisa di-snapshot tanpa memungkasi elemen
dua kali, jadi `kanggo x ing d:` **memindahkan** `d` ke dalam
perulangan dan tiap elemen dipungkasi tepat sekali selama
perulangan; `d` tidak bisa dipakai lagi sesudahnya dan pesan
Hansipnya menyebut pemindahan itu. Bila daftarnya masih
dibutuhkan sesudah perulangan, iterasi dengan indeks
(`kanggo i ing 0 nganti dawa(d) - 1:`) atau simpan data yang
dibutuhkan sebelum perulangan. Sumber bukan variabel (hasil
panggilan) adalah temporer dan selalu boleh.

`mandheg` dan `terusake` (v0.18.4) adalah kata kontekstual:
pernyataan tersendiri di dalam perulangan. `mandheg` keluar
seketika dari perulangan terdalam dan kode sesudahnya di badan
perulangan tidak dijalankan; `terusake` melewati sisa putaran
ini dan lanjut ke putaran berikutnya — pada `kanggo` rentang
indeks tetap naik seperti biasa (tidak macet), pada `kanggo`
koleksi lanjut ke isi berikutnya, pada `nalika` syarat
diperiksa lagi. Tanpa label keduanya menunjuk perulangan terdalam. Sejak
v0.20.0 label `tandha` aktif: `tandha njaba:` membungkus satu
perulangan, lalu `mandheg njaba`/`terusake njaba` menunjuk
perulangan berlabel itu (bab dokumentasi 23).
Nilai yang hidup di badan perulangan di-drop seperti keluar
lingkup biasa sebelum perulangan ditinggalkan atau putaran
berikutnya dimulai. Di luar perulangan, di dalam fungsi
tanpa perulangan, dan di dalam closure di dalam perulangan,
`mandheg`/`terusake` ditolak Hansip dengan pesan Bosok dan
tidak menghasilkan binari. Di posisi lain keduanya tetap nama
biasa: variabel, fungsi `mandheg()`, tetepan
`mandheg = bener`, dan pemakaian sebagai nilai tidak berubah
makna. Berlaku di backend asli (satu-satunya backend).

## 6. Deklarasi, `wangun`, `pamilih`

```jowo
fungsi tambah(a: utuh, b: utuh) -> utuh:
    mbalekake a + b

wangun Panganggo:
    jeneng: tulisan
    umur: utuh

iki u = Panganggo { jeneng: "Arin", umur: 20 }
nulis u.jeneng, u.umur
```

Parameter tanpa anotasi dan fungsi tanpa `->` bawaannya `utuh` (fungsi
tanpa `mbalekake` bernilai tidak mengembalikan apa-apa, seperti handler);
contoh standar tetap menulis anotasi supaya jelas. Handler dan callback API
runtime masih fungsi yang diberi nama, belum closure (§6a untuk closure
dalam bahasa sendiri).

`pamilih`: satu dari pilihan yang diberi nama; varian boleh tanpa isi atau
dengan isi. Konstruksinya WAJIB memakai nama utuh `Kahanan.Gagal("x")` /
`Kahanan.Siap`, dibuka memakai `cocogake` dengan nama varian:

```jowo
pamilih Kahanan:
    Siap
    Gagal(tulisan)
    Etungan(utuh, tulisan)

iki k = Kahanan.Etungan(5, "lima")
cocogake k:
    Siap: nulis "siap"
    Gagal(e): nulis "gagal", e
    Etungan(n, t): nulis "etungan", n, t
```

Konstruksi `pamilih` antar modul berjalan sejak v0.14.0:
`alat.Kahanan.Siap`, `alat.Kahanan.Gagal("x")`, selain tipe
`alat.Kahanan`, `cocogake` di berkas lain, dan fungsi modul yang
mengembalikan `pamilih` itu.

**Lifetime bernama (Jowo v0.17.0).** Lifetime ditulis gaya
`'a` dalam daftar umum sebelum parameter jinising, pada
fungsi, `wangun`/`pamilih` berisi pinjaman, cara
`&'a awake`/`&'a owah awake`, generik dan batas `watak`,
jinising cekelan, `dinamis<'a, Ringkes>`, dan `tembe<'a, T>`:

```jowo
fungsi pilih<'a>(a: &'a tulisan, b: &'a tulisan) -> &'a tulisan:
    mbalekake a

wangun Panyekel<'a>:
    isi: &'a tulisan

fungsi gawe<'a>(x: &'a tulisan) -> Panyekel<'a>:
    mbalekake Panyekel { isi: x }
```

Elision lama tetap berlaku: satu parameter pinjaman yang
dikembalikan dan cara `awake` tidak wajib menulis lifetime,
jadi program lama tidak berubah. Hubungan outlives ditulis
`'b: 'a`; `'selawase` adalah pinjaman selamanya; `'_` boleh
pada turbofish; pinjaman bersarang harus bernama. Jinising
cekelan `fungsi(&'a tulisan) -> &'a tulisan` adalah
pengikat seperti `for<'a>` untuk bentuk itu. Yang ditolak
jelas dengan sebab dan cara ndandani: pinjaman lokal yang
lolos keluar (termasuk lewat holder), dua sumber `&owah`,
lifetime tidak didefinisikan, ditulis dua kali, atau tidak
dipakai, pinjaman bersarang anonim, dan fungsi FFI `njero`
yang memakai lifetime. `rapikake` menjaga lifetime dan
idempoten. Deklarasi/holder/cara berlifetime bernama saat ini
ditolak jelas di backend asli;
pinjaman elision lama tetap jalan di backend asli. Uji:
`uji/lifetime_mir_e2e.py`.

## 6a. Fitur v0.14.0: `cekelan`, fungsi umum, `watak`, `gandhengan`, rakitan

Contoh utuh yang berjalan: `uji/fixtures/contoh-lama/laporan_biji/`. Semua diperiksa pemeriksa
tipe sebelum rustc; galat di bawah ini adalah galat Jowo dengan nomor baris,
bukan galat rustc.

**`cekelan`** (closure). `iki tikel = fungsi (x: utuh) -> utuh: x * 2`
(badan sebaris adalah ekspresi) atau badan blok dengan pernyataan dan
`mbalekake`. Tipenya `fungsi(utuh, tulisan) -> bolean`; tanpa `->`
artinya `kosong`. Boleh disimpan dalam variabel, daftar, peta, field
`wangun`, muatan `pamilih`, `gandhengan`; dikirim, dikembalikan, dan
dipanggil dari tempat itu (`d[0](x)`, `u.cara(x)`, `gawe()(x)`). Deklarasi
yang diberi nama juga menjadi nilai, termasuk antar modul (`alat.tikel`).
**Closure menangkap salinan variabel ketika dibuat**: mengubah variabel luar
sesudahnya tidak terlihat di dalam, dan mutasi di dalam tidak bertahan antar
panggilan — ini bukan `FnMut` Rust. `wadah` diakses langsung sebagai
global, bukan salinan tangkapan. Menangkap atau mengembalikan pinjaman ditolak.
Callback API runtime (handler HTTP, `webkit.sawise`, dan sebagainya) masih
menerima fungsi yang diberi nama saja.

**Deklarasi umum** (generik). `fungsi pisanan<T>(d: dhaptar<T>) -> T:`.
Batasan (bound) `T: Ringkes lan BisaUrut`; trait bawaan `BisaPadha` (`==`),
`BisaUrut` (urut), `BisaKaton` (menjadi tulisan), selain trait pengguna
(termasuk `alat.Ringkes`). Tipe disimpulkan dari argumen atau konteks; yang
tidak bisa disimpulkan ditolak. Tanpa batasan, `T` hanya boleh dipindahkan,
disalin, disimpan — operator atau cara pada `T` butuh batasan yang cocok.
`wangun`/`pamilih` umum dan argumen tipe eksplisit sejak v0.16.0 (§6b).

**`watak`, `nglakoni`, `cara`** (trait, impl, method):

```jowo
watak Ringkes:
    fungsi ringkesan(awake) -> tulisan

nglakoni Ringkes kanggo Panganggo:
    fungsi ringkesan(awake) -> tulisan:
        mbalekake awake.jeneng

nglakoni Panganggo:
    fungsi nambah_umur(&owah awake, n: utuh):
        awake.umur = awake.umur + n
```

`awake` adalah `&Self` (`&owah awake` untuk mengubah), `Awake` adalah
`Self`. Target boleh `wangun`, `pamilih`, `utuh`, `pecahan`, `tulisan`,
`bolean`. Cara yang hilang, ganda, atau ambigu ditolak. Cara bawaan,
tipe terkait, dan trait umum sejak v0.16.0 (§6b).

**`gandhengan` dan `kosong`** (tuple dan unit).
`iki t: (tulisan, utuh) = ("Arin", 20)`, `t.0`, `t.1 = 21`,
`iki (jeneng, umur) = t`; boleh bersusun dan menjadi kunci peta bila isinya
boleh. `kosong` adalah tipe `()`. Pembacaan field/`gandhengan`/dereferensi
non-Copy adalah salinan (perubahan v0.14.0); `tambah` menerima
`&owah dhaptar`; variabel lokal menang atas fungsi/bawaan yang namanya
sama.

**`rakit_tulisan`** (format). Pola harus literal tulisan:
`rakit_tulisan("jeneng {:<8} umur {:03} skor {:.2} {{tenan}}", ...)`.
Tempat `{}` atau `{:...}` dengan perataan `<` `>` `^`, `0`, lebar, dan
`.presisi`; `{{`/`}}` kurung sungguhan. Pola rusak, jumlah argumen keliru,
atau tipe yang tidak bisa ditulis ditolak sebelum rustc. Belum ada argumen
bernama/indeks, `+`, `#`, atau heksadesimal.

**`owahi_saben(d, f)` / `saring(d, f)` / `lipet(d, wiwitan, f)`**: eager
(langsung dikerjakan), membuat daftar/nilai baru saat itu juga — bukan
iterator malas (lazy). `f` boleh closure atau fungsi yang diberi nama.

Yang ketika v0.14.0 belum ada dan ditambah v0.16.0: `wangun`/`pamilih`
umum, cara bawaan, tipe terkait, async, NLL, reborrow (§6b, §6c, §9). Yang
masih belum ada: iterator malas, `FnMut`, makro, nama lifetime, JSON umum.
Batas-batas itu dinyatakan apa adanya di dokumen ini.

**Pembaruan Jowo v0.17.0 (menggantikan sebagian kalimat di
atas).** Kelas cekelan kini jinising tersendiri:
`fungsi(...) -> ...` adalah Fn (snapshot lama, mutasi di
dalam tidak bertahan antar panggilan),
`fungsi_owah(...) -> ...` adalah FnMut (keadaan bertahan
antar panggilan di backend asli), dan
`fungsi_siji(...) -> ...` adalah FnOnce (panggilan kedua
ditolak Hansip). Koersi hanya naik Fn -> FnMut -> FnOnce;
salinan FnMut/FnOnce ditolak. Tangkapan eksplisit ditulis
`nyekel(...)`: salinan, `&panggon`, `&owah panggon` terpisah
per perangan, dan `pindhah panggon`; variabel bebas yang
tidak disebut ditolak, dan cekelan yang meminjam tidak boleh
lolos dari lingkupnya ke nilai kembali, `dhaptar`, atau
perangan `wangun` — jadi kalimat lama "menangkap atau
mengembalikan pinjaman ditolak" kini persisnya: menangkap
pinjaman boleh di dalam lingkupnya dengan `nyekel(&...)`,
menyimpannya keluar lingkup tetap ditolak. Callback FFI
bertangkapan milik sendiri (`nyekel(pindhah ...)`) jalan di
backend asli; tangkapan `&` untuk callback FFI ditolak. Nama
lifetime juga sudah ada (§6). Yang tetap belum ada: iterator
malas, makro, dan JSON umum sebagai jinising bahasa. Uji:
`uji/closure_async_send_sync_e2e.py`.

## 6b. Generik dan trait (v0.16.0)

Contoh utuh yang berjalan: `uji/fixtures/contoh-lama/umum_watak/utama.jowo`; uji
`uji/umum_watak_e2e.py`. Semua di bawah ini diperiksa pemeriksa tipe dan
Hansip sebelum rustc untuk kasus biasa; rustc tetap penegak terakhir untuk
sisa yang disebut di akhir bagian ini.

**`wangun` dan `pamilih` umum**, termasuk batasan dan `turunan` (derive):

```jowo
wangun Wadhah<T> turunan BisaSalin, BisaPadha, BisaUrut, BisaKaton:
    isi: T
wangun Kothak<T: BisaUrut>:
    isi: T
pamilih Pilihan<T, E> turunan BisaPadha:
    Kasilku(T)
    Kliruku(E)
    Kosong
```

Tipe disimpulkan dari field/muatan dan konteks (anotasi, nilai kembali,
daftar), atau ditulis eksplisit. Konstruksi, field dibaca/diubah, varian,
`cocogake` dengan penjaga, bersarang, dan antar modul
(`alat.Wadhah<utuh> { isi: 1 }`, `alat.Pilihan<utuh, tulisan>.Kosong`)
semua berjalan. Tipe umum harus dipakai field/muatan; definisi yang memuat
dirinya sendiri secara langsung ditolak. `turunan BisaPadha` memberi
`==`/`!=`, `BisaUrut` urutan (dan kesamaan), persis `PartialEq`/
`PartialOrd` Rust dan kondisional pada isinya; tanpa turunan operator itu
galat .jowo. `BisaSalin` dan `BisaKaton` adalah bawaan bahasa bila isinya
bisa (setiap tipe bahasa ini `Clone`; `nulis`/`rakit_tulisan`/
`dadi_tulisan` memakai Debug), jadi menulisnya secara eksplisit hanya
menegaskan dan digalatkan bila isinya tidak bisa (closure, dinamis,
sambungan). `salinan(x)` adalah salinan eksplisit yang hanya membaca
asalnya. Belum ada `Eq`/`Ord` utuh atau turunan hash; `wangun` tidak bisa
menjadi kunci peta.

**Cara, `watak`, dan `nglakoni` umum; batasan majemuk:**

```jowo
nglakoni<T> Wadhah<T>:
    fungsi jupuk(awake) -> T:
        mbalekake awake.isi
    fungsi ganti<U>(awake, x: U) -> Wadhah<U>:
        mbalekake Wadhah { isi: x }
watak Owahi<T>:
    fungsi owahi(awake, x: T) -> T
nglakoni<T: BisaUrut lan BisaKaton> Ringkes kanggo Wadhah<T>:
    ...
fungsi lakokake<T, U: Owahi<T> lan BisaSalin>(u: U, x: T) -> T:
    ...
```

Batasan boleh trait umum, alias modul, ikatan tipe terkait
(`T: Sumber<Asil=utuh>`), `BisaSalin`/`BisaPadha`/`BisaUrut`/`BisaKaton`,
dan merujuk tipe umum lain. Sasaran `nglakoni` hanya `wangun`/`pamilih`
(termasuk umum) atau `utuh`/`pecahan`/`tulisan`/`bolean`. Trait tanpa
cara dan `nglakoni` tanpa blok boleh (`watak Tandha`,
`nglakoni Tandha kanggo A`). Dua cara trait yang namanya sama pada penerima
yang sama adalah ambigu, seperti Rust.

**Tipe terkait** (associated type) **dan cara bawaan** (default method):

```jowo
watak Sumber:
    jinising Asil: BisaKaton
    fungsi jupuk(awake) -> Awake.Asil
    fungsi katrangan(awake) -> tulisan:
        mbalekake rakit_tulisan("sumber {}", awake.jupuk())
nglakoni Sumber kanggo Etungan:
    jinising Asil = utuh
    fungsi jupuk(awake) -> utuh:
        mbalekake awake.n
```

Cara dengan badan dalam trait adalah bawaan: boleh tidak ditulis lagi atau
diganti dalam `nglakoni`, dan badannya diperiksa tipe dan pinjamannya
dengan `awake` sebagai `&Awake` (cara trait terlihat, field konkret tidak).
Tipe terkait boleh berbatasan, selalu `Clone + 'static`, dan ditulis
`Awake.Asil`, `T.Asil`, `Etungan.Asil`, `alat.Etungan.Asil`,
`Wadhah<utuh>.Asil`, atau `utuh.Asil`; yang sudah jelas sama dengan isinya.
Nama yang ambigu atau tidak ada ditolak.

**Dinamis** (trait object) harus eksplisit, tidak ada koersi diam-diam:

```jowo
iki d: dhaptar<dinamis<Ringkes>> = [dinamis<Ringkes>(a), dinamis<Ringkes>(b)]
iki o: dinamis<Sumber<Asil=utuh>> = dinamis<Sumber<Asil=utuh>>(e)
```

Di Rust `Rc<RefCell<dyn ...>>`, bukan `Box<dyn>`: salinan `dinamis`
menunjuk obyek yang sama, cara `&owah awake` boleh dari indeks, dan cara
yang memanggil obyek yang sama lagi di dalamnya bisa panik RefCell. Tipe
terkait harus diikat semua; trait dengan cara umum atau `Awake` polos dalam
tanda tangan (signature) ditolak sebelum rustc. `dinamis<Ringkes>` sendiri
tidak memenuhi batasan `Ringkes` dan tidak bisa ditulis langsung.

**Argumen tipe eksplisit** (turbofish bahasa ini, tanpa `::`):
`kosongku<utuh>()`, `alat.kosongku<utuh>()`, `Wadhah<utuh> { isi: 1 }`,
`Pilihan<utuh, tulisan>.Kasilku(1)`, `Pilihan<utuh, tulisan>.Kosong`,
`u.ganti<utuh>(1)`. Harus lengkap, tanpa `_` atau pinjaman; untuk cara,
argumen itu adalah tipe umum `nglakoni` yang belum jelas dulu, lalu cara itu
sendiri. `a < b` tetap operator; tetapi `a<b>(c)` dibaca panggilan dengan
argumen tipe. Turbofish pada bawaan/pustaka/closure ditolak.

Yang **belum ada**, persisnya: HRTB (`for<'a>`), GAT, blanket impl
(`nglakoni<T> A kanggo T`), `nglakoni` untuk `dhaptar<T>`/`dinamis<...>`,
specialization dan `nglakoni` tumpang tindih, orphan rule utuh Rust (semua
modul .jowo menjadi satu crate Rust, dan trait bawaan hanya lewat
`turunan`, bukan `nglakoni` manual), supertrait, where-clause terpisah,
const generics, nama lifetime, closure umum, iterator malas, dan
`Eq`/`Ord`/hash. Pemeriksa ini bukan solver trait rustc: tumpang tindih atau
rekursi tipe yang mengembang sangat rumit (misalnya
`dhaptar<W<dhaptar<T>>>`) masih bisa sampai ke rustc. Bahasa ini belum
lengkap; batasnya dinyatakan apa adanya.

**Pembaruan Jowo v0.17.0.** Parameter lifetime mendahului
parameter jinising dalam daftar umum yang sama
(`fungsi katon<'a, T: BisaKaton>(x: &'a T) -> ...`,
`wangun Panyekel<'a>`, `pamilih Wujud<'a>`), termasuk batas
`watak` generik berlifetime dan `nglakoni` generik lifetime.
`dinamis<'a, Ringkes>` membawa lifetime obyeknya dan
`dinamis<Ringkes<'_>>` bentuk anonimnya; turbofish kini boleh
`'_`. Variansi: `&'a T` kovarian atas `'a` dan `T`, isi
`&'a owah T` invarian; outlives `'b: 'a` dan batas jinising
terhadap lifetime diperiksa Hansip. Watak bawaan baru:
`BisaBareng` (Sync, §6c) dan `Pungkasan` (drop, §9) boleh
menjadi batas generik seperti `T: BisaBareng lan Pungkasan`.
Dari daftar "belum ada" di atas, nama lifetime sudah ada dan
pengikat jinising cekelan `fungsi(&'a tulisan) ->
&'a tulisan` adalah bentuk seperti `for<'a>` untuk cekelan;
yang tetap belum ada: HRTB umum di luar bentuk itu, GAT,
blanket impl, `nglakoni` untuk `dhaptar<T>`/`dinamis<...>`,
specialization/tumpang tindih, orphan rule utuh Rust,
supertrait, where-clause terpisah, const generics, closure
umum, iterator malas, dan `Eq`/`Ord`/hash. `dinamis` sejak
v0.34.0 jalan di backend asli. Uji:
`uji/lifetime_mir_e2e.py`, `uji/drop_interior_e2e.py`.

## 6c. Async inti; ulir sungguhan dihapus v0.34.0 (riwayat v0.16.0)

**Keadaan v0.34.0:** yang berlaku adalah async inti
`bebarengan`/`ngenteni` di backend asli (satu ulir kooperatif
per proses; bab dokumentasi 28). Ulir sungguhan — misalnya
`wiwit_ulir`, `wiwit_ulir_karo`, `gabung_ulir`, dan ulir
berlingkup `lakokake_ulir_lingkup` — **dihapus berlabel
migrasi**: program lama yang memakainya ditolak jelas dan
harus dimigrasikan ke `bebarengan`/`ngenteni`. `dinamis`
jalan di backend asli. Uraian thread/async di bawah ini
riwayat v0.16.0–v0.17.0, bukan API yang bisa dipakai lagi.

Contoh async inti: `uji/fixtures/contoh-lama/bebarengan/utama.jowo`.
(Riwayat v0.16.0: runtime-nya dulu `native/bebarengan.rs`
std Rust dan program dikompile rustc; sejak async inti
v0.26.0 dan penghapusan mode Rust v0.34.0 itu tidak berlaku.)
Tidak ada `unsafe Send`/`unsafe Sync` dalam runtime ini.

**Thread aman.** Tipenya: `ulir<T>`, `pangirim<T>`, `panampa<T>`,
`bareng<T>`, `atom_utuh`.

```jowo
iki (kirim, tampa) = gawe_saluran<utuh>()
iki gunggung = gawe_bareng(0)
iki u = wiwit_ulir(fungsi () -> utuh:
    kanggo i ing 1 nganti 4:
        kirim_saluran(kirim, i)
        owahi_bareng(gunggung, fungsi (x: utuh) -> utuh: x + i)
    tutup_pangirim(kirim)
    mbalekake 99
)
tutup_pangirim(kirim)
cocogake gabung_ulir(u):
    Kasil(n): nulis n
    Kliru(e): nulis e
iki u2 = wiwit_ulir_karo(tembung, saka_tulisan)   # nilai dipindhah
iki u3 = wiwit_ulir(etung)                        # jeneng fungsi
```

`wiwit_ulir(f) -> ulir<T>` membutuhkan fungsi tanpa parameter;
`wiwit_ulir_karo(nilai, f) -> ulir<T>` memindahkan satu nilai masuk thread
(variabel non-Copy tidak boleh dipakai lagi, diperiksa Hansip). Fungsinya
hanya dua wujud yang jujur: closure literal di tempat itu atau nama fungsi
yang bukan umum (termasuk `alias.fungsi`). Closure lama adalah
`Rc<dyn Fn>` dan tidak `Send` di Rust, jadi variabel closure dan nilai
fungsi yang disimpan ditolak dengan galat .jowo, bukan diakali. Closure
literal thread menjadi closure Rust polos yang dipindahkan (`move`):
tangkapannya salinan ketika dibuat seperti closure bahasa ini lainnya,
setiap tangkapan diperiksa `BisaKirim`; tangkapan
`pangirim`/`bareng`/`atom_utuh` hasil salinan menunjuk obyek yang sama, data
biasa disalin. Parameter fungsi thread tidak boleh pinjaman.
`gabung_ulir(u) -> asil<T, tulisan>`: panik dalam thread menjadi
`Kliru("ulir panik: ...")` (pesan panik Rust tetap dicetak hook panik ke
stderr), gabung kedua lewat salinan menjadi `Kliru` dengan pesan jelas.
Gagal sistem memulai thread adalah panik dengan pesan jelas. (Riwayat
ulir: global lama `jembar` sampai v0.41.0 bersifat thread-local.) Sejak
v0.42.0 `wadah` biasa adalah salinan/cache per worker/proses; data
bersama satu proses memakai `wadah umom` berpengaman (§9a), dan
antarworker proses terpisah tetap salinan masing-masing.

**Batasan `BisaKirim`** (padanan `Send` Rust) diperiksa pemeriksa tipe
sebelum rustc untuk kasus biasa, rekursif lewat
daftar/peta/asil/mbokmenawa/gandhengan/wangun/pamilih. Yang boleh menyeberang:
tipe dasar, `bareng<T>`/`pangirim<T>`/`panampa<T>` bila `T` boleh,
`atom_utuh`, tipe umum dengan batasan `BisaKirim`
(`fungsi k<T: BisaKirim>(x: T) ...`), dan tipe terkait yang trait-nya
berbatasan itu. Yang ditolak: pinjaman, closure dan `dinamis` (Rc),
`sambungan`, `panyimpen`, `ulir`, `tembe`, `gaweyan`, TCP bebarengan, tipe
umum tanpa batasan. Yang diperiksa adalah yang benar-benar menyeberang
(tangkapan, nilai pindah, nilai kembali thread); saluran/bareng lokal berisi
tipe yang tidak BisaKirim tetap boleh dalam satu thread. rustc tetap penegak
terakhir.

**Saluran** tanpa batas (unbounded), banyak pengirim dan banyak penerima:
`gawe_saluran<T>() -> (pangirim<T>, panampa<T>)` (tipe isi harus ditulis),
`kirim_saluran(p, isi) -> bolean`, `tampa_saluran(t) -> mbokmenawa<T>`
(menunggu/blokir), `tutup_pangirim(p)`, `tutup_panampa(t)`. `salinan(p)`
membuat pegangan baru; tutup atau pegangan dibuang mengurangi hitungannya
sekali. Antrean tetap bisa dikuras sesudah semua pengirim tutup, lalu
`OraAna`; kirim kembali `salah` bila pengirim itu tutup atau penerima sudah
habis. Pengirim asli harus ditutup juga bila saluran akan habis. Kirim/tutup
dari thread lain membangunkan penerima blokir dan pekerjaan async.

**Bareng dan atom.** `bareng<T>` adalah `Arc<Mutex<T>>`: `gawe_bareng(isi)`,
`waca_bareng(b) -> T` (salinan di bawah kunci), `pasang_bareng(b, isi)`,
`owahi_bareng(b, fungsi (x: T) -> T: ...) -> T` yang memegang kunci selama
fungsinya berjalan dan kembali nilai baru. Kuncinya tidak
reentrant dan tidak macet diam-diam: `waca_bareng`,
`pasang_bareng`, atau `owahi_bareng` pada `bareng` yang sama
(termasuk lewat pegangan alias hasil `salinan`) dari dalam
fungsi `owahi_bareng` adalah trap jelas berbahasa Jawa
(keluar 101), sama seperti reentry `owah_njero`/`kunci_waca`;
`bareng` lain tetap boleh diakses. Simpan nilai yang dibutuhkan
sebelum `owahi_bareng`, atau kembalikan nilai baru dari
fungsinya. Kunci yang keracunan panik dipulihkan. `atom_utuh` adalah `Arc<AtomicI64>` SeqCst:
`gawe_atom(n)`, `waca_atom(a)`, `pasang_atom(a, n)`,
`tambah_atom(a, n) -> utuh` (nilai baru; penuh adalah panik dengan pesan
jelas, bukan berputar), `ganti_atom(a, n) -> utuh` (nilai lama).

**Async: `bebarengan fungsi` dan `ngenteni`.** Keduanya kata kontekstual,
bukan kata kunci yang dipesan: `bebarengan` hanya di awal perintah yang
langsung diikuti `fungsi`, `ngenteni` hanya bila langsung diikuti nama,
jadi variabel/fungsi lama bernama `ngenteni` atau `bebarengan` tetap
berjalan. Nama API dalam bagian ini juga kalah dari nama pengguna yang sama.

```jowo
bebarengan fungsi turu_banjur(suwene: utuh, nilai: utuh) -> utuh:
    ngenteni turu_milidhetik(suwene)
    mbalekake nilai

bebarengan fungsi utama() -> utuh:
    iki a = wiwit_gaweyan(turu_banjur(200, 1))
    iki b = wiwit_gaweyan(turu_banjur(200, 2))
    iki total = 0
    cocogake ngenteni a:
        Kasil(n): total = total + n
        Kliru(e): nulis e
    cocogake ngenteni b:
        Kasil(n): total = total + n
        Kliru(e): nulis e
    mbalekake total

nulis lakokake_bebarengan(utama())
```

Panggilan `bebarengan fungsi f(...) -> T` kembali `tembe<T>` yang belum
berjalan; `ngenteni tembe<T>` kembali `T`, `ngenteni gaweyan<T>` kembali
`asil<T, tulisan>`. `ngenteni` hanya dalam badan `bebarengan fungsi`
(dalam closure yang dibuat di sana juga tidak boleh); `ngenteni f() + 1`
adalah `(ngenteni f()) + 1` dan `ngenteni f()?` adalah `(ngenteni f())?`,
tetapi field/indeks menempel pada yang ditunggu (`ngenteni wadhah.tembe`),
jadi untuk field hasilnya pakai variabel atau kurung. Hanya fungsi tingkat
atas/modul yang boleh bebarengan; umum, rekursi, antar modul, `tembe`
disimpan dalam daftar/`wangun`, dan fungsi bebarengan sebagai nilai
(`fungsi(...) -> tembe<T>`) semua berjalan. Parameter dan nilai kembali
pinjaman ditolak (`tembe` harus memiliki isinya sendiri; bahasa ini belum
punya nama lifetime), tetapi pinjaman lokal boleh hidup melewati `ngenteni`.
Callback runtime tidak boleh `bebarengan fungsi`. `ngenteni` memindahkan
variabelnya; menunggu lagi lewat salinan sesudah selesai adalah panik dengan
pesan jelas.

API async: `lakokake_bebarengan(tembe<T>) -> T`,
`wiwit_gaweyan(tembe<T>) -> gaweyan<T>` (hanya ketika executor berjalan),
`batalake_gaweyan(g)`, `turu_milidhetik(n) -> tembe<kosong>`,
`ngalah_sedhela() -> tembe<kosong>`,
`wates_wektu(tembe<T>, milidhetik) -> tembe<mbokmenawa<T>>`,
`tampa_bebarengan(t) -> tembe<mbokmenawa<T>>`. Panik pekerjaan menjadi
`Kliru("gaweyan panik: ...")`; panik akar diteruskan. Pembatalan langsung
menetapkan `Kliru("gaweyan dibatalake")` dan future-nya dibuang sebelum poll
berikutnya. `wates_wektu` kembali `OraAna` bila batasnya lewat; tenggat
turu/batas dihitung ketika `tembe` dibuat, milidetik negatif panik dengan
pesan jelas. Bila akar selesai, pekerjaan yang masih ada dibuang bersama
executor-nya.

**Model runtime, jujur.** Executor sendiri satu thread, kooperatif,
Future/Waker sungguhan: tidak ada thread tambahan untuk pekerjaan, tidur,
atau batas waktu, dan tidak ada preemption. Antrean siap bisa dibangunkan
Waker dari thread lain (misalnya saluran). `lakokake_bebarengan` bersarang
dalam executor yang sama adalah panik dengan pesan jelas. Yang blokir adalah
blokir seluruh executor: perhitungan panjang, `turu()` lama,
`tampa_saluran`, TCP lama `sambung`/`waca`, berkas, dan API blokir lainnya.
Macet tetap bisa, misalnya menunggu saluran yang pengirimnya hanya dipegang
pekerjaan itu sendiri. Di balik layar badan `bebarengan fungsi` menjadi
`async fn` Rust yang dibungkus `tembe` bahasa ini, tetapi tipe
tembe/gaweyan dan galatnya dimodelkan dan diperiksa dalam Jowo sebelum rustc
untuk kasus biasa.

**TCP nonblocking.** `ngrungokake_bebarengan(alamat, port) ->
asil<pangrungu_bebarengan, tulisan>` (port 0 boleh),
`port_pangrungu(p) -> utuh`,
`nampa_bebarengan(p) -> tembe<asil<sambungan_bebarengan, tulisan>>`,
`waca_bebarengan(s, paling_akeh) -> tembe<asil<tulisan, tulisan>>`,
`kirim_bebarengan(s, isi) -> tembe<asil<utuh, tulisan>>`,
`tutup_bebarengan(s)`. Soketnya nonblocking sungguhan, tetapi std Rust tidak
punya epoll/kqueue: executor memeriksa lagi kesiapan I/O paling lama setiap
2 ms bila tidak ada pekerjaan siap. Ini bukan reactor epoll dan tidak diklaim
demikian. `waca_bebarengan` adalah satu bacaan yang siap, paling banyak
1..16.777.216 byte, UTF-8 lossy, bisa lebih pendek daripada yang diminta,
`""` bila kawan menutup; bukan pesan utuh. `kirim_bebarengan` menulis semua
byte dan kembali jumlahnya. Sambung (connect) async belum ada karena std
hanya menyediakan connect blokir; `sambung` lama di thread lain adalah jalur
yang didukung.

Yang **belum ada**: cara trait/`nglakoni` dan closure async, executor banyak
thread, connect async, berkas async, saluran dengan batas (backpressure),
`pamilih` kesiapan (select/join set seperti `join_all`),
RwLock/Condvar/semaphore yang terlihat dalam bahasa, thread dengan
nama/ukuran tumpukan, `BisaBareng` (Sync) yang terpisah, dan nama lifetime
untuk `tembe` yang meminjam.

**Pembaruan Jowo v0.17.0.** `bebarengan fungsi
jeneng<'a>(x: &'a tulisan)` menghasilkan `tembe<'a, T>`;
pinjaman boleh hidup melewati `ngenteni`, parameter pinjaman
anonim pada fungsi bebarengan ditolak, dan `tembe` yang
meminjam tidak boleh diberikan ke `wiwit_gaweyan`. Cekelan
async `bebarengan fungsi nyekel(&x) () -> ...` jalan.
`tembe` tidak `BisaKirim` (future tidak Send) dan executor
tetap satu ulir kooperatif. `BisaBareng` (Sync) kini batas
tersendiri di samping `BisaKirim`: skalar, tulisan, `bareng`,
dan `&x` positif; cekelan, `tembe`, dan `dinamis` negatif;
interior `kothak`/`owah_njero` tidak `BisaBareng`,
`kunci_waca` dan `tandha_atom` `BisaBareng` (§9).
`lakokake_ulir_lingkup(fungsi nyekel(&x) () -> T: ...)`
adalah ulir berlingkup: tangkapan `&` membaca, `&owah`
mengubah, hasilnya `asil<T, tulisan>`, konflik perangan yang
sama ditolak (riwayat v0.17.0; ulir sungguhan dihapus
v0.34.0, migrasi async inti). Async inti dan `dinamis`
jalan di backend asli. Dari daftar "belum
ada" di atas, closure async, `BisaBareng` terpisah, nama
lifetime untuk `tembe` yang meminjam, dan
RwLock/Condvar yang terlihat (`kunci_waca`, §9) sudah ada;
yang tetap belum ada: cara trait/`nglakoni` async, executor
banyak thread, connect async, berkas async, saluran berbatas,
`pamilih` kesiapan, semaphore yang terlihat, dan thread
bernama/berukuran tumpukan. Uji:
`uji/closure_async_send_sync_e2e.py`.

## 7. `asil`, `mbokmenawa`, `?`

`asil<T,E>` adalah `Kasil(x)` atau `Kliru(e)`; `mbokmenawa<T>` adalah
`Ana(x)` atau `OraAna`. Tipe generik boleh bersusun. `?` postfix dalam
fungsi yang mengembalikan tipe yang sama meneruskan `Kliru`/`OraAna` ke
pemanggil dan memberi isi `Kasil`/`Ana`; tipe galat `asil` harus sama persis
(tidak ada perubahan galat otomatis), dan `?` di luar fungsi yang cocok
ditolak dengan nomor baris.

```jowo
fungsi para(a: utuh, b: utuh) -> asil<utuh, tulisan>:
    yen b == 0:
        mbalekake Kliru("dipara nol")
    mbalekake Kasil(a / b)

fungsi etung() -> asil<utuh, tulisan>:
    iki n = para(84, 2)?
    mbalekake Kasil(n + 1)
```

API `layanan` baru memakai `asil`/`mbokmenawa` asli; API lama tetap
`""`/`0`/`salah` di v0.9.0 (tidak dipindahkan diam-diam).

## 8. `dhaptar` (daftar) dan `peta`

Daftar: literal `[1, 2, 3]`, kosong `[]` dengan anotasi
(`iki kosong: dhaptar<utuh> = []`), `tambah(d, x)` bila argumen pertama
daftar, `d[i]`, `d[i] = x`, `dawa(d)` (`utuh`). Peta: literal `{"a": 1}`
atau `{}` dengan anotasi, `m["b"] = 2`, `m["a"]`,
`lebokake(m, kunci, isi)`, `jupuk(m, kunci)` mengembalikan `mbokmenawa<…>`,
`ana_kunci(m, kunci)`, `busak(m, kunci)`, `kunci_kabeh(m)`, `dawa(m)`.
Tidak ada `peta_anyar()`/`dhaptar_kosong()`.

## 9. Hansip: peminjaman dan `owah` (NLL, v0.16.0; nama Hansip v0.1.1)

Contoh: `uji/fixtures/contoh-lama/pinjam.jowo`, gabungan `uji/fixtures/contoh-lama/pangolah_laporan/`; uji
`uji/ownership_e2e.py` 54/54 (negatif dengan `$RUSTC` palsu, galat .jowo
berkas:baris:kolom sebelum rustc). Sejak v0.16.0 pemeriksa pinjam — inti
Hansip di `src/hansip.rs`, gerbang utuhnya di §12a — **bukan leksikal lagi**
(v0.3–v0.15 pinjaman selesai di akhir blok): pinjaman hidup hanya selama
variabel yang memegangnya masih dipakai dalam lanjutan program (liveness
pada AST terstruktur). Analisisnya mengerti alur: cabang `yen`/`cocogake`
digabung hanya dari jalur yang jatuh ke bawah (jalur `mbalekake` tidak
ikut), perulangan diperiksa sampai titik tetap (pemakaian dalam perulangan
berikutnya ikut dihitung), dan penetapan ulang mematikan pinjaman lama. Yang
ditolak: memakai sesudah dipindahkan, `&owah` lebih dari satu atau tabrakan
dengan `&`, memakai/mengubah/memindahkan tempat yang sedang dipinjam,
mengembalikan pinjaman ke lokal atau nilai sementara.

```jowo
iki skor = 10
iki m = &owah skor
*m = 20
nulis skor          # oleh: m rampung ing panganggone pungkasan
iki b = &owah s.biji
iki u = &owah s.umur   # perangan kapisah
tambah(d, dawa(d))     # two-phase
iki jeneng = pindhah(s.jeneng)
s.jeneng = "Dien"      # diisi maneh
```

**Tempat per field.** `&owah u.a` dan `&owah u.b` boleh bersamaan; indeks
daftar/peta satu tempat buram (`d[0]` dan `d[1]` dianggap tabrakan, seperti
rustc tanpa split). `wangun`/`pamilih` tetap non-Copy konservatif.

**Reborrow** `&*r`, `&owah *m`, `&owah m.perangan`: `&owah` lewat pinjaman
biasa ditolak, dan induk tidak boleh dipakai selama anak `&owah`-nya hidup;
sesudah anak selesai induk boleh lagi.

**Two-phase borrow** untuk pola cara yang memang ada dalam bahasa:
`tambah(d, dawa(d))`, `tambah(d, d[0])`, `lebokake`/`busak` peta, dan cara
`&owah awake` (`u.nambah(u.umur)`). Penerima dicadangkan dulu — argumen
boleh membaca, tidak boleh mengubah/memindahkan — lalu menjadi `&owah`.

**`pindhah(u.perangan)`** secara eksplisit memindahkan keluar satu field
(juga bersusun dan `gandhengan` `t.1`): field lain tetap boleh dipakai,
field itu harus diisi lagi sebelum dipakai utuh, dan memakai utuh sebelum
diisi ditolak. Membaca field biasa tetap salinan seperti lama; hanya
`pindhah(...)` yang memindahkan keluar. Nama pengguna `pindhah` sendiri
tetap menang.

**Closure dan nilai kembali.** Tangkapan closure adalah salinan ketika
dibuat: harus hidup dan tidak sedang dipinjam `&owah`; sesudah itu closure
tidak memegang pinjaman apa pun. Nilai kembali pinjaman fungsi — persis
satu parameter pinjaman, aturan pemeriksa tipe — dilacak ke argumen pinjaman
itu pada pemanggil.

Keterbatasannya: ini bukan Polonius dan bukan rustc. Liveness per
pernyataan (tabrakan di dalam satu pernyataan yang rustc terima, misalnya
`x = *m + 1` selama `m = &owah x`, tetap ditolak), nilai kembali pinjaman
hanya wujud satu parameter pinjaman itu, tempat lewat hasil
fungsi/indeks bersusun yang tidak diketahui tidak dilacak dan masih bisa
menjadi galat rustc, belum nama lifetime, dan salinan pragmatis bahasa
dipertahankan (membaca field/indeks non-Copy adalah salinan, tulisan dalam
`wangun`/daftar disalin, tangkapan closure salinan). `rustc` tetap penegak
terakhir untuk sisanya.

**Pembaruan Jowo v0.17.0: MIR, lifetime, drop, interior.**
Analisis Hansip kini aliran MIR/CFG, bukan hanya liveness per
pernyataan: liveness per ekspresi dan temporer, loan regions,
cabang/loop/return/trap, pinjaman bersyarat, reborrow dan
two-phase, partial move/init/drop state, dan
place/provenance. Batasan lama "tabrakan di dalam satu
pernyataan tetap ditolak" sudah tidak berlaku untuk bentuk
yang terbukti selesai di pernyataan itu: `x = *m + 1` selama
`m = &owah x` diterima bila `m` tidak hidup sesudahnya dan
ditolak bila masih dipakai. Lifetime bernama, outlives, dan
variansi ada di §6/§6b; nilai kembali pinjaman tidak lagi
hanya wujud satu parameter pinjaman, melainkan mengikuti
hubungan lifetime yang ditulis (elision lama tetap untuk pola
lama).

Drop deterministik: watak bawaan `Pungkasan` dengan
`fungsi pungkasan(&owah awake)` hanya untuk
`wangun`/`pamilih` pengguna; `pungkasi(x)` memindahkan dan
menjalankan hook saat itu juga. Urutan: hook dulu, lalu
perangan/muatan berlawanan arah fungsi; lokal berlawanan
arah fungsi/lingkup; temporer sesudah pernyataan; return,
`?`, cabang, puteran, dan partial move mengikuti keadaan
init/drop MIR. Jinising ber-`Pungkasan`/interior tidak
`BisaSalin`: `salinan()`, tangkapan snapshot, membaca
perangan/indeks yang menyalin, dan `pindhah` perangan keluar
dari jinising ber-`Pungkasan` ditolak jelas. `BisaSalin` adalah
sifat pegangan: `bareng<T>`/`pangirim<T>`/`panampa<T>`/
`atom_utuh` selalu `BisaSalin` berapa pun `T` karena menyalinnya
hanya menambah pegangan ke obyek yang sama dan isinya tidak ikut
disalin (jadi `bareng<owah_njero<utuh>>` boleh `salinan()` dan
memenuhi `T: BisaBareng`), sedangkan
`kothak`/`owah_njero`/`kunci_waca`/`tandha_atom` tidak punya
pegangan yang bisa digandakan dan tetap tidak `BisaSalin`.
`waca_bareng`/`owahi_bareng` tetap menolak isi yang tidak
`BisaSalin` karena keduanya menyalin isinya keluar/masuk.

Penetapan tempat (`d[i] = ...`, `s.perangan = ...`, `*m = ...`)
mengevaluasi sisi kanan dulu dan tempatnya sesudah itu. Sisi
kanan yang mengubah wadah tempat itu sendiri — lewat `&owah`
eksplisit yang tumpang tindih, pegangan `&owah` yang diberikan
ke panggilan, atau builtin pengubah wadah — ditolak Hansip
seragam untuk dhaptar/peta/perangan/deref, karena perubahan
itu bisa membuat penulisan tempatnya trap di luar batas atau
menulis tempat yang keliru sesudah perubahan terjadi. Untuk
tempat indeks/deref (yang bisa batal bila wadahnya menyusut),
parameter `&owah` implisit dan cara `&owah awake` juga
ditolak; untuk perangan `wangun` yang tempatnya tetap, pola
implisit `p.perangan = fungsi(p)` tetap boleh. Simpan hasil
sisi kanan dulu dengan `iki`, baru tetapkan. Perangan kapisah
(`s.a = rusak(&owah s.b)`) dan penetapan variabel utuh
(`d = rusak(&owah d)`) tetap boleh. Drop check
menolak holder yang meminjam melewati umur pemiliknya
(may-dangle). Perbedaan backend dicatat apa adanya: trap
backend asli (keluar 101) tidak menjalankan `Pungkasan`
seperti abort, panik backend rust yang unwinding
menjalankannya. Siklus refcount tidak dijanjikan dipungkasi
dan `ringkih<T>` belum ada.

Mutasi interior aman: `kothak<T>` (Cell, hanya skalar Copy;
`gawe_kothak`/`waca_kothak`/`pasang_kothak`/`ganti_kothak`/
`jupuk_kothak`), `owah_njero<T>` (RefCell;
`gawe_owah_njero`/`karo_owah_njero`/`karo_waca_owah_njero`),
`kunci_waca<T>` (RwLock; `gawe_kunci_waca`/`karo_waca_kunci`/
`karo_owah_kunci`), dan `tandha_atom` (AtomicBool;
`gawe_tandha_atom`/`waca_tandha_atom`/`ganti_tandha_atom`/
`ganti_yen_tandha_atom`), ditambah CAS `ganti_yen_atom` untuk
`atom_utuh`, SeqCst di backend rust. Tidak ada guard
berlifetime/UnsafeCell yang diekspos; reentry
`owah_njero`/`kunci_waca` panik/trap jelas berbahasa Jawa.
`kothak`/`owah_njero` tidak `BisaBareng`, `BisaKirim` bila
isinya `BisaKirim`; `kunci_waca` `BisaKirim` dan `BisaBareng`
hanya bila isinya keduanya (jadi `kunci_waca<owah_njero<utuh>>`
keduanya tidak, sama seperti `RwLock<RefCell>` di Rust);
`bareng<T>`/`pangirim<T>`/`panampa<T>` keduanya bila `T`
`BisaKirim`; `tandha_atom`/`atom_utuh` keduanya; `&T`
`BisaKirim`/`BisaBareng` bila `T` `BisaBareng`, `&owah T`
keduanya bila `T` `BisaKirim`. Backend asli: `kothak`/`owah_njero` jalan,
`kunci_waca`/`tandha_atom`/atom satu ulir dengan semantik API
sama, bukan klaim antar-ulir. Hapus massal `peta` masih
O(n²). Uji: `uji/lifetime_mir_e2e.py`,
`uji/drop_interior_e2e.py`.

## 9a. `wadah`, `wadah umom`, dan bawaan bootstrap (v0.42.0; dulu `jembar` v0.10.2)

`wadah jeneng: tipe = literal` hanya tingkat atas berkas utama; di dalam
fungsi/blok dan dalam modul impor ditolak. Anotasi wajib, tipe hanya
`utuh`, `tulisan`, `bolean`, `dhaptar<utuh>`, `dhaptar<tulisan>`, awal
hanya literal yang cocok (utuh termasuk negatif, `"tulisan"`,
`bener`/`salah`, `[]`). Nama tidak boleh ganda atau tabrakan dengan
fungsi/`wangun`/`pamilih`/alias. Deklarasi boleh membaca, menetapkan,
indeks baca/tulis, `tambah`, `dawa`, urutan tulis fungsi apa saja; sisi
kanan penetapan dan argumen `tambah` dihitung dulu, jadi
`tambah(g, dawa(g))` dan `g[i] = fungsi_sing_ngowahi_g()` bisa.
Pemeriksaan pinjaman tidak melacak ownership `wadah`. Membaca `wadah` utuh
adalah salinan, kecuali `dawa`, indeks, `aksara`, `potong_tulisan`,
`nulis_bita` (dan sejak v0.25.0 `simpen_bita`/`ganti_bita_bageyan`, §9b)
yang meminjam di tempatnya; daftar `wadah` yang diberikan by-value menjadi
salinan, bukan alias. `&`/`&owah` ke `wadah` ditolak dengan pesan jelas.
`wadah` biasa adalah global salinan/cache per worker/proses: worker
proses terpisah melihat salinannya sendiri. Lokal/parameter bernama sama
menang. Kata lama `jembar` (v0.10.2–v0.41.0) sebagai deklarasi global
ditolak sejak v0.42.0 dengan sebab dan `Ndandani:`; `jowo migrasi`
mengubahnya secara sadar sintaks (komentar, tulisan, dan nama lebar
`jembar` tidak dirusak).

`wadah umom jeneng: pengaman = gawe_*(literal)` adalah data bersama
**satu proses**: semua fiber/async dalam proses yang sama melihat obyek
yang sama. Antarworker yang berupa proses terpisah tetap salinan
masing-masing — `wadah umom` tidak diklaim sebagai memori bersama
antarproses. Pengaman wajib, salah satu dari `atom_utuh`,
`tandha_atom`, `kancing<T>`, `kancing_waca<T>`, `kunci_waca<T>` lama
(API lama utuh), `sapisan<T>`, atau `kancing_async<T>`; `wadah umom`
tanpa pengaman ditolak, pengaman tanpa `umom` ditolak, penugasan ulang
`wadah umom` ditolak, dan inisialisasinya hanya `gawe_*` dengan literal
yang cocok. API pengaman: `gawe_kancing`/`karo_kancing`,
`gawe_kancing_waca`/`karo_waca_kancing_waca`/
`karo_owah_kancing_waca`, `gawe_sapisan`/`isi_sapisan`/`ana_sapisan`/
`waca_sapisan`/`karo_sapisan`, dan `gawe_kancing_async`/
`coba_cekel_kancing_async`/`karo_kancing_async`/
`culake_kancing_async`; pola umumnya `gawe_*`/`karo_*`/`isi_*`/`ana_*`/
`waca_*`/`coba_cekel_*`/`culake_*`. `ngenteni` langsung di dalam cekelan
`karo_*` ditolak Hansip. Data bersama ini milik inti bahasa; Laras
hanya framework di atasnya. Penjelasan pemula dan contoh tiap kata ada
di `dokumentasi/30-kata-kunci.md`.

Bawaan baru, utuh semua: `nulis_bita(t, dhaptar<utuh>) -> bolean` (byte
mentah, 8 bit bawah setiap isi, Unix ditambah bit bisa-dijalankan bila bisa,
folder induk tidak dibuat, bukan atomik), `cacah_argumen() -> utuh` (tanpa
nama program), `argumen(i) -> tulisan` (di luar batas `""`, bukan UTF-8
dibaca lossy), `aksara(t, i) -> utuh` (byte, 0 di luar),
`potong_tulisan(t, a, b) -> tulisan` (byte `[a, b)` dijepit, `b <= a`
kembali `""`, potongan tengah UTF-8 lossy), `nulis_galat(t)` (stderr +
baris baru), `metu(utuh)` (flush dulu), `mesin_iki() -> utuh` (arsitektur
mesin yang menjalankan program, dari cfg arsitektur target Rust:
1 = x86_64, 2 = aarch64, 0 = lain; dalam kompiler `jowo` menjadi target
bawaannya, di sana hanya 1 atau 2). `dawa` tulisan adalah byte.

## 9b. `bita` mentah (v0.25.0)

`waca_berkas` adalah tulisan: UTF-8 yang tidak sah kembali kosong, jadi
berkas binari tidak pernah bisa dibaca dari sana, dan `nulis_bita` (§9a)
untuk keluaran kompiler — bukan atomik, mengambil 8 bit bawah setiap isi,
dan menambah bit bisa-dijalankan. Lima bawaan global baru untuk editor heksa
dan pengolah binari, semua `asil<_, tulisan>` (berkas hilang, folder, izin
ditolak, batas dilewati adalah `Kliru` yang menyebut jalurnya, bukan daftar
kosong atau potongan diam-diam), `utuh` ketat, jalur dan daftar dipinjam
(variabel pemanggil tetap bisa dipakai; `wadah` `dhaptar<utuh>` dalam
`simpen_bita`/`ganti_bita_bageyan` dipinjam di tempatnya seperti
`nulis_bita`, argumen lain dihitung dulu). Berkas, bukan modul: sama seperti
`waca_berkas`, tanpa `nganggo`.

- `waca_bita(dalan) -> asil<dhaptar<utuh>, tulisan>` — isi utuh, setiap byte
  persis 0..255 termasuk 0 dan urutan yang bukan UTF-8.
- `ukuran_berkas(dalan) -> asil<utuh, tulisan>` — ukuran dalam byte, tanpa
  membaca isi.
- `waca_bita_bageyan(dalan, wiwit, cacah) -> asil<dhaptar<utuh>, tulisan>` —
  halaman editor: paling banyak `cacah` byte mulai `wiwit`; melewati akhir
  mengembalikan sisanya saja tanpa bantalan (padding), `wiwit` persis di
  akhir atau `cacah` 0 daftar kosong. Negatif dan `wiwit` melewati ukuran
  `Kliru`, tidak dijepit.
- `simpen_bita(dalan, bita) -> asil<utuh, tulisan>` — simpan utuh atomik
  (sementara acak dalam folder yang sama + fsync + rename, seperti
  `nulis_berkas`), kembali jumlah byte. Tidak menambah bit bisa-dijalankan;
  izin Unix berkas lama dibawa persis (hanya 0o777, bit khusus
  setuid/setgid/sticky tidak); folder induk tidak dibuat.
- `ganti_bita_bageyan(dalan, wiwit, cacah_lawas, bita_anyar) ->
  asil<utuh, tulisan>` — `cacah_lawas` byte mulai `wiwit` dalam berkas yang
  sudah ada diganti `bita_anyar`, sisanya disalin mengalir ke sementara,
  fsync, rename; kembali ukuran baru. Satu API untuk menimpa (jumlah sama),
  menyisipkan (`cacah_lawas` 0), menghapus (daftar kosong), menambah di
  akhir, dan memotong, tanpa memuat berkas besar utuh.

**Keterbatasannya.** `dhaptar<utuh>` i64 per byte (8 byte RAM per byte berkas,
ditambah salinan sementara), jadi baca utuh paling banyak 8 MiB
(daftarnya 64 MiB), simpan utuh (`simpen_bita`) paling banyak 64 MiB
sejak v0.14.0 (binari kompiler Jowo sendiri melewati 8 MiB; daftarnya
512 MiB, jadi bukan untuk berkas besar sembarangan), dan satu bagian — dibaca atau byte baru — paling banyak
1 MiB; melewati itu `Kliru` yang menyebut ukurannya, tidak pernah dipotong.
Berkas lebih besar dibaca per halaman dan disimpan per bagian.
`ganti_bita_bageyan` biayanya: setiap simpan menyalin berkasnya utuh dan
butuh ruang kosong sebesar ukurannya dalam folder yang sama (penyimpanan
penuh = `Kliru`, aslinya utuh), dan beberapa bagian terpisah adalah beberapa
panggilan — masing-masing atomik sendiri, semuanya tidak bersamaan, dan bila
ukurannya berubah jalankan dari bagian paling akhir supaya awalnya tidak
bergeser. Tidak ada tulis di tempat (in-place): lebih cepat untuk berkas
raksasa, tetapi gagal di tengah meninggalkan berkas setengah baru.

**Aturan berkas.** Hanya berkas biasa; folder, perangkat, FIFO, socket
ditolak dengan pesan jelas. Membaca mengikuti symlink; menyimpan menolak
symlink (rename akan mengganti symlink-nya sendiri, bukan tujuannya —
sebutkan jalur sebenarnya). Isi yang disimpan harus 0..255; yang di luar
`Kliru` dengan indeks (berbeda dengan `nulis_bita` lama). Berkas hanya-baca
ditolak walaupun rename dalam folder yang boleh ditulis sebenarnya bisa
menimpa. Rename berarti inode baru: hard link lain masih menunjuk isi lama,
ACL/xattr tidak dibawa, waktu perubahan baru. Berkas yang berubah ukurannya
ketika dibaca/disalin menjadi `Kliru` bila terlihat (baca utuh yang tumbuh
melewati batas, bagian yang pendek di tengah, ganti yang ukurannya berbeda di
akhirnya); perubahan isi sama panjang oleh proses lain tidak bisa dideteksi
tanpa kunci berkas, dan kunci internal proses hanya menyeragamkan thread
program ini. Terverifikasi VM `uji/bita_e2e.py` 95/95 (semua 256, acak
deterministik, batas persis dan satu byte di atasnya, ganti pada berkas
8 MiB + 1, izin sebagai `nobody`, tipe keliru tanpa rustc); HP belum.

## 10. Modul dan `nganggo` (v0.20.0, seperti Python)

```jowo
nganggo gui
nganggo socket
nganggo http
nganggo socket dadi s
nganggo hitung
nganggo toko
nganggo dhata
nganggo gambar_swara dadi m
nganggo "modul/alat.jowo" dadi alat
```

**Pustaka standar terpisah, menjadi paket/library sejak v0.1.3.** Folder
`pustaka/` di samping binari `jowo` memuat `pustaka/README.md` dan 27 berkas
`.jowo` (25 di v0.1.3, ditambah `gui/komponen.jowo` dan
`webview2/utama.jowo` di v0.1.4), tanpa berkas `.jowo` tingkat atas dan
tanpa `njero/` lagi. Delapan modul utama adalah paket folder:
`web/utama.jowo` ditambah bagian `web/html.jowo`, `web/css.jowo`,
`web/javascript.jowo`, dan `web/situs.jowo` di dalamnya, serta
`gui/utama.jowo` ditambah `gui/komponen.jowo`, `data/utama.jowo`,
`sistem/utama.jowo`, `media/utama.jowo`, `layanan/utama.jowo`,
`webkit/utama.jowo`, dan `webview2/utama.jowo` (browser Windows,
eksperimental; loader resmi Microsoft di `pustaka/webview2/loader/x64/`).
Sejak v0.18.0 modul utamanya **sembilan** dengan
`trapan/utama.jowo` (aplikasi desktop HTML/CSS/JS lintas
platform, §10b dan §11) dan seluruh pustaka menjadi 42 berkas
`.jowo`; angka 27 berkas/delapan modul di atas adalah keadaan
v0.1.3–v0.1.4.
Empat belas nama lama tinggal di `lawas/`: `html`, `css`, `javascript`,
`situs`, `http`, `socket`, `jagad_maya`, `pandeleng`, `dhata`, `json`,
`unicode`, `proses`, `tanggal`, dan `gambar_swara` (masing-masing
`lawas/<nama>.jowo`). Bagian `html`/`javascript` dalam paket `web` adalah
Jowo utuh (§11), `css` Jowo plus extension tipis `_css` sejak v0.1.2 hanya
untuk cache badan gaya, `situs` Jowo plus extension native tipis `_situs`.
Shim `lawas/pandeleng.jowo` meneruskan paket `gui` sendiri
(`nganggo gui dadi _`), jadi isinya sama persis tanpa salinan; `lawas/`
bukan arsip mati utuh, karena `web` tetap memakai
`lawas/http`/`socket`/`jagad_maya`, `data` memakai `lawas/json`/`unicode`,
dan `sistem` memakai `lawas/tanggal`. Semua nama `nganggo` persis sama
seperti sebelum v0.1.3; modul standar diimpor dengan nama polos, tanpa jalur
dan tanpa kutip.

**Modul sendiri dan paket.** `nganggo hitung` berarti `hitung.jowo` dalam
folder yang sama dengan berkas yang mengimpor; `nganggo toko` berarti paket
folder `toko/utama.jowo`. Alias `nganggo socket dadi s`. Impor kutip lama
`nganggo "modul/alat.jowo" dadi alat` tetap berjalan; jalurnya relatif
terhadap berkas yang mengimpor, bukan folder kerja. Contoh gabungan
`uji/fixtures/contoh-lama/modul_proyek/`.

**Berkas `.jawa` lama ditolak (sejak Wojo v0.1.0, tetap di Jowo v0.2.0).**
Hanya `.jowo` yang dibaca. Berkas `.jawa` dalam CLI langsung, `-o`,
`rapikake`, `peling`, impor kutip, `utama` dalam `jowo.proyek`, atau `uji/`
proyek adalah galat satu pesan yang sama: menyebut berkasnya, `.jowo`, dan
`piranti/migrasi-jowo.py`. Modul nama polos yang hanya ada `<nama>.jawa`
atau `<nama>/utama.jawa`-nya juga pesan migrasi itu, bukan "tidak ketemu".
Ekstensi lain galat "bukan berkas .jowo". Alat migrasinya mengubah `*.jawa`
menjadi `*.jowo` termasuk rujukan impor kutip,
`wojo.proyek`/`jawa.proyek`/`jawac.proyek` menjadi `jowo.proyek`, env
`WOJO_*`/`JAWA_*` yang dikenal menjadi `JOWO_*`, dan
`warnani_wojo`/`warnani_jawascript` menjadi `warnani_jowo` (kontrak v0.2.0
di catatan rilis versi itu; env `WOJO_*` dalam runtime hanya fallback bila
`JOWO_*` tidak disetel, bukan nama aktif); satu tujuan yang sudah ada
menolak seluruh jalannya, berkas lama disimpan bawaannya (`--hapus-lama`
untuk menghapus, `--dry-run` untuk rencana saja).

**Pencarian nama polos** (`src/modul.rs`): nama modul standar **dipesan** —
nama dalam daftar pustaka standar di atas langsung dipetakan resolver
eksplisit v0.1.3: modul utama ke `pustaka/<nama>/utama.jowo`, nama lama ke
`pustaka/lawas/<nama>.jowo`, `JOWO_PUSTAKA` bila env itu disetel, bila tidak
`pustaka/` di samping binari `jowo`; folder lokal dan `JOWO_DALAN` tidak
dilihat. Tidak ada fallback ke tata letak datar lama
(`pustaka/<nama>.jowo` atau `pustaka/njero/`), sehingga instalasi campuran
binari baru dan pustaka lama gagal dengan pesan jelas, bukan diam-diam
memakai berkas lama. Untuk pengembangan, binari hasil bootstrap atau
`target/debug` yang tidak punya `pustaka/` di sampingnya juga melihat
`pustaka/` di akar proyeknya. Nama lain dicari berurutan: (1) folder berkas
yang mengimpor, (2) folder-folder dalam `JOWO_DALAN` (pemisah jalur sistem,
`:` Unix/`;` Windows, seperti `PYTHONPATH`; yang kosong dilewati). Untuk
nama bukan standar itu, `<nama>.jowo` dan `<nama>/utama.jowo` yang ada
keduanya dalam folder yang sedang dicari adalah galat rancu yang menyebut
keduanya, bukan satu menang diam-diam; folder yang lebih dulu dalam urutan
menang atas yang belakangan.

**Perbedaan yang disengaja dari Python.** Berkas lokal yang namanya sama
dengan modul standar tidak pernah menimpa pustaka standar, dan juga tidak
ditolak. `nganggo tanggal` selalu modul standar, walaupun folder pengimpor
atau `JOWO_DALAN` memuat `tanggal.jowo`/`layanan.jowo` sendiri — program
lama yang foldernya kebetulan memuat berkas seperti itu tetap berjalan.
Berkas lokal senama itu hanya bisa diimpor memakai jalur kutip
(`nganggo "tanggal.jowo" dadi tanggal`). Perbedaan kedua: tidak ada kode
eksekusi tingkat atas dalam modul yang diimpor (di bawah), dan tidak ada
impor ketika berjalan — `nganggo` hanya di tingkat atas, semua diselesaikan
ketika mengompile.

**Lapisannya, jujur.** Berkas `.jowo` dalam paket modul utama dan
`pustaka/lawas/` benar-benar dibaca dan diurai kompiler setiap modul
diimpor, dan boleh memuat fungsi/konstanta Jowo sungguhan — misalnya
`socket.ngrungokake_lokal` (fungsi di `pustaka/lawas/socket.jowo`),
`http.SUKSES`/`http.ORA_KETEMU`, `gui.JEMBAR_BAKU`/`gui.DHUWUR_BAKU`,
`json.tulisan_kosong()`, `unicode.kosong(s)`, dan `tanggal.MENIT_SADINA`
(1440) — hitungan API v0.19.0 di §11 adalah hitungan extension native-nya,
pembungkus dan konstanta berkas ini di atasnya. Tetapi runtime native-nya —
Rust dan FFI GTK, WebKit, OpenSSL, TCP, dan kawan-kawannya — tetap extension
internal `_gui`/`_socket`/`_http`/dan sebagainya, seperti `_json` di
CPython, badannya di `native/` (di bawah). Tanda tangan `gui`, `webkit`, dan
`webview2` terlihat dalam berkas pustakanya sendiri sebagai blok `njero`;
extension lain masih tabel statis `src/pustaka.rs`. Berkas pustaka mengimpor
extension-nya, dan fungsi extension itu diteruskan ke pengimpor; untuk
extension `njero`, fungsi atau konstanta .jowo yang namanya tabrakan
ditolak, bukan menang diam-diam. Nama berawalan `_` hanya boleh diimpor dari
dalam pustaka standar; program pengguna yang menulis `nganggo _gui` ditolak
dengan pesan yang menyuruh menulis nama standarnya tanpa `_`. Jadi pustaka
standar belum utuh Jowo, dan berkas `.jowo`-nya juga bukan hiasan.

**Deklarasi `njero` (v0.1.4, hanya pustaka standar).** Tanda tangan
extension `gui` (156), `webkit` (62), dan `webview2` (19, v0.1.4) ditulis
dalam berkas pustakanya sendiri dan dibaca kompiler setiap modul diimpor;
tidak ada tabel atau salinan komentar di Rust yang bisa drift, dan tidak ada
bungkus .jowo per fungsi yang akan memecah callback dengan nama, tipe,
atau pinjaman:

```jowo
nganggo _gui
nganggo "komponen.jowo" dadi _

njero _gui:
    fungsi jendela(id: &tulisan, judhul: &tulisan, jembar: pecahan, dhuwur: pecahan) -> bolean
    fungsi tandha(jendela: &tulisan, id: &tulisan, teks: &tulisan) -> bolean lawas label
    fungsi tombol(jendela: &tulisan, id: &tulisan, label: &tulisan, aksi: fungsi()) -> bolean
```

`njero` kata kontekstual (`njero <alias>:` persis di awal pernyataan), bukan
kata kunci lexer baru, jadi variabel atau fungsi lama bernama `njero`
tetap berjalan. Setiap baris fungsi tanpa badan: `->` wajib, parameter
wajib bertipe, tanpa tipe umum dan tanpa badan. Nama standar di depan;
`lawas <nama>` opsional di akhir berarti nama lama masih berjalan dan itu
simbol runtime-nya (`gui.tandha` dan `gui.label` keduanya `__gui_label`).
Tipenya tulisan tipe Jowo biasa tetapi whitelist-nya ketat
(`src/pustaka.rs`, mencakup semua tipe API yang ada): `utuh_lawas` hanya
nilai kembali (f64 runtime lama yang sebenarnya hitungan utuh, diubah
codegen menjadi i64; `webkit.nomer_http`, `webkit.cacah_unduhan`), callback
hanya `fungsi()`, `fungsi(sambungan, panjaluk)`, atau
`fungsi(tulisan) -> tulisan` dan selalu nama fungsi, bukan closure,
pinjaman dan callback bukan nilai kembali, `kosong` bukan parameter. Koersi
batas API lama tidak berubah: literal `utuh` masuk `pecahan` dan
`dhaptar<utuh>` masuk `&dhaptar<pecahan>` grafik persis seperti tabel lama,
karena yang berubah hanya tempat tanda tangannya.

Blok `njero` hanya sah di tingkat atas berkas kanonik di bawah folder
pustaka standar, tidak pernah berkas utama: kode pengguna, modul lokal,
REPL, `-c`, dan stdin ditolak Hansip; yang bersarang dalam
fungsi/blok/closure juga. `rapikake` dan `peling` per berkas tetap
berjalan pada berkas pustaka, karena parser menerima wujudnya dan pemuat
modul yang memutuskan tempatnya. Alias blok harus extension yang memang
diimpor berkas itu dan extension-nya harus yang termigrasi
(`gui`/`webkit`/`webview2`); satu blok per extension per Program; nama,
alias, dan nama parameter tidak ganda; nama tidak berawalan `_`; dan tidak
tabrakan dengan fungsi/konstanta .jowo berkas itu atau terusannya
(`dadi _` dan awalan). Registry API milik Program, dibangun sesudah semua
modul dimuat — blok `njero` mengisi extension-nya, tabel statis dikonversi —
jadi cache CLI, yang sudah memuat hash sumber semua modul yang dimuat, tidak
basi ketika fungsi berubah. Extension termigrasi yang diimpor tetapi
bloknya tidak dimuat, blok yang rusak, dan fungsi yang simbolnya tidak
ada dalam runtime yang dipilih target semuanya galat **lingkungan** yang
menyebut pustaka rusak, bukan Bosok yang menyalahkan kode pengguna. Extension
lain — `data`, `sistem`/proses, `media`, `layanan`, json/tanggal/unicode,
`_web`/`_http`/`_socket`/`_situs`/`_css` — belum termigrasi dan masih
internal; blok `njero` untuk extension seperti itu ditolak supaya tidak ada
dua sumber kebenaran.

Komponen GUI yang memang bisa ditulis Jowo ada di
`pustaka/gui/komponen.jowo`, diteruskan `gui/utama.jowo` memakai `dadi _`:
`gui.panyurung(induk, id, mendatar)`, `gui.isian_katandha(induk, id, tandha, awal)` (tandanya `id + "_tandha"`), dan `gui.bilah_kahanan(induk, id, awal)`,
semua `-> bolean`, tanpa callback (callback native harus nama fungsi,
tidak bisa diterima komponen .jowo), dan hanya memakai API yang berjalan di
GTK3 dan Win32. Semantik gagal: bolean gabungan, langkah berikutnya tidak
dijalankan bila yang pertama gagal, dan tidak ada rollback karena API GUI
tidak punya jalur menghapus widget. Tidak ada logika GUI .jowo lama yang
dipindahkan ke sini, dan pembantu runtime Rust tidak bisa pindah karena
runtime tidak bisa memanggil modul .jowo. Akibatnya harus jujur: komponen
memanggil `_gui`, sehingga **`nganggo gui` (dan `pandeleng`) sekarang selalu
menyisipkan runtime GUI dan di Linux menautkan GTK3 bila diimpor**, walaupun
hanya membaca `gui.JEMBAR_BAKU`: GTK3 harus ada ketika mengompile, walaupun
linker bisa membuang ketergantungannya dari binari yang tidak memanggil GUI
sama sekali. Membuang fungsi modul yang tidak dipakai (DCE) pekerjaan
mendatang. Program yang tidak memakai GUI tetap tidak menautkan GTK, dan
`webkit` dan `webview2`, yang tidak punya komponen .jowo, tetap hanya
disisipkan bila dipanggil.

Runtime native tinggal di `native/`, bukan modul Cargo dan tanpa include
antar-runtime: `dhasar.rs`, `gui_linux.rs` (GTK3), `gui_windows.rs` (Win32),
`webkit_linux.rs`, `webview2_windows.rs` (Win32 + COM WebView2),
`ikon_gtk.rs`, dan
`data`/`media`/`web`/`layanan`/`bebarengan`/`proses`/`json`/`tanggal`/`unicode`.
Setiap berkas disisipkan `include_str!` apa adanya di akar kode hasil
buatan, urutannya di `src/codegen.rs`.

Karena itu **binari `jowo` tidak boleh dipisahkan dari folder `pustaka/`-nya**:
mengimpor modul standar ketika foldernya hilang, atau berkas modulnya hilang,
gagal dengan galat jelas yang menyebut sebabnya, bukan diam-diam memakai
salinan yang ditanam. Menyalin atau memindahkan `jowo`, `pustaka/` harus ikut
di sampingnya, atau `JOWO_PUSTAKA` ditunjuk ke foldernya. Sebaliknya,
**program hasil kompile tidak butuh `pustaka/` ketika berjalan**:
fungsi/konstanta modul sudah dikompile masuk, dan runtime Rust yang
dipakai disisipkan codegen ke kode bangkitan (`include_str!` berkas
`native/` di `src/codegen.rs`; `gui` selalu bila diimpor seperti di atas,
lainnya hanya bila benar-benar dipakai), lalu menjadi satu binari —
satu-satunya pengecualian `webview2`, yang `WebView2Loader.dll` x64 resmi
dan lisensinya disalin kompiler di samping .exe dan harus ikut bila .exe-nya
dipindahkan (bukan folder `pustaka/`, dan Runtime Evergreen-nya tetap
prasyarat sistem). Prasyarat sistem yang sudah ada sebelumnya tetap berlaku —
pustaka Linux native untuk `pandeleng`/`webkit`/`layanan`, ffmpeg/Node untuk
`gambar_swara`/`jagad_maya`, dan berkas bawaan/data programnya sendiri bila
dipakai — tetapi bukan folder `pustaka/` dan bukan `rustc`.

Transitif boleh, berkas sama (jalur kanonik sama) dimuat sekali,
siklus/berkas hilang/alias ganda/alias yang menimpa nama lokal ditolak dengan
pesan yang menyebut berkasnya; nama yang tidak ketemu di mana pun menyebut
jalur yang dicari dan daftar modul standar. Modul yang diimpor hanya boleh
berisi `nganggo`, `fungsi`, `wangun`, `pamilih`, `watak`, `nglakoni`,
konstanta literal tingkat atas (termasuk konstanta utuh besar), dan — hanya
dalam berkas pustaka standar — blok `njero`; pernyataan yang menjalankan kode
hanya di berkas utama, dan `wadah`/`wadah umom` juga hanya di sana. `nganggo` hanya di
tingkat atas. Tipe antar berkas ditulis `hitung.Ringkesan` (juga
`&hitung.Ringkesan`); pemeriksa tipe dan pinjam memakai tanda tangan
aslinya, termasuk fungsi yang diteruskan dari extension internal.

Batas yang diakui: **bebarengan (async inti, §6c) tetap sintaks dan tipe
global, bukan modul** — tidak ada modul standar `bebarengan`, dan ulir sungguhan dihapus v0.34.0.
Tidak ada registry atau dependensi jaringan: `JOWO_DALAN` hanya folder lokal
yang ditunjuk sendiri, dan kode di sana dan di `JOWO_PUSTAKA` adalah kode yang
dipercaya, dikompile masuk program.

Batas muatan v0.13.0 (`src/modul.rs`, semua galat jelas): rantai impor paling
dalam 128 berkas, paling banyak 4096 modul, setiap berkas paling besar
8 MiB, semua sumber paling besar 32 MiB; hanya berkas `.jowo` biasa. Batas
bersarang di §12.

## 10a. Berkas bawaan (`gawan`)

`wadhah_gawan(tandha) -> asil<tulisan, tulisan>` dan
`dalan_gawan(dalan) -> asil<tulisan, tulisan>`: berkas yang ikut program
(HTML/CSS, CSV, gambar, berkas statis), disebut relatif terhadap berkas
`.jowo` yang memuat panggilan itu, setiap modul sendiri-sendiri seperti
impor. Argumen harus relatif dan menyebut berkas/folder sungguhan; kosong,
mutlak, NUL, dan `"."` menjadi `Kliru`. `wadhah_gawan` mengembalikan folder
berkasnya sesudah tandanya terbukti ada di dalamnya (jadi jalur hasil seperti
`oyod + "/bangunan"` boleh belum ada), `dalan_gawan` mengembalikan jalur
berkasnya sendiri; keduanya kanonik.

Ketika mengompile, codegen mencatat folder berkas mutlak dan jalur relatif
dari folder keluaran binari ke folder berkas itu. Runtime mencoba berurutan: (1) relatif binari seperti
ketika dikompile, (2) folder binari sendiri, (3) folder berkas ketika
dikompile; setiap calon hanya diterima bila tandanya ada. Cwd tidak dicari.
Karena itu paket yang dipindahkan bersamaan dalam tempat relatif yang sama
seperti ketika dikompile menemukan bawaannya di mesin lain — contoh paket
harus dikompile ke tempat akhir dalam paket, bukan dikompile di tempat lain
lalu binarinya disalin masuk — dan binari yang dipindahkan sendirian tetap
menemukan proyeknya asalkan folder proyeknya masih ada. Jalur langsung/cache
(kunci cache program bawaan memuat folder setiap modul), `-c`/stdin/REPL
(relatif folder sekarang), `-o`, dan `asil/<nama>` lewat jalur yang sama.
Galat hilang menyebut tanda, semua jalur yang dicari beserta asalnya, dan cara
memperbaikinya. Ini bukan berkas yang ditanam dalam binari; bawaannya harus
masih ada di disk, jalur bukan UTF-8 tidak bisa, prasyarat runtime (Node/Bun,
ffmpeg) tidak berubah, dan data yang ditulis pengguna bukan bawaan.

## 10b. Tujuh modul utama (v0.22.0; v0.1.4 delapan dengan `webview2`)

v0.21.0 terlalu pecah: membuat satu situs menuntut mengingat
`html`, `css`, `javascript`, `situs`, dan kadang `http`/`socket`
sekaligus. Koreksi pengguna proyek di v0.22.0: semuanya satu
framework `web`, dan modul lain diringkas per kebutuhan. Kode dan
contoh baru hanya diajarkan **7 modul utama** ini:

| Modul utama | Isi | Dependensi |
|---|---|---|
| `web` | satu framework web: `html_` halaman/komponen yang di-escape, `css_` gaya responsif tanpa CDN, `js_` naskah browser yang dirancang aman (bukan transpiler), `rute_` rute/API JSON/formulir/statis/header keamanan, `http_` server dan permintaan/respons mentah, `socket_` TCP mentah, `ts_` alat TypeScript/HTML/CSS/JS eksternal | hanya pustaka standar Rust; Node/Bun hanya dicari saat `ts_` benar-benar dipanggil. Tidak menautkan WebKitGTK, OpenSSL, SQLite, atau Argon2 |
| `gui` | GUI desktop native GTK3: jendela, tombol, tabel, tab, gambar, grafik, dialog, papan kode | GTK3 Linux native, hanya bila dipakai |
| `data` | papan CSV/JSON tanpa awalan, `json_` JSON umum bertipe dan bersarang RFC 8259, `aksara_` tulisan Unicode per titik kode | hanya pustaka standar Rust; SQLite tidak masuk sini |
| `sistem` | proses eksternal tanpa shell tanpa awalan, `wektu_` tanggal dan waktu ISO 8601/lokal/UTC | pustaka standar Rust dan libc sistem untuk waktu lokal |
| `media` | gambar, suara, dan video | `ffmpeg`/`ffprobe` eksternal, hanya saat dipanggil |
| `layanan` | HTTPS, SQLite, WebSocket server/klien, multipart, sesi, CSRF, sandi, kripto portabel, klien HTTP aman, klien OAuth2 (rincian `LAYANAN-KRIPTO-WEBSOCKET-OAUTH2.md`) | OpenSSL + SQLite + Argon2 Linux native |
| `webkit` | browser dan trapan desktop WebKitGTK | WebKitGTK 4.1 Linux native; terpisah karena berat, terutama di proot |

**v0.1.4 modul utamanya menjadi 8:** `webview2`, satu
jendela browser Windows Microsoft Edge WebView2 (Evergreen Runtime
terpasang + `WebView2Loader.dll` x64 resmi di samping .exe),
khusus Windows x64 dan terpisah dari `webkit` maupun `gui`; rinci
API dan batasnya di bagian `webview2` §11. Eksperimental: belum PC
Windows/Runtime sungguhan.

**v0.18.0 modul utamanya menjadi 9:** `trapan`, aplikasi
desktop HTML/CSS/JavaScript lokal lintas platform seperti
satu API 13 fungsi dan satu kode yang sama persis
di Linux (GTK3 + WebKitGTK 4.1) dan Windows x64 (Win32 +
Microsoft Edge WebView2), jembatan perintah allowlist
`window.jowo.timbali`/`rungokake`, logika/validasi/data di
Jowo, aset folder lokal tanpa CDN. `gui` native tetap pilihan
ringan terpisah; `webkit`/`webview2` mentah tetap untuk browser
khusus platform dan API-nya tidak berubah. Prasyarat dan
batas: Linux desktop + WebKitGTK (berat RAM di proot HP),
Windows WebView2 Runtime Evergreen terpasang +
`WebView2Loader.dll` di samping `.exe` (belum didukung tanpa Runtime itu), Windows satu jendela trapan per proses, aset
folder belum ditanam ke binari. Rinci API persis dan
keamanannya di bagian `trapan` §11; bab belajarnya
`dokumentasi/22-trapan-lintas-platform.md`; contohnya
`uji/fixtures/contoh-lama/absensi_desktop/`.

Berkas, lingkungan, dan argumen tetap fungsi bawaan global
(`waca_berkas`, `nulis_berkas`, `sakubeng`, `argumen`, dan
kawan-kawannya), bukan modul. Bebarengan (ulir/async) juga tetap
sintaks dan tipe global. SQLite sengaja tidak dimasukkan ke `data`:
runtime-nya satu paket dengan OpenSSL dan Argon2 di `layanan`, jadi
`data` tetap bisa statis dan jalan di HP tanpa pustaka sistem itu.
`webkit` sengaja terpisah dari `web` dan `gui` karena WebKitGTK
berat di proot. **Mode jendela situs belum ada di v0.22.0** —
ditunda, bukan diam-diam dijanjikan; situs dibuka di browser, dan
jendela desktop memakai `gui` native atau trapan `webkit` yang
sudah ada.

Satu impor web yang utuh:

```jowo
nganggo web

fungsi omah(klien: sambungan, p: panjaluk):
    web.rute_kaca(klien, 200, web.html_kaca("Halo", "id", web.css_gaya("otomatis"), "", [web.html_isi_utama([web.html_judhul(1, "Halo " + web.rute_isi_pitakon(p, "jeneng"))])]))

fungsi siji(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{\"id\":\"" + web.rute_json_lolos(web.rute_isi_dalan(p, "id")) + "\"}")

iki a = web.rute_jupuk("/", omah)
iki b = web.rute_jupuk("/api/wong/:id", siji)
web.rute_mlaku("127.0.0.1", 8765)
```

Contoh itu dikompile dan dijalankan sungguhan saat rilis ini
diverifikasi (halaman dan API-nya di `127.0.0.1`), bukan hanya
ditulis di dokumen. Contoh paketnya `uji/fixtures/contoh-lama/absensi_situs/`
(`nganggo web` untuk seluruh web-nya, ditambah `data` dan
`sistem`) dan `uji/fixtures/contoh-lama/modul_ringkas/` (`web` + `data` + `sistem`,
jendelanya terpisah di `jendela.jowo` dengan `gui`). HTTP `web`
untuk lokal atau di belakang proxy tepercaya — **bukan klaim
internet publik**; batas produksinya di PRODUKSI.md.

**Kompatibilitas: nama lama tidak hilang.** `html`, `css`,
`javascript`, `situs`, `http`, `socket`, `jagad_maya`, `dhata`,
`json`, `unicode`, `tanggal`, `proses`, `gambar_swara`, dan
`pandeleng` tetap ada sebagai shim kompatibilitas/deprecated dan
kode lama tetap jalan; dokumen dan contoh baru saja yang tidak
lagi mengajarkannya. Tabel migrasinya:

| Nama lama | Kode baru |
|---|---|
| `html.<nama>` | `web.html_<nama>` |
| `css.<nama>` | `web.css_<nama>` |
| `javascript.<nama>` | `web.js_<nama>` |
| `situs.<nama>` | `web.rute_<nama>` |
| `http.<nama>` | `web.http_<nama>` |
| `socket.<nama>` | `web.socket_<nama>` |
| `jagad_maya.<nama>` | `web.ts_<nama>` |
| `web.<nama>` lama untuk TypeScript (mis. `web.kasedhiya`) | tetap jalan tanpa awalan; bentuk barunya `web.ts_<nama>` |
| `dhata.<nama>` | `data.<nama>` (papan tanpa awalan) |
| `json.<nama>` | `data.json_<nama>`; tipenya `json` atau `data.json` |
| `unicode.<nama>` | `data.aksara_<nama>` |
| `proses.<nama>` | `sistem.<nama>` (tanpa awalan) |
| `tanggal.<nama>` | `sistem.wektu_<nama>`; tipenya `tanggal` atau `sistem.tanggal` |
| `gambar_swara.<nama>` | `media.<nama>` |
| `pandeleng.<nama>` | `gui.<nama>` |
| `layanan`, `webkit` | tidak berubah |

**Lapisannya jujur.** Ini terusan/re-export di kompiler, bukan
salinan logika dan bukan runtime baru: sejak v0.1.3 implementasi
`.jowo` HTML/CSS/JavaScript/situs yang sama tinggal di dalam paket
`web` (`pustaka/web/html.jowo`, `css.jowo`, `javascript.jowo`, dan
`situs.jowo`), `pustaka/web/utama.jowo` publik meneruskannya dengan
awalan, dan shim nama lama di `pustaka/lawas/` meneruskan berkas
yang sama tanpa awalan. Jujurnya `lawas/` bukan arsip mati
seluruhnya: beberapa berkasnya tetap bahan modul utama — `web`
memakai `lawas/http.jowo`, `lawas/socket.jowo`, dan
`lawas/jagad_maya.jowo`; `data` memakai `lawas/json.jowo` dan
`lawas/unicode.jowo`; `sistem` memakai `lawas/tanggal.jowo`. Karena
itu paket **wajib** menyertakan `pustaka/` utuh (paket modul utama,
`lawas/`, dan `pustaka/README.md`) di samping binari `jowo`; binari
yang dipisah dari folder itu gagal jelas saat mengimpor modul baku.
Program hasil kompile tetap tidak butuh `pustaka/` saat jalan.
Runtime native Rust/FFI tetap extension internal kompiler (`_gui`,
`_http`, dan seterusnya), bukan klaim pustaka baku
seluruhnya Jowo. (Riwayat Tahap 3: logika backend asli modul
utama ditulis Jowo di pustaka di atas pustaka sistem; sejak
v0.34.0 tidak ada runtime/backend Rust di paket/source.)

Rincian tanda tangan tiap API tetap di §11 dengan nama asalnya;
awalan v0.22.0 di atas adalah pintu barunya, dan shim lama pintu
kompatibilitas ke implementasi yang sama. Deklarasi internal
berawalan `_` di bagian `pustaka/web/` (`html`/`css`/`javascript`/
`situs`) tidak diteruskan ke pengguna.


## 10c. Produksi besar tahap 1 (v0.23.0): server kuat, operasional, PostgreSQL

Tahap 1, bukan klaim selesai: sambungan terus (keep-alive), berhenti rapi (graceful shutdown),
unggahan besar mengalir, log JSON, tanda permintaan (request id),
metrik, keadaan sehat/siap, pengaturan lingkungan yang diperiksa, dan PostgreSQL dengan
pool+migrasi. Yang masih kurang — audit independen, lockout/MFA/reset
sandi, sesi antar-proses, HTTP/2, paket .deb/Docker, bukti jalan lama
dan beban di HP, TLS PostgreSQL E2E — ditulis di PRODUKSI.md, dan
tahap ini **bukan otomatis layak internet publik skala besar, uang,
atau kesehatan**. Terverifikasi di VM (`uji/produksi_server_e2e.py`
34/34, `uji/postgres_e2e.py` 48/48 melawan PostgreSQL 16.16
sungguhan, `uji/contoh_produksi_e2e.py`); **HP sungguhan belum**.

**Perubahan perilaku yang disengaja dari v0.22.0.** Server HTTP/1.1
dan TLS kini sambungan terus (keep-alive) secara bawaan: maks 100
permintaan per sambungan, sambungan diam (idle) ditutup sesudah 5 detik,
`Connection: close` klien selalu dihormati, HTTP/1.0 tutup secara
bawaan kecuali meminta `Connection: keep-alive` jelas, dan permintaan
terakhir dalam batas dijawab `Connection: close`. Klien benar
(browser, curl, `http.client`) membaca `Content-Length` dan tidak
merasa apa-apa selain lebih cepat; **klien mentah yang membaca sampai
soket tutup harus mengirim `Connection: close`** atau membaca
`Content-Length`. Sambungan yang tutup sebelum byte pertama (probe)
kini diam, bukan dijawab 400. SIGTERM/SIGINT di Unix kini berhenti
rapi, bukan membunuh proses di tempat; sinyal kedua memaksa keluar
130. Batas laju per-IP kini juga menghitung permintaan berikutnya di
sambungan terus, jadi keep-alive bukan jalan melewati batas laju.

API server dan operasional, di `web` dengan awalan `http_` (nama yang
sama tanpa awalan di modul `http`; semua `utuh` asli, nilai di luar
rentang mengembalikan `salah` dan tidak mengubah apa pun; pengaturan
adalah keadaan proses, yang sudah jalan tidak diputus):

- `http_atur_sambungan_akeh(akeh) -> bolean` — sambungan bersamaan
  satu server 1..512, bawaan 64. Kelebihan: HTTP polos 503 +
  `Retry-After` lalu ditutup, TLS hanya ditutup. Tetap satu thread per
  sambungan, belum HTTP/2/epoll; 512 di HP kecil pilihan sadar, bukan
  bawaan. Batas per-IP lama (`rute_atur_wates`/`atur_wates_sambungan`,
  1..512 bersamaan dan 1..1.000.000 per menit, bawaan 16 dan 600)
  tetap jalan di bawahnya.
- `http_atur_terus_sambung(panjaluk_akeh, meneng_dhetik) -> bolean`
  — 1..10.000 permintaan per sambungan (bawaan 100; 1 berarti mati,
  seperti v0.22.0) dan 1..300 detik diam (bawaan 5).
- `http_atur_wates_wektu(sirah_dhetik, isi_dhetik) -> bolean` —
  tenggat total per fase, bukan per baca: header 1..600 detik (bawaan
  10, tameng slowloris; lewat = 408), isi 1..3.600 detik (bawaan 30;
  naikkan untuk unggahan besar di jaringan lambat).
- `http_atur_mandheg_rapi(dhetik) -> bolean` — 0..300 detik
  (bawaan 10) menunggu permintaan yang berjalan saat SIGTERM/SIGINT.
  Server langsung berhenti menerima sambungan baru, sambungan diam
  ditutup, `http_siyap()` jadi `salah`; yang masih jalan sesudah batas
  ditinggal dan putaran melayani kembali. 0 = tidak menunggu.
- `http_atur_unggahan(wadhah, wates_bita) -> bolean` dan
  `http_pateni_unggahan() -> bolean` — tanpa panggilan ini isi
  > 1 MiB tetap 413 seperti sebelumnya. Bila diaktifkan, isi sampai
  1 MiB tetap di memori dan yang lebih besar mengalir sepotong-sepotong
  ke berkas sementara di `wadhah` (nama acak 128 bit buatan server,
  `create_new`, izin 0600 di Unix) sampai `wates_bita` total
  1..2.147.483.648. Kelewat batas/putus di tengah/gagal ditulis:
  berkas sementara dihapus dan handler tidak dipanggil. Berkas hanya
  hidup satu permintaan. Tanpa kuota disk total, isi tidak diperiksa
  jenisnya, folder itu jangan dilayani statis, dan multipart
  `layanan` tetap membaca isi memori saja (bagian > 1 MiB jadi berkas
  mentah di sini, bukan bagian).
- `http_tandha_panjaluk(p) -> tulisan` — request id buatan server
  sendiri, sama dengan header `X-Request-Id` respons dan isian log
  JSON. `X-Request-Id` dari klien sengaja tidak dipercaya/diteruskan.
- `http_ukuran_isi(p) -> utuh`, `http_unggahan_ana(p) -> bolean`,
  `http_unggahan_dalan(p) -> tulisan` (`""` bila isi di memori),
  `http_unggahan_simpen(p, tujuan) -> asil<tulisan, tulisan>` (tidak
  pernah menimpa berkas yang ada; nama tujuan urusan aplikasi, jangan
  pakai nama dari klien apa adanya), `http_unggahan_busak(p) ->
  bolean`.
- `http_atur_rupa_cathetan(rupa) -> bolean` — `"tulisan"` (bawaan,
  baris lama) atau `"json"` (satu obyek JSON per permintaan:
  `wektu_unix_milidhetik`, `tandha_panjaluk`, `cara`, `dalan` tanpa
  query, `kode`, `suwene_milidhetik`, `bita_isi`). Keduanya tidak
  pernah memuat query, cookie, header (termasuk `Authorization`), isi,
  atau alamat klien; rahasia di jalur sendiri tetap terlihat.
- `http_metrik_panjaluk() -> utuh`, `http_metrik_kode(kode) -> utuh`,
  `http_metrik_sambungan_aktif() -> utuh`,
  `http_metrik_rata_milidhetik() -> pecahan`,
  `http_metrik_paling_suwe_milidhetik() -> pecahan`,
  `http_metrik_json() -> tulisan` (termasuk `ditolak_laju` dan
  `ditolak_kebak`). Ringkasan rata + paling lama, **tanpa persentil**,
  tanpa jalur/alamat/tanda.
- `http_siyap() -> bolean`, `http_kahanan_json() -> tulisan`,
  `rute_dalan_kahanan(pola) -> bolean` (GET 200 selama siap, 503
  sejak berhenti rapi), `rute_dalan_metrik(pola) -> bolean`. Health
  hanya proses ini; basis data dan gantungan luar urusan aplikasi.
  Rute metrik tidak pernah terdaftar sendiri dan jangan dibuka ke
  internet publik tanpa pemeriksaan sendiri.

Pengaturan lingkungan yang diperiksa, di `sistem` (tidak disetel =
bawaan; disetel tetapi rusak = `Kliru` yang menyebut nama dan sebab,
**tanpa nilai itu sendiri**; nama harus bentuk nama lingkungan, maks 128
karakter):

- `sakubeng_utuh_aman(jeneng, baku, paling_sithik, paling_akeh) ->
  asil<utuh, tulisan>` — bilangan bulat utuh dalam rentang; bawaan sendiri
  harus dalam rentang; `+5`, pecahan, dan sisa karakter ditolak.
- `sakubeng_tulisan_aman(jeneng, baku) -> asil<tulisan, tulisan>` —
  kosong atau karakter kontrol ditolak.
- `sakubeng_bolean_aman(jeneng, baku) -> asil<bolean, tulisan>` —
  persis `bener`/`salah`, `true`/`false`, `ya`/`ora`, `1`/`0`.

Nama global lama `sakubeng`/`sakubeng_utuh` yang diam-diam kembali ke
bawaan tetap jalan untuk kode lama.

**PostgreSQL** di `layanan`, 18 API `pg_*`, lewat `libpq.so.5` sistem
(paket `libpq5`; atau jalur persis `JOWO_LIBPQ`) yang di-`dlopen`
**hanya saat `pg_*` pertama dipanggil** — tidak pernah masuk
`DT_NEEDED`, jadi program SQLite/HTTPS lama jalan tanpa libpq
(dibuktikan E2E) dan `jowo` sendiri tidak membutuhkannya saat
mengompile. Alamat sambungan hanya dari lingkungan `JOWO_DATABASE_URL`
lalu `DATABASE_URL` (yang kosong dianggap tidak ada); **tidak ada
argumen DSN**, bentuk apa pun yang diterima libpq termasuk `sslmode`
dan `connect_timeout`, dan galat dibersihkan dari DSN utuh dan sandi
(pesan server tetap bisa memuat nilai data yang ditolak, seperti klien
PostgreSQL lain). Pool, sambungan, dan hasil adalah tanda `utuh`
(handle) dari satu hitungan, bisa diserahkan ke thread lain; ambil
sambungan sendiri per pekerjaan. Semua `asil<utuh, tulisan>` kecuali
yang disebut lain:

- `pg_bukak_pool(maks, wates_entuk_ms)` — maks 1..64, tunggu
  0..600.000 ms; sambungan pertama dibuat langsung supaya
  lingkungan/libpq/server keliru gagal di sini. Batas tunggu hanya untuk
  pool; sambungan baru bisa melewatinya bila server diam — atur
  `connect_timeout` di DSN.
- `pg_tutup_pool(pool)`, `pg_jupuk_sambungan(pool)`,
  `pg_balekake_sambungan(s)` (1 = sehat kembali ke pool, 0 = rusak/
  tutup dibuang; transaksi menggantung di-ROLLBACK dulu; tanda tidak
  bisa dipakai lagi), `pg_versi_server(s) -> tulisan`.
- `pg_takon(s, sql, isian)` dan `pg_takon_nul(s, sql, isian)` —
  `dhaptar<tulisan>` atau `dhaptar<mbokmenawa<tulisan>>`
  (`OraAna` = NULL sungguhan), terikat `$1..$n` lewat `PQexecParams`,
  tidak pernah ditempel ke SQL, satu perintah per panggilan.
  `pg_lakokake`/`pg_lakokake_nul` sama, mengembalikan cacah baris yang
  kena (DDL umumnya 0).
- `pg_cacah_baris(a) -> utuh`, `pg_cacah_kolom(a) -> utuh`,
  `pg_jeneng_kolom(a, kolom) -> tulisan`,
  `pg_kothak(a, baris, kolom) -> mbokmenawa<tulisan>` (di dalam batas
  `OraAna` = NULL; di luar batas/tanda tidak ada juga `OraAna`, jadi
  periksa cacah dulu), `pg_tutup_asil(a)`.
- `pg_wiwit_rerembugan(s)`, `pg_rampungake_rerembugan(s)`,
  `pg_batalake_rerembugan(s)` — transaksi milik sambungan itu;
  komit transaksi rusak atau tanpa transaksi ditolak.
- `pg_migrasi(s, nomer, jeneng, sql)` — nomor > 0 urut naik, nama maks
  200 byte, tabel `jowo_migrasi`, sidik SHA-256, advisory lock,
  idempoten (1 = baru dijalankan, 0 = sudah tercatat persis sama), isi
  berubah atau nomor yang tertinggal ditolak, migrasi gagal tidak meninggalkan
  separuh skema. SQL migrasi kode tepercaya pemrogram (boleh banyak
  perintah), bukan tempat isian pengguna. Hanya maju, tidak ada
  migrasi turun.

Keterbatasan PostgreSQL: tipe teks PostgreSQL saja (bolean `t`/`f`,
`bytea` `\x...`, pakai `$1::bigint` dan sejenisnya bila server tidak
bisa menduga), hasil utuh di memori maks 100.000 baris dan 4.096 hasil
belum ditutup (pakai `LIMIT` dan `pg_tutup_asil`), tanpa COPY, hasil
biner, kursor mengalir, atau LISTEN. TLS PostgreSQL urusan DSN libpq
dan **belum diuji E2E**. Di HP perlu `libpq5` dan server PostgreSQL
yang benar-benar jalan bila dipakai; paket Jowo tidak
membawanya.

Contohnya `uji/fixtures/contoh-lama/produksi_lokal/` (web+sistem, data berkas lokal,
`127.0.0.1`, tanpa PostgreSQL; plus `deploy/` systemd/Caddy/cadangan/
rollback) dan `uji/fixtures/contoh-lama/produksi_postgres/` terpisah. Satu larian beban
VM x86_64 saat rilis ini diverifikasi: 4.000 permintaan, 8 sambungan
terus, 0,272 detik, 14.704,0 permintaan/detik, galat 0 — loopback,
handler JSON kecil, log mati, **bukan** angka HP atau internet.


## 10d. GUI lengkap, proses latar, editor banyak tab (v0.24.0)

`gui` 85 -> **156** (71 baru; shim `pandeleng` sama persis),
`sistem`/`proses` +7 proses latar. Tanpa crate/pustaka sistem baru:
GTK3/GDK3/GLib/Cairo yang sudah ditautkan program gui, proses hanya std Rust
+ `kill` libc. Satu tabel tanda tangan di `src/pustaka.rs` menjalankan
typeck/hansip/codegen/validasi modul. ID unik global, thread utama saja,
callback fungsi tanpa parameter (keadaan dibaca getter), gagal
`salah`/`""`/`-1` dengan pesan jelas. Indeks/piksel `utuh`; koordinat kanvas
dan nilai slider `pecahan` dengan adaptasi literal utuh di batas API lama.

Perilaku dan batas: pohon berkas dimuat malas (akar terbuka dan terpilih,
folder lain baru dibaca ketika pertama dibuka), yang tersembunyi dan non-UTF8
dilewati, folder dulu urut nama, maks 2000/folder, dalam maks 32, jalur
mutlak tekstual tanpa membuka symlink; bukan folder = salah. Tombol x tab
tidak menutup sendiri: callback membaca `kaca_arep_tutup()`, memastikan
sendiri, lalu `tutup_kaca_tab` (registry halaman + turunan dibersihkan dulu,
ID boleh dipakai lagi); `atur_reged_tab` hanya tanda terlihat. Grid
kolom/baris 0..=63 span 1..=64 tumpang tindih ditolak; paned bagian 1 tidak
ikut mengembang. Edit kotak tabel semua kolom, isi tetap tulisan, model
berubah sebelum callback; `atur_kothak_tabel` tidak memanggil callback.
Seret-letakkan hanya berkas lokal text/uri-list (jaringan/host lain dibuang,
aksi salin, maks 1000, runtime tidak membuka/menyalin berkasnya); clipboard
sistem yang sama Ctrl+C, maks salin 4 MiB, tanpa pengelola clipboard isinya
hilang ketika program keluar. Menu konteks satu per sasaran (di pohon/tabel
baris yang diklik kanan dipilih dulu; widget tanpa jendela sendiri tidak
menerima klik GTK). Slider/saklar lewat getter/`nalika_owah` lama; kalender
`YYYY-MM-DD`, tanggal tidak ada ditolak, nama bulan/hari locale mesin; warna
`#rrggbb` tanpa alpha. Saringan dialog: ekstensi tanpa titik
alfanumerik/`-`/`_`, maks 32, maks 16 karakter, "Kabeh berkas" pilihan
kedua, simpan tidak menambah ekstensi sendiri. `saben` 10..=3600000 ms;
`animasi_katon` memudarkan kebeningan (opacity) 0..=10000 ms, bukan gerakan
tata letak. Kanvas daftar bentuk retained maks 10.000, koordinat finite
|n|<=100000 dari kiri-atas tanpa skala sendiri, mouse hanya tombol kiri,
tulisan font toy Cairo "Sans".

Proses latar: `lakokake_latar` argumen/batas persis `lakokake` (tanpa shell,
stdin ditulis lalu ditutup, 1..=3600 detik, 1024..=16MiB per aliran, grup
proses sendiri di Unix), nilai kembali >0 atau -1, maks 16 pekerjaan per
thread. `priksa_latar`: -3 berjalan, -2 batas waktu (grup dimatikan),
-4 dimatikan pengguna, -1 tidak dikenal, lainnya kode keluar (sinyal Unix
128+n). Keluaran/galat kumulatif sejak awal. **Keterbatasannya:** batas waktu
baru ditindak ketika priksa/keluaran/galat dipanggil; tidak ada thread
penjaga. Keadaan per thread. Bukan sandbox.

Notifikasi desktop dan tray **tidak dibuat**: tidak ada tray/daemon
notifikasi D-Bus yang terbukti di Xvfb/proot HP. Belum ada: ikon per
berkas/berkas tersembunyi di pohon, menyusun ulang tab memakai seret, edit
kotak hanya kolom tertentu, slider berdiri, alpha warna, kanvas
gambar/transformasi, drag sumber, animasi tata letak. Mode jendela situs
tetap ditunda.

Editor (`ide-jowo/`): banyak tab, satu per berkas,
isi/kursor/kotor per tab sendiri; pohon berkas malas + paned seret + menu
konteks; berkas diseret membuka tab; dialog saringan `.jowo`;
Rapikake/Peling/Kompile/Lakokake proses latar dengan keluaran mengalir dan
Batalake, hanya satu alat per waktu, hasil Rapikake dibuang dengan pesan
jelas bila tab berubah/ditutup selama berjalan. Berkas sama dikenali dari
jalur mutlak tekstual (symlink boleh tab kedua), sesi tidak disimpan. Contoh
`uji/fixtures/contoh-lama/galeri_gui/`. Bukti VM/Xvfb: `uji/gui_lengkap_e2e.py` 148/148,
`uji/editor_e2e.py` 194/194 ketika rilis itu; v0.1.1 menambah
**Edit > Priksa Hansip** dan menu konteks (§12a), uji editor pohon ini 197;
**HP dan Wayland belum**.

Tanda tangan persis (dari tabel `src/pustaka.rs`; urutan parameter seperti
perilaku di atas; `fungsi` nama fungsi tanpa parameter):

### gui (71)

- `wit_berkas(tulisan, tulisan, tulisan) -> bolean`
- `dalan_wit_kapilih(tulisan) -> tulisan`
- `anyarake_wit(tulisan) -> bolean`
- `atur_oyod_wit(tulisan, tulisan) -> bolean`
- `bukak_simpul_wit(tulisan, tulisan) -> bolean`
- `tutup_simpul_wit(tulisan, tulisan) -> bolean`
- `simpul_wit_kabukak(tulisan, tulisan) -> bolean`
- `pilih_wit(tulisan, tulisan) -> bolean`
- `nalika_aktif_wit(tulisan, fungsi) -> bolean`
- `kaca_tab_bisa_tutup(tulisan, tulisan, tulisan, fungsi) -> bolean`
- `kaca_arep_tutup() -> tulisan`
- `tutup_kaca_tab(tulisan) -> bolean`
- `atur_tandha_tab(tulisan, tulisan) -> bolean`
- `tandha_tab(tulisan) -> tulisan`
- `atur_reged_tab(tulisan, bolean) -> bolean`
- `reged_tab(tulisan) -> bolean`
- `nomer_kaca_tab(tulisan) -> utuh`
- `pilih_kaca_tab(tulisan) -> bolean`
- `kaca_tab_aktif(tulisan) -> tulisan`
- `grid(tulisan, tulisan) -> bolean`
- `kothak_grid(tulisan, tulisan, utuh, utuh, utuh, utuh) -> bolean`
- `atur_grid_ajeg(tulisan, bolean) -> bolean`
- `paned(tulisan, tulisan, tulisan) -> bolean`
- `bageyan_paned(tulisan, tulisan, utuh) -> bolean`
- `atur_panggonan_paned(tulisan, utuh) -> bolean`
- `panggonan_paned(tulisan) -> utuh`
- `atur_tabel_bisa_diowahi(tulisan, bolean) -> bolean`
- `nalika_kothak_tabel_owah(tulisan, fungsi) -> bolean`
- `baris_kothak_owah(tulisan) -> utuh`
- `kolom_kothak_owah(tulisan) -> utuh`
- `atur_kothak_tabel(tulisan, utuh, utuh, tulisan) -> bolean`
- `nalika_berkas_diseret(tulisan, fungsi) -> bolean`
- `berkas_diseret() -> dhaptar<tulisan>`
- `salin_clipboard(tulisan) -> bolean`
- `isi_clipboard() -> tulisan`
- `menu_konteks(tulisan, tulisan) -> bolean`
- `atur_tooltip(tulisan, tulisan) -> bolean`
- `tooltip(tulisan) -> tulisan`
- `popover(tulisan, tulisan) -> bolean`
- `tampilake_popover(tulisan) -> bolean`
- `tutup_popover(tulisan) -> bolean`
- `slider(tulisan, tulisan, pecahan, pecahan, pecahan) -> bolean`
- `saklar(tulisan, tulisan, bolean) -> bolean`
- `saklar_urip(tulisan) -> bolean`
- `atur_saklar(tulisan, bolean) -> bolean`
- `kalender(tulisan, tulisan) -> bolean`
- `tanggal_kalender(tulisan) -> tulisan`
- `atur_kalender(tulisan, utuh, utuh, utuh) -> bolean`
- `pilihan_warna(tulisan, tulisan, tulisan) -> bolean`
- `warna_kapilih(tulisan) -> tulisan`
- `atur_warna(tulisan, tulisan) -> bolean`
- `dialog_bukak_berkas_saringan(tulisan, tulisan, dhaptar<tulisan>) -> tulisan`
- `dialog_simpen_berkas_saringan(tulisan, tulisan, tulisan, dhaptar<tulisan>) -> tulisan`
- `saben(tulisan, utuh, fungsi) -> bolean`
- `mandheg_saben(tulisan) -> bolean`
- `animasi_katon(tulisan, bolean, utuh) -> bolean`
- `kabeningan(tulisan) -> pecahan`
- `kanvas(tulisan, tulisan) -> bolean`
- `atur_warna_kanvas(tulisan, tulisan) -> bolean`
- `atur_kandel_kanvas(tulisan, pecahan) -> bolean`
- `latar_kanvas(tulisan, tulisan) -> bolean`
- `garis_kanvas(tulisan, pecahan, pecahan, pecahan, pecahan) -> bolean`
- `kothak_kanvas(tulisan, pecahan, pecahan, pecahan, pecahan, bolean) -> bolean`
- `bunder_kanvas(tulisan, pecahan, pecahan, pecahan, bolean) -> bolean`
- `tulisan_kanvas(tulisan, pecahan, pecahan, tulisan, pecahan) -> bolean`
- `kosongake_kanvas(tulisan) -> bolean`
- `nalika_mouse_kanvas(tulisan, fungsi) -> bolean`
- `mouse_kanvas_x(tulisan) -> pecahan`
- `mouse_kanvas_y(tulisan) -> pecahan`
- `mouse_kanvas_kapencet(tulisan) -> bolean`
- `kadadeyan_mouse_kanvas(tulisan) -> tulisan`

### sistem/proses latar (7)

- `lakokake_latar(tulisan, dhaptar<tulisan>, tulisan, tulisan, utuh, utuh) -> utuh`
- `priksa_latar(utuh) -> utuh`
- `weton_latar(utuh) -> tulisan`
- `galat_latar(utuh) -> tulisan`
- `kapotong_latar(utuh) -> bolean`
- `pateni_latar(utuh) -> bolean`
- `busak_latar(utuh) -> bolean`

### Editor Heksadesimal (v0.25.0, contoh)

`uji/fixtures/contoh-lama/hex_editor/utama.jowo`: editor heksa native GTK3 (modul `gui` +
`sistem`, API byte §9b), tanpa WebKit/HTML/pustaka baru; di .deb ARM64
perintahnya `jowo-hex-editor [berkas]`. Berkas dari argumen, dialog Ctrl+O,
atau diseret ke jendela; 16 byte per baris (offset heksadesimal, kolom hex,
kolom ASCII), menu dan bilah keadaan tipis, bilah cari/lompat hanya ketika
dibutuhkan, gaya gelap/terang. Menyunting diketik langsung: kolom hex satu
digit satu nibble, kolom ASCII satu karakter cetak satu byte (F6/Tab pindah
kolom), tempel Ctrl+V di keduanya, Insert/Ctrl+Insert menyisipkan 00,
Delete menghapus. Cari heksadesimal/tulisan maju-mundur berputar (Ctrl+F,
Ctrl+Shift+F, F3/Shift+F3), lompat offset `0x...`/desimal (Ctrl+G),
urungkan/ulangi Ctrl+Z/Ctrl+Y (200 suntingan), halaman berikutnya/sebelumnya,
awal/akhir, Ctrl+panah.

Berkas tidak pernah dimuat utuh: dalam ingatan hanya halaman **1.024 byte**
yang ditunjukkan ditambah halaman tersunting yang belum tersimpan (paling
banyak **128 halaman**; satu halaman hasil sisipan paling banyak 8.192 byte).
Sisip/hapus boleh di halaman mana pun dan beberapa halaman bersamaan; cari
mengalir per 64 KiB dan melihat isi hasil suntingan, termasuk pola yang
menyeberangi batas halaman/potongan. Simpan menulis setiap halaman memakai
`ganti_bita_bageyan` dari paling akhir: setiap panggilan atomik (sementara +
fsync + rename) tetapi **beberapa halaman bukan satu transaksi** — gagal di
tengah ditunjukkan dengan pesan jelas lalu dimuat lagi dari cakram. Setiap
simpan **menyalin berkasnya utuh**, butuh ruang kosong sebesar ukurannya
dalam folder yang sama; simpan jadi dan cadangan `.bak` mengalir per 512 KiB,
di atas 32 MiB cadangan otomatis dilewati dengan catatan dan simpan jadi
meminta konfirmasi. Berkas yang berubah di luar editor ditolak sebelum simpan
(perubahan sama panjang di halaman yang tidak tersunting tidak terlihat tanpa
kunci); symlink ditolak ketika menyimpan, hanya-baca/folder/FIFO/perangkat
ditolak dengan pesan jelas. Belum ada: memilih rentang byte untuk disalin
sebagai byte, cari-ganti, inspektur nilai 16/32/64 bit, tab banyak berkas —
satu berkas per jendela. Butuh GTK3; bukan Termux/Android, di HP Linux ARM64
proot. Bukti VM/Xvfb `uji/hex_editor_e2e.py` 73/73; HP dan Wayland belum.

## 10e. Win32 editor, jalur native, Job Object (v0.1.5)

Ketersediaan target persis di WINDOWS.md; di sini perilaku API-nya. GUI
Win32 88 menjadi **121 dari 156**: tab dinamis digambar sendiri (15, bukan
`SysTabControl32`: tombol tutup yang boleh dibatalkan, titik kotor, tab
meluber digulung), pohon `SysTreeView32` (9, dimuat malas), paned seret (4),
papan RichEdit (`RICHEDIT50W`, cadangan `RichEdit20W`; tidak bisa dimuat =
gagal jelas) dengan nomor baris 56 piksel (cadangan hitung tinggi baris bila
`EM_POSFROMCHAR` tidak dijawab), `warnani_jowo` token/warna/batas 500.000
karakter persis GTK, dan `nalika_kursor_owah` (3), subset CSS
`gaya_css`/`atur_kelas` (2), ikon `tombol_ikon` owner-draw GDI. Ganti baris
papan dinormalkan menjadi `\n`; `atur_isi` yang isi lamanya lebih dari 50.000
unit UTF-16 membuat lagi kontrolnya di tempat yang sama, sehingga riwayat
undo isi lama hilang. Subset CSS bukan mesin CSS GTK: aturan sebelum/sesudah
jendela, urutan panggilan terakhir menang, pemilih lebih jelas menang dalam
satu panggilan, daftar koma, tipe GTK dengan kelas ganda, kelas `jowo-*`
alias lama `wojo-*`/`jawa-*`/`jawac-*`, turunan dan `>` sama, bagian editor
(`textview text`, `paned>separator`, `notebook>header>tabs>tab` dengan
`:checked`, `button.jowo-tab-tutup`, `notebook>stack`, `treeview:selected`);
properti yang dipakai hanya `background`/`background-color`, `color`,
`font-size` px/pt, `font-weight`, `border-top` aksen tab.
Padding/margin/border lain/radius/gradient/shadow/`caret-color`/`min-width`/
`-Gtk*`/`:hover`/`:focus`/saudara `+`/`~` dan rupa menu asli/bilah
gulung/centang diabaikan dengan pesan jelas. Perluasan GUI umum dalam source
di v0.2.2 (untuk Kasir Windows v1.1.0): `gui` 158 API, Win32 123/158,
`busak_kelas(id, kelas)` menghapus kelas `atur_kelas` beserta alias lamanya
lalu menggambar lagi (id/kelas tidak sah `salah`, kelas sah yang tidak ada
`bener` idempoten), `tombol_kapencet()` id tombol terakhir diklik termasuk
`nutul()` ("" sebelum ada, menu tidak mengubah, nested mengubah dan tidak
dikembalikan, Mutex tidak dipegang ketika callback), dan subset CSS Win32
opt-in tombol/tanda `border`/`border-bottom`/`border-color`/`border-radius`/
`text-align` dari CSS yang sama dengan GTK (tanpa properti baru rupa lama
persis; di GTK `text-align` bukan properti GTK3 sehingga dibaca runtime
sendiri dan dicopot dari CSS GTK). `atur_isi`/`isine` sekarang juga untuk
tombol (tulisan terlihat diganti dan ukurannya ditata lagi; tombol_ikon
tooltip-nya, ikon tetap), dan di GTK widget yang disembunyikan
`atur_katon(false)` sebelum `mlaku()` diberi no-show-all supaya ukuran
jendela awal tidak ikut isi halaman yang bersembunyi. Batas persis
WINDOWS.md. Kosong, >65.536 byte, NUL, atau sintaks rusak = `salah`. Sisa 35
gagal jelas ketika berjalan (gambar 6, grafik 3, grid 3, edit kotak tabel 4,
popover 3, animasi 2, kanvas 14); Hansip belum menolak per-API target.

Empat API jalur `sistem` baru, tanda tangan dari `src/pustaka.rs`:

- `ing_windows() -> bolean` — hanya untuk tulisan/tempat yang berbeda per
  sistem, bukan mengurai jalur sendiri.
- `dalan_mutlak(&tulisan) -> tulisan` — tekstual tanpa menyentuh berkas:
  relatif digandengkan folder sekarang, `.`/`..`/pemisah ganda dirapikan,
  `..` tidak melewati akar, kosong = folder sekarang, NUL = `""`. Unix hanya
  `/` pemisah. Windows hasilnya selalu backslash: drive `C:\...`, UNC
  `\\server\share\...` (`..` tidak melewati share), verbatim
  `\\?\C:\...`/`\\?\UNC\...` menjadi biasa, relatif-akar, relatif-drive
  `C:berkas`; perangkat `\\.\...`/verbatim tidak dikenal/UNC belum lengkap
  apa adanya. Tautan/junction/subst/8.3 tidak dibuka.
- `dalan_kanonik(&tulisan) -> tulisan` — kanonik sistem bila ada, tanpa
  awalan verbatim `\\?\`; `""` bila tidak ada/tidak boleh/bukan UTF-8.
- `dalan_padha(&tulisan, &tulisan) -> bolean` — keduanya `dalan_mutlak`
  dulu; Unix persis, Windows tanpa peduli huruf besar/kecil (lipatan Unicode
  pustaka standar, bukan tabel NTFS); kosong/NUL tidak pernah sama; tautan ke
  berkas sama masih berbeda.

`golek_program` Windows: backslash/drive adalah jalur; nama tanpa ekstensi
bisa-dijalankan dicoba `.exe`/`.com` menurut PATHEXT (`.exe` selalu),
`.bat`/`.cmd` tidak pernah ditebak. Proses Windows dalam Job Object
`KILL_ON_JOB_CLOSE`: batas waktu/pembatalan mematikan anak-cucunya, cucu yang
tersisa sesudah anak selesai normal ikut mati; tidak ada `CREATE_SUSPENDED`
(pustaka standar tidak memberi pegangan thread utama anak), sehingga ada
jendela balapan kecil dan cucu dalam jendela itu bisa lepas; Job Object gagal
= hanya anak langsung. Subsystem tetap konsol, termasuk editor. Editor yang
sama (`ide-jowo/`) terbukti di Wine, bukan PC; mengompile
di dalam Windows backend asli tanpa rustc; bukti PC v0.34.0 belum ada. Editor
heksa tetap Linux: memakai `papan_kode`, bukan kanvas, tetapi jalur POSIX dan
perilaku GtkTextView-nya belum diport/diuji Windows.

## 11. Pustaka dan API standar

Nama di bawah ini standar v0.9.0. Nilai kembali hitungan yang `utuh`:
`dawa`, `panjaluk_galat`, `dhata.akeh_baris/akeh_kolom/etung/kothak_utuh`,
`gambar_swara.jembar/dhuwur`, `webkit.nomer_http/cacah_unduhan`; argumen API
runtime lama yang f64 menerima utuh lewat adaptasi batas API. Perilaku dan
keterbatasan v0.8 (batas ukuran, timeout, prasyarat ffmpeg/Node/GTK3/
WebKitGTK, Linux saja untuk `pandeleng`/`webkit`) tidak berubah hanya karena
namanya berganti, kecuali yang disebut di sini/MIGRASI (berkas tersembunyi
statis 403 kecuali `.well-known`); lihat README.

**Bawaan:** `ngrungokake`, `nampa`, `sambung`, `waca`, `kirim`, `tutup`,
`cara`, `jalur`, `kirim_http`, `kirim_json`, `ngandhut`, `wiwitan`, `dawa`,
`turu`, `takon`, `tulisan_dadi_pecahan`, `layani_http`, `waca_http`,
`panjaluk_bener`, `panjaluk_galat`, `cara_http`, `jalur_http`,
`pitakon_http`, `isi_http`, `sirah_http`, `isi_pitakon`, `isian_http`,
`titipan_http`, `jalur_cocog`, `dalan_cocog`, `isi_dalan`, `json_bener`,
`json_tulisan`, `json_pecahan`, `json_bolean`, `json_lolos`,
`kirim_wangsulan`, `kirim_tulisan`, `alih_http`, `layani_ajeg`,
`berkas_ana`, `waca_berkas`, `nulis_berkas`, `nambah_berkas`, `sakubeng`,
`sakubeng_pecahan`, `tambah`, `dadi_utuh`, `dadi_pecahan`,
`tulisan_dadi_utuh`, `utuh_dadi_pecahan`, `pecahan_dadi_utuh`,
`dadi_tulisan`, `json_utuh`, `sakubeng_utuh`, `lebokake`, `jupuk`,
`ana_kunci`, `busak`, `kunci_kabeh`, `nulis_bita`, `cacah_argumen`,
`argumen`, `aksara`, `potong_tulisan`, `nulis_galat`, `metu`,
`mesin_iki` (v0.10.2,
bagian 9a), `ngrungokake_alamat`, `layani_http_alamat`,
`atur_wates_sambungan`, `atur_cathetan_layanan`, `sambungan_bener`
(v0.13.0, di bawah), `wadhah_gawan`, `dalan_gawan` (§10a),
`waca_bita`, `ukuran_berkas`, `waca_bita_bageyan`, `simpen_bita`,
`ganti_bita_bageyan` (v0.25.0, §9b).
**Modul `socket` dan `http` (v0.20.0, §10).** TCP mentah dan server HTTP yang
sejak v0.2/v0.4 hanya nama global sekarang juga modul sendiri; runtime
(`native/dhasar.rs`), tanda tangan, batas, dan pengerasan di bawah sama
persis — kecuali pembungkus `socket.ngrungokake_lokal` dan konstanta `http`
dalam berkas pustaka — dan **nama global lama dalam daftar Bawaan di atas
tetap berjalan**. HTTPS/SQLite/WebSocket/sesi tetap di `layanan`.

- `socket`: `ngrungokake`, `ngrungokake_alamat`,
  `ngrungokake_lokal(port: utuh) -> sambungan` (baru, fungsi Jowo di
  `pustaka/lawas/socket.jowo`: `ngrungokake_alamat` di `"127.0.0.1"`),
  `nampa`, `sambung`, `waca`, `kirim`, `tutup`, `bener` (= global
  `sambungan_bener`), `atur_wates` (= global `atur_wates_sambungan`). Port
  `ngrungokake`/`sambung` pecahan lama seperti globalnya;
  `ngrungokake_alamat`/`ngrungokake_lokal` `utuh` ketat.
- `http`: `layani` (= `layani_http`), `layani_alamat`
  (= `layani_http_alamat`), `waca` (= `waca_http`), `bener`
  (= `panjaluk_bener`), `galat` (= `panjaluk_galat`), `cara`
  (= `cara_http`), `jalur` (= `jalur_http`), `pitakon` (= `pitakon_http`),
  `isi` (= `isi_http`), `sirah` (= `sirah_http`), `isi_pitakon`, `isian`
  (= `isian_http`), `titipan` (= `titipan_http`), `jalur_cocog`,
  `dalan_cocog`, `isi_dalan`, `json_bener`, `json_tulisan`, `json_pecahan`,
  `json_bolean`, `json_lolos`, `kirim` (= `kirim_http`), `kirim_json`,
  `kirim_tulisan`, `kirim_wangsulan`, `alih` (= `alih_http`), `layani_ajeg`,
  `atur_cathetan` (= `atur_cathetan_layanan`), dan konstanta Jowo di
  `pustaka/lawas/http.jowo` `SUKSES` (200) dan `ORA_KETEMU` (404). Yang tanpa
  `=` namanya sama dengan globalnya. `json_utuh` tidak ada di modul ini, tetap
  global; JSON umum bertipe tetap pustaka `json` v0.19.0, bukan API bagian di
  atas ini.

**Framework situs v0.21.0: `html`, `css`, `javascript`, `situs`.** Tanda
tangan persis dalam komentar kepala dan fungsi
`pustaka/web/html.jowo`/`css.jowo`/`javascript.jowo`/`situs.jowo` (shim nama
lamanya di `pustaka/lawas/`) dan, untuk extension `_situs`, `src/pustaka.rs`.
Empat nama itu modul standar yang dipesan seperti §10.

- `html` Jowo utuh, 40 API. Argumen tulisan selalu diloloskan (escape)
  (`& < >`; atribut juga kutip dua/satu), nama atribut diperiksa dan
  `on...`/`style`/`srcdoc` dibuang, atribut alamat lewat `alamat_aman`
  (hanya jalur relatif, http, https, mailto, tel, data:image
  png/jpeg/gif/webp base64 bersih; `javascript:`, `data:text/html`, karakter
  kontrol termasuk tab/newline di tengah skema menjadi `#`). `unsur` hanya
  nama dalam daftar yang diizinkan. `kaca` memasang gaya/naskah sebagai kode
  yang dipercaya dengan `</` diganti `<\/`. Satu-satunya HTML mentah
  `mentah_ora_aman`. Batas: API tulisan, bukan tipe `Html`; `anak` dan kotak
  `tabel_html` rakitan modul ini menurut perjanjian, tidak diperiksa
  kompiler. Komponen: `kaca`, `judhul`, `paragraf`, `cilik`, `kandel`,
  `miring`, `garis`, `tautan`/`tautan_tombol`, `gambar`, daftar, `wadhah`,
  `bageyan_kaca`, `isi_utama`, `kertu`, `navigasi`, `sikil`,
  `tandha_kahanan`, `pesen`, `panggon_pesen`, `tabel`/`tabel_html`,
  `formulir`, `isian`, `isian_dhelik`, `papan_tulisan`, `pilihan`,
  `centhang`, `tombol`/`tombol_tumindak`. Rupa tombol `utama`/`mbebayani`;
  pesan/tanda `sukses`/`galat`/`eling`.
- `css` isinya Jowo, 6 API + 4 konstanta kelas. `gaya(tema)`
  `padhang`/`peteng`/`otomatis` (yang tidak dikenal terang), `gaya_warna`
  (warna heksa `#rgb`/`#rrggbb` saja, yang rusak bawaannya),
  `aturan`/`aturan_layar`/`gabung`/`warna_bener`. Tanpa CDN dan berkas luar.
  Sejak v0.1.2 badan gaya yang sama untuk setiap tema/warna (4.617 byte:
  dasar, komponen, layar) dirakit sekali per proses lalu tersimpan dalam satu
  `OnceLock` runtime lewat extension tipis `_css`; kepala konstanta `:root`
  (354-745 byte) dirakit setiap panggilan karena tema/warna mengubah itu.
  Tidak ada kunci, peta, atau argumen pengguna dalam cache: tema/warna berapa
  pun tidak membesarkan, dan tidak ada data pengguna yang tersimpan.
  Panggilan pertama yang tabrakan thread bersamaan semuanya mendapat badan
  yang tersimpan. Keluaran `gaya`/`gaya_warna` byte-nya persis v0.1.1 untuk
  setiap tema/warna, termasuk yang tidak dikenal, kosong, Unicode, huruf
  besar, rusak, dan panjang (`uji/cache_css_e2e.py` dengan baseline v0.1.1).
  Dalam `html.kaca`, tempat `</` dalam gaya/naskah tetap diganti `<\/` persis
  lama; sejak v0.1.2 bila `</` tidak ada menurut penelusuran tulisan runtime,
  tulisannya dikembalikan apa adanya tanpa perulangan byte-ke-byte. `dawa(*s)`
  untuk pinjaman tidak menyalin tulisannya lagi dalam codegen. `aturan`
  memeriksa wujud sasaran/sifat dan menolak `url(`/`expression(`/
  `javascript:`/`@import`; bukan pemeriksa CSS utuh.
- `javascript` Jowo utuh, 20 API. Potongan hanya hidup di dalam
  `naskah([...])` (IIFE, `'use strict'`). **Bukan transpiler dan bukan bahasa
  browser baru**: hanya klik, mengubah tulisan/isi, menunjukkan/
  menyembunyikan, kelas, pesan, alih, fetch JSON GET/POST, mengisi/menyaring
  tabel, memeriksa formulir, memastikan. Tulisan masuk naskah lewat
  `tulisan_js` (kutip, garis miring balik, kontrol, `< > & '`, U+2028/2029),
  data server `textContent` bukan `innerHTML`, alamat lewat
  `html.alamat_aman`, POST JSON same-origin dan mengirim argumen tersembunyi
  `tandha_csrf` sebagai header `X-Tandha-CSRF` bila ada. Galat fetch menjadi
  pesan dari `galat`/`pesen` JSON server atau `HTTP <kode>`.
  `isi_tabel_json` menerima daftar atau `{"dhata": [...]}`/`{"data": [...]}`;
  `kirim_formulir_json` jangan digabung `priksa_formulir` dalam formulir yang
  sama. Mentah hanya `mentah_ora_aman`.
- `situs`: `jupuk(pola, sing_nangani) -> bolean` GET, `kirim(...)` POST,
  `dalan(cara, pola, sing_nangani)` GET/POST/PUT/DELETE, `ajeg(awalan,
  wadhah)`, `mlaku(alamat: &tulisan, port: utuh)`,
  `kaca`/`json`/`wangsulan(klien, kode: utuh, ...)`,
  `galat_json`/`pesen_json`/`galat`/`kaca_galat`, `alih` 303 lokal saja (satu
  `/`, bukan `//`; lainnya akar), `isi_dalan`/`isi_pitakon`/`isian`/
  `json_bener`/`json_tulisan`/`json_lolos`/`arep_json`, `atur_cathetan`,
  `atur_wates`, `cacah_dalan`, `pola_saiki`, `cara_diidini`, konstanta
  `WATES_ISI` 1048576, `WATES_SIRAH` 16384, `WATES_BERKAS_AJEG` 67108864.
  Pangolah adalah fungsi bernama `(klien: sambungan, p: panjaluk)`, bukan
  closure; satu daftar per proses. Pola dimulai `/`, paling banyak 512 byte,
  tanpa query/fragment/spasi/kontrol, tanpa bagian kosong (jadi tanpa `/`
  akhir selain akar), `:jeneng` wujud nama dan tidak ganda; yang rusak atau
  jalur persis sama kembali `salah`, tumpang tindih yang terdaftar dulu
  menang, jalur didahulukan dari statis, HEAD hanya statis. 404/405 dengan
  `Allow`/403/413/500: JSON `{"galat": ...}` untuk `/api/` atau `Accept` JSON,
  halaman HTML lainnya; 500 panik atau kembali tanpa respons, rincian tidak
  dikirim ke klien, panik sesudah respons mulai hanya menutup. Setiap respons
  situs: nosniff, CSP (`default-src 'self'`, gaya/naskah `'unsafe-inline'`
  karena `html.kaca` di dalam halaman dan belum ada nonce, gambar
  `data:`/http/https, obyek/base/bingkai ditutup, formulir `'self'`),
  `X-Frame-Options: DENY`, no-referrer, same-origin, Permissions-Policy,
  Cache-Control (`no-store` dinamis, `public, max-age=3600` statis). HSTS
  tidak ada: HTTP. Batas, parser, anti-traversal/berkas tersembunyi, batas per
  IP, dan catatan runtime `http` di bawah; catatan situs standar hidup, batas
  isi/header tidak bisa diubah dari kode. Extension `_situs` hanya daftar
  jalur/statis, pola thread, header mentah; lainnya Jowo. Sesi/CSRF/SQLite
  tidak dipaksakan: pengolah mengimpor `layanan` sendiri bila butuh. TLS belum
  digabung `mlaku`; lokal atau di belakang proxy yang dipercaya, bukan internet
  publik. Contoh `uji/fixtures/contoh-lama/absensi_situs/`.

**Pengerasan backend v0.13.0.** Tanda tangan persis dari
`src/codegen.rs`/`src/pustaka.rs`; port baru `utuh` ketat, bukan pecahan
lama. API lama `ngrungokake`/`layani_http`/`layani_https` tetap mengikat
`0.0.0.0`.

- `ngrungokake_alamat(alamat: &tulisan, port: utuh) -> sambungan` — alamat IP
  atau nama yang bisa diselesaikan, tanpa port di dalamnya (`"127.0.0.1"`,
  `"::1"`, `"0.0.0.0"`); port 0..65535. Gagal = sambungan rusak, sebabnya di
  stderr.
- `layani_http_alamat(alamat, port: utuh, nangani)` dan
  `layanan.layani_https_alamat(alamat, port: utuh, sertifikat, kunci,
  nangani)` — port 1..65535; alamat rusak, port sudah dipakai, atau
  sertifikat/kunci tidak bisa dimuat = berhenti kode keluar 1 dengan pesan
  jelas, tidak pernah mengikat tempat lain atau berjalan tanpa TLS. IPv6
  diterima jalur mengikatnya, belum diuji E2E.
- Batas per alamat IP hidup secara bawaan dalam server HTTP/HTTPS (bukan TCP
  mentah `ngrungokake*`/`nampa`): 16 sambungan bersamaan dan 600 sambungan per
  menit per IP, diperiksa sebelum thread dan jabat tangan TLS; satu sambungan
  = satu permintaan. HTTP yang melebihi dijawab 429 + `Retry-After`, TLS hanya
  ditutup. Jendela menit tetap (bukan geser), tabel paling banyak 8192 alamat,
  alamat dari soket (`X-Forwarded-For` tidak dipercaya).
  `atur_wates_sambungan(bebarengan: utuh, saben_menit: utuh) -> bolean`:
  1..64 dan 1..1.000.000; di luar itu `salah` dan tidak ada yang berubah;
  tidak bisa dimatikan sama sekali.
- `atur_cathetan_layanan(urip: bolean) -> bolean` — standar mati. Bila
  hidup, satu baris stderr per permintaan server: metode, jalur tanpa query,
  kode respons, milidetik. Alamat klien, cookie, header, isi, dan query tidak
  pernah dicatat; rahasia dalam jalur sendiri tetap terlihat.
- `sambungan_bener(s: &sambungan) -> bolean` — `salah` untuk sambungan
  rusak hasil gagal mengikat/menerima/menyambung. Gagal soket tidak pernah
  panic; `waca` pada sambungan rusak kembali `""`, `kirim` tidak melakukan
  apa-apa.
- Parser HTTP: CRLF wajib (LF saja 400, termasuk baris chunk/trailer);
  ukuran/wujud isi diperiksa dulu, baru `Expect: 100-continue` dijawab (untuk
  chunked total tetap dibatasi ketika dibaca). `layani_ajeg` mengirim
  sepotong-sepotong dari pegangan berkas, berkas > 64 MiB 413. Tulis atomik
  (`nulis_berkas`, berkas sesi) memakai berkas sementara nama acak 128 bit,
  `create_new`, fsync, rename; acak sistem tidak ada = gagal, bukan nama yang
  bisa ditebak.

**`dhata`:** `waca_csv`, `saka_csv`, `waca_json`, `bener`, `galat`,
`akeh_baris`, `akeh_kolom`, `jeneng_kolom`, `kolom_ana`, `kothak`,
`kothak_pecahan`, `kothak_utuh`, `saring`, `urutake`, `gunggung`,
`pukul_rata`, `paling_sithik`, `paling_akeh`, `etung`, `grombolake`,
`nambah_baris`, `kothak_csv`, `dadi_csv`, `dadi_json`, `nulis_csv`,
`nulis_json`.

**`gambar_swara`:** `kasedhiya`, `katrangan`, `jembar`, `dhuwur`, `suwene`,
`rupane`, `owahi_ukuran`, `potong_gambar`, `ireng_putih`, `puter_gambar`,
`owahi_wujud`, `potong_swara`, `potong_tontonan`, `jupuk_swara`,
`gambar_cilik`.

**`pandeleng`:** `jendela`, `tandha`, `isian`, `centhang`, `tombol`, `isine`,
`atur_isi`, `dicenthang`, `nutul`, `katon`, `sawise`, `mlaku`, `tutup`,
`gaya`, `judhul`, `pituduh`. 10 entri unduhan hantu dalam tabel `gui` v0.8
(tidak ada runtime-nya) dihapus di v0.9.0 dan bukan bagian spesifikasi ini.

GUI native v0.17.0 (GTK3 asli, tanpa WebKit/HTML; induk widget jendela atau
folder wadah, program lama tetap berjalan apa adanya; ID unik global, hanya
thread utama, callback fungsi nama tanpa parameter, gagal =
`salah`/`""`/`-1`):

- `baris(induk, id)`, `kolom(induk, id)`, `gulung(induk, id)` — wadah
  mendatar, berdiri, dan area gulung; `atur_ngembang(id, bolean)`;
  `atur_ukuran(id, jembar, dhuwur)` (`-1` = ukuran alami).
- `tabel(induk, id, kolom: dhaptar<tulisan>)` (semua kotak tulisan),
  `nambah_baris_tabel(id, baris: dhaptar<tulisan>)` (jumlah kotak harus sama
  dengan kolom), `busak_baris_tabel(id, baris: utuh)`, `kosongake_tabel(id)`,
  `cacah_baris_tabel(id) -> utuh`,
  `kothak_tabel(id, baris: utuh, kolom: utuh) -> tulisan` (mulai 0, di luar
  batas `""`), `baris_kapilih(id) -> utuh` (`-1` bila tidak ada),
  `pilih_baris(id, baris: utuh)`.
- `papan_tulisan(induk, id, awal)`, `pilihan(induk, id, item:
  dhaptar<tulisan>)` (keduanya lewat `isine`/`atur_isi`),
  `isian_angka(induk, id, sithik, akeh, awal)`, `isine_angka(id) -> pecahan`,
  `atur_angka(id, nilai)`, `tandha_maju(induk, id)`, `atur_maju(id, bageyan)`
  (0..1), `majune(id) -> pecahan`, `nalika_owah(id, fungsi)`.
- `bilah_menu(induk, id)`, `menu(bilah, id, label)`,
  `menu_tumindak(menu, id, label, fungsi)`, `pamisah_menu(menu)`.
- Dialog modal: `dialog_bukak_berkas(jendela, judhul) -> tulisan`,
  `dialog_simpen_berkas(jendela, judhul, jeneng_awal) -> tulisan` (`""` bila
  batal), `dialog_pesen(jendela, judhul, pesen)`,
  `dialog_takon(jendela, judhul, pesen) -> bolean`.

Contoh `uji/fixtures/contoh-lama/gui_barang/`; uji VM Xvfb/XTEST 61 pemeriksaan, PSS kira-kira
81,7 MiB di VM (wrapper WebKit 190,9 MiB itu waktu dan aplikasi yang berbeda,
bukan uji pasangan). Linux saja; belum grid, menyunting kotak tabel di
tempatnya, pintasan menu, saringan dialog, callback closure; HP dan Wayland
belum.

Tab, gambar, grafik v0.18.0 (14 API baru, `pandeleng` jumlah 60;
GTK3/GdkPixbuf/Cairo asli, tanpa WebKit/HTML/pustaka grafik luar; aturan
sama: ID unik global, hanya thread utama, gagal `salah`/`-1`):

- `tab(induk, id)` (`GtkNotebook`, mengembang sendiri, tab yang tidak muat
  bisa digulung), `kaca_tab(tab, id, tandha)` (halaman adalah kolom yang bisa
  menjadi induk widget apa pun, termasuk tab lagi; tanda kosong, ID duplikat,
  atau induk bukan tab = `salah`), `cacah_tab(id) -> utuh` (`-1` bila tidak
  ada/bukan tab), `tab_aktif(id) -> utuh` (mulai 0; `-1` bila kosong/tidak
  ada), `pilih_tab(id, nomer: utuh)` (di luar 0..jumlah = `salah`, tab tidak
  berubah). `nalika_owah` ditambah tab: sinyal `switch-page` disambung AFTER,
  sehingga `tab_aktif()` di dalam callback sudah nomor baru; keadaan awal
  sebelum ada halaman aktif (`-1`, ketika halaman pertama ditambah) tidak
  memanggil callback. `pilih_tab` dari program memanggil callback, persis klik
  pengguna.
- `gambar(induk, id, dalan)` (`""` = widget kosong dulu),
  `atur_gambar(id, dalan)` (`""` = kosongkan; berkas jelek = `salah` dan
  gambar lama tetap; ukuran yang diminta sebelumnya tetap dipakai),
  `kosongake_gambar(id)`, `atur_ukuran_gambar(id, jembar, dhuwur)` (rasio
  selalu dijaga, tidak pernah melar; `-1` = alami sisi itu, keduanya = kotak
  paling besar yang muat, memperbesar boleh; 0, negatif lain, tidak finite,
  atau > 16384 = `salah`; skala selalu dari pixbuf asli),
  `jembar_gambar(id) -> utuh`, `dhuwur_gambar(id) -> utuh` (ukuran terlihat;
  0 bila kosong, `-1` bila bukan gambar). Hanya berkas lokal PNG/JPG: tanda
  byte awal diperiksa sendiri (SVG/GIF/berkas yang hanya namanya `.png` tidak
  masuk loader lain), `://` ditolak, berkas hilang/rusak/kosong ditolak tanpa
  crash dan untuk `gambar` tanpa widget dibuat (ID masih bisa dipakai lagi).
  Batas: berkas paling banyak 64 MiB, sisi paling banyak 8192, paling banyak
  40 juta piksel, diperiksa dari kepala berkas sebelum decode. Jalur relatif
  terhadap cwd; untuk aset program pakai `dalan_gawan` (§10a).
- `grafik(induk, id, rupa)` (rupa `"batang"`/`"garis"`/`"bunder"`, mulai
  kosong, mengembang sendiri, ukuran diminta awal 380x250),
  `atur_rupa_grafik(id, rupa)` (rupa tidak dikenal = `salah`; ke `bunder`
  dengan nilai negatif juga `salah`), `atur_dhata_grafik(id, tandha:
  dhaptar<tulisan>, nilai: dhaptar<pecahan>)`. `dhaptar<utuh>` diadaptasi
  hanya di batas API ini; fungsi pengguna tetap ketat, nilai
  tulisan/campuran ditolak pemeriksa tipe. Kosong boleh ("Ora ana dhata"),
  nol boleh, negatif boleh di batang/garis dengan garis nol, `bunder` tanpa
  negatif; NaN/inf, jumlah tanda dan nilai berbeda, atau > 1024 titik ditolak
  dan data lama tetap. Skala dinormalisasi dulu (1e308 dan -1e308, jumlah
  lingkaran besar, tidak menjadi inf); semua nol di lingkaran = lingkaran
  kosong. Gaya `peteng`/`padhang` diikuti. Program `pandeleng` menautkan
  `libcairo.so.2` eksplisit (ketergantungan paket `libgtk-3` sendiri di
  Ubuntu/Debian); hanya program GUI — tanpa GUI tidak menautkan
  GTK/Cairo/pixbuf/WebKit, GUI tidak menautkan WebKit.

Contoh `uji/fixtures/contoh-lama/dasbor_toko/` (860x600, tab Ringkesan/Barang/Gambar, aset
`toko.png`/`kopi.jpg`, tangkapan layar rilis lama (tidak dibawa ke pohon
Jowo)); uji VM Xvfb/XTEST 61/61. Batas: Linux GTK3 saja, HP/Wayland belum;
grafik satu seri, 8 warna tetap, paling banyak 1024 titik, tanpa
tooltip/zoom/klik, judul memakai `tandha`, font toy Cairo "Sans" (karakter
shaping rumit belum benar); gambar statis tidak responsif sendiri; tab tanpa
tombol tutup/ikon/susun ulang.

Papan kode dan editor v0.19.0 (11 API baru, `pandeleng` jumlah 71;
`GtkTextView` yang sama dengan papan tulisan, huruf tetap (monospace), tidak
membungkus baris, nomor baris digambar runtime sendiri di jendela pinggir —
bukan GtkSourceView, pewarnaan sintaks tidak ada):

- `papan_kode(induk, id, awal)` (nomor baris hidup awal;
  `isine`/`atur_isi`/`nalika_owah` persis papan tulisan; masukkan dalam
  `gulung`), `atur_nomer_baris(id, urip: bolean)` (`salah` bila bukan
  papan kode), `atur_bisa_diowahi(id, oleh: bolean)` (yang tidak boleh
  masih bisa dipilih/disalin/digulung; `atur_isi` dari program tetap).
- `baris_kursor(id) -> utuh`, `kolom_kursor(id) -> utuh` (mulai 1; kolom
  dihitung titik kode, bukan byte dan bukan lebar terlihat; `-1` bila bukan
  papan), `atur_kursor(id, baris: utuh, kolom: utuh)` (dijepit masuk isi,
  digulung supaya terlihat), `nalika_kursor_owah(id, fungsi)`.
- `nalika_arep_tutup(id, fungsi)`: cegat pengguna menutup jendela;
  jendelanya selalu dicegat (tidak pernah ditutup sendiri lagi), callback-nya
  yang harus memanggil `tutup()` sendiri bila memang akan keluar. Sekali per
  jendela; `tutup()` dari program tidak dicegat.
- `atur_judhul_jendela(id, judhul)`, `fokus(id)`, `anyarake_layar()` (olah
  kejadian GTK yang sudah antre, paling banyak 200 perulangan; kejadian
  pengguna yang antre bisa ikut diolah).

Contoh `ide-jowo/`: Editor Jowo native GTK3 satu berkas per
jendela, tanpa WebKit/HTML/GtkSourceView dan tanpa pewarnaan sintaks;
menu/toolbar Anyar/Bukak/Simpen/Simpen minangka/Rapikake/Peling/Kompile/
Lakokake, tanda belum tersimpan, konfirmasi membuang perubahan termasuk
tombol tutup, nomor baris, baris/kolom, panel keluaran, batas berkas
2.000.000 byte. Binari `jowo` dicari berurutan `JOWO_BIN` (jelek = galat
jelas), di samping editor, PATH. Rapikake/Peling lewat stdin;
Kompile/Lakokake menyimpan dulu. Jendela diam selama proses, stdin program
kosong (`takon()` habis), keluaran tidak streaming. Uji VM Xvfb/XTEST 83/83;
HP/Wayland belum.

Pembaruan editor v0.23.0 (bagian v0.19.0 di atas sejarahnya): empat API
`gui` baru, jumlah 75 — `warnani_jowo(id)` (GtkTextTag GTK3 sendiri, bukan
GtkSourceView; kata kunci persis daftar lexer, tulisan, komentar `#` di luar
tulisan, angka, tipe; tulisan belum ditutup diwarnai sampai akhir baris;
`jembar` tidak diwarnai karena bukan kata kunci lexer; isi lebih dari 500.000
karakter ditolak `salah`; sinyal ubah tidak dipanggil, sehingga boleh dari
`nalika_owah`; warna menurut gaya terakhir),
`panggonan_kursor_bita(id) -> utuh` (byte UTF-8 mulai 0, `-1` bila bukan
papan), `pilih_tulisan(id, wiwit_bita, pungkasan_bita)` (dijepit dan digeser
ke batas karakter, digulung supaya terlihat), `atur_ukuran_aksara(id, ukuran: utuh)` (8..=32 piksel, papan ini saja; nomor baris pinggir tetap). Editornya
sekarang `nganggo gui` + `sistem`: pewarnaan sintaks, cari-ganti dan ganti
semua (byte, UTF-8 utuh), cetakan Dhasar/GUI/Web lokal, ukuran huruf 9..24
dan gaya gelap/terang di dalam aplikasi (hanya sesi, tidak disimpan), kursor
melompat ke baris galat/peling pertama berkas ini sendiri. Tetap satu
berkas per jendela, jendela diam selama proses, keluaran tidak streaming.
`jowo` dicari `JOWO_BIN`, di samping editor (zip), `/usr/lib/jowo/jowo`,
`/usr/bin/jowo` (.deb), PATH; Kompile/Lakokake memeriksa rustc dulu dengan
pesan jelas. `LD_PRELOAD` dilepas jowo hanya untuk proses rustc (`-vV`,
sysroot, kompile); editor dan program GUI tetap menerimanya apa adanya. Uji VM
Xvfb/XTEST 120/120; jalur `/usr` .deb, HP, dan Wayland belum.

Rancangan ulang tampilan editor v0.23.0 (koreksi pengguna: tombol besar
terlalu banyak, papan kode sempit; tangkapan layar rilis lama 680x480, tidak
dibawa ke pohon Jowo): tata letak editor profesional modern yang umum, tanpa
logo/merek/aset orang lain. Papan kode dominan, menu ramping
Berkas/Edit/Lakokake/Tampilan/Pitulung, bilah aktivitas ikon sempit, penjelajah
bisa ditutup (Ctrl+B), tab berkas satu, cari-ganti hanya ketika diminta
(Ctrl+F, Escape menutup), panel keluaran bisa ditutup (Ctrl+J, bersembunyi
awal, terlihat sendiri ketika alat berjalan), bilah keadaan tipis (jalur,
baris/kolom, Jowo, UTF-8), ikon kecil Kompile/Lakokake, baris aktif ditandai,
pintasan Ctrl+N/O/S, Ctrl+Shift+S, Ctrl+F/B/J, Ctrl++/-, F5. Semua fungsi
lama tetap; satu berkas per jendela; penjelajah sederhana satu folder per
waktu (bukan pohon), `..` naik, yang tersembunyi tidak ditunjukkan. Ikon
digambar runtime sendiri Cairo, bukan tema sistem (loader SVG GdkPixbuf tidak
selalu ada). Sepuluh API `gui` baru, jumlah 85, bawaan lama tidak berubah:
`gaya_css(css)` (CSS GTK, prioritas naik seperti `gaya`), `atur_kelas(id, kelas)` (hanya huruf/angka/`-`/`_`), `atur_katon(id, katon)` (tetap
bersembunyi sesudah `show_all` berjalan), `atur_jarak(id, piksel)`,
`atur_pinggir(id, piksel)`, `atur_ngembang_arah(id, mendatar, ngadeg)`,
`tombol_ikon(induk, id, ikon, tulisan, fungsi)`
(wadhah/golek/weton/lakokake/kompile/tutup/gaya/berkas digambar sendiri; nama
lain tema sistem, tidak ada menjadi tulisan), `pintasan(jendela, gabungan,
fungsi)` (ctrl/shift/alt + kunci GDK; ganda ditolak; yang tidak terdaftar
lewat apa adanya), `atur_judhul_tabel(id, katon)`, `cendhakake_tandha(id)`;
dan `sistem.isi_wadhah(dalan) -> dhaptar<tulisan>` (folder dulu dengan `/`,
urut nama, tidak rekursif, batas 2000, tidak bisa dibaca kosong, nama bukan
UTF-8 dilewati). Uji VM Xvfb/XTEST editor 157/157, gui_native 61/61,
gui_tab_grafik 61/61; HP dan Wayland belum.

**`proses`** v0.19.0 (8 API; hanya std Rust, di Unix ditambah `kill` libc;
bukan sandbox — program yang dijalankan hidup dengan izin pengguna yang sama):

- `lakokake(program, argumen: dhaptar<tulisan>, isian, wadhah, wates_detik:
  utuh, wates_bita: utuh) -> utuh`. Tanpa shell: setiap argumen satu argumen
  utuh (spasi/`;`/`$(...)` tidak pernah menjadi perintah). `isian` ditulis ke
  stdin lalu ditutup; `wadhah` `""` = folder program ini. Batas wajib
  1..3600 detik dan 1024..16 MiB per aliran (sisanya dibaca dan dibuang).
  Batas waktu di Unix mematikan satu grup proses (SIGKILL; anak tidak menerima
  Ctrl+C terminal), di bukan Unix hanya anaknya. Kembali kode keluar,
  128+sinyal, `-2` batas waktu, `-1` argumen tidak sah atau tidak bisa
  dijalankan. Menghalangi thread pemanggil.
- `weton_pungkasan() -> tulisan`, `galat_pungkasan() -> tulisan`,
  `kapotong_pungkasan() -> bolean` (hasil terakhir di thread ini,
  thread_local; byte bukan UTF-8 lossy), `bisa_dilakokake(dalan) ->
  bolean`, `wadhah_binari() -> tulisan`, `wadhah_saiki() -> tulisan`,
  `golek_program(jeneng) -> tulisan`.

Pustaka ketat v0.19.0 (`json`/`tanggal`/`unicode`, seperti `layanan`): tipe
asli semua dan `utuh` ke `pecahan` adalah galat tipe, bukan adaptasi API lama.

**`json`** (26 API; tipe `json`, RFC 8259 bersarang; bukan serde, skema, atau
streaming; parser lama `json_tulisan`/`dhata.waca_json` tidak berubah):

- `urai(teks) -> asil<json, tulisan>`, `dadi_tulisan(v) -> asil<tulisan,
  tulisan>`, `dadi_tulisan_rapi(v, geser: utuh) -> asil<tulisan, tulisan>`
  (geser 1..8).
- `nul()`, `saka_bolean(b)`, `saka_utuh(n: utuh)`, `saka_tulisan(s)`,
  `dhaptar_kosong()`, `objek_kosong()` semua `-> json`;
  `saka_pecahan(n: pecahan) -> asil<json, tulisan>` (NaN/tak hingga `Kliru`).
- `jinising(v) -> tulisan` (`"nul"`/`"bolean"`/`"utuh"`/`"pecahan"`/
  `"tulisan"`/`"dhaptar"`/`"objek"`), `isine_bolean(v) ->
  mbokmenawa<bolean>`, `isine_utuh(v) -> mbokmenawa<utuh>`,
  `isine_pecahan(v) -> mbokmenawa<pecahan>` (hanya pecahan),
  `isine_tulisan(v) -> mbokmenawa<tulisan>`, `jupuk(v, kunci) ->
  mbokmenawa<json>` (salinan), `jupuk_indeks(v, i: utuh) -> mbokmenawa<json>`,
  `ana_kunci(v, kunci) -> bolean`, `kunci_kabeh(v) -> dhaptar<tulisan>`,
  `cacah(v) -> utuh` (`-1` bukan wadah), `padha(a, b) -> bolean` (`1` bukan
  `1.0`; urutan kunci tidak diingat).
- Mengubah `&owah json` sungguhan: `atur(v, kunci, isi) -> asil<bolean,
  tulisan>`, `tambah(v, isi) -> asil<utuh, tulisan>`, `atur_indeks(v, i: utuh,
  isi) -> asil<bolean, tulisan>`, `busak(v, kunci) -> asil<bolean,
  tulisan>`, `busak_indeks(v, i: utuh) -> asil<json, tulisan>`.

Angka tanpa pecahan/eksponen utuh i64 persis (9007199254740993; di luar i64
`Kliru`, bukan f64 diam-diam); `1.0` tetap `1.0`, `1e999` `Kliru`. Kunci
ganda DITOLAK dengan posisi (lama: terakhir menang, tetap); urutan kunci
disimpan. Batas dalam urai/ubah/penulis: 8 MiB, 128 bersarang, 100.000 nilai.
Galat urai menyebut baris, kolom karakter, offset byte mulai 0. Surrogate
benar diterima, yang sendirian ditolak.

**`tanggal`** (32 API; tipe `tanggal` Copy, milidetik epoch + geser zona
sendiri; Gregorian proleptik tahun 1-9999, tanpa leap second, geser tetap
±23:59):

- `saiki() -> tanggal` (lokal), `saiki_utc() -> tanggal`,
  `saka_komponen(taun, sasi, dina, jam, menit, dhetik, geser_menit) ->
  asil<tanggal, tulisan>`, `urai(teks) -> asil<tanggal, tulisan>` (ISO 8601;
  tanpa zona berarti UTC), `saka_epoch_dhetik(n: utuh)`,
  `saka_epoch_milidhetik(n: utuh)` keduanya `-> asil<tanggal, tulisan>`.
- `epoch_dhetik(t)`, `epoch_milidhetik(t)`, `geser_dhetik(t)` semua `-> utuh`;
  `ing_utc(t)`, `ing_geser(t, geser_menit: utuh)`, `ing_lokal(t)` semua
  `-> asil<tanggal, tulisan>`.
- `taun(t)`, `sasi(t)`, `dina(t)`, `jam(t)`, `menit(t)`, `dhetik(t)`,
  `milidhetik(t)`, `dina_minggu(t)` (ISO 1=Senen..7=Minggu) semua `-> utuh`;
  `jeneng_dina(t) -> tulisan`, `taun_kabisat(taun: utuh) -> bolean`,
  `cacah_dina_sasi(taun: utuh, sasi: utuh) -> asil<utuh, tulisan>`.
- `tambah_dina(t, n: utuh)` (24 jam tetap), `tambah_jam(t, n: utuh)`,
  `tambah_menit(t, n: utuh)`, `tambah_dhetik(t, n: utuh)` semua
  `-> asil<tanggal, tulisan>`; `selisih_dhetik(a, b)`,
  `selisih_milidhetik(a, b)`, `selisih_dina(a, b)` semua `-> utuh`.
- `dadi_iso(t) -> tulisan`, `format(t, pola) -> asil<tulisan, tulisan>`
  (`%Y %m %d %H %M %S %f %z %A %%`; lainnya sesudah `%` `Kliru`).

Lokal dari libc sistem (`localtime_r`: `TZ` dan tzdata mesin, termasuk DST
bila mesinnya mengerti), bukan pustaka IANA sendiri dan tidak ada zona bernama
dalam API; hanya Unix 64-bit, di target lain lokal kembali UTC. Proot sering
UTC bila `TZ` belum diatur.

**`unicode`** (13 API; huruf adalah titik kode, bukan grapheme, tanpa
normalisasi — keluarga ZWJ 5, bendera 2, e+tanda gabung 2; API byte lama
`aksara`/`potong_tulisan`/`dawa` tidak berubah): `cacah_aksara(s) -> utuh`,
`aksara_ka(s, i: utuh) -> mbokmenawa<tulisan>`, `kode_aksara(s, i: utuh) ->
mbokmenawa<utuh>`, `saka_kode(kode: utuh) -> mbokmenawa<tulisan>`,
`potong(s, a: utuh, b: utuh) -> tulisan`, `walik(s)`, `gedhe(s)`, `cilik(s)`,
`resik(s)`, `resik_wiwit(s)`, `resik_pungkasan(s)` semua `-> tulisan`,
`golek(s, sing_digoleki) -> mbokmenawa<utuh>`,
`dhaptar_aksara(s) -> dhaptar<tulisan>`.

Contoh `uji/fixtures/contoh-lama/json_tanggal_unicode/` (absensi/lembur JSON bersarang, id
9007199254740993, lembur 150 menit Rp50.000); uji VM 39/39.

**`jagad_maya`:** `kasedhiya`, `prabote`, `rakit_ts`, `rakit_panggonan`,
`layani`, `lakokake`, `bukak_maya`.

**`webkit`:** `nomer_undhakan`, `carane_gambar`, `gaya`, `jendela`, `bukak`,
`momot_html`, `bali`, `maju`, `momot_maneh`, `mandheg`, `bisa_bali`,
`bisa_maju`, `lagi_momot`, `alamat`, `judhul_kaca`, `majune`, `nomer_http`,
`kahanan`, `galat`, `lakokake_js`, `asil_js`, `nalika_owah`, `owah_pungkasan`,
`katon`, `sawise`, `atur_omah`, `omah`, `unduh`, `kahanan_unduhan`,
`majune_unduhan`, `berkas_unduhan`, `galat_unduhan`, `wadhah_unduhan`,
`cacah_unduhan`, `batalake_unduhan`, `katrangan_tls`,
`terusake_sertifikat_lokal`, `golek`, `atur_panggolekan`, `panggolekan`,
`atur_proxy`, `proxy`, `bukak_setelan`, `bukak_piranti`, `katrangan_piranti`,
`uripake_maneh`, `atur_pangeling`, `pangeling`, `gaya_berkas`,
`momot_maneh_gaya`, `berkas_gaya`, `galat_gaya`, `jendela_trapan`,
`ndhaptarake_prentah`, `kirim_kadadeyan`, `isi_tulisan`, `isi_utuh`,
`isi_pecahan`, `isi_bolean`, `isi_json`, `mlaku`, `tutup`. Wrapper desktop
v0.11.0: `jendela_trapan(id, judhul, wadhah, jembar, dhuwur)` hanya WebView
tanpa chrome browser, judul tetap, id a-z 0-9 - _; folder relatif dari folder
binari lalu cwd (setiap calon hanya diterima bila `index.html`-nya ada; tanpa
bergantung tempat binari pakai `wadhah_gawan("index.html")`, §10a), aset
dilayani `trapan-jowo://<id>/` dari konteks sendiri (bukan HTTP/file://),
keluar folder/tersembunyi/>32 MiB ditolak, CSP+policy menolak jaringan dan
navigasi luar. `ndhaptarake_prentah(id, jeneng, fungsi)`: fungsi
`(data: tulisan) -> tulisan` JSON, kosong = null, kolom `galat` = Promise
ditolak; JS `jowo.timbali(jeneng, data)` Promise asli WebKit dan
`jowo.rungokake(jeneng, fungsi)` untuk `kirim_kadadeyan(id, jeneng, data_json)`. Batas pesan 256 KiB; jembatan hanya bingkai utama wrapper itu,
browser lama tidak punya; perintah sinkron thread utama, isi folder dipercaya.
Gaya CSS GTK pengguna: API eksplisit > `JOWO_BERKAS_GAYA` >
`$XDG_CONFIG_HOME/browser-jowo/gaya.css` (bawaan
`~/.config/browser-jowo/gaya.css`), prioritas 900 di atas tema 800, batas
256 KiB, tanpa `@import`; jelek/hilang eksplisit menghasilkan galat jelas dan
kembali tema bawaan, berkas bawaan hilang diam. Muat ulang hanya dari tombol
Setelan/API, tanpa polling. Tampilan Setelan v0.11.1: tombol
Peteng/Padhang/Alas/Wengi/Kembang/Kopi/Berkas dhewe di panel, klik langsung
dipasang dan disimpan `tampilan=` dalam berkas pengaturan (hanya tampilan),
tema warna ditanam runtime satu cetakan palet, panel bisa digulung; `gaya.css`
tidak pernah ditimpa/dihapus, berkas sendiri hilang/jelek galat di panel dan
tampilan sebelumnya kembali tanpa tersimpan. Eksplisit API/env dipasang dulu
dan disebut di panel, klik UI menang untuk proses itu; pilihan tersimpan
mengalahkan bawaan `gaya()` dan `gaya.css` otomatis; belum pernah memilih
perilaku lama. Ingatan `irit` (bawaan proot/CPU) atau `lumrah`, persisten:
irit adalah model cache sedang, page cache mati, dan tekanan ingatan WebKit
(web 512 MB, jaringan 128 MB, ambang 0,33/0,75, poll 5 detik, kill 0) yang
berlaku sesudah program dibuka lagi; bukan batas keras dan tidak mematikan
JavaScript/video. Galat TLS: halaman galat Jowo dengan flags persis,
verifikasi tidak dimatikan; pengecualian hanya eksplisit untuk
localhost/*.localhost/127.0.0.0/8/::1, sertifikat+host itu saja, proses ini
saja, tidak disimpan. Situs umum/LAN selalu ditolak. Alat v0.11.2: panel
native (tombol Piranti/F12) yang membaca respons utama yang sudah diterima
WebKit, manajer cookie WebKit, dan keterangan TLS WebKit untuk halaman
sekarang; tidak ada permintaan baru, proxy, intersepsi, CA, atau perubahan
verifikasi. Hanya header keamanan yang dipilih, Server/X-Powered-By,
nama+bendera efektif cookie (nilai tidak diambil), alamat tanpa
query/fragment/userinfo, status/waktu/pengalihan yang terlihat, dan
sertifikat HTTPS (versi TLS tidak tersedia di API WebKitGTK).
Berkas/wrapper/TLS ditolak pesannya jelas. `bukak_piranti(id)`,
`katrangan_piranti(id)` teks yang sama. Sejak v0.10.0 Tahap 3E
62 API ini juga jalan di backend asli Linux tanpa rustc, dari
logika Jowo `pustaka/webkit/asli.jowo` (4.281 baris) di atas
WebKitGTK sistem; backend Rust lama (riwayat ≤v0.33.0) dulu memakai
`native/webkit_linux.rs`. Di Windows `webkit` tetap ditolak
mengarah `webview2`. Bukti lokal `momot_html`+JS+`asil_js`
lulus Xvfb (WebKitGTK 2.52.6 di VM); HP/internet sungguhan
belum terbukti.

**`webview2`** (v0.1.4 eksperimental, belum PC Windows sungguhan; hanya
Windows x64, browser Microsoft Edge WebView2 sungguhan — mesinnya milik
Microsoft, bukan mesin buatan Jowo, bukan GTK/MSHTML/IE, dan bukan Edge luar).
Satu jendela browser mandiri per proses, toolbar Win32 native (Bali, Maju,
Momot maneh, Mandheg, kolom alamat, Bukak, bilah keadaan), tanpa tab dan tanpa
callback Jowo. Tanda tangan terlihat di `pustaka/webview2/utama.jowo` (19
fungsi `njero _webview2` saat v0.1.4, kini 20 dengan
`dialog_pesen`), logika backend asli Jowo di
`pustaka/webview2/asli.jowo` (1.808 baris) di atas WebView2 COM
sistem sehingga bisa dikompile PE tanpa rustc, contoh
`uji/fixtures/contoh-lama/browser_windows/`:
`kasedhiya() -> bolean`, `nomer_undhakan() -> tulisan`,
`galat_pungkasan() -> tulisan`,
`jendela(id: &tulisan, judhul: &tulisan, jembar: utuh, dhuwur: utuh, profil:
&tulisan) -> bolean` (ukuran `utuh` asli 560x380..16384x16384, piksel apa
adanya tanpa DPI sendiri; id 1-128 karakter tanpa kontrol, judul kosong
menjadi "Browser Jowo"), `bukak(id, alamat)`, `momot_html(id, html)` (paling
besar 2.000.000 byte), `bali/maju/momot_maneh/mandheg(id)`, semua
`-> bolean`; `bisa_bali/bisa_maju/lagi_momot(id) -> bolean`;
`alamat/judhul_kaca/kahanan/galat(id) -> tulisan`; `mlaku()` dan
`tutup() -> bolean`. Id dipertahankan walaupun jendelanya satu: id yang
tidak sama gagal, jendela kedua selalu gagal walaupun yang pertama sudah
ditutup, `mlaku()` sekali. `bukak`/`momot_html` sebelum WebView2 siap hanya
mengantrekan navigasi terakhir; perintah harus dari thread UI (yang membuat
jendela), `tutup()` dari thread lain lewat pesan, yang membaca keadaan boleh
dari mana pun dan tetap hidup sesudah ditutup.

Prasyarat dan batas target: Microsoft Edge WebView2 **Evergreen Runtime**
harus sudah terpasang di Windows (tidak dibundel; Edge pratinjau
beta/dev/canary ditolak sebagai Runtime tidak ketemu) dan
`WebView2Loader.dll` x64 resmi di samping .exe — kompiler memeriksa SHA-256
dan lisensi loader pustaka lalu menyalin DLL +
`WebView2Loader-LICENSE.txt` + `WebView2Loader-NOTICE.txt` ke folder keluaran
(`-o`, proyek `asil/`, langsung/cache), runtime hanya
membuka DLL mutlak dalam folder .exe sendiri, tidak pernah folder sekarang
atau PATH. Asal dan hash loader di `pustaka/webview2/loader/x64/ASAL.md`.
Linux menolak `webview2` menunjuk `webkit`, Windows menolak `webkit` menunjuk
`webview2`, dan `gui`+`webview2` bersamaan ditolak (dua perulangan pesan);
Hansip tidak memeriksa target; penolakannya ketika mengompile. ARM64 Windows dan MSVC ditolak (target hanya Windows x86_64).

Keamanan: environment selalu Evergreen dengan folder data eksplisit
`%LOCALAPPDATA%\jowo\webview2\<profil>` (profil 1-64, hanya
huruf/angka/titik/garis bawah/tanda hubung ASCII, tanpa `..`, pemisah, atau
nama perangkat Windows; `LOCALAPPDATA` hilang gagal jelas) dan tanpa options;
variabel `WEBVIEW2_*` yang bisa memindahkan Runtime, folder data, saluran,
atau menambah argumen browser dihapus dari proses sendiri sebelum loader
(kebijakan registry admin tidak diklaim bisa dilawan). `IsWebMessageEnabled`
dan `AreHostObjectsAllowed` FALSE; tidak ada argumen browser tambahan,
pelemah sertifikat, CA khusus, atau MITM. Satu validator alamat native untuk
API dan toolbar: NUL/kontrol/spasi dalam/backslash ditolak; API harus
`http://` atau `https://` eksplisit; toolbar tanpa skema menjadi https
kecuali localhost/loopback http; `file`/`data`/`javascript`/`about`/skema
lain dari masukan pengguna ditolak, sedangkan `NavigationStarting` hanya
keadaan dan tidak memblokir semua skema halaman. Popup dari gestur pengguna
http/https ditunda ke jendela yang sama, yang bukan gestur atau skema lain
diblokir — login `window.open` yang butuh jendela terpisah bisa rusak. Judul
jendela `"<judul halaman> — <judul awal>"`, alamat dari `SourceChanged`,
tombol dari `HistoryChanged` + `CanGoBack`/`CanGoForward`, Mandheg hanya
ketika memuat, `OperationCanceled` menjadi "Dimandhegake.", proses WebView2
gagal dicatat sebagai galat tanpa menutup sendiri.

Belum ada/belum terbukti: tab, jendela banyak, unduhan sendiri, ekstensi, DPI
sendiri, callback Jowo, jembatan JS, dan — dalam tahap ini — PC Windows
sungguhan: buktinya cross-compile, Wine tanpa Runtime, dan mock loader COM
untuk uji saja (bukan WebView2), jadi situs terlihat, masuk log, dan video
belum terbukti.

**`trapan`** (v0.18.0, modul utama ke-9): aplikasi desktop
HTML/CSS/JavaScript lokal lintas platform . Satu
sumber kebenaran tanda tangannya blok `njero _trapan:` di
`pustaka/trapan/utama.jowo`, 13 fungsi persis:

```jowo
fungsi jendela(id: &tulisan, judhul: &tulisan, wadhah: &tulisan, jembar: utuh, dhuwur: utuh) -> bolean
fungsi ndhaptarake_prentah(id: &tulisan, jeneng: &tulisan, aksi: fungsi(tulisan) -> tulisan) -> bolean
fungsi kirim_kadadeyan(id: &tulisan, jeneng: &tulisan, data_json: &tulisan) -> bolean
fungsi isi_tulisan(data: &tulisan, jeneng: &tulisan) -> tulisan
fungsi isi_utuh(data: &tulisan, jeneng: &tulisan) -> utuh
fungsi isi_pecahan(data: &tulisan, jeneng: &tulisan) -> pecahan
fungsi isi_bolean(data: &tulisan, jeneng: &tulisan) -> bolean
fungsi isi_json(data: &tulisan, jeneng: &tulisan) -> tulisan
fungsi galat_pungkasan() -> tulisan
fungsi kasedhiya() -> bolean
fungsi dialog_pesen(judhul: &tulisan, pesen: &tulisan) -> bolean
fungsi mlaku() -> bolean
fungsi tutup() -> bolean
```

Ukuran jendela `utuh` (bukan `pecahan` lawas webkit).
`jendela(id, judhul, wadhah, jembar, dhuwur)` membuat jendela
tanpa toolbar browser dari folder aset lokal `wadhah` yang
harus memuat `index.html` (ditemukan `wadhah_gawan("index.html")`,
§10a; aset folder di samping binari/paket, belum ditanam ke
binari). Id jendela 1–63 aksara a-z, 0-9, `-`, `_`, diawali
huruf kecil/angka. Di Windows v0.18.0 satu jendela trapan per
proses (batas runtime WebView2 sekarang); jendela kedua gagal
jelas dengan `galat_pungkasan()`. Di Linux boleh banyak id
seperti `webkit`. `ndhaptarake_prentah(id, jeneng, aksi)`:
`aksi: fungsi(tulisan) -> tulisan`, JSON masuk dan JSON
keluar; nama perintah kosong/tidak sah ditolak (`salah`),
mendaftarkan nama yang sama mengganti handler lama.
JavaScript halaman lokal hanya memakai
`window.jowo.timbali(jeneng, data)` (Promise; balasan handler
`{"galat":"..."}` menolak Promise) dan
`window.jowo.rungokake(jeneng, fungsi)` untuk kejadian dari
`kirim_kadadeyan(id, jeneng, data_json)`. `isi_tulisan`/
`isi_utuh`/`isi_pecahan`/`isi_bolean`/`isi_json` membaca
kolom JSON perintah. Kegagalan apa pun mengembalikan `salah`
dan mengisi `galat_pungkasan()` bahasa Indonesia;
`kasedhiya()` memeriksa mesin WebView siap sebelum apa pun,
dan `dialog_pesen(judhul, pesen)` dialog modal untuk kegagalan
program siap klik supaya tidak hilang diam-diam. `mlaku()`
putaran pesan sampai jendela ditutup, `tutup()` menutupnya.

Lapisan dan backend: Linux simbol runtime `tp_*` di
`pustaka/webkit/asli.jowo` di atas logika `wk_*` yang sudah
terbukti (skema `trapan-jowo://`, CSP, jembatan hanya frame
utama trapan) untuk backend asli, cermin Rust oracle
`__trapan_*` di `native/webkit_linux.rs`; Windows mode trapan
di `pustaka/webview2/asli.jowo` (simbol `tp_*`, jendela Win32
tanpa toolbar, origin lokal sintetis, intercept
`WebResourceRequested` fail-closed, `IsWebMessageEnabled` TRUE
hanya jendela trapan, `AreHostObjectsAllowed` tetap FALSE,
izin browser ditolak, popup/navigasi luar ditolak), cermin
Rust `__trapan_*` di `native/webview2_windows.rs`. Kompiler
Jowo dan oracle Rust mengenal `trapan` sama persis (daftar
modul, extension, callback perintah, kebutuhan runtime per
target, loader WebView2 hanya untuk program trapan/webview2
Windows yang benar-benar memanggil API, dead stripping backend
platform lain); impor tanpa panggilan tidak menyisipkan
runtime dan tidak menyalin loader. Kombinasi: sejak v0.19.0 `gui + trapan` boleh di Windows
hanya berurutan dalam satu proses/satu thread UI (satu
putaran pesan pada satu waktu; trapan gagal/ditutup lalu
`gui.mlaku()`, atau gui ditutup lalu `trapan.mlaku()`;
memulai putaran satu tampilan menutup jendela tampilan lain
yang masih hidup, kecuali `trapan.mlaku()` yang gagal
pra-cek Runtime/loader tidak merusak jendela gui;
`mlaku()` bersarang dari handler tampilan lain ditolak
jelas; trapan tetap satu jendela dan sekali `mlaku()` per
proses; timer gui tetap berbunyi di putaran trapan/dialog
modal), sedangkan `trapan + webview2` tetap ditolak di
Windows (satu runtime WebView2); `trapan + webkit` di Windows
dan `trapan + webview2` di Linux gagal jelas karena modul
khusus platformnya salah target; di Linux `gui + trapan` dan
`webkit + trapan` berbagi GTK yang sama. API lama `webkit`
(62) dan `webview2` (20) tidak berubah.

Keamanan jembatan: hanya aset lokal folder aplikasi, halaman
internet jauh tidak mendapat `window.jowo`; perintah allowlist
hanya yang didaftarkan program Jowo, tidak ada API
berkas/proses/jaringan generik lewat trapan, izin sensitif
hanya lewat perintah sempit milik aplikasi dan validasi data
selalu di Jowo; traversal (termasuk persen-encoding), symlink
keluar, berkas tersembunyi, dan aset di atas 32 MiB ditolak;
CSP dan navigasi luar dibatasi, tanpa CDN; pesan dan jawaban
maksimum 256 KiB, JSON rusak/perintah tak dikenal/handler
panic-galat/jawaban bukan JSON menolak Promise tanpa membuat
aplikasi crash. Prasyarat: Linux desktop + layar + WebKitGTK
4.1 (`libwebkit2gtk-4.1-0`), berat RAM di proot HP; Windows
x64 Microsoft Edge WebView2 Runtime Evergreen terpasang
(tidak dibundel) + `WebView2Loader.dll` resmi di samping
`.exe`, belum didukung tanpa WebView2 Runtime karena Runtime tidak ada
di sana. Mesin WebView milik sistem, bukan buatan Jowo.
Contoh `uji/fixtures/contoh-lama/absensi_desktop/` (pindah dari `webkit`,
jendela 960×620 utuh di 1024×640); bab belajar
`dokumentasi/22-trapan-lintas-platform.md`. Bukti dan angka
uji v0.18.0 di catatan rilis versi itu; bukti VM/qemu/Wine/
mock bukan bukti HP/PC Windows.

**`layanan`** (Linux native saja; cross/musl/Termux ditolak karena SONAME
Termux belum terverifikasi; prasyarat Ubuntu
`sudo apt install libssl3 libsqlite3-0 libargon2-1`). Tanda tangan persis dari
`src/pustaka.rs` (`&` = dipinjam otomatis dalam panggilan):

- `layani_https(port: utuh, sertifikat: &tulisan, kunci: &tulisan, nangani)` —
  OpenSSL, TLS >= 1.2, sertifikat/kunci PEM pengguna; tanpa SNI/mTLS/HSTS
  otomatis. `layani_https_alamat` v0.13.0 dalam pengerasan di atas.
- `tandha_csrf(p) -> tulisan`, `csrf_bener(p) -> bolean` (v0.13.0). Tanda
  baru 32 byte acak terikat sesi dalam permintaan itu (`""` bila belum
  masuk/acak gagal/berkas sesi tidak bisa ditulis), hanya sidik SHA-256 yang
  disimpan, paling banyak 8 tanda hidup per sesi. `csrf_bener` membaca
  berurutan header `X-Tandha-CSRF`, argumen `tandha_csrf`, bagian multipart
  `tandha_csrf`; tanpa sesi/tanda sesi lain/wujud rusak semua `salah`. Tidak
  memeriksa metode HTTP: aplikasi yang memanggil dalam setiap perubahan
  keadaan, dan jangan mengubah lewat GET.
- `atur_berkas_sesi(jalur) -> asil<utuh, tulisan>` (v0.13.0, opt-in, sekali
  sebelum melayani) — kembali jumlah sesi hidup yang terbaca. Berkas 0600
  hanya sidik SHA-256 tanda sesi/CSRF, waktu habis, dan pemiliknya (heksa);
  tanda mentah tidak pernah ditulis; setiap perubahan atomik utuh. Berkas yang
  bisa dibaca orang lain, terlalu besar, atau rusak = `Kliru` jelas. Satu
  proses saja.
- `ngidini_asal_websocket(asal) -> bolean` (v0.13.0) — izin satu asal
  `http(s)://wewenang` persis tanpa jalur, paling banyak 32; wujud
  rusak/daftar penuh `salah`.
- `bukak_panyimpen(jalur) -> asil<panyimpen, tulisan>`;
  `lakokake(db, sql, isian: dhaptar<tulisan>) -> asil<utuh, tulisan>`;
  `takon_panyimpen(db, sql, isian) -> asil<dhaptar<dhaptar<tulisan>>, tulisan>`;
  `wiwit_rerembugan(db)`, `rampungake_rerembugan(db)`,
  `batalake_rerembugan(db)` semua `-> asil<utuh, tulisan>`. SQLite: argumen
  hanya lewat bind teks (jumlahnya harus persis `?`), satu perintah per
  panggilan, WAL, NULL menjadi `""`, hasil >100.000 baris galat.
- `cacah_bageyan(p) -> utuh`, `jeneng_bageyan(p, i: utuh) -> tulisan`,
  `isi_bageyan(p, i) -> tulisan`, `jeneng_berkas_bageyan(p, i) -> tulisan`,
  `simpen_bageyan(p, i, wadhah) -> asil<tulisan, tulisan>`. Multipart: maks 32
  bagian, body total tetap < 1 MiB, nama berkas diamankan, tidak pernah
  menimpa.
- `gawe_sesi(sapa) -> tulisan`, `sesi_sapa(p) -> mbokmenawa<tulisan>`,
  `metu_sesi(p) -> bolean`,
  `kirim_karo_sesi(klien, nomer: utuh, isi, tandha, aman: bolean)`. Token
  32 byte RAND OpenSSL, cookie `sesi_jowo` HttpOnly SameSite=Lax,
  cookie/header lama `sesi_wojo`/`wojo-sesi-1` hanya dibaca alias
  kompatibilitas v0.2.0, yang ditulis selalu `sesi_jowo`/`jowo-sesi-1`, Secure
  bila `aman`, umur 12 jam, sesi dalam memori, atau awet dalam berkas bila
  `atur_berkas_sesi` dipanggil.
- `sandi_digawe(sandi) -> asil<tulisan, tulisan>` (Argon2id),
  `sandi_cocog(sandi, cithakan) -> bolean`, `lolos_html(t) -> tulisan`.
- `websocket_ana(p) -> bolean`, `tampani_websocket(klien, p) -> bolean`,
  `waca_pesen(klien) -> mbokmenawa<tulisan>`,
  `kirim_pesen(klien, isi) -> bolean`, `nutup_websocket(klien) ->
  bolean`. WebSocket tulisan RFC 6455: mask klien wajib,
  ping/pong/close/fragmentasi, biner 1003, batas 64 KiB frame / 256 KiB
  pesan, timeout 5 menit, memegang 1 dari 64 thread. Origin (v0.13.0): bila
  header `Origin` ada satu, harus sama dengan `Host` (nama dan port efektif)
  atau diizinkan `ngidini_asal_websocket`; tanpa `Origin` diterima (klien
  bukan browser); ganda, `"null"`, atau wujud rusak ditolak. Auth/sesi tetap
  urusan aplikasi.

Tingkat produksi yang layak dan yang belum di `PRODUKSI.md`; audit internal
dan temuan yang masih ada (graceful shutdown, unggahan streaming, lockout,
sesi antar proses, keep-alive/HTTP/2, HSTS/SNI/mTLS, sandbox WebKit) di
`AUDIT-KEAMANAN.md`.

Nilai tulisan runtime lama BELUM diubah di v0.9.0: keadaan webkit tetap
`"durung"/"muat"/"rampung"/"galat"`, `gambar_swara.rupane` tetap
`"gambar"/"audio"/"video"`, env tetap `JOWO_FOLDER_UNDUHAN`. Ini sisa campuran
yang diakui, ditunda supaya perbandingan tulisan lama tidak salah diam-diam.

## 12. Pesan galat dengan nomor baris

Sejak v0.1.1 galat kode yang ditolak gerbang Hansip, di stderr, diawali
persis `Bosok! Kode mu bosok!` lalu `Hansip nolak kodene: <kategori>.`,
`dalan:baris:kolom: pesan asli` dengan cuplikan baris, tanda `^`, Sebabe, dan
Ndandani (§12a); galat codegen langka tanpa span bisa tanpa baris lokasi.
Pesannya bahasa Jawa. Lexer/parser menunjuk token persis; galat semantik,
tipe, dan pinjam menunjuk awal pernyataan karena AST belum menyimpan span
setiap subekspresi. Yang bukan Bosok terdaftar persis di §12a.

Batas masukan v0.13.0 (`src/parser.rs`): bersarang ekspresi paling dalam 200
tingkat (termasuk rantai kiri `1 + 1 + …` dan `x.a.a…` yang pohonnya dalam
walaupun diparse memakai perulangan), blok 100, tipe 64; persis di batas sah,
melebihi galat rapi yang memberi tahu memecah menjadi variabel/fungsi lebih
kecil — bukan tumpukan penuh. Batas modul di §10. Pesan galat dan cuplikan
dibatasi panjangnya (cuplikan di sekitar kolom, pesan diringkas dengan `…`)
dan karakter kontrol diganti, jadi baris megabita atau nama raksasa tidak
membuat galat raksasa atau mengubah terminal. `uji/fuzz_kompiler.py` menjaga
aturan ini: masukan apa pun keluar 0 atau 1 dengan galat rapi, tidak
panic/sinyal/macet, dan hasil ulangan persis sama.

Sejak v0.12.0, pemeriksa tipe (`src/typeck.rs`) berjalan sesudah validasi
nama/impor dan sebelum pemeriksaan pinjam Hansip, codegen, dan rustc. Yang
diperiksa: literal, variabel/anotasi/konstanta, operator, keadaan/perulangan,
fungsi (jumlah dan tipe argumen, nilai kembali, jalur yang harus
`mbalekake`), `&`/`&owah`/dereferensi, `wangun`/field,
`pamilih`/varian/`cocogake` dengan ikatan dan keutuhan pola,
daftar/peta/indeks, `asil`/`mbokmenawa`/`?`, konstanta modul, `wadah`,
fungsi bawaan, callback, dan API `dhata`, `gambar_swara`, `pandeleng`,
`jagad_maya`, `webkit`, `layanan`. Registry dan tanda tangan yang dipakai sama
dengan codegen/`src/pustaka.rs`, bukan salinan kedua. Konteks tipe dipakai
untuk `[]`, `{}`, `Kasil`/`Kliru`, `Ana`/`OraAna`, dan tipe bersusun.
Adaptasi `utuh -> pecahan` hanya di batas API runtime lama; fungsi pengguna
dan `layanan` ketat. Pinjaman otomatis dan clone pragmatis yang memang
semantik bahasa tetap. Pesan galat menyebut tipe yang dibutuhkan dan yang
diberikan.

Keterbatasannya: ini pemeriksa tipe untuk bahasa yang didukung sekarang,
bukan janji rustc tidak akan menolak apa pun. Hansip sejak v0.16.0 NLL (§9),
tetapi liveness per pernyataan, belum nama lifetime, dan tempat yang tidak
diketahui masih bisa menjadi galat ownership rustc; generik/trait dan
thread/async v0.16.0 diperiksa di sini untuk kasus biasa, bukan solver trait
rustc. Sejak v0.14.0 pemeriksa ini juga mencakup closure, fungsi umum dan
batasannya, `watak`/`nglakoni`/`cara`, `gandhengan`/`kosong`, penjaga
`cocogake`, `pamilih` antar modul, dan pola `rakit_tulisan` (§6a). Belum ada
inferensi seprogram, atau pemeriksaan isi SQL/JSON/HTML/JavaScript/TypeScript
di dalam tulisan. Pinjaman bersusun atau dalam `wangun`/`pamilih`, kunci peta
yang tidak bisa dibandingkan persis, rekursi by-value tanpa daftar/peta, dan
`sambungan`/`panyimpen` dalam `wangun`/`pamilih` ditolak dengan pesan jelas.

## 12a. Hansip dan perintah `jowo hansip` (v0.1.1)

**Hansip** nama Jowo untuk gerbang yang memeriksa kode sebelum binari dibuat.
Urutannya persis: pemuat sintaks dan modul, lalu validasi nama/impor dan
pemeriksa tipe (`typeck`), lalu Hansip ownership/pinjam, lalu codegen dalam
ingatan (in-memory; sebagian validasi memang hidup di sana), terakhir
peringatan bocor — semua sebelum `rustc` dan sebelum binari. Inti
ownership/pinjamnya `src/hansip.rs`, wujud pesan Bosok-nya `src/bosok.rs`.
Gerbang ini dipakai jalur kompile, jalur langsung, `-c`, stdin, proyek
`bangun`/`lakokake`/`uji`, REPL, CLI yang dipanggil editor, dan
`jowo hansip`; galat sintaks `rapikake` dan `peling` memakai Bosok yang sama.
Keterbatasan target dan ikon diperiksa sebelum gerbang. Cache hit yang persis
sama melewati gerbang, karena isi, versi, dan `rustc`-nya sama dan dulu sudah
lolos; yang berubah diperiksa lagi, dan dalam cache hit peringatan tidak
diulang. Batas lama tetap: span semantik awal pernyataan, liveness per
pernyataan, belum nama lifetime, tempat yang tidak diketahui, dan bukan solver
trait rustc.

```bash
jowo hansip berkas.jowo   # siji berkas karo kabeh impore
jowo hansip               # proyek jowo.proyek ing wadhah saiki; asil/ ora digawe
jowo hansip -             # program saka stdin
jowo hansip --help
```

Perintah ini memeriksa saja: tanpa `rustc`, tanpa binari, tanpa cache; target
dan pustaka sistem tidak diperiksa. Yang lolos, misalnya `halo.jowo` dalam
folder sekarang, keluarannya persis:

```text
Hansip: aman. 'halo.jowo' lolos sintaks, modul, jeneng, jinising, lan memori. Ora ana rustc sing dilakokake lan ora ana binari sing digawe.
```

Dalam editor: menu **Edit > Priksa Hansip** dan menu konteks; tab disimpan
dulu, tanpa `rustc`, keluaran di panel, kursor melompat ke baris pertama.

Galat kode yang ditolak keluar ke stderr, baris pertama persis
`Bosok! Kode mu bosok!`, lalu `Hansip nolak kodene: <kategori>.`, lokasi
`dalan:baris:kolom:` dengan pesan aslinya, cuplikan baris dengan tanda `^`,
`Sebabe:`, dan `Ndandani:`. Kategorinya: `sintakse salah`,
`module utawa impore salah`, `jenenge ora ketemu`, `jinisinge ora cocok`,
`memorine mbebayani`, dan `kodene ora sah`. Galat codegen langka yang tidak
punya span bisa tidak punya baris lokasi/cuplikan.

Yang **bukan Bosok**: berkas utama tidak ada, izin, `rustc` tidak ada, target
tidak didukung, pustaka standar/sistem hilang, argumen CLI salah, `.jawa`
lama, batas ukuran, dan UTF-8 rusak. Itu dilaporkan apa adanya, karena
memperbaiki kode tidak akan menyelesaikannya.

Contoh persis dari pohon ini (stderr, keluar 1). Sintaks:

```bash
printf 'iki x =\n' | jowo hansip -
```

```text
Bosok! Kode mu bosok!
Hansip nolak kodene: sintakse salah.
<stdin>:1:8: galat: ekspresi ora sah (ketemu BarisBaru)
  | iki x =
  |        ^
Sebabe: wangun pranyatan ing tandha ^ ora cocog karo sintaks Jowo, dadi Hansip mandheg sadurunge mriksa jeneng, jinising, lan memori.
Ndandani: delengen baris ing tandha ^ lan baris sadurunge: priksa kurung sing durung ditutup, titik loro (:) ing pungkasan sirah blok, koma, lan isian sing kurang utawa kakehan.
```

Memori:

```bash
jowo hansip - <<'EOF'
fungsi jupuk(s: tulisan) -> tulisan:
    mbalekake s

iki jeneng = "Arin"
iki pindhahan = jupuk(jeneng)
nulis jeneng
EOF
```

```text
Bosok! Kode mu bosok!
Hansip nolak kodene: memorine mbebayani.
<stdin>:6:1: galat silihan: variabel 'jeneng' dienggo sawise dipindah
  | nulis jeneng
  | ^
Sebabe: nilaine wis dipindah menyang panggonan liya, dadi variabel lawas ora nduweni nilai maneh. Iki sing njaga supaya siji nilai ora diduweni loro panggonan bebarengan.
Ndandani: enggo variabel anyar sing nampa pindhahan iku, salinen dhisik nganggo salinan(...) yen loro-lorone dibutuhake, utawa isinen variabel lawas maneh sadurunge dienggo.
```

Hansip adalah pemeriksa Jowo sebelum kompile backend asli;
tidak ada rustc yang dijalankan (v0.34.0).

**Peringatan bocor dibatasi persis, bukan pemeriksa semua bocor.** Yang
diperingatkan hanya wadah yang didefinisikan di luar `nalika bener` (termasuk
`wadah` global dan parameter) dan ditambah di dalamnya memakai
`tambah(dhaptar, ...)`, `lebokake(peta, kunci non-literal, ...)`,
`peta[kunci] = ...`, atau tulisan yang dikenal `s = s + ...`, tanpa jalan
keluar, tanpa `dawa(x)` dalam keadaan, tanpa `busak`, tanpa diisi lagi, dan
tanpa dikirim `&owah`. Pustaka standar dilewati. Peringatannya ke stderr dalam
`jowo hansip` dan ketika mengompile, kode keluar tidak berubah, binari tetap
dibuat. Yang tidak diperingatkan: perulangan
keadaan lain, rekursi, tumbuh melewati fungsi, field, siklus dinamis `Rc`,
dan sumber daya lain. Closure `Rc<dyn Fn>` tidak bisa membuat siklus sendiri;
nilai dinamis bisa berputar, tetapi itu tidak bisa dibuktikan dari AST. Socket
`Arc` ditutup ketika hilang, dan proses latar dibatasi 16. Rust sendiri juga
tidak menjamin bebas bocor; program yang berjalan lama tetap harus dipantau
memorinya di mesin sasaran. Peringatan ini berbeda dari linter sintaks
J001–J010 (§17).

Angka uji **pohon ini** v0.1.1: hansip 69/69, editor 197, `cargo test` 9/9,
regresi 46 lulus, 0 gagal, 0 dilewati (VM/Xvfb/qemu/Wine/PostgreSQL menurut
suite-nya); sesudah penyesuaian `jowo uji`, hansip diverifikasi lagi 69/69
ditambah proyek. HP sungguhan, Wayland, dan PC Windows sungguhan belum. Paket
rilis berkas terpisah dari pohon ini, dan dokumen pohon ini **tidak** mengklaim
paket final sudah diverifikasi.

**Pembaruan Jowo v0.17.0.** Gerbang Hansip yang sama kini
memeriksa juga lifetime bernama/outlives/variansi, aliran
MIR/CFG per ekspresi, kelas cekelan Fn/FnMut/FnOnce dan
tangkapan `nyekel(...)`, async berlifetime, `BisaKirim` dan
`BisaBareng`, drop `Pungkasan` beserta keadaan init/drop, dan
mutasi interior aman (§6, §6a, §6b, §6c, §9). Batas lama di
awal bagian ini — liveness per pernyataan dan belum nama
lifetime — sudah tidak berlaku; yang tetap berlaku: span
semantik, tempat yang tidak diketahui tidak selalu terlacak,
dan Hansip bukan solver trait rustc (perbandingan riwayat).
Hansip aman tetap bukan jaminan semua fitur/target didukung:
ulir sungguhan (dihapus v0.34.0) dan fungsi/holder/cara
berlifetime bernama yang belum didukung ditolak jelas saat
kompile sungguhan; async inti dan `dinamis` jalan.
Suite permanennya `uji/lifetime_mir_e2e.py`,
`uji/closure_async_send_sync_e2e.py`, dan
`uji/drop_interior_e2e.py` (oracle binari utama plus binari
Jowo asli sebagai `JOWO_NGAREP` di `uji/kabeh.py`), ditambah
korpus diferensial `uji/diferensial_rustc_e2e.py` melawan
rustc dengan klasifikasi SEPAKAT / LEBIH-KETAT-DISENGAJA /
LEBIH-LONGGAR-DISENGAJA / DI-LUAR-SUBSET / BUG (gagal bila
BUG > 0; mode cepat bawaan sekitar 600 kasus, `--penuh`
5.000+). Korpus itu subset terstruktur dan hanya memeriksa
terima/tolak Hansip saja. Bukti
v0.17.0 baru VM/qemu/Wine; HP/PC Windows belum terbukti.

## 13. Kata lama (deprecated)

Alias lama masih diterima sejak v0.9.0 dan boleh dibuang paling cepat v1.0
(kecuali `owah` yang sekarang kata kunci, dan 10 entri hantu gui yang
dihapus): `tulis`, `balekake`, `struktur`, `mut`; `angka` (= `pecahan`),
`teks`, `bool`, `socket`, `tabel`, `daftar`; pustaka `data`, `media`, `gui`,
`web`; dan nama fungsi lama di catatan migrasi lama. Contoh dan dokumen
baru hanya memakai nama standar. Sejak v0.20.0 (§10) `data`/`media`/`gui`/`web`
bukan alias di dalam kompiler lagi tetapi, ketika itu, berkas `pustaka/*.jowo`
sendiri yang isinya sama dengan `dhata`/`gambar_swara`/`pandeleng`/`jagad_maya`;
sejak v0.22.0 keempatnya modul utama, dan sejak v0.1.3 tinggal di
`pustaka/<nama>/utama.jowo`, sedangkan shim lamanya di `pustaka/lawas/`. `gui`
sekarang nama modul yang diakui di samping `pandeleng`, serapan teknis, bukan
kata Jawa lama dan bukan hanya alias lama. `socket` sekarang dua tempatnya:
tipe lama untuk `sambungan` di tempat tipe, dan nama modul TCP dalam
`nganggo socket` (§11). Pengecualian v0.15.0, sebelum v1.0 dan disengaja:
`ayo`, `kriya`, dan `fungsi` sudah tidak diterima sama sekali, karena
penggantinya (`iki`, `fungsi`) bukan alias di samping tetapi kata kunci
satu-satunya; galat migrasi dan alat migrasi di §2 dan
catatan migrasi lama.

## 14. Contoh standar

```jowo
nganggo dhata

fungsi ringkes(jalur: tulisan) -> tulisan:
    iki t = dhata.waca_csv(jalur)
    yen ora dhata.bener(t):
        mbalekake "Galat: " + dhata.galat(t)
    mbalekake "Gunggung lembur: " + dhata.gunggung(t, "jam_lembur")

nulis ringkes("absensi.csv")
```

```jowo
fungsi nangani(klien: sambungan, p: panjaluk):
    yen dalan_cocog(p, "GET", "/api/panganggo/:id"):
        iki id = isi_dalan(p, "/api/panganggo/:id", "id")
        kirim_json(klien, 200, "{\"id\":\"" + json_lolos(id) + "\"}")
        mbalekake
    kirim_json(klien, 404, "{\"galat\":\"ora ketemu\"}")

layani_http(8080, nangani)
```

## 15. Alat proyek dan pengujian (v0.13.0, nama v0.14.0)

Perintah hanya bila kata pertama persis; jalur berkas lama tidak berubah.
`bangun`/`lakokake`/`uji` dijalankan dari folder proyek sendiri, tidak mencari
naik.

- `jowo anyar <jeneng>` — membuat `jowo.proyek` (v0.13.0: `jawac.proyek`),
  `utama.jowo`, dan `uji/tuladha.jowo`. Nama 1-64 karakter, dimulai
  huruf/`_`, isinya huruf/angka/`-`/`_`; yang sudah ada (termasuk symlink
  putus) tidak pernah ditimpa.
- `jowo bangun [--target <triple>]` — mengompile utama menjadi
  `asil/<jeneng>`; `--target` mengalahkan `target` dalam berkas proyek.
- `jowo lakokake [-- <argumen>...]` — bangun lalu jalankan; kode keluar
  program diteruskan apa adanya. Target proyek yang bukan mesin ini ditolak
  sebelum mengompile.
- `jowo uji` — mengompile dan menjalankan semua `uji/*.jowo` urut nama (tidak
  rekursif), binari di `asil/.uji/`. Lulus bila keluar 0; keluar bukan 0,
  panik, atau tidak bisa dikompile adalah gagal yang ditunjukkan tanpa
  menghentikan lainnya; tidak ada uji adalah galat. Keluar 0 hanya bila semua
  lulus. Tidak ada batas waktu per uji.

`jowo.proyek` teks biasa (`wojo.proyek`/`jawa.proyek`/`jawac.proyek` lama
DITOLAK dengan pesan migrasi `piranti/migrasi-jowo.py`, tidak dibaca
diam-diam), satu `kunci = nilai` per baris, baris kosong dan `#` diabaikan,
tanpa tanda petik/bagian. Kunci hanya `jeneng` (wajib), `utama` (bawaan
`utama.jowo`; jalur relatif `.jowo` di dalam proyek, tanpa `..`), `target`
(triple satu kata), dan sejak v0.17.0 `ikon` (berkas PNG, §17). Kunci tidak
dikenal/ganda, baris tanpa `=`, atau nilai kosong galat yang menyebut nomor
baris. Tidak ada registry atau dependensi jaringan.

Regresi kompiler sendiri: `python3 uji/kabeh.py [--dhaptar] [--wates DETIK]
[jeneng...]` — bangun sekali, jalankan rangkaian terdaftar dan
`uji/*_e2e.py` lainnya; prasyarat hilang dilewati dengan sebab dan ditandai
dalam ringkasan, bukan lulus; keluar 0 hanya bila tidak ada yang gagal.

## 16. CLI langsung, `-c`, REPL, cache (v0.14.0)

Satu binari `jowo`. Ini **kompiler, bukan interpreter**:
jalur langsung mengompile backend asli di balik layar lalu
menjalankan binarinya, tanpa rustc (v0.34.0).

- `jowo <layang.jowo> [argumen...]` — jalankan langsung. Argumen, stdin,
  stdout, stderr, dan kode keluar diteruskan persis. Sesudah berkas semua itu
  argumen program, kecuali argumen pertama yang persis `-o`/`--target`
  (itu kompile); argumen program seperti itu lewat `--`. Flag lama
  `--backend=rust`/`--rust` adalah galat migrasi. Perubahan
  yang terasa: `jowo halo.jowo` sekarang menjalankan, bukan mengompile menjadi
  `./halo` — pakailah `-o halo`.
- `jowo -c 'nulis "halo"' [argumen...]` — kode dari perintah.
- `jowo - [argumen...]` — program dari stdin (stdin programnya lalu sudah
  habis). `jowo` di terminal adalah REPL; stdin pipa adalah program dari
  stdin. `jowo -i`/`--repl` memaksa REPL.
- Yang tetap: `-o`, `--target`, `--backend=asli`, `--version`, `--help`,
  `anyar`/`bangun`/`lakokake`/`uji` (§15), dan `jowo run <layang>` menjadi
  alias jalur langsung.
- `jowo hansip <layang.jowo>` (v0.1.1) — gerbang Hansip saja, tanpa binari,
  `rustc`, dan cache (§12a); `jowo hansip` tanpa argumen memeriksa proyek
  `jowo.proyek` tanpa membuat `asil/`, `jowo hansip -` dari stdin,
  `jowo hansip --help` bantuannya.
- `--tanpa-cache` (atau `$JOWO_TANPA_CACHE=1`) tidak memakai/menulis cache;
  `--resikake-cache` menghapus semua.

Cache hit yang persis sama melewati gerbang Hansip (§12a):
isi dan versi sama dan dulu sudah lolos; yang berubah
diperiksa lagi, peringatan tidak diulang dalam cache hit.
Cache di `$JOWO_CACHE`, `$XDG_CACHE_HOME/jowo`, atau
`~/.cache/jowo`. Kuncinya SHA-256 isi berkas utama + semua
modul impor + versi `jowo` + flag (program berkas bawaan
ditambah folder setiap modul, §10a), jadi kode yang berubah
selalu dikompile lagi; entri rusak dikompile lagi. Tidak ada
rustc dalam kunci cache sejak v0.34.0.

REPL: prompt `jowo>`, sambungan `...`. Variabel, fungsi, `wangun`,
`pamilih`, `wadah`, dan impor awet antar masukan; blok beberapa baris
diakhiri baris kosong; galat atau panik tidak meracuni sesi;
`metu`/`pitulung`/`wiwit_maneh`, Ctrl-D, Ctrl-C; ekspresi polos dicetak
seperti `nulis`. Semantiknya: setiap masukan dikompile lagi dari sesi yang
disimpan + masukan baru, dan pernyataan `nulis`/ekspresi/efek sekali dibuang
supaya keluaran lama tidak diulang. Batasnya jelas: efek samping di dalam
pernyataan yang disimpan diulang setiap masukan (`iki x = waca_berkas(...)`
membaca lagi), `takon` menerima stdin kosong, sambungan/SQLite/jendela tidak
hidup antar masukan, belum ada riwayat panah naik, dan setiap masukan menunggu
kompile.

## 17. `rapikake`, `peling`, ikon (v0.17.0)

Galat sintaks `rapikake` dan `peling` memakai wujud Bosok yang sama dengan
§12a.

**Formatter.** `jowo rapikake <layang.jowo> [layang...]` merapikan di
tempatnya; `--priksa` tidak menulis dan keluar 1 bila ada yang belum rapi;
`--cithak <layang>` hasilnya ke stdout; `-` program dari stdin ke stdout.
Konservatif berdasarkan token/baris, bukan pretty-printer AST: berkas harus
sah lexer + parser dulu (yang tidak sah ditolak dan tidak ada yang ditimpa,
termasuk satu yang jelek dalam daftar banyak — semua dirapikan dalam ingatan
dulu), tipe/pinjaman tidak diperiksa, setiap berkas sendiri tanpa mengikuti
impor. Masuk baris 4 spasi per tingkat dari token Indent/Dedent lexer sendiri,
spasi di antara kata dibakukan, baris kosong dibersihkan (runtutan menjadi
satu, satu baris kosong sebelum fungsi/`wangun`/`pamilih`/`watak`/
`nglakoni` tingkat atas), BOM dibuang, CRLF menjadi LF. Komentar dan isi
tulisan persis seperti aslinya; nama, alias lama, dan urutan pernyataan tidak
pernah diubah; **tidak ada baris yang dipecah atau digabung** (bahasa ini
tidak punya sambungan baris), jadi baris panjang tetap panjang. Sebelum
ditulis, hasilnya di-lexer lagi dan harus menghasilkan urutan token, kata
kode, dan komentar yang persis sama; idempoten (41/41 berkas contoh identik
pada format kedua ketika diuji di VM). Menulis lewat berkas sementara +
rename, izin dijaga, yang sudah rapi tidak ditulis lagi.

**Linter.** `jowo peling <layang.jowo> [layang...]` menulis peringatan
`layang:baris:kolom: peling[W00x]: pesen` ke stdout dan keluar 0; `--kenceng`
keluar 1 bila ada peringatan satu saja; `-` dari stdin. Hanya sintaks per
berkas, tanpa impor/tipe/pinjaman — tidak menggantikan `jowo hansip` atau
kompile, dan peringatan bocor Hansip (§12a) bukan salah satu J001–J010 ini.
Berkas tidak sah sintaksnya adalah galat, bukan peringatan. Aturannya: J001
pernyataan tidak terjangkau sesudah `mbalekake` dalam blok yang sama; J002
variabel `iki` lokal yang tidak pernah dibaca (bukan parameter, perulangan,
ikatan pola, tingkat atas, atau nama berawalan `_`); J003 `nganggo` yang
aliasnya tidak pernah dipakai dalam berkas ini; J004 membandingkan tempat
dengan dirinya sendiri (pesannya menyebut periksa NaN untuk pecahan); J005
penetapan ke dirinya sendiri; J006 keadaan tetap (`yen bener`, `yen salah`,
`nalika salah`; `nalika bener` tidak, itu perulangan server); J007 `kanggo`
literal yang kosong; J008 cabang `cocogake` yang tidak terjangkau (pola ganda
atau sesudah `_`); J009 fungsi/cara lebih dari 100 baris; J010 komentar
TODO/FIXME. Bayangan nama dan baris panjang sengaja tidak diperingatkan. Uji
gabungan `uji/rapikake_peling_e2e.py` 96/96 di VM.

**Ikon Linux.** `jowo utama.jowo -o kasir --ikon ikon.png`; dalam proyek
`ikon = ikon.png` di `jowo.proyek` (§15). Berkas ELF Linux **tidak punya ikon
berkas standar seperti EXE Windows** — binari dalam pengatur berkas tetap ikon
bawaan "program". Yang dibuat dua: (1) byte PNG ditanam dalam binari dan
dipasang runtime GTK ke jendela (X11: `_NET_WM_ICON`, ikon taskbar/panel dan
bingkai; berkas PNG tidak dibaca ketika berjalan); (2) launcher
`kasir.desktop` + salinan `kasir-ikon.png` di samping binari. Untuk menu XFCE
salinlah `.desktop` ke `~/.local/share/applications/`, untuk desktop ke
`~/Desktop/` lalu izinkan ("Allow Launching") bila diminta. Jalur
`Exec`/`Icon` mutlak menurut tempat ketika dikompile; folder dipindahkan
membutuhkan kompile lagi atau `.desktop` disunting sendiri. `Terminal=false`,
`Categories=Utility;`, belum ada pilihan CLI untuk itu. `.desktop` buatan
pengguna sendiri tidak pernah ditimpa; hanya yang bertanda buatan jowo yang
boleh ditimpa ketika dibangun lagi. Di Wayland ikon jendela ditentukan
`.desktop` ini (belum diuji). Syaratnya: PNG saja, 16–1024 piksel per sisi,
paling besar 2 MiB, disarankan persegi 256x256; pemeriksaan wujud + CRC setiap
chunk, bukan dekode piksel. `--ikon` wajib dengan `-o`, native saja tanpa `--target`, tidak ada di jalur
langsung/cache/REPL. Contoh `uji/fixtures/contoh-lama/ikon/`.

## 18. Backend asli dan layanan portabel (v0.3.0, Tahap 1A)

**Backend.** Sejak v0.34.0 backend asli satu-satunya
backend: tanpa flag pun ia yang jalan dan `--backend=asli`
tetap diterima. Kompiler Jowo menulis ELF64 Linux
x86_64/aarch64 dan PE32+ Windows x86_64 sendiri (W^X,
deterministik) dan tidak pernah memanggil
`rustc`/`cc`/`as`/`ld`. Tempatnya: kompile eksplisit `-o`,
jalankan langsung, `-c`, `bangun`/`lakokake`/`uji` proyek,
dan `backend = asli` dalam `jowo.proyek` (flag mengalahkan
berkas; `backend = rust` galat migrasi). Hansip adalah
gerbang sebelum kompile. Target selain Linux x86_64/aarch64
dan Windows x86_64 ditolak jelas; flag lama
`--backend=rust`/`--rust` adalah galat migrasi, bukan saran
untuk beralih. `dinamis` dan async inti jalan; ulir
sungguhan dihapus berlabel migrasi async inti.
Representasi nilai, ABI internal, model memori, dan galat
runtime diatur `ABI-BACKEND-ASLI.md`. Paket/source v0.34.0
tanpa `jowo-rust`/rustc/Cargo/`.rs`; arsip oracle Rust lama
terpisah di luar paket, bukan prasyarat. HP belum
membuktikan v0.34.0 sampai ada laporan uji nyata.

**Layanan.** Dalam modul `layanan`, Linux native OpenSSL +
libargon2 sistem dan Windows BCrypt/Schannel (Argon2id/
PostgreSQL Windows ditolak jelas): kripto (acak aman,
base64url/heksa ketat, SHA-256/512, HMAC, `padha_ajeg`, AES-256-GCM `jowo1.`,
kunci dari sandi Argon2id), WebSocket server biner/ping/tutup kode dan klien
`ws://` loopback / `wss://` TLS terverifikasi, klien HTTP aman (https, http
hanya loopback, redirect tidak diikuti), dan klien OAuth2 (Authorization
Code+PKCE S256, Device Flow, Client Credentials, refresh, cabut, userinfo,
discovery). Byte ditulis base64url tanpa padding, hash/HMAC heksa kecil.
**JWT/`id_token` tidak ada API-nya** (verifikasi JWK belum terbukti,
`alg=none` tidak diterima). Tanda tangan, batas, dan contoh
(`uji/fixtures/contoh-lama/kriptografi`, `uji/fixtures/contoh-lama/websocket_klien`, `uji/fixtures/contoh-lama/oauth2`) diatur
`LAYANAN-KRIPTO-WEBSOCKET-OAUTH2.md`; bukti mock lokal
`uji/layanan_portabel_e2e.py`, bukan penyedia OAuth sungguhan dan belum HP.
(Keadaan v0.3.0 di atas sudah lewat: backend asli PE Windows
datang di v0.5.0, layanan pindah di v0.9.0 Tahap 3D, dan
GUI/WebKit/WebView2 pindah di v0.10.0 Tahap 3E; lihat status
dokumen di awal.)

## 19. FFI C-ABI dan runtime backend asli (v0.4.0, Tahap 2A)

**Tempatnya.** FFI pengguna hanya backend asli Linux x86_64/aarch64. Backend
rust (bawaan) menolak FFI dengan pesan jelas; Windows backend
asli/`layanan`/FFI ditolak dengan pesan jelas. Ini Tahap 2A, bukan Tahap 2
utuh: kompiler masih Rust, `gui` utuh/`webkit`/`webview2`/`layanan`/
bebarengan/server HTTP/media belum pindah. (JSON-tabel, tanggal, dan
Unicode pindah kemudian di v0.6.0 Tahap 3A; sistem/proses/media
pindah di v0.7.0 Tahap 3B; web/HTTP/TCP pindah di v0.8.0
Tahap 3C; layanan pindah di v0.9.0 Tahap 3D; GUI/WebKit/
WebView2 pindah di v0.10.0 Tahap 3E, sehingga Tahap 3 pustaka
selesai. Kompiler tetap Rust.)

**Deklarasi.** `njero "libc.so.6":` lalu
`fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"` (DT_NEEDED), atau
`njero dinamis "libsqlite3.so.0":` (dlopen ketika panggilan pertama,
RTLD_NOW|RTLD_LOCAL; gagal `dlerror` pesan Jawa keluar 101, bukan segfault).
Parameter terakhir `sisa: variadic` hanya simbol
`g_`/`gtk_`/`gdk_`/`glib_`, paling banyak tetap+8 argumen sisa. Paling banyak
12 parameter tetap. Nama FFI hanya terlihat modul pengumum; tabrakan ditolak.
Soname hanya basename aman memuat `.so` paling banyak 128 tanpa `/`/`..`;
simbol identifier paling banyak 256. Hansip menolak denylist kanonis satu daftar di
`kompiler/modul.jowo` (njero/njaba/aman njaba): format-string
printf/scanf termasuk `g_print`/`g_log*`/`wprintf`/`syslog`/`err`/`warn`,
`system`/`popen`/`fork`/`exec*`/`clone`/`posix_spawn*`/`g_spawn_*`/`syscall`/
`pthread_create`/`kill`/`raise`, `malloc`/`free` sekelasnya,
`memcpy`/`strcpy`, `mmap`/`mprotect` termasuk `mmap64`,
`dlopen`/`dlsym`/`dlvsym`/`dlmopen`/`g_module_*`/`sqlite3_exec`/
`sqlite3_load_extension`, `setenv`/`setuid` sekelasnya, setjmp/ucontext,
dan sejenisnya; nama dinormalisasi (awalan `__libc_`/`__GI_`/`_IO_`,
akhiran `_chk`/`64`, varian Windows A/W) sebelum dicocokkan.
Deklarasi `aman njaba` hanya untuk allowlist keluarga pustaka dikenal
(GTK/GLib/SQLite/OpenSSL/libc-libm jinak); simbol lain `bebaya njaba`.
Denylist itu pagar kecelakaan, bukan sandbox untuk njero/bebaya: kode C
yang dipanggil berjalan dengan hak proses yang sama.

**Tipe.** Parameter: `utuh`(i64), `utuh32`(i32), `utuh8`(i8),
`pecahan`(double), `pecahan32`(float), `bolean`(dikirim 0/1; nilai kembali `_Bool`
dibaca byte rendah saja — `gboolean` int32 bukan 0/1 dinyatakan
`utuh32` dan dibandingkan `!= 0`), `penunjuk` (void* buram tanpa
aritmetika), `&tulisan`/`&owah tulisan` (const char* sementara NUL; NUL di
tengah trap; C tidak boleh menyimpan sesudah panggilan; `&owah tulisan` salin
masuk saja, tulisan C ke buffer tidak terlihat Jowo),
`mbokmenawa<tulisan>` (NULL/Ana), `&dhaptar<utuh>`/`&owah dhaptar<utuh>`
(uint8_t* sementara elemen 0..255; perubahan C **tidak** disalin kembali),
`&owah penunjuk`/`utuh`/`utuh32`/`pecahan` (alamat tempat Jowo; `utuh32`
dinormalisasi sign-extend sesudah panggilan). Nilai kembali: `kosong`,
`utuh`, `utuh32`, `utuh8`, `pecahan`, `pecahan32`, `bolean`, `penunjuk`,
`tulisan_c` (const char* disalin; NULL/UTF-8 rusak trap; kepemilikan C tidak
dibebaskan Jowo), `mbokmenawa<tulisan>` (NULL=OraAna). Ditolak: struct by
value/nilai kembali, long double, closure langsung parameter FFI, heap umum,
`&owah bolean`; tipe tak bertanda `cacah*`/`utuh16` belum ada.

**Builtin.** `ffi_bukak_pustaka(&tulisan) -> asil<penunjuk,tulisan>`,
`ffi_tutup_pustaka`, `ffi_simbol_ana`, `ffi_galat_pungkasan`,
`ffi_batal_bali`, `ffi_bali_aktif`, `penunjuk_kosong`/`ana`/`saka_utuh`,
`utuh_saka_penunjuk`, `tulisan_c_saka_penunjuk`,
`dadi_utuh32`/`utuh8`/`pecahan32`, `utuh32`/`utuh8`/`pecahan32_dadi_*`.
`penunjuk_saka_utuh`/`utuh_saka_penunjuk` escape **dipercaya** (misalnya
SQLITE_TRANSIENT -1), bukan aman. Handle dlopen hanya untuk
`ffi_simbol_ana`/`ffi_tutup_pustaka`; panggilan typed lewat fungsi dinamis.
Menutup pustaka yang fungsi dinamisnya sudah ter-cache/callback aktif bisa
meninggalkan penunjuk basi — jangan dilakukan. `ffi_errno` belum ada.

**Callback.** `ffi_daftar_bali(cekelan)` menghasilkan (penunjuk trampolin,
penunjuk konteks); closure 0–2 parameter `penunjuk`, nilai kembali
`kosong`/`utuh32`/`bolean`. Konteks boleh di argumen C ke-1..ke-4
(trampolin meneruskan empat argumen pertama; cekelan menerima
`(0,0)`/`(arg1,konteks)`/`(arg1,arg2)`/`(arg1,arg2)` menurut posisi).
Konteks tombstone permanen tidak dibebaskan/dipakai lagi (bocor terbatas
per pendaftaran, anti use-after-free/ABA); `ffi_batal_bali` memvalidasi
daftar, sesudah batal callback tidak memanggil closure dan memberi
peringatan stderr sekali (konteks asing juga), `ffi_bali_aktif`
memeriksa. Tanpa destroy-notify khusus, thread asing belum aman, galat
runtime callback trap keluar 101 tidak unwind melewati C.

**ELF dinamis.** Ditulis sendiri tanpa rustc/cc/as/ld: PIE ET_DYN
basis 0, PT_PHDR, PT_INTERP (`/lib64/ld-linux-x86-64.so.2` x86_64;
`/lib/ld-linux-aarch64.so.1` aarch64), PT_LOAD RX, PT_LOAD RW yang
menjadi PT_GNU_RELRO penuh (rodata/dinamis/GOT hanya-baca sesudah
relokasi), PT_LOAD RW jembar, PT_DYNAMIC, PT_GNU_STACK non-exec,
DT_NEEDED, DT_RUNPATH `$ORIGIN`, DT_BIND_NOW + FLAGS BIND_NOW +
FLAGS_1 NOW, DT_HASH SysV, dynsym, rela GLOB_DAT ke GOT dan RELATIVE
penunjuk rodata (tanpa PLT), W^X, deterministik. Belum
PLT/`__libc_start_main`/DT_DEBUG; halaman 4K. Butuh glibc loader;
musl murni tidak menemukan interpreter. Program statis PIE ET_DYN
tanpa INTERP dengan stub relokasi mandiri yang menerapkan
relokasi RELATIVE lalu membuat rodata hanya-baca. PE memakai
ASLR/NX/CFG dengan load config, tabel target sah, dan
pemeriksaan panggilan tidak langsung.

**Runtime baru subset.** Unicode `aksara_*` (titik kode UTF-8 bukan grapheme;
sejak v0.6.0 kasus dan spasi Unicode penuh sama backend Rust, termasuk
ß->SS dan sigma akhir), tanggal/waktu (ISO8601, TZif `/etc/localtime` atau
TZ jalur mutlak; POSIX TZ/nama zona `Asia/Jakarta` belum), data/papan dan
JSON bertipe sejak v0.6.0, web/HTTP/TCP sejak v0.8.0 Tahap 3C:
fungsi `_web` 7, `_socket` 9, `_http` 49, `_situs` 13, `_css` 2
satu sumber di berkas `.jowo`, logika backend asli Jowo di
`pustaka/web/asli.jowo` (parser HTTP, rute `:param`, statis
anti-traversal, unggahan mengalir, log JSON, metrik, batas
per-IP, putaran server, cache CSS) dan `pustaka/web/ts_asli.jowo`
(`ts_` Node/Bun eksternal) di atas primitif `web_os_*` runtime
tertanam, tanpa `native/web.rs`/`native/dhasar.rs` pada jalur
asli; alamat hanya IPv4/localhost tanpa DNS/IPv6 (backend Rust
menerima hostname/IPv6), concurrency putaran peristiwa `poll`
satu ulir (pangolah yang memblokir menahan sambungan lain; beda
dari backend Rust satu ulir per sambungan, batas sambungan
1..512 bawaan 64 tetap), graceful SIGTERM/SIGINT hanya Linux
(Windows Ctrl+C mematikan proses), keep-alive/anti-slowloris/
galat 400/404/405/413/431/500/503/tolak `Content-Length` +
`Transfer-Encoding` dipertahankan, TLS tetap di `layanan`;
sistem/proses/media sejak v0.7.0 Tahap 3B: proses biasa dan latar
7 API tanpa shell (grup proses Linux/Job Object Windows, PATH,
cwd, stdin/stdout/stderr, `wates_detik` 1..3600 detik,
`wates_bita` 1024..16 MiB per aliran), jalur
mutlak/kanonik/padha, lingkungan aman, `isi_wadhah` maks 2.000,
dan media lewat ffmpeg/ffprobe eksternal tanpa shell; logikanya
Jowo pustaka di atas primitif OS kecil, tanpa
`native/proses.rs`/`native/media.rs` pada jalur backend asli. Allocator
size-class bins (kelas 48..1MiB, >1MiB exact free list), blok dipakai lagi
dinolkan, halaman arena RSS tidak kembali ke OS (tanpa munmap), siklus
refcount bocor tidak dangling.

**Bukti.** x86_64 SysV terbukti (register int/xmm, tumpukan, AL variadic,
rata 16); `uji/ffi_e2e.py` 21/21 dan regresi 7 suite (cli, hansip,
backend_asli, ffi, modul_ringkas, struktur_pustaka, njero; sebagian
webkit/mingw dilewati dengan alasan), contoh `uji/fixtures/contoh-lama/ffi_libc`, `ffi_sqlite`,
`ffi_gtk` (Xvfb), `runtime_asli` berjalan x86_64. Aarch64
`ffi_libc`/`ffi_sqlite` berjalan qemu-aarch64 sysroot glibc ARM; **belum** HP,
variadic/GTK aarch64 berbahaya (alokasi register sama dengan nama, audit
menyarankan variadic di tumpukan) — belum terbukti. HP/PC Windows belum
terbukti, termasuk HP v0.3.0 masih terbuka. Rincian `ABI-BACKEND-ASLI.md` dan
catatan rilis versi itu.

## 20. Front-end kompiler ditulis Jowo: `jowo-ngarep` (v0.11.0, Tahap 4A)

**Tempatnya.** Tahap 4A memulai Tahap 4 (kompiler ditulis Jowo
dan bootstrap identik) sesudah Tahap 3 pustaka selesai di
v0.10.0. Yang pindah hanya front-end: lexer, parser, pemuat
modul, diagnostik/Bosok, registry API `njero`, dan validasi FFI,
ditulis Jowo di `kompiler/ast.jowo` (146 baris),
`kompiler/diagnostik.jowo` (325), `kompiler/unicode.jowo` (185),
`kompiler/lexer.jowo` (406), `kompiler/parser.jowo` (1.911),
`kompiler/modul.jowo` (1.272), dan `kompiler/utama.jowo` (72),
total 4.317 baris. Hasilnya binari pendamping `jowo-ngarep`,
dikompile kompiler Jowo v0.10.0 dengan backend asli tanpa
`rustc` menjadi binari mandiri (Linux x86_64: 1.192.160 byte).
Sintaks (§1–§10) dan API publik (§11) tidak berubah; bagian ini
membakukan perilaku front-end Jowo itu, bukan sintaks baru.

**Cakupan.** Lexer: indentasi blok, identifier Unicode memakai
tabel rentang yang sama dengan rustc, literal beserta batasnya.
Parser: seluruh sintaks v0.10.0, termasuk `wangun`/`pamilih`/
`cocogake`, generik dan trait (`watak`/`nglakoni`), `cekelan`,
pola `asil`/`mbokmenawa`, serta fungsi `njero`/FFI (§19).
Pemuat modul: impor kutip, nama baku, modul lokal, `JOWO_DALAN`,
dan extension `njero` (§10), termasuk deteksi siklus, alias, dan
isi modul; batasnya kedalaman 128, 4.096 modul, 8 MiB per
berkas, 32 MiB total, dan UTF-8 yang sah. Diagnostik penolakan
diawali `Bosok! Kode mu bosok!` dengan tempat, sebab, dan cara
memperbaiki (§12), dan fungsi `njero` divalidasi di front-end
ini. Galat lingkungan (berkas hilang, argumen salah) bukan
"Bosok".

**Antarmuka.** `jowo-ngarep priksa <berkas.jowo>
[--ringkes|--ast|--token] [--siji-berkas]`, `jowo-ngarep
--help`, dan `jowo-ngarep --version` (melaporkan 0.11.0).
`priksa` membaca program beserta semua modul yang diimpor lalu
menampilkan ringkasan AST deterministik (bawaan/`--ringkes`),
pohon AST (`--ast`), atau daftar token (`--token`);
`--siji-berkas` hanya lex+parse satu berkas tanpa pemuat modul,
untuk memeriksa sintaks berkas pustaka. Kode metu: 0 kasil, 1
kode ditolak Bosok, 2 galat lingkungan/argumen. `jowo-ngarep`
tidak menghasilkan binari dan tidak menggantikan Hansip (§12a):
lulus `priksa` berarti lulus lexer/parser/pemuat modul, bukan
lulus pemeriksaan nama/tipe/pinjam dan bukan jaminan backend
mana pun mendukung programnya.

**Membangun dari source.** Dari akar source, memakai kompiler
lama v0.10.0 (`jowo` dan `pustaka/` satu versi bersama) backend
asli tanpa `rustc`: `jowo --backend=asli -o jowo-ngarep
kompiler/utama.jowo`. Varian target mengikuti pola `--target`
backend asli yang sudah ada (§18): `--target
aarch64-unknown-linux-gnu` untuk Linux ARM64 dan `--target
x86_64-pc-windows-gnu` untuk Windows x86_64 (hasil
`jowo-ngarep.exe`); di host Windows backend asli tanpa
`--target` memilih PE. Hasil target aarch64/Windows belum
terbukti dijalankan di HP ARM64 dan PC Windows.

**Bukti dan batas.** Terverifikasi awal di Linux x86_64 VM:
program halo, editor (6 modul, 6.323 simpul AST), impor `gui`,
dan berkas pustaka terbesar dengan `--siji-berkas`. Performa
awal di VM: `priksa` editor sekitar 0,9 detik dan berkas
pustaka terbesar sekitar 6,2 detik, jauh lebih lambat dari
Hansip Rust (editor sekitar 0,03 detik). Kompiler utama masih
Rust — typeck/Hansip (rencana 4B), backend asli ELF/PE ditulis
Jowo (rencana 4C), CLI/editor/alat dan bootstrap
stage1/stage2/stage3 identik (rencana 4D) belum pindah — jadi
belum self-hosting dan belum lepas Rust total; backend Rust
tetap bawaan/fitur penuh. Suite Tahap 4A lulus 453/453 dan paket
v0.11.0 tersedia; HP/PC Windows untuk v0.11.0 belum terbukti.
Rincian catatan rilis versi itu,
peta [RENCANA-LEPAS-RUST.md](RENCANA-LEPAS-RUST.md), bab belajar
[dokumentasi/kompiler-bootstrap.md](dokumentasi/kompiler-bootstrap.md).

## 21. Hansip/typeck kompiler ditulis Jowo: `jowo-ngarep priksa` penuh (v0.12.0, Tahap 4B)

**Tempatnya.** Tahap 4B melanjutkan Tahap 4A (§20): pemeriksa
kompiler pindah ke Jowo. Yang baru resolver nama/impor +
registry/validasi di `kompiler/jinising.jowo` (4.149 baris),
type checker di `kompiler/priksa.jowo` (4.391 baris), dan Hansip
ownership/pinjam + peling bocor di `kompiler/hansip.jowo`
(4.358 baris), total baru 12.898 baris; seluruh
`kompiler/*.jowo` kini 10 berkas, 17.242 baris (`ast` 146,
`diagnostik` 325, `lexer` 406, `modul` 1.272, `parser` 1.911,
`unicode` 185, `utama` 99, ditambah tiga berkas 4B). Binari
pendampingnya tetap `jowo-ngarep`, dikompile backend asli tanpa
`rustc` (Linux x86_64: 4.968.672 bita). Sintaks (§1–§10) dan API
publik (§11) tidak berubah; bagian ini membakukan perilaku
pemeriksa Jowo itu, bukan sintaks baru. Kompiler utama `jowo`
tetap Rust dan bawaan/jaring pengaman.

**Cakupan.** Scope/modul/alias/terusan,
fungsi/`wangun`/`pamilih`/`cara`/`watak`/`nglakoni`,
generik/trait/batas/jinising gandheng/dinamis,
`asil`/`mbokmenawa`/`?` (§7), `cekelan`, `dhaptar`/`peta`/
`gandhengan` (§8), literal/operator tanpa promosi liar (§3–§4),
panggilan/argumen/callback, akses/indeks, pola `cocogake`
tuntas, `ngenteni`/`bebarengan`, `njero`/FFI/registry extension
(§19), builtin/pustaka (§11), pinjam `&`/`&owah`/deref/
reborrow/two-phase, pindah/salinan/perangan, NLL, konflik
pinjam, pakai sesudah pindah, mutasi saat dipinjam, return
pinjam lokal (§9), dan peling bocor `nalika bener`.

**Antarmuka.** `jowo-ngarep priksa <berkas.jowo>
[--ringkes|--ast|--token] [--siji-berkas] [--sintaks]`,
`jowo-ngarep --help`, dan `jowo-ngarep --version` (melaporkan
`jowo-ngarep 0.12.0 — front-end + Hansip/typeck kompiler Jowo (Tahap 4B)`).
`priksa` bawaan kini pemeriksaan penuh — front-end +
resolver/typeck/Hansip Jowo — dan hanya menerima yang diterima
`jowo hansip` Rust (§12a), lalu menampilkan ringkasan AST
deterministik (bawaan/`--ringkes`), pohon AST (`--ast`), atau
daftar token (`--token`); mode keluaran tidak mematikan
pemeriksaan, dan dua mode keluaran sekaligus (mode weton
dobel) adalah galat argumen kode metu 2. `--sintaks` baru
untuk front-end saja (lexer/parser/modul, perilaku §20) tanpa
nama/jinising/memori; `--siji-berkas` fragmen sintaks saja,
lex+parse satu berkas tanpa pemuat modul dan tanpa pemeriksaan
semantik. Penolakan Bosok membawa kategori, lokasi, cuplikan,
`Sebabe:`, dan `Ndandani:` (§12); galat lingkungan/argumen kode
metu 2 dan tidak dibosokkan; kode metu 0 kasil, 1 ditolak
Bosok. Contoh: `iki x: utuh = "halo"` ditolak kategori jinising
dan `uji/fixtures/contoh-lama/galat-dua-mut.jowo` ditolak kategori memori oleh
`priksa` bawaan, keduanya diterima `--sintaks`. Lulus `priksa`
bawaan berarti diterima pemeriksa Jowo setara `jowo hansip`,
bukan jaminan backend mana pun mendukung programnya.

**Membangun dari source.** Dari akar source, memakai kompiler
yang sudah ada (`jowo` dan `pustaka/` satu versi bersama)
backend asli tanpa `rustc`: `jowo --backend=asli -o
jowo-ngarep kompiler/utama.jowo`. Varian target mengikuti pola
`--target` backend asli yang sudah ada (§18): `--target
aarch64-unknown-linux-gnu` untuk Linux ARM64 dan `--target
x86_64-pc-windows-gnu` untuk Windows x86_64 (hasil
`jowo-ngarep.exe`); di host Windows backend asli tanpa
`--target` memilih PE.

**Bukti dan batas.** Suite diferensial permanen
`uji/tahap4b_e2e.py` (1.659 baris, terdaftar `uji/kabeh.py`)
lulus 771/771 di VM, 1 dilewati opsional (kasir tidak ada di
repo): CLI, korpus 110 berkas `--siji-berkas`, 45 program utuh
(editor, hex editor, `kompiler/utama.jowo` sendiri, impor 8
modul utama + 8 nama lama + alias, contoh `galat-*` ditolak
sama), sintetis 218+4, fuzz deterministik wiji 20261220 360
kasus (oracle terima 65, tolak 295), benchmark. Enam beda
Tahap 4A tertutup: kategori jeneng/jinising/memori kini wajib
sama oracle. Pengukuran VM saat itu (median 3x): `priksa` editor 3,03
detik, `kompiler/utama.jowo` sendiri 47,69 detik
(memeriksa dirinya sendiri lulus; itu bukan bootstrap),
hex editor 3,28 detik, pengimpor `gui` 0,28 detik; fase
Hansip dioptimasi
dari >91 detik menjadi 5,1 detik untuk kompiler sendiri, sisa
waktu terutama front-end/registry/typeck. Bukti 4B baru VM:
Wine dan qemu-aarch64 tidak ada di VM saat ini (kandidat apt
kosong) sehingga verifikasi PE/Wine dan aarch64/qemu ekstraksi
bersih tidak bisa diulang seperti v0.11.0; HP ARM64,
dan PC Windows v0.12.0 belum terbukti, dan paket/skrip v0.11.0
jangan dipakai untuk v0.12.0. Sisa Rust: backend asli ELF/PE
ditulis Jowo (rencana 4C), codegen Rust, CLI/REPL/proyek/
`rapikake`/`peling`/ikon/editor/alat dan bootstrap
stage1/stage2/stage3 identik (rencana 4D) — jadi belum
self-hosting dan belum lepas Rust total; backend Rust lama (riwayat ≤v0.33.0) dulu
bawaan/fitur penuh. Rincian
catatan rilis versi itu, peta
[RENCANA-LEPAS-RUST.md](RENCANA-LEPAS-RUST.md), bab belajar
[dokumentasi/kompiler-bootstrap.md](dokumentasi/kompiler-bootstrap.md).

## 22. Backend asli ELF/PE kompiler ditulis Jowo: `jowo-ngarep kompile` (v0.13.0, Tahap 4C)

**Tempatnya.** Tahap 4C melanjutkan Tahap 4A (§20) dan 4B
(§21): backend asli pindah ke Jowo. Yang baru
`kompiler/backend.jowo` (7.525 baris: penurunan AST+jinising
tervalidasi ke IR tumpukan, monomorfisasi generik, runtime,
extension registry, logika pustaka Tahap 3), `kompiler/mesin.jowo`
(2.186 baris: emitter x86_64/aarch64 dan penulis ELF64/PE32+
sendiri), `kompiler/ir.jowo` (91 baris), dan
`kompiler/runtime.jowo` (71 baris, sumber runtime tertanam);
baru 9.979 baris, seluruh `kompiler/*.jowo` kini 14 berkas,
27.243 baris. Binari pendampingnya tetap `jowo-ngarep` (Linux
x86_64: 7.397.600 bita hasil bootstrap gen2). Sintaks (§1–§10)
dan API publik (§11) tidak berubah. Kompiler utama `jowo`
tetap Rust dan bawaan/jaring pengaman fitur penuh.

**Cakupan.** Sama dengan backend asli Rust (§18–§19): ELF64
Linux x86_64/aarch64 statis W^X dan dinamis
`PT_INTERP`/`DT_NEEDED`/GOT/dlopen, PE32+ Windows x86_64
import/IAT/reloc/rsrc ikon+manifest/pdata/xdata/ASLR/NX/W^X,
deterministik, subsystem console/GUI; semua tipe inti,
refcount/COW/allocator, trap overflow/bagi nol/indeks/kunci,
panggilan internal/C/FFI/callback, generik monomorf, modul,
builtin/runtime, dan logika pustaka Tahap 3A–3E sesuai
platform. Tanpa rustc/cc/as/ld/linker eksternal saat
`jowo-ngarep` mengompile. Fitur/target yang belum didukung
ditolak jelas kode metu 2 tanpa binari setengah jadi.

**Antarmuka.** `jowo-ngarep kompile <berkas.jowo> [-o <metu>]
[--target linux-x86_64|linux-aarch64|windows-x86_64]
[--ikon <ikon.png>]` menjalankan pemeriksaan penuh §21 dulu
lalu backend Jowo; tanpa `-o` nama berkas tanpa `.jowo`
dipakai (ditambah `.exe` untuk Windows). `priksa`,
`--sintaks`, `--ringkes`, `--ast`, `--token`, `--siji-berkas`
tetap seperti §21. `--version` melaporkan
`jowo-ngarep 0.13.0 — kompiler Jowo ditulis Jowo: front-end + Hansip/typeck + backend ELF/PE (Tahap 4C)`.
Kode metu 0 kasil, 1 ditolak Bosok, 2 galat
lingkungan/argumen/target/fitur backend. Debug backend
ter-gate env, mati secara bawaan: `JOWO_DEBUG_IR`,
`JOWO_DEBUG_TUGAS`, `JOWO_DEBUG_EXPR`, `JOWO_DEBUG_VAR`,
`JOWO_DEBUG_RUNTIME`, `JOWO_DEBUG_ALAMAT`.

**Bootstrap.** Terbukti di VM Linux x86_64: `jowo-ngarep`
gen1 (hasil backend asli Rust) mengompile
`kompiler/utama.jowo` menjadi gen2, gen2 mengompile source
yang sama menjadi gen3, dan gen2=gen3 byte-identik (titik
tetap). Ini bootstrap `jowo-ngarep` Linux x86_64 saja, bukan
bootstrap aarch64/Windows/HP dan bukan lepas Rust total:
kompiler utama/CLI/codegen Rust masih Rust sampai Tahap 4D.

**Bukti dan batas.** Suite diferensial permanen
`uji/tahap4c_e2e.py` (terdaftar `uji/kabeh.py`) membandingkan
perilaku lawan backend asli Rust (stdout/stderr/kode/berkas,
struktur ELF/PE, determinisme, W^X/ASLR/NX, PATH jebakan
toolchain, qemu aarch64 dan Wine PE bila alat ada, bootstrap
gen2=gen3). Kompiler Jowo jauh lebih lambat dari Rust
(kompile halo sekitar 2 detik lawan di bawah 0,1; kompile
kompiler sendiri 216–295 detik lawan sekitar 2,5). HP ARM64,
PC Windows v0.13.0 belum terbukti; paket/skrip
v0.12.0 jangan dipakai untuk v0.13.0. Sisa Rust: codegen Rust,
CLI/REPL/proyek/`rapikake`/`peling`/ikon/editor/alat, dan
bootstrap platform lain (rencana 4D). Rincian
catatan rilis versi itu, peta
[RENCANA-LEPAS-RUST.md](RENCANA-LEPAS-RUST.md), bab belajar
[dokumentasi/kompiler-bootstrap.md](dokumentasi/kompiler-bootstrap.md).
