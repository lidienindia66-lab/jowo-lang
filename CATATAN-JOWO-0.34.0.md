# Catatan Jowo v0.34.0 — lepas Rust 100%

> **Arsip historis rilis ini.** Angka dan sebutan di
> dalamnya catatan masa itu, bukan petunjuk atau klaim
> untuk Jowo sekarang. Keadaan sekarang ada di README.md.

> Jangan mencampur berkas v0.34.0 dengan paket/skrip
> v0.33.0: binari, `pustaka/`, `aset/`, dan skrip wajib
> satu versi.

## Ringkasan

v0.34.0 adalah rilis **lepas Rust 100%** untuk jalur
pengguna: paket, source, dan build pengguna tidak lagi
memuat atau membutuhkan Rust, `rustc`, Cargo,
`jowo-rust`, maupun `--backend=rust` yang aktif. Backend
asli Jowo adalah satu-satunya jalur kompile, untuk tiga
target: Linux x86_64, Linux aarch64, dan Windows x86_64
PE.

Yang berubah pada rilis ini adalah penghapusan jalur
Rust dan penyamaan/penghapusan berlabel fitur yang
sebelumnya hanya jalan lewat jalur itu. **Tidak ada kata
kunci yang diganti** pada rilis ini, dan **Laras tetap
hanya framework** di atas inti Jowo; runtime async dan
perbaikan umum tetap milik inti Jowo. Perbaikan temuan
sedang/rendah B-01..B-08 dan C-01..C-05 dari audit
v0.32.0 **tidak dicampur** ke rilis ini dan belum
diperbaiki (lihat §Sisa temuan).

Definisi "lepas Rust 100%" di sini persis: tidak ada
Rust/rustc/Cargo/`jowo-rust`/`--backend=rust` aktif di
paket, source, maupun build pengguna. Flag lama tetap
dikenali hanya untuk memberi galat migrasi yang jelas.
Rust lama hanya tinggal sebagai arsip oracle terpisah di
luar paket (lihat §Arsip oracle), bukan paket dan bukan
prasyarat. Pustaka sistem yang memang dipakai Jowo
(GTK3/WebKitGTK, OpenSSL, SQLite, Argon2, libpq,
BCrypt/Schannel, WebView2Loader) bukan Rust dan tetap
dipakai apa adanya; blok deklarasi `njero` di
`pustaka/` juga bukan Rust dan tetap dipertahankan.

## Paket rilis v0.34.0

Format paket mengikuti keputusan pengguna yang sama
seperti v0.32.0/v0.33.0: Linux `.deb` per arsitektur,
Windows/source/source IDE/contoh `.tar.gz`
sungguhan, skrip pasang/uji/bootstrap, dan berkas
SHA-256. Tanpa hex editor, tanpa state db/log/cache.

- `jowo-0.34.0-aarch64.deb` — paket Linux aarch64 (HP)
- `jowo-0.34.0-amd64.deb` — paket Linux x86_64
- `jowo-windows-amd64-v0.34.0.tar.gz` — paket Windows x86_64
- `jowo-0.34.0-source.tar.gz` — source Jowo (nol `.rs`)
- `ide-jowo-source-v0.34.0.tar.gz` — source IDE terpisah
- `contoh-jowo-v0.34.0.tar.gz` — contoh Jowo
- `pasang-jowo-0.34.0.sh` — skrip pasang HP
- `uji-jowo-0.34.0.sh` — skrip uji HP
- `bootstrap-jowo-0.34.0.sh` — skrip bootstrap HP
- `jowo-0.34.0-SHA256SUMS.txt` — ukuran dan hash SHA-256 paket

Ukuran dan hash SHA-256 persis tiap berkas rilis ada di
`jowo-0.34.0-SHA256SUMS.txt`. Catatan ini sengaja hanya
menyebut nama berkas paket, bukan ukuran/hashnya, supaya
tidak ada lingkaran: catatan ini ikut di dalam paket
source, jadi hash paket source tidak bisa ditulis di
dalam isinya sendiri.
Isi paket pengguna: binari `jowo`, `jowo-ngarep`, dan
editor (`jowo-editor`) untuk platformnya, `pustaka/`
dan `aset/` satu versi di samping binari, contoh, dan
dokumentasi. **Tidak ada** `jowo-rust`/`jowo-rust.exe`
di paket mana pun, dan metadata `.deb` tidak lagi
menyarankan `rustc`.

