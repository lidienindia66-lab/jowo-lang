# Catatan rilis Wojo v0.1.2 — cache gaya CSS

> **Ringkasan (historis):** Catatan rilis **Wojo v0.1.2** (16 Desember
> 2026). Isi utama: halaman bergaya tidak lagi merakit dan memindai
> CSS-nya setiap permintaan — ada cache badan gaya per proses, jalur
> cepat penggantian `</`, dan `dawa(*s)` yang tidak lagi menyalin
> tulisan. Sintaks, kata kunci, API, dan keluaran CSS tidak berubah
> satu byte pun. Status/batas: benchmark loopback VM yang sama naik
> 1.527,6 menjadi 5.242,55 permintaan/detik (3,43x) untuk seluruh
> perbaikan sekaligus; itu bukan bukti internet/HP/server sungguhan,
> dan v0.1.2 belum diuji di HP/Wayland/PC Windows saat catatan ini
> dibuat (kemudian pemilik mengonfirmasi v0.1.2 lancar di HP-nya,
> tercatat di catatan v0.1.3/v0.1.4). Penjelasan di bawah diterjemahkan
> ke bahasa Indonesia; contoh kode dan nama historis dipertahankan.

16 Desember 2026. Rilis kecil dari uji beban v0.1.1: halaman yang
bergaya tidak merakit dan memindai CSS-nya lagi setiap permintaan.
Sintaks, kata kunci, API, dan keluaran CSS **tidak berubah satu byte
pun**. Hansip v0.1.1 ada di `CATATAN-WOJO-0.1.1.md`; perilaku persisnya
di `SPESIFIKASI.md` §11, nama internal di `KAMUS.md` §10p.

**Wojo v0.1.2 belum diuji di HP sungguhan, Wayland, maupun PC Windows
sungguhan.**

Benchmark sesi yang sama (16 Desember 2026, **loopback VM bersama,
bukan internet, bukan HP, bukan PC/server sungguhan**; server dan
generator berbagi jatah CPU VM yang sama, larian kedua versi
bolak-balik dalam satu sesi, kode server dan data persis sama, log
JSON menyala, beban campuran sekitar 40% halaman HTML bergaya, 20%
CSS statis, 20% JSON, 20% SQLite). Yang diukur **seluruh perbaikan
v0.1.2 sekaligus** — cache badan gaya, jalur cepat `</`, dan
`dawa(*s)` tanpa salin — **bukan cache saja**, dan benchmark ini
tidak bisa membagi hasilnya ke masing-masing perbaikan:

- Closed-loop 32 sambungan: median v0.1.1 **1.527,6** menjadi
  v0.1.2 **5.242,55 permintaan/detik (3,43x)**.
- 5.000 pengunjung/30 detik: CPU server per permintaan **2,67x
  lebih kecil**, p95 **2,61 menjadi 1,01 ms**.
- 10.000 pengunjung/40 detik: CPU server per permintaan **2,70x
  lebih kecil**; pada beban tawaran ini v0.1.1 jenuh kuota CPU VM
  dan v0.1.2 tidak. Rasio p95 median 35,7x di skenario ini
  **jangan dikutip sebagai percepatan umum**: pembilangnya latensi
  antrean saat jenuh di mesin ini, bukan biaya halaman.
- Semua respons beban **200 dengan isi sah** di kedua versi, dan
  byte halaman bergaya sama dengan v0.1.1.

Angka permintaan/detik dan titik jenuhnya milik mesin ini; jangan
dikalikan jadi klaim server sungguhan, internet, HP, ARM64, atau
Windows. Daftar paket final dan SHA-256-nya ada di
`wojo-0.1.2-SHA256SUMS.txt` di samping paket, sengaja **bukan** SHA
yang ditulis di dalam paket atau pohon sumber ini. Skrip pasang
v0.1.1 dan yang lebih lama **jangan dipakai untuk v0.1.2**.

## Sebab persis, dari audit kode

Uji beban loopback v0.1.1 menunjukkan halaman HTML biaya CPU paling
besar, dan varian tanpa CSS inline jauh lebih cepat. Audit kode
menemukan sebabnya bukan hanya rakitan `css_gaya`:

