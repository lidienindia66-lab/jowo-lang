# 26 — Situs skrip: mode scripting  (v0.23.0)

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


Bab ini menjelaskan mode scripting Jowo v0.23.0 satu per satu
untuk pemula: membuat situs dari berkas halaman `.jowo` yang
langsung menjadi dalan (route), cithakan (template) HTML,
sesi dan CSRF, unggahan aman, JSON API, berkas ajeg (statis),
cache dan muat ulang, sampai deploy di HP dan server.
Contoh lengkap yang jalan ada di `contoh-situs-skrip/` di akar
repo; bab ini memakai contoh itu sebagai rujukan.

Penjelasan memakai bahasa Indonesia. Sintaks, nama API, kode,
dan keluaran tetap bahasa Jawa. Kata untuk "kesulitan" dalam
bahasa Jawa adalah `kangelan`.

## Apa itu mode skrip?

Sampai v0.22.0, server Jowo ditulis sebagai satu program
dengan pangolah rute: `web.rute_jupuk("/", omah)`,
`web.rute_mlaku(alamat, port)`, dan kawan-kawannya (bab 11,
24, 25). Cara itu tetap ada dan tetap yang paling kuat.

Mode skrip adalah cara kedua, : **satu berkas halaman
`.jowo` = satu dalan**. Berkas `index.jowo` melayani `/`,
`barang/index.jowo` melayani `/barang`, `barang/[id].jowo`
melayani `/barang/2`, `api/info.jowo` melayani `/api/info`.
Kode tingkat atas halaman jalan **setiap ada panjaluk**
(permintaan), membaca panjaluk lewat modul `skrip`, lalu
mengirim wangsulan (respons). Tidak ada `upomo utama()`
dan tidak ada pendaftaran rute manual.

Perintahnya satu:

```text
jowo layani [folder] [--dev|--produksi] [--alamat A] [--port N]
            [--worker N] [--konfig berkas] [--tanpa-cache] [--priksa]
```

Di bawahnya mode skrip memakai fondasi server publik yang
sama (v0.21.0/v0.22.0): worker proses, sesi bersama
SQLite/PostgreSQL, batas sambungan, berkas ajeg ETag, dan
keamanan publik. Yang baru adalah cara menulis halamannya.

Struktur aplikasi biasa pilihan pengguna adalah `inti.jowo`
(kode utama), `tampilan.jowo` (antarmuka), `src/data.jowo`
(database/pengaturan). Di situs skrip padanannya:

- **Inti** = berkas halaman `.jowo`: logika per dalan.
- **Tampilan** = `_cithakan/*.cithakan`: rangka, kaca, komponen.
- **Data** = `_pustaka/*.jowo`: data dan logika bersama,
  padanan `src/data`. Pengaturan di `layani.konfig`, data
  hasil jalan server di `_data/`.

## Mulai 15 menit di HP

Kamu hanya butuh HP Android dengan Ubuntu ARM64 (proot) dan
paket Jowo v0.23.0 yang sudah terpasang, dengan folder
`pustaka/` di samping binari `jowo` satu versi. Semua perintah
di bawah siap salin-tempel, tanpa placeholder.

### 1. Buat folder situs dan halaman pertama

```bash
mkdir -p ~/situsku && cd ~/situsku && cat > index.jowo <<'EOF'
# Halaman pertama mode skrip.
nganggo skrip
skrip.kaca(200, "<h1>Halo, iki situs Jowo</h1>")
EOF
```

### 2. Layani situsnya

```bash
cd ~/situsku && jowo layani
```

Server membaca `layani.konfig` bila ada; tanpa berkas itu
dipakai bawaan dev di `127.0.0.1` port 8767. Terminal akan
menampilkan alamat dengarnya. Berhenti dengan Ctrl-C.

### 3. Buka di browser HP

Buka browser HP ke `http://127.0.0.1:8767/`. Kamu melihat
"Halo, iki situs Jowo". Karena mode bawaan adalah dev, ubah
`index.jowo`, simpan, lalu muat ulang browser: perubahan
langsung terlihat tanpa memulai ulang server (muat ulang
otomatis, lihat bagian cache di bawah).

### 4. Periksa tanpa melayani

```bash
cd ~/situsku && jowo layani --priksa
```

`--priksa` memeriksa struktur situs, konfig, sintaks semua
kaca, dan cithakan, lalu berhenti. Kode keluar `0` berarti
situs sehat; `1` berarti ada galat yang dijelaskan di
keluaran. Pakai ini sebelum deploy dan sesudah mengubah
banyak berkas.

### 5. Jalankan contoh lengkap

Dari folder hasil ekstrak paket Jowo v0.23.0:

```bash
cd contoh-situs-skrip && jowo layani
```

Buka `http://127.0.0.1:8767/`, lalu coba berurutan:
`/?jeneng=Budi`, `/barang`, `/barang/2`, `/barang/99` (404
khusus), `/mlebu` (akun demo `budi` / `sandi-contoh`),
`/formulir`, `/unggah`, `/api/info`, `/mili`,
`/ajeg/gaya.css`.

Di Windows bentuknya sama dengan binari Windows,
dari folder hasil ekstrak paket Windows v0.23.0:

```powershell
cd contoh-situs-skrip
..\jowo.exe layani
```

Lalu buka `http://127.0.0.1:8767/` di browser. Batas
Windows dijelaskan di bagian akhir bab ini.

## Struktur situs dan routing

Struktur contoh lengkap:

```text
contoh-situs-skrip/
  layani.konfig            pengaturan situs
  index.jowo               /
  mlebu.jowo               /mlebu
  metu.jowo                /metu
  formulir.jowo            /formulir
  unggah.jowo              /unggah
  mili.jowo                /mili
  barang/
    index.jowo             /barang
    [id].jowo              /barang/:id
  api/
    info.jowo              /api/info
  _galat/
    404.jowo               dalan ora ketemu
    500.jowo               galat njero server
  _cithakan/
    rangka.cithakan        layout bersama
    omah.cithakan          kaca beranda
    barang.cithakan        kaca barang
    bageyan/
      sikil.cithakan       potongan kaki kaca
      kertu_barang.cithakan komponen siji barang
  _pustaka/
    data_situs.jowo        data + priksa mlebu demo
  ajeg/
    gaya.css               /ajeg/gaya.css
    contoh.txt             /ajeg/contoh.txt
  _data/                   sesi + unggahan (digawe server)
  README.md
```

Aturan routing satu per satu:

| Berkas | Dalan | Catatan |
|---|---|---|
| `index.jowo` | `/` | Beranda |
| `jeneng.jowo` | `/jeneng` | Satu berkas satu dalan |
| `folder/index.jowo` | `/folder` | Indeks folder |
| `folder/[id].jowo` | `/folder/:id` | Satu bageyan dalan ditangkap; dibaca `skrip.isi_dalan("id")` |
| `api/info.jowo` | `/api/info` | Folder biasa, tanpa makna khusus |
| `ajeg/gaya.css` | `/ajeg/gaya.css` | Satu-satunya folder yang dilayani apa adanya, dengan ETag |
| `_galat/404.jowo` | — | Dipakai untuk dalan tidak ada dan `skrip.galat(404, ...)` |
| `_galat/500.jowo` | — | Dipakai untuk galat njero server |
| `_cithakan/`, `_pustaka/`, `_data/`, `layani.konfig` | — | Tidak pernah dilayani apa adanya |

