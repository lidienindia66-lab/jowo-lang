#!/usr/bin/env python3
"""Suite mandheg/terusake kontekstual Jowo v0.18.4.

`mandheg` (break) dan `terusake` (continue) aktif sebagai
pernyataan tersendiri di dalam perulangan terdalam saja.
Di luar perulangan, di dalam fungsi tanpa perulangan, dan
di dalam closure keduanya ditolak Hansip dengan pesan Bosok
tanpa menghasilkan binari. Nama lama `mandheg`/`terusake`
sebagai variabel, fungsi, tetepan, dan nilai tetap jalan.
Label `tandha` belum aktif. Kasus inti dijalankan backend asli
dua kali (jalur bawaan dan --backend=asli) dengan keluaran yang
sama persis dengan yang diharapkan.
"""
import os, subprocess, sys, tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil/jowo")

# (nama, kode, keluaran diharapkan atau None bila harus ditolak,
#  ikut diuji dua jalur backend asli)
KASUS = [
    ("nalika+mandheg", """\
iki i = 0
nalika i < 10:
    i = i + 1
    yen i == 3:
        nulis "ketemu ing putaran", i
        mandheg
        nulis "ora tau metu"
    nulis "putaran", i
nulis "wis mandheg, i =", i
""", "putaran 1\nputaran 2\nketemu ing putaran 3\nwis mandheg, i = 3\n", True),
    ("kanggo-rentang+terusake+mandheg-indeks-naik", """\
kanggo x ing 1 nganti 10:
    yen x == 3:
        terusake
        nulis "ora tau metu"
    yen x == 6:
        mandheg
    nulis "x =", x
nulis "rampung"
""", "x = 1\nx = 2\nx = 4\nx = 5\nrampung\n", True),
    ("kanggo-koleksi+terusake+mandheg", """\
iki angka = [10, 20, 30, 40, 50]
kanggo x ing angka:
    yen x == 30:
        terusake
    yen x == 50:
        mandheg
    nulis "x =", x
nulis "rampung"
""", "x = 10\nx = 20\nx = 40\nrampung\n", True),
    ("bersarang-hanya-terdalam", """\
kanggo njaba ing 1 nganti 3:
    kanggo njero ing 1 nganti 5:
        yen njero == 2:
            terusake
        yen njero == 4:
            mandheg
        nulis "njaba", njaba, "njero", njero
    nulis "putaran njaba rampung:", njaba
nulis "rampung kabeh"
""", "njaba 1 njero 1\nnjaba 1 njero 3\nputaran njaba rampung: 1\n"
     "njaba 2 njero 1\nnjaba 2 njero 3\nputaran njaba rampung: 2\n"
     "njaba 3 njero 1\nnjaba 3 njero 3\nputaran njaba rampung: 3\n"
     "rampung kabeh\n", True),
    ("yen-liyane", """\
kanggo i ing 1 nganti 5:
    yen i == 2:
        terusake
    liyane:
        yen i == 4:
            mandheg
        liyane:
            nulis "i =", i
nulis "rampung"
""", "i = 1\ni = 3\nrampung\n", True),
    ("cocogake-di-dalam-perulangan", """\
kanggo i ing 1 nganti 5:
    cocogake i:
        2: terusake
        4: mandheg
        _: nulis "i =", i
nulis "rampung"
""", "i = 1\ni = 3\nrampung\n", True),
    ("kode-sesudah-mandheg-tidak-jalan", """\
nalika bener:
    nulis "siji"
    mandheg
    nulis "ora tau metu"
nulis "rampung"
""", "siji\nrampung\n", True),
    ("fungsi-berisi-perulangan+mandheg", """\
fungsi golek() -> utuh:
    iki asil = 0
    kanggo i ing 1 nganti 10:
        asil = i
        yen i == 4:
            mandheg
    mbalekake asil
nulis "ketemu:", golek()
""", "ketemu: 4\n", True),
    ("drop-terusake-mandheg", """\
wangun Berkas:
    jeneng: tulisan

nglakoni Pungkasan kanggo Berkas:
    fungsi pungkasan(&owah awake):
        nulis "tutup", awake.jeneng

kanggo i ing 1 nganti 3:
    iki a = Berkas { jeneng: "putaran" }
    yen i == 2:
        terusake
    yen i == 3:
        mandheg
    nulis "i =", i
nulis "rampung"
""", "i = 1\ntutup putaran\ntutup putaran\ntutup putaran\nrampung\n", False),
    ("pinjam-owah-di-dalam-perulangan", """\
iki total = 0
kanggo i ing 1 nganti 5:
    yen i == 3:
        terusake
    iki silihan = &owah total
    *silihan = *silihan + i
    yen i == 4:
        mandheg
nulis "total:", total
""", "total: 7\n", False),
    ("nama-lama-variabel-dan-nilai", """\
iki mandheg = 5
iki terusake = 7
iki salinan = mandheg
nulis "gunggung:", mandheg + terusake
nulis "salinan:", salinan
kanggo i ing 1 nganti 3:
    iki mandheg = i * 10
    nulis "nilai mandheg:", mandheg
""", "gunggung: 12\nsalinan: 5\nnilai mandheg: 10\n"
     "nilai mandheg: 20\nnilai mandheg: 30\n", True),
    ("nama-lama-fungsi", """\
fungsi mandheg() -> utuh:
    mbalekake 42

fungsi terusake(x: utuh) -> utuh:
    mbalekake x + 1

kanggo i ing 1 nganti 2:
    nulis "putaran", i, "asil:", mandheg(), terusake(i)
""", "putaran 1 asil: 42 2\nputaran 2 asil: 42 3\n", True),
    ("nama-lama-tetepan-di-dalam-nalika", """\
iki mandheg = salah
iki terusake = salah
iki i = 0
nalika ora mandheg:
    i = i + 1
    yen i == 2:
        terusake = bener
    yen i == 3:
        mandheg = bener
nulis "i =", i, "terusake:", terusake
""", "i = 3 terusake: true\n", True),
    ("ditolak-mandheg-di-luar-perulangan", "mandheg\n", None, False),
    ("ditolak-terusake-di-luar-perulangan", "terusake\n", None, False),
    ("ditolak-di-dalam-fungsi-tanpa-perulangan", """\
fungsi f() -> utuh:
    mandheg
    mbalekake 1

nulis f()
""", None, False),
    ("ditolak-closure-di-dalam-perulangan-mandheg", """\
kanggo i ing 1 nganti 3:
    iki f = fungsi (x: utuh) -> utuh:
        mandheg
        mbalekake x
    nulis f(i)
""", None, False),
    ("ditolak-closure-di-dalam-perulangan-terusake", """\
kanggo i ing 1 nganti 3:
    iki f = fungsi (x: utuh) -> utuh:
        terusake
        mbalekake x
    nulis f(i)
""", None, False),
]

