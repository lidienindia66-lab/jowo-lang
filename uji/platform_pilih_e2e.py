#!/usr/bin/env python3
"""E2E pemilihan platform trapan menurut target kompile (v0.35).

Yang dibuktikan nyata dengan kompiler hasil kompile source baru
(gen1, dibangun seed v0.34 dari kompiler/utama.jowo):

- Program yang mengimpor .../trapan/platform_linux.jowo dan
  memanggil tr_platform_galat/tr_platform_tampil: kompile Linux
  jalan dan memuat libc.so.6 tanpa user32; kompile
  --target x86_64-pc-windows-gnu menghasilkan PE yang memuat
  user32.dll/SetDIBitsToDevice tanpa libc.so.6 dan tanpa X11,
  karena pemuat modul memetakan impor platform_linux.jowo
  menjadi platform_windows.jowo menurut target.
- Sebaliknya program yang mengimpor platform_windows.jowo
  dikompile target Linux terpetakan ke platform_linux.jowo,
  jalan, dan memuat libc.so.6 tanpa user32/SetDIBitsToDevice.
- Hansip lolos untuk kedua program; jalur bangun proyek dengan
  target Windows di jowo.proyek dan jalur kompile jowo-ngarep
  --target windows-x86_64 memilih platform yang sama; jalan
  langsung (cache host) memilih platform host.
- Trapan raster saja (trapan.galat_raster) tidak menarik
  WebKit/WebView2: binari Linux tanpa libwebkit/simbol wk_,
  binari Windows tanpa WebView2Loader.dll di sampingnya.
  Trapan lama (alias bebas tp.kasedhiya, termasuk lewat modul
  pembungkus) tetap menariknya: libwebkit di Linux dan loader
  WebView2 disalin di Windows. Komentar/tulisan yang menyebut
  API lama dan fungsi lokal bernama mlaku tidak memicu.

Ini bukti VM Linux x86_64 (PE hanya diperiksa isinya, tidak
dijalankan), BUKAN bukti HP/proot/Winlator/PC Windows.

Jalankan: python3 uji/platform_pilih_e2e.py [jalur-jowo-gen1]
Tanpa argumen gen1 dibangun dari seed $JOWO_SEED, atau
~/workspace/jowo-release-work-0.34.0/binari/jowo, atau $JOWO_BIN.
Dengan argumen binari itu dipakai apa adanya sebagai gen1.
JOWO_PUSTAKA selalu diarahkan ke pustaka/ repo ini.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
SEED_BAWAAN = (Path.home() / "workspace" / "jowo-release-work-0.34.0"
               / "binari" / "jowo")
ENV = dict(os.environ)
ENV["JOWO_PUSTAKA"] = str(OYOD / "pustaka")
for kunci in ("JOWO_DALAN", "WOJO_DALAN", "WOJO_PUSTAKA"):
    ENV.pop(kunci, None)

GAGAL = []
LULUS = 0


def priksa(jeneng, kahanan, katrangan=""):
    global LULUS
    if kahanan:
        LULUS += 1
        print(f"lulus  {jeneng}")
    else:
        GAGAL.append(jeneng)
        print(f"GAGAL  {jeneng} {str(katrangan)[:600]}")


def lakokake(prentah, cwd=None, env=None, wates=300):
    return subprocess.run([str(p) for p in prentah], cwd=cwd,
                          env=dict(ENV, **(env or {})),
                          capture_output=True, text=True, timeout=wates)


def isi_binari(dalan):
    try:
        return Path(dalan).read_bytes()
    except OSError:
        return b""


SUMBER_PLATFORM = """nganggo "{dalan_platform}" dadi platform
iki piksel: dhaptar<utuh> = [4294901760]
yen platform.tr_platform_kabukak():
    nulis "TAMPIL", platform.tr_platform_tampil(&piksel, 1, 1, 0, 0, 1, 1)
