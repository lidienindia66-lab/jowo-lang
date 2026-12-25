# Catatan rilis Wojo v0.1.5 — Win32 dilengkapi, editor yang sama di Windows/Wine

> **Ringkasan (historis):** Catatan rilis **Wojo v0.1.5** (17 Desember
> 2026), rilis terakhir bernama Wojo sebelum menjadi Jowo v0.2.0. Isi
> utama: GUI Win32 dilengkapi dari 88 menjadi 121 dari 156 API supaya
> editor yang sama jalan di Windows/Wine, empat API jalur `sistem` baru,
> dan proses Windows memakai Job Object. Status/batas: bukti
> cross-compile + Wine di Xvfb; HP v0.1.3–v0.1.5, PC Windows, 
> dan WebView2 Runtime sungguhan belum terbukti; 35 API GUI Win32 masih
> gagal jelas.

17 Desember 2026. Pemilik memilih melengkapi Win32 supaya editor Wojo
yang sama bisa jalan, bukan IDE Windows ringan terpisah. Rilis ini
menjawab pilihan itu: source editor satu
(`contoh/editor_wojo/utama.jowo`), GTK3 di Linux dan Win32 asli di
Windows, tanpa fork. Nama `nganggo` dan API lama tidak berubah; yang
baru empat API jalur `sistem` dan 33 API `gui` yang kini jalan juga di
Win32.

Pemilik hanya punya HP Android Redmi A5 dan belum punya PC.
**v0.1.2 di HP lancar sekali tanpa kendala, termasuk editor dan
kompilenya; v0.1.3, v0.1.4, dan v0.1.5 belum dicoba di HP sungguhan.**
Kode Rust yang sudah dikompile dilaporkan pemilik bisa jalan di
HP-nya, tetapi itu **bukan** bukti GUI/IDE Wojo atau WebView2
jalan di perangkat pengguna. Bukti Windows rilis ini cross-compile dari Linux +
Wine di Xvfb, bukan PC Windows,  bukan Runtime
WebView2 sungguhan; Wayland dan internet sungguhan juga belum. Daftar
paket final dan SHA-256-nya di `wojo-0.1.5-SHA256SUMS.txt` di samping
paket, bukan di dalam paketnya sendiri.
`pasang-wojo-0.1.4.sh`/`wojo-0.1.4.deb` dan yang lebih lama jangan
dipakai untuk v0.1.5; binari dan `pustaka/` wajib satu versi.

## GUI Win32: 88 menjadi 121 dari 156

Simbol runtime Win32 tetap persis 156 yang sama dengan GTK. Yang baru
jalan (33):

- **Tab dinamis digambar sendiri (15):** `tab`, `kaca_tab`,
  `cacah_tab`, `tab_aktif`, `pilih_tab`, `kaca_tab_bisa_tutup`,
  `kaca_arep_tutup`, `tutup_kaca_tab`, `atur_tandha_tab`,
  `tandha_tab`, `atur_reged_tab`, `reged_tab`, `nomer_kaca_tab`,
  `pilih_kaca_tab`, `kaca_tab_aktif`. Win32 klasik tidak punya tab
  bertombol tutup/penanda kotor, jadi kepala tab digambar runtime
  sendiri: tombol tutup yang boleh dibatalkan callback-nya, titik
  kotor, tab luber digulung tombol ‹ ›, aksen tab aktif dari CSS.
- **Pohon berkas `SysTreeView32` asli (9):** `wit_berkas`,
  `dalan_wit_kapilih`, `anyarake_wit`, `atur_oyod_wit`,
  `bukak_simpul_wit`, `tutup_simpul_wit`, `simpul_wit_kabukak`,
  `pilih_wit`, `nalika_aktif_wit`. Dimuat malas seperti GTK; jalur
  Windows backslash/drive apa adanya.
- **Paned seret (4):** `paned`, `bageyan_paned`,
  `atur_panggonan_paned`, `panggonan_paned` — pemisah digambar dan
  diseret runtime, mendatar maupun menegak; bagian yang disembunyikan
  tidak makan tempat.
