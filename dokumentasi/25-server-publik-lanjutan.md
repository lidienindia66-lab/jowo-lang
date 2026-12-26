# 25 — Server publik lanjutan (v0.22.0)

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


Bab ini menjelaskan satu per satu server publik lanjutan Jowo
v0.22.0 di atas fondasi v0.21.0 (bab 24): HTTP/2, TLS dengan
SNI/ALPN/rotasi, sertifikat otomatis ACME, sesi dan kawan-kawan
bersama antarworker/antarinstans, keamanan login, WebSocket
event, berkas statis modern, PostgreSQL lanjutan, dan operasi
deploy. Dokumentasi bahasa Indonesia; sintaks, kode, dan
keluaran tetap bahasa Jawa.

Contoh yang benar-benar jalan ada di
`contoh-server-publik-lanjutan/`:

```bash
cd contoh-server-publik-lanjutan
jowo utama.jowo
# buka http://127.0.0.1:8766/
curl --http2-prior-knowledge http://127.0.0.1:8766/api/info
```

Bawaannya HTTP lokal supaya langsung jalan di HP/VM tanpa DNS
dan port publik; HTTPS otomatis dihidupkan lewat konfigurasi
(bab 4). Contoh berkas deploy (systemd, Docker, Nginx, Caddy,
HAProxy) ada di `deploy/`.

## 1. HTTP/2: h2 dan h2c

HTTP/2 adalah cara browser modern berbicara dengan server:
banyak panjaluk (stream) berjalan bersamaan di satu sambungan,
sirah dipadatkan (HPACK), dan aliran data diatur (flow
control). Jowo v0.22.0 melayani:

- **h2**: HTTP/2 di atas TLS, dipilih lewat ALPN saat jabat
  tangan (browser menawarkan `h2` dan `http/1.1`; server
  memilih `h2` lebih dulu).
- **h2c**: HTTP/2 polos tanpa TLS, *prior-knowledge* — klien
  langsung berbicara HTTP/2 sejak bita pertama, seperti
  `curl --http2-prior-knowledge`. Tidak ada upgrade h2c dari
  HTTP/1.1.
- HTTP/1.1 tetap dilayani di port yang sama; server mengenali
  protokol dari bita awal sambungan.

```jowo
nganggo web

iki a = web.http_atur_http2(bener)   # h2 lewat ALPN TLS
iki b = web.http_atur_http2c(bener)  # h2c polos prior-knowledge
```

Keduanya bawaan hidup; matikan dengan `salah` bila tidak
diinginkan (misalnya h2c di port publik — h2c cocoknya di
belakang proxy atau jaringan tepercaya, karena tanpa TLS).

Di dalam pangolah, protokol panjaluk bisa dibaca:

```jowo
fungsi info(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{\"protokol\":\"" + web.http_protokol(p) + "\"}")
```

`http_protokol(p)` membalikkan `"http/1.1"`, `"h2"`, atau
`"h2c"`. Pangolah yang sama melayani ketiganya; tidak perlu
kode terpisah. Keterbatasannya: pangolah dipanggil berurutan
per worker sesudah sirah+isi stream lengkap (multiplexing
frame/stream-nya nyata, pangolah sinkronnya yang berurutan —
pangolah lambat menahan stream lain di worker itu, worker
lain tetap jalan), tidak ada server push, dan tidak ada
Extended CONNECT (WebSocket tetap lewat HTTP/1.1).

## 2. TLS: banyak inang (SNI), ALPN, rotasi sertifikat

Satu server HTTPS bisa melayani banyak domain dengan
sertifikat masing-masing. Klien menyebut domain yang dituju
di awal jabat tangan (SNI); server memilih sertifikatnya:

```jowo
nganggo layanan

cocogake layanan.https_tambah_inang("contoh.id", "contoh.id.pem", "contoh.id-kunci.pem"):
    Kasil(n):
        nulis "inang kadhaptar"
    Kliru(galat):
        nulis_galat("galat: " + galat)
iki _wild = layanan.https_tambah_inang("*.contoh.id", "wild.pem", "wild-kunci.pem")
iki _bawaan = layanan.https_atur_bawaan("bawaan.pem", "bawaan-kunci.pem")
layanan.layani_https_alamat("0.0.0.0", 443, "", "", nangani)
```

