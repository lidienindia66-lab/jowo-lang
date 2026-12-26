# 29 — Raster Jowo: HTML/CSS dirender Jowo sendiri, tanpa WebKit

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


> **Status: v0.35.0 jalan di VM Linux/Xvfb; v0.36.0 menambah
> kebutuhan IDE** (editor kode monospace, daftar virtual/pohon,
> tab, modal, ikon vektor, jalan pintas, undo/redo). API ada di
> `pustaka/trapan/renderer.jowo`, diekspor ulang
> `pustaka/trapan/utama.jowo`. Contoh `contoh-raster-jowo/`
> (Absensi Lembur) adalah regresi wajib. Bukti v0.36 saat bab
> ini ditulis: `uji/renderer_ide_e2e.py` 24/24 di Xvfb
> (berkas 5.000 baris + pohon 5.000 baris, RSS 39,2 MiB).
> **Belum terbukti** di HP Redmi A5/proot,  maupun PC
> Windows sungguhan; kompile silang PE bukan bukti jalan.

## Tujuan bab ini

Aplikasi desktop yang tampilannya HTML/CSS lokal seperti
trapan, tetapi dirender renderer raster murni Jowo: parser
HTML/CSS subset, layout, hit-test, dan menggambar piksel ke
framebuffer RAM dilakukan Jowo sendiri; lapisan jendela tipis
(X11/Wayland di Linux, Win32 di Windows) tanpa WebKitGTK,
WebView2, GTK, SDL/raylib, atau wrapper C/Rust. JavaScript
tidak dijalankan sama sekali; logika tetap Jowo lewat perintah
allowlist `data-prentah`.

| Hal | Trapan WebView (bab 22) | Raster Jowo (bab ini) |
|---|---|---|
| Mesin tampilan | WebKitGTK / WebView2 sistem | Renderer subset buatan Jowo |
| JavaScript | Ada, `window.jowo.timbali`/`rungokake` | Tidak ada sama sekali |
| HTML/CSS | Hampir penuh mengikuti mesin | Subset yang dinyatakan di bawah |
| Situs internet | Halaman lokal saja untuk jembatan | Bukan browser; URL jauh ditolak |
| Prasyarat | WebKitGTK 4.1 / WebView2 Runtime | Layar X11/Wayland atau Win32 saja |
| proot | Tidak jalan / berat RAM | Target ringan; belum terbukti |

## Contoh: Absensi Lembur Raster

`contoh-raster-jowo/` (`utama.jowo`, `index.html`, `gaya.css`,
`README.md`): ketik nama/tanggal/jam/upah, klik **Simpen** atau
Enter, validasi di Jowo, catatan masuk tabel + total rupiah,
**Anyari** memuat ulang berkas data, **Resikake kabeh** meminta
klik konfirmasi kedua. Data JSON di folder data pengguna
(`$XDG_DATA_HOME/absensi-raster-jowo/`, Windows
`%LOCALAPPDATA%/absensi-raster-jowo/`, atau
`ABSENSI_RASTER_WADHAH`), bukan folder aset. Aset folder
terpisah di samping binari contoh itu, belum ditanam;
ini aset contoh Absensi, bukan aset IDE yang sudah tertanam.

```bash
jowo contoh-raster-jowo/utama.jowo -o absensi-raster
./absensi-raster
```

## API

Dua belas fungsi di modul `trapan`:

```jowo
fungsi jendela_raster(id: &tulisan, judhul: &tulisan, wadhah: &tulisan, jembar: utuh, dhuwur: utuh) -> bolean
fungsi ndhaptarake_prentah_raster(id: &tulisan, jeneng: &tulisan, aksi: fungsi(tulisan) -> tulisan) -> bolean
fungsi kirim_kadadeyan_raster(id: &tulisan, jeneng: &tulisan, data_json: &tulisan) -> bolean
fungsi galat_raster() -> tulisan
fungsi mlaku_raster() -> bolean
fungsi jupuk_nilai_raster(id_unsur: &tulisan) -> tulisan
fungsi atur_nilai_raster(id_unsur: &tulisan, nilai: &tulisan, caret: utuh) -> bolean
fungsi atur_pilihan_raster(id_unsur: &tulisan, wiwit: utuh, pungkasan: utuh) -> bolean
fungsi fokus_raster(id_unsur: &tulisan) -> bolean
fungsi ndhaptarake_timer_raster(id: &tulisan, jeneng: &tulisan, interval_ms: utuh, aksi: fungsi(tulisan) -> tulisan) -> bolean
fungsi ndhaptarake_kait_tutup_raster(id: &tulisan, aksi: fungsi(tulisan) -> tulisan) -> bolean
fungsi tutup_raster() -> bolean
```

