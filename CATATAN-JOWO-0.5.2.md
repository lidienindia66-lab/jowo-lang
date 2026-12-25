# Jowo v0.5.2 — Perbaikan Satuan Batas Waktu Proses Backend Asli

> **Ringkasan:** Catatan rilis **Jowo v0.5.2** (19 Desember 2026),
> versi yang berlaku sekarang. Isi utama: menyamakan satuan batas
> waktu `sistem.lakokake` pada runtime backend asli Linux dan PE
> Windows ke kontrak publik **detik**. Sebelumnya backend asli salah
> membaca nilai yang sama sebagai milidetik. Tidak ada perubahan
> sintaks atau API publik. Status/batas: bukti VM/Wine/qemu; HP
> ARM64, PC Windows sungguhan untuk v0.5.2 belum
> terbukti. Paket v0.5.1 jangan dipakai lagi untuk
> `sistem.lakokake` backend asli.

19 Desember 2026. Patch kecil di atas v0.5.1; tidak ada perubahan
sintaks atau API publik.

## Bug yang diperbaiki

Kontrak publik sejak awal adalah:

```jowo
sistem.lakokake(program, argumen, isian, wadhah, wates_detik, wates_bita)
```

- `wates_detik`: 1..3600 **detik**.
- `wates_bita`: 1024..16.777.216 byte per aliran keluaran.
- Hasil: kode keluar program, `128+sinyal` di Unix, `-2` bila batas
  waktu lewat, dan `-1` bila batas tidak sah atau program tidak bisa
  dijalankan.

Backend Rust sudah mengikuti kontrak itu. Runtime backend asli
Linux (x86_64/aarch64) dan PE Windows belum: parameter internalnya
bernama `wates_ms`, waktu berlalu dalam milidetik dibandingkan
langsung dengan nilai pengguna, dan pesan timeout menyebut `ms`.
Akibatnya nilai `1` yang seharusnya berarti 1 detik hanya memberi
waktu sekitar 1 milidetik di backend asli. Contoh
`contoh/runtime_asli/utama.jowo` dan uji PE lama bahkan menulis
`5000` untuk maksud 5 detik, dan contoh Linux menulis batas byte
`1000` yang berada di bawah minimum publik 1024.

Bukti sebelum perbaikan di VM: program yang menjalankan
`/bin/sleep 0.2` dengan batas `1` selesai kode `0` dalam sekitar
0,207 detik di backend Rust, tetapi langsung `-2` dalam sekitar
0,003 detik di backend asli dengan pesan `wates wektu 1 ms`.

## Perbaikan

- Runtime backend asli Linux dan PE sekarang menerima
  `wates_detik`, memvalidasi 1..3600 detik dan 1024..16.777.216
  byte, lalu mengonversi ke milidetik hanya di dalam runtime untuk
  polling/perbandingan waktu.
- Pesan timeout menyebut detik, misalnya
  `galat proses: wates wektu 1 detik ngliwati, proses dipateni`.
- Batas tidak sah ditolak `-1` dengan sebab di
  `sistem.galat_pungkasan()`, sama seperti backend Rust.
- Contoh `runtime_asli` diubah dari `5000, 1000` menjadi `5, 4096`.
- Uji PE diubah dari `5000` menjadi `5`.
- Dokumentasi bab 13 dan 15 tidak lagi memperingatkan beda satuan;
  keduanya menyatakan semua backend memakai detik.
- `sistem.lakokake_latar` tidak diubah: API proses latar itu hanya
  ada di backend Rust dan sudah memakai detik. Backend asli belum
  mempunyai proses latar. Editor juga sudah memakai detik.

## Migrasi yang wajib dibaca

Program backend asli lama yang menulis `5000` untuk maksud 5 detik
harus diubah menjadi `5`:

```jowo
# lama, hanya “benar” karena bug backend asli
iki kode = sistem.lakokake(program, argumen, "", "", 5000, 4096)

# v0.5.2, benar di semua backend
iki kode = sistem.lakokake(program, argumen, "", "", 5, 4096)
```

Nilai `5000` tidak dijalankan sebagai batas 5000 detik: kontrak sah
maksimum 3600 detik, jadi `5000` sekarang ditolak `-1`. Batas byte
di bawah 1024, misalnya `1000`, juga sekarang ditolak `-1` di
backend asli seperti di backend Rust.

## Regresi baru

- `uji/backend_asli_e2e.py` kasus `proses-wates-detik`: backend Rust
  dan asli menjalankan proses tidur 0,2 detik dengan batas 1 detik
  (harus selesai `0`), proses tidur 2 detik dengan batas 1 detik
  (harus `-2`), dan batas `0`, `3601`, byte `1023`, serta byte
  `16777217` (harus `-1`). Waktu jalan tiap backend diperiksa berada
  dalam toleransi yang membuktikan `1` berarti detik, bukan
  milidetik.
