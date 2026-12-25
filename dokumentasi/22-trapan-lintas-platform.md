# 22 — Trapan: aplikasi desktop HTML/CSS/JavaScript lintas platform

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


## Tujuan bab ini

Sesudah bab ini kamu bisa membuat aplikasi desktop yang
tampilannya ditulis HTML/CSS/JavaScript lokal, sedangkan
logika, validasi, dan penyimpanannya ditulis Jowo — dengan
**satu kode yang sama persis untuk Linux dan Windows**. Itu
modul **`trapan`**, modul utama ke-9 Jowo sejak **v0.18.0**:
kamu cukup menulis `nganggo trapan`, tidak perlu memilih
`webkit` di Linux dan `webview2` di Windows sendiri-sendiri.

Modelnya jendela aplikasi tanpa toolbar browser,
halaman lokal dari folder asetmu sendiri, dan jembatan perintah
sempit antara JavaScript dan Jowo. Mesin WebView-nya bukan
buatan Jowo: di Linux GTK3 + **WebKitGTK**, di Windows Win32 +
**Microsoft Edge WebView2**. GUI native `nganggo gui` tetap ada
sebagai pilihan ringan terpisah (bab 10); trapan dipilih bila
tampilanmu memang lebih enak ditulis sebagai halaman web lokal.
Sejak v0.19.0 IDE Jowo Hitam Perak sendiri memakai pola ini:
tampilan utama HTML/CSS lewat `trapan` (`ide-jowo/aset/`, folder
`aset/` wajib di samping binari editor, `pustaka/` di samping
kompiler satu versi) + native cadangan `gui`, mode
Otomatis|HTML/CSS|Native tersimpan; di Windows HTML tidak
jalan sehingga dialog lalu native yang dibuka (bab 17).
Sejak v0.19.1 jembatan trapan linear (data request tidak
di-serialisasi ulang, respons tidak di-parse ulang hanya
untuk cek `galat`), jendela trapan menegaskan setelan hemat
render CPU/iritnya sendiri agar tidak ditimpa pangaturan
browser, dan Otomatis IDE di proot/HP langsung memilih
native (bab 17).

## Prasyarat — baca dulu sebelum mencoba

Trapan memakai mesin WebView sistem, jadi prasyaratnya nyata
dan berbeda per platform. Ini dinyatakan di muka supaya kamu
tidak membuang waktu mencoba di tempat yang memang belum bisa:

| Tempat | Prasyarat | Catatan jujur |
|---|---|---|
| Linux desktop | Layar/desktop berjalan + WebKitGTK 4.1 (paket `libwebkit2gtk-4.1-0`) | Tanpa WebKitGTK, `trapan.kasedhiya()` mengembalikan `salah` dan contoh di bab ini menampilkan dialog penjelasan, bukan hilang diam-diam |
| Windows x64 | Microsoft Edge **WebView2 Runtime Evergreen** terpasang di Windows (tidak dibundel Jowo) + `WebView2Loader.dll` resmi di samping `.exe` (disalin kompiler saat kompile; jangan dipisahkan dari `.exe`-nya) | Runtime dari https://developer.microsoft.com/en-us/microsoft-edge/webview2/ |
| Windows tanpa WebView2 Runtime | — | **HTML tidak jalan.** WebView2 Runtime tidak selalu ada, jadi program trapan Windows berhenti dengan dialog penjelasan berbahasa Indonesia. Itu bukan crash; pola yang didukung sejak v0.19.0 adalah `gui` + `trapan` berurutan: dialog lalu native Win32 `nganggo gui` dalam proses yang sama (pola IDE Hitam Perak) |
| Linux proot di HP (Ubuntu/Debian ARM64) | Desktop Linux + WebKitGTK di dalam proot | Bisa secara teori, tetapi **berat RAM dan lambat** karena WebKitGTK di proot; untuk HP, `nganggo gui` native jauh lebih ringan |
| HP Android tanpa Linux | — | Trapan bukan aplikasi Android; tidak ada APK dari modul ini |

Berat RAM: trapan selalu lebih berat daripada `gui` native
karena memuat mesin WebView (proses web terpisah, cache halaman,
JavaScript). Untuk aplikasi kecil yang kontrolnya cukup tombol,
isian, dan tabel, `gui` lebih hemat. Trapan menang bila
tampilanmu butuh tata letak HTML/CSS yang kaya.

## Konsep: tiga lapisan

```text
index.html + gaya.css + utama.js     tampilan (folder aset lokal)
        |  window.jowo.timbali("simpen", {...})   -> Promise
        v
jembatan trapan (allowlist)          hanya perintah yang didaftarkan Jowo
        |
        v
utama.jowo                           logika, validasi, berkas/data
        |  trapan.kirim_kadadeyan("absensi", "kasimpen", json)
        v
window.jowo.rungokake("kasimpen", ...)   kejadian Jowo -> JavaScript
```

- JavaScript hanya punya dua pintu: `window.jowo.timbali(jeneng,
  data)` untuk memanggil perintah Jowo (hasilnya Promise), dan
  `window.jowo.rungokake(jeneng, upomo)` untuk mendengarkan
  kejadian dari Jowo. Halaman internet jauh tidak mendapat
  `window.jowo` sama sekali.
- Di sisi Jowo, setiap perintah adalah upomo biasa
  `upomo(tulisan) -> tulisan`: JSON masuk sebagai tulisan,
  JSON keluar sebagai tulisan. Balasan `{"galat":"..."}` menolak
  Promise di JavaScript, jadi galat validasi tampil sebagai
  pesan, bukan halaman macet.
- Tidak ada server, tidak ada toolbar browser, tidak ada CDN:
  semua aset dari folder aplikasimu sendiri.

## API `trapan` (13 upomo)

Satu sumber kebenarannya `pustaka/trapan/utama.jowo`, blok
`njero _trapan:`. Ukuran jendela `utuh` (bukan `pecahan` lawas
webkit). Kegagalan apa pun mengembalikan `salah` dan mengisi
`trapan.galat_pungkasan()` berbahasa Indonesia.

