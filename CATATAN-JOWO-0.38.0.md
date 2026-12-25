# Catatan Rilis Jowo v0.38.0

Jowo v0.38.0 adalah rilis perbaikan keamanan. Fokusnya satu:
menyelesaikan temuan tingkat sedang (B-01 sampai B-08) dan
rendah/catatan (C-01 sampai C-05) dari audit Hansip/FFI internal
pada v0.32.0, yang waktu itu sengaja ditunda sesudah temuan
kritis dan tinggi diperbaiki pada v0.33.0.

Setiap temuan direproduksi dulu pada binari v0.37.0, lalu
diperbaiki di akarnya, dan kasusnya dijadikan regresi permanen.
Ini audit dan perbaikan internal oleh penulis kodenya sendiri,
bukan audit independen. Jangan menganggap Jowo aman mutlak;
batasnya ditulis di bagian akhir catatan ini.

## Yang diperbaiki

- **B-01, urutan tandha.** Urutan seperti `bebarengan aman
  deklarasi` dulu membuat tandha `aman`/`bebaya` tidak terlihat
  pemeriksa. Sekarang urutan tandha harus kanonis (`publik`,
  lalu `aman`/`bebaya`, lalu `warisan`, lalu `bebarengan`);
  urutan lain ditolak dengan pesan dan cara memperbaikinya.
  Kode lama yang urutannya tidak kanonis perlu disusun ulang.
- **B-02, simbol FFI berbahaya.** Daftar simbol C yang dilarang
  dideklarasikan lewat `njero`/`njaba` sekarang satu daftar
  kanonis, dengan nama dinormalisasi dulu (varian akhiran `64`,
  `_chk`, awalan pustaka, dan varian Windows ikut tertutup).
  Kelasnya meliputi format string, shell/proses/utas mentah,
  sinyal ke proses lain, pemuatan kode, memori mentah, mutasi
  lingkungan/uid, dan syscall mentah. Klaim `aman njaba` hanya
  diterima untuk keluarga pustaka yang dikenal; simbol asing
  harus dinyatakan `bebaya njaba` dan dipanggil di blok
  `bebaya:`. Ini pagar kecelakaan, bukan sandbox: `njero` lama
  tetap tepercaya dan tanda tangan C yang salah deklarasi tetap
  janji penulisnya.
- **B-03, callback FFI.** Callback yang konteksnya bukan argumen
  C kedua dulu diam-diam tidak memanggil cekelan. Sekarang
  trampolin meneruskan empat argumen C pertama dan mencari
  konteks terdaftar di antaranya: konteks argumen pertama
  memberi cekelan `(0, 0)`, kedua memberi `(arg1, konteks)`
  seperti bentuk lama, ketiga dan keempat memberi
  `(arg1, arg2)`. Sesudah `ffi_batal_bali` atau untuk konteks
  asing, cekelan tidak dipanggil, hasilnya 0, dan ada
  peringatan di stderr — tidak lagi diam.
- **B-04, nama privat modul.** Nama berawalan `_` sekarang
  benar-benar privat berkas/modul pemiliknya: jalur seperti
  `laras._cilik` dari luar ditolak, termasuk lewat alias dan
  anotasi tipe, dan `publik` tidak membukanya. Pakai API publik
  modulnya, atau buang awalan `_` bila memang ingin diekspor.
- **B-05, `bareng` masuk lagi.** Membaca atau memasang nilai
  `bareng` yang sama dari dalam `owahi_bareng` dulu diam-diam
  memberi nilai lama atau menimpa hasil luar. Sekarang ketiganya
  (`waca_bareng`, `pasang_bareng`, `owahi_bareng` bersarang)
  berhenti dengan pesan yang jelas. Simpan nilai yang dibutuhkan
  sebelum `owahi_bareng`, atau kembalikan dari deklarasinya.
- **B-06, penetapan yang mengubah wadahnya sendiri.** Pola
  seperti `d[2] = rusak(&owah d)` dulu bisa berhenti di tengah
  sesudah wadahnya berubah, dan aturannya tidak seragam.
  Sekarang Hansip menolak pola sisi kanan yang mengubah wadah
  tempat penetapan, dengan saran menyimpan hasilnya dulu memakai
  `iki`. Perangan yang berbeda dan pembacaan biasa tetap boleh.
- **B-07, iterasi daftar ber-`Pungkasan`.** `kanggo` atas daftar
  yang isinya tidak bisa disalin memang memindahkan daftarnya
  (elemennya di-drop satu-satu selama iterasi), berbeda dari
  daftar biasa yang snapshot. Semantik itu dipertahankan karena
  elemennya tidak bisa disalin, tetapi sekarang didokumentasikan
  dan pesan galatnya menyebut pemindahan itu. Bila daftarnya
  masih dibutuhkan sesudah iterasi, pakai iterasi indeks.
- **B-08, menyalin pegangan.** `salinan` untuk `bareng`,
  `pangirim`, `panampa`, dan `atom_utuh` sekarang boleh berapa
  pun isinya, karena yang disalin hanya pegangannya. Isi yang
  tidak bisa disalin tetap tidak bisa disalin keluar lewat
  `waca_bareng`. Aturan `BisaKirim`/`BisaBareng` untuk wadah
  interior dilengkapi dan diuji sebagai matriks; `owah_njero`
  tetap bukan `BisaBareng`, dan `kunci_waca<owah_njero>` tetap
  ditolak keduanya.
