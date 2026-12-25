# Kompile inkremental, LSP, dan registry paket

Bab ini menjelaskan tiga hal yang datang di Jowo v0.45.0:
kompile yang memakai cache dengan aman, server LSP untuk
editor, dan dependensi paket dari registry. Semuanya
memakai perintah yang sama seperti sebelumnya; tidak ada
kata kunci baru.

## Kompile inkremental

Mengompile program yang sama berulang kali sekarang jauh
lebih cepat. Kompiler menyimpan dua lapisan cache di folder
cache pengguna:

- **Cache binari.** Hasil kompile disimpan dengan kunci dari
  isi semua modul yang ikut (termasuk dependensi transitif),
  versi kompiler, target, dan registry builtin. Kalau tidak
  ada yang berubah, binari diambil dari cache dan hasilnya
  byte-sama dengan kompile bersih.
- **Cache frontend per modul.** Hasil baca/urai tiap modul
  disimpan terpisah, jadi mengubah satu modul tidak memaksa
  modul lain diurai ulang.

Cache yang rusak atau setengah tertulis tidak akan
menghasilkan binari salah: isinya diperiksa hash-nya, dan
kalau tidak cocok kompiler mengompile ulang dari awal lalu
memperbaiki cache-nya. Mengubah berkas dependensi membuat
entri lama tidak dipakai lagi; mengubah berkas yang tidak
terkait tidak mengganggu cache program ini.

Dua perintah yang berguna:

```bash
jowo --tanpa-cache program.jowo   # jangan baca/tulis cache
jowo --resikake-cache             # hapus semua cache kompile
```

`--tanpa-cache` juga berlaku untuk `jowo bangun`. Pemeriksaan
Hansip tidak menulis cache. Cache bisa membesar untuk
proyek besar; hapus dengan `--resikake-cache` bila perlu.

Angka ukur di mesin pengembangan (VM Linux x86_64):
contoh Laras `jowo laras bangun` turun dari sekitar 12,4
detik dingin menjadi sekitar 6,8 detik hangat, Ruang Jowo
dari 17,3 menjadi 10,0 detik, dan program kecil dari 0,10
menjadi 0,02 detik. Kompile pertama (dingin) sedikit lebih
lambat daripada tanpa cache karena cache ditulis sekali.

## Server LSP dan autocomplete

`jowo lsp` menjalankan server Language Server Protocol
lewat stdio, untuk editor yang mendukung LSP:

```bash
jowo lsp
```

Yang bisa dilakukan server ini:

- **Diagnostik Hansip** saat berkas dibuka, diubah, dan
  disimpan: pesan `Bosok!` dengan sebab dan `Ndandani:`,
  pada baris dan kolom yang benar. Yang dilaporkan galat
  pertama yang ditemukan Hansip.
- **Completion**: 57 kata kunci, simbol dari berkas yang
  sedang dibuka, dan anggota modul lokal sesudah titik.
  `wadah umom` ditawarkan sebagai satu saran; `umom` sendiri
  adalah pengubah, bukan kata kunci ke-58, dan `bolean`
  adalah tipe.
- **Hover**: arti kata kunci dan simbol di bawah kursor.
- **Go-to-definition**: ke definisi simbol di berkas yang
  sama, anggota modul lokal, dan alias impor.

IDE Jowo memakai sumber saran yang sama untuk autocomplete
di mode Raster: daftar saran muncul saat mengetik atau
dengan Ctrl+Space, dipilih dengan Ctrl+Panah atau klik,
dimasukkan dengan Ctrl+Enter atau klik, dan ditutup dengan
Esc.

Batasnya jujur: simbol dikenali dari pemindaian teks, bukan
pohon sintaks penuh; anggota paket dependensi belum
dirampungake; saran dibatasi 80 butir.

## Dependensi dan registry paket

Dependensi lokal yang lama tetap bekerja:

```ini
# jowo.proyek
paket.alat = ../alat@^0.1.0
```

Baru di v0.45.0, dependensi juga bisa datang dari
**registry**: folder lokal atau alamat HTTP statis yang
kamu tunjuk sendiri di `jowo.proyek`. Jowo tidak membawa
registry internet bawaan; tidak ada server publik yang
disediakan, jadi registry-nya kamu sediakan sendiri
(folder bersama, server berkas statis, dan sebagainya).

```ini
# jowo.proyek
registry = ../registry-ku
paket.alat = registry@^0.1.0
```

Perintahnya:

```bash
jowo paket tambah alat registry@^0.1.0
jowo paket tambah alat ../alat@^0.1.0
jowo paket pasang
jowo paket daftar
jowo paket hapus alat
jowo paket terbit ../alat ../registry-ku
jowo kunci
```

`jowo paket terbit` menerbitkan paket lokal ke folder
registry. `jowo paket tambah` mencatat dependensi di
`jowo.proyek`, memasangnya, dan menulis `jowo.kunci`.
Berkas kunci sekarang mencatat sumber, versi persis, dan
hash isi tiap paket, jadi pemasangan berikutnya bisa
memeriksa isinya byte demi byte. Paket terpasang diimpor
seperti dependensi lokal:

```jowo
nganggo paket.alat
nulis alat.sapa("Arin")
```

Anggota paket tetap privat kecuali ditandai `publik`,
sama seperti dependensi lokal.

Keamanan dan batasnya:

- Hash isi tidak cocok, jalur keluar folder (`../` yang
  menyelinap), symlink di dalam paket, dan nama paket yang
  tidak sah semuanya ditolak dengan galat jelas.
- Konflik versi (misalnya satu bagian meminta `^1` dan
  bagian lain `^2`) adalah galat jelas, dan `jowo.proyek`
  dikembalikan seperti sebelum perintah gagal.
- Sesudah terpasang sekali, paket bisa dipasang lagi dari
  cache lokal tanpa jaringan. Registry yang tidak bisa
  dihubungi dan belum ada cache-nya memberi galat jelas,
  bukan crash.
- HTTP biasa hanya untuk alamat lokal (loopback); alamat
  jauh harus HTTPS supaya isinya terverifikasi.

## Fuzzing

Rilis ini juga diuji dengan fuzzing yang lebih luas:
mutasi deterministik atas lexer, parser, Hansip, backend,
template Laras, rasterizer, manifes proyek/kunci, registry,
dan protokol LSP — belasan ribu kasus di mesin
pengembangan. Dua temuan diperbaiki: template bersarang
sangat dalam kini ditolak galat rapi (bukan menjebak
proses), dan bita NUL di sumber/manifes ditolak dengan
posisi yang jelas. Itu bukan bukti aman mutlak; batasnya
ditulis di catatan rilis.
