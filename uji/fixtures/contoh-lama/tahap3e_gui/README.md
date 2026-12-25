# Contoh Tahap 3E: GUI

> **Fixture historis** untuk uji regresi, bukan contoh
> pengguna sekarang. Contoh pengguna ada di `contoh/`.

Contoh ini membuktikan modul `gui` jalan di backend asli Jowo
v0.10.0 (Tahap 3E) tanpa `rustc`: logikanya kode Jowo di
`pustaka/gui/asli.jowo` (GTK3 Linux) dan
`pustaka/gui/asli_windows.jowo` (Win32 Windows), di atas pustaka
sistem. API publiknya sama persis dengan backend Rust.

Program deterministik dan berhenti sendiri: membuka jendela,
timer 300 ms mengklik tombol dari program, memeriksa
isian/centhang/pilihan/angka/bilah maju/tabel/tab/id tidak ada,
mencetak `HASIL: LULUS` atau `HASIL: GAGAL ...`, lalu menutup
jendelanya sendiri. Tidak menunggu klik manusia.

Linux (perlu layar dan GTK3; di HP Linux ARM64 perlu desktop):

```bash
jowo --backend=asli -o tahap3e_gui contoh/tahap3e_gui/utama.jowo
./tahap3e_gui
```

Windows (kompile dari Linux, atau di Windows dengan
`jowo.exe` + `pustaka/` satu versi, tanpa Rust):

```bash
jowo --backend=asli --target x86_64-pc-windows-gnu -o tahap3e_gui.exe contoh/tahap3e_gui/utama.jowo
```

lalu jalankan `tahap3e_gui.exe`; jendela muncul sebentar, lalu
program keluar sendiri. Hasil pemeriksaan tercetak ke konsol
bila dijalankan dari terminal/`JALANKAN.bat`.
