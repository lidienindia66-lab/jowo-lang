# 19 — Keamanan

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


## Tujuan

Setelah bab ini kamu tahu aturan keamanan praktis memakai Jowo: masukan
pengguna, SQL, sandi dan kunci, sesi/CSRF, unggahan, TLS, FFI, dan batas
produksi yang jujur. Bab ini ringkasan pemakai; audit internalnya di
`AUDIT-KEAMANAN.md` dan panduan deploy di `PRODUKSI.md`.

## Konsep: yang sudah dijaga runtime, yang tetap urusan aplikasi

Runtime Jowo menjaga banyak hal: HTML diloloskan, alamat tautan
disaring, SQL hanya berparameter, sandi Argon2id, token sesi acak,
header keamanan situs, batas ukuran/waktu/sambungan, penulisan berkas
atomik, TLS klien terverifikasi tanpa pilihan mematikan, dan penolakan
jelas untuk fitur yang belum didukung platform.

Yang tetap urusan aplikasi: memeriksa ulang semua masukan, memutuskan
siapa boleh apa (auth/izin), memanggil pemeriksaan CSRF pada perubahan
keadaan, menyimpan kunci/token dengan benar, cadangan dan uji pulih,
dan tidak membuka layanan lokal ke jaringan tanpa sadar.

**Batas produksi jujur:** fondasi server publik, sesi bersama,
lockout, MFA, reset sandi, dan HTTP/2 sudah ada, tetapi belum
ada audit independen. Temuan audit internal tingkat sedang
(B-01..B-08) dan rendah (C-01..C-05) diperbaiki pada v0.38.0,
tetapi itu perbaikan internal, bukan audit independen. Bukti uji rilis terakhir juga masih dari VM
pengembangan, bukan internet publik sungguhan. Jadi jangan
langsung memakai Jowo untuk layanan publik skala besar, uang,
atau kesehatan. Baca `PRODUKSI.md` sebelum deploy sungguhan.

## Kode lengkap: pola aman yang dipakai contoh nyata

Pola dari `uji/fixtures/contoh-lama/layanan_aman/utama.jowo` (Linux, modul `layanan`):

```jowo
nganggo layanan

upomo ndhaftar(jeneng: &tulisan, sandi: &tulisan) -> asil<utuh, tulisan>:
    iki cithakan = layanan.sandi_digawe(sandi)?
    iki db = layanan.bukak_panyimpen("layanan.db")?
    iki n = layanan.lakokake(db, "INSERT INTO panganggo (jeneng, cithakan) VALUES (?, ?)", [jeneng, cithakan])?
    mbalekake Kasil(n)

upomo sandi_bener(jeneng: &tulisan, sandi: &tulisan) -> asil<bolean, tulisan>:
    iki db = layanan.bukak_panyimpen("layanan.db")?
    iki baris = layanan.takon_panyimpen(db, "SELECT cithakan FROM panganggo WHERE jeneng = ?", [jeneng])?
    yen dawa(baris) == 0:
        mbalekake Kasil(salah)
    mbalekake Kasil(layanan.sandi_cocog(sandi, baris[0][0]))
```

### Cara menjalankan satu per satu

1. `jowo hansip uji/fixtures/contoh-lama/layanan_aman/utama.jowo`
2. Ikuti komentar kepala berkas itu untuk sertifikat lokal buatan sendiri
   dan menjalankan servernya, lalu buka `https://localhost:8443/`.
3. Daftar, masuk, lalu coba nama berisi `x' OR 1=1 --`: nama itu hanya
   tulisan biasa, bukan perintah SQL.

### Penjelasan baris penting

- Sandi tidak pernah disimpan mentah: hanya cithakan Argon2id dari
  `layanan.sandi_digawe`, diperiksa `layanan.sandi_cocog`.
- Nilai selalu lewat `?` berparameter. Menempel masukan ke SQL dengan
  `+` adalah lubang injeksi, di SQLite maupun PostgreSQL (`$1..$n`).
