#!/usr/bin/env python3
"""E2E rasterizer murni Jowo (pustaka/trapan/raster.jowo).

Program uji Jowo dikompile backend asli dari salinan sementara
raster.jowo di samping program (modul relatif `nganggo raster`),
lalu dijalankan. Yang dibuktikan nyata: kemasan BGRA, resize dan
pakai ulang alokasi, batas ukuran ditolak tanpa merusak keadaan,
clip bertumpuk, daerah kotor dan penggabungannya, persegi,
persegi membulat anti-alias, border, garis, gradien, bayangan,
campuran alpha, blit bilinear dari dhaptar<utuh> kemasan, decode
PPM P6/P3 dan BMP 24/32, penolakan PNG yang jelas, ekspor PPM
golden (hash berkas dan piksel contoh diperiksa Python secara
mandiri), dan benchmark frame 960x620.

Lakokake: python3 uji/raster_jowo_e2e.py [jalur-jowo]
Tanpa argumen: JOWO_BIN/JOWO, asil/jowo, atau kompiler seed
~/workspace/jowo-release-work-0.34.0/binari/jowo bila ada.
"""
import hashlib
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
SEED = Path.home() / "workspace/jowo-release-work-0.34.0/binari/jowo"
if len(sys.argv) > 1:
    JOWO = Path(sys.argv[1]).resolve()
elif os.environ.get("JOWO_BIN") or os.environ.get("JOWO"):
    JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO")).resolve()
elif (OYOD / "asil" / "jowo").is_file():
    JOWO = OYOD / "asil" / "jowo"
else:
    JOWO = SEED

GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan or not katerangan else " -- " + str(katerangan)))
    if not kahanan:
        GAGAL.append(jeneng)


def kemas(r, g, b, a=255):
    return a * 16777216 + r * 65536 + g * 256 + b


