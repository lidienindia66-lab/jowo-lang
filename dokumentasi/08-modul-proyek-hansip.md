# 08 — Modul, proyek, Hansip, dan galat

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


## Tujuan bab ini

Sesudah bab ini kamu bisa:

- memecah program menjadi modul lokal dengan `nganggo`,
- membuat dan membangun proyek dengan `jowo.proyek`,
- membaca pesan galat Hansip dan memperbaikinya,
- merapikan kode dengan `rapikake` dan memeriksa peringatan
  dengan `peling`.

## Konsep: modul

Modul adalah berkas `.jowo` lain yang isinya (variabel dan
upomo) bisa dipakai program utama. Program memakainya
dengan `nganggo`, lalu menyebut isinya dengan awalan nama
modul, misalnya `hitung.karo_pajak(15000)`.

Ada dua macam modul:

- **Modul lokal** buatanmu: `nganggo hitung` mencari
  `hitung.jowo` di folder pengimpor, atau paket folder
  `hitung/utama.jowo`. Bila keduanya ada, impor ditolak rancu —
  pilih satu bentuk.
- **Modul baku** dari pustaka Jowo: `web`, `gui`, `data`,
  `sistem`, `media`, `layanan`, `webkit`, `webview2`. Nama
  baku selalu menunjuk pustaka di samping binari `jowo`;
  berkas lokal bernama sama tidak pernah menimpanya. Jangan
  pisahkan binari dari folder `pustaka/` satu versinya.

Alias dan impor jalur juga bisa: `nganggo hitung dadi etung`
lalu `etung.karo_pajak(15000)`, atau bentuk lama
`nganggo "hitung.jowo" dadi hitung`.

## Kode lengkap: modul lokal

Buat folder `toko-app` berisi dua berkas. Berkas
`toko-app/hitung.jowo`:

```jowo
iki PAJAK_PERSEN = 10

upomo karo_pajak(n: utuh) -> utuh:
    mbalekake n + n * PAJAK_PERSEN / 100
```

Berkas `toko-app/utama.jowo`:

```jowo
nganggo hitung

iki rega = 15000
nulis "rega:", rega
nulis "karo pajak:", hitung.karo_pajak(rega)
```

## Cara menjalankan

```bash
jowo --backend=asli toko-app/utama.jowo
```

Di Windows:

```powershell
.\jowo.exe --backend=asli toko-app\utama.jowo
```

## Keluaran yang diharapkan

```text
rega: 15000
karo pajak: 16500
```

Penjelasan baris penting:

- `nganggo hitung` mengimpor modul lokal `hitung.jowo` dari
  folder yang sama dengan `utama.jowo`.
- `hitung.PAJAK_PERSEN` dan `hitung.karo_pajak(...)` menyebut
  isi modul dengan awalan nama modulnya.
- Konstanta modul ditulis huruf besar menurut kebiasaan
  contoh Jowo (`PAJAK_PERSEN`).

Contoh modul yang lebih besar: `uji/fixtures/contoh-lama/modul_proyek/utama.jowo`
memakai modul lokal, paket folder `toko/utama.jowo`, dan modul
baku `data`/`sistem`. Sejak v0.6.0 JSON sudah pindah ke backend
asli, jadi program itu bisa dijalankan dan dikompile backend asli tanpa rustc.

## Proyek: `jowo.proyek`

Berkas `.jowo` di folder mana pun bisa langsung dikompile
tanpa proyek:

```bash
jowo bangun program.jowo
jowo bangun /jalur/program.jowo -o hasilku
```

Hasil bawaannya di samping berkas itu. `jowo.proyek` hanya
konfigurasi opsional untuk program yang tumbuh besar. Untuk
itu, buat proyek:

```bash
jowo anyar toko-sari
cd toko-sari
jowo hansip
jowo bangun --backend=asli
./asil/toko-sari
jowo uji --backend=asli
jowo lakokake --backend=asli
```

Satu per satu:

- `jowo anyar toko-sari` membuat folder proyek berisi
  `jowo.proyek`, `utama.jowo`, dan `uji/tuladha.jowo`. Nama
  proyek 1–64 aksara, diawali huruf atau `_`, isinya huruf,
  angka, `-`, atau `_`. Folder yang sudah ada tidak ditimpa.
  Keluarannya menyebut langkah berikutnya (`cd toko-sari`,
  `jowo lakokake`).
