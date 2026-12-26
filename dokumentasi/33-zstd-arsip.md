# 33 — Kompresi Zstandard dan Arsip Jowo: modul `zstd`

> Catatan versi: modul `zstd` dan aplikasi contoh Arsip
> Jowo hadir sejak Jowo v0.48.0.

## Apa itu modul zstd

Modul `zstd` membuat tulisan yang berulang-ulang menjadi jauh
lebih kecil dengan kompresi Zstandard, dan membuka hasil
kompresi itu kembali menjadi tulisan aslinya. Di dalamnya
modul ini memanggil pustaka Zstandard sistem
(`libzstd.so.1` di Linux, `libzstd.dll` di Windows) lewat FFI
yang berada di dalam `bebaya` yang diaudit.

Syaratnya: mesin harus punya pustaka Zstandard. Di Linux
pustaka itu biasanya sudah terpasang bersama sistem; bila
belum, pasang paket pustaka Zstandard dari pengelola paket
distribusimu. Di Windows, letakkan `libzstd.dll` 64-bit di
samping berkas program hasil kompile. Bila pustakanya tidak
ada, program tidak berhenti mendadak: `zstd.kasedhiya()`
mengembalikan `salah` dan sebabnya bisa dibaca lewat
`zstd.galat()`.

## Contoh terkecil

```jowo
nganggo zstd

iki asli = "halo halo halo, iki tulisan sing diulang-ulang. "
iki gedhe = ""
kanggo i ing 0 nganti 99:
    gedhe = gedhe + asli

cocogake zstd.kompres(&gedhe, 3):
    Kasil(ringkes):
        nulis "ukuran ringkes:", dawa(ringkes)
        cocogake zstd.bukak(&ringkes, 1048576):
            Kasil(bali):
                nulis "padha karo asli:", bali == gedhe
            Kliru(sebab):
                nulis_galat(sebab)
    Kliru(sebab):
        nulis_galat(sebab)
```

Kompile dan jalankan:

```bash
jowo bangun inti.jowo
./inti
```

## Kenapa hasil kompres berupa tulisan base64url

Tulisan Jowo adalah teks UTF-8, sedangkan rangka Zstandard
adalah bita mentah yang bisa berisi nilai apa pun, termasuk
nilai yang tidak sah sebagai teks. Karena itu `zstd.kompres`
mengembalikan rangka Zstandard yang ditulis sebagai base64url
tanpa padding — wangun yang sama dengan bita di modul
`layanan` — dan `zstd.bukak` menerima tulisan dalam wangun
itu. Padding `=` di akhir diterima juga, supaya tulisan dari
alat lain tetap bisa dibaca.

Rangka di dalam tulisan itu adalah rangka Zstandard biasa.
Artinya:

- Hasil `zstd.kompres` bisa dibuka alat Zstandard lain
  sesudah tulisan base64url-nya diterjemahkan menjadi bita.
- Rangka dari alat Zstandard lain bisa dibuka `zstd.bukak`
  sesudah bita rangkanya ditulis sebagai base64url. Untuk
  berkas, jembatan di modul `layanan` membantu:
  `layanan.berkas_dadi_base64url(jalur)` membaca berkas biner
  menjadi tulisan base64url (paling besar 16 MiB), dan
  `layanan.base64url_dadi_berkas(jalur, data)` menulis
  tulisan base64url kembali menjadi berkas biner. Jadi berkas
  `.zst` dari luar dibuka begini:

```jowo
nganggo zstd
nganggo layanan

cocogake layanan.berkas_dadi_base64url(&"cathetan.zst"):
    Kasil(rangka):
        cocogake zstd.bukak(&rangka, 16777216):
            Kasil(teks):
                nulis teks
            Kliru(sebab):
                nulis_galat(sebab)
    Kliru(sebab):
        nulis_galat(sebab)
```

Sebaliknya, hasil `zstd.kompres` disimpan sebagai berkas
`.zst` biasa dengan `layanan.base64url_dadi_berkas`.

## Fungsi-fungsinya

### `zstd.kasedhiya() -> bolean`