| API | Bentuk panggilan persis | Kegunaan |
|---|---|---|
| `kasedhiya` | `trapan.kasedhiya() -> bolean` | Mesin WebView siap? Periksa ini dulu sebelum apa pun |
| `jendela` | `trapan.jendela(id: &tulisan, judhul: &tulisan, wadhah: &tulisan, jembar: utuh, dhuwur: utuh) -> bolean` | Buat jendela dari folder aset `wadhah` (harus ada `index.html`) |
| `ndhaptarake_prentah` | `trapan.ndhaptarake_prentah(id: &tulisan, jeneng: &tulisan, aksi: upomo(tulisan) -> tulisan) -> bolean` | Daftarkan perintah yang boleh dipanggil JavaScript |
| `kirim_kadadeyan` | `trapan.kirim_kadadeyan(id: &tulisan, jeneng: &tulisan, data_json: &tulisan) -> bolean` | Kirim kejadian + JSON dari Jowo ke `rungokake` |
| `isi_tulisan` | `trapan.isi_tulisan(data: &tulisan, jeneng: &tulisan) -> tulisan` | Baca kolom tulisan dari JSON perintah |
| `isi_utuh` | `trapan.isi_utuh(data: &tulisan, jeneng: &tulisan) -> utuh` | Baca kolom bilangan bulat |
| `isi_pecahan` | `trapan.isi_pecahan(data: &tulisan, jeneng: &tulisan) -> pecahan` | Baca kolom bilangan pecahan |
| `isi_bolean` | `trapan.isi_bolean(data: &tulisan, jeneng: &tulisan) -> bolean` | Baca kolom benar/salah |
| `isi_json` | `trapan.isi_json(data: &tulisan, jeneng: &tulisan) -> tulisan` | Baca kolom apa pun sebagai tulisan JSON mentah |
| `galat_pungkasan` | `trapan.galat_pungkasan() -> tulisan` | Sebab kegagalan terakhir, bahasa Indonesia |
| `dialog_pesen` | `trapan.dialog_pesen(judhul: &tulisan, pesen: &tulisan) -> bolean` | Dialog modal untuk kegagalan program yang diklik |
| `mlaku` | `trapan.mlaku() -> bolean` | Jalankan putaran pesan sampai jendela ditutup |
| `tutup` | `trapan.tutup() -> bolean` | Tutup jendela trapan |

Aturan yang perlu diingat:

- Id jendela 1–63 aksara `a-z`, `0-9`, `-`, `_`, diawali huruf
  kecil atau angka. Nama perintah kosong/tidak sah ditolak
  (`salah`); mendaftarkan nama yang sama **mengganti** pangolah
  lama.
- **Windows v0.18.0: satu jendela trapan per proses** (batas
  runtime WebView2 sekarang, dinyatakan terus terang). Jendela
  kedua gagal jelas dengan `galat_pungkasan()`. Di Linux boleh
  banyak id jendela seperti `webkit`.
- Kombinasi modul: sejak v0.19.0 `gui + trapan` **boleh** di
  Windows, tetapi hanya **berurutan** dalam satu proses dan
  satu thread UI: satu putaran pesan pada satu waktu. Pola
  yang didukung adalah memilih satu tampilan saat mulai —
  misalnya coba `trapan` dulu, bila gagal/tidak tersedia
  tampilkan dialog/pesan lalu buka `gui` native sesudahnya
  dalam proses yang sama (pola IDE Jowo), atau sebaliknya
  `gui` ditutup dulu baru `trapan.mlaku()`. Memulai
  `gui.mlaku()` saat jendela trapan masih hidup tetapi
  putarannya tidak jalan menutup jendela trapan itu;
  memulai `trapan.mlaku()` menutup jendela `gui` yang masih
  hidup (cegat `nalika_arep_tutup` gui tidak dipanggil pada
  jalur ganti tampilan ini — simpan keadaan sebelum
  `trapan.mlaku()`), tetapi bila WebView2 Runtime/loader
  tidak tersedia `trapan.mlaku()` gagal lebih dulu tanpa
  merusak jendela gui, jadi program boleh kembali ke
  `gui.mlaku()`. Memanggil `mlaku()` satu tampilan dari
  dalam pangolah/callback tampilan lain yang putarannya
  sedang jalan ditolak jelas (`salah` + pesan), bukan
  crash/hang. Trapan Windows tetap satu jendela dan sekali
  `mlaku()` per proses. Timer `gui.sawise` tetap berbunyi
  selama putaran trapan/dialog modal berjalan karena satu
  antrean pesan thread UI Win32 yang sama. Di Windows
  tetap tidak ada WebView2 Runtime, jadi jalur di sana
  adalah dialog lalu native. `trapan + webview2` tetap
  ditolak di Windows (satu runtime WebView2); `trapan +
  webkit` di Windows dan `trapan + webview2` di Linux gagal
  jelas karena modul khusus platformnya salah target. Di
  Linux `gui + trapan` dan `webkit + trapan` berbagi GTK
  yang sama.
- Pesan dan jawaban maksimum 256 KiB; aset per berkas maksimum
  32 MiB.

## Contoh lengkap: Absensi Lembur

Contoh resmi bab ini adalah `uji/fixtures/contoh-lama/absensi_desktop/` di paket
Jowo: formulir lembur (nama, tanggal, jam, upah sejam), tabel
catatan, total rupiah, simpan dan bersihkan. JavaScript hanya
menampilkan; Jowo yang memeriksa, menghitung, dan menyimpan ke
berkas JSON. Struktur foldernya:

```text
uji/fixtures/contoh-lama/absensi_desktop/
  utama.jowo    logika Jowo (sama persis Linux/Windows)
  index.html    tampilan
  gaya.css      gaya, tanpa CDN dan tanpa animasi berat
  utama.js      penghubung tampilan <-> jembatan trapan
  tandha.svg    ikon jam di kepala halaman
```

