#!/usr/bin/env python3
"""E2E API bootstrap jawascript v0.10.2: `jembar` lan bawaan bita/isian.

Sing dipriksa: jembar limang jinising (diwaca/diowahi/indeks/tambah/dawa
saka fungsi, kalebu tambah(g, dawa(g)) lan tetepan sing sisih tengene
ngowahi jembar sing padha), nulis_bita/cacah_argumen/argumen/aksara/
potong_tulisan/nulis_galat/metu/mesin_iki, bawaan lawas sing ora oleh owah
(dawa/tambah/waca_berkas/berkas_ana/dadi_tulisan/tulisan_dadi_utuh),
lan penolakan cetha (jembar ing fungsi, publik/alias jembar modul
impor, jinising/literal ing njaba Jowo Inti, jeneng ganda, silihan
jembar). Wiwit v0.29.0 jembar modul impor sah, privat modul-e dhewe.

Jalankan: python3 uji/bootstrap_e2e.py [jalur-jowo]
Binari utama dari argumen, JOWO_BIN/JOWO, atau asil/jowo
(hasil bootstrap; suite ini tidak membangun kompiler).
"""
import os
import platform
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
    or OYOD / "asil" / "jowo").resolve()
GAGAL = []


def priksa(jeneng, kahanan, katerangan=""):
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def kompile(wadhah, jeneng, sumber):
    layang = wadhah / f"{jeneng}.jowo"
    layang.write_text(sumber)
    return layang, subprocess.run(
        [str(JOWO), str(layang), "-o", str(wadhah / jeneng)],
        capture_output=True, text=True)


def galat(wadhah, jeneng, sumber, bageyan):
    _, asil = kompile(wadhah, jeneng, sumber)
    weton = asil.stdout + asil.stderr
    priksa(jeneng, asil.returncode != 0 and bageyan in weton, weton)


