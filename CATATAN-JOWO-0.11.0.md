# Jowo v0.11.0 — Tahap 4A: Front-End Kompiler Ditulis Jowo

> **Ringkasan:** Catatan rilis **Jowo v0.11.0** (19 Desember 2026),
> versi yang berlaku sekarang. Isi utama: Tahap 4A memulai Tahap 4
> (kompiler ditulis Jowo dan bootstrap identik) dengan memindahkan
> **front-end kompiler** — lexer, parser, pemuat modul,
> diagnostik/Bosok, registry API `njero`, dan validasi FFI — ke
> source Jowo di folder `kompiler/`, total **4.317 baris**. Hasilnya
> binari pendamping **`jowo-ngarep`**, dikompile kompiler Jowo
> v0.10.0 dengan backend asli tanpa `rustc` menjadi binari mandiri.
> Sintaks dan API publik tidak berubah. Ini **bukan** lepas Rust
> total dan **bukan** self-hosting: kompiler utama (`jowo`) masih
> Rust — typeck/Hansip, codegen Rust, backend asli, CLI, editor, dan
> alat masih Rust — dan bootstrap belum dikerjakan. Bukti awal baru
> Linux x86_64 di VM; HP ARM64 dan PC Windows untuk
> v0.11.0 belum terbukti, dan paket rilisnya menyusul.

19 Desember 2026. Rilis Tahap 4A di atas v0.10.0, sesudah Tahap 3
pustaka selesai (3A data/JSON/tanggal/Unicode, 3B
sistem/proses/media, 3C web/HTTP/TCP, 3D layanan, 3E
GUI/WebKit/WebView2).

## Yang benar-benar pindah

Front-end kompiler kini ditulis Jowo di folder `kompiler/`:

| Berkas | Isi | Baris |
|---|---|---:|
| `kompiler/ast.jowo` | Struktur pohon sintaks (AST) | 146 |
| `kompiler/diagnostik.jowo` | Diagnostik dan pesan Bosok | 325 |
| `kompiler/lexer.jowo` | Pemecah token (lexer) | 406 |
| `kompiler/modul.jowo` | Pemuat modul dan registry `njero` | 1.272 |
| `kompiler/parser.jowo` | Pengurai sintaks (parser) | 1.911 |
| `kompiler/unicode.jowo` | Tabel rentang Unicode identifier | 185 |
| `kompiler/utama.jowo` | Titik masuk binari `jowo-ngarep` | 72 |
| **Total** | | **4.317** |

Cakupannya:

- **Lexer:** indentasi blok, identifier Unicode memakai tabel
  rentang yang sama dengan rustc, dan literal beserta batasnya.
- **Parser:** seluruh sintaks v0.10.0, termasuk `wangun`/`pamilih`/
  `cocogake`, generik dan trait (`watak`/`nglakoni`), `cekelan`
  (closure), pola `asil`/`mbokmenawa`, serta deklarasi `njero`/FFI.
- **Pemuat modul:** impor kutip, nama baku, modul lokal,
  `JOWO_DALAN`, dan extension `njero`; deteksi siklus impor, alias,
  dan isi modul. Batasnya tetap: kedalaman 128, 4.096 modul,
  8 MiB per berkas, 32 MiB total, dan UTF-8 yang sah.
- **Diagnostik/Bosok:** penolakan kode diawali
  `Bosok! Kode mu bosok!` dengan tempat, sebab, dan cara
  memperbaikinya, sama seperti kompiler utama.
- **Registry API `njero` dan validasi FFI:** deklarasi `njero`
  dikenali dan divalidasi di front-end Jowo ini.

## Binari pendamping `jowo-ngarep`

`jowo-ngarep` hanya memeriksa dan mengurai program; ia **tidak**
menghasilkan binari dan **tidak** menggantikan Hansip/typeck.
Kompiler utama `jowo` tetap yang dipakai mengompile.

```bash
jowo-ngarep priksa <berkas.jowo> [--ringkes|--ast|--token] [--siji-berkas]
jowo-ngarep --help
jowo-ngarep --version
```

- `priksa <berkas.jowo>` membaca program beserta semua modul yang
  diimpor, lalu menampilkan ringkasan AST deterministik (bawaan,
  sama dengan `--ringkes`).
- `--ast` menampilkan pohon AST-nya; `--token` menampilkan daftar
  tokennya.
- `--siji-berkas` hanya lex+parse satu berkas tanpa pemuat modul,
  untuk memeriksa sintaks berkas pustaka yang berdiri sendiri.
- `--help` menampilkan bantuan; `--version` melaporkan
  `jowo-ngarep 0.11.0 — front-end kompiler Jowo (Tahap 4A)`.
- Kode metu (kode keluar): `0` kasil (berhasil), `1` kode ditolak
  Bosok, `2` galat lingkungan atau argumen. Galat lingkungan bukan
  "Bosok", sama seperti kompiler utama.

Lulus `jowo-ngarep priksa` berarti program lulus lexer, parser, dan
pemuat modul versi Jowo ini. Itu **bukan** jaminan lulus
Hansip/typeck (nama, tipe, pinjam) atau backend mana pun — gerbang
itu masih di kompiler utama Rust.

## Cara membangunnya dari source

Dari akar source Jowo, memakai kompiler lama v0.10.0 (binari `jowo`
dan folder `pustaka/` satu versi tetap bersama) dengan backend
asli, tanpa `rustc`:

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
`.exe`, sama seperti program Jowo lain. Binari rilis aarch64
(2.552.032 byte) terverifikasi jalan di qemu-aarch64 dan binari
PE Windows (1.394.688 byte) terverifikasi jalan di Wine; keduanya
**belum terbukti** di HP ARM64 dan PC Windows
sungguhan. Kompile ketiganya dengan PATH jebakan
`rustc`/`cc`/`gcc`/`ld`/`as` bersih: tidak ada yang terpanggil.

