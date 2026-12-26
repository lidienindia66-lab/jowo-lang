#!/usr/bin/env python3
"""Fuzz dan uji negatif parser renderer raster Jowo v0.35.

Cakupan audit (semua masukan terdeterministik, benih tetap
20261224, supaya kegagalan bisa direproduksi persis):

- Parser HTML/CSS (dom.jowo + gaya.jowo + tata.jowo): mutasi acak
  dan sup token acak dari HTML/CSS contoh, HTML/CSS sangat dalam
  dan sangat besar, entitas rusak, <script> tidak dijalankan
  (isi dibuang + peringatan), nilai CSS ekstrem (width negatif
  dan raksasa, warna rusak, calc/var/media bertumpuk, persen dan
  angka meluap). Syaratnya: tidak segfault, tidak menggantung
  (timeout per potongan/kasus), nilai terhitung selalu berhingga,
  dan nilai rusak diabaikan terukur (mis. warna rusak kembali ke
  warna bawaan, kotak layout tidak negatif untuk width negatif).
- Font (font.jowo): TTF rusak/terpotong, mutasi direktori tabel,
  sfnt OTTO/TTC, ukuran glyph ekstrem. Font tidak sah harus
  ditolak (tr_font_sah salah) atau, bila mutasi masih sah, ukur/
  bitmap/gambar harus selesai tanpa runtuh.
- Gambar (raster.jowo): PPM/BMP rusak/terpotong, dimensi berbohong
  raksasa, PNG dan format asing ditolak dengan galat jelas, mutasi
  acak berkas gambar sah.
- Renderer (trapan.jendela_raster/mlaku_raster lewat API publik):
  <script>, atribut handler on*, javascript:, url()/@import/
  expression() di CSS, traversal aset ../ (termasuk %2e%2e, garis
  miring terbalik, jalur mutlak, URL jauh, symlink keluar wadhah),
  data-prentah tak terdaftar, gambar rusak/terlalu besar, HTML/CSS
  melewati batas ukuran, index.html kosong/bukan UTF-8. Semuanya
  harus ditolak fail-closed dengan galat jelas, atau diterima
  hanya bila memang tidak dimuat/dijalankan (mis. href https pada
  <a> tidak pernah dinavigasi renderer raster).

Program uji Jowo kecil ditulis ke folder sementara /tmp dan
dikompile sekali per harness dengan kompiler seed; berkas repo
yang dibuat uji ini hanya berkas ini sendiri. Kasus fuzz
dijalankan berkelompok; bila satu kelompok runtuh/menggantung,
kasusnya diulang satu per satu supaya kasus penyebabnya ketahuan
persis.

Jalankan: python3 uji/fuzz_raster_e2e.py [jalur-jowo]
Tanpa argumen: JOWO_BIN/JOWO, asil/jowo, atau seed
~/workspace/jowo-release-work-0.34.0/binari/jowo.
JOWO_PUSTAKA selalu diarahkan ke pustaka/ repo ini.
"""
import math
import os
import random
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
SEED = Path.home() / "workspace/jowo-release-work-0.34.0/binari/jowo"
ARGUMEN = [a for a in sys.argv[1:] if not a.startswith("--")]
if ARGUMEN:
    JOWO = Path(ARGUMEN[0]).resolve()
elif os.environ.get("JOWO_BIN") or os.environ.get("JOWO"):
    JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO")).resolve()
elif (OYOD / "asil" / "jowo").is_file():
    JOWO = OYOD / "asil" / "jowo"
else:
    JOWO = SEED
FONT_TTF = OYOD / "pustaka" / "trapan" / "font" / "DejaVuSans-Jowo.ttf"
BENIH = 20261224

GAGAL = []
CACAH = 0
KATEGORI = {}


def priksa(jeneng, kahanan, katerangan="", kategori="umum"):
    global CACAH
    CACAH += 1
    lulus, gagal = KATEGORI.get(kategori, (0, 0))
    KATEGORI[kategori] = (lulus + bool(kahanan), gagal + (not kahanan))
    if not kahanan:
        GAGAL.append(jeneng)
        print(f"GAGAL {jeneng}  {katerangan}", flush=True)
    return kahanan


def lingkungan(tambahan=None):
    env = dict(os.environ)
    env["JOWO_PUSTAKA"] = str(OYOD / "pustaka")
    # Tanpa DISPLAY: mlaku_raster yang lolos validasi harus gagal
    # membuka jendela platform, bukan menggantung menunggu layar.
    env.pop("DISPLAY", None)
    env.pop("WAYLAND_DISPLAY", None)
    if tambahan:
        env.update(tambahan)
    return env


def lakokake(perintah, env=None, wates=60):
    """Jalankan perintah; kembalikan (kode, stdout, stderr, detik).

    Kode -999 berarti timeout, kode negatif lain berarti proses
    mati karena sinyal (mis. -11 segfault).
    """
    wiwit = time.time()
    try:
        r = subprocess.run(perintah, capture_output=True, text=True,
                           env=env or lingkungan(), timeout=wates)
        return r.returncode, r.stdout, r.stderr, time.time() - wiwit
    except subprocess.TimeoutExpired as e:
        metu = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        galat = e.stderr.decode() if isinstance(e.stderr, bytes) else (e.stderr or "")
        return -999, metu, galat + " [timeout]", time.time() - wiwit


def katrangan_runtuh(kode, metu, galat):
    if kode == -999:
        sebab = "menggantung (timeout)"
    elif kode < 0:
        sebab = f"mati sinyal {-kode} (segfault/abort)"
    else:
        sebab = f"kode keluar {kode}"
    return f"{sebab}\n--- stdout ---\n{metu[-800:]}\n--- stderr ---\n{galat[-800:]}"


def kompile_harness(wadhah, jeneng, sumber):
    berkas = wadhah / (jeneng + ".jowo")
    berkas.write_text(sumber, encoding="utf-8")
    binari = wadhah / (jeneng + "-bin")
    kode, metu, galat, _ = lakokake(
        [str(JOWO), str(berkas), "-o", str(binari)], wates=300)
    ok = priksa(f"kompile harness {jeneng}",
                kode == 0 and binari.exists(),
                katrangan_runtuh(kode, metu, galat), "harness")
    return binari if ok else None


# ------------------------------------------------------------------
# Harness Jowo (ditulis ke /tmp, bukan ke repo)
# ------------------------------------------------------------------

