#!/usr/bin/env python3
"""Regresi optimasi pola mesin v0.16.0 (kompiler/mesin.jowo + cermin Rust).

Pola multi-op (idiom binop backend, src/binop/unary/call kanthi akhir,
compare+branch, identitas konstanta, dead temp, lompat jejer) kudu
njaga semantik persis: asil etungan, trap checked (weton 101), NaN/-0.0
pecahan, incref/decref, FFI variadic pecahan32 (promosi float->double
ing sisa variadic, parameter tetep pecahan32 ora dipromosikake),
determinisme, lan ukuran halo ora mbengkak saka v0.15.1 (86.432 bita
x86_64). aarch64 dilakokake nganggo qemu-aarch64 yen ana, Windows
nganggo wine yen ana; yen ora ana dicathet LEWATI, dudu lulus.

Lakokake: python3 uji/optimasi_mesin_e2e.py
Binari jowo: $JOWO_BIN/$JOWO utawa asil/jowo hasil bootstrap
backend asli, supaya sing diuji kompiler/mesin.jowo.
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")

gagal = []
lulus = 0
lewati = 0


def cathet(jeneng, ok, katrangan=""):
    global lulus
    if ok:
        lulus += 1
        print(f"lulus  {jeneng}")
    else:
        gagal.append(jeneng)
        print(f"GAGAL  {jeneng} {katrangan}")


def cathet_lewati(jeneng, alesan):
    global lewati
    lewati += 1
    print(f"LEWATI {jeneng}: {alesan}")


def lakokake(prentah, cwd, wektu=60):
    return subprocess.run(
        prentah, cwd=cwd, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, timeout=wektu,
    )


# (jeneng, sumber, stdout dikarepake)
KASUS = [
    # Idiom binop: tengen lokal (regresi CDiv/CRem lokal ora dimuat rcx),
    # tengen konstanta, identitas, lan temp sing isih dipakai maneh.
    ("binop-lokal", """
iki a = 100
iki b = 7
nulis a + b, a - b, a * b, a / b, a % b, -a / b, -a % b
iki c = 64
iki d = 1000000
nulis d / c, d % c
nulis a + 0, a - 0, a * 1, a / 1, a % 1, a * 0, a + -1, a * -1, a / -1
iki t = a + b
nulis t, t + t, a, b
""", "107 93 700 14 2 -14 -2\n15625 0\n100 100 100 100 0 0 99 -100 -100\n107 214 100 7\n"),
    ("compare-branch", """
fungsi tandha(x: utuh) -> utuh:
    yen x < 0:
        mbalekake -1
    yen x == 0:
        mbalekake 0
    yen x <= 10:
        mbalekake 1
    yen x > 100:
        mbalekake 3
    yen x >= 50:
        mbalekake 2
    mbalekake 9
nulis tandha(-5), tandha(0), tandha(10), tandha(60), tandha(101), tandha(30)
iki g = 0
iki i = 1
nalika i <= 100:
    g = g + i
    i = i + 1
nulis g
iki h = 0
iki j = 100
nalika j != 0:
    h = h + j
    j = j - 1
nulis h
""", "-1 0 1 2 3 9\n5050\n5050\n"),
    ("call-akhir", """
fungsi fib(n: utuh) -> utuh:
    yen n < 2:
        mbalekake n
    mbalekake fib(n - 1) + fib(n - 2)
fungsi dobel(x: utuh) -> utuh:
    mbalekake x * 2
iki a = dobel(21) + 1
iki b = 100 - dobel(10)
nulis a, b, fib(20), -dobel(5)
yen dobel(3) == 6:
    nulis "enem"
nulis dobel(dobel(dobel(2)))
""", "43 80 6765 -10\nenem\n16\n"),
    ("pecahan", """
iki x = 1.5
iki y = 2.25
nulis x + y, x * y, y / x, y - x, -x
iki nan = 0.0 / 0.0
nulis nan == nan, nan != nan, nan < 1.0, nan > 1.0
iki nol = -0.0
nulis nol == 0.0, nol
nulis 1.5 < 2.5, 2.5 <= 2.5, 3.5 > 2.5, 3.5 >= 3.5, 1.0 == 1.0
iki f: pecahan32 = dadi_pecahan32(1.5)
nulis f + f, f * f
""", "3.75 3.375 1.5 0.75 -1.5\nfalse true false false\ntrue -0\ntrue true true true true\n3.0 2.25\n"),
    ("teks-dhaptar", """
