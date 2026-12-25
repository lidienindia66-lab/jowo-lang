# 03 — Percabangan dan perulangan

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

- memilih jalan program dengan `yen` dan `liyane`,
- menggabungkan syarat dengan `lan`, `utawa`, dan `ora`,
- mengulang dengan `kanggo … ing … nganti …` dan `nalika`,
- keluar dari perulangan dengan `mandheg` dan melewati sisa
  putaran dengan `terusake` (sejak v0.18.4),
- mencocokkan nilai dengan `cocogake` dasar.

## Konsep: blok dan indentasi

Sesudah baris kepala blok yang diakhiri titik dua (`:`), baris
berikutnya menjorok 4 spasi. Semua baris yang menjorok sama
dalamnya adalah isi blok itu. Ini berlaku untuk `yen`,
`liyane`, `nalika`, `kanggo`, `upomo`, dan `cocogake`.

## Kode lengkap

Buat berkas `pilih.jowo`:

```jowo
iki biji = 75
yen biji >= 90:
    nulis "A"
liyane:
    yen biji >= 70:
        nulis "B"
    liyane:
        nulis "C"
iki umur = 20
yen umur >= 18 lan umur < 60:
    nulis "Diwasa lan durung sepuh"
yen ora (biji < 70):
    nulis "Lulus"
kanggo i ing 1 nganti 5:
    nulis "i =", i
iki cacah = 3
nalika cacah > 0:
    nulis "mundur:", cacah
    cacah = cacah - 1
nulis "Rampung"
```

## Cara menjalankan

```bash
jowo --backend=asli pilih.jowo
```

Di Windows:

```powershell
.\jowo.exe --backend=asli pilih.jowo
```

## Keluaran yang diharapkan

```text
B
Diwasa lan durung sepuh
Lulus
i = 1
i = 2
i = 3
i = 4
i = 5
mundur: 3
mundur: 2
mundur: 1
Rampung
```

## Penjelasan baris penting

- `yen biji >= 90:` — "jika nilai ≥ 90". Isi bloknya hanya
  dijalankan bila syaratnya `bener`.
- `liyane:` — "selain itu", jalan bila syarat `yen` salah.
  `yen` boleh bersarang di dalam `liyane` seperti contoh nilai
  huruf di atas: 75 tidak ≥ 90, lalu diperiksa ≥ 70, hasilnya
  `B`.
- `lan` artinya "dan": kedua syarat harus benar.
  `utawa` artinya "atau": cukup satu yang benar.
  `ora` artinya "tidak": membalik benar/salah, jadi
  `ora (biji < 70)` benar karena 75 tidak kurang dari 70.
- `kanggo i ing 1 nganti 5:` — "untuk i dalam 1 sampai 5".
  Batasnya **inklusif**: i bernilai 1, 2, 3, 4, 5. Variabel
  `i` dibuat oleh perulangan itu sendiri.
- `nalika cacah > 0:` — "selama cacah > 0", ulangi bloknya.
  Di dalam blok `cacah` dikurangi 1 setiap putaran, jadi
  perulangan berhenti. Bila lupa mengurangi, perulangan tidak
  pernah berhenti — program harus dimatikan paksa (Ctrl+C).

Perbandingan yang tersedia: `==` (sama), `!=` (tidak sama),
`<`, `>`, `<=`, `>=`. Hasilnya selalu `bolean`.

## `mandheg` dan `terusake`: keluar dan melewati putaran

Sejak v0.18.4, `mandheg` dan `terusake` aktif sebagai
pernyataan tersendiri di dalam perulangan:

```jowo
kanggo x ing 1 nganti 10:
    yen x == 3:
        terusake
    yen x == 6:
        mandheg
    nulis "x =", x
nulis "rampung"
```

Keluarannya `x = 1`, `x = 2`, `x = 4`, `x = 5`, lalu
`rampung`. `terusake` melewati sisa badan putaran ini dan
langsung lanjut ke putaran berikutnya; pada `kanggo` rentang
indeks tetap naik seperti biasa, jadi perulangan tidak macet.
`mandheg` keluar seketika dari perulangan; kode sesudahnya di
badan perulangan tidak dijalankan.

