# 11 — Web dan Server dengan Modul `web`

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


## Tujuan

Setelah bab ini kamu bisa membuat situs lokal dan API JSON dengan satu
impor `nganggo web`: halaman HTML yang aman, gaya CSS tanpa CDN, naskah
browser kecil, rute GET/POST, formulir, berkas statis, dan server HTTP.

## Konsep

Modul `web` adalah **satu framework** dengan awalan yang jelas:

- `web.html_...` — halaman dan komponen HTML; tulisan pengguna selalu
  diloloskan (anti-XSS).
- `web.css_...` — gaya responsif `padhang`/`peteng`/`otomatis`, tanpa CDN.
- `web.js_...` — naskah browser yang dibuat dengan aman. Ini **bukan**
  transpiler Jowo ke JavaScript.
- `web.rute_...` — rute situs/API: pola `:jeneng`, JSON, formulir, berkas
  statis anti-traversal, header keamanan, galat 404/405/403/413/500 rapi.
- `web.http_...` — server HTTP dan permintaan/respons mentah di bawah rute.
- `web.socket_...` — TCP mentah.
- `web.ts_...` — alat TypeScript/HTML/CSS/JS eksternal lewat Node atau Bun,
  hanya dicari saat benar-benar dipanggil.

`nganggo web` tidak menautkan WebKitGTK, OpenSSL, SQLite, atau Argon2.
HTTPS, SQLite, sesi, CSRF, dan WebSocket ada di `layanan` (bab 12, Linux).
Browser desktop ada di `webkit` (Linux) dan `webview2` (Windows).

**Batas jujur:** sejak v0.21.0 backend asli Linux memakai epoll +
soket nonblocking, worker proses banyak inti, batas sambungan
1..10000 per worker (bawaan tetap 64), DNS/IPv6 nyata, antrean
tulis terbatas, berkas statis sendfile, dan wangsulan mili
chunked. Fondasinya terukur di loopback VM (bab 24), tetapi
belum HTTP/2, belum TLS otomatis, dan belum terbukti internet
publik/HP. Isi dalam memori maks 1 MiB kecuali unggahan mengalir
diaktifkan, header maks 16 KiB, berkas statis maks 64 MiB.
Pangolah yang memblokir menahan worker-nya sendiri; worker lain
tetap jalan. Windows 1 worker jalur WSAPoll. Rincian satu per
satu dan angka beban di [bab 24](24-server-publik.md); rincian
produksi lama di `PRODUKSI.md`.

Nama lama (`html`, `css`, `javascript`, `situs`, `http`, `socket`,
`jagad_maya`) tetap jalan sebagai shim, tetapi kode baru cukup `web`.

## Kode lengkap

Simpan sebagai `web.jowo`:

```jowo
nganggo web

upomo omah(klien: sambungan, p: panjaluk):
    web.rute_kaca(klien, 200, web.html_kaca("Halo", "id", web.css_gaya("otomatis"), "", [web.html_isi_utama([web.html_judhul(1, "Halo " + web.rute_isi_pitakon(p, "jeneng"))])]))

upomo siji(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{\"id\":\"" + web.rute_json_lolos(web.rute_isi_dalan(p, "id")) + "\"}")

iki a = web.rute_jupuk("/", omah)
iki b = web.rute_jupuk("/api/wong/:id", siji)
nulis "Server mlaku ing http://127.0.0.1:8765/"
web.rute_mlaku("127.0.0.1", 8765)
```

### Cara menjalankan satu per satu

1. Periksa: `jowo hansip web.jowo`
2. Kompile: `jowo web.jowo -o web-server`
3. Jalankan: `./web-server`
4. Buka di browser HP: `http://127.0.0.1:8765/?jeneng=Sari`
5. Coba API-nya: `http://127.0.0.1:8765/api/wong/7`
6. Berhenti: Ctrl-C di terminal server.

Di Linux ARM64 di HP, browser dan server berada di mesin yang sama, jadi
`127.0.0.1` benar. Jangan mengganti alamat menjadi `0.0.0.0` kecuali kamu
sadar servernya terbuka ke jaringan lokal.