- `https_tambah_inang(inang, sertifikat, kunci)` mendaftarkan
  satu inang; `*.domain` adalah wildcard satu tingkat.
- `https_atur_bawaan(...)` sertifikat untuk SNI yang tidak
  dikenal. Tanpa bawaan, SNI tak dikenal membuat jabat tangan
  gagal — itu disengaja, bukan bug.
- `layani_https_alamat` dengan sertifikat/kunci kosong
  melayani registry di atas. Dengan jalur terisi, perilaku
  lama satu sertifikat tetap seperti dulu.
- ALPN: `h2` dipilih sebelum `http/1.1`; ALPN lain yang hanya
  ditawarkan klien ditolak dengan alert.
- **Rotasi**: berkas sertifikat/kunci yang berubah (mtime)
  dimuat ulang sendiri oleh tiap worker, jadi memperbarui
  sertifikat tidak perlu restart. Sertifikat baru yang rusak
  tidak mengganti yang lama. `https_muat_maneh()` memaksa
  muat ulang sekarang.
- Jabat tangan TLS tidak lagi memblokir worker secara sinkron
  seperti v0.21.0; ia fase nonblocking sendiri di putaran
  epoll.

Windows (Schannel): SNI banyak inang, ALPN, dan h2 lewat TLS
**tidak diklaim** — `https_tambah_inang` dan `https_muat_maneh`
gagal jelas, `https_atur_bawaan` boleh untuk satu sertifikat
HTTP/1.1, dan h2c polos boleh jalan.

## 3. ACME: sertifikat otomatis

ACME adalah protokol Let's Encrypt untuk mengambil dan
memperbarui sertifikat tanpa campur tangan manusia. Jowo
memakai akun EC P-256 (tanda tangan ES256) dan sertifikat
server EC P-256, dengan dua cara membuktikan domain milikmu:

- **`http-01`**: CA mengambil berkas tantangan lewat HTTP
  port 80 di domainmu.
- **`tls-alpn-01`**: CA menyambung TLS port 443 dengan ALPN
  khusus `acme-tls/1` dan memeriksa sertifikat tantangan.

Prasyarat yang tidak bisa ditawar:

1. DNS domain menunjuk ke mesin ini (A dan/atau AAAA).
2. Port 80 (http-01) atau 443 (tls-alpn-01) terbuka dari
   internet sampai proses Jowo. Di belakang NAT/proxy yang
   tidak meneruskan port itu, tantangan akan gagal.
3. Jam mesin benar (sertifikat dan tanda tangan peka waktu).

```jowo
nganggo layanan

iki a = layanan.acme_atur_kontak("admin@contoh.id")
iki b = layanan.acme_atur_wadhah(".jowo-acme")
iki c = layanan.acme_atur_tantangan("http-01")
layanan.layani_https_otomatis("0.0.0.0", 443, ["contoh.id"], nangani)
```

`layani_https_otomatis(alamat, port, domain, nangani)`
mengambil/mempertahankan sertifikat dulu, lalu melayani HTTPS
dan memeriksa pembaruan di latar. Kegagalan awal tanpa
sertifikat lama berhenti jelas — tidak pernah turun diam-diam
menjadi HTTP polos. Kegagalan pembaruan tidak menjatuhkan
sertifikat lama yang masih berlaku.

Yang perlu diketahui:

- **Coba staging dulu.** Let's Encrypt produksi punya batas
  laju yang ketat; kesalahan konfigurasi bisa mengunci
  domainmu berhari-hari. Arahkan ke staging saat mencoba:
  `layanan.acme_atur_direktori("https://acme-staging-v02.api.letsencrypt.org/directory")`
  (sertifikat staging tidak dipercaya browser, itu normal).
  Direktori bawaan adalah Let's Encrypt produksi; CA uji
  lain (misalnya Pebble) juga bisa lewat fungsi yang sama.
- **Wadhah** (`acme_atur_wadhah`, bawaan `.jowo-acme`)
  menyimpan kunci akun, kunci server, dan sertifikat,
  ditulis atomik dengan izin `0600`. Cadangkan wadhah ini
  seperti rahasia; jangan masukkan ke git/image.
