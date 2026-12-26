#!/usr/bin/env python3
"""E2E bita mentah jawascript v0.25.0: waca_bita, ukuran_berkas,
waca_bita_bageyan, simpen_bita, ganti_bita_bageyan.

Sing dipriksa: kabeh 256 bita lan UTF-8 sing ora sah persis (roundtrip
dituduh berkas ing panyimpen, dudu mung weton), kosong, acak
deterministik, kaca/bageyan ing wates (cendhak ing pungkasan, kosong,
negatif, ngliwati ukuran), wates 8 MiB wutuh lan 1 MiB bageyan persis
ing wates lan sak bita ndhuwure, ilang/wadhah/FIFO/symlink/izin,
simpen atomik (izin lawas digawa, bit bisa-dilakokake ora ditambah,
gagal ninggal asline wutuh lan ora ana sauntara keri, isi njaba
0..255 ditolak), ganti bageyan berkas sing luwih gedhe tinimbang wates
waca wutuh (nindhes/nyisipake/mbusak/nambah/motong), silihan (dhaptar
lan dalan isih bisa dienggo, jembar disilih ing panggone, isian liya
sing ngowahi jembar dietung dhisik), `?`/cocogake, fungsi lokal
sing jenenge padha menang, lan jinising kliru ditolak jowo dhewe
(rustc palsu ora tau ditimbali).

Uji izin dilakokake minangka `nobody` yen uji iki mlaku minangka root
(root ngliwati izin, dadi tanpa kuwi uji-ne ngapusi); yen ora ana
nobody, bageyan kuwi DILEWATI mawa sebab.

Lakokake: python3 uji/bita_e2e.py
"""
import os
import pwd
import random
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
WUTUH = 8 * 1024 * 1024
BAGEYAN = 1024 * 1024
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def etung(isi):
    """Padha karo etungan ing program Jowo ing ngisor."""
    g = 0
    for i, b in enumerate(isi):
        g = (g + b * (i % 1009 + 1)) % 1000000007
    return g


SUMBER = '''wadah kaca: dhaptar<utuh> = []

fungsi tuduh_d(jeneng: tulisan, a: asil<dhaptar<utuh>, tulisan>):
    cocogake a:
        Kasil(d):
            iki g = 0
            iki i = 0
            nalika i < dawa(d):
                g = (g + d[i] * (i % 1009 + 1)) % 1000000007
                i = i + 1
            nulis jeneng, "KASIL", dawa(d), g
        Kliru(e): nulis jeneng, "KLIRU", e

fungsi tuduh_u(jeneng: tulisan, a: asil<utuh, tulisan>):
    cocogake a:
        Kasil(n): nulis jeneng, "KASIL", n
        Kliru(e): nulis jeneng, "KLIRU", e

fungsi bita_argumen(wiwit: utuh) -> dhaptar<utuh>:
    iki d: dhaptar<utuh> = []
    iki i = wiwit
    nalika i < cacah_argumen():
        tambah(d, tulisan_dadi_utuh(argumen(i)))
        i = i + 1
    mbalekake d

fungsi bita_akeh(cacah: utuh) -> dhaptar<utuh>:
    iki d: dhaptar<utuh> = []
    iki i = 0
    nalika i < cacah:
        tambah(d, i % 256)
        i = i + 1
    mbalekake d

fungsi salin() -> asil<utuh, tulisan>:
    iki saka = argumen(1)
    iki isi = waca_bita(saka)?
    iki n = simpen_bita(argumen(2), isi)?
    nulis "isih", dawa(isi), saka
    mbalekake Kasil(n)

fungsi silihan():
    iki dalan = argumen(1)
    iki d = [0, 255, 65]
    iki r = &d
    tuduh_u("simpen", simpen_bita(dalan, d))
    nulis "isih", dawa(d), d[1], r[2]
    tuduh_d("waca", waca_bita(dalan))
    tuduh_u("ukuran", ukuran_berkas(dalan))
    nulis "dalan-isih", dalan

fungsi owahi_kaca() -> utuh:
    tambah(kaca, 9)
    mbalekake 0

fungsi jembar_mlaku() -> asil<utuh, tulisan>:
    kaca = waca_bita_bageyan(argumen(1), 2, 4)?
    kaca[0] = 200
    iki n = simpen_bita(argumen(2), kaca)?
    iki m = ganti_bita_bageyan(argumen(1), owahi_kaca(), 0, kaca)?
    nulis "jembar", n, m, dawa(kaca), kaca[0], kaca[4]
    mbalekake Kasil(m)

cocogake argumen(0):
    "waca": tuduh_d("waca", waca_bita(argumen(1)))
    "ukuran": tuduh_u("ukuran", ukuran_berkas(argumen(1)))
    "bageyan": tuduh_d("bageyan", waca_bita_bageyan(argumen(1), tulisan_dadi_utuh(argumen(2)), tulisan_dadi_utuh(argumen(3))))
    "simpen": tuduh_u("simpen", simpen_bita(argumen(1), bita_argumen(2)))
    "simpen-akeh": tuduh_u("simpen", simpen_bita(argumen(1), bita_akeh(tulisan_dadi_utuh(argumen(2)))))
    "ganti": tuduh_u("ganti", ganti_bita_bageyan(argumen(1), tulisan_dadi_utuh(argumen(2)), tulisan_dadi_utuh(argumen(3)), bita_argumen(4)))
    "ganti-akeh": tuduh_u("ganti", ganti_bita_bageyan(argumen(1), 0, 0, bita_akeh(tulisan_dadi_utuh(argumen(2)))))
    "salin": tuduh_u("salin", salin())
    "silihan": silihan()
    "jembar": tuduh_u("jembar-asil", jembar_mlaku())
    _: nulis_galat("prentah ora dikenal")
'''