- Nama yang sudah ada gagal dari PRIMARY KEY, tidak ditimpa diam-diam.

## Aturan per bidang

### Masukan dan keluaran web

- Pakai komponen `web.html_...`; tulisan pengguna diloloskan otomatis.
  `web.html_mentah_ora_aman` dan `web.js_mentah_ora_aman` hanya untuk
  isi tepercaya tulisan sendiri, tidak pernah data pengguna.
- Alamat tautan/gambar lewat `web.html_alamat_aman`; `javascript:` dan
  sejenisnya menjadi `#`.
- JSON dibuat dengan `data.json_...` atau `web.rute_json_lolos`, bukan
  menempel tulisan.
- Pemeriksaan formulir di browser hanya pembantu; server memeriksa ulang
  panjang, wujud, dan izin setiap masukan.
- Jangan taruh rahasia di jalur URL atau query: log permintaan mencatat
  jalur (tanpa query/kuki/header/isi), dan rahasia di jalur tetap
  terlihat.

### Sandi, kunci, kripto

- Sandi login: `sandi_digawe`/`sandi_cocog` (Argon2id). SHA-256 bukan
  untuk sandi.
- Enkripsi: `kripto_kunci_anyar` + `kripto_enkripsi` AES-256-GCM;
  nonce dibuat runtime, tidak ada ECB/CBC/IV pilihan pengguna. Ikat
  konteks dengan `kripto_enkripsi_konteks` bila kotak punya pemilik.
- Tanda pesan: HMAC + `padha_ajeg`. Acak: `acak_bita` dari acak aman
  sistem; gagal berarti `Kliru`, bukan acak lemah.
- Kunci dan token OAuth2 jangan ditulis di kode sumber, jangan dicetak,
  jangan dicatat. Ambil dari lingkungan operator atau penyimpan rahasia.
  Kriptografi memakai OpenSSL/libargon2 sistem, tidak dirakit sendiri.
- JWT/`id_token` tidak ada API verifikasinya; jangan percaya isinya,
  pakai userinfo OAuth2 lewat https (bab 12).

### Sesi dan CSRF

- Token sesi 32 byte acak, kuki HttpOnly SameSite=Lax, Secure bila
  `aman`, umur 12 jam. Berkas sesi hanya menyimpan cithakan SHA-256
  token, izin 0600, satu proses.
- Panggil `layanan.csrf_bener(p)` pada setiap perubahan keadaan
  (POST/PUT/DELETE), dan jangan mengubah keadaan lewat GET.
- WebSocket: `Origin` browser diperiksa runtime; auth/sesi tetap urusan
  aplikasi sebelum menerima sambungan.

### Unggahan dan berkas

- Multipart maks 32 bagian, isi < 1 MiB; unggahan mengalir
  `web.http_atur_unggahan` menulis berkas sementara acak izin 0600.
  Nama tujuan urusan aplikasi: jangan pakai nama berkas dari klien apa
  adanya, jangan layani folder unggahan sebagai statis, dan periksa
  jenis/ukuran isi sendiri.
- Berkas statis menolak traversal dan berkas tersembunyi (kecuali
  `.well-known`). Penulisan berkas atomik tidak merusak berkas lama bila
  mati di tengah; menyimpan byte menolak symlink dan berkas hanya-baca.
- Di Windows izin Unix 0600 tidak berlaku; ACL folder yang berlaku.

### TLS dan jaringan

- Klien HTTP/WebSocket `layanan`: https/wss terverifikasi, TLS minimal
  1.2, nama host dan rantai sertifikat selalu diperiksa, tidak ada
  pilihan mematikannya. `ws://`/http hanya loopback.
- Server HTTPS `layanan` memakai sertifikat/kunci PEM pengguna; tanpa
  SNI/mTLS/HSTS otomatis. Di belakang proxy tepercaya, TLS dan HSTS
  urusan proxy.
- Bind `127.0.0.1` untuk lokal. `0.0.0.0` membuka ke jaringan; lakukan
  hanya dengan sadar, batas per-IP, dan proxy/TLS yang benar.
