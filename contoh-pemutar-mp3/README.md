# Pemutar MP3 Jowo

Pemutar lagu sederhana dengan lirik yang mengikuti lagu, ditulis
dengan bahasa Jowo. Antarmukanya memakai modul `gui`, jadi di
Linux tampil sebagai aplikasi GTK3 asli dan di Windows sebagai
aplikasi Win32 asli.

## Yang bisa dilakukan

- Membuka folder lagu atau satu berkas lagu. Daftar putar diisi
  dari berkas audio di folder itu (MP3, WAV, OGG, FLAC, M4A,
  AAC, Opus, WMA).
- Judul dan artis dibaca dari tag ID3 di dalam berkas MP3. Bila
  tag tidak ada, nama berkas dipakai: berkas bernama
  `Artis - Judul.mp3` ditampilkan sebagai artis dan judul.
- Putar, jeda, berhenti, lagu berikut dan sebelumnya. Lagu
  berikutnya diputar sendiri sesudah lagu selesai.
- Posisi dan durasi tampil, posisi bisa digeser dengan penggeser,
  dan volume bisa diatur 0 sampai 100.
- Lirik dibaca dari berkas `.lrc` di samping lagu, misalnya
  `Lagu Saya.mp3` berpasangan dengan `Lagu Saya.lrc`. Baris yang
  sedang dinyanyikan ditampilkan besar dan disorot di papan
  lirik. Isi lirik bisa disunting langsung lalu disimpan dengan
  tombol **Simpen Lirik**.
- Tombol **Gawe Lirik** membuat lirik dari suara lagu secara
  luring di perangkat sendiri, lengkap dengan cap waktu tiap
  baris. Hasilnya berkas `.lrc` biasa yang bisa disunting.

## Prasyarat

Suara diputar oleh program luar yang umum dipasang, tidak
dibundel di paket ini:

- **ffmpeg** (di dalamnya ada ffplay) sebagai pemutar utama,
  atau **mpv** sebagai cadangan.
- Di Linux, pustaka **GTK3** untuk jendela aplikasi.

Bila pemutar tidak ditemukan, aplikasi menampilkan pesan yang
menjelaskan cara memasangnya, bukan berhenti diam-diam.

Jeda, geser posisi, dan ganti volume bekerja dengan menghentikan
pemutar lalu memulainya lagi dari posisi yang sama. Di telinga
hasilnya sama, hanya ada jeda sangat singkat saat pemutar
dimulai ulang.

## Cara memasang

Paket rilis berisi source, binari Linux aarch64, binari Linux
amd64, binari Windows x86_64, contoh musik uji, dan dua skrip:

```bash
bash pasang-pemutar-mp3-jowo.sh
bash uji-pemutar-mp3-jowo.sh
```

Skrip pasang mencari berkas paketnya sendiri, memasang aplikasi
ke folder `~/pemutar-mp3-jowo`, dan membuat pintasan di menu
aplikasi. Bila ffmpeg atau GTK3 belum ada, skrip menanyakan dulu
sebelum memasangnya lewat pengelola paket distro. Tidak ada yang
dipasang atau diunduh tanpa persetujuanmu.

Sesudah terpasang, jalankan dari menu aplikasi atau terminal:

```bash
~/pemutar-mp3-jowo/pemutar-mp3-jowo-luncur ~/Musik
```

Klik menu memakai peluncur `pemutar-mp3-jowo-luncur`. Setiap
peluncuran dicatat ke `~/.cache/pemutar-mp3-jowo/launcher.log`,
dan bila aplikasi gagal dibuka, dialog galat bahasa Indonesia
menyebut sebabnya dan jalur log itu. Aplikasi tidak hilang
diam-diam.

Argumen boleh folder lagu atau satu berkas lagu. Tanpa argumen,
folder dipilih dari dalam aplikasi.

## Membuat lirik dengan whisper.cpp

