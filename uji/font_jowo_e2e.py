#!/usr/bin/env python3
"""E2E font TrueType murni .jowo (trapan v0.35): pustaka/trapan/font.jowo.

Sing dipriksa: muat font subset DejaVuSans-Jowo.ttf sing dikirim bareng
(cmap format 12, kern format 0, glyf sederhana lan composite), cmap
format 4 (sub-tabel 12 didhelikake), font sintetik cilik gawean uji iki
(loca format cendhak, cmap 4, kern), ukur/kern, caret loro arah,
bungkus baris, ellipsis, bitmap/atlas cache, gambar menyang
framebuffer + PPM (hash), lan fuzz mutasi header (ora oleh crash).

Ora ana klaim shaping/emoji/RTL: teks digambar titik kode demi titik
kode kiwa menyang tengen.

Lakokake: python3 uji/font_jowo_e2e.py [dalan-jowo]
"""
import hashlib
import os
import random
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
FONT_JOWO = OYOD / "pustaka" / "trapan" / "font.jowo"
FONT_TTF = OYOD / "pustaka" / "trapan" / "font" / "DejaVuSans-Jowo.ttf"
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def mlaku(wadhah, jeneng, sumber, argumen=(), timeout=120):
    layang = wadhah / f"{jeneng}.jowo"
    layang.write_text(sumber)
    wiwit = time.time()
    r = subprocess.run([str(JOWO), str(layang), "--", *argumen],
                       capture_output=True, text=True, timeout=timeout)
    return r, time.time() - wiwit


def nilai(weton):
    asil = {}
    for baris in weton.splitlines():
        if "=" in baris:
            k, v = baris.split("=", 1)
            asil[k.strip()] = v.strip()
    return asil