iki s = ""
iki i = 0
nalika i < 200:
    s = s + "ab"
    i = i + 1
nulis dawa(s)
iki d: dhaptar<utuh> = []
iki j = 0
nalika j < 1000:
    tambah(d, j)
    j = j + 1
iki g = 0
iki k = 0
nalika k < dawa(d):
    g = g + d[k]
    k = k + 1
nulis g, d[0], d[999]
fungsi dawa_loro(t: &tulisan) -> utuh:
    mbalekake dawa(t) * 2
iki t = "halo"
nulis dawa_loro(t), t
t = t + " donya"
nulis t
""", "400\n499500 0 999\n8 halo\nhalo donya\n"),
]

TRAP = [
    ("overflow-tambah", "nulis 9223372036854775807 + 1\n"),
    ("overflow-kurang", "iki x = -9223372036854775807 - 1\nnulis x - 1\n"),
    ("overflow-ping", "iki x = 4611686018427387904\nnulis x * 2\n"),
    ("para-nol-lokal", "iki x = 10\niki y = 0\nnulis x / y\n"),
    ("sisa-nol-lokal", "iki x = 10\niki y = 0\nnulis x % y\n"),
    ("min-para-neg-siji",
     "iki x = -9223372036854775807 - 1\niki y = -1\nnulis x / y\n"),
    ("min-sisa-neg-siji",
     "iki x = -9223372036854775807 - 1\niki y = -1\nnulis x % y\n"),
    ("neg-min", "iki x = -9223372036854775807 - 1\nnulis -x\n"),
]

FFI = [
    # Sisa variadic pecahan32 kudu dipromosikake dadi double (kelas 1);
    # yen dikirim minangka float, g_variant_get_double maca sampah.
    ("variadic-pecahan32", """
njero "libglib-2.0.so.0":
    fungsi g_variant_new_c(format: &tulisan, sisa: variadic) -> penunjuk simbol "g_variant_new"
    fungsi g_variant_get_double_c(v: penunjuk) -> pecahan simbol "g_variant_get_double"
    fungsi g_variant_unref_c(v: penunjuk) -> kosong simbol "g_variant_unref"
iki x: pecahan32 = dadi_pecahan32(1.5)
iki v = g_variant_new_c("d", x)
nulis g_variant_get_double_c(v)
g_variant_unref_c(v)
""", "1.5\n"),
    # Wolu double (wates sisa variadic): enem register xmm System V, loro spill stack;
    # pecahan32 ing posisi spill kudu tetep dipromosikake.
    ("variadic-spill-stack", """
njero "libglib-2.0.so.0":
    fungsi g_variant_new_c(format: &tulisan, sisa: variadic) -> penunjuk simbol "g_variant_new"
    fungsi g_variant_get_child_value_c(v: penunjuk, i: utuh) -> penunjuk simbol "g_variant_get_child_value"
    fungsi g_variant_get_double_c(v: penunjuk) -> pecahan simbol "g_variant_get_double"
    fungsi g_variant_unref_c(v: penunjuk) -> kosong simbol "g_variant_unref"
iki x: pecahan32 = dadi_pecahan32(9.5)
iki v = g_variant_new_c("(dddddddd)", 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, x)
iki pungkasan = g_variant_get_child_value_c(v, 7)
iki kapisan = g_variant_get_child_value_c(v, 0)
nulis g_variant_get_double_c(kapisan), g_variant_get_double_c(pungkasan)
g_variant_unref_c(pungkasan)
g_variant_unref_c(kapisan)
g_variant_unref_c(v)
""", "1 9.5\n"),
    # Parameter tetep pecahan32 (non-variadic) ora kena dipromosikake.
    ("tetep-pecahan32", """
njero "libm.so.6":
    fungsi sqrtf_c(x: pecahan32) -> pecahan32 simbol "sqrtf"
