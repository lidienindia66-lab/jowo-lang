# Catatan Jowo v0.26.0 — runtime async inti, Laras framework

> **Arsip historis rilis ini.** Angka dan sebutan di
> dalamnya catatan masa itu, bukan petunjuk atau klaim
> untuk Jowo sekarang. Keadaan sekarang ada di README.md.

Rilis async sesudah v0.25.0. Perintah pengguna 22 Desember 2026
18.01 WIB: runtime async dikerjakan sebagai milik **inti Jowo**,
**Laras hanya framework** yang memakainya, dan benchmark selain
Laras dipisah dari benchmark Laras. **Belum secepat Rust** secara
umum — angka jujurnya di bawah, per skenario — tetapi handler
yang menunggu (timer/upstream) sekarang setara Axum pada
sambungan yang sama, dan itu inti kegunaan async.

## Arsitektur lapisan

```text
kompiler/Hansip/backend asli/runtime inti (fiber + scheduler)
  -> modul web / data / sistem / layanan / skrip (async inti)
  -> framework laras (konsumen async, tanpa scheduler sendiri)
```

Pemeriksaan lapisan: `grep "laras:" pustaka/{layanan,web,intine,
data,sistem,skrip}` = 0. Async bisa dipakai tanpa
`nganggo laras` (lihat `contoh-web-async/`,
`contoh-layanan-async/`). Dokumentasi: `dokumentasi/28-async-inti.md`
(async inti) dan `dokumentasi/27-laras.md` (framework).

## API async

- **Inti bahasa** (backend asli, fiber kooperatif satu ulir per
  proses): `bebarengan deklarasi`, `ngenteni`,
  `lakokake_bebarengan`, `wiwit_gaweyan`, `batalake_gaweyan`,
  `turu_milidhetik`, `ngalah_sedhela`, `wates_wektu`,
  `gawe_saluran`/`kirim_saluran`/`tampa_bebarengan`,
  TCP async (`ngrungokake_bebarengan`, `nampa_bebarengan`,
  `waca_bebarengan`, `kirim_bebarengan`, `sambung_bebarengan`),
  `gabung_kabeh`, `balapan`, `jadwal_saben`, nilai bersama
  `gawe_bareng`…, atom `gawe_atom`…. Batal/timeout/panik/drop
  dibersihkan tepat sekali; deadlock berhenti dengan pesan jelas.
- **Web inti tanpa Laras**: `web.rute_jupuk_bebarengan`,
  `web.rute_kirim_bebarengan`, `web.rute_dalan_bebarengan`,
  `web.http_layani_bebarengan`,
  `web.http_layani_alamat_bebarengan`,
  `web.http_atur_wates_handler`. Satu reactor epoll (Linux;
  poll/WSAPoll Windows, bukan IOCP) + scheduler fiber yang sama
  per worker; keep-alive/pipelining berurutan per sambungan;
  panik handler = 500, batas waktu handler = 504.
- **Layanan async**: `Kolam`, `http_kirim_bebarengan`,
  `pg_*_bebarengan`, SQLite `*_bebarengan` (jujur: FFI sinkron di
  dalam, parkir hanya di antrean kolam), cache proses,
  `siaran_websocket`, `jupuk_kerja_bebarengan`, sandi/berkas/
  WebSocket klien async, `web.cithakan_*` (template milik web).
- **Laras konsumen async**: makro `rute_*_bebarengan!`, varian
  `_bebarengan` untuk model/query/transaksi/auth/antrean/jadwal/
  alur/kedadeyan/cache/storage/surat/siaran/klien, penangan
  kerja/kedadeyan/alur bebarengan lewat bendera Konfig `*_urip`.
  Contoh glowing punya `GET /api/statistik-bebarengan`; scaffold
  `jowo laras gawe` berisi `GET /api/halo-bebarengan`.

## Perbaikan kecil rilis ini

- `web.rute_atur_wates(100000, 1000000)` dulu ditolak diam-diam
  (cap bebarengan 10000, seluruh panggilan gagal, batas bawaan
  ±600/menit tetap berlaku). Sekarang sah 1..1000000 untuk
  keduanya; di luar itu tetap `salah` jelas. Ada uji regresi di
  `uji/web_async_e2e.py` (11/11).
