# Catatan Jowo v0.20.0 — tujuh belas kata kontekstual

Tanggal: 21 Desember 2026. Rilis bahasa di atas v0.19.2
optimasi modulo/pembagian konstanta dan v0.19.1 performa IDE.
Atas pilihan pengguna, semua 17 kata cadangan diaktifkan:
`tetep`, `publik`, `modul`, `makro`, `bebaya`, `njaba`,
`ngasilake`, `coba`, `gabungan`, `paket`, `gawan`, `ngendi`,
`dhewe`, `tandha`, `abstrak`, `warisan`, dan `aman`.

Hitungan kata khusus menjadi **57 aktif/kontekstual + 0
cadangan**: 21 kata inti, 6 kata resmi tambahan, dan 30 kata
kontekstual. Ini bukan 57 kata inti. Ketujuh belas kata baru
kontekstual dan tidak dipesan lexer; nama lama sebagai variabel,
parameter, perangan, deklarasi, dan panggilan biasa di posisi
lain tetap jalan.

## Sintaks final

- `tetep WATES: utuh = 100` — konstanta lokal/tingkat
  berkas/modul, dievaluasi saat kompile dari ekspresi konstanta
  aman; tidak bisa ditugasi ulang atau dipinjam `&owah`.
- `modul itungan:` + `publik deklarasi ...` — modul sebaris
  beruang nama sendiri, boleh bersarang; anggota privat secara
  bawaan dan `publik` membuka akses luar. Modul berkas lama tetap
  terbuka untuk kompatibilitas.
- `makro gawe_salam(jeneng: nama, teks: ekspresi):` +
  `gawe_salam!(salam_arin, "Halo, Arin")` — makro deklaratif
  higienis parameter `nama`/`ekspresi`/`blok`/`jinising`, batas
  kedalaman 32 dan total ekspansi 4096, bukan tempel teks bebas.
- `bebaya:` — blok berisiko terbatas. `njaba "libc.so.6":`
  deklarasi FFI pengguna; non-`aman` hanya dipanggil di `bebaya`
  atau lewat pembungkus biasa yang diaudit. `gabungan Nilai:`
  union skalar Copy satu kata muatan rata 8; konstruksi tepat
  satu perangan dan baca/tulis perangan hanya di `bebaya`.
  `aman deklarasi` dibuktikan Hansip transitif; `aman` pada
  `njaba` adalah janji penulis atas tanda tangan C.
- `deklarasi angka(...) -> ngasilake<utuh>:` + `ngasilake i` —
  generator malas, keadaan lokal bertahan, dipakai `kanggo` dan
  `sabanjure() -> mbokmenawa<T>`.
- `coba:` + `yen kliru e:` — hanya `?` di awak `coba` yang
  ditangkap penangan; trap pemrograman tidak ditangkap diam-diam.
- `nganggo paket.itungan` dan `nganggo dhewe.alat` — dependensi
  lokal nyata dari `jowo.proyek` (`versi`, `paket.<nama> =
  jalur@syarat` persis/`^`/`~`), `jowo kunci` menulis
  `jowo.kunci`, anggota paket privat kecuali `publik`, `dhewe`
  akar paket sendiri. Registry internet belum ada.
- `jeneng: tulisan gawan "kanca"` — nilai bawaan parameter,
  cara, dan perangan; dievaluasi di titik panggilan/konstruksi.
- `-> T ngendi T: BisaUrut:` — batas generik gaya where, sama
  dengan batas sebaris.
- `tandha njaba:` + `mandheg njaba`/`terusake njaba` — label
  perulangan; label tidak dikenal/duplikat/menyeberangi
  deklarasi/closure/async ditolak.
- `abstrak wangun Kewan:` + `wangun Kucing warisan Kewan:` —
  bentuk dasar abstrak berperangan dan cara; cara abstrak wajib
  dilengkapi, menimpa cara konkret wajib `warisan deklarasi`.
  `watak` tetap janji kemampuan tanpa perangan warisan.

