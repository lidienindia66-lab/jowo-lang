# Catatan Jowo v0.27.0 — optimasi semua titik lemah benchmark

> **Arsip historis rilis ini.** Angka dan sebutan di
> dalamnya catatan masa itu, bukan petunjuk atau klaim
> untuk Jowo sekarang. Keadaan sekarang ada di README.md.

Rilis optimasi sesudah v0.26.0. Perintah pengguna 22 Desember 2026
23.10 WIB: "Optimasi semua titik lemah benchmark". Baseline adalah
benchmark pembanding malam yang sama (Jowo/Laras v0.26.0 melawan
Laravel PHP, Laravel Rust, Axum, PHP polos, C di VM yang sama).
**Laras tetap hanya framework**; semua optimasi umum milik inti
Jowo (kompiler/runtime/modul web/layanan/skrip). **Belum secepat
Rust** untuk handler cepat — angka jujurnya di bawah — tetapi
template Laras naik ±9,7×, statis Laras ±3,6×, dan handler
menunggu 400 sambungan sekarang setara Axum/Laravel Rust dengan
RSS turun dari 462 ke ±200 MiB.

## Akar masalah yang ditemukan (profil, bukan tebakan)

1. **Template**: `_ekspresi()` menyalin seluruh data JSON + papan
   loop setiap ekspresi dievaluasi (60 ekspresi/render kaca) dan
   mengurai ulang ekspresi dari teks tiap putaran loop. Render
   kaca 5,39 ms, hampir semuanya salinan.
2. **Bocor stack fiber**: stack yang tidak masuk pool "dilepas"
   dengan syscall simbolis 16 yang dikira munmap, padahal 16 =
   fchmod. Tidak ada munmap sama sekali; RSS naik linear tanpa
   batas di bawah beban menunggu (462 MiB Laras 400 sambungan).
3. **Pool scripting**: host menyalin seluruh buffer stdout
   kumulatif tiap pemeriksaan latar (potongan kosong tetap
   `saiki + ""`), arena host membengkak sampai RSS pohon
   1.115 MiB dan halaman makin lambat tiap panjaluk.
4. **Bahasa**: alokasi freelist menolkan blok lalu ditimpa lagi,
   hash peta dihitung dua kali, unik dhaptar dicek tiga kali,
   prolog menyalin semua parameter.
5. **Laras**: gerbang request mengurai metadata rute per
   panjaluk, sesi dibaca berulang, model INSERT/UPDATE lalu
   SELECT lagi, keep-alive bawaan hanya 100, catatan tiap
   request hidup juga di produksi, statistik contoh glowing
   3 query COUNT per panjaluk.
6. **Statis**: ±4 realpath + 3 stat + open per panjaluk, tanpa
   cache; buffer sambungan awal 64 KiB per sambungan.
7. **p99 ±60 ms** bukan timer periodik server: 1 sambungan
   p99 0,45 ms; lonjakan muncul saat CPU/generator antre
   (PHP polos juga ±58 ms). Syscall sudah ramping
   (±1 read + 1 write per panjaluk); biaya dominan CPU
   user-space/alokasi, jadi yang dioptimasi CPU per panjaluk.

## Perubahan

- **Template inti** (`pustaka/web/cithakan.jowo`): ekspresi
  dikompile sekali per simpul jadi rencana, data/papan disilih
  tidak disalin, papan loop dianyari di tempat, cache berkas
  dalam satu render, escape cepat, konteks XSS/traversal/
  siklus dipertahankan. API rencana baru:
  `web.cithakan_kompile_teks/berkas` +
  `web.cithakan_render_rencana(_oyod)`. Render kaca
  5,39 → 0,49 ms (11×).
- **Fiber/RSS inti**: syscall simbolis baru 57 munmap
  (Linux x86_64/aarch64) / VirtualFree (Windows), guard page
  Windows VirtualProtect yang dulu no-op kini nyata, pool
  stack 128/worker, munmap ditunda ke scheduler, timer await
  satu stack (bukan dua), buffer sambungan awal 4 KiB,
  TCP_NODELAY. RSS burst 400 tugas surut 57,1 → 18,5 MiB.
