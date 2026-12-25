# Catatan Jowo v0.33.0 — perbaikan keamanan Hansip/FFI

> **Arsip historis rilis ini.** Angka dan sebutan di
> dalamnya catatan masa itu, bukan petunjuk atau klaim
> untuk Jowo sekarang. Keadaan sekarang ada di README.md.

> **Status: rilis final.** Tahap A
> (keamanan/bootstrap/suite), tahap B/B2/B3 (benchmark,
> soak, grafik, catatan/contoh pada binari final; B3
> sesudah perbaikan pemblokir ngasilake yang ditemukan
> audit tahap C), dan tahap C ulang (skrip pasang/uji,
> paket, audit paket, audit ekstraksi bersih) sudah
> dikerjakan. Angka benchmark/soak di catatan ini
> adalah angka B3 pada binari final. Jangan mencampur
> berkas v0.33.0 dengan
> paket/skrip v0.32.0: binari, `pustaka/`, dan skrip
> wajib satu versi.

## Paket rilis v0.33.0

- `jowo-0.33.0-aarch64.deb` — ±7.102 KiB
- `jowo-0.33.0-amd64.deb` — ±7.382 KiB
- `jowo-windows-amd64-v0.33.0.tar.gz` — ±10.904 KiB
- `jowo-0.33.0-source.tar.gz` — ±5.365 KiB
- `ide-jowo-source-v0.33.0.tar.gz` — ±144 KiB
- `contoh-jowo-v0.33.0.tar.gz` — ±95 KiB
- `pasang-jowo-0.33.0.sh` — ±27 KiB
- `uji-jowo-0.33.0.sh` — ±122 KiB
- `jowo-0.33.0-SHA256SUMS.txt` — ±1 KiB

Ukuran di atas dibulatkan ke KiB (catatan ini ikut di
dalam paket, jadi ukuran bita persis bergeser beberapa
bita tiap paket ulang); hash SHA-256 persis 9 berkas
rilis ada di `jowo-0.33.0-SHA256SUMS.txt`.
Format keputusan pengguna: Linux `.deb` per arsitektur
(`jowo-0.33.0-aarch64.deb` untuk HP ARM64,
`jowo-0.33.0-amd64.deb` untuk x86_64), Windows/
source/source IDE/contoh `.tar.gz` sungguhan, skrip
pasang/uji, dan `jowo-0.33.0-SHA256SUMS.txt` (9 baris,
hash 9 berkas rilis). Tanpa hex editor, tanpa state
db/log/cache. Source memuat semua `src/*.rs` (termasuk
`src/ekspansi.rs`, `src/manifest.rs`,
`src/registry_builtin.rs`), `registry/builtin.tsv`,
27 berkas `kompiler/*.jowo` (termasuk
`registry_builtin.jowo`), dan suite
`uji/keamanan_hansip_ffi_033_e2e.py` +
`uji/registry_builtin_e2e.py`.

Di HP (Ubuntu/Debian ARM64), taruh
`jowo-0.33.0-aarch64.deb`, `pasang-jowo-0.33.0.sh`, dan
`uji-jowo-0.33.0.sh` dalam folder yang sama, lalu satu
baris:

```bash
bash pasang-jowo-0.33.0.sh && bash uji-jowo-0.33.0.sh
```

Skrip pasang memilih sendiri `.deb` arsitektur mesin;
skrip uji memuat regresi keamanan v0.33.0 (Hansip
menolak cekelan nyilih disimpan/di-spawn, `aman ffi_*`,
penunjuk polos; positif `bebaya:`; fiber parkir
250×32; Laras asal loopback dhafter 127.0.0.1 +
localhost harus 303). Paket/skrip v0.32.0 jangan
dipakai untuk v0.33.0 dan jangan dicampur.

