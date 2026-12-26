#!/usr/bin/env python3
"""E2E drop Pungkasan + mutasi interior Jowo v0.17.0.

Sing dibuktekake:
- Watak bawaan Pungkasan (fungsi pungkasan(&owah awake)) mung
  kanggo wangun/pamilih pangguna; pungkasi(x) mindhah lan
  nglakokake hook saiki iku. Urutan: hook dhisik, banjur
  perangan/muatan kosok baline fungsi; lokal kosok baline
  fungsi/lingkup; temporer sawise pranyatan; return/?/
  cabang/puteran/partial-move.
- Jinising ana Pungkasan/interior ora BisaSalin: salinan(),
  tangkapan snapshot, maca perangan/indeks sing nyalin, lan
  pindhah perangan metu saka jinising ber-Pungkasan ditolak
  cetha, ora tau clone meneng-meneng.
- Interior aman backend asli: kothak<T> Cell hanya skalar
  Copy, owah_njero<T> RefCell lewat karo_*, kunci_waca<T>
  RwLock lewat karo_*_kunci, tandha_atom AtomicBool, CAS
  ganti_yen_atom/ganti_yen_tandha_atom. Semantiknya satu ulir
  (tanpa klaim antar-ulir; ulir sungguhan dihapus berlabel
  migrasi async inti sejak v0.34.0). Tidak ada guard
  berlifetime/UnsafeCell yang diekspos; masuk lagi (reentry)
  owah_njero/kunci_waca trap jelas bahasa Jawa.
- BisaKirim/BisaBareng interior: kothak/owah_njero ora
  BisaBareng, BisaKirim yen isine; kunci_waca loro-lorone yen
  isine; tandha_atom loro-lorone.
- Trap backend asli (kode 101) tidak menjalankan Pungkasan
  (seperti abort); itu semantik tunggal sejak v0.34.0.
- Siklus refcount ora dijanji dipungkasi; ringkih<T> durung
  ana (celah sing dilaporake, dudu klaim).

Jalankan: python3 uji/drop_interior_e2e.py
Binari utama dari JOWO_BIN/JOWO atau asil/jowo (bootstrap).
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
NGAREP = os.environ.get("JOWO_NGAREP")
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
        self.n = 0

    def _tulis(self, sumber):
        self.n += 1
        p = self.w / f"kasus{self.n}.jowo"
        p.write_text(sumber)
        return p

    def mlaku(self, jeneng, sumber, dikarepake, backend="asli"):
        p = self._tulis(sumber)
        binari = self.w / f"bin{self.n}-{backend}"
        flag = [] if backend == "bawaan" else ["--backend=asli"]
        r = subprocess.run(
            [str(JOWO), *flag, str(p), "-o", str(binari)],
            capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            priksa(f"{jeneng}-{backend}", False, r.stdout + r.stderr)
            return
        r = subprocess.run([str(binari)], capture_output=True, text=True,
                           timeout=60)
        priksa(f"{jeneng}-{backend}",
               r.returncode == 0 and r.stdout == dikarepake,
               f"dikarepake {dikarepake!r}, entuk {r.stdout!r} {r.stderr!r}")

    def mlaku_loro(self, jeneng, sumber, dikarepake):
        # Dua jalur backend asli: --backend=asli dan bawaan.
        self.mlaku(jeneng, sumber, dikarepake, "asli")
        self.mlaku(jeneng, sumber, dikarepake, "bawaan")

    def mlaku_gagal(self, jeneng, sumber, bageyan, backend="asli"):
        p = self._tulis(sumber)
        binari = self.w / f"bin{self.n}-{backend}"
        flag = [] if backend == "bawaan" else ["--backend=asli"]
        r = subprocess.run(
            [str(JOWO), *flag, str(p), "-o", str(binari)],
            capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            priksa(f"{jeneng}-{backend}", False, r.stdout + r.stderr)
            return None
        r = subprocess.run([str(binari)], capture_output=True, text=True,
                           timeout=60)
        priksa(f"{jeneng}-{backend}",
               r.returncode != 0 and bageyan in (r.stdout + r.stderr),
               f"kode {r.returncode}, weton {r.stdout!r} {r.stderr!r}")
        return r

    def hansip(self, jeneng, sumber, oleh, bageyan=None):
        p = self._tulis(sumber)
        r = subprocess.run([str(JOWO), "hansip", str(p)],
                           capture_output=True, text=True, timeout=120)
        weton = r.stdout + r.stderr
        ok = (r.returncode == 0) == oleh
        if bageyan:
            ok = ok and bageyan in weton
        priksa(jeneng, ok, weton[:800])
        if NGAREP:
            r2 = subprocess.run([NGAREP, "priksa", str(p)],
                                capture_output=True, text=True, timeout=120)
            priksa(jeneng + "-ngarep", (r2.returncode == 0) == oleh,
                   (r2.stdout + r2.stderr)[:800])
        return weton


BERKAS = """\
wangun Berkas:
    jeneng: tulisan

