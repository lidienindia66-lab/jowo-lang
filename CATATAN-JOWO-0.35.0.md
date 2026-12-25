# Catatan Rilis Jowo v0.35.0 — Rasterizer Jowo

> **Arsip historis rilis ini.** Angka dan sebutan di
> dalamnya catatan masa itu, bukan petunjuk atau klaim
> untuk Jowo sekarang. Keadaan sekarang ada di README.md.

Tanggal: 24 Desember 2026

Jowo v0.35.0 menambahkan **renderer raster murni Jowo**:
HTML/CSS subset lokal dirender Jowo sendiri ke framebuffer
piksel di RAM, tanpa WebKit, tanpa WebView2, tanpa GTK, tanpa
SDL/raylib, dan tanpa wrapper C/Rust. JavaScript **tidak
dijalankan**; klik tombol `data-prentah` memanggil penangan
Jowo terdaftar (allowlist). Tetap **nol Rust** untuk pengguna,
source, dan pembangunan rilis, seperti v0.34.0.

## Yang baru

- Modul raster di `pustaka/trapan/`: `dom.jowo` (DOM flat
  array), `gaya.jowo` (parser/cascade CSS subset), `tata.jowo`
  (layout block/flex/inline, hit-test), `raster.jowo`
  (framebuffer BGRA, anti-alias, gradien, bayangan, blit,
  decode PPM/BMP), `font.jowo` (TrueType subset + glyph atlas,
  font DejaVuSans-Jowo.ttf ikut paket beserta lisensinya),
  `renderer.jowo` (kontrol formulir, event, clipboard),
  `platform_linux.jowo` (X11 lewat socket Unix, murni Jowo),
  `platform_windows.jowo` (Win32 user32/gdi32, StretchDIBits).
- API baru: `trapan.jendela_raster`,
  `trapan.ndhaptarake_prentah_raster`,
  `trapan.kirim_kadadeyan_raster`, `trapan.galat_raster`,
  `trapan.mlaku_raster`. Kontrak lengkap di
  `dokumentasi/29-raster-jowo.md`.
- Kontrol: input teks/password/number, textarea, select,
  checkbox, radio, tombol, tabel (tbody dinamis), gambar
  PPM/BMP lokal, gulung roda mouse, clipboard salin/potong/
  tempel, Enter submit, resize, tutup jendela bersih.
- Contoh nyata `contoh-raster-jowo/` (Absensi Lembur):
  ketik nama/tanggal/jam/upah, klik Simpen, validasi, tabel,
  total rupiah, muat ulang, hapus berkonfirmasi, data JSON.
- Keamanan fail-closed: `<script>`, atribut `on*`,
  `javascript:` (termasuk huruf besar/spasi), iframe/object/
  embed, CSS `url()`/`@import`/`expression()`, URL jauh,
  traversal `../` dan symlink keluar wadhah aset, perintah
  tidak terdaftar, dan pembaruan JSON rusak semuanya ditolak
  dengan pesan Indonesia; tidak ada tombol mati diam-diam.

## Bukti uji (VM Linux/Xvfb, bukan HP/PC Windows)

- `uji/raster_jowo_e2e.py` 66/66 lulus (framebuffer, clip,
  daerah kotor, golden PPM, frame 960x620 ±33 ms/frame
  termasuk mulai proses).
- `uji/platform_raster_e2e.py` 21 lulus (X11 cookie auth,
  piksel PutImage persis, mouse/ketik/resize/tutup/clipboard;
  kompile silang PE + impor user32/gdi32).
- `uji/renderer_raster_e2e.py` 40 lulus (klik/ketik contoh
  Absensi sampai JSON benar, kontrol lengkap, negatif
  fail-closed, API trapan lama tetap jalan).
- `uji/fuzz_raster_e2e.py` 939 lulus (fuzz parser HTML/CSS/
  font/gambar benih tetap, dokumen besar/dalam, angka CSS
  raksasa tidak runtuh, flex bersarang + saudara regresi).
