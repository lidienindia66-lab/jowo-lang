# Produksi dengan Jowo — tingkat yang layak, dan yang belum

> Catatan versi: dokumen ini mengikuti Jowo v0.38.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


## Ringkasan untuk pemula

Dokumen ini menjawab jujur pertanyaan "apakah Jowo sudah bisa
dipakai produksi?". Jawaban singkatnya: **ya untuk tingkat tertentu
yang disebut persis di bawah, belum untuk tingkat di atasnya.**
Tidak ada klaim "production-ready" tanpa kualifikasi di proyek ini.

- Layak: alat CLI/olah data sendiri, aplikasi desktop lokal untuk
  pengguna tepercaya, dan backend kecil satu proses di belakang
  reverse proxy tepercaya atau LAN sendiri dengan bind lokal —
  semuanya dengan checklist di bawah benar-benar dijalankan.
- Belum layak: situs internet publik skala besar, uang/kesehatan/
  layanan kritis, dan browser utama untuk web tidak tepercaya.
- Sejak v0.34.0 backend asli satu-satunya backend (tanpa
  Rust/rustc/Cargo di paket/source); itu soal rantai alat,
  bukan kenaikan tingkat produksi dengan sendirinya. Bukti
  tetap dibedakan: VM/qemu/Wine bukan bukti HP/PC Windows/
  internet publik.
- Sintaks, kata kunci, nama API, pesan Hansip, dan contoh kode Jowo
  tetap; penjelasan dokumen ini berbahasa Indonesia.

## Daftar isi

