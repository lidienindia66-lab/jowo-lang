# 14 — FFI: Memanggil Pustaka C, `.so`, dan DLL

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


## Tujuan

Setelah bab ini kamu bisa memanggil fungsi pustaka C dari Jowo dengan
fungsi `njero`: libc dan SQLite di Linux, DLL sistem dan
`sqlite3.dll` di Windows, termasuk callback C ke Jowo. Kamu juga paham batas
keamanannya: FFI adalah janjimu kepada kompiler, bukan
sandbox.

## Konsep

- FFI ada di backend asli (satu-satunya backend;
  `--backend=asli` tetap diterima) dan wajib di dalam
  `bebaya:`.
- Bentuknya fungsi di berkas program sendiri:

  ```jowo
  njero "libc.so.6":
      fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"
  ```

  Nama Jowo di kiri (`abs_c`), simbol C aslinya sesudah `simbol`. Bila
  nama Jowo sama dengan simbol C, `simbol "..."` boleh tidak ditulis.
- `njero "soname":` menjadi ketergantungan langsung (DT_NEEDED di ELF,
  import table di PE). `njero dinamis "soname":` dimuat saat panggilan
  pertama (dlopen di Linux, `LoadLibraryExW` di Windows); gagal muat
  adalah galat Jawa yang jelas dengan kode keluar 101, bukan segfault.
- Nama pustaka hanya basename aman: di Linux mengandung `.so`, di
  Windows berakhiran `.dll`, maks 128 aksara, tanpa `/` atau `..`.
  Pustaka dari jalur tidak tepercaya ditolak.
- Hansip memeriksa fungsi FFI dan menolak daftar berbahaya
  (denylist kanonis satu daftar di `kompiler/modul.jowo`, berlaku
  untuk `njero`, `njaba`, dan `aman njaba`): keluarga format-string
  printf/scanf termasuk `g_print`/`g_printerr`/`g_message`/
  `g_warning`/`g_error`/`g_log*`, `wprintf`/`fwprintf`/`swprintf`,
  `syslog`, `err`/`warn`; `system`, `popen`, `fork`, `exec*`,
  `posix_spawn*`, `g_spawn_*`, `syscall`, `pthread_create`,
  `kill`/`raise` dan keluarga sinyal ke proses lain;
  `malloc`/`free` dan alokasi mentah sekelasnya, `memcpy`/`strcpy`;
  `mmap`/`mprotect` termasuk varian `mmap64`; `dlopen`/`dlsym`/
  `dlvsym`/`dlmopen`, `g_module_*`, `sqlite3_exec`,
  `sqlite3_load_extension`; `setenv`/`unsetenv`, keluarga
  `setuid`/`setgid`; `setjmp`/`longjmp`/ucontext; dan di Windows
  juga LoadLibrary/GetProcAddress, VirtualAlloc/Protect, injeksi,
  `SetEnvironmentVariable*`, dan sejenisnya. Nama dinormalisasi
  sebelum dicocokkan (awalan `__libc_`/`__GI_`/`_IO_`, garis bawah
  depan, akhiran fortify `_chk` seperti `__printf_chk`, akhiran
  `64`, varian Windows `A`/`W`), jadi ejaan varian fungsi yang sama
  tidak lolos. Yang sengaja tetap diizinkan karena pemakaian FFI
  yang sah: `socket`/`connect`/`bind`/`listen`/`accept`,
  `open`/`fopen`/`read`/`write`, `ioctl` pada fd yang sudah
  dimiliki, `prctl`/`seccomp` untuk proses sendiri, dan alokasi
  GLib (`g_malloc`/`g_free`/`g_strdup`) yang kepemilikannya jelas.
  Daftar ini pagar kecelakaan, bukan sandbox: `njero` lama tetap
  tepercaya, `bebaya` tetap bisa memakai penunjuk mentah dan
  `ffi_bukak_pustaka`, pustaka C yang dipanggil berjalan dengan hak
  proses yang sama, dan tanda tangan yang salah fungsi tetap
  janji penulis.
