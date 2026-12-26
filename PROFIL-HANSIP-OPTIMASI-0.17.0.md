# Profil Hansip dan Optimasi Jowo v0.17.0

> **Arsip historis.** Dokumen kerja masa itu; isinya
> catatan perencanaan/pengukuran pada versinya, bukan
> petunjuk untuk Jowo sekarang. Keadaan sekarang ada di
> README.md dan dokumentasi/.

Dokumen ini mencatat baseline v0.16.0, penyebab lambat/besar
yang diserang di v0.17.0 (Hansip lifetime/MIR, closure/async,
drop/interior, dead stripping, dan optimasi runtime/kompiler),
dan angkanya. Profil v0.16.0 ada di
[PROFIL-OPTIMASI-0.16.0.md](PROFIL-OPTIMASI-0.16.0.md);
ringkasan rilisnya di
catatan rilis versi itu, rencananya di
[RENCANA-HANSIP-0.17.0.md](RENCANA-HANSIP-0.17.0.md).

**Peringatan angka:** baseline diukur di VM Linux x86_64
bersama (median dari ulangan, satu pemanasan kecuali
cache-miss), dan hasil v0.17.0 adalah angka spesialis dari
sesi pengukuran sesudahnya di VM yang sama jenisnya. Sesi
berbeda dan beban VM berubah, jadi angka absolutnya tidak
boleh dikutip sebagai kecepatan Jowo di mesin sepi, apalagi di
HP/PC Windows. Yang sah dibaca: arah dan orde perubahan,
ukuran binari (tidak tergantung beban), dan jarak yang masih
tersisa ke Rust. Koordinator akan memperbarui angka final
bila berubah sesudah pengukuran ulang paket persis.

## Baseline v0.16.0 (VM x86_64)

| Ukuran | v0.16.0 baseline (median) | Pembanding baseline |
|---|---:|---:|
| Hansip halo | 2,3 ms | oracle Rust 1,9 ms |
| Hansip editor | 192,5 ms | oracle Rust 28,5 ms |
| Kompile halo | 103,8 ms | oracle Rust backend asli 44,6 ms |
| Kompile editor | 1.132,2 ms | oracle Rust backend asli 717,9 ms |
| Runtime fib murni, backend asli | 87,3 ms | backend rust 47,6 ms; Rust tangan `-O` 28,7 ms |
| Runtime loop umum, backend asli | 412,5 ms | backend rust 388,4 ms; Rust tangan 407,9 ms |
| Runtime cekelan, backend asli | 213,9 ms | backend rust 28,8 ms; Rust tangan 26,0 ms |
| Runtime tulisan, backend asli | 949,9 ms | backend rust 88,3 ms; Rust tangan 12,2 ms |
| Runtime dhaptar, backend asli | 76,4 ms | backend rust 13,6 ms; Rust tangan 14,1 ms |
| Runtime peta, backend asli | 285,5 ms | backend rust 19,5 ms; Rust tangan 20,7 ms |
| Runtime alokasi, backend asli | 439,1 ms | backend rust 40,9 ms; Rust tangan 22,0 ms |
| Ukuran halo x86_64 | 74.144 bita | |
| Ukuran editor x86_64 | 798.440 bita | |

Stdout semua program runtime baseline sama antar backend
asli, backend rust, dan Rust tangan (checksum antar-backend
sama), jadi perbandingan waktunya untuk pekerjaan yang sama.

Temuan baseline yang paling jelas:

1. **Binari kecil tetap menarik runtime besar.** Halo
   74.144 bita untuk program cetak sederhana: runtime generik
   (tampil/dadi_tulisan generik dan kawan-kawannya) ikut
   terbawa walau tidak terjangkau dari programnya.
2. **Tulisan append menyalin berulang.** Pola `s = s + rhs`
   membayar salinan seluruh tulisan tiap putaran: 949,9 ms
   melawan 12,2 ms Rust tangan.
