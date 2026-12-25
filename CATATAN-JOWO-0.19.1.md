# Catatan Jowo v0.19.1 — performa IDE

Tanggal: 21 Desember 2026. Patch performa di atas v0.19.0
IDE Hitam Perak. Bahasa tidak berubah: tetap 40 kata
aktif/kontekstual + 17 cadangan = 57 kata khusus,
`mandheg`/`terusake` tetap aktif kontekstual.

## Masalahnya

Di HP pengguna (Redmi A5, Ubuntu ARM64 proot) IDE v0.19.0
HTML/CSS terasa berat sekali. Profil VM Linux x86_64 + Xvfb
render CPU (bukan HP) menemukan penyebab terkuatnya:
pengolahan JSON jembatan `trapan` di proses utama kuadratik
terhadap ukuran string. Satu `window.jowo.timbali` yang
mengembalikan string JSON 16.000 aksara butuh 19.255 ms dan
membakar CPU 10.170 ms/10 detik saat diam; IDE HTML membuka
berkas 41 KB membakar CPU diam 10.010 ms/10 detik dengan PSS
±202 MiB, sedangkan native proyek yang sama 50 ms/10 detik
dan PSS ±33 MiB.

Akar kuadratiknya: `tambah_bita(p, b)` dengan `p` dhaptar
bernilai menyalin seluruh penyangga pada tiap panggilan
(salinan COW karena cacah rujukan > 1 selama panggilan),
sehingga membangun string per bita jadi O(n²).

## Yang diperbaiki

1. **JSON linear.** `jsn_urai_tulisan` (modul `data`) punya
   jalur cepat string tanpa escape (potong langsung) dan
   jalur escape yang menggabung rentang utuh; serialisasi
   JSON dan `json_lolos` runtime memakai gabungan rentang
   yang sama. `tp_json_tulisan` di `webview2` ditulis ulang
   dengan pola yang sama. Semantik JSON/Unicode/escape dan
   pesan galat dipertahankan, termasuk pasangan surrogate.
2. **Jembatan trapan tidak mengulang kerja.** Handler webkit
   tidak lagi me-serialisasi ulang `data` request (potongan
   mentah yang sudah divalidasi penuh diteruskan apa adanya)
   dan tidak mem-parse ulang respons hanya untuk memeriksa
   kunci `galat` (cukup pindai dangkal tingkat atas; JSON
   respons yang tidak sah ditolak `JSON.parse` di JS).
   Handler webview2 meneruskan data mentah dan menyematkan
   respons tervalidasi apa adanya ke amplop. Batas pesan
   256 KiB, allowlist URI lokal, dan CSP tetap.
   `trapan.isi_*` tetap mem-parse data handler (sekarang
   linear); cache parse tidak dibuat karena tidak ada cara
   aman membungkus kembali kata mentah menjadi nilai JSON
   internal tanpa membuka celah tipe.
3. **Otomatis cerdas.** Mode Otomatis di Linux
   proot/Andronix (sinyal sama webkit: `TracerPid`,
   osrelease `andronix`, env `PROOT_*`) atau RAM di bawah
   4 GiB (`/proc/meminfo`) langsung memakai Native tanpa
   memuat WebKit dan tanpa dialog modal; alasan bahasa
   Indonesia tampil di bilah status dan panel, berkas
   pengaturan tetap `otomatis`. RAM tidak terbaca di
   aarch64 juga memilih Native (gagal-aman). Desktop x86_64
   RAM cukup memakai HTML/CSS; Windows mencoba HTML/CSS
   lalu native cadangan bila WebView2 tidak ada.
   Manual HTML/Native dihormati persis; HTML manual di
   HP/proot/RAM kecil diberi peringatan ringan di
   pengaturan/Bantuan/status.
4. **HTML manual lebih hemat.** Jendela trapan menegaskan
   setelan hematnya sendiri sesudah pangaturan browser
   diterapkan (cache dokumen terkecil, page-cache dan
   smooth-scrolling mati, akselerasi perangkat keras mati
   total di mesin render CPU, tekanan memori irit) sehingga
   tidak ditimpa diam-diam oleh `pangeling=lumrah` browser.
   CSS tanpa `will-change`; JS: debounce warna 180 ms di
   atas 20.000 aksara dan pewarnaan mati di atas 120.000,
   hitung baris/kursor tanpa alokasi besar, struktur hanya
   bila sidebar terlihat dan isi berubah, poll 400 ms dan
   field masalah hanya dikirim bila berubah, panel tempel
   node teks dengan cap ekor 200.000, simpan tab tak kotor
   dilewati, render fragment + delegasi + hover kelas
   Ctrl+P, tab dibuka sebelum pohon proyek dan pohon
   dilewati bila sidebar tersembunyi.
