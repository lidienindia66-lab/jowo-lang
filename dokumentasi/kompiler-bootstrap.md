# 21 — Kompiler Jowo dan Bootstrap: Tahap 4D CLI/Alat Ditulis Jowo

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


## Tujuan

Setelah bab ini kamu paham apa yang sudah pindah ke Jowo pada
v0.11.0 Tahap 4A, v0.12.0 Tahap 4B, v0.13.0 Tahap 4C, dan
v0.14.0 Tahap 4D, cara memakai binari utama `jowo` dan
pendamping `jowo-ngarep`, cara membangunnya sendiri dari
source, bukti bootstrap titik tetapnya, dan peta Tahap 4A–4D.
Ini juga bab yang mencegah klaim berlebihan: jalur utama kini
ditulis dan dibangun Jowo tanpa rustc, dan sejak v0.34.0 mode
Rust dihapus dari paket/source (flag lama galat migrasi);
bootstrap platform lain tetap belum terbukti sampai ada
laporan uji nyata.

## Konsep: front-end, pemeriksa, backend, dan bootstrap

Kompiler bisa dibayangkan sebagai lapis-lapis kerja:

1. **Front-end** membaca program: lexer memecah teks menjadi
   token, parser menyusun token menjadi pohon sintaks (AST), dan
   pemuat modul mengikuti `nganggo` ke berkas lain. Galat sintaks
   dan modul dilaporkan di lapis ini dengan pesan Bosok.
2. **Pemeriksa** memastikan program masuk akal: resolver
   nama/impor, type checker (jinising/tipe), dan Hansip
   ownership/pinjam (memori). Penolakannya juga Bosok, dengan
   kategori, lokasi, cuplikan, sebab (`Sebabe:`), dan cara
   memperbaiki (`Ndandani:`).
3. **Backend** menulis binari — backend asli (ELF/PE ditulis
   sendiri). (Riwayat: dulu ada backend Rust lewat `rustc`.)
4. **Bootstrap** adalah bukti kompiler bisa mengompile dirinya
   sendiri: kompiler hasil bangun tahap pertama (stage1)
   mengompile source kompiler yang sama menjadi stage2, stage2
   mengompile source yang sama menjadi stage3, dan gerbangnya
   stage2 dan stage3 **identik setiap byte**.

Keadaan v0.14.0 Tahap 4D: semua lapis — front-end, pemeriksa,
backend asli, dan CLI/alat — sudah ditulis Jowo, binari utama
`jowo` dibangun kompiler Jowo dengan backend asli sebagai
bawaan, dan bootstrap titik tetap gen2=gen3 terbukti di VM
Linux x86_64.

| Bagian kompiler | Ditulis dalam | Status |
|---|---|---|
| Lexer, parser, pemuat modul, diagnostik/Bosok, registry `njero`, validasi FFI | Jowo (`kompiler/*.jowo`) | Selesai Tahap 4A (v0.11.0) |
| Resolver nama/impor + registry/validasi, type checker, Hansip ownership/pinjam + peling bocor | Jowo (`kompiler/jinising.jowo`, `priksa.jowo`, `hansip.jowo`) | Selesai Tahap 4B (v0.12.0) |
| Backend asli ELF/PE | Jowo (`kompiler/backend.jowo`, `mesin.jowo`, `ir.jowo`, `runtime.jowo`) | Selesai Tahap 4C (v0.13.0) |
| Codegen Rust lama | Rust (dulu pendamping `jowo-rust`) | Riwayat ≤v0.33.0; dihapus v0.34.0, hanya arsip oracle terpisah |
| CLI, REPL, proyek, `rapikake`, `peling`, ikon, editor, alat | Jowo (`kompiler/cli.jowo`, `cli_dhasar.jowo`, `repl.jowo`, `rapikake.jowo`, `peling.jowo`, `ikon.jowo`, `proyek.jowo`) | Selesai Tahap 4D (v0.14.0) |
| Bootstrap gen2=gen3 identik | Jowo (`jowo kompile kompiler/utama.jowo`) | Terbukti VM Linux x86_64; aarch64/Windows/HP belum |

Jadi kalimat yang benar sejak v0.34.0: "kompiler utama
`jowo` ditulis dan dibangun Jowo; backend asli satu-satunya
backend tanpa rustc; paket/source tanpa `jowo-rust`, Cargo,
atau `.rs`". Bootstrap aarch64/Windows/HP tetap belum
terbukti sampai ada laporan uji nyata.

