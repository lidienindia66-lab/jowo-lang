# Catatan Jowo v0.28.0 — optimasi handler dan struktur data

> **Arsip historis rilis ini.** Angka dan sebutan di
> dalamnya catatan masa itu, bukan petunjuk atau klaim
> untuk Jowo sekarang. Keadaan sekarang ada di README.md.

Rilis optimasi sesudah v0.27.0. Perintah pengguna 23 Desember 2026
02.13 WIB: "Mulai optimasi handler dan struktur data".
**Laras tetap hanya framework**; optimasi umum milik inti Jowo
(kompiler/runtime/modul web/layanan), Laras hanya mengurangi
overhead framework dan memakai inti. **Belum secepat Rust** untuk
semua skenario — angka jujurnya di bawah — tetapi handler cepat
inti kini ±92% Axum pada halo, Laras halo ±91% Laravel Rust,
template Laras naik dari 1.898 ke 3.064 rps, dan handler menunggu
1.000 sambungan naik dari 9.362 ke 13.524 rps (inti).

## Akar masalah yang ditemukan (profil, bukan tebakan)

1. **Read 64 KiB**: `web_os_waca(fd, 65536)` mengalokasi dan
   menolkan 64 KiB tiap read lalu menyalin data; pada 12.478 rps
   itu ±818 MB/s memset. Buffer epoll 512 event juga dialokasi dan
   dinolkan tiap putaran reactor.
2. **Jam dan parser**: `clock_gettime` ±2,28× per panjaluk; parser
   mengalokasi metode/nama header lalu memindai header lagi untuk
   Content-Length/Transfer-Encoding/Expect/X-Request-Id; header
   respons membandingkan isi tulisan, realokasi saat append body,
   dan membuat tulisan angka sementara.
3. **Async**: reactor memindai seluruh klien aktif tiap putaran,
   bukan hanya klien handler bebarengan.
4. **Struktur data**: temp mesin disimpan/dimuat berulang,
   pemeriksaan indeks dua perbandingan, `dawa`/indeks variabel
   lokal incref/decref sementara, slot ember peta campuran
   splitmix berulang, perbandingan kunci peta per byte, freelist
   dan kelas alokasi tidak inline, `gabung` menyalin per byte,
   `dadi_tulisan_utuh` alokasi berulang.
5. **Template Laras**: rencana render dikompile ulang tiap
   panjaluk (±92 µs dari ±311 µs render kaca); gabungan template
   disalin potongan tiap render; tanda CSRF/sesi/flash dibuat
   walau template tidak menyebutnya; definisi model JSON diurai
   ulang ±26 µs tiap panggilan model/query.
6. **Bug laten oracle**: deskriptor kind 13
   (Interior/TandhaAtom/AtomUtuh) di `src/asli.rs` hanya dua kata,
   padahal kontrak runtime tiga kata; ditemukan karena pergeseran
   rodata membuka segfault `gawe_atom(10)` saat drop. Diperbaiki
   sama seperti backend Jowo.

## Perubahan inti Jowo

- **Handler cepat** (`pustaka/web/asli.jowo`,
  `pustaka/layanan/{asli,bersama_asli,db_asli}.jowo`): read polos
  langsung ke buffer sambungan yang tumbuh mengikuti data nyata
  (TLS tetap lewat transport), epoll 128 event, cache jam reactor
  untuk durasi metrik/log/tenggat, header respons kapasitas persis
  header+body dan digit ditulis di tempat, parser satu pindai,
  intern metode/nama header umum tanpa alokasi, rantai khusus
  klien handler async, pindai NUL SWAR dan hash layanan membaca
  byte langsung. Semantik/urutan 429, sesi tiga statement SQLite
  (batas koherensi antarworker), dan keamanan dipertahankan.
