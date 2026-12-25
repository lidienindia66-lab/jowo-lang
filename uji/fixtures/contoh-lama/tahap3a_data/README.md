# Contoh Tahap 3A: data, JSON, tanggal, Unicode

> **Fixture historis** untuk uji regresi, bukan contoh
> pengguna sekarang. Contoh pengguna ada di `contoh/`.

Contoh deterministik untuk membuktikan modul pertama Tahap 3A berjalan
di backend asli tanpa `rustc`. Isinya papan CSV (saring/urut/statistik/ekspor CSV dan JSON),
JSON bertipe (utuh besar persis, mutasi objek/dhaptar, tulisan rapi,
urai ulang), tanggal kabisat dengan geser zona dan format pola, serta
Unicode titik kode (aksara Jawa, kasus penuh `ß`/`İ`, spasi Unicode).

## Menjalankan

Jalur bawaan (backend asli):

```bash
jowo contoh/tahap3a_data/utama.jowo
```

Backend Rust sudah dihapus pada v0.34.0: `--backend=rust` adalah galat migrasi.

Backend asli Linux (tanpa `rustc`):

```bash
jowo --backend=asli -o tahap3a contoh/tahap3a_data/utama.jowo
./tahap3a
```

Backend asli Windows (tanpa `rustc`, hasil `.exe` x86_64):

```bash
jowo --backend=asli --target x86_64-pc-windows-gnu -o tahap3a.exe contoh/tahap3a_data/utama.jowo
```

Di Windows, kompile dari folder paket uji dengan `jowo.exe` yang ada
di sana, lalu jalankan `tahap3a.exe` yang dihasilkan. Contoh ini tidak
membaca jam sekarang dan tidak menulis berkas, jadi keluarannya harus
sama di semua backend dan platform di atas.