- `jendela_raster` membaca `index.html` + CSS/gambar lokal di
  folder aset, memvalidasi subset dan keamanan (di bawah).
  Satu jendela raster per proses; panggilan kedua ditolak.
- `ndhaptarake_prentah_raster` mendaftarkan pangolah
  `fungsi(tulisan) -> tulisan` (nama fungsi, bukan
  cekelan) sesudah `jendela_raster`, sebelum `mlaku_raster`.
  Nama pola `[a-z0-9_-]+`, ganda ditolak.
- `kirim_kadadeyan_raster(id, jeneng, data_json)` mengirim
  JSON pembaruan (kontrak di bawah). Boleh sebelum
  `mlaku_raster` (diantrekan, diterapkan berurutan pada
  bingkai pertama) dan dari dalam pangolah (diantrekan sesudah
  balasan pangolah diterapkan).
- `galat_raster()` pesan galat terakhir bahasa Indonesia.
- `mlaku_raster()` putaran jendela sampai ditutup; sebelum
  bingkai pertama memeriksa semua `data-prentah`/`data-pencet`/
  perintah baris daftar sudah terdaftar — tombol mati tidak
  lolos diam-diam. Tidak boleh bersarang dengan
  `trapan.mlaku()`/`gui.mlaku()` pada thread yang sama.
- `jupuk_nilai_raster(id)` mengambil nilai isian/editor saat
  ini. **Nilai editor tidak ikut muatan perintah** (berkas
  besar tidak disalin tiap ketukan); pangolah mengambilnya
  lewat API ini, misalnya saat `simpen`. Id salah → `""` +
  `galat_raster()`.
- `atur_nilai_raster(id, nilai, caret)` mengatur nilai isian/
  editor dan caret (indeks titik kode, dijepit), membersihkan
  undo/redo unsur itu, dan **tidak** memicu `owah`. Untuk
  memuat berkas/tab baru.
- `atur_pilihan_raster(id, wiwit, pungkasan)` memfokuskan
  isian teks/textarea dan mengatur seleksi/caret. Untuk
  melompat ke hasil cari/diagnostik.
- `fokus_raster(id)` memindahkan fokus ke unsur ber-id;
  `""` melepas fokus.
- `ndhaptarake_timer_raster(id, jeneng, interval_ms, aksi)`
  (v0.36.0) mendaftarkan timer berkala sebelum
  `mlaku_raster`: nama pola `[a-z0-9_-]+` unik, interval
  50..3.600.000 ms. Pangolah menerima
  `_kejadian="timer"`, `_prentah=<jeneng>` dan membalas
  JSON pembaruan seperti pangolah perintah (`"{}"` bila
  tidak ada perubahan, supaya CPU diam tetap rendah).
  Tenggat yang terlewat tidak dikejar beruntun; tenggat
  berikutnya dihitung dari selesai pangolah. Untuk
  memeriksa piranti latar tanpa tombol Anyari.
- `ndhaptarake_kait_tutup_raster(id, aksi)` (v0.36.0)
  mendaftarkan satu kait sebelum tutup jendela, sebelum
  `mlaku_raster`. Pangolah menerima
  `_kejadian="tutup-jendela"`, `_prentah="kait-tutup"`.
  Balasan `{"tutup":"ora", ...pembaruan}` membatalkan
  penutupan (pembaruan lain tetap diterapkan, misalnya
  membuka dialog konfirmasi tab kotor); balasan lain
  yang sah mengizinkan tutup. Balasan rusak/kosong
  membatalkan penutupan (gagal-tertutup) dan galatnya
  ditampilkan — jendela tidak hilang diam-diam.