- `uji/backend_pe_e2e.py` kasus `proses-wates-detik`: PE di Wine
  menjalankan `cmd.exe` echo cepat dengan batas 1 detik, program
  tidur 2 detik dengan batas 1 detik (harus `-2` dan pesan menyebut
  detik), serta batas tidak sah yang sama (harus `-1`).

## Bukti pengujian

Di VM sesudah perbaikan:

- Program `/bin/sleep 0.2` dengan batas `1` selesai kode `0` dalam
  sekitar 0,206 detik di backend Rust dan 0,213 detik di backend
  asli.
- `uji/backend_asli_e2e.py`: **47 lulus, 0 gagal**, termasuk kasus
  baru `proses-wates-detik` dan aarch64 lewat qemu.
- `uji/backend_pe_e2e.py`: **47 lulus, 0 gagal** di Wine, termasuk
  kasus baru `proses-wates-detik`, FFI DLL pengguna di samping
  `.exe`, GUI subset, dan `jowo.exe` mengompile PE tanpa rustc.
- `uji/ffi_e2e.py`: **21 lulus, 0 gagal**.
- `uji/struktur_pustaka_e2e.py`: **43/43 lulus**.
- `cargo test --release`: **12/12 lulus**.
- Contoh `contoh/runtime_asli/utama.jowo` dikompile backend asli
  dan jalan sampai `runtime-rampung`.
- Dokumentasi: 55 berkas `.md`; tautan lokal yang dapat diperiksa
  tidak ada yang rusak (satu pola `](x)` di SPESIFIKASI adalah
  contoh kode, bukan tautan).

Ini bukan regresi penuh semua suite.

## Paket penuh v0.5.2

Paket v0.5.1 tidak ditimpa. Rilis penuh v0.5.2 setara pola v0.5.1:

- `jowo-windows-amd64-v0.5.2.zip`
- `jowo-linux-x86_64-v0.5.2.zip`
- `jowo-aarch64-v0.5.2.zip`
- `jowo-0.5.2.deb` (ARM64, terpisah dari source)
- `jowo-0.5.2-source.zip`
- `pasang-jowo-0.5.2.sh`, `uji-jowo-0.5.2.sh` (hanya untuk v0.5.2)
- `jowo-0.5.2-SHA256SUMS.txt`

Semua paket menyertakan dokumentasi bahasa Indonesia terbaru.
Verifikasi ekstraksi bersih arsip final di VM: SHA-256 6/6 OK;
`jowo --version` terbaca 0.5.2 di Linux x86_64, Windows (Wine),
aarch64 dan .deb (qemu-aarch64); contoh halo backend asli jalan di
Linux, Windows/Wine, dan aarch64/qemu; `UJI-JOWO.bat` dari folder
ber-spasi di Wine berakhir `HASIL: LULUS` termasuk SQLite 3.50.4
dan uji proses timeout `-2`; `uji-jowo-0.5.2.sh` dari zip Linux
bersih **19 lulus, 0 gagal, 1 dilewati** (callback GTK tanpa
layar); simulasi `pasang-jowo-0.5.2.sh` di HOME sementara berakhir
`HASIL: LULUS` dengan versi terbukti lewat qemu; source zip bersih
terbangun `cargo build --release` dan terbaca 0.5.2.
Binari `jowo`/`jowo.exe` dan folder `pustaka/` wajib satu versi
v0.5.2; jangan mencampur dengan v0.5.1.

## Cara menguji



2. Klik dua kali `UJI-JOWO.bat`.
3. Jendela berhenti dengan `pause`; hasil yang diharapkan
   `HASIL: LULUS`, dan rincian ada di `hasil\HASIL-UJI.txt`.

HP Linux ARM64:

1. Taruh `jowo-0.5.2.deb` dan `pasang-jowo-0.5.2.sh` dalam folder
   yang sama.
2. Jalankan:

```bash
bash pasang-jowo-0.5.2.sh
bash uji-jowo-0.5.2.sh
```

Hasil yang diharapkan berakhir `HASIL: LULUS`.

## Batas bukti

Bukti rilis ini berasal dari VM, Wine, dan qemu-aarch64. Itu bukan
bukti HP ARM64 sungguhan, perangkat pengguna, atau PC Windows
sungguhan untuk v0.5.2. Kompiler Jowo sendiri masih Rust, backend
asli tetap subset, `layanan` tetap belum didukung di
Windows/backend asli, dan GUI backend asli tetap subset Win32.
