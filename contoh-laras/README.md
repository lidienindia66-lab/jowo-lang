# Contoh Laras — situs publik + panel admin

Contoh aplikasi **Laras** (framework Jowo) yang berbentuk situs
sungguhan, bukan hanya demo CRUD:

- **Publik untuk tamu:** beranda glowing, halaman fitur dan
  babagan, statistik cacah langsung dari basis data, meta
  SEO/Open Graph, favicon lokal, `robots.txt`, `sitemap.xml`.
  Nama, email, dan gaji karyawan **tidak** ditampilkan ke tamu.
- **Admin sesudah masuk:** dashboard, CRUD karyawan dan
  departemen (halaman web + API JSON), unggah foto, halaman
  props halaman, siaran WebSocket, antrean job, jadwal, alur
  onboarding, cache, surat tercatat, metrik khusus admin.
- **Satu binari persisten** menjadi server, perintah
  migrasi/seed, worker antrean, penjadwal, dan worker alur.

Dokumentasi framework ada di `dokumentasi/27-laras.md`.
Komentar di contoh ini bahasa Indonesia; kode dan keluarannya
bahasa Jawa. Tema glowing gelap ada di `ajeg/gaya.css` (CSS
lokal saja: tanpa CDN, font luar, gambar berat, blur, atau
animasi besar, supaya ringan di HP lama/proot).

## Struktur berkas

```text
contoh-laras/
  inti.jowo            titik masuk + gerbang keamanan produksi
  laras.konfig         konfigurasi lokal (tanpa rahasia)
  rute/web.jowo        rute publik + grup admin + WebSocket
  rute/api.jowo        rute API (halo, info cache, CRUD, unggah)
  pangolah/kaca.jowo   beranda/fitur/babagan/dashboard/departemen
  pangolah/karyawan.jowo  daftar/tambah karyawan, unggah, Inertia
  model/model.jowo     model karyawan + departemen berelasi
  migrasi/migrasi.jowo daftar migrasi + seeder
  cithakan/            rangka, omah, fitur, babagan, dashboard,
                       karyawan, departemen, bageyan/kertu_karyawan
  cithakan_kompile.jowo  hasil generate template terkompile
                       (v0.29.0, jangan diedit)
  ajeg/                gaya.css, laras-inertia.js, favicon.svg, og.svg
  deploy/              contoh produksi: konfig, lingkungan,
                       systemd, Docker, Nginx, Caddy, HAProxy, backup
```

Pangolah rute harus dinyatakan di berkas yang mendaftarkan
rutenya, jadi `rute/web.jowo` berisi pangolah tipis yang
meneruskan ke `pangolah/`.

Sejak v0.29.0 `jowo laras bangun`/`mlaku`/`priksa` mengompile
template `cithakan/` menjadi `cithakan_kompile.jowo` di akar
contoh ini (fungsi render langsung), dan `inti.jowo`
mengimpornya lalu memanggil `cithakan_kompile.ndhaftarake()`.
**Jangan mengedit berkas hasil generate itu**; edit template
`.cithakan`-nya. Di mode `pangembangan` (bawaan lokal contoh
ini) render tetap dinamis, jadi perubahan template langsung
terlihat; fungsi terkompile dipakai mode `produksi`. Template
yang tidak aman dikompile tidak menggagalkan bangun: ia
tetap dirender dinamis dan dicatat sebagai fallback + alasan
di kepala `cithakan_kompile.jowo` dan peringatan terminal.
Saklar darurat `LARAS_CITHAKAN_DINAMIS=1` memaksa jalur
dinamis. Rincian satu per satu: `dokumentasi/27-laras.md`
bab 18. Angka benchmark final v0.33.0 (VM loopback, bukan
HP, produksi 4 worker, 20 sambungan, 1 putaran; v0.33.0
rilis keamanan Hansip/FFI, bukan optimasi): beranda
15.078 rps, `/api/halo` 21.310 rps, statistik async
11.037 rps, galat 0 pada statistik async;
rincian pengukurannya ada di `CATATAN-JOWO-0.33.0.md`.

