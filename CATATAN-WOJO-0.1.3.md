# Catatan rilis Wojo v0.1.3 — pustaka jadi paket/library

> **Ringkasan (historis):** Catatan rilis **Wojo v0.1.3** (16 Desember
> 2026). Isi utama: refactor struktur pustaka baku menjadi paket/library
> (`pustaka/<modul>/utama.jowo` plus 14 shim nama lama di `lawas/`),
> tanpa perubahan sintaks, kata kunci, atau nama `nganggo`. Status/batas:
> bukti VM (regresi 48 suite lulus); Wojo v0.1.3 belum dicoba di HP
> sungguhan saat itu, begitu juga PC Windows, Wayland, dan internet
> sungguhan. Penjelasan di bawah diterjemahkan ke bahasa Indonesia;
> contoh kode dan nama berkas/API historis dipertahankan apa adanya.

16 Desember 2026. Rilis refactor struktur atas permintaan pemilik
proyek: pustaka baku dirapikan menjadi paket/library, bukan lagi berkas
datar di tingkat atas. Sintaks, kata kunci, dan semua nama `nganggo`
**tidak berubah**; kode yang jalan di v0.1.2 dengan nama modul tetap
menulis nama yang sama persis. Cache gaya CSS v0.1.2 ada di
`CATATAN-WOJO-0.1.2.md`, Hansip v0.1.1 di `CATATAN-WOJO-0.1.1.md`;
perilaku persisnya di `SPESIFIKASI.md` §10.

Pemilik proyek mengonfirmasi pada 16 Desember 2026 malam bahwa **v0.1.2
di HP Redmi A5 lancar sekali tanpa kendala, termasuk editor dan
kompilenya**. Itu bukti HP v0.1.2, bukan v0.1.3. **Wojo v0.1.3 belum
dicoba di HP sungguhan; PC Windows sungguhan, Wayland, dan internet
sungguhan juga belum.**

Daftar paket final dan SHA-256-nya ada di
`wojo-0.1.3-SHA256SUMS.txt` di samping paket, sengaja **bukan** SHA
yang ditulis di dalam paket atau pohon sumber ini.

## Sebelum dan sesudah

Sebelum (v0.1.2 dan sebelumnya, sejak tata letak v0.20.0/v0.22.0):
21 berkas `.jowo` datar di tingkat atas `pustaka/`, ditambah bagian
web yang disembunyikan di `njero/`:

```text
pustaka/
  css.jowo  data.jowo  dhata.jowo  gambar_swara.jowo  gui.jowo
  html.jowo  http.jowo  jagad_maya.jowo  javascript.jowo  json.jowo
  layanan.jowo  media.jowo  pandeleng.jowo  proses.jowo
  sistem.jowo  situs.jowo  socket.jowo  tanggal.jowo
  unicode.jowo  web.jowo  webkit.jowo
  njero/
    css.jowo  html.jowo  javascript.jowo  situs.jowo
```

Sesudah (v0.1.3): 25 berkas `.jowo` — tujuh modul utama menjadi paket
wadah dengan `utama.jowo`, bagian web tinggal di dalam paketnya
sendiri, empat belas nama lama di `lawas/`, tanpa berkas `.jowo`
tingkat atas dan tanpa `njero/` lagi:

```text
pustaka/
  README.md
  web/
    utama.jowo  html.jowo  css.jowo  javascript.jowo  situs.jowo
  gui/utama.jowo
  data/utama.jowo
  sistem/utama.jowo
  media/utama.jowo
  layanan/utama.jowo
  webkit/utama.jowo
  lawas/
    html.jowo  css.jowo  javascript.jowo  situs.jowo  http.jowo
    socket.jowo  jagad_maya.jowo  pandeleng.jowo  dhata.jowo
    json.jowo  unicode.jowo  proses.jowo  tanggal.jowo
    gambar_swara.jowo
```

`pustaka/README.md` menjelaskan tata letak itu di tempatnya sendiri.
Wadah `pustaka/` utuh tetap wajib di samping binari `wojo` (atau
ditunjuk `WOJO_PUSTAKA`); program hasil kompile tetap tidak membutuhkan
`pustaka/` saat jalan.