- `acme_entekake(domain)` selalu meminta sertifikat baru dan
  membalikkan jalur berkas sertifikatnya;
  `acme_priksa_anyari(domain)` membalikkan `1` bila sertifikat
  baru dibuat, `0` bila yang lama masih lama berlakunya atau
  proses lain sedang memperbarui (pembaruan satu pemilik,
  jadi banyak instans tidak berebut).
- Pangolah `layani_https_otomatis` adalah **satu pangolah**,
  bukan tabel rute `rute_*`. Contoh lanjutan menunjukkan pola
  memilih dalan manual di pangolah itu dan memakai ulang
  pangolah rute yang sama; berkas statis dan preflight CORS
  tabel rute tidak ikut mode ini.
- Windows: ACME gagal jelas di rilis ini. Pakai proxy
  (Caddy/Nginx) atau sertifikat manual di sana.
- Bukti ACME v0.22.0 baru melawan CA uji lokal di VM;
  Let's Encrypt sungguhan dari internet publik **belum
  terbukti** (lihat bab 12).

## 4. Penyimpanan bersama: SQLite WAL vs PostgreSQL

Worker adalah proses terpisah dan instans bisa banyak mesin,
jadi sesi dan kawan-kawannya tidak boleh tinggal di memori
satu proses. Sejak v0.22.0 semuanya bisa bersama:

```jowo
nganggo layanan

# Satu mesin: SQLite mode WAL.
cocogake layanan.bersama_sqlite("bersama.db"):
    Kasil(n):
        nulis "panyimpen bersama siyap"
    Kliru(galat):
        nulis_galat("galat: " + galat)
        metu(1)
```

```jowo
# Banyak mesin: PostgreSQL lewat pool yang sudah dibuka.
cocogake layanan.pg_bukak_pool(8, 5000):
    Kasil(pool):
        iki _bersama = layanan.bersama_postgres(pool)
    Kliru(galat):
        nulis_galat("galat: " + galat)
```

Pilih yang mana:

| | SQLite WAL | PostgreSQL |
|---|---|---|
| Mesin | satu mesin, banyak worker/instans | banyak mesin |
| Berkas | satu berkas + `-wal`/`-shm` | server basis data |
| Penulis | satu penulis pada satu waktu, `busy_timeout` 5 detik | banyak penulis, klaim kerja `FOR UPDATE SKIP LOCKED` |
| Cocok | server kecil-menengah satu mesin, HP/VM | load balancer beda mesin |

Jangan menaruh berkas SQLite di NFS. Tabel yang dibuat
(otomatis, nama tetap): `jowo_sesi`, `jowo_csrf`,
`jowo_cache`, `jowo_kerja`, `jowo_wates`,
`jowo_tandha_sapisan`, `jowo_mfa`. Token sesi/CSRF/reset
tidak pernah disimpan apa adanya, hanya cithakan SHA-256-nya.

Koneksi dibuka malas per worker dengan penjaga pid, jadi
mengatur bersama sebelum worker bercabang itu aman. Untuk
PostgreSQL, pool harus cukup besar untuk tiap worker ditambah
kebutuhan aplikasi sendiri. Sesi berkas lama
(`atur_berkas_sesi`) tetap satu proses: worker > 1 dengan
berkas sesi ditolak jelas, bukan diam-diam tidak bersama.
Tanpa penyimpanan bersama, cache/antrean/wates/lockout/
tandha/MFA jatuh ke memori satu proses (tetap jalan untuk
satu worker, tidak bersama, hilang saat proses mati).
`tutup_panyimpen(db)` menutup pegangan SQLite aplikasi.

### Sesi

Sesi bersama berlaku idle 30 menit, absolut 12 jam, paling
banyak 10 sesi per pengguna. API lama (`gawe_sesi`,
`sesi_sapa`, `metu_sesi`, `kirim_karo_sesi`) tetap; yang baru:

- `gawe_sesi_saka(p, sapa)` — sesi baru merotasi sesi lama di
  panjaluk ini (pakai saat login, anti session fixation).
- `cabut_sesi_sapa(sapa)` — cabut semua sesi pengguna
  (misalnya sesudah ganti sandi).
- `cabut_sesi_liyane(p)` — cabut sesi lain, yang ini tetap.

### Cache

