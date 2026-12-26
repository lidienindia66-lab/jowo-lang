# 12 — Layanan: SQLite, Kripto, WebSocket, OAuth2

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


## Tujuan

Setelah bab ini kamu tahu isi modul `layanan`: HTTPS, SQLite, WebSocket
server dan klien, unggahan multipart, sesi, CSRF, sandi Argon2id,
PostgreSQL, kriptografi portabel, klien HTTP aman, dan klien OAuth2 —
dan batasnya di tiap platform.

## Konsep dan batas platform (baca dulu)

- `nganggo layanan` adalah modul berat yang terpisah dari `web` dan
  `data`, karena memakai **OpenSSL + SQLite + Argon2** sistem.
- Sejak v0.9.0 Tahap 3D, `layanan` jalan di backend asli Linux dan Windows
  tanpa rustc: logikanya kode Jowo di
  `pustaka/layanan/asli.jowo`, `db_asli.jowo`, `sesi_asli.jowo`,
  dan `net_asli.jowo`. Linux memakai OpenSSL + libargon2 +
  libsqlite3 + libpq sistem. Windows memakai BCrypt/CNG untuk
  kripto dan Schannel/SSPI untuk TLS; SQLite lewat `sqlite3.dll`
  x64 resmi di samping `.exe`. Argon2id dan PostgreSQL di Windows
  backend asli ditolak jelas (tidak ada pustaka sistemnya, tidak
  diganti algoritma lemah).
- Prasyarat Ubuntu/Debian ARM64 di HP:

  ```bash
  sudo apt install libssl3 libsqlite3-0 libargon2-1
  ```

  PostgreSQL menambah `libpq5`, hanya dimuat saat `pg_...` pertama
  dipanggil.
- Deklarasi 101 API terlihat di `pustaka/layanan/utama.jowo`
  (blok `njero _layanan:`). Rincian kripto/WebSocket/OAuth2 di
  `LAYANAN-KRIPTO-WEBSOCKET-OAUTH2.md`.
- Bukti: uji VM Linux x86_64 (`uji/tahap3d_e2e.py` diferensial
  Rust lawan asli, HTTPS/sesi/CSRF/multipart, klien HTTP aman +
  wss, OAuth2 mock lokal; `uji/layanan_portabel_e2e.py` 65
  pemeriksaan), PE di Wine, dan aarch64 di qemu. Belum diuji di
  HP ARM64/PC Windows sungguhan; jangan diklaim terbukti di HP.
- Contoh deterministik: `uji/fixtures/contoh-lama/tahap3d_layanan/` (kompile
  `--backend=asli`, berakhir `HASIL: LULUS`).

## Kode lengkap 1: SQLite berparameter

Simpan sebagai `sqlite.jowo`:

```jowo
nganggo layanan

fungsi mlaku() -> asil<utuh, tulisan>:
    iki db = layanan.bukak_panyimpen("toko.db")?
    iki a = layanan.lakokake(db, "CREATE TABLE IF NOT EXISTS barang (jeneng TEXT PRIMARY KEY, stok INTEGER NOT NULL)", [])?
    iki b = layanan.lakokake(db, "INSERT OR REPLACE INTO barang (jeneng, stok) VALUES (?, ?)", ["kopi", "17"])?
    iki baris = layanan.takon_panyimpen(db, "SELECT jeneng, stok FROM barang WHERE jeneng = ?", ["kopi"])?
    nulis baris[0][0], baris[0][1]
    mbalekake Kasil(0)

cocogake mlaku():
    Kasil(n): nulis "rampung"
    Kliru(e): nulis "galat:", e
```

### Cara menjalankan satu per satu

1. `jowo hansip sqlite.jowo`
2. `jowo sqlite.jowo`
3. Jalankan lagi sekali: hasilnya sama, karena `INSERT OR REPLACE`.

### Keluaran

```text
kopi 17
rampung
```

Berkas `toko.db` dibuat di folder kerja saat ini (mode WAL).

### Penjelasan baris penting

- `layanan.bukak_panyimpen(jalur) -> asil<panyimpen, tulisan>` membuka
  atau membuat basis data SQLite.
