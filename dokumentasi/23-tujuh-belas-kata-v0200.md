# 23 — Tujuh belas kata kontekstual v0.20.0

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


Sesudah bab ini kamu bisa memakai 17 kata yang dulu cadangan:
`tetep`, `publik`, `modul`, `makro`, `bebaya`, `njaba`,
`ngasilake`, `coba`, `gabungan`, `paket`, `gawan`, `ngendi`,
`dhewe`, `tandha`, `abstrak`, `warisan`, dan `aman`.

Hitungan kata khusus Jowo v0.20.0 adalah 57 aktif/kontekstual
+ 0 cadangan: 21 kata inti, 6 kata resmi tambahan, dan 30 kata
kontekstual. Ini bukan 57 kata inti. Ketujuh belas kata baru
kontekstual dan tidak dipesan lexer: hanya bermakna khusus pada
posisi sintaks di bab ini. Nama lama sebagai variabel, parameter,
perangan, fungsi, dan panggilan biasa di posisi lain tetap
jalan, misalnya `iki aman = 17` dan `fungsi publik() -> utuh:`.
Pengecualian yang memang berubah adalah `mandheg label`/
`terusake label`, panggilan makro `nama!(...)`, dan
`nganggo paket.x`/`nganggo dhewe.x`.

Semua contoh aktif ada di `contoh/03-kontekstual/12-tetep.jowo`
sampai `28-aman.jowo`, dengan proyek paket di
`21-paket-dhewe/`. Komentar contoh berbahasa Indonesia; kode dan
keluaran berbahasa Jawa.

## `tetep` — konstanta saat kompile

```jowo
tetep WATES: utuh = 40 + 2
tetep SALAM = "Sugeng rawuh"

fungsi wates_lokal() -> utuh:
    tetep tambahan = 8
    mbalekake WATES + tambahan
```

`tetep` boleh di tingkat berkas/modul dan lokal. Tipe boleh
ditulis atau disimpulkan. Nilai dihitung saat kompile dari literal
skalar/tulisan, `tetep` lain, dan operator konstanta aman.
Pembagian nol dan overflow konstanta ditolak Hansip dengan pesan
Bosok. Konstanta tidak bisa ditugasi ulang atau dipinjam `&owah`;
pinjaman baca `&` boleh. Dhaptar/tuple konstanta belum didukung
karena mutabilitas isinya bisa mengaburkan jaminan.

## `publik` dan `modul` — visibilitas dan modul sebaris

```jowo
modul itungan:
    fungsi rahasia() -> utuh:
        mbalekake 40
    publik fungsi tambah_loro(n: utuh) -> utuh:
        mbalekake rahasia() + n

nulis itungan.tambah_loro(2)
```

Modul sebaris punya ruang nama sendiri dan boleh bersarang.
Anggotanya privat secara bawaan; `publik` membuka fungsi,
wangun, pamilih, watak, tetep, modul, makro, gabungan, abstrak,
dan perangan. Anak modul boleh mengakses privat leluhur, tetapi
leluhur tidak boleh mengakses privat anak. `nganggo` dilakukan di
tingkat berkas, bukan di dalam modul sebaris.

Masa transisi visibilitas tegas: modul sebaris dan paket
dependensi baru privat secara bawaan, sedangkan modul berkas lama
yang diimpor dengan jalur/nama lokal tetap terbuka supaya kode lama
tidak pecah.

## `makro` — makro deklaratif higienis

```jowo
makro gawe_salam(jeneng: nama, teks: ekspresi):
    fungsi jeneng() -> tulisan:
        iki asil = teks
        mbalekake asil

gawe_salam!(salam_arin, "Halo, Arin")
nulis salam_arin()
```

Parameter makro adalah `nama`, `ekspresi`, `blok`, dan `jinising`
(ditulis `<utuh>` saat panggilan). Panggilan berbentuk
`nama!(...)` atau `alias.nama!(...)`; parameter blok memakai blok
ekor sesudah panggilan pernyataan. Panggilan ekspresi hanya bila
awak makro satu `mbalekake ekspresi` atau satu ekspresi. Lokal
templat higienis diganti nama unik; argumen ekspresi/blok tetap
dalam lingkup pemanggil dan argumen ekspresi dievaluasi pada tiap
kemunculan templat. Kedalaman ekspansi maksimum 32 dan total
ekspansi maksimum 4096. Galat menyebut panggilan dan definisi
makro. Ini bukan tempel teks bebas.

## `bebaya`, `njaba`, `gabungan`, dan `aman`

```jowo
njaba "libc.so.6":
    aman fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"
    fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"

gabungan Nilai:
    angka: utuh
    pecahan: pecahan

aman fungsi mutlak(n: utuh32) -> utuh32:
    mbalekake abs_c(n)

bebaya:
    iki nilai = Nilai { angka: 4607182418800017408 }
    nulis nilai.pecahan
    nulis strlen_c("halo")
```

