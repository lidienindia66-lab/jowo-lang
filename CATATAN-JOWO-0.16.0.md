# Catatan Jowo v0.16.0 — optimasi menyeluruh

Jowo v0.16.0 adalah rilis optimasi di atas v0.15.1: kompiler
lebih cepat, program hasil kompile lebih cepat pada pola yang
dioptimasi, dan binari lebih ramping. Sintaks, kata kunci,
berkas `.jowo`, API pustaka, diagnostik Hansip (pesan Bosok,
urutan galat, kode keluar), dan mode kompatibilitas
`--backend=rust` tidak berubah. Rincian penyebab lambat dan
angka pengukuran ada di
[PROFIL-OPTIMASI-0.16.0.md](PROFIL-OPTIMASI-0.16.0.md).

v0.15.1 tetap rilis yang benar untuk patch editor aarch64
(epilog trampolin callback varian; editor v0.15.1 sudah
terbukti terbuka dan jalan lancar di Ubuntu HP pengguna).
v0.16.0 tidak memperbaiki bug editor itu — bug itu sudah
beres di v0.15.1 — melainkan meneruskan optimasi v0.15.0 ke
runtime, mesin, front-end/Hansip, dan `peta`. Paket/skrip
v0.15.1 jangan dipakai untuk v0.16.0 (binari dan `pustaka/`
wajib satu versi), dan editor v0.15.0 aarch64 tetap jangan
dipakai lagi. Sejak v0.15.1 hex editor tidak disertakan
dalam paket pengguna; itu tetap berlaku di v0.16.0: cukup
IDE Jowo berikon desktop dan `jowo` sebagai inti, plus
pendamping `jowo-ngarep`/`jowo-rust`.

## Yang dioptimasi

1. **Parse malas runtime/pustaka.** Backend asli tidak lagi
   me-lex dan me-parse seluruh runtime inti dan pustaka
   `asli*.jowo` pada setiap kompile. Yang dipindai hanya span
   deklarasinya; deklarasi yang benar-benar dibutuhkan baru
   di-parse. Deklarasi rusak yang tidak dipakai di pustaka
   asli tidak lagi menghalangi kompile, sedangkan deklarasi
   rusak yang dipakai tetap galat njero runtime dengan nomor
   baris sumber gabungan, dan pranyatan tingkat atas yang
   bukan deklarasi/`wangun`/`pamilih` jatuh ke jalur parse
   penuh lama dan tetap galat jelas. Ini menyerang sisa
   terbesar kompile halo sesudah v0.15.0 (parse runtime
   153 KB tiap kompile).
2. **Memo `jinising`.** Hasil pemeriksaan jenis yang sama
   diingat, bukan diurai dan dibangun ulang terus; pesan
   galat jinising tetap persis.
3. **Rumus puteran akumulator.** Puteran berbentuk
   `total = total + i` dan `total = total + i % K` yang
   terbukti aman diganti rumus tertutup, bukan dijalankan
   satu per satu. Bentuk yang tidak terbukti aman memakai
   puteran lama (fallback), dan overflow tetap trap berkode
   101 seperti puteran lama, termasuk kasus kosong, negatif,
   dan batas MIN/MAX. Hasilnya persis puteran lama; yang
   berubah hanya waktunya pada pola itu.
4. **Peephole pola multi-op mesin x86_64 dan aarch64.**
   Pola idiom binop backend, `src` binop/unary/call dengan
   akhir, compare+branch, identitas konstanta, temp mati,
   dan lompat jejer disederhanakan di mesin Jowo dan cermin
   Rust-nya. Semantik dijaga persis: hasil hitungan, trap
   terperiksa (keluar 101), NaN/-0.0 pecahan, dan
   incref/decref tidak berubah. Binari jadi lebih ramping
   (lihat angka ukuran di bawah).
5. **Front-end/Hansip lebih cepat.** Lexer/parser/modul/
   jinising/priksa/hansip dipercepat tanpa mengubah urutan
   dan bunyi galat: urutan kategori galat nested, pesan
   Bosok, penolakan UTF-8 rusak, dan komentar sesudah
   tulisan berisi `#` tetap seperti sebelumnya.
6. **Indeks hash `peta`.** `peta` backend asli tidak lagi
   kuadratik untuk memasukkan/mencari kunci: ada indeks hash
   pendamping, sedangkan layout entri dan urutan iterasi/
   `kunci_kabeh`/tampilan tetap urut masuk seperti lama,
   termasuk menimpa kunci lama (posisi tetap), menghapus di
   tengah, dan memasukkan lagi kunci yang dihapus (pindah
   ke belakang). COW/salinan, kesamaan peta tanpa peduli
   urutan masuk, dan galat kunci tidak ada tetap sama.
7. **Kunci cache naik versi.** Karena hasil binari berubah,
   label kunci cache kompile naik ke `jowo-cache-kompile-5`
   (identitas backend `asli-x86_64-v3`/`asli-aarch64-v3`);
   entri cache jaman v0.15.0/v0.15.1 tidak dipakai lagi dan
   akan dikompile ulang sekali. Verifikasi cap SHA-256
   binari cache tetap dilakukan.

## Bug yang diperbaiki