Benar bila pustaka Zstandard sistem ketemu dan siap dipakai.
Periksa ini dahulu bila programmu harus tetap berjalan di
mesin tanpa pustaka Zstandard. Bila hasilnya `salah`, sebabnya
ada di `zstd.galat()`.

```jowo
nganggo zstd

yen ora zstd.kasedhiya():
    nulis_galat(zstd.galat())
    metu(1)
```

### `zstd.versi() -> tulisan`

Versi pustaka Zstandard, misalnya `"1.5.5"`. Kosong bila
pustakanya tidak ada.

### `zstd.kompres(data, tingkat) -> asil<tulisan, tulisan>`

Mengompres `data` menjadi rangka Zstandard yang ditulis
sebagai base64url tanpa padding.

- `tingkat` 0 berarti tingkat baku pustaka. Tingkat yang
  lebih besar menghasilkan rangka yang lebih kecil tetapi
  lebih lambat; tingkat negatif lebih cepat tetapi rangkanya
  lebih besar. Tingkat di luar jangkauan pustaka ditolak
  dengan pesan yang menyebut jangkauan yang diterima.
- Masukan paling besar 64 MiB dalam satu panggilan. Data yang
  lebih besar dipecah menjadi beberapa panggilan.
- Tulisan kosong bisa dikompres dan dibuka kembali menjadi
  tulisan kosong.

### `zstd.bukak(data, wates) -> asil<tulisan, tulisan>`

Membuka rangka Zstandard dari tulisan base64url menjadi
tulisan aslinya. Rangka gabungan (beberapa rangka berurutan)
dan rangka streaming tanpa ukuran isi yang dicatat juga bisa
dibuka.

`wates` adalah ukuran hasil paling besar yang diterima, dalam
bita. Ini pengaman penting: data kecil yang rusak atau dibuat
dengan niat buruk bisa mengembang menjadi sangat besar saat
dibuka. Modul ini memeriksa ukuran isi rangka sebelum
penyangga hasil dibuat, dan penyangga hasil tidak pernah
tumbuh melebihi `wates`. Rangka yang hasilnya melebihi
`wates` ditolak dengan `Kliru`, bukan dibuka sebagian. Pilih
`wates` sesuai data yang diharapkan, misalnya ukuran berkas
asli paling besar yang masih wajar:

```jowo
nganggo zstd

# Catatan pengguna paling besar 1 MiB.
cocogake zstd.bukak(&ringkes, 1048576):
    Kasil(teks):
        nulis teks
    Kliru(sebab):
        nulis_galat(sebab)
```

Masukan paling besar 64 MiB dalam satu panggilan. Data yang
bukan base64url sah, rangka yang rusak atau terpotong, dan
hasil buka yang bukan tulisan UTF-8 sah semuanya ditolak
dengan sebab yang jelas.

### `zstd.galat() -> tulisan`

Galat terakhir yang dicatat modul, atau tulisan kosong bila
panggilan terakhir berhasil. Pesan yang sama juga
dikembalikan sebagai isi `Kliru` oleh `kompres` dan `bukak`,
jadi `galat()` terutama berguna sesudah `kasedhiya()` atau
`versi()`.

## Batas yang perlu diketahui

- Modul ini mengompres dan membuka tulisan. Data biner yang
  bukan tulisan UTF-8 sah tidak bisa dibuka menjadi tulisan;
  untuk berkas biner, pakai jembatan base64url modul
  `layanan` seperti contoh di atas, dan hasil bukanya tetap
  harus tulisan.
- Satu panggilan paling besar 64 MiB masukan. Untuk data yang
  lebih besar, pecah datanya dan kompres tiap bagian.
- `wates` pada `bukak` adalah tanggung jawab pemanggil:
  modul tidak akan memakai memori melebihi `wates` untuk
  hasil buka, tetapi `wates` yang sangat besar berarti
  pemanggil memang mengizinkan hasil sebesar itu.
- Pustaka Zstandard tidak dibundel Jowo. Di Linux pustaka itu
  milik sistem; di Windows `libzstd.dll` 64-bit diletakkan di
  samping program.

