# 15 — Backend Asli dan PE: Kompile Tanpa `rustc`

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


## Tujuan

Setelah bab ini kamu paham backend Jowo v0.34.0: backend asli adalah
satu-satunya backend, kapan `--backend=asli` ditulis,
target apa saja yang didukung, dan apa yang ditolak jelas.

## Konsep: satu backend, tanpa Rust

1. **Backend asli** — kompiler Jowo (ditulis dengan Jowo)
   menulis sendiri ELF Linux (x86_64/aarch64) atau PE32+
   Windows x86_64 (`.exe`) tanpa `rustc`, compiler C,
   assembler, atau linker eksternal. Tanpa flag pun backend
   ini yang jalan; `--backend=asli` tetap diterima.
2. **Flag lama adalah galat migrasi.** `--backend=rust`,
   `--rust`, dan `backend = rust` di `jowo.proyek` berhenti
   dengan pesan jelas: hapus flag/baris itu. Paket dan source
   v0.34.0 tidak memuat `jowo-rust`, rustc, Cargo, atau berkas
   `.rs`; arsip oracle Rust lama terpisah di luar paket dan
   bukan prasyarat.
3. **`dinamis` jalan di backend asli** sejak v0.34.0. Ulir
   sungguhan dihapus berlabel migrasi ke async inti
   `bebarengan`/`ngenteni` (bab 28). Target hanya Linux
   x86_64, Linux aarch64, dan Windows x86_64; target lain
   ditolak jelas.

Hansip tetap gerbang sebelum kompile: kode yang ditolak mendapat
`Bosok! Kode mu bosok!` dan tidak ada binari yang dibuat (bab 18).

## Cara memakai

```bash
jowo halo.jowo -o halo --backend=asli
jowo halo.jowo -o halo --backend=asli --target aarch64-unknown-linux-gnu
jowo halo.jowo -o halo --backend=asli --target x86_64-pc-windows-gnu
jowo --backend=asli halo.jowo
jowo --backend=asli -c 'nulis "halo"'
jowo bangun --backend=asli
jowo lakokake --backend=asli
jowo uji --backend=asli
```

Di Windows tanpa `--target` backend asli memilih PE:

```text
jowo.exe halo.jowo -o halo --backend=asli
jowo.exe --backend=asli halo.jowo
```

`-o` tanpa ekstensi menjadi `.exe` untuk target Windows.
`backend = asli` juga boleh ditulis di `jowo.proyek` (boleh
juga tidak ditulis); `backend = rust` adalah galat migrasi.
`--ikon` untuk PE ditanam; ikon Linux belum didukung
(lihat bab 16).

## Kode lengkap

`uji/fixtures/contoh-lama/halo.jowo`:

```jowo
nulis "Sugeng rawuh, donya!"
iki jeneng = "Arin"
nulis "Halo,", jeneng
iki a = 10
iki b = 32
nulis "10 + 32 =", a + b
```

### Cara menjalankan satu per satu

1. `jowo hansip uji/fixtures/contoh-lama/halo.jowo`
2. `jowo uji/fixtures/contoh-lama/halo.jowo -o halo-asli --backend=asli`
3. `./halo-asli`
4. Untuk Windows: `jowo uji/fixtures/contoh-lama/halo.jowo -o halo --backend=asli --target x86_64-pc-windows-gnu`
   menghasilkan `halo.exe` (program konsol; klik dua kali akan langsung
   keluar sesudah mencetak — jalankan dari terminal).

### Keluaran

```text
Sugeng rawuh, donya!
Halo, Arin
10 + 32 = 42
```

Contoh runtime subset: `uji/fixtures/contoh-lama/runtime_asli/utama.jowo` (Unicode,
tanggal, proses tanpa shell, socket TCP), contoh Tahap 3A
`uji/fixtures/contoh-lama/tahap3a_data/utama.jowo` (data/JSON/tanggal/Unicode), dan
contoh FFI bab 14.

```bash
jowo uji/fixtures/contoh-lama/runtime_asli/utama.jowo -o runtime_asli --backend=asli
./runtime_asli
```

```text
3
2026-12-19T10:30:00+07:00
Setu
0
halo-proses

halo-soket
runtime-rampung
```