```jowo
iki _simpen = layanan.simpen_cache("kunci", "nilai", 60)  # umur detik
cocogake layanan.jupuk_cache("kunci"):
    Ana(nilai):
        nulis nilai
    OraAna:
        nulis "kosong utawa wis entek"
iki _busak = layanan.busak_cache("kunci")
```

Cache ini untuk nilai tulisan kecil bersama; bukan pengganti
basis data dan tidak ada janji ukuran tak terbatas.

### Antrean kerja

```jowo
cocogake layanan.antre_kerja("email", "isi pesen", 0):  # tundha detik
    Kasil(id):
        nulis "kerja " + dadi_tulisan(id) + " kaantre"
    Kliru(galat):
        nulis_galat(galat)

cocogake layanan.jupuk_kerja("email", 30):  # sewa 30 detik
    Kasil(baris):
        # baris[0] = [id, isi, cacah nyoba]
        iki id = tulisan_dadi_utuh(baris[0][0])
        iki _rampung = layanan.rampung_kerja(id)
        # gagal: layanan.gagal_kerja(id, "sebab", tundha_detik)
    Kliru(galat):
        nulis_galat(galat)
```

Kerja yang diambil disewa selama `sewa_detik`; pengambil yang
mati membuat kerja kembali tersedia sesudah sewa habis.
`gagal_kerja` mengembalikan kerja ke antrean dengan tundha;
sesudah 5 kali gagal kerja menjadi mati dan tidak diambil
lagi. Pengambilnya boleh proses terpisah yang membuka basis
data bersama yang sama.

## 5. Keamanan login dan panjaluk

### Rate limit dan lockout

`wates_oleh(kunci, maks, jendela_detik)` adalah rate limit
jendela tetap bersama: `bener` bila masih boleh, `salah`
bila jatah jendela ini habis.

```jowo
yen ora layanan.wates_oleh("mlebu:" + ip, 20, 60):
    web.rute_galat_json(klien, 429, "kakehan nyoba")
    mbalekake
```

Lockout login khusus: 5 kali gagal dalam 15 menit mengunci
pasangan pengguna+IP selama 15 menit.

```jowo
# Periksa SEBELUM sandi_cocog: Argon2 itu mahal, dan sandi
# yang benar pun harus ditolak selama terkunci.
yen layanan.mlebu_dikunci(sapa, ip) > 0:
    web.rute_galat_json(klien, 429, "akun lagi dikunci")
    mbalekake
yen ora layanan.sandi_cocog(sandi, cithakan):
    iki _gagal = layanan.catet_gagal_mlebu(sapa, ip)
    web.rute_galat_json(klien, 401, "jeneng utawa sandi kliru")
    mbalekake
iki _resik = layanan.resiki_gagal_mlebu(sapa, ip)
```

`mlebu_dikunci` membalikkan sisa detik kunci (0 = tidak
terkunci), `catet_gagal_mlebu` mencatat satu kegagalan,
`resiki_gagal_mlebu` membersihkan catatan sesudah sukses.
Pesan galat login jangan membedakan "pengguna tidak ada" dan
"sandi salah".

### TOTP (kode 6 angka aplikasi autentikator)

```jowo
cocogake layanan.totp_rahasia_anyar():
    Kasil(rahasia):
        nulis layanan.totp_url("budi", rahasia, "Situsku")
    Kliru(galat):
        nulis_galat(galat)
```

`totp_url(sapa, rahasia, penerbit)` menghasilkan alamat
`otpauth://` untuk didaftarkan ke aplikasi autentikator.
Rahasia ditunjukkan sekali saat pendaftaran dan disimpan
per pengguna (terenkripsi di aplikasi sungguhan, jangan
dicetak ke log). Pemeriksaan saat login:

- `totp_kode_bener(rahasia, kode)` — kode cocok untuk langkah
  waktu sekarang (RFC 6238).
- `totp_priksa_sapisan(sapa, rahasia, kode)` — sama, tetapi
  kode yang sama tidak bisa dipakai ulang (langkah terakhir
  dicatat di `jowo_mfa`). Pakai yang ini untuk login.

### Reset sandi