Sejak v0.30.0 halaman utama contoh ini (beranda, fitur,
babagan, dashboard, karyawan, departemen) memakai **data
template bertipe penuh**: pangolah membuat wangun data
(misalnya `DataOmah`, `DataKaryawan`) dan memanggil
`laras.cithakan_bertipe(...)`; daftar karyawan/departemen
diambil dengan `laras.model_kabeh_bertipe(...)` menjadi
`dhaptar<...>` baris bertipe, bukan JSON/peta dinamis.
Relasi `karyawan.departemen` pada komponen kartu dirakit
pangolah menjadi wangun bersarang
`mbokmenawa<DepartemenRingkes>` dari daftar departemen yang
sudah diambil untuk formulir. Yang tetap JSON memang
kontrak JSON: API, props props halaman, dan data tulis
validasi/model. Variabel framework (`sapa`,
`pesen_sapisan`, `galat_dhaptar`, `isian_lawas`, CSRF)
tetap disediakan framework per permintaan, jadi login,
flash galat/isian lawas, dan CSRF tidak berubah. Field
template yang hilang atau salah tipe ditolak dengan pesan
Jawa saat `jowo laras bangun`; di mode `pangembangan`
mengedit template langsung tetap bekerja lewat jalur
dinamis dari data bertipe yang sama. Rincian:
`dokumentasi/27-laras.md` bab 19.

## 1. Menjalankan lokal (HP Ubuntu/Debian atau VM)

Dari folder contoh ini, dengan urutan persis ini:

```bash
jowo laras migrasi   # 1. buat/perbarui tabel
jowo laras seed      # 2. buat akun admin demo lokal + data awal
jowo laras mlaku     # 3. baru nyalakan server
```

Admin awal dibuat otomatis pada migrasi/mlaku pertama dari
basis data kosong (sandi acak ditampilkan sekali di terminal
bila `LARAS_SEED_SANDI` tidak diatur, wajib diganti di
`/laras/profil`). Seed contoh ini mengisi satu akun admin demo lokal dan
data awal sekali saja; pengguna baru mendaftar sendiri di
`/laras/dhaftar` tanpa seed, dan seed ulang tidak menimpa
sandi yang sudah diganti. Admin mengelola akun/peran/reset
sandi di `/laras/panganggo`.

Urutan itu tetap disarankan supaya data contoh terisi,
tetapi admin awal sudah dibuat otomatis sejak migrasi
pertama, jadi login tidak lagi menunggu seed. Pesan gagal di halaman masuk tetap
generik ("Jeneng utawa sandi kliru.") dan tidak membedakan
akun belum di-seed, pengguna tidak ada, atau sandi salah.

URL hanya tampil sesudah server siap (bawaan
`http://127.0.0.1:8767/`); bila gagal, galatnya jelas tanpa URL.
Worker antrean + jadwal + alur dijalankan di terminal lain:

```bash
jowo laras kerja
```

Alur masuk yang benar:

1. Tamu membuka `/`, `/fitur`, `/babagan`.
2. Klik **Mlebu**, isi formulir. Berhasil berarti dialihkan
   (303) ke `/dashboard`. Gagal berarti kembali ke formulir
   dengan pesan flash. Login lewat API JSON tetap menjawab JSON.
3. **Metu** di navigasi mengembalikan ke beranda publik.

Akun demo lokal **contoh ini** (beda dari contoh Ruang Jowo
yang punya sepuluh akun demo sendiri): `admin` /
`admin@contoh.id`, sandi dari `LARAS_SEED_SANDI` atau bawaan
demo `sandi-admin-contoh`. **Sandi demo hanya untuk HP/VM
sendiri.** Mode produksi menolak sandi demo (lihat bagian
produksi). Seed boleh dijalankan berulang dan **tidak
menimpa akun yang sudah ada**: ringkasan seed menyebut akun
admin dibuat atau sudah ada, dan sandi yang sudah diubah
tetap berlaku. Bila lupa sandi lokal, mulai lagi dengan
basis data lokal baru lalu ulangi urutan migrasi, seed,
mlaku di atas.

Mencoba lewat curl:

```bash
curl http://127.0.0.1:8767/api/halo
curl -c kuki.txt http://127.0.0.1:8767/laras/mlebu
# ambil tandha_csrf dari HTML di atas, lalu:
curl -b kuki.txt -c kuki.txt -H 'Content-Type: application/json' \
  -d '{"jeneng":"admin","sandi":"sandi-admin-contoh","tandha_csrf":"TANDHA_DARI_HTML"}' \
  http://127.0.0.1:8767/laras/mlebu
curl -b kuki.txt http://127.0.0.1:8767/laras/csrf
curl -b kuki.txt 'http://127.0.0.1:8767/api/karyawan?karo=departemen'
```

## 2. Membangun binari produksi

```bash
jowo laras bangun
./asil/contoh-laras migrasi
./asil/contoh-laras seed
./asil/contoh-laras
```

