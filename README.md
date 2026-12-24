Jowo — bahasa pemrograman berbahasa Jawa
Jowo, ditempa kaya wojo (Jowo, ditempa seperti baja).

Jowo adalah bahasa pemrograman yang kata kuncinya memakai bahasa Jawa. Program ditulis dalam berkas .jowo, lalu dikompile menjadi program yang bisa dijalankan (binari) di Linux dan Windows.

Contoh program Jowo paling sederhana:

nulis "Sugeng rawuh, donya!"
iki jeneng = "Arin"
nulis "Halo,", jeneng
iki a = 10
iki b = 32
nulis "10 + 32 =", a + b
Keluaran program itu:

Sugeng rawuh, donya!
Halo, Arin
10 + 32 = 42
Beberapa kata kunci yang akan sering kamu temui:

Kata kunci	Artinya
nulis	mencetak ke layar
iki	membuat variabel
yen … liyane	jika … selain itu
nalika	selama (perulangan)
kanggo … ing … nganti …	untuk … dalam … sampai …
deklarasi	fungsi
mbalekake	mengembalikan nilai dari fungsi
bener / salah	benar / salah
nganggo	memakai modul
wangun	struktur data buatan sendiri
cocogake	mencocokkan pola
Penjelasan lengkap untuk pemula ada di folder dokumentasi/. README ini adalah pintu masuknya: apa itu Jowo, cara memasang, program pertama, cara mengompile, dan batas-batasnya yang jujur.

Catatan bahasa: penjelasan di dokumentasi memakai bahasa Indonesia supaya mudah dipahami pemula. Sintaks, kata kunci, nama API, contoh kode, dan pesan galat Hansip tetap bahasa Jawa seperti aslinya — itu memang bahasa Jowo-nya.

Hitungan kata khusus Jowo: 21 kata kunci inti yang dipesan lexer, 27 kata kunci resmi dalam spesifikasi, dan seluruhnya 57 kata aktif/kontekstual + 0 cadangan — total 57 kata khusus. Itu bukan 57 kata inti: 30 kata kontekstual tidak dipesan lexer dan hanya bermakna khusus pada posisi sintaksnya. Tujuh belas kata yang dulu cadangan (tetep, publik, modul, makro, bebaya, njaba, ngasilake, coba, gabungan, paket, gawan, ngendi, dhewe, tandha, abstrak, warisan, aman) aktif kontekstual sejak v0.20.0; nama lama sebagai variabel, parameter, perangan, deklarasi, dan panggilan biasa di posisi lain tetap jalan. asinkron dan enteni tidak dihitung karena Jowo memakai bebarengan dan ngenteni. mandheg/terusake tanpa label mengenai perulangan terdalam; dengan tandha label: keduanya bisa menunjuk perulangan berlabel. Contoh aktif ada di contoh/03-kontekstual/, penjelasan satu per satu di dokumentasi/23-tujuh-belas-kata-v0200.md, rincian hitungannya di KAMUS.md §1a dan SPESIFIKASI.md §2.

