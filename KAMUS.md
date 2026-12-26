# Kamus Baku Jowo — `jowo` (v0.37.0; catatan lama berlabel riwayat)

> Catatan versi: dokumen ini mengikuti Jowo v0.38.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


> **Status dokumen:** kata Jawa di tabel adalah istilah bahasa
> Jowo; penjelasannya memakai bahasa Indonesia. Isi kamus
> dibakukan bertahap; v0.18.2 perombakan IDE kaca teal glossy
> (istilah tampilan editor, bukan kata kunci/API baru), istilah
> modul `trapan` Jowo v0.18.0 ada
> di §10u, istilah Jowo v0.17.0 (lifetime bernama, MIR, kelas
> cekelan, `BisaBareng`, `Pungkasan`, mutasi interior) ada di
> §10t — bedakan dari v0.17.0 jaman Jawascript di §10f. Lihat
> [README.md](README.md), [SPESIFIKASI.md](SPESIFIKASI.md),
> dan catatan rilis versi itu /
> catatan rilis versi itu.

> **Jowo v0.2.0** — *Jowo, ditempa kaya wojo.* Pada 17 Desember 2026
> pemilik memutuskan nama final bahasa ini **Jowo**, menggantikan
> **Wojo**; rilis pertamanya v0.2.0. Sejarahnya tidak ditulis ulang:
> **Jawascript** sampai v0.25.0, **Wojo v0.1.0–v0.1.5**, lalu **Jowo
> mulai v0.2.0** — tidak ada rilis "Jowo v0.1.x". Identitas aktif
> v0.2.0: bahasa Jowo, perintah `jowo` (`jowo.exe` di Windows), editor
> `jowo-editor`, berkas `.jowo`, proyek `jowo.proyek`, variabel
> lingkungan `JOWO_*`, cache `jowo`, MIME `text/x-jowo`, ikon huruf J
> baja berpamor, Hansip tetap, linter `jowo peling` J001–J010, dan API
> `warnani_jowo`. Sintaks, modul, dan API selain nama tidak berubah
> dari Wojo v0.1.5: GUI Linux 156 API, Win32 121/156 dengan 35 sisa
> gagal jelas, `webview2` eksperimental (belum terbukti situs/PC
> Windows), mengompile `.jowo` baru masih butuh `rustc`, dan
> folder `pustaka/` satu versi wajib di samping binari. **Jowo v0.2.0
> belum lepas dari Rust** dan belum terbukti di HP sungguhan; jalan
> bertahapnya di `RENCANA-LEPAS-RUST.md`. Nama lama hanya hidup
> sebagai riwayat/migrasi/alias kompatibilitas yang terlabel:
> `wojo.proyek`/`jawa.proyek`/`jawac.proyek` ditolak dengan pesan
> migrasi `piranti/migrasi-jowo.py`, env `WOJO_*` hanya fallback,
> kelas CSS `wojo-*`/`jawa-*`/`jawac-*` alias dari `jowo-*`. Rincian
> rilis, migrasi, kompatibilitas, dan batasnya di
> catatan rilis versi itu; riwayat Wojo di catatan rilis versi itu
> sampai catatan rilis versi itu tetap catatan rilis lamanya, angka uji
> lama tetap angka rilis lamanya. Paket/skrip Wojo dan Jawascript lama
> jangan dipakai untuk v0.2.0.


Kamus resmi proyek ini, dibakukan di v0.9.0 dan ditambah
bertahap sesudahnya (GUI native, `rapikake`/`peling`, ikon di §10f; tab/gambar/grafik di §10g;
json/tanggal/unicode/proses/editor di §10h; modul `pustaka/` dan
`socket`/`http`/`gui` di §10i; framework situs `html`/`css`/`javascript`/`situs` v0.21.0 di §10j) (binari `jawac` sampai v0.13.0, `jawa` sampai v0.25.0, `wojo` pada
Wojo v0.1.0–v0.1.5, kini `jowo` sejak Jowo v0.2.0; kata kunci
`iki`/`fungsi` sejak v0.15.0; bukan kompiler
self-hosting di proyek lain yang ditunda) (bukan klaim kamus bahasa Jawa umum). Tanda tangan dan perilaku persis ada di `SPESIFIKASI.md`;
kata kunci lama ada di catatan migrasi lama, pemetaan nama lama untuk
pemakai v0.8 ada di catatan migrasi lama.

Sumber inventaris lama (riwayat): `src/lexer.rs`, `src/codegen.rs`, `src/pustaka.rs`,
`src/runtime.rs` (sekarang `native/dhasar.rs`), README v0.8.0, semua `contoh/**/*.jowo`. Nama di
tabel ini yang dipakai kompiler v0.9.0; 10 entri hantu unduhan di
tabel `gui` v0.8 sudah dihapus (lihat §7).

Tanda asal — jujur, bukan klaim kamus resmi:
- **[Jawa umum]** kata ngoko yang memang hidup dalam bahasa Jawa.
- **[Jawa teknis ciptaan proyek]** akar Jawa, makna teknisnya ditetapkan proyek ini.
- **[serapan lama yang sudah Jawa]** pinjaman lama (Portugis/Belanda/Arab/Sanskerta/Melayu)
  yang sudah lama jadi kata Jawa sehari-hari; membuangnya justru tidak jujur.
- **[nama diri/protokol]** http, https, html, js, ts, csv, json, webkit, websocket, sqlite, cpu/gpu, csrf; sejak v0.20.0 `http` juga nama modul (§10i), sejak v0.21.0 `html`/`css`/`javascript` juga nama modul (§10j), dan sejak v0.48.0 `zstd` nama modul kompresi Zstandard (`nganggo zstd`, API-nya bahasa Jawa: `kompres`, `bukak`, `kasedhiya`, `versi`, `galat`).
- **[serapan teknis modern yang diakui]** kata Indonesia/asing modern yang
  dipertahankan atau dipilih dengan sadar (`cache`, `repl`, `target`,
  `proyek`, sejak v0.15.0 `fungsi`, dan sejak v0.20.0 nama modul
  `socket` dan `gui`); tidak diklaim Jawa lama.

Ejaan identifier: tanpa diakritik (`e` untuk é/è), `dh`/`th` dipertahankan
(`dhaptar`, `dhata`, `mandheg`, `judhul`, `sithik`, `centhang`, `kothak`),
`_` antar kata, ngoko (bukan krama) supaya pendek dan konsisten dengan v0.8.

Prinsip alias v0.9.0: nama lama di tabel ini tetap diterima sebagai
alias lama yang tidak dianjurkan (deprecated) (kata kunci, tipe, builtin, nama pustaka
`data/media/gui/web`, nama fungsi pustaka), kecuali yang bentrok:
`owah` kini kata kunci sehingga fungsi/variabel lama bernama `owah`
pecah, dan 10 entri hantu `gui.unduh` dkk dihapus. Dokumen/contoh
hanya memakai nama baku. Alias boleh dibuang paling cepat v1.0, dengan
satu pengecualian disengaja di v0.15.0: `ayo`, `kriya`, dan `fungsi`
sudah dibuang sebelum v1.0, karena penggantinya `iki` dan `fungsi`
adalah kata kunci satu-satunya, bukan alias berdampingan
(catatan migrasi lama). Sejak v0.20.0 `data`/`media`/`web` tetap nama
lama sebagai berkas `pustaka/*.jowo` sendiri saat itu, sedangkan
`gui` nama modul yang diakui di samping `pandeleng`, bukan hanya
alias lama (§10i); sejak v0.22.0 `data`/`media`/`web`/`gui` modul
utama, dan sejak v0.1.3 tinggal di `pustaka/<nama>/utama.jowo`
dengan shim lama di `pustaka/lawas/`.
Nilai tulisan runtime lama (`"muat"`, `"audio"`, `"video"`) BELUM
diubah di v0.9.0 — lihat §6/§9/§12.

---

## 1. Kata kunci

| Lama | Baku | Asal | Akar / alasan |
|---|---|---|---|
| tulis | `nulis` | Jawa umum | nulis = menulis; `tulis` bentuk Melayu/Indonesia |
| ayo (sampai v0.14) | `iki` (v0.15.0) | Jawa umum, makna teknis ciptaan proyek | iki = ini; `iki jeneng = ...` dibaca "ini namanya = ...". Pilihan pengguna proyek sendiri. CATATAN: kata yang sangat umum, dan kini dipesan — tidak bisa lagi jadi nama variabel/perangan/alias; di tulisan, komentar, dan prosa ia tetap kata biasa "ini" |
| yen | `yen` | Jawa umum | `yen` = jika |
| liyane | `liyane` | Jawa umum | liyane = yang lain |
| nalika | `nalika` | Jawa umum | nalika = ketika |
| kanggo | `kanggo` | Jawa umum | kanggo = untuk |
| ing | `ing` | Jawa umum | ing = di/dalam |
| nganti | `nganti` | Jawa umum | nganti = sampai |
| fungsi (v0.8), kriya (v0.9–v0.14) | `fungsi` (v0.15.0) | serapan teknis modern yang diakui | fungsi = pernyataan resmi dalam bahasa Indonesia modern, BUKAN kata Jawa lama; `kriya` yang digantikannya justru serapan lama (kata kerja/tindakan dalam tata bahasa Jawa). Dipilih pengguna proyek sendiri, jadi pengecualian disengaja dari "full Jawa", diakui di sini bukan diklaim Jawa. Makna proyek: fungsi fungsi, cekelan, tipe `fungsi(A) -> B`, cara watak/nglakoni, dan istilah dokumen/pesan galat untuk fungsi (fungsi umum/bawaan/pustaka) |
| balekake | `mbalekake` | Jawa umum | bali → mbalekake = mengembalikan (bentuk aktif baku) |
| bener | `bener` | Jawa umum | bener = benar |
| salah | `salah` | Jawa umum | salah = salah |
| lan | `lan` | Jawa umum | `lan` = dan |
| utawa | `utawa` | Jawa umum | `utawa` = atau |
| ora | `ora` | Jawa umum | `ora` = tidak |
| struktur | `wangun` | Jawa umum | wangun = bentuk/bangunan |
| — (baru) | `pamilih` | Jawa teknis ciptaan proyek | pilih → pamilih; enum = satu dari pilihan. CATATAN: pamilih harfiah "yang memilih"; `pilihan` lebih harfiah, nama proyek dipertahankan |
| cocogake | `cocogake` | Jawa umum | cocog = cocok → cocogake |
| mut | `owah` | Jawa umum | owah = berubah; `&owah x` |
| nganggo | `nganggo` | Jawa umum | nganggo = memakai |
| dadi | `dadi` | Jawa umum | dadi = menjadi/sebagai |
| — (baru v0.18.4) | `mandheg` | Jawa umum (berhenti) | kontekstual: pernyataan tersendiri di dalam perulangan, keluar dari perulangan terdalam (`break`); di luar perulangan ditolak Bosok; nama lama `mandheg(...)`/variabel tetap jalan |
| — (baru v0.18.4) | `terusake` | Jawa umum (lanjutkan) | kontekstual: pernyataan tersendiri di dalam perulangan, lanjut ke putaran berikutnya (`continue`); indeks `kanggo` rentang tetap naik; di luar perulangan ditolak Bosok; nama lama tetap jalan |
| `jembar` (v0.10.2–v0.41.0, diganti v0.42.0) | `wadah` (v0.42.0) | Jawa umum (wadah = tempat menampung), pemakaian teknis ciptaan proyek | `wadah nama: tipe = literal` variabel yang cakupannya seluruh program (global), salinan/cache per worker/proses. Kata lama `jembar` sebagai deklarasi global ditolak sejak v0.42.0; ubah dengan `jowo migrasi`. Nama lebar gambar tetap `jembar` (mis. `gambar_swara.jembar` = lebar gambar), bukan kata kunci |
| — (baru v0.42.0) | `umom` | Jawa umum (umum/bersama), pemakaian teknis ciptaan proyek | Pengubah `wadah`, bukan kata ke-58: `wadah umom nama: pengaman = gawe_*(literal)` data bersama satu proses (antarworker proses terpisah tetap salinan), wajib bertipe pengaman `atom_utuh`/`tandha_atom`/`kancing<T>`/`kancing_waca<T>`/`kunci_waca<T>` lama/`sapisan<T>`/`kancing_async<T>`; tanpa pengaman ditolak Hansip. API pengaman berpola `gawe_*`/`karo_*`/`isi_*`/`ana_*`/`waca_*`/`coba_cekel_*`/`culake_*` |

Alias deprecated: `tulis`, `balekake`, `struktur`, `mut`. Bukan alias
lagi sejak v0.15.0: `ayo`, `kriya`, `fungsi` — galat migrasi yang
menyebut penggantinya (`iki`, `fungsi`) dengan berkas:baris:kolom.

### 1a. Tujuh belas kata kontekstual v0.20.0

Hitungan kata khusus Jowo v0.20.0: **21** kata kunci inti yang
dipesan lexer, **27** kata kunci resmi dalam spesifikasi, dan
seluruhnya **57** kata aktif/kontekstual + **0** cadangan.
Ini **bukan** 57 kata inti: 30 kata kontekstual tidak dipesan
lexer, hanya bermakna khusus pada posisi sintaksnya, dan nama
lama di posisi lain tetap boleh dipakai sebagai nama biasa.
`asinkron` dan `enteni` tidak dihitung, karena Jowo memakai
`bebarengan` dan `ngenteni`.

Tujuh belas kata yang dulu cadangan dan aktif kontekstual
sejak v0.20.0 atas pilihan pemilik bahasa pada 21 Desember
2026:

| Kata kontekstual | Makna aktif | Asal |
|---|---|---|
| `tetep` | konstanta/nilai tetap | Jawa umum (tetap) |
| `publik` | penanda boleh dipakai modul lain (`pub`) | serapan teknis modern yang diakui |
| `modul` | fungsi modul sebaris | serapan teknis modern yang diakui |
| `makro` | makro pembangkit kode | serapan teknis modern yang diakui |
| `bebaya` | blok berisiko (`unsafe`) | Jawa umum (bahaya) |
| `njaba` | fungsi dari luar/FFI (`extern`), pasangan `njero` | Jawa umum (luar) |
| `ngasilake` | menghasilkan nilai bertahap (`yield`) | Jawa umum (menghasilkan) |
| `coba` | blok percobaan gaya `try` | Jawa umum/serapan yang sudah Jawa (mencoba) |
| `gabungan` | union tingkat rendah | Jawa umum (gabungan) |
| `paket` | paket/crate antarproyek | serapan teknis modern yang diakui |
| `gawan` | nilai/cara/cabang bawaan (default) | Jawa umum (bawaan) |
| `ngendi` | batas generik rumit (`where`) | Jawa umum (di mana) |
| `dhewe` | akar modul/paket sendiri | Jawa umum (sendiri) |
| `tandha` | label perulangan | Jawa umum (tanda) |
| `abstrak` | bentuk dasar abstrak | serapan teknis modern yang diakui |
| `warisan` | pewarisan (`inheritance`) | Jawa umum (warisan) |
| `aman` | penanda aman (`safe`), pasangan `bebaya` | Jawa umum (aman) |

