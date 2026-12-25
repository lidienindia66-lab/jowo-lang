# 28 — Async inti (bebarengan) v0.26.0

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


Async adalah milik **inti Jowo**, bukan Laras. Laras hanya
framework yang memakai runtime ini. Program async bisa ditulis
tanpa `nganggo laras`, dan sejak v0.26.0 berjalan di **backend
asli** (bukan hanya oracle Rust).

## Contoh paling kecil

```jowo
bebarengan upomo turu_banjur(suwene: utuh, nilai: utuh) -> utuh:
    ngenteni turu_milidhetik(suwene)
    mbalekake nilai

bebarengan upomo utama_async() -> utuh:
    iki g1 = wiwit_gaweyan(turu_banjur(250, 1))
    iki g2 = wiwit_gaweyan(turu_banjur(250, 2))
    iki total = 0
    cocogake ngenteni g1:
        Kasil(n): total = total + n
        Kliru(e): nulis e
    cocogake ngenteni g2:
        Kasil(n): total = total + n
        Kliru(e): nulis e
    mbalekake total

nulis lakokake_bebarengan(utama_async())
```

Dua turu 250 ms berjalan bersamaan, jadi totalnya sekitar
250 ms, bukan 500 ms.

## Cara kerja

- Satu ulir kooperatif per proses. Ini **bukan** multithread:
  tugas bergantian hanya di titik `ngenteni`.
- Tiap tugas berjalan di stack fiber sendiri (512 KiB virtual,
  dengan guard page di Linux). Variabel lokal dan `Pungkasan`
  (drop) tetap berjalan seperti fungsi biasa.
- Antrean siap FIFO, timer di heap, fd TCP menunggu lewat
  epoll di Linux (poll sebagai cadangan).
- Batas tugas hidup 65536; pool stack sampai 64.

## Keluaran `nulis` atomik per baris (keputusan v0.37.0)

Satu pernyataan `nulis` tidak pernah disisipi keluaran tugas
lain di tengah baris. Semua isiannya dievaluasi lebih dulu
dari kiri ke kanan — termasuk `ngenteni` di dalamnya — lalu
digabung dengan spasi dan baris baru menjadi satu tulisan
dan ditulis sekali. Jadi:

```jowo
nulis "total", ngenteni utama(tampa)
```

tidak lagi mengeluarkan `total ` lebih dulu lalu membiarkan
baris tugas lain menyisip sebelum angkanya; keluaran tugas
lain yang berjalan selama `ngenteni` muncul utuh sebelum
baris `total 42`. Urutan antarbaris dari tugas yang berjalan
bersamaan tetap tidak ditentukan (siapa sampai di `nulis`
lebih dulu, dia yang keluar lebih dulu), tetapi tiap baris
utuh. Akibat lain yang disengaja: efek samping evaluasi
isian (termasuk `nulis` di dalam upomo yang dipanggil)
selalu muncul sebelum baris `nulis` itu sendiri, sama
seperti argumen `print`/`println!` dievaluasi sebelum
dicetak.

## API inti

| API | Arti |
|---|---|
| `lakokake_bebarengan(tembe)` | jalankan executor sampai tembe akar selesai |
| `wiwit_gaweyan(tembe)` | mulai tugas, hasil `gaweyan<T>` |
| `batalake_gaweyan(g)` | tandai batal; berhenti di `ngenteni` berikutnya |
| `turu_milidhetik(ms)` | tembe tidur |
| `ngalah_sedhela()` | serahkan giliran ke tugas lain |
| `wates_wektu(tembe, ms)` | `Ana(hasil)` atau `OraAna` sesudah tenggat |
| `gawe_saluran<T>()` | pasangan `pangirim<T>`/`panampa<T>` |
| `kirim_saluran`/`tampa_bebarengan`/`tutup_pangirim`/`tutup_panampa` | saluran tak terbatas, banyak pengirim/penerima |
| `ngrungokake_bebarengan`/`nampa_bebarengan`/`waca_bebarengan`/`kirim_bebarengan`/`tutup_bebarengan`/`port_pangrungu` | TCP nonblocking |
| `sambung_bebarengan(alamat, port)` | sambung TCP async |
| `gabung_kabeh(dhaptar<tembe<T>>)` | semua hasil, urutan masukan |
| `balapan(dhaptar<tembe<T>>)` | pemenang pertama, sisanya dibatalkan |
| `jadwal_saben(ms, tugas)` | ulangi tugas async tiap interval |
| `gawe_bareng`/`waca_bareng`/`pasang_bareng`/`owahi_bareng` | nilai bersama satu ulir |
| `gawe_atom`/`waca_atom`/`pasang_atom`/`tambah_atom`/`ganti_atom`/`ganti_yen_atom` | atom utuh |

