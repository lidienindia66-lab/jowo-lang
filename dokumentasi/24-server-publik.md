# 24 — Fondasi server publik (v0.21.0)

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


Bab ini menjelaskan satu per satu fondasi server publik Jowo
v0.21.0: apa yang berubah, cara mengaturnya, angka uji bebannya,
dan keterbatasannya. Dokumentasi bahasa Indonesia; sintaks, kode,
dan keluaran tetap bahasa Jawa.

Contoh yang benar-benar jalan ada di `contoh-server-publik/`:

```bash
cd contoh-server-publik
jowo utama.jowo
# buka http://127.0.0.1:8765/
```

Berhenti dengan Ctrl-C. Alamat dan port bisa diganti dari
lingkungan, misalnya `JOWO_ALAMAT=::1 JOWO_PORT=9000 jowo utama.jowo`.

## 1. Apa yang berubah dari v0.20.0

Sebelum v0.21.0 server backend asli memakai `poll` satu ulir,
batas keras 512 sambungan, pangolah yang memblokir menahan
sambungan lain, dan alamat hanya IPv4/`localhost`.

Sejak v0.21.0, di Linux:

- **Epoll + soket nonblocking.** Satu worker melayani ribuan
  sambungan meneng tanpa satu ulir per sambungan.
- **Worker banyak inti.** Proses worker terpisah (prefork)
  berbagi port yang sama lewat `SO_REUSEPORT`. Pangolah lambat
  hanya menahan worker-nya sendiri.
- **Batas sambungan sampai 10.000** per worker, bisa diatur.
  Penuh berarti 503 + `Retry-After`, bukan macet.
- **DNS dan IPv6 nyata** untuk alamat dengar dan sambung:
  IPv4, IPv6 (`::1`, `::`), `localhost`, dan nama inang.
- **Antrean tulis terbatas (backpressure).** Klien lambat tidak
  menahan klien cepat; pangolah yang menulis terlalu banyak
  tertahan sampai antrean surut.
- **Berkas statis sendfile** di Linux polos: berkas tidak dimuat
  utuh ke memori. TLS/Windows membaca potongan 32 KiB.
- **Wangsulan mili (streaming chunked)** baru: kirim potongan
  demi potongan tanpa menunggu seluruh isi selesai dibuat.
- **Mandheg rapi, health/readiness, metrik, dan log JSON**
  yang sudah ada dipertahankan, termasuk saat worker banyak.

Kode web lama tetap jalan tanpa diubah. Bawaan tetap 1 worker
dan 64 sambungan, jadi perilaku lama tidak berubah diam-diam;
server publik menyalakan pengaturannya sendiri seperti contoh.

## 2. Mengatur worker

```jowo
nganggo web

iki siyap = web.http_atur_worker(0)
```

- `0` berarti cacah inti CPU (dijepit 1..64).
- `1..64` berarti jumlah worker tetap.
- Di atas 64 ditolak (`salah`).
- Bawaan `1`: tanpa cabang proses, seperti dulu.
- `web.http_cacah_worker()` membaca nilai terpasang.
- Di Windows worker lebih dari 1 **ditolak jujur** (`salah`,
  termasuk `0` bila intinya lebih dari 1) dan server tetap jalan
  1 worker. Windows belum memakai IOCP; jalurnya WSAPoll.

Yang perlu diketahui tentang worker:

- Tiap worker punya epoll, tabel sambungan, metrik, log, batas
  per-IP, dan sesi memori **sendiri-sendiri**. Angka metrik yang
  dibaca dari satu panjaluk adalah angka worker yang melayani
  panjaluk itu.
- Sesi berkas/SQLite tetap bersama antarworker.
- Kahanan dalam proses yang dibuat sebelum `rute_mlaku` (rute,
  konfigurasi) diwarisi worker. Koneksi basis data yang sudah
  terbuka ikut terwarisi: jangan membuka koneksi bersama sebelum
  melayani bila tidak aman antarproses; buka di dalam pangolah
  atau pakai pool per worker.
- Pembagian sambungan ke worker menurut hash alamat: pangolah
  lambat tidak menahan worker lain, tetapi satu panjaluk cepat
  bisa kebetulan kena worker yang sedang sibuk. Jaminannya
  distribusi pada banyak panjaluk, bukan per panjaluk.
- Induk mengawasi worker: worker yang mati tak terduga dimulai
  ulang (maks 10 kali per menit, sesudah itu induk keluar
  galat). SIGINT/SIGTERM diteruskan ke semua worker, panjaluk
  yang lagi jalan dirampungkan (draining), lalu proses keluar 0.
  Sambungan baru saat draining tidak dilayani; yang kebetulan
  masuk backlog worker sibuk ditolak sesudah pangolah rampung.

