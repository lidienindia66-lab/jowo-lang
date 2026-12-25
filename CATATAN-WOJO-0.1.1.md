# Catatan rilis Wojo v0.1.1 "Hansip"

> **Ringkasan (historis):** Catatan rilis **Wojo v0.1.1** (16 Desember
> 2026). Isi utama: penjaga kode sebelum menjadi binari diberi nama
> **Hansip**, dengan perintah `wojo hansip` untuk memeriksa saja tanpa
> `rustc`, dan galat kode dijelaskan dalam bahasa Jawa ngoko yang mudah
> (diawali `Bosok! Kode mu bosok!`, artinya kira-kira "Busuk! Kodemu
> busuk!") lengkap dengan sebab dan cara memperbaikinya. Sintaks dan
> kata kunci bahasa tidak berubah. Status/batas: angka uji pohon ini
> hansip 69/69, editor 197, regresi 46 suite lulus di VM; HP sungguhan,
> Wayland, dan PC Windows sungguhan belum menguji v0.1.1. Penjelasan di
> bawah diterjemahkan ke bahasa Indonesia; kutipan pesan Hansip dan
> contoh kode dipertahankan apa adanya.

16 Desember 2026. Rilis ini soal penjaga Wojo: yang memeriksa kode
sebelum menjadi binari sekarang namanya **Hansip**, dan galat kode
dijelaskan memakai bahasa Jawa ngoko yang mudah. Sintaks dan kata kunci
bahasa tidak berubah. Riwayat rename dan Windows v0.1.0 ada di
`CATATAN-WOJO-0.1.md`; perilaku persisnya di `SPESIFIKASI.md` §9 dan
§12a, nama baku di `KAMUS.md` §10o.

**Wojo v0.1.1 belum diuji di HP sungguhan, Wayland, maupun PC Windows
sungguhan.** Angka uji **pohon ini** v0.1.1: hansip 69/69, editor 197,
`cargo test` 9/9, regresi 46 lulus, 0 gagal, 0 dilewati
(VM/Xvfb/qemu/Wine/PostgreSQL menurut suite-nya); sesudah penyesuaian
`wojo uji`, hansip diverifikasi lagi 69/69 ditambah proyek. HP
sungguhan, Wayland, dan PC Windows sungguhan belum. Paket rilis
berkas terpisah dari pohon ini, dan dokumen pohon ini **tidak**
mengaku paket final sudah diverifikasi.
Angka v0.1.0 dan Jawascript lama tetap angka rilis lamanya.

## Apa yang berubah

- **Hansip, penjaga sebelum binari.** Urutannya persis: pemuat sintaks
  dan modul, lalu validasi nama/impor dan pemeriksa tipe (`typeck`),
  lalu Hansip ownership/pinjam, lalu codegen di memori (in-memory;
  sebagian validasi memang hidup di sana), terakhir peling bocor —
  semuanya sebelum `rustc` dan sebelum binari. Inti ownership/pinjamnya
  `src/hansip.rs`, bentuk pesan Bosok-nya `src/bosok.rs`. Gerbang ini
  dipakai jalur kompile, jalur langsung, `-c`, stdin, proyek
  `bangun`/`lakokake`/`uji`, REPL, CLI yang dipanggil editor, dan
  `wojo hansip`; galat sintaks `rapikake` dan `peling` memakai Bosok
  yang sama. Batasan target dan ikon diperiksa sebelum gerbang.
  Cache hit yang persis sama melewati gerbang, karena isi, versi, dan
  `rustc`-nya sama dan dulu sudah lolos; yang berubah diperiksa lagi,
  dan di cache hit peling tidak diulang.
  Kode yang ditolak tidak diteruskan ke `rustc` dan tidak menjadi
  binari baru.
- **Perintah periksa saja:**

```bash
wojo hansip berkas.jowo   # satu berkas dengan semua impornya
wojo hansip               # proyek wojo.proyek di wadah sekarang; asil/ tidak dibuat
wojo hansip -             # program dari stdin
wojo hansip --help
```

Perintah ini memeriksa saja: tanpa `rustc`, tanpa binari, tanpa cache;
target dan pustaka sistem tidak diperiksa. Yang lolos, misalnya
`halo.jowo` di wadah sekarang, keluarannya persis (bahasa Jawa;
artinya: Hansip menyatakan aman, berkas lolos sintaks, modul, nama,
tipe, dan memori, tanpa menjalankan rustc dan tanpa membuat binari):

```text
Hansip: aman. 'halo.jowo' lolos sintaks, modul, jeneng, jinising, lan memori. Ora ana rustc sing dilakokake lan ora ana binari sing digawe.
```

- **Editor:** menu **Edit > Priksa Hansip** dan menu konteks; tab
  disimpan dulu, tanpa `rustc`, keluaran di panel, kursor melompat
  ke baris galat/peling pertama.
- **Bosok untuk galat kode.** Galat kode yang ditolak keluar ke stderr,
  baris pertama persis `Bosok! Kode mu bosok!`, lalu
  `Hansip nolak kodene: <kategori>.` (Hansip menolak kodenya),
  lokasi `jalur:baris:kolom:` dengan pesan aslinya, cuplikan baris
  dengan tanda `^`, `Sebabe:` (sebabnya), dan `Ndandani:` (cara
  memperbaikinya). Kategorinya: `sintakse salah` (sintaksnya salah),
  `module utawa impore salah` (modul atau impornya salah),
  `jenenge ora ketemu` (namanya tidak ketemu), `jinisinge ora
  cocok` (tipenya tidak cocok), `memorine mbebayani` (memorinya
  berbahaya), dan `kodene ora sah` (kodenya tidak sah). Galat codegen
  langka yang tidak punya span bisa tidak punya baris lokasi/cuplikan.

Yang **bukan Bosok**: berkas utama tidak ada, izin, `rustc` tidak ada,
target tidak didukung, pustaka baku/sistem hilang, argumen CLI salah,
`.jawa` lama, batas ukuran, dan UTF-8 rusak. Itu dilaporkan apa
adanya, karena memperbaiki kode tidak akan menyelesaikannya.

Contoh persis yang dijalankan dari pohon ini (stderr, keluar 1).
Sintaks:

```bash
printf 'iki x =\n' | ./target/release/wojo hansip -
```

```text
Bosok! Kode mu bosok!
Hansip nolak kodene: sintakse salah.
<stdin>:1:8: galat: ekspresi ora sah (ketemu BarisBaru)
  | iki x =
  |        ^
Sebabe: wangun pranyatan ing tandha ^ ora cocog karo sintaks Wojo, dadi Hansip mandheg sadurunge mriksa jeneng, jinising, lan memori.
Ndandani: delengen baris ing tandha ^ lan baris sadurunge: priksa kurung sing durung ditutup, titik loro (:) ing pungkasan sirah blok, koma, lan isian sing kurang utawa kakehan.
```

Memori:

```bash
./target/release/wojo hansip - <<'EOF'
deklarasi jupuk(s: tulisan) -> tulisan:
    mbalekake s

iki jeneng = "Arin"
iki pindhahan = jupuk(jeneng)
nulis jeneng
EOF
```

```text
Bosok! Kode mu bosok!
Hansip nolak kodene: memorine mbebayani.
<stdin>:6:1: galat silihan: variabel 'jeneng' dienggo sawise dipindah
  | nulis jeneng
  | ^
Sebabe: nilaine wis dipindah menyang panggonan liya, dadi variabel lawas ora nduweni nilai maneh. Iki sing njaga supaya siji nilai ora diduweni loro panggonan bebarengan.
Ndandani: enggo variabel anyar sing nampa pindhahan iku, salinen dhisik nganggo salinan(...) yen loro-lorone dibutuhake, utawa isinen variabel lawas maneh sadurunge dienggo.
```

- **`rustc` tetap penegak terakhir.** Hansip bukan pemeriksa Rust dan
  `rustc` tetap penegak terakhir. Keluaran `rustc` selalu ditangkap
  kompiler: bila gagal, pesannya dibungkus bahwa Hansip sudah
  meloloskan kodenya tetapi `rustc` menolak, bisa juga bug Wojo, lalu
  `Detail rustc:` aslinya dan jalur `main.rs` hasil buatan; warning
  `rustc` di kompile yang lulus keluar ke stderr.
  Batas lama tetap: span semantik awal pernyataan, liveness setiap
  pernyataan, belum nama lifetime, tempat yang tidak diketahui,
  bukan solver trait rustc.

## Bocor memori: yang jujur, bukan janji

**Peling bocor dibatasi persis, bukan pemeriksa semua bocor.** Yang
dipelingi hanya wadah yang didefinisikan di luar `nalika bener`
(termasuk `jembar` dan parameter) dan ditambah di dalamnya memakai
`tambah(dhaptar, ...)`, `lebokake(peta, kunci non-literal, ...)`,
`peta[kunci] = ...`, atau tulisan yang dikenal `s = s + ...`,
tanpa jalan keluar, tanpa `dawa(x)` di keadaan, tanpa `busak`, tanpa
diisi lagi, dan tanpa dikirim `&owah`. Pustaka baku dilewati.
Pelingnya ke stderr di `wojo hansip` dan saat kompile, kode keluaran
tidak berubah, binari tetap dibuat, dan stdout `--rust` tetap bersih.
Yang tidak dipelingi: putaran keadaan lain, rekursi, tumbuh melewati
deklarasi, perangan (field), siklus dinamis `Rc`, dan sumber daya
lain. Cekelan `Rc<dyn Fn>` tidak bisa membuat siklus sendiri; nilai
dinamis bisa berputar, tetapi itu tidak bisa dibuktikan dari AST.
Socket `Arc` ditutup saat hilang, dan proses latar dibatasi 16. Rust
sendiri juga tidak menjamin bebas bocor; program yang jalan lama tetap
harus dipantau memorinya di mesin sasaran.
Peling ini beda dari linter sintaks `wojo peling` W001–W010, dan bukan
bukti program pasti bocor.

## Pasang di HP

```bash
bash pasang-wojo-0.1.1.sh
```

Skrip pasang v0.1 lama **jangan dipakai untuk v0.1.1** — skrip lama
memasang rilis lama. Paket rilis dan skrip pasangnya berkas terpisah
dari pohon sumber ini; catatan pohon ini tidak mengklaim paket final
sudah diverifikasi.

## Prasyarat: sama seperti v0.1.0

- Mengompile program `.jowo` baru tetap butuh `rustc` di mesin itu,
  termasuk jalur langsung, `-c`, REPL, dan cache hit; Wojo kompiler,
  bukan interpreter. `wojo hansip berkas.jowo` sendiri tidak
  memanggil `rustc` dan tidak membuat binari. Binari hasil kompile
  yang sudah jadi tidak butuh `rustc`.
- Folder `pustaka/` termasuk `pustaka/njero/` wajib di samping binari
  `wojo` (atau tunjuk `WOJO_PUSTAKA`); tanpa itu impor modul baku
  gagal jelas.
- Modul tetap membawa prasyaratnya sendiri seperti v0.1.0: `gui`
  Linux GTK3, `webkit` WebKitGTK 4.1, `layanan` pustaka sistemnya
  (OpenSSL/SQLite/Argon2, PostgreSQL menambah libpq dan servernya),
  `media` ffmpeg, TypeScript di `web` Node.js atau Bun. Rincian
  persisnya di README bagian paket dan prasyarat.
- Windows sama seperti v0.1.0: satu target `x86_64-pc-windows-gnu`,
  Rust toolchain gnu lewat rustup di PC nanti, `wojo.exe` +
  `pustaka/`, tanpa Visual Studio/MinGW terpisah; MSVC dan ARM64
  Windows ditolak jelas. Rincian di `WINDOWS.md`. Bukti Win32
  cross-compile + Wine (v0.1.0 dan regresi pohon v0.1.1 menurut
  suite-nya), bukan PC sungguhan.

## Batas yang tetap

- HP sungguhan, Wayland, dan PC Windows sungguhan belum menguji
  v0.1.1; editor, hex editor, GUI, dan WebKit tidak jadi terbukti di
  HP karenanya.
- Batas v0.1.0 lain tetap berlaku: HTTP `web` hanya lokal/proxy
  tepercaya, `layanan` dan `webkit` ditolak jelas di Windows, 68 API
  `gui` Windows belum jalan, mode jendela situs tetap ditunda, dan
  daftar jujur lengkapnya di README bagian Batasan.
- Sintaks tidak berubah, tetapi kode yang ditolak Hansip memang harus
  diperbaiki dulu sebelum bisa jadi binari; pesan Bosok-nya yang
  menunjukkan tempatnya, sebabnya, dan cara memperbaikinya.