GAGAL = []
CACAH = 0
LEWAT = []


def priksa(nama, ok, ket=""):
    global CACAH
    CACAH += 1
    print(("OK  " if ok else "GAGAL ") + nama + ("" if ok else "  " + ket))
    if not ok:
        GAGAL.append(nama)


def lakokake(cmd, env):
    try:
        return subprocess.run(cmd, capture_output=True, text=True,
                              env=env, timeout=60)
    except subprocess.TimeoutExpired:
        return None


def main():
    priksa("jowo ada", JOWO.is_file(), str(JOWO))
    if not JOWO.is_file():
        print(f"HASIL: {CACAH - len(GAGAL)}/{CACAH} lulus")
        return 1
    env = dict(os.environ)
    env["PATH"] = env.get("PATH", "")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for idx, (nama, kode, keluaran, inti) in enumerate(KASUS):
            berkas = td / f"kasus{idx}.jowo"
            berkas.write_text(kode)
            r = lakokake([str(JOWO), "hansip", str(berkas)], env)
            if keluaran is None:
                # Ditolak Hansip (Bosok), kompile gagal, tanpa binari.
                out = td / f"bin{idx}"
                c = lakokake([str(JOWO), "--backend=asli", str(berkas),
                              "-o", str(out)], env)
                ok = (r is not None and r.returncode != 0
                      and "Bosok" in (r.stdout + r.stderr)
                      and c is not None and c.returncode != 0
                      and not out.exists())
                ket = ""
                if not ok:
                    ket = ("hansip: " + (r.stdout + r.stderr if r else "timeout")
                           + " kompile: " + (c.stdout + c.stderr if c else "timeout")
                           + f" binari_ada={out.exists()}")
                priksa(nama, ok, ket)
                continue
            if r is None or r.returncode != 0:
                priksa(nama, False,
                       "hansip: " + (r.stdout + r.stderr if r else "timeout"))
                continue
            # Inti: jalur bawaan dan --backend=asli; selain itu
            # cukup --backend=asli sekali.
            backend = ["bawaan", "asli"] if inti else ["asli"]
            asil = {}
            ok = True
            ket = ""
            for b in backend:
                out = td / f"bin{idx}-{b}"
                flag = [] if b == "bawaan" else ["--backend=asli"]
                c = lakokake([str(JOWO), *flag, str(berkas),
                              "-o", str(out)], env)
                if c is None or c.returncode != 0:
                    ok = False
                    ket = f"kompile {b}: " + (c.stdout + c.stderr if c else "timeout")
                    break
                run = lakokake([str(out)], env)
                if run is None:
                    ok = False
                    ket = f"jalan {b}: timeout (perulangan macet?)"
                    break
                asil[b] = run.stdout
                if run.returncode != 0 or run.stdout != keluaran:
                    ok = False
                    ket = f"keluaran {b}: {run.stdout!r} != {keluaran!r} {run.stderr}"
                    break
            if ok and len(asil) == 2 and asil["asli"] != asil["bawaan"]:
                ok = False
                ket = f"backend asli {asil['asli']!r} != bawaan {asil['bawaan']!r}"
            priksa(nama + (" (bawaan+asli)" if len(backend) == 2 else " (asli)"),
                   ok, ket)
    print(f"HASIL: {CACAH - len(GAGAL)}/{CACAH} lulus; dilewati {len(LEWAT)}: {LEWAT}")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
