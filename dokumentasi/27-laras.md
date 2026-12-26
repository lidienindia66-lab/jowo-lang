# Laras — framework aplikasi web Jowo

> Catatan versi: dokumen ini mengikuti Jowo v0.43.0, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


Laras adalah framework untuk membuat aplikasi web besar dengan
Jowo: satu binari persisten yang menjadi server, perintah
migrasi/seed, worker antrean, penjadwal, dan worker alur.
Isinya antara lain rute web/API, pangolah dengan konteks,
ikatan model, validasi, model berelasi dengan eager loading,
migrasi ikut binari, antrean job, workflow tahan restart,
surat, siaran WebSocket, props halaman, dan deploy satu
binari. Laras ditulis dalam Jowo di atas fondasi `web`,
`layanan`, `data`, `sistem`, dan `skrip` yang sudah ada.

Penjelasan di bab ini bahasa Indonesia untuk pemula,
dijelaskan satu per satu. Kode dan keluarannya bahasa Jawa. Contoh lengkap yang
bisa langsung dijalankan ada di `contoh-laras/`.

## 1. Struktur aplikasi

```text
aplikasiku/
  inti.jowo            titik masuk: konfig, pangolah, rakit, mlaku
  laras.konfig         konfigurasi kunci=nilai (tanpa rahasia)
  rute/web.jowo        rute halaman
  rute/api.jowo        rute API
  pangolah/            logika pangolah
  model/model.jowo     definisi model + relasi
  migrasi/migrasi.jowo daftar migrasi + seeder
  cithakan/            template .cithakan
  cithakan_kompile.jowo  hasil generate template terkompile
                       (v0.29.0, jangan diedit; lihat bab 18)
  ajeg/                berkas statis (CSS/JS/gambar)
  simpen/              unggahan + berkas aplikasi (dibuat Laras)
```

Satu binari untuk semuanya:

```bash
jowo inti.jowo -o aplikasiku
./aplikasiku migrasi
./aplikasiku seed
./aplikasiku            # server
./aplikasiku kerja      # worker antrean, terminal/proses lain
```

Folder `cithakan/` dan `ajeg/` dibaca dari folder kerja saat
server berjalan; salin keduanya ke samping binari di server.
Sejak v0.29.0 `inti.jowo` scaffold dan contoh juga mengimpor
`cithakan_kompile.jowo` dan memanggil `cithakan_kompile.ndhaftarake()`
sesudah `laras.wiwit(konfig)`; berkas itu hasil generate
`jowo laras bangun`/`mlaku`/`priksa`, bukan berkas yang kamu
tulis sendiri (bab 18).

## 2. Konfigurasi

```jowo
nganggo laras
nganggo web

iki konfig = laras.konfig_saka_berkas("laras.konfig")
laras.wiwit(konfig)
# ... daftar model/migrasi/rute/job di sini ...
iki kode_prentah = laras.prentah(konfig)
yen kode_prentah >= 0:
    metu(kode_prentah)
laras.mlaku(konfig)
```

- `laras.konfig_gawan()` membuat konfig bawaan.
- `laras.konfig_saka_berkas(dalan)` membaca berkas `kunci=nilai`.
  Berkas tidak ada berarti bawaan; berkas rusak berhenti jelas.
- `laras.wiwit(konfig)` menyiapkan panyimpen bersama
  (sesi/CSRF/cache/antrean), tabel inti Laras, dan rute internal.
  Panggil sekali sebelum mendaftarkan apa pun.
- `laras.mlaku(konfig)` menjalankan server (worker, HTTP/2 dan
  h2c, berkas ajeg dengan ETag, CORS/CSP/HSTS bila diatur,
  HTTPS sertifikat/kunci atau ACME bila diatur).
- `laras.prentah(konfig)` memeriksa argumen program. Hasil `-1`
  berarti bukan perintah, lanjutkan server. Argumen tidak dikenal
  ditolak dengan kode keluar 2, tidak diam-diam memulai server.

Isi `Konfig` yang penting: `jeneng`, `alamat` (bawaan
`127.0.0.1`), `port` (bawaan `8767`), `worker` (0 = bawaan
fondasi), `sambungan_akeh`, `db`, `db_jinis` (`sqlite` atau
`postgres`), `bersama_db`, `wadhah_cithakan`, `wadhah_ajeg`,
`wadhah_simpen`, `mode` (`produksi` atau `pangembangan`),
`cors_asal`, `csp`, `hsts_detik`, `sertifikat`, `kunci_tls`,
`domain`, `email_acme`, `unggahan_wates_bita`,
`metrik_kebijakan`, `surat_cara`, `surat_url`, `surat_saka`,
`versi_aset`, `cacah_takon`, `auth_urip`, dan empat pangolah
pengirim (dispatcher) di bawah.

Rahasia tidak ditulis di berkas konfig. Yang dibaca dari
lingkungan (sakubeng): `LARAS_ALAMAT`, `LARAS_PORT`,
`LARAS_WORKER`, `LARAS_DB`, `LARAS_DB_JINIS`, `LARAS_MODE`,
`LARAS_CACAH_TAKON=1`, `LARAS_KAHANAN` (letak berkas kahanan),
`LARAS_CITHAKAN_DINAMIS=1` (saklar darurat template dinamis,
bab 18),
`LARAS_SURAT_KUNCI`, dan untuk PostgreSQL
`JOWO_DATABASE_URL`/`DATABASE_URL` fondasi.

Empat dispatcher di `Konfig` adalah fungsi aplikasi sendiri,
karena tabel nama→fungsi tidak bisa disimpan Laras:

```jowo
konfig.pangolah_kerja = pangolah_kerja          # (jeneng, isi_json) -> bolean
konfig.pangolah_kedadeyan = pangolah_kedadeyan  # (jeneng, isi_json) -> bolean
konfig.pangolah_seed = pangolah_seed            # (jeneng) -> bolean
konfig.pangolah_alur = pangolah_alur            # (jeneng, langkah, data_json) -> tulisan
```

Perintah binari: `bantuan`, `migrasi`, `migrasi-mundur`,
`migrasi-kahanan`, `seed [jeneng]`, `kerja`, `kerja-sapisan`,
`jadwal`, `jadwal-sapisan`, `alur`, `alur-sapisan`, `rute`,
`kerja-gagal`, `panganggo-gawe jeneng email sandi peran`,
`surat-pungkasan`.

## 3. Rute

Rute didaftarkan dengan makro. Berkas yang mendaftarkan rute wajib
`nganggo web` dan alias Laras harus tepat `laras`:

```jowo
nganggo laras
nganggo web

fungsi omah(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    laras.wangsul_teks(klien, 200, "Sugeng rawuh")

iki a = laras.rute_jupuk!("/", omah)
iki b = laras.rute_kirim!("/karyawan", simpen_karyawan)
iki c = laras.rute_owahi!("/karyawan/:id", owahi_karyawan)
iki d = laras.rute_busak!("/karyawan/:id", busak_karyawan)
iki e = laras.rute_dalan!("GET", "/api/halo", halo)
```

Kenapa makro, bukan fungsi biasa? Callback pangolah tidak bisa
diteruskan lewat parameter ke registrasi rute fondasi; makro
mencatat metadata Laras lalu mendaftarkan pangolah literalnya.
Pangolah juga harus fungsi di berkas yang mendaftarkan rute;
pangolah di berkas lain dibungkus pangolah tipis di berkas rute.

Baris pertama pangolah wajib gerbang Laras:

```jowo
yen ora laras.panjaluk_miwiti(klien, p):
    mbalekake
```

Gerbang menjalankan, berurutan: middleware wates/cathet,
kebijakan otorisasi, pemeriksaan Origin, CSRF (bila ada sesi),
dan ikatan model. Bila gerbang menolak, ia sudah menjawab sendiri
(401/403/404/429 atau alih ke halaman masuk) dan pangolah cukup
kembali.

Grup memberi awalan dan kebijakan bersama:

```jowo
laras.grup_miwiti("/api", "mlebu")
iki a = laras.rute_jupuk!("/karyawan", dhaptar_karyawan)
laras.grup_rampung()
```

Kebijakan otorisasi eksplisit per rute: `sapa_wae` (tamu boleh),
`mlebu` (harus masuk), `peran:admin` (peran tertentu; banyak
peran dipisah koma, `peran:admin,editor`). Atur sesudah rute
didaftarkan, memakai pola utuh termasuk awalan grup:

```jowo
iki _k = laras.rute_kebijakan("DELETE", "/api/karyawan/:id", "peran:admin")
iki _j = laras.rute_jeneng("GET", "/api/karyawan/:id", "karyawan.tampil")
iki _m = laras.rute_model("GET", "/api/karyawan/:id", "karyawan", "id")
iki _t = laras.rute_tengah("GET", "/api/info", "wates:600,60")
```

Middleware (tengah) yang dikenal gerbang: `wates:<maks>,<detik>`
(batas laju per pola+IP), `tanpa_csrf` (hanya untuk API dengan
tandha sendiri), `cathet` (catatan panjaluk ke stderr).
`laras.grup_tengah(jeneng)` menambah middleware untuk grup yang
sedang dibuka.

Ikatan model (route model binding): `laras.rute_model` membuat
gerbang mencari baris model dari parameter; tidak ketemu atau id
bukan angka berarti 404 sebelum pangolah jalan. Di pangolah,
`laras.model_kaiket(p)` mengembalikan barisnya. Catatan jujur:
gerbang dan `model_kaiket` masing-masing satu query, jadi
umumnya dua query. Pengecualian sejak v0.29.0: CRUD sumber
generik (`rute_sumber` di bawah) tidak memakai ikatan gerbang,
jadi tampil/ubah/hapus sumber tidak membayar query ganda itu.

URL dari nama rute:

```jowo
iki param = data.json_objek_kosong()
iki _a = data.json_atur(&owah param, "id", data.json_saka_utuh(7))
iki dalan = laras.dalan_kanggo("karyawan.tampil", param)  # "/api/karyawan/7"
```

`laras.rute_dhaptar()` mengembalikan semua rute sebagai JSON
(perintah `rute` mencetaknya). 404/405/403/413/500 dasar berasal
dari fondasi web.

CRUD sumber generik dan WebSocket generik:

```jowo
iki s = laras.rute_sumber("/api/karyawan", "karyawan", "mlebu")
iki w = laras.rute_ws("/ws/siaran", "mlebu")
```

`rute_sumber` mendaftarkan daftar (dengan `kaca`, `saben` maks
100, `urut`, `arah`, `karo=relasi1,relasi2`), tampil, buat (201),
ubah, dan hapus lunak. Respons daftar
`{data,gunggung,kaca,saben,kaca_pungkasan}`, tampil/buat/ubah
`{data}`, validasi gagal 422 `{galat,isian}`. Perubahan semantik
v0.29.0: PUT ke id yang tidak ada dengan data tidak sah sekarang
menjawab 422 validasi dulu (sebelumnya bisa 404 lebih dulu);
PUT data sah ke id tidak ada tetap 404, dan DELETE id tidak ada
tetap 404 sesudah gerbang otorisasi/CSRF.

## 4. Konteks panjaluk dan respons

Di dalam pangolah: `laras.cara(p)`, `laras.dalan(p)`,
`laras.pitakon(p, jeneng)` (query), `laras.isi_dalan(p, jeneng)`
(parameter pola), `laras.isian(p, jeneng)` (formulir lalu JSON),
`laras.json_isi(p)` (`asil<json,tulisan>`), `laras.sirah(p, jeneng)`,
`laras.titipan(p, jeneng)` (kuki), `laras.sapa(p)`,
`laras.peran(p)`, `laras.csrf(p)`, `laras.tandha_panjaluk(p)`,
`laras.arep_json(p)`, `laras.cathet(p, pesen)`.

