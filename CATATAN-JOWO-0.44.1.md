# Catatan Jowo v0.44.1

Jowo v0.44.1 adalah patch perbaikan untuk v0.44.0.
Tidak ada fitur baru dan tidak ada kata kunci baru.
Paket dan source tetap nol Rust: tidak ada berkas `.rs`,
Cargo, atau binari Rust di dalamnya.

## Bus error binari aarch64 di HP diperbaiki

Di Ubuntu HP pengguna, semua binari aarch64 v0.44.0 kena
`Bus error (core dumped)` langsung saat startup, termasuk
`jowo --version` dan `./editor_jowo` dari `/usr/lib/jowo`,
tanpa keluaran apa pun. Editor v0.43.0 sebelumnya jalan
bagus di HP yang sama, dan log startup terakhir masih sesi
v0.43.0 yang selesai normal, jadi binari v0.44.0 mati
sebelum menulis log apa pun.

Penyebabnya perubahan ukuran di v0.44.0: segmen wadah ELF
ditulis sebagai BSS `filesz=0` dengan `p_offset` persis di
akhir berkas. Di VM dan qemu bentuk itu jalan, tetapi di
proot HP halaman wadah pertama yang disentuh entry tidak
terpetakan sebagai memori anonim, sehingga proses kena
Bus error. Perbandingan program header v0.43.0 dan v0.44.0
menunjukkan itu satu-satunya perbedaan struktur segmen:
alamat dan offset tetap kongruen modulo `p_align`, dan
`filesz <= memsz` tetap benar.

Di v0.44.1 segmen wadah dikembalikan ke bentuk v0.43.0
yang terbukti di HP: wadah nol ditulis di berkas dan
`filesz = memsz`, untuk ELF statis maupun dinamis, aarch64
maupun x86_64. Penghematan lain v0.44.0 tetap: encoding
konstanta aarch64 terpendek, memori async yang surut saat
menganggur, dan pengurangan salinan data. Binari hanya
bertambah sebesar wadah nolnya (puluhan KiB, terkompresi
jauh lebih kecil di paket).

Regresi permanen `uji/elf_wadah_0441_e2e.py` memeriksa
struktur ELF hasil kompile: tidak ada segmen LOAD BSS
`filesz=0`, segmen wadah RW `filesz=memsz`, isi segmen di
dalam berkas, dan alamat/offset kongruen modulo align;
halo aarch64 juga dijalankan lewat qemu. Regresi itu gagal
pada binari editor dan kompiler aarch64 v0.44.0 persis di
segmen wadahnya, dan lulus pada binari v0.44.1.

## Hasil uji

- Regresi ELF wadah 33/33 pada binari hasil kompile, dan
  95/95 termasuk binari kompiler/editor aarch64 dan x86_64
  final; binari v0.44.0 gagal tepat di segmen wadahnya.
- Bootstrap dari ekstraksi bersih source: gen2, gen3, dan
  gen4 byte-identik (13.136.280 byte), nol Rust dengan
  jebakan PATH bersih, deterministik tiga target.
- qemu aarch64: `jowo --version` mencetak 0.44.1, halo
  jalan 42, editor mulai dan hanya berhenti karena tidak
  ada layar di qemu (bukan Bus error). Wine PE juga jalan.
- Suite: Hansip 69/69, keamanan 63/63 + gerbang 100/100 +
  semantik 35/35, registry builtin OK, `wadah umom` 20/20,
  async inti 14/14, Laras async 44/44, contoh kata 278/278,
  cache binari besar 5/5, IDE stabil 27/27, login/seed
  30/30, akun awal 12/12.
- Soak contoh Laras 207.959 permintaan galat 0 dan Ruang
  Jowo 123.347 permintaan galat 0, login 10 akun.
- Skrip pasang sekarang menguji binari hasil ekstrak
  dengan `--version` sebelum menukar pemasangan lama;
  binari yang tidak bisa jalan di mesin itu ditolak dan
  pemasangan lama tetap utuh.
- Audit paket dan audit ekstraksi bersih dicatat di
  checkpoint rilis; SHA256SUMS 10/10 cocok.

Bukti v0.44.1 dari VM Linux x86_64, qemu aarch64, Wine, dan
Xvfb; menjalankan patch ini di HP Android dan PC Windows
sungguhan belum terbukti dan menunggu uji pengguna. Jowo
tetap bukan aman mutlak dan belum diaudit independen.

## Memasang

Di Ubuntu/Debian ARM64 HP, letakkan
`jowo-0.44.1-aarch64.deb`, `pasang-jowo-0.44.1.sh`, dan
`uji-jowo-0.44.1.sh` di satu folder, lalu:

```bash
bash pasang-jowo-0.44.1.sh && bash uji-jowo-0.44.1.sh
bash bootstrap-jowo-0.44.1.sh
```

Jangan memakai skrip/paket v0.44.0 untuk v0.44.1, dan
jangan mencampur binari satu versi dengan folder
`pustaka/` versi lain.
