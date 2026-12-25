# 09 — Berkas, Data, dan JSON

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


## Tujuan

Setelah bab ini kamu bisa:

- membaca dan menulis berkas teks;
- membaca dan menulis byte mentah (termasuk byte `0` dan `255`);
- mengolah CSV sebagai tabel dengan modul `data`;
- mengurai dan membuat JSON bertipe dengan `data.json_...`;
- menghitung aksara Unicode dan mengolah tanggal dengan `sistem.wektu_...`.

Kode Jowo, nama API, dan pesan galat tetap seperti aslinya. Penjelasannya
bahasa Indonesia.

> Catatan perintah: contoh memakai `jowo`. Bila kamu berada di folder paket
> dan `jowo` belum terpasang di PATH, pakai `./jowo` di Linux ARM64, atau
> `jowo.exe` di Windows. Folder `pustaka/` wajib tetap di samping binari
> `jowo`/`jowo.exe` satu versi (v0.6.0); jangan dipisah.

## Konsep

Ada tiga lapis yang sering tertukar:

1. **Berkas bawaan global** — tanpa `nganggo`. Contoh: `waca_berkas`,
   `nulis_berkas`, `berkas_ana`, `waca_bita`, `simpen_bita`.
2. **Modul `data`** — tabel CSV/JSON sederhana, JSON umum bertipe
   (`json_...`), dan aksara Unicode (`aksara_...`). Modul ini hanya memakai
   logika Jowo backend asli; SQLite **tidak** ada di sini
   (SQLite ada di `layanan`, bab 12).
3. **Modul `sistem`** — tanggal/waktu (`wektu_...`), proses, dan jalur.
   Tanggal dibahas sekilas di bab ini, proses di bab 13.

Dua bentuk hasil yang harus dikenali pemula:

- `bolean` (`bener`/`salah`, ditampilkan `true`/`false`) untuk berhasil
  atau gagal sederhana, misalnya `nulis_berkas(...)`.
- `asil<..., tulisan>` untuk hasil yang bisa gagal dengan sebab:
  `Kasil(nilai)` bila berhasil, `Kliru(pesan)` bila gagal. Periksa dengan
  `cocogake`, atau teruskan galatnya dengan `?` di dalam upomo yang
  mengembalikan `asil`.

## Kode lengkap 1: berkas teks dan byte mentah

Simpan sebagai `berkas.jowo`:

```jowo
nulis "nulis berkas:", nulis_berkas("cathetan.txt", "halo berkas\n")
nulis "isi:", waca_berkas("cathetan.txt")
nulis "ana:", berkas_ana("cathetan.txt")
cocogake simpen_bita("bita.bin", [0, 65, 255]):
    Kasil(n): nulis "bita kasimpen:", n
    Kliru(e): nulis "galat:", e
cocogake waca_bita("bita.bin"):
    Kasil(b): nulis "bita:", b
    Kliru(e): nulis "galat:", e
cocogake ukuran_berkas("bita.bin"):
    Kasil(n): nulis "ukuran:", n
    Kliru(e): nulis "galat:", e
```

### Cara menjalankan satu per satu

1. Periksa dulu tanpa membuat binari:

   ```bash
   jowo hansip berkas.jowo
   ```

2. Jalankan langsung (backend asli, tanpa rustc):

   ```bash
   jowo berkas.jowo
   ```

3. Atau kompile backend asli (tanpa `rustc`), lalu jalankan:

   ```bash
   jowo berkas.jowo -o berkas --backend=asli
   ./berkas
   ```

### Keluaran

```text
nulis berkas: true
isi: halo berkas

ana: true
bita kasimpen: 3
bita: [0, 65, 255]
ukuran: 3
```

Baris kosong sesudah `halo berkas` berasal dari `"\n"` di isi berkas.

### Penjelasan baris penting

- `nulis_berkas(jalur, isi) -> bolean` menulis secara atomik: berkas
  sementara + fsync + rename. Mati di tengah menulis tidak merusak berkas
  lama. Folder induk **tidak** dibuatkan; folder harus sudah ada.
- `waca_berkas(jalur) -> tulisan` membaca teks UTF-8. Berkas yang tidak ada
  atau bukan UTF-8 sah menghasilkan tulisan kosong `""` — jadi untuk
  membedakan "kosong" dari "tidak ada", periksa `berkas_ana` dulu, atau
  pakai API byte yang mengembalikan `Kliru` yang jelas.
- `simpen_bita(jalur, dhaptar<utuh>) -> asil<utuh, tulisan>` menulis byte
  persis 0..255 secara atomik dan mengembalikan jumlah byte. Nilai di luar
  0..255 adalah `Kliru` yang menyebut indeksnya.
- `waca_bita(jalur) -> asil<dhaptar<utuh>, tulisan>` membaca seluruh berkas
  sebagai byte, termasuk `0` dan urutan yang bukan UTF-8.
