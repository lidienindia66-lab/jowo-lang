# 30 — Kata kunci Jowo: 57 kata aktif dan kontekstual

> Catatan versi: dokumen ini mengikuti Jowo v0.47.0. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


Bab ini menjelaskan semua kata khusus Jowo satu per satu:
arti singkatnya, contoh kecil, fungsi dan kegunaannya, serta
bedanya dengan kata yang mirip. Penjelasan memakai bahasa
Indonesia yang sederhana; kode dan keluarannya tetap bahasa
Jawa.

Jumlahnya 57 kata dalam tiga kelompok:

- **21 kata inti** — dipesan kompiler. Kata-kata ini tidak
  bisa dipakai sebagai nama variabel atau nama fungsi.
- **6 kata resmi tambahan** — sama resminya dengan kata inti,
  untuk kemampuan yang lebih khusus.
- **30 kata kontekstual** — hanya bermakna khusus pada posisi
  tertentu dalam kode. Di posisi lain, kata yang sama tetap
  boleh dipakai sebagai nama biasa. Misalnya variabel bernama
  `tetep` atau fungsi `publik()` tetap jalan, selama tidak
  berada di posisi yang membuat kata itu menjadi kata kunci.

Contoh lengkap tiap kata ada di folder `contoh/` dan bisa
dijalankan langsung, misalnya
`jowo contoh/01-inti/01-nulis-iki.jowo`. Tabel lengkapnya ada
di `contoh/README.md`.

## Kata inti (21)

### `nulis` — mencetak

Artinya: mencetak nilai ke layar, lalu pindah baris.

```jowo
nulis "Sugeng rawuh"
nulis "Umur:", 20
```

Fungsi dan kegunaan: menampilkan hasil program. Beberapa
nilai boleh ditulis sekaligus, dipisahkan koma.

Bedanya: `nulis` untuk layar biasa; `nulis_galat` untuk pesan
galat. `nulis` bukan kata untuk membuat variabel — itu tugas
`iki`.

### `iki` — membuat variabel

Artinya: "ini". `iki jeneng = "Arin"` dibaca: ini namanya
`jeneng`, isinya `"Arin"`.

```jowo
iki jeneng = "Arin"
iki umur = 20
umur = umur + 1
nulis jeneng, umur
```

Fungsi dan kegunaan: membuat variabel baru di dalam fungsi
atau blok. Isinya boleh diganti sesudahnya.

Bedanya dengan kata terkait:

- `iki` — variabel biasa di dalam fungsi/blok; hidup selama
  bloknya berjalan, isinya boleh berubah.
- `tetep` — nilai tetap yang dihitung saat kompile; tidak
  boleh diganti.
- `wadah` — variabel yang hidup selama program berjalan dan
  bisa dipakai dari banyak fungsi (lihat bagian `wadah`).

### `yen` — jika

Artinya: menjalankan bloknya hanya bila syaratnya benar.

```jowo
yen biji >= 70:
    nulis "Lulus"
```

Fungsi dan kegunaan: memilih jalan program berdasarkan
syarat.

Bedanya: `yen` memeriksa syarat; pasangannya `liyane` adalah
jalan lainnya bila syarat tidak terpenuhi.

### `liyane` — jalan lainnya

Artinya: blok yang jalan bila syarat `yen` di atasnya tidak
terpenuhi.

```jowo
yen biji >= 70:
    nulis "Lulus"
liyane:
    nulis "Durung lulus"
```

Fungsi dan kegunaan: memberi jalan cadangan yang jelas,
supaya program tidak diam saja saat syarat gagal.

Bedanya: `liyane` tidak memeriksa syarat baru; untuk syarat
bertingkat, taruh `yen` lain di dalam blok `liyane`.

### `nalika` — selama

Artinya: mengulang bloknya selama syaratnya masih benar.

```jowo
iki mundur = 3
nalika mundur > 0:
    nulis "Mundur:", mundur
    mundur = mundur - 1
```

Fungsi dan kegunaan: perulangan yang jumlah putarannya belum
diketahui di awal. Isi blok harus mengubah syaratnya, kalau
tidak perulangan tidak berhenti.

Bedanya: `kanggo` mengulang rentang atau isi daftar yang
sudah jelas; `nalika` mengulang berdasarkan syarat.

### `kanggo` — untuk setiap

Artinya: mengulang untuk tiap nilai dalam rentang atau
daftar.

```jowo
kanggo i ing 1 nganti 3:
    nulis "Etungan:", i
```

Fungsi dan kegunaan: perulangan yang rapi tanpa mengurus
penambah dan syarat berhenti sendiri.

Bedanya: `kanggo` selalu punya nilai yang diulang (`i` di
atas); `nalika` hanya punya syarat. `kanggo` juga dipakai di
`nglakoni Ringkes kanggo Siswa` dengan arti "untuk tipe
Siswa" — posisi berbeda, arti mengikuti posisinya.

### `ing` — di dalam

Artinya: penanda tempat nilai yang diulang `kanggo`.

```jowo
kanggo jeneng ing ["Arin", "Budi"]:
    nulis jeneng
```

