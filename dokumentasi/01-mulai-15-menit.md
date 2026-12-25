# 01 — Mulai dalam 15 menit

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


## Tujuan bab ini

Sesudah bab ini kamu bisa:

- memeriksa Jowo sudah terpasang,
- menulis program pertama `halo.jowo`,
- menjalankannya langsung,
- mengompilenya menjadi binari,
- memeriksa kode dengan Hansip tanpa mengompile,
- membaca pesan galat pertama.

## Konsep singkat

Jowo adalah **kompiler**: program `.jowo` dikompile dulu menjadi
binari, baru dijalankan. Sejak v0.34.0 hanya ada satu backend
(mesin kompile), yaitu **backend asli**: kompiler menulis
binari sendiri tanpa rustc, dan kamu tidak perlu memasang
Rust. Tanpa flag pun backend asli yang jalan;
`--backend=asli` tetap diterima. Flag lama
`--backend=rust`/`--rust` memberi galat migrasi — hapus flag
itu. Target hanya Linux x86_64, Linux aarch64, dan Windows
x86_64. Kompiler Jowo sendiri ditulis dengan Jowo.

## Langkah 1 — periksa versi

Tujuan: memastikan perintah `jowo` ketemu dan versinya v0.34.0.

Di Linux HP (sesudah memasang paket v0.34.0, lihat
[README utama](../README.md)):

```bash
jowo --version
```

Di Windows, dari folder hasil ekstrak
paket Windows v0.34.0:

```powershell
.\jowo.exe --version
```

Keluaran yang diharapkan:

```text
jowo 0.34.0 — basa pamrograman Jowo
```

Bila muncul `jowo: command not found` di Linux, folder
`~/.local/bin` belum masuk `PATH`. Tutup-buka terminal, atau
jalankan sekali:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

lalu ulangi `jowo --version`.

## Langkah 2 — tulis program pertama

Buat berkas `halo.jowo` (di editor Jowo: `jowo-editor halo.jowo`
di Linux, `.\jowo-editor.exe halo.jowo` di Windows; editor lain
juga boleh) dengan isi persis ini:

```jowo
# Halo donya — program kapisan basa Jowo.
nulis "Sugeng rawuh, donya!"
iki jeneng = "Arin"
nulis "Halo,", jeneng
iki a = 10
iki b = 32
nulis "10 + 32 =", a + b
```

Penjelasan baris penting:

- Baris diawali `#` adalah komentar; tidak dijalankan.
- `nulis "..."` mencetak tulisan ke layar lalu pindah baris.
- `iki jeneng = "Arin"` membuat variabel `jeneng` berisi
  tulisan `"Arin"`. Tulisan ditulis di antara tanda kutip dua.
- `nulis "Halo,", jeneng` mencetak dua nilai dipisah spasi.
- `iki a = 10` dan `iki b = 32` membuat variabel bilangan bulat.
- `a + b` menjumlahkan keduanya: `42`.

## Langkah 3 — jalankan langsung

Tujuan: menjalankan program tanpa membuat binari sendiri.
Kompiler tetap mengompile di belakang layar.

```bash
jowo --backend=asli halo.jowo
```

Di Windows:

```powershell
.\jowo.exe --backend=asli halo.jowo
```

Keluaran yang diharapkan:

```text
Sugeng rawuh, donya!
Halo, Arin
10 + 32 = 42
```

Arti flag: `--backend=asli` menegaskan backend asli (tanpa
rustc). Tanpa flag itu, `jowo halo.jowo` juga memakai backend
asli — keluarannya sama.

## Langkah 4 — periksa dengan Hansip

Tujuan: memeriksa kode (sintaks, modul, nama, tipe, memori)
tanpa mengompile dan tanpa membuat binari. Hansip adalah
penjaga Jowo sebelum kode jadi binari.

```bash
jowo hansip halo.jowo
```

Keluaran yang diharapkan:

```text
Hansip: aman. 'halo.jowo' lolos sintaks, modul, jeneng, jinising, lan memori. Ora ana rustc sing dilakokake lan ora ana binari sing digawe.
```

Artinya kode aman; tidak ada rustc yang dijalankan dan tidak
ada binari yang dibuat. Kode keluar 0.