`mandheg` dan `terusake` (aktif kontekstual sejak v0.18.4):
pernyataan tersendiri di dalam perulangan. `mandheg` keluar
seketika dari perulangan terdalam; `terusake` melewati sisa
putaran ini dan lanjut ke putaran berikutnya (pada `kanggo`
rentang indeks tetap naik, pada `kanggo` koleksi lanjut ke
isi berikutnya). Tanpa label keduanya hanya berlaku untuk perulangan
terdalam; sejak v0.20.0 `tandha label:` memungkinkan
`mandheg label`/`terusake label`. Di luar perulangan —
termasuk di dalam fungsi tanpa perulangan dan di dalam
closure di dalam perulangan — keduanya ditolak Hansip dengan
pesan Bosok dan tidak menghasilkan binari. Karena
kontekstual, nama lama tetap jalan di posisi lain: variabel
`mandheg`/`terusake`, fungsi `mandheg()`, tetepan
`mandheg = bener` di dalam `nalika`, dan pemakaian sebagai
nilai. Contoh aktif: `contoh/03-kontekstual/10-mandheg.jowo`
dan `contoh/03-kontekstual/11-terusake.jowo`; suite
`uji/mandheg_terusake_e2e.py`.

Ketujuh belas kata diaktifkan sebagai fitur nyata berbentuk
kontekstual. Suite membuktikan nama lama di posisi lain tetap
jalan, Hansip memberi pesan Bosok sebab+Ndandani, dokumentasi
Indonesia dan contoh aktifnya ada di `contoh/03-kontekstual/`
serta bab 23. Yang berubah hanya posisi khusus: `mandheg label`/
`terusake label`, panggilan makro `nama!(...)`,
`nganggo paket.x`/`nganggo dhewe.x`, dan akses privat modul
sebaris/paket dependensi.

## 2. Tipe

| Lama | Baku | Asal | Akar / catatan |
|---|---|---|---|
| angka (f64) | `pecahan` | Jawa umum | pecah → pecahan. `angka` = alias `pecahan`, BUKAN utuh |
| — | `utuh` | Jawa umum | utuh = bulat/lengkap; i64 |
| teks | `tulisan` | Jawa umum | tulisan = tulisan/teks |
| bool | `bolean` | Jawa teknis ciptaan proyek | bener → bolean = kebenaran |
| socket | `sambungan` | Jawa umum | sambung → sambungan |
| panjaluk | `panjaluk` | Jawa umum | jaluk → panjaluk = permintaan |
| tabel | `papan` | Jawa teknis ciptaan proyek | papan = alas/papan; papan dhata. CATATAN: `tabel` sendiri serapan lama; papan pilihan proyek |
| — | `panyimpen` | Jawa umum | simpen → panyimpen = penyimpan (SQLite) |
| daftar (istilah; sintaks tipe belum ada di v0.8) | `dhaptar<T>` | serapan lama yang sudah Jawa | dhaptar ejaan Jawa untuk daftar |
| — | `peta<K,V>` | serapan lama yang sudah Jawa | peta; makna kamus kunci→isi ditetapkan proyek |
| — | `asil<T,E>` + `Kasil(x)`/`Kliru(e)` | Jawa umum / teknis | asil = hasil; kasil = berhasil; kliru = keliru |
| — | `mbokmenawa<T>` + `Ana(x)`/`OraAna` | Jawa umum | mbokmenawa = mungkin/barangkali; ana = ada |
| &T / &mut T | `&T` / `&owah T` | — | pinjam / pinjam owah |

## 3. Builtin global (46 + tambah)

| Lama | Baku | Asal | Akar / alasan |
|---|---|---|---|
| dengarkan | `ngrungokake` | Jawa umum | krungu/rungu → ngrungokake = mendengarkan |
| terima | `nampa` | Jawa umum | tampa → nampa = menerima |
| sambung | `sambung` | Jawa umum | sambung sudah Jawa |
| waca | `waca` | Jawa umum | waca = baca |
| kirim | `kirim` | Jawa umum | kirim sudah Jawa |
| tutup | `tutup` | Jawa umum | tutup; lihat catatan `nutup_websocket` di §9 |
| metode | `cara` | Jawa teknis ciptaan proyek | cara = cara/jalan; cara panjaluk HTTP (GET/POST) |
| jalur | `jalur` | Jawa umum | jalur = jalur |
| kirim_http | `kirim_http` | nama diri/protokol | |
| kirim_json | `kirim_json` | nama diri/protokol | |
| ngandhut | `ngandhut` | Jawa umum | kandhut → ngandhut = mengandung |
| wiwitan | `wiwitan` | Jawa teknis ciptaan proyek | wiwit = mulai; frasa Jawa "diwiwiti karo" (dimulai dengan) dipendekkan menjadi `wiwitan(x, awalan)` |
| dawa | `dawa` | Jawa umum | dawa = panjang (bukan Indonesia); bali `utuh` |
| turu | `turu` | Jawa umum | turu = tidur |
| takon | `takon` | Jawa umum | takon = bertanya |
| dadi_angka | `tulisan_dadi_pecahan` | Jawa teknis ciptaan proyek | lihat §4 konversi; alias lama = pecahan |
| layani_http | `layani_http` | Jawa umum + protokol | layan → layani |
| waca_http | `waca_http` | Jawa umum + protokol | |
| panjaluk_bener | `panjaluk_bener` | Jawa umum | |
| panjaluk_galat | `panjaluk_galat` | Jawa umum | galat = keliru/salah (kata Jawa, dipinjam Indonesia); bali `utuh` |
| metode_http | `cara_http` | Jawa teknis ciptaan proyek | konsisten `cara` |
| jalur_http | `jalur_http` | Jawa umum + protokol | |
| query_http | `pitakon_http` | Jawa teknis ciptaan proyek | takon → pitakon = pertanyaan; query = pitakon |
| isi_http | `isi_http` | Jawa umum + protokol | |
| header_http | `sirah_http` | Jawa teknis ciptaan proyek | sirah = kepala; header = sirah panjaluk |
| param_query | `isi_pitakon` | Jawa teknis ciptaan proyek | isi query menurut namanya |
| form_http | `isian_http` | Jawa teknis ciptaan proyek | isi → isian = isian formulir |
| kuki_http | `titipan_http` | Jawa teknis ciptaan proyek | titip → titipan = data yang dititipkan server ke pandeleng (cookie) |
| jalur_cocog | `jalur_cocog` | Jawa umum | |
| rute_cocog | `dalan_cocog` | Jawa teknis ciptaan proyek | dalan = jalan/rute |
| param_rute | `isi_dalan` | Jawa teknis ciptaan proyek | isi bagian `:jeneng` pada rute |
| json_bener | `json_bener` | protokol + Jawa umum | |
| json_teks | `json_tulisan` | protokol + Jawa umum | |
| json_angka | `json_pecahan` | protokol + Jawa umum | + baru `json_utuh` (§4) |
| json_bool | `json_bolean` | protokol + teknis | |
| json_lolos | `json_lolos` | protokol + Jawa umum | lolos = lolos/diloloskan (escape) |
| kirim_respons | `kirim_wangsulan` | Jawa umum | wangsulan = jawaban/balasan |
| kirim_teks | `kirim_tulisan` | Jawa umum | |
| alih_http | `alih_http` | Jawa umum + protokol | alih = pindah |
| layani_statis | `layani_ajeg` | Jawa teknis ciptaan proyek | ajeg = tetap/tidak berubah; berkas ajeg = static |
| berkas_ana | `berkas_ana` | serapan lama yang sudah Jawa | berkas dipertahankan: API layanan sudah memakainya di `jeneng_berkas_bageyan`; mengganti jadi `layang` malah memecah API |
| waca_berkas | `waca_berkas` | serapan lama yang sudah Jawa | idem |
| nulis_berkas | `nulis_berkas` | serapan lama yang sudah Jawa | idem |
| nambah_berkas | `nambah_berkas` | serapan lama yang sudah Jawa | idem |
| lingkungan | `sakubeng` | Jawa teknis ciptaan proyek | kubeng → sakubeng = sekeliling; variabel lingkungan |
| lingkungan_angka | `sakubeng_pecahan` | Jawa teknis ciptaan proyek | + baru `sakubeng_utuh` untuk PORT (§4) |
| — (baru) | `wadhah_gawan` / `dalan_gawan` | Jawa teknis ciptaan proyek | wadhah = wadah/folder, dalan = jalan, gawan = bawaan yang dibawa serta; berkas gawan = berkas yang ikut program (HTML/CSS/CSV/gambar), disebut relatif berkas `.jowo` yang memanggil, bukan cwd. `gawan` di dokumen lain juga dipakai untuk nilai bawaan; di sini persis barang bawaannya |
| tambah (dhaptar) | `tambah` | Jawa umum | tambah sudah kata Jawa; hanya berlaku bila argumen pertama adalah `dhaptar` (daftar) |

## 4. Nama BARU integer/koleksi (terverifikasi di kompiler v0.9.0)

| Nama | Makna | Asal |
|---|---|---|
| `dadi_utuh(x)` / `dadi_pecahan(x)` | konversi umum; pecahan→utuh memotong ke nol, NaN/di luar i64 panik Jawa | Jawa teknis ciptaan proyek |
| `tulisan_dadi_utuh(t)` / `tulisan_dadi_pecahan(t)` | parse tulisan; yang tidak bisa dibaca jadi 0 (seperti `dadi_angka` lama, yang tetap alias pecahan) | Jawa teknis ciptaan proyek |
| `utuh_dadi_pecahan(n)` / `pecahan_dadi_utuh(n)` | konversi eksplisit antar angka | Jawa teknis ciptaan proyek |
| `dadi_tulisan(x)` | nilai → tulisan | Jawa teknis ciptaan proyek |
| `json_utuh(p, jeneng)`, `sakubeng_utuh(jeneng, bawaan)`, `dhata.kothak_utuh` | pasangan utuh dari yang pecahan | Jawa teknis ciptaan proyek |
| `lebokake(p, kunci, isi)`, `jupuk(p, kunci) -> mbokmenawa<…>`, `ana_kunci(p, kunci)`, `busak(p, kunci)`, `kunci_kabeh(p)`, `dawa(p)` | operasi peta; kunci=kunci, lebokake=masukkan, jupuk=ambil, busak=hapus. Peta dibuat dengan literal `{"a": 1}` atau `{}` beranotasi — tidak ada `peta_anyar()` | Jawa umum / teknis |
| `[]` beranotasi (`iki kosong: dhaptar<utuh> = []`) | dhaptar kosong; tidak ada `dhaptar_kosong()` | — |

Aturan literal yang JADI (bukan usulan lagi): **tidak ada promosi
literal**. Campuran utuh/pecahan yang terdeteksi ditolak — `a + 2.5`
untuk `a` utuh dan `f(1)` untuk parameter `pecahan` sama-sama galat;
tulis `1.0` atau `dadi_pecahan(...)`. Satu-satunya adaptasi otomatis
adalah argumen API runtime lama yang f64 (mis. `turu(0)`, port
`layani_http(8080, …)`), supaya program lama tidak pecah di batas API.

Nilai balikan hitungan yang kini bertipe `utuh`: `dawa`, `panjaluk_galat`,
`dhata.akeh_baris/akeh_kolom/etung/kothak_utuh`,
`gambar_swara.jembar/dhuwur`, `webkit.nomer_http/cacah_unduhan`.
Statistik `dhata`, `suwene`, dan `majune` tetap bertipe `pecahan`.

Nama BARU bootstrap v0.10.2 (semuanya istilah teknis Jawa ciptaan
proyek, kecuali yang disebutkan lain): `nulis_bita` (`bita` = byte,
serapan teknis yang sudah dipakai di runtime), `cacah_argumen` /
`argumen` (`cacah` = jumlah, kata Jawa umum; `argumen` serapan
teknis), `aksara` (kata Jawa umum yang berarti aksara; di sini
persis berarti byte, bukan aksara Unicode — dicatat di
`SPESIFIKASI.md`), `potong_tulisan` (`potong` = potong),
`nulis_galat` (`galat` = keliru), `metu` (kata Jawa umum yang
berarti keluar), dan `mesin_iki` (`mesin` = mesin, `iki` = ini;
arsitektur mesin yang menjalankan program).

## 5. `dhata` (nama lama `data`) — dhata [serapan lama yang sudah Jawa, Sanskerta]

| Lama | Baku | Asal | Akar |
|---|---|---|---|
| waca_csv / saka_csv / waca_json | sama | Jawa umum + protokol | `saka` = dari |
| bener / galat | sama | Jawa umum | |
| akeh_baris | `akeh_baris` | Jawa umum | akeh = banyak, baris |
| akeh_kolom / jeneng_kolom / kolom_ana | sama (`kolom`) | serapan lama yang sudah Jawa | kolom (Belanda) lama hidup di Jawa; `lajur/larik` di kamus justru baris, jadi mengarang `lajur`=kolom akan menyesatkan. Keputusan sadar: kolom tetap |
| sel | `kothak` | Jawa teknis ciptaan proyek | kothak = kotak; siji kothak papan |
| sel_angka | `kothak_pecahan` | Jawa teknis ciptaan proyek | |
| saring | `saring` | Jawa umum | saring = saring; operator tulisan `"ngandhut"` tetap |
| urutake | `urutake` | Jawa umum | urut → urutake |
| jumlah | `gunggung` | Jawa umum | gunggung = jumlah total |
| rata_rata | `pukul_rata` | Jawa teknis ciptaan proyek | pukul rata = rata-rata dalam ungkapan Jawa |
| paling_sithik / paling_akeh | sama | Jawa umum | sithik = sedikit |
| etung | `etung` | Jawa umum | etung/itung = hitung |
| kelompokake | `grombolake` | Jawa umum | grombol = kelompok/gerombol |
| nambah_baris | `nambah_baris` | Jawa umum | |
| sel_csv | `kothak_csv` | Jawa teknis ciptaan proyek | konsisten kothak |
| dadi_csv / dadi_json / nulis_csv / nulis_json | sama | Jawa umum + protokol | |

## 6. `gambar_swara` (nama lama `media`)

| Lama | Baku | Asal | Akar |
|---|---|---|---|
| kasedhiya | `kasedhiya` | Jawa umum | sedhiya → kasedhiya = tersedia |
| info | `katrangan` | Jawa umum | terang → katrangan = keterangan |
| jembar / dhuwur | sama | Jawa umum | jembar=lebar, dhuwur=tinggi |
| durasi | `suwene` | Jawa umum | suwe = lama → suwene = lamanya |
| jenis | `rupane` | Jawa umum | rupa = wujud → rupane. Nilai bali BELUM berubah di v0.9.0: tetap `"gambar"/"audio"/"video"` (jujur: ini sisa campuran, ditunda karena ganti nilai tulisan memecah perbandingan lama diam-diam) |
| owahi_ukuran | `owahi_ukuran` | Jawa umum | owah, ukur → ukuran |
| potong_gambar | `potong_gambar` | Jawa umum | |
| ireng_putih | `ireng_putih` | Jawa umum | ireng=hitam |
| puter_gambar | `puter_gambar` | Jawa umum | puter = putar |
| owahi_format | `owahi_wujud` | Jawa teknis ciptaan proyek | wujud = bentuk/format |
| potong_audio | `potong_swara` | Jawa umum | swara = suara |
| potong_video | `potong_tontonan` | Jawa teknis ciptaan proyek | tonton → tontonan = video |
| ekstrak_audio | `jupuk_swara` | Jawa umum | jupuk = ambil |
| gambar_cilik | `gambar_cilik` | Jawa umum | cilik = kecil (thumbnail) |

## 7. `pandeleng` (nama lama `gui`) — `deleng` (melihat) → `pandeleng` = penglihatan/layar pandang

