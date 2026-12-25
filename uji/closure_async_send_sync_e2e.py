#!/usr/bin/env python3
"""E2E closure/async/Send-Sync Jowo v0.17.0.

Sing dibuktekake:
- Kelas cekelan minangka jinising: upomo (Fn snapshot lawas),
  upomo_owah (FnMut), upomo_siji (FnOnce), koersi mung
  munggah Fn -> FnMut -> FnOnce, salinan FnMut/FnOnce ditolak.
- Tangkapan cetha nyekel(...): salinan, &panggon, &owah panggon
  (disjoint per perangan), pindhah panggon; variabel bebas sing
  ora disebut ditolak; cekelan nyilih ora oleh lolos lingkup
  (balen/dhaptar/perangan).
- Keadaan FnMut awet antar panggilan di backend asli (jalur
  bawaan dan --backend=asli); FnOnce sekali, kedua ditolak
  Hansip; snapshot Fn lama mutasinya tidak awet.
- Async inti backend asli: bebarengan upomo
  jeneng<'a>(x: &'a tulisan) menghasilkan tembe<'a, T>, silihan
  boleh melewati ngenteni, tembe meminjam tidak boleh
  wiwit_gaweyan, parameter silihan anonim ditolak, cekelan
  async nyekel(&x) jalan.
- BisaBareng (Sync) di samping BisaKirim: positif skalar/
  tulisan/bareng/&x, negatif cekelan/tembe/dinamis.
- Ulir sungguhan (ulir/wiwit_ulir/wiwit_ulir_karo/
  lakokake_ulir_lingkup/gabung_ulir) dihapus berlabel migrasi
  async inti sejak v0.34.0: program yang memakainya ditolak
  galat migrasi saat kompile; penolakan Hansip untuk tangkapan
  yang tidak aman tetap diperiksa.
- Callback FFI: tangkapan diduweni dhewe mlaku backend asli,
  tangkapan & ditolak.
- Rapikake sintaks anyar idempoten; Bosok ngemot Sebabe/Ndandani.

Bila JOWO_NGAREP disetel, kasus Hansip yang sama juga
diperiksa dengan `jowo-ngarep priksa` (kompiler Jowo sendiri).

Lakokake: python3 uji/closure_async_send_sync_e2e.py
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

    def tolak_migrasi_ulir(self, jeneng, sumber):
        p = self._tulis(sumber)
        binari = self.w / f"bin{self.n}-ulir"
        r = subprocess.run(
            [str(JOWO), "--backend=asli", str(p), "-o", str(binari)],
            capture_output=True, text=True, timeout=300)
        weton = r.stdout + r.stderr
        priksa(jeneng,
               r.returncode != 0 and not binari.exists()
               and "ulir sungguhan" in weton
               and "sudah dihapus pada Jowo v0.34.0" in weton
               and "lakokake_bebarengan" in weton,
               weton[:800])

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


FNMUT = """\
iki etung = 0
iki f = upomo nyekel(pindhah etung) () -> utuh:
    etung = etung + 1
    mbalekake etung
tulis f()
tulis f()
tulis f()
iki total = 10
iki g = upomo nyekel(&owah total) (x: utuh) -> utuh:
    *total = *total + x
    mbalekake *total
tulis g(5)
tulis total
iki jeneng = "Arin"
iki h: upomo_siji() -> tulisan = upomo nyekel(pindhah jeneng) () -> tulisan: jeneng
tulis h()
iki dhasar = 100
iki s = upomo (x: utuh) -> utuh:
    dhasar = dhasar + x
    mbalekake dhasar
tulis s(1)
tulis s(1)
tulis dhasar
"""

DISJOINT = """\
wangun S:
    a: utuh
    b: utuh
iki s = S { a: 1, b: 2 }
iki f = upomo nyekel(&owah s.a, &s.b) () -> utuh:
    *a = *a + *b
    mbalekake *a
tulis f()
tulis s.a
tulis s.b
"""

PARAM_OWAH = """\
upomo lakokake(f: upomo_owah() -> utuh) -> utuh:
    mbalekake f() + f()