## Batal, timeout, panik

- Batal dan timeout menandai tugas, membangunkannya, dan
  `ngenteni` berikutnya melempar trap khusus. Lokal tugas
  dibersihkan tepat sekali dengan urutan drop biasa.
- Panik tugas menjadi `Kliru("gaweyan panik: ...")` untuk
  `gaweyan`; panik akar diteruskan.
- Deadlock (semua tugas parkir tanpa timer/fd) berhenti dengan
  pesan deadlock yang jelas, bukan diam selamanya.

## Batas jujur v0.26.0

- Satu ulir kooperatif: kode yang memblokir tetap memblokir
  executor. Tidak ada preemption.
- Cara async di dalam `nglakoni` (`bebarengan upomo` sebagai
  cara) belum didukung parser.
- `tampa_saluran` sinkron di luar executor yang kosong tetapi
  pengirim masih ada menghasilkan panik deadlock jelas di
  backend asli satu ulir (oracle Rust memblokir).
- Oracle Rust `sambung_bebarengan` memakai connect yang
  memblokir pada poll pertama; backend asli nonblocking.
- Bukti v0.26.0 tahap ini: VM Linux x86_64, qemu aarch64, dan
  Wine. HP Redmi A5/PC Windows belum dibuktikan.
- Pengukuran async inti dipisah dari pengukuran Laras.

## Pangolah web bebarengan (tahap 2)

Runtime async milik inti bahasa/runtime/modul web-layanan-data.
Laras hanya framework di atasnya: pangolah bebarengan bisa
dipakai tanpa `nganggo laras`, dan Laras tidak punya scheduler
sendiri. Contoh lengkap: `contoh-web-async/utama.jowo`.

Satu reactor per proses worker menggabungkan epoll Linux
(poll/WSAPoll di Windows, bukan IOCP) dengan scheduler fiber
inti yang sama. Pangolah bebarengan yang menunggu timer, fd,
saluran, atau TCP async menyerahkan worker ke sambungan lain;
tidak ada ulir/proses per permintaan.

### API satu per satu

| API | Arti |
|---|---|
| `web.rute_jupuk_bebarengan(pola, pangolah)` | rute GET pangolah `bebarengan upomo` |
| `web.rute_kirim_bebarengan(pola, pangolah)` | rute POST pangolah bebarengan |
| `web.rute_dalan_bebarengan(cara, pola, pangolah)` | rute cara apa pun (`"PUT"` dll.) |
| `web.http_layani_bebarengan(port, pangolah)` | pangolah mentah bebarengan |
| `web.http_layani_alamat_bebarengan(alamat, port, pangolah)` | pangolah mentah di alamat tertentu |
| `web.http_atur_wates_handler(detik)` | batas waktu pangolah bebarengan; 0 = mati (bawaan), 1..86400 |

Pangolah bebarengan berbentuk
`bebarengan upomo nangani(klien: sambungan, p: panjaluk) -> kosong`.
Hansip menolak pangolah sinkron untuk rute bebarengan dengan
pesan jelas. Di dalam pangolah boleh `ngenteni` timer, saluran,
TCP async, dan `wiwit_gaweyan`; `web.rute_isi_dalan(p, "id")`
tetap benar sesudah `ngenteni` karena pola rute disimpan
sebagai konteks tugas, bukan global.

### Semantik

