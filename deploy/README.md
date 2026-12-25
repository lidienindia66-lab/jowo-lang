# Deploy contoh server publik lanjutan (Jowo v0.22.0)

Contoh berkas deploy untuk `../contoh-server-publik-lanjutan/`.
Semua contoh ini **belum terverifikasi jalan** di VM
pengembangan (nginx/caddy/haproxy/docker tidak ada di sana);
unit systemd diperiksa dengan `systemd-analyze verify`.
Periksa lagi di mesin tujuan sebelum dipakai sungguhan.
Penjelasan konsepnya ada di
[`../dokumentasi/25-server-publik-lanjutan.md`](../dokumentasi/25-server-publik-lanjutan.md)
bab operasi.

## Isi

- `jowo-server-lanjutan.service` — unit systemd: pengguna
  khusus `jowo`, hardening, restart otomatis, batas fd.
- `Dockerfile` + `.dockerignore` — image dari binari hasil
  kompile contoh (binari disiapkan di konteks build).
- `nginx.conf` — reverse proxy TLS + HTTP/2 ke beberapa
  instans Jowo, header proxy diteruskan.
- `Caddyfile` — TLS otomatis Caddy di depan Jowo.
- `haproxy.cfg` — load balancer banyak instans, health check
  `/sehat`, header `X-Forwarded-For/Proto`.

## Pola banyak instans

Sesi/cache/antrean bersama **wajib** lewat PostgreSQL
(`layanan.bersama_postgres(pool)`) bila instansnya beda
mesin; SQLite WAL hanya satu mesin (boleh banyak instans
satu mesin yang sama). WebSocket tidak di-broadcast
antarinstans: pakai sticky session di load balancer bila
aplikasimu mengandalkan broadcast satu instans.

Di belakang proxy, setel `proxy_tepercaya=<CIDR proxy>` di
`konfig.txt` supaya `X-Forwarded-For/Proto` dipercaya hanya
dari proxy itu; tanpa itu alamat klien adalah alamat proxy.
Jangan membuka port Jowo langsung ke internet bila proxy
yang menjadi pintu publiknya.

Rahasia (sandi, `DATABASE_URL`, rahasia TOTP) lewat
lingkungan/berkas rahasia izin 0600, bukan di berkas contoh
ini dan bukan di `konfig.txt`.