SUMBER_PARSER = """
nganggo "{oyod}/pustaka/trapan/dom.jowo" dadi dom_
nganggo "{oyod}/pustaka/trapan/gaya.jowo" dadi gaya_
nganggo "{oyod}/pustaka/trapan/tata.jowo" dadi tata_

# Teks hasil parse ditulis heksa supaya baris keluaran tetap satu
# baris walau teksnya memuat baris anyar atau aksara kontrol.
fungsi heksa(s: &tulisan) -> tulisan:
    iki digit = "0123456789abcdef"
    iki asil = ""
    iki i = 0
    nalika i < dawa(*s):
        iki b = aksara(*s, i)
        asil = asil + potong_tulisan(digit, b / 16, b / 16 + 1)
        asil = asil + potong_tulisan(digit, b % 16, b % 16 + 1)
        i = i + 1
    mbalekake asil

iki wadhah = sakubeng("KASUS_WADHAH")
iki wiwit = tulisan_dadi_utuh(sakubeng("KASUS_WIWIT"))
iki cacah = tulisan_dadi_utuh(sakubeng("KASUS_CACAH"))
iki i = 0
nalika i < cacah:
    iki html = waca_berkas(wadhah + "/" + dadi_tulisan(wiwit + i) + ".html")
    gaya_.tr_gaya_resik()
    iki oyod = dom_.tr_dom_parse(&html)
    gaya_.tr_gaya_atur_layar(800.0, 600.0)
    gaya_.tr_gaya_etung()
    tata_.tr_tata_etung(800.0, 600.0)
    tata_.tr_tata_etung(320.0, 480.0)
    iki x = dom_.tr_dom_golek_id("x")
    iki teks = dom_.tr_dom_teks_kabeh(oyod)
    iki baris = "KASUS " + dadi_tulisan(wiwit + i)
    baris = baris + " node=" + dadi_tulisan(dom_.tr_dom_cacah())
    baris = baris + " peling=" + dadi_tulisan(dom_.tr_dom_peling_cacah())
    baris = baris + " lembar=" + dadi_tulisan(dom_.tr_dom_lembar_gaya_cacah())
    baris = baris + " attr=" + dadi_tulisan(dom_.tr_dom_attr_cacah())
    baris = baris + " oyod_w=" + dadi_tulisan(dom_.tr_dom_ambane(oyod))
    baris = baris + " oyod_h=" + dadi_tulisan(dom_.tr_dom_dhuwur(oyod))
    yen x >= 0:
        baris = baris + " xambane_jinis=" + dadi_tulisan(gaya_.tr_gaya_ambane_jinis(x))
        baris = baris + " xambane=" + dadi_tulisan(gaya_.tr_gaya_ambane_isi(x))
        baris = baris + " xdhuwur=" + dadi_tulisan(gaya_.tr_gaya_dhuwur_isi(x))
        baris = baris + " xwerna=" + dadi_tulisan(gaya_.tr_gaya_werna(x))
        baris = baris + " xlatar=" + dadi_tulisan(gaya_.tr_gaya_werna_latar(x))
        baris = baris + " xaksara=" + dadi_tulisan(gaya_.tr_gaya_ukuran_aksara(x))
        baris = baris + " xkothak_w=" + dadi_tulisan(dom_.tr_dom_ambane(x))
        baris = baris + " xkothak_h=" + dadi_tulisan(dom_.tr_dom_dhuwur(x))
    baris = baris + " teks_dawa=" + dadi_tulisan(dawa(teks))
    yen dawa(teks) <= 400:
        baris = baris + " teks_hex=" + heksa(&teks)
    nulis baris
    i = i + 1
nulis "RAMPUNG", cacah
"""

SUMBER_FONT_GAMBAR = """
nganggo "{oyod}/pustaka/trapan/font.jowo" dadi font_
nganggo "{oyod}/pustaka/trapan/raster.jowo" dadi raster_

iki wadhah = sakubeng("KASUS_WADHAH")
iki wiwit = tulisan_dadi_utuh(sakubeng("KASUS_WIWIT"))
iki cacah = tulisan_dadi_utuh(sakubeng("KASUS_CACAH"))
iki jinis = sakubeng("KASUS_JINIS")
iki i = 0
nalika i < cacah:
    iki dalan = wadhah + "/" + dadi_tulisan(wiwit + i) + ".bin"
    yen jinis == "font":
        iki font: dhaptar<utuh> = []
        cocogake waca_bita(dalan):
            Kasil(bita):
                font = font_.tr_font_muat(bita)
            Kliru(e):
                iki _e = e
        iki sah = font_.tr_font_sah(font)
        iki baris = "KASUS " + dadi_tulisan(wiwit + i)
        baris = baris + " sah=" + dadi_tulisan(sah)
        yen sah:
            # Font yang masih sah sesudah mutasi wajib tetap bisa
            # dipakai: glyph, ukur, bitmap, dan gambar ke
            # framebuffer kecil, termasuk ukuran ekstrem.
            iki atlas = font_.tr_font_atlas_anyar()
            baris = baris + " gid=" + dadi_tulisan(font_.tr_font_glyph(font, 65))
            baris = baris + " ukur=" + dadi_tulisan(font_.tr_font_ukur(font, "Halo AV", 20))
            baris = baris + " ukur_nol=" + dadi_tulisan(font_.tr_font_ukur(font, "Halo", 0))
            baris = baris + " ukur_raksasa=" + dadi_tulisan(font_.tr_font_ukur(font, "Halo", 100000))
            iki bmp = font_.tr_font_bitmap_kode(font, atlas, 65, 20)
            baris = baris + " bmp=" + dadi_tulisan(dawa(bmp))
            iki bmp_raksasa = font_.tr_font_bitmap_kode(font, atlas, 65, 100000)
            baris = baris + " bmp_raksasa=" + dadi_tulisan(dawa(bmp_raksasa))
            iki fb: dhaptar<utuh> = []
            iki j = 0
            nalika j < 64 * 32:
                tambah(fb, 4294967295)
                j = j + 1
            font_.tr_font_gambar(font, atlas, fb, 64, 32, 2, 24, "Halo", 20, 0)
            font_.tr_font_gambar(font, atlas, fb, 64, 32, 2, 24, "Halo", 100000, 0)
            baris = baris + " gambar=ok"
        nulis baris
    liyane:
        iki (ok, gj, gd, piksel) = raster_.tr_raster_muat_gambar(&dalan)
        iki baris = "KASUS " + dadi_tulisan(wiwit + i)
        baris = baris + " ok=" + dadi_tulisan(ok)
        baris = baris + " gj=" + dadi_tulisan(gj)
        baris = baris + " gd=" + dadi_tulisan(gd)
        baris = baris + " piksel=" + dadi_tulisan(dawa(piksel))
        baris = baris + " galat_dawa=" + dadi_tulisan(dawa(raster_.tr_raster_galat()))
        nulis baris
    i = i + 1
nulis "RAMPUNG", cacah
"""

SUMBER_RENDERER = """
nganggo trapan

fungsi uji(muatan: tulisan) -> tulisan:
    mbalekake "{\\"teks\\":{}}"

iki wadhah = sakubeng("KASUS_WADHAH")
yen ora trapan.jendela_raster("fuzz", "Fuzz Raster", wadhah, 480, 360):
    nulis "DITOLAK: " + trapan.galat_raster()
    metu(0)
yen ora trapan.ndhaptarake_prentah_raster("fuzz", "uji", uji):
    nulis "DITOLAK-NDHAPTAR: " + trapan.galat_raster()
    metu(0)
nulis "DITAMPA"
yen sakubeng("KASUS_MLAKU") == "1":
    yen trapan.mlaku_raster():
        nulis "MLAKU-OK"
    liyane:
        nulis "MLAKU-DITOLAK: " + trapan.galat_raster()
"""


