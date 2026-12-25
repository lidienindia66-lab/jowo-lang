# Referensi perintah `jowo` dan `jowo-ngarep` (v0.43.0)

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


Semua perintah dan flag CLI Jowo, dijelaskan satu per satu
dalam bahasa Indonesia: kapan dipakai, sintaks, contoh nyata,
keluaran, kode keluar, dan batasnya. Teks bantuan bawaan
(`jowo --help` dan kawan-kawan) masih berbahasa Jawa; dokumen
ini padanan penjelasannya. Sintaks perintah, nama flag, dan
pesan keluaran tetap seperti aslinya.

Di Windows perintahnya `.\jowo.exe` dari folder hasil
ekstrak paket (jaga `jowo.exe`, `jowo-editor.exe`, folder
`pustaka/`, dan folder `aset/` IDE tetap bersama satu versi). Contoh di bawah memakai
bentuk Linux `jowo`; di Windows ganti awalnya menjadi
`.\jowo.exe` dan pemisah jalur menjadi `\`.

Sejak **v0.14.0 Tahap 4D** binari utama **`jowo`** sendiri
dibangun oleh kompiler Jowo: CLI, REPL, proyek, `rapikake`,
`peling`, dan ikon ditulis Jowo (delapan berkas baru 6.250
baris; seluruh `kompiler/*.jowo` 22 berkas, 37.022 baris), dan
**backend bawaan adalah backend asli** — jalur mandiri tanpa
rustc/cc/as/ld. Sejak v0.34.0 backend asli satu-satunya
backend; `--backend=asli` tetap diterima, sedangkan flag lama
`--backend=rust`/`--rust` adalah galat migrasi (hapus flag
itu). Tidak ada `jowo-rust` di paket. Binari pendamping **`jowo-ngarep`**
tetap ada untuk `priksa`/`kompile` (juga sebagai subperintah
`jowo priksa`/`jowo kompile`). Paket rilis v0.19.0 pola v0.15.1
tanpa hex editor (paket/skrip v0.18.4 dan lebih lama jangan
dipakai untuk v0.19.0; `.deb` dan source terpisah, zip
berversi, source IDE zip tersendiri, `aset/` IDE di samping
binari editor); `jowo --version` dan `jowo-ngarep --version`
sama-sama melaporkan 0.20.0. Yang baru di v0.20.0: 17 kata cadangan aktif kontekstual (bab [23-tujuh-belas-kata-v0200.md](23-tujuh-belas-kata-v0200.md)), manifest `jowo.proyek` memakai `versi` dan dependensi lokal `paket.<nama> = jalur@syarat`, dan perintah `jowo kunci` menulis/memvalidasi `jowo.kunci` tanpa registry internet. Sebelumnya v0.19.2: optimasi para/sisa pambagi konstanta tanpa idiv/sdiv/udiv (pangkat dua bias+geser/mask, lainnya magic multiplication; semantik negatif/trap persis, pambagi variabel jalur aman) dan frasa Hansip "lagi dienggo" ([CATATAN-JOWO-0.19.2.md](../CATATAN-JOWO-0.19.2.md)); perintah CLI tidak berubah. Yang baru di v0.19.1: performa IDE (JSON jembatan trapan linear, Otomatis cerdas memilih Native di proot/HP/RAM kecil, dialog Bantuan responsif; [CATATAN-JOWO-0.19.1.md](../CATATAN-JOWO-0.19.1.md)); perintah CLI tidak berubah. Yang baru di v0.19.0: IDE Hitam
Perak (HTML/CSS `trapan` utama + native cadangan, mode
Otomatis|HTML/CSS|Native dan 5 tema bawaan Hitam Perak dari
satu button Tema tersimpan berlaku sesudah restart, tanpa
minimap, target Bangun Linux aarch64/Linux x86_64/Windows
x86_64 terlihat+tersimpan+nama hasil berakhiran target, Jalan
hanya mesin saat ini; bab [17-editor.md](17-editor.md)),
`gui` + `trapan` di Windows sah berurutan satu putaran pesan
(`gui` + `webview2` dan `trapan` + `webview2` tetap ditolak),
dan target bawaan `jowo kompile` kini mesin saat ini (host).
Sebelumnya v0.18.4 `mandheg`/`terusake` kontekstual, v0.18.3
contoh 57 kata khusus, v0.18.2 perombakan IDE kaca teal glossy
(riwayat, digantikan Hitam Perak), dan yang baru di v0.18.0
adalah modul `trapan`
(aplikasi desktop HTML/CSS/JS lintas platform, 13 upomo;
bab [22-trapan-lintas-platform.md](22-trapan-lintas-platform.md))
— perintah CLI-nya sendiri tidak berubah, contohnya
`jowo uji/fixtures/contoh-lama/absensi_desktop/utama.jowo -o uji/fixtures/contoh-lama/absensi_desktop/absensi_desktop`
di Linux dan bentuk `.exe` yang sama di Windows. Rincian
trapan v0.18.0 di
[CATATAN-JOWO-0.18.0.md](../CATATAN-JOWO-0.18.0.md), riwayat
IDE v0.18.2 di [CATATAN-JOWO-0.18.2.md](../CATATAN-JOWO-0.18.2.md),
dan IDE Hitam Perak v0.19.0 di
[CATATAN-JOWO-0.19.0.md](../CATATAN-JOWO-0.19.0.md); riwayat
Hansip lifetime/MIR, closure/async, drop/interior, dan dead
stripping v0.17.0 di
[CATATAN-JOWO-0.17.0.md](../CATATAN-JOWO-0.17.0.md) dan
[PROFIL-HANSIP-OPTIMASI-0.17.0.md](../PROFIL-HANSIP-OPTIMASI-0.17.0.md);
riwayat optimasi v0.16.0 di
[CATATAN-JOWO-0.16.0.md](../CATATAN-JOWO-0.16.0.md) dan
[PROFIL-OPTIMASI-0.16.0.md](../PROFIL-OPTIMASI-0.16.0.md),
patch editor aarch64 v0.15.1 di
[CATATAN-JOWO-0.15.1.md](../CATATAN-JOWO-0.15.1.md), dan
optimasi v0.15.0 di
[CATATAN-JOWO-0.15.0.md](../CATATAN-JOWO-0.15.0.md) dan
[PROFIL-OPTIMASI-0.15.0.md](../PROFIL-OPTIMASI-0.15.0.md).

## Ringkasan semua perintah

| Perintah | Guna |
|---|---|
| `jowo <berkas.jowo> [argumen...]` | Menjalankan program langsung |
| `jowo -c 'kode' [argumen...]` | Menjalankan kode dari baris perintah |
| `jowo - [argumen...]` | Menjalankan program dari stdin |
| `jowo` | REPL di terminal; stdin pipa = program dari stdin |
| `jowo -i` / `jowo --repl` | REPL walau stdin bukan terminal |
| `jowo run <berkas.jowo> [argumen...]` | Bentuk lama, sama seperti tanpa `run` |
| `jowo <berkas.jowo> -o <nama>` | Mengompile menjadi binari |
| `jowo --rust <berkas.jowo>` | Galat migrasi v0.34.0: flag lama, hapus flag itu (dulu menampilkan kode Rust) |
| `jowo --target <triple> <berkas.jowo> [-o <nama>]` | Mengompile untuk arsitektur lain |
| `--backend=asli` | Menegaskan backend asli (satu-satunya backend; boleh tidak ditulis). `--backend=rust` galat migrasi |
| `--ikon <ikon.png>` | Ikon aplikasi (butuh `-o`) |
| `jowo anyar <nama>` | Membuat proyek baru |
| `jowo bangun [berkas.jowo] [--target <triple>] [-o <binari>]` | Mengompile berkas `.jowo` di folder mana pun tanpa proyek (hasil di samping berkas), proyek `jowo.proyek` ke `asil/<nama>`, atau proyek Laras ke `asil/` |
| `jowo lakokake [--backend=asli] [-- <argumen>...]` | Membangun lalu menjalankan proyek |
| `jowo uji [--backend=asli]` | Mengompile + menjalankan semua `uji/*.jowo` |
| `jowo kunci` | Menulis `jowo.kunci` dari dependensi `paket.*` di `jowo.proyek` (lokal dan registry) dan memvalidasi versi + hash terkunci |
| `jowo paket tambah/hapus/pasang/daftar/terbit` | Dependensi paket lokal dan registry direktori/HTTP statis; panduan [31-inkremental-lsp-registry.md](31-inkremental-lsp-registry.md) |
| `jowo lsp` | Server Language Server Protocol lewat stdio: diagnostik Hansip, completion, hover, definisi |
| `jowo laras gawe/mlaku/bangun/priksa/uji/migrasi/seed/kerja/jadwal` | Framework Laras v0.24.0: buat proyek, generator, jalan dev, bangun binari produksi, priksa, uji, migrasi/seed/antrean/scheduler; panduan 27-laras.md |
| `jowo layani [folder] [--dev\|--produksi] [--alamat A] [--port N] [--worker N] [--konfig berkas] [--tanpa-cache] [--priksa]` | Melayani situs skrip v0.23.0 (berkas-kaca `.jowo`, cithakan, sesi/CSRF/unggahan); `--priksa` memeriksa tanpa melayani |
| `jowo hansip [berkas.jowo \| -]` | Memeriksa kode tanpa mengompile |
| `jowo rapikake [--priksa \| --cithak] <berkas.jowo>...` | Formatter kode |
| `jowo peling [--kenceng] <berkas.jowo>...` | Linter J001–J010 |
| `jowo --tanpa-cache <berkas.jowo>` | Tanpa membaca/menulis cache kompile |
| `jowo --resikake-cache` | Menghapus semua cache kompile |
| `jowo --version` / `jowo -v` | Menampilkan versi |
| `jowo --help` / `jowo -h` | Bantuan bawaan |
| `jowo-editor [berkas.jowo]` | Editor Jowo (Linux; Windows `jowo-editor.exe`) |
| `jowo-ngarep priksa <berkas.jowo> [--ringkes\|--ast\|--token] [--siji-berkas] [--sintaks]` | Memeriksa program penuh dengan pemeriksa Jowo; `--sintaks` front-end saja |
| `jowo-ngarep kompile <berkas.jowo> [-o <metu>] [--target <target>] [--ikon <ikon.png>]` | Mengompile dengan backend Jowo menjadi ELF/PE tanpa toolchain eksternal; tanpa `--target` targetnya mesin saat ini/host sejak v0.19.0 (Windows PE x86_64, Linux aarch64 ELF aarch64, Linux x86_64 ELF x86_64); `--target` hanya cross-compile |
| `jowo-ngarep --help` / `jowo-ngarep --version` | Bantuan/versi `jowo-ngarep` (0.20.0) |

Kode keluar umum: `0` berarti berhasil. `1` berarti galat —
kode ditolak Hansip, berkas tidak ketemu, target/backend tidak
didukung, atau program yang dijalankan keluar dengan kode 1.
Program hasil kompile yang mengalami galat runtime keluar
dengan kode `101` dan pesan bahasa Jawa ke stderr. Kode keluar
program yang dijalankan langsung diteruskan apa adanya.

Semua jalan kompile melewati Hansip dulu. Kode yang ditolak
diawali `Bosok! Kode mu bosok!` dengan tempat, sebab
(`Sebabe:`), dan cara memperbaiki (`Ndandani:`). Galat
lingkungan (berkas hilang, target salah)
bukan "Bosok".

---

## Menjalankan program langsung

### `jowo <berkas.jowo> [argumen...]`

Kapan dipakai: menjalankan program tanpa membuat binari
sendiri. Di belakang layar program dikompile lalu di-cache;
menjalankan kedua kalinya lebih cepat. Ini kompiler, bukan
interpreter.

```bash
jowo --backend=asli halo.jowo
jowo halo.jowo
```

- Kedua bentuk backend asli (satu-satunya backend, tanpa
  rustc). Flag lama `--backend=rust` memberi galat migrasi.

Keluaran untuk `halo.jowo` contoh bab 01:

```text
Sugeng rawuh, donya!
Halo, Arin
10 + 32 = 42
```

Argumen sesudah berkas diteruskan ke program dan dibaca dengan
`cacah_argumen()` serta `argumen(i)` (indeks dari 0, tanpa nama
program):

```bash
jowo --backend=asli argumen.jowo halo
```

untuk program yang mencetak keduanya, keluarannya
`cacah argumen: 1` dan `argumen kapisan: halo`.

Pengecualian: sesudah berkas, `-o`, `--target`,
`--ikon`, dan `--backend` yang **pertama** dibaca sebagai flag
kompile, bukan argumen program. Untuk meneruskan argumen yang
mirip flag, pakai `--`:

```bash
jowo halo.jowo -- -o x
```

Di sini `-o` dan `x` adalah argumen program.

Berkas tidak ketemu adalah galat lingkungan, kode keluar 1:

```text
jowo: ora bisa maca 'ora-ana.jowo': No such file or directory (os error 2)
```

### `jowo run <berkas.jowo> [argumen...]`

Bentuk lama dari perintah di atas, hasil dan flagnya sama:

```bash
jowo run --backend=asli halo.jowo
```

### `jowo -c 'kode' [argumen...]`

Kapan dipakai: mencoba potongan kode kecil tanpa membuat
berkas.

```bash
jowo -c 'nulis 1 + 2'
```

Keluaran: `3`. Argumen sesudah kode diteruskan ke program:
`jowo -c 'nulis argumen(0)' halo` mencetak `halo`. Kode `-c`
tetap melewati Hansip dan dikompile seperti program biasa
(backend asli tanpa rustc; flag lama `--backend=rust` galat migrasi).

### `jowo - [argumen...]` dan stdin pipa

Kapan dipakai: program datang dari pipa/berkas lain.

```bash
printf 'nulis "saka stdin"\n' | jowo -
printf 'nulis "pipa"\n' | jowo
```

Keduanya mencetak tulisan programnya. Perhatian: pada
`jowo -`, stdin habis dipakai programnya, jadi program tidak
bisa lagi membaca masukan pengguna dari stdin. Tanpa argumen
dan stdin berupa pipa, `jowo` membaca program dari stdin;
tanpa argumen dan stdin terminal, `jowo` membuka REPL.

---

## REPL

### `jowo` (di terminal), `jowo -i`, `jowo --repl`

Kapan dipakai: mencoba kode sebaris-sebaris secara interaktif.
`-i`/`--repl` memaksa REPL walau stdin bukan terminal.

```bash
jowo -i
```

Tampilan awalnya:

```text
jowo 0.20.0 — REPL basa Jowo
Ketik kode Jowo; pitulung kanggo pitulung, metu utawa Ctrl-D kanggo metu.
Saben masukan dikompile dhisik (iki kompiler, dudu interpreter), mula bisa ngenteni sedhela.
jowo>
```

Yang bisa diketik:

| Masukan | Arti |
|---|---|
| `iki x = 20` | Variabel tersimpan di sesi |
| `x + 22` | Ekspresi telanjang; hasilnya ditampilkan (`42`) |
| `nulis "halo", x` | Pernyataan biasa |
| `upomo tikel(n: utuh) -> utuh:` lalu baris menjorok, baris kosong mengakhiri blok | Definisi fungsi |
| `yen` / `nalika` / `kanggo` / `cocogake` / `wangun` / `pamilih` / `nganggo` | Sama seperti di berkas `.jowo` |
| `pitulung` | Bantuan REPL |
| `wiwit_maneh` | Mengosongkan sesi (variabel dan definisi hilang) |
| `metu` atau Ctrl-D | Keluar dari REPL (kode keluar 0) |
| Ctrl-C | Membatalkan baris, atau program yang sedang jalan |

Cara kerja yang jujur: setiap masukan dikompile ulang sebagai
program utuh (keadaan sesi + masukan baru) lewat kompiler yang
sama, jadi bisa menunggu sebentar — ini kompiler, bukan
interpreter. Pernyataan `nulis` lama tidak diulang, tetapi efek
samping di dalam `iki`/penetapan/blok yang tersimpan (membaca
atau menulis berkas, tidur) berulang setiap masukan, `takon()`
mendapat stdin kosong, dan sambungan/jendela tidak hidup
melewati masukan. Masukan yang galat atau panik tidak disimpan;
sesi tetap hidup dan pesan Hansipnya ditampilkan. REPL
backend asli tanpa rustc; flag lama `--backend=rust` galat
migrasi.

---

## Mengompile menjadi binari

### `jowo <berkas.jowo> -o <nama>`

Kapan dipakai: membuat program jadi yang bisa dijalankan tanpa
kompiler Jowo.

```bash
jowo --backend=asli halo.jowo -o halo
./halo
```

Keluaran perintah pertama:
`jowo: 'halo.jowo' -> binari 'halo'`. Arti flag: `-o halo`
memberi nama binari `halo`. Di Windows `-o halo` menjadi
`halo.exe`. Tanpa flag backend, backendnya asli bawaan
(jalur mandiri tanpa rustc); flag lama `--backend=rust`
galat migrasi.

### `--backend=asli` (dan galat migrasi flag lama)

Kapan dipakai: menegaskan backend asli. Boleh ditulis sebelum
atau sesudah berkas; bentuk `--backend asli` (spasi) juga
diterima. Tanpa flag pun backend asli yang jalan, karena
sejak v0.34.0 hanya itu backend-nya.

```bash
jowo --backend=asli halo.jowo -o halo
jowo --backend=asli halo.jowo
jowo halo.jowo
```

- Backend asli menulis ELF Linux x86_64/aarch64 dan PE32+
  Windows x86_64 (`.exe`) sendiri, tanpa rustc, compiler C,
  assembler, atau linker. Termasuk inti bahasa, runtime, FFI
  C-ABI/DLL, modul pustaka, async inti
  `bebarengan`/`ngenteni`, dan `dinamis` (disamakan ke backend
  asli di v0.34.0).
- `--backend=rust`, `--rust`, dan `backend = rust` di
  `jowo.proyek` adalah **galat migrasi**: perintah berhenti
  dengan pesan jelas yang menyuruh menghapus flag/baris itu.
  Tidak ada `jowo-rust`, rustc, Cargo, atau berkas `.rs` di
  paket/source v0.34.0.
- Ulir sungguhan dihapus di v0.34.0 berlabel migrasi: ganti
  pola ulir lama dengan async inti `bebarengan`/`ngenteni`
  (bab 28).
- Target hanya Linux x86_64, Linux aarch64, dan Windows
  x86_64; target lain ditolak jelas. Modul di platform yang
  salah (`webkit` di Windows, `webview2` di Linux,
  `gui`+`webview2`, Argon2id/PostgreSQL Windows pada
  `layanan`, FFI `.so` di Windows dan `.dll` di Linux) juga
  ditolak jelas tanpa binari setengah jadi.

Nama backend yang salah juga ditolak, kode keluar 1:
`jowo: backend 'aneh' ora dikenal: ...`.

Di Windows, `--backend=asli` tanpa `--target` memilih
PE `.exe`:

```powershell
.\jowo.exe --backend=asli halo.jowo -o halo
.\halo.exe
```

DLL pengguna untuk FFI ditaruh di samping `.exe` (folder
aplikasi) atau System32; folder kerja tidak dicari diam-diam.

### `--target <triple>`

Kapan dipakai: mengompile untuk arsitektur/sistem lain dari
mesin ini (cross-compile). Tanpa `--target`, target bawaan
`jowo kompile` sejak v0.19.0 adalah **mesin saat ini (host)**:
Linux aarch64 → ELF aarch64, Linux x86_64 → ELF x86_64,
Windows → PE x86_64. `--target` hanya untuk target
lain, termasuk cross-compile dari Ubuntu ARM64 di HP ke
Windows x86_64 lalu `.exe`-nya dicoba di Windows.

```bash
jowo --backend=asli --target x86_64-pc-windows-gnu halo.jowo -o halo
```

Hasilnya `halo.exe` PE32+ x86_64, dibuat dari Linux tanpa
rustc. Target backend asli: Linux x86_64
(`x86_64-unknown-linux-gnu`), Linux aarch64
(`aarch64-unknown-linux-gnu`), dan Windows x86_64
(`x86_64-pc-windows-gnu`) — tiga target yang sama dengan
pilihan target Bangun di IDE (bab 17), di sana nama hasil
diberi akhiran target dan Jalan tetap mesin saat ini. Modul
per target: `webkit` khusus Linux (ditolak di Windows),
`webview2` khusus Windows butuh WebView2 Runtime +
`WebView2Loader.dll` di samping `.exe` (tidak jalan tanpa Runtime itu), `trapan` Linux butuh WebKitGTK dan Windows butuh
Runtime+loader yang sama, `gui` GTK3 Linux/Win32 Windows,
`gui` + `trapan` Windows boleh berurutan satu putaran pesan
sejak v0.19.0 sedangkan `gui` + `webview2` dan
`trapan` + `webview2` tetap ditolak, Argon2id/PostgreSQL
Windows pada `layanan` ditolak jelas.

Target di luar tiga itu (misalnya macOS, Android, Windows
ARM64/MSVC/32-bit, atau triple musl khusus) ditolak jelas di
v0.34.0; tidak ada backend lain untuk target tersebut.
Binari ARM64 tidak berjalan di PC x86_64 dan sebaliknya;
kode `.jowo` yang sama cukup dikompile ulang untuk targetnya.

### `--rust` (galat migrasi)

Flag lama ini dulu menampilkan kode Rust hasil generate.
Sejak v0.34.0 ia memberi galat migrasi: hapus `--rust` dari
perintahmu. Tidak ada kode Rust yang dibuat lagi.

### `--ikon <ikon.png>`

Kapan dipakai: memberi ikon aplikasi. Butuh `-o`.

```bash
jowo halo.jowo -o halo --ikon ikon.png
```

- Ikon harus PNG, 16–1024 piksel per sisi, paling besar 2 MiB.
- Linux: ikon berkas ELF/launcher `.desktop` backend asli
  belum didukung; jangan memakai flag lama untuk itu.
  Untuk ikon Windows pakai target Windows di bawah.
- Di proyek: kunci `ikon = ikon.png` di `jowo.proyek` (PNG di
  dalam proyek, tidak bisa digabung target).

---

## Proyek

Berkas `.jowo` bisa dikompile di folder mana pun tanpa
proyek. `jowo.proyek` hanya konfigurasi opsional untuk
program yang tumbuh besar; perintah proyek tanpa nama berkas
dijalankan dari folder yang berisi `jowo.proyek`, kecuali
`anyar` yang membuat foldernya.

### `jowo anyar <nama>`

Kapan dipakai: memulai proyek baru.

```bash
jowo anyar toko-sari
cd toko-sari
```

Keluaran:

```text
jowo: proyek 'toko-sari' wis digawe
  cd toko-sari
  jowo lakokake
```

Isi proyek: `jowo.proyek`, `utama.jowo` (mencetak
`Sugeng rawuh saka toko-sari!`), dan `uji/tuladha.jowo`.
Nama proyek 1–64 aksara, diawali huruf atau `_`, isinya huruf,
angka, `-`, atau `_` (tanpa `/`, `..`, atau spasi). Folder
yang sudah ada tidak ditimpa; perintah gagal kode keluar 1.

### `jowo bangun [berkas.jowo] [--target <triple>] [-o <binari>]`

Kapan dipakai: mengompile berkas, proyek, atau aplikasi
Laras. Berkas `.jowo` tidak butuh proyek:

```bash
jowo bangun program.jowo
jowo bangun /jalur/program.jowo --target aarch64-unknown-linux-gnu
jowo bangun program.jowo -o hasilku
```

Hasil bawaan berkas lepas ditulis di samping berkasnya,
dengan nama berkas tanpa `.jowo` (target Windows menjadi
`.exe`). Impor relatif dicari dari folder berkas itu, dan
pustaka bawaan tetap ditemukan dari binari `jowo`-nya.

Di folder proyek `jowo.proyek`, `jowo bangun` tanpa nama
berkas mengompile proyek menjadi `asil/<nama>` (Windows
`asil\<nama>.exe`). Di proyek Laras, `jowo bangun`,
`jowo bangun inti.jowo`, dan dari subfoldernya diteruskan
menjadi `jowo laras bangun <akar proyek>`: semua template
`.cithakan` dikompile lebih dulu dan binari aplikasi utuh
masuk `asil/`. Perintah yang paling jelas untuk Laras tetap
`jowo laras bangun`.

Keluaran menyebut jalur binari persisnya, misalnya
`jowo: 'program.jowo' -> binari '/jalur/program'`. `--target`
di baris perintah mengalahkan `target` di berkas proyek.

### `jowo lakokake [--backend=asli] [-- <argumen>...]`

Kapan dipakai: membangun lalu langsung menjalankan proyek.

```bash
jowo lakokake --backend=asli
jowo lakokake --backend=asli -- halo
```

Bentuk kedua meneruskan `halo` sebagai argumen program.
Keluaran: baris bangun lalu keluaran program. Kode keluar
mengikuti programnya.

### `jowo uji [--backend=asli]`

Kapan dipakai: menjalankan semua uji proyek.

```bash
jowo uji --backend=asli
```

Keluaran untuk proyek baru:

```text
lulus  uji/tuladha.jowo
uji: 1 lulus, 0 gagal (saka 1)
```

Uji adalah program `.jowo` biasa di folder `uji/`: lulus bila
kode keluar 0, gagal bila bukan 0 (misalnya `metu(1)` sesudah
`nulis_galat(...)`). Uji selalu dibangun tanpa ikon.

### Berkas `jowo.proyek`

Teks biasa, satu `kunci = nilai` per baris, komentar diawali
`#`:

```text
jeneng = toko-sari
utama = utama.jowo
```

| Kunci | Arti |
|---|---|
| `jeneng` | Wajib. Nama binari di `asil/` |
| `utama` | Berkas utama, bawaan `utama.jowo`. Jalur relatif `.jowo` di dalam proyek, tanpa `..` |
| `target` | Target kompile, misalnya `aarch64-unknown-linux-musl` |
| `ikon` | PNG relatif di dalam proyek; tidak bisa digabung target |
| `backend` | Backend proyek: hanya `asli` (boleh tidak ditulis); `rust` galat migrasi |

Kunci yang tidak dikenal ditolak dengan menyebut barisnya.
Berkas proyek lama `wojo.proyek`/`jawa.proyek`/`jawac.proyek`
ditolak jelas — migrasikan dengan `piranti/migrasi-jowo.py`.
Berkas `.jawa` lama juga ditolak jelas dengan alat migrasi
yang aman. Bila `jowo.proyek` tidak ada, `jowo bangun`
tanpa nama berkas gagal dengan pesan yang menyebut jalan
keluarnya: sebut berkasnya (`jowo bangun program.jowo`,
tanpa proyek bisa) atau buat proyek dengan `jowo anyar`.
Perintah proyek lain (`lakokake`, `uji`, `kunci`) tetap
butuh folder proyek.

---

## Hansip

### `jowo hansip <berkas.jowo>`

Kapan dipakai: memeriksa kode saja — sintaks, modul/impor,
nama, tipe, memori, plus peringatan bocor — tanpa rustc, tanpa
binari, tanpa cache.

```bash
jowo hansip halo.jowo
```

Keluaran bila aman (kode keluar 0):

```text
Hansip: aman. 'halo.jowo' lolos sintaks, modul, jeneng, jinising, lan memori. Ora ana rustc sing dilakokake lan ora ana binari sing digawe.
```

Keluaran bila ditolak (kode keluar 1) diawali
`Bosok! Kode mu bosok!`, menyebut `berkas:baris:kolom`, tanda
`^`, `Sebabe:` (sebab), dan `Ndandani:` (cara memperbaiki).
Peringatan bocor untuk wadah yang terus tumbuh dalam
`nalika bener` tanpa batas keluar bukan galat dan tidak
mengubah kode keluar. Hansip tidak memeriksa target dan
pustaka sistem; itu urusan saat kompile sungguhan, jadi Hansip
aman bukan jaminan semua backend/target mendukung programmu.

Sejak v0.17.0 pemeriksaan Hansip mencakup lifetime bernama
dan outlives/variansi, aliran MIR per ekspresi, kelas cekelan
Fn/FnMut/FnOnce dan tangkapan `nyekel(...)`, async
berlifetime, `BisaKirim`/`BisaBareng`, drop `Pungkasan`, dan
mutasi interior aman. Program lama tanpa lifetime tetap
diperiksa dengan elision lama. Hansip aman tetap bukan
jaminan backend asli menerima async/ulir/`dinamis`
bernama — semuanya ditolak jelas saat kompile backend asli.

### `jowo hansip`

Memeriksa proyek di folder ini (berkas utama dari
`jowo.proyek`):

```bash
cd toko-sari
jowo hansip
```

### `jowo hansip -`

Memeriksa program dari stdin:

```bash
printf 'nulis "halo"\n' | jowo hansip -
```

Keluaran amannya menyebut `'<stdin>'`.

### `jowo hansip --help`

Bantuan Hansip bawaan (bahasa Jawa): bentuk perintah, yang
diperiksa, dan kode keluarnya.

---

## Piranti kode: `rapikake` dan `peling`

Keduanya memeriksa tiap berkas sendiri tanpa mengikuti impor.
Tipe dan memori tetap urusan Hansip.

### `jowo rapikake <berkas.jowo> [berkas...]`

Kapan dipakai: merapikan format kode di tempatnya. Indentasi 4
spasi per tingkat, spasi operator/koma dibakukan, baris kosong
dibersihkan; komentar dan isi tulisan persis seperti aslinya,
tidak ada baris yang dipecah. Idempoten: merapikan dua kali
hasilnya sama.

```bash
jowo rapikake halo.jowo
```

Berkas yang sintaksnya tidak sah ditolak dan tidak ditimpa.
Kode yang sedang ditulis (tipe/memori belum beres) tetap boleh
dirapikan.

### `jowo rapikake --priksa <berkas.jowo>...`

Tidak menulis apa pun; kode keluar 1 bila ada berkas yang
belum rapi, 0 bila semua sudah rapi. Cocok untuk pemeriksaan
otomatis sebelum rilis.

```bash
jowo rapikake --priksa halo.jowo
echo $?
```

### `jowo rapikake --cithak <berkas.jowo>`

Hasil rapian dicetak ke stdout, berkas tidak diubah:

```bash
jowo rapikake --cithak halo.jowo
```

### `jowo rapikake -`

Membaca program dari stdin, mencetak hasil rapiannya:

```bash
printf 'iki x=1\nnulis x\n' | jowo rapikake -
```

Keluarannya `iki x = 1` lalu `nulis x`.

### `jowo peling <berkas.jowo> [berkas...]`

Kapan dipakai: mencari pola kode yang mencurigakan (linter).
Peringatan dicetak ke stdout, kode keluar tetap 0. Bila bersih:

```bash
jowo peling halo.jowo
```

```text
jowo: ora ana peling
```

Aturan J001–J010:

| Kode | Peringatan |
|---|---|
| J001 | Pernyataan tak terjangkau sesudah `mbalekake` |
| J002 | Variabel lokal `iki` yang tidak pernah dibaca |
| J003 | `nganggo` yang tidak pernah dipakai |
| J004 | Membandingkan tempat dengan dirinya sendiri |
| J005 | Penetapan ke dirinya sendiri |
| J006 | Syarat ajeg (`yen bener`/`salah`, `nalika salah`) |
| J007 | Perulangan `kanggo` literal yang kosong |
| J008 | Cabang `cocogake` yang tak terjangkau |
| J009 | Deklarasi/cara lebih dari 100 baris |
| J010 | Komentar TODO/FIXME tertinggal |

Contoh nyata J010: berkas berisi `# TODO: rampungake`
menghasilkan
`berkas.jowo:1:3: peling[J010]: komentar TODO isih keri ing kene`
beserta baris dan tanda `^`.

### `jowo peling --kenceng <berkas.jowo>...`

Sama seperti `peling`, tetapi kode keluar 1 bila ada satu
peringatan saja. Bentuk stdin juga ada: `jowo peling -`.

### `jowo rapikake --help` / `jowo peling --help`

Bantuan bawaan masing-masing alat, termasuk daftar aturan
peling.

Berkas yang sintaksnya tidak sah adalah penolakan Hansip
("Bosok"), bukan peringatan peling.

---

## Cache kompile

Menjalankan langsung dan REPL mengompile di belakang layar
lalu menyimpan hasilnya di cache: `$JOWO_CACHE`,
`$XDG_CACHE_HOME/jowo`, atau `~/.cache/jowo` (Windows
`%LOCALAPPDATA%\jowo\cache`). Kuncinya isi berkas + semua modul
impor + versi jowo, jadi kode yang berubah selalu
dikompile ulang. Kamu tidak perlu mengatur variabel lingkungan
apa pun untuk pemakaian biasa.

### `jowo --tanpa-cache <berkas.jowo>`

Kapan dipakai: memastikan hasil kompile segar, misalnya saat
menelusuri masalah cache. Tidak membaca dan tidak menulis
cache. Variabel `JOWO_TANPA_CACHE=1` mematikan cache dengan
cara yang sama.

```bash
jowo --tanpa-cache halo.jowo
```

### `jowo --resikake-cache`

Menghapus semua cache kompile. Harus berdiri sendiri, tanpa
berkas atau flag lain; gabungan lain ditolak jelas.

```bash
jowo --resikake-cache
```

Menjalankan langsung dan REPL tetap mengompile backend asli
walau cache ada — ini kompiler, bukan interpreter; tidak
butuh rustc.

---

## Versi dan bantuan

### `jowo --version` / `jowo -v`

```bash
jowo --version
```

Keluaran: `jowo 0.19.0 — basa pamrograman Jowo`, kode keluar 0.

### `jowo --help` / `jowo -h`

Menampilkan bantuan bawaan lengkap (bahasa Jawa): menjalankan
langsung, kompile, proyek, Hansip, piranti kode, cache, dan
contoh. Sub-bantuan: `jowo hansip --help`,
`jowo rapikake --help`, `jowo peling --help`.

---

## `jowo-ngarep`: kompiler ditulis Jowo (Tahap 4D)

Binari pendamping sejak v0.11.0 Tahap 4A (front-end), v0.12.0
Tahap 4B (resolver/type checker/Hansip), v0.13.0 Tahap 4C
(backend asli ELF/PE), dan v0.14.0 Tahap 4D (CLI/REPL/proyek/
`rapikake`/`peling`/ikon; seluruh `kompiler/*.jowo` 22 berkas,
37.022 baris). Ia memeriksa (`priksa`, pemeriksaan penuh) dan
mengompile (`kompile`, ELF/PE sendiri tanpa rustc/cc/as/ld,
backend asli yang sama dengan `jowo`). Sejak
v0.14.0 `priksa`/`kompile` juga subperintah binari utama
(`jowo priksa`, `jowo kompile`, kode keluar 0/1/2 yang sama);
berkas bernama persis `priksa`/`kompile` dijalankan dengan
`jowo ./priksa` atau `jowo -- priksa`. Di Windows bentuknya
`.\jowo-ngarep.exe` dan ia program konsol (jalankan dari
terminal).

Membangunnya dari source, dari akar source memakai kompiler
yang sudah ada (`jowo` dan `pustaka/` satu versi bersama):

```bash
jowo -o jowo-ngarep kompiler/ngarep.jowo
jowo -o jowo-anyar kompiler/utama.jowo
```

Varian target membangun `jowo-ngarep` mengikuti pola
`--target` backend asli yang sudah ada:
`--target aarch64-unknown-linux-gnu` untuk Linux ARM64,
`--target x86_64-pc-windows-gnu` untuk Windows x86_64 (hasil
`jowo-ngarep.exe`); di host Windows tanpa `--target` backend
asli memilih PE. Bukti 4C baru di VM/Wine/qemu (suite
diferensial `uji/tahap4c_e2e.py`, halo aarch64 di qemu, halo PE
di Wine, bootstrap gen2=gen3 byte-identik); hasil
aarch64/Windows belum terbukti di HP/PC Windows. Binari Linux
x86_64 7.397.600 bita. Pengukuran VM saat itu: kompile
halo sekitar 2 detik, kompile kompiler sendiri 216–295
detik, `priksa` kompiler sendiri median 56,5 detik.

### `jowo-ngarep priksa <berkas.jowo>`

Kapan dipakai: memastikan program beserta semua modul yang
diimpornya diterima pemeriksa Jowo — sintaks, modul, nama,
jinising, memori — setara `jowo hansip`, lalu melihat ringkasan
AST deterministiknya (bentuk bawaan, sama dengan `--ringkes`).

```bash
./jowo-ngarep priksa uji/fixtures/contoh-lama/halo.jowo
./jowo-ngarep priksa --ringkes uji/fixtures/contoh-lama/halo.jowo
```

### `jowo-ngarep priksa --ast <berkas.jowo>`

Menampilkan pohon AST program dan modul-modulnya. Pemeriksaan
penuh tetap berjalan.

```bash
./jowo-ngarep priksa --ast uji/fixtures/contoh-lama/halo.jowo
```

### `jowo-ngarep priksa --token <berkas.jowo>`

Menampilkan daftar token hasil lexer. Pemeriksaan penuh tetap
berjalan.

```bash
./jowo-ngarep priksa --token uji/fixtures/contoh-lama/halo.jowo
```

### `jowo-ngarep priksa --sintaks <berkas.jowo>`

Baru di v0.12.0: hanya memeriksa front-end (lexer/parser/
modul) tanpa nama/jinising/memori — perilaku `priksa` v0.11.0,
untuk mengisolasi galat sintaks/modul dari galat semantik.

```bash
./jowo-ngarep priksa --sintaks uji/fixtures/contoh-lama/galat-dua-mut.jowo
```

### `jowo-ngarep priksa --siji-berkas <berkas.jowo>`

Hanya lex+parse satu berkas tanpa mengikuti impor modul dan
tanpa pemeriksaan semantik: fragmen sintaks saja, untuk
memeriksa sintaks berkas pustaka.

```bash
./jowo-ngarep priksa --siji-berkas pustaka/gui/utama.jowo
```

Contoh galat: `iki x: utuh = "halo"` ditolak `priksa` bawaan
dengan Bosok kategori jinising dan diterima `--sintaks`;
`uji/fixtures/contoh-lama/galat-dua-mut.jowo` (dua `&owah` bebarengan) ditolak
kategori memori dan diterima `--sintaks`. Penolakan tampil
dengan kategori, lokasi, cuplikan, `Sebabe:`, dan `Ndandani:`.

### `jowo-ngarep kompile <berkas.jowo> [-o <metu>] [--target <target>] [--ikon <ikon.png>]`

Kapan dipakai: mengompile program dengan seluruh kompiler Jowo
menjadi binari ELF Linux atau PE Windows, tanpa rustc, compiler
C, assembler, atau linker eksternal. Pemeriksaan penuh berjalan
dulu seperti `priksa`; subset backendnya sama dengan
`jowo --backend=asli`.

```bash
./jowo-ngarep kompile uji/fixtures/contoh-lama/halo.jowo -o halo
./halo
./jowo-ngarep kompile uji/fixtures/contoh-lama/halo.jowo -o halo-arm --target linux-aarch64
./jowo-ngarep kompile uji/fixtures/contoh-lama/halo.jowo -o halo.exe --target windows-x86_64
./jowo-ngarep kompile uji/fixtures/contoh-lama/gui_jowo/utama.jowo -o gui_jowo.exe --target windows-x86_64 --ikon ikon.png
```

Satu per satu:

- `-o <metu>`: nama binari keluaran. Tanpa `-o`, nama berkas
  tanpa `.jowo` dipakai, ditambah `.exe` untuk target Windows.
- `--target linux-x86_64` (bawaan), `linux-aarch64`, atau
  `windows-x86_64` (alias `x86_64`, `linux`, `aarch64`,
  `arm64`, `windows`, `pe`). Target lain ditolak kode keluar 2.
- `--ikon <ikon.png>`: PNG menjadi resource ikon PE Windows.
- Fitur/target yang belum didukung backend asli ditolak
  jelas kode keluar 2, tanpa binari setengah jadi. Kode
  Bosok keluar 1 tanpa binari.
- Debug backend ter-gate env (mati secara bawaan):
  `JOWO_DEBUG_IR=1`, `JOWO_DEBUG_TUGAS=1`, `JOWO_DEBUG_EXPR=1`,
  `JOWO_DEBUG_VAR=1`, `JOWO_DEBUG_RUNTIME=1`,
  `JOWO_DEBUG_ALAMAT=1`.

### `jowo-ngarep --help` dan `jowo-ngarep --version`

`--help` menampilkan bantuan bawaan (bentuk perintah, arti
flag, kode keluar). `--version` keluarannya
`jowo-ngarep 0.19.0 — kompiler Jowo ditulis Jowo: front-end + Hansip/typeck + backend ELF/PE + CLI/alat (Tahap 4D)`,
kode keluar 0.

Kode metu `jowo-ngarep`: `0` kasil, `1` kode ditolak Bosok
(pesan diawali `Bosok! Kode mu bosok!`), `2` galat
lingkungan/argumen/target/fitur backend (berkas hilang, flag
tidak dikenal, berkas kebanyakan, mode weton dobel seperti
`--ringkes --ast`, target kliru) —
galat lingkungan tidak dibosokkan. Cakupan pemeriksa:
scope/modul/alias/terusan,
upomo/`wangun`/`pamilih`/`cara`/`watak`/`nglakoni`,
generik/trait/batas/jinising gandheng/dinamis,
`asil`/`mbokmenawa`/`?`, `cekelan`, `dhaptar`/`peta`/
`gandhengan`, literal/operator tanpa promosi liar,
panggilan/argumen/callback, akses/indeks, pola `cocogake`
tuntas, `ngenteni`/`bebarengan`, `njero`/FFI/registry
extension, builtin/pustaka, pinjam `&`/`&owah`/deref/reborrow/
two-phase, pindah/salinan/perangan, NLL, konflik pinjam, pakai
sesudah pindah, mutasi saat dipinjam, return pinjam lokal, dan
peling bocor `nalika bener`. Bab belajarnya:
[kompiler-bootstrap.md](kompiler-bootstrap.md).

---

## Editor

### `jowo-editor [berkas.jowo]` (Linux)

### `jowo-editor.exe [berkas.jowo]` (Windows)

Kapan dipakai: menulis kode dengan IDE Jowo v0.19.0 Hitam
Perak — tampilan utama HTML/CSS lewat `trapan` (`ide-jowo/aset/`)
+ native cadangan GTK3 Linux/Win32 Windows, struktur source
yang sama `ide-jowo/` inti.jowo + tampilan.jowo + src/ + aset/:
mode Otomatis|HTML/CSS|Native dan 5 tema (bawaan Hitam Perak)
dari satu button Tema, tersimpan berlaku sesudah restart,
button utama Buka/Simpan/Jalan/Bangun sekali, Bantuan hanya
ikon `?`, tanpa minimap, banyak tab, sidebar Proyek+Struktur
(Ctrl+B), pencarian berkas/perintah/bantuan (Ctrl+P),
cari/ganti (Ctrl+F), panel bawah Jalan/Masalah/Hansip
(Ctrl+J), target Bangun Linux aarch64/Linux x86_64/Windows
x86_64 terlihat+tersimpan+nama hasil berakhiran target, Jalan
hanya mesin saat ini, pintasan Ctrl+N/O/S/W, Ctrl+Shift+S, F5
Jalan, Escape menutup cari/ganti.

```bash
jowo-editor halo.jowo
```

```powershell
.\jowo-editor.exe contoh\halo.jowo
```

Di editor: Priksa Hansip, Rapikake, dan Peling tidak butuh
rustc. Bangun/Jalan memakai backend asli tanpa rustc, termasuk
GUI; fitur/target yang belum didukung ditolak jelas di panel. Editor
Windows membuka jendela konsol pendamping supaya keluaran dan
galat terlihat; berkas yang disimpan editor memakai akhir
baris LF. Folder `aset/` wajib di samping binari editor dan
`pustaka/` di samping kompiler satu versi. Mode HTML Linux
butuh WebKitGTK 4.1 + GTK3 dan layar (glibc ≥ 2.39 di paket
.deb), mode Native cukup GTK3; mode HTML Windows butuh
`WebView2Loader.dll` di samping `.exe` + WebView2 Runtime, dan
di Windows HTML tidak jalan (dialog bahasa Indonesia lalu
native cadangan). Pilihan tema/mode/sidebar/panel/target
Bangun/proyek/berkas terakhir disimpan antarjalan; pengaturan
lama glossy/kaca-perak, terang/padhang, peteng dimigrasikan
aman ke tema baru. Source IDE terpisah ada di
`ide-jowo-source-v0.19.0.zip` dengan README perintah kompile
Ubuntu/Debian aarch64, Windows, dan cross-compile (bab
[17-editor.md](17-editor.md)).

Sejak v0.15.1 hex editor tidak lagi disertakan dalam paket
pengguna; permukaan paket adalah IDE Jowo berikon desktop
dan `jowo` sebagai inti, plus pendamping `jowo-ngarep`.
(Riwayat ≤v0.33.0: dulu ada `jowo-rust`; dihapus v0.34.0.)

---

## `jowo laras`: framework aplikasi web Laras

Laras adalah framework di atas inti Jowo; runtime async dan
servernya milik inti, bukan milik Laras. Proyek Laras
dikenali dari berkas `laras.konfig` di akar proyek, dengan
`inti.jowo` sebagai pintu masuk. Penjelasan framework satu
per satu ada di [27-laras.md](27-laras.md); bantuan persis di
terminal: `jowo laras bantuan`.

Membuat proyek dan berkas:

```bash
jowo laras gawe tokoku          # proyek baru lengkap, siap jalan
jowo laras gawe-model Pangguna  # model/pangguna.jowo
jowo laras gawe-migrasi gawe_tabel_barang
jowo laras gawe-pangolah Barang
jowo laras gawe-rute GET /barang barang        # --api untuk rute API
jowo laras gawe-kerja KirimSurat
```

Folder atau berkas yang sudah ada tidak ditimpa tanpa
`--peksa`. Generator mencari akar proyek naik dari folder
kerja; `--folder <akar>` menunjuk akar langsung.

Memeriksa, membangun, menjalankan:

```bash
jowo laras priksa               # struktur + konfig + Hansip, tanpa server
jowo laras bangun               # binari produksi ke asil/<nama proyek>
jowo laras mlaku                # server pengembangan; URL tampil sesudah siap
jowo laras uji                  # jalankan uji/*.jowo proyek bila ada
```

`mlaku` menerima `[folder]`, `--dev`/`--produksi`, dan
`--port N`; berhenti dengan Ctrl-C. URL hanya tampil sesudah
server benar-benar siap, jadi galat (misalnya port sibuk)
tampil jelas tanpa URL. `bangun` menerima `--target <triple>`
dan `-o <binari>`; binari hasilnya tanpa argumen berarti
server dari folder proyek, dan `--oyod <folder>` menunjuk
akar proyek dari folder mana pun. Template `cithakan/`
dikompile menjadi `cithakan_kompile.jowo` saat
bangun/mlaku/priksa; berkas hasil generate itu jangan diedit.

Perintah aplikasi diteruskan ke aplikasi itu sendiri:

```bash
jowo laras migrasi              # buat/perbarui tabel basis data
jowo laras migrasi-kahanan      # keadaan migrasi
jowo laras migrasi-mundur       # mundurkan migrasi terakhir
jowo laras seed                 # isi data awal, termasuk akun awal
jowo laras kerja                # worker antrean pekerjaan latar
jowo laras jadwal               # penjadwal tugas berkala
```

Dari basis data kosong urutannya selalu **migrasi, lalu
seed, lalu mlaku**: login sebelum seed pasti gagal karena
akunnya belum ada. Seed contoh di repo ini idempoten dan
tidak menimpa akun yang sudah ada. Akun demo lokal tiap
contoh hanya ditulis di README contohnya masing-masing;
mode produksi menolak sandi demo dan meminta admin awal
dari lingkungan.

---

## `jowo layani`: situs skrip (v0.23.0)

Perintah baru v0.23.0 untuk mode scripting : folder
situs berisi berkas halaman `.jowo` yang langsung menjadi
dalan, cithakan di `_cithakan/`, data di `_pustaka/`, berkas
ajeg di `ajeg/`, pengaturan di `layani.konfig`. Penjelasan
lengkap satu per satu di
[26-situs-skrip.md](26-situs-skrip.md); contoh lengkap
`contoh-situs-skrip/` di akar repo.

Sintaks persis:

```text
jowo layani [folder] [--dev|--produksi] [--alamat A] [--port N]
            [--worker N] [--konfig berkas] [--tanpa-cache] [--priksa]
```

- Tanpa folder: melayani folder saat ini. Di HP dari folder
  contoh: `cd contoh-situs-skrip && jowo layani`, lalu buka
  `http://127.0.0.1:8767/` di browser. Berhenti Ctrl-C.
- `--dev` muat ulang otomatis + galat rinci; `--produksi`
  cache kompile penuh + galat umum. Menimpa `mode` konfig.
- `--alamat`, `--port`, `--worker` menimpa `layani.konfig`.
  Di Windows worker lebih dari 1 ditolak jelas dan
  server jalan satu worker.
- `--konfig berkas` memakai berkas konfig lain.
- `--tanpa-cache` kompile ulang semua kaca setiap panjaluk;
  hanya untuk memburu bug cache.
- `--priksa` memeriksa struktur, konfig, sintaks kaca, dan
  cithakan lalu berhenti: kode keluar `0` sehat, `1` ada
  galat yang dijelaskan. Contoh:
  `cd contoh-situs-skrip && jowo layani --priksa`.

Di Windows: `cd contoh-situs-skrip` lalu
`..\jowo.exe layani`, buka `http://127.0.0.1:8767/`. Jaga
binari dan `pustaka/` bersama satu versi yang sama; paket
atau skrip versi lain jangan dicampur.
Batas: tidak ada WebSocket di mode skrip,
spawn per panjaluk, paling banyak 512 kaca, kode halaman
tepercaya bukan sandbox multi-tenant; bukti
HP/internet publik v0.23.0 menyusul verifikasi
koordinator.

## Batas yang berlaku untuk semua perintah

- Backend asli satu-satunya backend (inti bahasa, runtime,
  FFI, modul pustaka, async inti, `dinamis`), target hanya
  Linux x86_64/aarch64 dan Windows x86_64. Ulir sungguhan
  dihapus berlabel migrasi async inti; flag lama
  `--backend=rust`/`--rust`/`backend = rust` galat migrasi.
  Bootstrap gen2=gen3 byte-identik terbukti di VM Linux
  x86_64 (riwayat tahap itu); bootstrap aarch64/Windows/HP
  belum terbukti.
- Modul `layanan` backend asli
  Linux/Windows jalan (Argon2id/PostgreSQL Windows ditolak
  jelas). `webkit` Linux (ditolak di Windows mengarah
  `webview2`), `webview2` Windows dan butuh WebView2 Runtime
  (belum didukung tanpa WebView2 Runtime karena Runtime tidak ada;
  kegagalannya menampilkan dialog bahasa Indonesia; loader
  disalin di samping `.exe` juga untuk backend asli),
  `gui`+`webview2` ditolak. `trapan` (v0.18.0) satu kode
  Linux/Windows: Linux butuh WebKitGTK 4.1 (berat di proot),
  Windows butuh WebView2 Runtime + loader di samping `.exe`
  dan belum didukung tanpa WebView2 Runtime, satu jendela trapan per
  proses di Windows; sejak v0.19.0 `gui`+`trapan` boleh di
  Windows hanya berurutan (satu putaran pesan pada satu
  waktu), `trapan`+`webview2` tetap ditolak di Windows.
- Binari, folder `pustaka/`, dan folder `aset/` IDE wajib satu
  versi dan bersama. Paket/skrip v0.18.4 dan lebih lama jangan
  dipakai untuk v0.19.0 (paket v0.19.0: `jowo-0.19.0.deb`,
  `pasang-jowo-0.19.0.sh`, `uji-jowo-0.19.0.sh`,
  `jowo-aarch64-v0.19.0.zip`, `jowo-linux-x86_64-v0.19.0.zip`,
  `jowo-windows-amd64-v0.19.0.zip`,
  `jowo-0.19.0-source.zip` terpisah dari .deb,
  `ide-jowo-source-v0.19.0.zip` source IDE tersendiri,
  `jowo-0.19.0-SHA256SUMS.txt`); tanpa hex editor, cukup IDE
  berikon desktop dan `jowo` inti plus pendamping
  `jowo-ngarep` (riwayat paket lama itu). Paket v0.5.0 jangan dipakai lagi
  untuk FFI DLL Windows. Bukti IDE Hitam Perak v0.19.0 di
  CATATAN-JOWO-0.19.0.md (suite ide_jowo_0190 52/52, bootstrap
  gen1=gen2=gen3 identik VM); bukti VM/qemu/Wine bukan bukti
  HP/PC Windows.
- Bukti v0.14.0 Tahap 4D: suite `uji/tahap4d_e2e.py` di VM
  (diferensial CLI, cache, delegasi, REPL, PATH jebakan,
  bootstrap gen2=gen3). HP/PC Windows untuk v0.14.0 belum
  terbukti.
  Bukti v0.10.0 baru VM/Xvfb/Wine (Tahap 3E 23/23, struktur
  43/43 dengan 41 berkas pustaka, Hansip 69/69, typeck 94/94,
  modul 40/40, gui_native 61, webview2 52/52 mock COM+Wine
  tanpa Runtime, webkit_e2e lulus, cargo test 12/12; contoh
  tahap3e_gui lulus Xvfb dan Wine; editor backend asli Linux+PE
  dan kasir Windows backend asli PE tampil di Wine).
  HP ARM64 dan PC Windows, WebView2 Runtime/situs
  sungguhan, dan internet sungguhan untuk v0.10.0 belum
  dilaporkan; `gui_jowo.exe` dan Kasir Jowo Windows versi lama
  sudah terbukti jalan di perangkat pengguna pemilik, dan kompile
  backend asli di Windows pernah mengeluarkan `42 9 true`.
- Server HTTP `web` hanya lokal/proxy tepercaya, bukan
  internet publik skala besar.

Bab belajar: [indeks dokumentasi](README.md). Rujukan teknis:
`SPESIFIKASI.md`, `KAMUS.md`, `WINDOWS.md`,
`ABI-BACKEND-ASLI.md` di akar repo.