- [Tingkat yang layak](#tingkat-yang-layak)
- [Yang belum layak](#yang-belum-layak)
- [Kriteria sebelum produksi (checklist)](#kriteria-sebelum-produksi-checklist)
- [Panduan deploy aman (backend kecil)](#panduan-deploy-aman-backend-kecil)
- [Kompatibilitas dan versi](#kompatibilitas-dan-versi)
- [Sisa risiko](#sisa-risiko-ringkas-rinciannya-di-audit-keamananmd)
- [Kesimpulan](#kesimpulan)
- [Catatan v0.3.0–v0.5.2](#catatan-v030v052-backend-asli-dan-ffi)

Blok kutipan berikut adalah catatan riwayat rilis v0.2.0 apa adanya,
bukan klaim baru v0.5.2.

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
> bertahapnya di `RENCANA-LEPAS-RUST.md](RENCANA-LEPAS-RUST.md)`. Nama lama hanya hidup
> sebagai riwayat/migrasi/alias kompatibilitas yang terlabel:
> `wojo.proyek`/`jawa.proyek`/`jawac.proyek` ditolak dengan pesan
> migrasi `piranti/migrasi-jowo.py`, env `WOJO_*` hanya fallback,
> kelas CSS `wojo-*`/`jawa-*`/`jawac-*` alias dari `jowo-*`. Rincian
> rilis, migrasi, kompatibilitas, dan batasnya di
> catatan rilis versi itu; riwayat Wojo di catatan rilis versi itu
> sampai catatan rilis versi itu tetap catatan rilis lamanya, angka uji
> lama tetap angka rilis lamanya. Paket/skrip Wojo dan Jawascript lama
> jangan dipakai untuk v0.2.0.

Dokumen ini jawaban jujur atas pertanyaan "apa jowo sudah bisa
produksi?" (ditulis per Jawascript v0.24.0, melewati Wojo
v0.1.0–v0.1.5, kini Jowo v0.2.0; binari `jawac` sampai v0.13.0,
`jawa` sampai v0.25.0, `wojo` v0.1.0–v0.1.5, kini `jowo`; bukan kompiler self-hosting di proyek lain yang
ditunda). Singkatnya: **ya untuk tingkat tertentu yang
disebut persis di bawah, belum untuk tingkat di atasnya.** Tidak ada
klaim "production-ready" tanpa kualifikasi di proyek ini, dan dokumen
ini juga tidak membuatnya.

Bukti yang ada: pemeriksa tipe v0.12.0, fuzzing kompiler
deterministik v0.13.0 (bawaan 9.217 kasus, terverifikasi di VM),
pengerasan backend v0.13.0 yang diuji E2E loopback di VM
(`uji/pengerasan_e2e.py`), alat proyek dan ujinya (`uji/proyek_e2e.py`),
dan satu perintah regresi penuh `python3 uji/kabeh.py` (rangkaian yang
prasyaratnya hilang dilewati dengan sebab tertulis, bukan dihitung
lulus). Audit keamanannya **internal**, bukan independen
([AUDIT-KEAMANAN.md](AUDIT-KEAMANAN.md)). v0.14.0 menambah CLI langsung/`-c`/REPL/cache
dan fitur bahasa (cekelan/closure, fungsi umum/generic, watak/nglakoni (trait/impl), gandhengan (referensi),
penjaga, pamilih antar modul, `rakit_tulisan`) yang diuji di VM
(`uji/cli_e2e.py`, `uji/fitur_rust_e2e.py`, fuzz 9.220 kasus); itu
kenyamanan dan daya ungkap, **bukan** bukti keamanan baru, jadi
tingkat di bawah tidak naik karenanya. v0.15.0 mengganti kata kunci
(`iki`/`fungsi`, kata lama galat migrasi; catatan migrasi lama) dan
menambah berkas bawaan/aset `wadhah_gawan`/`dalan_gawan`; itu juga bukan
bukti keamanan baru. **v0.15.0 terverifikasi di HP sungguhan**
13 Desember 2026 (Redmi A5, Ubuntu ARM64 Andronix/proot, skrip uji
10/10: versi, rustc ARM, Node, `fungsi`/`iki`, kata lama dan
`&jalur` ditolak, `web_absensi` dari cwd lain; fitur lain belum
semuanya di HP). v0.16.0 menambah pemeriksaan pinjam NLL yang kini inti Hansip, generic/trait
yang lebih utuh, dan ulir/thread + async (executor kooperatif satu thread
sendiri, hanya std Rust, TCP nonblocking diperiksa ulang paling lama
tiap 2 ms — bukan epoll) yang diuji di VM
(`uji/ownership_e2e.py` 54/54, `uji/umum_watak_e2e.py` 50/50,
`uji/bebarengan_e2e.py` 41/41, regresi 27/27); itu daya ungkap dan
permukaan runtime baru, **bukan** bukti keamanan baru dan belum
diaudit independen, jadi tingkat di bawah tidak naik karenanya.
**v0.16.0 terverifikasi di HP sungguhan** 13 Desember 2026 pukul
22:16 WIB (Redmi A5, Ubuntu ARM64 Andronix/proot, skrip uji 8/8), dan
aplikasi kasir Jowo jalan normal di HP itu; fitur lain belum
semuanya di HP. v0.17.0 menambah GUI native GTK3 tanpa WebKit (wadah,
tabel, menu, dialog; contoh `gui_barang` PSS sekitar 81,7 MiB di VM),
formatter `rapikake`, linter `peling` (keduanya nama perintah), dan ikon Linux `--ikon`, diuji
di VM (GUI Xvfb/XTEST 61 pemeriksaan, formatter+linter 96/96). Itu
membuat desktop lokal lebih ringan dan lebih layak dipakai, **bukan**
bukti keamanan baru: FFI GTK manual yang lebih luas belum diaudit
independen, dan **v0.17.0 belum diuji di HP sungguhan maupun
Wayland**, jadi tingkat di bawah tidak naik karenanya. v0.18.0
menambah tab, gambar lokal PNG/JPG, dan grafik Cairo `pandeleng` (14
API baru, total 60; contoh `dasbor_toko`), diuji di VM/Xvfb
(`uji/gui_tab_grafik_e2e.py` 61/61). Berkas gambar dibatasi sebelum
decode (PNG/JPG lokal saja, maks 64 MiB/8192 piksel per sisi/40 juta
piksel, URL ditolak) dan data grafik buruk ditolak tanpa membuang data
lama, tetapi FFI GTK/Cairo manual yang lebih luas dan decoder pixbuf
sistem belum diaudit independen, dan **v0.18.0 belum diuji di HP
sungguhan maupun Wayland** — tingkat di bawah tidak naik karenanya,
dan gambar dari sumber tidak tepercaya tetap permukaan decoder sistem,
bukan sesuatu yang dijanjikan aman proyek ini. v0.19.0 menambah
pustaka ketat `json` umum bertipe (berbatas 8 MiB/128/100.000 simpul,
kunci ganda ditolak), `tanggal` (lokal dari libc/`TZ`/tzdata mesin,
bukan IANA sendiri), `unicode` titik kode, `proses` tanpa shell
(batas waktu/keluaran wajib, timeout membunuh process group Unix —
tetapi **bukan sandbox**: program yang dijalankan seizin pengguna),
dan Editor Jowo GTK3 satu berkas, diuji di VM (39/39 dan
83/83 Xvfb/XTEST). Itu permukaan runtime dan FFI baru, **bukan** bukti
keamanan baru dan belum diaudit independen, dan **v0.19.0 belum diuji
di HP sungguhan maupun Wayland** — tingkat di bawah tidak naik
karenanya. v0.20.0 menata modul seperti Python — pustaka baku
terpisah di `pustaka/` di samping binari `jowo`, modul sendiri/paket
folder/`JOWO_DALAN`, modul `socket`/`http` di atas runtime yang sama
(nama global lama tetap jalan) — teruji awal. Itu tata letak dan
permukaan pemuat modul baru, **bukan** bukti keamanan baru dan belum
diaudit independen, dan **v0.20.0 belum diuji di HP sungguhan** —
tingkat di bawah tidak naik karenanya; yang berubah untuk deploy ada
di perubahan perilaku v0.20.0 di bawah. v0.21.0 menambah framework
situs kecil — `html`/`css`/`javascript` Jowo murni plus `situs`
di atas runtime `http` yang sama (extension native tipis daftar rute
dan header mentah; rute berparameter, 404/405/500 rapi, statis
anti-traversal lama, header keamanan bawaan, catatan tanpa
query/kuki/isi), contoh absensi lokal seluruhnya `.jowo`, diuji E2E
`127.0.0.1` di VM termasuk komposisi sesi/CSRF/SQLite `layanan`. Itu
kenyamanan dan permukaan kode baru di atas server yang sama, **bukan**
bukti keamanan baru, belum diaudit independen, dan **v0.21.0 belum
diuji di HP sungguhan** — tingkat di bawah tidak naik karenanya:
situs HTTP polos lokal atau di belakang proxy tepercaya, bukan
internet publik. v0.22.0 hanya menata modul — v0.21.0 terlalu pecah, kini 7 modul
utama `web`/`gui`/`data`/`sistem`/`media`/`layanan`/`webkit`
dengan shim nama lama yang tetap ada dan implementasi `.jowo`
bersama saat itu di `pustaka/njero/` (sejak v0.1.3 di dalam paket
`pustaka/web/`, nama lama di `pustaka/lawas/`) — di atas runtime,
parser, dan batas
yang sama. Itu **bukan** bukti keamanan baru, belum diaudit
independen, dan **v0.22.0 belum diuji di HP sungguhan**; tingkat
di bawah tidak naik karenanya. **v0.23.0 adalah produksi besar
tahap 1**: keep-alive (terus-sambung) HTTP/1.1 dan TLS secara bawaan (100
permintaan/sambungan, 5 detik diam/idle), berhenti rapi (graceful shutdown) SIGTERM/SIGINT,
unggahan besar mengalir ke berkas sementara 0600 bila diaktifkan,
batas sambungan/waktu yang bisa diatur, log JSON tanpa
query/kuki/`Authorization`, token permintaan (request id) buatan server, metrik,
health/readiness, pengaturan lingkungan (environment) yang diperiksa, dan PostgreSQL
(`layanan.pg_*`: pool, parameter `$1..$n`, transaksi, migrasi
idempoten; libpq di-`dlopen` hanya saat dipakai). Diuji di VM:
`uji/produksi_server_e2e.py` 34/34, `uji/postgres_e2e.py` 48/48
melawan PostgreSQL 16.16 sungguhan, `uji/contoh_produksi_e2e.py`
untuk `uji/fixtures/contoh-lama/produksi_lokal` dan `uji/fixtures/contoh-lama/produksi_postgres`. Satu
larian beban VM x86_64: 4.000 permintaan, 8 sambungan terus, 0,272
detik, 14.704,0 permintaan/detik, galat 0 — loopback, handler JSON
kecil, log mati, **bukan** angka HP atau internet. Tahap 1 ini
menutup beberapa alasan teknis lama (keep-alive, graceful shutdown,
unggahan streaming, metrik/health, migrasi PostgreSQL), tetapi
**bukan otomatis layak internet publik skala besar, uang, atau
kesehatan**: belum ada audit independen, lockout/MFA/reset sandi,
sesi antar-proses, HTTP/2, paket .deb/Docker, bukti jalan lama dan
beban di HP, atau TLS PostgreSQL E2E, dan **v0.23.0 belum diuji di HP
sungguhan**. Crash video
WebKitGTK 2.52.6 di proot terbukti bug WebKit (`SIGSEGV`, bukan RAM
atau codec); Firefox ESR untuk video di HP itu.

## Tingkat yang layak

1. **Alat CLI dan olah data pribadi/kerja sendiri.** Program `.jowo`
   yang dikompile jadi binari mesin, membaca/menulis berkas, CSV/JSON,
   SQLite. Ini tingkat paling matang: tidak ada permukaan jaringan,
   galat kompiler rapi dan berbatas, etungan `utuh` checked.
2. **Aplikasi desktop lokal** (`pandeleng` GTK3 native — sejak
   v0.17.0 wadah bersarang, tabel, pilihan, isian angka, menu, dan
   dialog tanpa WebKit, sejak v0.18.0 tab/gambar lokal/grafik Cairo,
   plus ikon jendela/launcher `--ikon` — atau
   pembungkus (trapan) desktop HTML/CSS/JS `webkit`) untuk pengguna sendiri atau
   kelompok kecil yang tepercaya, di Linux. Untuk mesin kecil,
   GUI native pilihan yang lebih ringan (contoh `gui_barang` sekitar
   81,7 MiB PSS di VM; pembungkus WebKit pernah 190,9 MiB pada waktu dan
   aplikasi berbeda). Isi pembungkus adalah kode tepercaya; sandbox
   bubblewrap WebKitGTK mati (lihat sisa risiko), jadi ini bukan
   wadah untuk menjalankan kode orang lain. GUI native v0.17.0/v0.18.0/v0.19.0
   (termasuk editor) belum diuji di HP sungguhan maupun Wayland — uji di mesin sasaranmu
   sendiri sebelum mengandalkannya, seperti checklist di bawah.
3. **Backend kecil satu proses**, dengan semua syarat ini sekaligus:
   - di belakang reverse proxy tepercaya **atau** di LAN sendiri,
     dengan bind lokal eksplisit (`layani_http_alamat("127.0.0.1", …)`
     / `layani_https_alamat(…)`) — bukan bind lama `0.0.0.0` yang
     terbuka ke seluruh jaringan;
   - data sendiri atau data terbatas yang kalau hilang/bocor
     akibatnya bisa ditanggung pemiliknya (catatan, absensi kecil,
     alat internal);
   - beban kecil: bawaan 64 sambungan bersamaan (bisa diatur
     1..512), satu thread per sambungan, keep-alive bawaan,
     unggahan besar hanya bila `http_atur_unggahan` diaktifkan
     sadar; PostgreSQL satu proses dengan pool boleh di tingkat ini
     bila server dan cadangannya kamu urus sendiri;
   - checklist di bawah benar-benar dijalankan, bukan hanya dibaca.

## Yang belum layak

- **Situs internet publik skala besar**, atau publik dengan akun dan
  data orang lain yang kritis. Tahap 1 v0.23.0 tidak mengubah ini:
  belum ada audit independen, lockout login, MFA, alur reset sandi,
  sesi antar-proses, HTTP/2/epoll, paket .deb/Docker, bukti jalan
  lama (soak) dan beban di HP sungguhan, atau TLS PostgreSQL E2E.
  Angka beban yang ada tetap loopback VM bersama (v0.23.0 handler
  JSON kecil log mati; v0.1.2 situs kecil campuran log JSON menyala,
  lihat catatan v0.1.2 di bawah), bukan internet atau HP.
- **Uang, kesehatan, layanan kritis**, dan apa pun yang menuntut
  jaminan ketersediaan, kepatuhan (compliance), atau audit pihak
  ketiga.
- **Browser utama** untuk web tidak tepercaya: sandbox WebKit mati.
- Banyak proses/replika berbagi sesi (pool PostgreSQL tidak membuat
  sesi bersama), multipart besar (bagian/part tetap memori; unggahan
  mengalir adalah isi mentah), dan Windows/Android untuk
  `layanan`/`pandeleng`/`webkit` (Linux native saja).

Kalau kebutuhanmu masuk daftar belum, pakai tumpukan yang sudah
terbukti untuk itu; jowo tidak akan tersinggung.

## Kriteria sebelum produksi (checklist)

Jangan naik ke produksi sebelum semuanya bisa dicentang dengan bukti,
bukan perasaan:

- [ ] Versi jowo dan pustaka sistem dicatat dan dipin (tidak ada rustc/Cargo yang perlu dipin sejak v0.34.0);
      binari dibangun dari sumber yang sama dengan yang diuji.
- [ ] `python3 uji/kabeh.py` dijalankan di mesin build; rangkaian yang
      dilewati dibaca sebabnya (dilewati ≠ lulus). Penjelasan perintah:
      tujuan menjalankan seluruh regresi proyek; hasil yang diharapkan
      ringkasan lulus/gagal/dilewati per rangkaian; kesalahan umum
      adalah menganggap rangkaian yang dilewati (prasyarat hilang,
      mis. PostgreSQL/Wine tidak ada) sebagai lulus.
- [ ] Uji proyek sendiri ada (`uji/*.jowo`, `jowo uji`) dan lulus,
      (`jowo uji` menjalankan berkas uji proyekmu; hasil gagal harus
      menghentikan deploy, bukan diabaikan),
      termasuk jalur galat, bukan hanya jalur senang.
- [ ] Aplikasi diuji di **mesin sasaran sungguhan** (arsitektur,
      pustaka sistem, RAM yang sama) — VM bukan pengganti HP/server
      aslinya.
- [ ] Beban yang diharapkan dicoba sendiri: sambungan bersamaan,
      WebSocket yang menahan thread, login Argon2, dan batas per-IP
      v0.13.0 tidak memotong pengguna sah.
- [ ] Semua perubahan keadaan menuntut sesi + token CSRF; tidak ada
      perubahan keadaan lewat GET; input pengguna hanya masuk SQL
      lewat parameter; keluaran HTML lewat `lolos_html`.
- [ ] Cadangan dibuat **dan pemulihannya diuji** ke mesin/folder lain.
- [ ] Cara menghentikan, memperbarui, dan mengembalikan versi lama
      (rollback) sudah dicoba sekali sebelum dibutuhkan sungguhan.
- [ ] Log menyala, ada yang membacanya, dan kegagalan proses
      diketahui manusia (pemantauan luar), bukan diketahui pengguna
      lebih dulu.
- [ ] Data yang disimpan memang boleh disimpan di tingkat ini
      (lihat "yang belum layak"); sandi hanya sebagai hash (cithakan)
      Argon2id, rahasia tidak ada di kode, log, atau jalur URL.

## Panduan deploy aman (backend kecil)

### Bind lokal + reverse proxy

Pola yang dianjurkan: jowo hanya mendengar di `127.0.0.1`, reverse
proxy tepercaya (mis. Caddy/nginx) yang menghadap jaringan.

```jowo
layani_http_alamat("127.0.0.1", 8080, nangani)
```

- API lama (`layani_http`, `layani_https`, `ngrungokake`) **tetap bind
  `0.0.0.0`** supaya program lama tidak berubah diam-diam. Untuk
  produksi pakai bentuk `_alamat` dan sebut alamatnya eksplisit.
  `0.0.0.0` hanya bila memang sadar membuka ke LAN, dengan firewall.
- Alamat rusak atau port sudah dipakai = proses berhenti dengan pesan
  jelas dan kode keluar 1, tidak pernah diam-diam bind di tempat lain.
- IPv6 (`"::1"`, `"::"`) diterima jalur bind-nya, tetapi **belum diuji
  E2E**; jangan jadikan satu-satunya jalur produksi sebelum kamu uji
  sendiri.
- Parser HTTP menolak baris LF-tunggal (CRLF wajib) dan
  Content-Length/Transfer-Encoding ganda, supaya tafsirnya tidak beda
  dari proxy di depannya. Sejak v0.23.0 keep-alive secara bawaan
  (100 permintaan/sambungan, 5 detik meneng; `Connection: close`
  dihormati, HTTP/1.0 tutup kecuali meminta keep-alive jelas).
  **Klien mentah yang membaca sampai soket tutup harus mengirim
  `Connection: close`** atau membaca `Content-Length`. Contoh
  systemd + Caddy yang cocok API sungguhan ada di
  `uji/fixtures/contoh-lama/produksi_lokal/deploy/`.

### TLS

- Dua pilihan sah: TLS di reverse proxy lalu HTTP polos ke
  `127.0.0.1`, atau `layanan.layani_https_alamat(…)` langsung
  (OpenSSL sistem, TLS >= 1.2, sertifikat/kunci PEM milikmu).
- HTTPS bawaan jowo belum punya HSTS otomatis, SNI, mTLS, atau OCSP.
  Bila butuh HSTS/sertifikat banyak nama, taruh TLS di proxy.
- Sertifikat self-signed hanya untuk uji lokal. Kuki sesi: kirim dengan
  `aman = bener` bila pengguna mengakses lewat HTTPS, termasuk bila
  TLS berhenti di proxy.
- Kunci privat izin 600, milik pengguna layanan, di luar folder
  statis dan di luar repositori. Catat tanggal kedaluwarsa sertifikat;
  jowo tidak memperbaruinya untukmu.

### Pengguna terbatas dan izin berkas

- Jalankan sebagai pengguna sistem khusus yang tidak bisa login,
  bukan root. Port di bawah 1024 urusan proxy, bukan alasan jadi root.
- Folder data (SQLite, unggahan, berkas sesi) izin 700; database dan
  kunci 600. Izin berkas SQLite mengikuti umask, jadi atur sendiri.
  Berkas sesi `atur_berkas_sesi` dibuat 0600 dan menolak berkas lama
  yang bisa dibaca orang lain.
- Folder statis hanya berisi yang memang publik. Berkas tersembunyi
  ditolak 403 (kecuali `.well-known`), tetapi itu jaring pengaman,
  bukan izin menaruh `.env` di sana.

### Rate limit, NAT, dan proxy

Batas per alamat IP menyala secara bawaan di `layani_http*`/
`layani_https*`: **16 sambungan bersamaan dan 600 per menit per IP**,
diperiksa sebelum thread dan jabat tangan TLS; sejak v0.23.0
permintaan berikutnya di sambungan terus juga dihitung di jendela
menit yang sama, jadi keep-alive bukan jalan melewati batas laju.
HTTP yang melampaui dijawab 429 + `Retry-After`; TLS hanya ditutup.
Sambungan melebihi batas server (`http_atur_sambungan_akeh`, bawaan
64, 1..512) dijawab 503 + `Retry-After` untuk HTTP polos. Alamat
diambil dari soket; `X-Forwarded-For` tidak pernah dipercaya.

Akibat yang harus direncanakan:

- **Di belakang reverse proxy semua pengguna terlihat sebagai
  `127.0.0.1`**, jadi batas bawaan menjadi batas seluruh situs.
  Naikkan dengan `atur_wates_sambungan(bebarengan, saben_menit)`
  (1..512 dan 1..1.000.000; tidak bisa dimatikan total) dan lakukan
  rate limit per-IP sungguhan di proxy.
- Banyak pengguna di belakang satu NAT (kantor, sekolah, operator
  seluler) juga berbagi satu IP; ukur dulu sebelum menyalahkan
  pengguna.
- Jendela menitnya tetap, bukan geser: lonjakan sampai dua kali lipat
  di perbatasan jendela masih bisa lolos. Ini peredam penyalahgunaan,
  bukan kuota persis, dan bukan pengganti lockout login (yang belum
  ada — brute force hanya diperlambat Argon2id, kuota 2 hash
  bersamaan, dan batas per-IP ini).

### CSRF dan Origin WebSocket

- Token CSRF terikat sesi: ambil `layanan.tandha_csrf(p)`, taruh di
  isian tersembunyi `tandha_csrf` atau header `X-Tandha-CSRF`, lalu
  periksa `layanan.csrf_bener(p)` di **setiap** POST/PUT/DELETE yang
  mengubah keadaan. Runtime tidak memaksanya; aplikasi yang lupa
  memeriksa tetap rentan. Contoh `uji/fixtures/contoh-lama/layanan_aman` melakukannya
  dan bind `127.0.0.1` secara bawaan.
- Origin WebSocket diperiksa runtime: bila header `Origin` ada, ia
  harus sama dengan `Host` atau diizinkan eksplisit lewat
  `layanan.ngidini_asal_websocket("https://…")` (maksimum 32).
  Tanpa `Origin` diterima (klien bukan browser), jadi pemeriksaan
  sesi di rute WebSocket tetap urusan aplikasi.
- Di belakang proxy, pastikan `Host` asli diteruskan; kalau proxy
  mengganti `Host`, izinkan asal publiknya secara eksplisit, jangan
  matikan pemeriksaannya (memang tidak ada saklarnya).

### Sesi

- Bawaan sesi hanya di memori: restart = semua orang keluar. Itu
  pilihan yang sah dan paling sederhana.
- `layanan.atur_berkas_sesi(jalur)` (opt-in, sekali sebelum melayani)
  membuat sesi awet di berkas 0600 yang hanya berisi hash SHA-256
  token sesi/CSRF, waktu habis, dan pemilik — token mentah tidak
  pernah ditulis. **Satu proses saja**: dua proses di berkas yang sama
  saling menimpa, bukan berbagi. Berkas rusak/kegedean/izin longgar
  adalah galat jelas, bukan diam-diam mulai kosong.

### Unggahan

- Tanpa `http_atur_unggahan`, isi > 1 MiB tetap 413. Bila diaktifkan
  sadar, isi mentah yang lebih besar mengalir ke berkas sementara
  acak 0600 sampai batas byte yang kamu sebut (maks
  2.147.483.648), hanya hidup satu permintaan, dan
  `http_unggahan_simpen` tidak menimpa berkas yang ada. Multipart
  `layanan` tetap memori (maksimum 32 bagian); bagian > 1 MiB jadi
  berkas mentah, bukan bagian. Naikkan tenggat isi
  (`http_atur_wates_wektu`) untuk jaringan lambat, dan sadari tidak
  ada kuota disk total atau pemeriksaan jenis isi.
- Simpan unggahan di folder yang **tidak** dilayani statis, periksa
  jenis isinya sendiri, dan layani kembali sebagai unduhan bila perlu.
  Ekstensi dipertahankan runtime; `.html` unggahan yang dilayani dari
  asal yang sama adalah stored XSS buatan aplikasi sendiri.
- Tidak ada kuota disk: pantau disk, batasi siapa yang boleh
  mengunggah, dan bersihkan berkas lama.

### Cadangan dan uji pulih

- Cadangkan database SQLite dengan cara yang sadar WAL (perintah
  backup SQLite, atau hentikan proses dulu) — menyalin berkas `.db`
  saja saat proses jalan bisa kehilangan isi `-wal`. PostgreSQL
  dengan `pg_dump` (sandi dari `~/.pgpass` 0600, bukan argumen baris
  perintah). Ikutkan folder unggahan dan konfigurasi, bukan folder
  sementara unggahan; kunci TLS dicadangkan terpisah dan terenkripsi,
  atau diterbitkan ulang. Contohnya
  `uji/fixtures/contoh-lama/produksi_lokal/deploy/cadangan.sh`.
- Berkas sesi tidak perlu dicadangkan; kehilangannya hanya membuat
  semua orang login lagi.
- Uji pulih berkala ke folder/mesin lain dan jalankan aplikasinya di
  sana. Cadangan yang belum pernah dipulihkan adalah harapan.

### Logging dan pemantauan

- `atur_cathetan_layanan(bener)` menyalakan satu baris per permintaan
  ke stderr: cara, jalur **tanpa query**, kode respons, milidetik.
  Alamat klien, kuki, header, isi, dan query tidak pernah dicatat.
  Rahasia yang kamu taruh di jalur sendiri (`/setel-maneh/<tandha>`)
  tetap akan terlihat — jangan taruh rahasia di jalur.
- Arahkan stderr ke manajer layanan/log dengan rotasi; jowo tidak
  merotasi apa pun. Catatan ini bukan audit trail: tidak ada identitas
  pengguna di dalamnya.
- Sejak v0.23.0 `http_atur_rupa_cathetan("json")` memberi satu obyek
  JSON per permintaan (waktu, token permintaan buatan server, cara/metode,
  jalur tanpa query, kode, milidetik, byte isi), dan
  `rute_dalan_kahanan`/`rute_dalan_metrik` bisa didaftarkan sadar:
  health 200 selama siap dan 503 sejak berhenti rapi, metrik cacah/
  kode/rata/paling lama/sambungan aktif/ditolak, **tanpa persentil**.
  Health hanya proses ini, bukan basis data. Rute metrik jangan
  dibuka ke internet publik tanpa pemeriksaan sendiri. Pemantauan
  dari luar proses tetap perlu: peringatan bila proses mati/disk
  penuh/sertifikat mau habis.

### Berhenti dan memperbarui

- Sejak v0.23.0 SIGTERM/SIGINT di Unix berhenti rapi: berhenti
  menerima sambungan baru, health jadi 503, sambungan meneng ditutup,
  permintaan yang jalan diselesaikan maks `http_atur_mandheg_rapi`
  (bawaan 10 detik, 0..300); yang masih jalan sesudah itu ditinggal,
  dan sinyal kedua memaksa keluar 130. `TimeoutStopSec` systemd
  harus lebih besar dari batas itu. Ini bukan zero-downtime deploy:
  satu proses tetap berhenti sebelum yang baru hidup.
- Perbarui dengan urutan: cadangan → bangun versi baru di samping yang
  lama → `jowo uji` + uji asap di port lain → tukar → simpan binari
  lama untuk rollback. Perbarui juga pustaka sistem (OpenSSL, SQLite,
  libargon2, WebKitGTK); jowo menautkannya, tidak membundelnya.
- PostgreSQL punya `pg_migrasi` sejak v0.23.0 (urut naik, tabel
  `jowo_migrasi`, SHA-256, advisory lock, idempoten, isi berubah/tertinggal
  ditolak), tetapi hanya maju: tidak ada migrasi turun, jadi binari
  lama harus tahan skema lebih baru atau rollback binari saja tidak
  cukup. SQLite tetap tanggung jawab aplikasi. Uji migrasi di salinan
  cadangan. Alamat PostgreSQL hanya dari `JOWO_DATABASE_URL`/
  `DATABASE_URL` di berkas pangaturan 0600; TLS-nya urusan DSN libpq
  dan belum E2E di proyek ini.

## Kompatibilitas dan versi

- jowo masih pra-1.0. Anggap tiap rilis bisa mengubah perilaku yang
  didokumentasikan; pin versi, baca perubahan, kompile ulang, dan uji
  ulang aplikasimu tiap naik versi. Alias lawas deprecated boleh
  dibuang paling cepat v1.0 (SPESIFIKASI.md §13).
- Binari hasil kompile tidak membawa runtime jowo terpisah, tetapi
  program `layanan`/`pandeleng`/`webkit` bergantung pustaka sistem
  Linux native dengan SONAME persis; mesin penerima harus punya
  prasyaratnya (README). Mengompile tidak butuh rustc sejak v0.34.0.
- Belum ada registry paket: modul adalah berkas `.jowo` lokal —
  folder pengimpor, `JOWO_DALAN`, path kutip, atau pustaka baku
  `pustaka/` v0.20.0. Dependensi yang kamu salin adalah kode yang
  kamu tanggung sendiri, dan `JOWO_DALAN`/`JOWO_PUSTAKA` menunjuk
  kode tepercaya yang dikompile masuk ke programmu.

### Perubahan perilaku v0.13.0 yang bisa terasa

- **Rate limit per-IP menyala secara bawaan** (16 bersamaan,
  600/menit). Uji beban lama dan pengguna di belakang satu
  NAT/proxy bisa kena 429 (TLS: sambungan ditutup) sampai
  `atur_wates_sambungan` disetel.
- **Origin WebSocket diperiksa secara bawaan**: browser lintas asal
  yang dulu lolos kini ditolak sampai `ngidini_asal_websocket`
  dipanggil. Tanpa `Origin` tetap diterima.
- **Baris HTTP LF-tunggal ditolak 400** (CRLF wajib). Klien tulisan
  tangan yang malas akan ketahuan.
- **Berkas statis > 64 MiB dijawab 413** dan yang dilayani
  di-streaming sepotong-sepotong, tidak lagi dibaca utuh ke memori.
- `Expect: 100-continue` dijawab **sesudah** ukuran/bentuk body
  divalidasi, bukan sebelumnya.
- Kegagalan soket (`ngrungokake*`, `nampa`, `sambung`) menghasilkan
  sambungan rusak yang bisa diperiksa `sambungan_bener(s)`, bukan
  panic; sebabnya ke stderr. Server yang gagal bind atau memuat
  sertifikat berhenti dengan kode 1 dan pesan jelas. Program lama yang
  mengandalkan panic untuk berhenti harus kini memeriksa
  `sambungan_bener` sendiri.
- Kompiler menolak yang dulu bisa membuatnya macet/ambruk: sarang
  ekspresi > 200 tingkat, blok > 100, tipe > 64, rantai impor > 128,
  > 4096 modul, berkas > 8 MiB atau total sumber > 32 MiB, dan literal
  `pecahan` yang melampaui f64 (dulu bisa jadi `inff64` di kode
  bangkitan). BOM UTF-8 di awal berkas kini diterima; pesan galat
  dibatasi panjangnya dan dibersihkan dari karakter kontrol.
- Contoh `layanan_aman` kini bind `127.0.0.1` secara bawaan
  (`ALAMAT_JOWO` untuk mengubah) dan menuntut token CSRF di rute yang
  mengubah keadaan. API server lama sendiri tetap `0.0.0.0`.
- Catatan layanan tetap mati secara bawaan; sesi tetap memori saja
  sampai `atur_berkas_sesi` dipanggil. Keduanya opt-in supaya keluaran
  dan perilaku program lama tidak berubah diam-diam.

### Perubahan perilaku v0.17.0 yang bisa terasa

- **GUI native adalah permukaan baru, program lama tetap jalan.**
  Induk widget kini jendela atau wadah; GUI lama yang menumpuk semua
  di jendela tidak berubah. Belum grid, edit sel tabel di tempatnya,
  pintasan menu, saringan dialog, atau callback cekelan/closure.
- **`rapikake`/`peling` hanya alat kode.** Formatter konservatif
  token/baris (baris panjang tidak dipecah, berkas tidak sah tidak
  ditimpa); linter hanya sintaks per berkas, bukan pengganti kompile
  atau uji. `--kenceng`/`--priksa` boleh di CI, tetapi jangan jadikan
  linter bersih sebagai bukti keamanan.
- **`--ikon` tidak membuat ikon berkas ELF.** Yang ada ikon
  jendela/taskbar dari PNG tertanam + launcher `.desktop` berjalur
  mutlak (`Terminal=false`, kategori `Utility`); folder yang dipindah
  butuh kompile ulang. Native saja, wajib `-o`. Kunci cache memuat
  versi `jowo`, jadi entri v0.16.0 tidak dipakai lagi.

### Perubahan perilaku v0.18.0 yang bisa terasa

- **Tab/gambar/grafik adalah permukaan baru, program lama tetap
  jalan.** `nalika_owah` kini juga menerima tab. Grafik satu seri,
  8 warna tetap, maks 1024 titik, tanpa tooltip/zoom/klik; gambar
  statis PNG/JPG lokal saja dan tidak responsif sendiri; tab tanpa
  tombol tutup/ikon/susun ulang.
- **Program `pandeleng` kini menautkan `libcairo.so.2`** secara
  eksplisit, termasuk program GUI lama yang tidak memakai grafik —
  runtime-nya satu. Di Ubuntu/Debian `libcairo2` dependensi paket
  `libgtk-3` sendiri, jadi mesin yang sudah bisa menjalankan GUI
  v0.17.0 tidak perlu memasang apa pun; mesin tanpa GTK3 tetap gagal
  jelas. Program tanpa GUI tidak kena tautan GTK/Cairo, GUI tidak
  menautkan WebKit. Kunci cache memuat versi `jowo`, jadi entri
  v0.17.0 tidak dipakai lagi.

### Perubahan perilaku v0.19.0 yang bisa terasa

- **Pustaka baru adalah permukaan baru, program lama tetap jalan.**
  Parser JSON lama, API byte lama (`aksara`/`potong_tulisan`/`dawa`),
  dan GUI lama tidak berubah. `json`/`tanggal`/`unicode` ketat: `utuh`
  ke `pecahan` galat tipe, bukan adaptasi API lama.
- **`tanggal.saiki()` mengikuti mesin.** Lokal dari libc/`TZ`/tzdata;
  proot sering UTC bila `TZ` belum diatur, dan tidak ada zona bernama
  di API. Tetapkan `TZ` di mesin produksi dan uji di sana; jangan
  mengandalkan zona dari mesin perakit. `tambah_dina` 24 jam tetap.
- **`proses` bukan sandbox dan memblokir.** Tanpa shell dan berbatas,
  tetapi program anak seizin pengguna, hasil terakhir per thread, dan
  di Unix anak tidak menerima Ctrl+C terminal. Editor membeku selama
  alatnya jalan, stdin program kosong, keluaran tidak streaming.
  Kunci cache memuat versi `jowo`, jadi entri v0.18.0 tidak dipakai
  lagi.

### Perubahan perilaku v0.22.0 yang bisa terasa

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
| `layanan` | HTTPS, SQLite, WebSocket, multipart, sesi, CSRF, sandi | OpenSSL + SQLite + Argon2 Linux native |
| `webkit` | browser dan pembungkus desktop WebKitGTK | WebKitGTK 4.1 Linux native; terpisah karena berat, terutama di proot |

Berkas, lingkungan, dan argumen tetap fungsi bawaan global
(`waca_berkas`, `nulis_berkas`, `sakubeng`, `argumen`, dan
kawan-kawannya), bukan modul. Konkurensi (ulir/thread + async) juga tetap
sintaks dan tipe global. SQLite sengaja tidak dimasukkan ke `data`:
runtime-nya satu paket dengan OpenSSL dan Argon2 di `layanan`, jadi
`data` tetap bisa statis dan jalan di HP tanpa pustaka sistem itu.
`webkit` sengaja terpisah dari `web` dan `gui` karena WebKitGTK
berat di proot. **Mode jendela situs belum ada di v0.22.0** —
ditunda, bukan diam-diam dijanjikan; situs dibuka di browser, dan
jendela desktop memakai `gui` native atau pembungkus `webkit` yang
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
internet publik**; batas produksinya di dokumen ini (PRODUKSI.md).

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
seluruhnya Jowo, dan bukan 100% Rust.

- **Tingkat produksi tidak berubah.** `web.rute_mlaku` HTTP polos
  di runtime yang sama: bind lokal eksplisit, lokal atau di
  belakang proxy tepercaya yang mengakhiri TLS, bukan internet
  publik dan bukan bind terbuka apa adanya. TLS belum digabung ke
  `rute_mlaku`; sesi/CSRF/SQLite tetap opt-in lewat `layanan` dan
  CSRF tetap diperiksa aplikasi sendiri di tiap POST yang mengubah
  keadaan. Contoh absensi tanpa masuk/sesi/CSRF jangan dibuka ke
  jaringan. `pustaka/` utuh, termasuk paket modul utama dan
  `lawas/` (yang sebagian tetap bahan `web`/`data`/`sistem`), adalah
  kode yang dikompile masuk program: pin dan jaga bersama binari `jowo`
  seperti rantai pasok lain.

### Perubahan perilaku v0.21.0 yang bisa terasa

- **Framework situs bukan server baru dan bukan tingkat baru.**
  `situs` jalan di parser, batas (isi 1 MiB, header 16 KiB, 64
  sambungan, per-IP), catatan, dan statis runtime `http` lama; semua
  syarat backend kecil di atas dan checklist di bawah tetap berlaku
  persis. Bind lokal eksplisit di kode (`situs.mlaku("127.0.0.1",
  8765)`), TLS belum digabung ke `mlaku` — untuk HTTPS pakai
  `layanan.layani_https_alamat` dengan handler sendiri atau proxy
  tepercaya yang mengakhiri TLS. Jangan buka contoh absensi (tanpa
  masuk/sesi/CSRF, data JSON satu berkas) ke jaringan apa adanya.
- **Header keamanan bawaan bisa memotong yang dulu jalan.** CSP
  `situs` memblokir naskah/gaya/font/sambungan luar, pigura, obyek,
  dan formulir ke luar; halaman yang mengandalkan CDN tidak akan
  jalan di bawahnya. CSP mengizinkan gaya/naskah di dalam halaman
  (tanpa nonce), jadi ia bukan tameng XSS: yang memblokir XSS escape
  `html`/`javascript`, dan `mentah_ora_aman`, `anak`/`tabel_html`
  berisi data mentah, atau `situs.kaca` berisi HTML rakitan sendiri
  tetap tanggung jawab aplikasi. `html` API tulisan, bukan tipe
  `Html`; `javascript` bukan transpiler.
- **Catatan situs bawaan menyala** (runtime lama bawaan mati): cara,
  jalur tanpa query, kode, milidetik ke stderr. Rahasia di jalur
  sendiri tetap terlihat; matikan dengan `situs.atur_cathetan(salah)`
  bila log-nya tidak dikelola. Rute persis sama/pola rusak ditolak
  `salah` saat didaftarkan — periksa nilai baliknya, jangan abaikan
  diam-diam. Sesi/CSRF/SQLite tetap opt-in lewat `layanan` di handler
  dan CSRF tetap harus diperiksa aplikasi sendiri di tiap POST yang
  mengubah keadaan.

### Perubahan perilaku v0.20.0 yang bisa terasa

- **Binari `jowo` kini satu paket dengan folder `pustaka/`.** Pustaka
  baku terpisah, saat itu satu berkas `.jowo` per modul (sejak
  v0.1.3 paket modul utama ber-`utama.jowo` plus `lawas/`, resolver
  eksplisit tanpa fallback datar) di samping binari
  (atau `JOWO_PUSTAKA`); binari yang disalin sendirian gagal dengan
  galat jelas saat mengimpor modul baku, bukan diam-diam memakai
  salinan tertanam. Perbarui dan pin keduanya bersama, dan jaga
  `pustaka/` seperti kode lain yang kamu kompile: berkasnya
  benar-benar dibaca kompiler dan fungsi/konstantanya masuk ke
  program, jadi `pustaka/` yang bisa ditulis pihak lain adalah
  permukaan rantai pasok, sama seperti `JOWO_DALAN` dan
  `JOWO_PUSTAKA` di lingkungan perakit. Tetapkan env itu sendiri di
  mesin perakit, jangan warisi dari lingkungan yang tidak kamu
  kendalikan.
- **Kebutuhan jalan program hasil kompile tidak ikut berubah.**
  Runtime Rust yang
  dipakai tetap disisipkan codegen dan jadi satu binari, jadi mesin
  penerima tidak butuh `pustaka/` maupun `rustc`; prasyarat sistem
  lama (GTK3/WebKitGTK/OpenSSL/SQLite/Argon2, ffmpeg/Node) tetap
  persis. Runtime native juga tidak jadi Jowo: extension
  internal `_gui`/`_socket`/dan seterusnya di balik berkas pustaka,
  hanya boleh diimpor dari pustaka baku.
- **Nama modul baku dipesan, bukan bisa ditimpa.** Beda sadar dari
  Python: `nganggo tanggal` selalu modul baku, dan
  `tanggal.jowo`/`layanan.jowo`/`http.jowo` di folder pengimpor atau
  `JOWO_DALAN` tidak pernah menimpanya dan tidak pula ditolak —
  program lama yang foldernya kebetulan berisi berkas senama seperti
  itu tetap jalan, dan folder `JOWO_DALAN` tidak bisa menyusupkan
  pengganti pustaka baku. Berkas lokal senama hanya bisa diimpor
  lewat path kutip (`nganggo "tanggal.jowo" dadi tanggal`); yang
  tetap harus dijaga adalah `pustaka/`/`JOWO_PUSTAKA` itu sendiri, di
  butir pertama di atas. Untuk nama bukan baku, `<nama>.jowo` dan
  `<nama>/utama.jowo` sekaligus di folder lokal/`JOWO_DALAN` yang
  sama galat rancu. Impor kutip lama dan nama global lama
  (`layani_http`, `sambung`, dan seterusnya) tetap jalan; `socket`/
  `http` hanya pintu modul ke runtime, batas, dan pengerasan yang
  sama, bukan server baru dan bukan bukti keamanan baru. Bebarengan
  (ulir/thread + async) tetap sintaks/tipe global, bukan modul.

### Perubahan perilaku v0.16.0 yang bisa terasa

- **Hansip NLL, bukan leksikal** (nama Hansip sejak v0.1.1). Program yang dulu ditolak
  karena pinjam belum akhir blok kini umumnya diterima; yang tetap
  ditolak adalah tabrakan sungguhan (dan konflik di dalam satu
  pernyataan, karena liveness berbutir pernyataan). Bacaan field (perangan)
  biasa tetap salinan; `pindhah(u.perangan)` baru dan eksplisit.
  Kompile ulang dan uji ulang aplikasimu seperti biasa — pemeriksa
  yang lebih longgar bukan alasan melewatkan uji.
- **Ulir/async adalah permukaan baru.** Saluran tanpa batas (belum
  backpressure), kunci tidak reentrant, executor satu thread yang
  bisa dimacetkan kode pemblokir, dan TCP nonblocking polling 2 ms.
  Server HTTP/`layanan` tidak berubah dan tetap thread-per-koneksi;
  jangan pindahkan backend produksi ke TCP async baru hanya karena
  ada. Kunci cache memuat versi `jowo`, jadi entri v0.15.0 tidak
  dipakai lagi.

### Perubahan perilaku Jowo v0.2.0 yang bisa terasa

- **Rename final Wojo menjadi Jowo** (keputusan pemilik 17 Desember
  2026; *Jowo, ditempa kaya wojo*): perintah `jowo`/`jowo.exe`,
  editor `jowo-editor`, proyek `jowo.proyek`, env `JOWO_*`, cache
  `jowo`, MIME `text/x-jowo`, ikon J baja berpamor, API
  `warnani_jowo`; Hansip dan linter J001–J010 tetap. Sintaks/modul/API
  selain nama tidak berubah dari Wojo v0.1.5, dan v0.2.0 **belum lepas
  Rust** (RENCANA-LEPAS-RUST.md) serta belum terbukti di HP.
- **Kompatibilitas terlabel, bukan nama aktif:** env `WOJO_*` fallback
  bila `JOWO_*` tidak disetel; `wojo.proyek`/`jawa.proyek`/
  `jawac.proyek` ditolak dengan migrasi `piranti/migrasi-jowo.py`;
  cache lama hanya dibersihkan subfolder kompile-nya; kelas CSS
  `wojo-*`/`jawa-*`/`jawac-*` alias `jowo-*`; marker desktop lama
  dikenali untuk ditimpa; config `browser-wojo` dan profil WebView2
  `wojo` dipindah hanya bila tujuan `browser-jowo`/`jowo` belum ada;
  `trapan-wojo`/`window.wojo` alias; cookie `sesi_wojo` dan header
  `wojo-sesi-1` dibaca lalu ditulis `sesi_jowo`/`jowo-sesi-1`; tabel
  `wojo_migrasi` diganti nama `jowo_migrasi` bila hanya yang lama ada
  dan gagal jelas bila keduanya ada. Kontrak persisnya di
  catatan rilis versi itu.
- Paket/skrip Wojo dan Jawascript lama jangan dipakai untuk v0.2.0;
  binari dan `pustaka/` wajib satu versi. Tingkat produksi di bawah
  tidak naik karena rename ini.

### Perubahan perilaku v0.15.0 yang bisa terasa

- **Kata kunci `iki` dan `fungsi`.** Sumber yang masih memakai
  `ayo`, `kriya`, atau `fungsi` tidak dikompile lagi: galatnya menyebut
  pengganti dan berkas:baris:kolom, dan
  `piranti/migrasi-tembung-kunci.py --tulis berkas.jowo ...` memigrasikannya
  (flag `--tulis` berarti hasil migrasi ditulis kembali ke berkas;
  tanpa flag itu alat hanya melaporkan; kesalahan umum: nama lokal
  `iki`/`fungsi` yang tabrakan harus diganti sendiri dulu)
  tanpa menyentuh tulisan/komentar. Nama lama `iki`/`fungsi`
  tabrakan dan ditolak alat migrasi sampai diganti sendiri. Binari
  lama yang sudah terkompile tidak berubah; yang pecah hanya
  mengompile ulang sumber lama tanpa migrasi. Kunci cache memuat versi
  `jowo`, jadi entri v0.14.0 tidak dipakai lagi.
- **Berkas bawaan/aset (gawan)** `wadhah_gawan`/`dalan_gawan`: contoh beraset
  menemukan asetnya walau binari dipindah dan cwd lain, asal gawannya
  masih ada di letak relatif yang disebut README; berkas bawaan itu bukan berkas
  yang ditanam di binari.

### Perubahan perilaku v0.14.0 yang bisa terasa

- **Nama binari `jowo`** (v0.14.0: `jawa`, bukan `jawac` lagi; Wojo
  v0.1.0–v0.1.5: `wojo`; Jowo v0.2.0: `jowo`). Skrip yang memanggil
  `./jawac`, `./jawa`, atau `./wojo` harus diubah. Berkas proyek
  `jowo.proyek`; `wojo.proyek`/`jawa.proyek`/`jawac.proyek`
  lama ditolak — migrasikan dengan `piranti/migrasi-jowo.py`. Kelas
  CSS GTK kini `jowo-*` dengan alias lama `wojo-*`, `jawa-*`, dan
  `jawac-*`,
  jadi gaya.css lama tetap jalan.
- **`jowo berkas.jowo` menjalankan langsung**, bukan lagi mengompile
  jadi `./berkas`. Untuk binari deploy pakai `-o` atau `jowo bangun`.
  Jalur langsung/`-c`/REPL saat itu kompile lewat `rustc` (riwayat v0.14.0;
  termasuk cache hit) — bukan interpreter, dan bukan cara melayani
  produksi.
- Bacaan field/referensi/dereferensi non-Copy adalah salinan;
  `tambah` menerima `&owah dhaptar`; tipe unit disebut `kosong`;
  variabel lokal menang dari fungsi/bawaan senama. Tangkapan cekelan/closure
  adalah salinan saat dibuat, bukan alias hidup.

## Sisa risiko (ringkas; rinciannya di AUDIT-KEAMANAN.md)

- Audit internal saja; fuzzing kompiler deterministik ada, tetapi
  belum ada fuzzing runtime jaringan jangka panjang, uji penetrasi,
  atau tinjauan FFI oleh pihak lain. FFI manual: salah tanda tangan di
  platform lain adalah undefined behavior, bukan galat rapi.
- Belum ada lockout login/MFA/reset sandi, sesi antar-proses,
  HTTP/2/epoll (satu thread per sambungan), paket .deb/Docker, bukti
  jalan lama dan beban HP, TLS PostgreSQL E2E, persentil metrik,
  health gantungan luar, HSTS/SNI/mTLS, kuota disk unggahan, atau
  heartbeat WebSocket. WebSocket diam tetap bisa memenuhi batas
  sambungan sampai timeout. FFI libpq manual v0.23.0 juga belum
  diaudit independen.
- Sandbox bubblewrap WebKitGTK mati. Hasil selidik v0.13.0: sandbox
  itu opt-in di WebKitGTK dan menuntut user namespace yang beres; di
  lingkungan seperti proot aplikasi bisa abort, bukan degrade. Karena
  itu jalurnya adalah **opt-in eksplisit nanti**, bukan dinyalakan
  otomatis — dan jangan nyalakan paksa di proot. Sampai itu ada,
  Browser Jowo bukan browser utama untuk web tidak tepercaya.
- Bahasa belum punya registry, HRTB/GAT/blanket impl/specialization/
  supertrait/const generics, metode/closure async, executor banyak
  thread, connect/berkas async, backpressure, iterator malas,
  `FnMut`, atau makro; ownership/lifetime masih terbatas
  (liveness berbutir pernyataan, belum lifetime bernama).
  Runtime
  ulir/thread + async v0.16.0 baru, hanya std Rust tanpa `unsafe Send` palsu,
  tetapi belum diaudit independen atau diuji beban lama. Cekelan
  menangkap salinan, dan callback API runtime tetap fungsi
  bernama.
- Cache kompile belum berbatas ukuran otomatis dan foldernya
  harus milik pengguna sendiri (hash entri mendeteksi kerusakan,
  bukan penyerang yang bisa menulis folder itu); untuk deploy, kompile
  jelas dengan `-o`/`jowo bangun`, jangan layani dari cache.
- IPv6 belum E2E; v0.17.0/v0.18.0/v0.19.0 belum di HP sungguhan maupun
  Wayland, dan v0.20.0 sampai v0.23.0 belum di HP sungguhan
  (v0.16.0 sudah, 8/8); Windows belum untuk
  pustaka native. Beban sungguhan aplikasimu belum diukur siapa pun
  selain kamu.

### Perubahan perilaku v0.23.0 yang bisa terasa

- Terus-sambung bawaan (di atas): klien mentah baca-sampai-tutup harus
  `Connection: close`; `http_atur_terus_sambung(1, 5)` mengembalikan
  perilaku satu permintaan per sambungan. Probe kosong kini diam.
- SIGTERM/SIGINT tidak lagi membunuh di tempat; program yang
  mengandalkan mati seketika harus tahu putaran melayani kembali
  sesudah berhenti rapi, dan sinyal kedua keluar 130.
- Tenggat lama satu 30 detik menjadi per fase: header 10 detik, isi
  30 detik. Klien yang sangat lambat mengirim header kini diputus 408
  lebih cepat; atur `http_atur_wates_wektu` bila sah.
- Kelebihan sambungan HTTP dijawab 503, bukan antri diam di putaran
  terima. Batas laju per-IP menghitung permintaan keep-alive.
- Isi > 1 MiB tetap 413 kecuali `http_atur_unggahan` diaktifkan;
  respons kini membawa `X-Request-Id` buatan server.
- `layanan` tidak berubah prasyaratnya: libpq hanya di-`dlopen` saat
  `pg_*` pertama, jadi program SQLite lama tidak tiba-tiba butuh
  `libpq5`.

## Kesimpulan

v0.23.0 (produksi besar tahap 1: server keep-alive/berhenti rapi/
unggahan mengalir/log JSON/metrik/health dan PostgreSQL pool+migrasi;
VM saja, HP belum, bukan otomatis layak internet publik skala besar/
uang/kesehatan), v0.22.0 (7 modul utama; VM saja), v0.21.0 (framework situs lokal `html`/`css`/`javascript`/`situs`; VM
saja, HP belum), v0.20.0 (modul `pustaka/` seperti Python, `socket`/`http`; teruji
awal, HP belum), v0.19.0 (json/tanggal/unicode/proses/editor GTK3; VM saja),
v0.18.0 (tab/gambar/grafik Cairo; VM saja), v0.17.0 (GUI native GTK3,
formatter/linter, ikon Linux; VM saja),
v0.16.0 (NLL, generic/trait, ulir/thread + async; terverifikasi di HP 8/8 untuk
yang diuji), v0.15.0 (kata kunci
`iki`/`fungsi`, berkas bawaan/aset; terverifikasi di HP 10/10 untuk
yang diuji) dan v0.14.0 (CLI langsung, REPL, fitur bahasa) tidak
mengubah tingkat
ini; v0.13.0 menutup alasan-alasan paling jelas untuk menolak produksi
kecil — kompiler yang bisa macet/ambruk oleh masukan rusak, bind yang
selalu terbuka, tanpa rate limit, tanpa CSRF/Origin, sesi yang selalu
hilang, statis utuh di memori — dan memberi alat proyek, uji, dan satu
perintah regresi untuk membuktikan ulang semuanya. Itu membuat CLI,
desktop lokal, dan backend kecil satu proses di belakang proxy
tepercaya atau LAN dengan bind lokal **layak produksi pada tingkatnya**,
dengan checklist di atas. Di atas tingkat itu, daftar "belum" masih
nyata, dan dokumen ini akan berubah hanya bila buktinya berubah.


## Catatan v0.24.0

v0.24.0 menambah GUI lengkap (`gui` 156 API), proses latar `sistem`,
galeri GUI, dan editor banyak tab, teruji VM/Xvfb
(`uji/gui_lengkap_e2e.py` 148/148, `uji/editor_e2e.py` 194/194);
HP sungguhan dan Wayland belum. Itu daya ungkap desktop dan
permukaan runtime GTK/proses baru, **bukan** bukti keamanan atau
produksi server baru: tingkat layak dan yang masih kurang di atas
tidak naik karenanya. Proses latar bukan sandbox dan batas waktunya
baru ditindak saat diperiksa pemanggil; drag-drop hanya menerima
berkas lokal dan runtime tidak membuka/menyalin berkasnya.
Notifikasi/tray tidak ada. Paket .deb ARM64 kompiler+editor ada
sejak v0.23.0; Docker, audit independen, dan bukti HP tetap kurang.

## Catatan Wojo v0.1.1 "Hansip"

v0.1.1 menamai gerbang sebelum binari **Hansip** (pemuat sintaks/modul,
nama/impor+tipe, ownership/pinjam, codegen in-memory, peringatan
bocor; inti `src/hansip.rs`, pesan `src/bosok.rs`; SPESIFIKASI §12a),
menambah `jowo hansip` berkas/proyek/stdin untuk memeriksa tanpa
binari, `rustc`, dan cache, dan menjelaskan galat kode dengan
`Bosok! Kode mu bosok!` plus lokasi, cuplikan, Sebabe, dan Ndandani.
Galat lingkungan bukan Bosok, dan galat sisa `rustc` tetap
ditampilkan. Peling bocor Hansip hanya pola wadah di `nalika
bener` yang dibatasi persis di SPESIFIKASI §12a: **bukan jaminan semua bocor
terdeteksi** — Rust pun tidak menjamin bebas bocor — jadi program
yang jalan lama tetap wajib diuji dan dipantau memorinya di mesin
sasaran, dan checklist di atas tidak berkurang. Ini perbaikan
penjaga dan pesan galat, **bukan** bukti keamanan, beban, atau
produksi baru: tingkat layak di atas tidak naik karenanya, angka pohon v0.1.1 di
catatan rilis versi itu (paket final terpisah, tidak diklaim
terverifikasi di sini), angka lama tetap angka rilis lamanya, dan
v0.1.1 belum diuji di HP
sungguhan maupun PC Windows sungguhan.

## Catatan Wojo v0.1.2 (cache gaya CSS)

Uji beban loopback v0.1.1 menemukan halaman HTML biaya CPU terbesar,
dan audit kodenya menunjukkan sebab persisnya bukan hanya rakitan
`css_gaya`: `html_kaca` memindai CSS byte demi byte untuk mengganti
`</`, dan `dawa(*s)` di codegen menyalin seluruh tulisan tiap
panggilan, jadi loop itu menyalin CSS-nya tiap byte. v0.1.2
memperbaiki ketiganya tanpa mengubah API atau satu byte keluaran:
badan gaya 4.617 byte yang sama untuk semua tema/warna di-cache di
satu `OnceLock` per proses (tanpa kunci, tanpa masukan pengguna,
header `:root` kecil tetap dirakit), pemindaian `</` memakai
pencarian tulisan runtime bila needle-nya tidak ada, dan `dawa(*s)`
tidak menyalin lagi. Buktinya `uji/cache_css_e2e.py` dengan baseline
byte v0.1.1, 64 panggilan pertama bersamaan, dan 30.000 tema/warna
berbeda yang tidak menumbuhkan cache.

Benchmark sesi yang sama (loopback VM bersama, **bukan**
internet/HP/server sungguhan; seluruh perbaikan cache + jalur
cepat `</` + `dawa`, bukan cache saja): closed-loop 32 median
1.527,6 menjadi 5.242,55 permintaan/detik (3,43x), 5.000
pengunjung/30 detik CPU per permintaan 2,67x lebih kecil dan p95
2,61 menjadi 1,01 ms, 10.000/40 detik CPU per permintaan 2,70x
lebih kecil, semua respons beban 200 dengan isi sah. Rasio p95
35,7x saat v0.1.1 jenuh jangan dikutip sebagai percepatan umum.
Jujur soal tingkatnya: ini **bukan** kenaikan tingkat produksi;
batas 512 sambungan, satu thread per
sambungan, belum epoll/HTTP2, satu proses, SQLite satu penulis, dan
seluruh checklist di atas tetap berlaku. CSS tetap tertanam di tiap
halaman, jadi byte jaringan tidak berkurang — yang hilang biaya CPU
merakit dan memindainya. Tautan stylesheet terpisah tidak dibuat di
rilis ini. v0.1.2 belum diuji di HP sungguhan maupun PC Windows
sungguhan; rincian di catatan rilis versi itu.

## Catatan Wojo v0.1.4

v0.1.4 tidak menaikkan tingkat produksi server: fungsi `njero`
`gui`/`webkit`/`webview2`, komponen GUI, `native/`, browser Windows
`webview2` eksperimental (belum PC/Runtime sungguhan), dan paket
Windows allowlist. Delapan modul utama, 27 berkas `.jowo`; `layanan`
tetap Linux saja dan ditolak jelas di Windows, contoh produksi
Linux tidak ikut zip Windows. Batas 512 sambungan, satu thread per
sambungan, belum epoll/HTTP2, satu proses, HTTP lokal/proxy
tepercaya, dan seluruh checklist di atas tetap berlaku. v0.1.3 dan
v0.1.4 belum di HP sungguhan (v0.1.2 lancar); rincian
catatan rilis versi itu.

## Catatan Wojo v0.1.5

v0.1.5 tidak menaikkan tingkat produksi server: Win32 121/156, editor
yang sama di Wine, empat API jalur `sistem`, dan Job Object proses
Windows. `layanan` tetap Linux saja dan ditolak jelas di Windows;
batas 512 sambungan, satu thread per sambungan, belum epoll/HTTP2,
satu proses, HTTP lokal/proxy tepercaya, dan seluruh checklist di
atas tetap berlaku. Bukti Windows cross-compile + Wine, bukan
PC; v0.1.3/v0.1.4/v0.1.5 belum di HP sungguhan (v0.1.2
lancar). Rincian catatan rilis versi itu.

## Catatan Jowo v0.2.0

Rename final dari Wojo v0.1.5; tidak menaikkan tingkat produksi
server dan tidak membuktikan HP/PC/internet. Batas 512
sambungan, satu thread per sambungan, belum epoll/HTTP2, satu proses,
HTTP lokal/proxy tepercaya, `layanan` Linux saja, Win32 121/156
dengan 35 gagal jelas, `webview2` eksperimental, kompile `.jowo` baru
masih butuh `rustc`, dan seluruh checklist di atas tetap berlaku.
Kompatibilitas nama lama terlabel di bagian perubahan perilaku
v0.2.0 di atas; rincian catatan rilis versi itu.

## Catatan v0.3.0–v0.5.2 (backend asli dan FFI)

v0.3.0 (backend asli ELF Linux subset inti), v0.4.0 (runtime/FFI
Linux), v0.5.0 (backend asli PE Windows), v0.5.1 (perbaikan
pemuatan DLL pengguna di samping `.exe`) **tidak menaikkan tingkat
produksi** di dokumen ini. Backend asli baru subset inti + FFI +
sebagian `gui` Win32; `layanan`/`webkit`/`webview2` dan `gui` di
luar subset ditolak jelas dan tidak jatuh diam-diam ke backend Rust.
Backend Rust lama (riwayat ≤v0.33.0) dulu bawaan untuk fitur penuh dan tetap membutuhkan
`rustc`. `layanan` tetap Linux native saja; Windows untuk `layanan`
belum ada, jadi backend produksi kecil di atas tetap pola Linux di
belakang proxy tepercaya/LAN dengan bind lokal.

Bukti v0.3.0–v0.5.2 adalah VM/Xvfb/qemu/Wine, ditambah laporan
pemilik bahwa kompile backend asli dan FFI konsol berhasil di
HP-nya pada v0.5.0 (keluaran `42 9 true`), sedangkan
`sqlite3.dll` di samping `.exe` saat itu gagal dimuat karena bug
yang diperbaiki v0.5.1. Perbaikan v0.5.1 sendiri belum terbukti di
HP/PC Windows sungguhan. FFI (`njero`) menjalankan kode
pustaka luar dengan hak proses yang sama — bukan sandbox — jadi
DLL/pustaka yang dimuat harus tepercaya dan folder `.exe` tidak
boleh bisa ditulis pihak lain. Rincian
catatan rilis versi itu dan
[WINDOWS.md](WINDOWS.md).

## Catatan Jowo v0.21.0 (fondasi server publik)

v0.21.0 menaikkan fondasi server backend asli Linux: epoll +
nonblocking, worker proses banyak inti SO_REUSEPORT, batas
sambungan 1..10000 per worker (bawaan 64), DNS/IPv6 nyata,
antrean tulis backpressure, berkas statis sendfile, wangsulan
mili chunked, mandheg rapi/health/metrik/log tetap. Angka
loopback VM dan keterbatasan di dokumentasi/24-server-publik.md
dan catatan rilis versi itu. Ini fondasi terukur, bukan klaim
internet publik skala besar: HTTP/2, TLS otomatis ACME, sesi
bersama antarproses, load balancer/operasi, soak berhari-hari,
dan bukti HP/PC Windows/internet belum ada. Windows tetap
1 worker WSAPoll tanpa IOCP. Checklist produksi di atas tetap
berlaku sebelum membuka server ke jaringan.

## Catatan Jowo v0.22.0 (server publik lanjutan)

v0.22.0 melanjutkan fondasi v0.21.0: HTTP/2 h2/h2c, TLS
SNI/ALPN/rotasi, ACME HTTP-01/TLS-ALPN-01, penyimpanan
bersama SQLite WAL/PostgreSQL (sesi/CSRF/cache/antrean/
wates/lockout/TOTP/reset), WebSocket event heartbeat,
statis ETag/Range/pra-kompresi, CORS/CSP/HSTS, proxy
tepercaya, Prometheus/readiness, konfigurasi berkas,
rahasia lingkungan/berkas 0600, log rotasi, dan contoh
deploy systemd/Docker/Nginx/Caddy/HAProxy. Rincian dan
keterbatasan di dokumentasi/25-server-publik-lanjutan.md
dan catatan rilis versi itu; contoh jalan di
contoh-server-publik-lanjutan/. Suite VM: lanjutan 59/59,
tls_acme 38/38 melawan CA uji lokal, bersama 56/56,
fondasi 29/29. Ini bukan klaim internet publik skala
besar: HP/PC Windows/internet sungguhan/Let's Encrypt
produksi belum terbukti, soak berhari-hari dan audit
independen belum ada, Windows tetap 1 worker dengan
SNI/ALPN/h2 TLS/ACME tidak diklaim. Checklist produksi di
atas tetap berlaku sebelum membuka server ke jaringan;
metrik jangan dibuka ke publik, rahasia jangan di
konfigurasi, dan proxy_tepercaya hanya CIDR proxy sendiri.
