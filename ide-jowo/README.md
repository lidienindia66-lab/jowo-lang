# Source IDE Jowo — mode Raster Hitam Perak

> Catatan versi: dokumen ini mengikuti Jowo v0.46.1.
> Backend asli adalah satu-satunya backend, jadi memasang
> dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.

Folder ini juga **contoh aplikasi besar** yang ditulis dengan
Jowo sendiri: editor kode lengkap dengan pohon proyek, tab,
pencarian berkas, autocomplete, dan tombol Bangun/Jalan.
Kalau kamu ingin melihat seperti apa aplikasi Jowo yang utuh,
mulai dari sini, lalu bandingkan dengan `contoh-kasir/`
(aplikasi kasir) dan `contoh-laras/` (aplikasi web).
Cara mengompile IDE ini sendiri ada di bawah.

Ini source IDE Jowo, yang juga diberikan terpisah sebagai
`ide-jowo-source-v<versi>.tar.gz` supaya kamu bisa
mengompile IDE-nya sendiri. Tampilannya **Hitam Perak**
(v0.19.0), mode Otomatisnya memakai renderer raster buatan
Jowo sendiri sejak v0.36.0, dan IDE mengenali proyek situs
skrip serta contoh async/Laras. Strukturnya
mengikuti pola resmi contoh aplikasi Jowo:

```text
editor_jowo/
  inti.jowo        pintu masuk + alur utama
  tampilan.jowo    antarmuka native cadangan
  src/
    data.jowo      pengaturan/data (tanpa UI)
    aksi.jowo      tumindak editor (tab, berkas, piranti)
    kahanan.jowo   keadaan editor
    logika.jowo    fungsi murni editor
    raster.jowo    logika mode Raster (v0.36.0)
    aset_tandur.jowo salinan tertanam aset teks (dihasilkan)
  gawe-aset-tandur.py generator aset_tandur.jowo
  jowo-editor-luncur.sh peluncur menu aplikasi (log + dialog galat)
  jowo-editor.desktop launcher menu pemasangan sistem
  aset-raster/     index.html + gaya.css subset Raster (tanpa JS)
  aset/
    index.html     tampilan utama HTML
    gaya.css       gaya tampilan utama
    aplikasi.js    penghubung tampilan HTML ke logika Jowo
  README.md        berkas ini
```

Penjelasan satu per satu:

- `inti.jowo` — berkas yang dikompile. Dari sinilah IDE
  mulai.
- `tampilan.jowo` — antarmuka **native cadangan**: GTK3 di
  Linux, Win32 di Windows. Kode IDE yang sama untuk
  keduanya, bukan fork.
- `src/data.jowo` — pengaturan dan data, tanpa membuat UI.
  Karena `data` adalah nama modul baku Jowo, impornya
  memakai alias `nganggo "src/data.jowo" dadi data_editor`.
- `src/aksi.jowo`, `src/kahanan.jowo`, `src/logika.jowo` —
  aksi, keadaan, dan logika murni editor.
- `src/raster.jowo` + `aset-raster/` — mode **Raster**
  v0.36.0: tampilan Hitam Perak HTML/CSS subset **tanpa
  JavaScript** digambar renderer raster murni Jowo (tanpa
  WebKit/WebView2/GTK). Dipilih manual di button **Tema**
  (Otomatis/Raster/HTML-CSS/Native, berlaku sesudah dibuka
  ulang); sejak v0.36.0 Otomatis memilih Raster. Bila Raster
  gagal dibuka, pesan bahasa
  Indonesia ditampilkan lalu native cadangan dibuka.
  Aset teksnya tertanam di binari editor sejak v0.43.0
  (lihat di bawah). Hasil Jalan/Bangun/Hansip latar
  diperbarui timer berkala renderer, dan menutup jendela
  dengan tab kotor meminta konfirmasi dulu.
- `aset/` — tampilan utama **HTML/CSS lewat modul
  `trapan`** (WebKitGTK di Linux, WebView2 di Windows;
  dependensi sistem itu tetap ada untuk mode HTML/CSS dan
  native GTK, mode Raster tidak memuatnya).
