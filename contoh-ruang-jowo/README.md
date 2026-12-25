# Ruang Jowo — contoh web Jowo

Contoh aplikasi **Laras** (framework Jowo) berbentuk situs
tentang bahasa Jowo sendiri, seperti etalase Ruang Jowo:

- **Publik untuk tamu:** beranda glowing “Jowo, ditempa kaya
  wojo”, penjelajah sintaks dengan contoh kode nyata, kamus
  57 kata yang bisa dicari/disaring, jinising data, Hansip,
  bebarengan (async inti), Laras, benchmark grafik batang CSS
  murni, artikel/tutorial, contoh proyek, kegiatan belajar,
  dan halaman **Unduh Jowo**.
- **Sesudah masuk:** dashboard profil; admin mengelola semua
  isi dan daftar rilis unduhan; penulis/pengajar menambah dan
  mengubah isinya sendiri; pengguna biasa hanya melihat dan
  dashboard profil. CSRF di semua formulir, otorisasi dicek
  server setiap permintaan.
- **SEO dasar:** title/meta description/OpenGraph per
  halaman dari field wangun data, `robots.txt`, `sitemap.xml`.
- **Template bertipe penuh (v0.30.0):** semua halaman utama
  memakai `laras.cithakan_bertipe` dengan wangun data;
  baris database diambil `model_kabeh_bertipe` /
  `model_golek_bertipe`. JSON hanya untuk API dan data tulis
  validasi/model/seed, ditandai komentar di tempatnya.

Dokumentasi framework ada di `dokumentasi/27-laras.md`
(bab 19 template bertipe). Komentar contoh ini bahasa
Indonesia; kode, nama, dan keluaran bahasa Jawa. Tema
glowing gelap di `ajeg/gaya.css` (CSS lokal saja, tanpa CDN,
supaya ringan di HP lama/proot). Port lokal **8768** (beda
dari contoh-laras 8767).

## Struktur berkas

```text
contoh-ruang-jowo/
  inti.jowo              titik masuk, seed 10 akun, gerbang produksi
  laras.konfig           konfigurasi lokal (tanpa rahasia, port 8768)
  rute/web.jowo          rute publik + grup masuk (dashboard/kelola)
  rute/api.jowo          API JSON halo + artikel (kontrak JSON)
  pangolah/kaca.jowo     beranda, sintaks, kamus, benchmark, dashboard
  pangolah/isi.jowo      artikel/contoh/kegiatan publik + kelola CRUD
  pangolah/unduh.jowo    halaman unduh, rute unduh, kelola rilis admin
  pangolah/pitulung.jowo pembantu peran, slug, format, nama berkas
  model/model.jowo       artikel, contoh_proyek, kegiatan,
                         rilis_unduhan, profil
  migrasi/migrasi.jowo   daftar migrasi + seeder
  cithakan/              rangka, omah, sintaks, kamus, jinising,
                         hansip, bebarengan, laras, benchmark,
                         artikel/contoh/kegiatan, unduh, dashboard,
                         kelola_*, bageyan/kertu_artikel
  cithakan_kompile.jowo  hasil generate template terkompile
                         (jangan diedit)
  ajeg/                  gaya.css, favicon.svg, og.svg
  unduhan/               folder berkas rilis nyata saat deploy
                         (README.md + .gitignore; isinya tidak
                         ikut repo/zip contoh)
```

Pangolah rute harus dinyatakan di berkas yang
mendaftarkan rutenya, jadi `rute/web.jowo` berisi pangolah
tipis yang meneruskan ke `pangolah/`. Wangun data halaman
ada di `pangolah/*.jowo`, bukan di `inti.jowo` (impor
berputar). Variabel framework (`sapa`, `pesen_sapisan`,
`galat_dhaptar`, CSRF) disediakan framework per permintaan,
bukan field wangun.