| Lama | Baku | Asal | Akar |
|---|---|---|---|
| jendela | `jendela` | serapan lama yang sudah Jawa | Portugis janela, berabad-abad kata Jawa |
| label | `tandha` | Jawa teknis ciptaan proyek | tandha = tanda/penanda tulisan |
| input | `isian` | Jawa teknis ciptaan proyek | isian = tempat mengisi |
| centhang / dicenthang | sama | Jawa umum | centhang = tanda centang |
| tombol | `tombol` | serapan lama yang sudah Jawa | tombol hidup di Jawa sehari-hari; `pencetan` ciptaan baru tidak lebih jelas |
| nilai | `isine` | Jawa umum | isine = isinya |
| atur_nilai | `atur_isi` | Jawa umum | atur = atur |
| klik | `nutul` | Jawa umum | tutul → nutul = menekan/menyentuh |
| katon | `katon` | Jawa umum | katon = terlihat |
| sawise | `sawise` | Jawa umum | sawise = sesudah |
| jalan | `mlaku` | Jawa umum | mlaku = berjalan (jalan = Indonesia/dalan) |
| tutup | `tutup` | Jawa umum | |
| tema | `gaya` | Jawa umum | gaya = gaya/rupa; nilai `"peteng"/"padhang"` tetap |
| judhul | `judhul` | Jawa umum | ejaan Jawa judhul |
| petunjuk | `pituduh` | Jawa umum | tuduh → pituduh = petunjuk |

10 entri hantu unduhan di tabel `gui` v0.8 (`atur_omah, omah, unduh,
status_unduhan, kemajuan_unduhan, berkas_unduhan, galat_unduhan,
folder_unduhan, cacah_unduhan, batalake_unduhan` — terdaftar tanpa
runtime, lolos validasi lalu gagal di rustc) **dihapus** di v0.9.0,
bukan dibakukan. Unduhan adalah pekerjaan `webkit`.

## 8. `jagad_maya` (nama lama `web`) — `jagad maya` = dunia maya [istilah teknis]

| Lama | Baku | Asal | Akar |
|---|---|---|---|
| kasedhiya | `kasedhiya` | Jawa umum | |
| alat | `prabote` | Jawa umum | prabot = perkakas → prabote = perkakasnya (Node/Bun) |
| kompile_ts | `rakit_ts` | Jawa teknis ciptaan proyek | rakit = merakit; ts nama diri |
| bangun_situs | `rakit_panggonan` | Jawa teknis ciptaan proyek | `panggonan` = tempat; situs adalah tempat di dunia maya (`jagad maya`) |
| layani | `layani` | Jawa umum | |
| jalankan | `lakokake` | Jawa umum | laku → lakokake = jalankan |
| bukak_browser | `bukak_maya` | Jawa teknis ciptaan proyek | membuka alamat web di peramban sistem (`pandeleng`) |

## 9. `webkit` [nama diri]

| Lama | Baku | Asal | Akar |
|---|---|---|---|
| versi | `nomer_undhakan` | Jawa teknis ciptaan proyek | undhak = naik tingkat; versi = undhakan. Paling lemah di kamus ini — alternatif jujur: tetap `versi` [serapan]; bisa ditinjau lagi |
| render | `carane_gambar` | Jawa teknis ciptaan proyek | cara nggambar: bali `"cpu"/"gpu"` [nama diri] |
| tema | `gaya` | Jawa umum | konsisten pandeleng |
| jendela / bukak | sama | serapan lama / Jawa umum | bukak = buka |
| muat_html | `momot_html` | Jawa umum + protokol | momot = memuat (muat = Indonesia) |
| bali / maju / mandheg | sama | Jawa umum | mandheg = berhenti |
| muat_maneh | `momot_maneh` | Jawa umum | `maneh` = lagi |
| bisa_bali / bisa_maju | sama | Jawa umum | bisa sudah Jawa |
| lagi_muat | `lagi_momot` | Jawa umum | lagi = sedang |
| url | `alamat` | serapan lama yang sudah Jawa | alamat (Arab lama) |
| judhul_kaca | `judhul_kaca` | Jawa teknis ciptaan proyek | kaca = halaman |
| kemajuan | `majune` | Jawa umum | maju → majune = kemajuannya (0..1 pecahan) |
| kode_http | `nomer_http` | Jawa teknis ciptaan proyek | nomer = nomor |
| status | `kahanan` | Jawa umum | `ana` (ada) → `kahanan` = keadaan. Nilai BELUM berubah: tetap `"durung"/"muat"/"rampung"/"galat"` |
| galat | `galat` | Jawa umum | |
| jalanake_js | `lakokake_js` | Jawa umum + nama diri | |
| asil_js / nalika_owah / owah_pungkasan | sama | Jawa umum | pungkasan = terakhir |
| katon / sawise | sama | Jawa umum | |
| atur_omah / omah | sama | Jawa umum | omah = rumah (beranda) |
| unduh | `unduh` | Jawa umum | unduh = memetik/memanen; Indonesia meminjamnya untuk download — ini kata Jawa asli |
| status_unduhan | `kahanan_unduhan` | Jawa umum | nilai tetap `"muat"` dkk |
| kemajuan_unduhan | `majune_unduhan` | Jawa umum | |
| berkas_unduhan / galat_unduhan / cacah_unduhan / batalake_unduhan | sama | serapan lama / Jawa umum | cacah = hitung/jumlah; batal serapan lama |
| folder_unduhan | `wadhah_unduhan` | Jawa teknis ciptaan proyek | wadhah = wadah/tempat; folder = wadhah. Env tetap `JOWO_FOLDER_UNDUHAN` (tidak diganti di v0.9.0) |
| jalan | `mlaku` | Jawa umum | |
| tutup | `tutup` | Jawa umum | |
| — (baru v0.9.1) | `katrangan_tls` | Jawa umum + protokol | `katrangan` = keterangan; keterangan galat TLS yang sedang ditampilkan |
| — (baru v0.9.1) | `terusake_sertifikat_lokal` | Jawa teknis ciptaan proyek | hanya meneruskan sertifikat host lokal, secara eksplisit dan sementara |
| — (baru v0.10.0) | `panggolekan`, `atur_panggolekan`, `golek` | ciptaan proyek dari `golek` (mencari) | mesin/templat pencarian |
| — (baru v0.10.0) | `atur_proxy`, `proxy`, `bukak_setelan` | Jawa + serapan teknis | proxy dan panel pengaturan |
| — (baru v0.10.0) | `uripake_maneh` | Jawa umum | membuka lagi halaman setelah proses web mati |
| — (baru v0.10.1) | `atur_pangeling`, `pangeling` | Jawa teknis ciptaan proyek | `pangeling` = pengingat; di sini berarti pemakaian RAM peramban. Nilainya `irit` (hemat) atau `lumrah` (biasa), keduanya kata Jawa umum |
| — (baru v0.10.3) | `gaya_berkas`, `momot_maneh_gaya`, `berkas_gaya`, `galat_gaya` | Jawa teknis ciptaan proyek | `gaya` = tampilan; `momot maneh` = memuat ulang berkas CSS GTK tanpa menutup peramban |

| — (baru v0.11.0) | `jendela_trapan` | Jawa teknis ciptaan proyek | `trapan` dari `trap` = terapkan; di sini berarti aplikasi desktop. Ini bukan kata kamus untuk aplikasi |
| — (baru v0.11.0) | `ndhaptarake_prentah`, `kirim_kadadeyan` | Jawa teknis ciptaan proyek | `dhaptar` = daftar, `prentah` = perintah, `kadadeyan` = kejadian (event) |
| — (baru v0.11.0) | `isi_tulisan`, `isi_utuh`, `isi_pecahan`, `isi_bolean`, `isi_json` | Jawa umum + protokol | kolom data JSON perintah |
| — (baru v0.11.0) | `jowo.timbali`, `jowo.rungokake` (JS) | Jawa umum | `timbali` = panggil, `rungokake` = dengarkan kejadian |
| — (baru v0.11.1) | Tampilan, Peteng, Padhang, Alas, Wengi, Kembang, Kopi, Berkas dhewe (UI Setelan) | Jawa umum | tampilan = penampilan; nama-nama tema warna, bukan istilah teknis |
| — (baru v0.11.2) | `bukak_piranti`, `katrangan_piranti`, Piranti (UI) | Jawa umum | `piranti` = alat; di sini panel pemeriksa halaman yang aman |
| — (baru v0.12.0) | pemeriksa jinising, `galat jinising`, `mbutuhake`, `diwenehi`, `durung cetha` | Jawa teknis ciptaan proyek | `jinising` = jenis/tipe; pemeriksa jinising = pemeriksa tipe (type checker). Ini istilah teknis proyek, bukan klaim kata kamus lama untuk kompiler |

## 10. `layanan` (baru v0.9.0)

`layani_https` [protokol], `bukak_panyimpen`, `lakokake` (SQL; sql nama diri
bila perlu disebut), `takon_panyimpen`, `wiwit_rerembugan`,
`rampungake_rerembugan`, `batalake_rerembugan` (rerembugan = perundingan →
transaksi [teknis]), `cacah_bageyan`, `jeneng_bageyan`, `isi_bageyan`,
`jeneng_berkas_bageyan`, `simpen_bageyan` (`bageyan` = bagian multipart
[teknis]), `gawe_sesi`, `sesi_sapa`, `metu_sesi`, `kirim_karo_sesi`
(sesi [serapan lama yang sudah Jawa]; `sapa`=siapa, `metu`=keluar, `karo`=dengan),
`sandi_digawe`, `sandi_cocog` (sandi = sandi/rahasia [Jawa umum]),
`lolos_html`, `websocket_ana`, `tampani_websocket`, `waca_pesen`,
`kirim_pesen`, `nutup_websocket` (pesen = pesan; nutup bentuk aktif —
sedikit tidak konsisten dengan `tutup` di tempat lain, tapi tetap Jawa
baku dipertahankan).

## 10a. Istilah baru v0.13.0

Semua makna teknis di bawah **ciptaan proyek ini** dari akar Jawa,
kecuali yang ditandai umum/serapan/protokol; bukan klaim kata kamus
lama untuk kompiler atau jaringan.

| Nama | Makna | Asal |
|---|---|---|
| `anyar`, `bangun`, `lakokake`, `uji` (perintah proyek) | buat proyek baru, bangun, jalankan, uji | Jawa umum; makna perintahnya ciptaan proyek |
| `jowo.proyek` (lama `jawac.proyek` v0.13.0, `jawa.proyek` sampai v0.25.0, `wojo.proyek` pada Wojo v0.1.0–v0.1.5; yang lama ditolak, migrasikan dengan `piranti/migrasi-jowo.py`), `jeneng`, `utama`, `target` | berkas proyek dan kuncinya | jeneng/utama Jawa umum; `target`/`proyek` serapan teknis yang dipertahankan apa adanya, diakui bukan Jawa lama |
| `asil/` (folder hasil), `uji/*.jowo` | binari hasil bangun; uji program `.jowo` | Jawa umum, tata letaknya ciptaan proyek |
| `ngrungokake_alamat`, `layani_http_alamat`, `layani_https_alamat` | dengarkan/layani di alamat pilihan | Jawa umum + protokol; akhiran `_alamat` ciptaan proyek |
| `atur_wates_sambungan` | atur batas sambungan per alamat IP | Jawa teknis ciptaan proyek: wates = batas, sambungan = koneksi |
| `atur_cathetan_layanan` | nyalakan/matikan catatan layanan | Jawa teknis ciptaan proyek: cathetan = catatan/log |
| `sambungan_bener`, sambungan rusak | sambungan hidup atau hasil gagal | Jawa teknis ciptaan proyek |
| `tandha_csrf`, `csrf_bener` | token CSRF terikat sesi dan pemeriksanya | tandha = tanda [Jawa umum] + `csrf` nama protokol, seperti http/websocket; gabungannya ciptaan proyek |
| `ngidini_asal_websocket` | izinkan satu asal WebSocket | Jawa teknis ciptaan proyek: idin = izin, asal = origin; websocket protokol |
| `atur_berkas_sesi`, sesi awet | sesi persisten di berkas | Jawa teknis ciptaan proyek: awet = tahan lama; berkas/sesi serapan lama |
| wates sarang, rante impor, cuplikan galat | batas kedalaman, rantai impor, cuplikan pesan galat | Jawa teknis ciptaan proyek |
| `kabeh.py`, `--dhaptar`, `--wates`, dilewati dengan sebab (frasa lama) | regresi penuh, daftar, batas waktu, dilewati beralasan | Jawa umum/teknis ciptaan proyek |
| pengerasan, produksi (dokumen) | hardening; tingkat produksi di PRODUKSI.md | kata dokumen Indonesia, bukan nama API Jowo |

## 10b. Istilah baru v0.14.0

Makna teknisnya ditetapkan proyek ini di SPESIFIKASI.md §6a/§16;
akar katanya di bawah, jujur mana yang ciptaan.

| Nama | Makna | Asal |
|---|---|---|
| `jowo` (binari), `jowo.proyek`, `--tanpa-cache`, `--resikake-cache`, `-c`, `-i`/`--repl` | kompiler/CLI langsung; berkas proyek; cache kompile | `jowo` nama bahasa sendiri; resik = bersih [Jawa umum]; `cache`/`repl`/`-c`/`-i` istilah alat yang diakui bukan Jawa lama, dipertahankan supaya dikenali |
| Jowo, *Jowo, ditempa kaya wojo*, `jowo-editor`, env `JOWO_*`, cache `jowo`, MIME `text/x-jowo`, ikon J baja berpamor | identitas aktif sejak v0.2.0 (keputusan pemilik 17 Des 2026); Wojo hanya sejarah v0.1.0–v0.1.5, alias/migrasi terlabel, dan kata wojo dalam slogan | nama diri proyek; wojo = waja/baja [Jawa umum], slogan ciptaan pemilik |
| `metu`, `pitulung`, `wiwit_maneh` (REPL) | keluar, bantuan, mulai lagi | Jawa umum; makna perintah REPL ciptaan proyek |
| cekelan | closure: fungsi tanpa nama yang menangkap salinan variabel | cekel [Jawa umum: pegang]; makna teknisnya ciptaan proyek |
| jinising umum, fungsi umum, wates `T: ...` | generic dan batasnya | ciptaan proyek (umum = umum [Jawa umum]) |
| `watak` | trait | Jawa umum (sifat/tabiat), pemakaian teknis ciptaan proyek |
| `nglakoni` | impl | Jawa umum (menjalankan), pemakaian teknis ciptaan proyek |
| cara | method | Jawa umum, pemakaian teknis; bertabrakan makna `cara` metode HTTP (§12.3), konteksnya beda |
| `awake` / `Awake` | `&Self` / `Self` | teknis ciptaan proyek dari awak = badan/diri |
| gandhengan | tuple | dari gandheng [Jawa umum: bergandeng]; teknis ciptaan proyek |
| `kosong` | unit `()` | Jawa umum, pemakaian teknis ciptaan proyek |
| penjaga (`Gagal(e) yen ...`) | match guard | Jawa umum, pemakaian teknis ciptaan proyek |
| `rakit_tulisan` | format tulisan berpola | ciptaan proyek |
| `owahi_saben` | map eager | ciptaan proyek |
| `saring`, `lipet` | filter, fold eager | Jawa umum, pemakaian teknis ciptaan proyek |
| `BisaPadha`, `BisaUrut`, `BisaKaton` | watak bawaan sama/urut/terlihat | ciptaan proyek |
| kelas CSS `jowo-*` (alias lama `wojo-*`, `jawa-*`, dan `jawac-*`) | kelas GTK Browser Jowo/GUI | `jowo-*` sejak Jowo v0.2.0; alias lama dipertahankan supaya gaya.css pengguna tetap jalan, bukan nama aktif |

## 10c. Istilah NLL dan ownership v0.16.0

Makna teknisnya di SPESIFIKASI.md §9.