Respons: `laras.wangsul_json(klien, kode, json)`,
`laras.wangsul_kaca(klien, kode, isi)`,
`laras.wangsul_teks(klien, kode, isi)`,
`laras.alih(klien, alamat)`, `laras.galat(klien, p, kode, pesen)`,
`laras.galat_json(klien, kode, pesen)`,
`laras.pesen_json(klien, kode, pesen)`.

Untuk halaman HTML yang belum masuk, gerbang mengalihkan ke
`/laras/mlebu?bali=<dalan>`; JSON/API menerima 401 JSON.

## 5. Validasi dan pesan sekali (flash)

```jowo
iki aturan = ["jeneng:wajib|teks|dawa_min:3|dawa_maks:50",
              "email:wajib|teks|email",
              "departemen_id:wajib|utuh",
              "peran:oleh_kosong|ing:admin,editor,biasa"]
cocogake laras.validasi(p, aturan):
    Kasil(data_bersih):
        # JSON bersih bertipe
    Kliru(galat):
        # {isian: {jeneng: [pesan, ...]}}
```

Aturan dikenal: `wajib`, `oleh_kosong`, `teks`, `utuh`,
`pecahan`, `bolean`, `email`, `dawa_min:n`, `dawa_maks:n`,
`paling_sithik:n`, `paling_akeh:n`, `ing:a,b,c`.

`laras.validasi_utawa_galat(klien, p, aturan)` menangani gagalnya
sekalian: JSON/API menerima 422; HTML disimpan sebagai flash lalu
dialihkan 303 kembali ke formulir. Flash memakai cache bersama +
kuki `laras_sapisan`, umur 300 detik, dibaca sekali:
`laras.pesen_sapisan_simpen(klien, p, pesen)`,
`laras.pesen_sapisan_jupuk(p)`, `laras.galat_lawas(p)`,
`laras.isian_lawas(p, jeneng)`. Di cithakan, data otomatis
ditambah `sapa`, `csrf`, `galat_lawas`, `galat_dhaptar`,
`isian_lawas`, `pesen_sapisan`. Beri nilai bawaan `isian_lawas`
untuk isian template, karena mesin cithakan ketat terhadap kunci
yang hilang.

CSRF: cara pengubah keadaan dengan sesi wajib tandha, lewat
isian `tandha_csrf`, sirah `X-Tandha-CSRF`, atau bagian multipart.
POST tamu pada rute `sapa_wae` tidak mempunyai tandha CSRF
fondasi (tandha terikat sesi); itu batas yang harus diketahui.
Rute masuk/daftar/reset Laras sendiri `tanpa_csrf` dengan alasan
yang sama; yang menjaga adalah kuki `SameSite=Lax`, batas laju,
dan lockout.

## 6. Model dan ORM

```jowo
iki a = laras.model_dhaftar("karyawan", "karyawan", [
  "jeneng:teks:wajib",
  "email:teks:wajib:unik:email",
  "departemen_id:utuh:wajib",
  "gaji:pecahan",
  "aktif:bolean",
  "foto:teks"
])
iki b = laras.relasi_dhaftar("karyawan", "departemen", "duweke", "departemen", "departemen_id")
iki c = laras.relasi_dhaftar("departemen", "karyawan", "duwe_akeh", "karyawan", "departemen_id")
```

Jinising kolom: `utuh`, `teks`, `pecahan`, `bolean`. Tanda:
`wajib`, `unik`, `email`. Kolom `id`, `digawe`, `diowahi`,
`dibusak` selalu ada; cap waktu detik epoch **UTC** (satu
`_saiki()` per gawe/owahi/busak untuk semua kolom waktu, tidak
lagi membaca zona waktu lokal); `dibusak=0` berarti belum
dihapus. Relasi: `duweke` (belongs_to, kunci asing di model
sendiri), `duwe_akeh` (has_many), `duwe_siji` (has_one).

CRUD: `laras.model_gawe(model, data)`, `laras.model_golek(model, id)`,
`laras.model_kabeh(model)` (sejak v0.30.0 ada pasangan
bertipe `model_kabeh_bertipe`/`model_golek_bertipe` yang
mengembalikan wangun baris, bab 19), `laras.model_owahi(model, id, data)`,
`laras.model_busak(model, id)` (lunak; sejak v0.29.0 hasilnya
cacah baris yang **benar-benar kena** — `0` berarti baris tidak
ada atau sudah dihapus, bukan lagi selalu `1`), `laras.model_balekake`,
`laras.model_busak_tenanan`. Anti mass-assignment: hanya kolom
definisi boleh diisi; `id`/cap waktu/kolom asing ditolak, jinising
JSON diperiksa. Pembaca nilai: `laras.nilai_utuh(baris, kolom)`,
`nilai_teks`, `nilai_pecahan`, `nilai_bolean`.

Query builder:

```jowo
iki q = laras.takon("karyawan")
iki _a = laras.takon_ngendi(&owah q, "departemen_id", "=", data.json_saka_utuh(1))
iki _b = laras.takon_urut(&owah q, "jeneng", "munggah")
iki _c = laras.takon_wates(&owah q, 20, 0)
iki _d = laras.takon_karo(&owah q, "departemen")
cocogake laras.takon_lakokake(q):
    Kasil(baris_kabeh):
        # dhaptar JSON, saben baris ana "departemen"
    Kliru(galat):
        # pesen galat
```

Wangun `Takon` sejak v0.29.0 juga punya perangan
`isian_typed: dhaptar<json>`, pasangan bertipe dari `isian`
teks untuk ikatan (bind) bertipe layanan; kamu tidak perlu
mengisinya sendiri — `takon_ngendi` mengisi keduanya. `isian`
teks tetap ada untuk jalan definisi JSON lama dan kode yang
membaca `q.isian` sendiri.

Operator `takon_ngendi`: `= != < <= > >= kaya ing` (`kaya` =
LIKE, `ing` = IN dari daftar JSON). Kolom harus dari definisi
atau `id/digawe/diowahi`. Lainnya: `laras.takon_cacah(q)`,
`laras.takon_kapisan(q)`, `laras.takon_kaca(q, kaca, saben)`,
`laras.takon_kalebu_dibusak(&owah q)`.

Eager loading anti-N+1: satu query utama + satu query
`IN (...)` per relasi untuk semua baris; sejak v0.29.0 kunci
`IN (...)` dipotong per 900 kunci, jadi relasi dengan baris
sangat banyak menjadi beberapa query potongan, bukan satu
query raksasa dan bukan N+1.
Buktikan dengan penghitung query (hanya mencatat bila
`konfig.cacah_takon` urip; cocok uji berurutan, bukan metrik
produksi atomik): `laras.cacah_takon()`,
`laras.cacah_takon_resiki()`. Relasi satu baris:
`laras.model_karo(model, id, relasi_dhaptar)`,
`laras.model_relasi(model, baris, jeneng_relasi)`.

Semua nilai selalu parameter terikat (anti injeksi). Identifier
SQL hanya dari definisi model yang divalidasi. SQL langsung ada
bila perlu: `laras.sql_takon(prentah, isian)` dan
`laras.sql_lakokake(prentah, isian)` dengan penanda `?`
(diterjemahkan `$1..$n` untuk PostgreSQL); identifier-nya harus
dari kode aplikasi, bukan masukan pengguna.

Transaksi SQLite: `laras.db_bukak()`, `laras.db_tutup(db)`,
`laras.rerembugan_miwiti/rampung/batal(db)`,
`laras.model_gawe_ing(db, model, data)`,
`laras.takon_lakokake_ing(db, q)` (eager `karo` tidak dijalankan
pada varian ini). Transaksi PostgreSQL: `laras.pg_bukak()`
mengembalikan pegangan sambungan, `laras.pg_tutup(tandha)`,
`laras.rerembugan_pg_miwiti/rampung/batal(tandha)`,
`laras.model_gawe_pg(tandha, model, data)`.

Catatan kecepatan jujur: operasi model biasa membuka koneksi
baru setiap kali (SQLite WAL + `busy_timeout=5000`; PostgreSQL
pool kecil per operasi). Benar dan sederhana, belum tentu cepat;
angka ukur Jowo sendiri ada di laporan rilis.

## 7. Migrasi dan seeder

Migrasi ikut binari, didaftarkan di kode:

```jowo
iki a = laras.migrasi_dhaftar(1, "gawe_departemen",
    laras.migrasi_saka_model("departemen"),
    "DROP TABLE IF EXISTS departemen")
```

`laras.migrasi_saka_model(model)` membuat
`CREATE TABLE IF NOT EXISTS` sesuai dialek. API:
`laras.migrasi_lakokake()`, `laras.migrasi_mundur()` (mundur satu
migrasi terakhir), `laras.migrasi_kahanan()`. Catatan di tabel
`laras_migrasi`, kunci `laras_kunci_migrasi` (kunci basi lebih
dari 120 detik boleh diambil alih). Setiap migrasi dalam
transaksinya sendiri; catatan ditulis sesudahnya, jadi bila
proses mati di antara keduanya, jalankan ulang mengandalkan SQL
idempoten seperti `IF NOT EXISTS`. Migrasi SQLite banyak
pernyataan dipecah berdasarkan `;` secara sederhana: titik koma
di dalam literal teks SQL akan rusak, hindari itu.

Seeder: `laras.seed_dhaftar(jeneng)`, lalu perintah
`seed [jeneng]` memanggil `pangolah_seed` aplikasi (nama kosong
berarti semua). `laras.seed_lakokake(konfig, jeneng)` untuk
memanggil dari kode.

Urutan menjalankan aplikasi Laras dari basis data kosong
selalu sama, dan urutan ini penting:

```bash
jowo laras migrasi   # 1. buat/perbarui tabel
jowo laras seed      # 2. isi data awal, termasuk akun awal
jowo laras mlaku     # 3. baru nyalakan server
```

Admin awal tidak menunggu seed: pada migrasi, seed, atau
`mlaku` pertama dengan basis data kosong, Laras membuat satu
admin otomatis (`admin`, atau `LARAS_ADMIN_JENENG`/
`LARAS_ADMIN_EMAIL` dari lingkungan). Sandi awalnya dari
`LARAS_SEED_SANDI` bila diatur kuat; bila tidak, sandi acak
dibuat dan **ditampilkan sekali di terminal**, lalu wajib
diganti di `/laras/profil` saat login pertama — halaman lain
diarahkan ke profil sampai sandi diganti. Tidak ada sandi
demo bersama yang tertanam untuk produksi.

Seed hanya untuk data awal sekali (akun contoh, isi awal),
bukan untuk tiap pengguna baru: pengguna biasa mendaftar
sendiri di `/laras/dhaftar` (peran `panganggo`, tidak bisa
memilih peran admin) dan langsung masuk basis data tanpa
seed. Ganti nama/email/sandi sendiri di `/laras/profil`
(sandi lama + CSRF; ganti sandi mencabut semua sesi). Admin
mengelola akun, peran, dan reset sandi di `/laras/panganggo`;
sandi reset wajib diganti pemiliknya saat login pertama. Seed yang baik bersifat idempoten: dijalankan
berulang tidak menggandakan data dan **tidak menimpa akun
yang sudah ada**, jadi sandi yang sudah diubah pengguna
tetap berlaku sesudah seed diulang. Kedua contoh di repo ini
mencontohkan pola itu dan mencetak ringkasan seed yang jujur
(berapa akun dibuat, berapa yang sudah ada). Bila server
pengembangan lokal contoh itu dinyalakan sebelum seed,
terminalnya memberi peringatan berbahasa Jawa yang menyebut
urutan di atas; peringatan itu hanya untuk mode
`pangembangan` lokal.

