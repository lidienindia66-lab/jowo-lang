#!/usr/bin/env python3
"""E2E jembar modul privat terbatas Jowo v0.29.0.

Sing dibuktekake:
- `jembar` tataran ndhuwur ing modul sing diimpor oleh, privat
  modul-e dhewe: maca, nulis, tambah, indeks maca/nulis, lan
  perangan wangun liwat indeks kabeh mlaku saka fungsi modul
  sing nduweni.
- Jeneng jembar sing padha ing layang utama lan loro modul impor
  ora tabrakan (registry berkunci (modul, jeneng); slot utama
  dhisik, banjur modul urutan program).
- Lokal/parameter sing jenenge padha menang (shadowing), lan
  cekelan ing modul bisa maca jembar modul-e tanpa tangkapan.
- `dhaptar<wangun modul dhewe> = []` lan
  `mbokmenawa<wangun> = OraAna` oleh.
- T aman rekursif: wangun rekursif sing perangan-e wadhah
  dhaptar/mbokmenawa/peta/asil/gandhengan saka jinising aman,
  dhaptar bersarang, lan fungsi tanpa tangkapan lifetime
  minangka T lan perangan wangun (registry render) oleh lan
  mlaku tenan (ditimbali saka jembar).
- Ditolak cetha: `publik wadah`, akses `alias.jeneng` maca lan
  nulis, `&owah` jembar modul, `pungkasi(jembar)`, lan isi T sing
  silihan bersarang/fungsi_owah/fungsi_siji/dinamis ing
  peta/interior ing siklus rekursif/Pungkasan ndhelik ing wadhah.
- Peling bocor Hansip kanggo jembar dhaptar modul impor sing
  ditambah ing `nalika bener`.

Lakokake: python3 uji/jembar_modul_029_e2e.py
Binari jowo: $JOWO_BIN utawa $JOWO utawa asil/jowo.
Kanggo binari asil bootstrap kompiler Jowo, tuduhna JOWO_BIN
menyang binari anyar iku (binari lawas durung kenal fitur iki).
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get(
    "JOWO_BIN", os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo"))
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
        self.env = dict(os.environ)
        # Pustaka sak versi ing sisih binari yen ana; yen ora,
        # pustaka repo iki (binari bootstrap ing /tmp).
        if "JOWO_PUSTAKA" not in self.env and not (JOWO.parent / "pustaka").is_dir():
            self.env["JOWO_PUSTAKA"] = str(OYOD / "pustaka")

    def layang(self, jeneng, sumber):
        p = self.w / jeneng
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(sumber)
        return p

    def mlaku(self, *argumen):
        return subprocess.run(
            [str(JOWO), *(str(a) for a in argumen)],
            capture_output=True, text=True, cwd=self.w,
            env=self.env, timeout=120)

    def kompile_lan_lakokake(self, jeneng, utama, pangarep):
        metu = self.w / (jeneng.replace("/", "-").replace(" ", "-") + ".bin")
        r = self.mlaku(utama, "-o", metu)
        if r.returncode != 0:
            priksa(jeneng, False,
                   f"kompile rc={r.returncode} stderr={r.stderr!r}")
            return
        r = subprocess.run([str(metu)], capture_output=True, text=True,
                           cwd=self.w, timeout=30)
        priksa(jeneng,
               r.returncode == 0 and r.stdout == pangarep,
               f"rc={r.returncode} stdout={r.stdout!r} "
               f"pangarep={pangarep!r} stderr={r.stderr!r}")

    def ditolak(self, jeneng, utama, bageyan):
        r = self.mlaku("hansip", utama)
        priksa(jeneng,
               r.returncode == 1 and bageyan in (r.stdout + r.stderr),
               f"rc={r.returncode} stdout={r.stdout!r} "
               f"stderr={r.stderr!r}")


MODUL_A = """\
wangun Wong:
    jeneng: tulisan
    umur: utuh

wadah cacah: utuh = 5
wadah wong: dhaptar<Wong> = []
wadah jeneng: tulisan = "wiwit"
wadah pungkasan_wong: mbokmenawa<Wong> = OraAna

wangun Simpul:
    jeneng: tulisan
    anak: dhaptar<Simpul>
    tandha: peta<tulisan, dhaptar<utuh>>
    kahanan: asil<mbokmenawa<utuh>, tulisan>
    pasangan: (utuh, tulisan)
    render: fungsi(utuh) -> utuh

wadah simpul: dhaptar<Simpul> = []
wadah sarang: dhaptar<dhaptar<utuh>> = []
wadah gawean_kabeh: dhaptar<fungsi(utuh) -> utuh> = []
wadah pilihan: mbokmenawa<fungsi(utuh) -> utuh> = OraAna