- `layanan.lakokake(db, sql, isian) -> asil<utuh, tulisan>` menjalankan
  satu perintah yang mengubah data; `layanan.takon_panyimpen(db, sql,
  isian) -> asil<dhaptar<dhaptar<tulisan>>, tulisan>` untuk `SELECT`.
  Semua nilai hasil berupa tulisan; `NULL` menjadi `""`; hasil lebih dari
  100.000 baris adalah galat.
- Nilai pengguna selalu lewat `?` yang diikat (bind), jumlahnya harus
  persis. Nama seperti `x' OR 1=1 --` hanya menjadi tulisan biasa, bukan
  perintah SQL. Jangan pernah menempel masukan ke SQL dengan `+`.
- Satu panggilan satu perintah SQL.
- Transaksi: `layanan.wiwit_rerembugan(db)`,
  `layanan.rampungake_rerembugan(db)`, `layanan.batalake_rerembugan(db)`.
- `?` sesudah panggilan `asil` meneruskan `Kliru` ke pemanggil; itulah
  sebabnya `mlaku()` mengembalikan `asil<utuh, tulisan>`.

## Kode lengkap 2: kriptografi

Contoh nyata `uji/fixtures/contoh-lama/kriptografi/utama.jowo` — jalankan apa adanya:

```bash
jowo hansip uji/fixtures/contoh-lama/kriptografi/utama.jowo
jowo uji/fixtures/contoh-lama/kriptografi/utama.jowo
```

Keluaran utamanya (kotak enkripsi dan HMAC berubah tiap jalan karena kunci
acak baru):

```text
SHA-256(abc) = ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
asil dekripsi = cathetan rahasia
konteks kliru ditolak kanthi bener
biner bali = bita mentah
tandha cocog = true
sandi cocog = true
sandi kliru cocog = false
saka sandi = dibukak sandi
rampung
```

### Konsep kripto yang wajib dipahami

- Byte di API ini ditulis sebagai **base64url tanpa padding**; hash dan
  HMAC ditulis heksa kecil.
- `layanan.kripto_sha256(teks)` / `kripto_sha512` — sidik jari data.
  **Bukan** untuk sandi.
- `layanan.sandi_digawe(sandi)` — hash sandi login Argon2id; simpan hanya
  cithakannya. Periksa dengan `layanan.sandi_cocog(sandi, cithakan)`.
- `layanan.kripto_kunci_anyar()` — kunci 32 byte acak aman.
  `layanan.kripto_enkripsi(kunci, teks)` memakai AES-256-GCM OpenSSL,
  hasilnya berbentuk `jowo1....` dengan nonce acak buatan runtime.
  Pemakai tidak pernah memilih nonce/IV; tidak ada ECB/CBC.
  `layanan.kripto_dekripsi(kunci, kotak)` gagal jelas bila kunci salah
  atau kotak diubah.
- `kripto_enkripsi_konteks(kunci, teks, konteks)` mengikat kotak ke
  konteks (AAD), misalnya `"panganggo:7"`; konteks salah gagal dekripsi.
- `layanan.kripto_hmac_sha256(kunci, teks)` — tanda pesan; periksa dengan
  `layanan.padha_ajeg(a, b)` (banding waktu-tetap), bukan `==`.
- `layanan.acak_bita(cacah)` — byte acak aman 1..4096. Gagal berarti
  `Kliru`, tidak pernah jatuh ke acak lemah.
- `layanan.kripto_kunci_saka_sandi(sandi, uyah)` — kunci dari sandi
  Argon2id; uyah acak unik 16..64 byte disimpan bersama kotak.
- Jembatan berkas biner: `berkas_dadi_base64url` /
  `base64url_dadi_berkas` (atomik, maks 16 MiB).
- Kriptografi tidak dirakit sendiri di Jowo: backend Linux memakai
  OpenSSL dan libargon2 sistem. Kunci jangan ditulis di kode sumber;
  ambil dari lingkungan operator atau penyimpan rahasia, dan jangan
  dicetak/dicatat.