| Nama | Makna | Asal |
|---|---|---|
| `pindhah(u.perangan)` | memindah keluar satu perangan secara eksplisit | pindhah [Jawa umum: pindah], pemakaian teknis ciptaan proyek; nama pengguna senama tetap menang |
| silihan, panggon, perangan | borrow, place, field | silih/panggon/perangan [Jawa umum], makna teknis ciptaan proyek sejak v0.3, ditegaskan di sini |
| NLL, liveness, reborrow, two-phase borrow, Polonius | istilah pemeriksaan pinjam Rust dalam dokumen/pesan; nama pengguna Jowo untuk penjaganya kini Hansip (§10o) | istilah teknis Rust yang diakui, BUKAN kata Jawa; tidak ada kata kunci bahasa untuknya, jadi tidak diklaim dibakukan |

## 10d. Istilah generic dan trait v0.16.0

Makna teknisnya di SPESIFIKASI.md §6b; semuanya ciptaan teknis proyek
dari akar di bawah, bukan istilah kamus untuk generic/trait Rust.

| Nama | Makna | Asal |
|---|---|---|
| `turunan` | derive (`turunan BisaPadha`) | Jawa umum (keturunan/turunan), pemakaian teknis ciptaan proyek; kata kontekstual, bukan kata kunci dipesan |
| `BisaSalin` | watak bawaan Clone | ciptaan proyek, sejajar `BisaPadha`/`BisaUrut`/`BisaKaton` v0.14.0 |
| `salinan(x)` | Clone eksplisit | Jawa umum (salinan), pemakaian teknis ciptaan proyek; nama lokal/fungsi pengguna senama tetap menang |
| jinising gandheng (`jinising Asil`, `T.Asil`) | associated type | ciptaan proyek dari jinising + gandheng [Jawa umum: bergandeng]; `jinising` kontekstual di blok watak/nglakoni |
| cara gawan | default method | ciptaan proyek dari cara + gawan (bawaan) |
| `dinamis<Watak>` | trait object (jalan di backend asli sejak v0.34.0) | `dinamis` serapan teknis modern yang diakui, BUKAN kata Jawa lama; dipertahankan supaya dikenali, dicatat apa adanya seperti `fungsi` |
| isian jinising cetha (`kosongku<utuh>()`) | explicit type arguments / turbofish | ciptaan proyek dari isian + jinising + cetha (jelas) |
| obyek watak | trait object dalam pesan galat/dokumen | `obyek` serapan teknis yang diakui + watak |

## 10e. Istilah async inti; `ulir` sungguhan dihapus v0.34.0 (riwayat v0.16.0)

Makna teknisnya di SPESIFIKASI.md §6c. Yang berlaku:
`bebarengan`/`ngenteni` async inti backend asli. Nama ulir
sungguhan di tabel ini riwayat v0.16.0 dan dihapus di
v0.34.0 berlabel migrasi ke async inti; jangan dipakai lagi.
`bebarengan` dan `ngenteni` kata kontekstual, bukan kata
kunci dipesan.

| Nama | Makna | Asal |
|---|---|---|
| `ulir<T>`, `wiwit_ulir`, `wiwit_ulir_karo`, `gabung_ulir` (dihapus v0.34.0) | dulu thread/spawn/join; sekarang galat migrasi ke async inti | ulir [Jawa umum: benang pintal], padanan thread yang harfiah; pemakaian teknis ciptaan proyek |
| `BisaKirim` | batas Send | ciptaan proyek, sejajar `BisaPadha`/`BisaUrut`/`BisaKaton`/`BisaSalin` |
| `gawe_saluran`, `pangirim<T>`, `panampa<T>`, `kirim_saluran`, `tampa_saluran`, `tutup_pangirim`, `tutup_panampa` | channel tanpa batas, sender, receiver | saluran/kirim/tampa/tutup [Jawa umum], pemakaian teknis ciptaan proyek |
| `bareng<T>`, `gawe_bareng`, `waca_bareng`, `pasang_bareng`, `owahi_bareng` | `Arc<Mutex<T>>` | bareng [Jawa umum: bersama], ciptaan proyek; kata kunci di dalam bahasa tidak menyebut Arc/Mutex |
| `atom_utuh`, `gawe_atom`, `waca_atom`, `pasang_atom`, `tambah_atom`, `ganti_atom` | `Arc<AtomicI64>` | `atom` serapan teknis modern yang diakui, BUKAN kata Jawa lama; dipertahankan supaya dikenali, dicatat apa adanya seperti `dinamis` |
| `bebarengan fungsi` | async fn | bebarengan [Jawa umum: bersamaan] dari bareng; kontekstual, hanya langsung sebelum `fungsi` |
| `ngenteni` | await | ngenteni [Jawa umum: menunggu] dari enti; kontekstual, hanya langsung sebelum nama |
| `tembe<T>` | future | tembe [Jawa umum: kelak, nanti], pemakaian teknis ciptaan proyek |
| `gaweyan<T>`, `wiwit_gaweyan`, `batalake_gaweyan` | task, spawn tugas, cancel | gaweyan [Jawa umum: pekerjaan] dari gawe; batal serapan lama yang sudah Jawa |
| `lakokake_bebarengan` | block_on executor sendiri | ciptaan proyek dari lakokake + bebarengan |
| `turu_milidhetik`, `ngalah_sedhela`, `wates_wektu`, `tampa_bebarengan` | tidur async, yield, timeout, terima saluran async | turu/ngalah [mengalah]/sedhela/wates/wektu [Jawa umum]; `mili` serapan teknis yang diakui + dhetik |
| `pangrungu_bebarengan`, `sambungan_bebarengan`, `ngrungokake_bebarengan`, `port_pangrungu`, `nampa_bebarengan`, `waca_bebarengan`, `kirim_bebarengan`, `tutup_bebarengan` | TCP nonblocking: listener, stream, bind, accept, read, write | rungu [Jawa umum: dengar] → pangrungu; `port` serapan teknis yang sudah dipakai API lama |

## 10f. Istilah GUI native, rapikake/peling, ikon v0.17.0

Makna teknisnya di SPESIFIKASI.md §11 dan §17. Nama API GUI baru adalah
nama baku langsung, tanpa alias lama. Ciptaan proyek diakui apa adanya;
`tabel`, `menu`, `dialog`, dan `ikon` serapan teknis modern yang
dipertahankan supaya dikenali, dicatat seperti `fungsi` dan
`dinamis` — bukan kata Jawa lama.

| Nama | Makna | Asal |
|---|---|---|
| `baris`, `kolom` | wadah mendatar / menegak | baris [Jawa umum]; kolom serapan lama yang sudah Jawa (§11); pemakaian wadah ciptaan proyek |
| `gulung` | area gulir (scrolled window) | gulung [Jawa umum: gulung], pemakaian teknis ciptaan proyek |
| `atur_ngembang`, `atur_ukuran` | expand, ukuran diminta | kembang → ngembang [Jawa umum: mengembang]; ukuran [Jawa umum] |
| `tabel`, `nambah_baris_tabel`, `busak_baris_tabel`, `kosongake_tabel`, `cacah_baris_tabel`, `kothak_tabel`, `baris_kapilih`, `pilih_baris` | widget tabel GTK dan operasinya | `tabel` serapan teknis modern yang diakui, BUKAN kata Jawa lama; sengaja beda dari `papan` (tabel dhata CSV/JSON, ciptaan v0.9) supaya widget layar dan data tidak tertukar; busak/kosong/cacah/kothak/pilih [Jawa umum] |
| `papan_tulisan` | isian tulisan banyak baris | ciptaan proyek dari papan + tulisan |
| `pilihan` | dropdown | pilih → pilihan [Jawa umum], pemakaian teknis ciptaan proyek |
| `isian_angka`, `isine_angka`, `atur_angka` | spin button angka | isian ciptaan v0.9 (§7) + angka [Jawa umum] |
| `tandha_maju`, `atur_maju`, `majune` | bilah kemajuan (progress bar) | ciptaan proyek dari tandha (§7) + maju [Jawa umum]; `majune` sejajar `webkit.majune` |
| `nalika_owah` | callback saat isi/pilihan berubah | nalika + owah [Jawa umum], sejajar `webkit.nalika_owah` |
| `bilah_menu`, `menu`, `menu_tumindak`, `pamisah_menu` | bilah menu, menu, item menu, pemisah | `menu` serapan teknis modern yang diakui; bilah [Jawa umum: bilah], tumindak [Jawa umum: tindakan], pisah → pamisah |
| `dialog_bukak_berkas`, `dialog_simpen_berkas`, `dialog_pesen`, `dialog_takon` | dialog modal berkas/pesan/tanya | `dialog` serapan teknis modern yang diakui; bukak/simpen/pesen/takon [Jawa umum], berkas serapan lama yang sudah Jawa |
| `rapikake`, `--priksa`, `--cithak` | formatter; periksa saja; cetak ke stdout | rapi → rapikake, priksa, cithak [Jawa umum]; "formatter" istilah alat asing dalam dokumen, seperti `cache` |
| `peling`, `--kenceng` | linter J001–J010; keluar 1 bila ada peling | eling → peling [Jawa umum: peringatan/pengingat], kenceng [Jawa umum: kencang/ketat], pemakaian teknis ciptaan proyek; "linter" istilah alat asing dalam dokumen |
| `--ikon`, `ikon` di `jowo.proyek` | ikon PNG aplikasi Linux | `ikon` serapan teknis modern yang diakui, BUKAN kata Jawa lama; dipertahankan supaya dikenali. `.desktop`, `Terminal`, `Categories`, `Utility`, `_NET_WM_ICON` nama format/protokol sistem, tidak dibakukan |

## 10g. Istilah tab, gambar, grafik v0.18.0

Makna teknisnya di SPESIFIKASI.md §11. 14 nama API baru `pandeleng`
(total 60), nama baku langsung tanpa alias lama. `tab` dan `grafik`
serapan teknis modern yang diakui seperti `tabel`/`menu`/`dialog` —
bukan kata Jawa lama; `kaca`, `gambar`, `batang`, `garis`, `bunder`
Jawa umum.

| Nama | Makna | Asal |
|---|---|---|
| `tab`, `kaca_tab`, `cacah_tab`, `tab_aktif`, `pilih_tab` | GtkNotebook, halamannya, jumlah/aktif/pilih | `tab` serapan teknis modern yang diakui; kaca/cacah/pilih [Jawa umum], aktif serapan yang sudah umum; pemakaian teknis ciptaan proyek |
| `gambar`, `atur_gambar`, `kosongake_gambar`, `atur_ukuran_gambar`, `jembar_gambar`, `dhuwur_gambar` | widget gambar lokal PNG/JPG dan ukurannya | gambar/kosong/ukuran/jembar/dhuwur [Jawa umum]; `PNG`/`JPG` nama format, tidak dibakukan |
| `grafik`, `atur_rupa_grafik`, `atur_dhata_grafik` | grafik Cairo dan datanya | `grafik` serapan teknis modern yang diakui, BUKAN kata Jawa lama; rupa [Jawa umum: rupa/bentuk], dhata serapan lama yang sudah Jawa |
| `"batang"`, `"garis"`, `"bunder"` | nilai rupa grafik: bar, line, pie | batang/garis/bunder [Jawa umum: batang, garis, bundar], makna grafiknya ciptaan proyek |

`GtkNotebook`, `GtkImage`, `GtkDrawingArea`, GdkPixbuf, dan Cairo nama
diri pustaka sistem dalam dokumen, bukan nama API.

## 10h. Istilah json, tanggal, unicode, proses, editor v0.19.0

Makna teknisnya di SPESIFIKASI.md §11. Nama baku langsung tanpa alias lama: `json` 26 API, `tanggal` 32, `unicode` 13, `proses` 8, dan 11
API `pandeleng` baru (total 71). Serapan yang diakui apa adanya di
bawah — `json`, `nul`, `objek`, `epoch`, `utc`, `iso`, `format`,
`lokal`, `unicode`, `kode`, `kursor`, `fokus`, `proses`, `program`
bukan kata Jawa lama; sisanya kata Jawa umum atau serapan lama yang
sudah Jawa, makna teknisnya ciptaan proyek.

| Nama | Makna | Asal |
|---|---|---|
| `json` (pustaka dan tipe), `nul`, `objek_kosong` | nilai JSON umum, null, objek | `json` [nama diri/protokol]; `nul` dan `objek` serapan teknis modern yang diakui, BUKAN kata Jawa lama |
| `urai`, `dadi_tulisan`, `dadi_tulisan_rapi`, `saka_bolean`/`saka_utuh`/`saka_pecahan`/`saka_tulisan`, `dhaptar_kosong`, `jinising`, `isine_bolean`/`isine_utuh`/`isine_pecahan`/`isine_tulisan`, `jupuk`, `jupuk_indeks`, `ana_kunci`, `kunci_kabeh`, `cacah`, `padha`, `atur`, `tambah`, `atur_indeks`, `busak`, `busak_indeks` | parse/tulis/buat/baca/ubah JSON | `urai`/`rapi`/`jinising`/`jupuk`/`kunci`/`padha`/`atur`/`busak` [Jawa umum]; `indeks` serapan yang sudah umum; pemakaian teknis ciptaan proyek |
| `tanggal` (pustaka dan tipe), `saiki`, `saka_komponen`, `geser_dhetik`, `ing_geser`, `taun`/`sasi`/`dina`/`jam`/`menit`/`dhetik`/`milidhetik`, `dina_minggu`, `jeneng_dina`, `taun_kabisat`, `cacah_dina_sasi`, `tambah_dina`/`tambah_jam`/`tambah_menit`/`tambah_dhetik`, `selisih_dhetik`/`selisih_milidhetik`/`selisih_dina` | tanggal/waktu dan komponennya | [Jawa umum] atau serapan lama yang sudah Jawa (tanggal, jam, menit, kabisat); `milidhetik` dan `komponen` bentukan/serapan teknis yang diakui |
| `saiki_utc`, `saka_epoch_dhetik`, `saka_epoch_milidhetik`, `epoch_dhetik`, `epoch_milidhetik`, `ing_utc`, `ing_lokal`, `dadi_iso`, `format` | UTC, epoch Unix, zona lokal, ISO 8601, pola format | `epoch`, `utc`, `iso`, `format`, `lokal` serapan teknis modern yang diakui (`utc`/`iso` nama baku dunia), BUKAN kata Jawa lama |
| `unicode`, `kode_aksara`, `saka_kode` | pustaka titik kode Unicode | `unicode` [nama diri teknis]; `kode` serapan teknis modern yang diakui; aksara [Jawa umum] |
| `cacah_aksara`, `aksara_ka`, `potong`, `walik`, `gedhe`, `cilik`, `resik`, `resik_wiwit`, `resik_pungkasan`, `golek`, `dhaptar_aksara` | tulisan per titik kode | [Jawa umum]; makna titik-kode-nya (bukan grapheme) ditetapkan proyek |
| `proses`, `golek_program` | jalankan program lain | `proses` dan `program` serapan teknis modern yang diakui, BUKAN kata Jawa lama |
| `lakokake`, `weton_pungkasan`, `galat_pungkasan`, `kapotong_pungkasan`, `bisa_dilakokake`, `wadhah_binari`, `wadhah_saiki` | jalankan tanpa shell dan hasilnya | lakokake/weton/galat/wadhah [Jawa umum/ciptaan proyek]; `binari` serapan teknis yang sudah dipakai dokumen proyek |
| `papan_kode`, `baris_kursor`, `kolom_kursor`, `atur_kursor`, `nalika_kursor_owah`, `fokus` | papan kode, kursor, fokus | `kode`, `kursor`, `fokus` serapan teknis modern yang diakui seperti `tabel`/`menu`/`dialog`; papan/baris/kolom [Jawa umum] |
| `atur_nomer_baris`, `atur_bisa_diowahi`, `nalika_arep_tutup`, `atur_judhul_jendela`, `anyarake_layar` | nomor baris, boleh diubah, cegat tutup, judul, segarkan layar | [Jawa umum]; pemakaian teknis ciptaan proyek |
| `warnani_jowo`, `panggonan_kursor_bita`, `pilih_tulisan`, `atur_ukuran_aksara` (v0.23.0) | pewarnaan sintaks, posisi kursor bita, pilih tulisan, ukuran aksara | warna/pilih/ukuran/aksara [Jawa umum]; `bita` dan `kursor` serapan teknis yang diakui; `sintaks` sengaja tidak dipakai nama API |
| `busak_kelas`, `tombol_kapencet` (perluasan GUI umum v0.2.2, untuk Kasir Windows v1.1.0) | melepas kelas CSS widget; id tombol terakhir diklik untuk callback bersama slot | busak/kapencet [Jawa umum]; `kelas` serapan teknis yang sudah diakui |
| `gaya_css`, `atur_kelas`, `atur_katon`, `atur_jarak`, `atur_pinggir`, `atur_ngembang_arah`, `tombol_ikon`, `pintasan`, `atur_judhul_tabel`, `cendhakake_tandha`, `isi_wadhah` (editor modern v0.23.0) | CSS GTK sendiri, kelas, tampil/sembunyi, jarak/pinggir wadah, mengembang satu sumbu, tombol ikon, pintasan papan ketik, judul tabel, label dipendekkan, isi folder | katon/jarak/pinggir/arah/cendhak/wadhah [Jawa umum]; `css`, `kelas`, `ikon`, `pintasan` serapan teknis modern yang diakui |

