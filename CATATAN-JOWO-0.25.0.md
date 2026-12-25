# Catatan Jowo v0.25.0 — performa jalur panas, pool socket, situs publik glowing

> **Arsip historis rilis ini.** Angka dan sebutan di
> dalamnya catatan masa itu, bukan petunjuk atau klaim
> untuk Jowo sekarang. Keadaan sekarang ada di README.md.

Rilis optimasi sesudah v0.24.0 (Laras + pool mailbox). Target
pengguna: pool halaman persisten + framework Laras ala Laravel
Rust, secepat Rust, untuk proyek besar. **Belum secepat Rust** —
angka jujurnya di bawah — tetapi selisihnya menyempit banyak dan
tiga bug HP v0.24.0 diperbaiki.

## Perbaikan bug HP (prioritas)

1. **`jowo laras mlaku` menjawab `prentah ora dikenal: --oyod`.**
   Akar: CLI meneruskan bendera internal `--oyod/--port/--dev/
   --produksi` ke binari aplikasi, tetapi framework tidak
   menguraikannya. Sekarang bendera internal diurai framework
   sendiri, URL hanya dicetak sesudah server siap bind, port
   sibuk = galat jelas tanpa URL, `jowo laras bantuan` ada.
2. **Tambah karyawan sesudah login 403.** Jalur persisnya tidak
   ter-reproduksi di VM; jalur rapuhnya dihilangkan: token
   formulir double-submit stabil (tidak bergantung simpan DB
   saat render), dirotasi saat login, Origin alias loopback
   (`localhost` vs `127.0.0.1`) diterima, semua 403 menyebut
   sebab tanpa membocorkan secret.
3. **Login berhasil menampilkan JSON.** POST formulir browser
   sekarang 303 ke `/dashboard` (atau tujuan `bali` lokal aman),
   gagal kembali ke formulir HTML; API/JSON eksplisit tetap JSON.
   Logout formulir 303 ke beranda publik.

## Performa

Profil jalur panas (strace): per panjaluk tepat 1 read, 1 write,
1 epoll_wait — syscall sudah minimal; bottleneck CPU user
(alokasi/salinan/panggilan fungsi). Perbaikan:

- Parser HTTP in-place/SWAR, buffer panjaluk per sambungan
  dipertahankan, hash rute persis 128 entri (first-match tetap),
  templat sirah wangsulan ter-cache, kirim langsung satu write
  tanpa segmen antrean untuk wangsulan kecil. CPU server per
  panjaluk turun ±44% pada A/B 1 worker.
- Laras: metadata rute/model/middleware/validasi/konfig/template
  di cache hash memori proses, dispatch hash, tanpa urai JSON
  berkas kahanan per panjaluk.
- DB: pool PostgreSQL persisten per proses (maks 8) + prepared
  statement transparan, cache statement SQLite 512, insert
  `RETURNING id`, pagination satu query, eager anti-N+1 tetap.
- Pool scripting **socket loopback terauth token** menggantikan
  mailbox berkas: bawaan `pool_urip=urip`,
  `pool_saben_kaca=2`, `pool_total=4` per worker. Lebih cepat
  dari spawn, RSS total sekitar dua kali spawn; di HP RAM kecil
  `pool_urip=mati` tetap sah.

Benchmark adil loopback VM sama, 4 worker, 20 sambungan
keep-alive, isi identik, pemanasan 1 dtk + ukur 5 dtk, 0 galat:

| Skenario | Jowo v0.24.0 | Jowo v0.25.0 | Laravel Rust 0.4.0 | Axum |
|---|---:|---:|---:|---:|
| halo | 4.663 | 10.170 | 17.839 | 27.863 |
| JSON | 5.517 | 10.074 | 19.096 | 27.742 |
| kaca | — | 7.725 | 16.465 | 24.965 |
| sesi | — | 8.126 | — | 24.106 |
| DB SQLite | 3.475 | 6.391 | — | 22.780 |
| skrip halo (pool) | ±19 (mailbox) | 389 | — | — |

Selisih halo: ±6x di bawah Axum dan ±3,3x di bawah Laravel Rust
di v0.24.0 menjadi **±2,7x Axum dan ±1,8x Laravel Rust** di
v0.25.0. RSS Jowo 27,7–57,9 MiB (5 proses) lawan Axum 6,6–8,9
MiB dan Laravel Rust 36,8–40,5 MiB. Penyebab tersisa: handler
sinkron per worker proses (belum runtime async setara Tokio),
alokasi tulisan/dhaptar per panjaluk, belum writev (wangsulan
sudah satu write), RSS pool skrip. p99 Jowo ±61 ms pada VM
terkuota ini (throttling), p50 halo 0,64 ms.

## Laras lain

- CSRF tamu double-submit untuk rute web tamu + mlebu/dhaftar/
  setel-sandi/tebus; klien JSON GET kaca mlebu dulu.
- Rahasia TOTP terenkripsi `enk1:` bila `LARAS_KUNCI_TOTP`/
  `LARAS_KUNCI` dipasang; tanpa kunci teks biasa demi kompatibel.
- Siaran WebSocket push seproses; multi-worker polling cadangan.
- Proxy tepercaya `proxy_tepercaya`/`LARAS_PROXY_TEPERCAYA`
  (CIDR koma): hanya dari proxy itu X-Forwarded-* dipercaya.
- Contoh `contoh-laras` menjadi situs publik glowing: beranda
  hero/fitur/statistik nyata DB, `/fitur`, `/babagan`, SEO/
  OpenGraph/favicon/robots/sitemap, dashboard admin, CRUD
  karyawan/departemen, produksi menolak sandi demo/secret
  kosong, `deploy/` systemd/Docker/Nginx/Caddy/HAProxy (belum
  terverifikasi VPS sungguhan). Scaffold `jowo laras gawe`
  bertema glowing; login/daftar/404/500 glowing.

## Batas jujur

- Belum secepat Rust; belum runtime async setara Tokio.
- Timeout job masih kooperatif; SMTP belum ada; push WebSocket
  multi-worker belum ada; metadata antarproses berukuran sama
  bisa basi ≤30 detik; pool bukan sandbox dan RSS-nya besar.
- Bukti VM x86_64 loopback + bootstrap byte-identik. HP ARM64,
  PC Windows, internet publik, Let's Encrypt produksi,
  VPS/Docker/proxy sungguhan belum terbukti rilis ini.
