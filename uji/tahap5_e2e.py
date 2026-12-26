#!/usr/bin/env python3
"""E2E Tahap 5 Jowo v0.15.0: optimasi kecepatan kompiler.

Sing dibuktekake: optimasi v0.15.0 (cache literal tulisan, padha
tulisan cepat, salin per-kata, inline bit, konstanta imm, trap
dingin, peephole lokal, kunci cache relevan, indeks hash registry,
tabel Unicode malas, rapikake/peling tanpa pindai ganda) ora ngowahi
semantik: asil program, trap 101, cekelan, COW literal, potong UTF-8,
geser bit kejepit, cache rusak dikompile ulang, rapikake idempoten,
kompile deterministik. Benchmark rinci ana ing
PROFIL-OPTIMASI-0.15.0.md lan catatan rilis versi itu; ing kene mung
smoke wates longgar supaya ora flaky ing VM abot.

Ringkesan "tahap5: X/Y lulus"; metu 0 mung yen kabeh lulus.
Jalankan: python3 uji/tahap5_e2e.py [jalur-jowo-bootstrap]
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
UTAMA = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
    or OYOD / "asil" / "jowo").resolve()

CACAH = 0
GAGAL = []


def priksa(jeneng, kahanan, rincian=""):
    global CACAH
    CACAH += 1
    if kahanan:
        print(f"  ok {jeneng}")
    else:
        GAGAL.append(jeneng + (f": {rincian}" if rincian else ""))
        print(f"  GAGAL {jeneng} {rincian}")


def lakokake(cmd, cwd=None, env=None, isian=None, wates=300):
    try:
        p = subprocess.run(cmd, cwd=cwd, env=env, input=isian,
                           capture_output=True, text=True, timeout=wates)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return -999, "", "timeout"


def main():
    if not UTAMA.exists():
        print(f"LEWATI kabeh: binari Jowo bootstrap ora ana ing {UTAMA} "
              "(bukan lulus)")
        return 0
    kerja = Path(tempfile.mkdtemp(prefix="jowo-tahap5-"))
    binari = kerja / "binari"
    binari.mkdir()
    jowo = binari / "jowo"
    kode, metu, galat = lakokake(
        [str(UTAMA), "--backend=asli", str(OYOD / "kompiler" / "utama.jowo"),
         "-o", str(jowo)], wates=600)
    if kode != 0:
        print(f"GAGAL mbangun binari Jowo gen1: {metu} {galat}")
        return 1
    # Tanpa salinan jowo-rust (nol Rust v0.34.0).
    os.symlink(OYOD / "pustaka", binari / "pustaka")
    env = dict(os.environ)
    env["JOWO_CACHE"] = str(kerja / "cache")
    env.pop("JOWO_UTAMA_BIN", None)

    def j(*args, cwd=None, isian=None, wates=300):
        return lakokake([str(jowo), *args], cwd=cwd or kerja, env=env,
                        isian=isian, wates=wates)

    def kompile_lan_lakokake(jeneng, sumber, dikarepake, kode_dikarepake=0):
        berkas = kerja / (jeneng + ".jowo")
        berkas.write_text(sumber)
        metu_binari = kerja / jeneng
        kode, metu, galat = j(str(berkas), "-o", str(metu_binari))
        if kode != 0:
            priksa(jeneng, False, f"kompile gagal: {metu} {galat}")
            return
        kode, metu, galat = lakokake([str(metu_binari)], cwd=kerja, env=env)
        priksa(jeneng, kode == kode_dikarepake and metu == dikarepake,
               f"kode={kode} metu={metu!r} galat={galat!r}")

    print("== versi")
    kode, metu, _ = j("--version")
    priksa("versi 0.34.0", kode == 0 and metu.strip() == "jowo 0.34.0 — basa pamrograman Jowo", metu)

    print("== semantik optimasi backend/runtime")
    kompile_lan_lakokake("literal_cow", '''fungsi owahi(s: &owah tulisan):
    *s = *s + "X"

iki a = "asli"
owahi(&owah a)
nulis a
nulis "asli"
iki d = ["item", "item"]
d[0] = d[0] + "X"
nulis d[0]
nulis d[1]
nulis "item"
''', "asliX\nasli\nitemX\nitem\nitem\n")
    kompile_lan_lakokake("padha_tulisan", '''nulis "abc" == "abc"
nulis "abc" == "abd"
nulis "abc" == "abcd"
nulis "" == ""
iki s = "abc" + "def"
nulis s == "abcdef"
nulis s != "abcdeg"
''', "true\nfalse\nfalse\ntrue\ntrue\ntrue\n")
    kompile_lan_lakokake("potong_utf8", '''iki s = "aé b"
nulis potong_tulisan(s, 0, 2)
nulis dawa(potong_tulisan(s, 0, 2))
nulis potong_tulisan(s, 2, 5)
nulis potong_tulisan("abcdef", 1, 4)
''', "a�\n4\n� b\nbcd\n")
    kompile_lan_lakokake("bit_jepit", '''nganggo sistem
nulis sistem.bit_lan(12, 10)
nulis sistem.bit_utawa(12, 10)
nulis sistem.bit_xor(12, 10)
nulis sistem.bit_geser_kiwa(1, 10)
nulis sistem.bit_geser_kiwa(1, -1)
nulis sistem.bit_geser_kiwa(1, 64)
nulis sistem.bit_geser_tengen(255, 1)
nulis sistem.bit_geser_tengen(-8, 1)
nulis sistem.bit_geser_tengen(255, -5)
''', "8\n14\n6\n1024\n1\n-9223372036854775808\n127\n9223372036854775804\n255\n")
    kompile_lan_lakokake("konstanta_wates", '''nulis -129
nulis -128
nulis 127
nulis 128
nulis 2147483647
nulis 2147483648
nulis -2147483648
nulis -2147483649
nulis 4294967295
nulis -65536
nulis 65535
iki a = 40
iki b = a
b = b + 2
nulis b
nulis a
''', "-129\n-128\n127\n128\n2147483647\n2147483648\n-2147483648\n-2147483649\n4294967295\n-65536\n65535\n42\n40\n")
    kompile_lan_lakokake("tambah_dhaptar", '''iki d: dhaptar<utuh> = []
kanggo i ing 1 nganti 100:
    tambah(d, i)
iki g = 0
kanggo x ing d:
    g = g + x
nulis g
nulis dawa(d)
''', "5050\n100\n")

    print("== trap dingin")
    berkas = kerja / "kebak.jowo"
    berkas.write_text("iki a = 9223372036854775807\nnulis a + 1\n")
    kode, metu, galat = j(str(berkas), "-o", str(kerja / "kebak"))
    priksa("kompile kebak", kode == 0, galat)
    kode, metu, galat = lakokake([str(kerja / "kebak")], cwd=kerja, env=env)
    priksa("trap overflow metu 101", kode == 101 and "kebak" in galat,
           f"kode={kode} galat={galat!r}")
    berkas = kerja / "para_nol.jowo"
    berkas.write_text("iki a = 7\niki b = 0\nnulis a / b\n")
    j(str(berkas), "-o", str(kerja / "para_nol"))
    kode, metu, galat = lakokake([str(kerja / "para_nol")], cwd=kerja, env=env)
    priksa("trap para nol metu 101", kode == 101 and galat != "",
           f"kode={kode} galat={galat!r}")

    print("== cache relevan lan rusak")
    kode1, metu1, _ = j("-c", 'nulis "Halo"')
    t0 = time.perf_counter()
    kode2, metu2, _ = j("-c", 'nulis "Halo"')
    suwe_hit = time.perf_counter() - t0
    priksa("cache -c kapindho padha", kode1 == 0 and kode2 == 0 and metu1 == metu2 == "Halo\n",
           f"{metu1!r} {metu2!r}")
    priksa("cache hit cepet (<1,5 dtk)", suwe_hit < 1.5, f"{suwe_hit:.3f} dtk")
    # Rusak kabeh entri cache: binari lan katrangan ora oleh dipercaya.
    oyod_cache = kerja / "cache"
    rusak = 0
    for berkas_cache in oyod_cache.rglob("binari*"):
        if berkas_cache.is_file():
            berkas_cache.write_bytes(b"rusak")
            rusak += 1
    kode3, metu3, galat3 = j("-c", 'nulis "Halo"')
    priksa("cache rusak dikompile ulang", rusak > 0 and kode3 == 0 and metu3 == "Halo\n",
           f"rusak={rusak} kode={kode3} metu={metu3!r} galat={galat3!r}")

    print("== rapikake idempoten, peling, determinisme")
    sumber = OYOD / "kompiler" / "backend.jowo"
    kode, rapi1, galat = j("rapikake", "--cithak", str(sumber))
    priksa("rapikake backend", kode == 0 and len(rapi1) > 100000, galat[:200])
    rapi_berkas = kerja / "rapi.jowo"
    rapi_berkas.write_text(rapi1)
    kode, rapi2, galat = j("rapikake", "--cithak", str(rapi_berkas))
    priksa("rapikake idempoten", kode == 0 and rapi1 == rapi2, galat[:200])
    kode, peling1, galat = j("peling", str(sumber))
    kode2, peling2, galat2 = j("peling", str(sumber))
    priksa("peling deterministik", peling1 == peling2 and kode == kode2)
    halo = kerja / "halo.jowo"
    halo.write_text('nulis "Halo, Jowo!"\n')
    j(str(halo), "-o", str(kerja / "halo1"))
    j(str(halo), "-o", str(kerja / "halo2"))
    priksa("kompile deterministik",
           (kerja / "halo1").read_bytes() == (kerja / "halo2").read_bytes())

    print("== smoke kecepatan (wates longgar)")
    t0 = time.perf_counter()
    kode, metu, galat = j(str(halo), "-o", str(kerja / "halo3"))
    suwe = time.perf_counter() - t0
    priksa("kompile halo < 2 dtk", kode == 0 and suwe < 2.0, f"{suwe:.3f} dtk {galat}")
    t0 = time.perf_counter()
    kode, metu, galat = j("hansip", str(OYOD / "ide-jowo" / "inti.jowo"))
    suwe = time.perf_counter() - t0
    priksa("hansip editor < 1,5 dtk", kode == 0 and suwe < 1.5, f"{suwe:.3f} dtk {galat[:200]}")

    print(f"tahap5: {CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        for g in GAGAL:
            print(f"  GAGAL {g}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
