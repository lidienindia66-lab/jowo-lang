# Rencana stabilisasi Jowo

> **Arsip historis.** Dokumen kerja masa itu; isinya
> catatan perencanaan/pengukuran pada versinya, bukan
> petunjuk untuk Jowo sekarang. Keadaan sekarang ada di
> README.md dan dokumentasi/.

> Penjelasan dokumen ini memakai bahasa Indonesia. Sintaks, kata
> kunci, nama API, pesan Hansip, dan slogan Jowo tetap seperti
> aslinya.

## Ringkasan untuk pemula

Dokumen ini adalah rencana yang dibuat 16 Desember 2026, sesudah
Wojo v0.1.2, lalu diperbarui 17 Desember 2026 untuk rename final
Wojo menjadi Jowo (*Jowo, ditempa kaya wojo*) dan rilis v0.2.0.
Inti rencananya sederhana: **bekukan fitur besar dulu** sampai Jowo
terbukti enak dipakai di HP pemiliknya, pesan galatnya bisa
dipahami, dan program lama tidak mudah pecah. Enam tahapnya adalah
membuktikan di HP sungguhan, merapikan Hansip/pesan galat,
mengunci kompatibilitas/API, memudahkan pasang dan belajar, memakai
Jowo untuk pekerjaan nyata, lalu menjaga performa dan keamanan.

Yang wajib dibedakan saat membaca dokumen ini di zaman v0.5.2:

- Ini **rencana dan catatan keputusan historis**, bukan laporan
  status terkini. Nomor v0.2.0 dipakai untuk rename atas keputusan
  pemilik, **bukan** bukti gerbang stabilisasi rencana ini lulus.
- Sesudah rencana ini, pemilik beberapa kali memilih arah besar
  lain (pengecualian WebView2 dan Win32 editor dicatat di bawah;
  backend asli/lepas Rust bertahap dicatat di
  [RENCANA-LEPAS-RUST.md](RENCANA-LEPAS-RUST.md) sampai v0.5.2).
  Pilihan itu tidak membuat gerbang stabilisasi di dokumen ini
  otomatis lulus.
- Sampai v0.5.2: backend asli baru subset (fitur penuh tetap
  backend Rust, kompiler sendiri masih Rust), `layanan` belum
  didukung di Windows/backend asli, FFI bukan sandbox, dan bukti
  backend asli/PE baru VM/qemu/Wine — HP dan PC
  sungguhan belum dilaporkan. Status rilis terkini ada di
  catatan rilis versi itu, bukan di rencana
  ini.
- Skrip pasang lama hanya untuk versinya sendiri. Untuk v0.5.2
  pakai `pasang-jowo-0.5.2.sh` (hanya v0.5.2); skrip Wojo/Jawascript
  dan skrip versi lain jangan dipakai untuk v0.5.2.

## Daftar isi

