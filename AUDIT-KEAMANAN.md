# Audit Keamanan Internal Jowo

> Catatan versi: audit dasar dokumen ini ditulis untuk rilis
> lama, lalu diberi catatan per rilis. Keadaan terakhir yang
> final saat dokumen ini dirapikan adalah Jowo v0.38.0:
> temuan kritis dan tinggi A-01..A-10 dari audit v0.32.0 sudah
> diperbaiki pada v0.33.0, dan temuan sedang B-01..B-08 serta
> rendah C-01..C-05 diperbaiki pada v0.38.0 dengan regresi
> permanen (korpus B/C 92/92). Belum ada audit independen.
> Bagian lama di bawah adalah riwayat masanya.

## Ringkasan untuk pemula

Dokumen ini adalah **audit keamanan internal oleh penulis kodenya
sendiri, bukan audit independen**, dan tidak ada uji penetrasi dari
pihak lain. Isinya: model ancaman (threat model), temuan yang sudah
diperbaiki, desain layanan dan batasnya, temuan tersisa menurut
risiko, dan kesimpulan bertingkat.

- Kesimpulan singkat: layak untuk CLI, desktop lokal, dan backend
  kecil satu proses di belakang reverse proxy tepercaya atau LAN
  dengan bind lokal dan checklist [PRODUKSI.md](PRODUKSI.md); belum
  untuk internet publik skala besar, data orang lain yang kritis,
  uang/kesehatan, atau browser utama.
- Audit dasarnya ditulis untuk rilis lama (v0.9–v0.23.0) lalu diberi
  catatan per rilis. Permukaan baru sesudahnya — termasuk backend
  asli ELF/PE dan FFI v0.3.0–v0.5.2 — belum ditinjau baris demi
  baris di sini dan belum diaudit independen.
- Pada masa audit dasar itu `layanan` baru jalan di Linux;
  sekarang modul itu juga jalan di Windows, kecuali Argon2id
  dan PostgreSQL yang ditolak jelas. Bukti rilis terakhir
  (v0.37.0) masih dari VM pengembangan; HP dan PC
  Windows sungguhan belum terbukti untuk versi itu.
- Sintaks, kata kunci, nama API, pesan Hansip, dan contoh kode Jowo
  tetap; penjelasan dokumen ini berbahasa Indonesia.

## Daftar isi