nglakoni Pungkasan kanggo Berkas:
    fungsi pungkasan(&owah awake):
        nulis "tutup", awake.jeneng

"""

LOKAL = BERKAS + """\
iki a = Berkas { jeneng: "siji" }
iki b = Berkas { jeneng: "loro" }
nulis "mlaku"
pungkasi(b)
nulis "wis pungkasi b"
"""

PERANGAN = BERKAS + """\
wangun Wadhah:
    siji: Berkas
    loro: Berkas

nglakoni Pungkasan kanggo Wadhah:
    fungsi pungkasan(&owah awake):
        nulis "wadhah rampung"

iki w = Wadhah { siji: Berkas { jeneng: "siji" }, loro: Berkas { jeneng: "loro" } }
nulis "mlaku"
"""

DHAPTAR = BERKAS + """\
iki d = [Berkas { jeneng: "d1" }, Berkas { jeneng: "d2" }]
kanggo b ing d:
    nulis "ing", b.jeneng
nulis "rampung"
"""

BALEN_TAKON = BERKAS + """\
fungsi gawe() -> asil<Berkas, tulisan>:
    mbalekake Kasil(Berkas { jeneng: "asil" })

fungsi nganggo_berkas() -> asil<utuh, tulisan>:
    iki b = gawe()?
    nulis "nganggo", b.jeneng
    mbalekake Kasil(1)

iki r = nganggo_berkas()
nulis "rampung"
"""

CABANG_PUTERAN = BERKAS + """\
yen bener:
    iki a = Berkas { jeneng: "cabang" }
    nulis "ing cabang"
liyane:
    iki b = Berkas { jeneng: "ora" }
nulis "sawise cabang"
kanggo i ing 0 nganti 2:
    iki c = Berkas { jeneng: "puter" }
    nulis "puteran", i
nulis "rampung"
"""

TEMPORER = BERKAS + """\
fungsi gawe() -> Berkas:
    mbalekake Berkas { jeneng: "sawetara" }

pungkasi(gawe())
nulis "rampung"
"""

PARTIAL = BERKAS + """\
iki (b, n) = (Berkas { jeneng: "siji" }, 7)
nulis b.jeneng, n
"""

INTERIOR = BERKAS + """\
iki k = gawe_kothak(1)
pasang_kothak(k, 41)
nulis waca_kothak(k) + 1
nulis ganti_kothak(k, 5)
nulis jupuk_kothak(k)
nulis waca_kothak(k)
iki o = gawe_owah_njero(10)
nulis karo_owah_njero(o, fungsi (r: &owah utuh) -> utuh:
    *r = *r + 5
    mbalekake *r
)
nulis karo_waca_owah_njero(o, fungsi (r: &utuh) -> utuh: *r * 2)
iki kunci = gawe_kunci_waca(5)
nulis karo_waca_kunci(kunci, fungsi (x: &utuh) -> utuh: *x)
nulis karo_owah_kunci(kunci, fungsi (x: &owah utuh) -> utuh:
    *x = *x + 1
    mbalekake *x
)
iki tandha = gawe_tandha_atom(salah)
nulis waca_tandha_atom(tandha)
nulis ganti_tandha_atom(tandha, bener)
cocogake ganti_yen_tandha_atom(tandha, bener, salah):
    Kasil(v):
        nulis "tandha cas", v
    Kliru(v):
        nulis "tandha gagal", v
iki atom = gawe_atom(10)
cocogake ganti_yen_atom(atom, 10, 20):
    Kasil(n):
        nulis "cas", n
    Kliru(n):
        nulis "gagal", n
cocogake ganti_yen_atom(atom, 10, 30):
    Kasil(n):
        nulis "cas", n
    Kliru(n):
        nulis "gagal", n
nulis "rampung"
"""

OWAH_ISI_ANA = BERKAS + """\
iki o = gawe_owah_njero(Berkas { jeneng: "lawas" })
karo_owah_njero(o, fungsi (r: &owah Berkas) -> kosong:
    r.jeneng = "anyar"
)
nulis "mlaku"
"""

GENERIK = BERKAS + """\
fungsi pungkasi_siji<T: Pungkasan>(x: T) -> kosong:
    pungkasi(x)

pungkasi_siji(Berkas { jeneng: "umum" })
nulis "rampung"
"""

CEKELAN = BERKAS + """\
iki a = Berkas { jeneng: "cekelan" }
iki f = fungsi nyekel(pindhah a) () -> tulisan: a.jeneng
nulis f()
nulis "rampung"
"""

PETA_ASIL = BERKAS + """\
iki m: peta<tulisan, Berkas> = {}
lebokake(m, "k", Berkas { jeneng: "peta" })
nulis "mlaku"
busak(m, "k")
nulis "wis busak"
iki a: asil<Berkas, tulisan> = Kasil(Berkas { jeneng: "asil" })
cocogake a:
    Kasil(b):
        nulis "ing", b.jeneng
    Kliru(e):
        nulis e
