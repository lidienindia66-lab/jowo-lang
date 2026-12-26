# Rencana Hansip dan Optimasi Jowo v0.17.0

> **Arsip historis.** Dokumen kerja masa itu; isinya
> catatan perencanaan/pengukuran pada versinya, bukan
> petunjuk untuk Jowo sekarang. Keadaan sekarang ada di
> README.md dan dokumentasi/.

Dokumen kerja tahap sesudah v0.16.0. Urutan yang dipilih pengguna:
lifetime bernama, analisis aliran MIR, closure/async, drop/variansi,
Send/Sync dan mutasi interior, lalu korpus diferensial besar; ditambah
pembuangan runtime yang tidak terjangkau dan optimasi menyeluruh agar
Jowo dan Hansip mendekati Rust secara terukur.

## Prinsip

- Program lama tetap jalan; pola lama memakai elision lifetime yang
  aman. Perubahan semantik yang tak terhindarkan harus galat jelas
  dengan cara ndandani, bukan diam-diam berubah arti.
- Backend asli tetap bawaan tanpa Rust/LLVM. Cermin Rust oracle hanya
  untuk paritas arsitektur dan mode kompatibilitas eksplisit.
- Keselamatan Hansip tidak dikorbankan demi kecepatan atau ukuran.
  Dead stripping konservatif: akar tak langsung (callback, FFI,
  trait/generik, trap, inisialisasi/penutup, async/ulir, sinyal,
  platform, rodata/data, fungsi sebagai nilai) selalu dipertahankan.
- Sisa celah Hansip dilaporkan apa adanya.
- Paket pengguna tanpa hex editor: IDE berikon desktop dan `jowo`
  inti, pendamping `jowo-ngarep`/`jowo-rust` dijelaskan terus terang.
  `.deb` dan source terpisah, zip berversi, skrip hanya versinya.

## Tahap

1. Lifetime bernama: sintaks, elision, hubungan parameter ke hasil,
   beberapa parameter, `wangun`/`pamilih` berisi pinjaman, generik dan
   `watak` bounds, closure, async, `dinamis`.
2. Analisis aliran MIR/CFG: liveness per ekspresi/temporer, loan
   regions, cabang/loop/return/trap, pinjaman bersyarat, reborrow dan
   two-phase, partial move/init/drop state, place/provenance.
3. Closure menangkap `&`/`&owah`/move dan field terpisah; kelas
   Fn/FnMut/FnOnce setara kebutuhan Jowo; async melacak pinjaman
   melewati `ngenteni`, lifetime future, Send/Sync future.
4. Drop deterministik, drop order, drop check/may-dangle, variansi dan
   outlives; audit refcount/COW/salinan pragmatis agar aliasing tidak
   ditutupi.
5. Send/Sync setara auto-trait untuk ulir/async/FFI/callback; mutasi
   interior aman setara Cell/RefCell/atomik; fondasi unsafe hanya bila
   perlu dan dibatasi Hansip, tanpa unsafe bebas.
6. Korpus diferensial besar melawan rustc, fuzz terstruktur, suite
   permanen, regresi penuh, bootstrap gen2=gen3.
7. Dead stripping runtime berbasis grafik keterjangkauan dan optimasi
   Hansip/kompiler/backend/runtime; benchmark adil lawan oracle Rust
   dan Rust tangan `-O` ter-strip; binari tidak membengkak dari
   v0.16.0.

## Penerimaan

- Hansip dan kompile mendekati oracle Rust secara dramatis; runtime
  umum mendekati Rust/backend Rust tanpa regresi besar; binari lebih
  kecil dari v0.16.0. Angka persis dan bottleneck dilaporkan bila
  target belum tercapai.
- Editor aarch64 tampil di qemu/Xvfb tanpa SIGBUS, editor x86_64 di
  Xvfb, Windows di Wine/`UJI-JOWO`, ekstraksi bersih, pasang HOME
  pura-pura, skrip uji terhadap paket persis, SHA cocok.
- Bukti HP/PC Windows hanya sesudah pengguna menguji; VM/qemu/Wine
  tidak disebut bukti perangkat sungguhan.

## Status pelaksanaan v0.17.0

Ditandai sesudah tahap-tahap di atas dikerjakan; angka dan
batas persisnya di
catatan rilis versi itu dan
[PROFIL-HANSIP-OPTIMASI-0.17.0.md](PROFIL-HANSIP-OPTIMASI-0.17.0.md).
Koordinator memperbarui angka final dan gerbang paket persis
(ekstraksi bersih, pasang HOME pura-pura, skrip uji terhadap
paket persis, SHA) sebelum rilis dinyatakan selesai.