Tanpa label keduanya berlaku untuk perulangan **terdalam**:
pada perulangan bersarang, perulangan luar tetap berjalan.
Sejak v0.20.0 label `tandha` aktif untuk menunjuk perulangan
luar: `tandha njaba:` membungkus satu perulangan, lalu
`mandheg njaba`/`terusake njaba` (contoh
`contoh/03-kontekstual/25-tandha.jowo`, bab 23). Di luar perulangan — termasuk di dalam
upomo tanpa perulangan dan di dalam closure di dalam
perulangan — `mandheg`/`terusake` ditolak Hansip dengan pesan
Bosok dan tidak menghasilkan binari.

Keduanya kata kontekstual, bukan kata kunci inti: nama lama
tetap jalan di posisi lain, misalnya variabel `mandheg`,
fungsi `mandheg()`, tetepan `mandheg = bener` di dalam
`nalika`, dan pemakaian `mandheg` sebagai nilai. Contoh
lengkap: `contoh/03-kontekstual/10-mandheg.jowo` dan
`contoh/03-kontekstual/11-terusake.jowo`
(`jowo contoh/03-kontekstual/10-mandheg.jowo` di Ubuntu HP;
di Windows `jowo.exe contoh\03-kontekstual\10-mandheg.jowo`).

## `cocogake`: mencocokkan nilai

Bila pilihanmu berdasarkan satu nilai persis, `cocogake` lebih
rapi daripada `yen` beruntun. Contoh `uji/fixtures/contoh-lama/cocogake.jowo`:

```jowo
iki biji = 2
cocogake biji:
    1: nulis "siji"
    2: nulis "loro"
    _: nulis "liyane"

iki dalane = "/api"
cocogake dalane:
    "/": nulis "omah"
    "/api": nulis "api"
    _: nulis "404"
```

Jalankan `jowo --backend=asli uji/fixtures/contoh-lama/cocogake.jowo`, keluarannya:

```text
loro
api
```

Cabang `_` artinya "apa pun selain yang di atas" — selalu
tulis cabang ini untuk nilai biasa, supaya tidak ada nilai
yang lolos tanpa pengolahan. `cocogake` akan sangat berguna
lagi di bab 06 untuk `asil` dan `mbokmenawa`, di sana semua
varian wajib ditangani.

## Latihan kecil

1. Ubah `iki biji = 75` menjadi `95`, lalu `50`. Tebak hurufnya
   sebelum menjalankan.
2. Cetak bilangan 1 sampai 10 dengan `kanggo`, tetapi hanya
   yang genap. Petunjuk: `yen i % 2 == 0:` di dalam perulangan.
3. Buat hitung mundur dari 5 dengan `nalika`, lalu cetak
   `Mangkat!` sesudahnya.

## Kesalahan umum

- **Lupa titik dua** sesudah syarat `yen`/`nalika`/`kanggo` —
  Hansip menunjuk posisi sesudah syarat dan meminta `:`.
- **Indentasi tidak rata** — isi blok harus menjorok lebih
  dalam dari kepala bloknya, dan sesama isi blok sama dalamnya.
  `jowo rapikake pilih.jowo` merapikan formatnya (bab 08).
- **`=` padahal maksudnya `==`** — `yen umur = 18:` salah;
  membandingkan memakai `==`, menetapkan nilai memakai `=`.
- **Perulangan `nalika` tidak berhenti** — pastikan ada baris
  di dalam blok yang membuat syaratnya akhirnya `salah`, atau
  ada `mandheg` yang tercapai.
- **`mandheg`/`terusake` di luar perulangan** — Hansip menolaknya
  dengan pesan Bosok; tanpa label keduanya bermakna di dalam
  badan perulangan terdalam, dengan label `tandha` (v0.20.0)
  menunjuk perulangan berlabel.
- **`kanggo` dikira tidak termasuk batas akhir** — di Jowo
  `1 nganti 5` termasuk 5.

## Selanjutnya

[04 — Deklarasi (fungsi)](04-upomo.md): memecah program
menjadi fungsi yang bisa dipakai ulang.
