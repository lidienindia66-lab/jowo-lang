# Catatan rilis Wojo v0.1.4 — pustaka jujur, browser Windows, paket Windows rapi

> **Ringkasan (historis):** Catatan rilis **Wojo v0.1.4** (16 Desember
> 2026 malam). Isi utama: pustaka dibuat jujur (API publik dan komponen
> ditulis dalam `.jowo`, badan native per target di `native/`), browser
> Windows eksperimental `webview2` (19 API), dan paket Windows dirapikan
> dengan allowlist. Status/batas: bukti VM/Wine/mock COM; HP
> v0.1.3/v0.1.4, PC Windows, Runtime/situs WebView2 sungguhan belum
> terbukti.

16 Desember 2026 malam. Pemilik menemukan contoh browser GTK/WebKitGTK
ikut di zip Windows AMD64, bertanya kenapa `pustaka/` sedikit sekali
kodenya, lalu menyetujui pola API publik/komponen Wojo + badan native
per target dan meminta Windows dirapikan serta dibuatkan web browser
dan source-nya. Rilis ini menjawab ketiganya. Nama `nganggo` lama dan
API lama tidak berubah; yang baru `webview2` dan tiga komponen GUI.

Pemilik mengonfirmasi 16 Desember 2026 malam **v0.1.2 di HP Redmi A5
lancar sekali tanpa kendala, termasuk editor dan kompilenya**.
**v0.1.3 dan v0.1.4 belum dicoba di HP sungguhan; pemilik belum punya
PC, jadi PC Windows sungguhan, Wayland, dan internet sungguhan juga
belum.** Daftar paket final dan SHA-256-nya di
`wojo-0.1.4-SHA256SUMS.txt` di samping paket, bukan di dalam paketnya
sendiri. `pasang-wojo-0.1.3.sh`/`wojo-0.1.3.deb` dan yang lebih lama
jangan dipakai untuk v0.1.4; binari dan `pustaka/` wajib satu versi.

## Sebelum dan sesudah

Sebelum (v0.1.3): `pustaka/gui/utama.jowo` dan kawan-kawannya sebagian
besar facade tipis; tanda tangan 156 API GUI hidup sebagai tabel statis
di `src/pustaka.rs` dan badannya di `src/runtime*.rs`, jadi berkas
`.jowo` yang dibaca pengguna tidak menunjukkan API-nya sendiri. Zip
Windows menyalin seluruh `pustaka/`/`contoh/`/`aset/` dan semua `*.md`
tanpa saringan, termasuk browser GTK yang tidak mungkin jalan di sana.

Sesudah (v0.1.4), pola yang disetujui pemilik:

```text
pustaka/gui/utama.jowo      API publik: blok njero 156 deklarasi
pustaka/gui/komponen.jowo   logika yang memang bisa ditulis Wojo
native/gui_linux.rs         badan GTK3
native/gui_windows.rs       badan Win32
```

- Blok deklarasi `njero` hanya sah di tingkat atas berkas pustaka baku
  sendiri, bukan kode pengguna/REPL/`-c`/stdin. Kompiler membacanya ke
  registry `Program.api`; tidak ada tabel salinan di Rust untuk
  `gui` (156), `webkit` (62), dan `webview2` (19). Nama baku di depan,
  `lawas <nama>` berarti nama lama tetap jalan dan itulah simbol
  runtime-nya. Pustaka yang diutak-atik gagal sebagai pustaka rusak.
  Deklarasi `gui`/`webkit` dibuktikan persis baseline v0.1.3
  (`uji/baseline_api_0_1_3.json`, termasuk alias).
- Tiga komponen nyata, bukan bungkus tiap deklarasi: `panyurung`,
  `isian_katandha`, `bilah_kahanan` — dipakai galeri_gui, gui_wojo,
  dan uji. Tanpa callback, karena callback native harus nama
  deklarasi. Shim `lawas/pandeleng.jowo` meneruskan paket yang sama
  (`nganggo gui dadi _`).