- **Runtime/backend/mesin** (`kompiler/{mesin,backend,runtime}.jowo`
  + cermin oracle `src/asli{,_mesin}.rs`): dead-temp elision,
  `Store;Load` tanpa pop/push (x86_64+aarch64), cek indeks satu
  perbandingan unsigned, cek batas `kanggo` sekali, indeks/`dawa`
  lokal tanpa incref/decref sementara, `tetep` lokal langsung,
  `peta[k]=v` dan tambah lokal unik langsung ke slot, freelist
  inline slot eksplisit, slot ember peta tanpa splitmix berulang,
  kelas alokasi inline, `peta_golek_inti` inline, banding kunci
  ≤8 byte satu kata bertopeng, `heap_jinis`/`jinis` inline,
  `gabung` salin per kata, `dadi_tulisan_utuh` satu alokasi.
  ABI/layout tidak berubah; Hansip/lifetime/drop/COW/refcount
  tidak dilemahkan. Zeroing slot sisa `dhaptar` dipertahankan
  karena cache JSON `pustaka/data` bergantung padanya.
- **Cache rencana template inti** (`pustaka/web/cithakan.jowo`,
  `pustaka/web/utama.jowo`): API baru
  `web.cithakan_render_cache(teks, jeneng, oyod, csrf, data,
  stamp, cache_lawas) -> (asil, cache_anyar)` plus
  `cithakan_rencana_dadi_tulisan`/`cithakan_rencana_saka_tulisan`.
  Rencana diserialisasi tulisan kompak terikat stamp isi dan
  disimpan pemanggil di cache proses; stamp cocok melewati urai
  simpul + kompile ekspresi (deserialisasi ±29 µs lawan kompile
  ±92 µs). Cache rencana bertipe terbukti mustahil tanpa perubahan
  kompiler (modul impor tanpa global bertipe, registri extension
  hardcoded), jadi format serial tepercaya ini dipilih dan
  didokumentasikan: pemalsu cache proses setara penulis template.
  Deserialisasi memvalidasi jinis/operator/arity/kedalaman/cacah/
  overflow; traversal/siklus/kalebu/komponen/rangka tetap
  diperiksa saat render; galat kompile (termasuk cabang mati dan
  konteks XSS) jatuh ke jalur teks persis semantik lama dan tidak
  mengotori cache; data/CSRF tidak pernah masuk cache; semua
  sinkron tanpa menunggu sehingga aman fiber.

## Perubahan Laras (framework saja)

- Cache gabungan template v2: teks gabungan murni terpisah dari
  stamp/flag (tanpa salin potongan per render), stamp ukuran +
  SHA-256 isi diperiksa maksimum sekali per detik per template,
  mode `pangembangan` tanpa cache (edit langsung terlihat), batas
  900.000 byte/template, 128 entri, 8 MiB/proses, eviksi FIFO.
- Flag kebutuhan csrf/sapa/flash dipindai sekali saat gabung;
  halaman yang tidak menyebutnya melewati tanda CSRF baru, query
  sesi, dan pengambilan flash. Konsekuensi terlihat: halaman
  tanpa sebutan `csrf` tidak menerbitkan cookie
  `laras_csrf_tamu` baru, dan flash tidak dikonsumsi halaman yang
  tidak menampilkannya (umur tetap 5 menit).
- Definisi model ringkas tab (cache metadata) untuk query/model
  sinkron; hilang/rusak jatuh ke jalur JSON lama persis. Relasi
  eager, migrasi, dan async gawe/owahi/golek tetap definisi JSON.
- Konsumen cache rencana inti di `_cithakan_render_gabungan`:
  serial di kunci `cithakan_rencana:<jeneng>` cache proses,
  ikut batas FIFO yang sama, eviksi menghapus gabungan+serial;
  mode pangembangan stamp kosong = render teks langsung.

## Benchmark ulang (harness/metode baseline yang sama)

VM sama, 4 inti, loopback, 4 worker, 20 keep-alive (20/100/400/
1.000 untuk menunggu), pemanasan 1 detik + ukur 3 detik, 3 putaran
median, isi respons identik terverifikasi 85/85. Galat 0 kecuali
statis scripting (60 galat 429 rate-limit per mode, dicatat apa
adanya; rps statis scripting karena itu batas bawah) dan
kaca/sesi spawn (3 galat reconnect).

### Jowo inti (tanpa Laras), rps