- `src/aset_tandur.jowo` — salinan **tertanam** aset teks
  `aset/` dan `aset-raster/` di binari editor (v0.43.0),
  dihasilkan `gawe-aset-tandur.py`; jangan diubah tangan.
  Folder aset di samping binari dipakai bila lengkap; bila
  hilang atau tidak lengkap, IDE menulis salinan tertanam
  ke folder konfigurasi pengguna (`aset-ide-<versi>/`) dan
  memberi tahu di panel serta log startup, jadi editor yang
  dipindah sendiri tetap bisa membuka mode Raster dan
  HTML/CSS. Font raster, lisensinya, dan ikon PNG juga
  tertanam sebagai base64url lalu ditulis menjadi byte
  persis ke folder aset tertanam. Yang tetap di luar
  binari editor adalah folder `pustaka/` di samping
  binari `jowo`, karena kompiler membacanya saat
  mengompile program pengguna; jadi editor bukan satu
  berkas penuh untuk semua pekerjaan.

Logika editornya satu, di Jowo. Tampilan HTML dan tampilan
native mengirim perintah yang sama ke logika itu, dan satu
proses hanya menjalankan satu putaran pesan (`gui.mlaku`
atau `trapan.mlaku`). **Kompiler:** sampai v0.18.4 kompiler
menolak `gui` + `trapan` bersama di Windows; sejak v0.19.0
kombinasi itu boleh berurutan (satu putaran pesan pada satu
waktu), jadi IDE ini bisa dikompile untuk Windows x86_64 —
di Windows jalurnya dialog lalu tampilan native karena
tidak ada WebView2 Runtime. Bukti kompile/runtime v0.19.0
baru VM/Wine; PC belum terbukti sampai pengguna
melaporkan.

## Baru di v0.43.0: aset tertanam dan startup stabil

- Aset teks `aset/` dan `aset-raster/` tertanam di binari
  editor. Editor yang dipindah sendiri tetap membuka mode
  Raster/HTML/CSS dari salinan tertanam di folder
  konfigurasi pengguna; font raster, lisensinya, dan
  ikon juga tertanam dan ditulis menjadi byte persis. Bukti VM/Xvfb: editor sendiri di folder
  bersih membuka Raster dari cwd lain
  (`uji/ide_stabil_043_e2e.py`); HP belum terbukti sampai
  pengguna menguji di perangkatnya.
- Penanda startup mencatat rantai dua kegagalan berurutan:
  dua mode tampilan yang sama-sama gagal tidak lagi
  bergantian tanpa akhir pada setiap startup, dan fallback
  dalam satu sesi memperbarui penanda ke mode yang
  benar-benar berjalan. Log startup di samping berkas
  pengaturan mencatat mode tersimpan, mode aktif, penanda,
  rantai, alasan, dan aset yang dipakai.
- Proyek/berkas terakhir tersimpan yang sudah hilang
  disebut jalurnya di panel, bukan diganti diam-diam.
- Ringkasan Bangun berkas lepas (Raster, HTML/CSS, dan
  native) menyebut jalur binari dan ukurannya; binari lama
  tidak diklaim hasil baru bila kompile gagal.

## Baru di v0.24.0: mode scripting web

IDE mengenali folder situs scripting dari `layani.konfig`
atau `_cithakan/` di oyodnya (label proyek bertambah
`(situs skrip)`). Sidebar Proyek dan Ctrl+P menampilkan
berkas situs termasuk `_cithakan/`, `ajeg/`, `_galat/`,
`_pustaka/`, `layani.konfig`, `.cithakan`, `.css`, `.html`,
dan `.txt`, dengan batas anti-beku yang sama seperti
sebelumnya (cache Ctrl+P, anggaran kunjungan, folder berat
dilewati, folder symlink tidak diikuti/ditampilkan di
HTML/Ctrl+P; wit native malas per klik dengan cap per
folder). Dialog Buka/Simpan native menerima `.jowo`,
`.cithakan`, `.konfig`, `.css`, `.html`, `.txt`; modal
HTML menampilkan berkas yang sama.

- **Pewarnaan `.cithakan`** di HTML/CSS mengenal `{{ }}`,
  `{{{ }}}`, `{% %}`, `{# #}`, tag HTML, dan direktif
  `yen/liyane/rampung/kanggo/ing/kalebu/komponen/rangka/
  bageyan/panggon/csrf` (plus pewarnaan dasar `.html`,
  `.css`, `.konfig`), dengan debounce dan cap 120.000
  aksara yang sama. Di native, pewarnaan Jowo yang ada
  dipakai sejauh arsitekturnya memungkinkan (kata kunci
  seperti `yen`/`kanggo` berwarna; delimitasi template dan
  tag HTML belum berwarna khusus di native).