- `ukuran_berkas(jalur) -> asil<utuh, tulisan>` hanya membaca ukuran.
- Untuk berkas besar ada `waca_bita_bageyan(jalur, wiwit, cacah)` (baca
  sepotong, maks 1 MiB per potong) dan
  `ganti_bita_bageyan(jalur, wiwit, cacah_lawas, bita_anyar)` (ganti
  sepotong secara atomik). Baca utuh dibatasi 8 MiB; simpan utuh
  (`simpen_bita`) dibatasi 64 MiB sejak v0.14.0 (binari kompiler
  Jowo sendiri melewati 8 MiB). Ini yang dipakai
  editor heksadesimal (`uji/fixtures/contoh-lama/hex_editor/`, Linux saja).

Aturan keamanan berkas byte: hanya berkas biasa; folder, perangkat, FIFO,
dan socket ditolak jelas. Membaca mengikuti symlink, tetapi menyimpan
menolak symlink — sebutkan jalur aslinya. Berkas hanya-baca juga ditolak
saat menyimpan.

## Kode lengkap 2: CSV, JSON, Unicode, tanggal

Simpan sebagai `data.jowo`:

```jowo
nganggo data
nganggo sistem

iki papan = data.saka_csv("jeneng,umur\nArin,20\nBudi,21\n")
nulis "bener:", data.bener(papan)
nulis "baris:", data.akeh_baris(papan), "kolom:", data.akeh_kolom(papan)
nulis "jeneng kapisan:", data.kothak(papan, 0, "jeneng")
nulis "umur Budi:", data.kothak_utuh(papan, 1, "umur")

cocogake data.json_urai("{\"jeneng\":\"Sari\",\"umur\":20}"):
    Kasil(v):
        cocogake data.json_jupuk(v, "jeneng"):
            Ana(x):
                cocogake data.json_isine_tulisan(x):
                    Ana(s): nulis "JSON jeneng:", s
                    OraAna: nulis "jeneng dudu tulisan"
            OraAna: nulis "kunci jeneng ora ana"
    Kliru(e): nulis "JSON galat:", e

nulis "aksara:", data.aksara_cacah_aksara("ꦱꦫꦶ"), data.aksara_gedhe("halo")
cocogake sistem.wektu_urai("2026-12-19T10:30:00+07:00"):
    Kasil(w): nulis sistem.wektu_dadi_iso(w), sistem.wektu_jeneng_dina(w)
    Kliru(e): nulis e
```

### Cara menjalankan satu per satu

1. `jowo hansip data.jowo`
2. `jowo data.jowo`

Sejak v0.6.0 Tahap 3A contoh ini juga jalan di backend asli:
JSON bertipe, tabel CSV/JSON, Unicode titik kode penuh, dan tanggal
sudah pindah ke logika Jowo di `pustaka/data/asli.jowo` dan
`pustaka/sistem/asli.jowo`. Kompile tanpa `rustc` dengan
`jowo data.jowo -o data --backend=asli`, lalu jalankan `./data`;
keluarannya sama. Contoh yang lebih besar dan
deterministik ada di `uji/fixtures/contoh-lama/tahap3a_data/utama.jowo` (bab 15).
(Riwayat Tahap 3A; modul lain menyusul di tahap berikutnya.)

### Keluaran

```text
bener: true
baris: 2 kolom: 2
jeneng kapisan: Arin
umur Budi: 21
JSON jeneng: Sari
aksara: 3 HALO
2026-12-19T10:30:00+07:00 Setu
```

### Penjelasan baris penting

- `data.saka_csv(teks)` membuat tabel dari tulisan CSV;
  `data.waca_csv(jalur)` membaca dari berkas. Selalu periksa
  `data.bener(papan)`; bila `salah`, sebabnya di `data.galat(papan)`.
- Baris dihitung mulai `0`, kolom disebut dengan namanya:
  `data.kothak(papan, baris, "jeneng")` mengembalikan tulisan,
  `data.kothak_utuh(...)` mengembalikan `utuh`,
  `data.kothak_pecahan(...)` mengembalikan `pecahan`.
- API tabel lain: `akeh_baris`, `akeh_kolom`, `jeneng_kolom`, `kolom_ana`,
  `saring`, `urutake`, `gunggung`, `pukul_rata`, `paling_sithik`,
  `paling_akeh`, `etung`, `grombolake`, `nambah_baris`, `kothak_csv`
  (loloskan satu sel untuk CSV), `dadi_csv`, `dadi_json`, `nulis_csv`,
  `nulis_json`. Nama lama (`dhata`, `sel`, `jumlah`, dan kawan-kawannya)
  tetap jalan, tetapi kode baru memakai `data`.
- `data.json_urai(teks) -> asil<json, tulisan>` mengurai JSON bersarang
  RFC 8259. Angka utuh besar seperti `9007199254740993` tetap persis,
  tidak berubah jadi pecahan. Kunci ganda ditolak dengan tempatnya.
- Mengambil isi JSON selalu dua langkah yang aman:
  `data.json_jupuk(v, kunci) -> mbokmenawa<json>` (`Ana`/`OraAna`), lalu
  `data.json_isine_tulisan(x)`, `json_isine_utuh`, `json_isine_pecahan`,
  atau `json_isine_bolean`. Untuk daftar: `data.json_cacah(v)` dan
  `data.json_jupuk_indeks(v, i)`.