5. **Native lebih ringan.** Ketikan hanya memperbarui tanda
   kotor/judul; pewarnaan dan struktur di-debounce sejati 600 ms
   sesudah ketikan terakhir (timer pemeriksa 230 ms),
   breadcrumb dari struktur tersimpan, tanda kotor dari
   gendera tab tanpa menyalin buffer utuh per ketikan
   (perbandingan persis hanya saat simpan/tutup/keluar), render struktur dilewati
   bila sidebar tersembunyi atau hasil sama, panel hanya
   diperbarui bila terlihat dengan cap ekor 200.000 tanpa
   reset gulir/salinan duplikat, gradien area besar jadi
   solid, Ctrl+P di-debounce dengan cache pola+oyod dan
   anggaran kunjungan 20.000 entri, wit berkas melewati
   `target`/`node_modules`/`__pycache__` (cap 500/folder,
   Linux dan Windows).
6. **Startup HTML anti-beku.** Tab lokal kosong tampil dan bisa
   diketik sebelum jembatan/berkas terakhir/proyek besar selesai
   dimuat; pohon proyek dimuat bertahap sesudah tanda siap,
   pewarnaan berkas besar di-debounce (tidak sinkron saat tab
   dibuka), struktur berkas besar menunggu lebih lama. Watchdog
   5/15 detik hanya memberi pesan bahasa Indonesia di status/
   panel (pekerjaan tidak hilang, arahan memilih Native lewat
   Tema lalu membuka ulang); tidak membunuh proses dan tidak
   memaksa pindah mode. Reproduksi VM CPU 1 inti, pengaturan
   lama mode HTML + berkas terakhir 41 KB: v0.19.0 sesudah
   ±20 detik masih "Muat proyek…" tanpa tab (CPU diam
   5.150–5.510 ms/10 detik), v0.19.1 tab/struktur tampil dan
   ketikan masuk (CPU diam 700–830 ms/10 detik; proyek besar
   258 KB 2.160–2.320 ms/10 detik karena pemuatan bertahap).
   Kasir HTML lancar di HP yang sama karena muatan jembatannya
   kecil (daftar produk), sedangkan IDE lama mengirim isi
   berkas 32 KB/potongan + struktur sampai 120 KB lewat JSON
   kuadratik — itu yang menjelaskan bekunya.
7. **Dialog Bantuan responsif.** Dialog teks GTK dan
   `tp_dialog_pesen` paling besar 90% layar, wrap word-char,
   bisa digulir, tombol tetap terlihat pada 1024×640 dan
   800×480 (dulu dipaksa 640×420 dan terpotong).

Flag uji mulai kecil `JOWO_IDE_UJI_MULAI=1` ditambah untuk
skrip uji HP: meredam dialog modal fallback HTML dan mencetak
baris `JOWO_IDE_UJI_SIYAP mode_tersimpan=... mode_aktif=...
alasan=...` di stdout sebelum jendela dibuka; tanpa flag ini
perilaku normal tidak berubah.

Fitur tetap: Buka/Simpan/Jalan/Bangun 3 target/Hansip/
Ctrl+P/Ctrl+B/Ctrl+J/tema/Bantuan di HTML dan Native, tanpa
button duplikat atau fitur palsu. Status mode aktif dan
alasan Otomatis tampil di bilah status kedua tampilan;
ganti mode tetap lewat button Tema/pengaturan yang ada.

## Bukti dan batasnya

- Program uji JSON (VM): parse+serialize string 16.000 dan
  32.000 aksara sama persis dan instan (sebelumnya 38,3
  detik untuk 16.000); escape padat ±37 ribu aksara,
  surrogate, `\u00e9`, dan galat string tidak
  ditutup/escape tidak sah benar.
- Suite IDE diganti nama `uji/ide_jowo_0191_e2e.py` dengan
  unit tabel putusan Otomatis dan regresi JSON 16k/32k.
- Bukti tetap VM/Xvfb/Wine/qemu. HP ARM64 proot, 
  dan PC sungguhan belum terbukti sampai pengguna menguji;
  jangan klaim v0.19.1 sudah ringan di HP sebelum laporan
  pengguna masuk.

Angka sesudah (VM Xvfb render CPU yang sama, skrip
profil-sebelum dipakai ulang di folder work 0.19.1):

- `minimal.py` jembatan besar: CPU diam 80 ms/10 detik
  (buang hasil) dan 50 ms/10 detik (isi textarea), PSS
  145–150 MiB. Sebelumnya respons 16.000 aksara membakar
  10.170 ms/10 detik.
