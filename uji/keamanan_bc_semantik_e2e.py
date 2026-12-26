#!/usr/bin/env python3
"""E2E semantik B-05..B-08 audit Hansip/memori (Jowo v0.38.0).

- B-05: bareng tidak reentrant. waca_bareng/pasang_bareng/
  owahi_bareng pada bareng yang sama (termasuk alias salinan
  dan lewat cekelan) dari dalam fungsi owahi_bareng adalah
  trap jelas keluar 101, bukan deadlock atau nilai lama.
  Bareng lain dan akses sesudah owahi_bareng tetap boleh.
- B-06: penetapan tempat (indeks dhaptar/peta, perangan,
  perangan bersarang, deref) yang sisi kanannya mengubah wadah
  tempat itu ditolak Hansip seragam dengan pesan + Ndandani.
  Perangan kapisah, baca biasa, dan penetapan variabel utuh
  tetap boleh.
- B-07: kanggo saben atas dhaptar ber-isi Pungkasan/interior
  memindahkan dhaptarnya dan memungkasi tiap elemen tepat
  sekali (juga di async); dhaptar biasa snapshot dan tetap
  bisa dipakai. Pakai-setelah-pindah menyebut pemindahan itu.
- B-08: BisaSalin adalah sifat pegangan: bareng/pangirim/
  panampa/atom_utuh selalu BisaSalin berapa pun isinya;
  kothak/owah_njero/kunci_waca/tandha_atom tetap tidak.
  Matriks BisaKirim/BisaBareng interior sesuai padanan Rust,
  termasuk kunci_waca<owah_njero> yang keduanya tidak.

Binari utama: argumen pertama, $JOWO_BIN, $JOWO, atau asil/jowo.
Lakokake: python3 uji/keamanan_bc_semantik_e2e.py
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1] if len(sys.argv) > 1
            else os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
            or OYOD / "asil" / "jowo")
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
        self.env = dict(os.environ)
        self.env.setdefault("JOWO_PUSTAKA", str(OYOD / "pustaka"))

    def _tulis(self, sumber):
        self.n += 1
        p = self.w / f"kasus{self.n}.jowo"
        p.write_text(sumber)
        return p

    def _kompile(self, jeneng, sumber):
        p = self._tulis(sumber)
        binari = self.w / f"bin{self.n}"
        r = subprocess.run([str(JOWO), str(p), "-o", str(binari)],
                           capture_output=True, text=True, timeout=300,
                           env=self.env)
        return r, binari

    def mlaku(self, jeneng, sumber, dikarepake):
        r, binari = self._kompile(jeneng, sumber)
        if r.returncode != 0:
            priksa(jeneng, False, r.stdout + r.stderr)
            return
        r = subprocess.run([str(binari)], capture_output=True, text=True,
                           timeout=60, env=self.env)
        priksa(jeneng, r.returncode == 0 and r.stdout == dikarepake,
               f"dikarepake {dikarepake!r}, entuk kode {r.returncode} "
               f"{r.stdout!r} {r.stderr!r}")

    def trap(self, jeneng, sumber, bageyan):
        r, binari = self._kompile(jeneng, sumber)
        if r.returncode != 0:
            priksa(jeneng, False, r.stdout + r.stderr)
            return
        r = subprocess.run([str(binari)], capture_output=True, text=True,
                           timeout=60, env=self.env)
        priksa(jeneng, r.returncode == 101
               and bageyan in (r.stdout + r.stderr),
               f"kode {r.returncode}, weton {r.stdout!r} {r.stderr!r}")

    def ditolak(self, jeneng, sumber, bageyan):
        r, _binari = self._kompile(jeneng, sumber)
        weton = r.stdout + r.stderr
        priksa(jeneng, r.returncode != 0 and bageyan in weton,
               f"kode {r.returncode}, weton {weton[:800]!r}")


BERKAS = """\
wangun Berkas:
    jeneng: tulisan
nglakoni Pungkasan kanggo Berkas:
    fungsi pungkasan(&owah awake):
        nulis "tutup", awake.jeneng