- **Jalan** di berkas situs menjalankan
  `jowo layani <oyod situs>` di latar IDE; panel Jalan
  menampilkan URL (dari `layani.konfig` atau gawan
  `http://127.0.0.1:8765/`; log layani bukti terakhir bila
  lingkungan menimpa alamat/port) dan log server, dan
  **Batalake** menghentikan server. Batas piranti latar IDE
  3600 detik; tab lain yang belum disimpan tidak ikut
  terbawa. Perintah Ctrl+P `Jalan situs scripting` sama
  dari berkas/proyek mana pun di situs itu.
- **Bangun** di berkas situs menjalankan
  `jowo layani <oyod> --priksa` (pindai, validasi
  konfigurasi, kompile halaman + host, tanpa melayani).
  Deploy situs scripting **bukan satu binari**: kirim
  folder situs beserta binari `jowo` dan folder `pustaka/`
  satu versi, lalu jalankan `jowo layani <folder situs>`
  di mesin tujuan. Pilihan target Bangun tidak berpengaruh
  untuk situs. Halaman `.jowo` yang mau dijalankan/
  dikompile sendiri di luar situs memakai perintah Ctrl+P
  `Jalan/Bangun berkas aktif sendiri`.
- **Hansip** halaman `.jowo` normal. Template `.cithakan`
  dan `layani.konfig` tidak diperiksa Hansip sendiri dan
  IDE tidak mengaku sudah memeriksanya: Priksa Hansip di
  berkas itu menjalankan `jowo layani --priksa`, yang
  memindai template (jumlah, ukuran, tautan keluar
  `_cithakan` ditolak), memvalidasi konfigurasi, dan
  mengompile halaman + host; sintaks template sendiri
  diperiksa host saat halaman dirender, jadi Jalan situs
  lalu buka halamannya untuk membuktikan template. Berkas
  statis `.css/.html/.txt` tidak diperiksa Hansip, dan
  Rapikake/Peling hanya untuk `.jowo`.
- **Cithakan situs scripting** (menu lain/Ctrl+P) membuat
  folder baru `situs-anyar` (atau `situs-anyar-2`, dan
  seterusnya) di oyod proyek berisi `layani.konfig`,
  `index.jowo`, `_cithakan/rangka.cithakan`,
  `_cithakan/omah.cithakan`, dan `ajeg/gaya.css`, tanpa
  menimpa berkas yang sudah ada, lalu membuka
  `index.jowo` dengan oyod proyek berpindah ke situs baru.

Bukti v0.24.0 IDE baru kompile backend asli tiga target +
suite statis/unit di VM (lihat `uji/ide_jowo_0230_e2e.py`)
dan smoke Xvfb native/HTML membuka berkas `.cithakan`
contoh; HP proot/PC dan server `jowo layani`
sungguhan dari IDE belum terbukti sampai pengguna
melaporkan (binari rilis sebelumnya belum punya perintah `layani`).
Jangan menulis rahasia di `layani.konfig`.

## Baru di v0.20.0: sintaks 17 kata

Pewarnaan HTML dan panel Struktur native/HTML mengenal
`tetep`, `publik`, `modul`, `makro`, `bebaya`, `njaba`,
`ngasilake`, `coba`, `gabungan`, `paket`, `gawan`, `ngendi`,
`dhewe`, `tandha`, `abstrak`, `warisan`, dan `aman`, termasuk
upomo berawalan `publik`/`aman`/`bebaya`/`warisan` dan
`abstrak wangun`. Tidak ada button palsu baru; Hansip IDE
memakai gerbang kompiler yang sama. Bukti v0.20.0 baru
VM/Xvfb/Wine/qemu; HP/PC Windows belum terbukti.

## Baru di v0.19.2: optimasi modulo kompiler

IDE tidak berubah dari v0.19.1; yang baru para/sisa pambagi
konstanta tanpa idiv/sdiv/udiv dan frasa Hansip "lagi
dienggo" (rincian `CATATAN-JOWO-0.19.2.md` di akar repo).
Bukti v0.19.2 baru VM/Xvfb/Wine/qemu; HP/PC Windows belum
terbukti. Pengguna melaporkan IDE v0.19.1 lancar di HP dan
kompile tiga target berhasil.

## Baru di v0.19.1: performa IDE

