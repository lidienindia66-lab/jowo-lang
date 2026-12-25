# Catatan Rilis Jowo v0.36.0 — IDE Raster

> **Arsip historis rilis ini.** Angka dan sebutan di
> dalamnya catatan masa itu, bukan petunjuk atau klaim
> untuk Jowo sekarang. Keadaan sekarang ada di README.md.

Tanggal: 24 Desember 2026

Jowo v0.36.0 membuat **IDE Jowo memakai renderer raster
murni Jowo** sebagai mode Otomatis di Linux dan Windows:
HTML/CSS subset IDE (`ide-jowo/aset-raster/`, tanpa
JavaScript) digambar Jowo sendiri ke framebuffer piksel,
tanpa WebKit, tanpa WebView2, dan tanpa GTK pada mode
Raster itu sendiri. Tetap **nol Rust** untuk pengguna,
source, dan pembangunan rilis.

Paket ini cabang **Raster + fallback**: aset HTML/JS lama,
WebView2Loader, dan dependensi GTK tetap dikirim untuk
mode HTML/Native lama, jadi rilis ini **tidak** diklaim
lepas WebKit/GTK total. Yang terbukti tanpa
JS/WebKit/WebView2/GTK adalah mode Raster-nya sendiri
(aset tanpa JS, impor PE user32/gdi32, `ldd` editor Linux
tanpa libwebkit/libgtk untuk jalur raster).

## Yang baru

- IDE mode Raster lengkap: pohon proyek, tab kotor,
  Ctrl+S simpan ke disk, Ctrl+O/Ctrl+P buka berkas,
  Jalan/Bangun/Hansip dengan hasil piranti latar yang
  muncul sendiri lewat timer berkala renderer, dialog
  tema/bantuan/konfirmasi, Escape menutup dialog,
  konfirmasi tab kotor saat jendela ditutup (kait
  sebelum tutup bisa membatalkan), pembatas
  sidebar/panel bisa diseret, lima tema Hitam Perak,
  Teal Baja, Biru Profesional, Terang Bersih, Gelap,
  ikon vektor pada tombol, editor kode monospace
  DejaVuSansMono-Jowo.ttf beserta lisensinya.
- **Otomatis memilih Raster** di Linux dan Windows
  sesudah harness gerbang IDE raster lulus. Bila Raster
  gagal dibuka, dialog bahasa Indonesia tampil lalu
  Native cadangan dipakai dalam proses yang sama.
  Mode tersimpan lama `raster`/`native` dihormati;
  `html` tersimpan di HP/proot diganti Raster
  (pengaturan tidak diubah) supaya WebKit tidak dimuat.
- Renderer: API baru `trapan.ndhaptarake_timer_raster`,
  `trapan.ndhaptarake_kait_tutup_raster`, dan
  `trapan.tutup_raster`; `data-pencet` boleh daftar
  koma; pembatas panel `data-geser` dengan daerah
  tangkap ±7 px dan kejadian `geser` berisi delta;
  pembaruan `atribut` `style` dan `tutup`; tombol
  `data-ikon` + teks sebagai satu kelompok di tengah;
  flex item yang tumbuh/mulur di-layout ulang dengan
  ukuran final (`flex:1` textarea, anak persen, dan
  absolute relatif induk benar); `pre-wrap`/`pre-line`
  membungkus; pengukuran teks monospace memakai font
  mono. Kontrak lengkap di `dokumentasi/29-raster-jowo.md`.
- **Perbaikan bug startup IDE aarch64/proot v0.35.0**
  (jendela muncul sebentar lalu keluar 101, mode HTML
  dan native, config kosong): epilog trampolin callback
  aarch64 `ms_wates_bali_arm` memulihkan register
  cadangan batas tumpukan x26 ke nilai pemanggil C,
  bukan ke batas lama seperti x86 memulihkan rbx.
  Callback GTK/WebKit pertama kembali, callback kedua
  trap "panggilan deklarasi jero banget". Sekarang x26
  kembali ke batas lama dan pasangan tersimpan dibuang
  tanpa menimpanya; diregresi di
  `uji/aarch64_trampolin_e2e.py`.
- Startup IDE tidak hilang diam-diam: log startup
  ditulis di samping berkas pengaturan
  (`editor-startup.log`), penanda sesi yang keluar
  tidak normal membuat startup berikutnya memakai
  Raster/Native cadangan dengan pemberitahuan, dan
  deteksi proot disamakan dengan webkit (variabel
  berawalan `PROOT_` apa pun, TracerPid numerik).

## Bukti uji (VM Linux/Xvfb, bukan HP/PC Windows)

- Harness gerbang IDE raster
  (`uji-ide-raster-0.36.py --wajib`, editor hasil
  kompile seed v0.35.0): 1024x640 dan 1180x760,
  proyek besar deterministik 120 berkas + berkas
  5.000 baris interaktif ±1 detik, ketik penanda,
  Ctrl+S penanda persis di disk, Ctrl+P dialog lalu
  Escape, diam 10 detik tetap hidup, buka ulang,
  lima tema screenshot berbeda — semua lulus.
  RSS editor Raster ±26 MiB di Xvfb 1024x640.