PROGRAM = r'''
nganggo raster

# Kemasan BGRA dan bongkar kanal.
iki w = raster.tr_raster_warna(10, 20, 30, 40)
nulis("kemas", w)
nulis("kanal", raster.tr_raster_komponen_r(w), raster.tr_raster_komponen_g(w), raster.tr_raster_komponen_b(w), raster.tr_raster_komponen_a(w))
nulis("jepit", raster.tr_raster_warna(300, 0 - 5, 128, 255))

# Batas ukuran ditolak, keadaan lama utuh.
nulis("ukuran", raster.tr_raster_atur_ukuran(64, 48))
raster.tr_raster_resik(raster.tr_raster_warna_rgb(10, 20, 30))
nulis("ukuran_nol", raster.tr_raster_atur_ukuran(0, 48))
nulis("ukuran_gedhe", raster.tr_raster_atur_ukuran(8193, 10))
nulis("ukuran_piksel", raster.tr_raster_atur_ukuran(8192, 8192))
nulis("ukuran_tetep", raster.tr_raster_jembar(), raster.tr_raster_dhuwur(), raster.tr_raster_piksel(0, 0))
nulis("galat_ana", dawa(raster.tr_raster_galat()) > 0)

# Resize mempertahankan tumpang tindih dan memakai ulang alokasi.
raster.tr_raster_kothak(2, 2, 4, 4, raster.tr_raster_warna_rgb(255, 0, 0))
iki kapasitas_awal = raster.tr_raster_kapasitas()
nulis("resize_cilik", raster.tr_raster_atur_ukuran(32, 24), raster.tr_raster_piksel(3, 3), raster.tr_raster_kapasitas())
nulis("resize_bali", raster.tr_raster_atur_ukuran(64, 48), raster.tr_raster_piksel(3, 3), raster.tr_raster_kapasitas(), kapasitas_awal)
nulis("piksel_njaba", raster.tr_raster_piksel(64, 0), raster.tr_raster_piksel(0 - 1, 0))

# Campuran alpha: hitam alpha 128 di atas putih jadi 127.
nulis("ukuran2", raster.tr_raster_atur_ukuran(160, 120))
raster.tr_raster_resik(raster.tr_raster_warna_rgb(255, 255, 255))
raster.tr_raster_kothak(0, 0, 10, 10, raster.tr_raster_warna(0, 0, 0, 128))
nulis("campur", raster.tr_raster_piksel(5, 5))
raster.tr_raster_kothak(0, 0, 10, 10, raster.tr_raster_warna(0, 0, 0, 0))
nulis("campur_nol", raster.tr_raster_piksel(5, 5))

# Clip bertumpuk: gambar di luar clip tidak mengubah piksel.
raster.tr_raster_resik(raster.tr_raster_warna_rgb(255, 255, 255))
nulis("clip_dorong", raster.tr_raster_clip_dorong(20, 20, 10, 10), raster.tr_raster_clip_cacah())
raster.tr_raster_kothak(0, 0, 160, 120, raster.tr_raster_warna_rgb(255, 0, 0))
nulis("clip_njero", raster.tr_raster_piksel(25, 25))
nulis("clip_njaba", raster.tr_raster_piksel(5, 5), raster.tr_raster_piksel(35, 25))
nulis("clip_copot", raster.tr_raster_clip_copot(), raster.tr_raster_clip_cacah())
nulis("clip_dhasar", raster.tr_raster_clip_copot())
iki dorong_ok = 0
iki i = 0
nalika i < 40:
    yen raster.tr_raster_clip_dorong(0, 0, 10, 10):
        dorong_ok = dorong_ok + 1
    i = i + 1
nulis("clip_wates", dorong_ok, raster.tr_raster_clip_cacah())
raster.tr_raster_clip_resik()
nulis("clip_resik", raster.tr_raster_clip_cacah())

# Daerah kotor: dua persegi jauh terpisah, yang bersentuhan gabung.
raster.tr_raster_resik(raster.tr_raster_warna_rgb(255, 255, 255))
raster.tr_raster_kotor_resik()
raster.tr_raster_kothak(0, 0, 10, 10, raster.tr_raster_warna_rgb(0, 0, 0))
raster.tr_raster_kothak(100, 100, 10, 10, raster.tr_raster_warna_rgb(0, 0, 0))
nulis("kotor_loro", raster.tr_raster_kotor_cacah())
raster.tr_raster_kothak(10, 0, 5, 10, raster.tr_raster_warna_rgb(0, 0, 0))
nulis("kotor_gabung", raster.tr_raster_kotor_cacah())
iki (kx, ky, kw, kh) = raster.tr_raster_kotor_jupuk(0)
iki (kx2, ky2, kw2, kh2) = raster.tr_raster_kotor_jupuk(1)
nulis("kotor_kothak", kx, ky, kw, kh, kx2, ky2, kw2, kh2)
raster.tr_raster_kotor_resik()
nulis("kotor_resik", raster.tr_raster_kotor_cacah())

# Persegi membulat anti-alias, border, garis, gradien, bayangan.
raster.tr_raster_resik(raster.tr_raster_warna_rgb(255, 255, 255))
raster.tr_raster_kothak_bunder(10, 10, 40, 30, 10, raster.tr_raster_warna_rgb(0, 0, 0))
nulis("bunder_pojok", raster.tr_raster_piksel(10, 10))
nulis("bunder_tengah", raster.tr_raster_piksel(30, 25))
nulis("bunder_tepi", raster.tr_raster_komponen_r(raster.tr_raster_piksel(13, 12)))
raster.tr_raster_wates(60, 10, 40, 30, 3, 6, raster.tr_raster_warna_rgb(0, 0, 255))
nulis("wates_tepi", raster.tr_raster_piksel(80, 11))
nulis("wates_tengah", raster.tr_raster_piksel(80, 25))
nulis("wates_pojok", raster.tr_raster_piksel(60, 10))
raster.tr_raster_garis(0, 60, 50, 60, 3, raster.tr_raster_warna_rgb(255, 0, 0))
nulis("garis_tengah", raster.tr_raster_piksel(25, 60))
nulis("garis_adoh", raster.tr_raster_piksel(25, 64))
raster.tr_raster_gradien(0, 70, 101, 5, raster.tr_raster_warna_rgb(0, 0, 0), raster.tr_raster_warna_rgb(255, 255, 255), 0)
nulis("gradien", raster.tr_raster_piksel(0, 72), raster.tr_raster_piksel(50, 72), raster.tr_raster_piksel(100, 72))
raster.tr_raster_ayangan(110, 70, 30, 20, 4, 4, 4, 6, raster.tr_raster_warna(0, 0, 0, 200))
nulis("ayangan", raster.tr_raster_komponen_r(raster.tr_raster_piksel(142, 92)))
nulis("ayangan_adoh", raster.tr_raster_piksel(105, 65))

# Blit bilinear gambar kemasan 2x2 ke 4x4.
nulis("ukuran3", raster.tr_raster_atur_ukuran(16, 16))
raster.tr_raster_resik(raster.tr_raster_warna_rgb(0, 0, 0))
iki sumber: dhaptar<utuh> = [raster.tr_raster_warna_rgb(255, 0, 0), raster.tr_raster_warna_rgb(0, 255, 0), raster.tr_raster_warna_rgb(0, 0, 255), raster.tr_raster_warna_rgb(255, 255, 255)]
nulis("gambar", raster.tr_raster_gambar(&sumber, 2, 2, 0, 0, 4, 4, 255))
nulis("gambar_pojok", raster.tr_raster_piksel(0, 0), raster.tr_raster_piksel(3, 3))
nulis("gambar_tengah", raster.tr_raster_piksel(1, 1))
iki sumber_cendhak: dhaptar<utuh> = [0, 0, 0]
nulis("gambar_cendhak", raster.tr_raster_gambar(&sumber_cendhak, 2, 2, 0, 0, 4, 4, 255))
nulis("gambar_alpha_nol", raster.tr_raster_gambar(&sumber, 2, 2, 8, 8, 4, 4, 0), raster.tr_raster_piksel(9, 9))

# Decode PPM/BMP, penolakan PNG dan berkas rusak.
iki (ok_p6, w_p6, h_p6, piksel_p6) = raster.tr_raster_muat_ppm("uji.ppm")
nulis("ppm_p6", ok_p6, w_p6, h_p6, piksel_p6[0], piksel_p6[1], piksel_p6[2], piksel_p6[3])
iki (ok_p3, w_p3, h_p3, piksel_p3) = raster.tr_raster_muat_ppm("uji3.ppm")
nulis("ppm_p3", ok_p3, w_p3, h_p3, piksel_p3[0], piksel_p3[1])
iki (ok_b24, w_b24, h_b24, piksel_b24) = raster.tr_raster_muat_bmp("uji24.bmp")
nulis("bmp24", ok_b24, w_b24, h_b24, piksel_b24[0], piksel_b24[1], piksel_b24[2], piksel_b24[3])
iki (ok_b32, w_b32, h_b32, piksel_b32) = raster.tr_raster_muat_bmp("uji32.bmp")
nulis("bmp32", ok_b32, w_b32, h_b32, piksel_b32[0], piksel_b32[1])
iki (ok_png, w_png, h_png, piksel_png) = raster.tr_raster_muat_gambar("uji.png")
nulis("png_ditolak", ok_png, dawa(piksel_png))
nulis("png_galat", raster.tr_raster_galat())
iki (ok_rusak, w_rusak, h_rusak, piksel_rusak) = raster.tr_raster_muat_ppm("rusak.ppm")
nulis("ppm_rusak", ok_rusak, dawa(piksel_rusak))

# Ekspor PPM lalu muat kembali: piksel harus sama.
nulis("ukuran4", raster.tr_raster_atur_ukuran(8, 4))
raster.tr_raster_resik(raster.tr_raster_warna_rgb(12, 34, 56))
raster.tr_raster_kothak(1, 1, 2, 2, raster.tr_raster_warna_rgb(200, 100, 50))
nulis("simpen_ppm", raster.tr_raster_simpen_ppm("bali.ppm"))
iki (ok_bali, w_bali, h_bali, piksel_bali) = raster.tr_raster_muat_ppm("bali.ppm")
nulis("ppm_bali", ok_bali, w_bali, h_bali, piksel_bali[0], piksel_bali[9])

# Koordinat negatif dipotong clip, bukan meluap atau panik.
nulis("ukuran5", raster.tr_raster_atur_ukuran(16, 16))
raster.tr_raster_resik(raster.tr_raster_warna_rgb(255, 255, 255))
raster.tr_raster_kothak(0 - 8, 0 - 8, 16, 16, raster.tr_raster_warna_rgb(255, 0, 0))
nulis("negatif_kothak", raster.tr_raster_piksel(0, 0), raster.tr_raster_piksel(8, 8))
nulis("negatif_gambar", raster.tr_raster_gambar(&sumber, 2, 2, 0 - 2, 0 - 2, 4, 4, 255), raster.tr_raster_piksel(1, 1))
iki (ok_bnd, w_bnd, h_bnd, piksel_bnd) = raster.tr_raster_muat_bmp("uji_ndhuwur.bmp")
nulis("bmp_ndhuwur", ok_bnd, w_bnd, h_bnd, piksel_bnd[0], piksel_bnd[3])

# Adegan golden tetap 320x200.
nulis("ukuran_golden", raster.tr_raster_atur_ukuran(320, 200))
raster.tr_raster_resik(raster.tr_raster_warna_rgb(24, 26, 32))
raster.tr_raster_gradien(0, 0, 320, 200, raster.tr_raster_warna_rgb(24, 26, 32), raster.tr_raster_warna_rgb(52, 64, 96), 1)
raster.tr_raster_ayangan(40, 30, 240, 120, 12, 4, 6, 10, raster.tr_raster_warna(0, 0, 0, 170))
raster.tr_raster_kothak_bunder(40, 30, 240, 120, 12, raster.tr_raster_warna_rgb(38, 42, 54))
raster.tr_raster_wates(40, 30, 240, 120, 1, 12, raster.tr_raster_warna_rgb(120, 140, 180))
raster.tr_raster_kothak_bunder(56, 48, 90, 28, 6, raster.tr_raster_warna_rgb(64, 140, 220))
raster.tr_raster_garis(56, 100, 264, 100, 2, raster.tr_raster_warna_rgb(200, 210, 230))
iki ikon: dhaptar<utuh> = [raster.tr_raster_warna_rgb(255, 180, 60), raster.tr_raster_warna_rgb(220, 90, 60), raster.tr_raster_warna_rgb(60, 160, 220), raster.tr_raster_warna_rgb(90, 220, 160)]
nulis("golden_gambar", raster.tr_raster_gambar(&ikon, 2, 2, 220, 110, 40, 28, 255))
nulis("golden_hash", raster.tr_raster_hash())
nulis("golden_simpen", raster.tr_raster_simpen_ppm("golden.ppm"))
nulis("golden_piksel", raster.tr_raster_piksel(0, 0), raster.tr_raster_piksel(100, 60), raster.tr_raster_piksel(319, 199))
'''

