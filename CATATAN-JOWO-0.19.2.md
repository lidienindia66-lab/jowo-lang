# Catatan Jowo v0.19.2 — optimasi modulo/pembagian konstanta

Tanggal: 21 Desember 2026. Patch optimasi di atas v0.19.1
performa IDE. Bahasa tidak berubah: tetap 40 kata
aktif/kontekstual + 17 cadangan = 57 kata khusus,
`mandheg`/`terusake` tetap aktif kontekstual. IDE Hitam Perak
performa v0.19.1 tidak berubah.

## Masalahnya

Benchmark loop VM Linux x86_64 v0.19.1 (Jowo backend asli,
Rust `-O`, C GCC `-O3`, median 7 kali bergantian, keluaran
sama) menunjukkan modulo pangkat dua jauh lebih lambat:
`x = (x * 33 + i) % 2147483648` 500 juta kali — Jowo
4.203 ms, Rust 1.892 ms, C 2.161 ms. Sebabnya backend asli
belum mengubah modulo konstanta menjadi mask/magic dan
masih memakai instruksi pembagian mahal (`idiv` x86_64,
`sdiv` aarch64) untuk setiap iterasi. Modulo
`1000000007` 200 juta kali juga masih memakai `idiv`:
Jowo 1.678 ms, Rust 1.571 ms, C 1.509 ms.

## Yang diperbaiki

1. **Pambagi konstanta pangkat dua** (`x % 2^k`, `x / 2^k`,
   termasuk negatif dan `i64::MIN` sebagai `-2^63`) kini
   memakai bias koreksi tanda + geser aritmetik/mask, bukan
   mask mentah: hasil negatif tetap ngethok menuju nol dan
   tanda sisa mengikuti yang dipara, persis `idiv`/`sdiv`
   sebelumnya. Contoh: `-3 % 2 = -1`, `-3 / 2 = -1`.
2. **Pambagi konstanta bukan pangkat dua** memakai magic
   multiplication + geser ala kompiler modern (parameter
   dihitung kompiler sendiri, termasuk untuk
   `1000000007`, `97`, `10`, dan pambagi negatif/besar),
   lalu sisa dihitung `x - q*d`. Tidak ada
   `idiv`/`div`/`sdiv`/`udiv` untuk pambagi konstanta
   bukan nol di x86_64, aarch64, dan PE Windows x86_64.
3. **Semantik tepi dipertahankan persis**: pambagi `0`
   tetap trap galat yang sama, `i64::MIN / -1` dan
   `i64::MIN % -1` tetap trap kebak, `x / -1` negasi +
   trap, `x % -1 = 0` selain `i64::MIN`, pambagi `1`
   identitas/nol. **Pambagi variabel tetap jalur aman**
   lama (`idiv`/`sdiv` dengan pemeriksaan trap).
4. Pembagian/sisa **tanpa tanda** internal (`DivU`/`RemU`,
   misalnya membagi 10 saat mencetak bilangan) dengan
   konstanta juga memakai geser/mask/magic.
5. Pola internal `% 2`, `% 16`, `% 256`, `% 1024`,
   `% 1073741824`, `% 4294967296`, `/ 10` dan sejenisnya di
   kompiler/runtime ikut membaik tanpa mengubah
   hash/semantik. Optimasi ini umum untuk semua pambagi
   konstanta, bukan rumus khusus benchmark.
6. **Frasa Hansip**: keadaan "lagi dipinjam" menjadi
   **"lagi dienggo"**, misalnya
   `ora bisa nyilih &owah 'skor' amarga lagi dienggo`.
   Aturan pinjam tidak berubah; istilah `pinjam`/`silihan`
   di tempat lain tidak diganti membabi buta.

Emitter mesin Jowo (`kompiler/mesin.jowo`) dan cermin
Rust/oracle (`src/asli_mesin.rs`) diubah bersama supaya
bootstrap dan semantik konsisten.

## Benchmark sesudah (VM Linux x86_64 yang sama)

Metode sama: median 7 putaran bergantian acak, keluaran
ketiga bahasa sama persis. Angka v0.19.1 di bawah diukur
ulang pada sesi yang sama untuk perbandingan adil.

| Uji | Jowo v0.19.1 | Jowo v0.19.2 | Rust `-O` | C `-O3` |
|---|---:|---:|---:|---:|
| Jumlah 500 juta (kena rumus) | — | 0,38 ms | 1,15 ms | 1,00 ms |
| Checksum `% 1000000007`, 200 juta | 1.723,65 ms | **1.653,53 ms** | 1.596,86 ms | 1.549,99 ms |
| Modulo `% 2147483648`, 500 juta | 4.219,89 ms | **2.508,61 ms** | 1.897,08 ms | 2.174,91 ms |
| Modulo kecil `% 97`, 200 juta | — | 1.671,16 ms | 1.576,63 ms | 1.508,89 ms |
| Pambagi variabel, 50 juta (kontrol) | — | 433,11 ms | 496,00 ms | 383,50 ms |

Modulo pangkat dua membaik ±41% dan modulo
`1000000007` membaik ±4% pada sesi yang sama. Jujur:
loop Jowo masih lebih lambat dari Rust/C pada checksum
karena overhead loop/stack backend (variabel loop dan
penugasan lewat memori), bukan karena modulo lagi —
instruksi pembagiannya sudah hilang. Itu pekerjaan
optimasi berikutnya (alokasi register/inlining), bukan
klaim paritas sekarang.

Ukuran binari checksum tetap 12.528 byte (C 15.968, Rust
4.493.056). Waktu kompile checksum median: Jowo 26,7 ms,
C 58,9 ms, Rust 111,0 ms.

## Bukti dan batas

- Suite khusus `uji/modulo_konstanta_e2e.py`: diferensial
  2.640 pasangan nilai/pambagi (positif/negatif, pangkat
  dua/bukan, tepi i64, acak) lawan semantik lama, trap
  nol dan `i64::MIN / -1` / `% -1`, pambagi variabel,
  loop konstanta tanpa `idiv`, kompile aarch64/Windows,
  dan contoh dua `&owah` Hansip "lagi dienggo".
- Bootstrap gen2=gen3 byte-identik di VM Linux x86_64.
- Bukti v0.19.2 baru VM Linux x86_64 (dan Wine/qemu bila
  disebut di laporan rilis); **HP aarch64 dan
  PC Windows belum terbukti** untuk v0.19.2 sebelum
  pengguna menguji. Riwayat: IDE v0.19.1 dilaporkan
  lancar di HP pengguna dan kompile tiga target berhasil;
  itu bukti v0.19.1, bukan v0.19.2.
- Skrip/paket v0.19.1 dan lebih lama jangan dipakai untuk
  v0.19.2; pakai `pasang-jowo-0.19.2.sh` dan
  `uji-jowo-0.19.2.sh` bersama `.deb` v0.19.2.
- Paket pengguna tetap tanpa hex editor; `aset/` wajib di
  samping binari editor dan `pustaka/` di samping `jowo`
  satu versi. Mode HTML Windows tetap butuh WebView2
  Runtime dan tidak jalan tanpa WebView2 Runtime (native cadangan).