Fungsi dan kegunaan: memisahkan nama variabel perulangan
dari rentang atau daftarnya, supaya terbaca seperti kalimat:
"untuk jeneng di dalam daftar ini".

Bedanya: `ing` tidak berdiri sendiri; ia selalu berpasangan
dengan `kanggo` dan, untuk rentang, dengan `nganti`.

### `nganti` — sampai

Artinya: batas akhir rentang `kanggo`. Batas akhirnya ikut
diulang.

```jowo
kanggo i ing 1 nganti 3:
    nulis i
```

Keluarannya `1`, `2`, `3` — angka 3 ikut, bukan berhenti
sebelumnya.

Fungsi dan kegunaan: menyatakan rentang bilangan yang
inklusif dengan jelas.

Bedanya: tanpa `nganti`, `kanggo x ing daftar` mengulang isi
daftar; dengan `nganti`, yang diulang adalah rentang angka.

### `fungsi` — fungsi

Artinya: membuat fungsi, yaitu pekerjaan bernama yang bisa
dipanggil berulang kali.

```jowo
fungsi tambah(a: utuh, b: utuh) -> utuh:
    mbalekake a + b

nulis tambah(20, 22)
```

Fungsi dan kegunaan: memecah program jadi bagian kecil yang
jelas. Parameter dan tipe hasilnya ditulis terang, jadi
Hansip bisa memeriksa pemanggilnya.

Bedanya: `fungsi` membuat fungsi biasa; `bebarengan fungsi`
membuat fungsi yang pekerjaannya bisa ditunggu dengan
`ngenteni`. Di dalam `watak`, `fungsi` menyatakan cara yang
wajib disediakan pelaksananya.

Perlu diketahui: sebelum v0.47.0 kata ini ditulis `upomo`.
Kode lama ditolak dengan pesan migrasi, dan `jowo migrasi`
memperbaruinya menjadi `fungsi`.

### `mbalekake` — mengembalikan nilai

Artinya: mengembalikan nilai dari fungsi kepada pemanggilnya,
sekaligus mengakhiri fungsi itu.

```jowo
fungsi sapa(jeneng: tulisan) -> tulisan:
    mbalekake "Sugeng rawuh, " + jeneng
```

Fungsi dan kegunaan: memberi hasil fungsi. Fungsi bertipe
`kosong` tidak perlu `mbalekake` nilai.

Bedanya: `mbalekake` keluar dari fungsi; `mandheg` hanya
keluar dari perulangan. `ngasilake` memberi nilai bertahap
tanpa mengakhiri fungsinya.

### `bener` — benar

Artinya: nilai benar untuk tipe `bolean`.

```jowo
iki lulus = bener
yen lulus:
    nulis "Lulus"
```

Fungsi dan kegunaan: menyatakan syarat terpenuhi, misalnya
hasil perbandingan atau tanda keadaan.

Bedanya: pasangan `bener` adalah `salah`. Keduanya nilai,
bukan perintah.

### `salah` — salah/tidak benar

Artinya: nilai tidak benar untuk tipe `bolean`.

```jowo
iki turu = salah
yen ora turu:
    nulis "Siap sinau"
```

Fungsi dan kegunaan: menyatakan syarat tidak terpenuhi.

Bedanya: `salah` adalah nilai; `ora` adalah kata untuk
membalik nilai. `ora salah` hasilnya `bener`.

### `lan` — dan

Artinya: kedua syarat harus benar.

```jowo
yen biji >= 70 lan lulus:
    nulis "Lulus kanthi becik"
```

Fungsi dan kegunaan: menggabungkan syarat yang semuanya
wajib terpenuhi.

Bedanya: `utawa` cukup salah satu yang benar; `lan`
menuntut semuanya.

### `utawa` — atau

Artinya: cukup salah satu syarat yang benar.

```jowo
yen turu utawa ora lulus:
    nulis "Durung siap"
```

Fungsi dan kegunaan: memberi beberapa jalan menuju keputusan
yang sama.

Bedanya: bila semua syarat wajib, pakai `lan`, bukan
`utawa`.

### `ora` — tidak/bukan

Artinya: membalik nilai benar-salah.

```jowo
yen ora lulus:
    nulis "Sinau maneh"
```

Fungsi dan kegunaan: memeriksa keadaan sebaliknya tanpa
menulis perbandingan terbalik yang membingungkan.

Bedanya: `ora` bekerja pada nilai `bolean`; untuk angka,
pakai perbandingan seperti `!=` atau `<`.

### `wangun` — bentuk data

Artinya: mengelompokkan beberapa perangan (bagian) menjadi
satu tipe buatan sendiri.

```jowo
wangun Siswa:
    jeneng: tulisan
    biji: utuh

iki siswa = Siswa { jeneng: "Arin", biji: 90 }
nulis siswa.jeneng, siswa.biji
```

Fungsi dan kegunaan: mewakili benda nyata dalam program —
siswa, barang, pesanan — dengan perangan yang namanya jelas
dan tipenya diperiksa Hansip.

Bedanya: `wangun` isinya semua perangan sekaligus;
`pamilih` isinya salah satu dari beberapa pilihan. Untuk
data yang dipakai bersama banyak pemakai, bungkus dengan
pengaman pada `wadah umom`, jangan mengubah `wangun` biasa
dari mana-mana.