Binari tanpa argumen berarti server dari folder proyek ini.
Dari folder mana pun, tunjuk akar proyeknya:
`./asil/contoh-laras --oyod /path/ke/contoh-laras` (perintah
aplikasi juga sama). Kirim binari bersama folder proyeknya
(`laras.konfig`, `cithakan/`, `ajeg/`, `migrasi/`) ke mesin
tujuan. Bangun binari untuk arsitektur mesin tujuan.

Perintah binari: `bantuan` (juga `--help`/`-h`), `migrasi`,
`migrasi-mundur`, `migrasi-kahanan`, `seed [jeneng]`, `kerja`,
`kerja-sapisan`, `jadwal`, `jadwal-sapisan`, `alur`,
`alur-sapisan`, `rute`, `kerja-gagal`,
`panganggo-gawe jeneng email sandi peran`, `surat-pungkasan`.
Tanpa argumen berarti server. Bendera internal CLI
`--oyod/--port/--dev/--produksi` diuraikan framework, bukan
perintah. Argumen posisi yang tidak dikenal ditolak jelas
(kode keluar 2).

## 3. Mode produksi yang aman

Contoh ini menolak jalan tidak aman di mode produksi
(`inti.jowo`, gerbang produksi):

- `LARAS_KUNCI_TOTP` (atau `LARAS_KUNCI`) kosong → **menolak
  jalan**, untuk server, worker, migrasi, dan seed.
- `seed` produksi tanpa `LARAS_SEED_SANDI` kuat (min. 12
  aksara, bukan sandi demo) dan `LARAS_ADMIN_EMAIL` nyata →
  **menolak**. Karyawan contoh tidak disemai di produksi.
- `panganggo-gawe` dengan sandi demo di produksi → **menolak**.
- `cors_asal=*` di produksi → **menolak** (kredensial diizinkan
  framework, jadi asal harus persis atau kosong).
- `surat_cara=http` tanpa `LARAS_SURAT_KUNCI` → **menolak**.
- CSP bawaan aman dipasang bila `csp` kosong; HSTS setahun
  dipasang bila ada domain/sertifikat dan `hsts_detik=0`.

Yang sudah dijaga framework: CSRF sesi + CSRF tamu untuk
formulir masuk/daftar, pemeriksaan Origin, batas laju
masuk/daftar/reset, lockout sesudah gagal berulang, sesi
dirotasi saat masuk, kuki `HttpOnly; SameSite=Lax` dan
`Secure` pada HTTPS langsung, galat produksi tanpa rincian
dalam (galat cithakan menjawab 500 rapi), metrik hanya peran
admin, sehat/siyap untuk healthcheck. Log tidak menulis
rahasia; jangan menulis sandi/token ke log sendiri.

Rahasia hanya dari lingkungan atau berkas lingkungan `0600`
(`deploy/lingkungan.contoh`), tidak pernah dari `laras.konfig`:

```bash
cp deploy/lingkungan.contoh /etc/contoh-laras/lingkungan
chmod 600 /etc/contoh-laras/lingkungan
# isi LARAS_KUNCI_TOTP acak panjang, admin awal, URL publik
```

Admin awal produksi dibuat sekali lewat seed lingkungan di
atas, atau kapan pun lewat CLI:
`./contoh-laras panganggo-gawe jeneng email sandi-kuat admin`.

## 4. Deploy ke VPS/hosting, satu per satu

Belum ada domain atau hosting yang dikarang di sini, dan
contoh ini **belum diklaim online**. Urutan nyatanya:

1. **Siapkan server** Linux dan pengguna khusus, misalnya
   `contoh-laras`, folder `/opt/contoh-laras` untuk binari +
   folder proyek dan `/var/lib/contoh-laras` untuk basis data.
2. **DNS:** buat catatan A/AAAA domainmu ke IP server. Tunggu
   sampai domain benar-benar menunjuk server itu sebelum
   meminta sertifikat HTTPS.
3. **Konfigurasi:** salin `deploy/laras.konfig.produksi.contoh`
   menjadi `laras.konfig`, atur alamat/port/worker/basis data.
   SQLite cocok satu mesin; PostgreSQL dengan
   `db_jinis=postgres` dan `JOWO_DATABASE_URL` di berkas
   lingkungan untuk banyak proses/mesin.
4. **Lingkungan rahasia** seperti bagian 3, termasuk
   `LARAS_URL_PUBLIK=https://domainmu` (tanpa garis miring
   akhir) supaya canonical/Open Graph/sitemap absolut.
5. **Migrasi lalu seed admin** dengan lingkungan produksi,
   baru nyalakan server + worker. Urutan ini penting: seed
   produksi membuat admin awalmu, bukan akun demo.