UTAMA = '''
# Deklarasi iki ing ndhuwur fungsi jembar sing diwaca.
fungsi waca_wates() -> utuh:
    mbalekake wates

wadah cacah: utuh = 0
wadah pos: utuh = -1
wadah wates: utuh = 41
wadah sumber: tulisan = "halo donya"
wadah rampung: bolean = salah
wadah angka: dhaptar<utuh> = []
wadah jeneng: dhaptar<tulisan> = []
wadah bita: dhaptar<utuh> = []

fungsi catat(n: utuh) -> utuh:
    tambah(angka, n)
    cacah = cacah + 1
    mbalekake cacah

fungsi mudhun(n: utuh) -> utuh:
    yen n <= 0:
        mbalekake cacah
    cacah = cacah + 1
    mbalekake mudhun(n - 1)

fungsi owahi() -> utuh:
    tambah(angka, 99)
    mbalekake 7

fungsi jupuk_sumber() -> tulisan:
    mbalekake sumber

fungsi dawa_tulisan(t: tulisan) -> utuh:
    mbalekake dawa(t)

fungsi bayangan(cacah: utuh) -> utuh:
    mbalekake cacah + 100

nulis waca_wates()
nulis catat(10), catat(20), mudhun(3), pos, bayangan(1), cacah
tambah(angka, dawa(angka))
tambah(angka, angka[0] + angka[2])
angka[1] = owahi()
nulis angka[0], angka[1], angka[2], angka[3], angka[4], dawa(angka)
angka[angka[2]] = 33
pos = pos + 2
sumber = sumber + "!"
yen rampung == salah:
    rampung = bener
yen rampung:
    nulis "rampung", angka[2], pos, dawa(sumber), dawa_tulisan(sumber)
iki arin = "Arin"
tambah(jeneng, arin)
tambah(jeneng, "jowo")
jeneng[1] = jeneng[0] + "-jowo"
nulis jeneng[0], jeneng[1], dawa(jeneng), arin
iki salinan = sumber
iki d: dhaptar<utuh> = angka
tambah(d, 123)
nulis salinan, jupuk_sumber(), dawa(d), dawa(angka)
nulis aksara(sumber, 0), aksara(sumber, 10), aksara(sumber, -1), aksara(sumber, 11), aksara("ABC", 1), aksara(arin, 3)
nulis potong_tulisan(sumber, 0, 4), potong_tulisan(sumber, 5, 10), potong_tulisan(sumber, -5, 999), potong_tulisan(arin, 1, 3)
nulis "[" + potong_tulisan(sumber, 4, 4) + potong_tulisan(sumber, 9, 2) + "]"
nulis dadi_tulisan(-42) + "!", dadi_tulisan(0), tulisan_dadi_utuh("123") + 1, tulisan_dadi_utuh("x")
nulis cacah_argumen(), argumen(2), "[" + argumen(99) + argumen(-1) + "]"
yen berkas_ana(argumen(0)):
    sumber = waca_berkas(argumen(0))
nulis sumber, dawa(sumber)
yen berkas_ana(argumen(0) + ".ora-ana"):
    nulis "kliru"
liyane:
    nulis "ora ana bener"
tambah(bita, 0)
tambah(bita, 127)
tambah(bita, 128)
tambah(bita, 255)
tambah(bita, 300)
tambah(bita, -1)
tambah(bita, 65)
yen nulis_bita(argumen(1), bita):
    nulis "bita kaserat", dawa(bita)
iki lokal = [72, 105]
yen nulis_bita(argumen(1) + ".lokal", lokal):
    nulis "lokal kaserat", dawa(lokal)
yen nulis_bita(argumen(1) + ".ora/wadhah", lokal):
    nulis "kliru"
liyane:
    nulis "gagal bener"
iki antri: dhaptar<utuh> = []
tambah(antri, 5)
tambah(antri, dawa(antri))
tambah(antri, antri[0])
nulis antri[0], antri[1], antri[2], -cacah, ora rampung, sumber == "isi-layang"
angka = []
jeneng = []
tambah(angka, 1)
nulis dawa(angka), angka[0], dawa(jeneng)
nulis_galat("galat-uji-stderr")
nulis "pungkasan"
'''

DIKAREPAKE = """41
1 2 5 -1 101 5
10 7 2 12 99 5
rampung 33 1 11 11
Arin Arin-jowo 2 Arin
halo donya! halo donya! 6 5
104 33 0 0 66 110
halo donya halo donya! ri
[]
-42! 0 124 0
3 katelu []
isi-layang 10
ora ana bener
bita kaserat 7
lokal kaserat 2
gagal bener
5 1 5 -5 false true
1 1 0
pungkasan
"""


