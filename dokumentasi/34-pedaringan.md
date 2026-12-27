# Pedaringan — penyimpanan data Jowo

Sejak Jowo v0.50.0, penyimpanan data Jowo hanya memakai
**Pedaringan**. Berkasnya berekstensi `.pdn`, ditulis murni
dalam Jowo, dan tidak bergantung pada pustaka basis data pihak
luar. Tidak ada lagi SQL, SQLite, atau PostgreSQL untuk
menyimpan data: model Laras, autentikasi, sesi, CSRF, cache,
antrean kerja, alur, surat, siaran, jadwal, migrasi, dan contoh
aplikasi semuanya menyimpan data di berkas Pedaringan `.pdn`.

API lama yang berbau SQL tetap dikenali supaya galatnya jelas,
tetapi ditolak dengan pesan migrasi yang menyebut Pedaringan.
Contohnya `bersama_sqlite`, `bersama_postgres`, `pg_*`,
`db_jinis = sqlite` atau `postgres`, sesi `sqlite`/`postgres`,
jalur berkas `.db`, dan prentah SQL seperti `SELECT ...` ke
`takon_panyimpen`/`lakokake`. Gantinya:

- `db = laras.pdn` dan `db_jinis = pedaringan` di `laras.konfig`.
- `layanan.bersama_pedaringan("bersama.pdn")` untuk penyimpanan
  bersama antarworker (sesi, CSRF, cache, antrean, wates,
  tanda sekali, MFA).
- `sesi = pedaringan` dan `db = _data/bersama.pdn` di konfig
  situs skrip.
- Operasi dokumen Pedaringan untuk tabel, bukan SQL (lihat di
  bawah), atau modul `pedaringan` untuk kunci–isi dan dokumen.

Ikon Jowo dan Pedaringan memakai aksara Jawa ꦗꦮ. Paket Linux
memasang ikon dan launcher menu/Desktop untuk Editor Jowo dan
Pedaringan serta asosiasi berkas `.pdn`; paket Windows dan
Setup memasang shortcut Desktop/Start Menu berikon ꦗꦮ dan
asosiasi/ikon berkas `.pdn`.

## Cara memakai modul pedaringan

```jowo
nganggo pedaringan

cocogake pedaringan.bukak("data.pdn"):
    Kasil(_ok): nulis "kabukak"
    Kliru(sebab): nulis_galat(sebab)
pedaringan.simpen("jeneng", "Sari")
cocogake pedaringan.jupuk("jeneng"):
    Ana(isi): nulis isi
    OraAna: nulis "ora ana"
pedaringan.tutup()
```

Dokumen yang lebih panjang dari batas satu kunci memakai
`simpen_dokumen`, `jupuk_dokumen`, dan `busak_dokumen`. Isi
panjang dipecah menjadi potongan 2400 bita; kunci utama
menyimpan manifest `PDCHUNK:<cacah potongan>` dan potongannya
ada di kunci `<kunci>#<i>`.

## API modul pedaringan

- `bukak(dalan) -> asil<bolean, tulisan>` membuka atau membuat
  berkas `.pdn`. Satu program membuka satu basis data lewat
  modul ini.
- `tutup() -> bolean` menutup dan melepas kunci berkas.
- `simpen(kunci, isi) -> bolean` menyimpan; kunci 1–512 bita,
  isi paling banyak 3000 bita.
- `jupuk(kunci) -> mbokmenawa<tulisan>` membaca isi.
- `ana(kunci) -> bolean`, `busak(kunci) -> bolean`,
  `cacah() -> utuh`.
- `kunci_kabeh()` dan `kunci_awalan(awalan)` daftar kunci urut.
- `simpen_dokumen(kunci, isi)`, `jupuk_dokumen(kunci)`, dan
  `busak_dokumen(kunci)` untuk dokumen panjang berpotongan.
- `transaksi_miwiti()`, `transaksi_rampung()`, `batal()`.
- `priksa() -> bolean` memeriksa CRC dan urutan kunci.
- `vakum() -> bolean` membangun ulang berkas, membuang halaman
  yang tidak terpakai.
- `galat() -> tulisan` sebab kegagalan terakhir.

Contoh yang bisa langsung dijalankan ada di folder
`contoh-pedaringan/`.

## Tabel dan dokumen di lapisan layanan dan Laras

Di atas berkas `.pdn` yang sama, lapisan layanan menyediakan
lapisan tabel/dokumen untuk Laras dan aplikasi. Prentahnya
bukan SQL, bentuknya operasi dokumen:

```text
gawe_tabel|tabel|kolom:jinising:unik:kunci,...
kolom_tambah|tabel|kolom:jinising
tabel_busak|tabel
jupuk|tabel|kolom,...|syarat|urut|wates,wiwit
cacah|tabel|syarat
paling|tabel|kolom|syarat
lebokake|tabel|kolom,...|sumber,...[|bali:kolom,...]
simpen|tabel|kolom,...|sumber,...
owahi|tabel|set|syarat[|urut|wates,wiwit][|bali:kolom,...]
busak|tabel|syarat[|bali:kolom,...]
id_pungkasan
priksa
kv_simpen|kunci
kv_jupuk|kunci
kv_busak|kunci
```

