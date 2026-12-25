# Catatan rilis Jowo v0.22.0 — server publik lanjutan

Jowo v0.22.0 adalah tahap **server publik lanjutan** di atas
v0.21.0 (fondasi epoll/worker/batas 10.000 tetap, 57 kata
aktif/kontekstual + 0 cadangan tetap, IDE Hitam Perak
v0.19.1 tetap). Yang di v0.21.0 dinyatakan belum ada — HTTP/2,
TLS otomatis ACME, sesi bersama antarproses, keamanan publik
lanjutan, operasi/load balancer — sekarang ada di backend
asli Linux, dengan batas jujur di bawah. Kode web lama tetap
jalan; bawaan perilaku lama tidak berubah diam-diam selain
HTTP/2 h2/h2c yang bawaan hidup di port yang sama.

Penjelasan satu per satu ada di
`dokumentasi/25-server-publik-lanjutan.md`. Contoh yang
jalan: `contoh-server-publik-lanjutan/utama.jowo` (HTTP lokal
bawaan, HTTPS otomatis opsional lewat konfigurasi). Contoh
deploy: `deploy/` (systemd, Docker, Nginx, Caddy, HAProxy).

## Yang baru

- **HTTP/2 h2 + h2c**: h2 lewat ALPN TLS, h2c
  prior-knowledge polos di port yang sama dengan HTTP/1.1,
  tanpa upgrade h2c, tanpa server push, tanpa Extended
  CONNECT. HPACK decoder Huffman+dinamis penuh, encoder
  indexed/literal; flow control sambungan+stream, DATA
  tertunda dibingkai sejauh window. Penangan dipanggil
  berurutan per worker sesudah sirah+isi stream lengkap.
  API: `web.http_atur_http2`, `web.http_atur_http2c`,
  `web.http_protokol` (`"http/1.1"|"h2"|"h2c"`),
  `web.http_alamat_klien`, `web.http_skema`.
- **TLS SNI/ALPN/rotasi** (Linux OpenSSL): registry banyak
  sertifikat + wildcard `*.domain`, ALPN `h2` sebelum
  `http/1.1`, jabat tangan nonblocking, berkas
  sertifikat/kunci yang berubah dimuat ulang per worker dan
  sertifikat rusak tidak mengganti yang lama. SNI tak dikenal
  memakai sertifikat bawaan bila ada, tanpa bawaan jabat
  tangan gagal. API: `layanan.https_tambah_inang`,
  `layanan.https_atur_bawaan`, `layanan.https_muat_maneh`;
  `layani_https_alamat` dengan sertifikat/kunci kosong
  melayani registry.
- **ACME**: akun EC P-256 ES256, sertifikat server EC P-256,
  tantangan `http-01` dan `tls-alpn-01`, direktori dapat
  diatur (staging/produksi/CA uji), state/kunci/sertifikat
  atomik izin 0600 di wadhah, pembaruan satu pemilik,
  kegagalan tidak menjatuhkan sertifikat lama, kegagalan awal
  tanpa sertifikat lama berhenti jelas dan tidak turun ke
  HTTP polos. API: `layanan.acme_atur_direktori`,
  `acme_atur_kontak`, `acme_atur_wadhah`,
  `acme_atur_tantangan`, `acme_entekake`,
  `acme_priksa_anyari`, `layani_https_otomatis` (satu
  penangan, bukan tabel rute). Windows ACME gagal jelas.
- **Penyimpanan bersama**: sesi/CSRF/cache/antrean kerja/
  wates/lockout/tanda sapisan/MFA di SQLite WAL satu mesin
  atau PostgreSQL banyak mesin (tabel `jowo_sesi/csrf/cache/
  kerja/wates/tandha_sapisan/mfa`, token hanya cithakan
  SHA-256). Koneksi malas per worker penjaga pid. Sesi idle
  30 menit, absolut 12 jam, maks 10 per pengguna; berkas sesi
  lama satu proses dan worker > 1 dengannya ditolak jelas.
  API: `layanan.bersama_sqlite`, `bersama_postgres`,
  `tutup_panyimpen`, `gawe_sesi_saka` (rotasi saat login),
  `cabut_sesi_sapa`, `cabut_sesi_liyane`, `simpen_cache`,
  `jupuk_cache`, `busak_cache`, `antre_kerja` (tundha),
  `jupuk_kerja` (sewa; baris `[id, isi, cacah nyoba]`),
  `rampung_kerja`, `gagal_kerja` (mati sesudah 5 gagal).