## Yang jalan di backend asli

Daftar di bawah ini riwayat subset awal yang lulus; sejak itu
modul, async inti, dan `dinamis` sudah jalan di backend asli
(lihat catatan v0.34.0 di atas dan bab 24–28).

Bahasa inti: `utuh`, `pecahan`, `bolean`, `tulisan`, `dhaptar`,
`peta`, `gandhengan`, `kosong`, fungsi dan rekursi, `yen`/`liyane`,
`nalika`, `kanggo`, `wangun` + cara, `watak` + `nglakoni`, `pamilih`/
`cocogake`, `asil`/`mbokmenawa`/`?`, generik monomorf, cekelan, modul
berkas lokal, `wadah`, silihan `&`/`&owah`, `salinan`. Aritmetika utuh
diperiksa (overflow dan bagi nol berhenti dengan pesan Jawa, kode 101).

Bawaan inti: `nulis`, `dawa`, `tambah`, `lebokake`, `jupuk`, `ana_kunci`,
`busak`, `kunci_kabeh`, konversi tulisan/angka, `rakit_tulisan`,
`ngandhut`, `wiwitan`, `aksara`, `potong_tulisan`, `json_lolos`,
argumen, lingkungan, `takon`, `nulis_galat`, `metu`, `turu`,
`mesin_iki`, dan berkas teks/byte atomik (`waca_berkas`, `nulis_berkas`,
`nambah_berkas`, `waca_bita`, `ukuran_berkas`, `waca_bita_bageyan`,
`simpen_bita`, `ganti_bita_bageyan`).

Runtime subset tambahan:

- Data/papan, JSON bertipe, Unicode, dan tanggal (Tahap 3A v0.6.0):
  fungsi terlihat di pustaka `.jowo`, logika backend asli di
  `pustaka/data/asli.jowo` dan `pustaka/sistem/asli.jowo`. Unicode
  titik kode dengan kasus/spasi penuh sama backend Rust.
- Tanggal/waktu ISO 8601; zona lokal dari `/etc/localtime` atau jalur TZ
  mutlak; nama zona seperti `Asia/Jakarta` belum.
- Socket TCP IPv4 literal/localhost saja, tanpa DNS/IPv6, batas 5 detik
  tetap. Di Windows Winsock.
- Proses `lakokake` tanpa shell, cari PATH, timeout mematikan kelompok.
  Proses latar 7 API belum pindah. Batas waktunya sama dengan backend
  Rust: `wates_detik` 1..3600 **detik** dan `wates_bita`
  1024..16 MiB per aliran (bab 13). Program backend asli lama yang
  menulis `5000` untuk maksud 5 detik harus diubah menjadi `5`;
  `5000` kini ditolak `-1` karena di luar rentang.
- `isi_wadhah`, sebagian `dalan_...`, argumen Unicode, lingkungan tidak
  peka huruf besar/kecil di Windows, acak aman sistem.
- FFI C-ABI (bab 14): `.so` Linux dan DLL Windows, callback.
- GUI subset Win32 di PE saja (bab 10 dan 16). GUI Linux backend asli
  belum ada; contoh GTK FFI langsung bukan `nganggo gui` penuh.

Mengimpor pustaka baku `.jowo` sendiri tidak otomatis ditolak: hanya
fungsi yang tercapai dari program utama yang dikompile. Program yang
`nganggo web` tetapi tidak memakai API-nya tetap bisa dikompile backend
asli; panggilan yang mencapai extension yang belum pindah ditolak.

## Yang ditolak jelas

- Ulir sungguhan (dihapus v0.34.0; migrasi ke async inti
  `bebarengan`/`ngenteni`), fungsi/holder/cara berlifetime
  bernama yang belum didukung, dan modul di platform yang
  salah: `webkit` di Windows (mengarah `webview2`),
  `webview2` di Linux (mengarah `webkit`), `gui`+`webview2`,
  `trapan`+`webview2` di Windows, Argon2id/PostgreSQL Windows
  pada `layanan`.
- Target di luar Linux x86_64, Linux aarch64, dan Windows
  x86_64 (MSVC, ARM64 Windows, 32-bit, macOS, Android, dan
  triple lain ditolak).
