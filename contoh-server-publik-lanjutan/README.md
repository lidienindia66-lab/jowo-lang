# Contoh server publik lanjutan (Jowo v0.22.0)

Server jalan nyata yang memakai API server publik lanjutan:
HTTP/2 h2c + HTTP/1.1 satu port, sesi bersama SQLite WAL,
login + lockout + TOTP, cache, antrean kerja, WebSocket
event heartbeat, berkas statis ETag/Range, CORS/CSP/HSTS,
Prometheus + readiness, konfigurasi berkas, rahasia dari
lingkungan, dan HTTPS otomatis ACME opsional.

Penjelasan satu per satu ada di
[`../dokumentasi/25-server-publik-lanjutan.md`](../dokumentasi/25-server-publik-lanjutan.md);
contoh fondasi v0.21.0 ada di `../contoh-server-publik/`.

## Jalankan

```bash
cd contoh-server-publik-lanjutan
jowo utama.jowo
# buka http://127.0.0.1:8766/
```

Bawaannya HTTP lokal supaya langsung jalan di HP/VM.
Pengguna contoh `budi`, sandi demo `sandi-contoh` (ganti
lewat `JOWO_SANDI_CONTOH`; TOTP diwajibkan bila
`JOWO_TOTP_RAHASIA` disetel). Konfigurasi opsional: salin
`konfig.contoh.txt` menjadi `konfig.txt`.

```bash
curl http://127.0.0.1:8766/api/info
curl --http2-prior-knowledge http://127.0.0.1:8766/api/info
curl -i http://127.0.0.1:8766/ajeg/contoh.txt
curl http://127.0.0.1:8766/siyap
curl http://127.0.0.1:8766/metrik
```

Basis data `bersama.db` (beserta `-wal`/`-shm`) dibuat di
folder ini saat pertama jalan; hapus berkas itu untuk
mengulang dari kosong. Berhenti dengan Ctrl-C.
