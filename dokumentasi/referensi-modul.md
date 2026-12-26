# Referensi Modul Jowo v0.48.1

> Catatan versi: dokumen ini mengikuti Jowo v0.48.1, rilis
> terakhir yang sudah final saat dokumen ini dirapikan. Sejak
> v0.34.0 backend asli adalah satu-satunya backend, jadi
> memasang dan mengompile tidak membutuhkan rustc; flag lama
> `--backend=rust`/`--rust` ditolak sebagai galat migrasi.
> Target yang didukung: Linux x86_64, Linux aarch64, dan
> Windows x86_64. Bagian yang menyebut versi lama adalah
> riwayat, bukan petunjuk untuk versi sekarang.


v0.19.0 adalah perombakan IDE Hitam Perak (HTML/CSS `trapan`
utama + native cadangan, mode Otomatis|HTML/CSS|Native, 5 tema
satu button Tema bawaan Hitam Perak, target Bangun tiga target;
bab [17-editor.md](17-editor.md)) di atas v0.18.4 — bukan modul
baru dan fungsi tidak bertambah. Perubahan perilaku modul:
`gui` + `trapan` di Windows kini sah berurutan satu putaran
pesan (sebelumnya ditolak), sedangkan `gui` + `webview2` dan
`trapan` + `webview2` tetap ditolak; target bawaan
`jowo kompile` kini mesin saat ini (host). Sembilan modul utama
sama dengan v0.18.0; sesudah itu bertambah `skrip` dan `laras`,
`gpu` sejak v0.46.0, dan `zstd` sejak v0.48.0, jadi sekarang
tiga belas modul utama. Riwayat: v0.18.2 IDE kaca teal glossy
digantikan Hitam Perak.

Referensi API penting per modul utama: kegunaan, bentuk
panggilan, contoh singkat, dan batas platform/backend.
Daftar fungsi lengkapnya tidak disalin ke sini.
Tanda tangan persis lengkap ada di berkas pustakanya dan `SPESIFIKASI.md`
§10b–§11; dokumen platformnya `WINDOWS.md`, kripto/WebSocket/OAuth2 di
`LAYANAN-KRIPTO-WEBSOCKET-OAUTH2.md`, backend asli di
`ABI-BACKEND-ASLI.md`.

## Cara membaca fungsi pustaka

Tiga belas modul utama diimpor nama telanjang, tanpa jalur dan tanpa kutip:

```jowo
nganggo web
nganggo gui
nganggo data
nganggo sistem
nganggo media
nganggo layanan
nganggo webkit
nganggo webview2
nganggo trapan
nganggo skrip
nganggo laras
nganggo gpu
nganggo zstd
```

Folder `pustaka/` wajib di samping binari `jowo`/`jowo.exe` satu versi.
Nama lama (`html`, `css`, `javascript`, `situs`, `http`, `socket`,
`jagad_maya`, `dhata`, `json`, `unicode`, `tanggal`, `proses`,
`gambar_swara`, `pandeleng`) tetap jalan sebagai shim di
`pustaka/lawas/`; kode baru memakai modul utama.

Untuk modul API-terlihat, fungsinya bisa dibaca langsung:

- `pustaka/gui/utama.jowo` — blok `njero _gui:` berisi 158 fungsi.
  Contoh barisnya:

  ```jowo
  fungsi tombol(jendela: &tulisan, id: &tulisan, label: &tulisan, aksi: fungsi()) -> bolean
  fungsi tandha(jendela: &tulisan, id: &tulisan, teks: &tulisan) -> bolean lawas label
  ```

  Artinya: panggil `gui.tombol("utama", "sapa", "Sapa", sapa_aksi)`,
  hasilnya `bolean`, callback adalah nama fungsi tanpa parameter.
  `lawas label` berarti nama lama `gui.label` juga jalan dan itulah
  simbol runtime-nya. Komponen Jowo-nya di `pustaka/gui/komponen.jowo`.
- `pustaka/webkit/utama.jowo` — blok `njero _webkit:`, 62 fungsi.
- `pustaka/webview2/utama.jowo` — blok `njero _webview2:`, 20 fungsi.
- `pustaka/trapan/utama.jowo` — blok `njero _trapan:`, 13 fungsi
  (sejak v0.18.0; pustaka menjadi 42 berkas `.jowo`).
- `pustaka/layanan/utama.jowo` — blok `njero _layanan:`, 101 fungsi.
- `pustaka/web/html.jowo`, `css.jowo`, `javascript.jowo`, `situs.jowo` —
  fungsi Jowo nyata; di `nganggo web` namanya berawalan `html_`,
  `css_`, `js_`, `rute_`. Deklarasi berawalan `_` adalah internal modul,
  bukan API.
- Sejak v0.8.0 Tahap 3C fungsi extension `web` juga terlihat:
  `njero _web:` 7 di `pustaka/lawas/jagad_maya.jowo`, `njero _socket:`
  9 di `pustaka/lawas/socket.jowo`, `njero _http:` 49 di
  `pustaka/lawas/http.jowo`, `njero _situs:` 13 di
  `pustaka/web/situs.jowo`, dan `njero _css:` 2 di
  `pustaka/web/css.jowo` — satu sumber kebenaran, tabel statis Rust
  terkait sudah dihapus. Logika backend aslinya Jowo di
  `pustaka/web/asli.jowo` dan `pustaka/web/ts_asli.jowo`.
- `pustaka/data/utama.jowo`, `sistem/utama.jowo`, `media/utama.jowo`,
  `web/utama.jowo` — kepala berkasnya mendaftar nama API dan awalannya;
  perilaku persisnya di `SPESIFIKASI.md` §11.

Notasi di bawah: `&tulisan` berarti tulisan dipinjam; saat memanggil
cukup berikan tulisan/variabelnya, kompiler yang meminjamkan.
`asil<T, tulisan>` diperiksa dengan `cocogake` (`Kasil`/`Kliru`) atau
diteruskan dengan `?`. `mbokmenawa<T>` adalah `Ana(nilai)`/`OraAna`.

Batas backend ringkas: backend asli satu-satunya backend
sejak v0.34.0 (`--backend=asli` tetap diterima; flag lama
`--backend=rust`/`--rust` galat migrasi), termasuk async inti
dan `dinamis`; ulir sungguhan dihapus berlabel migrasi async
inti. Target hanya Linux x86_64/aarch64 dan Windows x86_64.
`webkit` Linux saja (ditolak di Windows mengarah `webview2`),
`webview2` Windows saja (ditolak di Linux mengarah `webkit`),
`gui`+`webview2` ditolak. `trapan` satu kode Linux/Windows
(bab 22); `gui`+`trapan` boleh di Windows hanya berurutan
satu putaran pesan, sedangkan `trapan`+`webview2` tetap
ditolak di Windows.

## `web` — satu framework web

Impor: `nganggo web`. Tanpa WebKitGTK/OpenSSL/SQLite/Argon2. Node/Bun
hanya dicari saat `ts_` dipanggil dan tidak dibundel. HTTP
lokal/proxy tepercaya, TLS di `layanan`. Sejak v0.8.0 Tahap 3C
server HTTP/rute/soket pindah ke backend asli Linux x86_64/aarch64
dan PE Windows tanpa `rustc` (logika Jowo `pustaka/web/asli.jowo`
+ `ts_asli.jowo`); backend Rust lama (riwayat ≤v0.33.0) dulu fitur penuh, API sama.
Perilaku server sekarang: lihat bab 24–25 (server publik)
dan bab 28 (async inti); batas lama `poll` satu ulir dan
IPv4 saja sudah digantikan. Contoh:
`uji/fixtures/contoh-lama/tahap3c_web/utama.jowo`.

### Halaman `html_`

| API | Bentuk panggilan | Kegunaan |
|---|---|---|
| `html_kaca` | `web.html_kaca(judhul, basa, gaya, naskah, awak) -> tulisan` | Halaman utuh; `awak` daftar potongan `html_` |
| `html_judhul` | `web.html_judhul(tataran, teks)` | Judul tingkat 1..6, teks diloloskan |
| `html_paragraf`, `html_cilik`, `html_kandel`, `html_miring`, `html_garis` | `web.html_paragraf(teks)` | Teks dasar yang diloloskan |
| `html_tautan`, `html_tautan_tombol`, `html_gambar` | `web.html_tautan(alamat, teks)` | Alamat lewat saringan aman |
| `html_dhaptar_ora_urut`, `html_dhaptar_urut` | `web.html_dhaptar_ora_urut([item...])` | Daftar |
| `html_wadhah`, `html_bageyan_kaca`, `html_isi_utama`, `html_kertu`, `html_navigasi`, `html_sikil` | `web.html_isi_utama([anak...])` | Wadah tata letak |
| `html_tandha_kahanan`, `html_pesen`, `html_panggon_pesen` | `web.html_pesen("sukses", teks)` | Pesan `sukses`/`galat`/`eling` |
| `html_tabel` | `web.html_tabel(id, sirah, baris, pesen_kosong)` | Tabel, sel diloloskan |
| `html_formulir`, `html_isian`, `html_isian_dhelik`, `html_papan_tulisan`, `html_pilihan`, `html_centhang`, `html_tombol` | `web.html_isian(nama, label, rupa, isi, petunjuk, wajib)` | Formulir |
| `html_lolos`, `html_lolos_atribut`, `html_alamat_aman` | `web.html_lolos(teks)` | Pelolosan manual |
| `html_mentah_ora_aman` | `web.html_mentah_ora_aman(html)` | HTML mentah tepercaya saja |