- FFI `.so` di target Windows dan `.dll` di target Linux.
- Blok `njero _alias:` pustaka baku di kode pengguna,
  intrinsik `__asli_...` di kode pengguna.
- Flag lama `--backend=rust`/`--rust` dan `backend = rust`:
  galat migrasi, bukan penolakan fitur.

Pesan penolakan menyebut sebab dan cara memperbaikinya; tidak
ada backend lain yang disarankan untuk beralih.

## Bentuk binari dan perbedaannya

- ELF statis (tanpa FFI): PIE basis 0 tanpa interpreter, stub
  relokasi mandiri menerapkan relokasi RELATIVE lalu rodata
  menjadi hanya-baca, segmen RX/RW/RW, tanpa segmen W+X,
  deterministik byte-for-byte, hanya syscall Linux. ELF dinamis (dengan FFI `njero "soname":`): DT_NEEDED,
  interpreter glibc baku, W^X, deterministik; musl murni tidak menemukan
  interpreter itu.
- PE32+ x86_64: section `.text` RX, `.rdata` R (import + unwind),
  `.data` RW, `.rsrc` R (ikon + manifest Common Controls 6), `.reloc` R;
  ASLR, NX, W^X, timestamp nol, deterministik. Subsystem konsol, atau GUI
  bila subset `gui` dipakai.
- Memori backend asli refcount + copy-on-write; siklus bocor tetapi tidak
  menjadi penunjuk menggantung. Tidak ada GC dan tidak ada penjaga
  tumpukan; rekursi sangat dalam bisa segfault seperti program native
  lain.
- Galat runtime pesan Jawa ke stderr, kode keluar 101, tanpa backtrace.
- Urutan `peta` backend asli urutan sisip.

Rincian representasi nilai dan ABI internal di `ABI-BACKEND-ASLI.md`;
itu bacaan lanjutan, bukan syarat memakai backend asli.

## Bukti dan batas

Bukti VM (riwayat): korpus diferensial backend Rust lama lawan asli, kompile dengan PATH
jebakan `rustc`/`cc`/`as`/`ld` untuk membuktikan tidak dipanggil, uji PE
di Wine termasuk `jowo.exe` mengompile di Wine tanpa `rustc.exe`, dan
aarch64 lewat qemu-aarch64. Pengguna melaporkan kompile backend asli dan
FFI konsol berhasil di perangkatnya, keluarannya `42 9 true`
(19 Des 2026);
perbaikan DLL v0.5.1 dan satuan batas waktu v0.5.2 sesudahnya baru
terbukti Wine/VM/qemu. HP ARM64 untuk
backend asli dan PC Windows sungguhan belum dilaporkan. Jangan klaim
lebih dari itu.

## Latihan kecil

1. Kompile `uji/fixtures/contoh-lama/fondasi.jowo`, `uji/fixtures/contoh-lama/fungsi.jowo`, dan
   `uji/fixtures/contoh-lama/daftar.jowo` dengan backend asli lalu jalankan.
2. Kompile program kecil dengan flag lama `--backend=rust`,
   baca galat migrasinya, hapus flag itu, lalu kompile lagi.
3. Buat proyek `jowo anyar conto-uji`, lalu `jowo uji --backend=asli` dan
   `jowo lakokake --backend=asli` di dalamnya (bab 18).

## Kesalahan umum

- **Memakai flag lama `--backend=rust`/`--rust`.** Itu galat
  migrasi v0.34.0; hapus flag-nya, backend asli jalan tanpa
  flag.
- **Mengira penolakan berarti instalasi rusak.** Penolakan
  jelas berarti fitur/target belum didukung; ikuti saran
  migrasinya, misalnya ulir sungguhan ke async inti.
- **Mencampur binari dan `pustaka/` antarversi.** `jowo`/`jowo.exe` dan
  `pustaka/` wajib satu versi.
- **Mengompile untuk arsitektur yang salah.** Binari ARM64 HP tidak jalan
  di PC x86_64 dan sebaliknya; ELF Linux tidak jalan sebagai Win32.
  Kompile ulang dengan target yang benar, kode tidak ditulis ulang.