Aturan keamanan routing yang selalu berlaku:

- Folder dan berkas berawalan `_` tidak pernah dilayani
  langsung. Kode halaman, cithakan, data sesi, dan unggahan
  tidak bisa diunduh pengunjung.
- Berkas ajeg hanya dari `ajeg/`. Dalan berisi `..`, jalur
  mutlak, atau tautan simbolik yang keluar dari `ajeg/`
  ditolak (anti traversal).
- Paling banyak **512 kaca** `.jowo` dalam satu situs.
- Nama berkas halaman menentukan dalan persis; tidak ada
  penulisan ulang dalan (rewrite) bebas seperti `.htaccess`.

## Konfigurasi `layani.konfig` satu per satu

Formatnya sederhana: satu `kunci = nilai` per baris, baris
diawali `#` adalah komentar. Berkas ini dibaca server saat
mulai; flag baris perintah menimpa isinya. **Jangan taruh
rahasia di berkas ini** (sandi, token, kunci TLS): rahasia
datang dari lingkungan (environment), seperti
`JOWO_SANDI_CONTOH` pada contoh.

Contoh lengkapnya (sama dengan `contoh-situs-skrip/layani.konfig`):

```text
jeneng_situs = Situs Conto Jowo
mode = dev
alamat = 127.0.0.1
port = 8767
worker = 2
sesi = sqlite
db = _data/bersama.db
csrf_wajib = urip
unggahan_wadhah = _data/unggahan-sauntara
unggahan_wates = 2097152
```

Arti tiap kunci:

- `jeneng_situs` — nama situs bebas; halaman membacanya
  lewat `skrip.konfig("jeneng_situs", "Situs Jowo")`. Kunci bebas lain juga
  boleh ditambah dan dibaca dengan cara yang sama.
- `mode` — `dev` atau `produksi`. Dev: muat ulang otomatis
  saat berkas berubah, galat rinci untuk pengembang.
  Produksi: cache kompile penuh, galat umum ke pengunjung,
  rincian hanya di cathetan. Flag `--dev`/`--produksi`
  menimpa kunci ini.
- `alamat` — alamat dengar. `127.0.0.1` berarti hanya mesin
  ini sendiri (paling aman untuk belajar di HP). `0.0.0.0`
  membuka ke semua jaringan; jangan pakai sebelum siap.
  IPv6 dan nama inang (DNS) diterima seperti server publik.
  Flag `--alamat` menimpa.
- `port` — port dengar, contoh `8767`. Flag `--port` menimpa.
- `worker` — jumlah worker proses. Di HP cukup 1–2. Di
  Windows worker lebih dari 1 ditolak jelas dan
  server jalan satu worker. Flag `--worker` menimpa.
- `sesi` — tempat sesi bersama antar-worker: `sqlite`
  (bawaan contoh), `postgres`, atau `mati` (tanpa sesi;
  `gawe_sesi` halaman ditolak jelas).
- `db` — jalur berkas SQLite sesi, relatif terhadap folder
  situs, contoh `_data/bersama.db`. Untuk `postgres`, alamat
  database datang dari lingkungan, bukan berkas ini.
- `csrf_wajib` — `urip` (hidup) atau `mati`. Bila urip, POST
  formulir wajib token CSRF yang benar. Biarkan urip;
  matikan hanya untuk API murni tanpa cookie.
- `unggahan_wadhah` — folder sementara unggahan sebelum
  halaman memindahkannya dengan `simpen_unggahan`, contoh
  `_data/unggahan-sauntara`. Harus di dalam folder `_` supaya
  tidak dilayani ke browser.
- `unggahan_wates` — batas ukuran satu berkas unggahan dalam
  bita; `2097152` = 2 MiB. Unggahan lebih besar ditolak
  sebelum halaman jalan.

Flag perintah `jowo layani` satu per satu:

- `jowo layani` — melayani folder saat ini.
- `jowo layani folder-situs` — melayani folder itu.
- `--dev` / `--produksi` — menimpa `mode` konfig.
- `--alamat A`, `--port N`, `--worker N` — menimpa konfig.
- `--konfig berkas` — memakai berkas konfig lain.
- `--tanpa-cache` — kompile ulang semua kaca setiap
  panjaluk; lambat, hanya untuk memburu bug cache.
- `--priksa` — memeriksa situs lalu berhenti, tidak melayani.

## Pool halaman persisten: proses halaman tetap hidup

Sejak v0.24.0 halaman tidak lagi selalu dimulai sebagai proses
baru setiap panjaluk, dan sejak v0.25.0 pool memakai protokol
socket loopback terauth token (mailbox berkas v0.24.0 dicopot
karena lebih lambat dari spawn). Bawaan sekarang **pool halaman
persisten** -FPM: proses halaman tetap hidup di tiap
worker server dan melayani panjaluk berikutnya, jadi biaya
mulai proses hanya dibayar sekali. Kode halaman tidak berubah:
kode tingkat atas tetap jalan ulang setiap panjaluk, variabel
`iki` selalu baru, `wadah` diisi ulang dari nilai awalnya,
dan sirah/titipan/sesi/unggahan panjaluk lama tidak bocor ke
panjaluk berikutnya. Yang boleh hidup selama proses pool
adalah keadaan native yang dibuka halaman sendiri, misalnya
sambungan database dari modul `layanan`; itu sebabnya proses
didaur ulang berkala (di bawah).

Di bawahnya supervisor membungkus halaman menjadi fungsi badan
+ loop socket saat kompile: `nganggo` dan definisi
(`upomo`, `wangun`, `pamilih`, `tetep`, dan kawan-kawan)
diangkat, pernyataan tingkat atas masuk fungsi yang dipanggil
tiap panjaluk, dan host menyambung ke socket loopback proses
halaman tiap panjaluk, membuktikan token slot (SHA-256
token+nonce), lalu mengirim frame panjaluk dengan panjang
persis. Jawaban dibaca dari stdout halaman sampai penanda
rampung; penanda tidak pernah bocor ke klien. Unix socket dan
pipe stdin persisten belum ada di API Jowo, jadi socket TCP
loopback terauth ini padanan jujurnya di Linux dan Windows
(penjaga yatim `/proc` hanya Linux). Halaman yang tidak bisa dibungkus, misalnya
`upomo` yang membaca `iki` tingkat atas atau panggilan
makro yang menghasilkan `upomo`, otomatis dilayani cara
lama (spawn setiap panjaluk) dengan catatan di log supervisor;
halaman lain tetap pool. `--priksa` menunjukkan tiap kaca
`pool` atau `spawn`.

Kunci pool di `layani.konfig`, satu per satu:

- `pool_urip` — `urip` (bawaan sejak v0.25.0) atau `mati`.
  `mati` berarti cara lama: spawn proses halaman setiap
  panjaluk, untuk semua kaca. Di v0.24.0 bawaan sengaja
  `mati` karena pool mailbox ±19 rps kalah spawn ±47 rps.
  Pool socket terukur lebih cepat dari spawn di loopback VM
  (worker 4, 20 sambungan, bawaan pool: halo ±540 lawan
  ±210 rps, kaca HTML 1,6 KiB ±360 lawan ±215, cithakan
  ±285 lawan ±215; angka VM berisik antarputaran, bukan
  bukti HP). RSS pohon pool sedikit di atas spawn (proses
  halaman+penjaga tetap hidup, ±150 lawan ±145 MiB pada
  pengukuran yang sama). Bawaan kecil
  (`pool_saben_kaca=4`, `pool_total=4` per worker); di HP
  RAM kecil atau situs jarang diakses, `pool_urip=mati`
  tetap pilihan sadar yang sah. Untuk aplikasi cepat pakai
  framework Laras yang persisten satu binari.
- `pool_saben_kaca` — `1..16`, bawaan `4`: proses pool paling
  banyak untuk satu kaca/rute di tiap worker, sekaligus
  batas bersamaan global kaca itu bila lebih kecil dari
  jumlah worker (lihat `pool_antre`). Bawaan 4 sama dengan
  `pool_total` supaya server sampai 4 worker tidak membayar
  antrean berkas; jumlah proses maksimum tidak berubah
  karena tetap dibatasi `pool_total`. Turunkan, misalnya ke
  `2`, hanya bila panjaluk bersamaan satu kaca memang mau
  dibatasi lebih ketat dari jumlah worker.
- `pool_total` — `1..16`, bawaan `4`: proses pool paling
  banyak semua kaca di tiap worker. Bila penuh, slot
  menganggur paling lama tidak dipakai dibuang dulu. Batas 16
  datang dari tabel proses latar sistem per worker. Di HP
  dengan RAM kecil turunkan, misalnya `pool_total = 4`.
- `pool_antre` — `0..10000`, bawaan `64`: antrean panjaluk
  bila batas bersamaan global (`pool_saben_kaca` atau
  `pool_total`) lebih kecil dari jumlah `worker`. Panjaluk
  yang tidak kebagian tempat dan antrean penuh ditolak
  `503` rapi dengan sirah `Retry-After`, bukan digantung.
  Bila batas pool tidak lebih kecil dari worker, antrean ini
  tidak dipakai sama sekali. Perlu diketahui: batas yang
  lebih kecil dari `worker` (misalnya
  `pool_saben_kaca=2` pada server 4 worker) berarti
  panjaluk halaman yang bersamaan memang dibatasi sejumlah
  itu untuk semua worker, dan antreannya lewat berkas slot
  di folder sauntara; itu pilihan sadar untuk membatasi
  beban bersamaan, bukan sekadar batas proses per worker.
  Naikkan `pool_saben_kaca`/`pool_total` sampai minimal
  jumlah `worker` bila batas bersamaan itu tidak diinginkan.
- `pool_daur_panjaluk` — `0..1000000`, bawaan `1000`: proses
  pool didaur ulang sesudah sekian panjaluk. `0` berarti tidak
  dari sebab ini. Selain itu proses juga didaur ulang bila
  keluaran kumulatifnya melewati 256 KiB: keluaran proses
  latar disimpan host sebagai satu tulisan yang tumbuh, dan
  membiarkannya tumbuh sampai belasan MiB membuat host
  menyalin tulisan itu berulang kali dan arenanya membengkak
  (terukur RSS host naik ratusan MiB pada halaman 1,6 KiB
  sebelum batas ini). Halaman berawak besar karena itu
  memulai proses baru lebih sering; itu disengaja dan
  dicatat di log sebagai daur ulang weton kumulatif.
- `pool_daur_detik` — `0..3600`, bawaan `1800`: proses pool
  didaur ulang sesudah sekian detik hidup; diperiksa saat
  slot dipakai lagi atau `/metrik` dibaca, jadi proses
  menganggur bisa hidup sedikit lebih lama. `0` berarti tidak
  dari sebab ini; umur proses latar sistem sendiri paling
  lama 3600 detik.
- `pool_rss_mib` — `0..65536`, bawaan `256` sejak v0.26.0
  (soak VM: RSS pool naik ±1 GiB dalam 65 detik tanpa batas;
  `0` = mati): batas RSS
  satu proses kaca dalam MiB, dibaca dari `/proc` di Linux.
  Pemeriksaan sesudah panjaluk berkala (panjaluk pertama slot
  lalu tiap 16 panjaluk) supaya membaca `/proc` tidak
  dibayar setiap panjaluk; proses bisa melewati batas
  selama beberapa panjaluk sebelum didaur ulang. Proses
  yang melewati batas didaur ulang sesudah
  wangsulannya selesai; yang melewati 4x batas dipateni di
  tengah panjaluk (alokasi yang lari). Keduanya dicatat di
  log + metrik. Di Windows tidak ada
  `/proc`, jadi batas ini tidak bisa dipeksa di sana dan
  tidak diklaim jalan; daur ulang panjaluk/waktu tetap jalan.

Perilaku lain yang perlu diketahui:

- **Crash diganti.** Kaca yang `metu`/crash/timeout
  (`halaman_wates_detik` tetap berlaku per panjaluk, bali
  `504`) atau keluarannya melewati `halaman_wates_bita`
  prosesnya dibuang; panjaluk berikutnya memulai proses baru.
  Kaca lain tidak ikut jatuh.
- **Reload dev atomik.** Mengubah kaca di mode dev membuat
  panjaluk berikutnya memakai binari baru dan proses pool
  baru; panjaluk lama yang sedang jalan selesai di proses
  lama. Produksi tidak memolling berkas, jadi pool produksi
  tidak reload sampai server dimulai ulang.
- **Mandheg rapi.** Ctrl-C/SIGTERM menguras panjaluk yang
  jalan, lalu proses pool berhenti; tidak ada proses halaman
  yatim yang tertinggal di Linux.
- **Metrik dan log.** `/metrik` menambah metrik Prometheus
  `jowo_skrip_pool_*` per worker: proses sibuk/menganggur,
  antrean saat ini, panjaluk, pemakaian ulang, pembuatan,
  daur ulang, crash, timeout, antrean, 503, RSS, dan kaca
  yang tiba spawn. Log server mencatat daur ulang, crash,
  timeout, 503, dan fallback spawn dengan nama kacanya.
- **Diagnosis dari kaca.** `skrip.proses_persisten()` memberi
  `bener` bila panjaluk ini dilayani proses pool dan
  `skrip.pool_urut()` nomor urut panjaluk di proses itu
  (`0` bila spawn). Kaca tidak perlu membedakan keduanya;
  pakai hanya untuk catatan/diagnosis.

```jowo
nganggo skrip
nganggo sistem
wadah cacah: utuh = 40
cacah = cacah + 1
skrip.teks(200, "pid=" + dadi_tulisan(sistem.pid()) + " cacah=" + dadi_tulisan(cacah))
```

Kaca di atas selalu menjawab `cacah=41` walaupun `pid`-nya
sama antar-panjaluk: `wadah` diisi ulang tiap panjaluk.

Batas jujur pool: proses pool adalah proses halaman
tepercaya yang sama seperti spawn, bukan sandbox
multi-tenant. Keadaan native modul yang dibuka halaman
(sambungan, berkas, ulir latar) hidup sampai daur ulang;
jangan simpan data panjaluk di sana. Batas proses adalah per
worker, jadi total proses menganggur paling banyak
`pool_total × worker`. Angka beban pool dibuktikan di
loopback VM; HP ARM64 dan PC Windows belum
terbukti sampai diuji di sana.