- **Papan RichEdit (3):** `atur_nomer_baris`, `nalika_kursor_owah`,
  `warnani_wojo`. Papan tulisan/kode sekarang RichEdit Windows asli
  (`RICHEDIT50W` dari `msftedit.dll`, cadangan `RichEdit20W`), bukan
  EDIT polos yang diklaim bisa warna; bila RichEdit tidak bisa dimuat,
  membuat papan gagal jelas. Kode monospasi Consolas tidak membungkus,
  nomor baris 56 piksel di pinggir yang digambar sendiri (cadangan
  hitung tinggi baris sendiri bila `EM_POSFROMCHAR` tidak dijawab,
  terbukti perlu di Wine saat kontrol di-subclass), token/warna
  `warnani_wojo` sama dengan GTK, batas 500.000 aksara sama dengan
  GTK, pewarnaan 100.000 aksara terbukti di Wine. Isi dinormalkan ke
  `\n`: `\r\n` atau `\r` sendiri yang masuk dibaca kembali sebagai
  `\n`, dan posisi byte/aksara kursor dihitung dari wujud `\n` itu,
  persis kontrak GTK — jadi berkas yang disimpan editor LF, bukan
  CRLF. Jujur soal isi besar: `atur_isi` yang isi lamanya lebih dari
  50.000 unit UTF-16 membuat ulang kontrol RichEdit di tempat yang
  sama (menghapus 2.000.000 aksara di RichEdit Wine tidak selesai
  dalam puluhan detik); ID, gaya, fokus, callback, dan pinggir nomor
  baris tetap, yang hilang hanya riwayat undo isi lama yang memang
  sudah diganti utuh.
- **Subset CSS nyata (2):** `gaya_css`, `atur_kelas`. Bukan mesin CSS
  GTK dan bukan no-op. Yang jalan: aturan sebelum atau sesudah
  jendela, urutan panggilan (yang terakhir menang), di dalam satu
  panggilan pemilih lebih jelas menang, daftar pemilih koma, jenis
  GTK (`window`/`box`/`label`/`button`/`entry`/`textview`/
  `treeview`/`notebook`/`paned` dan kawan-kawannya) dengan kelas
  ganda, kelas bawaan `wojo-*` dengan alias `jawa-*`/`jawac-*`,
  turunan dan `>` (dianggap sama), dan bagian dalam editor
  (`textview text`, `paned>separator`, `notebook>header>tabs>tab`
  dengan `:checked` dan `label`-nya, `button.wojo-tab-tutup`,
  `notebook>stack`, `treeview:selected`). Properti yang dipakai:
  `background`/`background-color` (`#rgb`/`#rrggbb`/`#rrggbbaa`,
  `rgb()`/`rgba()`, nama warna umum, `transparent`), `color`,
  `font-size` px/pt, `font-weight`, dan `border-top` untuk aksen tab.
  Lainnya — `padding`, `margin`, border lain, `border-radius`,
  `background-image`/gradient, `box-shadow`, `caret-color`,
  `min-width`, properti `-Gtk*`, semu `:hover`/`:focus`, saudara
  `+`/`~`, dan rupa menu asli/bilah gulung/centhang — diabaikan
  dengan jelas, bukan ditebak. Salah bila CSS kosong, lebih dari
  65.536 byte, mengandung NUL, atau sintaksnya rusak. Kelas 1..=64
  aksara/angka/`-`/`_`, tidak bisa dihapus lagi, persis GTK.
- **Ikon owner-draw:** delapan nama `tombol_ikon` yang dikenal
  digambar sendiri dengan GDI (sebelumnya tombol tulisan + tooltip);
  nama lain jadi tulisan seperti cadangan GTK. Ini perbaikan API yang
  sudah dihitung jalan, bukan API baru.

35 sisa gagal jelas saat jalan — menulis `wojo gui: gui.<nama> durung
didhukung ing Windows (Win32 v0.1.5)` ke stderr dan mengembalikan
false/""/-1 menurut kontrak GTK, tidak crash, tidak pura-pura
berhasil: **gambar 6** (`gambar`, `atur_gambar`, `kosongake_gambar`,
`atur_ukuran_gambar`, `jembar_gambar`, `dhuwur_gambar`), **grafik 3**
(`grafik`, `atur_rupa_grafik`, `atur_dhata_grafik`), **grid 3**
(`grid`, `kothak_grid`, `atur_grid_ajeg`), **edit sel tabel di
tempat 4** (`atur_tabel_bisa_diowahi`, `nalika_kothak_tabel_owah`,
`baris_kothak_owah`, `kolom_kothak_owah`), **popover 3** (`popover`,
`tampilake_popover`, `tutup_popover`), **animasi 2**
(`animasi_katon`, `kabeningan`), **kanvas 14** (`kanvas`,
`atur_warna_kanvas`, `atur_kandel_kanvas`, `latar_kanvas`,
`garis_kanvas`, `kothak_kanvas`, `bunder_kanvas`, `tulisan_kanvas`,
`kosongake_kanvas`, `nalika_mouse_kanvas`, `mouse_kanvas_x`,
`mouse_kanvas_y`, `mouse_kanvas_kapencet`,
`kadadeyan_mouse_kanvas`). Hansip masih belum menolak per-API target.

