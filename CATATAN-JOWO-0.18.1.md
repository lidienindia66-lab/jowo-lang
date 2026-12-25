# Catatan Jowo v0.18.1 — tema Kaca Perak IDE

Jowo v0.18.1 adalah rilis patch sesudah v0.18.0 modul `trapan`
lintas platform. Isi rilis ini satu hal yang dipilih pengguna:
**tema Kaca Perak untuk IDE Editor Jowo** — kaca gelap glossy
berpinggir perak yang hampir transparan, dengan tombol ikon
lingkaran hitam berinti perak menyala, diterapkan ke IDE
sungguhan
(satu sumber `contoh/editor_jowo/utama.jowo` untuk Linux dan
Windows), bukan sekadar gambar contoh.

Ini patch tampilan IDE. Bahasa, sintaks, Hansip, dan backend
tidak berubah, dan deklarasi API pustaka tidak bertambah —
satu-satunya perubahan API adalah `gui.gaya("kaca-perak")`
diterima di samping `"peteng"`/`"padhang"`. Modul `trapan`
(13 deklarasi) dan
sembilan modul utama lain dari v0.18.0 tetap persis, begitu
juga `webkit` 62 dan `webview2` 20. Program lama tetap jalan
dan tidak perlu diubah. Catatan v0.18.0 tetap dipertahankan
apa adanya: [CATATAN-JOWO-0.18.0.md](CATATAN-JOWO-0.18.0.md).
Bab belajar editornya di
[dokumentasi/17-editor.md](dokumentasi/17-editor.md).

Paket pengguna tetap pola v0.15.1–v0.18.0 **tanpa hex
editor**: cukup IDE Jowo berikon desktop dan `jowo` sebagai
inti, plus pendamping `jowo-ngarep` (kompatibilitas
`priksa`/`kompile`) dan `jowo-rust` (mode kompatibilitas
`--backend=rust`, tetap butuh rustc) yang dijelaskan terus
terang dan bukan permukaan utama. `.deb` dan source terpisah
menjadi dua berkas tersendiri, zip memuat versi pada namanya,
source IDE terpisah menjadi zip tersendiri, dan tiap skrip
`pasang-jowo-<versi>.sh`/`uji-jowo-<versi>.sh` hanya untuk
paket versinya sendiri. Binari dan folder `pustaka/` wajib
satu versi dan tetap bersama; paket/skrip v0.18.0 jangan
dipakai untuk v0.18.1 (dan sebaliknya jangan dicampur).

## Yang baru

### 1. Menu Tampilan > Gaya: Kaca Perak

- Di IDE, buka menu **Tampilan > Gaya: Kaca Perak**. Menu
  Tampilan kini punya tiga gaya: **Gaya: Peteng** (gelap),
  **Gaya: Padhang** (terang), dan **Gaya: Kaca Perak**. Seluruh
  permukaan editor berubah: bilah menu, bilah aktivitas ikon,
  pohon berkas, tab, papan kode, panel keluaran, dan bilah
  kahanan memakai kaca gelap glossy berpinggir perak yang
  hampir transparan, dan tombol ikon tampil sebagai lingkaran
  hitam berinti perak menyala. Tombol ikon gaya di bilah
  aktivitas juga memutar ketiga gaya itu (Peteng → Padhang →
  Kaca Perak → Peteng).
- Tema ini hanya tampilan. Tab, isi berkas, Rapikake, Peling,
  Priksa Hansip, Kompile, dan Lakokake bekerja sama persis
  seperti tema biasa; tidak ada berkas kode yang diubah oleh
  pergantian tema.
- Untuk kembali ke tema biasa, pilih **Tampilan > Gaya:
  Peteng** atau **Tampilan > Gaya: Padhang**. Editor kembali
  ke gelap atau terang yang biasa.

### 2. Pilihan tema disimpan (persistensi)

- Pilihan gaya — Kaca Perak maupun kembali ke gelap/terang —
  disimpan di berkas pengaturan pengguna editor, di luar
  berkas kode dan di luar folder proyek, lalu dipakai lagi
  saat editor dibuka berikutnya: di Linux
  `$XDG_CONFIG_HOME/jowo/editor-pengaturan.txt` (atau
  `$HOME/.config/jowo/editor-pengaturan.txt`), di Windows
  `%APPDATA%\Jowo\editor-pengaturan.txt`. Kamu tidak perlu
  memilih ulang tiap kali membuka IDE, dan pengaturan ini
  tidak ikut masuk ke berkas `.jowo` atau proyekmu. Berkas itu
  ditulis editor sendiri; kamu tidak perlu menyuntingnya.
  Bila jalurnya tidak ada atau tidak bisa ditulis, gaya hanya
  berlaku sesi itu dan editor tetap jalan tanpa galat.
- Yang disimpan hanya pilihan tema. Keadaan sesi lain tetap
  seperti sebelumnya: tab yang terbuka dan ukuran aksara
  tidak disimpan antarjalan.