`jowo laras bangun`/`mlaku`/`priksa` mengompile template
`cithakan/` menjadi `cithakan_kompile.jowo`. **Jangan
mengedit berkas hasil generate itu.** Di mode
`pangembangan` (bawaan lokal) mengedit template langsung
terlihat sesudah muat ulang; fungsi terkompile dipakai mode
`produksi`. `LARAS_CITHAKAN_DINAMIS=1` memaksa jalur dinamis
untuk membandingkan perilaku.

## 1. Menjalankan lokal di Ubuntu HP (siap salin-tempel)

Sesudah Jowo v0.43.0 terpasang di Ubuntu/Debian ARM64 HP
dan folder contoh ini ada di HP, dari folder contoh ini:

```bash
jowo laras priksa
jowo laras migrasi   # 1. buat/perbarui tabel
jowo laras seed      # 2. buat sepuluh akun demo lokal + isi awal
jowo laras mlaku     # 3. baru nyalakan server
```

Admin awal dibuat otomatis pada migrasi/mlaku pertama dari
basis data kosong (sandi acak ditampilkan sekali di terminal
bila `LARAS_SEED_SANDI` tidak diatur, wajib diganti di
`/laras/profil`). Seed contoh ini mengisi sepuluh akun demo lokal dan
data awal sekali saja; pengguna baru mendaftar sendiri di
`/laras/dhaftar` tanpa seed, dan seed ulang tidak menimpa
sandi yang sudah diganti. Admin mengelola akun/peran/reset
sandi di `/laras/panganggo`.

