# Deploy contoh v0.23.0 — systemd, Caddy, cadangan, rollback

Untuk server Linux sungguhan, bukan HP proot (proot tidak punya
systemd; di HP jalankan `contoh/produksi_lokal` langsung dan bind
tetap `127.0.0.1`). Baca `../../../PRODUKSI.md` dulu: tahap 1 v0.23.0 **bukan**
otomatis layak internet publik skala besar, uang, atau kesehatan.

Isi folder ini:

- `jowo-lokal.service` — unit systemd: pengguna sistem
  terbatas, `EnvironmentFile` 0600, SIGTERM + `TimeoutStopSec=15s`
  (lebih besar dari berhenti rapi (`mandheg rapi`) 10 detik di contoh), log JSON ke
  journal, `ProtectSystem=strict` dengan satu folder data yang bisa
  ditulis.
- `Caddyfile` — reverse proxy satu-satunya yang menghadap jaringan,
  batas isi 16 MB sama dengan contoh, `/metrik` tidak diteruskan,
  health check `/sehat` (200 siap, 503 begitu berhenti rapi mulai).
- `cadangan.sh` — tar data lokal tanpa `sauntara/`, SQLite lewat
  `.backup` bila berkasnya ada, `pg_dump --format=custom` bila
  `PGDATABASE` diisi (sandi dari `~/.pgpass` 0600, bukan argumen).

## Pengaturan dan rahasia

`/etc/jowo/produksi.env`, milik root, izin 0600:

```
PORT=8767
DATA_JOWO=/var/lib/jowo
```

Aplikasi PostgreSQL (`contoh/produksi_postgres`) menambah
`JOWO_DATABASE_URL` di berkas 0600 yang sama. Nilai itu tidak pernah
masuk kode `.jowo`, unit systemd, log, atau baris perintah. Nilai
pengaturan yang rusak membuat contoh gagal jelas di awal
(`sakubeng_*_aman`), dan pesan galatnya tidak memuat nilai itu
sendiri.

## Memperbarui dan rollback

Simpan binari sebelumnya sebelum menimpa apa pun:

```bash
cp /opt/jowo/produksi_lokal /opt/jowo/produksi_lokal.sebelumnya
# pasang binari baru ke /opt/jowo/produksi_lokal, lalu:
systemctl restart jowo-lokal
curl -fsS http://127.0.0.1:8767/sehat
curl -fsS http://127.0.0.1:8767/metrik
```

Penjelasan perintah di atas, satu per satu:

- `cp /opt/jowo/produksi_lokal /opt/jowo/produksi_lokal.sebelumnya` —
  menyalin binari yang sedang jalan menjadi cadangan rollback.
- `systemctl restart jowo-lokal` — memulai ulang layanan dengan
  binari baru yang sudah dipasang menggantikan yang lama.
- `curl -fsS http://127.0.0.1:8767/sehat` — memeriksa kesehatan
  layanan; gagal (kode keluar bukan 0) bila belum siap.
- `curl -fsS http://127.0.0.1:8767/metrik` — mengambil metrik
  proses dari layanan yang baru jalan.

`systemctl restart`/`stop` mengirim SIGTERM: runtime berhenti
menerima sambungan baru, `/sehat` jadi 503, permintaan yang jalan
diselesaikan maksimal `http_atur_mandheg_rapi` (10 detik di contoh),
sinyal kedua memaksa keluar 130. Rollback adalah jalan yang sama
mundur:

```bash
systemctl stop jowo-lokal
cp /opt/jowo/produksi_lokal.sebelumnya /opt/jowo/produksi_lokal
systemctl start jowo-lokal
curl -fsS http://127.0.0.1:8767/sehat
```

Penjelasan perintah rollback, satu per satu:

- `systemctl stop jowo-lokal` — menghentikan layanan (SIGTERM,
  berhenti rapi seperti di atas).
- `cp /opt/jowo/produksi_lokal.sebelumnya /opt/jowo/produksi_lokal` —
  mengembalikan binari sebelumnya menimpa binari baru.
- `systemctl start jowo-lokal` — menjalankan lagi layanan dengan
  binari lama itu.
- `curl -fsS http://127.0.0.1:8767/sehat` — memastikan layanan lama
  sehat kembali sebelum dianggap selesai rollback.

Jujur soal skema: `pg_migrasi` hanya maju, tidak ada migrasi turun.
Binari lama harus tahan skema yang lebih baru (tambah kolom/tabel,
jangan hapus atau ganti nama dalam rilis yang sama), kalau tidak
rollback binari saja tidak cukup. Mengembalikan `pg_dump` lama
membuang data sesudah cadangan itu — keputusan operator, bukan
langkah otomatis.

## Menguji pulih

Sekali sebelum dibutuhkan sungguhan, ke folder/basis data lain:

```bash
mkdir -p /tmp/uji-pulih && tar -C /tmp/uji-pulih -xzf data-lokal.tar.gz
sqlite3 sqlite.db "PRAGMA integrity_check;"
createdb uji_pulih && pg_restore --dbname=uji_pulih --no-owner postgres.dump
```

Penjelasan perintah di atas, satu per satu:

- `mkdir -p /tmp/uji-pulih && tar -C /tmp/uji-pulih -xzf data-lokal.tar.gz`
  — membuat folder uji lalu mengekstrak cadangan data lokal ke sana.
- `sqlite3 sqlite.db "PRAGMA integrity_check;"` — kueri pemeriksaan
  keutuhan basis data SQLite hasil pulihan; hasil sehatnya `ok`.
- `createdb uji_pulih` — membuat basis data PostgreSQL kosong khusus
  uji, terpisah dari basis data sungguhan.
- `pg_restore --dbname=uji_pulih --no-owner postgres.dump` —
  memulihkan cadangan PostgreSQL ke basis data uji itu tanpa
  memaksakan pemilik asalnya.

Lalu jalankan aplikasinya menunjuk salinan itu dan periksa `/sehat`
serta datanya. Cadangan yang belum pernah dipulih bukan cadangan.

## Yang tetap belum ada

Audit independen, lockout/MFA/reset sandi, sesi antar-proses,
HTTP/2, paket .deb/Docker, bukti jalan lama dan beban di HP, dan TLS
PostgreSQL E2E. Satu thread per sambungan, metrik tanpa persentil,
health hanya proses ini (basis data urusan aplikasi). Rinciannya di
`../../../PRODUKSI.md` dan `../../../AUDIT-KEAMANAN.md`.
