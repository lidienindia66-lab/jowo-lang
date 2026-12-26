#!/usr/bin/env python3
"""E2E formatter `jowo rapikake` lan linter `jowo peling` v0.17.0.

Sing dipriksa:

- Rapikake: spasi lan mlebu baris persis ing program semrawut sing
  isine generik, cekelan, jinising fungsi, peta, literal wangun,
  silihan, unary, cocogake mawa penjaga, lan komentar; generik
  dibedakake saka tandha bandhing; komentar lan isi tulisan persis
  (kalebu '#' lan spasi ing njero tulisan); alias tembung kunci lawas
  ora ditulis ulang; tab/BOM/CRLF/baris kosong; kabeh .jowo ing
  uji/fixtures/contoh-lama/, ide-jowo/, lan uji/ format-kaping-pindho identik; tuladha wakil sing
  disemrawutake (tab, spasi buntut, baris kosong) sawise dirapikake
  isih lolos kompile kebak lan wetone padha karo asline; layang ora
  sah ditolak tanpa ditimpa (kalebu siji sing ala ing dhaptar akeh);
  --priksa metu 1, --cithak, stdin, symlink, idin lan wektu owahan.
- Peling: saben aturan J001-J010 ana tuladha sing kena lan sing ora
  kena, kalebu lingkup tenanan (bayangan, cekelan, cara, lokal sing
  menang saka alias impor), wujud layang:baris:kolom + kode, cara
  gawan metu 0 lan --kenceng metu 1, layang ora sah iku galat.

Lakokake: python3 uji/rapikake_peling_e2e.py
"""
import os
import re
import shutil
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


def mlaku(*argumen, mlebu=None, wadhah=None, env=None):
    return subprocess.run([str(JOWO), *map(str, argumen)], input=mlebu,
                          capture_output=True, text=True, cwd=wadhah, env=env)


class Uji:
    def __init__(self, w):
        self.w = w
        self.nomer = 0

    def seleh(self, sumber, jeneng=None):
        self.nomer += 1
        p = self.w / (jeneng or f"layang{self.nomer}.jowo")
        p.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(sumber, bytes):
            p.write_bytes(sumber)
        else:
            p.write_text(sumber)
        return p

    def cithak(self, sumber):
        return mlaku("rapikake", "--cithak", self.seleh(sumber))

    def rapi(self, jeneng, sumber, dikarepake):
        r = self.cithak(sumber)
        priksa(jeneng, r.returncode == 0 and r.stdout == dikarepake,
               f"dikarepake {dikarepake!r}, entuk kode={r.returncode} "
               f"{r.stdout!r} {r.stderr!r}")
        # Idempoten: asile dirapikake maneh ora owah.
        r2 = self.cithak(r.stdout)
        priksa(jeneng + " (idempoten)",
               r2.returncode == 0 and r2.stdout == r.stdout, repr(r2.stdout))

    def peling(self, sumber, *bendera):
        p = self.seleh(sumber)
        return p, mlaku("peling", *bendera, p)

    def kena(self, jeneng, sumber, kode, cacah=1):
        p, r = self.peling(sumber)
        ketemu = re.findall(rf"peling\[{kode}\]", r.stdout)
        priksa(jeneng, r.returncode == 0 and len(ketemu) == cacah
               and re.search(re.escape(str(p)) + r":\d+:\d+: peling\[", r.stdout),
               f"kode={r.returncode} weton={r.stdout + r.stderr!r}")
        return r

    def resik(self, jeneng, sumber):
        _, r = self.peling(sumber)
        priksa(jeneng, r.returncode == 0 and "peling[" not in r.stdout,
               f"kode={r.returncode} weton={r.stdout + r.stderr!r}")