## Isi source kompiler Jowo

| Berkas | Isi | Baris |
|---|---|---:|
| `kompiler/ast.jowo` | Struktur pohon sintaks (AST) | 146 |
| `kompiler/diagnostik.jowo` | Diagnostik dan pesan Bosok | 325 |
| `kompiler/lexer.jowo` | Pemecah token: indentasi, identifier Unicode tabel rentang rustc, literal dan batasnya | 406 |
| `kompiler/modul.jowo` | Pemuat modul: impor kutip/nama baku/lokal/`JOWO_DALAN`/extension `njero`, siklus, alias, isi modul, batas 128/4.096/8 MiB/32 MiB, UTF-8; registry API `njero` | 1.272 |
| `kompiler/parser.jowo` | Pengurai seluruh sintaks: `wangun`/`pamilih`/`cocogake`, generik, `watak`/`nglakoni`, `cekelan`, pola `asil`/`mbokmenawa`, `njero`/FFI | 1.911 |
| `kompiler/unicode.jowo` | Tabel rentang Unicode identifier | 185 |
| `kompiler/jinising.jowo` | Resolver nama/impor + registry/validasi (Tahap 4B) | 4.171 |
| `kompiler/priksa.jowo` | Type checker / pemeriksa jinising (Tahap 4B) | 4.391 |
| `kompiler/hansip.jowo` | Hansip ownership/pinjam + peling bocor (Tahap 4B) | 4.358 |
| `kompiler/ir.jowo` | IR tumpukan bersama backend dan emitter (Tahap 4C) | 91 |
| `kompiler/backend.jowo` | Penurunan AST+jinising ke IR: panggilan internal/C/FFI/callback, refcount/COW, trap, generik monomorf, modul, builtin/runtime, extension + pustaka Tahap 3 (Tahap 4C) | 7.536 |
| `kompiler/mesin.jowo` | Emitter x86_64/aarch64 + penulis ELF64/PE32+ (Tahap 4C) | 2.186 |
| `kompiler/runtime.jowo` | String runtime inti + overlay Windows (Tahap 4C) | 94 |
| `kompiler/cli.jowo` | Urai argumen CLI utama + delegasi Rust eksplisit (Tahap 4D) | 994 |
| `kompiler/cli_dhasar.jowo` | Modul bersama CLI/REPL: gerbang, cache, SHA-256, kompile-ke-berkas, kompatibilitas `priksa`/`kompile` (Tahap 4D) | 993 |
| `kompiler/repl.jowo` | REPL sesi (Tahap 4D) | 832 |
| `kompiler/rapikake.jowo` | Formatter `rapikake` (Tahap 4D) | 986 |
| `kompiler/peling.jowo` | Linter `peling` J001–J010 (Tahap 4D) | 1.185 |
| `kompiler/ikon.jowo` | Validasi PNG + launcher `.desktop` + ikon PE (Tahap 4D) | 701 |
| `kompiler/proyek.jowo` | `jowo.proyek` + `anyar` + daftar uji (Tahap 4D) | 542 |
| `kompiler/ngarep.jowo` | Titik masuk binari `jowo-ngarep` (Tahap 4D) | 17 |
| `kompiler/utama.jowo` | Penyalur tipis binari utama `jowo` | 25 |
| **Total** | **22 berkas** (baru Tahap 4D: 6.250 baris) | **33.347** |

Cakupan pemeriksa Tahap 4B: scope/modul/alias/terusan,
upomo/`wangun`/`pamilih`/`cara`/`watak`/`nglakoni`,
generik/trait/batas/jinising gandheng/dinamis,
`asil`/`mbokmenawa`/`?`, `cekelan`, `dhaptar`/`peta`/
`gandhengan`, literal/operator tanpa promosi liar,
panggilan/argumen/callback, akses/indeks, pola `cocogake`
tuntas, `ngenteni`/`bebarengan`, `njero`/FFI/registry
extension, builtin/pustaka, pinjam `&`/`&owah`/deref/reborrow/
two-phase, pindah/salinan/perangan, NLL, konflik pinjam, pakai
sesudah pindah, mutasi saat dipinjam, return pinjam lokal, dan
peling bocor `nalika bener`.

## Cara memakai `jowo-ngarep`

