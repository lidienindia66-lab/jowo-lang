# Jowo v0.14.0 — Tahap 4D: CLI, Editor, dan Alat Ditulis Jowo

> **Ringkasan:** Catatan rilis **Jowo v0.14.0** (19 Desember 2026),
> versi yang berlaku sekarang. Isi utama: Tahap 4D menyelesaikan
> Tahap 4 (kompiler ditulis Jowo dan bootstrap identik) dengan
> memindahkan **CLI utama, REPL, proyek, `rapikake`, `peling`, dan
> ikon** ke source Jowo di folder `kompiler/` (delapan berkas baru,
> **6.250 baris**; seluruh `kompiler/*.jowo` kini 22 berkas,
> 33.347 baris). Binari utama **`jowo`/`jowo.exe` kini dibangun
> oleh kompiler Jowo sendiri** dan backend bawaannya menjadi
> **backend asli** — jalur mandiri tanpa rustc/cc/as/ld. Codegen
> backend Rust **tidak diporting**: `--backend=rust`/`--rust`
> menjadi mode kompatibilitas eksplisit yang mendelegasikan ke
> binari pendamping **`jowo-rust`** (kompiler Rust lama) dan tetap
> membutuhkan rustc; jalur itu diberi label jelas bukan jalur
> mandiri dan tidak pernah dipilih diam-diam. Editor dan hex
> editor dibangun kompiler Jowo dan tombolnya memanggil CLI Jowo
> baru. Ini **lepas Rust untuk jalur utama** sejauh bootstrap
> terbukti di bawah; sisa Rust persisnya adalah mode
> kompatibilitas `jowo-rust` dan source Rust yang masih ikut
> paket source. Bukti Tahap 4D baru di VM/Wine/qemu; HP ARM64,
> PC Windows untuk v0.14.0 belum terbukti.

19 Desember 2026. Rilis Tahap 4D di atas v0.13.0 Tahap 4C
(backend ELF/PE kompiler ditulis Jowo), yang di atas v0.12.0
Tahap 4B (Hansip/typeck), v0.11.0 Tahap 4A (front-end), dan
v0.10.0 Tahap 3E menyelesaikan Tahap 3 pustaka. Riwayat v0.13.0
tetap di [CATATAN-JOWO-0.13.0.md](CATATAN-JOWO-0.13.0.md).

## Yang benar-benar pindah

Delapan berkas baru di folder `kompiler/`:

| Berkas | Isi | Baris |
|---|---|---:|
| `kompiler/cli.jowo` | Urai argumen CLI utama persis kontrak lama: jalan langsung berkas/`-c`/stdin, kompile `-o`/`--target`/`--ikon`, `hansip`, proyek `bangun`/`lakokake`/`uji`, `--resikake-cache`, delegasi backend Rust eksplisit | 994 |
| `kompiler/cli_dhasar.jowo` | Modul bersama CLI/REPL: gerbang Hansip, target, SHA-256 murni Jowo (kunci cache + verifikasi loader WebView2), cache jalan langsung, berkas sementara, kompile-ke-berkas, kompatibilitas `priksa`/`kompile` | 993 |
| `kompiler/repl.jowo` | REPL sesi: prompt, blok, perintah sesi, klasifikasi potongan, Ctrl-C | 832 |
| `kompiler/rapikake.jowo` | Formatter `rapikake` (aturan, idempoten, komentar/Unicode utuh) | 986 |
| `kompiler/peling.jowo` | Linter `peling` J001–J010 | 1.185 |
| `kompiler/ikon.jowo` | Validasi PNG penuh (CRC32 tiap chunk), launcher `.desktop`, ikon resource PE | 701 |
| `kompiler/proyek.jowo` | `jowo.proyek`, `anyar`, daftar uji proyek | 542 |
| `kompiler/ngarep.jowo` | Titik masuk binari pendamping `jowo-ngarep` | 17 |
| **Total baru Tahap 4D** | | **6.250** |

`kompiler/utama.jowo` kini penyalur tipis 25 baris: kata pertama
`priksa`/`kompile` masuk jalur kompatibilitas `jowo-ngarep`
(kode keluar 0/1/2 seperti v0.13.0), selebihnya CLI utama
(kode keluar 1 untuk galat, kode program anak diteruskan).
Seluruh `kompiler/*.jowo` kini **22 berkas, 33.347 baris** dari
27.243 baris di v0.13.0.