Contoh: `web.html_kaca("Halo", "id", web.css_gaya("otomatis"), "", [web.html_isi_utama([web.html_judhul(1, "Halo")])])`

### Gaya `css_` dan naskah `js_`

| API | Bentuk panggilan | Kegunaan |
|---|---|---|
| `css_gaya` | `web.css_gaya("otomatis")` | Gaya `padhang`/`peteng`/`otomatis`, tanpa CDN |
| `css_gaya_warna`, `css_warna_bener` | `web.css_gaya_warna("padhang", "#2563eb")` | Warna utama heksa sah |
| `css_aturan`, `css_aturan_layar`, `css_gabung` | `web.css_gabung([aturan...])` | Aturan tambahan yang diperiksa |
| Tetapan kelas | `web.css_KELAS_KOTHAK`, `css_KELAS_BARIS`, `css_KELAS_TENGAH`, `css_KELAS_ADOH` | Kelas tata letak bawaan |
| `js_naskah` | `web.js_naskah([potongan...])` | Merakit naskah browser aman |
| `js_saring_tabel` | `web.js_saring_tabel(id_isian, id_tabel)` | Saring tabel saat mengetik |
| `js_nalika_klik`, `js_atur_tulisan`, `js_atur_isi`, `js_tuduhake`, `js_ndhelikake`, `js_ganti_katon` | `web.js_nalika_klik(id, [tumindak...])` | Interaksi kecil |
| `js_muat_json`, `js_isi_tabel_json`, `js_kirim_formulir_json`, `js_kirim_json_klik` | lihat fungsi `pustaka/web/javascript.jowo` | Ambil/kirim JSON dari browser |
| `js_tulisan_js`, `js_mentah_ora_aman` | `web.js_tulisan_js(teks)` | Loloskan tulisan ke JS; mentah hanya tepercaya |

`js_` bukan transpiler; logika tetap di server.

### Rute `rute_`

Pangolah selalu fungsi bernama `(klien: sambungan, p: panjaluk)`.

| API | Bentuk panggilan | Kegunaan |
|---|---|---|
| `rute_jupuk`, `rute_kirim` | `web.rute_jupuk("/api/wong/:id", pangolah) -> bolean` | Daftar GET/POST; pola sama persis ditolak |
| `rute_dalan` | `web.rute_dalan("PUT", pola, pangolah)` | Cara lain |
| `rute_ajeg` | `web.rute_ajeg("/statis", "statis")` | Berkas statis anti-traversal |
| `rute_mlaku` | `web.rute_mlaku("127.0.0.1", 8765)` | Layani sampai berhenti |
| `rute_kaca`, `rute_json`, `rute_wangsulan` | `web.rute_json(klien, 200, json)` | Kirim respons |
| `rute_galat`, `rute_galat_json`, `rute_pesen_json`, `rute_kaca_galat`, `rute_alih` | `web.rute_galat_json(klien, 400, pesen)` | Galat/pesan/pengalihan lokal |
| `rute_isi_dalan`, `rute_isi_pitakon`, `rute_isian` | `web.rute_isi_dalan(p, "id")` | Baca `:id`, query, formulir |
| `rute_json_bener`, `rute_json_tulisan`, `rute_json_lolos`, `rute_arep_json` | `web.rute_json_tulisan(p, "jeneng")` | JSON permintaan sederhana |
| `rute_atur_cathetan`, `rute_atur_wates`, `rute_cacah_dalan`, `rute_pola_saiki`, `rute_cara_diidini` | `web.rute_atur_wates(16, 600)` | Log, batas per-IP, introspeksi |
| `rute_dalan_kahanan`, `rute_dalan_metrik` | `web.rute_dalan_kahanan("/sehat")` | Kesehatan/metrik proses |
| Tetapan | `web.rute_WATES_ISI`, `rute_WATES_SIRAH`, `rute_WATES_BERKAS_AJEG` | Batas runtime |

### HTTP mentah `http_`, socket `socket_`, TypeScript `ts_`

| API | Bentuk panggilan | Kegunaan/batas |
|---|---|---|
| `http_layani`, `http_layani_alamat` | `web.http_layani_alamat("127.0.0.1", 8765, pangolah)` | Server tanpa rute |
| `http_cara`, `http_jalur`, `http_pitakon`, `http_isi`, `http_sirah`, `http_isian`, `http_titipan` | `web.http_jalur(p)` | Baca permintaan |
| `http_kirim`, `http_kirim_json`, `http_kirim_tulisan`, `http_kirim_wangsulan`, `http_alih`, `http_layani_ajeg` | `web.http_kirim_json(klien, 200, json)` | Kirim respons |
| `http_atur_sambungan_akeh`, `http_atur_terus_sambung`, `http_atur_wates_wektu`, `http_atur_mandheg_rapi` | `web.http_atur_sambungan_akeh(64)` | Server kuat v0.23.0; di luar rentang `salah` |
| `http_atur_unggahan`, `http_pateni_unggahan`, `http_unggahan_ana/dalan/simpen/busak`, `http_ukuran_isi` | `web.http_atur_unggahan("unggahan", 10485760)` | Unggahan mengalir ke berkas sementara |
| `http_tandha_panjaluk`, `http_atur_rupa_cathetan`, `http_metrik_*`, `http_siyap`, `http_kahanan_json` | `web.http_metrik_json()` | Log/metrik/kesehatan tanpa rahasia |
| `socket_ngrungokake_lokal`, `socket_ngrungokake_alamat`, `socket_nampa`, `socket_sambung`, `socket_waca`, `socket_kirim`, `socket_tutup`, `socket_bener`, `socket_atur_wates` | `web.socket_sambung("127.0.0.1", 8765)` | TCP mentah; backend asli IPv4/localhost tanpa DNS/IPv6 |
| `ts_kasedhiya`, `ts_prabote`, `ts_rakit_ts`, `ts_rakit_panggonan`, `ts_layani`, `ts_lakokake`, `ts_bukak_maya` | `web.ts_kasedhiya()` | Node/Bun eksternal, hanya saat dipanggil |

Tetapan `web.http_SUKSES` (200), `web.http_ORA_KETEMU` (404).

### Cithakan (template) `cithakan_`

Mesin template aman inti web, bisa dipakai tanpa Laras dan
tanpa `skrip` (`skrip.cithakan` shim kompatibilitasnya).
Keluaran diloloskan menurut konteks HTML; tidak ada kode Jowo
yang dijalankan dari template.

| API | Bentuk panggilan | Kegunaan |
|---|---|---|
| `cithakan_teks`, `cithakan_teks_oyod`, `cithakan_berkas` | `web.cithakan_berkas(jeneng, data, oyod, csrf)` | Render teks/berkas `.cithakan` dengan data `json` |
| `cithakan_kompile_teks`, `cithakan_kompile_berkas` + `cithakan_render_rencana`, `cithakan_render_rencana_oyod` | `web.cithakan_render_rencana(&owah rencana, data, csrf)` | Rencana render v0.27.0: urai + periksa konteks + kompile ekspresi sekali, render berkali-kali |
| `cithakan_render_cache` + `cithakan_rencana_dadi_tulisan`, `cithakan_rencana_saka_tulisan` | `web.cithakan_render_cache(teks, jeneng, oyod, csrf, data, stamp, cache_lawas)` | Cache rencana serial v0.28.0 yang disimpan pemanggil; tetap untuk kompatibilitas |
| `cithakan_render_cache_typed` | `web.cithakan_render_cache_typed(teks, jeneng, oyod, csrf, data, stamp)` | Cache rencana bertipe inti v0.29.0: rencana disimpan inti di global modul privat `wadah`, terikat nama + stamp, 128 entri/8 MiB FIFO, render tanpa deserialisasi/salin data, data/CSRF tidak ikut cache, kompile gagal jatuh ke render teks semantik lama |
| `cithakan_kompile_jupuk_kunci`, `cithakan_kompile_jupuk_indeks`, `cithakan_kompile_tampil_isi`, `cithakan_kompile_tampil_atribut`, `cithakan_kompile_tampil_alamat`, `cithakan_kompile_tampil_mentah`, `cithakan_kompile_bener`, `cithakan_kompile_itung`, `cithakan_kompile_bandhing` | lihat `pustaka/web/cithakan.jowo` | Pembantu template terkompile v0.29.0 untuk generator (misalnya `jowo laras bangun`): membungkus semantik mesin persis, bukan API aplikasi biasa |

