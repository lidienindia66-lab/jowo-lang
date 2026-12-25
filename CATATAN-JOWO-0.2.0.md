# Catatan rilis Jowo v0.2.0 — nama final, ditempa kaya wojo

> **Ringkasan (historis):** Catatan rilis **Jowo v0.2.0** (17 Desember
> 2026), rilis penamaan final: **Wojo** menjadi **Jowo** (slogan
> *Jowo, ditempa kaya wojo* — wojo artinya baja). Isi utama: identitas
> aktif baru (perintah `jowo`, editor `jowo-editor`, proyek
> `jowo.proyek`), alat migrasi `piranti/migrasi-jowo.py`, dan alias
> kompatibilitas nama lama. Sintaks/API tidak berubah dari Wojo v0.1.5.
> Status/batas: bukti VM/Xvfb/qemu/Wine/mock saja; HP/PC/
> Wayland/internet sungguhan belum terbukti; masih butuh `rustc` untuk
> mengompile program baru.

17 Desember 2026. Pemilik bahasa memutuskan nama final **Jowo**
menggantikan **Wojo**, dengan slogan *Jowo, ditempa kaya wojo*
(wojo = waja/baja: stabil, lebih kuat dari besi), dan memakai nomor
**v0.2.0** untuk rilis rename ini. Ini rilis penamaan dan
kompatibilitas, bukan rilis fitur bahasa baru dan bukan bukti gerbang
stabilisasi lulus (RENCANA-STABILISASI.md).

Sejarahnya tidak ditulis ulang: **Jawascript** sampai v0.25.0,
**Wojo v0.1.0–v0.1.5**, lalu **Jowo mulai v0.2.0**. Tidak ada rilis
yang terbit bernama "Jowo v0.1.x"; catatan Wojo
(`CATATAN-WOJO-0.1.5.md` sampai `CATATAN-WOJO-0.1.md`) tetap catatan
rilis lamanya dan angka ujinya tetap angka rilis lamanya.

## Identitas aktif v0.2.0

| Hal | Jowo v0.2.0 |
|---|---|
| Bahasa | Jowo — *Jowo, ditempa kaya wojo* |
| Perintah | `jowo`; di Windows `jowo.exe` |
| Editor | `jowo-editor` (`jowo-editor.exe` di akar zip Windows, bersama `jowo.exe` dan `pustaka/`) |
| Berkas program | `.jowo` (tidak berubah) |
| Berkas proyek | `jowo.proyek` |
| Variabel lingkungan | `JOWO_*` |
| Cache | folder cache `jowo` (mis. `~/.cache/jowo`, Windows `%LOCALAPPDATA%\jowo\cache`) |
| MIME | `text/x-jowo` (`aset/jowo-mime.xml`) |
| Ikon | huruf J baja berpamor (`aset/jowo-icon.png`, salinan 512 untuk `--ikon`) |
| Launcher | `aset/jowo-editor.desktop`, `aset/jowo-hex-editor.desktop` |
| Penjaga sebelum binari | Hansip tetap, termasuk pesan `Bosok! Kode mu bosok!` |
| Linter | `jowo peling` J001–J010 tetap |
| API pewarnaan | `warnani_jowo` |

Kata "wojo" sebagai identitas aktif hanya tinggal di slogan. Semua
pemakaian lain di dokumen aktif adalah sejarah, migrasi, atau alias
kompatibilitas yang terlabel di bawah.

## Yang tidak berubah

Sintaks, kata kunci, modul, dan API selain nama **tidak berubah**
dari Wojo v0.1.5. Program `.jowo` yang jalan di Wojo v0.1.5 tidak
perlu ditulis ulang; yang perlu dimigrasikan hanya nama proyek dan
rujukan nama lama di bawah. Batas Wojo v0.1.5 tetap berlaku persis:

- GUI Linux GTK3 **156 API**; GUI Windows Win32 asli **121/156**,
  35 sisa (gambar 6, grafik 3, grid 3, edit sel tabel 4, popover 3,
  animasi 2, kanvas 14) gagal jelas saat jalan, belum ditolak Hansip
  per-API. Source editor yang sama jalan di Wine; hex editor dan
  galeri tetap Linux.
- `webview2` **eksperimental**: bukti cross-compile, Wine tanpa
  Runtime gagal jelas, dan mock COM — belum situs sungguhan, belum PC
  Windows,  belum Microsoft Edge WebView2 Runtime
  sungguhan.
- Mengompile `.jowo` baru **masih butuh `rustc`** (di Windows
  toolchain gnu `x86_64-pc-windows-gnu`); binari/`.exe` jadi tidak
  butuh Rust. Hansip, Rapikake, dan Peling tidak butuh `rustc`.
- Folder `pustaka/` **satu versi wajib di samping binari** (atau
  ditunjuk `JOWO_PUSTAKA`); binari dan pustaka beda versi gagal jelas.
