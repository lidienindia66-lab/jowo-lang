# Rancangan Bahasa Jawa Serbaguna

> **Ringkasan (arsip historis):** Rancangan awal bahasa ini sebagai
> bahasa serbaguna (desktop GUI, backend server, olah data, olah media),
> ditulis pada masa Jawascript v0.5–v0.7 lalu diperbarui sampai
> v0.14.0–v0.16.0. Isi utama: keadaan `jawac` v0.7, bukti selesai
> v0.5–v0.7, daftar yang saat itu belum ada, dan pembaruan v0.9.0 serta
> v0.14.0–v0.15.0. Status: historis, bukan panduan dan bukan keadaan
> sekarang — banyak daftar "belum ada" di dalamnya sudah terwujud
> sesudahnya; keadaan dan batas kini di `README.md`, `SPESIFIKASI.md`,
> dan `PRODUKSI.md` di akar.

> **ARSIP HISTORIS — bukan panduan Jowo sekarang.** Dokumen ini
> ditulis untuk Jawascript lama dan isinya dipertahankan apa adanya:
> nama `jawa`/`jawac`, berkas `.jawa`, dan perintah di dalamnya adalah
> riwayat, **bukan format Jowo kini**. Sejarah nama: Jawascript sampai
> v0.25.0, Wojo v0.1.0–v0.1.5 (binari `wojo`, `wojo.proyek`), lalu
> **Jowo mulai v0.2.0** (*Jowo, ditempa kaya wojo*): binari `jowo`,
> berkas `.jowo`, proyek `jowo.proyek`, env `JOWO_*`. Berkas `.jawa`
> dan proyek `wojo.proyek`/`jawa.proyek`/`jawac.proyek` ditolak dan
> dimigrasikan dengan `piranti/migrasi-jowo.py` (kontraknya di
> catatan rilis versi itu di akar). Alat migrasi kata kunci lama yang
> disebut `piranti/migrasi-jawa.py` di bawah sekarang bernama
> `piranti/migrasi-tembung-kunci.py` dan menggarap berkas `.jowo`.
> Panduan kini: `README.md` dan `SPESIFIKASI.md` di akar.

Tujuan: satu bahasa Jawa yang dapat dipakai untuk aplikasi desktop GUI,
backend server, olah data, dan olah media.

## Keadaan jawac v0.7 (riwayat; binari kini `jawa` sejak v0.14.0)

Sudah ada lexer, parser/AST, struktur, daftar, `cocogake`, input,
borrow checker leksikal, socket TCP, backend HTTP v0.4, dan sejak v0.5:

- **Import multifile** — `nganggo "modul/alat.jawa" dadi alat`, lalu
  `alat.fungsi(...)`, `alat.Struktur { ... }`, `alat.KONSTANTA`. Jalur
  relatif terhadap berkas yang mengimpor, transitif, diamond dimuat satu
  kali, siklus/berkas hilang/tabrakan alias ditolak jelas. Modul hanya
  berisi nganggo/fungsi/struktur/konstanta literal. Borrow checker dan
  codegen memahami tanda tangan antar modul.
- **Olah data** — `nganggo data`, tipe `tabel`: CSV berkutip benar, JSON
  array objek, saring, urutake, jumlah/rata-rata/min/maks/etung,
  kelompokake, ekspor CSV/JSON. Bukan SQLite.
- **Olah media** — `nganggo media` lewat ffmpeg/ffprobe eksternal tanpa
  shell: info, ukuran, potong gambar, ireng-putih, putar, konversi,
  potong audio/video, ekstrak audio, thumbnail. Galat sebagai teks.
- **GUI desktop Linux** — `nganggo gui`, GTK3 native lewat FFI: jendela,
  label, input, checkbox, tombol dengan callback fungsi Jawa (termasuk
  dari modul lain), timer, status, simpan data. Windows belum; Termux/
  Android bukan target GUI ini.

- **Web (v0.6)** — `nganggo web`: transpile TypeScript lewat Node
  (`stripTypeScriptTypes` mode transform, diprobe sungguhan) atau Bun,
  bangun folder situs HTML/CSS/JS/aset dengan penulisan ulang specifier
  `.ts` jadi `.js`, layani dari backend Jawa, jalankan JS/TS sisi server
  dengan timeout, buka browser sistem. Bukan web engine/browser, bukan
  pemeriksaan tipe (itu butuh `tsc`), belum JSX/TSX/bundling/npm.

- **WebKit (v0.7)** — `nganggo webkit`: WebKitWebView asli (WebKitGTK
  4.1 sistem) di jendela GTK3 dengan toolbar, http/https/file/HTML,
  riwayat, JavaScript asinkron, status/galat. Linux desktop saja, bukan
  Chromium/Android WebView, library tidak dibundel.