Cakupan CLI utama setara perintah publik v0.13.0:

- Jalan langsung berkas, `-c`, stdin pipa/`-`, REPL `-i`,
  argumen program (termasuk `--`), kode keluar dan pesan galat
  (Bosok tanpa awalan, galat lingkungan berawalan `jowo: `).
- Kompile `-o`, `--target` (triple Linux x86_64/aarch64 dan
  Windows GNU; triple lain ditolak jelas mengarah
  `--backend=rust`), `--ikon`, loader WebView2 diverifikasi
  SHA-256 dan disalin di samping `.exe`.
- `hansip` berkas/proyek/stdin, `rapikake`, `peling`, proyek
  `anyar`/`bangun`/`lakokake`/`uji`, `--version`/`--help`,
  `--resikake-cache`, `--tanpa-cache`.
- Cache jalan langsung: kunci isi berkas+modul+versi+backend,
  entri rusak dikompile ulang, peling hanya dicetak bila
  kompile benar-benar jalan. Jalur asli tidak menanyakan rustc.
- Aturan urai argumen lama dipertahankan persis, termasuk
  asimetri `--backend` sebelum/sesudah berkas dan kompile
  eksplisit.

Primitif sistem baru (30 API `sistem.*`/`proses.*`: stdin
terminal/baris/kabeh, anak warisan dan anak gabung, hapus
berkas/wadah rekursif, rename, wadhah anyar, jinising dalan,
mode berkas, berkas anyar eksklusif, pid, sinyal INT, cithak
mentah, operasi bit) ditambahkan setara di semua lapisan:
deklarasi `pustaka/lawas/proses.jowo`, logika backend asli
`pustaka/sistem/asli.jowo`, backend Rust `native/proses.rs`,
registry tipe, dan tabel impor Win32.

## Keputusan codegen Rust dan migrasi

Codegen backend Rust (5.744 baris `src/codegen.rs` dan
kawan-kawannya) **tidak diporting** di Tahap 4D. Alasannya jujur:
backend asli sudah mencakup subset inti + seluruh pustaka
Tahap 3, dan memporting codegen Rust berarti memelihara dua
backend selamanya di dalam kompiler Jowo. Sebagai gantinya:

- **Backend bawaan berubah dari `rust` menjadi `asli`.** Ini
  perubahan perilaku yang disengaja: `jowo program.jowo` kini
  jalur mandiri tanpa rustc. Program di luar subset backend
  asli (misalnya `bebarengan` thread/async, `sakubeng_utuh`)
  ditolak jelas dan harus memakai `--backend=rust` eksplisit.
- `--backend=rust` dan `--rust` mendelegasikan seluruh argumen
  asli utuh ke binari pendamping **`jowo-rust`** (Linux) /
  **`jowo-rust.exe`** (Windows) di samping binari utama, atau
  jalur dari sakubeng `JOWO_RUST_BIN`. Bila pendamping tidak
  ada, galatnya jelas; tidak ada fallback diam-diam ke backend
  asli atau sebaliknya. Jalur ini **bukan jalur mandiri**: ia
  tetap membutuhkan rustc saat mengompile, dan bantuan CLI
  menyatakannya apa adanya.
- Berkas proyek `backend = rust` tetap dihormati lewat delegasi
  yang sama; `--backend=asli` di baris perintah mengalahkannya.
- Subperintah `priksa`/`kompile` dipertahankan sebagai
  kompatibilitas `jowo-ngarep`. Berkas yang namanya persis
  `priksa` atau `kompile` dijalankan dengan `jowo ./priksa`
  atau `jowo -- priksa`.
- Ikon Linux jalur asli menulis launcher `.desktop` + salinan
  `<batang>-ikon.png`; ELF Linux tidak menanam PNG seperti
  backend Rust — ikon menu/taskbar berasal dari launcher.
  Ikon Windows tetap masuk resource PE.
- Argumen program dan nama berkas non-UTF-8 dibaca lossy oleh
  CLI Jowo (backend Rust meneruskannya sebagai `OsString`).