- **Keamanan login/panjaluk**: rate limit bersama
  `layanan.wates_oleh`; lockout 5 gagal/15 menit mengunci
  pengguna+IP 15 menit (`mlebu_dikunci` sebelum Argon2,
  `catet_gagal_mlebu`, `resiki_gagal_mlebu`); TOTP RFC 6238
  (`totp_rahasia_anyar`, `totp_kode_bener`,
  `totp_priksa_sapisan` anti pakai-ulang, `totp_url`); tanda
  reset sandi sekali tebus (`gawe_tandha_setel_sandi`,
  `tebus_tandha_setel_sandi`); jenis unggahan
  (`jinis_bageyan`, `bageyan_cocog_jinis`); batas panjaluk
  `web.http_atur_wates_panjaluk`; CORS preflight dijawab
  server (`web.rute_atur_cors`), CSP sendiri dengan
  `{nonce}` (`rute_atur_csp`, `rute_nonce_csp`), HSTS hanya
  HTTPS (`rute_atur_hsts`), sirah sendiri (`rute_sirah`).
  CSRF terikat sesi seperti sebelumnya, kini bersama
  antarinstans.
- **WebSocket event-driven**: callback pesan/tutup bernama
  (`layanan.websocket_miwiti`), antrean kirim tidak
  memblokir, heartbeat ping/pong
  (`websocket_atur_jantung`), batas meneng/ukuran pesan
  (`websocket_atur_wates`). API sinkron lama tetap.
  Broadcast antarworker tidak dijanjikan; per worker +
  sticky/dokumentasi.
- **Berkas statis modern**: ETag lemah ukuran+mtime_ns+inode,
  `If-None-Match`/`If-Modified-Since` 304, Range satu
  rentang 206 + `If-Range`, pra-kompresi `.gz`/`.br`
  sendfile, umur cache per awalan
  (`web.rute_ajeg_atur`). Kompresi dinamis per panjaluk
  tidak ada.
- **PostgreSQL lanjutan**: batas perintah/sambung/umur pool
  (`layanan.pg_atur_pool`), SQLSTATE terstruktur
  (`pg_kode_galat_pungkasan`), prepared per sambungan
  (`pg_siapake`, `pg_takon_siyap`, `pg_lakokake_siyap`),
  migrasi lock timeout + tanpa transaksi
  (`pg_migrasi_atur`), query nonblocking handle polling
  (`pg_takon_miwiti`, `pg_takon_siyap_asil`), retry hanya
  transaksi idempoten eksplisit
  (`pg_rerembugan_idempoten`).
- **Operasi**: proxy tepercaya CIDR
  (`web.http_atur_proxy_tepercaya`, `X-Forwarded-*` hanya
  dari CIDR itu, request-id masuk tervalidasi), Prometheus
  (`web.http_metrik_prometheus`,
  `web.rute_dalan_metrik_prometheus`), readiness dependensi
  terpisah dari health (`web.rute_dalan_siyap`), konfigurasi
  berkas tervalidasi (`sistem.konfigurasi_waca`), rahasia
  lingkungan/berkas 0600 (`sistem.rahasia_saka_sakubeng`,
  `sistem.rahasia_saka_berkas`, nilai tidak pernah dicetak),
  log berkas rotasi ukuran
  (`web.http_atur_cathetan_berkas`), contoh deploy
  systemd/Docker/Nginx/Caddy/HAProxy di `deploy/`.

## Bukti pengujian

- Suite baru di VM Linux x86_64: server publik lanjutan
  **59/59** (`uji/server_publik_lanjutan_e2e.py`), TLS/ACME
  **38/38** (`uji/tls_acme_e2e.py`, melawan CA uji lokal),
  penyimpanan bersama **57/57** (`uji/bersama_e2e.py`,
  termasuk echo WebSocket berulang di sambungan yang sama),
  fondasi v0.21.0 **29/29** tetap hijau.
- Contoh `contoh-server-publik-lanjutan/` dikompile backend
  asli dan dibuktikan di loopback VM: curl HTTP/1.1 dan
  `--http2-prior-knowledge` (protokol `h2c` terbaca
  penangan), ETag 304, Range 206, pra-kompresi gzip, CORS
  preflight 204, `/siyap` readiness, metrik Prometheus,
  login salah ditolak lalu login benar dengan TOTP, sesi
  terbaca, antre + ambil kerja rampung, WebSocket 101 +
  echo, SIGTERM keluar 0.