`GtkTextView`, GtkSourceView, RFC 8259, ISO 8601, libc, `localtime_r`,
`TZ`, `JOWO_BIN`, dan Editor Jowo nama diri/standar/env dalam
dokumen, bukan nama API. `editor` sendiri serapan teknis modern di
nama contoh dan dokumen, tidak diklaim Jawa lama.

## 10i. Istilah modul, `socket`, `http`, `gui` v0.20.0

Perilaku persisnya di SPESIFIKASI.md §10–§11: pustaka baku terpisah di
`pustaka/`, saat itu satu berkas `.jowo` per modul (sejak v0.1.3
paket modul utama ber-`utama.jowo` plus `lawas/`), nama polos,
paket folder,
`JOWO_DALAN`. Nama modul baku dipesan: `nganggo tanggal` selalu modul
baku, berkas lokal senama tidak menimpanya dan hanya bisa lewat path
kutip. Yang baru di sini hampir semuanya **nama modul dan nama
pendek di dalam modul**, bukan kata baru: API `socket`/`http` adalah
nama global §3/§10a yang akhiran mubazirnya dibuang di dalam modulnya
(`http.layani` = `layani_http`, `http.cara` = `cara_http`,
`socket.bener` = `sambungan_bener`), jadi asal tiap katanya tetap
seperti tercatat di sana. Serapan yang diakui apa adanya di bawah —
`socket`, `http`, dan `gui` bukan kata Jawa lama dan tidak dicarikan
kata Jawa kuno yang membingungkan untuk menggantinya.

| Nama | Makna | Asal |
|---|---|---|
| `socket` (modul) | TCP mentah: `ngrungokake`, `ngrungokake_alamat`, `ngrungokake_lokal`, `nampa`, `sambung`, `waca`, `kirim`, `tutup`, `bener`, `atur_wates` | [serapan teknis modern yang diakui], istilah jaringan yang dikenali di mana-mana, BUKAN kata Jawa lama. `socket` juga sudah lama tipe lama untuk `sambungan` (§13 SPESIFIKASI); kini dua tempat, tipe dan modul. Isi modulnya kata Jawa §3 |
| `http` (modul) | server/panjaluk/wangsulan HTTP: `layani`, `cara`, `jalur`, `pitakon`, `sirah`, `titipan`, `dalan_cocog`, `kirim`, `alih`, `layani_ajeg`, dan kawan-kawannya | [nama diri/protokol], sama seperti `http` di `layani_http` sejak dulu; bukan kata Jawa. Isi modulnya kata Jawa/ciptaan proyek §3, `json_*` protokol + Jawa |
| `gui` (modul) | GUI native GTK3, isinya sama persis dengan `pandeleng` | [serapan teknis modern yang diakui], singkatan Inggris graphical user interface, BUKAN kata Jawa lama. Dulu nama lama `pandeleng` (§7); sejak v0.20.0 berkas pustaka sendiri di samping `pandeleng`, sejak v0.1.3 `pustaka/gui/utama.jowo` dengan shim `pustaka/lawas/pandeleng.jowo`, dipilih supaya dikenali, bukan karena `pandeleng` dibuang |
| `pustaka`, `pustaka/` | folder pustaka baku di samping binari | pustaka [serapan lama yang sudah Jawa, Sanskerta]; pemakaian teknisnya ciptaan proyek |
| `ngrungokake_lokal` | bind TCP `127.0.0.1` | ngrungokake [Jawa umum, §3]; `lokal` serapan teknis modern yang diakui, sama seperti di §10h |
| `SUKSES` (200), `ORA_KETEMU` (404), `JEMBAR_BAKU`, `DHUWUR_BAKU`, `MENIT_SADINA`, `json.tulisan_kosong`, `unicode.kosong` | konstanta dan pembungkus Jowo di berkas pustaka | `ora ketemu`/`jembar`/`dhuwur`/`baku`/`sadina`/`kosong` [Jawa umum]; `sukses` dan `menit` serapan yang sudah umum, tidak diklaim Jawa lama |
| `atur_wates`, `atur_cathetan`, `layani_alamat`, `isi`, `isian`, `galat` (di dalam modul) | nama pendek `atur_wates_sambungan`, `atur_cathetan_layanan`, `layani_http_alamat`, `isi_http`, `isian_http`, `panjaluk_galat` | kata yang sama dengan §3/§10a; yang baru hanya pemendekannya karena modulnya sudah menyebut konteksnya |

`JOWO_DALAN` dan `JOWO_PUSTAKA` nama env (dalan/pustaka kata Jawa,
bentuknya konvensi env), `PYTHONPATH`, Python, CPython, `_json`,
extension, dan FFI nama diri/istilah alat dalam dokumen, bukan nama
API. Extension internal `_gui`/`_socket`/`_http` dan seterusnya juga
bukan nama pengguna: hanya boleh diimpor dari dalam pustaka baku.
`modul` dan `paket` sendiri serapan teknis modern di dokumen dan
pesan galat, tidak diklaim Jawa lama.

## 10j. Istilah framework situs `html`, `css`, `javascript`, `situs` v0.21.0

Perilaku persisnya di SPESIFIKASI.md §11. Nama pintunya diakui apa
adanya — `html`, `css`, `javascript`, dan `http` nama standar dunia,
`situs` dan `framework` serapan modern — dan tidak dicarikan kata Jawa
kuno yang membingungkan. Isi API-nya kata Jawa atau ciptaan proyek di
bawah; nilai tulisan yang memang kesepakatan dengan peramban (`"GET"`, `"POST"`,
rupa isian `"text"`/`"date"`/`"search"` dan kawan-kawannya, nama kelas
CSS `jowo-...`, kunci JSON `galat`/`pesen`/`dhata`) tetap bentuknya.

| Nama | Makna | Asal |
|---|---|---|
| `html` (modul) | pembangun halaman/komponen HTML yang di-escape | [nama diri/protokol], standar W3C/WHATWG; BUKAN kata Jawa. Isinya kata Jawa di bawah |
| `css` (modul) | tema, tata letak responsif, komponen | [nama diri/protokol], standar W3C; bukan kata Jawa. `gaya`, `aturan`, `warna`, `layar` [Jawa umum] |
| `javascript` (modul) | naskah browser yang dibuat dari tindakan yang sudah dirancang | [nama diri], bahasa browser yang sebenarnya dihasilkan; bukan kata Jawa dan bukan klaim transpiler. `naskah` [serapan lama yang sudah Jawa], `tulisan_js` tulisan [Jawa umum] + `js` nama diri |
| `situs` (modul) | framework situs kecil di atas `http` | [serapan teknis modern yang diakui], dari Indonesia/Latin site; BUKAN kata Jawa lama. Ciptaan proyek lama `panggonan` tetap di `rakit_panggonan` (§12); `situs` dipilih pengguna proyek supaya dikenali, berdampingan dan dicatat harganya |
| `framework`, `CDN`, `nonce`, `middleware`, `templating`, `transpiler`, `escape`/`escaping` | istilah dokumen | [serapan teknis modern yang diakui] di dokumen, bukan nama API |
| `kaca`, `judhul`, `paragraf`, `tautan`, `gambar`, `kertu`, `sikil`, `wadhah`, `bageyan_kaca`, `isi_utama` | halaman, judul, paragraf, tautan, gambar, kartu, kaki, wadah, bagian, isi utama | [Jawa umum]; `paragraf` dan `kertu` serapan yang sudah umum, pemakaian teknis ciptaan proyek |
| `lolos`, `lolos_atribut`, `alamat_aman`, `mentah_ora_aman`, `atribut`, `unsur`, `gabung` | escape teks/atribut, alamat aman, mentah tidak aman, atribut, unsur, gabung | lolos/alamat/aman/mentah/unsur/gabung [Jawa umum]; `atribut` serapan teknis modern yang diakui |
| `formulir`, `isian`, `isian_dhelik`, `papan_tulisan`, `pilihan`, `centhang`, `tombol`, `pesen`, `panggon_pesen`, `tandha_kahanan`, `navigasi`, `tabel_html` | formulir dan komponennya | [Jawa umum/ciptaan proyek]; `formulir`, `navigasi`, `tabel` serapan teknis yang sudah umum seperti §10f |
| `padhang`, `peteng`, `otomatis`, `utama`, `mbebayani`, `sukses`, `galat`, `eling` | nilai tema/rupa tombol/pesan | padhang/peteng/utama/mbebayani/galat/eling [Jawa umum]; `otomatis` dan `sukses` serapan yang sudah umum |
| `nalika_klik`, `atur_tulisan`, `tuduhake`, `ndhelikake`, `ganti_katon`, `saring_tabel`, `mesthekake_formulir`, `priksa_formulir`, `muat_json`, `isi_tabel_json`, `kirim_formulir_json`, `kirim_json_klik` | tindakan browser | [Jawa umum] + `json`/`tabel`/`formulir` di atas; `klik` serapan teknis modern yang diakui (nama lama GUI §7, di sini di dalam `nalika_klik`/`kirim_json_klik`) |
| `dalan`, `jupuk`, `kirim`, `ajeg`, `mlaku`, `wangsulan`, `galat_json`, `pesen_json`, `kaca_galat`, `alih`, `isi_dalan`, `arep_json`, `pola_saiki`, `cara_diidini`, `cacah_dalan`, `atur_wates`, `atur_cathetan` | rute, GET, POST, statis, jalan, respons, galat, pengalihan, isian pola, batas, catatan | [Jawa umum/ciptaan proyek §3]; `pola` serapan yang sudah umum. `jupuk` untuk GET dan `kirim` untuk POST ciptaan proyek — `kirim` juga kata umum mengirim, maknanya ditentukan modulnya |
| `WATES_ISI`, `WATES_SIRAH`, `WATES_BERKAS_AJEG`, `KELAS_KOTHAK` dan kawan | konstanta batas/kelas | [Jawa umum/ciptaan proyek]; `kelas` serapan yang sudah umum |

`Content-Security-Policy`, `Allow`, `Location`, `X-Tandha-CSRF`,
`textContent`, `innerHTML`, `fetch`, `Accept`, `PORT`,
`ABSENSI_SITUS_DATA`, WebKitGTK, dan Xvfb nama header/DOM/env/alat
dalam dokumen, bukan nama API. Extension internal `_situs` juga bukan
nama pengguna: hanya boleh diimpor dari dalam pustaka baku.

## 10k. Tujuh modul utama v0.22.0 (riwayat; sejak v0.1.4 menjadi delapan dengan `webview2`, lihat §10r)

v0.21.0 terlalu pecah: membuat satu situs menuntut mengingat
`html`, `css`, `javascript`, `situs`, dan kadang `http`/`socket`
sekaligus. Koreksi pengguna proyek di v0.22.0: semuanya satu
framework `web`, dan modul lain diringkas per kebutuhan. Kode dan
contoh baru hanya diajarkan **7 modul utama** ini:

| Modul utama | Isi | Dependensi |
|---|---|---|
| `web` | satu framework web: `html_` halaman/komponen yang di-escape, `css_` gaya responsif tanpa CDN, `js_` naskah browser yang dirancang aman (bukan transpiler), `rute_` rute/API JSON/formulir/statis/header keamanan, `http_` server dan permintaan/respons mentah, `socket_` TCP mentah, `ts_` alat TypeScript/HTML/CSS/JS eksternal | hanya pustaka standar Rust; Node/Bun hanya dicari saat `ts_` benar-benar dipanggil. Tidak menautkan WebKitGTK, OpenSSL, SQLite, atau Argon2 |
| `gui` | GUI desktop native GTK3: jendela, tombol, tabel, tab, gambar, grafik, dialog, papan kode | GTK3 Linux native, hanya bila dipakai |
| `data` | papan CSV/JSON tanpa awalan, `json_` JSON umum bertipe dan bersarang RFC 8259, `aksara_` tulisan Unicode per titik kode | hanya pustaka standar Rust; SQLite tidak masuk sini |
| `sistem` | proses eksternal tanpa shell tanpa awalan, `wektu_` tanggal dan waktu ISO 8601/lokal/UTC | pustaka standar Rust dan libc sistem untuk waktu lokal |
| `media` | gambar, suara, dan video | `ffmpeg`/`ffprobe` eksternal, hanya saat dipanggil |
| `layanan` | HTTPS, SQLite, WebSocket, multipart, sesi, CSRF, sandi | OpenSSL + SQLite + Argon2 Linux native |
| `webkit` | browser dan trapan desktop WebKitGTK | WebKitGTK 4.1 Linux native; terpisah karena berat, terutama di proot |

Berkas, lingkungan, dan argumen tetap fungsi bawaan global
(`waca_berkas`, `nulis_berkas`, `sakubeng`, `argumen`, dan
kawan-kawannya), bukan modul. Bebarengan (ulir/async) juga tetap
sintaks dan tipe global. SQLite sengaja tidak dimasukkan ke `data`:
runtime-nya satu paket dengan OpenSSL dan Argon2 di `layanan`, jadi
`data` tetap bisa statis dan jalan di HP tanpa pustaka sistem itu.
`webkit` sengaja terpisah dari `web` dan `gui` karena WebKitGTK
berat di proot. **Mode jendela situs belum ada di v0.22.0** —
ditunda, bukan diam-diam dijanjikan; situs dibuka di browser, dan
jendela desktop memakai `gui` native atau trapan `webkit` yang
sudah ada.

Satu impor web yang utuh:

```jowo
nganggo web

fungsi omah(klien: sambungan, p: panjaluk):
    web.rute_kaca(klien, 200, web.html_kaca("Halo", "id", web.css_gaya("otomatis"), "", [web.html_isi_utama([web.html_judhul(1, "Halo " + web.rute_isi_pitakon(p, "jeneng"))])]))

fungsi siji(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{\"id\":\"" + web.rute_json_lolos(web.rute_isi_dalan(p, "id")) + "\"}")

iki a = web.rute_jupuk("/", omah)
iki b = web.rute_jupuk("/api/wong/:id", siji)
web.rute_mlaku("127.0.0.1", 8765)
```

