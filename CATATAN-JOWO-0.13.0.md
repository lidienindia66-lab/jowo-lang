# Jowo v0.13.0 — Tahap 4C: Backend Asli ELF/PE Ditulis Jowo

> **Ringkasan:** Catatan rilis **Jowo v0.13.0** (19 Desember 2026),
> versi yang berlaku sekarang. Isi utama: Tahap 4C melanjutkan
> Tahap 4 (kompiler ditulis Jowo dan bootstrap identik) sesudah
> front-end Tahap 4A di v0.11.0 dan Hansip/typeck Tahap 4B di
> v0.12.0, dengan memindahkan **backend asli** — penurunan
> AST+jinising tervalidasi ke IR tumpukan, emitter kode mesin
> x86_64/aarch64, penulis format ELF64 dan PE32+, runtime
> tertanam, FFI/callback — ke source Jowo di folder `kompiler/`,
> total baru **9.979 baris** (`backend.jowo` 7.525,
> `mesin.jowo` 2.186, `ir.jowo` 91, `runtime.jowo` 71, dan
> `utama.jowo` bertambah 106 baris menjadi 205). Binari
> pendamping **`jowo-ngarep`** kini punya mode
> `kompile` yang mengompile program menjadi binari ELF Linux
> x86_64/aarch64 atau PE Windows x86_64 **tanpa
> rustc/cc/as/ld/linker eksternal**, sesudah front-end +
> typeck + Hansip Jowo. Bootstrap titik tetap terbukti di VM
> Linux x86_64: generasi 2 (dikompile `jowo-ngarep` generasi 1
> hasil backend Rust) mengompile source kompiler Jowo menjadi
> generasi 3 yang **byte-identik** dengan generasi 2. Sintaks
> dan API publik tidak berubah. Ini **bukan** lepas Rust total:
> kompiler utama (`jowo`) tetap Rust dan tetap bawaan/jaring
> pengaman — CLI utama/REPL/proyek/`rapikake`/`peling`/ikon/
> editor/alat dan codegen backend Rust masih Rust, dan
> keputusan akhir backend Rust itu Tahap 4D. Bukti Tahap 4C
> baru di VM; HP ARM64 dan PC Windows untuk v0.13.0
> belum terbukti.

19 Desember 2026. Rilis Tahap 4C di atas v0.12.0 Tahap 4B
(Hansip/typeck kompiler ditulis Jowo), yang di atas v0.11.0
Tahap 4A (front-end) dan v0.10.0 Tahap 3E menyelesaikan Tahap 3
pustaka (3A data/JSON/tanggal/Unicode, 3B sistem/proses/media,
3C web/HTTP/TCP, 3D layanan, 3E GUI/WebKit/WebView2). Riwayat
v0.12.0 tetap di [CATATAN-JOWO-0.12.0.md](CATATAN-JOWO-0.12.0.md).

## Yang benar-benar pindah

Empat berkas baru di folder `kompiler/`, plus mode `kompile` di
`utama.jowo`:

| Berkas | Isi | Baris |
|---|---|---:|
| `kompiler/backend.jowo` | Penurunan AST+jinising ke IR: register/stack, panggilan internal/C/FFI/callback, refcount/COW, trap, generik monomorf, modul, builtin/runtime, extension registry + logika pustaka Tahap 3 | 7.525 |
| `kompiler/mesin.jowo` | Emitter x86_64/aarch64 + penulis ELF64 (statis W^X, dinamis `PT_INTERP`/`DT_NEEDED`/GOT) dan PE32+ (import/IAT/reloc/rsrc ikon+manifest/pdata/xdata, ASLR/NX/W^X, deterministik) | 2.186 |
| `kompiler/ir.jowo` | IR tumpukan bersama backend dan emitter | 91 |
| `kompiler/runtime.jowo` | String runtime inti + overlay Windows (persis runtime backend Rust) | 71 |
| **Total baru Tahap 4C** | | **9.873** |

Seluruh `kompiler/*.jowo` kini **14 berkas, 27.243 baris**:
berkas Tahap 4A `ast.jowo` (146), `diagnostik.jowo` (325),
`lexer.jowo` (406), `modul.jowo` (1.272), `parser.jowo`
(1.911), `unicode.jowo` (185); Tahap 4B `jinising.jowo`
(4.171, termasuk perbaikan kanonisasi anotasi FFI
`&owah penunjuk`/`tulisan_c`/`mbokmenawa<tulisan>`),
`priksa.jowo` (4.391), `hansip.jowo` (4.358); Tahap 4C di atas;
dan `utama.jowo` (205, titik masuk `jowo-ngarep`).

