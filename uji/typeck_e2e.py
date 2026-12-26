#!/usr/bin/env python3
"""E2E pemeriksa jinising (type checker) jawascript v0.12.0.

Matriks positif/negatif kanggo literal, variabel, operator, kontrol,
fungsi, silihan, wangun, pamilih/cocogake, dhaptar/peta, asil/
mbokmenawa/'?', tetepan/jembar, fungsi bawaan, lan kabeh pustaka.
Kabeh kasus negatif dilakokake nganggo $RUSTC palsu sing nulis tandha
yen ditimbali: galat jinising kudu mandheg ing jowo, ora tau tekan rustc.

Lakokake: python3 uji/typeck_e2e.py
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


class Uji:
    def __init__(self, w):
        self.w = w
        self.tandha = w / "rustc-ditimbali"
        palsu = w / "rustc-palsu"
        palsu.write_text(f"#!/bin/sh\ntouch {self.tandha}\nexit 99\n")
        palsu.chmod(0o755)
        self.env_palsu = dict(os.environ, RUSTC=str(palsu))

    def layang(self, jeneng, sumber, wadhah=None):
        p = (wadhah or self.w) / f"{jeneng}.jowo"
        p.write_text(sumber)
        return p

    def galat(self, jeneng, sumber, baris, bageyan, wadhah=None, layang_galat=None):
        """Kudu ditolak jowo dhewe: layang:baris:kolom + cuplikan + ^,
        nyebut sing dikarepake/diwenehi, lan rustc palsu ora ditimbali."""
        p = self.layang(jeneng, sumber, wadhah)
        self.tandha.unlink(missing_ok=True)
        r = subprocess.run([str(JOWO), str(p), "-o", str(self.w / (jeneng + "-bin"))],
                           capture_output=True, text=True, env=self.env_palsu)
        weton = r.stdout + r.stderr
        asal = layang_galat or p
        pola = re.escape(str(asal)) + rf":{baris}:\d+:"
        priksa(jeneng, r.returncode != 0 and not self.tandha.exists()
               and re.search(pola, weton) and "\n  |" in weton and "^" in weton
               and bageyan in weton and "error[" not in weton, weton)
        return weton

    def mlaku(self, jeneng, sumber, dikarepake):
        p = self.layang(jeneng, sumber)
        r = subprocess.run([str(JOWO), str(p), "-o", str(self.w / jeneng)],
                           capture_output=True, text=True)
        if r.returncode != 0:
            priksa(jeneng, False, r.stdout + r.stderr)
            return
        r = subprocess.run([str(self.w / jeneng)], capture_output=True, text=True)
        priksa(jeneng, r.returncode == 0 and r.stdout == dikarepake,
               f"dikarepake {dikarepake!r}, entuk {r.stdout + r.stderr!r}")

    def kompile_saja(self, jeneng, sumber):
        # Program pustaka positif dikompile backend asli menjadi
        # binari, tetapi tidak dijalankan (GUI/WebKit/layanan).
        p = self.layang(jeneng, sumber)
        metu = self.w / (jeneng + "-bin")
        r = subprocess.run([str(JOWO), "--backend=asli", str(p),
                            "-o", str(metu)],
                           capture_output=True, text=True)
        priksa(jeneng, r.returncode == 0 and metu.is_file(),
               r.stdout[-500:] + r.stderr)


def main():
    # Binari utama adalah binari Jowo hasil bootstrap; suite tidak
    # membangun kompiler sendiri dan tidak memakai Cargo/rustc.
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, "
              "atau letakkan hasil bootstrap di asil/jowo)")
        return 1
    w = Path(tempfile.mkdtemp(prefix="typeck-e2e-"))
    u = Uji(w)

    # ---------- positif: dikompile tenan lan dilakokake ----------
    u.mlaku("positif_dhasar", '''\
iki n: utuh = 40
n = n + 2
iki x = 1.5
iki s = "asil " + n + " " + bener
nulis s, x + 0.5, n > 1 lan ora salah
kanggo i ing 1 nganti 2:
    nulis i
iki i = 0
nalika i < 1:
    i = i + 1
nulis i
turu(0)
nulis aksara("halo", 1), potong_tulisan("halo", 1, 3), dawa("halo")
''', "asil 42 true 2 true\n1\n2\n1\n97 al 4\n")

    u.mlaku("positif_fungsi_silihan", '''\
wangun Titik:
    x: utuh
    jeneng: tulisan
fungsi sapa(jeneng: &tulisan) -> tulisan:
    mbalekake "Halo " + *jeneng
fungsi saka_titik(t: &Titik) -> utuh:
    mbalekake t.x
fungsi dawa_silihan(d: &dhaptar<utuh>, m: &peta<tulisan, utuh>) -> utuh:
    cocogake jupuk(m, "a"):
        Ana(v): mbalekake dawa(d) + d[0] + m["a"] + v + dawa(m)
        OraAna: mbalekake 0
fungsi owahi(m: &owah peta<tulisan, utuh>):
    m["b"] = 2
iki jeneng = "Arin"
iki t = Titik { x: 40, jeneng: jeneng }
nulis sapa(jeneng), sapa(&jeneng), saka_titik(t) + 2
iki d = [10, 20]
iki m = {"a": 5}
owahi(m)
nulis dawa_silihan(d, m), m["b"]
iki r = &jeneng
iki dhaptar_jeneng = [r]
nulis dhaptar_jeneng[0], dawa(r)
''', "Halo Arin Halo Arin 42\n24 2\nArin 4\n")

    u.mlaku("positif_jinising_anyar", '''\
pamilih Kahanan:
    Siap
    Gagal(tulisan)
    Etungan(utuh, tulisan)
fungsi para(a: utuh, b: utuh) -> asil<utuh, tulisan>:
    yen b == 0:
        mbalekake Kliru("nol")
    mbalekake Kasil(a / b)
fungsi etung() -> asil<utuh, tulisan>:
    iki n = para(84, 2)?
    mbalekake Kasil(n)
fungsi kosong() -> mbokmenawa<dhaptar<utuh>>:
    mbalekake Ana([])
iki sarang: dhaptar<dhaptar<utuh>> = [[], [42]]
iki peta_kosong: peta<tulisan, dhaptar<utuh>> = {}
peta_kosong["a"] = []
iki k = Kahanan.Etungan(42, "wangsulan")
cocogake k:
    Siap: nulis "siap"
    Gagal(e): nulis e
    Etungan(n, t): nulis n, t
cocogake etung():
    Kasil(n): nulis n
    Kliru(e): nulis e
cocogake kosong():
    Ana(d): nulis dawa(d), sarang[1][0], dawa(peta_kosong)
    OraAna: nulis "ora"
cocogake bener:
    bener: nulis "bener"
    salah: nulis "salah"
''', "42 wangsulan\n42\n0 42 1\nbener\n")

    u.mlaku("positif_jembar_tambah_lokal", '''\
wadah angka: dhaptar<utuh> = []
wadah jeneng: tulisan = "Arin"
fungsi tambah(data: tulisan) -> tulisan:
    mbalekake data + "!"
fungsi isi():
    tambah(angka, dawa(angka) + 42)
isi()
angka = []
isi()
nulis angka[0], tambah(jeneng), dawa(jeneng)
''', "42 Arin! 4\n")

    u.mlaku("positif_tembung_rust", """\