- [Perintah yang disebut dalam rencana ini](#perintah-yang-disebut-dalam-rencana-ini)
- [Aturan selama stabilisasi](#aturan-selama-stabilisasi)
- [Tahap 1 — Buktikan di HP sungguhan](#tahap-1--buktikan-di-hp-sungguhan)
- [Tahap 2 — Hansip dan pesan galat](#tahap-2--hansip-dan-pesan-galat)
- [Tahap 3 — Kompatibilitas dan inventaris API](#tahap-3--kompatibilitas-dan-inventaris-api)
- [Tahap 4 — Pasang dan belajar tanpa tersesat](#tahap-4--pasang-dan-belajar-tanpa-tersesat)
- [Tahap 5 — Pakai sungguhan](#tahap-5--pakai-sungguhan)
- [Tahap 6 — Performa dan keamanan yang dijaga](#tahap-6--performa-dan-keamanan-yang-dijaga)
- [Status platform](#status-platform)
- [Gerbang stabilisasi (semula disebut gerbang v0.2.0)](#gerbang-stabilisasi-semula-disebut-gerbang-v020)
- [Urutan kerja yang disarankan](#urutan-kerja-yang-disarankan)
- [Pengecualian pemilik: WebView2 v0.1.4 (16 Desember 2026 malam)](#pengecualian-pemilik-webview2-v014-16-desember-2026-malam)
- [Pengecualian pemilik: Win32 editor v0.1.5 (16 Desember 2026 malam)](#pengecualian-pemilik-win32-editor-v015-16-desember-2026-malam)
- [Pengecualian pemilik: rename Jowo v0.2.0 (17 Desember 2026)](#pengecualian-pemilik-rename-jowo-v020-17-desember-2026)

## Perintah yang disebut dalam rencana ini

Dijelaskan satu per satu:

### `bash pasang-wojo-0.1.2.sh`

- **Tujuan:** memasang Wojo v0.1.2 pada saat rencana ini dibuat
  (Tahap 1).
- **Hasil:** Wojo v0.1.2 terpasang untuk diuji di HP.
- **Batas/kesalahan umum:** skrip historis, hanya untuk v0.1.2.
  Jangan dipakai untuk Jowo v0.5.2; tiap versi memakai skrip/paket
  versinya sendiri (v0.5.2: `pasang-jowo-0.5.2.sh`).

### `jowo --version`

- **Tujuan:** memastikan kompiler yang terpasang versinya benar.
- **Hasil:** nomor versi tercetak, misalnya `0.5.2` untuk paket
  v0.5.2.
- **Batas/kesalahan umum:** versi kompiler harus sama dengan folder
  `pustaka/` di sampingnya; jangan mencampur binari dan `pustaka/`
  antarversi.

### `jowo hansip`

- **Tujuan:** memeriksa proyek/kode tanpa membuat binari dan tanpa
  `rustc`.
- **Contoh:** `jowo hansip berkas.jowo`
- **Hasil:** lulus, atau penolakan diawali `Bosok! Kode mu bosok!`
  dengan sebab dan cara memperbaikinya.
- **Batas/kesalahan umum:** galat lingkungan (misalnya prasyarat
  hilang) tidak dibosokkan; lulus Hansip juga bukan bukti fitur
  lulus backend asli subset.

### Kompile dan jalankan program CLI

- **Tujuan:** membuktikan rantai lengkap dari `.jowo` sampai binari
  ARM64 di HP (Tahap 1).
- **Contoh:** `jowo halo.jowo -o halo` lalu `./halo`; untuk subset
  tanpa `rustc` tambahkan `--backend=asli` (lihat
  [ABI-BACKEND-ASLI.md](ABI-BACKEND-ASLI.md)).
- **Hasil:** binari yang jalan dan mencetak keluaran program.
- **Batas/kesalahan umum:** backend Rust bawaan butuh `rustc`;
  backend asli hanya subset dan menolak fitur belum pindah dengan
  jelas.

Jowo sudah bahasa pemrograman sungguhan: kompiler, Hansip, modul
`web`, `gui`, `data`, `sistem`, `media`, `layanan`, dan `webkit`
(sejak v0.1.4 ditambah `webview2` eksperimental, lihat catatan di
bawah),
editor, hex editor, Linux, dan Win32 sebagian. Masalah utamanya
sekarang bukan kurang fitur. Fiturnya tumbuh lebih cepat daripada
bukti perangkat, kemudahan pasang, dan janji kompatibilitasnya.

Rencana ini membekukan fitur besar sampai Jowo terbukti enak dipakai
di HP pemiliknya, galatnya bisa dipahami, dan program lama tidak
mudah pecah.

## Aturan selama stabilisasi

1. Tidak ada modul besar, sintaks besar, atau target baru.
2. Perbaikan bug, keamanan, kehilangan data, pemasangan, pesan galat,
   performa yang terbukti lambat, dokumentasi, dan uji tetap boleh.
3. Setiap bug nyata harus menjadi uji regresi sebelum rilis berikutnya.
4. Bukti VM, qemu, Wine, HP, PC, dan internet selalu dilabeli terpisah.
5. Bahasa Jawa dan arah Jowo diputuskan pemilik bahasa. Istilah modern
   boleh dipinjam bila lebih jelas.
6. Jowo tidak harus menjadi 100% Rust dan tidak harus self-hosting
   untuk menjadi bahasa yang bagus.

Yang ditunda sampai gerbang stabil lulus: epoll/HTTP2, registry paket,
LSP, debugger, WebView2 (pengecualian pemilik 16 Des malam, di bawah), mode jendela framework web, makro, lifetime
bernama, backend sendiri, dan penambahan API GUI besar.

## Tahap 1 — Buktikan di HP sungguhan

Status 16 Desember 2026 malam: pemilik Jowo mengonfirmasi v0.1.2 di
HP lancar sekali tanpa kendala, termasuk editor dan kompilenya. Uji
fitur rinci di bawah tetap berguna sebagai catatan, tetapi bukan lagi
pertanyaan apakah Jowo jalan di HP.

Tujuan: v0.1.2 atau perbaikan kecilnya benar-benar jalan di Redmi A5,
bukan hanya qemu.

Pekerjaan:

- Pasang dengan satu perintah `bash pasang-wojo-0.1.2.sh` (skrip historis Wojo v0.1.2; untuk Jowo v0.2.0 pakai skrip/paket v0.2.0-nya sendiri, skrip Wojo/Jawascript lama jangan dipakai).
- Jalankan skrip uji HP yang sudah ada di dalam paket.
- Uji `jowo --version`, `jowo hansip`, kode Bosok, kompile dan jalankan
  program CLI sampai binari ARM64.
- Uji editor: buka proyek, banyak tab, ubah kode, Hansip, Kompile,
  Jalankan, galat melompat ke baris yang benar.
- Uji GUI GTK kecil, hex editor pada salinan berkas, server web lokal,
  dan SQLite pada database salinan.
- Catat versi Debian/Ubuntu, rustc, GTK, RAM, waktu kompile, dan teks
  galat persis bila gagal.
- Perbaiki hanya bug yang ditemukan. Data kasir asli tidak disentuh
  untuk pengujian.

Lulus bila:

- Pemasangan dan uji HP memberi hasil jelas tanpa placeholder atau
  perintah yang harus ditebak.
- CLI, Hansip, editor, GUI kecil, web lokal, dan SQLite terbukti di HP.
- Semua kegagalan punya sebab, perbaikan, atau batas tertulis.

## Tahap 2 — Hansip dan pesan galat

Tujuan: pengguna hampir tidak perlu membaca galat Rust.

Pekerjaan:

- Hansip menolak API yang tidak didukung target saat kompile. Khususnya
  68 API GUI Windows yang belum jalan saat rencana ini ditulis
  (35 sejak v0.1.5) tidak boleh baru gagal saat
  program berjalan.
- Buat korpus program salah: sintaks, impor, nama, tipe, pinjam,
  callback, modul, target Windows, dan pustaka hilang.
- Setiap galat kode pengguna memakai Bosok, berkas, baris, sebab, dan
  cara memperbaikinya. Galat lingkungan tetap tidak dibosokkan.
- Ukur galat yang masih bocor ke rustc. Kasus yang umum dipindah ke
  Hansip; kasus langka tetap menampilkan detail rustc dengan penjelasan
  bahwa itu mungkin bug Jowo.
- Bekukan contoh pesan galat penting sebagai uji snapshot, tanpa
  mengunci setiap kata yang tidak penting.

Lulus bila:

- API target yang belum didukung ditolak sebelum rustc.
- Korpus galat umum tidak menghasilkan crash kompiler atau pesan Rust
  mentah tanpa penjelasan Jowo.
- Editor dan CLI memberi galat yang sama.

## Tahap 3 — Kompatibilitas dan inventaris API

Tujuan: program Wojo v0.1.2 (dan penerusnya sampai Jowo v0.2.0) tidak pecah diam-diam.

Pekerjaan:

- Bekukan kumpulan program kompatibilitas: CLI, modul, GUI, web, data,
  SQLite, byte mentah, editor, dan contoh utama.
- Jalankan kumpulan itu pada setiap rilis.
- Tandai API sebagai **stabil**, **eksperimental**, atau **deprecated**.
  Shim lama tidak diajarkan kepada pengguna baru.
- Tulis aturan versi: perubahan yang memecah program stabil butuh
  alasan, alat migrasi bila bisa, dan catatan rilis yang jelas.
- Jangan mengubah sintaks atau nama hanya karena terasa lebih rapi.
- Catat API lama yang masih mengembalikan `""`, `0`, atau `salah`.
  Pengganti `asil` dibuat bertahap tanpa memecah API lama sekaligus.

Lulus bila:

- Ada daftar API stabil yang bisa dibaca manusia.
- Program kompatibilitas v0.1.2 tetap lulus.
- Perubahan pemecah tidak bisa masuk tanpa catatan dan keputusan sadar.

## Tahap 4 — Pasang dan belajar tanpa tersesat

Tujuan: orang baru bisa membuat program pertama tanpa membaca README
3.566 baris.

Pekerjaan:

- Tambahkan pemeriksaan lingkungan yang jelas, misalnya perintah
  diagnosis Jowo: versi, arsitektur, rustc, gcc, GTK, WebKit, ffmpeg,
  folder pustaka, dan apa yang kurang.
- Pesan prasyarat menyebut akibatnya. Contoh: tanpa rustc Hansip dan
  editor bisa dibuka, tetapi Kompile belum bisa.
- Buat tutorial pendek berbahasa Indonesia:
  1. pasang;
  2. halo;
  3. variabel, deklarasi, dan Hansip;
  4. modul dan proyek;
  5. GUI pertama;
  6. web pertama;
  7. kompile binari.
- Semua perintah tutorial diuji dari paket bersih dan siap salin-tempel.
- README tetap referensi lengkap, bukan pintu pertama.
- Putuskan sesudah itu apakah paket portable dengan rustc terbundel
  layak dibuat. Itu keputusan ukuran dan perawatan, bukan janji awal.

Lulus bila:

- Tutorial bisa diikuti dari paket rilis tanpa membuka source.
- Diagnosis membedakan kompiler rusak dari prasyarat yang belum ada.
- Tidak ada placeholder dalam perintah untuk HP.

## Tahap 5 — Pakai sungguhan

Tujuan: Jowo diuji oleh pekerjaan nyata, bukan hanya contoh.

Pekerjaan:

- Migrasikan salinan Kasir ke `.jowo` tanpa menyentuh data asli.
- Kompile dan uji kasir di HP: barang, transaksi, stok, laporan,
  cadangan, dan buka ulang sesudah program ditutup.
- Pakai editor Jowo untuk mengubah program Jowo sendiri.
- Catat setiap gesekan: galat membingungkan, kompile lambat, UI sempit,
  API hilang, atau dokumentasi tidak ketemu.
- Perbaiki gesekan yang berulang sebelum menambah fitur.

Lulus bila:

- Kasir `.jowo` dan editor dipakai dalam beberapa sesi nyata di HP.
- Tidak ada kehilangan atau kerusakan data.
- Bug penting dari pemakaian nyata sudah menjadi uji regresi.

## Tahap 6 — Performa dan keamanan yang dijaga

Tujuan: bug seperti `css_gaya` tidak terulang diam-diam.

Pekerjaan:

- Simpan benchmark kecil yang bisa diulang untuk kompile, tulisan,
  HTML/CSS, JSON, SQLite, server lokal, dan ukuran binari.
- Uji tulisan besar untuk menemukan penyalinan kuadratik.
- Catat anggaran wajar, bukan angka iklan. Mesin uji selalu disebut.
- Fuzz kompiler tetap jalan; tambahkan fuzz masukan HTTP, JSON, CSV,
  dan byte mentah secara bertahap.
- Periksa ulang batas server: 512 sambungan, satu thread per sambungan,
  satu proses, HTTP lokal atau belakang proxy tepercaya.
- Jangan mengklaim produksi internet besar sebelum ada soak lama,
  server sungguhan, dan audit independen.

Lulus bila:

- Regresi performa besar terlihat sebelum rilis.
- Benchmark membandingkan program dan isi respons yang sama.
- Batas keamanan di [PRODUKSI.md](PRODUKSI.md) tetap jujur.

## Status platform

- **Linux ARM64 di HP:** target utama stabilisasi.
- **Linux x86_64:** didukung dan diuji VM; PC sungguhan tetap dilabeli
  bila belum ada.
- **Windows AMD64:** eksperimental sampai ada PC Windows sungguhan.
  Wine dan cross-compile bukan bukti PC. GUI 121/156 sejak v0.1.5
  (editor yang sama di Wine; 35 sisa gagal jelas), SQLite/HTTPS
  belum ada, WebKitGTK Linux saja; `webview2` v0.1.4 eksperimental
  (mock/Wine tanpa Runtime, belum situs tampil). Windows di HP
  pemilik baru terbukti menjalankan kode Rust terkompile, bukan
  GUI/IDE Jowo.
- **Wayland:** belum diklaim sampai diuji.
- **Android native/APK:** bukan target rencana ini. Linux ARM64 di HP
  adalah jalurnya sekarang.

Pemilik Jowo belum punya PC, jadi stabilisasi tidak boleh tersandera
uji Windows. Windows cukup dijaga tidak regresi dan dilabeli jujur.

## Gerbang stabilisasi (semula disebut gerbang v0.2.0)

Nomor v0.2.0 sudah dipakai 17 Desember 2026 untuk rename final Wojo
menjadi Jowo atas keputusan pemilik. Itu keputusan penamaan, bukan
kelulusan gerbang ini: tahap 1–6 di atas tetap belum selesai
(HP v0.2.0 belum terbukti, Hansip target per-API belum, tutorial/
diagnosis belum, kasir `.jowo` belum), dan tidak ada butir di bawah
yang boleh dianggap lulus hanya karena rilisnya bernama v0.2.0.
Gerbang stabilisasi lulus bila semua ini benar:

- v0.1.2 atau penerusnya terbukti di HP sungguhan.
- Hansip menolak API target yang belum didukung saat kompile.
- Kumpulan kompatibilitas dan daftar API stabil ada.
- Tutorial pendek dan diagnosis lingkungan teruji dari paket bersih.
- Kasir `.jowo` atau aplikasi nyata lain dipakai di HP tanpa kerusakan
  data.
- Benchmark dan uji keamanan dasar menjadi bagian rilis.
- Paket `.deb` dan source terpisah, skrip lama diperingatkan, dan
  ekstraksi bersih diverifikasi.

Sesudah gerbang itu, pemilik bahasa memilih satu arah besar berikutnya:
epoll, LSP, Windows, paket portable, atau yang lain. Satu arah besar
pada satu waktu.

## Urutan kerja yang disarankan

1. Uji HP v0.1.2 dan perbaiki bugnya.
2. Hansip target dan korpus galat.
3. Kompatibilitas dan inventaris API.
4. Diagnosis lingkungan dan tutorial.
5. Kasir `.jowo` di HP.
6. Benchmark/keamanan rilis.
7. Nilai gerbang stabilisasi (bukan nomor versi; v0.2.0 sudah dipakai rename).

## Pengecualian pemilik: WebView2 v0.1.4 (16 Desember 2026 malam)

WebView2 semula ditunda sampai gerbang stabil lulus. Pada 16
Desember 2026 malam pemilik bahasa sendiri memintanya — sesudah
menemukan contoh browser GTK/WebKitGTK ikut zip Windows — beserta
perapian paket Windows dan arsitektur pustaka yang jujur. Itu
keputusan pemilik, dicatat apa adanya: **gerbang stabilisasi TIDAK
dianggap lulus karenanya**, dan tahap 1–6 di atas tetap belum
selesai (v0.1.3/v0.1.4 belum di HP, Hansip target per-API belum,
tutorial/diagnosis belum, kasir `.jowo` belum). Status `webview2`
eksperimental: cross-compile + Wine tanpa Runtime + mock COM, belum
PC Windows/Runtime sungguhan dan belum situs tampil; pemilik belum
punya PC. Arah besar lain tetap ditunda sampai pemilik memilih.

## Pengecualian pemilik: Win32 editor v0.1.5 (16 Desember 2026 malam)

Penambahan API GUI besar semula ditunda sampai gerbang stabil lulus.
Pada 16 Desember 2026 malam pemilik bahasa sendiri memilih
melengkapi Win32 supaya editor Jowo yang sama bisa jalan, bukan IDE
Windows ringan terpisah, dengan bukti Wine dibedakan dari
PC dan kompile tetap butuh rustc. Itu keputusan pemilik,
dicatat apa adanya: **gerbang stabilisasi TIDAK dianggap lulus
karenanya**, dan tahap 1–6 di atas tetap belum selesai
(v0.1.3/v0.1.4/v0.1.5 belum di HP, Hansip target per-API belum,
tutorial/diagnosis belum, kasir `.jowo` belum). Hasilnya GUI Win32
121/156, empat API jalur, Job Object, dan editor yang sama di Wine —
bukan PC Windows,  bukan WebView2 sungguhan; pemilik
hanya punya HP Redmi A5. Arah besar lain tetap ditunda sampai pemilik
memilih.

## Pengecualian pemilik: rename Jowo v0.2.0 (17 Desember 2026)

Pemilik bahasa memutuskan nama final **Jowo** menggantikan Wojo,
dengan slogan *Jowo, ditempa kaya wojo*, dan memakai nomor v0.2.0
untuk rilis rename itu. Sejarah tidak ditulis ulang: Jawascript
sampai v0.25.0, Wojo v0.1.0–v0.1.5, Jowo mulai v0.2.0. Sintaks/modul/
API selain nama dan kompatibilitas terlabel tidak berubah dari Wojo
v0.1.5 (GUI Linux 156, Win32 121/156 dan 35 gagal jelas, `webview2`
eksperimental belum terbukti situs/PC, kompile `.jowo` baru
masih butuh `rustc`, `pustaka/` satu versi di samping binari, HP
v0.2.0 belum terbukti), dan Jowo v0.2.0 **belum lepas Rust** — jalan
bertahapnya `RENCANA-LEPAS-RUST.md`, yang juga bukan bukti gerbang
stabilisasi lulus. Dicatat apa adanya: **gerbang stabilisasi TIDAK
dianggap lulus karena rename/nomor v0.2.0 ini**, dan tahap 1–6 tetap
pekerjaan yang belum selesai. Rincian rilis dan kompatibilitasnya di
catatan rilis versi itu.
