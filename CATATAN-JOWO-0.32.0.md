# Catatan Jowo v0.32.0 — optimasi dalan panas lanjutan

> **Arsip historis rilis ini.** Angka dan sebutan di
> dalamnya catatan masa itu, bukan petunjuk atau klaim
> untuk Jowo sekarang. Keadaan sekarang ada di README.md.

Rilis optimasi sesudah v0.31.0, menindaklanjuti target
pengguna: secepat Rust, benar-benar untuk proyek besar,
dengan benchmark adil sebagai bukti — bukan klaim. Tidak
ada API baru yang wajib dipelajari; kode Laras/Jowo
v0.31.0 jalan tanpa diubah. **Laras tetap hanya
framework**; runtime async dan optimasi umum milik inti
Jowo.

> **Status: rilis final.** Benchmark final di bawah
> dijalankan dengan binari final (bootstrap
> gen2=gen3=gen4), semua pembanding diukur ulang di jalan
> yang sama. Contoh glowing dan Ruang Jowo memakai angka
> dan daftar unduh v0.32.0 format baru. Paritas Rust hanya
> per skenario yang angkanya memang ≥100% di tabel;
> skenario lain dinyatakan belum, apa adanya.

## Akar profil (diukur dulu, baru dioptimasi)

Profil v0.31.0 (mikro + strace + ablasi, VM loopback)
menemukan:

- **Render bertipe Laras ±11,9 µs.** Angka template
  (`"" + nilai`, 90 ns/angka, 60/render = 5,4 µs) bagian
  terbesar; `_meta_siyap` membaca jam 0,82 µs tiap
  panggilan; konteks entheng membuat 3 json kosong baru
  0,64 µs/render; escape 0,62 µs/field bersih;
  `alamat_aman` memindai berulang + alokasi.
- **Alokasi/dhaptar/peta bahasa.** Alokasi 54,3 ms,
  peta 628 ms, dhaptar 148 ms pada mikro bahasa; rangka
  deklarasi pembungkus penerus, pola muat/simpen
  berdisplacement dan terindeks, cek unik COW, dan kali
  pangkat-dua belum dieksploitasi emitter; sirah puteran
  belum rata 16.
- **Database: `getpid` 3×/query.** Sesudah v0.31 sisa
  overhead Jowo di atas C SQLite praktis adalah getpid
  penjaga cabang (3 × ~1,1 µs ≈ 3,3 µs dari ~12 µs pola
  checkout, ±27%), ditambah ~11 `lay_simbol` + ~5
  `lay_sqlite_lib` per query dan konversi sel
  salin-lalu-pindai.
- **Timer fiber: `clock_gettime` ~1,09×/tugas turu.**
  `intine_jalan_sedhela` memanggil `intine_timer_bangun`
  pada setiap ganti fiber, dan jam dibaca lewat syscall
  mentah + alokasi buffer tiap panggilan, walau heap
  timer kosong.

## Perubahan inti Jowo (bisa tanpa Laras)

- **Eliminasi bungkus penerus murni** di IR (oracle Rust
  dan cermin `kompiler/backend.jowo`): deklarasi yang
  hanya meneruskan parameter + konstanta ke deklarasi
  lain tidak lagi membayar rangka sendiri. Semantik,
  urutan argumen, dan hasil persis sama.
- **Pola mesin baru** (oracle `src/asli_mesin.rs` dan
  cermin `kompiler/mesin.jowo`): muat/simpen
  berdisplacement, akses terindeks dhaptar/peta/runtime,
  cek unik COW dengan dua lompat, kali bungkus
  pangkat-dua jadi geser (CMul tetap trap kebak),
  alignment sirah puteran 16 bita x86_64, dan syscall
  simbolis 58 `madvise(MADV_HUGEPAGE)` untuk arena
  (hasil diabaikan; Windows no-op).
