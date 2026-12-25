# Catatan Jowo v0.23.0 — mode scripting situs skrip

Rilis v0.23.0 menambah **mode scripting** di atas fondasi
server publik v0.21.0 dan server publik lanjutan v0.22.0:
situs ditulis sebagai berkas halaman `.jowo` yang langsung
menjadi dalan (route), rasa PHP, dilayani satu perintah
`jowo layani`. Mode handler `web.rute_*` lama tetap ada dan
tidak digantikan.

Angka suite, beban, dan paket di bawah hasil pengukuran
koordinator di VM Linux x86_64 loopback, 22 Desember 2026.
Bukti HP/PC Windows/internet publik belum ada.

## Ringkasan fitur

- Perintah baru:
  `jowo layani [folder] [--dev|--produksi] [--alamat A] [--port N] [--worker N] [--konfig berkas] [--tanpa-cache] [--priksa]`.
- Routing berkas-kaca: `index.jowo` → `/`, `jeneng.jowo` →
  `/jeneng`, `folder/index.jowo` → `/folder`,
  `folder/[id].jowo` → `/folder/:id`, `ajeg/` dilayani apa
  adanya dengan ETag, `_galat/404.jowo` dan `_galat/500.jowo`
  untuk galat khusus. Folder berawalan `_` dan
  `layani.konfig` tidak pernah dilayani apa adanya.
- Konfig `layani.konfig`: `jeneng_situs`, `mode`
  (dev/produksi), `alamat`, `port`, `worker`, `sesi`
  (mati/sqlite/postgres), `db`, `csrf_wajib`,
  `unggahan_wadhah`, `unggahan_wates`, plus kunci bebas yang
  dibaca `skrip.konfig(...)`. Rahasia tidak di konfig;
  datang dari lingkungan.
- Cithakan `.cithakan` di `_cithakan/`: `{{ }}` diloloskan,
  `{{{ }}}` mentah, `{# #}` komentar,
  `{% yen %}{% liyane %}{% rampung %}`,
  `{% kanggo ... ing ... %}` dengan `indeks`/`kapisan`/
  `pungkasan`, `{% kalebu %}`, `{% komponen %}`,
  `{% rangka %}` + `{% bageyan %}`/`{% panggon %}`,
  `{% csrf %}`. Ekspresi jalur/literal/`ora`/`lan`/`utawa`/
  banding/aritmetika. Data cithakan jinising `json` lewat
  modul `data`.
- Cache kompile kaca dengan muat ulang otomatis di dev;
  produksi cache penuh tanpa pengawasan berkas;
  `--tanpa-cache` untuk memburu bug cache; `--priksa`
  memeriksa situs tanpa melayani.

## API `nganggo skrip`

Halaman tingkat atas jalan setiap panjaluk. API persisnya
dijelaskan satu per satu di
[dokumentasi/26-situs-skrip.md](dokumentasi/26-situs-skrip.md):

- Panjaluk: `cara`, `dalan`, `isi_dalan`, `isi_pitakon`,
  `pitakon_akeh`, `pitakon_utuh`, `isian`, `isian_utuh`,
  `isian_kabeneran`, `jinis_isi`, `isi_mentah`, `json_ana`,
  `json_teks`, `json_utuh`, `sirah`, `titipan`,
  `alamat_klien`, `skema`, `protokol`, `tandha_panjaluk`,
  `nonce_csp`, `arep_json`, `konfig`, `mode`, `pangembangan`.
- Sesi/CSRF: `sapa`, `sapa_teks`, `tandha_csrf`, `csrf_bener`,
  `csrf_isian`, `sesi_jupuk`, `sesi_simpen`, `sesi_busak`,
  `pesen_sapisan_simpen`, `pesen_sapisan_jupuk`, `gawe_sesi`,
  `metu_sesi`.
- Unggahan: `cacah_bageyan`, `jeneng_bageyan`,
  `jeneng_berkas_bageyan`, `jinis_bageyan`, `ukuran_bageyan`,
  `berkas_unggahan`,
  `simpen_unggahan(indeks, wadhah_relatif, ekstensi_diidini) -> asil`.
- Wangsulan: `sirah_pasang`, `titipan_pasang`,
  `titipan_busak`, `cara_diidini`, `miwiti`, `kirim`,
  `rampung`, `kaca`, `teks`, `json`, `json_saka`,
  `pesen_json`, `galat`, `galat_json`, `alih`, `alih_kode`,
  `kosong`, `berkas`, `berkas_tampil`,
  `cithakan(jeneng, data: &json) -> asil`,
  `cithakan_kaca(kode, jeneng, data: &json)`, `lolos`,
  `lolos_atribut`, `alamat_aman`, pembantu `html_*`.

## Contoh

`contoh-situs-skrip/` adalah situs lengkap: beranda
cithakan+rangka+komponen+perulangan+`yen`, daftar barang,
kaca dinamis `[id]` (id tidak dikenal 404), formulir GET
pitakon + POST CSRF sesudah masuk, login demo `budi` /
`sandi-contoh` (bisa diganti lingkungan `JOWO_SANDI_CONTOH`,
pemeriksaan di `_pustaka/data_situs.jowo`), sesi + `sapa` +
pesen sapisan, metu POST+CSRF, unggah aman txt/png/jpg maks
2 MiB ke `_data/unggahan` lewat `simpen_unggahan`, JSON API
GET/POST dengan cara lain 405, mili streaming, ajeg
`/ajeg/gaya.css` + ETag, 404 khusus, cookie titipan
`kunjungan`, sirah `X-Situs-Jowo`, dan contoh XSS aman lewat
`{{ jeneng }}`. Struktur inti/tampilan/data dipetakan ke
halaman `.jowo` / `_cithakan` / `_pustaka`.

