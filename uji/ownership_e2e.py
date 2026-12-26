#!/usr/bin/env python3
"""E2E NLL lan ownership Jowo (fase 1 v0.16.0).

Silihan rampung ing panganggone pungkasan (liveness), dudu ing
pungkasan blok: cabang yen/cocogake, puteran nganti titik tetap,
reborrow &/&owah, two-phase borrow tambah/lebokake/cara &owah,
perangan kapisah, pindhah(u.perangan) kanthi isi maneh, cekelan,
lan balen silihan fungsi. Maca perangan biasa tetep salinan kaya
lawas; mung pindhah(...) sing mindhah metu.

Kasus negatif nganggo $RUSTC palsu sing nulis tandha yen ditimbali:
galat silihan kudu mandheg ing jowo kanthi layang:baris:kolom .jowo,
ora tau tekan rustc. Lakokake: python3 uji/ownership_e2e.py
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


class Uji:
    def __init__(self, w):
        self.w = w
        self.tandha = w / "rustc-ditimbali"
        palsu = w / "rustc-palsu"
        palsu.write_text(f"#!/bin/sh\ntouch {self.tandha}\nexit 99\n")
        palsu.chmod(0o755)
        self.env_palsu = dict(os.environ, RUSTC=str(palsu))

    def mlaku(self, jeneng, sumber, dikarepake, modul=None):
        w = self.w / jeneng
        w.mkdir(exist_ok=True)
        for n, isi in (modul or {}).items():
            (w / n).write_text(isi)
        p = w / "utama.jowo"
        p.write_text(sumber)
        r = subprocess.run([str(JOWO), str(p), "-o", str(w / "bin")],
                           capture_output=True, text=True)
        if r.returncode != 0:
            priksa(jeneng, False, r.stdout + r.stderr)
            return
        r = subprocess.run([str(w / "bin")], capture_output=True, text=True)
        priksa(jeneng, r.returncode == 0 and r.stdout == dikarepake,
               f"dikarepake {dikarepake!r}, entuk {r.stdout + r.stderr!r}")

    def galat(self, jeneng, sumber, baris, bageyan):
        w = self.w / jeneng
        w.mkdir(exist_ok=True)
        p = w / "utama.jowo"
        p.write_text(sumber)
        self.tandha.unlink(missing_ok=True)
        r = subprocess.run([str(JOWO), str(p), "-o", str(w / "bin")],
                           capture_output=True, text=True, env=self.env_palsu)
        weton = r.stdout + r.stderr
        priksa(jeneng, r.returncode != 0 and not self.tandha.exists()
               and re.search(re.escape(str(p)) + rf":{baris}:\d+:", weton)
               and "\n  |" in weton and "^" in weton
               and bageyan in weton and "error[" not in weton, weton)


WANGUN = '''wangun Panganggo:
    jeneng: tulisan
    umur: utuh
    biji: utuh
'''


def main():
    with tempfile.TemporaryDirectory() as t:
        u = Uji(Path(t))

        # ---------- positif: dikompile tenan lan dilakokake ----------
        u.mlaku("nll-dhasar", '''\
iki skor = 10
iki m = &owah skor
*m = 20
nulis skor
iki jeneng = "Arin"
iki r = &jeneng
nulis *r
jeneng = "Dien"
nulis jeneng
iki a = 1
iki b = 2
iki p = &owah a
*p = 10
p = &owah b
*p = 20
nulis a, b
iki q = &owah a
iki n = q
*n = 99
nulis a
iki s1 = &jeneng
iki s2 = s1
nulis *s1, *s2
''', "20\nArin\nDien\n10 20\n99\nDien Dien\n")

        u.mlaku("nll-cabang", '''\
fungsi pilih(c: bolean) -> utuh:
    iki x = 10
    iki m = &owah x
    yen c:
        *m = 20
    liyane:
        x = 30
    mbalekake x
fungsi jupuk(c: bolean, s: tulisan) -> tulisan:
    yen c:
        mbalekake s
    mbalekake s + "!"
nulis pilih(bener), pilih(salah), jupuk(bener, "a"), jupuk(salah, "a")
iki x = 1
iki m = &owah x
iki k: mbokmenawa<utuh> = Ana(2)
cocogake k:
    Ana(n): *m = n
    OraAna: x = 9
nulis x
iki s = "a"
yen x > 0:
    iki t = s
    s = "c"
liyane:
    s = "d"
nulis s
''', "20 30 a a!\n2\nc\n")

        u.mlaku("nll-puteran", '''\
iki skor = 0
iki i = 0
nalika i < 3:
    iki m = &owah skor
    *m = *m + 10
    nulis skor
    i = i + 1
nulis skor
iki s = "a"
iki j = 0
nalika j < 2:
    iki t = s
    nulis t
    s = "b"
    j = j + 1
nulis s
iki d = [1, 2, 3]
iki r = &d
iki n = 0
nalika n < dawa(r):
    n = n + 1
tambah(d, 4)
nulis d, n
kanggo x ing 1 nganti 2:
    iki m = &owah skor
    *m = *m + x
    nulis skor
''', "10\n20\n30\n30\na\nb\nb\n[1, 2, 3, 4] 3\n31\n33\n")

        u.mlaku("perangan-kapisah", WANGUN + '''\
iki u = Panganggo { jeneng: "Arin", umur: 20, biji: 3 }
iki a = &owah u.umur
iki b = &owah u.biji
*a = 21
*b = 4
nulis u.umur, u.biji
iki r = &u.jeneng
u.umur = 22
nulis *r, u.umur
iki d = [1, 2]
iki m = &owah d[0]
*m = 9
nulis d
''', "21 4\nArin 22\n[9, 2]\n")

        u.mlaku("reborrow", WANGUN + '''\
fungsi owahi(m: &owah utuh):
    iki n = &owah *m
    *n = *n + 1
    *m = *m + 10
fungsi tambah_umur(u: &owah Panganggo):
    iki a = &owah u.umur
    iki j = &u.jeneng
    *a = *a + 1
    nulis *j, *a
iki x = 1
owahi(x)
nulis x
iki m = &owah x
iki s = &*m
nulis *s
*m = 99
owahi(m)
owahi(m)
nulis x
iki u = Panganggo { jeneng: "Arin", umur: 20, biji: 3 }
tambah_umur(u)
nulis u.umur
''', "12\n12\n121\nArin 21\n21\n")

        u.mlaku("two-phase", WANGUN + '''\
nglakoni Panganggo:
    fungsi nambah(&owah awake, n: utuh):
        awake.umur = awake.umur + n
iki d = [1, 2]
tambah(d, dawa(d))
tambah(d, d[0])
nulis d
iki m = {"a": 1}
lebokake(m, "n", dawa(m))
nulis m["n"], dawa(m)
iki u = Panganggo { jeneng: "Arin", umur: 20, biji: 3 }
u.nambah(u.umur)
nulis u.umur
''', "[1, 2, 2, 1]\n1 2\n40\n")

        u.mlaku("pindhah-perangan", '''\
wangun Alamat:
    kutha: tulisan
    nomer: utuh
wangun Panganggo:
    jeneng: tulisan
    umur: utuh
    alamat: Alamat
fungsi dawa_tulisan(s: tulisan) -> utuh:
    mbalekake dawa(s)
iki u = Panganggo { jeneng: "Arin", umur: 20, alamat: Alamat { kutha: "Solo", nomer: 3 } }
iki salinan = u.jeneng
nulis salinan, u.jeneng
iki s = pindhah(u.jeneng)
nulis s, u.umur, u.alamat.kutha
u.jeneng = "Dien"
nulis u.jeneng
nulis dawa_tulisan(pindhah(u.jeneng)), u.umur
u.jeneng = "Arin"
iki k = pindhah(u.alamat.kutha)
nulis k, u.alamat.nomer, u.jeneng
u.alamat.kutha = "Yogya"
iki n = pindhah(u.umur)
nulis n, u.umur, u.alamat.kutha
iki t = (1, "a")
iki a = pindhah(t.1)
nulis a, t.0
t.1 = "b"
nulis t.1
''', "Arin Arin\nArin 20 Solo\nDien\n4 20\nSolo 3 Arin\n20 20 Yogya\na 1\nb\n")

        u.mlaku("cekelan-lan-balen", '''\
iki x = 10
iki m = &owah x
*m = 20
iki f = fungsi () -> utuh: x + 1
x = 99
nulis f(), x
fungsi pilih(r: &tulisan) -> &tulisan:
    mbalekake r
iki s = "Arin"
iki r = pilih(&s)
nulis *r
s = "Dien"
nulis s
iki g = fungsi (p: &owah utuh) -> utuh:
    iki n = &owah *p
    *n = *n + 1
    mbalekake *p
nulis g(x), x
''', "21 99\nArin\nDien\n100 100\n")

        u.mlaku("isi-maneh-lan-shadow", '''\
iki s = "a"
iki t = s
s = "b"
nulis s, t
iki x = 1
iki m = 7
yen bener:
    iki m = &owah x
    *m = 2
    nulis x
nulis m, x
fungsi pindhah(n: utuh) -> utuh:
    mbalekake n * 2
nulis pindhah(21)
''', "b a\n2\n7 2\n42\n")

        u.mlaku("antar-modul", '''\
nganggo "alat.jowo" dadi alat
iki s = "Arin"
iki r = alat.pilih(&s)
nulis *r
s = "Dien"
nulis s, alat.tikel(21)
''', "Arin\nDien 42\n", {"alat.jowo": '''\
fungsi pilih(r: &tulisan) -> &tulisan:
    mbalekake r
fungsi tikel(n: utuh) -> utuh:
    iki x = n
    iki m = &owah x
    *m = *m * 2
    mbalekake x
'''})

        u.mlaku("pinggir", WANGUN + """\