- **Runtime**: bebas cilik langsung ke freelist kelas,
  dalan cepet bebas/salin per jinising, prepend tulisan
  di tempat untuk pola `"k" + dadi_tulisan(i)`,
  `dadi_tulisan` dua digit per para, peta satu probe
  (slot kosong dari golek diisi langsung tanpa probe
  kedua). `kompiler/runtime.jowo` digenerate ulang dari
  `RUNTIME` `src/asli.rs` dengan `piranti/gawe-runtime.py`.
- **Cache pid runtime** (slot jembar 31): `pros_os_pid`
  tidak lagi syscall tiap panggilan. Cache diperbarui di
  anak pada setiap clone internal (`web_os_cabang` dan
  dalan miwiti proses), jadi anak cabang tidak pernah
  memakai pid induk dan tidak pernah memakai sambungan
  SQLite warisan induk — dibuktikan uji fork
  `pid_cabang_032`. Batas jujur: fork mentah lewat FFI
  pengguna (`njaba`) tidak melewati runtime; binari
  statis tidak punya jaminan libc untuk
  `pthread_atfork`, jadi dalan itu tetap tanggung jawab
  kode `njaba` sendiri.
- **Jam runtime**: penyangga `clock_gettime` dialokasi
  sekali (slot jembar 32), bukan alokasi+bebas tiap
  panggilan. Timer fiber diperiksa per batch (awal,
  tiap 64 ganti fiber, dan saat antrean siap kosong)
  dan jam tidak dibaca sama sekali bila tidak ada timer.
  vDSO `clock_gettime` belum dikerjakan: batch menghilangkan
  hampir semua panggilan pada dalan tunggu terukur, dan
  parsing auxv/ELF vDSO per arsitektur risikonya belum
  sebanding.
- Slot jembar runtime bertambah dua (31 cache pid, 32
  penyangga jam); jembar pengguna mulai 33. Ini internal
  kompiler/runtime, bukan API.

## Perubahan Laras (framework saja)

- **Cache tulisan angka 0..9999** untuk tampil bertipe
  (isi/atribut/alamat/mentah), tumbuh seperlunya,
  COW-aman; pecahan tetap lewat `dadi_tulisan`.
- **Escape cabang gabungan** dan tulisan bersih kembali
  berbagi incref (mutasi dilindungi COW);
  `alamat_aman` satu pindai tanpa alokasi skema.
- **`_meta_siyap` membaca jam tiap 16 panggilan**;
  konteks entheng memakai json kosong bersama COW;
  memo rute entri terakhir.
- **Generator template menggabungkan append berjejer**
  (literal + `k.csrf_input` + helper tampil bertipe)
  menjadi satu rante `_potongan = _potongan + a + b`,
  literal berjejer jadi satu literal. Tanpa append
  `&owah tulisan` — terbukti berbahaya karena COW
  menyalin buffer utuh tiap panggilan. Escaping XSS,
  CSRF, sesi, flash, dan otorisasi tetap di helper yang
  sama, byte persis.
- **Database layanan**: tabel simbol SQLite satu blok
  diisi sekali, konversi sel teks satu pindai SWAR di
  tempat, pid dibaca sekali per prentah bersama, probe
  tandha pool digabung. Query tetap berparameter;
  sesi/CSRF/otorisasi tidak disentuh perilakunya.

## Putaran 2: intrinsik escape/JSON + scheduler O(1)

Sesudah benchmark putaran 1, dua akar sisa dikerjakan
sebelum rilis (paket putaran 1 tidak dirilis, ditimpa):

