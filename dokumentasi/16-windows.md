# 16 — Windows

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


## Tujuan

Setelah bab ini kamu tahu cara membuat dan menjalankan program Jowo di
Windows x86_64 dan Windows di HP: mana yang siap klik, mana yang butuh
`rustc`, modul apa yang jalan, dan mana yang belum didukung.

## Konsep

- Satu target Windows: **`x86_64-pc-windows-gnu`** (Windows 64-bit).
  MSVC, ARM64 Windows, dan 32-bit ditolak jelas.
- Kode pengguna tidak berubah. `nganggo gui` di Linux menjadi GTK3, di
  Windows menjadi Win32 asli. Pengguna tidak menulis Win32 sendiri.
- Dua jalan kompile:
  1. **Backend asli PE** (satu-satunya backend;
     `--backend=asli` tetap diterima): tanpa `rustc`, termasuk
     FFI DLL dan `gui` Win32. Jalan ini yang dipakai di Windows. Di sana
     Rust memang tidak bisa dipasang, dan untungnya tidak perlu.
  2. **Flag lama `--backend=rust`/`--rust`**: galat migrasi
     v0.34.0; hapus flag itu. Tidak ada backend Rust lagi.

Soal buktinya: cross-compile + Wine di VM, `gui_jowo.exe` dan Kasir Jowo
Windows dilaporkan jalan normal di perangkat pengguna, kompile backend
asli dan FFI konsol dilaporkan berhasil di perangkat pengguna. PC Windows
sungguhan belum terbukti; rupa/huruf/perilaku kontrol bisa beda di
Windows 10/11 asli.

## Kode lengkap: siap klik

`uji/fixtures/contoh-lama/halo_windows/utama.jowo` (hasil sama dengan `halo.jowo`, tetapi
di jendela yang menunggu):

```jowo
nganggo gui

fungsi tutup_aksi():
    gui.tutup()

iki jeneng = "Arin"
iki a = 10
iki b = 32

yen ora gui.jendela("utama", "Halo Jowo", 420, 280):
    nulis_galat("Galat: jendela GUI ora bisa digawe (layar ora ana?)")
    metu(1)

gui.judhul("utama", "judhul", "Halo Jowo")
gui.tandha("utama", "sugeng", "Sugeng rawuh, donya!")
gui.tandha("utama", "sapaan", "Halo, " + jeneng)
gui.tandha("utama", "itung", "10 + 32 = " + dadi_tulisan(a + b))
gui.tombol("utama", "tutup", "Tutup", tutup_aksi)

yen ora gui.mlaku():
    nulis_galat("Galat: GUI ora bisa dibukak (layar ora ana?)")
    metu(1)
```

### Cara menjalankan satu per satu

Cross dari Linux tanpa `rustc` (backend asli):

1. `jowo hansip uji/fixtures/contoh-lama/halo_windows/utama.jowo`
2. `jowo uji/fixtures/contoh-lama/halo_windows/utama.jowo -o halo_windows --backend=asli --target x86_64-pc-windows-gnu`
3. Salin `halo_windows.exe` ke Windows dan klik.

Di Windows sendiri:

```text
jowo.exe utama.jowo -o halo_windows --backend=asli
halo_windows.exe
```

Cross-compile dari Linux memakai perintah backend asli di atas.

menghasilkan `barang.exe`, tanpa toolchain Rust/mingw.

### Keluaran

Jendela “Halo Jowo” berisi sapaan dan `10 + 32 = 42`, menunggu tombol
Tutup. Bandingkan `halo.exe` dari `uji/fixtures/contoh-lama/halo.jowo`: program konsol
mencetak tiga baris lalu selesai, jadi klik dua kali terlihat langsung
keluar. Itu bukan crash. Program konsol jalankan dari terminal, atau
bungkus `.bat` yang `pause` supaya hasilnya bisa dibaca saat diklik,
seperti `JALANKAN.bat` di paket uji Windows v0.6.0.

## Modul di Windows

| Modul | Windows |
|---|---|
| CLI, modul lokal/paket, proyek, REPL | Jalan. Cache `%LOCALAPPDATA%\jowo\cache`. Ctrl+C REPL membunuh REPL. |
| `data` CSV/JSON/Unicode, byte mentah | Jalan (backend asli). Penulisan atomik memakai acak sistem; izin Unix 0600 tidak berlaku, ACL folder yang berlaku. |
| `sistem` tanggal/proses/jalur | Jalan. Tanggal lokal zona sistem. Proses di Job Object: batas waktu/batal mematikan anak dan cucu, dengan jendela balapan kecil. |
| `web`/socket | Jalan backend asli: server lokal, rute, statis. Tetap hanya lokal/proxy tepercaya. TypeScript butuh Node/Bun di PATH. |
| `gui` | 158 API Win32 jalan di backend asli PE. (Riwayat: backend Rust lama hanya 123.) |
| `media` | Bersyarat `ffmpeg.exe` + `ffprobe.exe` di PATH, dipasang sendiri, belum diuji dengan ffmpeg Windows sungguhan. |
| `layanan` | **Ditolak jelas saat kompile.** HTTPS/SQLite/Argon2/PostgreSQL/kripto/WebSocket/OAuth2 belum ada backend Windows. SQLite lewat FFI `sqlite3.dll` backend asli (bab 14). |
| `webkit` | **Ditolak jelas**, pesan menunjuk `webview2`. WebKitGTK Linux saja. |
| `webview2` | Eksperimental, Windows x64, butuh Microsoft Edge WebView2 Runtime Evergreen terpasang + `WebView2Loader.dll` resmi di samping `.exe`. **Belum didukung di Windows** karena Runtime tidak ada di sana. |
| `trapan` | Satu kode Linux/Windows (bab 22): Windows butuh WebView2 Runtime + `WebView2Loader.dll` di samping `.exe`, aset folder di samping binari; **HTML tidak jalan tanpa WebView2 Runtime**. Sejak v0.19.0 `gui` + `trapan` sah berurutan satu putaran pesan (dialog lalu native, pola IDE Hitam Perak); `gui` + `webview2` dan `trapan` + `webview2` tetap ditolak. |