iki etung = 0
tulis lakokake(upomo nyekel(&owah etung) () -> utuh:
    *etung = *etung + 1
    mbalekake *etung
)
tulis etung
"""

ASYNC = """\
bebarengan upomo maca_dawa<'a>(x: &'a tulisan) -> utuh:
    ngenteni turu_milidhetik(1)
    mbalekake dawa(x)
bebarengan upomo utama_async() -> utuh:
    iki jeneng = "Arin Cantik"
    iki n = ngenteni maca_dawa(&jeneng)
    mbalekake n
tulis lakokake_bebarengan(utama_async())
iki x = 41
iki f = bebarengan upomo nyekel(&x) () -> utuh:
    ngenteni turu_milidhetik(1)
    mbalekake *x + 1
tulis lakokake_bebarengan(f())
tulis x
"""

LINGKUP = """\
iki x = 41
iki asil = lakokake_ulir_lingkup(upomo nyekel(&x) () -> utuh: *x + 1)
cocogake asil:
    Kasil(n):
        tulis n
    Kliru(p):
        tulis p
iki etung = 0
iki asil2 = lakokake_ulir_lingkup(upomo nyekel(&owah etung) () -> utuh:
    *etung = *etung + 7
    mbalekake *etung
)
cocogake asil2:
    Kasil(n):
        tulis n
    Kliru(p):
        tulis p
tulis etung
iki jeneng = "Jowo"
iki u = wiwit_ulir(upomo nyekel(pindhah jeneng) () -> tulisan: jeneng)
cocogake gabung_ulir(u):
    Kasil(s):
        tulis s
    Kliru(p):
        tulis p
"""

BISABARENG = """\
upomo katon<T: BisaBareng>(x: T) -> bolean:
    mbalekake bener
upomo katon_ref<'a, T: BisaBareng>(x: &'a T) -> bolean:
    mbalekake bener
tulis katon(1)
tulis katon("a")
tulis katon(gawe_bareng(1))
iki x = 5
tulis katon_ref(&x)
"""

# ffi_* wajib di dalam bebaya sejak v0.33.0 (registry A-04);
# kasus ini dimigrasi, bukan dilonggarkan.
FFI_MILIK = """\
iki tandha = "Arin"
bebaya:
    iki pasangan = ffi_daftar_bali(upomo nyekel(pindhah tandha) (w: penunjuk, konteks: penunjuk) -> kosong:
        tulis tandha
    )
    tulis penunjuk_ana(pasangan.0)
    tulis ffi_bali_aktif(pasangan.1)
"""


def main():
    with tempfile.TemporaryDirectory() as t:
        u = Uji(Path(t))

        # FnMut/FnOnce/snapshot di dua jalur backend asli.
        u.mlaku_loro("fnmut-fnonce-snapshot", FNMUT,
                     "1\n2\n3\n15\n15\nArin\n101\n101\n100\n")
        u.mlaku_loro("disjoint-perangan", DISJOINT, "3\n3\n2\n")
        u.mlaku_loro("parameter-fnmut", PARAM_OWAH, "3\n2\n")
        u.mlaku("async-nyilih", ASYNC, "11\n42\n41\n", "asli")
        u.tolak_migrasi_ulir("ulir-lingkup-galat-migrasi", LINGKUP)
        u.mlaku("bisabareng-positif", BISABARENG,
                 "true\ntrue\ntrue\ntrue\n", "asli")
        # Regresi v0.37.0: inferensi jinising umum juga dari
        # argumen gawe_bareng/gawe_saluran/gawe_atom langsung,
        # tanpa turbofish manual pada panggilan katon.
        u.mlaku("bisabareng-inferensi-konstruktor", """\
upomo katon<T: BisaBareng>(x: T) -> bolean:
    mbalekake bener