- Satu pangolah aktif per sambungan. Keep-alive dan pipelining
  HTTP/1.1 berurutan: permintaan berikutnya dibuffer dan baru
  diolah sesudah respons sebelumnya selesai.
- HTTP/2: pangolah bebarengan berjalan di atas transport yang
  sama, tetapi satu pangolah aktif per sambungan; stream lain
  pada sambungan yang sama antre, sambungan lain tetap jalan.
- TLS: pangolah bebarengan di atas sambungan TLS yang sudah
  jadi; jabat tangan accept tetap jalur lama.
- WebSocket: `waca_pesen` di dalam pangolah bebarengan parkir
  fiber menunggu frame; di pangolah sinkron tetap memblokir
  worker sampai pesan datang atau batas 300 detik.
- Berkas statis/sendfile dan antrean tulis 4 MiB tetap
  nonblocking dengan backpressure; pangolah bebarengan yang
  menulis melebihi antrean parkir fiber, bukan memblokir
  worker.
- Panik pangolah bebarengan menjadi respons 500 dan dicatat ke
  stderr; server dan tugas lain tetap hidup. Pangolah yang
  kembali tanpa mengirim apa-apa juga 500.
- Klien putus saat pangolah menunggu: tugas dibatalkan di titik
  `ngenteni` berikutnya, sambungan dibersihkan, metrik/log
  memakai 499, server tetap melayani.
- Batas waktu pangolah (`http_atur_wates_handler`): tugas
  dibatalkan, respons 504 bila belum terkirim, sambungan
  ditutup. Hanya pangolah bebarengan yang bisa dibatalkan.
- Batas sambungan/tugas/memori dan 503 + `Retry-After` lama
  tetap berlaku; tugas hidup penuh (65000) menjawab 503.
- Shutdown SIGINT/SIGTERM mengikuti perilaku lama; pangolah
  bebarengan yang masih parkir sesudah masa tenggang
  dibatalkan dan didrain terbatas, tidak menggantung.
- Pangolah sinkron lama tetap jalan persis. Bila dicampur,
  pangolah sinkron yang memblokir tetap memblokir worker-nya;
  rute bebarengan di worker yang sama ikut menunggu selama
  pangolah sinkron itu berjalan.
- `web.rute_lakokake(klien, p)` mengembalikan 1 bila rute
  bebarengan sedang berjalan sebagai tugas (pending); yang
  memanggil tidak boleh mengirim respons lain untuk permintaan
  itu. Kode 0 = terkirim, kode HTTP lain = galat belum terkirim.

### Bukti tahap 2

Uji `uji/web_async_e2e.py` (backend asli, 1 worker, loopback
VM): halo cepat selesai jauh sebelum pangolah alon 200 ms,
50 sambungan alon 50 ms selesai paralel, keep-alive dan
pipelining berurutan, panik menjadi 500, klien putus dibersihkan,
isian dalan benar sesudah `ngenteni`, batas pangolah menjadi
504, dan Hansip menolak pangolah sinkron. Ini bukti VM saja;
HP Redmi A5/PC/internet publik belum dibuktikan.

## Layanan/data bebarengan (tahap 3)

API di bawah ini milik modul inti `layanan` (dan `web` untuk
template), bisa dipakai dari pangolah web bebarengan dan
program async biasa tanpa `nganggo laras`. Laras hanya
framework yang nanti memakainya (tahap 4); fondasi tidak
mengenal nama/kunci khusus Laras. Semua upomo
`bebarengan` dipanggil dengan `ngenteni`. Satu ulir
kooperatif per worker tetap berlaku: yang menunggu soket
parkir fiber, yang FFI/CPU sinkron tetap memblokir executor
selama berjalan dan dinyatakan apa adanya di tabel.