```jowo
cocogake layanan.gawe_tandha_setel_sandi("budi", 3600):
    Kasil(tandha):
        # Kirim tandha ini lewat email pengguna, JANGAN
        # ditampilkan di halaman web.
        nulis "tandha wis digawe"
    Kliru(galat):
        nulis_galat(galat)

cocogake layanan.tebus_tandha_setel_sandi(tandha_saka_url):
    Ana(sapa):
        # Ganti sandi sapa, lalu cabut_sesi_sapa(sapa).
        nulis sapa
    OraAna:
        nulis "tandha ora sah utawa wis dienggo"
```

Tanda reset hanya bisa ditebus sekali, umurnya dibatasi
`umur_detik`, dan yang disimpan hanya cithakannya.

### CSRF

Tanda CSRF terikat sesi: `tandha_csrf(p)` membuat tanda untuk
sesi di panjaluk ini (kosong bila belum ada sesi, jadi
formulir login belum bisa memakainya — kuki sesi
`SameSite=Lax` plus lockout/rate limit yang menjaga login).
Sesudah login, setiap perubahan keadaan (POST/PUT/DELETE)
wajib diperiksa:

```jowo
yen ora layanan.csrf_bener(p):
    web.rute_galat_json(klien, 403, "tandha CSRF ora cocog")
    mbalekake
```

Tanda dikirim sebagai isian tersembunyi `tandha_csrf`,
sirah `X-Tandha-CSRF`, atau bagian multipart bernama sama.
Paling banyak 8 tanda hidup per sesi; yang disimpan hanya
cithakan SHA-256-nya. Jangan mengubah keadaan lewat GET.

### CORS, CSP, HSTS, sirah sendiri

```jowo
iki a = web.rute_atur_cors(["https://contoh.id"], "GET, POST", "Content-Type, X-Tandha-Csrf", 600, bener)
iki b = web.rute_atur_csp("default-src 'self'; script-src 'nonce-{nonce}'")
iki c = web.rute_atur_hsts(31536000)
```

- **CORS**: daftar asal yang persis (skema + inang, tanpa
  dalan), cara, sirah, umur preflight detik, dan apakah
  kredensial (kuki) diizinkan. Preflight `OPTIONS` dijawab
  server sendiri. Asal yang bentuknya salah ditolak
  (`salah`), bukan diam-diam diizinkan.
- **CSP**: kebijakanmu sendiri; `{nonce}` diganti nonce acak
  per panjaluk, dibaca dengan `web.rute_nonce_csp(p)` untuk
  ditulis ke `<script nonce="...">`. Tanpa pengaturan ini,
  CSP bawaan situs tetap berlaku.
- **HSTS**: `Strict-Transport-Security` sekian detik, hanya
  dikirim lewat HTTPS. Nyalakan hanya bila HTTPS-nya memang
  permanen; browser mengingatnya selama umur itu.
- `web.rute_sirah(klien, jeneng, nilai)` menambah sirah
  wangsulan sendiri dari pangolah.

### Batas panjaluk dan unggahan

```jowo
iki siyap = web.http_atur_wates_panjaluk(1048576, 16384)
```

Batas isi dan sirah panjaluk (bita) yang diterima; di luar
rentang sah ditolak. Untuk unggahan multipart, periksa jenis
sebelum menyimpan:

```jowo
iki jinis = layanan.jinis_bageyan(p, 0)
yen layanan.bageyan_cocog_jinis(p, 0, ["png", "jpg", "txt"]):
    # simpen_bageyan seperti biasa
```

`jinis_bageyan` membaca jenis isi bagian; `bageyan_cocog_jinis`
memastikan jenis dan ekstensi nama berkas cocok dengan daftar
yang diizinkan. Tetap perlakukan berkas unggahan sebagai
tidak tepercaya: simpan di luar folder statis, nama acak,
jangan dieksekusi.

### Rahasia

Rahasia tidak ditulis di kode dan tidak di berkas
konfigurasi:

```jowo
nganggo sistem

cocogake sistem.rahasia_saka_sakubeng("SANDI_BASIS_DATA"):
    Kasil(nilai):
        # Pakai, jangan dicetak.
        nulis "rahasia kasedhiya"
    Kliru(galat):
        nulis_galat("galat: " + galat)
        metu(1)
cocogake sistem.rahasia_saka_berkas("/run/secrets/sandi"):
    Kasil(nilai2):
        nulis "rahasia berkas kasedhiya"
    Kliru(galat2):
        nulis_galat("galat: " + galat2)
        metu(1)
```