## 3. Mengatur batas sambungan

```jowo
iki a = web.http_atur_sambungan_akeh(10000)
iki b = web.rute_atur_wates(10000, 1000000)
```

- `http_atur_sambungan_akeh(n)`: `1..10000`, bawaan 64, per
  worker. Di luar itu ditolak.
- Server menaikkan batas fd proses (`RLIMIT_NOFILE`) sampai
  batas keras sistem. Bila fd tetap kurang dari kebutuhan,
  sambungan efektif dibatasi fd yang ada dan log awal menyebut
  angka efektifnya; selebihnya ditolak 503 rapi.
- `rute_atur_wates(bebarengan, laju)`: batas per alamat IP.
  Bawaan bebarengan hanya **16** — server publik di belakang
  NAT wajib menaikkannya sendiri seperti contoh, tetapi jangan
  tanpa batas. Batas ini per worker.
- Penuh (batas sambungan atau per-IP) menjawab 503/429 dengan
  `Retry-After` dan tercatat di metrik, bukan menggantung.

## 4. Alamat IPv4, IPv6, dan nama inang

Alamat dengar dan sambung menerima:

- IPv4: `127.0.0.1`, `0.0.0.0` (semua IPv4).
- IPv6: `::1`, `::` (semua, dual-stack), alamat eksplisit,
  tanda kurung `[]` boleh.
- `localhost` dan nama inang lain: dirampungake lewat
  `/etc/hosts` lalu DNS (A dan AAAA) di Linux, `getaddrinfo`
  di Windows. Menyambung mencoba alamat bergiliran; mendengar
  memakai alamat pertama hasil rampungan.

Jangan memakai `0.0.0.0` atau `::` sebelum siap membuka ke
jaringan. Untuk uji lokal pakai `127.0.0.1` atau `::1`.

Keterbatasan DNS: jawaban terpotong (TC) tidak diulang lewat
TCP, zona IPv6 `%eth0` ditolak, dan mendengar nama inang hanya
mengikat satu alamat pertama.

## 5. Timeout dan batas ukuran

Pengaturan lama tetap: `http_atur_wates_wektu(sirah, isi)`,
`http_atur_terus_sambung(panjaluk, meneng)`,
`http_atur_mandheg_rapi(detik)`, unggahan mili
`http_atur_unggahan(wadhah, wates)`.

Baru di v0.21.0:

```jowo
iki siyap = web.http_atur_wates_tulis(30)
```

- Batas tulis: antrean tulis yang tidak maju selama sekian
  detik menutup sambungan. Sah `1..3600`, bawaan 30, `0`
  ditolak.
- Antrean tulis per sambungan maks 4 MiB teks. Pangolah yang
  menulis melebihi itu tertahan (backpressure) sampai antrean
  turun; worker lain tetap jalan.
- Sirah panjaluk maks 16 KiB; isi memori 1 MiB, selebihnya
  unggahan mili ke berkas sementara sampai batas unggahan.
- Berkas statis maks 64 MiB (tetapan situs yang dipertahankan).
- Potongan streaming maks 1 MiB per panggilan.

Klien lambat membaca berkas besar tidak menahan klien cepat,
juga dengan 1 worker, karena kiriman diantrekan dan epoll
melayani yang lain. Pangolah yang sendiri memblokir lama
(misalnya `turu` atau hitungan berat) tetap menahan worker-nya;
itulah gunanya worker banyak.

## 6. Wangsulan mili (streaming chunked)

```jowo
fungsi mili(klien: sambungan, p: panjaluk):
    iki siyap = web.http_miwiti_wangsulan(klien, 200, "text/plain; charset=utf-8")
    yen siyap:
        kanggo i ing 1 nganti 5:
            iki _potongan = web.http_kirim_potongan(klien, "potongan " + dadi_tulisan(i) + "\n")
        iki _rampung = web.http_rampung_wangsulan(klien)
```

Aturannya:

- Satu wangsulan per panjaluk. Urutan salah — potongan sebelum
  miwiti, miwiti dua kali, wangsulan utuh sesudah miwiti —
  mengembalikan `salah` tanpa mengirim apa-apa.
- Kode sah 200..599 kecuali 204 dan 304.
- Potongan kosong mengembalikan `bener` dan bukan penutup.
- HEAD mengirim sirah saja; potongan dibuang dengan `bener`.
- Sesudah `rampung_wangsulan` bersih, keep-alive lanjut.
  Pangolah yang lupa merampungkan membuat sambungan ditutup
  sesudah antrean kosong.
