# Catatan Jowo v0.30.0 — data template bertipe penuh

> **Arsip historis rilis ini.** Angka dan sebutan di
> dalamnya catatan masa itu, bukan petunjuk atau klaim
> untuk Jowo sekarang. Keadaan sekarang ada di README.md.

Rilis sesudah v0.29.0, menindaklanjuti persetujuan pengguna
23 Desember 2026 13.11 WIB: "Buat seperti rancangan itu"
(handler membuat wangun/struct dan memberikannya langsung
ke API template bertipe). Ditambah perintah pengguna
13.31–13.32 WIB: contoh web tentang Jowo seperti Ruang
Jowo dengan 10 akun contoh dan halaman Unduh Jowo.
**Laras tetap hanya framework**; fondasi umumnya milik
inti Jowo. **Belum secepat Rust** untuk semua skenario —
angka jujurnya di bawah. Template Laras benchmark naik
dari 3.844 ke **10.740 rps** (±2,8×, 49% Laravel Rust
21.975 pada harness yang sama, dari 18%) karena data
handler tidak lagi JSON dinamis; sisa selisih ada di
jalur handler/framework Laras, database inti, dan
template inti lawan Axum.

## API final

Handler membuat wangun data dan memberikannya langsung:

```jowo
wangun DataKaryawan:
    jeneng: tulisan
    gaji: utuh
    aktif: kabeneran

iki data_kaca: DataKaryawan = DataKaryawan {
    jeneng: "Arin", gaji: 7500000, aktif: bener}
laras.cithakan_bertipe(klien, p, 200,
    "karyawan.cithakan", data_kaca)
```

Template tetap sederhana (`{{ jeneng }}`, `{{ gaji }}`,
`{% yen aktif %}`). Saat `jowo laras bangun`/`mlaku`/
`priksa`, generator di kompiler menghasilkan fungsi
render langsung di `cithakan_kompile.jowo` dengan akses
field langsung (`d.jeneng`, `d.gaji`, `d.aktif`).
**Tidak ada JSON, lookup nama, atau pemeriksaan tipe per
interpolasi pada jalur cepat.** Angka diformat menurut
tipenya, loop berjalan di atas `dhaptar` bertipe, cabang
dan komponen/rangka bertipe nyata.

- `laras.cithakan_bertipe(klien, p, kode, jeneng, data)`
  — render + kirim respons; konteks framework
  (csrf/sesi/flash) dibangun hanya menurut kebutuhan
  template, sama seperti jalur JSON terkompile.
- `laras.cithakan_render_bertipe(jeneng, data, csrf)`
  — render menjadi tulisan tanpa mengirim respons.
- `laras.model_kabeh_bertipe(model, tuladha)` dan
  `laras.model_golek_bertipe(model, id, tuladha)` —
  baris database langsung menjadi wangun bertipe tanpa
  objek JSON baris; `tuladha` wangun kosong penentu tipe
  (Jowo tidak punya cara statis watak). Varian
  `*_bebarengan` untuk handler async dan varian
  `*_saka` penunjuk deklarasi juga tersedia.
- Tipe yang didukung: `tulisan`, `utuh`, `pecahan`,
  `kabeneran`, `mbokmenawa<T>` (opsional/null),
  `dhaptar<T>`, wangun bersarang, dan field `json`
  (tetap lewat helper JSON lama). Sel NULL model menjadi
  `OraAna` untuk `mbokmenawa<T>` dan gawan
  (`""`/`0`/`0.0`/`salah`) untuk field non-opsional,
  persis perilaku model JSON lama; jinising sel yang
  salah tetap galat jelas.
- Field template yang hilang atau salah tipe ditolak
  saat bangun dengan pesan Jawa berkas:baris + `Ndandani:`
  (menyebut wangun, berkas definisi, daftar field).
  Data yang tidak bisa diresolusi jinisingnya, template
  tak aman dikompile untuk panggilan bertipe, dan
  `{{ data }}` juga galat bangun jelas dengan saran
  memakai `laras.cithakan()` JSON.
- **API JSON lama tetap ada** sebagai fallback
  kompatibilitas berlabel: `laras.cithakan(...)` dengan
  data JSON, fallback dinamis template tak aman, mode
  pangembangan edit langsung, dan saklar
  `LARAS_CITHAKAN_DINAMIS=1`. Produksi vs dinamis
  byte-sama ternormalisasi token CSRF (teruji).

