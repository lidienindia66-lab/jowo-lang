# Jowo — bahasa pemrograman berbahasa Jawa

Jowo adalah bahasa pemrograman yang kata kuncinya memakai bahasa
Jawa dan berjalan native di sistem operasi.
Jowo dibuat untuk pemula yang ingin belajar pemrograman
memakai bahasa Jawa sehari-hari.

Contohnya sesederhana ini:

```jowo
nulis "Sugeng rawuh, donya!"
iki jeneng = "Budi"
nulis "Halo,", jeneng
iki a = 10
iki b = 32
nulis "10 + 32 =", a + b
```

Kalau dijalankan, keluarannya:

```text
Sugeng rawuh, donya!
Halo, Budi
10 + 32 = 42
```

Beberapa kata yang akan sering kamu temui:

| Kata | Artinya |
|---|---|
| `nulis` | mencetak ke layar |
| `iki` | membuat variabel |
| `yen` … `liyane` | jika … selain itu |
| `nalika` | selama (perulangan) |
| `kanggo … ing … nganti …` | untuk … dalam … sampai … |
| `fungsi` | fungsi |
| `mbalekake` | mengembalikan nilai dari fungsi |
| `bener` / `salah` | benar / salah |
| `nganggo` | memakai modul |
| `wangun` | struktur data buatan sendiri |
| `cocogake` | mencocokkan pola |

Penjelasan di dokumentasi memakai bahasa Indonesia supaya mudah
diikuti pemula. Sintaks, kata kunci, nama API, contoh kode, dan
pesan galat tetap bahasa Jawa — itu memang bahasa Jowo-nya.
Panduan belajarnya ada di folder [dokumentasi/](dokumentasi/README.md),
mulai dari [bab pertama](dokumentasi/01-mulai-15-menit.md).

## Status sekarang