- Deklarasi `aman njaba` hanya diterima untuk keluarga pustaka yang
  dikenal (allowlist: GTK/GLib `g_`/`gtk_`/`gdk_`/`cairo_`/`pango_`,
  `sqlite3_`, OpenSSL `SSL_`/`EVP_`/`X509` dan kawan-kawannya,
  `curl_`, `png_`, `xml`, serta libc/libm jinak seperti `abs`,
  `strlen`, `sqrt`). Simbol di luar allowlist harus dinyatakan
  `bebaya njaba` dan dipanggil di dalam `bebaya:`; denylist tetap
  menang atas allowlist (`g_print` tetap ditolak).
- Nilai kembali `bolean` adalah `_Bool` C: hanya byte rendah
  yang dibaca. `gboolean` GTK adalah int32 yang normalnya 0/1,
  jadi tetap benar; bila fungsi C bisa mengembalikan gboolean
  bukan 0/1 (misalnya 256), nyatakan `utuh32` dan bandingkan
  `!= 0`. Parameter `bolean` dikirim 0/1 penuh, aman untuk
  `_Bool` maupun `gboolean`.
- Tipe yang didukung: `utuh` (i64), `utuh32` (i32), `utuh8` (i8),
  `pecahan` (double), `pecahan32` (float), `bolean`, `penunjuk`
  (void* buram, tanpa aritmetika), `&tulisan` (const char* sementara
  ber-NUL; C tidak boleh menyimpannya sesudah panggilan),
  `mbokmenawa<tulisan>` (NULL atau Ana), `&owah penunjuk`/`utuh`/
  `utuh32`/`pecahan` (alamat tempat Jowo, untuk keluaran seperti
  `sqlite3_open`), dan hasil `tulisan_c` (const char* disalin) atau
  `mbokmenawa<tulisan>`. Maks 12 parameter tetap. Struct by value,
  long double, dan cekelan langsung sebagai parameter ditolak.
- Konversi: `dadi_utuh32`, `utuh32_dadi_utuh`, `dadi_utuh8`,
  `dadi_pecahan32`, `penunjuk_kosong()`, `penunjuk_ana(p)`,
  `penunjuk_saka_utuh(n)` dan `utuh_saka_penunjuk(p)` (jalan keluar
  tepercaya, misalnya `SQLITE_TRANSIENT` = -1), `tulisan_c_saka_penunjuk`.
- Memeriksa pustaka tanpa memanggil fungsinya:
  `ffi_bukak_pustaka(nama) -> asil<penunjuk, tulisan>`,
  `ffi_simbol_ana(tandha, simbol)`, `ffi_tutup_pustaka(tandha)`,
  `ffi_galat_pungkasan()`. Jangan menutup pustaka yang fungsi
  dinamisnya sudah ter-cache atau callback-nya aktif.

Blok `njero _alias:` di pustaka baku adalah hal lain (tanda tangan modul
`gui`/`layanan`/dan kawan-kawannya) dan tidak boleh ditulis di kode
pengguna. FFI pengguna selalu `njero "nama.so":` atau
`njero "nama.dll":`.

## Kode lengkap 1: libc di Linux

`uji/fixtures/contoh-lama/ffi_libc/utama.jowo`:

```jowo
njero "libc.so.6":
    fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"
    fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"
    fungsi getpid_c() -> utuh32 simbol "getpid"

tulis(abs_c(0 - 42))
tulis(strlen_c("halo Jowo"))
tulis(utuh32_dadi_utuh(getpid_c()) > 0)
```

### Cara menjalankan satu per satu

1. `jowo hansip uji/fixtures/contoh-lama/ffi_libc/utama.jowo`
2. `jowo uji/fixtures/contoh-lama/ffi_libc/utama.jowo -o ffi_libc --backend=asli`
3. `./ffi_libc`

### Keluaran

```text
42
9
true
```

Di aarch64 contoh ini terbukti lewat qemu-aarch64 dengan sysroot glibc
ARM di VM; di HP ARM64 sungguhan belum dilaporkan. Binari dengan FFI
adalah ELF dinamis yang butuh loader glibc di jalur interpreter baku;
binari backend asli tanpa FFI statis dan tidak butuh pustaka apa pun.

## Kode lengkap 2: SQLite di Linux lewat FFI dinamis

