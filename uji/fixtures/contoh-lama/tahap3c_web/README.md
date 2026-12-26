# Contoh Tahap 3C: web, HTTP, dan TCP

> **Fixture historis** untuk uji regresi, bukan contoh
> pengguna sekarang. Contoh pengguna ada di `contoh/`.

Contoh ini membuktikan modul `web` — server HTTP, rute, dan soket
TCP — jalan di backend asli Jowo v0.8.0 (Tahap 3C) tanpa `rustc`,
tanpa browser, dan tanpa internet. Semua sambungan hanya ke
`127.0.0.1` di mesin sendiri.

Satu berkas `utama.jowo`, dua mode:

- **Mode uji** (tanpa argumen): program menjalankan dirinya
  sendiri sebagai server latar dengan `sistem.lakokake_latar`,
  menunggu sampai port bisa disambung, mengirim permintaan HTTP
  mentah lewat soket TCP (`GET /`, `GET /karyawan/7` untuk rute
  `:id`, dan `POST /echo` formulir), memeriksa jawabannya, selalu
  mematikan dan membuang server latarnya, lalu mencetak
  `HASIL: LULUS` atau `HASIL: GAGAL ...` dan keluar sendiri.
  Mode ini yang dipakai untuk uji otomatis.
- **Mode server** (argumen `server`): menjalankan server rute
  sungguhan sampai kamu menghentikannya dengan Ctrl+C. Rutenya
  `GET /` (halaman HTML), `GET /karyawan/:id` (JSON), dan
  `POST /echo` (formulir `jeneng=...` dibalas JSON). Mode ini
  untuk dibuka di browser.

Port kedua mode dari lingkungan `JOWO_UJI_PORT`, bawaan `18765`.
Bila port itu sudah dipakai program lain, ganti lewat lingkungan
itu, misalnya `JOWO_UJI_PORT=18766`.

Mode uji harus menemukan jalur programnya sendiri untuk
dijalankan latar. Urutannya: lingkungan `JOWO_UJI_PROGRAM` bila
disetel, lalu jalur program ini sendiri di Linux, lalu berkas
bernama `tahap3c_web`/`tahap3c_web.exe` (atau `utama`/`utama.exe`)
di folder binari atau folder kerja. Karena itu kompile hasil
contoh ini dengan nama `tahap3c_web` (Windows:
`tahap3c_web.exe`), atau setel `JOWO_UJI_PROGRAM` ke jalur hasil
kompile kamu. Menjalankan lewat `jowo utama.jowo` saja tidak
cukup untuk mode uji, karena yang akan jalan latar adalah
kompiler `jowo`, bukan contoh ini — contoh menolaknya dengan
pesan `HASIL: GAGAL ...` yang jelas.

## Linux dan HP (Linux ARM64)

Kompile backend asli (tanpa `rustc`), lalu jalankan mode uji:

```bash
jowo --backend=asli -o tahap3c_web contoh/tahap3c_web/utama.jowo
./tahap3c_web
```

Hasil yang diharapkan:

```text
GET / 200, GET /karyawan/7 200, POST /echo 200 ing port 18765
HASIL: LULUS
```

Mode server untuk dibuka di browser HP:

```bash
./tahap3c_web server
```

lalu buka `http://127.0.0.1:18765/` dan
`http://127.0.0.1:18765/karyawan/7`. Berhenti dengan Ctrl+C.
Di Linux, Ctrl+C/SIGTERM menghentikan server dengan rapi
(graceful).

Backend Rust sudah dihapus pada v0.34.0: `--backend=rust` adalah galat migrasi.

## Windows

Kompile backend asli Windows (dari Linux, atau di Windows
dengan `jowo.exe` paket Windows — tanpa Rust):

```bash
jowo --backend=asli --target x86_64-pc-windows-gnu -o tahap3c_web.exe contoh/tahap3c_web/utama.jowo
```

Di Windows, taruh `tahap3c_web.exe` di folder yang bisa
dijalankan lalu jalankan dari terminal Windows:

```powershell
.\tahap3c_web.exe
```

Hasil yang diharapkan sama: baris `GET / 200, ...` lalu
`HASIL: LULUS`, dan program keluar sendiri. Mode server:

```powershell
.\tahap3c_web.exe server
```

lalu buka `http://127.0.0.1:18765/` di browser. Di Windows
tidak ada berhenti rapi lewat sinyal; Ctrl+C mematikan proses
servernya langsung. Itu perbedaan yang disengaja, bukan galat.

## Keterbatasan contoh ini

- Alamat backend asli hanya IPv4/`localhost` tanpa DNS/IPv6;
  contoh memakai `127.0.0.1`. Backend Rust menerima hostname
  dan IPv6.
- Server backend asli memakai putaran peristiwa `poll` satu
  ulir: banyak sambungan dilayani bergantian, tetapi pangolah
  yang memblokir menahan sambungan lain selama ia jalan. Backend
  Rust memakai satu ulir per sambungan. Keduanya bukan klaim
  internet publik skala besar; HTTP `web` untuk lokal atau di
  belakang proxy tepercaya, TLS ada di modul `layanan`.
- Contoh ini tidak membuktikan apa pun soal HP/PC Windows
  sungguhan sampai kamu menjalankannya di sana dan melihat
  `HASIL: LULUS` sendiri.