- **Statis inti**: cache berkas ≤256 KiB divalidasi satu stat
  (ukuran/mtime/inode/mode; symlink diganti = miss = jalur
  penuh anti-traversal), satu write header+body, Range dari
  cache, berkas besar tetap sendfile, ETag/304 tetap.
- **Bahasa inti**: `alokasi_mentah` reuse freelist tanpa
  penolkan untuk pemanggil yang menulis header+payload,
  freelist pop inline backend, elisi unik redundan, hash peta
  sekali + per kata, param terus (parameter dibaca dari tempat
  argumen), akhir rantai mesin. Hansip/drop/lifetime tidak
  dilemahkan. Regresi slot-sisa JSON dari alokasi mentah
  ditemukan dan diperbaiki (slot sisa dikosongkan tiap tambah).
- **Web/layanan inti**: DB deteksi kata SQL satu pindai,
  busy_timeout tidak direset sia-sia, cookie sesi dipindai di
  tempat, parse angka sesi/cache tanpa alokasi.
- **Laras (framework saja)**: gerbang request fast path,
  sesi dibaca sekali, peran cache proses 5 detik, model
  `RETURNING` satu query, template tanpa pindai penanda CSRF
  + throttle cek ukuran 1 detik, keep-alive 10000/30, statis
  delegasi penuh ke inti, catatan request mati di produksi
  (`LARAS_CATHETAN=urip` untuk menghidupkan), API baru
  `laras.cache_proses_*` (agregat boleh basi, bukan
  sesi/peran/keamanan) dan `laras.kerja_gagal_cacah()`,
  statistik contoh glowing cache 5 detik.
- **Pool scripting**: akar salinan buffer kumulatif diperbaiki
  di `pustaka/sistem` (potongan kosong tanpa salin), ambang
  daur weton 256 KiB, bawaan `pool_saben_kaca=4` (antrean
  berkas global tidak lagi aktif pada ≤4 worker), cache
  manifest/sesi/CSRF per panjaluk, folder panjaluk hanya
  multipart/spawn, base64 jalur cepat. Di HP RAM kecil
  `pool_urip=mati` tetap pilihan sah.

## Benchmark ulang (harness/metode baseline yang sama)

VM sama, 4 inti, loopback, 4 worker, 20 keep-alive (100/400/
1000 untuk menunggu), pemanasan 1 detik + ukur 3 detik,
3 putaran median, isi respons identik terverifikasi 63/63.
PHP/Laravel PHP putaran pertama gagal start (nginx/FPM),
median dari 2 putaran sisanya. Galat 0 kecuali statis
scripting (60 galat reconnect, dicatat apa adanya).

| Skenario | Laras v0.26 | Laras v0.27 | Inti v0.27 | Laravel Rust | Axum | C | Laravel PHP |
|---|---:|---:|---:|---:|---:|---:|---:|
| halo | 7.802 | 11.778 | 12.478 | 22.784 | 23.464 | 29.388 | 158 |
| JSON | 7.905 | 11.038 | 11.803 | 20.417 | 26.584 | 29.269 | 142 |
| template | 196 | 1.898 | 9.879 | 21.639 | 25.252 | 28.063 | 132 |
| sesi | 2.718 | 3.202 | 2.837 | 1.989 | 3.130 | 15.113 | 133 |
| DB | 3.787 | 5.028 | 7.454 | 14.282 | 22.060 | 28.511 | 138 |
| CRUD | 1.272 | 1.646 | 2.890 | 2.792 | 614 | 7.273 | 109 |
| statis | 2.184 | 7.770 | 10.845 | 7.353 | 25.780 | 27.067 | 19.378 |
| tunggu 20 | 392 | 394 | 395 | 383 | 387 | 396 | 66 |
| tunggu 100 | 1.925 | 1.935 | 1.949 | 1.914 | 1.906 | 1.968 | 64 |
| tunggu 400 | 6.027 | 7.568 | 7.670 | 7.546 | 7.543 | 7.755 | 65 |
| tunggu 1000 | — | 8.410 | 9.362 | 15.697 | 17.421 | 18.632 | 58 |

RSS Laras tunggu 400: 462 → 200 MiB; inti 174 → 61 MiB.
Scripting pool: halo 335 → 574, kaca 253 → 479, sesi
126 → 187, statis 2.459 → 7.297 rps (pool kini menang spawn
di halo/kaca/statis; sesi pool 187 masih kalah spawn 201).