1. `web.css_gaya(...)` di `pustaka/njero/css.jowo` merakit lagi
   sekitar 5,4 KB CSS setiap permintaan. Badannya (dasar, komponen,
   layar) 4.617 byte dan sama untuk setiap tema dan warna; yang beda
   hanya kepala tetapan `:root` 354–745 byte. Cache di kode pengguna
   belum bisa: variabel tingkat atas tidak dikenal di dalam
   `deklarasi`, dan modul `.jowo` yang diimpor tidak punya keadaan
   global yang bisa diubah.
2. Yang lebih besar: `html_kaca` memasang gaya lewat `_ganti_kabeh`
   untuk mengganti `</` menjadi `<\/`, dan putaran itu memotong dan
   mencocokkan setiap byte sendiri, padahal gaya pustaka tidak pernah
   memuat `</`.
3. Akar yang membuat putaran itu berat: `dawa(*s)` untuk `s: &tulisan`
   di codegen menjadi `(*s).clone().len()`, jadi `nalika i < dawa(*s)`
   menyalin seluruh tulisannya setiap byte — gaya 5,4 KB sekitar 29 MB
   salinan setiap halaman. Putaran yang sama ada di `html`/`css`/
   `javascript` semuanya.

Cache gaya saja tanpa memperbaiki dua yang terakhir akan meninggalkan
biaya terbesarnya, jadi ketiganya diperbaiki bersamaan.

## Apa yang berubah

- **Cache badan gaya, satu tempat setiap proses.** Isinya CSS tetap
  Wojo di `pustaka/njero/css.jowo`; yang native hanya extension tipis
  `_css` di `src/runtime.rs`, satu `OnceLock<String>` pustaka standar,
  karena modul `.jowo` tidak bisa memegang keadaan proses (persis
  alasan `_situs`). Badan gaya dirakit sekali setiap proses; setiap
  panggilan `css_gaya`/`css_gaya_warna` hanya merakit kepala `:root`
  kecil lalu menyalin badan yang tersimpan ke tulisan yang dimiliki
  pemanggil. **Tidak ada kunci dan tidak ada isian pengguna di cache:**
  tema dan warna tidak masuk ke sana sama sekali, jadi warna sah yang
  jumlahnya jutaan atau tema dari jaringan berapa pun tidak
  memperbesar tempatnya, dan tidak ada data pengguna atau rahasia yang
  tersimpan. Panggilan pertama yang bertabrakan ulir server bersamaan
  semuanya mendapat badan yang tersimpan. Extension `_` hanya boleh
  diimpor pustaka baku, jadi kode pengguna tidak bisa meracuni isinya.
- **Jalur cepat `</` di `html_kaca`.** Bila yang dicari ASCII semua
  dan tidak ada menurut pencarian tulisan runtime (`ngandhut`),
  tulisannya dikembalikan apa adanya. Bila `</` memang ada, putaran
  penggantian lama jalan persis, termasuk yang tumpang tindih dan
  berdampingan Unicode; yang dicari bukan ASCII tidak pernah lewat
  jalur cepat, jadi bentuk lossy yang aneh tetap lama. Ini juga
  menolong naskah JS dan `html_alamat_aman`.
- **`dawa(*s)` tidak menyalin lagi.** Codegen sekarang menghasilkan
  `(*s).len()` untuk silihan, dan tempatnya sendiri untuk
  variabel/kolom/indeks; jembar, hasil deklarasi, dan literal tetap
  seperti lama. Ini memperbaiki setiap putaran `nalika i < dawa(*s)` di
  pustaka dan kode pengguna, bukan hanya CSS.

Yang **tidak** dibuat, dan sebabnya: tautan stylesheet terpisah.
`html_kaca` tidak punya tempat tautan, dan yang benar butuh jalur
rute, tema, kepala cache, dan CSP yang diputuskan bersamaan — bukan
tambahan kecil yang aman di rilis cache ini, dan akan mengubah bentuk
halaman yang sekarang byte-nya persis v0.1.1. Gaya tetap ditempel di
halaman, jadi byte jaringan tidak berkurang; yang hilang biaya CPU
merakit dan memindai. Epoll, pool SQLite, dan HTTP/2 juga bukan rilis
ini.

## Bukti

`uji/cache_css_e2e.py` (terdaftar di `uji/kabeh.py`), baseline
`uji/baseline_css_0_1_1.json` yang diambil **sebelum** perubahan
v0.1.2 dari binari dan pustaka v0.1.1, berkas css/html/codegen/
runtime-nya dicocokkan SHA-256-nya dengan `wojo-0.1.1-source.zip`:

- 162 kasus byte-per-byte (panjang + SHA-256, ditambah isi utuh tiga
  tema): `css_gaya` setiap tema termasuk tidak dikenal/kosong/Unicode/
  huruf besar/spasi/panjang, `css_gaya_warna` empat tema x 20 warna
  (`#rgb`/`#rrggbb` sah, rusak, pendek, panjang, injeksi
  `</style><script>`), `css_warna_bener`, shim lama `css`/`html`,
  `html_kaca` termasuk gaya/naskah yang memuat `</` tumpang tindih dan
  Unicode, alamat dengan spasi, dan lolos panjang.
- Proses server segar ditabrak 64 permintaan pertama bersamaan di
  `127.0.0.1` (ulir server asli): semuanya 200 dan byte-nya sama
  baseline, termasuk permintaan sesudah cache penuh.
- 30.000 tema tidak dikenal yang berbeda-beda dengan warna `#rrggbb`
  sah yang berbeda-beda: panjang keluaran tetap persis, RSS puncak
  wajar, dan uji struktural satu `OnceLock` tanpa peta kunci isian.
- Bentuk `dawa` semua (silihan, jembar, kolom wangun, indeks, hasil
  deklarasi, dhaptar/peta) dan codegen tanpa `clone().len()`; Hansip
  tetap lolos untuk kode sah dan Bosok untuk kode bosok; `_css`
  ditolak untuk kode pengguna.

Angka uji akhir pohon di VM (16 Desember 2026, regresi penuh
dijalankan lagi utuh): `uji/kabeh.py` **47 lulus, 0 gagal, 0
dilewati dari 47**, tanpa baris LEWATI di dalam suite-nya;
`cache_css` 181/181, `html_css_js` 37/37, `situs` 36/36,
`modul_ringkas` 30/30, `hansip` 69/69, `fuzz_kompiler`
9242/9242 kasus, `postgres` 48/48, `windows` 38/38
(cross-compile + Wine di Xvfb, bukan PC Windows sungguhan), dan
`cargo test` 9/9. Jujur soal larian sebelumnya di hari yang sama:
regresi sekali 46 lulus dan 1 gagal karena `fuzz_kompiler` kasus
`tetep/rante_wangun` melewati batas 5,0 detik di VM yang sedang
penuh (9241/9242; suite itu sendiri lalu 9242/9242), dan catatan
larian itu keliru menyebut mingw/Wine tidak ada — toolchain-nya memang
ada, `x86_64-w64-mingw32-gcc` di PATH dan Wine di
`/usr/lib/wine/wine64`, dan deteksi `uji/windows_e2e.py` menemukan
keduanya; di regresi terakhir suite Windows dan WebKit jalan
sungguhan dan lulus. Ini angka pohon di VM, bukan verifikasi paket dan
bukan bukti HP/Wayland/PC Windows sungguhan; suite Windows juga tidak
membuktikan cache gaya sendiri di Windows (server ujinya tidak memakai
`css_gaya`).

## Batasan jujur

- Ini perbaikan biaya CPU halaman; benchmark loopback di atas
  **bukan** kenaikan tingkat produksi: batas 512 sambungan, satu ulir
  setiap sambungan, belum epoll/HTTP2, satu proses, SQLite satu
  penulis, dan semua checklist `PRODUKSI.md` tetap. Backend kecil di
  belakang proxy yang dipercaya, bukan situs publik skala besar.
- Cache setiap proses: proses baru merakit badan gaya sekali lagi,
  dan setiap halaman tetap menyalin dan mengirim CSS-nya. Tidak ada
  cache halaman dinamis, tidak ada stylesheet terpisah, tidak ada
  kepala cache baru.
- Putaran byte-per-byte lain di pustaka (lolos tulisan pengguna,
  aturan CSS, tulisan JS) sekarang tidak menyalin setiap byte lagi,
  tetapi tetap putaran Wojo setiap byte untuk tulisan yang memang
  harus diperiksa; bukan pencarian native semua.
- HP sungguhan, Wayland, PC Windows sungguhan, internet sungguhan,
  dan soak berjam-jam belum. Cache hanya `OnceLock` pustaka standar
  di runtime dasar, tanpa pustaka sistem baru, tetapi itu bukan
  bukti HP atau Windows.
