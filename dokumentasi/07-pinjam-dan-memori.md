# 07 — Pinjam dan memori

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

- meminjam nilai untuk dibaca dengan `&`,
- meminjam untuk diubah dengan `&owah`,
- memakai isi pinjaman dengan `*`,
- memberi pinjaman ke fungsi,
- menulis lifetime bernama `'a` bila hubungan pinjamannya
  perlu disebut,
- memakai cekelan yang keadaannya bertahan (FnMut), drop
  `Pungkasan`, dan mutasi interior aman secara ringkas,
- memahami penolakan Hansip soal memori yang paling umum.

## Konsep: pemilik dan pinjaman

Setiap nilai punya pemilik (variabel yang menyimpannya).
Kadang kamu hanya perlu **meminjam** nilai itu sebentar —
membacanya atau mengubahnya — tanpa mengambil alih
kepemilikannya. Hansip memeriksa pinjaman ini sebelum kompile,
supaya tidak ada dua pihak mengubah nilai yang sama bersamaan
atau memakai nilai yang sudah berpindah.

Dua macam pinjaman:

- `&x` — pinjaman biasa: boleh banyak bersamaan, hanya dibaca.
- `&owah x` — pinjaman ubah: hanya boleh satu, dan isinya bisa
  diubah lewat `*m`. Selama pinjaman ubah hidup, pemiliknya
  tidak boleh dipakai.

Tanda `*` di depan pinjaman artinya "isi yang dipinjam":
`*r` membaca isinya, `*m = 20` mengubah isinya.

Kabar baiknya: pinjaman berakhir pada pemakaian terakhirnya,
bukan di akhir blok. Sesudah pinjaman terakhir dipakai,
pemiliknya boleh dipakai lagi di blok yang sama.

## Kode lengkap

Buat berkas `pinjam.jowo`:

```jowo
iki jeneng = "Arin"
iki r = &jeneng
nulis *r
nulis jeneng
iki skor = 10
iki m = &owah skor
*m = 20
nulis skor
upomo sapa(jeneng: &tulisan):
    nulis "Halo,", *jeneng
sapa(&jeneng)
nulis jeneng
```

## Cara menjalankan

```bash
jowo --backend=asli pinjam.jowo
```

Di Windows:

```powershell
.\jowo.exe --backend=asli pinjam.jowo
```

## Keluaran yang diharapkan

```text
Arin
Arin
20
Halo, Arin
Arin
```

## Penjelasan baris penting

- `iki r = &jeneng` meminjam `jeneng` untuk dibaca.
  `nulis *r` mencetak isi pinjaman: `Arin`. Sesudah itu `r`
  tidak dipakai lagi, jadi `nulis jeneng` boleh.
- `iki m = &owah skor` meminjam `skor` untuk diubah.
  `*m = 20` mengubah isi `skor` menjadi 20 lewat pinjaman.
  Sesudah itu `m` selesai, jadi `nulis skor` mencetak `20`.
- Parameter `jeneng: &tulisan` artinya fungsi `sapa` menerima
  pinjaman tulisan, bukan mengambil alih. Panggilannya
  `sapa(&jeneng)`. Karena hanya dipinjam, `jeneng` tetap bisa
  dipakai sesudah panggilan.

Contoh yang lebih lengkap — dua pinjaman biasa bersamaan,
pinjaman bidang wangun yang terpisah, dan memindahkan satu
bidang dengan `pindhah(...)` — ada di `uji/fixtures/contoh-lama/pinjam.jowo`:

```bash
jowo --backend=asli uji/fixtures/contoh-lama/pinjam.jowo
```

Meminjam hasil panggilan langsung juga boleh, misalnya
`sapa(&gawe_jeneng())`: nilai sementara itu dimiliki slot
tersembunyi di upomo pemanggil, dibebaskan sebelum slot
yang sama dipakai lagi (misalnya putaran berikutnya) dan
paling lambat saat upomo pemanggil kembali, jadi pola
itu di dalam putaran panjang tidak menumpuk memori arena
(sejak v0.37.0; sebelumnya tiap `&hasil_panggilan()` heap
bocor sampai proses selesai). Mengembalikan pinjaman
sementara, menyimpannya di wadhah/wangun/`wadah`, atau
menangkapnya di cekelan tetap ditolak Hansip seperti di
bawah.

## Yang ditolak Hansip

Hansip menolak, antara lain:

- dua pinjaman `&owah` ke tempat yang sama bersamaan,
- pinjaman `&owah` bertabrakan dengan pinjaman `&`,
- memakai/mengubah/memindahkan pemilik selama dipinjam
  `&owah`,
- memakai nilai sesudah dipindahkan ke pemilik lain,
- mengembalikan pinjaman ke variabel lokal.

Contoh yang ditolak:

```jowo
iki skor = 10
iki m = &owah skor
iki n = &owah skor
*m = 20
*n = 30
nulis skor
```

Periksa dengan `jowo hansip pinjam.jowo` (sesudah mengganti
isinya) — Hansip menolak karena `skor` dipinjam ubah dua kali
bersamaan, dan pesannya menyebut tempat, sebab, serta cara
memperbaikinya — sejak v0.19.2 frasanya `ora bisa nyilih
&owah 'skor' amarga lagi dienggo`. Perbaikannya: selesaikan satu pinjaman dulu
(pakai terakhir kali) sebelum membuat pinjaman ubah berikutnya.

## Lifetime bernama: menyebut hubungan pinjaman

Kadang fungsi menerima dua pinjaman dan mengembalikan salah
satunya. Supaya Hansip tahu hasil itu meminjam dari masukan,
hubungan itu ditulis dengan nama lifetime `'a` (sejak
v0.17.0):

```jowo
upomo pilih<'a>(a: &'a tulisan, b: &'a tulisan) -> &'a tulisan:
    mbalekake a

iki s = "halo"
iki t = "jowo"
nulis *pilih(&s, &t)
```

Bacaannya: `pilih` menerima dua pinjaman tulisan yang hidup
selama `'a`, dan hasilnya pinjaman yang hidup selama `'a`
juga — jadi hasil tidak boleh dipakai sesudah `s`/`t` selesai.
`wangun` juga boleh menyimpan pinjaman dengan lifetime:

```jowo
wangun Panyekel<'a>:
    isi: &'a tulisan
```

Kabar baiknya: pola lama tidak wajib menulis lifetime. Satu
parameter pinjaman yang dikembalikan dan cara `awake` tetap
jalan seperti contoh `sapa` di atas (elision). Lifetime hanya
ditulis bila hubungannya perlu disebut, misalnya dua masukan
pinjaman atau wangun berisi pinjaman. Pinjaman lokal yang
lolos keluar dari lingkupnya tetap ditolak Hansip.

Catatan backend: backend asli menolak sebagian bentuk
upomo/holder berlifetime bernama yang belum didukung
dengan pesan jelas,
sedangkan pinjaman elision lama, FnMut, drop, dan interior di
bawah jalan di backend asli. Contoh lengkapnya:
`uji/fixtures/contoh-lama/umum_watak/utama.jowo` dan
`uji/fixtures/contoh-lama/bebarengan/utama.jowo` dengan backend asli (async inti).

## Cekelan yang mengingat, drop, dan mutasi interior

Tiga kemampuan v0.17.0 yang berkaitan dengan memori, ringkas
saja di bab ini (rincinya di `SPESIFIKASI.md` §6a dan §9,
contoh lengkapnya di `uji/fixtures/contoh-lama/pinjam.jowo`):

**Cekelan FnMut.** Cekelan lama menangkap salinan dan
mutasinya tidak bertahan. Dengan tangkapan eksplisit
`nyekel(pindhah ...)` keadaannya bertahan antar panggilan:

```jowo
iki etung = 0
iki f = upomo nyekel(pindhah etung) () -> utuh:
    etung = etung + 1
    mbalekake etung
nulis f()
nulis f()
```

Keluaran `1` lalu `2`. Jinisingnya `upomo_owah() -> utuh`;
ada juga `upomo_siji(...)` yang hanya boleh dipanggil
sekali. Cekelan yang meminjam (`nyekel(&x)`) hanya boleh hidup
di lingkupnya, tidak boleh disimpan keluar.

**Drop `Pungkasan`.** `wangun` boleh punya hook penutup yang
jalan deterministik saat nilainya selesai atau saat
`pungkasi(x)` dipanggil:

```jowo
wangun Berkas:
    jeneng: tulisan

nglakoni Pungkasan kanggo Berkas:
    upomo pungkasan(&owah awake):
        nulis "tutup", awake.jeneng

iki a = Berkas { jeneng: "siji" }
pungkasi(a)
nulis "rampung"
```