## API panjaluk satu per satu

Halaman mulai dengan `nganggo skrip`. Semua fungsi di bawah
dipanggil lewat awalan `skrip.`, misalnya `skrip.cara()`.
Nilai tulisan yang tidak ada selalu kembali sebagai `""`,
bukan galat, supaya halaman pemula tetap sederhana; periksa
dengan `dawa(nilai) > 0`.

### Cara, dalan, dan isi dalan

- `skrip.cara() -> tulisan` — cara HTTP: `"GET"`, `"POST"`,
  dan kawan-kawan.
- `skrip.dalan() -> tulisan` — dalan panjaluk, misalnya
  `"/barang/2"`.
- `skrip.isi_dalan(jeneng) -> tulisan` — isi tangkapan
  `[jeneng]` dari nama berkas; `""` bila tidak ada. Di
  `barang/[id].jowo`, `skrip.isi_dalan("id")` memberi `"2"`
  untuk `/barang/2`. Ubah ke angka dengan
  `tulisan_dadi_utuh(...)` sesudah memeriksa tidak kosong.
- `skrip.cara_diidini(&["GET", "POST"]) -> bolean` — benar bila
  cara panjaluk termasuk daftar itu. Bila salah, server sudah
  mengirim wangsulan 405 beserta sirah `Allow`; halaman
  tinggal berhenti (lihat `api/info.jowo`).

### Pitakon (query string)

- `skrip.isi_pitakon(jeneng) -> tulisan` — nilai pitakon
  pertama, misalnya `?jeneng=Budi` memberi `"Budi"`.
- `skrip.pitakon_akeh(jeneng) -> dhaptar<tulisan>` — semua
  nilai pitakon bernama sama, untuk `?tag=a&tag=b`.
- `skrip.pitakon_utuh(jeneng, baku) -> utuh` — nilai pitakon
  sebagai angka; `baku` dipakai bila tidak ada atau bukan
  angka.

### Isian formulir dan badan panjaluk

- `skrip.isian(jeneng) -> tulisan` — isian formulir POST
  (`application/x-www-form-urlencoded` atau multipart).
- `skrip.isian_utuh(jeneng, baku) -> utuh` — isian sebagai
  angka dengan nilai baku.
- `skrip.isian_bolean(jeneng) -> bolean` — isian kotak
  centang: benar bila terkirim bernilai benar.
- `skrip.jinis_isi() -> tulisan` — jenis isi badan panjaluk
  (Content-Type), misalnya `"application/json"`.
- `skrip.isi_mentah() -> tulisan` — badan panjaluk mentah
  sebagai tulisan. Badan biner besar berbatas; untuk unggahan
  pakai API unggahan, bukan ini.

### Badan JSON

- `skrip.json_ana() -> bolean` — benar bila badan panjaluk
  JSON yang sah.
- `skrip.json_teks(jeneng) -> tulisan` — perangan tulisan dari
  objek JSON badan, `""` bila tidak ada/bukan tulisan.
- `skrip.json_utuh(jeneng, baku) -> utuh` — perangan angka
  utuh dari objek JSON badan, dengan nilai baku.

### Sirah, titipan, dan keterangan sambungan

- `skrip.sirah(jeneng) -> tulisan` — sirah (header) panjaluk,
  misalnya `skrip.sirah("User-Agent")`.
- `skrip.titipan(jeneng) -> tulisan` — cookie titipan dari
  browser. Nilai cookie datang dari pengguna: jangan
  dipercaya mentah-mentah.
- `skrip.alamat_klien() -> tulisan` — alamat IP klien. Di
  belakang proxy hanya benar bila proxy tepercaya diatur
  (bab 25); jangan percaya sirah `X-Forwarded-For` mentah.
- `skrip.skema() -> tulisan` — `"http"` atau `"https"`.
- `skrip.protokol() -> tulisan` — misalnya `"HTTP/1.1"` atau
  `"HTTP/2"`.
- `skrip.tandha_panjaluk() -> tulisan` — tanda unik panjaluk
  untuk dicocokkan dengan cathetan server.
- `skrip.nonce_csp() -> tulisan` — nonce CSP panjaluk ini,
  untuk skrip/gaya sebaris yang memang perlu.
- `skrip.arep_json() -> bolean` — benar bila klien meminta
  JSON lewat sirah `Accept`; berguna memilih `galat` lawan
  `galat_json`.

### Konfig dan mode

- `skrip.konfig(kunci, gawan) -> tulisan` — nilai kunci
  `layani.konfig`, misalnya `skrip.konfig("jeneng_situs", "Situs Jowo")`.
- `skrip.mode() -> tulisan` — `"dev"` atau `"produksi"`.
- `skrip.pangembangan() -> bolean` — benar bila mode dev.

## Wangsulan satu per satu

Halaman mengirim **satu** wangsulan. Sirah dan titipan
dipasang sebelum wangsulan dikirim.

- `skrip.sirah_pasang(jeneng, nilai)` — memasang sirah
  wangsulan, misalnya `skrip.sirah_pasang("X-Situs-Jowo", "skrip")`
  di beranda contoh.
- `skrip.titipan_pasang(jeneng, nilai, umur_detik, aman) -> bolean` — memasang cookie HttpOnly SameSite=Lax Path=/; Secure bila aman bener atau skema HTTPS.
  Cookie sesi dan CSRF diatur server dengan tanda aman
  (HttpOnly, SameSite, Secure di HTTPS); cookie contoh seperti
  `kunjungan` di beranda hanya untuk tampilan.
- `skrip.titipan_busak(jeneng)` — menghapus cookie.
- `skrip.kaca(kode, html)` — kaca HTML dari tulisan. Isi dari
  pengguna wajib diloloskan dulu dengan `skrip.lolos(...)`.
- `skrip.teks(kode, tulisan)` — wangsulan teks biasa.
- `skrip.json(kode, tulisan_json)` — wangsulan JSON dari
  tulisan yang sudah jadi JSON.
- `skrip.json_saka(kode, nilai)` — wangsulan JSON dari
  jinising `json` (dibuat lewat `nganggo data`, lihat bawah).
- `skrip.pesen_json(kode, pesen)` — JSON sederhana berisi
  pesen, untuk API.
- `skrip.galat(kode, pesen)` — kaca galat; memakai
  `_galat/404.jowo`/`_galat/500.jowo` bila ada.
- `skrip.galat_json(kode, pesen)` — galat berbentuk JSON,
  untuk API.
- `skrip.alih(dalan)` — mengalihkan (redirect) ke dalan lain,
  misalnya sesudah masuk berhasil `skrip.alih("/")`.
- `skrip.alih_kode(kode, dalan)` — alih dengan kode pilihan
  (301, 302, 303, 307, 308).
- `skrip.kosong(kode)` — wangsulan tanpa badan, misalnya 204.
- `skrip.berkas(dalan_relatif)` — mengirim berkas sebagai
  unduhan. Jalur relatif terhadap folder situs dan tetap
  dijaga anti traversal.
