# Jowo v0.10.0 — Tahap 3E: GUI/WebKit/WebView2 Pindah

> **Ringkasan:** Catatan rilis **Jowo v0.10.0** (19 Desember 2026),
> versi yang berlaku sekarang. Isi utama: Tahap 3E memindahkan
> modul terakhir Tahap 3 — **GUI dan WebKitGTK di Linux** serta
> **GUI Win32 dan WebView2 COM di Windows** — ke logika backend
> asli yang ditulis dalam Jowo. Dengan ini **Tahap 3 pustaka
> selesai** (3A data/JSON/tanggal/Unicode, 3B sistem/proses/media,
> 3C web/HTTP/TCP, 3D layanan, 3E GUI/WebKit/WebView2). Sintaks
> dan API publik tidak berubah. Ini **bukan** lepas Rust total:
> kompiler Jowo sendiri tetap Rust, backend Rust tetap bawaan dan
> fitur penuh, dan self-hosting/bootstrap kompiler belum
> dikerjakan. Bukti baru VM/Xvfb/Wine; HP ARM64 dan PC
> Windows, WebView2 Runtime/situs sungguhan, dan internet
> sungguhan untuk v0.10.0 belum terbukti.

19 Desember 2026. Rilis Tahap 3E di atas v0.9.0, atas pilihan
pemilik melanjutkan Tahap 3 pustaka pindah per modul sampai
selesai.

## Yang benar-benar pindah

Baseline API tidak berubah: deklarasi tetap satu sumber di
berkas pustaka — `gui` **158 API** di `pustaka/gui/utama.jowo`,
`webkit` **62 API** di `pustaka/webkit/utama.jowo`, dan
`webview2` **20 API** di `pustaka/webview2/utama.jowo`. Yang
berubah hanya badan backend aslinya, yang kini ditulis Jowo:

| Bagian | Logika backend asli (Jowo) | Baris | Pustaka sistem |
|---|---|---:|---|
| GUI Linux | `pustaka/gui/asli.jowo` | 5.458 | GTK3 |
| GUI Windows | `pustaka/gui/asli_windows.jowo` | 6.772 | Win32 |
| Browser Linux | `pustaka/webkit/asli.jowo` | 4.281 | WebKitGTK |
| Browser Windows | `pustaka/webview2/asli.jowo` | 1.808 | WebView2 COM |
| **Total** | | **18.319** | |

- GTK3, Win32, WebKitGTK, dan WebView2 COM tetap **pustaka
  sistem**; yang pindah adalah logika Jowo di atasnya. Mesin
  browser tidak dibuat sendiri: Linux memakai WebKitGTK,
  Windows memakai Microsoft Edge WebView2 Runtime.
- Di kompiler hanya tersisa primitif FFI/callback/trampolin
  kecil untuk menjembatani panggilan dan callback pustaka
  sistem. Tidak ada `unsafe` bebas untuk pengguna; deklarasi
  FFI pengguna tetap pagar Hansip yang sama seperti sebelumnya.
- Jalur backend asli untuk modul ini tidak memakai badan native
  Rust-nya (`native/gui_linux.rs`, `native/gui_windows.rs`,
  `native/webkit_linux.rs`, `native/webview2_windows.rs`).
  Backend Rust tetap memakai runtime native itu dengan perilaku
  lama, jadi tidak ada fitur yang turun demi migrasi.
- **35 API `gui` yang di backend Rust Windows gagal jelas kini
  diimplementasikan di backend asli Windows** (gambar, grafik,
  grid, edit sel tabel di tempat, popover, animasi, kanvas, dan
  kawan-kawannya). Backend Rust Windows tetap 123 dari 158 API
  dengan 35 gagal jelas; angka itu tidak berubah. Jadi untuk
  GUI Windows penuh, jalurnya sekarang backend asli PE, bukan
  backend Rust.
- TLS tidak dilemahkan dan tidak ada intersepsi MITM/CA khusus:
  verifikasi sertifikat WebKitGTK/WebView2 tetap bawaan pustaka
  sistemnya, sama seperti sebelumnya.

## Platform

- **Linux backend asli:** `nganggo gui` (GTK3) dan
  `nganggo webkit` (WebKitGTK) bisa dikompile `--backend=asli`
  tanpa `rustc`. Butuh pustaka sistem GTK3/WebKitGTK dan layar
  saat program GUI/browser dijalankan, sama seperti backend
  Rust.
- **Windows PE backend asli:** `nganggo gui` (Win32, 158 API
  termasuk 35 yang di backend Rust gagal jelas) dan
  `nganggo webview2` (WebView2 COM) bisa dikompile
  `--backend=asli` tanpa `rustc`, cross dari Linux maupun oleh
  `jowo.exe` di Windows. Loader `WebView2Loader.dll` disalin di
  samping `.exe` juga untuk backend asli, sama seperti backend
  Rust; Microsoft Edge WebView2 Evergreen Runtime tetap harus
  terpasang di Windows pengguna dan tidak dibundel.
