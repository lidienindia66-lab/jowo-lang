# Font bawaan trapan

`DejaVuSans-Jowo.ttf` adalah subset dari DejaVu Sans yang sudah ada
di VM (`/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf`, paket
Debian `fonts-dejavu-core`), dibuat tanpa mengunduh apa pun:

- Subset dengan fontTools 4.46.0:
  `python3 -m fontTools.subset DejaVuSans.ttf
  --output-file=DejaVuSans-Jowo.ttf
  --unicodes="U+0020-024F,U+1E00-1EFF,U+2000-206F,U+2070-209F,
  U+20A0-20BF,U+2100-214F,U+2190-21FF,U+2200-22FF,U+25A0-25FF,
  U+2600-26FF,U+2700-27BF,U+FB00-FB06,U+FFFD,U+1F600-1F64F"
  --layout-features=kern --name-IDs='*' --notdef-glyph
  --notdef-outline`
  (Latin dasar + Latin Extended untuk Indonesia/Jawa Latin, tanda
  baca, mata uang, panah, simbol, dan sedikit astral untuk cmap
  format 12; 2.057 glyph, 279.448 bita.)
- Tabel `kern` format 0 (2.535 pasangan) ditambahkan kembali dari
  font asal sesudah subset, karena subsetter membuangnya menjadi
  GPOS; pasangan yang kedua glyph-nya selamat dipertahankan apa
  adanya (mis. A–V = −131 satuan font).
- Nama font tidak mengandung "Bitstream" atau "Vera", sesuai syarat
  lisensi untuk font yang diubah.

Lisensi: Bitstream Vera / DejaVu (bebas dipakai, disalin,
didistribusikan, dan diubah dengan syarat nama di atas; font tidak
boleh dijual sendiri di luar paket perangkat lunak yang lebih
besar). Teks lisensi lengkap di `LISENSI-DejaVu.txt` (salinan
`/usr/share/doc/fonts-dejavu-core/copyright`).

`DejaVuSansMono-Jowo.ttf` adalah subset DejaVu Sans Mono
(sumber `/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf`,
paket yang sama) untuk editor kode monospace sejak v0.36.0,
dibuat dengan fontTools subset dan rentang Unicode yang sama
seperti di atas (`--layout-features=kern --name-IDs='*'
--notdef-glyph --notdef-outline`; 1.567 glyph, 167.488 bita;
advance semua glyph 1.233 satuan dari 2.048 upem, terbukti
monospace). Nama tidak mengandung "Bitstream"/"Vera" dan
lisensinya sama: `LISENSI-DejaVu.txt`. Paket rilis wajib
menyertakan kedua font ini.

Parser dan rasterizer-nya murni `.jowo` di `../font.jowo`
(API `tr_font_*`); tidak ada shaping/emoji berwarna/RTL.
