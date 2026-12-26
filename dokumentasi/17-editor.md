# 17 — Editor Jowo (IDE)

> Catatan versi: dokumen ini mengikuti Jowo v0.48.1, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


Patch v0.48.1 memperbaiki seret bilah gulir di editor
Raster: menyeret jempol bilah gulir tegak sekarang
memindahkan tampilan teks dan hasilnya bertahan, pegangan
jempol mengikuti titik tekan supaya tampilan tidak
melompat, dan menyeret pilihan melewati tepi bawah area
kode menggulir tampilan selama tetikus bergerak di luar
tepi itu. Isi bahasa sama dengan v0.48.0.

## Tujuan

Setelah bab ini kamu bisa memakai IDE Jowo di Linux
ARM64/x86_64 dan Windows. Tampilannya **Hitam
Perak**. Mode Otomatis memakai renderer raster buatan Jowo
sendiri sejak v0.36.0 (lihat bagian "Mode Raster" di bawah);
mode Raster, HTML/CSS lewat modul `trapan`, dan native
cadangan GTK3 Linux/Win32 Windows bisa dipilih manual,
lima tema dari satu button **Tema** (bawaan Hitam Perak),
target **Bangun** Linux aarch64/Linux x86_64/Windows x86_64,
banyak tab, sidebar Proyek + Struktur, pencarian Ctrl+P,
Rapikake, Peling, Priksa Hansip, Bangun (kompile), dan Jalan
(lakokake), dan batas-batasnya. Tanpa minimap,
tanpa menu putih kuno, tanpa button duplikat, dan tanpa
AI/Git/Terminal palsu.

Riwayat singkat: IDE v0.18.2 kaca teal glossy terbukti bisa
dikompile normal di perangkat pengguna (21 Desember 2026),
tetapi tampilannya dinilai kuno dan banyak button duplikat.
v0.19.0 adalah perombakannya sesuai arah yang dipilih
pengguna: HTML/CSS sebagai tampilan utama, native sebagai
cadangan agar tetap jalan di perangkat pengguna, warna bawaan hitam
perak, sidebar dan panel bawah bisa disembunyikan, tanpa
minimap, dan tema dipilih lewat satu button Tema. Bukti
v0.19.0 sendiri baru di VM/Xvfb/Wine/qemu; HP ARM64,
dan PC Windows sungguhan belum terbukti sampai pengguna
melaporkan — jangan klaim v0.19.0 sudah terbukti di Windows.

## Konsep

- IDE adalah program Jowo sendiri dengan struktur berkas nyata,
  pola resmi contoh aplikasi Jowo (`inti.jowo` kode utama,
  `tampilan.jowo` antarmuka, `src/data.jowo` data/pengaturan):

  ```text
  ide-jowo/
    inti.jowo        pintu masuk + alur utama
    tampilan.jowo    antarmuka native cadangan
    src/
      data.jowo      pengaturan/data (tanpa UI)
      aksi.jowo      tumindak editor (tab, berkas, piranti)
      kahanan.jowo   keadaan editor
      logika.jowo    fungsi murni editor
      raster.jowo    logika mode Raster (v0.36.0)
    aset-raster/     index.html + gaya.css subset Raster (tanpa JS)
    aset/
      index.html     tampilan utama HTML
      gaya.css       gaya tampilan utama
      aplikasi.js    penghubung tampilan HTML ke logika Jowo
  ```

  Satu struktur yang sama untuk Linux dan Windows, bukan fork.
  Karena `data` adalah nama modul baku Jowo, impornya memakai
  alias `nganggo "src/data.jowo" dadi data_editor`.
- Logika editornya satu, di Jowo. Tampilan HTML/CSS (lewat `trapan`, bab 22) dan tampilan
  native (GTK3 di Linux, Win32 di Windows, lewat `gui`, bab 10)
  mengirim perintah yang sama ke logika itu. Satu proses hanya
  menjalankan **satu putaran pesan pada satu waktu**
  (`trapan.mlaku` atau `gui.mlaku`, berurutan, bukan
  bersamaan). Sampai v0.18.4 kompiler menolak `gui` + `trapan`
  bersama di Windows; sejak v0.19.0 kombinasi itu boleh
  berurutan, jadi IDE ini satu binari untuk Windows x86_64.
  `gui` + `webview2` dan `trapan` + `webview2` tetap ditolak
  di Windows.