- `skrip.berkas_tampil(dalan_relatif)` — mengirim berkas
  untuk ditampilkan di browser (inline), bukan diunduh.
- `skrip.cithakan(jeneng, data) -> asil<tulisan, tulisan>` —
  merender cithakan menjadi tulisan HTML; `data` jinising
  `json`. Berguna bila hasil render perlu diolah dulu.
  Mesin template sejak v0.26.0 tinggal di modul web
  (`web.cithakan_teks`, `web.cithakan_teks_oyod`,
  `web.cithakan_berkas`); `skrip.cithakan`/`skrip.cithakan_teks`
  adalah shim kompatibilitas yang mengisi oyod dan isian CSRF
  dari frame host, hasilnya sama persis. Sejak v0.27.0 ada
  rencana render `web.cithakan_kompile_teks(isi, jeneng)` /
  `web.cithakan_kompile_berkas(jeneng, oyod)` lalu
  `web.cithakan_render_rencana(&owah rencana, data, csrf)` /
  `web.cithakan_render_rencana_oyod(&owah rencana, data,
  oyod, csrf)`: template diurai, diperiksa konteks HTML, dan
  ekspresinya dikompile sekali (galat ekspresi di cabang mati
  juga dilaporkan saat kompile), lalu dirender berkali-kali
  dengan data baru. `kompile_berkas` juga mengompile semua
  `kalebu`/`komponen`/`rangka` yang dirujuk sebagai snapshot:
  perubahan berkas baru terlihat sesudah kompile ulang,
  jadi ini jalur produksi. Render teks/berkas biasa tetap
  membaca ulang berkas setiap permintaan (reload
  pengembangan), dan berkas yang sama dalam satu render
  hanya dibaca/diurai sekali.
- `skrip.cithakan_kaca(kode, jeneng, data)` — merender
  cithakan langsung sebagai kaca HTML berkode itu. Ini yang
  dipakai beranda dan halaman barang contoh.
- `skrip.miwiti(kode, jinis_isi)` — membuka
  wangsulan mili (streaming); sirah dikirim sekali di awal.
- `skrip.kirim(potongan)` — mengirim satu potongan mili.
- `skrip.rampung()` — menutup wangsulan mili, atau berhenti
  sesudah wangsulan yang sudah dikirim server (misalnya 405
  dari `cara_diidini`).

Pembantu pelolosan dan HTML:

- `skrip.lolos(tulisan) -> tulisan` — meloloskan HTML
  (`<`, `>`, `&`, kutip) untuk isi kaca.
- `skrip.lolos_atribut(tulisan) -> tulisan` — meloloskan
  untuk di dalam atribut, misalnya `value="..."`.
- `skrip.alamat_aman(url) -> tulisan` — membersihkan alamat
  tujuan alih/tautan dari pengguna; alamat berbahaya
  (misalnya `javascript:`) menjadi dalan aman.
- `skrip.html_*` — pembantu komponen HTML aman (judhul,
  paragraf, pranala, dhaptar, dan kawan-kawannya) yang
  meloloskan isinya, sekeluarga `web.html_*` di bab 11.

### Data cithakan berbentuk jinising json

Data untuk `cithakan`/`cithakan_kaca` adalah jinising `json`,
dibuat dengan modul `data` (bab 09). Tanda tangan persisnya
ada di `pustaka/lawas/json.jowo` dan kepala
`pustaka/data/utama.jowo`; yang paling sering dipakai:

```jowo
nganggo skrip
nganggo data

iki isi = data.json_objek_kosong()
iki _a = data.json_atur(isi, "jeneng", data.json_saka_tulisan("Budi"))
iki _b = data.json_atur(isi, "umur", data.json_saka_utuh(20))
iki _c = data.json_atur(isi, "wis_mlebu", data.json_saka_bolean(bener))
iki dhaptar = data.json_dhaptar_kosong()
iki _d = data.json_tambah(dhaptar, data.json_saka_tulisan("kopi"))
iki _e = data.json_atur(isi, "barang_kabeh", dhaptar)
skrip.cithakan_kaca(200, "omah.cithakan", isi)
```

`json_atur` dan `json_tambah` mengembalikan `asil`; contoh
menyimpannya ke nama berawalan `_` karena kunci dan nilai di
contoh selalu sah. Di kode sungguhan periksa `asil` itu bila
kuncinya datang dari pengguna.

## Sesi, masuk, dan CSRF

Sesi bersama disimpan server (SQLite WAL atau PostgreSQL,
sesuai konfig), jadi semua worker melihat sesi yang sama.
Cookie sesi hanya membawa tanda acak; data sesi tidak pernah
dikirim ke browser.

- `skrip.sapa() -> mbokmenawa<tulisan>` — jeneng panganggo yang sedang
  masuk; `OraAna` bila belum masuk. Halaman contoh memakai
  `sapa_teks()` untuk pemeriksaan sederhana.
- `skrip.sapa_teks() -> tulisan` — jeneng panganggo sebagai tulisan (kosong bila durung mlebu), siap tampil
  untuk pengguna yang masuk; `""` bila belum masuk.
- `skrip.gawe_sesi(salinan(jeneng))` — memulai sesi sesudah sandi
  terbukti benar, seperti di `mlebu.jowo`. Tanda sesi diganti
  baru saat masuk (anti session fixation).
- `skrip.metu_sesi()` — membuang sesi dan cookie sesi, seperti
  di `metu.jowo`.
- `skrip.sesi_jupuk(kunci) -> mbokmenawa<tulisan>` — membaca data sesi.
- `skrip.sesi_simpen(kunci, nilai)` — menyimpan data sesi.
- `skrip.sesi_busak(kunci)` — menghapus satu kunci sesi.
- `skrip.pesen_sapisan_simpen(pesen)` — menyimpan pesen
  sapisan (flash message): tampil sekali di kaca berikutnya.
- `skrip.pesen_sapisan_jupuk() -> mbokmenawa<tulisan>` — mengambil pesen
  sapisan sekaligus menghapusnya; `OraAna` bila tidak ada.
  Beranda contoh menampilkannya sesudah masuk berhasil.

CSRF melindungi POST formulir dari situs lain yang menumpang
cookie pengguna:

- `skrip.tandhatandha_csrf() -> tulisan` — token CSRF sesi ini.
- `skrip.csrf_isian() -> tulisan` — isian tersembunyi siap
  tempel di formulir HTML buatan tangan.
- Di cithakan, `{% csrf %}` menulis isian tersembunyi yang
  sama.
- `skrip.csrf_bener() -> bolean` — memeriksa token pada
  POST ini. Bila `csrf_wajib = urip`, POST formulir tanpa
  token benar ditolak; halaman contoh memeriksanya sendiri
  supaya bisa menampilkan pesen yang ramah.

Pola masuk contoh (`mlebu.jowo`), diringkas:

```jowo
nganggo skrip
nganggo "_pustaka/data_situs.jowo" dadi data_situs

yen skrip.cara() == "POST":
    yen ora skrip.csrf_bener():
        skrip.galat(403, "Token CSRF ora cocog.")
    liyane:
        iki jeneng = skrip.isian("jeneng")
        iki sandi = skrip.isian("sandi")
        yen data_situs.priksa_mlebu(salinan(jeneng), sandi):
            skrip.gawe_sesi(salinan(jeneng))
            skrip.pesen_sapisan_simpen("Sugeng rawuh maneh, " + jeneng + ".")
            skrip.alih("/")
        liyane:
            skrip.galat(401, "Jeneng utawa sandi kliru.")
```