- Kode keluar anak proyek di atas 128 dibaca sebagai sinyal
  `signal: N`; program yang sengaja `metu(129)` ke atas terbaca
  sinyal di `jowo lakokake`/`jowo uji`.
- Batas `simpen_bita` naik dari 8 MiB menjadi 64 MiB di semua
  backend (binari kompiler Jowo sendiri 8,9 MB melewati batas
  lama); `waca_bita` tetap 8 MiB.

Dua bug lama yang ditemukan dan diperbaiki di rilis ini:
anotasi ekstensi `asil<mbokmenawa<tulisan>,tulisan>`
(`sistem.waca_baris_stdin`) membuat backend Jowo panik indeks
(offset potong `mbokmenawa<` salah satu), dan pesan galat
runtime `simpen_bita`/`waca_bita` memakai `dadi_tulisan` satu
argumen yang terikat ke deklarasi runtime tiga argumen sehingga
pesannya rusak (`<deklarasi>`) bahkan segfault untuk berkas di
atas batas. Keduanya punya regresi di suite Tahap 4D.

## Editor dan hex editor

`jowo-editor` dan hex editor dibangun oleh kompiler Jowo untuk
Linux dan Windows. Tombol Kompile/Jalankan kini eksplisit
`--backend=asli` tanpa gerbang rustc; Hansip/Rapikake/Peling
memanggil CLI Jowo baru; teks Bab menyatakan jalur mandiri dan
mode kompatibilitas `--backend=rust` di terminal. Audit Xvfb
1180×760 dan 1024×640: jendela, pohon berkas, tab, panel weton
utuh tanpa tombol/formulir terpotong; Lakokake dari editor
menampilkan keluaran program dan kode weton di panel. Audit
Wine Windows menyusul di bukti paket di bawah.

## Bukti uji

Suite permanen `uji/tahap4d_e2e.py` (terdaftar di `uji/kabeh.py`
sesudah tahap4c) membangun binari Jowo generasi 1 dari
`kompiler/utama.jowo` memakai oracle Rust `--backend=asli`,
menyalin oracle sebagai `jowo-rust` di sampingnya, lalu menguji
CLI utama, diferensial melawan oracle, cache, delegasi, REPL,
kompatibilitas `priksa`/`kompile`, PATH jebakan
rustc/cargo/cc/gcc/clang/as/ld, dan bootstrap gen2=gen3
byte-identik. Run penuh final: **64/64 lulus** termasuk
bootstrap gen2=gen3 byte-identik binari utama di VM Linux
x86_64. Regresi: hansip 69/69, typeck 94/94, modul 40/40,
modul ringkas 30/30, struktur pustaka 43/43, FFI 21/21,
backend asli 46/46, cargo test 12/12; tahap4a/4b lulus kasus
CLI-nya, tahap4c 48/50 (kasus versi suite lama dan Wine
lingkungan; suite diperbarui ke `kompiler/ngarep.jowo` dan
wine64 sesudahnya). Audit editor/hex: Linux Xvfb 1180×760 dan
1024×640 utuh, menu Lakokake>Kompile menghasilkan binari halo
yang jalan, F5 menampilkan panel WETON; Wine editor 1180×760
dan 1024×640 serta hex 1024×640 utuh tanpa tombol terpotong.

Diferensial pekerja sebelum integrasi: `rapikake`/`peling`
melawan oracle Rust pada korpus 95 berkas cocok persis 95/95
(kode+stdout+stderr) dan idempoten 19/19 berkas kompiler;
ikon/proyek 105/105 dua kali; primitif sistem keluaran identik
backend asli Linux dan backend Rust, aarch64 jalan di qemu,
PE jalan di Wine.

## Benchmark VM

Median di VM x86_64 yang sama, 19 Desember 2026. Jujur saja:
kompiler Jowo jauh lebih lambat dari Rust — Tahap 4D mengejar
kebenaran, paritas, dan bootstrap dulu, bukan kecepatan.