- Rute metrik jangan dibuka ke publik tanpa pemeriksaan sendiri.

### Proses dan FFI

- `sistem.lakokake` tanpa shell: pisahkan program dan argumen, selalu
  beri batas waktu dan byte. Program yang dijalankan berizin sama;
  bukan sandbox.
- FFI adalah janji tanda tanganmu kepada kompiler. Daftar penolakan
  Hansip pagar kecelakaan, bukan sandbox. Hanya panggil pustaka yang
  kamu percaya, cocokkan tanda tangan dengan dokumentasinya, dan jangan
  muat DLL/`.so` dari tempat tidak tepercaya. Nama pustaka hanya
  basename aman; DLL pengguna dicari di folder aplikasi + System32,
  bukan folder kerja diam-diam (bab 14).
- Kode di `JOWO_DALAN` dan `JOWO_PUSTAKA` adalah kode tepercaya yang
  dikompile masuk program; jangan arahkan ke folder yang bisa diubah
  orang lain.

### Browser desktop

- `webkit` (Linux): jendela trapan menolak jaringan dan navigasi luar,
  jembatan JS hanya pigura utama trapan itu, isi folder trapan
  dipercaya. Pengecualian sertifikat lokal hanya eksplisit untuk
  localhost, sertifikat+host itu saja, proses itu saja, tidak disimpan.
  WebKit di proot berat dan pernah crash untuk video; bukan browser
  utama.
- `webview2` (Windows): Runtime Evergreen resmi, loader hanya dari
  folder `.exe`, profil eksplisit, tanpa argumen browser tambahan,
  pelemah sertifikat, CA khusus, atau intersepsi MITM.

## Deploy kecil yang masuk akal

Untuk backend kecil: bind lokal + reverse proxy tepercaya yang
mengakhiri TLS, pengguna sistem terbatas, izin berkas sempit, batas
laju, sesi/CSRF seperti di atas, cadangan berkas/basis data dan uji
pulih, log tanpa rahasia, berhenti rapi saat SIGTERM, dan perbarui
paket satu versi utuh (`jowo` + `pustaka/`). Rinciannya langkah demi
langkah di `PRODUKSI.md` bagian panduan deploy aman, termasuk contoh
`uji/fixtures/contoh-lama/produksi_lokal/deploy/`.

## Latihan kecil

1. Cari di kodemu semua penempelan masukan ke SQL/HTML/JSON dan ganti
   dengan parameter/komponen pelolos.
2. Periksa setiap rute POST: sudah memeriksa sesi dan CSRF sebelum
   mengubah keadaan?
3. Pastikan tidak ada kunci, sandi, atau token di kode sumber dan log.

## Kesalahan umum

- **Mengira lokal berarti aman dibuka ke jaringan.** `127.0.0.1` dan
  `0.0.0.0` beda besar.
- **Memakai SHA untuk sandi atau `==` untuk tanda.** Argon2id untuk
  sandi, `padha_ajeg` untuk tanda.
- **Menonaktifkan verifikasi TLS demi “biar jalan”.** API Jowo sengaja
  tidak menyediakan pilihan itu; perbaiki sertifikatnya.
- **Mengira FFI/proses adalah sandbox.** Keduanya berjalan dengan hak
  kamu.
- **Mengklaim siap internet publik skala besar.** Belum; baca batas
  produksi di atas.

## Batas `bebaya`/`aman` v0.20.0

`bebaya` adalah batas audit bentuk baru, bukan mematikan Hansip dan bukan bukti seluruh program bebas FFI tak tergerbang: `njero` lama tetap tepercaya/aman demi kompatibilitas. `aman upomo` dibuktikan Hansip tidak memakai `bebaya`, `njaba` non-aman, gabungan mentah, atau penunjuk mentah; `aman` pada `njaba` adalah janji tanda tangan C. Rincian di [23 — Tujuh belas kata v0.20.0](23-tujuh-belas-kata-v0200.md).