## Langkah 5 — kompile menjadi binari

Tujuan: membuat program jadi yang bisa dijalankan tanpa
kompiler Jowo.

```bash
jowo --backend=asli halo.jowo -o halo
./halo
```

Keluaran yang diharapkan: perintah pertama mencetak
`jowo: 'halo.jowo' -> binari 'halo'`, perintah kedua mencetak
tiga baris keluaran program seperti langkah 3.

Arti flag: `-o halo` memberi nama binari hasil kompile `halo`.

Di Windows, `-o halo` menjadi `halo.exe`:

```powershell
.\jowo.exe --backend=asli halo.jowo -o halo
.\halo.exe
```

Catatan program konsol Windows: `halo.exe` adalah program
konsol. Bila diklik dua kali, jendelanya langsung tutup begitu
program selesai — itu normal, bukan crash. Jalankan dari
terminal supaya keluarannya terbaca. Contoh GUI siap klik ada
di `binari\halo_windows.exe` paket Windows.

Dari Linux kamu juga bisa membuat `.exe` Windows tanpa rustc:

```bash
jowo --backend=asli --target x86_64-pc-windows-gnu halo.jowo -o halo
```

Hasilnya `halo.exe`. Arti flag `--target
x86_64-pc-windows-gnu`: target Windows x86_64.

## Langkah 6 — coba galat pertamamu (sengaja)

Tujuan: belajar membaca pesan Hansip. Buat berkas `salah.jowo`:

```jowo
yen bener
    nulis "halo"
```

Lalu periksa:

```bash
jowo hansip salah.jowo
```

Keluaran yang diharapkan (kode keluar 1):

```text
Bosok! Kode mu bosok!
Hansip nolak kodene: sintakse salah.
salah.jowo:1:10: galat: dikarepake ':' sawise kahanan (ketemu BarisBaru)
  | yen bener
  |          ^
Sebabe: wangun pranyatan ing tandha ^ ora cocog karo sintaks Jowo, ...
Ndandani: delengen baris ing tandha ^ lan baris sadurunge: ...
```

Cara membacanya:

1. `salah.jowo:1:10` — berkas, baris 1, kolom 10.
2. Tanda `^` — posisi persis yang bermasalah: sesudah `bener`
   seharusnya ada titik dua `:`.
3. `Sebabe:` — sebabnya.
4. `Ndandani:` — cara memperbaikinya.

Perbaikannya: ubah baris pertama menjadi `yen bener:` lalu
jalankan lagi `jowo hansip salah.jowo`. Kali ini harus aman,
dan `jowo --backend=asli salah.jowo` mencetak `halo`.

Galat lingkungan (berkas hilang, target tidak
didukung) tidak diawali "Bosok" — itu bukan salah kodemu.

## Latihan kecil

1. Ubah `iki jeneng = "Arin"` menjadi namamu, jalankan lagi.
2. Ubah `iki a = 10` menjadi `iki a = 100`. Berapa keluarannya
   sekarang? Periksa tebakanmu dengan menjalankan programnya.
3. Tambahkan baris terakhir `nulis "Rampung."` lalu kompile
   ulang dengan `-o halo` dan jalankan `./halo`.

## Kesalahan umum

- **`jowo: command not found`** — belum terpasang atau `PATH`
  belum berisi `~/.local/bin` (langkah 1).
- **`ora bisa maca 'halo.jowo'`** — berkas tidak ketemu; kamu
  berada di folder lain. Periksa isi folder dengan `ls`
  (Linux) atau `dir` (Windows).
- **Memakai flag lama `--backend=rust`/`--rust`** — itu galat migrasi; hapus flag-nya. `jowo halo.jowo` tanpa flag sudah backend asli.
- **Indentasi acak** — blok di Jowo memakai indentasi (4 spasi
  per tingkat). Baris di dalam `yen` harus menjorok lebih
  dalam daripada baris `yen`-nya. Alat `jowo rapikake
  halo.jowo` merapikan format berkasmu (bab 08).

## Selanjutnya

Bab berikutnya: [02 — Dasar, tipe, dan variabel](02-dasar-tipe-variabel.md).
Semua perintah yang dipakai bab ini dirinci di
[referensi-perintah.md](referensi-perintah.md).