## Aplikasi contoh: Arsip Jowo

Folder `contoh-arsip/` berisi aplikasi arsip berkas yang
ditulis dengan Jowo memakai modul `zstd` dan kripto modul
`layanan`. Berkas dan folder dikompresi menjadi satu berkas
`.jarsip`; bila diberi sandi, seluruh isi arsip — termasuk
daftar nama berkasnya — dienkripsi AES-256-GCM dengan kunci
turunan sandi dan uyah acak, jadi nama dan isi tidak terbaca
tanpa sandi.

Perintahnya:

```bash
arsip-jowo gawe <arsip> <berkas/folder...> [--sandi]
arsip-jowo bukak <arsip> <tujuan> [--sandi]
arsip-jowo daftar <arsip> [--sandi]
arsip-jowo --uji-diri [folder-uji]
arsip-jowo --bantuan
```

Contoh:

```bash
arsip-jowo gawe cathetan.jarsip cathetan.txt folder-foto
arsip-jowo daftar cathetan.jarsip
arsip-jowo bukak cathetan.jarsip hasil-bukak

arsip-jowo gawe rahasia.jarsip dokumen --sandi
arsip-jowo daftar rahasia.jarsip --sandi
arsip-jowo bukak rahasia.jarsip hasil-bukak --sandi
```

Sandi diminta lewat terminal, tidak ditulis di baris
perintah, jadi tidak masuk riwayat shell. Saat membuat arsip
bersandi, sandi diminta dua kali dan paling sedikit 8 aksara.
Sandi yang hilang tidak bisa dipulihkan. Folder diarsipkan
beserta isinya secara rekursif, termasuk folder kosong.
Tautan simbolik tidak diarsipkan dan tidak diikuti;
arsipkan berkas aslinya.

Kompile dan uji sendiri:

```bash
jowo inti.jowo -o arsip-jowo
./arsip-jowo --uji-diri
```

Atau pasang sekalian dengan ikon di Desktop dan menu
aplikasi; skripnya mencari berkasnya sendiri dan kompiler
`jowo` di PATH atau di folder home, mengompile dan menguji
diri dulu, dan pemasangan lama hanya ditukar sesudah uji
lulus:

```bash
bash pasang-arsip-jowo.sh
bash uji-arsip-jowo.sh
```

Ikon membuka terminal berisi bantuan perintah, karena Arsip
Jowo adalah aplikasi baris perintah. Peluncurnya mencatat
setiap peluncuran ke `~/.cache/arsip-jowo/launcher.log`,
jadi kegagalan tidak hilang diam-diam.

### Keamanan membuka arsip

Sebelum berkas apa pun ditulis, semua entri diperiksa:
nama absolut, `..`, komponen kosong atau titik, garis
miring terbalik, dan awalan kandar seperti `C:` ditolak;
nama ganda ditolak; ukuran dan SHA-256 isi harus cocok;
total isi hasil ekstrak dibatasi 256 MiB dan dekompresi
dibatasi wates, jadi arsip bom ditolak; jalur tujuan yang
melewati tautan simbolik ditolak, supaya ekstrak tidak
keluar dari folder tujuan. Arsip yang diubah ditolak, dan
sandi salah gagal dekripsi.

### Batas aplikasi arsip yang perlu diketahui

- Satu berkas paling besar 16 MiB dan satu arsip paling
  besar 16 MiB. Arsipkan lebih sedikit berkas sekali jalan
  bila melewati batas; galatnya dijelaskan, tidak gagal
  diam-diam.
- Total isi satu arsip paling besar 256 MiB.
- Izin berkas, pemilik, dan waktu ubah tidak disimpan;
  yang disimpan nama, ukuran, SHA-256, dan isi.
- Arsip polos bukan rahasia: siapa pun yang punya berkasnya
  bisa mendaftar dan membukanya. Pakai `--sandi` untuk isi
  yang rahasia.
- Aplikasi ini butuh pustaka Zstandard sistem yang sama
  dengan modul `zstd` di atas: `libzstd.so.1` di Linux,
  `libzstd.dll` 64-bit di samping program di Windows.
