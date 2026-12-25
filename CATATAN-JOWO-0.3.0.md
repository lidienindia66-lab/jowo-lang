# Catatan rilis Jowo v0.3.0 — Tahap 1A lepas Rust

> **Ringkasan (historis):** Catatan rilis **Jowo v0.3.0** (18 Desember
> 2026), Tahap 1A lepas Rust. Isi utama: backend asli pertama
> (`--backend=asli`) yang menulis ELF Linux x86_64/aarch64 sendiri untuk
> subset inti tanpa `rustc`, plus API `layanan` portabel (kriptografi,
> WebSocket, klien HTTP aman, OAuth2; Linux saja). Status/batas: bukti
> VM/qemu/Wine; HP Redmi A5, PC, dan penyedia OAuth2 sungguhan
> belum terbukti; backend bawaan tetap `--backend=rust`.

18 Desember 2026. Rilis penuh sesudah Jowo v0.2.2 (patch Windows +
source saja) dan v0.2.1/v0.2.0; paket lama tidak ditimpa dan jangan
dicampur binari/`pustaka/` antarversi — `jowo`/`jowo.exe` dan folder
`pustaka/` wajib satu versi. Sintaks dan kata kunci tidak berubah;
program lama tetap jalan dengan backend bawaan.

Dua hal baru, dan batasnya dinyatakan di muka:

1. **Backend asli Tahap 1** (`--backend=asli`): subset inti Linux
   x86_64/aarch64 dikompile menjadi ELF yang ditulis kompiler Jowo
   sendiri, tanpa memanggil `rustc`, `cc`, `as`, atau `ld`.
2. **API layanan portabel** di modul yang sama `nganggo layanan`:
   kriptografi, WebSocket klien/biner, klien HTTP aman, dan klien
   OAuth2 — Linux saja pada rilis ini.

**Backend bawaan tetap `--backend=rust`** dan tetap satu-satunya yang
mendukung semua fitur. Kompiler Jowo sendiri masih ditulis Rust;
v0.3.0 adalah Tahap 1A dari `RENCANA-LEPAS-RUST.md`, **bukan** lepas
Rust utuh dan bukan self-hosting.

## Backend asli (`--backend=asli`)

```sh
jowo halo.jowo -o halo --backend=asli
jowo halo.jowo -o halo --backend=asli --target aarch64-unknown-linux-gnu
jowo --backend=asli halo.jowo [argumen...]
jowo bangun --backend=asli
```

`backend = asli` di `jowo.proyek` juga boleh; bendera `--backend`
mengalahkan berkas proyek. Hansip tetap gerbang sebelum backend apa
pun: kode ditolak mendapat `Bosok! Kode mu bosok!` dan tidak ada
binari yang dibuat, di kedua backend.

- Target hanya Linux x86_64 dan aarch64 (termasuk kompile silang
  aarch64 dari x86_64). Windows, macOS, Android, arsitektur lain,
  `--rust` digabung `--backend=asli`, dan `--ikon` ditolak jelas —
  tidak pernah jatuh diam-diam ke backend rust. Di Windows
  `--backend=asli` juga ditolak jelas; backend asli hanya Linux.
- ELF64 ditulis sendiri (non-PIE, W^X, tanpa timestamp/jalur mesin:
  kompile dua kali byte identik), hanya syscall Linux, tanpa
  glibc/musl runtime. Runtime-nya ditulis dalam subset Jowo sendiri
  dan dikompile backend ini juga; tidak ada blob hasil rustc.
- Subset yang lulus: bahasa inti (`utuh`, `pecahan`, `kabeneran`,
  `tulisan`, `dhaptar`, `peta`, `gandhengan`, `wangun`/cara,
  `watak`/`nglakoni`, `pamilih`/`cocogake`, `asil`/`mbokmenawa`/`?`,
  generik monomorf, cekelan, modul berkas lokal, `jembar`, silihan
  `&`/`&owah`), builtin inti termasuk berkas/bita, dan contoh inti
  yang ada (`halo`, `fondasi`, `fungsi`, `daftar`, `cocogake`,
  `kondisi`, `loop`, `pinjam`). Rincian persis di
  `ABI-BACKEND-ASLI.md`.
