# Catatan Jowo v0.18.0 — modul `trapan` lintas platform

Jowo v0.18.0 adalah rilis sesudah v0.17.0 Hansip lifetime/MIR,
closure/async, drop/interior, dan dead stripping. Isi rilis ini
satu tahap yang dipilih pengguna sesudah v0.17.0 ditunjukkan:
**modul `trapan`**, API aplikasi desktop lintas platform seperti
Tauri — tampilan HTML/CSS/JavaScript lokal, logika/backend
ditulis Jowo, mesin WebView milik sistem (GTK3 + WebKitGTK di
Linux, Win32 + Microsoft Edge WebView2 di Windows). Nama modul
final `trapan` dipilih pengguna; cukup menulis `nganggo trapan`,
kode yang sama persis untuk Linux dan Windows. GUI native
`nganggo gui` tetap pilihan ringan terpisah. Rencana dan kontrak
tahapnya ada di
[RENCANA-TRAPAN-0.18.0.md](RENCANA-TRAPAN-0.18.0.md), bab
belajarnya di
[dokumentasi/22-trapan-lintas-platform.md](dokumentasi/22-trapan-lintas-platform.md).
Catatan v0.17.0 tetap dipertahankan apa adanya:
[CATATAN-JOWO-0.17.0.md](CATATAN-JOWO-0.17.0.md).

Program lama tetap jalan: API `webkit` (62 deklarasi, Linux) dan
`webview2` (20 deklarasi, Windows) tidak berubah; `trapan`
adalah pintu lintas platform di atas keduanya, bukan pengganti
paksa. Contoh `contoh/absensi_desktop/` pindah dari
`nganggo webkit` ke `nganggo trapan` sebagai bukti kode yang
sama di kedua platform.

Paket pengguna tetap pola v0.15.1/v0.16.0/v0.17.0 **tanpa hex
editor**: cukup IDE Jowo berikon desktop dan `jowo` sebagai
inti, plus pendamping `jowo-ngarep` (kompatibilitas
`priksa`/`kompile`) dan `jowo-rust` (mode kompatibilitas
`--backend=rust`, tetap butuh rustc) yang dijelaskan terus
terang dan bukan permukaan utama. `.deb` dan source terpisah
menjadi dua berkas tersendiri, zip memuat versi pada namanya,
dan tiap skrip `pasang-jowo-<versi>.sh`/`uji-jowo-<versi>.sh`
hanya untuk paket versinya sendiri. Binari dan folder
`pustaka/` wajib satu versi dan tetap bersama; paket/skrip
v0.17.0 jangan dipakai untuk v0.18.0.

## Yang baru

### 1. Modul utama ke-9: `trapan` (13 deklarasi)

Satu sumber kebenaran: `pustaka/trapan/utama.jowo`, blok
`njero _trapan:`. Pustaka menjadi 42 berkas `.jowo`. Ukuran
jendela `utuh` (bukan `pecahan` lawas webkit).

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

- `aksi: deklarasi(tulisan) -> tulisan`, JSON masuk dan JSON
  keluar. Balasan `{"galat":"..."}` menolak Promise JavaScript.
- JavaScript hanya memakai `window.jowo.timbali(jeneng, data)`
  dan `window.jowo.rungokake(jeneng, deklarasi)`, sama seperti
  trapan Linux yang sudah terbukti.
- Nama perintah kosong/tidak sah ditolak (`salah`);
  mendaftarkan nama yang sama mengganti handler lama (perilaku
  Linux sekarang, disamakan di Windows).
- Id jendela mengikuti aturan trapan Linux: 1–63 aksara a-z,
  0-9, `-`, `_`, diawali huruf kecil/angka. Di Windows v0.18.0
  satu jendela trapan per proses (batas WebView2 sekarang,
  dinyatakan terus terang); jendela kedua gagal jelas dengan
  `galat_pungkasan()`.
- Kegagalan apa pun mengembalikan `salah` dan mengisi
  `galat_pungkasan()` bahasa Indonesia; contoh siap klik
  menampilkan `dialog_pesen`, tidak hilang diam-diam.
- Kombinasi: `gui + trapan` dan `trapan + webview2` ditolak di
  Windows (dua putaran pesan Win32 / satu runtime WebView2);
  `trapan + webkit` di Windows dan `trapan + webview2` di Linux
  tetap gagal jelas karena modul khusus platformnya salah
  target. Di Linux `gui + trapan`/`webkit + trapan` berbagi GTK
  yang sama.
- Impor tanpa panggilan tidak menyisipkan runtime trapan dan
  tidak menyalin `WebView2Loader.dll`; loader hanya untuk
  program trapan/webview2 Windows yang benar-benar memanggil
  API-nya.

### 2. Arsitektur dan lapisan, jujur

- Linux: simbol runtime `tp_*` di `pustaka/webkit/asli.jowo` di
  atas logika `wk_*` yang sudah terbukti (skema
  `trapan-jowo://`, CSP, jembatan hanya frame utama trapan)
  untuk backend asli; cermin Rust oracle `__trapan_*` di
  `native/webkit_linux.rs` untuk backend rust.
