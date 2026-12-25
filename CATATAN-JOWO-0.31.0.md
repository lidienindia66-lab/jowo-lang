# Catatan Jowo v0.31.0 — optimasi dalan panas

> **Arsip historis rilis ini.** Angka dan sebutan di
> dalamnya catatan masa itu, bukan petunjuk atau klaim
> untuk Jowo sekarang. Keadaan sekarang ada di README.md.

Rilis optimasi sesudah v0.30.0 (data template bertipe
penuh), menindaklanjuti target pengguna: secepat Rust,
benar-benar untuk proyek besar, dengan benchmark adil
sebagai bukti — bukan klaim. Tidak ada API baru yang
wajib dipelajari; kode Laras/Jowo v0.30.0 jalan tanpa
diubah. **Laras tetap hanya framework**; runtime async
dan optimasi umum milik inti Jowo. Hasilnya: Laras
template naik dari 10.740 ke **17.127 rps (86% Laravel
Rust** pada harness yang sama, dari 49%), halo 92%,
database 90%, dan CRUD/sesi/statis Laras **melewati**
Laravel Rust. **Belum secepat Rust** untuk template,
database, JSON, dan tunggu — angka jujurnya di bawah.

## Akar profil (diukur dulu, baru dioptimasi)

Profil v0.30.0 (ablasi + mikro, VM loopback) menemukan:

- **`sakubeng()` per permintaan ±24,5 µs.** Render
  bertipe/terkompile Laras membaca
  `LARAS_CITHAKAN_DINAMIS` dari lingkungan pada setiap
  permintaan, dan `lingkungan` runtime memindai seluruh
  environment (57 entri/8.572 byte di VM) byte-per-byte
  tanpa early-exit. Itu ±56% selisih CPU Laras /kaca
  lawan inti /kaca. Pembanding membaca environment
  sekali.
- **Metadata gerbang/template** dirangkai ulang per
  permintaan: kunci cache string 5 konkatenasi, lookup
  hash, baca jam tiap lookup (±5,8 µs gerbang+panas),
  dan konteks cithakan dibangun penuh (±2,5 µs, ±13
  alokasi json/dhaptar) walau flag template kosong.
- **Pool tumpukan fiber hanya 128/worker.** Tunggu
  1.000 sambungan/4 worker = 250 fiber/worker, separuh
  kena `mmap` 512 KiB + `mprotect` + `munmap`
  (~19 µs/pasang) per permintaan.
- **Escape HTML** memindai 3–5× lewat `ngandhut` naif
  lalu menyalin dalam: 1,43 µs/field tulisan bersih.
- **Rante konkatenasi** `s = s + a + b + c` menyalin
  seluruh isi `s` sekali per baris render (14,2 lawan
  8,0 µs/render pola append satu-satu).
- **Database**: `stat` berkas tiap checkout pool
  (~1,8 µs), hash FNV nama simbol 10–12×/query, hash
  FNV SQL tiap statement, pindai linear tabel tandha,
  `pid` dibaca berulang. Query Jowo 11,7 µs lawan C
  libsqlite3 3,5 µs; bukak/tutup menambah 8,8 µs.
- **Pecahan** diformat lewat jalur generik dhaptar
  byte: 838 ns lawan utuh 83 ns.

## Perubahan inti Jowo (bisa tanpa Laras)

- `lingkungan`/`sakubeng`: banding nama early-exit,
  panjang nilai hanya untuk entri yang ketemu;
  semantik persis sama (nilai kosong/tidak UTF-8 → "",
  entri tanpa `=` tidak cocok).
- Escape HTML satu pindai; tulisan bersih dikembalikan
  berbagi incref (mutasi dilindungi COW), yang kotor
  dirakit dari segmen dalam pindai yang sama. Byte-sama
  dengan jalur lama, dibuktikan korpus uji inti_cepat.
- Backend meratakan rante `s = s + a + b + ...` jadi
  append berurutan dengan `s` dipindah sekali; operand
  dievaluasi semua dulu (membaca `s` lama, trap
  meninggalkan `s` utuh), operand yang bisa mengubah
  `s` ditolak ke jalur umum lama.
- Pool tumpukan fiber 128 → 512/worker, menyusut
  perlahan (maks 16/detik) saat scheduler idle kembali
  ke 128, supaya RSS worker yang pernah burst surut.
- Pecahan integral |x| < 2^53 diformat lewat jalur
  utuh; nol/-0.0/NaN/tanpa-wates/non-integral tetap
  jalur generik persis lama (shortest-roundtrip dijaga).
- Database inti: cache identitas simbol FFI (kunci
  identitas objek literal, memegang incref), cache
  identitas statement SQLite, petunjuk slot pegangan,
  dan `stat` berkas DB berkala — paling lambat tiap 32
  checkout, bukan tiap checkout.
- Perbaikan bocor RSS (lihat Pengujian): intrinsik
  `epoch_dhetik` kini men-decref argumen tanggalnya.

## Perubahan Laras (framework saja)

- Keputusan `LARAS_CITHAKAN_DINAMIS` dan dalan kahanan
  dibaca **sekali per proses**, bukan per permintaan.