Contoh itu dikompile dan dijalankan sungguhan saat rilis ini
diverifikasi (halaman dan API-nya di `127.0.0.1`), bukan hanya
ditulis di dokumen. Contoh paketnya `uji/fixtures/contoh-lama/absensi_situs/`
(`nganggo web` untuk seluruh web-nya, ditambah `data` dan
`sistem`) dan `uji/fixtures/contoh-lama/modul_ringkas/` (`web` + `data` + `sistem`,
jendelanya terpisah di `jendela.jowo` dengan `gui`). HTTP `web`
untuk lokal atau di belakang proxy tepercaya — **bukan klaim
internet publik**; batas produksinya di PRODUKSI.md.

**Kompatibilitas: nama lama tidak hilang.** `html`, `css`,
`javascript`, `situs`, `http`, `socket`, `jagad_maya`, `dhata`,
`json`, `unicode`, `tanggal`, `proses`, `gambar_swara`, dan
`pandeleng` tetap ada sebagai shim kompatibilitas/deprecated dan
kode lama tetap jalan; dokumen dan contoh baru saja yang tidak
lagi mengajarkannya. Tabel migrasinya:

| Nama lama | Kode baru |
|---|---|
| `html.<nama>` | `web.html_<nama>` |
| `css.<nama>` | `web.css_<nama>` |
| `javascript.<nama>` | `web.js_<nama>` |
| `situs.<nama>` | `web.rute_<nama>` |
| `http.<nama>` | `web.http_<nama>` |
| `socket.<nama>` | `web.socket_<nama>` |
| `jagad_maya.<nama>` | `web.ts_<nama>` |
| `web.<nama>` lama untuk TypeScript (mis. `web.kasedhiya`) | tetap jalan tanpa awalan; bentuk barunya `web.ts_<nama>` |
| `dhata.<nama>` | `data.<nama>` (papan tanpa awalan) |
| `json.<nama>` | `data.json_<nama>`; tipenya `json` atau `data.json` |
| `unicode.<nama>` | `data.aksara_<nama>` |
| `proses.<nama>` | `sistem.<nama>` (tanpa awalan) |
| `tanggal.<nama>` | `sistem.wektu_<nama>`; tipenya `tanggal` atau `sistem.tanggal` |
| `gambar_swara.<nama>` | `media.<nama>` |
| `pandeleng.<nama>` | `gui.<nama>` |
| `layanan`, `webkit` | tidak berubah |

**Lapisannya jujur.** Ini terusan/re-export di kompiler, bukan
salinan logika dan bukan runtime baru: sejak v0.1.3 implementasi
`.jowo` HTML/CSS/JavaScript/situs yang sama tinggal di dalam paket
`web` (`pustaka/web/html.jowo`, `css.jowo`, `javascript.jowo`, dan
`situs.jowo`), `pustaka/web/utama.jowo` publik meneruskannya dengan
awalan, dan shim nama lama di `pustaka/lawas/` meneruskan berkas
yang sama tanpa awalan. Jujurnya `lawas/` bukan arsip mati
seluruhnya: beberapa berkasnya tetap bahan modul utama — `web`
memakai `lawas/http.jowo`, `lawas/socket.jowo`, dan
`lawas/jagad_maya.jowo`; `data` memakai `lawas/json.jowo` dan
`lawas/unicode.jowo`; `sistem` memakai `lawas/tanggal.jowo`. Karena
itu paket **wajib** menyertakan `pustaka/` utuh (paket modul utama,
`lawas/`, dan `pustaka/README.md`) di samping binari `jowo`; binari
yang dipisah dari folder itu gagal jelas saat mengimpor modul baku.
Program hasil kompile tetap tidak butuh `pustaka/` saat jalan.
Runtime native Rust/FFI tetap extension internal kompiler (`_gui`,
`_http`, dan seterusnya), bukan klaim pustaka baku
seluruhnya Jowo, dan bukan 100% Rust.

Asal katanya diakui apa adanya: `web`, `gui`, `data`, `sistem`,
`media`, dan `webkit` serapan teknis modern/nama diri yang dipilih
supaya dikenali, **bukan** kata Jawa lama; `layanan`, `utama`
(berkas pintu paket, `pustaka/<nama>/utama.jowo` sejak v0.1.3),
`lawas` (folder nama lama `pustaka/lawas/` sejak v0.1.3; bukan
arsip mati seluruhnya, beberapa berkasnya tetap bahan modul utama),
`rute` (serapan yang sudah umum), `aksara`, dan `wektu` kata Jawa
atau serapan lama, pemakaian teknisnya ciptaan proyek. `njero`
nama folder lama sampai v0.1.2 dan tidak dipakai lagi sejak
v0.1.3. Awalan
`html_`/`css_`/`js_`/`http_`/`socket_`/`ts_`/`json_` nama
standar/protokol. Tidak dicarikan kata Jawa kuno yang
membingungkan untuk konsep modern ini. `pandeleng` tetap shim baku
Jawa untuk `gui`, dan nama lama lain tetap shim
kompatibilitas/deprecated — kamus ini tidak mengklaimnya hilang.

## 10l. Istilah produksi besar tahap 1 v0.23.0

Asal katanya diakui apa adanya, seperti biasa: tidak dicarikan kata
Jawa kuno yang membingungkan untuk konsep modern.

| Istilah | Makna | Asal |
|---|---|---|
| `terus-sambung` (`http_atur_terus_sambung`) | keep-alive: banyak permintaan satu sambungan | [Jawa umum] terus + sambung, [Jawa teknis ciptaan proyek] makna teknisnya |
| `meneng` | idle: sambungan diam di antara permintaan | [Jawa umum] |
| `mandheg rapi` (`http_atur_mandheg_rapi`) | graceful shutdown SIGTERM/SIGINT | [Jawa umum] mandheg + rapi, [Jawa teknis ciptaan proyek] |
| `unggahan` (`http_atur_unggahan`, `http_unggahan_*`) | upload besar mengalir ke berkas sementara | [Jawa umum] unggah, pemakaian teknis proyek; kata yang sama sudah dipakai unggahan multipart `layanan` |
| `tandha panjaluk` (`http_tandha_panjaluk`) | request id buatan server | [Jawa umum] tandha + panjaluk, [Jawa teknis ciptaan proyek] |
| `kahanan`, `siyap` (`http_kahanan_json`, `http_siyap`, `rute_dalan_kahanan`) | health/readiness proses | [Jawa umum] `kahanan` (keadaan), `siyap` (siap) |
| `sakubeng_utuh_aman`, `sakubeng_tulisan_aman`, `sakubeng_bolean_aman` | pengaturan `sakubeng` yang diperiksa; rusak = galat, bukan bawaan diam-diam | [Jawa teknis ciptaan proyek] sakubeng sudah ada; `aman` serapan lama yang sudah umum |
| `sambungan` (`pg_jupuk_sambungan`, `pg_balekake_sambungan`) | satu sambungan pool PostgreSQL | [Jawa umum]; tipe `sambungan` soket sudah ada, di sini tandha `utuh` |
| `rerembugan` (`pg_wiwit_rerembugan` dan kawannya) | transaksi | [Jawa teknis ciptaan proyek], kata yang sama dengan transaksi SQLite `layanan` |
| `kothak` (`pg_kothak`) | satu sel hasil takon, `OraAna` = NULL | [Jawa umum] kothak (kotak), sudah dipakai `data` |
| `cithakan` | hash SHA-256 isi migrasi di `jowo_migrasi` | [Jawa teknis ciptaan proyek], sudah dipakai cithakan sandi |
| `metrik`, `json` | metrik proses, log/hasil JSON | [serapan teknis modern yang diakui] / [nama diri/protokol]; tidak diklaim Jawa lama |
| `pg`, `pool`, `migrasi` | PostgreSQL, pool sambungan, migrasi skema | [serapan teknis modern yang diakui], seperti `tabel`/`dialog`; `pg` awalan nama diri PostgreSQL/libpq |

`X-Request-Id`, `Connection: close`, `Retry-After`, `$1..$n`,
`JOWO_DATABASE_URL`, `DATABASE_URL`, `JOWO_LIBPQ`, dan nama tabel
`jowo_migrasi` adalah kesepakatan eksternal (protokol/operator), jadi tetap
bentuknya. Tidak ada nama v0.22.0 yang hilang: 7 modul utama dan shim
lama tetap, API baru masuk `web` (`http_`/`rute_`), `sistem`
(`sakubeng_*_aman`), dan `layanan` (`pg_*`).

## 10m. Istilah GUI lengkap dan proses latar v0.24.0

| Istilah | Makna | Asal |
|---|---|---|
| `wit`, `oyod`, `simpul` (`wit_berkas`, `atur_oyod_wit`, `bukak_simpul_wit`) | pohon berkas, akar, simpul | [Jawa umum] wit (pohon), oyod (akar); `simpul` serapan lama yang sudah umum; makna teknis [Jawa teknis ciptaan proyek] |
| `reged` (`atur_reged_tab`) | penanda belum tersimpan di tab | [Jawa umum] reged (kotor), [Jawa teknis ciptaan proyek] untuk dirty |
| `bageyan`, `panggonan` (`bageyan_paned`, `panggonan_paned`) | bagian dan posisi pemisah paned | [Jawa umum] |
| `kothak` (`kothak_grid`, `atur_kothak_tabel`, `kothak_kanvas`) | sel grid/tabel, kotak kanvas | [Jawa umum], sudah dipakai `data`/`pg_kothak` |
| `diseret` (`nalika_berkas_diseret`, `berkas_diseret`) | drag-drop berkas | [Jawa umum] seret |
| `saklar`, `kalender`, `warna` | switch, kalender, warna | serapan lama yang sudah umum / [Jawa umum] |
| `saringan` (`dialog_bukak_berkas_saringan`) | filter ekstensi dialog | [Jawa umum] saring, sudah dipakai `saring` koleksi |
| `saben` (`saben`, `mandheg_saben`) | timer berulang | [Jawa umum] saben (setiap), [Jawa teknis ciptaan proyek] |
| `kabeningan`, `kandel`, `bunder`, `garis`, `latar` | opacity, tebal garis, lingkaran, garis, latar kanvas | [Jawa umum] bening/kandel/bunder/garis/latar |
| `latar` (`lakokake_latar` dan kawannya) | proses latar/background | [Jawa teknis ciptaan proyek]; kata yang sama dengan latar kanvas, konteks modulnya beda |
| `grid`, `paned`, `slider`, `tooltip`, `popover`, `clipboard`, `kanvas`, `mouse`, `animasi`, `konteks`, `tab` | nama widget/konsep GTK modern | [serapan teknis modern yang diakui], seperti `tabel`/`dialog`; tidak dicarikan kata Jawa kuno yang membingungkan dan tidak diklaim Jawa lama |

Tidak ada nama v0.23.0 yang hilang: 71 API baru masuk `gui`
(total 156, shim `pandeleng` sama) dan 7 proses latar masuk
`sistem`/`proses`. Notifikasi/tray tidak punya istilah karena
fiturnya memang tidak dibuat.

## 10n. Istilah bita mentah v0.25.0

| Istilah | Makna | Asal |
|---|---|---|
| `waca_bita`, `simpen_bita` | baca/simpan byte mentah utuh | [Jawa umum] waca/simpen + `bita` serapan teknis yang sudah dipakai `nulis_bita` (§4); `simpen` dipilih, bukan `nulis` lagi, karena ini simpan atomik yang menolak byte di luar 0..255, beda perilaku dari `nulis_bita` keluaran kompiler |
| `ukuran_berkas` | ukuran berkas dalam byte | [Jawa umum] ukur → ukuran, sudah dipakai `owahi_ukuran`/`atur_ukuran`; bukan `dawa_berkas`, karena `dawa` panjang tulisan/daftar/peta yang sudah di memori |
| `bageyan` (`waca_bita_bageyan`, `ganti_bita_bageyan`) | bagian/halaman berkas | [Jawa umum], kata yang sama dengan bagian multipart `layanan` dan paned `gui`; konteks bita-nya yang membedakan |
| `ganti` (`ganti_bita_bageyan`) | ganti satu bagian (timpa/sisip/hapus/potong) | [Jawa umum] ganti; satu kata untuk keempatnya karena memang satu operasi, bukan empat API |
| `wiwit`, `cacah`, `cacah_lawas`, `bita_anyar` | offset, jumlah, jumlah lama, byte baru | [Jawa umum] `wiwit` (mulai), `cacah` (jumlah), `lawas` (lama), `anyar` (baru); `wiwit` bukan `panggonan`, yang di `gui` posisi pemisah |

Tidak ada nama v0.24.0 yang hilang: lima bawaan global baru, berkas
tetap bukan modul seperti `waca_berkas`. `atomik`, `symlink`, `FIFO`,
dan `inode` hanya istilah dokumen/pesan galat, bukan nama API.
Editor Heksadesimal (`uji/fixtures/contoh-lama/hex_editor/`, perintah
`jowo-hex-editor`) tidak menambah nama API bahasa: `hex`,
`heksadesimal`, `ASCII`, `offset`, dan `nibble` serapan teknis
modern yang diakui di tampilan/dokumen aplikasi, bukan kata Jawa
lama dan tidak dicarikan padanan kuno yang membingungkan.

## 10o. Istilah Hansip v0.1.1

Makna teknisnya ada di `SPESIFIKASI.md` §9 dan §12a. `Hansip` dan
seruan `Bosok` adalah pilihan pengguna proyek sendiri; istilah modern
yang sudah dikenal tetap dipakai apa adanya, tidak dicarikan kata
Jawa kuno yang membingungkan.

| Istilah | Makna | Asal |
|---|---|---|
| Hansip | penjaga sebelum binari: pemuat sintaks/modul, nama/impor+tipe, ownership/pinjam, dan peringatan kebocoran (kompiler Jowo; riwayat awalnya di `src/hansip.rs`) | kata yang hidup dalam bahasa Jawa/Indonesia untuk penjaga keamanan lingkungan (asalnya singkatan Indonesia, bukan kata Jawa lama); makna teknis kompilernya ciptaan proyek v0.1.1, diakui apa adanya |
| `jowo hansip berkas.jowo` | memeriksa satu berkas; tanpa membuat binari, tanpa `rustc`, dan tanpa cache | perintah baru v0.1.1 dari nama Hansip |
| `jowo hansip` | memeriksa proyek `jowo.proyek` (tanpa `asil/`); tanpa membuat binari, tanpa `rustc`, dan tanpa cache | perintah baru v0.1.1 dari nama Hansip |
| `jowo hansip -` | memeriksa kode dari stdin; tanpa membuat binari, tanpa `rustc`, dan tanpa cache | perintah baru v0.1.1 dari nama Hansip |
| `Priksa Hansip` | menu Edit dan menu konteks di editor; menyimpan dulu, membuka panel, lalu melompat ke baris | `priksa` [Jawa umum: periksa] + Hansip |
| `Hansip nolak kodene:`, `Hansip: aman.` | baris kategori Bosok; keluaran bila `jowo hansip` lolos | Jawa umum, bentuk pesannya ciptaan proyek v0.1.1 |
| bosok; `Bosok! Kode mu bosok!` | seruan pembuka galat kode yang ditolak Hansip | `bosok` [Jawa umum: busuk/rusak]; seruannya persis pilihan pengguna proyek, hanya untuk galat kode — galat lingkungan bukan Bosok |
| Sebabe, Ndandani | bagian pesan Bosok: mengapa ditolak, dan perubahan yang bisa dicoba | `sebab` → `sebabe` (sebabnya), `dandan` → `ndandani` (memperbaiki) [Jawa umum], pemakaian dalam pesan galat ciptaan proyek |
| peling Hansip, peling bocor | peringatan pola wadah dalam `nalika bener` yang dibatasi secara persis (`SPESIFIKASI.md` §12a); bukan Bosok dan bukan jaminan semua kebocoran ditemukan | `eling` → `peling` [Jawa umum: peringatan, §10f] + `memori` serapan teknis modern yang diakui; berbeda dari linter `jowo peling` J001–J010 |
| bocor, tuwuh terus | kebocoran memori, pertumbuhan memori yang tidak berhenti | `bocor`/`tuwuh` (tumbuh) [Jawa umum], makna teknis ciptaan proyek; `leak` boleh disebut sekali dalam dokumen bila membantu, bukan nama API |
| ownership, `rustc`, statis | istilah teknis dalam dokumen/pesan | serapan/nama alat modern yang diakui, bukan kata Jawa lama dan bukan kata kunci bahasa |