Rilis terakhir adalah **Jowo v0.49.3** (27 Desember 2026),
rilis dengan paket lengkap 14 berkas yang nama dan isinya
dipisah jelas per platform: berkas berlabel `linux` (.deb
aarch64 dan amd64, RPM Fedora aarch64 dan x86_64 yang
ditandatangani kunci GPG proyek, empat skrip pasang/uji/
bootstrap/pasang-rpm, dan kunci publik RPM) hanya berisi
binari dan skrip Linux; berkas berlabel `windows` (paket
Windows x86_64 dan `Setup-Jowo-Windows-x64-v0.49.3.exe`)
hanya berisi .exe, Setup, sertifikat publik, dan contoh
untuk Windows. Source lengkap, source IDE, dan contoh
bersifat netral platform. Yang diperbaiki di v0.49.3:
pencarian cithakan Laras di Windows menerima pemisah `\`
dan perbedaan besar-kecil huruf pada jalur kanonik,
sehingga `laras bangun` contoh-laras tidak lagi gagal
menganggap cithakan keluar dari wadahnya; di Linux
pemisahnya tetap `/` saja dan tidak ada penggantian
pemisah global. Yang berubah di v0.50.0: penyimpanan data
Jowo hanya memakai Pedaringan berkas `.pdn`, tanpa SQL lagi.
Model Laras, autentikasi, sesi, CSRF, cache, antrean kerja,
alur, surat, siaran, jadwal, migrasi, dan contoh aplikasi
semuanya menyimpan data di Pedaringan; API SQL lama
(`bersama_sqlite`, `bersama_postgres`, `pg_*`,
`db_jinis = sqlite`/`postgres`, prentah SQL) ditolak dengan
galat migrasi yang menyebut Pedaringan. Ikon Jowo dan
Pedaringan memakai aksara Jawa ꦗꦮ di paket Linux dan
Windows, termasuk shortcut Desktop/menu dan asosiasi
berkas `.pdn`. Penjelasannya di
[dokumentasi/34-pedaringan.md](dokumentasi/34-pedaringan.md).
Yang berubah di v0.49.2: arena memori
Windows kini di-reserve 4 GiB tetapi hanya 64 MiB awal
yang di-commit, lalu potongan 64 MiB berikutnya
di-commit saat alokasi melewatinya. Sebelumnya tiap
proses Jowo meng-commit 4 GiB sekaligus, sehingga editor
dan kompiler anak bersama-sama membebani commit charge
8 GiB dan kompile contoh besar bisa gagal access
violation di mesin Windows terbatas. Yang berubah di
v0.49.1: kompiler
x86_64 sekarang melakukan stack probing, yaitu menyentuh
tiap halaman tumpukan sebelum rangka besar dipakai,
supaya program dengan rangka besar tidak melewati halaman
jaga di Windows; panel Bangun IDE menampilkan waktu
kompile; dan tampilan glossy menjadi bawaan IDE Native.
Perubahan v0.49.0 tetap ada: rasterizer dihapus dari IDE
dan mode Otomatis memakai tampilan Native, widgetnya
digambar toolkit sistem (GTK3 di Linux, Win32 di
Windows) supaya ringan di berbagai perangkat, termasuk
HP proot dan RDP. Mode HTML/CSS tetap bisa dipilih
manual; pilihan Raster lama diperlakukan sebagai
Otomatis. Isi bahasa sama dengan v0.48.0, termasuk modul
`zstd` dan Arsip Jowo di bawah ini.

Yang baru di v0.48.0 (tetap ada di v0.49.3) adalah modul `zstd`
untuk kompresi Zstandard dan aplikasi contoh Arsip Jowo
di folder `contoh-arsip/` yang ikut paket contoh. Modul
`zstd` mengompres tulisan menjadi rangka Zstandard yang
ditulis sebagai base64url (`zstd.kompres`) dan membukanya
kembali dengan wates ukuran hasil yang menjaga memori
(`zstd.bukak`); di dalamnya modul ini memanggil pustaka
Zstandard sistem lewat FFI di dalam `bebaya` yang diaudit.
Pustaka Zstandard tidak dibundel Jowo: di Linux
`libzstd.so.1` milik sistem dan paket Jowo menyatakannya
sebagai Suggests (.deb dan RPM), bukan syarat
pasang; di Windows letakkan `libzstd.dll` 64-bit di
samping berkas program. Bila pustakanya tidak ada, program
mendapat galat yang jelas lewat `zstd.kasedhiya()` dan
`zstd.galat()`, bukan berhenti mendadak. Arsip Jowo
mengarsipkan berkas dan folder menjadi satu berkas
`.jarsip` terkompresi, dan dengan `--sandi` seluruh isinya
termasuk daftar nama berkas dienkripsi AES-256-GCM dengan
kunci turunan sandi. Penjelasan ramah pemulanya di
[dokumentasi/33-zstd-arsip.md](dokumentasi/33-zstd-arsip.md).
Jumlah kata kunci tetap 57.

Yang baru di v0.47.0 (tetap ada di v0.49.3) adalah kata kunci
`fungsi` untuk membuat fungsi, menggantikan `upomo`. Kode
lama yang memakai `upomo` ditolak dengan pesan migrasi, dan
`jowo migrasi` memperbaruinya. Tipe cekelan ikut berganti
menjadi `fungsi(...)`, `fungsi_owah`, dan `fungsi_siji`.

Yang baru di v0.46.2 (tetap ada di v0.49.3) adalah pengerasan
binari: program Linux statis sekarang PIE (bisa dimuat di
alamat acak) dan program Windows memakai Control Flow Guard.

Yang baru di v0.46.0 (tetap ada di v0.49.3): modul `gpu` untuk menggambar 3D
dengan kartu grafis lewat Vulkan. API-nya bahasa Jawa
sederhana (`gpu.bukak`, `gpu.gambar_kubus`, `gpu.tutup`),
contoh kubus berputarnya ada di folder `contoh-gpu/`, dan
penjelasan ramah pemulanya di
[dokumentasi/32-gpu-vulkan.md](dokumentasi/32-gpu-vulkan.md).
Modul ini butuh driver Vulkan di mesin yang menjalankannya;
kalau drivernya tidak ada, program berhenti dengan pesan
galat bahasa Jawa yang jelas, bukan hilang diam-diam.
Di lingkungan Linux di HP, driver Vulkan bisa saja tidak
tersedia, jadi bagian ini belum terbukti di HP.

Yang diperbaiki di v0.45.2: membuka IDE dari menu
aplikasi. Di HP editor terbuka normal dari terminal,
tetapi ikon menu tetap tidak membuka apa-apa, karena
lingkungan menu jauh lebih terbatas daripada terminal dan
galatnya tidak punya tempat tampil. Sekarang ikon menu
menjalankan peluncur `jowo-editor-luncur` yang melengkapi
lingkungan menu seperlunya (layar, `HOME`, `PATH`, folder
kerja) tanpa menimpa nilai sesi yang benar, mencatat
setiap peluncuran ke `~/.cache/jowo/launcher.log`, dan
menampilkan dialog galat bahasa Indonesia bila editor
gagal dibuka. Skrip pasang menulis launcher itu ke semua
lokasi menu yang bisa ditulis, termasuk menu sistem dan
rumah pengguna lain bila folder rumah sesi grafis berbeda
dari terminal. Sesudah itu cara ini terbukti di HP:
pada 25 Desember 2026 editor v0.45.2 terbuka dari menu
Fedora LXQt sesudah `xterm` dipasang, dan Laras serta
Ruang Jowo berjalan mulus di sana.

Yang diperbaiki di v0.45.1: membuka folder proyek di
editor jadi lancar — dialog Buka Folder satu tingkat
demi satu tingkat dengan lima folder terakhir, pohon
berkas yang dimuat seperlunya, Ctrl+P yang bisa disaring
sambil mengetik, dan autocomplete otomatis yang hemat di
berkas besar (Ctrl+Space tetap bisa memintanya).

Yang baru di v0.45.0: kompile inkremental dengan cache
binari dan cache frontend per modul yang aman dari cache
rusak, server `jowo lsp` (diagnostik Hansip, completion,
hover, definisi) plus autocomplete di IDE Raster, dan
dependensi paket dari registry direktori/HTTP statis yang
kamu tunjuk sendiri dengan kunci hash. Fuzzing diperluas
ke belasan ribu kasus; dua temuannya diperbaiki. Panduan:
[dokumentasi/31-inkremental-lsp-registry.md](dokumentasi/31-inkremental-lsp-registry.md).

Yang diperbaiki di v0.44.1: binari aarch64 v0.44.0 kena
`Bus error` saat startup di Ubuntu HP (proot), termasuk
`jowo --version` dan editor, sebelum keluaran apa pun.
Penyebabnya segmen wadah ELF yang ditulis sebagai BSS
`filesz=0` di akhir berkas; v0.44.1 mengembalikannya ke
bentuk v0.43.0 yang terbukti di HP (wadah nol ditulis di
berkas). Penghematan memori dan encoding v0.44.0 tetap.

Yang baru di v0.44.0: memori sesudah gelombang sambungan async surut kembali saat server diam, beberapa salinan data yang tidak perlu dihilangkan, dan binari aarch64 jauh lebih ramping dan program kecil tetap kecil. Di v0.43.0 stabilitas IDE dan aset IDE tertanam di binari editor. Di v0.42.0 kata global lama `jembar` diganti
`wadah`, dan ada `wadah umom` untuk data bersama satu
proses yang wajib memakai pengaman. Kata lama `jembar` sebagai
deklarasi global sekarang ditolak Hansip dengan pesan sebab dan
cara memperbaikinya; ubah proyek lama dengan alat migrasi:

```bash
jowo migrasi --priksa folder-proyek
jowo migrasi folder-proyek
```

`wadah` biasa adalah global salinan/cache per worker/proses:
tiap worker proses terpisah punya salinannya sendiri.
`wadah umom` adalah data bersama di dalam satu proses — semua
fiber/async dalam proses yang sama melihat obyek yang sama —
tetapi antarworker yang berupa proses terpisah tetap salinan
masing-masing, bukan memori bersama antarproses. Karena
bersama, `wadah umom` wajib bertipe pengaman: `atom_utuh`,
`tandha_atom`, `kancing<T>`, `kancing_waca<T>`,
`kunci_waca<T>` lama, `sapisan<T>`, atau `kancing_async<T>`;
tanpa pengaman ditolak Hansip. API pengamannya memakai pola
nama `gawe_*` (membuat), `karo_*` (memakai isi di dalam
cekelan), `isi_*`, `ana_*`, `waca_*`, `coba_cekel_*`, dan
`culake_*`. Contohnya:

```jowo
wadah cacah_awal: utuh = 40
wadah umom cacah: atom_utuh = gawe_atom(0)
```

Penjelasan 57 kata khusus satu per satu — arti, contoh,
fungsi, kegunaan, dan bedanya dengan kata terkait, termasuk
`wadah` lawan `iki`/`tetep`/`wadah umom` — ada di
[dokumentasi/30-kata-kunci.md](dokumentasi/30-kata-kunci.md).
`umom` adalah pengubah `wadah`, bukan kata ke-58.

Beberapa hal tentang Jowo saat ini:

- Kompilernya ditulis dalam Jowo sendiri dan mengompile program
  langsung menjadi binari Linux (x86_64 dan aarch64) atau
  Windows x86_64 (`.exe`). Memasang dan mengompile tidak
  membutuhkan rustc, compiler C, assembler, atau linker.
- Ada pemeriksa bernama **Hansip** yang memeriksa sintaks, modul,
  nama, tipe, dan pemakaian memori sebelum program dikompile.
  Kalau ada yang salah, program ditolak dengan pesan yang
  menyebut tempat salahnya, sebabnya, dan cara memperbaikinya.
- Kata khususnya ada 57: 21 kata kunci inti, 6 kata resmi
  tambahan, dan 30 kata kontekstual yang hanya bermakna khusus
  pada posisi sintaks tertentu, jadi nama lama seperti variabel
  `aman` tetap bisa dipakai. Rinciannya di [KAMUS.md](KAMUS.md),
  penjelasan tiap kata di
  [dokumentasi/30-kata-kunci.md](dokumentasi/30-kata-kunci.md),
  dan contohnya di folder `contoh/`.
- Ada editor bawaan (IDE Jowo). Mode Otomatisnya memakai tampilan Native toolkit sistem (GTK3 di Linux, Win32 di Windows)
  sejak v0.36.0, jadi tidak membutuhkan WebKit, WebView2, GTK,
  atau JavaScript. Mode HTML/CSS dan native tetap bisa dipilih
  manual.
- Untuk web ada server bawaan, mode situs skrip
  (`jowo layani`), dan framework **Laras** untuk aplikasi web
  yang lebih besar. Async adalah milik inti bahasa
  (`bebarengan`/`ngenteni`); Laras hanya framework di atasnya.
- Jowo masih muda. Temuan audit keamanan internal tingkat
  sedang dan rendah (B-01..B-08 dan C-01..C-05 dari audit
  v0.32.0) diperbaiki pada v0.38.0 dengan regresi permanen,
  tetapi belum ada audit independen.
  Jadi jangan anggap Jowo sudah aman mutlak untuk semua
  keperluan; batasnya ditulis apa adanya di
  [dokumentasi/19-keamanan.md](dokumentasi/19-keamanan.md) dan
  [PRODUKSI.md](PRODUKSI.md).

## Hasil uji

Bootstrap v0.49.3 dari source hasil ekstraksi bersih
dengan seed kompiler v0.49.2 menghasilkan
gen2=gen3=gen4 byte-identik (gen1 dari seed lama wajar
berbeda), tanpa Rust dan tanpa toolchain C pada PATH
jebakan, deterministik untuk semua target, dan qemu
aarch64 lulus. Regresi kunci v0.49.3 lulus 124
pemeriksaan, 0 gagal: cithakan Laras Windows 7/7, commit
arena Windows 12/12, stack probing tumpukan 13/13,
kompile editor Windows 23/23 (termasuk bangun di dalam
Wine), dan Hansip 69/69. Selain itu `laras bangun`
contoh-laras dijalankan di Linux dan di Windows lewat
Wine, keduanya menghasilkan binari. Suite penuh belum
dijalankan untuk v0.49.3.

Hasil uji Jowo sendiri di mesin pengembangan (VM Linux
x86_64, qemu aarch64, Xvfb, Wine) untuk v0.49.3,
27 Desember 2026. Ini bukan hasil uji di HP Android
atau PC Windows sungguhan.

- **Cithakan Laras dua platform:** regresi
  `laras_cithakan_windows_e2e` menjaga bentuk statisnya
  (pemisah `\` dan tidak peka huruf hanya di Windows,
  pemisah `/` tetap di Linux, tanpa penggantian pemisah
  global), dan `laras bangun` contoh-laras dijalankan di
  Linux serta di Windows lewat Wine; keduanya menghasilkan
  binari. PC Windows/RDP sungguhan belum terbukti untuk
  v0.49.3.
- **Commit arena Windows bertahap:** regresi
  `arena_commit_windows_e2e` lulus 12/12: secara statis
  tidak ada lagi VirtualAlloc commit 4 GiB sekaligus,
  arena di-reserve lalu commit awal 64 MiB dan lanjutan
  per 64 MiB saat alokasi melewatinya; program alokasi
  tulisan 256 MiB dikompile target Windows dan versi
  Linux-nya jalan benar; contoh GPU dikompile target
  Windows berhasil. PC Windows/RDP sungguhan belum
  terbukti untuk v0.49.3.

- **Modul `zstd` dan Arsip Jowo:** regresi
  `zstd_arsip_e2e` lulus 48/48 tanpa `JOWO_DALAN`: Hansip
  program `nganggo zstd`, roundtrip kompres-bukak (kosong,
  unicode, tingkat 0/1/19/negatif), penolakan hasil yang
  melebihi wates termasuk rangka tanpa ukuran isi yang
  dicatat, data rusak ditolak jelas, interoperabilitas
  rangka dengan pustaka Zstandard sistem, pustaka tidak
  ada menghasilkan galat jelas, serta kompile aarch64 dan
  Windows modul dan contoh arsip. Aplikasi Arsip Jowo
  dikompile dengan modul asli, uji dirinya lulus 29/29,
  dan alur perintah gawe/daftar/bukak polos dan bersandi
  jalan, termasuk nama berkas yang tidak terbaca di arsip
  bersandi dan sandi salah yang ditolak.
- **Kata kunci `fungsi`:** kode baru memakai `fungsi`,
  `fungsi(...)`, `fungsi_owah`, dan `fungsi_siji`. Kode lama
  `upomo` ditolak dengan pesan migrasi. Regresi migrasi kata
  lulus 18/18, termasuk cadangan .bak, komentar dan string
  biasa yang tidak diubah, tabrakan nama yang berhenti tanpa
  menulis, dan jalan kedua yang tidak mengubah apa pun.
  Contoh 57 kata lulus 278/278 dan Hansip 69/69.
- **Editor Windows tidak hilang diam-diam:** regresi
  `editor_windows_hilang_0482_e2e` lulus 38/38. Di Wine,
  mode HTML/CSS tersimpan tanpa WebView2 Runtime jatuh ke
  native cadangan dan tercatat di log startup, mode Raster
  tampil, dan pengaturan rusak tetap membuka editor. Log
  startup terbukti tertulis sejak tahap paling awal dengan
  mode tersimpan dan tahap yang dicapai; folder cadangan
  saat folder konfigurasi utama kosong dibuktikan pada
  jalur Linux dan pemeriksaan urutan rantai Windows.
  PC Windows sungguhan belum terbukti untuk v0.49.3.
- **Seret bilah gulir editor:** regresi
  `editor_seret_gulung_e2e` lulus 11/11 di Xvfb dengan
  kejadian tetikus sintetis: seret jempol bilah gulir
  memindahkan tampilan jauh dan bertahan sesudah jeda,
  pegangan jempol tidak membuat tampilan melompat, roda
  tetikus menggulir dan bertahan, panah bawah sesudah
  gulir manual kembali mengikuti kursor, dan seret
  pilihan melewati tepi bawah menggulir otomatis.
  Renderer IDE lulus 24/24.
- **Bootstrap:** source v0.49.3 dibangun dari kompiler
  v0.49.2 final; gen2=gen3=gen4 byte-identik, tanpa
  Rust dan tanpa toolchain C pada PATH jebakan.
  Deterministik untuk semua target dan qemu aarch64
  lulus.
- **GPU Vulkan:** regresi modul `gpu` lulus 4/4. Di VM
  dengan driver Vulkan perangkat lunak, kubus berputar
  tampil di jendela Xvfb dan lapisan validasi Vulkan
  bersih. Tanpa driver, contoh berhenti dengan galat
  jelas. Pemeriksaan contoh GPU jalan di amd64 dan
  aarch64 (qemu). GPU HP dan PC Windows sungguhan belum
  terbukti.
- **Buka folder IDE:** regresi perilaku dialog folder,
  folder terakhir, pohon berkas, Ctrl+P, dan autocomplete
  berkas besar lulus 32/32.
- **Ikon IDE dan menu aplikasi:** regresi peluncur menu
  memeriksa lingkungan menu minimal, folder rumah sesi
  grafis yang berbeda, launcher hanya di menu sistem,
  hanya di menu pengguna, jalur ber-spasi, dan editor yang
  gagal dibuka; kegagalan wajib menulis log dan dialog
  galat bahasa Indonesia, bukan hilang diam-diam.

Angka v0.45.0 di bawah tetap berlaku sebagai riwayat
pengukuran versi sebelumnya.

- **Kompile inkremental:** regresi 64/64; contoh Laras
  bangun 12,4 detik dingin menjadi 6,8 detik hangat, Ruang
  Jowo 17,3 menjadi 10,0 detik, hasil byte-sama kompile
  bersih dan cache rusak pulih sendiri.
- **LSP/autocomplete:** uji protokol JSON-RPC nyata 45/45
  (diagnostik Hansip posisi benar, completion 57 kata,
  hover, definisi, masukan rusak tidak membuat server
  ambruk) dan autocomplete IDE Raster terbukti di Xvfb.
- **Registry:** uji CLI nyata 50/50 (direktori lokal, HTTP
  statis lokal, konflik, traversal/symlink/hash rusak
  ditolak, luring dari cache).
- **Fuzzing:** 16.618 kasus mutasi deterministik dua seed
  tanpa segfault/hang terkonfirmasi; temuan template
  bersarang dalam dan bita NUL diperbaiki, regresinya
  35/35 dan jalan ulang permukaannya bersih.
- **Patch v0.44.1 tetap:** regresi struktur ELF wadah
  memeriksa tidak ada lagi BSS `filesz=0`; halo aarch64
  jalan di qemu. Bukti patch di HP menunggu uji pengguna.

Angka memori/ukuran v0.44.0 di bawah tetap berlaku sebagai
riwayat pengukuran.

- **Memori dan ukuran:** sesudah 1.000 sambungan menunggu
  lalu diam, PSS inti surut 44,3 menjadi 35,8 MiB dan
  Laras 47,4 menjadi 29,6 MiB. Kompiler aarch64 menyusut
  dari 23.220.488 menjadi 17.010.688 byte. Regresi
  `ram_ukuran_044` lulus 4/4.
- **IDE/aset tertanam:** regresi `ide_stabil_043` lulus 27/27, termasuk editor dipindah sendiri membuka Raster dan font/lisensi/ikon tertanam byte persis. Folder `pustaka/` tetap di samping binari `jowo` untuk kompile.
- **Pesan galat/API:** regresi `galat_api_043` 21/21; alias lama diarahkan peling J011.
- **Login/seed:** regresi `login_seed_043` 30/30 untuk contoh Laras dan Ruang Jowo.
- **Wadah dan wadah umom:** regresi `wadah_umom` lulus
  20/20, termasuk penolakan `jembar` lama, penolakan
  `wadah umom` tanpa pengaman, dan bukti antarworker proses
  terpisah tetap salinan sendiri-sendiri. Migrasi kata lulus
  12/12 dan contoh 57 kata lulus 278/278.
- **IDE di proot:** regresi `ide_proot` lulus 5/5. Ini
  memperbaiki blocker IDE HP v0.41.0: satu sesi Raster yang
  berakhir abnormal membuat startup memaksa mode Native
  (GTK), Native-nya trap, dan penanda startup tidak pernah
  bersih sehingga editor terjebak berulang di Native.
  Sekarang penanda mencatat mode yang gagal, mode cadangan
  yang juga gagal tidak diulang, dan startup berikutnya
  kembali ke Raster/mode tersimpan dengan pemberitahuan;
  log startup memuat `mode_awal` dan `mode_aktif` yang
  akurat. Untuk v0.41.0 yang masih terpasang, jalan
  sementaranya hapus penanda itu lalu buka editor lagi:

  ```bash
  rm ~/.config/jowo/editor-startup-penanda.txt
  jowo-editor
  ```

- **Inti dan keamanan:** registry builtin 43 pemeriksaan
  OK, async inti 14/14, Hansip 69/69, keamanan Hansip/FFI
  63/63 ditambah gerbang 100/100 dan semantik 35/35, dan
  Laras async 44/44.
- **Menu aplikasi di HP:** editor v0.45.2 terbukti
  terbuka dari menu Fedora LXQt di HP sesudah `xterm`
  dipasang pada 25 Desember 2026, dan Laras serta Ruang
  Jowo berjalan mulus di sana. Untuk v0.49.3 sendiri,
  membuka dari menu di HP masih menunggu uji sesudah
  paketnya terpasang.

## Memasang

Paket rilis v0.49.3 lengkapnya 14 berkas, dipisah per platform (Linux, Windows, dan netral):

| Berkas | Untuk apa |
|---|---|
| `jowo-linux-aarch64-v0.49.3.deb` | Linux ARM64 (misalnya Ubuntu/Debian di HP Android) |
| `jowo-linux-amd64-v0.49.3.deb` | Linux x86_64 (Ubuntu/Debian) |
| `jowo-windows-amd64-v0.49.3.tar.gz` | Windows x86_64 |
| `jowo-linux-fedora-aarch64-v0.49.3.rpm` | Fedora ARM64 |
| `jowo-linux-fedora-x86_64-v0.49.3.rpm` | Fedora x86_64 |
| `pasang-jowo-linux-fedora-rpm-v0.49.3.sh` | Linux (Fedora): memasang .rpm di atas (dnf/rpm, pemasangan sistem) |
| `kunci-publik-jowo-linux-rpm.asc` | Linux (Fedora): kunci publik GPG proyek untuk memverifikasi tanda tangan paket RPM |
| `pasang-jowo-linux-v0.49.3.sh` | Linux: memasang .deb di atas tanpa root, termasuk ikon IDE di menu dan Desktop |
| `uji-jowo-linux-v0.49.3.sh` | Linux: menguji hasil pemasangan |
| `bootstrap-jowo-linux-v0.49.3.sh` | Linux: membangun kompiler dari source di HP (butuh `jowo-source-v0.49.3.tar.gz` di folder yang sama) |
| `jowo-source-v0.49.3.tar.gz` | Netral platform: source lengkap |
| `ide-jowo-source-v0.49.3.tar.gz` | Netral platform: source editor saja, siap dikompile sendiri |
| `contoh-jowo-v0.49.3.tar.gz` | Netral platform: contoh-contoh saja |
| `jowo-v0.49.3-SHA256SUMS.txt` | Sidik jari SHA-256 berkas-berkas di atas |

Satu aturan penting: **binari `jowo` dan folder `pustaka/`
wajib satu versi dan tetap bersama.** Jangan mencampur binari
satu versi dengan `pustaka/` versi lain, dan jangan memakai
skrip pemasang versi lama untuk versi baru.

### Di HP (Linux ARM64, tanpa root)

Cara ini untuk HP Android yang menjalankan Ubuntu/Debian ARM64,
termasuk yang `sudo`-nya bukan root sungguhan. Letakkan
`jowo-linux-aarch64-v0.49.3.deb` dan `pasang-jowo-linux-v0.49.3.sh` di satu
folder, lalu:

```bash
bash pasang-jowo-linux-v0.49.3.sh && bash uji-jowo-linux-v0.49.3.sh
```

Skrip mencari .deb-nya sendiri, memasang ke `~/.local/jowo`
tanpa root, membuat perintah `jowo`, `jowo-ngarep`, dan
`jowo-editor` di `~/.local/bin`, dan menulis launcher menu
IDE ke semua lokasi menu yang bisa ditulis (menu pengguna,
Desktop bila ada, menu sistem dan rumah pengguna lain bila
bisa ditulis) supaya ikonnya benar-benar membuka editor.

Sesudah itu periksa:

```bash
jowo --version
```

Hasil yang diharapkan: `jowo 0.49.3 — basa pamrograman Jowo`.
Kalau muncul `jowo: command not found`, folder `~/.local/bin`
belum masuk `PATH`; tutup dan buka lagi terminalnya, atau
jalankan sekali `export PATH="$HOME/.local/bin:$PATH"`.

### Platform lain

Di Fedora ARM64, letakkan `jowo-linux-fedora-aarch64-v0.49.3.rpm` dan
`pasang-jowo-linux-fedora-rpm-v0.49.3.sh` di satu folder, lalu:

```bash
bash pasang-jowo-linux-fedora-rpm-v0.49.3.sh
```

Skrip itu memeriksa sidik jari paketnya lalu memasangnya
dengan dnf (atau rpm bila dnf tidak ada); karena ini
pemasangan sistem, kata sandi administrator bisa diminta.

Paket RPM Jowo ditandatangani kunci GPG proyek **Rilis Jowo**
(sidik jari `026E 8993 8E09 DBF8 5387 B43A D365 70F7 D2B1 C2AA`).
Kunci publiknya ada di berkas `kunci-publik-jowo-linux-rpm.asc`
pada rilis ini (di repo namanya `kunci-publik-jowo.asc`). Impor sekali di Fedora supaya dnf/rpm bisa memverifikasi
tanda tangan paketnya:

```bash
sudo rpm --import kunci-publik-jowo-linux-rpm.asc
```

Di Linux x86_64 (Ubuntu/Debian), pasang paket amd64-nya
dengan `sudo apt install ./jowo-linux-amd64-v0.49.3.deb`. Di
Fedora x86_64, pasang `jowo-linux-fedora-x86_64-v0.49.3.rpm` dengan
`sudo dnf install ./jowo-linux-fedora-x86_64-v0.49.3.rpm`. Paket
Windows x86_64 memakai berkas berlabel `windows` saja:
jalankan `Setup-Jowo-Windows-x64-v0.49.3.exe`, atau ekstrak
paket Windows lalu jalankan `Setup-Jowo.bat` dari folder
hasil ekstraksi: urutannya
memasang sertifikat publik Jowo, menyalin paket ke
`%LOCALAPPDATA%\Programs\Jowo`, membuat shortcut editor
di Desktop dan Start Menu, lalu memverifikasi
`jowo --version` dan kompile contoh GPU. Binari juga bisa
dijalankan langsung dari folder ekstraksi; folder
`pustaka/` wajib tetap di samping binarinya.

## Program pertama

Buat berkas `halo.jowo` berisi contoh di awal README ini, lalu
jalankan:

```bash
jowo halo.jowo
```

Di belakang layar program dikompile dulu lalu hasilnya disimpan
di cache, jadi menjalankan kedua kalinya lebih cepat.

Kalau mau membuat binari yang berdiri sendiri:

```bash
jowo halo.jowo -o halo
./halo
```

Berkas `.jowo` bisa dikompile di folder mana pun tanpa
proyek:

```bash
jowo bangun halo.jowo
jowo bangun /jalur/halo.jowo --target aarch64-unknown-linux-gnu
```

Hasil bawaannya di samping berkas itu. `jowo.proyek` hanya
konfigurasi opsional untuk program yang tumbuh besar. Di
proyek Laras, `jowo bangun inti.jowo` diteruskan menjadi
`jowo laras bangun` supaya semua template `.cithakan`
dikompile dan binari aplikasi masuk `asil/`; template yang
rusak membuat bangun gagal dengan galat yang menyebut berkas,
baris, sebab, dan cara memperbaikinya.

Dari Linux kamu juga bisa membuat `.exe` Windows:

```bash
jowo --target x86_64-pc-windows-gnu halo.jowo -o halo
```

Hasilnya `halo.exe`. Target yang didukung untuk saat ini hanya tiga: Linux
x86_64, Linux aarch64, dan Windows x86_64.


## Hansip, pemeriksa sebelum kode jadi binari

Hansip memeriksa kodemu sebelum dikompile: sintaks, modul dan
impor, nama, tipe, dan memori. Pemeriksaannya belum
sebagus borrow checker, jadi kebocoran memori masih mungkin
terjadi. Untuk memeriksa tanpa mengompile:

```bash
jowo hansip halo.jowo
```

Kalau aman, keluarannya diawali `Hansip: aman.` Kalau ditolak,
pesannya diawali `Bosok! Kode mu bosok!`, lalu menunjukkan
berkas, baris, dan kolom yang bermasalah, tanda `^` di posisi
persisnya, `Sebabe:` (sebabnya), dan `Ndandani:` (cara
memperbaikinya). Galat lingkungan — misalnya berkas tidak
ketemu — tidak dibosokkan, karena itu bukan salah kodemu.

Hansip lolos pun belum berarti semua target
mendukung programmu (misalnya modul `webkit` di Windows
ditolak saat kompile), dan pemeriksaan Hansip masih punya
batas yang ditulis di
[dokumentasi/07-pinjam-dan-memori.md](dokumentasi/07-pinjam-dan-memori.md).

## Editor

IDE Jowo hanya mendukung bahasa Jowo. Tombol utamanya
Buka, Simpan, Jalan, dan Bangun; tidak ada minimap, dan
bahasa lain tidak bisa dikompile di sini. Mode tampilan (Otomatis/HTML-CSS/Native) dan tema
dipilih lewat satu tombol **Tema** dan tersimpan. Target Bangun
— Linux aarch64, Linux x86_64, atau Windows x86_64 — terlihat
di samping tombol Bangun, jadi dari HP pun kamu bisa mengompile
`.exe` lalu mencobanya di Windows. Jalan hanya menjalankan
untuk mesin saat ini.

Membukanya:

```bash
jowo-editor halo.jowo
```

Source IDE menjadi kode mesin di binari editor. Aset IDE
(`aset/` dan ikon)
juga tertanam; folder aset di samping binari dipakai bila
lengkap, bila hilang IDE menulis salinan tertanam ke folder
konfigurasi pengguna. Yang tetap di luar binari editor adalah
folder `pustaka/` di samping binari `jowo`, karena kompiler
membacanya saat mengompile program pengguna.
Rinciannya di [dokumentasi/17-editor.md](dokumentasi/17-editor.md).

## Modul

Program memakai modul dengan `nganggo`. Modul utamanya
diringkas per kebutuhan, bukan dipecah per teknologi kecil:

| Modul | Isinya |
|---|---|
| `web` | Framework web: HTML/CSS/JavaScript, server HTTP, rute, socket TCP |
| `gui` | Jendela dan kontrol native (GTK3 di Linux, Win32 di Windows) |
| `data` | JSON, CSV/papan data, Unicode |
| `sistem` | Waktu/tanggal, proses, berkas, lingkungan |
| `media` | Gambar dan suara |
| `layanan` | Kriptografi, WebSocket, OAuth2, penyimpanan Pedaringan `.pdn` |
| `pedaringan` | Penyimpanan data Jowo berkas `.pdn` (kunci–isi dan dokumen) |
| `webkit` | WebKitGTK, khusus Linux |
| `webview2` | WebView2, khusus Windows, butuh Runtime-nya terpasang |
| `trapan` | Aplikasi desktop HTML/CSS/JavaScript lokal; Linux memakai WebKitGTK, Windows memakai WebView2 |
| `skrip` | API mode situs skrip (`jowo layani`) |
| `laras` | Framework aplikasi web Laras |

Kriptografi memakai pustaka sistem yang terpercaya (OpenSSL di
Linux, BCrypt/Schannel di Windows), bukan rakitan sendiri.
Modul `layanan` jalan di Linux dan Windows, kecuali Argon2id
di Windows yang ditolak dengan pesan jelas. Penyimpanan data
Jowo hanya memakai Pedaringan berkas `.pdn`, tanpa SQL:
model Laras, sesi, cache, antrean, dan contoh aplikasi
semuanya di Pedaringan, dan API SQL lama ditolak dengan
pesan migrasi yang menyebut Pedaringan. Penjelasannya di
[dokumentasi/34-pedaringan.md](dokumentasi/34-pedaringan.md).

Modul buatan sendiri juga bisa. Berkas `hitung.jowo`:

```jowo
iki PAJAK_PERSEN = 10