| API | Parkir atau sinkron jujur |
|---|---|
| `layanan.gawe_kolam(wates)` + `jupuk_kolam_bebarengan(salinan(kolam), wates_ms)` + `balekake_kolam(kolam)` | Kolam/semaphore terbatas 1..1024. Menunggu giliran parkir fiber; `wates_ms` 0 = tanpa batas, selain itu timeout menjadi `Kliru`. Batal/timeout saat parkir tidak menghilangkan giliran. `balekake_kolam` mengembalikan `salah` bila tidak ada giliran terpakai. Salinan kolam berbagi keadaan yang sama. |
| `layanan.http_kirim_bebarengan(cara, url, sirah, isi, jinis_isi, wates_ms)` → `WangsulanHttp { kode, isi, sirah }` | Sambung nonblocking, jabat tangan TLS (Linux/OpenSSL), kirim, dan baca parkir fiber di fd. `wates_ms` 100..600000 adalah tenggat utuh; timeout/batal menutup soket bersih. https selalu TLS terverifikasi, http hanya loopback, alihan tidak diikuti, isi UTF-8. Hasil tidak bergantung keadaan `*_pungkasan`, aman banyak panggilan bersamaan. DNS nama inang (`getaddrinfo`) tetap memblokir executor sesaat; literal IP/localhost tanpa DNS. Windows: jabat tangan Schannel tetap memblokir. |
| `layanan.pg_jupuk_sambungan_bebarengan(pool, wates_ms)` | Checkout pool parkir fiber timer saat pool penuh; `wates_ms` 0 = batas pool. Sambungan baru (`PQconnectdb`, termasuk DNS di DSN) tetap sinkron. |
| `layanan.pg_takon_bebarengan` / `pg_lakokake_bebarengan(sambungan, prentah, isian, wates_ms)` | Query `PQsend*` nonblocking, menunggu soket libpq parkir fiber. Prepared transparan tetap jalan di luar transaksi. `wates_ms` 100..600000 tenggat klien: habis berarti prentah dibatalkan (`PQcancel`) dan dikuras, sambungan kembali bersih. Batal tugas sama. |
| `layanan.pg_takon_siyap_bebarengan` / `pg_lakokake_siyap_bebarengan(sambungan, jeneng, isian, wates_ms)` | Prepared eksplisit (`pg_siapake` dulu) lewat `PQsendQueryPrepared`, parkir fd, tenggat/batal sama seperti di atas. |
| `layanan.gawe_kolam_sqlite(jalur, wates)` + `takon_sqlite_bebarengan` / `lakokake_sqlite_bebarengan(salinan(kolam), prentah, isian, wates_ms)` | Menunggu giliran kolam parkir fiber; query FFI SQLite sendiri sinkron di ulir executor (memblokir selama query berjalan). Setiap query membuka/menutup panyimpen sendiri di atas pool internal per jalur. |
| `layanan.simpen_cache_bebarengan` / `jupuk_cache_bebarengan` / `busak_cache_bebarengan` | Cache bersama PostgreSQL parkir fd; cache bersama SQLite/memori selesai sinkron. |
| `layanan.simpen_cache_proses` / `jupuk_cache_proses` / `busak_cache_proses` (+ varian `_bebarengan`) | Cache memori proses eksplisit: selalu tabel hash proses ini, tidak pernah ke DB bersama, kunci 1..512 tanpa NUL, nilai ≤1 MiB, umur 1..2592000 detik. Untuk metadata panas yang boleh dibuat ulang; tiap worker prefork punya salinannya. |
| `layanan.siaran_websocket(pesen)` | Siaran umum: antre pesan ≤256 KiB ke semua sambungan WebSocket event hidup di proses ini, kembali cacah terantre. Tidak disimpan, tidak menyeberang worker. |
| `layanan.jupuk_kerja_bebarengan(jinis, sewa_detik, wates_ms)` | Menunggu kerja siap parkir fiber, dibangunkan `antre_kerja`/`gagal_kerja` di proses ini dan memeriksa lagi paling lama tiap 1 detik untuk kerja dari proses lain. `Kasil([])` bila batas habis; `wates_ms` 0 = periksa sekali. |
| `layanan.sandi_digawe_bebarengan` / `sandi_cocog_bebarengan` | Argon2id FFI/CPU sinkron: memblokir executor selama menghitung. Batasi dengan `Kolam` dan periksa `mlebu_dikunci` dulu. |
| `layanan.waca_berkas_bebarengan` / `nulis_berkas_bebarengan` | Berkas kecil sinkron di ulir executor; tidak ada pool proses tersembunyi. |
| `layanan.websocket_nyambung_bebarengan(url, wates_ms)` / `websocket_klien_waca_bebarengan(tandha, wates_ms)` | Sambung, TLS Linux, jabat tangan, dan baca pesan parkir fiber di fd. Batal saat menyambung menutup soket bersih; batal saat membaca membuat sambungan tidak pasti, tutup dengan `websocket_klien_tutup`. |
| `web.cithakan_teks(isi, data, jeneng)` / `web.cithakan_teks_oyod(isi, data, jeneng, oyod, csrf)` / `web.cithakan_berkas(jeneng, data, oyod, csrf)` | Mesin template tinggal di modul web. `skrip.cithakan`/`skrip.cithakan_teks` shim kompatibilitas dengan hasil sama. Render CPU sinkron. |
| `web.cithakan_kompile_teks(isi, jeneng)` / `web.cithakan_kompile_berkas(jeneng, oyod)` + `web.cithakan_render_rencana(&owah rencana, data, csrf)` / `web.cithakan_render_rencana_oyod(&owah rencana, data, oyod, csrf)` | Rencana render v0.27.0: urai + periksa konteks + kompile ekspresi sekali, render berkali-kali dengan data baru. `kompile_berkas` snapshot semua kalebu/komponen/rangka; render dengan oyod lain tidak memakai snapshot itu. Render tetap CPU sinkron, tanpa ngenteni di dalamnya. |
| `web.cithakan_render_cache(teks, jeneng, oyod, csrf, data, stamp, cache_lawas)` + `web.cithakan_rencana_dadi_tulisan(&rencana)` / `web.cithakan_rencana_saka_tulisan(serial)` | Cache rencana antar-permintaan v0.28.0: rencana diserialisasi inti menjadi tulisan kompak yang disimpan pemanggil di cache prosesnya (waktu itu modul impor belum punya keadaan global bertipe), terikat stamp isi pemanggil. Render berikutnya melewati urai simpul + kompile ekspresi; data/CSRF tidak ikut cache, kompile gagal jatuh ke render teks semantik lama. Sejak v0.29.0 Laras memakai cache bertipe di bawah; API serial ini tetap untuk kompatibilitas pemanggil yang menyimpan cache sendiri. Serial format cache tepercaya, bukan masukan tak tepercaya. |
| `web.cithakan_render_cache_typed(teks, jeneng, oyod, csrf, data, stamp)` + pembantu `web.cithakan_kompile_*` | Cache rencana bertipe inti v0.29.0: rencana bertipe disimpan inti sendiri di global modul privat (`wadah dhaptar<T> = []`, bab 27 §18), terikat nama + stamp pemanggil, batas 128 entri/8 MiB FIFO. Render dari pinjaman rencana tanpa deserialisasi dan tanpa mengubah rencana bersama; data/CSRF per permintaan, kompile gagal jatuh ke render teks semantik lama dengan entri negatif. Pembantu `cithakan_kompile_jupuk_kunci/_indeks`, `_tampil_isi/_atribut/_alamat/_mentah`, `_bener`, `_itung`, `_bandhing` untuk generator template terkompile (`jowo laras bangun`). Render tetap CPU sinkron tanpa `ngenteni` di dalamnya, jadi di pangolah bebarengan ia memblokir executor selama render berjalan. |
| `layanan.takon_panyimpen_typed_bebarengan` / `lakokake_panyimpen_typed_bebarengan(db, prentah, isian)` dan `layanan.pg_takon_typed_bebarengan` / `pg_lakokake_typed_bebarengan(sambungan, prentah, isian, [jinis_kolom,] wates_ms)` | Query berparameter bertipe v0.29.0 (isian `dhaptar<json>` skalar, hasil baris `dhaptar<dhaptar<json>>` bertipe; `lakokake_*` hasil cacah baris kena). PostgreSQL parkir fiber di soket libpq dengan tenggat klien `wates_ms` 100..600000 yang membatalkan perintah; SQLite bentuk bebarengan jatuh sinkron (FFI di ulir executor selama query berjalan, sama seperti `takon_sqlite_bebarengan`). Pecahan NaN/tanpa wates dan json daftar/objek ditolak jelas sebelum perintah berjalan. Varian sinkronnya (`takon_panyimpen_typed`, `pg_takon_typed`, dan kawan-kawannya) bisa dipakai tanpa Laras; rincian bab 27 §18. |