## 10p. Istilah cache gaya CSS v0.1.2

Tidak ada nama API pengguna baru: `css_gaya`/`css_gaya_warna` dan
shim-nya tidak berubah. Yang baru hanya nama internal dan istilah
dokumen.

| Istilah | Makna | Asal |
|---|---|---|
| awak gaya | bagian gaya CSS yang sama untuk setiap tema/warna (dasar, komponen, layar), berbeda dari kepala ketetapan `:root` | `awak` (badan) + `gaya` [Jawa umum], pemakaian teknis ciptaan proyek v0.1.2 |
| `_css`, `awak_gaya`, `simpen_awak_gaya` | extension native tipis dan fungsi internalnya: satu tempat awak gaya untuk setiap proses; hanya boleh diimpor pustaka baku, bukan API pengguna | CSS nama protokol yang sudah ada; `simpen`/`awak`/`gaya` [Jawa umum] |
| cache, `OnceLock` | penyimpanan hasil rakitan sekali pakai; tipe pustaka standar Rust-nya | serapan teknis dan nama Rust modern yang diakui, bukan kata Jawa lama dan bukan nama API Jowo |

## 10q. Istilah fungsi `njero` dan komponen GUI (v0.1.4)

Makna teknis persisnya ada di `SPESIFIKASI.md` §10. Tidak ada nama
`nganggo` atau API lama yang berubah: yang baru hanya bentuk tanda
tangan di berkas pustaka baku dan tiga komponen GUI.

| Istilah | Makna | Asal |
|---|---|---|
| `njero _gui:` / `njero _webkit:` | blok tanda tangan extension native tanpa badan di berkas pustaka baku sendiri; kata kontekstual, bukan kata kunci lexer, dan ditolak dalam kode pengguna/REPL/`-c`/stdin | `njero` [Jawa umum: dalam], pemakaian teknis ciptaan proyek; extension-nya tetap nama internal `_gui`/`_webkit` yang sudah ada |
| `lawas <jeneng>` | di akhir fungsi `njero`: nama lama yang masih jalan dan simbol runtime-nya, contohnya `fungsi tandha(...) -> bolean lawas label` | `lawas` [Jawa umum: lama], bentuk fungsinya ciptaan proyek |
| `utuh_lawas` | hanya nilai balikan fungsi `njero`: f64 runtime lama yang sebenarnya hitungan `utuh`, diubah codegen menjadi i64; bukan tipe kode pengguna | `utuh` + `lawas` [Jawa umum], makna teknis ciptaan proyek |
| `gui.panyurung` | komponen label kosong yang mengembang satu sumbu untuk mendorong widget berikutnya (spacer) | `surung` → `panyurung` [Jawa umum: pendorong], makna teknis ciptaan proyek; namanya sudah dipakai sebagai id di editor/galeri sebelum menjadi API |
| `gui.isian_katandha` | isian dengan label di atasnya, labelnya `id + "_tandha"` | `isian` + `tandha` [Jawa umum], gabungan ciptaan proyek |
| `gui.bilah_kahanan` | label keadaan yang tulisannya yang terlalu panjang dipendekkan di layar (status bar) | `bilah` + `kahanan` [Jawa umum], gabungan ciptaan proyek seperti `bilah_menu` |
| komponen, `native/`, registry, DCE | logika `.jowo` di `pustaka/gui/komponen.jowo`; wadah runtime Rust/FFI; daftar API milik Program; membuang fungsi yang tidak dipakai, belum ada | serapan teknis modern yang diakui, bukan kata Jawa lama dan bukan kata kunci bahasa |

## 10r. Istilah `webview2` (v0.1.4 eksperimental)

Makna teknis persisnya ada di `SPESIFIKASI.md` §11. Nama API-nya
mengikuti `webkit` §9 setiap kali maknanya sama, jadi tidak ada kata
Jawa baru yang dikarang untuk konsep yang sudah mempunyai nama baku.