Jenis kolom: `teks`, `utuh`, `pecahan`, `bolean`. Syarat
memakai perbandingan `kolom,operator,sumber` dengan operator
`=`, `!=`, `<>`, `<`, `<=`, `>`, `>=`, dan `kaya` untuk pola
sederhana `%`/`_`; sumbernya `?` untuk isian berikutnya,
`lit:teks` untuk nilai tetap, atau `ing:n` untuk `n` isian
berikutnya pada operator `=`. Kelompok syarat dipisah `;`
(semua harus cocok), alternatif di dalam kelompok dipisah `~`
(satu cukup), dan perbandingan di dalam alternatif dipisah `&`
(semua harus cocok). Urutan ditulis `kolom:munggah` atau
`kolom:mudhun`. `bali:kolom,...` mengembalikan baris hasil,
seperti `RETURNING` pada SQL lama. Nilai panjang dipecah
menjadi potongan, jadi dokumen dan baris besar tidak berhenti
di batas isi satu kunci.

Di Laras, model, Takon, relasi, autentikasi, antrean, alur,
surat, siaran, jadwal, dan migrasi memakai lapisan ini.
Migrasi dari model menghasilkan deskriptor `gawe_tabel|...`,
dan migrasi mundur contohnya `tabel_busak|karyawan`. API
langsungnya `laras.pedaringan_takon`, `laras.pedaringan_lakokake`,
dan `laras.pedaringan_takon_bebarengan`. Nama lama
`sql_takon`/`sql_lakokake` masih ada, tetapi prentah SQL yang
diberikan ke sana ditolak galat migrasi Pedaringan.

Penyimpanan kunci–isi Laras memakai berkas yang sama:
`laras.panyimpen_bukak()`, `panyimpen_simpen`,
`panyimpen_jupuk`, `panyimpen_busak`, dan `panyimpen_tutup`,
dengan berkas bawaan `laras.pdn` (kunci konfig `panyimpen`).

Contoh Kasir menyimpan data utamanya di `kasir.pdn` dan
cadangannya di `kasir-cadangan.pdn`. Berkas `kasir.json` lama
dipindah ke Pedaringan saat pertama dibuka; berkas lama tidak
diubah.

## Di dalam berkas

- Halaman 4096 bita, B+tree: halaman daun berisi pasangan
  kunci–isi urut, halaman dalam berisi kunci pemisah dan anak.
  Halaman penuh membelah menurut ukuran isinya dan pemisahnya
  naik, jadi pohon tetap seimbang saat data membesar, termasuk
  potongan dokumen besar.
- Setiap halaman membawa CRC32. Halaman rusak ditolak jelas
  saat dibuka, bukan dibaca diam-diam.
- Commit menulis WAL (`data.pdn-wal`) lebih dulu, lalu
  menerapkan halaman ke berkas utama, lalu mengosongkan WAL.
  Mati di tengah commit: bukaan berikutnya memutar ulang WAL
  yang rampung atau membuang yang tidak rampung. WAL rusak
  ditolak jelas supaya data tidak hilang diam-diam.
- Berkas kunci `data.pdn-kunci` menjaga satu penulis. Lapisan
  layanan menunggu kunci sebentar untuk operasi singkat;
  modul `pedaringan` menolak membuka berkas yang sedang dibuka
  program lain. Bila program mati mendadak dan berkas kunci
  tertinggal, hapus berkas kunci itu sebelum membuka lagi.
- Berkas yang dibuat modul `pedaringan` bisa dibuka lapisan
  layanan dan sebaliknya, karena format halamannya sama.

## Keterbatasan

- Satu penulis pada satu waktu. Banyak worker satu mesin
  berbagi satu berkas `.pdn` lewat kunci berkas; ini bukan
  basis data banyak mesin.
- Modul `pedaringan` membuka satu basis data per program.
  Lapisan layanan bisa membuka beberapa pegangan `.pdn` dan
  `:memory:` untuk uji.
- Isi satu kunci paling banyak 3000 bita; dokumen dan nilai
  tabel yang lebih panjang dipecah menjadi potongan.
- Penghapusan belum menggabungkan halaman yang menipis;
  `vakum()` di modul `pedaringan` membersihkannya.
- Belum ada enkripsi berkas `.pdn`. Sandi pengguna tetap
  disimpan sebagai cithakan Argon2id di Linux; di Windows
  Argon2id ditolak jelas dan tidak diganti algoritma lain.
- Cadangan berkas `.pdn` dilakukan saat server dan worker
  berhenti, supaya salinannya konsisten; salin juga berkas
  `-wal` bila ada dan tidak kosong.