`jowo-ngarep` memeriksa dan mengurai (`priksa`, pemeriksaan
penuh setara `jowo hansip` sejak v0.12.0), dan sejak v0.13.0
juga mengompile (`kompile`) menjadi binari ELF/PE sendiri tanpa
rustc/cc/as/ld. Bentuk perintahnya:

```bash
jowo-ngarep priksa <berkas.jowo> [--ringkes|--ast|--token] [--siji-berkas] [--sintaks]
jowo-ngarep kompile <berkas.jowo> [-o <metu>] [--target <target>] [--ikon <ikon.png>]
jowo-ngarep --help
jowo-ngarep --version
```

Satu per satu:

### `jowo-ngarep --version`

Menampilkan versi. Keluarannya:

```text
jowo-ngarep 0.14.0 — kompiler Jowo ditulis Jowo: front-end + Hansip/typeck + backend ELF/PE + CLI/alat (Tahap 4D)
```

Kode keluar 0.

### `jowo-ngarep --help`

Menampilkan bantuan bawaan: bentuk perintah, arti tiap flag, dan
kode keluar. Kode keluar 0.

### `jowo-ngarep priksa <berkas.jowo>`

Kapan dipakai: memastikan program beserta semua modul yang
diimpornya diterima pemeriksa Jowo — sintaks, modul, nama,
jinising, dan memori — setara `jowo hansip` Rust, lalu melihat
ringkasan AST deterministiknya. Ini bentuk bawaan; sama dengan
menambahkan `--ringkes`.

```bash
./jowo-ngarep priksa uji/fixtures/contoh-lama/halo.jowo
./jowo-ngarep priksa --ringkes uji/fixtures/contoh-lama/halo.jowo
```

Kode keluar 0 bila kasil. Bila kode ditolak, pesan Bosok tampil
dengan kategori, lokasi, cuplikan, `Sebabe:`, dan `Ndandani:`,
dan kode keluar 1. Bila berkas tidak ketemu atau argumen salah,
itu galat lingkungan/argumen dengan kode keluar 2 — tidak
dibosokkan. Dua mode keluaran sekaligus (misalnya
`--ringkes --ast`) juga galat argumen kode keluar 2.

### `jowo-ngarep priksa --ast <berkas.jowo>`

Menampilkan pohon AST program dan modul-modulnya, untuk belajar
bagaimana parser membaca kodemu atau menelusuri perbedaan
dengan kompiler utama. Pemeriksaan penuh tetap berjalan.

```bash
./jowo-ngarep priksa --ast uji/fixtures/contoh-lama/halo.jowo
```

### `jowo-ngarep priksa --token <berkas.jowo>`

Menampilkan daftar token hasil lexer, untuk memeriksa bagaimana
indentasi, literal, dan identifier kamu dipecah. Pemeriksaan
penuh tetap berjalan.

```bash
./jowo-ngarep priksa --token uji/fixtures/contoh-lama/halo.jowo
```

### `jowo-ngarep priksa --sintaks <berkas.jowo>`

Baru di v0.12.0: hanya memeriksa front-end (lexer/parser/
modul) tanpa nama/jinising/memori — perilaku `priksa` v0.11.0.
Kapan dipakai: mengisolasi galat sintaks/modul dari galat
semantik, atau melihat ringkasan/AST/token program yang memang
belum lulus Hansip.

```bash
./jowo-ngarep priksa --sintaks uji/fixtures/contoh-lama/galat-dua-mut.jowo
```

### `jowo-ngarep priksa --siji-berkas <berkas.jowo>`

Hanya lex+parse satu berkas, tanpa mengikuti impor modul dan
tanpa pemeriksaan semantik: fragmen sintaks saja. Kapan
dipakai: memeriksa sintaks berkas pustaka yang memang tidak
berdiri sebagai program utuh.

```bash
./jowo-ngarep priksa --siji-berkas pustaka/gui/utama.jowo
```

### Contoh galat jinising dan memori

Galat jinising — sintaksnya sah, tipenya salah:

```jowo
iki x: utuh = "halo"
```

`jowo-ngarep priksa` menolaknya dengan Bosok kategori jinising
(kode keluar 1), sama seperti `jowo hansip`;
`jowo-ngarep priksa --sintaks` menerimanya. Galat memori contoh
`uji/fixtures/contoh-lama/galat-dua-mut.jowo` (dua pinjaman `&owah` bebarengan)
ditolak `priksa` bawaan dengan Bosok kategori memori dan
diterima `--sintaks`. Di v0.11.0 kedua contoh itu diterima
`priksa` karena gerbangnya belum pindah; enam beda tahap itu
kini tertutup — kategori jeneng/jinising/memori wajib sama
oracle `jowo hansip`.