### Keluaran

Halaman menampilkan judul `Halo Sari`. API mengembalikan persis:

```json
{"id":"7"}
```

Terminal server mencatat satu baris per permintaan (cara, jalur tanpa
query, kode, milidetik), misalnya:

```text
Server mlaku ing http://127.0.0.1:8765/
GET / 200 0ms
GET /api/wong/7 200 0ms
```

### Penjelasan baris penting

- Pangolah rute adalah upomo bernama `(klien: sambungan, p: panjaluk)`,
  bukan cekelan.
- `web.rute_jupuk(pola, pangolah) -> bolean` mendaftarkan GET;
  `web.rute_kirim` untuk POST; `web.rute_dalan(cara, pola, pangolah)` untuk
  PUT/DELETE dan cara lain. Pola `:id` menangkap satu bagian jalur.
  Pola yang sama persis ditolak (`salah`); yang terdaftar dulu menang bila
  tumpang tindih. Karena itu hasil pendaftaran disimpan di `iki a`/`iki b`.
- `web.rute_isi_pitakon(p, "jeneng")` membaca `?jeneng=...`;
  `web.rute_isi_dalan(p, "id")` membaca `:id`;
  `web.rute_isian(p, "jeneng")` membaca isian formulir.
- `web.html_kaca(judhul, basa, gaya, naskah, awak)` merakit halaman utuh.
  Isi `web.html_judhul(1, teks)` diloloskan, jadi nama berisi `<script>`
  tampil sebagai teks, bukan naskah. Satu-satunya jalan HTML mentah adalah
  `web.html_mentah_ora_aman` — namanya sengaja menakutkan; jangan pakai
  untuk masukan pengguna.
- `web.css_gaya("otomatis")` mengikuti tema terang/gelap browser.
  Pilihan lain `"padhang"` dan `"peteng"`;
  `web.css_gaya_warna(tema, "#rrggbb")` mengganti warna utama.
- `web.rute_kaca(klien, kode, html)` mengirim halaman;
  `web.rute_json(klien, kode, json)` mengirim JSON;
  `web.rute_galat_json`, `web.rute_pesen_json`, `web.rute_alih` untuk
  galat/pesan/pengalihan lokal.
- `web.rute_mlaku(alamat, port)` melayani sampai program berhenti. Kode
  sesudahnya tidak jalan selama server hidup.

## Formulir, statis, dan naskah browser

- Formulir: `web.html_formulir(id, alamat, cara, anak)`,
  `web.html_isian(nama, label, rupa, isi, petunjuk, wajib)`,
  `web.html_isian_dhelik`, `web.html_papan_tulisan`, `web.html_pilihan`,
  `web.html_centhang`, `web.html_tombol`. Pemeriksaan browser hanya
  pembantu; server tetap wajib memeriksa sendiri.
- Tabel: `web.html_tabel(id, sirah, baris, pesen_kosong)` meloloskan sel.
  `web.html_tabel_html` hanya untuk sel yang sudah HTML tepercaya dari
  komponen `html_` sendiri.
- Berkas statis: `web.rute_ajeg(awalan, wadhah)`. Jalur keluar folder,
  berkas tersembunyi (kecuali `.well-known`), dan traversal ditolak.
- Naskah: `web.js_naskah([potongan...])` merakit naskah dari
  `web.js_saring_tabel(id_isian, id_tabel)`, `js_nalika_klik`,
  `js_atur_tulisan`, `js_tuduhake`/`js_ndhelikake`, `js_muat_json`,
  `js_kirim_formulir_json`, dan kawan-kawannya. Tulisan yang masuk naskah
  diloloskan dengan `web.js_tulisan_js`. `web.js_mentah_ora_aman` hanya
  untuk naskah tepercaya tulisan sendiri.
- Alamat tautan/gambar melewati `web.html_alamat_aman`: hanya jalur
  relatif, http, https, mailto, tel, dan data gambar tertentu;
  `javascript:` dan sejenisnya menjadi `#`.