fungsi tambah_siji(x: utuh) -> utuh:
    mbalekake x + 1

fungsi tambah_simpul(j: tulisan, x: utuh) -> utuh:
    iki tandha: peta<tulisan, dhaptar<utuh>> = {}
    lebokake(tandha, "angka", [x, x + 1])
    iki godhong = Simpul { jeneng: "godhong", anak: [], tandha: {}, kahanan: Kliru("ora"), pasangan: (x + 100, "g"), render: tambah_siji }
    tambah(simpul, Simpul { jeneng: j, anak: [godhong], tandha: tandha, kahanan: Kasil(Ana(x)), pasangan: (x, j), render: tambah_siji })
    tambah(sarang, [x, x * 2])
    tambah(gawean_kabeh, tambah_siji)
    pilihan = Ana(tambah_siji)
    mbalekake dawa(simpul)

fungsi simpul_uji() -> utuh:
    iki s = simpul[0]
    iki f = s.render
    iki g = gawean_kabeh[0]
    iki h_asil = 0
    cocogake pilihan:
        Ana(h):
            h_asil = h(30)
        OraAna:
            h_asil = -1
    iki kahanan_asil = 0
    cocogake s.kahanan:
        Kasil(v):
            cocogake v:
                Ana(n):
                    kahanan_asil = n
                OraAna:
                    kahanan_asil = -2
        Kliru(e):
            kahanan_asil = -3
    mbalekake f(10) + g(20) + h_asil + s.anak[0].pasangan.0 + sarang[0][1] + dawa(kunci_kabeh(s.tandha)) + kahanan_asil

fungsi mundhak() -> utuh:
    cacah = cacah + 1
    mbalekake cacah

fungsi tambah_wong(j: tulisan, u: utuh) -> utuh:
    tambah(wong, Wong { jeneng: j, umur: u })
    pungkasan_wong = Ana(Wong { jeneng: j, umur: u })
    mbalekake dawa(wong)

fungsi wong_umur(i: utuh) -> utuh:
    mbalekake wong[i].umur

fungsi owah_umur(i: utuh, u: utuh):
    wong[i].umur = u

fungsi ganti_wong(i: utuh, j: tulisan, u: utuh):
    wong[i] = Wong { jeneng: j, umur: u }

fungsi ganti_jeneng(j: tulisan) -> tulisan:
    jeneng = jeneng + j
    mbalekake jeneng

fungsi bayang(cacah: utuh) -> utuh:
    mbalekake cacah + 100

fungsi bayang_lokal() -> utuh:
    iki cacah = 1000
    mbalekake cacah

fungsi gawe_wacan() -> fungsi() -> utuh:
    mbalekake fungsi () -> utuh: cacah

fungsi pungkasan_jeneng() -> tulisan:
    cocogake pungkasan_wong:
        Ana(w):
            mbalekake w.jeneng
        OraAna:
            mbalekake "-"
"""

MODUL_B = """\
wadah cacah: utuh = 100

fungsi mundhak() -> utuh:
    cacah = cacah + 10
    mbalekake cacah
"""

UTAMA = """\
nganggo "a.jowo" dadi a
nganggo "b.jowo" dadi b

wadah cacah: utuh = 1

cacah = cacah + 1
nulis a.mundhak(), a.mundhak(), b.mundhak(), cacah
nulis a.tambah_wong("sari", 20), a.tambah_wong("budi", 30), a.wong_umur(0), a.wong_umur(1)
a.owah_umur(0, 21)
a.ganti_wong(1, "rina", 31)
nulis a.wong_umur(0), a.wong_umur(1), a.ganti_jeneng("-x")
nulis a.bayang(7), a.bayang_lokal(), a.pungkasan_jeneng()
iki wacan = a.gawe_wacan()
nulis wacan(), a.mundhak(), wacan()
nulis a.tambah_simpul("oyod", 5), a.simpul_uji()
"""

PANGAREP = """\
6 7 110 2
1 2 20 30
21 31 wiwit-x
107 1000 budi
7 8 8
1 184
"""


def utama():
    with tempfile.TemporaryDirectory(prefix="jembar-modul-029-") as td:
        u = Uji(Path(td))
        u.layang("a.jowo", MODUL_A)
        u.layang("b.jowo", MODUL_B)
        u.layang("utama.jowo", UTAMA)
        u.kompile_lan_lakokake(
            "jembar modul maca/nulis/tambah/indeks/tabrak/shadowing",
            "utama.jowo", PANGAREP)

        # --- Ditolak: publik lan ekspor alias ---
        u.layang("r_publik.jowo",
                 "publik wadah cacah: utuh = 5\nnulis cacah\n")
        u.ditolak("publik wadah ditolak", "r_publik.jowo",
                  "ora oleh ing ngarep wadah")
        u.layang("r_alias.jowo",
                 'nganggo "a.jowo" dadi a\nnulis a.cacah\n')
        u.ditolak("alias.jembar maca ditolak", "r_alias.jowo",
                  "privat modul-e dhewe")
        u.layang("r_alias_tulis.jowo",
                 'nganggo "a.jowo" dadi a\na.cacah = 9\n')
        u.ditolak("alias.jembar nulis ditolak", "r_alias_tulis.jowo",
                  "privat modul-e dhewe")

        # --- Ditolak: &owah lan pungkasi ing modul sing nduweni ---
        u.layang("c_owah.jowo", """\