- `tutup_raster()` (v0.36.0) meminta jendela ditutup dari
  dalam pangolah yang sedang berjalan, melewati kait
  (aplikasi sudah mengonfirmasi sendiri); `mlaku_raster`
  kembali `bener`. Di luar `mlaku_raster` ditolak.

Urutan wajib: `jendela_raster` → daftarkan semua perintah →
`kirim_kadadeyan_raster` isi awal (opsional) → `mlaku_raster`.

## Kontrak peristiwa: HTML ke Jowo

Satu-satunya jalan tampilan ke Jowo adalah atribut perintah:

```html
<button data-prentah="simpen" data-pencet="ctrl+s">
  <span data-ikon="simpen"></span>Simpen</button>
<textarea id="editor" name="editor" data-editor="kode"
  data-prentah="editor_owah" data-kejadian="owah,kursor"></textarea>
```

- `data-prentah="nama"` wajib terdaftar allowlist.
- `data-kejadian` daftar dipisah koma dari `klik`, `owah`,
  `kursor`; bawaan `klik`. `owah` (nilai berubah: ketik,
  tempel, undo/redo, checkbox/radio/select) dan `kursor`
  (caret/seleksi pindah) hanya untuk isian dan wajib disertai
  `data-prentah`. Perubahan dari dalam pangolah tidak memicu
  notifikasi berantai.
- `data-pencet="[ctrl+][shift+][alt+]<tombol>"` jalan pintas;
  boleh daftar dipisah koma untuk beberapa pintasan ke
  perintah yang sama, misalnya `data-pencet="ctrl+o,ctrl+p"`.
  papan ketik; tombol huruf/angka tunggal, `tab`, `enter`,
  `esc`, `spasi`, `home`, `end`, `pageup`, `pagedown`,
  `panah-kiwa|tengen|ndhuwur|ngisor`, `f1`–`f12`. Langganan
  `data-pencet` menang atas perilaku bawaan renderer. Di
  modal terbuka, hanya unsur dalam modal yang bisa memicu.
- `data-geser="mendatar"|"tegak"` (v0.36.0) pada pembatas
  panel tipis, wajib disertai `data-prentah`. Daerah
  tangkap diperluas ±7 px tegak lurus arah seret supaya
  pembatas 5 px tetap mudah ditangkap. Selama diseret
  pangolah menerima `_kejadian="geser"`,
  `_sumber=<id pembatas>`, `_data=<delta px bertanda sejak
  kejadian sebelumnya>`; aplikasi menjepit ukuran panelnya
  sendiri dan membalas pembaruan `atribut` `style`
  (di bawah). `mendatar` = pembatas tegak digeser
  kiri-kanan, `tegak` = pembatas mendatar digeser
  atas-bawah. Modal terbuka tetap menang.
- Klik tetikus, Enter pada tombol submit formulir, klik baris
  daftar virtual, dan jalan pintas memanggil pangolah satu
  kali.

Muatan pangolah adalah JSON, **semua nilai tulisan**:

```json
{
  "jeneng": "Sari", "tanggal": "2026-12-24", "jam": "3,5",
  "_prentah": "simpen", "_kejadian": "klik",
  "_sumber": "tombol-simpen", "_pencet": "ctrl+s",
  "_caret": "120", "_baris": "5", "_kolom": "9",
  "_pilih_wiwit": "120", "_pilih_pungkasan": "125",
  "_data": "src/inti.jowo", "_indeks": "3"
}
```

- Kunci isian = `name` bila ada, cadangannya `id`. Kunci ganda
  dan kunci cadangan renderer (`_prentah`, `_kejadian`,
  `_sumber`, `_pencet`, `_caret`, `_baris`, `_kolom`,
  `_pilih_wiwit`, `_pilih_pungkasan`, `_data`, `_indeks`)
  ditolak saat memuat.
- `_baris`/`_kolom` mulai 1; `_caret`/`_pilih_*` indeks titik
  kode pada unsur sumber (isian teks/textarea).
- `_data`/`_indeks` hanya untuk baris daftar virtual.
- Nilai `data-editor="kode"` **dikecualikan** dari muatan;
  ambil dengan `jupuk_nilai_raster`. Textarea biasa tetap
  ikut muatan.