- Bawaan `pool_rss_mib` scripting 0 (mati) → **256 MiB**: soak
  VM menunjukkan RSS pool naik ±1 GiB dalam 65 detik tanpa
  batas. `pool_rss_mib = 0` tetap bisa mematikan.
- Tiga bug HP v0.24.0 tidak regresi: `laras mlaku` tanpa
  `--oyod`, tambah karyawan 303 (bukan 403), login formulir 303
  ke dashboard (bukan JSON) — dibuktikan `laras_async_e2e`
  44/44 dan `laras_e2e` 127/127 di VM; HP belum mengulang v0.26.0.

## Benchmark — metode

VM sama 4 inti, RAM ±7,8 GiB, loopback. Generator yang sama
untuk semua server (`benchmark/beban.py`: asyncio 2 proses,
HTTP/1.1 keep-alive, tanpa pipelining), pemanasan 1 detik +
ukur 3 detik, **3 putaran, median** (bahasa: 5 putaran).
Jowo 4 worker proses; Axum/Tokio 4 worker thread; Laravel Rust
0.4.0 bawaan aplikasinya. Isi respons identik byte-per-byte
(diperiksa sebelum beban; ukuran di tabel). Galat 0 di semua
baris benchmark di bawah kecuali disebut. Harness + hasil mentah
JSON ada di folder kerja rilis `jowo-release-work-0.26.0/benchmark/`
(`mlaku026.py`, `keadilan026.py`, `soak026.py`, `asil-*-v026.json`);
ulang dengan `python3 mlaku026.py bahasa|web|skrip|async|laras|glowing`.
Angka absolut dipengaruhi beban VM lain; selisih besar yang
konsisten adalah sinyalnya. PHP-FPM **tidak diukur**: tidak
terpasang di VM ini, memasangnya tidak wajar untuk rilis ini.

### A1. Bahasa selain Laras (median ms, keluaran identik)

| Skenario | Jowo asli | Rust opt=3 | C -O3 | Jowo/Rust |
|---|---:|---:|---:|---:|
| ceksum %1.000.000.007 (30 jt) | 200,2 | 176,8 | 195,5 | 1,13× |
| modulo pangkat dua (100 jt) | 332,5 | 302,4 | 331,6 | 1,10× |
| fib(32) rekursif | 30,5 | 12,3 | 6,5 | 2,48× |
| tulisan konkatenasi 100 rb | 3,8 | 1,6 | — | 2,38× |
| dhaptar 5 jt push+jumlah | 229,7 | 38,1 | 35,4 | 6,03× |
| peta 500 rb kunci | 1.248,1 | 437,5 | — | 2,85× |
| alokasi 2 jt dhaptar kecil | 157,8 | 6,8 | 4,1 | 23,2× |

Kompile program kecil: Jowo 180 ms, Rust 486 ms, C 210 ms;
kompile editor (IDE) 4.798 ms. Ukuran binari program kecil:
Jowo 53.616 B, Rust 4.523.672 B, C 16.208 B; editor Jowo
1.772.824 B. Loop numerik dekat Rust/C; alokasi/dhaptar/peta
masih jauh — itu pekerjaan optimasi berikutnya, bukan klaim.

### A2. Web inti tanpa Laras (20 sambungan keep-alive)

| Skenario | Jowo rps | Axum rps | Jowo/Axum | p50 Jowo/Axum ms |
|---|---:|---:|---:|---:|
| halo sinkron 17 B | 10.414 | 24.702 | 42% | 0,642 / 0,405 |
| halo async 17 B | 10.106 | 27.109 | 37% | 0,710 / 0,345 |
| JSON 47 B | 10.186 | 27.281 | 37% | 0,642 / 0,342 |
| kaca/template 1.595 B | 7.697 | 25.610 | 30% | 0,858 / 0,350 |
| sesi SQLite | 6.921 | 23.337 | 30% | 1,052 / 0,356 |
| DB SQLite 1 baris | 6.060 | 22.546 | 27% | 1,144 / 0,379 |
| statis isi 4 KiB | 9.217 | 25.913 | 36% | 0,743 / 0,370 |

RSS: Jowo 28,7–50,7 MiB (4 worker), Axum 6,8–7,2 MiB.
p99 Jowo ±60 ms di semua skenario cepat (lonjakan periodik,
belum diaudit) lawan Axum 1,5–3,1 ms. Handler async cepat
±3% lebih lambat dari sinkron (spawn tugas), bukan lebih cepat.