Akun demo lokal tiap contoh berbeda dan hanya ditulis di
README contohnya masing-masing: `contoh-laras` punya satu
akun admin demo, sedangkan `contoh-ruang-jowo` punya sepuluh
akun demo dengan peran berbeda. Jangan memakai akun contoh
yang satu untuk contoh yang lain, dan jangan memakai akun
demo apa pun di server publik: mode produksi kedua contoh
menolak sandi demo dan meminta admin awal dari lingkungan
(`LARAS_ADMIN_JENENG`, `LARAS_ADMIN_EMAIL`,
`LARAS_SEED_SANDI` yang kuat).

## 8. Auth

Tabel `laras_panganggo` dengan cithakan sandi Argon2id fondasi
layanan (kriptografi tidak dirakit sendiri). API:
`laras.auth_dhaftar(jeneng, email, sandi, peran)` (jeneng min 3,
sandi min 8, duplikat ditolak), `laras.auth_mlebu(klien, p,
jeneng_utawa_email, sandi, kode_totp)`, `laras.auth_metu(klien, p)`,
`laras.auth_sapa(p)` (tanpa cithakan/rahasia),
`laras.peran(p)`, `laras.auth_cabut_sesi(jeneng)`,
`laras.auth_ganti_sandi(jeneng, sandi_anyar)` (mencabut semua
sesi), `laras.auth_setel_sandi_tandha(email)` (selalu tampak
berhasil, anti-enumerasi; tandha sekali pakai umur 3600 detik
dikirim lewat surat), `laras.auth_setel_sandi_tebus(tandha,
sandi_anyar)`, `laras.auth_mfa_dhaftar(jeneng)` (mengembalikan
`{rahasia,url}` otpauth), `laras.auth_mfa_uripake(jeneng, kode)`,
`laras.auth_mfa_pateni(jeneng, sandi)`.

Masuk: lockout diperiksa sebelum Argon2, gagal dicatat, sukses
membersihkan; MFA wajib bila urip dan kode TOTP tidak bisa
dipakai ulang; sesi dirotasi; kuki `sesi_jowo`
(`HttpOnly; SameSite=Lax; Path=/`, tambah `Secure` untuk HTTPS).
Pesan gagal tidak membedakan pengguna tidak ada vs sandi salah.
Respons masuk tidak menyertakan CSRF karena sesi baru belum ada
di panjaluk lama; klien mengambil `GET /laras/csrf` dengan kuki
baru.

Rute internal (sehat/siyap/metrik/csrf selalu ada; rute auth
hanya bila `auth_urip`): `GET /laras/sehat`, `GET /laras/siyap`
(memriksa DB), `GET /laras/metrik` (Prometheus, kebijakan dari
konfig), `GET /laras/csrf`, `GET|POST /laras/mlebu`,
`GET|POST /laras/dhaftar` (daftar berhasil langsung masuk),
`POST /laras/metu`, `GET /laras/sapa`,
`GET|POST /laras/profil` (akun sendiri), `GET|POST
/laras/panganggo` (khusus admin), `POST /laras/setel-sandi`,
`POST /laras/setel-sandi/tebus`, `POST /laras/mfa/dhaftar`,
`POST /laras/mfa/uripake`, `POST /laras/mfa/pateni`. Masuk,
daftar, dan reset mempunyai batas laju.

Keterbatasannya: rahasia TOTP terenkripsi di basis data bila
`LARAS_KUNCI_TOTP`/`LARAS_KUNCI` terpasang di lingkungan;
tanpa kunci itu rahasia disimpan teks biasa demi
kompatibilitas (lihat bab 14). Lindungi basis datanya dan
anggap bocornya basis data berarti MFA harus didaftarkan
ulang.

