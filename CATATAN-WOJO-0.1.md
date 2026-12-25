# Catatan serah-terima Wojo v0.1.0 (rename Linux)

> **Ringkasan (historis):** Catatan serah-terima **Wojo v0.1.0**
> (16 Desember 2026), kelanjutan Jawascript v0.25.0 dengan nama baru
> Wojo (wojo = baja) dan berkas program `.jowo`. Isi utama: apa yang
> diganti saat rename, keputusan dan alasannya (termasuk penolakan
> berkas `.jawa` lama), cara build, hasil uji, dan integrasi
> Windows/Win32 (88 dari 156 API GUI jalan). Status/batas: bukti VM
> x86_64/Xvfb, qemu-aarch64, dan Wine; belum diuji di HP, Wayland, atau
> PC Windows sungguhan; paket rilis final belum ada saat catatan ini
> dibuat. Nama Wojo kemudian diganti final menjadi Jowo pada v0.2.0.

16 Desember 2026. Pekerja A (rename Linux). Pohon ini adalah kelanjutan
Jawascript v0.25.0 dengan nama baru **Wojo** (waja/baja), versi dimulai
lagi di **v0.1.0**, berkas program **`.jowo`**. Sumber lama di
`~/workspace/bahasa-jawa` hanya dibaca/disalin dan tidak diubah sama
sekali (terakhir diperiksa `Cargo.toml`-nya masih `jawa 0.25.0` dengan
cap waktu lama).

Dukungan Windows/Win32 sudah diintegrasikan sesudah rename ini —
bagian "Windows/Win32" di akhir catatan ini dan `WINDOWS.md`.
**Yang belum ada di pohon ini:** paket rilis final `.deb`/zip (tahap
berikutnya), dan bukti HP/Wayland/PC Windows sungguhan. Wojo
**belum diuji di HP**; semua bukti di bawah VM x86_64/Xvfb dan
qemu-aarch64.

## Salinan awal

- Disalin dari Jawascript v0.25.0 tanpa `target/`, `__pycache__`/`*.pyc`,
  `screenshot/` lama (tangkapan layar lama tidak diklaim sebagai Wojo),
  `data-produksi/` kosong, dan semua `piranti/uji-hp-*.sh` lama — skrip
  uji/pasang per rilis lama sengaja tidak dibawa supaya tidak ada skrip
  yang diam-diam menguji atau memasang versi lama untuk Wojo.
- Ikon sumber disalin ke `aset/wojo-icon.png` (1600×1600) plus
  `aset/wojo-icon-512.png` (512×512, karena batas `--ikon` 1024 piksel).
- Pohon final 201 berkas di luar `target/` (sebelum catatan ini),
  `pustaka/` 21 berkas `.jowo` + `pustaka/njero/` 4 berkas `.jowo`,
  45 berkas Python di `uji/` (44 rangkaian regresi + `kabeh.py`).
  Tidak ada berkas program `.jawa` di pohon ini.

## Apa yang diganti

- Cargo package dan binari `wojo`, `version = "0.1.0"` (termasuk
  `Cargo.lock`). Banner `wojo 0.1.0 — basa pamrograman Wojo` (artinya: bahasa
  pemrograman Wojo), REPL `wojo 0.1.0 — REPL basa Wojo`, prompt `wojo> `.
- Ekstensi `.jowo` di mana-mana: CLI, modul lokal dan paket
  `utama.jowo`, `pustaka/` + `njero/`, `contoh/`, `uji/`, dokumen,
  editor (templat, filter berkas, pewarnaan), hex editor.
- `contoh/editor_jawascript` → `contoh/editor_wojo`,
  `contoh/browser_jawa` → `contoh/browser_wojo`,
  `uji/layanan_jawa_e2e.py` → `uji/layanan_wojo_e2e.py`,
  `wojo-lokal.service`, alat kata kunci lama
  `piranti/migrasi-tembung-kunci.py`.