JSON jembatan trapan dibuat linear (sebelumnya kuadratik:
respons 16.000 aksara 19,3 detik di VM), Otomatis cerdas
memilih Native langsung di proot/Andronix atau RAM di bawah
4 GiB tanpa memuat WebKit/dialog (alasan di status/panel,
pengaturan tetap Otomatis), HTML manual dan native lebih
hemat (debounce sejati 600 ms warna/struktur, cap warna/
struktur 120.000 aksara, Ctrl+P cache tanpa rekursi symlink,
poll weton offset, panel cap ekor, gradien area besar solid),
crash proses web trapan banner+muat ulang sekali lalu
fallback Native, penanda mode-aman antar-startup, dialog
Bantuan responsif
≤90% layar. Rincian dan batas bukti di
`CATATAN-JOWO-0.19.1.md` di akar repo. Bukti v0.19.1 baru
VM/Xvfb/Wine/qemu; HP proot/PC belum terbukti.

## Baru di v0.19.0: IDE Hitam Perak

Riwayatnya: kompile IDE v0.18.2 terbukti normal di perangkat pengguna
pengguna pada 21 Desember 2026, tetapi tampilannya dinilai
kuno dan banyak button duplikat. v0.19.0 adalah
perombakannya. Bukti v0.19.0 sendiri baru di
VM/Xvfb/Wine/qemu; HP/PC Windows belum terbukti sampai
pengguna melaporkan — jangan klaim v0.19.0 sudah terbukti
di Windows.

Yang berubah, satu per satu:

- **Tampilan utama HTML/CSS** lewat `trapan`
  (`aset/index.html` + `aset/gaya.css` + `aset/aplikasi.js`),
  dengan **native cadangan** GTK3 Linux/Win32 Windows agar
  tetap jalan di perangkat pengguna.
- **Mode tampilan** dipilih di dalam IDE lewat button
  **Tema**: **Otomatis** (bawaan), **HTML/CSS**, atau
  **Native**. Pilihan tersimpan dan berlaku sesudah IDE
  dibuka ulang.
- Bila HTML gagal atau WebView tidak tersedia, muncul
  **dialog pesan bahasa Indonesia yang jelas**, lalu native
  cadangan dibuka — tidak hilang diam-diam. Di Windows
  WebView2 Runtime tidak ada, jadi native yang dipakai;
  mode HTML tidak diklaim jalan di perangkat pengguna.
- **Warna bawaan Hitam Perak.** Satu button Tema membuka
  pilihan Hitam Perak, Teal Baja, Biru Profesional, Terang
  Bersih, dan Gelap, sekaligus mode tampilan. Tema
  tersimpan dan berlaku untuk HTML maupun native.
  Pengaturan lama dimigrasikan aman: `glossy`/`kaca-perak`
  menjadi Teal Baja, `terang`/`padhang` menjadi Terang
  Bersih, `peteng` menjadi Gelap, pengaturan baru mulai
  Hitam Perak.
- **Button utama hanya Buka, Simpan, Jalan, dan Bangun**,
  masing-masing sekali. Bantuan hanya ikon `?` berisi cerita
  kenapa Jowo dibuat (tidak ada duplikat Bantuan di menu).
  Tanpa menu putih kuno, tanpa button duplikat, tanpa
  AI/Git/Terminal palsu, dan **tanpa minimap**.
- **Target Bangun dipilih di dalam IDE**, terlihat di samping
  Bangun sebelum ditekan: **Linux aarch64**
  (`aarch64-unknown-linux-gnu`), **Linux x86_64**
  (`x86_64-unknown-linux-gnu`), atau **Windows x86_64**
  (`x86_64-pc-windows-gnu`). Pilihan tersimpan di pengaturan
  dan berlaku di HTML/CSS maupun native; bawaan mesin saat
  ini. Hasil diberi akhiran target — `program-linux-aarch64`,
  `program-linux-x86_64`, `program-windows-x86_64.exe` —
  supaya tidak saling menimpa. **Jalan selalu memakai mesin
  saat ini**; hasil target lain tidak dijalankan dan itu
  dijelaskan di panel. Sebelum kompile, panel menjelaskan
  modul yang tidak tersedia di target terpilih sejauh
  diketahui dari berkas aktif (mis. `webkit` di Windows,
  `webview2` di Linux) beserta prasyaratnya; Hansip CLI
  sendiri tidak memeriksa target.
- Panel bawah yang muncul sementara saat Jalan/masalah
  **tidak menimpa pilihan panel tersimpan**, di HTML maupun
  native. Native punya tombol **Sidebar** dan **Panel**
  terlihat di bilah status selain Ctrl+B/Ctrl+J.