| Skenario | v0.27 | v0.28 | Axum | Laravel Rust | C | PHP polos |
|---|---:|---:|---:|---:|---:|---:|
| halo | 12.478 | 22.967 | 24.941 | 22.313 | 29.785 | 8.872 |
| JSON | 11.803 | 21.889 | 25.973 | 22.978 | 31.580 | 8.111 |
| template | 9.879 | 18.338 | 24.806 | 20.424 | 26.966 | 7.344 |
| sesi | 2.837 | 4.801 | 3.290 | 2.004 | 15.767 | 4.800 |
| DB SQLite | 7.454 | 13.515 | 23.376 | 13.957 | 27.610 | 1.844 |
| CRUD | 2.890 | 4.896 | 614* | 3.409 | 14.062 | 1.411 |
| statis 4 KiB | 10.845 | 17.465 | 25.631 | 6.308 | 27.970 | 18.201 |
| tunggu 20 | 395 | 395 | 386 | 386 | 395 | 79 |
| tunggu 100 | 1.949 | 1.963 | 1.920 | 1.908 | 1.973 | 79 |
| tunggu 400 | 7.670 | 7.697 | 7.518 | 7.518 | 7.742 | 79 |
| tunggu 1.000 | 9.362 | 13.524 | 17.553 | 15.795 | 18.625 | 75 |

\* CRUD Axum memakai Mutex SQLite sinkron pada implementasi
benchmark, bukan batas Axum. p50 halo inti 0,351 ms, p95 0,694 ms,
p99 4,368 ms; RSS halo 25,8 MiB, tunggu 1.000 65,9 MiB. p99
±50–110 ms pada sesi/DB/CRUD/statis/tunggu 1.000 juga muncul di
pembanding dan baseline (hiccup generator/antrean CPU), bukan
timer server.

### Laras (framework), rps

| Skenario | v0.27 | v0.28 | Laravel Rust | Laravel PHP |
|---|---:|---:|---:|---:|
| halo | 11.778 | 20.345 | 22.313 | 148 |
| JSON | 11.038 | 19.562 | 22.978 | 130 |
| template | 1.898 | 3.064 | 20.424 | 136 |
| sesi | 3.202 | 4.433 | 2.004 | 132 |
| DB SQLite | 5.028 | 8.365 | 13.957 | 133 |
| CRUD | 1.646 | 2.318 | 3.409 | 117 |
| statis 4 KiB | 7.770 | 12.250 | 6.308 | 18.717† |
| tunggu 400 | 7.568 | 7.735 | 7.518 | 65 |
| tunggu 1.000 | 8.410 | 12.557 | 15.795 | 57 |

† Statis Laravel PHP dilayani nginx langsung, bukan framework.
Laras halo ±138× Laravel PHP dan ±91% Laravel Rust; template
±22× Laravel PHP tetapi baru ±15% Laravel Rust — sisa selisih
terbesar. p50 halo Laras 0,374 ms; RSS halo 161,6 MiB (pohon
proses benchmark), tunggu 1.000 207,2 MiB.

Scripting: pool halo 574→644, kaca 479→516, sesi 187→218 rps;
spawn halo 297→306, kaca 292→305, sesi 201→213 rps. Pool tetap
±2,1× spawn pada halo/kaca; sesi pool dan spawn kini setara
(218 lawan 213) karena keduanya dibatasi SQLite bersama.

### Bahasa (median ms, makin kecil makin cepat)

| Skenario | Jowo v0.27 | Jowo v0.28 | Rust | C | PHP JIT |
|---|---:|---:|---:|---:|---:|
| ceksum | — | 196,1 | 177,2 | 200,6 | 243,9 |
| modulo2 | — | 333,8 | 309,0 | 330,4 | 762,0 |
| fib | 27,0 | 25,7 | 11,5 | 6,3 | 110,6 |
| tulisan | 2,6 | 2,9 | 1,8 | 168,7 | 38,2 |
| dhaptar | 265,2‡ | 153,7‡ | 40,0 | 44,8 | 245,9 |
| peta | 935,0 | 549,2 | 418,6 | 282,8 | 167,5 |
| alokasi | 71,7 | 54,8 | 6,9 | 4,0 | 133,2 |

‡ Dhaptar dwimodus: putaran 151–154 ms dan 273 ms; median
153,7 ms tidak boleh dikutip tanpa catatan modus lambatnya.
Kompile program kecil Jowo 92 ms (Rust 467, C 266); binari kecil
49.520 byte (v0.27 53.616; Rust 4.523.672; C 16.488).