- Ditolak jelas (pesan menyebut backend asli dan menyarankan
  `--backend=rust`): `gui`, `webkit`, `webview2`, `layanan`,
  bebarengan/async, extension native lain (web/socket/HTTP, data,
  media, proses, json/tanggal/unicode extension), `dinamis`, blok
  `njero`, dan builtin di luar daftar inti. Mengimpor pustaka baku
  saja tidak ditolak; hanya panggilan yang mencapai extension native
  yang ditolak.
- Beda jujur dari backend rust: pesan galat runtime bahasa Jawa
  sendiri + kode keluar 101 (bukan panic Rust), urutan `peta`
  urutan sisip, binari non-PIE, siklus refcount bocor (tidak pernah
  penunjuk menggantung), belum ada penjaga tumpukan.
- Bukti: korpus diferensial `uji/backend_asli_e2e.py` di VM
  (program sama backend rust vs asli dibandingkan stdout/kode
  keluar/berkas; kompile asli dengan PATH berisi wrapper jebakan
  rustc/cc/gcc/clang/as/ld; aarch64 lewat qemu-aarch64). **HP Redmi
  A5 sungguhan belum membuktikan backend asli** — itu gerbang
  tersisa Tahap 1; skrip `uji-backend-asli-jowo-0.3.0.sh` satu
  perintah disiapkan untuk uji itu (juga ikut di `piranti/` paket).

## API layanan portabel (Linux)

Di modul ringkas yang sama, `nganggo layanan` (101 deklarasi `njero`:
47 lama HTTPS/SQLite/WebSocket teks/multipart/sesi/CSRF/sandi/
PostgreSQL yang tidak berubah + 54 baru). Nama/tipe/bentuk data tidak
mengikat Rust/OpenSSL. Backend saat ini Linux native memakai OpenSSL
dan libargon2 sistem lewat FFI; tidak ada kriptografi buatan tangan
dan tidak ada crate eksternal. Prasyarat sama seperti layanan lama:
`libssl3 libsqlite3-0 libargon2-1` (Ubuntu/Debian), program tidak
statis. Byte di API baru ditulis tulisan base64url tanpa padding
(hash/HMAC heksa kecil). Rincian persis di
`LAYANAN-KRIPTO-WEBSOCKET-OAUTH2.md`.

- **Kripto**: acak aman, base64url/heksa ketat, jembatan berkas
  biner, SHA-256/512, HMAC-SHA256, banding waktu-tetap, kunci acak,
  AES-256-GCM berversi `jowo1.` (nonce selalu dari runtime, konteks
  AAD opsional), kunci dari sandi Argon2id. Contoh
  `contoh/kriptografi/utama.jowo`.
- **WebSocket**: server biner/ping/tutup berkode baru; klien baru
  `ws://` loopback dan `wss://` TLS terverifikasi (teks/biner/ping/
  tutup, fragmentasi digabung, mask selalu baru). Belum ada
  permessage-deflate, subprotocol pilihan, header khusus handshake,
  sambung ulang otomatis. Contoh `contoh/websocket_klien/utama.jowo`.
- **Klien HTTP aman**: GET/POST/PUT/PATCH/DELETE/HEAD, https
  (http hanya loopback), TLS ≥1.2 verifikasi CA sistem + nama host +
  SNI selalu hidup tanpa pilihan mematikannya, redirect tidak
  diikuti. CA tambahan hanya dari `JOWO_BERKAS_CA` operator.
- **OAuth2 klien**: Authorization Code + PKCE S256, Device Flow,
  Client Credentials, refresh, cabut (RFC 7009), userinfo, discovery
  OIDC, state/nonce. Semua titik https (http hanya loopback),
  rahasia/token tidak pernah ditulis ke catatan/pesan galat.
  Contoh `contoh/oauth2/utama.jowo` (pengaturan dari lingkungan,
  tanpa rahasia tertanam, token tidak dicetak).
- **JWT/`id_token` sengaja belum ada API-nya.** Verifikasi tanda
  tangan JWK belum terbukti, jadi tidak ada yang pura-pura memeriksa
  dan tidak ada penerimaan `alg=none`; pakai `oauth2_info_panganggo`
  lewat https. Belum ada juga `client_secret_basic`/private-key JWT,
  PAR, DPoP, mTLS, dan penyimpanan token otomatis.