Akun contoh `budi` / `sandi-contoh` adalah **demo**: sandinya
bisa diganti dari lingkungan `JOWO_SANDI_CONTOH`, dan
pemeriksaannya ada di `_pustaka/data_situs.jowo`. Situs
sungguhan wajib menyimpan cithakan Argon2id lewat modul
`layanan` (bab 12) dan tidak pernah membandingkan sandi
mentah. Keluar (`metu.jowo`) memakai POST + CSRF, bukan
tautan GET, supaya situs lain tidak bisa mengeluarkan
pengguna diam-diam. Formulir POST contoh (`formulir.jowo`)
menolak yang belum masuk dengan pesen "mlebu dhisik".

## Unggahan aman

Formulir unggahan memakai `enctype="multipart/form-data"`.
Berkas yang datang disimpan server sementara di
`unggahan_wadhah` dengan batas `unggahan_wates`; halaman
memutuskan berkas mana yang disimpan permanen.

API bageyan (part) unggahan satu per satu:

- `skrip.cacah_bageyan() -> utuh` — jumlah bageyan multipart.
- `skrip.jeneng_bageyan(indeks) -> tulisan` — nama isian
  bageyan itu, misalnya `"berkas"`.
- `skrip.jeneng_berkas_bageyan(indeks) -> tulisan` — nama
  berkas asli dari pengguna. **Jangan** dipakai sebagai jalur
  simpan: nama itu bisa berisi `../` atau nama berbahaya.
- `skrip.jinis_bageyan(indeks) -> tulisan` — jenis isi
  bageyan menurut pengirim; jangan dipercaya mentah-mentah.
- `skrip.ukuran_bageyan(indeks) -> utuh` — ukuran bita.
- `skrip.berkas_unggahan(jeneng_isian) -> mbokmenawa<utuh>` — indeks
  bageyan berkas bernama isian itu; `OraAna` bila tidak ada.
- `skrip.simpen_unggahan(indeks, wadhah_relatif, ekstensi_diidini) -> asil<tulisan, tulisan>`
  — memeriksa ekstensi terhadap daftar izin (misalnya
  `&["txt", "png", "jpg"]`) dan ukuran, lalu menyimpan ke wadhah
  relatif di dalam situs dengan **nama baru buatan server**.
  `Kasil(jeneng)` memberi nama hasil simpan; `Kliru(pesen)`
  menjelaskan penolakannya.

Pola contoh (`unggah.jowo`): hanya yang sudah masuk, wajib
CSRF, hanya txt/png/jpg, paling besar 2 MiB, disimpan ke
`_data/unggahan`, dan nama hasil ditampilkan lolos:

```jowo
iki indeks = -1
cocogake skrip.berkas_unggahan("berkas"):
    Ana(i): indeks = i
    OraAna: indeks = -1
yen indeks < 0:
    skrip.galat(400, "Ora ana berkas sing diunggah.")
liyane:
    cocogake skrip.simpen_unggahan(indeks, "_data/unggahan", &["txt", "png", "jpg"]):
        Kasil(jeneng_asil):
            skrip.teks(200, "Berkas kasimpen minangka " + jeneng_asil)
        Kliru(pesen):
            skrip.galat(400, "Unggahan ditolak: " + pesen)
```

Folder `_data/` tidak dilayani ke browser, jadi berkas
unggahan tidak bisa dibuka langsung lewat dalan. Bila berkas
memang harus ditampilkan, kirim lewat halaman yang memeriksa
hak akses lalu `skrip.berkas_tampil(...)`, jangan membuka
folder unggahan sebagai ajeg.

## Cithakan satu per satu

Cithakan tinggal di `_cithakan/` dan dirender dengan data
jinising `json`. Semua keluaran `{{ }}` diloloskan HTML
secara bawaan; itulah pertahanan utama melawan XSS.

- `{{ ekspresi }}` — menampilkan nilai **diloloskan**.
  `{{ jeneng }}` aman walau jeneng berisi `<script>`.
  Jalur bersarang memakai titik: `{{ barang.jeneng }}`.
- `{{{ ekspresi }}}` — menampilkan **mentah** tanpa lolos.
  Hanya untuk HTML yang kamu buat dan percaya sendiri, tidak
  pernah untuk masukan pengguna.
- `{# komentar #}` — komentar cithakan; tidak dikirim ke
  browser.
- `{% yen syarat %} ... {% liyane %} ... {% rampung %}` —
  percabangan. `liyane` boleh tidak ada.
- `{% kanggo barang ing barang_kabeh %} ... {% rampung %}` —
  perulangan dhaptar. Di dalam perulangan tersedia `barang`
  (isi), `indeks` (nomor mulai 0), `kapisan` (benar di isi
  pertama), dan `pungkasan` (benar di isi terakhir).
- `{% kalebu "bageyan/sikil.cithakan" %}` — menyisipkan
  cithakan lain dengan data yang sama (include).
- `{% komponen "bageyan/kertu_barang.cithakan" barang %}` —
  menyisipkan komponen dengan satu data pilihan; di dalam
  komponen data itu tersedia sebagai `barang` (component).
- `{% rangka "rangka.cithakan" %}` di awal cithakan kaca,
  lalu `{% bageyan judhul %}...{% rampung %}` mengisi panggon
  bernama rangka (layout + block). Awak cithakan di luar
  bageyan adalah isi utama; `{% bageyan isi %}` tidak dipakai.
- Di rangka: `{% panggon judhul %}isi baku{% rampung %}` adalah
  tempat bageyan bernama disisipkan (isi baku dipakai bila kaca
  tidak mengisinya), dan `{% panggon isi %}{% rampung %}` adalah
  tempat awak utama cithakan kaca.
- `{% csrf %}` — isian tersembunyi token CSRF untuk formulir
  di dalam cithakan.

Ekspresi cithakan yang didukung: jalur (`barang.jeneng`),
literal tulisan/angka/bolean, `ora`, `lan`, `utawa`,
perbandingan padha dan banding (`==`, `!=`, `<`, `>`, `<=`,
`>=`), dan aritmetika dasar (`+`, `-`, `*`, `/`). Cithakan
sengaja bukan bahasa pemrograman penuh: logika berat tetap di
halaman `.jowo` dan `_pustaka/`, cithakan hanya menampilkan.

Contoh rangka dan kaca beranda ada di
`_cithakan/rangka.cithakan` dan `_cithakan/omah.cithakan`;
komponen kartu barang di
`_cithakan/bageyan/kertu_barang.cithakan` dipakai beranda dan
daftar barang sekaligus.

### XSS: contoh yang wajib dicoba

Buka `http://127.0.0.1:8767/?jeneng=<script>alert(1)</script>`.
Nama itu datang dari pitakon pengguna dan ditampilkan beranda
lewat `{{ jeneng }}`, jadi browser menampilkannya sebagai
teks biasa, bukan menjalankan skrip. Aturannya sederhana:
**semua keluaran pengguna diloloskan** — `{{ }}` di cithakan,
`skrip.lolos`/`lolos_atribut` di kaca buatan tangan, dan
`{{{ }}}` tidak pernah untuk masukan pengguna.