"""


def main():
    with tempfile.TemporaryDirectory() as td:
        u = Uji(Path(td))

        # ---- B-05 bareng reentry -------------------------------------
        u.trap("b05-waca-ing-owahi", """\
iki b = gawe_bareng(1)
nulis owahi_bareng(b, fungsi (x: utuh) -> utuh: waca_bareng(b))
""", "bareng diwaca maneh nalika owahi_bareng isih mlaku")
        u.trap("b05-owahi-ing-owahi", """\
iki b = gawe_bareng(1)
nulis owahi_bareng(b, fungsi (x: utuh) -> utuh: owahi_bareng(b, fungsi (y: utuh) -> utuh: y + 1))
""", "bareng diowahi maneh nalika owahi_bareng isih mlaku")
        u.trap("b05-pasang-ing-owahi", """\
iki b = gawe_bareng(1)
fungsi pasang(x: bareng<utuh>) -> utuh:
    pasang_bareng(x, 99)
    mbalekake 5
nulis owahi_bareng(b, fungsi (x: utuh) -> utuh: pasang(b))
""", "bareng dipasang maneh nalika owahi_bareng isih mlaku")
        u.trap("b05-alias-salinan", """\
iki b = gawe_bareng(1)
iki c = salinan(b)
nulis owahi_bareng(b, fungsi (x: utuh) -> utuh: waca_bareng(c))
""", "ora oleh mlebu maneh")
        u.trap("b05-pembantu-alias", """\
iki b = gawe_bareng(1)
fungsi waca_alias(x: bareng<utuh>) -> utuh:
    mbalekake waca_bareng(x)
nulis owahi_bareng(b, fungsi (x: utuh) -> utuh: waca_alias(b))
""", "ora oleh mlebu maneh")
        u.mlaku("b05-bareng-liya-oleh", """\
iki b = gawe_bareng(1)
iki c = gawe_bareng(2)
nulis owahi_bareng(b, fungsi (x: utuh) -> utuh: waca_bareng(c))
nulis owahi_bareng(b, fungsi (x: utuh) -> utuh: x + 10)
nulis waca_bareng(b)
pasang_bareng(b, 7)
nulis waca_bareng(b)
""", "2\n12\n12\n7\n")

        # ---- B-06 penetapan tempat -----------------------------------
        rusak_dhaptar = """\
fungsi rusak(x: &owah dhaptar<utuh>) -> utuh:
    *x = [9]
    mbalekake 7
"""
        u.ditolak("b06-indeks-dhaptar", rusak_dhaptar + """\
iki d = [1, 2, 3]
d[2] = rusak(&owah d)
nulis d
""", "sisih tengen tetepan ora oleh ngowahi")
        u.ditolak("b06-indeks-peta", """\
iki m = {"a": 1, "b": 2}
fungsi rusak(x: &owah peta<tulisan, utuh>) -> utuh:
    busak(*x, "a")
    mbalekake 7
m["a"] = rusak(&owah m)
nulis m
""", "sisih tengen tetepan ora oleh ngowahi")
        u.ditolak("b06-perangan", """\
wangun S:
    a: utuh
    b: utuh
fungsi rusak(x: &owah S) -> utuh:
    (*x).a = 99
    mbalekake 7
iki s = S{a: 1, b: 2}
s.a = rusak(&owah s)
nulis s.a, s.b
""", "sisih tengen tetepan ora oleh ngowahi")
        u.ditolak("b06-perangan-bersarang", rusak_dhaptar + """\
wangun Njaba:
    njero: dhaptar<utuh>
iki s = Njaba{njero: [1, 2, 3]}
s.njero[2] = rusak(&owah s.njero)
nulis s.njero
""", "sisih tengen tetepan ora oleh ngowahi")
        u.ditolak("b06-deref", """\
iki x = 1
fungsi rusak(y: &owah utuh) -> utuh:
    *y = 99
    mbalekake 7
iki m = &owah x
*m = rusak(&owah x)
nulis x
""", "sisih tengen tetepan ora oleh ngowahi")
        u.ditolak("b06-pegangan-owah", rusak_dhaptar + """\
iki d = [1, 2, 3]
iki m = &owah d
d[2] = rusak(m)
nulis d
""", "sisih tengen tetepan ora oleh ngowahi")
        u.ditolak("b06-indeks-ekspresi", """\
