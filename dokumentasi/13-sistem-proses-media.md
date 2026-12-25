# 13 — Sistem, Proses, dan Media

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


## Tujuan

Setelah bab ini kamu bisa: menjalankan program lain tanpa shell dengan
batas waktu dan keluaran, menjalankan proses latar untuk GUI, membaca
pengaturan lingkungan dengan aman, memakai API jalur yang benar di Linux
dan Windows, dan mengolah gambar/suara/video lewat `media`.

## Konsep

- `nganggo sistem` — proses eksternal tanpa awalan, pengaturan lingkungan
  yang diperiksa, proses latar, isi folder, API jalur, dan tanggal
  `wektu_...` (bab 09).
- `nganggo media` — gambar, suara, video lewat `ffmpeg`/`ffprobe`
  eksternal, hanya dicari saat dipanggil. Nama lama `gambar_swara` tetap
  jalan.
- Berkas, lingkungan, dan argumen tetap bawaan global (`waca_berkas`,
  `sakubeng`, `argumen`, `cacah_argumen`), bukan modul.
- Proses yang dijalankan hidup dengan izin pengguna yang sama. Ini
  **bukan sandbox**.

## Kode lengkap

Simpan sebagai `sistem.jowo` (Linux; `/bin/echo` adalah program Linux):

```jowo
nganggo sistem
nganggo media

nulis "ing Windows:", sistem.ing_windows()
nulis "wadhah saiki:", sistem.wadhah_saiki()
nulis "dalan mutlak:", sistem.dalan_mutlak("cathetan.txt")
iki kode = sistem.lakokake("/bin/echo", ["halo-proses"], "", "", 5, 65536)
nulis "kode metu:", kode
nulis "weton:", sistem.weton_pungkasan()
nulis "ffmpeg ana:", media.kasedhiya()
```

### Cara menjalankan satu per satu

1. `jowo hansip sistem.jowo`
2. `jowo sistem.jowo`

### Keluaran

```text
ing Windows: false
wadhah saiki: /tmp/jowo-doc2
dalan mutlak: /tmp/jowo-doc2/cathetan.txt
kode metu: 0
weton: halo-proses

ffmpeg ana: true
```

Folder kerja dan `ffmpeg ana` mengikuti mesinmu. Baris kosong sesudah
`halo-proses` berasal dari newline keluaran `echo`.

### Penjelasan baris penting

- `sistem.lakokake(program, argumen, isian, wadhah, wates_detik, wates_bita)
  -> utuh` menjalankan program **tanpa shell**: setiap unsur `argumen`
  adalah satu argumen utuh, jadi spasi, `;`, dan `$(...)` tidak pernah
  menjadi perintah. `isian` ditulis ke stdin lalu ditutup (`""` = stdin
  kosong). `wadhah` `""` berarti folder program ini.
- Batas wajib di **semua backend** (Rust dan asli Linux/PE): waktu
  1..3600 **detik**, keluaran
  1024..16 MiB per aliran (sisanya dibaca dan dibuang). Hasil: kode keluar
  program, `128+sinyal` di Unix, `-2` bila batas waktu lewat (sekelompok
  proses dimatikan di Unix; Job Object di Windows), `-1` bila masukan
  tidak sah atau program tidak bisa dijalankan.
- Keluaran terakhir di thread ini dibaca sesudahnya:
  `sistem.weton_pungkasan()`, `sistem.galat_pungkasan()`,
  `sistem.kapotong_pungkasan()`. Panggilan berikutnya menimpa hasil
  sebelumnya, jadi baca dulu sebelum menjalankan lagi.
- `sistem.ing_windows() -> bolean` hanya untuk tulisan/tempat yang
  memang beda tiap sistem, bukan untuk mengurai jalur sendiri.
- `sistem.dalan_mutlak(jalur)` tekstual tanpa menyentuh berkas: relatif
  digabung folder saat ini, `.`/`..` dirapikan. Di Windows hasilnya selalu
  backslash dengan drive/UNC yang benar. `sistem.dalan_kanonik(jalur)`
  kanonik sistem bila berkas ada (`""` bila tidak ada).
  `sistem.dalan_padha(a, b)` membandingkan tekstual; di Windows tanpa
  peduli huruf besar/kecil. Tautan ke berkas yang sama tetap dianggap beda.