- Batas muatan 1 MiB. Pangolah membaca dengan
  `trapan.isi_tulisan(data, "jeneng")` dan memvalidasi semua
  nilai sebagai tidak tepercaya.

## Editor kode

```html
<textarea id="editor" name="editor" data-editor="kode"
  data-sorot="jowo" data-nomer-baris="bener" data-tab="4"
  data-prentah="editor_owah" data-kejadian="owah,kursor"
  placeholder="Tulis kode"></textarea>
```

- Font monospace bawaan **DejaVu Sans Mono** subset
  (`pustaka/trapan/font/DejaVuSansMono-Jowo.ttf`, lisensi
  DejaVu yang sama, lihat `font/README.md`); dokumen editor
  ditolak jelas bila font mono tidak ditemukan/rusak, dokumen
  sans biasa tidak gagal karenanya. `font-family` yang
  menyebut `mono` (termasuk `code`/`pre`) memakai font mono.
- Nomor baris (matikan `data-nomer-baris="ora"`), sorot
  sintaks Jowo (matikan `data-sorot="ora"`): kata kunci, tipe,
  tulisan, angka, komentar `#`, nama fungsi diikuti `(`.
  Warna bisa diatur variabel CSS `--sorot-kunci`,
  `--sorot-teks`, `--sorot-komentar`, `--sorot-angka`,
  `--sorot-jinis`, `--sorot-fungsi`, `--nomer-werna`,
  `--nomer-latar`, `--baris-aktif`; palet bawaan mengikuti
  terang/gelap latar editor.
- Hanya baris terlihat yang digambar (cache indeks baris);
  gulir roda, Shift+roda mendatar, Ctrl+roda zoom aksara
  0,6–2,5×, bilah gulir tegak/mendatar bisa diseret,
  PageUp/PageDown, Ctrl+panah tegak menggulir tanpa memindah
  caret.
- Tab indentasi seleksi, Shift+Tab dedent, lebar tab
  `data-tab="1..8"` (bawaan 4); Enter mempertahankan
  indentasi dan menambah satu tingkat sesudah `:`; Home
  cerdas (awal teks baris ↔ kolom 0); Ctrl+Home/End.
- Seleksi tetikus/papan ketik, dobel klik pilih kata, tripel
  klik pilih baris, Ctrl+A/C/X/V clipboard sistem, undo/redo
  renderer (Ctrl+Z, Ctrl+Shift+Z, Ctrl+Y; ketikan sejenis
  dalam 900 ms digabung; maks 200 langkah ±16 MiB).
- Sorot pencarian dan tanda diagnostik lewat pembaruan
  `golek`/`tandha` di bawah. Renderer **tidak** mempunyai
  cari-berikutnya/ganti bawaan: aplikasi memakai `golek`
  untuk menyorot, `jupuk_nilai_raster` untuk mencari,
  `atur_pilihan_raster` untuk melompat, dan
  `atur_nilai_raster`/suntingan sendiri untuk mengganti.
- Dirty rect: mengetik hanya menggambar ulang daerah unsur
  terkait; fragmen teks diindeks per node (tanpa pindai
  kuadratik).

## Daftar virtual, pohon, dan tab

```html
<div id="pohon" data-dhaptar="bener" tabindex="0"
     data-kosong="Durung ana berkas"></div>
<div id="tab" data-dhaptar="bener" data-arah="mendatar"
     tabindex="0"></div>
```

Isi dikirim lewat pembaruan `dhaptar` (di bawah). Hanya
baris/tab terlihat yang digambar; maks 20.000 baris per wadah.
Klik/Enter/Space memilih baris lalu memanggil `prentah` baris
(bila kosong, `data-prentah` wadah); muatan mendapat `_data`
dan `_indeks`. Panah/PageUp/PageDown/Home/End menavigasi,
Ctrl+C menyalin teks baris, roda dan bilah gulir menggulir.
`data-kosong` teks saat daftar kosong.

Baris objek hanya boleh berisi `teks` (wajib), `kelas`,
`prentah`, `data`, `ikon`, `jeru` (angka 0–12, indentasi
pohon), `kabukak` (`"bener"`/`"ora"`/`""`, segitiga
buka/tutup pohon), dan `tutup` (nama perintah tombol × baris,
untuk tab). Kelas `aktif` = gaya terpilih, `kotor` = titik
penanda berubah. Teks/data baris maks 4.096 bita dan selalu
digambar sebagai teks, tidak pernah HTML.