### Contoh glowing dan scaffold (produksi, 4 worker, 20 keep-alive)

| Halaman | v0.27 rps | v0.28 rps |
|---|---:|---:|
| glowing beranda | 780 | 1.708 |
| glowing /api/halo | 11.288 | 20.206 |
| glowing statistik bebarengan | 2.369 | 4.336 |
| glowing dashboard login | 780 | 1.292 |
| glowing /api/karyawan login | 3.098 | 3.824 |
| scaffold beranda | 4.286 | 7.578 |
| scaffold /api/halo | 11.934 | 20.282 |

Galat 0; RSS pohon glowing 137,8 MiB, scaffold 131,6 MiB.

## Sisa selisih Rust (jujur)

- Handler cepat inti sudah dekat Axum pada halo/JSON/template
  (±74–92%) tetapi DB inti baru ±58% Axum dan statis ±68%.
- Template Laras baru ±15% Laravel Rust: render inti ±277 µs
  (typed murni ±232 µs) plus overhead framework/data JSON per
  panjaluk masih dominan; cache rencana bertipe butuh perubahan
  kompiler (global bertipe modul) untuk memotong deserialisasi.
- Alokasi bahasa 54,8 ms lawan Rust 6,9 ms; dhaptar modus cepat
  153,7 lawan 40,0; peta 549,2 lawan 418,6 (PHP JIT 167,5);
  fib 25,7 lawan 11,5.
- Tunggu 1.000 sambungan inti 13.524 lawan Axum 17.553 (±77%).
- RSS Laras pohon proses jauh di atas Axum satu proses.

## Pengujian

- Bootstrap gen2=gen3 byte-identik di VM Linux x86_64
  (11.668.368 byte, SHA-256
  `a2a92bee6ab71e751a73de5000286a5e7c3dd31d7f1e74070a0bb5d96d8590b8`).
- Suite penuh `uji/kabeh.py`: 82/100 rangkaian lulus pada jalan
  pertama; sesudah perbaikan harapan versi basi (cli/rename) dan
  pengarahan suite optimasi struktur ke binari Jowo asli, tiga
  rangkaian itu lulus ulang (optimasi struktur 13/13). Suite yang
  relevan langsung lulus: bahasa/Hansip/kata 57/async inti/web
  async/layanan async/Laras 127/Laras async 44/Laras CLI 135/
  scripting 113/template rencana/pool scripting/server publik +
  lanjutan/Tahap 4A–4D/bootstrap/IDE 0.23/trapan/WebKit.
- 15 rangkaian gagal yang tersisa adalah kegagalan lama/basi yang
  sama pada baseline, bukan regresi optimasi: typeck oracle
  (tambah overload + pesan argumen), fuzz kompiler 4 kasus
  `tetep` macet >5 detik di oracle, tahap3b/3c diferensial
  oracle (header Date/warning rustc), struktur/njero cacah
  deklarasi basi, webview2 probe Rust, IDE 0.19.2/0.20.0/0.21.0
  terkunci versi lama, ikon, windows_proses probe, backend PE
  Wine GUI timeout, gui_windows_editor oracle rustc, dan
  tls_acme tls-alpn-01 (gagal persis sama dengan pustaka v0.27.0).
- Soak campuran glowing 6 putaran × 4 halaman × 5 detik:
  galat 0, RSS 137,9→129,3 MiB (tidak tumbuh).
- Audit paket dan audit ekstraksi bersih lulus semua: SHA
  8/8, qemu aarch64 `jowo`/`jowo-rust`/`.deb` versi 0.28.0,
  Wine PE `jowo.exe` + kompile program kecil jalan, source IDE
  kompile tiga target, tanpa hex editor, paket v0.27.0 utuh.

## Bukti dan batas

Bukti rilis ini VM loopback/qemu/Wine sesuai suite; **belum
terbukti** di HP Redmi A5 dan PC Windows, internet publik,
atau PostgreSQL bersama pada versi ini (PostgreSQL lokal suite
lulus). Skrip pasang/uji v0.28.0 hanya untuk paket v0.28.0;
jangan pakai skrip v0.27.0.

Perintah Ubuntu HP:

```bash
bash pasang-jowo-0.28.0.sh && bash uji-jowo-0.28.0.sh
```
