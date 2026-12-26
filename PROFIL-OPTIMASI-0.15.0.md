# Profil Optimasi Jowo v0.15.0

> **Arsip historis.** Dokumen kerja masa itu; isinya
> catatan perencanaan/pengukuran pada versinya, bukan
> petunjuk untuk Jowo sekarang. Keadaan sekarang ada di
> README.md dan dokumentasi/.

Dokumen ini mencatat profil kecepatan kompiler Jowo sebelum optimasi
v0.15.0, penyebab lambat yang terbukti, dan optimasi yang dikerjakan.
Semua angka diukur di VM Linux x86_64 yang sama, median beberapa kali
jalan, waktu dinding (wall) kecuali disebut waktu user. Angka VM bukan
angka HP/PC Windows.

## Baseline v0.14.0 (median, VM bersih)

| Ukuran | v0.14.0 |
|---|---:|
| Startup `--version` | 0,001 detik |
| Hansip `contoh/halo.jowo` | 0,015 detik |
| Hansip editor (`contoh/editor_jowo/utama.jowo`) | 2,09 detik |
| Kompile halo Linux | 2,40 detik |
| Kompile halo target Windows | 4,03 detik |
| `rapikake kompiler/backend.jowo` (348 KB) | 8,51 detik |
| `peling kompiler/backend.jowo` | 4,85 detik |
| Jalan `-c` halo, cache miss | 4,61 detik |
| Jalan `-c` halo, cache hit | 2,19 detik |
| REPL satu masukan, cache miss | 4,56 detik |
| REPL satu masukan, cache hit | 2,21 detik |
| Kompile kompiler sendiri | sekitar 4 menit per generasi |
| Runtime fib(32) + loop 50 juta, backend asli | 0,611 detik |
| Runtime yang sama, backend Rust | 0,344 detik |

## Dekomposisi fase

### Kompile halo 2,40 detik: hampir semua backend runtime

- Hansip halo hanya 0,015 detik: muat modul, registry, type checker,
  dan Hansip program kecil nyaris nol.
- Lexer runtime inti saja (153.422 bita, 36.228 token): 0,83 detik.
- Lexer + parser runtime (17.102 simpul): 1,51 detik, yaitu 62%
  kompile halo. `bk_siapke_runtime` me-lex dan me-parse seluruh
  runtime inti 153 KB/212 deklarasi pada setiap kompile, padahal halo
  hanya menarik 39 tugas runtime. Target Windows menambah runtime
  Windows 72 KB sehingga kompile halo naik ke 4,03 detik.
- Sisa sekitar 0,9 detik: merakit sumber runtime (`sumber_inti`
  menggabung 52 potongan tulisan), penurunan backend, emitter
  ELF/PE, dan I/O. Di dalamnya `backend.kompile` menyalin jero
  (`salinan`) seluruh program dan registry padahal hanya dibaca.

### Cache hit 2,19 detik: SHA-256 atas pustaka yang tidak dipakai

Kunci cache membaca dan meng-SHA-256 murni Jowo semua 13 berkas
`pustaka/*/asli.jowo` (1.591.128 bita) tanpa peduli impor program,
lalu entri hit meng-SHA ulang binari cache. Gerbang halo cuma
0,015 detik, jadi hampir seluruh 2,19 detik adalah hash. REPL satu
masukan membayar pola yang sama: miss sekitar kompile + kunci,
hit sekitar kunci saja.

### Hansip editor 2,09 detik: gerbang program besar

Editor mengimpor gui+sistem+data. Penyebab yang terbukti dari kode:

- Registry `jinising` memakai `peta<tulisan, ...>` backend asli yang
  dicari linear; `indeks_peta` memindai dua kali (`ana_kunci` lalu
  `jupuk`) dengan kunci tulisan yang baru dibangun tiap lookup.
  Membangun registry juga memindai saat memasukkan, jadi kuadratik.