- **Intrinsik escape/JSON SWAR (putaran 2)** di runtime
  inti (`html_lolos_inti`, `alamat_aman_inti`,
  `html_lolos_alamat_inti`, `ganti_kabeh_inti`, `json_lolos`
  ditulis ulang; oracle `src/asli.rs` dan cermin
  `kompiler/runtime.jowo`): pindai bersih per kata SWAR,
  tulisan bersih kembali berbagi (COW), kotor ASCII
  dirakit satu pass satu alokasi, kotor non-ASCII jatuh
  ke rakitan segmen `potong_tulisan` persis lama
  (semantik lossy UTF-8 tidak berubah). Backend asli
  mengenali deklarasi pustaka web `_lolos`,
  `_lolos_cepat`, `alamat_aman`, `lolos_alamat`,
  `_ganti_kabeh` hanya bila path modul definisi berakhir
  `pustaka/web/html.jowo`/`cithakan.jowo` dan tandatangan
  persis; awak Jowo di pustaka tetap fallback semantik
  (backend Rust tidak berubah, nama sama di modul
  pengguna tidak kena). Mikro: escape bersih 32B
  359→42 ns/field, JSON bersih 450→52 ns, render rante
  5,37→2,09 µs. Korpus diferensial 173 string byte-sama
  lawan awak lama, oracle, aarch64 qemu, dan Wine/PE.
  Batas jujur: modul pengguna yang path-nya berakhir
  persis sama + nama/tandatangan sama akan diarahkan ke
  intrinsik baku; divergensi lama `json_lolos` bita 0x7f
  (asli mentah, Rust `\u007f`) dipertahankan apa adanya.
- **Scheduler O(1) (putaran 2)** di `pustaka/intine`:
  copot tugas rampung dari dhaptar urip O(1) lewat
  indeks tersimpan (sebelumnya pindai semua tugas hidup
  tiap tugas rampung; di tunggu ±250 tugas/worker
  rata-rata ±125 langkah/panjaluk), ambil saluran O(1)
  lewat sirah antrian (sebelumnya geser seluruh antrian
  tiap tampa; pemadatan amortisasi bila sirah ≥1024).
  Uji tekan: 5.000 spawn×10 ngalah, saluran 20.000
  nilai, 2.000 timer hasil persis.

## Perubahan semantik (jujur, disengaja)

- **Metadata kahanan dari proses lain** bisa terlihat
  paling telat 15 panggilan `_meta_siyap` sesudah
  jendela satu detik berakhir (sebelumnya ~1 detik).
  Pendaftaran dari proses sendiri tetap write-through
  langsung.
- **Timer fiber per batch**: tugas turu yang tenggat
  saat antrean siap ramai dibangunkan paling telat 64
  ganti fiber berikutnya; dalan tunggu lumrah (antrean
  kosong saat semua parkir) tetap langsung.
- Selain itu semantik dijaga persis: isi respons,
  escape byte-sama, fallback dinamis/JSON lama tetap
  ada berlabel, Hansip/lifetime/drop tidak dilonggarkan.

## Benchmark ulang (harness/metode yang sama)

VM Ubuntu x86_64 loopback, 4 worker, generator sama,
HTTP/1.1 keep-alive, 20 sambungan (tunggu
20/100/400/1.000), pemanasan 1 detik, ukur 3 detik,
3 putaran bergantian, median, aplikasi benchmark sama
persis seperti v0.31.0, isi respons identik
byte-for-byte, **galat 0 di semua server dan
skenario web**. Semua pembanding (Laras, Jowo inti,
Laravel Rust, Laravel PHP, Axum, C) diukur ulang di
jalan final yang sama ini dengan binari final putaran 2
(bootstrap gen2=gen3=gen4); kolom v0.31.0 hanya arah
sebelum/sesudah karena beban VM antarjalan berbeda
(variasi antarputaran terlihat, misalnya Laras template
17.082/17.233/19.259 rps — rasio dalam
variasi itu tidak diklaim paritas). **Bukan HP Redmi
A5.** Grafik: `grafik-0.32.html`, data mentah
`hasil-0.32.json` di folder rilis.

### Laras (framework) lawan Laravel, rps