### `pamilih` — salah satu pilihan

Artinya: tipe yang nilainya salah satu dari pilihan bernama.

```jowo
pamilih Kahanan:
    Siap
    Gagal(tulisan)
    Etungan(utuh)
```

Fungsi dan kegunaan: mewakili keadaan yang saling meniadakan
— siap, gagal dengan sebab, atau selesai dengan angka —
tanpa tanda-tanda terpisah yang bisa bertentangan.

Bedanya: `wangun` memegang semua perangan; `pamilih`
memegang tepat satu pilihan. Membuka isinya memakai
`cocogake`.

### `cocogake` — mencocokkan pilihan

Artinya: membuka nilai `pamilih` dan menjalankan cabang yang
cocok. Semua pilihan wajib ditangani.

```jowo
cocogake kahanan:
    Siap: nulis "Siap"
    Gagal(sebab): nulis "Gagal:", sebab
    Etungan(n): nulis "Biji pungkasan:", n
```

Fungsi dan kegunaan: menangani tiap keadaan secara terang.
Bila ada pilihan baru yang belum ditangani, Hansip
mengingatkan, jadi tidak ada keadaan yang terlupa diam-diam.

Bedanya: `yen` memeriksa syarat bebas; `cocogake` memeriksa
pilihan dari satu tipe dan menuntut kelengkapan. Ejaan yang
diterima kompiler adalah `cocogake`.

### `owah` — boleh diubah

Artinya: penanda bahwa pinjaman boleh mengubah isinya,
ditulis `&owah`.

```jowo
fungsi nambah_siji(x: &owah utuh):
    *x = *x + 1

iki cacah = 41
nambah_siji(cacah)
nulis cacah
```

Fungsi dan kegunaan: fungsi bisa mengubah variabel
pemanggilnya, dan perubahan itu terlihat sesudah fungsi
selesai. Hansip menjaga supaya pinjaman ubah tidak bertabrakan
dengan pinjaman lain.

Bedanya: `&` saja berarti pinjaman baca; `&owah` berarti
pinjaman ubah. Variabel `iki` biasa sudah boleh diganti
isinya tanpa `owah` — `owah` khusus untuk pinjaman.

### `nganggo` — memakai modul

Artinya: memuat modul dari berkas lain atau modul bawaan.

```jowo
nganggo "alat.jowo" dadi alat

nulis alat.tikel(21)
```

Fungsi dan kegunaan: membagi program ke banyak berkas dan
memakai pustaka, misalnya `nganggo web` atau `nganggo data`.

Bedanya: `nganggo` memuat dari luar; `modul` membuat modul
sebaris di berkas yang sama. `nganggo paket.itungan` memuat
paket dependensi, `nganggo dhewe.alat` memuat modul paket
sendiri.

### `dadi` — sebagai alias

Artinya: memberi nama panggilan untuk modul yang dimuat.

```jowo
nganggo "alat.jowo" dadi alat
```

Fungsi dan kegunaan: nama modul jadi pendek dan jelas saat
dipanggil, misalnya `alat.tikel(21)`.

Bedanya: `dadi` hanya memberi alias; yang memuat modulnya
tetap `nganggo`.

## Kata resmi tambahan (6)

### `watak` — janji kemampuan

Artinya: daftar cara (fungsi) yang dijanjikan dimiliki suatu
tipe.

```jowo
watak Ringkes:
    fungsi ringkesan(awake) -> tulisan
```

Fungsi dan kegunaan: banyak tipe berbeda bisa dipakai dengan
cara yang sama, selama semuanya memenuhi janji `watak` itu.

Bedanya: `watak` hanya janji, tanpa perangan data;
`abstrak wangun` punya perangan dan cara warisan. Janji
`watak` dipenuhi dengan `nglakoni`.

### `nglakoni` — memenuhi janji

Artinya: melaksanakan `watak` untuk satu tipe, atau
menambah cara pada tipe itu sendiri.

```jowo
nglakoni Ringkes kanggo Siswa:
    fungsi ringkesan(awake) -> tulisan:
        mbalekake rakit_tulisan("{} bijine {}", awake.jeneng, awake.biji)
```

Fungsi dan kegunaan: isi cara ditulis di sini, terpisah dari
bentuk datanya, jadi `wangun` tetap ringkas.

Bedanya: `nglakoni Ringkes kanggo Siswa` memenuhi janji;
`nglakoni Siswa` saja menambah cara milik tipe itu sendiri.

### `awake` — dirinya sendiri

Artinya: nilai penerima cara itu sendiri.

```jowo
nglakoni Siswa:
    fungsi nambah_biji(&owah awake, n: utuh):
        awake.biji = awake.biji + n
```

Fungsi dan kegunaan: di dalam cara, `awake.jeneng` berarti
perangan milik nilai yang sedang menerima panggilan,
misalnya `siswa.nambah_biji(2)`.

Bedanya: `awake` adalah nilainya; `Awake` (huruf besar)
adalah tipenya. `&owah awake` berarti cara itu boleh
mengubah penerimanya.

### `Awake` — tipe dirinya sendiri

