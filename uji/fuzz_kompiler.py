#!/usr/bin/env python3
"""Fuzz/property deterministik kanggo kompiler jowo (lexer, parser,
pemuat modul, pemeriksa jinising/silihan, codegen).

Saben kasus dilakokake minangka `jowo --rust <layang>` nganggo wates
wektu dhewe-dhewe. Sing dijaga dudu isi asile, nanging paugeran sing
kudu bener kanggo masukan apa wae:

  * metu nganggo kode 0 (kode Rust ing stdout) utawa 1 (galat rapi);
  * ora tau panik Rust, sinyal/segfault, utawa tumpukan kebak;
  * ora tau macet (hang) ngluwihi wates wektu kasus;
  * pesen galat winates dawane lan stdout ora raksasa dibandhing
    masukane; ora ana bita NUL ing ngendi wae;
  * kasus sing dipilih diulang lan asile kudu persis padha.

Masukan saka telung panggonan: kabeh tuladha .jowo ing uji/fixtures/contoh-lama/ lan ide-jowo/
(disalin supaya impor relatif tetep mlaku, kalebu ngrusak modul banjur
ngompile layang utamane), benih gawean sing sugih fitur, lan kasus
tetep sing galak (sarang jero, rante operator dawa, angka ekstrem,
non-UTF8, NUL, layang gedhe, rante/puteran impor, lan sakpiturute).
Mutasi deterministik saka benih siji: ngethok, mbusak/nyisip/ngganti/
nukar aksara, tembung, lan baris, ngrusak indentasi, mbukak kutip
tulisan, nyisip Unicode/NUL/bita rusak, lan nyarang kurung/operator.

Lakokake: python3 uji/fuzz_kompiler.py [--akeh N] [--benih N]
          [--wates-wektu DETIK]
--akeh iku cacah kasus mutasi (bawaan 6000 mutasi + 3000 program acak, watara setengah menit);
kasus tetep tansah dilakokake kabeh. $JOWO ngganti binari sing diuji
(tanpa iku, asil/jowo hasil bootstrap).
"""
import argparse
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")

# Pesen galat sing sah mung atusan bita (cuplikan lan pesen diwatesi
# kompiler); wates iki menehi papan kanggo dalan layang sing dawa.
WATES_GALAT = 8192
TANDHA_AMBRUK = (b"panicked", b"stack overflow", b"fatal runtime error",
                 b"RUST_BACKTRACE", b"internal compiler error",
                 b"thread 'main'")
GAGAL = []
CACAH = 0


def priksa(jeneng, layang, ukuran, wates_wektu, dikarepake=None, baleni=False):
    """Lakokake siji kasus lan priksa kabeh paugeran. Bali True yen lulus."""
    global CACAH
    CACAH += 1
    try:
        # Fuzz memeriksa gerbang Hansip: masukan rusak harus
        # ditolak jelas tanpa ambruk, masukan sah diterima.
        r = subprocess.run([str(JOWO), "hansip", str(layang)],
                           capture_output=True, timeout=wates_wektu)
    except subprocess.TimeoutExpired:
        GAGAL.append(f"{jeneng}: MACET luwih saka {wates_wektu} detik")
        return False
    masalah = []
    if r.returncode not in (0, 1):
        masalah.append(f"kode metu {r.returncode}"
                       + (" (sinyal)" if r.returncode < 0 else ""))
    for tandha in TANDHA_AMBRUK:
        if tandha in r.stderr or tandha in r.stdout:
            masalah.append(f"tandha ambruk {tandha!r}")
    if len(r.stderr) > WATES_GALAT:
        masalah.append(f"galat raksasa {len(r.stderr)} bita")
    if len(r.stdout) > 1_000_000 + 32 * ukuran:
        masalah.append(f"stdout raksasa {len(r.stdout)} bita "
                       f"saka masukan {ukuran} bita")
    if b"\x00" in r.stdout or b"\x00" in r.stderr:
        masalah.append("bita NUL ing weton")
    if r.returncode == 0 and b"Hansip:" not in r.stdout:
        masalah.append("metu 0 nanging ora ana laporan Hansip")
    if r.returncode == 1 and r.stdout:
        masalah.append("galat nanging isih nulis stdout")
    if r.returncode == 1 and not r.stderr.strip():
        masalah.append("galat tanpa pesen")
    if dikarepake is not None and r.returncode != dikarepake:
        masalah.append(f"dikarepake kode {dikarepake}, entuk {r.returncode}")
    if baleni and not masalah:
        r2 = subprocess.run([str(JOWO), "hansip", str(layang)],
                            capture_output=True, timeout=wates_wektu)
        if (r2.returncode, r2.stdout, r2.stderr) != (r.returncode, r.stdout, r.stderr):
            masalah.append("asil ora deterministik nalika dibaleni")
    if masalah:
        cuplikan = r.stderr[:300].decode("utf-8", "replace").replace("\n", " | ")
        GAGAL.append(f"{jeneng}: {'; '.join(masalah)} :: {cuplikan}")
        return False
    return True


# ---------------------------------------------------------------- benih

BENIH = {
    "sugih": '''wadah cacah: utuh = 0
wadah jeneng_kabeh: dhaptar<tulisan> = []

wangun Panganggo:
    jeneng: tulisan
    umur: utuh
    biji: dhaptar<utuh>

pamilih Kahanan:
    Siap
    Gagal(tulisan)
    Loro(utuh, tulisan)

fungsi golek(peta_skor: &peta<tulisan, utuh>, kunci: tulisan) -> mbokmenawa<utuh>:
    mbalekake jupuk(peta_skor, kunci)

fungsi maca_biji(u: &Panganggo) -> asil<utuh, tulisan>:
    yen dawa(u.biji) == 0:
        mbalekake Kliru("durung ana biji")
    mbalekake Kasil(u.biji[0])

fungsi utama_biji(u: &Panganggo) -> asil<utuh, tulisan>:
    iki b = maca_biji(u)?
    mbalekake Kasil(b * 2 + 1)

iki u = Panganggo { jeneng: "Arin", umur: 20, biji: [90, 80, 70] }
iki skor: peta<tulisan, utuh> = {"arin": 90, "bima": 75}
lebokake(skor, "citra", 88)
nulis ana_kunci(skor, "arin"), dawa(skor), kunci_kabeh(skor)
cocogake golek(&skor, "arin"):
    Ana(n): nulis n
    OraAna: nulis "ora ana"
cocogake utama_biji(&u):
    Kasil(n):
        nulis "biji", n
    Kliru(e):
        nulis e
iki k = Kahanan.Gagal("rusak")
cocogake k:
    Kahanan.Siap: nulis "siap"
    Kahanan.Gagal(e): nulis e
    Kahanan.Loro(n, e): nulis n, e
kanggo i ing 0 nganti 3:
    cacah = cacah + i
nalika cacah < 10:
    cacah = cacah + 1
yen cacah >= 10 lan bener utawa ora salah:
    nulis cacah, 1.5 * 2.0, 7 % 3, -9223372036854775808
liyane:
    nulis "liyane"
tambah(jeneng_kabeh, u.jeneng)
nulis dadi_utuh("42"), dadi_tulisan(7), dadi_pecahan(3)
''',
    "silihan": '''fungsi dawa_jeneng(s: &tulisan) -> utuh:
    mbalekake dawa(s)

iki jeneng = "Arin Cantik"
iki r = &jeneng
nulis *r, dawa_jeneng(&jeneng)
iki skor = 10
yen bener:
    iki m = &owah skor
    *m = *m + 5
nulis skor
iki dhaptar_biji = [1, 2, 3]
tambah(dhaptar_biji, 4)
dhaptar_biji[0] = 99
nulis dhaptar_biji[0], dawa(dhaptar_biji)
iki sarang: dhaptar<dhaptar<peta<tulisan, mbokmenawa<utuh>>>> = [[{"a": Ana(1)}]]
nulis dawa(sarang)
''',
    "angka_tulisan": '''nulis 9223372036854775807, 0, 007, 1.0, 0.5, 123456789.125
nulis "tab\\tbaris\\n kutip \\" lan garis miring \\\\"
nulis "aksara jowo ꦲꦤꦕꦫꦏ lan emoji ing tulisan"
iki x = (1 + 2) * 3 - 4 / 2 % 3
iki y = 1 < 2 lan 3 >= 3 utawa 4 != 5 lan ora (6 == 7)
nulis x, y, "a" + "b" + dadi_tulisan(x)
cocogake x:
    -1: nulis "minus"
    0: nulis "nol"
    _: nulis "liyane"
cocogake "dalan":
    "dalan": nulis 1
    _: nulis 0
cocogake 1.5:
    1.5: nulis 1
    _: nulis 0
cocogake bener:
    bener: nulis 1
    salah: nulis 0
''',
}

