# 02 — Dasar, tipe, dan variabel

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

- membuat dan mengubah variabel dengan `iki`,
- membedakan tipe `utuh`, `pecahan`, `tulisan`, dan `bolean`,
- memakai operator hitung dan menyambung tulisan,
- mengubah tipe secara jelas (konversi),
- membaca masukan pengguna dengan `takon`.

## Konsep: variabel dan tipe

Variabel adalah nama untuk sebuah nilai. Di Jowo variabel
dibuat dengan `iki`:

```jowo
iki jeneng = "Arin"
iki umur = 20
```

Setiap nilai punya **tipe** (di pesan Hansip disebut
*jinising*). Tipe dasar Jowo:

| Tipe | Artinya | Contoh nilai |
|---|---|---|
| `utuh` | bilangan bulat 64 bit | `20`, `-3`, `8080` |
| `pecahan` | bilangan pecahan 64 bit | `1.65`, `3.5`, `20.0` |
| `tulisan` | teks | `"Arin"`, `"Sugeng rawuh"` |
| `bolean` | benar/salah | `bener`, `salah` |

`20` adalah `utuh`, sedangkan `20.0` adalah `pecahan`.
Jowo tidak mencampur keduanya diam-diam. `umur + 1.5` untuk
`umur` yang `utuh` ditolak Hansip; ubah tipenya secara jelas
(bagian konversi di bawah). Jadi tidak ada perubahan tipe yang terjadi
diam-diam di belakangmu.

Nama variabel: diawali huruf atau `_`, lanjutannya huruf,
angka, atau `_`. Ejaan `dh` dan `th` ditulis utuh (`dhaptar`,
`judhul`). Komentar diawali `#` sampai akhir baris. Blok
memakai indentasi 4 spasi per tingkat.

## Kode lengkap

Buat berkas `dasar.jowo`:

```jowo
iki jeneng = "Arin"
iki umur = 20
iki dhuwur = 1.65
iki seneng_kopi = bener
nulis "Jeneng:", jeneng
nulis "Umur:", umur
nulis "Dhuwur:", dhuwur
nulis "Seneng kopi:", seneng_kopi
umur = umur + 1
nulis "Taun ngarep umur:", umur
nulis "7 / 2 =", 7 / 2
nulis "7.0 / 2.0 =", 7.0 / 2.0
nulis "7 % 3 =", 7 % 3
nulis "Sugeng rawuh, " + jeneng
```

## Cara menjalankan

```bash
jowo --backend=asli dasar.jowo
```

Di Windows:

```powershell
.\jowo.exe --backend=asli dasar.jowo
```

## Keluaran yang diharapkan

```text
Jeneng: Arin
Umur: 20
Dhuwur: 1.65
Seneng kopi: true
Taun ngarep umur: 21
7 / 2 = 3
7.0 / 2.0 = 3.5
7 % 3 = 1
Sugeng rawuh, Arin
```

## Penjelasan baris penting

- `iki seneng_kopi = bener` — nilai `bolean`. Saat dicetak
  tampil sebagai `true` (dan `salah` tampil `false`).
- `umur = umur + 1` — mengubah isi variabel yang sudah ada.
  Tanpa `iki`, karena variabelnya sudah dibuat. `iki` hanya
  untuk membuat variabel baru.
- `7 / 2 = 3` — pembagian `utuh` hasilnya `utuh` (sisa
  dibuang). Bila ingin hasil pecahan, kedua bilangan harus
  `pecahan`: `7.0 / 2.0 = 3.5`.
- `7 % 3 = 1` — `%` adalah sisa pembagian (modulo).
- `"Sugeng rawuh, " + jeneng` — `+` juga menyambung tulisan.
- Operator lain: `-`, `*`, perbandingan `==`, `!=`, `<`, `>`,
  `<=`, `>=` (hasilnya `bolean`), dan kurung `(...)` untuk
  mengatur urutan hitung.

Hitungan `utuh` yang meluap (overflow) membuat program berhenti
dengan galat runtime yang jelas, tidak diam-diam membungkus
menjadi angka lain.

## Konversi tipe yang jelas

Bila memang perlu mencampur, ubah tipenya secara terang:

```jowo
iki umur = 20
nulis dadi_pecahan(umur) + 1.5
nulis dadi_utuh(7.9)
nulis "umur " + dadi_tulisan(umur)
```

Keluaran:

```text
21.5
7
umur 20
```

- `dadi_pecahan(x)` — `utuh` menjadi `pecahan`.
- `dadi_utuh(x)` — `pecahan` menjadi `utuh`, dipotong ke arah
  nol (`7.9` menjadi `7`, `-7.9` menjadi `-7`).
- `dadi_tulisan(x)` — nilai menjadi `tulisan`.
- `tulisan_dadi_utuh(x)` dan `tulisan_dadi_pecahan(x)` —
  tulisan menjadi angka; tulisan yang tidak bisa dibaca
  menjadi `0`.

Anotasi tipe boleh ditulis bila ingin tegas, dan wajib untuk
daftar/peta kosong (bab 05):

```jowo
iki kosong: dhaptar<utuh> = []
```

## Membaca masukan pengguna: `takon`

`takon("...")` menampilkan pertanyaan lalu membaca satu baris
ketikan pengguna sebagai `tulisan`. Contoh lengkap
(`uji/fixtures/contoh-lama/input.jowo`):

```jowo
iki jeneng = takon("Sapa jenengmu? ")
nulis "Halo,", jeneng

iki tulisan_umur = takon("Pira umurmu? ")
iki umur = tulisan_dadi_utuh(tulisan_umur)
yen umur >= 18:
    nulis "Wis diwasa"
liyane:
    nulis "Isih bocah"
```

Jalankan:

```bash
jowo --backend=asli uji/fixtures/contoh-lama/input.jowo
```

Ketik nama lalu Enter, ketik umur lalu Enter. Contoh sesi:

```text
Sapa jenengmu? Arin
Halo, Arin
Pira umurmu? 20
Wis diwasa
```

Hasil `takon` selalu `tulisan`, jadi umur harus
diubah dulu dengan `tulisan_dadi_utuh` sebelum dibandingkan
dengan `18` yang `utuh`. Tanpa konversi itu Hansip menolak —
itu memang disengaja.

## Latihan kecil

1. Buat variabel `rega_kopi = 5000` dan `cacah = 3`, cetak
   total harganya.
2. Cetak hasil `10 / 3` dan `10.0 / 3.0`. Jelaskan bedanya
   dengan kata-katamu sendiri.
3. Ubah contoh `takon` di atas: tanyakan kota asal, lalu cetak
   `Sugeng rawuh saka <kota>`.

## Kesalahan umum

- **Mencampur `utuh` dan `pecahan`** — misalnya `umur + 1.5`.
  Hansip menolak dengan pesan tipe tidak cocok dan menyarankan
  `dadi_utuh(...)` atau `dadi_pecahan(...)`. Ikuti sarannya.
- **Mengubah variabel yang belum dibuat** — `umur = 20` tanpa
  `iki` sebelumnya ditolak karena nama tidak dikenal. Buat dulu
  dengan `iki umur = 20`.
- **Membandingkan tulisan dengan angka** — hasil `takon` adalah
  `tulisan`; ubah dengan `tulisan_dadi_utuh` dulu.
- **Tulisan tanpa kutip** — `iki jeneng = Arin` ditolak karena
  `Arin` dibaca sebagai nama variabel. Tulisan wajib di antara
  tanda kutip dua: `"Arin"`.

## Selanjutnya

[03 — Percabangan dan perulangan](03-percabangan-perulangan.md):
membuat program memilih dan mengulang.