Artinya: tipe penerima itu sendiri, tanpa menyebut nama tipe
konkretnya.

```jowo
watak Salinane:
    fungsi salinane(awake) -> Awake
```

Fungsi dan kegunaan: janji seperti "mengembalikan nilai baru
yang tipenya sama dengan saya" bisa ditulis sekali untuk
semua pelaksana.

Bedanya: `awake` kecil untuk nilai, `Awake` besar untuk
tipe.

### `kosong` — tanpa nilai hasil

Artinya: tipe untuk fungsi yang tidak mengembalikan nilai
berguna.

```jowo
fungsi sapa(jeneng: tulisan) -> kosong:
    nulis "Sugeng rawuh,", jeneng
```

Fungsi dan kegunaan: menyatakan terang-terangan bahwa fungsi
hanya bekerja, misalnya mencetak, tanpa hasil yang perlu
disimpan.

Bedanya: fungsi bertipe hasil lain wajib `mbalekake` nilai
tipe itu; fungsi `kosong` tidak.

### `wadah` — variabel selama program berjalan

Artinya: wadah bersama tingkat program/modul. Nilainya hidup
selama program berjalan dan bisa dibaca serta diubah dari
dalam fungsi tanpa dikirim sebagai parameter.

```jowo
wadah cacah: utuh = 40

fungsi nambah():
    cacah = cacah + 1

nambah()
nambah()
nulis "Cacah wadah:", cacah
```

Fungsi dan kegunaan: menyimpan keadaan yang memang milik
program atau modul, misalnya cache hasil hitungan atau cacah
lokal proses. `wadah` selalu privat modulnya: modul lain
tidak bisa mengaksesnya lewat alias, dan nama yang sama di
dua modul tidak bertabrakan.

Bedanya dengan kata terkait:

- `iki` — variabel di dalam fungsi/blok; selesai bloknya,
  selesai pula variabelnya.
- `tetep` — nilai tetap sejak kompile; tidak bisa diubah
  sama sekali.
- `wadah` — bisa diubah, hidup selama program berjalan,
  tetapi tiap proses atau worker punya salinannya sendiri.
  Perubahan di satu worker tidak terlihat worker lain.
- `wadah umom` — data bersama satu proses yang wajib memakai
  pengaman, dijelaskan sesudah bagian ini.

Pakai `wadah` seperlunya saja. Data yang hanya dipakai satu
fungsi lebih jelas sebagai `iki` atau parameter.

#### Pengubah `umom`: `wadah umom` — data bersama berpengaman

`umom` adalah pengubah pendamping `wadah`, bukan kata
ke-58. Bentuknya:

```jowo
wadah umom cacah: atom_utuh = gawe_atom(0)

fungsi nambah():
    tambah_atom(cacah, 1)

nambah()
nulis "Cacah umom:", waca_atom(cacah)
```

Artinya: data ini dipakai bersama oleh semua pemakai di
proses yang sama, jadi isinya wajib memakai pengaman supaya
perubahan dari banyak pemakai tidak saling menimpa atau
membaca nilai setengah jadi. Hansip menolak `wadah umom`
bertipe biasa seperti `utuh`, `tulisan`, atau `dhaptar`
tanpa pengaman.

Pengaman yang diterima:

- `atom_utuh` — bilangan bulat bersama; dibuat dengan
  `gawe_atom(nilai)`, dibaca `waca_atom`, diubah
  `tambah_atom` dan kawan-kawannya. Cocok untuk cacah.
- `tandha_atom` — tanda benar/salah bersama.
- `kancing<T>` — kunci untuk data umum `T`: satu pemakai
  masuk pada satu waktu, pemakai lain menunggu giliran.
  Cocok untuk daftar atau peta bersama.
- `kancing_waca<T>` — kunci baca-tulis: banyak pembaca boleh
  bersamaan, penulis masuk sendirian. Cocok bila data jauh
  lebih sering dibaca daripada diubah.
- `sapisan<T>` — nilai yang dibuat tepat satu kali, lalu
  dibaca bersama sesudahnya. Cocok untuk pengaturan atau
  sambungan yang disiapkan sekali di awal.
- `kancing_async<T>` — kunci untuk data bersama yang
  pemegangnya boleh menunggu pekerjaan async; pemakai lain
  menunggu giliran tanpa memblokir pekerja async lain.
  Cocok bila isi kunci perlu diambil lewat `ngenteni`.

Bentuk deklarasinya selalu sama:
`wadah umom jeneng: <pengaman> = <nilai awal pengaman itu>`.

Bedanya: `wadah` biasa adalah salinan/cache per proses atau
worker — cepat dan sederhana, tetapi tidak bersama.
`wadah umom` benar-benar bersama dalam satu proses dan
karena itu wajib berpengaman. Untuk data bersama antar
proses atau antar mesin, pakai penyimpanan bersama seperti
database, bukan `wadah umom`.

Migrasi: kata lama untuk `wadah` adalah `jembar`. Sejak
v0.42.0 bentuk aktifnya `wadah` dan `wadah umom`; `jembar`
hanya muncul di catatan riwayat versi lama. Kata `jembar`
sebagai nama lebar gambar/jendela, misalnya `media.jembar`,
adalah nama API biasa dan tidak berubah.