class Uji:
    def __init__(self, w):
        self.w = w
        layang = w / "bita.jowo"
        layang.write_text(SUMBER)
        r = subprocess.run([str(JOWO), str(layang), "-o", str(w / "bita")],
                           capture_output=True, text=True)
        priksa("program bita dikompile", r.returncode == 0, r.stdout + r.stderr)
        self.binari = w / "bita"
        self.binari.chmod(0o755)
        # Root ngliwati izin: uji izin mudhun dadi nobody yen bisa.
        self.pangguna_izin = None
        if os.geteuid() == 0:
            try:
                pwd.getpwnam("nobody")
                self.pangguna_izin = "nobody"
            except KeyError:
                pass

    def mlaku(self, *argumen, pangguna=None):
        r = subprocess.run([str(self.binari), *map(str, argumen)],
                           capture_output=True, text=True, timeout=120,
                           user=pangguna)
        return r.stdout + r.stderr

    def kasil_d(self, jeneng, isi, *argumen, pangguna=None):
        weton = self.mlaku(*argumen, pangguna=pangguna)
        karep = f"KASIL {len(isi)} {etung(isi)}"
        priksa(jeneng, karep in weton, f"dikarepake {karep!r}, entuk {weton!r}")
        return weton

    def kasil_u(self, jeneng, n, *argumen, pangguna=None):
        weton = self.mlaku(*argumen, pangguna=pangguna)
        priksa(jeneng, f"KASIL {n}\n" in weton or weton.rstrip().endswith(f"KASIL {n}"),
               f"dikarepake KASIL {n}, entuk {weton!r}")
        return weton

    def kliru(self, jeneng, bageyan, *argumen, pangguna=None):
        weton = self.mlaku(*argumen, pangguna=pangguna)
        priksa(jeneng, "KLIRU" in weton and bageyan in weton,
               f"dikarepake KLIRU ... {bageyan!r}, entuk {weton!r}")
        return weton