- **Mode tampilan** dipilih di dalam IDE lewat button **Tema**:
  **Otomatis** (bawaan), **Raster**, **HTML/CSS**, atau **Native**.
  Pilihan **tersimpan dan berlaku sesudah IDE dibuka ulang**
  (restart), bukan langsung mengganti tampilan yang sedang
  jalan. Sejak v0.19.1, mode Otomatis: di Linux
  proot/Andronix (HP) atau RAM di bawah 4 GiB, Otomatis
  langsung membuka Native yang ringan tanpa memuat WebKit
  dan tanpa dialog; alasan bahasa Indonesia tampil di bilah
  status dan panel, dan berkas pengaturan tetap Otomatis.
  Di desktop x86_64 RAM cukup Otomatis memakai HTML/CSS; di
  Windows HTML/CSS dicoba dulu. Bila WebView tidak tersedia
  atau HTML gagal, muncul **dialog pesan bahasa Indonesia
  yang jelas**, lalu native cadangan dibuka — tidak hilang
  diam-diam. Mode HTML/CSS manual tetap dihormati persis di
  mesin apa pun (di HP bisa terasa berat, ada peringatan
  ringan); mode Native langsung membuka native.
- **Prasyarat mode HTML/CSS per platform:**
  - Linux: WebKitGTK 4.1 + GTK3 (pustaka sistem). Di
    Ubuntu/Debian ARM64 proot di HP ini lebih berat daripada
    native; mode Native paling ringan di sana.
  - Windows sungguhan: WebView2 Evergreen Runtime terpasang
    **dan** `WebView2Loader.dll` (+ lisensinya) di samping
    `.exe` — kompiler menyalin loader itu otomatis saat
    mengompile program `trapan`/`webview2` untuk Windows.
  - **Tanpa WebView2 Runtime HTML tidak jalan** karena Runtime itu
    tidak ada di sana. Jalurnya dialog bahasa Indonesia lalu
    tampilan native Win32. Itu memang rancangan cadangannya,
    bukan kerusakan pemasangan.
- **Source dan aset IDE tertanam, pustaka tetap di samping
  kompiler.** Source IDE menjadi kode mesin di binari editor.
  Aset HTML/CSS/Raster, font raster, lisensinya, dan ikon
  juga tertanam; folder aset di samping binari dipakai bila
  lengkap, bila hilang IDE menulis salinan tertanam ke folder
  konfigurasi pengguna. Folder `pustaka/` tetap harus di
  samping binari kompiler `jowo`/`jowo.exe` satu versi,
  karena kompiler membacanya saat mengompile program
  pengguna. Editor bukan satu berkas penuh untuk kompile.
- **Lima tema, satu button Tema.** Warna bawaan **Hitam
  Perak**. Button Tema membuka pilihan Hitam Perak, Teal Baja,
  Biru Profesional, Terang Bersih, dan Gelap, sekaligus mode
  tampilan di atas. Tema tersimpan dan berlaku untuk HTML
  maupun native. Pengaturan lama dimigrasikan aman:
  `glossy`/`kaca-perak` menjadi Teal Baja, `terang`/`padhang`
  menjadi Terang Bersih, `peteng` menjadi Gelap; pengaturan
  baru mulai Hitam Perak.
- Button utama hanya Buka, Simpan, Jalan, dan Bangun,
  masing-masing sekali. Bantuan hanya ikon `?` berisi cerita
  kenapa Jowo dibuat. Area kode paling luas; sidebar dan panel
  bawah bisa disembunyikan (Ctrl+B/Ctrl+J, dan di native juga
  tombol Sidebar/Panel yang terlihat di bilah status).