## Arsitektur: inti Jowo vs Laras

### Inti Jowo (bisa tanpa Laras)

- **Helper tampil bertipe** (`pustaka/web/cithakan.jowo`):
  16 fungsi `web.cithakan_bertipe_tampil_*` untuk
  isi/atribut/alamat/mentah × tulisan/utuh/pecahan/
  kabeneran. Escaping XSS per konteks ditentukan saat
  generate; format tampil mengikuti jalur dinamis persis
  (kabeneran `bener`/`salah`, pecahan `7500.5` → `7500.5`,
  `5000.0` → `5000`, alamat `javascript:` → `#`).
- Hansip/lifetime/drop/refcount/COW tidak dilemahkan:
  dispatch bertipe memakai watak `CithakanBertipe`/
  `ModelBertipe` dan impl hasil generate yang diperiksa
  Hansip seperti kode biasa; struct tanpa impl ditolak
  Hansip.

### Laras (framework saja, di atas inti)

- Watak `CithakanBertipe`/`ModelBertipe`, API
  `cithakan_bertipe`/`cithakan_render_bertipe`/
  `model_*_bertipe` di `pustaka/laras/utama.jowo`.
- Generator bertipe di kompiler Laras CLI
  (`kompiler/laras_cli.jowo`): memindai proyek, meresolusi
  wangun data/model, memvalidasi semua field terpakai,
  menghasilkan render langsung + impl watak +
  `dadi_json_bertipe` (untuk jalur dinamis) +
  `saka_sel_bertipe` (pemetaan kolom model). Proyek
  tanpa `_bertipe` tidak membayar pemrosesan apa pun.
- Contoh glowing (`contoh-laras/`) dan scaffold
  `jowo laras gawe` memakai jalur bertipe utama:
  priksa contoh glowing melaporkan 7 template JSON
  terkompile + 1 fallback berlabel (`rangka.cithakan`)
  + **6 cithakan bertipe, 3 model**. JSON yang tersisa
  di contoh adalah kontrak JSON berlabel komentar
  (API, unggah foto, props Inertia-ala, statistik).
- Dokumentasi: `dokumentasi/27-laras.md` bab 19
  (template bertipe, bahasa Indonesia ramah pemula).

## Contoh web Ruang Jowo (baru)

`contoh-ruang-jowo/` — contoh web Laras tentang Jowo
seperti Ruang Jowo, memakai data template bertipe penuh
jalur utama: beranda glowing "Jowo, ditempa kaya wojo",
penjelajah sintaks + contoh kode, kamus 57 kata
aktif/kontekstual yang bisa dicari/disaring, tipe data,
Hansip, async inti, "Laras hanya framework", benchmark
bergrafik dari angka final v0.30.0, artikel/tutorial dan
contoh proyek dari database, login, dashboard, CRUD
artikel/contoh kode/kegiatan belajar sesuai peran, SEO
dasar (meta/OpenGraph/robots/sitemap), mode
pangembangan, dan produksi aman menolak sandi demo/
secret kosong.

Seed tepat **10 akun contoh** yang benar-benar bisa
login sesudah migrasi+seed; seed idempoten dan tidak
menimpa akun yang sudah diubah. Sandi demo hanya lokal:

| Username | Email | Sandi demo lokal | Peran |
|---|---|---|---|
| `admin` | admin@ruang-jowo.contoh | `sandi-admin-ruang-jowo` | admin |
| `sari` | sari@ruang-jowo.contoh | `sandi-sari-contoh` | penulis dokumentasi |
| `ratna` | ratna@ruang-jowo.contoh | `sandi-ratna-contoh` | penulis tutorial |
| `bimo` | bimo@ruang-jowo.contoh | `sandi-bimo-contoh` | pengajar |
| `joko` | joko@ruang-jowo.contoh | `sandi-joko-contoh` | pengajar/pembuat contoh |
| `wulan` | wulan@ruang-jowo.contoh | `sandi-wulan-contoh` | penguji |
| `agus` | agus@ruang-jowo.contoh | `sandi-agus-contoh` | pembuat contoh |
| `dewi` | dewi@ruang-jowo.contoh | `sandi-dewi-contoh` | pengguna biasa |
| `rudi` | rudi@ruang-jowo.contoh | `sandi-rudi-contoh` | pengguna biasa |
| `maya` | maya@ruang-jowo.contoh | `sandi-maya-contoh` | pelajar |