- Bukti Windows adalah cross-compile + Wine di Xvfb, bukan PC
  Windows; pemilik hanya punya HP Android Redmi A5 dan belum punya
  PC. Wojo v0.1.2 di HP lancar sekali tanpa kendala; Wojo
  v0.1.3–v0.1.5 dan **Jowo v0.2.0 belum terbukti di HP sungguhan**,
  begitu juga Wayland dan internet sungguhan.
- Batas server/produksi PRODUKSI.md dan temuan AUDIT-KEAMANAN.md
  (audit internal, bukan independen) tetap berlaku; rename tidak
  menaikkan tingkat produksi.

## Belum lepas dari Rust

Jowo v0.2.0 **belum lepas dari Rust**: kompiler masih membangkitkan
Rust dan memanggil `rustc`, runtime native masih Rust. Rilis ini
mengunci nama final dan jalan keluarnya saja.
`RENCANA-LEPAS-RUST.md` adalah rencana bertahapnya (backend inti
tanpa `rustc`, runtime Jowo dan FFI C-ABI, pustaka pindah satu per
satu, bootstrap kompiler Jowo identik, paritas GUI/web/data/Windows)
dengan gerbang terukur per tahap; tidak ada tahapnya yang boleh
diklaim selesai hanya karena dokumen rencananya ada.

## Migrasi proyek lama

Alatnya `piranti/migrasi-jowo.py`:

```bash
python3 piranti/migrasi-jowo.py <folder-atau-berkas-lama> [...]
python3 piranti/migrasi-jowo.py --dry-run <folder>
python3 piranti/migrasi-jowo.py --hapus-lama <folder>
```

Kontrak v0.2.0, diuji suite rename/migrasi 65/65 di VM:

- `*.jawa` menjadi `*.jowo` di folder yang sama, folder ditelusuri
  rekursif (`target/`, `.git/`, `__pycache__/` dilewati, symlink
  tidak diikuti dan berkas symlink ditolak), termasuk rujukan impor
  kutip `nganggo "modul/alat.jawa"` menjadi `.jowo`.
- `wojo.proyek`, `jawa.proyek`, dan `jawac.proyek` menjadi
  `jowo.proyek`, termasuk baris `utama = ....jawa` menjadi `.jowo`.
  Di runtime, ketiga nama proyek lama itu **ditolak** dengan pesan
  migrasi yang menyebut alat ini; tidak dibaca diam-diam.
- Rujukan nama lama yang dikenal di kode diganti: env
  `WOJO_*`/`JAWA_*` yang dikenal menjadi `JOWO_*`, dan
  `warnani_wojo`/`warnani_jawascript` menjadi `warnani_jowo`.
- Yang sengaja tidak diubah: sintaks dan kata kunci (memang sama),
  tulisan dan komentar lain, kelas CSS lama (tetap jalan sebagai
  alias), dan berkas data. Kode sangat lama berkata kunci
  `ayo`/`kriya` pra-v0.15.0 urusan `piranti/migrasi-tembung-kunci.py`.
- Aman secara rancangan: seluruh rencana diperiksa dulu dan satu
  saja tujuan yang sudah ada, berkas bukan UTF-8, atau symlink
  menolak seluruh jalan tanpa menulis berkas apa pun; tidak pernah
  menimpa. Berkas lama tidak dihapus secara bawaan supaya bisa
  dibandingkan/dibatalkan; `--hapus-lama` menghapusnya sesudah semua
  tulisan berhasil, `--dry-run` hanya mencetak rencana.

## Kompatibilitas nama lama (alias terlabel, bukan nama aktif)

Supaya data dan pengaturan pengguna lama tidak pecah diam-diam,
v0.2.0 membaca nama lama berikut hanya sebagai kompatibilitas.
Kode, skrip, dan dokumen baru harus memakai nama Jowo.

| Lama | Perilaku v0.2.0 |
|---|---|
| Env `WOJO_*` | Fallback saja: dipakai bila `JOWO_*` yang sama tidak disetel; `JOWO_*` selalu menang. Periksa lingkungan deploy, env lama yang tertinggal tetap berpengaruh. |
| `wojo.proyek` / `jawa.proyek` / `jawac.proyek` | Ditolak dengan pesan migrasi `piranti/migrasi-jowo.py`, tidak dibaca. |
| Cache lama Wojo/Jawascript | Tidak dipakai lagi; pembersihannya hanya menyentuh subfolder kompile cache lama, bukan seluruh folder cache pengguna. |
| Kelas CSS `wojo-*` / `jawa-*` / `jawac-*` | Alias dari kelas bawaan `jowo-*`, supaya `gaya.css` pengguna tetap jalan. |
| Marker desktop lama | Dikenali hanya untuk ditimpa launcher Jowo; `.desktop` buatan pengguna sendiri tidak ditimpa. |
| Config `browser-wojo` | Dipindah ke `browser-jowo` hanya bila `browser-jowo` belum ada; data baru tidak ditimpa. |
| Profil WebView2 `wojo` | Dipindah ke profil `jowo` hanya bila profil baru belum ada. |
| `trapan-wojo` / `window.wojo` | Alias skema/jembatan trapan `trapan-jowo`/`window.jowo` yang sama; isi trapan tetap kode tepercaya. |
| Cookie `sesi_wojo`, header `wojo-sesi-1` | Dibaca sebagai alias; yang ditulis selalu cookie `sesi_jowo` dan header `jowo-sesi-1`. Token, umur, dan flag sesi tidak berubah. |
| Tabel `wojo_migrasi` | Diganti nama menjadi `jowo_migrasi` bila hanya tabel lama yang ada; bila keduanya ada, gagal jelas — tidak digabung diam-diam. |

