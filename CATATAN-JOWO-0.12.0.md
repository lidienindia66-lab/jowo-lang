# Jowo v0.12.0 — Tahap 4B: Hansip dan Type Checker Ditulis Jowo

> **Ringkasan:** Catatan rilis **Jowo v0.12.0** (19 Desember 2026),
> versi yang berlaku sekarang. Isi utama: Tahap 4B melanjutkan
> Tahap 4 (kompiler ditulis Jowo dan bootstrap identik) sesudah
> front-end Tahap 4A di v0.11.0, dengan memindahkan **resolver
> nama/impor + registry/validasi**, **type checker (pemeriksa
> jinising)**, dan **Hansip ownership/pinjam + peling bocor** ke
> source Jowo di folder `kompiler/`, total baru **12.898 baris**.
> Binari pendamping **`jowo-ngarep`** kini memeriksa program
> secara penuh — front-end + resolver/typeck/Hansip Jowo — dan
> hanya menerima program yang diterima `jowo hansip` Rust.
> Sintaks dan API publik tidak berubah. Ini **bukan** lepas Rust
> total dan **bukan** self-hosting: kompiler utama (`jowo`) tetap
> Rust dan tetap bawaan/jaring pengaman — backend asli ELF/PE,
> codegen Rust, CLI/REPL/proyek/`rapikake`/`peling`/ikon/editor/
> alat masih Rust — dan bootstrap stage1/2/3 identik belum
> dikerjakan. Bukti Tahap 4B baru di VM; HP ARM64, dan
> PC Windows untuk v0.12.0 belum terbukti.

19 Desember 2026. Rilis Tahap 4B di atas v0.11.0 Tahap 4A
(front-end kompiler ditulis Jowo), yang di atas v0.10.0 Tahap 3E
menyelesaikan Tahap 3 pustaka (3A data/JSON/tanggal/Unicode, 3B
sistem/proses/media, 3C web/HTTP/TCP, 3D layanan, 3E
GUI/WebKit/WebView2). Riwayat v0.11.0 tetap di
[CATATAN-JOWO-0.11.0.md](CATATAN-JOWO-0.11.0.md).

## Yang benar-benar pindah

Tiga berkas baru di folder `kompiler/`:

| Berkas | Isi | Baris |
|---|---|---:|
| `kompiler/jinising.jowo` | Resolver nama/impor + registry/validasi | 4.149 |
| `kompiler/priksa.jowo` | Type checker (pemeriksa jinising) | 4.391 |
| `kompiler/hansip.jowo` | Hansip ownership/pinjam + peling bocor | 4.358 |
| **Total baru Tahap 4B** | | **12.898** |

Seluruh `kompiler/*.jowo` kini **10 berkas, 17.242 baris**:
berkas Tahap 4A `ast.jowo` (146), `diagnostik.jowo` (325),
`lexer.jowo` (406), `modul.jowo` (1.272), `parser.jowo` (1.911),
`unicode.jowo` (185), dan `utama.jowo` (99, titik masuk
`jowo-ngarep`, bertambah dari 72 di v0.11.0), ditambah tiga
berkas Tahap 4B di atas.

Cakupan pemeriksanya:

- **Nama dan modul:** scope, modul, alias, dan terusan
  (re-export); deklarasi, `wangun`, `pamilih`, `cara` (method),
  `watak` (trait), dan `nglakoni` (impl).
- **Jinising (tipe):** generik, trait dan batasnya, jinising
  gandheng (associated type), dan dinamis; `asil`/`mbokmenawa`
  dan operator `?`; `cekelan` (closure);
  `dhaptar`/`peta`/`gandhengan`; literal dan operator tanpa
  promosi liar; panggilan, argumen, dan callback; akses dan
  indeks; pola `cocogake` yang tuntas (exhaustive);
  `ngenteni`/`bebarengan` (async/thread); deklarasi
  `njero`/FFI dan registry extension; builtin dan pustaka.