Uji ulang bug asal persis di HP sesudah terpasang:
jalankan contoh Laras, buka
`http://127.0.0.1:8767/laras/dhaftar`, kirim formulir
daftar, lalu ulangi dari
`http://localhost:8767/laras/dhaftar`; keduanya harus
berhasil (303), bukan 403 "Asal panjaluk ora cocog
(sebab: asal)". Bila masih 403, kirim log 403-nya
(memuat Origin/Host ternormalisasi) untuk diagnosis.
Bukti paket tahap C adalah VM Linux x86_64, qemu
aarch64, dan Wine/PE; HP Redmi A5, PC
Windows, dan internet publik **belum terbukti** sampai
ada laporan nyata.

Rilis ini menindaklanjuti audit Hansip/FFI v0.32.0
(`LAPORAN-AUDIT-HANSIP-FFI-0.32.0.md`): bukti `aman` v0.32.0
belum sound dan ada use-after-free dari kode aman biasa.
**Laras tetap hanya framework**; runtime async dan perbaikan
umum milik inti Jowo. Tidak ada kata kunci yang diganti;
IDE internal tetap versinya sendiri.

## Perbaikan kritis/tinggi A-01..A-10

- **A-01 (kritis)** Cekelan yang meminjam (`&s`) tidak lagi
  bisa disimpan lewat parameter deklarasi ke wangun yang
  hidup lebih lama dari pemiliknya; lifetime tangkapan
  mengikuti tipe cekelan pada jalur simpan/balen/parameter.
- **A-02 (kritis)** Cekelan async yang meminjam ditolak saat
  di-spawn atau disimpan sebagai `tembe` bila tidak
  `'selawase`/dimiliki (termasuk `balapan`, `gabung_kabeh`,
  saluran, dan dhaptar).
- **A-03 (kritis)** Fabrikasi/konversi penunjuk
  (`penunjuk_saka_utuh`, `tulisan_c_saka_penunjuk`, dan
  keluarga penunjuk lain) diklasifikasikan Bebaya di
  registry kanonis: wajib di dalam `bebaya:`, ditolak polos
  dan di dalam `aman`.
- **A-04 (tinggi)** Keluarga `ffi_*` (buka/tutup pustaka,
  simbol, callback, dan kawan-kawannya) wajib `bebaya:`;
  `aman deklarasi` tidak lagi bisa membuka/menutup pustaka
  atau mendaftarkan callback tanpa gerbang.
- **A-05 (tinggi)** Bukti `aman` tidak lagi bisa dicuci
  lewat cekelan dalam dhaptar/perangan/balen/gandhengan,
  `tembe` parameter, maupun drop generik `Pungkasan`;
  taint mengikuti nilai fungsi/future/drop generik.
- **A-06 (tinggi)** Tandha `bebaya` melekat pada tipe nilai
  yang beredar: fungsi/cara `bebaya` tidak lagi bocor
  sebagai nilai, callback, atau lewat `dinamis<W>` tanpa
  `bebaya` di titik panggilan.
- **A-07 (tinggi)** Alignment panggilan C berargumen
  tumpukan sesudah panggilan FFI berbalik `pecahan`
  diperbaiki pada binari self-hosted (alignment dinamis
  juga untuk argumen tumpukan).
- **A-08 (tinggi)** Handle pustaka kini registry dengan
  tombstone: tutup ganda, simbol dari handle tertutup, dan
  handle palsu menghasilkan galat bersih/trap terkendali,
  bukan segfault atau `tulisan` UTF-8 rusak; `ffi_galat`
  memvalidasi UTF-8.
- **A-09 (tinggi)** Rekursi sinkron sangat dalam dan drop
  data bersarang sangat dalam berakhir trap terkendali,
  bukan segfault (decref/drop iteratif dan batas tumpukan
  per konteks/fiber/ulir di prolog, bukan penghitung
  kedalaman global; lihat §Benchmark).
