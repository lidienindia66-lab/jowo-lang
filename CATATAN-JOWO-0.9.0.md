# Jowo v0.9.0 — Tahap 3D: Layanan Pindah

> **Ringkasan:** Catatan rilis **Jowo v0.9.0** (19 Desember 2026),
> versi yang berlaku sekarang. Isi utama: Tahap 3D memindahkan
> **layanan** sesudah Tahap 3C. Deklarasi 101 API tetap satu
> sumber di `pustaka/layanan/utama.jowo` dan logika backend
> aslinya kini ditulis dalam Jowo, sehingga program yang memakai
> `layanan` (HTTPS, SQLite, multipart/sesi/CSRF/sandi, PostgreSQL,
> kripto, WebSocket, klien HTTP aman, OAuth2) bisa dikompile
> `--backend=asli` Linux x86_64/aarch64 dan PE Windows tanpa
> `rustc`. Sintaks, API publik, dan baseline API tidak berubah;
> backend Rust tetap fitur penuh. Ini **bukan** lepas Rust total
> dan bukan seluruh Tahap 3 selesai. Bukti baru VM/Wine/qemu;
> HP ARM64 dan PC Windows, internet, dan penyedia OAuth2
> sungguhan untuk v0.9.0 belum terbukti.

19 Desember 2026. Rilis Tahap 3D di atas v0.8.0, atas pilihan
pemilik melanjutkan Tahap 3 pustaka pindah per modul.

## Yang benar-benar pindah

Baseline API tidak berubah: tepat **101 API** `layanan` — HTTPS
server/sesi/CSRF/multipart/`lolos_html` 16, SQLite 6, sandi
Argon2id 2, WebSocket server 9, PostgreSQL 18, kripto portabel
24, WebSocket klien 6, klien HTTP aman 4, OAuth2 16. Yang
berubah hanya badan backend aslinya:

| Bagian | Logika backend asli (Jowo) | Pustaka sistem |
|---|---|---|
| Kripto/encoding/acak | `pustaka/layanan/asli.jowo` | OpenSSL (Linux) / BCrypt (Windows) |
| SQLite/Argon2id/PostgreSQL | `pustaka/layanan/db_asli.jowo` | libsqlite3/`sqlite3.dll`, libargon2, libpq |
| Multipart/sesi/CSRF/WebSocket | `pustaka/layanan/sesi_asli.jowo` | — (logika Jowo) |
| TLS/HTTPS/HTTP aman/OAuth2 | `pustaka/layanan/net_asli.jowo` | OpenSSL (Linux) / Schannel SSPI (Windows) |

- Jalur backend asli tidak memakai `native/layanan.rs`. Backend
  Rust tetap memakai runtime native itu dengan perilaku lama,
  jadi tidak ada fitur yang turun demi migrasi. Backend Rust
  target Windows tetap menolak `layanan` jelas; yang dibuka
  adalah backend asli PE.
- Transport TLS terintegrasi dengan tabel sambungan web Tahap 3C,
  jadi penangan HTTPS bisa memakai fungsi `web` biasa.
- Intrinsik runtime internal `__asli_timbali_c` memanggil fungsi C
  dari alamat `dlopen`/`LoadLibraryExW`; ini bukan `unsafe`
  bebas untuk pengguna. DLL sistem Windows hanya dicari di
  System32; DLL pengguna di folder aplikasi + System32.

## Platform

- **Linux x86_64/aarch64 backend asli:** 101 API jalan, memakai
  pustaka sistem `libssl3`, `libsqlite3-0`, `libargon2-1`, dan
  `libpq5` (hanya dimuat saat `pg_...` pertama dipanggil;
  `JOWO_LIBPQ` dipertahankan). Pustaka tidak ada = galat jelas
  menyebut yang harus dipasang, bukan jalan tanpa kripto/TLS.