- Jenis data adalah tulisan kanonis yang diurai dan dibangun ulang
  terus (`bageyan`, `substitusi` tanpa jalan pintas, `jenis_tipe` dan
  `isi_tipe` mengurai ulang).
- Empat traversal gerbang (registry + validasi, type checker, Hansip,
  peling bocor) lalu backend traversal kelima; validasi API/FFI
  dikerjakan modul dan jinising dua kali.
- Tabel bawaan literal dibangun ulang setiap panggilan validasi.
- Pemuat modul: baca berkas dua kali, `pecah_baris` berulang, daftar
  pustaka dibangun ulang per impor, pencarian dalan linear.
- Lexer membangun tabel Unicode penuh untuk setiap berkas, termasuk
  berkas ASCII murni yang punya jalur cepat ASCII.

### Rapikake 8,51 detik dan peling 4,85 detik pada 348 KB

Rapikake menjalankan lexer+parser, memindai sumber mentah, memformat,
lalu verifikasi dengan lexer dan pindai kedua plus meratakan semua
tembung/komentar dengan salinan per item: total lexer 2 kali, parser
1 kali, pindai 2 kali. Peling menyalin tulisan jenis simpul berulang
kali per simpul dan menjalankan pindai penuh kedua hanya untuk
komentar TODO/FIXME.

### Runtime program hasil kompile: 0,611 lawan 0,344 detik

- IR tumpukan tanpa alokasi register: `LoadLocal`+`StoreLocal`
  adalah 58% op pada program fib+loop; hampir tiap subekspresi
  ditumpahkan ke slot sementara baru.
- Konstanta selalu `movabs` 10 bita di x86_64 dan 4 instruksi di
  aarch64, padahal sebagian besar muat imm8/imm32.
- Setiap op aritmetika terperiksa menanam blok trap inline sekitar
  81 bita; kode membengkak dan cache instruksi menderita.
- Literal tulisan dialokasi segar setiap evaluasi (perbandingan
  `jenis == "panggil"` sekitar 665 ns); perbandingan tulisan lewat
  deskriptor generik. Ini juga memperlambat kompiler sendiri, yang
  penuh perbandingan jenis simpul.
- `tambah` dhaptar membayar dua panggilan `unik` plus
  `dhaptar_tambah` per elemen; emitter menyusun bita dengan
  aritmetika modulo/pembagian dan dhaptar literal per potongan.
- Setiap fungsi di-emit 4 kali (ukur + nyata, penulis ELF/PE dua
  kali lagi).

## Optimasi yang dikerjakan di v0.15.0

Hasil akhir dan angka sesudah ada di catatan rilis versi itu.
Kelompok perubahan:

1. Backend/runtime: cache literal tulisan di jembar global,
   perbandingan tulisan cepat, salin per-kata, jalur ASCII
   `potong_tulisan`, inline operasi bit ekstensi ke IR, hapus salinan
   jero program/registry, indeks modul dan memo tugas/rodata/
   deskriptor, `bk_heap` cek awalan.
2. Mesin: konstanta imm8/imm32 dan movz tunggal, trap overflow
   dingin bersama per fungsi, peephole simpan/muat lokal, penulis
   bita tanpa alokasi dhaptar literal dan tanpa modulo per bita.
3. Pipeline: kunci cache hanya pustaka yang relevan, indeks hash
   registry, jalan pintas substitusi jenis, tabel Unicode lexer
   malas, tabel bawaan statis, peling/rapikake tanpa pindai dan
   salinan berlebih, gabung sumber REPL berpasangan.

Yang sengaja belum dikerjakan: AST runtime terserialisasi atau cache
AST runtime di disk (62% kompile halo), alokasi register umum,
inlining deklarasi kecil umum, hash untuk `peta` bahasa, jenis
simpul/token sebagai angka, dan kompile inkremental. Itu tahap
berikutnya karena risiko format/bootstrap lebih tinggi.