- `native/` pohon sumber: `gui_linux`, `gui_windows`,
  `webkit_linux`, `webview2_windows`, `dhasar`, `ikon_gtk`, `data`,
  `media`, `web`, `layanan`, `bebarengan`, `proses`, `json`,
  `tanggal`, `unicode`. Hanya sumber; binari terpasang sudah
  menanamnya, HP tidak butuh folder ini.
- Jujur yang masih internal: `data`, `sistem`/proses, `media`,
  `layanan`, json/tanggal/unicode, dan extension tipis
  `_web`/`_http`/`_socket`/`_situs`/`_css` masih tabel statis
  kompiler; logika web HTML/CSS/JavaScript/situs memang `.jowo`
  terlihat. Blok `njero` untuk extension itu ditolak supaya tidak ada
  dua sumber kebenaran. Delapan modul utama, 27 berkas `.jowo`.
- Penautan GTK, dinyatakan jujur: komponen memanggil `_gui`, jadi
  `nganggo gui` di Linux menautkan GTK3 saat kompile walau hanya
  membaca `gui.JEMBAR_BAKU`; GTK3 harus ada saat kompile, walau linker
  (`--as-needed`) bisa membuang ketergantungannya dari binari yang
  tidak memanggil GUI sama sekali. DCE deklarasi modul pekerjaan masa
  depan. Program tanpa GUI tetap tidak menautkan GTK.

## Browser Windows `webview2` (eksperimental)

Mesinnya Microsoft Edge WebView2 Runtime Evergreen milik Microsoft,
bukan buatan Wojo, bukan GTK/MSHTML/IE, bukan membuka Edge luar.
19 API di `pustaka/webview2/utama.jowo` (`kasedhiya`,
`nomer_undhakan`, `galat_pungkasan`, `jendela`, `bukak`,
`momot_html`, `bali`, `maju`, `momot_maneh`, `mandheg`, `bisa_bali`,
`bisa_maju`, `lagi_momot`, `alamat`, `judhul_kaca`, `kahanan`,
`galat`, `mlaku`, `tutup`); badan `native/webview2_windows.rs`
Win32+COM FFI tulisan tangan tanpa crate; contoh
`contoh/browser_windows/utama.jowo`. Satu jendela ber-toolbar native
per proses, tanpa tab/unduhan sendiri/ekstensi/DPI sendiri/callback
Wojo; popup gestur pengguna di jendela yang sama. Profil
`%LOCALAPPDATA%\wojo\webview2\<profil>` tervalidasi, `bukak()` hanya
http/https jelas, web message/host objects mati, tanpa CA khusus/
proxy/intersepsi/MITM.

Loader resmi `Microsoft.Web.WebView2` 1.0.4402.50 di
`pustaka/webview2/loader/x64/` (DLL 195.424 byte, SHA-256
`aab9cedc175f7c4173a864e4d8b5708ccde7a2bd5fd07ea7365e85944e6aaff3`,
LICENSE, NOTICE, ASAL.md). Kompiler memeriksa hash+lisensi sebelum
rustc lalu menyalin DLL+lisensi ke samping `.exe`; `--rust` tidak.
Evergreen Runtime tidak dibundel dan harus terpasang di Windows.
Linux menolak `webview2`, `gui`+`webview2` ditolak, `webkit` di
Windows ditolak menunjuk `webview2`.

Bukti: `uji/webview2_e2e.py` 52/52 — Wine tanpa DLL gagal jelas, DLL
resmi tanpa Runtime `0x80070002` rapi, mock COM
environment/controller/toolbar/popup/teardown. **Mock bukan
WebView2: belum PC Windows, belum Runtime sungguhan, belum situs
tampil.** `binari/browser_windows.exe` di zip Windows boleh dicoba di
PC nanti dengan label itu.

## Paket Windows rapi, dan kebocoran terbalik

Sebab bug lama: pengemasan menyalin pohon tanpa saringan dan
verifikasi hanya memeriksa keberadaan. Sekarang allowlist konstanta
di skrip rilis, gagal bila entri hilang, dan verifikasi dari zip
ekstrak bersih memeriksa manifest persis, denylist, impor/API contoh,
dan cross-compile tiap entrypoint terkirim.

