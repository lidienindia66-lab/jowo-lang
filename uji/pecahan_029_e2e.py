#!/usr/bin/env python3
"""E2E pecahan jalur cepat inti Jowo v0.29.0.

Sing dibuktekake:
- Format pecahan (mode biasa lan debug liwat dhaptar) lan urai
  tulisan dadi pecahan: korpus A (magnitudo moderat, acak
  deterministik pola bita + teks desimal + tengah persis antar
  pecahan tangga + tepi + wangun ora sah) dikompile binari
  lawas lan anyar. Anyar kudu cocog pangarep Python (digit
  paling cendhek/cedhak bener); beda lawas-anyar mung oleh ing
  papan lawas dhewe beda saka Python, amarga format/urai lawas
  kabukten salah digit pungkasan kanggo sawetara 17 digit
  (delengen uga komentar jsn_format_pecahan_bita ing
  pustaka/data/asli.jowo). Wangun ora sah kudu identik lawas.
- Korpus B magnitudo ekstrem (pola bita kebak, subnormal,
  paling gedhe, pangkat 10 -320..308) mung binari anyar
  dibanding pangarep Python (digit paling cendhek Ryu, render
  persis prilaku lawas: mode biasa tanpa notasi ilmiah,
  1.0 -> "1", -0.0 -> "-0"; debug ilmiah yen eksponen >= 16
  utawa <= -5, integer entuk ".0"), amarga format lawas ing
  magnitudo ekstrem atusan milidetik saben angka.
- Saben nilai roundtrip format -> urai bali persis (ing
  program uji dhewe, diitung GAGAL kudu 0).
- --bench: ukur us/op format/urai lawas lawan anyar (ora
  diasersi, mung dicithak).

Lakokake: python3 uji/pecahan_029_e2e.py [--bench]
Binari anyar: $JOWO_BIN utawa $JOWO utawa asil/jowo.
Binari lawas opsional: $JOWO_LAWAS eksplisit; tanpa itu
diferensial lawas dilewati berlabel (bukan membandingkan
binari dengan dirinya sendiri), korpus anyar tetap lawan
pangarep Python.
"""
import json
import math
import os
import random
import re
import struct
import subprocess
import sys
import tempfile
import time
from fractions import Fraction
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO_ANYAR = Path(os.environ.get(
    "JOWO_BIN", os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo"))
JOWO_LAWAS = (Path(os.environ["JOWO_LAWAS"])
              if os.environ.get("JOWO_LAWAS") else None)
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def lingkungan(jowo):
    env = dict(os.environ)
    if "JOWO_PUSTAKA" not in env and not (jowo.parent / "pustaka").is_dir():
        env["JOWO_PUSTAKA"] = str(OYOD / "pustaka")
    return env


def kompile(jowo, sumber, metu, w):
    r = subprocess.run(
        [str(jowo), str(sumber), "-o", str(metu), "--backend=asli"],
        capture_output=True, text=True, cwd=w, env=lingkungan(jowo),
        timeout=300)
    if r.returncode != 0:
        raise RuntimeError(f"kompile {jowo} rc={r.returncode}: {r.stderr[:2000]}")
    return metu


def program_korpus(inputs):
    out = [
        "fungsi proses(tekse: dhaptar<tulisan>) -> utuh:",
        "    iki gagal = 0",
        "    kanggo i ing 0 nganti dawa(tekse) - 1:",
        "        iki x = tulisan_dadi_pecahan(tekse[i])",
        "        iki t = dadi_tulisan(x)",
        '        nulis(t + "|" + dadi_tulisan([x]))',
        "        yen x == x:",
        "            iki y = tulisan_dadi_pecahan(t)",
        "            yen y != x utawa dadi_tulisan(y) != t:",
        "                gagal = gagal + 1",
        "    mbalekake gagal",
        "iki total_gagal = 0",
    ]
    for j in range(0, len(inputs), 500):
        chunk = inputs[j:j + 500]
        out.append("total_gagal = total_gagal + proses([" +
                   ", ".join(json.dumps(s) for s in chunk) + "])")
    out.append('nulis("GAGAL=" + dadi_tulisan(total_gagal))')
    out.append("iki langsung = [1.0, -0.0, 0.0, 5000000.5, 0.1, "
               "100000000000000000000.0, 0.0000001, 0.5, 0.25, "
               "123456789.123456789]")
    out.append("kanggo i ing 0 nganti dawa(langsung) - 1:")
    out.append('    nulis(dadi_tulisan(langsung[i]) + "|" + '
               "dadi_tulisan([langsung[i]]))")
    return "\n".join(out) + "\n"


def render(x, debug):
    """Render persis format_pecahan_bita lawas saka digit Ryu Python."""
    if math.isnan(x):
        return "NaN"
    if math.isinf(x):
        return "-inf" if x < 0 else "inf"
    tandha = "-" if math.copysign(1.0, x) < 0 else ""
    if x == 0:
        return tandha + ("0.0" if debug else "0")
    r = repr(abs(x))
    if "e" in r:
        mant, ex = r.split("e")
        ex = int(ex)
    else:
        mant, ex = r, 0
    if "." in mant:
        ip, fp = mant.split(".")
        digit = ip + fp
        k = ex - len(fp)
    else:
        digit, k = mant, ex
    c = int(digit)
    while c % 10 == 0:
        c //= 10
        k += 1
    digit = str(c)
    nd = len(digit)
    titik = nd + k
    if debug and (titik - 1 >= 16 or titik - 1 <= -5):
        asil = digit[0]
        if nd > 1:
            asil += "." + digit[1:]
        return tandha + asil + "e" + str(titik - 1)
    if titik <= 0:
        return tandha + "0." + "0" * (-titik) + digit
    if titik >= nd:
        asil = digit + "0" * (titik - nd)
        return tandha + asil + (".0" if debug else "")
    return tandha + digit[:titik] + "." + digit[titik:]


SAH = re.compile(
    r"^\s*[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?\s*$|"
    r"^\s*[+-]?(inf|infinity|nan)\s*$", re.IGNORECASE)


def pangarep(teks):
    if not SAH.match(teks):
        return None
    cilik = teks.strip().lower().lstrip("+-")
    if cilik == "nan":
        x = float("nan")
    else:
        x = float(teks)
    return render(x, False) + "|[" + render(x, True) + "]"


def tengah_persis(rng, wates):
    while True:
        x = struct.unpack("<d", struct.pack("<Q", rng.getrandbits(64)))[0]
        if math.isfinite(x) and x != 0 and abs(x) < wates:
            break
    y = math.nextafter(x, math.inf)
    mid = (Fraction(x) + Fraction(y)) / 2
    num, den = mid.numerator, mid.denominator
    k = den.bit_length() - 1
    digs = str(abs(num) * 5 ** k)
    if k:
        digs = digs.rjust(k + 1, "0")
        s = digs[:-k] + "." + digs[-k:]
    else:
        s = digs
    return ("-" if num < 0 else "") + s


def gawe_korpus():
    rng = random.Random(20261223)
    a = []
    # Pola bita acak magnitudo moderat (eksponen biner -90..90).
    n = 0
    while n < 2000:
        bits = rng.getrandbits(64)
        kolom = (bits >> 52) & 0x7FF
        if 933 <= kolom <= 1113:
            a.append(repr(struct.unpack("<d", struct.pack("<Q", bits))[0]))
            n += 1
    for _ in range(2000):
        nd = rng.randint(1, 25)
        digits = "".join(rng.choice("0123456789") for _ in range(nd))
        if rng.random() < 0.5 and nd > 1:
            pos = rng.randint(1, nd - 1)
            digits = digits[:pos] + "." + digits[pos:]
        s = digits
        if rng.random() < 0.5:
            s += rng.choice("eE") + str(rng.randint(-25, 25))
        if rng.random() < 0.3:
            s = "-" + s
        a.append(s)
    for _ in range(100):
        a.append(tengah_persis(rng, 1e25))
    a += ["0", "-0", "+0", "1", "-1", "1.0", "5000000.5", "0.1",
          "0.30000000000000004", "1e20", "1e23", "9.999999999999999e22",
          "9007199254740992", "9007199254740993", "123456789.123456789",
          "0.0000001", "100000000000000000000", "3.141592653589793",
          "2.5", "0.5", "4503599627370496.5", "1e22", "1e27", "1e28",
          "1e-27", "1e-28", "123456789012345678901234567890",
          "0.123456789012345678901234567890"]
    a += ["", " ", "+", ".", "1e", "1e+", "abc", "1.2.3", "inf", "-inf",
          "+INF", "Infinity", "-infinity", "NaN", "nan", "-nan", "nanx",
          "infx", "1_000", "0x10", " 1.5 ", ".5", "5.", "+5", "000.5000",
          "0e999", "0e-999", "-0e999", "1e999", "-1e999", "1e-999",
          "-1e-999", "1 2", "--1", "1ee5", "e5", ".e5", "5.e3", ".5e2"]
    b = []
    n = 0
    while n < 3000:
        x = struct.unpack("<d", struct.pack("<Q", rng.getrandbits(64)))[0]
        if math.isfinite(x):
            b.append(repr(x))
            n += 1
    for _ in range(2000):
        nd = rng.randint(1, 19)
        digits = "".join(rng.choice("0123456789") for _ in range(nd))
        if rng.random() < 0.5 and nd > 1:
            pos = rng.randint(1, nd - 1)
            digits = digits[:pos] + "." + digits[pos:]
        s = digits + rng.choice("eE") + str(rng.randint(-320, 308))
        if rng.random() < 0.3:
            s = "-" + s
        b.append(s)
    for _ in range(100):
        b.append(tengah_persis(rng, 1e300))
    for e in range(-320, 309, 7):
        b += [f"1e{e}", f"9.999999999999999e{e}", f"5e{e}", f"-1e{e}"]
    b += ["2.2250738585072014e-308", "1.7976931348623157e308", "5e-324",
          "4.9406564584124654e-324", "2.4703282292062327e-324",
          "17976931348623157e292", "22250738585072014e-324",
          "1.7976931348623158e308", "1.7976931348623159e308", "2e308",
          "2.4e-324", "2.5e-324", "7.4e-324", "1e-323", "9.881312916824931e-324"]
    return a, b


BENCH = """
iki mode = argumen(0)
yen mode == "format":
    iki total = 0
    kanggo i ing 1 nganti 20000:
        total = total + dawa(dadi_tulisan(5000000.5 + dadi_pecahan(i % 97)))
    nulis(total)
yen mode == "urai":
    iki tekse = ["5000000.5", "1234567.89", "0.1", "99999.99", "3.14159265358979", "100000.25", "42.5", "7777777.7"]
    iki g = 0.0
    kanggo i ing 1 nganti 50000:
        g = g + tulisan_dadi_pecahan(tekse[i % 8])
        yen g > 1000000000000.0:
            g = g / 2.0
    nulis(g)
yen mode == "format17":
    iki total = 0
    kanggo i ing 1 nganti 20000:
        total = total + dawa(dadi_tulisan(123456789.123456789 + dadi_pecahan(i)))
    nulis(total)
yen mode == "urai17":
    iki tekse = ["123456789.12345679", "0.12345678901234567", "987654321.98765432", "3.141592653589793"]
    iki g = 0.0
    kanggo i ing 1 nganti 20000:
        g = g + tulisan_dadi_pecahan(tekse[i % 4])
        yen g > 1000000000000.0:
            g = g / 2.0
    nulis(g)
"""
CACAH_BENCH = {"format": 20000, "urai": 50000,
               "format17": 20000, "urai17": 20000}


def main():
    korpus_a, korpus_b = gawe_korpus()
    with tempfile.TemporaryDirectory() as td:
        w = Path(td)
        sumber_a = w / "korpus_a.jowo"
        sumber_a.write_text(program_korpus(korpus_a))
        bin_anyar = kompile(JOWO_ANYAR, sumber_a, w / "korpus_a_anyar", w)
        metu_anyar = subprocess.run([str(bin_anyar)], capture_output=True,
                                     text=True, timeout=600).stdout
        if JOWO_LAWAS is None:
            print("LEWATI diferensial pecahan lawas: JOWO_LAWAS tidak "
                  "disediakan eksplisit (bukan lulus)")
            baris_lawas = metu_anyar.splitlines()
        else:
            bin_lawas = kompile(JOWO_LAWAS, sumber_a,
                                w / "korpus_a_lawas", w)
            baris_lawas = subprocess.run(
                [str(bin_lawas)], capture_output=True,
                text=True, timeout=600).stdout.splitlines()
        beda_lawas = 0
        beda_ora_sah = 0
        beda_lawas_bener = 0
        for teks, x, y in zip(korpus_a, baris_lawas, metu_anyar.splitlines()):
            if x != y:
                beda_lawas += 1
                p = pangarep(teks)
                if p is None:
                    beda_ora_sah += 1
                elif x == p:
                    beda_lawas_bener += 1
                    if beda_lawas_bener <= 3:
                        print(f"  lawas bener anyar beda: {teks} "
                              f"lawas={x} anyar={y}")
        print(f"korpus A beda lawas-anyar: {beda_lawas} saka "
              f"{len(korpus_a)} (kabeh kudu papan lawas salah)")
        priksa("korpus A wangun ora sah identik lawas", beda_ora_sah == 0,
               f"beda={beda_ora_sah}")
        priksa("korpus A beda mung papan lawas salah",
               beda_lawas_bener == 0, f"beda={beda_lawas_bener}")
        priksa("korpus A roundtrip GAGAL=0",
               "\nGAGAL=0\n" in metu_anyar)
        baris_a = metu_anyar.splitlines()
        beda_python = 0
        for teks, baris in zip(korpus_a, baris_a):
            p = pangarep(teks)
            if p is not None and p != baris:
                beda_python += 1
                if beda_python <= 3:
                    print(f"  A beda Python: {teks} pangarep={p} metu={baris}")
        priksa("korpus A cocog pangarep Python", beda_python == 0,
               f"beda={beda_python}")

        sumber_b = w / "korpus_b.jowo"
        sumber_b.write_text(program_korpus(korpus_b))
        bin_b = kompile(JOWO_ANYAR, sumber_b, w / "korpus_b_anyar", w)
        metu_b = subprocess.run([str(bin_b)], capture_output=True,
                                 text=True, timeout=600).stdout
        priksa("korpus B roundtrip GAGAL=0", "\nGAGAL=0\n" in metu_b)
        baris_b = metu_b.splitlines()
        priksa("korpus B cacah baris", len(baris_b) == len(korpus_b) + 11,
               f"{len(baris_b)} lawan {len(korpus_b) + 11}")
        beda_b = 0
        for teks, baris in zip(korpus_b, baris_b):
            p = pangarep(teks)
            if p is not None and p != baris:
                beda_b += 1
                if beda_b <= 3:
                    print(f"  B beda Python: {teks} pangarep={p} metu={baris}")
        priksa("korpus B ekstrem cocog pangarep Python", beda_b == 0,
               f"beda={beda_b}")

        if "--bench" in sys.argv:
            sumber_bench = w / "bench.jowo"
            sumber_bench.write_text(BENCH)
            bin_bench_lawas = (kompile(JOWO_LAWAS, sumber_bench,
                                       w / "bench_lawas", w)
                               if JOWO_LAWAS is not None else None)
            bin_bench_anyar = kompile(JOWO_ANYAR, sumber_bench,
                                      w / "bench_anyar", w)
            for mode, cacah in CACAH_BENCH.items():
                asil = []
                for binari in (bin_bench_lawas or bin_bench_anyar,
                               bin_bench_anyar):
                    wiwit = time.perf_counter()
                    r = subprocess.run([str(binari), mode],
                                       capture_output=True, text=True,
                                       timeout=600)
                    wektu = time.perf_counter() - wiwit
                    asil.append((wektu / cacah * 1e6, r.stdout.strip()))
                print(f"BENCH {mode}: lawas {asil[0][0]:.2f} us/op, "
                      f"anyar {asil[1][0]:.2f} us/op, "
                      f"metu padha={asil[0][1] == asil[1][1]}")
    print(f"{CACAH - len(GAGAL)}/{CACAH} lulus")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
