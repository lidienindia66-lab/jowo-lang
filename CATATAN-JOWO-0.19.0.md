# Catatan rilis Jowo v0.19.0 — IDE Hitam Perak

Jowo v0.19.0 adalah perombakan IDE di atas v0.18.4. Bahasa
tidak berubah: tetap 40 kata aktif/kontekstual + 17 cadangan
= 57 kata khusus, `mandheg`/`terusake` aktif kontekstual sejak
v0.18.4. Riwayatnya: kompile IDE v0.18.2 kaca teal glossy
terbukti normal di perangkat pengguna pada 21 Desember 2026,
tetapi tampilannya dinilai kuno dan banyak button duplikat.
Pengguna memilih arah baru — tampilan HTML/CSS + native
cadangan agar tetap jalan di perangkat pengguna, warna bawaan hitam
perak, sidebar dan panel bawah bisa disembunyikan, tanpa
minimap, tema lewat satu button Tema, target Bangun dipilih di
dalam IDE — lalu memerintahkan IDE itu dibuat. Inilah hasilnya.

## Yang berubah

- **IDE Hitam Perak, HTML/CSS utama + native cadangan.**
  Tampilan utama HTML/CSS lewat modul `trapan`
  (`ide-jowo/aset/index.html` + `gaya.css` + `aplikasi.js`),
  native cadangan GTK3 Linux/Win32 Windows
  (`ide-jowo/tampilan.jowo`). Logika editornya satu di Jowo
  (`inti.jowo` + `src/data.jowo`, `src/aksi.jowo`,
  `src/kahanan.jowo`, `src/logika.jowo` — pola resmi
  inti/tampilan/src/data), kedua tampilan mengirim perintah
  yang sama, satu proses satu putaran pesan pada satu waktu.
- **Mode tampilan Otomatis|HTML/CSS|Native** dipilih di dalam
  IDE lewat button **Tema**, tersimpan di pengaturan pengguna
  (Linux `~/.config/jowo/editor-pengaturan.txt`, Windows
  `%APPDATA%\Jowo\editor-pengaturan.txt`) dan berlaku sesudah
  IDE dibuka ulang. Bawaan Otomatis: coba HTML dulu; bila
  WebView tidak tersedia/HTML gagal, dialog pesan bahasa
  Indonesia yang jelas lalu native cadangan dibuka — tidak
  hilang diam-diam.
- **5 tema dari satu button Tema**, bawaan **Hitam Perak**,
  lalu Teal Baja, Biru Profesional, Terang Bersih, dan Gelap.
  Tema tersimpan, berlaku HTML maupun native. Migrasi aman
  pengaturan lama: `glossy`/`kaca-perak` → Teal Baja,
  `terang`/`padhang` → Terang Bersih, `peteng` → Gelap.
- **Button utama hanya Buka, Simpan, Jalan, Bangun**,
  masing-masing sekali; Bantuan hanya ikon `?` berisi cerita
  kenapa Jowo dibuat. Tanpa menu putih kuno, tanpa button
  duplikat, tanpa AI/Git/Terminal palsu, **tanpa minimap**.
  Sidebar Proyek+Struktur (Ctrl+B) dan panel bawah
  Jalan/Masalah/Hansip (Ctrl+J) bisa disembunyikan; panel yang
  muncul sementara saat Jalan/masalah tidak menimpa pilihan
  panel tersimpan; native punya tombol Sidebar/Panel terlihat
  di bilah status. Ctrl+P mencari berkas/perintah/bantuan,
  tab/breadcrumb/status bar, area kode paling luas.
- **Target Bangun di dalam IDE:** Linux aarch64
  (`aarch64-unknown-linux-gnu`), Linux x86_64
  (`x86_64-unknown-linux-gnu`), atau Windows x86_64
  (`x86_64-pc-windows-gnu`), terlihat di samping Bangun sebelum
  ditekan, tersimpan, berlaku HTML+native, bawaan mesin saat
  ini. Nama hasil berakhiran target —
  `program-linux-aarch64`, `program-linux-x86_64`,
  `program-windows-x86_64.exe` — tidak saling menimpa.
  **Jalan hanya mesin saat ini**; hasil target lain tidak
  dijalankan dan itu dijelaskan di panel. Sebelum kompile,
  panel menjelaskan modul yang tidak tersedia di target
  terpilih sejauh diketahui dari berkas aktif (mis. `webkit`
  di Windows, `webview2` di Linux) beserta prasyaratnya;
  Hansip CLI sendiri tidak memeriksa target. Cross-compile
  dari Ubuntu ARM64 di HP termasuk jalur yang didukung
  (mis. Bangun Windows x86_64 di HP, coba `.exe` di Windows),
  tanpa Rust/rustc.
