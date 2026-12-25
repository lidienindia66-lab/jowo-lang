# Jowo v0.6.0 — Tahap 3A: JSON, Tanggal, Unicode, dan Data Pindah

> **Ringkasan:** Catatan rilis **Jowo v0.6.0** (19 Desember 2026),
> versi yang berlaku sekarang. Isi utama: Tahap 3 pustaka pindah per
> modul dimulai dari modul pertama sesuai urutan rencana — **JSON,
> tanggal, Unicode, dan data/papan**. Deklarasi API keempatnya kini
> terlihat di berkas `.jowo` pustaka dan logika backend aslinya
> ditulis dalam Jowo, sehingga program yang memakainya bisa
> dikompile `--backend=asli` Linux x86_64/aarch64 dan PE Windows
> tanpa `rustc`. Sintaks, API publik, dan baseline API tidak
> berubah; backend Rust tetap fitur penuh. Ini **bukan** lepas Rust
> total dan bukan seluruh Tahap 3 selesai. Bukti baru VM/Wine/qemu;
> HP ARM64 dan PC Windows sungguhan untuk v0.6.0 belum
> terbukti.

19 Desember 2026. Rilis Tahap 3A di atas v0.5.2, atas pilihan
pemilik melanjutkan Tahap 3 pustaka pindah per modul.

## Yang benar-benar pindah

Baseline API tidak berubah (data 26, JSON 26 + `tulisan_kosong`,
tanggal 32 + `MENIT_SADINA`, Unicode 13 + `kosong`). Nama publik
utama dan shim lama sama persis: `data.*`/`dhata.*`,
`data.json_*`/`json.*`, `sistem.wektu_*`/`tanggal.*`, dan
`data.aksara_*`/`unicode.*`, termasuk alias lama data
(`sel`, `sel_angka`, `jumlah`, `rata_rata`, `kelompokake`,
`sel_csv`).

| Bagian | Deklarasi satu sumber kebenaran | Logika backend asli |
|---|---|---|
| Data/papan | `pustaka/data/papan.jowo` (`njero _data`, 26 deklarasi) | `pustaka/data/asli.jowo` fungsi `dat_*` |
| JSON bertipe | `pustaka/lawas/json.jowo` (`njero _json`, 26 deklarasi) | `pustaka/data/asli.jowo` fungsi `jsn_*` |
| Unicode | `pustaka/lawas/unicode.jowo` (`njero _unicode`, 13 deklarasi) | `pustaka/data/asli.jowo` fungsi `uni_*` |
| Tanggal | `pustaka/lawas/tanggal.jowo` (`njero _tanggal`, 32 deklarasi) | `pustaka/sistem/asli.jowo` fungsi `wektu_*` |

- Tabel statis Rust untuk `data`/`json`/`tanggal`/`unicode` di
  `src/pustaka.rs` dihapus; registry API dibangun dari blok `njero`
  di berkas `.jowo` di atas, sama seperti gui/webkit/webview2/
  layanan. Suite `uji/njero_e2e.py` membandingkan deklarasi itu
  persis dengan baseline beku v0.1.3.
- `pustaka/data/asli.jowo` 3.391 baris (163 deklarasi) dan
  `pustaka/sistem/asli.jowo` 645 baris (38 deklarasi) adalah logika
  Jowo nyata, bukan facade: parser/serializer JSON bertipe, parser
  CSV RFC 4180, parser JSON lama papan, operasi/statistik/ekspor
  papan, baca/tulis berkas papan, tabel kasus Unicode penuh, dan
  kalender/ISO 8601/zona tanggal. Kompiler memuat berkas itu dari
  folder `pustaka/` satu versi hanya bila program memakai extension
  atau tipe terkait; berkas hilang gagal jelas menyebut jalurnya,
  bukan fallback diam-diam. Isi berkas ikut kunci cache.
- Jalur backend asli tidak memakai `native/data.rs`,
  `native/json.rs`, `native/tanggal.rs`, atau `native/unicode.rs`.
  Backend Rust tetap memakai keempat runtime native itu dengan
  perilaku lama, jadi tidak ada fitur yang turun demi migrasi.
- Representasi internal backend asli `__Json`, `__Papan`, dan
  `__Tanggal` menjaga tampilan Debug sama backend Rust
  (`Objek([...])`, `TabelJowo { kolom, baris, galat }`,
  `JowoTanggal { epoch_milidhetik, geser_dhetik }`). Nama internal
  itu bukan API publik. Mutasi `&owah json` bekerja pada variabel,
  field wangun, elemen dhaptar, dan parameter deklarasi.
- Return lama `utuh_lawas` (`akeh_baris`, `akeh_kolom`, `etung`,
  `kothak_utuh`) tetap `utuh` bagi pengguna dan dikonversi jenuh
  seperti `as i64` backend Rust; indeks papan tetap boleh `utuh`
  atau `pecahan` bulat seperti sebelumnya.
- Unicode backend asli kini penuh sama backend Rust: titik kode,
  bukan grapheme, tanpa normalisasi; kasus besar/kecil termasuk
  pemetaan multi-aksara (`ß` menjadi `SS`, ligatur mengembang,
  `İ` menjadi `i` + titik gabung), sigma akhir Yunani kontekstual,
  dan spasi Unicode penuh untuk `resik*`.
