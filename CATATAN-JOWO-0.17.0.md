# Catatan Jowo v0.17.0 — Hansip lifetime/MIR, closure/async, drop/interior, dead stripping

Jowo v0.17.0 adalah rilis sesudah v0.16.0 optimasi menyeluruh.
Urutan tahapnya dipilih pengguna: lifetime bernama, analisis
aliran MIR, closure/async, drop/variansi, Send/Sync dan mutasi
interior, lalu korpus diferensial besar melawan rustc; ditambah
pembuangan runtime yang tidak terjangkau (dead stripping) dan
optimasi Hansip/kompiler/backend/runtime. Rencana dan sisa
tahapnya ada di
[RENCANA-HANSIP-0.17.0.md](RENCANA-HANSIP-0.17.0.md), angka
pengukurannya di
[PROFIL-HANSIP-OPTIMASI-0.17.0.md](PROFIL-HANSIP-OPTIMASI-0.17.0.md).
Catatan dan profil v0.16.0 tetap dipertahankan apa adanya:
[CATATAN-JOWO-0.16.0.md](CATATAN-JOWO-0.16.0.md) dan
[PROFIL-OPTIMASI-0.16.0.md](PROFIL-OPTIMASI-0.16.0.md).

Program lama tetap jalan: pola pinjaman lama memakai elision
lifetime yang aman seperti sebelumnya, dan cekelan lama tetap
snapshot salinan. Yang baru adalah kemampuan menulis hubungan
pinjaman secara eksplisit dan pemeriksaan yang lebih dalam,
bukan kewajiban menulis ulang kode lama.

Paket pengguna tetap pola v0.15.1/v0.16.0 **tanpa hex editor**:
cukup IDE Jowo berikon desktop dan `jowo` sebagai inti, plus
pendamping `jowo-ngarep` (kompatibilitas `priksa`/`kompile`) dan
`jowo-rust` (mode kompatibilitas `--backend=rust`, tetap butuh
rustc) yang dijelaskan terus terang dan bukan permukaan utama.
`.deb` dan source terpisah menjadi dua berkas tersendiri, zip
memuat versi pada namanya, dan tiap skrip
`pasang-jowo-<versi>.sh`/`uji-jowo-<versi>.sh` hanya untuk paket
versinya sendiri. Binari dan folder `pustaka/` wajib satu versi
dan tetap bersama; paket/skrip v0.16.0 jangan dipakai untuk
v0.17.0.

## Yang baru

### 1. Lifetime bernama

Lifetime ditulis gaya `'a` dalam daftar umum sebelum parameter
jinising, untuk deklarasi, `wangun`/`pamilih` berisi pinjaman,
cara `&'a awake`/`&'a owah awake`, generik dan batas `watak`,
jinising cekelan, `dinamis<'a, Ringkes>`, dan
`tembe<'a, T>`:

```jowo
deklarasi pilih<'a>(a: &'a tulisan, b: &'a tulisan) -> &'a tulisan:
    mbalekake a

wangun Panyekel<'a>:
    isi: &'a tulisan
```

Elision lama tetap berlaku untuk pola lama (satu parameter
pinjaman dan cara `awake`), jadi kode tanpa lifetime tidak
berubah. Ada juga hubungan outlives `'b: 'a`, variansi
(`&` kovarian, isi `&owah` invarian), `'selawase` untuk
pinjaman selamanya, `'_` pada turbofish, dan pinjaman bersarang
bernama. Yang ditolak jelas: pinjaman lokal yang lolos keluar,
dua sumber `&owah`, lifetime tidak didefinisikan/ditulis dua
kali/tidak dipakai, pinjaman bersarang anonim, dan deklarasi
FFI `njero` yang memakai lifetime.

### 2. Analisis aliran MIR/CFG

Hansip kini menganalisis aliran program (MIR/CFG): liveness per
ekspresi dan temporer, daerah pinjaman (loan regions),
cabang/loop/return/trap, pinjaman bersyarat, reborrow dan
two-phase, keadaan partial move/init/drop, dan
place/provenance. Contoh yang sekarang diterima karena
pinjamannya terbukti selesai di dalam pernyataan yang sama:

```jowo
iki x = 1
iki m = &owah x
x = *m + 1
nulis x
```

Bentuk yang sama ditolak bila `m` masih dipakai sesudahnya.
Partial move perangan tetap sah seperti sebelumnya.