API sinkron lama yang dipanggil di dalam tugas bebarengan
juga kooperatif sejauh menunggu soket: `http_kirim`,
`pg_takon`/`pg_lakokake`/`pg_takon_siyap_asil`, checkout
pool PostgreSQL, cache/sesi/antrean bersama PostgreSQL, dan
WebSocket klien parkir fiber; di luar tugas perilakunya
persis lama. Sesi tidak punya varian `_bebarengan` tersendiri
karena menerima `panjaluk`; operasi bersamanya mengikuti
jalur di atas. Surat: belum ada klien SMTP sungguhan di
fondasi (Laras memakai catatan/HTTP), jadi tidak ada SMTP
async yang dikarang; surat HTTP bisa memakai klien HTTP
bebarengan di tahap 4.

Contoh tanpa Laras: `contoh-layanan-async/utama.jowo`
(rute upstream lambat, SQLite, halo; port dari sakubeng
`PORT`). Uji: `uji/layanan_async_e2e.py` — 20 upstream
100 ms dari 1 worker selesai paralel (terukur ±0,11 detik,
serial 2 detik) dan halo tetap cepat, timeout klien bersih,
SQLite pangolah bersamaan benar, kolam timeout, cache proses
kedaluwarsa, template web sama dengan shim skrip, antrean
kerja dibangunkan, WebSocket klien gema, PostgreSQL
`pg_sleep` paralel + prepared + timeout membatalkan +
checkout timeout (dilewati jelas bila server/libpq tidak
ada). Bukti VM loopback saja; HP Redmi A5/PC
Windows/internet publik belum dibuktikan. Windows memakai
poll/WSAPoll, bukan IOCP; TLS klien Schannel dan DNS
`getaddrinfo` tetap memblokir executor.

