# Catatan Jowo v0.29.0 — Laras bertipe, template terkompile

> **Arsip historis rilis ini.** Angka dan sebutan di
> dalamnya catatan masa itu, bukan petunjuk atau klaim
> untuk Jowo sekarang. Keadaan sekarang ada di README.md.

Rilis sesudah v0.28.0, menindaklanjuti pilihan pengguna
23 Desember 2026 07.52 WIB: "Mulai buat Laras seperti itu"
(template dikompile saat bangun menjadi fungsi langsung,
model database bertipe, alokasi per permintaan dikurangi).
**Laras tetap hanya framework**; fondasi umumnya milik inti
Jowo (kompiler/runtime/modul web/layanan/data) dan bisa
dipakai tanpa Laras. **Belum secepat Rust** untuk semua
skenario — angka jujurnya di bawah. Contoh glowing beranda
naik dari 1.708 ke 7.711 rps (±4,5×) dan template Laras
benchmark naik dari 3.064 ke 3.844 rps, tetapi template
Laras itu baru ±18% Laravel Rust pada harness yang sama;
sisa selisih terbesar belum tertutup.

## Arsitektur: inti Jowo vs Laras

### Inti Jowo (bisa tanpa Laras)

- **Global modul privat (`jembar`)**: modul kini bisa punya
  kahanan global bertipe yang privat untuk modul itu
  (tidak diekspor ke pengimpor). Hansip memeriksa jinising
  isinya (tipe yang tidak aman disimpan ditolak), dan ada
  peling bocor untuk global dhaptar yang tumbuh tanpa batas
  di dalam putaran. Ini fondasi yang di v0.28.0 dinyatakan
  belum ada sehingga cache rencana template terpaksa
  diserialisasi menjadi tulisan.
- **Cache rencana template bertipe + helper terkompile**
  (`pustaka/web/cithakan.jowo`, `pustaka/web/utama.jowo`):
  rencana render kini disimpan sebagai wangun bertipe di
  global privat modul web (`web.cithakan_render_cache_typed`),
  bukan serial tulisan yang dideserialisasi tiap render.
  Helper tampil isi/atribut untuk template terkompile
  (`web.cithakan_kompile_tampil_isi` /
  `web.cithakan_kompile_tampil_atribut`) juga milik inti
  web: escaping XSS konteks isi vs atribut tetap diperiksa
  inti, bukan diserahkan ke framework.
- **Pecahan cepat** (`pustaka/data/asli.jowo` dan runtime):
  format pecahan menjadi tulisan dan urai tulisan menjadi
  pecahan memakai jalur cepat digit terpendek yang benar
  (gaya Ryu). Render lama dipertahankan: mode biasa tanpa
  notasi ilmiah, `1.0` menjadi `1`, `-0.0` menjadi `-0`;
  mode debug (di dalam dhaptar) ilmiah bila eksponen
  >= 16 atau <= -5 dan bilangan bulat mendapat `.0`.
  Format lama terbukti salah digit terakhir untuk sebagian
  nilai 17 digit dan sangat lambat pada magnitudo ekstrem;
  keduanya diperbaiki, dan roundtrip format→urai kembali
  persis pada korpus uji `uji/pecahan_029_e2e.py`.
- **Layanan typed** (`pustaka/layanan/`): bind query
  berparameter bertipe `dhaptar<json>` untuk SQLite
  (`takon/lakokake_panyimpen_typed_ing` pada pegangan pool)
  dan PostgreSQL (`pg_takon_typed`/`pg_lakokake_typed`
  dengan `jinis_kolom`, varian `*_bebarengan` untuk handler
  async), sel hasil bertipe langsung tanpa urai teks per
  sel. Pecahan NaN/tanpa wates ditolak jalur typed sebelum
  perintah jalan. Query tetap berparameter; tidak ada SQL
  yang dirangkai dari isian pengguna.

### Laras (framework saja, di atas inti)