## `gui` — desktop native GTK3/Win32

Impor: `nganggo gui`. 158 API di `pustaka/gui/utama.jowo`. Linux
GTK3 dan Windows Win32; backend Rust Windows 123/158 dengan 35
gagal jelas, backend asli sejak v0.10.0 Tahap 3E 158 API penuh
di Linux (`pustaka/gui/asli.jowo`) dan PE Windows
(`pustaka/gui/asli_windows.jowo`) tanpa rustc.
Id unik global, thread utama saja, callback fungsi tanpa parameter,
gagal `salah`/`""`/`-1`.

| Kelompok | API penting dan bentuk panggilan |
|---|---|
| Jendela | `gui.jendela(id, judhul, jembar, dhuwur)`, `gui.mlaku()`, `gui.tutup()`, `gui.gaya(nama)`, `gui.atur_judhul_jendela(id, judhul)`, `gui.fokus(id)`, `gui.sawise(ms, aksi)`, `gui.saben(id, ms, aksi)`, `gui.mandheg_saben(id)`, `gui.nalika_arep_tutup(id, aksi)`, `gui.pintasan(jendela, gabungan, aksi)` |
| Dasar | `gui.judhul(induk, id, teks)`, `gui.tandha(induk, id, teks)`, `gui.isian(induk, id, awal)`, `gui.pituduh(id, teks)`, `gui.centhang(induk, id, label, awal)`, `gui.dicenthang(id)`, `gui.tombol(induk, id, label, aksi)`, `gui.tombol_ikon(induk, id, ikon, tulisan, aksi)`, `gui.isine(id)`, `gui.atur_isi(id, teks)`, `gui.nutul(id)`, `gui.tombol_kapencet()` |
| Pilihan/angka | `gui.pilihan(induk, id, [item...])`, `gui.isian_angka(induk, id, sithik, akeh, awal)`, `gui.isine_angka(id)`, `gui.atur_angka(id, nilai)`, `gui.tandha_maju(induk, id)`, `gui.atur_maju(id, 0..1)`, `gui.slider(induk, id, sithik, akeh, awal)`, `gui.saklar(induk, id, awal)`, `gui.kalender(induk, id)`, `gui.pilihan_warna(induk, id, awal)` |
| Wadah | `gui.baris/kolom/gulung(induk, id)`, `gui.atur_ngembang(id, bener)`, `gui.atur_ukuran(id, jembar, dhuwur)`, `gui.atur_katon(id, bener)`, `gui.paned(induk, id, arah)`, `gui.bageyan_paned(paned, id, nomer)`, `gui.tab(induk, id)`, `gui.kaca_tab(tab, id, tandha)`, tab dinamis `kaca_tab_bisa_tutup`/`tutup_kaca_tab`/`atur_reged_tab`; `grid` Linux saja di Win32 |
| Tabel | `gui.tabel(induk, id, [kolom...])`, `gui.nambah_baris_tabel(id, [sel...])`, `gui.busak_baris_tabel(id, baris)`, `gui.cacah_baris_tabel(id)`, `gui.kothak_tabel(id, baris, kolom)`, `gui.baris_kapilih(id)`, `gui.pilih_baris(id, baris)`, `gui.atur_kothak_tabel(id, baris, kolom, isi)` |
| Menu/dialog | `gui.bilah_menu(induk, id)`, `gui.menu(bilah, id, label)`, `gui.menu_tumindak(menu, id, label, aksi)`, `gui.dialog_bukak_berkas(jendela, judhul)`, `gui.dialog_simpen_berkas(jendela, judhul, jeneng_awal)`, versi `..._saringan`, `gui.dialog_pesen(jendela, judhul, pesen)`, `gui.dialog_takon(jendela, judhul, pesen)` |
| Papan | `gui.papan_tulisan(induk, id, awal)`, `gui.papan_kode(induk, id, awal)`, `gui.warnani_jowo(id)`, `gui.baris_kursor(id)`, `gui.kolom_kursor(id)`, `gui.atur_kursor(id, baris, kolom)`, `gui.nalika_kursor_owah(id, aksi)`, `gui.atur_bisa_diowahi(id, bener)`, `gui.atur_ukuran_aksara(id, ukuran)` |
| Pohon/seret/clipboard | `gui.wit_berkas(induk, id, dalan)`, `gui.dalan_wit_kapilih(id)`, `gui.anyarake_wit(id)`, `gui.nalika_aktif_wit(id, aksi)`, `gui.nalika_berkas_diseret(id, aksi)`, `gui.berkas_diseret()`, `gui.salin_clipboard(teks)`, `gui.isi_clipboard()`, `gui.menu_konteks(sasaran, id)`, `gui.atur_tooltip(id, teks)` |
| Gaya | `gui.gaya(nama)` menerima `"peteng"`/`"padhang"` dan sejak v0.18.1 `"kaca-perak"` (palet gelap teal; riwayat gaya Glossy IDE v0.18.2, sejak v0.19.0 tema IDE Hitam Perak dkk dipilih lewat satu button Tema; Linux tembus sebagian hanya dengan compositor, Windows padanan buram), `gui.gaya_css(css)`, `gui.atur_kelas(id, kelas)`, `gui.busak_kelas(id, kelas)`; Win32 subset CSS |
| Win32 backend Rust belum, backend asli sudah | `gambar`/`atur_gambar`, `grafik`/`atur_dhata_grafik`, `grid`, edit sel tabel, `popover`, `animasi_katon`, `kanvas` dan bentuknya (35 API) |
| Komponen Jowo | `gui.panyurung(induk, id, mendatar)`, `gui.isian_katandha(induk, id, tandha, awal)`, `gui.bilah_kahanan(induk, id, awal)` |

Contoh: bab 10, `uji/fixtures/contoh-lama/gui_jowo/utama.jowo`, dan `uji/fixtures/contoh-lama/tahap3e_gui/utama.jowo`.

## `data` — tabel, JSON, Unicode

Impor: `nganggo data`. Sejak v0.6.0 Tahap 3A tabel, JSON bertipe,
dan Unicode penuh jalan di backend Rust maupun backend asli
Linux/PE; logika backend asli ada di `pustaka/data/asli.jowo`.

| Kelompok | API penting dan bentuk panggilan |
|---|---|
| Tabel CSV/JSON | `data.waca_csv(jalur)`, `data.saka_csv(teks)`, `data.waca_json(jalur)`, `data.bener(papan)`, `data.galat(papan)`, `data.akeh_baris(papan)`, `data.akeh_kolom(papan)`, `data.jeneng_kolom(papan, i)`, `data.kolom_ana(papan, nama)` |
| Sel | `data.kothak(papan, baris, kolom) -> tulisan`, `data.kothak_utuh(...) -> utuh`, `data.kothak_pecahan(...) -> pecahan` |
| Olah tabel | `data.saring(papan, kolom, cara, nilai)`, `data.urutake(papan, kolom, munggah)`, `data.gunggung(papan, kolom)`, `data.pukul_rata(papan, kolom)`, `data.paling_sithik/akeh(papan, kolom)`, `data.etung(papan, kolom)`, `data.grombolake(papan, kolom, kolom_itung)`, `data.nambah_baris(papan, baris_csv)` |
| Ekspor | `data.kothak_csv(sel)`, `data.dadi_csv(papan)`, `data.dadi_json(papan)`, `data.nulis_csv(papan, jalur)`, `data.nulis_json(papan, jalur)` |
| JSON urai/tulis | `data.json_urai(teks) -> asil<json, tulisan>`, `data.json_dadi_tulisan(v)`, `data.json_dadi_tulisan_rapi(v, geser)` |
| JSON buat | `data.json_nul()`, `json_saka_bolean(b)`, `json_saka_utuh(n)`, `json_saka_tulisan(s)`, `json_saka_pecahan(n) -> asil`, `json_dhaptar_kosong()`, `json_objek_kosong()`, `json_tulisan_kosong()` |
| JSON baca | `data.json_jinising(v)`, `json_isine_tulisan/utuh/pecahan/bolean(v) -> mbokmenawa`, `json_jupuk(v, kunci)`, `json_jupuk_indeks(v, i)`, `json_ana_kunci(v, kunci)`, `json_kunci_kabeh(v)`, `json_cacah(v)`, `json_padha(a, b)` |
| JSON ubah | `data.json_atur(objek, kunci, isi)`, `json_tambah(daftar, isi)`, `json_atur_indeks(daftar, i, isi)`, `json_busak(objek, kunci)`, `json_busak_indeks(daftar, i)`; semua `asil` |
| Unicode | `data.aksara_cacah_aksara(s)`, `aksara_aksara_ka(s, i)`, `aksara_kode_aksara(s, i)`, `aksara_saka_kode(kode)`, `aksara_potong(s, a, b)`, `aksara_walik/gedhe/cilik/resik(s)`, `aksara_golek(s, sing_digoleki)`, `aksara_dhaptar_aksara(s)`, `aksara_kosong(s)` |

