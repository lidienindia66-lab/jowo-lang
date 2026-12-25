# Contoh Kasir Jowo

Ini contoh aplikasi kasir yang ditulis dengan Jowo dan
disesuaikan untuk **Jowo v0.45.2**. Bukan contoh main-main:
aplikasinya nyata dan bisa dipakai untuk toko kecil.

Isinya:

- Dasbor ringkasan penjualan dan stok.
- Halaman kasir dengan keranjang, kategori, pencarian
  barcode/SKU, diskon, uang diterima dan kembalian,
  pembayaran Tunai/QRIS/Transfer (pencatatan metode),
  tahan keranjang, dan struk teks.
- Stok produk: tambah, edit, nonaktifkan, stok masuk/keluar,
  dan opname.
- Penjualan: cari, batalkan, retur, dan ekspor CSV.
- Laporan harian/7 hari/30 hari/semua, barang terlaris,
  dan stok menipis.
- Pengaturan nama toko dan data contoh.

Data disimpan lokal dalam satu berkas JSON di folder
`data-kasir-jowo` di samping aplikasi, lengkap dengan
cadangan `.bak` yang ditulis atomik. Tidak butuh internet
dan tidak butuh akun.

## Struktur

```text
contoh-kasir/
  inti.jowo        pintu masuk + antarmuka (modul gui)
  src/
    logika.jowo    logika kasir dan penyimpanan data
  README.md        berkas ini
```

Antarmukanya memakai modul `gui`, jadi di Windows tampil
sebagai aplikasi Win32 asli dan di Linux sebagai GTK3 asli,
dari source yang sama.

## Cara kompile

Butuh Jowo v0.45.2 terpasang. Dari folder ini:

```bash
# Linux (arsitektur mesinmu sendiri)
jowo bangun inti.jowo -o kasir-jowo

# Linux aarch64
jowo bangun --target aarch64-unknown-linux-musl inti.jowo -o kasir-jowo-aarch64

# Windows x86_64
jowo bangun --target x86_64-pc-windows-gnu inti.jowo -o kasir-jowo.exe
```

Lalu jalankan binarinya:

```bash
./kasir-jowo
```

Di Linux, tampilan GTK3 membutuhkan pustaka GTK3 sistem.
Di Windows tidak ada yang perlu dipasang tambahan.

## Uji diri

Aplikasi ini punya uji logika dan penyimpanan bawaan
tanpa membuka jendela:

```bash
./kasir-jowo --uji-diri folder-uji
```

Hasilnya ditulis ke `folder-uji/hasil-uji-diri.txt`.
Pada Jowo v0.45.2 uji dirinya **96 lulus, 0 gagal**.

## Catatan jujur

- Cetak struk langsung ke printer belum ada; struk bisa
  disalin atau disimpan sebagai teks.
- QRIS dan Transfer hanya pencatatan metode pembayaran,
  bukan gateway pembayaran.
- Satu proses sebisa mungkin: berkas kunci di folder data
  membuat proses kedua terbuka terkunci tanpa bisa
  mengubah data.