| Istilah | Makna | Asal |
|---|---|---|
| `webview2` (modul), WebView2, Evergreen Runtime, `WebView2Loader.dll` | peramban Windows Microsoft Edge WebView2: Runtime Evergreen yang terpasang dan loader x64 resmi di samping `.exe` | [nama diri/teknis Microsoft], bukan kata Jawa dan tidak diganti, seperti `webkit` |
| `webview2.kasedhiya`, `nomer_undhakan`, `galat_pungkasan` | Runtime+loader benar-benar ada; nomor versi Runtime; galat terakhir proses | `kasedhiya`/`undhakan`/`pungkasan` [Jawa umum] yang sudah ada di API lain |
| `jendela`, `bukak`, `momot_html`, `bali`/`maju`/`momot_maneh`/`mandheg`, `bisa_bali`/`bisa_maju`, `lagi_momot`, `alamat`, `judhul_kaca`, `kahanan`, `galat`, `mlaku`, `tutup` | satu jendela peramban beserta perintah/keadaannya | sama persis dengan `webkit` §9; ukurannya `utuh` asli, bukan `pecahan` lama |
| `profil` | nama wadah data peramban di `%LOCALAPPDATA%\jowo\webview2\` | serapan teknis modern yang diakui, bukan kata Jawa lama |
| Bali, Maju, Momot maneh, Mandheg, Bukak (toolbar); "Dimandhegake." | tombol toolbar Win32 dan keadaan sesudah Mandheg | [Jawa umum], sama dengan nama API-nya |
| toolbar, popup, tab, loader, COM, mock | bilah tombol Win32; jendela baru dari halaman; belum ada; DLL resmi; antarmuka native Windows; loader palsu hanya untuk uji, bukan WebView2 | serapan teknis modern yang diakui dalam dokumen, bukan kata kunci bahasa |

## 10s. Istilah jalur native dan Win32 editor (v0.1.5)

Makna teknis persisnya ada di `SPESIFIKASI.md` §10e dan `WINDOWS.md`.
Tidak ada API `gui` baru: 33 API yang sudah ada namanya sekarang
jalan juga di Win32.

| Istilah | Makna | Asal |
|---|---|---|
| `sistem.ing_windows` | apakah program ini jalan di Windows; hanya untuk tulisan/tempat yang berbeda di setiap sistem | `ing` [Jawa umum: di] + Windows [nama diri], gabungan ciptaan proyek |
| `sistem.dalan_mutlak` | jalur mutlak tekstual native tanpa menyentuh berkas (drive/UNC/verbatim/relatif-akar/relatif-drive di Windows, hanya `/` di Unix) | `dalan` [Jawa umum: jalan] + `mutlak` [serapan teknis modern yang diakui, seperti absolut dalam dokumen] |
| `sistem.dalan_kanonik` | jalur kanonik sistem bila berkasnya ada, tanpa awalan verbatim `\\?\` | `dalan` + `kanonik` [serapan teknis modern yang diakui] |
| `sistem.dalan_padha` | apakah dua jalur menunjuk tempat tekstual yang sama; di Windows tanpa memedulikan huruf besar/kecil | `dalan` + `padha` [Jawa umum: sama] |
| RichEdit, `SysTreeView32`, Job Object, PATHEXT, owner-draw, subset CSS | kontrol/aturan Windows asli dan lapisan uji/lingkungan dalam dokumen; subset CSS bukan mesin CSS GTK | [nama diri/teknis modern], bukan kata Jawa dan bukan kata kunci bahasa |

## 10t. Istilah Hansip, closure/async, drop, interior Jowo v0.17.0

Makna teknis persisnya ada di `SPESIFIKASI.md` §6, §6a, §6b,
§6c, §9, dan §12a. Ini rilis Jowo sesudah v0.16.0 optimasi,
bukan v0.17.0 jaman Jawascript (§10f). Nama baru mengikuti
pola yang sudah ada (`Bisa...`, `gawe_...`, `karo_...`) dan
istilah modern yang sudah dikenal tetap dipakai apa adanya,
tidak dicarikan kata Jawa kuno yang membingungkan.

| Istilah | Makna | Asal |
|---|---|---|
| `'a`, `'b: 'a`, `'selawase`, `'_` | lifetime bernama, outlives, lifetime selamanya, lifetime anonim turbofish | bentuk `'a` mengikuti Rust apa adanya, diakui bukan kata Jawa; `selawase` [Jawa umum: selamanya] |
| lifetime, elision, variansi, kovarian, invarian, MIR, CFG, liveness, loan region, provenance | istilah analisis Hansip dalam dokumen/pesan | istilah teknis Rust/kompiler yang diakui, BUKAN kata Jawa dan bukan kata kunci bahasa |
| `fungsi_owah(...) -> ...`, `fungsi_siji(...) -> ...` | jinising cekelan FnMut dan FnOnce; `fungsi(...)` tetap Fn | ciptaan proyek dari `fungsi` + `owah` [Jawa umum: ubah] / `siji` [Jawa umum: satu]; Fn/FnMut/FnOnce istilah Rust dalam dokumen |
| `nyekel(...)`, `nyekel(&x)`, `nyekel(&owah x)`, `nyekel(pindhah x)` | tangkapan cekelan eksplisit: salinan, pinjaman, pinjaman ubah per perangan, pindah | `nyekel` [Jawa umum: memegang] dari cekel (§10b), pemakaian teknis ciptaan proyek |
| `BisaBareng` | batas Sync, di samping `BisaKirim` (Send) | ciptaan proyek, sejajar `BisaKirim`/`BisaPadha`/`BisaUrut`/`BisaKaton`/`BisaSalin`; `bareng` [Jawa umum: bersama] |
| `lakokake_ulir_lingkup` (dihapus v0.34.0) | dulu ulir berlingkup; migrasi async inti | ciptaan proyek dari `lakokake` + `ulir` (§10e) + `lingkup` [serapan lama yang sudah Jawa] |
| `tembe<'a, T>` | future berlifetime dari `bebarengan fungsi` berlifetime | `tembe` §10e + lifetime `'a` di atas |
| `Pungkasan`, `fungsi pungkasan(&owah awake)`, `pungkasi(x)` | watak bawaan drop, hook-nya, dan memindahkan+menjalankan hook saat itu juga | `pungkas` [Jawa umum: akhir/terakhir] → `pungkasan`/`pungkasi`, pemakaian teknis ciptaan proyek; drop istilah Rust dalam dokumen |
| `kothak<T>`, `gawe_kothak`, `waca_kothak`, `pasang_kothak`, `ganti_kothak`, `jupuk_kothak` | mutasi interior Cell untuk skalar Copy | `kothak` [Jawa umum: kotak], pemakaian teknis ciptaan proyek; Cell istilah Rust dalam dokumen |
| `owah_njero<T>`, `gawe_owah_njero`, `karo_owah_njero`, `karo_waca_owah_njero` | mutasi interior RefCell lewat panggilan `karo_*` | ciptaan proyek dari `owah` + `njero` [Jawa umum: dalam]; RefCell istilah Rust dalam dokumen |
| `kunci_waca<T>`, `gawe_kunci_waca`, `karo_waca_kunci`, `karo_owah_kunci` | kunci baca-tulis RwLock lewat panggilan `karo_*` | ciptaan proyek dari `kunci` [Jawa umum] + `waca` [Jawa umum: baca]; RwLock istilah Rust dalam dokumen |
| `tandha_atom`, `gawe_tandha_atom`, `waca_tandha_atom`, `ganti_tandha_atom`, `ganti_yen_tandha_atom`, `ganti_yen_atom` | AtomicBool dan CAS (compare-and-swap) SeqCst | `tandha` [Jawa umum: tanda] + `atom` serapan teknis yang diakui (§10e); CAS/SeqCst istilah teknis dalam dokumen |
| dead stripping, DCE, devirtualisasi, korpus diferensial | membuang runtime/cabang tak terjangkau, panggilan cekelan langsung, korpus uji lawan rustc | istilah teknis kompiler/uji dalam dokumen, diakui bukan kata Jawa dan bukan nama API |
| `ringkih<T>` | weak reference — **belum ada**, disebut hanya sebagai celah | `ringkih` [Jawa umum: lemah/rapuh], nama cadangan ciptaan proyek, belum API |

## 10u. Istilah `trapan` lintas platform (Jowo v0.18.0)

Makna teknis persisnya ada di `SPESIFIKASI.md` §10b dan §11
bagian `trapan`. Nama `trapan` sendiri sudah dicatat di §9
sejak `jendela_trapan` v0.11.0 jaman Jawascript: **ciptaan
proyek ini** dari `trap` = terapkan, di sini berarti aplikasi
desktop — bukan kata kamus bahasa Jawa untuk aplikasi, dan
tidak diklaim begitu. Sejak Jowo v0.18.0 kata ciptaan proyek
itu naik menjadi nama modul utama ke-9, dipilih pemilik
proyek sebagai nama finalnya. Nama API-nya mengikuti
`webkit` §9 dan `webview2` §10r setiap kali maknanya sama,
jadi tidak ada kata Jawa baru yang dikarang untuk konsep yang
sudah mempunyai nama baku.

| Istilah | Makna | Asal |
|---|---|---|
| `trapan` (modul) | aplikasi desktop HTML/CSS/JavaScript lokal lintas platform satu kode Linux (WebKitGTK) / Windows (WebView2), logika Jowo | **ciptaan proyek** dari `trap` = terapkan (§9, sejak `jendela_trapan`); bukan kata kamus untuk aplikasi |
| `trapan.jendela`, `mlaku`, `tutup` | jendela dari folder aset lokal; putaran pesan; tutup | sama persis dengan `webkit` §9; ukurannya `utuh` asli, bukan `pecahan` lama |
| `trapan.ndhaptarake_prentah`, `kirim_kadadeyan` | daftarkan perintah allowlist JavaScript -> Jowo; kirim kejadian Jowo -> JavaScript | ciptaan proyek §9: `dhaptar` + `prentah`, `kadadeyan` = kejadian |
| `trapan.isi_tulisan/utuh/pecahan/bolean/json` | baca kolom JSON perintah menurut jenisnya | Jawa umum + protokol §9 |
| `trapan.kasedhiya`, `galat_pungkasan`, `dialog_pesen` | mesin WebView siap; galat terakhir; dialog modal kegagalan klik | `kasedhiya`/`pungkasan` [Jawa umum] §10r; `dialog`/`pesen` serapan yang sudah umum |
| `window.jowo.timbali`, `window.jowo.rungokake` (JS) | panggil perintah Jowo (Promise); dengarkan kejadian Jowo | Jawa umum §9: `timbali` = panggil, `rungokake` = dengarkan |
| WebView, allowlist, Promise, CSP, CDN | mesin tampilan web sistem; daftar perintah yang diizinkan; janji hasil JavaScript; kebijakan keamanan isi; jaringan pengantar aset | serapan teknis modern/nama diri yang diakui dalam dokumen, bukan kata Jawa dan bukan kata kunci bahasa |

## 10v. Istilah situs skrip / mode scripting (Jowo v0.23.0)

Mode scripting v0.23.0 menambah perintah `jowo layani`, modul
halaman `skrip`, dan cithakan `.cithakan`. Istilahnya memakai
kata Jawa yang sudah baku di proyek ini (`layani`, `kaca`,
`dalan`, `panjaluk`, `wangsulan`, `sirah`, `titipan`,
`bageyan`, `ajeg`, `mili`, `galat`) dan serapan teknis yang
diakui (`skrip`, `csrf`, `json`, `cookie` dalam penjelasan).
Tidak ada kata kunci bahasa baru: `skrip`, `layani`, dan
`cithakan` adalah nama modul/perintah/berkas, bukan tambahan
57 kata khusus. Makna persisnya di
`dokumentasi/26-situs-skrip.md` dan contoh
`contoh-situs-skrip/`.

| Istilah | Makna | Asal |
|---|---|---|
| `jowo layani` | perintah melayani situs skrip dari folder; flag `--dev/--produksi/--alamat/--port/--worker/--konfig/--tanpa-cache/--priksa` | `layani` Jawa umum = melayani; perintah CLI v0.23.0, bukan kata kunci |
| `skrip` (modul) | API panjaluk/wangsulan halaman situs; `nganggo skrip` di berkas kaca | serapan teknis modern yang diakui (script), nama modul v0.23.0 |
| situs skrip, berkas-kaca | situs yang halamannya berkas `.jowo` langsung menjadi dalan | gabungan istilah proyek |
| `layani.konfig` | berkas pengaturan situs (`mode`, `alamat`, `port`, `worker`, `sesi`, `db`, `csrf_wajib`, `unggahan_wadhah`, `unggahan_wates`, `jeneng_situs`) | `konfig` serapan teknis yang diakui |
| `cithakan`, `.cithakan`, `_cithakan/` | template HTML; `{{ }}` diloloskan, `{{{ }}}` mentah, `{# #}` komentar | `cithak` = cetak/cetak bentuk [Jawa umum]; di sini cetakan tampilan, dibedakan dari cithakan sandi (hash) bab 12 menurut konteksnya |
| `rangka`, `bageyan`, `panggon` (cithakan) | layout; block isi kaca; tempat block di rangka | Jawa umum: rangka = kerangka, bageyan = bagian, panggon = tempat |
| `kalebu`, `komponen` (cithakan) | include potongan cithakan; komponen dengan satu data pilihan | `kalebu` = termasuk/ikut masuk; `komponen` serapan teknis yang diakui |
| `kanggo ... ing ...`, `yen/liyane/rampung`, `indeks/kapisan/pungkasan` (cithakan) | perulangan, percabangan, nomor/pertama/terakhir perulangan | kata kunci dan kata Jawa yang sudah ada, dipakai ulang di cithakan |
| `isi_dalan`, `isi_pitakon`, `pitakon_akeh/utuh`, `isian*`, `isi_mentah`, `jinis_isi` | isi tangkapan dalan `[id]`; query; isian formulir; badan mentah; jenis isi | gabungan istilah proyek yang sudah ada |
| `sapa`, `sapa_teks`, `gawe_sesi`, `metu_sesi`, `sesi_jupuk/simpen/busak` | pengguna yang masuk; sapaan; mulai/akhiri sesi; data sesi | Jawa umum + `sesi` serapan lama |
| `pesen_sapisan_simpen/jupuk` | flash message: pesen tampil sekali lalu hilang | `sapisan` = sekali [Jawa umum] |
| `tandha_csrf`, `csrf_bener`, `csrf_isian`, `{% csrf %}` | token CSRF; pemeriksaan; isian tersembunyi formulir | `tandha` Jawa umum + CSRF protokol/nama diri §11 |
| `bageyan` (unggahan), `berkas_unggahan`, `simpen_unggahan`, `unggahan_wadhah/wates` | part multipart; cari berkas unggahan; simpan aman nama baru; folder sementara/batas ukuran | Jawa umum; `wates` = batas |
| `cara_diidini`, `miwiti/kirim/rampung`, `mili` | daftar cara HTTP yang diizinkan (lainnya 405); buka/kirim potongan/tutup streaming | Jawa umum; `mili` = mengalir |
| `kaca/teks/json/json_saka/pesen_json/galat/galat_json/alih/alih_kode/kosong/berkas/berkas_tampil` | bentuk wangsulan halaman | istilah proyek yang sudah ada |
| `lolos`, `lolos_atribut`, `alamat_aman`, `html_*` | pelolosan HTML/atribut; pembersihan alamat tujuan; pembantu komponen HTML aman | `lolos` Jawa umum = lepas/escape dalam konteks ini |
| `ajeg/`, `_galat/`, `_pustaka/`, `_data/` | folder statis yang dilayani apa adanya; kaca galat khusus; data/logika bersama; data hasil jalan server | `ajeg` = tetap/statis; awalan `_` berarti tidak dilayani langsung |
| `pangembangan`, `mode dev/produksi`, `tandha_panjaluk`, `nonce_csp`, `arep_json` | mode pengembangan; tanda unik panjaluk; nonce CSP; klien meminta JSON | Jawa umum + serapan teknis yang diakui |

## 11. Yang SENGAJA tidak diganti, dan alasannya

- `kolom, jendela, tombol, berkas, alamat, sesi, batal, dhata, dhaptar, peta`
  — serapan lama yang sudah jadi Jawa. "Full Jawa tanpa campuran"
  berarti tanpa Indonesia/Inggris modern (dengarkan, terima, label, input,
  klik, status, render, folder, browser…), bukan membuang kata Jawa
  berabad-abad hanya karena asal-usulnya asing. `kriya` dulu di daftar
  ini; sejak v0.15.0 ia diganti `fungsi` atas pilihan pengguna
  proyek sendiri — serapan teknis modern yang diakui, satu pengecualian
  sadar dari prinsip di atas, bukan bukti `fungsi` kata Jawa lama.
- `dawa, turu, takon, katon, sawise, omah, unduhan, galat, judhul, centhang,
  kasedhiya, cacah, sithik, ireng` — ini Jawa asli, walau sebagian mirip
  Indonesia (Indonesia yang meminjam, atau serumpun).
- Protokol/nama diri tetap: http https html js ts csv json webkit websocket
  sqlite cpu gpu zstd csrf GET/POST — sejak v0.20.0 `http` juga nama modul,
  dan `socket`/`gui` serapan teknis yang diakui sebagai nama modul
  (§10i), bukan diganti kata Jawa kuno yang membingungkan;
  `X-Tandha-CSRF`, `Origin`/`Host`/
  `Retry-After` sebagai nama header, nama env, jalur berkas, isi tulisan
  pengguna. `target` dan `proyek` di `jowo.proyek` (lama `wojo.proyek`/`jawa.proyek`/`jawac.proyek`) juga dipertahankan
  sebagai serapan teknis yang diakui, bukan diklaim Jawa lama.

## 12. Keraguan kosakata (jujur)

1. `nomer_undhakan` (versi) paling dipaksakan; `versi` bisa dibela sebagai serapan.
2. `titipan_http` (cookie), `sirah_http` (header), `layani_ajeg` (statis),
   `rakit_panggonan` (situs), `bukak_maya` (browser), `tontonan` (video),
   `wadhah` (folder), `sakubeng` (lingkungan), `papan` (tabel),
   `pamilih` (enum) — ciptaan teknis proyek, harus didefinisikan
   di SPESIFIKASI, jangan diklaim kata kamus.
3. `cara` untuk metode HTTP bertabrakan makna umum "cara", dan sejak
   v0.14.0 `cara` juga sebutan method di dokumen; diterima karena
   `cara_http` jelas dalam konteks dan method tidak punya kata kunci sendiri.
4. Nilai tulisan runtime lama (`"muat"`, `"audio"`, `"video"`) dan env
   `JOWO_FOLDER_UNDUHAN` sengaja BELUM diubah di v0.9.0, karena skrip
   migrasi tidak menyentuh tulisan dan perbandingan lama akan salah
   diam-diam. Ini sisa campuran yang diakui, calon v1.0.
5. `tandha_csrf` (tandha untuk token), `asal` untuk origin, `cathetan`
   untuk log, `awet` untuk persisten, dan akhiran `_alamat` adalah
   ciptaan teknis v0.13.0; definisinya di SPESIFIKASI.md, jangan diklaim
   istilah kamus.
6. Bentuk aktif tidak seragam (`waca/kirim/tutup` akar vs `nulis/nampa/nutup/
   ngrungokake` aktif). Disengaja: akar pendek yang sudah mapan di v0.8
   dipertahankan; keseragaman penuh akan mengganti hampir semua nama tanpa
   menambah kejawaan.

7. Istilah v0.14.0 di §10b — terutama cekelan, jinising umum, `awake`,
   gandhengan, `rakit_tulisan`, `BisaPadha`/`BisaUrut`/`BisaKaton` —
   ciptaan teknis proyek dari akar Jawa, bukan istilah kamus untuk
   closure/generic/trait/tuple. `cache` dan `repl` diakui istilah alat
   asing yang dipertahankan.

8. `iki` dan `fungsi` v0.15.0 (§1). `iki` kata Jawa umum untuk "ini",
   tetapi makna variabelnya ciptaan proyek, dan karena sangat umum ia
   kini tidak bisa dipakai sebagai nama — harga yang nyata, bukan
   gratis. `fungsi` serapan teknis Indonesia modern yang mengganti
   `kriya` yang sebenarnya lebih Jawa; dipertahankan karena itu pilihan
   pengguna proyek, dan dicatat apa adanya di sini. Keduanya juga
   istilah dokumen dan pesan galat, jadi "fungsi bawaan" berarti
   fungsi bawaan dalam istilah proyek ini, bukan istilah kamus.

9. Istilah v0.17.0 di §10f. `tabel`, `menu`, `dialog`, dan `ikon`
   serapan teknis modern yang diakui, bukan kata Jawa lama — empat
   pengecualian sadar lagi seperti `fungsi`, dipilih supaya
   dikenali pengguna desktop, bukan karena kata Jawa kuno yang
   membingungkan lebih baik. `tabel` juga sengaja berdampingan dengan
   `papan` (tabel dhata): dua kata untuk dua hal, harga yang nyata.
   `gulung`, `papan_tulisan`, `pilihan`, `tandha_maju`, `bilah_menu`,
   `rapikake`, dan `peling` ciptaan teknis proyek dari akar Jawa,
   definisinya di SPESIFIKASI.md, jangan diklaim istilah kamus.

10. Istilah v0.18.0 di §10g. `tab` dan `grafik` serapan teknis modern
   yang diakui, pengecualian sadar yang sama seperti `tabel`/`menu`/
   `dialog`/`ikon`; `kaca_tab`, `"batang"`/`"garis"`/`"bunder"` sebagai
   rupa grafik, dan nama gambar ciptaan teknis proyek dari kata Jawa
   umum — definisinya di SPESIFIKASI.md, jangan diklaim istilah kamus.
   `gambar` di `pandeleng` juga berdampingan dengan pustaka
   `gambar_swara` (olah media ffmpeg): dua hal beda, harga yang nyata.

11. Istilah v0.19.0 di §10h. `nul`, `objek`, `epoch`, `format`,
    `lokal`, `kode`, `kursor`, `fokus`, `proses`, `program`, dan
    `editor` serapan teknis modern yang diakui, pengecualian sadar
    yang sama seperti `fungsi`/`tabel`/`tab` — dipilih supaya
    dikenali, bukan kata Jawa kuno yang membingungkan; `json`,
    `unicode`, `utc`, `iso` nama diri/standar dunia. `aksara` di
    `unicode` berarti titik kode sedangkan `aksara(s, i)` lama tetap
    bita UTF-8: dua makna berdampingan, harga yang nyata dan dicatat
    di SPESIFIKASI.md. `tanggal` pustaka sekaligus tipe, seperti
    `json`; `potong`/`golek`/`cacah`/`urai`/`atur` nama pendek yang
    maknanya ditentukan pustakanya.

12. Istilah v0.20.0 di §10i. `socket` dan `gui` serapan teknis modern
    yang diakui dan `http` nama protokol, pengecualian sadar yang sama
    seperti `fungsi`/`tabel`/`tab` — dipilih supaya dikenali
    pemakai yang datang dari Python, bukan karena kata Jawa kuno yang
    membingungkan lebih baik; tidak satu pun diklaim kata Jawa lama.
    Harganya nyata dan dicatat: `gui` berdampingan dengan `pandeleng`
    untuk isi yang sama persis, `socket` berarti tipe lama
    `sambungan` sekaligus modul TCP, dan nama pendek seperti
    `http.isi`/`http.galat`/`socket.bener` hanya jelas karena
    modulnya — di luar konteks itu kata yang sangat umum. Isi
    modulnya sendiri tetap kata Jawa §3; yang asing nama pintunya.

13. Istilah v0.21.0 di §10j. `html`/`css`/`javascript`/`http` nama
    standar dunia dan `situs`/`framework` serapan modern yang diakui,
    pengecualian sadar yang sama seperti `fungsi`/`socket`/`gui`;
    tidak satu pun diklaim kata Jawa lama. Harganya nyata: `situs`
    berdampingan dengan ciptaan proyek `panggonan`, `kirim` berarti
    mendaftarkan POST di `situs` tetapi mengirim di tempat lain, dan
    `json` berarti modul JSON sekaligus `situs.json` respons. Isi
    API-nya sendiri kata Jawa/ciptaan proyek; yang asing nama pintunya
    dan kesepakatan dengan perambannya.

14. Istilah v0.3.0. `backend` dan `asli` pada `--backend=asli`:
    `backend` serapan teknis modern yang diakui (pengecualian sadar
    yang sama seperti `fungsi`/`gui`), `asli` kata Jawa umum
    untuk backend buatan Jowo sendiri, satu-satunya backend
    sejak v0.34.0; `--backend=rust` lama kini galat migrasi. Istilah layanan portabel mengikuti pola lama:
    `kripto_*`, `oauth2_*`, `websocket_klien_*`, `http_*` memakai
    nama diri/protokol (`kripto`, `oauth2`, `websocket`, `http`,
    `pkce`, `hmac`, `sha256`) ditambah kata Jawa/ciptaan proyek
    (`acak_bita`, `padha_ajeg`, `kunci_anyar`, `enkripsi`/
    `dekripsi` serapan yang sudah umum, `kahanan`, `tantangan`,
    `piranti`, `anyari`, `cabut`, `panemu`, `nyambung`, `kirim`,
    `waca`, `tutup`); tidak satu pun diklaim kata Jawa kuno.
    Definisi persisnya di `LAYANAN-KRIPTO-WEBSOCKET-OAUTH2.md` dan
    `ABI-BACKEND-ASLI.md`, bukan kamus ini.

15. Istilah v0.4.0 Tahap 2A. `ffi_*`, `penunjuk`, `tulisan_c`,
    `utuh32`/`utuh8`/`pecahan32`, `dadi_utuh32` dan kawan-kawannya,
    `njero "soname":` / `njero dinamis "soname":`, `simbol`,
    `sisa: variadic`: `ffi`/`variadic`/`dinamis` serapan teknis
    modern yang diakui (pengecualian sadar yang sama seperti
    `backend`/`fungsi`), `penunjuk`/`simbol` kata umum,
    `utuh`/`pecahan`/`tulisan`/`sisa` kata Jawa umum ditambah angka
    jembar bita, `dadi_`/`_dadi_`/`_saka_`/`_kosong`/`_ana` pola
    ciptaan proyek yang sudah ada; tidak satu pun diklaim kata Jawa
    kuno. `penunjuk` penunjuk C buram tanpa aritmetika, `tulisan_c`
    tulisan C yang disalin masuk. Definisi persisnya di
    `ABI-BACKEND-ASLI.md` dan catatan rilis versi itu, bukan kamus ini.
