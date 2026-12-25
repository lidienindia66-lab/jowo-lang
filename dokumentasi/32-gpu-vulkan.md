# 32 — GPU Vulkan: menggambar 3D dengan kartu grafis

> Catatan versi: modul `gpu` hadir sejak Jowo v0.46.0.

## Apa itu modul gpu

Modul `gpu` membuat Jowo bisa menggambar 3D memakai kartu
grafis lewat Vulkan. Kamu menulis kode Jawa sederhana; di
dalamnya modul ini memanggil pustaka Vulkan sistem
(`libvulkan.so.1` di Linux, `vulkan-1.dll` di Windows) lewat
FFI yang berada di dalam `bebaya` yang diaudit. Jendela dibuat
dengan Xlib di Linux dan Win32 di Windows. Shader kubusnya
sudah ditanam di modul, jadi kamu tidak perlu memasang alat
shader apa pun.

Syaratnya: mesin harus punya driver Vulkan. Di Linux biasanya
paket driver kartu grafis atau `mesa-vulkan-drivers`; di
Windows driver kartu grafis yang sudah terpasang. Bila pustaka
Vulkan tidak ada sama sekali, program berhenti dengan galat
yang jelas. Bila pustakanya ada tetapi drivernya tidak ada,
`gpu.bukak` mengembalikan sebabnya dalam bahasa Jawa.

## Contoh terkecil: kubus berputar

```jowo
nganggo gpu

iki galat = gpu.bukak(&"Kubus Jowo", 800, 600)
yen galat != "":
    nulis_galat("Galat: " + galat)
    metu(1)
nulis "GPU:", gpu.jeneng_piranti()
iki sudut = 0.0
nalika ora gpu.kudu_tutup():
    iki sebab = gpu.gambar_kubus(sudut)
    yen sebab != "":
        nulis_galat("Galat: " + sebab)
        gpu.tutup()
        metu(1)
    sudut = sudut + 0.01
gpu.tutup()
```

Kompile dan jalankan:

```bash
jowo bangun inti.jowo
./inti
```

Contoh lengkapnya ada di folder `contoh-gpu/`. Argumen
`--priksa` pada contoh itu hanya mencetak versi Vulkan lalu
berhenti, berguna untuk memeriksa mesin tanpa membuka jendela.

## Fungsi-fungsinya

- `gpu.versi() -> tulisan` — versi loader Vulkan, misalnya
  `"1.3.275"`. Kosong bila tidak bisa dibaca.
- `gpu.kasedhiya() -> bolean` — benar bila versi Vulkan bisa
  dibaca.
- `gpu.bukak(judul, jembar, dhuwur) -> tulisan` — membuka
  jendela, memilih perangkat GPU pertama yang bisa menggambar
  dan menampilkan, lalu menyiapkan rantai tukar dan pipa
  gambar kubus. Mengembalikan teks kosong bila berhasil, atau
  sebab kegagalan. Ukuran jendela antara 64 dan 8192.
- `gpu.jeneng_piranti() -> tulisan` — nama GPU yang dipilih,
  sesudah `bukak` berhasil.
- `gpu.kudu_tutup() -> bolean` — benar bila pengguna meminta
  jendela ditutup. Panggil tiap putaran gambar.
- `gpu.gambar_kubus(sudut) -> tulisan` — menggambar satu
  pigura kubus berputar sebesar `sudut` radian lalu
  menampilkannya. Mengembalikan teks kosong bila berhasil.
- `gpu.galat() -> tulisan` — galat terakhir yang dicatat modul.
- `gpu.tutup()` — menutup semua sumber daya GPU dan jendela.
  Aman dipanggil sesudah `bukak` gagal sebagian.

## Cara kerjanya

Di balik API sederhana itu modul ini melakukan langkah Vulkan
yang sebenarnya: membuat instansi dan permukaan jendela,
memilih perangkat fisik yang punya antre grafis dan bisa
menampilkan, membuat perangkat logis, rantai tukar, lintasan
render, pipa grafis dengan shader SPIR-V yang ditanam,
panyangga vertex kubus 36 vertex, lalu tiap pigura mengambil
gambar rantai tukar, merekam prentah gambar, mengirimnya ke
antre GPU, dan menampilkan hasilnya. Matriks putaran dikirim
lewat push constant.

## Batas yang jujur

- Baru kubus berputar: belum ada tekstur, cahaya, model dari
  berkas, atau lampiran kedalaman. Sisi belakang disembunyikan
  dengan culling.
- Satu jendela dan satu perangkat per proses.
- Ukuran jendela tetap sesudah dibuka; mengubah ukuran jendela
  belum ditangani.
- Jalur Windows baru terbukti terkompile; belum terbukti jalan
  di PC Windows sungguhan.
- Di lingkungan tanpa GPU sungguhan, misalnya sebagian
  lingkungan Linux di HP, driver Vulkan bisa tidak ada atau
  lambat. Galatnya dilaporkan jelas, tidak hilang diam-diam.