- **`gui` + `trapan` di Windows kini sah berurutan** satu
  putaran pesan pada satu waktu (sampai v0.18.4 ditolak):
  coba `trapan` dulu, gagal lalu `gui` native dalam proses
  yang sama (pola IDE), atau sebaliknya sesudah yang satu
  ditutup; `mlaku()` bersarang ditolak jelas, trapan Windows
  tetap satu jendela dan sekali `mlaku()` per proses.
  `gui` + `webview2` dan `trapan` + `webview2` tetap ditolak
  di Windows. Di Linux `gui` + `trapan` berbagi GTK yang sama.
- **Target bawaan `jowo kompile` kini mesin saat ini (host):**
  tanpa `--target`, Linux aarch64 menghasilkan ELF aarch64,
  Linux x86_64 ELF x86_64, Windows PE x86_64.
  `--target` hanya untuk cross-compile.
- **Prasyarat dinyatakan terus terang:** folder `aset/` IDE
  wajib di samping binari editor (aset HTML belum ditanam ke
  binari) dan `pustaka/` di samping kompiler satu versi; mode
  HTML Linux butuh WebKitGTK 4.1 + GTK3 (lebih berat di proot
  HP, mode Native paling ringan); mode HTML Windows butuh
  `WebView2Loader.dll` + lisensinya di samping `.exe`
  (kompiler menyalin loader otomatis) dan WebView2 Evergreen
  Runtime terpasang; **HTML tidak jalan tanpa WebView2 Runtime** karena
  tidak ada WebView2 Runtime — di sana dialog lalu native
  Win32. Native Windows: sudut tombol/panel/tab membulat
  terisi, scrollbar/dialog rupa sistem, gradien/hover
  terbatas.
- Bahasa, sintaks, Hansip, dan backend tidak berubah. Backend
  asli tetap bawaan tanpa Rust; `--backend=rust` hanya
  kompatibilitas eksplisit lewat `jowo-rust` yang butuh rustc.
- Suite baru `uji/ide_jowo_0190_e2e.py` terdaftar di
  `uji/kabeh.py`. Suite lama yang mengunci IDE v0.18.2
  glossy/minimap (`uji/editor_e2e.py`,
  `uji/editor_tema_kaca_perak_e2e.py`,
  `uji/editor_windows_e2e.py`) ditandai **usang** di docstring
  dan tidak lagi dijalankan `kabeh.py`. Asersi versi basi
  diperbarui ke 0.19.0 (tahap4a/tahap4d dan suite lain yang
  mengunci versi lama).

## Paket

Paket v0.19.0 tanpa hex editor: `.deb` ARM64, zip aarch64,
zip Linux x86_64, zip Windows AMD64, zip uji Windows, zip
contoh saja, source terpisah, source IDE
`ide-jowo-source-v0.19.0.zip` terpisah (inti/tampilan/src/aset),
skrip `pasang-jowo-0.19.0.sh`/`uji-jowo-0.19.0.sh`, dan
SHA256SUMS. Paket/skrip v0.18.4 dan lebih lama jangan dipakai
untuk v0.19.0. Di paket Windows, `aset/` IDE dan
`WebView2Loader.dll` ikut di samping `jowo-editor.exe`.

## Bukti dan batas

Bukti VM Linux x86_64: bootstrap gen1=gen2=gen3 byte-identik,
suite IDE baru `uji/ide_jowo_0190_e2e.py` 52/52 (struktur
inti/tampilan/src/aset, mode Otomatis|HTML/CSS|Native
tersimpan, 5 tema satu button Tema bawaan Hitam Perak, button
utama sekali, tanpa minimap, target Bangun tiga target
terlihat+tersimpan+nama hasil berakhiran target+format binari
benar, smoke Xvfb mode HTML/Native/Otomatis). Suite regresi
yang dijalankan untuk rilis ini, semua lulus tanpa timeout:
`hansip_e2e.py` 69/69, `contoh_kata_e2e.py` 276/276
(dilewati 0), `tahap4a_e2e.py` 459/459, `tahap4b_e2e.py`
777/777 (1 dilewati opsional), `trapan_e2e.py` 96/96
(dilewati 0, termasuk bagian WebKitGTK/Xvfb di VM ini;
bagian Windows/Wine/mock berlabel di dalam suite bukan bukti
PC). Suite penuh `uji/kabeh.py` tidak dijalankan
pada rilis ini dan tidak diklaim lulus.

Bukti VM/Xvfb/Wine/qemu bukan bukti HP ARM64, atau
PC Windows sungguhan. Yang terbukti di perangkat pengguna
adalah kompile IDE v0.18.2 sebelumnya; IDE Hitam Perak
v0.19.0 di HP/PC Windows belum terbukti sampai pengguna
melaporkan, dan mode HTML memang tidak jalan tanpa WebView2 Runtime
(native cadangan yang dipakai di sana).