def main():
    with tempfile.TemporaryDirectory() as t:
        w = Path(t)
        u = Uji(w)

        # ================= Rapikake: wujud persis =================
        u.rapi("rapi-program-semrawut", '''\
# sirah   komentar


wangun Wadhah < T > turunan BisaSalin , BisaPadha :
  isi : T
nglakoni < T > Wadhah < T > :
\tfungsi jupuk ( awake ) -> T :
\t\tmbalekake awake . isi   # buntut
fungsi etung ( d : & owah dhaptar < utuh > , x : utuh ) -> utuh :
  iki f = fungsi ( y : utuh ) -> utuh : y * 2
  iki g : fungsi ( utuh ) -> utuh = f
  iki w = Wadhah < utuh > { isi : 3 }
  iki p : peta < tulisan , utuh > = { "kopi" : 5000 }
  yen x < 10 lan ora ( x == 3 ) :
      mbalekake g ( w . jupuk ( ) ) + d [ 0 ] + p [ "kopi" ]
  mbalekake - x
iki d = [ 10 , 20 ]
nulis etung ( & owah d , 5 )
''', '''\
# sirah   komentar

wangun Wadhah<T> turunan BisaSalin, BisaPadha:
    isi: T

nglakoni<T> Wadhah<T>:
    fungsi jupuk(awake) -> T:
        mbalekake awake.isi  # buntut

fungsi etung(d: &owah dhaptar<utuh>, x: utuh) -> utuh:
    iki f = fungsi (y: utuh) -> utuh: y * 2
    iki g: fungsi(utuh) -> utuh = f
    iki w = Wadhah<utuh> { isi: 3 }
    iki p: peta<tulisan, utuh> = {"kopi": 5000}
    yen x < 10 lan ora (x == 3):
        mbalekake g(w.jupuk()) + d[0] + p["kopi"]
    mbalekake -x
iki d = [10, 20]
nulis etung(&owah d, 5)
''')

        # Generik dudu bandhingan, bandhingan dudu generik.
        u.rapi("rapi-generik-lawan-bandhing", '''\
fungsi f<T:Sumber<Asil = utuh> lan BisaUrut>(x:T,d:dhaptar<dhaptar<utuh>>)->utuh:
    iki a=w.ganti<utuh>(9)
    yen x<b>c lan f2(a<b,c>d):
        mbalekake a
    mbalekake d[0][0]
''', '''\
fungsi f<T: Sumber<Asil=utuh> lan BisaUrut>(x: T, d: dhaptar<dhaptar<utuh>>) -> utuh:
    iki a = w.ganti<utuh>(9)
    yen x < b > c lan f2(a < b, c > d):
        mbalekake a
    mbalekake d[0][0]
''')

        u.rapi("rapi-cekelan-kosong-lawan-jinising", '''\
fungsi gawe()->fungsi()->utuh:
    mbalekake fungsi()->utuh:7
iki f:fungsi()->utuh=gawe()
iki g=fungsi()->utuh:
    mbalekake 8
''', '''\
fungsi gawe() -> fungsi() -> utuh:
    mbalekake fungsi () -> utuh: 7
iki f: fungsi() -> utuh = gawe()
iki g = fungsi () -> utuh:
    mbalekake 8
''')

        u.rapi("rapi-cocogake-gandhengan-coba", '''\
bebarengan fungsi mlaku ( ) -> utuh :
    iki ( a , b ) = ( 1 , 2 )
    iki n = ngenteni gaweyan ( ) ?
    cocogake a :
        - 1 : nulis "a"
        Gagal ( e ) yen dawa ( e ) > 3 : nulis e
        _ : nulis b , n
    mbalekake a
''', '''\
bebarengan fungsi mlaku() -> utuh:
    iki (a, b) = (1, 2)
    iki n = ngenteni gaweyan()?
    cocogake a:
        -1: nulis "a"
        Gagal(e) yen dawa(e) > 3: nulis e
        _: nulis b, n
    mbalekake a
''')

        # Komentar lan tulisan persis: '#' lan spasi ing njero tulisan,
        # lolos aksara, spasi njero komentar, komentar nempel fungsi.
        u.rapi("rapi-komentar-tulisan-persis",
               'nulis   "# dudu  komentar \\n \\"x\\"  " , 1   # cathetan   dawa\n'
               'iki x=1\n'
               '# duweke f\n'
               'fungsi f()->utuh:\n'
               '    # ing njero\n'
               '    mbalekake x\n',
               'nulis "# dudu  komentar \\n \\"x\\"  ", 1  # cathetan   dawa\n'
               'iki x = 1\n'
               '\n'
               '# duweke f\n'
               'fungsi f() -> utuh:\n'
               '    # ing njero\n'
               '    mbalekake x\n')

        # Alias lawas lan angka ora ditulis ulang.
        u.rapi("rapi-alias-lawas", '''\
struktur Wong:
    jeneng:tulisan
fungsi f(x:&mut utuh)->utuh:
    balekake *x+9007199254740993
tulis f(&mut y),1.50
''', '''\
struktur Wong:
    jeneng: tulisan

fungsi f(x: &mut utuh) -> utuh:
    balekake *x + 9007199254740993
tulis f(&mut y), 1.50
''')

        # Mlebu baris aneh nanging sah: tataran saka lexer, komentar
        # ngetutake tumpukan sakubenge.
        u.rapi("rapi-mlebu-aneh", '''\
fungsi f(x: utuh) -> utuh:
  yen x > 0:
       # jero
       mbalekake 1
  # bali
  mbalekake 0
''', '''\
fungsi f(x: utuh) -> utuh:
    yen x > 0:
        # jero
        mbalekake 1
    # bali
    mbalekake 0
''')

        u.rapi("rapi-pinggir", '''\
wadah cacah:utuh=0
watak Tandha
wangun Wong:
    biji:utuh
nglakoni Tandha kanggo Wong
fungsi f(t:(utuh,tulisan),m:&utuh)->utuh:
    iki a=Wong{}
    iki b:peta<tulisan,utuh> = {}
    iki c=(1,2,)
    kanggo x ing d:
        nulis x,t.0,---1,2**m,ora ora bener
    yen bener:
        mbalekake 1
    liyane:
        mbalekake 0
iki aksaraé=1
nulis aksaraé
''', '''\
wadah cacah: utuh = 0

watak Tandha

wangun Wong:
    biji: utuh

nglakoni Tandha kanggo Wong

fungsi f(t: (utuh, tulisan), m: &utuh) -> utuh:
    iki a = Wong {}
    iki b: peta<tulisan, utuh> = {}
    iki c = (1, 2,)
    kanggo x ing d:
        nulis x, t.0, ---1, 2 * *m, ora ora bener
    yen bener:
        mbalekake 1
    liyane:
        mbalekake 0
iki aksaraé = 1
nulis aksaraé
''')

        u.rapi("rapi-kosong", "\n\n   \n", "")
        u.rapi("rapi-komentar-wae", "\n# siji\n\n\n# loro", "# siji\n\n# loro\n")
        # BOM + CRLF + tanpa baris anyar pungkasan.
        p = u.seleh(b'\xef\xbb\xbfiki x=1\r\nnulis x  ')
        r = mlaku("rapikake", "--cithak", p)
        priksa("rapi-bom-crlf", r.returncode == 0 and r.stdout == "iki x = 1\nnulis x\n",
               repr(r.stdout + r.stderr))
        # Baris dawa ora dipecah (ora ana sambungan baris ing basa iki).
        dawa = 'nulis "' + "x" * 300 + '"\n'
        u.rapi("rapi-baris-dawa-tetep", dawa, dawa)

        # ================= Rapikake: prentah =================
        semrawut = "iki x=1\nnulis x\n"
        p = u.seleh(semrawut)
        r = mlaku("rapikake", "--priksa", p)
        priksa("priksa-durung-rapi-metu-1", r.returncode == 1
               and f"durung rapi: {p}" in r.stdout and p.read_text() == semrawut,
               f"{r.returncode} {r.stdout!r}")
        r = mlaku("rapikake", "--cithak", p)
        priksa("cithak-ora-nimpa", r.returncode == 0 and r.stdout == "iki x = 1\nnulis x\n"
               and p.read_text() == semrawut)
        p.chmod(0o640)
        r = mlaku("rapikake", p, p)  # layang padha kaping pindho mung sepisan
        priksa("rapikake-ing-papan", r.returncode == 0
               and p.read_text() == "iki x = 1\nnulis x\n"
               and r.stdout.count("wis dirapikake") == 1, r.stdout + r.stderr)
        priksa("rapikake-idin-dijaga", (p.stat().st_mode & 0o777) == 0o640)
        os.utime(p, (1000000000, 1000000000))
        r = mlaku("rapikake", p)
        priksa("rapikake-wis-rapi-ora-ditulis", r.returncode == 0 and r.stdout == ""
               and int(p.stat().st_mtime) == 1000000000)
        priksa("priksa-rapi-metu-0", mlaku("rapikake", "--priksa", p).returncode == 0)

        # Ora sah: ditolak, ora ditimpa, panggonan cetha; ing dhaptar
        # akeh, sing apik uga ora ditulis.
        ala = u.seleh("fungsi f(:\n    mbalekake 1\n")
        r = mlaku("rapikake", ala)
        priksa("rapikake-ora-sah-ditolak", r.returncode != 0
               and ala.read_text().startswith("fungsi f(:")
               and re.search(re.escape(str(ala)) + r":\d+:\d+:", r.stderr),
               r.stdout + r.stderr)
        apik = u.seleh(semrawut)
        r = mlaku("rapikake", apik, ala)
        priksa("rapikake-akeh-siji-ala-ora-ana-sing-ditulis",
               r.returncode != 0 and apik.read_text() == semrawut, r.stdout + r.stderr)
        # Tembung kunci lawas v0.15 uga galat parser, dudu dirapikake.
        lawas = u.seleh("ayo x = 1\n")
        r = mlaku("rapikake", lawas)
        priksa("rapikake-tembung-lawas-ditolak", r.returncode != 0
               and lawas.read_text() == "ayo x = 1\n" and "iki" in r.stderr,
               r.stdout + r.stderr)

        r = mlaku("rapikake", "-", mlebu=semrawut)
        priksa("rapikake-stdin", r.returncode == 0 and r.stdout == "iki x = 1\nnulis x\n")
        priksa("rapikake-stdin-priksa",
               mlaku("rapikake", "--priksa", "-", mlebu=semrawut).returncode == 1)
        # Symlink ditututi, link-e tetep link.
        sasaran = u.seleh(semrawut)
        link = w / "link.jowo"
        link.symlink_to(sasaran)
        r = mlaku("rapikake", link)
        priksa("rapikake-symlink", r.returncode == 0 and link.is_symlink()
               and sasaran.read_text() == "iki x = 1\nnulis x\n", r.stdout + r.stderr)
        for jeneng, argumen in [
                ("rapikake-tanpa-layang", ["rapikake"]),
                ("rapikake-pilihan-ora-dikenal", ["rapikake", "--acak", str(p)]),
                ("rapikake-priksa-cithak", ["rapikake", "--priksa", "--cithak", str(p)]),
                ("rapikake-cithak-akeh", ["rapikake", "--cithak", str(p), str(apik)]),
                ("rapikake-dudu-jowo", ["rapikake", str(u.seleh("iki x = 1\n", "cathetan.txt"))]),
                ("rapikake-ora-ana", ["rapikake", str(w / "ilang.jowo")]),
                ("peling-tanpa-layang", ["peling"]),
                ("peling-pilihan-ora-dikenal", ["peling", "--acak", str(p)])]:
            r = mlaku(*argumen)
            priksa(jeneng, r.returncode != 0 and r.stderr.startswith("jowo: "),
                   f"{r.returncode} {r.stdout + r.stderr!r}")
        priksa("bantuan-rapikake", "--priksa" in mlaku("rapikake", "--help").stdout)
        priksa("bantuan-peling", "J010" in mlaku("peling", "--help").stdout)
        bantuan = mlaku("--help").stdout
        priksa("bantuan-utama", "jowo rapikake" in bantuan and "jowo peling" in bantuan)
        # Layang jenenge rapikake.jowo/peling.jowo tetep layang.
        for jeneng in ("rapikake", "peling"):
            (w / f"{jeneng}.jowo").write_text(f'nulis "{jeneng} layang"\n')
            r = mlaku(f"{jeneng}.jowo", wadhah=w,
                      env=dict(os.environ, JOWO_CACHE=str(w / "cache")))
            priksa(f"layang-{jeneng}-jowo", r.returncode == 0
                   and r.stdout == f"{jeneng} layang\n", r.stdout + r.stderr)

        # ============ Rapikake: kabeh tuladha + kompile ============
        tuladha = sorted((OYOD / "uji/fixtures/contoh-lama").rglob("*.jowo")) \
            + sorted((OYOD / "ide-jowo").rglob("*.jowo")) \
            + sorted((OYOD / "uji").glob("*.jowo"))
        gagal = []
        wis_rapi = 0
        for layang in tuladha:
            r = mlaku("rapikake", "--cithak", layang)
            if r.returncode != 0:
                gagal.append(f"{layang}: {r.stderr}")
                continue
            wis_rapi += r.stdout == layang.read_text()
            salinan = u.seleh(r.stdout)
            r2 = mlaku("rapikake", "--priksa", salinan)
            if r2.returncode != 0:
                gagal.append(f"{layang}: ora idempoten {r2.stdout}")
        priksa(f"tuladha-kabeh-idempoten ({len(tuladha)} layang, "
               f"{wis_rapi} wis rapi kaya asline)", not gagal, "; ".join(gagal))

        def semrawutake(teks):
            # Tab kanggo saben tataran, spasi buntut, baris kosong
            # tikel, sirah/pungkasan reged. Sintakse tetep sah persis.
            metu = ["", "", ""]
            for baris in teks.splitlines():
                if not baris.strip():
                    metu += ["", "", ""]
                    continue
                mlebu = len(baris) - len(baris.lstrip(" "))
                metu.append("\t" * (mlebu // 4) + " " * (mlebu % 4)
                            + baris.lstrip(" ") + "   ")
            return "\n".join(metu)

        # Wakil: fondasi, impor+cekelan+watak, generic/trait,
        # ulir/async. Asli lawan semrawut-banjur-dirapikake kudu
        # kompile kebak lan wetone padha.
        wakil = [("fondasi", OYOD / "uji/fixtures/contoh-lama/fondasi.jowo", "fondasi.jowo"),
                 ("laporan_biji", OYOD / "uji/fixtures/contoh-lama/laporan_biji", "utama.jowo"),
                 ("umum_watak", OYOD / "uji/fixtures/contoh-lama/umum_watak", "utama.jowo"),
                 ("pangolah_laporan", OYOD / "uji/fixtures/contoh-lama/pangolah_laporan", "utama.jowo")]
        for jeneng, sumber, utama in wakil:
            weton = []
            for sisih in ("asli", "rapi"):
                wadhah = w / f"wakil-{jeneng}-{sisih}"
                if sumber.is_dir():
                    shutil.copytree(sumber, wadhah)
                else:
                    wadhah.mkdir(parents=True)
                    shutil.copy(sumber, wadhah / sumber.name)
                if sisih == "rapi":
                    layang = sorted(wadhah.rglob("*.jowo"))
                    for x in layang:
                        x.write_text(semrawutake(x.read_text()))
                    r = mlaku("rapikake", *layang)
                    if r.returncode != 0:
                        weton.append(f"rapikake gagal: {r.stdout + r.stderr}")
                        continue
                r = mlaku(wadhah / utama, "-o", wadhah / "bin")
                if r.returncode != 0:
                    weton.append(f"kompile gagal: {r.stdout + r.stderr}")
                    continue
                r = subprocess.run([str(wadhah / "bin")], capture_output=True, text=True)
                weton.append((r.returncode, r.stdout))
            priksa(f"wakil-{jeneng}-kompile-lan-weton-padha",
                   len(weton) == 2 and weton[0] == weton[1]
                   and isinstance(weton[0], tuple) and weton[0][0] == 0,
                   repr(weton)[:600])

        # ================= Peling: aturan =================
        u.kena("J001-sawise-mbalekake", '''\
fungsi f() -> utuh:
    mbalekake 1
    nulis "ora kejangkau"
    nulis "iki uga, nanging mung sepisan dipelingi"
''', "J001")
        u.kena("J001-tataran-ndhuwur", "mbalekake\nnulis 1\n", "J001")
        u.resik("J001-yen-banjur-kode", '''\
fungsi f(x: utuh) -> utuh:
    yen x > 0:
        mbalekake 1
    mbalekake 0
''')

        u.kena("J002-ora-diwaca", '''\
fungsi f() -> utuh:
    iki nganggur = 1
    mbalekake 0
''', "J002")
        u.kena("J002-nulis-wae-dudu-maca", '''\
fungsi f() -> utuh:
    iki x = 1
    x = 2
    mbalekake 0
''', "J002")
        u.kena("J002-gandhengan", '''\
fungsi f() -> utuh:
    iki (a, b) = (1, 2)
    mbalekake a
''', "J002")
        r = u.kena("J002-bayangan-ora-diitung", '''\
fungsi f(x: utuh) -> utuh:
    iki a = 1
    yen x > 0:
        iki a = 2
        nulis a
    mbalekake x
''', "J002")
        priksa("J002-bayangan-nuduhake-sing-njaba", ":2:5: peling[J002]" in r.stdout,
               r.stdout)
        u.kena("J002-iki-maneh", '''\
fungsi f() -> utuh:
    iki a = 1
    iki a = 2
    mbalekake a
''', "J002")
        u.resik("J002-cekelan-panggilan-cara", '''\
fungsi f(u: Wong) -> utuh:
    iki x = 1
    iki g = fungsi (y: utuh) -> utuh: x + y
    u.cara()
    mbalekake g(1)
''')
        u.resik("J002-perangan-ditulis", '''\
fungsi f() -> utuh:
    iki u = Wong { biji: 1 }
    u.biji = 2
    mbalekake 0
''')
        u.resik("J002-garis-ngisor-ndhuwur-parameter-puteran-pola", '''\
iki JAM = 8
fungsi f(nganggur: utuh, k: asil<utuh, tulisan>) -> utuh:
    iki _efek = nglakoni_sisih()
    kanggo i ing 1 nganti 3:
        nulis "maneh"
    cocogake k:
        Kasil(n): nulis "ok"
        Kliru(e): nulis "ala"
    mbalekake 0
''')

        u.kena("J003-impor-nganggur", 'nganggo data\nnulis 1\n', "J003")
        u.kena("J003-lokal-mbayangi-alias", '''\
nganggo data
fungsi f() -> utuh:
    iki data = 1
    mbalekake data
''', "J003")
        u.resik("J003-dienggo-panggilan", 'nganggo data\nnulis data.waca_csv("x.csv")\n')
        u.resik("J003-dienggo-jinising", '''\
nganggo "alat.jowo" dadi alat
fungsi f(x: dhaptar<alat.Wong>) -> utuh:
    mbalekake 1
''')
        u.resik("J003-dienggo-tetepan-lan-wangun", '''\
nganggo "alat.jowo" dadi alat
nulis alat.JAM
iki u = alat.Wong { jeneng: "Arin" }
''')
        u.resik("J003-dienggo-nglakoni-lan-wates", '''\
nganggo "alat.jowo" dadi alat
nglakoni alat.Ringkes kanggo Wong:
    fungsi ringkesan(awake) -> tulisan:
        mbalekake "x"
fungsi f<T: alat.Ringkes>(x: T) -> utuh:
    mbalekake 1
''')

        u.kena("J004-bandhing-awake", '''\
fungsi f(x: utuh, u: Wong) -> bolean:
    mbalekake x == x lan u.biji < u.biji
''', "J004", cacah=2)
        u.resik("J004-panggilan-lan-indeks-ekspresi", '''\
fungsi f(d: dhaptar<utuh>, i: utuh) -> bolean:
    mbalekake g() == g() lan d[i] == d[i] lan i == 3
''')

        u.kena("J005-tetepan-awake", '''\
fungsi f(x: utuh, d: dhaptar<utuh>) -> utuh:
    x = x
    d[0] = d[0]
    mbalekake x
''', "J005", cacah=2)
        u.resik("J005-owah-tenan", '''\
fungsi f(x: utuh) -> utuh:
    x = x + 1
    mbalekake x
''')

        u.kena("J006-yen-bener", "yen bener:\n    nulis 1\n", "J006")
        u.kena("J006-nalika-salah", "nalika salah:\n    nulis 1\n", "J006")
        u.resik("J006-nalika-bener-server", "nalika bener:\n    nulis 1\n")

        u.kena("J007-kanggo-kosong", "kanggo i ing 5 nganti 1:\n    nulis i\n", "J007")
        u.resik("J007-inklusif-lan-variabel", '''\
kanggo i ing 3 nganti 3:
    nulis i
kanggo j ing wiwit nganti pungkasan:
    nulis j
''')

        u.kena("J008-pola-ganda", '''\
cocogake x:
    1: nulis "a"
    1: nulis "b"
    _: nulis "c"
''', "J008")
        u.kena("J008-varian-ganda", '''\
cocogake k:
    Kasil(n): nulis n
    Kasil(m): nulis m
    Kliru(e): nulis e
''', "J008")
        u.kena("J008-sawise-garis-ngisor", '''\
cocogake x:
    _: nulis "kabeh"
    1: nulis "ora tau"
''', "J008")
        u.resik("J008-penjaga-ora-nutup", '''\
cocogake k:
    Gagal(e) yen dawa(e) > 3: nulis e
    Gagal(e): nulis e
    _: nulis "liya"
''')

        def fungsi_dawa(cacah_baris):
            awak = ["    nulis 1"] * (cacah_baris - 2)
            return "\n".join(["fungsi dawa() -> utuh:"] + awak
                             + ["    mbalekake 0"]) + "\n"
        u.kena("J009-kedawan", fungsi_dawa(101), "J009")
        u.resik("J009-persis-wates", fungsi_dawa(100))

        r = u.kena("J010-todo-fixme",
                   "# TODO: rampungake\niki x = 1  # FIXME mengko\nnulis x\n",
                   "J010", cacah=2)
        priksa("J010-kolom-persis", ":1:3: peling[J010]" in r.stdout, r.stdout)
        u.resik("J010-tulisan-lan-tembung-liya",
                '# todo cilik, TODOS dudu\nnulis "TODO FIXME"\n')

        # ================= Peling: prentah =================
        ala_peling = u.seleh("# TODO: x\nnulis 1\n")
        priksa("peling-gawan-metu-0", mlaku("peling", ala_peling).returncode == 0)
        priksa("peling-kenceng-metu-1",
               mlaku("peling", "--kenceng", ala_peling).returncode == 1)
        resik = u.seleh("nulis 1\n")
        r = mlaku("peling", "--kenceng", resik)
        priksa("peling-resik", r.returncode == 0 and "ora ana peling" in r.stdout,
               r.stdout + r.stderr)
        r = mlaku("peling", resik, ala_peling, ala_peling)
        priksa("peling-akeh-layang-sepisan", r.returncode == 0
               and r.stdout.count("peling[J010]") == 1, r.stdout)
        r = mlaku("peling", "-", mlebu="# FIXME\nnulis 1\n")
        priksa("peling-stdin", r.returncode == 0
               and "<stdin>:1:3: peling[J010]" in r.stdout, r.stdout + r.stderr)
        ora_sah = u.seleh("fungsi f(:\n    mbalekake 1\n")
        r = mlaku("peling", ala_peling, ora_sah)
        priksa("peling-ora-sah-galat-tanpa-weton-setengah",
               r.returncode != 0 and "peling[" not in r.stdout
               and re.search(re.escape(str(ora_sah)) + r":\d+:\d+:", r.stderr),
               r.stdout + r.stderr)
        # Kabeh tuladha bisa dipriksa tanpa ambruk; peling sing ana
        # (saiki J002 efek ing bebarengan/layanan_aman) dudu galat.
        r = mlaku("peling", *tuladha)
        priksa("peling-tuladha-kabeh", r.returncode == 0 and r.stderr == "",
               r.stderr[:400])
        print("   peling tuladha: "
              + (", ".join(re.findall(r"peling\[(J\d+)\]", r.stdout)) or "ora ana"))

    print(f"\nrapikake_peling: {CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL: " + ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
