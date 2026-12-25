# Catatan Jowo v0.15.0 — Optimasi kecepatan kompiler

Jowo v0.15.0 adalah rilis optimasi kecepatan. Tidak ada sintaks atau
API baru; semantik, diagnostik Bosok, kode keluar, determinisme,
W^X/ASLR/NX, FFI/callback, trap berkode 101, overflow terperiksa,
copy-on-write, urutan efek samping, dan mode kompatibilitas
`--backend=rust` tidak berubah. Profil lengkap penyebab lambat ada di
[PROFIL-OPTIMASI-0.15.0.md](PROFIL-OPTIMASI-0.15.0.md).

## Hasil benchmark VM Linux x86_64

Median beberapa kali jalan di VM yang sama, sebelum (v0.14.0) dan
sesudah (v0.15.0). Ini angka VM, bukan HP/PC Windows.

| Ukuran | v0.14.0 | v0.15.0 | Rasio |
|---|---:|---:|---:|
| Startup `--version` | 0,001 detik | 0,001 detik | sama |
| Hansip halo | 0,015 detik | 0,008 detik | 1,9x |
| Hansip editor | 2,09 detik | 0,34 detik | 6,1x |
| Kompile halo Linux | 2,40 detik | 0,60 detik | 4,0x |
| Kompile halo target Windows | 4,03 detik | 1,01 detik | 4,0x |
| `rapikake kompiler/backend.jowo` | 8,51 detik | 1,08 detik | 7,9x |
| `peling kompiler/backend.jowo` | 4,85 detik | 0,57 detik | 8,6x |
| Jalan `-c` halo, cache miss | 4,61 detik | 0,64 detik | 7,2x |
| Jalan `-c` halo, cache hit | 2,19 detik | 0,046 detik | 48x |
| REPL satu masukan, cache miss | 4,56 detik | 0,66 detik | 6,9x |
| REPL satu masukan, cache hit | 2,21 detik | 0,061 detik | 36x |
| Kompile kompiler sendiri per generasi | sekitar 4 menit | sekitar 60 detik | sekitar 4x |
| Runtime fib(32) + loop 50 juta, backend asli | 0,611 detik | 0,495 detik | 1,23x |

Kompiler Jowo masih lebih lambat daripada oracle Rust (kompile halo
oracle sekitar 0,04 detik) dan runtime backend asli masih lebih
lambat daripada backend Rust (0,495 lawan 0,344 detik pada benchmark
yang sama). Rilis ini tidak mengklaim setara Rust.

## Penyebab lambat yang diperbaiki

1. **Cache membayar hash pustaka yang tidak dipakai.** Kunci cache
   lama meng-SHA-256 semua 13 berkas `pustaka/*/asli.jowo`
   (1,59 MB) untuk program apa pun. Sekarang hanya berkas asli yang
   benar-benar bisa dipakai program (impor pustaka dan pemicu
   anotasi yang sama dengan backend) yang di-hash; halo tanpa impor
   meng-hash nol berkas asli. Versi kunci naik ke
   `jowo-cache-kompile-4`, entri lama tidak terpakai. Verifikasi cap
   SHA-256 binari cache tetap dilakukan; entri rusak dikompile
   ulang, bukan dipakai.
2. **Literal tulisan dialokasi segar tiap evaluasi.** Sekarang tiap
   literal unik disimpan sekali di jembar global dan dipakai ulang
   dengan incref; mutasi lewat `&owah` tetap copy-on-write sehingga
   literal asli tidak berubah. Perbandingan tulisan memakai jalur
   cepat khusus (penunjuk, panjang, banding per-kata), bukan
   deskriptor generik.
3. **Registry dicari linear dua kali per lookup.** Tabel registry
   jinising sekarang indeks hash ember; perilaku first-wins dan
   last-wins tiap tabel, urutan registrasi, dan pesan galat dijaga
   persis. Substitusi jenis punya jalan pintas, tabel bawaan tidak
   dibangun ulang per panggilan, dan `pecah_baris` tidak diulang di
   tiap fase.
4. **Lexer membangun tabel Unicode untuk setiap berkas.** Sekarang
   malas: hanya dibangun saat identifier non-ASCII pertama. Operator
   dua bita dan kata kunci tidak lagi mengalokasi substring.
5. **Rapikake dan peling memindai berulang.** Pindai sumber ditulis
   ulang per-bita tanpa daftar per aksara; verifikasi kesetaraan
   token/tembung/komentar tetap ada tetapi streaming; peling tidak
   lagi memindai penuh kedua hanya untuk TODO/FIXME. Keluaran
   rapikake (`--cithak`) dan peling identik dengan v0.14.0 pada
   berkas kompiler yang diuji, dan rapikake tetap idempoten.