## Laras sebagai konsumen (tahap 4)

Laras hanya framework di atas inti ini; ia tidak punya
scheduler/runtime sendiri dan tidak menjadi syarat memakai
async (contoh tanpa Laras tetap jalan seperti tahap 1–3).
Rute/model/auth/antrean Laras varian `_bebarengan` memakai
API inti yang sama seperti aplikasi lain — rinciannya di
`dokumentasi/27-laras.md` bab 16. Fondasi tidak tahu kunci
atau nama khusus Laras. Sejak v0.29.0 model Laras varian
bebarengan juga memakai query bertipe layanan di atas, dan
template terkompile/cache rencana bertipe Laras (bab 27 §18)
adalah render CPU sinkron: tidak ada scheduler Laras dan
tidak ada titik `ngenteni` di dalam render.

Satu API fondasi umum baru di tahap ini:
`layanan.jupuk_busak_cache(kunci)` dan
`layanan.jupuk_busak_cache_bebarengan(kunci)` — ambil lalu
hapus satu nilai cache secara atomik (satu perintah
`DELETE ... RETURNING` di penyimpanan bersama
SQLite/PostgreSQL; tanpa titik `ngenteni` di memori).
Berguna untuk pesan sekali (flash) dan pola ambil-sekali
lainnya supaya dua permintaan bersamaan tidak membaca
nilai yang sama.

Bukti tahap 4: `uji/laras_async_e2e.py` (VM loopback) —
pangolah Laras alon 200 ms tidak menahan halo di 1 worker,
30 pangolah 50 ms paralel ±0,06 detik, CRUD model async
bersamaan benar, dua sesi tidak tertukar flash/sesi, job
async diproses worker, contoh glowing bangun+mlaku hidup
sampai SIGINT. HP/PC Windows/internet publik belum
dibuktikan.