- **A-10 (tinggi)** Cermin Hansip binari rilis dan oracle
  Rust disinkronkan dari registry yang sama, termasuk
  `tembe` nyilih lewat generik dan nama internal
  `__gab_*`/`__asli_*`; divergensi antar-binari menjadi
  kegagalan suite keamanan.

## Perbaikan bug Laras 403 asal (Origin)

Laporan HP pada Laras v0.31: membuka persis
`http://127.0.0.1:8767/laras/dhaftar` maupun
`http://localhost:8767/laras/dhaftar` lalu mengirim formulir
daftar memberi 403 "Asal panjaluk ora cocog (sebab: asal)".
Gerbang asal di `pustaka/laras/utama.jowo` diperbaiki:
parser Origin/Host ketat, alias loopback (`127.0.0.1`,
`localhost`, dan kawan-kawannya) dianggap setara bila port
efektif sama, garis miring akhir, titik FQDN, dan port
bawaan dinormalisasi; cross-site, `null`, `file`, dan port
beda tetap 403, token CSRF tetap wajib, dan log/pesan 403
menyebut Origin/Host ternormalisasi yang tersanitasi.
Regresi permanen di `uji/laras_e2e.py`: matriks 21 kasus
plus raw socket gaya Chrome Android GET lalu POST
`/laras/dhaftar` pada kedua alamat (303).

Batas bukti jujur: akar persis di HP belum terbukti.
Same-origin persis sudah lulus sebelum perbaikan di
VM/qemu; kandidat terkuatnya Origin bergaris miring akhir
dari browser HP. Perbaikan terverifikasi di VM dan qemu
aarch64 (kedua alamat 303), **belum terbukti di HP**.
Uji ulang persis di HP sesudah paket v0.33.0 terpasang:
jalankan contoh Laras, buka `http://127.0.0.1:8767/laras/dhaftar`,
kirim formulir daftar, lalu ulangi dari
`http://localhost:8767/laras/dhaftar`; keduanya harus
berhasil (303), bukan 403 asal. Bila masih 403, kirim log
403-nya (memuat Origin/Host ternormalisasi) untuk diagnosis.

## Registry builtin fail-closed

Satu registry kanonis (`registry/builtin.tsv`, digenerate ke
`kompiler/registry_builtin.jowo`) mengklasifikasikan builtin
Aman/Bebaya/Internal/Tepercaya. Nama yang belum
terklasifikasi tidak pernah dianggap Aman: ia ditolak atau
diperlakukan Bebaya (fail-closed), dan tes sinkronisasi
registry gagal bila ada nama yatim di cermin mana pun
(ekspansi, Hansip, type checker, backend asli, backend
Rust, kompiler Jowo).

## Perubahan semantik dan migrasi (mematahkan, disengaja)

Kode yang sebelumnya lolos tetapi tidak aman sekarang
ditolak Hansip (`Bosok! Kode mu bosok!` + Ndandani).
Migrasi yang wajib:

- Panggilan `ffi_*` dan builtin penunjuk/konversi penunjuk
  yang tadinya polos atau di dalam `aman` harus dipindah ke
  dalam blok `bebaya:` (atau deklarasi `bebaya`), atau
  dibungkus deklarasi tepercaya berlabel yang memang
  dinyatakan.
- Cekelan yang meminjam tidak boleh disimpan lebih lama
  dari pemiliknya, di-spawn, atau disimpan sebagai `tembe`
  yang hidup melewati pemilik; pakai snapshot/salinan
  dimiliki (`pindhah`) bila tugas harus hidup lebih lama.
- Nilai fungsi/cara `bebaya` yang disimpan atau diteruskan
  tetap menuntut `bebaya` di titik panggilan tidak langsung.

Jalur tepercaya yang memang dinyatakan — `aman njaba`
sebagai janji penulis dan `njero` lama untuk kompatibilitas
— tetap membatasi klaim keamanan program secara keseluruhan:
program yang memakainya adalah program tepercaya.

## Sisa temuan sedang/rendah (belum diperbaiki di v0.33.0)

