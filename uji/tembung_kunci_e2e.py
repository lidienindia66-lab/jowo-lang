#!/usr/bin/env python3
"""E2E tembung kunci v0.15.0: `iki` lan `fungsi`.

`ayo` -> `iki` (variabel lan mecah gandhengan), `kriya` (lan alias
v0.8-ne `fungsi`) -> `fungsi` (fungsi, cekelan, jinising
fungsi, cara watak/nglakoni). Sing dipriksa: sintaks anyar kebak
mlaku tenan (kalebu jinising fungsi sarang lan tanpa balen, sing
offset tembunge ganti), tembung lawas ing panggonan apa wae iku galat
migrasi sing nyebut gantine kanthi layang:baris:kolom lan ora tau
tekan rustc, tembung lawas ing tulisan/komentar tetep sah, `iki`/
`fungsi` dipesen, REPL lan cache, lan jowo migrasi
(tulisan/komentar ora disentuh, asile mlaku, idempoten, tabrakan
jeneng ditolak tanpa nulis berkas siji-sijia).

Lakokake: python3 uji/tembung_kunci_e2e.py
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
MIGRASI = OYOD / "piranti" / "migrasi-tembung-kunci.py"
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

    def seleh(self, jeneng, sumber, modul=None):
        w = self.w / jeneng
        w.mkdir(exist_ok=True)
        for n, isi in (modul or {}).items():
            (w / n).write_text(isi)
        p = w / "utama.jowo"
        p.write_text(sumber)
        return w, p

    def mlaku(self, jeneng, sumber, dikarepake, modul=None):
        w, p = self.seleh(jeneng, sumber, modul)
        r = subprocess.run([str(JOWO), str(p), "-o", str(w / "bin")],
                           capture_output=True, text=True)
        if r.returncode != 0:
            priksa(jeneng, False, r.stdout + r.stderr)
            return
        r = subprocess.run([str(w / "bin")], capture_output=True, text=True)
        priksa(jeneng, r.returncode == 0 and r.stdout == dikarepake,
               f"dikarepake {dikarepake!r}, entuk {r.stdout + r.stderr!r}")

    def galat(self, jeneng, sumber, *bageyan, modul=None, berkas="utama.jowo"):
        """Galat jowo dhewe: layang:baris:kolom, cuplikan, rustc ora ditimbali."""
        w, p = self.seleh(jeneng, sumber, modul)
        self.tandha.unlink(missing_ok=True)
        r = subprocess.run([str(JOWO), str(p), "-o", str(w / "bin")],
                           capture_output=True, text=True, env=self.env_palsu)
        weton = r.stdout + r.stderr
        priksa(jeneng, r.returncode != 0 and not self.tandha.exists()
               and re.search(re.escape(str(w / berkas)) + r":\d+:\d+:", weton)
               and "\n  |" in weton and "^" in weton
               and all(b in weton for b in bageyan)
               and "error[" not in weton, weton)


def main():
    with tempfile.TemporaryDirectory() as t:
        w = Path(t)
        u = Uji(w)

        # ---- Sintaks anyar kebak, siji program sing mlaku tenan ----
        u.mlaku("sintaks-anyar-kebak", '''
wangun Wong:
    jeneng: tulisan
    umur: utuh
    pengolah: fungsi(utuh) -> utuh
watak Ringkes:
    fungsi ringkesan(awake) -> tulisan
nglakoni Ringkes kanggo Wong:
    fungsi ringkesan(awake) -> tulisan:
        mbalekake awake.jeneng
nglakoni Wong:
    fungsi nambah(&owah awake, n: utuh):
        awake.umur = awake.umur + n
pamilih Aksi:
    Lakokake(fungsi(utuh) -> utuh)
    Mandheg
fungsi tikel(n: utuh) -> utuh:
    iki asil = n * 2
    mbalekake asil
fungsi lakokake<T>(x: T, f: fungsi(T) -> T) -> T:
    mbalekake f(x)
fungsi gawe_penambah(tambahan: utuh) -> fungsi(utuh) -> utuh:
    mbalekake fungsi (x: utuh) -> utuh: x + tambahan
iki wong = Wong { jeneng: "Arin", umur: 20, pengolah: tikel }
wong.nambah(1)
iki bonus = 5
iki cekelan = fungsi (x: utuh) -> utuh:
    iki dhasar = x + bonus
    mbalekake dhasar * 2
iki salinan = cekelan
iki d: dhaptar<fungsi(utuh) -> utuh> = [tikel, gawe_penambah(10)]
iki g: fungsi(fungsi(utuh) -> utuh) -> utuh = fungsi (f: fungsi(utuh) -> utuh) -> utuh: f(21)
iki tanpa_balen: fungsi(utuh) = fungsi (x: utuh):
    nulis "tanpa balen", x
iki (jeneng, njero) = ("pasangan", (2, 3))
nulis wong.ringkesan(), wong.umur, wong.pengolah(4)
nulis cekelan(1), salinan(1), d[0](4), d[1](4), g(tikel), lakokake(5, tikel)
tanpa_balen(7)
nulis jeneng, njero.0 + njero.1
cocogake Aksi.Lakokake(fungsi (x: utuh) -> utuh: x * 3):
    Lakokake(f): nulis f(4)
    Mandheg: nulis 0
''', "Arin 21 8\n12 12 8 14 42 10\ntanpa balen 7\npasangan 5\n12\n")

        # Tetepan modul, fungsi modul dadi nilai, tembung lawas ing
        # tulisan/komentar, lan jeneng sing ngemot tembung lawas/anyar.
        u.mlaku("modul-tulisan-komentar", '''
nganggo "alat.jowo" dadi alat
# ayo kriya fungsi ing komentar dudu kode
iki f: fungsi(utuh) -> utuh = alat.tikel
iki ayo_wae = 1
iki kriyane = 2
iki ikine = 3
iki fungsine = 4
nulis alat.WATES, f(21), ayo_wae + kriyane + ikine + fungsine
nulis "ayo kriya fungsi"
''', "42 42 10\nayo kriya fungsi\n", {"alat.jowo": '''
iki WATES = 42
fungsi tikel(n: utuh) -> utuh:
    mbalekake n * 2
'''})

        # Regresi v0.37.0: fungsi modul berkas sebagai nilai
        # (termasuk bebarengan) harus bisa disimpan dan
        # dipanggil, bukan hanya dipanggil langsung alat.tikel().
        u.mlaku("modul-fungsi-nilai", '''
nganggo "alat.jowo" dadi alat
iki f = alat.tikel
iki g: fungsi(utuh, utuh) -> tembe<utuh> = alat.turu_banjur
nulis f(21), lakokake_bebarengan(g(1, 7))
''', "42 7\n", {"alat.jowo": '''
fungsi tikel(n: utuh) -> utuh:
    mbalekake n * 2
bebarengan fungsi turu_banjur(suwene: utuh, nilai: utuh) -> utuh:
    ngenteni turu_milidhetik(suwene)
    mbalekake nilai
'''})

        # ---- Galat migrasi: saben panggonan tembung lawas ----
        u.galat("lawas-ayo", "nulis 1\nayo x = 2\n",
                ":2:1:", "tembung kunci lawas 'ayo'", "gantinen 'iki'",
                "jowo migrasi")
        u.galat("lawas-ayo-gandhengan", "ayo (a, b) = (1, 2)\n",
                ":1:1:", "gantinen 'iki'", "iki (a, b)")
        u.galat("lawas-kriya", "kriya f(n: utuh) -> utuh:\n    mbalekake n\n",
                ":1:1:", "tembung kunci lawas 'kriya'", "gantinen 'fungsi'")
        u.galat("lawas-kriya-cekelan", "iki f = kriya (x: utuh) -> utuh: x\n",
                ":1:9:", "gantinen 'fungsi'")
        u.galat("lawas-kriya-jinising",
                "wangun W:\n    pengolah: kriya(utuh) -> utuh\n",
                ":2:15:", "gantinen 'fungsi'", "fungsi(utuh) -> utuh")
        u.galat("lawas-kriya-cara",
                "watak A:\n    kriya a(awake) -> utuh\n",
                ":2:5:", "gantinen 'fungsi'")
        u.galat("lawas-fungsi-v08", "fungsi f():\n    nulis 1\n",
                ":1:1:", "tembung kunci lawas 'fungsi'", "gantinen 'fungsi'")
        u.galat("lawas-ing-modul",
                'nganggo "alat.jowo" dadi alat\nnulis alat.f(1)\n',
                ":1:1:", "gantinen 'fungsi'",
                modul={"alat.jowo": "kriya f(n: utuh) -> utuh:\n    mbalekake n\n"},
                berkas="alat.jowo")

        # ---- iki/fungsi dipesen; pesen galat nganggo tembung anyar ----
        u.galat("iki-dudu-jeneng", "iki iki = 1\n",
                "sawise 'iki' dikarepake jeneng variabel")
        u.galat("fungsi-dudu-jeneng", "iki fungsi = 1\n",
                "sawise 'iki' dikarepake jeneng variabel")
        u.galat("iki-dudu-perangan", "wangun W:\n    iki: utuh\n",
                "dikarepake jeneng perangan")
        u.galat("fungsi-ora-dikenal", "nulis ora_ana_babar(1)\n",
                "fungsi 'ora_ana_babar' ora dikenal")
        u.galat("dudu-fungsi", "iki f = 3\nnulis f(1)\n", "dudu fungsi")
        u.galat("jinising-fungsi-kliru",
                "iki f: fungsi(utuh) -> tulisan = fungsi (x: utuh) -> utuh: x\n",
                "fungsi(utuh) -> tulisan")
        u.galat("variabel-ora-dikenal", "durung_ana = 1\n",
                "tulisen dhisik nganggo iki durung_ana = ...")

        # ---- REPL: sintaks anyar keri, tembung lawas galat nanging sesi urip ----
        env = dict(os.environ, JOWO_CACHE=str(w / "cache"))
        masukan = ("ayo x = 1\niki x = 20\nfungsi tikel(n: utuh) -> utuh:\n"
                   "    mbalekake n * 2\n\ntikel(x) + 2\npitulung\nmetu\n")
        r = subprocess.run([str(JOWO), "-i"], input=masukan, cwd=w,
                           capture_output=True, text=True, env=env)
        priksa("repl-anyar-lan-lawas", r.returncode == 0 and "42\n" in r.stdout
               and "iki x = 20" in r.stdout
               and "fungsi tikel(n: utuh) -> utuh:" in r.stdout
               and "<repl>:1:1:" in r.stderr and "gantinen 'iki'" in r.stderr,
               r.stdout + r.stderr)

        # ---- Cache: berkas lawas gagal, didandani banjur mlaku kaping pindho ----
        p = w / "cache.jowo"
        p.write_text("ayo x = 42\nnulis x\n")
        r1 = subprocess.run([str(JOWO), str(p)], capture_output=True,
                            text=True, env=env)
        p.write_text("iki x = 42\nnulis x\n")
        r2 = subprocess.run([str(JOWO), str(p)], capture_output=True,
                            text=True, env=env)
        r3 = subprocess.run([str(JOWO), str(p)], capture_output=True,
                            text=True, env=env)
        priksa("cache-sawise-migrasi", r1.returncode != 0
               and "gantinen 'iki'" in r1.stderr
               and r2.returncode == 0 and r2.stdout == "42\n"
               and r3.returncode == 0 and r3.stdout == "42\n",
               r1.stderr + r2.stdout + r2.stderr + r3.stdout + r3.stderr)

        # ---- Piranti migrasi ----
        m = w / "migrasi"; m.mkdir()
        (m / "alat.jowo").write_text('''ayo WATES = 42
kriya tikel(n: utuh) -> utuh:
    mbalekake n * 2
''')
        lawas = '''nganggo "alat.jowo" dadi alat
# ayo kriya fungsi ing komentar kudu tetep persis
wangun Wong:
    jeneng: tulisan
    pengolah: kriya(utuh) -> utuh
watak Ringkes:
    kriya ringkesan(awake) -> tulisan
nglakoni Ringkes kanggo Wong:
    kriya ringkesan(awake) -> tulisan:
        mbalekake awake.jeneng
kriya gawe(tambahan: utuh) -> kriya(utuh) -> utuh:
    mbalekake kriya (x: utuh) -> utuh: x + tambahan
ayo wong = Wong { jeneng: "Arin", pengolah: alat.tikel }
ayo (a, b) = (20, 1)
ayo ayo_wae = 5
ayo ꦲꦤꦕꦫꦏ = 6
ayo pesen = "ayo kriya fungsi \\"ayo\\" # dudu komentar"
ayo f = kriya (x: utuh) -> utuh: x + 1
nulis wong.ringkesan(), wong.pengolah(a) + f(b), gawe(3)(4), alat.WATES
nulis ayo_wae + ꦲꦤꦕꦫꦏ, pesen
'''
        (m / "utama.jowo").write_text(lawas)
        r = subprocess.run([sys.executable, str(MIGRASI), "--tulis",
                            str(m / "utama.jowo"), str(m / "alat.jowo")],
                           capture_output=True, text=True)
        anyar = (m / "utama.jowo").read_text()
        priksa("migrasi-tulisan-komentar-utuh", r.returncode == 0
               and "# ayo kriya fungsi ing komentar kudu tetep persis" in anyar
               and 'iki pesen = "ayo kriya fungsi \\"ayo\\" # dudu komentar"' in anyar
               and "pengolah: fungsi(utuh) -> utuh" in anyar
               and "    fungsi ringkesan(awake) -> tulisan\n" in anyar
               and "fungsi gawe(tambahan: utuh) -> fungsi(utuh) -> utuh:" in anyar
               and "iki (a, b) = (20, 1)" in anyar
               and "iki ayo_wae = 5" in anyar and "iki ꦲꦤꦕꦫꦏ = 6" in anyar
               and (m / "alat.jowo").read_text().startswith("iki WATES = 42\nfungsi "),
               r.stdout + r.stderr + anyar)
        r = subprocess.run([str(JOWO), str(m / "utama.jowo"), "-o", str(m / "bin")],
                           capture_output=True, text=True)
        weton = (subprocess.run([str(m / "bin")], capture_output=True, text=True)
                 if r.returncode == 0 else r)
        priksa("migrasi-asile-mlaku", weton.returncode == 0
               and weton.stdout == 'Arin 42 7 42\n11 ayo kriya fungsi "ayo" # dudu komentar\n',
               weton.stdout + weton.stderr)
        sadurunge = [(m / n).read_text() for n in ("utama.jowo", "alat.jowo")]
        r = subprocess.run([sys.executable, str(MIGRASI), "--tulis",
                            str(m / "utama.jowo"), str(m / "alat.jowo")],
                           capture_output=True, text=True)
        priksa("migrasi-idempoten", r.returncode == 0
               and sadurunge == [(m / n).read_text() for n in ("utama.jowo", "alat.jowo")],
               r.stdout + r.stderr)

        # v0.8 langsung dadi v0.15.0, dudu mandheg ing kriya.
        v08 = m / "v08.jowo"
        v08.write_text('''struktur Wong:
    jeneng: teks
fungsi sapa(nama: teks) -> teks:
    balekake "Halo " + nama
ayo w = Wong { jeneng: "Arin" }
tulis sapa(w.jeneng)
''')
        r = subprocess.run([sys.executable, str(MIGRASI), str(v08)],
                           capture_output=True, text=True)
        v08.write_text(r.stdout)
        c = subprocess.run([str(JOWO), str(v08)], capture_output=True,
                           text=True, env=env)
        priksa("migrasi-v08-langsung-v015", r.returncode == 0
               and "fungsi sapa(nama: tulisan) -> tulisan:" in r.stdout
               and "iki w = " in r.stdout and "kriya" not in r.stdout
               and c.returncode == 0 and c.stdout == "Halo Arin\n",
               r.stdout + r.stderr + c.stdout + c.stderr)

        # Tabrakan jeneng: kabeh lakon ditolak, berkas resik uga ora ditulis.
        for jeneng, sumber in [
                ("tabrakan-iki-variabel", "ayo iki = 1\nnulis iki\n"),
                ("tabrakan-iki-kanggo", "kanggo iki ing 1 nganti 3:\n    nulis iki\n"),
                ("tabrakan-iki-perangan", "wangun W:\n    iki: utuh\n"),
                ("tabrakan-fungsi-parameter",
                 "kriya f(fungsi: utuh) -> utuh:\n    mbalekake fungsi\n"),
                ("tabrakan-fungsi-panggilan",
                 "ayo fungsi = 1\nnulis fungsi\n"),
                ("jinising-fungsi-ambigu",
                 "iki f: fungsi(utuh) = fungsi (x: utuh):\n    nulis x\n")]:
            d = w / jeneng; d.mkdir()
            (d / "nabrak.jowo").write_text(sumber)
            (d / "resik.jowo").write_text("ayo x = 1\nnulis x\n")
            r = subprocess.run([sys.executable, str(MIGRASI), "--tulis",
                                str(d / "resik.jowo"), str(d / "nabrak.jowo")],
                               capture_output=True, text=True)
            priksa(jeneng, r.returncode == 1 and "TABRAKAN:" in r.stderr
                   and "nabrak.jowo:" in r.stderr
                   and "tembung kunci v0.15.0" in r.stderr
                   and (d / "nabrak.jowo").read_text() == sumber
                   and (d / "resik.jowo").read_text() == "ayo x = 1\nnulis x\n",
                   r.stdout + r.stderr)

    print(f"\ntembung_kunci: {CACAH - len(GAGAL)}/{CACAH} lulus")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