BENCH = r'''
nganggo raster
iki pigura = tulisan_dadi_utuh(argumen(0))
nulis(raster.tr_raster_atur_ukuran(960, 620))
iki sumber: dhaptar<utuh> = []
iki i = 0
nalika i < 128 * 128:
    tambah(sumber, raster.tr_raster_warna(i % 256, (i / 128) % 256, (i / 64) % 256, 255))
    i = i + 1
iki f = 0
nalika f < pigura:
    raster.tr_raster_kotor_resik()
    raster.tr_raster_resik(raster.tr_raster_warna_rgb(24, 26, 32))
    raster.tr_raster_gradien(0, 0, 960, 620, raster.tr_raster_warna_rgb(24, 26, 32), raster.tr_raster_warna_rgb(52, 64, 96), 1)
    raster.tr_raster_ayangan(60, 50, 840, 500, 16, 4, 8, 12, raster.tr_raster_warna(0, 0, 0, 170))
    raster.tr_raster_kothak_bunder(60, 50, 840, 500, 16, raster.tr_raster_warna_rgb(38, 42, 54))
    raster.tr_raster_wates(60, 50, 840, 500, 1, 16, raster.tr_raster_warna_rgb(120, 140, 180))
    iki k = 0
    nalika k < 20:
        raster.tr_raster_kothak_bunder(90 + (k % 5) * 160, 90 + (k / 5) * 90, 130, 56, 8, raster.tr_raster_warna_rgb(64, 140, 220))
        k = k + 1
    raster.tr_raster_garis(90, 520, 870, 520, 2, raster.tr_raster_warna_rgb(200, 210, 230))
    nulis(raster.tr_raster_gambar(&sumber, 128, 128, 700, 360, 160, 160, 255))
    f = f + 1
nulis("bench_hash", raster.tr_raster_hash())
'''