- IDE mencari binari `jowo`/`jowo.exe` di samping editor, di
  folder induknya, lalu di PATH (di .deb juga
  `/usr/lib/jowo/jowo` dan `/usr/bin/jowo`). Paket yang benar
  tidak butuh pengaturan lingkungan apa pun.
- Rapikake, Peling, dan Priksa Hansip tidak butuh `rustc`.
  Bangun/Jalan memakai **backend asli** secara eksplisit dari
  editor, di Linux maupun Windows, jadi tidak butuh `rustc`;
  fitur/target yang belum didukung backend asli ditolak jelas di panel.
  Flag lama `--backend=rust`/`--rust` dari terminal kini
  galat migrasi; hapus flag itu.
- Tidak ada fitur palsu: tidak ada Git, AI Asisten, atau
  Terminal hiasan. Pencarian Ctrl+P, Struktur, dan panel
  Masalah/Hansip semuanya bekerja sungguhan (di bawah).

## Cara menjalankan satu per satu

Di Linux ARM64/x86_64 dengan layar, dari paket/.deb:

```bash
jowo-editor
jowo-editor inti.jowo
```

Boleh memberi lebih dari satu berkas. Berkas yang belum ada
dianggap berkas baru di jalur itu. Tanpa argumen, IDE membuka
proyek dan berkas terakhir yang tersimpan bila masih ada.
Folder `aset/` di samping binari dipakai bila lengkap; bila
hilang, salinan tertanam dipakai. Mode HTML Linux butuh
WebKitGTK, mode Native hanya GTK3.

Di Windows: klik `jowo-editor.exe` di folder paket yang sama
dengan `jowo.exe` dan `pustaka/`; aset IDE tertanam. Karena WebView2
Runtime tidak ada, sesudah dialog bahasa Indonesia tampilan
native Win32 yang dibuka. Subsystem tetap konsol, jadi jendela
konsol pendamping ikut terbuka dan diagnosis terlihat.

Dari sumber di pohon proyek (Linux):

```bash
jowo hansip ide-jowo/inti.jowo
jowo --backend=asli ide-jowo/inti.jowo -o jowo-editor
./jowo-editor
```

Sesudah kompile dari sumber, salin/pertahankan folder `aset/`
di samping `jowo-editor` hasil kompile sebelum menjalankannya
dalam mode HTML.

## Memakai editor

- **Tab:** satu tab per berkas; isi, kursor, breadcrumb, dan
  tanda belum tersimpan sendiri-sendiri. Berkas yang sudah
  terbuka tidak dibuka dua kali, tabnya yang dipilih. Menutup
  tab belum tersimpan bertanya dulu; keluar juga bertanya. Tab
  terakhir yang ditutup diganti berkas baru supaya jendela
  tidak kosong.
- **Sidebar Proyek + Struktur:** pohon berkas proyek dan daftar
  fungsi/wangun berkas aktif; klik baris Struktur
  melompatkan kursor ke fungsi itu, dan breadcrumb di atas
  kode menunjukkan `proyek › berkas › fungsi()`. Ctrl+B
  menutup/membuka sidebar; di native ada juga tombol Sidebar
  di bilah status.
- **Buka Folder (Ctrl+O, v0.45.1):** dialog pemilih folder
  satu tingkat demi satu tingkat — klik folder untuk masuk,
  tombol Induk untuk naik, atau ketik jalurnya lalu pilih
  Buka Folder Ini. Lima folder terakhir dibuka ditampilkan
  di dialog yang sama. Pohon sidebar dimuat seperlunya:
  isi folder baru dibaca saat folder itu dibuka lalu
  disimpan di cache, jadi folder besar tidak membuat
  editor lambat.