## Modal dan ikon

```html
<div id="modal-berkas" data-modal="bener"
     data-prentah="modal_tutup" data-tutup-latar="bener">
  <p>…</p>
  <button data-prentah="modal_ok">OK</button>
</div>
```

Subpohon `data-modal` disembunyikan sampai dibuka lewat
pembaruan `{"modal":{"modal-berkas":"bener"}}`; renderer
meredupkan latar, menggambar modal di lapisan atas, menjebak
fokus, memfokuskan unsur pertama yang bisa difokuskan, dan
memulihkan fokus lama saat ditutup. Esc memanggil
`data-prentah` modal dengan `_kejadian="tutup"` bila ada
(pangolah bertanggung jawab membalas `"ora"`), bila tidak ada
renderer menutup sendiri. `data-tutup-latar="bener"`: klik di
luar modal berperilaku sama seperti Esc. Posisi/ukuran modal
dari CSS aplikasi (`position:fixed` + `left/top/width`).

Ikon vektor digambar renderer sendiri (garis, warna mengikuti
CSS `color`), tanpa berkas gambar:

```html
<button data-prentah="simpen" data-ikon="simpen">Simpen</button>
<!-- atau <span data-ikon="simpen"></span> di dalam unsur lain -->
```

Nama: `berkas`, `wadhah`, `wadhah-kabukak`, `simpen`,
`mlaku`, `bangun`, `golek`, `tutup`, `tambah`, `kurang`,
`centhang`, `peling`, `galat`, `info`, `setelan`, `tema`,
`panah-kiwa`, `panah-tengen`, `panah-ndhuwur`,
`panah-ngisor`, `anyari`, `busak`, `bantuan`, `target`.
Pada `<button data-ikon="simpen">Simpan</button>` ikon
16 px, sela 6 px, dan teks digambar sebagai satu
kelompok di tengah tombol; lebar intrinsik tombol
memuat ikon, jadi tidak perlu `padding-left` khusus dan
ikon tidak menimpa huruf pertama. Tombol ikon saja
(teks kosong) ikonnya di tengah. `<span data-ikon>`
di dalam unsur lain tetap kotak ikon sebaris. `<svg>`/`<canvas>`/`<video>`/
`<audio>` ditolak jelas; gambar raster lokal PPM/BMP lewat
`<img>` tetap bisa.

## Kontrak pembaruan: Jowo ke renderer

Balasan pangolah dan `kirim_kadadeyan_raster` memakai JSON
yang sama; semua kunci opsional; `""`/`"{}"` = tidak berubah.
Penerapan atomik: satu id/nilai rusak menolak seluruh
pembaruan dan mengisi `galat_raster()`.

```json
{
  "teks":  { "kahanan": "Kasimpen." },
  "nilai": { "jeneng": "" },
  "larik": { "dhaptar": [["Sari", {"teks": "3.5", "kelas": "angka"}]] },
  "kelas_tambah": { "kosong": "samar" },
  "kelas_copot":  { "kahanan": "galat" },
  "dhaptar": {
    "pohon": { "larik": [
        {"teks": "src", "ikon": "wadhah", "kabukak": "bener",
         "prentah": "pilih_berkas", "data": "src"},
        {"teks": "inti.jowo", "ikon": "berkas", "jeru": 1,
         "prentah": "pilih_berkas", "data": "src/inti.jowo"}],
      "kapilih": 1, "gulung": 0 },
    "tab": [ {"teks": "utama.jowo", "kelas": "aktif kotor",
              "prentah": "pilih_berkas", "data": "utama.jowo",
              "tutup": "tutup_tab"} ]
  },
  "modal":   { "modal-berkas": "bener" },
  "golek":   { "editor": "fungsi" },
  "tandha":  { "editor": [[12, "galat"], [20, "peling"]] },
  "atribut": { "btn-simpen": {"disabled": "ora"},
               "isian-golek": {"placeholder": "Golek..."} },
  "fokus":   "editor",
  "kursor":  { "editor": [120, 145] }
}
```

