# Catatan rilis Jowo v0.21.0 — fondasi server publik

Jowo v0.21.0 adalah tahap **fondasi server publik** di atas
v0.20.0 (57 kata aktif/kontekstual + 0 cadangan tetap, IDE Hitam
Perak performa v0.19.1 tetap). Backend asli Linux tidak lagi
`poll` satu ulir berbatas 512: sekarang epoll + nonblocking,
worker proses banyak inti, batas sambungan 10.000, DNS/IPv6
nyata, backpressure, sendfile, dan wangsulan mili chunked.
Kode web lama tetap jalan; bawaan tetap 1 worker, 64 sambungan,
16 sambungan per IP.

Penjelasan satu per satu, contoh, angka beban, dan prasyarat
deploy ada di `dokumentasi/24-server-publik.md`. Contoh yang
jalan: `contoh-server-publik/utama.jowo`.

## Yang baru

- **Epoll Linux + soket nonblocking** (level-triggered,
  `accept4` NONBLOCK|CLOEXEC) untuk backend asli. Antrean tulis
  per sambungan berupa segmen teks/sendfile/baca-potongan,
  maks 4 MiB teks; klien lambat tidak menahan klien cepat,
  penangan yang menulis melebihi antrean tertahan
  (backpressure). SIGPIPE diabaikan: klien pedhot jadi galat
  EPIPE, bukan membunuh worker.
- **Worker banyak inti**: `web.http_atur_worker(0)` = cacah
  inti, `1..64` tetap, bawaan 1, `web.http_cacah_worker()`
  membaca nilai. Worker adalah proses prefork berbagi port
  lewat `SO_REUSEPORT`, epoll sendiri-sendiri; penangan lambat
  hanya menahan worker-nya. Induk meneruskan SIGINT/SIGTERM,
  draining dengan tenggat lalu SIGKILL, memungut anak, memulai
  ulang worker mati tak terduga maks 10 kali/menit. HTTPS
  layanan ikut worker/epoll yang sama. Metrik/log/batas
  per-IP/sesi memori per worker; sesi berkas/SQLite bersama.
  Windows worker >1 ditolak jujur (`salah`); jalur Windows
  WSAPoll (terbukti Wine termasuk 100 fd), bukan IOCP.
- **Batas sambungan 1..10000** per worker
  (`http_atur_sambungan_akeh`, bawaan 64) dan per-IP bebarengan
  1..10000 (`rute_atur_wates`, bawaan 16). Tabel pegangan
  12288, klien 10000, per-IP hash 8192, transport layanan
  12288. Batas fd proses dinaikkan sampai batas keras sistem;
  bila fd kurang, sambungan efektif dibatasi dan dicatat di
  log awal. Penuh = 503 + `Retry-After` + metrik; fd habis saat
  accept ditolak rapi memakai fd cadangan.
- **DNS dan IPv6 nyata** untuk dengar/sambung: literal IPv4,
  IPv6 (`::1`, `::` dual-stack, `[]` boleh), `localhost`, nama
  inang lewat `/etc/hosts` + DNS UDP A/AAAA buatan sendiri di
  Linux (CNAME diikuti, id acak, validasi, batas waktu),
  `getaddrinfo` di Windows. Sambung mencoba maks 8 alamat,
  total maks 20 detik. Batas: jawaban DNS terpotong tidak
  diulang lewat TCP, zona `%eth0` ditolak, dengar nama inang
  mengikat alamat pertama.
- **Berkas statis sendfile** Linux polos sebagai deskriptor
  segmen (tidak dimuat utuh ke memori), fallback baca 32 KiB
  untuk TLS/Windows, HEAD benar, batas 64 MiB dipertahankan.
- **Wangsulan mili chunked**: `http_miwiti_wangsulan`,
  `http_kirim_potongan` (maks 1 MiB), `http_rampung_wangsulan`.
  Satu wangsulan per panjaluk, urutan salah mengembalikan
  `salah`, HEAD tanpa awak, lupa rampung menutup sambungan,
  rampung bersih mengizinkan keep-alive. Cermin Rust/oracle
  diselaraskan (batas 10000, streaming nyata, worker dicatat).
- **Timeout tulis** `http_atur_wates_tulis(detik)` 1..3600,
  bawaan 30: antrean tanpa kemajuan menutup sambungan.
  Timeout sirah/isi/meneng, unggahan mili, keep-alive, health/
  readiness, metrik, dan log JSON dipertahankan. Rute
  `dalan("HEAD", ...)` sekarang diterima.