Priksa contoh: 21 template terkompile, 0 fallback,
19 cithakan bertipe/18 model. Screenshot desktop dan
HP beranda/benchmark/kamus/unduh ada di folder kerja
rilis.

Halaman **Unduh Jowo** (`/unduh`): daftar rilis v0.30.0
(.deb + pasang/uji utama Ubuntu/Debian ARM64 HP, zip
aarch64/Linux x86_64/Windows/uji Windows, contoh,
source Jowo, source IDE, SHA256SUMS) dengan versi,
platform, dan perintah siap salin-tempel. Berkas rilis
diletakkan di folder `unduhan/` contoh saat deploy
(tidak ditanam ke zip contoh); bila ada, halaman
menampilkan ukuran + SHA-256 dari berkas nyata dan
tautan mengunduh dengan Content-Disposition dan
proteksi traversal; bila belum ada, petunjuk jelas
tanpa tombol palsu. Admin mengelola daftar rilis dari
dashboard; pengguna biasa hanya melihat/mengunduh.
Batas jujur: berkas teks (.sh/.txt) membawa
Content-Disposition attachment persis; berkas biner
(.zip/.deb) dialihkan ke berkas statis agar byte utuh
(Range/ETag ada) tetapi respons akhir belum membawa
Content-Disposition — kandidat API framework berikutnya
(`laras.wangsul_berkas`). Jangan taruh berkas rahasia di
`unduhan/`.

## Benchmark ulang (harness/metode baseline yang sama)

VM Ubuntu x86_64 loopback, 4 worker, generator sama,
HTTP/1.1 keep-alive, 20 sambungan (tunggu 20/100/400/
1.000), pemanasan 1 detik, ukur 3 detik, 3 putaran
bergantian, median, isi respons identik byte-for-byte.
**Bukan HP Redmi A5.** Aplikasi benchmark Laras `/kaca`
diubah menjadi data bertipe penuh (`dhaptar<Barang>` +
`cithakan_bertipe`) — perubahan itu fitur yang diukur;
isi respons tetap persis.

### Laras (framework) lawan Laravel, rps

| Skenario | Laras v0.30.0 | Laras v0.29.0 | Laravel Rust | Laravel PHP |
|---|---:|---:|---:|---:|
| Halo | 19.764 | 21.167 | 22.321 | 146 |
| JSON | 19.717 | 19.591 | 22.653 | 152 |
| Template/kaca | **10.740** | 3.844 | 21.975 | 140 |
| Database | 12.011 | 12.489 | 14.154 | 154 |
| CRUD | 2.795 | 3.118 | 3.468 | 115 |
| Sesi | 4.205 | 4.510 | 1.994 | 138 |
| Statis 4 KiB | 12.028 | 12.018 | 7.018 | 20.008 |
| Tunggu 1.000 sambungan | 12.013 | 13.283 | 15.102 | 57 |

Laras template kini 49% Laravel Rust (dari 18%), halo
89%, JSON 87%, CRUD 81%, database 85%, sesi dan statis
mengalahkan Laravel Rust. Terhadap Laravel PHP skenario
dinamis 24–212× (statis nginx menang). Angka halo/CRUD/
sesi/tunggu sedikit di bawah v0.29.0 masih dalam sebaran
antarputaran VM, bukan regresi terbukti. Semua pembanding
diukur ulang di jalan yang sama.

### Jowo inti (tanpa Laras) lawan Axum/C, rps

| Skenario | Jowo inti v0.30.0 | Axum | C |
|---|---:|---:|---:|
| Halo | 21.367 | 27.465 | 29.593 |
| JSON | 22.963 | 27.021 | 28.240 |
| Template | 17.915 | 25.162 | 26.191 |
| Database | 12.552 | 21.334 | 25.914 |
| CRUD | 3.303 | 612 | 7.410 |
| Sesi | 3.561 | 3.081 | 9.707 |
| Statis 4 KiB | 18.222 | 24.688 | 26.922 |
| Tunggu 1.000 sambungan | 13.401 | 17.375 | 18.675 |