### Kode keluar

| Kode | Arti |
|---:|---|
| 0 | Kasil: perintah berhasil, program lulus pemeriksaan |
| 1 | Kode ditolak Bosok (sintaks/modul/nama/jinising/memori tidak sah) |
| 2 | Galat lingkungan atau argumen (berkas hilang, flag tidak dikenal, berkas kebanyakan, mode weton dobel) |

Penting: lulus `priksa` bawaan berarti diterima pemeriksa Jowo
setara `jowo hansip`. Itu tetap bukan jaminan semua
fitur/target didukung backend asli (bab 15) — gerbang
fitur/target berlaku saat mengompile.

### `jowo-ngarep kompile <berkas.jowo> [-o <metu>] [--target <target>] [--ikon <ikon.png>]`

Kapan dipakai: mengompile program menjadi binari dengan seluruh
kompiler Jowo — front-end + resolver/typeck + Hansip, lalu
backend asli Jowo menulis ELF/PE sendiri tanpa rustc, compiler
C, assembler, atau linker eksternal. Sama dengan `jowo --backend=asli`; fitur/target yang belum
didukung ditolak jelas, tanpa binari setengah jadi.

```bash
./jowo-ngarep kompile uji/fixtures/contoh-lama/halo.jowo -o halo
./halo
./jowo-ngarep kompile uji/fixtures/contoh-lama/halo.jowo -o halo-arm --target linux-aarch64
./jowo-ngarep kompile uji/fixtures/contoh-lama/halo.jowo -o halo.exe --target windows-x86_64
./jowo-ngarep kompile uji/fixtures/contoh-lama/gui_jowo/utama.jowo -o gui_jowo.exe --target windows-x86_64 --ikon ikon.png
```

Satu per satu:

- `<berkas.jowo>` program yang dikompile beserta modul yang
  diimpornya; folder `pustaka/` satu versi wajib bisa ditemukan
  (di samping binari atau lewat `JOWO_PUSTAKA`).
- `-o <metu>` nama binari keluaran. Tanpa `-o`, nama berkas
  tanpa `.jowo` dipakai, ditambah `.exe` untuk target Windows.
- `--target linux-x86_64` (bawaan), `linux-aarch64`, atau
  `windows-x86_64` (alias `x86_64`, `linux`, `aarch64`, `arm64`,
  `windows`, `pe`). Target lain ditolak kode keluar 2.
- `--ikon <ikon.png>` menanam PNG sebagai resource ikon PE
  Windows; ukuran dibaca dari IHDR PNG.
- Kode keluar: 0 kasil dan binari tertulis; 1 kode ditolak
  Bosok (tidak ada binari); 2 galat lingkungan/argumen/target
  atau fitur backend yang belum setara (tidak ada binari
  setengah jadi).
- Debug backend ter-gate env, mati secara bawaan:
  `JOWO_DEBUG_IR=1`, `JOWO_DEBUG_TUGAS=1`, `JOWO_DEBUG_EXPR=1`,
  `JOWO_DEBUG_VAR=1`, `JOWO_DEBUG_RUNTIME=1`, dan
  `JOWO_DEBUG_ALAMAT=1` mencetak rincian IR/tugas/ekspresi/
  variabel/runtime/alamat fungsi ke stderr. Backend Rust punya
  pasangan `JOWO_DEBUG_IR`/`JOWO_DEBUG_ALAMAT` untuk
  membandingkan IR kedua backend.

Bootstrap titik tetapnya bisa dicoba sendiri dari akar source
(butuh beberapa menit di VM; kompiler Jowo memang lambat):

```bash
# generasi 1: hasil backend asli Rust
jowo --backend=asli -o jowo-ngarep-gen1 kompiler/utama.jowo
# generasi 2: generasi 1 mengompile source kompiler Jowo
./jowo-ngarep-gen1 kompile kompiler/utama.jowo -o jowo-ngarep-gen2
# generasi 3: generasi 2 mengompile source yang sama
./jowo-ngarep-gen2 kompile kompiler/utama.jowo -o jowo-ngarep-gen3
cmp jowo-ngarep-gen2 jowo-ngarep-gen3 && echo "gen2 = gen3 identik"
```