ALAT = '''iki WATES = 42
iki JENENG = "alat"
iki MINUS = -7

wangun Kothak:
    isi: utuh

fungsi tikel(n: utuh) -> utuh:
    mbalekake n * 2
'''

BENIH["fitur_rust"] = '''wangun Wong:
    jeneng: tulisan
    umur: utuh
    pengolah: fungsi(utuh) -> utuh
watak Ringkes:
    fungsi ringkesan(awake) -> tulisan
nglakoni Ringkes kanggo Wong:
    fungsi ringkesan(awake) -> tulisan:
        mbalekake rakit_tulisan("{} {:03} {:.1}", awake.jeneng, awake.pengolah(awake.umur), 1.5)
nglakoni Wong:
    fungsi nambah(&owah awake, n: utuh):
        awake.umur = awake.umur + n
fungsi pisanan<T: BisaKaton>(d: dhaptar<T>) -> T:
    mbalekake d[0]
pamilih Kahanan:
    Siap
    Gagal(tulisan)
iki bonus = 5
iki f = fungsi (x: utuh) -> utuh:
    mbalekake x + bonus
iki w = Wong { jeneng: "Arin", umur: 20, pengolah: f }
w.nambah(1)
iki t: (tulisan, (utuh, utuh)) = ("x", (2, 3))
iki (jeneng, njero) = t
nulis w.ringkesan(), jeneng, njero.1, pisanan([1, 2])
nulis owahi_saben([1, 2], f), saring([1, 2], fungsi (x: utuh) -> bolean: x > 1)
nulis lipet([1, 2], 0, fungsi (a: utuh, x: utuh) -> utuh: a + x)
kanggo x ing [1, 2]:
    nulis x
cocogake Kahanan.Gagal("dawa"):
    Gagal(e) yen dawa(e) > 2: nulis e
    Gagal(e): nulis e
    Siap: nulis "siap"
'''

BENIH["nganggo_modul"] = '''nganggo "alat.jowo" dadi alat
nganggo dhata

iki k = alat.Kothak { isi: alat.WATES }
nulis alat.tikel(k.isi), alat.JENENG, alat.MINUS
iki papan = dhata.saka_csv("a,b\\n1,2\\n")
nulis dhata.akeh_baris(papan)
'''


def gawe_korpus(w):
    """(jeneng, layang sing dirusak, layang sing dikompile) kabeh korpus."""
    korpus = []
    salinan = w / "contoh"
    shutil.copytree(OYOD / "uji/fixtures/contoh-lama", salinan)
    # Editor saiki ing ide-jowo/ (dudu fixture); salin menyang
    # panggonan lawase ing salinan supaya cakupan fuzz padha.
    shutil.copytree(OYOD / "ide-jowo", salinan / "editor_jowo",
                    ignore=shutil.ignore_patterns("*.png", "*.desktop", "README.md"))
    for p in sorted(salinan.rglob("*.jowo")):
        jeneng = str(p.relative_to(salinan))
        korpus.append((jeneng, p, p))
        # Modul sing dirusak uga kudu aman nalika layang utamane
        # sing dikompile (pemuat modul, pemeriksa antar layang).
        utama = p.parent.parent / "utama.jowo" if p.parent.name == "modul" else None
        if utama is not None and utama.exists():
            korpus.append((jeneng + " -> utama", p, utama))
    d = w / "benih"
    d.mkdir()
    (d / "alat.jowo").write_text(ALAT)
    for jeneng, sumber in BENIH.items():
        p = d / f"{jeneng}.jowo"
        p.write_text(sumber)
        korpus.append((f"benih/{jeneng}", p, p))
    korpus.append(("benih/alat -> nganggo_modul", d / "alat.jowo",
                   d / "nganggo_modul.jowo"))
    return korpus


# ---------------------------------------------------------------- mutasi

TEMBUNG = re.compile(r"[^\W\d]\w*|\d+\.?\d*|==|!=|<=|>=|->|[^\s\w]", re.UNICODE)
SISIPAN = [
    "iki", "fungsi", "yen", "liyane", "nalika", "kanggo", "ing", "nganti",
    # Tembung kunci lawas v0.15.0: kudu galat migrasi sing rapi ing
    # panggonan apa wae, ora panic utawa nggantung.
    "ayo", "kriya", "fungsi",
    "cocogake", "pamilih", "wangun", "nganggo", "dadi", "jembar", "nulis",
    "mbalekake", "bener", "salah", "lan", "utawa", "ora", "owah",
    "utuh", "tulisan", "dhaptar<utuh>", "peta<tulisan, utuh>",
    "asil<utuh, tulisan>", "Kasil(1)", "Kliru(\"x\")", "Ana(1)", "OraAna",
    "(", ")", "[", "]", "{", "}", ":", ",", ".", "?", "&", "&owah", "*",
    "+", "-", "/", "%", "=", "==", "!=", "<", ">", "<=", ">=", "->",
    "0", "1", "-1", "9223372036854775807", "9223372036854775808",
    "-9223372036854775808", "999999999999999999999999999", "1.5",
    "0.0", "9" * 40 + ".0", '""', '"tulisan"', '"durung ditutup',
    "_", "x", "durung_ana", "# komentar", "@", "$", ";", "\\", "!",
    "\t", "    ", "\n", "\n    ", "ꦲꦤ", "😀", "\x00", "\x1b[31m",
    "dawa(", "tambah(", "lebokake(", "jupuk(", "dadi_utuh(",
]