- **Membuka dari menu aplikasi (v0.45.2):** ikon menu
  menjalankan peluncur `jowo-editor-luncur`, bukan editor
  langsung. Peluncur ini melengkapi lingkungan menu yang
  sering lebih terbatas daripada terminal (layar `DISPLAY`,
  `XAUTHORITY`, `HOME`, `PATH`, folder kerja) tanpa
  menimpa nilai sesi yang benar, mencatat setiap
  peluncuran ke `~/.cache/jowo/launcher.log`, dan
  menampilkan dialog galat bahasa Indonesia yang menyebut
  sebab dan jalur log bila editor gagal dibuka atau
  berhenti terlalu cepat. Jadi kalau ikon menu tidak
  membuka apa-apa, sebabnya tertulis di log itu, bukan
  hilang diam-diam. Log startup editor sendiri ada di
  `~/.config/jowo/editor-startup.log`. Cara ini terbukti
  di HP pada 25 Desember 2026: editor v0.45.2 terbuka
  dari menu Fedora LXQt sesudah `xterm` dipasang, dan
  Laras serta Ruang Jowo berjalan mulus di sana.
- **Pencarian Ctrl+P:** mencari berkas proyek dari cache
  daftar berkas (bisa disaring sambil mengetik), perintah
  IDE, dan Bantuan. Klik baris hasil membuka berkas,
  menjalankan perintah, atau membuka Bantuan. Escape
  menutup hasil.
- **Autocomplete:** saran muncul saat mengetik untuk berkas
  sampai 16 KB; di berkas yang lebih besar saran tidak
  dipindai setiap ketukan, tetapi Ctrl+Space tetap bisa
  memintanya kapan pun.
- **Tanpa minimap:** sejak v0.19.0 minimap dihapus sesuai
  pilihan pengguna supaya area kode paling luas. Melompat
  antar-fungsi lewat Struktur atau Ctrl+P.
- **Cari/ganti:** Ctrl+F, hanya tampil saat dibutuhkan, Escape
  menutup. Ganti semua bekerja per byte UTF-8 utuh.
- **Panel bawah:** Ctrl+J menutup/membuka; di native ada juga
  tombol Panel di bilah status. Tabnya **Jalan** (hasil
  Jalan/Bangun terakhir), **Masalah** (baris galat/peling
  piranti terakhir), dan **Hansip** (hasil Priksa Hansip
  terakhir). Panel yang muncul sementara saat Jalan/masalah
  **tidak menimpa pilihan panel tersimpan**, di HTML maupun
  native. Keluaran mengalir sedikit-sedikit, ada tombol
  Batalake, dan hanya satu alat berjalan pada satu waktu.
- **Status bar:** proyek/berkas aktif, cacah masalah, baris/
  kolom kursor, tema/mode aktif, target Bangun, dan keadaan
  siap/proses.
- **Pintasan:** Ctrl+N/O/S/W, Ctrl+Shift+S (simpan sebagai),
  Ctrl+F, Ctrl+P, Ctrl+B (sidebar), Ctrl+J (panel),
  Ctrl++/Ctrl+- (ukuran aksara), F5 Jalan, Escape menutup
  cari/ganti.
- **Tema dan mode:** dipilih dari dalam aplikasi lewat satu
  button **Tema** (lima tema + mode Otomatis/HTML/CSS/Native),
  bukan berkas yang harus disunting atau terminal. Pilihan
  tema/mode/sidebar/panel tersimpan di pengaturan pengguna:
  Linux `~/.config/jowo/editor-pengaturan.txt`, Windows
  `%APPDATA%\Jowo\editor-pengaturan.txt`, dan berlaku sesudah
  IDE dibuka ulang.

## Alat di dalam editor: Jalan lawan Bangun

- **Rapikake** (formatter) dan **Peling** (linter) bekerja atas
  isi tab saat ini lewat stdin, jadi berkas belum tersimpan
  tetap bisa. Hasil Rapikake dibuang dengan pesan jelas bila
  tab berubah atau ditutup selama berjalan; ketikan baru tidak
  pernah ditimpa.