- **Memori (Hansip):** pinjam `&`/`&owah`, deref, reborrow, dan
  two-phase borrow; pindah (move), salinan (copy), dan
  perangan (field); NLL (pinjaman berakhir pada pemakaian
  terakhir); konflik pinjam; pakai sesudah pindah; mutasi saat
  dipinjam; return pinjam lokal; dan peling bocor untuk wadah
  yang terus tumbuh dalam `nalika bener` tanpa batas/keluar
  (peling tidak menggagalkan pemeriksaan).

Penolakan tampil sebagai Bosok dengan kategori, lokasi,
cuplikan kode, `Sebabe:` (sebab), dan `Ndandani:` (cara
memperbaiki), sama seperti kompiler utama. Galat lingkungan
(berkas hilang, argumen salah) keluar dengan kode 2 dan tidak
dibosokkan.

## Binari pendamping `jowo-ngarep`

`jowo-ngarep` hanya memeriksa dan mengurai program; ia **tidak**
menghasilkan binari. Yang berubah di v0.12.0: `priksa` bawaan
kini pemeriksaan penuh — front-end + resolver/typeck/Hansip
Jowo — bukan front-end saja seperti v0.11.0. Ia hanya menerima
program yang diterima `jowo hansip` Rust. Kompiler utama `jowo`
tetap yang dipakai mengompile dan tetap jaring pengaman.

```bash
jowo-ngarep priksa <berkas.jowo> [--ringkes|--ast|--token] [--siji-berkas] [--sintaks]
jowo-ngarep --help
jowo-ngarep --version
```

- `priksa <berkas.jowo>` membaca program beserta semua modul
  yang diimpor, memeriksa sintaks, modul, nama, jinising, dan
  memori, lalu menampilkan ringkasan AST deterministik (bawaan,
  sama dengan `--ringkes`). `--ast` menampilkan pohon AST-nya;
  `--token` menampilkan daftar tokennya. Mode keluaran tidak
  mematikan pemeriksaan penuh.
- `--sintaks` (baru di v0.12.0) hanya memeriksa front-end
  (lexer/parser/modul) tanpa nama/jinising/memori — perilaku
  `priksa` v0.11.0, untuk mengisolasi galat sintaks/modul dari
  galat semantik.
- `--siji-berkas` hanya lex+parse satu berkas tanpa pemuat
  modul dan tanpa pemeriksaan semantik: fragmen sintaks saja,
  untuk berkas pustaka yang tidak berdiri sebagai program utuh.
- Dua mode keluaran sekaligus (misalnya `--ringkes --ast`)
  ditolak sebagai galat argumen dengan kode keluar 2.
- `--help` menampilkan bantuan; `--version` melaporkan
  `jowo-ngarep 0.12.0 — front-end + Hansip/typeck kompiler Jowo (Tahap 4B)`.
- Kode metu (kode keluar): `0` kasil (berhasil), `1` kode
  ditolak Bosok, `2` galat lingkungan atau argumen. Galat
  lingkungan bukan "Bosok", sama seperti kompiler utama.

Contoh galat jinising — sintaksnya sah, tipenya salah:

```jowo
iki x: utuh = "halo"
```

`jowo-ngarep priksa` menolaknya dengan Bosok kategori jinising
(kode keluar 1), sama seperti `jowo hansip`;
`jowo-ngarep priksa --sintaks` menerimanya karena front-end saja
yang diperiksa. Contoh galat memori ada di
`contoh/galat-dua-mut.jowo` (dua pinjaman `&owah` bebarengan):
`priksa` bawaan menolaknya dengan Bosok kategori memori,
`--sintaks` menerimanya.

Lulus `priksa` bawaan berarti program diterima pemeriksa Jowo
ini setara `jowo hansip`. Itu tetap **bukan** jaminan backend
asli atau backend Rust mendukung semua fitur programnya —
gerbang subset backend berlaku saat mengompile dengan kompiler
utama.

## Cara membangunnya dari source

Dari akar source Jowo, memakai kompiler yang sudah ada (binari
`jowo` dan folder `pustaka/` satu versi tetap bersama) dengan
backend asli, tanpa `rustc`:

```bash
jowo --backend=asli -o jowo-ngarep kompiler/utama.jowo
./jowo-ngarep --version
./jowo-ngarep priksa contoh/halo.jowo
```

Varian target mengikuti pola `--target` backend asli yang sudah
ada sejak rilis sebelumnya:

```bash
# Linux ARM64 (aarch64), misalnya untuk HP
jowo --backend=asli --target aarch64-unknown-linux-gnu -o jowo-ngarep kompiler/utama.jowo

# Windows x86_64, hasilnya jowo-ngarep.exe
jowo --backend=asli --target x86_64-pc-windows-gnu -o jowo-ngarep kompiler/utama.jowo
```

Di host Windows, backend asli tanpa `--target` memilih PE
`.exe`, sama seperti program Jowo lain.

## Bukti uji

Suite diferensial permanen `uji/tahap4b_e2e.py` (1.659 baris,
terdaftar di `uji/kabeh.py`) lulus **771/771**, dengan 1
dilewati opsional (kasir tidak ada di repo). Isinya:

- CLI `jowo-ngarep`: `--help`, `--version`, mode keluaran,
  `--sintaks`, `--siji-berkas`, mode weton dobel kode keluar 2,
  galat lingkungan kode keluar 2 tidak dibosokkan.
- Korpus 110 berkas `--siji-berkas` (fragmen sintaks saja).
- 45 program utuh melawan oracle `jowo hansip`, termasuk
  editor, hex editor, dan `kompiler/utama.jowo` sendiri
  (memeriksa dirinya sendiri lulus — itu memeriksa diri,
  **bukan** bootstrap); impor 8 modul utama + 8 nama lama +
  alias; contoh `galat-*` ditolak sama seperti oracle.
- 218 kasus sintetis + 4 berkas khusus.
- Fuzz deterministik wiji (seed) 20261220, 360 kasus: oracle
  menerima 65, menolak 295, pemeriksa Jowo cocok.
- Benchmark (di bawah).

Enam beda tahap yang disengaja di Tahap 4A (Hansip menolak
jeneng/jinising/memori, front-end menerima) kini **tertutup**:
kategori jeneng/jinising/memori wajib sama dengan oracle.

## Benchmark VM

Median 3 kali jalan, dari suite, di VM. Jujur saja: pemeriksa
Jowo jauh lebih lambat dari Hansip Rust — Tahap 4B mengejar
kebenaran dan paritas dulu, bukan kecepatan.

| Yang diukur | `jowo-ngarep` (Jowo) | Hansip Rust |
|---|---:|---:|
| Ukuran binari Linux x86_64 | 4.968.672 bita | — |
| `priksa` editor | 3,03 detik | 0,06 detik |
| `priksa kompiler/utama.jowo` (dirinya sendiri) | 47,69 detik | 0,97 detik |
| `priksa` hex editor | 3,28 detik | 0,04 detik |
| `priksa` pengimpor `gui` | 0,28 detik | 0,01 detik |

Fase Hansip sendiri sudah dioptimasi dari lebih dari 91 detik
menjadi 5,1 detik untuk memeriksa kompiler sendiri; sisa waktu
terutama di front-end, registry, dan typeck. Optimasi lanjutan
menyusul sesudah bootstrap, bukan sebaliknya.

## Yang belum terbukti dan belum pindah

- **Bukti Tahap 4B baru di VM.** Wine dan qemu-aarch64 tidak
  ada di VM saat ini (kandidat apt kosong), sehingga verifikasi
  PE/Wine dan aarch64/qemu dari ekstraksi bersih **tidak bisa
  diulang** seperti v0.11.0. Label ini apa adanya: jangan
  membaca bukti VM sebagai bukti perangkat.
- **HP ARM64 dan PC Windows sungguhan** untuk
  v0.12.0 belum terbukti, termasuk `jowo-ngarep`
  aarch64/`.exe`.