Asetnya **folder terpisah di samping binari/paket aplikasi,
belum ditanam ke dalam binari**. `wadhah_gawan("index.html")`
menemukan folder itu dari posisi binari, jadi binari boleh
dijalankan dari folder kerja mana pun selama folder asetnya
tetap pada posisi relatif yang sama seperti saat dikompile.
Jangan memindahkan binari-nya saja.

Untuk membagikan aplikasi trapan sebagai satu folder/zip yang
rapi, pakai bundler folder aset `piranti/bundel-trapan.py`
(ikut paket Jowo; butuh Python 3):

```bash
python3 piranti/bundel-trapan.py --binari absensi_desktop \
  --aset uji/fixtures/contoh-lama/absensi_desktop --metu absensi-bundel --timpa
python3 piranti/bundel-trapan.py --binari absensi_desktop.exe \
  --aset uji/fixtures/contoh-lama/absensi_desktop --metu absensi-bundel.zip --zip --timpa
```

Bundler menolak folder aset tanpa `index.html`, berkas
tersembunyi, symlink yang keluar folder aset, dan aset tunggal
di atas 32 MiB. Untuk `.exe`, `WebView2Loader.dll` beserta
lisensinya di samping binari sumber ikut dibundel (bila loader
tidak ada, bundler gagal jelas dan menyuruh kompile ulang dengan
`jowo`). Hasilnya folder/zip berisi binari + aset (+ loader di
Windows); aset tetap folder di samping binari, **belum ditanam**
ke binari, jadi jangan pisahkan isi bundel itu. WebView2
Runtime tetap prasyarat sistem di Windows dan tidak dibundel.

### `utama.jowo`

Perhatikan polanya: periksa `trapan.kasedhiya()` dulu,
kegagalan apa pun menulis ke stderr (`nulis_galat`) **dan**
menampilkan `trapan.dialog_pesen` berbahasa Indonesia yang
menjelaskan prasyaratnya, lalu `metu(1)` — program siap klik
tidak hilang diam-diam. Jendela 960×620 dipilih supaya utuh di
layar kecil 1024×640.