Apa adanya dari audit, belum dikerjakan tahap ini:

- **B-01** Urutan `bebarengan aman deklarasi` dan
  `bebarengan bebaya` menghilangkan tandha diam-diam.
- **B-02** Denylist simbol FFI masih bolong untuk sebagian
  nama berbahaya (mis. `syscall`, `mmap64`, `dlvsym`,
  `pthread_create`, `kill`, `sqlite3_load_extension`);
  belum allowlist/kapabilitas.
- **B-03** Callback FFI hanya benar bila konteks argumen C
  ke-2; bentuk lain belum ditolak/didokumentasikan penuh.
- **B-04** Jalur `modul._privat` masih bisa dipanggil
  langsung; awalan `_` belum ditegakkan pada resolusi modul.
- **B-05** `bareng` reentry tidak deadlock, berbeda dari
  dokumen `Arc<Mutex>`.
- **B-06** Penetapan indeks/field dengan RHS yang mengubah
  wadah trap sesudah perubahan; aturan tempat belum seragam.
- **B-07** Iterasi `kanggo` atas dhaptar ber-`Pungkasan`
  memindahkan daftar, berbeda dari snapshot biasa.
- **B-08** Konservatisme `BisaSalin` menolak sebagian
  `bareng`/`kunci_waca` interior yang pemetaan Rust-nya
  Send/Sync.
- **C-01** Balik `kabeneran` FFI dibaca dari `eax` penuh,
  bukan byte rendah `_Bool`.
- **C-02** `dlopen` memakai `RTLD_GLOBAL`; Linux tanpa
  RUNPATH `$ORIGIN`; ELF non-PIE tanpa RELRO/BIND_NOW;
  PE tanpa CFG.
- **C-03** Variadic pecahan aarch64 ditolak self-hosted
  tetapi diterima oracle (divergensi berlabel).
- **C-04** Klasifikasi builtin penunjuk ringan pada kosong
  jinak belum granular per builtin.
- **C-05** Test unit Rust sedikit; cakupan template kasus
  korpus terus diperluas (regresi audit masuk suite
  keamanan v0.33.0).

## Benchmark B3 (harness/metode yang sama, binari final)

VM Linux x86_64 loopback, 4 worker, generator sama,
HTTP/1.1 keep-alive, 20 sambungan (tunggu
20/100/400/1.000), pemanasan 1 detik, ukur 3 detik,
3 putaran bergantian, median (bahasa median 5, glowing
1 putaran), aplikasi benchmark sama persis seperti
v0.32.0, server Jowo inti dan Laras dibangun ulang
dengan binari final v0.33.0 tahap B3, isi respons
identik byte-for-byte (verifikasi 66/66
persis). Semua pembanding (Laravel Rust, Laravel PHP,
Axum, C) diukur ulang di jalan yang sama ini.
**Bukan HP Redmi A5.** Grafik: `grafik-0.33.html`, data
mentah `hasil-0.33.json` di folder rilis.

Median rasio rps jalan B3 ini lawan jalan v0.32.0
skenario utama: Jowo inti ±1,09, Laras
±1,05, Laravel Rust ±1,02, Axum
±1,04, C ±1,12, Laravel PHP
±0,97 (dihitung dari kedua JSON hasil).
Tetap saja
generator ikut memakai CPU yang sama dan variasi
antarputaran nyata, jadi **rasio terhadap pembanding
di jalan yang sama yang sah** dan rasio ≥100% tidak
diklaim paritas baru.

Galat web: **0** di semua server/skenario/
putaran.

### Regresi pemblokir A-09: sudah diperbaiki

Benchmark tahap B menemukan penghitung sisa kedalaman
A-09 bersifat **global proses** (state bersama offset
40, dinaikkan di prolog dan diturunkan di Ret). Banyak
fiber parkir di `ngenteni` masing-masing memegang
kedalaman rantai panggilannya dan jumlahnya melewati
32768 tanpa rekursi dalam: glowing
`/api/statistik-bebarengan` 20 sambungan worker mati
berulang (galat 20, server berhenti), soak glowing
mati putaran 0, Laras tunggu-400 memberi 2 galat 500,
sedangkan berurutan 3.000 permintaan yang sama lulus.