## Server yang lebih kuat (v0.23.0)

Pengaturan proses lewat `web.http_...`; nilai di luar rentang
mengembalikan `salah` dan tidak mengubah apa pun:

- `http_atur_sambungan_akeh(akeh)` — 1..10000 bersamaan per
  worker, bawaan 64. Kelebihan menerima 503 + `Retry-After`.
- `http_atur_worker(cacah)` — 0 = cacah inti, 1..64 tetap,
  bawaan 1 (Linux; Windows >1 ditolak `salah`).
  `http_cacah_worker()` membaca nilai terpasang.
- `http_atur_wates_tulis(detik)` — antrean tulis macet ditutup,
  1..3600, bawaan 30.
- Wangsulan mili: `http_miwiti_wangsulan(klien, kode, jinising)`,
  `http_kirim_potongan(klien, data)`, `http_rampung_wangsulan(klien)`
  (chunked, satu wangsulan per panjaluk, bab 24).
- `http_atur_terus_sambung(panjaluk_akeh, meneng_dhetik)` — keep-alive,
  bawaan 100 permintaan/sambungan dan 5 detik diam.
- `http_atur_wates_wektu(sirah_dhetik, isi_dhetik)` — tenggat header
  (bawaan 10 detik, tameng slowloris) dan isi (bawaan 30 detik).
- `http_atur_mandheg_rapi(dhetik)` — berhenti rapi saat SIGTERM/SIGINT
  di Linux, bawaan menunggu 10 detik. Di Windows tidak ada berhenti
  rapi lewat sinyal; Ctrl+C mematikan proses server langsung.
- `http_atur_unggahan(wadhah, wates_bita)` — isi > 1 MiB mengalir ke
  berkas sementara acak izin 0600 sampai batas total; baca dengan
  `http_unggahan_ana/dalan/simpen/busak`. Jangan layani folder unggahan
  sebagai statis, dan jangan pakai nama berkas dari klien apa adanya.
- `http_atur_rupa_cathetan("json")` — log JSON tanpa query/kuki/header/isi.
- Metrik dan kesehatan: `http_metrik_json()`, `http_kahanan_json()`,
  `web.rute_dalan_kahanan(pola)`, `web.rute_dalan_metrik(pola)`. Rute
  metrik jangan dibuka ke internet publik tanpa pemeriksaan sendiri.
- Batas per-IP: `web.rute_atur_wates(bebarengan, saben_menit)`.

Klien mentah yang membaca sampai socket tutup harus mengirim
`Connection: close` atau membaca `Content-Length`, karena keep-alive kini
bawaan.

## HTTP dan socket mentah

Untuk kebutuhan di bawah rute: `web.http_layani_alamat(alamat, port,
pangolah)`, `web.http_cara(p)`, `http_jalur`, `http_pitakon`, `http_isi`,
`http_sirah(p, nama)`, `http_isian`, `http_titipan` (kuki),
`http_kirim`, `http_kirim_json`, `http_kirim_tulisan`, `http_alih`,
`http_layani_ajeg`. Tetapan `web.http_SUKSES` (200) dan
`web.http_ORA_KETEMU` (404).

TCP mentah: `web.socket_ngrungokake_lokal(port)`,
`socket_ngrungokake_alamat(alamat, port)`, `socket_nampa`,
`socket_sambung(alamat, port)`, `socket_waca`, `socket_kirim`,
`socket_tutup`, `socket_bener`. Contoh lama tanpa modul:
`uji/fixtures/contoh-lama/server.jowo` dan `uji/fixtures/contoh-lama/klien.jowo`.