def mutasi_teks(acak, teks):
    """Siji mutasi tulisan; sing nimbali mutusake kaping pira."""
    if not teks:
        return acak.choice(SISIPAN)
    cara = acak.randrange(14)
    baris = teks.split("\n")
    if cara == 0:      # ngethok ing ngendi wae
        return teks[:acak.randrange(len(teks) + 1)]
    if cara == 1:      # mbusak potongan
        a = acak.randrange(len(teks))
        return teks[:a] + teks[a + acak.randint(1, 200):]
    if cara == 2:      # nyisip tembung/aksara
        a = acak.randrange(len(teks) + 1)
        return teks[:a] + acak.choice(SISIPAN) + teks[a:]
    if cara == 3:      # ngganti sawetara aksara
        aksara = list(teks)
        for _ in range(acak.randint(1, 12)):
            aksara[acak.randrange(len(aksara))] = acak.choice(
                'abcxyz01 "()[]{}:,.?=+-*/%&<>#\t\n\x00éꦲ')
        return "".join(aksara)
    if cara == 4:      # nukar rong tembung
        tembung = list(TEMBUNG.finditer(teks))
        if len(tembung) < 2:
            return teks
        a, b = sorted(acak.sample(tembung, 2), key=lambda m: m.start())
        return (teks[:a.start()] + b.group() + teks[a.end():b.start()]
                + a.group() + teks[b.end():])
    if cara == 5:      # ngganti siji tembung
        tembung = list(TEMBUNG.finditer(teks))
        if not tembung:
            return teks
        m = acak.choice(tembung)
        return teks[:m.start()] + acak.choice(SISIPAN) + teks[m.end():]
    if cara == 6:      # ngrusak indentasi sawetara baris
        for _ in range(acak.randint(1, 8)):
            i = acak.randrange(len(baris))
            baris[i] = acak.choice(
                ["", " ", "  ", "   ", "    ", "        ", "\t", "\t\t",
                 " \t ", " " * acak.randint(0, 40)]) + baris[i].lstrip(" \t")
        return "\n".join(baris)
    if cara == 7:      # mbusak kutip (tulisan ora ditutup)
        panggonan = [i for i, c in enumerate(teks) if c == '"']
        if not panggonan:
            return teks + '"durung ditutup\n'
        a = acak.choice(panggonan)
        return teks[:a] + teks[a + 1:]
    if cara == 8:      # mbusak/nukar/nggandhakake baris
        if len(baris) < 2:
            return teks
        i = acak.randrange(len(baris))
        pilihan = acak.randrange(3)
        if pilihan == 0:
            baris.pop(i)
        elif pilihan == 1:
            baris.insert(i, baris[i])
        else:
            j = acak.randrange(len(baris))
            baris[i], baris[j] = baris[j], baris[i]
        return "\n".join(baris)
    if cara == 9:      # nyarang jero ing siji panggonan
        a = acak.randrange(len(teks) + 1)
        n = acak.choice([5, 30, 120, 210, 500, 3000])
        sarang = acak.choice([
            "(" * n, ")" * n, "[" * n, "{" * n, "-" * n, "&" * n,
            "*" * n, "?" * n, "ora " * n, ".a" * n, "[0]" * n,
            " + 1" * n, "dhaptar<" * n, "f(" * n, '{"a": ' * n])
        return teks[:a] + sarang + teks[a:]
    if cara == 10:     # nggandhakake potongan
        a = acak.randrange(len(teks))
        potongan = teks[a:a + acak.randint(1, 300)]
        b = acak.randrange(len(teks) + 1)
        return teks[:b] + potongan * acak.randint(2, 20) + teks[b:]
    if cara == 11:     # angka dadi ekstrem
        angka = list(re.finditer(r"\d+(\.\d+)?", teks))
        if not angka:
            return teks + "\nnulis " + "9" * 400 + "\n"
        m = acak.choice(angka)
        return teks[:m.start()] + acak.choice([
            "0", "9223372036854775807", "9223372036854775808",
            "18446744073709551616", "9" * 500, "9" * 400 + ".0",
            "0." + "0" * 400 + "1", "1.7976931348623157", "0000001",
        ]) + teks[m.end():]
    if cara == 12:     # urutan baris diacak sebageyan
        if len(baris) > 3:
            a = acak.randrange(len(baris) - 2)
            b = min(len(baris), a + acak.randint(2, 12))
            bageyan = baris[a:b]
            acak.shuffle(bageyan)
            baris[a:b] = bageyan
        return "\n".join(baris)
    # BOM/CRLF/CR/aksara kontrol ing sakabehe layang
    return acak.choice([
        "\ufeff" + teks, teks.replace("\n", "\r\n"),
        teks.replace("\n", "\r"), teks + "\x00\x01\x1b",
        teks.replace(" ", "\u00a0", 20), teks.replace("\n", "\n\n\n"),
    ])


def mutasi(acak, asli):
    """Mutasi bita: biyasa tulisan, kadhang bita rusak non-UTF8."""
    teks = asli.decode("utf-8", "replace")
    for _ in range(acak.randint(1, 4)):
        teks = mutasi_teks(acak, teks)
    bita = bytearray(teks.encode("utf-8"))
    if bita and acak.random() < 0.12:
        for _ in range(acak.randint(1, 16)):
            bita[acak.randrange(len(bita))] = acak.choice(
                [0x00, 0x80, 0xBF, 0xC0, 0xED, 0xF5, 0xFE, 0xFF,
                 acak.randrange(256)])
    return bytes(bita)



# ------------------------------------------------- program acak (grammar)
# Mutasi biyasa kerep mati ing lexer/parser. Pembangkit iki nggawe
# program sing wanguné sah nanging isine acak (jinising campur, silihan
# aneh, panggilan pustaka/khusus, pola aneh), supaya pemeriksa
# jinising/silihan lan codegen melu kena fuzz.

JINISING = ["utuh", "pecahan", "tulisan", "bolean", "dhaptar<utuh>",
            "dhaptar<tulisan>", "peta<tulisan, utuh>", "mbokmenawa<utuh>",
            "asil<utuh, tulisan>", "&tulisan", "&owah utuh", "Wong",
            "Kahanan", "dhaptar<dhaptar<utuh>>", "ora_ana", "panyimpen",
            "sambungan", "papan", "dhaptar<&utuh>"]
VARIABEL = ["a", "b", "s", "t", "d", "p", "u", "k", "r", "m", "ora_ana",
            "cacah", "OraAna", "_"]
PANGILAN = [("f", 1), ("g", 2), ("dawa", 1), ("tambah", 2),
            ("lebokake", 3), ("jupuk", 2), ("ana_kunci", 2), ("busak", 2),
            ("kunci_kabeh", 1), ("dadi_utuh", 1), ("dadi_pecahan", 1),
            ("dadi_tulisan", 1), ("Kasil", 1), ("Kliru", 1), ("Ana", 1),
            ("waca", 0), ("argumen", 1), ("aksara", 2),
            ("potong_tulisan", 3), ("ngandhut", 2), ("json_utuh", 2),
            ("sakubeng_utuh", 2), ("dhata.saka_csv", 1),
            ("dhata.akeh_baris", 1), ("dhata.bener", 1),
            ("Kahanan.Gagal", 1), ("Kahanan.Loro", 2), ("ora_ana_fungsi", 1)]