## Paket dan skrip: yang lama jangan dipakai

Nama paket final mengikuti pola rilis sebelumnya dengan nama baru:

- `jowo-0.2.0.deb` (HP ARM64) dan skrip pasangnya
  `pasang-jowo-0.2.0.sh`
- `jowo-0.2.0-source.zip` (source, terpisah dari .deb)
- `jowo-linux-x86_64-v0.2.0.zip`
- `jowo-aarch64-v0.2.0.zip` (Linux ARM64)
- `jowo-windows-amd64-v0.2.0.zip` (`jowo.exe` + `jowo-editor.exe` +
  `pustaka/` di akar zip)
- `jowo-0.2.0-SHA256SUMS.txt` di samping paket, bukan di dalam pohon
  sumber atau paketnya sendiri

Ukuran dan SHA-256 paket final ada di `jowo-0.2.0-SHA256SUMS.txt`
di samping paket dan dilaporkan bersama paket finalnya. **Paket dan
skrip Wojo serta Jawascript lama jangan dipakai untuk v0.2.0** —
termasuk `pasang-wojo-0.1.5.sh`, `wojo-0.1.5.deb`,
`wojo-0.1.5-SHA256SUMS.txt`, dan semua yang lebih lama. Binari dan
folder `pustaka/` wajib satu versi; jangan campur binari Jowo dengan
pustaka Wojo/Jawascript atau sebaliknya.

## Hasil verifikasi

Regresi pohon final v0.2.0 di VM: **`python3 uji/kabeh.py` 53 suite
lulus, 0 gagal, 0 dilewati dari 53**, termasuk rename/migrasi 65/65,
Hansip 69/69, cache CSS 183/183, fuzz kompiler 9.243/9.243,
PostgreSQL sungguhan 51/51, editor Linux 197 pemeriksaan, GUI lengkap
148, hex editor 73, Windows/Wine 38/38, editor Windows/Wine 82,
GUI Windows/Wine 87, WebView2 mock/cross-compile 52/52, dan delapan
suite WebKitGTK. `cargo test --release` 12/12. Screenshot baru
`screenshot/editor-jowo-wine.png` dan `screenshot/gui-jowo-wine.png`
diambil dari editor/GUI Jowo di Wine dan dilihat isinya; screenshot
Wojo lama tetap sejarah.

Paket final dibangun dari snapshot pohon ini dan diverifikasi dari
ekstraksi bersih (SHA-256 enam paket, .deb/qemu ARM64, zip Linux
x86_64/aarch64, zip Windows allowlist + Wine editor, skrip pasang di
HOME sementara, source dibangun ulang, uji HP dan Tahap 1 dari zip
bersih, editor/hex editor ARM64 dari .deb via qemu). Jumlah
pemeriksaan verifikasi paket, ukuran, dan SHA-256 dilaporkan bersama
paket finalnya di luar catatan ini, karena SHA tidak bisa memuat
dirinya sendiri.

Status bukti perangkat apa adanya: VM/Xvfb/qemu/Wine/mock saja untuk
v0.2.0. **Belum** HP Redmi A5 sungguhan, **belum** PC Windows,
**belum** terbukti di PC Windows, **belum** WebView2 Runtime/situs sungguhan,
**belum** Wayland, **belum** internet sungguhan. Wojo v0.1.2 yang
lancar di HP bukan bukti v0.2.0.

## Batas rilis ini

Belum terbukti di HP sungguhan, belum PC Windows/Runtime/
situs WebView2, belum Wayland/internet sungguhan, kompile di dalam
Windows/Wine belum terbukti, `layanan` Windows belum ada, 35 API GUI
Win32 masih gagal jelas saat jalan, subset CSS bukan mesin CSS GTK,
hex editor dan galeri tetap Linux, gerbang stabilisasi belum lulus
(RENCANA-STABILISASI.md), dan Jowo belum lepas Rust
(RENCANA-LEPAS-RUST.md). Rename ini menyelesaikan nama finalnya;
pekerjaan pembuktian dan kemandiriannya tetap pekerjaan berikutnya,
diputuskan pemilik satu arah besar pada satu waktu.