def gawe_font_sintetik():
    """TTF paling cilik: 3 glyph, loca cendhak, cmap 4, kern (1,2)=-100."""
    def u16(*v):
        return struct.pack(">" + "H" * len(v), *v)

    def s16(*v):
        return struct.pack(">" + "h" * len(v), *v)

    def u32(*v):
        return struct.pack(">" + "I" * len(v), *v)

    head = bytearray(54)
    struct.pack_into(">I", head, 0, 0x00010000)
    struct.pack_into(">I", head, 12, 0x5F0F3CF5)
    struct.pack_into(">H", head, 18, 1000)          # unitsPerEm
    struct.pack_into(">h", head, 50, 0)             # indexToLocFormat cendhak
    hhea = bytearray(36)
    struct.pack_into(">hhh", hhea, 4, 800, -200, 0)
    struct.pack_into(">H", hhea, 34, 3)             # numberOfHMetrics
    maxp = u32(0x00010000) + u16(3) + bytes(26)
    hmtx = u16(500, 0, 600, 0, 600, 0)
    # cmap format 4: segmen 'A'..'B' -> gid 1..2 (delta -64), 0xFFFF.
    seg = 2
    cmap4 = (u16(4, 16 + 8 * seg, 0, seg * 2, 4, 1, 0)
             + u16(66, 0xFFFF) + u16(0) + u16(65, 0xFFFF)
             + s16(-64, 1) + u16(0, 0))
    cmap = u16(0, 1) + u16(3, 1) + u32(12) + cmap4

    def glyph_telu(x0, x1, puncak):
        # Siji kontur, 3 titik ing kurva: (x0,0) (x1,0) ((x0+x1)//2,puncak)
        pts = [(x0, 0), (x1, 0), ((x0 + x1) // 2, puncak)]
        sirah = s16(1, x0, 0, x1, puncak) + u16(2) + u16(0)
        bendera = bytes([0x01, 0x01, 0x01])
        xs = b""
        x = 0
        for px, _ in pts:
            xs += s16(px - x)
            x = px
        ys = b""
        y = 0
        for _, py in pts:
            ys += s16(py - y)
            y = py
        g = sirah + bendera + xs + ys
        return g + b"\0" * (-len(g) % 2)

    g1 = glyph_telu(0, 500, 700)
    g2 = glyph_telu(0, 500, 700)
    glyf = g1 + g2
    loca = u16(0, 0, len(g1) // 2, len(glyf) // 2)
    kern = u16(0, 1) + u16(0, 20, 1) + u16(1, 6, 0, 0) + u16(1, 2) + s16(-100)
    tabel = [(b"head", bytes(head)), (b"hhea", bytes(hhea)),
             (b"maxp", maxp), (b"hmtx", hmtx), (b"cmap", cmap),
             (b"loca", loca), (b"glyf", glyf), (b"kern", kern)]
    sirah = u32(0x00010000) + u16(len(tabel), 0, 0, 0)
    pos = 12 + len(tabel) * 16
    direktori = b""
    isi = b""
    for tag, data in tabel:
        direktori += tag + u32(0, pos, len(data))
        isi += data + b"\0" * (-len(data) % 4)
        pos += len(data) + (-len(data) % 4)
    return sirah + direktori + isi


SUMBER_UTAMA = """
nganggo "{font_jowo}" dadi fnt

fungsi muat(dalan: &tulisan) -> dhaptar<utuh>:
    cocogake waca_bita(dalan):
        Kasil(bita):
            mbalekake fnt.tr_font_muat(bita)
        Kliru(e):
            iki kosong: dhaptar<utuh> = []
            mbalekake kosong

iki font = muat(argumen(0))
nulis "sah=" + dadi_tulisan(fnt.tr_font_sah(font))
nulis "info=" + fnt.tr_font_info(font)
nulis "gid_A=" + dadi_tulisan(fnt.tr_font_glyph(font, 65))
nulis "gid_e=" + dadi_tulisan(fnt.tr_font_glyph(font, 233))
nulis "gid_panah=" + dadi_tulisan(fnt.tr_font_glyph(font, 8594))
nulis "gid_astral=" + dadi_tulisan(fnt.tr_font_glyph(font, 128512))
nulis "gid_ora_ana=" + dadi_tulisan(fnt.tr_font_glyph(font, 1114111))
nulis "ukur_halo=" + dadi_tulisan(fnt.tr_font_ukur(font, "Halo", 24))
nulis "ukur_av=" + dadi_tulisan(fnt.tr_font_ukur(font, "AV", 24))
nulis "ukur_a_v=" + dadi_tulisan(fnt.tr_font_ukur(font, "A V", 24))
nulis "munggah=" + dadi_tulisan(fnt.tr_font_munggah(font, 24))
nulis "mudhun=" + dadi_tulisan(fnt.tr_font_mudhun(font, 24))
nulis "dhuwur_baris=" + dadi_tulisan(fnt.tr_font_dhuwur_baris(font, 24))
iki teks = "Sugeng rawuh"
nulis "caret0=" + dadi_tulisan(fnt.tr_font_caret_x(font, teks, 0, 20))
nulis "caret_pungkasan=" + dadi_tulisan(fnt.tr_font_caret_x(font, teks, 12, 20))
nulis "ukur_teks=" + dadi_tulisan(fnt.tr_font_ukur(font, teks, 20))
iki bali = 0
iki i = 0
nalika i <= 12:
    yen fnt.tr_font_indeks_saka_x(font, teks, fnt.tr_font_caret_x(font, teks, i, 20), 20) == i:
        bali = bali + 1
    i = i + 1
nulis "caret_bali=" + dadi_tulisan(bali)
iki baris = fnt.tr_font_bungkus(font, "Teks dawa dibungkus kanthi otomatis menyang baris sabanjure yen ora muat.", 18, 220.0)
nulis "bungkus_cacah=" + dadi_tulisan(dawa(baris))
i = 0
nalika i < dawa(baris):
    nulis "bungkus_" + dadi_tulisan(i) + "=" + baris[i]
    nulis "bungkus_ambane_" + dadi_tulisan(i) + "=" + dadi_tulisan(fnt.tr_font_ukur(font, baris[i], 18))
    i = i + 1
iki tembung_dawa = fnt.tr_font_bungkus(font, "supercalifragilisticexpialidocious", 18, 80.0)
nulis "tembung_dawa_cacah=" + dadi_tulisan(dawa(tembung_dawa))
nulis "ellipsis=" + fnt.tr_font_ellipsis(font, "Sugeng rawuh ing Jowo, basa Jawa", 18, 120.0)
nulis "ellipsis_muat=" + fnt.tr_font_ellipsis(font, "Halo", 18, 120.0)
nulis "ellipsis_cilik=" + fnt.tr_font_ellipsis(font, "Halo donya", 18, 2.0)
iki atlas = fnt.tr_font_atlas_anyar()
iki bmp = fnt.tr_font_bitmap_kode(font, atlas, 65, 24)
iki gunggung_alfa = 0
i = 4
nalika i < dawa(bmp):
    gunggung_alfa = gunggung_alfa + bmp[i]
    i = i + 1
nulis "bmp_a=" + dadi_tulisan(bmp[0]) + "," + dadi_tulisan(bmp[1]) + "," + dadi_tulisan(bmp[2]) + "," + dadi_tulisan(bmp[3]) + "," + dadi_tulisan(gunggung_alfa)
iki bmp_e = fnt.tr_font_bitmap_kode(font, atlas, 233, 24)
nulis "bmp_e_dhuwur=" + dadi_tulisan(bmp_e[3])
nulis "atlas_cacah=" + dadi_tulisan(fnt.tr_font_atlas_cacah(atlas))
# Gambar menyang framebuffer, banjur PPM.
iki ambane = 640
iki dhuwur = 220
iki fb: dhaptar<utuh> = []
i = 0
nalika i < ambane * dhuwur:
    tambah(fb, 4294967295)
    i = i + 1
fnt.tr_font_gambar(font, atlas, fb, ambane, dhuwur, 16, 44, "Sugeng rawuh ing Jowo!", 32, 1118481)
fnt.tr_font_gambar(font, atlas, fb, ambane, dhuwur, 16, 84, "Basa Jawa lan Indonesia: é è ê ā ī ū ṅ ṭ ḍ", 24, 1118481)
fnt.tr_font_gambar(font, atlas, fb, ambane, dhuwur, 16, 118, "AV Wa To — “kutip” … → ✓ ★ € Rp50.000", 24, 1118481)
fnt.tr_font_gambar_baris(font, atlas, fb, ambane, dhuwur, 16, 132, "Teks dawa dibungkus kanthi otomatis menyang baris sabanjure yen ora muat ing ambane sing diwenehake.", 18, 3355443, 420.0)
iki peteng = 0
iki hash = 0
i = 0
nalika i < dawa(fb):
    yen fb[i] != 4294967295:
        peteng = peteng + 1
    hash = (hash * 31 + fb[i] % 1000003) % 1000000007
    i = i + 1
nulis "fb_peteng=" + dadi_tulisan(peteng)
nulis "fb_hash=" + dadi_tulisan(hash)
nulis "atlas_sawise_gambar=" + dadi_tulisan(fnt.tr_font_atlas_cacah(atlas))
iki ppm: dhaptar<utuh> = []
iki sirah = "P6\\n640 220\\n255\\n"
i = 0
nalika i < dawa(sirah):
    tambah(ppm, aksara(sirah, i))
    i = i + 1
i = 0
nalika i < dawa(fb):
    tambah(ppm, (fb[i] / 65536) % 256)
    tambah(ppm, (fb[i] / 256) % 256)
    tambah(ppm, fb[i] % 256)
    i = i + 1
cocogake simpen_bita(argumen(1), ppm):
    Kasil(n):
        nulis "ppm=" + dadi_tulisan(n)
    Kliru(e):
        nulis "ppm_gagal=" + e
# Ukur kacepetan: gambar baris sing padha bola-bali (atlas kebak).
iki puteran = 0
nalika puteran < 200:
    fnt.tr_font_gambar(font, atlas, fb, ambane, dhuwur, 16, 200, "Sugeng rawuh ing Jowo, basa Jawa lan Indonesia!", 20, 1118481)
    puteran = puteran + 1
nulis "puteran_rampung=200"
"""

SUMBER_CMAP4 = """
nganggo "{font_jowo}" dadi fnt
cocogake waca_bita(argumen(0)):
    Kasil(bita):
        iki font = fnt.tr_font_muat(bita)
        nulis "sah=" + dadi_tulisan(fnt.tr_font_sah(font))
        nulis "info=" + fnt.tr_font_info(font)
        nulis "gid_A=" + dadi_tulisan(fnt.tr_font_glyph(font, 65))
        nulis "gid_e=" + dadi_tulisan(fnt.tr_font_glyph(font, 233))
        nulis "gid_astral=" + dadi_tulisan(fnt.tr_font_glyph(font, 128512))
        iki atlas = fnt.tr_font_atlas_anyar()
        iki bmp = fnt.tr_font_bitmap_kode(font, atlas, 65, 24)
        nulis "bmp_a_ambane=" + dadi_tulisan(bmp[2])
        nulis "bmp_a_dhuwur=" + dadi_tulisan(bmp[3])
    Kliru(e):
        nulis "gagal=" + e
"""

SUMBER_FUZZ = """
nganggo "{font_jowo}" dadi fnt
iki sah = 0
iki ora_sah = 0
iki i = 0
nalika i < cacah_argumen():
    cocogake waca_bita(argumen(i)):
        Kasil(bita):
            iki font = fnt.tr_font_muat(bita)
            yen fnt.tr_font_sah(font):
                sah = sah + 1
                iki atlas = fnt.tr_font_atlas_anyar()
                fnt.tr_font_glyph(font, 65)
                fnt.tr_font_ukur(font, "Halo AV é", 20)
                fnt.tr_font_bitmap_kode(font, atlas, 65, 20)
                fnt.tr_font_bitmap_kode(font, atlas, 233, 20)
            liyane:
                ora_sah = ora_sah + 1
        Kliru(e):
            ora_sah = ora_sah + 1
    i = i + 1
nulis "sah=" + dadi_tulisan(sah)
nulis "ora_sah=" + dadi_tulisan(ora_sah)
"""


def main():
    priksa("font_ttf_ana", FONT_TTF.exists(), str(FONT_TTF))
    priksa("font_lisensi_ana",
           (FONT_TTF.parent / "LISENSI-DejaVu.txt").exists())
    with tempfile.TemporaryDirectory() as tmp:
        w = Path(tmp)
        ppm = w / "render.ppm"
        r, suwene = mlaku(w, "utama",
                          SUMBER_UTAMA.format(font_jowo=FONT_JOWO),
                          [str(FONT_TTF), str(ppm)])
        n = nilai(r.stdout)
        priksa("utama_mlaku", r.returncode == 0, r.stdout + r.stderr)
        priksa("muat_sah", n.get("sah") == "true", str(n))
        priksa("info", n.get("info") == "unitsPerEm=2048 glyph=2057 "
               "munggah=1901 mudhun=-483 cmap=12 kern=2535", n.get("info", ""))
        priksa("gid", (n.get("gid_A"), n.get("gid_e"), n.get("gid_panah"),
                       n.get("gid_astral"), n.get("gid_ora_ana"))
               == ("34", "169", "1082", "1945", "0"), str(n))
        priksa("ukur_halo", abs(float(n.get("ukur_halo", 0)) - 54.10546875) < 1e-9,
               n.get("ukur_halo", ""))
        priksa("kern_av", abs(float(n.get("ukur_av", 0)) - 31.30078125) < 1e-9
               and float(n.get("ukur_av", 0)) < float(n.get("ukur_a_v", 0)),
               str(n))
        priksa("metrik", (n.get("munggah"), n.get("mudhun"),
                          n.get("dhuwur_baris")) == ("22", "6", "28"), str(n))
        priksa("caret", n.get("caret0") == "0"
               and abs(float(n.get("caret_pungkasan", 0))
                       - float(n.get("ukur_teks", 1))) < 1e-9
               and n.get("caret_bali") == "13", str(n))
        cacah_baris = int(n.get("bungkus_cacah", 0))
        priksa("bungkus", cacah_baris >= 3 and all(
            float(n.get(f"bungkus_ambane_{i}", 999)) <= 220.0
            for i in range(cacah_baris)), str(n))
        priksa("tembung_dawa_pecah", int(n.get("tembung_dawa_cacah", 0)) >= 3,
               str(n))
        priksa("ellipsis", n.get("ellipsis", "").endswith("…")
               and n.get("ellipsis_muat") == "Halo"
               and n.get("ellipsis_cilik") == "", str(n))
        bmp = n.get("bmp_a", "").split(",")
        priksa("bitmap_a", len(bmp) == 5 and bmp[:4] == ["0", "-18", "17", "18"]
               and int(bmp[4]) > 20000, n.get("bmp_a", ""))
        priksa("bitmap_composite_e", int(n.get("bmp_e_dhuwur", 0)) == 21, str(n))
        priksa("atlas", n.get("atlas_cacah") == "2"
               and int(n.get("atlas_sawise_gambar", 0)) > 50, str(n))
        priksa("framebuffer", int(n.get("fb_peteng", 0)) > 5000, str(n))
        print(f"     fb_hash={n.get('fb_hash')} peteng={n.get('fb_peteng')} "
              f"suwene={suwene:.2f}s (kalebu 200 gambar ulang)")
        priksa("ppm", ppm.exists() and ppm.stat().st_size == 15 + 640 * 220 * 3,
               str(ppm))
        if ppm.exists():
            print("     ppm_sha256=" + hashlib.sha256(ppm.read_bytes()).hexdigest())

        # cmap format 4: didhelikake sub-tabel format 12.
        data = bytearray(FONT_TTF.read_bytes())
        cacah_tabel = struct.unpack(">H", data[4:6])[0]
        for i in range(cacah_tabel):
            tag, _chk, off, _ln = struct.unpack(
                ">4sIII", data[12 + i * 16:28 + i * 16])
            if tag == b"cmap":
                cacah_sub = struct.unpack(">H", data[off + 2:off + 4])[0]
                for j in range(cacah_sub):
                    sub = struct.unpack(
                        ">I", data[off + 4 + j * 8 + 4:off + 4 + j * 8 + 8])[0]
                    fmt = struct.unpack(">H", data[off + sub:off + sub + 2])[0]
                    if fmt == 12:
                        struct.pack_into(">H", data, off + sub, 14)
        cmap4 = w / "cmap4.ttf"
        cmap4.write_bytes(bytes(data))
        r, _ = mlaku(w, "cmap4", SUMBER_CMAP4.format(font_jowo=FONT_JOWO),
                     [str(cmap4)])
        n = nilai(r.stdout)
        priksa("cmap4_mlaku", r.returncode == 0, r.stdout + r.stderr)
        priksa("cmap4", "cmap=4" in n.get("info", "")
               and n.get("gid_A") == "34" and n.get("gid_e") == "169"
               and n.get("gid_astral") == "0"
               and n.get("bmp_a_ambane") == "17"
               and n.get("bmp_a_dhuwur") == "18", str(n))

        # Font sintetik: loca cendhak + cmap 4 + kern.
        sintetik = w / "sintetik.ttf"
        sintetik.write_bytes(gawe_font_sintetik())
        r, _ = mlaku(w, "sintetik", SUMBER_CMAP4.format(font_jowo=FONT_JOWO),
                     [str(sintetik)])
        n = nilai(r.stdout)
        priksa("sintetik", r.returncode == 0 and n.get("sah") == "true"
               and "unitsPerEm=1000" in n.get("info", "")
               and "kern=1" in n.get("info", "")
               and n.get("gid_A") == "1" and n.get("gid_e") == "0"
               and int(n.get("bmp_a_ambane", 0)) > 0, r.stdout + r.stderr)

        # Fuzz mutasi header: ora oleh crash, kudu rampung.
        asli = FONT_TTF.read_bytes()
        acak = random.Random(20261224)
        dalan_fuzz = []
        for i in range(300):
            data = bytearray(asli)
            jinis = i % 4
            if jinis == 0:      # walik bita ing header/direktori
                for _ in range(acak.randint(1, 8)):
                    data[acak.randrange(0, 512)] = acak.randrange(256)
            elif jinis == 1:    # potong berkas
                data = data[:acak.randrange(0, 4096)]
            elif jinis == 2:    # offset/dawa tabel acak
                rec = 12 + acak.randrange(0, 16) * 16
                if rec + 16 <= len(data):
                    struct.pack_into(">II", data, rec + 8,
                                     acak.randrange(0, 2**31),
                                     acak.randrange(0, 2**31))
            else:               # header acak babar blas
                for j in range(64):
                    data[j] = acak.randrange(256)
            p = w / f"fuzz{i}.ttf"
            p.write_bytes(bytes(data))
            dalan_fuzz.append(str(p))
        r, suwene_fuzz = mlaku(w, "fuzz", SUMBER_FUZZ.format(font_jowo=FONT_JOWO),
                               dalan_fuzz, timeout=300)
        n = nilai(r.stdout)
        priksa("fuzz_header_ora_crash", r.returncode == 0
               and int(n.get("sah", 0)) + int(n.get("ora_sah", 0)) == 300,
               r.stdout + r.stderr)
        print(f"     fuzz: sah={n.get('sah')} ora_sah={n.get('ora_sah')} "
              f"suwene={suwene_fuzz:.2f}s")

    print()
    if GAGAL:
        print(f"GAGAL {len(GAGAL)}/{CACAH}:", ", ".join(GAGAL))
        return 1
    print(f"KABEH LULUS ({CACAH} priksa)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