Source `jowo-0.34.0-source.tar.gz` memuat source Jowo:
`kompiler/*.jowo` (termasuk `kompiler/ekspansi.jowo`
dan `kompiler/registry_builtin.jowo`),
`registry/builtin.tsv`, `pustaka/`, `ide-jowo/`,
contoh, dokumentasi, dan suite uji tanpa Rust.
Kewajiban lama bahwa source wajib memuat
`src/ekspansi.rs` dan `src/manifest.rs` **gugur**:
source v0.34.0 justru wajib **nol berkas `.rs`** —
tidak ada `src/*.rs`, tidak ada `native/*.rs`, tidak
ada `Cargo.toml`, `Cargo.lock`, maupun `build.rs`.
Source IDE tetap terpisah
(`ide-jowo-source-v0.34.0.tar.gz`) agar bisa dikompile
sendiri dengan `jowo` v0.34.0.

## Yang dihapus

- **Binari pendamping `jowo-rust`** (Linux x86_64,
  Linux aarch64, Windows `jowo-rust.exe`) dihapus dari
  semua paket, termasuk wrapper `usr/bin/jowo-rust` di
  `.deb` dan symlink pemasangan. Tidak ada lagi proses
  delegasi ke binari lain.
- **`--backend=rust`, `--backend rust`, dan `--rust`**
  tidak lagi mengompile atau menampilkan kode Rust.
  Ketiganya menjadi **galat migrasi** yang jelas: galat
  argumen (bukan Bosok), kode keluar bukan 0, tidak ada
  binari hasil yang setengah jadi, dan kompiler tidak
  mencari `jowo-rust`. Pesannya menyebut backend asli
  sebagai satu-satunya jalur dan mengarahkan ke catatan
  migrasi ini.
- **`backend = rust` di `jowo.proyek`** menjadi galat
  migrasi yang menyebut berkas (dan baris) proyeknya
  serta menyuruh mengganti menjadi `backend = asli`
  atau menghapus kunci `backend` itu.
- **`--backend=asli` dan `backend = asli` tetap
  diterima** sebagai penegasan jalur satu-satunya,
  supaya IDE dan skrip pengguna yang sudah memakainya
  tidak rusak. Tanpa flag apa pun, backend asli memang
  sudah menjadi bawaan.
- **Sakubeng `JOWO_RUST_BIN` tidak dibaca lagi** dan
  diabaikan; menghapusnya dari lingkungan tidak mengubah
  apa pun.
- **Source Rust oracle keluar dari source pengguna**:
  `src/*.rs` (termasuk `src/ekspansi.rs`,
  `src/manifest.rs`, `src/registry_builtin.rs`),
  `native/*.rs`, `Cargo.toml`, `Cargo.lock`, dan
  `build.rs` tidak ikut paket source v0.34.0. Aturan
  paket lama "source wajib memuat `src/ekspansi.rs` +
  `src/manifest.rs`" berbalik total: audit paket
  v0.34.0 membuktikan source **nol `.rs`** (lihat
  §Pengujian).
- **Suite/build pengembangan tidak lagi memakai Cargo**:
  binari yang diuji adalah binari Jowo hasil bootstrap,
  bukan hasil `cargo build`; tidak ada symlink
  `jowo-rust`, tidak ada oracle sebagai binari utama,
  dan rangkaian suite final dijalankan dengan PATH
  jebakan `rustc`/`cargo` (dan perkakas C) yang gagal
  bila dipanggil, supaya nol-Rust terbukti, bukan hanya
  diklaim. Suite diferensial lawan oracle/rustc tidak
  lagi menjadi prasyarat rilis.
- **Teks aktif yang mengarahkan ke Rust dibersihkan**:
  bantuan CLI, bantuan IDE, README, dokumentasi, dan
  komentar pustaka/contoh tidak lagi menyuruh
  `--backend=rust` atau memasang rustc. Sebutan Rust
  yang tersisa hanya galat migrasi, catatan historis
  berlabel versi lama, pernyataan negatif "tidak butuh
  rustc", dan jebakan PATH uji. Catatan rilis versi
  lama adalah riwayat dan isinya tidak diubah.

Registry builtin kanonis (`registry/builtin.tsv` dan
cermin Jowo `kompiler/registry_builtin.jowo`) **tetap
dipertahankan** dan tetap fail-closed: nama builtin
yang belum terklasifikasi tidak pernah dianggap Aman.
Yang pergi hanya cermin Rust-nya, bersama source oracle
ke arsip; gerbang keamanan A-01..A-10 v0.33.0 tetap
diuji pada binari rilis dan `jowo-ngarep`.

## Yang disamakan di backend asli

