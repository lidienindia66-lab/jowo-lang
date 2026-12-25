# Pemutar Musik Jowo

Pemutar lagu sederhana dengan lirik yang mengikuti lagu,
ditulis murni dengan bahasa Jowo. Tampilannya hitam perak
dengan panel, tombol, kolom, dan baris aktif bersudut
bundar: daftar lagu di kiri, sampul dan judul lagu di
tengah, lirik karaoke di kanan, dan bilah putar di bawah.

Antarmukanya dirender renderer raster Jowo sendiri (trapan):
HTML/CSS lokal di folder `tampilan/` digambar menjadi piksel
oleh kode Jowo di `pustaka/trapan`, tanpa JavaScript. Klik
tombol dan baris daftar hanya memanggil pangolah Jowo yang
terdaftar. Logika aplikasi ada di `inti.jowo` dan
`src/logika.jowo`.

## Yang bisa dilakukan

- Membuka folder lagu atau satu berkas lagu, lewat kolom
  jalur dan tombol **Bukak**, lewat penjelajah folder tombol
  **Jelajah**, atau argumen terminal. Daftar putar diisi dari
  berkas audio di folder itu: MP3, WAV, OGG, FLAC, M4A, AAC,
  dan Opus. Kolom jalur menampilkan nama foldernya saja
  supaya tidak terpotong; jalur penuhnya tertulis kecil di
  bawah kolom, dan kolomnya tetap bisa dihapus lalu diisi
  jalur lain. Di bawah daftar ada ringkasan jumlah lagu dan
  berapa yang punya lirik.
- Klik lagu di daftar untuk langsung memutarnya. Ada tombol
  lagu sebelumnya, putar/jeda besar di tengah, lagu
  berikutnya, dan berhenti. Lagu berikutnya diputar sendiri
  sesudah lagu selesai.
- Posisi dan durasi tampil di bilah bawah. Garis posisi
  tersusun dari segmen kecil yang rapat dan membulat; klik
  segmen untuk lompat ke posisi itu. Volume diatur dengan
  mengklik segmen volume yang bentuknya selaras.
- Judul dan artis dibaca dari tag ID3v2 dan ID3v1 di dalam
  berkas MP3, diurai sendiri oleh kode Jowo. Bila tag tidak
  ada, nama berkas dipakai: berkas bernama
  `Artis - Judul.mp3` ditampilkan sebagai artis dan judul.
- Sampul yang tampil adalah placeholder piringan hitam
  dengan aksara pertama judul lagu di label tengahnya.
  Di bawah judul ada keterangan lagu untuk pengguna: jenis
  berkas, lama lagu, dan ada tidaknya lirik.
- Lirik dibaca dari berkas `.lrc` di samping lagu, misalnya
  `Lagu Saya.mp3` berpasangan dengan `Lagu Saya.lrc`. Baris
  yang sedang dinyanyikan teksnya paling terang menyala dan
  tebal, baris lain redup, dan daftar lirik bergeser
  mengikutinya. Di bawah lirik ada ringkasan jumlah barisnya.
  Klik baris lirik untuk lompat ke waktu baris itu. Tombol
  **Sunting** membuka papan sunting lirik; **Simpen Lirik**
  menyimpannya kembali sebagai berkas `.lrc` di samping
  lagunya.

## Prasyarat

Suara diputar oleh program luar yang umum dipasang, tidak
dibundel di paket ini. Ini satu-satunya alat luar aplikasi
ini; mengurai tag, lirik, dan daftar putar semuanya dikerjakan
kode Jowo sendiri, sedangkan mendekode suara MP3 dan format
lain diserahkan ke pemutar itu:

- **ffmpeg** (di dalamnya ada ffplay untuk memutar suara dan
  ffprobe untuk membaca durasi) sebagai pilihan utama, atau
- **mpv** sebagai cadangan bila ffplay tidak ada.