- **Penolakan tetap jelas:** `webkit` di Windows ditolak dan
  diarahkan ke `webview2`; `webview2` di Linux ditolak dan
  diarahkan ke `webkit`; `gui` + `webview2` bersamaan ditolak
  (dua putaran pesan Win32). Hansip tetap tidak memeriksa
  target; penolakan terjadi saat kompile.
- Backend Rust tetap bawaan dan fitur penuh: Linux GTK 158 API,
  Windows Win32 123/158 dengan 35 gagal jelas, WebKit di Linux,
  WebView2 di Windows. Backend Rust tetap butuh `rustc` di mesin
  pengompile.

## Editor dan kasir

- Editor yang sama (`contoh/editor_jowo/utama.jowo`) kini
  dikompile backend asli di Linux dan PE Windows. Ukuran awal
  jendela editor diubah dari 960x700 menjadi **960x620** supaya
  muat di layar 1024x640.
- Screenshot bukti di `uji/bukti-tahap3e/`: editor Linux Xvfb
  dan editor Windows Wine pada 1180x760 dan 1024x640
  (`editor-linux-1180x760.png`, `editor-linux-1024x640.png`,
  `editor-windows-wine-1180x760.png`,
  `editor-windows-wine-1024x640.png`).
- Kasir Windows dikompile backend asli PE dan tampil di Wine
  (`kasir-windows-wine-1180x760.png`,
  `kasir-windows-wine-1024x640.png` di folder yang sama). Itu
  bukti Wine,  atau PC Windows.
- Contoh deterministik baru `contoh/tahap3e_gui/` lulus di Xvfb
  (Linux) dan di Wine (Windows) berhenti sendiri.

## Bukti uji

Hasil persis di VM ini:

- Suite Tahap 3E **23/23**, struktur pustaka **43/43** (pustaka
  kini **41 berkas `.jowo`**), Hansip **69/69**, typeck
  **94/94**, modul **40/40**, `gui_native` **61** pemeriksaan,
  `webview2` **52/52** (mock COM + Wine tanpa Runtime),
  `webkit_e2e` lulus, dan cargo test **12/12**.
- Contoh `contoh/tahap3e_gui/` lulus di Xvfb dan di Wine
  berhenti sendiri.
- WebKit lokal: `momot_html` + JavaScript + `asil_js` lulus di
  Xvfb (WebKitGTK 2.52.6 di VM ini). Itu halaman lokal, bukan
  situs internet sungguhan.
- Editor backend asli Linux dan PE tampil di Xvfb/Wine pada
  1180x760 dan 1024x640; kasir Windows backend asli PE tampil
  di Wine (screenshot di `uji/bukti-tahap3e/`).

## Yang belum terbukti

- **HP ARM64 sungguhan** untuk v0.10.0 belum dilaporkan,
  termasuk GUI/WebKit backend asli di proot HP.
- WebView2 tanpa Runtime tetap belum didukung karena Microsoft Edge WebView2
  Runtime tidak ada di sana; kegagalannya menampilkan dialog
  bahasa Indonesia, bukan hilang diam-diam.
- **PC Windows sungguhan** belum: bukti Windows baru
  cross-compile + Wine. **WebView2 Runtime dan situs sungguhan**
  belum pernah tampil; bukti `webview2` baru mock COM dan Wine
  tanpa Runtime. **Internet sungguhan** juga belum.
- Kompiler Jowo tetap Rust dan self-hosting/bootstrap (Tahap 4)
  belum dikerjakan, jadi ini bukan lepas Rust total. Backend
  Rust tetap bawaan/fitur penuh dan tetap butuh `rustc` saat
  mengompile.

## Paket dan cara pasang/uji

Nama paket mengikuti pola rilis sebelumnya (ukuran paket belum
disebut di catatan ini; menyusul bersama paketnya):

| Berkas | Untuk apa |
|---|---|
| `jowo-0.10.0.deb` | Linux ARM64 (HP Android dengan Ubuntu/Debian ARM64) |
| `pasang-jowo-0.10.0.sh` | Memasang .deb di atas tanpa root |
| `uji-jowo-0.10.0.sh` | Menguji pemasangan di HP |
| `jowo-aarch64-v0.10.0.zip` | Linux ARM64 bentuk zip (binari + source + contoh) |
| `jowo-linux-x86_64-v0.10.0.zip` | Linux x86_64 (PC/laptop Linux) |
| `jowo-windows-amd64-v0.10.0.zip` | Windows x86_64 (`jowo.exe`, `jowo-editor.exe`, `pustaka/`) |
| `jowo-0.10.0-source.zip` | Source saja, terpisah dari .deb |
| `jowo-0.10.0-SHA256SUMS.txt` | Sidik jari SHA-256 semua paket |

Binari `jowo`/`jowo.exe` dan folder `pustaka/` wajib satu versi
dan tetap bersama. Paket dan skrip v0.9.0 jangan dipakai untuk
v0.10.0; tiap skrip `pasang-jowo-<versi>.sh` hanya untuk .deb
versinya sendiri. Pemasangan di HP dan uji Windows untuk
v0.10.0 belum dilaporkan; cara pasangnya sama seperti
[README.md](README.md).