6. **HTTPS, pilih satu:**
   - Reverse proxy memegang TLS: `deploy/nginx.contoh.conf`,
     `deploy/Caddyfile.contoh`, atau `deploy/haproxy.contoh.cfg`.
     Laras tetap `127.0.0.1:8767`. **Catatan jujur:** cookie
     `Secure` dan skema https di Laras bergantung framework
     membaca `X-Forwarded-Proto` hanya dari proxy tepercaya;
     bila belum, cookie sesi di belakang proxy belum `Secure`
     dan HSTS harus dipasang proxy. Periksa sebelum publik.
   - TLS langsung di Laras: isi `domain` + `email_acme` untuk
     ACME otomatis, atau `sertifikat` + `kunci_tls`, lalu
     `alamat=0.0.0.0`, `port=443` (izin port rendah lewat
     systemd `AmbientCapabilities=CAP_NET_BIND_SERVICE` atau
     proxy). ACME/Let's Encrypt produksi belum terbukti dari
     contoh ini; buktikan di domainmu sendiri.
7. **Proses:** `deploy/contoh-laras.service` +
   `deploy/contoh-laras-kerja.service` (systemd, SIGTERM =
   graceful shutdown, batas 30 detik), atau
   `deploy/Dockerfile.contoh` + `deploy/docker-compose.contoh.yml`.
   Worker `kerja` wajib proses terpisah supaya antrean, jadwal,
   dan alur jalan; penjadwal tidak berjalan di proses server.
8. **Periksa:** `/laras/sehat` dan `/laras/siyap` 200,
   `/laras/metrik` menolak tamu, beranda tanpa data admin,
   login formulir sampai dashboard, tambah karyawan tidak 403,
   berkas ajeg menjawab ETag/304.

Status verifikasi berkas deploy: **belum terverifikasi** di VPS,
Docker, Nginx, Caddy, maupun HAProxy sungguhan. Yang sudah
terverifikasi di VM loopback: kompile contoh, migrasi, seed,
server, rute publik/admin, login/logout, tambah karyawan dan
departemen, Inertia, ETag, sehat/siyap, metrik admin, dan
penolakan produksi (secret kosong, seed demo). Screenshot audit
desktop/HP dibuat dari HTML hasil render server contoh itu.

## 5. Backup, restore, update, rollback

- **Backup SQLite:** `sh deploy/backup-contoh.sh /var/lib/contoh-laras/laras.db /var/backups/contoh-laras`
  (memakai `.backup` sqlite3 + arsip folder `simpen/`).
  **PostgreSQL:** `pg_dump` dari server basis data. Simpan
  backup di mesin lain dan uji restore berkala.
- **Restore:** hentikan server+worker, salin berkas backup
  menjadi `db` di `laras.konfig`, pulihkan `simpen/`, jalankan
  `migrasi`, nyalakan lagi.
- **Update:** backup dulu, bangun binari baru (itu juga
  memperbarui `cithakan_kompile.jowo`; jangan mengeditnya
  tangan), ganti binari + `cithakan/` + `ajeg/` sebagai satu
  paket versi, jalankan
  `migrasi`, restart server lalu worker, periksa sehat/siyap
  dan login. Naikkan `versi_aset` di `laras.konfig` bila aset
  Inertia berubah.
- **Rollback:** kembalikan paket binari+folder versi lama.
  Migrasi mundur satu langkah ada (`migrasi-mundur`), tetapi
  rollback skema yang sudah mengubah data lebih aman dari
  backup sebelum update. Jangan rollback binari saja bila
  cithakan/ajeg ikut berubah.

## Batas contoh ini (jujur)

- Mode `laras.konfig` bawaan adalah `pangembangan` untuk lokal:
  galat cithakan ditampilkan apa adanya. Server sungguhan wajib
  memakai konfig produksi di `deploy/`.
- Surat cara `cathetan` mencatat ke tabel `laras_surat` + log,
  tidak mengirim keluar. Cara `http` ada; SMTP belum ada.
- Siaran WebSocket menyimpan pesan dan klien mengambilnya
  berkala lewat soketnya sendiri; push ke semua koneksi
  terbuka belum bisa.
- Halaman masuk/daftar/galat 404/500 adalah halaman framework
  dengan CSS inline sendiri, belum memakai tema glowing
  `ajeg/gaya.css`; selektor penyesuai sudah disiapkan di CSS
  contoh, tinggal framework menghubungkan berkasnya.
- Contoh ini baru terbukti di VM loopback, belum di
  HP/internet publik/Let's Encrypt produksi.