### 3. Closure: kelas Fn/FnMut/FnOnce dan tangkapan eksplisit

Jinising cekelan kini punya kelas: `deklarasi(...) -> ...`
(Fn, snapshot lama), `deklarasi_owah(...) -> ...` (FnMut), dan
`deklarasi_siji(...) -> ...` (FnOnce). Koersi hanya naik
Fn -> FnMut -> FnOnce; salinan FnMut/FnOnce ditolak.

Tangkapan eksplisit ditulis `nyekel(...)`: salinan,
`&panggon`, `&owah panggon` (terpisah per perangan), dan
`pindhah panggon`. Variabel bebas yang tidak disebut ditolak,
dan cekelan yang meminjam tidak boleh lolos dari lingkupnya
(nilai kembali, dhaptar, perangan wangun):

```jowo
iki etung = 0
iki f = deklarasi nyekel(pindhah etung) () -> utuh:
    etung = etung + 1
    mbalekake etung
nulis f()
nulis f()
```

Keadaan FnMut bertahan antar panggilan di backend asli dan
backend rust; FnOnce hanya boleh dipanggil sekali (panggilan
kedua ditolak Hansip); snapshot Fn lama mutasinya tetap tidak
bertahan, seperti sebelumnya. Callback FFI dengan tangkapan
yang dimiliki sendiri jalan di backend asli; tangkapan `&`
untuk callback FFI ditolak.

### 4. Async dengan lifetime, `BisaBareng`, ulir lingkup

`bebarengan deklarasi jeneng<'a>(x: &'a tulisan)` menghasilkan
`tembe<'a, T>`; pinjaman boleh melewati `ngenteni`, tetapi
`tembe` yang meminjam tidak boleh diberikan ke
`wiwit_gaweyan`, dan parameter pinjaman anonim pada deklarasi
bebarengan ditolak. Cekelan async `nyekel(&x)` jalan.

Di samping `BisaKirim` (Send) kini ada `BisaBareng` (Sync):
skalar, tulisan, `bareng`, dan `&x` positif; cekelan, `tembe`,
dan `dinamis` negatif. `lakokake_ulir_lingkup` adalah ulir
berlingkup (scoped thread): `nyekel(&x)` membaca,
`nyekel(&owah x)` mengubah, hasilnya `asil<T, tulisan>`, dan
konflik perangan yang sama ditolak. `wiwit_ulir` dengan
`nyekel(pindhah ...)` jalan; `nyekel(&...)` untuk ulir bebas
ditolak.

### 5. Drop deterministik: watak `Pungkasan`

Watak bawaan `Pungkasan` dengan
`deklarasi pungkasan(&owah awake)` hanya untuk
`wangun`/`pamilih` pengguna. `pungkasi(x)` memindahkan nilai
dan menjalankan hook-nya saat itu juga. Urutannya
deterministik: hook dulu, lalu perangan/muatan berlawanan arah
deklarasi; lokal berlawanan arah deklarasi/lingkup; temporer
sesudah pernyataan; berlaku juga pada return, `?`, cabang,
puteran, dan partial move:

```jowo
wangun Berkas:
    jeneng: tulisan

nglakoni Pungkasan kanggo Berkas:
    deklarasi pungkasan(&owah awake):
        nulis "tutup", awake.jeneng

iki a = Berkas { jeneng: "siji" }
iki b = Berkas { jeneng: "loro" }
pungkasi(b)
nulis "wis pungkasi b"
```

Jinising yang mengandung `Pungkasan` atau interior tidak
`BisaSalin`: `salinan()`, tangkapan snapshot, membaca
perangan/indeks yang menyalin, dan memindahkan perangan keluar
dari jinising ber-`Pungkasan` ditolak jelas, tidak pernah
clone diam-diam.

### 6. Mutasi interior aman

- `kothak<T>` (padanan Cell) hanya untuk skalar Copy:
  `gawe_kothak`, `waca_kothak`, `pasang_kothak`,
  `ganti_kothak`, `jupuk_kothak`.
- `owah_njero<T>` (padanan RefCell) lewat `gawe_owah_njero`,
  `karo_owah_njero`, dan `karo_waca_owah_njero`.
- `kunci_waca<T>` (padanan RwLock) lewat `gawe_kunci_waca`,
  `karo_waca_kunci`, dan `karo_owah_kunci`.