| Skenario | Laras v0.32.0 | Laras v0.31.0 | Laravel Rust | Laravel PHP | % L.Rust |
|---|---:|---:|---:|---:|---:|
| Halo | 20.354 | 21.493 | 24.322 | 151 | 84% |
| JSON | 21.275 | 20.208 | 22.432 | 140 | 95% |
| Template/kaca | 17.233 | 17.127 | 20.134 | 148 | 86% |
| Database | 15.512 | 13.793 | 14.040 | 141 | **110%** |
| CRUD | 3.376 | 3.610 | 3.287 | 123 | **103%** |
| Sesi | 5.142 | 4.745 | 1.879 | 152 | **274%** |
| Statis 4 KiB | 11.984 | 12.337 | 7.213 | 18.370 | **166%** |
| Tunggu 1.000 | 14.653 | 14.556 | 15.121 | 57 | 97% |

Paritas Laras per skenario (median jalan ini): **ya**
untuk database (110%), crud (103%), sesi (274%), statis 4 kib (166%);
**belum** untuk halo (84%), json (95%), template/kaca (86%), tunggu 1.000 (97%).
Catatan variasi: rentang antarputaran beberapa skenario
tumpang tindih dengan pembanding (misalnya CRUD dan
database), jadi median ≥100% di sana bukan bukti tegas
lebih cepat; yang tegas hanya sesi dan statis.
Tunggu di bawah 1.000 terikat waktu tunggu 50 ms itu
sendiri: 20 sambungan Laras 395 lawan Laravel Rust 384 (103%), inti 394 lawan Axum 384 (103%); 100 sambungan Laras 1.955 lawan Laravel Rust 1.909 (102%), inti 1.958 lawan Axum 1.917 (102%); 400 sambungan Laras 7.676 lawan Laravel Rust 7.506 (102%), inti 7.705 lawan Axum 7.525 (102%); angka >100% di sana bukan bukti lebih
cepat, hanya sama-sama mentok di batas tunggu.

### Jowo inti (tanpa Laras) lawan Axum/C, rps

| Skenario | Jowo inti v0.32.0 | v0.31.0 | Axum | C | % Axum |
|---|---:|---:|---:|---:|---:|
| Halo | 22.178 | 22.464 | 26.195 | 27.803 | 85% |
| JSON | 24.126 | 23.816 | 26.351 | 27.928 | 92% |
| Template/kaca | 18.871 | 19.954 | 24.121 | 27.642 | 78% |
| Database | 18.106 | 17.690 | 22.119 | 25.774 | 82% |
| CRUD | 4.195 | 4.216 | 590 | 7.269 | **711%** |
| Sesi | 4.057 | 3.826 | 3.128 | 11.118 | **130%** |
| Statis 4 KiB | 17.739 | 19.356 | 23.439 | 26.200 | 76% |
| Tunggu 1.000 | 15.682 | 14.852 | 17.865 | 18.775 | 88% |

Paritas inti per skenario (median jalan ini): **ya**
untuk crud (711%), sesi (130%);
**belum** untuk halo (85%), json (92%), template/kaca (78%), database (82%), statis 4 kib (76%), tunggu 1.000 (88%).
CRUD inti jauh di atas Axum pada harness ini (Axum CRUD
hanya 590 rps, p50
9,049 ms — anomali
pembanding itu sendiri, jangan dibaca sebagai inti
berkali-kali Rust).

Bahasa median ms (lebih kecil lebih cepat): fib 24,8 lawan Rust 11,2; dhaptar 160,2 lawan Rust 38,2; peta 540,6 lawan Rust 450,6; alokasi 42,5 lawan Rust 6,8; ceksum 198,8 lawan Rust 176,4; tulisan 2,6 lawan Rust 1,6; modulo2 321,5 lawan Rust 311,3.
Kompile kecil 135 ms lawan rustc
758 ms, binari
49.536 bita lawan
4.523.672. Alokasi masih
±6.2× Rust;
dhaptar dan peta juga masih di atas Rust.

### Contoh glowing (produksi, 4 worker, 20 keep-alive)

Beranda **14.404 rps**, `/api/halo`
18.804, statistik async
10.911, galat 0
(1 putaran seperti sebelumnya; angka mutlak antarjalan
berbeda beban VM, jangan dibandingkan mentah dengan
v0.31.0).

