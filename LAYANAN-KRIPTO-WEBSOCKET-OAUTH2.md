# Layanan portabel: kripto, WebSocket, OAuth2

> Penjelasan dokumen ini memakai bahasa Indonesia. Sintaks, kata
> kunci, nama API, dan contoh kode Jowo tetap seperti aslinya.
> Dokumen ini pertama ditulis untuk Jowo v0.9.0 Tahap 3D dan
> diperbarui sesudahnya; logika backend aslinya kode Jowo di
> pustaka. Modul `layanan` jalan di Linux dan Windows, kecuali
> Argon2id dan PostgreSQL di Windows yang ditolak jelas.

## Ringkasan untuk pemula

Semua API di dokumen ini ada di satu modul ringkas yang sama:

```jowo
nganggo layanan
```

Lalu panggil misalnya `layanan.kripto_sha256("abc")`. Isinya empat
kelompok:

1. **Kripto** — byte acak aman, hash SHA-256/SHA-512, HMAC,
   enkripsi AES-256-GCM, kunci dari sandi Argon2id, dan hash sandi
   untuk login.
2. **WebSocket** — server biner/ping/tutup berkode, dan klien
   `ws://`/`wss://`.
3. **Klien HTTP aman** — permintaan HTTPS sempit yang dipakai OAuth2
   dan tersedia umum.
4. **OAuth2 klien** — Authorization Code + PKCE, Client Credentials,
   Device Flow, refresh, cabut token, userinfo, dan discovery.
   **JWT/`id_token` sengaja tidak ada API-nya** (lihat bagian
   OAuth2).

Batas yang wajib diketahui sebelum memakai:

- **Linux:** backend Rust bawaan dan backend asli sama-sama jalan.
  Kripto/TLS memakai OpenSSL dan libargon2 sistem, tanpa
  kriptografi buatan tangan. Logika backend asli adalah kode Jowo
  di `pustaka/layanan/*_asli.jowo` (Tahap 3D v0.9.0).
- **Windows:** backend asli PE jalan untuk kripto BCrypt/CNG,
  WebSocket `ws`/`wss`, HTTPS Schannel, klien HTTP aman, OAuth2,
  dan SQLite lewat `sqlite3.dll` resmi di samping `.exe`.
  Argon2id dan PostgreSQL Windows ditolak jelas. Backend Rust
  target Windows tetap menolak `layanan`. Bukti Windows baru
  Wine; PC sungguhan belum.
- Prasyarat sama seperti layanan lama: `libssl3 libsqlite3-0
  libargon2-1` (Ubuntu/Debian), program tidak statis.
- Nama, tipe, dan bentuk data tidak mengikat Rust/OpenSSL: fungsi
  terlihat di blok `njero _layanan:` dalam
  `pustaka/layanan/utama.jowo` (101 fungsi: 47 lama HTTPS/SQLite/
  WebSocket teks/multipart/sesi/CSRF/sandi/PostgreSQL yang tidak
  berubah, ditambah 54 baru di dokumen ini).
- Yang terbukti: Linux x86_64 VM lewat
  `uji/layanan_portabel_e2e.py` (65 pemeriksaan) plus regresi
  `layanan_e2e`, `layanan_jowo_e2e`, `njero_e2e`, dan
  `struktur_pustaka_e2e`. HP ARM64 belum diuji untuk API baru ini.

Cara membaca penjelasan API di bawah: setiap API dijelaskan satu per
satu dengan **tujuan**, **contoh panggilan**, **hasil**, dan
**batas/kesalahan umum**. Banyak API mengembalikan
`asil<..., tulisan>`: `Kasil(nilai)` bila berhasil dan
`Kliru(pesan)` bila gagal; di dalam fungsi yang juga mengembalikan
`asil`, tanda `?` meneruskan `Kliru` ke pemanggil. Contoh lengkap
yang bisa dijalankan ada di `uji/fixtures/contoh-lama/kriptografi/utama.jowo`,
`uji/fixtures/contoh-lama/websocket_klien/utama.jowo`, dan `uji/fixtures/contoh-lama/oauth2/utama.jowo`.

## Daftar isi

