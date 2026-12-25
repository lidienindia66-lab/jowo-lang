# Catatan rilis Jowo v0.4.0 — Tahap 2A lepas Rust

> **Ringkasan (historis):** Catatan rilis **Jowo v0.4.0** (19 Desember
> 2026), Tahap 2A lepas Rust. Isi utama: FFI C-ABI pengguna
> (`njero`/`njero dinamis`), ELF dinamis yang ditulis kompiler sendiri,
> callback C ke Jowo, dan sebagian runtime backend asli Linux
> (Unicode, tanggal, socket TCP IPv4, proses tanpa shell). Status/batas:
> bukti VM x86_64 (FFI 21/21) dan qemu-aarch64; HP/PC Windows belum
> terbukti; kompiler Jowo sendiri masih Rust dan backend bawaan tetap
> `--backend=rust`.

19 Desember 2026. Sesudah Jowo v0.3.0 Tahap 1A; paket v0.3.0 tidak
ditimpa dan jangan dicampur binari/`pustaka/` antarversi —
`jowo`/`jowo.exe` dan folder `pustaka/` wajib satu versi, skrip/paket
lama jangan dipakai untuk v0.4.0. Program lama tetap jalan dengan
backend bawaan.

Satu langkah baru, dan batasnya dinyatakan di muka: **FFI C-ABI
pengguna + ELF dinamis + callback + sebagian runtime** di backend
asli Linux. Ini **Tahap 2A, bukan Tahap 2 penuh**, bukan lepas Rust
utuh, dan bukan self-hosting: kompiler Jowo sendiri masih ditulis
Rust.

**Backend bawaan tetap `--backend=rust`** dan tetap satu-satunya yang
mendukung semua fitur. FFI hanya backend asli Linux x86_64/aarch64;
backend rust menolak FFI jelas, dan di Windows backend
asli/`layanan`/FFI ditolak jelas saat kompile — tidak pernah jatuh
diam-diam ke backend lain.

## FFI C-ABI pengguna

```jowo
njero "libc.so.6":
    deklarasi abs_c(n: utuh32) -> utuh32 simbol "abs"

njero dinamis "libsqlite3.so.0":
    deklarasi sqlite3_libversion() -> tulisan_c simbol "sqlite3_libversion"
```

- Bentuk pertama menjadi `DT_NEEDED`; `njero dinamis` di-`dlopen`
  saat panggilan pertama (`RTLD_NOW|RTLD_GLOBAL`; gagal `dlerror`
  pesan Jawa kode keluar 101, bukan segfault). Parameter terakhir
  `sisa: variadic` hanya untuk simbol `g_`/`gtk_`/`gdk_`/`glib_`,
  maks tetap+8 argumen sisa. Maks 12 parameter tetap. Nama FFI
  hanya terlihat di modul pengumum; tabrakan ditolak.
- Tipe parameter: `utuh` (i64), `utuh32` (i32), `utuh8` (i8),
  `pecahan` (double), `pecahan32` (float), `kabeneran` (dikirim
  0/1, return dibaca `!=0` — beda `_Bool` vs `gboolean` int32),
  `penunjuk` (void* buram tanpa aritmetika), `&tulisan`/`&owah
  tulisan` (const char* sementara NUL; NUL di tengah trap; C tidak
  boleh menyimpan sesudah panggilan; `&owah tulisan` salin-masuk
  saja, tulisan C ke buffer tidak terlihat Jowo),
  `mbokmenawa<tulisan>` (NULL/Ana), `&dhaptar<utuh>`/`&owah
  dhaptar<utuh>` (uint8_t* sementara, elemen 0..255, perubahan C
  **tidak** disalin kembali), `&owah penunjuk`/`utuh`/`utuh32`/
  `pecahan` (alamat tempat Jowo; `utuh32` dinormalisasi sign-extend
  sesudah panggilan).
- Return: `kosong`, `utuh`, `utuh32`, `utuh8`, `pecahan`,
  `pecahan32`, `kabeneran`, `penunjuk`, `tulisan_c` (const char*
  disalin; NULL/UTF-8 rusak trap; kepemilikan C tidak dibebaskan
  Jowo), `mbokmenawa<tulisan>` (NULL = OraAna).
