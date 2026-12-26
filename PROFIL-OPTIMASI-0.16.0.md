# Profil Optimasi Jowo v0.16.0

> **Arsip historis.** Dokumen kerja masa itu; isinya
> catatan perencanaan/pengukuran pada versinya, bukan
> petunjuk untuk Jowo sekarang. Keadaan sekarang ada di
> README.md dan dokumentasi/.

Dokumen ini mencatat profil kecepatan sesudah optimasi
v0.15.0, penyebab lambat yang masih tersisa, optimasi yang
dikerjakan di v0.16.0, dan angkanya. Profil v0.15.0 ada di
[PROFIL-OPTIMASI-0.15.0.md](PROFIL-OPTIMASI-0.15.0.md);
ringkasan rilisnya di
catatan rilis versi itu.

**Peringatan angka:** pengukuran v0.16.0 di bawah diambil
koordinator di VM Linux x86_64 yang sedang terbebani agen
paralel (load tinggi). Waktu dinding terinflasi, jadi angka
absolutnya **tidak bersih** dan tidak boleh dikutip sebagai
kecepatan Jowo di mesin sepi, apalagi di HP/PC Windows.
Yang sah dibaca: perbandingan dalam sesi yang sama, ukuran
binari (tidak tergantung beban), dan arah perubahannya.
Ukur ulang di VM sepi sebelum mengklaim angka rilis final.

## Baseline v0.15.1 (parsial, VM terbebani)

Baseline diukur dengan `bench.py` pada sesi terbebani yang
berbeda (loadavg sekitar 7,5 pada 4 core; kompile halo
terukur sekitar 5x angka bersih v0.15.0), jadi ini baseline
relatif, bukan angka absolut. Kompile kompiler sendiri
tidak diukur pada sesi itu, dan run intinya berhenti di
bagian ukuran (bug skrip, sudah diperbaiki; ukuran diambil
dari jalan `--sizes-only`). Stdout semua program runtime
sama antar backend asli, backend Rust, dan Rust tangan.

| Ukuran | v0.15.1 baseline parsial (median) |
|---|---:|
| Startup `--help` | 10,4 ms |
| Hansip halo | 91,7 ms |
| Hansip editor | 2.392,6 ms |
| Kompile halo | 3.431,1 ms |
| Kompile editor | 35.992,0 ms |
| Jalan `-c`, cache miss | 1.655,1 ms |
| Jalan `-c`, cache hit | 138,8 ms |
| REPL satu baris, cache miss | 3.717,8 ms |
| REPL satu baris, cache hit | 302,7 ms |
| Runtime fib+loop, backend asli | 2.608,3 ms |
| Runtime tulisan, backend asli | 14.318,9 ms |
| Runtime dhaptar, backend asli | 778,4 ms |
| Runtime peta 2.000 kunci, backend asli | 676,0 ms |
| Runtime alokasi, backend asli | 3.828,1 ms |

Temuan paling jelas dari baseline: probe `peta` 200.000
kunci backend asli tidak selesai dalam >28 menit karena
memasukkan/mencari kunci kuadratik, sehingga bench peta
hanya memakai 2.000 kunci. Itu bukan sekadar lambat —
program peta besar praktis tidak selesai.

## Penyebab lambat yang tersisa sesudah v0.15.0

1. **Parse runtime tiap kompile.** v0.15.0 sudah memangkas
   banyak, tetapi `bk_siapke_runtime` masih me-lex dan
   me-parse seluruh runtime inti (153 KB) dan pustaka asli
   yang relevan pada setiap kompile, padahal program kecil
   seperti halo hanya menarik sebagian kecil deklarasinya.
   Profil v0.15.0 mencatat lexer+parser runtime 62% kompile
   halo v0.14.0; sesudah optimasi v0.15.0 porsi itu justru
   makin dominan.
2. **Pemeriksaan jinising berulang.** Jenis data adalah
   tulisan kanonis yang diurai dan dibangun ulang pada
   pemeriksaan yang sama berkali-kali di front-end/Hansip.
3. **Puteran akumulator dijalankan harfiah.** Loop
   `total = total + i` 50 juta kali dan varian
   `total = total + i % K` membayar seluruh puteran,
   padahal hasilnya rumus tertutup.
4. **Pola multi-op mesin belum disederhanakan.** Idiom
   binop backend, compare+branch, identitas konstanta, temp
   mati, dan lompat jejer menghasilkan instruksi berlebih di
   x86_64 dan aarch64; binari lebih besar dan cache
   instruksi menderita.
5. **`peta` kuadratik.** Mencari/memasukkan kunci memindai
   entri linear; pada 200.000 kunci itu >28 menit (probe di
   atas), jauh di belakang backend Rust/Rust tangan pada
   bench peta kecil sekalipun.