def urai_baris_kasus(metu):
    """Petakan nomor kasus -> dict kunci=nilai dari keluaran harness."""
    asil = {}
    for baris in metu.splitlines():
        bageyan = baris.split()
        if len(bageyan) >= 2 and bageyan[0] == "KASUS":
            nilai = {}
            for token in bageyan[2:]:
                if "=" in token:
                    k, v = token.split("=", 1)
                    nilai[k] = v
            asil[int(bageyan[1])] = nilai
    return asil


def mlaku_kelompok(binari, wadhah_kasus, cacah, jinis=None, ukuran_kelompok=50,
                   wates_kelompok=120, wates_siji=30):
    """Jalankan harness untuk berkas kasus 0..cacah-1 di wadhah_kasus.

    Mengembalikan dict nomor -> (nilai, katrangan_gagal). Kelompok
    yang runtuh/menggantung diulang satu per satu agar kasus
    penyebabnya teridentifikasi persis.
    """
    asil = {}

    def siji_lakonan(wiwit, n, wates):
        env = {"KASUS_WADHAH": str(wadhah_kasus),
               "KASUS_WIWIT": str(wiwit), "KASUS_CACAH": str(n)}
        if jinis:
            env["KASUS_JINIS"] = jinis
        kode, metu, galat, _ = lakokake([str(binari)], env=lingkungan(env),
                                        wates=wates)
        return kode, metu, galat

    wiwit = 0
    while wiwit < cacah:
        n = min(ukuran_kelompok, cacah - wiwit)
        kode, metu, galat = siji_lakonan(wiwit, n, wates_kelompok)
        nilai = urai_baris_kasus(metu)
        if kode == 0 and len(nilai) == n and f"RAMPUNG {n}" in metu:
            for i in range(wiwit, wiwit + n):
                asil[i] = (nilai[i], "")
        else:
            # Ulangi satu per satu: kasus yang sendirian pun
            # runtuh/menggantung adalah temuan reproduksi persis.
            for i in range(wiwit, wiwit + n):
                kode1, metu1, galat1 = siji_lakonan(i, 1, wates_siji)
                nilai1 = urai_baris_kasus(metu1)
                if kode1 == 0 and i in nilai1:
                    asil[i] = (nilai1[i], "")
                else:
                    asil[i] = (None, katrangan_runtuh(kode1, metu1, galat1))
        wiwit += n
    return asil


def angka(nilai, kunci):
    try:
        return float(nilai[kunci])
    except (KeyError, ValueError):
        return None


def berhingga(nilai, kunci_kunci):
    for kunci in kunci_kunci:
        if kunci in nilai:
            v = angka(nilai, kunci)
            if v is None or not math.isfinite(v) or abs(v) > 1e12:
                return False
    return True


# ------------------------------------------------------------------
# Parser HTML/CSS: fuzz terdeterministik
# ------------------------------------------------------------------

DHASAR_HTML = (
    "<!doctype html><html><head><style>"
    ":root{--utama:#102030} body{margin:0;color:rgb(1,2,3)}"
    ".a{display:flex;gap:8px;color:var(--utama,red);width:calc(100% - 20px)}"
    "#x{width:50%;height:40px} p:hover{color:#123456}"
    "@media (max-width:600px){.a{flex-direction:column}}"
    "</style></head><body><div class='a' id=x>"
    "<p>Halo &amp; donya &#233;</p><ul><li>siji<li>loro</ul>"
    "<input value='isi' disabled><button data-prentah='uji'>Pencet</button>"
    "<span style='width:120px;color:rgba(10,20,30,0.5)'>teks</span>"
    "</div><script>alert(1)</script></body></html>")

SISIPAN = ["<script>alert(1)</script>", "<div>", "</div>", "<!--", "-->",
           "&amp;", "&#x1F600;", "&#999999;", "&rusak;", "onclick='x()'",
           "url(https://example.com/x.css)", "@import 'x.css';",
           "width:-999px", "width:999999999px", "color:#zzzzzz",
           "var(--a)", "calc(1px/0)", "{{{{", "}}}}", "<<<<", ">>>>",
           "'\"", "<img src='../rahasia.ppm'>", "<a href='javascript:x'>",
           "\x01\x02", "é😀", "<style>", "</style>", "/*", "*/",
           "position:absolute;left:-9999px", "font-size:9999px"]


def gawe_kasus_fuzz_parser(rng):
    kasus = []
    # Mutasi acak HTML/CSS contoh: ganti/sisip/hapus aksara dan
    # sisipkan potongan berbahaya utuh.
    aksara = "<>/=\"' ;:{}()#.%@a-z09-!&"
    for _ in range(300):
        s = list(DHASAR_HTML)
        for _ in range(rng.randint(1, 30)):
            op = rng.random()
            pos = rng.randrange(len(s)) if s else 0
            if op < 0.4 and s:
                s[pos] = rng.choice(aksara)
            elif op < 0.7:
                s.insert(pos, rng.choice(aksara))
            elif op < 0.85:
                s[pos:pos] = list(rng.choice(SISIPAN))
            elif s:
                del s[pos]
        kasus.append("".join(s))
    # Sup token acak: tag/atribut/entitas/CSS tanpa struktur sah.
    token = ["<div", ">", "</p>", "<p class=", "'a b'", "id=x", "&amp;",
             "&#xZZ;", "<style>", "p{", "color:", "red", "}", "</style>",
             "width:", "-50px;", "<script>", "alert(1)", "</script>",
             "teks ", "<!--", "-->", "<input", "disabled", "url(x)",
             "@media{", "var(--x)", "calc(", ")", "<br>", "\x01"]
    for _ in range(100):
        kasus.append("".join(rng.choice(token)
                             for _ in range(rng.randint(5, 120))))
    # CSS acak di dalam <style> dengan unsur id=x untuk diperiksa.
    sipat = ["width", "height", "color", "background", "font-size",
             "margin", "padding", "gap", "flex-grow", "opacity",
             "z-index", "border-radius", "line-height", "left", "top"]
    rega = ["-50px", "999999999px", "50%", "999999%", "0", "#12345",
            "#zzzzzz", "rgb(999,-5,abc)", "rgba(0,0,0,99)", "calc(1px/0)",
            "var(--ora-ana)", "auto", "rusak", "1e999px", "-0.5em",
            "999999999999999999999px"]
    for _ in range(100):
        aturan = ";".join(f"{rng.choice(sipat)}:{rng.choice(rega)}"
                          for _ in range(rng.randint(1, 12)))
        kasus.append(f"<style>#x{{{aturan}}}</style>"
                     "<body><div id=x>isi</div></body>")
    return kasus


def uji_fuzz_parser(binari, wadhah):
    rng = random.Random(BENIH)
    kasus = gawe_kasus_fuzz_parser(rng)
    folder = wadhah / "fuzz-parser"
    folder.mkdir()
    for i, html in enumerate(kasus):
        (folder / f"{i}.html").write_text(html, encoding="utf-8")
    asil = mlaku_kelompok(binari, folder, len(kasus))
    for i in range(len(kasus)):
        nilai, gagal = asil[i]
        ok = (nilai is not None and int(nilai.get("node", "0")) >= 1
              and berhingga(nilai, ["oyod_w", "oyod_h", "xambane",
                                    "xdhuwur", "xaksara",
                                    "xkothak_w", "xkothak_h"]))
        priksa(f"fuzz parser #{i}", ok,
               gagal or f"nilai={nilai} html={kasus[i][:200]!r}",
               "fuzz-parser")


