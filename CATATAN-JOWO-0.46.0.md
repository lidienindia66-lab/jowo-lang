# Catatan Jowo v0.46.0

## Yang baru: modul GPU Vulkan

Jowo sekarang punya modul `gpu` untuk menggambar 3D dengan
kartu grafis lewat Vulkan:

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

- API Jawa sederhana: `versi`, `kasedhiya`, `bukak`,
  `jeneng_piranti`, `kudu_tutup`, `gambar_kubus`, `galat`,
  `tutup`.
- Di dalamnya Vulkan sungguhan: instansi, permukaan jendela
  Xlib/Win32, pemilihan perangkat, rantai tukar, lintasan
  render, pipa grafis, shader SPIR-V yang ditanam, panyangga
  vertex, semafor dan pager pigura, tampil ke layar.
- Contoh nyata di `contoh-gpu/` dan penjelasan ramah pemula di
  `dokumentasi/32-gpu-vulkan.md`.
- Galat driver tidak ada dilaporkan jelas dalam bahasa Jawa,
  tidak hilang diam-diam.

## Hasil uji

- Hansip lolos untuk contoh GPU.
- Kompile amd64, aarch64, dan Windows x86_64 berhasil.
- Di VM Linux dengan driver Vulkan perangkat lunak
  (llvmpipe), kubus berputar tampil di jendela Xvfb dan
  validation layer Vulkan bersih. Tangkapan layarnya
  menunjukkan kubus berwarna tiga sisi.
- Tanpa driver Vulkan, contoh berhenti dengan galat jelas
  `driver Vulkan ora ketemu ing mesin iki (VkResult -9)`.
- Pemeriksaan `--priksa` jalan di amd64 dan aarch64 (qemu).

## Batas yang jujur

- Baru kubus berputar: belum tekstur, cahaya, model berkas,
  atau lampiran kedalaman.
- Satu jendela per proses; ubah ukuran jendela belum ditangani.
- Windows baru bukti kompile, belum jalan di PC sungguhan.
- GPU HP belum terbukti; lingkungan Linux di HP bisa tidak
  punya driver Vulkan.