nulis "rampung"
"""

REENTRY = """\
iki o = gawe_owah_njero(1)
nulis karo_owah_njero(o, fungsi nyekel(&o) (r: &owah utuh) -> utuh:
    mbalekake karo_owah_njero(o, fungsi (s: &owah utuh) -> utuh: *s)
)
"""

TRAP = BERKAS + """\
iki a = Berkas { jeneng: "trap" }
iki x = 1 / 0
nulis x
"""


def main():
    with tempfile.TemporaryDirectory(prefix="drop-interior-") as td:
        u = Uji(Path(td))

        u.mlaku_loro("lokal-pungkasi", LOKAL,
                     "mlaku\ntutup loro\nwis pungkasi b\ntutup siji\n")
        u.mlaku_loro("perangan-kosok-baline", PERANGAN,
                     "mlaku\nwadhah rampung\ntutup loro\ntutup siji\n")
        u.mlaku_loro("dhaptar-kanggo-saben", DHAPTAR,
                     "ing d1\ntutup d1\ning d2\ntutup d2\nrampung\n")
        u.mlaku_loro("balen-takon", BALEN_TAKON,
                     "nganggo asil\ntutup asil\nrampung\n")
        u.mlaku_loro("cabang-puteran", CABANG_PUTERAN,
                     "ing cabang\ntutup cabang\nsawise cabang\n"
                     "puteran 0\ntutup puter\nputeran 1\ntutup puter\n"
                     "puteran 2\ntutup puter\nrampung\n")
        u.mlaku_loro("temporer-pungkasi", TEMPORER,
                     "tutup sawetara\nrampung\n")
        u.mlaku_loro("partial-move", PARTIAL, "siji 7\ntutup siji\n")
        u.mlaku_loro("interior-atom-cas", INTERIOR,
                     "42\n41\n5\n0\n15\n30\n5\n6\nfalse\nfalse\n"
                     "tandha cas false\ncas 20\ngagal 20\nrampung\n")
        u.mlaku_loro("owah-njero-isi-ana", OWAH_ISI_ANA,
                     "mlaku\ntutup anyar\n")
        u.mlaku_loro("generik-pungkasan", GENERIK,
                     "tutup umum\nrampung\n")
        u.mlaku_loro("cekelan-pindhah-ana", CEKELAN,
                     "cekelan\nrampung\ntutup cekelan\n")
        u.mlaku_loro("peta-asil-ana", PETA_ASIL,
                     "mlaku\ntutup peta\nwis busak\ning asil\n"
                     "tutup asil\nrampung\n")

        # Reentry: trap backend asli yang jelas bahasa Jawa, di
        # kedua jalur (--backend=asli dan bawaan).
        u.mlaku_gagal("reentry-owah", REENTRY, "disilih maneh", "asli")
        u.mlaku_gagal("reentry-owah", REENTRY, "disilih maneh", "bawaan")

        # Trap backend asli tidak menjalankan hook (seperti abort).
        r = u.mlaku_gagal("trap-asli", TRAP, "", "asli")
        if r is not None:
            priksa("trap-asli-hook-ora-mlaku",
                   "tutup trap" not in r.stdout, r.stdout)

        # Hansip nolak.
        u.hansip("salinan-ana-ditolak", BERKAS + """\
iki a = Berkas { jeneng: "siji" }
iki b = salinan(a)
nulis b.jeneng
""", False, "Pungkasan")
        u.hansip("pindhah-perangan-ditolak", BERKAS + """\
wangun Wadhah:
    a: Berkas

nglakoni Pungkasan kanggo Wadhah:
    fungsi pungkasan(&owah awake):
        nulis "wadhah"

iki w = Wadhah { a: Berkas { jeneng: "siji" } }
iki b = pindhah(w.a)
nulis b.jeneng
""", False)
        u.hansip("snapshot-ana-ditolak", BERKAS + """\
iki a = Berkas { jeneng: "siji" }
iki f = fungsi () -> tulisan: a.jeneng
nulis f()
""", False)
        u.hansip("maca-indeks-ana-ditolak", BERKAS + """\
iki d = [Berkas { jeneng: "d1" }]
iki e = d[0]
nulis e.jeneng
""", False)
        u.hansip("kothak-heap-ditolak", """\
iki k: kothak<tulisan> = gawe_kothak("teks")
nulis waca_kothak(k)
""", False, "owah_njero")
        u.hansip("sawise-pungkasi-ditolak", BERKAS + """\
