# Catatan rilis Jowo v0.18.3 — contoh 57 kata khusus

Jowo v0.18.3 adalah patch contoh, dokumentasi, dan pencatatan
kata di atas v0.18.2. Bahasa, lexer, parser, Hansip, backend, API
pustaka, dan IDE tidak diubah. IDE tetap IDE Jowo v0.18.2 kaca
teal glossy; pekerjaan IDE baru yang sempat dimulai dihentikan
pengguna dan tidak termasuk rilis ini.

## Yang berubah

- Isi lama folder `contoh/` dihapus dan diganti contoh baru:
  - `contoh/01-inti/` — 21 kata inti aktif;
  - `contoh/02-resmi/` — 6 kata resmi tambahan aktif;
  - `contoh/03-kontekstual/` — 11 kata kontekstual aktif;
  - `contoh/04-cadangan/` — 19 kata cadangan belum aktif.
- Total kata khusus yang dicatat adalah **57**: 38 aktif/
  kontekstual + 19 cadangan. Ini bukan 57 kata kunci inti.
  Kata cadangan belum dipesan lexer, belum berfungsi sebagai
  sintaks, dan masih boleh dipakai sebagai nama biasa.
- Komentar contoh berbahasa Indonesia. Kode, nama, dan keluaran
  program tetap berbahasa Jawa.
- Kata pencocokan pola yang diterima kompiler dieja
  `cocogake`.
- Source IDE v0.18.2 dipindah dari `contoh/editor_jowo/` ke
  `ide-jowo/` dan tetap disediakan sebagai zip source IDE
  terpisah `ide-jowo-source-v0.18.2.zip`.
- Contoh aplikasi lama tidak lagi menjadi contoh pengguna.
  Sebagian berada di `uji/fixtures/contoh-lama/` hanya sebagai
  fixture regresi source repo dan tidak ikut paket pengguna.
- Suite baru `uji/contoh_kata_e2e.py` memeriksa indeks 57 kata,
  posisi sintaks kata aktif, label belum aktif kata cadangan,
  komentar Indonesia, Hansip, kompile, dan keluaran.

## Batas backend dan platform contoh

- Backend asli adalah bawaan tanpa Rust. `--backend=rust`
  hanya mode kompatibilitas eksplisit lewat `jowo-rust` dan
  tetap membutuhkan rustc.
- `bebarengan`, `ngenteni`, dan `dinamis` aktif secara bahasa
  tetapi khusus `--backend=rust`; backend asli menolaknya
  dengan pesan jelas.
- Contoh `njero`/`simbol` memakai `libc.so.6` Linux glibc.
  Contoh `variadic` memakai `libglib-2.0.so.0` Linux dan
  aarch64-nya belum terbukti. Keduanya bukan contoh
  Windows.
- Contoh cadangan tetap bisa dikompile dan dijalankan sekarang
  karena kode aktifnya memakai cara yang sudah ada; usulan
  sintaks masa depan hanya berada di komentar.

## Paket

Paket v0.18.3 tanpa hex editor: `.deb` ARM64, zip aarch64,
zip Linux x86_64, zip Windows AMD64, zip uji Windows, zip
contoh saja, source terpisah, source IDE v0.18.2 terpisah,
skrip pasang/uji v0.18.3, dan SHA256SUMS. Skrip/paket v0.18.2
jangan dipakai untuk v0.18.3.

## Bukti dan batas

Suite contoh 276/276 lulus; tembung kunci 29/29, Hansip 69/69,
typeck 94/94, tahap4a 459/459, tahap4b 777/777 (1 dilewati
opsional). Bootstrap gen1=gen2=gen3 byte-identik di VM Linux
x86_64. Paket diaudit dari ekstraksi bersih dan pemasangan
HOME pura-pura lulus; hash final ada di
`jowo-0.18.3-SHA256SUMS.txt` di samping paket. Bukti
VM/Xvfb/Wine/qemu bukan bukti HP ARM64 dan PC
Windows sungguhan. Kompile IDE v0.18.2 di perangkat pengguna
sudah terbukti normal sebelumnya, tetapi tampilannya dinilai
kuno dan banyak button duplikat; v0.18.3 tidak mengklaim IDE
baru atau perbaikan tampilan.