def ekspresi_acak(acak, jero=0):
    if jero > 4 or acak.random() < 0.3:
        return acak.choice(VARIABEL + [
            "0", "1", "-1", "42", "9223372036854775807", "1.5", "0.0",
            '"tulisan"', '""', "bener", "salah", "[]", "{}",
            "[1, 2, 3]", '["a"]', '{"a": 1}', "Kahanan.Siap"])
    cara = acak.randrange(10)
    e = lambda: ekspresi_acak(acak, jero + 1)
    if cara == 0:
        return f"({e()} {acak.choice(['+', '-', '*', '/', '%', '==', '!=', '<', '>', '<=', '>=', 'lan', 'utawa'])} {e()})"
    if cara == 1:
        return acak.choice(["-", "ora ", "&", "&owah ", "*"]) + f"({e()})"
    if cara == 2:
        jeneng, cacah = acak.choice(PANGILAN)
        if acak.random() < 0.15:
            cacah = max(0, cacah + acak.choice([-1, 1, 2]))
        return f"{jeneng}({', '.join(e() for _ in range(cacah))})"
    if cara == 3:
        return "[" + ", ".join(e() for _ in range(acak.randint(0, 4))) + "]"
    if cara == 4:
        return "{" + ", ".join(f"{e()}: {e()}" for _ in range(acak.randint(0, 3))) + "}"
    if cara == 5:
        return f"{acak.choice(VARIABEL)}[{e()}]"
    if cara == 6:
        return f"{acak.choice(VARIABEL)}.{acak.choice(['jeneng', 'umur', 'biji', 'ora_ana', 'x'])}"
    if cara == 7:
        perangan = acak.sample(["jeneng", "umur", "biji", "ora_ana"],
                                acak.randint(0, 3))
        return "Wong { " + ", ".join(f"{n}: {e()}" for n in perangan) + " }"
    if cara == 8:
        return f"({e()})?"
    return f"({e()})"


def pranyatan_acak(acak, mlebu, jero, ing_fungsi, etungan):
    pad = "    " * mlebu
    cara = acak.randrange(12 if jero < 3 else 7)
    if cara == 0:
        etungan[0] += 1
        anotasi = f": {acak.choice(JINISING)}" if acak.random() < 0.5 else ""
        return [f"{pad}iki v{etungan[0]}{anotasi} = {ekspresi_acak(acak)}"]
    if cara == 1:
        return [f"{pad}nulis " + ", ".join(
            ekspresi_acak(acak) for _ in range(acak.randint(1, 3)))]
    if cara == 2:
        tujuwan = acak.choice(VARIABEL + ["d[0]", "u.umur", "*m", 'p["a"]',
                                          "cacah", "u.ora_ana"])
        return [f"{pad}{tujuwan} = {ekspresi_acak(acak)}"]
    if cara == 3:
        return [f"{pad}{ekspresi_acak(acak)}"]
    if cara == 4 and ing_fungsi:
        return [f"{pad}mbalekake {ekspresi_acak(acak)}"]
    if cara in (4, 5, 6):
        return [f"{pad}iki {acak.choice(VARIABEL)} = {ekspresi_acak(acak)}"]
    awak = lambda: [b for _ in range(acak.randint(1, 3))
                    for b in pranyatan_acak(acak, mlebu + 1, jero + 1,
                                            ing_fungsi, etungan)]
    if cara == 7:
        baris = [f"{pad}yen {ekspresi_acak(acak)}:"] + awak()
        if acak.random() < 0.5:
            baris += [f"{pad}liyane:"] + awak()
        return baris
    if cara == 8:
        return [f"{pad}nalika {ekspresi_acak(acak)}:"] + awak()
    if cara == 9:
        return [f"{pad}kanggo i{etungan[0]} ing {ekspresi_acak(acak)} "
                f"nganti {ekspresi_acak(acak)}:"] + awak()
    if cara == 10:
        pola = acak.sample(["1", "-1", '"a"', "bener", "1.5", "_", "Ana(n)",
                            "OraAna", "Kasil(n)", "Kliru(e)",
                            "Kahanan.Siap", "Kahanan.Gagal(e)",
                            "Kahanan.Loro(n, e)", "Gagal(e)"],
                           acak.randint(1, 4))
        baris = [f"{pad}cocogake {ekspresi_acak(acak)}:"]
        for q in pola:
            baris.append(f"{pad}    {q}: nulis {ekspresi_acak(acak)}")
        return baris
    return [f"{pad}yen bener:"] + awak()



def _utuh(acak, jero=0):
    if jero > 3 or acak.random() < 0.4:
        return acak.choice(["a", "0", "1", "42", "d[0]", "u.umur", "cacah",
                            "dawa(d)", "dawa(s)", "dawa(p)", "g(a, s)"])
    cara = acak.randrange(5)
    if cara == 0:
        return f"({_utuh(acak, jero + 1)} {acak.choice(['+', '-', '*', '/', '%'])} {_utuh(acak, jero + 1)})"
    if cara == 1:
        return f"dadi_utuh({acak.choice(['b', '1.5', chr(34) + '42' + chr(34)])})"
    if cara == 2:
        return f"g({_utuh(acak, jero + 1)}, {_tulisan(acak, jero + 1)})"
    if cara == 3:
        return f"(-{_utuh(acak, jero + 1)})"
    return f"d[{acak.randint(0, 2)}]"


def _tulisan(acak, jero=0):
    if jero > 3 or acak.random() < 0.5:
        return acak.choice(['s', '"x"', '""', "u.jeneng"])
    return acak.choice([
        f"({_tulisan(acak, jero + 1)} + {_tulisan(acak, jero + 1)})",
        f"dadi_tulisan({_utuh(acak, jero + 1)})",
        f"({_tulisan(acak, jero + 1)} + {_utuh(acak, jero + 1)})"])


def _bolean(acak, jero=0):
    if jero > 3 or acak.random() < 0.4:
        return acak.choice(["t", "bener", "salah", 'ana_kunci(p, "a")'])
    cara = acak.randrange(3)
    if cara == 0:
        return f"({_utuh(acak, jero + 1)} {acak.choice(['<', '>', '<=', '>=', '==', '!='])} {_utuh(acak, jero + 1)})"
    if cara == 1:
        return f"({_bolean(acak, jero + 1)} {acak.choice(['lan', 'utawa'])} {_bolean(acak, jero + 1)})"
    return f"(ora {_bolean(acak, jero + 1)})"


def pranyatan_jinak(acak, mlebu, jero, etungan):
    """Pranyatan sing biyasa sah, supaya codegen/Hansip kena;
    kadhang siji bageyan diganti ekspresi acak sing galak."""
    pad = "    " * mlebu
    rusak = acak.random() < 0.05
    utuh = (lambda: ekspresi_acak(acak)) if rusak else (lambda: _utuh(acak))
    cara = acak.randrange(13 if jero < 3 else 9)
    if cara == 0:
        etungan[0] += 1
        return [f"{pad}iki v{etungan[0]} = {utuh()}"]
    if cara == 1:
        return [f"{pad}nulis {utuh()}, {_tulisan(acak)}, {_bolean(acak)}"]
    if cara == 2:
        return [f"{pad}{acak.choice(['a', 'cacah', 'd[0]', 'u.umur'])} = {utuh()}"]
    if cara == 3:
        return [f"{pad}tambah(d, {utuh()})"]
    if cara == 4:
        return [f'{pad}lebokake(p, "k{acak.randint(0, 9)}", {utuh()})']
    if cara == 5:
        return [f"{pad}nulis jupuk(p, {_tulisan(acak)}), kunci_kabeh(p)"]
    if cara == 6:
        etungan[0] += 1
        return [f"{pad}iki v{etungan[0]}: dhaptar<utuh> = "
                f"[{', '.join(utuh() for _ in range(acak.randint(0, 4)))}]"]
    if cara == 7:
        return [f"{pad}s = {_tulisan(acak)}"]
    if cara == 8:
        return [f"{pad}nulis Wong {{ jeneng: {_tulisan(acak)}, "
                f"umur: {utuh()}, biji: [1] }}.umur"]
    awak = lambda: [b for _ in range(acak.randint(1, 3))
                    for b in pranyatan_jinak(acak, mlebu + 1, jero + 1, etungan)]
    if cara == 9:
        baris = [f"{pad}yen {_bolean(acak)}:"] + awak()
        if acak.random() < 0.5:
            baris += [f"{pad}liyane:"] + awak()
        return baris
    if cara == 10:
        etungan[0] += 1
        return [f"{pad}kanggo i{etungan[0]} ing 0 nganti {acak.randint(0, 9)}:"] + awak()
    if cara == 11:
        return [f"{pad}cocogake {acak.choice(['k', 'jupuk(p, ' + chr(34) + 'a' + chr(34) + ')', utuh()])}:",
                f"{pad}    _: nulis {utuh()}"]
    return [f"{pad}nalika {_bolean(acak)}:"] + awak()