`uji/fixtures/contoh-lama/ffi_sqlite/utama.jowo` (butuh `libsqlite3.so.0`):

```jowo
njero dinamis "libsqlite3.so.0":
    fungsi sqlite3_libversion() -> tulisan_c
    fungsi sqlite3_open(nama: &tulisan, db: &owah penunjuk) -> utuh32
    fungsi sqlite3_prepare_v2(db: penunjuk, sql: &tulisan, n: utuh32, stmt: &owah penunjuk, buntut: penunjuk) -> utuh32
    fungsi sqlite3_bind_text(stmt: penunjuk, i: utuh32, teks: &tulisan, n: utuh32, rusak: penunjuk) -> utuh32
    fungsi sqlite3_bind_int64(stmt: penunjuk, i: utuh32, nilai: utuh) -> utuh32
    fungsi sqlite3_step(stmt: penunjuk) -> utuh32
    fungsi sqlite3_column_text(stmt: penunjuk, i: utuh32) -> mbokmenawa<tulisan>
    fungsi sqlite3_column_int64(stmt: penunjuk, i: utuh32) -> utuh
    fungsi sqlite3_finalize(stmt: penunjuk) -> utuh32
    fungsi sqlite3_close(db: penunjuk) -> utuh32
```

Program lengkapnya membuka `:memory:`, membuat tabel, memasukkan
`Arin, 17` dengan bind berparameter, lalu membacanya kembali.

### Cara menjalankan satu per satu

1. `jowo hansip uji/fixtures/contoh-lama/ffi_sqlite/utama.jowo`
2. `jowo uji/fixtures/contoh-lama/ffi_sqlite/utama.jowo -o ffi_sqlite --backend=asli`
3. `./ffi_sqlite`

### Keluaran

```text
3.45.1
0
0
101
0
0
0
0
101
0
0
100
Arin
17
0
0
```

Versi SQLite mengikuti pustaka di mesinmu. Angka-angka itu kode hasil
SQLite (`0` = SQLITE_OK, `100` = SQLITE_ROW, `101` = SQLITE_DONE).
Bind selalu berparameter `?`, bukan format string — sama seperti
`layanan` di bab 12.

## Callback C ke Jowo

`uji/fixtures/contoh-lama/ffi_gtk/utama.jowo` membuat jendela GTK lewat FFI langsung ke
`libgtk-3.so.0` (bukan `nganggo gui` penuh) dan mendaftarkan callback:

```jowo
iki bali = fungsi (a: penunjuk, b: penunjuk) -> kosong:
    tulis("callback-mlaku")
iki (trampolin, konteks) = ffi_daftar_bali(bali)
```

`ffi_daftar_bali(cekelan)` mengembalikan pasangan (penunjuk trampolin,
penunjuk konteks) untuk diberikan ke C, misalnya
`g_signal_connect_data`. Cekelan 0–2 parameter `penunjuk`, hasil
`kosong`/`utuh32`/`bolean`. Konteks boleh berada di argumen C
ke-1, ke-2, ke-3, atau ke-4; trampolin meneruskan empat argumen C
pertama ke dispatcher yang mencari konteks terdaftar di antaranya
(argumen ke-5 dan seterusnya tidak diteruskan). Argumen cekelan
menurut posisi konteks persisnya:

| Posisi konteks | Cekelan menerima | Contoh bentuk C |
|---|---|---|
| ke-1 | `(0, 0)` | `pthread` start routine, `sqlite3_exec` callback (argc/argv tidak diteruskan) |
| ke-2 | `(arg1, konteks)` | sinyal GTK `(widget, user_data)` — bentuk lama |
| ke-3 | `(arg1, arg2)` | `qsort_r` comparator |
| ke-4 | `(arg1, arg2)` | callback 4 argumen, arg3 tidak diteruskan |