Di VM Linux x86_64 rilis ini, `cmp` itu lulus: generasi 2 dan 3
byte-identik (7.397.600 bita). Itu bukti titik tetap bootstrap
untuk `jowo-ngarep`, bukan bukti HP/PC Windows dan bukan lepas
Rust total.

## Cara membangun `jowo-ngarep` dari source

`jowo` dan `jowo-ngarep` ikut paket rilis v0.14.0, dan juga
bisa dibangun sendiri dari source memakai kompiler yang sudah
ada. Prasyarat: source Jowo utuh (folder `kompiler/` dan
`pustaka/` ada), dan binari `jowo` bersama folder `pustaka/`
satu versi di sampingnya. `rustc` tidak dibutuhkan karena
backend asli bawaan yang dipakai. Paket/skrip v0.13.0 jangan
dipakai untuk v0.14.0.

Dari akar source:

```bash
jowo -o jowo-ngarep kompiler/ngarep.jowo
jowo -o jowo-anyar kompiler/utama.jowo
./jowo-ngarep --version
./jowo-ngarep priksa uji/fixtures/contoh-lama/halo.jowo
./jowo-ngarep kompile uji/fixtures/contoh-lama/halo.jowo -o halo
./halo
```

Penjelasan baris pertama: backend asli adalah bawaan sejak
v0.14.0, `-o jowo-ngarep` memberi nama binari hasilnya, dan
`kompiler/ngarep.jowo` adalah titik masuk pendamping (ia
mengimpor berkas `kompiler/` lain di sampingnya); baris kedua
membangun binari utama `jowo` dari `kompiler/utama.jowo`.

Varian target mengikuti pola `--target` backend asli yang sudah
ada (bab 15):

```bash
# Linux ARM64 (aarch64), misalnya untuk HP
jowo --target aarch64-unknown-linux-gnu -o jowo-ngarep kompiler/ngarep.jowo

# Windows x86_64, hasilnya jowo-ngarep.exe
jowo --target x86_64-pc-windows-gnu -o jowo-ngarep kompiler/ngarep.jowo
```

Di host Windows, backend asli tanpa `--target` memilih
PE `.exe`, jadi dari folder source:

```powershell
.\jowo.exe -o jowo-ngarep kompiler\ngarep.jowo
.\jowo-ngarep.exe --version
.\jowo-ngarep.exe priksa contoh\halo.jowo
.\jowo-ngarep.exe kompile contoh\halo.jowo -o halo.exe
.\halo.exe
```

Jujur soal bukti: suite Tahap 4D `uji/tahap4d_e2e.py` di VM
menguji CLI utama Jowo (jalan/`-c`/stdin/REPL/proyek/Hansip/
rapikake/peling/ikon/target/cache/delegasi `jowo-rust`),
diferensial melawan oracle Rust, PATH jebakan toolchain
bersih, dan bootstrap gen2=gen3 byte-identik. Suite Tahap 4C
sebelumnya 50/50, 4B 771/771, 4A 453/453. Belum terbukti
dijalankan di HP ARM64 dan PC Windows sungguhan
untuk v0.14.0.

Angka ukur VM saat itu apa adanya: kompile halo sekitar 2
detik, ukuran binari halo 106.720 bita, kompile kompiler
sendiri 295,48 detik (gen1→gen2) dan 215,80 detik
(gen2→gen3, VM berbagi beban), `priksa` kompiler sendiri
median 56,5 detik. Tahap 4C mengejar kebenaran dan
bootstrap dulu; optimasi menyusul, bukan sebaliknya.

## Peta Tahap 4A–4D menuju bootstrap identik

| Tahap | Yang pindah ke Jowo | Gerbangnya |
|---|---|---|
| 4A (v0.11.0, selesai) | Front-end: lexer, parser, pemuat modul, diagnostik/Bosok, registry `njero`, validasi FFI → `jowo-ngarep` | Front-end Jowo mengurai program nyata (halo, editor, impor `gui`, berkas pustaka terbesar) |
| 4B (v0.12.0, selesai) | Resolver nama/impor + registry/validasi, type checker, Hansip ownership/pinjam + peling bocor | Penerimaan/penolakan dan kategori jeneng/jinising/memori sama dengan Hansip Rust pada korpus diferensial 771/771 |
| 4C (v0.13.0, selesai) | Backend asli ELF/PE: penurunan IR, emitter x86_64/aarch64, penulis ELF64/PE32+, runtime, FFI/callback | Diferensial perilaku lawan backend asli Rust + bootstrap gen2=gen3 byte-identik (VM Linux x86_64) |
| 4D (v0.14.0, selesai) | CLI/REPL/proyek/`rapikake`/`peling`/ikon/editor/alat; backend asli jadi bawaan; codegen Rust tidak diporting, jadi mode kompatibilitas `jowo-rust` | Diferensial CLI lawan oracle Rust + bootstrap gen2=gen3 byte-identik (VM Linux x86_64) |

