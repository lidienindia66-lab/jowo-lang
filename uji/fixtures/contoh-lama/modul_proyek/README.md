# Modul proyek — Jowo (fitur v0.20.0)

> **Fixture historis** untuk uji regresi, bukan contoh
> pengguna sekarang. Contoh pengguna ada di `contoh/`.

Contoh modul baru: modul lokal, paket folder, dan modul baku dari
paket `pustaka/` di samping binari `jowo` (modul utama
`pustaka/<nama>/utama.jowo`, nama lama `pustaka/lawas/<nama>.jowo`).

| Berkas | Isi |
|---|---|
| `utama.jowo` | program utama tanpa GUI/jaringan: `hitung` + `toko` + `json` + `tanggal` |
| `hitung.jowo` | modul lokal (`nganggo hitung`): konstanta `PAJAK_PERSEN`, `tikel`, `karo_pajak` |
| `toko/utama.jowo` | paket folder (`nganggo toko`): `JENENG`, `rega` |
| `jendela.jowo` | GUI native lewat modul baku `gui` (GTK3 di Linux, Win32 di Windows) |
| `server.jowo` | server HTTP 127.0.0.1 lewat modul baku `http` (port dari `PORT`, bawaan 8080) |
| `echo.jowo` | echo TCP 127.0.0.1 lewat modul baku `socket` (port dari `PORT`, bawaan 9090) |

Jalankan dari akar proyek jowo:

```bash
jowo contoh/modul_proyek/utama.jowo
jowo contoh/modul_proyek/jendela.jowo   # butuh desktop + layar (di Linux GTK3)
jowo contoh/modul_proyek/server.jowo    # lalu buka http://127.0.0.1:8080/ atau /api
jowo contoh/modul_proyek/echo.jowo
```

Penjelasan perintah di atas, satu per satu:

- `jowo contoh/modul_proyek/utama.jowo` — menjalankan program utama
  tanpa GUI/jaringan (`hitung` + `toko` + `json` + `tanggal`).
- `jowo contoh/modul_proyek/jendela.jowo` — membuka jendela GUI
  native; butuh desktop + layar (di Linux GTK3).
- `jowo contoh/modul_proyek/server.jowo` — menjalankan server HTTP
  di 127.0.0.1; sesudahnya buka http://127.0.0.1:8080/ atau /api.
- `jowo contoh/modul_proyek/echo.jowo` — menjalankan echo TCP di
  127.0.0.1 (port dari `PORT`, bawaan 9090).

Aturan nama polos tanpa jalur (`nganggo nama`):

- Nama modul baku langsung ke pustaka baku di samping binari
  (atau folder yang ditunjuk `JOWO_PUSTAKA`): modul utama ke
  `pustaka/<nama>/utama.jowo`, nama lama ke `pustaka/lawas/<nama>.jowo`.
  Pengguna cukup menulis namanya, misalnya `nganggo web`. Nama
  lain dicari berurutan: folder pengimpor (`nama.jowo` atau
  `nama/utama.jowo`), lalu folder-folder `JOWO_DALAN` (pemisah jalur sistem, `:` di Unix/Linux
  dan `;` di Windows).
- Alias: `nganggo hitung dadi etung`, lalu `etung.tikel(4)`.
- Bila `nama.jowo` dan `nama/utama.jowo` keduanya ada, impor ditolak
  rancu. Nama modul baku dipesan: `nganggo json` selalu modul baku,
  berkas `json.jowo` lokal tidak pernah menimpanya (impor lokal
  seperti itu lewat jalur kutip).
- Impor kutip lama tetap jalan: `nganggo "hitung.jowo" dadi hitung`.
- `_gui` dan sejenisnya extension internal; hanya boleh diimpor dari
  berkas pustaka baku sendiri.

Jangan pisahkan binari `jowo` dari folder `pustaka/`-nya: tanpa itu
modul baku tidak ketemu dan kompiler menolak dengan pesan yang
menyebut `JOWO_PUSTAKA`.