## HTTPS, sesi, CSRF, multipart

Contoh utuhnya `uji/fixtures/contoh-lama/layanan_aman/utama.jowo` (daftar/masuk, sesi kuki,
unggahan, WebSocket echo). Yang dipakai di contoh itu:

- `layanan.layani_https_alamat(alamat, port, sertifikat, kunci, pangolah)`
  — TLS minimal 1.2 OpenSSL, sertifikat/kunci PEM milik pengguna. Tanpa
  SNI/mTLS/HSTS otomatis.
- Sesi: `layanan.gawe_sesi(sapa)`, `layanan.sesi_sapa(p)`,
  `layanan.metu_sesi(p)`, `layanan.kirim_karo_sesi(klien, kode, isi,
  tandha, aman)`. Token 32 byte acak, kuki `sesi_jowo` HttpOnly
  SameSite=Lax, umur 12 jam. `layanan.atur_berkas_sesi(jalur)` membuat
  sesi awet di berkas 0600 yang hanya menyimpan cithakan SHA-256 token.
- CSRF: `layanan.tandha_csrf(p)` membuat tanda terikat sesi;
  `layanan.csrf_bener(p)` memeriksanya. Aplikasi wajib memanggilnya pada
  setiap perubahan keadaan, dan jangan mengubah keadaan lewat GET.
- Multipart: `layanan.cacah_bageyan(p)`, `jeneng_bageyan`, `isi_bageyan`,
  `jeneng_berkas_bageyan`, `simpen_bageyan(p, i, wadhah)`. Maks 32 bagian,
  isi total < 1 MiB, nama berkas diamankan, tidak pernah menimpa.
- `layanan.lolos_html(teks)` meloloskan HTML.

Contoh itu contoh belajar, bukan produksi: tanpa lockout login. Lihat
`AUDIT-KEAMANAN.md` dan `PRODUKSI.md` (bab 19).

## WebSocket server dan klien

Server (di dalam pangolah HTTP/HTTPS):

- `layanan.websocket_ana(p)`, `layanan.tampani_websocket(klien, p)`,
  `layanan.waca_pesen(klien) -> mbokmenawa<tulisan>`,
  `layanan.kirim_pesen(klien, isi)`, `layanan.nutup_websocket(klien)`.
- Biner: `waca_pesen_bita` / `kirim_pesen_bita` (base64url, maks 256 KiB),
  `websocket_ping`, `nutup_websocket_kode`.
- Batas: frame 64 KiB, pesan 256 KiB, mask klien wajib, timeout 5 menit.
  `Origin` browser harus sama dengan `Host` atau diizinkan
  `layanan.ngidini_asal_websocket(asal)`. Auth/sesi tetap urusan aplikasi.

Klien (`uji/fixtures/contoh-lama/websocket_klien/utama.jowo`):

- `layanan.websocket_nyambung(url, wates_ms) -> asil<utuh, tulisan>` —
  `wss://` TLS terverifikasi; `ws://` hanya loopback.
- `websocket_klien_kirim_teks/bita`, `websocket_klien_waca` (hasil
  `"teks:..."`, `"bita:<base64url>"`, atau `"tutup:<kode>"`),
  `websocket_klien_ping`, `websocket_klien_tutup`.
- Belum ada: ekstensi permessage-deflate, subprotocol pilihan, header
  khusus saat handshake, sambung ulang otomatis.

## Klien HTTP aman dan OAuth2

- `layanan.http_kirim(cara, url, sirah, isi, jinis_isi)` — https (http
  hanya loopback), TLS minimal 1.2, verifikasi sertifikat dan nama host
  selalu hidup dan tidak bisa dimatikan. Pengalihan tidak diikuti.
  Isi/header respons terakhir dibaca `http_isi_pungkasan()` /
  `http_sirah_pungkasan(nama)`; formulir dibuat `http_form(pasangan)`.
