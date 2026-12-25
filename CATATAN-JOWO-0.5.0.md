# Catatan rilis Jowo v0.5.0 — Backend PE Windows

> **Ringkasan (historis):** Catatan rilis **Jowo v0.5.0** (19 Desember
> 2026), digantikan v0.5.1. Isi utama: backend asli Windows PE —
> mengompile `.jowo` menjadi `.exe` x86_64 tanpa Rust untuk subset inti,
> termasuk FFI DLL dan subset GUI Win32; backend bawaan tetap
> `--backend=rust` untuk semua fitur. Status/batas: bukti VM/Wine 9.0;
> PC Windows sungguhan, dan HP ARM64 belum terbukti saat itu;
> `layanan`/`webkit`/`webview2` ditolak jelas di backend asli Windows.
> Catatan: bug FFI DLL pengguna di rilis ini diperbaiki di v0.5.1
> (`CATATAN-JOWO-0.5.1.md`).

19 Desember 2026. Sesudah Jowo v0.4.0 Tahap 2A; paket v0.4.0 tidak
ditimpa dan jangan dicampur binari/`pustaka/` antarversi —
`jowo`/`jowo.exe` dan folder `pustaka/` wajib satu versi, skrip/paket
lama jangan dipakai untuk v0.5.0. Program lama tetap jalan dengan
backend bawaan.

Keputusan pemilik 19 Desember 2026 sesudah mencoba mengompile di
Windows dan masih diminta Rust: backend asli Windows PE dimajukan
sebelum Tahap 3. Hasilnya: **mengompile `.jowo` menjadi `.exe` tidak
lagi butuh Rust** untuk subset di bawah, termasuk dari `jowo.exe`
sendiri di Windows/Wine. Ini bukan lepas Rust utuh:
kompiler Jowo sendiri masih ditulis Rust, dan backend bawaan tetap
`--backend=rust` untuk semua fitur (di Windows tetap butuh rustc
toolchain gnu).

## Cara pakai

```sh
# Cross dari Linux:
jowo --backend=asli --target x86_64-pc-windows-gnu halo.jowo -o halo
# Di Windows (tanpa --target memilih PE):
jowo.exe --backend=asli halo.jowo -o halo
jowo.exe --backend=asli halo.jowo        # jalan langsung
```

`-o` tanpa ekstensi menjadi `.exe`. Editor Windows
(`jowo-editor.exe`) tombol Kompile/Lakokake memakai backend asli PE
ini tanpa memeriksa rustc; fitur yang belum pindah ditolak jelas di
panel keluaran.

## Yang ditulis kompiler sendiri

PE32+ x86_64: DOS/PE header, section `.text` RX, `.rdata` R
(rodata + import directory/ILT + `.pdata`/`.xdata` unwind),
`.data` RW (IAT + global), `.rsrc` R (ikon Jowo/`--ikon` + manifest
Common Controls 6), `.reloc` R (DIR64 untuk penunjuk deskriptor).
ASLR (dynamic base + high-entropy VA), NX, W^X (tidak ada section
W+X), subsystem console (3) atau GUI (2) bila subset gui dipakai,
timestamp nol dan keluaran deterministik byte-for-byte. Tanpa
`rustc`, compiler C, assembler, atau linker eksternal saat kompile
program pengguna. ABI Windows x64: RCX/RDX/R8/R9/XMM0-3, shadow
space 32 byte, argumen tumpukan, variadic float diduplikasi ke
register integer, callback Win32 dan WNDPROC mesin, unwind
`.pdata` untuk entry/fungsi/trampolin/WNDPROC.

## Subset yang lulus

- Bahasa inti sama seperti backend asli Linux: `utuh`, `pecahan`,
  `tulisan`, `dhaptar`, `peta`, `wangun`, `pamilih`, `asil`,
  `mbokmenawa`, generik, cekelan, modul berkas lokal, silihan.
- Argumen Unicode + spasi (`CommandLineToArgvW`), lingkungan tidak
  peka huruf besar/kecil, input/output console UTF-8, berkas
  teks/bita atomik, direktori, rename, hapus, stat, waktu/tanggal,
  tidur, acak aman (`BCryptGenRandom`), proses tanpa shell
  (`CreateProcessW`, kutip argumen Windows, pipe, timeout),
  socket TCP IPv4/localhost (Winsock).
- Galat runtime bahasa Jawa ke stderr kode keluar 101.
- FFI DLL: `njero "msvcrt.dll":` menjadi import table,
  `njero dinamis "kernel32.dll":` dimuat `LoadLibraryExW` saat
  panggilan pertama. Nama DLL hanya basename aman; DLL sistem
  dikenal hanya dari System32, DLL pengguna dari folder aplikasi +
  System32, tidak pernah folder kerja diam-diam
  (`SetDllDirectoryW("")` + flag pencarian aman). Tipe sama seperti
  FFI Linux, callback cekelan tombstone, Hansip denylist Windows
  (proses/shell, LoadLibrary/GetProcAddress, VirtualAlloc/Protect,
  injeksi, format-string Win32, alokasi heap mentah). Contoh
  `contoh/ffi_windows`; `sqlite3.dll` tidak dibundel — bila tidak
  ada di samping `.exe`/System32 contoh gagal jelas.
- GUI subset `nganggo gui` Win32: `jendela`, `judhul`, `tandha`,
  `isian`, `papan_tulisan`/`papan_kode`, `centhang`, `isine`,
  `atur_isi`, `dicenthang`, `nutul`, `katon`, `atur_katon`,
  `tombol`+callback klik, `sawise` timer, `pilihan`,
  `isian_angka`/`isine_angka`/`atur_angka`, `tandha_maju`/
  `atur_maju`/`majune`, `dialog_pesen`, `dialog_takon`, `fokus`,
  `atur_judhul_jendela`, `atur_ukuran`, `baris`/`kolom`/`gulung`
  (wadah tata letak vertikal sederhana), `gaya`/`pituduh`/
  `atur_ngembang` (diterima, tanpa efek visual subset ini),
  `mlaku`, `tutup`. Cukup untuk `contoh/halo_windows` dan editor
  kecil; **bukan** gui 158 API penuh.

## Yang ditolak jelas

`layanan` (kripto/WebSocket/OAuth2/SQLite/PostgreSQL), `webkit`,
`webview2`, bebarengan, gui di luar subset di atas (mis. kanvas,
tabel, gambar, menu, tab), FFI `.so` di target Windows dan `.dll`
di target Linux, target Windows selain `x86_64-pc-windows-gnu`
(MSVC/ARM64/32-bit). Penolakan tidak membuat `.exe` setengah jadi
dan tidak jatuh diam-diam ke backend rust.

## Bukti dan batas

Bukti VM/Wine 9.0: `uji/backend_pe_e2e.py` — korpus diferensial
22 kasus backend asli Linux vs PE di Wine, 5 galat runtime 101,
FFI DLL, proses, socket, argumen Unicode, GUI tombol callback +
timer di Xvfb, determinisme, struktur PE (objdump), PATH jebakan
rustc/cargo/cc/gcc/clang/as/ld/link/mingw/wine, dan `jowo.exe`
mengompile di Wine prefix tanpa `rustc.exe` lalu hasilnya jalan.
**PC Windows sungguhan belum terbukti** sampai pemilik
satu klik yang mengompile contoh, menjalankannya, dan menulis
`hasil\HASIL-UJI.txt` berisi `HASIL: LULUS` atau kegagalannya.
HP ARM64 untuk `.deb` v0.5.0 juga belum dilaporkan.