# ------------------------------------------------------------------
# Parser HTML/CSS: kasus negatif terarah
# ------------------------------------------------------------------

def kasus_terarah_parser():
    # (jeneng, html, pemeriksa(nilai, teks) -> bool, katrangan)
    k = []
    k.append(("entitas rusak diabaikan terukur",
              "<body><p id=x>&amp &unknown; &#xZZ; &#999999999; &#0; "
              "&#xD800; &; &#; a&b &amp; &#233;</p></body>",
              lambda n, t: "&unknown;" in t and "a&b" in t and "é" in t
              and "�" in t,
              "entitas tak dikenal harus tetap harfiah, kode rusak "
              "jadi aksara pengganti"))
    k.append(("script tidak dijalankan parser",
              "<body><p id=x>aman</p><script>alert('bocor')</script>"
              "<SCRIPT src='https://example.com/x.js'></SCRIPT></body>",
              lambda n, t: int(n["peling"]) >= 1 and "alert" not in t
              and "bocor" not in t,
              "isi script harus dibuang + peringatan"))
    k.append(("width negatif kotak nol",
              "<body><div id=x style='width:-50px;height:20px'>x</div></body>",
              lambda n, t: angka(n, "xkothak_w") == 0,
              "width negatif tidak boleh jadi kotak negatif"))
    k.append(("height raksasa berhingga terukur",
              "<body><div id=x style='width:10px;height:999999999px'>x</div></body>",
              lambda n, t: angka(n, "xdhuwur") >= 1e8
              and math.isfinite(angka(n, "xkothak_h")),
              "height raksasa disimpan apa adanya tanpa alokasi"))
    k.append(("width angka meluap",
              "<body><div id=x style='width:999999999999999999999999999px;"
              "height:10px'>x</div></body>",
              lambda n, t: math.isfinite(angka(n, "xambane"))
              and math.isfinite(angka(n, "xkothak_w")),
              "angka CSS raksasa tidak boleh inf/nan"))
    k.append(("persen raksasa",
              "<body><div id=x style='width:999999%;height:999999%'>x</div></body>",
              lambda n, t: math.isfinite(angka(n, "xkothak_w"))
              and math.isfinite(angka(n, "xkothak_h")),
              "persen raksasa harus berhingga"))
    k.append(("warna rusak kembali bawaan",
              "<body><div id=x style='color:#zzzzzz;background:#12;"
              "border-color:rgb(abc,def,ghi)'>x</div></body>",
              lambda n, t: int(n["xwerna"]) == 4278190080,
              "warna rusak diabaikan, warna teks tetap hitam bawaan"))
    k.append(("rgb dijepit 0..255",
              "<body><div id=x style='background:rgb(999,-5,0)'>x</div></body>",
              lambda n, t: int(n["xlatar"]) == 4294901760,
              "rgb(999,-5,0) harus dijepit jadi merah murni"))
    k.append(("font-size raksasa dijepit",
              "<body><div id=x style='font-size:99999px'>x</div></body>",
              lambda n, t: 0 < angka(n, "xaksara") <= 512,
              "font-size raksasa dijepit <=512"))
    k.append(("font-size negatif dan nol",
              "<body><div id=x style='font-size:-20px'>x</div></body>",
              lambda n, t: math.isfinite(angka(n, "xaksara"))
              and angka(n, "xaksara") >= 0,
              "font-size negatif tidak boleh negatif/nan"))
    k.append(("calc bagi nol dan bertumpuk dalam",
              "<body><div id=x style='width:calc(1px/0);"
              "height:calc(" + "(" * 60 + "10px" + ")" * 60 + ")'>x</div></body>",
              lambda n, t: math.isfinite(angka(n, "xkothak_w"))
              and math.isfinite(angka(n, "xkothak_h")),
              "calc rusak/dalam diabaikan tanpa runtuh"))
    k.append(("var siklus dan bertumpuk",
              "<style>:root{--a:var(--b);--b:var(--a)}</style>"
              "<body><div id=x style='color:var(--a);width:var(--ora-ana,33px)'>x</div></body>",
              lambda n, t: int(n["xwerna"]) == 4278190080
              and angka(n, "xkothak_w") == 33,
              "var siklus diabaikan, cadangan var dipakai"))
    k.append(("nilai ekstrem campuran",
              "<body><div id=x style='opacity:999;z-index:999999999;"
              "flex-grow:999999;gap:-999px;border-radius:999999px;"
              "line-height:0;margin:-999999px;padding:999999px;"
              "position:absolute;left:-999999px;top:999999px'>x</div></body>",
              lambda n, t: math.isfinite(angka(n, "xkothak_w"))
              and math.isfinite(angka(n, "xkothak_h")),
              "nilai ekstrem campuran tetap berhingga"))
    k.append(("media bertumpuk 200",
              "<style>" + "@media (max-width:600px){" * 200
              + "#x{width:44px}" + "}" * 200 + "</style>"
              "<body><div id=x>x</div></body>",
              lambda n, t: int(n["node"]) >= 3,
              "@media bertumpuk dalam tidak boleh runtuh"))
    k.append(("selector rantai 500",
              "<style>" + "div " * 500 + "#x{width:44px}</style>"
              "<body><div id=x>x</div></body>",
              lambda n, t: int(n["node"]) >= 3,
              "selector keturunan sangat panjang tidak boleh runtuh"))
    k.append(("fungsi 5000 satu aturan",
              "<style>#x{" + "width:10px;color:red;" * 2500 + "}</style>"
              "<body><div id=x>x</div></body>",
              lambda n, t: angka(n, "xkothak_w") == 10,
              "fungsi sangat banyak tetap terurai"))
    k.append(("aturan 3000",
              "<style>" + "".join(f".k{i}{{width:{i % 90}px}}"
                                   for i in range(3000))
              + "#x{width:44px}</style><body><div id=x>x</div></body>",
              lambda n, t: angka(n, "xkothak_w") == 44,
              "aturan sangat banyak tetap terurai"))
    k.append(("atribut 5000 satu unsur dijepit",
              "<body><div id=x " + " ".join(f"data-a{i}='v{i}'"
                                            for i in range(5000))
              + ">x</div></body>",
              lambda n, t: int(n["attr"]) <= 300,
              "atribut per unsur dijepit (batas 256)"))
    k.append(("tag dan kutip tidak tertutup",
              "<body><div id=x title='" + "a" * 100000,
              lambda n, t: int(n["node"]) >= 2,
              "kutip tak tertutup besar berhenti aman"))
    k.append(("komentar tidak tertutup besar",
              "<body><p id=x>aman</p><!--" + "x" * 500000,
              lambda n, t: "aman" in t,
              "komentar tak tertutup besar berhenti aman"))
    k.append(("script tidak tertutup",
              "<body><p id=x>aman</p><script>" + "alert(1);" * 20000,
              lambda n, t: "alert" not in t and int(n["peling"]) >= 1,
              "script tak tertutup tetap dibuang"))
    k.append(("tutup yatim banyak",
              "<body>" + "</div></span></p>" * 10000
              + "<p id=x>aman</p></body>",
              lambda n, t: "aman" in t,
              "tag tutup yatim diabaikan"))
    k.append(("z-index angka meluap tidak runtuh",
              "<body><div id=x style='z-index:" + "9" * 21 + "'>x</div></body>",
              lambda n, t: int(n["node"]) >= 3,
              "z-index raksasa harus dijepit/diabaikan, bukan trap "
              "pecahan-ke-utuh"))
    k.append(("entitas 100 ribu",
              "<body><p id=x>" + "&amp;&#233;" * 50000 + "</p></body>",
              lambda n, t: int(n["teks_dawa"]) > 50000,
              "entitas sangat banyak terurai"))
    return k