Tipe JSON ditulis `json` atau `data.json`. Batas JSON: 8 MiB, 128
bersarang, 100.000 nilai, kunci ganda ditolak. Unicode titik kode, bukan
grapheme, tanpa normalisasi.

## `sistem` — proses, jalur, lingkungan, waktu

Impor: `nganggo sistem`. Sejak v0.7.0 Tahap 3B proses biasa dan
proses latar sama-sama ada di backend asli Linux x86_64/aarch64 dan
PE Windows, dengan satuan yang sama seperti backend Rust:
`wates_detik` 1..3600 detik dan `wates_bita` 1024..16 MiB per aliran
(bab 13). Shim lama `nganggo proses` memakai API yang sama tanpa
awalan `wektu_`.

| Kelompok | API penting dan bentuk panggilan |
|---|---|
| Proses | `sistem.lakokake(program, [argumen...], isian, wadhah, wates_detik, wates_bita) -> utuh`, `weton_pungkasan()`, `galat_pungkasan()`, `kapotong_pungkasan()`, `bisa_dilakokake(jalur)`, `wadhah_binari()`, `wadhah_saiki()`, `golek_program(nama)` |
| Proses latar | `sistem.lakokake_latar(...) -> utuh`, `priksa_latar(tandha)`, `weton_latar(tandha)`, `galat_latar(tandha)`, `dawa_weton_latar/dawa_galat_latar(tandha)`, `weton_latar_potongan/galat_latar_potongan(tandha, offset, wates)` (poll hemat), `kapotong_latar(tandha)`, `pateni_latar(tandha)`, `busak_latar(tandha)` |
| Lingkungan aman | `sistem.sakubeng_utuh_aman(nama, baku, sithik, akeh)`, `sakubeng_tulisan_aman(nama, baku)`, `sakubeng_bolean_aman(nama, baku)`; semua `asil`, rusak = `Kliru` tanpa nilai |
| Folder | `sistem.isi_wadhah(jalur) -> dhaptar<tulisan>`, `sistem.isi_wadhah_wates(jalur, wates)` (potong mentah sebelum stat+urut, anti-beku) |
| Stdin/anak (v0.14.0) | `sistem.stdin_terminal()`, `waca_stdin_kabeh()`, `waca_baris_stdin(prompt)`, `lakokake_warisan(program, argumen)`, `miwiti_gabung`/`waca_gabung`/`rampung_gabung`/`pateni_gabung`/`busak_gabung`, `cithak_mentah(teks)`, `cithak_galat_mentah(teks)`, `pid()`, `sinyal_int_pasang()`/`sinyal_int_ana()`/`sinyal_int_copot()` |
| Berkas/folder (v0.14.0) | `sistem.busak_berkas(jalur)`, `busak_wadhah_kabeh(jalur)` (rekursif tanpa mengikuti tautan), `ganti_jeneng(saka, menyang)`, `gawe_wadhah(jalur)`, `gawe_wadhah_anyar(jalur)`, `ana_dalan(jalur)`, `jinising_dalan(jalur)`, `mode_berkas(jalur)`, `setel_mode_berkas(jalur, mode)`, `gawe_berkas_anyar(jalur, isi, mode)` |
| Bit (v0.14.0) | `sistem.bit_lan(a, b)`, `bit_utawa(a, b)`, `bit_xor(a, b)`, `bit_geser_kiwa(a, n)`, `bit_geser_tengen(a, n)` (geser kanan logis, `n` dijepit 0..63) |
| Jalur | `sistem.ing_windows()`, `dalan_mutlak(jalur)`, `dalan_kanonik(jalur)`, `dalan_padha(a, b)` |
| Waktu buat/urai | `sistem.wektu_saiki()`, `wektu_saiki_utc()`, `wektu_saka_komponen(taun, sasi, dina, jam, menit, dhetik, geser_menit)`, `wektu_urai(teks)`, `wektu_saka_epoch_dhetik(n)`, `wektu_saka_epoch_milidhetik(n)` |
| Waktu baca | `wektu_epoch_dhetik/milidhetik(w)`, `wektu_geser_dhetik(w)`, `wektu_ing_utc/geser/lokal(w)`, `wektu_taun/sasi/dina/jam/menit/dhetik/milidhetik(w)`, `wektu_dina_minggu(w)`, `wektu_jeneng_dina(w)`, `wektu_taun_kabisat(taun)`, `wektu_cacah_dina_sasi(taun, sasi)` |
| Waktu hitung/tulis | `wektu_tambah_dina/jam/menit/dhetik(w, n)`, `wektu_selisih_dhetik/milidhetik/dina(a, b)`, `wektu_dadi_iso(w)`, `wektu_format(w, "%Y-%m-%d")`, tetapan `wektu_MENIT_SADINA` |

Tipe waktu ditulis `tanggal` atau `sistem.tanggal`. Tanpa zona pada
`wektu_urai` berarti UTC. Lokal mengikuti libc/tzdata mesin; proot sering
UTC bila zona belum diatur.

## `media` — gambar, suara, video lewat ffmpeg

Impor: `nganggo media`. Butuh `ffmpeg`/`ffprobe` eksternal di PATH,
hanya dicari saat dipanggil dan tidak dibundel. Sejak v0.7.0 Tahap 3B
media juga ada di backend asli Linux/PE dengan validasi dan bunyi
galat yang sama seperti backend Rust. Shim lama `nganggo gambar_swara`
memakai nama lama (`info`, `durasi`, `jenis`, `owahi_format`,
`potong_audio`, `potong_video`, `ekstrak_audio`). Operasi berkas
mengembalikan tulisan galat, `""` berarti berhasil.

| API | Bentuk panggilan | Kegunaan |
|---|---|---|
| `kasedhiya` | `media.kasedhiya() -> bolean` | ffmpeg/ffprobe ada |
| `katrangan` | `media.katrangan(jalur) -> tulisan` | Keterangan berkas |
| `jembar`, `dhuwur` | `media.jembar(jalur) -> utuh` | Ukuran gambar/video |
| `suwene` | `media.suwene(jalur) -> pecahan` | Durasi detik |
| `rupane` | `media.rupane(jalur) -> tulisan` | `"gambar"`/`"audio"`/`"video"` |
| `owahi_ukuran` | `media.owahi_ukuran(saka, tujuwan, jembar, dhuwur)` | Kecilkan/besarkan gambar |
| `potong_gambar` | `media.potong_gambar(saka, tujuwan, x, y, jembar, dhuwur)` | Potong gambar |
| `ireng_putih`, `puter_gambar`, `owahi_wujud` | `media.puter_gambar(saka, tujuwan, 90)` | Hitam-putih, putar, ganti wujud |
| `potong_swara`, `potong_tontonan` | `media.potong_swara(saka, tujuwan, wiwit, suwene)` | Potong suara/video |
| `jupuk_swara`, `gambar_cilik` | `media.gambar_cilik(video, tujuwan, wektu, jembar)` | Ambil suara, sampul video |

Contoh: `uji/fixtures/contoh-lama/olah_media/utama.jowo` dan contoh deterministik
Tahap 3B `uji/fixtures/contoh-lama/tahap3b_sistem_media/utama.jowo`.

## `layanan` — HTTPS, SQLite, kripto, WebSocket, OAuth2

Impor: `nganggo layanan`. Backend asli Linux dan Windows
jalan sejak v0.9.0 Tahap 3D (Windows: BCrypt +
Schannel + `sqlite3.dll` di samping `.exe`; Argon2id/PostgreSQL
ditolak jelas). Prasyarat Linux `libssl3 libsqlite3-0
libargon2-1`, PostgreSQL menambah `libpq5`. 101 fungsi di
`pustaka/layanan/utama.jowo`, logika asli di
`pustaka/layanan/*_asli.jowo`.