def program_acak(acak):
    jinak = acak.random() < 0.5
    tandha_f = ("fungsi f(a: utuh) -> utuh:" if jinak else
                f"fungsi f(a: {acak.choice(JINISING)}) -> {acak.choice(JINISING)}:")
    baris = [
        "nganggo dhata", "wadah cacah: utuh = 0", "",
        "wangun Wong:", "    jeneng: tulisan", "    umur: utuh",
        "    biji: dhaptar<utuh>", "",
        "pamilih Kahanan:", "    Siap", "    Gagal(tulisan)",
        "    Loro(utuh, tulisan)", "",
        tandha_f,
    ]
    etungan = [0]
    baris += ["    iki b = 1.5", '    iki s = "Arin"', "    iki t = bener",
              "    iki d = [1, 2, 3]",
              '    iki p: peta<tulisan, utuh> = {"a": 1}',
              '    iki u = Wong { jeneng: "Arin", umur: 20, biji: [9] }',
              "    iki k = Kahanan.Siap", "    iki m = 3"]
    baris.append("    iki r = &s" if not jinak else "    iki r = 1")
    if jinak:
        baris += [b for _ in range(acak.randint(1, 3))
                  for b in pranyatan_jinak(acak, 1, 0, etungan)]
        baris.append("    mbalekake a")
    else:
        baris += [b for _ in range(acak.randint(1, 4))
                  for b in pranyatan_acak(acak, 1, 0, True, etungan)]
    baris += ["", "fungsi g(a: utuh, b: tulisan) -> utuh:",
              "    mbalekake a + dawa(b)", "",
              "iki a = 1", "iki b = 1.5", 'iki s = "Arin"',
              "iki t = bener", "iki d = [1, 2, 3]",
              'iki p: peta<tulisan, utuh> = {"a": 1}',
              'iki u = Wong { jeneng: "Arin", umur: 20, biji: [9] }',
              "iki k = Kahanan.Siap", "iki r = 1" if jinak else "iki r = &s"]
    if not jinak and acak.random() < 0.5:
        baris.append("iki m = &owah a")
    else:
        baris.append("iki m = 3")
    for _ in range(acak.randint(2, 9)):
        baris += (pranyatan_jinak(acak, 0, 0, etungan) if jinak
                  else pranyatan_acak(acak, 0, 0, False, etungan))
    return "\n".join(baris) + "\n"


# ---------------------------------------------------------------- kasus tetep