- **`dinamis<Watak>` disamakan di backend asli.**
  Sebelumnya `dinamis` hanya jalan lewat
  `--backend=rust` (contoh resmi
  `contoh/03-kontekstual/07-dinamis.jowo` pun khusus
  jalur itu), padahal Hansip/type checker Jowo sudah
  memahaminya penuh. Di v0.34.0 konstruksi
  `dinamis(...)` dan panggilan cara dinamis berjalan di
  backend asli sebagai obyek vtable satu ulir, termasuk
  bentuk meminjam `dinamis<'a, Watak>`, ikatan jinising
  gandheng (`Asil=tipe`), dan gerbang `bebaya` untuk
  cara watak `bebaya` yang dipanggil lewat `dinamis`
  (A-06). Contoh `07-dinamis.jowo` kini dijalankan
  tanpa flag backend apa pun. Regresi keamanan
  A-01/A-02/A-05/A-06 yang menyentuh `dinamis` ikut
  suite final (keamanan 126/126; lihat §Pengujian). Bentuk
  `dinamis<Watak>` di posisi watak (`watak-dinamis`)
  sempat gagal satu kasus pada suite final, lalu
  **diperbaiki sesudah suite itu jalan** dan akan diuji
  ulang pada audit bersih; jangan baca angka suite di
  §Pengujian sebagai bukti bentuk itu sudah lulus suite.

Di luar `dinamis`, backend asli memang sudah lebih
lengkap dari jalur Rust di beberapa area dan itu tidak
berubah: FFI C-ABI pengguna, GUI Win32, layanan Windows
(BCrypt/Schannel), async inti fiber, Laras, dan
scripting semuanya sudah di backend asli sebelum
v0.34.0.

## Yang dihapus berlabel (mematahkan, disengaja)

Fitur berikut sebelumnya hanya tersedia lewat
`jowo-rust` + rustc. Di v0.34.0 fitur itu **dihapus
berlabel**, bukan "belum pindah": penolakannya jelas,
pesannya spesifik per fitur, dan tidak ada pesan yang
menyuruh memakai `--backend=rust`.

### Ulir sungguhan dihapus; migrasi ke async inti

`ulir<T>`, `wiwit_ulir`, `wiwit_ulir_karo`,
`lakokake_ulir_lingkup`, dan `gabung_ulir` ditolak
dengan pesan migrasi ke async inti Jowo
(`lakokake_bebarengan`, `wiwit_gaweyan`, saluran,
`balapan`, `gabung_kabeh`, `wates_wektu`,
`jadwal_saben`). Registry builtin tetap
mengklasifikasikan nama-nama itu, jadi gerbang
fail-closed tidak berubah; yang berubah adalah tidak
ada lagi runtime ulir OS di belakangnya.

Jujur soal harganya: **paralelisme CPU sungguhan di
dalam satu proses hilang.** Async inti adalah fiber
satu ulir per proses: ia menggantikan ulir untuk
menunggu I/O, jaringan, dan banyak tugas bebarengan,
tetapi **tidak** menggantikan ulir untuk membagi
hitung CPU ke banyak inti. Untuk kerja CPU paralel,
jalan yang tersisa adalah banyak proses/worker
(seperti model worker Laras/web) atau memecah hitungan
ke proses terpisah. Semantik `bareng`, `kunci_waca`,
`owah_njero`, `kothak`, dan atom dinyatakan apa adanya
sebagai semantik **satu ulir**; tidak ada klaim
antar-ulir. Server web/layanan juga tetap satu ulir
kooperatif per proses dengan worker proses untuk
paralelisme, bukan ulir per sambungan.

### Target di luar tiga target backend asli dihapus

Target yang didukung tepat tiga:

- Linux x86_64 (ELF),
- Linux aarch64 (ELF),
- Windows x86_64 (PE32+).

Target lain yang dulu bisa dicapai lewat rustc —
misalnya MSVC, Windows ARM64/32-bit, macOS, Android,
musl statis sungguhan — ditolak dengan galat yang
menyebut tiga target yang didukung, tanpa menyuruh
memasang Rust. Triple `*-unknown-linux-musl` yang
diterima adalah alias ke ELF Linux yang sama, **bukan**
binari musl statis; jangan mengandalkannya sebagai
musl sungguhan.

### Ikon jendela GTK tertanam di Linux: batas berlabel

Di Linux, `--ikon` menghasilkan launcher `.desktop` +
salinan PNG, dan itu tetap jalan di v0.34.0. Ikon
jendela/taskbar GTK yang tertanam di dalam binari
sebelumnya hanya ada di jalur Rust dan **tidak
disamakan** di backend asli Linux pada rilis ini: ikon
jendela mengikuti tema/desktop, bukan ikon tertanam.
Ikon jendela tertanam hanya ada pada hasil Windows PE.
Ini batas tampilan berlabel, bukan kegagalan kompile:
`--ikon` di Linux tetap menghasilkan launcher
`.desktop` + PNG yang bisa dipakai.

### `--rust` sebagai alat debug dihapus

Menampilkan kode Rust hasil gawean adalah alat debug
oracle dan tidak disamakan, karena kompiler tidak lagi
menghasilkan Rust. `--rust` menjadi galat migrasi
seperti di §Yang dihapus.

## Arsip oracle Rust v0.33.0 (di luar paket)