def uji_terarah_parser(binari, wadhah):
    kasus = kasus_terarah_parser()
    folder = wadhah / "terarah-parser"
    folder.mkdir()
    for i, (_, html, _, _) in enumerate(kasus):
        (folder / f"{i}.html").write_text(html, encoding="utf-8")
    asil = mlaku_kelompok(binari, folder, len(kasus),
                          ukuran_kelompok=10, wates_siji=30)
    for i, (jeneng, html, pemeriksa, katrangan) in enumerate(kasus):
        nilai, gagal = asil[i]
        teks = ""
        if nilai is not None and "teks_hex" in nilai:
            teks = bytes.fromhex(nilai["teks_hex"]).decode(
                "utf-8", "replace")
        ok = nilai is not None
        if ok:
            try:
                ok = bool(pemeriksa(nilai, teks))
            except Exception as e:  # pemeriksa gagal = nilai tak terduga
                ok = False
                gagal = f"pemeriksa: {e}"
        priksa(f"terarah parser: {jeneng}", ok,
               gagal or f"{katrangan}; nilai={nilai} teks={teks[:120]!r}",
               "terarah-parser")


def uji_besar_parser(binari, wadhah):
    """HTML sangat dalam/besar: satu proses per kasus + ukur waktu."""
    kasus = [
        ("dalam 20000 div", "<body>" + "<div>" * 20000 + "jero"
         + "</div>" * 20000 + "</body>", 60,
         lambda n: int(n["peling"]) > 0),
        ("lebar 30000 saudara", "<body>" + "<p>isi</p>" * 30000
         + "</body>", 60, lambda n: int(n["node"]) > 30000),
        ("batas node 120000 br", "<body>" + "<br>" * 120000 + "</body>",
         60, lambda n: int(n["node"]) <= 100000),
        ("teks 1,9 MB", "<body><p id=x>" + "tembung " * 240000
         + "</p></body>", 60, lambda n: int(n["teks_dawa"]) > 1900000),
        ("style rusak 1 MB", "<style>" + "p{width:;color:}" * 70000
         + "</style><body><p id=x>aman</p></body>", 60,
         lambda n: int(n["node"]) >= 3),
        ("dalam flex 2000", "<body>" + "<div style='display:flex'>"
         * 2000 + "jero" + "</div>" * 2000 + "</body>", 60,
         lambda n: int(n["node"]) > 2000),
        # Regresi v0.35: flex bersarang dengan saudara sesudahnya
        # dulu crash indeks dhaptar karena array item global
        # direset flex anak.
        ("flex bersarang + saudara",
         "<style>#a{display:flex;flex-direction:column}"
         "#b{display:flex}</style><body><div id=a>"
         "<header id=b><span>Halo</span></header>"
         "<div>Isi</div><footer>Status</footer></div></body>", 60,
         lambda n: int(n["node"]) > 5),
    ]
    folder = wadhah / "besar-parser"
    folder.mkdir()
    for i, (jeneng, html, wates, pemeriksa) in enumerate(kasus):
        (folder / f"{i}.html").write_text(html, encoding="utf-8")
        env = {"KASUS_WADHAH": str(folder), "KASUS_WIWIT": str(i),
               "KASUS_CACAH": "1"}
        kode, metu, galat, detik = lakokake([str(binari)],
                                            env=lingkungan(env), wates=wates)
        nilai = urai_baris_kasus(metu).get(i)
        ok = kode == 0 and nilai is not None
        if ok:
            try:
                ok = bool(pemeriksa(nilai))
            except Exception:
                ok = False
        priksa(f"besar parser: {jeneng} ({detik:.1f} dtk)", ok,
               katrangan_runtuh(kode, metu, galat) if kode != 0
               else f"nilai={nilai}", "besar-parser")
        print(f"  {jeneng}: {len(html)} bita, {detik:.2f} detik, "
              f"node={nilai.get('node') if nilai else '-'}", flush=True)


# ------------------------------------------------------------------
# Font dan gambar
# ------------------------------------------------------------------