## Resolver eksplisit, tanpa fallback

Nama modul baku tetap dipesan, dan sekarang dipetakan secara eksplisit:

- modul utama (`web`, `gui`, `data`, `sistem`, `media`, `layanan`,
  `webkit`) ke `pustaka/<nama>/utama.jowo`;
- nama lama (empat belas di atas) ke `pustaka/lawas/<nama>.jowo`.

**Tidak ada fallback** ke tata letak datar lama
(`pustaka/<nama>.jowo` atau `pustaka/njero/`). Akibatnya disengaja
dan harus jelas:

- **Instalasi campur gagal jelas.** Binari `wojo` v0.1.3 di samping
  `pustaka/` lama yang masih datar/dengan `njero/` tidak akan diam-diam
  memakai berkas lama itu; impor modul baku gagal dengan galat yang
  menyebut sebabnya. Ganti binari dan `pustaka/` bersamaan, satu paket.
- **Impor kutip ke jalur berkas pustaka lama putus.** Kode yang menulis,
  misalnya, `nganggo "pustaka/njero/html.jowo"` atau jalur datar
  `pustaka/<nama>.jowo` dengan kutip tidak menemukan berkasnya lagi.
  Jalur berkas di dalam `pustaka/` itu **bukan API** dan tidak pernah
  dijanjikan; API-nya adalah nama `nganggo`. Impor kutip ke berkas
  proyek sendiri (`nganggo "modul/alat.jowo" dadi alat`) tidak berubah
  sama sekali.

## Kompatibilitas `nganggo`

Semua nama persis sama seperti v0.1.2. Kode baru tetap cukup tujuh
modul utama:

```wojo
nganggo web
nganggo gui
nganggo data
nganggo sistem
nganggo media
nganggo layanan
nganggo webkit
```

Dan kode lama tetap boleh memakai nama lamanya tanpa diubah —
`nganggo html`, `css`, `javascript`, `situs`, `http`, `socket`,
`jagad_maya`, `pandeleng`, `dhata`, `json`, `unicode`, `proses`,
`tanggal`, `gambar_swara` — termasuk alias `dadi`. Tidak ada nama yang
dibuang, tidak ada nama baru yang harus dihafalkan, dan tidak ada
perubahan sintaks, tanda tangan, atau perilaku yang dijanjikan rilis
ini: ini refactor struktur, bukan runtime baru dan bukan salinan
logika. Implementasi `.jowo` HTML/CSS/JavaScript/situs yang sama
sekarang tinggal di `pustaka/web/`, `web/utama.jowo` meneruskannya
dengan awalan, dan shim di `lawas/` meneruskan berkas yang sama tanpa
awalan.

Jujurnya, **`lawas/` bukan arsip mati utuh.** Beberapa berkasnya tetap
bahan modul utama: `web` memakai `lawas/http.jowo`,
`lawas/socket.jowo`, dan `lawas/jagad_maya.jowo`; `data` memakai
`lawas/json.jowo` dan `lawas/unicode.jowo`; `sistem` memakai
`lawas/tanggal.jowo`. Karena itu `lawas/` tidak boleh dibuang dari
paket meskipun kode baru tidak diajari nama lama, dan nama wadahnya
tidak berarti isinya sudah tidak dipakai.

## Extension native tetap di dalam kompiler

Berkas `.jowo` di paket utama dan `lawas/` benar-benar dibaca dan
diurai kompiler setiap modul diimpor, dan memuat deklarasi/tetapan Wojo
sungguhan. Tetapi runtime native-nya — Rust dan FFI GTK, WebKit,
OpenSSL, TCP, Win32, dan kawan-kawannya — **tetap extension internal
kompiler** (`_gui`, `_http`, `_socket`, `_css`, dan seterusnya),
seperti `_json` di CPython. Tata letak paket ini tidak membuat pustaka
baku utuh Wojo, tidak membuat runtime-nya berkas `.jowo`, dan bukan
klaim 100% Rust. Extension berawalan `_` tetap hanya boleh diimpor dari
dalam pustaka baku; kode pengguna yang menulis `nganggo _gui` ditolak.

## Cara pasang

Satu perintah:

```bash
bash pasang-wojo-0.1.3.sh
```