`rahasia_saka_berkas` hanya menerima berkas izin `0600`.
Nilai rahasia tidak pernah muncul di pesan galat atau log.

## 6. WebSocket event-driven

API lama sinkron (`tampani_websocket`, `waca_pesen`,
`kirim_pesen`) tetap ada. Yang baru: callback bernama, jadi
satu worker melayani banyak sambungan WebSocket tanpa
pangolah yang memblokir menunggu pesan.

```jowo
fungsi nalika_pesen(klien: sambungan, pesen: tulisan):
    iki _kirim = layanan.kirim_pesen(klien, "echo: " + pesen)

fungsi nalika_tutup(klien: sambungan, kode: tulisan):
    nulis_galat("websocket tutup: " + kode)

fungsi ws(klien: sambungan, p: panjaluk):
    yen ora layanan.websocket_miwiti(klien, p, nalika_pesen, nalika_tutup):
        web.rute_galat_json(klien, 400, "dudu panjaluk websocket")
```

- Callback pesan menerima isi teks; pesan biner datang
  sebagai `"bita:<base64url>"`. Callback tutup menerima kode
  tutup sebagai tulisan.
- `kirim_pesen` ke sambungan event diantre (antrean penuh =
  `salah`), tidak memblokir pangolah.
- `websocket_atur_jantung(ping_detik, wates_pong_detik)`:
  server mengirim ping berkala; pong yang tidak datang
  melewati batas menutup sambungan (heartbeat).
- `websocket_atur_wates(meneng_detik, maks_pesen)`: sambungan
  meneng terlalu lama ditutup, pesan lebih besar dari batas
  ditolak.
- Periksa sesi/izin **sebelum** `websocket_miwiti`; Origin
  browser diperiksa runtime seperti sebelumnya.
- Broadcast antarworker/antarinstans **tidak dijanjikan**:
  sambungan milik worker yang menerimanya. Bila aplikasi
  mengandalkan broadcast satu instans, pakai sticky session
  di load balancer (contoh di `deploy/`) atau antrean
  bersama sebagai perantara.

## 7. Berkas statis: ETag, Range, pra-kompresi

Berkas statis `rute_ajeg` sekarang berperilaku seperti server
statis modern:

- **ETag lemah** dari ukuran + mtime nanodetik + inode, plus
  `Last-Modified`. Panjaluk berikutnya dengan
  `If-None-Match`/`If-Modified-Since` yang cocok dibalas
  **304** tanpa awak — hemat bita dan waktu.
- **Range satu rentang**: `Range: bytes=0-99` dibalas **206**
  dengan potongan itu saja (berguna untuk unduhan lanjut dan
  media). `If-Range` dihormati. Banyak rentang sekaligus
  tidak dijanjikan.
- **Pra-kompresi**: bila di samping `contoh.txt` ada
  `contoh.txt.gz` atau `contoh.txt.br` dan klien menerima
  `Accept-Encoding` yang cocok, berkas pra-kompresi itulah
  yang dikirim (sendfile di Linux polos). Kompresi dibuat
  sekali saat build/deploy, bukan per panjaluk; kompresi
  dinamis per panjaluk tidak ada.
- HEAD benar, batas 64 MiB dan anti-traversal tetap.

Umur cache statis diatur per awalan:

```jowo
iki a = web.rute_ajeg("/ajeg", "ajeg")
iki b = web.rute_ajeg_atur("/ajeg", 86400, salah)
```

`ajeg_atur(awalan, maks_umur_detik, ora_owah)`: `ora_owah`
(`immutable`) hanya untuk berkas yang namanya berubah setiap
isinya berubah (misalnya memuat cithakan), karena browser
tidak akan memeriksa ulang selama umurnya.

## 8. PostgreSQL lanjutan

Pool lama (`pg_bukak_pool`, `pg_takon`, `pg_lakokake`,
transaksi, migrasi) tetap. Yang baru di v0.22.0:

```jowo
iki a = layanan.pg_atur_pool(pool, 5000, 3000, 3600)
```

`pg_atur_pool(pool, wates_prentah_ms, wates_sambung_ms,
umur_maks_detik)`: batas waktu perintah, batas menyambung,
dan umur maksimum sambungan pool sebelum diganti.