Keluaran `tutup siji` lalu `rampung`. Nilai ber-`Pungkasan`
tidak bisa disalin diam-diam; `salinan()` untuknya ditolak.

Iterasi daftar biasa memakai snapshot, jadi daftarnya tetap
bisa dipakai sesudah `kanggo x ing d:`. Daftar ber-isi
`Pungkasan`/interior tidak bisa di-snapshot, jadi perulangan
itu **memindahkan** daftarnya dan memungkasi tiap elemen tepat
sekali; daftarnya tidak bisa dipakai lagi sesudahnya. Bila
masih dibutuhkan, iterasi dengan indeks
(`kanggo i ing 0 nganti dawa(d) - 1:`).

Penetapan tempat seperti `d[2] = ...` atau `s.perangan = ...`
mengevaluasi sisi kanan dulu. Sisi kanan yang mengubah wadah
tempat itu sendiri (`d[2] = rusak(&owah d)`) ditolak Hansip;
simpan hasilnya dulu dengan `iki`, baru tetapkan.

**Mutasi interior aman.** Bila nilai perlu diubah lewat
pinjaman biasa, pakai wadah interior, bukan mengakali Hansip:
`kothak<T>` untuk skalar, `owah_njero<T>` untuk nilai umum,
`kunci_waca<T>` untuk kunci baca-tulis, `tandha_atom` untuk
tanda atomik:

```jowo
iki k = gawe_kothak(1)
pasang_kothak(k, 41)
nulis waca_kothak(k) + 1
iki o = gawe_owah_njero(10)
nulis karo_owah_njero(o, upomo (r: &owah utuh) -> utuh:
    *r = *r + 5
    mbalekake *r
)
```

Keluaran `42` lalu `15`. Masuk lagi ke `owah_njero` yang
sedang dipinjam adalah galat jelas, bukan kerusakan diam-diam.
Sama untuk `bareng`: membaca, memasang, atau mengubah `bareng`
yang sama dari dalam upomo `owahi_bareng` adalah trap
jelas, bukan macet. `BisaSalin` adalah sifat pegangan:
`salinan()` pada `bareng<T>`/`pangirim<T>`/`panampa<T>` selalu
boleh berapa pun isinya karena hanya pegangannya yang
digandakan, sedangkan `kothak`/`owah_njero`/`kunci_waca`/
`tandha_atom` tetap tidak bisa disalin.

## Latihan kecil

1. Buat `iki rega = 5000`, pinjam dengan `&`, cetak isinya,
   lalu cetak `rega` lagi.
2. Buat fungsi `upomo tambah_siji(n: &owah utuh)` yang
   menambah isi pinjaman dengan 1 (`*n = *n + 1`), panggil
   dengan variabelmu, cetak hasilnya.
3. Sengaja buat dua `&owah` bersamaan seperti contoh penolakan
   di atas, baca pesan Hansipnya, lalu perbaiki.

## Kesalahan umum

- **Lupa `*`** — `nulis r` mencetak pinjamannya, bukan isinya;
  yang kamu mau hampir selalu `nulis *r`.
- **Mengubah lewat pinjaman biasa** — `*r = "Budi"` untuk
  `r = &jeneng` ditolak; mengubah butuh `&owah`.
- **Memakai pemilik saat dipinjam ubah** — selesaikan pinjaman
  ubahnya dulu (jangan dipakai lagi), baru pakai pemiliknya.
- **Mengira semua nilai harus dipinjam** — tidak. Untuk
  bilangan dan pemakaian biasa, salinan nilai sudah cukup dan
  contoh bab 01–06 berjalan tanpa pinjaman sama sekali.
  Pinjaman berguna saat fungsi cukup membaca/mengubah nilai
  milik pemanggil.

Batas jujur: pemeriksaan Hansip masih punya batas.
Async inti dan `dinamis` jalan di backend
asli; ulir sungguhan dihapus v0.34.0 (migrasi async inti).
Drop pada trap backend asli tidak menjalankan `Pungkasan`;
siklus
refcount tidak dijanjikan dibersihkan dan `ringkih<T>` belum
ada. Pesan Hansip sendiri selalu menyebut tempat, sebab, dan
cara memperbaiki.

## Selanjutnya

[08 — Modul, proyek, Hansip, dan galat](08-modul-proyek-hansip.md):
menyusun program banyak berkas dan alat bantunya.
