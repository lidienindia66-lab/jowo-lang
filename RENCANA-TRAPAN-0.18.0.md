# Rencana implementasi modul `trapan` — Jowo v0.18.0

> **Arsip historis.** Dokumen kerja masa itu; isinya
> catatan perencanaan/pengukuran pada versinya, bukan
> petunjuk untuk Jowo sekarang. Keadaan sekarang ada di
> README.md dan dokumentasi/.

Status: dikerjakan sesudah Jowo v0.17.0 ditunjukkan. Paket v0.17.0 tidak
ditimpa. Nama modul final `trapan`; pengguna cukup menulis
`nganggo trapan`.

## Kontrak API publik (13 deklarasi)

Satu sumber kebenaran: `pustaka/trapan/utama.jowo`, blok
`njero _trapan:`. Ukuran jendela `utuh` (bukan `pecahan` lawas webkit).

```jowo
nganggo trapan

trapan.jendela(id, judhul, wadhah, jembar, dhuwur) -> kabeneran
trapan.ndhaptarake_prentah(id, jeneng, aksi) -> kabeneran
trapan.kirim_kadadeyan(id, jeneng, data_json) -> kabeneran
trapan.isi_tulisan(data, jeneng) -> tulisan
trapan.isi_utuh(data, jeneng) -> utuh
trapan.isi_pecahan(data, jeneng) -> pecahan
trapan.isi_kabeneran(data, jeneng) -> kabeneran
trapan.isi_json(data, jeneng) -> tulisan
trapan.galat_pungkasan() -> tulisan
trapan.kasedhiya() -> kabeneran
trapan.dialog_pesen(judhul, pesen) -> kabeneran
trapan.mlaku() -> kabeneran
trapan.tutup() -> kabeneran
```

- `aksi: deklarasi(tulisan) -> tulisan`, JSON masuk dan JSON keluar.
- Balasan `{"galat":"..."}` menolak Promise JavaScript.
- JavaScript hanya memakai `window.jowo.timbali(jeneng, data)` dan
  `window.jowo.rungokake(jeneng, deklarasi)`, sama seperti trapan Linux
  yang sudah terbukti.
- Nama perintah kosong/tidak sah ditolak (`salah`); mendaftarkan nama
  yang sama mengganti handler lama (perilaku Linux sekarang, disamakan
  di Windows).
- Id jendela mengikuti aturan trapan Linux: 1–63 aksara a-z, 0-9, `-`,
  `_`, diawali huruf kecil/angka. Di Windows v0.18.0 satu jendela
  trapan per proses (batas WebView2 sekarang, dinyatakan terus terang);
  jendela kedua gagal jelas dengan `galat_pungkasan()`.
- Kegagalan apa pun mengembalikan `salah` dan mengisi
  `galat_pungkasan()` bahasa Indonesia; contoh siap klik menampilkan
  `dialog_pesen`, tidak hilang diam-diam.

## Arsitektur

- Linux: simbol runtime `tp_*` di `pustaka/webkit/asli.jowo` di atas
  logika `wk_*` yang sudah terbukti (skema `trapan-jowo://`, CSP,
  jembatan hanya frame utama trapan). Cermin Rust oracle
  `__trapan_*` di `native/webkit_linux.rs`.
- Windows: mode trapan di runtime WebView2 yang ada
  (`pustaka/webview2/asli.jowo`, simbol `tp_*`), jendela Win32 tanpa
  toolbar, origin lokal sintetis, intercept `WebResourceRequested`
  fail-closed, `IsWebMessageEnabled` TRUE hanya jendela trapan,
  `AreHostObjectsAllowed` tetap FALSE, izin browser ditolak,
  popup/navigasi luar ditolak. Cermin Rust `__trapan_*` di
  `native/webview2_windows.rs`.
- Kompiler Jowo dan oracle Rust mengenal `trapan` sama persis:
  daftar modul, extension, callback perintah, kebutuhan runtime per
  target, loader WebView2 hanya untuk trapan/webview2 Windows yang
  benar-benar memanggil API, dead stripping backend platform lain.
- Kombinasi: `gui + trapan` dan `trapan + webview2` ditolak di
  Windows (dua putaran pesan Win32 / satu runtime WebView2);
  `trapan + webkit` di Windows dan `trapan + webview2` di Linux tetap
  gagal jelas karena modul khusus platformnya salah target. Di Linux
  `gui + trapan`/`webkit + trapan` berbagi GTK yang sama.
- API lama `webkit` (62) dan `webview2` (20) tidak berubah.

## Keamanan jembatan

- Hanya aset lokal folder aplikasi; halaman internet jauh tidak
  mendapat `window.jowo`.
- Perintah allowlist: hanya yang didaftarkan program Jowo; tidak ada
  API berkas/proses/jaringan generik lewat trapan.
- Traversal (termasuk persen-encoding), symlink keluar, berkas
  tersembunyi, aset > 32 MiB ditolak.
- CSP dan navigasi luar dibatasi; tanpa CDN.
- Pesan dan jawaban maksimum 256 KiB; JSON rusak, perintah tak
  dikenal, handler panic/galat, jawaban bukan JSON menolak Promise
  tanpa membuat aplikasi crash.
- Validasi data selalu di Jowo; izin sensitif hanya lewat perintah
  sempit milik aplikasi.

## Aset dan bundler

- Tahap wajib: folder aset seragam Linux/Windows (`index.html`,
  `gaya.css`, `utama.js`, …) di samping binari/paket aplikasi,
  ditemukan `wadhah_gawan("index.html")`.
- Tanam aset ke binari hanya bila aman dan terukur serta eksplisit;
  bila belum aman, bundler folder + paket aplikasi diselesaikan dan
  tanam aset dilaporkan sebagai sisa. Jangan klaim satu berkas.

## Contoh, dokumentasi, uji, paket

- `contoh/absensi_desktop` dipindah ke `nganggo trapan` (kode sama
  Linux/Windows), audit kosong/berisi 1180×760 dan 1024×640.
- Dokumentasi Indonesia: bab trapan baru, referensi modul/perintah,
  README, SPESIFIKASI/KAMUS, catatan rilis v0.18.0; jelaskan gui
  native vs trapan, berat RAM, proot, prasyarat WebKitGTK
  dan WebView2 Runtime.
- Suite permanen `uji/trapan_e2e.py` terdaftar di `uji/kabeh.py`;
  regresi tahap4a/4b/4c/4d/tahap5, lifetime_mir,
  closure_async_send_sync, drop_interior, optimasi, backend asli,
  FFI, webkit/webview2, editor, aarch64 trampolin, cargo.
- Bootstrap gen2 = gen3 byte-identik VM Linux x86_64 PATH jebakan
  bersih; editor Xvfb; editor aarch64 qemu bila sysroot ada.
- Paket pola v0.17.0 tanpa hex editor: .deb ARM64, source terpisah,
  pasang/uji versi sendiri, zip aarch64/Linux x86_64/Windows/uji
   SHA256SUMS. Versi naik selektif; riwayat tidak diubah.
- Bukti dilabeli jujur: VM/qemu/Wine/mock bukan HP/PC Windows.
  Trapan Windows tidak jalan tanpa WebView2 Runtime (WebView2 Runtime tidak
  ada); trapan Linux berat di proot.