Perbaikan (kedua cermin `kompiler/mesin.jowo` +
`src/asli_mesin.rs`, runtime `src/asli.rs`/
`kompiler/runtime.jowo`, scheduler
`pustaka/intine/asli.jowo`): penghitung global dihapus.
Prolog tiap deklarasi membandingkan penunjuk tumpukan
dengan batas bawah tumpukan konteks yang sedang
berjalan (register cadangan callee-saved rbx/x26,
cermin jembar 33; op 78 memasang keduanya, op 79 hanya
register) dan lompat ke satu stub trap bersama di
akhir kode bila melewati batas — tanpa baca-ubah-tulis
memori per panggilan dan tanpa pekerjaan di Ret.
Batas utama dari `ffi_kahanan` (Linux: `RLIMIT_STACK`
dibatasi 8 MiB dari puncak stack + margin 256 KiB;
Windows: SP awal − 6 MiB dari reserve PE 8 MiB), batas
fiber dasar mapping + halaman jaga 4 KiB + margin
64 KiB dipasang scheduler per ganti fiber (register
scheduler tetap batas lama sampai ganti tumpukan,
trampolin fiber memuat batasnya), dan trampolin
callback C memasang batas ulir asing bila masuk dari
ulir OS lain (Windows StackLimit TEB + 256 KiB,
Linux/aarch64 SP − 1 MiB konservatif) lalu memulihkan
batas lama. Batas konteks cekelan trap disimpan di
state+80 dan ditukar bersama handler per fiber/
scheduler, jadi trap batal/panik fiber tidak
memulihkan batas konteks asing. Pesan trap baru:
"panggilan deklarasi jero banget, ngliwati wates
tumpukan; rekursi utawa drop bersarang kudu
dikurangi". Pelaksanaan Jowo bersamaan di dua ulir
tetap tidak aman (arena/refcount satu ulir); yang
benar adalah masuk-keluar callback antar-ulir
berurutan.

Bukti perbaikan (VM, binari gen final di bawah):
reproduksi glowing statistik 20 sambungan 5 detik
29.010 permintaan galat 0 (5.791 rps, p99 62,2 ms,
server tetap hidup), soak glowing singkat 2 putaran ×
4 halaman × 3 detik 20 sambungan 153.534 permintaan
galat 0; regresi permanen async inti
`fiber-parkir-akeh-wates-per-fiber` (250 tugas × rantai
32 parkir, hasil 8000) dan `jero-fiber-trap-terkendali`
(rekursi 100k di fiber jadi Kliru, scheduler hidup)
lulus, rekursi sah 10k jalan dan 100k trap terkendali
di x86_64, qemu aarch64, dan Wine PE; callback dari
ulir pthread asing dengan rekursi 5.000 di dalam
callback lulus dua kali dan batas utama pulih
sesudahnya.

Harga fib sesudah perbaikan, program benchmark yang
sama (`fib(32)`) dikompile binari v0.32.0, binari baru,
dan binari v0.33.0 lama, bergantian 5 putaran di mesin
yang sama: median 32,8 ms (v0.32.0), **34,0 ms (baru,
+3,7%)**, 43,8 ms (lama, +33,5%); min 32,1/33,9/42,9
ms. Jadi harga +36% tahap B turun ke kisaran derau
beberapa persen, belum paritas persis. Binari program
bahasa 49.536 (v0.32.0) → **53.648 bita (baru, +8,3%)**
lawan 61.832 (+25%) sebelumnya; binari bahasa gen
final 12.730.496 bita (+2,4% dari v0.32.0
12.434.856, −3,5% dari v0.33.0 lama 13.197.416).
Benchmark + soak penuh sudah diulang pada tahap B3
dengan binari final hasil bootstrap ulang semua
target; angka tabel di bawah adalah angka B3 itu,
bukan angka tahap B/B2 sebelum perbaikan.

