# Catatan Jowo v0.45.2

Jowo v0.45.2 adalah rilis perbaikan kecil di atas v0.45.1.
Fokusnya satu hal yang dilaporkan dari HP: editor terbuka
normal dari terminal, tetapi ikon IDE di menu aplikasi
tetap tidak membuka apa-apa. Selain itu rilis ini menambah
paket RPM untuk Fedora aarch64. Tidak ada kata kunci baru;
tetap 57 kata aktif/kontekstual, `umom` pengubah. Paket dan
source tetap nol Rust: tidak ada berkas `.rs`, Cargo, atau
binari Rust di dalamnya.

Rilis ini menyediakan paket **aarch64, source, dan RPM
Fedora aarch64**. Paket platform lain tidak dibuat kali
ini; dukungan itu ditambah lagi nanti kalau versinya sudah
matang. Isi rilisnya:

- `jowo-0.45.2-aarch64.deb` — paket Linux ARM64.
- `jowo-0.45.2-1.aarch64.rpm` — paket Fedora ARM64, isi
  sama dengan .deb (jowo, editor, pustaka, aset, launcher
  menu yang sama).
- `jowo-0.45.2-source.tar.gz` — source lengkap, termasuk
  `jowo.spec` untuk RPM.
- `ide-jowo-source-v0.45.2.tar.gz` — source editor saja,
  siap dikompile sendiri.
- `contoh-jowo-v0.45.2.tar.gz` — contoh-contoh saja.
- `pasang-jowo-0.45.2.sh`, `uji-jowo-0.45.2.sh`,
  `bootstrap-jowo-0.45.2.sh`, dan
  `pasang-jowo-rpm-0.45.2.sh` — skrip pasang, uji,
  membangun kompiler dari source, dan memasang RPM Fedora.
- `jowo-0.45.2-SHA256SUMS.txt` — sidik jari SHA-256 semua
  berkas di atas.

## Kenapa ikon menu tidak membuka apa-apa

Dari terminal editor sehat dan terbuka. Dari menu aplikasi
keadaannya berbeda: lingkungan menu jauh lebih miskin
daripada terminal. `PATH` sesi grafis sering tanpa folder
perintah pengguna, `DISPLAY` dan `XAUTHORITY` bisa kosong
atau menunjuk sesi lama, folder rumah sesi grafis bisa
berbeda dari terminal, dan folder kerjanya bisa `/`.
Launcher lama langsung menjalankan editor, jadi bila
editor gagal karena lingkungan itu, pesan galatnya tidak
punya terminal untuk tampil dan kegagalannya tampak
seperti tidak terjadi apa-apa. Menu juga bisa membaca
launcher sistem lama yang menunjuk editor di `/usr/bin`,
padahal pemasangan pengguna ada di `~/.local`.

Yang diubah di v0.45.2:

- Ikon menu sekarang menjalankan peluncur kecil
  `jowo-editor-luncur`, bukan editor langsung. Peluncur
  ini menemukan editor dari lokasi dirinya sendiri (di
  `/usr/bin` pasangannya `/usr/lib/jowo/editor_jowo`, di
  `~/.local/bin` pasangannya
  `~/.local/jowo/usr/lib/jowo/editor_jowo`, dan bila perlu
  pemasangan pengguna lain atau sistem), jadi folder rumah
  sesi grafis yang berbeda tidak lagi menghalangi.
- Peluncur melengkapi lingkungan menu seperlunya tanpa
  menimpa nilai sesi yang benar: `DISPLAY` kosong diisi
  dari soket X yang benar-benar ada, `DISPLAY` lokal yang
  soketnya hilang diganti bila hanya ada satu soket X,
  `XAUTHORITY` diisi dari `~/.Xauthority` bila kosong atau
  berkasnya hilang, `PATH` dilengkapi folder perintah
  pengguna dan folder sistem, folder kerja `/` diganti
  folder rumah, dan folder runtime/bus sesi diisi bila
  jalurnya ada.
