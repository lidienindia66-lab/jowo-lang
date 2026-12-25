# Catatan Jowo v0.43.0

Jowo v0.43.0 adalah tahap stabilitas dan kemudahan sesudah
v0.42.0. Fokusnya IDE yang tidak mengejutkan penggunanya,
pesan galat yang lebih jelas, dokumentasi modul, dan
login/seed contoh yang tidak membingungkan.

## Yang berubah

- **Source dan aset IDE tertanam.** Source IDE menjadi kode
  mesin di binari editor. Aset `aset/`, `aset-raster/`, font
  raster, lisensinya, dan ikon juga tertanam; folder aset di
  samping binari dipakai bila lengkap, bila hilang IDE
  menulis salinan tertanam ke folder konfigurasi pengguna
  (`aset-ide-0.43.0/`) dan memberi tahu di panel/log. Yang
  tetap di luar binari editor adalah folder `pustaka/` di
  samping binari `jowo`, karena kompiler membacanya saat
  mengompile program pengguna. Jadi editor bukan satu berkas
  penuh untuk semua pekerjaan.
- **Startup IDE tidak loop.** Penanda startup mencatat rantai
  dua kegagalan berurutan; dua mode tampilan yang sama-sama
  gagal tidak bergantian tanpa akhir. Proyek/berkas terakhir
  yang hilang disebut jalurnya. Ringkasan Bangun berkas lepas
  menyebut jalur binari dan ukurannya, dan binari lama tidak
  diklaim hasil baru bila kompile gagal.
- **Pesan galat lebih jelas.** Ndandani khusus tidak lagi
  dobel/generik, galat lingkungan diterjemahkan sebabnya dan
  tetap bukan Bosok, template/database Laras memberi
  Ndandani, dan `laras.konfig` divalidasi dengan barisnya.
  Bug `jowo laras gawe-pangolah` yang ditolak sebagai nama
  lama diperbaiki; `gawe-penangan` diarahkan ke nama baru.
- **Alias API lama diarahkan.** Sembilan belas alias builtin
  lama tetap jalan tetapi peling J011 mengarahkan ke nama
  baku, sekali per berkas. Penghapusan alias menunggu
  keputusan pengguna.
- **Dokumentasi dan login/seed.** Bab perintah `jowo laras`,
  `wadah umom`, dan `kancing_async<T>` ditambah/dilengkapi.
  Contoh Laras dan Ruang Jowo membedakan akun demo lokalnya,
  urutan migrasi → seed → mlaku ditulis sebelum kredensial,
  seed menyebut dibuat vs sudah ada/tidak ditimpa, dan mode
  pangembangan memberi peringatan terminal bila akun belum
  seed. Produksi tetap generik dan tidak membocorkan petunjuk
  demo.

## Hasil uji

Bootstrap ekstraksi bersih source final gen2=gen3=gen4
byte-identik (13.103.368 byte), nol Rust dengan jebakan
PATH bersih, deterministik jowo/ngarep/editor/absensi tiga
target, qemu aarch64 dan Wine halo jalan. Soak glowing
199.410 permintaan dan Ruang Jowo 123.654 permintaan,
galat 0, login Ruang 10 akun. Audit paket 3.200 cek 0 gagal, audit ekstraksi bersih
47 cek 0 gagal, SHA256SUMS 10/10 OK.

Angka area yang sudah terukur di VM:

- `ide_stabil_043` 27/27, `ide_proot_042` 5/5,
  `aarch64_trampolin` 3/3 + 1 lewati.
- `galat_api_043` 21/21, Hansip 69/69, registry OK,
  keamanan gerbang 100/100, `wadah_umom` 20/20,
  Laras CLI 135/135.
- `login_seed_043` 30/30 untuk contoh Laras dan Ruang Jowo
  dari salinan bersih.
- `rapikake_peling` 95/96; sisa satu gagal pra-ada
  `wakil-umum_watak` yang sama di seed v0.42.0.

Bukti masih VM Linux x86_64/qemu/Wine/Xvfb. HP Android,
PC Windows, dan internet publik sungguhan belum terbukti
untuk v0.43.0. Ini bukan klaim aman mutlak dan bukan audit
independen.

## Paket

Linux dibuat `.deb`, Windows dibuat `.tar.gz`. Source,
source IDE, dan contoh terpisah. Di HP:

```bash
bash pasang-jowo-0.43.0.sh && bash uji-jowo-0.43.0.sh
bash bootstrap-jowo-0.43.0.sh
```

Jangan memakai skrip/paket v0.42.0 untuk v0.43.0.