Bahasa (median ms, kecil = cepat): fib 29,5 → 27,0
(Rust 11,4; C 6,2), tulisan 3,7 → 2,6 (Rust 1,5),
dhaptar 229,7 → 265,2 median berisik dua modus 171/265
(Rust 35,5), peta 1.243,9 → 935,0 (Rust 480,2; PHP JIT
141,1), alokasi 155,4 → 71,7 (Rust 7,1; C 4,3),
ceksum/modulo2 datar. Kompile program kecil 114 ms
(Rust 414, C 264); binari kecil tetap 53.616 byte
(Rust 4.523.672, C 16.488).

Jujur: halo Laras 52% Laravel Rust / 50% Axum; template
Laras 9% Laravel Rust (inti tanpa Laras 46%); tunggu 1000
sambungan Jowo ±50% Rust (p50 dua gelombang, batas per
worker perlu diteliti); alokasi/dhaptar/peta masih jauh
dari Rust. Belum secepat Rust.

## Batas bukti

Bukti VM x86_64 loopback + qemu/Wine sejauh suite paket.
Belum terbukti di HP Redmi A5 dan PC Windows,
internet publik, PostgreSQL bersama. Contoh glowing belum
online (butuh domain/hosting pengguna). Skrip
pasang/uji v0.27.0 hanya untuk v0.27.0; jangan campur
v0.26.0.

## Contoh glowing dan scaffold (diukur, bukan sintetis)

Mode produksi, 4 worker, 20 keep-alive, pemanasan 1 detik +
ukur 3 detik, batas IP dinaikkan eksplisit di salinan ukur
(setara benchmark), galat 0:

- Glowing `/` (4.274 byte): 780 rps, p50 10,0 ms.
- Glowing `/api/halo`: 11.288 rps, p50 0,61 ms.
- Glowing `/api/statistik-bebarengan`: 2.369 rps.
- Glowing `/dashboard` (login admin, 3.721 byte): 780 rps.
- Glowing `/api/karyawan` (login, 385 byte): 3.098 rps.
- Scaffold `jowo laras gawe tokoku` produksi `/`: 4.286 rps;
  `/api/halo`: 11.934 rps.
- RSS pohon glowing ±136 MiB, scaffold ±130 MiB (4 worker).

Halaman glowing masih ±780 rps: render template + sesi +
statistik per panjaluk; cache rencana template antar-panjaluk
untuk Laras belum ada (butuh slot state native di modul) —
pekerjaan berikutnya, bukan diklaim selesai.

## Suite

30 suite: async inti/web/layanan, Laras, Laras async, pool
scripting, template rencana, Hansip, kata 57, Tahap 4A–4D,
IDE, trapan/webkit, server publik + lanjutan, situs skrip,
contoh kata, modulo, optimasi mesin/peta/runtime, bootstrap
gen1=gen2=gen3 byte-identik (sha256
69b4c98ed7ae8db961072cc4d48b0b4ecae76bb7bf94eff4b94112ed04a80415).
PostgreSQL dilewati (tidak ada server/libpq di VM).

Soak campuran glowing produksi (halo/beranda/statistik/CSS
bergantian, 20 keep-alive, 5 detik per skenario, 6 putaran,
±2 menit): galat 0, RSS pohon 135,7 → 123,5 MiB (datar,
tidak bocor). Rps putaran akhir tertekan kompile oracle yang
berjalan bersamaan di VM yang sama; angka rps soak tidak
dipakai sebagai benchmark.

## Paket

`.deb`, zip Linux x86_64/aarch64/Windows/uji Windows,
source bahasa, source IDE terpisah, contoh; tanpa hex
editor; SHA256SUMS 8 berkas. Audit isi dan ekstraksi bersih
lulus semua: qemu-aarch64 `jowo --version` 0.27.0, Wine
`jowo.exe --version` + kompile program kecil + hasil PE
jalan, source IDE kompile Linux x86_64/aarch64/Windows.
Paket v0.26.0 tidak ditimpa. Perintah Ubuntu HP:
`bash pasang-jowo-0.27.0.sh` lalu `bash uji-jowo-0.27.0.sh`
(skrip mencari berkasnya sendiri; hanya untuk v0.27.0).