iki d = [1, 2, 3]
fungsi rusak(x: &owah dhaptar<utuh>) -> utuh:
    tambah(*x, 99)
    mbalekake 0
d[rusak(&owah d)] = 9
nulis d
""", "indeks tetepan ora oleh maca")
        # Perangan wangun panggone tetep: cara &owah awake
        # implisit oleh (idiom p.perangan = fungsi(p) ing
        # kompiler dhewe); sing ditolak ing perangan mung
        # &owah cetha/pegangan/builtin pengubah.
        u.mlaku("b06-cara-owah-perangan-oleh", """\
wangun S:
    a: utuh
    b: utuh
nglakoni S:
    fungsi owah_bali(&owah awake) -> utuh:
        awake.b = 99
        mbalekake 7
iki s = S{a: 1, b: 2}
s.a = s.owah_bali()
nulis s.a, s.b
""", "7 99\n")
        u.ditolak("b06-cara-owah-indeks", """\
wangun S:
    d: dhaptar<utuh>
nglakoni S:
    fungsi owah_bali(&owah awake) -> utuh:
        awake.d = [9]
        mbalekake 7
iki s = S{d: [1, 2, 3]}
s.d[2] = s.owah_bali()
nulis s.d
""", "sisih tengen tetepan ora oleh ngowahi")
        u.mlaku("b06-perangan-kapisah-oleh", """\
wangun S:
    a: utuh
    b: utuh
fungsi rusak(x: &owah utuh) -> utuh:
    *x = 99
    mbalekake 7
iki s = S{a: 1, b: 2}
s.a = rusak(&owah s.b)
nulis s.a, s.b
""", "7 99\n")
        u.mlaku("b06-maca-oleh", """\
iki d = [1, 2, 3]
fungsi waca(x: &dhaptar<utuh>) -> utuh:
    mbalekake dawa(*x)
d[0] = waca(&d)
d[1] = dawa(d)
nulis d
""", "[3, 3, 3]\n")
        u.mlaku("b06-variabel-utuh-oleh", rusak_dhaptar + """\
iki d = [1, 2, 3]
iki n = rusak(&owah d)
d[0] = n
nulis d
""", "[7]\n")

        # ---- B-07 iterasi kanggo saben -------------------------------
        u.mlaku("b07-pungkasan-mindhah", BERKAS + """\
iki d = [Berkas{jeneng: "x"}, Berkas{jeneng: "y"}]
kanggo b ing d:
    nulis "ing", b.jeneng
nulis "rampung"
""", "ing x\ntutup x\ning y\ntutup y\nrampung\n")
        u.ditolak("b07-pungkasan-sawise-dipindah", BERKAS + """\
iki d = [Berkas{jeneng: "x"}]
kanggo b ing d:
    nulis "ing", b.jeneng
nulis dawa(d)
""", "dienggo sawise dipindah dening kanggo saben")
        u.mlaku("b07-biasa-snapshot", """\
iki d = [1, 2]
kanggo x ing d:
    tambah(d, 99)
    nulis x
nulis dawa(d)
""", "1\n2\n4\n")
        u.mlaku("b07-sumber-sauntara", BERKAS + """\
fungsi gawe() -> dhaptar<Berkas>:
    mbalekake [Berkas{jeneng: "x"}]
kanggo b ing gawe():
    nulis "ing", b.jeneng
nulis "rampung"
""", "ing x\ntutup x\nrampung\n")
        u.mlaku("b07-async-pungkasan", BERKAS + """\
bebarengan fungsi utama() -> utuh:
    iki d = [Berkas{jeneng: "x"}, Berkas{jeneng: "y"}]
    kanggo b ing d:
        ngenteni turu_milidhetik(1)
        nulis "ing", b.jeneng
    mbalekake 0
nulis lakokake_bebarengan(utama())
""", "ing x\ntutup x\ning y\ntutup y\n0\n")
        u.mlaku("b07-isi-maneh-sawise", BERKAS + """\
iki d = [Berkas{jeneng: "x"}]
kanggo b ing d:
    nulis "ing", b.jeneng
