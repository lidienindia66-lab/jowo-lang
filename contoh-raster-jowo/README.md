# Contoh Raster Jowo — Absensi Lembur

Contoh aplikasi nyata untuk renderer raster Jowo sejak
**v0.35.0**: tampilan HTML/CSS lokal dirender
oleh Jowo sendiri ke framebuffer piksel, tanpa JavaScript,
tanpa WebKitGTK, dan tanpa WebView2. Logika, validasi, dan
penyimpanan tetap di Jowo.

> **Status: jalan di VM Linux/Xvfb sejak v0.35.0** (kompile,
> tampil, klik, ketik, simpan JSON terbukti di
> `uji/renderer_raster_e2e.py`); kompile silang PE Windows
> mengimpor user32/gdi32 tanpa WebView2Loader. Belum terbukti
> di HP, maupun PC Windows sungguhan.

Isi folder:

```text
contoh-raster-jowo/
  utama.jowo   logika Jowo: validasi, hitung, simpan JSON, daftar
  index.html   tampilan, tanpa <script>; tombol data-prentah
  gaya.css     gaya subset CSS raster, tanpa url()/animasi
  README.md    berkas ini
```

Kontrak lengkap (API, muatan klik, JSON pembaruan
`teks`/`nilai`/`larik`/`kelas_tambah`/`kelas_copot`, subset
HTML/CSS, bukan-fitur, keamanan, prasyarat, dan daftar uji
penerimaan integrasi) ada di
[`../dokumentasi/29-raster-jowo.md`](../dokumentasi/29-raster-jowo.md).

Cara menjalankannya:

```bash
jowo contoh-raster-jowo/utama.jowo -o absensi-raster
./absensi-raster
```

Folder aset ini tetap folder terpisah di samping binari,
belum ditanam ke dalam binari; jangan memindahkan binarinya
saja. Data catatan tersimpan sebagai JSON di folder data
pengguna (lihat kepala `utama.jowo`), bukan di folder aset.