## Kata kontekstual (30)

Kata-kata di bagian ini hanya bermakna khusus pada posisinya.
Di posisi lain nama yang sama tetap boleh dipakai.

### `bebarengan` — pekerjaan yang bisa ditunggu

Artinya: penanda fungsi async, yaitu pekerjaan yang bisa
berjalan bergantian dengan pekerjaan lain dalam satu proses.

```jowo
bebarengan fungsi etung(suwene: utuh, nilai: utuh) -> utuh:
    ngenteni turu_milidhetik(suwene)
    mbalekake nilai
```

Fungsi dan kegunaan: menunggu jaringan, berkas, atau waktu
tanpa menghentikan pekerjaan lain. Memanggil fungsi
`bebarengan` memberi pekerjaan yang belum berjalan; hasilnya
diambil dengan `ngenteni`.

Bedanya: `fungsi` biasa berjalan sampai selesai saat
dipanggil; `bebarengan fungsi` berjalan saat ditunggu atau
dimulai sebagai tugas.

### `ngenteni` — menunggu hasil

Artinya: menunggu pekerjaan `bebarengan` selesai dan
mengambil hasilnya.

```jowo
iki total = ngenteni etung(10, 42)
```

Fungsi dan kegunaan: titik tunggu yang jelas di dalam fungsi
`bebarengan`; selama menunggu, pekerjaan lain boleh maju.

Bedanya: `ngenteni` hanya sah di dalam `bebarengan fungsi`.
Menunggu dari program biasa memakai pembantu seperti
`lakokake_bebarengan(...)`.

### `njero` — fungsi pustaka tepercaya

Artinya: menyatakan fungsi dari pustaka C yang dipercaya
kompiler, misalnya pustaka sistem.

```jowo
njero "libc.so.6":
    fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"
```

Fungsi dan kegunaan: memakai kemampuan pustaka sistem yang
sudah ada. Tanda tangannya harus cocok dengan pustaka
aslinya, karena kompiler percaya pada pernyataan ini.

Bedanya: `njaba` adalah pasangan untuk pustaka pengguna yang
tidak dipercaya begitu saja — memanggilnya wajib di dalam
`bebaya`, kecuali ditandai `aman`.

### `turunan` — kemampuan buatan kompiler

Artinya: meminta kompiler membuatkan kemampuan baku dari isi
`wangun`.

```jowo
wangun Wadhah turunan BisaPadha, BisaUrut, BisaKaton:
    isi: utuh
```

Fungsi dan kegunaan: `BisaPadha` memberi perbandingan `==`,
`BisaUrut` memberi urutan `<` dan `>`, `BisaKaton` membuat
nilainya bisa dicetak — tanpa menulis caranya sendiri.

Bedanya: `turunan` meminta kemampuan dibuatkan; `nglakoni`
menulis sendiri isi caranya.

### `jinising` — tipe terkait

Artinya: tipe yang dipilih tiap pelaksana `watak`.

```jowo
watak Sumber:
    jinising Asil: BisaKaton
    fungsi jupuk(awake) -> Awake.Asil

nglakoni Sumber kanggo Etungan:
    jinising Asil = utuh
```

Fungsi dan kegunaan: satu janji bisa menghasilkan tipe
berbeda untuk pelaksana berbeda, tetap diperiksa Hansip.

Bedanya: parameter tipe biasa dipilih pemanggil; `jinising`
dipilih pelaksananya. `jinising` juga dipakai menyebut tipe
pada beberapa posisi lain, mengikuti konteksnya.

### `nyekel` — tangkapan yang jelas

Artinya: menyatakan dengan terang apa yang ditangkap
cekelan (fungsi kecil) dari lingkungannya.

```jowo
iki total = 40
iki tambah = fungsi nyekel(&owah total) (x: utuh) -> utuh:
    *total = *total + x
    mbalekake *total
```

Fungsi dan kegunaan: pinjaman cekelan terlihat jelas,
sehingga Hansip bisa memeriksa cekelan tidak lolos keluar
dari lingkup variabel yang dipinjamnya.

Bedanya: tanpa `nyekel`, tangkapan mengikuti aturan biasa;
dengan `nyekel`, maksudnya dinyatakan sendiri oleh penulis.

### `pindhah` — memindahkan isi perangan

Artinya: memindahkan isi satu perangan keluar secara jelas.

```jowo
iki jeneng = pindhah(u.jeneng)
nulis jeneng, u.umur
u.jeneng = "Dien"
```

Fungsi dan kegunaan: mengambil isi perangan tanpa menyalin
seluruh nilai. Perangan lain tetap hidup, tetapi perangan
yang dipindah harus diisi lagi sebelum dibaca kembali.

Bedanya: menyalin biasa menggandakan nilai; `pindhah`
mengosongkan tempat asalnya sampai diisi lagi.

### `dinamis` — nilai dari tipe berbeda, janji sama

Artinya: menyimpan nilai dari tipe berbeda-beda dalam satu
tempat, selama semuanya melaksanakan `watak` yang sama.

```jowo
iki d: dhaptar<dinamis<Ringkes>> = [dinamis<Ringkes>(Cacah { n: 1 }), dinamis<Ringkes>(Pesen { s: "sugeng" })]
```

