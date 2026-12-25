# Catatan Jowo v0.45.1

Jowo v0.45.1 adalah rilis perbaikan kecil di atas v0.45.0.
Fokusnya dua hal yang terasa langsung saat memakai editor
di HP: ikon IDE yang benar-benar bisa dibuka, dan membuka
folder proyek yang lancar. Tidak ada kata kunci baru; tetap
57 kata aktif/kontekstual, `umom` pengubah. Paket dan source
tetap nol Rust: tidak ada berkas `.rs`, Cargo, atau binari
Rust di dalamnya.

Rilis ini hanya menyediakan paket **aarch64 dan source**.
Paket platform lain tidak dibuat kali ini; dukungan itu
ditambah lagi nanti kalau versinya sudah matang. Isi
rilisnya:

- `jowo-0.45.1-aarch64.deb` — paket Linux ARM64.
- `jowo-0.45.1-source.tar.gz` — source lengkap.
- `ide-jowo-source-v0.45.1.tar.gz` — source editor saja,
  siap dikompile sendiri.
- `contoh-jowo-v0.45.1.tar.gz` — contoh-contoh saja.
- `pasang-jowo-0.45.1.sh`, `uji-jowo-0.45.1.sh`, dan
  `bootstrap-jowo-0.45.1.sh` — skrip pasang, uji, dan
  membangun kompiler dari source.
- `jowo-0.45.1-SHA256SUMS.txt` — sidik jari SHA-256 semua
  berkas di atas.

## Ikon IDE bisa dibuka

Sebelumnya ikon editor bisa tampak ada tetapi tidak bisa
dibuka: launcher-nya bergantung pada `PATH` sesi desktop,
padahal di lingkungan Linux di HP `PATH` tampilan grafis
sering tidak memuat folder perintah pengguna. Sekarang:

- Launcher di dalam paket `.deb` memakai jalur absolut
  `/usr/bin/jowo-editor`.
- Pemasangan tanpa root menulis launcher ke menu aplikasi
  pengguna (`~/.local/share/applications/`) dan, bila
  foldernya ada, salinannya ke `~/Desktop`. Keduanya
  memakai jalur absolut ke `~/.local/bin/jowo-editor`
  (dikutip, jadi folder rumah yang namanya ber-spasi tetap
  jalan), diberi izin eksekusi, dan cache menu disegarkan
  bila alatnya tersedia.
- Skrip pasang tetap menguji binari hasil ekstrak sebelum
  menukar pemasangan lama, jadi paket yang tidak bisa
  jalan di mesin itu ditolak tanpa merusak pemasangan
  yang sudah ada.

## Membuka folder ala editor modern

Tombol **Buka Folder** (Ctrl+O) sekarang membuka dialog
pemilih folder satu tingkat demi satu tingkat: klik folder
untuk masuk, tombol Induk untuk naik, atau ketik jalurnya
langsung lalu pilih **Buka Folder Ini**. Folder yang
terakhir dibuka (sampai lima) ditampilkan di dialog yang
sama, jadi proyek yang sering dipakai tinggal diklik.

Di sidebar, pohon berkas dimuat seperlunya: isi sebuah
folder baru dibaca saat folder itu dibuka, lalu disimpan
di cache, jadi menutup dan membuka lagi folder yang sama
tidak membaca cakram berulang-ulang. Ctrl+P mencari berkas
di seluruh folder proyek dari cache daftar berkas dan bisa
disaring sambil mengetik.

Autocomplete juga lebih hemat: saran otomatis saat
mengetik hanya muncul untuk berkas sampai 16 KB. Di berkas
yang lebih besar saran tidak lagi dipindai setiap ketukan,
tetapi Ctrl+Space tetap bisa memintanya kapan pun. Simbol
berkas disimpan di cache supaya saran berikutnya cepat.

Uji regresi khusus perilaku ini lulus 32/32 di mesin
pengembangan. Angka kelancaran yang terukur di VM:
membuka dialog folder berisi 2.000 berkas turun dari
sekitar 146 milidetik menjadi 1–2 milidetik, dan mengetik
di berkas besar turun dari 48,3 menjadi 13,3 milidetik
pada harness pengukurnya. Angka itu hasil ukur VM, bukan
janji kecepatan di HP.

## Yang tetap dari v0.45.0

Kompile inkremental, `jowo lsp` dan autocomplete,
dependensi dari registry direktori/HTTP statis yang
ditunjuk pengguna sendiri (tidak ada registry internet
publik bawaan), dan perbaikan Bus error binari aarch64
dari v0.44.1 semuanya tetap. Panduan kompile inkremental,
LSP, dan registry ada di
[dokumentasi/31-inkremental-lsp-registry.md](dokumentasi/31-inkremental-lsp-registry.md).

## Batas bukti

Bukti v0.45.1 berasal dari VM Linux x86_64, qemu aarch64,
dan Xvfb di mesin pengembangan: bootstrap dari ekstraksi
bersih source, suite regresi, audit paket, dan audit
ekstraksi bersih. Menjalankan v0.45.1 di HP Android
sungguhan belum terbukti untuk versi ini, termasuk ikon
desktop dan dialog buka folder di lingkungan grafis HP.
Ini juga bukan klaim aman mutlak dan bukan audit
independen.

## Memasang

Di Ubuntu/Debian ARM64 HP, letakkan
`jowo-0.45.1-aarch64.deb`, `pasang-jowo-0.45.1.sh`, dan
`uji-jowo-0.45.1.sh` di satu folder, lalu:

```bash
bash pasang-jowo-0.45.1.sh && bash uji-jowo-0.45.1.sh
bash bootstrap-jowo-0.45.1.sh
```

Perintah terakhir membangun kompiler dari source dan
membutuhkan `jowo-0.45.1-source.tar.gz` di folder yang
sama. Jangan memakai skrip atau paket versi lama untuk
v0.45.1, dan jangan mencampur binari satu versi dengan
folder `pustaka/` versi lain.