- `pg_kode_galat_pungkasan(sambungan)` — SQLSTATE galat
  terakhir sebagai tulisan (misalnya `"23505"` unik bentrok),
  supaya aplikasi bisa membedakan sebab tanpa mengurai pesan.
- **Prepared statement** per sambungan:
  `pg_siapake(sambungan, jeneng, prentah)`, lalu
  `pg_takon_siyap`/`pg_lakokake_siyap(sambungan, jeneng,
  isian)`. Prepared melekat pada sambungan pool itu; siapkan
  lagi bila sambungan berganti.
- **Migrasi**: `pg_migrasi_atur(wates_kunci_ms,
  tanpa_rerembugan)` mengatur batas menunggu kunci migrasi
  dan migrasi tanpa transaksi (untuk perintah yang memang
  tidak boleh di dalam transaksi, misalnya
  `CREATE INDEX CONCURRENTLY`).
- **Query nonblocking** dengan handle polling:
  `pg_takon_miwiti(sambungan, prentah, isian)` membalikkan
  tanda, `pg_takon_siyap_asil(tandha, wates_ms)` menunggu
  hasilnya sampai batas. Ini polling handle, bukan callback
  epoll — jangan dijanjikan lebih dari itu.
- **Retry hanya yang idempoten**:
  `pg_rerembugan_idempoten(sambungan, nyoba_maks, gawean)`
  mengulang transaksi yang dinyatakan idempoten oleh
  aplikasi. Query biasa tidak diulang diam-diam, karena
  pengulangan buta bisa menggandakan efek.

Alamat PostgreSQL tetap hanya dari `JOWO_DATABASE_URL` atau
`DATABASE_URL` di lingkungan, tidak dari kode/konfigurasi.

## 9. Operasi

### Konfigurasi berkas

```jowo
nganggo sistem

cocogake sistem.konfigurasi_waca("konfig.txt"):
    Kasil(baris):
        # baris isinya "kunci=nilai" yang sudah tervalidasi
        kanggo i ing 0 nganti dawa(baris) - 1:
            nulis baris[i]
    Kliru(galat):
        nulis_galat("galat: " + galat)
```

Formatnya `kunci=nilai` per baris, komentar diawali `#`.
Nilai tidak pernah muncul di pesan galat. Konfigurasi untuk
pengaturan biasa (alamat, port, jalur); rahasia lewat bab 5,
bukan di sini. Contoh lanjutan membaca `konfig.txt` opsional
dengan pola ini.

### Health vs readiness

Dua pertanyaan berbeda:

- **Health/liveness** (`rute_dalan_kahanan("/sehat")`):
  proses ini hidup? Load balancer memakainya untuk membuang
  instans mati.
- **Readiness** (`rute_dalan_siyap`): dependensi siap
  melayani? Instans yang basis data bersamanya mati harus
  keluar dari rotasi walau prosesnya hidup.

```jowo
fungsi priksa_siyap() -> bolean:
    cocogake layanan.jupuk_cache("siyap"):
        Ana(nilai):
            mbalekake nilai == "siyap"
        OraAna:
            mbalekake salah

iki a = web.rute_dalan_kahanan("/sehat")
iki b = web.rute_dalan_siyap("/siyap", priksa_siyap)
```

Pemeriksaan readiness harus murah dan jujur: periksa
dependensi yang benar-benar dibutuhkan panjaluk, jangan
membuatnya sendiri menjadi beban.

### Prometheus

```jowo
iki a = web.rute_dalan_metrik_prometheus("/metrik")
# atau ambil tulisannya sendiri:
iki teks = web.http_metrik_prometheus()
```

Metriknya antara lain `jowo_http_panjaluk_total`,
`jowo_http_wangsulan_total{kode="..."}`
`jowo_http_sambungan_aktif`, `jowo_http_ditolak_total`
(tertolak wates), dan ringkasan lama menangani. Angka ini
per worker/proses yang melayani panjaluk metrik; Prometheus
mengikis tiap instans dan menjumlahkan di sisi pemantau.
Jangan membuka `/metrik` ke publik tanpa pembatas —
contoh `deploy/` membatasinya ke lokal.

### Log berkas rotasi

```jowo
iki a = web.http_atur_cathetan_berkas("server.log", 10485760, 5)
```