- **Priksa Hansip** menyimpan tab dulu (impor relatif dan modul
  proyek butuh berkas sungguhan), lalu menjalankan
  `jowo hansip <berkas>`: sintaks, modul, nama, tipe, memori,
  dan peling bocor, tanpa `rustc` dan tanpa binari. Galat
  `Bosok! Kode mu bosok!` membuat kursor melompat ke tab dan
  baris galat, dan baris masalahnya masuk panel Masalah.
  Hansip CLI sendiri tidak memeriksa target Bangun terpilih.
- **Target Bangun dipilih di dalam IDE** dan **terlihat di
  samping Bangun sebelum ditekan**: **Linux aarch64**
  (`aarch64-unknown-linux-gnu`), **Linux x86_64**
  (`x86_64-unknown-linux-gnu`), atau **Windows x86_64**
  (`x86_64-pc-windows-gnu`). Pilihan **tersimpan** di
  pengaturan dan berlaku di HTML/CSS maupun native; bawaannya
  mesin saat ini. Hasil diberi **akhiran target** —
  `program-linux-aarch64`, `program-linux-x86_64`,
  `program-windows-x86_64.exe` — supaya hasil antar-target
  tidak saling menimpa. Ini cross-compile dari mesin yang
  sama, termasuk dari Ubuntu ARM64 di HP: misalnya IDE di HP
  bisa Bangun untuk Windows x86_64 lalu `.exe`-nya dicoba di Windows tanpa Rust/rustc.
- **Bangun** menyimpan tab dulu (dialog bila belum ada namanya;
  batal berarti tidak ada yang dijalankan), lalu mengompile
  untuk target terpilih dan menulis binari ber-akhiran target
  di samping berkas. Berkas lepas di folder mana pun bisa
  dibangun tanpa proyek, dan pohon proyek disegarkan sesudahnya
  supaya binarinya langsung terlihat. Di proyek Laras, Bangun
  menyimpan semua tab kotor di proyek itu, mengompile semua
  template `.cithakan`, lalu menulis binari aplikasi ke
  `asil/`; panel menyebut jalur persis dan ukurannya, dan
  folder `asil/` tampil terbuka di pohon proyek. Template
  rusak membuat Bangun gagal dengan galat yang terlihat di
  panel, dan binari lama dinyatakan tidak diperbarui.
  Sebelum kompile, panel menjelaskan modul
  yang tidak tersedia di target terpilih sejauh diketahui dari
  berkas aktif (misalnya `webkit` di Windows, `webview2` di
  Linux) beserta prasyaratnya — lihat tabel modul per target
  di bawah.
- **Jalan selalu memakai mesin saat ini.** Jalan mengompile
  untuk mesin yang menjalankan IDE lalu menjalankan hasilnya
  di folder berkas itu dengan batas waktu panel (bawaan 60
  detik); pilihan target Bangun tidak mengubah Jalan, dan
  hasil target lain tidak dijalankan — itu dijelaskan di
  panel. Lewat batas atau dibatalkan, sekelompok prosesnya
  dimatikan. Stdin program kosong, jadi program yang butuh
  ketikan (`takon()`) atau server yang hidup lama lebih cocok
  di terminal.

Semua alat berjalan sebagai proses latar tanpa shell, setiap
argumen terpisah, dengan batas waktu dan batas keluaran yang
jelas, dan jendela tetap bisa dipakai selama berjalan (bab 13).

### Modul per target Bangun

| Modul | Linux aarch64/x86_64 | Windows x86_64 |
|---|---|---|
| inti, `data`, `sistem`, `media`, `web` | ya | ya |
| `gui` | GTK3 (pustaka sistem) | Win32 bawaan |
| `trapan` | WebKitGTK 4.1 + GTK3 | WebView2 Runtime + `WebView2Loader.dll` di samping `.exe`; tidak jalan tanpa WebView2 Runtime |
| `webkit` | ya (khusus Linux) | ditolak jelas |
| `webview2` | ditolak jelas | WebView2 Runtime + loader; tidak jalan tanpa WebView2 Runtime |
| `layanan` | ya | ya, kecuali Argon2id/PostgreSQL Windows ditolak jelas |