6. **Backend menyalin jero program dan registry.** Salinan itu
   dihapus (hanya dibaca), pencarian modul memakai indeks posisi,
   dan tugas runtime/rodata/deskriptor dimemo. Operasi bit
   `sistem.bit_*`/`proses.bit_*` sekarang langsung menjadi instruksi
   IR dengan jepit geser 0..63 yang sama.
7. **Runtime menyalin per-bita.** Gabung tulisan, salin jero,
   tulisan dari rodata, dan tumbuh dhaptar menyalin per-kata 8 bita;
   `potong_tulisan` punya jalur ASCII cepat dengan fallback
   persis lama untuk UTF-8 terbelah (U+FFFD tidak berubah).
   `tambah` dan `unik` punya jalur cepat refcount dengan jalur
   lambat lama persis.
8. **Emitter boros bita.** Konstanta kecil memakai `push imm8/imm32`
   (x86_64) dan movz/movn terpendek (aarch64); trap overflow menjadi
   satu blok dingin bersama per fungsi, bukan sekitar 81 bita inline
   per op terperiksa; peephole simpan/muat lokal dan disp8/imm9
   mengurangi instruksi. Penulis bita tidak lagi mengalokasi dhaptar
   literal per potongan dan tidak memakai modulo per bita.

Perbaikan bug lama yang ikut: cekelan aarch64 menyimpan x29 pada
offset yang salah di port Jowo `mesin.jowo` (kelebihan +1024),
sehingga lokal sesudah trap bisa segfault; sekarang benar dan
terbukti di qemu-aarch64.

## Bootstrap dan regresi

- Bootstrap titik tetap VM Linux x86_64: gen2 = gen3 byte-identik,
  sekitar 60 detik per generasi (sebelumnya sekitar 4 menit).
- Suite permanen baru `uji/tahap5_e2e.py` untuk semantik optimasi
  (literal COW, padha tulisan, potong UTF-8, bit kejepit, konstanta
  batas, trap 101, cache rusak, rapikake idempoten, determinisme,
  smoke kecepatan): 19/19 lulus.
- Regresi VM: tahap4a 453/453, tahap4b 771/771, tahap4c lulus,
  tahap4d lulus, hansip, typeck, modul ringkas, struktur pustaka,
  backend asli 46/46, FFI 21/21, editor, editor Windows, hex
  editor, dan cargo test 12/12. Bug peephole yang ditemukan regresi
  FFI (delta kedalaman tumpukan pola `LoadLocal;Ret` salah sehingga
  perataan CallC dlopen miring) sudah diperbaiki di mesin Jowo dan
  cermin Rust sebelum paket dibangun.
- Paket penuh pola v0.14.0: zip uji Windows, Windows AMD64, Linux
  x86_64, aarch64, `.deb` ARM64 dan source terpisah,
  `pasang-jowo-0.15.0.sh`, `uji-jowo-0.15.0.sh`, dan SHA256.
  Verifikasi ekstraksi bersih: SHA 6/6, perintah pertama Linux
  x86_64 jalan, aarch64 jalan di qemu, PE Windows console/GUI
  benar, `UJI-JOWO.bat` di Wine+Xvfb `HASIL: LULUS`, skrip uji
  Linux 54 lulus 0 gagal, simulasi pasang tanpa root
  `HASIL: LULUS`, source kompiler 22 berkas ikut. Skrip pasang/uji
  v0.14.0 hanya untuk v0.14.0, jangan dipakai untuk v0.15.0.

## Yang belum dioptimasi

- Runtime inti 153 KB masih di-lex dan di-parse pada setiap kompile;
  itu sekarang porsi terbesar kompile halo 0,60 detik. AST runtime
  terserialisasi atau cache AST adalah tahap berikutnya.
- Belum ada alokasi register umum, inlining deklarasi kecil umum,
  pelipatan konstanta umum, hash untuk `peta` bahasa, jenis
  simpul/token sebagai angka, atau kompile inkremental.
- Setiap fungsi masih di-emit beberapa kali untuk ukur dan nyata.
- Server backend asli tetap satu ulir; Argon2id/PostgreSQL Windows
  tetap ditolak jelas; WebView2 tetap butuh Runtime.

## Batas bukti

Angka dan bootstrap di atas bukti VM Linux x86_64 (qemu-aarch64 dan
Wine untuk target lain bila disebut). HP ARM64 dan PC
Windows sungguhan untuk v0.15.0 belum terbukti sampai pengguna
menjalankan skrip uji dan `UJI-JOWO.bat` versi ini.
