# Folder unduhan Ruang Jowo

Folder ini tempat berkas rilis nyata diletakkan saat deploy.
Isinya **tidak ikut** arsip .tar.gz contoh dan tidak ditanam ke repo:
paket rilis besar bukan bagian contoh ini.

## Cara mengisi

Salin berkas rilis v0.34.0 dari paket rilis ke folder ini,
persis namanya:

```text
jowo-0.34.0-aarch64.deb
pasang-jowo-0.34.0.sh
uji-jowo-0.34.0.sh
bootstrap-jowo-0.34.0.sh
jowo-0.34.0-amd64.deb
jowo-windows-amd64-v0.34.0.tar.gz
contoh-jowo-v0.34.0.tar.gz
jowo-0.34.0-source.tar.gz
ide-jowo-source-v0.34.0.tar.gz
jowo-0.34.0-SHA256SUMS.txt
```

Contoh dari folder paket rilis di mesin yang sama:

```bash
cp jowo-0.34.0-aarch64.deb pasang-jowo-0.34.0.sh uji-jowo-0.34.0.sh contoh-ruang-jowo/unduhan/
```

Sesudah berkas ada, halaman `/unduh` menampilkan ukuran dan
SHA-256 yang dihitung dari berkas nyata di folder ini, dan
tombol unduhnya bekerja. Berkas yang belum diletakkan
ditampilkan sebagai belum tersedia, tanpa tombol palsu.

Daftar putih rute `/unduh/<nama-berkas>` adalah baris aktif
tabel `rilis_unduhan` (dikelola admin di `/kelola/rilis`)
ditambah validasi nama berkas ketat. Nama di luar daftar
aktif ditolak, termasuk percobaan traversal seperti `../`
atau `%2e%2e`.

Catatan jujur: berkas teks (`.sh`, `.txt`) dikirim pangolah
dengan `Content-Disposition: attachment`. Berkas biner
(`.tar.gz`, `.deb`) dialihkan ke berkas statis `/berkas-rilis/`
supaya byte-nya utuh (isi respons tulisan Jowo adalah UTF-8);
header `Content-Disposition` pada respons akhir biner belum
ada sampai framework menyediakan API kirim berkas biner.