- Ditolak: struct by value/return, long double, cekelan langsung
  sebagai parameter FFI, heap umum, `&owah kabeneran`; tipe tak
  bertanda `cacah*`/`utuh16` belum ada.
- Hansip/validasi: soname hanya basename aman mengandung `.so`,
  maks 128, tanpa `/`/`..` (pustaka dari jalur tidak tepercaya
  ditolak); simbol identifier maks 256. Denylist keluarga
  format-string printf/scanf + `system`/`popen`/`fork`/`exec*`/
  `clone`/`posix_spawn`/`malloc`/`calloc`/`realloc`/`free`/
  `strdup`/`memcpy`/`memmove`/`memset`/`strcpy`/`strcat`/`gets`/
  `exit`/`abort`/`atexit`/`signal`/`sigaction`/`ptrace`/`mmap`/
  `munmap`/`mprotect`/`dlopen`/`dlsym`/`dlclose`/`dlerror`/
  `dladdr`/`sqlite3_mprintf`/`g_strdup_printf` dan sejenisnya,
  awalan `exec`, akhiran `_printf`/`_vprintf`. Denylist itu pagar
  dari kecelakaan, **bukan sandbox**: pustaka C yang dipanggil
  berjalan dengan hak proses yang sama.
- Builtin: `ffi_bukak_pustaka(&tulisan) -> asil<penunjuk,tulisan>`,
  `ffi_tutup_pustaka`, `ffi_simbol_ana`, `ffi_galat_pungkasan`,
  `ffi_batal_bali`, `ffi_bali_aktif`, `penunjuk_kosong`/`ana`/
  `saka_utuh`, `utuh_saka_penunjuk`, `tulisan_c_saka_penunjuk`,
  `dadi_utuh32`/`utuh8`/`pecahan32`, `utuh32`/`utuh8`/`pecahan32`
  `_dadi_*`. `penunjuk_saka_utuh`/`utuh_saka_penunjuk` escape
  **dipercaya** (mis. SQLITE_TRANSIENT -1), bukan aman. Handle
  dlopen hanya untuk `ffi_simbol_ana`/`ffi_tutup_pustaka`;
  panggilan typed lewat deklarasi dinamis. Menutup pustaka yang
  deklarasi dinamisnya sudah ter-cache atau callback-nya aktif
  bisa meninggalkan penunjuk basi — jangan lakukan. `ffi_errno`
  belum ada.

## Callback

`ffi_daftar_bali(cekelan)` menghasilkan (penunjuk trampolin,
penunjuk konteks); cekelan 0–2 parameter `penunjuk`, return
`kosong`/`utuh32`/`kabeneran`. Konteks tombstone permanen tidak
dibebaskan/dipakai ulang (bocor terbatas per pendaftaran, anti
use-after-free/ABA); `ffi_batal_bali` memvalidasi daftar, sesudah
batal callback tidak memanggil cekelan, `ffi_bali_aktif` memeriksa
keadaan. Tanpa destroy-notify khusus, thread asing belum aman,
galat runtime callback trap kode keluar 101 dan tidak unwind
melewati C. Terbukti GTK di Xvfb: klik pertama `callback-mlaku`,
batal true, klik kedua tidak memanggil, `gtk-rampung`.

## ELF dinamis

Ditulis kompiler sendiri tanpa rustc/cc/as/ld: ET_EXEC non-PIE
`0x400000`, PT_INTERP (`/lib64/ld-linux-x86-64.so.2` x86_64;
`/lib/ld-linux-aarch64.so.1` aarch64), PT_LOAD RX/R/RW, PT_DYNAMIC,
PT_GNU_STACK non-exec, DT_NEEDED, DT_HASH SysV, dynsym, rela
GLOB_DAT ke GOT (tanpa PLT), W^X, deterministik. Belum
PLT/BIND_NOW/RELRO/`__libc_start_main`/DT_DEBUG; halaman 4K. Butuh
glibc loader di jalur interpreter itu; musl murni tidak menemukan
interpreter. Program statis Tahap 1 tetap tanpa INTERP dan tanpa
glibc/musl runtime.