def kasus_tetep():
    """(jeneng, sumber str/bytes, kode sing dikarepake utawa None)."""
    k = []
    def tambah(jeneng, sumber, dikarepake=None):
        k.append((jeneng, sumber, dikarepake))

    tambah("kosong", "", 0)
    tambah("mung_komentar", "# ora ana apa-apa\n\n   # isih komentar\n", 0)
    tambah("bom", "\ufeffnulis 1\n", 0)
    tambah("crlf", "nulis 1\r\nyen bener:\r\n    nulis 2\r\n", 0)
    tambah("cr_dhewe", "nulis 1\rnulis 2\r", 1)
    tambah("tanpa_barisanayar", "nulis 1", 0)
    tambah("spasi_thok", " " * 100000 + "\n\t" * 1000 + "\n", 0)
    for jeneng, bita in [
            ("non_utf8", b"nulis \xff\xfe\n"),
            ("non_utf8_tulisan", b'nulis "a\x80b"\n'),
            ("non_utf8_surogat", b"nulis \xed\xa0\x80\n"),
            ("non_utf8_kakehan", b"nulis \xc0\xaf\n"),
            ("non_utf8_kethok", "nulis \"ꦲ\"\n".encode()[:-4] + b"\n"),
            ("nul_njaba", b"nulis 1\x00\n"),
            ("nul_wiwitan", b"\x00nulis 1\n"),
            ("bita_acak", bytes(range(256)) * 8)]:
        tambah(jeneng, bita, 1)
    tambah("nul_tulisan", 'nulis "a\x00b\x01\x1b\x7f"\n', 0)
    tambah("tulisan_ora_ditutup", 'nulis "abc\n', 1)
    tambah("tulisan_garis_miring", 'nulis "abc\\\n', 1)
    tambah("tulisan_lolos_aneh", 'nulis "\\q\\u\\0"\n', 0)
    tambah("tulisan_kere", 'nulis "' + "#" * 1000 + '"\n', 0)

    # Angka ekstrem. Pecahan sing kegedhen kudu galat Jowo, dudu
    # `inff64` ing kode asil gawean.
    tambah("utuh_wates", "nulis 9223372036854775807, -9223372036854775808\n", 0)
    tambah("utuh_kliwat", "nulis 9223372036854775808\n", 1)
    tambah("utuh_kliwat_minus", "nulis -9223372036854775809\n", 1)
    tambah("utuh_raksasa", "nulis " + "9" * 100000 + "\n", 1)
    tambah("utuh_nol_dawa", "nulis " + "0" * 100000 + "1\n", 0)
    tambah("pecahan_gedhe_sah", "nulis " + "9" * 308 + ".0\n", 0)
    tambah("pecahan_tanpa_wates", "nulis " + "9" * 309 + ".0\n", 1)
    tambah("pecahan_raksasa", "nulis " + "9" * 100000 + ".0\n", 1)
    tambah("pecahan_cilik", "nulis 0." + "0" * 5000 + "1\n", 0)
    tambah("pecahan_titik", "nulis 1.\n", 1)
    tambah("angka_tempel", "nulis 1abc\n", 1)
    tambah("angka_titik_loro", "nulis 1.2.3\n", 1)

    # Jeneng Unicode lan tembung kunci Rust.
    tambah("jeneng_jowo", "iki ꦲꦤꦕꦫꦏ = 1\nnulis ꦲꦤꦕꦫꦏ\n", 0)
    tambah("jeneng_kuadrat", "iki x² = 1\nnulis x²\n", 0)
    tambah("jeneng_garis_ngisor", "iki _ = 1\nnulis _\n", 0)
    tambah("jeneng_rust", "iki fn = 1\niki mut_x = 2\nnulis fn, mut_x\n", 0)
    tambah("jeneng_emoji", "iki 😀 = 1\n", 1)
    tambah("jeneng_dawa", "iki " + "x" * 100000 + " = 1\n", 0)
    tambah("jeneng_dawa_galat", "nulis " + "x" * 500000 + "\n", 1)
    for aksara in "@$^~`;\\!|'":
        tambah(f"aksara_asing_{ord(aksara)}", f"nulis 1 {aksara} 2\n", 1)

    # Sarang jero: saben wangun kudu galat rapi, dudu tumpukan kebak.
    n = 20000
    tambah("jero_kurung", "nulis " + "(" * n + "1" + ")" * n + "\n", 1)
    tambah("jero_kurung_bukak", "nulis " + "(" * n + "\n", 1)
    tambah("jero_minus", "iki x = 1\nnulis " + "-" * n + "x\n", 1)
    tambah("jero_ora", "nulis " + "ora " * n + "bener\n", 1)
    tambah("jero_silihan", "iki x = 1\nnulis " + "&" * n + "x\n", 1)
    tambah("jero_derefer", "iki x = 1\nnulis " + "*" * n + "x\n", 1)
    tambah("jero_dhaptar", "nulis " + "[" * n + "1" + "]" * n + "\n", 1)
    tambah("jero_peta", "nulis " + '{"a": ' * n + "1" + "}" * n + "\n", 1)
    tambah("jero_panggilan",
           "fungsi f(a: utuh) -> utuh:\n    mbalekake a\nnulis "
           + "f(" * n + "1" + ")" * n + "\n", 1)
    tambah("jero_campur", "nulis " + "-(" * n + "1" + ")" * n + "\n", 1)
    tambah("jero_jinising", "iki x: " + "dhaptar<" * n + "utuh" + ">" * n + " = []\n", 1)
    tambah("jero_jinising_peta",
           "iki x: " + "peta<tulisan, " * 5000 + "utuh" + ">" * 5000 + " = {}\n", 1)
    tambah("jero_jinising_asil",
           "iki x: " + "asil<" * 5000 + "utuh" + ", tulisan>" * 5000 + " = Kasil(1)\n", 1)
    tambah("jero_blok", "".join(" " * i + "yen bener:\n" for i in range(600))
           + " " * 600 + "nulis 1\n", 1)
    tambah("jero_nalika", "".join(" " * i + "nalika bener:\n" for i in range(600))
           + " " * 600 + "nulis 1\n", 1)
    cocog = ""
    for i in range(300):
        cocog += " " * (2 * i) + "cocogake 1:\n" + " " * (2 * i + 1) + "_:\n"
    tambah("jero_cocogake", cocog + " " * 600 + "nulis 1\n", 1)
    tambah("jero_fungsi_njero",
           "".join(" " * i + f"fungsi f{i}():\n" for i in range(300))
           + " " * 300 + "nulis 1\n", 1)

    # Rante dawa sing diparse nganggo puteran nanging wit-e jero.
    tambah("rante_tambah", "nulis " + " + ".join(["1"] * n) + "\n", 1)
    tambah("rante_kali", "nulis " + " * ".join(["2"] * n) + "\n", 1)
    tambah("rante_tulisan", "nulis " + " + ".join(['"a"'] * 5000) + "\n", 1)
    tambah("rante_utawa", "nulis " + " utawa ".join(["bener"] * n) + "\n", 1)
    tambah("rante_banding", "nulis " + " < ".join(["1"] * n) + "\n", 1)
    tambah("rante_akses", "iki x = 1\nnulis x" + ".a" * n + "\n", 1)
    tambah("rante_indeks", "iki x = [1]\nnulis x" + "[0]" * n + "\n", 1)
    tambah("rante_pitakon", "iki x = 1\nnulis x" + "?" * n + "\n", 1)
    tambah("rante_tengen", "nulis " + "1 + (" * 5000 + "1" + ")" * 5000 + "\n", 1)

    # Persis ing wates isih kudu sah (wates dudu nolak program lumrah),
    # lan rante etungan sing lumrah kudu cepet: biyen `1 + 1 + ...`
    # rong puluh suku wae macet amarga jinising sisih kiwa dietung
    # kaping telu saben tataran.
    tambah("rante_20", "nulis " + " + ".join(["1"] * 20) + "\n", 0)
    tambah("rante_100", "nulis " + " + ".join(["1"] * 100) + "\n", 0)
    tambah("rante_wates", "nulis " + " + ".join(["1"] * 200) + "\n", 0)
    tambah("rante_kliwat_siji", "nulis " + " + ".join(["1"] * 201) + "\n", 1)
    tambah("kurung_wates", "nulis " + "(" * 199 + "1" + ")" * 199 + "\n", 0)
    tambah("blok_wates", "".join(" " * i + "yen bener:\n" for i in range(99))
           + " " * 99 + "nulis " + " + ".join(["1"] * 200) + "\n", 0)
    tambah("jinising_wates", "iki x: " + "dhaptar<" * 63 + "utuh" + ">" * 63 + " = []\n", 0)
    tambah("dhaptar_sarang_sah", "iki x = " + "[" * 150 + "1" + "]" * 150 + "\n", 0)
    tambah("panggilan_sarang_sah",
           "fungsi f(a: utuh) -> utuh:\n    mbalekake a\nnulis "
           + "f(" * 150 + "1" + ")" * 150 + "\n", 0)

    # Jembar nanging cethek: ora oleh kuadratik utawa macet.
    tambah("akeh_pranyatan",
           "".join(f"iki x{i} = {i}\nnulis x{i}\n" for i in range(15000)), 0)
    tambah("akeh_fungsi",
           "".join(f"fungsi f{i}(a: utuh) -> utuh:\n    mbalekake a + {i}\n"
                   for i in range(5000))
           + "".join(f"nulis f{i}(1)\n" for i in range(0, 5000, 7)), 0)
    tambah("akeh_isian", "nulis " + ",".join(["1"] * 20000) + "\n", 0)
    tambah("akeh_dhaptar", "iki x = [" + ",".join(["1"] * 50000) + "]\nnulis dawa(x)\n", 0)
    tambah("akeh_peta", "iki x = {" + ",".join(f'"k{i}": {i}' for i in range(10000))
           + "}\nnulis dawa(x)\n", 0)
    tambah("akeh_perangan", "wangun W:\n"
           + "".join(f"    f{i}: utuh\n" for i in range(3000))
           + "iki w = W { " + ", ".join(f"f{i}: {i}" for i in range(3000))
           + " }\nnulis w.f2999\n", 0)
    tambah("akeh_varian", "pamilih P:\n"
           + "".join(f"    V{i}(utuh)\n" for i in range(3000)) + "nulis 1\n", 0)
    tambah("akeh_pang", "cocogake 1:\n"
           + "".join(f"    {i}: nulis {i}\n" for i in range(5000))
           + "    _: nulis 0\n", 0)
    tambah("akeh_parameter",
           "fungsi f(" + ", ".join(f"a{i}: utuh" for i in range(2000))
           + ") -> utuh:\n    mbalekake a0\nnulis f("
           + ", ".join(["1"] * 2000) + ")\n", 0)
    tambah("rante_wangun",
           "".join(f"wangun W{i}:\n    x: {'utuh' if i == 3999 else f'W{i + 1}'}\n"
                   for i in range(4000)) + "nulis 1\n", 0)
    tambah("puteran_wangun_gedhe",
           "".join(f"wangun W{i}:\n    x: W{(i + 1) % 4000}\n"
                   for i in range(4000)), 1)
    # Panggilan/akses menyang definisi pungkasan: telusuran jeneng
    # kudu indeks, dudu nelusur kabeh definisi saben kaping.
    tambah("akeh_fungsi_pungkasan",
           "".join(f"fungsi f{i}() -> utuh:\n    mbalekake 1\n"
                   for i in range(20000)) + "nulis f19999()\n" * 20000, 0)
    tambah("akeh_akses_perangan", "wangun W:\n"
           + "".join(f"    f{i}: utuh\n" for i in range(5000))
           + "iki w = W { " + ", ".join(f"f{i}: 1" for i in range(5000))
           + " }\n" + "nulis w.f4999\n" * 10000, 0)
    tambah("komentar_gedhe", "# " + "a" * 4000000 + "\nnulis 1\n", 0)
    tambah("tulisan_gedhe", 'nulis "' + "a" * 2000000 + '"\n', 0)
    tambah("akeh_baris_komentar", "# x\n" * 300000 + "nulis 1\n", 0)
    tambah("layang_kegedhen", "# " + "a" * (9 * 1024 * 1024) + "\nnulis 1\n", 1)
    tambah("galat_baris_dawa", "nulis " + "a" * 1000000 + " @\n", 1)
    tambah("galat_indentasi_gedhe", " " * 500000 + "@\n", 1)
    tambah("galat_tab_gedhe", "\t" * 200000 + "@\n", 1)
    tambah("galat_tulisan_gedhe", 'iki "' + "a" * 500000 + '"\n', 1)

    # Indentasi lan wangun pranyatan sing rusak.
    for jeneng, sumber in [
            ("indent_tanpa_blok", "    nulis 1\n"),
            ("indent_ora_ajeg", "yen bener:\n    nulis 1\n  nulis 2\n"),
            ("blok_kosong", "yen bener:\nnulis 1\n"),
            ("blok_kosong_pungkasan", "yen bener:\n"),
            ("liyane_dhewe", "liyane:\n    nulis 1\n"),
            ("fungsi_tanpa_awak", "fungsi f():\n"),
            ("wangun_kosong", "wangun W:\nnulis 1\n"),
            ("pamilih_kosong", "pamilih P:\n    # kosong\nnulis 1\n"),
            ("cocogake_kosong", "cocogake 1:\nnulis 1\n"),
            ("titik_loro_akeh", "yen bener::\n    nulis 1\n"),
            ("iki_tanpa_jeneng", "iki = 1\n"),
            ("iki_tembung_kunci", "iki yen = 1\n"),
            ("tetepan_aneh", "1 = 2\n"),
            ("tetepan_panggilan", "fungsi f() -> utuh:\n    mbalekake 1\nf() = 2\n"),
            ("mbalekake_njaba", "mbalekake 1\n"),
            ("kanggo_rusak", "kanggo i 0 nganti 3:\n    nulis i\n"),
            ("parameter_kembar", "fungsi f(a: utuh, a: utuh):\n    nulis a\n"),
            ("perangan_kembar", "wangun W:\n    x: utuh\n    x: utuh\n"),
            ("definisi_kembar", "fungsi f():\n    nulis 1\nfungsi f():\n    nulis 2\n"),
            ("jinising_ora_ana", "iki x: ora_ana = 1\n"),
            ("generik_aneh", "iki x: dhaptar<utuh, utuh> = []\n"),
            ("generik_kosong", "iki x: dhaptar<> = []\n"),
            ("generik_ora_ditutup", "iki x: dhaptar<utuh = []\n"),
            ("silihan_loro", "fungsi f(a: &&utuh):\n    nulis 1\n"),
            ("wangun_dhewe", "wangun W:\n    x: W\n"),
            ("wangun_muter", "wangun A:\n    x: B\nwangun B:\n    x: A\n"),
            ("wangun_mbok_muter", "wangun W:\n    x: mbokmenawa<W>\n"),
            ("pamilih_muter", "pamilih P:\n    V(P)\n"),
            ("jembar_njero", "fungsi f():\n    wadah x: utuh = 0\n"),
            ("jembar_aneh", "wadah x: pecahan = 1.5\n"),
            ("nganggo_njero", "yen bener:\n    nganggo dhata\n"),
            ("pustaka_ora_ana", "nganggo ora_ana_pustaka\n"),
            ("impor_tanpa_alias", 'nganggo "alat.jowo"\n'),
            ("impor_ilang", 'nganggo "ora-ana-babar-blas.jowo" dadi x\n'),
            ("impor_dalan_raksasa", 'nganggo "' + "a" * 200000 + '.jowo" dadi x\n'),
            ("impor_alias_raksasa", "nganggo dhata dadi " + "x" * 200000 + "\nx.ora_ana()\n"),
            ("isian_kurang", "nulis dawa()\n"),
            ("isian_kakehan", "nulis dawa(\"a\", \"b\", \"c\")\n"),
            ("khusus_kosong", "lebokake()\n"),
            ("khusus_kurang", "iki p: peta<tulisan, utuh> = {}\nnulis jupuk(p)\n"),
            ("kasil_kosong", "iki x: asil<utuh, tulisan> = Kasil()\n"),
            ("tambah_siji", "tambah(1)\n"),
            ("panggilan_ora_ana", "ora_ana_fungsi(1, 2, 3)\n"),
            ("modul_ora_diimpor", "nulis alat.f(1)\n"),
            ("indeks_tulisan", 'iki x = [1]\nnulis x["a"]\n'),
            ("pitakon_aneh", "fungsi f() -> utuh:\n    mbalekake 1?\n"),
            ("pola_aneh", "cocogake 1:\n    1 + 2: nulis 1\n"),
            ("pola_varian_ora_ana", "cocogake 1:\n    OraAnaVarian(x): nulis x\n"),
            ("silihan_dipindah", "iki s = \"a\"\niki t = s\nnulis s\n"),
    ]:
        tambah(jeneng, sumber, 1)
    tambah("wangun_dhaptar_dhewe", "wangun W:\n    x: dhaptar<W>\nnulis 1\n", 0)
    # Tab dietung 4 spasi, lan pranyatan oleh luwih saka siji saben
    # baris; kalorone prilaku lawas sing disengaja.
    tambah("tab_spasi", "yen bener:\n\t nulis 1\n \tnulis 2\n", 0)
    tambah("pranyatan_kembar", "nulis 1 nulis 2\n", 0)
    tambah("fungsi_rekursif",
           "fungsi f(n: utuh) -> utuh:\n    mbalekake f(n)\nnulis 1\n", 0)
    return k