### Pemblokir ngasilake tahap C: sudah diperbaiki

Audit ekstraksi bersih tahap C menemukan contoh
`18-ngasilake.jowo` ditolak Hansip binari rilis
(self-hosted) padahal oracle dan v0.32.0 menerimanya:
gerbang registry A-10 di ekspansi Jowo menolak panggilan
helper `__jowo_coba_jupuk` hasil ekspansi generator
sendiri karena definisi helper baru ditambahkan sesudah
badan diproses, jadi namanya tampak internal tak
teresolusi. Perbaikannya menandai simpul panggilan
helper hasil ekspansi kompiler sendiri (penanda
`\x01jupuk`, dibuang sebelum pemeriksaan akhir);
pengguna tidak bisa memalsukannya karena bita itu di
luar literal tulisan ditolak lexer. Nama
`__jowo_coba_jupuk`/`__gab_*`/`__asli_*` yang ditulis
pengguna langsung — termasuk di modul yang juga memakai
generator dan lewat makro — tetap ditolak kedua binari.
Regresi permanennya masuk suite keamanan A-10
(generator, generator+coba, tiga penolakan nama
internal), dan benchmark+soak diulang penuh pada
tahap B3 sesudah perbaikan ini; angka di bawah angka
B3, bukan B2.

### Laras (framework) lawan Laravel, rps

| Skenario | Laras v0.33.0 | Laras v0.32.0 | Laravel Rust | Laravel PHP | % L.Rust |
|---|---:|---:|---:|---:|---:|
| Halo | 24.001 | 20.354 | 22.892 | 142 | **105%** |
| JSON | 22.430 | 21.275 | 23.246 | 157 | 96% |
| Template/kaca | 18.591 | 17.233 | 22.956 | 141 | 81% |
| Database | 14.720 | 15.512 | 13.853 | 150 | **106%** |
| CRUD | 3.536 | 3.376 | 3.327 | 117 | **106%** |
| Sesi | 4.870 | 5.142 | 2.106 | 146 | **231%** |
| Statis 4 KiB | 11.671 | 11.984 | 6.863 | 19.961 | **170%** |
| Tunggu 1.000 | 15.302 | 14.653 | 16.362 | 56 | 94% |

Tunggu di bawah 1.000 terikat waktu tunggu 50 ms itu
sendiri: 20 sambungan Laras 396 lawan Laravel Rust 384 (103%), inti 396 lawan Axum 387 (102%); 100 sambungan Laras 1.968 lawan Laravel Rust 1.918 (103%), inti 1.968 lawan Axum 1.906 (103%); 400 sambungan Laras 7.736 lawan Laravel Rust 7.536 (103%), inti 7.741 lawan Axum 7.523 (103%); angka >100% di sana bukan bukti lebih
cepat, hanya sama-sama mentok di batas tunggu.
Terhadap Laravel PHP skenario dinamis tetap puluhan
kali (statis nginx PHP 19.961 rps menang dari Laras).

### Jowo inti (tanpa Laras) lawan Axum/C, rps

| Skenario | Jowo inti v0.33.0 | v0.32.0 | Axum | C | % Axum |
|---|---:|---:|---:|---:|---:|
| Halo | 24.296 | 22.178 | 27.772 | 31.331 | 87% |
| JSON | 21.917 | 24.126 | 26.213 | 37.931 | 84% |
| Template/kaca | 18.417 | 18.871 | 25.166 | 28.067 | 73% |
| Database | 19.992 | 18.106 | 23.266 | 26.976 | 86% |
| CRUD | 6.039 | 4.195 | 601 | 14.584 | **1005%** |
| Sesi | 5.974 | 4.057 | 3.214 | 15.173 | **186%** |
| Statis 4 KiB | 19.294 | 17.739 | 25.310 | 29.408 | 76% |
| Tunggu 1.000 | 15.744 | 15.682 | 17.561 | 18.841 | 90% |