```jowo
# Absensi Lembur desktop: logika Jowo, pandeleng HTML/CSS/JS lokal
# (index.html + gaya.css + utama.js + tandha.svg ing wadhah iki)
# liwat modul trapan (wiwit Jowo v0.18.0). Kode sing padha persis
# kanggo Linux lan Windows: ing Linux jendelane GTK3 + WebKitGTK,
# ing Windows jendelane Win32 + Microsoft Edge WebView2. Ora ana
# toolbar browser, ora ana server, ora ana CDN.
#
# Prasyarat, disebut ing ngarep supaya ora kaget:
# - Linux desktop + layar, WebKitGTK 4.1 (paket libwebkit2gtk-4.1-0).
#   Ing proot HP WebKitGTK abot RAM lan alon; GUI native
#   `nganggo gui` luwih entheng kanggo ing kana.
# - Windows x64: Microsoft Edge WebView2 Runtime Evergreen kudu
#   kapasang ing Windows-e dhewe (ora dibundel), lan
#   WebView2Loader.dll resmi sing disalin kompiler ing jejere .exe
#   ora oleh dipisahake saka .exe-ne. Tanpa WebView2 Runtime conto iki durung
#   didhukung amarga Runtime iku ora ana ing kana.
#
# Kompile lan lakokake ing Linux:
#   ./jowo uji/fixtures/contoh-lama/absensi_desktop/utama.jowo -o uji/fixtures/contoh-lama/absensi_desktop/absensi_desktop
#   ./uji/fixtures/contoh-lama/absensi_desktop/absensi_desktop
# Kompile lan lakokake ing Windows (saka folder paket Jowo):
#   .\jowo.exe contoh\absensi_desktop\utama.jowo -o contoh\absensi_desktop\absensi_desktop.exe
#   .\contoh\absensi_desktop\absensi_desktop.exe
# Cross-compile saka Linux kanggo Windows:
#   ./jowo uji/fixtures/contoh-lama/absensi_desktop/utama.jowo -o uji/fixtures/contoh-lama/absensi_desktop/absensi_desktop --target x86_64-pc-windows-gnu
#   (dadi absensi_desktop.exe, WebView2Loader.dll + lisensine
#    disalin kompiler ing jejere .exe iku)
#
# Aset-e berkas gawan (wadhah_gawan): binari oleh dipindhah menyang
# ngendi wae lan dilakokake saka cwd ngendi wae anggere wadhah conto
# iki isih ana, lan paket sing binari lan aset-e dipindhah
# bebarengan ing panggonan relatif sing padha kaya nalika dikompile
# ketemu aset-e ing mesin liya. Aset isih wadhah kapisah, durung
# ditandur ing binari: aja misahake index.html/gaya.css/utama.js/
# tandha.svg saka binari-ne.
# Data kasimpen ing $XDG_DATA_HOME/absensi-jowo/absensi.json
# (gawan ~/.local/share/absensi-jowo/absensi.json) ing Linux, ing
# %LOCALAPPDATA%\absensi-jowo\absensi.json ing Windows yen HOME
# kosong, utawa ABSENSI_DESKTOP_DATA yen diwenehi.
nganggo trapan

# Kegagalan apa wae: tulis menyang stderr kanggo log, tampilake
# dialog basa Indonesia sing katon yen program diklik, banjur
# metu(1). Program siap klik ora oleh mung ilang meneng-meneng.
# Ora tau mbalek.
upomo gagal(judhul: tulisan, pesen: tulisan):
    nulis_galat("Galat: " + pesen)
    trapan.dialog_pesen(judhul, pesen)
    metu(1)

# Pesen gagal trapan mesthi nerangake prasyarat kalorone platform,
# supaya sing maca ora ngira program-e crash tanpa sebab.
upomo gagal_trapan(judhul: tulisan, sebab: tulisan):
    gagal(judhul, sebab + "\n\nPrasyarat aplikasi trapan iki:\n- Linux: desktop + layar lan WebKitGTK 4.1 (paket libwebkit2gtk-4.1-0). Di proot HP WebKitGTK berat RAM dan lambat.\n- Windows: Microsoft Edge WebView2 Runtime (Evergreen) resmi terpasang di Windows, dan WebView2Loader.dll di samping .exe (jangan dipisahkan). Runtime: https://developer.microsoft.com/en-us/microsoft-edge/webview2/\n- Tanpa WebView2 Runtime: belum didukung — ini bukan crash.\n\nDetail teknis: " + trapan.galat_pungkasan())

upomo jalur_data() -> tulisan:
    iki saka_sakubeng = sakubeng("ABSENSI_DESKTOP_DATA")
    yen saka_sakubeng != "":
        mbalekake saka_sakubeng
    iki data = sakubeng("XDG_DATA_HOME")
    yen data != "":
        mbalekake data + "/absensi-jowo/absensi.json"
    iki omah = sakubeng("HOME")
    yen omah != "":
        mbalekake omah + "/.local/share/absensi-jowo/absensi.json"
    # Windows: HOME biasane kosong, data aplikasi panggone ing
    # LOCALAPPDATA. Garis miring ing pungkasane dalan ditampa
    # Windows, mula wujud dalane tetep siji kanggo kalorone.
    iki lokal = sakubeng("LOCALAPPDATA")
    yen lokal != "":
        mbalekake lokal + "/absensi-jowo/absensi.json"
    mbalekake "absensi-jowo/absensi.json"

upomo dhaptar(data: tulisan) -> tulisan:
    iki isi = waca_berkas(jalur_data())
    yen isi == "":
        mbalekake "[]"
    mbalekake isi

# JavaScript ngirim isian, Jowo sing mriksa, ngetung gunggung, lan
# nyimpen. Wangsulan {"galat": ...} dadi Promise ditolak ing JS.
upomo simpen(data: tulisan) -> tulisan:
    iki jeneng = trapan.isi_tulisan(data, "jeneng")
    iki tanggal = trapan.isi_tulisan(data, "tanggal")
    iki jam = trapan.isi_pecahan(data, "jam")
    iki upah = trapan.isi_utuh(data, "upah_sajam")
    yen jeneng == "":
        mbalekake "{\"galat\":\"Jeneng isih kosong\"}"
    yen tanggal == "":
        mbalekake "{\"galat\":\"Tanggal isih kosong\"}"
    yen jam <= 0.0 utawa jam > 24.0:
        mbalekake "{\"galat\":\"Jam lembur kudu luwih saka 0 lan ora ngluwihi 24\"}"
    yen upah <= 0:
        mbalekake "{\"galat\":\"Upah sajam kudu luwih saka 0\"}"
    iki gunggung = pecahan_dadi_utuh(jam * utuh_dadi_pecahan(upah) + 0.5)
    iki cathetan = "{\"jeneng\":\"" + json_lolos(jeneng) + "\",\"tanggal\":\"" + json_lolos(tanggal) + "\",\"jam\":" + dadi_tulisan(jam) + ",\"upah_sajam\":" + dadi_tulisan(upah) + ",\"gunggung\":" + dadi_tulisan(gunggung) + "}"
    iki lawas = dhaptar("null")
    iki anyar = "[" + cathetan + "]"
    yen lawas != "[]":
        anyar = potong_tulisan(lawas, 0, dawa(lawas) - 1) + "," + cathetan + "]"
    yen ora nulis_berkas(jalur_data(), anyar):
        mbalekake "{\"galat\":\"Ora bisa nulis berkas data\"}"
    # Kadadeyan Jowo -> JS: kaca nuduhake kahanan tanpa takon maneh.
    trapan.kirim_kadadeyan("absensi", "kasimpen", cathetan)
    mbalekake anyar

upomo resikake(data: tulisan) -> tulisan:
    yen ora nulis_berkas(jalur_data(), "[]"):
        mbalekake "{\"galat\":\"Ora bisa nulis berkas data\"}"
    mbalekake "[]"

# Priksa mesin WebView dhisik, sadurunge apa-apa: yen ora ana,
# program nerangake prasyarate, ora ilang meneng-meneng.
yen ora trapan.kasedhiya():
    gagal_trapan("Absensi Lembur belum bisa dibuka", "Absensi Lembur belum bisa dibuka karena mesin WebView trapan belum tersedia di mesin ini.")

cocogake wadhah_gawan("index.html"):
    Kliru(e):
        gagal("Absensi Lembur belum bisa dibuka", "Berkas tampilan aplikasi (index.html, gaya.css, utama.js, tandha.svg) tidak ditemukan. Aset itu folder terpisah dan belum ditanam di binari, jadi folder aset harus tetap bersama program ini pada posisi relatif yang sama seperti saat dikompile; jangan memindahkan binari-nya saja.\n\nDetail teknis: " + e)
    Kasil(wadhah):
        # 960x620: utuh ing layar cilik 1024x640 (sisa kanggo
        # pinggiran jendela/taskbar), isi kosong lan isi kebak
        # ora ana kontrol sing kepotong mendatar.
        yen ora trapan.jendela("absensi", "Absensi Lembur", wadhah, 960, 620):
            gagal_trapan("Absensi Lembur belum bisa dibuka", "Jendela aplikasi tidak bisa dibuat, jadi Absensi Lembur belum bisa dibuka.")
        yen ora trapan.ndhaptarake_prentah("absensi", "dhaptar", dhaptar):
            gagal_trapan("Absensi Lembur belum bisa dibuka", "Perintah dhaptar tidak bisa didaftarkan ke jembatan trapan.")
        yen ora trapan.ndhaptarake_prentah("absensi", "simpen", simpen):
            gagal_trapan("Absensi Lembur belum bisa dibuka", "Perintah simpen tidak bisa didaftarkan ke jembatan trapan.")
        yen ora trapan.ndhaptarake_prentah("absensi", "resikake", resikake):
            gagal_trapan("Absensi Lembur belum bisa dibuka", "Perintah resikake tidak bisa didaftarkan ke jembatan trapan.")
        yen ora trapan.mlaku():
            gagal_trapan("Absensi Lembur berhenti", "Absensi Lembur berhenti karena jendelanya gagal berjalan.")
```