- Pengaturan pengguna akhir memang di dalam aplikasi (menu
  Tampilan), bukan berkas yang harus kamu sunting atau
  variabel lingkungan yang harus kamu isi.

### 3. Batas jujur per platform

Tema yang sama, hasil kaca-nya mengikuti kemampuan jendela
tiap platform. Jangan menganggap hasil di satu platform
pasti sama persis di platform lain:

- **Linux (GTK3):** gradien/rgba dan visual RGBA membuat
  permukaan tembus sebagian bila compositor desktop hidup
  (Wayland, atau X11 dengan compositor). Tanpa compositor,
  alpha digambar di atas gelap: tema tetap kaca gelap
  berpinggir perak dan tetap terbaca, tetapi bukan kaca
  tembus sungguhan, dan GTK3 tidak punya blur latar sungguhan.
  Itu batas jendela GTK3 di mesin itu, bukan galat tema.
- **Linux di HP (Ubuntu/Debian ARM64 lewat proot/Andronix):**
  layar biasanya disediakan server X/Wayland sederhana dari
  aplikasi Android, yang sering tidak memberi compositor
  transparansi. Di sana Kaca Perak tampil sebagai perak
  glossy buram; editor dan semua alatnya tetap jalan, dan
  tema gelap/terang biasa tetap pilihan paling ringan dan
  paling kontras. Tema ini tidak menambah kebutuhan
  WebKitGTK — IDE tetap GTK3 native tanpa WebView.
- **Windows (Win32):** IDE yang sama memakai padanan buram
  yang aman: warna perak-gelap yang sama, pinggir dan sudut
  membulat dari subset CSS Win32, tanpa transparansi/blur
  jendela (teks tidak ikut tembus), dan dialog pesan, menu,
  serta scrollbar tetap memakai rupa Windows sendiri. Efek
  kaca ala DWM tidak dijanjikan.
- **Windows tanpa WebView2 Runtime:** editor Windows memakai Win32 native — yang
  tidak jalan tanpa WebView2 Runtime adalah aplikasi `trapan`/`webview2`
  Windows, bukan IDE ini). Di Windows tema tampil sebagai
  padanan buram perak-gelap yang sama seperti Windows, tanpa
  transparansi sungguhan. Jendela konsol pendamping tetap
  ikut terbuka seperti editor Windows sebelumnya, supaya
  keluaran dan galat terlihat.

Bila di mesinmu Kaca Perak terasa kurang kontras untuk
membaca kode lama-lama, kembali saja ke gelap/terang lewat
menu yang sama; tidak ada yang hilang.

### 4. Source IDE terpisah, bisa dikompile sendiri

Seperti v0.18.0, source IDE diberikan terpisah sebagai
`ide-jowo-source-v0.18.1.zip`: source persis binari rilis
(`utama.jowo`) + README perintah kompile + ikon. Source yang
sama juga ikut paket source Jowo v0.18.1 di
`contoh/editor_jowo/utama.jowo`.

Ubuntu/Debian aarch64 di HP (dari folder hasil ekstrak zip
source IDE, `jowo` v0.18.1 sudah terpasang):

```bash
jowo --backend=asli utama.jowo -o jowo-editor-saya
./jowo-editor-saya
```

Windows (dari folder hasil ekstrak, `jowo.exe` v0.18.1 dan
folder `pustaka` di sampingnya):

```bat
jowo.exe --backend=asli utama.jowo -o jowo-editor-saya.exe
jowo-editor-saya.exe
```

Backend asli tidak butuh Rust/rustc. Prasyarat jalan: Linux
butuh GTK3 (`libgtk-3-0`) dan layar; Windows memakai Win32
bawaan dan IDE-nya sendiri tidak butuh WebView2 Runtime.
Kompiler `jowo` dan folder `pustaka/` wajib satu versi
v0.18.1 dan tetap bersama.

### 5. Dokumentasi

- [dokumentasi/17-editor.md](dokumentasi/17-editor.md)
  diperbarui: menu **Tampilan > Gaya: Kaca Perak**, cara
  kembali ke gelap/terang, persistensi pilihan tema, batas
  compositor/proot dan Windows, serta source IDE
  terpisah dan perintah kompilenya.
- `ide-jowo/README.md` (dulu `contoh/editor_jowo/README.md` pada masa rilis ini)
  naik ke v0.18.1 dengan penjelasan tema yang sama.
- [README.md](README.md),
  [dokumentasi/README.md](dokumentasi/README.md),
  [dokumentasi/referensi-perintah.md](dokumentasi/referensi-perintah.md),
  [dokumentasi/referensi-modul.md](dokumentasi/referensi-modul.md),
  [SPESIFIKASI.md](SPESIFIKASI.md), [KAMUS.md](KAMUS.md), dan
  [pustaka/README.md](pustaka/README.md) diselaraskan ke
  v0.18.1. Rujukan "sejak v0.18.0" untuk `trapan` dan riwayat
  versi lama tidak diubah, karena memang lahir di v0.18.0.

