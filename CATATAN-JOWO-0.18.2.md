# Catatan Jowo v0.18.2 — perombakan IDE Glossy

Jowo v0.18.2 adalah rilis sesudah v0.18.1 tema Kaca Perak.
Pengguna menilai Kaca Perak kurang bagus dan memberi contoh
gambar IDE kaca teal glossy; rilis ini menerapkan arah itu ke
IDE Jowo sungguhan dengan identitas tetap Jowo (merek, logo,
dan nama pada gambar contoh tidak disalin).

Ini perombakan tampilan dan struktur source IDE. Bahasa,
sintaks, Hansip, backend, dan deklarasi API pustaka tidak
berubah dari v0.18.1; modul `trapan` (13 deklarasi) dan
sembilan modul utama lain tetap persis, begitu juga `webkit`
62 dan `webview2` 20. Program lama tetap jalan. Catatan
v0.18.1 tetap dipertahankan apa adanya:
[CATATAN-JOWO-0.18.1.md](CATATAN-JOWO-0.18.1.md). Bab belajar
editornya di [dokumentasi/17-editor.md](dokumentasi/17-editor.md).

Paket pengguna tetap pola v0.15.1–v0.18.1 **tanpa hex
editor**: cukup IDE Jowo berikon desktop dan `jowo` sebagai
inti, plus pendamping `jowo-ngarep` dan `jowo-rust` (mode
kompatibilitas `--backend=rust`, tetap butuh rustc) yang
dijelaskan terus terang. `.deb` dan source terpisah, zip
memuat versi pada namanya, source IDE terpisah menjadi zip
tersendiri, dan tiap skrip `pasang-jowo-<versi>.sh` /
`uji-jowo-<versi>.sh` hanya untuk paket versinya sendiri.
Binari dan folder `pustaka/` wajib satu versi dan tetap
bersama; paket/skrip v0.18.1 jangan dipakai untuk v0.18.2.

## Yang baru

### 1. IDE kaca teal glossy, gaya Glossy/Terang/Gelap

- Header identitas Jowo IDE + versi/gaya, pencarian tengah,
  tombol pill terang Buka, Simpan, Jalan (aksen teal),
  Bangun, Tema, nama proyek, dan pilihan segmen
  **Glossy/Terang/Gelap** yang juga ada di menu
  **Tampilan > Gaya: Glossy/Terang/Gelap** dan pill Tema.
- Panel sidebar, editor, dan panel bawah terpisah membulat
  dengan garis cyan tipis; gradasi/sorotan diagonal halus di
  Linux GTK3. Area kode tetap dominan dan terbaca pada
  1180x760 maupun 1024x640.
- Pilihan gaya disimpan antarjalan bersama proyek terakhir
  dan berkas terakhir (Linux
  `$XDG_CONFIG_HOME/jowo/editor-pengaturan.txt` atau
  `$HOME/.config/jowo/editor-pengaturan.txt`, Windows
  `%APPDATA%\Jowo\editor-pengaturan.txt`). Pengaturan lama
  dimigrasi aman: `kaca-perak` menjadi Glossy, `padhang`
  menjadi Terang, `peteng` menjadi Gelap. Tanpa argumen,
  editor membuka proyek dan berkas terakhir bila masih ada.

### 2. Fungsi nyata: Ctrl+P, STRUKTUR, minimap, panel bertab

- **Pencarian Ctrl+P** benar-benar mencari berkas proyek
  (rekursif maks 6 tingkat, maks 60 hasil, folder
  tersembunyi/.git/target/node_modules dilewati), perintah
  IDE, dan Bantuan; klik hasil membuka berkas, menjalankan
  perintah, atau membuka Bantuan. Escape menutup hasil dan
  fokus kembali ke kode.
- Sidebar **PROYEK** pohon berkas dan **STRUKTUR** daftar
  deklarasi/wangun berkas aktif yang bisa diklik untuk
  lompat, dengan status Hansip nyata di bawahnya. Tidak ada
  Git palsu.
- Tab membulat, breadcrumb jalur/fungsi, nomor baris,
  sintaks cerah, baris aktif, dan **minimap** kanan papan
  kode mungil (font 5px, pewarnaan sama) yang bisa diklik
  untuk lompat baris. Minimap bukan kanvas karena kanvas
  `gui` tidak didukung di Windows; papan kode bekerja sama
  di Linux dan Windows. Minimap dan STRUKTUR
  diperbarui dengan debounce, dan berkas lebih dari
  2.000 baris minimapnya dimatikan bertanda jelas supaya
  editor tidak macet.
- Panel bawah bertab sesuai fungsi nyata: **Jalan** (hasil
  Jalan/Bangun terakhir), **Weton** (semua kabar editor),
  **Masalah** (baris galat/peling piranti terakhir), dan
  **Hansip** (hasil Priksa Hansip terakhir). Tidak ada AI
  Asisten atau Terminal palsu; Bantuan berisi cerita kenapa
  Jowo dibuat tetap ada.
- Status bar glossy: berkas, cacah masalah, baris/kolom,
  UTF-8, Jowo, gaya, dan siap.
- Semua fungsi lama tetap: banyak tab, pohon berkas,
  buka/simpan, kompile/jalankan di latar dengan weton
  mengalir, Hansip, Rapikake, Peling, cithakan, pintasan.

### 3. Struktur source IDE: inti + tampilan + src/data

