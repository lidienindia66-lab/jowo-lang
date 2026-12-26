#!/usr/bin/env python3
"""E2E optimasi para/sisa pambagi konstanta Jowo v0.19.2.

Bukti: diferensial lawan semantik ngethok menyang nol (tandha
sisa melu sing dipara) kanggo pambagi pangkat loro lan dudu,
positif/negatif, nilai tepi i64 lan acak; trap pambagi nol lan
i64::MIN / -1 lan % -1 tetep; pambagi variabel tetep dalan
aman; binari loop konstanta tanpa idiv x86_64; target aarch64
lan Windows dikompile; pesen Hansip &owah loro nganggo frasa
"lagi dienggo".

Lakokake: python3 uji/modulo_konstanta_e2e.py
Kompiler saka env JOWO utawa asil/jowo.
"""
import os
import random
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
MIN = -2**63
MAX = 2**63 - 1
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def trunc(a, b):
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def lit(x):
    return "(-9223372036854775807 - 1)" if x == MIN else str(x)


class Uji:
    def __init__(self, w):
        self.w = w
        self.env = dict(os.environ, JOWO_CACHE=str(w / "cache"))

    def kompile(self, sumber, jeneng="program", target=None):
        src = self.w / (jeneng + ".jowo")
        src.write_text(sumber)
        out = self.w / jeneng
        # Kompiler Jowo bootstrap nganggo subprentah kompile.
        arg = [str(JOWO), "kompile", str(src), "-o", str(out)]
        if target:
            arg += ["--target", target]
        r = subprocess.run(arg, capture_output=True, text=True,
                           cwd=self.w, env=self.env, timeout=120)
        if r.returncode != 0:
            triple = {"linux-x86_64": "x86_64-unknown-linux-gnu",
                      "linux-aarch64": "aarch64-unknown-linux-gnu",
                      "windows-x86_64": "x86_64-pc-windows-gnu"}.get(target)
            arg = [str(JOWO)]
            if triple:
                arg += ["--target", triple]
            arg += [str(src), "-o", str(out), "--backend=asli"]
            r = subprocess.run(arg, capture_output=True, text=True,
                               cwd=self.w, env=self.env, timeout=120)
        return r, out

    def mlaku(self, out):
        return subprocess.run([str(out)], capture_output=True, text=True,
                              cwd=self.w, env=self.env, timeout=60)