| Kelompok | API penting dan bentuk panggilan |
|---|---|
| HTTPS | `layanan.layani_https(port, sertifikat, kunci, pangolah)`, `layani_https_alamat(alamat, port, sertifikat, kunci, pangolah)`; TLS ≥1.2 |
| Sesi/CSRF | `gawe_sesi(sapa)`, `sesi_sapa(p)`, `metu_sesi(p)`, `kirim_karo_sesi(klien, kode, isi, tandha, aman)`, `atur_berkas_sesi(jalur)`, `tandha_csrf(p)`, `csrf_bener(p)`, `lolos_html(teks)` |
| Multipart | `cacah_bageyan(p)`, `jeneng_bageyan(p, i)`, `isi_bageyan(p, i)`, `jeneng_berkas_bageyan(p, i)`, `simpen_bageyan(p, i, wadhah)` |
| SQLite | `bukak_panyimpen(jalur) -> asil<panyimpen, tulisan>`, `lakokake(db, sql, [isian...])`, `takon_panyimpen(db, sql, [isian...])`, `wiwit/rampungake/batalake_rerembugan(db)`; selalu `?` |
| SQLite bertipe (v0.29.0) | `takon_panyimpen_typed(jalur, sql, isian: &dhaptar<json>) -> asil<dhaptar<dhaptar<json>>, tulisan>`, `lakokake_panyimpen_typed(...) -> asil<utuh, tulisan>` (cacah baris kena), varian `_ing(db, ...)` pegangan `bukak_panyimpen` untuk transaksi, varian `_bebarengan` | Isian json skalar diikat menurut jinisingnya, kolom kembali json bertipe (NULL = nul); NaN/tanpa wates dan json daftar/objek ditolak jelas sebelum perintah berjalan. Bisa tanpa Laras |
| PostgreSQL bertipe (v0.29.0) | `pg_takon_typed(sambungan, sql, isian: &dhaptar<json>, jinis_kolom: &dhaptar<tulisan>)`, `pg_lakokake_typed(sambungan, sql, isian)`, varian `_bebarengan(..., wates_ms)` parkir fiber | Parameter `$1..$n` tidak pernah ditempel ke SQL; hasil diurai menurut `jinis_kolom` (`utuh`/`pecahan`/`teks`/`bolean`, kosong = teks), NULL = nul; NaN/tanpa wates ditolak jelas |
| Sandi | `sandi_digawe(sandi) -> asil<tulisan, tulisan>`, `sandi_cocog(sandi, cithakan)`; Argon2id |
| WebSocket server | `websocket_ana(p)`, `tampani_websocket(klien, p)`, `waca_pesen(klien)`, `kirim_pesen(klien, isi)`, `nutup_websocket(klien)`, `waca_pesen_bita`, `kirim_pesen_bita`, `websocket_ping`, `nutup_websocket_kode`, `ngidini_asal_websocket(asal)` |
| PostgreSQL | `pg_bukak_pool(maks, wates_ms)`, `pg_jupuk_sambungan(pool)`, `pg_balekake_sambungan(s)`, `pg_tutup_pool(pool)`, `pg_takon(s, sql, isian)`, `pg_lakokake(...)`, versi `_nul`, `pg_cacah_baris/kolom(a)`, `pg_jeneng_kolom(a, kolom)`, `pg_kothak(a, baris, kolom)`, `pg_tutup_asil(a)`, transaksi `pg_*_rerembugan(s)`, `pg_migrasi(s, nomer, jeneng, sql)` |
| Byte/kode | `acak_bita(cacah)`, `base64url_saka_teks`, `teks_saka_base64url`, `heksa_saka_teks`, `teks_saka_heksa`, `heksa_saka_base64url`, `base64url_saka_heksa`, `berkas_dadi_base64url`, `base64url_dadi_berkas` |
| Kripto | `kripto_sha256/512(teks)`, `kripto_sha256/512_bita(data)`, `kripto_hmac_sha256(kunci, teks)`, `kripto_hmac_sha256_bita`, `padha_ajeg(a, b)`, `kripto_kunci_anyar()`, `kripto_enkripsi/dekripsi(kunci, teks)`, `kripto_enkripsi/dekripsi_bita`, `kripto_enkripsi/dekripsi_konteks(kunci, teks, konteks)`, `kripto_kunci_saka_sandi(sandi, uyah)` |
| WebSocket klien | `websocket_nyambung(url, wates_ms)`, `websocket_klien_kirim_teks/bita(tandha, data)`, `websocket_klien_waca(tandha, wates_ms)`, `websocket_klien_ping`, `websocket_klien_tutup`; `wss` terverifikasi, `ws` loopback |
| HTTP aman | `http_kirim(cara, url, [sirah...], isi, jinis_isi)`, `http_isi_pungkasan()`, `http_sirah_pungkasan(nama)`, `http_form([kunci, nilai...])`; pengalihan tidak diikuti |
| OAuth2 | `oauth2_pkce_verifier_anyar()`, `oauth2_pkce_tantangan(verifier)`, `oauth2_kahanan_anyar()`, `oauth2_nonce_anyar()`, `oauth2_url_idin(...)`, `oauth2_urai_alih(url, kahanan)`, `oauth2_tukar_kode(...)`, `oauth2_kredensial_klien(...)`, `oauth2_piranti_wiwit/takon(...)`, `oauth2_anyari(...)`, `oauth2_cabut(...)`, `oauth2_info_panganggo(titik, tandha)`, `oauth2_panemu(penerbit)`, `oauth2_isi(json, nama)`, `oauth2_isi_utuh(json, nama)`; tanpa JWT |

Contoh: `uji/fixtures/contoh-lama/tahap3d_layanan/` (deterministik Tahap 3D),
`uji/fixtures/contoh-lama/layanan_aman/`, `uji/fixtures/contoh-lama/kriptografi/`,
`uji/fixtures/contoh-lama/websocket_klien/`, `uji/fixtures/contoh-lama/oauth2/`,
`uji/fixtures/contoh-lama/produksi_postgres/`. Rincian bab 12.

## `webkit` — browser/trapan Linux WebKitGTK

Impor: `nganggo webkit`. Linux desktop saja, WebKitGTK 4.1, berat di
proot. Windows menolak jelas menunjuk `webview2`. 62 fungsi di
`pustaka/webkit/utama.jowo`; sejak v0.10.0 Tahap 3E jalan di
backend asli Linux tanpa rustc dari logika Jowo
`pustaka/webkit/asli.jowo` (4.281 baris) di atas WebKitGTK
sistem, backend Rust lama (riwayat ≤v0.33.0) dulu ada. Impor tanpa panggilan tidak
menyisipkan runtime.

| Kelompok | API penting dan bentuk panggilan |
|---|---|
| Keterangan/gaya | `webkit.nomer_undhakan()`, `carane_gambar()`, `gaya(nama)`, `gaya_berkas(jalur)`, `momot_maneh_gaya()`, `berkas_gaya()`, `galat_gaya()` |
| Jendela/navigasi | `webkit.jendela(id, judhul, jembar, dhuwur)`, `bukak(id, url)`, `momot_html(id, html)`, `bali/maju/momot_maneh/mandheg(id)`, `bisa_bali/bisa_maju/lagi_momot(id)`, `alamat(id)`, `judhul_kaca(id)`, `majune(id)`, `nomer_http(id)`, `kahanan(id)`, `galat(id)`, `mlaku()`, `tutup()` |
| JS/kadadeyan | `webkit.lakokake_js(id, js)`, `asil_js(id)`, `nalika_owah(id, aksi)`, `owah_pungkasan()`, `katon(id)`, `sawise(ms, aksi)` |
| Omah/unduhan | `atur_omah(id, tujuan)`, `omah(id)`, `unduh(id, url)`, `kahanan_unduhan(id)`, `majune_unduhan(id)`, `berkas_unduhan(id)`, `galat_unduhan(id)`, `wadhah_unduhan()`, `cacah_unduhan(id)`, `batalake_unduhan(id)` |
| Cari/proxy/setelan | `golek(id, pitakon)`, `atur_panggolekan(jinis, cithakan)`, `panggolekan()`, `atur_proxy(cara, uri, abaikan)`, `proxy()`, `bukak_setelan(id)`, `bukak_piranti(id)`, `katrangan_piranti(id)`, `uripake_maneh(id)`, `atur_pangeling(cara)`, `pangeling()` |
| TLS lokal | `katrangan_tls(id)`, `terusake_sertifikat_lokal(id)`; hanya localhost eksplisit |
| Trapan | `jendela_trapan(id, judhul, wadhah, jembar, dhuwur)`, `ndhaptarake_prentah(id, jeneng, aksi)`, `kirim_kadadeyan(id, jeneng, data_json)`, `isi_tulisan/utuh/pecahan/bolean/json(data, jeneng)` |

Contoh: `uji/fixtures/contoh-lama/browser_jowo/`. Untuk aplikasi desktop
HTML/CSS/JS yang juga harus jalan di Windows, pakai modul
`trapan` di bawah (contoh `uji/fixtures/contoh-lama/absensi_desktop/` sudah
pindah ke sana); `webkit` mentah tetap untuk browser khusus
Linux. Video di proot pernah crash karena bug WebKit; bukan
browser utama.

## `webview2` — browser Windows Microsoft Edge WebView2

