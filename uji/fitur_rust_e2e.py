#!/usr/bin/env python3
"""E2E fitur bahasa setara Rust (nama berkas riwayat v0.14.0,
sintaks v0.15.0; semua kasus backend asli, $RUSTC palsu jebakan): cekelan, fungsi umum, watak/nglakoni,
gandhengan, penjaga cocogake, rakit_tulisan, owahi_saben/saring/lipet,
kanggo saben, lan pamilih antar modul.

Kasus negatif nganggo $RUSTC palsu sing nulis tandha yen ditimbali:
galat lumrah kudu mandheg ing jowo kanthi layang:baris:kolom .jowo,
ora tau tekan rustc. Lakokake: python3 uji/fitur_rust_e2e.py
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

    def galat(self, jeneng, sumber, bageyan, modul=None):
        w = self.w / jeneng
        w.mkdir(exist_ok=True)
        for n, isi in (modul or {}).items():
            (w / n).write_text(isi)
        p = w / "utama.jowo"
        p.write_text(sumber)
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

        u.mlaku("cekelan-semantik", '''
wadah cacah: utuh = 0
iki n = 10
iki f = fungsi () -> utuh:
    n = n + 1
    mbalekake n
n = 99
nulis f(), f(), n
iki g = fungsi () -> utuh:
    cacah = cacah + 1
    mbalekake cacah
nulis g(), g()
iki h = fungsi (x: &utuh) -> utuh: *x + 1
iki v = 4
nulis h(v)
iki coba = fungsi (x: utuh) -> asil<utuh, tulisan>:
    iki a: asil<utuh, tulisan> = Kasil(x)
    mbalekake Kasil(a? + 1)
cocogake coba(8):
    Kasil(x): nulis x
    Kliru(e): nulis e
iki kosong = 3
iki watak = 4
watak = 5
fungsi owahi(x: utuh) -> utuh:
    mbalekake x + 1
nulis kosong, watak, owahi(1)
''', "11 11 99\n1 2\n5\n9\n3 5 2\n")

        u.mlaku("kabeh-fitur", '''
wangun Panganggo:
    jeneng: tulisan
    umur: utuh
    cara_sapa: fungsi(tulisan) -> tulisan
watak Ringkes:
    fungsi ringkesan(awake) -> tulisan
    fungsi salinane(awake) -> Awake
nglakoni Ringkes kanggo Panganggo:
    fungsi ringkesan(awake) -> tulisan:
        mbalekake rakit_tulisan("{} ({:03})", awake.jeneng, awake.umur)
    fungsi salinane(awake) -> Awake:
        mbalekake *awake
nglakoni Panganggo:
    fungsi nambah_umur(&owah awake, n: utuh):
        awake.umur = awake.umur + n
watak Gedhe:
    fungsi luwih(awake, n: utuh) -> bolean
nglakoni Gedhe kanggo utuh:
    fungsi luwih(awake, n: utuh) -> bolean:
        mbalekake *awake > n
fungsi pisanan<T>(d: dhaptar<T>) -> T:
    mbalekake d[0]
fungsi lakokake<T>(x: T, f: fungsi(T) -> T) -> T:
    mbalekake f(x)
fungsi ringkes_kabeh<T: Ringkes>(d: &dhaptar<T>) -> tulisan:
    mbalekake d[0].ringkesan()
fungsi padha<T: BisaPadha>(a: T, b: T) -> bolean:
    mbalekake a == b
fungsi tuduh<T: BisaKaton>(x: T) -> tulisan:
    mbalekake dadi_tulisan(x)
fungsi kosong_dhaptar<T>() -> dhaptar<T>:
    iki d: dhaptar<T> = []
    mbalekake d
fungsi gawe_penambah(tambahan: utuh) -> fungsi(utuh) -> utuh:
    mbalekake fungsi (x: utuh) -> utuh: x + tambahan
fungsi tikel(x: utuh) -> utuh:
    mbalekake x * 2
pamilih Kahanan:
    Siap
    Gagal(tulisan)
iki u = Panganggo { jeneng: "Arin", umur: 20, cara_sapa: fungsi (s: tulisan) -> tulisan: "Halo " + s }
u.nambah_umur(1)
nulis u.ringkesan(), u.cara_sapa("Dien"), u.salinane().umur, ringkes_kabeh([u])
iki d = [1, 2, 3, 4]
nulis owahi_saben(d, tikel), saring(d, fungsi (x: utuh) -> bolean: x > 2)
nulis lipet(d, 0, fungsi (a: utuh, x: utuh) -> utuh: a + x), gawe_penambah(3)(4)
iki fungsi_fungsi = [tikel, gawe_penambah(10)]
nulis fungsi_fungsi[0](4), fungsi_fungsi[1](4), lakokake(5, tikel)
iki t: (tulisan, (utuh, utuh)) = ("pasangan", (2, 3))
iki (jeneng, njero) = t
nulis jeneng, njero.1, (1, "a") == (1, "a")
iki peta_kunci: peta<(tulisan, utuh), tulisan> = {("a", 1): "siji"}
nulis peta_kunci[("a", 1)]
nulis pisanan(["a", "b"]), padha(1, 1), tuduh([1, 2])
iki e: dhaptar<tulisan> = kosong_dhaptar()
iki n = 7
nulis dawa(e), n.luwih(3)
iki dhaptar_owah = [1, 2]
kanggo x ing dhaptar_owah:
    tambah(dhaptar_owah, 99)
    nulis x
nulis dawa(dhaptar_owah)
cocogake Kahanan.Gagal("dawa banget"):
    Gagal(e) yen dawa(e) > 3: nulis "dawa", e
    Gagal(e): nulis "cendhak", e
    Siap: nulis "siap"
nulis rakit_tulisan("skor {:.2} {{tenan}} {:>5}", 3.14159, 7)
''', "Arin (021) Halo Dien 21 Arin (021)\n[2, 4, 6, 8] [3, 4]\n10 7\n"
     "8 14 10\npasangan 3 true\nsiji\na true [1, 2]\n0 true\n1\n2\n4\n"
     "dawa dawa banget\nskor 3.14 {tenan}     7\n")

        alat = '''
pamilih Kahanan:
    Siap
    Gagal(tulisan)
fungsi tikel(x: utuh) -> utuh:
    mbalekake x * 2
fungsi pisanan<T>(d: dhaptar<T>) -> T:
    mbalekake d[0]
watak Jeneng:
    fungsi jenenge(awake) -> tulisan
'''
        u.mlaku("antar-modul", '''
nganggo "alat.jowo" dadi alat
wangun Wong:
    jeneng: tulisan
nglakoni alat.Jeneng kanggo Wong:
    fungsi jenenge(awake) -> tulisan:
        mbalekake awake.jeneng
fungsi jeneng_kabeh<T: alat.Jeneng>(x: T) -> tulisan:
    mbalekake x.jenenge()
iki a = alat.Kahanan.Siap
cocogake alat.Kahanan.Gagal("x"):
    Gagal(e): nulis e
    Siap: nulis "siap"
iki f: fungsi(utuh) -> utuh = alat.tikel
nulis f(4), alat.pisanan(["a"]), jeneng_kabeh(Wong { jeneng: "Arin" })
''', "x\n8 a Arin\n", {"alat.jowo": alat})

        # Contoh nyata sing dikirim kudu mlaku apa anane.
        r = subprocess.run([str(JOWO), str(OYOD / "uji/fixtures/contoh-lama/laporan_biji/utama.jowo"),
                            "-o", str(Path(t) / "laporan")],
                           capture_output=True, text=True)
        weton = ""
        if r.returncode == 0:
            weton = subprocess.run([str(Path(t) / "laporan")],
                                   capture_output=True, text=True).stdout
        priksa("contoh-laporan-biji", "siswa 3 lulus 2 gunggung 250" in weton,
               r.stdout + r.stderr + weton)

        u.mlaku("pinggir", '''
fungsi gawe<T>(x: T) -> fungsi() -> T:
    mbalekake fungsi () -> T: x
fungsi tambah_umum<T>(d: &owah dhaptar<T>, x: T):
    tambah(d, x)
pamilih Aksi:
    Lakokake(fungsi(utuh) -> utuh)
    Mandheg
iki f = gawe("halo")
nulis f()
iki d = [1]
tambah_umum(d, 2)
nulis d
cocogake Aksi.Lakokake(fungsi (x: utuh) -> utuh: x * 3):
    Lakokake(g): nulis g(4)
    Mandheg: nulis 0
iki t = (1, "a")
t.0 = 9
nulis t
''', 'halo\n[1, 2]\n12\n(9, "a")\n')

        galat = [
            ("cekelan-isian-kliru", 'iki f = fungsi (x: utuh) -> utuh: x\nnulis f("a")\n', "mbutuhake utuh"),
            ("cekelan-cacah-kliru", 'iki f = fungsi (x: utuh) -> utuh: x\nnulis f(1, 2)\n', "butuh 1 isian"),
            ("cekelan-balen-kliru", 'iki f = fungsi (x: utuh) -> tulisan: x\n', "mbutuhake tulisan"),
            ("cekelan-nyekel-silihan", 'fungsi k(r: &tulisan) -> utuh:\n    iki f = fungsi () -> utuh: dawa(r)\n    mbalekake f()\nnulis k("a")\n', "ora bisa nyekel silihan"),
            ("cekelan-ditulis", 'iki f = fungsi (x: utuh) -> utuh: x\nnulis f\n', "ora bisa ditulis"),
            ("dudu-fungsi", 'iki f = 3\nnulis f(1)\n', "dudu fungsi"),
            ("umum-ora-bisa-disimpulake", 'fungsi kosong_dhaptar<T>() -> dhaptar<T>:\n    iki d: dhaptar<T> = []\n    mbalekake d\niki x = kosong_dhaptar()\n', "ora bisa disimpulake"),
            ("umum-konflik", 'fungsi siji<T>(a: T, b: T) -> T:\n    mbalekake a\nnulis siji(1, "a")\n', "mbutuhake utuh"),
            ("umum-wates", 'wangun W:\n    x: utuh\nfungsi urut<T: BisaUrut>(a: T, b: T) -> bolean:\n    mbalekake a < b\nnulis urut(W { x: 1 }, W { x: 2 })\n', "ora netepi wates BisaUrut"),
            ("umum-aritmetika", 'fungsi tambah_umum<T>(a: T, b: T) -> T:\n    mbalekake a + b\n', "mbutuhake"),
            ("umum-wates-ora-dikenal", 'fungsi k<T: OraAna>(x: T) -> T:\n    mbalekake x\n', "ora dikenal"),
            ("watak-kurang-cara", 'wangun W:\n    x: utuh\nwatak A:\n    fungsi a(awake) -> utuh\n    fungsi b(awake) -> utuh\nnglakoni A kanggo W:\n    fungsi a(awake) -> utuh:\n        mbalekake awake.x\n', "kurang cara 'b'"),
            ("watak-tandatangan", 'wangun W:\n    x: utuh\nwatak A:\n    fungsi a(awake) -> utuh\nnglakoni A kanggo W:\n    fungsi a(awake) -> tulisan:\n        mbalekake "x"\n', "ora cocog karo tandatangan"),
            ("watak-ambigu", 'wangun W:\n    x: utuh\nwatak A:\n    fungsi a(awake) -> utuh\nwatak B:\n    fungsi a(awake) -> utuh\nnglakoni A kanggo W:\n    fungsi a(awake) -> utuh:\n        mbalekake awake.x\nnglakoni B kanggo W:\n    fungsi a(awake) -> utuh:\n        mbalekake awake.x\niki w = W { x: 1 }\nnulis w.a()\n', "ambigu"),
            ("cara-ora-ana", 'wangun W:\n    x: utuh\niki w = W { x: 1 }\nnulis w.ora_ana()\n', "ora duwe cara"),
            ("cara-owah-sauntara", 'wangun W:\n    x: utuh\nnglakoni W:\n    fungsi nambah(&owah awake):\n        awake.x = awake.x + 1\nfungsi gawe() -> W:\n    mbalekake W { x: 1 }\ngawe().nambah()\n', "dudu panggon sing bisa diowahi"),
            ("nglakoni-scalar-tanpa-watak", 'nglakoni utuh:\n    fungsi a(awake) -> utuh:\n        mbalekake *awake\n', "mung oleh kanggo wangun"),
            ("nglakoni-pindho", 'wangun W:\n    x: utuh\nwatak A:\n    fungsi a(awake) -> utuh\nnglakoni A kanggo W:\n    fungsi a(awake) -> utuh:\n        mbalekake awake.x\nnglakoni A kanggo W:\n    fungsi a(awake) -> utuh:\n        mbalekake awake.x\n', "kaping pindho"),
            ("gandhengan-indeks", 'iki t = (1, "a")\nnulis t.2\n', "ora duwe isi .2"),
            ("gandhengan-mecah", 'iki t = (1, "a")\niki (a, b, c) = t\n', "isine 2, jenenge 3"),
            ("format-cacah", 'nulis rakit_tulisan("{} {}", 1)\n', "duwe 2 panggon"),
            ("format-spesifikasi", 'nulis rakit_tulisan("{:#x}", 1)\n', "ora dikenal"),
            ("format-presisi", 'nulis rakit_tulisan("{:.2}", 1)\n', "mung kanggo pecahan"),
            ("format-dudu-literal", 'iki pola = "{}"\nnulis rakit_tulisan(pola, 1)\n', "kudu literal"),
            ("format-kurung", 'nulis rakit_tulisan("{", 1)\n', "tanpa '}'"),
            ("penjaga-dudu-bolean", 'pamilih K:\n    A(utuh)\n    B\ncocogake K.A(1):\n    A(x) yen x: nulis x\n    A(x): nulis x\n    B: nulis 0\n', "penjaga cocogake mbutuhake bolean"),
            ("penjaga-ora-nutup", 'pamilih K:\n    A(utuh)\n    B\ncocogake K.A(1):\n    A(x) yen x > 0: nulis x\n    B: nulis 0\n', "kurang: A"),
            ("iterator-kliru", 'nulis owahi_saben([1], fungsi (x: tulisan) -> utuh: 1)\n', "mbutuhake utuh"),
            ("saring-kliru", 'nulis saring([1], fungsi (x: utuh) -> utuh: x)\n', "mbutuhake bolean"),
            ("umum-silihan", 'fungsi k<T>(x: T) -> T:\n    mbalekake x\niki n = 1\nnulis k(&n)\n', "ora bisa silihan"),
            ("kanggo-saben-kliru", 'kanggo x ing 3:\n    nulis x\n', "mbutuhake dhaptar"),
        ]
        for jeneng, sumber, bageyan in galat:
            u.galat(jeneng, sumber, bageyan)
        u.galat("pamilih-modul-varian",
                'nganggo "alat.jowo" dadi alat\niki x = alat.Kahanan.OraAna\n',
                "ora ana ing", {"alat.jowo": alat})
        u.galat("pamilih-modul-muatan",
                'nganggo "alat.jowo" dadi alat\niki x = alat.Kahanan.Gagal(3)\n',
                "mbutuhake tulisan", {"alat.jowo": alat})

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