- Tanggal backend asli disamakan pesan galat dan batasnya dengan
  backend Rust: kabisat abad, tahun 1–9999, geser detik, pecahan
  detik, semua bentuk zona ISO, overflow epoch/tambah, pola format
  Unicode, dan jepit `saiki_utc`. Zona lokal Linux backend asli
  tetap membaca TZif `/etc/localtime` atau jalur mutlak `TZ`; nama
  zona seperti `Asia/Jakarta` dan aturan POSIX TZ belum diurai di
  jalur itu. Windows memakai overlay Win32 yang sudah ada.

Yang masih primitif/runtime inti, dinyatakan jujur: alokasi,
refcount/copy-on-write, byte tulisan, format pecahan, baca/tulis
berkas atomik, jam sistem `wektu_epoch_ms_saiki`, zona lokal
Windows, dan intrinsik `__asli_*` yang aman. Tidak ada unsafe bebas
yang bocor ke kode pengguna.

## Yang belum pindah

Tahap 3 adalah multi-rilis. Modul berikutnya yang belum pindah,
sesuai urutan rencana:

1. sistem/proses/media;
2. web/HTTP/TCP;
3. layanan (OpenSSL, SQLite, Argon2, libpq);
4. GUI/WebKitGTK di Linux;
5. GUI/WebView2 di Windows.

Kompiler Jowo sendiri masih ditulis Rust, backend Rust tetap
bawaan fitur penuh, dan belum ada self-hosting/bootstrap. Jangan
membaca rilis ini sebagai “Jowo sudah lepas Rust total”.

## Contoh baru

`contoh/tahap3a_data/utama.jowo` deterministik (tidak membaca jam
sekarang, tidak menulis berkas): papan CSV saring/urut/statistik/
ekspor CSV+JSON, JSON bertipe dengan utuh besar persis dan mutasi,
tanggal kabisat + geser zona + format pola, dan Unicode aksara Jawa
+ kasus penuh + spasi Unicode. Keluarannya sama di backend Rust,
backend asli Linux, PE/Wine, dan aarch64/qemu.

```bash
jowo contoh/tahap3a_data/utama.jowo
jowo --backend=asli -o tahap3a contoh/tahap3a_data/utama.jowo
./tahap3a
jowo --backend=asli --target x86_64-pc-windows-gnu -o tahap3a.exe contoh/tahap3a_data/utama.jowo
```

## Regresi baru dan bukti pengujian

- `uji/tahap3a_e2e.py`: **14/14 lulus, 0 gagal, 0 dilewati** di VM.
  Program yang sama dikompile backend Rust lawan backend asli dan
  stdout/stderr/kode keluar/berkas keluaran dibandingkan persis
  untuk papan dasar, galat/batas papan, JSON papan + berkas atomik,
  JSON bertipe + galat, mutasi JSON di variabel/field/dhaptar/
  parameter, tanggal/zona/kabisat/batas, dan Unicode. Backend asli
  dikompile dengan jebakan `rustc`/`cc`/`gcc`/`clang`/`as`/`ld`
  untuk membuktikan tidak ada alat luar yang dipanggil. Contoh
  Tahap 3A juga lulus PE di Wine dan aarch64 di qemu, dan
  `data/asli.jowo` yang hilang gagal jelas menyebut jalurnya.
- `uji/struktur_pustaka_e2e.py`: **43/43 lulus** (pohon pustaka
  persis 30 berkas `.jowo`, rapikake/peling semua berkas bersih).
- `uji/njero_e2e.py`: **42/42 lulus**, termasuk deklarasi
  data/json/tanggal/Unicode persis baseline v0.1.3.
- `uji/json_tanggal_unicode_e2e.py`: **39/39 lulus**.
- `uji/backend_asli_e2e.py`: **47 lulus, 0 gagal**;
  `uji/backend_pe_e2e.py`: **47 lulus, 0 gagal** di Wine.
- `uji/modul_ringkas_e2e.py`: **30/30 lulus**;
  `uji/hansip_e2e.py`: **69/69 lulus**;
  `uji/modul_e2e.py`: **40/40 lulus**;
  `uji/typeck_e2e.py`: **94/94 lulus**.
- `cargo test --release`: **12/12 lulus**.

Ini bukan regresi penuh semua suite. Bukti di atas adalah
VM/Wine/qemu-aarch64, **bukan** HP Redmi A5 atau PC
Windows sungguhan untuk v0.6.0.

## Paket penuh v0.6.0

Paket v0.5.2 tidak ditimpa. Rilis penuh v0.6.0 setara pola v0.5.2:
uji Windows satu klik, Windows AMD64, Linux x86_64, aarch64,
`.deb` ARM64 dan source terpisah, skrip pasang/uji 0.6.0, SHA256,
dan dokumentasi Indonesia. Folder `pustaka/` wajib satu versi
dengan binari `jowo`/`jowo.exe`; jangan mencampur pustaka v0.5.2
dengan binari v0.6.0 karena logika Tahap 3A ada di
`pustaka/data/asli.jowo` dan `pustaka/sistem/asli.jowo`.

Cara uji pengguna:

`UJI-JOWO.bat`. Hasil diharapkan `HASIL: LULUS`, termasuk kompile
dan jalan contoh Tahap 3A backend asli.

HP Linux ARM64, `.deb` dan skrip pasang dalam satu folder:

```bash
bash pasang-jowo-0.6.0.sh
bash uji-jowo-0.6.0.sh
```

Skrip pasang/uji versi lama hanya untuk versinya sendiri; jangan
memakai skrip 0.5.2 untuk paket 0.6.0.