Handler menunggu timer (async, sambungan sama):

| Skenario | Jowo rps | Axum rps | p50 Jowo/Axum ms |
|---|---:|---:|---:|
| alon10, 100 samb | 8.332 | 8.541 | 11,17 / 11,63 |
| alon50, 20 samb | 393 | 385 | 50,78 / 51,78 |
| alon50, 100 samb | 1.939 | 1.912 | 50,78 / 51,65 |
| alon50, 400 samb | 6.990 | 7.508 | 52,13 / 51,99 |
| alon100, 100 samb | 982 | 976 | 100,97 / 101,95 |
| alon100, 1.000 samb | 3.072 | 9.330 | 219,08 / 102,26 |

Di sinilah async membayar: menunggu tidak lagi menahan worker,
dan sampai 400 sambungan Jowo setara Axum. Pada 1.000 sambungan
menunggu Jowo tertinggal (p99 1.087 ms lawan 115 ms, RSS
1.116 MiB lawan 33 MiB — stack fiber 512 KiB yang tersentuh).
Keadilan: halo saat banjir 100×alon50 tetap 9.428 rps
(p50 0,619 ms) lawan Axum 25.387 rps (p50 0,339 ms); halo tidak
kelaparan, hanya tetap ±37% kecepatan Axum.

### A3. Scripting ala PHP (20 sambungan, 4 worker)

| Skenario | spawn rps | pool socket rps |
|---|---:|---:|
| halo | 304 | 408 |
| kaca 1.595 B | 291 | 214 (putaran 294→214→36) |
| statis 4 KiB | 2.185 | 2.336 |

Pool menang di halo/statis, tetapi kaca pool memburuk tiap
putaran dan RSS naik ke ±1,45 GiB: arena konkatenasi tulisan di
proses pool/host belum dibatasi selain daur panjaluk/RSS.
PHP-FPM tidak diukur (tidak terpasang di VM).

### A4. Async khusus

Tugas timer 100 ms dalam satu proses (median 3 putaran):
100 tugas 104,7 ms; 1.000 tugas 136,8 ms; 10.000 tugas
1.684,2 ms, RSS puncak ±282 MiB. Sambungan HTTP menunggu:
lihat alon100 1.000 sambungan di A2. 10.000 sambungan HTTP
tidak diukur: batas fd VM ini 4.096 (hard limit), generator
sendiri tidak sanggup; tugas dalam proses 10.000 terbukti,
sambungan 10.000 belum.

### B. Laras framework (20 sambungan)

Server handler rasa-Laras yang sama dengan benchmark lama
(`web.rute_*` + layanan), dikompile ulang v0.26.0:

| Skenario | Jowo rps | Laravel Rust rps | Axum rps | Jowo/Laravel |
|---|---:|---:|---:|---:|
| halo sinkron | 11.287 | 16.808 | 26.998 | 67% |
| halo async | 10.093 | — | 25.047 | — |
| JSON | 10.556 | 16.454 | 26.829 | 64% |
| kaca 1.595 B | 7.068 | 14.575 | 24.070 | 48% |
| sesi | 7.355 | — | 22.324 | — |
| DB SQLite | 6.213 | — | 22.076 | — |

Konteks v0.25.0 (metode sama, ukur 5 detik): halo Laras
10.170 lawan Laravel Rust 17.839 lawan Axum 27.863. v0.26.0
halo 11.287 — naik, tetapi **belum secepat Laravel Rust,
apalagi Axum**, untuk handler cepat. Contoh glowing nyata
(4 worker, wates per-IP dilonggarkan di salinan benchmark):
beranda 109 rps (4.274 B, p50 183 ms — template+DB per
panjaluk, pekerjaan optimasi nyata), `/api/halo` 7.445 rps,
`/api/statistik-bebarengan` 1.710 rps.

## Suite dan soak

Semua di VM Linux x86_64 kecuali disebut; PostgreSQL nyata
tersedia untuk suite yang membutuhkannya kali ini.

- Async: `async_inti` 12/12, `web_async` 11/11,
  `layanan_async` 24/24 (PostgreSQL nyata), `laras_async` 44/44.