def kasus_modul(w, wates_wektu):
    """Impor: puteran, rante jero, jembar, rusak, lan wangun layang aneh."""
    oyod = w / "modul"
    oyod.mkdir()

    def gawe(jeneng, layang, utama="utama.jowo", dikarepake=None):
        d = oyod / jeneng
        d.mkdir(parents=True, exist_ok=True)
        ukuran = 0
        for relatip, isi in layang.items():
            p = d / relatip
            p.parent.mkdir(parents=True, exist_ok=True)
            if isi is None:
                p.mkdir(exist_ok=True)
                continue
            bita = isi if isinstance(isi, bytes) else isi.encode()
            p.write_bytes(bita)
            ukuran += len(bita)
        priksa(f"modul/{jeneng}", d / utama, ukuran, wates_wektu, dikarepake)

    fungsi = "fungsi f() -> utuh:\n    mbalekake 1\n"
    gawe("dhewe", {"utama.jowo": 'nganggo "utama.jowo" dadi dhewe\nnulis 1\n'}, dikarepake=1)
    gawe("puteran_loro", {
        "utama.jowo": 'nganggo "a.jowo" dadi a\nnulis a.f()\n',
        "a.jowo": 'nganggo "b.jowo" dadi b\n' + fungsi,
        "b.jowo": 'nganggo "a.jowo" dadi a\n' + fungsi}, dikarepake=1)
    gawe("puteran_utama", {
        "utama.jowo": 'nganggo "a.jowo" dadi a\nnulis 1\n',
        "a.jowo": 'nganggo "utama.jowo" dadi u\n' + fungsi}, dikarepake=1)
    gawe("inten", {
        "utama.jowo": 'nganggo "a.jowo" dadi a\nnganggo "b.jowo" dadi b\nnulis a.f(), b.f()\n',
        "a.jowo": 'nganggo "dhasar.jowo" dadi d\n' + fungsi,
        "b.jowo": 'nganggo "dhasar.jowo" dadi d\n' + fungsi,
        "dhasar.jowo": fungsi}, dikarepake=0)
    gawe("alias_kembar", {
        "utama.jowo": 'nganggo "a.jowo" dadi x\nnganggo "a.jowo" dadi x\n',
        "a.jowo": fungsi}, dikarepake=1)
    gawe("alias_tabrakan", {
        "utama.jowo": 'nganggo "a.jowo" dadi f\n' + fungsi,
        "a.jowo": fungsi}, dikarepake=1)
    gawe("dudu_jowo", {
        "utama.jowo": 'nganggo "a.txt" dadi a\n', "a.txt": fungsi}, dikarepake=1)
    gawe("wadhah", {
        "utama.jowo": 'nganggo "a.jowo" dadi a\n', "a.jowo": None}, dikarepake=1)
    gawe("non_utf8", {
        "utama.jowo": 'nganggo "a.jowo" dadi a\n', "a.jowo": b"fungsi \xff():\n"},
        dikarepake=1)
    gawe("jero_njero_modul", {
        "utama.jowo": 'nganggo "a.jowo" dadi a\nnulis a.f()\n',
        "a.jowo": "fungsi f() -> utuh:\n    mbalekake " + "(" * 20000 + "1"
                  + ")" * 20000 + "\n"}, dikarepake=1)
    gawe("pranyatan_modul", {
        "utama.jowo": 'nganggo "a.jowo" dadi a\n', "a.jowo": "nulis 1\n"},
        dikarepake=1)
    # Wiwit v0.29.0 jembar modul impor sah (privat modul-e dhewe);
    # sing tetep ditolak publik wadah lan akses alias.jeneng.
    gawe("jembar_modul", {
        "utama.jowo": 'nganggo "a.jowo" dadi a\nnulis a.f(), a.f()\n',
        "a.jowo": "wadah x: utuh = 0\nfungsi f() -> utuh:\n"
                  "    x = x + 1\n    mbalekake x\n"},
        dikarepake=0)
    gawe("jembar_modul_publik", {
        "utama.jowo": 'nganggo "a.jowo" dadi a\nnulis a.f()\n',
        "a.jowo": "publik wadah x: utuh = 0\n" + fungsi},
        dikarepake=1)
    gawe("jembar_modul_alias", {
        "utama.jowo": 'nganggo "a.jowo" dadi a\nnulis a.x\n',
        "a.jowo": "wadah x: utuh = 0\n" + fungsi},
        dikarepake=1)
    gawe("munggah", {
        "njero/utama.jowo": 'nganggo "../a.jowo" dadi a\nnulis a.f()\n',
        "a.jowo": fungsi}, utama="njero/utama.jowo", dikarepake=0)
    gawe("titik_titik", {
        "utama.jowo": 'nganggo "' + "../" * 200 + 'ora-ana.jowo" dadi a\n'},
        dikarepake=1)

    # Rante impor: sing lumrah sah, sing kakehan jero galat rapi
    # (pemuat rekursif, dadi tanpa wates tumpukane sing dadi wates).
    for jeneng, cacah, dikarepake in [("rante_100", 100, 0),
                                      ("rante_400", 400, 1)]:
        layang = {"utama.jowo": 'nganggo "m0.jowo" dadi m\nnulis m.f()\n'}
        for i in range(cacah):
            layang[f"m{i}.jowo"] = (
                (f'nganggo "m{i + 1}.jowo" dadi sabanjure\n' if i + 1 < cacah else "")
                + fungsi)
        gawe(jeneng, layang, dikarepake=dikarepake)
    # Puteran sing dawa: pesen rante ora oleh raksasa.
    layang = {"utama.jowo": 'nganggo "m0.jowo" dadi m\nnulis 1\n'}
    for i in range(100):
        layang[f"m{i}.jowo"] = f'nganggo "m{(i + 1) % 100}.jowo" dadi sabanjure\n' + fungsi
    gawe("puteran_dawa", layang, dikarepake=1)
    # Akeh modul cethek.
    layang = {"utama.jowo": "".join(f'nganggo "m{i}.jowo" dadi a{i}\n'
                                    for i in range(600)) + "nulis a0.f()\n"}
    layang.update({f"m{i}.jowo": fungsi for i in range(600)})
    gawe("jembar_600", layang, dikarepake=0)