Fungsi dan kegunaan: daftar campuran yang tetap aman
tipenya, misalnya daftar komponen yang semuanya bisa
meringkas dirinya.

Bedanya: tipe umum biasa dipilih satu untuk semua isi;
`dinamis<...>` membiarkan tiap isi membawa tipe konkretnya
sendiri. Bentuk `dinamis<...>(nilai)` wajib ditulis jelas.

### `simbol` — nama asli di pustaka C

Artinya: nama asli fungsi di pustaka C, bila nama Jowo-nya
berbeda.

```jowo
njero "libc.so.6":
    fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"
```

Fungsi dan kegunaan: nama di kiri bebas dipilih supaya jelas
di kode Jowo; `simbol` menunjuk nama sebenarnya yang dicari
di pustaka.

Bedanya: `simbol` hanya muncul di pernyataan `njero` atau
`njaba`, bukan di fungsi Jowo biasa.

### `variadic` — argumen sisa pustaka C

Artinya: parameter terakhir boleh menerima argumen sisa
sesudah parameter tetap.

```jowo
njero "libglib-2.0.so.0":
    fungsi g_variant_new_c(format: &tulisan, sisa: variadic) -> penunjuk simbol "g_variant_new"
```

Fungsi dan kegunaan: memanggil fungsi pustaka C yang memang
berbentuk argumen sisa. Di Jowo bentuk ini hanya diterima
untuk simbol berawalan `g_`/`gtk_`/`gdk_`/`glib_`, supaya
fungsi C lain tetap diperiksa satu per satu.

Bedanya: fungsi Jowo biasa jumlah parameternya tetap;
`variadic` khusus pernyataan pustaka C.

### `selawase` — hidup selamanya

Artinya: pinjaman yang hidup selamanya, ditulis
`&'selawase`.

```jowo
fungsi ajeg(x: &'selawase tulisan) -> &'selawase tulisan:
    mbalekake x
```

Fungsi dan kegunaan: menyatakan nilai yang tidak akan hilang
selama program berjalan, misalnya tulisan literal, sehingga
boleh dikembalikan apa adanya.

Bedanya: pinjaman biasa terikat lingkup pemiliknya;
`'selawase` tidak terikat lingkup mana pun.

### `mandheg` — berhenti dari perulangan

Artinya: keluar dari perulangan sekarang juga.

```jowo
nalika i < 10:
    i = i + 1
    yen i == 3:
        mandheg
```

Fungsi dan kegunaan: berhenti begitu yang dicari ketemu,
tanpa menunggu syarat perulangan habis. Tanpa label,
`mandheg` menghentikan perulangan terdalam; `mandheg label`
menghentikan perulangan berlabel `tandha` itu.

Bedanya: `terusake` lanjut ke putaran berikutnya;
`mandheg` selesai sama sekali. Di luar perulangan,
`mandheg` ditolak Hansip.

### `terusake` — lanjut putaran berikutnya

Artinya: melewati sisa putaran ini dan langsung masuk
putaran berikutnya.

```jowo
kanggo x ing 1 nganti 6:
    yen x % 2 == 1:
        terusake
    nulis "diproses:", x
```

Fungsi dan kegunaan: melewati nilai yang tidak perlu
diproses, tanpa membungkus sisa badan perulangan dalam
`yen` besar. Pada `kanggo` rentang, indeks tetap naik,
jadi tidak macet.

Bedanya: `mandheg` berhenti total; `terusake` hanya
melewati satu putaran.

### `tetep` — nilai tetap sejak kompile

Artinya: konstanta yang dihitung kompiler dari ekspresi
tetap yang aman.

```jowo
tetep WATES: utuh = 40 + 2
tetep SALAM = "Sugeng rawuh"
```

Fungsi dan kegunaan: batas, nama tetap, dan nilai baku yang
tidak boleh berubah selama program berjalan. Tidak bisa
ditugasi ulang dan tidak bisa dipinjam `&owah`.

Bedanya: `iki` bisa diganti dan hidup di bloknya; `wadah`
bisa diganti dan hidup selama program; `tetep` tidak bisa
diganti sama sekali.

### `publik` — boleh dipakai dari luar

Artinya: anggota modul atau paket yang boleh diakses dari
luar. Tanpa `publik`, anggota bersifat privat.

```jowo
modul itungan:
    publik fungsi tambah_loro(n: utuh) -> utuh:
        mbalekake 42
```

Fungsi dan kegunaan: membuka hanya bagian yang memang untuk
pemakai, menyembunyikan rincian dalam.

Bedanya: `publik` mengatur akses antar modul/paket, bukan
umur nilai. `wadah` selalu privat modulnya dan tidak bisa
dibuat `publik`.

### `modul` — ruang nama sebaris

Artinya: mengelompokkan nama dalam ruangnya sendiri di
berkas yang sama, boleh bersarang.

```jowo
modul toko:
    publik tetep PAJAK: utuh = 10
    publik modul rega:
        publik fungsi karo_pajak(n: utuh) -> utuh:
            mbalekake n + n * PAJAK / 100
```

