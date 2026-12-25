# Jowo v0.8.0 — Tahap 3C: Web, HTTP, dan TCP Pindah

> **Ringkasan:** Catatan rilis **Jowo v0.8.0** (19 Desember 2026),
> versi yang berlaku sekarang. Isi utama: Tahap 3C memindahkan
> **web/HTTP/TCP** sesudah Tahap 3B. Deklarasi API-nya kini
> terlihat di berkas `.jowo` pustaka dan logika backend aslinya
> ditulis dalam Jowo, sehingga program yang memakai `web`
> (halaman, rute, server HTTP, soket TCP, alat `ts_`) bisa
> dikompile `--backend=asli` Linux x86_64/aarch64 dan PE Windows
> tanpa `rustc`. Sintaks, API publik, dan baseline API tidak
> berubah; backend Rust tetap fitur penuh. Ini **bukan** lepas
> Rust total dan bukan seluruh Tahap 3 selesai. Bukti baru
> VM/Wine/qemu; HP ARM64 dan PC Windows sungguhan
> untuk v0.8.0 belum terbukti.

19 Desember 2026. Rilis Tahap 3C di atas v0.7.0, atas pilihan
pemilik melanjutkan Tahap 3 pustaka pindah per modul.

## Yang benar-benar pindah

Baseline API tidak berubah. Nama publik utama dan shim lama sama
persis: `web.html_…`, `web.css_…`, `web.js_…`, `web.rute_…`,
`web.http_…`, `web.socket_…`, `web.ts_…`, dan shim `html`, `css`,
`javascript`, `situs`, `http`, `socket`, `jagad_maya` dengan nama
lamanya. Yang berubah hanya sumber deklarasi dan badan backend
aslinya:

| Bagian | Deklarasi satu sumber kebenaran | Logika backend asli |
|---|---|---|
| Alat web/TypeScript | `pustaka/lawas/jagad_maya.jowo` (`njero _web`, 7 deklarasi) | `pustaka/web/ts_asli.jowo` |
| Soket TCP | `pustaka/lawas/socket.jowo` (`njero _socket`, 9 deklarasi) | `pustaka/web/asli.jowo` |
| HTTP | `pustaka/lawas/http.jowo` (`njero _http`, 49 deklarasi) | `pustaka/web/asli.jowo` |
| Rute/situs | `pustaka/web/situs.jowo` (`njero _situs`, 13 deklarasi) | `pustaka/web/asli.jowo` |
| Cache gaya CSS | `pustaka/web/css.jowo` (`njero _css`, 2 deklarasi) | `pustaka/web/asli.jowo` |

- Tabel statis Rust untuk kelima extension itu dihapus; registry
  API dibangun dari blok `njero` di berkas `.jowo` di atas.
- `pustaka/web/asli.jowo` adalah logika backend asli yang ditulis
  Jowo: pengurai (parser) HTTP, rute `:param`, berkas statis
  anti-traversal, unggahan mengalir, catatan (log) JSON yang
  aman, metrik/kesehatan, batas per alamat IP, putaran server,
  situs, dan cache CSS. `pustaka/web/ts_asli.jowo` adalah logika
  `ts_` (alat TypeScript/HTML/CSS/JS lewat Node atau Bun
  eksternal). Keduanya logika Jowo nyata, bukan facade.
- Jalur backend asli tidak memakai `native/web.rs` atau
  `native/dhasar.rs`. Backend Rust tetap memakai runtime native
  itu dengan perilaku lama, jadi tidak ada fitur yang turun demi
  migrasi.
- Kontrak server dipertahankan di kedua backend: keep-alive,
  anti-slowloris dengan tenggat header/isi, berhenti rapi
  (graceful) SIGTERM/SIGINT di Linux, unggahan mengalir di atas
  1 MiB, log JSON tanpa rahasia, metrik/kesehatan, batas per-IP,
  berkas statis anti-traversal, rute `:param`, galat rapi
  400/404/405/413/431/500/503, penolakan `Content-Length` +
  `Transfer-Encoding` bersamaan, dan galat penangan tidak
  menjatuhkan server. Batas sambungan 1..512, bawaan 64, tetap.
- Node/Bun untuk `ts_` tetap eksternal, hanya dicari saat
  dipanggil, dan tidak dibundel — sama seperti sebelumnya.

Yang masih primitif OS, dinyatakan jujur: primitif `web_os_*` di
runtime tertanam backend asli — soket listen/accept/connect/
read/write/close/shutdown, `poll`, alamat peer/lokal, nonblok,
timeout, signalfd SIGINT/SIGTERM di Linux, acak, dan buka
browser. Primitif itu kecil, aman, dan tidak membuka unsafe
bebas ke kode pengguna. Kompiler Jowo sendiri tetap Rust.

## Perbedaan concurrency dan batas jujur

- **Concurrency backend asli berbeda dari backend Rust, dan
  tidak diklaim setara.** Backend asli memakai putaran peristiwa
  `poll` satu ulir: banyak sambungan dilayani bergantian dalam
  satu ulir, sehingga penangan yang memblokir (kerja berat,
  tidur, panggilan lama) menahan sambungan lain selama ia jalan.
  Backend Rust memakai satu ulir per sambungan. Untuk situs
  lokal dan proxy tepercaya ini cukup; untuk penangan berat
  bersamaan, backend Rust masih pilihan yang lebih kuat.