- Perbaikan yang ketemu saat uji: unggahan mili >1 MiB macet
  karena field gunggung unggahan tertimpa dawa panyangga, dan
  slot pegangan tidak dibebaskan sehingga server menolak 503
  sesudah 12.288 sambungan; keduanya diperbaiki dan
  dibuktikan hash 4 MiB persis serta soak 60 detik 132.720
  panjaluk semua 200 galat 0.

## Angka beban (loopback VM, bukan internet/HP)

VM Linux x86_64 4 inti, generator dan server satu mesin,
worker 4, closed-loop panjaluk baru, 3 detik per tahap
(`uji/beban_server_publik.py`): 100 sambungan 6.423 rps,
500 → 7.048 rps, 1.000 → 6.985 rps, 2.000 → 6.265 rps,
4.000 → 4.999 rps, semua galat 0 kecuali tahap 100 sebesar
0,7%; RSS server 3,3–12,5 MiB. Tahap 7.000 mentok fd
generator sendiri (batas keras VM 4096). Keep-alive 500:
6.137 rps galat 0. Statis 256 KiB 200 sambungan: 2.320 rps /
580 MiB/detik sendfile loopback. Handler lambat dan klien
lambat galat 0.

10.000 sambungan **meneng** bersamaan dibuktikan generator
4 proses × 2.500 soket ke contoh server publik: fd server
total 10.032, RSS total 10,3 MiB, health menjawab, mandheg
rapi keluar 0. Itu bukan 10.000 panjaluk aktif dan bukan
internet publik.

## Bukti pengujian

- Suite baru `uji/server_publik_e2e.py`: pengaturan, IPv4,
  `::1`, `localhost`, hostname `/etc/hosts`, worker lambat vs
  cepat + kontrol worker=1, klien lambat statis, slowloris,
  penuh 503, keep-alive 200, streaming + galat urutan + HEAD,
  unggahan mili 4 MiB, SIGTERM draining, metrik/health, fuzz
  masukan rusak, fd tidak bocor, worker SIGKILL diganti.
- Primitif runtime 25/25 Linux x86_64 dan aarch64 qemu,
  strace membuktikan epoll/sendfile/SO_REUSEPORT/prlimit/DNS;
  PE Windows di Wine: IPv6 dual-stack, localhost, getaddrinfo,
  WSAPoll; epoll/sendfile/cabang mengembalikan jujur tidak ada.
- Bootstrap kompiler Jowo gen3=gen4 byte-identik VM Linux
  x86_64. Regresi web/situs/layanan/Hansip/kata17/modulo/
  contoh dan tahap-tahap dicatat di laporan rilis.
- Paket pola sebelumnya tanpa hex editor, `.deb`/source
  bahasa/source IDE terpisah, nama zip ber-versi, skrip
  `pasang-jowo-0.21.0.sh` dan `uji-jowo-0.21.0.sh` hanya
  untuk v0.21.0. Paket v0.20.0 tidak ditimpa.

## Batas jujur

- Bukti baru loopback VM Linux x86_64, qemu-aarch64, dan Wine.
  HP Ubuntu/Debian ARM64, PC Windows, dan internet
  publik belum terbukti untuk v0.21.0.
- Belum ada HTTP/2, TLS otomatis ACME, sesi bersama
  antarproses, keamanan publik lanjutan, load balancer/
  operasi banyak mesin, dan soak berhari-hari. Itu tahap
  server publik berikutnya.
- Jabat tangan TLS sinkron menahan worker itu; backpressure
  menahan worker penangan; hash SO_REUSEPORT bisa menabrak
  worker sibuk untuk satu panjaluk; sambungan baru saat
  draining bisa masuk backlog worker sibuk lalu ditolak
  sesudah penangan rampung (tidak dilayani).
- Windows: 1 worker, WSAPoll, tanpa epoll/sendfile/IOCP,
  tabel fd overlay 16384.
- `aset/` IDE tetap wajib di samping binari editor dan
  `pustaka/` wajib di samping `jowo` satu versi. HTML Windows
  tetap butuh WebView2 Runtime, tidak jalan tanpa WebView2 Runtime;
  native cadangan dipakai di sana.
- Mode scripting web ala PHP belum dimulai; antreannya
  sesudah tahap server publik.