- Hanya di dalam pangolah server; di luar itu `salah`.

## 7. HTTPS

HTTPS layanan (`layanan`) memakai putaran yang sama, jadi ikut
epoll, worker, DNS/IPv6, dan antrean tulis. Jabat tangan TLS
masih sinkron saat sambungan diterima dan menahan worker itu
sampai batas soketnya; worker lain tetap jalan. Sertifikat
masih disediakan sendiri; TLS otomatis (ACME) belum ada.

## 8. Angka uji beban v0.21.0

Semua angka **loopback VM Linux x86_64, 4 inti**, generator dan
server di mesin yang sama, bukan internet dan bukan HP.
Generator: `uji/beban_server_publik.py`; suite kebenaran:
`uji/server_publik_e2e.py` (29 kasus).

Sambungan bersamaan closed-loop, worker 4, panjaluk baru tiap
kali, 3 detik per tahap:

| Sambungan | Panjaluk/detik | p50 | p95 | p99 | Galat | RSS server | fd server |
|---|---|---|---|---|---|---|---|
| 100 | 6.423 | 6,5 ms | 67,7 ms | 73,0 ms | 0,7% | 3,3 MiB | 132 |
| 500 | 7.048 | 82,8 ms | 115,8 ms | 189,0 ms | 0 | 3,9 MiB | 532 |
| 1.000 | 6.985 | 109,7 ms | 278,0 ms | 355,9 ms | 0 | 5,1 MiB | 1.032 |
| 2.000 | 6.265 | 280,0 ms | 577,5 ms | 710,7 ms | 0 | 7,6 MiB | 2.032 |
| 4.000 | 4.999 | 602,7 ms | 1.376,9 ms | 1.556,0 ms | 0 | 12,5 MiB | 4.032 |

Latensi besar karena closed-loop: semua sambungan menuntut
terus-menerus di 4 inti yang juga menjalankan generator.
Tahap 7.000 mentok di fd generator sendiri (batas keras VM
4096), bukan server; itu dicatat apa adanya.

10.000 sambungan **meneng** bersamaan dibuktikan dengan
generator 4 proses × 2.500 soket ke contoh server publik
(worker 4, batas 10.000): fd server total 10.032, RSS total
10,3 MiB, health tetap menjawab, mandheg rapi keluar 0.
Itu sambungan meneng loopback, bukan 10.000 panjaluk aktif
dan bukan internet publik.

Soak terbatas 60 detik, 200 sambungan, worker 4: 132.720
panjaluk semua 200, galat 0, RSS puncak total 58,6 MiB
(plateau tabel per worker, bukan tumbuh terus), fd puncak 194.

Mode lain (worker 4, 3 detik): keep-alive 500 sambungan
6.137 panjaluk/detik galat 0; berkas statis 256 KiB 200
sambungan 2.320 panjaluk/detik atau 580 MiB/detik lewat
sendfile loopback; pangolah lambat 50 ms 200 sambungan tetap
galat 0; klien lambat 100 sambungan semua rampung galat 0.

## 9. Prasyarat deploy dan keterbatasan

Fondasi ini siap diuji sebagai server sungguhan kecil-menengah,
tetapi belum berarti aman dibuka ke internet begitu saja:

- Jalankan di belakang proxy tepercaya (misalnya Caddy/Nginx)
  untuk TLS publik, atau sediakan sertifikat sendiri untuk
  HTTPS layanan. TLS otomatis ACME belum ada.
- HTTP/2 belum ada. Sesi bersama antarproses belum ada (sesi
  memori per worker). Load balancer dan operasi banyak mesin
  belum ada. Soak berhari-hari belum dibuktikan.
- Atur batas per-IP, batas sambungan, dan timeout sesuai
  kebutuhan; bawaan memang kecil dan aman untuk lokal.
- Pastikan batas fd sistem cukup (`ulimit -n`); server hanya
  bisa menaikkan sampai batas keras.
- Bukti v0.21.0 baru VM Linux x86_64 loopback, qemu-aarch64,
  dan Wine. HP Ubuntu/Debian ARM64, PC Windows, dan
  internet publik belum terbukti untuk versi ini.
- Windows: 1 worker, WSAPoll, tanpa epoll/sendfile/IOCP.
  Worker banyak adalah Linux saja di rilis ini.
- Mode scripting web belum dimulai; itu antrean
  sesudah tahap server publik.