Selesai pada tahap ini:

1. **Lifetime bernama** — sintaks `'a`, elision lama tetap,
   hubungan parameter ke hasil, beberapa parameter, holder
   `wangun`/`pamilih`, generik dan batas `watak`, jinising
   cekelan seperti pengikat `for<'a>`, `dinamis<'a, ...>`,
   `tembe<'a, T>`, `'selawase`, `'_`. Suite
   `uji/lifetime_mir_e2e.py`.
2. **Analisis aliran MIR/CFG** — liveness per
   ekspresi/temporer, loan regions, cabang/loop/return/trap,
   pinjaman bersyarat, reborrow/two-phase, partial
   move/init/drop state, place/provenance. Suite yang sama.
3. **Closure/async** — tangkapan eksplisit `nyekel(...)` per
   perangan, kelas Fn/FnMut/FnOnce dengan koersi hanya naik,
   async berlifetime dan pinjaman melewati `ngenteni`. Suite
   `uji/closure_async_send_sync_e2e.py`.
4. **Drop/variansi** — watak `Pungkasan`/`pungkasi(x)`,
   urutan drop deterministik, drop check/may-dangle, variansi
   dan outlives, penolakan salinan untuk jinising
   ber-`Pungkasan`/interior. Suite `uji/drop_interior_e2e.py`.
5. **Send/Sync dan mutasi interior** — `BisaBareng` di
   samping `BisaKirim`, ulir lingkup, interior aman
   `kothak`/`owah_njero`/`kunci_waca`/`tandha_atom` + CAS
   tanpa guard berlifetime/UnsafeCell yang diekspos dan tanpa
   `unsafe` bebas. Suite closure/drop di atas.
6. **Korpus diferensial** — generator terstruktur pasangan
   `.jowo`/`.rs`, klasifikasi wajib
   SEPAKAT/LEBIH-KETAT/LEBIH-LONGGAR/DI-LUAR-SUBSET/BUG,
   gagal bila BUG > 0, mode cepat bawaan sekitar 600 kasus
   dan `--penuh` 5.000+ di `uji/diferensial_rustc_e2e.py`,
   terdaftar di `uji/kabeh.py` dengan binari Jowo asli sebagai
   yang diuji dan oracle Rust sebagai pembanding. Bootstrap
   gen2=gen3 dan regresi penuh adalah gerbang koordinator
   pada paket persis.
7. **Dead stripping dan optimasi** — DCE cabang konstan mati,
   dead stripping IR konservatif pada akar tak langsung,
   dalan cepat `cithak`/`dadi_tulisan`, append tulisan di
   tempat, devirtualisasi cekelan dikenal, pembebas khusus,
   inline daun. Suite `uji/optimasi_runtime_017_e2e.py`.
   Hasil spesialis VM: halo 74.144 -> 12.560 bita, editor
   798.440 -> 704.232 bita, kompile halo 103,8 -> 25,2 ms,
   tulisan 949,9 -> 70,0 ms, peta 285,5 -> 155,5 ms, alokasi
   439,1 -> 119,5 ms, cekelan 213,9 -> 139,1 ms, fib 87,3 ->
   76,1 ms, loop umum datar.

Sisa jujur, belum selesai dan tidak diklaim:

- **Masih ada batasnya.** Korpus diferensial adalah subset
  terstruktur dengan kelas DI-LUAR-SUBSET.
- Async/ulir/`dinamis` dan deklarasi/holder/cara berlifetime
  bernama tetap ditolak jelas di backend asli
  dan lewat backend rust; `tembe` tidak `BisaKirim`;
  cekelan tersimpan yang berpinjaman ditolak; executor tetap
  satu ulir kooperatif.
- Drop pada trap backend asli tidak menjalankan `Pungkasan`
  (seperti abort); panik backend rust yang unwinding
  menjalankannya.
- Siklus refcount tidak dijanjikan dipungkasi; `ringkih<T>`
  (weak) belum ada.
- Hapus massal `peta` masih O(n²).
- HRTB umum di luar pengikat jinising cekelan, GAT, blanket
  impl, specialization, const generics, iterator malas, dan
  makro belum ada.
- Bukti v0.17.0 baru VM/qemu/Wine. Editor aarch64
  qemu/Xvfb, editor x86_64 Xvfb, Windows Wine/`UJI-JOWO`,
  ekstraksi bersih, pasang HOME pura-pura, skrip uji paket
  persis, dan SHA adalah gerbang koordinator; HP
  ARM64/PC Windows belum terbukti sampai pengguna
  menguji.