fungsi owahi(m: &owah utuh) -> utuh:
    *m = *m + 1
    mbalekake *m
iki x = 1
nulis owahi(x) + owahi(x), x
iki d = [1, 2]
d[0] = d[1]
kanggo n ing d:
    tambah(d, n)
nulis d
iki u = Panganggo { jeneng: "a", umur: 1, biji: 2 }
iki i = 0
nalika i < 2:
    iki s = pindhah(u.jeneng)
    nulis s, u.umur
    u.jeneng = "b"
    i = i + 1
iki r = &x
iki f = fungsi () -> utuh: x + 1
nulis *r, f()
""", "5 3\n[2, 2, 2, 2]\na 1\nb 1\n3 4\n")

        # ---------- negatif: mandheg ing jowo, rustc ora ditimbali ----------
        galat = [
            ("loro-owah", 'iki x = 1\niki a = &owah x\niki b = &owah x\nnulis *a, *b\n',
             3, "ora bisa nyilih &owah 'x'"),
            ("owah-lan-biasa", 'iki x = 1\niki a = &owah x\niki b = &x\nnulis *a, *b\n',
             3, "lagi dienggo &owah"),
            ("ngenggo-sakwise-owah-urip", 'iki x = 1\niki a = &owah x\nnulis x\nnulis *a\n',
             3, "ora bisa ngenggo 'x'"),
            ("nulis-sakwise-biasa-urip", 'iki s = "a"\niki r = &s\ns = "b"\nnulis *r\n',
             3, "ora bisa ngowahi 's'"),
            ("mindhah-sakwise-biasa-urip", 'iki s = "a"\niki r = &s\niki t = s\nnulis *r\n',
             3, "ora bisa mindhah 's'"),
            ("cabang-urip-sakwise",
             'iki x = 1\niki m = &owah x\nyen bener:\n    x = 5\nnulis *m\n',
             4, "ora bisa ngowahi 'x'"),
            ("puteran-mindhah",
             'iki s = "a"\niki i = 0\nnalika i < 2:\n    iki t = s\n    i = i + 1\n',
             4, "sawise dipindah"),
            ("puteran-kahanan",
             'iki s = "a"\nnalika dawa(s) > 0:\n    iki t = s\n',
             2, "sawise dipindah"),
            ("puteran-silihan-urip",
             'iki x = 1\niki m = &owah x\niki i = 0\nnalika i < 2:\n    x = 5\n    *m = 6\n    i = i + 1\n',
             5, "ora bisa ngowahi 'x'"),
            ("perangan-padha", WANGUN +
             'iki u = Panganggo { jeneng: "a", umur: 1, biji: 2 }\n'
             'iki a = &owah u.umur\niki b = &owah u.umur\nnulis *a, *b\n',
             7, "ora bisa nyilih &owah 'u.umur'"),
            ("wutuh-sakwise-perangan", WANGUN +
             'iki u = Panganggo { jeneng: "a", umur: 1, biji: 2 }\n'
             'iki a = &owah u.umur\nnulis u.jeneng\nnulis u\nnulis *a\n',
             8, "ora bisa ngenggo 'u'"),
            ("reborrow-owah-saka-biasa",
             'iki x = 1\niki r = &x\niki m = &owah *r\nnulis *m\n',
             3, "liwat silihan biasa"),
            ("indhuk-sakwise-anak-urip",
             'iki x = 1\niki m = &owah x\niki n = &owah *m\n*m = 5\nnulis *n\n',
             4, "ora bisa ngowahi 'x'"),
            ("two-phase-ngowahi",
             'fungsi owahi(d: &owah dhaptar<utuh>) -> utuh:\n    mbalekake 1\n'
             'iki d = [1]\ntambah(d, owahi(d))\n',
             4, "two-phase"),
            ("tambah-sakwise-biasa-urip",
             'iki d = [1]\niki r = &d\ntambah(d, 2)\nnulis dawa(r)\n',
             3, "ora bisa nyilih &owah 'd'"),
            ("pindhah-banjur-maca", WANGUN +
             'iki u = Panganggo { jeneng: "a", umur: 1, biji: 2 }\n'
             'iki s = pindhah(u.jeneng)\nnulis u.jeneng\n',
             7, "dipindah metu"),
            ("pindhah-banjur-wutuh", WANGUN +
             'iki u = Panganggo { jeneng: "a", umur: 1, biji: 2 }\n'
             'iki s = pindhah(u.jeneng)\nnulis u\n',
             7, "dipindah metu"),
            ("pindhah-pindho", WANGUN +
             'iki u = Panganggo { jeneng: "a", umur: 1, biji: 2 }\n'
             'iki s = pindhah(u.jeneng)\niki t = pindhah(u.jeneng)\n',
             7, "dipindah metu"),
            ("pindhah-sakwise-disilih", WANGUN +
             'iki u = Panganggo { jeneng: "a", umur: 1, biji: 2 }\n'
             'iki r = &u.jeneng\niki s = pindhah(u.jeneng)\nnulis *r\n',
             7, "ora bisa mindhah 'u.jeneng'"),
            ("pindhah-saka-silihan",
             'wangun W:\n    jeneng: tulisan\n'
             'fungsi jupuk(u: &owah W) -> tulisan:\n    mbalekake pindhah(u.jeneng)\n',
             4, "metu saka silihan"),
            ("pindhah-indeks", 'iki d = ["a"]\niki s = pindhah(d[0])\n',
             2, "mung oleh perangan"),
            ("pindhah-variabel", 'iki s = "a"\niki t = pindhah(s)\n',
             2, "mung oleh perangan"),
            ("pindhah-indhuk",
             'wangun A:\n    kutha: tulisan\nwangun W:\n    alamat: A\n'
             'iki u = W { alamat: A { kutha: "Solo" } }\n'
             'iki a = pindhah(u.alamat)\nu.alamat.kutha = "Yogya"\n',
             7, "indhuke dipindah"),
            ("cekelan-owah-urip",
             'iki x = 1\niki m = &owah x\niki f = fungsi () -> utuh: x\nnulis *m, f()\n',
             3, "ora bisa ngenggo 'x'"),
            ("cekelan-dipindah",
             'iki s = "a"\niki t = s\niki f = fungsi () -> tulisan: s\nnulis f()\n',
             3, "sawise dipindah"),
            ("balen-lokal",
             'fungsi k(r: &tulisan) -> &tulisan:\n    iki lokal = "a"\n    mbalekake &lokal\n',
             3, "bakal nggantung"),
            ("balen-perangan-lokal", WANGUN +
             'fungsi k(r: &tulisan) -> &tulisan:\n'
             '    iki u = Panganggo { jeneng: "a", umur: 1, biji: 2 }\n'
             '    mbalekake &u.jeneng\n',
             7, "bakal nggantung"),
            ("balen-sauntara",
             'fungsi k(r: &tulisan) -> &tulisan:\n    mbalekake &"a"\n',
             2, "sauntara"),
            ("balen-silihan-diowahi",
             'fungsi pilih(r: &tulisan) -> &tulisan:\n    mbalekake r\n'
             'iki s = "a"\niki r = pilih(&s)\ns = "b"\nnulis *r\n',
             5, "ora bisa ngowahi 's'"),
            ("owah-dipindah",
             'iki x = 1\niki m = &owah x\niki n = m\nnulis *m, *n\n',
             4, "sawise dipindah"),
            ("isian-tabrakan",
             'fungsi f(a: &owah utuh, b: &utuh) -> utuh:\n    mbalekake *b\n'
             'iki x = 1\nnulis f(&owah x, &x)\n',
             4, "lagi dienggo &owah"),
            ("indeks-loro-owah",
             'iki d = [1, 2]\niki a = &owah d[0]\niki b = &owah d[1]\nnulis *a, *b\n',
             3, "ora bisa nyilih &owah"),
            ("indeks-tetepan-dhewe", 'iki d = [1, 2]\nd[d[0]] = 9\n',
             2, "simpenen indekse dhisik"),
            ("cara-owah-sakwise-biasa", WANGUN +
             'nglakoni Panganggo:\n'
             '    fungsi nambah(&owah awake):\n        awake.umur = awake.umur + 1\n'
             'iki u = Panganggo { jeneng: "a", umur: 1, biji: 2 }\n'
             'iki r = &u.jeneng\nu.nambah()\nnulis *r\n',
             10, "ora bisa nyilih &owah 'u'"),
            ("mindhah-sakcabang",
             'iki s = "a"\nyen bener:\n    iki t = s\nnulis s\n',
             4, "sawise dipindah"),
            ("mindhah-sakcabang-cocogake",
             'iki s = "a"\niki k: mbokmenawa<utuh> = Ana(1)\ncocogake k:\n'
             '    Ana(n):\n        iki t = s\n    OraAna: nulis 0\nnulis s\n',
             7, "sawise dipindah"),
            ("wangun-mindhah-dhaptar",
             'wangun W:\n    isi: dhaptar<utuh>\niki d = [1]\niki u = W { isi: d }\nnulis d\n',
             5, "sawise dipindah"),
            ("isian-owah-lan-maca",
             'fungsi f(a: &owah utuh, b: utuh) -> utuh:\n    mbalekake b\n'
             'iki x = 1\nnulis f(x, x)\n',
             4, "lagi dienggo &owah"),
            ("dudu-two-phase-fungsi",
             'fungsi f(d: &owah dhaptar<utuh>, n: utuh):\n    tambah(d, n)\n'
             'iki d = [1]\nf(d, dawa(d))\n',
             4, "lagi dienggo &owah"),
            ("indeks-sakwise-biasa-urip",
             'iki d = [1]\niki r = &d\nd[0] = 9\nnulis dawa(r)\n',
             3, "ora bisa ngowahi"),
            ("cekelan-isian-tabrakan",
             'iki f = fungsi (a: &owah utuh, b: utuh) -> utuh: b\n'
             'iki x = 1\nnulis f(x, x)\n',
             3, "lagi dienggo &owah"),
            ("cara-isian-tabrakan",
             'wangun W:\n    umur: utuh\nnglakoni W:\n'
             '    fungsi atur(awake, m: &owah utuh) -> utuh:\n        mbalekake awake.umur\n'
             'iki u = W { umur: 1 }\nnulis u.atur(u.umur)\n',
             7, "ora bisa nyilih &owah 'u.umur'"),
            ("cocogake-dipindah",
             'iki k: mbokmenawa<tulisan> = Ana("a")\ncocogake k:\n'
             '    Ana(s): nulis s\n    OraAna: nulis 0\nnulis k\n',
             5, "sawise dipindah"),
        ]
        for jeneng, sumber, baris, bageyan in galat:
            u.galat(jeneng, sumber, baris, bageyan)

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