def gawe_berkas_uji(w):
    # PPM P6 2x2: merah, hijau / biru, putih.
    (w / "uji.ppm").write_bytes(
        b"P6\n# komentar\n2 2\n255\n" +
        bytes([255, 0, 0, 0, 255, 0, 0, 0, 255, 255, 255, 255]))
    # PPM P3 2x1 maxval 100: (100,0,0) dan (0,50,100).
    (w / "uji3.ppm").write_bytes(b"P3\n2 1\n100\n100 0 0  0 50 100\n")
    # PPM rusak: data kurang.
    (w / "rusak.ppm").write_bytes(b"P6\n4 4\n255\n" + bytes([1, 2, 3]))
    # Tanda PNG saja: harus ditolak jelas, bukan didekode.
    (w / "uji.png").write_bytes(b"\x89PNG\r\n\x1a\n" + bytes(32))

    def bmp(jembar, dhuwur, bpp, baris):
        # baris: daftar baris atas-ke-bawah berisi tuple BGRA/BGR.
        bita_piksel = bpp // 8
        dawa_baris = ((jembar * bita_piksel + 3) // 4) * 4
        data = b""
        for baris_siji in reversed(baris):  # BMP bawah-ke-atas
            isi = b"".join(bytes(p) for p in baris_siji)
            data += isi + bytes(dawa_baris - len(isi))
        sirah = b"BM" + struct.pack("<IHHI", 54 + len(data), 0, 0, 54)
        info = struct.pack("<IiiHHIIiiII", 40, jembar, dhuwur, 1, bpp,
                           0, len(data), 2835, 2835, 0, 0)
        return sirah + info + data

    # BMP 24 bita 2x2 BGR: atas merah,hijau; bawah biru,putih.
    (w / "uji24.bmp").write_bytes(bmp(2, 2, 24, [
        [(0, 0, 255), (0, 255, 0)],
        [(255, 0, 0), (255, 255, 255)],
    ]))
    # BMP 24 bita atas-ke-bawah (tinggi negatif) 2x2.
    data_nd = b""
    for baris_siji in [[(0, 0, 255), (0, 255, 0)], [(255, 0, 0), (255, 255, 255)]]:
        isi = b"".join(bytes(p) for p in baris_siji)
        data_nd += isi + bytes(8 - len(isi))
    (w / "uji_ndhuwur.bmp").write_bytes(
        b"BM" + struct.pack("<IHHI", 54 + len(data_nd), 0, 0, 54) +
        struct.pack("<IiiHHIIiiII", 40, 2, -2, 1, 24, 0,
                    len(data_nd), 2835, 2835, 0, 0) + data_nd)
    # BMP 32 bita 2x1 BGRA dengan alpha.
    (w / "uji32.bmp").write_bytes(bmp(2, 1, 32, [
        [(30, 20, 10, 40), (200, 150, 100, 128)],
    ]))


def lakokake(prentah, w):
    return subprocess.run(prentah, cwd=w, capture_output=True,
                          text=True, timeout=300)


def main():
    if not JOWO.is_file():
        print(f"binari Jowo ora ketemu: {JOWO}")
        return 1
    w = Path(tempfile.mkdtemp(prefix="raster-e2e-"))
    env_cache = dict(os.environ, JOWO_CACHE=str(w / "cache"))
    for kunci in ("JOWO_PUSTAKA", "JOWO_DALAN"):
        env_cache.pop(kunci, None)
    os.environ.update(env_cache)
    shutil.copy(OYOD / "pustaka/trapan/raster.jowo", w / "raster.jowo")
    gawe_berkas_uji(w)
    (w / "utama.jowo").write_text(PROGRAM)
    kompile = lakokake([str(JOWO), "utama.jowo", "-o", "utama"], w)
    priksa("kompile program uji", kompile.returncode == 0,
          kompile.stdout + kompile.stderr)
    if kompile.returncode != 0:
        print(kompile.stdout, kompile.stderr)
        return 1
    mlaku = lakokake([str(w / "utama")], w)
    priksa("program uji mlaku", mlaku.returncode == 0, mlaku.stderr)
    asil = {}
    for baris in mlaku.stdout.splitlines():
        # nulis multi-argumen nyithak tuple ("jeneng", nilai, ...).
        resik = baris.strip().strip("()").replace('"', "").replace(",", " ")
        bageyan = resik.split()
        if bageyan:
            asil[bageyan[0]] = bageyan[1:]
    print(mlaku.stdout)

    def padha(jeneng, kunci, dikarepake):
        priksa(jeneng, asil.get(kunci) == [str(x) for x in dikarepake],
               f"{kunci}={asil.get(kunci)} dikarepake={dikarepake}")

    putih = kemas(255, 255, 255)
    padha("kemasan BGRA", "kemas", [kemas(10, 20, 30, 40)])
    padha("bongkar kanal", "kanal", [10, 20, 30, 40])
    padha("kanal dijepit", "jepit", [kemas(255, 0, 128)])
    padha("ukuran sah", "ukuran", ["true"])
    padha("ukuran nol ditolak", "ukuran_nol", ["false"])
    padha("sisi kegedhen ditolak", "ukuran_gedhe", ["false"])
    padha("piksel kegedhen ditolak", "ukuran_piksel", ["false"])
    padha("keadaan utuh sesudah penolakan", "ukuran_tetep",
          [64, 48, kemas(10, 20, 30)])
    padha("galat kacathet", "galat_ana", ["true"])
    padha("resize cilik njaga piksel", "resize_cilik",
          ["true", kemas(255, 0, 0), 64 * 48])
    padha("resize bali nganggo alokasi lawas", "resize_bali",
          ["true", kemas(255, 0, 0), 64 * 48, 64 * 48])
    padha("piksel njaba -1", "piksel_njaba", [-1, -1])
    padha("campuran alpha 128", "campur", [kemas(127, 127, 127)])
    padha("alpha 0 ora ngowahi", "campur_nol", [kemas(127, 127, 127)])
    padha("clip dorong", "clip_dorong", ["true", 2])
    padha("clip njero kegambar", "clip_njero", [kemas(255, 0, 0)])
    padha("clip njaba ora kegambar", "clip_njaba", [putih, putih])
    padha("clip copot", "clip_copot", ["true", 1])
    padha("clip dhasar ora bisa dicopot", "clip_dhasar", ["false"])
    padha("clip paling jero 32", "clip_wates", [31, 32])
    padha("clip resik", "clip_resik", [1])
    padha("kotor loro kapisah", "kotor_loro", [2])
    padha("kotor sesenggolan gabung", "kotor_gabung", [2])
    kothak = [tuple(map(int, asil["kotor_kothak"][i:i + 4])) for i in (0, 4)]
    priksa("kotor kotak gabungan bener",
           sorted(kothak) == [(0, 0, 15, 10), (100, 100, 10, 10)], kothak)
    padha("kotor resik", "kotor_resik", [0])
    padha("bunder pojok latar", "bunder_pojok", [putih])
    padha("bunder tengah isi", "bunder_tengah", [kemas(0, 0, 0)])
    tepi = int(asil["bunder_tepi"][0])
    priksa("bunder tepi anti-alias", 0 < tepi < 255, tepi)
    padha("wates tepi warna", "wates_tepi", [kemas(0, 0, 255)])
    padha("wates tengah latar", "wates_tengah", [putih])
    padha("wates pojok latar", "wates_pojok", [putih])
    padha("garis tengah warna", "garis_tengah", [kemas(255, 0, 0)])
    padha("garis adoh latar", "garis_adoh", [putih])
    padha("gradien ujung lan tengah", "gradien",
          [kemas(0, 0, 0), kemas(127, 127, 127), putih])
    ayangan = int(asil["ayangan"][0])
    priksa("ayangan nggelapake latar", 0 <= ayangan < 255, ayangan)
    padha("ayangan adoh latar", "ayangan_adoh", [putih])
    padha("gambar blit kasil", "gambar", ["true"])
    padha("gambar pojok persis", "gambar_pojok",
          [kemas(255, 0, 0), putih])
    padha("gambar tengah bilinear", "gambar_tengah", [kemas(159, 63, 63)])
    padha("gambar sumber cendhak ditolak", "gambar_cendhak", ["false"])
    padha("gambar alpha nol", "gambar_alpha_nol", ["true", kemas(0, 0, 0)])
    padha("PPM P6", "ppm_p6",
          ["true", 2, 2, kemas(255, 0, 0), kemas(0, 255, 0),
           kemas(0, 0, 255), putih])
    padha("PPM P3 skala maxval", "ppm_p3",
          ["true", 2, 1, kemas(255, 0, 0), kemas(0, 127, 255)])
    padha("BMP 24", "bmp24",
          ["true", 2, 2, kemas(255, 0, 0), kemas(0, 255, 0),
           kemas(0, 0, 255), putih])
    padha("BMP 32 alpha", "bmp32",
          ["true", 2, 1, kemas(10, 20, 30, 40), kemas(100, 150, 200, 128)])
    padha("PNG ditolak", "png_ditolak", ["false", 0])
    priksa("galat PNG cetha", "PNG" in " ".join(asil.get("png_galat", [])),
           asil.get("png_galat"))
    padha("PPM rusak ditolak", "ppm_rusak", ["false", 0])
    padha("simpen PPM", "simpen_ppm", ["true"])
    padha("PPM bali padha", "ppm_bali",
          ["true", 8, 4, kemas(12, 34, 56), kemas(200, 100, 50)])
    padha("kothak negatif kepotong", "negatif_kothak",
          [kemas(255, 0, 0), putih])
    padha("gambar negatif kepotong", "negatif_gambar",
          ["true", putih])
    padha("BMP atas-ke-bawah", "bmp_ndhuwur",
          ["true", 2, 2, kemas(255, 0, 0), putih])
    padha("golden gambar", "golden_gambar", ["true"])
    padha("golden simpen", "golden_simpen", ["true"])

    # Golden: hash berkas PPM dan piksel contoh dari Python.
    golden = (w / "golden.ppm").read_bytes()
    sirah, _, data = golden.partition(b"255\n")
    priksa("golden sirah PPM", sirah == b"P6\n320 200\n", sirah)
    priksa("golden dawa data", len(data) == 320 * 200 * 3, len(data))
    sha = hashlib.sha256(golden).hexdigest()
    print("golden sha256:", sha)
    print("golden hash Jowo:", asil.get("golden_hash"))
    priksa("golden sha256 tetep",
           sha == "c790c490e2c53bf2d471e409ecb65f52e2fb18a1591b1d50e926be052a3be060", sha)

    def piksel_ppm(x, y):
        i = (y * 320 + x) * 3
        return tuple(data[i:i + 3])

    priksa("golden piksel pojok gradien", piksel_ppm(0, 0) == (24, 26, 32),
           piksel_ppm(0, 0))
    priksa("golden piksel panel", piksel_ppm(100, 60) == (64, 140, 220),
           piksel_ppm(100, 60))
    priksa("golden piksel ngisor gradien",
           piksel_ppm(319, 199) == (52, 64, 96), piksel_ppm(319, 199))

    # Benchmark frame 960x620.
    (w / "bench.jowo").write_text(BENCH)
    kompile_bench = lakokake([str(JOWO), "bench.jowo", "-o", "bench"], w)
    priksa("kompile bench", kompile_bench.returncode == 0,
           kompile_bench.stdout + kompile_bench.stderr)
    pigura = 30
    wiwit = time.perf_counter()
    mlaku_bench = lakokake([str(w / "bench"), str(pigura)], w)
    suwene = time.perf_counter() - wiwit
    priksa("bench mlaku", mlaku_bench.returncode == 0, mlaku_bench.stderr)
    saben_pigura = suwene * 1000.0 / pigura
    print(f"bench 960x620: {pigura} pigura {suwene:.3f} dhetik, "
          f"{saben_pigura:.2f} ms/pigura (kalebu wiwit proses)")
    print(mlaku_bench.stdout.strip().splitlines()[-1])
    priksa("bench ngisor 250 ms/pigura", saben_pigura < 250.0, saben_pigura)

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
