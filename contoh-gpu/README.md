# Contoh GPU Vulkan: kubus berputar

Contoh ini memakai modul `gpu` Jowo untuk menggambar kubus 3D
berputar dengan kartu grafis lewat Vulkan. Kodenya hanya
`inti.jowo`; shader kubusnya sudah ditanam di modul.

## Syarat

- Jowo v0.46.0 atau lebih baru.
- Driver Vulkan di mesin: di Linux paket driver kartu grafis
  atau `mesa-vulkan-drivers`, di Windows driver kartu grafis
  yang sudah terpasang.
- Di Linux, server X yang berjalan untuk jendelanya.

## Menjalankan

```bash
jowo bangun inti.jowo
./inti
```

Untuk memeriksa versi Vulkan tanpa membuka jendela:

```bash
./inti --priksa
```

Bila driver Vulkan tidak ada, contoh ini berhenti dengan galat
berbahasa Jawa yang menyebut sebabnya.