- **Template terkompile saat bangun**: `jowo laras bangun`,
  `jowo laras mlaku`, dan `jowo laras priksa` mengompile
  template `cithakan/*.cithakan` menjadi deklarasi render
  langsung di `cithakan_kompile.jowo` (berkas hasil
  generate, jangan diedit; kepala berkas mencatat template
  terkompile dan yang fallback). Fungsi render didaftarkan
  lewat `laras.ndhaftar_cithakan_kompile` ke registry
  privat global modul Laras; hanya fungsi dari kode
  aplikasi sendiri yang masuk registry, data/CSRF tidak
  pernah masuk. Di mode produksi `cithakan()` /
  `cithakan_render()` memakai jalur terkompile bila nama
  terdaftar; konteks framework (csrf/sapa/flash) dibangun
  hanya menurut flag c/s/f yang terdaftar, sama seperti
  flag kebutuhan v0.28.0, dan data aplikasi menang tanpa
  menyalin data atau menyuntik bawaan ke data.
- **Fallback + saklar**: template yang tidak aman dikompile
  (mis. `{% panggon %}` di luar isi unsur pada rangka
  contoh glowing) tetap dirender dinamis dan dicatat
  sebagai fallback di kepala `cithakan_kompile.jowo`;
  template yang tidak terdaftar tetap memakai gabungan
  cache v2, kini dengan cache rencana bertipe inti.
  Saklar lingkungan `LARAS_CITHAKAN_DINAMIS=1` memaksa
  jalur dinamis lama di produksi (untuk membandingkan /
  jalan mundur); mode `pangembangan` selalu dinamis supaya
  perubahan template langsung terlihat.
- **Model/CRUD typed**: definisi model yang terdaftar
  di-cache sebagai wangun bertipe privat (`_DefModel`:
  kolom, relasi, aturan validasi yang sudah diurai, kunci
  JSON, jinis kolom PostgreSQL, SQL konstanta siap pakai),
  bukan JSON definisi atau teks tab yang diurai tiap
  operasi. Query model/takon/kaca/eager/busak/transaksi
  memakai bind bertipe layanan; sel hasil bertipe langsung
  dipetakan ke objek JSON dengan kunci dari definisi
  (NULL kembali ke bawaan lama, kabeneran SQLite 1/0
  menjadi kabeneran JSON). Cache definisi diperbarui
  bersama cache metadata (daftar ulang nama yang sama ikut
  write-through, priksa ukuran berkas kahanan maks
  1×/detik, umur cache 30 detik), jadi definisi basi tidak
  dipakai sesudah daftar ulang. Fallback definisi JSON lama
  hanya bila definisi bertipe tidak ada atau rusak.
  `digawe`/`diowahi`/`dibusak` adalah epoch detik UTC dari
  satu `_saiki()` per operasi.
- **Perubahan semantik yang terlihat**:
  - `model_busak` (dan `model_busak_tenanan` /
    `model_balekake`) mengembalikan cacah baris yang
    benar-benar kena: `0` bila baris tidak ada atau sudah
    dibusak, bukan selalu `1`.
  - Sumber CRUD `DELETE` pada baris tidak ada / sudah
    dibusak kini menjawab **404** (dari cacah baris kena
    `model_busak`, sesudah gerbang otorisasi/CSRF), bukan
    200.
  - Sumber CRUD `PUT` yang gagal validasi atau gagal model
    menjawab **422** JSON; baris yang tidak ketemu
    menjawab 404.
- **`Takon.isian_typed`**: wangun `Takon` kini membawa
  `isian_typed: dhaptar<json>` sejajar dengan `isian`
  teks, untuk bind typed layanan. `isian` teks tetap ada
  untuk fallback definisi JSON lama dan kode yang membaca
  `q.isian` sendiri; pambangun takon mengisi keduanya.

IDE Hitam Perak tidak diubah tampilannya: source IDE
internal masih v0.28.0, dibangun ulang dengan kompiler
v0.29.0; zip source IDE dinamai
`ide-jowo-source-v0.29.0.zip` mengikuti rilis.

## Benchmark ulang (harness/metode baseline yang sama)

VM sama, loopback, 4 worker, HTTP/1.1 keep-alive,
pemanasan 1 detik + ukur 3 detik, median 3 putaran (bahasa
median 5, glowing 1 putaran seperti v0.28.0), isi respons
terverifikasi 66/66 persis, galat 0 pada semua skenario web
di bawah. Pembanding (Axum/Laravel Rust/C/Laravel PHP)
diukur ulang pada jalan yang sama, jadi angka pembanding
bergerak dari catatan v0.28.0 (beban VM); bandingkan
rasio dalam tabel ini, bukan absolut lintas hari.