## JSON API dan mili

`api/info.jowo` menunjukkan API JSON: GET memberi info situs
dan daftar barang, POST menerima badan `{"jeneng": "..."}` dan
membalas sapaan, cara lain dijawab 405 oleh `cara_diidini`.
Uji dari terminal HP yang lain, siap salin-tempel:

```bash
curl -s http://127.0.0.1:8767/api/info
curl -s -X POST -H 'Content-Type: application/json' -d '{"jeneng":"Budi"}' http://127.0.0.1:8767/api/info
curl -s -i -X DELETE http://127.0.0.1:8767/api/info
```

Perintah ketiga menjawab 405. API tanpa cookie boleh
mematikan CSRF untuk dalannya sendiri; API yang memakai
cookie sesi tetap wajib CSRF atau tanda lain.

`mili.jowo` menunjukkan wangsulan mili (streaming):
`miwiti` membuka, `kirim` mengirim potongan satu per satu,
`rampung` menutup. Buka `http://127.0.0.1:8767/mili` dan
potongan muncul bertahap. Batas total badan dan waktu tetap
berlaku; mili bukan sambungan tanpa batas.

## Cache kompile dan muat ulang: dev lawan produksi

Halaman `.jowo` dikompile server; hasil kompile disimpan di
cache supaya panjaluk berikutnya cepat.

- **Dev** (`mode = dev` atau `--dev`): server mengawasi
  berkas situs. Mengubah kaca, cithakan, `_pustaka`, atau
  konfig membuat panjaluk berikutnya memakai versi baru tanpa
  memulai ulang (muat ulang otomatis). Galat ditampilkan rinci
  untuk pengembang. Ini mode belajar di HP.
- **Produksi** (`mode = produksi` atau `--produksi`): cache
  kompile penuh dan tidak diawasi; mengubah berkas butuh
  memulai ulang server atau deploy ulang. Galat ke pengunjung
  umum saja (`_galat/500.jowo` + tandha panjaluk), rincian di
  cathetan server.
- `--tanpa-cache` memaksa kompile ulang setiap panjaluk di
  mode apa pun. Lambat dan hanya untuk memburu bug cache;
  jangan dipakai melayani pengunjung.

Setiap panjaluk menjalankan kode tingkat atas halaman lagi.
Dengan pool persisten (bawaan v0.24.0, lihat bagian pool di
atas) proses halamannya tetap hidup per worker; dengan
`pool_urip = mati` setiap panjaluk menjalankan proses halaman
sendiri (spawn per panjaluk). Di kedua cara keadaan halaman
tidak bocor antar-panjaluk. Data bersama antar-worker lewat
sesi/database, bukan variabel global.

## Deploy di Ubuntu HP

Situs skrip adalah folder biasa. Yang harus jalan bersama
satu versi: binari `jowo`, folder `pustaka/` di sampingnya,
dan folder situsmu. Contoh alur di HP, dari folder hasil
ekstrak paket Jowo v0.23.0:

```bash
cd contoh-situs-skrip && jowo layani --priksa
cd contoh-situs-skrip && jowo layani --produksi
```

Lalu buka `http://127.0.0.1:8767/` di browser HP. Untuk
situsmu sendiri salin folder situs ke tempat tetap, misalnya
`~/situsku`, lalu:

```bash
cd ~/situsku && jowo layani --priksa
cd ~/situsku && jowo layani --produksi
```

Catatan HP/proot: `sudo` di proot bukan root sungguhan dan
port di bawah 1024 bisa gagal; pakai port besar seperti 8767
dan alamat `127.0.0.1` untuk pemakaian sendiri. Membuka situs
HP ke jaringan (`--alamat 0.0.0.0`) berarti siapa pun di
jaringan itu bisa mencobanya: lakukan hanya bila memang siap,
dengan sandi demo diganti dari lingkungan dan mode produksi.

## Deploy di server

Di server Linux sungguhan polanya sama, ditambah pengelola
proses, TLS, dan proxy tepercaya dari bab 24/25:

1. Salin folder situs, binari `jowo`, dan `pustaka/` satu
   versi ke server. Periksa dulu:
   `cd situsku && jowo layani --priksa`.
2. Jalankan mode produksi di belakang pengelola proses.
   Contoh unit systemd ringkas (sesuaikan jalur pengguna
   servermu; ini satu-satunya contoh di bab ini yang jalurnya
   memang milik servermu sendiri):

   ```ini
   [Unit]
   Description=Situs skrip Jowo
   After=network.target

   [Service]
   WorkingDirectory=/srv/situsku
   ExecStart=/usr/local/bin/jowo layani /srv/situsku --produksi
   Restart=on-failure
   User=www-data

   [Install]
   WantedBy=multi-user.target
   ```

3. TLS: pakai sertifikat berkas atau ACME otomatis dari
   fondasi server publik (bab 25). Kunci TLS dan rahasia lain
   datang dari lingkungan/berkas berizin ketat, tidak pernah
   dari `layani.konfig` yang ikut tersalin.
4. Proxy tepercaya: bila di belakang reverse proxy/load
   balancer, atur proxy tepercaya seperti bab 25 supaya
   `alamat_klien()` dan `skema()` benar. Tanpa itu, jangan
   percaya sirah `X-Forwarded-For`.
5. Sesi: satu mesin cukup `sesi = sqlite` (WAL, bersama
   antar-worker). Banyak mesin atau beban besar pakai
   `sesi = postgres` dengan alamat database dari lingkungan.
6. Cadangkan `_data/` (sesi dan unggahan) bersama folder
   situs; folder itu tidak ikut contoh dan tidak dilayani ke
   browser.

## Keamanan satu per satu

- **Traversal**: dalan `..`, jalur mutlak, dan tautan
  simbolik keluar folder ditolak untuk ajeg, `berkas`, dan
  unggahan. Nama berkas unggahan asli tidak pernah jadi jalur.
- **Ajeg hanya `ajeg/`**: kaca `.jowo`, `_cithakan`,
  `_pustaka`, `_data`, dan `layani.konfig` tidak dilayani apa
  adanya. Jangan taruh berkas rahasia di `ajeg/`.
- **Rahasia tidak di konfig**: sandi, token, kunci TLS, dan
  alamat database berpassword datang dari lingkungan.
  `layani.konfig` aman ikut tersalin dan terbaca.
- **CSRF**: `csrf_wajib = urip`, formulir POST memakai
  `{% csrf %}` atau `csrf_isian()`, halaman memeriksa
  `csrf_bener()`. Keluar dan tindakan mengubah data selalu
  POST, tidak pernah GET.
- **Cookie**: cookie sesi/CSRF diatur server (HttpOnly,
  SameSite, Secure di HTTPS, tanda sesi diganti saat masuk).
  Cookie buatan halaman seperti `kunjungan` hanya untuk
  tampilan, jangan untuk keputusan keamanan.
- **XSS**: semua keluaran pengguna diloloskan (`{{ }}`,
  `lolos`, `lolos_atribut`); `{{{ }}}` hanya HTML tepercaya
  buatan sendiri; tujuan alih dari pengguna lewat
  `alamat_aman`.
