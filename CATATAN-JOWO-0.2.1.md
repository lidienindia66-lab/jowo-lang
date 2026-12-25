# Catatan rilis Jowo v0.2.1 — contoh Windows siap klik

> **Ringkasan (historis):** Catatan rilis **Jowo v0.2.1** (18 Desember
> 2026), patch Windows + source saja. Isi utama: contoh Windows siap
> klik `halo_windows.exe` yang menunggu (program konsol `halo.exe`
> memang langsung selesai), dan dialog bahasa Indonesia bila WebView2
> Runtime tidak ada; satu API baru `webview2.dialog_pesen` (19 menjadi
> 20). Status/batas: bukti cross-compile VM/Wine; binari baru belum
> terbukti di PC; browser belum didukung tanpa WebView2 Runtime.

18 Desember 2026. Patch kecil sesudah Jowo v0.2.0, menanggapi laporan
pemilik dari HP-nya: `gui_jowo.exe` jalan normal,
sedangkan `halo.exe` dan `browser_windows.exe` langsung keluar begitu
diklik. Paket v0.2.0 yang sudah terbit tidak diubah; jangan campur
binari dan folder `pustaka/` antarversi.

## Sebab dan perbaikan

- **`halo.exe` memang program konsol** (`contoh/halo.jowo`): mencetak
  tiga baris lalu selesai, jadi jendela konsolnya ikut tutup saat
  diklik. Itu perilaku benar, bukan crash. Contoh konsol dipertahankan
  untuk PowerShell/terminal. Baru di v0.2.1:
  `contoh/halo_windows/utama.jowo` dan `binari/halo_windows.exe`
  menampilkan hasil yang sama di jendela GUI native dengan tombol
  **Tutup** dan menunggu sampai ditutup pengguna.
- **`browser_windows.exe` berhenti karena prasyaratnya tidak ada**:
  Microsoft Edge WebView2 Runtime Evergreen tidak terpasang (tidak
  dibundel Jowo; browser ini **belum didukung tanpa WebView2 Runtime**). Dulu
  kegagalan itu hanya ditulis ke stderr lalu keluar kode 1, sehingga
  dari klik kelihatan hilang diam-diam. Sekarang semua kegagalan
  contoh browser menampilkan **dialog Win32 bahasa Indonesia** dulu —
  kebutuhan Runtime dan URL resminya, `WebView2Loader.dll` di samping
  `.exe`, tanpa WebView2 Runtime belum didukung, detail teknis — baru keluar kode 1.
- Satu-satunya penambahan API: **`webview2.dialog_pesen(judhul,
  pesen)`** (MessageBoxW modal), deklarasi `webview2` 19 menjadi 20.
  Terpaksa, karena `gui`+`webview2` ditolak kompiler (dua putaran
  pesan Win32). Sintaks dan API lama tidak berubah.
- `gui_jowo.exe` normal di perangkat pengguna adalah bukti Win32 contoh itu di
  perangkat pengguna; bukan bukti browser dan bukan PC Windows.

## Paket v0.2.1

Rilis patch ini diterbitkan sebagai paket Windows dan source:

- `jowo-windows-amd64-v0.2.1.zip` — `jowo.exe` + `jowo-editor.exe` +
  `pustaka/` satu versi di akar, contoh termasuk `halo_windows`, dan
  `binari/` berisi `halo.exe` (konsol), `halo_windows.exe` (siap
  klik), `gui_jowo.exe`, `browser_windows.exe` + loader/lisensinya.
- `jowo-0.2.1-source.zip` — source lengkap, terpisah.
- `jowo-0.2.1-SHA256SUMS.txt` di samping paket.

Binari contoh siap klik tidak butuh Rust dan tidak butuh `pustaka/`
untuk dijalankan. Mengompile `.jowo` baru tetap butuh `rustc`
toolchain gnu; Jowo belum lepas Rust (RENCANA-LEPAS-RUST.md).

## Batas

Bukti v0.2.1 adalah cross-compile dari Linux dan uji di VM/Wine
sesuai laporan rilisnya; binari baru belum terbukti di PC
Windows sungguhan, browser tetap belum didukung tanpa WebView2 Runtime dan
belum terbukti dengan WebView2 Runtime/situs sungguhan. Batas lain
v0.2.0 (Win32 121/156, `layanan` Windows belum ada, hex editor
Linux) tetap berlaku.