## Sisa selisih Rust (jujur, dari data jalan ini)

- **Template** Laras 86%
  Laravel Rust, inti template 78%
  Axum (Laras 17.233 lawan inti
  18.871): escape/JSON kini
  intrinsik SWAR, sisa akar di append literal,
  frame/refcount backend, dan biaya handler per
  permintaan inti bersama, bukan lapisan Laras saja.
- **JSON/halo**: Laras JSON 95%,
  inti JSON 92%
  Axum; halo Laras 84%,
  inti halo 85%
  Axum. Rasio dekat 100% di dalam variasi antarputaran
  tidak diklaim paritas.
- **Tunggu 1.000**: Laras 97%,
  inti 88%
  Axum: scheduler kini O(1) untuk copot tugas/saluran,
  tetapi fiber/tumpukan per sambungan dan RSS masih
  lebih berat dari Tokio.
- **Bahasa**: alokasi ±6.2×,
  dhaptar ±4.2×,
  fib ±2.2× Rust.
- Database inti 82%
  Axum dan INSERT tetap didominasi WAL SQLite sendiri.

**Belum secepat Rust secara umum.** Yang terbukti
setara/melewati hanya skenario yang ditandai ya di
atas, pada harness dan mesin ini.

## Pengujian

Hasil suite integrasi final putaran 2, semua dengan
binari final v0.32.0 di VM Linux x86_64 (bukan HP):

- `inti_cepat_031` 0 gagal, `inti_cepat_032` 0 gagal,
  `laras_cepat_031` 26/26, `laras_cepat_032` 12/12,
  `db_cepat_031` 13 lulus, `db_cepat_032` 2 lulus,
  `pid_cabang_032` lulus (worker pid sendiri + query
  pool benar sesudah cabang), `cithakan_bertipe_030`
  42/42.
- Laras 128/128, Laras async 44/44, Laras CLI 135,
  scripting 113/113, pool 42/42, async inti 12/12,
  bersama 46/46 (PostgreSQL dilewati: server uji tidak ada di VM ini), layanan lulus, layanan async 17/17 (PostgreSQL dilewati, libpq tidak ada),
  backend asli 46/46, mesin 19 lulus + 1 dilewati (qemu aarch64 lulus; wine tidak ada saat suite mesin jalan, Wine/PE dibuktikan korpus F + audit paket bersih), ownership 54/54, drop/interior
  53/53.
- **Dua regresi ditemukan suite dan diperbaiki sebelum
  kandidat final.** (1) `MADV_HUGEPAGE` seluruh arena
  membuat RSS worker pool kecil melonjak (fault kaca
  2 MiB) sampai penegakan `pool_rss_mib=1` membunuh
  worker di tengah permintaan; sekarang hanya bagian
  arena sesudah 64 MiB yang dianjurkan kaca besar.
  (2) Bug lama backend asli (sudah ada di v0.31.0):
  tetepan ke variabel silihan `p = &b` men-deref nilai
  jadi isi `b`, sehingga `*p` segfault; sekarang nilai
  silihan diikat ulang tanpa deref, di oracle Rust dan
  cermin backend Jowo.
- Bootstrap: gen1 dibangun binari putaran 1 (berbeda,
  wajar), lalu gen2 = gen3 = gen4 byte-identik,
  SHA-256
  `0fd010d52b0a5e93335ee117869e462c01a1807ae1c0ba4b6db380d27cf980b1`,
  12.434.856 bita, VM Linux x86_64. Oracle `jowo-rust`
  dibangun ulang dari `src` untuk tiga target
  (x86_64, aarch64-musl, windows-gnu).