def main():
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, atau "
              "letakkan hasil bootstrap di asil/jowo)")
        return 1
    w = Path(tempfile.mkdtemp(prefix="bootstrap-e2e-"))

    mlebu = w / "mlebu.txt"
    mlebu.write_text("isi-layang")
    weton = w / "weton.bin"
    _, asil = kompile(w, "utama", UTAMA)
    priksa("kompile utama", asil.returncode == 0, asil.stdout + asil.stderr)
    if asil.returncode == 0:
        r = subprocess.run([str(w / "utama"), str(mlebu), str(weton), "katelu"],
                           capture_output=True, text=True)
        priksa("jembar + bawaan", r.returncode == 0 and r.stdout == DIKAREPAKE,
               f"dikarepake {DIKAREPAKE!r}, entuk {r.stdout!r} {r.stderr!r}")
        priksa("nulis_galat menyang stderr", r.stderr == "galat-uji-stderr\n",
               repr(r.stderr))
        priksa("bita mentah persis",
               weton.read_bytes() == bytes([0, 127, 128, 255, 44, 255, 65]),
               repr(weton.read_bytes()))
        priksa("bita lokal persis",
               Path(str(weton) + ".lokal").read_bytes() == b"Hi")
        if os.name == "posix":
            priksa("weton bisa dilakokake",
                   bool(weton.stat().st_mode & stat.S_IXUSR),
                   oct(weton.stat().st_mode))

    # Wangun sing dienggo lexer kompiler: tulisan gedhe diwaca saben bita
    # lan dhaptar jembar tuwuh saben bita. Yen saben aksara/dawa nyalin
    # jembare kabeh, iki alon banget; asile dhewe sing dipriksa ing kene.
    gedhe = w / "gedhe.txt"
    gedhe.write_bytes(b"ab" * 100000)
    _, asil = kompile(w, "gedhe", '''
wadah sumber: tulisan = ""
wadah angka: dhaptar<utuh> = []
wadah gunggung: utuh = 0

fungsi urai() -> utuh:
    iki i = 0
    nalika i < dawa(sumber):
        gunggung = gunggung + aksara(sumber, i)
        tambah(angka, i)
        i = i + 1
    mbalekake gunggung

sumber = waca_berkas(argumen(0))
nulis urai(), dawa(angka), angka[dawa(angka) - 1], potong_tulisan(sumber, 199996, 200000)
''')
    priksa("kompile gedhe", asil.returncode == 0, asil.stdout + asil.stderr)
    if asil.returncode == 0:
        r = subprocess.run([str(w / "gedhe"), str(gedhe)],
                           capture_output=True, text=True, timeout=60)
        priksa("sumber 200000 bita",
               r.stdout == f"{(97 + 98) * 100000} 200000 199999 abab\n",
               r.stdout + r.stderr)

    # metu: kode weton, weton sadurunge ora ilang, sabanjure ora mlaku.
    _, asil = kompile(w, "metu", '''
wadah kode: utuh = 3
nulis cacah_argumen()
nulis "sadurunge"
nulis_galat("galat-metu")
metu(kode)
nulis "ora oleh katon"
''')
    priksa("kompile metu", asil.returncode == 0, asil.stdout + asil.stderr)
    if asil.returncode == 0:
        r = subprocess.run([str(w / "metu")], capture_output=True, text=True)
        priksa("metu(3)", r.returncode == 3 and r.stdout == "0\nsadurunge\n"
               and r.stderr == "galat-metu\n", f"{r.returncode} {r.stdout!r} {r.stderr!r}")

    # mesin_iki: saka cfg arsitektur target; 1 x86_64, 2 aarch64, 0 liya.
    _, asil = kompile(w, "mesin", "nulis mesin_iki()\n")
    priksa("kompile mesin_iki", asil.returncode == 0,
           asil.stdout + asil.stderr)
    if asil.returncode == 0:
        karep = {"x86_64": 1, "AMD64": 1, "aarch64": 2,
                 "arm64": 2}.get(platform.machine(), 0)
        r = subprocess.run([str(w / "mesin")], capture_output=True, text=True)
        priksa("mesin_iki mesin iki",
               r.returncode == 0 and r.stdout == f"{karep}\n",
               f"mesin {platform.machine()!r}, dikarepake {karep}, "
               f"entuk {r.stdout!r} {r.stderr!r}")
    galat(w, "mesin-iki-isian", "nulis mesin_iki(1)\n", "butuh 0 isian")

    galat(w, "jembar-ing-fungsi", '''
fungsi f() -> utuh:
    wadah x: utuh = 0
    mbalekake x
nulis f()
''', "mung oleh ing tataran ndhuwur")
    galat(w, "jembar-ing-yen", '''
yen bener:
    wadah x: utuh = 0
''', "mung oleh ing tataran ndhuwur")
    galat(w, "jembar-pecahan", "wadah x: pecahan = 1.5\n", "jinisinge kudu utuh")
    galat(w, "jembar-dhaptar-isi", "wadah x: dhaptar<utuh> = [1]\n", "jinisinge kudu utuh")
    galat(w, "jembar-dudu-literal", "wadah x: utuh = 1 + 2\n", "jinisinge kudu utuh")
    galat(w, "jembar-kliru-jinising", 'wadah x: utuh = "x"\n', "jinisinge kudu utuh")
    galat(w, "jembar-ganda", "wadah x: utuh = 0\nwadah x: utuh = 1\n",
          "ditegesi kaping pindho")
    galat(w, "jembar-tabrakan-fungsi", '''
wadah f: utuh = 0
fungsi f() -> utuh:
    mbalekake 1
''', "ditegesi kaping pindho")
    galat(w, "jembar-tanpa-jinising", "wadah x = 0\n", "dikarepake ':'")
    galat(w, "jembar-disilih", '''
wadah x: tulisan = "halo"
iki r = &x
nulis *r
''', "ora bisa disilih")
    galat(w, "jembar-owah-liwat-fungsi", '''
wadah x: utuh = 0
fungsi owahake(n: &owah utuh) -> utuh:
    mbalekake *n
nulis owahake(x)
''', "ora bisa disilih &owah")
    galat(w, "bawaan-pecahan", 'nulis aksara("halo", 1.5)\n', "ora dicampur dhewe")
    galat(w, "bawaan-isian-kurang", 'nulis potong_tulisan("halo", 1)\n',
          "butuh 3 isian")

    # Wiwit v0.29.0 jembar ing modul impor sah: global privat
    # modul-e dhewe, diakses liwat fungsi modul iku. Sing tetep
    # ditolak: `publik wadah` lan akses langsung `alias.jeneng`.
    (w / "modul.jowo").write_text('''
wadah kahanan: utuh = 0
fungsi f() -> utuh:
    kahanan = kahanan + 1
    mbalekake kahanan
''')
    _, asil = kompile(w, "jembar-modul-impor",
                      'nganggo "modul.jowo" dadi m\nnulis m.f(), m.f()\n')
    priksa("kompile jembar modul impor", asil.returncode == 0,
           asil.stdout + asil.stderr)
    if asil.returncode == 0:
        r = subprocess.run([str(w / "jembar-modul-impor")],
                           capture_output=True, text=True)
        priksa("jembar modul impor mlaku",
               r.returncode == 0 and r.stdout == "1 2\n",
               f"{r.returncode} {r.stdout!r} {r.stderr!r}")
    galat(w, "jembar-modul-alias",
          'nganggo "modul.jowo" dadi m\nnulis m.kahanan\n',
          "privat modul-e dhewe")
    (w / "modul-publik.jowo").write_text('''
publik wadah kahanan: utuh = 0
fungsi f() -> utuh:
    mbalekake kahanan
''')
    galat(w, "jembar-modul-publik",
          'nganggo "modul-publik.jowo" dadi m\nnulis m.f()\n',
          "ora oleh ing ngarep wadah")

    # 'jembar' kontekstual: API lawas gambar_swara.jembar (lebar) lan
    # variabel sing jenenge jembar ora oleh rusak.
    layang = w / "jembar-lawas.jowo"
    layang.write_text('''
nganggo gambar_swara
iki jembar = 5
jembar = jembar + 1
nulis jembar, gambar_swara.jembar("ora-ana.png")
''')
    # Dibuktikan dengan kompile backend asli; program tidak
    # dijalankan karena berkas gambarnya memang tidak ada.
    r = subprocess.run([str(JOWO), "--backend=asli", str(layang),
                        "-o", str(w / "jembar-lawas")],
                       capture_output=True, text=True)
    priksa("gambar_swara.jembar isih bisa", r.returncode == 0
           and (w / "jembar-lawas").is_file(),
           r.stdout[-500:] + r.stderr)

    print()
    if GAGAL:
        print(f"GAGAL {len(GAGAL)}: {', '.join(GAGAL)}")
        sys.exit(1)
    print("KABEH LULUS")


if __name__ == "__main__":
    main()