- Berkas proyek `wojo.proyek`; cache `~/.cache/wojo` (atau
  `$XDG_CACHE_HOME/wojo`/`$WOJO_CACHE`); semua env `JAWA_*` menjadi
  `WOJO_*` (`WOJO_BIN`, `WOJO_CACHE`, `WOJO_DALAN`, `WOJO_PUSTAKA`,
  `WOJO_TANPA_CACHE`, `WOJO_DATABASE_URL`, `WOJO_LIBPQ`,
  `WOJO_BERKAS_GAYA`, `WOJO_BERKAS_PANGATURAN`, `WOJO_FOLDER_UNDUHAN`,
  `WOJO_EDITOR_WATES`, `WOJO_WEBKIT_RENDER`, env uji, dan
  `BROWSER_WOJO_*`).
- API `gui.warnani_jawascript` → `gui.warnani_wojo`; kode linter
  `J001`–`J010` → `W001`–`W010`; kelas CSS utama `wojo-*`; skema dan
  jembatan WebKit `trapan-wojo://` + `window.wojo`; config browser
  `~/.config/browser-wojo`; cookie sesi dan tabel migrasi runtime
  bentuk Wojo; tanda `.desktop` `X-Wojo-Digawe=true`.
- Editor mencari kompiler dari `WOJO_BIN`, binari `wojo` di samping
  editor, `/usr/lib/wojo/wojo`, `/usr/bin/wojo`, lalu PATH. Nama
  perintah aplikasi untuk tahap paket: `wojo-editor` dan
  `wojo-hex-editor`.
- Aset paket disiapkan tetapi **belum dipasang/dipaketkan**:
  `aset/wojo-mime.xml` (MIME `text/x-wojo` untuk `*.jowo`),
  `aset/wojo-editor.desktop`, `aset/wojo-hex-editor.desktop`. Kepala
  editor dan hex editor memuat cara kompile dengan ikon:

  ```bash
  wojo contoh/editor_wojo/utama.jowo -o wojo-editor --ikon aset/wojo-icon-512.png
  wojo contoh/hex_editor/utama.jowo -o wojo-hex-editor --ikon aset/wojo-icon-512.png
  ```

- Dokumen utama (`README.md`, `SPESIFIKASI.md`, `KAMUS.md`,
  `PRODUKSI.md`, `AUDIT-KEAMANAN.md`, README contoh yang relevan)
  menjadi Wojo v0.1.0, masing-masing dengan catatan jujur bahwa Wojo
  v0.1.0 adalah kelanjutan Jawascript v0.25.0, sintaks tidak berubah,
  `.jawa` ditolak, penanda v0.2–v0.25 adalah riwayat Jawascript,
  screenshot/skrip uji HP lama tidak dibawa, dan Wojo belum diuji di
  HP. Bagian paket README ditulis ulang: paket final Wojo belum ada,
  paket dan skrip Jawascript lama jangan dipakai untuk Wojo.
- Dokumen historis dipindah ke `arsip/MIGRASI-v0.9.md`,
  `arsip/MIGRASI-v0.15.md`, `arsip/RANCANGAN-SERBAGUNA.md` dengan
  banner besar bahwa itu arsip, bukan panduan Wojo sekarang; `.jawa`
  di dalamnya adalah riwayat.

## Keputusan dan alasannya

- **Sintaks dan kata kunci tidak diubah sama sekali.** Rename murni
  nama bahasa, ekstensi, berkas proyek, env, dan teks yang terlihat.
- **`.jawa` ditolak jelas, tidak dibaca diam-diam.** Pemeriksa bersama
  di `src/modul.rs` (`galat_layang_lawas`, `priksa_ekstensi`) menolak
  `.jawa` di CLI langsung, `-o`, `rapikake`, `peling`, impor kutip,
  modul nama polos yang hanya ada `<nama>.jawa`/`<nama>/utama.jawa`,
  `utama = ….jawa` di `wojo.proyek`, dan `uji/` proyek yang hanya
  berisi `.jawa`. Pesannya menyebut Jawascript sampai v0.25.0, `.jowo`,
  dan `piranti/migrasi-wojo.py`. Ekstensi diperiksa sebelum
  `canonicalize` (berkas `.jawa` yang tidak ada pun dapat pesan
  migrasi) dan path kanonik juga diperiksa (symlink `.jowo` ke `.jawa`
  tertangkap). Ekstensi lain tetap galat jelas.