- Memo metadata dalan panas (rute ≤32 entri, cithakan,
  DB, cacah) di global modul privat; dibersihkan tiap
  pendaftaran write-through dan tiap priksa stamp
  berkas kahanan (paling kerap 1×/detik), jadi cadence
  perubahan dari proses lain sama seperti sebelumnya.
  Memo hanya metadata rute/konfig dan keputusan
  lingkungan — tidak pernah data permintaan, sesi,
  CSRF, atau pesan sekali.
- Konteks cithakan entheng: tanpa gabung JSON bila flag
  template tidak membutuhkan flash (atau flag kosong
  untuk jalur terkompile JSON); konteks yang memang
  dibutuhkan dibangun persis sama, termasuk escaping
  XSS, CSRF, sesi, flash, otorisasi.
- Contoh Ruang Jowo: angka benchmark v0.31.0 dan
  daftar Unduh Jowo v0.31.0.

## Perubahan semantik (jujur, disengaja)

- **Variabel lingkungan seumur proses.** Nilai seperti
  `LARAS_CITHAKAN_DINAMIS`/`LARAS_KAHANAN` dibaca
  sekali; mengubahnya sesudah server berjalan tidak
  mengubah perilaku proses yang sedang jalan. Mulai
  ulang server untuk nilai baru — cara kerja server
  pada umumnya.
- **Stat DB berkala ≤32 checkout.** Berkas database
  yang diganti dari luar proses bisa terlambat
  terdeteksi sampai pemeriksaan berkala berikutnya
  (paling lambat 32 checkout pool). Pemakaian normal
  lewat aplikasi sendiri tidak berubah.
- Selain itu semantik dijaga persis: isi respons
  benchmark identik byte-for-byte, escape byte-sama,
  fallback dinamis/JSON lama tetap ada berlabel.

## Benchmark ulang (harness/metode yang sama)

VM Ubuntu x86_64 loopback, 4 worker, generator sama,
HTTP/1.1 keep-alive, 20 sambungan (tunggu 1.000),
pemanasan 1 detik, ukur 3 detik, 3 putaran bergantian,
median, isi respons identik byte-for-byte, aplikasi
benchmark sama persis seperti v0.30.0. **Bukan HP
Redmi A5.** Beban VM antarjalan berbeda (jalan final
ini VM lebih sepi daripada jalan v0.30.0, jadi angka
mutlak semua server naik); yang sah adalah rasio
terhadap pembanding yang diukur ulang di jalan yang
sama, dan kolom v0.30.0 hanya untuk arah sebelum/
sesudah. Angka final dari binari final sesudah
perbaikan bocor RSS di bawah.

### Laras (framework) lawan Laravel, rps

| Skenario | Laras v0.31.0 | Laras v0.30.0 | Laravel Rust | Laravel PHP | % L.Rust |
|---|---:|---:|---:|---:|---:|
| Halo | 21.493 | 19.764 | 23.443 | 146 | 92% |
| JSON | 20.208 | 19.717 | 22.502 | 142 | 90% |
| Template/kaca | **17.127** | 10.740 | 19.879 | 147 | 86% |
| Database | 13.793 | 12.011 | 15.387 | 153 | 90% |
| CRUD | 3.610 | 2.795 | 3.254 | 106 | **111%** |
| Sesi | 4.745 | 4.205 | 1.936 | 152 | **245%** |
| Statis 4 KiB | 12.337 | 12.028 | 7.083 | 19.119 | **174%** |
| Tunggu 1.000 | 14.556 | 12.013 | 16.646 | 56 | 87% |

Seperti Rust untuk skenario apa: CRUD, sesi, dan
statis Laras **melewati** Laravel Rust; halo (92%),
JSON (90%), database (90%), template (86%), dan
tunggu (87%) **belum**. Terhadap Laravel PHP skenario
dinamis ±34–260× (statis nginx PHP menang). Grafik:
`grafik-0.31.html` di folder rilis.

### Jowo inti (tanpa Laras) lawan Axum/C, rps

| Skenario | Jowo inti v0.31.0 | v0.30.0 | Axum | C | % Axum |
|---|---:|---:|---:|---:|---:|
| Halo | 22.464 | 21.367 | 26.612 | 28.926 | 84% |
| JSON | 23.816 | 22.963 | 28.149 | 28.919 | 85% |
| Template | 19.954 | 17.915 | 26.259 | 27.169 | 76% |
| Database | 17.690 | 12.552 | 21.987 | 28.325 | 80% |
| CRUD | 4.216 | 3.303 | 604 | 12.487 | — |
| Sesi | 3.826 | 3.561 | 2.985 | 9.269 | 128% |
| Statis 4 KiB | 19.356 | 18.222 | 24.813 | 27.330 | 78% |
| Tunggu 1.000 | 14.852 | 13.401 | 18.366 | 18.476 | 81% |