CRUD inti jauh di atas Axum pada harness ini (Axum
CRUD hanya 601 rps — anomali pembanding itu
sendiri, jangan dibaca sebagai inti berkali-kali Rust).

Bahasa median ms (lebih kecil lebih cepat): fib 27,8 lawan Rust 11,3; dhaptar 183,2 lawan Rust 39,0; peta 572,6 lawan Rust 419,2; alokasi 42,0 lawan Rust 6,9; ceksum 194,5 lawan Rust 174,1; tulisan 2,6 lawan Rust 2,2; modulo2 325,2 lawan Rust 298,3.
Kompile kecil 109 ms lawan rustc
761 ms, binari 53.648 bita lawan
4.523.672. Alokasi 42,0 ms masih
±6,1× Rust (v0.32.0 ±6,2×), fib
±2,5× Rust (v0.32.0 ±2,2×),
dhaptar dan peta juga masih di atas Rust.

### Contoh glowing (produksi, 4 worker, 20 keep-alive)

Beranda **15.078 rps** (galat 0), `/api/halo`
21.310 (galat 0), statistik async
11.037 (galat 0); statistik
yang pada tahap B membunuh worker kini bersih pada
binari final B3. Angka mutlak antarjalan berbeda beban VM.

**Belum secepat Rust secara umum.** Yang terbukti
setara/melewati hanya skenario yang angkanya memang
≥100% di tabel jalan ini, dengan peringatan beban
mesin di atas; rasio ≥100% tidak diklaim paritas.

## Pengujian (hasil nyata B3, VM Linux x86_64)

- Bootstrap final B3: gen1 dari binari v0.32.0
  mengompile kompiler sekarang (sha256
  `1624e06611832ef55a086386a821f73ecdedc1c827c064fd61f1f4043c4d4a67`,
  12.529.784 bita), gen2 = gen3 = gen4 byte-identik
  sha256
  `9500230adfb3a847228cb1a41570ad478c1c2a801e7242dea8bbb4c856b87030`,
  ukuran 12.734.600 bita, `--version` 0.33.0. Dari gen
  final dibangun ulang utama/ngarep/editor 3 target
  (Linux x86_64, aarch64, Windows amd64) dan oracle
  cargo 3 target, semua rc=0 dengan pipefail;
  `pustaka/`+`aset/` segar dari source sekarang.
- Keamanan Hansip/FFI: 63 kasus x 3 binari (rilis,
  oracle, ngarep) = 187 lulus, 0 gagal, 2 dilewati
  subset oracle berlabel, divergensi antar-binari 0;
  A-01..A-10 semua 0 gagal di ketiga binari, termasuk
  5 regresi baru pemblokir ngasilake (generator dan
  generator+coba jalan persis; `__jowo_coba_jupuk`
  tulisan pengguna langsung, sesudah generator, dan
  lewat makro ditolak).
- Registry builtin fail-closed: 48/48 pada binari
  rilis dan oracle.
- Suite regresi binari final: 25 dari 27 suite hijau
  (inti/laras/db cepat 031+032, pid_cabang_032,
  cithakan_bertipe_030 42/42, laras 152/152 termasuk
  regresi asal 403, laras_async 44/44, laras_cli
  135/135, situs_skrip 113/113, pool_skrip 42/42,
  async_inti 14/14 termasuk regresi fiber parkir
  250×32 dan rekursi dalam fiber jadi Kliru, bersama
  57/57, layanan, layanan_async 24/24, backend_asli
  49/49, optimasi_mesin 20/20, ownership 54/54,
  drop_interior 71/71, lifetime_mir 90/90,
  closure_async_send_sync 75/75, ffi 24/24, hansip
  69/69). PostgreSQL bersama/layanan_async jalan
  penuh pada jalan B3 ini (57/57 dan 24/24).
  typeck 93/94: kasus positif_deklarasi_silihan
  kehabisan arena backend asli; kegagalan yang sama
  terbukti pada binari final v0.32.0, jadi bukan
  regresi v0.33.0, tetapi tetap dicatat apa adanya
  dan belum diperbaiki. backend_pe: 35 lulus lalu
  pe-gui-subsystem-resource gagal (direktori resource
  kosong; sama pada v0.32.0), kemudian berhenti pada
  timeout Wine GUI 60 detik, jadi suite ini belum
  hijau penuh.
