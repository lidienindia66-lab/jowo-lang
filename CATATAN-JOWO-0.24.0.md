# Catatan Rilis Jowo v0.24.0 — Framework Laras + Pool Scripting

> **Arsip historis rilis ini.** Angka dan sebutan di
> dalamnya catatan masa itu, bukan petunjuk atau klaim
> untuk Jowo sekarang. Keadaan sekarang ada di README.md.

Tanggal: 22 Desember 2026.

Pengguna meminta dua hal sekaligus: pool halaman persisten untuk
mode scripting ala PHP, dan framework khusus bernama **Laras**
ala Laravel Rust, dengan target secepat Rust dan layak proyek
besar. Laras adalah adaptasi konsep Laravel Rust (beta resmi
1 Desember 2026, di atas Axum + Tokio) secara idiomatik Jowo;
tidak ada kode sumber, teks dokumentasi, atau aset Laravel yang
disalin.

## Baru

- Modul utama kesebelas **`laras`** (`nganggo laras`): aplikasi
  satu binari persisten, rute web/API deklaratif makro
  `rute_jupuk!/kirim!/owahi!/busak!/dalan!`, grup/middleware,
  route model binding, URL dari nama rute, validasi bertipe +
  otorisasi peran, model/ORM SQLite+PostgreSQL dengan relasi
  eager anti-N+1, query builder, pagination, soft delete,
  transaksi, migrasi/seeder ikut binari, auth Argon2 + sesi
  bersama + reset sandi + MFA TOTP + lockout, antrean job
  retry/chain/batch, scheduler, durable workflow checkpoint,
  cache, storage, surat, kedadeyan, siaran WebSocket, HTTP
  client, cithakan layout/komponen, Inertia-ala, pembantu uji.
  Panduan: `dokumentasi/27-laras.md`, contoh `contoh-laras/`.
- CLI **`jowo laras`**: `gawe`, generator model/migrasi/
  penangan/kerja/rute, `mlaku`, `bangun`, `priksa`, `uji`, dan
  penerusan migrasi/seed/kerja/jadwal ke binari aplikasi.
  Generator tidak menimpa tanpa `--peksa`.
- IDE mengenali proyek Laras (`laras.konfig`): sidebar/Ctrl+P,
  Jalan = `jowo laras mlaku`, Bangun = `jowo laras bangun`,
  cithakan proyek Laras, Bantuan Laras. Tanpa button baru.
- **Pool halaman persisten scripting** (`pool_urip=urip`):
  proses halaman hidup per worker lewat mailbox, isolasi
  keadaan antarpermintaan teruji, daur ulang N permintaan/
  waktu/RSS, crash diganti, timeout, antrean/backpressure 503,
  reload dev atomik, metrik Prometheus, fallback spawn tercatat
  untuk halaman yang tidak bisa dibungkus.
- Optimasi jalur panas server: parser HTTP tanpa salinan,
  dispatch rute hanya rute terdaftar, templat sirah keamanan
  ter-cache, cache simbol layanan, cache statement + pool
  koneksi SQLite per proses, cache manifest host skrip.

## Kecepatan (loopback VM x86_64, 4 worker, 20 sambungan)

- Handler halo Jowo 2.782,8 -> **4.663,4 rps** (+68%),
  p95 65,3 -> 6,1 ms. JSON 3.276,8 -> **5.516,8 rps** (+68%).
  Query SQLite 1.198,1 -> **3.474,6 rps** (+190%).
- Pembanding adil VM yang sama: Rust Axum halo 28.194 rps,
  Laravel Rust 0.4.0 halo 15.303 rps. **Jowo belum secepat
  Rust** (selisih halo ±6x Axum, ±3,3x Laravel Rust sesudah
  optimasi). Penyebab terbesar: penangan sinkron memblokir
  worker epoll lawan Tokio async, alokasi tulisan/dhaptar per
  panjaluk, belum writev/hash rute.
- Pool scripting mailbox **belum lebih cepat** daripada spawn
  di benchmark VM ini (halo ±19 lawan ±47 rps, RSS jauh lebih
  besar), jadi bawaan `pool_urip=mati`; pool tetap tersedia dan
  teruji isolasinya. Untuk aplikasi cepat pakai Laras.

## Pengujian

- Laras 121/121, CLI Laras 100/100, pool scripting 41/41,
  scripting lama 113/113, server publik 29/29 + lanjutan
  59/59, bersama 57/57, web/layanan/situs/produksi lulus,
  bootstrap kompiler Jowo gen2=gen3 byte-identik VM x86_64.
- Bukti baru loopback VM, qemu aarch64, Wine/PE. HP Redmi A5,
  PC Windows, internet publik, dan Let's Encrypt
  produksi **belum terbukti** untuk v0.24.0.

## Batas jujur

- Metadata Laras di berkas kahanan JSON dibaca gerbang tiap
  panjaluk; operasi DB membuka koneksi per operasi (pool
  SQLite per proses membantu); siaran WebSocket belum push ke
  semua koneksi; surat hanya cathetan/HTTP (SMTP belum ada);
  timeout job kooperatif; rahasia TOTP belum terenkripsi.
- Pool bukan sandbox multi-tenant; RSS hanya efektif Linux;
  di Windows tidak ada cek induk `/proc`.
- MySQL/MariaDB tidak diklaim. HTTP/3, IOCP Windows, dan
  runtime async setara Tokio belum ada.