- Laras: `laras_e2e` 127/127, CLI+IDE Laras 135/135.
- Scripting/server: `pool_skrip` 42/42, `situs_skrip` 113/113,
  `situs` 36/36, `server_publik` 29/29,
  `server_publik_lanjutan` lulus, `bersama` 57/57, `web` lulus.
- Bahasa/Hansip: `tembung_kunci` 29/29, `contoh_kata` 278/278,
  `kata17` 82/82 (+2 dilewati berlabel), `hansip` 69/69,
  `bebarengan` oracle 41/41, `closure_async` 55/55,
  `modulo` 10/10, `modul_ringkas` 32/32, `struktur_pustaka`
  44/44, `trapan` 96/96 + `webkit_trapan` lulus.
- Bootstrap: `bootstrap_e2e` lulus; kompiler mengompile dirinya
  gen6 = gen7 byte-identik, SHA256
  `a82bf41f6fdfa709ab137418b48bce156a4426fe4f131fe8ab7b09efb1ce0a09`
  (VM x86_64 saja). Tahap 4A 466/466, 4B 784/784 (+1 dilewati
  opsional), 4C 50/50, 4D 64/64 sesudah ekspektasi basi
  diperbaiki (versi 0.23.0 dan "backend asli menolak async"
  adalah sisa sebelum async inti; suite diperbarui, bukan
  dilonggarkan diam-diam).
- Soak campuran **65,1 detik**: glowing (beranda, api-halo,
  statistik-bebarengan, dashboard tanpa login, WebSocket
  siaran login admin) + worker antrean `laras kerja` + pool
  skrip halo/kaca bersamaan: **19.059 panjaluk, 1 galat**
  (sambungan WebSocket ditutup server sesudah 3 frame).
  RSS/fd awal→akhir: glowing 153,5→200,0 MiB, fd 62→72;
  skrip pool 113,5→1.014,9 MiB, fd 26→32 (pertumbuhan arena
  di host pool, lihat A3 — belum beres); kerja 127,9→128,4
  MiB, fd 12→11. Tidak ada proses menggantung; SIGTERM
  menghentikan semua (kode -15 untuk glowing/kerja, 0 skrip).

## Cara pasang di HP (Ubuntu/Debian ARM64)

Satu perintah per langkah, skrip mencari berkasnya sendiri;
skrip/paket v0.25.0 dan lebih lama jangan dipakai untuk v0.26.0.

```bash
bash pasang-jowo-0.26.0.sh
bash uji-jowo-0.26.0.sh
jowo contoh-web-async/utama.jowo
```

Lalu buka `http://127.0.0.1:8765/` (contoh async inti) atau
untuk Laras glowing salin `contoh-laras` ke folder sendiri lalu
`jowo laras migrasi`, `jowo laras seed`, `jowo laras mlaku`,
buka `http://127.0.0.1:8767/`.

## Batas jujur dan sisa pekerjaan

- Bukti v0.26.0 baru VM Linux x86_64 + qemu-aarch64 + Wine.
  HP Redmi A5 dan PC Windows, internet publik,
  Let's Encrypt produksi, dan VPS **belum terbukti** untuk
  v0.26.0. Screenshot glowing baru tidak dibuat (tidak ada
  browser di VM ini); screenshot v0.25.0 tidak diklaim ulang.
- Belum secepat Rust: handler cepat ±37–42% Axum, ±64–67%
  Laravel Rust; alokasi/dhaptar/peta bahasa 2,9–23× lebih
  lambat; p99 ±60 ms periodik belum diaudit; beranda glowing
  109 rps; 1.000 sambungan menunggu RSS ±1,1 GiB.
- FFI sinkron SQLite/Argon2/berkas/DNS masih memblokir
  executor; Windows poll/WSAPoll bukan IOCP dan guard async
  Windows belum terbukti; mirror penurunan async oracle Rust
  belum selesai (oracle `--backend=asli` menolak
  `lakokake_bebarengan`, kompiler Jowo asli mendukungnya).
- Kolam SQLite bersama Laras butuh state modul typed; klaim
  jadwal antar-worker belum atomik; cache peran bisa basi
  sesaat; snapshot statistik longgar; 60 peling dikenal di
  pustaka laras/skrip/async (dicatat persis di suite struktur).
- Pertumbuhan RSS arena konkatenasi di host pool skrip dan
  proses glowing belum dibatasi selain daur/RSS pool.