Kombinasi di Windows: `gui` + `trapan` boleh berurutan satu
putaran pesan sejak v0.19.0; `gui` + `webview2` dan
`trapan` + `webview2` tetap ditolak. Di Linux `gui` + `trapan`
berbagi GTK yang sama. Aset aplikasi `trapan` (folder `aset/`
aplikasimu) tetap harus ikut di samping binari hasil
Bangun, sama seperti aset IDE sendiri.

## Tema, mode, dan pengaturan tersimpan

1. Tekan button **Tema**: pilih satu dari lima tema (bawaan
   Hitam Perak) dan mode tampilan Otomatis/HTML/CSS/Native.
   Tema berlaku untuk HTML maupun native; mode berlaku sesudah
   IDE dibuka ulang.
2. Tutup lalu buka lagi editornya: tema, mode, sidebar/panel,
   target Bangun, proyek terakhir, dan berkas terakhir
   **disimpan** di berkas pengaturan pengguna editor (Linux
   `~/.config/jowo/editor-pengaturan.txt`, Windows
   `%APPDATA%\Jowo\editor-pengaturan.txt`) dan dipakai lagi.
   Berkas itu ditulis editor sendiri, tidak perlu kamu sunting;
   bila jalurnya tidak bisa ditulis, pengaturan hanya berlaku
   sesi itu dan editor tetap jalan.
3. Pengaturan lama dimigrasikan aman: `glossy`/`kaca-perak`
   menjadi Teal Baja, `terang`/`padhang` menjadi Terang
   Bersih, `peteng` menjadi Gelap; nilai tak dikenal kembali
   Hitam Perak/Otomatis.

Rupa tiap platform ada batasnya:

- **Linux mode HTML:** tampilan HTML/CSS lewat WebKitGTK;
  butuh WebKitGTK 4.1 terpasang dan lebih berat RAM daripada
  native, terutama di proot HP.
- **Linux mode Native:** GTK3; paling ringan, pilihan aman di
  Ubuntu/Debian ARM64 proot di HP.
- **Windows mode HTML:** butuh WebView2 Evergreen Runtime +
  `WebView2Loader.dll` di samping `.exe`.
- **Windows mode Native:** Win32; sudut
  tombol/panel/tab membulat terisi, bukan kotak menonjol;
  scrollbar/dialog tetap rupa sistem Windows, gradien/hover
  terbatas. Di Windows inilah jalur yang dipakai karena
  WebView2 Runtime tidak ada.

## Mode Raster (v0.36.0)

Mode **Raster** menggambar tampilan IDE Hitam Perak dengan
renderer raster murni Jowo (bab 29): logika editornya
`ide-jowo/src/raster.jowo`, tampilannya aset HTML/CSS subset
`ide-jowo/aset-raster/` **tanpa JavaScript**, tanpa
WebKit/WebView2/GTK. Cara memakainya:

1. Sejak v0.36.0 mode **Otomatis memilih Raster** di Linux
   dan Windows, sesudah harness gerbang IDE raster lulus di
   VM (1024x640 dan 1180x760, proyek besar, ketik, Ctrl+S
   ke disk, dialog, lima tema, soak). Mode tersimpan lama
   `raster`/`native` dihormati; `html` tersimpan di HP/proot
   diganti Raster dengan pemberitahuan (pengaturan tidak
   diubah), di desktop tetap HTML/CSS.
2. Bila jendela Raster gagal dibuat atau asetnya tidak
   ketemu, IDE menampilkan pesan bahasa Indonesia lalu
   membuka tampilan **native cadangan** dalam proses yang
   sama — tidak hilang diam-diam.
3. Folder `aset-raster/` di samping binari dipakai bila
   lengkap; bila hilang, aset Raster + font + ikon tertanam
   ditulis ke folder konfigurasi pengguna.