Pesan gagal masuk sengaja generik ("Jeneng utawa sandi
kliru.") dan sama untuk pengguna yang tidak ada, sandi yang
salah, maupun akun yang belum di-seed, supaya halaman masuk
tidak bisa dipakai menebak akun mana yang terdaftar. Di mode
produksi pesan itu tidak ditambah petunjuk apa pun. Petunjuk
pengembangan lokal (urutan migrasi, seed, lalu mlaku) hanya
muncul di terminal contoh saat server lokal dinyalakan
sebelum ada akun, bukan di halaman masuk publik. Formulir
masuk dari loopback dengan `Origin: null` (misalnya berkas
lokal atau peramban yang menyembunyikan asal) tetap diterima
bila tandha CSRF-nya sah; tandha yang salah dan Origin luar
tetap ditolak 403.

## 9. Job, jadwal, alur, kedadeyan

```jowo
iki a = laras.kerja_dhaftar("kirim-sugeng", 3, 60)  # jeneng, nyoba maks, wates detik
iki b = laras.kerja_kirim("kirim-sugeng", isi_json)
iki c = laras.kerja_kirim_tundha("kirim-sugeng", isi_json, 300)
iki d = laras.kerja_rante(["siji", "loro"], isi_json)
iki e = laras.kerja_kelompok("kirim-sugeng", isi_dhaptar_json)
```

`nyoba_maks` dijepit 1..5. Worker dari binari yang sama:
perintah `kerja` (loop) atau `kerja-sapisan` (uji/cron);
`laras.kerja_lakokake_sapisan(konfig)` dari kode. Sewa 60 detik,
gagal dicoba ulang dengan backoff `2^nyoba` detik maks 300,
gagal terakhir dicatat dan terlihat lewat perintah `kerja-gagal`
atau `laras.kerja_gagal_dhaptar()`. Rantai melanjutkan job
berikutnya sesudah sukses; kelompok dihitung lewat
`laras.kerja_kelompok_kahanan(id)`. `laras.kerja_cacah(jeneng)`
menghitung antrean. Batas waktu job bersifat kooperatif: durasi
diperiksa sesudah pangolah kembali; pangolah yang macet tidak
bisa dimatikan dari luar.

Jadwal: `laras.jadwal_dhaftar(jeneng, saben_detik)` (job bernama
sama harus juga didaftarkan), `laras.jadwal_lakokake_sapisan()`.
Jadwal hanya diperiksa proses perintah `jadwal`/`kerja`, bukan
server.

Alur tahan restart (durable workflow):

```jowo
cocogake laras.alur_miwiti("onboarding", data_json):
    Kasil(id):
        # checkpoint ing DB saben langkah
    Kliru(galat):
        # pesen
```

Pangolah alur menerima `(jeneng, langkah, data_json)` dan
mengembalikan `"rampung"`, `"langkah:<jeneng>:<json>"`,
`"turu:<detik>:<langkah>"`, atau `"gagal:<pesan>"`. Langkah awal
`wiwit`, checkpoint basis data setiap langkah, maks 1000 langkah.
Perintah `alur`/`alur-sapisan` menjalankannya;
`laras.alur_kahanan(id)` membaca keadaannya. Worker mati di
tengah tidak kehilangan tempat.

Kedadeyan (event): `laras.kedadeyan_dhaftar(jeneng)`,
`laras.kedadeyan_kirim(jeneng, data_json)` lewat antrean,
`laras.kedadeyan_kirim_sanalika(konfig, jeneng, data_json)`
sinkron dalam proses yang punya konfig.

## 10. Cache, storage, surat, siaran, klien HTTP

Cache bersama: `laras.cache_simpen(kunci, nilai, umur_detik)`,
`laras.cache_jupuk(kunci)`, `laras.cache_busak(kunci)`,
`laras.cache_eling(kunci, umur_detik, gawe)` (hitung sekali lalu
simpan). Cache ini di panyimpen bersama, sama untuk semua
worker, dan setiap baca/tulis adalah query bersama.

Cache proses: `laras.cache_proses_simpen/jupuk/busak/eling`
dengan tanda tangan yang sama, tetapi hanya memori worker ini
(tanpa query bersama). Setiap worker punya salinan sendiri dan
isinya boleh basi sampai umurnya habis, jadi hanya untuk data
yang boleh basi sebentar, misalnya statistik agregat beranda
(contoh-laras memakai umur 5 detik). Jangan untuk sesi, peran,
atau keadaan keamanan.

Storage lokal aman di bawah `wadhah_simpen`:
`laras.simpen_berkas(relatif, isi)`, `laras.waca_simpen(relatif)`,
`laras.ana_simpen(relatif)`, `laras.busak_simpen(relatif)`.
Dalan absolut, `..`, backslash, dan aksara kontrol ditolak.
Unggahan: `laras.unggahan_simpen(p, indeks, ekstensi_diidini)`
memeriksa magic berkas fondasi, menyimpan dengan nama acak +
ekstensi ke `wadhah_simpen/unggahan`, mengembalikan dalan relatif.

Surat: `laras.surat_kirim(menyang, judhul, isi)`,
`laras.surat_pungkasan()`. Cara `cathetan` mencatat ke tabel
`laras_surat` + log, tidak mengirim keluar. Cara `http`
mengirim POST JSON `{saka,menyang,judhul,isi}` ke `surat_url`
dengan Bearer dari `LARAS_SURAT_KUNCI` bila ada; status dicatat
`kakirim` atau `gagal:...`. **SMTP belum ada** karena fondasi
belum punya klien SMTP; jangan pura-pura menganggap surat
terkirim pada cara `cathetan`.

Siaran: `laras.siaran_kirim(kamar, pesen)`,
`laras.siaran_jupuk(kamar, sawise_id)`, dan `laras.rute_ws`
menerima JSON `{"kamar":"umum","isi":"halo"}` (disimpan, dijawab
`{kasiaran:id}`), `{"jupuk":"umum","sawise":0}` (mengembalikan
`{kamar,pesen:[...]}`), teks non-JSON di-echo. Keterbatasannya:
push ke semua koneksi terbuka belum bisa karena fondasi tidak
menyediakan daftar koneksi; klien mengambil berkala lewat
WebSocket-nya sendiri.

Klien HTTP: `laras.klien_http(cara, url, sirah_dhaptar, isi,
jinis_isi)` mengembalikan `asil<{kode,isi},tulisan>`; sirah
sebagai daftar `"Nama: nilai"`, HTTPS terverifikasi, HTTP hanya
loopback, redirect tidak diikuti.

## 11. Cithakan dan props halaman

Sejak v0.30.0 jalan utama data template adalah bertipe
penuh (`laras.cithakan_bertipe` dengan wangun data, bab 19);
API JSON di bab ini adalah fallback kompatibilitasnya dan
mesin render dinamisnya tetap dipakai mode pangembangan.

```jowo
laras.cithakan(klien, p, 200, "karyawan.cithakan", data_json)
cocogake laras.cithakan_render("karyawan.cithakan", data_json, tandha_csrf):
    Kasil(html):
        # teks HTML
    Kliru(galat):
        # pesen galat render
```

Mesin aman template inti web (`web.cithakan_teks_oyod`,
keluaran ter-escape, anti-XSS; sejak v0.27.0 ekspresi
template dikompile sekali per simpul, data tidak disalin
per ekspresi, dan ada rencana render
`web.cithakan_kompile_teks`/`cithakan_kompile_berkas` +
`cithakan_render_rencana`/`cithakan_render_rencana_oyod`
untuk pemanggil yang bisa menyimpan rencana) dipakai
ulang; Laras adalah konsumennya dan menyelesaikan sendiri
`{% rangka "rangka.cithakan" %}`, `{% bageyan judhul %}...{% rampung %}`,
`{% panggon judhul %}bawaan{% rampung %}`, `{% panggon isi %}`,
`{% kalebu "x.cithakan" %}`, `{% komponen "x.cithakan" ekspresi %}`,
dan `{% csrf %}`, dari `wadhah_cithakan`. Sintaks mesin skrip
(`{{ }}`, `{% yen %}`, `{% kanggo %}`, dan kawan-kawannya) tetap
berlaku. Komponen Laras di-inline dengan data yang sama;
ekspresinya tidak membuat ruang data terpisah, jadi tulis
`{{ karyawan.jeneng }}` di komponen. Dalan keluar folder,
ekstensi bukan `.cithakan`, siklus, dan kedalaman lebih dari 16
ditolak. Galat render dicatat rinci ke stderr; mode `produksi`
menjawab 500 rapi, mode `pangembangan` menampilkan galatnya.
Hasil gabungan rangka/kalebu/komponen di-cache di memori proses
pada mode produksi sebagai teks murni terpisah dari header
stamp-nya, jadi render tidak menyalin potongan gabungan lagi.
Stamp tiap berkas ketergantungan adalah ukuran + SHA-256 isi
(API `sistem` belum punya mtime berkas), diperiksa maks
1x/detik per cithakan: perubahan isi berukuran sama terlihat
sesudah pemeriksaan berikutnya, bukan menunggu TTL cache
30 detik. Mode `pangembangan` melewati cache sepenuhnya,
jadi perubahan template langsung terlihat pada permintaan
berikutnya. Batas cache per proses: satu gabungan maks
900.000 bita, total maks 128 cithakan dan 8 MiB, yang paling
lama dieviksi (FIFO) saat batas terlampaui; tiap worker
punya cache proses sendiri dan semua jalur cache sinkron
tanpa menunggu, jadi tidak ada fiber lain yang menyela di
tengah simpan/eviksi dalam satu worker. `{% csrf %}` tetap
di gabungan dan diisi mesin dari parameter setiap render,
jadi tandha CSRF tidak ikut ter-cache dan selalu per
permintaan.

Sejak v0.28.0 `laras.cithakan` juga membaca flag kebutuhan
dari teks gabungan (dipindai sekali saat gabung, bukan per
render): bila template beserta rangka/komponennya tidak
menyebut `csrf`, `sapa`, atau nama flash
(`galat_lawas`/`galat_dhaptar`/`isian_lawas`/`pesen_sapisan`),
framework melewati pembuatan tandha CSRF baru, query sesi,
dan pengambilan pesan sapisan, lalu memasang bawaan kosong.
Pindai substring ini konservatif (sebutan di teks biasa pun
menghidupkan jalan penuh) dan ekspresi template hanya bisa
menyebut nama secara literal. Konsekuensi yang terlihat:
halaman tanpa sebutan `csrf` tidak menerbitkan cookie
`laras_csrf_tamu` baru (halaman formulir tetap menerbitkan),
dan pesan sapisan tidak dikonsumsi halaman yang tidak
menampilkannya, jadi masih tersedia untuk halaman berikutnya
yang menampilkan (umur tetap 5 menit). Data aplikasi tidak
pernah diubah; salinan hanya dibuat bila ada bawaan yang
perlu ditambahkan.

Pada v0.28.0 rencana render antar-permintaan berjalan lewat
cache rencana serial inti web (`web.cithakan_render_cache`):
inti menyerialisasi rencana menjadi tulisan kompak dan Laras
menyimpannya di cache proses layanan, karena waktu itu modul
yang diimpor belum punya keadaan global bertipe. API serial
itu tetap ada untuk kompatibilitas, tetapi **sejak v0.29.0
Laras tidak lagi memakainya**: template yang tidak terkompile
(bab 18) dirender lewat cache rencana bertipe inti
`web.cithakan_render_cache_typed`, rencana bertipe disimpan
inti sendiri di global modul privatnya (`wadah`), terikat
nama + stamp header gabungan yang sama. Permintaan berikutnya
melewati urai simpul dan kompile ekspresi **tanpa
deserialisasi rencana dan tanpa menyalin data**; render
membaca rencana dari pinjaman bersama tanpa mengubah rencana
bersama itu, dan data serta CSRF tetap parameter per
permintaan yang tidak ikut ter-cache. Perubahan isi template
mengubah stamp (ukuran + SHA-256 ketergantungan, diperiksa
maks 1x/detik) dan memaksa kompile ulang; mode
`pangembangan` dan gabungan yang tidak masuk cache render
langsung dari teks seperti sebelumnya. Kompile yang gagal,
misalnya galat ekspresi di cabang mati yang pada render teks
biasa tidak galat, jatuh ke render teks persis semantik lama
dengan entri negatif di cache rencana sampai stamp berubah,
jadi cache tidak teracuni dan halaman tidak berubah perilaku.
Batas cache rencana bertipe inti 128 entri/8 MiB FIFO per
proses, sejajar batas cache gabungan Laras di atas.

props halaman:

```jowo
laras.inertia(klien, p, "Karyawan/Dhaptar", props_json)
```

Panjaluk dengan sirah `X-Laras-Inertia: 1` menerima JSON
`{kaca,props,url,versi}` + sirah respons `X-Laras-Inertia: 1`.
Kunjungan pertama menerima cangkang HTML `#laras-app` dengan
`data-kaca`, `data-versi`, `data-props` ter-escape, meta CSRF,
`/ajeg/gaya.css`, dan `/ajeg/laras-inertia.js`. `X-Laras-Versi`
berbeda pada kunjungan Inertia dijawab 409 + `X-Laras-Lokasi`.
Berkas ajeg dilayani `/ajeg` dengan ETag fondasi (304 bila cocok).

## 12. Pembantu uji

`laras.uji_panjaluk(port, cara, dalan, isi, sirah_dhaptar)`
mengirim panjaluk loopback ke server yang berjalan dan
mengembalikan `{kode,isi,set_cookie,x_laras_inertia}`; tidak ada
panjaluk palsu dalam proses. Penegas:
`laras.uji_mesthekake_kode(wangsulan, kode, jeneng)`,
`laras.uji_mesthekake_ngandhut(wangsulan, digoleki, jeneng)`,
`laras.uji_mesthekake_model_ana(model, id, jeneng)`,
`laras.uji_mesthekake_kerja(jeneng_job, jeneng)`,
`laras.uji_mesthekake_surat(menyang, jeneng)`. Suite framework
sendiri: `uji/laras_e2e.py`.

## 13. Deploy satu binari dan PostgreSQL

Server publik: atur `alamat`, `port`, `worker`, `mode=produksi`,
`cors_asal`/`csp`/`hsts_detik` seperlunya. `laras.mlaku`
memasang keep-alive 10000 panjaluk/sambungan dan 30 detik diam
(bawaan inti 100/5 detik memaksa sambung ulang terus, mahal di
TLS), berkas `wadhah_ajeg` lewat jalur statis inti
(`web.rute_ajeg`, ETag/Range/sendfile fondasi, Cache-Control
86400 detik), dan catatan setiap panjaluk hanya di mode
`pangembangan`; di produksi catatan itu mati karena menulis
stderr setiap panjaluk adalah biaya jalur panas, sedangkan
metrik `/laras/metrik` dan catatan galat framework tetap ada.
Paksa dengan lingkungan `LARAS_CATHETAN=urip` atau `=mati`.
HTTPS dengan
`sertifikat` + `kunci_tls`, atau ACME dengan `domain` +
`email_acme`. Jalankan `migrasi` sebelum server, worker `kerja`
dan `jadwal` sebagai proses terpisah dari binari yang sama.

PostgreSQL: `db_jinis=postgres` dan alamat hanya dari
`JOWO_DATABASE_URL`/`DATABASE_URL`. Sesi/cache/antrean bersama
memakai PostgreSQL juga, jadi banyak proses server bisa berbagi
keadaan. SQLite cocok satu mesin; berkas bersama bisa dipisah
lewat `bersama_db`.

## 14. Baru di v0.25.0: performa, bug HP, situs glowing

- **Metadata di memori proses.** Rute/model/middleware/validasi/
  konfig/template tidak lagi diurai dari berkas kahanan JSON
  setiap panjaluk: cache memori proses eksplisit
  (`layanan.simpen_cache_proses`/`jupuk_cache_proses`, tidak
  pernah ke DB bersama; fondasi tidak mengenal kunci khusus
  Laras), dispatch rute hash, perubahan
  antarproses terdeteksi lewat ukuran berkas (diperiksa maks
  1x/detik) atau TTL 30 detik.
- **Pool PostgreSQL persisten per proses** (maks 8) bersama
  model/bersama/migrasi/manual, prepared statement transparan
  di luar transaksi, cache statement SQLite 512, insert
  `RETURNING id`, pagination satu query `COUNT(*) OVER()`.
- **CSRF tamu** double-submit cookie `laras_csrf_tamu` untuk
  rute web tamu dan POST mlebu/dhaftar/setel-sandi/tebus;
  klien JSON harus GET kaca mlebu dulu untuk cookie-nya lalu
  mengirim tandha. Formulir web sesudah login memakai token
  double-submit stabil (tidak bergantung simpan DB saat render),
  dirotasi saat login, dibersihkan saat logout. Semua 403
  menyebut sebab tanpa membocorkan secret, misalnya
  `(sebab: csrf-sesi)`, `(sebab: asal)`, `(sebab: peran)`.
  Origin alias loopback (`localhost` vs `127.0.0.1`, port sama)
  dianggap sama; Origin luar tetap 403 dan tandha tetap wajib.
- **Login formulir vs API.** POST formulir browser sukses =
  303 ke tujuan `bali` lokal aman, atau `/dashboard` bila rute
  itu ada, atau `/`. Gagal = kembali ke formulir HTML dengan
  pesan. Permintaan `/api/`, `Accept: application/json`, atau
  `Content-Type: application/json` tetap JSON. Logout formulir
  303 ke beranda publik.
- **Kontrak CLI diperbaiki.** Bendera internal `--oyod`,
  `--port`, `--dev`, `--produksi` diurai framework sendiri;
  `jowo laras mlaku` dari folder contoh berjalan dan URL hanya
  dicetak sesudah server siap bind. Port sibuk = galat jelas
  tanpa URL. `jowo laras bantuan` ada.
- **Proxy tepercaya.** Kunci konfig `proxy_tepercaya` (atau
  `LARAS_PROXY_TEPERCAYA`) berisi daftar CIDR koma, misalnya
  `127.0.0.1/32` di belakang Nginx/Caddy/HAProxy lokal. Hanya
  dari proxy itu `X-Forwarded-Proto/For/Host` dipercaya,
  sehingga cookie `Secure` dan IP klien benar di belakang
  HTTPS proxy. Header dari klien tak tepercaya diabaikan.
- **Rahasia TOTP terenkripsi** (`enk1:`) bila
  `LARAS_KUNCI_TOTP`/`LARAS_KUNCI` terpasang di lingkungan;
  tanpa kunci tetap teks biasa demi kompatibilitas, dan data
  lama dimigrasi sesudah login/MFA sukses.
- **Siaran WebSocket push** ke semua sambungan acara seproses;
  multi-worker tetap polling sebagai cadangan.
- **Contoh situs publik glowing.** `contoh-laras` sekarang
  beranda publik hero/fitur/statistik nyata DB, `/fitur`,
  `/babagan`, SEO/OpenGraph/favicon/robots/sitemap, dashboard
  admin, CRUD karyawan/departemen, tema gelap neon ringan
  tanpa CDN/blur, mode produksi menolak sandi demo/secret
  kosong, dan `deploy/` systemd/Docker/Nginx/Caddy/HAProxy
  (belum terverifikasi di VPS sungguhan). Scaffold
  `jowo laras gawe` juga bertema glowing.

## 15. Yang belum setara (jujur)

- Rute memakai makro dan pangolah harus di berkas pendaftar rute;
  belum ada atribut/dekorator.
- Pangolah sinkron lama tetap menahan worker-nya selama
  berjalan; rute bebarengan (bab 16) memakai runtime async
  inti, tetapi FFI/CPU sinkron di dalamnya tetap memblokir
  executor selama berjalan.
- Metadata antarproses yang ukuran berkasnya sama bisa basi
  sampai 30 detik.
- Siaran WebSocket push baru seproses; multi-worker polling.
- Surat SMTP belum ada; hanya `cathetan` dan `http`.
- Batas waktu job kooperatif; pangolah macet tidak dimatikan.
- Rahasia TOTP hanya terenkripsi bila kunci lingkungan dipasang.
- Komponen cithakan tanpa ruang data terpisah.
- Penjadwal tidak berjalan di proses server; perlu proses
  `jadwal`/`kerja`.
- Bukti baru VM loopback (termasuk PostgreSQL uji sementara).
  HP/PC Windows, internet publik, dan Let's Encrypt produksi
  belum terbukti. Angka ukur loopback Jowo sendiri
  dilaporkan apa adanya di laporan
  rilis.

## 16. Baru di v0.26.0: Laras bebarengan (async inti)

Runtime async adalah milik inti Jowo (bab 28), bukan fitur
Laras. Laras hanya framework yang memakainya seperti
aplikasi lain: tidak ada scheduler/runtime khusus Laras,
dan async bisa dipakai tanpa Laras. Rute sinkron lama
tetap jalan persis; campuran rute sinkron dan bebarengan
dalam satu aplikasi didukung, tetapi pangolah sinkron yang
memblokir (tidur, query lama, Argon2) tetap menahan
worker-nya selama berjalan — itu jujur, tidak dipalsukan.

### Rute bebarengan

```jowo
# Komentar bahasa Indonesia; kode dan keluaran bahasa Jawa.
bebarengan fungsi statistik(klien: sambungan, p: panjaluk) -> kosong:
    yen ora ngenteni laras.panjaluk_miwiti_bebarengan(klien, p):
        mbalekake
    ngenteni turu_milidhetik(200)
    laras.wangsul_teks(klien, 200, "statistik")

fungsi ndhaftarake():
    iki a = laras.rute_jupuk_bebarengan!("/statistik", statistik)
```

- `laras.rute_jupuk_bebarengan!`, `rute_kirim_bebarengan!`,
  `rute_owahi_bebarengan!`, `rute_busak_bebarengan!`,
  `rute_dalan_bebarengan!` sejajar makro lama; pangolah
  wajib `bebarengan fungsi`. Hansip menolak pangolah
  sinkron untuk rute bebarengan dan sebaliknya dengan
  pesan Jawa yang jelas.
- `laras.panjaluk_miwiti_bebarengan(klien, p)` adalah
  gerbang yang sama persis dengan `panjaluk_miwiti`:
  middleware `wates:`/`cathet`/`tanpa_csrf`, kebijakan
  `sapa_wae`/`mlebu`/`peran:<peran>`, CSRF sesi + CSRF
  tamu, Origin (termasuk alias localhost/127.0.0.1), dan
  ikatan model 404. Satu implementasi, jadi aturannya
  tidak bisa berbeda antara rute sinkron dan bebarengan.
  Bagian yang menunggu soket PostgreSQL bersama parkir
  fiber; sisanya sinkron tanpa titik `ngenteni` sehingga
  atomik kooperatif dalam satu worker.
- `laras.rute_sumber_bebarengan(awalan, model, kebijakan)`
  CRUD JSON bebarengan dengan validasi 422, pagination,
  urut, `karo` eager, ikatan model, dan kebijakan yang
  sama seperti `rute_sumber`.
- Rute internal `/laras/*` (sehat/siyap/metrik/csrf/
  login/daftar/logout/sapa/reset/MFA) kini pangolah
  bebarengan. Perilaku formulir persis v0.25.0: login
  sukses 303 ke dashboard/tujuan lokal aman, gagal kembali
  formulir + flash, JSON eksplisit tetap JSON, logout
  formulir 303 beranda. WebSocket `/ws/siaran` tetap
  pangolah callback sinkron karena tidak memblokir.
- Contoh glowing menambah `GET /api/statistik-bebarengan`
  (agregat publik, tanpa nama/email/gaji). Scaffold
  `jowo laras gawe` menyertakan `GET /api/halo-bebarengan`
  aktif yang menunggu timer 200 ms.

### Model dan transaksi bebarengan

Varian `_bebarengan` untuk `model_golek`, `model_gawe`,
`model_owahi`, `model_busak`, `model_balekake`,
`model_busak_tenanan`, `model_kabeh`, `takon_lakokake`,
`takon_cacah`, `takon_kapisan`, `takon_kaca`, `model_karo`,
`model_relasi`, `model_kaiket`, plus `sql_takon_bebarengan`
dan `sql_lakokake_bebarengan`. Parameter menurut nilai;
pakai `salinan(...)` bila nilai masih dipakai sesudahnya.
Relasi eager tetap satu query per relasi (anti-N+1).

- PostgreSQL: checkout pool dan query parkir fd nyata
  (`layanan.pg_*_bebarengan`), tenggat klien 30 detik
  membatalkan perintah (`PQcancel`) dan menguras, jadi
  sambungan kembali bersih. Batal tugas sama.
- SQLite: query tetap FFI sinkron di ulir executor selama
  berjalan (biasanya sebentar). Belum ada kolam SQLite
  bersama milik Laras karena state modul typed global
  belum ada; yang ingin membatasi konkurensi SQLite
  memakai `layanan.gawe_kolam_sqlite` +
  `layanan.takon_sqlite_bebarengan` langsung dengan kolam
  milik aplikasi.
- API model sinkron yang dipanggil di dalam pangolah
  bebarengan juga parkir fd untuk PostgreSQL sejak tahap
  3; varian `_bebarengan` adalah pola eksplisit yang
  disarankan.
- Transaksi: `pg_bukak_bebarengan`,
  `rerembugan_pg_miwiti/rampung/batal_bebarengan`,
  `model_gawe_pg_bebarengan`, `takon_lakokake_pg_bebarengan`,
  dan padanan SQLite `rerembugan_*_bebarengan`,
  `model_gawe_ing_bebarengan`, `takon_lakokake_ing_bebarengan`.
  Satu sambungan dimiliki satu tugas; jangan bagikan
  handle ke tugas lain. Batal/timeout di tengah transaksi
  membatalkan perintah yang berjalan, tetapi transaksi
  tetap terbuka — panggil rollback sebelum `pg_tutup`.
  Bila tetap dikembalikan, fondasi memaksa rollback dan
  cek sehat, jadi sambungan kotor tidak diberikan ke
  checkout berikutnya.

### Auth, flash, validasi bebarengan

`auth_dhaftar_bebarengan`, `auth_mlebu_bebarengan`,
`auth_metu_bebarengan`, `auth_sapa_bebarengan`,
`peran_bebarengan`, `auth_cabut_sesi_bebarengan`,
`auth_ganti_sandi_bebarengan`, reset sandi, dan MFA punya
varian `_bebarengan`. Sesi/cache bersama PostgreSQL parkir
fd; Argon2 tetap CPU sinkron (lockout diperiksa sebelum
Argon2). `pesen_sapisan_simpen/jupuk_bebarengan` dan
`validasi_utawa_galat_bebarengan` tersedia; flash diambil
dengan `layanan.jupuk_busak_cache` atomik supaya dua
permintaan bersamaan tidak membaca pesan yang sama.

### Antrean, jadwal, alur, kedadeyan

Pangolah boleh `bebarengan fungsi` lewat Konfig:

```jowo
# Aktifkan pangolah bebarengan dengan benderanya.
konfig.pangolah_kerja_bebarengan = pangolah_kerja_bebarengan
konfig.pangolah_kerja_bebarengan_urip = bener
```

Padanannya `pangolah_kedadeyan_bebarengan` dan
`pangolah_alur_bebarengan` (masing-masing dengan bendera
`*_urip`). Tanpa bendera, pangolah sinkron lama dipakai
persis. Panik pangolah bebarengan menjadi job/langkah
gagal, bukan worker mati; `wates_detik` job bebarengan
ditegakkan nyata (batal + kuras), sedangkan pangolah
sinkron hanya diperiksa sesudah kembali. Seed tetap
sinkron satu kali.

Perintah `kerja`/`jadwal`/`alur` dan varian `*-sapisan`
menjalankan loop bebarengan lewat `lakokake_bebarengan`
inti: worker antrean parkir di
`layanan.jupuk_kerja_bebarengan` (bukan polling tidur),
jadwal/alur parkir timer inti 1 detik. Ini bukan
scheduler Laras. `kerja_kirim_bebarengan`,
`kerja_kirim_tundha_bebarengan`, `kerja_rante_bebarengan`,
`kerja_kelompok_bebarengan`, `kedadeyan_kirim_bebarengan`,
`alur_miwiti_bebarengan`, `alur_kahanan_bebarengan`,
`cache_*_bebarengan`, `simpen_berkas_bebarengan`,
`waca_simpen_bebarengan`, `busak_simpen_bebarengan`,
`unggahan_simpen_bebarengan`, `surat_kirim_bebarengan`
(HTTP lewat `layanan.http_kirim_bebarengan`; tidak ada
SMTP karangan), `siaran_kirim/jupuk_bebarengan`, dan
`klien_http_bebarengan` melengkapi permukaannya.

### Konkurensi dan keterbatasan

- Konteks pola rute adalah konteks tugas inti, jadi
  `isi_dalan` tidak tertukar antar-pangolah bebarengan;
  ikatan model berkunci tandha permintaan unik.
- Metadata rute/model di cache proses sinkron/memori tanpa
  titik `ngenteni`: atomik kooperatif satu worker.
  Mendaftarkan rute/model saat server melayani tidak
  diasumsikan.
- Cache peran read-through bisa sesaat basi bila peran
  berubah bersamaan dengan pembacaan (perilaku lama
  multi-worker juga begitu); invalidasi login/logout/
  ganti sandi/cabut sesi tetap dilakukan.
- Statistik dashboard beberapa query terpisah: CRUD
  bersamaan bisa memberi potret tidak konsisten sesaat.
- Jadwal dua worker/proses masih mungkin sama-sama
  mengantre job yang sama; klaim jadwal belum atomik.
- Satu ulir kooperatif per worker: FFI/CPU sinkron
  (query SQLite, Argon2, berkas kecil, DNS `getaddrinfo`)
  memblokir executor selama berjalan.
- Bukti tahap ini VM loopback (`uji/laras_async_e2e.py`
  44/44). HP Redmi A5/PC Windows/internet publik
  belum dibuktikan; Windows memakai poll/WSAPoll, bukan
  IOCP. Pengukuran Laras dipisah dari pengukuran inti.

## 17. Jalur panas framework (sesudah v0.26.0)

Optimasi overhead Laras sebagai konsumen inti, tanpa
scheduler/runtime khusus dan tanpa mengubah aturan keamanan
gerbang (otorisasi, CSRF sesi/tamu, Origin, wates, ikatan
model tetap urutan dan pesannya):

- Gerbang `panjaluk_miwiti` membaca teks metadata rute
  langsung (kolom yang dibutuhkan saja, tanpa daftar enam
  kolom), cara/pola sekali, dan sesi sekali untuk kebijakan
  + CSRF. GET/HEAD tamu tanpa tengah/model adalah jalan
  cepat. Peran di-cache proses 5 detik di depan cache
  bersama; perubahan peran di basis data terlihat paling
  lambat 5 detik di worker lain, login/cabut sesi menghapus
  cache worker ini seketika.
- Konfig panas basis data/cithakan satu lookup cache proses;
  penghitung query mati tidak lagi membaca konfig setiap
  query. Aturan validasi sumber CRUD dan daftar kolom SQL
  model di-cache proses 30 detik (dihapus saat model
  didaftarkan ulang).
- `model_gawe`/`model_owahi` (sinkron dan bebarengan)
  memakai `RETURNING` kolom penuh: satu query, bukan
  insert/update lalu SELECT lagi. SQLite lama tanpa
  `RETURNING` kembali ke jalan lama.
- `laras.isian` membaca formulir dulu; badan JSON hanya
  diurai bila isian formulir kosong.
- `laras.kerja_gagal_cacah()` menghitung job gagal dengan
  `COUNT(*)` untuk ringkasan, tanpa membangun JSON daftar.
- Beranda/dashboard contoh memakai cache proses statistik
  agregat 5 detik; data karyawan tidak ikut ter-cache.
- Cache rencana template serial inti web
  (`web.cithakan_render_cache`, bab 11): render produksi
  melewati urai simpul + kompile ekspresi teks gabungan,
  terikat stamp ketergantungan yang sama, byte serial ikut
  batas FIFO gabungan; mode pangembangan tetap render teks
  langsung supaya perubahan template seketika terlihat.
- Definisi model ringkas (tabel, kolom SQL, nama/jenis/wajib
  kolom) di-cache sebagai teks tab di metadata proses dan
  diperbarui bersama definisi JSON setiap pendaftaran ulang,
  pemeriksaan stamp berkas keadaan, dan TTL 30 detik yang
  sama. `takon_lakokake`/`takon_cacah` (sinkron dan
  bebarengan, tanpa relasi `karo`), `model_gawe`,
  `model_owahi`, dan `model_golek` sinkron memakainya,
  jadi tidak lagi mengurai JSON definisi model setiap
  panggilan; bila kunci ringkas hilang/rusak, jalan definisi
  JSON lama dipakai persis termasuk pesan galatnya. Relasi
  eager, migrasi, dan varian bebarengan gawe/owahi/golek
  tetap memakai definisi JSON utuh.

## 18. Baru di v0.29.0: template terkompile dan jalur bertipe

Tema versi ini satu: pekerjaan yang dulu diulang setiap
permintaan (mengurai template, mengurai definisi model,
mengubah nilai database menjadi teks lalu mengurainya lagi)
sekarang dilakukan sekali di muka atau disimpan bertipe.
Laras tetap hanya framework: mesin template, cache rencana,
dan query bertipe tinggal di inti (`web`/`layanan`) dan bisa
dipakai tanpa Laras. **Angka benchmark v0.29.0 belum diukur**;
jangan mengklaim kecepatan versi ini sebelum benchmark adil
inti dan Laras (terpisah) benar-benar dijalankan.

### Template `.cithakan` dikompile saat bangun/mlaku/priksa

Saat kamu menjalankan `jowo laras bangun`, `jowo laras mlaku`,
atau `jowo laras priksa`, CLI lebih dulu memindai folder
`wadhah_cithakan` (bawaan `cithakan/`) dan menulis ulang
berkas `cithakan_kompile.jowo` di akar proyek:

- Setiap template digabung dengan rangka/bageyan/panggon/
  kalebu/komponennya dengan semantik yang sama seperti render
  dinamis, diurai, konteks HTML setiap interpolasi ditentukan
  dari teks statis gabungan, lalu diterbitkan menjadi
  fungsi render langsung. `ndhaftarake()` di berkas itu
  mendaftarkannya lewat `laras.ndhaftar_cithakan_kompile`.
- **Jangan mengedit `cithakan_kompile.jowo`.** Isinya ditulis
  ulang (hanya bila berubah) setiap bangun/mlaku/priksa;
  suntinganmu hilang. Yang kamu edit tetap berkas
  `.cithakan`-nya.
- Proyek baru dari `jowo laras gawe` mulai dengan stub kosong
  `cithakan_kompile.jowo` supaya langsung jalan; refresh
  pertama mengisinya. `inti.jowo` scaffold dan contoh
  mengimpornya dan memanggil `cithakan_kompile.ndhaftarake()`
  sesudah `laras.wiwit(konfig)`. Proyek lama yang belum punya
  dua baris itu tetap jalan lewat jalur dinamis; tambahkan
  impor + panggilan itu untuk memakai template terkompile.
- Di mode `produksi`, `laras.cithakan`/`cithakan_render`
  memakai fungsi render langsung itu: tidak ada deserialisasi
  rencana dan tidak ada salinan data aplikasi per render.
  Konteks framework (`csrf`, `sapa`, pesan sapisan/flash)
  hanya dibangun menurut flag kebutuhan template itu, sama
  seperti flag v0.28.0 di bab 11, dan data aplikasi menang
  atas bawaan framework tanpa disuntik ke dalamnya.
- Di mode `pangembangan` render selalu jalur dinamis lama,
  jadi mengubah template langsung terlihat pada permintaan
  berikutnya tanpa bangun ulang. Template terkompile baru
  dipakai sesudah bangun/mlaku/priksa berikutnya dan mode
  produksi. Mode dinamis itu tidak melewatkan pemeriksaan:
  semua template tetap dikompile dan divalidasi sebelum
  server jalan, jadi template rusak gagal di awal dengan
  nama berkas, baris, sebab, dan cara memperbaikinya.

### Template rusak gagal, fallback hanya untuk yang sah

Template yang **rusak** menggagalkan bangun/mlaku/priksa:
sintaks atau ekspresi salah, rangka/kalebu/komponen yang
tidak ada atau berputar, dependensi keluar akar cithakan,
interpolasi di tempat yang tidak aman (`script`/`style`,
komentar HTML, atribut tanpa kutip, atribut
`style`/`srcdoc`/`on*`, mentah `{{{ }}}` di luar isi), dan
field template bertipe yang hilang atau salah tipe. Pesannya
menyebut berkas dan barisnya, sebabnya, dan cara
memperbaikinya (`Ndandani:`). Binari baru tidak dibuat dan
binari lama tidak ditimpa.

Fallback dinamis hanya untuk template yang sah tetapi belum
aman diterbitkan sebagai render langsung, misalnya keadaan
HTML yang berbeda di titik gabung cabang/perulangan atau
rangka mandiri yang tempat isinya berada di atribut.
Template seperti itu tetap dirender dinamis dan dicatat
dengan label alasannya di kepala `cithakan_kompile.jowo`
serta peringatan di terminal saat bangun/mlaku/priksa,
jadi tidak ada fallback yang diam-diam.

Saklar darurat: `LARAS_CITHAKAN_DINAMIS=1` di lingkungan
memaksa semua template memakai jalur dinamis walau terdaftar
terkompile. Pakai untuk membandingkan perilaku atau bila ada
dugaan bug generator; hapus saklarnya untuk kembali normal.

Keamanan tidak dilonggarkan oleh kompile: pelolosan
(escaping) tetap menurut konteks HTML yang ditentukan saat
kompile (isi, atribut, alamat, mentah hanya di tempat yang
sudah sah), dan `{% csrf %}`, sesi, serta flash tetap per
permintaan — tidak ada tandha CSRF atau data sesi yang ikut
terkompile atau ter-cache. Registry template terkompile hanya
menyimpan fungsi dari kode aplikasimu sendiri; data dan CSRF
tidak pernah masuk registry.

### Global modul privat terbatas (`wadah`)

Fondasi yang membuat cache bertipe di atas mungkin adalah
fitur bahasa inti, bukan Laras: sejak v0.29.0 modul yang
diimpor boleh punya global privatnya sendiri:

```jowo
# Komentar bahasa Indonesia; kode dan nama bahasa Jawa.
wadah cache_kunci: dhaptar<tulisan> = []
wadah pungkasan: mbokmenawa<tulisan> = OraAna
```

Aturannya satu per satu:

- `wadah` selalu privat modulnya sendiri. Tidak ada tandha
  awalan yang boleh mendahuluinya (termasuk `publik`), dan
  modul lain tidak bisa mengaksesnya lewat `alias.jeneng`;
  nama yang sama di dua modul tidak bertabrakan.
- Bentuk yang diterima terbatas: skalar lama
  (`utuh`/`tulisan`/`bolean` dengan literal awalnya) plus
  bentuk baru `dhaptar<T> = []` dan `mbokmenawa<T> = OraAna`.
- `T` harus aman rekursif: skalar, wadah
  (`dhaptar`/`mbokmenawa`/`peta`/`asil`/`gandhengan`) dari
  jinising aman, wangun/pamilih yang semua perangan/muatannya
  aman, atau `fungsi` tanpa tangkapan lifetime. Yang
  ditolak, langsung atau tersembunyi di dalam: pinjaman/
  lifetime, `fungsi_owah`/`fungsi_siji`, `dinamis`,
  interior/bebarengan (`owah_njero`, `kunci_waca`, dan
  kawan-kawannya), `Pungkasan`, `gabungan`, dan jinising umum
  yang belum tersubstitusi.
- Hansip memeriksa semua itu sebelum binari dibuat, dengan
  pesan galat yang menyebut jinising dan literal awal yang
  diterima. Ini keadaan per proses: tiap worker prefork punya
  salinannya sendiri, jadi `wadah` cocok untuk cache proses
  (rencana template, definisi model, registry render), bukan
  untuk keadaan bersama antar-worker — itu tetap panyimpen
  bersama.

### Cache rencana bertipe dan pembantu kompile di inti web

Untuk template yang dirender dinamis (fallback, mode
pangembangan yang masuk cache, atau pemakai inti web tanpa
Laras), inti web sekarang menyimpan rencana bertipe sendiri:

- `web.cithakan_render_cache_typed(teks, jeneng, oyod, csrf,
  data, stamp)` — cache rencana bertipe inti, terikat nama +
  stamp dari pemanggil, batas 128 entri/8 MiB FIFO. Render
  dari pinjaman rencana tanpa deserialisasi dan tanpa
  mengubah rencana bersama; cache berkas kalebu per render
  lokal; data/CSRF tidak ikut cache; kompile gagal jatuh ke
  render teks semantik lama dengan entri negatif. Laras
  memakai API ini (bab 11); API serial v0.28.0
  `web.cithakan_render_cache` tetap untuk pemanggil yang
  menyimpan cache-nya sendiri.
- Pembantu template terkompile untuk generator:
  `web.cithakan_kompile_jupuk_kunci`,
  `cithakan_kompile_jupuk_indeks`,
  `cithakan_kompile_tampil_isi`,
  `cithakan_kompile_tampil_atribut`,
  `cithakan_kompile_tampil_alamat`,
  `cithakan_kompile_tampil_mentah`, `cithakan_kompile_bener`,
  `cithakan_kompile_itung`, `cithakan_kompile_bandhing`, plus
  `laras.cithakan_kompile_jupuk` untuk nama konteks framework.
  Semuanya membungkus semantik privat mesin cithakan persis
  (segmen dalan, pelolosan konteks HTML, hitung/banding),
  jadi kode hasil generate tidak menduplikasi logika dan
  tidak bisa menyimpang dari render dinamis. Ini API untuk
  generator seperti `jowo laras bangun`, bukan yang perlu
  kamu tulis di aplikasi.

### Model dan database bertipe

Definisi model yang terdaftar sekarang di-cache sebagai
wangun bertipe privat (kolom, relasi, aturan validasi yang
sudah diurai, kunci JSON, jinising kolom PostgreSQL, dan SQL
konstanta siap pakai), bukan JSON definisi atau teks tab yang
diurai setiap operasi. Cache diperbarui bersama cache
metadata: pendaftaran ulang nama yang sama, pemeriksaan
ukuran berkas keadaan maks 1x/detik, dan umur cache 30 detik,
jadi definisi basi tidak dipakai sesudah daftar ulang. Jalan
definisi JSON lama hanya fallback bila definisi bertipe tidak
ada atau rusak, dengan pesan galat yang sama.

Query model/takon/kaca/eager/busak/transaksi memakai ikatan
bertipe layanan: nilai diikat menurut jinisingnya
(`dhaptar<json>`), dan sel hasil bertipe langsung dipetakan
menjadi objek JSON dengan kunci dari definisi (NULL kembali
ke bawaan lama, bolean SQLite 1/0 menjadi bolean JSON).
API bertipe itu milik inti `layanan` dan bisa dipakai tanpa
Laras, misalnya:

```jowo
# Query berparameter bertipe tanpa Laras: isian json skalar,
# hasil dhaptar baris dhaptar json bertipe.
nganggo layanan
nganggo data

iki isian = [data.json_saka_utuh(1)]
cocogake layanan.takon_panyimpen_typed("aplikasi.db",
    "SELECT jeneng, gaji FROM karyawan WHERE departemen_id = ?",
    isian):
    Kasil(baris_kabeh):
        # baris_kabeh: dhaptar<dhaptar<json>>
    Kliru(galat):
        # pesen galat
```

Keluarganya: `layanan.takon_panyimpen_typed`/
`lakokake_panyimpen_typed` (jalur berkas, sambungan pool per
jalur), `takon_panyimpen_typed_ing`/
`lakokake_panyimpen_typed_ing` (pegangan `bukak_panyimpen`,
untuk transaksi), `pg_takon_typed`/`pg_lakokake_typed`
(parameter `$1..$n`, hasil diurai menurut `jinis_kolom`), dan
varian `_bebarengan` masing-masing untuk pangolah async
(PostgreSQL parkir fiber; SQLite tetap FFI sinkron selama
query berjalan). `lakokake_*_typed` mengembalikan cacah baris
kena tanpa `RETURNING`; baca `RETURNING` lewat `takon_*`.

Perubahan semantik yang terlihat, satu per satu:

- `model_busak` mengembalikan baris yang benar-benar kena
  (`0` = tidak ada/sudah dihapus); sumber CRUD memakai itu
  untuk 404 DELETE tanpa query pendahuluan.
- PUT sumber ke id tidak ada dengan data tidak sah menjawab
  422 dulu, baru 404 untuk data sah (bab 3).
- `Takon` punya perangan `isian_typed` (bab 6).
- Pecahan `NaN` dan tanpa wates (inf) ditolak jalur bertipe
  layanan **sebelum** perintah berjalan, dengan galat jelas;
  JSON memang tidak bisa memuatnya dan SQLite dulu mengubah
  NaN menjadi NULL diam-diam. Kolom pecahan tanpa wates di
  hasil baca juga galat jelas, bukan nilai karangan.
- Cap waktu `digawe`/`diowahi`/`dibusak` epoch detik UTC
  dari satu `_saiki()` per operasi (bab 6).
- Eager loading memotong kunci `IN (...)` per 900 (bab 6),
  dan sumber CRUD tidak lagi query ganda untuk
  tampil/ubah/hapus (bab 3).

### Format dan urai pecahan jalur cepat (inti)

Di `kompiler/runtime.jowo` v0.29.0 ada jalur cepat format
pecahan (`format_pecahan_cepat`, dipakai
`format_pecahan_bita`) dan urai pecahan
(`tulisan_pecahan_cepat` dan pembantunya, dipakai
`tulisan_pecahan`), dengan jalur lama persis sebagai cadangan
bila jalur cepat tidak menerima kasusnya. Ini perubahan inti
untuk semua program Jowo, bukan fitur Laras, dan tidak ada
API baru yang perlu kamu panggil. Seberapa cepatnya belum
diukur di sini.

## 19. Baru di v0.30.0: data template bertipe penuh

Sampai v0.29.0 data yang kamu kirim ke template `.cithakan`
adalah objek `json` dinamis: kamu membangunnya kunci demi
kunci dengan `data.json_atur`, dan salah ketik nama kunci
atau salah jinising nilai baru ketahuan saat halaman
dirender (atau tidak ketahuan sama sekali dan tampil
kosong). Sejak v0.30.0 jalan utamanya **bertipe penuh**:
pangolah membuat **wangun data** biasa, lalu memanggil
`laras.cithakan_bertipe`. Saat `jowo laras bangun`, generator
memeriksa template melawan wangun itu dan mengompilenya
menjadi fungsi render langsung yang membaca field wangun.
Field yang hilang atau salah tipe ditolak saat bangun dengan
pesan bahasa Jawa, bukan saat pengunjung membuka halaman.

Laras tetap hanya framework: wangun, `dhaptar`, dan
`mbokmenawa` adalah bahasa inti Jowo, mesin template tetap
milik inti `web`. Bab ini menjelaskan satu per satu. Angka
benchmark v0.30.0 tidak diklaim di sini; jangan mengklaim
kecepatan versi ini sebelum benchmark adil inti dan Laras
(terpisah) benar-benar dijalankan.

### Langkah 1: buat wangun data halaman

Satu halaman, satu wangun data. Namanya bebas; pola contoh
resmi `Data<NamaHalaman>`. Field wangun adalah variabel yang
boleh dipakai template halaman itu (termasuk rangka/layout
yang dipakainya):

```jowo
# Komentar bahasa Indonesia; kode dan keluaran bahasa Jawa.
nganggo laras
nganggo web
nganggo data

wangun DataKaryawan:
    jeneng: tulisan
    gaji: utuh
    aktif: bolean
```

Artinya: template halaman ini menerima `jeneng` berupa
tulisan, `gaji` bilangan bulat, dan `aktif` benar/salah.
Tidak ada kunci JSON yang bisa salah ketik: nama field
ditulis sekali di wangun dan diperiksa Hansip serta
generator.

### Langkah 2: pangolah memanggil `cithakan_bertipe`

```jowo
fungsi kaca_karyawan(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    iki data_kaca = DataKaryawan { jeneng: "Arin Sari", gaji: 5000000, aktif: bener }
    laras.cithakan_bertipe(klien, p, 200, "karyawan.cithakan", data_kaca)
```

Urutannya sama seperti `laras.cithakan` lama — klien,
panjaluk, kode status, nama berkas template — hanya data
terakhirnya wangun, bukan `json`. Ada juga
`laras.cithakan_render_bertipe(jeneng, data_kaca, tandha_csrf)`
yang mengembalikan `asil<tulisan, tulisan>` berisi HTML,
sejajar `cithakan_render` lama, untuk keperluan uji atau
menyematkan HTML ke tempat lain.

### Langkah 3: template memakai field apa adanya

Template tidak berubah sintaksnya. Variabel template adalah
nama field wangun:

```html
<h1>{{ jeneng }}</h1>
<p>Gaji: {{ gaji }}</p>
{% yen aktif %}
<p>Status: aktif</p>
{% liyane %}
<p>Status: ora aktif</p>
{% rampung %}
```

`{{ jeneng }}` tetap diloloskan (di-escape) menurut konteks
HTML-nya seperti sebelumnya; bertipe tidak melonggarkan
keamanan keluaran (lihat bagian keamanan di bawah).

### Langkah 4: yang terjadi saat `jowo laras bangun`

1. Generator memindai panggilan `cithakan_bertipe` dan
   wangun datanya, menggabungkan template dengan rangka,
   bageyan, kalebu, dan komponennya (semantik sama seperti
   render dinamis bab 11 dan 18).
2. Setiap variabel dan akses field di template gabungan
   diperiksa melawan wangun: variabel harus field wangun
   (atau variabel framework di bawah), `kanggo` harus
   mengulang `dhaptar`, akses `karyawan.departemen.jeneng`
   harus menembus wangun bersarang yang memang punya field
   itu, dan seterusnya.
3. Hasilnya ditulis ke `cithakan_kompile.jowo` sebagai
   fungsi render langsung plus pelaksana watak
   `laras.CithakanBertipe` untuk wangun itu. **Jangan
   mengedit berkas hasil generate itu**; yang kamu edit
   tetap `.cithakan` dan wangunnya. Proyek baru dari
   `jowo laras gawe` mulai dengan stub kosong dan pangolah
   beranda yang sudah bertipe (`DataOmah`).
4. Di mode `produksi`, `cithakan_bertipe` merender langsung
   dari field wangun, tanpa membangun objek JSON data per
   permintaan. Konteks framework (tandha CSRF, `sapa`,
   pesan sapisan/flash) dibangun hanya menurut kebutuhan
   template, sama seperti flag bab 11/18.

Variabel framework tidak perlu (dan sebaiknya tidak) kamu
tulis sebagai field wangun: `sapa`, `csrf`, `pesen_sapisan`,
`galat_lawas`, `galat_dhaptar`, dan `isian_lawas` disediakan
framework per permintaan dari sesi dan flash. Jadi halaman
formulir tetap menampilkan galat validasi dan isian lawas,
navigasi tetap menyapa yang sudah masuk, dan `{% csrf %}`
tetap tandha per permintaan — persis perilaku sebelumnya,
tanpa kamu menyalinnya ke wangun.

### Tipe field yang didukung

| Tipe field | Contoh nilai | Di template |
|---|---|---|
| `tulisan` | `"Arin Sari"` | `{{ jeneng }}` |
| `utuh` | `5000000` | `{{ gaji }}`, bisa dibandingkan `{% yen gaji > 0 %}` |
| `pecahan` | `5000000.5` | `{{ gaji }}` |
| `bolean` | `bener` / `salah` | `{% yen aktif %}...{% rampung %}` |
| `mbokmenawa<T>` | `Ana(nilai)` / `OraAna` | `{% yen departemen %}{{ departemen.jeneng }}{% rampung %}` |
| `dhaptar<T>` | daftar nilai `T` | `{% kanggo siji ing dhaptar_kabeh %}...{% rampung %}` |
| wangun bersarang | wangun lain sebagai field | `{{ karyawan.departemen.jeneng }}` |

`T` boleh tipe di tabel ini juga, jadi
`dhaptar<KertuKaryawan>`, `mbokmenawa<DepartemenRingkes>`,
dan `dhaptar<tulisan>` semuanya sah. Contoh lengkap dengan
daftar dan wangun bersarang (pola kartu karyawan contoh
resmi):

```jowo
# Komentar bahasa Indonesia; kode dan nama bahasa Jawa.
wangun DepartemenRingkes:
    id: utuh
    jeneng: tulisan

wangun KertuKaryawan:
    jeneng: tulisan
    email: tulisan
    departemen: mbokmenawa<DepartemenRingkes>

wangun DataKaryawan:
    jeneng_situs: tulisan
    karyawan_kabeh: dhaptar<KertuKaryawan>
```

```html
{% kanggo karyawan ing karyawan_kabeh %}
<article>
  <h3>{{ karyawan.jeneng }}</h3>
  <p>{{ karyawan.email }}</p>
  {% yen karyawan.departemen %}
  <p>Departemen: {{ karyawan.departemen.jeneng }}</p>
  {% rampung %}
</article>
{% rampung %}
```

Perhatikan `mbokmenawa`: `{% yen karyawan.departemen %}`
bernilai benar hanya bila isinya `Ana(...)`, dan di dalam
blok itu `karyawan.departemen.jeneng` aman diakses. Bila
`OraAna`, blok dilewati — tidak ada galat nilai kosong.

### Perulangan, cabang, komponen, dan rangka (layout)

Semua bentuk template lama tetap bekerja, sekarang
diperiksa tipenya:

- **Perulangan** `{% kanggo karyawan ing karyawan_kabeh %}`:
  variabel putaran bertipe isi `dhaptar`-nya, jadi
  `karyawan.jeneng` diperiksa terhadap wangun isi daftar.
  Mengulang field yang bukan `dhaptar` ditolak saat bangun.
- **Cabang** `{% yen ... %}`, `{% liyane %}`,
  `{% rampung %}`: syarat dari field `bolean`,
  `mbokmenawa` (ada isinya atau tidak), tulisan kosong/
  tidak, dan perbandingan bilangan. Cabang yang mengakses
  field yang tidak ada tetap ditolak walau cabangnya jarang
  diambil — pemeriksaan tidak menunggu cabang itu jalan.
- **Komponen** `{% komponen "bageyan/kertu_karyawan.cithakan" karyawan %}`:
  komponen di-inline dengan data halaman yang sama;
  ekspresinya menamai variabel yang sedang berlaku, misalnya
  variabel putaran `karyawan` di atas, dan field-nya
  diperiksa terhadap tipe variabel itu. Tulis
  `{{ karyawan.jeneng }}` di komponen, bukan data terpisah.
- **Rangka/layout** `{% rangka "rangka.cithakan" %}` dengan
  `{% bageyan judhul %}...{% rampung %}` dan
  `{% panggon isi %}{% rampung %}`: variabel yang dipakai
  rangka (misalnya `jeneng_situs`, `url_publik`,
  `dalan_kaca` untuk canonical/OG) adalah field wangun
  halaman juga. Karena itu wangun halaman contoh resmi
  selalu membawa tiga field rangka itu.
- `{% kalebu "x.cithakan" %}` dan `{% csrf %}` tidak
  berubah.

### Model bertipe: `model_kabeh_bertipe` dan `model_golek_bertipe`

Baris model juga bisa langsung menjadi wangun, tanpa objek
JSON baris. Buat wangun baris yang field-nya sesuai kolom
model (termasuk `id` dan cap waktu
`digawe`/`diowahi`/`dibusak`), lalu panggil:

```jowo
# Komentar bahasa Indonesia; kode dan nama bahasa Jawa.
# Kolom model karyawan: jeneng:teks:wajib, email:teks:wajib,
# departemen_id:utuh:wajib, gaji:pecahan, aktif:bolean,
# foto:teks.
wangun Karyawan:
    id: utuh
    jeneng: tulisan
    email: tulisan
    departemen_id: utuh
    gaji: pecahan
    aktif: bolean
    foto: tulisan
    digawe: utuh
    diowahi: utuh
    dibusak: utuh

# Wangun tuladha kosong hanya menentukan jinising hasil;
# isinya tidak dipakai.
iki tuladha_karyawan = Karyawan { id: 0, jeneng: "", email: "", departemen_id: 0, gaji: 0.0, aktif: salah, foto: "", digawe: 0, diowahi: 0, dibusak: 0 }
iki asil_karyawan: asil<dhaptar<Karyawan>, tulisan> = laras.model_kabeh_bertipe("karyawan", tuladha_karyawan)
cocogake asil_karyawan:
    Kasil(karyawan_kabeh):
        # karyawan_kabeh: dhaptar<Karyawan>, urut id naik,
        # baris yang sudah dihapus lunak tidak ikut.
    Kliru(galat):
        # pesen galat, misalnya model tidak terdaftar
```

Pemetaan kolom ke tipe field: `teks` menjadi `tulisan`,
`utuh` menjadi `utuh`, `pecahan` menjadi `pecahan`,
`bolean` menjadi `bolean`. Satu baris menurut id:

```jowo
iki asil_siji: asil<mbokmenawa<Karyawan>, tulisan> = laras.model_golek_bertipe("karyawan", 1, tuladha_karyawan)
cocogake asil_siji:
    Kasil(mbok_karyawan):
        cocogake mbok_karyawan:
            Ana(karyawan):
                # karyawan: Karyawan
            OraAna:
                # tidak ada, atau sudah dihapus lunak
    Kliru(galat):
        # pesen galat
```

Dua hal yang perlu diketahui pemula:

- Model bertipe hanya memetakan **kolom tabelnya sendiri**;
  relasi eager bertipe belum ada. Bila template butuh
  `karyawan.departemen.jeneng`, rakit wangun data halaman
  di pangolah dari baris bertipe plus daftar departemen
  bertipe (pola `KertuKaryawan` contoh resmi di
  `contoh-laras/pangolah/karyawan.jowo`), atau pakai query
  `takon_karo` lama untuk bagian itu. Jangan mengarang
  field relasi di wangun baris model.
- Urutan `model_kabeh_bertipe` adalah id naik. Bila halaman
  butuh urutan lain (misalnya nama), urutkan `dhaptar`-nya
  di pangolah, atau pakai query builder lama.

### Galat field hilang dan salah tipe

Kesalahan data template sekarang berhenti di bangun, dengan
pesan bahasa Jawa yang menyebut berkas template, variabel,
dan wangunnya. Contoh bentuk pesannya:

```text
Bosok! Cithakan karyawan.cithakan nganggo variabel 'gajih',
nanging wangun DataKaryawan ora nduwe field 'gajih'.
Field sing ana: jeneng, gaji, aktif. Ndandani: owahi
variabel ing cithakan dadi 'gaji', utawa tambah field
'gajih' ing wangun DataKaryawan.
```

```text
Bosok! Cithakan karyawan.cithakan mbandhingake 'gaji'
karo tulisan, nanging field 'gaji' ing wangun
DataKaryawan jinisinge utuh. Ndandani: bandhingake karo
wilangan utuh, utawa owahi jinising field-e.
```

Cara memperbaikinya selalu salah satu dari dua: betulkan
nama/tipe di template, atau tambah/ubah field di wangun
data (dan isi field itu di pangolah). Galat yang sama juga
muncul untuk akses field bersarang yang tidak ada,
`kanggo` atas bukan-`dhaptar`, dan variabel rangka yang
belum ada di wangun halaman.

### Mode pangembangan: edit template langsung tetap bisa

Di mode `pangembangan` (bawaan lokal), `cithakan_bertipe`
merender lewat jalur dinamis dari data bertipe yang sama:
wangun diubah framework menjadi data dinamis di belakang
layar, template dibaca ulang dari berkas, jadi mengubah
`.cithakan` langsung terlihat pada permintaan berikutnya
tanpa bangun ulang — persis kebiasaan lama. Saklar
`LARAS_CITHAKAN_DINAMIS=1` memaksa jalur dinamis itu juga di
produksi, untuk membandingkan perilaku. Fungsi render
langsung hasil generate dipakai mode `produksi` sesudah
`jowo laras bangun`/`mlaku`/`priksa` berikutnya. Pemeriksaan
field/tipe penuh terjadi saat bangun; selama
pangembangan, template yang menyebut variabel tak dikenal
menjawab galat pengembangan seperti jalur dinamis lama.

### Kapan fallback JSON lama dipakai

API lama `laras.cithakan(klien, p, 200, "kaca.cithakan",
data_json)` dan `laras.cithakan_render(...)` **tetap ada**
sebagai fallback kompatibilitas. Pakai hanya bila datanya
memang dinamis dan tidak bisa dinyatakan sebagai wangun:
kunci yang baru diketahui saat jalan, data dari sumber
luar yang bentuknya berubah-ubah, atau halaman lama yang
belum dimigrasi. Untuk halaman baru dan halaman yang
bentuk datanya kamu kenal, pakai `cithakan_bertipe` supaya
salah nama/tipe ketahuan saat bangun. Data yang memang
kontrak JSON — API JSON, props props halaman, data tulis
validasi/model — tetap JSON dan tidak perlu dipaksa
bertipe; contoh resmi menandai bagian-bagian itu dengan
komentar. Template yang tidak aman dikompile (bab 18)
tetap fallback dinamis dan dicatat, apa pun API datanya.

### Keamanan: escaping dan CSRF tidak berubah

- **Escaping**: setiap `{{ ... }}` diloloskan menurut
  konteks HTML yang ditentukan saat kompile (isi, atribut,
  alamat), sama seperti mesin dinamis. Nilai field tulisan
  dari pengguna, pitakon dalan, atau basis data tidak bisa
  menyuntikkan HTML/script. Mentah `{{{ }}}` hanya di
  tempat yang sudah sah sebelumnya dan tetap tanggung
  jawabmu: jangan pakai untuk data pengguna.
- **CSRF**: `{% csrf %}` diisi tandha per permintaan saat
  render, tidak ikut terkompile atau ter-cache. Formulir
  POST tetap wajib memuatnya dan framework tetap menolak
  tandha yang hilang/salah, termasuk sesudah halaman
  berpindah ke data bertipe.
- Sesi, `sapa`, flash galat/isian lawas, dan kebijakan
  peran rute tidak berubah oleh data bertipe; wangun data
  hanya mengganti cara halaman menerima datanya. Tetap
  jangan taruh rahasia di wangun data halaman publik:
  field apa pun yang kamu tampilkan di template publik
  terlihat tamu.

## Bab tambahan v0.31.0: optimasi di balik layar

Versi 0.31.0 tidak menambah API baru untuk kamu pelajari.
Yang berubah adalah cara kerja di balik layar supaya halaman
yang sama dilayani lebih hemat tenaga:

- **Lingkungan dibaca sekali.** Nilai seperti `LARAS_MODE`
  sekarang dibaca sekali lalu diingat selama proses hidup,
  bukan dicari ulang pada setiap permintaan. Artinya:
  mengubah variabel lingkungan sesudah server berjalan tidak
  lagi mengubah perilaku server yang sedang jalan; mulai
  ulang server supaya nilai baru dipakai. Ini memang cara
  kerja server pada umumnya.
- **Metadata diingat.** Keterangan rute dan template yang
  tidak berubah antarpermintaan sekarang diingat (memo),
  jadi framework tidak mengulang pekerjaan yang sama.
- **Konteks permintaan lebih ringan.** Data pendamping tiap
  permintaan dibuat seperlunya saja.
- **Database lebih hemat.** Pemeriksaan berkas database
  tidak lagi dilakukan pada setiap peminjaman koneksi,
  melainkan berkala (paling lambat tiap 32 peminjaman), dan
  identitas koneksi serta statement yang sudah disiapkan
  diingat. Dampak yang mungkin terlihat: berkas database
  yang diganti dari luar proses bisa terlambat terdeteksi
  sampai pemeriksaan berkala berikutnya; untuk pemakaian
  normal lewat aplikasi sendiri tidak ada bedanya.
- **Inti Jowo ikut dioptimasi** (Laras tetap hanya
  framework): pool fiber, pelolosan HTML, penggabungan
  tulisan, dan pecahan dibuat lebih hemat.

Kode Laras yang sudah jalan di v0.30.0 tidak perlu diubah.
Angka benchmark resmi v0.31.0 ada di catatan rilis
catatan rilis versi itu; bab ini sengaja tidak mengklaim
angka supaya tidak ada janji kecepatan tanpa bukti ukur.

## Bab tambahan v0.32.0: optimasi dalan panas lanjutan

Versi 0.32.0 juga tidak menambah API baru untuk kamu
pelajari; kode Laras/Jowo v0.31.0 jalan tanpa diubah.
Yang dihemat kali ini, semuanya di balik layar:

- **Render template bertipe lebih hemat.** Angka kecil
  yang sering tampil di template diingat tulisannya,
  pelolosan HTML dan pemeriksaan alamat tautan dipindai
  sekali, dan generator template menggabungkan potongan
  teks yang berurutan menjadi satu rangkaian append.
  Escaping XSS, CSRF, sesi, flash, dan otorisasi tetap
  persis seperti sebelumnya.
- **Database lebih hemat.** Tabel simbol SQLite dibaca
  sekali, sel teks diperiksa dalam satu pindai, dan pid
  proses diingat runtime (diperbarui otomatis di anak
  sesudah cabang worker, jadi anak tidak pernah memakai
  sambungan database induk). Query tetap berparameter.
- **Inti Jowo ikut dioptimasi** (Laras tetap hanya
  framework): alokasi, dhaptar, peta, pola kode mesin,
  dan timer fiber diperiksa per batch, bukan per ganti
  fiber.

Satu perubahan semantik kecil yang disengaja: perubahan
berkas kahanan dari proses lain bisa terlihat paling
telat 15 panggilan gerbang sesudah jendela satu detik
berakhir (sebelumnya sekitar satu detik); pendaftaran
dari proses sendiri tetap langsung terlihat.

Angka ukur Jowo sendiri pada v0.32.0 (VM loopback, bukan
HP, median 3 putaran): template Laras 17.233 permintaan per
detik. Rincian pengukuran tiap rilis ada di catatan
rilisnya.