Backend asli: sejak **v0.8.0 Tahap 3C** seluruh `web` pindah —
upomo `_web` 7, `_socket` 9, `_http` 49, `_situs` 13, dan
`_css` 2 satu sumber di berkas `.jowo` pustaka, logika backend
aslinya ditulis Jowo di `pustaka/web/asli.jowo` (parser HTTP, rute,
statis, unggahan, log, metrik, batas per-IP, putaran server, situs,
cache CSS) dan `pustaka/web/ts_asli.jowo` (`ts_` Node/Bun
eksternal), di atas primitif soket/epoll `web_os_*` di runtime
tertanam. Jadi situs `web` bisa dikompile `--backend=asli`
Linux x86_64/aarch64 dan PE Windows tanpa `rustc`; backend Rust lama (riwayat)
tetap jalan dan API-nya sama (worker di Rust dicatat, pangolah
paralel ulir per sambungan). Sejak v0.21.0 alamat IPv4/IPv6/
nama inang nyata di kedua backend; Windows tanpa worker banyak,
epoll, sendfile, dan graceful sinyal. Contoh uji mandiri tanpa
browser: `uji/fixtures/contoh-lama/tahap3c_web/utama.jowo`;
contoh server publik: `contoh-server-publik/utama.jowo`.

## Contoh nyata

- `uji/fixtures/contoh-lama/tahap3c_web/utama.jowo` — contoh Tahap 3C dua mode:
  tanpa argumen menguji dirinya sendiri (server latar + permintaan
  HTTP mentah lewat soket, mencetak `HASIL: LULUS`), argumen
  `server` menjalankan rute `GET /`, `GET /karyawan/:id`, dan
  `POST /echo` untuk dibuka di browser. Port dari `JOWO_UJI_PORT`,
  bawaan 18765. Kompile backend asli dengan nama `tahap3c_web`
  (Windows `tahap3c_web.exe`); rincian di README contoh itu.
- `uji/fixtures/contoh-lama/modul_ringkas/utama.jowo` — `web` + `data` + `sistem`, port
  8766, halaman + API JSON.
- `uji/fixtures/contoh-lama/absensi_situs/utama.jowo` — absensi web lengkap: daftar,
  pencarian, formulir, API JSON, data berkas JSON atomik, port 8765.
  Tanpa login/sesi/CSRF karena lokal satu pengguna; jangan dibuka ke
  jaringan apa adanya.
- `uji/fixtures/contoh-lama/web_absensi/`, `uji/fixtures/contoh-lama/absensi_desktop/`, `uji/fixtures/contoh-lama/dasbor_toko/`,
  `uji/fixtures/contoh-lama/produksi_lokal/` (plus contoh deploy systemd/Caddy/cadangan).

```bash
jowo uji/fixtures/contoh-lama/modul_ringkas/utama.jowo
```

lalu buka `http://127.0.0.1:8766/`.

## Latihan kecil

1. Tambahkan rute `GET /api/halo/:jeneng` yang mengembalikan JSON nama.
2. Tambahkan formulir POST sederhana dan periksa isiannya di server
   sebelum menjawab; tolak nama kosong dengan `web.rute_galat_json`.
3. Daftarkan `web.rute_dalan_kahanan("/sehat")` dan buka alamatnya.

## Kesalahan umum

- **Port sudah dipakai.** Server lain masih jalan; berhenti dulu (Ctrl-C)
  atau ganti port di kode.
- **Membuka `0.0.0.0` tanpa sadar.** Itu membuka ke jaringan lokal.
  Untuk belajar pakai `127.0.0.1`.
- **Menempel masukan pengguna ke HTML/JSON mentah.** Pakai komponen
  `html_` dan `web.rute_json_lolos`; `mentah_ora_aman` bukan untuk data
  pengguna.
- **Mengira pemeriksaan formulir di browser cukup.** Server wajib
  memeriksa ulang semua masukan.
- **Mencari HTTPS/sesi di `web`.** Itu `layanan` (Linux). Di Windows
  `layanan` belum didukung; situs `web` polos jalan di Windows backend
  bawaan.
- **Mengira bawaan kecil berarti batasnya kecil.** Bawaan tetap
  1 worker, 64 sambungan, dan 16 sambungan per IP supaya kode
  lama tidak berubah rasa. Server publik mengatur sendiri
  `http_atur_worker`, `http_atur_sambungan_akeh`, dan
  `rute_atur_wates` seperti `contoh-server-publik/` (bab 24).