`njaba` adalah FFI pengguna. Deklarasi tanpa `aman` atau dengan
`bebaya` hanya boleh dipanggil di dalam `bebaya:`. Deklarasi
`aman` di dalam `njaba` boleh dipanggil di mana saja, tetapi itu
janji penulis atas tanda tangan C. Sebaliknya, `aman fungsi`
biasa dibuktikan Hansip secara transitif tidak memakai blok
`bebaya`, `njaba` non-aman, `bebaya fungsi`, akses gabungan
mentah, penunjuk mentah, atau cara/cekelan yang tidak terbukti
aman. Pembungkus FFI yang sah adalah fungsi biasa dengan blok
`bebaya` yang diaudit di dalamnya.

`bebaya fungsi` adalah fungsi berisiko; pemanggil wajib di
dalam `bebaya:`. Hansip tetap memeriksa tipe, pinjaman, dan drop
di dalam `bebaya`; blok itu bukan mematikan Hansip.

`gabungan` adalah union tingkat rendah: semua perangan skalar
Copy berukuran tidak lebih dari 8 byte berbagi satu kata muatan,
rata 8. Konstruksi tepat satu perangan dan membaca/menulis
perangan hanya di dalam `bebaya`.
Perangan heap, silihan, cekelan, dan `dinamis` ditolak supaya
reinterpretasi bit tidak memalsukan refcount. `gabungan` bukan
layout union C dan tidak diteruskan by-value ke C. Untuk data
aman biasa, `pamilih` tetap cara utama.

Builtin penunjuk mentah hanya di `bebaya`:
`penunjuk_maca_utuh(p)`, `penunjuk_tulis_utuh(p, nilai)`,
`penunjuk_maca_bita(p)`, `penunjuk_tulis_bita(p, nilai)`, dan
`penunjuk_geser(p, offset)`. Penunjuk kosong, atau alamat `utuh`
tidak rata 8, trap 101; `penunjuk_geser` kosong dengan offset 0
kembali kosong, offset bukan nol trap 101. Alamat sembarang
tetap tanggung jawab penulis `bebaya` dan bisa segfault.

Kejujuran kompatibilitas: `njero` lama tetap tepercaya/aman demi
kode dan pustaka lama. Jadi `bebaya` adalah batas audit bentuk
baru, bukan bukti seluruh program bebas FFI tak tergerbang.
Denylist FFI, basename soname, batas variadic, dan batas parameter
tetap berlaku walau di dalam `bebaya`.

## `ngasilake` — generator malas

```jowo
fungsi angka(wates: utuh) -> ngasilake<utuh>:
    iki i = 1
    nalika i <= wates:
        ngasilake i
        i = i + 1

kanggo x ing angka(3):
    nulis x

iki g = angka(2)
cocogake g.sabanjure():
    Ana(x): nulis x
    OraAna: nulis "rampung"
```

Generator malas menghasilkan nilai satu per satu; keadaan lokal
bertahan antarhasil. `kanggo` mendukung panggilan generator
langsung dan variabel yang jelas berasal dari panggilan generator.
Cara `sabanjure(&owah awake) -> mbokmenawa<T>` menarik nilai
berikutnya. `mbalekake` tanpa nilai mengakhiri generator. Drop
generator membersihkan perangan keadaannya; `kanggo` atas
generator mendrop generator persis saat perulangan selesai atau
`mandheg`, sebelum pernyataan sesudahnya. Parameter generator
ber-`Pungkasan` didrop bersama generator. Lokal generator yang
tipenya mengandung `Pungkasan` ditolak pada v0.20.0 karena
lapangan keadaan harus dimulai nilai dummy dan dummy tidak boleh
membuka hook palsu; berikan nilai itu sebagai parameter.
Referensi sebagai parameter/lokal generator ditolak agar tidak
menggantung, dan `ngasilake` di cekelan/async ditolak.

## `coba` — pengolahan `asil` dengan `?`

```jowo
fungsi para(a: utuh, b: utuh) -> asil<utuh, tulisan>:
    yen b == 0:
        mbalekake Kliru("ora bisa dipara nol")
    mbalekake Kasil(a / b)

coba:
    iki asil = para(20, 4)?
    nulis asil
    iki gagal = para(20, 0)?
    nulis gagal
yen kliru e:
    nulis "Kliru:", e
```

Hanya `?` di awak `coba` yang ditangkap pangolah. Tanpa `coba`,
`?` meneruskan `Kliru` seperti lama. Semua `?` dalam satu `coba`
harus bertipe galat yang cocok dengan pangolah. `coba` tanpa `?`
ditolak. `?` di cekelan/fungsi bersarang tidak ditangkap
`coba` luar. Trap pemrograman tidak ditangkap diam-diam.

## `paket` dan `dhewe` — dependensi lokal dan akar sendiri

Manifest `jowo.proyek` aplikasi:

```text
jeneng = aplikasi
versi = 0.1.0
utama = utama.jowo
paket.itungan = ../itungan@^0.2.0
```

Kode aplikasi:

```jowo
nganggo paket.itungan
nganggo dhewe.alat

nulis itungan.tambah(2, 3)
nulis alat.salam()
```