- [Wakil byte](#wakil-byte)
- [Kripto](#kripto)
- [WebSocket](#websocket)
- [Klien HTTP aman](#klien-http-aman)
- [OAuth2 klien](#oauth2-klien)
- [Uji](#uji)

## Wakil byte

Semua byte di API baru ditulis sebagai **tulisan base64url tanpa
padding** (RFC 4648 §5), kecuali hash/HMAC yang heksa kecil.
Alasan: whitelist fungsi `njero` belum punya `dhaptar<utuh>`
seperti API berkas `waca_bita`/`simpen_bita`; menambah tipe itu
menyentuh inti kompiler, jadi dipilih wakil tulisan yang jelas dan
konsisten. Jembatan berkas biner: `berkas_dadi_base64url` dan
`base64url_dadi_berkas` (atomik, maks 16 MiB). Dekode base64url
ketat: padding `=`, karakter asing, panjang mod 4 = 1, dan bit sisa
bukan nol ditolak, sehingga satu byte hanya punya satu tulisan.

Kesalahan umum: mengirim base64 biasa yang memakai `+`, `/`, atau
padding `=` akan ditolak; ubah dulu dengan API konversi di bawah
atau hasilkan byte-nya lewat `acak_bita`/`base64url_saka_teks`.

## Kripto

Contoh lengkap: `uji/fixtures/contoh-lama/kriptografi/utama.jowo`. Peringatan umum:
kunci jangan ditulis di kode sumber — ambil dari lingkungan atau
penyimpan rahasia. Hash SHA bukan untuk sandi; untuk sandi pakai
`sandi_digawe`/`sandi_cocog`.

### `acak_bita(cacah)`

- **Tipe:** `(utuh) -> asil<tulisan, tulisan>`
- **Tujuan:** membuat byte acak aman, misalnya untuk uyah (salt)
  atau token.
- **Contoh:** `iki uyah = layanan.acak_bita(16)?`
- **Hasil:** `Kasil(tulisan base64url)` berisi 1..4096 byte acak
  aman OpenSSL `RAND_bytes`.
- **Batas/kesalahan umum:** jumlah di luar 1..4096 gagal. Gagal =
  `Kliru`, tidak pernah jatuh ke acak lemah.

### `base64url_saka_teks(teks)`

- **Tipe:** `(&tulisan) -> tulisan`
- **Tujuan:** mengubah teks menjadi wakil byte base64url.
- **Contoh:** `iki bita = layanan.base64url_saka_teks("bita mentah")`
- **Hasil:** tulisan base64url tanpa padding.
- **Batas/kesalahan umum:** ini pengkodean byte teks, bukan
  enkripsi; isinya bisa dibaca siapa pun yang mendekode.

### `teks_saka_base64url(data)`

- **Tipe:** `(&tulisan) -> asil<tulisan, tulisan>`
- **Tujuan:** kebalikan `base64url_saka_teks`.
- **Contoh:** `iki teks = layanan.teks_saka_base64url(bita)?`
- **Hasil:** `Kasil(teks)`.
- **Batas/kesalahan umum:** menolak base64url tidak ketat dan hasil
  yang bukan UTF-8 dengan `Kliru`.

### `heksa_saka_teks(teks)`

- **Tipe:** `(&tulisan) -> tulisan`
- **Tujuan:** mengubah teks menjadi heksa kecil.
- **Contoh:** `iki heksa = layanan.heksa_saka_teks("abc")`
- **Hasil:** tulisan heksa kecil.
- **Batas/kesalahan umum:** sama seperti base64url, ini pengkodean,
  bukan perlindungan rahasia.

### `teks_saka_heksa(data)`

- **Tipe:** `(&tulisan) -> asil<tulisan, tulisan>`
- **Tujuan:** kebalikan `heksa_saka_teks`.
- **Contoh:** `iki teks = layanan.teks_saka_heksa(heksa)?`
- **Hasil:** `Kasil(teks)`.
- **Batas/kesalahan umum:** dekode ketat panjang genap; heksa ganjil
  atau karakter asing ditolak, hasil bukan UTF-8 juga ditolak.

### `heksa_saka_base64url(data)`

- **Tipe:** `(&tulisan) -> asil<tulisan, tulisan>`
- **Tujuan:** konversi byte dari base64url ke heksa kecil.
- **Contoh:** `iki heksa = layanan.heksa_saka_base64url(data)?`
- **Hasil:** `Kasil(heksa)`.
- **Batas/kesalahan umum:** masukan harus base64url ketat tanpa
  padding.

### `base64url_saka_heksa(data)`

- **Tipe:** `(&tulisan) -> asil<tulisan, tulisan>`
- **Tujuan:** konversi byte dari heksa ke base64url.
- **Contoh:** `iki bita = layanan.base64url_saka_heksa(heksa)?`
- **Hasil:** `Kasil(base64url)`.
- **Batas/kesalahan umum:** masukan heksa harus sah dan panjangnya
  genap.

### `berkas_dadi_base64url(jalur)`

- **Tipe:** `(&tulisan) -> asil<tulisan, tulisan>`
- **Tujuan:** membaca berkas biner menjadi base64url, misalnya
  sebelum dienkripsi dengan `kripto_enkripsi_bita`.
- **Contoh:** `iki data = layanan.berkas_dadi_base64url("foto.bin")?`
- **Hasil:** `Kasil(base64url isi berkas)`.
- **Batas/kesalahan umum:** hanya berkas biasa maks 16 MiB; berkas
  lebih besar atau bukan berkas biasa gagal `Kliru`.

### `base64url_dadi_berkas(jalur, data)`

- **Tipe:** `(&tulisan, &tulisan) -> asil<utuh, tulisan>`
- **Tujuan:** menulis byte base64url kembali menjadi berkas.
- **Contoh:** `iki cacah = layanan.base64url_dadi_berkas("salinan.bin", data)?`
- **Hasil:** `Kasil(jumlah byte)`; tulis atomik (izin berkas
  mengikuti umask, seperti `simpen_bita`).
- **Batas/kesalahan umum:** data harus base64url ketat; kegagalan
  tulis adalah `Kliru`, bukan berkas setengah jadi yang diklaim
  berhasil.

### `kripto_sha256(teks)` dan `kripto_sha512(teks)`

- **Tipe:** `(&tulisan) -> tulisan`
- **Tujuan:** sidik jari (hash) teks untuk memeriksa isi tidak
  berubah.
- **Contoh:** `nulis layanan.kripto_sha256("abc")`
- **Hasil:** heksa kecil hash SHA-256 atau SHA-512.
- **Batas/kesalahan umum:** **bukan untuk sandi** dan bukan
  enkripsi; hash tidak bisa dibalik menjadi teks, tetapi teks pendek
  yang mudah ditebak tetap mudah ditebak dari hash-nya.

### `kripto_sha256_bita(data)` dan `kripto_sha512_bita(data)`

- **Tipe:** `(&tulisan) -> asil<tulisan, tulisan>`
- **Tujuan:** hash byte mentah yang diwakili base64url.
- **Contoh:** `iki sidik = layanan.kripto_sha256_bita(data)?`
- **Hasil:** `Kasil(heksa kecil)`.
- **Batas/kesalahan umum:** masukan harus base64url ketat; salah
  wakil menghasilkan `Kliru`.

### `kripto_hmac_sha256(kunci, teks)`

- **Tipe:** `(&tulisan, &tulisan) -> asil<tulisan, tulisan>`
- **Tujuan:** tanda tangan pesan (HMAC) supaya penerima bisa
  memeriksa pesan tidak diubah pihak yang tidak tahu kunci.
- **Contoh:** `iki tandha = layanan.kripto_hmac_sha256(kunci, "pesen")?`
- **Hasil:** `Kasil(heksa HMAC-SHA256)`.
- **Batas/kesalahan umum:** kunci base64url 16..1024 byte; kunci
  terlalu pendek/panjang atau bukan base64url gagal. Periksa tanda
  dengan `padha_ajeg`, bukan `==` biasa.

### `kripto_hmac_sha256_bita(kunci, data)`

- **Tipe:** `(&tulisan, &tulisan) -> asil<tulisan, tulisan>`
- **Tujuan:** HMAC untuk byte mentah base64url.
- **Contoh:** `iki tandha = layanan.kripto_hmac_sha256_bita(kunci, data)?`
- **Hasil:** `Kasil(heksa HMAC)`.
- **Batas/kesalahan umum:** kunci base64url 16..1024 byte dan data
  base64url ketat.

### `padha_ajeg(a, b)`

- **Tipe:** `(&tulisan, &tulisan) -> bolean`
- **Tujuan:** membandingkan token/tanda dengan waktu-tetap supaya
  lama perbandingan tidak membocorkan posisi beda pertama.
- **Contoh:** `iki cocog = layanan.padha_ajeg(tandha, tandha_diarep)`
- **Hasil:** `true` bila sama persis, `false` bila beda.
- **Batas/kesalahan umum:** beda panjang tetap `salah`/`false`
  (panjangnya sendiri tidak disembunyikan).

### `kripto_kunci_anyar()`

- **Tipe:** `() -> asil<tulisan, tulisan>`
- **Tujuan:** membuat kunci enkripsi baru.
- **Contoh:** `iki kunci = layanan.kripto_kunci_anyar()?`
- **Hasil:** `Kasil(kunci 32 byte acak aman base64url)`.
- **Batas/kesalahan umum:** kunci hasil harus disimpan aman di luar
  kode sumber; kehilangan kunci berarti kotak enkripsi tidak bisa
  dibuka.

### `kripto_enkripsi(kunci, teks)`

- **Tipe:** `(&tulisan, &tulisan) -> asil<tulisan, tulisan>`
- **Tujuan:** mengenkripsi teks dengan AES-256-GCM.
- **Contoh:** `iki kotak = layanan.kripto_enkripsi(kunci, "cathetan rahasia")?`
- **Hasil:** `Kasil(kotak)` berformat berversi di bawah.
- **Batas/kesalahan umum:** kunci harus persis 32 byte base64url,
  data maks 16 MiB. Mengenkripsi teks yang sama dua kali menghasilkan
  kotak berbeda karena nonce selalu acak baru — itu benar, bukan bug.

### `kripto_dekripsi(kunci, kotak)`

- **Tipe:** `(&tulisan, &tulisan) -> asil<tulisan, tulisan>`
- **Tujuan:** membuka kotak dari `kripto_enkripsi`.
- **Contoh:** `iki teks = layanan.kripto_dekripsi(kunci, kotak)?`
- **Hasil:** `Kasil(teks asli)`.
- **Batas/kesalahan umum:** verifikasi tag gagal = `Kliru` jelas.
  Kunci salah atau kotak diubah tidak mengembalikan data yang belum
  terverifikasi.

### `kripto_enkripsi_bita(kunci, data)` dan `kripto_dekripsi_bita(kunci, kotak)`

- **Tipe:** `(&tulisan, &tulisan) -> asil<tulisan, tulisan>`
- **Tujuan:** enkripsi/dekripsi byte mentah; data dan hasil
  base64url.
- **Contoh:** `iki kotak = layanan.kripto_enkripsi_bita(kunci, data)?`
- **Hasil:** `Kasil(kotak)` atau `Kasil(base64url data asli)`.
- **Batas/kesalahan umum:** kunci persis 32 byte base64url, data
  maks 16 MiB, masukan biner harus base64url ketat.

### `kripto_enkripsi_konteks(kunci, teks, konteks)` dan `kripto_dekripsi_konteks(kunci, kotak, konteks)`

- **Tipe:** 3× `&tulisan` `-> asil<tulisan, tulisan>`
- **Tujuan:** mengikat kotak ke konteksnya (AAD), misalnya
  `"panganggo:7"`, supaya kotak tidak bisa dipindah ke tempat lain.
- **Contoh:** `iki kotak = layanan.kripto_enkripsi_konteks(kunci, "isi", "panganggo:7")?`
- **Hasil:** `Kasil(kotak)` / `Kasil(teks)`.
- **Batas/kesalahan umum:** konteks maks 64 KiB, harus sama persis
  saat dekripsi, dan tidak disimpan di kotak — aplikasi harus tahu
  konteks yang benar sendiri. Konteks salah gagal dekripsi walau
  kunci benar.

Format enkripsi berversi: `jowo1.` + base64url(nonce 12 byte ||
ciphertext || tag 16 byte), AES-256-GCM OpenSSL. Nonce selalu dibuat
runtime dari acak aman setiap enkripsi; pemakai tidak pernah memilih
nonce/IV, dan tidak ada ECB/CBC di API ini. Kunci harus persis 32
byte base64url. Data maks 16 MiB. Kunci salah, konteks salah, atau
kotak diubah semuanya gagal dekripsi tanpa mengembalikan data yang
belum terverifikasi. Salinan kunci di memori dibersihkan sebisa
mungkin, tanpa jaminan semua salinan hilang. Kunci jangan ditulis di
kode sumber: ambil dari lingkungan atau penyimpan rahasia.

### `kripto_kunci_saka_sandi(sandi, uyah)`

- **Tipe:** `(&tulisan, &tulisan) -> asil<tulisan, tulisan>`
- **Tujuan:** menurunkan kunci enkripsi dari sandi pengguna.
- **Contoh:** `iki kunci = layanan.kripto_kunci_saka_sandi(sandi, uyah)?`
- **Hasil:** `Kasil(kunci base64url)` dari Argon2id t=2, m=19 MiB,
  p=1.
- **Batas/kesalahan umum:** uyah base64url 16..64 byte acak unik
  (buat dengan `acak_bita`), disimpan bersama kotak. Uyah yang sama
  untuk semua pengguna atau uyah yang tidak disimpan membuat sandi
  yang benar pun tidak bisa membuka kotak.

### `sandi_digawe(sandi)` dan `sandi_cocog(sandi, cithakan)`

- **Tipe:** lama, tidak berubah.
- **Tujuan:** hash sandi Argon2id untuk login dan memeriksa sandi
  saat masuk.
- **Contoh:** `iki cithakan = layanan.sandi_digawe(sandi)?` lalu
  `iki cocog = layanan.sandi_cocog(sandi, cithakan)`.
- **Hasil:** cithakan yang boleh disimpan; pemeriksaan menghasilkan
  benar/salah.
- **Batas/kesalahan umum:** simpan hanya cithakannya, jangan pernah
  menyimpan sandi aslinya. Ini bukan enkripsi yang bisa dibalik.

## WebSocket

Server lama tidak berubah: `websocket_ana`, `tampani_websocket`,
`waca_pesen` (teks; biner ditolak close 1003), `kirim_pesen`,
`nutup_websocket`, `ngidini_asal_websocket`. API baru di server
dijelaskan satu per satu di bawah; `klien` di sini adalah sambungan
klien yang diterima server.

### `waca_pesen_bita(klien)` (server)

- **Tipe:** `(&sambungan) -> mbokmenawa<tulisan>`
- **Tujuan:** membaca pesan biner dari klien.
- **Contoh:** `iki pesen = layanan.waca_pesen_bita(klien)`
- **Hasil:** `Ana(base64url)` untuk pesan biner, `OraAna` bila tidak
  ada pesan biner yang terbaca.
- **Batas/kesalahan umum:** pesan teks ditolak close 1003; untuk teks
  pakai `waca_pesen` lama. Jangan mencampur bacaan teks dan biner
  tanpa menyadari penolakan ini.

### `kirim_pesen_bita(klien, data)` (server)

- **Tipe:** `(&sambungan, &tulisan) -> bolean`
- **Tujuan:** mengirim pesan biner ke klien.
- **Contoh:** `iki kasil = layanan.kirim_pesen_bita(klien, data)`
- **Hasil:** `true` bila terkirim.
- **Batas/kesalahan umum:** data base64url maks 256 KiB; data bukan
  base64url ketat atau terlalu besar gagal.

### `websocket_ping(klien, data)` (server)

- **Tipe:** `(&sambungan, &tulisan) -> bolean`
- **Tujuan:** mengirim ping untuk memeriksa sambungan masih hidup.
- **Contoh:** `iki kasil = layanan.websocket_ping(klien, data)`
- **Hasil:** `true` bila ping terkirim.
- **Batas/kesalahan umum:** payload maks 125 byte; pong klien
  diabaikan saat baca berikut, ping klien selalu dijawab pong
  otomatis.

### `nutup_websocket_kode(klien, kode)` (server)

- **Tipe:** `(&sambungan, utuh) -> bolean`
- **Tujuan:** menutup sambungan dengan kode close tertentu.
- **Contoh:** `iki kasil = layanan.nutup_websocket_kode(klien, 1000)`
- **Hasil:** `true` bila penutupan terkirim.
- **Batas/kesalahan umum:** kode hanya 1000..1014 selain 1005/1006,
  atau 3000..4999; kode di luar itu ditolak.

Batas server tetap: frame 64 KiB, pesan 256 KiB, fragmentasi
digabung, frame kontrol boleh menyela, mask klien wajib, RSV
ditolak, timeout 5 menit.

Klien baru memakai tanda `utuh` dari runtime, maks 64 per proses.
Contoh lengkap: `uji/fixtures/contoh-lama/websocket_klien/utama.jowo` (URL dari
`WS_JOWO_URL`, bawaan `ws://127.0.0.1:8765/ws`).

### `websocket_nyambung(url, wates_ms)` (klien)

- **Tipe:** `(&tulisan, utuh) -> asil<utuh, tulisan>`
- **Tujuan:** menyambung ke server WebSocket.
- **Contoh:** `iki tandha = layanan.websocket_nyambung(url, 10000)?`
- **Hasil:** `Kasil(tandha)` untuk API klien berikutnya.
- **Batas/kesalahan umum:** `wss://` TLS terverifikasi; `ws://`
  hanya loopback. Handshake diperiksa: 101, Upgrade/Connection,
  `Sec-WebSocket-Accept` persis, ekstensi tak dirundingkan ditolak.
  Tidak mengirim Origin (klien bukan browser). Batas 100..60000 ms
  (timeout soket dibulatkan ke detik).

### `websocket_klien_kirim_teks(tandha, teks)` (klien)

- **Tipe:** `(utuh, &tulisan) -> asil<utuh, tulisan>`
- **Tujuan:** mengirim pesan teks.
- **Contoh:** `iki a = layanan.websocket_klien_kirim_teks(tandha, "halo")?`
- **Hasil:** `Kasil(utuh)` penanda keberhasilan kirim.
- **Batas/kesalahan umum:** maks 256 KiB, frame selalu dimask mask
  acak baru. Tanda yang sudah ditutup tidak sah lagi.

### `websocket_klien_kirim_bita(tandha, data)` (klien)

- **Tipe:** `(utuh, &tulisan) -> asil<utuh, tulisan>`
- **Tujuan:** mengirim pesan biner base64url.
- **Contoh:** `iki a = layanan.websocket_klien_kirim_bita(tandha, layanan.base64url_saka_teks("bita"))?`
- **Hasil:** `Kasil(utuh)` penanda keberhasilan kirim.
- **Batas/kesalahan umum:** data base64url ketat, maks 256 KiB.

### `websocket_klien_waca(tandha, wates_ms)` (klien)

- **Tipe:** `(utuh, utuh) -> asil<tulisan, tulisan>`
- **Tujuan:** membaca satu pesan dari server.
- **Contoh:** `iki wangsulan = layanan.websocket_klien_waca(tandha, 10000)?`
- **Hasil:** `Kasil("teks:...")`, `Kasil("bita:<base64url>")`, atau
  `Kasil("tutup:<kode>")` (1005 bila tanpa kode; tanda lalu tidak
  sah). Ping server dijawab pong, pong diabaikan, fragmentasi
  digabung.
- **Batas/kesalahan umum:** periksa awalan hasilnya sebelum memakai
  isinya; sesudah `tutup:` jangan memakai tanda itu lagi.

### `websocket_klien_ping(tandha, data)` (klien)

- **Tipe:** `(utuh, &tulisan) -> asil<utuh, tulisan>`
- **Tujuan:** mengirim ping dari klien.
- **Contoh:** `iki a = layanan.websocket_klien_ping(tandha, layanan.base64url_saka_teks("ping"))?`
- **Hasil:** `Kasil(utuh)` penanda keberhasilan kirim; pong diabaikan
  saat baca berikutnya.
- **Batas/kesalahan umum:** payload maks 125 byte.

### `websocket_klien_tutup(tandha, kode)` (klien)

- **Tipe:** `(utuh, utuh) -> asil<utuh, tulisan>`
- **Tujuan:** menutup sambungan klien dengan kode close.
- **Contoh:** `iki a = layanan.websocket_klien_tutup(tandha, 1000)?`
- **Hasil:** `Kasil(utuh)`; close dikirim lalu sambungan ditutup.
- **Batas/kesalahan umum:** tidak menunggu balasan close dari server;
  tanda tidak dipakai lagi sesudah ditutup.

Frame/pesan klien maks 256 KiB. Satu tanda sebaiknya dibaca satu
utas (thread) saja; kirim dari utas lain aman per frame. Frame
server yang dimask, RSV, UTF-8 teks rusak, dan pelanggaran lain
menjadi `Kliru` sesudah close 1002/1007/1009 dikirim. Belum ada:
ekstensi (permessage-deflate), subprotocol pilihan, header khusus
(misalnya Authorization) saat handshake, dan sambung ulang otomatis.

## Klien HTTP aman

Dipakai OAuth2 dan tersedia umum, sengaja sempit. Peringatan:
redirect tidak diikuti, jadi kode 3xx harus ditangani aplikasi
sendiri dan jangan meneruskan header rahasia ke alamat redirect
tanpa memeriksa tujuannya.

### `http_kirim(cara, url, sirah, isi, jinis_isi)`

- **Tipe:** `(&tulisan, &tulisan, &dhaptar<tulisan>, &tulisan,
  &tulisan) -> asil<utuh, tulisan>`
- **Tujuan:** mengirim satu permintaan HTTP/HTTPS.
- **Contoh:** `iki status = layanan.http_kirim("GET", url, sirah, "", "")?`
  dengan `sirah` daftar tulisan `"Jeneng: nilai"`.
- **Hasil:** `Kasil(kode status)`; isi dan header respons dibaca
  dengan dua API berikut di utas yang sama.
- **Batas/kesalahan umum:** cara hanya
  GET/POST/PUT/PATCH/DELETE/HEAD; URL https (http hanya loopback);
  sirah maks 32, dan `Host`/`Content-Length`/`Connection`/
  `Transfer-Encoding` diatur runtime serta ditolak bila diisi
  sendiri. Isi permintaan maks 1 MiB, timeout soket 10 detik.

### `http_isi_pungkasan()`

- **Tipe:** `() -> tulisan`
- **Tujuan:** mengambil isi respons `http_kirim` terakhir.
- **Contoh:** `iki isi = layanan.http_isi_pungkasan()`
- **Hasil:** isi respons terakhir di utas ini (UTF-8, maks 1 MiB).
- **Batas/kesalahan umum:** harus dibaca di utas yang sama sesudah
  `http_kirim`; permintaan berikutnya menimpa isi ini.

### `http_sirah_pungkasan(jeneng)`

- **Tipe:** `(&tulisan) -> tulisan`
- **Tujuan:** mengambil satu header respons terakhir.
- **Contoh:** `iki jinis = layanan.http_sirah_pungkasan("Content-Type")`
- **Hasil:** nilai header, kosong bila tidak ada.
- **Batas/kesalahan umum:** sama seperti isi: hanya respons terakhir
  di utas ini.

### `http_form(pasangan)`

- **Tipe:** `(&dhaptar<tulisan>) -> asil<tulisan, tulisan>`
- **Tujuan:** membuat badan formulir
  `application/x-www-form-urlencoded`.
- **Contoh:** `iki isi = layanan.http_form(pasangan)?` dengan
  `pasangan` daftar bergantian kunci/nilai.
- **Hasil:** `Kasil(tulisan terkode persen)`.
- **Batas/kesalahan umum:** jumlah isi daftar harus berpasangan
  kunci/nilai; daftar ganjil adalah kesalahan pemanggil.

Redirect tidak diikuti: kode 3xx dikembalikan apa adanya. Respons
chunked/Content-Length/tutup sambungan didukung; Content-Length +
Transfer-Encoding bersamaan dan Content-Length ganda berbeda
ditolak. Header respons maks 64 KiB/100, timeout soket 10 detik, isi
permintaan maks 1 MiB. TLS klien: TLS minimal 1.2, verifikasi rantai
sertifikat CA sistem, nama host, dan SNI (selain IP literal) selalu
hidup, tidak ada pilihan mematikannya. CA tambahan hanya dari
lingkungan operator `JOWO_BERKAS_CA` (berkas PEM, misalnya CA
pribadi/lokal); bila disetel tetapi tidak bisa dimuat, itu galat
jelas, bukan diam-diam diabaikan.

## OAuth2 klien

Semua titik layanan harus https (http hanya loopback untuk
pengembangan lokal yang dinyatakan di URL itu sendiri).
`redirect_uri` harus https atau http loopback, tanpa fragment dan
tanpa pengguna/sandi di URL. Rahasia dan token tidak pernah ditulis
ke catatan atau pesan galat; hasil token adalah JSON apa adanya dan
jangan dicetak/dicatat aplikasi. Galat dari penyedia berbentuk
`"<kode_error>: <keterangan> (HTTP <status>)"` hanya dari field
`error`/`error_description` yang dibersihkan.

Contoh lengkap: `uji/fixtures/contoh-lama/oauth2/utama.jowo`, semua pengaturan dari
lingkungan (`OAUTH2_TITIK_IDIN`, `OAUTH2_TITIK_TOKEN`,
`OAUTH2_TITIK_PIRANTI`, `OAUTH2_KLIEN_ID`, `OAUTH2_ALIH`,
`OAUTH2_RAHASIA` dan `OAUTH2_RUANG` opsional), tanpa rahasia tertanam
dan token tidak dicetak.

### `oauth2_pkce_verifier_anyar()`

- **Tipe:** `() -> asil<tulisan, tulisan>`
- **Tujuan:** membuat verifier PKCE rahasia untuk satu alur
  Authorization Code.
- **Contoh:** `iki verifier = layanan.oauth2_pkce_verifier_anyar()?`
- **Hasil:** `Kasil(32 byte acak aman base64url, 43 karakter)`.
- **Batas/kesalahan umum:** simpan rahasia di sesi; jangan dikirim
  ke browser, yang dikirim hanya tantangannya. Verifier baru untuk
  setiap alur.

### `oauth2_pkce_tantangan(verifier)`

- **Tipe:** `(&tulisan) -> asil<tulisan, tulisan>`
- **Tujuan:** membuat tantangan PKCE S256 dari verifier.
- **Contoh:** `iki tantangan = layanan.oauth2_pkce_tantangan(verifier)?`
- **Hasil:** `Kasil(base64url(SHA-256(verifier)))`.
- **Batas/kesalahan umum:** verifier 43..128 karakter unreserved;
  verifier di luar itu ditolak.

### `oauth2_kahanan_anyar()` dan `oauth2_nonce_anyar()`

- **Tipe:** `() -> asil<tulisan, tulisan>`
- **Tujuan:** membuat `state` (kahanan) dan `nonce` acak untuk alur
  idin.
- **Contoh:** `iki kahanan = layanan.oauth2_kahanan_anyar()?`
- **Hasil:** `Kasil(32 byte acak aman)`.
- **Batas/kesalahan umum:** simpan di sesi dan periksa saat alihan
  kembali; state yang tidak diperiksa membuka serangan CSRF pada
  alur login.

### `oauth2_url_idin(titik_idin, klien_id, alih, ruang, kahanan, tantangan, nonce)`

- **Tipe:** 7× `&tulisan` `-> asil<tulisan, tulisan>`
- **Tujuan:** membuat URL idin Authorization Code + PKCE S256 untuk
  dibuka pengguna di browser.
- **Contoh:** `iki url = layanan.oauth2_url_idin(titik_idin, klien_id, alih, ruang, kahanan, tantangan, nonce)?`
- **Hasil:** `Kasil(url)`.
- **Batas/kesalahan umum:** state dan tantangan wajib, ruang/nonce
  boleh kosong. Titik idin https/loopback dan `alih` mengikuti
  aturan redirect di atas.

### `oauth2_urai_alih(url, kahanan_diarep)`

- **Tipe:** `(&tulisan, &tulisan) -> asil<tulisan, tulisan>`
- **Tujuan:** memeriksa URL alihan kembali dari penyedia dan
  mengambil kode idin.
- **Contoh:** `iki kode = layanan.oauth2_urai_alih(url_alih, kahanan)?`
- **Hasil:** `Kasil(kode)`.
- **Batas/kesalahan umum:** state diperiksa waktu-tetap; parameter
  error/ganda ditolak. Jangan menukar kode sebelum fungsi ini
  lulus.

### `oauth2_tukar_kode(titik_token, klien_id, rahasia, kode, alih, verifier)`

- **Tipe:** 6× `&tulisan` `-> asil<tulisan, tulisan>`
- **Tujuan:** menukar kode idin menjadi token.
- **Contoh:** `iki token = layanan.oauth2_tukar_kode(titik_token, klien_id, rahasia, kode, alih, verifier)?`
- **Hasil:** `Kasil(JSON token apa adanya)` — jangan dicetak atau
  dicatat.
- **Batas/kesalahan umum:** POST formulir; rahasia boleh kosong untuk
  klien publik PKCE, bila diisi dikirim `client_secret_post` lewat
  https/loopback. `alih` dan verifier harus sama dengan alur awal.

### `oauth2_kredensial_klien(titik_token, klien_id, rahasia, ruang)`

- **Tipe:** 4× `&tulisan` `-> asil<tulisan, tulisan>`
- **Tujuan:** Client Credentials untuk layanan-ke-layanan tanpa
  pengguna.
- **Contoh:** `iki token = layanan.oauth2_kredensial_klien(titik_token, klien_id, rahasia, ruang)?`
- **Hasil:** `Kasil(JSON token)`.
- **Batas/kesalahan umum:** rahasia wajib; jangan memakai alur ini
  untuk mewakili pengguna akhir.

### `oauth2_piranti_wiwit(titik_piranti, klien_id, rahasia, ruang)`

- **Tipe:** 4× `&tulisan` `-> asil<tulisan, tulisan>`
- **Tujuan:** memulai Device Flow untuk perangkat tanpa browser
  yang nyaman.
- **Contoh:** `iki wiwit = layanan.oauth2_piranti_wiwit(titik_piranti, klien_id, rahasia, ruang)?`
- **Hasil:** `Kasil(JSON)` berisi `device_code`/`user_code`/
  `verification_uri`/`interval`.
- **Batas/kesalahan umum:** tampilkan `user_code` dan
  `verification_uri` ke pengguna; `device_code` adalah rahasia
  polling, jangan ditampilkan.

### `oauth2_piranti_takon(titik_token, klien_id, rahasia, kode_piranti)`

- **Tipe:** 4× `&tulisan` `-> asil<tulisan, tulisan>`
- **Tujuan:** satu polling Device Flow.
- **Contoh:** `iki token = layanan.oauth2_piranti_takon(titik_token, klien_id, rahasia, kode_piranti)`
  lalu periksa `Kasil`/`Kliru`-nya.
- **Hasil:** `Kasil(JSON token)` bila pengguna sudah mengizinkan.
- **Batas/kesalahan umum:** belum selesai = `Kliru` diawali
  `authorization_pending:` (tunggu interval lalu tanya lagi) atau
  `slow_down:` (perlambat polling). Polling terlalu cepat adalah
  kesalahan umum; ikuti `interval` dari `oauth2_piranti_wiwit`.

### `oauth2_anyari(titik_token, klien_id, rahasia, tandha_anyari)`

- **Tipe:** 4× `&tulisan` `-> asil<tulisan, tulisan>`
- **Tujuan:** memakai refresh token untuk token akses baru.
- **Contoh:** `iki token = layanan.oauth2_anyari(titik_token, klien_id, rahasia, tandha_anyari)?`
- **Hasil:** `Kasil(JSON token)`.
- **Batas/kesalahan umum:** simpan refresh token terbaru bila diputar
  (dirotasi) penyedia; refresh token lama yang sudah diputar bisa
  ditolak.

### `oauth2_cabut(titik_cabut, klien_id, rahasia, tandha, jinis_tandha)`

- **Tipe:** 5× `&tulisan` `-> asil<utuh, tulisan>`
- **Tujuan:** mencabut token (RFC 7009), misalnya saat keluar.
- **Contoh:** `iki kasil = layanan.oauth2_cabut(titik_cabut, klien_id, rahasia, tandha, "refresh_token")?`
- **Hasil:** `Kasil(1)` untuk HTTP 200.
- **Batas/kesalahan umum:** jenis hanya kosong/`access_token`/
  `refresh_token`.

### `oauth2_info_panganggo(titik, tandha_akses)`

- **Tipe:** `(&tulisan, &tulisan) -> asil<tulisan, tulisan>`
- **Tujuan:** mengambil userinfo OIDC dengan token akses.
- **Contoh:** `iki info = layanan.oauth2_info_panganggo(titik, tandha_akses)?`
- **Hasil:** `Kasil(JSON userinfo)` dari GET Bearer.
- **Batas/kesalahan umum:** titik harus https/loopback; inilah cara
  yang didukung untuk tahu pengguna, bukan membaca `id_token`
  sendiri.

### `oauth2_panemu(penerbit)`

- **Tipe:** `(&tulisan) -> asil<tulisan, tulisan>`
- **Tujuan:** discovery konfigurasi penyedia.
- **Contoh:** `iki konfigurasi = layanan.oauth2_panemu(penerbit)?`
- **Hasil:** `Kasil(JSON)` dari
  `/.well-known/openid-configuration`.
- **Batas/kesalahan umum:** `issuer` harus sama persis dengan yang
  diminta, titik idin/token harus https/loopback; konfigurasi yang
  tidak cocok ditolak.

### `oauth2_isi(json, jeneng)`

- **Tipe:** `(&tulisan, &tulisan) -> tulisan`
- **Tujuan:** mengambil field tulisan dari JSON token/konfigurasi,
  misalnya `oauth2_isi(wiwit, "user_code")`.
- **Contoh:** `iki kode = layanan.oauth2_isi(wiwit, "user_code")`
- **Hasil:** isi field, kosong bila tidak ada.
- **Batas/kesalahan umum:** kosong berarti tidak ada, bukan nilai
  sah; periksa sebelum memakai field penting seperti `device_code`.

### `oauth2_isi_utuh(json, jeneng)`

- **Tipe:** `(&tulisan, &tulisan) -> utuh`
- **Tujuan:** mengambil field utuh dari JSON, misalnya
  `oauth2_isi_utuh(token, "expires_in")`.
- **Contoh:** `iki umur = layanan.oauth2_isi_utuh(token, "expires_in")`
- **Hasil:** isi field, -1 bila tidak ada.
- **Batas/kesalahan umum:** -1 adalah penanda tidak ada; jangan
  memakainya sebagai umur/interval sungguhan.

**JWT/`id_token` sengaja tidak ada API-nya.** Verifikasi tanda
tangan JWK belum terbukti, jadi tidak ada yang pura-pura memeriksa,
dan tidak ada penerimaan `alg=none`. Jangan percaya isi `id_token`;
pakai `oauth2_info_panganggo` dengan token akses lewat https.
Nonce disediakan untuk kelak bila verifikasi JWT benar-benar ada.
Belum ada juga: `client_secret_basic`/private-key JWT, PAR, DPoP,
mTLS, skema redirect khusus aplikasi native, dan penyimpanan token
otomatis (aplikasi yang menyimpan, sebaiknya terenkripsi dengan
kripto di atas).

## Uji

```bash
python3 uji/layanan_portabel_e2e.py
```

- **Tujuan:** menjalankan uji layanan portabel di VM Linux.
- **Hasil yang diharapkan:** 65 pemeriksaan lulus.
- **Batas:** ini bukti Linux x86_64 VM, bukan HP ARM64, Windows,
  atau Windows tanpa Runtime.

Isi ujinya: mock OAuth2 lokal sungguhan (HTTP loopback dan HTTPS CA
lokal): PKCE benar/salah, state salah ditolak, polling device
pending/slow_down, client credentials, refresh, cabut, userinfo,
discovery, penolakan http non-loopback, dan rahasia/token tidak
keluar di stdout. Kripto: vektor SHA/HMAC, roundtrip, tamper.
WebSocket: biner server, ping/pong dua arah, fragmentasi, tutup,
klien-server ws dan wss, CA tak dikenal dan nama host tak cocok
ditolak. Hansip ketiga contoh, dan target Windows gagal jelas.