- **Windows belum didukung** untuk seluruh `layanan` (termasuk API
  baru): kompile target Windows ditolak jelas. Karena itu contoh
  `kriptografi`, `oauth2`, dan `websocket_klien` **tidak** masuk zip
  Windows — bukan stub yang tampak bisa jalan; ketiganya ada di
  paket Linux/source/.deb. Backend BCrypt/WinHTTP belum dibuat.
- Bukti: `uji/layanan_portabel_e2e.py` di VM Linux x86_64 (mock
  OAuth2 lokal HTTP loopback + HTTPS CA lokal, vektor kripto,
  WebSocket ws/wss; bukan penyedia OAuth sungguhan). **HP ARM64
  belum diuji untuk API baru ini.**

## Yang tidak berubah

- `gui` 158 API, Win32 jalan 123/158 (35 sisa gagal jelas);
  `webkit` 62, `webview2` 20. Editor yang sama Linux/Windows,
  `halo_windows.exe` siap klik dan dialog Indonesia bila WebView2
  Runtime tidak ada (v0.2.1/v0.2.2) tetap.
- Hansip, modul ringkas per kebutuhan (8 modul utama, 27 `.jowo`,
  14 shim `lawas/`), cache gaya CSS, PostgreSQL, hex editor Linux.
- Binari contoh siap pakai tidak butuh Rust dan tidak butuh
  `pustaka/` untuk dijalankan. Mengompile `.jowo` baru dengan backend
  bawaan tetap butuh `rustc` (+gcc/libc6-dev di Linux, toolchain gnu
  di Windows); hanya subset inti Linux yang kini bisa tanpa rustc
  lewat `--backend=asli` yang dipilih sendiri.

## Paket v0.3.0

Pola rilis penuh v0.2.0:

- `jowo-0.3.0.deb` — ARM64 (kompiler musl statis + `pustaka/`,
  editor/hex editor GTK3, contoh Linux termasuk
  `kriptografi`/`oauth2`/`websocket_klien`, tanpa
  `browser_windows`/DLL loader Windows, dokumen termasuk catatan
  ini, `ABI-BACKEND-ASLI.md`, `LAYANAN-KRIPTO-WEBSOCKET-OAUTH2.md`,
  uji HP, uji Tahap 1, uji backend asli).
- `pasang-jowo-0.3.0.sh` — pasang .deb tanpa root; skrip lama
  `pasang-jowo-0.2.0.sh` dan sebelumnya jangan dipakai untuk v0.3.0.
- `jowo-0.3.0-source.zip` — source lengkap, terpisah dari .deb.
- `jowo-windows-amd64-v0.3.0.zip` — `jowo.exe` + `jowo-editor.exe` +
  `pustaka/` satu versi di akar, contoh allowlist Windows (tanpa
  contoh layanan Linux di atas), `binari/` berisi `halo.exe`
  (konsol), `halo_windows.exe` (siap klik), `gui_jowo.exe`,
  `browser_windows.exe` + loader/lisensinya.
- `jowo-linux-x86_64-v0.3.0.zip`, `jowo-aarch64-v0.3.0.zip` —
  sumber lengkap + `jowo` + `binari/` contoh terkompile kompiler
  baru (termasuk `kriptografi` di x86_64).
- `jowo-0.3.0-SHA256SUMS.txt` di samping paket; skrip uji
  `uji-backend-asli-jowo-0.3.0.sh` dan `uji-tahap1-jowo-0.3.0.sh`
  satu perintah untuk HP.

## Batas dan bukti

Bukti v0.3.0 adalah VM (x86_64 native, aarch64 lewat qemu-aarch64,
Windows lewat cross-compile + Wine), sesuai laporan rilisnya.
Belum terbukti: HP Redmi A5 sungguhan (termasuk backend asli dan API
layanan baru di ARM64), PC Windows sungguhan, WebView2
Runtime/situs sungguhan, penyedia OAuth2 sungguhan, kompile di dalam
Windows. Batas lama yang tetap: Win32 sisa 35 gagal jelas, `layanan`
Windows belum ada, hex editor Linux, HTTP `web` hanya lokal/proxy
tepercaya. Sisa jalan lepas Rust (FFI C-ABI, pustaka pindah per
modul, kompiler ditulis Jowo + bootstrap identik, paritas
GUI/web/data/Windows, optimasi) di `RENCANA-LEPAS-RUST.md`.