Zip Windows: `wojo.exe`, CARA-PAKAI-PAKET.md khusus Windows,
CATATAN-WINDOWS.md, WINDOWS.md, catatan ini, KAMUS/SPESIFIKASI sebagai
referensi (ketersediaan Windows diatur WINDOWS.md), `pustaka/` lengkap
27 `.jowo` + loader + stub berkomentar `webkit`/`layanan` (semantik
sama, sengaja ada supaya penolakan kompile jelas, bukan galat
instalasi) + README Windows, contoh allowlist, `binari/halo.exe`,
`gui_wojo.exe`, `browser_windows.exe`+loader+lisensi, ikon 256, alat
migrasi. Keluar: browser_wojo, absensi_desktop, layanan_aman,
produksi_postgres, produksi_lokal, editor_wojo, galeri_gui,
dasbor_toko, hex_editor, ikon/, README/PRODUKSI/AUDIT/RENCANA/catatan
historis, screenshot lama, `.desktop`/`.service`/`.sh`/MIME.
`olah_media` dan `web_absensi` bersyarat (ffmpeg/Node-Bun di PATH,
belum PC); `galat-*` dilabeli sengaja ditolak Hansip. Rincian persis
di CATATAN-WINDOWS.md dalam zip itu.

Hansip aman bukan berarti didukung target; `--rust` melewati
penolakan target. Kebocoran terbalik diputuskan eksplisit: .deb HP
tanpa `contoh/browser_windows` dan tanpa DLL loader (penolakan Linux
terjadi sebelum cek loader; `pustaka/webview2/utama.jowo`, ASAL, dan
lisensi tetap ada agar pesan jelas dan struktur 27 `.jowo` berlaku).
Zip Linux dan source memuat source browser+loader berlabel Windows,
karena cross-compile dari Linux memang jalurnya; source zip wajib
`native/` lengkap, uji, dan baseline. Daftar binari ARM/X86 eksplisit
tanpa browser Windows.

## Uji

Regresi pohon final di VM (sesudah versi/dokumen/kepala contoh;
Wine tanpa TMPDIR khusus, karena Wine VM ini crash dengan TMPDIR
khusus): `uji/kabeh.py` penuh **50 lulus, 0 gagal, 0 dilewati**
tingkat suite, dan tidak ada baris LEWATI internal. Termasuk
`windows` 38/38 cross-compile+Wine, `webview2` 52/52 (mock/Wine
tanpa Runtime, bukan PC), `njero` 37/37, `struktur_pustaka` 43/43,
`wojo_rename` 35/35, `hansip` 69/69, `cache_css` 181/181,
`postgres` 48/48 PostgreSQL sungguhan, `contoh_produksi` 18/18,
editor 197, hex editor 73, `gui_lengkap` 148, bita 95/95,
`fuzz_kompiler` 9243/9243, 8 suite WebKit, `cargo test` 12/12.
Smoke cross-compile gui_absensi/gui_barang/jendela modul_proyek/
modul_ringkas lulus sebelum masuk allowlist. Status verifikasi
paket bersih dilaporkan bersama paket finalnya, karena SHA dan
hasil verifikasi paket tidak bisa ditulis akurat di dalam paketnya
sendiri.

## Batas

Belum HP v0.1.3/v0.1.4, belum PC Windows/Runtime/situs WebView2, belum
Wayland/internet sungguhan, kompile di dalam Windows/Wine belum
terbukti, `layanan` Windows belum, 68 API GUI Win32 masih gagal jelas
saat jalan (bukan ditolak Hansip per-API), paket internal belum
dimigrasi ke `njero`, DCE modul belum ada, batas server dan
stabilisasi lama tetap berlaku. WebView2 pengecualian pemilik 16
Desember malam atas rencana stabilisasi; gerbangnya tidak dianggap
lulus (RENCANA-STABILISASI.md).