Source dan binari oracle Rust terakhir diarsipkan
terpisah di luar paket pengguna:

- Berkas: `~/workspace/jowo-oracle-rust-0.33.0-arsip.tar.gz`
- SHA-256:
  `01cb3a91cec93270a18f6c097c2314db3395f707d768fae2325cb0ebf16a9a8c`

Arsip itu berisi source oracle (`src/`, `native/`,
`Cargo.toml`, `Cargo.lock`, `build.rs`) dan binari
oracle v0.33.0 sebagai alat pembanding pengembang.
Arsip ini **bukan paket rilis, bukan bagian
`jowo-0.34.0-SHA256SUMS.txt`, dan bukan prasyarat**
membangun, memasang, atau memakai Jowo v0.34.0.
Pengguna tidak perlu mengunduh, mengekstrak, atau
memasang apa pun dari arsip itu; bantuan dan
dokumentasi pengguna tidak mengarahkannya. Ia disimpan
hanya supaya riwayat oracle terakhir tidak hilang tanpa
jejak.

## Bootstrap: benih v0.33.0

Sesudah Rust pergi, benih (seed) bootstrap adalah
**binari `jowo` rilis sebelumnya yang self-hosted**,
bukan oracle: benih v0.33.0 mengompile
`kompiler/utama.jowo` v0.34.0 menjadi gen1, gen1
mengompile source yang sama menjadi gen2, lalu gen3
dan gen4, dengan gerbang gen2 = gen3 = gen4
byte-identik di Linux x86_64. Target aarch64 dan
Windows x86_64 PE dibangun silang dari gen final yang
sama, lalu diuji sejauh bisa lewat qemu aarch64 dan
Wine/PE (lihat §Batas bukti).

Benih v0.33.0 yang dipakai ter-pin hash-nya:
`jowo` x86_64 gen4 v0.33.0 sha256
`9500230adfb3a847228cb1a41570ad478c1c2a801e7242dea8bbb4c856b87030`
dan `jowo-aarch64` v0.33.0 sha256
`0d196efb26fb2db25e915ed9a6cd974cac0e2daecd2388d7ca33b257514bb54e`.
`pustaka/` wajib berada di samping binari benih/gen
dan satu versi dengannya; bootstrap dari source hasil
ekstraksi paket source v0.34.0 itu sendiri membuktikan
source yang dikirim cukup, tanpa rustc/Cargo di PATH
(jebakan PATH `rustc`/`cargo`/`jowo-rust` tidak
terpanggil pada bootstrap, suite, soak, dan pengukuran
RAM final).

Provenans dinyatakan jujur: benih dibangun kompiler
Jowo v0.33.0 dari benih v0.32.0 dan seterusnya — rantai
bootstrap. Yang dibuktikan v0.34.0 adalah build, paket,
dan pemakaian pengguna nol Rust mulai rilis ini, bukan
klaim historis mutlak tentang asal-usul benih pertama.
Bootstrap asli (native) di aarch64/Windows dan
bootstrap penuh di HP belum terbukti sampai ada laporan
nyata; skrip bootstrap HP di bawah memang disediakan
untuk membuktikannya di perangkat.

Hasil bootstrap final v0.34.0 (VM Linux x86_64, dari
source hasil ekstraksi bersih, benih v0.33.0 ter-pin):
gen1 sha256
`652aaad4601e7f7a6c68e5935004b479f5dd0b2e7372f156cc6207e03e72e1ef`,
lalu **gen2 = gen3 = gen4 byte-identik** dengan sha256
`a968d1a3913a4cfbeb0204cdf7ea7b1cb64ac3ead65c9ca811c0f8d14ebe3a01`
dan ukuran **12.791.952 byte**; `--version` menyebut
`jowo 0.34.0`. Waktu kompile gen1–gen4 berturut-turut
51, 48, 51, dan 49 detik di VM. Bangun ulang kompiler
untuk aarch64 dan Windows x86_64 PE deterministik
(`cmp` dua bangun sama persis). Jebakan PATH
`rustc`/`cargo`/`jowo-rust` tidak terpanggil.

## Migrasi kode pengguna (langkah persis)

Kode Jowo biasa yang sudah jalan di backend asli
v0.33.0 tidak perlu diubah. Yang wajib diubah hanya
pemakaian jalur Rust dan fitur berlabel di atas, persis
langkah berikut:

1. **Hapus flag backend Rust dari perintah dan skrip.**
   Ganti setiap `--backend=rust` dan `--backend rust`
   menjadi `--backend=asli`, atau hapus flag-nya sama
   sekali (backend asli adalah bawaan). Contoh:
   `jowo --backend=rust halo.jowo` menjadi
   `jowo halo.jowo`; `jowo bangun --backend=rust`
   menjadi `jowo bangun`. Hal yang sama untuk
   subperintah `lakokake` dan `uji`.