- `tandha_atom` (padanan AtomicBool) lewat
  `gawe_tandha_atom`, `waca_tandha_atom`, `ganti_tandha_atom`,
  dan CAS `ganti_yen_tandha_atom`; CAS `ganti_yen_atom` untuk
  `atom_utuh` juga ada. CAS berjalan SeqCst di backend rust.

Tidak ada guard berlifetime atau UnsafeCell yang diekspos ke
pengguna. Masuk lagi (reentry) ke `owah_njero`/`kunci_waca`
yang sedang dipinjam adalah panik/trap jelas berbahasa Jawa.
`kothak`/`owah_njero` tidak `BisaBareng` dan `BisaKirim` bila
isinya; `kunci_waca` keduanya bila isinya; `tandha_atom`
keduanya.

Di backend asli `kothak`/`owah_njero` jalan, dan
`kunci_waca`/`tandha_atom`/atom jalan satu ulir dengan
semantik API yang sama — itu bukan klaim antar-ulir.

### 7. Dead stripping dan optimasi runtime/kompiler

Backend asli kini membuang yang tidak terjangkau secara
konservatif: cabang konstan mati (`yen salah`, `nalika salah`,
`salah lan X`, `bener utawa X`, pernyataan sesudah
`mbalekake`) tidak diturunkan sama sekali — tidak membuat
tugas, rodata, simbol FFI, needed, atau tanda gui. Semantiknya
diputuskan dengan jelas: galat backend di cabang mati tidak
lagi menjadi galat kompile, tetapi Hansip tetap memvalidasi
sintaks/nama/jinising/memori di cabang mati sebelum backend.
Akar tak langsung (callback, FFI, trait/generik, trap,
inisialisasi/penutup, async/ulir, sinyal, platform,
rodata/data, fungsi sebagai nilai) selalu dipertahankan.

Ditambah dalan cepat runtime: `cithak`/`dadi_tulisan` skalar
dan tulisan langsung (termasuk `-9223372036854775808`),
pembebas khusus jinising yang dikenal, inline daun (godhong),
append tulisan `s = s + rhs` menempel di tempat bila unik
dengan kapasitas geometris (alias dan snapshot cekelan tidak
berubah, cache literal tidak termutasi, RHS yang membaca `s`
melihat nilai lama), dan devirtualisasi cekelan yang dikenal
(cekelan yang ditugaskan ulang tidak didevirtualisasi).
Regresi cache literal tulisan lama — menghapus kunci literal
lalu memakai literal yang sama lagi tidak boleh memberi
penunjuk basi — ditambah sebagai uji permanen. Trap tetap
keluar 101 dan kompile dua kali byte-identik.

### 8. Korpus diferensial melawan rustc

`uji/diferensial_rustc_e2e.py` membangun setiap kasus sekali
sebagai AST kecil lalu mengemisi pasangan program `.jowo` dan
modul `.rs` yang setara dari konstruksi yang sama. Label
terima/tolak berasal dari konstruksi/mutasi tunggal
template-nya, bukan dari menjalankan oracle. Setiap kasus
diklasifikasikan wajib: SEPAKAT,
JOWO-LEBIH-KETAT-DISENGAJA, JOWO-LEBIH-LONGGAR-DISENGAJA,
DI-LUAR-SUBSET, atau BUG; suite gagal bila BUG > 0, supaya
fitur yang mendarat memaksa labelnya diklasifikasi ulang, bukan
diam-diam dianggap lulus setara. Mode cepat bawaan sekitar 600
kasus; mode penuh 5.000+ kasus dengan `--penuh`.

## Angka VM (baseline v0.16.0 melawan hasil spesialis)

Angka berikut dari VM Linux x86_64 bersama; baseline v0.16.0
dan hasil spesialis v0.17.0 sesi pengukuran berbeda, jadi yang
sah dibaca adalah arah dan orde perubahannya, bukan angka
mutlak, dan bukan angka HP/PC Windows. Koordinator akan
memperbarui angka final bila berubah sesudah pengukuran ulang.