Impor: `nganggo webview2`. Windows x64 saja. Butuh Microsoft Edge
WebView2 Runtime Evergreen terpasang dan `WebView2Loader.dll`
resmi di samping `.exe` (disalin juga untuk backend asli).
Belum didukung tanpa WebView2 Runtime, belum
terbukti PC Windows/Runtime/situs sungguhan. Linux menolak
menunjuk `webkit`; `gui` + `webview2` ditolak. 20 fungsi di
`pustaka/webview2/utama.jowo`; sejak v0.10.0 Tahap 3E jalan di
backend asli PE tanpa rustc dari logika Jowo
`pustaka/webview2/asli.jowo` (1.808 baris) di atas WebView2 COM
sistem, backend Rust lama (riwayat ≤v0.33.0) dulu ada.

| API | Bentuk panggilan | Kegunaan |
|---|---|---|
| `kasedhiya`, `nomer_undhakan`, `galat_pungkasan` | `webview2.kasedhiya() -> bolean` | Runtime/loader siap dan sebab gagal |
| `dialog_pesen` | `webview2.dialog_pesen(judhul, pesen)` | Dialog modal Indonesia untuk kegagalan klik |
| `jendela` | `webview2.jendela(id, judhul, jembar, dhuwur, profil)` | Satu jendela/proses; ukuran `utuh` |
| `bukak`, `momot_html` | `webview2.bukak(id, "https://example.com/")` | Alamat http/https jelas; HTML maks 2.000.000 byte |
| `bali`, `maju`, `momot_maneh`, `mandheg` | `webview2.bali(id)` | Navigasi toolbar/API |
| `bisa_bali`, `bisa_maju`, `lagi_momot` | `webview2.bisa_bali(id)` | Keadaan navigasi |
| `alamat`, `judhul_kaca`, `kahanan`, `galat` | `webview2.alamat(id)` | Keadaan halaman |
| `mlaku`, `tutup` | `webview2.mlaku()` | Putaran pesan sekali |

Contoh: `uji/fixtures/contoh-lama/browser_windows/utama.jowo`. Untuk aplikasi
desktop HTML/CSS/JS yang juga harus jalan di Linux, pakai modul
`trapan` di bawah; `webview2` mentah tetap untuk browser
khusus Windows.

## `trapan` — aplikasi desktop HTML/CSS/JS lintas platform

Impor: `nganggo trapan`. Sejak **v0.18.0**, modul utama ke-9:
satu API yang sama persis di Linux (GTK3 + WebKitGTK 4.1) dan
Windows x64 (Win32 + Microsoft Edge WebView2), model seperti
tampilan HTML/CSS/JavaScript lokal dari folder aset,
logika/validasi/data di Jowo, tanpa toolbar browser, tanpa
server, tanpa CDN. 13 fungsi di `pustaka/trapan/utama.jowo`
(blok `njero _trapan:`, satu sumber kebenaran); backend asli
dari logika Jowo `tp_*` di `pustaka/webkit/asli.jowo` (Linux)
dan `pustaka/webview2/asli.jowo` (Windows) di atas pustaka
sistem. (Riwayat: dulu ada cermin Rust oracle `__trapan_*`.)
Impor tanpa panggilan tidak menyisipkan runtime dan tidak
menyalin `WebView2Loader.dll`. Bab belajar lengkapnya
[22-trapan-lintas-platform.md](22-trapan-lintas-platform.md).

Prasyarat, di muka: Linux desktop + layar + WebKitGTK 4.1
(paket `libwebkit2gtk-4.1-0`), berat RAM di proot HP; Windows
butuh WebView2 Runtime Evergreen terpasang (tidak dibundel) +
`WebView2Loader.dll` resmi di samping `.exe`, dan **belum
didukung di Windows** karena Runtime tidak ada di sana.
Periksa `trapan.kasedhiya()` dulu; kegagalan apa pun
mengembalikan `salah`, mengisi `trapan.galat_pungkasan()`
bahasa Indonesia, dan contoh siap klik menampilkan
`trapan.dialog_pesen`, tidak hilang diam-diam.

| API | Bentuk panggilan persis | Kegunaan |
|---|---|---|
| `kasedhiya` | `trapan.kasedhiya() -> bolean` | Mesin WebView siap? Periksa dulu sebelum apa pun |
| `jendela` | `trapan.jendela(id: &tulisan, judhul: &tulisan, wadhah: &tulisan, jembar: utuh, dhuwur: utuh) -> bolean` | Jendela dari folder aset `wadhah` (harus ada `index.html`); ukuran `utuh` |
| `ndhaptarake_prentah` | `trapan.ndhaptarake_prentah(id: &tulisan, jeneng: &tulisan, aksi: fungsi(tulisan) -> tulisan) -> bolean` | Daftarkan perintah allowlist untuk `window.jowo.timbali` |
| `kirim_kadadeyan` | `trapan.kirim_kadadeyan(id: &tulisan, jeneng: &tulisan, data_json: &tulisan) -> bolean` | Kejadian + JSON Jowo -> `window.jowo.rungokake` |
| `isi_tulisan` | `trapan.isi_tulisan(data: &tulisan, jeneng: &tulisan) -> tulisan` | Kolom tulisan dari JSON perintah |
| `isi_utuh` | `trapan.isi_utuh(data: &tulisan, jeneng: &tulisan) -> utuh` | Kolom bilangan bulat |
| `isi_pecahan` | `trapan.isi_pecahan(data: &tulisan, jeneng: &tulisan) -> pecahan` | Kolom bilangan pecahan |
| `isi_bolean` | `trapan.isi_bolean(data: &tulisan, jeneng: &tulisan) -> bolean` | Kolom benar/salah |
| `isi_json` | `trapan.isi_json(data: &tulisan, jeneng: &tulisan) -> tulisan` | Kolom apa pun sebagai JSON mentah |
| `galat_pungkasan` | `trapan.galat_pungkasan() -> tulisan` | Sebab kegagalan terakhir, bahasa Indonesia |
| `dialog_pesen` | `trapan.dialog_pesen(judhul: &tulisan, pesen: &tulisan) -> bolean` | Dialog modal untuk kegagalan program yang diklik |
| `mlaku` | `trapan.mlaku() -> bolean` | Putaran pesan sampai jendela ditutup |
| `tutup` | `trapan.tutup() -> bolean` | Tutup jendela trapan |

Batas platform/backend: id jendela 1–63 aksara a-z, 0-9, `-`,
`_`, diawali huruf kecil/angka; nama perintah kosong/tidak sah
ditolak, mendaftarkan nama yang sama mengganti pangolah lama;
pangolah `fungsi(tulisan) -> tulisan` JSON masuk/keluar,
balasan `{"galat":"..."}` menolak Promise; **Windows v0.18.0
satu jendela trapan per proses** (jendela kedua gagal jelas),
Linux boleh banyak id. sejak v0.19.0 `gui`+`trapan` boleh di Windows hanya
berurutan (satu putaran pesan pada satu waktu, satu thread
UI; coba HTML dulu, gagal lalu native dalam proses yang
sama; `mlaku()` bersarang ditolak jelas; trapan tetap satu
jendela dan sekali `mlaku()` per proses; di Windows tetap
dialog lalu native karena tidak ada WebView2 Runtime),
sedangkan `trapan`+`webview2` tetap ditolak di Windows;
`trapan`+`webkit` di Windows dan
`trapan`+`webview2` di Linux gagal jelas karena modul khusus
platformnya salah target; di Linux `gui`+`trapan`/
`webkit`+`trapan` berbagi GTK yang sama. Keamanan: hanya aset
lokal folder aplikasi (halaman internet jauh tidak mendapat
`window.jowo`), perintah allowlist tanpa API
berkas/proses/jaringan generik, traversal/symlink
keluar/berkas tersembunyi/aset >32 MiB ditolak, CSP dan
navigasi luar dibatasi, pesan dan jawaban maksimum 256 KiB,
validasi selalu di Jowo. Aset masih folder di samping
binari/paket (ditemukan `wadhah_gawan("index.html")`), belum
ditanam ke binari. Lebih berat RAM daripada `gui` native;
untuk kontrol native ringan atau proot, pilih `gui`.

Contoh singkat (pola lengkapnya `uji/fixtures/contoh-lama/absensi_desktop/`):

```jowo
nganggo trapan

fungsi sapa(data: tulisan) -> tulisan:
    iki jeneng = trapan.isi_tulisan(data, "jeneng")
    yen jeneng == "":
        mbalekake "{\"galat\":\"Jeneng isih kosong\"}"
    mbalekake "{\"pesen\":\"Sugeng rawuh, " + json_lolos(jeneng) + "\"}"

yen ora trapan.kasedhiya():
    nulis_galat("Galat: " + trapan.galat_pungkasan())
    trapan.dialog_pesen("Belum bisa dibuka", "Mesin WebView trapan belum tersedia. Linux butuh WebKitGTK 4.1; Windows butuh WebView2 Runtime + WebView2Loader.dll di samping .exe; tanpa WebView2 Runtime belum didukung.")
    metu(1)

cocogake wadhah_gawan("index.html"):
    Kliru(e):
        nulis_galat("Galat: " + e)
        metu(1)
    Kasil(wadhah):
        yen trapan.jendela("utama", "Sapa", wadhah, 960, 620):
            trapan.ndhaptarake_prentah("utama", "sapa", sapa)
            trapan.mlaku()
```