### Jowo inti (tanpa Laras), rps

| Skenario | v0.28 | v0.29 | Axum | Laravel Rust | C | Laravel PHP |
|---|---:|---:|---:|---:|---:|---:|
| halo | 22.967 | 22.446 | 28.317 | 21.323 | 30.041 | 152 |
| JSON | 21.889 | 23.244 | 26.869 | 23.017 | 29.691 | 158 |
| template | 18.338 | 18.073 | 25.076 | 21.671 | 28.338 | 136 |
| sesi | 4.801 | 3.674 | 3.051 | 1.965 | 9.764 | 153 |
| DB SQLite | 13.515 | 12.232 | 21.577 | 15.699 | 28.234 | 149 |
| CRUD | 4.896 | 3.328 | 630* | 3.294 | 9.062 | 119 |
| statis 4 KiB | 17.465 | 19.467 | 23.545 | 7.336 | 26.233 | 18.367† |
| tunggu 50ms ×20 | — | 396 | 385 | 385 | 396 | 68 |
| tunggu 50ms ×100 | — | 1.963 | 1.905 | 1.914 | 1.972 | 67 |
| tunggu 50ms ×400 | — | 7.691 | 7.546 | 7.520 | 7.755 | 68 |
| tunggu 50ms ×1.000 | — | 14.453 | 18.138 | 16.274 | 18.530 | 57 |

\* CRUD Axum memakai Mutex SQLite sinkron pada implementasi
benchmark, bukan batas Axum. † Statis Laravel PHP dilayani
nginx langsung, bukan framework. Halo/JSON/template inti
±79–87% Axum pada jalan ini; sesi/CRUD inti di atas
Axum/Laravel Rust pada implementasi benchmark ini; DB inti
±57% Axum. Penurunan sesi/CRUD/DB dari v0.28.0 sejalan
dengan gerakan pembanding dan sebaran putaran (CRUD inti
putaran 4.828/3.328/3.277), jadi jangan dibaca sebagai
regresi pasti tanpa jalan ulang.

### Laras (framework), rps

| Skenario | v0.28 | v0.29 | Laravel Rust | Laravel PHP |
|---|---:|---:|---:|---:|
| halo | 20.345 | 21.167 | 21.323 | 152 |
| JSON | 19.562 | 19.591 | 23.017 | 158 |
| template (kaca) | 3.064 | 3.844 | 21.671 | 136 |
| sesi | 4.433 | 4.510 | 1.965 | 153 |
| DB SQLite | 8.365 | 12.489 | 15.699 | 149 |
| CRUD | 2.318 | 3.118 | 3.294 | 119 |
| statis 4 KiB | 12.250 | 12.018 | 7.336 | 18.367† |
| tunggu 50ms ×400 | — | 7.698 | 7.520 | 68 |
| tunggu 50ms ×1.000 | — | 13.283 | 16.274 | 57 |

Laras halo ±99% Laravel Rust dan ±139× Laravel PHP pada
jalan ini; DB naik ±49% dari v0.28.0 ke ±80% Laravel Rust;
CRUD ±95% Laravel Rust. Template kaca naik ±25% tetapi
baru ±18% Laravel Rust — sisa selisih terbesar, belum
tertutup oleh template terkompile pada skenario benchmark
ini (halaman kaca benchmark membawa data/konteks framework
yang tetap dibangun per permintaan). p50 halo Laras
0,378 ms; RSS halo 36,9 MiB, tunggu 1.000 81,1 MiB.

### Bahasa (median ms, makin kecil makin cepat)

| Skenario | Jowo v0.28 | Jowo v0.29 | Rust | C | PHP JIT |
|---|---:|---:|---:|---:|---:|
| ceksum | 196,1 | 199,7 | 178,2 | 199,5 | 257,5 |
| modulo2 | 333,8 | 329,4 | 302,2 | 328,4 | 754,4 |
| fib | 25,7 | 25,0 | 11,8 | 6,5 | 110,9 |
| tulisan | 2,9 | 2,6 | 1,6 | 161,0 | 36,7 |
| dhaptar | 153,7‡ | 165,9 | 39,3 | 41,7 | 238,3 |
| peta | 549,2 | 637,8 | 505,1 | 348,5 | 147,6 |
| alokasi | 54,8 | 55,0 | 7,0 | 4,2 | 134,5 |