- Setiap peluncuran dicatat ke
  `~/.cache/jowo/launcher.log`: waktu, argumen, `HOME`,
  `DISPLAY`, `XAUTHORITY`, `PATH`, folder kerja, jalur
  editor, keluaran editor, dan kode keluarnya. Log
  startup editor sendiri tetap ada di
  `~/.config/jowo/editor-startup.log`.
- Bila editor gagal dibuka, berhenti dengan kode bukan
  nol, atau berhenti terlalu cepat untuk sempat dipakai,
  peluncur menampilkan dialog galat bahasa Indonesia yang
  menyebut sebabnya dan jalur lognya, lewat zenity,
  kdialog, atau xmessage bila ada. Editor tidak boleh
  hilang diam-diam lagi.
- Sambungan ke server layar yang pedhot di tengah sesi,
  atau jendela yang dihancurkan dari luar, sekarang
  dilaporkan editor sebagai kegagalan dengan sebab yang
  jelas, bukan dianggap selesai normal dengan kode nol.
- Skrip pasang menulis launcher ke semua lokasi menu yang
  bisa ditulis: menu pengguna, `~/Desktop` bila ada, menu
  sistem `/usr/share/applications` bila bisa ditulis
  (menimpa launcher sistem lama yang menunjuk editor yang
  tidak ada), dan rumah pengguna lain (`/root`, `/home/*`)
  bila bisa ditulis. `Exec` selalu jalur absolut ke
  peluncur, tanpa kutip kecuali jalurnya ber-spasi atau
  beraksara khusus; dalam hal itu dikutip sesuai
  spesifikasi desktop-entry. Peluncurnya berkas nyata,
  bukan symlink, jadi `TryExec` menunjuk berkas yang
  benar-benar ada.
- Skrip pasang tetap menguji binari hasil ekstrak sebelum
  menukar pemasangan lama, jadi paket yang tidak bisa
  jalan di mesin itu ditolak tanpa merusak pemasangan
  yang sudah ada.

## Paket RPM Fedora aarch64

Paket `jowo-0.45.2-1.aarch64.rpm` berisi pohon yang sama
persis dengan .deb aarch64: perintah `jowo`,
`jowo-ngarep`, `jowo-editor`, peluncur menu
`jowo-editor-luncur`, editor dan `pustaka/` di
`/usr/lib/jowo/`, contoh, dokumentasi, ikon, dan launcher
menu ber-`Exec` absolut ke peluncur. Dependensinya
dipadankan dari .deb ke nama paket Fedora: `glibc`
(>= 2.39), `libgcc`, `gtk3`, `glib2`, `cairo`, dan
`gdk-pixbuf2` sebagai Requires; `webkit2gtk4.1`,
`openssl-libs`, `sqlite-libs`, `libargon2`, `libpq`,
`ca-certificates`, font DejaVu, dan `ffmpeg` sebagai
Recommends. Spec-nya disertakan sebagai `jowo.spec` di
source dan di dokumentasi terpasang.

Memasangnya di Fedora ARM64 satu perintah, dengan .rpm
dan skripnya di satu folder:

```bash
bash pasang-jowo-rpm-0.45.2.sh
```

Skrip itu memeriksa sidik jari SHA-256 paketnya, lalu
memasangnya dengan dnf, atau rpm bila dnf tidak ada.
Karena ini pemasangan sistem, kata sandi administrator
bisa diminta.

## Yang tetap dari v0.45.1 dan v0.45.0

Membuka folder ala editor modern (dialog satu tingkat
demi satu tingkat, lima folder terakhir, pohon berkas
yang dimuat seperlunya, Ctrl+P yang bisa disaring,
autocomplete otomatis hanya untuk berkas kecil), kompile
inkremental, `jowo lsp` dan autocomplete, dependensi dari
registry direktori/HTTP statis yang ditunjuk pengguna
sendiri (tidak ada registry internet publik bawaan), dan
perbaikan Bus error binari aarch64 dari v0.44.1 semuanya
tetap.

## Hasil uji

Hasil uji Jowo sendiri di mesin pengembangan (VM Linux
x86_64, qemu aarch64, Xvfb), 25 Desember 2026:

- **Peluncur menu:** regresi `menu_luncur_0452` lulus
  28/28. Di dalamnya: peluncuran persis penjalan desktop
  (gio launch) dengan lingkungan menu minimal dan folder
  kerja `/`, hanya menu pengguna dan hanya menu sistem,
  folder rumah sesi grafis berbeda dari pemasangan, jalur
  ber-spasi, `DISPLAY`/`XAUTHORITY` yang dilengkapi tanpa
  menimpa nilai sesi yang benar, editor gagal dan editor
  berhenti terlalu cepat yang wajib berlog dan berdialog
  bahasa Indonesia, editor sungguhan yang hidup di Xvfb
  dari lingkungan menu minimal, dan sambungan X yang
  pedhot di tengah sesi yang berakhir sebagai kegagalan
  berlog, bukan kode nol diam.
- **Editor dan bahasa:** buka folder IDE 32/32, stabilitas
  IDE/aset tertanam 27/27, LSP 45/45, Hansip 69/69,
  keamanan 63 + 100 + 35, `wadah umom` 20/20, login/seed
  30/30, akun awal 12/12, cache binari besar 5/5, struktur
  ELF wadah 33/33, registry 50/50, registry builtin lulus.
- **Bootstrap:** dari ekstraksi bersih source, gen2, gen3,
  dan gen4 byte-identik, jebakan PATH
  rustc/cargo/cc/gcc/clang/as/ld bersih, binari aarch64
  deterministik dua kali bangun, dan halo aarch64 jalan
  lewat qemu.
- **Soak VM:** contoh Laras 105.231 permintaan galat 0 dan
  Ruang Jowo 66.822 permintaan galat 0, login sepuluh akun
  contoh berhasil. Unduhan dummy di etalase Ruang Jowo
  masih 404 seperti sebelumnya karena etalasenya belum
  diperbarui; halaman unduhnya sendiri 200.
- **Paket:** audit paket, audit ekstraksi bersih, dan
  pemasangan folder rumah palsu aarch64 lewat qemu
  memeriksa launcher di semua lokasi menu, Exec tanpa
  kutip (dikutip hanya untuk jalur ber-spasi), RPM Fedora
  yang terurai parser RPM/cpio dengan Requires Fedora dan
  launcher peluncur di payload-nya, serta sidik jari
  SHA-256 semua berkas rilis.

## Batas bukti

Bukti v0.45.2 berasal dari VM Linux x86_64, qemu aarch64,
dan Xvfb di mesin pengembangan: bootstrap dari ekstraksi
bersih source, suite regresi termasuk regresi peluncur
menu dengan lingkungan menu minimal, audit paket termasuk
penguraian RPM/cpio, audit ekstraksi bersih, dan
pemasangan folder rumah palsu aarch64 lewat qemu. Editor
v0.45.1 sudah dilaporkan terbuka normal dari terminal HP,
tetapi membuka v0.45.2 dari menu aplikasi di HP Android
sungguhan belum terbukti sampai pengguna mencobanya, dan
memasang RPM di Fedora aarch64 sungguhan juga belum
terbukti. Ini juga bukan klaim aman mutlak dan bukan
audit independen.

## Memasang

Di Ubuntu/Debian ARM64 HP, letakkan
`jowo-0.45.2-aarch64.deb`, `pasang-jowo-0.45.2.sh`, dan
`uji-jowo-0.45.2.sh` di satu folder, lalu:

```bash
bash pasang-jowo-0.45.2.sh && bash uji-jowo-0.45.2.sh
bash bootstrap-jowo-0.45.2.sh
```

Perintah terakhir membangun kompiler dari source dan
membutuhkan `jowo-0.45.2-source.tar.gz` di folder yang
sama. Di Fedora ARM64:

```bash
bash pasang-jowo-rpm-0.45.2.sh
```

Jangan memakai skrip atau paket versi lama untuk v0.45.2,
dan jangan mencampur binari satu versi dengan folder
`pustaka/` versi lain. Bila ikon menu masih tidak membuka
editor, sebabnya sekarang tertulis di
`~/.cache/jowo/launcher.log`.