Di JavaScript halaman lokalnya:
`await jowo.timbali("sapa", {jeneng: "Sari"})` dan
`jowo.rungokake("kasimpen", (c) => { ... })` untuk kejadian
dari `trapan.kirim_kadadeyan`.

## `gpu` — gambar 3D dengan kartu grafis Vulkan (v0.46.0)

Kegunaan: menggambar kubus 3D berputar memakai GPU lewat
Vulkan, dengan API Jawa sederhana. Di dalamnya modul ini
memanggil pustaka Vulkan sistem lewat FFI di dalam `bebaya`;
jendela Xlib di Linux, Win32 di Windows; shader SPIR-V ditanam.

```jowo
nganggo gpu

iki galat = gpu.bukak(&"Kubus Jowo", 800, 600)
yen galat != "":
    nulis_galat("Galat: " + galat)
    metu(1)
iki sudut = 0.0
nalika ora gpu.kudu_tutup():
    gpu.gambar_kubus(sudut)
    sudut = sudut + 0.01
gpu.tutup()
```

Fungsi: `versi()`, `kasedhiya()`, `bukak(judul, jembar,
dhuwur)`, `jeneng_piranti()`, `kudu_tutup()`,
`gambar_kubus(sudut)`, `galat()`, `tutup()`. `bukak` dan
`gambar_kubus` mengembalikan teks kosong bila berhasil atau
sebab kegagalan berbahasa Jawa.

Batas: butuh driver Vulkan; baru kubus berputar tanpa tekstur,
cahaya, model berkas, atau lampiran kedalaman; satu jendela per
proses; ubah ukuran jendela belum ditangani; Windows baru bukti
kompile. Penjelasan lengkap di
[32 — GPU Vulkan](32-gpu-vulkan.md).

## `zstd` — kompresi Zstandard (v0.48.0)

Kegunaan: mengompres tulisan menjadi rangka Zstandard yang
ditulis sebagai base64url tanpa padding, dan membuka rangka
itu kembali menjadi tulisan aslinya. Di dalamnya modul ini
memanggil pustaka Zstandard sistem lewat FFI di dalam
`bebaya` yang diaudit: `libzstd.so.1` di Linux,
`libzstd.dll` di Windows. Pustaka itu tidak dibundel Jowo;
di Linux pustaka itu milik sistem (paketnya dinyatakan
sebagai Suggests/Recommends paket Jowo, bukan syarat
pasang), di Windows `libzstd.dll` 64-bit diletakkan di
samping berkas program. Bila pustakanya tidak ada, program
tidak berhenti mendadak: `zstd.kasedhiya()` mengembalikan
`salah` dan sebabnya bisa dibaca lewat `zstd.galat()`.

```jowo
nganggo zstd

cocogake zstd.kompres(&"halo halo halo, iki tulisan sing diulang-ulang", 3):
    Kasil(ringkes):
        cocogake zstd.bukak(&ringkes, 1048576):
            Kasil(asli):
                nulis asli
            Kliru(sebab):
                nulis_galat(sebab)
    Kliru(sebab):
        nulis_galat(sebab)
```

Fungsi: `kasedhiya() -> bolean`, `versi() -> tulisan`,
`kompres(data, tingkat) -> asil<tulisan, tulisan>`,
`bukak(data, wates) -> asil<tulisan, tulisan>`, dan
`galat() -> tulisan`. `tingkat` 0 berarti tingkat baku
pustaka; tingkat yang lebih besar menghasilkan rangka yang
lebih kecil tetapi lebih lambat, tingkat negatif lebih
cepat tetapi rangkanya lebih besar. Masukan satu panggilan
paling besar 64 MiB. `wates` pada `bukak` adalah ukuran
hasil paling besar yang diterima dalam bita: rangka yang
hasilnya melebihi `wates` ditolak sebelum dibuka, supaya
data kecil yang mengembang menjadi sangat besar tidak
menghabiskan memori. Hasil buka harus tulisan UTF-8 sah;
data biner yang bukan tulisan tidak bisa dibuka menjadi
tulisan. Rangka di dalam tulisan base64url itu rangka
Zstandard biasa, jadi bisa dipertukarkan dengan alat
Zstandard lain sesudah base64url-nya diterjemahkan menjadi
bita, dan sebaliknya. Penjelasan lengkap dan aplikasi
contoh Arsip Jowo ada di
[33 — Kompresi Zstandard dan Arsip Jowo](33-zstd-arsip.md).

## `laras` — framework aplikasi web (v0.24.0, bertipe v0.29.0–v0.30.0)

Impor: `nganggo laras` (biasanya bersama `nganggo web` untuk
makro rute). Aplikasi satu binari persisten: rute web/API,
model binding, validasi/otorisasi, ORM SQLite/PostgreSQL,
migrasi/seeder ikut binari, auth/MFA, antrean job, scheduler,
workflow, cache/storage/surat, cithakan dan props halaman, WebSocket.
Laras hanya framework di atas inti `web`/`layanan`/`data`/
`sistem`/`skrip`; runtime async, mesin cithakan, dan query
bertipe milik inti dan bisa dipakai tanpa Laras. Sejak
v0.29.0 template `.cithakan` dikompile `jowo laras bangun`/
`mlaku`/`priksa` menjadi `cithakan_kompile.jowo` (jangan
diedit; stub dari `jowo laras gawe`, didaftarkan
`cithakan_kompile.ndhaftarake()` di `inti.jowo`), produksi
memakai fungsi render langsung, pangembangan tetap dinamis,
fallback template tidak aman dicatat + diperingatkan, dan
`LARAS_CITHAKAN_DINAMIS=1` saklar daruratnya; definisi model
di-cache bertipe dan query model memakai ikatan bertipe
layanan. Sejak v0.30.0 data template bertipe penuh adalah
jalan utama: pangolah membuat wangun data dan memanggil
`laras.cithakan_bertipe(klien, p, kode, jeneng, data_kaca)`
(pasangan render-nya `cithakan_render_bertipe(jeneng,
data_kaca, csrf)`), generator `jowo laras bangun`
memeriksa field/tipe template melawan wangun dan
mengompilenya menjadi render langsung (field hilang/salah
tipe ditolak pesan Jawa saat bangun), mode `pangembangan`
tetap dinamis dari data bertipe yang sama, dan API JSON
lama `laras.cithakan(...)`/`cithakan_render(...)` tetap
fallback kompatibilitas data dinamis. Model bertipe:
`laras.model_kabeh_bertipe(model, tuladha) ->
asil<dhaptar<T>, tulisan>` (urut id, tanpa relasi eager)
dan `laras.model_golek_bertipe(model, id, tuladha) ->
asil<mbokmenawa<T>, tulisan>`, dengan `tuladha` wangun
baris kosong penentu jinising hasil yang field-nya sesuai
kolom model termasuk `id`/`digawe`/`diowahi`/`dibusak`;
varian `model_kabeh_bertipe_saka`/`model_golek_bertipe_saka`
menerima fungsi pemetaan sel hasil generate. Watak
hasil generate `laras.CithakanBertipe` dan
`laras.ModelBertipe` bukan API yang ditulis tangan di
aplikasi. Panduan satu per satu: [27-laras.md](27-laras.md)
(bab 18 untuk v0.29.0, bab 19 untuk v0.30.0); contoh
lengkap `contoh-laras/`; CLI
`jowo laras gawe/mlaku/bangun/priksa`. Batas: SMTP belum ada,
siaran WebSocket push baru seproses, relasi eager bertipe
belum ada (rakit wangun bersarang di pangolah), dan angka
angka ukur v0.29.0/v0.30.0 tidak ditulis di sini.

## `skrip` — halaman situs scripting (v0.23.0)

Impor: `nganggo skrip`, hanya di berkas halaman situs yang
dilayani `jowo layani` (v0.23.0). Bukan modul program biasa:
kode tingkat atas halaman jalan setiap panjaluk, `skrip`
memberi panjaluk dan wangsulan panjaluk itu. Di luar
`jowo layani` tidak ada panjaluk yang dilayani. Bab lengkap
satu per satu: [26-situs-skrip.md](26-situs-skrip.md);
contoh lengkap `contoh-situs-skrip/` di akar repo
(`cd contoh-situs-skrip && jowo layani`, buka
`http://127.0.0.1:8767/`).

Kelompok API persisnya:

- Panjaluk: `cara`, `dalan`, `isi_dalan`, `isi_pitakon`,
  `pitakon_akeh`, `pitakon_utuh`, `isian`, `isian_utuh`,
  `isian_bolean`, `jinis_isi`, `isi_mentah`, `json_ana`,
  `json_teks`, `json_utuh`, `sirah`, `titipan`,
  `alamat_klien`, `skema`, `protokol`, `tandha_panjaluk`,
  `nonce_csp`, `arep_json`, `konfig`, `mode`, `pangembangan`.
