# 06 — Asil, mbokmenawa, dan pamilih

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

- mengembalikan sukses/gagal dengan `asil`, `Kasil`, dan
  `Kliru`,
- menangani nilai yang mungkin tidak ada dengan `mbokmenawa`,
  `Ana`, dan `OraAna`,
- meneruskan galat dengan operator `?`,
- membuat pilihan bernama dengan `pamilih`.

## Konsep: kegagalan adalah nilai

Di Jowo, operasi yang bisa gagal tidak membuat program runtuh
diam-diam. Ia mengembalikan nilai yang **wajib** kamu tangani:

- **`asil<T, E>`** — berhasil berisi `T` (`Kasil(x)`) atau
  gagal berisi galat `E` (`Kliru(e)`). Contoh:
  `asil<utuh, tulisan>` berhasil berisi bilangan, gagal berisi
  pesan tulisan.
- **`mbokmenawa<T>`** — mungkin ada isinya (`Ana(x)`) atau
  tidak ada (`OraAna`). Contoh: mengambil kunci peta yang
  belum tentu ada.

Keduanya dibuka dengan `cocogake`, dan Hansip mewajibkan semua
varian ditangani — kamu tidak bisa lupa menangani kegagalannya.

## Kode lengkap

Buat berkas `asil.jowo`:

```jowo
upomo para(a: utuh, b: utuh) -> asil<utuh, tulisan>:
    yen b == 0:
        mbalekake Kliru("dipara nol")
    mbalekake Kasil(a / b)

upomo etung() -> asil<utuh, tulisan>:
    iki n = para(84, 2)?
    mbalekake Kasil(n + 1)

cocogake etung():
    Kasil(n): nulis "kasil", n
    Kliru(e): nulis "kliru", e

cocogake para(10, 0):
    Kasil(n): nulis "kasil", n
    Kliru(e): nulis "kliru", e

iki rega: peta<tulisan, utuh> = {"kopi": 5000}
cocogake jupuk(rega, "kopi"):
    Ana(x): nulis "kopi", x
    OraAna: nulis "ora ana"

cocogake jupuk(rega, "susu"):
    Ana(x): nulis "susu", x
    OraAna: nulis "susu ora ana"

pamilih Kahanan:
    Siap
    Gagal(tulisan)

iki k = Kahanan.Gagal("jaringan pedhot")
cocogake k:
    Siap: nulis "siap"
    Gagal(e): nulis "gagal:", e
```

## Cara menjalankan

```bash
jowo --backend=asli asil.jowo
```

Di Windows:

```powershell
.\jowo.exe --backend=asli asil.jowo
```

## Keluaran yang diharapkan

```text
kasil 43
kliru dipara nol
kopi 5000
susu ora ana
gagal: jaringan pedhot
```

## Penjelasan baris penting

- `para` membagi dua bilangan, tetapi pembagian dengan nol
  tidak menghasilkan angka. Daripada runtuh, ia mengembalikan
  `Kliru("dipara nol")`. Pembagian yang sah mengembalikan
  `Kasil(a / b)`.
- `cocogake etung():` membuka hasilnya. Cabang `Kasil(n)`
  mengikat isi sukses ke nama `n`; cabang `Kliru(e)` mengikat
  pesan galat ke `e`. Nama di dalam kurung adalah variabel
  baru yang hanya hidup di cabang itu.
- **Operator `?`**: di dalam `etung`, `para(84, 2)?` artinya
  "bila `Kasil`, ambil isinya; bila `Kliru`, langsung
  kembalikan `Kliru` itu ke pemanggil `etung`". Jadi `n`
  bernilai 42 dan `etung` mengembalikan `Kasil(43)`. Operator
  `?` hanya boleh di dalam upomo yang mengembalikan tipe
  yang sama (`asil` dengan tipe galat yang persis sama, atau
  `mbokmenawa`), dan tidak ada pengubahan galat otomatis.
- `jupuk(rega, "kopi")` mengembalikan `mbokmenawa<utuh>`:
  `Ana(5000)` karena kuncinya ada, `OraAna` untuk `"susu"`.
  Ini cara aman mengambil isi peta (bandingkan `rega["susu"]`
  di bab 05 yang galat runtime).
- **`pamilih`** adalah tipe pilihan buatan sendiri: `Kahanan`
  hanya bisa `Siap` (tanpa isi) atau `Gagal(tulisan)` (membawa
  pesan). Membuat nilainya wajib memakai nama lengkap:
  `Kahanan.Gagal("jaringan pedhot")` atau `Kahanan.Siap`.
  Membukanya dengan `cocogake` memakai nama variannya saja,
  dan semua varian wajib ditangani (atau cabang `_`).

Contoh yang lebih besar ada di `uji/fixtures/contoh-lama/fondasi.jowo`, termasuk
varian membawa dua isi `Etungan(utuh, tulisan)`.

## Latihan kecil

1. Panggil `para(100, 4)` dan `para(100, 0)` lewat `cocogake`
   seperti contoh, cetak kedua hasilnya.
2. Buat peta stok `{"kopi": 10}` lalu periksa kunci `"teh"`
   dengan `jupuk`; cetak `teh ora ana` bila tidak ada.
3. Tambahkan varian `Etungan(utuh)` ke `pamilih Kahanan`,
   buat nilainya, dan tangani di `cocogake`. Perhatikan Hansip
   memaksamu menambah cabangnya.

## Kesalahan umum

- **Lupa menangani satu varian** — `cocogake` atas `asil`
  tanpa cabang `Kliru` ditolak Hansip dengan menyebut varian
  yang hilang. Tambahkan cabangnya (atau `_`).
- **Memakai `?` di luar upomo yang cocok** — `?` di program
  utama atau di upomo yang tidak mengembalikan `asil`/
  `mbokmenawa` yang sama ditolak. Tangani dengan `cocogake`
  di sana.
- **Membuat pamilih tanpa nama lengkap** — `Gagal("x")` saja
  salah; tulis `Kahanan.Gagal("x")`. Nama varian telanjang
  hanya dipakai di cabang `cocogake`.
- **Mengira `Kliru` menghentikan program** — tidak; `Kliru`
  adalah nilai biasa. Program hanya berhenti bila kamu
  sendiri memutuskan begitu, misalnya mencetak galat lalu
  `metu(1)`.

## Selanjutnya

[07 — Pinjam dan memori](07-pinjam-dan-memori.md): aturan
kepemilikan yang dijaga Hansip.