Inti halo 78% Axum, template 71%, database 59%.
Bahasa median ms: fib 25,2 lawan Rust 11,8; dhaptar 153
lawan 39; peta 697 lawan 579; alokasi 59 lawan 8,1.
Kompile kecil 111 ms, binari 49.520 byte.

### Contoh glowing (produksi, 4 worker, 20 keep-alive)

Beranda **8.423 rps** (v0.29.0: 7.711), statistik async
5.967 rps. Soak beranda + halaman karyawan sesudah login
+ API: **1.103.561 permintaan, 0 galat**, 125 detik.

## Sisa selisih Rust (jujur)

Belum secepat Rust untuk template Laras (49% Laravel
Rust; inti kaca 17.915, jadi sisa ada di jalur handler/
framework), database inti (59% Axum), template inti
(71%), halo inti (78%), dan alokasi/dhaptar/fib bahasa.
Langkah berikutnya yang masuk akal: overhead handler
Laras, alokasi inti, jalur database inti, atau audit
keamanan/fuzzing/soak — pilihan pengguna.

## Pengujian

- Suite baru `uji/cithakan_bertipe_030_e2e.py`:
  **42/42** (tipe lengkap, loop/indeks/kapisan/
  pungkasan, bersarang, komponen, kalebu, rangka,
  escape XSS isi/atribut/alamat/mentah, CSRF, sapa,
  flash sekali, render bertipe, produksi vs dinamis
  byte-sama, pangembangan edit langsung, galat bangun
  field hilang/salah tipe, model bertipe + OraAna,
  anti-bocor antarpermintaan, fallback JSON lama).
- Laras 128/128, Laras async 44/44, Laras CLI 135/135,
  scripting 113/113, pool scripting 42/42, async inti
  12/12, web async 11/11, layanan async 24/24, server
  publik 29/29, lanjutan 59/59 — semua lulus.
- Bootstrap gen1=gen2=gen3 byte-identik (SHA-256
  `1a14bab7…`), VM Linux x86_64.
- Contoh glowing: priksa/bangun produksi, login admin,
  tambah karyawan, beranda — lolos.
- Contoh Ruang Jowo: priksa/bangun, migrasi+seed dua
  kali idempoten (tetap 10 akun), login kesepuluh akun
  cookie/form + redirect dashboard, otorisasi admin vs
  pengguna, CRUD, CSRF, unduh berkas nyata + SHA cocok,
  traversal ditolak — lihat README contoh.
- Soak glowing 1.103.561 permintaan 0 galat.
- Audit ekstraksi bersih, qemu aarch64, Wine/PE, source
  IDE tiga target, SHA — di laporan rilis.

## Berkas rilis dan perintah HP

Paket v0.30.0 lengkap tanpa menimpa v0.29.0, tanpa hex
editor: `jowo-0.30.0.deb`, `pasang-jowo-0.30.0.sh`,
`uji-jowo-0.30.0.sh`, `jowo-aarch64-v0.30.0.zip`,
`jowo-linux-x86_64-v0.30.0.zip`,
`jowo-windows-amd64-v0.30.0.zip`,
`jowo-0.30.0-source.zip`, `ide-jowo-source-v0.30.0.zip`,
`contoh-jowo-v0.30.0.zip` (termasuk `contoh-ruang-jowo/`
dengan folder `unduhan/` hanya README),
`jowo-0.30.0-SHA256SUMS.txt`. Skrip pasang/uji hanya
untuk v0.30.0; jangan pakai skrip 0.29.0 untuk 0.30.0.

Ubuntu HP (siap salin-tempel, dari folder berisi .deb
dan kedua skrip):

```bash
bash pasang-jowo-0.30.0.sh && bash uji-jowo-0.30.0.sh
```

## Bukti dan batas

Bukti rilis ini: VM x86_64 loopback (suite, benchmark,
soak, bootstrap), qemu aarch64, dan Wine/PE untuk paket.
**Belum terbukti**: HP Redmi A5 pengguna,
sungguhan, PC Windows, internet publik, Let's Encrypt
produksi, PostgreSQL bersama pada rilis ini, benchmark
HP aarch64. Contoh Ruang Jowo siap deploy tetapi belum
online; publikasi membutuhkan domain dan server pengguna.