iki x: pecahan32 = dadi_pecahan32(2.25)
iki y: pecahan32 = sqrtf_c(x)
nulis y + y
""", "3.0\n"),
]


def kompile_lan_lakokake(wadhah, jeneng, sumber, target=None, pelari=None):
    layang = wadhah / f"{jeneng}.jowo"
    layang.write_text(sumber)
    weton = wadhah / jeneng
    prentah = [str(JOWO), str(layang), "-o", str(weton), "--backend=asli"]
    if target:
        prentah += ["--target", target]
    asil = lakokake(prentah, wadhah)
    if asil.returncode != 0:
        return None, asil
    if pelari:
        exe = weton.with_suffix(".exe")
        if exe.exists():
            weton = exe
        return lakokake(pelari + [str(weton)], wadhah), asil
    return lakokake([str(weton)], wadhah), asil


def main():
    if not JOWO.exists():
        print(f"GAGAL  binari jowo ora ana: {JOWO}")
        return 1
    with tempfile.TemporaryDirectory(prefix="optimasi-mesin-") as sementara:
        wadhah = Path(sementara)
        for jeneng, sumber, dikarepake in KASUS + FFI:
            mlaku, kompile = kompile_lan_lakokake(wadhah, jeneng, sumber)
            if mlaku is None:
                cathet(jeneng, False,
                       f"kompile gagal: {kompile.stderr.decode(errors='replace')[:300]}")
                continue
            cathet(jeneng,
                   mlaku.returncode == 0
                   and mlaku.stdout.decode(errors="replace") == dikarepake,
                   f"kode={mlaku.returncode} stdout={mlaku.stdout!r} "
                   f"stderr={mlaku.stderr!r}")
        for jeneng, sumber in TRAP:
            mlaku, kompile = kompile_lan_lakokake(wadhah, jeneng, sumber)
            if mlaku is None:
                cathet(f"trap-{jeneng}", False, "kompile gagal")
                continue
            cathet(f"trap-{jeneng}",
                   mlaku.returncode == 101
                   and b"galat: etungan utuh kebak utawa dipara nol" in mlaku.stderr,
                   f"kode={mlaku.returncode} stderr={mlaku.stderr!r}")

        # Determinisme + ukuran halo ora mbengkak saka v0.15.1.
        halo = OYOD / "uji" / "fixtures" / "contoh-lama" / "halo.jowo"
        ukuran = []
        for i in range(2):
            weton = wadhah / f"halo-{i}"
            asil = lakokake([str(JOWO), str(halo), "-o", str(weton),
                             "--backend=asli"], wadhah)
            if asil.returncode != 0:
                cathet("halo-kompile", False,
                       asil.stderr.decode(errors="replace")[:300])
                break
            ukuran.append(weton.read_bytes())
        if len(ukuran) == 2:
            cathet("deterministik", ukuran[0] == ukuran[1])
            cathet("halo-ukuran-ora-mbengkak", len(ukuran[0]) <= 86432,
                   f"ukuran={len(ukuran[0])} v0.15.1=86432")
            print(f"       halo x86_64: {len(ukuran[0])} bita "
                  f"(v0.15.1: 86432)")

        # Target liya: kompile mesthi, lakokake yen pelari ana.
        sumber_arm = KASUS[0][1]
        qemu = shutil.which("qemu-aarch64")
        if qemu:
            mlaku, kompile = kompile_lan_lakokake(
                wadhah, "arm-binop", sumber_arm,
                target="aarch64-unknown-linux-gnu", pelari=[qemu])
            cathet("aarch64-qemu",
                   mlaku is not None and mlaku.returncode == 0
                   and mlaku.stdout.decode(errors="replace") == KASUS[0][2],
                   f"kompile={kompile.returncode} "
                   f"stdout={None if mlaku is None else mlaku.stdout!r} "
                   f"stderr={None if mlaku is None else mlaku.stderr!r}")
        else:
            cathet_lewati("aarch64-qemu", "qemu-aarch64 ora ana")
        wine = shutil.which("wine")
        if wine:
            mlaku, kompile = kompile_lan_lakokake(
                wadhah, "win-binop", sumber_arm,
                target="x86_64-pc-windows-gnu", pelari=[wine])
            # Wine nulis pesen dhewe menyang stderr; stdout kudu persis.
            cathet("windows-wine",
                   mlaku is not None and mlaku.returncode == 0
                   and mlaku.stdout.decode(errors="replace") == KASUS[0][2],
                   f"kompile={kompile.returncode} "
                   f"stdout={None if mlaku is None else mlaku.stdout!r}")
        else:
            cathet_lewati("windows-wine", "wine ora ana")

    print(f"\n{lulus} lulus, {len(gagal)} gagal, {lewati} lewati")
    if gagal:
        print("gagal:", ", ".join(gagal))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