3. **Cekelan, peta, alokasi, dhaptar jauh di belakang.**
   Panggilan cekelan generik, operasi peta, dan alokasi
   backend asli masing-masing sekitar 8x, 14x, dan 20x Rust
   tangan baseline, walau indeks hash peta v0.16.0 sudah
   membuang kuadratik masuk/cari.
4. **Kompile halo masih 2,3x oracle** (103,8 melawan 44,6 ms)
   dan Hansip editor 6,8x oracle (192,5 melawan 28,5 ms)
   sesudah parse malas v0.16.0.
5. **Fib dan loop umum relatif dekat.** Fib 87,3 melawan
   28,7 ms Rust tangan; loop umum 412,5 melawan 407,9 ms —
   pola loop umum sudah sebanding, jadi bukan sasaran
   terbesar.

## Yang dikerjakan di v0.17.0

### Hansip: lifetime, MIR, closure/async, drop, Send/Sync, interior

- Lifetime bernama `'a` (deklarasi, holder wangun/pamilih,
  cara awake, generik/watak, jinising cekelan,
  `dinamis<'a, ...>`, `tembe<'a, T>`, `'selawase`, `'_`),
  elision lama tetap, outlives `'b: 'a`, variansi `&`
  kovarian dan isi `&owah` invarian.
- Analisis aliran MIR/CFG: liveness per ekspresi/temporer,
  loan regions, cabang/loop/return/trap, pinjaman bersyarat,
  reborrow/two-phase, partial move/init/drop state,
  place/provenance. Ini yang menerima `x = *m + 1` selama
  `m = &owah x` bila `m` tidak hidup sesudahnya, dan menolak
  bila masih dipakai.
- Kelas cekelan `deklarasi`/`deklarasi_owah`/`deklarasi_siji`
  (Fn/FnMut/FnOnce, koersi hanya naik), tangkapan eksplisit
  `nyekel(...)` per perangan, cekelan berpinjaman tidak boleh
  lolos lingkup, async berlifetime dan `tembe<'a, T>`,
  `BisaBareng` (Sync) di samping `BisaKirim` (Send), ulir
  lingkup `lakokake_ulir_lingkup`.
- Drop deterministik watak `Pungkasan`/`pungkasi(x)` dengan
  urutan hook lalu perangan/muatan berlawanan deklarasi,
  drop check/may-dangle pada holder, dan penolakan salinan
  untuk jinising ber-`Pungkasan`/interior.
- Mutasi interior aman `kothak`/`owah_njero`/`kunci_waca`/
  `tandha_atom` + CAS, tanpa guard berlifetime/UnsafeCell
  yang diekspos; reentry panik/trap jelas.
- Korpus diferensial terstruktur melawan rustc
  (`uji/diferensial_rustc_e2e.py`, mode cepat bawaan sekitar
  600 kasus, `--penuh` 5.000+) dengan klasifikasi wajib dan
  gagal bila ada BUG tanpa kelas.

Pemeriksaan yang lebih dalam ini tidak boleh dibayar dengan
Hansip yang jauh lebih lambat pada program besar; angka
Hansip final v0.17.0 dicatat koordinator sesudah pengukuran
paket persis, dan jarak ke oracle pada baseline (editor
192,5 melawan 28,5 ms) adalah pembanding jujurnya.

### Dead stripping dan optimasi runtime/kompiler

- DCE penurunan: cabang konstan mati tidak diturunkan sama
  sekali (tanpa tugas, rodata, simbol FFI, needed, tanda
  gui); Hansip tetap memvalidasi cabang mati, galat backend
  di cabang mati tidak lagi galat kompile. Dead stripping IR
  berbasis keterjangkauan, konservatif pada akar tak
  langsung: callback, FFI, trait/generik, trap,
  inisialisasi/penutup, async/ulir, sinyal, platform,
  rodata/data, fungsi sebagai nilai.
- Dalan cepat `cithak`/`dadi_tulisan` skalar dan tulisan
  (termasuk batas `-9223372036854775808`), pembebas khusus
  jinising dikenal, inline daun (godhong).