Urutan migrasi, seed, lalu mlaku tetap disarankan supaya
sepuluh akun contoh dan isi awal terisi, tetapi admin awal
sudah dibuat otomatis sejak migrasi pertama, jadi login
tidak lagi menunggu seed.
Pesan gagal di halaman masuk tetap generik ("Jeneng utawa
sandi kliru.") dan tidak membedakan akun belum di-seed,
pengguna tidak ada, atau sandi salah.

Lalu buka `http://127.0.0.1:8768/` di browser HP. URL hanya
tampil sesudah server siap; bila gagal, galatnya jelas tanpa
URL. Berhenti dengan Ctrl-C.

Membangun binari produksi lalu menjalankannya:

```bash
jowo laras bangun
./asil/contoh-ruang-jowo migrasi
./asil/contoh-ruang-jowo seed
./asil/contoh-ruang-jowo
```

Binari tanpa argumen berarti server dari folder proyek ini.
Dari folder mana pun, tunjuk akar proyeknya:
`./asil/contoh-ruang-jowo --oyod /path/ke/contoh-ruang-jowo`.
Kirim binari bersama folder proyeknya (`laras.konfig`,
`cithakan/`, `ajeg/`, `unduhan/`) ke mesin tujuan; bangun
binari untuk arsitektur mesin tujuan.

## 2. Sepuluh akun contoh (demo lokal)

Seed pangembangan membuat tepat 10 akun yang benar-benar
bisa login. Akun-akun ini khusus **contoh Ruang Jowo**;
contoh Laras punya satu akun admin demo yang berbeda (lihat
README contoh itu). **Sandi demo hanya untuk HP/VM sendiri**,
jangan dipakai di server publik. Ringkasan seed menyebut
berapa akun dibuat dan berapa yang sudah ada.

| Username | Email | Sandi demo lokal | Peran sistem | Profil |
|---|---|---|---|---|
| `admin` | admin@ruang-jowo.contoh | `sandi-admin-ruang-jowo` | admin | Pengelola situs |
| `sari` | sari@ruang-jowo.contoh | `sandi-sari-contoh` | penulis | Penulis dokumentasi |
| `ratna` | ratna@ruang-jowo.contoh | `sandi-ratna-contoh` | penulis | Penulis tutorial |
| `bimo` | bimo@ruang-jowo.contoh | `sandi-bimo-contoh` | pengajar | Pengajar |
| `joko` | joko@ruang-jowo.contoh | `sandi-joko-contoh` | pengajar | Pengajar lan pembuat contoh |
| `wulan` | wulan@ruang-jowo.contoh | `sandi-wulan-contoh` | penulis | Penguji |
| `agus` | agus@ruang-jowo.contoh | `sandi-agus-contoh` | penulis | Pembuat contoh |
| `dewi` | dewi@ruang-jowo.contoh | `sandi-dewi-contoh` | panganggo | Pengguna biasa |
| `rudi` | rudi@ruang-jowo.contoh | `sandi-rudi-contoh` | panganggo | Pengguna biasa |
| `maya` | maya@ruang-jowo.contoh | `sandi-maya-contoh` | panganggo | Pelajar |

Peran: **admin** semua; **penulis/pengajar** bisa
tambah/ubah/hapus artikel, contoh, dan kegiatan miliknya
sendiri; **panganggo** (pengguna biasa) hanya melihat dan
dashboard profil. Kelola daftar rilis hanya admin.

Seed idempoten: dijalankan dua kali tetap 10 akun, artikel/
contoh/kegiatan/rilis awal tidak digandakan, dan akun yang
sandinya sudah diubah pengguna tidak ditimpa (keberadaan
dicek dulu, tidak ada update paksa). Isi awal: 4 artikel/
tutorial, 3 contoh proyek, 3 kegiatan, 10 baris rilis
v0.43.0, 10 profil.

Alur masuk: klik **Mlebu**, isi username dan sandi demo.
Berhasil dialihkan ke `/dashboard`. **Metu** di navigasi
kembali ke beranda publik.

## 3. Halaman Unduh Jowo dan folder `unduhan/`

Halaman `/unduh` menampilkan daftar rilis v0.43.0 dari
tabel `rilis_unduhan` (dikelola admin di `/kelola/rilis`):
`jowo-0.43.0-aarch64.deb`, `pasang-jowo-0.43.0.sh`,
`uji-jowo-0.43.0.sh`, `bootstrap-jowo-0.43.0.sh`
(utama Ubuntu/Debian ARM64 HP),
`jowo-0.43.0-amd64.deb`,
`jowo-windows-amd64-v0.43.0.tar.gz`,
`contoh-jowo-v0.43.0.tar.gz`,
`jowo-0.43.0-source.tar.gz`, `ide-jowo-source-v0.43.0.tar.gz`,
`jowo-0.43.0-SHA256SUMS.txt`, lengkap dengan perintah siap
salin-tempel:

```bash
bash pasang-jowo-0.43.0.sh && bash uji-jowo-0.43.0.sh
```

Berkas rilis nyata **tidak ditanam** ke contoh ini. Saat
deploy, letakkan berkas dari paket rilis ke folder
`unduhan/` di akar proyek (lihat `unduhan/README.md`).
Sesudah berkas ada, halaman menampilkan ukuran dan SHA-256
yang dihitung dari berkas nyata itu dan tombol unduh
bekerja. Berkas yang belum diletakkan ditampilkan jelas
sebagai belum tersedia dengan tombol nonaktif, bukan tombol
palsu dan bukan 404 diam-diam.

Rute `/unduh/<nama-berkas>`: daftar putihnya baris aktif
tabel `rilis_unduhan` ditambah validasi nama berkas ketat
(hanya huruf, angka, titik, hubung, garis bawah; `../`,
`%2e%2e`, dan garis miring ditolak). Pengguna biasa hanya
melihat dan mengunduh; CRUD daftar rilis hanya admin.

Catatan jujur unduhan: berkas teks (`.sh`, `.txt`) dikirim
pangolah dengan `Content-Disposition: attachment` dan
Content-Type yang masuk akal. Berkas biner (`.tar.gz`, `.deb`)
dialihkan ke berkas statis `/berkas-rilis/` supaya byte-nya
utuh, karena isi respons tulisan Jowo adalah UTF-8 dan
belum ada API framework untuk mengirim berkas biner dengan
header sendiri; header `Content-Disposition` pada respons
akhir biner karena itu belum ada. Akses langsung
`/berkas-rilis/<nama>` hanya bisa membaca berkas yang
memang diletakkan deploy di `unduhan/` (anti-traversal
berkas statis), tetapi melewati daftar putih aktif; jangan
meletakkan berkas rahasia di folder itu.

## 4. Angka ukur

Halaman `/benchmark` menampilkan angka ukur Jowo sendiri
dari v0.33.0 di VM loopback (bukan HP): halo Laras 24.001
permintaan per detik, JSON 22.430, template 18.591,
database 14.720, CRUD 3.536, sesi 4.870, berkas statis
11.671, dan tunggu 1.000 sambungan 15.302. Angka itu hasil
pengukuran di satu mesin pengembangan, bukan janji untuk
mesin lain. Grafiknya batang CSS murni tanpa JavaScript
eksternal; angka mentahnya ada di satu tempat di
`pangolah/kaca.jowo` (`_sumber_benchmark`) supaya mudah
diganti pada rilis berikutnya.

## 5. Produksi yang aman

Mode produksi menolak jalan tidak aman (`inti.jowo`, gerbang
produksi):

- `LARAS_KUNCI_TOTP` (atau `LARAS_KUNCI`) kosong →
  **menolak jalan**, untuk server, migrasi, dan seed.
- `seed` produksi tanpa `LARAS_SEED_SANDI` kuat (min. 12
  aksara, bukan pola sandi demo) dan `LARAS_ADMIN_EMAIL`
  nyata → **menolak**. Akun demo dan isi contoh tidak
  disemai di produksi; hanya admin lingkungan dan daftar
  rilis.
- `panganggo-gawe` dengan sandi demo di produksi →
  **menolak**.
- `cors_asal=*` di produksi → **menolak**.
- `surat_cara=http` tanpa `LARAS_SURAT_KUNCI` → **menolak**.

Untuk produksi: salin contoh ini, ubah `mode=produksi` di
`laras.konfig`, atur alamat/port/basis data, isi rahasia
dari lingkungan (berkas lingkungan `0600`, tidak pernah di
`laras.konfig`), atur `LARAS_URL_PUBLIK=https://domainmu`
(tanpa garis miring akhir) supaya canonical/OpenGraph/
sitemap absolut, jalankan migrasi lalu seed admin produksi
dengan basis data segar (jangan memakai basis data demo),
letakkan berkas rilis di `unduhan/`, baru nyalakan server
di belakang HTTPS (reverse proxy atau TLS Laras). Contoh
deploy lengkap ada di `contoh-laras/deploy/`.

## Batas contoh ini (jujur)

- Mode bawaan `pangembangan` untuk lokal; server sungguhan
  wajib mode produksi di atas. Sandi demo hanya lokal.
- Formulir tambah mulai kosong; galat validasi tampil lewat
  `galat_dhaptar`. `{{ isian_lawas.<field> }}` yang belum
  ada isinya dirender kosong (semantik old-input v0.30.0,
  jalur dinamis dan terkompile sama).
- Unduhan biner belum membawa `Content-Disposition` pada
  respons akhir (lihat bab 3). SHA-256 dihitung dari berkas
  nyata setiap halaman `/unduh` dibuka; untuk berkas sangat
  besar itu membaca seluruh berkas, jadi jangan menaruh
  berkas raksasa di `unduhan/` tanpa cache tambahan.
- Surat cara `cathetan` mencatat, tidak mengirim keluar.
  Halaman masuk/daftar/galat framework memakai CSS inline
  sendiri, belum tema glowing contoh ini.
- Terverifikasi di VM loopback dengan binari v0.33.0:
  priksa, bangun produksi, migrasi+seed dua kali tetap 10
  akun, login kesepuluh akun, CRUD/CSRF/otorisasi, unduh
  teks+biner byte-sama, traversal ditolak, produksi vs
  dinamis byte-sama, edit template mode pangembangan.
  Belum terbukti di HP/internet publik dari contoh
  ini; screenshot desktop/HP dibuat dari server VM itu.