Status jujur versi v0.30.0
Versi sekarang: Jowo v0.30.0 data template bertipe penuh (handler memberi wangun langsung ke laras.cithakan_bertipe, generator membuat fungsi render akses field langsung tanpa JSON/lookup nama di jalur cepat; laras.model_kabeh_bertipe dari database langsung; API JSON lama fallback berlabel; contoh web contoh-ruang-jowo/ 10 akun + halaman Unduh Jowo; template Laras benchmark 10.740 rps, 49% Laravel Rust (dari 3.844/18% v0.29.0), VM loopback — belum secepat Rust untuk template Laras/database/template inti; rincian CATATAN-JOWO-0.30.0.md). Sebelumnya Jowo v0.29.0 Laras bertipe (template .cithakan dikompile jowo laras bangun/mlaku/priksa menjadi cithakan_kompile.jowo hasil generate — jangan diedit, stub dari jowo laras gawe, didaftarkan cithakan_kompile.ndhaftarake() di inti.jowo scaffold/ contoh; produksi memakai fungsi render langsung tanpa deserialisasi rencana/salin data, pangembangan tetap dinamis edit langsung, template tidak aman konteks/sintaks fallback dinamis tercatat + peringatan, LARAS_CITHAKAN_DINAMIS=1 saklar darurat; global modul privat terbatas jembar dhaptar<T> = []/mbokmenawa<T> = OraAna di modul impor; cache rencana bertipe inti web.cithakan_render_cache_typed + pembantu web.cithakan_kompile_*; definisi model di-cache bertipe, query berparameter bertipe layanan — misalnya takon_panyimpen_typed — bisa tanpa Laras, pemetaan baris bertipe, cap waktu epoch UTC, sumber CRUD tanpa query ganda, eager loading dipotong 900 kunci; perubahan semantik: model_busak mengembalikan baris yang benar-benar kena, PUT sumber tidak ada + data tidak sah menjawab 422 dulu, Takon.isian_typed, pecahan NaN/tanpa wates ditolak jalur bertipe; format/urai pecahan jalur cepat inti di kompiler/runtime.jowo dengan cadangan lama persis. Laras tetap hanya framework di atas inti. Panduan: dokumentasi/27-laras.md bab 18, contoh contoh-laras/. Angka benchmark v0.29.0 belum diukur; jangan klaim secepat Rust/Laravel Rust sebelum benchmark adil inti dan Laras terpisah benar-benar dijalankan). Sebelumnya v0.24.0–v0.28.0 Laras, runtime async inti, dan optimasi handler/struktur data (catatan CATATAN-JOWO-0.24.0.md sampai CATATAN-JOWO-0.29.0.md, bab dokumentasi/27-laras.md dan dokumentasi/28-async-inti.md). Sebelumnya Jowo v0.23.0 mode scripting situs skrip (perintah jowo layani [folder] [--dev|--produksi] [--alamat A] [--port N] [--worker N] [--konfig berkas] [--tanpa-cache] [--priksa]; berkas halaman .jowo langsung menjadi dalan rasa PHP — index.jowo → /, barang/[id].jowo → /barang/:id, ajeg/ statis ETag, _galat/404.jowo/500.jowo khusus; layani.konfig; API nganggo skrip panjaluk/wangsulan/sesi/CSRF/unggahan aman/JSON/mili; cithakan _cithakan/ rangka/komponen/ perulangan dengan {{ }} selalu diloloskan; cache kompile + muat ulang otomatis dev, produksi cache penuh; catatan CATATAN-JOWO-0.23.0.md, bab dokumentasi/26-situs-skrip.md, contoh lengkap contoh-situs-skrip/ — jalankan cd contoh-situs-skrip && jowo layani, buka http://127.0.0.1:8767/, akun demo budi/sandi-contoh; angka suite/beban/paket dan bukti HP/Winlator/PC/internet publik v0.23.0 menyusul verifikasi koordinator, jangan klaim terbukti sebelum diuji; bukan PHP penuh, tidak ada WebSocket di mode skrip, spawn per panjaluk, paling banyak 512 kaca, kode halaman tepercaya bukan sandbox multi-tenant). Sebelumnya Jowo v0.22.0 server publik lanjutan (HTTP/2 h2/h2c, TLS SNI/ALPN/rotasi, ACME HTTP-01/ TLS-ALPN-01, sesi/cache/antrean/wates/lockout/TOTP/reset bersama SQLite WAL/PostgreSQL, WebSocket event heartbeat, statis ETag/Range/pra-kompresi, CORS/CSP/HSTS, proxy tepercaya, Prometheus/readiness/log rotasi; catatan CATATAN-JOWO-0.22.0.md, bab dokumentasi/25-server-publik-lanjutan.md, contoh contoh-server-publik-lanjutan/, deploy deploy/, suite lanjutan 59/59 + tls_acme 38/38 + bersama 57/57 + fondasi 29/29 di VM; HP/Winlator/PC/internet publik/Let's Encrypt produksi v0.22.0 belum terbukti, ACME baru melawan CA uji lokal). Sebelumnya Jowo v0.21.0 fondasi server publik (epoll/nonblocking Linux, worker proses banyak inti SO_REUSEPORT, batas sambungan 1..10000 per worker, DNS/IPv6 nyata, antrean tulis backpressure, berkas statis sendfile, wangsulan mili chunked, mandheg rapi/health/metrik/log tetap; catatan CATATAN-JOWO-0.21.0.md, bab dokumentasi/24-server-publik.md, contoh contoh-server-publik/, suite uji/server_publik_e2e.py + uji/beban_server_publik.py; bukti loopback VM/qemu/Wine, HP/Winlator/PC/internet v0.21.0 belum terbukti; HTTP/2/TLS otomatis/sesi bersama antarproses belum ada). Sebelumnya Jowo v0.20.0 tujuh belas kata kontekstual (57 kata aktif/kontekstual + 0 cadangan). Sebelumnya Jowo v0.19.2 optimasi modulo/pembagian (di atas v0.19.1 performa IDE; para/sisa pambagi konstanta tanpa idiv/sdiv/udiv — pangkat dua bias+geser/mask, lainnya magic multiplication — semantik negatif/trap persis, pambagi variabel jalur aman; frasa Hansip "lagi dienggo"; catatan CATATAN-JOWO-0.19.2.md, suite uji/modulo_konstanta_e2e.py; bukti VM/Wine/qemu, HP/Winlator/PC v0.19.2 belum terbukti). Sebelumnya Jowo v0.19.1 performa IDE (patch di atas v0.19.0 IDE Hitam Perak; JSON jembatan trapan linear, Otomatis cerdas memilih Native langsung di proot/HP atau RAM kecil tanpa memuat WebKit, HTML manual dan native lebih hemat, dialog Bantuan responsif; catatan CATATAN-JOWO-0.19.1.md, suite uji/ide_jowo_0191_e2e.py; pengguna melaporkan IDE v0.19.1 lancar di HP dan kompile tiga target berhasil). Sebelumnya Jowo v0.19.0 IDE Hitam Perak (di atas v0.18.4; bahasa tetap 40 kata aktif/kontekstual + 17 cadangan = 57 kata khusus, mandheg/terusake aktif kontekstual sejak v0.18.4). IDE baru: tampilan utama HTML/CSS lewat trapan (ide-jowo/aset/) + native cadangan GTK3 Linux/Win32 Windows agar tetap jalan di Winlator; mode tampilan Otomatis|HTML/CSS|Native dipilih lewat satu button Tema bersama 5 tema (bawaan Hitam Perak, lalu Teal Baja, Biru Profesional, Terang Bersih, Gelap), pilihan tersimpan dan berlaku sesudah restart; button utama hanya Buka/Simpan/Jalan/ Bangun masing-masing sekali, Bantuan hanya ikon ?, tanpa minimap/menu kuno/button duplikat/AI/Git/Terminal palsu, sidebar Proyek+Struktur dan panel Jalan/Masalah/Hansip bisa disembunyikan (Ctrl+B/Ctrl+J), Ctrl+P. Target Bangun dipilih di dalam IDE — Linux aarch64, Linux x86_64, atau Windows x86_64 — terlihat sebelum Bangun, tersimpan, berlaku HTML+native, nama hasil berakhiran target (program-linux-aarch64, program-linux-x86_64, program-windows-x86_64.exe); Jalan hanya mesin saat ini. Di Windows gui + trapan kini sah berurutan satu putaran pesan (satu waktu); gui + webview2 dan trapan + webview2 tetap ditolak. Target bawaan jowo kompile kini mesin saat ini (host). Aset aset/ dan pustaka/ wajib di samping binari satu versi; mode HTML Linux butuh WebKitGTK, Windows butuh WebView2Loader.dll di samping .exe + WebView2 Runtime, dan HTML tidak jalan di Winlator (dialog bahasa Indonesia lalu native cadangan). Bootstrap gen1=gen2=gen3 identik di VM Linux x86_64; suite IDE baru uji/ide_jowo_0190_e2e.py 52/52 di VM. Bukti v0.19.0 baru VM/Xvfb/Wine/qemu — HP ARM64/Winlator/PC belum terbukti. Catatan rilisnya CATATAN-JOWO-0.19.0.md, bab editornya dokumentasi/17-editor.md), sesudah Jowo v0.18.4 mandheg/terusake kontekstual (mandheg keluar dari perulangan terdalam dan terusake lanjut ke putaran berikutnya, aktif kontekstual sebagai pernyataan tersendiri di dalam perulangan; di luar perulangan, di deklarasi tanpa perulangan, dan di closure keduanya ditolak Hansip dengan pesan Bosok tanpa binari; nama lama variabel/fungsi/tetepan/nilai tetap jalan; label tandha belum aktif. Hitungan kata khusus menjadi 40 aktif/kontekstual + 17 cadangan = 57. Pada v0.18.4 IDE masih IDE Jowo v0.18.2 kaca teal glossy (riwayat; digantikan Hitam Perak v0.19.0 di atas). Catatan rilisnya CATATAN-JOWO-0.18.4.md), sesudah Jowo v0.18.3 contoh 57 kata khusus (patch contoh/dokumentasi/pencatatan kata di atas v0.18.2; bahasa, lexer, parser, Hansip, backend, dan IDE tidak diubah. Folder contoh/ diganti contoh baru 38 kata aktif/kontekstual + 19 kata cadangan belum aktif, komentar contoh bahasa Indonesia dan kode tetap bahasa Jawa. Pada v0.18.3 IDE masih IDE Jowo v0.18.2 kaca teal glossy (riwayat). Catatan rilisnya CATATAN-JOWO-0.18.3.md), sesudah Jowo v0.18.2 perombakan IDE kaca teal glossy (pengguna menilai tema Kaca Perak v0.18.1 kurang bagus dan meminta IDE seperti gambar contohnya: panel kaca gelap teal glossy bersudut membulat garis cyan/perak, header identitas + pencarian Ctrl+P yang benar-benar mencari berkas/perintah/ bantuan, pill Buka/Simpan/Jalan/Bangun/Tema, gaya Glossy/Terang/Gelap tersimpan dengan migrasi aman dari kaca-perak/padhang/peteng, sidebar PROYEK + STRUKTUR deklarasi bisa diklik, breadcrumb, minimap kanan bisa diklik, panel bawah Jalan/Weton/Masalah/Hansip, status bar glossy — tanpa Git/AI/ Terminal palsu. Source IDE kini terstruktur nyata ide-jowo/inti.jowo + tampilan.jowo + src/data.jowo (plus src/kahanan.jowo, src/aksi.jowo, src/logika.jowo) sebagai pola resmi contoh aplikasi Jowo, satu struktur untuk Linux dan Windows. Batasnya jujur: blur dan transparansi sejati tidak ada; Linux gradasi CSS (tembus sebagian hanya dengan compositor), Ubuntu/Debian ARM64 proot di HP buram terbaca, Windows/Winlator warna solid teal/perak bersudut membulat tanpa gradasi. Bahasa, Hansip, dan backend tidak berubah, deklarasi API pustaka tidak bertambah dari v0.18.0; bab editornya dokumentasi/17-editor.md, catatan rilisnya CATATAN-JOWO-0.18.2.md), sesudah Jowo v0.18.1 tema Kaca Perak IDE (patch tampilan editor; digantikan perombakan v0.18.2 di atas), sesudah Jowo v0.18.0 modul trapan lintas platform (modul utama ke-9, 13 deklarasi di pustaka/trapan/utama.jowo, pustaka menjadi 42 berkas .jowo: aplikasi desktop HTML/CSS/JavaScript lokal seperti Tauri, satu kode yang sama persis di Linux di atas GTK3 + WebKitGTK dan di Windows di atas Win32 + Microsoft Edge WebView2, jembatan perintah allowlist window.jowo.timbali/rungokake, validasi dan data tetap di Jowo; contoh uji/fixtures/contoh-lama/absensi_desktop/ pindah dari webkit ke trapan. Prasyaratnya dinyatakan terus terang: Linux butuh WebKitGTK 4.1 dan berat di proot HP, Windows butuh WebView2 Runtime Evergreen terpasang + WebView2Loader.dll di samping .exe dan belum didukung di Winlator, Windows satu jendela trapan per proses sejak v0.18.0, aset masih folder di samping binari/paket belum ditanam ke binari, dan trapan lebih berat RAM daripada gui native yang tetap jadi pilihan ringan terpisah. API webkit 62 dan webview2 20 tidak berubah), sesudah Jowo v0.17.0 Hansip lifetime/MIR, closure/async, drop/interior, dan dead stripping (lifetime bernama 'a dengan elision lama tetap, analisis aliran MIR/CFG, kelas cekelan Fn/FnMut/FnOnce dengan tangkapan eksplisit nyekel(...), async berlifetime dan tembe<'a, T>, BisaBareng di samping BisaKirim, ulir lingkup, drop deterministik watak Pungkasan/pungkasi(x), mutasi interior aman kothak/owah_njero/kunci_waca/tandha_atom, dead stripping runtime yang tidak terjangkau, dalan cepat runtime, dan korpus diferensial terstruktur melawan rustc; program lama tetap jalan, async/ulir/dinamis tetap ditolak jelas di backend asli, dan rilis ini belum setara Rust secara mutlak; sejak v0.15.1 hex editor tidak disertakan dalam paket pengguna — cukup IDE Jowo berikon desktop dan jowo sebagai inti, plus pendamping jowo-ngarep/jowo-rust), sesudah Jowo v0.16.0 optimasi menyeluruh (parse malas runtime/pustaka, memo jinising, rumus puteran akumulator total += i dan total += i % K dengan fallback/trap yang sama, peephole pola multi-op mesin x86_64+aarch64, front-end/Hansip lebih cepat, indeks hash peta dengan layout/urutan tetap, perbaikan double-decref busak kunci heap, dan regresi FFI variadic pecahan32 yang terbukti sudah mempromosikan float→double; sintaks, API, dan diagnostik tidak berubah; sejak v0.15.1 hex editor tidak disertakan dalam paket pengguna — cukup IDE Jowo berikon desktop dan jowo sebagai inti, plus pendamping jowo-ngarep/jowo-rust), sesudah Jowo v0.15.1 patch editor aarch64 (perbaikan SIGBUS editor di Ubuntu aarch64: epilog trampolin callback varian aarch64 salah encoding add sp,sp,#20, seharusnya #80; editor v0.15.1 sudah terbukti jalan lancar di Ubuntu HP pengguna), sesudah Jowo v0.15.0 optimasi kecepatan kompiler (kompile halo 4,0x, Hansip editor 6,1x, rapikake 7,9x, peling 8,6x, cache hit 48x, kompile kompiler sendiri sekitar 4x lebih cepat dari v0.14.0 di VM Linux x86_64; semantik dan API tidak berubah), sesudah v0.14.0 Tahap 4D (CLI, editor, dan alat ditulis Jowo), v0.13.0 Tahap 4C (backend asli ELF/PE ditulis Jowo), v0.12.0 Tahap 4B (Hansip/typeck), v0.11.0 Tahap 4A (front-end), dan v0.10.0 Tahap 3E yang menyelesaikan Tahap 3 pustaka. Tahap 4 kini selesai 4A–4D: CLI utama, REPL, proyek, rapikake, peling, dan ikon ditulis Jowo (delapan berkas baru 6.250 baris; seluruh kompiler/*.jowo kini 22 berkas, 37.022 baris), binari utama jowo/jowo.exe dibangun oleh kompiler Jowo sendiri, dan backend bawaan menjadi backend asli — jalur mandiri tanpa rustc/cc/as/ld. Codegen backend Rust tidak diporting: --backend=rust/--rust adalah mode kompatibilitas eksplisit lewat binari pendamping jowo-rust (kompiler Rust lama, tetap butuh rustc, bukan jalur mandiri), tanpa fallback diam-diam. IDE editor dibangun kompiler Jowo dan tombolnya memanggil CLI Jowo baru. Bootstrap titik tetap gen2=gen3 byte-identik terbukti di VM Linux x86_64. API publik bertambah di v0.18.0 seperti dicatat di CATATAN-JOWO-0.18.0.md dan bab dokumentasi/22-trapan-lintas-platform.md; riwayat v0.17.0 di CATATAN-JOWO-0.17.0.md dengan profilnya di PROFIL-HANSIP-OPTIMASI-0.17.0.md, riwayat v0.16.0 di CATATAN-JOWO-0.16.0.md dan PROFIL-OPTIMASI-0.16.0.md, CATATAN-JOWO-0.15.1.md, dan CATATAN-JOWO-0.15.0.md dengan PROFIL-OPTIMASI-0.15.0.md; peta Tahap 4A–4D di RENCANA-LEPAS-RUST.md dan dokumentasi/kompiler-bootstrap.md.

Hal yang perlu diketahui sebelum memakai:

Jowo adalah kompiler, bukan interpreter. Program .jowo dikompile dulu menjadi binari, baru dijalankan. Menjalankan berkas langsung (jowo halo.jowo) tetap mengompile di belakang layar, lalu hasilnya disimpan di cache supaya berikutnya cepat.
Ada dua backend (mesin kompile):
--backend=asli (bawaan sejak v0.14.0): kompiler menulis binari sendiri (ELF Linux x86_64/aarch64 dan PE32+ Windows x86_64 .exe) tanpa rustc, compiler C, assembler, atau linker. Isinya subset inti bahasa + runtime + FFI + seluruh modul pustaka Tahap 3 (data, sistem, media, web, layanan, gui, webkit di Linux, webview2 di Windows) ditambah trapan di Linux dan Windows sejak v0.18.0. Fitur di luar subset itu — async, ulir, dinamis, dan deklarasi/holder/cara berlifetime bernama — ditolak dengan pesan jelas, tidak diam-diam pindah ke backend rust. Pinjaman elision lama, kelas cekelan FnMut/FnOnce, drop Pungkasan, dan interior kothak/owah_njero jalan di backend asli.
--backend=rust: mode kompatibilitas eksplisit, semua fitur bahasa dan pustaka lewat pendamping jowo-rust + rustc di mesin yang mengompile. Program hasil kompile tidak butuh Rust untuk berjalan.
Kompiler utama Jowo kini ditulis dan dibangun Jowo. Jalur utama — CLI, REPL, proyek, rapikake, peling, ikon, editor, backend asli — lepas dari Rust/rustc, dengan bootstrap gen2=gen3 byte-identik terbukti di VM Linux x86_64. Sisa Rust persisnya mode kompatibilitas --backend=rust lewat jowo-rust (source Rust masih ikut paket source); bootstrap aarch64/Windows/HP belum terbukti. Peta jalannya ada di RENCANA-LEPAS-RUST.md.
Modul layanan (kriptografi, WebSocket, OAuth2, SQLite, PostgreSQL) jalan di backend asli Linux dan Windows sejak v0.9.0 Tahap 3D (subset Windows: kripto BCrypt, SQLite sqlite3.dll, ws/wss, HTTP/HTTPS aman, OAuth2; Argon2id dan PostgreSQL Windows ditolak jelas). Backend Rust layanan tetap Linux saja.
GUI dan browser backend asli kini penuh. Di Linux, backend asli mendukung nganggo gui GTK3 (158 API) dan nganggo webkit WebKitGTK (62 API) tanpa rustc. Di Windows, backend asli mendukung nganggo gui Win32 158 API — termasuk 35 API yang di backend Rust Windows gagal jelas — dan nganggo webview2 (20 API, butuh Microsoft Edge WebView2 Runtime; loader disalin di samping .exe). Backend Rust tidak berubah: GTK3 158 API di Linux, Win32 123 dari 158 API di Windows dengan 35 gagal jelas, WebKit Linux, WebView2 Windows. webkit di Windows ditolak mengarah webview2, webview2 di Linux ditolak mengarah webkit, dan gui + webview2 ditolak. Sejak v0.18.0 aplikasi desktop HTML/CSS/JS lintas platform memakai nganggo trapan (13 API, satu kode Linux/Windows; Linux WebKitGTK 4.1, Windows WebView2 Runtime + loader di samping .exe, belum di Winlator, berat di proot, Windows satu jendela per proses, aset folder belum ditanam); sejak v0.19.0 gui + trapan boleh di Windows hanya berurutan (satu putaran pesan pada satu waktu; coba HTML dulu, gagal lalu native dalam proses yang sama — pola IDE Jowo; mlaku() bersarang ditolak jelas), sedangkan trapan + webview2 tetap ditolak di Windows. Babnya: dokumentasi/22-trapan-lintas-platform.md.
Bukti pengujian: v0.19.0 IDE Hitam Perak: suite uji/ide_jowo_0190_e2e.py 52/52, bootstrap gen1=gen2=gen3 identik, hansip 69/69, contoh kata 276/276, tahap4a 459/459, tahap4b 777/777 (1 dilewati opsional), trapan 96/96 (dilewati 0) di VM Linux x86_64; angka dan batas lengkapnya di CATATAN-JOWO-0.19.0.md. Bukti itu VM/Xvfb/Wine/qemu, bukan HP ARM64/Winlator/PC; yang terbukti di Winlator pengguna adalah kompile IDE v0.18.2 sebelumnya (tampilannya dinilai kuno/duplikat, itulah alasan perombakan v0.19.0). Riwayat v0.18.2 di CATATAN-JOWO-0.18.2.md. Sebelumnya v0.18.0 suite permanen baru uji/trapan_e2e.py beserta regresi dan angka finalnya dicatat koordinator di CATATAN-JOWO-0.18.0.md; bukti VM/qemu/Wine/mock bukan bukti HP ARM64, Winlator, atau PC Windows sungguhan, dan trapan Windows memang tidak jalan di Winlator (tidak ada WebView2 Runtime). Riwayat: v0.17.0 lima suite permanen baru uji/lifetime_mir_e2e.py, uji/closure_async_send_sync_e2e.py, uji/drop_interior_e2e.py, uji/optimasi_runtime_017_e2e.py, dan uji/diferensial_rustc_e2e.py (terdaftar di uji/kabeh.py; lifetime/MIR, kelas cekelan dan tangkapan eksplisit, async lifetime/BisaBareng/ulir lingkup, drop/interior, dead stripping dan dalan cepat runtime, korpus diferensial Hansip melawan rustc mode cepat bawaan; suite optimasi runtime dan diferensial diarahkan ke binari Jowo backend asli yang dibangun kabeh.py, lifetime/closure/drop memakai oracle sebagai binari utama plus binari Jowo asli sebagai JOWO_NGAREP), dan angka spesialis di VM (halo x86_64 74.144 menjadi 12.560 bita, editor 798.440 menjadi 704.232 bita, kompile halo 103,8 menjadi 25,2 ms, tulisan 949,9 menjadi 70,0 ms, peta 285,5 menjadi 155,5 ms, alokasi 439,1 menjadi 119,5 ms, cekelan 213,9 menjadi 139,1 ms, fib 87,3 menjadi 76,1 ms melawan Rust tangan 28,1 ms, loop umum datar — belum setara Rust mutlak, sesi baseline dan hasil berbeda); v0.16.0 empat suite permanen optimasi uji/optimasi_kompiler_e2e.py, uji/optimasi_mesin_e2e.py, uji/optimasi_ngarep_e2e.py, dan uji/optimasi_peta_e2e.py (terdaftar di uji/kabeh.py; parse malas, rumus puteran, peephole, indeks hash peta, double-decref busak, FFI variadic pecahan32, determinisme, ukuran halo tidak membengkak dari v0.15.1), bootstrap gen2=gen3 byte-identik di VM Linux x86_64, dan angka koordinator di VM terbebani (kompile halo gen2 0,296 detik melawan v0.15.1 2,122 detik sesi sama dan oracle Rust 0,123 detik — masih sekitar 2,4x oracle, bukan klaim sebanding Rust mutlak; halo x86_64 74.144 melawan 86.432 bita, editor 798.440 melawan 974.568 bita); v0.15.1 regresi trampolin aarch64 uji/aarch64_trampolin_e2e.py (wit berkas GUI aarch64 di qemu/Xvfb; editor v0.15.1 sudah terbukti terbuka dan jalan lancar di Ubuntu HP pengguna), v0.15.0 suite permanen optimasi uji/tahap5_e2e.py (semantik literal COW/bit/trap/cache/ rapikake tidak berubah) dan v0.14.0 Tahap 4D suite permanen uji/tahap4d_e2e.py (terdaftar di uji/kabeh.py) menguji CLI utama Jowo melawan oracle Rust (jalan/-c/stdin/REPL/ proyek/Hansip Bosok/rapikake/peling/ikon/target/cache/ delegasi jowo-rust/kompatibilitas priksa/kompile), PATH jebakan rustc/cargo/cc/gcc/clang/as/ld bersih, dan bootstrap gen2=gen3 byte-identik di VM Linux x86_64. Diferensial pekerja: rapikake/peling korpus 95 berkas cocok persis 95/95 dan idempoten; ikon/proyek 105/105; primitif sistem identik backend asli Linux dan backend Rust, aarch64 qemu, PE Wine. Bukti v0.17.0 baru di VM/Wine/qemu; HP ARM64, Winlator, dan PC Windows untuk v0.17.0 belum terbukti (begitu juga v0.16.0). Bukti tahap sebelumnya: 4C suite 50/50, 4B 771/771, 4A 453/453; v0.10.0 Tahap 3E 23/23 di VM/Xvfb/Wine.
Paket v0.5.0 jangan dipakai lagi untuk FFI DLL pengguna di Windows (bug galat 87), dan paket v0.5.1 jangan dipakai lagi untuk sistem.lakokake backend asli (bug satuan milidetik). Paket rilis v0.19.0 pola v0.15.1 tanpa hex editor (lihat tabel paket di bawah); paket/skrip v0.18.4 dan lebih lama jangan dipakai untuk v0.19.0, dan editor v0.15.0 aarch64 jangan dipakai lagi.

Paket rilis v0.19.0
Paket penuh v0.19.0 pola v0.15.1 tanpa hex editor: permukaan pengguna adalah IDE Jowo berikon desktop dan binari utama jowo/jowo.exe hasil kompiler Jowo sebagai inti; pendamping jowo-ngarep (kompatibilitas priksa/kompile) dan jowo-rust (mode kompatibilitas --backend=rust, tetap butuh rustc) tetap ikut dan bukan permukaan utama. Source kompiler/*.jowo (22 berkas) di zip Linux/aarch64/source. .deb dan source terpisah menjadi dua berkas tersendiri dan zip memuat versi pada namanya. Paket/skrip v0.18.4 dan lebih lama jangan dipakai untuk v0.19.0. Folder aset/ IDE wajib ikut di samping binari editor (aset HTML belum ditanam ke binari).

Berkas	Untuk apa
jowo-0.19.0.deb	Linux ARM64 (HP Android dengan Ubuntu/Debian ARM64)
pasang-jowo-0.19.0.sh	Memasang .deb di atas tanpa root
uji-jowo-0.19.0.sh	Menguji pemasangan di HP
jowo-aarch64-v0.19.0.zip	Linux ARM64 bentuk zip (binari + source + contoh)
jowo-linux-x86_64-v0.19.0.zip	Linux x86_64 (PC/laptop Linux)
jowo-windows-amd64-v0.19.0.zip	Windows x86_64 / Winlator (jowo.exe, jowo-rust.exe, jowo-ngarep.exe, jowo-editor.exe, pustaka/, aset/ IDE, WebView2Loader.dll)
jowo-uji-winlator-v0.19.0.zip	Uji satu klik di Winlator (UJI-JOWO.bat)
jowo-0.19.0-source.zip	Source saja, terpisah dari .deb
ide-jowo-source-v0.19.0.zip	Source IDE saja (inti.jowo + tampilan.jowo + src/ + aset/), siap dikompile sendiri; README di dalamnya berisi perintah Ubuntu/Debian aarch64, Windows, dan cross-compile
contoh-jowo-v0.19.0.zip	Contoh 57 kata khusus saja
jowo-0.19.0-SHA256SUMS.txt	Sidik jari SHA-256 semua paket
Aturan penting: binari jowo/jowo.exe dan folder pustaka/ wajib satu versi dan tetap bersama. Jangan mencampur binari versi satu dengan pustaka/ versi lain, dan jangan memakai skrip pemasang versi lama untuk versi baru (tiap skrip pasang-jowo-<versi>.sh hanya untuk .deb versinya sendiri).

Kompiler ditulis Jowo (Tahap 4D)
Front-end (4A), pemeriksa Hansip/typeck (4B), backend asli ELF/PE (4C), dan CLI/REPL/proyek/rapikake/peling/ikon (4D) semuanya ditulis Jowo di kompiler/*.jowo (22 berkas, 37.022 baris). Binari utama jowo adalah hasil kompiler Jowo dengan backend asli sebagai bawaan; jowo-ngarep tetap ada untuk priksa/kompile (juga subperintah jowo priksa/jowo kompile, kode keluar 0/1/2), dan jowo-rust adalah pendamping kompatibilitas --backend=rust.

Bootstrap titik tetap terbukti di VM Linux x86_64: generasi 1 (hasil backend asli Rust) mengompile kompiler/utama.jowo menjadi generasi 2; generasi 2 mengompile source yang sama menjadi generasi 3 yang byte-identik dengan generasi 2. Itu gerbang stage2=stage3 untuk binari utama; bootstrap aarch64/Windows/HP belum terbukti.

Cara memakai pendamping:

jowo-ngarep priksa <berkas.jowo> [--ringkes|--ast|--token] [--siji-berkas] [--sintaks]
jowo-ngarep kompile <berkas.jowo> [-o <metu>] [--target <target>] [--ikon <ikon.png>]
jowo-ngarep --help
jowo-ngarep --version
priksa memeriksa penuh dan menampilkan ringkasan AST deterministik; --sintaks front-end saja; --siji-berkas lex+parse satu berkas.
kompile memeriksa lalu backend Jowo menulis binari sendiri; tanpa --target targetnya mesin saat ini (host) sejak v0.19.0 (Linux aarch64→ELF aarch64, Linux x86_64→ELF x86_64, Windows/Winlator→PE x86_64); --target untuk cross-compile ke linux-aarch64, linux-x86_64, atau windows-x86_64; --ikon resource ikon PE.
--version melaporkan jowo-ngarep 0.19.0 — kompiler Jowo ditulis Jowo: front-end + Hansip/typeck + backend ELF/PE + CLI/alat (Tahap 4D).
Kode metu: 0 kasil, 1 kode ditolak Bosok, 2 galat lingkungan/argumen/target/fitur backend.
Cara membangun dari source memakai kompiler yang sudah ada (jowo dan pustaka/ satu versi bersama), tanpa rustc:

jowo -o jowo-anyar kompiler/utama.jowo
jowo -o jowo-ngarep kompiler/ngarep.jowo
./jowo-anyar --version
./jowo-ngarep priksa uji/fixtures/contoh-lama/halo.jowo
./jowo-ngarep kompile uji/fixtures/contoh-lama/halo.jowo -o halo
./halo
Benchmark VM jujur dicatat di CATATAN-JOWO-0.14.0.md: kompiler Jowo jauh lebih lambat dari Rust; Tahap 4 mengejar kebenaran, paritas, dan bootstrap dulu, bukan kecepatan. Bukti 4D baru di VM/Wine/qemu; HP ARM64/Winlator/PC Windows v0.14.0 belum terbukti. Bab belajarnya: dokumentasi/kompiler-bootstrap.md.

Memasang di HP (Linux ARM64, tanpa root)
Cara ini untuk HP Android yang menjalankan Ubuntu/Debian ARM64 (misalnya lewat Andronix/proot), termasuk yang sudo-nya bukan root sungguhan.

Langkah 1 — siapkan berkasnya
Letakkan dua berkas ini di HP, misalnya di folder unduhan Linux kamu: jowo-0.19.0.deb dan pasang-jowo-0.19.0.sh. Skrip akan mencari .deb itu sendiri di folder skrip, folder kerja, ~/Desktop, ~/Downloads, atau ~/ — kamu tidak perlu mengisi jalur apa pun.

Langkah 2 — jalankan skrip pemasang
Tujuan: memasang Jowo ke ~/.local/jowo tanpa root dan tanpa menyentuh /usr.

bash pasang-jowo-0.19.0.sh
Yang dilakukan skrip: memeriksa versi dan arsitektur .deb sebelum mengubah apa pun, mengekstraknya, membuat perintah jowo, jowo-editor di ~/.local/bin, menulis launcher .desktop, lalu memeriksa jowo --version. Pemasangan Jowo lama dicadangkan, tidak dihapus. Data pengguna (termasuk data kasir) tidak disentuh.

Hasil yang diharapkan: skrip selesai tanpa tulisan GAGAL, dan di akhir versi Jowo terbaca. Editor butuh glibc ≥ 2.39 dan GTK3 untuk native cadangan; mode HTML/CSS juga butuh WebKitGTK 4.1 dan folder aset/ di samping binari editor (tanpa WebKitGTK, dialog bahasa Indonesia lalu native dibuka; mode Native bisa dipilih lewat button Tema). Bila GTK3 belum ada, skrip hanya memberi peringatan dan pemasangan kompiler tetap diteruskan — kompiler dan backend asli tetap jalan, editornya saja yang belum bisa dibuka.

Langkah 3 — periksa versi
jowo --version
Hasil yang diharapkan:

jowo 0.19.0 — basa pamrograman Jowo
Kalau muncul jowo: command not found, folder ~/.local/bin belum masuk PATH terminalmu. Tutup lalu buka lagi terminalnya; bila masih belum, jalankan sekali perintah ini lalu ulangi jowo --version:

export PATH="$HOME/.local/bin:$PATH"
Langkah 4 (disarankan) — uji pemasangan
bash uji-jowo-0.19.0.sh
Skrip ini menguji subset inti backend asli tanpa rustc, FFI, runtime, dan socket. Ia tidak memasang apa pun dan tidak menyentuh data kasir. Hasil yang diharapkan: ringkasan lulus tanpa gagal (satu uji callback GTK boleh dilewati bila tidak ada layar).

Bila kamu punya root sungguhan, cara paket biasanya juga bisa:

sudo apt install ./jowo-0.19.0.deb
Di proot/PocketLinux cara tanpa root di atas yang dipakai, karena sudo di sana bukan root sungguhan.

Memakai di Windows / Winlator
Tidak ada pemasangan. Ekstrak jowo-windows-amd64-v0.19.0.zip, lalu di folder hasil ekstrak ada jowo.exe, jowo-editor.exe, folder pustaka/, dan folder aset/ IDE bersama-sama. Semuanya wajib tetap bersama — begitu editor menemukan kompiler dan pustakanya tanpa pengaturan apa pun.

Di PowerShell atau terminal Winlator, dari folder hasil ekstrak:

.\jowo.exe --version
.\jowo.exe hansip contoh\01-inti\01-nulis-iki.jowo
.\jowo-editor.exe contoh\01-inti\01-nulis-iki.jowo
.\binari\halo_windows.exe
.\binari\gui_jowo.exe
Penjelasan satu per satu:

.\jowo.exe --version — memeriksa versi. Hasil yang diharapkan: jowo 0.19.0 — basa pamrograman Jowo.
.\jowo.exe hansip contoh\01-inti\01-nulis-iki.jowo — Hansip memeriksa kode tanpa mengompile. Hasil yang diharapkan diawali Hansip: aman.
.\jowo-editor.exe contoh\01-inti\01-nulis-iki.jowo — membuka editor dengan berkas contoh. IDE Hitam Perak v0.19.0: tampilan utama HTML/CSS + native cadangan, mode Otomatis|HTML/CSS|Native dan 5 tema (bawaan Hitam Perak) dari satu button Tema, tersimpan berlaku sesudah restart, tanpa minimap, target Bangun Linux aarch64/Linux x86_64/Windows x86_64 terlihat+tersimpan dengan nama hasil berakhiran target, Jalan hanya mesin saat ini. Di Winlator HTML tidak jalan (tidak ada WebView2 Runtime): dialog bahasa Indonesia lalu native Win32 dibuka; folder aset/ wajib di samping jowo-editor.exe. Bangun dan Jalan memakai backend asli, tidak butuh rustc, termasuk program GUI. Jendela konsol pendamping ikut terbuka supaya keluaran dan galat terlihat (bab dokumentasi/17-editor.md).
.\binari\halo_windows.exe — contoh GUI siap klik: hasil program halo tampil di jendela dan menunggu sampai ditutup.
.\binari\gui_jowo.exe — contoh GUI yang lebih besar.
Penting soal program konsol: binari\halo.exe adalah program konsol. Bila diklik dua kali, jendelanya langsung tutup begitu program selesai — itu bukan crash, keluarannya memang sudah selesai dicetak. Jalankan program konsol dari terminal supaya keluarannya bisa dibaca, atau pakai contoh GUI seperti halo_windows.exe untuk diklik.

Untuk menguji kompile backend asli di Winlator satu klik, ekstrak jowo-uji-winlator-v0.19.0.zip lalu jalankan UJI-JOWO.bat. Ia mengompile contoh (termasuk FFI sqlite3.dll di samping .exe hasil kompile), menjalankannya, dan menulis hasil ke hasil\HASIL-UJI.txt berisi HASIL: LULUS atau kegagalannya.

Browser contoh Windows (binari\browser_windows.exe) butuh Microsoft Edge WebView2 Evergreen Runtime terpasang di Windows sungguhan dan belum didukung di Winlator. Bila Runtime tidak ada, ia menampilkan dialog bahasa Indonesia yang menjelaskan kebutuhannya, bukan hilang diam-diam. Hal yang sama berlaku untuk aplikasi trapan Windows (misalnya contoh uji/fixtures/contoh-lama/absensi_desktop/ hasil kompile .exe): di Winlator ia berhenti dengan dialog penjelasan, bukan crash; di HP, GUI native nganggo gui yang ringan dan terbukti jalan.

Program pertama
Buat berkas bernama halo.jowo dengan isi persis seperti ini:

nulis "Sugeng rawuh, donya!"
iki jeneng = "jowo"
nulis "Halo,", jeneng
iki a = 10
iki b = 32
nulis "10 + 32 =", a + b
Penjelasan baris penting:

nulis "Sugeng rawuh, donya!" — mencetak tulisan ke layar, lalu pindah baris.
iki jeneng = "Arin" — membuat variabel jeneng berisi tulisan "Arin".
nulis "Halo,", jeneng — mencetak dua nilai dipisah spasi: Halo, Arin.
a + b — menjumlahkan dua bilangan bulat: 42.
Menjalankan langsung (backend asli, tanpa rustc)
Tujuan: menjalankan program subset inti tanpa memasang Rust.

jowo --backend=asli halo.jowo
Di Windows/Winlator:

.\jowo.exe --backend=asli halo.jowo
Hasil yang diharapkan:

Sugeng rawuh, donya!
Halo, Arin
10 + 32 = 42
Arti flag: --backend=asli memilih backend asli (kompiler menulis binari sendiri). Tanpa flag itu, backend bawaannya rust, yang butuh rustc di mesin pengompile.

Menjalankan langsung (backend rust, semua fitur)
Tujuan: menjalankan program apa pun, termasuk yang memakai modul pustaka penuh, bila rustc tersedia.

jowo halo.jowo
Hasilnya sama seperti di atas. Bedanya di belakang layar: program dikompile lewat rustc lalu di-cache, jadi menjalankan kedua kalinya lebih cepat. Bila rustc tidak ada, perintah ini gagal dengan pesan lingkungan (bukan "Bosok") — pakai --backend=asli untuk subset inti, atau pasang rustc.

Mengompile menjadi binari
Tujuan: membuat program jadi yang bisa dijalankan tanpa kompiler Jowo.

jowo --backend=asli halo.jowo -o halo
./halo
Hasil yang diharapkan: baris pertama mencetak jowo: 'halo.jowo' -> binari 'halo', lalu ./halo mencetak tiga baris keluaran program. Arti flag: -o halo artinya binari hasil kompile diberi nama halo.

Di Windows, -o halo menjadi halo.exe:

.\jowo.exe --backend=asli halo.jowo -o halo
.\halo.exe
Dari Linux kamu juga bisa membuat .exe Windows (cross-compile) tanpa rustc:

jowo --backend=asli --target x86_64-pc-windows-gnu halo.jowo -o halo
Hasilnya berkas halo.exe (PE32+ x86_64). Arti flag: --target x86_64-pc-windows-gnu memilih target Windows. Target backend asli yang didukung: Linux x86_64, Linux aarch64, dan Windows x86_64. Target Windows lain (MSVC, ARM64, 32-bit) ditolak jelas.

Kesalahan umum di program pertama
jowo: command not found — Jowo belum terpasang atau ~/.local/bin belum masuk PATH. Lihat langkah 3 pemasangan.
Pesan diawali Bosok! Kode mu bosok! — Hansip menolak kodemu (sintaks, nama, tipe, atau memori). Baca baris Sebabe: (sebabnya) dan Ndandani: (cara memperbaikinya), perbaiki baris yang ditunjuk tanda ^. Lihat bagian Hansip.
ora bisa maca 'halo.jowo' — berkas tidak ketemu. Kamu mungkin berada di folder lain; periksa dengan ls (Linux) atau dir (Windows), lalu jalankan dari folder berkasnya.
Program konsol diklik lalu langsung hilang (Windows) — itu perilaku normal program konsol. Jalankan dari terminal, atau buat versi GUI-nya.
Backend asli menolak fitur — pesan menyebut fitur di luar subset backend asli (misalnya kebersamaan thread/async, atau webkit di Windows). Itu bukan bug kodemu; pakai backend rust untuk program itu, atau sederhanakan fiturnya.
Hansip: penjaga sebelum kode jadi binari
Hansip adalah pemeriksa Jowo sebelum kompile (pengganti istilah borrow checker). Ia memeriksa sintaks, modul dan impor, nama, tipe, dan memori (kepemilikan dan pinjaman), ditambah peringatan bocor untuk wadah yang terus tumbuh dalam nalika bener tanpa batas keluar. Semua jalan kompile — menjalankan langsung, -c, stdin, proyek, REPL, dan editor — melewati gerbang Hansip yang sama.

Memeriksa tanpa mengompile:

jowo hansip halo.jowo
Hasil yang diharapkan bila kode aman:

Hansip: aman. 'halo.jowo' lolos sintaks, modul, jeneng, jinising, lan memori. Ora ana rustc sing dilakokake lan ora ana binari sing digawe.
Artinya: kode lolos sintaks, modul, nama, tipe, dan memori; tidak ada rustc yang dijalankan dan tidak ada binari yang dibuat. Kode keluar 0.

Bila kode ditolak, kode keluar 1 dan pesannya seperti ini (contoh nyata: yen tanpa titik dua):

Bosok! Kode mu bosok!
Hansip nolak kodene: sintakse salah.
halo.jowo:1:10: galat: dikarepake ':' sawise kahanan (ketemu BarisBaru)
  | yen bener
  |          ^
Sebabe: wangun pranyatan ing tandha ^ ora cocog karo sintaks Jowo, ...
Ndandani: delengen baris ing tandha ^ lan baris sadurunge: ...
Cara membaca pesan Hansip:

Baris berkas:baris:kolom menunjukkan tempat salahnya.
Tanda ^ menunjuk persis posisi yang bermasalah.
Sebabe: menjelaskan sebabnya.
Ndandani: menjelaskan cara memperbaikinya.
Galat lingkungan — berkas hilang, rustc tidak ada, target tidak didukung — bukan "Bosok", karena itu bukan salah kodemu. Peringatan bocor juga bukan galat dan tidak menggagalkan kompile.

Hansip aman bukan berarti semua target mendukung programmu: penolakan target/backend terjadi saat kompile sungguhan.

Sejak v0.17.0 Hansip juga memeriksa lifetime bernama (deklarasi pilih<'a>(a: &'a tulisan, b: &'a tulisan) -> &'a tulisan), aliran MIR per ekspresi, kelas cekelan Fn/FnMut/FnOnce dan tangkapan eksplisit nyekel(...), async berlifetime, BisaKirim/BisaBareng, drop Pungkasan, dan mutasi interior aman. Pola lama tanpa lifetime tetap jalan dengan elision seperti sebelumnya; contohnya di uji/fixtures/contoh-lama/pinjam.jowo dan bab dokumentasi/07-pinjam-dan-memori.md. Batas jujurnya: tembe tidak BisaKirim, cekelan tersimpan yang berpinjaman ditolak, drop pada trap backend asli tidak menjalankan Pungkasan (panik backend rust menjalankannya), siklus refcount tidak dijanjikan dipungkasi dan ringkih<T> belum ada, dan hapus massal peta masih O(n²).

Editor
IDE Jowo v0.19.0 Hitam Perak: tampilan utama HTML/CSS lewat trapan (ide-jowo/aset/) + native cadangan GTK3 Linux/Win32 Windows, dari struktur source yang sama ide-jowo/ (inti.jowo kode utama + tampilan.jowo antarmuka native + src/data.jowo pengaturan/data tanpa UI + src/aksi.jowo, src/kahanan.jowo, src/logika.jowo + aset/, pola resmi contoh aplikasi Jowo). Mode tampilan Otomatis|HTML/CSS|Native dan 5 tema (bawaan Hitam Perak) dipilih lewat satu button Tema, tersimpan dan berlaku sesudah restart; button utama hanya Buka/Simpan/Jalan/Bangun sekali, Bantuan hanya ikon ?, tanpa minimap, sidebar Proyek+Struktur (Ctrl+B) dan panel Jalan/Masalah/Hansip (Ctrl+J) bisa disembunyikan, Ctrl+P, banyak tab + breadcrumb, cari/ganti (Ctrl+F). Tidak ada Git/AI Asisten/Terminal palsu. Target Bangun Linux aarch64/Linux x86_64/Windows x86_64 terlihat di samping Bangun, tersimpan, nama hasil berakhiran target; Jalan hanya mesin saat ini. Cross-compile bisa dari Ubuntu ARM64 di HP, misalnya Bangun Windows x86_64 lalu .exe dicoba di Winlator, tanpa Rust. Folder aset/ wajib di samping binari editor dan pustaka/ di samping kompiler satu versi; mode HTML Linux butuh WebKitGTK, Windows butuh WebView2Loader.dll di samping .exe + WebView2 Runtime, dan di Winlator HTML tidak jalan (dialog bahasa Indonesia lalu native cadangan). Rincian, modul per target, dan batas jujurnya di dokumentasi/17-editor.md.

Membuka editor di Linux (dari .deb):

jowo-editor halo.jowo
Membuka editor di Windows/Winlator:

.\jowo-editor.exe contoh\01-inti\01-nulis-iki.jowo
Di editor ada Priksa Hansip, Rapikake, dan Peling — ketiganya tidak butuh rustc. Bangun/Jalan memakai backend asli (tanpa rustc, termasuk GUI; fitur di luar subset ditolak jelas di panel). Sejak v0.15.1 hex editor tidak lagi disertakan dalam paket pengguna; cukup IDE Jowo dan jowo sebagai inti.

Modul: pustaka ringkas per kebutuhan
Program memakai modul dengan nganggo. Ada sembilan modul utama, diringkas per kebutuhan (bukan dipecah per teknologi kecil):

Modul	Isinya
web	Satu framework web: HTML/CSS/JavaScript, HTTP server, rute, socket TCP
gui	Jendela dan kontrol native (GTK3 Linux, Win32 Windows), 158 API
data	JSON, CSV/papan data, Unicode
sistem	Waktu/tanggal, proses, berkas, lingkungan
media	Gambar dan suara (lewat ffmpeg)
layanan	Kriptografi, WebSocket, OAuth2, SQLite, PostgreSQL — backend asli Linux/Windows
webkit	WebKitGTK (Linux), 62 API, backend asli tanpa rustc
webview2	WebView2 (Windows, 20 API, butuh Runtime; belum di Winlator)
trapan	Aplikasi desktop HTML/CSS/JS lokal lintas platform (13 API; Linux WebKitGTK, Windows WebView2; belum di Winlator, berat di proot)
Contoh trapan paling kecil — pola lengkapnya (periksa trapan.kasedhiya() dulu, dialog Indonesia bila prasyarat belum ada, handler trapan.isi_*, kejadian trapan.kirim_kadadeyan) ada di uji/fixtures/contoh-lama/absensi_desktop/ dan bab dokumentasi/22-trapan-lintas-platform.md:

nganggo trapan

deklarasi sapa(data: tulisan) -> tulisan:
    iki jeneng = trapan.isi_tulisan(data, "jeneng")
    yen jeneng == "":
        mbalekake "{\"galat\":\"Jeneng isih kosong\"}"
    mbalekake "{\"pesen\":\"Sugeng rawuh, " + json_lolos(jeneng) + "\"}"
Di halaman lokalnya JavaScript memanggil await jowo.timbali("sapa", {jeneng: "Sari"}); balasan {"galat":...} menolak Promise-nya. Linux butuh WebKitGTK 4.1, Windows butuh WebView2 Runtime + WebView2Loader.dll di samping .exe; aset HTML/CSS/JS masih folder di samping binari, belum ditanam.

Contoh memakai modul lokal buatan sendiri. Berkas hitung.jowo:

iki PAJAK_PERSEN = 10

deklarasi karo_pajak(n: utuh) -> utuh:
    mbalekake n + n * PAJAK_PERSEN / 100
Berkas utama.jowo di folder yang sama:

nganggo hitung

iki rega = 15000
nulis "rega:", rega
nulis "karo pajak:", hitung.karo_pajak(rega)
Menjalankannya:

jowo --backend=asli utama.jowo
Hasil yang diharapkan:

rega: 15000
karo pajak: 16500
Aturan nama modul secara singkat:

nganggo hitung mencari hitung.jowo di folder pengimpor, atau paket folder hitung/utama.jowo. Bila keduanya ada, impor ditolak karena rancu — pilih satu bentuk.
Nama modul baku (web, gui, data, dan seterusnya) selalu menunjuk pustaka baku di samping binari; berkas lokal bernama sama tidak pernah menimpanya.
Alias: nganggo hitung dadi etung, lalu etung.karo_pajak(15000).
Impor jalur kutip lama tetap jalan: nganggo "hitung.jowo" dadi hitung.
Jangan pisahkan binari jowo dari folder pustaka/-nya: tanpa itu modul baku tidak ketemu dan kompiler menolak dengan pesan yang jelas.

Contoh modul yang lebih lengkap: uji/fixtures/contoh-lama/modul_proyek/utama.jowo (modul lokal + paket folder + modul baku data/sistem) dan uji/fixtures/contoh-lama/modul_ringkas/ (framework web).

Proyek
Untuk program yang lebih besar, buat proyek:

jowo anyar toko-sari
cd toko-sari
jowo hansip
jowo bangun --backend=asli
./asil/toko-sari
jowo uji --backend=asli
jowo lakokake --backend=asli
Penjelasan satu per satu:

jowo anyar toko-sari — membuat folder proyek toko-sari berisi jowo.proyek, utama.jowo, dan uji/tuladha.jowo. Nama proyek 1–64 aksara, diawali huruf atau _, isinya huruf, angka, -, atau _. Folder yang sudah ada tidak ditimpa.
cd toko-sari — masuk ke folder proyek. Perintah proyek dijalankan dari folder yang berisi jowo.proyek.
jowo hansip — memeriksa proyek di folder ini (berkas utama dari jowo.proyek) tanpa mengompile.
jowo bangun --backend=asli — mengompile proyek menjadi asil/toko-sari (di Windows asil\toko-sari.exe). Tanpa --backend=asli, backend bawaannya rust.
./asil/toko-sari — menjalankan binari hasil bangun. Keluarannya: Sugeng rawuh saka toko-sari!
jowo uji --backend=asli — mengompile dan menjalankan semua uji/*.jowo. Uji adalah program Jowo biasa: lulus bila kode keluarnya 0. Hasil yang diharapkan: uji: 1 lulus, 0 gagal (saka 1).
jowo lakokake --backend=asli — membangun lalu langsung menjalankan binarinya. Argumen program diteruskan sesudah --, misalnya jowo lakokake --backend=asli -- halo.
Berkas jowo.proyek adalah teks biasa, satu kunci = nilai per baris:

jeneng = toko-sari
utama = utama.jowo
Kunci yang dikenal: jeneng (wajib; nama binari di asil/), utama (bawaan utama.jowo), target (misalnya aarch64-unknown-linux-musl), ikon (PNG di dalam proyek, tidak bisa digabung target), dan backend. Berkas proyek lama wojo.proyek/jawa.proyek ditolak jelas; migrasikan dengan piranti/migrasi-jowo.py. Berkas .jawa lama juga ditolak jelas dengan alat migrasi yang aman.

Contoh-contoh di folder contoh/
Folder contoh/ v0.21.0 hanya berisi contoh kata khusus: 21 kata inti, 6 kata resmi tambahan, dan 30 kata kontekstual aktif (termasuk 17 kata yang dulu cadangan). Indeks lengkap kata → berkas → status → perintah ada di contoh/README.md. Komentar contoh bahasa Indonesia; kode dan keluaran bahasa Jawa.

Folder	Isi	Perintah awal
contoh/01-inti/	21 kata inti aktif	jowo contoh/01-inti/01-nulis-iki.jowo
contoh/02-resmi/	watak, nglakoni, awake, Awake, kosong, jembar	jowo contoh/02-resmi/01-watak-nglakoni-awake.jowo
contoh/03-kontekstual/	30 kata kontekstual aktif, termasuk FFI, paket lokal, dan backend-rust-only yang dilabeli	jowo contoh/03-kontekstual/12-tetep.jowo
Contoh aplikasi lama sebelum v0.18.3 tidak lagi menjadi contoh pengguna. Sebagian dipindah ke uji/fixtures/contoh-lama/ hanya sebagai fixture regresi source repo dan tidak ikut paket pengguna; source IDE v0.21.0 ada di ide-jowo/; contoh server publik v0.21.0 ada di contoh-server-publik/, contoh lanjutan v0.22.0 ada di contoh-server-publik-lanjutan/ dan contoh deploy-nya di deploy/.

Batas yang perlu diingat
Backend asli = subset inti + runtime + FFI + seluruh modul Tahap 3 (data, sistem, media, web, layanan, gui, webkit di Linux, webview2 di Windows) ditambah trapan lintas platform sejak v0.18.0. Async, ulir, dinamis, deklarasi/holder/cara berlifetime bernama, dan modul di platform yang salah (webkit di Windows, webview2 di Linux, gui + webview2, trapan + webview2 di Windows) ditolak jelas di backend asli; gui + trapan di Windows sejak v0.19.0 boleh berurutan saja (satu putaran pesan pada satu waktu); pakai backend rust untuk yang memang didukungnya.
Backend rust butuh rustc di mesin pengompile (di Windows toolchain gnu). FFI justru ditolak di backend rust — FFI adalah fitur backend asli.
layanan (kripto/WebSocket/OAuth2/SQLite/PostgreSQL) di backend Rust Linux saja; backend asli Linux/Windows jalan dengan Argon2id/PostgreSQL Windows ditolak jelas. JWT/JWK belum ada. Kriptografi memakai pustaka sistem terpercaya (OpenSSL di Linux, BCrypt/Schannel di Windows), bukan rakitan sendiri.
Win32 backend Rust menjalankan 123 dari 158 API gui; 35 sisanya gagal jelas di jalur itu, tetapi diimplementasikan di backend asli Windows. Browser WebView2 belum terbukti di PC/Runtime/situs sungguhan dan belum didukung di Winlator; aplikasi trapan Windows juga belum didukung di Winlator (tidak ada WebView2 Runtime) dan trapan Linux berat RAM di proot HP — di HP pilih gui native. Browser WebKitGTK di proot berisiko bug video — jangan jadikan browser utama.
Hansip bukan rustc dan Jowo belum setara Rust secara mutlak: korpus diferensial v0.17.0 adalah subset terstruktur dengan kelas DI-LUAR-SUBSET yang ditandai persis, dan masih ada batas yang lolos Hansip lalu ditolak rustc di backend rust. Pesan Hansip sendiri selalu menyebut tempat, sebab, dan cara memperbaiki.
Bukti v0.14.0 Tahap 4D: suite uji/tahap4d_e2e.py di VM, termasuk bootstrap gen2=gen3 byte-identik binari utama dan PATH jebakan toolchain bersih. HP ARM64, Winlator, PC Windows sungguhan, WebView2 Runtime/situs sungguhan, dan internet sungguhan untuk v0.14.0 (dan versi sebelumnya) belum dilaporkan — label ini sengaja dipertahankan sampai ada laporan uji nyata.
Tahap 3 pustaka dan Tahap 4A–4D kompiler ditulis Jowo selesai; jalur utama lepas Rust/rustc dengan bootstrap terbukti di VM Linux x86_64. Sisa Rust persisnya mode kompatibilitas --backend=rust lewat jowo-rust.
Peta dokumentasi
Mulai dari sini:

dokumentasi/README.md — indeks belajar untuk pemula, urutan bab, dan peta dokumen lanjutan.
dokumentasi/01-mulai-15-menit.md — program pertama dalam 15 menit.
dokumentasi/referensi-perintah.md — semua perintah dan flag CLI, satu per satu.
dokumentasi/referensi-modul.md — API penting tiap modul, satu per satu.
dokumentasi/kompiler-bootstrap.md — bab 21: Tahap 4A–4C jowo-ngarep, cara membangunnya, dan peta Tahap 4A–4D menuju bootstrap identik.
dokumentasi/22-trapan-lintas-platform.md — bab 22: modul trapan v0.18.0, aplikasi desktop HTML/CSS/JS satu kode Linux/Windows beserta prasyarat dan batas Winlator/proot-nya.
Dokumen teknis yang sudah ada di akar repo:

Berkas	Isi
SPESIFIKASI.md	Spesifikasi bahasa lengkap
KAMUS.md	Kamus kata kunci dan API
WINDOWS.md	Jowo di Windows/Win32/WebView2
ABI-BACKEND-ASLI.md	Rincian backend asli dan subsetnya
LAYANAN-KRIPTO-WEBSOCKET-OAUTH2.md	Modul layanan
PRODUKSI.md	Server dan produksi lokal
RENCANA-LEPAS-RUST.md	Peta jalan lepas dari Rust
CATATAN-JOWO-0.19.0.md	Catatan rilis v0.19.0 IDE Hitam Perak
CATATAN-JOWO-0.18.4.md	Catatan rilis v0.18.4 mandheg/terusake kontekstual
CATATAN-JOWO-0.18.3.md	Catatan rilis v0.18.3 contoh 57 kata khusus
CATATAN-JOWO-0.18.2.md	Catatan rilis v0.18.2 perombakan IDE kaca teal glossy
CATATAN-JOWO-0.18.1.md	Catatan rilis v0.18.1 tema Kaca Perak IDE
CATATAN-JOWO-0.18.0.md	Catatan rilis v0.18.0 modul trapan lintas platform
RENCANA-TRAPAN-0.18.0.md	Rencana dan kontrak API trapan v0.18.0
CATATAN-JOWO-0.17.0.md	Catatan rilis v0.17.0 Hansip lifetime/MIR, closure/async, drop/interior, dead stripping
PROFIL-HANSIP-OPTIMASI-0.17.0.md	Profil Hansip dan optimasi v0.17.0 dan angkanya
RENCANA-HANSIP-0.17.0.md	Rencana tahap v0.17.0 dan sisa celahnya
CATATAN-JOWO-0.16.0.md	Catatan rilis v0.16.0 optimasi menyeluruh
PROFIL-OPTIMASI-0.16.0.md	Profil optimasi v0.16.0 dan angkanya
CATATAN-JOWO-0.15.1.md	Catatan rilis v0.15.1 patch editor aarch64
CATATAN-JOWO-0.15.0.md	Catatan rilis v0.15.0 optimasi kecepatan kompiler
PROFIL-OPTIMASI-0.15.0.md	Profil optimasi v0.15.0
CATATAN-JOWO-0.14.0.md	Catatan rilis v0.14.0 Tahap 4D
CATATAN-JOWO-0.13.0.md	Catatan rilis v0.13.0 Tahap 4C
CATATAN-JOWO-0.12.0.md	Catatan rilis v0.12.0 Tahap 4B
CATATAN-JOWO-0.11.0.md	Catatan rilis v0.11.0 Tahap 4A
CATATAN-JOWO-0.10.0.md	Catatan rilis v0.10.0 Tahap 3E
CATATAN-JOWO-0.9.0.md	Catatan rilis v0.9.0 Tahap 3D (historis)
CATATAN-JOWO-0.8.0.md	Catatan rilis v0.8.0 Tahap 3C
CATATAN-JOWO-0.7.0.md	Catatan rilis v0.7.0 Tahap 3B
CATATAN-JOWO-0.6.0.md	Catatan rilis v0.6.0 Tahap 3A
CATATAN-JOWO-0.5.2.md	Catatan rilis v0.5.2
CATATAN-JOWO-0.5.1.md	Catatan rilis v0.5.1 (historis)
AUDIT-KEAMANAN.md	Audit keamanan internal dan batasnya
RENCANA-STABILISASI.md	Rencana stabilisasi historis
pustaka/README.md	Struktur pustaka modul
Bantuan bawaan kompiler selalu bisa ditanya:

jowo --help
jowo hansip --help
jowo rapikake --help
jowo peling --help
Teks bantuan bawaan itu masih berbahasa Jawa; penjelasan bahasa Indonesianya ada di dokumentasi/referensi-perintah.md.