- Alamat backend asli hanya IPv4/`localhost` tanpa DNS dan tanpa
  IPv6. Backend Rust menerima hostname dan IPv6. Program yang
  mengikat atau menyambung ke hostname/IPv6 harus memakai
  backend Rust, atau memakai alamat IPv4 langsung.
- Di Windows tidak ada berhenti rapi lewat sinyal: Ctrl+C
  mematikan proses server langsung. Graceful SIGTERM/SIGINT
  hanya Linux.
- HTTP `web` tetap untuk lokal atau di belakang proxy tepercaya,
  bukan klaim internet publik skala besar. TLS/HTTPS tetap di
  modul `layanan` (Linux), bukan di `web`.

## Yang belum pindah

Tahap 3 adalah multi-rilis. Modul berikutnya yang belum pindah,
sesuai urutan rencana:

1. layanan (OpenSSL, SQLite, Argon2, libpq);
2. GUI/WebKitGTK di Linux;
3. GUI/WebView2 di Windows.

Kompiler Jowo sendiri masih ditulis Rust, backend Rust tetap
bawaan fitur penuh, dan belum ada self-hosting/bootstrap. Jangan
membaca rilis ini sebagai “Jowo sudah lepas Rust total”.

## Contoh baru

`contoh/tahap3c_web/utama.jowo` deterministik, tanpa browser dan
tanpa internet, dua mode dalam satu berkas. Tanpa argumen (mode
uji) program menjalankan dirinya sendiri sebagai server latar
(`sistem.lakokake_latar`) di port lingkungan `JOWO_UJI_PORT`
(bawaan 18765), menunggu port bisa disambung, mengirim
permintaan HTTP mentah lewat soket TCP ke `GET /`,
`GET /karyawan/7` (rute `:id`), dan `POST /echo` (formulir),
memeriksa jawabannya, selalu mematikan server latarnya, lalu
mencetak `HASIL: LULUS` atau `HASIL: GAGAL ...` dan keluar
sendiri. Argumen `server` menjalankan server rute sungguhan
untuk dibuka di browser. Kompile dengan nama `tahap3c_web`
(Windows `tahap3c_web.exe`) supaya mode uji menemukan programnya
sendiri, atau setel `JOWO_UJI_PROGRAM`; rincian di
`contoh/tahap3c_web/README.md`.

```bash
jowo --backend=asli -o tahap3c_web contoh/tahap3c_web/utama.jowo
./tahap3c_web
./tahap3c_web server
jowo --backend=asli --target x86_64-pc-windows-gnu -o tahap3c_web.exe contoh/tahap3c_web/utama.jowo
```

## Regresi baru dan bukti pengujian

Hasil uji v0.8.0 di VM: suite Tahap 3C 95/95, backend asli 47/47, backend PE/Wine 47/47, struktur pustaka 43/43, njero 49/49, modul ringkas 30/30, Hansip 69/69, typeck 94/94, modul 40/40, Tahap 3A 14/14, Tahap 3B 14/14, situs 36/36, html/css/js 38/38, produksi server 34/34, web (ts_) lulus, dan cargo test 12/12; beban loopback VM 200 permintaan keep-alive: backend Rust 0,011 detik (sekitar 18.565 permintaan/detik), backend asli 0,147 detik (sekitar 1.364 permintaan/detik) — angka loopback VM bersama, bukan janji internet. Contoh
`contoh/tahap3c_web` mode uji berhenti sendiri dengan
`HASIL: LULUS` di backend asli Linux, PE Windows lewat Wine, dan
aarch64 lewat qemu (di dalam suite Tahap 3C). Regresi penuh
semua suite `uji/kabeh.py` tidak dijalankan; yang dijalankan
suite relevan di atas.

Bukti di atas adalah VM/Wine/qemu-aarch64, **bukan** HP Redmi A5,
PC Windows sungguhan untuk v0.8.0. Itu menunggu
uji pemilik dengan paket dan skrip uji v0.8.0 di bawah.

## Paket penuh v0.8.0

Paket v0.7.0 tidak ditimpa. Rilis penuh v0.8.0 setara pola
v0.7.0: uji Windows satu klik, Windows AMD64, Linux x86_64,
aarch64, `.deb` ARM64 dan source terpisah, skrip pasang/uji
0.8.0, SHA256, dan dokumentasi Indonesia. Folder `pustaka/`
wajib satu versi dengan binari `jowo`/`jowo.exe`; jangan
mencampur pustaka v0.7.0 dengan binari v0.8.0 karena logika
Tahap 3C ada di `pustaka/web/asli.jowo` dan
`pustaka/web/ts_asli.jowo`.

Paket v0.8.0: uji Windows sekitar 3,6 MB, Windows AMD64
sekitar 4,9 MB, Linux x86_64 sekitar 10,0 MB, aarch64 sekitar
11,5 MB, `.deb` ARM64 sekitar 2,4 MB, dan source sekitar
3,0 MB, ditambah `pasang-jowo-0.8.0.sh`, `uji-jowo-0.8.0.sh`,
dan `jowo-0.8.0-SHA256SUMS.txt` berisi SHA-256 tiap paket.

Cara uji pengguna:

`UJI-JOWO.bat`. Hasil diharapkan `HASIL: LULUS`, termasuk kompile
dan jalan contoh Tahap 3C backend asli.

HP Linux ARM64, `.deb` dan skrip pasang dalam satu folder:

```bash
bash pasang-jowo-0.8.0.sh
bash uji-jowo-0.8.0.sh
```

Skrip pasang/uji versi lama hanya untuk versinya sendiri; jangan
memakai skrip 0.7.0 untuk paket 0.8.0.