- Suite relevan lawan binari final: 15 lulus, 8 gagal dari
  23 (raster/platform/renderer/fuzz, keamanan Hansip/FFI,
  registry, ownership, async inti, template bertipe, Laras,
  scripting, pool, kata17, lifetime lulus). Delapan gagal
  adalah pra-ada v0.34.0 yang sama: tembung_kunci,
  bebarengan, closure_async_send_sync, cli (pty), proyek,
  windows_proses, trapan, webkit_trapan.
- Bootstrap dari ekstraksi bersih source: gen2=gen3=gen4
  byte-identik (SHA-256 60618fdb...), jebakan
  rustc/cargo/cc/gcc/clang/as/ld tidak pernah terpanggil.
- Soak Laras worker=4: glowing 205.743 permintaan 0 galat
  (RSS 51,5 ke 64,9 MiB), Ruang Jowo 98.769 permintaan
  0 galat (RSS 138,7 ke 139,8 MiB, login 10 akun).
- Benchmark sanitas inti sesi sama 20 sambungan: halo
  22.992 rps (85% Axum 27.001), JSON 21.648 (76% Axum
  28.484), template 19.831 (86% Axum 23.089); RSS server
  inti 20,0 MiB lawan Axum 6,7 MiB. Belum paritas Rust.
- Contoh raster RSS ±21 MiB di Xvfb; frame 960x620
  ±33 ms/frame termasuk mulai proses di suite raster.

## IDE: jujur belum raster

IDE HTML/CSS **belum** memakai renderer raster. Logika
tampilan IDE adalah JavaScript 71,8 KB (DOM dinamis,
pewarnaan innerHTML, modal, polling) yang tidak punya
padanan di kontrak raster v0.35, dan ikon SVG belum
dirender. IDE tetap HTML/CSS via WebKit/WebView2 plus native
GTK/Win32; tidak ada mode/tombol raster palsu. Crash flex
bersarang yang ditemukan audit IDE sudah diperbaiki dan
diregresi, tetapi itu belum membuat IDE layak diklaim raster.

## Batas yang belum terbukti

- belum terbukti di HP Redmi A5 (Ubuntu/Debian proot),
   maupun PC Windows sungguhan; bukti platform
  Windows baru kompile silang PE + pemeriksaan impor
  (Wine tidak tersedia di VM ini), aarch64 baru kompile
  silang (qemu tidak tersedia di VM ini).
- Bukan browser: situs internet, JavaScript, SVG, grid,
  animasi/transition, dan font monospace belum didukung;
  subset persisnya di dokumentasi bab 29.
- Aset contoh tetap folder terpisah di samping binari, belum
  ditanam; font raster harus ditemukan runtime lewat
  `pustaka/` di samping `jowo` (paket menyertakannya).
- Temuan audit keamanan sedang/rendah B-01..B-08 dan
  C-01..C-05 dari v0.32.0 belum diperbaiki; bukan klaim aman
  mutlak atau audit independen.
- Suite pra-ada v0.34.0 yang masih gagal disebut apa adanya
  di laporan rilis; bukan regresi v0.35.0 bila sama persis.
- Perbaikan 403 asal Laras di HP belum terbukti beres di HP.

## Pasang dan uji di Ubuntu HP

```bash
bash pasang-jowo-0.35.0.sh && bash uji-jowo-0.35.0.sh
```

Bootstrap dari source di HP:

```bash
bash bootstrap-jowo-0.35.0.sh
```

`absensi-raster.exe` (GUI Win32, tanpa WebView2) dan
`jowo.exe --version` dari konsol Windows.

## Migrasi

Tidak ada perubahan kata kunci. API trapan lama tetap jalan.
Program raster baru memakai lima deklarasi `*_raster` di atas
dan tidak boleh memakai `<script>`/`onclick`/`javascript:`.