- OAuth2 klien: Authorization Code + PKCE S256
  (`oauth2_pkce_verifier_anyar`, `oauth2_pkce_tantangan`,
  `oauth2_kahanan_anyar`, `oauth2_url_idin`, `oauth2_urai_alih`,
  `oauth2_tukar_kode`), Device Flow (`oauth2_piranti_wiwit`,
  `oauth2_piranti_takon`), Client Credentials
  (`oauth2_kredensial_klien`), refresh (`oauth2_anyari`), cabut
  (`oauth2_cabut`), discovery (`oauth2_panemu`), userinfo
  (`oauth2_info_panganggo`). Hasil token JSON apa adanya, dibaca
  `oauth2_isi`/`oauth2_isi_utuh`, **jangan dicetak/dicatat**.
- JWT/`id_token` memang tidak ada API-nya. Verifikasi tanda tangan
  JWK belum terbukti, jadi tidak ada yang pura-pura memeriksa. Jangan
  percaya isi `id_token`; pakai userinfo lewat https.
- Semua titik layanan harus https (http hanya loopback untuk
  pengembangan lokal). Contoh `uji/fixtures/contoh-lama/oauth2/utama.jowo` membaca
  pengaturan dari lingkungan operator — itu memang konfigurasi operator,
  bukan langkah pemula; tanpa penyedia OAuth2 sungguhan contoh itu tidak
  bisa dijalankan sampai selesai. Periksa dengan Hansip saja:

  ```bash
  jowo hansip uji/fixtures/contoh-lama/oauth2/utama.jowo
  jowo hansip uji/fixtures/contoh-lama/websocket_klien/utama.jowo
  ```

## PostgreSQL

18 API `layanan.pg_...` lewat `libpq.so.5` sistem yang dimuat hanya saat
dipanggil. Alamat sambungan hanya dari lingkungan operator
(`JOWO_DATABASE_URL`, lalu `DATABASE_URL`); tidak ada argumen DSN dan
galat dibersihkan dari sandi. Pool: `pg_bukak_pool`, `pg_jupuk_sambungan`,
`pg_balekake_sambungan`, `pg_tutup_pool`. Kueri berparameter `$1..$n`:
`pg_takon`, `pg_lakokake` (dan versi `_nul` untuk NULL sungguhan). Hasil:
`pg_cacah_baris/kolom`, `pg_jeneng_kolom`, `pg_kothak`, `pg_tutup_asil`.
Transaksi dan migrasi berurutan: `pg_wiwit_rerembugan` dan kawan-kawannya,
`pg_migrasi`. Contoh: `uji/fixtures/contoh-lama/produksi_postgres/utama.jowo`. Perlu server
PostgreSQL sungguhan dan paket `libpq5`; TLS PostgreSQL belum diuji E2E.

## Latihan kecil

1. Tambahkan barang kedua ke `sqlite.jowo`, lalu `SELECT` semua baris
   terurut nama dan cetak satu per satu.
2. Di contoh kriptografi, ubah satu aksara kotak enkripsi sebelum
   dekripsi dan amati `Kliru`-nya.
3. Jalankan `uji/fixtures/contoh-lama/layanan_aman` dengan sertifikat lokal buatan sendiri
   mengikuti komentar di kepala berkasnya, lalu buka
   `https://localhost:8443/` (browser akan memperingatkan sertifikat
   buatan sendiri; itu wajar untuk lokal).

## Kesalahan umum

- **Argon2id/PostgreSQL Windows.** Di Windows, backend asli juga menolaknya
  dengan pesan jelas karena pustaka sistemnya tidak ada. Itu batas yang
  disengaja, bukan bug instalasi.
- **Menempel masukan ke SQL.** Selalu `?` berparameter, di SQLite maupun
  PostgreSQL.
- **Memakai SHA-256 untuk sandi.** Sandi login memakai
  `sandi_digawe`/`sandi_cocog` (Argon2id).
- **Menyimpan kunci/token di kode atau mencetaknya.** Kunci dari
  penyimpan rahasia; token OAuth2 jangan dicatat.
- **Mengira `ws://` ke internet boleh.** Klien hanya loopback untuk
  `ws://`; di luar itu `wss://` terverifikasi.
- **Mempercayai `id_token`.** Tidak ada verifikasi JWT; pakai userinfo.