- `teks` peta id → teks baru (selalu teks, bukan HTML).
- `nilai` peta id isian → nilai baru.
- `larik` peta id `tbody` → baris sel (tulisan atau
  `{"teks","kelas"}`); maks 1.000 baris, 16 sel/baris.
- `kelas_tambah`/`kelas_copot` peta id → satu nama kelas
  `[a-z0-9_-]+`; copot diterapkan sebelum tambah.
- `dhaptar` peta id wadah → daftar baris (bentuk singkat)
  atau `{"larik":[...],"kapilih":n,"gulung":n}`. `kapilih`
  indeks terpilih (−1 = tidak ada); `gulung` indeks baris
  pertama (tegak) atau offset piksel (mendatar/tab).
- `modal` peta id modal → `"bener"`/`"ora"`.
- `golek` peta id textarea → teks pencarian disorot (tidak
  peka huruf ASCII, maks 1.024 bita; `""` membersihkan).
- `tandha` peta id textarea → daftar `[baris, kelas]`,
  baris mulai 1, kelas `galat|peling|info`, maks 1.000.
- `atribut` peta id → objek hanya `disabled`, `readonly`,
  `placeholder`, `title`, `style`; boolean hanya
  `"bener"`/`"ora"`/`""`. `style` (v0.36.0) untuk ukuran
  panel hasil seret, misalnya
  `{"sisih":{"style":"width:300px"}}`; nilai yang
  mengandung `url(`, `@import`, `expression(`,
  `javascript:`, atau `<` ditolak.
- `tutup` (v0.36.0) hanya `"bener"`/`"ora"`:
  `"bener"` meminta jendela ditutup (melewati kait,
  aplikasi sudah mengonfirmasi); `"ora"` bermakna pada
  balasan kait tutup untuk membatalkan penutupan.
- `fokus` id unsur atau `""`.
- `kursor` peta id isian teks/textarea → `[wiwit, pungkasan]`
  indeks titik kode; juga memfokuskan unsur.
- Batas JSON pembaruan 8 MiB (isi editor besar bisa dimuat),
  nilai isian maks 4 MiB. Ini aplikasi lokal dengan pangolah
  milik aplikasi sendiri; batas tetap ada sebagai pengaman.

## Subset HTML/CSS

HTML yang dijanjikan: struktur/teks (`html`, `head`, `meta`,
`title`, `link` CSS lokal, `body`, `main`, `header`,
`section`, `div`, `span`, `p`, `h1`–`h6`, `strong`, `em`,
`label`, `a href="#id"`, `code`, `pre`, daftar, tabel),
formulir (`form`, `input`
text/password/number/date/hidden/checkbox/radio/submit/
reset/button, `textarea`, `select`/`option`, `button`),
`img` PPM/BMP lokal, dan atribut kontrak di atas
(`data-prentah`, `data-kejadian`, `data-pencet`,
`data-editor`, `data-sorot`, `data-nomer-baris`, `data-tab`,
`data-dhaptar`, `data-arah`, `data-kosong`, `data-modal`,
`data-tutup-latar`, `data-ikon`, `data-geser`). Di luar subset = galat
memuat jelas. `type="date"`/`number` dirender isian teks
(tanpa pemilih tanggal/tombol angka); validasi di Jowo.

CSS yang dijanjikan: pemilih elemen/kelas/id/atribut
(`[data-ikon]`), gabungan, turunan, daftar koma, `*`,
`:focus`/`:hover`/`:active`; kotak `box-sizing`,
margin/padding, width/height/min/max px/%/em/vh/vw,
border/radius/outline; `display:block|inline|inline-block|
flex|none` (flex baris/kolom, wrap, grow/shrink/basis, gap,
align/justify; item yang tumbuh/mulur di-layout ulang
dengan ukuran final, jadi `flex:1` pada textarea dan
anak `height:100%`/absolute relatif induk melihat tinggi
sesudah grow — kecuali flex kolom wrap yang masih
memperbesar kotak saja), `white-space:normal|nowrap|pre|
pre-wrap|pre-line` (pre-wrap/pre-line membungkus,
pre tidak), `position:static|relative|absolute|fixed`,
overflow/gulir per unsur, teks/warna heksadesimal dan
`rgb()`, `font-family` sans/mono bawaan, `font-size`/
`line-height`, `font-weight`, `text-align`, variabel
`--nama` + `var()`. Tanpa grid sungguhan, float, animasi,
transisi, transformasi, bayangan, gradien, media query,
pseudo-elemen, `url()`/`@import`/`expression()`.