def uji_dhasar(u, w):
    kabeh = bytes(range(256)) * 3 + b"\x00\xff\xfe\x80\xc3\x28A\x00"
    (w / "kabeh.bin").write_bytes(kabeh)
    u.kasil_d("kabeh 256 + UTF-8 ora sah persis", kabeh, "waca", w / "kabeh.bin")
    u.kasil_u("salin nganggo ? lan variabel isih urip", len(kabeh),
              "salin", w / "kabeh.bin", w / "salinan.bin")
    priksa("roundtrip berkas ing panyimpen persis",
           (w / "salinan.bin").read_bytes() == kabeh)
    priksa("berkas anyar ora ditambah bit bisa-dilakokake",
           not stat.S_IMODE((w / "salinan.bin").stat().st_mode) & 0o111,
           oct(stat.S_IMODE((w / "salinan.bin").stat().st_mode)))
    u.kasil_u("ukuran", len(kabeh), "ukuran", w / "kabeh.bin")

    (w / "kosong.bin").write_bytes(b"")
    u.kasil_d("kosong diwaca", b"", "waca", w / "kosong.bin")
    u.kasil_u("ukuran kosong", 0, "ukuran", w / "kosong.bin")
    u.kasil_d("bageyan kosong", b"", "bageyan", w / "kosong.bin", 0, 10)
    u.kasil_u("simpen kosong", 0, "simpen", w / "kosong2.bin")
    priksa("simpen kosong persis", (w / "kosong2.bin").read_bytes() == b"")

    acak = random.Random(42).randbytes(100003)
    (w / "acak.bin").write_bytes(acak)
    u.kasil_d("acak deterministik 100003", acak, "waca", w / "acak.bin")
    # Kaca editor: urut, kaca keri cendhak, lan siji ngliwati pungkasane.
    for wiwit in (0, 4096, 98304, 100000):
        u.kasil_d(f"kaca wiwit {wiwit}", acak[wiwit:wiwit + 4096],
                  "bageyan", w / "acak.bin", wiwit, 4096)
    u.kasil_d("bageyan cacah 0", b"", "bageyan", w / "acak.bin", 5, 0)
    u.kasil_d("wiwit persis pungkasan", b"", "bageyan", w / "acak.bin", len(acak), 10)
    u.kliru("wiwit ngliwati ukuran", "ngliwati ukuran berkas",
            "bageyan", w / "acak.bin", len(acak) + 1, 10)
    u.kliru("wiwit negatif", "ora oleh negatif", "bageyan", w / "acak.bin", -1, 10)
    u.kliru("cacah negatif", "ora oleh negatif", "bageyan", w / "acak.bin", 0, -1)

    weton = u.mlaku("silihan", w / "silihan.bin")
    priksa("dhaptar+dalan disilih, isih bisa dienggo (+ &d urip)",
           "simpen KASIL 3" in weton and "isih 3 255 65" in weton
           and f"waca KASIL 3 {etung(bytes([0, 255, 65]))}" in weton
           and "ukuran KASIL 3" in weton and "dalan-isih" in weton, weton)
    priksa("silihan persis ing panyimpen",
           (w / "silihan.bin").read_bytes() == bytes([0, 255, 65]))

    (w / "jembar.bin").write_bytes(bytes([10, 11, 12, 13, 14, 15, 16]))
    weton = u.mlaku("jembar", w / "jembar.bin", w / "jembar-weton.bin")
    priksa("jembar: kaca diowahi, isian liya dietung dhisik",
           "jembar 4 12 5 200 9" in weton, weton)
    priksa("jembar simpen persis",
           (w / "jembar-weton.bin").read_bytes() == bytes([200, 13, 14, 15]))
    priksa("jembar ganti persis (sisipan kalebu bita saka owahi_kaca)",
           (w / "jembar.bin").read_bytes()
           == bytes([200, 13, 14, 15, 9, 10, 11, 12, 13, 14, 15, 16]))