def main():
    argumen = argparse.ArgumentParser(description=__doc__)
    argumen.add_argument("--akeh", type=int, default=6000,
                         help="cacah kasus mutasi; program acak separone (bawaan 6000)")
    argumen.add_argument("--benih", type=int, default=20261213,
                         help="benih acak (bawaan ajeg, asil bisa dibaleni)")
    argumen.add_argument("--wates-wektu", type=float, default=5.0,
                         help="wates wektu saben kasus, detik")
    pilihan = argumen.parse_args()
    # Binari utama adalah binari Jowo hasil bootstrap; suite tidak
    # membangun kompiler sendiri dan tidak memakai Cargo/rustc.
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, "
              "atau letakkan hasil bootstrap di asil/jowo)")
        return 1
    wiwit = time.time()
    w = Path(tempfile.mkdtemp(prefix="fuzz-kompiler-"))
    try:
        korpus = gawe_korpus(w)
        # Korpus asli dhisik (lan dibaleni: asil kudu deterministik).
        for jeneng, _, dikompile in korpus:
            priksa(f"asli/{jeneng}", dikompile, dikompile.stat().st_size,
                   pilihan.wates_wektu,
                   dikarepake=0 if jeneng.startswith("benih/") else None,
                   baleni=True)
        d = w / "tetep"
        d.mkdir()
        for jeneng, sumber, dikarepake in kasus_tetep():
            p = d / f"{jeneng}.jowo"
            bita = sumber if isinstance(sumber, bytes) else sumber.encode()
            p.write_bytes(bita)
            priksa(f"tetep/{jeneng}", p, len(bita), pilihan.wates_wektu,
                   dikarepake)
        kasus_modul(w, pilihan.wates_wektu)

        acak = random.Random(pilihan.benih)
        for i in range(pilihan.akeh // 2):
            sumber = program_acak(acak).encode()
            p = d / "acak.jowo"
            p.write_bytes(sumber)
            priksa(f"program-acak[{i}]", p, len(sumber), pilihan.wates_wektu,
                   baleni=(i % 200 == 0))
            if len(GAGAL) >= 20:
                break
        asli = {p: p.read_bytes() for _, p, _ in korpus}
        for i in range(pilihan.akeh):
            jeneng, dirusak, dikompile = korpus[acak.randrange(len(korpus))]
            bita = mutasi(acak, asli[dirusak])
            dirusak.write_bytes(bita)
            try:
                priksa(f"mutasi[{i}] {jeneng}", dikompile,
                       len(bita) + dikompile.stat().st_size,
                       pilihan.wates_wektu, baleni=(i % 200 == 0))
            finally:
                dirusak.write_bytes(asli[dirusak])
            if len(GAGAL) >= 20:
                print("mandheg: wis 20 gagal")
                break
    finally:
        shutil.rmtree(w, ignore_errors=True)
    print(f"\n{CACAH - len(GAGAL)}/{CACAH} kasus lulus "
          f"({time.time() - wiwit:.1f} detik, benih {pilihan.benih})")
    for g in GAGAL:
        print("GAGAL", g)
    if GAGAL:
        return 1
    print("FUZZ KOMPILER KABEH LULUS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
