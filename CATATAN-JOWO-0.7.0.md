# Jowo v0.7.0 — Tahap 3B: Sistem, Proses, dan Media Pindah

> **Ringkasan:** Catatan rilis **Jowo v0.7.0** (19 Desember 2026),
> versi yang berlaku sekarang. Isi utama: Tahap 3B memindahkan
> **sistem/proses/media** sesudah Tahap 3A. Deklarasi API-nya kini
> terlihat di berkas `.jowo` pustaka dan logika backend aslinya
> ditulis dalam Jowo, sehingga program yang memakai
> `sistem`/`proses`/`media`/`gambar_swara` bisa dikompile
> `--backend=asli` Linux x86_64/aarch64 dan PE Windows tanpa
> `rustc`. Sintaks, API publik, dan baseline API tidak berubah;
> backend Rust tetap fitur penuh. Ini **bukan** lepas Rust total
> dan bukan seluruh Tahap 3 selesai. Bukti baru VM/Wine/qemu;
> HP ARM64 dan PC Windows sungguhan, dan ffmpeg Windows
> sungguhan untuk v0.7.0 belum terbukti.

19 Desember 2026. Rilis Tahap 3B di atas v0.6.0, atas pilihan
pemilik melanjutkan Tahap 3 pustaka pindah per modul.

## Yang benar-benar pindah

Baseline API tidak berubah: `proses` 23 deklarasi (19 baseline
v0.1.3 + 4 API jalur v0.1.5) dan `media` 15 deklarasi. Nama publik
utama dan shim lama sama persis: `sistem.*` tanpa awalan proses,
`sistem.wektu_*` tanggal Tahap 3A, shim `proses.*`, `media.*`
dengan nama baku, dan shim `gambar_swara.*` dengan nama lama
(`info`, `durasi`, `jenis`, `owahi_format`, `potong_audio`,
`potong_video`, `ekstrak_audio`).

| Bagian | Deklarasi satu sumber kebenaran | Logika backend asli |
|---|---|---|
| Sistem/proses | `pustaka/lawas/proses.jowo` (`njero _proses`, 23 deklarasi) | `pustaka/sistem/asli.jowo` fungsi `sis_*` |
| Media | `pustaka/media/utama.jowo` (`njero _media`, 15 deklarasi) | `pustaka/media/asli.jowo` fungsi `med_*` |

- Tabel statis Rust untuk `proses` dan `media` di `src/pustaka.rs`
  dihapus; registry API dibangun dari blok `njero` di berkas
  `.jowo` di atas. Suite `uji/njero_e2e.py` membandingkan
  deklarasi itu persis dengan baseline beku v0.1.3 (+ 4 API jalur
  proses v0.1.5 yang disebut eksplisit).
- `pustaka/sistem/asli.jowo` kini 1.620 baris: 645 baris pertama
  logika tanggal Tahap 3A, sisanya logika sistem/proses Tahap 3B
  (57 deklarasi `sis_*`). `pustaka/media/asli.jowo` 642 baris
  (38 deklarasi `med_*`). Keduanya logika Jowo nyata, bukan
  facade: validasi dan bunyi galat, pembangunan kandidat PATH,
  proses sinkron dan latar, jalur mutlak/kanonik/padha Linux dan
  Windows, lingkungan aman, pengurutan isi folder, urai keluaran
  ffprobe, aturan jenis gambar/audio/video, validasi media,
  berkas sementara sefolder, dan semua operasi ffmpeg.
- Kompiler memuat `sistem/asli.jowo` untuk `sistem`/`proses`, dan
  `sistem/asli.jowo` + `media/asli.jowo` untuk
  `media`/`gambar_swara`, dari folder `pustaka/` satu versi hanya
  bila program memakai extension terkait. Berkas hilang gagal
  jelas menyebut jalurnya, bukan fallback diam-diam. Isi berkas
  ikut kunci cache.
- Jalur backend asli tidak memakai `native/proses.rs` atau
  `native/media.rs`. Backend Rust tetap memakai kedua runtime
  native itu dengan perilaku lama, jadi tidak ada fitur yang
  turun demi migrasi.
- Proses backend asli tanpa shell di Linux x86_64/aarch64 dan PE
  Windows: argumen spasi/Unicode/petik/metacharacter tetap satu
  argumen, stdin/stdout/stderr lewat pipa, cwd dan PATH mengikuti
  kontrak backend Rust, `wates_detik` 1..3600 detik,
  `wates_bita` 1024..16 MiB per aliran, output tetap dikuras
  sesudah batas tercapai, timeout membunuh grup proses Linux/
  Job Object Windows termasuk anak-cucu, dan hasil terakhir
  `weton_pungkasan`/`galat_pungkasan`/`kapotong_pungkasan` sama.
  Timeout tidak menambahkan pesan ke `galat_pungkasan`; kode `-2`
  adalah tandanya, persis backend Rust.