- `sistem.wadhah_saiki()`, `sistem.wadhah_binari()`,
  `sistem.golek_program(nama)` (di Windows mencoba `.exe`/`.com` menurut
  PATHEXT, tidak pernah menebak `.bat`/`.cmd`),
  `sistem.bisa_dilakokake(jalur)`, `sistem.isi_wadhah(jalur)` (isi satu
  folder, folder dulu berakhiri `/`, urut nama, maks 2000, tidak rekursif).

> Migrasi dari backend asli lama: sebelum v0.5.2 runtime backend
> asli salah membaca `wates_detik` sebagai milidetik, sehingga contoh
> lama menulis `5000` untuk maksud 5 detik. Sejak v0.5.2 semua backend
> memakai detik. Ubah `5000` menjadi `5`; nilai `5000` sekarang di
> luar rentang 1..3600 dan ditolak dengan kode `-1`. Batas byte juga
> sama di semua backend: 1024..16 MiB per aliran.

## Proses latar untuk GUI

`lakokake` menghalangi thread yang memanggil; di GUI jendelanya membeku
selama itu. Untuk editor/GUI ada proses latar:

- `sistem.lakokake_latar(program, argumen, isian, wadhah, wates_detik,
  wates_bita) -> utuh` — hasil > 0 adalah tanda pekerjaan, `-1` gagal.
  Maks 16 pekerjaan per thread.
- `sistem.priksa_latar(tandha) -> utuh` — `-3` masih jalan, `-2` batas
  waktu, `-4` dimatikan pengguna, `-1` tidak dikenal, selain itu kode
  keluar program.
- `sistem.weton_latar(tandha)`, `galat_latar`, `kapotong_latar` —
  keluaran kumulatif sejak awal, jadi bisa ditampilkan mengalir.
- `sistem.pateni_latar(tandha)`, `sistem.busak_latar(tandha)`.

Batas jujur: batas waktu baru ditindak saat `priksa_latar`/`weton_latar`/
`galat_latar` dipanggil; tidak ada thread penjaga. Pola pakainya: mulai
pekerjaan, lalu periksa berkala dengan `gui.saben`. Inilah yang dipakai
editor Jowo untuk Kompile/Lakokake/Rapikake/Peling/Hansip (bab 17).

## Pengaturan lingkungan yang aman

Bawaan lama `sakubeng(nama)` mengembalikan `""` bila tidak disetel, dan
`sakubeng_utuh(nama, baku)` diam-diam kembali ke bawaan bila rusak. Untuk
pengaturan penting pakai versi yang diperiksa di `sistem`:

- `sistem.sakubeng_utuh_aman(nama, baku, paling_sithik, paling_akeh)
  -> asil<utuh, tulisan>`
- `sistem.sakubeng_tulisan_aman(nama, baku) -> asil<tulisan, tulisan>`
- `sistem.sakubeng_bolean_aman(nama, baku) -> asil<bolean, tulisan>`
  (menerima persis `bener`/`salah`, `true`/`false`, `ya`/`ora`, `1`/`0`)

Tidak disetel berarti bawaan; disetel tetapi rusak adalah `Kliru` yang
menyebut nama dan sebab **tanpa nilai itu sendiri**, supaya rahasia tidak
bocor ke pesan galat. Untuk pengguna akhir, pengaturan sebaiknya di dalam
aplikasi, bukan menyuruh pengguna mengisi variabel lingkungan.

## Media: gambar, suara, video

`media` tidak menanam mesin media sendiri: ia memanggil `ffmpeg` dan
`ffprobe` eksternal di PATH (di Windows `ffmpeg.exe`/`ffprobe.exe` yang
dipasang sendiri, tidak dibundel dan belum diuji dengan ffmpeg Windows
sungguhan). Periksa dulu `media.kasedhiya()`.

API penting (nama baru; nama lama dalam kurung tetap jalan):

- Keterangan: `media.kasedhiya() -> bolean`,
  `media.katrangan(jalur)` (lama `info`), `media.jembar(jalur) -> utuh`,
  `media.dhuwur(jalur) -> utuh`, `media.suwene(jalur) -> pecahan` (lama
  `durasi`), `media.rupane(jalur) -> tulisan` (lama `jenis`; hasilnya
  `"gambar"`/`"audio"`/`"video"`).
- Gambar: `media.owahi_ukuran(saka, tujuwan, jembar, dhuwur)`,
  `media.potong_gambar(saka, tujuwan, x, y, jembar, dhuwur)`,
  `media.ireng_putih(saka, tujuwan)`, `media.puter_gambar(saka, tujuwan,
  derajat)`, `media.owahi_wujud(saka, tujuwan)` (lama `owahi_format`;
  wujud tujuan dari ekstensi berkas tujuan).
