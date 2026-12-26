#!/usr/bin/env python3
"""E2E optimasi struktur data Jowo v0.28.0 (inti, dudu Laras).

Sing dibuktekake semantik ora owah sawise optimasi runtime/
backend/mesin v0.28.0:

- peta: kunci tulisan cendhak 0-8 bita (banding tembung
  bertopeng), kunci >8 bita, awalan padha beda isi, nimpa
  posisi tetep, busak tengah + lebokake maneh menyang mburi,
  urutan kunci_kabeh/tampil, tuwuh ngliwati ambang, busak
  massal banjur golek maneh, COW salinan, kunci ora ana galat;
- dhaptar: tambah var lokal (elemen skalar/heap/alias awake
  dhewe), indeks var lokal lan indeks ekspresi bertelpon,
  indeks negatif/njaba wates trap (weton 101);
- tetep var lokal langsung: skalar, heap s = s, tulisan
  s = s + "x", mutasi liwat &owah ing RHS;
- kanggo: a > b ora mlaku, a == b sepisan, mandheg/terusake,
  wates cedhak i64 MAX ora overflow;
- tulisan: gabung cendhak/panjang/alias, dadi_tulisan 0,
  negatif, i64 MIN, 19 digit;
- soak alokasi/bebas campuran ukuran (dhaptar/tulisan/peta)
  kanthi ceksum, kanggo double-free/UAF/kebocoran kasar;
- binari deterministik byte-identik kompile kaping pindho,
  target aarch64 lan Windows tetep kekompile (kompile thok;
  mlaku aarch64/PE diuji suite liya nganggo qemu/wine).

Jalankan: python3 uji/optimasi_struktur_028_e2e.py [jalur-jowo]
jalur-jowo = binari Jowo bootstrap backend asli. Setel
JOWO_ASLI=1 untuk menambahkan --backend=asli secara eksplisit.
"""
import hashlib
import os
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
ASLI = ["--backend=asli"] if os.environ.get("JOWO_ASLI") else []

CACAH = 0
GAGAL = []


def priksa(jeneng, kahanan, rincian=""):
    global CACAH
    CACAH += 1
    if kahanan:
        print(f"  ok {jeneng}")
    else:
        GAGAL.append(jeneng + (f": {rincian}" if rincian else ""))
        print(f"  GAGAL {jeneng} {rincian}")


def lakokake(cmd, cwd=None, wates=180):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True,
                           text=True, timeout=wates)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return -999, "", "timeout"


def kompile(tmp, jeneng, sumber, target=None):
    layang = tmp / f"{jeneng}.jowo"
    layang.write_text(sumber)
    metu = tmp / jeneng
    cmd = [str(JOWO)] + ASLI + [str(layang), "-o", str(metu)]
    if target:
        cmd += ["--target", target]
    kode, _, err = lakokake(cmd, cwd=tmp)
    return kode, metu, err


def kasus(tmp, jeneng, sumber, dikarepake, wates=180):
    kode, metu, err = kompile(tmp, jeneng, sumber)
    if kode != 0:
        priksa(jeneng, False, f"kompile kode={kode} err={err[:400]!r}")
        return
    kode, out, err = lakokake([str(metu)], cwd=tmp, wates=wates)
    priksa(jeneng, kode == 0 and out == dikarepake,
           f"kode={kode} metu={out!r} dikarepake={dikarepake!r} err={err[:400]!r}")


def kasus_trap(tmp, jeneng, sumber):
    kode, metu, err = kompile(tmp, jeneng, sumber)
    if kode != 0:
        priksa(jeneng, False, f"kompile kode={kode} err={err[:400]!r}")
        return
    kode, out, err = lakokake([str(metu)], cwd=tmp)
    priksa(jeneng, kode == 101 and "njaba wates" in err,
           f"kode={kode} metu={out!r} err={err[:200]!r}")