Fungsi dan kegunaan: nama tidak bertabrakan dan bagian
program terpisah rapi tanpa berkas baru. Anggota `publik`
diakses dengan `nama.anggota`.

Bedanya: `nganggo` memuat modul dari berkas/pustaka lain;
`modul` membuat modul di tempat.

### `makro` — pembangkit kode

Artinya: pola yang membangkitkan kode dari parameter nama
dan ekspresi.

```jowo
makro gawe_salam(jeneng: nama, teks: ekspresi):
    fungsi jeneng() -> tulisan:
        iki asil = teks
        mbalekake asil

gawe_salam!(salam_arin, "Halo, Arin")
```

Fungsi dan kegunaan: membuat pola berulang, misalnya banyak
fungsi sejenis, tanpa menyalin tempel. Ini bukan tempel teks
bebas: nama lokal templat tidak menabrak nama lokal
pemanggil.

Bedanya: `fungsi` bekerja pada nilai saat program berjalan;
`makro` membangkitkan kode saat kompile, dipanggil dengan
tanda `!`.

### `bebaya` — blok berisiko terbatas

Artinya: blok tempat pekerjaan tingkat rendah yang berisiko
diizinkan secara terang.

```jowo
bebaya:
    iki nilai = Nilai { angka: 42 }
    nulis nilai.angka
```

Fungsi dan kegunaan: memanggil `njaba` non-`aman`, membaca
`gabungan`, dan pekerjaan penunjuk mentah hanya boleh di
sini, supaya bagian berisiko mudah ditemukan dan diperiksa.
Hansip tetap memeriksa tipe dan pinjaman di dalam blok ini.

Bedanya: pasangan `bebaya` adalah `aman` — janji bahwa
fungsi terbukti tidak memakai pekerjaan berisiko itu.

### `njaba` — fungsi pustaka pengguna

Artinya: menyatakan fungsi dari pustaka C milik pengguna.

```jowo
njaba "libc.so.6":
    fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"

bebaya:
    nulis strlen_c("halo Jowo")
```

Fungsi dan kegunaan: memakai pustaka C sendiri. Karena
tanda tangannya tanggung jawab penulis, memanggilnya wajib
di dalam `bebaya`, kecuali dinyatakan `aman`.

Bedanya: `njero` untuk pustaka tepercaya yang boleh
dipanggil biasa; `njaba` untuk pustaka pengguna yang harus
diperiksa penulisnya.

### `ngasilake` — menghasilkan bertahap

Artinya: generator yang menghasilkan nilai satu per satu;
keadaan lokalnya bertahan antarhasil.

```jowo
fungsi angka(wates: utuh) -> ngasilake<utuh>:
    iki i = 1
    nalika i <= wates:
        ngasilake i
        i = i + 1

kanggo x ing angka(3):
    nulis "angka:", x
```

Fungsi dan kegunaan: urutan nilai yang dibuat seperlunya,
tanpa membangun daftar lengkap lebih dulu.

Bedanya: `mbalekake` memberi satu hasil lalu selesai;
`ngasilake` memberi hasil berkali-kali dan lanjut dari
tempat terakhir.

### `coba` — mencoba, tangani gagalnya

Artinya: blok percobaan; operator `?` di dalamnya
meneruskan kegagalan ke `yen kliru`.

```jowo
coba:
    iki asil = para(20, 4)?
    nulis "asil para:", asil
yen kliru e:
    nulis "Kliru:", e
```

Fungsi dan kegunaan: menangani kegagalan `asil` di tempat,
tanpa keluar dari fungsi. Kesalahan pemrograman yang
berhenti mendadak tidak ditangkap blok ini.

Bedanya: `?` di luar `coba` meneruskan kegagalan keluar
fungsi; di dalam `coba`, kegagalan ditangani `yen kliru`.

### `gabungan` — satu tempat, beberapa tafsir

Artinya: tipe tingkat rendah yang semua perangan skalarnya
berbagi satu tempat muatan yang sama.

```jowo
gabungan Nilai:
    angka: utuh
    cilik: utuh32
    pecahan: pecahan
```

Fungsi dan kegunaan: membaca bit yang sama sebagai tipe
berbeda untuk keperluan tingkat rendah. Membuat dan membaca
perangannya hanya boleh di dalam `bebaya`.

Bedanya: untuk data biasa pakai `pamilih`, yang aman dan
jelas pilihannya; `gabungan` hanya bila memang perlu
menafsir ulang bit.

### `paket` — dependensi proyek lain

Artinya: menunjuk paket dependensi yang dinyatakan di
`jowo.proyek`.

```jowo
nganggo paket.itungan

nulis itungan.tambah(2, 3)
```

Fungsi dan kegunaan: memakai kode proyek lain jalur lokal
dengan syarat versi, tanpa menyalin berkasnya. Anggota
dependensi privat kecuali yang ditandai `publik`.

Bedanya: `paket.x` adalah dependensi luar; `dhewe.x` adalah
modul paket sendiri.

### `gawan` — nilai bawaan

Artinya: nilai bawaan parameter atau perangan, boleh
dihilangkan saat pemanggilan atau pembuatan.

