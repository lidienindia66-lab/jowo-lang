# Catatan Jowo v0.42.0

24 Desember 2026. Rilis ini mengganti kata global lama
`jembar` menjadi `wadah`, menambah data bersama berpengaman
`wadah umom`, mendokumentasikan 57 kata khusus satu per
satu, dan memperbaiki loop fallback IDE yang dilaporkan
dari HP pada v0.41.0.

## Wadah dan wadah umom

- `wadah nama: tipe = literal` menggantikan `jembar`
  sebagai global. `wadah` biasa adalah global
  salinan/cache per worker/proses: tiap worker proses
  terpisah punya salinannya sendiri.
- `wadah umom nama: pengaman = gawe_*(literal)` adalah
  data bersama **satu proses**: semua fiber/async dalam
  proses yang sama melihat obyek yang sama. Antarworker
  yang berupa proses terpisah tetap salinan
  masing-masing; `wadah umom` tidak diklaim sebagai
  memori bersama antarproses.
- Pengaman `wadah umom` wajib, salah satu dari
  `atom_utuh`, `tandha_atom`, `kancing<T>`,
  `kancing_waca<T>`, `kunci_waca<T>` lama,
  `sapisan<T>`, atau `kancing_async<T>`. Tanpa pengaman
  ditolak Hansip; pengaman tanpa `umom` juga ditolak,
  penugasan ulang `wadah umom` ditolak, dan
  inisialisasinya hanya `gawe_*` dengan literal yang
  cocok.
- API pengaman berpola `gawe_*` (membuat), `karo_*`
  (memakai isi di dalam cekelan), `isi_*`, `ana_*`,
  `waca_*`, `coba_cekel_*`, dan `culake_*`, misalnya
  `gawe_kancing`/`karo_kancing`,
  `gawe_sapisan`/`isi_sapisan`/`ana_sapisan`/
  `waca_sapisan`/`karo_sapisan`, dan
  `gawe_kancing_async`/`coba_cekel_kancing_async`/
  `karo_kancing_async`/`culake_kancing_async`.
- Kata lama `jembar` sebagai deklarasi global ditolak
  Hansip dengan sebab dan cara memperbaikinya, bukan
  alias diam-diam. Ubah proyek lama dengan:

  ```bash
  jowo migrasi --priksa folder-proyek
  jowo migrasi folder-proyek
  ```

  Migrasi sadar sintaks: komentar, tulisan, dan nama
  lebar `jembar` (misalnya lebar gambar) tidak dirusak.
- Data bersama ini milik inti bahasa. Laras tetap hanya
  framework di atasnya.
- `umom` adalah pengubah `wadah`, bukan kata ke-58.
  Hitungan tetap 57 kata aktif/kontekstual (21 inti +
  6 resmi + 30 kontekstual).

## Dokumentasi 57 kata

Baru: `dokumentasi/30-kata-kunci.md` menjelaskan 57 kata
khusus satu per satu — arti singkat, contoh kecil,
fungsi dan kegunaan, serta bedanya dengan kata terkait,
termasuk `wadah` lawan `iki`/`tetep`/`wadah umom`.
Contoh `contoh/02-resmi/04-wadah.jowo` dan
`contoh/02-resmi/05-wadah-umom.jowo` menyertainya.

## Blocker IDE HP v0.41.0

Laporan HP: editor terjebak membuka mode Native (GTK)
di proot lalu trap, berulang tiap startup. Akarnya loop
fallback: satu sesi Raster yang berakhir abnormal
membuat startup memaksa Native, Native-nya gagal, dan
penanda startup tidak mencatat mode yang gagal sehingga
tidak pernah kembali ke Raster.

Perbaikan v0.42.0: penanda startup mencatat mode yang
gagal, mode cadangan yang juga gagal tidak diulang, dan
startup berikutnya kembali ke Raster/mode tersimpan
dengan pemberitahuan. Log startup memuat `mode_awal`
dan `mode_aktif` yang akurat.

Untuk v0.41.0 yang masih terpasang, jalan sementaranya:

```bash
rm ~/.config/jowo/editor-startup-penanda.txt
jowo-editor
```

Perbaikan ini teruji di VM (regresi `ide_proot` 5/5),
tetapi **belum terbukti di HP** sampai pengguna
menjalankan v0.42.0 di perangkatnya.

## Hasil uji inti (VM)

Di mesin pengembangan (VM Linux x86_64), 24 Desember
2026:

- `wadah_umom` 20/20
- `ide_proot` 5/5
- registry builtin 43 pemeriksaan OK
- migrasi kata 12/12
- async inti 14/14
- Hansip 69/69
- keamanan 63/63 + 100/100 + 35/35
- Laras async 44/44
- contoh kata 278/278

## Hasil uji final (VM)

- Bootstrap dari ekstraksi bersih paket source:
  gen2=gen3=gen4 byte-identik, nol Rust dengan jebakan
  PATH (rustc/cargo/cc/gcc/clang/as/ld tidak terpanggil).
  Rantai seed: v0.41.0, lalu binari transisi beralias
  sementara, migrasi ke `wadah`, alias dicabut.
- Binari jowo/ngarep/editor tiga target deterministik;
  qemu aarch64 dan Wine menjalankan --version serta
  mengompile dan menjalankan halo.
- Soak contoh glowing dan Ruang Jowo di loopback VM:
  galat 0, login 10 akun Ruang Jowo berhasil.
- Audit paket dan ekstraksi bersih dari arsip persisnya
  lulus; SHA256SUMS memuat 10 berkas.
- Paket tetap nol Rust: tidak ada Cargo, berkas .rs,
  atau jowo-rust di paket dan source pengguna.
- Bukti ini VM/qemu/Wine. HP Android, PC Windows, dan
  internet publik belum terbukti untuk v0.42.0.

Koordinator rilis mengisi bagian ini dari hasil
menjalankan alat rilis final sebelum paket dinyatakan
siap.

## Batas bukti

Bukti di atas dari VM Linux x86_64. Menjalankan
v0.42.0 di HP Android (Ubuntu/Debian ARM64) dan PC
Windows sungguhan belum terbukti, termasuk perbaikan
loop fallback IDE pada perangkat sungguhan. Jowo belum
diaudit independen dan tidak diklaim aman mutlak.

## Paket

Linux `.deb` (aarch64 dan amd64), Windows `.tar.gz`,
source lengkap, source IDE, contoh, skrip
pasang/uji/bootstrap khusus v0.42.0. Jangan memakai
skrip atau paket v0.41.0 untuk versi ini. Di HP:

```bash
bash pasang-jowo-0.42.0.sh && bash uji-jowo-0.42.0.sh
bash bootstrap-jowo-0.42.0.sh
```
