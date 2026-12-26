# Contoh Tahap 3D: layanan

> **Fixture historis** untuk uji regresi, bukan contoh
> pengguna sekarang. Contoh pengguna ada di `contoh/`.

Contoh ini membuktikan modul `layanan` — 101 API kripto, SQLite,
sesi, dan jaringan — jalan di backend asli Jowo v0.9.0
(Tahap 3D) tanpa `rustc`. Logikanya kode Jowo di
`pustaka/layanan/asli.jowo`, `db_asli.jowo`, `sesi_asli.jowo`, dan
`net_asli.jowo` (pustaka total 37 berkas `.jowo`), di atas pustaka
sistem tepercaya; kriptografi tidak dirakit sendiri.

Satu berkas `utama.jowo`, deterministik, tanpa internet dan tanpa
rahasia sungguhan. Program memeriksa, lalu mencetak
`HASIL: LULUS` atau `HASIL: GAGAL ...` dan keluar sendiri:

- SHA-256 dan SHA-512 dari `"abc"` terhadap vektor yang dikenal
  umum, serta HMAC-SHA256 yang ajeg (hasil sama, 64 heksa).
- Base64url dan heksa dua arah, dan perbandingan ajeg
  (`padha_ajeg`).
- AES-256-GCM: kunci anyar acak, kotak format `jowo1.`, enkripsi
  lalu dekripsi kembali persis, dan konteks yang keliru ditolak.
- PKCE OAuth2 S256 terhadap vektor RFC 7636, pengkodean formulir
  HTTP, dan lolos HTML.
- SQLite: membuka berkas sementara `tahap3d-uji.db` di folder
  kerja, membuat tabel, memasukkan satu baris berparameter, dan
  membacanya kembali. Berkas itu tertinggal sesudah program
  selesai; hapus sendiri bila tidak diperlukan.
- Argon2id: membuat cithakan sandi uji (bukan rahasia), sandi
  yang cocok diterima dan sandi lain ditolak.

SQLite dan Argon2id yang pustaka sistemnya tidak tersedia
**dilewati berlabel** (`lewati: ... ora kasedhiya`), bukan
dianggap lulus; sisa uji tetap jalan dan `HASIL: LULUS` tetap
dicetak bila yang lain lulus. Baca baris `lewati:` itu sebagai
"bagian ini belum terbukti di mesin ini".

## Linux dan HP (Linux ARM64)

Kompile backend asli (tanpa `rustc`), lalu jalankan:

```bash
jowo --backend=asli -o tahap3d_layanan contoh/tahap3d_layanan/utama.jowo
./tahap3d_layanan
```

Hasil yang diharapkan: baris `lulus: ...` satu per pemeriksaan,
diakhiri `HASIL: LULUS`.

Prasyarat pustaka sistem di Linux (Debian/Ubuntu):

| Pustaka | Paket | Untuk |
| --- | --- | --- |
| `libssl.so.3`, `libcrypto.so.3` | `libssl3` | kripto dan TLS layanan |
| `libsqlite3.so.0` | `libsqlite3-0` | SQLite (`bukak_panyimpen` dan kawan-kawan) |
| `libargon2.so.1` | `libargon2-1` | sandi Argon2id (`sandi_digawe`/`sandi_cocog`) |
| `libpq.so.5` | `libpq5` | PostgreSQL, **opsional**, tidak dipakai contoh ini |

Tanpa `libsqlite3-0` atau `libargon2-1` contoh tetap jalan,
tetapi bagian itu dilewati berlabel. Tanpa `libssl3` bagian
kripto tidak bisa jalan.

Backend Rust sudah dihapus pada v0.34.0: `--backend=rust` adalah galat migrasi.

## Windows

Kompile backend asli Windows (dari Linux, atau di Windows
dengan `jowo.exe` paket Windows — tanpa Rust):

```bash
jowo --backend=asli --target x86_64-pc-windows-gnu -o tahap3d_layanan.exe contoh/tahap3d_layanan/utama.jowo
```

lalu jalankan `tahap3d_layanan.exe`; hasil yang diharapkan sama,
diakhiri `HASIL: LULUS`, dan program keluar sendiri.

Prasyarat per platform di Windows berbeda:

- Kripto memakai **BCrypt bawaan Windows**; tidak ada DLL
  tambahan yang perlu dipasang untuk bagian kripto contoh ini.
- SQLite butuh **`sqlite3.dll` x64 resmi di samping `.exe`**;
  tanpa berkas itu bagian SQLite dilewati berlabel.
- Argon2id dan PostgreSQL di backend asli Windows **ditolak
  jelas** (belum ada pustaka sistemnya); bagian Argon2id contoh
  ini dilewati berlabel di Windows, bukan lulus diam-diam.

## Keterbatasan contoh ini

- Contoh ini tidak memakai internet dan tidak membuktikan apa
  pun soal PostgreSQL sungguhan, HTTPS ke server sungguhan, atau
  alur OAuth2 jaringan (masuk/keluar token ke penyedia sungguhan).
  Yang dibuktikan hanya hitungan lokalnya: kripto, PKCE,
  formulir, SQLite berkas sementara, dan Argon2id bila ada.
- Sandi dan kunci di contoh ini bahan uji, bukan rahasia;
  jangan meniru menaruh rahasia sungguhan di kode sumber.
- Contoh ini tidak membuktikan apa pun soal HP/PC Windows
  sungguhan sampai kamu menjalankannya di sana dan melihat
  `HASIL: LULUS` sendiri, termasuk membaca baris `lewati:`-nya.
  Untuk uji HP menyeluruh pakai `uji-jowo-0.9.0.sh`; skrip lama
  `pasang-jowo-0.8.0.sh`/`uji-jowo-0.8.0.sh` dan yang lebih lama
  jangan dipakai untuk v0.9.0.