def main():
    if not JOWO.exists():
        print(f"jowo ora ketemu: {JOWO}")
        return 2
    with tempfile.TemporaryDirectory(prefix="jowo-struktur28-") as td:
        tmp = Path(td)

        # Kunci cendhak 0-8 bita lan >8 bita, awalan padha.
        kasus(tmp, "peta-kunci-cendhak", '''
iki p: peta<tulisan, utuh> = {}
lebokake(p, "", 0)
lebokake(p, "a", 1)
lebokake(p, "ab", 2)
lebokake(p, "abc", 3)
lebokake(p, "abcd", 4)
lebokake(p, "abcde", 5)
lebokake(p, "abcdef", 6)
lebokake(p, "abcdefg", 7)
lebokake(p, "abcdefgh", 8)
lebokake(p, "abcdefghi", 9)
lebokake(p, "abcdefghij", 10)
lebokake(p, "abcx", 44)
lebokake(p, "abcd", 404)
nulis dawa(p), p[""], p["a"], p["abcd"], p["abcdefgh"], p["abcdefghi"], p["abcx"]
nulis kunci_kabeh(p)
nulis ana_kunci(p, "abc"), ana_kunci(p, "abx"), ana_kunci(p, "abcdefghx"), ana_kunci(p, "")
nulis busak(p, "abcd"), busak(p, "abcd"), dawa(p), ana_kunci(p, "abcd")
lebokake(p, "abcd", 4)
nulis kunci_kabeh(p), p["abcd"]
nulis jupuk(p, "abcdefg"), jupuk(p, "oraana")
''', '12 0 1 404 8 9 44\n'
     '["", "a", "ab", "abc", "abcd", "abcde", "abcdef", "abcdefg", "abcdefgh", "abcdefghi", "abcdefghij", "abcx"]\n'
     'true false false true\n'
     'true false 11 false\n'
     '["", "a", "ab", "abc", "abcde", "abcdef", "abcdefg", "abcdefgh", "abcdefghi", "abcdefghij", "abcx", "abcd"] 4\n'
     'Some(7) None\n')

        # Tuwuh + busak massal kunci tulisan cendhak (1-3 bita).
        kasus(tmp, "peta-tuwuh-busak", '''
iki m: peta<tulisan, utuh> = {}
kanggo i ing 0 nganti 199:
    lebokake(m, dadi_tulisan(i), i * 2)
iki gunggung = 0
kanggo i ing 0 nganti 199:
    gunggung = gunggung + m[dadi_tulisan(i)]
nulis dawa(m), gunggung
kanggo i ing 0 nganti 199:
    yen i % 2 == 0:
        busak(m, dadi_tulisan(i))
nulis dawa(m), ana_kunci(m, "0"), m["1"], m["199"]
kanggo i ing 0 nganti 199:
    yen i % 2 == 0:
        lebokake(m, dadi_tulisan(i), i)
iki g2 = 0
kanggo i ing 0 nganti 199:
    g2 = g2 + m[dadi_tulisan(i)]
nulis dawa(m), g2
iki salin = salinan(m)
lebokake(salin, "1", -1)
busak(salin, "3")
nulis m["1"], ana_kunci(m, "3"), salin["1"], ana_kunci(salin, "3"), dawa(salin)
''', '200 39800\n'
     '100 false 2 398\n'
     '200 29900\n'
     '2 true -1 false 199\n')

        # Kunci utuh/bolean/dhaptar/gandhengan/mbokmenawa.
        kasus(tmp, "peta-kunci-ragam", '''
iki a: peta<utuh, tulisan> = {}
kanggo i ing 0 nganti 99:
    lebokake(a, i - 50, dadi_tulisan(i))
nulis dawa(a), a[-50], a[0], a[49], ana_kunci(a, 50)
iki b: peta<bolean, utuh> = {bener: 1, salah: 0}
nulis b[bener], b[salah], dawa(b)
iki c: peta<dhaptar<utuh>, utuh> = {}
lebokake(c, [1, 2], 12)
lebokake(c, [1, 3], 13)
lebokake(c, [], 0)
nulis c[[1, 2]], c[[1, 3]], c[[]], ana_kunci(c, [2, 1]), dawa(c)
iki d: peta<(utuh, tulisan), utuh> = {}
lebokake(d, (1, "a"), 11)
lebokake(d, (1, "b"), 12)
lebokake(d, (2, "a"), 21)
nulis d[(1, "a")], d[(1, "b")], d[(2, "a")], dawa(d)
iki e: peta<mbokmenawa<utuh>, utuh> = {}
lebokake(e, Ana(5), 50)
lebokake(e, OraAna, 0)
nulis e[Ana(5)], e[OraAna], ana_kunci(e, Ana(6)), dawa(e)
''', '100 0 50 99 false\n'
     '1 0 2\n'
     '12 13 0 false 3\n'
     '11 12 21 3\n'
     '50 0 false 2\n')

        kasus(tmp, "dhaptar-tambah-indeks", '''
fungsi indeks_ku() -> utuh:
    mbalekake 2
iki d: dhaptar<utuh> = []
kanggo i ing 0 nganti 999:
    tambah(d, i)
iki g = 0
kanggo i ing 0 nganti 999:
    g = g + d[i]
nulis dawa(d), g, d[0], d[999], d[indeks_ku()]
iki e: dhaptar<dhaptar<utuh>> = [[1, 2], [3]]
tambah(e, e[0])
tambah(e[1], 4)
nulis dawa(e), dawa(e[0]), dawa(e[1]), dawa(e[2]), e[2][1], e[1][1]
iki s: dhaptar<tulisan> = []
kanggo i ing 0 nganti 99:
    tambah(s, "x" + dadi_tulisan(i))
nulis dawa(s), s[0], s[99], dawa(s[50])
iki salin = salinan(d)
tambah(salin, 1000)
nulis dawa(d), dawa(salin), salin[1000]
''', '1000 499500 0 999 2\n'
     '3 2 2 2 2 4\n'
     '100 x0 x99 3\n'
     '1000 1001 1000\n')

        kasus_trap(tmp, "indeks-negatif", '''
iki d: dhaptar<utuh> = [1, 2, 3]
iki i = 0 - 1
nulis d[i]
''')
        kasus_trap(tmp, "indeks-njaba", '''
iki d: dhaptar<utuh> = [1, 2, 3]
nulis d[3]
''')

        kasus(tmp, "tetep-var-lokal", '''
fungsi owahi(x: &owah utuh) -> utuh:
    *x = *x + 1
    mbalekake *x + 10
iki a = 5
a = a + 1
a = owahi(&owah a)
nulis a
iki s = "halo"
s = s
s = s + " donya"
s = s + "!"
nulis s, dawa(s)
iki d: dhaptar<utuh> = [1, 2]
d = d
tambah(d, 3)
iki e = d
d = [9]
nulis dawa(d), d[0], dawa(e), e[2]
iki p: peta<tulisan, utuh> = {"a": 1}
p = p
p["b"] = 2
iki q = salinan(p)
p["c"] = 3
nulis dawa(p), dawa(q), ana_kunci(q, "c")
iki b = salah
b = bener
nulis b
''', '17\n'
     'halo donya! 11\n'
     '1 9 3 3\n'
     '3 2 false\n'
     'true\n')

        kasus(tmp, "kanggo-wates", '''
iki cacah = 0
kanggo i ing 5 nganti 3:
    cacah = cacah + 1
nulis cacah
kanggo i ing 7 nganti 7:
    cacah = cacah + i
nulis cacah
iki g = 0
kanggo i ing 1 nganti 10:
    yen i % 2 == 0:
        terusake
    yen i > 7:
        mandheg
    g = g + i
nulis g
kanggo i ing 9223372036854775806 nganti 9223372036854775807:
    nulis i
iki pungkasan = 3
iki g2 = 0
kanggo i ing 1 nganti pungkasan:
    pungkasan = 100
    g2 = g2 + i
nulis g2, pungkasan
''', '0\n'
     '7\n'
     '16\n'
     '9223372036854775806\n'
     '9223372036854775807\n'
     '6 100\n')

        kasus(tmp, "tulisan-gabung-format", '''
iki s = ""
kanggo i ing 0 nganti 99:
    s = s + "x"
nulis dawa(s)
iki a = "abc"
iki b = a + "d"
iki c = a + "defghij"
iki d = "0123456789" + "abcdefghij"
nulis a, b, c, d, dawa(d)
nulis dadi_tulisan(0), dadi_tulisan(7), dadi_tulisan(-7)
nulis dadi_tulisan(9223372036854775807)
nulis dadi_tulisan(-9223372036854775807 - 1)
nulis dadi_tulisan(1000000000000000000)
iki e = dadi_tulisan(-42) + "!"
nulis e, dawa(e)
iki f = "p" + ""
iki g = "" + "q"
nulis f, g, dawa(f), dawa(g)
''', '100\n'
     'abc abcd abcdefghij 0123456789abcdefghij 20\n'
     '0 7 -7\n'
     '9223372036854775807\n'
     '-9223372036854775808\n'
     '1000000000000000000\n'
     '-42! 4\n'
     'p q 1 1\n')

        # Soak alokasi/bebas campuran: obyek cendhak daur ulang
        # freelist, tulisan/peta/dhaptar ganti-ganti ukuran.
        kasus(tmp, "soak-alokasi", '''
iki g = 0
kanggo i ing 0 nganti 49999:
    iki d: dhaptar<utuh> = [i, i + 1, i + 2]
    iki s = "k" + dadi_tulisan(i)
    iki p: peta<tulisan, utuh> = {}
    lebokake(p, s, i)
    g = g + d[1] + p[s] + dawa(s)
nulis g
iki g2 = 0
kanggo i ing 0 nganti 9999:
    iki d: dhaptar<tulisan> = []
    kanggo j ing 0 nganti 9:
        tambah(d, dadi_tulisan(i * 10 + j))
    g2 = g2 + dawa(d[9])
nulis g2
''', '2500288890\n'
     '48889\n', wates=300)

        # Determinisme + target silang (kompile thok).
        sumber = 'nulis "halo", 1 + 2\n'
        kode1, metu1, err1 = kompile(tmp, "det1", sumber)
        kode2, metu2, err2 = kompile(tmp, "det2", sumber)
        padha = (kode1 == 0 and kode2 == 0 and
                 hashlib.sha256(metu1.read_bytes()).digest() ==
                 hashlib.sha256(metu2.read_bytes()).digest())
        priksa("deterministik", padha, f"kode={kode1},{kode2} err={err1[:200]!r}{err2[:200]!r}")
        for jeneng, target in [("aarch64", "aarch64-unknown-linux-musl"),
                               ("windows", "x86_64-pc-windows-gnu")]:
            kode, metu, err = kompile(tmp, f"target-{jeneng}", sumber, target)
            berkas = metu if metu.exists() else Path(str(metu) + ".exe")
            priksa(f"target-{jeneng}", kode == 0 and berkas.exists() and berkas.stat().st_size > 0,
                   f"kode={kode} err={err[:300]!r}")

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL:", "; ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
