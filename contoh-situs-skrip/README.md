# Contoh situs skrip Jowo v0.23.0

Situs lengkap mode scripting Jowo: berkas halaman `.jowo`
langsung menjadi dalan (route), seperti , dengan
cithakan (template) di `_cithakan/`, data di `_pustaka/`, dan
berkas ajeg (statis) di `ajeg/`. Penjelasan satu per satu ada
di [dokumentasi/26-situs-skrip.md](../dokumentasi/26-situs-skrip.md).

## Menjalankan di HP (Ubuntu ARM64 proot)

Dari folder hasil ekstrak paket Jowo v0.23.0 yang memuat
folder ini, satu perintah siap salin-tempel:

```bash
cd contoh-situs-skrip && jowo layani
```

Lalu buka browser HP ke `http://127.0.0.1:8767/`. Berhenti
dengan Ctrl-C. Periksa situs tanpa melayani:

```bash
cd contoh-situs-skrip && jowo layani --priksa
```

Di Windows, dari folder hasil ekstrak paket Windows:

```powershell
cd contoh-situs-skrip
..\jowo.exe layani
```

Lalu buka `http://127.0.0.1:8767/` di browser. Jaga binari
`jowo`/`jowo.exe` dan folder `pustaka/` tetap bersama satu
versi v0.23.0; paket/skrip v0.22.0 dan lebih lama jangan
dipakai untuk contoh ini.

## Akun demo

- Jeneng: `budi`
- Sandi: `sandi-contoh`

Ini akun demo untuk belajar di mesin sendiri. Sandinya bisa
diganti tanpa mengubah kode, dari lingkungan:

```bash
cd contoh-situs-skrip && JOWO_SANDI_CONTOH=sandi-gantiku jowo layani
```

Jangan pakai pola ini untuk situs sungguhan: login sungguhan
menyimpan cithakan Argon2id lewat modul `layanan`, bukan
membandingkan sandi mentah. Lihat `_pustaka/data_situs.jowo`.

## Isi situs

| Dalan | Berkas | Isi |
|---|---|---|
| `/` | `index.jowo` | Beranda: cithakan + rangka + komponen + perulangan, sapaan pitakon `?jeneng=`, cookie kunjungan, sirah `X-Situs-Jowo`, pesen sapisan |
| `/barang` | `barang/index.jowo` | Daftar barang |
| `/barang/1` … `/barang/3` | `barang/[id].jowo` | Halaman dinamis; id lain dijawab 404 |
| `/mlebu` | `mlebu.jowo` | Masuk demo + CSRF + sesi |
| `/metu` | `metu.jowo` | Keluar lewat POST + CSRF |
| `/formulir` | `formulir.jowo` | GET pitakon; POST CSRF hanya sesudah masuk |
| `/unggah` | `unggah.jowo` | Unggah aman txt/png/jpg maks 2 MiB ke `_data/unggahan` |
| `/api/info` | `api/info.jowo` | JSON API GET/POST; cara lain 405 |
| `/mili` | `mili.jowo` | Wangsulan mili (streaming) |
| `/ajeg/gaya.css`, `/ajeg/contoh.txt` | `ajeg/` | Berkas ajeg dengan ETag |
| dalan lain | `_galat/404.jowo` | 404 khusus situs |
| galat server | `_galat/500.jowo` | 500 khusus situs |

Coba juga contoh XSS yang aman: buka
`http://127.0.0.1:8767/?jeneng=<script>alert(1)</script>` —
nama itu tampil sebagai teks biasa karena `{{ jeneng }}` di
cithakan selalu meloloskan HTML.

## Struktur: inti, tampilan, data

Struktur aplikasi biasa pilihan pengguna adalah `inti.jowo`
(kode utama), `tampilan.jowo` (antarmuka), dan `src/data.jowo`
(database/pengaturan). Situs skrip adalah  berkas-kaca,
jadi padanannya:

- **Inti** = berkas halaman `.jowo` (`index.jowo`,
  `barang/[id].jowo`, dan kawan-kawan): kode tingkat atas
  jalan setiap panjaluk, membaca panjaluk lewat `nganggo skrip`,
  lalu memilih wangsulan.
- **Tampilan** = `_cithakan/*.cithakan`: rangka (layout),
  kaca, dan komponen; data masuk sebagai jinising `json`.
- **Data** = `_pustaka/data_situs.jowo`: data barang dan
  pemeriksaan masuk, padanan `src/data`. Pengaturan situs di
  `layani.konfig`; data hasil jalan server (sesi, unggahan)
  di `_data/`.

Folder berawalan `_` (`_cithakan`, `_pustaka`, `_galat`,
`_data`) dan `layani.konfig` tidak pernah dilayani apa adanya
ke browser. Satu-satunya folder yang dilayani apa adanya
adalah `ajeg/`.

## Keterbatasan

Mode skrip batasnya jelas: tidak ada WebSocket di mode
skrip, setiap panjaluk menjalankan proses halaman sendiri
(spawn per panjaluk), paling banyak 512 kaca, badan biner dan
streaming berbatas, dan kode halaman adalah kode tepercaya —
bukan sandbox multi-tenant. Contoh ini baru terbukti sejauh
yang ditulis di catatan rilis versi itu; HP/internet
publik belum terbukti sampai benar-benar diuji di sana.