Hex editor **tidak masuk Windows**, dan sebabnya dinyatakan persis:
ia memakai `papan_kode`, bukan kanvas — tidak ada satu pun dari 35 API
di atas yang dipakainya — tetapi source-nya masih mengurai jalur POSIX
sendiri (`/` saja), mengandalkan perilaku GtkTextView (klik, panah,
Ctrl+A/C, tempelan), dan belum diport maupun diuji di Windows/Wine.
Mengirimnya sekarang berarti mengklaim yang belum dibuktikan. Galeri
GUI memang memakai kanvas/grid/popover/edit sel, jadi tetap Linux.

## Jalur dan proses: empat API baru, Job Object

Aturan jalur hidup sekali di `native/proses.rs`, bukan ditulis ulang
tiap program `.jowo`:

- `sistem.ing_windows() -> kabeneran` — hanya untuk tulisan/tempat
  yang memang beda per sistem (`wojo.exe`, rustup lawan apt), bukan
  untuk mengurai jalur sendiri.
- `sistem.dalan_mutlak(d) -> tulisan` — tekstual, tanpa menyentuh
  berkas: relatif digandengkan folder kerja, `.`/`..`/pemisah ganda
  dirapikan, `..` tidak pernah lewat akar, kosong berarti folder
  kerja, NUL kembali `""`. Unix hanya `/` pemisah (backslash aksara
  nama berkas biasa, persis editor lama). Windows `/` dan `\`
  keduanya pemisah tetapi hasilnya selalu backslash, aksara drive
  besar (`C:\...`), UNC `\\server\share\...` (`..` tidak lewat
  share), verbatim `\\?\C:\...`/`\\?\UNC\...` jadi wujud biasa,
  relatif-akar `\berkas` dari akar folder kerja, relatif-drive
  `C:berkas` dari folder kerja drive itu. Jalur piranti `\\.\...`,
  verbatim tak dikenal, dan UNC belum lengkap dikembalikan apa adanya
  atau hanya pemisahnya yang dinativekan. Tautan
  simbolik/junction/subst/8.3 sengaja tidak dibuka dan huruf
  besar/kecil berkas tidak dibetulkan; nama yang ditolak Windows
  (`CON`, `<>:\"|?*`) diteruskan sebagai galat sistem saat dipakai.