- **`jawa.proyek` dan `jawac.proyek` tidak lagi dibaca.** Jika
  `wojo.proyek` tidak ada tetapi berkas lama ada, galat menyebut berkas
  lama dan alat migrasi; jika keduanya ada, `wojo.proyek` menang.
- **Alat migrasi `piranti/migrasi-wojo.py`** (bukan subperintah, supaya
  bisa dijalankan sebelum kompiler baru terpasang rapi):
  `*.jawa` → `*.jowo` rekursif, impor kutip, `jawa.proyek`/
  `jawac.proyek` → `wojo.proyek`, baris `utama =`, env `JAWA_*` yang
  dikenal → `WOJO_*`, `warnani_jawascript` → `warnani_wojo`. Sintaks,
  komentar, kelas CSS `jawa-*`, dan berkas data sengaja tidak disentuh.
  Seluruh rencana diperiksa dulu: satu tujuan yang sudah ada, tujuan
  ganda, bukan UTF-8, atau symlink menolak seluruh jalan tanpa menulis
  satu berkas pun; penulisan mode `x`; berkas lama disimpan secara
  bawaan; `--hapus-lama` hanya sesudah semua tulisan berhasil;
  `--dry-run` hanya mencetak rencana. Kata kunci sangat lama
  pra-v0.15.0 tetap urusan `piranti/migrasi-tembung-kunci.py` sesudah
  migrasi ekstensi.
- **Nama internal Rust `__jawa_*`, akhiran mangling `_jawa`, dan
  sejenisnya dipertahankan.** Menggantinya menyentuh seluruh codegen
  dan runtime tanpa manfaat bagi pengguna; teks yang terlihat pengguna
  sudah Wojo. Bukti paling bersih: cap SHA-256 keluaran `--rust` tanpa
  ikon di `uji/ikon_e2e.py` hanya berubah karena baris komentar
  `// Digawe wojo — kompiler basa Wojo.` — mengembalikan baris itu ke
  bentuk lama menghasilkan hash lama persis, jadi kode hasil bangkitan
  selain komentar itu identik.
- **Alias CSS lama `jawa-*` dan `jawac-*` tetap dipasang** di runtime
  GUI dan WebKit supaya `gaya.css` pengguna lama tetap jalan; kelas
  utama sekarang `wojo-*`.