‡ Dhaptar v0.28.0 dwimodus; median v0.29.0 165,9 ms
(putaran 153,1–193,7). Peta memburuk dari v0.28.0 pada
jalan ini dan tetap di belakang Rust/PHP JIT. Kompile
program kecil Jowo 82 ms (Rust 1.915, C 311); binari kecil
49.520 byte (Rust 4.523.672; C 16.488).

### Contoh glowing (produksi, 4 worker, 20 keep-alive)

| Halaman | v0.28 rps | v0.29 rps |
|---|---:|---:|
| glowing beranda | 1.708 | 7.711 |
| glowing /api/halo | 20.206 | 17.541 |
| glowing statistik bebarengan | 4.336 | 6.092 |

Galat 0; `cithakan_kompile.jowo` contoh glowing hasil
generate 94.050 byte (7 template terkompile, 1 fallback
rangka); RSS ±59–62 MiB. Beranda naik ±4,5× terutama dari
template terkompile + model typed; /api/halo turun sejalan
gerakan halo inti/pembanding pada jalan ini.

## Sisa selisih Rust (jujur)

- Template Laras benchmark baru 3.844 lawan Laravel Rust
  21.671 rps (±18%): template terkompile menutup banyak
  pada contoh glowing, tetapi skenario kaca benchmark
  masih didominasi pembangunan data/konteks per permintaan.
- DB inti 12.232 lawan Axum 21.577 (±57%); statis inti
  ±83% Axum; tunggu 1.000 sambungan inti 14.453 lawan
  Axum 18.138 (±80%), Laras 13.283 lawan Laravel Rust
  16.274 (±82%).
- Alokasi bahasa 55,0 ms lawan Rust 7,0 ms; dhaptar 165,9
  lawan 39,3; peta 637,8 lawan 505,1 (PHP JIT 147,6);
  fib 25,0 lawan 11,8.
- RSS Laras per proses lebih ramping dari v0.28.0 pada
  harness ini, tetapi soak glowing pohon proses tetap
  ±382 MiB (6 proses).

## Pengujian

- Bootstrap gen2=gen3 byte-identik di VM Linux x86_64
  (12.067.696 byte, SHA-256
  `82070d938262b987da2acd33284112e6ea183b572cf392caae4d6d3fc5c9d347`).
- Suite relevan lulus: pecahan 7/7, jembar modul 14/14,
  cache rencana template 10/10, contoh kata 278/278,
  async inti 12/12, web async 11/11, layanan async 24/24,
  optimasi struktur v0.28.0 13/13, backend asli 46/46,
  server publik 29/29, server publik lanjutan 59/59,
  Laras 127/127, Laras async 44/44, Laras CLI + IDE Laras
  135/135, scripting 113/113, pool scripting 42/42.
- Suite relevan yang belum bersih pada jalan itu, dicatat
  apa adanya: tembung kunci 27/29, kata17 83/84, Hansip
  65/69 (termasuk harapan versi 0.28.0 yang basi), njero
  50/52. Suite penuh `uji/kabeh.py` jalan pertama
  51 lulus / 51 gagal dari 102 rangkaian; jalan ulang
  subset yang gagal membaik (19/52 lalu 8/12 pada subset
  terakhir) dan kegagalan sisanya adalah kegagalan
  lama/lingkungan/versi-basi yang sama seperti baseline
  v0.28.0 (IDE terkunci versi lama, ikon, webview2 probe,
  backend PE Wine, tls_acme), bukan regresi baru yang
  teridentifikasi. Jangan baca ini sebagai suite penuh
  hijau.
- Soak campuran glowing 6 putaran × 4 halaman: total
  1.268.738 permintaan, galat 0, ±125 detik; RSS pohon
  346,6 MiB awal, naik ke ±381 MiB pada putaran pertama
  lalu stabil 381,4–383,6 MiB (tidak tumbuh terus).
- Audit paket dan audit ekstraksi bersih v0.29.0 lulus:
  SHA 8/8, qemu aarch64 `jowo`/`jowo-rust`/`.deb` versi
  0.29.0 + kompile halo aarch64, Wine PE `jowo.exe` +
  kompile halo PE jalan, source IDE kompile tiga target,
  contoh dari hasil ekstraksi jalan (termasuk laras
  priksa mengisi `cithakan_kompile.jowo`), tanpa hex
  editor, paket v0.28.0 utuh.