wadah cacah: utuh = 5

fungsi jupuk() -> utuh:
    iki r = &owah cacah
    mbalekake *r
""")
        u.layang("u_owah.jowo",
                 'nganggo "c_owah.jowo" dadi c\nnulis c.jupuk()\n')
        u.ditolak("&owah jembar modul ditolak", "u_owah.jowo",
                  "ora bisa disilih")
        u.layang("c_pungkasi.jowo", """\
wadah cacah: utuh = 5

fungsi rampung():
    pungkasi(cacah)
""")
        u.layang("u_pungkasi.jowo",
                 'nganggo "c_pungkasi.jowo" dadi c\nc.rampung()\n')
        u.ditolak("pungkasi jembar modul ditolak", "u_pungkasi.jowo",
                  "pungkasi")

        # --- Ditolak: isi T ora aman ---
        kasus_t = [
            ("silihan-bersarang",
             "wadah x: dhaptar<dhaptar<&utuh>> = []\n"),
            ("fungsi-owah", """\
wangun Wadhah:
    render: fungsi_owah(utuh) -> utuh

wadah x: dhaptar<Wadhah> = []
"""),
            ("fungsi-siji",
             "wadah x: dhaptar<fungsi_siji(utuh) -> utuh> = []\n"),
            ("dinamis-peta", """\
watak Swara:
    fungsi muni(awake) -> tulisan

wangun Wadhah:
    swara: peta<tulisan, dinamis<Swara>>

wadah x: dhaptar<Wadhah> = []
"""),
            ("interior-siklus", """\
wangun Simpul:
    anak: dhaptar<Simpul>
    isi: owah_njero<utuh>

wadah x: dhaptar<Simpul> = []
"""),
            ("pungkasan", """\
wangun Berkas:
    jeneng: tulisan

nglakoni Pungkasan kanggo Berkas:
    fungsi pungkasan(&owah awake):
        nulis "tutup", awake.jeneng

wadah x: dhaptar<Berkas> = []
"""),
            ("pungkasan-ndhelik", """\
wangun Berkas:
    jeneng: tulisan

nglakoni Pungkasan kanggo Berkas:
    fungsi pungkasan(&owah awake):
        nulis "tutup", awake.jeneng

wangun Wadhah:
    berkas: dhaptar<Berkas>

wadah x: dhaptar<Wadhah> = []
"""),
        ]
        for jeneng, sumber in kasus_t:
            u.layang(f"r_{jeneng}.jowo", sumber + "nulis dawa(x)\n")
            u.ditolak(f"isi T {jeneng} ditolak", f"r_{jeneng}.jowo",
                      "jinisinge kudu")

        # --- Peling bocor jembar modul impor ---
        u.layang("d.jowo", """\
wadah dhaptar_x: dhaptar<utuh> = []

fungsi isi():
    nalika bener:
        tambah(dhaptar_x, 1)
""")
        u.layang("u_bocor.jowo",
                 'nganggo "d.jowo" dadi d\nnulis "halo"\n')
        r = u.mlaku("hansip", "u_bocor.jowo")
        priksa("peling bocor jembar modul",
               r.returncode == 0
               and "Peling Hansip" in (r.stdout + r.stderr)
               and "dhaptar_x" in (r.stdout + r.stderr),
               f"rc={r.returncode} stdout={r.stdout!r} "
               f"stderr={r.stderr!r}")

    print(f"\njembar-modul-029: {CACAH - len(GAGAL)}/{CACAH} lulus"
          + ("" if not GAGAL else f"; GAGAL: {', '.join(GAGAL)}"))
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(utama())