Di mode Raster, yang sudah jalan: pohon proyek besar (daftar
virtual, saringan berkas), buka/simpan/baru, tab bertanda
kotor dengan konfirmasi tutup/timpa, editor monospace
dengan nomor baris dan sorot sintaks Jowo, kursor/seleksi,
undo/redo, clipboard, cari/ganti, gulir, dialog
berkas/pengaturan/Bantuan, target Bangun Linux aarch64,
Linux x86_64, dan Windows x86_64, Jalan/Bangun/Priksa
Hansip dengan hasil/galat di panel bawah, satu button Tema
(lima tema tersimpan), sidebar/panel bisa disembunyikan,
tanpa minimap dan tanpa button duplikat.

Batas mode Raster saat ini:

- Hasil Jalan/Bangun/Hansip yang berjalan di latar muncul
  sendiri lewat timer berkala renderer (500 ms); tombol
  **Anyari** di panel tetap ada untuk memeriksa sekarang.
- Menutup jendela dengan tab kotor meminta konfirmasi
  lewat kait sebelum tutup renderer dan bisa dibatalkan;
  Escape menutup dialog; pembatas sidebar/panel bisa
  diseret.
- Bukti mode Raster baru VM Linux/Xvfb; HP ARM64,
  dan PC Windows sungguhan belum terbukti sampai pengguna
  melaporkannya.

## Source IDE terpisah: kompile sendiri

Source IDE juga diberikan terpisah sebagai
`ide-jowo-source-v0.19.0.zip` (inti.jowo, tampilan.jowo,
src/data.jowo, src/aksi.jowo, src/kahanan.jowo,
src/logika.jowo, aset/, README, ikon), selain ikut paket
source. Prasyarat: kompiler `jowo` v0.19.0 dengan folder
`pustaka/` di sampingnya satu versi; folder `src/` dan `aset/`
harus ikut di samping `inti.jowo`/`tampilan.jowo` saat
mengompile. Backend asli tidak butuh Rust/rustc.

Ubuntu/Debian aarch64 di HP (dan Linux x86_64), dari folder
hasil ekstrak zip source IDE — siap salin-tempel:

```bash
jowo --backend=asli inti.jowo -o jowo-editor
./jowo-editor
```

Windows, dari folder hasil ekstrak (`jowo.exe` dan
folder `pustaka/` di sampingnya) — siap salin-tempel:

```bat
jowo.exe --backend=asli inti.jowo -o jowo-editor.exe
jowo-editor.exe
```

Cross-compile dari Linux (termasuk Ubuntu ARM64 di HP) untuk
Windows x86_64:

```bash
jowo --backend=asli --target x86_64-pc-windows-gnu inti.jowo -o jowo-editor.exe
```

Sesudah kompile, aset IDE sudah tertanam di binari editor.
Untuk mode HTML di Windows tetap wajib
**`WebView2Loader.dll` + lisensinya di samping `.exe`**
(kompiler menyalin loader itu otomatis; WebView2 Runtime tetap
prasyarat sistem dan tidak selalu ada).

Di terminal, target bawaan `jowo kompile` sejak v0.19.0 adalah
**mesin saat ini (host)**: tanpa `--target`, kompile di Linux
aarch64 menghasilkan ELF aarch64, di Linux x86_64 ELF x86_64,
di Windows PE x86_64. `--target` hanya untuk
cross-compile ke target lain.

## Kode lengkap kecil untuk dicoba di editor

Buat tab baru, isi, simpan sebagai `halo.jowo`, lalu Priksa
Hansip dan Jalan:

```jowo
nulis "Sugeng rawuh, donya!"
iki a = 10
iki b = 32
nulis "10 + 32 =", a + b
```

Keluaran di panel Jalan:

```text
Sugeng rawuh, donya!
10 + 32 = 42
```

Lalu ubah baris pertama menjadi `iki x: tulisan = 42` dan
Priksa Hansip. Editor menampilkan pesan Hansip, melompat ke
baris galat, dan baris masalahnya muncul di panel Masalah:

```text
Bosok! Kode mu bosok!
Hansip nolak kodene: jinisinge ora cocog.
```