- Proses latar 7 API ikut pindah, bukan pengecualian:
  `lakokake_latar`, `priksa_latar`, `weton_latar`, `galat_latar`,
  `kapotong_latar`, `pateni_latar`, `busak_latar`. Maksimum 16
  pekerjaan per thread, keluaran kumulatif sejak awal, kode
  `-3` berjalan, `-2` timeout, `-4` dimatikan pengguna, `-1`
  tidak dikenal, selain itu kode keluar. Timeout baru ditindak
  saat priksa/weton/galat/kapotong dipanggil, tanpa thread
  penjaga. `busak_latar` menolak pekerjaan yang masih berjalan.
- Windows: `.exe`/`.com` dijalankan langsung tanpa shell;
  `.bat`/`.cmd` yang ditulis eksplisit berjalan lewat `cmd.exe`
  dengan argumen berbahaya ditolak; `golek_program` mencoba
  `.exe`/`.com` menurut PATHEXT dan tidak pernah menebak
  `.bat`/`.cmd`. Anak dibuat suspended lalu dimasukkan ke Job
  Object `KILL_ON_JOB_CLOSE` sebelum dijalankan, sehingga tidak
  ada jendela balapan anak-cucu lolos.
- Jalur dan lingkungan: `dalan_mutlak` tekstual termasuk drive,
  UNC, dan verbatim Windows; `dalan_kanonik` membuka symlink/
  junction dan mencopot awalan verbatim; `dalan_padha` tekstual
  dan tidak peka huruf di Windows. Lingkungan aman menolak nama
  tidak sah, nilai rusak, dan tidak membocorkan nilai rahasia ke
  pesan galat. `isi_wadhah` folder dulu berakhiri `/`, urut nama,
  symlink ke folder dihitung folder, maksimum 2.000 sesudah
  pengurutan, nama non-UTF-8 dilewati.
- Media backend asli memanggil ffmpeg/ffprobe eksternal tanpa
  shell dengan validasi jalur/argumen/batas yang sama seperti
  backend Rust. ffmpeg tidak dibundel. Bila ffmpeg tidak ada,
  `kasedhiya()` salah, keterangan kosong/nol, dan operasi berkas
  mengembalikan galat jelas sesuai kontrak. Output ditulis ke
  berkas sementara sefolder dengan ekstensi dipertahankan, lalu
  diganti nama hanya bila ffmpeg sukses dan hasil tidak kosong;
  input/output sama termasuk lewat symlink ditolak dan output
  lama tidak dirusak kegagalan.

Yang masih primitif OS, dinyatakan jujur: spawn proses dan pipa
stdin/stdout/stderr, grup proses/Job Object, cwd/folder binari,
akses executable, isi folder mentah, readlink/final-path,
mkdir/rename/unlink, pemindaian environment mentah, pesan galat
OS, jam monoton, dan pid. Primitif itu kecil, aman, terdokumentasi
di runtime, dan tidak membuka unsafe bebas ke kode pengguna.
Kompiler Jowo sendiri tetap Rust.

Dua bug lama ikut diperbaiki karena Tahap 3B menyentuh jalurnya:
envp aarch64 backend asli sebelumnya salah alamat sehingga
`lingkungan`/`sakubeng` bisa crash di qemu/ARM64, dan
`O_DIRECTORY` aarch64 berbeda dari x86_64 sehingga isi folder
bisa kosong. Keduanya kini benar dan teruji qemu-aarch64.

## Yang belum pindah

Tahap 3 adalah multi-rilis. Modul berikutnya yang belum pindah,
sesuai urutan rencana:

1. web/HTTP/TCP;
2. layanan (OpenSSL, SQLite, Argon2, libpq);
3. GUI/WebKitGTK di Linux;
4. GUI/WebView2 di Windows.

Kompiler Jowo sendiri masih ditulis Rust, backend Rust tetap
bawaan fitur penuh, dan belum ada self-hosting/bootstrap. Jangan
membaca rilis ini sebagai “Jowo sudah lepas Rust total”.

## Contoh baru

`contoh/tahap3b_sistem_media/utama.jowo` deterministik dan tidak
menulis berkas: proses sinkron tanpa shell, proses latar yang
dipriksa sampai selesai, jalur padha, lingkungan aman, dan
pemeriksaan media. Contoh tidak membutuhkan ffmpeg, jadi tetap
selesai di Windows yang belum punya ffmpeg; baris terakhirnya
`HASIL: LULUS`. Nilai `ing Windows` dan `media kasedhiya` memang
dapat berbeda menurut platform dan apakah ffmpeg terpasang.

