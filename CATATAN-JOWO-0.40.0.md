# Catatan Jowo v0.40.0

Rilis ini memperbaiki tiga laporan pemakaian Laras dan IDE:

1. Bangun Laras dari IDE menghasilkan binari, tetapi hasilnya
   sulit ditemukan.
2. Galat template `.cithakan` tidak muncul di IDE.
3. `jowo bangun inti.jowo` di proyek Laras dijawab saran membuat
   `jowo.proyek`, padahal proyek Laras memakai `laras.konfig`.

Sekalian diputuskan: berkas `.jowo` apa pun di folder mana pun
bisa dikompile tanpa proyek. `jowo.proyek` sekarang hanya
konfigurasi opsional untuk program yang tumbuh besar, bukan
syarat.

## Bangun tanpa proyek

```bash
jowo bangun program.jowo
jowo bangun /jalur/program.jowo --target aarch64-unknown-linux-gnu
jowo bangun program.jowo -o hasilku
```

Hasil bawaan ditulis di samping berkasnya, dengan nama berkas
tanpa `.jowo` (target Windows menjadi `.exe`). Impor relatif
dicari dari folder berkas itu, dan pustaka bawaan tetap
ditemukan dari binari `jowo`-nya. Di IDE, Bangun berkas lepas
di folder acak juga menghasilkan binari di samping berkas dan
pohon proyek disegarkan supaya binarinya langsung terlihat.

Di folder proyek `jowo.proyek`, `jowo bangun` tanpa nama berkas
tetap mengompile proyek menjadi `asil/<nama>`.

## Proyek Laras

Di proyek Laras, ketiga bentuk ini sekarang berhasil sebagai
aplikasi Laras utuh:

```bash
jowo laras bangun
jowo bangun inti.jowo
jowo bangun ../inti.jowo   # dari subfolder proyek
```

Dua bentuk terakhir diteruskan menjadi
`jowo laras bangun <akar proyek>` dengan pemberitahuan yang
menyebut `laras.konfig`-nya. Semua template dikompile lebih
dulu dan binari masuk `asil/<jeneng>`. Perintah yang paling
jelas untuk Laras tetap `jowo laras bangun`.

Di IDE (Raster, HTML/CSS, dan Native):

- Jalan, Bangun, dan Hansip/Priksa menyimpan **semua** tab
  kotor di proyek Laras lebih dulu, bukan hanya tab aktif.
  Jadi template rusak di tab lain tidak lagi lolos diam-diam.
- Bangun menampilkan jalur persis dan ukuran binari di panel,
  dan folder `asil/` tampil terbuka di pohon proyek.
- Tab `cithakan_kompile.jowo` yang bersih disegarkan sesudah
  Jalan/Bangun/Priksa; tab yang sedang diedit tidak ditimpa,
  hanya diberi peringatan karena berkas itu hasil generate.
- Hansip dari berkas mana pun di proyek Laras menjalankan
  pemeriksaan Laras utuh, termasuk semua template.

## Template rusak sekarang gagal dengan jelas

Sebelumnya, template rusak yang tidak terikat data bertipe
dijadikan fallback render dinamis, jadi bangun tetap sukses
dan galatnya tidak terasa. Sekarang template yang rusak
menggagalkan Jalan, Bangun, dan Priksa/Hansip: sintaks atau
ekspresi salah, rangka/kalebu/komponen yang tidak ada atau
berputar, dependensi keluar akar cithakan, interpolasi di
tempat yang tidak aman, dan field template bertipe yang
hilang atau salah tipe. Pesannya menyebut berkas dan
barisnya, sebabnya, dan cara memperbaikinya (`Ndandani:`).
Binari baru tidak dibuat dan binari lama tidak ditimpa;
panel IDE menyatakan binari lama tidak diperbarui.

Fallback dinamis hanya tinggal untuk template yang sah tetapi
belum aman diterbitkan sebagai render langsung, dan selalu
dicatat dengan label alasannya. Mode `pangembangan` tetap
render dinamis supaya suntingan template langsung terlihat,
tetapi semua template tetap divalidasi sebelum server jalan.

Ringkasan `Laras: cithakan terkompile ..., fallback ...`
sekarang selalu tampil, termasuk bangun ulang yang hasil
generate-nya tidak berubah.

## Memasang

Di HP (Ubuntu/Debian ARM64), letakkan paket dan skripnya di
satu folder, lalu:

```bash
bash pasang-jowo-0.40.0.sh && bash uji-jowo-0.40.0.sh
```

Membangun kompiler dari source di HP:

```bash
bash bootstrap-jowo-0.40.0.sh
```

dengan `jowo-0.40.0-source.tar.gz` di folder yang sama.
Kompiler, editor, dan alat Jowo dibangun dengan Jowo sendiri;
memakai dan membangun Jowo tidak membutuhkan Rust (nol Rust
di paket dan source rilis).

## Hasil uji

Angka hasil uji rilis ini ditulis di README dan ringkasan
hasil uji yang menyertai paket. Batasnya tetap sama seperti
rilis sebelumnya: bukti utama dari VM Linux x86_64 (loopback
dan Xvfb), belum terbukti di HP Android dan PC Windows
sungguhan untuk versi ini, dan belum ada audit keamanan
independen.
