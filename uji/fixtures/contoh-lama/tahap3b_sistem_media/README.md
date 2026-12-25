# Contoh Tahap 3B: sistem, proses, dan media

> **Fixture historis** untuk uji regresi, bukan contoh
> pengguna sekarang. Contoh pengguna ada di `contoh/`.

Contoh ini menunjukkan proses sinkron tanpa shell, proses latar yang
dipriksa sampai selesai, perbandingan jalur tekstual, lingkungan aman,
dan pemeriksaan media. Contoh tidak menulis berkas dan tidak
membutuhkan ffmpeg, sehingga tetap selesai di Linux dan Windows. Operasi media sungguhan tetap membutuhkan `ffmpeg` dan
`ffprobe` eksternal di `PATH`; keduanya tidak dibundel Jowo.

Jalankan dengan backend Rust:

```bash
jowo contoh/tahap3b_sistem_media/utama.jowo
```

Kompile dengan backend asli Linux:

```bash
jowo --backend=asli -o tahap3b contoh/tahap3b_sistem_media/utama.jowo
./tahap3b
```

Kompile dengan backend asli Windows:

```bash
jowo --backend=asli --target x86_64-pc-windows-gnu -o tahap3b.exe contoh/tahap3b_sistem_media/utama.jowo
```

Baris terakhir yang diharapkan adalah `HASIL: LULUS`. Nilai
`ing Windows` dan `media kasedhiya` memang dapat berbeda menurut
platform dan apakah ffmpeg terpasang.