def uji_galat(u, w):
    (w / "wadhah").mkdir()
    for jeneng, prentah in (("waca", ("waca",)), ("ukuran", ("ukuran",)),
                            ("bageyan", ("bageyan", 0, 1))):
        dalan = w / "ora-ana.bin"
        u.kliru(f"{jeneng} ilang", "berkas ora ana",
                prentah[0], dalan, *prentah[1:])
        u.kliru(f"{jeneng} wadhah", "iku wadhah, dudu berkas",
                prentah[0], w / "wadhah", *prentah[1:])
    os.mkfifo(w / "fifo")
    u.kliru("FIFO ditolak tanpa nggantung", "dudu berkas biyasa", "waca", w / "fifo")
    u.kliru("ganti ilang", "berkas ora ana", "ganti", w / "ora-ana.bin", 0, 0, 65)
    u.kliru("ganti wadhah", "iku wadhah", "ganti", w / "wadhah", 0, 0, 65)
    u.kliru("simpen wadhah", "iku wadhah", "simpen", w / "wadhah", 65)
    u.kliru("simpen induk ilang", "wadhah induke",
            "simpen", w / "ora" / "x.bin", 65)

    lawas = bytes([1, 2, 3, 4])
    (w / "ajeg.bin").write_bytes(lawas)
    u.kliru("bita 300 ditolak mawa indeks", "indeks 1 regane 300, kudu 0..255",
            "simpen", w / "ajeg.bin", 65, 300)
    u.kliru("bita -1 ditolak", "kudu 0..255", "simpen", w / "ajeg.bin", -1)
    u.kliru("ganti ngliwati ukuran", "ngliwati ukuran berkas",
            "ganti", w / "ajeg.bin", 3, 2, 65)
    u.kliru("ganti wiwit ngliwati", "ngliwati ukuran berkas",
            "ganti", w / "ajeg.bin", 5, 0, 65)
    u.kliru("ganti negatif", "ora oleh negatif", "ganti", w / "ajeg.bin", 0, -1, 65)
    priksa("gagal kabeh ninggal asline wutuh",
           (w / "ajeg.bin").read_bytes() == lawas)
    priksa("ora ana berkas sauntara keri",
           not [p for p in w.rglob("*jowo-sementara*")],
           [str(p) for p in w.rglob("*jowo-sementara*")])

    # Symlink: maca nututi, nyimpen nolak cetha (rename bakal ngganti
    # symlink-e dhewe), tujuane lan symlink-e ora owah.
    (w / "tujuan.bin").write_bytes(lawas)
    (w / "pranala.bin").symlink_to(w / "tujuan.bin")
    u.kasil_d("maca nututi symlink", lawas, "waca", w / "pranala.bin")
    u.kliru("simpen symlink ditolak", "iku symlink", "simpen", w / "pranala.bin", 65)
    u.kliru("ganti symlink ditolak", "iku symlink",
            "ganti", w / "pranala.bin", 0, 1, 65)
    priksa("symlink lan tujuane ajeg", (w / "pranala.bin").is_symlink()
           and (w / "tujuan.bin").read_bytes() == lawas)


def uji_izin(u, w):
    if os.geteuid() == 0 and u.pangguna_izin is None:
        print("LEWATI izin: root tanpa pangguna nobody ngliwati izin")
        return
    p = u.pangguna_izin
    d = w / "izin"
    d.mkdir()
    d.chmod(0o777)
    rahasia = d / "rahasia.bin"
    rahasia.write_bytes(b"\x01\x02")
    rahasia.chmod(0o000)
    u.kliru("maca tanpa izin", "izin ditolak", "waca", rahasia, pangguna=p)
    mung = d / "mung-diwaca.bin"
    mung.write_bytes(b"\x01\x02\x03")
    mung.chmod(0o444)
    u.kliru("simpen berkas mung-diwaca", "izin ditolak",
            "simpen", mung, 65, pangguna=p)
    u.kliru("ganti berkas mung-diwaca", "izin ditolak",
            "ganti", mung, 0, 1, 65, pangguna=p)
    priksa("mung-diwaca ajeg", mung.read_bytes() == b"\x01\x02\x03")
    # Wadhah mung-diwaca: berkase oleh ditulis nanging sauntara ora bisa
    # digawe — gagal atomik tenan, asline kudu wutuh.
    kakunci = w / "kakunci"
    kakunci.mkdir()
    njero = kakunci / "data.bin"
    njero.write_bytes(bytes([7, 8, 9]))
    njero.chmod(0o666)
    kakunci.chmod(0o555)
    try:
        u.kliru("simpen ing wadhah kakunci", "izin ditolak",
                "simpen", njero, 65, pangguna=p)
        u.kliru("ganti ing wadhah kakunci", "izin ditolak",
                "ganti", njero, 0, 1, 65, pangguna=p)
        priksa("gagal atomik ninggal asline wutuh",
               njero.read_bytes() == bytes([7, 8, 9]))
    finally:
        kakunci.chmod(0o755)
        rahasia.chmod(0o644)