- `uji/renderer_ide_e2e.py` 24/24 lulus;
  `uji/renderer_036_e2e.py` 11/11 lulus (timer, kait
  tutup batal/izin, geser ±7 px, Escape modal,
  pencet daftar koma, atribut style);
  `uji/renderer_raster_e2e.py` 41 lulus (Absensi);
  `uji/fuzz_raster_e2e.py` 939/939 lulus;
  `uji/raster_jowo_e2e.py` 66/66 lulus;
  `uji/platform_raster_e2e.py` 21 lulus.
- `uji/aarch64_trampolin_e2e.py` 3/3 lulus, 1 lewati
  (qemu-aarch64/xvfb-run tidak ada di VM ini; gerbang
  encoding trampolin tetap jalan).
- Bootstrap dari ekstraksi bersih source: gen2=gen3=gen4
  byte-identik (SHA-256 3cba0ead...), jebakan
  rustc/cargo/cc/gcc/clang/as/ld tidak pernah terpanggil.
- Suite relevan lawan binari final: 19 lulus, 6 gagal
  pra-ada (windows_proses, tembung_kunci, proyek, cli
  pty, bebarengan, closure_async_send_sync), 2 dilewati
  (webkit_trapan/trapan, libwebkit tidak ada di VM ini).
- Soak Laras worker=4: glowing 207.315 permintaan
  0 galat (RSS 50,1 ke 65,1 MiB), Ruang Jowo 101.563
  permintaan 0 galat (RSS 139,2 ke 140,0 MiB).
- Benchmark sanitas inti sesi sama: halo 23.872 rps,
  JSON 20.531, kaca 19.972; Axum sesi sama 26.958/
  27.194/25.697 rps. Belum paritas Rust.

## Batas yang belum terbukti

- belum terbukti di HP Redmi A5 (Ubuntu/Debian proot),
   maupun PC Windows sungguhan. Bukti
  platform Windows dan aarch64 pada VM ini baru
  kompile silang + pemeriksaan impor/encoding;
  Wine dan qemu tidak tersedia di VM ini, jadi editor
  Raster PE dan editor aarch64 belum dijalankan di
  sini. Perbaikan trampolin aarch64 di atas adalah
  akar yang terbukti dari pembacaan encoding dan
  regresi encoding, bukan bukti jalan di HP.
- Bukan browser: situs internet, JavaScript, dan SVG
  tetap tidak didukung renderer raster; subset
  persisnya di dokumentasi bab 29. Flex kolom wrap
  belum layout ulang sesudah grow.
- Aset IDE tetap folder terpisah di samping binari
  (`aset/` dan `aset-raster/`), belum ditanam; font
  raster ditemukan runtime lewat `pustaka/` di
  samping `jowo` (paket menyertakannya beserta
  lisensi DejaVu).
- Temuan audit keamanan sedang/rendah B-01..B-08 dan
  C-01..C-05 dari v0.32.0 belum diperbaiki; bukan
  klaim aman mutlak atau audit independen.
- Enam gagal suite pra-ada v0.35.0 yang masih sama
  (tembung_kunci, bebarengan, closure_async_send_sync,
  cli pty, proyek, windows_proses) dan dua dilewati
  (trapan, webkit_trapan) disebut apa adanya; bukan
  regresi v0.36.0.
- Perbaikan 403 asal Laras di HP belum terbukti beres
  di HP. Laras tetap framework di atas inti Jowo.
- Celah pra-ada backend asli: rujukan langsung ke
  hasil panggilan sementara bertipe tulisan besar
  (`&deklarasi()`) tidak dibebaskan arena sampai
  proses selesai; jalur IDE/renderer yang panas
  sudah mengikat nilai ke variabel lokal, tetapi
  program pengguna dengan pola itu dalam putaran
  panjang masih bisa kehabisan arena.

## Pasang dan uji di Ubuntu HP

```bash
bash pasang-jowo-0.36.0.sh && bash uji-jowo-0.36.0.sh
```

Bootstrap dari source di HP:

```bash
bash bootstrap-jowo-0.36.0.sh
```

jalankan `editor_jowo.exe` (mode Raster Win32, tanpa
WebView2) dan `jowo.exe --version` dari konsol
Windows. Bila IDE keluar tidak normal, log ada di
samping berkas pengaturan
(`~/.config/jowo/editor-startup.log` di Linux).

## Migrasi

Tidak ada perubahan kata kunci. Mode tersimpan lama
`otomatis` sekarang membuka Raster; `raster` dan
`native` tetap seperti pilihan; `html` di desktop
tetap HTML/CSS, di HP/proot diganti Raster dengan
pemberitahuan. API trapan lama tetap jalan.