Panggilan C x86_64 SysV terbukti (register int/xmm, tumpukan, AL
variadic, alignment 16). Aarch64 AAPCS64 kompile silang dan contoh `ffi_libc`/`ffi_sqlite`
jalan di qemu-aarch64 dengan sysroot glibc ARM (libc 42/9/true;
SQLite 3.46.1, bind berparameter, Arin/17); **belum HP**, dan
variadic/GTK/callback aarch64 belum dibuktikan (alokasi register
variadic sama seperti argumen bernama, audit menyarankan variadic
di tumpukan) — jangan dianggap jalan.

## Runtime backend asli yang baru (subset)

- Unicode `aksara_*`: titik kode UTF-8, bukan grapheme;
  gedhe/cilik ASCII+Latin-1 sederhana, bukan Unicode penuh
  (ß tidak menjadi SS); resik spasi terbatas.
- tanggal/wektu: ISO8601, TZif `/etc/localtime` atau TZ jalur
  mutlak; POSIX TZ dan nama zona (`Asia/Jakarta`) belum.
- Socket TCP IPv4 literal/localhost saja, tanpa DNS/IPv6; batas
  5 detik tetap, `atur_wates_sambungan` ditolak; `tutup` menutup fd
  termasuk pendengar (beda backend rust).
- Proses `lakokake` tanpa shell: pipe/clone/execve, pencarian
  PATH, timeout membunuh grup; proses latar 7 API belum.
- `isi_wadhah` getdents cap 2000; `dalan_*` sebagian tekstual.
- Allocator size-class bins (kelas 48..1MiB, >1MiB exact free
  list), blok pakai ulang dinolkan, halaman arena RSS tidak
  kembali ke OS (tanpa munmap), siklus refcount bocor tidak
  dangling. Bug refcount `__asli_kata` diperbaiki di rilis ini.

Belum pindah ke backend asli: `gui` penuh, `webkit`, `webview2`,
`layanan`, bebarengan, server HTTP, JSON/papan, media. Contoh GTK
memakai FFI langsung ke libgtk-3, bukan `nganggo gui` penuh.

## Contoh dan bukti

Contoh baru `contoh/ffi_libc`, `contoh/ffi_sqlite`, `contoh/ffi_gtk`,
`contoh/runtime_asli` — semua jalan x86_64 (GTK di Xvfb).

Bukti VM x86_64: `uji/ffi_e2e.py` **21/21 lulus** (libc, libm
pecahan, SQLite dinamis bind berparameter Arin/17, dlopen
builtin+galat, runtime contoh, statis tetap, PATH jebakan
rustc/cc/gcc/clang/as/ld, ELF dinamis/deterministik/statis tanpa
interp, Hansip printf/jalur/system, backend rust menolak FFI,
dinamis gagal jelas, GTK callback Xvfb, RSS stabil). Regresi 7
suite lulus: cli, hansip, backend_asli, ffi, modul_ringkas,
struktur_pustaka, njero (bagian webkit/mingw dilewati beralasan).
Aarch64 `ffi_libc` dan `ffi_sqlite` jalan di qemu-aarch64 sysroot
glibc ARM; variadic/GTK aarch64 dan Wine belum dibuktikan di
rilis ini. **HP/PC Windows belum
terbukti**, termasuk uji HP v0.3.0 yang masih terbuka.

## Yang tidak berubah

Backend rust bawaan untuk semua fitur (`gui` 158 API, Win32
123/158, `webkit` 62, `webview2` 20, `layanan` 101 Linux saja tanpa
JWT), Hansip, modul ringkas 8 modul utama + 14 shim `lawas/`,
editor yang sama Linux/Windows. Mengompile `.jowo` baru dengan
backend bawaan tetap butuh rustc; backend asli subset Linux tidak.

## Sisa jalan

Sisa Tahap 2: buktikan aarch64 di HP dan variadic/GTK aarch64,
thread asing/destroy-notify callback, `ffi_errno`, tipe tak
bertanda/struct, pengerasan ELF dinamis, runtime yang belum
pindah. Lalu Tahap 3 pustaka pindah per modul, Tahap 4 kompiler
ditulis Jowo + bootstrap identik, Tahap 5 paritas
GUI/web/data/Windows, Tahap 6 optimasi/keamanan — di
`RENCANA-LEPAS-RUST.md`. Rincian ABI/FFI di `ABI-BACKEND-ASLI.md`.