Pembuatan lirik memakai [whisper.cpp](https://github.com/ggml-org/whisper.cpp)
yang berjalan luring. Ada dua bagian yang tidak dibundel karena
ukurannya:

- Program **whisper-cli**. Letakkan binarinya di folder aplikasi
  (di samping `pemutar-mp3-jowo`) atau pasang supaya bisa
  ditemukan di PATH. Skrip pasang menawarkan membangunnya dari
  source bila git, cmake, dan g++ sudah ada; membangun di HP
  butuh waktu dan ruang, jadi hanya dilakukan bila kamu setuju.
- **Model suara tiny**, ukurannya sekitar **75 MB**. Model base
  yang lebih besar, sekitar 142 MB, juga bisa dipakai dengan
  meletakkannya di folder `model` di samping aplikasi. Model
  tidak dibundel ke paket. Saat pertama kali menekan
  **Gawe Lirik** dan model belum ada, aplikasi menanyakan dulu
  sebelum mengunduhnya. Internet hanya dibutuhkan untuk unduhan
  itu; sesudahnya pembuatan lirik berjalan luring.

Pilihan bahasa di samping tombol **Gawe Lirik**: Otomatis,
Indonesia, Jawa, atau Inggris. Bila lirik untuk lagu itu sudah
ada, aplikasi menanyakan dulu dan menyimpan lirik lama sebagai
berkas `.lrc.bak`.

### Batas ketepatan lirik buatan

Lirik hasil pembuatan adalah hasil pendengaran mesin, bukan
lirik resmi. Perlu diketahui:

- Model tiny adalah model terkecil. Suara bicara yang jelas
  biasanya terbaca baik, tetapi lagu dengan musik keras, vokal
  bertumpuk, atau efek suara sering menghasilkan kata yang
  luput atau salah dengar.
- Cap waktu mengikuti potongan suara yang didengar mesin, jadi
  satu baris bisa berisi beberapa kalimat sekaligus atau
  terpotong di tengah kalimat.
- Bahasa Jawa dan Indonesia bisa tercampur dalam satu lagu;
  pilihan bahasa membantu, tetapi tidak menjamin hasilnya persis.
- Di perangkat kecil, membuat lirik lagu panjang bisa memakan
  waktu beberapa menit. Aplikasi tetap bisa dipakai memutar lagu
  selama proses berjalan.

Hasilnya selalu bisa disunting di papan lirik lalu disimpan,
jadi anggap hasil pembuatan sebagai draf awal, bukan hasil akhir.

## Cara memakai dari terminal

```bash
pemutar-mp3-jowo --bantuan
pemutar-mp3-jowo --daftar ~/Musik
pemutar-mp3-jowo --gawe-lirik "Lagu Saya.mp3" id
pemutar-mp3-jowo --uji-diri folder-uji
```

Kode bahasa untuk `--gawe-lirik`: `auto` (bawaan), `id`, `jv`,
atau `en`. Mode `--uji-diri` menjalankan uji logika daftar
putar, tag ID3, dan lirik tanpa membuka jendela.

## Menyunting source dan mengompile sendiri

Source ada di `inti.jowo` (antarmuka) dan `src/logika.jowo`
(logika daftar putar, tag ID3, dan lirik). Komentar kode memakai
bahasa Indonesia; tampilan dan keluaran memakai bahasa Jawa.

Dengan kompiler Jowo v0.45.2 yang sudah memuat perbaikan
trampolin callback aarch64 di bawah:

```bash
jowo hansip inti.jowo
jowo inti.jowo -o pemutar-mp3-jowo
jowo --target aarch64-unknown-linux-musl inti.jowo -o pemutar-mp3-jowo-aarch64
jowo --target x86_64-pc-windows-gnu inti.jowo -o pemutar-mp3-jowo.exe
```

## Catatan jujur

- Aplikasi ini pemutar lagu lokal, bukan layanan musik daring.
  Tidak ada akun, tidak ada unduhan lagu, dan tidak ada data
  yang dikirim ke mana pun. Satu-satunya unduhan adalah model
  suara, itu pun hanya sesudah persetujuanmu.
- Sampul album dari tag ID3 belum ditampilkan.
- Daftar putar hanya membaca satu folder, tidak masuk ke
  subfolder.

## Perbaikan v0.45.2-1

Paket v0.45.2-1 memperbaiki aplikasi yang langsung berhenti
dengan kode keluar 101 di Linux aarch64 (termasuk Ubuntu di
HP), dengan pesan galat batas tumpukan, padahal di amd64
berjalan normal. Akarnya ada di trampolin callback kompiler:
register cadangan batas tumpukan aarch64 tidak selalu diisi
sebelum callback GTK masuk ke kode Jowo, sehingga nilainya
bisa berisi sisa rangka pemanggil dan memicu trap palsu.
Perbaikannya ada di kompiler (`kompiler/mesin.jowo`), jadi
binari paket ini dikompile ulang dengan kompiler yang sudah
diperbaiki. Paket v0.45.2 lama jangan dipakai lagi di aarch64.