- **Kata "Jawa" yang berarti bahasa Jawa alami dipertahankan** ("Jawa
  umum", "aksara Jawa", "oyod Jawa", isi KAMUS soal asal kata).
- **`WOJO_DALAN` memakai `std::env::split_paths`**, bukan hardcode
  `split(':')`, supaya pemisahnya mengikuti sistem (`:` Unix, `;`
  Windows) dan tidak menyulitkan integrasi Windows.
- **Satu penyesuaian waktu uji, bukan produk:** di
  `uji/gui_lengkap_e2e.py` proses latar uji sekarang tidur 6 detik
  (dulu 1,6) dengan komentar alasannya — screenshot ffmpeg + mencari
  tombol di VM yang sedang penuh bisa lebih lama dari 1,6 detik,
  sehingga klik tiba sesudah jendela tutup; yang dibuktikan tetap sama,
  klik diterima selagi proses berjalan. Ambang fuzz **tidak** diubah.

## Cara build persis

x86_64 (VM ini; rustc di `~/.cargo/bin`):

```bash
cd ~/workspace/wojo-lang
export PATH=$HOME/.cargo/bin:$PATH
cargo build --release -j2
./target/release/wojo --version
python3 uji/kabeh.py
```

Kompiler ARM64 musl statis (linker host x86_64 tidak bisa menautkan
ARM64; pakai `rust-lld` dari toolchain yang sama, persis seperti yang
dilakukan `wojo --target …-musl` sendiri):

```bash
SYSROOT=$(rustc --print sysroot)
HOST=$(rustc -vV | sed -n 's/^host: //p')
RUSTFLAGS="-C linker=$SYSROOT/lib/rustlib/$HOST/bin/rust-lld -C link-self-contained=yes" \
  cargo build --release -j2 --target aarch64-unknown-linux-musl
```

Folder `pustaka/` termasuk `njero/` wajib di samping binari `wojo`
(atau `WOJO_PUSTAKA`). Mengompile program `.jowo` baru tetap butuh
`rustc` di mesin itu; modul media/web tetap butuh alat eksternalnya
(ffmpeg, Node/Bun), dan pustaka sistem sesuai modul (libssl3,
libsqlite3-0, libargon2-1, libpq5/PostgreSQL, GTK3/Cairo,
WebKitGTK 4.1). Rincian prasyarat ada di README.

## Hasil uji (angka persis, 16 Desember 2026, VM x86_64/Xvfb)

- Build release x86_64: `Compiling wojo v0.1.0`, selesai; `--version`
  → `wojo 0.1.0 — basa pamrograman Wojo`.
- **Regresi penuh satu larian hijau: `kabeh: 44 lulus, 0 gagal,
  0 dilewati (saka 44)`**, kode keluar 0, sekitar 20,8 menit. Tidak ada
  bagian yang dilewati; PostgreSQL sungguhan ikut jalan.
- Di dalam larian itu, antara lain: uji khusus rename
  `wojo_rename: 35/35 lulus`; fuzz kompiler `9241/9241 kasus lulus`
  (benih 20261213); PostgreSQL sungguhan `48/48 lulus`; bita
  `95/95 lulus`; GUI lengkap 148 pemeriksaan; editor 194 pemeriksaan;
  hex editor 73 pemeriksaan; ikon 52 pemeriksaan; produksi server
  `34/34`; situs `36/36`; modul `40/40`.
- Uji khusus rename (`uji/wojo_rename_e2e.py`, terdaftar paling awal di
  `uji/kabeh.py`) mencakup versi/banner/help/REPL, `halo.jowo`,
  penolakan `.jawa` di semua jalur di atas, ekstensi lain, modul
  lokal/paket/`WOJO_DALAN`, proyek `anyar`/`bangun`/`uji`/`lakokake`,
  cache `~/.cache/wojo`, linter `W010`, `--ikon` ikon Wojo +
  `X-Wojo-Digawe=true`, tidak ada `.jawa` di pohon, pustaka 21+4,
  dan migrasi lengkap (dry-run, impor kutip, paket, proyek, env,
  `warnani_wojo`, komentar utuh, hasil migrasi dijalankan, migrasi
  kedua ditolak, satu tabrakan menolak semua, `--hapus-lama`, `.jowo`
  ditolak jelas).
- Riwayat larian pertama, supaya jujur: larian penuh pertama
  39 lulus/5 gagal/0 dilewati. Tiga sebab nyata rename ditemukan dan
  diperbaiki — jembatan WebKit `window.jowo` hasil rename mekanis
  (seharusnya `window.wojo`), data/asersi uji hex editor yang masih
  mengandaikan `Jawascript!`, dan cap hash ikon yang hanya berubah
  karena komentar kepala (dibuktikan di atas). Dua sisanya beban VM:
  fuzz `rante_wangun` melewati batas 5 detik saat VM penuh (kasus yang
  sama 8,1 detik Wojo vs 8,4 detik binari lama v0.25.0 pada beban yang
  sama, jadi bukan regresi rename; pada VM segar fuzz 9241/9241 dalam
  ±34 detik) dan klik GUI lengkap yang tiba sesudah jendela tutup
  (penyesuaian waktu uji di atas). Sesudah itu larian penuh diulang
  dari awal dan hijau 44/44 seperti di atas.
- **ARM64/qemu, persis yang dibuktikan:**
  - `target/aarch64-unknown-linux-musl/release/wojo`: ELF ARM aarch64,
    statically linked, stripped.
  - `qemu-aarch64 …/wojo --version` → `wojo 0.1.0 — basa pamrograman
    Wojo`, kode 0.
  - Kompiler ARM64 di qemu: `--rust halo.jowo` kode 0; berkas
    `lawas.jawa` ditolak kode 1 dengan pesan migrasi; dengan tata
    letak binari + `pustaka/` di sampingnya, `--rust` program
    `nganggo sistem` kode 0 (784 baris). Tanpa `pustaka/` di samping
    binari galatnya jelas, sesuai desain.
  - Program contoh dikompile silang oleh Wojo x86_64
    (`wojo --target aarch64-unknown-linux-musl halo.jowo -o halo-arm`),
    binari ARM64 statisnya dijalankan qemu-aarch64:
    `halo ARM64 saka Wojo 42`, kode 0.
  - Yang **tidak** dibuktikan: kompiler ARM64 mengompile program
    sampai binari di qemu (itu butuh rustc ARM64 di lingkungan qemu),
    GUI/WebKit ARM64, dan apa pun di HP sungguhan.

## Berkas yang masih menyebut `jawa`/`Jawascript`, dan alasannya

Daftar dari pohon final (di luar `target/`), dikelompokkan:

- **Arsip historis:** `arsip/MIGRASI-v0.9.md`, `arsip/MIGRASI-v0.15.md`,
  `arsip/RANCANGAN-SERBAGUNA.md` — isi asli dipertahankan dengan banner
  arsip.
- **Catatan riwayat di dokumen utama:** `README.md`, `SPESIFIKASI.md`,
  `KAMUS.md`, `PRODUKSI.md`, `AUDIT-KEAMANAN.md` — asal Jawascript
  v0.25.0, penanda fitur v0.2–v0.25, penolakan `.jawa`, dan bahasa Jawa
  alami di KAMUS.
- **Bahasa Jawa alami / kata biasa:** `Cargo.toml` ("tembung kunci basa
  Jawa"), `src/pustaka.rs` ("Jawa umum", "oyod Jawa"),
  `pustaka/pandeleng.jowo` ("jeneng baku Jawa"),
  `pustaka/njero/javascript.jowo` ("tanggung jawabe"),
  `contoh/json_tanggal_unicode/utama.jowo` ("aksara Jawa"),
  `uji/json_tanggal_unicode_e2e.py` (aksara Jawa Unicode).
- **Komentar asal fitur:** `contoh/editor_wojo/utama.jowo` (fitur
  Jawascript v0.24.0), `contoh/hex_editor/utama.jowo` (v0.25.0),
  `contoh/modul_proyek/utama.jowo` (v0.20.0), `src/main.rs` (kepala
  riwayat rename).
- **Penolakan berkas lama:** `src/modul.rs`, `src/proyek.rs`,
  `src/cli.rs` — pesan `.jawa`, `jawa.proyek`, `jawac.proyek`.
- **Internal codegen/runtime `__jawa_*` dan sejenisnya:**
  `src/codegen.rs`, `src/ikon.rs`, `src/repl.rs`, `src/runtime.rs`,
  `src/runtime_bebarengan.rs`, `src/runtime_gui.rs`,
  `src/runtime_layanan.rs`, `src/runtime_unicode.rs`,
  `src/runtime_web.rs`, `src/runtime_webkit.rs` (runtime GUI/WebKit
  juga memuat alias CSS lama `jawa-*`/`jawac-*`).
- **Alias CSS lama:** `contoh/browser_wojo/gaya.css` (komentar),
  `uji/webkit_gaya_e2e.py` (sengaja menguji kelas lama `jawac-*`).
- **Alat dan uji migrasi/penolakan:** `piranti/migrasi-wojo.py`,
  `piranti/migrasi-tembung-kunci.py`, `uji/wojo_rename_e2e.py`,
  `uji/cli_e2e.py`, `uji/kabeh.py` (komentar daftar), `uji/ikon_e2e.py`
  (simbol internal `__jawa_ikon` dan catatan hash).

## Sisa pekerjaan (bukan tugas pekerja A)

- **Windows/Win32:** sudah diintegrasikan (bagian di akhir catatan
  ini). Sisa: bukti PC Windows sungguhan, kompile di dalam Windows,
  68 API GUI, layanan/WebKit Windows.
- **Paket rilis:** `.deb` ARM64 dan source zip terpisah, skrip pasang
  satu perintah siap salin-tempel untuk HP (tanpa placeholder, tanpa
  awalan variabel lingkungan), pemasangan `aset/wojo-mime.xml` dan
  berkas `.desktop`, ikon editor/hex editor di paket. Paket dan skrip
  Jawascript lama jangan dipakai lagi untuk Wojo.
- **Uji HP dan Wayland:** belum. Editor, hex editor, GUI, WebKit, dan
  kompiler ARM64 baru terbukti VM/Xvfb/qemu. Video WebKitGTK di proot
  tetap risiko lama.
- Aplikasi di atas Jawascript (kasir, catatan, peramban contoh) belum
  dimigrasikan ke `.jowo`; `piranti/migrasi-wojo.py` adalah jalurnya
  bila dikerjakan.

## Batas jujur

Wojo v0.1.0 di pohon ini adalah rename terverifikasi dari Jawascript
v0.25.0 untuk Linux plus Windows/Win32 cross-compile+Wine, bukan
rilis siap pasang: belum ada paket final, belum diuji di HP, Wayland,
atau PC Windows sungguhan,
dan batas lama v0.25.0 tetap berlaku (HTTP `web` hanya lokal/proxy
tepercaya, kompiler butuh rustc untuk program baru, `pustaka/` wajib
di samping binari).

## Windows/Win32 (pekerja C, 16 Desember 2026)

Rincian pengguna di `WINDOWS.md`. Ini catatan integrasi dan buktinya.
**Bukti adalah cross-compile dari Linux + Wine 9.0 di Xvfb, bukan PC
Windows sungguhan.** Pengguna belum punya PC.

### Yang masuk

- `src/runtime_gui_win32.rs` (runtime pekerja B, 156/156 simbol,
  `warnani_jawascript` diganti `warnani_wojo` mengikuti rename).
  Codegen memilih runtime menurut **target efektif**
  (`Codegen.target_windows`, disetel `kompile_program`): `--target
  x86_64-pc-windows-gnu` dari Linux dan `wojo.exe` native tanpa
  `--target` sama-sama Win32, terbukti `--rust` di Wine. Pemasang
  ikon GTK tidak disisipkan di Windows. Satu target Windows;
  MSVC/ARM64 ditolak jelas.
- **Manifest+ikon tertanam, tanpa windres/rc.exe:**
  `src/resource_windows.rs` menulis objek COFF AMD64 `.rsrc` sendiri
  (RT_ICON PNG, RT_GROUP_ICON, RT_MANIFEST Common Controls 6,
  relokasi ADDR32NB, bentuk keluaran windres), dipakai
  `src/windows.rs` untuk `.exe` hasil kompile dan `build.rs` untuk
  `wojo.exe` sendiri. Ikon bawaan `aset/wojo-icon-256.png` ditanam
  `include_bytes!`; `--ikon` PNG pengguna apa adanya, tanpa
  `.desktop`. Jadi di PC nanti GUI yang `pituduh`-nya jalan tidak
  butuh alat tambahan selain rustc. Subsystem tetap konsol (pesan
  belum-didukung dan `nulis` terlihat; GUI membuka konsol juga).
- Penautan: `#[link]` user32/gdi32/comctl32/comdlg32/shell32/bcrypt
  di runtime; cross dari Linux mencari `x86_64-w64-mingw32-gcc` dan
  memeriksa std target dengan galat yang menyebut perintah pasang;
  native Windows tidak mengandaikan mingw (toolchain rustup gnu
  membawa linker+pustaka impor sendiri) dan menolak rustc MSVC dengan
  perintah toolchain gnu persis.
- Audit non-GUI: `BCryptGenRandom` untuk penulisan atomik; `.exe`
  menurut target di satu tempat (`kompile_program`) plus nama cache
  `binari.exe`, keluaran bawaan, `asil/` proyek, dan `wojo uji`
  memakai jalan hasil kompile; `cari_rustc` `rustc.exe`/
  `CARGO_HOME`/`USERPROFILE`, `rust-lld.exe`; cache
  `%LOCALAPPDATA%\wojo\cache` + kunci cache bendera Windows;
  tanggal lokal `_localtime64_s`; buka browser `ShellExecuteW`;
  pesan Node/ffmpeg menurut sistem; bisa-dijalankan menurut
  ekstensi; `webkit`/`layanan` ditolak jelas saat kompile Windows;
  `media` boleh (ffmpeg PATH); URL statis Windows menolak `\` dan
  `:` sebelum jadi jalan berkas (`..\` juga tertangkap komponen
  ParentDir). Perilaku Linux tidak diubah; satu bug sendiri
  tertangkap regresi (`format!` dengan `if cfg!` di runtime media)
  dan diperbaiki sebelum larian penuh terakhir.
- `contoh/gui_wojo/utama.jowo`: satu kode `nganggo gui`+`data`,
  hanya API yang jalan di dua sistem. `uji/windows_e2e.py` terdaftar
  di `kabeh.py` dan melewati dengan alasan jelas bila
  mingw/Wine/Xvfb/std target tidak ada. Prefix Wine di
  `~/.cache/wojo-windows-uji`, bukan `/tmp` (prefix atusan MB;
  `/tmp` VM 512 MB sempat penuh).

### Bukti (angka persis)

- `uji/windows_e2e.py`: **38/38 lulus**. Isinya: `wojo.exe` AMD64
  cross-compile (3.833.856 byte,
  `target/x86_64-pc-windows-gnu/release/wojo.exe`) + `pustaka/`,
  `--version`/`--help` di Wine, `.jawa` ditolak, `--rust` native
  memilih Win32, `.rsrc` manifest+ikon, pesan prasyarat tanpa
  `rustc.exe`; CLI `.jowo` + modul lokal + `data`, semua byte
  0..255 x4 atomik persis di berkas, `nulis_berkas`, tanggal lokal;
  `-o`/bawaan/proyek `.exe`; `--ikon`+target Windows; MSVC, webkit,
  layanan ditolak; media terkompile dan jalan tanpa ffmpeg; server
  `web` `.jowo` di Wine dijawab HTTP mentah dari Linux (halaman, JSON,
  statis, traversal `..%5C`/`..%2F`/`C%3A%5C` ditolak); GUI `.jowo`
  Win32 (pituduh true, timer mengisi, `nutul` callback, tabel
  "Kopi tubruk *", centhang, pilihan, maju 0.65, tab/CSS gagal
  jelas di stderr) + tangkapan layar `screenshot/gui-wojo-wine.png`;
  `contoh/gui_wojo` terkompile dan membuka jendela di Wine+Xvfb dan
  Linux GTK+Xvfb.
- **Regresi penuh sesudah integrasi: `kabeh: 45 lulus, 0 gagal, 0
  dilewati (saka 45)`**, kode 0, sekitar 22,8 menit, termasuk rename
  35/35, windows 38/38, GUI/editor/hex editor/WebKit/ikon/situs/
  bita/proyek/CLI dan PostgreSQL. Riwayat jujur: larian sebelumnya
  44/45 hanya karena `deteksi_host.py` masih mengandaikan pesan lama
  "ora didhukung" untuk Windows; uji itu diperbarui (MSVC ditolak +
  webkit Windows ditolak) lalu larian penuh diulang dari awal.
- **Tidak dibuktikan:** PC Windows sungguhan; `wojo.exe` mengompile
  di dalam Windows/Wine (butuh toolchain Rust Windows utuh di Wine,
  unduhan besar, sengaja tidak dicoba); dialog berkas/warna dengan
  interaksi manusia, klik/seretan sungguhan, DPI; ffmpeg/Node
  Windows; ikon PNG di atas 256 di Windows sungguhan. 88 API GUI
  jalan, 68 gagal jelas; editor/hex editor belum utuh di Windows;
  layanan (HTTPS/SQLite/Argon2/PostgreSQL) dan WebKit ditolak.