def utama():
    random.seed(20261221)
    with tempfile.TemporaryDirectory() as sauntara:
        w = Path(sauntara).resolve()
        u = Uji(w)
        divs = [2, 3, 5, 7, 10, 16, 97, 255, 256, 1000, 65535,
                1000000007, 2147483647, 2147483648, 4294967296,
                1000000000039, 2**62, 2**62 + 12345, MAX, MAX - 1,
                -2, -3, -10, -97, -2147483648, -1000000007,
                -(2**62), -(2**62 + 12345), -MAX, MIN]
        divs += [random.randint(2, MAX) for _ in range(15)]
        divs += [random.randint(MIN + 1, -2) for _ in range(15)]
        vals = [0, 1, -1, 2, -2, 3, -3, 10, -10, 97, -97, MAX, MIN,
                MAX - 1, MIN + 1, 2**62, -2**62,
                123456789012345, -123456789012345]
        vals += [random.randint(MIN, MAX) for _ in range(25)]
        pasangan = 0
        kabeh_bener = True
        rincian = ""
        for d in divs:
            sumber = ("iki nilai = [" + ", ".join(lit(x) for x in vals) +
                      "]\nkanggo x ing nilai:\n    nulis x / " + lit(d) +
                      ", x % " + lit(d) + "\n")
            r, out = u.kompile(sumber, "diferensial")
            if r.returncode != 0:
                kabeh_bener = False
                rincian = f"d={d} kompile: {r.stdout} {r.stderr}"
                break
            r = u.mlaku(out)
            baris = r.stdout.strip().splitlines()
            if r.returncode != 0 or len(baris) != len(vals):
                kabeh_bener = False
                rincian = f"d={d} rc={r.returncode} baris={len(baris)} {r.stderr}"
                break
            for x, line in zip(vals, baris):
                q, sisa = map(int, line.split())
                pasangan += 1
                if q != trunc(x, d) or sisa != x - trunc(x, d) * d:
                    kabeh_bener = False
                    rincian = f"x={x} d={d} asil={q},{sisa}"
                    break
            if not kabeh_bener:
                break
        priksa(f"diferensial para/sisa konstanta {pasangan} pasangan",
               kabeh_bener, rincian)

        for jeneng, sumber, kode, bageyan in [
            ("trap para nol", "iki x = 10\nnulis x / 0\n", 101,
             "dipara nol"),
            ("trap sisa nol", "iki x = 10\nnulis x % 0\n", 101,
             "dipara nol"),
            ("trap MIN / -1",
             "iki x = -9223372036854775807 - 1\nnulis x / -1\n", 101,
             "kebak"),
            ("trap MIN % -1",
             "iki x = -9223372036854775807 - 1\nnulis x % -1\n", 101,
             "kebak"),
        ]:
            r, out = u.kompile(sumber, "trap")
            r2 = u.mlaku(out) if r.returncode == 0 else r
            priksa(jeneng, r.returncode == 0 and r2.returncode == kode
                   and bageyan in r2.stderr,
                   f"kompile={r.returncode} rc={r2.returncode} {r2.stderr!r}")

        r, out = u.kompile(
            "fungsi f(x: utuh, d: utuh) -> utuh:\n"
            "    mbalekake x % d\n"
            "nulis f(-10, 3), f(10, -3), f(-10, -3)\n"
            "iki y = 7\nnulis y % -1, y / -1, y % 1, y / 1\n", "kontrol")
        r2 = u.mlaku(out) if r.returncode == 0 else r
        priksa("pambagi variabel lan -1/1",
               r.returncode == 0 and r2.stdout.splitlines() ==
               ["-1 1 -1", "0 -7 0 7"], f"{r2.stdout!r} {r2.stderr!r}")

        sumber_loop = ("iki x = 1\nkanggo i ing 1 nganti 1000:\n"
                       "    x = (x * 33 + i) % 2147483648\n"
                       "    x = (x * 33 + i) % 1000000007\n"
                       "nulis x\n")
        r, out = u.kompile(sumber_loop, "loop")
        isi = out.read_bytes() if out.exists() else b""
        priksa("loop konstanta x86_64 tanpa idiv",
               r.returncode == 0 and bytes.fromhex("48f7f9") not in isi,
               f"kompile={r.returncode} {r.stderr!r}")
        for target, tandha in [("linux-aarch64", "aarch64"),
                               ("windows-x86_64", "windows")]:
            r, out = u.kompile(sumber_loop, "loop-" + tandha, target)
            calon = [out, Path(str(out) + ".exe")]
            ana = next((p for p in calon if p.exists()), None)
            isi = ana.read_bytes() if ana else b""
            # sdiv x9,x9,x10 lan udiv x9,x9,x10 ora oleh ana.
            priksa(f"kompile loop konstanta {target}",
                   r.returncode == 0 and ana is not None
                   and bytes.fromhex("290dc09a") not in isi
                   and bytes.fromhex("2908c09a") not in isi,
                   f"kompile={r.returncode} {r.stdout!r} {r.stderr!r}")

        # Hansip: frasa kahanan "lagi dienggo" (koreksi pangguna).
        src = w / "owah-loro.jowo"
        src.write_text("iki skor = 10\niki m1 = &owah skor\n"
                       "iki m2 = &owah skor\nnulis *m1\n")
        r = subprocess.run([str(JOWO), "hansip", str(src)],
                           capture_output=True, text=True, cwd=w,
                           env=u.env, timeout=60)
        priksa("Hansip &owah loro: lagi dienggo",
               r.returncode != 0
               and r.stderr.startswith("Bosok! Kode mu bosok!")
               and "ora bisa nyilih &owah 'skor' amarga lagi dienggo"
               in r.stderr
               and "lagi dipinjam" not in r.stderr,
               f"rc={r.returncode} {r.stdout!r} {r.stderr!r}")

    print(f"\nModulo konstanta v0.19.2: {CACAH - len(GAGAL)}/{CACAH} lulus")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(utama())