- Unit systemd contoh lolos `systemd-analyze verify` (dengan
  ExecStart menunjuk binari contoh). Nginx/Caddy/HAProxy/
  Docker tidak ada di VM: berkasnya diperiksa manual dan
  **belum terverifikasi jalan**.
- Regresi lain di VM: trampolin6 31/31, njero 52/52, kata17
  84/84 self-hosted, Hansip 69/69, contoh 279/279
  self-hosted, tahap4a 460/460, 4b 778/778, 4c 50/50,
  4d 64/64, IDE 69/69, trapan 95/96 (satu gagal lama loader
  WebView2, sama seperti v0.21.0).
- Beban loopback VM x86_64 (4 worker, generator+server satu
  mesin, angka batas bawah kasar): h1 keep-alive 100
  sambungan 3.898 rps, h2c satu sambungan 50 stream 2.661
  stream/detik, h2c 50x10 stream 3.004/detik, TLS h1
  keep-alive 4.032 rps, TLS h2 20x10 stream 2.250/detik,
  sesi bersama SQLite 50 sambungan 2.629 rps, login Argon2
  8 sambungan 33 login/detik, semua skenario itu 0 galat.
  Klien lambat membaca 8 MiB tidak menahan klien cepat
  (4.258 rps, p50 1,767 ms selama klien lambat berjalan).
- Uji beban itu menemukan dua bug yang lalu **diperbaiki
  sebelum rilis**: (1) pesan WebSocket event kedua di
  sambungan yang sama men-segfault worker — sekarang echo
  berulang jalan dan suite bersama 57/57; (2) unggahan
  besar meledakkan RSS server (4x4 MiB menaikkan RSS puncak
  ke sekitar 2,36 GiB) — sesudah perbaikan RSS unggahan
  4x4 MiB terukur turun dari 838.296 menjadi 44.472 KiB.
- Soak campuran 600,1 detik persis (h1 30 sambungan, h2c
  10x10 stream, WebSocket 50 tahan+jantung, sesi bersama
  20 sambungan): 980.838 permintaan selesai, semua kode
  200; 30 galat sambungan h1 persis di batas 10.000
  permintaan per sambungan lalu klien menyambung lagi;
  28.286 ping jantung dijawab tanpa galat; server tetap
  hidup di akhir. RSS naik sekitar 142 MiB selama soak
  awal itu (puncak 159.540 KiB, masih di puncak saat
  selesai) sehingga stabilitas soak berhari-hari belum
  terbukti; soak h1 60 detik sesudah perbaikan bug
  menunjukkan RSS datar sesudah pemanasan.
- Fuzz parser 6.000 kasus (3.000 HTTP/1.1 rusak + 3.000
  HTTP/2 rusak, seed tetap): server tetap hidup, h1 dan
  h2c tetap 200, pid worker sama persis di semua 12
  pemeriksaan dan di akhir (tidak ada worker jatuh).

## Batas jujur

- Bukti baru VM Linux x86_64 loopback dan CA uji lokal.
  HP Ubuntu/Debian ARM64, PC Windows, internet
  publik sungguhan, dan Let's Encrypt produksi **belum
  terbukti** untuk v0.22.0.
- Penangan HTTP/2 sinkron berurutan per worker; penangan
  lambat menahan stream lain di worker itu. Tanpa server
  push dan Extended CONNECT.
- Windows: 1 worker WSAPoll tanpa IOCP; Schannel satu
  sertifikat HTTP/1.1, SNI/ALPN/h2 TLS/rotasi/ACME tidak
  diklaim dan gagal jelas, h2c polos boleh; Argon2id dan
  PostgreSQL Windows ditolak jelas.
- Cermin Rust diselaraskan sejauh perlu; paritas mutlak
  perilaku jaringan tidak dijanjikan. Bootstrap kompiler
  terbukti VM Linux x86_64 saja.
- WebSocket broadcast antarworker/antarinstans tidak ada;
  metrik/log/batas per-IP per worker seperti v0.21.0.
- `aset/` IDE tetap wajib di samping binari editor dan
  `pustaka/` wajib di samping `jowo` satu versi. HTML
  Windows tetap butuh WebView2 Runtime, tidak jalan di
  tanpa WebView2 Runtime; native cadangan dipakai di sana.
- Mode scripting web ala PHP belum dimulai; antreannya
  sesudah tahap server publik. Soak berhari-hari dan audit
  keamanan independen belum ada.