- **Windows PE backend asli:** kripto BCrypt (acak, SHA-256/512,
  HMAC, AES-256-GCM format `jowo1.`), encoding, `lolos_html`,
  multipart/sesi/CSRF, SQLite lewat `sqlite3.dll` x64 resmi di
  samping `.exe` (tidak dibundel diam-diam di zip Windows umum;
  ada di zip uji Windows dengan asal-usulnya), WebSocket
  server/klien `ws`/`wss`, HTTPS server Schannel, klien HTTP
  aman, dan OAuth2. **Argon2id dan PostgreSQL Windows ditolak
  jelas** karena tidak ada pustaka sistemnya; Argon2id tidak
  diganti PBKDF2 atau algoritma lemah lain, dan `sandi_cocog`
  mengembalikan salah.
- Batas satu ulir backend asli tetap: putaran peristiwa `poll`
  satu ulir, jabat tangan TLS dan penangan yang memblokir
  menahan sambungan lain. Hasil klien HTTP terakhir disimpan
  global, bukan per-ulir seperti backend Rust.

## Kontrak keamanan dipertahankan

TLS minimal 1.2; verifikasi CA, nama inang, dan SNI selalu hidup
(`JOWO_BERKAS_CA` untuk CA operator, tanpa melemahkan
verifikasi); endpoint OAuth2 wajib HTTPS kecuali loopback
pengembangan; redirect URI aman; PKCE S256; state/nonce; secret
hanya di body `client_secret_post`; secret/token tidak dicetak,
dicatat, atau dimasukkan pesan galat; JWT/JWK tetap belum ada
dan algoritma `none` tidak didukung; AES-256-GCM nonce acak
runtime format `jowo1.`; Argon2id; perbandingan waktu-tetap;
batas respons/frame/pesan; masking klien WebSocket, fragmentasi,
ping-pong, close; HTTP aman tidak mengikuti redirect otomatis
dan menolak `Content-Length` + `Transfer-Encoding` bersamaan;
SQLite parameter binding dan transaksi; PostgreSQL parameter,
pool, migrasi hanya maju, redaksi rahasia DSN; sesi/CSRF/
multipart berbatas dan jalur aman.

## Bukti uji

- Suite baru `uji/tahap3d_e2e.py`: diferensial Rust lawan asli
  persis (vektor SHA/HMAC/PKCE, AES-GCM, KDF Argon2id, SQLite),
  PATH jebakan rustc/cc/ld tidak pernah dipanggil, server HTTPS
  backend asli (sesi/CSRF/multipart), klien HTTP aman + `wss`,
  penolakan CA dan nama inang salah, OAuth2 mock lokal semua
  flow, galat libpq hilang jelas, PE/Wine, aarch64/qemu, berkas
  logika layanan hilang gagal jelas.
- Contoh deterministik `contoh/tahap3d_layanan/` tanpa internet
  dan tanpa rahasia sungguhan, berakhir `HASIL: LULUS`.
- Hasil persis di VM ini: Tahap 3D 27/27 (1 dilewati: sysroot
  aarch64 program layanan), PostgreSQL 16 sungguhan
  pool/migrasi/takon lulus, Tahap 3C 91/91, Tahap 3A 12/12,
  Tahap 3B 11/11, backend asli 47/47, struktur 43/43, Hansip
  69/69, typeck 94/94, modul 40/40, layanan portabel 65/65,
  PostgreSQL lama 51/51, cargo test 12/12. HTTPS server +
  klien HTTPS/wss PE lulus di Wine; `UJI-JOWO.bat` zip uji
  lulus di Wine; skrip uji Linux 29 lulus; simulasi pasang
  .deb lulus; SHA paket 6/6. Suite backend PE lama berhenti di
  timeout program GUI Wine/Xvfb di VM ini dan tidak diklaim
  lulus penuh.

## Yang belum pindah

Modul berikutnya yang belum pindah: **GUI/WebKit Linux** dan
**GUI/WebView2 Windows**. Kompiler Jowo tetap Rust; ini bukan
lepas Rust total. Paket dan skrip v0.8.0 jangan dipakai untuk
v0.9.0; tiap skrip `pasang-jowo-<versi>.sh` hanya untuk .deb
versinya sendiri.