| Ukuran | Jowo (binari utama) | Rust (oracle) |
|---|---:|---:|
| Startup `--version` | 0,5 ms | 1,6 ms |
| Jalan `-c` halo | 2,21 detik | 0,015 detik (backend asli) |
| Kompile halo `-o` | 2,42 detik | 0,040 detik (backend asli) |
| Hansip editor | 2,12 detik | 0,030 detik |
| Rapikake `kompiler/backend.jowo` | 8,64 detik | 0,142 detik |
| Peling `kompiler/backend.jowo` | 4,91 detik | 0,093 detik |
| REPL satu masukan | 4,61 detik | 2,03 detik |
| Kompile kompiler sendiri | sekitar 4 menit per generasi | sekitar 2,5 detik (backend asli) |
| Ukuran binari `jowo` Linux x86_64 | 8.933.600 byte | 5.048.456 byte (`jowo-rust`) |

## Paket dan cara pasang/uji

Paket penuh pola v0.13.0, diverifikasi ekstraksi bersih:
SHA256 6/6 cocok; zip Linux versi/`-c`/hansip jalan dan
`kompiler/` 22 berkas; PE jalan di Wine; aarch64 jalan di
qemu; `UJI-JOWO.bat` di Wine+Xvfb berakhir `HASIL: LULUS`
kode 0; skrip uji Linux dari zip 54 lulus, 0 gagal,
2 dilewati; `.deb` ARM64 berisi `jowo`, `jowo-rust`,
`jowo-ngarep`, editor, hex editor, dan pembungkus `usr/bin`
semuanya. Ukuran: uji Windows 7.601.972 byte, Windows AMD64
8.914.551, Linux x86_64 13.757.718, aarch64 16.475.624,
`.deb` 4.621.314, source 3.714.166.

HP ARM64: taruh `jowo-0.14.0.deb`, `pasang-jowo-0.14.0.sh`,
dan `uji-jowo-0.14.0.sh` dalam satu folder, lalu
`bash pasang-jowo-0.14.0.sh` dan `bash uji-jowo-0.14.0.sh`.
klik dua kali `UJI-JOWO.bat`.

## Yang belum terbukti dan sisa Rust persis

- **Bukti Tahap 4D baru di VM/Wine/qemu.** HP ARM64 sungguhan,
  PC Windows untuk v0.14.0 belum terbukti,
  termasuk bootstrap di perangkat itu.
- **Sisa Rust persis:** mode kompatibilitas `--backend=rust`
  lewat binari pendamping `jowo-rust` (source `src/*.rs` dan
  `native/*.rs` masih ikut paket source dan masih dibangun
  untuk pendamping itu). Jalur utama `jowo` — CLI, REPL,
  proyek, rapikake, peling, ikon, editor, backend asli —
  tidak memakai Rust/rustc. Menghapus pendamping berarti
  menghapus fitur di luar subset backend asli; keputusan itu
  belum diambil.
- Kecepatan kompiler Jowo masih jauh di bawah Rust; optimasi
  menyusul, bukan sebaliknya.
- Server backend asli tetap event loop poll satu ulir; handler
  memblokir menahan sambungan lain. Argon2id/PostgreSQL
  Windows backend asli tetap ditolak jelas. WebView2 Runtime/
  situs sungguhan dan internet sungguhan belum terbukti.

## Peta Tahap 4 menuju bootstrap identik

| Tahap | Isi | Status |
|---|---|---|
| 4A | Front-end: lexer, parser, pemuat modul, diagnostik/Bosok, registry `njero`, validasi FFI (`jowo-ngarep`) | **Selesai di v0.11.0** |
| 4B | Resolver nama/impor + registry/validasi, type checker, Hansip ownership/pinjam + peling bocor ditulis Jowo | **Selesai di v0.12.0** |
| 4C | Backend asli ELF/PE ditulis Jowo + bootstrap titik tetap gen2=gen3 byte-identik (VM Linux x86_64) | **Selesai di v0.13.0** |
| 4D | CLI/REPL/proyek/`rapikake`/`peling`/ikon/editor/alat ditulis Jowo, backend asli jadi bawaan, codegen Rust jadi mode kompatibilitas `jowo-rust` | **Selesai di v0.14.0** |

Rincian peta di [RENCANA-LEPAS-RUST.md](RENCANA-LEPAS-RUST.md)
dan bab belajar
[dokumentasi/kompiler-bootstrap.md](dokumentasi/kompiler-bootstrap.md).