iki a = Berkas { jeneng: "siji" }
pungkasi(a)
nulis a.jeneng
""", False)
        u.hansip("timbali-pungkasan-ditolak", BERKAS + """\
iki a = Berkas { jeneng: "siji" }
a.pungkasan()
""", False, "pungkasi")
        u.hansip("dinamis-pungkasan-ditolak", BERKAS + """\
iki d: dinamis<Pungkasan> = dinamis<Pungkasan>(Berkas { jeneng: "siji" })
nulis "mlaku"
""", False)
        u.hansip("watak-pungkasan-ditolak", """\
watak Pungkasan:
    fungsi pungkasan(&owah awake)
""", False)
        u.hansip("nglakoni-skalar-ditolak", """\
nglakoni Pungkasan kanggo utuh:
    fungsi pungkasan(&owah awake):
        nulis "ora"
""", False)
        u.hansip("kothak-ora-bisabareng", """\
fungsi katon<T: BisaBareng lan Pungkasan>(x: T) -> bolean:
    mbalekake bener

iki k = gawe_kothak(1)
nulis katon(k)
""", False)
        u.hansip("owah-ora-bisabareng", """\
fungsi katon<T: BisaBareng lan Pungkasan>(x: T) -> bolean:
    mbalekake bener

iki o = gawe_owah_njero(1)
nulis katon(o)
""", False)
        u.hansip("kunci-tandha-bisabareng", """\
fungsi katon<T: BisaBareng lan Pungkasan>(x: T) -> bolean:
    mbalekake bener

iki kunci = gawe_kunci_waca(1)
iki tandha = gawe_tandha_atom(bener)
nulis katon(kunci), katon(tandha)
""", True)
        u.hansip("interior-bisakirim", """\
fungsi katon<T: BisaKirim lan Pungkasan>(x: T) -> bolean:
    mbalekake bener

iki k = gawe_kothak(1)
iki o = gawe_owah_njero(1)
nulis katon(k), katon(o)
""", True)
        u.hansip("holder-drop-check-ditolak", """\
wangun Holder<'a>:
    r: &'a tulisan

nglakoni<'a> Pungkasan kanggo Holder<'a>:
    fungsi pungkasan(&owah awake):
        nulis "holder tutup"

iki jeneng = "njaba"
iki h = Holder { r: &jeneng }
yen bener:
    iki sauntara = "njero"
    h.r = &sauntara
nulis h.r
""", False, "drop-check")
        u.hansip("kothak-silih-ulir-ditolak", """\
iki k = gawe_kothak(41)
iki asil = lakokake_ulir_lingkup(fungsi nyekel(&k) () -> utuh: waca_kothak(k))
nulis "mlaku"
""", False)

        # Wangun generik biasa dudu ana Pungkasan/interior:
        # ora oleh nuntut <T: Pungkasan> mung amarga T diduweni
        # perangan. Instansiasi isi interior tanpa bound tetep
        # ditolak.
        u.mlaku_loro("wadhah-generik-biasa", """\
wangun Wadhah<T>:
    isi: T
    n: utuh
iki w = Wadhah { isi: "a", n: 1}
iki a = &owah w.n
nulis w.isi
*a = 2
nulis w.n
""", "a\n2\n")
        u.hansip("wadhah-interior-tanpa-bound", """\
wangun Wadhah<T>:
    isi: T
iki w: Wadhah<owah_njero<utuh>> = Wadhah { isi: gawe_owah_njero(1)}
nulis waca_owah_njero(&w.isi)
""", False, "Pungkasan")

        # Rapikake idempoten + peling ora ana palsu.
        p = u._tulis(INTERIOR)
        subprocess.run([str(JOWO), "rapikake", str(p)],
                       capture_output=True, text=True, timeout=120)
        sepisan = p.read_text()
        subprocess.run([str(JOWO), "rapikake", str(p)],
                       capture_output=True, text=True, timeout=120)
        priksa("rapikake-idempoten",
               p.read_text() == sepisan
               and "nglakoni Pungkasan kanggo Berkas:" in sepisan
               and "karo_owah_njero(o, fungsi" in sepisan,
               sepisan)
        r = subprocess.run([str(JOWO), "peling", str(p)],
                           capture_output=True, text=True, timeout=120)
        priksa("peling-ora-ana-palsu",
               r.returncode == 0 and "ora ana peling" in r.stdout,
               r.stdout + r.stderr)

        # Bosok sebab/ndandani kanggo salinan ana.
        weton = u.hansip("bosok-salinan-ana", BERKAS + """\
iki a = Berkas { jeneng: "siji" }
iki b = salinan(a)
nulis b.jeneng
""", False)
        priksa("bosok-sebabe-ndandani",
               "Bosok! Kode mu bosok!" in weton
               and "ora BisaSalin" in weton
               and "Ndandani:" in weton and "pungkasi(x)" in weton,
               weton[:800])

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
