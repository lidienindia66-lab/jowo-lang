# Arsip Jowo

> Catatan versi: aplikasi contoh ini hadir sejak Jowo
> v0.48.0, bersama modul `zstd`.

Aplikasi arsip berkas yang ditulis dengan Jowo: berkas dan
folder dikompresi dengan modul `zstd`, dan bila diberi sandi
seluruh isi arsip — termasuk daftar nama berkasnya —
dienkripsi AES-256-GCM dengan kunci turunan sandi.

Syarat jalan: pustaka Zstandard sistem, `libzstd.so.1` di
Linux atau `libzstd.dll` 64-bit di samping program di
Windows. Pustaka itu tidak dibundel Jowo; di Linux paket
Jowo menyatakannya sebagai Suggests/Recommends, jadi pasang
paket pustaka Zstandard dari pengelola paket distribusimu
bila belum ada. Bila pustakanya tidak ada, aplikasi
berhenti dengan galat yang jelas.

## Perintah

```bash
arsip-jowo gawe <arsip> <berkas/folder...> [--sandi]
arsip-jowo bukak <arsip> <tujuan> [--sandi]
arsip-jowo daftar <arsip> [--sandi]
arsip-jowo --uji-diri [folder-uji]
arsip-jowo --bantuan
```

Contoh:

```bash
arsip-jowo gawe cathetan.jarsip cathetan.txt folder-foto
arsip-jowo daftar cathetan.jarsip
arsip-jowo bukak cathetan.jarsip hasil-bukak

arsip-jowo gawe rahasia.jarsip dokumen --sandi
arsip-jowo daftar rahasia.jarsip --sandi
arsip-jowo bukak rahasia.jarsip hasil-bukak --sandi
```

Sandi diminta lewat terminal (tidak ditulis di baris
perintah, jadi tidak masuk riwayat shell). Saat membuat
arsip bersandi, sandi diminta dua kali dan paling sedikit
8 aksara. Sandi yang hilang tidak bisa dipulihkan.

Folder diarsipkan beserta isinya secara rekursif, termasuk
folder kosong. Tautan simbolik tidak diarsipkan dan tidak
diikuti; arsipkan berkas aslinya.

## Format arsip

Berkas arsip diawali tanda `JOWOARS1`, lalu kepala kecil
(jenis polos/sandi, uyah acak bila bersandi, SHA-256
muatan) dan satu baris muatan. Muatan sebelum dikompresi
berisi daftar entri: jenis, ukuran, SHA-256 isi, nama, dan
isi berkas (bita diwakili base64url, mengikuti kebiasaan
API `*_bita` modul `layanan` dan kontrak modul `zstd`).

- **Tanpa sandi:** muatan dikompresi zstd. Integritas
  dijaga SHA-256 muatan dan SHA-256 setiap berkas; arsip
  yang diubah ditolak sebelum dibuka.
- **Bersandi:** seluruh hasil kompresi dienkripsi
  AES-256-GCM (`kripto_enkripsi_bita`) dengan kunci dari
  `kripto_kunci_saka_sandi(sandi, uyah)` dan uyah acak
  16 bita yang disimpan di kepala arsip. Daftar nama
  berkas ikut terenkripsi, jadi tidak terbaca tanpa sandi.
  Sandi salah dan arsip yang diubah sama-sama gagal
  dekripsi.

## Keamanan membuka arsip

Sebelum berkas apa pun ditulis, semua entri diperiksa:

- nama absolut, `..`, komponen kosong/titik, garis miring
  terbalik, dan awalan kandar seperti `C:` ditolak;
- nama ganda ditolak;
- ukuran harus cocok dengan isi dan SHA-256 harus cocok;
- total isi hasil ekstrak dibatasi **256 MiB** dan
  dekompresi dibatasi wates, jadi arsip bom ditolak;
- jalur tujuan yang melewati tautan simbolik ditolak,
  supaya ekstrak tidak keluar dari folder tujuan.

## Batas yang perlu diketahui

- Satu berkas paling besar 16 MiB dan satu arsip paling
  besar 16 MiB (batas baca `layanan`). Arsipkan lebih
  sedikit berkas sekali jalan bila melewati batas; galatnya
  dijelaskan, tidak gagal diam-diam.
- Total isi satu arsip paling besar 256 MiB.
- Izin berkas, pemilik, dan waktu ubah tidak disimpan;
  yang disimpan nama, ukuran, SHA-256, dan isi.
- Arsip polos bukan rahasia: siapa pun yang punya berkasnya
  bisa mendaftar dan membukanya. Pakai `--sandi` untuk
  isi yang rahasia.

## Kompile dan pasang

Butuh kompiler Jowo v0.48.0 atau lebih baru yang sudah
punya modul `zstd` (`nganggo zstd`, `zstd.kompres`,
`zstd.bukak`) dan modul `layanan` untuk kripto. Folder `pustaka/` kompiler wajib
tetap di samping binari `jowo`.

```bash
jowo inti.jowo -o arsip-jowo
./arsip-jowo --uji-diri
```

Atau pasang sekalian dengan ikon di Desktop dan menu
aplikasi (skrip mencari berkasnya sendiri dan kompiler
`jowo` di PATH atau di folder home):

```bash
bash pasang-arsip-jowo.sh
bash uji-arsip-jowo.sh
```

Ikon membuka terminal berisi bantuan perintah, karena
Arsip Jowo adalah aplikasi baris perintah. Peluncurnya
mencatat setiap peluncuran ke
`~/.cache/arsip-jowo/launcher.log`, jadi kegagalan tidak
hilang diam-diam.

## Uji diri

`arsip-jowo --uji-diri [folder-uji]` menjalankan uji tanpa
terminal interaktif: nama aman dan traversal, muatan bom,
arsip polos dan bersandi (buat, daftar, buka, bandingkan
isi teks/biner/folder kosong), nama dan isi tidak terbaca
di arsip bersandi, sandi salah ditolak, dan arsip yang
diubah ditolak. Hasilnya ditulis ke `hasil-uji-diri.txt`
di folder uji dan kode keluarnya bukan nol bila ada yang
gagal.