- Diferensial rustc mode penuh: 5.200 kasus BUG=0
  (SEPAKAT 4.730, lebih ketat disengaja 317, lebih
  longgar disengaja 153).
- Contoh glowing dan Ruang Jowo dari source: priksa,
  bangun, migrasi, seed, login (glowing admin; Ruang
  10/10 akun), halaman Unduh dan unduhan dummy
  `.sh` 200 serta `.tar.gz`/`.deb` 303 ke berkas ajeg
  lalu 200/200 lulus.
- qemu aarch64 binari final: `--version` 0.33.0
  (utama dan oracle), kompile + jalan halo dan contoh
  18-ngasilake hasil persis, gerbang bebaya
  `penunjuk_saka_utuh` polos dan `__jowo_coba_jupuk`
  langsung ditolak Hansip.
- Wine/PE binari final: `--version` 0.33.0 (utama dan
  oracle), kompile halo dan contoh 18-ngasilake menjadi
  PE dan jalan di Wine hasil persis, `__jowo_coba_jupuk`
  langsung ditolak.
- Benchmark B3: web inti+Laras+bahasa+glowing metode
  sama v0.32.0, verifikasi isi 66/66 persis, galat
  web 0, glowing beranda 15.078 rps, `/api/halo`
  21.310, statistik async 11.037,
  semuanya galat 0. Grafik `grafik-0.33.html`, data
  `hasil-0.33.json`.
- Soak B3 penuh (salinan bersih priksa/migrasi/seed/
  bangun/login, produksi 4 worker, 20 sambungan,
  6 putaran × 4 halaman × 5 detik): glowing
  **lulus** — 1.548.466 permintaan, 0 galat,
  125 detik, RSS 50,1 → 66,4 MiB
  (5 proses; halaman `/`, `/karyawan`, `/api/halo`,
  `/api/statistik-bebarengan`). Ruang Jowo **lulus**:
  777.152 permintaan, 0 galat,
  125 detik, RSS 120,3 → 121,8 MiB,
  login 10/10 akun (dashboard 200), `/unduh`
  200, unduh dummy `.sh` 200 dan
  `.tar.gz`/`.deb` 303/303 ke berkas ajeg lalu
  200/200.
- Contoh glowing + Ruang Jowo diperbarui ke angka
  benchmark B3 dan daftar unduh v0.33.0 format
  `.deb`/`.tar.gz` dari JSON yang sama (assert angka
  cocok, tanpa sandi demo di etalase). Etalase Ruang
  Jowo (artifact) belum diperbarui.

## Batas bukti

Bukti tahap A+B+B2+B3 adalah VM Linux x86_64 (suite,
bootstrap, benchmark, soak), qemu aarch64, dan
Wine/PE. Angka benchmark/soak bukan angka HP dan
beban mesin jalan B3 dihitung dari JSON hasil
tetapi tetap VM bersama (lihat §Benchmark). **Belum terbukti** di HP Redmi A5,
PC Windows, maupun internet publik sampai ada
laporan nyata. Perbaikan A-01..A-10 tidak berarti Jowo
aman mutlak atau sudah diaudit independen; sisa B-01..C-05
di atas dan jalur tepercaya `aman njaba`/`njero` tetap
membatasi klaim.