- [Threat model (model ancaman)](#threat-model)
- [Temuan yang diperbaiki di v0.9](#temuan-yang-diperbaiki-di-v09)
- [Temuan yang ditutup di v0.13.0](#temuan-yang-ditutup-di-v0130)
- [Yang sudah benar sebelum v0.9](#yang-sudah-benar-sebelum-v09-dicek-bukan-diasumsikan)
- [Desain layanan baru dan batasnya](#desain-layanan-baru-dan-batasnya)
- [v0.23.0: server kuat, operasional, PostgreSQL](#v0230-server-kuat-operasional-postgresql-tahap-1)
- [Temuan tersisa, urut risiko](#temuan-tersisa-urut-risiko-diperbarui-v0230-runtime-ulirthread--async-v0160-dan-permukaan-v0170v0220-belum-ditinjau-baris-demi-baris-di-sini)
- [Prasyarat paket](#prasyarat-paket)
- [Kesimpulan jujur](#kesimpulan-jujur)
- [Catatan v0.3.0–v0.5.2](#catatan-v030v052-backend-asli-ffi-dan-dll-windows)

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
> bertahapnya di `RENCANA-LEPAS-RUST.md`. Nama lama hanya hidup
> sebagai riwayat/migrasi/alias kompatibilitas yang terlabel:
> `wojo.proyek`/`jawa.proyek`/`jawac.proyek` ditolak dengan pesan
> migrasi `piranti/migrasi-jowo.py`, env `WOJO_*` hanya fallback,
> kelas CSS `wojo-*`/`jawa-*`/`jawac-*` alias dari `jowo-*`. Rincian
> rilis, migrasi, kompatibilitas, dan batasnya di
> `CATATAN-JOWO-0.2.0.md`; riwayat Wojo di `CATATAN-WOJO-0.1.5.md`
> sampai `CATATAN-WOJO-0.1.md` tetap catatan rilis lamanya, angka uji
> lama tetap angka rilis lamanya. Paket/skrip Wojo dan Jawascript lama
> jangan dipakai untuk v0.2.0.

Tanggal: 12 Desember 2026 (v0.9), diperbarui 13 Desember 2026
(v0.13.0, lalu catatan v0.14.0: binari `jawac` jadi `jawa` (kini `jowo`), CLI
langsung/`-c`/REPL/cache, fitur bahasa baru; lalu catatan v0.15.0:
kata kunci `iki`/`upomo` dan berkas bawaan/aset; bukan kompiler
self-hosting di proyek lain yang ditunda). Audit ini ditulis untuk
Jawascript, melewati Wojo v0.1.0–v0.1.5, kini Jowo v0.2.0; rename
Wojo v0.1.0 maupun Jowo v0.2.0 tidak diaudit ulang baris demi baris). Lingkup saat itu: `src/runtime.rs`, `src/runtime_layanan.rs` (sejak v0.1.4 `native/dhasar.rs`, `native/layanan.rs`) (HTTPS,
SQLite, WebSocket, multipart, sesi/auth), permukaan runtime lain yang
sudah ada (statis, WebKit, web, media) sejauh menyentuh backend, dan —
sejak v0.13.0 — ketahanan kompiler terhadap masukan rusak
(lexer/parser/pemuat modul/pemeriksa tipe dan pinjam/codegen lewat
fuzzing deterministik; bukan tinjauan baris demi baris atas
kebenarannya).

**Ini audit internal oleh penulis kodenya sendiri, bukan audit
independen.** Tidak ada uji penetrasi dari pihak lain dan tidak ada
tinjauan formal atas FFI-nya. Fuzzing yang ada adalah fuzzing kompiler
deterministik v0.13.0, bukan fuzzing runtime jaringan jangka panjang.
Bukti: `uji/layanan_e2e.py` (64 pemeriksaan loopback di VM x86_64:
OpenSSL 3.0.13, SQLite 3.45.1, libargon2 sistem), regresi lama,
`uji/fuzz_kompiler.py` (bawaan 9.217 kasus), `uji/pengerasan_e2e.py`
dan `uji/proyek_e2e.py` di VM; regresi penuh dijalankan lewat
`python3 uji/kabeh.py`, dengan rangkaian berprasyarat hilang dilewati
beralasan. v0.14.0: `uji/cli_e2e.py` dan `uji/fitur_rust_e2e.py` di
VM, fuzz 9.220 kasus; permukaan jaringan runtime tidak berubah,
jadi temuan di bawah tetap berlaku apa adanya. v0.15.0 mengganti
kata kunci di lexer (kata lama `ayo`/`kriya`/`fungsi` galat rapi
berlokasi, ikut korpus mutasi fuzz; `uji/tembung_kunci_e2e.py`) dan
menambah berkas bawaan/aset (`uji/gawan_e2e.py`); permukaan jaringan runtime
tidak berubah oleh kata kunci, jadi temuan di bawah tetap berlaku.
**v0.15.0 terverifikasi di HP sungguhan** 13 Desember 2026 (Redmi A5,
Ubuntu ARM64 Andronix/proot, skrip uji 10/10 untuk yang diuji; bukan
audit keamanan di HP). v0.16.0 menambah pemeriksaan pinjam NLL yang kini inti Hansip,
generic/trait, dan runtime ulir/thread + async baru
(`src/runtime_bebarengan.rs` saat itu, kini `native/bebarengan.rs`: hanya std Rust, tanpa dependensi,
tanpa `unsafe Send`/`unsafe Sync` palsu, executor kooperatif satu
thread, saluran tanpa batas, TCP nonblocking polling paling lama
2 ms) yang diuji E2E di VM (`uji/bebarengan_e2e.py` 41/41, TCP hanya
127.0.0.1 port 0). **Runtime baru itu belum ditinjau baris demi baris
dalam audit ini, belum diuji beban lama, dan v0.16.0 belum diuji di
HP sungguhan**; temuan backend di bawah tetap berlaku karena server
HTTP/`layanan` tidak berubah. Tingkat produksi
yang layak menurut bukti ini ada di PRODUKSI.md](PRODUKSI.md); dokumen ini tidak
menyebut jowo "production-ready" tanpa kualifikasi itu.
Catatan sesudahnya: v0.17.0–v0.22.0 menambah GUI native, editor,
json/tanggal/unicode/proses, modul `pustaka/`, framework situs, dan
7 modul utama di atas runtime server yang sama — permukaan baru itu
tidak ditinjau baris demi baris di sini dan belum diaudit independen.
**v0.23.0 (produksi besar tahap 1) mengubah permukaan server dan
menambah FFI PostgreSQL**; bagiannya sendiri di bawah, dengan bukti
E2E VM dan batas yang belum terbukti. Tetap audit internal, tetap
bukan audit independen, dan v0.23.0 belum diuji di HP sungguhan.

## Threat model

- **Yang dilindungi:** data aplikasi (SQLite, berkas unggahan, sesi, hash
  sandi), kunci TLS, ketersediaan proses di perangkat kecil (HP, RAM
  terbatas), dan berkas di luar folder yang sengaja dilayani.
- **Penyerang yang dianggap nyata:** klien jaringan yang tidak tepercaya di
  LAN/internet (API lama bind `0.0.0.0`; bentuk `_alamat` v0.13.0 bisa
  `127.0.0.1`, tetapi model ini tetap menganggap port yang terbuka
  diserang), termasuk yang mengirim byte rusak,
  lambat, besar, atau berulang; situs web lain di browser korban; pengguna
  aplikasi yang mencoba menembus data pengguna lain lewat input.
- **Di luar model:** penyerang yang sudah bisa membaca memori/berkas proses
  (kunci TLS dan database ada di sana), kode Jowo aplikasi itu sendiri
  (program tepercaya; `jalankan` JS/TS dan ffmpeg memang menjalankan kode
  dengan hak proses), keamanan OpenSSL/SQLite/libargon2/WebKit itu sendiri,
  dan penyadapan fisik. TLS hanya melindungi kabel bila sertifikatnya
  diverifikasi klien; sertifikat self-signed yang diterima membabi buta
  tidak melindungi dari MITM.
- **Asumsi pemakaian:** satu proses, aplikasi kecil, folder statis dan folder
  unggahan dipilih sadar oleh pemrogram, teks SQL ditulis pemrogram dan nilai
  pengguna masuk lewat parameter.
- **Kompiler (v0.13.0):** berkas `.jowo` yang dikompile dianggap bisa
  rusak atau jahat sejauh tidak boleh membuat kompiler macet, ambruk,
  atau mengeluarkan galat raksasa. Program hasil kompile tetap kode
  tepercaya dengan hak prosesnya; kompiler bukan sandbox.
- **CLI langsung dan cache (v0.14.0):** `jowo berkas.jowo`/`-c`/REPL
  menjalankan kode yang diberikan dengan hak pengguna — sama seperti
  mengompile lalu menjalankan, bukan sandbox dan bukan interpreter.
  Cache (`$JOWO_CACHE`/`$XDG_CACHE_HOME/jowo`/`~/.cache/jowo`) dikunci
  SHA-256 isi sumber + modul + versi + flag + `rustc -vV` dan entri
  diperiksa hash-nya, jadi kode berubah/kerusakan terdeteksi dan
  dikompile ulang; tetapi hash itu tersimpan di folder yang sama,
  jadi penyerang yang bisa menulis folder cache bisa mengganti binari
  dan hash-nya sekaligus. Folder cache harus milik pengguna
  sendiri; belum ada batas ukuran otomatis. Fitur bahasa v0.14.0
  (cekelan/closure salinan, upomo umum/generic, watak/trait, gandhengan/referensi, `rakit_tulisan`)
  tidak menambah permukaan jaringan/FFI; callback runtime tetap
  upomo bernama.

## Temuan yang diperbaiki di v0.9

| # | Temuan | Risiko sebelum | Perbaikan |
|---|--------|----------------|-----------|
| 1 | Trailer chunked tanpa batas jumlah/total: klien bisa mengirim baris trailer tanpa akhir dan menahan thread | Sedang (DoS) | Maksimum 100 baris / 16 KiB, lalu 400. Diuji. |
| 2 | Timeout hanya per-baca (5 dtk): slowloris yang meneteskan byte di bawah timeout menahan thread tanpa batas | Sedang (DoS) | Tenggat total satu permintaan 30 detik, lalu 408. (Tidak diuji E2E karena harus menunggu 30 detik; kodenya di `PembacaHttp::isi_lagi`.) |
| 3 | `Host` ganda diterima; karakter kontrol di baris permintaan (query) lolos | Rendah | Keduanya 400. Host ganda diuji. |
| 4 | Panic handler sesudah respons terkirim menambah respons 500 kedua (atau byte HTTP di tengah WebSocket) | Rendah | 500 hanya bila belum ada byte respons. Diuji dua-duanya. |
| 5 | Kuota 64 thread bisa bocor bila thread panic di luar `catch_unwind` handler | Rendah | Kuota dilepas lewat `Drop`. |
| 6 | Kode status di luar 100..599 ditulis apa adanya ke baris status | Rendah | Diganti 500. |
| 7 | Berkas tersembunyi di folder statis dilayani (`.env`, `.git/...`) | Sedang | Komponen jalur berawalan titik ditolak 403, kecuali `.well-known`. Diuji. Perubahan perilaku yang disengaja. |
| 8 | Argon2id ~19 MiB per hash × 64 sambungan bisa meminta >1 GiB | Sedang (DoS di HP) | Paling banyak 2 Argon2 bersamaan; sisanya menunggu. |

## Temuan yang ditutup di v0.13.0

Kompiler, ditemukan fuzzing deterministik `uji/fuzz_kompiler.py`
(bawaan 9.217 kasus di VM; tiap kasus berbatas waktu, harus keluar
0/1 rapi tanpa panic/sinyal/hang/NUL, kasus pilihan deterministik):

| # | Temuan | Risiko sebelum | Perbaikan |
|---|---|---|---|
| K1 | Rantai `1 + 1 + …` 20 suku macet: tipe sisi kiri dihitung tiga kali tiap tingkat (eksponensial) | Sedang (DoS kompiler oleh berkas kecil) | Tipe dihitung sekali; rantai 20/100/200 cepat dan jadi kasus tetap fuzz. |
| K2 | Sarang ekspresi/blok/tipe sangat dalam menghabiskan stack parser/pemeriksa/codegen/Drop AST sampai ambruk dengan sinyal | Sedang | Batas sarang ekspresi 200, blok 100, tipe 64, termasuk kedalaman pohon rantai kiri; di atasnya galat Jowo rapi, persis di batas sah. Binari rilis aman di stack 2 MiB; debug butuh stack bawaan sistem. |
| K3 | Rantai impor/modul/ukuran sumber tanpa batas (rekursi + memori) | Sedang di mesin kecil | Impor 128, 4096 modul, 8 MiB per berkas, 32 MiB total; hanya berkas `.jowo` biasa, UTF-8 sah. |
| K4 | Literal `pecahan` melampaui f64 bisa jadi `inff64` di kode bangkitan; BOM jadi galat karakter; nama Unicode lebih lebar dari nama Rust | Rendah | Pecahan tak hingga ditolak berbaris; BOM dilewati; nama Unicode dikodekan heksadesimal di bangkitan. |
| K5 | Baris/nama/jalur raksasa membuat pesan galat raksasa; karakter kontrol lolos ke terminal | Rendah | Cuplikan di sekitar kolom dan pesan dibatasi, kontrol diganti. |

Backend, diuji `uji/pengerasan_e2e.py` loopback di VM (termasuk bind
terbukti hanya 127.0.0.1 di `/proc/net/tcp` dan satu program `.jowo`
lewat jowo sungguhan). Ini menutup temuan tersisa v0.9 yang
bersesuaian; API lama sengaja tidak diubah bind-nya:

| # | Temuan v0.9 | Perbaikan v0.13.0 |
|---|---|---|
| B1 | Bind selalu `0.0.0.0` | `ngrungokake_alamat`/`layani_http_alamat`/`layani_https_alamat`; alamat rusak/port dipakai = berhenti kode 1 atau sambungan rusak, tidak pernah bind di tempat lain. API lama tetap `0.0.0.0`. IPv6 belum E2E. |
| B2 | Tanpa rate limit per-IP | Bawaan 16 bersamaan + 600/menit per IP di server HTTP/HTTPS, sebelum thread/TLS; HTTP 429 + `Retry-After`, TLS ditutup; tabel ≤8192 alamat; `X-Forwarded-For` tidak dipercaya. `atur_wates_sambungan` menyetel, tidak bisa mematikan. Jendela tetap: lonjakan 2× di perbatasan bisa lolos; NAT/proxy berbagi satu IP (PRODUKSI.md). TCP mentah manual tidak dibatasi. |
| B3 | Tanpa token CSRF; Origin WebSocket urusan aplikasi | `tandha_csrf`/`csrf_bener` terikat sesi (hash saja, ≤8/sesi, `CRYPTO_memcmp`) — aplikasi tetap harus memeriksanya. Origin diperiksa runtime: sama `Host` atau daftar `ngidini_asal_websocket` ≤32; tanpa Origin diterima, ganda/`"null"` ditolak. |
| B4 | Sesi memori saja | `atur_berkas_sesi` opt-in: berkas 0600, hash token saja, tulis atomik utuh, rusak/izin longgar galat jelas. Satu proses; antar proses belum. |
| B5 | Statis utuh di memori tanpa batas; nama berkas sementara bisa ditebak | Streaming dari pegangan berkas, > 64 MiB 413; sementara acak 128 bit + `create_new` + fsync + rename, izin dipasang saat dibuat. TOCTOU kanonikalisasi kecil tetap ada. |
| B6 | `dengarkan`/`terima`/`sambung` panic | Sambungan rusak + `sambungan_bener(s)`, sebab ke stderr, terima gagal menunggu sejenak (bukan putaran sibuk); thread yang gagal dibuat hanya membuang sambungan itu. |
| B7 | LF-tunggal diterima; `Expect` dijawab sebelum validasi | CRLF wajib (LF-tunggal 400); ukuran/bentuk body divalidasi dulu, baru `100 Continue` (total chunked tetap dibatasi saat dibaca). |
| B8 | Tanpa catatan layanan yang aman | `atur_cathetan_layanan` opt-in: cara, jalur tanpa query, kode, milidetik ke stderr; tanpa alamat/kuki/header/isi/query. Rahasia di jalur tetap terlihat. |

Contoh `layanan_aman` mengikuti perbaikan ini: bind `127.0.0.1`
bawaan dan CSRF di rute pengubah keadaan.

## Yang sudah benar sebelum v0.9 (dicek, bukan diasumsikan)

- **Request smuggling:** parser lama sudah menolak Content-Length ganda,
  Transfer-Encoding ganda, dan CL+TE sekaligus; CL harus digit murni, TE
  harus persis `chunked`, nama header harus token (jadi `Transfer-Encoding :`
  dan obs-fold ditolak), satu permintaan per sambungan dengan
  `Connection: close` sehingga tidak ada permintaan kedua untuk
  diselundupkan ke handler. Diuji di TCP dan TLS. (Baris LF-tunggal
  yang dulu diterima ditolak 400 sejak v0.13.0, B7.)
- **Traversal statis:** hanya komponen `Normal`, folder dan target
  dikanonikalisasi, symlink yang keluar folder 403, `%2e%2e` terdekode dulu
  baru diperiksa. Diuji. Sisa: TOCTOU kecil antara kanonikalisasi dan baca
  (penyerang lokal yang bisa menukar berkas di folder statis). (Berkas
  statis utuh di memori ditutup v0.13.0, B5.)
- **Header injection:** nilai header keluaran (`Content-Type`, `Location`)
  dibuang karakter kontrolnya termasuk CR/LF; token kuki divalidasi wujudnya
  (64 heksa) sebelum ditulis, yang lain tidak pernah jadi header.
- **Batas dasar:** header 16 KiB/100, body 1 MiB, timeout soket 5 detik,
  64 sambungan, JSON kedalaman 64, `X-Content-Type-Options: nosniff`.
  Body 1 MiB **dipertahankan** di v0.9 walau ada multipart: 64 body di
  memori di HP lebih berbahaya daripada unggahan besar yang ditolak 413.
  Akibat jujurnya: unggahan total harus < 1 MiB, foto HP biasa tidak muat.
- **Program luar tanpa shell:** ffmpeg/Node/Bun dipanggil dengan argumen
  terpisah; jalur berawalan `-` dinetralkan.

## Desain layanan baru dan batasnya

### HTTPS (OpenSSL FFI)

TLS minimum 1.2 dipaksa (`SSL_CTX_ctrl` 123, `0x0303`), kompresi mati,
cipher server yang menang, rantai sertifikat PEM + kunci PEM pengguna,
kunci dicek cocok, gagal muat = berhenti kode 1 dengan sebab OpenSSL (tidak pernah
diam-diam jalan polos). Jabat tangan di thread sambungan dengan timeout
5 detik; klien polos/TLS kuno dibuang tanpa membocorkan sebab. Tidak ada
kripto buatan sendiri. Diuji: TLS 1.3 dan TLS 1.2-dipaksa jalan dengan
sertifikat terverifikasi klien, TLS 1.1 ditolak server
(`alert protocol version`), HTTP polos di port TLS tidak dijawab.

Sisa: tidak ada SNI, mTLS, OCSP, atau HSTS otomatis (HSTS sengaja tidak,
supaya self-signed/localhost tidak mengunci browser). Daftar cipher
mengikuti bawaan/konfigurasi OpenSSL sistem. Izin berkas kunci urusan
pengguna. Jabat tangan TLS tetap kerja CPU, kini di dalam batas
per-IP v0.13.0 (B2), tetapi banyak IP tetap bisa memintanya berulang.

### SQLite (libsqlite3 FFI)

Nilai hanya masuk lewat `sqlite3_bind_text` (SQLITE_TRANSIENT); jumlah
isian harus persis sama dengan jumlah `?`; tepat satu perintah per panggilan
(perintah kedua ditolak, bukan dijalankan/dibuang diam-diam); WAL,
`foreign_keys=ON`, `busy_timeout` 5 detik; hasil query >100.000 baris
adalah galat jelas. Diuji: `'); DROP TABLE wong; --` sebagai isian hanya
jadi teks, `' OR 1=1 --` tidak ketemu apa-apa, rollback/commit, 8 thread
satu handle, berkas dibaca `sqlite3` CLI.

Sisa: teks SQL tetap tepercaya — aplikasi yang menempelkan input ke teks
SQL tetap bisa kena injection (penolakan multi-perintah hanya mengurangi).
Nama tabel/kolom tidak bisa di-bind. `LIKE` tetap menafsirkan `%`/`_` dari
isian. NULL dan teks kosong tidak bisa dibedakan. Satu sambungan per
handle yang diserialkan Mutex: transaksi satu thread ikut menampung perintah
thread lain pada handle yang sama; buka handle sendiri per pekerja untuk
isolasi. Pesan galat SQLite diteruskan apa adanya — jangan tampilkan mentah
ke klien bila skema rahasia. Izin berkas database mengikuti umask.

### WebSocket (RFC 6455)

Upgrade diperiksa wujudnya (GET, Upgrade/Connection, versi 13, kunci
16 byte base64, tanpa body); Accept = SHA-1 OpenSSL + base64 (contoh RFC
persis). Frame klien wajib mask, RSV ditolak, panjang harus ringkas,
kontrol ≤125 byte dan FIN, frame ≤64 KiB, pesan ≤256 KiB, UTF-8 rusak
1007, biner 1003, kegedean 1009, pelanggaran 1002, ping→pong, fragmentasi
teks digabung dengan kontrol boleh menyela, timeout 5 menit sesudah
upgrade, byte sisa parser HTTP tidak hilang (frame satu paket dengan
handshake diuji). Tidak ada permessage-deflate, jadi tidak ada zip bomb.

Sisa: Origin diperiksa runtime sejak v0.13.0 (B3), tetapi tanpa
`Origin` diterima dan sesi tetap urusan aplikasi — rute WebSocket
berkuki yang tidak memeriksa sesinya sendiri tetap terbuka untuk
klien bukan browser. Hanya pesan teks. Satu WebSocket menahan satu
dari 64 thread selama hidupnya; batas per-IP menahan satu alamat,
tetapi 64 WebSocket diam dari cukup banyak alamat membuat server
penuh sampai timeout. Tidak ada heartbeat dari server.

### Multipart / unggahan

Boundary divalidasi RFC 2046, maksimum 32 bagian, header bagian 8 KiB,
bentuk rusak = nol bagian (bukan tebakan separuh), pemisah harus baris
sungguhan (boundary di tengah isi tidak memotong), nama berkas komponen
terakhir saja untuk `/` maupun `\`, tanpa kontrol/titik depan, ≤100 karakter,
simpan dengan `create_new` dan nama unik (`jahat (1).txt`) — tidak pernah
menimpa, diputuskan sistem berkas bukan cek-lalu-tulis. Diuji byte biner
persis dan `../../jahat.txt` tidak lolos.

Sisa: isi tidak diperiksa jenisnya dan ekstensi dipertahankan, jadi
unggahan `.html` yang kemudian dilayani dari folder statis adalah stored
XSS buatan aplikasi sendiri — simpan unggahan di folder yang tidak
dilayani, atau layani sebagai unduhan. Tidak ada antivirus, tidak ada kuota
disk (penyerang bisa mengisi disk 1 MiB demi 1 MiB), `filename*` RFC 5987
tidak dibaca.

### Sesi / auth

Token 32 byte `RAND_bytes` OpenSSL (gagal acak = tidak ada token, bukan
acak lemah), yang disimpan hash SHA-256-nya, dibandingkan dengan
`CRYPTO_memcmp` ke semua sesi tanpa berhenti awal, umur mutlak 12 jam,
kedaluwarsa disapu tiap panggilan, maksimum 10.000 sesi (terlama dibuang),
logout menghapus di server. Kuki `HttpOnly; SameSite=Lax; Path=/;
Max-Age=43200`, `Secure` bila diminta (HTTPS). Sandi Argon2id libargon2
encoded t=2, m=19456 KiB, p=1 (minimum OWASP), garam (salt) acak 16 byte, sandi
1..1024 byte, hash rusak selalu false. `lolos_html` untuk
`& < > " '`.

Sisa: sesi memori saja kecuali `atur_berkas_sesi` opt-in satu proses
(B4); tidak dibagi antar proses, tidak ada perpanjangan/idle timeout,
lockout login, MFA, atau alur reset sandi — brute force online hanya
diperlambat Argon2, kuota 2 bersamaan, dan batas per-IP. Token CSRF
ada sejak v0.13.0 tetapi tidak dipaksakan runtime: rute yang lupa
`csrf_bener`, dan perubahan keadaan lewat GET, tetap berbahaya. Tidak ada awalan
`__Host-` karena kuki juga harus jalan di HTTP lokal. `lolos_html` bukan
pembersih HTML dan tidak mengamankan konteks JavaScript/URL/CSS; tidak ada
CSP bawaan dan `kirim_http` tidak meng-escape apa pun sendiri. Aplikasi
yang membuat sesi untuk pengunjung belum login memberi penyerang jalan
mengusir sesi lama lewat batas 10.000.

## v0.23.0: server kuat, operasional, PostgreSQL (tahap 1)

Bukti VM x86_64: `uji/produksi_server_e2e.py` 34/34 (soket mentah
127.0.0.1: keep-alive dan pipelining, `Connection: close`,
HTTP/1.0, batas permintaan/meneng, permintaan rusak dan smuggling
ditolak dan sambungannya ditutup, unggahan 4 MiB utuh persis lewat
Content-Length/chunked/100-continue, 413 dan berkas sementara bersih,
503 batas sambungan, 429 laju di sambungan terus, slowloris diputus
tenggat header, SIGTERM di tengah permintaan lambat dan SIGINT dengan
sambungan meneng, log JSON tanpa query/kuki/`Authorization`, fuzz
parser lewat soket, TLS keep-alive, beban loopback),
`uji/postgres_e2e.py` 48/48 melawan PostgreSQL 16.16 sungguhan, dan
`uji/contoh_produksi_e2e.py`. Satu larian beban: 4.000 permintaan, 8
sambungan terus, 0,272 detik, 14.704,0 permintaan/detik, galat 0 —
loopback VM, handler JSON kecil, log mati; bukan bukti HP, internet,
atau jalan lama.

Yang dirancang dan diuji:

- **Terus-sambung tidak melonggarkan pengurai.** Batas header/isi,
  penolakan Content-Length/Transfer-Encoding ganda dan LF-tunggal
  tetap; permintaan rusak menutup sambungan, bukan mencoba sinkron
  ulang. Batas laju per-IP menghitung permintaan berikutnya, batas
  sambungan server 1..512 (bawaan 64) menjawab 503 HTTP, dan tenggat
  total per fase (header bawaan 10 detik, isi 30) memutus slowloris
  yang meneteskan byte di bawah timeout soket. Klien mentah
  baca-sampai-tutup harus `Connection: close` — perubahan perilaku
  yang disengaja dan didokumentasikan.
- **Unggahan mengalir opt-in.** Tanpa `http_atur_unggahan`, > 1 MiB
  tetap 413. Berkas sementara nama acak 128 bit buatan server,
  `create_new`, 0600 Unix, batas byte wajib, dihapus bila kelewat/
  putus/gagal dan sesudah handler kembali; `http_unggahan_simpen`
  tidak menimpa. Sisa risiko nyata: tanpa kuota disk total, jenis isi
  tidak diperiksa, multipart tetap memori, dan folder sementara/
  unggahan yang dilayani statis adalah lubang buatan aplikasi.
- **Mandheg rapi, log, metrik, health.** SIGTERM/SIGINT Unix berhenti
  menerima, health 503, permintaan jalan diselesaikan berbatas,
  sinyal kedua 130. Log JSON/tulisan tanpa query, kuki, header, isi,
  alamat klien; token permintaan buatan server dan header klien tidak
  dipercaya. Metrik tanpa jalur/alamat/tandha dan tanpa persentil;
  health hanya proses. Rute metrik opt-in — menerbitkannya tanpa
  pemeriksaan membocorkan keterangan operasional. Rahasia di jalur
  sendiri tetap terlihat di log.
- **Pengaturan lingkungan diperiksa.** `sakubeng_*_aman`: rusak adalah
  galat yang menyebut nama dan sebab, tanpa nilai itu sendiri.
- **PostgreSQL.** `libpq.so.5` di-`dlopen` hanya saat `pg_*` pertama
  (simbol diperiksa, tidak masuk `DT_NEEDED`; SQLite tanpa libpq
  dibuktikan), alamat hanya `JOWO_DATABASE_URL`/`DATABASE_URL` tanpa
  argumen DSN, galat dibersihkan dari DSN dan sandi, nilai terikat
  `$1..$n` lewat `PQexecParams` satu perintah per panggilan, NULL
  sungguhan, pool berbatas dengan sambungan rusak dibuang dan
  transaksi menggantung di-ROLLBACK, migrasi advisory lock + SHA-256
  + idempoten + isi berubah/tertinggal ditolak. Sisa risiko: FFI libpq
  manual (tanda tangan dari header libpq-dev VM; salah di platform
  lain adalah undefined behavior), pesan server bisa memuat nilai data
  yang ditolak, hasil utuh memori maks 100.000 baris, SQL migrasi
  adalah kode tepercaya pemrogram, dan **TLS PostgreSQL urusan DSN
  libpq yang belum diuji E2E** — jangan anggap sambungan jauh terenkripsi
  hanya karena API-nya ada.

Tahap 1 ini **bukan otomatis layak internet publik skala besar, uang,
atau kesehatan**. Yang masih kurang persis: audit independen/uji
penetrasi, lockout/MFA/reset sandi, sesi antar-proses, HTTP/2/epoll,
paket .deb/Docker, bukti jalan lama dan beban di HP, TLS PostgreSQL
E2E, kuota disk unggahan, HSTS/SNI/mTLS, dan sandbox WebKit.

## Temuan tersisa, urut risiko (diperbarui v0.23.0; runtime ulir/thread + async v0.16.0 dan permukaan v0.17.0–v0.22.0 belum ditinjau baris demi baris di sini)

| Risiko | Temuan |
|---|---|
| Sedang | Sandbox bubblewrap WebKitGTK mati dan JavaScript menyala: halaman jahat yang menembus WebKit berjalan dengan hak aplikasi. Selidik v0.13.0: sandbox WebKitGTK opt-in dan menuntut user namespace yang beres; di proot aplikasi bisa abort, bukan degrade, jadi jalurnya opt-in eksplisit nanti, jangan otomatis di proot. Unduhan WebKit sendiri sudah dibatasi navigasi yang diminta, nama aman, tanpa menimpa. |
| Sedang | Tanpa lockout login/MFA/reset sandi dan tanpa audit independen/uji penetrasi: akun publik dengan data orang lain belum layak (PRODUKSI.md). Batas per-IP tidak menahan penyerang banyak IP. |
| Sedang | Ketersediaan: satu thread per sambungan (bawaan 64, maks 512), tanpa HTTP/2/epoll, WebSocket diam menahan thread, unggahan mengalir tanpa kuota disk total, belum ada bukti jalan lama/beban HP. Keep-alive dan graceful shutdown ada sejak v0.23.0, tetapi satu proses tetap berhenti saat deploy. |
| Rendah | API lama tetap bind `0.0.0.0` demi kompatibilitas; program yang tidak pindah ke `_alamat` tetap terbuka ke LAN. TCP mentah manual tanpa rate limit/catatan. IPv6 belum E2E. |
| Rendah | Sesi awet satu proses (dua proses saling menimpa; pool PostgreSQL tidak membuat sesi bersama), multipart tetap memori, metrik tanpa persentil, health hanya proses, tanpa HSTS/SNI/mTLS/OCSP, TOCTOU kanonikalisasi statis kecil, catatan tanpa identitas pengguna dan rahasia di jalur tetap terlihat. |
| Rendah | FFI manual: signature OpenSSL dari header sistem, SQLite/Argon2 dari dokumentasi/sumber resmi + simbol dicek `nm -D` karena `sqlite3.h`/`argon2.h` tidak ada di VM. Salah signature di platform lain adalah undefined behavior, bukan galat rapi. Hanya Linux native, SONAME persis `libssl.so.3`/`libcrypto.so.3`/`libsqlite3.so.0`/`libargon2.so.1`; sejak v0.23.0 ditambah FFI `libpq.so.5` yang di-dlopen saat `pg_*` dipakai, TLS PostgreSQL belum E2E. |
| Rendah | Fuzzing kompiler deterministik dengan benih tetap dan batas waktu per kasus, plus fuzz parser HTTP lewat soket v0.23.0; bukan fuzzing berkepanjangan dengan cakupan atau runtime jaringan jangka panjang. Ownership/lifetime masih terbatas. |

## Prasyarat paket

- Debian/Ubuntu (termasuk proot ARM64): `sudo apt install libssl3
  libsqlite3-0 libargon2-1` (libcrypto ikut libssl3), ditambah
  `libpq5` hanya bila `pg_*` dipakai — dan server PostgreSQL yang
  benar-benar jalan, yang tidak dibawa paket Jowo. Paket `-dev`
  tidak perlu karena penautan SONAME langsung. Ini yang terverifikasi
  di VM, walau ARM64-nya belum dijalankan untuk v0.23.0.
  Penjelasan perintah di atas: `sudo apt install ...` memasang
  pustaka sistem yang ditautkan runtime `layanan` (OpenSSL, SQLite,
  Argon2); `libpq5` hanya perlu bila API PostgreSQL `pg_*` dipakai.
  Kesalahan umum: mengira paket `-dev` dibutuhkan (tidak, penautan
  memakai SONAME langsung), atau menjalankan program `layanan` di
  mesin tanpa pustaka ini lalu gagal memuat pustaka sistem.
- Termux: **belum terverifikasi**. Paketnya ada (`pkg install openssl
  libsqlite argon2`), tetapi nama SONAME di Termux bisa berbeda dari
  `libssl.so.3` dan kawan-kawan, jadi penautan v0.9 mungkin tidak ketemu
  di sana sampai dicek di perangkat sungguhan.

## Kesimpulan jujur

Fondasi v0.9 — TLS sungguhan bukan buatan sendiri, SQL berparameter,
WebSocket yang menolak pelanggaran, unggahan yang tidak bisa
traversal/menimpa, sesi berumur dengan token acak aman, Argon2id —
ditambah v0.13.0: kompiler yang difuzz dan berbatas masukan, bind
pilihan, rate limit per-IP bawaan, CSRF terikat sesi, Origin
WebSocket bawaan, sesi awet opt-in, statis streaming berbatas, soket
rusak tanpa panic, dan catatan tanpa rahasia. Itu menutup temuan
tersisa v0.9 kecuali sandbox WebKit dan FFI manual, dengan sisa baru
yang disebut di tabel di atas.

Kesimpulannya tetap bertingkat, bukan stempel umum: layak untuk CLI,
desktop lokal, dan backend kecil satu proses di belakang reverse
proxy tepercaya atau LAN dengan bind lokal dan checklist PRODUKSI.md;
belum untuk internet publik skala besar, data orang lain yang kritis,
uang/kesehatan, atau browser utama. v0.23.0 tahap 1 menutup
keep-alive, graceful shutdown, unggahan mengalir, log JSON/metrik/
health, dan PostgreSQL pool+migrasi di VM, tanpa menutup daftar
"belum" di atas. Audit ini internal, v0.23.0 belum di HP sungguhan,
dan bukti berikutnya yang paling berharga adalah uji di mesin sasaran
serta tinjauan pihak lain.


## Catatan v0.24.0 (GUI lengkap dan proses latar)

Permukaan baru: FFI GTK3/GDK3/GLib/Cairo tambahan di
`src/runtime_gui.rs` saat itu, kini `native/gui_linux.rs` (pohon berkas, tab dinamis, grid/paned, edit sel,
drag-drop, clipboard, menu konteks/popover, slider/saklar/kalender/
warna, filter dialog, timer/animasi, kanvas) dan proses latar di
`src/runtime_proses.rs` saat itu, kini `native/proses.rs`. Tanpa crate/pustaka sistem baru. Pengaman yang
ada: drag-drop hanya berkas lokal text/uri-list (host lain/jaringan
dibuang, aksi salin, maks 1000, berkas tidak dibuka/disalin runtime),
clipboard salin maks 4 MiB, pohon maks 2000/folder dan dalam 32 tanpa
mengikuti lingkaran symlink tanpa ujung, kanvas maks 10.000 bentuk dan
koordinat finite terbatas, proses latar tanpa shell dengan batas
waktu/byte `lakokake`, grup proses dibunuh saat batas/batal, maks 16
per thread. Jujur: batas waktu latar baru ditindak saat diperiksa
pemanggil, proses bukan sandbox (izin pengguna yang sama), clipboard
terbaca program lain di sesi yang sama seperti aplikasi desktop apa
pun, dan **FFI baru ini belum ditinjau baris demi baris dalam audit
ini, belum diaudit independen, belum diuji di HP sungguhan atau
Wayland**. Bukti yang ada uji VM/Xvfb `uji/gui_lengkap_e2e.py` 148/148
dan `uji/editor_e2e.py` 194/194, bukan uji penetrasi.
Notifikasi/tray tidak dibuat. Temuan server di atas tetap berlaku.

## Catatan Wojo v0.1.1 "Hansip"

v0.1.1 menamai gerbang kompiler sebelum `rustc`/binari **Hansip**
(pemuat sintaks/modul, nama/impor+tipe,
ownership/pinjam, codegen in-memory, peringatan bocor; inti
`src/hansip.rs`, pesan `src/bosok.rs`; SPESIFIKASI §12a), menambah `jowo hansip` berkas/proyek/stdin tanpa binari,
`rustc`, dan cache, dan mengubah pesan galat kode menjadi
`Bosok! Kode mu bosok!` dengan lokasi, cuplikan, Sebabe, dan
Ndandani; galat lingkungan bukan Bosok dan galat sisa `rustc` tetap
ditampilkan. Jujur soal lingkupnya: catatan ini **bukan tinjauan
baris demi baris atas perubahan v0.1.1 dan bukan audit independen
baru**, dan Hansip bukan sandbox — program hasil kompile tetap kode
tepercaya dengan hak prosesnya, seperti threat model di atas. Peringatan
bocor Hansip hanya pola wadah di `nalika bener` yang dibatasi persis
di SPESIFIKASI §12a, bukan jaminan semua bocor terdeteksi (Rust pun tidak
menjamin bebas bocor), jadi batas ketersediaan/RAM di atas tetap
berlaku. v0.1.1 belum diuji di HP sungguhan maupun PC Windows
sungguhan; angka pohon v0.1.1 di `CATATAN-WOJO-0.1.1.md`, paket final terpisah dan tidak diklaim terverifikasi di sini, angka lama tetap angka rilis lamanya.

## Catatan Wojo v0.1.2 (cache gaya CSS)

Cache-nya sengaja bukan cache kunci-masukan: satu `OnceLock<String>`
di runtime dasar menyimpan badan gaya CSS pustaka sendiri (4.617
byte, sama untuk semua tema/warna), tanpa kunci, peta, atau masukan
pengguna apa pun, jadi tema/warna dari jaringan sebanyak apa pun
tidak bisa menumbuhkan memorinya dan tidak ada data pengguna atau
rahasia yang tersimpan. Extension `_css` hanya boleh diimpor berkas
pustaka baku, seperti extension internal lain, jadi kode pengguna
tidak bisa meracuni isinya; panggilan pertama yang bertabrakan antar
thread semuanya menerima badan yang tersimpan. Jalur cepat `</` di
`html_kaca` hanya untuk needle ASCII yang terbukti tidak ada menurut
pencarian tulisan runtime — bila `</` ada, loop penggantian lama
jalan persis, termasuk yang tumpang tindih dan berdampingan Unicode,
dan needle non-ASCII tidak pernah lewat jalur cepat. Keluarannya
dibuktikan byte-per-byte sama v0.1.1 di `uji/cache_css_e2e.py`
(termasuk warna injeksi `</style><script>` yang tetap jadi bawaan).

Lingkupnya jujur: catatan ini **bukan audit independen baru** dan
bukan bukti beban; batas ketersediaan/RAM server di atas (512
sambungan, satu thread per sambungan, satu proses) tetap berlaku,
dan CSS tetap tertanam di halaman. v0.1.2 belum diuji di HP
sungguhan maupun PC Windows sungguhan; rincian di
`CATATAN-WOJO-0.1.2.md`, angka lama tetap angka rilis lamanya.

## Catatan Wojo v0.1.4 (njero, native/, WebView2, paket Windows)

Blok `njero` hanya sah di tingkat atas berkas pustaka baku sendiri —
bukan kode pengguna, REPL, `-c`, atau stdin — dan pustaka yang
diutak-atik (blok hilang, nama ganda, tipe di luar whitelist,
upomo tanpa simbol runtime) gagal sebagai pustaka rusak. Itu
bukan sandbox baru: `pustaka/` tetap kode tepercaya yang dibaca
kompiler, sama seperti sebelumnya. Runtime pindah ke `native/`
pohon sumber tanpa crate baru.

`webview2` (eksperimental, belum PC Windows sungguhan): mesin
Microsoft Edge WebView2 Runtime Evergreen pengguna, loader x64
resmi Microsoft dipin SHA-256 dan diperiksa sebelum rustc, dimuat
hanya dari folder `.exe` sendiri dengan jalur absolut (bukan folder
kerja/PATH), lisensi ikut disalin. Profil di
`%LOCALAPPDATA%\jowo\webview2\<profil>` dengan nama yang divalidasi,
variabel `WEBVIEW2_*` pengalih dibuang dari proses sendiri,
`IsWebMessageEnabled`/`AreHostObjectsAllowed` FALSE, tanpa argumen
browser tambahan, pelemah sertifikat, CA khusus, proxy, intersepsi,
atau MITM; alamat pengguna hanya http/https jelas. Buktinya baru
cross-compile, Wine tanpa Runtime, dan mock COM — **bukan audit
independen, bukan bukti PC/Runtime sungguhan**, dan browser ini
belum boleh dijual sebagai browser utama teruji. Zip Windows
allowlist tidak lagi mengirim contoh Linux-saja; Hansip aman bukan
didukung target dan `--rust` melewati penolakan target.

## Catatan Wojo v0.1.5 (Win32 editor, jalur, Job Object)

Bukan audit independen baru. Proses Windows kini Job Object
`KILL_ON_JOB_CLOSE`: batas waktu/pembatalan membunuh anak dan cucunya,
tetapi tanpa `CREATE_SUSPENDED` ada jendela balapan kecil sebelum anak
masuk Job Object, dan bila Job Object gagal yang dibunuh hanya anak
langsung — ini pembatas proses, bukan sandbox: program yang
dijalankan tetap berizin pengguna yang sama. `golek_program` tidak
pernah menebak `.bat`/`.cmd` dari PATHEXT (cmd.exe mengurai ulang
argumen); batch harus ditulis ekstensinya jelas oleh yang memanggil,
dan program/argumen tetap terpisah tanpa cangkang. Empat API jalur
tekstual/kanonik bukan pemeriksaan izin: `dalan_mutlak` tidak membuka
tautan/junction/subst/8.3, `dalan_padha` lipatan Unicode pustaka
standar bukan tabel NTFS, dan nama yang ditolak Windows diteruskan
sebagai galat sistem — jangan memakainya sebagai batas keamanan
folder. Subset CSS Win32 berbatas 65.536 byte, menolak NUL/sintaks
rusak, dan mengabaikan properti di luar subset dengan jelas; RichEdit
dan `SysTreeView32` kontrol sistem Windows, tanpa crate/DLL baru yang
dibundel. Subsystem tetap konsol supaya diagnosis terlihat. Bukti
cross-compile + Wine, bukan PC/WebView2 sungguhan; batas
server dan temuan lama tetap berlaku.

## Catatan Jowo v0.2.0 (rename dan kompatibilitas)

Bukan audit independen baru dan bukan audit ulang baris demi baris.
Rename Wojo menjadi Jowo tidak mengubah permukaan keamanan selain
jalur kompatibilitas nama lama, yang batasnya dinyatakan persis:
env `WOJO_*` hanya fallback bila `JOWO_*` tidak disetel (skrip lama
yang menyetel `WOJO_*` tetap berpengaruh — periksa lingkungan deploy);
`wojo.proyek`/`jawa.proyek`/`jawac.proyek` ditolak, tidak dibaca;
pembersihan cache lama hanya subfolder kompile, bukan folder cache
pengguna seluruhnya; kelas CSS `wojo-*`/`jawa-*`/`jawac-*` alias
tampilan saja; marker desktop lama hanya dikenali untuk ditimpa
launcher Jowo; config `browser-wojo` dan profil WebView2 `wojo`
dipindah hanya bila tujuan baru belum ada (tidak menimpa data baru);
`trapan-wojo`/`window.wojo` alias jembatan pembungkus yang sama, isi
pembungkus tetap kode tepercaya; cookie `sesi_wojo` dan header
`wojo-sesi-1` dibaca sebagai alias lalu ditulis
`sesi_jowo`/`jowo-sesi-1`, token/umur/flag sesi tidak berubah; tabel
`wojo_migrasi` diganti nama `jowo_migrasi` bila hanya yang lama ada
dan gagal jelas bila keduanya ada, bukan digabung diam-diam. Batas
server, FFI, WebKit/WebView2, dan temuan lama tetap berlaku; bukti
HP/PC v0.2.0 belum ada. Rincian CATATAN-JOWO-0.2.0.md.

## Catatan v0.3.0–v0.5.2 (backend asli, FFI, dan DLL Windows)

Bukan audit independen baru dan bukan tinjauan baris demi baris.
Backend asli ELF Linux (v0.3.0), runtime/FFI Linux (v0.4.0),
backend asli PE Windows (v0.5.0), dan perbaikan pemuatan DLL
pengguna (v0.5.1) adalah permukaan codegen/runtime baru yang belum
diaudit independen. Batasnya dinyatakan persis:

- Backend asli baru subset inti + FFI + sebagian `gui` Win32;
  `layanan`/`webkit`/`webview2` dan `gui` di luar subset ditolak
  jelas. `layanan` tetap Linux native saja; Windows untuk `layanan`
  belum ada. Backend Rust tetap bawaan untuk fitur penuh.
- FFI (`njero`/`njero dinamis`) memuat dan menjalankan kode pustaka
  luar (`.so`/`.dll`) dengan hak proses yang sama. Itu **bukan
  sandbox**: pustaka yang dimuat harus tepercaya, sama seperti
  program Jowo itu sendiri dalam threat model di atas. Tanda tangan
  FFI yang salah adalah undefined behavior, bukan galat rapi.
- Di Windows v0.5.1, DLL pengguna dicari di folder aplikasi (di
  samping `.exe`) dan System32; DLL sistem yang dikenal tetap
  System32 saja; folder kerja tidak dicari diam-diam. Akibat
  keamanannya: folder `.exe` yang bisa ditulis pihak lain adalah
  permukaan penanaman DLL (DLL planting) — jaga izin folder itu.
  Bug v0.5.0 (galat Windows 87 untuk DLL di samping `.exe`) sudah
  diperbaiki; paket v0.5.0 jangan dipakai lagi untuk FFI DLL
  pengguna.
- Bukti v0.3.0–v0.5.2 adalah VM/Xvfb/qemu/Wine, ditambah laporan
  pemilik bahwa kompile backend asli dan FFI konsol berhasil di
  HP-nya pada v0.5.0; v0.5.1 belum terbukti di
  HP/PC Windows sungguhan. Temuan server, FFI lama,
  WebKit/WebView2, dan sisa risiko di atas tetap berlaku. Rincian
  [CATATAN-JOWO-0.5.2.md](CATATAN-JOWO-0.5.2.md) dan
  [WINDOWS.md](WINDOWS.md).