def uji_simpen_ganti(u, w):
    berkas = w / "mode.bin"
    berkas.write_bytes(b"lawas")
    berkas.chmod(0o640)
    u.kasil_u("simpen nindhes", 3, "simpen", berkas, 0, 255, 65)
    priksa("izin 0o640 digawa persis",
           stat.S_IMODE(berkas.stat().st_mode) == 0o640,
           oct(stat.S_IMODE(berkas.stat().st_mode)))
    berkas.chmod(0o751)
    u.kasil_u("ganti nindhes padha dawa", 3, "ganti", berkas, 1, 1, 66)
    priksa("izin 0o751 digawa (bisa-dilakokake sing wis ana tetep)",
           stat.S_IMODE(berkas.stat().st_mode) == 0o751
           and berkas.read_bytes() == bytes([0, 66, 65]))

    d = w / "owah.bin"
    d.write_bytes(bytes([1, 2, 3, 4, 5]))
    u.kasil_u("nyisipake", 7, "ganti", d, 2, 0, 90, 91)
    priksa("sisipan persis", d.read_bytes() == bytes([1, 2, 90, 91, 3, 4, 5]))
    u.kasil_u("mbusak", 4, "ganti", d, 1, 3)
    priksa("busakan persis", d.read_bytes() == bytes([1, 3, 4, 5]))
    u.kasil_u("nambah ing pungkasan", 6, "ganti", d, 4, 0, 6, 0)
    priksa("tambahan persis", d.read_bytes() == bytes([1, 3, 4, 5, 6, 0]))
    u.kasil_u("motong", 2, "ganti", d, 2, 4)
    priksa("potongan persis", d.read_bytes() == bytes([1, 3]))
    u.kasil_u("ganti kabeh dadi kosong", 0, "ganti", d, 0, 2)
    u.kasil_u("nyisipake ing kosong", 2, "ganti", d, 0, 0, 255, 0)
    priksa("kosong dadi isi persis", d.read_bytes() == bytes([255, 0]))


def uji_wates(u, w):
    # Persis ing wates wutuh oleh; sak bita ndhuwure Kliru sing nyebut
    # ukurane, nanging ukuran/kaca/ganti tetep mlaku ing berkas kuwi.
    gedhe = bytes((i * 37 + 11) % 256 for i in range(WUTUH))
    (w / "wates.bin").write_bytes(gedhe)
    u.kasil_d("waca persis 8 MiB", gedhe, "waca", w / "wates.bin")
    u.kasil_d("bageyan persis 1 MiB", gedhe[12345:12345 + BAGEYAN],
              "bageyan", w / "wates.bin", 12345, BAGEYAN)
    u.kliru("bageyan 1 MiB + 1", "ngliwati wates 1048576",
            "bageyan", w / "wates.bin", 0, BAGEYAN + 1)
    with open(w / "wates.bin", "ab") as f:
        f.write(b"\xa5")
    u.kliru("waca 8 MiB + 1 ora dipotong", f"berkase {WUTUH + 1} bita",
            "waca", w / "wates.bin")
    u.kasil_u("ukuran ndhuwur wates waca", WUTUH + 1, "ukuran", w / "wates.bin")
    u.kasil_d("kaca pungkasan berkas gedhe", gedhe[-10:] + b"\xa5",
              "bageyan", w / "wates.bin", WUTUH - 10, 4096)
    # Simpen editor ing berkas sing ora mlebu waca_bita: siji bageyan
    # ing tengah, sisane kudu persis kaya asline.
    u.kasil_u("ganti ing berkas 8 MiB + 1", WUTUH + 1,
              "ganti", w / "wates.bin", 4000000, 4, 0, 255, 0, 255)
    asil = (w / "wates.bin").read_bytes()
    priksa("ganti gedhe persis, sisane ora owah",
           asil == gedhe[:4000000] + bytes([0, 255, 0, 255])
           + gedhe[4000004:] + b"\xa5")
    # simpen_bita wates-e 64 MiB wiwit v0.14.0 (waca tetep 8 MiB).
    u.kliru("simpen 64 MiB + 1", "ngliwati wates 67108864",
            "simpen-akeh", w / "kakehan.bin", 64 * 1024 * 1024 + 1)
    priksa("simpen kakehan ora gawe berkas", not (w / "kakehan.bin").exists())
    u.kliru("ganti bita anyar 1 MiB + 1", "ngliwati wates 1048576",
            "ganti-akeh", w / "wates.bin", BAGEYAN + 1)
    priksa("ganti kakehan ninggal asline",
           (w / "wates.bin").read_bytes() == asil)


