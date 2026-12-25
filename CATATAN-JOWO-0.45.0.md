# Catatan Jowo v0.45.0

Jowo v0.45.0 adalah tahap keempat pemolesan: kompile
inkremental, LSP/autocomplete, dependensi/registry, dan
fuzzing diperluas. Di atasnya tetap ada patch v0.44.1
(perbaikan Bus error binari aarch64 di HP). Paket dan
source tetap nol Rust: tidak ada berkas `.rs`, Cargo, atau
binari Rust di dalamnya. Tidak ada kata kunci baru; tetap
57 kata aktif/kontekstual, `umom` pengubah.

Panduan lengkapnya:
[dokumentasi/31-inkremental-lsp-registry.md](dokumentasi/31-inkremental-lsp-registry.md).

## Kompile inkremental

Cache binari (kunci isi semua modul transitif, versi
kompiler, target, registry builtin) dan cache frontend per
modul. Hasil hangat byte-sama kompile bersih; cache rusak
atau setengah tertulis terdeteksi hash dan dikompile ulang,
tidak menghasilkan binari salah. `jowo --tanpa-cache`
mematikan cache, `jowo --resikake-cache` menghapusnya,
Hansip tidak menulis cache.

Ukur VM Linux x86_64: contoh Laras bangun 12,36 detik
dingin menjadi 6,74–6,91 detik hangat; Ruang Jowo 17,31
menjadi 10,01 detik; program kecil 0,10 menjadi 0,02
detik; Laras jalan langsung 11,99 menjadi 5,07 detik.
Kompile kompiler sendiri hangat kurang lebih sama dengan
tanpa cache karena pemeriksaan Hansip penuh tetap jalan di
jalur bangun. Dingin sedikit lebih lambat dari tanpa cache
karena cache ditulis sekali. Regresi inkremental 64/64.

## LSP dan autocomplete

`jowo lsp` server Language Server Protocol lewat stdio:
diagnostik Hansip (Bosok, sebab, `Ndandani:`, posisi
0-based benar) untuk didOpen/didChange/didSave/didClose,
completion 57 kata kunci + simbol berkas + anggota modul
lokal, hover arti kata kunci/simbol, go-to-definition
simbol lokal/anggota modul/alias impor. Masukan rusak
menjawab galat protokol, tidak ambruk. IDE Raster memakai
sumber saran yang sama: muncul saat mengetik atau
Ctrl+Space, Ctrl+Panah memilih, Ctrl+Enter/klik
memasukkan, Esc menutup. Uji protokol nyata 45/45.

Batas: diagnostik galat pertama Hansip; simbol pemindaian
teks; anggota paket dependensi belum dirampungake;
completion maks 80 butir.

## Dependensi dan registry paket

`jowo paket tambah/hapus/pasang/daftar/terbit` untuk
dependensi lokal dan registry direktori/HTTP statis yang
ditunjuk pengguna di `jowo.proyek` (`registry = ...`,
`paket.<nama> = registry@<syarat>`). Tidak ada registry
internet publik bawaan. `jowo.kunci` mencatat sumber,
versi persis, dan hash isi; impor `paket.<nama>` bekerja
termasuk transitif, anggota privat tetap privat. Konflik
versi, traversal, symlink, hash tidak cocok, dan nama
paket tidak sah ditolak galat jelas; sesudah terpasang
sekali bisa luring dari cache. HTTP biasa hanya loopback,
alamat jauh harus HTTPS. Uji CLI nyata 50/50.

## Fuzzing diperluas

16.618 kasus mutasi deterministik (seed 20261225 dan
20261226) atas Hansip/lexer/parser, rapikake, kompile,
oracle keluaran, template Laras, rasterizer, manifes
proyek/kunci, registry, dan LSP JSON-RPC. Tanpa
segfault/sinyal, hang terkonfirmasi, keluaran raksasa,
oracle salah, atau traversal/XSS lolos. Dua temuan
diperbaiki dan diregresi 35/35: template bersarang sangat
dalam kini galat rapi ber-`Ndandani:` (batas blok/ekspresi
64, kedalaman pohon 128) alih-alih trap proses, dan bita
NUL di sumber/manifes ditolak posisi jelas. Jalan ulang
permukaan terkait dua seed: 2.880 + 2.880 kasus bersih.
Ini bukan bukti aman mutlak dan bukan audit independen.

## Hasil uji rilis

- Bootstrap ekstraksi bersih source: gen2, gen3, gen4
  byte-identik (14.457.536 byte), nol Rust jebakan PATH
  bersih, deterministik tiga target. Binari kompiler kini
  dinamis libc karena klien registry HTTP; editor memang
  sudah dinamis sebelumnya. Program hasil kompile kecil
  tetap statis seperti sebelumnya.
- qemu aarch64 (dengan sysroot): `jowo --version` 0.45.0,
  kompile halo dan halo jalan 42. Wine PE `--version`
  0.45.0. Screenshot IDE Raster + autocomplete di Xvfb.
- Suite final: inkremental 64/64, LSP 45/45, registry
  50/50, temuan fuzz 35/35, ELF wadah 33/33, Hansip 69/69,
  keamanan 63/63 + 100/100 + 35/35, registry builtin OK,
  `wadah umom` 20/20, async 14/14, Laras async 44/44,
  contoh kata 278/278, cache binari besar 5/5, IDE stabil
  27/27, login/seed 30/30, akun awal 12/12.
- Soak contoh Laras 218.732 permintaan galat 0 dan Ruang
  Jowo 118.869 permintaan galat 0, login 10 akun.
- Audit paket, audit ekstraksi bersih, dan SHA256SUMS
  dicatat di checkpoint rilis.

Bukti v0.45.0 dari VM Linux x86_64, qemu aarch64, Wine, dan
Xvfb; HP Android, PC Windows, dan internet publik
sungguhan belum terbukti untuk versi ini, termasuk patch
Bus error v0.44.1 di HP.

## Memasang

Di Ubuntu/Debian ARM64 HP, letakkan
`jowo-0.45.0-aarch64.deb`, `pasang-jowo-0.45.0.sh`, dan
`uji-jowo-0.45.0.sh` di satu folder, lalu:

```bash
bash pasang-jowo-0.45.0.sh && bash uji-jowo-0.45.0.sh
bash bootstrap-jowo-0.45.0.sh
```

Jangan memakai skrip/paket versi lama untuk v0.45.0, dan
jangan mencampur binari satu versi dengan folder
`pustaka/` versi lain.