Cakupan backendnya setara subset backend asli Rust yang sama:

- **Tipe dan nilai:** `utuh`/`pecahan`/`tulisan`/`kabeneran`,
  `dhaptar`/`peta`/`wangun`/`pamilih`/`asil`/`mbokmenawa`/
  `gandhengan`, `cekelan` (closure) dengan tangkapan, generik
  monomorf, modul dan tetepan modul, `jembar`, builtin dan
  runtime inti, refcount + COW, trap overflow/bagi nol/indeks/
  kunci peta dengan pesan dan kode keluar 101 yang sama.
- **Pustaka Tahap 3:** logika `pustaka/*/asli.jowo` yang sama
  dibaca dari wadah pustaka — data/JSON/tanggal/Unicode (3A),
  sistem/proses/media (3B), web/HTTP/TCP (3C), layanan (3D),
  GUI/WebKit/WebView2 (3E) sesuai platform. Contoh `gui_jowo`,
  `editor_jowo`, `browser_jowo` (WebKit), `kriptografi`,
  `oauth2`, dan `websocket_klien` terkompile backend Jowo di
  VM; contoh yang ditolak backend asli Rust (misalnya
  `sakubeng_utuh` di `layanan_aman`/`web_absensi`) juga ditolak
  jelas backend Jowo, tanpa binari setengah jadi dan tanpa
  fallback diam-diam ke Rust.
- **FFI dan callback:** `njero dinamis` Linux `.so` dan Windows
  `.dll`, panggilan C System V/Windows x64/AAPCS64, trampolin
  callback dan WNDPROC, ikon PNG + manifest PE, subsystem
  console/GUI.
- **Format sendiri:** ELF64 x86_64+aarch64 statis W^X dan
  dinamis (`PT_INTERP`/`DT_NEEDED`/hash/dynsym/rela/GOT/dlopen);
  PE32+ x86_64 import/IAT urut per DLL, reloc DIR64, `.rsrc`
  ikon+manifest, pdata/xdata unwind, DllCharacteristics ASLR+NX,
  section RX/R/RW, timestamp 0 sehingga dua kompile program yang
  sama byte-identik.

## Binari pendamping `jowo-ngarep`

`jowo-ngarep` kini memeriksa **dan mengompile**. Mode `priksa`
tetap seperti v0.12.0; yang baru mode `kompile`:

```bash
jowo-ngarep priksa <berkas.jowo> [--ringkes|--ast|--token] [--siji-berkas] [--sintaks]
jowo-ngarep kompile <berkas.jowo> [-o <metu>] [--target <target>] [--ikon <ikon.png>]
jowo-ngarep --help
jowo-ngarep --version
```

- `kompile <berkas.jowo>` menjalankan front-end + resolver/
  typeck + Hansip Jowo, lalu backend Jowo menulis binari
  sendiri tanpa rustc/cc/as/ld. `-o <metu>` menentukan nama
  keluaran; tanpa `-o`, nama berkas tanpa `.jowo` dipakai
  (ditambah `.exe` untuk target Windows).
- `--target linux-x86_64` (bawaan), `linux-aarch64`, atau
  `windows-x86_64` (alias `x86_64`, `linux`, `aarch64`,
  `arm64`, `windows`, `pe`). Target atau fitur yang belum
  setara ditolak jelas dengan kode keluar 2, tanpa binari
  setengah jadi.
- `--ikon <ikon.png>` menanam PNG sebagai resource ikon PE
  Windows (ukuran dibaca dari IHDR PNG).
- `priksa`, `--sintaks`, `--ringkes`, `--ast`, `--token`, dan
  `--siji-berkas` tidak berubah dari v0.12.0.
- `--help` menampilkan bantuan; `--version` melaporkan
  `jowo-ngarep 0.13.0 — kompiler Jowo ditulis Jowo: front-end + Hansip/typeck + backend ELF/PE (Tahap 4C)`.
- Kode metu (kode keluar): `0` kasil (berhasil), `1` kode
  ditolak Bosok, `2` galat lingkungan, argumen, target, atau
  fitur backend yang belum setara. Galat lingkungan bukan
  "Bosok", sama seperti kompiler utama.