- **Backend asli ELF/PE belum ditulis Jowo** — penulis binari
  backend asli masih Rust; itu rencana Tahap 4C. Codegen Rust
  juga masih Rust.
- **CLI/REPL/proyek/`rapikake`/`peling`/ikon/editor/alat belum
  pindah**, dan **bootstrap stage1/stage2/stage3 identik belum
  dikerjakan** — itu rencana Tahap 4D. Selama stage2 dan stage3
  belum identik setiap byte, belum ada self-hosting dan belum
  lepas Rust total.
- Kompiler utama `jowo` tetap Rust, tetap bawaan dan fitur
  penuh, tetap butuh `rustc` saat mengompile dengan backend
  Rust. Backend asli tetap subset + modul Tahap 3 dengan
  penolakan jelas di luar subsetnya.

## Peta Tahap 4 menuju bootstrap identik

| Tahap | Isi | Status |
|---|---|---|
| 4A | Front-end: lexer, parser, pemuat modul, diagnostik/Bosok, registry `njero`, validasi FFI (`jowo-ngarep`) | **Selesai di v0.11.0** |
| 4B | Resolver nama/impor + registry/validasi, type checker, Hansip ownership/pinjam + peling bocor ditulis Jowo | **Selesai di v0.12.0** |
| 4C | Backend asli ELF/PE ditulis Jowo | Rencana |
| 4D | CLI/REPL/proyek/`rapikake`/`peling`/ikon/editor/alat ditulis Jowo + bootstrap stage1/2/3 identik | Rencana |

Bootstrap-nya nanti: stage1 adalah kompiler Jowo (hasil Tahap
4A–4D) yang dikompile kompiler lama, stage2 adalah stage1
mengompile source kompiler Jowo itu sendiri, dan stage3 adalah
stage2 mengompile source yang sama. Gerbangnya stage2 dan stage3
identik setiap byte. Rincian peta di
[RENCANA-LEPAS-RUST.md](RENCANA-LEPAS-RUST.md) dan bab belajar
[dokumentasi/kompiler-bootstrap.md](dokumentasi/kompiler-bootstrap.md).

## Paket dan cara pasang/uji

`jowo-windows-amd64-v0.12.0.zip`, `jowo-linux-x86_64-v0.12.0.zip`,
`jowo-aarch64-v0.12.0.zip`, `jowo-0.12.0.deb` (ARM64) dan
`jowo-0.12.0-source.zip` terpisah, `pasang-jowo-0.12.0.sh`,
`uji-jowo-0.12.0.sh`, dan `jowo-0.12.0-SHA256SUMS.txt`.
`jowo-ngarep`/`jowo-ngarep.exe` ikut di zip Windows, Linux
x86_64, aarch64, uji Windows, dan .deb; source `kompiler/*.jowo`
ikut di zip Linux/aarch64/source.

Cara uji di perangkat:

  lalu klik `UJI-JOWO.bat` dan biarkan sampai selesai; uji itu
  termasuk `jowo-ngarep.exe --version` dan `priksa` program
  contoh. Untuk pemakaian biasa ekstrak
  `jowo-windows-amd64-v0.12.0.zip` dan jaga `jowo.exe`,
  `jowo-ngarep.exe`, `jowo-editor.exe`, serta folder `pustaka/`
  tetap bersama satu versi.
- **HP Linux ARM64:** taruh `jowo-0.12.0.deb` dan
  `pasang-jowo-0.12.0.sh` di folder yang sama, jalankan
  `bash pasang-jowo-0.12.0.sh`, lalu `bash uji-jowo-0.12.0.sh`
  untuk menguji pemasangannya.

Tiap skrip `pasang-jowo-<versi>.sh` hanya untuk .deb versinya
sendiri — **paket dan skrip v0.11.0 jangan dipakai untuk
v0.12.0**, dan binari `jowo`/`jowo.exe` wajib bersama folder
`pustaka/` satu versi. Pemasangan dan uji v0.12.0 di
HP/PC Windows belum dilaporkan.