```jowo
fungsi salam(jeneng: tulisan gawan "kanca") -> tulisan:
    mbalekake "Halo, " + jeneng

nulis salam()
nulis salam("Budi")
```

Fungsi dan kegunaan: pemanggilan sederhana tetap pendek,
tetapi nilai lain tetap bisa diberikan. Nilai bawaan
dihitung di titik pemanggilan setiap kali dan tipenya
diperiksa.

Bedanya: `gawan` adalah nilai cadangan bila tidak diisi;
`tetep` adalah nilai yang tidak boleh berubah.

### `ngendi` — batas tipe di belakang

Artinya: menyatakan batas kemampuan tipe umum sesudah tanda
tangan fungsi.

```jowo
fungsi paling_gedhe<T>(a: T, b: T) -> T ngendi T: BisaUrut:
    yen a > b:
        mbalekake a
    mbalekake b
```

Fungsi dan kegunaan: fungsi umum hanya menerima tipe yang
memenuhi kemampuan yang dibutuhkan; Hansip menolak tipe
yang tidak memenuhinya.

Bedanya: batas sebaris `<T: BisaUrut>` artinya sama;
`ngendi` membuat tanda tangan panjang lebih mudah dibaca.

### `dhewe` — paket sendiri

Artinya: akar paket sendiri.

```jowo
nganggo dhewe.alat

nulis alat.salam()
```

Fungsi dan kegunaan: menunjuk modul di paket yang sama
dengan jelas, termasuk anggota privat paket yang sama.

Bedanya: `dhewe.alat` milik sendiri; `paket.itungan` milik
dependensi luar.

### `tandha` — label perulangan

Artinya: memberi nama pada perulangan, supaya `mandheg` dan
`terusake` bisa menunjuk perulangan itu.

```jowo
tandha njaba:
    kanggo i ing 1 nganti 3:
        kanggo j ing 1 nganti 3:
            yen i == 2 lan j == 2:
                mandheg njaba
```

Fungsi dan kegunaan: keluar dari perulangan luar sekaligus,
tanpa tanda bantu yang membingungkan.

Bedanya: tanpa label, `mandheg`/`terusake` hanya berlaku
untuk perulangan terdalam.

### `abstrak` — bentuk dasar belum lengkap

Artinya: bentuk dasar yang punya perangan dan cara; cara
tanpa isi wajib dilengkapi turunannya.

```jowo
abstrak wangun Kewan:
    publik jeneng: tulisan
    fungsi swara(awake) -> tulisan
```

Fungsi dan kegunaan: keluarga tipe yang berbagi perangan dan
cara bersama, dengan bagian yang berbeda diisi tiap
turunan. Bentuk `abstrak` tidak bisa dibuat langsung.

Bedanya: `watak` adalah janji kemampuan tanpa perangan
warisan; `abstrak wangun` mewariskan perangan dan cara.
Turunannya dinyatakan dengan `warisan`.

### `warisan` — mewarisi bentuk dasar

Artinya: turunan mewarisi perangan dan cara konkret
induknya.

```jowo
wangun Kucing warisan Kewan:
    swara_kucing: tulisan
```

Fungsi dan kegunaan: memakai ulang bagian bersama induk dan
menambah bagian khas turunan. Menimpa cara konkret induk
wajib memakai penanda `warisan fungsi`, supaya tidak ada
penimpaan diam-diam. Satu induk saja.

Bedanya: `nglakoni` memenuhi janji `watak`; `warisan`
mewarisi bentuk dasar `abstrak`. Untuk kemampuan dari banyak
sumber, pakai `watak`.

### `aman` — terbukti aman

Artinya: penanda fungsi yang dibuktikan Hansip tidak memakai
pekerjaan berisiko.

```jowo
aman fungsi mutlak(n: utuh32) -> utuh32:
    mbalekake abs_c(n)
```

Fungsi dan kegunaan: pemanggil boleh memakai fungsi itu
tanpa masuk `bebaya`, karena keamanannya sudah dibuktikan.
Pada pernyataan `njaba`, `aman` adalah janji penulis atas
tanda tangan pustaka C-nya.

Bedanya: `bebaya` adalah tempat risiko diizinkan; `aman`
adalah bukti bahwa risiko itu tidak ada di fungsi ini.

## Ringkasan memilih kata yang mirip

| Kebutuhan | Pakai |
|---|---|
| Variabel biasa di dalam fungsi | `iki` |
| Nilai tetap sejak kompile | `tetep` |
| Keadaan program/modul, salinan per proses/worker | `wadah` |
| Data bersama satu proses | `wadah umom` + pengaman |
| Berhenti dari perulangan | `mandheg` |
| Melewati satu putaran | `terusake` |
| Semua perangan sekaligus | `wangun` |
| Tepat satu pilihan | `pamilih` + `cocogake` |
| Janji kemampuan | `watak` + `nglakoni` |
| Bentuk dasar berperangan | `abstrak` + `warisan` |
| Pustaka tepercaya | `njero` |
| Pustaka pengguna | `njaba` di dalam `bebaya`, atau `aman` |

Contoh jalan tiap kata ada di `contoh/README.md`. Bila
Hansip menolak kodemu, baca pesan Bosoknya: pesan itu
menyebut sebab dan cara memperbaikinya.
