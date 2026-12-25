# 10 — GUI Desktop dengan Modul `gui`

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


## Tujuan

Setelah bab ini kamu bisa membuat jendela desktop native dengan
`nganggo gui`: judul, label, isian, tombol dengan callback, tabel, menu,
dan dialog. Kode yang sama jalan di Linux ARM64 (GTK3) dan di
Windows (Win32), selama API yang dipakai didukung keduanya.

## Konsep

- Satu kode pengguna: `nganggo gui`. Di Linux runtime-nya **GTK3 asli**,
  di Windows **Win32 asli**. Pengguna tidak menulis `win32.CreateWindow`
  sendiri, dan ini bukan HTML/WebKit.
- Setiap widget punya **id tulisan yang unik global**, misalnya `"utama"`,
  `"jeneng"`, `"tambah"`. Induk widget adalah id jendela atau wadah
  (`baris`, `kolom`, `gulung`, tab, dan sebagainya).
- Callback adalah **upomo bernama tanpa parameter**. Keadaan dibaca di
  dalam callback dengan getter, misalnya `gui.isine("jeneng")` atau
  `gui.baris_kapilih("tabel")`.
- Kegagalan ditandai jelas: `salah` untuk `bolean`, `""` untuk tulisan,
  `-1` untuk hitungan. Id ganda, induk tidak ada, atau id tidak sah
  menghasilkan `salah`, bukan crash.
- GUI hanya dari thread utama.
- `gui` mempunyai **158 API**, upomonya satu sumber di
  `pustaka/gui/utama.jowo`, 158 API jalan di backend asli
  Linux dan Windows. Hansip tidak memeriksa target, jadi
  `jowo hansip` aman belum berarti modul platformnya cocok.
- Sejak v0.10.0 Tahap 3E backend asli mendukung `gui` **158 API
  penuh** tanpa rustc: Linux GTK3 dari logika Jowo
  `pustaka/gui/asli.jowo` (5.458 baris) dan Windows PE Win32 dari
  `pustaka/gui/asli_windows.jowo` (6.772 baris), termasuk 35 API
  yang di backend Rust Windows gagal jelas. GTK/Win32 tetap
  pustaka sistem. Backend Rust lama (riwayat ≤v0.33.0) dulu bawaan/fitur penuh (GTK
  158, Win32 123/158). `webkit` (62 API) jalan di backend asli
  Linux dan ditolak di Windows mengarah `webview2`; `webview2`
  (20 API) jalan di backend asli Windows dan ditolak di Linux
  mengarah `webkit`; `gui`+`webview2` ditolak.
- Di Linux, `nganggo gui` menautkan GTK3 bila diimpor, walau hanya membaca
  tetapan. Program tanpa GUI tidak menautkan GTK. Di HP Linux ARM64
  (proot) perlu desktop/layar dan GTK3; tanpa layar `gui.jendela` atau
  `gui.mlaku` mengembalikan `salah`.

Bukti yang jujur: `gui_jowo.exe` dilaporkan jalan normal di perangkat pengguna
pengguna (18 Des 2026) untuk kontrol yang dipakainya. Itu bukan bukti
semua API Win32, bukan PC Windows, dan bukan bukti browser WebView2.
Bukti v0.10.0 Tahap 3E baru VM/Xvfb/Wine (Tahap 3E 23/23,
gui_native 61, contoh `uji/fixtures/contoh-lama/tahap3e_gui/` lulus Xvfb dan Wine,
editor backend asli Linux+PE dan kasir Windows backend asli PE
tampil di Wine, screenshot `uji/bukti-tahap3e/`); HP ARM64,
PC Windows untuk v0.10.0 belum terbukti.

## Kode lengkap: jendela kecil yang menunggu

Simpan sebagai `gui-kecil.jowo`. Contoh ini sengaja hanya memakai API yang
jalan di GTK dan Win32 backend asli:

```jowo
nganggo gui

upomo tambah():
    iki jeneng = gui.isine("jeneng")
    yen jeneng == "":
        gui.atur_isi("kahanan", "Jeneng isih kosong")
        mbalekake
    gui.atur_isi("kahanan", "Halo, " + jeneng)

upomo tutup_aksi():
    gui.tutup()

yen ora gui.jendela("utama", "Halo GUI", 420, 280):
    nulis_galat("Galat: jendela ora bisa digawe")
    metu(1)
gui.judhul("utama", "judhul", "Halo GUI")
gui.isian("utama", "jeneng", "")
gui.tombol("utama", "tambah", "Sapa", tambah)
gui.tandha("utama", "kahanan", "Tulis jeneng, banjur pencet Sapa.")
gui.tombol("utama", "tutup", "Tutup", tutup_aksi)
yen ora gui.mlaku():
    nulis_galat("Galat: GUI ora bisa dibukak")
    metu(1)
```

### Cara menjalankan satu per satu

Di Linux ARM64 dengan layar:

1. `jowo hansip gui-kecil.jowo`
2. `jowo gui-kecil.jowo`

Untuk  kompile dari Linux menjadi `.exe` backend asli
(tanpa `rustc`), lalu salin `.exe`-nya ke Windows dan klik:

```bash
jowo gui-kecil.jowo -o gui-kecil --backend=asli --target x86_64-pc-windows-gnu
```

Hasilnya `gui-kecil.exe`. Di Windows sendiri, dengan `jowo.exe` dan
`pustaka/` v0.10.0 di folder yang sama:

```text
jowo.exe gui-kecil.jowo -o gui-kecil --backend=asli
gui-kecil.exe
```

### Keluaran

Jendela berjudul “Halo GUI” muncul dan **menunggu** sampai tombol Tutup
ditekan atau jendela ditutup. Menulis nama lalu menekan Sapa mengubah label
kahanan menjadi `Halo, <nama>`. Ini beda dari program konsol seperti
`uji/fixtures/contoh-lama/halo.jowo` yang mencetak lalu selesai, sehingga `.exe`-nya memang
langsung keluar begitu diklik — itu bukan crash.

### Penjelasan baris penting

- `gui.jendela(id, judhul, jembar, dhuwur) -> bolean` membuat jendela.
  Selalu periksa hasilnya; tanpa layar hasilnya `salah`.
- `gui.judhul(induk, id, teks)`, `gui.tandha(induk, id, teks)` (label,
  nama lama `label`), `gui.isian(induk, id, awal)` (kotak teks satu baris).
- `gui.tombol(induk, id, label, aksi)` — `aksi` adalah nama upomo
  tanpa parameter, ditulis tanpa tanda kurung: `tambah`, bukan `tambah()`.
- `gui.isine(id) -> tulisan` membaca isi isian/papan/pilihan/tombol;
  `gui.atur_isi(id, teks)` menggantinya. Untuk tombol, yang diganti tulisan
  tombolnya (untuk `tombol_ikon`, tooltip-nya).
- `gui.mlaku() -> bolean` menjalankan putaran pesan sampai jendela
  ditutup. Kode sesudah `mlaku()` baru jalan setelah jendela tutup.
- `gui.tutup()` menutup dari program.

## Kelompok API penting

Tanda tangan persis semua 158 upomo ada di `pustaka/gui/utama.jowo`
(blok `njero _gui:`). Kelompoknya:

- **Jendela dan dasar:** `jendela`, `mlaku`, `tutup`, `gaya` (tema
  `padhang`/`peteng`, dan sejak v0.18.1 `kaca-perak` — palet
  gelap teal riwayat gaya Glossy IDE v0.18.2; sejak v0.19.0
  tema IDE Hitam Perak dkk (5 tema, satu button Tema) berlaku
  HTML+native, native cadangan GTK3/Win32 (Linux tembus
  sebagian hanya dengan compositor; bab 17),
  `atur_judhul_jendela`, `fokus`,
  `anyarake_layar`, `katon`, `atur_katon`, `sawise` (timer sekali),
  `saben`/`mandheg_saben` (timer berulang 10..3600000 ms),
  `nalika_arep_tutup`, `pintasan`.
- **Widget dasar:** `judhul`, `tandha`, `isian`, `pituduh` (teks petunjuk
  di isian kosong), `centhang` + `dicenthang`, `tombol`, `tombol_ikon`,
  `nutul` (klik dari program), `tombol_kapencet` (id tombol terakhir
  diklik), `pilihan`, `isian_angka` + `isine_angka`/`atur_angka`,
  `tandha_maju` + `atur_maju`/`majune` (0..1), `slider`, `saklar`,
  `kalender`, `pilihan_warna`, `atur_tooltip`/`tooltip`.
- **Wadah:** `baris`, `kolom`, `gulung`, `atur_ngembang`,
  `atur_ngembang_arah`, `atur_ukuran`, `atur_jarak`, `atur_pinggir`,
  `grid`/`kothak_grid` (Linux; Win32 belum), `paned`/`bageyan_paned`
  (pemisah seret), `tab`/`kaca_tab` dan tab dinamis bisa ditutup
  (`kaca_tab_bisa_tutup`, `kaca_arep_tutup`, `tutup_kaca_tab`,
  `atur_reged_tab`).
- **Tabel:** `tabel(induk, id, kolom)`, `nambah_baris_tabel`,
  `busak_baris_tabel`, `kosongake_tabel`, `cacah_baris_tabel`,
  `kothak_tabel(id, baris, kolom)`, `baris_kapilih`, `pilih_baris`,
  `atur_judhul_tabel`, `atur_kothak_tabel`. Edit sel di tempat
  (`atur_tabel_bisa_diowahi` dan kawan-kawannya) baru Linux.
- **Menu dan dialog:** `bilah_menu`, `menu`, `menu_tumindak`,
  `pamisah_menu`, `menu_konteks`, `dialog_bukak_berkas`,
  `dialog_simpen_berkas` (mengembalikan `""` bila batal), versi
  `..._saringan` dengan daftar ekstensi, `dialog_pesen`, `dialog_takon`.
- **Papan tulisan/kode:** `papan_tulisan`, `papan_kode` (nomor baris),
  `warnani_jowo` (pewarnaan sintaks Jowo), `baris_kursor`, `kolom_kursor`,
  `atur_kursor`, `nalika_kursor_owah`, `atur_bisa_diowahi`,
  `atur_ukuran_aksara`, `pilih_tulisan`.
- **Pohon berkas:** `wit_berkas`, `dalan_wit_kapilih`, `anyarake_wit`,
  `nalika_aktif_wit`, dan kawan-kawannya. Dimuat malas, yang tersembunyi
  dilewati.
- **Gambar/grafik/kanvas:** `gambar`, `atur_gambar`, `grafik`,
  `atur_dhata_grafik`, `kanvas` dan bentuk-bentuknya, jalan
  di backend asli Windows.
- **Lainnya:** `nalika_owah`, `nalika_berkas_diseret`/`berkas_diseret`,
  `salin_clipboard`/`isi_clipboard`, `gaya_css`/`atur_kelas`/`busak_kelas`
  (di Win32 subset CSS, bukan mesin CSS GTK penuh), `popover` (Linux).
- **Komponen Jowo:** `gui.panyurung(induk, id, mendatar)`,
  `gui.isian_katandha(induk, id, tandha, awal)` (labelnya ber-id
  `id + "_tandha"`), `gui.bilah_kahanan(induk, id, awal)`. Ini logika Jowo
  nyata di `pustaka/gui/komponen.jowo`, tanpa callback.

Tetapan ukuran bawaan: `gui.JEMBAR_BAKU` dan `gui.DHUWUR_BAKU`.

## Contoh nyata

- `uji/fixtures/contoh-lama/halo_windows/utama.jowo` — jendela siap klik, API aman dua
  platform.
- `uji/fixtures/contoh-lama/gui_jowo/utama.jowo` — Barang Toko: menu, tabel, pilihan, isian
  angka, centhang, papan tulisan, bilah maju, dialog berkas CSV. Inilah
  contoh yang terbukti membuka jendela Win32 di Windows.
- `uji/fixtures/contoh-lama/gui_barang/`, `uji/fixtures/contoh-lama/gui_absensi/`, `uji/fixtures/contoh-lama/galeri_gui/`
  (galeri memakai kanvas/grid/popover: Linux atau backend asli
  Windows), `uji/fixtures/contoh-lama/dasbor_toko/`, `uji/fixtures/contoh-lama/tahap3e_gui/` (contoh
  deterministik Tahap 3E backend asli).
- `ide-jowo/` — editor banyak tab (bab 17).
- `uji/fixtures/contoh-lama/hex_editor/` — editor heksadesimal GTK (Linux saja).

```bash
jowo hansip uji/fixtures/contoh-lama/gui_jowo/utama.jowo
jowo uji/fixtures/contoh-lama/gui_jowo/utama.jowo
```

## Latihan kecil

1. Tambahkan `gui.centhang` “Penting” dan tambahkan ` *` ke sapaan bila
   `gui.dicenthang(...)` benar.
2. Ganti label kahanan dengan `gui.bilah_kahanan` dan tambahkan
   `gui.panyurung` sebelum tombol Tutup.
3. Buat tabel dua kolom, tambahkan baris dari isian, lalu tampilkan baris
   terpilih dengan `gui.baris_kapilih` dan `gui.kothak_tabel`.
   Tabel jalan di backend asli Linux/PE.

## Kesalahan umum

- **Menulis `tambah()` sebagai callback.** Callback adalah nama upomo
  tanpa kurung dan tanpa parameter; keadaan dibaca lewat getter.
- **Id ganda.** Setiap id unik global; memakai ulang id yang masih hidup
  mengembalikan `salah`. Id halaman tab yang sudah ditutup boleh dipakai
  lagi.
- **Mengira Hansip aman berarti jalan di Windows.** Hansip tidak memeriksa
  target. Backend asli PE mengimplementasikan 158 API `gui`,
  tetapi `webkit` di Windows dan
  `gui`+`webview2` tetap ditolak saat kompile.
- **Program konsol diklik lalu “langsung keluar”.** Itu program selesai,
  bukan crash. Untuk siap klik buat jendela yang menunggu (`gui.mlaku()`),
  atau jalankan dari terminal/`JALANKAN.bat` yang pause.
- **Mengubah GUI dari thread lain.** GUI hanya thread utama; pekerjaan
  latar memakai proses latar (bab 13) lalu hasilnya diperiksa berkala
  dengan `gui.saben`.
- **Mencampur `gui` dan `webview2`.** Ditolak kompiler karena dua putaran
  pesan Win32. Browser Windows memakai `webview2.dialog_pesen` sendiri
  (bab 16).