fungsi karo_pajak(n: utuh) -> utuh:
    mbalekake n + n * PAJAK_PERSEN / 100
```

Berkas `utama.jowo` di folder yang sama:

```jowo
nganggo hitung

iki rega = 15000
nulis "rega:", rega
nulis "karo pajak:", hitung.karo_pajak(rega)
```

`jowo utama.jowo` mencetak `rega: 15000` lalu
`karo pajak: 16500`. Nama modul baku seperti `web` selalu
menunjuk pustaka baku di samping binari; berkas lokal bernama
sama tidak pernah menimpanya.

## Proyek

Untuk program yang lebih besar, buat proyek:

```bash
jowo anyar toko-sari
cd toko-sari
jowo hansip
jowo bangun
./asil/toko-sari
jowo uji
jowo lakokake
```

`jowo anyar` membuat folder berisi `jowo.proyek`, `utama.jowo`,
dan `uji/tuladha.jowo`. `jowo bangun` mengompile proyek menjadi
`asil/toko-sari` (di Windows `asil\toko-sari.exe`). `jowo uji`
mengompile dan menjalankan semua `uji/*.jowo`; uji adalah
program Jowo biasa yang lulus bila kode keluarnya 0.
`jowo lakokake` membangun lalu langsung menjalankannya, dan
argumen program diteruskan sesudah `--`.

Berkas `jowo.proyek` teks biasa, satu `kunci = nilai` per baris:

```text
jeneng = toko-sari
versi = 0.1.0
utama = utama.jowo
```

## Contoh dan dokumentasi

- `contoh/` — contoh 57 kata khusus, satu per satu.
  Indeksnya di [contoh/README.md](contoh/README.md).
- `contoh-laras/` — aplikasi Laras lengkap (situs publik dan
  panel admin).
- `contoh-situs-skrip/` — situs mode skrip, jalankan
  `jowo layani` di folder itu lalu buka alamat lokalnya.
  Akun contohnya ada di README folder itu dan hanya untuk
  belajar di mesin sendiri; mode produksi menolaknya.
- `contoh-raster-jowo/` — aplikasi Absensi Lembur dengan
  renderer raster Jowo.
- `contoh-server-publik/` dan `contoh-server-publik-lanjutan/`
  — server publik dan lanjutannya, contoh deploy di `deploy/`.
- `contoh-ruang-jowo/` — contoh situs tentang Jowo sendiri.
- `contoh-arsip/` — Arsip Jowo: arsip berkas terkompresi
  modul `zstd`, bisa bersandi, dengan skrip pasang dan uji
  serta ikon di Desktop dan menu aplikasi.

Dokumentasi belajar ada di [dokumentasi/](dokumentasi/README.md)
(33 bab, dari program pertama sampai Laras, async inti,
renderer raster, kata kunci satu per satu, GPU Vulkan,
dan kompresi Zstandard serta Arsip Jowo). Dokumen teknis di akar repo:

| Berkas | Isi |
|---|---|
| [SPESIFIKASI.md](SPESIFIKASI.md) | Spesifikasi bahasa |
| [KAMUS.md](KAMUS.md) | Kamus kata kunci dan API |
| [WINDOWS.md](WINDOWS.md) | Jowo di Windows |
| [ABI-BACKEND-ASLI.md](ABI-BACKEND-ASLI.md) | Rincian ABI backend asli |
| [LAYANAN-KRIPTO-WEBSOCKET-OAUTH2.md](LAYANAN-KRIPTO-WEBSOCKET-OAUTH2.md) | Modul `layanan` |
| [PRODUKSI.md](PRODUKSI.md) | Tingkat produksi yang layak, dan yang belum |
| [AUDIT-KEAMANAN.md](AUDIT-KEAMANAN.md) | Audit keamanan internal dan batasnya |
| [dokumentasi/referensi-perintah.md](dokumentasi/referensi-perintah.md) | Semua perintah dan flag CLI |
| [dokumentasi/referensi-modul.md](dokumentasi/referensi-modul.md) | API penting tiap modul |

Riwayat dan batas bukti tiap rilis dicatat di README ini,
dokumentasi, dan halaman rilis GitHub; berkas catatan rilis
lama sudah dihapus dari repo.

Bantuan bawaan kompiler selalu bisa ditanya dengan
`jowo --help`. Teks bantuannya berbahasa Jawa; penjelasan bahasa
Indonesianya ada di referensi perintah di atas.

## Batas yang perlu diingat

- Target hanya Linux x86_64, Linux aarch64, dan Windows x86_64.
- Ulir sungguhan sudah dihapus sejak v0.34.0; pakai async inti
  `bebarengan`/`ngenteni`.
- Modul di platform yang salah ditolak jelas: `webkit` di
  Windows, `webview2` di Linux, dan gabungan tertentu seperti
  `gui` + `webview2`.
- Aplikasi `trapan` dan `webview2` di Windows butuh WebView2
  Runtime, yang tidak selalu ada; di sana editor memakai
  mode Native atau HTML/CSS. Renderer raster bukan browser:
  situs internet, JavaScript, dan SVG tidak didukungnya.
- Aset IDE tertanam di binari editor; folder `pustaka/`
  tetap di samping binari `jowo` untuk kompile.
- Registry paket berupa direktori/HTTP statis yang ditunjuk
  pengguna; tidak ada registry internet publik bawaan.
- Modul `zstd` dan Arsip Jowo butuh pustaka Zstandard
  sistem (`libzstd.so.1` di Linux, `libzstd.dll` 64-bit di
  samping program di Windows) yang tidak dibundel Jowo.
  Paket Linux menyatakannya sebagai Suggests/Recommends,
  bukan syarat pasang, jadi kompiler dan editor tetap bisa
  dipasang tanpa pustaka itu; program yang memakai `zstd`
  mendapat galat yang jelas bila pustakanya tidak ada.
- Bukti uji rilis terakhir masih dari VM pengembangan. HP,
  PC Windows, dan internet publik sungguhan belum
  terbukti untuk v0.49.3.
