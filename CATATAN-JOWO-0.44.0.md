# Catatan Jowo v0.44.0

Jowo v0.44.0 adalah tahap penghematan memori dan ukuran
sesudah v0.43.0. Fokusnya tiga: RAM async sesudah gelombang
sambungan, alokasi yang tidak perlu, dan ukuran binari serta
paket. Laras tetap hanya framework; penghematan umumnya ada
di inti Jowo.

## Yang berubah

- **Memori idle surut kembali.** Tumpukan fiber yang sudah
  kembali ke pool dan blok arena bebas yang besar sekarang
  dikembalikan halamannya ke sistem operasi saat scheduler
  menganggur, bergilir dan dibatasi per detik supaya tidak
  mengganggu permintaan yang sedang jalan. Halaman jaga
  tumpukan tidak disentuh, dan kegagalan pengembalian halaman
  diabaikan dengan aman. Sebelumnya memori sesudah gelombang
  1.000 sambungan menunggu tetap di titik tertingginya.
- **Salinan tidak perlu dihilangkan.** Angka utuh menjadi
  teks memakai satu buffer untuk semua digit dan kunci JSON
  Laras tidak lagi disalin dalam-dalam sebelum disimpan.
  Data permintaan dan sesi tidak dibagi
  antarpermintaan.
- **Binari lebih ramping.** Di aarch64, offset lokal dan
  konstanta lain sekarang memakai encoding instruksi
  terpendek, bukan selalu empat instruksi; kompiler aarch64
  menyusut dari sekitar 23,2 MB menjadi sekitar 17,0 MB.
  Bagian wadah ELF yang isinya nol tidak lagi disimpan di
  berkas. Program halo tetap di bawah 32 KiB dan dijaga
  regresi permanen bersama uji gelombang sambungan dan
  surutnya memori idle.

- **Cache binari besar diperbaiki.** Hash cache hasil
  kompile sekarang dihitung streaming per potongan, tidak
  lagi memuat seluruh binari, jadi aplikasi yang binarinya
  melewati 8 MiB (seperti contoh Ruang Jowo di aarch64)
  tidak lagi gagal `ora bisa maca binari asil kompile
  kanggo cache` saat `jowo laras migrasi`/`seed`/`mlaku`.
  Pesan galat cache menyebut jalur, ukuran, dan sebab
  aslinya. Regresi permanen `cache_binari_gedhe_044`
  membuktikan binari cache 12.156.928 byte, hash benar,
  dan jalan kedua memakai cache.
- **Admin awal otomatis, profil, dan daftar sendiri.**
  Basis data kosong pada migrasi/seed/`mlaku` pertama
  langsung punya admin awal: sandi dari `LARAS_SEED_SANDI`
  bila diatur kuat, bila tidak sandi acak ditampilkan
  sekali di terminal dan wajib diganti di `/laras/profil`
  saat login pertama. Pengguna biasa mendaftar sendiri di
  `/laras/dhaftar` tanpa seed dan tidak bisa memilih peran
  admin; seed hanya data awal sekali (termasuk sepuluh akun
  contoh Ruang Jowo) dan tidak menimpa sandi yang sudah
  diganti. Admin mengelola akun/peran/reset sandi di
  `/laras/panganggo`. Regresi `akun_awal_044` 12/12.

## Hasil uji

Pengukuran metode sama di VM Linux x86_64, v0.43.0 menjadi
v0.44.0: sesudah gelombang 1.000 sambungan menunggu lalu
menganggur 6 detik, PSS server inti surut dari 44,3 menjadi
35,8 MiB dan Laras dari 47,4 menjadi 29,6 MiB. Kompiler
aarch64 menyusut dari 23.220.488 menjadi 17.010.688 byte,
editor aarch64 dari 6.759.776 menjadi 5.427.200 byte,
kompiler x86_64 dari 13.103.368 menjadi 13.086.720 byte,
dan program halo dari 16.688 menjadi 16.384 byte. Editor
Raster tetap sekitar 23,9 MiB RSS di Xvfb.

Bootstrap ekstraksi bersih source final gen2=gen3=gen4
byte-identik (13.086.720 byte), nol Rust dengan jebakan
PATH bersih, deterministik tiga target, qemu aarch64 dan
Wine halo jalan. Soak glowing 186.304 permintaan dan
Ruang Jowo 107.748 permintaan, galat 0, login Ruang
10 akun. Regresi `ram_ukuran_044` 4/4, `wadah_umom` 20/20,
registry OK, Hansip 69/69, async inti 14/14, Laras async
44/44, keamanan 63/63 ditambah gerbang 100/100 dan
semantik 35/35, `ide_stabil_043` 27/27, `login_seed_043`
30/30, `akun_awal_044` 12/12,
`cache_binari_gedhe_044` 5/5, contoh kata 278/278.

Bukti masih VM/qemu/Wine/Xvfb; HP Android, PC Windows, dan
internet publik sungguhan belum terbukti untuk v0.44.0.
Ini bukan klaim aman mutlak dan bukan audit independen.

## Paket

Linux dibuat `.deb`, Windows dibuat `.tar.gz`. Source,
source IDE, dan contoh terpisah. Di HP:

```bash
bash pasang-jowo-0.44.0.sh && bash uji-jowo-0.44.0.sh
bash bootstrap-jowo-0.44.0.sh
```

Jangan memakai skrip/paket v0.43.0 untuk v0.44.0.