Bila keduanya tidak ada, aplikasi tetap bisa dibuka dan
menampilkan pesan yang menjelaskan cara memasangnya, bukan
berhenti diam-diam. Tanpa ffprobe, durasi tidak tampil dan
garis posisi tidak bisa dilompati.

Jeda, lompat posisi, dan ganti volume bekerja dengan
menghentikan pemutar lalu memulainya lagi dari posisi yang
sama. Di telinga hasilnya sama, hanya ada jeda sangat singkat
saat pemutar dimulai ulang.

Di Linux, jendela aplikasi hanya butuh layar X11 atau Wayland
dari desktop yang sudah berjalan, ditambah folder `tampilan/`
dan font di `pustaka/trapan/font/` yang tetap bersama binari
(paket dan skrip pasang sudah menatanya).

## Cara memasang

Paket rilis berisi source, binari Linux aarch64, binari Linux
amd64, binari Windows x86_64, contoh musik uji, dan dua
skrip. Dari folder tempat berkas paket dan skrip berada:

```bash
bash pasang-pemutar-musik-jowo.sh && bash uji-pemutar-musik-jowo.sh
```

Skrip pasang mencari berkas paketnya sendiri, menguji binari
hasil ekstrak dulu sebelum menukar pemasangan lama, memasang
aplikasi ke folder `~/pemutar-musik-jowo`, dan membuat
pintasan di menu aplikasi. Bila ffmpeg belum ada, skrip
menanyakan dulu sebelum memasangnya lewat pengelola paket
distro. Tidak ada yang dipasang atau diunduh tanpa
persetujuanmu.

Sesudah terpasang, buka **Pemutar Musik Jowo** dari menu
aplikasi. Peluncur menu mencatat setiap peluncuran ke
`~/.cache/pemutar-musik-jowo/launcher.log` dan menampilkan
dialog galat berbahasa Indonesia bila aplikasi gagal dibuka,
jadi aplikasi tidak hilang diam-diam.

Di Windows, jalankan `pemutar-musik-jowo.exe` dari folder
hasil ekstrak paket; folder `tampilan/` dan
`pustaka/trapan/font/` harus tetap di sampingnya, dan ffplay
atau mpv perlu ada di PATH supaya lagu bisa diputar.

## Cara memakai dari terminal

```bash
pemutar-musik-jowo [folder-atau-berkas-lagu]
pemutar-musik-jowo --putar <berkas-lagu>
pemutar-musik-jowo --daftar <folder>
pemutar-musik-jowo --uji-diri <folder-uji>
```

`--putar` membuka berkas lagu dan langsung memutarnya.
`--daftar` mencetak daftar putar folder itu tanpa membuka
jendela. `--uji-diri` menjalankan uji logika (daftar putar,
tag ID3, sampul APIC, lirik `.lrc`, segmen posisi dan volume)
tanpa membuka jendela.

## Mengompile sendiri

Dari folder utama source Jowo:

```bash
jowo contoh-pemutar-musik/inti.jowo -o pemutar-musik-jowo
jowo --target aarch64-unknown-linux-musl contoh-pemutar-musik/inti.jowo -o pemutar-musik-jowo-aarch64
jowo --target x86_64-pc-windows-gnu contoh-pemutar-musik/inti.jowo -o pemutar-musik-jowo.exe
```

Binari hasil kompile perlu folder `tampilan/` dan font
`pustaka/trapan/font/` di sampingnya supaya jendelanya bisa
dibuka.

## Batas yang jujur

- Sampul lagu yang tampil adalah placeholder piringan
  hitam; gambar sampul tertanam di tag dikenali jenis dan
  ukurannya oleh logika, tetapi belum ditampilkan.
- Lirik hanya dibaca dan disunting dari berkas `.lrc` yang
  sudah ada; aplikasi ini tidak membuat lirik sendiri.
- Daftar putar hanya isi satu folder, tidak masuk ke
  subfolder.
- Posisi dihitung dari jam aplikasi, jadi bisa bergeser
  sedikit dari posisi pemutar yang sebenarnya.