Ukuran binari Linux x86_64 hasil bangun di atas: **1.192.160
byte**. Performa awal di VM: `priksa` editor sekitar 0,9 detik dan
berkas pustaka terbesar (`--siji-berkas`) sekitar 6,2 detik —
jujur saja, itu jauh lebih lambat dari Hansip Rust yang memeriksa
editor sekitar 0,03 detik. Optimasi bukan tujuan Tahap 4A;
kebenaran dan paritas front-end dulu.

## Bukti uji

Suite permanen `uji/tahap4a_e2e.py` lulus **453/453**, 0 gagal,
dengan 6 beda tahap yang disengaja (Hansip menolak
jeneng/jinising/memori, front-end menerima karena gerbang itu
Tahap 4B):

- Kompile `jowo-ngarep` backend asli dengan PATH jebakan
  `rustc`/`cc`/`gcc`/`ld` bersih, sekitar 0,83 detik.
- Korpus 110 berkas `.jowo` di `pustaka/` + `contoh/`
  `--siji-berkas` melawan `rapikake --cithak`: semua diterima
  kedua pihak, tanpa mismatch.
- 45 program utuh melawan `jowo hansip`, termasuk editor, hex
  editor, dan kasir Windows: diterima/ditolak cocok; penolakan
  sintaks/modul/kode cocok kategori dan lokasinya.
- 72 kasus sintetis sah/galat + 4 berkas khusus (modul, alias,
  siklus, isi modul, `njero`, FFI, UTF-8, ukuran, `.jawa`).
- Fuzz deterministik 200 kasus (wiji 20261219): oracle menerima
  57, menolak 143, front-end cocok, tidak crash/hang.
- Impor sintetis 22 modul utama/lama semua lulus dimuat;
  `priksa` kasir Windows 11 modul/21.010 simpul sekitar 2,6 detik;
  `priksa kompiler/utama.jowo` (source-nya sendiri) 10 modul/
  20.031 simpul sekitar 2,2 detik. Itu memeriksa diri, **bukan**
  bootstrap.
- aarch64/qemu dan PE/Wine: `--version` dan `priksa` halo lulus,
  hash AST halo sama dengan Linux untuk aarch64.
- Regresi: Hansip 69/69, typeck 94/94, modul 40/40, struktur
  pustaka 43/43, cargo test 12/12.

## Yang belum terbukti dan belum pindah

- **HP ARM64 dan PC Windows sungguhan** untuk v0.11.0
  belum terbukti, termasuk `jowo-ngarep` aarch64/`.exe` hasil
  bangun di atas.
- **Hansip/typeck belum pindah** — itu rencana Tahap 4B.
- **Backend asli ELF/PE belum ditulis Jowo** — penulis binari
  backend asli masih Rust; itu rencana Tahap 4C.
- **CLI/editor/alat belum pindah**, dan **bootstrap
  stage1/stage2/stage3 identik belum dikerjakan** — itu rencana
  Tahap 4D. Selama stage2 dan stage3 belum identik setiap byte,
  belum ada self-hosting dan belum lepas Rust total.
- Backend Rust tetap bawaan dan fitur penuh, tetap butuh `rustc`
  saat mengompile. Backend asli tetap subset + modul Tahap 3
  dengan penolakan jelas di luar subsetnya.

## Peta Tahap 4 menuju bootstrap identik

| Tahap | Isi | Status |
|---|---|---|
| 4A | Front-end: lexer, parser, pemuat modul, diagnostik/Bosok, registry `njero`, validasi FFI (`jowo-ngarep`) | **Selesai di v0.11.0** |
| 4B | Hansip/typeck ditulis Jowo | Rencana |
| 4C | Backend asli ELF/PE ditulis Jowo | Rencana |
| 4D | CLI/editor/alat ditulis Jowo + bootstrap stage1/2/3 identik | Rencana |

Bootstrap-nya nanti: stage1 adalah kompiler Jowo (hasil Tahap
4A–4D) yang dikompile kompiler lama, stage2 adalah stage1
mengompile source kompiler Jowo itu sendiri, dan stage3 adalah
stage2 mengompile source yang sama. Gerbangnya stage2 dan stage3
identik setiap byte. Rincian peta di
[RENCANA-LEPAS-RUST.md](RENCANA-LEPAS-RUST.md) dan bab belajar
[dokumentasi/kompiler-bootstrap.md](dokumentasi/kompiler-bootstrap.md).

## Paket dan cara pasang/uji

`jowo-windows-amd64-v0.11.0.zip`, `jowo-linux-x86_64-v0.11.0.zip`,
`jowo-aarch64-v0.11.0.zip`, `jowo-0.11.0.deb` (ARM64) dan
`jowo-0.11.0-source.zip` terpisah, `pasang-jowo-0.11.0.sh`,
`uji-jowo-0.11.0.sh`, dan `jowo-0.11.0-SHA256SUMS.txt`.
`jowo-ngarep`/`jowo-ngarep.exe` ikut di zip Windows, Linux
x86_64, aarch64, uji Windows, dan .deb; source `kompiler/*.jowo`
ikut di zip Linux/aarch64/source. Tiap skrip
`pasang-jowo-<versi>.sh` hanya untuk .deb versinya sendiri —
jangan memakai skrip v0.10.0 untuk v0.11.0. Pemasangan dan uji
v0.11.0 di HP/PC Windows belum dilaporkan.