- `cd toko-sari` masuk ke folder proyek; perintah proyek
  dijalankan dari folder yang berisi `jowo.proyek`.
- `jowo hansip` memeriksa berkas utama proyek tanpa
  mengompile. Keluarannya diawali `Hansip: aman.`
- `jowo bangun --backend=asli` mengompile proyek menjadi
  `asil/toko-sari` (Windows: `asil\toko-sari.exe`). Tanpa
  flag itu pun backend asli yang jalan.
- `./asil/toko-sari` menjalankan hasil bangun:
  `Sugeng rawuh saka toko-sari!`
- `jowo uji --backend=asli` mengompile dan menjalankan semua
  `uji/*.jowo`. Uji adalah program Jowo biasa: lulus bila kode
  keluar 0. Keluaran yang diharapkan:
  `uji: 1 lulus, 0 gagal (saka 1)`.
- `jowo lakokake --backend=asli` membangun lalu langsung
  menjalankan. Argumen program diteruskan sesudah `--`,
  misalnya `jowo lakokake --backend=asli -- halo`.

Berkas `jowo.proyek` adalah teks biasa, satu `kunci = nilai`
per baris:

```text
jeneng = toko-sari
utama = utama.jowo
```

Kunci yang dikenal: `jeneng` (wajib, nama binari di `asil/`),
`utama` (bawaan `utama.jowo`), `target` (misalnya
`aarch64-unknown-linux-musl`), `ikon` (PNG di dalam proyek,
tidak bisa digabung target), dan `backend`. Berkas proyek lama
`wojo.proyek`/`jawa.proyek` dan berkas `.jawa` lama ditolak
jelas; migrasikan dengan `piranti/migrasi-jowo.py`.

## Hansip dan cara membaca galat

Hansip memeriksa sintaks, modul/impor, nama, tipe, dan memori
sebelum kompile, di semua jalan (menjalankan langsung, `-c`,
stdin, proyek, REPL, editor). Tiga contoh galat nyata:

**1. Sintaks** — `yen` tanpa titik dua (bab 01): pesan menunjuk
kolom sesudah syarat dan meminta `:`.

**2. Tipe tidak cocok** — berkas `galat.jowo`:

```jowo
iki umur = 20
nulis umur + 1.5
```

`jowo hansip galat.jowo` menolak (kode keluar 1):

```text
Bosok! Kode mu bosok!
Hansip nolak kodene: jinisinge ora cocog.
galat.jowo:2:1: galat jinising: operasi mbutuhake utuh, diwenehi pecahan — utuh lan pecahan ora dicampur dhewe; owahana cetha nganggo dadi_utuh(...) utawa dadi_pecahan(...)
  | nulis umur + 1.5
  | ^
Sebabe: jinising nilai sing diwenehi ora cocog karo sing dikarepake ...
Ndandani: owahana nilaine supaya jinisinge cocog ...
```

Artinya: operasi mengharapkan `utuh`, diberi `pecahan`; ubah
secara jelas dengan `dadi_utuh(...)` atau `dadi_pecahan(...)`.

**3. Nama tidak dikenal** — `nulis jeneng` tanpa `iki jeneng`
sebelumnya: Hansip berkata variabel `jeneng` tidak dikenal dan
menyarankan memeriksa ejaan, mendefinisikan dulu dengan `iki`,
atau mengimpor dengan `nganggo`.

Pola membaca semua pesan Hansip sama:

1. `berkas:baris:kolom` dan tanda `^` = tempat salahnya.
2. `Sebabe:` = sebabnya.
3. `Ndandani:` = cara memperbaikinya.

Galat lingkungan (berkas hilang, target tidak
didukung, fitur belum ada di backend asli) bukan "Bosok" —
itu bukan salah kodemu. Peringatan bocor (wadah tumbuh tanpa
batas dalam `nalika bener`) juga bukan galat dan tidak
menggagalkan kompile.

## Alat bantu: `rapikake` dan `peling`

**`rapikake`** (formatter) merapikan format berkas di tempatnya:
indentasi 4 spasi, spasi operator/koma dibakukan, baris kosong
dibersihkan; komentar dan isi tulisan persis seperti aslinya.

