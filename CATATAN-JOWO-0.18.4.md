# Catatan rilis Jowo v0.18.4 — `mandheg`/`terusake` kontekstual

Jowo v0.18.4 mengaktifkan dua kata cadangan Prioritas A,
`mandheg` dan `terusake`, sebagai kata kontekstual. IDE tetap
IDE Jowo v0.18.2 kaca teal glossy; pekerjaan IDE baru tetap
dihentikan dan tidak termasuk rilis ini.

## Yang berubah

- `mandheg` aktif kontekstual: pernyataan tersendiri di dalam
  perulangan yang keluar seketika dari perulangan terdalam.
  Kode sesudah `mandheg` di badan perulangan tidak dijalankan.
- `terusake` aktif kontekstual: pernyataan tersendiri di dalam
  perulangan yang melewati sisa putaran ini dan lanjut ke
  putaran berikutnya. Pada `kanggo` rentang indeks tetap naik
  seperti biasa (tidak macet), pada `kanggo` koleksi lanjut ke
  isi berikutnya, pada `nalika` syarat diperiksa lagi.
- Keduanya hanya menunjuk perulangan terdalam. Label `tandha`
  belum aktif, jadi belum ada bentuk berlabel untuk menunjuk
  perulangan luar.
- Di luar perulangan — termasuk di dalam deklarasi tanpa
  perulangan dan di dalam closure di dalam perulangan —
  `mandheg`/`terusake` ditolak Hansip dengan pesan Bosok dan
  tidak menghasilkan binari.
- Karena kontekstual, nama lama tetap jalan di posisi lain:
  variabel `mandheg`/`terusake`, fungsi `mandheg()`, tetepan
  `mandheg = bener` di dalam `nalika`, dan pemakaian sebagai
  nilai tidak berubah makna. Tidak ada migrasi yang dibutuhkan.
- Berlaku sama di backend asli dan `--backend=rust`.
- Hitungan kata khusus menjadi **57**: 40 aktif/kontekstual
  (21 inti + 6 resmi tambahan + 13 kontekstual) + 17 cadangan
  belum aktif (`tetep`, `publik`, `modul`, `makro`, `bebaya`,
  `njaba`, `ngasilake`, `coba`, `gabungan`, `paket`, `gawan`,
  `ngendi`, `dhewe`, `tandha`, `abstrak`, `warisan`, `aman`).
  Ini bukan 57 kata kunci inti.
- Contoh aktif baru `contoh/03-kontekstual/10-mandheg.jowo`
  dan `contoh/03-kontekstual/11-terusake.jowo`; berkas
  cadangan lama `contoh/04-cadangan/01-mandheg.jowo` dan
  `02-terusake.jowo` dihapus dan 17 berkas cadangan tersisa
  dinomori ulang `01`–`17`. Komentar contoh bahasa Indonesia;
  kode dan keluaran bahasa Jawa.
- Suite baru `uji/mandheg_terusake_e2e.py` (terdaftar di
  `uji/kabeh.py`) memeriksa `nalika`/`kanggo` rentang/koleksi,
  perulangan bersarang terdalam, `yen`/`liyane`, `cocogake`,
  kode sesudah `mandheg`, penolakan Bosok di luar perulangan,
  nama lama, drop/pinjam sederhana, dan kesamaan keluaran
  backend asli dengan `--backend=rust` untuk kasus inti.
  `uji/contoh_kata_e2e.py` diperbarui ke 40 + 17.

## Paket

Paket v0.18.4 tanpa hex editor: `.deb` ARM64, zip aarch64,
zip Linux x86_64, zip Windows AMD64, zip uji Windows, zip
contoh saja, source terpisah, source IDE v0.18.2 terpisah,
skrip pasang/uji v0.18.4, dan SHA256SUMS. Skrip/paket v0.18.3
jangan dipakai untuk v0.18.4.

## Bukti dan batas

Bukti VM Linux x86_64: suite `mandheg_terusake_e2e.py` 19/19
(binari inti tulisan Jowo dan backend Rust memberi keluaran
sama untuk kasus inti), `contoh_kata_e2e.py` 276/276,
`hansip_e2e.py` 69/69, `typeck_e2e.py` 94/94,
`tembung_kunci_e2e.py` 29/29, `tahap4a_e2e.py` 459/459,
`tahap4b_e2e.py` 777/777 (1 dilewati opsional), bootstrap
gen3=gen4 byte-identik di VM Linux x86_64, ekstraksi bersih
zip Linux (Hansip, kompile backend asli, jalan contoh
`10-mandheg`/`11-terusake`), .deb diekstrak ke HOME pura-pura
(contoh baru ada, binari aarch64, tanpa hex editor), zip uji
Paket Windows diekstrak bersih dan `jowo.exe --version` +
kompile/jalan `mandheg-terusake.exe` lulus di Wine
(`HASIL: LULUS`), SHA256SUMS semua OK. Suite penuh
`uji/kabeh.py` tidak dijalankan pada rilis ini.
Bukti VM/Wine bukan bukti HP ARM64, atau
PC Windows sungguhan. Kompile IDE v0.18.2 di perangkat pengguna
sudah terbukti normal sebelumnya, tetapi tampilannya dinilai
kuno dan banyak button duplikat; v0.18.4 tidak mengklaim IDE
baru atau perbaikan tampilan.
