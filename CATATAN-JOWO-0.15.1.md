# Catatan Jowo v0.15.1 — patch editor aarch64

Rilis patch di atas v0.15.0. Semantik bahasa, API pustaka, dan
diagnostik Hansip tidak berubah.

## Bug yang diperbaiki

Di Ubuntu aarch64 HP pengguna (Andronix/proot, glibc 2.43,
GTK3 ada), inti Jowo v0.15.0 jalan (`/usr/bin/jowo` REPL dan
Hansip normal), tetapi editor langsung mati:

```text
./jowo-editor
dbind-WARNING **: AT-SPI: Error retrieving accessibility bus address...
Bus error (core dumped)
```

Peringatan AT-SPI bukan akarnya. Akarnya encoding instruksi
aarch64 yang salah di epilog trampolin callback varian
(`ms_trampolin_varian` di `kompiler/mesin.jowo`, cermin Rust
`emit_trampolin_varian` di `src/asli_mesin.rs`): trampolin
mendorong 5 isian internal × 16 byte ke tumpukan, tetapi
epilognya `add sp, sp, #20` (`0x910053ff`) padahal harus
`add sp, sp, #80` (`0x910143ff`). Imm12 ada di bit 21..10;
nilai 80 yang ditulis tanpa geser menjadi 20. Sesudah callback
GTK pertama yang memakai trampolin varian — di editor, sinyal
`row-expanded` wit berkas saat akar pohon dibuka — rangka
tumpukan miring 60 byte, register callee-saved dan alamat
balik terbaca dari tempat salah, lalu SIGBUS/SIGSEGV sebelum
jendela tampil. Ini bug kelas umum backend asli aarch64:
semua program aarch64 yang callback GTK-nya memakai
trampolin varian terkena, bukan hanya editor. x86_64 dan
Windows tidak terkena.

Bukti reproduksi di VM sebelum perbaikan: editor aarch64
v0.15.0 dari `.deb` di qemu-aarch64 + sysroot GTK + Xvfb
Bus error (exit 135); program minimal `gui.wit_berkas`
dengan akar berisi berkas segfault (exit 139), akar kosong
lulus. Sesudah perbaikan program minimal yang sama lulus.

Regresi permanen: `uji/aarch64_trampolin_e2e.py` memeriksa
encoding epilog di mesin Jowo dan cermin Rust, lalu
mengompile program wit berkas ke aarch64 dan menjalankannya
di qemu/Xvfb bila tersedia.

## Paket tanpa hex editor

Mengikuti arahan pengguna, sejak v0.15.1 hex editor **tidak
diikutkan** dalam paket pengguna: tidak ada binari, perintah,
atau ikon desktop hex editor. Permukaan paket adalah IDE
Jowo berikon desktop dan `jowo` sebagai inti, plus
pustaka/dokumentasi/contoh yang dibutuhkan inti/IDE.
Pendamping `jowo-ngarep` (kompatibilitas `priksa`/`kompile`)
dan `jowo-rust` (mode kompatibilitas `--backend=rust`, tetap
butuh rustc) tetap ikut paket; keduanya bukan permukaan
utama. Source hex editor tetap di repo untuk riwayat, tidak
dipromosikan sebagai isi paket.

Paket/skrip v0.15.0 jangan dipakai untuk v0.15.1; editor
v0.15.0 aarch64 jangan dipakai lagi. Skrip uji HP v0.15.1
menguji `/usr/bin/jowo` dan editor terpasang, bukan hanya
pemasangan `~/.local`.

## Batas bukti

Perbaikan terbukti di VM (qemu-aarch64 + sysroot GTK + Xvfb,
editor x86_64 Xvfb, regresi backend/tahap, bootstrap
gen2=gen3 VM Linux x86_64). Editor di HP pengguna baru
terbukti sesudah v0.15.1 dipasang dan dijalankan di HP;
bootstrap aarch64/Windows/HP tetap belum terbukti.