6. **Front-end/Hansip program besar.** Hansip editor pada
   baseline terbebani 2,39 detik; lexer/parser/modul/
   jinising/priksa/hansip masih punya pekerjaan berulang
   yang bisa dipangkas tanpa mengubah galat.

## Optimasi yang dikerjakan di v0.16.0

1. **Parse malas runtime/pustaka:** hanya span deklarasi
   yang dipindai; deklarasi yang dibutuhkan baru di-parse.
   Deklarasi rusak tak terpakai tidak menghalangi kompile;
   yang terpakai tetap galat dengan baris sumber gabungan;
   pranyatan tingkat atas bukan deklarasi jatuh ke parse
   penuh lama dan tetap galat jelas.
2. **Memo `jinising`:** pemeriksaan jenis yang sama diingat.
3. **Rumus puteran akumulator** untuk `total += i` dan
   `total += i % K` yang terbukti aman, dengan fallback
   puteran lama untuk bentuk lain dan trap overflow 101
   yang sama, termasuk kosong/negatif/MIN/MAX.
4. **Peephole pola multi-op** di mesin x86_64 dan aarch64
   (mesin Jowo + cermin Rust): idiom binop, akhir
   binop/unary/call, compare+branch, identitas konstanta,
   temp mati, lompat jejer. Semantik, trap, NaN/-0.0, dan
   incref/decref dijaga persis.
5. **Front-end/Hansip lebih cepat** tanpa mengubah urutan
   kategori dan bunyi pesan galat.
6. **Indeks hash `peta`** sebagai pendamping: layout entri
   dan urutan iterasi tetap urut masuk, COW/kesamaan/galat
   kunci tidak ada tetap sama, tetapi masuk/cari tidak lagi
   kuadratik.
7. **Perbaikan double-decref `busak` kunci heap** (bug lama
   yang juga ada di v0.15.1) dan **regresi FFI variadic
   `pecahan32`** sesudah audit membuktikan promosi
   float→double pada sisa variadic sudah benar di backend.
8. **Kunci cache naik** ke `jowo-cache-kompile-5` karena
   hasil binari berubah; entri lama tidak dipakai lagi.

## Hasil pengukuran koordinator (VM terbebani)

| Ukuran | Hasil | Pembanding sesi sama |
|---|---:|---|
| Kompile halo gen2 | 0,296 detik | v0.15.1 2,122 detik; oracle Rust 0,123 detik |
| Hansip editor | 0,600 detik | oracle Rust 0,057 detik |
| Kompile editor | 3,644 detik | — |
| Kompile kompiler sendiri gen2 | 53,1 detik | bootstrap gen2=gen3 byte-identik |
| Runtime fib(32) + loop 50 juta | 0,091 detik | loop akumulator kena rumus |
| Runtime loop `i % 97` + fib | 0,089–0,091 detik | pola `total += i % K` kena rumus |
| Probe `peta` 200.000 kunci | 1,688 detik waktu user | dulu kuadratik, tidak selesai >28 menit |

Ukuran binari x86_64 (tidak tergantung beban mesin):

| Binari | v0.15.1 | v0.16.0 | Selisih |
|---|---:|---:|---:|
| halo | 86.432 bita | 74.144 bita | −14,2% |
| editor | 974.568 bita | 798.440 bita | −18,1% |
| `jowo` gen2 | 8.592.392 bita | 7.421.016 bita | −13,6% |

Cara membaca angka ini dengan jujur:

- Kompile halo sekitar 7,2x lebih cepat dari v0.15.1 pada
  sesi terbebani yang sama, tetapi masih sekitar 2,4x
  oracle Rust pada sesi itu. Hansip editor masih sekitar
  sepuluh kali pengukuran sebelumnya.
- Runtime fib+loop 0,091 detik terutama karena rumus
  puteran menghapus loop akumulatornya; pada pola itu
  hasilnya membaik dari v0.15.0 (0,344 detik bersih),
  tetapi beban umum lain (tulisan, dhaptar, alokasi)
  hasilnya beda-beda.
- `peta` 200.000 kunci dari tidak selesai >28 menit menjadi
  1,688 detik waktu user adalah perbaikan kelas
  kompleksitas, bukan sekadar persen.
- Semua angka waktu di atas dari VM terbebani; angka bersih
  di VM sepi dan angka HP/PC Windows v0.16.0 belum ada.
  Editor v0.15.1 sudah terbukti jalan lancar di HP, tetapi
  itu bukan bukti v0.16.0.

## Yang sengaja belum dikerjakan

Alokasi register umum, inlining deklarasi kecil umum, jenis
simpul/token sebagai angka, kompile inkremental, dan AST
runtime terserialisasi di disk tetap tahap berikutnya karena
risiko format/bootstrap lebih tinggi. Hansip editor dan
kompile halo juga masih di belakang oracle Rust; parse malas
memangkas pekerjaan terbesar kompile program kecil, tetapi
front-end/Hansip program besar masih punya ruang.