Bahasa median ms: fib 25,3 lawan Rust 12,0; dhaptar
175,9 lawan 37,9; peta 617,6 lawan 448,3; alokasi
55,4 lawan 7,4; ceksum 205,2 lawan 178,8; tulisan
2,5 lawan 1,6. Kompile kecil 106 ms lawan rustc
1.804 ms, binari 49.520 byte lawan 4.523.672.

### Contoh glowing (produksi, 4 worker, 20 keep-alive)

Beranda **15.634 rps** (v0.30.0: 8.423, beban VM
beda), `/api/halo` 20.658, statistik async 7.492.

## Sisa selisih Rust (jujur)

Belum secepat Rust untuk template Laras (86% Laravel
Rust; inti kaca 19.954, sisa di jalur handler/
framework + render bersama), database (Laras 90%,
inti 80% Axum), tunggu (87%/81%), halo/JSON (84–92%),
dan alokasi/dhaptar/fib bahasa (alokasi ±7× Rust).
Langkah berikutnya yang masuk akal: render buffer
langsung/generator append, alokasi dhaptar/wangun,
jalur database inti lebih dalam, frame/rekursi —
atau audit keamanan/fuzzing/soak panjang. Pilihan
pengguna.

## Pengujian

- Suite baru: `inti_cepat_031` 0 gagal (escape korpus
  byte-sama, rante concat, pecahan), `laras_cepat_031`
  26/26 (memo, konteks entheng, mode pangembangan
  edit langsung), `db_cepat_031` 13 lulus (cache
  identitas/stat berkala).
- Laras 128/128, Laras async 44/44, Laras CLI 135,
  bertipe 42/42, scripting 113/113, pool 42/42, async
  inti 12/12, layanan async 17/17 (PostgreSQL dilewati:
  server/libpq tidak ada di VM), bersama 57/57,
  pecahan 7/7.
- Bootstrap gen1=gen2=gen3 byte-identik (SHA-256
  `2cb484c4…`), VM Linux x86_64; oracle `jowo-rust`
  dibangun ulang dari `src/asli.rs` v0.31.0.
- **Bocor RSS ditemukan dan diperbaiki sebelum
  paket.** Soak pertama (binari pra-perbaikan) RSS
  glowing naik 50,4 → 324,2 MiB dan Ruang Jowo
  157,3 → 331,3 MiB dalam 125 detik, linear per
  permintaan. Akar: `_meta_siyap` membaca jam tiap
  permintaan lewat `epoch_dhetik(wektu_saiki_utc())`
  dan intrinsik backend tidak men-decref argumen
  tanggalnya — satu blok tanggal bocor per
  permintaan Laras. Sesudah perbaikan + bootstrap
  ulang, benchmark dan soak diulang dengan binari
  final: soak glowing **1.414.795 permintaan, 0
  galat**, RSS 52,0 → 66,4 MiB dan datar sesudah
  pemanasan (65,3 → 66,4 MiB pada 4 putaran terakhir);
  soak Ruang Jowo **618.437 permintaan, 0 galat**,
  RSS 157,5 → 158,7 MiB, login 10 akun dan unduh
  dummy .sh/.zip lolos. Angka benchmark di atas dari
  binari final yang sama.
- Contoh Ruang Jowo angka final dipriksa ulang dari
  salinan bersih: priksa/bangun, migrasi+seed dua
  kali, login admin, `/benchmark` memuat 17.127,
  `/unduh` memuat skrip 0.31.0.
- Audit ekstraksi bersih, qemu aarch64, Wine/PE,
  source IDE tiga target, SHA — di laporan rilis.

## Berkas rilis dan perintah HP

Paket v0.31.0 lengkap tanpa menimpa v0.30.0, tanpa
hex editor: `jowo-0.31.0.deb`, `pasang-jowo-0.31.0.sh`,
`uji-jowo-0.31.0.sh`, `jowo-aarch64-v0.31.0.zip`,
`jowo-linux-x86_64-v0.31.0.zip`,
`jowo-windows-amd64-v0.31.0.zip`,
`jowo-0.31.0-source.zip`, `ide-jowo-source-v0.31.0.zip`,
`contoh-jowo-v0.31.0.zip` (termasuk `contoh-ruang-jowo/`
dengan folder `unduhan/` hanya README),
`jowo-0.31.0-SHA256SUMS.txt`. Skrip pasang/uji hanya
untuk v0.31.0; jangan pakai skrip 0.30.0 untuk 0.31.0.

Ubuntu HP (siap salin-tempel, dari folder berisi .deb
dan kedua skrip):

```bash
bash pasang-jowo-0.31.0.sh && bash uji-jowo-0.31.0.sh
```

## Bukti dan batas

Bukti rilis ini: VM x86_64 loopback (suite, benchmark,
soak+RSS, bootstrap), qemu aarch64, dan Wine/PE untuk
paket. **Belum terbukti**: HP Redmi A5 pengguna,
PC Windows, internet publik,
Let's Encrypt produksi, PostgreSQL bersama pada rilis
ini, benchmark HP aarch64, soak berhari-hari/audit
independen. Contoh Ruang Jowo siap deploy tetapi
belum online; publikasi membutuhkan domain dan server
pengguna.