| Ukuran | v0.16.0 | v0.17.0 | Catatan |
|---|---:|---:|---|
| Ukuran halo x86_64 | 74.144 bita | 12.560 bita | dead stripping + dalan cepat |
| Ukuran editor x86_64 | 798.440 bita | 704.232 bita | |
| Kompile halo | 103,8 ms | 25,2 ms | median |
| Runtime tulisan | 949,9 ms | 70,0 ms | append di tempat |
| Runtime peta | 285,5 ms | 155,5 ms | |
| Runtime alokasi | 439,1 ms | 119,5 ms | |
| Runtime cekelan | 213,9 ms | 139,1 ms | devirtualisasi |
| Runtime fib murni | 87,3 ms | 76,1 ms | Rust tangan sesi pembanding 28,1 ms |
| Runtime loop umum | — | datar | tidak membaik berarti |

Jujur soal Rust: rilis ini **belum setara Rust secara
mutlak**. Fib masih sekitar 2,7x Rust tangan pada sesi
pembanding, dan peta/alokasi/cekelan/tulisan masih di belakang
backend rust/Rust tangan baseline walaupun jauh membaik.
Korpus diferensial adalah korpus subset terstruktur, bukan
bukti kesetaraan mutlak; Hansip hanya diperiksa terima/tolaknya
di sana, dan kelas DI-LUAR-SUBSET menandai persis bagian yang
belum dibandingkan.

## Batas yang disengaja dan sisa celah

- **Async, ulir, dan `dinamis` ditolak jelas di backend asli**
  (tanpa binari setengah jadi dan tanpa diam-diam pindah ke
  backend rust); jalur itu lewat `--backend=rust` yang butuh
  rustc. Deklarasi/holder/cara dengan lifetime bernama jalan
  di backend asli (lifetime bukan parameter runtime); contoh
  umum_watak tetap backend rust karena `dinamis` dan inferensi
  cara generik tipe biasa.
  Drop, interior `kothak`/`owah_njero`, dan FnMut/FnOnce
  jalan di kedua backend pada kasus suite-nya.
- **`tembe` (future) tidak `BisaKirim`** (tidak Send):
  future yang meminjam tidak boleh `wiwit_gaweyan`, dan
  executor tetap satu ulir kooperatif.
- **Cekelan tersimpan yang berpinjaman ditolak**: cekelan
  `nyekel(&...)`/`nyekel(&owah ...)` tidak boleh lolos dari
  lingkupnya ke nilai kembali, dhaptar, atau perangan wangun.
- **Drop pada trap backend asli tidak menjalankan
  `Pungkasan`** (seperti abort, keluar 101); panik backend rust
  yang unwinding menjalankannya. Perbedaan ini dicatat dan
  diuji apa adanya, tidak disembunyikan.
- **Siklus refcount tidak dijanjikan dipungkasi dan
  `ringkih<T>` (weak) belum ada.** Nilai yang berputar bisa
  tetap bocor; peringatan bocor Hansip tetap dibatasi pola
  wadah tumbuh dalam `nalika bener` tanpa batas keluar.
- **Hapus massal `peta` masih O(n²)** pada pola menghapus
  banyak kunci; memasukkan/mencari kunci sudah indeks hash
  sejak v0.16.0 dan urutan/layout tetap urut masuk.
- Belum ada HRTB umum di luar pengikat jinising cekelan,
  GAT, blanket impl, specialization, const generics, iterator
  malas, makro, dan `unsafe` bebas pengguna.

## Suite uji baru

Lima suite permanen terdaftar di `uji/kabeh.py`:

- `uji/lifetime_mir_e2e.py` — lifetime bernama, elision,
  outlives/variansi, holder wangun/pamilih, dinamis/tembe
  berlifetime, MIR intra-pernyataan, partial move, rapikake
  menjaga lifetime. Oracle binari utama, binari Jowo asli
  sebagai `JOWO_NGAREP` untuk `priksa` yang sama.
- `uji/closure_async_send_sync_e2e.py` — kelas
  Fn/FnMut/FnOnce, tangkapan `nyekel(...)`, async lifetime,
  `BisaBareng`, ulir lingkup, callback FFI bertangkapan milik
  sendiri, backend asli menolak async dengan jelas.
- `uji/drop_interior_e2e.py` — `Pungkasan`/urutan drop,
  penolakan salinan, interior
  kothak/owah_njero/kunci_waca/tandha_atom/CAS, reentry
  panik/trap, trap asli melawan panik rust.
- `uji/optimasi_runtime_017_e2e.py` — dead stripping cabang
  mati, ukuran halo, dalan cepat cithak/dadi_tulisan, append
  tulisan, peta, cache literal, trap 101, determinisme,
  target aarch64/Windows. Diarahkan ke binari Jowo backend
  asli yang dibangun `kabeh.py`, bukan oracle bawaan.