```bash
jowo contoh/tahap3b_sistem_media/utama.jowo
jowo --backend=asli -o tahap3b contoh/tahap3b_sistem_media/utama.jowo
./tahap3b
jowo --backend=asli --target x86_64-pc-windows-gnu -o tahap3b.exe contoh/tahap3b_sistem_media/utama.jowo
```

## Regresi baru dan bukti pengujian

- `uji/tahap3b_e2e.py`: **14/14 lulus, 0 gagal, 0 dilewati** di VM.
  Program yang sama dikompile backend Rust lawan backend asli dan
  stdout/stderr/kode keluar dibandingkan persis untuk proses
  dasar (argumen spasi/Unicode/metacharacter, stdin, cwd, PATH,
  program hilang, batas tidak sah, sinyal), batas output dan
  timeout termasuk anak-cucu, proses latar selesai/timeout/
  pateni/busak/maksimum 16, jalur mutlak/kanonik/padha, isi
  folder termasuk symlink, lingkungan aman, media
  info/ukuran/durasi/jenis dan operasi gambar/audio/video dengan
  fixture kecil deterministik dari ffmpeg setempat, input/output
  sama lewat symlink, dan jalur tanpa ffmpeg. Backend asli
  dikompile dengan jebakan `rustc`/`cc`/`gcc`/`clang`/`as`/`ld`.
  Contoh Tahap 3B juga lulus PE di Wine dan aarch64 di qemu;
  logika pemanggilan media PE diuji dengan program pengganti
  `ffmpeg.exe`/`ffprobe.exe` dari sumber Jowo, **bukan** ffmpeg
  Windows sungguhan. Berkas `sistem/asli.jowo`/`media/asli.jowo`
  yang hilang gagal jelas menyebut jalurnya.
- `uji/struktur_pustaka_e2e.py`: **43/43 lulus** (pohon pustaka
  persis 31 berkas `.jowo`, rapikake/peling semua berkas bersih).
- `uji/njero_e2e.py`: **44/44 lulus**, termasuk deklarasi
  proses/media persis baseline v0.1.3.
- `uji/modul_ringkas_e2e.py`: **30/30 lulus**.
- `uji/backend_asli_e2e.py`: **47 lulus, 0 gagal**;
  `uji/backend_pe_e2e.py`: **47 lulus, 0 gagal** di Wine;
  `uji/windows_proses_e2e.py`: **49/49 lulus**.
- `uji/hansip_e2e.py`: **69/69 lulus**;
  `uji/modul_e2e.py`: **40/40 lulus**;
  `uji/typeck_e2e.py`: **94/94 lulus**;
  `uji/serbaguna_e2e.py` dan `uji/gawan_e2e.py`: lulus.
- `cargo test --release`: **12/12 lulus**.

Ini bukan regresi penuh semua suite. Bukti di atas adalah
VM/Wine/qemu-aarch64, **bukan** HP Redmi A5 dan PC Windows
sungguhan, atau ffmpeg Windows sungguhan untuk v0.7.0. Di qemu
aarch64, `sh` host x86_64 tidak bisa diexec dari tamu aarch64,
jadi contoh di qemu membuktikan jalur sistem/media dan marker
`HASIL: LULUS`, bukan proses `sh` ARM64 sungguhan; itu menunggu
uji HP.

## Paket penuh v0.7.0

Paket v0.6.0 tidak ditimpa. Rilis penuh v0.7.0 setara pola v0.6.0:
uji Windows satu klik, Windows AMD64, Linux x86_64, aarch64,
`.deb` ARM64 dan source terpisah, skrip pasang/uji 0.7.0, SHA256,
dan dokumentasi Indonesia. Folder `pustaka/` wajib satu versi
dengan binari `jowo`/`jowo.exe`; jangan mencampur pustaka v0.6.0
dengan binari v0.7.0 karena logika Tahap 3B ada di
`pustaka/sistem/asli.jowo` dan `pustaka/media/asli.jowo`.

Cara uji pengguna:

`UJI-JOWO.bat`. Hasil diharapkan `HASIL: LULUS`, termasuk kompile
dan jalan contoh Tahap 3B backend asli. Media di Windows akan
melaporkan ffmpeg tidak ada bila memang belum terpasang; itu
bukan kegagalan contoh.

HP Linux ARM64, `.deb` dan skrip pasang dalam satu folder:

```bash
bash pasang-jowo-0.7.0.sh
bash uji-jowo-0.7.0.sh
```

Skrip pasang/uji versi lama hanya untuk versinya sendiri; jangan
memakai skrip 0.6.0 untuk paket 0.7.0.