wangun Wadhah:
    type: utuh
pamilih Pilihan:
    match(utuh)
    loop
iki w = Wadhah { type: 42 }
iki k = Pilihan.match(w.type)
cocogake k:
    match(n): nulis n
    loop: nulis 0
""", "42\n")

    # API lawas: utuh mlebu pecahan runtime; balen etungan tetep utuh.
    u.mlaku("positif_dhata", '''\
nganggo dhata
iki t = dhata.saka_csv("jeneng,umur\\nArin,20\\n")
nulis dhata.kothak(t, 0, "jeneng"), dhata.kothak_utuh(t, 0, "umur") + 22
''', "Arin 42\n")

    # Positif pustaka native/eksternal: dikompile backend asli saja
    # (kompile+lakokake ana ing
    # E2E pustakane dhewe); ing kene tandatangan lan codegen sing dipriksa.
    u.kompile_saja("positif_gambar_swara", '''\
nganggo gambar_swara
iki g = gambar_swara.owahi_ukuran("a.png", "b.png", 64, 64)
iki suwe: pecahan = gambar_swara.suwene("a.mp4")
iki jembar_gambar: utuh = gambar_swara.jembar("a.png")
nulis g, suwe, jembar_gambar
''')
    u.kompile_saja("positif_pandeleng", '''\
nganggo pandeleng
fungsi nalika_diklik():
    nulis "klik"
pandeleng.jendela("utama", "Judhul", 640, 480)
pandeleng.tombol("utama", "tombol", "Klik", nalika_diklik)
pandeleng.mlaku()
''')
    u.kompile_saja("positif_jagad_maya", '''\
nganggo jagad_maya
iki g = jagad_maya.rakit_ts("a.ts", "a.js")
iki weton = jagad_maya.lakokake("a.js", 5)
nulis g, weton
''')
    u.kompile_saja("positif_webkit", '''\
nganggo webkit
fungsi prentah(data: tulisan) -> tulisan:
    mbalekake data
webkit.jendela_trapan("utama", "Judhul", "aset", 800, 600)
webkit.ndhaptarake_prentah("utama", "echo", prentah)
iki n: utuh = webkit.isi_utuh("{}", "n")
nulis n
webkit.mlaku()
''')
    u.kompile_saja("positif_layanan", '''\
nganggo layanan
fungsi bukak() -> asil<utuh, tulisan>:
    iki db = layanan.bukak_panyimpen(":memory:")?
    iki n = layanan.lakokake(db, "CREATE TABLE t (x TEXT)", [])?
    mbalekake Kasil(n)
cocogake bukak():
    Kasil(n): nulis n
    Kliru(e): nulis e
''')

    # ---------- negatif: kabeh mandheg ing jowo, dudu rustc ----------
    kasus = [
        # Bug nyata Sunting Tontonan v1.0: parameter tulisan diwenehi &jalur.
        ("regresi_jalur",
         'fungsi priksa(jalur: tulisan) -> tulisan:\n    mbalekake jalur\n'
         'iki jalur = "video.mp4"\nnulis priksa(&jalur)\n',
         4, "mbutuhake tulisan, diwenehi &tulisan"),
        ("anotasi", 'iki n: utuh = "siji"\n', 1, "mbutuhake utuh, diwenehi tulisan"),
        ("tetepan", 'iki n = 1\nn = "loro"\n', 2, "mbutuhake utuh, diwenehi tulisan"),
        ("variabel_ora_ana", 'nulis durung_ana\n', 1, "variabel 'durung_ana' ora dikenal"),
        ("tetepan_ora_ana", 'durung_ana = 1\n', 1, "ora dikenal"),
        ("campur_angka", 'iki a = 1\nnulis a + 2.5\n', 2, "ora dicampur dhewe"),
        ("operator_tulisan", 'nulis "a" - "b"\n', 1, "diwenehi tulisan lan tulisan"),
        ("operator_dhaptar", 'nulis [1] + [2]\n', 1, "dhaptar<utuh>"),
        ("bandhing_beda", 'nulis 1 == "siji"\n', 1, "bisa dibandhingake persis"),
        ("urut_peta", 'nulis {"a": 1} < {"b": 2}\n', 1, "bisa diurutake"),
        ("lan_utuh", 'nulis bener lan 1\n', 1, "bolean loro-lorone"),
        ("ora_utuh", 'nulis ora 1\n', 1, "mbutuhake bolean, diwenehi utuh"),
        ("negatif_tulisan", 'iki s = "x"\nnulis -s\n', 2, "mbutuhake utuh utawa pecahan"),
        ("kahanan_yen", 'yen 1:\n    nulis 1\n', 1, "kahanan yen mbutuhake bolean"),
        ("kahanan_nalika", 'nalika "x":\n    nulis 1\n', 1, "kahanan nalika mbutuhake bolean"),
        ("wates_kanggo", 'kanggo i ing 0 nganti 2.5:\n    nulis i\n', 1, "ora dicampur dhewe"),
        ("isian_fungsi",
         'fungsi f(x: pecahan) -> pecahan:\n    mbalekake x\nnulis f(1)\n',
         3, "ora dicampur dhewe"),
        ("cacah_isian",
         'fungsi f(x: utuh) -> utuh:\n    mbalekake x\nnulis f(1, 2)\n',
         3, "butuh 1 isian, diwenehi 2"),
        ("balen_kliru",
         'fungsi f() -> utuh:\n    mbalekake "x"\nnulis f()\n',
         2, "mbalekake mbutuhake utuh, diwenehi tulisan"),
        ("balen_kosong",
         'fungsi f(n: utuh) -> utuh:\n    yen n > 0:\n        mbalekake\n    mbalekake n\n',
         3, "mbalekake mbutuhake utuh, diwenehi ()"),
        ("dalan_tanpa_balen",
         'fungsi f(n: utuh) -> utuh:\n    yen n > 0:\n        mbalekake n\n',
         1, "ana dalan sing rampung tanpa mbalekake"),
        ("balen_njaba_fungsi", 'mbalekake 1\n', 1, "mung oleh ing njero fungsi"),
        ("parameter_ganda",
         'fungsi f(x: utuh, x: tulisan):\n    nulis x\n',
         1, "ditulis kaping pindho"),
        ("silihan_owah_saka_biasa",
         'fungsi f(x: &owah utuh):\n    *x = 1\niki n = 0\nf(&n)\n',
         4, "mbutuhake &owah utuh, diwenehi &utuh"),
        ("deref_ora_silihan", 'iki n = 1\nnulis *n\n', 2, "mbutuhake silihan, diwenehi utuh"),
        ("tetepan_silihan_biasa",
         'fungsi f(x: &utuh):\n    *x = 1\n', 2, "mbutuhake &owah utuh"),
        ("balen_silihan_ora_cetha",
         'fungsi f(a: &tulisan, b: &tulisan) -> &tulisan:\n    mbalekake a\n',
         1, "durung duwe jeneng lifetime"),
        ("silihan_njero_dhaptar",
         'fungsi f(d: dhaptar<&tulisan>):\n    nulis 1\n', 1, "durung duwe jeneng lifetime"),
        ("wangun_perangan_kliru",
         'wangun Titik:\n    x: utuh\niki t = Titik { x: "siji" }\n',
         3, "mbutuhake utuh, diwenehi tulisan"),
        ("wangun_kurang",
         'wangun Titik:\n    x: utuh\n    y: utuh\niki t = Titik { x: 1 }\n',
         4, "kurang perangan: y"),
        ("wangun_ora_ana",
         'wangun Titik:\n    x: utuh\niki t = Titik { x: 1, z: 2 }\n',
         3, "ora duwe perangan 'z'"),
        ("akses_ora_ana",
         'wangun Titik:\n    x: utuh\niki t = Titik { x: 1 }\nnulis t.y\n',
         4, "ora duwe perangan 'y'"),
        ("akses_utuh", 'iki n = 1\nnulis n.x\n', 2, "mbutuhake wangun, diwenehi utuh"),
        ("wangun_muter",
         'wangun A:\n    b: B\nwangun B:\n    a: A\nnulis 1\n',
         1, "ukurane tanpa wates"),
        ("wangun_sambungan",
         'wangun Sesi:\n    klien: sambungan\nnulis 1\n',
         1, "durung oleh sambungan utawa panyimpen"),
        ("varian_ganda",
         'pamilih K:\n    Siap\n    Siap\nnulis 1\n',
         3, "ditulis kaping pindho"),
        ("varian_kliru",
         'pamilih K:\n    Siap\n    Gagal(tulisan)\niki k = K.Gagal(1)\n',
         4, "mbutuhake tulisan, diwenehi utuh"),
        ("varian_cacah",
         'pamilih K:\n    Loro(utuh, tulisan)\niki k = K.Loro(1)\n',
         3, "butuh 2 isian, diwenehi 1"),
        ("cocogake_kurang",
         'pamilih K:\n    Siap\n    Gagal(tulisan)\niki k = K.Siap\n'
         'cocogake k:\n    Siap: nulis 1\n',
         5, "durung nutup kabeh varian, kurang: Gagal"),
        ("cocogake_ikatan",
         'pamilih K:\n    Loro(utuh, tulisan)\niki k = K.Loro(1, "x")\n'
         'cocogake k:\n    Loro(n): nulis n\n',
         4, "mbutuhake 2 ikatan"),
        ("cocogake_pola_kliru",
         'cocogake 1:\n    "siji": nulis 1\n    _: nulis 2\n',
         1, "mbutuhake utuh, diwenehi tulisan"),
        ("cocogake_tanpa_liyane",
         'cocogake 1:\n    1: nulis 1\n', 1, "butuh pang '_'"),
        ("dhaptar_campur", 'iki d = [1, "loro"]\n', 1, "isi dhaptar mbutuhake utuh"),
        ("dhaptar_kosong_tanpa_kahanan", 'iki d = []\n', 1, "durung cetha"),
        ("tambah_kliru", 'iki d = [1]\ntambah(d, "loro")\n', 2, "mbutuhake utuh, diwenehi tulisan"),
        ("indeks_pecahan", 'iki d = [1]\nnulis d[0.5]\n', 2, "ora dicampur dhewe"),
        ("indeks_tulisan", 'iki s = "halo"\nnulis s[0]\n', 2, "mbutuhake dhaptar utawa peta"),
        ("peta_kunci_pecahan", 'iki m = {1.5: 2}\n', 1, "kunci peta ora bisa pecahan"),
        ("peta_isi_campur", 'iki m = {"a": 1, "b": "loro"}\n', 1, "isi peta mbutuhake utuh"),
        ("peta_indeks_kliru", 'iki m = {"a": 1}\nnulis m[1]\n', 2, "kunci peta mbutuhake tulisan"),
        ("lebokake_kliru", 'iki m = {"a": 1}\nlebokake(m, "b", "loro")\n', 2, "mbutuhake utuh"),
        ("jupuk_dudu_peta", 'nulis jupuk([1], 0)\n', 1, "mbutuhake peta"),
        ("asil_tanpa_kahanan", 'iki a = Kasil(1)\n', 1, "durung cetha"),
        ("oraana_tanpa_kahanan", 'iki a = OraAna\n', 1, "durung cetha"),
        ("asil_kliru",
         'iki a: asil<utuh, tulisan> = Kasil("siji")\n', 1, "mbutuhake utuh"),
        ("tandha_pitakon_njaba",
         'fungsi f() -> utuh:\n    iki a: asil<utuh, tulisan> = Kasil(1)\n    mbalekake a?\n',
         3, "'?' ing asil<utuh, tulisan>"),
        ("tandha_pitakon_galat_beda",
         'fungsi f() -> asil<utuh, utuh>:\n    iki a: asil<utuh, tulisan> = Kasil(1)\n'
         '    iki n = a?\n    mbalekake Kasil(n)\n',
         3, "mbutuhake utuh, diwenehi tulisan"),
        ("jembar_silihan",
         'wadah n: utuh = 0\niki r = &n\n', 2, "ora bisa disilih"),
        ("jembar_tetepan_kliru",
         'wadah n: utuh = 0\nn = "x"\n', 2, "mbutuhake utuh, diwenehi tulisan"),
        ("jembar_literal_kliru",
         'wadah n: utuh = "x"\n', 1, "literal sing cocog"),
        ("bawaan_turu", 'turu("suwe")\n', 1, "mbutuhake pecahan, diwenehi tulisan"),
        ("bawaan_aksara", 'nulis aksara("halo", 1.5)\n', 1, "ora dicampur dhewe"),
        ("bawaan_cacah", 'nulis waca_berkas()\n', 1, "butuh 1 isian, diwenehi 0"),
        ("dawa_utuh", 'nulis dawa(42)\n', 1, "'dawa' mbutuhake tulisan, dhaptar, utawa peta"),
        ("konversi_kliru", 'nulis dadi_utuh(bener)\n', 1, "mbutuhake utuh, pecahan, utawa tulisan"),
        ("dhata_kliru",
         'nganggo dhata\niki t = dhata.saka_csv(42)\n', 2, "mbutuhake tulisan, diwenehi utuh"),
        ("dhata_cacah",
         'nganggo dhata\niki t = dhata.saka_csv("a", "b")\n', 2, "butuh 1 isian, diwenehi 2"),
        ("gambar_swara_kliru",
         'nganggo gambar_swara\nnulis gambar_swara.owahi_ukuran("a", "b", "gedhe", 64)\n',
         2, "mbutuhake pecahan, diwenehi tulisan"),
        ("pandeleng_kliru",
         'nganggo pandeleng\npandeleng.jendela("utama", "Judhul", "amba", 480)\n',
         2, "mbutuhake pecahan, diwenehi tulisan"),
        ("pandeleng_callback",
         'nganggo pandeleng\nfungsi klik(x: utuh):\n    nulis x\n'
         'pandeleng.tombol("utama", "t", "Klik", klik)\n',
         4, "tanpa parameter"),
        ("jagad_maya_kliru",
         'nganggo jagad_maya\nnulis jagad_maya.lakokake("a.js", "suwe")\n',
         2, "mbutuhake pecahan, diwenehi tulisan"),
        ("webkit_kliru",
         'nganggo webkit\nwebkit.bukak("utama", 42)\n',
         2, "mbutuhake tulisan, diwenehi utuh"),
        ("webkit_prentah_tanpa_balen",
         'nganggo webkit\nfungsi prentah(data: tulisan) -> tulisan:\n    nulis data\n'
         'webkit.ndhaptarake_prentah("utama", "x", prentah)\n',
         4, "(data: tulisan) -> tulisan"),
        ("layanan_ketat",
         'nganggo layanan\nfungsi nangani(klien: sambungan, p: panjaluk):\n    nulis 1\n'
         'layanan.layani_https(8443.0, "a.crt", "a.key", nangani)\n',
         4, "ora dicampur dhewe"),
        ("layanan_kliru",
         'nganggo layanan\nnulis layanan.cacah_bageyan("dudu panjaluk")\n',
         2, "mbutuhake panjaluk, diwenehi tulisan"),
        ("layanan_dhaptar_kliru",
         'nganggo layanan\nfungsi f() -> asil<utuh, tulisan>:\n'
         '    iki db = layanan.bukak_panyimpen(":memory:")?\n'
         '    mbalekake layanan.lakokake(db, "SELECT ?", [1])\n',
         4, "isi dhaptar mbutuhake tulisan"),
    ]
    for jeneng, sumber, baris, bageyan in kasus:
        u.galat(jeneng, sumber, baris, bageyan)

    # Ikatan pola duwe jinising muatane tenan, dudu jinising bebas.
    u.galat("ikatan_utuh_kliru",
            'pamilih K:\n    Etungan(utuh)\niki k = K.Etungan(1)\n'
            'cocogake k:\n    Etungan(n): nulis n + 1.5\n',
            5, "ora dicampur dhewe")

    # ---------- antar modul: galat nuduhake layang asale ----------
    d = w / "modul_isian"; d.mkdir()
    (d / "alat.jowo").write_text(
        'iki WATES: utuh = 42\nwangun Titik:\n    x: utuh\n'
        'fungsi pindho(n: utuh) -> utuh:\n    mbalekake n * 2\n')
    u.galat("modul_isian_kliru",
            'nganggo "alat.jowo" dadi alat\nnulis alat.pindho("siji")\n',
            2, "mbutuhake utuh, diwenehi tulisan", wadhah=d)
    u.galat("modul_wangun_kliru",
            'nganggo "alat.jowo" dadi alat\niki t = alat.Titik { x: "siji" }\n',
            2, "mbutuhake utuh, diwenehi tulisan", wadhah=d)
    u.galat("modul_tetepan_kliru",
            'nganggo "alat.jowo" dadi alat\niki s: tulisan = alat.WATES\n',
            2, "mbutuhake tulisan, diwenehi utuh", wadhah=d)

    d = w / "modul_njero"; d.mkdir()
    alat = d / "alat.jowo"
    alat.write_text('fungsi f() -> utuh:\n    mbalekake "saka modul"\n')
    u.galat("modul_galat_njero",
            'nganggo "alat.jowo" dadi alat\nnulis alat.f()\n',
            2, "mbalekake mbutuhake utuh, diwenehi tulisan",
            wadhah=d, layang_galat=alat)

    d = w / "modul_tetepan"; d.mkdir()
    alat = d / "alat.jowo"
    alat.write_text('iki WATES: utuh = "patang puluh"\n')
    u.galat("modul_tetepan_anotasi",
            'nganggo "alat.jowo" dadi alat\nnulis alat.WATES\n',
            1, "mbutuhake utuh, diwenehi tulisan",
            wadhah=d, layang_galat=alat)

    d = w / "modul_negatif"; d.mkdir()
    (d / "alat.jowo").write_text('iki MINUS = -(42)\niki PECAHAN = -(1.5)\n')
    p = d / "utama.jowo"
    p.write_text('nganggo "alat.jowo" dadi alat\nnulis alat.MINUS, alat.PECAHAN\n')
    r = subprocess.run([str(JOWO), str(p), "-o", str(d / "utama")],
                       capture_output=True, text=True)
    weton = subprocess.run([str(d / "utama")], capture_output=True, text=True) if r.returncode == 0 else None
    priksa("modul_tetepan_negatif", weton is not None and weton.stdout == "-42 -1.5\n",
           r.stdout + r.stderr)

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    print("TYPECK KABEH LULUS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