- `uji/diferensial_rustc_e2e.py` — korpus diferensial Hansip
  Jowo melawan rustc, mode cepat bawaan di `kabeh.py`
  (binari Jowo asli sebagai yang diuji, oracle Rust sebagai
  pembanding lewat `JOWO_ORACLE`); `--penuh` untuk 5.000+
  kasus.

Ekspektasi versi aktif di suite lama (hansip, modul_ringkas,
tahap4a/4b/4c/4d, tahap5) dinaikkan ke 0.17.0; komentar
riwayat v0.16.0 tidak diubah.

## Batas bukti

Bukti v0.17.0 baru di VM Linux x86_64, termasuk qemu-aarch64
dan Wine untuk target lain. HP ARM64 dan PC Windows
untuk v0.17.0 **belum terbukti**; yang sudah terbukti di HP
adalah editor v0.15.1 jalan lancar di Ubuntu HP pengguna, dan
itu bukan bukti v0.17.0. Skrip `pasang-jowo-0.17.0.sh` dan
`uji-jowo-0.17.0.sh` hanya untuk paket v0.17.0; zip uji
Uji di perangkat pengguna membuktikan versi itu di Windows sesudah
dijalankan di sana, bukan sebelumnya.

## Pengukuran final koordinator (20 Desember 2026, VM x86_64)

Sesi final yang sama, loadavg awal sekitar 1,06/1,72/1,53 dan
akhir 1,23/1,63/1,50, CPU AMD EPYC 9D25, rustc 1.100.1.
Baseline v0.16.0 adalah sesi bersih sebelumnya, jadi
perbandingan v0.16.0 tetap lintas sesi; oracle Rust dan Rust
tangan di bawah diukur pada sesi final yang sama.

| Ukuran | v0.16.0 baseline | v0.17.0 final | Pembanding sesi final |
|---|---:|---:|---:|
| Hansip halo | 2,3 ms | 2,4 ms | oracle 2,2 ms |
| Hansip editor | 192,5 ms | 167,2 ms | oracle 35,7 ms (4,7x) |
| Kompile halo | 103,8 ms | 39,9 ms | oracle backend asli 43,0 ms |
| Kompile editor | 1.132,2 ms | 1.209,3 ms | oracle 739,2 ms (1,6x) |
| Kompile kompiler sendiri | — | 26,2 dtk | bootstrap gen2=gen3 identik |
| Runtime fib murni | 87,3 ms | 86,9 ms (min 77,1) | Rust tangan 28,6 ms |
| Runtime loop umum | 412,5 ms | 422,0 ms | Rust tangan 406,4 ms |
| Runtime cekelan | 213,9 ms | 140,3 ms | Rust tangan 26,6 ms |
| Runtime tulisan | 949,9 ms | 71,3 ms | Rust tangan 12,3 ms |
| Runtime dhaptar | 76,4 ms | 77,2 ms | Rust tangan 13,5 ms |
| Runtime peta 200 ribu | 285,5 ms | 174,2 ms | Rust tangan 22,3 ms |
| Runtime alokasi | 439,1 ms | 132,5 ms | Rust tangan 23,3 ms |
| Halo x86_64/aarch64/Windows | 74.144/131.488/110.592 B | 12.560/16.656/56.832 B | dead stripping |
| Editor x86_64/aarch64/Windows | 798.440/1.351.400/1.126.912 B | 704.240/1.199.856/963.072 B | turun semua target |
| Kompiler jowo x86_64/aarch64/Windows | 7.421.016/13.864.024/7.764.992 B | 7.959.872/14.603.584/8.294.400 B | naik karena fitur Hansip baru |

Checksum stdout backend asli, backend rust, dan Rust tangan
sama untuk semua program runtime benchmark. Korpus
diferensial final: mode cepat 600 kasus BUG=0 (SEPAKAT 542,
lebih ketat disengaja 40, lebih longgar disengaja 18,
DI-LUAR-SUBSET 0); mode penuh 5.200 kasus BUG=0 (SEPAKAT
4.684, lebih ketat 363, lebih longgar 153, DI-LUAR-SUBSET 0).
Itu bukti subset terstruktur, bukan kesetaraan mutlak.