- `sistem.dalan_kanonik(d) -> tulisan` — kanonik sistem untuk
  berkas/folder yang ada (tautan/junction dibuka, huruf sebenarnya di
  cakram, persis jalur yang ditulis kompiler di galatnya), kecuali
  awalan verbatim Windows `\\?\`/`\\?\UNC\` dicopot jadi wujud biasa.
  `""` bila tidak ada, tidak boleh disentuh, atau bukan UTF-8.
- `sistem.dalan_padha(a, b) -> kabeneran` — keduanya jadi
  `dalan_mutlak` dulu, lalu Unix dibandingkan persis dan Windows
  tanpa peduli huruf besar/kecil, supaya `C:\Proyek\A.jowo` dan
  `c:/proyek/a.jowo` tidak jadi tab kedua. Tekstual saja: tautan/
  junction/8.3 ke berkas yang sama masih dianggap beda, lipatan huruf
  Windows di sini lipatan Unicode pustaka standar (bukan tabel NTFS
  persis), dan jalur kosong/NUL tidak pernah sama.

`golek_program` di Windows kini mengenali backslash/drive sebagai
jalur (bukan nama PATH), dan nama tanpa ekstensi bisa-dijalankan
dicoba `.exe`/`.com` menurut urutan PATHEXT (`.exe` selalu dicoba
walau PATHEXT tidak menyebutnya, persis CreateProcess). `.bat`/`.cmd`
sengaja tidak pernah ditebak: itu jalan lewat cmd.exe yang mengurai
ulang argumennya, jadi batch harus ditulis ekstensinya jelas.

Proses Windows kini di **Job Object** `KILL_ON_JOB_CLOSE`: anak
dimasukkan Job Object sendiri segera sesudah dijalankan, batas waktu
atau pembatalan membunuh seluruh Job Object (anak dan cucunya), dan
menutup gagang Job Object juga membunuh cucu yang masih tertinggal —
jadi di Windows cucu yang sengaja ditinggal hidup sesudah anaknya
selesai normal **tidak** selamat, beda dengan Unix. Jujurnya: pustaka
standar tidak memberi gagang thread utama anak, jadi tidak ada
`CREATE_SUSPENDED`; ada jendela balapan kecil antara anak dijalankan
dan dimasukkan Job Object, dan cucu yang dibuat di jendela itu (atau
anak yang sudah keluar sebelumnya) bisa lolos. Bila Job Object tidak
bisa dibuat/dimasukkan, yang dibunuh hanya anak langsung, persis
sebelum v0.1.5. Tidak ada `CREATE_NO_WINDOW`, karena subsystem tetap
konsol dan keluaran/galau anak memang harus terlihat.

## Editor yang sama di Wine

Source satu, tata letak bersih sementara `wojo-editor.exe` +
`wojo.exe` + `pustaka/` di akar yang sama tanpa variabel lingkungan
Wojo, interaksi XTEST sungguhan plus harness uji Win32 kecil
(`uji/editor_windows_harness.c`, bukan bagian produk). Tata letak zip
Windows nanti mengikuti ini: **`wojo-editor.exe` di akar zip**,
bersama `wojo.exe` dan `pustaka/`, supaya editor menemukan kompiler
dan pustakanya tanpa pengaturan apa pun. Editor mencari `wojo` urut:
`WOJO_BIN` (disetel tetapi tidak bisa dijalankan itu galat, tidak
jatuh ke lain diam-diam), `wojo`/`wojo.exe` di samping editor, di
folder induknya (zip Linux), khusus Linux `/usr/lib/wojo/wojo` dan
`/usr/bin/wojo`, lalu PATH.

Yang terbukti di Wine (`uji/editor_windows_e2e.py` 82 pemeriksaan):
dua argumen + satu dobel huruf besar/kecil jadi dua tab (berkas yang
sama tidak dibuka dua kali), isi Unicode persis, pohon
`SysTreeView32`, ketikan XTEST, tanda kotor di judul/status/tab,
kursor, pindah tab tanpa kehilangan isi/kursor, Ctrl+S menyimpan LF
saja tanpa CR dengan Unicode utuh, klik pohon membuka tab ketiga,
seret paned, Ctrl+B, Ctrl+J, Ctrl+F cari dan ganti semua 3 tempat,
dialog modal tutup tab kotor (Ora membatalkan, Ya menutup tanpa
mengubah disk), ukuran aksara, gaya padhang/peteng, screenshot
`screenshot/editor-wojo-wine.png`, Hansip Bosok dari `wojo.exe` dengan
kursor lompat ke baris galat (baris 3) tanpa membuat binari,
Rapikake lewat stdin, Peling W010, dan Kompile tanpa rustc menolak
dengan cara pasang toolchain gnu lewat rustup (bukan apt, bukan MSVC)
tanpa binari pura-pura. Rapikake/Peling/Priksa Hansip memang tidak
butuh rustc; **Kompile dan Lakokake tetap butuh rustc toolchain
`x86_64-pc-windows-gnu`** (`rustc.exe` di PATH, `%CARGO_HOME%\bin`,
lalu `%USERPROFILE%\.cargo\bin`), dan kompile di dalam Windows/Wine
belum terbukti karena butuh toolchain Rust Windows utuh di sana.

Belum diuji di Windows/Wine: dialog buka/simpan berkas dengan
interaksi manusia, seret-culik berkas sungguhan, menu konteks klik
kanan, clipboard/undo editor, klik tetikus manusia, DPI sungguhan,
PC Windows,  dan WebView2 Runtime. Subsystem tetap
**konsol**, juga untuk IDE: jendela konsol pendamping ikut terbuka,
dan keluaran `nulis`/pesan "durung didhukung"/diagnosis tetap
terlihat. Itu pilihan sejak v0.1.0, bukan kecelakaan.

## Uji

Regresi pohon di VM sesudah versi/dokumen/kepala contoh (Wine tanpa
TMPDIR khusus, karena Wine VM ini crash dengan TMPDIR khusus;
prasyarat tersedia semua — mingw, Wine, Xvfb, ffmpeg/PIL, WebKitGTK
2.52.6, PostgreSQL 16.16): `uji/kabeh.py` penuh **51 lulus, 2 gagal,
0 dilewati dari 53** tingkat suite, tanpa baris LEWATI internal.
Dua kegagalannya dinyatakan persis, bukan disembunyikan:

1. `fuzz_kompiler` 9242/9243: kasus `tetep/rante_wangun` (rantai
   4.000 wangun yang sah) macet lebih dari 5,0 detik. Sebabnya bug
   performa lama yang nyata, bukan uji yang salah: `bisa_katon`
   menelusuri ulang rantai dari tiap definisi saat menentukan derive
   Debug (kuadratik), persis pola yang sudah diperbaiki di pemeriksa
   puteran tipe. Diperbaiki dengan cache hasil definisi tanpa isian
   umum/berisian utuh, dan hasil yang menyentuh puteran sengaja tidak
   dicache (wangun yang muter lewat dhaptar ke cekelan tetap tidak
   katon, diuji tangan); kasus itu turun dari 5,0 detik menjadi 0,069
   detik di VM bersama yang sama dengan keluaran `--rust` byte-for-byte
   sama. Sesudah perbaikan `fuzz_kompiler` **9243/9243**, dan suite
   terkait diulang lulus: `typeck` 94/94, `umum_watak` 50/50,
   `fitur_rust` 38/38, `hansip` 69/69, `ownership` 54/54,
   `serbaguna` dan `fondasi` KABEH LULUS.
2. `gui_lengkap` mati oleh galat X harness-nya sendiri
   (`BadMatch` pada `X_SetInputFocus`, sebelum pemeriksaan apa pun
   tercetak), bukan galat program Wojo. Diulang apa adanya sesudah
   larian penuh: **KABEH LULUS (148 pemeriksaan)**. Uji tidak
   dilonggarkan; kerapuhan fokus Xvfb itu tetap dicatat di sini.

Jadi tidak ada larian tunggal 53/53 yang boleh diklaim: larian penuh
51/53, lalu dua suite yang gagal dan suite terkait perbaikan lulus
pada ulangan. Angka larian penuhnya: `windows` 38/38
cross-compile+Wine, `windows_proses` 49/49, `gui_windows_editor` 87,
`editor_windows` 82 (editor yang sama di Wine, bukan PC),
`webview2` 52/52 (mock/Wine tanpa Runtime, bukan PC), `njero` 37/37,
`struktur_pustaka` 43/43, `wojo_rename` 35/35, `hansip` 69/69,
`cache_css` 181/181, `postgres` 48/48 PostgreSQL sungguhan 16.16,
`contoh_produksi` 18/18, editor Linux 197, hex editor 73, bita
95/95, `modul_ringkas` 30/30, modul 40/40, 8 suite WebKit
(WebKitGTK 2.52.6), `cargo test` 12/12. Status verifikasi paket
bersih dilaporkan bersama paket finalnya, karena SHA dan hasil
verifikasi paket tidak bisa ditulis akurat di dalam paketnya sendiri;
pohon ini diselesaikan sebelum rilis paket.

## Batas

Belum HP v0.1.3/v0.1.4/v0.1.5, belum PC Windows/Runtime/situs
WebView2, belum Wayland/internet sungguhan, kompile di dalam
Windows/Wine belum terbukti, `layanan` Windows belum, 35 API GUI
Win32 masih gagal jelas saat jalan (bukan ditolak Hansip per-API),
subset CSS bukan mesin CSS GTK, Job Object punya jendela balapan
kecil tanpa `CREATE_SUSPENDED`, hex editor dan galeri tetap Linux,
paket internal belum dimigrasi ke `njero`, DCE modul belum ada, batas
server dan stabilisasi lama tetap berlaku. Melengkapi Win32 untuk
editor adalah pengecualian pemilik 16 Desember 2026 malam atas rencana
stabilisasi; gerbangnya tidak dianggap lulus
(RENCANA-STABILISASI.md).