- Suara/video: `media.potong_swara(saka, tujuwan, wiwit, suwene)`,
  `media.potong_tontonan(...)`, `media.jupuk_swara(video, tujuwan)`,
  `media.gambar_cilik(video, tujuwan, wektu, jembar)` (sampul video).

Semua operasi berkas media mengembalikan **tulisan galat**: `""` berarti
berhasil, selain itu sebabnya. Pola pakainya seperti contoh nyata
`uji/fixtures/contoh-lama/olah_media/`:

```bash
jowo hansip uji/fixtures/contoh-lama/olah_media/utama.jowo
jowo uji/fixtures/contoh-lama/olah_media/utama.jowo
```

Contoh itu mengolah `masukan/foto.png`, `foto.jpg`, `swara.wav`, dan
`video.mp4` menjadi `keluaran/` di sampingnya, memakai berkas gawan
supaya binari boleh dipindah. Bila ffmpeg tidak ada, contoh mencetak
galat yang jelas dan berhenti rapi.

Backend asli sejak v0.7.0 Tahap 3B: `sistem`, shim `proses`, `media`,
dan shim `gambar_swara` sudah pindah. Deklarasi API-nya satu sumber di
berkas `.jowo`, logikanya ditulis Jowo di `pustaka/sistem/asli.jowo`
dan `pustaka/media/asli.jowo`, dan primitif OS kecil di runtime hanya
menangani spawn tanpa shell, pipa stdin/stdout/stderr, grup proses
Linux/Job Object Windows, jalur/lingkungan mentah, dan isi folder
mentah. Backend asli Linux x86_64/aarch64 dan PE Windows karena itu
bisa memakai proses biasa, proses latar, jalur, lingkungan aman, isi
folder, dan media tanpa rustc pada jalur backend asli.
(Riwayat ≤v0.33.0: backend Rust lama fitur
penuh dengan perilaku yang sama.

Contoh deterministiknya ada di `uji/fixtures/contoh-lama/tahap3b_sistem_media/`:

```bash
jowo uji/fixtures/contoh-lama/tahap3b_sistem_media/utama.jowo
jowo --backend=asli -o tahap3b uji/fixtures/contoh-lama/tahap3b_sistem_media/utama.jowo
./tahap3b
```

Contoh itu tidak menulis berkas dan tidak membutuhkan ffmpeg, jadi
tetap selesai di Windows yang belum punya ffmpeg; baris terakhirnya
`HASIL: LULUS`. Operasi media sungguhan tetap membutuhkan ffmpeg dan
ffprobe eksternal di PATH. Di Windows/Wine, jalur tanpa ffmpeg dan
logika pemanggilan dengan program pengganti `.exe` sudah diuji;
ffmpeg Windows sungguhan belum diuji dan tidak dibundel.

## Latihan kecil

1. Jalankan program yang tidak ada dengan `lakokake` dan cetak kode serta
   `galat_pungkasan()`.
2. Cetak `sistem.isi_wadhah(sistem.wadhah_saiki())` dan hitung isinya
   dengan `dawa`.
3. Bila ffmpeg ada, kecilkan satu fotomu dengan `media.owahi_ukuran`
   dan periksa tulisan galatnya kosong.

## Kesalahan umum

- **Menempel perintah jadi satu tulisan shell.** `lakokake` tanpa shell;
  pisahkan program dan setiap argumennya. Itu juga yang membuatnya aman
  dari injeksi perintah.
- **Batas waktu/byte di luar rentang.** Semua backend menolak dengan
  `-1` dan sebab di `galat_pungkasan()`. Satuan waktunya detik
  (1..3600), bukan milidetik; `5000` untuk 5 detik adalah cara lama
  backend asli yang sudah diperbaiki di v0.5.2.
- **Membaca `weton_pungkasan` sesudah panggilan lain.** Hasilnya sudah
  tertimpa; salin dulu ke variabel.
- **GUI membeku saat `lakokake`.** Pakai proses latar + `gui.saben`.
- **Mengira `media` membawa ffmpeg.** Tidak; pasang ffmpeg/ffprobe
  sendiri dan periksa `media.kasedhiya()`.
- **Mengurai jalur Windows dengan `/` sendiri.** Pakai
  `dalan_mutlak`/`dalan_kanonik`/`dalan_padha`.
