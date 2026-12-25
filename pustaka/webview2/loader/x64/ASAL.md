# Asal WebView2Loader.dll (x64)

Berkas biner di folder ini **bukan buatan Jowo** dan tidak diubah
sebyte pun. Ia loader resmi Microsoft untuk Microsoft Edge WebView2,
diambil 16 Desember 2026 untuk tahap 2 Wojo v0.1.4. Rincian
asalnya, satu per satu:

- Paket: `Microsoft.Web.WebView2` 1.0.4402.50
  (<https://www.nuget.org/packages/Microsoft.Web.WebView2>)
- Berkas paket persis yang diambil:
  <https://api.nuget.org/v3-flatcontainer/microsoft.web.webview2/1.0.4402.50/microsoft.web.webview2.1.0.4402.50.nupkg>
- SHA-256 nupkg itu:
  `ce932a5fc2e49a050839434eec3d31f8ff0b7cb8e2ffcc79cb541b256f4b1f2b`
- Di dalam nupkg: `build/native/x64/WebView2Loader.dll`, 195.424 byte,
  SHA-256
  `aab9cedc175f7c4173a864e4d8b5708ccde7a2bd5fd07ea7365e85944e6aaff3`
- `LICENSE.txt` dan `NOTICE.txt` di folder ini salinan apa adanya dari
  akar nupkg yang sama.

Lisensinya (`LICENSE.txt`) membolehkan redistribusi biner asal hak
cipta, syarat, dan disclaimer-nya direproduksi, dan nama Microsoft
tidak dipakai untuk endorsement — Jowo tidak mengklaim dukungan atau
endorsement Microsoft. Karena itu kompiler menyalin DLL ini beserta
`WebView2Loader-LICENSE.txt` dan `WebView2Loader-NOTICE.txt` ke samping
`.exe` program yang memakai `nganggo webview2`, dan memeriksa SHA-256
DLL terhadap pin di atas sebelum rustc dipanggil; DLL yang hilang,
berbeda hash-nya, atau tanpa lisensi adalah galat jelas, bukan
diganti DLL lain diam-diam.

Yang dibundel hanya loader kecil ini. Mesin browsernya — Microsoft
Edge WebView2 Runtime Evergreen — **tidak** dibundel dan harus
terpasang di Windows pengguna; loader statis MSVC dari paket yang sama
sengaja tidak dipakai karena target Jowo `x86_64-pc-windows-gnu`.
Runtime Jowo memuat DLL ini hanya dari folder `.exe` sendiri dengan
jalur absolut, bukan dari folder kerja atau `PATH`.

Mengganti versi loader berarti mengganti berkas ini, pin hash di
kompiler (`src/main.rs`), dan uji `uji/webview2_e2e.py` bersamaan,
dengan hash nupkg resmi yang baru dicatat di sini.
