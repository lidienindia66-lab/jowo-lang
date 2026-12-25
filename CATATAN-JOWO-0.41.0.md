# Catatan Jowo v0.41.0

24 Desember 2026. Rilis ini lahir dari laporan pemakaian di HP
dan dari pekerjaan mempercepat titik lemah server. Isinya
perbaikan yang terasa langsung, bukan fitur baru besar.

## Yang diperbaiki

- **403 formulir di HP — akarnya ketemu.** Log dari HP
  menunjukkan `POST /laras/mlebu 403 sebab=asal` dengan
  `Asal sing ditampa: null` dan Host `127.0.0.1:8767`:
  browser HP mengirim `Origin: null` untuk formulir
  same-origin loopback. Sekarang asal `null` hanya diterima
  bila alamat situs loopback (`127.0.0.1`, `localhost`,
  `[::1]`) dan `Sec-Fetch-Site` (bila ada) `same-origin`
  atau `none`. Token CSRF/sesi tetap wajib diperiksa
  sesudahnya, jadi formulir cross-site, dari berkas lokal,
  atau token salah tetap 403. Pesan 403 sekarang menyebut
  sebab persis dan `Ndandani:`-nya.
- **IDE tidak menampilkan binari hasil Bangun.** CLI memang
  menghasilkan `asil/contoh-laras` (terbukti di HP), tetapi
  pohon proyek IDE berhenti di folder perantara yang
  tertutup, atau folder proyek aktifnya bukan folder Laras.
  Sekarang sesudah Bangun pohon membuka rantai folder sampai
  `asil/`, dan bila hasil berada di luar pohon, pohon pindah
  ke folder proyek Laras. Saringan pohon dibersihkan. Panel
  hanya menyatakan berhasil bila CLI benar-benar menyebut
  binari hasilnya; binari lama tidak dianggap hasil baru.
  Panel juga menyebut `jowo` mana yang dipakai IDE dan
  menawarkan perintah jalan uji lokal yang persis.
- **Binari Laras dari folder `asil/`.** Binari di
  `<proyek>/asil/<nama>` sekarang mengenali folder proyek
  induknya, jadi menjalankannya dari folder `asil/` membaca
  `laras.konfig`, database, dan template yang benar. Nama
  aplikasi pada pesan contoh diperbaiki (`contoh-laras`,
  bukan `conto-laras`). Pesan rahasia kosong membedakan uji
  lokal (`LARAS_MODE=pangembangan ./asil/contoh-laras`,
  loopback saja) dari produksi (rahasia acak sendiri di
  berkas lingkungan 0600 atau pengelola rahasia; jangan
  ditulis di `laras.konfig` atau riwayat perintah). Gerbang
  produksi publik tidak dilemahkan.
- **IDE mencari `jowo` pemasangan tanpa root** di
  `~/.local/jowo/usr/lib/jowo/jowo` dan `~/.local/bin/jowo`
  juga, bukan hanya `/usr`.

## Kecepatan

Titik lemah yang diperbaiki di inti, Laras hanya framework:

- Tabrakan hash rute membuat sebagian rute memindai daftar
  rute satu-satu tiap permintaan; tabel hash rute sekarang
  memakai probing linear.
- Penulisan JSON untuk teks bersih dan kunci objek bersih
  tidak lagi membayar escape per aksara.
- Header tanggal tidak lagi membaca jam epoch tiap respons;
  ia memakai jam monoton reactor dan hanya membaca ulang
  saat detik berganti.
- Pool stack fiber menyusut saat reactor idle, jadi memori
  sesudah ledakan sambungan tidak tertahan terus.
- Decode kejadian epoll per kata, bukan per byte.

Angka hasil uji Jowo sendiri ada di README dan ringkasan
hasil uji yang menyertai paket.

## Ukuran

Kenapa berkas Jowo terasa makin besar: yang besar bukan
program hasil kompile — program halo 16.688 byte, tanpa
simbol dan tanpa section header. Yang besar adalah paket
bahasanya sendiri: binari kompiler (semua modul, Hansip,
backend tiga target), editor, folder `pustaka/` berisi
source modul (sekitar 4,8 MiB sebelum kompresi, termasuk
font raster sekitar 447 KiB), dan — ini yang paling boros —
`jowo-ngarep` yang selama ini salinan kompiler kedua
(10.489.320 byte pada paket amd64 v0.40.0) padahal isinya
subprentah `priksa`/`kompile` yang sudah ada di binari
`jowo`. Di paket Linux v0.41.0 `jowo-ngarep` menjadi symlink
ke `jowo`, jadi satu salinan kompiler hilang dari hasil
pasang. Binari aarch64 memang lebih besar dari x86_64
(instruksi tetap 4 byte dan codegen belum sepadat x86_64);
itu pekerjaan lanjutan, bukan disembunyikan.

## Hasil uji

- Regresi v0.41.0: 17/17 (IDE/pohon `asil`, binari dari
  `asil/`, login produksi cookie jar `127.0.0.1` dan
  `localhost`, `Origin: null` loopback lolos, cross-site/
  host publik/token salah tetap 403).
- Regresi v0.40.0 tetap 21/21; template bertipe 42/42;
  registry builtin lulus.
- Bootstrap ekstraksi bersih gen2=gen3=gen4 byte-identik,
  nol Rust.
- Audit paket, ekstraksi bersih, dan SHA dijalankan pada
  paket final; angkanya di ringkasan hasil uji yang
  menyertai paket.

## Batas bukti

Bukti utama VM Linux x86_64 loopback/Xvfb, kompile silang
aarch64 dan Windows, qemu/Wine bila tersedia. belum terbukti
di HP Android dan PC Windows sungguhan untuk versi ini,
termasuk perbaikan 403 dan tampilan `asil/` di IDE pada
perangkat sungguhan. Jowo belum diaudit independen dan
tidak diklaim aman mutlak.

## Paket

Linux `.deb` (aarch64 dan amd64), Windows `.tar.gz`, source
lengkap, source IDE, contoh, skrip pasang/uji/bootstrap
khusus v0.41.0. Di HP:

```bash
bash pasang-jowo-0.41.0.sh && bash uji-jowo-0.41.0.sh
bash bootstrap-jowo-0.41.0.sh
```