2. **Hapus `--rust`.** Tidak ada lagi tampilan kode
   Rust; untuk memeriksa program pakai `jowo hansip`
   dan jalankan/kompile biasa dengan backend asli.
3. **Perbaiki `jowo.proyek`.** Bila ada baris
   `backend = rust`, ganti menjadi `backend = asli`
   atau hapus baris `backend` itu. Tanpa perubahan ini
   `jowo bangun`/`lakokake`/`uji` pada proyek itu
   berhenti dengan galat migrasi yang menyebut berkas
   proyeknya.
4. **Hapus `JOWO_RUST_BIN`** dari lingkungan/skrip bila
   pernah dipasang; sakubeng itu tidak dibaca lagi.
   Binari `jowo-rust`/`jowo-rust.exe` sisa pemasangan
   lama jangan dicampur dengan v0.34.0 dan boleh
   dihapus; v0.34.0 tidak memanggilnya.
5. **Program `dinamis` cukup dibuang flag-nya.**
   Program yang dulu wajib `--backend=rust` karena
   `dinamis<Watak>` sekarang dikompile dan dijalankan
   biasa: `jowo program.jowo`. Bila Hansip menolak
   panggilan cara `bebaya` lewat `dinamis`, pindahkan
   panggilan itu ke dalam blok `bebaya:` sesuai pesan
   Ndandani-nya, sama seperti aturan A-06 v0.33.0.
6. **Program ulir ditulis ulang ke async inti.** Ganti
   `wiwit_ulir`/`wiwit_ulir_karo`/
   `lakokake_ulir_lingkup`/`gabung_ulir` dan tipe
   `ulir<T>` dengan tugas async inti
   (`wiwit_gaweyan`/`lakokake_bebarengan`), saluran
   untuk kirim-terima antar tugas, dan
   `gabung_kabeh`/`balapan`/`wates_wektu` untuk
   menggabungkan hasil. Periksa ulang andaian
   antar-ulir pada `bareng`/atom/kunci: di v0.34.0
   semantiknya satu ulir. Bila ulir dulu dipakai untuk
   paralelisme CPU, async tidak menggantikannya —
   pecah kerja ke banyak proses/worker.
7. **Target di luar tiga target diganti atau
   ditinggalkan.** Kompile hanya ke Linux x86_64,
   Linux aarch64, atau Windows x86_64 PE. Bila dulu
   memakai triple musl mengharap binari musl statis,
   sadari hasil v0.34.0 adalah ELF Linux yang sama,
   bukan musl statis.
8. **Ikon Linux**: `--ikon` tetap menghasilkan
   launcher `.desktop` + PNG; jangan mengandalkan ikon
   jendela GTK tertanam (lihat batas berlabel di atas).
9. **Membangun dari source** tidak lagi memakai Cargo:
   pakai binari `jowo` v0.34.0 (atau benih v0.33.0
   untuk bootstrap, lihat §Bootstrap) dengan `pustaka/`
   satu versi di sampingnya, lalu kompile
   `kompiler/utama.jowo`. Jangan mencari `src/*.rs`,
   `Cargo.toml`, atau `build.rs` di source v0.34.0 —
   memang nol `.rs`.
10. **Jangan mencampur versi.** Pasang paket v0.34.0
    utuh (binari + `pustaka/` + `aset/` + skrip satu
    versi); skrip/paket v0.33.0 jangan dipakai untuk
    v0.34.0.

Sesudah migrasi, uji cepatnya: `jowo --version` harus
menyebut 0.34.0, program utama dikompile dan dijalankan
tanpa flag backend, dan `jowo --backend=rust halo.jowo`
harus berhenti dengan galat migrasi (bukan berhasil,
bukan mencari `jowo-rust`).

## Perintah HP (pasang, uji, bootstrap)

Di HP (Ubuntu/Debian ARM64), taruh
`jowo-0.34.0-aarch64.deb`, `pasang-jowo-0.34.0.sh`, dan
`uji-jowo-0.34.0.sh` dalam folder yang sama, lalu satu
baris:

```bash
bash pasang-jowo-0.34.0.sh && bash uji-jowo-0.34.0.sh
```

Skrip pasang memilih sendiri `.deb` arsitektur mesin
dan memasang tanpa sudo/root; skrip uji menguji
pemasangan v0.34.0 di HP, termasuk galat migrasi
`--backend=rust`/`--rust`, ketiadaan `jowo-rust` di
pemasangan, contoh `dinamis` di backend asli, dan
jebakan PATH rustc/cargo yang tidak boleh terpanggil
(kasus-kasusnya persis yang disebut di kalimat
sebelumnya; hasil di HP belum ada sampai skrip itu
benar-benar dijalankan di perangkat).

