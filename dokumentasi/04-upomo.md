# 04 — Deklarasi (fungsi)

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

- membuat fungsi dengan `upomo`,
- memberi parameter bertipe dan mengembalikan nilai dengan
  `mbalekake`,
- memanggil fungsi dari fungsi lain,
- memahami rekursi (fungsi memanggil dirinya sendiri).

## Konsep: kenapa fungsi

Fungsi adalah potongan program bernama yang bisa dipanggil
berkali-kali dengan masukan berbeda. Di Jowo fungsi dibuat
dengan kata kunci `upomo`. Bentuknya:

```jowo
upomo tambah(a: utuh, b: utuh) -> utuh:
    mbalekake a + b
```

Baca baris kepalanya seperti ini: "upomo bernama `tambah`,
menerima `a` dan `b` yang keduanya `utuh`, mengembalikan
`utuh`". Tanda `->` dibaca "mengembalikan". Isi fungsi
menjorok 4 spasi, dan `mbalekake a + b` mengembalikan hasil
penjumlahan ke pemanggil.

Tipe parameter dan tipe kembalian sebaiknya selalu ditulis
jelas seperti contoh di bab ini. Parameter tanpa anotasi dan
upomo tanpa `->` dianggap `utuh` secara bawaan, dan
upomo tanpa `mbalekake` bernilai tidak mengembalikan
apa-apa — tetapi untuk pemula, tulis tipenya supaya Hansip
bisa menolongmu menemukan kesalahan lebih awal.

## Kode lengkap

Buat berkas `fungsi.jowo`:

```jowo
upomo tambah(a: utuh, b: utuh) -> utuh:
    mbalekake a + b

upomo sapa(jeneng: tulisan) -> tulisan:
    mbalekake "Sugeng rawuh, " + jeneng

upomo faktorial(n: utuh) -> utuh:
    yen n <= 1:
        mbalekake 1
    liyane:
        mbalekake n * faktorial(n - 1)

nulis tambah(20, 22)
nulis sapa("Arin")
nulis "5! =", faktorial(5)
```

## Cara menjalankan

```bash
jowo --backend=asli fungsi.jowo
```

Di Windows:

```powershell
.\jowo.exe --backend=asli fungsi.jowo
```

## Keluaran yang diharapkan

```text
42
Sugeng rawuh, Arin
5! = 120
```

## Penjelasan baris penting

- `tambah(20, 22)` memanggil fungsi `tambah` dengan `a = 20`
  dan `b = 22`; hasilnya `42` dicetak `nulis`.
- `sapa("Arin")` mengembalikan tulisan `"Sugeng rawuh, Arin"`.
  Fungsi tidak harus mencetak sendiri; mengembalikan nilai
  membuat hasilnya bisa dipakai lagi.
- `faktorial` adalah **rekursi**: ia memanggil dirinya sendiri
  dengan `n - 1`. Syarat berhenti `yen n <= 1: mbalekake 1`
  wajib ada, kalau tidak ia memanggil dirinya tanpa akhir.
  `faktorial(5)` = 5 × 4 × 3 × 2 × 1 = 120.
- Urutan definisi tidak harus di atas pemanggilan dalam berkas
  yang sama? Di contoh ini definisi ditulis dulu baru
  dipanggil — ikuti pola itu supaya mudah dibaca.

Hasil fungsi bisa disimpan dan diolah lagi:

```jowo
iki gunggung = tambah(15000, 1500)
nulis "gunggung:", gunggung
```

Fungsi juga bisa memanggil fungsi lain:

```jowo
upomo karo_pajak(n: utuh) -> utuh:
    mbalekake n + n * 10 / 100

upomo rega_loro(n: utuh) -> utuh:
    mbalekake karo_pajak(n * 2)

nulis rega_loro(15000)
```

Keluarannya `33000`: dua kopi 30000, ditambah pajak 10 persen.

## Tipe harus cocok

Karena parameter bertipe, Hansip memeriksa panggilanmu:

```jowo
nulis tambah(20, "loro")
```

ditolak Hansip karena parameter kedua mengharapkan `utuh`,
diberi `tulisan`. Begitu juga `tambah(20, 22.0)` ditolak
karena `22.0` adalah `pecahan` — ubah dulu dengan
`dadi_utuh(22.0)` bila memang itu maksudmu (bab 02).

Fungsi untuk pecahan dibuat terpisah, seperti di
`uji/fixtures/contoh-lama/fungsi.jowo`:

```jowo
upomo tambah_pecahan(a: pecahan, b: pecahan) -> pecahan:
    mbalekake a + b

nulis tambah_pecahan(1.5, 2.25)
```

Keluarannya `3.75`.

## Latihan kecil

1. Buat `upomo kuadrat(n: utuh) -> utuh` dan cetak
   `kuadrat(9)`.
2. Buat `upomo luwih_gedhe(a: utuh, b: utuh) -> utuh` yang
   mengembalikan yang lebih besar. Petunjuk: pakai `yen`.
3. Ubah `faktorial` menjadi menghitung `faktorial(6)` dan
   periksa hasilnya 720.

## Kesalahan umum

- **Lupa `mbalekake`** — fungsi yang dinyatakan `-> utuh`
  tetapi tidak mengembalikan nilai ditolak Hansip. Pastikan
  setiap jalan (`yen` dan `liyane`) mengembalikan nilai.
- **Tipe argumen tidak cocok** — lihat bagian di atas; pesan
  Hansip menyebut tipe yang diharapkan dan yang diberikan.
- **Rekursi tanpa syarat berhenti** — program berjalan tanpa
  akhir atau kehabisan tumpukan. Selalu tulis kasus dasarnya
  dulu (`yen n <= 1:`).
- **Memanggil fungsi sebelum namanya dikenal** — salah eja nama
  fungsi membuat Hansip berkata nama tidak dikenal. Periksa
  ejaannya sama persis dengan definisinya.

## Selanjutnya

[05 — Dhaptar, peta, dan wangun](05-dhaptar-peta-wangun.md):
mengolah kumpulan data.