Catatan tata letak: lebar teks monospace di luar editor
(`code`/`pre`) diukur kait sans, jadi bisa tidak persis;
editor berkotak tetap aman. Font tebal digambar dua kali
bergeser 1 piksel (tidak ada font tebal/miring terpisah).
Pembentukan aksara rumit, RTL, emoji berwarna, IME, HiDPI,
dan tema sistem tidak dijanjikan.

## Keamanan

- HTML/CSS adalah data, bukan kode: `<script>`, atribut
  `on*`, `javascript:`, iframe/object/embed, svg/canvas/
  video/audio, CSS `url()`/`@import`/`expression()`, URL
  jauh, traversal, dan symlink keluar aset ditolak
  fail-closed saat memuat.
- Hanya perintah allowlist terdaftar yang bisa dipanggil
  tampilan; perintah baris daftar/modal/jalan pintas yang
  belum terdaftar menggagalkan `mlaku_raster()`.
- Nilai `teks`/`larik`/`dhaptar` tidak pernah ditafsirkan
  HTML. Muatan selalu tulisan tidak tepercaya; validasi dan
  keputusan menyimpan di pangolah Jowo.
- Aset hanya berkas lokal di folder aset; data aplikasi
  ditulis aplikasi sendiri (contoh memakai `nulis_berkas`
  atomik dan menolak menimpa JSON rusak).

## Prasyarat per tempat

| Tempat | Prasyarat | Catatan jujur |
|---|---|---|
| Linux desktop | Layar X11/Wayland | Terbukti VM/Xvfb |
| Linux proot HP (ARM64) | Desktop/X server di proot | Target ringan; **belum terbukti** |
| Windows x64 | Win32 bawaan | Kompile silang PE saja; **belum terbukti jalan** |
| Windows tanpa WebView2 Runtime | Lapisan Win32 | Tanpa WebView2; **belum terbukti** |
| HP Android tanpa Linux | — | Bukan APK |

Paket rilis wajib menyertakan kedua font
(`DejaVuSans-Jowo.ttf` dan `DejaVuSansMono-Jowo.ttf`) beserta
`LISENSI-DejaVu.txt` di `pustaka/trapan/font/`; aset aplikasi
tetap folder terpisah untuk aplikasi raster umum; khusus
IDE, aset + font + lisensi + ikon tertanam sejak v0.43.0.

## Uji

- `uji/renderer_ide_e2e.py` — IDE: editor 5.000 baris,
  pohon 5.000 baris, tab, modal, ikon, Ctrl+S, undo/redo,
  `owah`/`kursor`, roda editor/pohon, RSS, penolakan
  script/svg/onclick/atribut rusak (24/24 Xvfb).
- `uji/renderer_raster_e2e.py` — regresi Absensi + kontrol
  lama. `uji/raster_jowo_e2e.py`, `uji/platform_raster_e2e.py`,
  `uji/fuzz_raster_e2e.py` — subset, platform, fuzz.
- Bukti per platform dicatat terpisah; lulus VM/Xvfb tidak
  diklaim sebagai bukti HP/PC Windows.

## Ringkasan

Raster Jowo merender HTML/CSS subset tanpa JavaScript dengan
renderer Jowo sendiri; peristiwa `data-prentah` (klik, owah,
kursor, jalan pintas, baris daftar, modal) mengirim JSON
tulisan ke pangolah allowlist, dan pangolah membalas JSON
pembaruan yang diterapkan atomik sebagai teks. Untuk IDE:
editor kode monospace bernomor baris dan bersorot sintaks
dengan undo/redo/clipboard/cari-sorot/diagnostik, daftar
virtual/pohon/tab 20.000 baris, modal berfokus terjebak, ikon
vektor, dan dirty-rect agar mengetik tetap ringan — terbukti
di VM/Xvfb, belum di HP/PC Windows.