## Prasyarat dan batas bukti

- Linux: desktop + layar + GTK3 untuk IDE; transparansi
  sungguhan butuh compositor (lihat batas di atas). Di proot
  HP tema tampil buram dan tema gelap/terang tetap paling
  ringan.
- Windows x64: Win32 bawaan; IDE tidak butuh WebView2
  Runtime. Aplikasi `trapan` Windows tetap butuh Runtime itu
  dan tetap tidak jalan tanpa WebView2 Runtime — itu batas `trapan`
  sejak v0.18.0, tidak berubah di patch ini.
- Paket v0.18.1: `jowo-0.18.1.deb` ARM64, source terpisah
  `jowo-0.18.1-source.zip`, zip source IDE tersendiri
  `ide-jowo-source-v0.18.1.zip`, zip aarch64/Linux
  x86_64/Windows/uji Windows, `pasang-jowo-0.18.1.sh`,
  `uji-jowo-0.18.1.sh`, dan `jowo-0.18.1-SHA256SUMS.txt`.
  Tanpa hex editor.

## Hasil uji dan ukuran

Diuji 20 Desember 2026 di VM Linux x86_64 (Xvfb/Wine/qemu),
bukan HP/PC Windows sungguhan:

- Suite tema `uji/editor_tema_kaca_perak_e2e.py`: **172
  pemeriksaan lulus** — Linux Xvfb dan Windows/Wine, jendela
  persis 1180x760 dan 1024x640, menu Tampilan > Gaya: Kaca
  Perak, persistensi antarjalan, kembali Padhang lalu Peteng
  dan persistensinya, Bantuan tidak kosong, kontras teks
  kode/sidebar/menu, tangkapan layar kedua ukuran + Bantuan
  kedua platform diperiksa visual. Di Windows tombol ikon
  dibuat persegi 32x32 supaya lingkaran tidak jadi oval,
  label PENJELAJAH/WETON diberi ruang dari kolom aktivitas,
  dan Bantuan Windows memakai ringkesan isi yang sama supaya
  dialog MessageBox (tidak bisa digulir) muat utuh beserta
  tombolnya di layar 1024x640; Bantuan Linux tetap teks
  lengkap dalam dialog yang bisa digulir.
- Suite editor Linux `uji/editor_e2e.py`: **200 pemeriksaan
  lulus**. Suite editor Windows `uji/editor_windows_e2e.py`:
  **82 lulus** (Wine). Suite GUI Windows
  `uji/gui_windows_editor_e2e.py`: **115 lulus** (Wine).
- Suite `trapan` `uji/trapan_e2e.py`: **90/90 lulus**, 1
  dilewati berlabel (pemeriksaan kompiler Jowo asli lewat
  `JOWO_NGAREP` tidak disetel pada jalan itu; bootstrap di
  bawah membuktikan kompiler Jowo v0.18.1 terpisah).
- `cargo test --release`: **12/12 lulus**. `jowo-rust` tiga
  target dibangun ulang dari source v0.18.1 (Linux x86_64,
  aarch64 musl statis — `--version` jalan di qemu-aarch64 —
  dan Windows x86_64).
- Bootstrap kompiler Jowo: gen1 dikompile kompiler v0.18.0
  dari source v0.18.1, lalu gen2 dan gen3 dikompile dirinya;
  **gen2 = gen3 byte-identik**, 7.976.320 byte, di VM Linux
  x86_64. Bootstrap aarch64/Windows/HP belum
  dibuktikan.
- Ukuran binari rilis: `jowo` Linux x86_64 7.976.320 byte,
  aarch64 14.636.416 byte, Windows 8.320.000 byte; editor
  Linux x86_64 754.360 byte, aarch64 1.254.072 byte, Windows
  999.424 byte. Ketiga editor memuat tema Kaca Perak dan
  versi 0.18.1; `jowo-aarch64 --version` jalan di
  qemu-aarch64.
- Paket diverifikasi dari ekstraksi bersih (SHA256SUMS,
  tanpa path hex editor, `.deb` ARM64, source IDE persis
  source binari rilis dan dikompile dari ekstraksi bersih,
  pasang HOME pura-pura, skrip uji terhadap paket persisnya,
  zip uji Windows di Wine) sebelum ditunjukkan; angka
  paket/SHA ada di `jowo-0.18.1-SHA256SUMS.txt` dan laporan
  rilis.

Batas bukti tetap: tema Kaca Perak v0.18.1 **belum terbukti
di HP ARM64 (proot), PC Windows sungguhan**
— bukti di atas VM/Xvfb/Wine/qemu. Transparansi sungguhan
butuh compositor Linux; di proot tema tampil
buram perak-gelap yang terbaca. Editor v0.15.1 terbukti jalan
lancar di Ubuntu HP pengguna; v0.18.0 dan v0.18.1 menunggu
laporan uji HP pengguna.