Dependensi lokal nyata tanpa registry internet. Dependensi harus
punya `jowo.proyek`, namanya harus cocok dengan kunci
`paket.<nama>`, dan versinya memenuhi syarat persis, `^`, atau
`~`. `jowo kunci` menulis `jowo.kunci`; bila berkas kunci ada,
versi terkunci divalidasi. Anggota paket dependensi privat kecuali
`publik`. `dhewe` mengakses akar/modul paket sendiri, termasuk
privat tingkat berkas. Dependensi transitif diselesaikan dari
manifest pemilik berkas pengimpor. Registry internet belum ada;
itu batas yang disengaja pada v0.20.0.

## `gawan` — nilai bawaan

```jowo
fungsi salam(jeneng: tulisan gawan "kanca") -> tulisan:
    mbalekake "Halo, " + jeneng

wangun Siswa:
    jeneng: tulisan gawan "Arin"
    biji: utuh gawan 90

iki siswa = Siswa { }
nulis salam()
```

`gawan` berlaku untuk parameter fungsi, cara watak/nglakoni,
dan perangan wangun. Pemanggilan/konstruksi boleh menghilangkan
argumen/perangan bergawan. Parameter wajib sesudah parameter
`gawan` ditolak. Nilai bawaan dievaluasi di titik
panggilan/konstruksi tiap kali, tidak boleh merujuk
parameter/lokal, dan tipenya diperiksa walau belum ada panggilan
yang menghilangkannya. Cara `watak`: `gawan` kanonis di watak;
pelaksana tidak menyatakan ulang.

## `ngendi` — batas generik gaya where

```jowo
fungsi paling_gedhe<T>(a: T, b: T) -> T ngendi T: BisaUrut:
    yen a > b:
        mbalekake a
    mbalekake b
```

Beberapa batas ditulis dengan `lan`, dan koma memisahkan
parameter umum. `ngendi` berlaku untuk fungsi, wangun,
pamilih, watak, nglakoni, gabungan, abstrak, dan cara. Ini cara
lain menulis batas generik yang sama dengan `<T: BisaUrut>`, bukan
sistem batas kedua. Hansip menolak tipe yang tidak memenuhi
batas.

## `tandha` — label perulangan

```jowo
tandha njaba:
    kanggo i ing 1 nganti 3:
        kanggo j ing 1 nganti 3:
            yen i == 2 lan j == 2:
                mandheg njaba
            nulis i, j
```

Awak `tandha` tepat satu perulangan langsung. `mandheg label`
keluar dari perulangan berlabel dan `terusake label` lanjut ke
putaran berikutnya perulangan itu. Label tidak dikenal, duplikat
aktif, atau menyeberangi fungsi/cara/cekelan/async ditolak
Hansip. Tanpa label, `mandheg`/`terusake` tetap mengenai
perulangan terdalam seperti v0.18.4.

## `abstrak` dan `warisan`

```jowo
abstrak wangun Kewan:
    publik jeneng: tulisan
    fungsi swara(awake) -> tulisan
    fungsi sapa(awake) -> tulisan:
        mbalekake "Halo, " + awake.jeneng

wangun Kucing warisan Kewan:
    swara_kucing: tulisan

nglakoni Kucing:
    fungsi swara(awake) -> tulisan:
        mbalekake awake.swara_kucing
    warisan fungsi sapa(awake) -> tulisan:
        mbalekake "Meong, " + awake.jeneng
```

Bentuk dasar abstrak tidak bisa dikonstruksi langsung. Ia berisi
perangan dan fungsi cara; cara abstrak wajib dilengkapi
turunan dengan tanda tangan cocok. Turunan mewarisi perangan dan
cara konkret. Menimpa cara konkret wajib penanda
`warisan fungsi...` di `nglakoni`; tanpa penanda ditolak. Satu
induk saja dan siklus ditolak. Rantai turunan lewat wangun
turunan didukung (`Kucing warisan KewanOmah`, `KewanOmah warisan
Kewan`): perangan dan cara yang sudah dilengkapi turunan
sebelumnya diwarisi. `abstrak wangun` sendiri tidak bisa
`warisan` dari abstrak lain. Jinising abstrak sebagai
parameter/perangan/balen memakai dispatch cara abstrak/konkret;
akses perangan lewat jinising abstrak ditolak, gunakan jinising
turunan. Hubungannya dengan `watak`: `watak` adalah janji
kemampuan tanpa perangan warisan, sedangkan `abstrak` adalah
bentuk dasar berperangan dan cara yang diwarisi. Komposisi dan
`watak` lama tetap jalan.

## Galat Hansip dan migrasi nama lama

Penyalahgunaan 17 kata ditolak dengan diawali
`Bosok! Kode mu bosok!`, sebab yang jelas, dan `Ndandani:`
berbahasa Jawa. Galat lingkungan seperti berkas hilang atau
pustaka hilang tidak disebut Bosok.

Kode lama yang memakai 17 kata sebagai nama biasa tetap jalan di
posisi lain. Yang berubah hanya posisi khusus di atas: pernyataan
telanjang `mandheg label`/`terusake label`, panggilan
`nama!(...)`, `nganggo paket.x`/`nganggo dhewe.x`, dan akses
privat modul sebaris/paket dependensi.