- Sesi/CSRF: `sapa`, `sapa_teks`, `tandha_csrf`, `csrf_bener`,
  `csrf_isian`, `sesi_jupuk`, `sesi_simpen`, `sesi_busak`,
  `pesen_sapisan_simpen`, `pesen_sapisan_jupuk`, `gawe_sesi`,
  `metu_sesi`.
- Unggahan: `cacah_bageyan`, `jeneng_bageyan`,
  `jeneng_berkas_bageyan`, `jinis_bageyan`, `ukuran_bageyan`,
  `berkas_unggahan`,
  `simpen_unggahan(indeks, wadhah_relatif, ekstensi_diidini) -> asil`.
- Wangsulan: `sirah_pasang`, `titipan_pasang`,
  `titipan_busak`, `cara_diidini`, `miwiti`, `kirim`,
  `rampung`, `kaca`, `teks`, `json`, `json_saka`,
  `pesen_json`, `galat`, `galat_json`, `alih`, `alih_kode`,
  `kosong`, `berkas`, `berkas_tampil`,
  `cithakan(jeneng, data: &json) -> asil`,
  `cithakan_kaca(kode, jeneng, data: &json)`, `lolos`,
  `lolos_atribut`, `alamat_aman`, pembantu `html_*`.

Data cithakan jinising `json` dibuat lewat modul `data`
(`data.json_objek_kosong`, `json_atur`, `json_saka_tulisan/
utuh/bolean`, `json_dhaptar_kosong`, `json_tambah`; tanda
tangan persis di `pustaka/lawas/json.jowo`). Cithakan
`.cithakan` di `_cithakan/`: `{{ }}` diloloskan, `{{{ }}}`
mentah, `{# #}`, `{% yen/liyane/rampung %}`,
`{% kanggo ... ing ... %}`, `{% kalebu %}`, `{% komponen %}`,
`{% rangka %}`+`{% bageyan %}`/`{% panggon %}`, `{% csrf %}`.

Batas: tidak ada WebSocket di mode skrip,
spawn per panjaluk, paling banyak 512 kaca, badan
biner/streaming berbatas, kode halaman tepercaya bukan
sandbox multi-tenant, Windows satu worker; bukti
HP/internet publik v0.23.0 menyusul verifikasi
koordinator.

## Global modul privat `wadah` (sejak v0.42.0; dulu `jembar`, v0.29.0)

Modul yang diimpor boleh punya keadaan privatnya sendiri,
tanpa `nganggo` apa pun:

```jowo
wadah cache_kunci: dhaptar<tulisan> = []
wadah pungkasan: mbokmenawa<tulisan> = OraAna
```

`wadah` selalu privat modulnya: tandha awalan apa pun
(termasuk `publik`) ditolak, modul lain tidak bisa
mengaksesnya lewat `alias.jeneng`, dan nama sama antar-modul
tidak bertabrakan. Bentuk terbatas: skalar lama
(`utuh`/`tulisan`/`bolean` literal) plus
`dhaptar<T> = []` dan `mbokmenawa<T> = OraAna` dengan `T`
aman rekursif (skalar; wadah `dhaptar`/`mbokmenawa`/`peta`/
`asil`/`gandhengan` dari jinising aman; wangun/pamilih yang
isinya aman; `fungsi` tanpa tangkapan lifetime). Pinjaman/
lifetime, `fungsi_owah`/`fungsi_siji`, `dinamis`,
interior/bebarengan, `Pungkasan`, `gabungan`, dan jinising
umum belum tersubstitusi ditolak Hansip, langsung atau
tersembunyi di dalam `T`. Keadaan per proses (tiap worker
salinannya sendiri), cocok untuk cache proses seperti cache
rencana cithakan inti dan definisi model Laras; keadaan
bersama antar-worker tetap panyimpen bersama. Rincian:
[27-laras.md](27-laras.md) bab 18.

## Data bersama satu proses `wadah umom` (sejak v0.42.0)

`umom` adalah pengubah pendamping `wadah`, bukan kata
ke-58; jumlah kata khusus tetap 57. Bentuknya:

```jowo
wadah umom cacah: atom_utuh = gawe_atom(0)

fungsi nambah():
    tambah_atom(cacah, 1)

nambah()
nulis "Cacah umom:", waca_atom(cacah)
```

Bedanya dengan `wadah` biasa: `wadah` adalah salinan/cache
per proses atau worker, sedangkan `wadah umom` benar-benar
dipakai bersama dalam satu proses dan karena itu wajib
bertipe pengaman: `atom_utuh`, `tandha_atom`, `kancing<T>`,
`kancing_waca<T>`, `sapisan<T>`, atau `kancing_async<T>`.
Hansip menolak `wadah umom` bertipe biasa tanpa pengaman,
pengaman tanpa `umom`, dan penugasan ulang `wadah umom`;
nilai awalnya hanya dibuat dengan `gawe_*` dari literal.
Untuk data bersama antar proses atau antar mesin, pakai
penyimpanan bersama seperti database, bukan `wadah umom`.
Penjelasan pemula satu per satu ada di
[30-kata-kunci.md](30-kata-kunci.md) bagian `wadah`.

## Bawaan global yang sering dipakai bersama modul

Tanpa `nganggo`: `nulis`, `nulis_galat`, `takon`, `dawa`, `tambah`,
`lebokake`, `jupuk`, `ana_kunci`, `busak`, `kunci_kabeh`,
`dadi_tulisan`, `dadi_utuh`, `dadi_pecahan`, `tulisan_dadi_utuh`,
`tulisan_dadi_pecahan`, `utuh_dadi_pecahan`, `pecahan_dadi_utuh`,
`rakit_tulisan`, `ngandhut`, `wiwitan`, `aksara`, `potong_tulisan`,
`salinan`, `turu`, `metu`, `cacah_argumen`, `argumen`, `sakubeng`,
`sakubeng_utuh`, `berkas_ana`, `waca_berkas`, `nulis_berkas`,
`nambah_berkas`, `waca_bita`, `ukuran_berkas`, `waca_bita_bageyan`,
`simpen_bita`, `ganti_bita_bageyan`, `wadhah_gawan`, `dalan_gawan`,
`mesin_iki`. Bawaan bahasa v0.17.0 tanpa modul: drop
`pungkasi(x)` untuk watak `Pungkasan`, interior
`gawe_kothak`/`waca_kothak`/`pasang_kothak`/`ganti_kothak`/
`jupuk_kothak`, `gawe_owah_njero`/`karo_owah_njero`/
`karo_waca_owah_njero`, `gawe_kunci_waca`/`karo_waca_kunci`/
`karo_owah_kunci`, `gawe_tandha_atom`/`waca_tandha_atom`/
`ganti_tandha_atom`/`ganti_yen_tandha_atom`/`ganti_yen_atom`,
dan interior/atom di atas. (Riwayat: ulir lingkup
`lakokake_ulir_lingkup` dan ulir sungguhan lain dihapus di
v0.34.0; pakai async inti. `dinamis` jalan backend asli.) FFI backend asli menambah `ffi_bukak_pustaka`,
`ffi_simbol_ana`, `ffi_tutup_pustaka`, `ffi_daftar_bali`,
`ffi_batal_bali`, `penunjuk_kosong`, dan konversi `utuh32`/`utuh8`/
`pecahan32` (bab 14).

## Latihan kecil

1. Buka `pustaka/gui/utama.jowo`, temukan fungsi `tabel`, lalu tulis
   panggilan lengkapnya dari fungsi itu.
2. Buka `pustaka/layanan/utama.jowo`, temukan `kripto_enkripsi`, dan
   cocokkan dengan contoh kriptografi.
3. Pilih satu API yang belum ada di referensi ini, baca fungsinya di
   pustaka, dan periksa contohnya dengan Hansip sebelum memakai.

## Kesalahan umum

- **Memanggil API internal berawalan `_`.** Itu lapisan kompiler; tulis
  nama baku tanpa `_`.
- **Mengira fungsi `njero _alias:` boleh ditulis pengguna.** Tidak;
  FFI pengguna adalah `njero "nama.so":` atau `njero "nama.dll":`.
- **Mengira Hansip aman berarti API jalan di target.** Hansip tidak
  memeriksa target/pustaka sistem.
- **Mencari API di modul yang salah.** Panjaluk/wangsulan halaman situs
  skrip di `skrip` (v0.23.0, hanya di bawah `jowo layani`); SQLite/kripto di `layanan`, tabel
  CSV/JSON di `data`, proses/tanggal di `sistem`, browser Linux
  `webkit`, browser Windows `webview2`, aplikasi desktop
  HTML/CSS/JS lintas platform `trapan`.