def uji_jinising(u, w):
    tandha = w / "rustc-ditimbali"
    palsu = w / "rustc-palsu"
    palsu.write_text(f"#!/bin/sh\ntouch {tandha}\nexit 99\n")
    palsu.chmod(0o755)
    env = dict(os.environ, RUSTC=str(palsu))
    kasus = [
        ("waca_bita utuh", 'iki x = waca_bita(1)\n', "mbutuhake tulisan"),
        ("bageyan pecahan", 'iki x = waca_bita_bageyan("a", 1.5, 2)\n',
         "ora dicampur dhewe"),
        ("simpen tulisan", 'iki x = simpen_bita("a", "teks")\n', "dhaptar<utuh>"),
        ("simpen dhaptar pecahan", 'iki x = simpen_bita("a", [1.5])\n',
         "isi dhaptar mbutuhake utuh, diwenehi pecahan"),
        ("simpen dhaptar tulisan", 'iki x = simpen_bita("a", ["a"])\n',
         "isi dhaptar mbutuhake utuh, diwenehi tulisan"),
        ("ganti kurang isian", 'iki x = ganti_bita_bageyan("a", 0, 1)\n',
         "butuh 4 isian, diwenehi 3"),
        ("ukuran dudu utuh", 'nulis ukuran_berkas("a") + 1\n', "asil"),
        ("waca dudu dhaptar",
         'iki x: dhaptar<utuh> = waca_bita("a")\n', "asil<dhaptar<utuh>"),
        ("waca cacah isian", 'iki x = waca_bita("a", "b")\n',
         "butuh 1 isian, diwenehi 2"),
    ]
    for i, (jeneng, sumber, bageyan) in enumerate(kasus):
        layang = w / f"kliru{i}.jowo"
        layang.write_text(sumber)
        tandha.unlink(missing_ok=True)
        r = subprocess.run([str(JOWO), str(layang), "-o", str(w / f"kliru{i}")],
                           capture_output=True, text=True, env=env)
        weton = r.stdout + r.stderr
        priksa(f"jinising: {jeneng} ditolak jowo, dudu rustc",
               r.returncode != 0 and not tandha.exists() and bageyan in weton,
               weton)

    # Deklarasi lokal sing jenenge padha menang, kaya bawaan liyane.
    layang = w / "lokal.jowo"
    layang.write_text('fungsi waca_bita(x: tulisan) -> tulisan:\n'
                      '    mbalekake "lokal:" + x\n\nnulis waca_bita("a")\n')
    r = subprocess.run([str(JOWO), str(layang), "-o", str(w / "lokal")],
                       capture_output=True, text=True)
    weton = subprocess.run([str(w / "lokal")], capture_output=True,
                           text=True).stdout if r.returncode == 0 else ""
    priksa("fungsi lokal waca_bita menang", weton == "lokal:a\n",
           r.stdout + r.stderr + weton)

    # -c langsung lan rapikake/peling ora ngganggu jeneng anyar.
    (w / "cilik.bin").write_bytes(bytes([0, 255]))
    r = subprocess.run(
        [str(JOWO), "-c",
         'cocogake ukuran_berkas("cilik.bin"):\n'
         '    Kasil(n): nulis "ukuran", n\n'
         '    Kliru(e): nulis_galat(e)\n'],
        capture_output=True, text=True, cwd=w)
    priksa("jowo -c", "ukuran 2" in r.stdout, r.stdout + r.stderr)
    r = subprocess.run([str(JOWO), "rapikake", "--cithak", str(w / "bita.jowo")],
                       capture_output=True, text=True)
    priksa("rapikake program bita", r.returncode == 0
           and "ganti_bita_bageyan" in r.stdout, r.stdout[-300:] + r.stderr)
    r = subprocess.run([str(JOWO), "peling", str(w / "bita.jowo")],
                       capture_output=True, text=True)
    priksa("peling program bita", r.returncode == 0, r.stdout + r.stderr)


def main():
    os.umask(0o022)
    with tempfile.TemporaryDirectory() as t:
        w = Path(t)
        w.chmod(0o755)  # nobody kudu bisa mlebu kanggo uji izin
        u = Uji(w)
        uji_dhasar(u, w)
        uji_galat(u, w)
        uji_izin(u, w)
        uji_simpen_ganti(u, w)
        uji_wates(u, w)
        uji_jinising(u, w)
    print(f"\nbita: {CACAH - len(GAGAL)}/{CACAH} lulus"
          + (f"; gagal: {GAGAL}" if GAGAL else ""))
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