Penjelasan baris penting:

- `nganggo trapan` — satu impor untuk kedua platform; tidak ada
  cabang Linux/Windows di kode ini sama sekali.
- `gagal` / `gagal_trapan` — semua kegagalan lewat satu pintu:
  log stderr, dialog Indonesia berisi prasyarat WebKitGTK
  Linux / WebView2 Runtime+loader Windows tanpa Runtime belum didukung, proot berat, lalu `metu(1)`.
- `jalur_data()` — data di `$XDG_DATA_HOME/absensi-jowo/`
  (bawaan `~/.local/share/absensi-jowo/`) di Linux; bila `HOME`
  kosong (Windows), di `%LOCALAPPDATA%\absensi-jowo\`;
  `ABSENSI_DESKTOP_DATA` menimpa keduanya. Perilaku Linux tidak
  berubah dari contoh lama.
- `simpen` membaca isian dengan `trapan.isi_tulisan`,
  `trapan.isi_pecahan`, `trapan.isi_utuh`, lalu **validasi tetap
  di Jowo**: nama/tanggal kosong, jam di luar 0–24, atau upah
  tidak positif dibalas `{"galat":...}` yang menolak Promise.
- Sesudah tersimpan, `trapan.kirim_kadadeyan("absensi",
  "kasimpen", cathetan)` memberi tahu halaman; halaman tidak
  perlu bertanya lagi.
- Urutan di bawah: `kasedhiya()` → `wadhah_gawan("index.html")`
  → `trapan.jendela(...)` → tiga `ndhaptarake_prentah` →
  `trapan.mlaku()`.

### `index.html`

```html
<!doctype html>
<html lang="jv">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Absensi Lembur</title>
<link rel="stylesheet" href="gaya.css">
</head>
<body>
<main>
  <header>
    <img src="tandha.svg" alt="" width="44" height="44">
    <div>
      <h1>Absensi Lembur</h1>
      <p>Logika lan panyimpen ing basa Jowo, pandeleng HTML/CSS/JS lokal.</p>
    </div>
  </header>

  <form id="isian">
    <label>Jeneng
      <input id="jeneng" autocomplete="off" placeholder="Jeneng sing lembur">
    </label>
    <label>Tanggal
      <input id="tanggal" type="date">
    </label>
    <label>Jam lembur
      <input id="jam" type="number" min="0" max="24" step="0.5" placeholder="3.5">
    </label>
    <label>Upah sajam (Rp)
      <input id="upah" type="number" min="0" step="1000" placeholder="25000">
    </label>
    <button id="simpen" type="submit">Simpen</button>
  </form>

  <p id="kahanan" role="status"></p>

  <section>
    <div class="sirah-tabel">
      <h2>Cathetan</h2>
      <button id="resikake" type="button">Resikake kabeh</button>
    </div>
    <table>
      <thead><tr><th>Jeneng</th><th>Tanggal</th><th>Jam</th><th>Upah sajam</th><th>Gunggung</th></tr></thead>
      <tbody id="dhaptar"></tbody>
    </table>
    <p id="kosong">Durung ana cathetan.</p>
    <p class="gunggung">Gunggung kabeh <strong id="gunggung">Rp0</strong></p>
  </section>