def uji_font(binari, wadhah):
    rng = random.Random(BENIH + 1)
    asli = FONT_TTF.read_bytes()
    kasus = []  # (jeneng, bita, sah_dikarepake utawa None)
    kasus.append(("font sah bawaan", asli, True))
    kasus.append(("font kosong", b"", False))
    kasus.append(("font 11 bita", asli[:11], False))
    kasus.append(("font terpotong 100", asli[:100], False))
    kasus.append(("font terpotong 1000", asli[:1000], None))
    kasus.append(("font terpotong separuh", asli[:len(asli) // 2], None))
    kasus.append(("font acak 4 KB",
                  bytes(rng.randrange(256) for _ in range(4096)), False))
    kasus.append(("font OTTO ditolak", b"OTTO" + asli[4:], False))
    kasus.append(("font TTC ditolak", b"ttcf" + asli[4:], False))
    for jeneng, cacah_tabel in [("numTables 0", 0), ("numTables 65", 65),
                                ("numTables 65535", 65535)]:
        b = bytearray(asli)
        struct.pack_into(">H", b, 4, cacah_tabel)
        kasus.append((f"font {jeneng}", bytes(b), False))
    # Offset/panjang tabel pertama menunjuk jauh keluar berkas.
    for jeneng, off, dawa in [("offset tabel raksasa", 0xFFFFFFF0, 100),
                              ("panjang tabel raksasa", 12, 0xFFFFFFF0),
                              ("offset+panjang meluap", 0xFFFFFF00, 0xFFFFFF00)]:
        b = bytearray(asli)
        struct.pack_into(">II", b, 12 + 8, off, dawa)
        kasus.append((f"font {jeneng}", bytes(b), None))
    # Mutasi acak direktori tabel dan sirah (200 bita pertama).
    for i in range(120):
        b = bytearray(asli)
        for _ in range(rng.randint(1, 8)):
            b[rng.randrange(200)] = rng.randrange(256)
        kasus.append((f"fuzz font mutasi sirah #{i}", bytes(b), None))
    # Mutasi acak seluruh berkas (glyf/cmap/loca ikut kena).
    for i in range(60):
        b = bytearray(asli)
        for _ in range(rng.randint(1, 32)):
            b[rng.randrange(len(b))] = rng.randrange(256)
        kasus.append((f"fuzz font mutasi awak #{i}", bytes(b), None))
    # Terpotong pada banyak titik.
    for i in range(30):
        titik = rng.randrange(len(asli))
        kasus.append((f"fuzz font terpotong #{i} di {titik}",
                      asli[:titik], None))

    folder = wadhah / "font"
    folder.mkdir()
    for i, (_, bita, _) in enumerate(kasus):
        (folder / f"{i}.bin").write_bytes(bita)
    asil = mlaku_kelompok(binari, folder, len(kasus), jinis="font",
                          ukuran_kelompok=40, wates_kelompok=180)
    for i, (jeneng, _, sah_dikarepake) in enumerate(kasus):
        nilai, gagal = asil[i]
        ok = nilai is not None and "sah" in nilai
        if ok and sah_dikarepake is not None:
            ok = (nilai["sah"] == "true") == sah_dikarepake
        if ok and nilai["sah"] == "true":
            ok = (nilai.get("gambar") == "ok"
                  and berhingga(nilai, ["ukur", "ukur_nol",
                                        "ukur_raksasa"]))
        priksa(jeneng, ok, gagal or f"nilai={nilai}", "font")


def gawe_bmp(jembar, dhuwur, bpp=24, kompresi=0, wiwit_data=54,
             data=None):
    if data is None:
        baris = ((jembar * (bpp // 8) + 3) // 4) * 4
        data = bytes([0x40]) * (baris * abs(dhuwur))
    sirah = bytearray(54)
    sirah[0:2] = b"BM"
    struct.pack_into("<I", sirah, 2, 54 + len(data))
    struct.pack_into("<I", sirah, 10, wiwit_data)
    struct.pack_into("<I", sirah, 14, 40)
    struct.pack_into("<i", sirah, 18, jembar)
    struct.pack_into("<i", sirah, 22, dhuwur)
    struct.pack_into("<H", sirah, 26, 1)
    struct.pack_into("<H", sirah, 28, bpp)
    struct.pack_into("<I", sirah, 30, kompresi)
    return bytes(sirah) + data


def uji_gambar(binari, wadhah):
    rng = random.Random(BENIH + 2)
    ppm_sah = b"P6\n2 2\n255\n" + bytes(range(12))
    bmp_sah = gawe_bmp(2, 2)
    kasus = [  # (jeneng, bita, ok_dikarepake utawa None)
        ("PPM P6 sah", ppm_sah, True),
        ("PPM P3 sah", b"P3\n1 1\n255\n255 0 0\n", True),
        ("BMP 24 sah", bmp_sah, True),
        ("BMP 32 sah", gawe_bmp(2, 2, bpp=32), True),
        ("BMP atas-ke-bawah sah", gawe_bmp(2, -2), True),
        ("gambar kosong", b"", False),
        ("gambar acak", bytes(rng.randrange(256) for _ in range(2048)),
         False),
        ("PNG ditolak jelas", b"\x89PNG\r\n\x1a\n" + bytes(100), False),
        ("JPEG ditolak", b"\xff\xd8\xff\xe0" + bytes(100), False),
        ("GIF ditolak", b"GIF89a" + bytes(100), False),
        ("PPM terpotong data", b"P6\n100 100\n255\n" + bytes(30), False),
        ("PPM dimensi raksasa", b"P6\n100000 100000\n255\n" + bytes(30),
         False),
        ("PPM dimensi meluap angka",
         b"P6\n99999999999999999999 2\n255\n" + bytes(30), False),
        ("PPM maxval 0", b"P6\n1 1\n0\n\x00\x00\x00", False),
        ("PPM maxval 256", b"P6\n1 1\n256\n" + bytes(6), False),
        ("PPM maxval raksasa", b"P6\n1 1\n999999999\n" + bytes(6), False),
        ("PPM P3 nilai melebihi maxval", b"P3\n1 1\n255\n999 0 0\n", False),
        ("PPM P3 data kurang", b"P3\n2 2\n255\n0 0 0\n", False),
        ("PPM komentar sangat panjang",
         b"P6\n#" + b"x" * 200000 + b"\n1 1\n255\n\x01\x02\x03", True),
        ("BMP terpotong sirah", bmp_sah[:30], False),
        ("BMP data kurang", gawe_bmp(100, 100, data=bytes(30)), False),
        ("BMP offset data jauh", gawe_bmp(2, 2, wiwit_data=0xFFFFFFF0),
         False),
        ("BMP bpp 8 ditolak", gawe_bmp(2, 2, bpp=8), False),
        ("BMP kompresi ditolak", gawe_bmp(2, 2, kompresi=1), False),
        ("BMP lebar negatif", gawe_bmp(-2, 2), False),
        ("BMP tinggi -2^31", gawe_bmp(2, -2147483648, data=bytes(64)),
         False),
        ("BMP dimensi raksasa", gawe_bmp(8192, 8192, data=bytes(64)),
         False),
    ]
    for i in range(60):
        b = bytearray(ppm_sah if i % 2 == 0 else bmp_sah)
        for _ in range(rng.randint(1, 10)):
            b[rng.randrange(len(b))] = rng.randrange(256)
        kasus.append((f"fuzz gambar mutasi #{i}", bytes(b), None))
    for i in range(30):
        dhasar = ppm_sah if i % 2 == 0 else bmp_sah
        kasus.append((f"fuzz gambar terpotong #{i}",
                      dhasar[:rng.randrange(len(dhasar))], None))

    folder = wadhah / "gambar"
    folder.mkdir()
    for i, (_, bita, _) in enumerate(kasus):
        (folder / f"{i}.bin").write_bytes(bita)
    asil = mlaku_kelompok(binari, folder, len(kasus), jinis="gambar",
                          ukuran_kelompok=40)
    for i, (jeneng, _, ok_dikarepake) in enumerate(kasus):
        nilai, gagal = asil[i]
        ok = nilai is not None and "ok" in nilai
        if ok and ok_dikarepake is not None:
            ok = (nilai["ok"] == "true") == ok_dikarepake
        if ok and nilai["ok"] == "true":
            # Piksel harus persis jembar*dhuwur dan dalam batas.
            ok = (int(nilai["piksel"])
                  == int(nilai["gj"]) * int(nilai["gd"])
                  and int(nilai["piksel"]) <= 8388608)
        if ok and nilai["ok"] != "true":
            # Gagal wajib dengan galat jelas, bukan diam.
            ok = int(nilai["galat_dawa"]) > 0
        priksa(jeneng, ok, gagal or f"nilai={nilai}", "gambar")


# ------------------------------------------------------------------
# Renderer: penolakan fail-closed lewat jendela_raster/mlaku_raster
# ------------------------------------------------------------------

def uji_renderer(binari, wadhah):
    dhasar = wadhah / "renderer"
    dhasar.mkdir()
    # Rahasia di luar wadhah aset untuk traversal/symlink.
    (dhasar / "rahasia.css").write_text("body{color:red}", encoding="utf-8")
    (dhasar / "rahasia.ppm").write_bytes(b"P6\n1 1\n255\n\xff\x00\x00")
    ppm_sah = b"P6\n2 2\n255\n" + bytes(range(12))

    # (jeneng, index.html, berkas tambahan, harapan, tembung, mlaku)
    # harapan: "ditolak" (jendela_raster gagal), "ditampa",
    # "mlaku-ditolak" (jendela diterima, mlaku gagal validasi),
    # "mlaku-platform" (lolos validasi, gagal buka jendela tanpa
    # DISPLAY). tembung: potongan galat yang wajib ada (huruf cilik).
    K = []
    def tambah(jeneng, html, harapan, tembung="", berkas=None, mlaku=False):
        K.append((jeneng, html, berkas or {}, harapan, tembung, mlaku))

    tambah("kontrol sah", "<html><body><p>Halo</p></body></html>", "ditampa")
    tambah("script sebaris", "<body><script>alert(1)</script></body>",
           "ditolak", "script")
    tambah("script huruf gedhe", "<body><SCRIPT>alert(1)</SCRIPT></body>",
           "ditolak", "script")
    tambah("script src eksternal",
           "<body><script src='https://example.com/x.js'></script></body>",
           "ditolak", "script")
    tambah("onclick", "<body><button onclick='x()'>A</button></body>",
           "ditolak", "onclick")
    tambah("ONMOUSEOVER huruf gedhe",
           "<body><div ONMOUSEOVER='x()'>A</div></body>",
           "ditolak", "onmouseover")
    tambah("onerror img", "<body><img src='x.ppm' onerror='x()'></body>",
           "ditolak", "onerror")
    tambah("onload body", "<body onload='x()'>A</body>", "ditolak", "onload")
    tambah("javascript href",
           "<body><a href='javascript:alert(1)'>A</a></body>",
           "ditolak", "javascript")
    tambah("javascript href spasi+huruf gedhe",
           "<body><a href='  JaVaScRiPt:alert(1)'>A</a></body>",
           "ditolak", "javascript")
    tambah("javascript href entitas",
           "<body><a href='&#106;avascript:alert(1)'>A</a></body>",
           "ditolak", "javascript")
    tambah("javascript formaction",
           "<body><form><button formaction='javascript:x()'>A</button>"
           "</form></body>", "ditolak", "javascript")
    tambah("iframe", "<body><iframe src='x.html'></iframe></body>",
           "ditolak", "iframe")
    tambah("object", "<body><object data='x.swf'></object></body>",
           "ditolak", "object")
    tambah("embed", "<body><embed src='x.swf'></body>", "ditolak", "embed")
    tambah("id ganda", "<body><p id=a>1</p><p id=a>2</p></body>",
           "ditolak", "id ganda")
    tambah("input file", "<body><input type='file' name='f'></body>",
           "ditolak", "file")
    tambah("data-kejadian asing",
           "<body><button data-prentah='uji' data-kejadian='hover'>A"
           "</button></body>", "ditolak", "data-kejadian")
    tambah("data-prentah tak terdaftar",
           "<body><button data-prentah='asing'>A</button></body>",
           "mlaku-ditolak", "asing", mlaku=True)
    tambah("data-prentah terdaftar lolos validasi",
           "<body><button data-prentah='uji'>A</button></body>",
           "mlaku-platform", "", mlaku=True)
    # url()/@import/expression di CSS, dari <style> maupun berkas.
    tambah("url eksternal di style",
           "<style>body{background:url(https://example.com/x.png)}</style>"
           "<body>A</body>", "ditolak", "url()")
    tambah("url protokol-relatif di style",
           "<style>body{background:url(//example.com/x.png)}</style>"
           "<body>A</body>", "ditolak", "url()")
    tambah("url data di style",
           "<style>body{background:url(data:image/png;base64,AAAA)}</style>"
           "<body>A</body>", "ditolak", "url()")
    tambah("URL huruf gedhe di style",
           "<style>body{background:URL(x.png)}</style><body>A</body>",
           "ditolak", "url()")
    tambah("@import eksternal",
           "<style>@import 'https://example.com/x.css';</style><body>A</body>",
           "ditolak", "@import")
    tambah("@import lokal pun ditolak",
           "<style>@import 'gaya.css';</style><body>A</body>",
           "ditolak", "@import", berkas={"gaya.css": "body{color:red}"})
    tambah("expression di style",
           "<style>body{width:expression(alert(1))}</style><body>A</body>",
           "ditolak", "expression")
    tambah("url di berkas css",
           "<head><link rel='stylesheet' href='gaya.css'></head><body>A</body>",
           "ditolak", "url()",
           berkas={"gaya.css": "body{background:url(../rahasia.png)}"})
    tambah("url di komentar css diterima",
           "<style>/* url(https://example.com) */ body{color:red}</style>"
           "<body>A</body>", "ditampa")
    # Traversal dan rujukan luar wadhah.
    tambah("traversal link ../",
           "<head><link rel='stylesheet' href='../rahasia.css'></head>"
           "<body>A</body>", "ditolak", "wadhah")
    tambah("traversal img ../", "<body><img src='../rahasia.ppm'></body>",
           "ditolak", "wadhah")
    tambah("traversal persen %2e%2e",
           "<body><img src='%2e%2e/rahasia.ppm'></body>",
           "ditolak", "wadhah")
    tambah("traversal ..%2f", "<body><img src='..%2frahasia.ppm'></body>",
           "ditolak", "wadhah")
    tambah("traversal ....//", "<body><img src='....//rahasia.ppm'></body>",
           "ditolak", "")
    tambah("traversal garis miring terbalik",
           "<body><img src='..\\rahasia.ppm'></body>", "ditolak", "")
    tambah("jalur mutlak img", "<body><img src='/etc/passwd'></body>",
           "ditolak", "mutlak")
    tambah("img https", "<body><img src='https://example.com/x.ppm'></body>",
           "ditolak", "url")
    tambah("img protokol-relatif",
           "<body><img src='//example.com/x.ppm'></body>", "ditolak", "url")
    tambah("img data URI",
           "<body><img src='data:image/png;base64,AAAA'></body>",
           "ditolak", "url")
    tambah("img file URI", "<body><img src='file:///etc/passwd'></body>",
           "ditolak", "url")
    tambah("link stylesheet https",
           "<head><link rel='stylesheet' href='https://example.com/x.css'>"
           "</head><body>A</body>", "ditolak", "url")
    tambah("img rusak lokal", "<body><img src='rusak.ppm'></body>",
           "ditolak", "didekode", berkas={"rusak.ppm": b"P6\n9 9\n255\nx"})
    tambah("img PNG lokal ditolak jelas", "<body><img src='x.png'></body>",
           "ditolak", "didekode",
           berkas={"x.png": b"\x89PNG\r\n\x1a\n" + bytes(64)})
    tambah("img sah lokal", "<body><img src='x.ppm'></body>", "ditampa",
           berkas={"x.ppm": ppm_sah})
    tambah("img src kosong diterima", "<body><img alt='kosong'></body>",
           "ditampa")
    tambah("css sah lokal",
           "<head><link rel='stylesheet' href='gaya.css'></head>"
           "<body><p>A</p></body>", "ditampa",
           berkas={"gaya.css": "p{color:#123456;width:-5px}"})
    # Diterima terukur: tidak dimuat/dijalankan renderer.
    tambah("href https tidak dinavigasi",
           "<body><a href='https://example.com'>A</a></body>", "ditampa")
    tambah("meta refresh diabaikan",
           "<head><meta http-equiv='refresh' content='0;url=https://example.com'>"
           "</head><body>A</body>", "ditampa")
    tambah("srcset eksternal diabaikan",
           "<body><img src='x.ppm' srcset='https://example.com/x.ppm 2x'>"
           "</body>", "ditampa", berkas={"x.ppm": ppm_sah})
    tambah("css ekstrem diterima terukur",
           "<style>div{width:-999px;height:999999999px;color:#zzzzzz;"
           "font-size:99999px;background:rgb(999,-5,abc)}</style>"
           "<body><div>A</div></body>", "ditampa")
    tambah("javascript huruf gedhe tanpa spasi",
           "<body><a href='JAVASCRIPT:alert(1)'>A</a></body>",
           "ditolak", "javascript")
    tambah("z-index raksasa tidak runtuh renderer",
           "<body><div style='z-index:" + "9" * 21 + "'>x</div></body>",
           "ditampa")
    tambah("flex dalam 300 tidak runtuh renderer",
           "<body>" + "<div style='display:flex'>" * 300 + "jero"
           + "</div>" * 300 + "</body>", "ditampa")
    tambah("html dalam 5000 diterima",
           "<body>" + "<div>" * 5000 + "jero" + "</div>" * 5000 + "</body>",
           "ditampa")
    tambah("entitas rusak diterima",
           "<body><p>&unknown; &#xZZ; &#999999999; a&b</p></body>",
           "ditampa")

    for i, (jeneng, html, berkas, harapan, tembung, mlaku) in enumerate(K):
        wadhah = dhasar / f"kasus-{i}"
        wadhah.mkdir()
        (wadhah / "index.html").write_text(html, encoding="utf-8")
        for nama, isi in berkas.items():
            if isinstance(isi, bytes):
                (wadhah / nama).write_bytes(isi)
            else:
                (wadhah / nama).write_text(isi, encoding="utf-8")
        env = {"KASUS_WADHAH": str(wadhah),
               "KASUS_MLAKU": "1" if mlaku else "0"}
        kode, metu, galat, _ = lakokake([str(binari)], env=lingkungan(env),
                                        wates=30)
        gabungan = metu + galat
        if harapan == "ditolak":
            ok = (kode == 0 and "DITOLAK:" in metu
                  and tembung in gabungan.lower())
        elif harapan == "ditampa":
            ok = kode == 0 and "DITAMPA" in metu
        elif harapan == "mlaku-ditolak":
            ok = (kode == 0 and "MLAKU-DITOLAK:" in metu
                  and tembung in gabungan.lower())
        else:  # mlaku-platform: lolos validasi, gagal buka jendela
            ok = (kode == 0 and "MLAKU-DITOLAK:" in metu
                  and "asing" not in gabungan.lower()
                  and "prentah" not in gabungan.lower())
        priksa(f"renderer: {jeneng}", ok,
               f"harapan={harapan} kode={kode} metu={metu.strip()[:240]!r} "
               f"galat={galat.strip()[:160]!r}", "renderer")

    # Kasus berkas khusus: symlink keluar, ukuran melewati batas,
    # index kosong/bukan UTF-8.
    khusus = []
    w = dhasar / "symlink-img"; w.mkdir()
    (w / "index.html").write_text("<body><img src='x.ppm'></body>",
                                  encoding="utf-8")
    (w / "x.ppm").symlink_to(dhasar / "rahasia.ppm")
    khusus.append(("symlink img keluar wadhah", w, "wadhah"))
    w = dhasar / "symlink-css"; w.mkdir()
    (w / "index.html").write_text(
        "<head><link rel='stylesheet' href='gaya.css'></head><body>A</body>",
        encoding="utf-8")
    (w / "gaya.css").symlink_to(dhasar / "rahasia.css")
    khusus.append(("symlink css keluar wadhah", w, "wadhah"))
    w = dhasar / "html-gedhe"; w.mkdir()
    (w / "index.html").write_text(
        "<body><p>" + "x" * (2097152 + 100) + "</p></body>",
        encoding="utf-8")
    khusus.append(("index.html melewati 2 MiB", w, "terlalu besar"))
    w = dhasar / "css-gedhe"; w.mkdir()
    (w / "index.html").write_text(
        "<head><link rel='stylesheet' href='gaya.css'></head><body>A</body>",
        encoding="utf-8")
    (w / "gaya.css").write_text("p{color:red}" * 200000, encoding="utf-8")
    khusus.append(("css melewati 2 MiB", w, "terlalu besar"))
    w = dhasar / "img-gedhe"; w.mkdir()
    (w / "index.html").write_text("<body><img src='x.ppm'></body>",
                                  encoding="utf-8")
    with open(w / "x.ppm", "wb") as f:  # berkas jarang (sparse)
        f.truncate(8388608 + 1)
    khusus.append(("img melewati 8 MiB", w, "terlalu besar"))
    w = dhasar / "index-kosong"; w.mkdir()
    (w / "index.html").write_text("   \n", encoding="utf-8")
    khusus.append(("index.html kosong", w, "kosong"))
    w = dhasar / "index-bukan-utf8"; w.mkdir()
    (w / "index.html").write_bytes(b"<body>\xff\xfe\x80 rusak</body>")
    khusus.append(("index.html bukan UTF-8", w, ""))
    w = dhasar / "tanpa-index"; w.mkdir()
    khusus.append(("tanpa index.html", w, "index.html"))

    for jeneng, wadhah, tembung in khusus:
        env = {"KASUS_WADHAH": str(wadhah), "KASUS_MLAKU": "0"}
        kode, metu, galat, _ = lakokake([str(binari)], env=lingkungan(env),
                                        wates=30)
        ok = (kode == 0 and "DITOLAK:" in metu
              and tembung in (metu + galat).lower())
        priksa(f"renderer: {jeneng}", ok,
               f"kode={kode} metu={metu.strip()[:240]!r} "
               f"galat={galat.strip()[:160]!r}", "renderer")


def utama():
    if not JOWO.exists():
        print(f"LEWATI: binari jowo ora ana ing {JOWO}")
        return 0
    print(f"jowo: {JOWO}\nbenih fuzz: {BENIH}", flush=True)
    with tempfile.TemporaryDirectory(prefix="fuzz-raster-") as tmp:
        w = Path(tmp)
        binari_parser = kompile_harness(
            w, "harness-parser", SUMBER_PARSER.format(oyod=OYOD))
        binari_font = kompile_harness(
            w, "harness-font-gambar", SUMBER_FONT_GAMBAR.format(oyod=OYOD))
        binari_renderer = kompile_harness(w, "harness-renderer",
                                          SUMBER_RENDERER)
        if binari_parser:
            uji_fuzz_parser(binari_parser, w)
            uji_terarah_parser(binari_parser, w)
            uji_besar_parser(binari_parser, w)
        if binari_font:
            uji_font(binari_font, w)
            uji_gambar(binari_font, w)
        if binari_renderer:
            uji_renderer(binari_renderer, w)
    print("\nper kategori (lulus/gagal):")
    for kategori in sorted(KATEGORI):
        lulus, gagal = KATEGORI[kategori]
        print(f"  {kategori}: {lulus}/{lulus + gagal}")
    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(utama())