- IDE HTML berkas sedang 41 KB/1.000 baris: CPU diam
  140–150 ms/10 detik (sebelumnya 10.010 ms), PSS ±184 MiB
  (sebelumnya ±202 MiB), stabil ±10 detik (sebelumnya tidak
  stabil dalam 30 detik).
- IDE Native berkas yang sama: CPU diam 50 ms/10 detik,
  PSS ±38 MiB, stabil 2,4 detik.
- Sisa jujur: mengetik 20 aksara di HTML manual berkas
  1.000 deklarasi masih ±4,3 detik CPU di VM (pewarnaan dan
  render struktur WebKit render CPU); di HP jalur Otomatis
  memakai Native. PSS HTML tetap ±184 MiB karena WebKitGTK
  sendiri.

## Anti-beku P0/P1 (ditambah sebelum paket final)

Akar terbukti tetap JSON kuadratik pada muatan startup IDE
yang besar; Kasir lancar karena muatannya kecil. Pengaman
berikut menutup sisa beku yang ditemukan audit anti-beku:

8. **Crash proses web trapan tidak lagi membeku.** Di Linux
   WebKitGTK, WebProcess mati menampilkan banner bahasa
   Indonesia di atas jendela trapan lalu memuat ulang sekali
   sesudah 800 ms (tombol Coba maneh juga ada). Crash kedua
   dalam 60 detik menghentikan tampilan HTML/CSS dan IDE
   membuka native cadangan dengan pesan jelas; berkas di
   disk aman, perubahan belum tersimpan di tab HTML yang
   crash bisa hilang dan itu dikatakan terus terang.
9. **Penanda mode-aman antar-startup.** Berkas kecil
   `editor-mode-aman.txt` di samping pengaturan ditulis
   sebelum HTML dibuka dan dihapus sesudah IDE HTML memberi
   tanda siap tampil+ketik atau keluar normal. Bila penanda
   tersisa pada startup berikutnya, mode Otomatis dipaksa
   Native dengan pemberitahuan (pengaturan tetap Otomatis);
   HTML manual tetap dihormati dan dicoba lagi dengan
   peringatan pengaman yang jelas.
10. **Native berkas besar tidak membeku saat mengetik.**
    Cap pewarnaan dan struktur 120.000 aksara (sama HTML,
    Linux dan Windows; berkas lebih besar tetap bisa diedit,
    hanya tidak diwarnai utuh), debounce sejati 600 ms,
    tanda kotor gendera tanpa salin/banding buffer utuh,
    render struktur sidebar maks 500, startup/ganti tab
    menampilkan jendela+tab dulu lalu warna/struktur
    bertahap. Uji VM 1 inti berkas 258 KB: CPU aksi
    klik+ketik+gulir 230–240 ms (sebelumnya ketik 20 aksara
    12,5 detik CPU), CPU diam 20 ms/10 detik.
11. **Ctrl+P dan pohon proyek dibatasi.** Folder symlink
    tidak direkursi, folder berat
    `target/node_modules/__pycache__/venv/.venv/build/dist/
    vendor/.git` dilewati, daftar berkas di-cache 30 detik
    (pola berikutnya menyaring cache), anggaran kunjungan
    5.000 di proot/RAM kecil dan 20.000 selain itu, dan
    `sistem.isi_wadhah_wates(dalan, wates)` memotong daftar
    mentah sebelum stat+urut (trade-off: urutan mentah
    filesystem arbitrer, jadi di folder raksasa nama awal
    alfabet bisa tidak tampil).
12. **Poll keluaran piranti memakai offset.** API baru
    `sistem.dawa_weton_latar`, `sistem.dawa_galat_latar`,
    `sistem.weton_latar_potongan`, dan
    `sistem.galat_latar_potongan` membuat panel HTML dan
    Native hanya mengambil potongan baru, bukan menyalin
    weton+galat utuh tiap poll; ekor panel dibatasi 200.000.

Uji anti-beku final VM Xvfb render CPU 1 inti, pengaturan
lama HTML: sedang berulang CPU diam 280–330 ms/10 detik,
besar 500 ms/10 detik, tab tampil dan ketikan masuk;
penanda+Otomatis masuk Native dengan alasan mode aman,
penanda+HTML manual tetap HTML dengan peringatan lalu
penanda terhapus sesudah siap; WebProcess dibunuh sekali
IDE memuat ulang dan bisa diketik lagi, dibunuh kedua kali
dalam 60 detik IDE jatuh ke Native cadangan dan bisa
diketik. Ini bukti VM, bukan HP/PC Windows.