Sisa Rust sesudah 4D saat itu persis mode kompatibilitas
`--backend=rust` lewat `jowo-rust`. Di v0.34.0 sisa itu
dihapus: flag lama galat migrasi, source tanpa `.rs`, dan
arsip oracle Rust lama terpisah di luar paket.

Bootstrap titik tetap yang sudah terbukti berjalan begini:

```text
gen1 = backend asli Rust mengompile source kompiler Jowo (4A–4D)
gen2 = gen1 mengompile source kompiler Jowo yang sama
gen3 = gen2 mengompile source kompiler Jowo yang sama
gerbang: gen2 dan gen3 identik setiap byte (terbukti VM Linux x86_64)
```

Sejak v0.34.0 source Rust tidak ikut pohon rilis lagi;
yang tersisa hanya arsip oracle terpisah untuk
riwayat/diferensial, bukan prasyarat. Peta lengkap beserta
gerbang tiap tahap ada di
[RENCANA-LEPAS-RUST.md](../RENCANA-LEPAS-RUST.md); catatan rilis
tahap ini di
[CATATAN-JOWO-0.14.0.md](../CATATAN-JOWO-0.14.0.md), riwayat
Tahap 4C di
[CATATAN-JOWO-0.13.0.md](../CATATAN-JOWO-0.13.0.md).

## Latihan kecil

1. Bangun `jowo-ngarep` dari source, lalu jalankan
   `./jowo-ngarep priksa uji/fixtures/contoh-lama/halo.jowo` dan bandingkan dengan
   `./jowo-ngarep priksa --token uji/fixtures/contoh-lama/halo.jowo`.
2. Buat berkas yang sintaksnya sah tetapi tipenya salah,
   misalnya `iki x: utuh = "halo"`: `priksa` bawaan menolaknya
   dengan Bosok jinising, `priksa --sintaks` menerimanya, dan
   `jowo hansip` menolaknya sama seperti `priksa` bawaan —
   itulah beda front-end saja dan pemeriksaan penuh. Ulangi
   dengan `uji/fixtures/contoh-lama/galat-dua-mut.jowo` untuk galat memori.
3. Jalankan `./jowo-ngarep priksa ide-jowo/inti.jowo`
   dan catat berapa lama di mesinmu; bandingkan dengan
   `jowo hansip` berkas yang sama.
4. Kompile halo untuk tiga target
   (`./jowo-ngarep kompile uji/fixtures/contoh-lama/halo.jowo -o halo`,
   `--target linux-aarch64`, `--target windows-x86_64`) dan
   periksa jenis berkasnya dengan `file halo halo.exe`.

## Kesalahan umum

- **Menganggap `jowo-ngarep` pengganti penuh `jowo`.** Ia
  memeriksa dan mengompile backend asli; CLI utama/
  REPL/proyek/editor adalah binari `jowo` (juga ditulis Jowo
  sejak v0.14.0).
- **Menganggap `priksa` masih front-end saja.** Sejak v0.12.0
  bawaan adalah pemeriksaan penuh setara `jowo hansip`;
  front-end saja kini harus diminta eksplisit dengan
  `--sintaks`, dan fragmen satu berkas dengan `--siji-berkas`.
- **Menganggap bootstrap semua platform sudah terbukti.**
  Bootstrap gen2=gen3 identik terbukti untuk binari utama di
  VM Linux x86_64; platform lain belum terbukti. Rust sendiri
  sudah hilang dari paket/source sejak v0.34.0.
- **Membangun dari folder yang salah.** Perintah bangun dijalankan
  dari akar source, dan `jowo` lama wajib bersama `pustaka/` satu
  versi; tanpa itu impor modul baku gagal jelas.
- **Menganggap hasil target aarch64/Windows sudah terbukti di
  perangkat.** Halo PE jalan di Wine dan halo aarch64 jalan di
  qemu di VM, tetapi bukti HP/PC Windows untuk v0.14.0
  belum ada.