- **Double-decref `busak` kunci heap.** Menghapus kunci
  heap (misalnya tulisan) dari `peta` men-decref kunci
  argumen dua kali — runtime `peta_busak` sudah men-decref,
  backend men-decref lagi. Bug lama ini juga ada di
  v0.15.1. Sekarang `busak` kunci tulisan berulang dan
  lewat COW aman; regresinya ada di
  `uji/optimasi_kompiler_e2e.py`.
- **FFI variadic `pecahan32` diaudit dan terbukti benar.**
  Audit v0.15.1 mencurigai argumen sisa variadic
  `pecahan32` tidak dipromosikan float→double. Pemeriksaan
  v0.16.0 membuktikan backend sudah mempromosikannya sesuai
  C ABI (parameter tetap `pecahan32` tidak dipromosikan,
  sisa variadic dipromosikan), jadi tidak ada perubahan
  perilaku; regresi permanennya ditambahkan di
  `uji/optimasi_mesin_e2e.py` supaya tidak mundur diam-diam.

## Angka VM (terbebani, jangan dibaca sebagai absolut)

Angka berikut diukur koordinator di VM Linux x86_64 yang
sedang terbebani agen paralel (load tinggi), jadi waktu
dindingnya terinflasi dan **bukan** angka bersih, bukan
angka HP/PC Windows. Yang bisa dipercaya adalah perbandingan
dalam sesi yang sama dan ukuran binari:

| Ukuran | v0.15.1 | v0.16.0 | Catatan |
|---|---:|---:|---|
| Kompile halo (gen2) | 2,122 detik | 0,296 detik | sesi sama, VM terbebani; oracle Rust sesi sama 0,123 detik |
| Hansip editor | — | 0,600 detik | oracle Rust sesi sama 0,057 detik |
| Kompile editor | — | 3,644 detik | VM terbebani |
| Kompile kompiler sendiri (gen2) | — | 53,1 detik | bootstrap gen2=gen3 byte-identik |
| Runtime fib(32) + loop 50 juta | — | 0,091 detik | loop akumulator kena rumus puteran |
| Runtime loop `i % 97` + fib | — | 0,089–0,091 detik | pola `total += i % K` kena rumus |
| Ukuran halo x86_64 | 86.432 bita | 74.144 bita | −14,2% |
| Ukuran editor x86_64 | 974.568 bita | 798.440 bita | −18,1% |
| Ukuran `jowo` gen2 x86_64 | 8.592.392 bita | 7.421.016 bita | −13,6% |

Baseline parsial v0.15.1 di VM terbebani (bench.py, sesi
berbeda) dan probe `peta` 200.000 kunci yang dulu kuadratik
(tidak selesai >28 menit) melawan 1,688 detik waktu user
sekarang dicatat di
[PROFIL-OPTIMASI-0.16.0.md](PROFIL-OPTIMASI-0.16.0.md).

Jujur soal Rust: rilis ini **tidak** mengklaim sebanding
Rust secara mutlak. Kompile halo masih sekitar 2,4x oracle
Rust pada sesi yang sama, dan Hansip editor masih jauh di
belakang oracle. Runtime loop akumulator sebanding/lebih
cepat dari backend Rust pada sesi lama karena rumusnya
menghapus puterannya, bukan karena kode umum Jowo sudah
secepat Rust; beban lain hasilnya beda-beda.

## Suite uji baru

Empat suite permanen terdaftar di `uji/kabeh.py`:

- `uji/optimasi_kompiler_e2e.py` — parse malas
  runtime/pustaka, determinisme byte-identik, target
  Linux x86_64/aarch64 dan Windows, program pustaka tetap
  kekompile, galat runtime tetap jelas, `busak` kunci heap
  tidak double-decref, rumus puteran akumulator persis
  puteran lama termasuk trap 101.
- `uji/optimasi_mesin_e2e.py` — peephole pola multi-op
  x86_64+aarch64 (aarch64 lewat qemu, Windows lewat Wine
  bila ada; tidak ada = LEWATI berlabel), trap, NaN/-0.0,
  incref/decref, FFI variadic `pecahan32`, determinisme,
  ukuran halo tidak membengkak dari v0.15.1.
- `uji/optimasi_ngarep_e2e.py` — front-end/Hansip: urutan
  dan bunyi galat tetap persis, Hansip halo dan editor
  berhasil; waktu median dicetak untuk dipantau, bukan
  gerbang kaku karena VM terbebani.
- `uji/optimasi_peta_e2e.py` — indeks hash `peta`: urutan/
  layout tetap, COW/alias, kesamaan tanpa urutan, semua
  jinising kunci melewati ambang tumbuh indeks, hapus
  massal, skala 50.000 kunci tulisan selesai cepat,
  determinisme, target aarch64/Windows tetap kekompile.

## Batas bukti

Bukti v0.16.0 baru di VM Linux x86_64 (termasuk qemu-aarch64
dan Wine untuk target lain, bootstrap gen2=gen3
byte-identik). HP ARM64 dan PC Windows untuk
v0.16.0 **belum terbukti**; yang sudah terbukti di HP adalah
editor v0.15.1 jalan lancar di Ubuntu HP pengguna. Skrip
`pasang-jowo-0.16.0.sh` dan `uji-jowo-0.16.0.sh` hanya
untuk paket v0.16.0 dan gagal bila yang terpasang masih
0.15.1; zip uji Windows v0.16.0 membuktikan versi itu di
Windows sesudah dijalankan di sana, bukan sebelumnya.