- **Sidebar Proyek + Struktur** bisa disembunyikan dengan
  Ctrl+B, **panel bawah Jalan/Masalah/Hansip** dengan
  Ctrl+J, **Ctrl+P** mencari berkas/perintah/bantuan, ada
  tab/breadcrumb/status bar, dan area kode paling luas.
- Pilihan tema/mode/sidebar/panel tersimpan di pengaturan
  pengguna, dipilih dari dalam aplikasi: Linux
  `~/.config/jowo/editor-pengaturan.txt`, Windows
  `%APPDATA%\Jowo\editor-pengaturan.txt`.
- **Native Windows:** sudut tombol/panel/tab membulat
  terisi, bukan kotak menonjol; scrollbar/dialog Windows
  tetap rupa sistem, gradien/hover Windows terbatas.
- Bahasa, sintaks, Hansip, dan backend tidak berubah.
  Backend asli satu-satunya backend tanpa Rust;
  `--backend=asli` tetap diterima, flag lama
  `--backend=rust`/`--rust` adalah galat migrasi.

## Prasyarat kompile

- Dari folder source IDE ini, kompiler `jowo`/`jowo.exe`
  dan folder `pustaka/` **satu versi di sampingnya**.
  Jangan mencampur versi.
- Folder `src/`, `aset/`, dan `aset-raster/` harus ikut di
  samping `inti.jowo`/`tampilan.jowo` saat mengompile.
  Sesudah mengubah berkas di `aset/` atau `aset-raster/`,
  jalankan `python3 gawe-aset-tandur.py` supaya salinan
  tertanam di `src/aset_tandur.jowo` ikut segar.
- Backend asli tidak butuh Rust/rustc.

## Kompile sendiri

Linux aarch64 (Ubuntu/Debian ARM64 di HP) dan x86_64, dari
folder source IDE — siap salin-tempel:

```bash
jowo --backend=asli inti.jowo -o jowo-editor
./jowo-editor
```

Windows, dari folder source IDE (`jowo.exe` dan
folder `pustaka/` di sampingnya) — siap salin-tempel:

```bat
jowo.exe --backend=asli inti.jowo -o jowo-editor.exe
jowo-editor.exe
```

Cross-compile dari Linux untuk Windows: tambahkan
`--target x86_64-pc-windows-gnu`:

```bash
jowo --backend=asli --target x86_64-pc-windows-gnu inti.jowo -o jowo-editor.exe
```

Sesudah kompile, aset teks `aset/` dan `aset-raster/`
sudah tertanam di binari editor: folder aset di samping
editor dipakai bila lengkap, bila tidak IDE menulis
salinan tertanam ke folder konfigurasi pengguna. Yang
tetap wajib tersedia dari pemasangan Jowo satu versi
adalah binari `jowo` beserta folder `pustaka/` di
sampingnya (termasuk font raster
`pustaka/trapan/font/`); tanpa itu Jalan/Bangun/Hansip
dan font Raster tidak bisa bekerja dan IDE menyebutnya
dengan pesan bahasa Indonesia. Untuk mode HTML di
Windows, **`WebView2Loader.dll` + lisensinya di samping
`.exe`** disalin kompiler otomatis saat mengompile;
WebView2 Runtime tetap prasyarat sistem Windows, dan
tanpa Runtime itu native cadangan yang dipakai.

## Catatan

- Source ini juga ikut paket source Jowo di `ide-jowo/`
  dan diberikan terpisah sebagai source IDE; paket Linux
  `.deb`, Windows `.tar.gz`, tanpa hex editor.
- Flag uji mulai `JOWO_IDE_UJI_MULAI=1` (dipakai skrip uji
  rilis): meredam dialog modal fallback HTML
  dan mencetak satu baris `JOWO_IDE_UJI_SIYAP
  mode_tersimpan=... mode_aktif=... alasan=...` di stdout
  sebelum jendela dibuka, supaya skrip bisa mengukur waktu
  mulai/RSS tanpa menggantung di dialog. Tanpa flag ini
  perilaku normal tidak berubah.
- Catatan rilisnya di `CATATAN-JOWO-0.23.0.md` (IDE
  performa: `CATATAN-JOWO-0.19.1.md`), bab
  editornya di `dokumentasi/17-editor.md`, bab trapannya di
  `dokumentasi/22-trapan-lintas-platform.md`.
