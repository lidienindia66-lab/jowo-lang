# Catatan rilis Jowo v0.2.2 — perluasan GUI umum

> **Ringkasan (historis):** Catatan rilis **Jowo v0.2.2** (18 Desember
> 2026), patch Windows + source saja. Isi utama: `gui` naik 156 menjadi
> 158 API (`gui.busak_kelas`, `gui.tombol_kapencet`), `gui.atur_isi`
> mendukung tombol, subset CSS Win32 bertambah; Win32 jalan 123/158.
> Status/batas: bukti cross-compile/Wine; PC sungguhan belum
> terbukti; paket Linux/.deb v0.2.2 tidak diterbitkan (terakhir v0.2.0
> saat itu); mengompile `.jowo` baru masih butuh `rustc`.

18 Desember 2026. Patch sesudah Jowo v0.2.1 untuk Kasir Jowo
Windows v1.1.0 (rupa mengikuti kasir Linux: sidebar, kartu, grid
produk slot). Paket v0.2.0/v0.2.1 yang sudah terbit tidak diubah;
jangan campur binari dan folder `pustaka/` antarversi — kompiler
memeriksa deklarasi native pustaka, jadi `jowo`/`jowo.exe` dan
`pustaka/` wajib satu versi.

## Yang baru

- **`gui` 156 menjadi 158 API.** `gui.busak_kelas(id, kelas)`
  melepas kelas CSS yang dipasang `atur_kelas` (idempoten, GTK
  dan Win32), dan `gui.tombol_kapencet()` membaca id tombol
  terakhir diklik supaya satu callback bersama bisa membedakan
  slot (grid/chip/keranjang berpaging). Win32 jalan **123/158**;
  35 sisa yang sama tetap gagal jelas.
- **`gui.atur_isi` kini mendukung tombol** di GTK dan Win32:
  tulisan tombol biasa bisa diganti sesudah dibuat (chip kategori
  dinamis), `gui.isine` membacanya kembali; untuk `tombol_ikon`
  yang diganti tooltip-nya.
- **Subset CSS Win32** untuk tombol/tandha memakai `border`,
  `border-bottom`, `border-color`, `border-radius`, dan
  `text-align` dari CSS yang sama dengan GTK (di GTK
  `text-align` dibaca runtime sendiri karena bukan properti
  GTK3, tanpa peringatan tema). Tanpa properti baru itu rupa
  lama persis.
- **GTK halaman tersembunyi**: widget yang disembunyikan
  `atur_katon(false)` sebelum `mlaku()` tidak lagi ikut
  menghitung ukuran jendela awal.

Sintaks dan API lama tidak berubah; program lama tetap jalan.
Rincian di WINDOWS.md bagian "Jowo v0.2.2".

## Paket v0.2.2

Mengikuti pola patch v0.2.1 (Windows + source):

- `jowo-windows-amd64-v0.2.2.zip` — `jowo.exe` +
  `jowo-editor.exe` + `pustaka/` satu versi di akar, contoh
  termasuk `halo_windows`, dan `binari/` berisi `halo.exe`
  (konsol), `halo_windows.exe` (siap klik), `gui_jowo.exe`,
  `browser_windows.exe` + loader/lisensinya.
- `jowo-0.2.2-source.zip` — source lengkap, terpisah.
- `jowo-0.2.2-SHA256SUMS.txt` di samping paket.

Paket Linux x86_64/aarch64 dan .deb v0.2.2 **tidak** diterbitkan
pada tahap ini; paket Linux/.deb terakhir tetap v0.2.0 dan jangan
dicampur pustakanya dengan v0.2.2. Source v0.2.2 bisa dibangun
sendiri di Linux.

Binari contoh siap klik tidak butuh Rust dan tidak butuh
`pustaka/` untuk dijalankan. Mengompile `.jowo` baru tetap butuh
`rustc` toolchain gnu; Jowo belum lepas Rust
(RENCANA-LEPAS-RUST.md).

## Batas

Bukti v0.2.2 adalah cross-compile dari Linux, uji runtime GUI,
dan Wine di Xvfb sesuai laporan rilisnya (termasuk Kasir Jowo
Windows v1.1.0 yang dikompile dengan kompiler ini); binari baru
belum terbukti di PC Windows sungguhan, browser tetap
belum didukung tanpa WebView2 Runtime dan belum terbukti dengan WebView2
Runtime/situs sungguhan. Batas lain v0.2.0/v0.2.1 (Win32 sisa 35
gagal jelas, `layanan` Windows belum ada, hex editor Linux)
tetap berlaku.
