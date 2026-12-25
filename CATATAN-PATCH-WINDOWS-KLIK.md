# Catatan patch Windows siap klik — sesudah v0.2.0, belum rilis

> **Ringkasan (historis):** Catatan patch sumber sesudah **Jowo v0.2.0**
> (18 Desember 2026), **bukan catatan rilis dan bukan paket** — isinya
> kemudian terbit sebagai v0.2.1 (`CATATAN-JOWO-0.2.1.md`). Isi utama:
> sebab `halo.exe`/`browser_windows.exe` tampak langsung keluar saat
> diklik di Windows, perbaikan contoh siap klik dan dialog bahasa
> Indonesia, daftar berkas yang berubah, dan instruksi untuk koordinator
> paket. Status/batas saat patch dibuat: Wine/PC/WebView2
> Runtime sungguhan belum terbukti. Disimpan sebagai riwayat; untuk
> keadaan rilisnya baca catatan v0.2.1.

Bukan catatan rilis dan bukan paket: perubahan sumber sesudah
Jowo v0.2.0 menanggapi laporan pemilik 18 Desember 2026 di Windows
(`gui_jowo.exe` normal; `halo.exe` dan `browser_windows.exe`
langsung keluar saat diklik). Paket/zip v0.2.0 yang sudah terbit
**tidak diubah**. Apakah ini masuk patch/0.2.1 dan dengan nomor apa
keputusan koordinator rilis. Rincian perilaku di WINDOWS.md bagian
"Sesudah v0.2.0: contoh siap klik".

## Sebab dan perbaikan

- `halo.exe` dari `contoh/halo.jowo` adalah program konsol:
  mencetak tiga baris lalu selesai, jadi langsung keluar saat
  diklik itu perilaku benar, bukan crash. Contoh konsol
  dipertahankan untuk CLI/uji. Baru: `contoh/halo_windows/utama.jowo`
  menampilkan hasil yang sama (`Sugeng rawuh, donya!`, `Halo, Arin`,
  `10 + 32 = 42`) di jendela GUI native dengan tombol Tutup dan
  menunggu; hanya API `gui` yang jalan di Win32 dan GTK.
- `browser_windows.exe` berhenti karena Microsoft Edge WebView2
  Runtime Evergreen tidak ada (tidak dibundel; browser ini belum
  didukung di Windows), dulu hanya menulis stderr lalu `metu(1)`
  sehingga kelihatan hilang diam-diam. Sekarang semua kegagalan
  contoh browser (prasyarat, jendela, `bukak`, `mlaku`) menampilkan
  dialog Win32 bahasa Indonesia dulu — kebutuhan Runtime + URL
  resmi, `WebView2Loader.dll` di samping `.exe`, tanpa WebView2 Runtime belum
  didukung, detail teknis — baru keluar kode 1; stderr tetap untuk
  log.
- Satu-satunya penambahan API: `webview2.dialog_pesen(judhul, pesen)`
  (MessageBoxW modal OK/ikon galat; induk jendela browser bila masih
  hidup). Terpaksa, karena `gui`+`webview2` ditolak kompiler (dua
  putaran pesan Win32) sehingga `gui.dialog_pesen` tidak bisa
  dipakai program browser. Deklarasi `njero _webview2` 19 menjadi
  20; semantik/API lama tidak berubah. Karena kompiler memeriksa
  simbol native terhadap deklarasi pustaka, **binari `jowo` dan
  folder `pustaka/` patch wajib dibangun/dikirim satu versi** —
  kompiler v0.2.0 lama menolak pustaka baru ini dengan pesan jelas,
  dan sebaliknya program yang memakai `dialog_pesen` butuh kompiler
  patch.
- `gui_jowo.exe` normal di perangkat pengguna adalah bukti Win32 contoh itu di
  perangkat pengguna; bukan bukti browser, bukan PC Windows.

## Berkas sumber yang berubah

- Baru: `contoh/halo_windows/utama.jowo`,
  `screenshot/halo-jowo-linux-xvfb.png` (kode halo yang sama di
  GTK/Linux Xvfb, menunggu), berkas catatan ini.
- Diubah: `contoh/browser_windows/utama.jowo`,
  `pustaka/webview2/utama.jowo`, `native/webview2_windows.rs`,
  `WINDOWS.md`, `pustaka/README.md`, `uji/webview2_e2e.py`
  (20 deklarasi; Wine tanpa DLL/Runtime kini menunggu dialog,
  memotret, menutupnya dengan Enter XTEST, lalu memeriksa kode 1),
  `uji/windows_e2e.py` (kompile `halo_windows.exe` dan memeriksa ia
  menunggu di Wine+Xvfb).
- Tidak diubah: `contoh/halo.jowo`, semantik bahasa, API lama,
  paket v0.2.0, kasir.

## Yang perlu diubah koordinator bila membuat paket patch

Di skrip rilis (referensi `bangun-rilis.py` v0.2.0, jangan timpa
paket lama):

1. Allowlist contoh Windows: tambah folder `halo_windows` ke
   `CONTOH_WINDOWS_FOLDER`.
2. Binari Windows: tambah
   `("halo_windows", "contoh/halo_windows/utama.jowo", [])` dan
   salin `halo_windows.exe` ke `binari/` bersama `halo.exe`,
   `gui_jowo.exe`, `browser_windows.exe` + loader/lisensinya.
   `halo.exe` konsol tetap ada untuk PowerShell; yang diarahkan
   untuk diklik adalah `halo_windows.exe`/`gui_jowo.exe`.
3. `CARA-PAKAI-PAKET.md` Windows: bedakan tegas halo konsol
   (PowerShell) vs `halo_windows.exe` siap klik; browser butuh
   Runtime Evergreen, belum didukung  kegagalannya kini
   dialog bahasa Indonesia.
4. `CATATAN-WINDOWS.md` dan verifikasi rilis: sesuaikan daftar
   binari/contoh dan pemeriksaan isi zip; jangan pakai ulang
   binari/pustaka v0.2.0 untuk patch ini (lihat kewajiban satu
   versi di atas).
5. Dokumen yang menyebut `webview2` 19 API sebagai keadaan sekarang
   (README/SPESIFIKASI/KAMUS bila disentuh rilis) sesuaikan menjadi
   20 dengan riwayat 19 sampai v0.2.0; catatan rilis lama jangan
   ditulis ulang.

## Bukti dan batas saat patch dibuat

- Hansip aman, Rapikake `--priksa` dan Peling `--kenceng` bersih
  untuk contoh baru/diubah dan `pustaka/webview2/utama.jowo`.
- Cross-compile mingw lokal: `halo_windows.exe`,
  `browser_windows.exe` (+ loader/lisensi di sampingnya), dan
  `halo.exe` konsol menjadi PE32+ x86-64; browser mengimpor
  `MessageBoxW` dari USER32 dan memuat teks dialog Indonesianya.
- Linux: halo konsol mencetak tiga baris persis; kode
  `halo_windows` yang sama membuka jendela GTK di Xvfb, menampilkan
  tiga hasil + tombol Tutup, dan masih hidup sesudah 6 detik
  (screenshot di atas).
- **Belum terbukti:** Wine (tidak ada di VM saat itu; uji Wine sudah
  disiapkan, tinggal dijalankan), PC
  Windows, WebView2 Runtime/situs sungguhan. Jangan klaim browser
  jalan di perangkat pengguna.