## Berkas rilis dan binari

Berkas rilis v0.29.0 (nama persis pola v0.28.0):
`jowo-0.29.0.deb`, `pasang-jowo-0.29.0.sh`,
`uji-jowo-0.29.0.sh`, `jowo-aarch64-v0.29.0.zip`,
`jowo-linux-x86_64-v0.29.0.zip`,
`jowo-windows-amd64-v0.29.0.zip`,
`ide-jowo-source-v0.29.0.zip`, `contoh-jowo-v0.29.0.zip`,
dan `jowo-0.29.0-SHA256SUMS.txt`. Ukuran dan SHA-256
delapan berkas paket (7 zip + .deb) yang otoritatif ada di
`jowo-0.29.0-SHA256SUMS.txt` di samping paketnya — catatan
ini ikut di dalam paket, jadi SHA paket tidak bisa
mencantumkan dirinya sendiri secara persis. Binari di
dalam paket (ukuran byte + SHA-256):

| Binari | Ukuran | SHA-256 |
|---|---:|---|
| jowo Linux x86_64 (final) | 12067696 | `82070d938262b987da2acd33284112e6ea183b572cf392caae4d6d3fc5c9d347` |
| jowo Linux aarch64 | 21709680 | `06c5b84db05f349cb7609c3ccf7baf22403421f521eb74bc6e2fce117dd79468` |
| jowo Windows AMD64 | 12592128 | `ad5154b075fd0bfb5195ee57692c167f74beec74e174aad6561c5f6479bb5d2b` |
| jowo-ngarep Linux x86_64 | 10157928 | `b547a2661b310d6414949ca4dc555b4049beaae10a43c9ef3822dc080e6f4e8e` |
| jowo-ngarep Linux aarch64 | 18358120 | `384db3f27e1d11832ce4b375858b1416e5653388b947653887dbfbd7948e14c0` |
| jowo-ngarep Windows AMD64 | 10626560 | `f11dd0a69fba7b933a423e8fff7808fdd4a81f34a86f0efde38ee8da9ffe9811` |
| editor Linux x86_64 | 1645848 | `35ad8b620edfd8b6f8963082f418cb735b93b316bfb51e32f694680fa2edc8f9` |
| editor Linux aarch64 | 2686232 | `0baa16642b4f2af2b81fa40b9c096d8389acb648d5e93537f8106d1950869d15` |
| editor Windows AMD64 | 1720832 | `3b885c16ca8f349aa460f699efe1b6f0e52dc785351df7b6b620eb569f55bfbb` |
| jowo-rust Linux x86_64 | 6862312 | `3d73106b418e5881db7e072615b965db9d7380c9ba47b85f88abec08cbc86c5a` |
| jowo-rust Linux aarch64 | 6077904 | `a7cbdb61961869d4ac157800fef4889f9afe837f71cba634029268e9eda2237e` |
| jowo-rust Windows AMD64 | 7215104 | `0333bea687af5f96feaacf01d9035df86c7230b5a937e6657da5c866d6711208` |

Tanpa hex editor. `pustaka/` wajib di samping binari
`jowo` satu versi; aset IDE wajib di samping binari editor
(belum ditanam); mode HTML Windows butuh WebView2 Runtime
dan tidak jalan tanpa WebView2 Runtime (native cadangan yang dipakai
di sana); `--backend=rust` lewat `jowo-rust` tetap butuh
rustc.

## Bukti dan batas

Bukti rilis ini VM loopback/qemu/Wine sesuai suite;
**belum terbukti** di HP Redmi A5 dan PC Windows,
internet publik, atau PostgreSQL bersama pada versi ini
(PostgreSQL lokal suite lulus). Skrip pasang/uji v0.29.0
hanya untuk paket v0.29.0; jangan pakai skrip v0.28.0.

Perintah Ubuntu HP (folder unduhan berisi
`jowo-0.29.0.deb`, `pasang-jowo-0.29.0.sh`, dan
`uji-jowo-0.29.0.sh`):

```bash
bash pasang-jowo-0.29.0.sh && bash uji-jowo-0.29.0.sh
```