Untuk membuktikan bootstrap di HP, taruh juga
`jowo-0.34.0-source.tar.gz` dan
`bootstrap-jowo-0.34.0.sh` dalam folder yang sama
dengan `.deb` arsitektur mesin, lalu:

```bash
bash bootstrap-jowo-0.34.0.sh
```

Skrip bootstrap mencari berkasnya sendiri, memverifikasi
hash sebelum mengubah apa pun, mengekstrak `.deb` dan
source ke folder bootstrap terpisah (tidak menyentuh
pemasangan yang sedang dipakai), memakai `jowo` dari
`.deb` itu sebagai benih dengan `pustaka/` sejajar,
menjalankan gen1–gen4 native dengan PATH jebakan
rustc/cargo/perkakas C, memeriksa gen2 = gen3 = gen4
dan `--version` 0.34.0, mengompile+menjalankan halo
dengan gen4, menguji galat migrasi `--backend=rust`,
lalu menulis ringkasan hasil (hash tiap gen, waktu tiap
gen, jebakan bersih atau tidak). Kompile kompiler penuh
empat kali di HP belum terukur sebelum laporan pertama;
waktu dan RAM nyatanya adalah bagian dari laporan itu,
bukan janji catatan ini.

Paket/skrip v0.33.0 jangan dipakai untuk v0.34.0 dan
jangan dicampur. Bukti paket tahap final adalah VM
Linux x86_64, qemu aarch64, dan Wine/PE; HP Redmi A5,
PC Windows, dan internet publik **belum
terbukti** sampai ada laporan nyata (lihat §Batas
bukti).

## Sisa temuan sedang/rendah (belum diperbaiki di v0.34.0)

Apa adanya dari audit v0.32.0, tidak dicampur ke rilis
lepas Rust ini dan belum dikerjakan:

- **B-01** Urutan `bebarengan aman deklarasi` dan
  `bebarengan bebaya` menghilangkan tandha diam-diam.
- **B-02** Denylist simbol FFI masih bolong untuk
  sebagian nama berbahaya (mis. `syscall`, `mmap64`,
  `dlvsym`, `pthread_create`, `kill`,
  `sqlite3_load_extension`); belum allowlist/kapabilitas.
- **B-03** Callback FFI hanya benar bila konteks argumen
  C ke-2; bentuk lain belum ditolak/didokumentasikan
  penuh.
- **B-04** Jalur `modul._privat` masih bisa dipanggil
  langsung; awalan `_` belum ditegakkan pada resolusi
  modul.
- **B-05** `bareng` reentry tidak deadlock, berbeda
  dari dokumen `Arc<Mutex>`.
- **B-06** Penetapan indeks/field dengan RHS yang
  mengubah wadah trap sesudah perubahan; aturan tempat
  belum seragam.
- **B-07** Iterasi `kanggo` atas dhaptar ber-`Pungkasan`
  memindahkan daftar, berbeda dari snapshot biasa.
- **B-08** Konservatisme `BisaSalin` menolak sebagian
  `bareng`/`kunci_waca` interior yang pemetaan Rust-nya
  Send/Sync.
- **C-01** Balik `kabeneran` FFI dibaca dari `eax`
  penuh, bukan byte rendah `_Bool`.
- **C-02** `dlopen` memakai `RTLD_GLOBAL`; Linux tanpa
  RUNPATH `$ORIGIN`; ELF non-PIE tanpa RELRO/BIND_NOW;
  PE tanpa CFG.
- **C-03** Variadic pecahan aarch64 ditolak self-hosted
  (dulu diterima oracle; sesudah oracle diarsipkan ini
  tetap kekurangan berlabel backend asli, bukan hilang
  diam-diam dari catatan).
- **C-04** Klasifikasi builtin penunjuk ringan pada
  kosong jinak belum granular per builtin.
- **C-05** Test unit Rust sedikit; cakupan template
  kasus korpus terus diperluas. (Sesudah v0.34.0,
  regresi Hansip bertumpu pada fixture/ekspektasi beku
  dan fuzz invarian pada binari Jowo, bukan pembanding
  oracle/rustc.)

Jalur tepercaya yang memang dinyatakan — `aman njaba`
sebagai janji penulis dan `njero` lama untuk
kompatibilitas — tetap membatasi klaim keamanan program
secara keseluruhan: program yang memakainya adalah
program tepercaya. Lepas Rust tidak berarti Jowo aman
mutlak atau sudah diaudit independen.

## Benchmark sanitas dan RAM (VM, bukan paritas Rust)

Benchmark rilis ini adalah **benchmark sanitas sesi yang
sama**, bukan benchmark paritas Rust dan bukan angka
HP: VM Linux x86_64 loopback, 20 sambungan, pemanasan
1 detik lalu ukur 3 detik, semua galat 0. Angka mutlak
sesi ini jauh di bawah catatan v0.33.0 (halo inti dulu
24.296 rps) karena beban/kuota CPU VM saat pengukuran,
jadi yang sah dibandingkan hanya angka **dalam sesi
yang sama** di tabel ini; jangan membandingkan rps
tabel ini dengan rps catatan versi lain.