Pesan lengkapnya menyebut sebab (`Sebabe:`) dan cara
memperbaiki (`Ndandani:`) dalam bahasa Jawa; itu memang pesan
Hansip dan tidak diterjemahkan.

## Batasnya

- Bukti v0.19.0 baru VM/Xvfb/Wine/qemu (suite
  `uji/ide_jowo_0190_e2e.py`); HP ARM64 dan PC
  Windows sungguhan belum terbukti sampai pengguna melaporkan.
  Yang terbukti di perangkat pengguna adalah kompile IDE
  v0.18.2 sebelumnya, bukan tampilan Hitam Perak v0.19.0.
- Mode HTML tidak jalan tanpa WebView2 Runtime (tidak ada WebView2
  Runtime) dan lebih berat di proot HP; native cadangan adalah
  jalur yang didukung di sana.
- Aset IDE tertanam di binari editor; `pustaka/` tetap wajib
  di samping kompiler satu versi untuk kompile program.
- Berkas yang sama dikenali dari jalur mutlak tekstual (di
  Windows tanpa peduli huruf besar/kecil); symlink/junction ke
  berkas yang sama boleh menjadi tab kedua.
- Urutan tab tidak bisa diseret. Keadaan sesi (tab terbuka,
  ukuran aksara) tidak disimpan antarjalan; yang disimpan
  tema, mode, sidebar/panel, target Bangun, proyek terakhir,
  dan berkas terakhir.
- Struktur dilewati untuk berkas sangat besar; batas berkas
  editor 2.000.000 byte, pewarnaan sintaks maks 500.000 aksara.
- Sejak v0.15.1 hex editor tidak lagi disertakan dalam paket
  pengguna; cukup IDE Jowo berikon desktop dan `jowo` sebagai
  inti.
- Skrip/paket versi lama jangan dipakai untuk v0.19.0: pakai
  hanya `pasang-jowo-0.19.0.sh`/`uji-jowo-0.19.0.sh` dan zip
  berversi v0.19.0 untuk rilis ini.

## Latihan kecil

1. Buka folder proyek, cari berkasnya dengan Ctrl+P, lalu klik
   fungsi di Struktur untuk melompat. Sembunyikan sidebar
   (Ctrl+B) dan panel (Ctrl+J), lalu buka lagi.
2. Lewat button Tema ganti tema dan mode Native, tutup IDE,
   buka lagi: pilihanmu harus tetap dipakai.
3. Pilih target Bangun Windows x86_64 dari Ubuntu HP, Bangun
   contoh GUI kecil bab 10, lalu coba
   `program-windows-x86_64.exe` hasilnya di Windows. Jalan
   tetap menjalankan versi mesin saat ini.

## Kesalahan umum

- **Editor tidak menemukan kompiler.** Pastikan `jowo`/`jowo.exe`
  dan `pustaka/` satu versi berada di paket yang sama dengan
  editor; jangan pisahkan.
- **Mode HTML gagal / dialog lalu native terbuka.** Di Linux
  WebKitGTK belum terpasang, di Windows WebView2 Runtime/loader
  belum ada, di Windows memang tidak ada Runtime. Itu jalur
  cadangan yang dirancang; pasang prasyaratnya atau pakai mode
  Native.
- **Aset samping tidak ketemu.** IDE memakai salinan
  tertanam di folder konfigurasi pengguna dan menyebutnya
  di panel/log; bila penulisan gagal, sebabnya disebut.
- **Hasil Bangun tidak bisa dijalankan.** Target Bangun bukan
  mesin saat ini (misalnya hasil Windows di Linux). Jalan
  selalu mesin saat ini; hasil target lain dijalankan di
  mesin targetnya.
- **Fitur/target yang belum didukung backend asli ditolak saat Bangun.** Itu
  batas backend asli; tidak ada backend lain untuk beralih.
  Rapikake/Peling/Hansip tetap jalan tanpa `rustc`.
- **Program server/ketikan dijalankan dari editor.** Stdin
  kosong dan ada batas waktu; pakai terminal.
