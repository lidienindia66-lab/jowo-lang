#!/usr/bin/env python3
"""E2E generic lan trait Jawascript v0.16.0 (fase 2): wangun/pamilih
umum, cara lan watak umum, cara gawan, jinising gandheng, dinamis,
wates majemuk, isian jinising cetha, lan turunan.

Kasus negatif nganggo $RUSTC palsu sing nulis tandha yen ditimbali:
galat lumrah kudu mandheg ing jowo kanthi layang:baris:kolom .jowo,
ora tau tekan rustc. Lakokake: python3 uji/umum_watak_e2e.py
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

    def _tulis(self, jeneng, sumber, modul):
        w = self.w / jeneng
        w.mkdir(exist_ok=True)
        for n, isi in (modul or {}).items():
            (w / n).write_text(isi)
        p = w / "utama.jowo"
        p.write_text(sumber)
        return w, p

    def mlaku(self, jeneng, sumber, dikarepake, modul=None):
        w, p = self._tulis(jeneng, sumber, modul)
        r = subprocess.run([str(JOWO), str(p), "-o", str(w / "bin")],
                           capture_output=True, text=True)
        if r.returncode != 0:
            priksa(jeneng, False, r.stdout + r.stderr)
            return
        r = subprocess.run([str(w / "bin")], capture_output=True, text=True)
        priksa(jeneng, r.returncode == 0 and r.stdout == dikarepake,
               f"dikarepake {dikarepake!r}, entuk {r.stdout + r.stderr!r}")

    def galat(self, jeneng, sumber, bageyan, modul=None):
        w, p = self._tulis(jeneng, sumber, modul)
        self.tandha.unlink(missing_ok=True)
        r = subprocess.run([str(JOWO), str(p), "-o", str(w / "bin")],
                           capture_output=True, text=True, env=self.env_palsu)
        weton = r.stdout + r.stderr
        priksa(jeneng, r.returncode != 0 and not self.tandha.exists()
               and re.search(re.escape(str(p)) + r":\d+:\d+:", weton)
               and "\n  |" in weton and "^" in weton
               and bageyan in weton and "error[" not in weton, weton)


def main():
    with tempfile.TemporaryDirectory() as t:
        u = Uji(Path(t))

        u.mlaku("wadhah-umum", '''
wangun Wadhah<T> turunan BisaSalin, BisaPadha, BisaUrut, BisaKaton:
    isi: T
nglakoni<T> Wadhah<T>:
    fungsi jupuk(awake) -> T:
        mbalekake awake.isi
    fungsi ganti<U>(awake, x: U) -> Wadhah<U>:
        mbalekake Wadhah { isi: x }
    fungsi lebokake(&owah awake, x: T):
        awake.isi = x
fungsi kosongku<T>() -> dhaptar<T>:
    iki d: dhaptar<T> = []
    mbalekake d
iki w = Wadhah { isi: 2 }
iki v: Wadhah<utuh> = Wadhah { isi: 3 }
iki q = Wadhah<utuh> { isi: 2 }
nulis w.jupuk(), w == q, w != v, w < v, v > w, w.ganti("x").isi, w.ganti<utuh>(9).isi
w.lebokake(7)
w.isi = 8
iki sarang = Wadhah { isi: Wadhah { isi: [1, 2] } }
iki d: dhaptar<Wadhah<utuh>> = [Wadhah { isi: 1 }]
iki m: peta<tulisan, Wadhah<utuh>> = {"a": Wadhah { isi: 4 }}
iki g: (Wadhah<utuh>, utuh) = (Wadhah { isi: 5 }, 6)
iki e: dhaptar<tulisan> = kosongku()
nulis w.isi, sarang.isi.isi, d[0].isi, m["a"].isi, g.0.isi, dawa(kosongku<utuh>()), dawa(e)
iki c = salinan(w)
c.isi = 99
nulis c.isi, w.isi, dawa(rakit_tulisan("{}", w)) > 0, dawa(dadi_tulisan(w)) > 0
iki a = 1
iki b = 2
nulis a < b, b > a, a + b < 4
''', "2 true true true true x 9\n8 [1, 2] 1 4 5 0 0\n99 8 true true\ntrue true true\n")

        u.mlaku("asil-umum", '''
pamilih Pilihan<T, E> turunan BisaPadha:
    Kasilku(T)
    Kliruku(E)
    Kosong
pamilih Tikel<T> turunan BisaUrut:
    Siji(T)
    Loro(T, T)
fungsi bagi(a: utuh, b: utuh) -> Pilihan<utuh, tulisan>:
    yen b == 0:
        mbalekake Pilihan.Kliruku("nol")
    mbalekake Pilihan.Kasilku(a / b)
cocogake bagi(8, 2):
    Kasilku(x) yen x > 3: nulis "gedhe", x
    Kasilku(x): nulis "cilik", x
    Kliruku(e): nulis e
    Kosong: nulis "k"
cocogake bagi(1, 0):
    Kasilku(x): nulis x
    Kliruku(e): nulis e
    Kosong: nulis "k"
iki p: Pilihan<utuh, tulisan> = Pilihan.Kosong
iki r = Pilihan<utuh, tulisan>.Kasilku(7)
iki d: dhaptar<Pilihan<utuh, tulisan>> = [Pilihan.Kosong, Pilihan.Kasilku(1)]
nulis p == Pilihan<utuh, tulisan>.Kosong, dawa(d)
cocogake r:
    Kasilku(x): nulis x
    Kliruku(e): nulis e
    Kosong: nulis "k"
nulis Tikel.Siji(1) < Tikel.Loro(1, 2), Tikel.Siji(1) == Tikel.Siji(1)
iki sarang: Pilihan<Pilihan<utuh, tulisan>, utuh> = Pilihan.Kasilku(Pilihan.Kasilku(3))
fungsi tuduh_njero(p: Pilihan<utuh, tulisan>):
    cocogake p:
        Kasilku(x): nulis x
        Kliruku(e): nulis e
        Kosong: nulis "k"
cocogake sarang:
    Kasilku(njero): tuduh_njero(njero)
    Kliruku(e): nulis e
    Kosong: nulis "k"
''', "gedhe 4\nnol\ntrue 2\n7\ntrue true\n3\n")

        u.mlaku("watak-gandheng-gawan", '''
watak Sumber:
    jinising Asil: BisaKaton lan BisaUrut
    fungsi jupuk(awake) -> Awake.Asil
    fungsi katrangan(awake) -> tulisan:
        mbalekake rakit_tulisan("sumber {}", awake.jupuk())
wangun Etungan:
    n: utuh
nglakoni Sumber kanggo Etungan:
    jinising Asil = utuh
    fungsi jupuk(awake) -> utuh:
        mbalekake awake.n
wangun Pesen:
    s: tulisan
nglakoni Sumber kanggo Pesen:
    jinising Asil = tulisan
    fungsi jupuk(awake) -> tulisan:
        mbalekake awake.s
    fungsi katrangan(awake) -> tulisan:
        mbalekake "dhewe"
fungsi asile<T: Sumber>(x: T) -> T.Asil:
    mbalekake x.jupuk()
fungsi asil_utuh<T: Sumber<Asil=utuh>>(x: T) -> utuh:
    mbalekake x.jupuk() + 1
fungsi tuduh<T: Sumber lan BisaKaton lan BisaSalin lan BisaPadha>(x: T, y: T) -> bolean:
    mbalekake x == y
wangun Bisa:
    n: utuh
iki e = Etungan { n: 5 }
iki n: Etungan.Asil = 8
nulis e.katrangan(), Pesen { s: "hai" }.katrangan(), asile(salinan(e)), asil_utuh(salinan(e)), n
iki d: dhaptar<dinamis<Sumber<Asil=utuh>>> = [dinamis<Sumber<Asil=utuh>>(Etungan { n: 6 })]
nulis d[0].jupuk(), d[0].katrangan()
''', "sumber 5 dhewe 5 6 8\n6 sumber 6\n")

        u.mlaku("watak-umum-wates", '''
wangun Wadhah<T: BisaUrut> turunan BisaUrut:
    isi: T
watak Ringkes:
    fungsi ringkesan(awake) -> tulisan
nglakoni<T: BisaUrut lan BisaKaton> Ringkes kanggo Wadhah<T>:
    fungsi ringkesan(awake) -> tulisan:
        mbalekake rakit_tulisan("w{}", awake.isi)
watak Owahi<T>:
    fungsi owahi(awake, x: T) -> T
wangun Tikel:
    n: utuh
nglakoni Owahi<utuh> kanggo Tikel:
    fungsi owahi(awake, x: utuh) -> utuh:
        mbalekake x * awake.n
fungsi lakokake<T, U: Owahi<T>>(u: U, x: T) -> T:
    mbalekake u.owahi(x)
fungsi urut_ringkes<T: Ringkes lan BisaUrut lan BisaKaton>(a: T, b: T) -> tulisan:
    yen a < b:
        mbalekake a.ringkesan()
    mbalekake b.ringkesan()
watak Tandha
wangun A:
    n: utuh
nglakoni Tandha kanggo A
fungsi butuh<T: Tandha>(x: T) -> utuh:
    mbalekake 1
iki w = Wadhah { isi: 2 }
nulis w.ringkesan(), urut_ringkes(salinan(w), Wadhah { isi: 3 }), lakokake(Tikel { n: 3 }, 4), butuh(A { n: 1 })
iki o: dinamis<Owahi<utuh>> = dinamis<Owahi<utuh>>(Tikel { n: 2 })
nulis o.owahi(10)
''', "w2 w2 12 1\n20\n")

        u.mlaku("dhaptar-dinamis", '''
watak Etung:
    fungsi cacah(awake) -> utuh
    fungsi nambah(&owah awake)
    fungsi katrangan(awake) -> tulisan:
        mbalekake rakit_tulisan("cacah {}", awake.cacah())
wangun E:
    n: utuh
nglakoni Etung kanggo E:
    fungsi cacah(awake) -> utuh:
        mbalekake awake.n
    fungsi nambah(&owah awake):
        awake.n = awake.n + 1
wangun F:
    n: utuh
nglakoni Etung kanggo F:
    fungsi cacah(awake) -> utuh:
        mbalekake awake.n * 10
    fungsi nambah(&owah awake):
        awake.n = awake.n + 1
iki d: dhaptar<dinamis<Etung>> = [dinamis<Etung>(E { n: 1 }), dinamis<Etung>(F { n: 2 })]
d[0].nambah()
d[1].nambah()
nulis d[0].cacah(), d[1].cacah(), d[0].katrangan()
iki o: dinamis<Etung> = dinamis<Etung>(E { n: 1 })
iki q = salinan(o)
q.nambah()
nulis o.cacah(), q.cacah()
''', "2 30 cacah 2\n2 2\n")

        alat = '''
wangun Wadhah<T> turunan BisaPadha, BisaUrut:
    isi: T
nglakoni<T> Wadhah<T>:
    fungsi jupuk(awake) -> T:
        mbalekake awake.isi
pamilih Pilihan<T, E>:
    Kasilku(T)
    Kliruku(E)
    Kosong
watak Owahi<T>:
    fungsi owahi(awake, x: T) -> T
watak Sumber:
    jinising Asil
    fungsi jupuk(awake) -> Awake.Asil
    fungsi katrangan(awake) -> tulisan:
        mbalekake "gawan"
fungsi kosongku<T>() -> dhaptar<T>:
    iki d: dhaptar<T> = []
    mbalekake d
'''
        u.mlaku("antar-modul", '''
nganggo "alat.jowo" dadi alat
wangun Tikel:
    n: utuh
nglakoni alat.Owahi<utuh> kanggo Tikel:
    fungsi owahi(awake, x: utuh) -> utuh:
        mbalekake x * awake.n
nglakoni alat.Sumber kanggo Tikel:
    jinising Asil = utuh
    fungsi jupuk(awake) -> utuh:
        mbalekake awake.n
iki w = alat.Wadhah { isi: alat.Wadhah { isi: [1, 2] } }
iki v = alat.Wadhah<utuh> { isi: 3 }
iki p: alat.Pilihan<utuh, tulisan> = alat.Pilihan.Kosong
nulis w.jupuk().isi, v.isi, dawa(alat.kosongku<tulisan>()), Tikel { n: 3 }.owahi(4), Tikel { n: 3 }.katrangan()
cocogake alat.Pilihan<utuh, tulisan>.Kliruku("e"):
    Kasilku(x): nulis x
    Kliruku(e): nulis e
    Kosong: nulis "k"
iki n: Tikel.Asil = 8
nulis n
''', "[1, 2] 3 0 12 gawan\ne\n8\n", {"alat.jowo": alat})

        u.mlaku("ownership-umum", '''
wangun Wadhah<T>:
    isi: T
nglakoni<T> Wadhah<T>:
    fungsi nambah(&owah awake, x: T):
        awake.isi = x
iki u: Wadhah<tulisan> = Wadhah { isi: "hai" }
iki s = pindhah(u.isi)
u.isi = "maneh"
nulis s, u.isi
iki w: Wadhah<utuh> = Wadhah { isi: 1 }
iki r = &w.isi
nulis *r
w.nambah(2)
nulis w.isi
pamilih Pilihan<T>:
    Kasilku(T)
    Kosong
iki p: Pilihan<tulisan> = Pilihan.Kasilku("x")
cocogake p:
    Kasilku(x): nulis x
    Kosong: nulis "k"
''', "hai maneh\n1\n2\nx\n")

        u.mlaku("pinggir-umum", '''
wangun Wadhah<T>:
    isi: T
watak Owahi<T>:
    fungsi owahi(awake, x: T) -> T
    fungsi kaping(awake, x: T) -> T:
        mbalekake awake.owahi(awake.owahi(x))
wangun Tikel:
    n: utuh
nglakoni Owahi<utuh> kanggo Tikel:
    fungsi owahi(awake, x: utuh) -> utuh:
        mbalekake x * awake.n
watak Sumber:
    jinising Asil
    fungsi jupuk(awake) -> Awake.Asil
nglakoni<T> Sumber kanggo Wadhah<T>:
    jinising Asil = T
    fungsi jupuk(awake) -> T:
        mbalekake awake.isi
fungsi dadi_dinamis<T: Owahi<utuh>>(x: T) -> dinamis<Owahi<utuh>>:
    mbalekake dinamis<Owahi<utuh>>(x)
iki n: Wadhah<utuh>.Asil = 8
nulis Tikel { n: 2 }.kaping(3), n, Wadhah { isi: "a" }.jupuk()
nulis dadi_dinamis(Tikel { n: 3 }).owahi(4)
iki f = fungsi (w: Wadhah<utuh>) -> utuh: w.isi + 1
nulis f(Wadhah { isi: 1 })
iki a = 1
iki b = 2
iki c = 3
nulis a < b, b < c
wangun E:
    n: utuh
nglakoni<T> Owahi<T> kanggo E:
    fungsi owahi(awake, x: T) -> T:
        mbalekake x
nulis E { n: 1 }.owahi(5), E { n: 1 }.owahi<utuh>(6), E { n: 1 }.owahi("s")
''', "12 8 a\n12\n2\ntrue true\n5 6 s\n")

        # Contoh nyata sing dikirim kudu mlaku apa anane.
        r = subprocess.run([str(JOWO), str(OYOD / "uji/fixtures/contoh-lama/umum_watak/utama.jowo"),
                            "-o", str(Path(t) / "contoh")],
                           capture_output=True, text=True)
        weton = ""
        if r.returncode == 0:
            weton = subprocess.run([str(Path(t) / "contoh")],
                                   capture_output=True, text=True).stdout
        priksa("contoh-umum-watak",
               weton == "2 true true hai 9\nkasil 4\ntrue\nsumber 5 5\ncacah 2\nhai!\nArin\ntutup umum\nrampung pungkasi\n5\n6\nfalse\nfalse\ntandha cas false\n",
               r.stdout + r.stderr + weton)

        W = "wangun Wadhah<T>:\n    isi: T\n"
        P = "pamilih Pilihan<T, E>:\n    Kasilku(T)\n    Kliruku(E)\n    Kosong\n"
        S = ("watak Sumber:\n    jinising Asil: BisaKaton\n"
             "    fungsi jupuk(awake) -> Awake.Asil\n"
             "wangun E:\n    n: utuh\n")
        galat = [
            ("umum-wuda", W + "iki w: Wadhah = Wadhah { isi: 1 }\n", "butuh 1 isian jinising"),
            ("umum-cacah-kliru", W + "iki w: Wadhah<utuh, tulisan> = Wadhah { isi: 1 }\n", "butuh 1 isian jinising"),
            ("umum-perangan-kliru", W + "iki w: Wadhah<utuh> = Wadhah { isi: \"a\" }\n", "mbutuhake Wadhah<utuh>"),
            ("umum-perangan-ora-ana", W + "iki w = Wadhah { isi: 1 }\nnulis w.ora_ana\n", "ora duwe perangan"),
            ("umum-ora-dienggo", "wangun W<T>:\n    x: utuh\n", "ora dienggo"),
            ("umum-muter", "wangun W<T>:\n    x: W<T>\n    y: T\n", "ngemot awake dhewe"),
            ("umum-wates-wangun", "wangun W<T: BisaUrut>:\n    isi: T\nwangun Q:\n    x: utuh\niki w = W { isi: Q { x: 1 } }\n", "ora netepi wates BisaUrut"),
            ("pamilih-ambigu", P + "iki p = Pilihan.Kosong\nnulis 1\n", "durung cetha"),
            ("pamilih-muatan-kliru", P + "iki p: Pilihan<utuh, tulisan> = Pilihan.Kasilku(\"a\")\n", "mbutuhake Pilihan<utuh, tulisan>"),
            ("pamilih-varian-ora-ana", P + "iki p = Pilihan<utuh, tulisan>.OraAna(1)\n", "ora ana"),
            ("cetha-cacah-kliru", W + "iki w = Wadhah<utuh, tulisan> { isi: 1 }\n", "butuh 1 isian jinising"),
            ("cetha-fungsi-cacah", "fungsi k<T>() -> dhaptar<T>:\n    iki d: dhaptar<T> = []\n    mbalekake d\nnulis dawa(k<utuh, tulisan>())\n", "butuh 1 isian jinising"),
            ("cetha-bawaan", "nulis dawa<utuh>([1])\n", "ora duwe jinising umum"),
            ("cetha-cekelan", "iki f = fungsi (x: utuh) -> utuh: x\nnulis f<utuh>(1)\n", "ora duwe jinising umum"),
            ("umum-ora-disimpulake", "fungsi k<T>() -> dhaptar<T>:\n    iki d: dhaptar<T> = []\n    mbalekake d\niki x = k()\n", "ora bisa disimpulake"),
            ("cara-umum-ora-disimpulake", W + "nglakoni<T> Wadhah<T>:\n    fungsi gawe<U>(awake) -> dhaptar<U>:\n        iki d: dhaptar<U> = []\n        mbalekake d\niki w = Wadhah { isi: 1 }\nnulis dawa(w.gawe())\n", "ora bisa disimpulake"),
            ("padha-tanpa-turunan", W + "nulis Wadhah { isi: 1 } == Wadhah { isi: 1 }\n", "turunan BisaPadha"),
            ("urut-tanpa-turunan", "wangun W<T> turunan BisaPadha:\n    isi: T\nnulis W { isi: 1 } < W { isi: 2 }\n", "turunan BisaUrut"),
            ("turunan-ora-dikenal", "wangun W turunan BisaHash:\n    x: utuh\n", "ora dikenal utawa ditulis kaping pindho"),
            ("turunan-cekelan", "wangun W turunan BisaPadha:\n    f: fungsi(utuh) -> utuh\n", "ora bisa turunan BisaPadha"),
            ("turunan-katon-cekelan", "wangun W turunan BisaKaton:\n    f: fungsi(utuh) -> utuh\n", "ora bisa turunan BisaKaton"),
            ("gandheng-kurang", S + "nglakoni Sumber kanggo E:\n    fungsi jupuk(awake) -> utuh:\n        mbalekake awake.n\n", "kurang jinising gandheng"),
            ("gandheng-ekstra", S + "nglakoni Sumber kanggo E:\n    jinising Asil = utuh\n    jinising Liya = utuh\n    fungsi jupuk(awake) -> utuh:\n        mbalekake awake.n\n", "ora ana ing watak"),
            ("gandheng-wates", S + "nglakoni Sumber kanggo E:\n    jinising Asil = fungsi(utuh) -> utuh\n    fungsi jupuk(awake) -> fungsi(utuh) -> utuh:\n        mbalekake fungsi (x: utuh) -> utuh: x\n", "ora netepi wates BisaKaton"),
            ("gandheng-ora-ana", "wangun E:\n    n: utuh\niki x: E.Asil = 1\n", "ora ana utawa ambigu"),
            ("gawan-kliru", "watak A:\n    fungsi a(awake) -> utuh:\n        mbalekake \"x\"\n", "mbutuhake utuh"),
            ("gawan-perangan", "watak A:\n    fungsi a(awake) -> utuh:\n        mbalekake awake.n\n", "mbutuhake wangun, diwenehi Awake"),
            ("watak-umum-cacah", "watak Owahi<T>:\n    fungsi owahi(awake, x: T) -> T\nwangun E:\n    n: utuh\nnglakoni Owahi kanggo E:\n    fungsi owahi(awake, x: utuh) -> utuh:\n        mbalekake x\n", "butuh 1 isian jinising"),
            ("blanket", "watak A:\n    fungsi a(awake) -> utuh\nnglakoni<T> A kanggo T:\n    fungsi a(awake) -> utuh:\n        mbalekake 1\n", "durung didhukung"),
            ("nglakoni-dhaptar", "watak A:\n    fungsi a(awake) -> utuh\nnglakoni<T> A kanggo dhaptar<T>:\n    fungsi a(awake) -> utuh:\n        mbalekake 1\n", "durung didhukung"),
            ("nglakoni-tumpang-tindih", W + "watak A:\n    fungsi a(awake) -> utuh\nnglakoni<T> A kanggo Wadhah<T>:\n    fungsi a(awake) -> utuh:\n        mbalekake 1\nnglakoni A kanggo Wadhah<utuh>:\n    fungsi a(awake) -> utuh:\n        mbalekake 2\n", "tumpang tindih"),
            ("nglakoni-umum-ora-katon", "wangun E:\n    n: utuh\nnglakoni<T> E:\n    fungsi a(awake) -> utuh:\n        mbalekake awake.n\n", "ora katon ing sasaran"),
            ("dinamis-tanpa-nglakoni", "watak A:\n    fungsi a(awake) -> utuh\nwangun E:\n    n: utuh\niki o = dinamis<A>(E { n: 1 })\n", "ora nglakoni watak"),
            ("dinamis-gandheng-ora-diiket", S + "nglakoni Sumber kanggo E:\n    jinising Asil = utuh\n    fungsi jupuk(awake) -> utuh:\n        mbalekake awake.n\niki o: dinamis<Sumber> = dinamis<Sumber>(E { n: 1 })\n", "kudu ngiket jinising gandheng"),
            ("dinamis-cara-umum", "watak A:\n    fungsi a<T>(awake, x: T) -> T\nwangun E:\n    n: utuh\nnglakoni A kanggo E:\n    fungsi a<T>(awake, x: T) -> T:\n        mbalekake x\niki o: dinamis<A> = dinamis<A>(E { n: 1 })\n", "ora bisa dadi dinamis"),
            ("dinamis-awake-wuda", "watak A:\n    fungsi a(awake) -> Awake\nwangun E:\n    n: utuh\nnglakoni A kanggo E:\n    fungsi a(awake) -> Awake:\n        mbalekake *awake\niki o: dinamis<A> = dinamis<A>(E { n: 1 })\n", "Awake wuda"),
            ("dinamis-ditulis", "watak A:\n    fungsi a(awake) -> utuh\nwangun E:\n    n: utuh\nnglakoni A kanggo E:\n    fungsi a(awake) -> utuh:\n        mbalekake awake.n\niki o = dinamis<A>(E { n: 1 })\nnulis o\n", "ora bisa ditulis"),
            ("cara-wates-nglakoni", "wangun W<T>:\n    isi: T\nwangun Q:\n    x: utuh\nwatak A:\n    fungsi a(awake) -> utuh\nnglakoni<T: BisaUrut> A kanggo W<T>:\n    fungsi a(awake) -> utuh:\n        mbalekake 1\niki w = W { isi: Q { x: 1 } }\nnulis w.a()\n", "netepi wates BisaUrut"),
            ("salinan-silihan", "iki n = 1\niki r = &n\nnulis salinan(r)\n", "dudu silihan"),
            ("umum-silihan-cetha", "fungsi k<T>() -> dhaptar<T>:\n    iki d: dhaptar<T> = []\n    mbalekake d\nnulis dawa(k<&utuh>())\n", "silihan ing njero"),
        ]
        for jeneng, sumber, bageyan in galat:
            u.galat(jeneng, sumber, bageyan)
        u.galat("antar-modul-wates",
                'nganggo "alat.jowo" dadi alat\niki w: alat.Wadhah = alat.Wadhah { isi: 1 }\n',
                "butuh 1 isian jinising", {"alat.jowo": alat})

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