Dokumentasi baru: [dokumentasi/26-situs-skrip.md](dokumentasi/26-situs-skrip.md)
(mulai 15 menit di HP, struktur+routing, konfig, API, sesi/
CSRF, unggahan, cithakan+XSS, cache dev/produksi, deploy HP
dan server, keamanan, migrasi `web.rute_*`, Windows,
batas jujur). Entri scripting ditambah di
`dokumentasi/README.md`, `README.md`,
`dokumentasi/referensi-perintah.md`,
`dokumentasi/referensi-modul.md`, dan `KAMUS.md`, ditandai
v0.23.0.

## Batas jujur

- Bukan PHP penuh; tidak ada WebSocket di mode skrip
  (WebSocket event tetap di mode handler `web`).
- Spawn proses halaman per panjaluk; paling banyak 512 kaca
  per situs; badan biner dan streaming berbatas.
- Kode halaman tepercaya, bukan sandbox multi-tenant.
- Windows satu worker; angka beban Linux tidak
  berlaku di sana.
- Login contoh adalah demo; situs sungguhan memakai cithakan
  Argon2id modul `layanan`.

## Bukti (VM Linux x86_64 loopback, 22 Desember 2026)

- Suite scripting `uji/situs_skrip_e2e.py`: run penuh
  terakhir sesudah semua perbaikan **113/113 lulus,
  0 gagal, 0 dilewati** (loopback VM, binari paket).
  Run sebelumnya menemukan unggahan_wates diabaikan,
  token CSRF segar bisa gugur, dan owahan berkas sajrone
  reload dev bisa ilang ketimpa potret watch anyar
  (kaca dibusak nalika host diganti tetep dilayani);
  ketiganya diperbaiki dan suite penuh dijalankan ulang.
  Cakupan: routing/dinamis/404/405/ajeg
  ETag-Range/traversal/symlink, query/form/JSON/cookie/
  sesi/flash/CSRF/unggahan/redirect/streaming/echo,
  cithakan escaping-XSS/rangka/komponen/loop/kondisi/galat
  baris, cache/reload dev vs produksi/priksa, worker 2 sesi
  bersama, h2c, CORS/CSP/HSTS/rate-limit/metrik/sehat/siyap,
  galat terisolasi/timeout 504, TLS berkas openssl lokal,
  contoh situs priksa+smoke login.
- IDE scripting `uji/ide_jowo_0230_e2e.py`: 63/63 lulus.
- Regresi saringan `uji/kabeh.py` (web, situs 36/36,
  layanan x3, server publik fondasi 29/29 + lanjutan
  59/59, TLS/ACME, bersama 57/57, produksi 34/34,
  contoh produksi, Hansip 69/69, kata17 84/84, contoh
  kata 279/279, modulo 10/10, rename 65/65, tahap
  4a 462/462, 4b 780/780, 4c 50/50, 4d, IDE 63/63,
  webkit_trapan): semua lulus kecuali trapan 95/96,
  satu gagal lama identik v0.22.0 (loader WebView2
  tersalin saat sekadar impor trapan di Windows).
  Backend asli oracle Rust diselaraskan untuk pinjam
  sauntara (&panggilan(...)) padha backend Jowo, supaya
  oracle bisa mbangun kompiler gen1 maneh.
- Bootstrap kompiler genA=genB byte-identik VM Linux
  x86_64, SHA-256
  17b9a3a43ad0ccef37fe46f1cd449cb405cc17a83d1850235c756e460ec9452c.
- Beban loopback `uji/beban_situs_skrip.py`, worker 4,
  20 sambungan keep-alive, 5 detik per skenario, produksi:
  halo 163,8 rps p50 110,08 ms p95 240,29 p99 295,91;
  cithakan 137,1 rps p50 137,88 p95 305,69 p99 377,52;
  sesi SQLite 148,3 rps p50 100,81 p95 264,01 p99 478,79;
  ajeg CSS 1.499,0 rps p50 5,52 p95 64,00 p99 72,16.
  Semua kode 200, galat sambungan 0. RSS supervisor+host
  87,9 MiB, fd 13. Soak campuran 30 detik halaman halo
  5.059 panjaluk, galat 0, RSS tetap 87,9 MiB. Ini jauh di
  bawah handler web biasa (ribuan rps di v0.22.0) karena
  spawn proses halaman per panjaluk; pool halaman persisten
  adalah langkah berikutnya bila kecepatan ini kurang.
- Paket delapan artefak + SHA terbangun; audit isi dan
  audit ekstraksi bersih lulus, termasuk qemu aarch64
  --version, Wine jowo.exe --version + kompile program kecil
  + hasil jalan, contoh situs dari zip priksa/beranda/ajeg/
  404/SIGTERM keluar 0, .deb qemu --version. SHA v0.22.0
  utuh tidak tertimpa.
- Belum terbukti: HP Redmi A5 dan PC Windows,
  WebView2, internet publik, Let's Encrypt produksi untuk
  mode skrip. Paket/skrip v0.22.0 dan lebih lama jangan
  dipakai untuk v0.23.0.