Bila lebih dari satu argumen sama dengan konteks terdaftar, yang
pertama yang dipakai. `ffi_batal_bali(konteks)` membatalkan;
sesudah batal callback tidak memanggil cekelan lagi dan menulis
peringatan `peling: callback FFI ...` ke stderr sekali per konteks
(panggilan tanpa konteks yang dikenal juga diperingatkan sekali),
lalu kembali 0 — tidak lagi diam. Konteks tidak pernah
dibebaskan atau dipakai ulang (bocor terbatas per pendaftaran, anti
use-after-free). Thread asing belum aman; galat runtime di callback
berhenti dengan kode 101 dan tidak unwind melewati C. Variadic hanya
untuk simbol `g_`/`gtk_`/`gdk_`/`glib_`; variadic pecahan aarch64
didukung (argumen variadic AAPCS64 Linux diteruskan seperti argumen
bernama, pecahan dipromosikan ke double), bukti jalan aarch64 tetap
qemu/HP.

## Pemuatan pustaka dan hardening binari

- `ffi_bukak_pustaka` dan fungsi `dinamis` memakai
  `dlopen(..., RTLD_NOW|RTLD_LOCAL)`: simbol pustaka yang dibuka
  tidak menginterposisi namespace global dan tidak memenuhi
  dependensi pustaka berikutnya yang tidak menyatakannya di
  `DT_NEEDED`. Pustaka GTK/SQLite/OpenSSL tetap bekerja karena
  dependensinya tercantum di `DT_NEEDED` pustaka itu sendiri;
  plugin yang mengandalkan simbol global dari pustaka yang dibuka
  sebelumnya harus menyatakan dependensinya sendiri.
- ELF dinamis adalah PIE (`ET_DYN`) dengan `PT_GNU_RELRO` penuh
  (rodata, tabel dinamis, dan GOT menjadi hanya-baca sesudah
  relokasi), `DT_BIND_NOW`/`FLAGS BIND_NOW`/`FLAGS_1 NOW`,
  `PT_GNU_STACK` tidak executable, dan `DT_RUNPATH $ORIGIN`
  sehingga pustaka di samping exe ditemukan seperti folder aplikasi
  Windows. `RUNPATH` kalah dari `LD_LIBRARY_PATH` (perilaku ELF
  standar) dan hanya untuk dependensi langsung; folder exe yang
  bisa ditulis orang lain tetap tanggung jawab penyebaran. ELF
  statis (tanpa FFI) juga PIE (`ET_DYN` tanpa interpreter):
  stub relokasi mandiri di entry menerapkan relokasi
  RELATIVE penunjuk rodata lalu membuat segmen rodata
  hanya-baca, jadi alamat muatnya bisa diacak sistem.
- PE Windows memakai ASLR + NX + high-entropy VA + CFG
  (`IMAGE_DLLCHARACTERISTICS_GUARD_CF`) dengan load-config
  directory, tabel target sah (entry, semua fungsi,
  trampolin, varian, wndproc), tabel IAT, dan pemeriksaan
  sebelum setiap panggilan tidak langsung (cekelan, FFI,
  vtable COM). Lompatan internal cekelan trap tidak
  diperiksa karena tujuannya di tengah fungsi, bukan awal
  fungsi.

## Windows: DLL, termasuk `sqlite3.dll`

`uji/fixtures/contoh-lama/ffi_windows/utama.jowo`:

```jowo
njero "msvcrt.dll":
    fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"
    fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"

njero dinamis "kernel32.dll":
    fungsi pid_c() -> utuh32 simbol "GetCurrentProcessId"

nulis abs_c(0 - 42), strlen_c("halo Jowo"), utuh32_dadi_utuh(pid_c()) > 0

cocogake ffi_bukak_pustaka("sqlite3.dll"):
    Kasil(h):
        nulis "sqlite3.dll ketemu", ffi_simbol_ana(h, "sqlite3_libversion")
        nulis ffi_tutup_pustaka(h)
    Kliru(t):
        nulis "sqlite3.dll ora ana (ora dibundel):", t
```

### Cara menjalankan satu per satu

Cross dari Linux:

1. `jowo hansip uji/fixtures/contoh-lama/ffi_windows/utama.jowo`
2. `jowo uji/fixtures/contoh-lama/ffi_windows/utama.jowo -o ffi_windows --backend=asli --target x86_64-pc-windows-gnu`
3. Salin `ffi_windows.exe` ke Windows lalu klik atau jalankan dari
   terminal Windows.

Di Windows sendiri (dengan `jowo.exe` + `pustaka/` v0.6.0):