Log panjaluk ditulis ke berkas, dirotasi menurut ukuran
(`maks_bita`), menyimpan `simpen` berkas lama. Tanpa ini log
ke stderr seperti sebelumnya (di systemd masuk journal).
Isi log tetap tidak memuat kuki, sirah, isi, atau pitakon;
rahasia di dalan URL sendiri tetap terlihat, jadi jangan
menaruh tanda di dalan.

### Proxy tepercaya dan load balancer

Di belakang Nginx/Caddy/HAProxy, alamat klien yang terlihat
server adalah alamat proxy, dan skema aslinya ada di sirah
`X-Forwarded-For`/`X-Forwarded-Proto`. Sirah itu hanya boleh
dipercaya dari proxy yang memang milikmu:

```jowo
iki a = web.http_atur_proxy_tepercaya(["127.0.0.1/32"])
```

Sesudah itu `http_alamat_klien(p)` dan `http_skema(p)`
membaca sirah terusan hanya bila sambungan datang dari CIDR
tepercaya; dari klien langsung sirah itu diabaikan. CIDR
rusak ditolak. `X-Request-Id` masuk divalidasi sebelum
dipakai/diteruskan. Jangan membuka port Jowo langsung ke
internet bila proxy adalah pintu publiknya — kalau tidak,
klien bisa memalsukan sirah terusan lewat jalur langsung
yang kebetulan masuk CIDR tepercaya.

Pola banyak instans ada di `deploy/`: systemd satu mesin,
Docker, Nginx, Caddy, HAProxy. Ingat pembagiannya: sesi/
cache/antrean bersama PostgreSQL untuk beda mesin, SQLite
WAL satu mesin, WebSocket sticky bila perlu broadcast satu
instans, health check ke `/sehat` atau `/siyap`.

## 10. Windows: keterbatasan

- Worker tetap 1 (WSAPoll, bukan IOCP); epoll/sendfile Linux
  saja.
- TLS Schannel: satu sertifikat HTTP/1.1 lewat
  `https_atur_bawaan`; SNI banyak inang, ALPN/h2 TLS, rotasi,
  dan ACME tidak diklaim dan gagal jelas, bukan diam-diam
  turun kelas. h2c polos boleh.
- Argon2id dan PostgreSQL Windows ditolak jelas seperti
  sebelumnya, jadi login sandi contoh dan
  `bersama_postgres` adalah Linux di rilis ini; SQLite
  bersama lewat `sqlite3.dll` di samping binari.
- Bukti Windows v0.22.0 baru Wine; PC Windows
  sungguhan belum terbukti untuk versi ini.

## 11. Cermin Rust: batas

Backend asli Linux adalah jalur utama v0.22.0. Cermin Rust
(mode Rust lama ≤v0.33.0, riwayat) diselaraskan sejauh perlu saat itu
untuk API yang sama, tetapi perbedaan dinyatakan apa adanya
di catatan rilis; jangan menganggap paritas mutlak,
terutama perilaku jaringan tingkat rendah. Kompiler utama
`jowo` tetap dibangun Jowo dengan bootstrap terbukti di VM
Linux x86_64; bootstrap HP/Windows belum terbukti.

## 12. Bukti dan yang belum terbukti

Suite v0.22.0 di VM Linux x86_64: server publik lanjutan
59/59, TLS/ACME 38/38 (melawan CA uji lokal), penyimpanan
bersama 56/56, fondasi v0.21.0 29/29 tetap hijau. Contoh
`contoh-server-publik-lanjutan/` dikompile backend asli dan
dibuktikan curl HTTP/1.1 + h2c, login TOTP, antrean,
WebSocket echo, ETag 304/Range/pra-kompresi, CORS preflight,
readiness, dan metrik Prometheus di loopback VM.

Belum terbukti, jangan diklaim: HP Ubuntu/Debian ARM64,
PC Windows, internet publik sungguhan, dan
Let's Encrypt produksi (ACME baru melawan CA uji lokal).
Mode scripting web belum dimulai; antreannya sesudah
tahap server publik. Soak berhari-hari dan audit keamanan
independen juga belum ada — fondasi dan lanjutan ini siap
diuji sebagai server sungguhan kecil-menengah dengan
pengaturan bab ini, bukan jaminan aman dibuka begitu saja.