- Append tulisan `s = s + rhs` menempel di tempat bila unik
  dengan kapasitas geometris; alias, snapshot cekelan, cache
  literal, dan RHS yang membaca `s` tetap melihat nilai yang
  benar.
- Devirtualisasi cekelan yang dikenal; cekelan yang
  ditugaskan ulang tidak didevirtualisasi.
- Regresi cache literal tulisan (hapus kunci literal lalu
  pakai literal yang sama) dan semantik peta/COW/urutan
  dijaga persis; trap tetap 101; kompile dua kali
  byte-identik; target aarch64/Windows tetap kekompile dan
  cabang mati FFI/gui di Windows tidak menarik
  simbol/subsystem GUI.

## Hasil spesialis (VM x86_64, sesi sesudah baseline)

| Ukuran | v0.16.0 baseline | v0.17.0 hasil | Perubahan |
|---|---:|---:|---:|
| Ukuran halo x86_64 | 74.144 bita | 12.560 bita | −83,1% |
| Ukuran editor x86_64 | 798.440 bita | 704.232 bita | −11,8% |
| Kompile halo | 103,8 ms | 25,2 ms | sekitar 4,1x |
| Runtime tulisan | 949,9 ms | 70,0 ms | sekitar 13,6x |
| Runtime peta | 285,5 ms | 155,5 ms | sekitar 1,8x |
| Runtime alokasi | 439,1 ms | 119,5 ms | sekitar 3,7x |
| Runtime cekelan | 213,9 ms | 139,1 ms | sekitar 1,5x |
| Runtime fib murni | 87,3 ms | 76,1 ms | sekitar 1,1x; Rust tangan sesi pembanding 28,1 ms |
| Runtime loop umum | 412,5 ms | datar | tidak membaik berarti |

Cara membaca angka ini dengan jujur:

- **Ukuran halo runtuh karena dead stripping**, bukan karena
  programnya berubah: runtime generik yang tidak terjangkau
  tidak lagi ikut. Editor hanya turun 11,8% karena sebagian
  besar isinya memang terjangkau.
- **Kompile halo 25,2 ms** sudah di bawah angka oracle
  baseline sesi sebelumnya (44,6 ms), tetapi sesi berbeda —
  jangan dibaca sebagai "lebih cepat dari oracle" sebelum
  koordinator mengukur keduanya dalam sesi yang sama.
- **Tulisan membaik paling besar** (append di tempat), tetapi
  70,0 ms. Peta 155,5, alokasi 119,5, dan cekelan 139,1 ms.
- **Fib 76,1 ms** dan **loop umum datar**: pola yang sudah
  membaik tidak ikut membaik lagi.
- Semua angka waktu dari VM bersama; angka bersih VM sepi
  dan angka HP/PC Windows v0.17.0 belum ada. Bukti v0.17.0
  baru VM/qemu/Wine.

## Yang sengaja belum dikerjakan / sisa celah

- Hapus massal `peta` masih O(n²); masuk/cari sudah indeks
  hash sejak v0.16.0.
- Siklus refcount tidak dijanjikan dipungkasi; `ringkih<T>`
  (weak) belum ada.
- Async/ulir/`dinamis` tetap ditolak backend asli dan lewat
  backend rust; deklarasi/holder/cara berlifetime bernama
  jalan di backend asli; `tembe` tidak `BisaKirim`; cekelan tersimpan
  berpinjaman ditolak; drop pada trap backend asli tidak
  menjalankan `Pungkasan` (panik backend rust menjalankannya).
- Alokasi register umum, kompile inkremental, dan cache IR
  runtime di disk tetap tahap berikutnya karena risiko
  format/bootstrap lebih tinggi.
- Hansip program besar dan runtime umum (peta/alokasi/
  cekelan/dhaptar/fib) masih punya ruang besar ke Rust;
  korpus diferensial subset bukan bukti kesetaraan mutlak.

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