- **Wates (batas)**: ukuran unggahan (`unggahan_wates`),
  badan panjaluk, jumlah kaca (512), sambungan per worker dan
  per IP, serta waktu halaman berbatas. Batas adalah pagar,
  bukan pengganti pemeriksaan di halaman.
- **Sandi**: contoh demo bukan pola sungguhan. Login
  sungguhan memakai cithakan Argon2id modul `layanan`, batas
  percobaan masuk, dan sandi tidak pernah disimpan mentah.
- **Kode halaman tepercaya**: halaman `.jowo` adalah kode
  yang kamu percaya, bukan sandbox multi-tenant. Jangan
  menjalankan halaman dari orang yang tidak kamu percaya di
  server yang sama dengan data penting.

## Migrasi dari pangolah `web.rute_*` lama

Pangolah lama tetap jalan; migrasi hanya bila rasa berkas-kaca
lebih cocok. Padanan kasarnya:

| Pangolah lama (bab 11/24/25) | Mode skrip |
|---|---|
| `web.rute_jupuk("/", omah)` + `upomo omah(klien, p)` | Berkas `index.jowo`, kode tingkat atas |
| `web.rute_jupuk("/barang/:id", ...)` | Berkas `barang/[id].jowo`, `skrip.isi_dalan("id")` |
| `web.rute_ajeg("/ajeg", "ajeg")` | Folder `ajeg/` otomatis |
| `web.rute_kaca(klien, 200, html)` | `skrip.kaca(200, html)` atau `skrip.cithakan_kaca(...)` |
| `web.rute_json(klien, 200, teks)` | `skrip.json(200, teks)` / `skrip.json_saka(200, nilai)` |
| `web.http_miwiti_wangsulan` + `http_kirim_potongan` + `http_rampung_wangsulan` | `skrip.miwiti` + `skrip.kirim` + `skrip.rampung` |
| `web.rute_mlaku(alamat, port)` | `jowo layani` + `layani.konfig` |
| Pangolah 404/500 buatan sendiri | `_galat/404.jowo` / `_galat/500.jowo` |
| Sesi/CSRF/unggahan API `web.http_*` | API `skrip.sesi_*`, `skrip.csrf_*`, `skrip.simpen_unggahan` |

Yang tidak ikut pindah: WebSocket event, pangolah mentah
sambungan, dan pengaturan server sangat rinci tetap di mode
pangolah. Situs boleh memakai mode skrip untuk kaca dan tetap
menjalankan program pangolah terpisah untuk kebutuhan itu.

## Windows: subset dan batas

Di Windows perintahnya `..\jowo.exe layani` dari
folder situs, lalu buka `http://127.0.0.1:8767/`. Batas yang
berlaku, sama seperti fondasi server publik:

- Satu worker saja; `worker` lebih dari 1 ditolak jelas dan
  server jalan satu worker. Sesi SQLite tetap jalan.
- Tidak ada epoll/IOCP: sambungan dilayani pola Windows yang
  ada, jadi angka beban Linux tidak berlaku di sini.
- TLS dan ACME mengikuti batas Windows bab 25; untuk belajar
  di Windows pakai HTTP `127.0.0.1` saja.
- Jalur memakai pemisah `\` di terminal Windows, tetapi
  dalan situs dan nama berkas contoh tetap sama.

## Batas jujur mode skrip

- **Batasnya jelas.** Tidak ada
  `include` bebas, tidak ada penulisan ulang dalan bebas.
  Yang ada: berkas-kaca, cithakan, sesi/CSRF, unggahan, JSON,
  ajeg, mili.
- **Tidak ada WebSocket di mode skrip.** WebSocket event tetap
  di mode pangolah `web` (bab 25).
- **Pool persisten, bukan sandbox.** Proses halaman tetap
  hidup per worker (bawaan) atau spawn per panjaluk
  (`pool_urip = mati`); keadaan halaman direset tiap
  panjaluk, tetapi keadaan native yang dibuka halaman hidup
  sampai daur ulang. Lihat bagian pool untuk batasnya.
- **Paling banyak 512 kaca** `.jowo` per situs.
- **Badan biner dan streaming berbatas.** Unggahan dibatasi
  `unggahan_wates`; badan mentah dan mili punya batas total
  dan waktu.
- **Kode halaman tepercaya, bukan sandbox multi-tenant.**
  Halaman bisa memakai modul Jowo yang sama seperti program
  biasa; jangan layani halaman orang tak tepercaya.
- **Bukti belum merata.** Mode skrip v0.23.0 dibuktikan
  sejauh yang ditulis di `CATATAN-JOWO-0.23.0.md`. HP ARM64,
  PC Windows, dan internet publik belum terbukti
  sampai benar-benar diuji di sana; jangan klaim sebaliknya.

## Kangelan umum

- **Port sudah dipakai.** Server lain masih jalan di 8767.
  Berhentikan dengan Ctrl-C di terminalnya, atau layani di
  port lain: `cd ~/situsku && jowo layani --port 8768`, lalu
  buka `http://127.0.0.1:8768/`.
- **404 padahal berkas ada.** Periksa nama berkas persis:
  dalan `/barang` butuh `barang/index.jowo` atau
  `barang.jowo`; folder berawalan `_` tidak pernah jadi dalan.
  Jalankan `jowo layani --priksa` di folder situs.
- **POST ditolak 403.** Token CSRF hilang atau basi. Formulir
  wajib memuat `{% csrf %}` (cithakan) atau `csrf_isian()`
  (kaca buatan tangan), dan kaca formulir harus dibuka dari
  situs yang sama sesudah masuk.
- **Sudah masuk tetapi `sapa()` kosong.** Cookie sesi tidak
  terkirim: periksa browser menerima cookie dari
  `127.0.0.1`, dan `sesi`/`db` di konfig bisa ditulis server
  (folder `_data/` ada dan boleh ditulis).
- **Unggahan ditolak.** Ekstensi di luar txt/png/jpg atau
  ukuran melewati `unggahan_wates` (2 MiB di contoh). Pesan
  `Kliru` dari `simpen_unggahan` menyebut sebabnya.
- **Perubahan tidak terlihat.** Di produksi cache tidak
  diawasi: mulai ulang server. Di dev, pastikan berkas yang
  diubah memang di folder situs yang dilayani.
- **Galat 500 di produksi tanpa rincian.** Itu disengaja.
  Catat tandha panjaluk di kaca 500, lalu cari di cathetan
  server; di dev rincian tampil untuk pengembang.

## Latihan kecil

1. Tambah kaca `sapa.jowo` yang membaca `?jeneng=` dan
   menyapa lolos, lalu tautkan dari beranda.
2. Tambah barang keempat di `_pustaka/data_situs.jowo` dan
   periksa `/barang/4` serta daftar barang.
3. Ganti sandi demo lewat `JOWO_SANDI_CONTOH` dan buktikan
   sandi lama ditolak.
4. Unggah berkas `.txt` kecil, lalu coba berkas `.exe` dan
   berkas lebih dari 2 MiB; baca pesan penolakannya.
5. Jalankan `jowo layani --priksa`, lalu layani
   `--produksi` dan bandingkan kaca galatnya.