- Windows: mode trapan di runtime WebView2 yang ada
  (`pustaka/webview2/asli.jowo`, simbol `tp_*`), jendela Win32
  tanpa toolbar, origin lokal sintetis, intercept
  `WebResourceRequested` fail-closed, `IsWebMessageEnabled`
  TRUE hanya jendela trapan, `AreHostObjectsAllowed` tetap
  FALSE, izin browser ditolak, popup/navigasi luar ditolak;
  cermin Rust `__trapan_*` di `native/webview2_windows.rs`.
- Kompiler Jowo dan oracle Rust mengenal `trapan` sama persis:
  daftar modul, extension, callback perintah, kebutuhan runtime
  per target, dan dead stripping backend platform lain.
- Mesin browser tidak dibuat sendiri: WebKitGTK dan WebView2
  tetap pustaka sistem. TLS tidak dilemahkan, tidak ada
  MITM/CA khusus.

### 3. Keamanan jembatan

- Hanya aset lokal folder aplikasi; halaman internet jauh tidak
  mendapat `window.jowo`.
- Perintah allowlist: hanya yang didaftarkan program Jowo;
  tidak ada API berkas/proses/jaringan generik lewat trapan.
  Izin sensitif hanya lewat perintah sempit milik aplikasi,
  dan validasi data selalu di Jowo.
- Traversal (termasuk persen-encoding), symlink keluar, berkas
  tersembunyi, dan aset di atas 32 MiB ditolak. CSP dan
  navigasi luar dibatasi; tanpa CDN.
- Pesan dan jawaban maksimum 256 KiB; JSON rusak, perintah tak
  dikenal, handler panic/galat, dan jawaban bukan JSON menolak
  Promise tanpa membuat aplikasi crash.

### 4. Contoh `absensi_desktop` pindah ke `trapan`

`contoh/absensi_desktop/utama.jowo` kini `nganggo trapan`,
kode sama Linux/Windows: memeriksa `trapan.kasedhiya()` dulu,
kegagalan apa pun `nulis_galat` + `trapan.dialog_pesen` bahasa
Indonesia yang menjelaskan prasyarat WebKitGTK Linux / WebView2
Runtime+loader Windows, tanpa WebView2 Runtime belum didukung, dan proot
berat, lalu `metu(1)`. Handler `dhaptar`/`simpen`/`resikake`
memakai `trapan.isi_*`, validasi Jowo tetap, `{"galat":...}`
menolak Promise, dan `trapan.kirim_kadadeyan` mengirim kejadian
`kasimpen`. Jendela 960×620 supaya utuh di layar 1024×640;
keadaan kosong/berisi diaudit tanpa kontrol terpotong dan tanpa
CDN. Data tetap di jalur XDG/HOME Linux, dan memakai
`LOCALAPPDATA` bila `HOME` kosong supaya jalan di Windows tanpa
mengubah perilaku Linux. Aset tetap folder
(`index.html`/`gaya.css`/`utama.js`/`tandha.svg`) yang ditemukan
`wadhah_gawan("index.html")` — **belum ditanam ke binari**,
jangan klaim satu berkas. Bundler folder aset
`piranti/bundel-trapan.py` (ikut paket, butuh Python 3)
membungkus binari + aset (+ `WebView2Loader.dll` dan lisensinya
untuk `.exe`) menjadi satu folder/zip siap bagikan, menolak
aset tanpa `index.html`, berkas tersembunyi, symlink keluar, dan
aset tunggal di atas 32 MiB; aset tetap folder di samping
binari di dalam bundel itu.

### 5. Dokumentasi

- Bab baru
  [dokumentasi/22-trapan-lintas-platform.md](dokumentasi/22-trapan-lintas-platform.md):
  tujuan, prasyarat per platform di muka, kode lengkap + aset,
  cara menjalankan Linux dan Windows satu per satu, jembatan
  `timbali`/`rungokake` + `isi_*`, keamanan, galat umum,
  latihan, perbandingan `gui` native vs `trapan` vs
  `webkit`/`webview2` mentah, berat RAM, proot, dan
  batas satu jendela Windows v0.18.0.
- [dokumentasi/referensi-modul.md](dokumentasi/referensi-modul.md)
  naik ke v0.18.0, sembilan modul utama, bagian `trapan` dengan
  tabel 13 API persis kontrak; `webkit`/`webview2` diberi
  penunjuk ke `trapan`.
- [dokumentasi/referensi-perintah.md](dokumentasi/referensi-perintah.md),
  [dokumentasi/README.md](dokumentasi/README.md),
  [README.md](README.md), [SPESIFIKASI.md](SPESIFIKASI.md),
  [KAMUS.md](KAMUS.md), dan [pustaka/README.md](pustaka/README.md)
  diselaraskan ke v0.18.0 (modul ke-9, 42 berkas `.jowo`,
  istilah `trapan` dicatat ciptaan proyek). Riwayat versi lama
  tidak diubah.

## Prasyarat dan batas bukti

- Linux: desktop + layar + WebKitGTK 4.1 (`libwebkit2gtk-4.1-0`).
  Di proot HP trapan berat RAM dan lambat; `gui` native lebih
  ringan di sana.