```bash
jowo rapikake utama.jowo
jowo rapikake --priksa utama.jowo
jowo rapikake --cithak utama.jowo
```

- Tanpa flag: berkas ditulis ulang bila belum rapi.
- `--priksa`: tidak menulis; kode keluar 1 bila ada berkas
  yang belum rapi (cocok untuk pemeriksaan otomatis).
- `--cithak`: hasil rapian dicetak ke layar, berkas tidak
  diubah.

Berkas yang sintaksnya tidak sah ditolak dan tidak ditimpa.
Tipe dan memori tidak diperiksa di sini, jadi kode yang sedang
ditulis tetap boleh dirapikan.

**`peling`** (linter) memberi peringatan gaya J001–J010,
misalnya kode tak terjangkau sesudah `mbalekake`, variabel tak
pernah dibaca, syarat yang selalu benar/salah, dan komentar
TODO/FIXME yang tertinggal.

```bash
jowo peling utama.jowo
jowo peling --kenceng utama.jowo
```

- Tanpa flag: peringatan dicetak, kode keluar tetap 0. Bila
  bersih keluarannya `jowo: ora ana peling`.
- `--kenceng`: kode keluar 1 bila ada satu peringatan saja.

Contoh nyata: berkas berisi komentar `# TODO: rampungake`
menghasilkan peringatan `peling[J010]` yang menunjuk barisnya.

Kedua alat memeriksa tiap berkas sendiri tanpa mengikuti
impor; tipe dan memori tetap urusan Hansip. Di editor ada menu
Rapikake, Peling, dan Priksa Hansip yang sama.

## Latihan kecil

1. Tambahkan upomo `diskon` ke `hitung.jowo` dan pakai
   dari `utama.jowo`.
2. Buat proyek `latihan-siji` dengan `jowo anyar`, ubah
   `utama.jowo`-nya, lalu `jowo lakokake --backend=asli`.
3. Tulis uji baru `uji/regane.jowo` di proyek itu yang gagal
   bila `2 + 2 != 4`, jalankan `jowo uji --backend=asli`.
4. Sengaja buat galat tipe, baca pesan Hansipnya sampai
   `Ndandani:`, lalu perbaiki mengikuti sarannya.

## Kesalahan umum

- **Modul tidak ketemu** — periksa nama berkas modul sama
  persis dengan nama di `nganggo`, dan letaknya di folder
  pengimpor (atau paket `nama/utama.jowo`).
- **`hitung.jowo` dan `hitung/utama.jowo` dua-duanya ada** —
  impor rancu ditolak; hapus salah satu bentuknya.
- **Perintah proyek dari folder yang salah** — `jowo bangun`
  dan kawan-kawan harus dijalankan dari folder berisi
  `jowo.proyek`.
- **Mengira Hansip aman = pasti terkompile di semua backend**
  — Hansip tidak memeriksa target/pustaka sistem; penolakan
  backend asli (fitur belum pindah) muncul saat kompile.
- **Memisahkan binari dari `pustaka/`** — modul baku tidak
  ketemu. Jaga binari dan `pustaka/` satu versi tetap bersama.

## Selanjutnya

Kamu sudah menyelesaikan bab dasar. Lanjut ke:

- [referensi-perintah.md](referensi-perintah.md) — semua
  perintah CLI satu per satu.
- Bab lanjutan: [09 — Berkas, data, dan
  JSON](09-berkas-data-json.md), [10 — GUI
  desktop](10-gui.md), [11 — Web dan
  server](11-web-server.md), [12 — Layanan: SQLite, kripto,
  WebSocket, OAuth2](12-layanan-sqlite-kripto-websocket-oauth2.md),
  [13 — Sistem, proses, dan media](13-sistem-proses-media.md),
  [14 — FFI Linux dan Windows](14-ffi-linux-windows.md),
  [15 — Backend asli dan PE](15-backend-asli-dan-pe.md),
  [16 — Windows](16-windows.md),
  [17 — Editor Jowo](17-editor.md), [23 — Tujuh belas kata v0.20.0](23-tujuh-belas-kata-v0200.md) untuk `modul`/`publik` sebaris dan `paket`/`dhewe` dependensi lokal.
- Rujukan teknis: `SPESIFIKASI.md` dan `KAMUS.md` di akar repo,
  serta folder `contoh/`.
