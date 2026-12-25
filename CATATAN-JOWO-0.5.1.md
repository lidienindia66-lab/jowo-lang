# Jowo v0.5.1 — Perbaikan FFI DLL Windows

> **Ringkasan:** Catatan rilis **Jowo v0.5.1** (19 Desember 2026),
> digantikan v0.5.2 untuk bug satuan batas waktu proses backend
> asli (`CATATAN-JOWO-0.5.2.md`). Isi utama: perbaikan bug FFI DLL Windows —
> `sqlite3.dll` di samping `.exe` gagal dimuat di v0.5.0 karena tanda
> `LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR` tidak sah untuk nama DLL pendek
> (galat Windows 87); diperbaiki menjadi pencarian folder aplikasi +
> System32. Tidak ada perubahan sintaks/API. Status/batas: terbukti di
> VM/Wine/qemu (regresi backend PE 46/46, SHA paket OK); PC
> Windows sungguhan belum terbukti untuk v0.5.1. Paket v0.5.0 jangan
> dipakai lagi untuk FFI DLL pengguna. Rincian historis di bawah tidak
> diubah.

19 Desember 2026. Patch kecil di atas v0.5.0 Backend PE; tidak ada
perubahan sintaks atau API.

## Bug yang diperbaiki

Pemilik melaporkan di Windows: kompile backend asli berhasil dan
FFI mengeluarkan `42 9 true`, tetapi `sqlite3.dll` yang sudah ditaruh
di folder yang sama dengan `.exe` tetap gagal dimuat.

Sebabnya bukan nama berkas atau arsitektur. Runtime backend asli
memanggil `LoadLibraryExW` untuk DLL pengguna dengan tanda
2816 = `LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR` (256) +
`LOAD_LIBRARY_SEARCH_APPLICATION_DIR` (512) +
`LOAD_LIBRARY_SEARCH_SYSTEM32` (2048). Tanda `DLL_LOAD_DIR` hanya
sah bila nama DLL berupa dalan lengkap; untuk basename seperti
`sqlite3.dll` Windows/Wine menolaknya dengan galat 87
(`Invalid parameter`), sehingga DLL di samping `.exe` tidak pernah
sempat dicari.

## Perbaikan

- DLL pengguna: tanda 2560 =
  `LOAD_LIBRARY_SEARCH_APPLICATION_DIR | LOAD_LIBRARY_SEARCH_SYSTEM32`,
  jadi DLL di folder aplikasi (di samping `.exe`) dan System32 dicari.
- DLL sistem yang dikenal: tetap 2048 (System32 saja).
- Folder kerja tetap tidak dicari diam-diam.

## Bukti

- Direproduksi di Wine: `utama.exe` v0.5.0 + `sqlite3.dll` x64 resmi
  di folder yang sama gagal `Invalid parameter. (galat Windows 87)`.
- Sesudah perbaikan, program yang sama di Wine mengeluarkan
  `42 9 true`, `sqlite3.dll ketemu true`, `versi SQLite: 3.50.4`,
  `isi database: Arin 17`, dan `HASIL: LULUS`.
- Regresi baru `ffi-dll-pangguna-jejer-exe` di
  `uji/backend_pe_e2e.py` membangun DLL pengguna kecil, menaruhnya
  di samping `.exe`, lalu memuatnya lewat `ffi_bukak_pustaka` dan
  `njero dinamis`.

Belum terbukti: PC Windows sungguhan untuk
v0.5.1. Paket perbaikan Windows berisi `jowo.exe` v0.5.1 +
`pustaka/`, contoh `utama.exe`/`utama.jowo`, `sqlite3.dll` x64
resmi, dan `JALANKAN.bat` yang pause supaya hasil program konsol
bisa dibaca saat diklik.

## Paket penuh v0.5.1 (menggantikan paket v0.5.0)

Supaya tidak tertukar memakai paket v0.5.0 yang mengandung bug di
atas, rilis penuh v0.5.1 diterbitkan setara v0.5.0:

- `jowo-windows-amd64-v0.5.1.zip`
- `jowo-linux-x86_64-v0.5.1.zip`
- `jowo-aarch64-v0.5.1.zip`
- `jowo-0.5.1.deb` (ARM64, terpisah dari source)
- `jowo-0.5.1-source.zip`
  di samping `.exe` hasil kompile)
- `pasang-jowo-0.5.1.sh`, `uji-jowo-0.5.1.sh` (hanya untuk v0.5.1)
- `jowo-0.5.1-SHA256SUMS.txt`

Paket v0.5.0 tetap disimpan sebagai riwayat, tetapi jangan dipakai
lagi untuk kompile FFI DLL pengguna di Windows; pakai v0.5.1.
Kompiler di semua paket v0.5.1 dibangun dari source v0.5.1;
`binari/halo.exe` dan `binari/halo_windows.exe` di paket Windows
dibangun ulang dengan kompiler v0.5.1. Binari contoh lain tidak
dibangun ulang karena tidak memuat runtime PE FFI yang diperbaiki
(editor mengompile lewat `jowo`/`jowo.exe` di sampingnya, yang sudah
v0.5.1).

Bukti paket penuh v0.5.1 (dari ekstraksi bersih arsip final, VM):
`jowo --version` terbaca 0.5.1 di paket Linux x86_64, Windows
(Wine), aarch64 dan .deb (qemu-aarch64); uji Windows
`UJI-JOWO.bat` di Wine lulus termasuk kompile `sqlite.jowo`
backend asli dan memuat `sqlite3.dll` di samping `sqlite.exe`
(`42 9 true`, `sqlite3.dll ketemu true`, `versi SQLite: 3.50.4`,
`isi database: Arin 17`, `HASIL: LULUS`); regresi backend PE
46/46 lulus di Wine; `uji-jowo-0.5.1.sh` di paket Linux x86_64
18 lulus, 0 gagal, 1 dilewati (callback GTK tanpa layar);
source zip terbangun `cargo build --release` dan terbaca 0.5.1;
SHA-256 semua paket OK. Ini bukti VM/Wine/qemu, bukan HP,
PC Windows sungguhan.