- **C-01, balik `kabeneran` dari C.** Nilai balik `kabeneran`
  sekarang dibaca sebagai `_Bool` C, yaitu byte rendahnya saja.
  Bila pustaka C mengembalikan bilangan bulat 32-bit yang bisa
  bernilai selain 0/1, deklarasikan sebagai `utuh32` dan
  bandingkan dengan `!= 0`.
- **C-02, pemuatan pustaka dan pengerasan binari.** Pustaka yang
  dibuka lewat FFI sekarang dimuat lokal, bukan global, jadi
  simbolnya tidak lagi bisa menyela pustaka lain. Binari Linux
  dinamis sekarang PIE dengan RELRO penuh, BIND_NOW, dan
  RUNPATH `$ORIGIN` supaya pustaka di samping binari ditemukan.
  Binari Linux statis tetap non-PIE, dan binari Windows belum
  memakai Control Flow Guard; keduanya dinyatakan apa adanya,
  bukan diklaim.
- **C-03, variadic pecahan aarch64.** Panggilan variadic dengan
  argumen `pecahan`/`pecahan32` untuk target aarch64 sekarang
  dikompile; sebelumnya ditolak backend. Bukti saat ini hasil
  kompile dan pemeriksaan encoding, belum dijalankan di mesin
  aarch64 sungguhan.
- **C-04, builtin penunjuk di `aman`.** Ternyata sudah tertutup
  sejak v0.33.0; di rilis ini dikunci dengan regresi per builtin
  supaya tidak terbuka lagi.
- **C-05, korpus kasus.** Ditambah korpus regresi 92 kasus untuk
  semua temuan B/C dan fuzz terarah 160 kasus (tandha, simbol,
  nama privat, callback, `bareng`, iterasi, penetapan, wadah
  cekelan, builtin di `aman`), semuanya lulus pada binari rilis
  ini.

Dokumentasi juga dirapikan untuk pembaca baru: README dan
dokumen lain ditulis ulang dengan bahasa Indonesia yang lebih
natural, hasil uji Jowo sendiri dimasukkan apa adanya, dan
klaim lama yang sudah tidak berlaku dibetulkan.

## Hasil uji v0.38.0

Diuji 24 Desember 2026 di mesin pengembangan (VM Linux x86_64,
loopback, tampilan Xvfb):

- Regresi B/C baru: gerbang 100/100, FFI 74/74, semantik 35/35,
  korpus B/C 92/92, fuzz terarah 160/160.
- Regresi temuan kritis/tinggi lama tetap lulus 63/63 dan
  registry builtin hijau, jadi perbaikan ini tidak melemahkan
  gerbang v0.33.0.
- Suite relevan lain (ownership, drop/interior, async,
  closure/Send-Sync, Laras, scripting, IDE, renderer, proyek,
  CLI, dan lain-lain) lulus; dua suite dilewati karena pustaka
  WebKit tidak ada di VM itu.
- Bootstrap dari ekstraksi bersih source: generasi 2, 3, dan 4
  byte-identik, nol Rust — tidak ada rustc, cargo, cc, gcc,
  clang, as, atau ld yang terpanggil selama bootstrap, suite,
  dan audit ekstraksi bersih (dijaga jebakan PATH).
- Soak server produksi (4 worker, 20 sambungan, loopback):
  contoh glowing 182.781 permintaan dan contoh Ruang Jowo
  109.308 permintaan, keduanya 0 galat.
- Audit paket 1.153 pemeriksaan, 0 gagal; audit ekstraksi
  bersih 37 pemeriksaan, 0 gagal.

## Memasang dan menguji di Ubuntu/Debian ARM64

Letakkan `jowo-0.38.0-aarch64.deb`, `pasang-jowo-0.38.0.sh`, dan
`uji-jowo-0.38.0.sh` di folder yang sama, lalu:

```bash
bash pasang-jowo-0.38.0.sh && bash uji-jowo-0.38.0.sh
```

Untuk membangun kompiler dari source di mesin yang sama,
letakkan juga `bootstrap-jowo-0.38.0.sh` dan
`jowo-0.38.0-source.tar.gz` di folder itu, lalu:

```bash
bash bootstrap-jowo-0.38.0.sh
```

Skrip pasang/uji/bootstrap hanya untuk versinya sendiri: skrip
0.38.0 untuk Jowo v0.38.0.

## Batas yang belum terbukti

- Belum terbukti di HP Android dan PC Windows sungguhan untuk
  versi ini; bukti rilis ini dari VM Linux x86_64 dan Xvfb.
  qemu-aarch64 dan Wine tidak tersedia di VM itu, jadi binari
  aarch64 dan Windows baru diperiksa hasil kompile silangnya.
- Perbaikan galat 403 asal formulir Laras belum terbukti beres
  di HP sungguhan.
- Belum ada audit independen dan belum ada uji internet publik
  berhari-hari. FFI tetap bukan sandbox, dan `aman` adalah
  janji penulis yang diperiksa gerbangnya, bukan bukti mutlak.
- Aset IDE belum ditanam ke binari editor; folder `aset/` dan
  `pustaka/` tetap harus berada di samping binarinya.
