# 05 — Dhaptar, peta, dan wangun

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

- menyimpan banyak nilai dalam `dhaptar` (daftar),
- menyimpan pasangan kunci→isi dalam `peta`,
- membuat tipe data sendiri dengan `wangun` (struktur),
- mengulang isi daftar dengan `kanggo … ing …`.

## Konsep: tiga wadah data

- **`dhaptar<T>`** — daftar berurutan berisi nilai bertipe `T`.
  Contoh `dhaptar<utuh>` berisi bilangan bulat. Posisi dihitung
  dari 0: isi pertama indeks 0.
- **`peta<K, V>`** — pasangan kunci bertipe `K` menuju isi
  bertipe `V`, misalnya nama barang menuju harga:
  `peta<tulisan, utuh>`.
- **`wangun`** — tipe buatan sendiri dengan bidang bernama,
  misalnya pengguna dengan `jeneng` dan `umur`.

## Kode lengkap

Buat berkas `wadhah.jowo`:

```jowo
iki wilangan = [10, 20, 30]
nulis "kapisan:", wilangan[0]
nulis "dawa:", dawa(wilangan)
tambah(wilangan, 40)
nulis "pungkasan:", wilangan[3]
kanggo x ing wilangan:
    nulis "isi:", x
iki rega: peta<tulisan, utuh> = {"kopi": 5000, "teh": 3000}
rega["roti"] = 7000
nulis "rega kopi:", rega["kopi"]
nulis "ana teh:", ana_kunci(rega, "teh")
wangun Panganggo:
    jeneng: tulisan
    umur: utuh
iki u = Panganggo { jeneng: "Arin", umur: 20 }
nulis u.jeneng, u.umur
u.umur = u.umur + 1
nulis "saiki umur", u.umur
```

## Cara menjalankan

```bash
jowo --backend=asli wadhah.jowo
```

Di Windows:

```powershell
.\jowo.exe --backend=asli wadhah.jowo
```

## Keluaran yang diharapkan

```text
kapisan: 10
dawa: 3
pungkasan: 40
isi: 10
isi: 20
isi: 30
isi: 40
rega kopi: 5000
ana teh: true
Arin 20
saiki umur 21
```

## Penjelasan baris penting

### Dhaptar

- `[10, 20, 30]` membuat daftar tiga bilangan. Tipenya
  disimpulkan `dhaptar<utuh>` dari isinya.
- `wilangan[0]` mengambil isi pertama. Indeks mulai dari 0,
  jadi isi ketiga adalah `wilangan[2]`.
- `dawa(wilangan)` mengembalikan banyaknya isi: `3`.
- `tambah(wilangan, 40)` menambahkan 40 di ujung; daftar
  menjadi empat isi dan `wilangan[3]` adalah 40.
- `kanggo x ing wilangan:` mengulang setiap isi daftar; `x`
  bergantian bernilai 10, 20, 30, 40. Ini bentuk perulangan
  daftar, berbeda dari `kanggo i ing 1 nganti 5` (bab 03) yang
  mengulang rentang angka. Bentuk indeks juga bisa:
  `kanggo i ing 0 nganti dawa(wilangan) - 1:` lalu pakai
  `wilangan[i]` (lihat `uji/fixtures/contoh-lama/daftar.jowo`).
- Daftar kosong wajib anotasi tipe, karena Hansip tidak bisa
  menebak isinya nanti:

  ```jowo
  iki kosong: dhaptar<utuh> = []
  tambah(kosong, 42)
  nulis kosong[0]
  ```

  Keluarannya `42`.

- Mengubah isi: `wilangan[0] = 99`. Mengambil indeks di luar
  isi daftar membuat program berhenti dengan galat runtime
  yang jelas.

### Peta

- `{"kopi": 5000, "teh": 3000}` membuat peta nama→harga.
  Anotasi `peta<tulisan, utuh>` ditulis supaya jelas.
- `rega["roti"] = 7000` menambah pasangan baru (atau mengubah
  isi kunci yang sudah ada).
- `rega["kopi"]` mengambil isi kunci `"kopi"`: `5000`.
- `ana_kunci(rega, "teh")` memeriksa kunci ada atau tidak;
  hasilnya `bolean` (`true` saat dicetak).
- Fungsi peta lain: `lebokake(m, kunci, isi)` memasukkan
  pasangan, `jupuk(m, kunci)` mengambil dengan aman
  (mengembalikan `mbokmenawa`, bab 06), `busak(m, kunci)`
  menghapus kunci, `kunci_kabeh(m)` daftar semua kunci, dan
  `dawa(m)` banyaknya pasangan.
- Peta kosong juga wajib anotasi:
  `iki rega: peta<tulisan, utuh> = {}`.

Mengambil kunci yang tidak ada dengan `rega["susu"]` adalah
galat runtime. Bila kunci mungkin tidak ada, pakai `jupuk`
dan tangani kedua kemungkinannya; caranya di bab 06.

### Wangun

- `wangun Panganggo:` mendefinisikan tipe baru. Bidang-bidangnya
  menjorok 4 spasi, masing-masing `nama: tipe`. Nama wangun
  diawali huruf besar menurut kebiasaan contoh Jowo.
- `Panganggo { jeneng: "Arin", umur: 20 }` membuat nilainya;
  semua bidang wajib diisi.
- `u.jeneng` dan `u.umur` membaca bidang; `u.umur = u.umur + 1`
  mengubahnya.
- Wangun bisa menjadi parameter dan kembalian fungsi:

  ```jowo
  fungsi ulang_tahun(p: Panganggo) -> Panganggo:
      mbalekake Panganggo { jeneng: p.jeneng, umur: p.umur + 1 }
  ```

  (dari `uji/fixtures/contoh-lama/struktur.jowo`).

## Latihan kecil

1. Buat daftar harga `[5000, 3000, 7000]`, hitung totalnya
   dengan perulangan `kanggo x ing …` dan variabel penampung.
2. Tambahkan `"susu": 9000` ke peta `rega`, lalu cetak
   `dawa(rega)`.
3. Buat `wangun Barang` dengan bidang `jeneng: tulisan` dan
   `rega: utuh`, buat satu barang, cetak kedua bidangnya.

## Kesalahan umum

- **Indeks mulai dari 1** — isi pertama indeks 0. Daftar tiga
  isi indeksnya 0, 1, 2; `wilangan[3]` sebelum `tambah` adalah
  galat runtime.
- **Daftar/peta kosong tanpa anotasi** — `iki kosong = []`
  ditolak karena tipenya tidak diketahui. Tulis
  `iki kosong: dhaptar<utuh> = []`.
- **Isi daftar beda tipe** — `[10, "loro"]` ditolak Hansip;
  satu daftar satu tipe isi.
- **Bidang wangun kurang atau salah nama** — pembuatan wangun
  wajib mengisi semua bidang dengan nama persis seperti
  definisinya.
- **Mengambil kunci peta yang tidak ada** — periksa dulu dengan
  `ana_kunci`, atau pakai `jupuk` (bab 06).

## Selanjutnya

[06 — Asil, mbokmenawa, dan pamilih](06-asil-mbokmenawa.md):
menangani kegagalan dan nilai yang mungkin tidak ada.