- Debug ter-gate env (mati secara bawaan, untuk pengembangan
  backend): `JOWO_DEBUG_IR=1`, `JOWO_DEBUG_TUGAS=1`,
  `JOWO_DEBUG_EXPR=1`, `JOWO_DEBUG_VAR=1`,
  `JOWO_DEBUG_RUNTIME=1` mencetak IR/tugas/ekspresi/variabel/
  runtime ke stderr saat `kompile`; `JOWO_DEBUG_ALAMAT=1`
  mencetak alamat/ukuran tiap fungsi dari emitter. Backend
  Rust punya pasangan `JOWO_DEBUG_IR`/`JOWO_DEBUG_ALAMAT` yang
  sama untuk membandingkan IR kedua backend.

Kompiler utama `jowo` tetap yang dipakai mengompile sehari-hari
dan tetap jaring pengaman fitur penuh. `jowo-ngarep kompile`
adalah jalur backend asli yang sama subsetnya dengan
`jowo --backend=asli`, hanya seluruh kompilernya kini Jowo.

## Cara membangunnya dari source

Dari akar source Jowo, memakai kompiler yang sudah ada (binari
`jowo` dan folder `pustaka/` satu versi tetap bersama) dengan
backend asli, tanpa `rustc`:

```bash
jowo --backend=asli -o jowo-ngarep kompiler/utama.jowo
./jowo-ngarep --version
./jowo-ngarep priksa contoh/halo.jowo
./jowo-ngarep kompile contoh/halo.jowo -o halo
./halo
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

Suite diferensial permanen `uji/tahap4c_e2e.py` (terdaftar di
`uji/kabeh.py` sesudah tahap4b) membandingkan perilaku binari
hasil `jowo-ngarep kompile` melawan backend asli Rust
(`jowo --backend=asli`): stdout, stderr, dan kode keluar tiap
kasus harus sama; byte-identik dengan Rust **tidak** dituntut,
tetapi dua kompile dengan `jowo-ngarep` sendiri harus
byte-identik (determinisme ELF dan PE). PATH jebakan
rustc/cargo/cc/gcc/clang/as/ld membuktikan tidak ada toolchain
eksternal yang dipanggil saat `jowo-ngarep` mengompile. Isinya:

- CLI: `--help`/`--version` 0.13.0 Tahap 4C, berkas hilang kode
  keluar 2, kode Bosok kode keluar 1 tanpa binari, target kliru
  kode keluar 2.
- Inti: halo, aritmetika dipriksa, tulisan, dhaptar/peta,
  wangun/pamilih/asil/mbokmenawa, generik monomorf, cekelan,
  watak/cara, puteran/cocogake, jembar, modul + tetepan,
  termasuk regresi bootstrap `tambah(x[0], v)` dhaptar
  bersarang, gabung tulisan dengan panggilan tanpa argumen, dan
  literal kosong.
- Trap: kebak, dipara nol, indeks njaba wates, kunci peta
  ilang — stderr dan kode keluar 101 sama dengan Rust.
- Pustaka: data/JSON dan sistem berkas diferensial; kompile
  saja contoh `gui_jowo`, `editor_jowo`, `browser_jowo`,
  `kriptografi`, `oauth2`, `websocket_klien`.
- FFI: `njero dinamis "libc.so.6"` (`abs`) dan SQLite
  (`sqlite3_open` dengan `&owah penunjuk`, `tulisan_c`) jalan
  sama seperti Rust.
- Target: determinisme ELF/PE, sihir ELF, segmen ELF tanpa RWX
  (W^X), sirah ELF aarch64 mesin 183, struktur PE MZ/PE32+/
  subsystem console/ASLR+NX; halo ELF aarch64 jalan di
  qemu-aarch64 dan halo PE jalan di Wine 9.0 di VM (suite
  mencetak LEWATI apa adanya bila alat itu tidak ada di mesin
  yang menjalankan suite).
- Bootstrap: generasi 1 mengompile `kompiler/utama.jowo`
  menjadi generasi 2; generasi 2 `priksa` + `kompile` halo dan
  hasilnya jalan; generasi 2 mengompile `kompiler/utama.jowo`
  menjadi generasi 3 yang byte-identik dengan generasi 2.

Hasil run final suite di VM 19 Desember 2026: **50/50 lulus**,
termasuk halo aarch64 di qemu-aarch64 dan halo PE di Wine 9.0
(bukan LEWATI), bootstrap gen1→gen2 295,48 detik dan
gen2→gen3 215,80 detik (VM berbagi beban) dengan
gen2=gen3 byte-identik.

Regresi relevan yang dijalankan ulang: tahap4a 453/453,
tahap4b 770/771 sebelum cek versi suite diperbarui ke 0.13.0
(satu-satunya gagal adalah cek string versi lama), ffi 21/21,
backend asli 46/46, typeck 94/94, modul 40/40, modul ringkas
30/30, struktur pustaka 43/43, Hansip 69/69, cargo test
12/12. Suite backend PE lama berhenti timeout GUI Wine dan
suite editor timeout tanpa output di VM ini — dicatat apa
adanya di bawah, bukan diklaim lulus.

## Benchmark VM

Di VM x86_64, jujur saja: kompiler Jowo jauh lebih lambat dari
Rust — Tahap 4C mengejar kebenaran, paritas, dan bootstrap
dulu, bukan kecepatan.

| Yang diukur | `jowo-ngarep` (Jowo) | Backend asli Rust |
|---|---:|---:|
| Ukuran binari `jowo-ngarep` Linux x86_64 | 7.397.600 bita (generasi 2/3) | 7.401.696 bita (generasi 1, yang ikut paket) |
| Kompile halo | 2,27 detik | 0,03 detik |
| Kompile editor (`contoh/editor_jowo`) | 19,13 detik | 0,61 detik |
| Ukuran binari editor | 1.106.560 bita | 1.106.560 bita |
| Ukuran binari halo | 106.720 bita | 106.720 bita |
| Kompile kompiler sendiri (`kompiler/utama.jowo`) | 295,48 detik (gen1→gen2), 215,80 detik (gen2→gen3, VM berbagi beban) | sekitar 2,5 detik |
| `priksa` kompiler sendiri | median 56,5 detik (suite tahap4b) | 0,98 detik (`jowo hansip`) |

Binari halo kedua backend sama ukurannya tetapi tidak
byte-identik (urutan slot/label berbeda); yang byte-identik
adalah generasi 2 dan 3 hasil backend Jowo sendiri, karena
backend Jowo deterministik dan mengompile source yang sama
dengan dirinya.

## Yang belum terbukti dan belum pindah

- **Bukti Tahap 4C baru di VM.** Halo PE jalan di Wine 9.0 dan
  halo ELF aarch64 jalan di qemu-aarch64 di VM; itu bukan bukti
  PC/HP. Suite backend PE lama (`uji/backend_pe_e2e.py`)
  pada VM ini berhenti timeout 60 detik di program GUI Wine
  (`xvfb-run wine program.exe`) — dicatat apa adanya sebagai
  batas lingkungan, bukan diklaim lulus.
- **HP ARM64 dan PC Windows sungguhan** untuk
  v0.13.0 belum terbukti, termasuk `jowo-ngarep`
  aarch64/`.exe` dan `jowo-ngarep kompile` di perangkat itu.
- **CLI utama/REPL/proyek/`rapikake`/`peling`/ikon/editor/alat
  belum pindah** — itu rencana Tahap 4D, bersama keputusan akhir
  codegen/backend Rust (dipertahankan sebagai jaring pengaman
  atau dipensiunkan) dan gerbang bootstrap di platform lain.
- Kompiler utama `jowo` tetap Rust, tetap bawaan dan fitur
  penuh, tetap butuh `rustc` saat mengompile dengan backend
  Rust. Backend asli (Rust maupun Jowo) tetap subset + modul
  Tahap 3 dengan penolakan jelas di luar subsetnya; contoh
  `layanan_aman`/`web_absensi` yang memakai `sakubeng_utuh`
  ditolak kedua backend asli dan hanya jalan backend Rust.
- Kecepatan kompiler Jowo masih jauh di bawah Rust (lihat
  benchmark); optimasi menyusul sesudah 4D, bukan sebaliknya.

## Peta Tahap 4 menuju bootstrap identik

| Tahap | Isi | Status |
|---|---|---|
| 4A | Front-end: lexer, parser, pemuat modul, diagnostik/Bosok, registry `njero`, validasi FFI (`jowo-ngarep`) | **Selesai di v0.11.0** |
| 4B | Resolver nama/impor + registry/validasi, type checker, Hansip ownership/pinjam + peling bocor ditulis Jowo | **Selesai di v0.12.0** |
| 4C | Backend asli ELF/PE ditulis Jowo + bootstrap titik tetap gen2=gen3 byte-identik (VM Linux x86_64) | **Selesai di v0.13.0** |
| 4D | CLI/REPL/proyek/`rapikake`/`peling`/ikon/editor/alat ditulis Jowo, keputusan akhir codegen/backend Rust, bootstrap platform lain | Rencana |

Bootstrap-nya: generasi 1 adalah `jowo-ngarep` hasil backend
asli Rust mengompile `kompiler/utama.jowo`; generasi 2 adalah
hasilnya; generasi 3 adalah generasi 2 mengompile source yang
sama. Gerbang stage2=stage3 identik setiap byte **terbukti di
VM Linux x86_64 pada rilis ini**. Itu titik tetap bootstrap
untuk kompiler pendamping `jowo-ngarep`, bukan lepas Rust
total: kompiler utama, CLI, dan codegen Rust masih ada sampai
Tahap 4D memutuskan nasibnya. Rincian peta di
[RENCANA-LEPAS-RUST.md](RENCANA-LEPAS-RUST.md) dan bab belajar
[dokumentasi/kompiler-bootstrap.md](dokumentasi/kompiler-bootstrap.md).

## Paket dan cara pasang/uji

`jowo-windows-amd64-v0.13.0.zip`, `jowo-linux-x86_64-v0.13.0.zip`,
`jowo-aarch64-v0.13.0.zip`, `jowo-0.13.0.deb` (ARM64) dan
`jowo-0.13.0-source.zip` terpisah, `pasang-jowo-0.13.0.sh`,
`uji-jowo-0.13.0.sh`, dan `jowo-0.13.0-SHA256SUMS.txt`.
`jowo-ngarep`/`jowo-ngarep.exe` ikut di zip Windows, Linux
x86_64, aarch64, uji Windows, dan .deb; source `kompiler/*.jowo`
(14 berkas) ikut di zip Linux/aarch64/source. Verifikasi
ekstraksi bersih di VM: SHA256 6/6 cocok; zip Linux
`jowo`/`jowo-ngarep` versi 0.13.0, `priksa` sah keluar 0 dan
Bosok keluar 1, `jowo-ngarep kompile` halo Linux jalan, PE
jalan di Wine, aarch64 jalan di qemu; `UJI-JOWO.bat` di
Wine+Xvfb berakhir HASIL: LULUS termasuk `jowo-ngarep.exe
kompile` halo; skrip `uji-jowo-0.13.0.sh` dari zip Linux
47 lulus, 0 gagal, 2 dilewati; .deb ARM64 berisi
`jowo-ngarep` + pembungkus dan catatan 0.13.0; source berisi
14 berkas `kompiler/*.jowo` dan `uji/tahap4c_e2e.py`.

Cara uji di perangkat:

  lalu klik `UJI-JOWO.bat` dan biarkan sampai selesai; uji itu
  termasuk `jowo-ngarep.exe --version`, `priksa`, dan
  `jowo-ngarep.exe kompile` halo menjadi `.exe` lalu
  menjalankannya. Untuk pemakaian biasa ekstrak
  `jowo-windows-amd64-v0.13.0.zip` dan jaga `jowo.exe`,
  `jowo-ngarep.exe`, `jowo-editor.exe`, serta folder `pustaka/`
  tetap bersama satu versi.
- **HP Linux ARM64:** taruh `jowo-0.13.0.deb` dan
  `pasang-jowo-0.13.0.sh` di folder yang sama, jalankan
  `bash pasang-jowo-0.13.0.sh`, lalu `bash uji-jowo-0.13.0.sh`
  untuk menguji pemasangannya, termasuk `jowo-ngarep kompile`
  halo di HP.

Tiap skrip `pasang-jowo-<versi>.sh` hanya untuk .deb versinya
sendiri — **paket dan skrip v0.12.0 jangan dipakai untuk
v0.13.0**, dan binari `jowo`/`jowo.exe` wajib bersama folder
`pustaka/` satu versi. Pemasangan dan uji v0.13.0 di
HP/PC Windows belum dilaporkan.