</main>
<script src="utama.js"></script>
</body>
</html>
```

### `gaya.css`

Tanpa CDN, tanpa font dari internet, tanpa animasi berat
(render CPU di proot). Keadaan kosong dan berisi diaudit di
jendela 960×620 dan layar 1024×640: tidak ada kontrol terpotong
mendatar; daftar yang panjang menggulung ke bawah, itu normal.

```css
/* Absensi Lembur: siji aksen kunyit, tanpa animasi abot (render CPU). */
* { box-sizing: border-box; }
body {
  margin: 0; background: #14181f; color: #edf0f4;
  font-family: system-ui, sans-serif; font-size: 15px;
}
main { max-width: 760px; margin: 0 auto; padding: 36px 28px 48px; }
header { display: flex; gap: 16px; align-items: center; margin-bottom: 30px; }
h1 { font-size: 27px; letter-spacing: -.02em; margin: 0 0 4px; }
h2 { font-size: 17px; margin: 0; }
header p { margin: 0; color: #a7b0bd; }
form {
  display: grid; grid-template-columns: 1.4fr 1fr .8fr 1fr; gap: 14px;
  background: #1e242f; border: 1px solid #2a323f; border-radius: 16px; padding: 20px;
}
label { display: grid; gap: 7px; font-size: 13px; color: #a7b0bd; min-width: 0; }
input {
  width: 100%; min-width: 0; padding: 10px 12px; border-radius: 10px; font: inherit;
  border: 1px solid #333d4d; background: #14181f; color: #edf0f4;
}
input:focus { outline: 2px solid #e8b44a; outline-offset: 1px; border-color: transparent; }
button {
  font: inherit; font-weight: 600; border: 0; border-radius: 10px;
  padding: 10px 18px; cursor: pointer;
}
#simpen { grid-column: 1 / -1; justify-self: end; background: #e8b44a; color: #241a05; }
#simpen:active { transform: scale(.98); }
#resikake { background: transparent; color: #a7b0bd; border: 1px solid #333d4d; padding: 7px 12px; font-size: 13px; }
#resikake.siap { color: #ff9d8a; border-color: #6b3a30; }
#kahanan { min-height: 22px; margin: 14px 2px; color: #9fd8ae; }
#kahanan.galat { color: #ff9d8a; }
section { margin-top: 10px; }
.sirah-tabel { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
table { width: 100%; border-collapse: collapse; }
th, td { text-align: left; padding: 10px 12px; border-bottom: 1px solid #262e3a; }
th { font-size: 12px; text-transform: uppercase; letter-spacing: .06em; color: #8b95a5; }
td.angka, th:nth-child(n+3) { text-align: right; font-variant-numeric: tabular-nums; }
td { overflow-wrap: anywhere; }
#kosong { color: #8b95a5; padding: 18px 12px; }
.gunggung { text-align: right; color: #a7b0bd; margin-top: 16px; }
.gunggung strong { color: #e8b44a; font-size: 18px; margin-left: 8px; }
@media (max-width: 640px) { form { grid-template-columns: 1fr 1fr; } main { padding: 24px 16px; } }
@media (max-width: 560px) { table { font-size: 13px; } th, td { padding: 8px 6px; } }
/* Jendela 960x620 (utuh ing layar 1024x640): kurangi ambegan
   ndhuwur/ndhisor supaya kahanan kosong ora perlu digulung. */
@media (max-height: 640px) { main { padding-top: 24px; padding-bottom: 32px; } header { margin-bottom: 20px; } }
```

### `utama.js`

```javascript
"use strict";
// Pandeleng wae: mriksa, ngetung, lan nyimpen iku urusan Jowo
// (utama.jowo) liwat jembatan trapan window.jowo.timbali().
const $ = (id) => document.getElementById(id);
const rupiah = (n) => "Rp" + Number(n || 0).toLocaleString("id-ID");

function nuduhake(dhaptar) {
  const awak = $("dhaptar");
  awak.textContent = "";
  let gunggung = 0;
  for (const c of dhaptar) {
    gunggung += c.gunggung;
    const larik = document.createElement("tr");
    for (const [isi, angka] of [[c.jeneng], [c.tanggal], [c.jam, 1],
                                [rupiah(c.upah_sajam), 1], [rupiah(c.gunggung), 1]]) {
      const kothak = document.createElement("td");
      if (angka) kothak.className = "angka";
      kothak.textContent = isi;
      larik.append(kothak);
    }
    awak.append(larik);
  }
  $("kosong").style.display = dhaptar.length ? "none" : "";
  $("gunggung").textContent = rupiah(gunggung);
}

function kahanan(pesen, galat) {
  $("kahanan").textContent = pesen;
  $("kahanan").className = galat ? "galat" : "";
}

// Kadadeyan saka Jowo sawise cathetan kasimpen ing berkas.
jowo.rungokake("kasimpen", (c) => kahanan(`Kasimpen: ${c.jeneng} · ${rupiah(c.gunggung)}`));

$("isian").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const dhaptar = await jowo.timbali("simpen", {
      jeneng: $("jeneng").value.trim(),
      tanggal: $("tanggal").value,
      jam: Number($("jam").value),
      upah_sajam: Number($("upah").value),
    });
    nuduhake(dhaptar);
    $("jeneng").value = ""; $("jam").value = "";
    $("jeneng").focus();
  } catch (galat) {
    kahanan(String(galat.message || galat), true);
  }
});

let siapResik = false;
$("resikake").addEventListener("click", async () => {
  if (!siapResik) {
    siapResik = true;
    $("resikake").textContent = "Yakin? Pencet maneh";
    $("resikake").className = "siap";
    setTimeout(() => { siapResik = false; $("resikake").textContent = "Resikake kabeh"; $("resikake").className = ""; }, 4000);
    return;
  }
  siapResik = false;
  $("resikake").textContent = "Resikake kabeh"; $("resikake").className = "";
  try { nuduhake(await jowo.timbali("resikake")); kahanan("Cathetan diresiki."); }
  catch (galat) { kahanan(String(galat.message || galat), true); }
});

$("tanggal").value = new Date().toISOString().slice(0, 10);
jowo.timbali("dhaptar").then(nuduhake)
  .catch((galat) => kahanan(String(galat.message || galat), true));
```

### `tandha.svg`

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 44 44"><rect width="44" height="44" rx="12" fill="#3a2f18"/><circle cx="22" cy="22" r="12" fill="none" stroke="#e8b44a" stroke-width="3"/><path d="M22 15v7l5 3" fill="none" stroke="#e8b44a" stroke-width="3" stroke-linecap="round"/></svg>
```

## Menjalankan di Linux, satu per satu

Dari folder paket/source Jowo (binari `jowo` dan folder
`pustaka/` tetap bersama satu versi):

1. Periksa versi:

   ```bash
   ./jowo --version
   ```

   Keluaran yang diharapkan: `jowo 0.19.0 — basa pamrograman Jowo`.

2. Kompile contohnya (backend asli adalah bawaan, tanpa rustc):

   ```bash
   ./jowo uji/fixtures/contoh-lama/absensi_desktop/utama.jowo -o uji/fixtures/contoh-lama/absensi_desktop/absensi_desktop
   ```

   Keluaran yang diharapkan: perintah selesai tanpa pesan
   Bosok, dan berkas `uji/fixtures/contoh-lama/absensi_desktop/absensi_desktop`
   terbentuk di samping asetnya.

3. Jalankan:

   ```bash
   ./uji/fixtures/contoh-lama/absensi_desktop/absensi_desktop
   ```

   Keluaran yang diharapkan: jendela **Absensi Lembur** 960×620
   terbuka, formulir di atas, tulisan “Durung ana cathetan.”
   bila belum ada data. Isi nama, tanggal, jam lembur, dan upah
   sejam, lalu tekan **Simpen**: baris catatan muncul di tabel,
   keadaan berbunyi “Kasimpen: …”, dan total rupiah terhitung.
   Coba simpan dengan nama kosong: pesan galat merah “Jeneng
   isih kosong” muncul — itu `{"galat":...}` dari Jowo menolak
   Promise. Tutup jendelanya untuk mengakhiri program.

   Bila WebKitGTK belum ada, yang muncul adalah dialog
   “Absensi Lembur belum bisa dibuka” yang menjelaskan
   prasyaratnya (paket `libwebkit2gtk-4.1-0`), dan program
   keluar dengan kode 1. Itu perilaku yang benar, bukan crash.

## Menjalankan di Windows, satu per satu

Dari folder hasil ekstrak paket Windows (`jowo.exe`,
`jowo-editor.exe`, dan `pustaka/` tetap bersama), di PowerShell:

1. Periksa versi:

   ```powershell
   .\jowo.exe --version
   ```

   Keluaran yang diharapkan: `jowo 0.19.0 — basa pamrograman Jowo`.

2. Kompile contoh yang sama persis:

   ```powershell
   .\jowo.exe contoh\absensi_desktop\utama.jowo -o contoh\absensi_desktop\absensi_desktop.exe
   ```

   Keluaran yang diharapkan: `absensi_desktop.exe` terbentuk,
   dan kompiler menyalin `WebView2Loader.dll` resmi beserta
   lisensinya ke samping `.exe` itu. Loader itu jangan
   dipisahkan dari `.exe`-nya.

3. Jalankan (boleh juga diklik dua kali di penjelajah berkas):

   ```powershell
   .\contoh\absensi_desktop\absensi_desktop.exe
   ```

   Keluaran yang diharapkan: jendela **Absensi Lembur** yang
   sama seperti di Linux, tanpa toolbar browser. Data tersimpan
   di `%LOCALAPPDATA%\absensi-jowo\absensi.json`. Bila WebView2
   Runtime belum terpasang — atau program dibuka di Windows —
   muncul dialog bahasa Indonesia yang menjelaskan
   prasyaratnya, lalu program berhenti dengan kode 1.

Cross-compile dari Linux untuk Windows juga bisa, kode dan
asetnya sama:

```bash
./jowo uji/fixtures/contoh-lama/absensi_desktop/utama.jowo -o uji/fixtures/contoh-lama/absensi_desktop/absensi_desktop --target x86_64-pc-windows-gnu
```

Hasilnya `absensi_desktop.exe` dengan `WebView2Loader.dll` +
lisensi disalin kompiler di sampingnya. Yang harus ikut bila
dipindahkan ke Windows lain: `.exe`, loader+lisensinya, dan
folder asetnya; WebView2 Runtime tetap prasyarat sistem di
Windows tujuan.

## Jembatan perintah, lebih dalam

Memanggil perintah dari JavaScript:

```javascript
const dhaptar = await jowo.timbali("simpen", {
  jeneng: "Sari", tanggal: "2026-12-20", jam: 3.5, upah_sajam: 25000,
});
```

- Data yang dikirim menjadi JSON tulisan di parameter pangolah
  Jowo; tanpa data, pangolah menerima `null` (contoh `dhaptar`
  mengabaikannya).
- Nilai balikan pangolah adalah JSON yang diurai menjadi nilai
  JavaScript. `{"galat":"pesan"}` menolak Promise dengan pesan
  itu; JSON rusak, perintah tak dikenal, pangolah galat, atau
  jawaban bukan JSON juga menolak Promise **tanpa membuat
  aplikasi crash**.
- Membaca isian di Jowo: `isi_tulisan` untuk tulisan,
  `isi_utuh` bilangan bulat, `isi_pecahan` bilangan pecahan,
  `isi_bolean` benar/salah, `isi_json` kolom apa pun sebagai
  JSON mentah (untuk objek/daftar bersarang yang mau kamu urai
  sendiri). Kolom yang hilang/jenisnya salah memberi nilai
  kosong jenisnya (`""`, `0`, `0.0`, `salah`) — karena itu
  validasi di Jowo tetap wajib, seperti `simpen` di atas.

Mendengarkan kejadian dari Jowo:

```javascript
jowo.rungokake("kasimpen", (c) => { /* c = JSON dari kirim_kadadeyan */ });
```

`trapan.kirim_kadadeyan(id, jeneng, data_json)` mengirim JSON
itu ke semua pendengar nama tersebut di jendela itu.

## Keamanan jembatan

- **Hanya aset lokal folder aplikasi.** Halaman internet jauh
  tidak mendapat `window.jowo`; navigasi luar dan popup
  ditolak/dibatasi, CSP membatasi halaman lokal, dan tidak ada
  CDN — asetmu sendiri, dari foldermu sendiri.
- **Allowlist perintah.** JavaScript hanya bisa memanggil
  perintah yang kamu daftarkan dengan `ndhaptarake_prentah`.
  Tidak ada API berkas/proses/jaringan generik lewat trapan;
  izin sensitif hanya lewat perintah sempit milik aplikasimu
  (misalnya `simpen` hanya menulis berkas data absensi, bukan
  berkas apa pun yang disebut JavaScript).
- **Traversal ditolak**: keluar folder aset (termasuk
  persen-encoding), symlink keluar, berkas tersembunyi, dan
  aset di atas 32 MiB tidak dilayani.
- **Validasi selalu di Jowo.** Anggap semua yang datang dari
  JavaScript tidak tepercaya: periksa kosong, rentang, dan
  jenisnya di pangolah, balas `{"galat":...}` bila tidak sah.
  Di halaman, tampilkan data pengguna dengan `textContent`
  (seperti `utama.js` contoh), bukan `innerHTML`.
- Di Windows, izin browser (kamera/mikrofon dan sebagainya)
  ditolak, host object tetap mati; yang dinyalakan hanya pesan
  web untuk jendela trapan itu sendiri.

## Galat umum

| Gejala | Sebab yang mungkin | Perbaikan |
|---|---|---|
| Dialog “belum bisa dibuka”, detail menyebut WebKitGTK | Linux tanpa `libwebkit2gtk-4.1-0` atau tanpa layar | Pasang WebKitGTK 4.1 dan jalankan dari desktop; di proot HP pertimbangkan `gui` native yang lebih ringan |
| Dialog yang sama, detail menyebut WebView2 Runtime/loader | Runtime Evergreen belum terpasang, loader terpisah dari `.exe`, atau dibuka di Windows | Pasang Runtime resmi di Windows sungguhan; satukan lagi `WebView2Loader.dll` dengan `.exe`-nya; tanpa Runtime memang belum didukung |
| Dialog aset tidak ditemukan | Binari dipindah tanpa folder asetnya | Pindahkan folder aset bersama binari pada posisi relatif yang sama; aset belum ditanam di binari |
| `trapan.jendela` mengembalikan `salah` | Id tidak sah, folder tanpa `index.html`, atau (Windows) jendela kedua dalam satu proses | Periksa id 1–63 aksara dan isi folder; baca `trapan.galat_pungkasan()`; Windows v0.18.0 satu jendela per proses |
| Promise ditolak “perintah tidak dikenal” | Nama di `timbali` tidak sama dengan yang didaftarkan | Samakan ejaan `ndhaptarake_prentah` dan `jowo.timbali`; ingat mendaftar nama yang sama mengganti pangolah lama |
| Promise ditolak dengan pesan validasimu | Pangolah membalas `{"galat":...}` | Itu memang jalurnya: tampilkan pesannya ke pengguna, perbaiki isiannya |
| Halaman putih tanpa jembatan | Membuka `index.html` langsung di browser biasa | `window.jowo` hanya ada di jendela trapan; jalankan lewat program Jowo-nya |
| `mlaku()` mengembalikan `salah` saat ganti tampilan gui/trapan | Putaran tampilan lain masih jalan (bersarang), atau trapan sudah pernah `mlaku()` dalam proses ini | Tutup tampilan yang sedang jalan dulu, baru mulai yang lain; trapan Windows satu jendela dan sekali `mlaku()` per proses (sejak v0.19.0 `gui + trapan` boleh berurutan, bukan bersamaan) |

## Memilih: `gui` native, `trapan`, atau mentah `webkit`/`webview2`

| Pilihan | Kapan dipakai | Harga yang dibayar |
|---|---|---|
| `nganggo gui` (bab 10) | Aplikasi desktop biasa: jendela, tombol, isian, tabel, tab. Paling ringan, terbukti juga di proot HP | Tampilan mengikuti kontrol native GTK3/Win32; tata letak kaya ala web lebih sulit |
| `nganggo trapan` (bab ini) | Tampilan HTML/CSS/JS lokal yang sama di Linux dan Windows, logika Jowo | Lebih berat RAM (mesin WebView); prasyarat WebKitGTK / WebView2 Runtime; belum jalan tanpa WebView2 Runtime; Windows satu jendela per proses; sejak v0.19.0 boleh digabung `gui` berurutan satu putaran pesan (pola IDE Hitam Perak), `trapan` + `webview2` tetap ditolak |
| `nganggo webkit` mentah (62 API, Linux saja) | Browser sungguhan di Linux: navigasi situs, unduhan, cari, proxy, panel Piranti | Khusus Linux; kode tidak jalan di Windows |
| `nganggo webview2` mentah (20 API, Windows saja) | Browser sungguhan di Windows dengan toolbar | Khusus Windows; butuh Runtime+loader; belum di Windows |

Untuk aplikasi desktop lintas platform yang baru, mulai dari
`trapan` bila tampilannya web, dari `gui` bila tampilannya
kontrol native. Modul mentah `webkit`/`webview2` tetap ada dan
tidak berubah untuk kebutuhan browser khusus platform; contoh
absensi lama yang memakai `webkit.jendela_trapan` kini pindah ke
`trapan` supaya kode yang sama jalan di Windows juga.

## Batas trapan yang dinyatakan terus terang (sejak v0.18.0, tetap di v0.19.0)

- Windows: **satu jendela trapan per proses**; jendela kedua
  gagal jelas. Linux boleh banyak id.
- Aset masih **folder di samping binari/paket**, belum ditanam
  ke dalam binari; jangan klaim satu berkas.
- tanpa WebView2 Runtime belum didukung (tidak ada WebView2 Runtime); proot
  HP berat RAM.
- Mesin WebView milik sistem (WebKitGTK/WebView2), bukan mesin
  browser buatan Jowo; versi dan perilaku halamannya mengikuti
  mesin itu.
- Pesan/jawaban maksimum 256 KiB, aset maksimum 32 MiB per
  berkas.

## Latihan

1. Tambahkan perintah `gunggung` yang membalas
   `{"gunggung": <total rupiah>}` dari berkas data, daftarkan
   dengan `ndhaptarake_prentah`, dan tampilkan hasilnya di
   halaman tanpa membaca tabelnya.
2. Tambahkan validasi tanggal tidak boleh di masa depan di
   pangolah `simpen`; buktikan pesan galatnya tampil di halaman
   lewat Promise yang ditolak.
3. Buat folder asetmu sendiri (`index.html` + satu tombol),
   perintah `sapa` yang membalas `{"pesen":"Sugeng rawuh"}`,
   dan kejadian `detik` dari Jowo yang didengarkan
   `rungokake`. Kompile di Linux, lalu cross-compile ke Windows
   dari kode yang sama.
4. Bandingkan: tulis formulir yang sama dengan `nganggo gui`
   (bab 10) dan catat perbedaan berat serta prasyaratnya di
   mesinmu.

## Ringkasan

`trapan` adalah modul utama ke-9: satu API 13 upomo untuk
aplikasi desktop HTML/CSS/JavaScript lokal di Linux (WebKitGTK)
dan Windows (WebView2), jembatan perintah allowlist
`timbali`/`rungokake`, validasi dan data tetap di Jowo, aset
folder lokal tanpa CDN. Periksa `kasedhiya()` dulu, tampilkan
dialog Indonesia bila prasyarat belum ada, dan ingat batasnya:
satu jendela Windows per proses di v0.18.0, aset belum ditanam,
tanpa WebView2 Runtime belum didukung, proot berat. Rujukan API ringkasnya di
[referensi-modul.md](referensi-modul.md); catatan rilisnya di
[CATATAN-JOWO-0.18.0.md](../CATATAN-JOWO-0.18.0.md).