nulis "GALAT=[" + platform.tr_platform_galat() + "]"
"""


def gawe_program_platform(wadhah, jeneng, berkas_platform):
    dalan = os.path.relpath(OYOD / "pustaka" / "trapan" / berkas_platform,
                            wadhah)
    sumber = wadhah / jeneng
    sumber.write_text(SUMBER_PLATFORM.replace("{dalan_platform}", dalan),
                      encoding="utf-8")
    return sumber


def main():
    with tempfile.TemporaryDirectory(prefix="jowo-platform-pilih-") as tmp:
        wadhah = Path(tmp)
        if len(sys.argv) > 1:
            gen1 = Path(sys.argv[1]).resolve()
            priksa("gen1 dari argumen ada", gen1.exists(), gen1)
        else:
            seed = Path(os.environ.get("JOWO_SEED")
                        or (SEED_BAWAAN if SEED_BAWAAN.exists()
                            else os.environ.get("JOWO_BIN")
                            or shutil.which("jowo") or "jowo"))
            gen1 = wadhah / "jowo-gen1"
            asil = lakokake([seed, OYOD / "kompiler" / "utama.jowo",
                             "-o", gen1], cwd=OYOD, wates=600)
            priksa("bootstrap gen1 dari seed", asil.returncode == 0
                   and gen1.exists(), asil.stdout + asil.stderr)
            if GAGAL:
                return 1
        asil = lakokake([gen1, "--version"], cwd=wadhah)
        priksa("gen1 --version jalan", asil.returncode == 0
               and "jowo" in asil.stdout, asil.stdout + asil.stderr)

        plat_linux = gawe_program_platform(wadhah, "plat_linux.jowo",
                                           "platform_linux.jowo")
        plat_windows = gawe_program_platform(wadhah, "plat_windows.jowo",
                                             "platform_windows.jowo")
        for sumber in (plat_linux, plat_windows):
            asil = lakokake([gen1, "hansip", sumber], cwd=wadhah)
            priksa(f"hansip {sumber.name} lolos",
                   asil.returncode == 0 and "Hansip: aman" in asil.stdout,
                   asil.stdout + asil.stderr)

        # Impor platform_linux, target Linux: jalan, libc, tanpa user32.
        metu = wadhah / "plat-linux"
        asil = lakokake([gen1, plat_linux, "-o", metu], cwd=wadhah)
        priksa("kompile platform_linux target Linux",
               asil.returncode == 0 and metu.exists(),
               asil.stdout + asil.stderr)
        jalan = lakokake([metu], cwd=wadhah)
        isi = isi_binari(metu)
        priksa("binari Linux jalan GALAT=[]",
               jalan.returncode == 0 and "GALAT=[]" in jalan.stdout,
               jalan.stdout + jalan.stderr)
        priksa("binari Linux memuat libc.so.6 tanpa user32",
               b"libc.so.6" in isi and b"user32" not in isi)

        # Impor platform_linux, target Windows: terpetakan ke
        # platform_windows, PE user32/SetDIBitsToDevice, tanpa
        # libc.so.6/X11 dan tanpa loader WebView2.
        metu_win = wadhah / "plat-win"
        asil = lakokake([gen1, plat_linux, "-o", metu_win,
                         "--target", "x86_64-pc-windows-gnu"], cwd=wadhah)
        exe = wadhah / "plat-win.exe"
        isi = isi_binari(exe)
        priksa("kompile platform_linux target Windows jadi PE",
               asil.returncode == 0 and isi[:2] == b"MZ",
               asil.stdout + asil.stderr)
        priksa("PE memuat user32.dll dan SetDIBitsToDevice",
               b"user32.dll" in isi and b"SetDIBitsToDevice" in isi)
        priksa("PE tanpa libc.so.6 dan tanpa X11",
               b"libc.so.6" not in isi and b"X11" not in isi)
        priksa("PE platform tanpa WebView2Loader.dll",
               not (wadhah / "WebView2Loader.dll").exists())

        # Impor platform_windows, target Linux: terpetakan balik.
        metu_remap = wadhah / "plat-remap-linux"
        asil = lakokake([gen1, plat_windows, "-o", metu_remap], cwd=wadhah)
        jalan = lakokake([metu_remap], cwd=wadhah)
        isi = isi_binari(metu_remap)
        priksa("kompile platform_windows target Linux terpetakan",
               asil.returncode == 0 and jalan.returncode == 0
               and "GALAT=[]" in jalan.stdout,
               asil.stdout + asil.stderr + jalan.stdout + jalan.stderr)
        priksa("binari remap Linux memuat libc.so.6 tanpa user32",
               b"libc.so.6" in isi and b"user32" not in isi
               and b"SetDIBitsToDevice" not in isi)

        # Jalur kompile jowo-ngarep --target windows-x86_64.
        metu_ngarep = wadhah / "plat-ngarep"
        asil = lakokake([gen1, "kompile", plat_linux, "-o", metu_ngarep,
                         "--target", "windows-x86_64"], cwd=wadhah)
        isi = isi_binari(wadhah / "plat-ngarep.exe")
        priksa("kompile ngarep target Windows memilih platform Windows",
               asil.returncode == 0 and isi[:2] == b"MZ"
               and b"user32.dll" in isi and b"libc.so.6" not in isi,
               asil.stdout + asil.stderr)

        # Jalur bangun proyek: target Windows di jowo.proyek.
        proyek = wadhah / "proyek"
        proyek.mkdir()
        gawe_program_platform(proyek, "utama.jowo", "platform_linux.jowo")
        (proyek / "jowo.proyek").write_text(
            "jeneng = platproyek\nversi = 0.1.0\nutama = utama.jowo\n"
            "target = x86_64-pc-windows-gnu\n", encoding="utf-8")
        asil = lakokake([gen1, "bangun"], cwd=proyek)
        isi = isi_binari(proyek / "asil" / "platproyek.exe")
        priksa("bangun proyek target Windows memilih platform Windows",
               asil.returncode == 0 and isi[:2] == b"MZ"
               and b"user32.dll" in isi and b"libc.so.6" not in isi,
               asil.stdout + asil.stderr)

        # Jalan langsung (cache host): impor platform_windows di
        # host Linux terpetakan ke platform Linux, dua kali
        # (kompile lalu cache) hasil sama.
        env_cache = {"JOWO_CACHE": str(wadhah / "cache")}
        for putaran in (1, 2):
            jalan = lakokake([gen1, plat_windows], cwd=wadhah,
                             env=env_cache)
            priksa(f"jalan langsung platform_windows putaran {putaran}",
                   jalan.returncode == 0 and "GALAT=[]" in jalan.stdout,
                   jalan.stdout + jalan.stderr)

        # Impor kedua berkas platform sekaligus menyatu menjadi
        # berkas target yang sama di kedua target.
        loro = wadhah / "plat_loro.jowo"
        dalan_linux = os.path.relpath(
            OYOD / "pustaka" / "trapan" / "platform_linux.jowo", wadhah)
        dalan_windows = os.path.relpath(
            OYOD / "pustaka" / "trapan" / "platform_windows.jowo", wadhah)
        loro.write_text(
            f'nganggo "{dalan_linux}" dadi platform_a\n'
            f'nganggo "{dalan_windows}" dadi platform_b\n'
            'nulis "LORO=[" + platform_a.tr_platform_galat() + "]["'
            ' + platform_b.tr_platform_galat() + "]"\n',
            encoding="utf-8")
        metu_loro = wadhah / "plat-loro-linux"
        asil = lakokake([gen1, loro, "-o", metu_loro], cwd=wadhah)
        jalan = lakokake([metu_loro], cwd=wadhah)
        priksa("impor kedua platform target Linux jalan",
               asil.returncode == 0 and jalan.returncode == 0
               and "LORO=[][]" in jalan.stdout,
               asil.stdout + asil.stderr + jalan.stdout + jalan.stderr)
        asil = lakokake([gen1, loro, "-o", wadhah / "plat-loro-win",
                         "--target", "x86_64-pc-windows-gnu"], cwd=wadhah)
        isi = isi_binari(wadhah / "plat-loro-win.exe")
        priksa("impor kedua platform target Windows jadi PE bersih",
               asil.returncode == 0 and isi[:2] == b"MZ"
               and b"libc.so.6" not in isi,
               asil.stdout + asil.stderr)

        # Trapan raster saja tidak menarik WebKit/WebView2.
        raster = wadhah / "raster.jowo"
        raster.write_text(
            "# tp.jendela() dan tp.mlaku() di komentar tidak memicu\n"
            "nganggo trapan dadi tp\n"
            "fungsi mlaku() -> bolean:\n"
            "    mbalekake bener\n"
            "nulis \"RASTER\", mlaku(), "
            "\"tp.jendela() tp.kasedhiya()\"\n"
            "nulis \"GALAT-RASTER=[\" + tp.galat_raster() + \"]\"\n",
            encoding="utf-8")
        metu_raster = wadhah / "raster-linux"
        asil = lakokake([gen1, raster, "-o", metu_raster], cwd=wadhah,
                        env={"JOWO_DEBUG_RUNTIME": "1"})
        jalan = lakokake([metu_raster], cwd=wadhah)
        isi = isi_binari(metu_raster)
        priksa("kompile trapan raster saja Linux dan jalan",
               asil.returncode == 0 and jalan.returncode == 0
               and "GALAT-RASTER=[]" in jalan.stdout,
               asil.stdout + asil.stderr + jalan.stdout + jalan.stderr)
        priksa("raster Linux tanpa libwebkit/simbol wk_",
               b"libwebkit" not in isi and b"wk_jendela" not in isi)
        wadhah_raster_win = wadhah / "raster-win-wadhah"
        wadhah_raster_win.mkdir()
        asil = lakokake([gen1, raster, "-o",
                         wadhah_raster_win / "raster-win",
                         "--target", "x86_64-pc-windows-gnu"], cwd=wadhah)
        isi = isi_binari(wadhah_raster_win / "raster-win.exe")
        priksa("kompile trapan raster saja Windows jadi PE",
               asil.returncode == 0 and isi[:2] == b"MZ",
               asil.stdout + asil.stderr)
        priksa("raster Windows tanpa WebView2Loader.dll",
               not (wadhah_raster_win / "WebView2Loader.dll").exists()
               and b"WebView2Loader" not in isi)

        # Trapan lama alias bebas tetap menarik WebKit di Linux.
        lawas = wadhah / "lawas.jowo"
        lawas.write_text("nganggo trapan dadi tp\n"
                         "nulis \"KASEDHIYA\", tp.kasedhiya()\n",
                         encoding="utf-8")
        metu_lawas = wadhah / "lawas-linux"
        asil = lakokake([gen1, lawas, "-o", metu_lawas], cwd=wadhah)
        isi = isi_binari(metu_lawas)
        priksa("trapan lama alias bebas menarik libwebkit Linux",
               asil.returncode == 0 and b"libwebkit" in isi,
               asil.stdout + asil.stderr)

        # Trapan lama lewat modul pembungkus tetap menariknya.
        (wadhah / "pembungkus.jowo").write_text(
            "nganggo trapan dadi t\n"
            "fungsi kasedhiya() -> bolean:\n"
            "    mbalekake t.kasedhiya()\n", encoding="utf-8")
        bungkus = wadhah / "bungkus.jowo"
        bungkus.write_text("nganggo \"pembungkus.jowo\" dadi bungkus\n"
                           "nulis \"KASEDHIYA\", bungkus.kasedhiya()\n",
                           encoding="utf-8")
        metu_bungkus = wadhah / "bungkus-linux"
        asil = lakokake([gen1, bungkus, "-o", metu_bungkus], cwd=wadhah)
        isi = isi_binari(metu_bungkus)
        priksa("trapan lama lewat pembungkus menarik libwebkit Linux",
               asil.returncode == 0 and b"libwebkit" in isi,
               asil.stdout + asil.stderr)

        # Ekspor ulang ater terusan: pembungkus tanpa panggilan
        # yang mengimpor trapan dadi _, pemanggil memakai API
        # lama lewat alias pembungkus, tetap menarik libwebkit.
        (wadhah / "ekspor.jowo").write_text(
            "nganggo trapan dadi _\n", encoding="utf-8")
        ekspor = wadhah / "ekspor_utama.jowo"
        ekspor.write_text(
            "nganggo \"ekspor.jowo\" dadi bungkus\n"
            "nulis \"KASEDHIYA\", bungkus.kasedhiya()\n",
            encoding="utf-8")
        metu_ekspor = wadhah / "ekspor-linux"
        asil = lakokake([gen1, ekspor, "-o", metu_ekspor], cwd=wadhah)
        isi = isi_binari(metu_ekspor)
        priksa("trapan lama lewat ekspor ulang menarik libwebkit Linux",
               asil.returncode == 0 and b"libwebkit" in isi,
               asil.stdout + asil.stderr)

        # Raster + webview2 di Windows tidak lagi konflik:
        # konflik hanya untuk runtime WebView trapan lama.
        raster_wv2 = wadhah / "raster_wv2.jowo"
        raster_wv2.write_text(
            "nganggo trapan dadi tp\n"
            "nganggo webview2 dadi wv2\n"
            "nulis \"RASTER-WV2\", wv2.kasedhiya(), "
            "\"[\" + tp.galat_raster() + \"]\"\n", encoding="utf-8")
        wadhah_raster_wv2 = wadhah / "raster-wv2-wadhah"
        wadhah_raster_wv2.mkdir()
        asil = lakokake([gen1, raster_wv2, "-o",
                         wadhah_raster_wv2 / "raster-wv2",
                         "--target", "x86_64-pc-windows-gnu"], cwd=wadhah)
        priksa("raster + webview2 Windows tanpa konflik trapan lama",
               asil.returncode == 0
               and (wadhah_raster_wv2 / "raster-wv2.exe").exists(),
               asil.stdout + asil.stderr)

        # Trapan lama Windows tetap menyalin loader WebView2.
        wadhah_lawas_win = wadhah / "lawas-win-wadhah"
        wadhah_lawas_win.mkdir()
        asil = lakokake([gen1, lawas, "-o", wadhah_lawas_win / "lawas-win",
                         "--target", "x86_64-pc-windows-gnu"], cwd=wadhah)
        priksa("trapan lama Windows menyalin WebView2Loader.dll",
               asil.returncode == 0
               and (wadhah_lawas_win / "WebView2Loader.dll").exists(),
               asil.stdout + asil.stderr)

    print(f"platform_pilih: {LULUS} lulus, {len(GAGAL)} gagal")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