| Skenario | v0.34.0 rps | v0.33.0 rps | Axum rps |
|---|---:|---:|---:|
| Inti /halo | 10.129 | 9.384 | 11.605 |
| Inti /json | 11.287 | 11.766 | 11.812 |
| Inti /kaca (template) | 9.189 | 9.991 | 11.132 |
| Laras glowing /api/halo | 8.858 | 9.658 | – |
| Laras glowing / (template) | 6.538 | 6.263 | – |
| Laras Ruang / (template) | 3.575 | 4.248 | – |

Kesimpulan sanitasnya: v0.34.0 kira-kira sama dengan
v0.33.0 dalam derau pengukuran sesi ini; tidak ada
keruntuhan kecepatan akibat lepas Rust. Ini **bukan**
klaim paritas Rust, dan sesi ini tidak memuat angka
Laravel pembanding, jadi tidak ada kesimpulan
Laras-lawan-Laravel dari tabel ini.

RAM terukur (MiB). Puncak proses singkat dari VmHWM
`/proc`; server/editor adalah RSS pohon proses dari
`/proc` (server 5 proses = induk + 4 worker; editor
termasuk Xvfb):

| Ukuran | v0.34.0 | v0.33.0 |
|---|---:|---:|
| Program kecil (putaran), puncak | 0,04 | 0,05 |
| Kompiler kompile kecil, puncak | 11,3 | 11,4 |
| Kompiler bootstrap kompile `utama.jowo`, puncak | 962,8 | 1.008,7 |
| Server inti diam | 17,7 | 17,8 |
| Server inti sesudah beban | 20,2 | 20,3 |
| Async 400 sambungan menunggu | 32,1 | 27,4 |
| Async 1.000 sambungan menunggu | 40,2 | 40,2 |
| Laras glowing diam | 26,7 | 26,5 |
| Laras glowing sesudah beban template | 60,1 | 60,5 |
| Laras Ruang diam | 36,2 | 36,0 |
| Laras Ruang sesudah beban template | 62,2 | 61,9 |
| Editor native Xvfb (pohon + Xvfb) | 165,2 | 161,0 |
| Editor HTML/WebKit Xvfb (pohon + Xvfb) | 662,2 | 631,5 |

Pembanding Axum harness sama: diam 6,0 MiB (1 proses),
400 sambungan menunggu 13,4 MiB, 1.000 menunggu
24,6 MiB. Titik boros apa adanya:

1. **Editor HTML/WebKit ±662 MiB** pohon proses, jauh
   terbesar; editor native ±165 MiB (termasuk
   Xvfb+GTK). Ini WebKitGTK, bukan inti Jowo.
2. **Kompiler bootstrap ±962,8 MiB puncak** saat
   mengompile `kompiler/utama.jowo`; ini yang relevan
   untuk HP RAM kecil saat bootstrap/kompile proyek
   besar.
3. Server Jowo 5 proses (induk + 4 worker) inti diam
   17,7 MiB lawan Axum 6,0 MiB 1 proses; async menunggu
   naik wajar (400 → 32,1 MiB, 1.000 → 40,2 MiB; Axum
   13,4/24,6 MiB).
4. Beban template Laras menaikkan RSS glowing
   26,7 → 60,1 MiB dan Ruang 36,2 → 62,2 MiB, lalu soak
   mendatar: pola cache, bukan bocor terbukti pada uji
   singkat ini.

RAM v0.34.0 lawan v0.33.0 praktis sama; tidak ada
kebocoran jelas yang menuntut optimasi besar pada
verifikasi ini.

## Pengujian final (VM x86_64, qemu/Wine sejauh disebut)

Semua jalan final memakai binari bootstrap gen4 di
atas, dengan PATH jebakan `rustc`/`cargo`/`jowo-rust`
di depan (mencatat lalu gagal bila dipanggil); jebakan
itu **tidak pernah terpanggil** pada suite, soak, dan
pengukuran RAM. Bukti ini VM loopback x86_64, bukan
HP/PC Windows.

**Bootstrap.** gen2 = gen3 = gen4 byte-identik, sha256
`a968d1a3913a4cfbeb0204cdf7ea7b1cb64ac3ead65c9ca811c0f8d14ebe3a01`,
ukuran 12.791.952 byte, `--version` 0.34.0; bangun
ulang aarch64 dan Windows PE deterministik (`cmp`
sama persis); galat migrasi `--backend=rust` dan
`--rust` terbukti berhenti dengan kode keluar 1 dan
pesan migrasi (rincian di §Bootstrap).