Source IDE dipecah menjadi pola resmi contoh aplikasi Jowo:

```text
contoh/editor_jowo/
  inti.jowo       pintu masuk tipis, alur utama, callback
  tampilan.jowo   seluruh antarmuka, tema, tata letak, widget
  src/data.jowo   pengaturan tema, proyek/berkas terakhir,
                  cithakan, teks Bantuan (tanpa UI)
  src/kahanan.jowo  wangun keadaan editor
  src/aksi.jowo     tumindak editor
  src/logika.jowo   fungsi murni jalur/struktur/pencarian
  README.md
```

`utama.jowo` lama dihapus dan semua rujukan aktif
build/uji/paket/dokumentasi dipindah ke `inti.jowo`.
Impor data memakai `nganggo "src/data.jowo" dadi data_editor`
karena `data` adalah modul baku. Kompile source IDE dari
`inti.jowo`; folder `src/` wajib ikut.

### 4. Batas jujur per platform

- Linux GTK3: gradasi glossy penuh; blur latar dan
  transparansi sejati tidak dijanjikan, dan di proot HP
  panel tampil teal gelap terbaca tanpa blur.
- Windows: padanan solid teal/perak bersudut
  membulat tanpa gradasi, blur, atau transparansi (parser
  CSS Win32 hanya warna solid, border, dan radius).
- Aplikasi `trapan` Windows tetap butuh WebView2 Runtime
  dan tidak jalan tanpa WebView2 Runtime; IDE-nya sendiri Win32 native.

### 5. Source IDE terpisah, bisa dikompile sendiri

`ide-jowo-source-v0.18.2.zip` berisi struktur persis
`inti.jowo`, `tampilan.jowo`, `src/data.jowo`,
`src/kahanan.jowo`, `src/aksi.jowo`, `src/logika.jowo`,
README, ikon, dan berkas .desktop. README di dalamnya
berisi perintah kompile siap salin-tempel untuk
Ubuntu/Debian aarch64 dan Windows.

### 6. Dokumentasi

Dokumentasi Indonesia diperbarui: bab editor
`dokumentasi/17-editor.md` menjelaskan struktur
inti/tampilan/src/data sebagai pola resmi, cara kompile,
gaya dan migrasi, Ctrl+P/STRUKTUR/minimap/panel, dan batas
platform satu per satu untuk pemula.

## Prasyarat dan batas bukti

- Editor Linux butuh GTK3 dan glibc >= 2.39; kompiler dan
  backend asli tidak butuh rustc/cc/as/ld. Mode
  `--backend=rust` lewat `jowo-rust` tetap butuh rustc.
- Bukti rilis ini dari VM Linux x86_64, Xvfb, Wine, dan
  qemu aarch64. HP Android, PC Windows
  sungguhan belum membuktikan v0.18.2 sebelum uji nyata di
  sana; editor v0.15.1 terbukti jalan lancar di Ubuntu HP
  pengguna, dan Kasir/`gui_jowo.exe`/kompile backend asli
  terbukti di Windows pada versi lama.

## Hasil uji dan ukuran

Bukti VM Linux x86_64, Xvfb, Wine, dan qemu:

- Suite editor Linux **211 pemeriksaan lulus** (banyak tab,
  pohon, buka/simpan, kompile/jalan latar, Hansip, Rapikake,
  Peling, cithakan, siklus gaya, migrasi `kaca-perak` menjadi
  Glossy, Ctrl+P membuka `src/data.jowo`, klik STRUKTUR,
  klik minimap, panel Masalah/Hansip, pengaturan tersimpan,
  1180x760 dan 1024x640).
- Suite tema Glossy **172 pemeriksaan lulus** Linux +
  Windows/Wine (Glossy/Terang/Gelap, persistensi tiga jalan,
  Bantuan, screenshot 1180x760 + 1024x640 dua platform).
- Suite editor Windows/Wine **83 pemeriksaan lulus** dan
  gui Windows editor **115 pemeriksaan lulus**; editor
  Windows dibangun backend asli sama seperti paket. Selama
  pengujian ini tiga bug runtime Windows lama ditemukan dan
  diperbaiki: teks papan Unicode rusak karena potong per
  bita, pintasan Ctrl tidak terbaca dari GetKeyState Wine,
  dan minimap melebar 320px karena `atur_ukuran` hanya
  minimum.
- Regresi: trapan **96/96**, Hansip **69/69**, tahap3e
  **26/26**, tahap4a **459/459**, tahap4b **777/777**,
  tahap5 **19/19**, optimasi kompiler **32/32**, optimasi
  ngarep **11/11**, cargo test **12 lulus**.
- Bootstrap kompiler gen2 = gen3 byte-identik
  (7.976.320 byte) di VM Linux x86_64; kompiler dan runtime
  bahasa tidak berubah selain perbaikan gui Windows di atas.
- Ukuran editor sekitar: Linux x86_64 906 KB, aarch64
  1,52 MB, Windows 1,16 MB.
- Paket tanpa hex editor dan tanpa
  `contoh/editor_jowo/utama.jowo` lama di semua stage;
  source IDE zip berisi struktur persis dan terkompile dari
  ekstraksi bersih. SHA256SUMS menyertai paket.

HP Android, PC Windows sungguhan belum
membuktikan v0.18.2; label itu tidak diklaim sebelum uji
nyata di sana.