Sintaks rancangan lama `data.waca_csv(...)` dan `gui.jendela(...)` kini
nyata, dengan API persis di README. Backend HTTP tetap fungsi bawaan;
`nganggo web` adalah lapisan TypeScript/situs di atasnya.

## Bukti selesai v0.5

- `uji/serbaguna_e2e.py`: import transitif/diamond/struktur/konstanta dan
  tujuh kasus galat; absensi CSV dengan nilai persis dan laporan CSV/JSON;
  media lokal diverifikasi ffprobe (resize PNG/JPEG, crop, grayscale,
  putar, WebP, potong audio/video, ekstrak audio, thumbnail); GUI di Xvfb
  (jendela mapped, klik, callback menyimpan CSV, target ARM64 ditolak).
- `uji/backend_e2e.py` dan contoh lama tetap lulus.
- GUI belum diuji di desktop sungguhan; ARM64/Redmi A5 lihat README.
- `uji/web_e2e.py` (v0.6): situs TypeScript multifile dibangun dan
  dilayani backend Jawa, JavaScript hasilnya dieksekusi di Node dengan
  DOM tiruan + fetch sungguhan, JS/TS sisi server, timeout, TS rusak,
  tabrakan, symlink, dan alat tidak ada.
- `uji/webkit_e2e.py` (v0.7): WebKitGTK asli di Xvfb merender HTTP lokal,
  JS halaman + JS dari Jawa, bali/maju/muat maneh, load_html, file://,
  galat, screenshot, campuran gui+webkit, target ARM64 ditolak; HTTPS
  example.com 200 diuji manual di VM. Desktop sungguhan belum.

## Yang masih belum ada

1. Package manager, modul pihak ketiga, FFI umum untuk pengguna.
2. Result/Option dan operator `?`, enum, trait, generic, closure umum,
   integer murni, map, daftar kosong.
3. Backend: HTTPS, SQLite, async, keep-alive, multipart, sesi/auth.
   Web: pemeriksaan tipe `tsc`, JSX/TSX, bundling, tsconfig, paket npm,
   web engine buatan sendiri (WebKit sistem sudah ditanam sejak v0.7).
4. Data: SQLite, gabung tabel, kolom hitungan, tanggal.
5. Media: gabung video, teks/filter lanjutan, timeout, codec pilihan.
6. GUI: Windows, grid/scroll/dialog/menu/tabel, event selain klik/timer.
   WebKit: Windows/Android, tab, unduhan, dialog, sandbox opt-in.

Urutan berikutnya terserah kebutuhan nyata, bukan janji production-ready.

## Pembaruan v0.9.0

Nama di atas adalah nama v0.5–v0.7; nama baku sekarang di `KAMUS.md`
(`dhata`, `gambar_swara`, `pandeleng`, `jagad_maya`, `webkit`,
`layanan`), alias lama yang deprecated tetap diterima. Yang dari daftar
"masih belum ada" kini ada di v0.9.0: `utuh` i64/`pecahan`, `pamilih`,
`asil`/`mbokmenawa`/`?`, `peta`, dhaptar kosong, galat berbaris, dan
`layanan` Linux native (HTTPS OpenSSL, SQLite, WebSocket teks,
multipart < 1 MiB, sesi memori, Argon2id). Yang tetap belum: trait,
generic buatan pengguna, closure umum, package manager, async/
keep-alive/HTTP/2, rate limit/CSRF, tsc/JSX/bundling, GUI Windows,
tab WebKit, sandbox opt-in. Bukan production-ready; HP belum v0.9.0.
Lihat README/SPESIFIKASI/AUDIT-KEAMANAN.

## Pembaruan v0.14.0–v0.15.0

Bagian di atas riwayat v0.5–v0.9. Sejak itu: alat proyek dan pengerasan
v0.13.0, lalu v0.14.0 binari `jawa` (bukan `jawac`), CLI langsung/REPL,
cekelan, deklarasi umum, watak/nglakoni, gandhengan, `rakit_tulisan`.
v0.15.0 mengganti kata kunci jadi `iki`/`deklarasi` (kata lama
`ayo`/`kriya`/`fungsi` galat migrasi; catatan migrasi lama) dan menambah
berkas gawan; bagian riwayat di atas memakai nama jamannya
(`fungsi`, `data`, `tabel`, …), bukan sintaks sekarang. Keadaan sekarang dan batasnya
di README/SPESIFIKASI/PRODUKSI, bukan di dokumen rancangan ini.
v0.15.0 terverifikasi di HP sungguhan 13 Desember 2026 (skrip uji
10/10 untuk yang diuji). v0.16.0 menambah NLL, generic/trait yang
lebih utuh, dan ulir/async di VM; HP belum v0.16.0. Keadaan sekarang
di README/SPESIFIKASI/PRODUKSI, bukan di dokumen rancangan ini.