Penjelasan satu per satu, galat Hansip, batas, dan migrasi nama
lama ada di `dokumentasi/23-tujuh-belas-kata-v0200.md`. Contoh
aktif ada di `contoh/03-kontekstual/12-tetep.jowo` sampai
`28-aman.jowo`, proyek paket di `21-paket-dhewe/`; folder
`contoh/04-cadangan/` dan label BELUM AKTIF sudah hilang.
Komentar contoh berbahasa Indonesia; kode dan keluaran berbahasa
Jawa.

## Keamanan dan batas jujur

- Penyalahgunaan ditolak Hansip dengan `Bosok! Kode mu bosok!`,
  sebab, dan `Ndandani:` berbahasa Jawa. Galat lingkungan tidak
  disebut Bosok.
- `bebaya` tidak mematikan Hansip: tipe, pinjaman, dan drop tetap
  diperiksa. Operasi berisiko bentuk baru hanya di `bebaya`;
  `aman deklarasi` dibuktikan, bukan label yang dipercaya.
- `njero` lama tetap tepercaya/aman demi kompatibilitas pustaka
  dan kode lama. Karena itu `bebaya` adalah batas audit bentuk
  baru, bukan bukti seluruh program bebas FFI tak tergerbang.
- `gabungan` bukan layout union C, tidak diteruskan by-value ke
  C, dan perangan heap/silihan/cekelan/`dinamis` ditolak.
  `pamilih` tetap cara aman utama.
- Builtin penunjuk mentah hanya di `bebaya`
  (`penunjuk_maca_utuh(p)`, `penunjuk_tulis_utuh(p, nilai)`,
  `penunjuk_maca_bita(p)`, `penunjuk_tulis_bita(p, nilai)`,
  `penunjuk_geser(p, offset)`); penunjuk kosong atau alamat
  `utuh` tidak rata 8 trap 101, alamat sembarang tetap tanggung
  jawab penulis `bebaya`.
- Paket hanya dependensi jalur lokal; belum ada registry
  internet. `tetep` dhaptar/tuple konstanta belum didukung.
  Referensi parameter/lokal generator ditolak agar tidak
  menggantung; lokal generator ber-`Pungkasan` ditolak (parameter
  ber-`Pungkasan` boleh dan didrop bersama generator).
  `abstrak wangun` tidak bisa `warisan` dari abstrak lain;
  rantai turunan lewat wangun turunan didukung.
- IDE Hitam Perak performa v0.19.1 tetap; pewarnaan dan struktur
  mengenal sintaks baru, tanpa button palsu. Aset IDE dan
  `pustaka/` wajib di samping binari satu versi. HTML Windows
  butuh WebView2 Runtime dan tidak jalan tanpa WebView2 Runtime tanpa
  runtime itu; mode Otomatis jatuh ke native cadangan.
- Paket pengguna tanpa hex editor. Skrip/paket v0.19.2 dan lebih
  lama jangan dipakai untuk v0.20.0.

## Bukti dan batas

Angka suite VM Linux x86_64 rilis ini: kata17 84/84, contoh
kata 279/279, Hansip 69/69, modulo konstanta 10/10, IDE v0.20.0
69/69, Tahap 4A 459/459, Tahap 4B 777/777, Tahap 4C 48/48,
Tahap 4D 64/64 (termasuk bootstrap gen2=gen3 byte-identik VM
Linux x86_64), Tahap 5 19/19. Subset contoh 17 kata jalan di
qemu-aarch64 dan Wine; kompiler aarch64 dan Windows melaporkan
`jowo 0.20.0` di qemu/Wine. Ekstraksi bersih zip Linux, HOME
pura-pura, proyek paket lokal + `jowo kunci`, audit paket, dan
SHA-256 lulus; paket v0.19.2 utuh tidak tertimpa.

Bukti v0.20.0 baru VM/Xvfb/qemu/Wine. HP aarch64 sungguhan,
PC Windows belum terbukti untuk v0.20.0 sebelum
pengguna menguji dengan `bash pasang-jowo-0.20.0.sh` lalu
`bash uji-jowo-0.20.0.sh` di Ubuntu HP, dan zip uji Windows di
Riwayat IDE v0.19.1 lancar di HP dan kompile tiga
target berhasil bukan bukti v0.20.0.