d = [Berkas{jeneng: "z"}]
nulis dawa(d)
""", "ing x\ntutup x\n1\ntutup z\n")

        # ---- B-08 BisaSalin pegangan + matriks Kirim/Bareng ----------
        u.mlaku("b08-salinan-bareng-interior", """\
iki b = gawe_bareng(gawe_owah_njero(1))
iki c = salinan(b)
pasang_bareng(c, gawe_owah_njero(2))
nulis "ok"
""", "ok\n")
        u.mlaku("b08-salinan-saluran-interior", """\
iki (kirim, tampa) = gawe_saluran<owah_njero<utuh>>()
iki kirim2 = salinan(kirim)
nulis kirim_saluran(kirim2, gawe_owah_njero(3))
tutup_pangirim(kirim)
tutup_pangirim(kirim2)
iki isi = tampa_saluran(tampa)
cocogake isi:
    Ana(o): nulis karo_waca_owah_njero(o, fungsi (r: &utuh) -> utuh: *r)
    OraAna: nulis "ora ana"
""", "true\n3\n")
        katon = """\
fungsi katon_kirim<T: BisaKirim>(x: T) -> bolean:
    mbalekake bener
fungsi katon_bareng<T: BisaBareng>(x: T) -> bolean:
    mbalekake bener
fungsi katon_kirim_pungkasan<T: BisaKirim lan Pungkasan>(x: T) -> bolean:
    mbalekake bener
fungsi katon_bareng_pungkasan<T: BisaBareng lan Pungkasan>(x: T) -> bolean:
    mbalekake bener
"""
        u.mlaku("b08-bareng-interior-kirim-bareng", katon + """\
nulis katon_kirim(gawe_bareng(gawe_owah_njero(1)))
nulis katon_bareng(gawe_bareng(gawe_owah_njero(1)))
nulis katon_bareng(gawe_bareng(gawe_kothak(1)))
nulis katon_kirim_pungkasan(gawe_kunci_waca(gawe_bareng(1)))
nulis katon_bareng_pungkasan(gawe_kunci_waca(gawe_bareng(1)))
""", "true\ntrue\ntrue\ntrue\ntrue\n")
        u.mlaku("b08-interior-kirim", katon + """\
nulis katon_kirim_pungkasan(gawe_owah_njero(1))
nulis katon_kirim_pungkasan(gawe_kothak(1))
nulis katon_bareng_pungkasan(gawe_kunci_waca(1))
nulis katon_bareng_pungkasan(gawe_tandha_atom(bener))
""", "true\ntrue\ntrue\ntrue\n")
        u.ditolak("b08-owah-njero-ora-bareng", katon + """\
nulis katon_bareng_pungkasan(gawe_owah_njero(1))
""", "ora netepi wates BisaBareng")
        u.ditolak("b08-kothak-ora-bareng", katon + """\
nulis katon_bareng_pungkasan(gawe_kothak(1))
""", "ora netepi wates BisaBareng")
        u.ditolak("b08-kunci-owah-ora-kirim", katon + """\
nulis katon_kirim_pungkasan(gawe_kunci_waca(gawe_owah_njero(1)))
""", "ora netepi wates BisaKirim")
        u.ditolak("b08-kunci-owah-ora-bareng", katon + """\
nulis katon_bareng_pungkasan(gawe_kunci_waca(gawe_owah_njero(1)))
""", "ora netepi wates BisaBareng")
        u.ditolak("b08-kothak-ora-salin", """\
iki k = gawe_kothak(1)
iki k2 = salinan(k)
nulis waca_kothak(k2)
""", "ora oleh kanggo kothak<utuh>")
        u.ditolak("b08-kunci-ora-salin", """\
iki k = gawe_kunci_waca(1)
iki k2 = salinan(k)
nulis "ok"
""", "ora oleh kanggo kunci_waca<utuh>")
        u.ditolak("b08-waca-bareng-isi-interior", """\
iki b = gawe_bareng(gawe_owah_njero(1))
nulis waca_bareng(b)
""", "'waca_bareng' nyalin isi owah_njero<utuh> sing ora BisaSalin")

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