- Soak final putaran 2 (produksi, 4 worker, 20
  sambungan, 6 putaran × 4 halaman × 5 detik = 125
  detik per situs, salinan bersih
  priksa+migrasi+seed+bangun): glowing
  **1.503.631 permintaan, 0 galat**, RSS sampel 61,2–66,6
  MiB (akhir 66,6 MiB, datar
  sesudah pemanasan); Ruang Jowo
  **763.903 permintaan, 0 galat**, RSS sampel 138,5–139,8 MiB
  (akhir 139,8 MiB), login
  **10/10 akun** (dashboard 200), `/unduh` 200,
  unduh dummy `.sh` 200 dan `.tar.gz`/`.deb` 303 ke
  berkas ajeg lalu 200. Catatan jujur keep-alive
  >~60 detik dari soak singkat di bawah tetap berlaku.
- Soak singkat kandidat (produksi, 4 worker, 20 keep-alive,
  salinan bersih migrasi+seed+bangun): glowing
  **155.986 permintaan, 0 galat**, RSS total
  supervisor+worker 203,5 MiB datar di semua sampel;
  Ruang Jowo **153.044 permintaan, 0 galat**, RSS
  251,3 MiB datar, login 10/10 akun, `/unduh` 200,
  unduh dummy `.sh` 200 dan `.zip` 303 ke berkas ajeg
  lalu 200. Catatan jujur: pada beban >~60 detik
  sambungan keep-alive mencapai umur wates dan klien
  uji menunggu timeout; perilaku yang sama teramati di
  v0.31.0 dengan harness yang sama, bukan regresi
  v0.32.0, dan belum diselidiki lebih dalam.

## Berkas rilis dan perintah HP

Format paket keputusan pengguna: Linux `.deb` bernama
versi+arsitektur, Windows/source/source
IDE/contoh `.tar.gz` (bukan zip lagi). Paket v0.32.0
tidak menimpa v0.31.0; skrip pasang/uji hanya untuk
versinya sendiri.

- `jowo-0.32.0-aarch64.deb` — Linux ARM64 (HP
  Ubuntu/Debian, Architecture `arm64`).
- `jowo-0.32.0-amd64.deb` — Linux x86_64/amd64
  (Architecture `amd64`).
- `pasang-jowo-0.32.0.sh` + `uji-jowo-0.32.0.sh` —
  skrip pasang memilih sendiri `.deb` yang cocok dengan
  arsitektur mesin dan mencari berkasnya sendiri, tanpa
  placeholder.
- `jowo-windows-amd64-v0.32.0.tar.gz` — Windows amd64.
  Windows.
- `jowo-0.32.0-source.tar.gz` — source bahasa.
- `ide-jowo-source-v0.32.0.tar.gz` — source IDE
  terpisah, dikompile sendiri dengan Jowo v0.32.0.
- `contoh-jowo-v0.32.0.tar.gz` — contoh-contoh,
  termasuk glowing dan Ruang Jowo.
- `jowo-0.32.0-SHA256SUMS.txt` — sidik semua berkas di
  atas beserta kedua skrip.

Di HP Ubuntu/Debian ARM64, taruh
`jowo-0.32.0-aarch64.deb`, `pasang-jowo-0.32.0.sh`, dan
`uji-jowo-0.32.0.sh` di folder yang sama, lalu satu
perintah:

```bash
bash pasang-jowo-0.32.0.sh && bash uji-jowo-0.32.0.sh
```

Paket pengguna tanpa hex editor: isinya `jowo` inti,
IDE Editor Jowo berikon desktop + `aset/`, `pustaka/`,
dokumentasi, contoh, pendamping `jowo-ngarep` (backend
asli tanpa rustc) dan `jowo-rust` (kompatibilitas
`--backend=rust`, tetap butuh rustc).

## Bukti dan batas

Bukti rilis ini: VM x86_64 loopback (suite, bootstrap
gen2=gen3=gen4, benchmark final, soak final), ekstraksi
bersih format baru, qemu aarch64, dan Wine/PE pada tahap
paket. **Belum terbukti**: HP Redmi A5 pengguna,
PC Windows, internet publik,
Let's Encrypt produksi, benchmark HP aarch64, soak
berhari-hari/audit independen. Angka benchmark/soak
bukan angka HP.