Skrip pasang **v0.1.2 dan yang lebih lama jangan dipakai untuk
v0.1.3**: tata letak `pustaka/`-nya sudah beda dan resolver-nya tidak
punya fallback datar, jadi paket dan skrip harus satu versi.

Prasyarat tetap seperti sebelumnya. Mengompile program `.jowo` baru
butuh `rustc` di mesin itu — ini kompiler, bukan interpreter — dan
wadah `pustaka/` utuh di samping `wojo`. Di Linux, `gui` dan editor
butuh runtime GTK3 (`libgtk-3.so.0` bersama Cairo, tanpa paket `-dev`)
hanya bila dipakai; `webkit` butuh WebKitGTK 4.1, `layanan` butuh
OpenSSL/SQLite/Argon2 (PostgreSQL menambah libpq dan servernya),
`media` butuh `ffmpeg`/`ffprobe`, dan `ts_` di `web` butuh Node atau
Bun — semuanya hanya bila bagian itu benar-benar dipakai. Prasyarat
Windows di `WINDOWS.md`.

## Bukti

Regresi pohon v0.1.3 di VM (16 Desember 2026): `uji/kabeh.py` penuh
**48 lulus, 0 gagal, 0 dilewati tingkat suite**. Jujurnya, di awal
larian itu WebKit/mingw/Wine/PostgreSQL belum ada di VM sehingga
bagian internal suite terkait dilewati; sesudah prasyarat tersedia
suite itu diulangi: `cli` 78 OK termasuk WebKit native,
`modul_ringkas` 30/30, `windows` 38/38 cross-compile + Wine di Xvfb,
`postgres` 48/48 sungguhan (PostgreSQL 16.16), `contoh_produksi`
18/18; 8 suite WebKit jalan di larian penuh (WebKitGTK 2.52.6).
Angka lain: `struktur_pustaka` 41/41, `cache_css` 181/181, `hansip`
69/69, `fuzz_kompiler` 9242/9242, editor 197, hex editor 73,
`gui_lengkap` 148, bita 95/95, modul 40/40, `cargo test` 10/10.

Daftar paket final v0.1.3 dan SHA-256-nya ada di
`wojo-0.1.3-SHA256SUMS.txt` di samping paket, sengaja bukan SHA yang
ditulis di dalam paket ini (SHA berubah begitu ditulis ke dalamnya).
Status verifikasi paket bersih dilaporkan bersama paket finalnya,
bukan diklaim lebih dulu di dalam pohon sumber ini.

Angka v0.1.2 — regresi, benchmark loopback, dan konfirmasi HP Redmi
A5 di atas — tetap angka dan bukti rilis itu, bukan klaim baru untuk
v0.1.3.

## Batasan jujur

- Ini refactor struktur saja: tidak ada fitur bahasa baru, tidak ada
  API baru, tidak ada perubahan tingkat produksi, dan tidak ada bukti
  keamanan atau beban baru. Batas 512 sambungan, satu ulir per
  sambungan, belum epoll/HTTP2, satu proses, SQLite satu penulis, dan
  semua checklist `PRODUKSI.md` tetap. HTTP `web` tetap lokal atau di
  belakang proxy yang dipercaya, bukan internet publik.
- Jalur berkas di dalam `pustaka/` bukan API, dan rilis ini membuktikan
  sebabnya: jalurnya berubah, nama `nganggo`-nya tidak. Yang bergantung
  pada jalur kutip lama harus pindah ke nama modul.
- `lawas/` masih memuat bahan modul utama (`web` dari
  `http`/`socket`/`jagad_maya`, `data` dari `json`/`unicode`,
  `sistem` dari `tanggal`), jadi wadah itu belum bisa dianggap hanya
  kompatibilitas yang mudah dibuang.
- Runtime native Rust/FFI tetap extension internal kompiler; pustaka
  baku belum utuh Wojo.
- HP v0.1.3 belum dicoba. PC Windows sungguhan, Wayland, internet
  sungguhan, dan soak berjam-jam juga belum; bukti Windows yang ada
  tetap cross-compile ditambah Wine di Xvfb menurut `WINDOWS.md`,
  bukan PC sungguhan.
