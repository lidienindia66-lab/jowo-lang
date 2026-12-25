# Catatan Rilis Jowo v0.37.0 — Celah Pra-Ada Diperbaiki

Tanggal: 24 Desember 2026

Jowo v0.37.0 memperbaiki celah suite pra-ada yang
kehilangan jalan keluar `--backend=rust` sejak v0.34.0.
Tetap **nol Rust** untuk pengguna, source, dan
pembangunan rilis. Kata kunci tidak diganti, Laras tetap
framework, IDE Raster v0.36.0 dan perbaikan startup
aarch64 tetap utuh.

## Yang diperbaiki

- **Salin mutasi interior tidak lagi ambruk saat jalan.**
  Akarnya `salinan(atom_utuh)`: Hansip menganggap
  `atom_utuh` BisaSalin sebagai rujukan bersama, tetapi
  backend memberi deskriptor interior sehingga salin
  runtime meledak. Sekarang `atom_utuh` subkind bersama:
  salinan berbagi sungguhan (mutasi terlihat di semua
  alias, termasuk lewat `salinan(wangun)` dan dhaptar),
  perangan skalar wangun tetap COW. `salinan(kothak/
  tandha_atom)` tetap ditolak Hansip dengan Ndandani.
  `stress-async` dan contoh gabungan resmi jalan.
- **Inferensi `katon`/`katon_bareng`.** Konstruktor
  `gawe_bareng`/`gawe_saluran` kini memberi tipe isi ke
  unifikasi; contoh bebarengan resmi dan
  `bisabareng-positif-asli` lulus tanpa turbofish manual.
- **Perangan `tikel` modul tulisan migrasi.** Tuple
  sasaran panggilan efektif tertukar di dua tempat
  backend; deklarasi modul sebagai nilai sekarang jalan
  (termasuk modul async). `tembung_kunci` penuh.
- **REPL Ctrl-C/Ctrl-D.** Dua bug sungguhan: catatan
  SIGINT di prompt tidak pernah dikonsumsi (loop
  menyemburkan pesan Ctrl-C tanpa henti), dan Ctrl-C
  saat program anak muter tidak membunuh anak (grup
  proses sendiri). Sekarang Ctrl-C membatalkan baris/
  program, sesi tidak berubah, Ctrl-D keluar kode 0.
- **`nulis` atomik per baris.** Isian banyak dievaluasi
  semua dulu (termasuk `ngenteni`), digabung, lalu satu
  write; baris tugas async tidak lagi disisipi di
  tengah. Urutan antarbaris tetap tak ditentukan.
- **Kebocoran arena `&temporer`.** Pinjam sementara
  eksplisit (`&panggilan()`) menyimpan nilai heap ke
  slot rangka yang tidak pernah di-decref; tiap eksekusi
  bocor satu rujukan sampai proses selesai. Ini juga
  akar kenaikan RSS per perintah dialog IDE (jalur parse
  renderer penuh pola itu). Sekarang nilai temporer
  dimiliki slotnya dan di-decref saat slot ditimpa atau
  deklarasi kembali. Reproduksi 2.000 putaran tulisan
  128 KiB: RSS 281,5–635,0 MiB menjadi ±13,8 MiB.
- **Uji basi diselaraskan tanpa dilemahkan.** Assert
  versi cli/kata17/IDE kini dinamis dari source/binari
  (bump lupa satu tempat tetap gagal;
  `JOWO_VERSI_DIKAREPAKE` mengunci rilis), assert
  `backend = asli` proyek mengikuti keluaran bangun
  nyata, probe windows_proses mengikuti
  `logika.golek_jowo_dalan` editor sekarang.

## Bukti uji (VM Linux/Xvfb, bukan HP/PC Windows)

- Suite celah: bebarengan 45/45, closure_async_send_sync
  76/76, tembung_kunci 30/30, cli KABEH LULUS (81 OK,
  termasuk 3 kasus pty Ctrl-C/Ctrl-D), proyek KABEH
  LULUS, kata17 60/60, ide_jowo_0210 69/69,
  windows_proses 9/9 (Wine dilewati berlabel).
- Keamanan Hansip/FFI A-01..A-10 tetap 126/126,
  ownership 54/54, drop_interior 69/69, async_inti
  14/14, renderer_ide 24/24.
- Bootstrap, soak, audit paket/ekstraksi bersih, dan
  angka final ada di HASIL-UJI-0.37.md folder rilis.

## Batas yang belum terbukti

- Belum terbukti di HP Redmi A5 (Ubuntu/Debian proot),
   maupun PC Windows sungguhan. qemu-aarch64
  dan Wine tidak tersedia di VM ini; aarch64/PE baru
  kompile silang + pemeriksaan impor/encoding.
- Temuan audit keamanan sedang/rendah B-01..B-08 dan
  C-01..C-05 dari v0.32.0 belum diperbaiki; bukan klaim
  aman mutlak atau audit independen.
- Perbaikan 403 asal Laras di HP belum terbukti beres
  di HP. Deklarasi umum sebagai nilai masih ditolak
  Hansip (batas pra-ada terpisah). Drop `&temporer`
  terjadi saat slot ditimpa atau deklarasi kembali,
  bukan akhir pernyataan.
- Aset IDE tetap folder terpisah di samping binari,
  belum ditanam. Bukan browser: situs internet,
  JavaScript, dan SVG tidak didukung renderer raster.

## Pasang dan uji di Ubuntu HP

```bash
bash pasang-jowo-0.37.0.sh && bash uji-jowo-0.37.0.sh
```

Bootstrap dari source di HP:

```bash
bash bootstrap-jowo-0.37.0.sh
```

jalankan `editor_jowo.exe` (mode Raster Win32, tanpa
WebView2) dan `jowo.exe --version` dari konsol Windows.

## Migrasi

Tidak ada perubahan kata kunci. `nulis` isian banyak
kini mengevaluasi semua isian sebelum barisnya tampil
(seperti `print`/`println!`); efek samping isian tidak
lagi bersisip dengan keluaran tugas lain di tengah
baris. Mode IDE tersimpan lama tetap dihormati seperti
v0.36.0.