- Windows x64: Microsoft Edge WebView2 Runtime Evergreen
  terpasang (tidak dibundel) + `WebView2Loader.dll` resmi di
  samping `.exe`. **Trapan Windows tidak jalan tanpa WebView2 Runtime**
  karena Runtime itu tidak ada di sana; kegagalannya dialog
  bahasa Indonesia, bukan hilang diam-diam.
- Windows v0.18.0 satu jendela trapan per proses; aset folder,
  belum ditanam ke binari.

## Hasil uji dan ukuran (VM Linux x86_64, 20 Desember 2026)

- Suite permanen baru `uji/trapan_e2e.py`: **96/96 lulus, 0
  gagal, 0 dilewati** (Linux Xvfb backend asli + rust, keamanan
  origin/allowlist/traversal/symlink/tersembunyi/aset besar,
  Windows PE + Wine tanpa Runtime + mock COM jembatan trapan;
  mock bukan bukti PC/Runtime).
- Regresi `uji/kabeh.py` penuh 78 suite: 67 lulus; 11 gagal
  awal ditindaklanjuti — suite basi diperbaiki (versi cli/rename,
  batas simpen_bita 64 MiB, vtable webview2 trapan, baseline
  proses) dan yang gagal karena Wine/mingw hilang sesudah VM
  diganti lulus sesudah alat kembali (tahap3b/3c/3e, njero,
  webview2 52/52, cli, bita, rename). Sisa merah yang diketahui
  dan bukan regresi trapan: `windows_proses_e2e` basi (fungsi
  editor `rustc_ana` sudah tidak ada sejak editor Tahap 4D),
  `backend_pe_e2e` GUI Wine timer tidak menutup jendela di Wine
  VM ini (program yang sama dari kompiler v0.17.0 juga begitu),
  dan `fuzz_kompiler` dua kasus rantai wangun 4000 melebihi
  batas 5 detik di VM ini (oracle v0.17.0 lebih lambat lagi).
- Perbaikan bug yang ditemukan suite: segfault trapan/webkit
  backend asli Linux (pra-ada di v0.17.0 di VM ini) diperbaiki
  alignment panggilan C dinamis; `wadhah_gawan`/`dalan_gawan`
  kini didukung backend asli; handler perintah yang trap
  (mis. overflow) menolak Promise, tidak mematikan aplikasi;
  shadow space Windows pada alignment dinamis diperbaiki
  sesudah regresi PE ketahuan suite.
- Bantuan IDE: menu **Bantuan > Bantuan / Tentang Jowo** kini
  berisi cerita kenapa Jowo dibuat (Jawascript -> Wojo ->
  Jowo, slogan, Hansip, petunjuk mulai belajar, versi IDE);
  dialog pesan Linux digulir dengan batas lebar aksara supaya
  teks panjang tidak tampak kosong. Regresi isi bantuan ada di
  `uji/editor_e2e.py` (199 pemeriksaan lulus, Xvfb).
- Bootstrap gen2=gen3 byte-identik VM Linux x86_64:
  7.976.320 byte, SHA-256
  `3f8489070fa2772ce542b3df8cd7936d6c7c9327b28d2539d351e541bad9acdb`.
  Editor x86_64 Xvfb dan editor Windows Wine lulus suite;
  editor aarch64 belum tampil qemu di VM ini (sysroot GTK
  tidak ada), binarinya terkompile.
- Ukuran binari: kompiler `jowo` x86_64 7.976.320 B, aarch64
  14.636.416 B, Windows 8.320.000 B; editor x86_64 712.560 B,
  aarch64 1.204.080 B, Windows 971.776 B; contoh absensi
  trapan backend asli Linux 560.168 B, Windows 501.760 B
  (+ loader di samping .exe).
- Paket rilis v0.18.0: `jowo-0.18.0.deb` ARM64, source
  terpisah `jowo-0.18.0-source.zip`, zip source IDE tersendiri
  `ide-jowo-source-v0.18.0.zip` (source persis binari rilis +
  README perintah kompile; teruji dikompile dari ekstraksi
  bersih dengan `jowo` hasil ekstrak, ukuran hasil sama dengan
  editor rilis), zip aarch64/Linux x86_64/Windows/uji
   `pasang-jowo-0.18.0.sh`, `uji-jowo-0.18.0.sh`,
  dan `jowo-0.18.0-SHA256SUMS.txt` (7 berkas, terverifikasi
  `sha256sum -c`). Tanpa hex editor. Ekstraksi bersih Linux,
  pasang HOME pura-pura terhadap .deb (HASIL: LULUS, versi
  qemu-aarch64 berlabel bukan bukti HP), dan zip uji Windows
  di Wine (HASIL: LULUS) sudah dijalankan.
- Bukti HP ARM64 dan PC Windows sungguhan untuk
  v0.18.0: belum terbukti sampai ada laporan uji nyata;
  bukti VM/qemu/Wine/mock bukan bukti HP/PC Windows. Trapan
  Windows tidak jalan tanpa WebView2 Runtime (WebView2 Runtime tidak
  ada); trapan Linux berat di proot.