Hansip aman bukan berarti didukung target: Hansip tidak memeriksa target,
jadi program `layanan`/`webkit` bisa lolos Hansip lalu ditolak jelas saat
kompile Windows. (Riwayat: `--rust` lama hanya mencetak kode; di v0.34.0 flag itu galat migrasi.)

## Browser `webview2`

Mesinnya Microsoft Edge WebView2 Runtime milik Microsoft. Bukan mesin buatan
Jowo dan bukan GTK; jendelanya juga bukan jendela Edge luar. Yang dibundel
hanya
`WebView2Loader.dll` x64 resmi beserta lisensinya; kompiler menyalinnya
ke samping `.exe` dan jangan dipisahkan. Satu jendela per proses dengan
toolbar native, tanpa tab/unduhan sendiri/ekstensi/callback Jowo; login
yang butuh `window.open` terpisah bisa rusak. Profil di
`%LOCALAPPDATA%\jowo\webview2\<profil>`. `bukak` harus http/https jelas.

Contoh `uji/fixtures/contoh-lama/browser_windows/utama.jowo`: kegagalan Runtime/loader/
jendela/alamat menampilkan **dialog bahasa Indonesia** dulu (API
`webview2.dialog_pesen`), baru keluar kode 1, supaya klik tidak hilang
diam-diam. Tanpa WebView2 Runtime dialog itu menjelaskan browser belum didukung di
sana. Bukti sampai v0.5.2: cross-compile, Wine tanpa Runtime gagal rapi,
mock COM untuk uji — belum situs sungguhan di PC Windows.

`gui` + `webview2` dan `trapan` + `webview2` ditolak kompiler;
sejak v0.19.0 `gui` + `trapan` boleh berurutan satu putaran
pesan pada satu waktu.

## Editor dan contoh di paket Windows

- `jowo-editor.exe` IDE Hitam Perak v0.19.0 di akar paket bersama
  `jowo.exe`, `pustaka/`, dan `aset/` IDE, tanpa variabel
  lingkungan. Mode Otomatis|HTML/CSS|Native dan 5 tema (bawaan
  Hitam Perak) dari satu button Tema, tersimpan berlaku sesudah
  restart, tanpa minimap; target Bangun Linux aarch64/Linux
  x86_64/Windows x86_64 terlihat+tersimpan+nama hasil berakhiran
  target, Jalan hanya mesin saat ini. Tanpa WebView2 Runtime HTML tidak
  jalan (tidak ada WebView2 Runtime): dialog bahasa Indonesia
  lalu native Win32 dibuka. Bangun/Jalan memakai backend asli
  tanpa `rustc`; fitur/target yang belum didukung ditolak jelas di panel
  (bab 17). Cross-compile dari Ubuntu ARM64 di HP ke Windows
  x86_64 juga bisa, lalu `.exe` dicoba di Windows.
- Contoh yang tidak bisa jalan di Windows (browser GTK, hex editor,
  galeri kanvas, layanan/produksi Linux) sengaja tidak ikut zip Windows
  supaya tidak menyesatkan.
- Nama berkas yang ditolak Windows (`< > : " / \ | ? *`, `CON`, `NUL`,
  titik/spasi di ujung) diteruskan sebagai galat sistem. Konsol lama bisa
  menampilkan aksara Jawa/é keliru; Windows Terminal benar.

## Di PC Windows

Prasyarat: `jowo.exe` + `pustaka/` satu versi; tidak perlu Rust/rustc.

v0.34.0 belum terbukti di PC sungguhan; masih menunggu laporan uji nyata.

## Latihan kecil

1. Kompile `halo_windows` backend asli, klik di Windows, lalu kompile
   `halo.jowo` konsol dan jalankan dari terminal Windows; bandingkan.
2. Kompile `uji/fixtures/contoh-lama/ffi_windows` dan uji `sqlite3.dll` x64 di samping
   `.exe` (bab 14). Pakai paket v0.6.0, bukan v0.5.0.
3. Coba kompile program `nganggo layanan` untuk target Windows dan baca
   penolakannya.

## Kesalahan umum

- **Mengira `.exe` konsol yang langsung keluar itu crash.** Programnya
  selesai; buat jendela menunggu atau jalankan dari terminal/`.bat`
  pause.
- **Memisahkan `jowo.exe` dari `pustaka/`.** Modul baku tidak ketemu;
  gagalnya jelas menyebut jalur yang hilang.
- **Mencampur paket v0.5.0.** Untuk FFI DLL pengguna v0.5.0 punya bug
  galat 87; pakai v0.6.0 (bab 14).
- **Mengira `layanan`/`webkit` jalan di perangkat pengguna.** Ditolak jelas;
  browser WebView2 juga belum didukung tanpa WebView2 Runtime.
- **Menaruh `sqlite3.dll` 32-bit atau di folder lain.** Harus x64 di
  samping `.exe`.