tulis katon(gawe_bareng(1))
tulis katon(gawe_saluran<utuh>())
tulis katon(gawe_atom(1))
""", "true\ntrue\ntrue\n", "asli")
        u.mlaku("ffi-callback-milik", FFI_MILIK, "true\ntrue\n", "asli")

        # Backend asli sejak v0.27.0 nglakokake async inti.
        p = u._tulis(ASYNC)
        r = subprocess.run(
            [str(JOWO), "--backend=asli", str(p),  # ngarep tidak menerima --backend
             "-o", str(Path(t) / "x")],
            capture_output=True, text=True, timeout=120)
        metu = ""
        if r.returncode == 0:
            metu = subprocess.run([str(Path(t) / "x")],
                                  capture_output=True, text=True,
                                  timeout=30).stdout
        priksa("async-backend-asli-mlaku",
               r.returncode == 0 and metu.split() == ["11", "42", "41"],
               r.stdout + r.stderr + metu)

        # Registry global: upomo<'selawase> boleh disimpan,
        # cekelan meminjam ke parameter 'selawase ditolak (A-01).
        u.hansip("selawase-disimpan-global", """\
wangun W:
    f: upomo(&tulisan) -> tulisan
wadah reg: dhaptar<W> = []
upomo ndhaftar(f: upomo<'selawase>(&tulisan) -> tulisan) -> bolean:
    tambah(reg, W { f: f })
    mbalekake bener
upomo halo(s: &tulisan) -> tulisan:
    mbalekake "halo " + *s
iki ok = ndhaftar(halo)
tulis ok
""", True)
        u.hansip("nyilih-ke-selawase-ditolak", """\
upomo ndhaftar(f: upomo<'selawase>() -> tulisan) -> bolean:
    mbalekake bener
iki s = "Arin"
iki ok = ndhaftar(upomo nyekel(&s) () -> tulisan: *s)
tulis ok
""", False)
        # Regresi v0.33.0: blok bebaya: di dalam upomo bukan
        # tandha awalan; urutan badan tidak digeser dan variabel
        # lokal sebelum blok tetap dikenal di dalam blok.
        u.hansip("bebaya-blok-ing-upomo-lokal", """\
upomo u():
    iki x = 1
    bebaya:
        nulis x
u()
""", True)
        u.hansip("bebaya-blok-ing-upomo-callback", """\
upomo u() -> bolean:
    iki f = upomo () -> bolean: bener
    bebaya:
        iki (a, b) = ffi_daftar_bali(f)
        mbalekake bener
iki ok = u()
tulis ok
""", True)

        # Koersi hierarki.
        u.hansip("koersi-fn-ke-owah", """\
upomo lakokake(f: upomo_owah(utuh) -> utuh, x: utuh) -> utuh:
    mbalekake f(x)
tulis lakokake(upomo (x: utuh) -> utuh: x + 1, 41)
""", True)
        u.hansip("koersi-owah-ke-siji", """\
upomo lakokake(f: upomo_siji() -> utuh) -> utuh:
    mbalekake f()
iki etung = 0
tulis lakokake(upomo nyekel(pindhah etung) () -> utuh:
    etung = etung + 1
    mbalekake etung
)
""", True)
        u.hansip("koersi-owah-ke-fn-ditolak", """\
upomo lakokake(f: upomo() -> utuh) -> utuh:
    mbalekake f()
iki etung = 0
iki f = upomo nyekel(pindhah etung) () -> utuh:
    etung = etung + 1
    mbalekake etung
tulis lakokake(f)
""", False, "hierarki cekelan")
        u.hansip("koersi-siji-ke-owah-ditolak", """\
upomo lakokake(f: upomo_owah() -> tulisan) -> tulisan:
    mbalekake f()
iki jeneng = "Arin"
iki f: upomo_siji() -> tulisan = upomo nyekel(pindhah jeneng) () -> tulisan: jeneng
tulis lakokake(f)
""", False)

        # FnOnce kapindho, salinan FnMut.
        u.hansip("fnonce-kapindho-ditolak", """\
iki jeneng = "Arin"
iki f: upomo_siji() -> tulisan = upomo nyekel(pindhah jeneng) () -> tulisan: jeneng
tulis f()
tulis f()
""", False)
        u.hansip("salinan-fnmut-ditolak", """\
iki etung = 0
iki f = upomo nyekel(pindhah etung) () -> utuh:
    etung = etung + 1
    mbalekake etung
iki g = salinan(f)
""", False)

        # Tangkapan: perangan padha, mutasi sak uripe cekelan,
        # variabel bebas ora disebut, lolos lingkup.
        u.hansip("tangkapan-perangan-padha-ditolak", """\
wangun S:
    a: utuh
    b: utuh
iki s = S { a: 1, b: 2 }
iki f = upomo nyekel(&owah s.a, &s.a) () -> utuh: *a
tulis f()
""", False)
        u.hansip("mutasi-sak-uripe-cekelan-ditolak", """\
iki x = 1
iki f = upomo nyekel(&x) () -> utuh: *x
x = 2
tulis f()
""", False)
        u.hansip("bebas-ora-disebut-ditolak", """\
iki x = 1
iki y = 2
iki f = upomo nyekel(&x) () -> utuh: *x + y
tulis f()
""", False, "ora disebut ing nyekel")
        u.hansip("cekelan-nyilih-balen-ditolak", """\
upomo gawe() -> upomo() -> utuh:
    iki x = 1
    mbalekake upomo nyekel(&x) () -> utuh: *x
tulis gawe()()
""", False)
        u.hansip("cekelan-nyilih-dhaptar-ditolak", """\
iki x = 1
iki d: dhaptar<upomo() -> utuh> = [upomo nyekel(&x) () -> utuh: *x]
tulis d[0]()
""", False)

        # Async negatif.
        u.hansip("spawn-tembe-nyilih-ditolak", """\
bebarengan upomo maca<'a>(x: &'a tulisan) -> utuh:
    ngenteni turu_milidhetik(1)
    mbalekake dawa(x)
iki jeneng = "Arin"
iki g = wiwit_gaweyan(maca(&jeneng))
tulis jeneng
""", False)
        u.hansip("async-anonim-ditolak", """\
bebarengan upomo maca(x: &tulisan) -> utuh:
    mbalekake dawa(x)
tulis lakokake_bebarengan(maca(&"Arin"))
""", False)
        u.hansip("async-nyekel-owah-ditolak", """\
iki x = 1
iki f = bebarengan upomo nyekel(&owah x) () -> utuh:
    mbalekake *x
tulis lakokake_bebarengan(f())
""", False)

        # BisaBareng negatif.
        u.hansip("bisabareng-cekelan-ditolak", """\
upomo katon<T: BisaBareng>(x: T) -> bolean:
    mbalekake bener
iki f = upomo (x: utuh) -> utuh: x
tulis katon(f)
""", False)
        u.hansip("bisabareng-tembe-ditolak", """\
upomo katon<T: BisaBareng>(x: T) -> bolean:
    mbalekake bener
tulis katon(turu_milidhetik(1))
""", False)
        u.hansip("bisabareng-dinamis-ditolak", """\
watak Ringkes:
    upomo ringkes(&awake) -> tulisan
wangun Wong:
    jeneng: tulisan
nglakoni Ringkes kanggo Wong:
    upomo ringkes(&awake) -> tulisan:
        mbalekake awake.jeneng
upomo katon<T: BisaBareng>(x: T) -> bolean:
    mbalekake bener
iki w: dinamis<Ringkes> = dinamis(Wong { jeneng: "Arin" })
tulis katon(w)
""", False)

        # Ulir/lingkup negatif.
        u.hansip("wiwit-ulir-nyilih-ditolak", """\
iki jeneng = "Arin"
iki u = wiwit_ulir(upomo nyekel(&jeneng) () -> utuh: dawa(*jeneng))
""", False)
        u.hansip("lingkup-konflik-perangan-ditolak", """\
wangun S:
    a: utuh
    b: utuh
iki s = S { a: 1, b: 2 }
iki asil = lakokake_ulir_lingkup(upomo nyekel(&owah s.a, &s.a) () -> utuh: *a)
""", False)

        # FFI callback tangkapan & ditolak.
        u.hansip("ffi-callback-nyilih-ditolak", """\
iki tandha = "Arin"
iki pasangan = ffi_daftar_bali(upomo nyekel(&tandha) (w: penunjuk, konteks: penunjuk) -> kosong:
    tulis *tandha
)
tulis penunjuk_ana(pasangan.0)
""", False)

        # Regresi audit v0.33.0 A-01/A-02: cekelan/tembe yang
        # meminjam tidak boleh lolos lewat parameter Fn/tembe polos,
        # penyimpanan wangun, balen, atau generik menuju spawn.
        u.hansip("a01-nyilih-param-fn-polos-ditolak", """\
upomo lakokake(f: upomo() -> utuh) -> utuh:
    mbalekake f()
iki x = 41
tulis lakokake(upomo nyekel(&x) () -> utuh: *x + 1)
""", False)
        u.hansip("a01-nyilih-simpan-wangun-param-ditolak", """\
wangun W:
    f: upomo() -> utuh
upomo simpen(f: upomo() -> utuh) -> W:
    mbalekake W { f: f }
upomo gawe() -> W:
    iki s = "Arin"
    mbalekake simpen(upomo nyekel(&s) () -> utuh: dawa(*s))
iki w = gawe()
tulis w.f()
""", False)
        u.hansip("a01-owah-param-balen-ditolak", """\
upomo liwat(f: upomo_owah() -> utuh) -> upomo_owah() -> utuh:
    mbalekake f
iki x = 1
iki f = liwat(upomo nyekel(&owah x) () -> utuh: *x)
x = 99
tulis f()
""", False)
        u.hansip("a02-tembe-nyilih-param-polos-ditolak", """\
upomo lakokake(t: tembe<utuh>) -> utuh:
    mbalekake lakokake_bebarengan(t)
bebarengan upomo utama() -> utuh:
    iki x = 1
    iki f = bebarengan upomo nyekel(&x) () -> utuh:
        ngenteni turu_milidhetik(1)
        mbalekake *x
    mbalekake lakokake(f())
tulis lakokake_bebarengan(utama())
""", False)
        u.hansip("a02-tembe-nyilih-generik-spawn-ditolak", """\
upomo id<T>(x: T) -> T:
    mbalekake x
bebarengan upomo utama() -> utuh:
    iki x = 1
    iki f = bebarengan upomo nyekel(&x) () -> utuh:
        ngenteni turu_milidhetik(1)
        mbalekake *x
    iki g = wiwit_gaweyan(id(f()))
    x = 99
    cocogake ngenteni g:
        Kasil(n): mbalekake n
        Kliru(e): mbalekake 0
tulis lakokake_bebarengan(utama())
""", False)
        u.hansip("a02-async-nyilih-await-sah", """\
bebarengan upomo utama() -> utuh:
    iki x = 41
    iki f = bebarengan upomo nyekel(&x) () -> utuh:
        ngenteni turu_milidhetik(1)
        mbalekake *x + 1
    iki n = ngenteni f()
    x = 99
    mbalekake n
tulis lakokake_bebarengan(utama())
""", True)

        # Rapikake idempoten sintaks anyar.
        p = Path(t) / "rapi.jowo"
        p.write_text(FNMUT)
        subprocess.run([str(JOWO), "rapikake", str(p)],
                       capture_output=True, text=True, timeout=120)
        sepisan = p.read_text()
        subprocess.run([str(JOWO), "rapikake", str(p)],
                       capture_output=True, text=True, timeout=120)
        priksa("rapikake-idempoten",
               p.read_text() == sepisan
               and "nyekel(pindhah etung) ()" in sepisan,
               sepisan)

        # Bosok ngemot Sebabe/Ndandani.
        weton = u.hansip("bosok-katrangan", """\
iki x = 1
iki y = 2
iki f = upomo nyekel(&x) () -> utuh: *x + y
tulis f()
""", False)
        priksa("bosok-sebabe-ndandani",
               "Bosok! Kode mu bosok!" in weton
               and "Sebabe:" in weton and "Ndandani:" in weton,
               weton[:800])

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