```text
jowo.exe utama.jowo -o ffi_windows --backend=asli
ffi_windows.exe
```

### Aturan pencarian DLL (penting)

- Nama DLL hanya basename aman, misalnya `sqlite3.dll`.
- DLL sistem yang dikenal hanya dicari di System32.
- DLL pengguna dicari di folder aplikasi (di samping `.exe`) lalu System32.
  Folder kerja saat ini tidak dicari diam-diam.
- Jadi `sqlite3.dll` harus ditaruh **di samping `.exe`** hasil kompile,
  dan harus x64 (64-bit) resmi, misalnya dari sqlite.org. DLL 32-bit
  tidak akan termuat ke `.exe` 64-bit. `sqlite3.dll` tidak dibundel Jowo.
- Bila DLL tidak ada, contoh di atas gagal jelas dengan pesan, bukan
  crash.

### Bug v0.5.0 yang diperbaiki v0.5.1

Di v0.5.0, `sqlite3.dll` di folder yang sama dengan `.exe` tetap gagal
dimuat di Windows padahal kompile dan FFI konsol berhasil
(`42 9 true`). Sebabnya bug runtime: tanda pencarian
`LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR` hanya sah untuk jalur lengkap,
sehingga `LoadLibraryExW` menolak basename dengan galat Windows 87
(Invalid parameter) dan DLL di samping `.exe` tidak pernah dicari.
Di v0.5.1 tanda untuk DLL pengguna diperbaiki menjadi folder aplikasi +
System32; DLL sistem tetap System32 saja. Bukti perbaikan dari ekstraksi
bersih di Wine: `42 9 true`, `sqlite3.dll ketemu true`,
`versi SQLite: 3.50.4`, `isi database: Arin 17`, `HASIL: LULUS`, plus
regresi `ffi-dll-pangguna-jejer-exe`. **Paket v0.5.0 jangan dipakai lagi
untuk FFI DLL pengguna; pakai v0.6.0.** Bukti v0.6.0 masih VM/Wine/qemu;
PC Windows sungguhan belum dilaporkan untuk versi ini.

## Latihan kecil

1. Tambahkan fungsi `labs` atau fungsi libc lain yang aman dan panggil.
2. Ubah contoh SQLite Linux menjadi berkas `toko.db` (bukan `:memory:`)
   dan jalankan dua kali.
3. Di Windows, jalankan `ffi_windows.exe` tanpa `sqlite3.dll`, baca
   pesan gagalnya, lalu taruh `sqlite3.dll` x64 di samping `.exe` dan
   jalankan lagi.

## Kesalahan umum

- **FFI di luar `bebaya:`.** Ditolak Hansip; bungkus
  panggilan FFI/penunjuk di dalam `bebaya:`.
- **Menulis jalur pustaka.** Hanya basename aman; `/usr/lib/...` atau
  `C:\...` ditolak Hansip.
- **Tanda tangan tidak cocok dengan C.** Kompiler percaya fungsimu;
  salah tipe bisa merusak memori. Cocokkan dengan dokumentasi pustakanya.
- **`sqlite3.dll` 32-bit atau di folder kerja lain.** Harus x64 dan di
  samping `.exe` (atau System32).
- **Masih memakai paket v0.5.0 untuk DLL pengguna.** Bug galat 87 di
  atas; ganti v0.6.0.
- **Menutup pustaka yang masih dipakai fungsi dinamis/callback.**
  Penunjuknya bisa basi; biarkan terbuka selama program hidup.

## FFI pengguna v0.20.0: `njaba`, `bebaya`, `aman`

Sejak v0.20.0 FFI pengguna ditulis `njaba "soname":`. Deklarasi tanpa `aman` hanya boleh dipanggil di dalam `bebaya:` atau lewat pembungkus biasa yang diaudit; `aman` pada fungsi `njaba` adalah janji penulis atas tanda tangan C, sedangkan `aman fungsi` biasa dibuktikan Hansip transitif. `njero` lama tetap tepercaya/aman demi kompatibilitas. Rincian dan contoh di [23 — Tujuh belas kata v0.20.0](23-tujuh-belas-kata-v0200.md).