- Membuat JSON: `data.json_objek_kosong()`, `data.json_dhaptar_kosong()`,
  `data.json_saka_tulisan(s)`, `json_saka_utuh(n)`, `json_saka_pecahan(n)`
  (mengembalikan `asil`), `json_saka_bolean(b)`, `json_nul()`, lalu
  `data.json_atur(objek, kunci, isi)`, `data.json_tambah(daftar, isi)`,
  dan menulisnya dengan `data.json_dadi_tulisan(v)` atau
  `data.json_dadi_tulisan_rapi(v, geser)` (geser 1..8).
- `data.aksara_cacah_aksara(s)` menghitung **titik kode** Unicode, bukan
  huruf yang terlihat: `"ꦱꦫꦶ"` dihitung 3 karena sandhangannya titik kode
  sendiri. API lain: `aksara_aksara_ka`, `aksara_kode_aksara`,
  `aksara_saka_kode`, `aksara_potong`, `aksara_walik`, `aksara_gedhe`,
  `aksara_cilik`, `aksara_resik`, `aksara_golek`, `aksara_dhaptar_aksara`,
  `aksara_kosong`. Tanpa normalisasi: gabungan keluarga emoji dihitung
  beberapa titik kode.
- `sistem.wektu_urai(teks) -> asil<tanggal, tulisan>` membaca ISO 8601
  (tanpa zona berarti UTC). `sistem.wektu_dadi_iso(w)` menulisnya kembali,
  `sistem.wektu_jeneng_dina(w)` memberi nama hari. API lain:
  `wektu_saiki`, `wektu_saiki_utc`, `wektu_saka_komponen`,
  `wektu_taun/sasi/dina/jam/menit/dhetik`, `wektu_tambah_dina/jam/menit/dhetik`,
  `wektu_selisih_dhetik`, `wektu_format(w, "%Y-%m-%d")`, dan tetapan
  `wektu_MENIT_SADINA` (1440).

Contoh nyata yang lebih besar: `uji/fixtures/contoh-lama/json_tanggal_unicode/utama.jowo`
(absensi dan lembur dari JSON bersarang) dan
`uji/fixtures/contoh-lama/proyek_absensi/utama.jowo` (CSV dari berkas gawan proyek).

```bash
jowo uji/fixtures/contoh-lama/json_tanggal_unicode/utama.jowo
```

Keluaran intinya (baris terakhir berubah mengikuti waktu mesin):

```text
Senen, 14-12-2026 08:00 +07:00
{
  "toko": "Toko ꦧꦱꦗꦮ ☕",
  ...
  "gunggung_lembur": 50000
}
aksara toko: 11 bita: 21
```

## Berkas gawan proyek

`wadhah_gawan("absensi.csv")` dan `dalan_gawan("absensi.csv")` mencari
berkas pendamping program relatif terhadap berkas `.jowo` yang memanggil,
bukan folder kerja saat ini. Isinya harus jalur relatif yang benar-benar
ada. Ini **bukan** berkas yang ditanam di binari: berkasnya harus tetap ada
di disk, dan paket harus dikompile ke tempat akhir di dalam paket supaya
kedudukan relatifnya sama. Backend asli belum mendukung
`wadhah_gawan`/`dalan_gawan` dan menolaknya jelas.

## Latihan kecil

1. Ubah `berkas.jowo` supaya menulis namamu, lalu baca kembali dan cetak
   `berkas_ana` untuk berkas yang belum ada.
2. Tambahkan baris ketiga ke CSV di `data.jowo`, lalu cetak
   `data.gunggung(papan, "umur")` dan `data.pukul_rata(papan, "umur")`.
3. Buat objek JSON baru dengan `json_objek_kosong` + `json_atur`, lalu cetak
   dengan `json_dadi_tulisan_rapi`.

## Kesalahan umum

- **Mengira `waca_berkas` kosong berarti berkas kosong.** Bisa juga berkas
  tidak ada atau bukan UTF-8. Periksa `berkas_ana`, atau pakai `waca_bita`.
- **Menulis ke folder yang belum ada.** `nulis_berkas` tidak membuat folder
  induk; buat dulu foldernya atau pakai jalur yang foldernya ada.
- **Menyimpan lewat symlink dengan `simpen_bita`.** Ditolak demi keamanan;
  sebutkan jalur berkas aslinya.
- **Mengira JSON angka besar aman di semua bahasa.** Di Jowo
  `json_isine_utuh` menjaga `utuh` persis; jangan lewatkan lewat
  `pecahan` bila ketepatan penting.
- **Menghitung aksara dengan `dawa`.** `dawa(tulisan)` menghitung byte
  UTF-8. Untuk titik kode pakai `data.aksara_cacah_aksara`.
- **Mencari SQLite di `data`.** SQLite ada di `layanan` (Linux, backend
  bawaan) atau lewat FFI `sqlite3.dll`/`libsqlite3.so.0` pada backend asli
  (bab 14). Di Windows `layanan` belum didukung.