**Suite.** Suite akhir `uji/kabeh.py` pada binari gen4:
**18 dari 23 suite lulus, 5 gagal, 0 dilewati**. Jalan
pertama 16 lulus/7 gagal; dua kegagalan suite basi
diperbaiki di `uji/*.py` (bukan source kompiler) lalu
lulus ulang: `deteksi_host` (keluaran Windows kini
`t-windows.exe`) dan `hansip_e2e` (ekspektasi pesan
target asing diganti pesan migrasi v0.34.0). Suite
yang lulus termasuk contoh 57 kata (termasuk `dinamis`
backend asli), keamanan Hansip/FFI A-01..A-10,
registry builtin fail-closed, async inti, Laras, dan
scripting. Hitungan kasusnya: **keamanan 126/126,
Laras 152/152, scripting 113/113**.

Lima suite yang masih gagal semuanya **sudah gagal
yang sama di v0.33.0 backend asli** (dibuktikan
menjalankan suite yang sama lawan binari v0.33.0),
jadi bukan regresi perilaku v0.34.0 — tetapi jujur:
v0.34.0 menghapus jalan keluar `--backend=rust`, jadi
celah ini kini **terbuka untuk pengguna** tanpa jalan
memutar lewat Rust:

- `tembung_kunci_e2e` 27/29: modul-tulisan-komentar
  dan migrasi-asile-mlaku; backend asli belum
  mendukung perangan `tikel` pada modul tulisan hasil
  migrasi.
- `bebarengan_e2e` 40/44: stress-async dan
  conto-gabungan-v016 (galat runtime salinan interior
  `kothak`/`owah_njero`), saluran-async-saka-gaweyan
  (urutan keluaran), conto-bebarengan (inferensi
  jinising umum `katon_bareng`).
- `lifetime_mir_e2e` 89/90 pada suite final:
  `watak-dinamis`, yaitu `dinamis<Ringkes>` di posisi
  watak belum didukung backend asli saat suite jalan
  (contoh `dinamis` sederhana lulus). Kasus ini
  **diperbaiki sesudah suite final** dan akan diuji
  ulang pada audit bersih; sampai uji ulang itu,
  jangan baca 89/90 ini sebagai sudah lulus.
- `closure_async_send_sync_e2e` 74/75:
  bisabareng-positif-asli (inferensi jinising umum
  `katon`).
- `cli_e2e`: 3 kasus pty Ctrl-C program
  berputar/REPL; diulang terpisah, v0.34.0 dan v0.33.0
  sama-sama gagal — pra-ada/lingkungan pty, bukan
  regresi.

Galat migrasi terbukti di suite: `--backend=rust`,
`--rust`, target di luar tiga target (msvc/riscv/wasm),
dan ulir sungguhan (`wiwit_ulir`/`gabung_ulir`/
`lakokake_ulir_lingkup`) ditolak jelas;
`--backend=asli` tetap diterima.

**Soak.** Produksi, worker=4, 20 sambungan, 2 putaran
× 4 halaman × 2 detik per aplikasi: glowing
**93.486 permintaan, 0 galat**, RSS 49,8 → 65,3 MiB,
login admin + `/karyawan` 200; Ruang Jowo
**48.318 permintaan, 0 galat**, RSS 123,2 → 123,9 MiB,
login 10/10 akun contoh dan `/dashboard` 200 semua.
Total **141.804 permintaan, 0 galat**. RSS Ruang soak
lebih tinggi dari RAM diam karena sesudah login 10
akun + halaman benchmark/kamus/dashboard; glowing naik
lalu mendatar per putaran, tidak terlihat bocor
berlanjut pada soak singkat ini. Catatan jujur soal
contoh Ruang: halaman `/unduh` 200, tetapi berkas
dummy v0.34.0 sempat 404 karena seed/daftar rilis
contoh Ruang masih memakai nama v0.33.0; mekanismenya
terbukti dengan nama seed itu, dan contoh Ruang perlu
diperbarui ke nama v0.34.0 sebelum dinyatakan siap.

## Batas bukti

Bukti rilis ini adalah VM Linux x86_64 (bootstrap,
suite, benchmark, soak), qemu aarch64, dan Wine/PE,
sejauh hasil finalnya diisi pada §Benchmark dan
§Pengujian. **Belum terbukti** di HP Redmi A5,
PC Windows, maupun internet publik sampai ada
laporan nyata; perintah HP di atas adalah jalan untuk
membuktikannya di perangkat, bukan bukti bahwa itu
sudah terjadi. Bootstrap native aarch64/Windows dan
bootstrap penuh di HP juga belum terbukti. Penghapusan
ulir sungguhan dan target di luar tiga target adalah
penghapusan berlabel yang disengaja dengan harga yang
dinyatakan di atas, dan sisa B-01..B-08/C-01..C-05
tetap membatasi klaim keamanan dan kelengkapan.
