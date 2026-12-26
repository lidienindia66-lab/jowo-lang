#!/usr/bin/env python3
"""E2E optimasi peta runtime Jowo v0.16.0: indeks hash pendamping.

Sing dibuktekake: peta backend asli ora kuadratik maneh kanggo
lebokake/golek (indeks hash ing paruh kapindho alokasi sing padha,
entri tetep urut mlebu ing layout lawas), lan semantik lawas ora
owah:

- urutan iterasi/kunci_kabeh/tampil tetep urut mlebu, kalebu
  nimpa kunci lawas (posisi tetep), busak ing tengah, lan
  lebokake maneh kunci sing dibusak (pindhah menyang mburi);
- COW/salinan (salin_jero) lan alias: ngowahi salinan ora
  ndemek asline, kalebu nilai peta/dhaptar bersarang;
- padha peta ora peduli urutan mlebu, kalebu peta gedhe sing
  dibangun walikan;
- kunci utuh/tulisan/bolean/dhaptar/gandhengan/mbokmenawa
  lan gabungane, ngliwati ambang tuwuh indeks (4/8/16/...);
- busak akeh kunci banjur golek/lebokake maneh tetep bener
  (kunci utuh kanggo busak massal ing kene; busak kunci
  heap/tulisan bola-bali lan COW diuji ing
  optimasi_kompiler_e2e.py — double-decref kunci argumen
  busak sing uga ana ing v0.15.1 wis didandani ing v0.16.0);
- skala 50.000 kunci tulisan rampung cepet (dalan lawas
  kuadratik butuh menit-menitan ing ukuran iki);
- binari deterministik byte-identik antarane kompile kaping
  pindho, lan target aarch64/Windows tetep kekompile;
- kunci sing ora ana tetep galat runtime sing cetha.

Wektu skala dicithak kanggo cathetan, ora dadi gerbang lulus
amarga gumantung beban mesin; wates wektu proses sing njaga
regresi kuadratik.

Jalankan: python3 uji/optimasi_peta_e2e.py [jalur-jowo]
jalur-jowo = binari Jowo bootstrap backend asli;
mbangun: asil/jowo --backend=asli
kompiler/utama.jowo -o <jowo> karo symlink pustaka ing sandhinge.
uji/kabeh.py mbangun lan ngarahake dhewe.
"""
import hashlib
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")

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


def lakokake(cmd, cwd=None, wates=120):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True,
                           text=True, timeout=wates)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return -999, "", "timeout"


def kompile_lan_lakokake(tmp, jeneng, sumber, wates=120):
    layang = tmp / f"{jeneng}.jowo"
    layang.write_text(sumber)
    kode, _, err = lakokake([str(JOWO), str(layang), "-o", str(tmp / jeneng)],
                            cwd=tmp, wates=wates)
    if kode != 0:
        return kode, "", err
    return lakokake([str(tmp / jeneng)], cwd=tmp, wates=wates)


def kasus(tmp, jeneng, sumber, dikarepake, wates=120):
    kode, metu, err = kompile_lan_lakokake(tmp, jeneng, sumber, wates)
    priksa(jeneng, kode == 0 and metu == dikarepake,
           f"kode={kode} metu={metu!r} dikarepake={dikarepake!r} err={err[:400]!r}")


def main():
    if not JOWO.exists():
        print(f"jowo ora ketemu: {JOWO}")
        return 2
    with tempfile.TemporaryDirectory(prefix="jowo-peta16-") as td:
        tmp = Path(td)

        kasus(tmp, "dhasar-urutan", '''
iki p: peta<tulisan, utuh> = {"kopi": 5000, "teh": 3000}
lebokake(p, "roti", 7000)
p["teh"] = 3500
nulis kunci_kabeh(p)
nulis p
nulis dawa(p), p["kopi"], ana_kunci(p, "susu")
nulis jupuk(p, "roti"), jupuk(p, "susu")
iki q: peta<utuh, tulisan> = {1: "siji", 2: "loro", 3: "telu"}
nulis busak(q, 2), busak(q, 2), dawa(q)
lebokake(q, 2, "loro")
nulis kunci_kabeh(q), q[2]
iki kosong: peta<tulisan, utuh> = {}
nulis dawa(kosong), kunci_kabeh(kosong), kosong, ana_kunci(kosong, "x")
lebokake(kosong, "siji", 1)
nulis kosong["siji"], dawa(kosong)
''', '["kopi", "teh", "roti"]\n'
     '{"kopi": 5000, "teh": 3500, "roti": 7000}\n'
     '3 5000 false\n'
     'Some(7000) None\n'
     'true false 2\n'
     '[1, 3, 2] loro\n'
     '0 [] {} false\n'
     '1 1\n')

        # Ngliwati ambang tuwuh (kapasitas 8/16/32/...) lan
        # mriksa saben kunci isih ketemu sawise saben tuwuh,
        # nimpa ora ngowahi urutan, busak tengah ora ngrusak
        # golek kunci liya.
        kasus(tmp, "ambang-tuwuh", '''
iki m: peta<utuh, utuh> = {}
kanggo i ing 0 nganti 99:
    lebokake(m, i, i)
    yen m[0] != 0 utawa m[i] != i:
        nulis "kliru tuwuh", i
kanggo i ing 0 nganti 99:
    lebokake(m, i, i + 1000)
nulis dawa(m), m[0], m[99]
iki kunci = kunci_kabeh(m)
nulis kunci[0], kunci[1], kunci[99], dawa(kunci)
kanggo i ing 0 nganti 99:
    yen i % 2 == 0:
        busak(m, i)
nulis dawa(m), ana_kunci(m, 50), m[51], m[99]
iki kunci2 = kunci_kabeh(m)
nulis kunci2[0], kunci2[1], kunci2[49]
lebokake(m, 50, 5050)
iki kunci3 = kunci_kabeh(m)
nulis dawa(m), kunci3[50], m[50]
''', '100 1000 1099\n'
     '0 1 99 100\n'
     '50 false 1051 1099\n'
     '1 3 99\n'
     '51 50 5050\n')

        kasus(tmp, "cow-salin", '''
fungsi owahi(m: &owah peta<tulisan, utuh>) -> kosong:
    lebokake(*m, "any" + "ar", 999)
    lebokake(*m, "k" + dadi_tulisan(0), -1)
iki m: peta<tulisan, utuh> = {}
kanggo i ing 0 nganti 99:
    lebokake(m, "k" + dadi_tulisan(i), i)
iki salin = salinan(m)
owahi(&owah salin)
nulis dawa(m), ana_kunci(m, "any" + "ar"), m["k" + dadi_tulisan(0)]
nulis dawa(salin), salin["any" + "ar"], salin["k" + dadi_tulisan(0)]
iki salin2 = salinan(m)
lebokake(salin2, "k" + dadi_tulisan(1), -1)
nulis m["k" + dadi_tulisan(1)], salin2["k" + dadi_tulisan(1)], dawa(salin2)
iki njero: peta<tulisan, peta<tulisan, utuh>> = {}
kanggo i ing 0 nganti 49:
    iki isi: peta<tulisan, utuh> = {}
    lebokake(isi, "x", i)
    lebokake(njero, "n" + dadi_tulisan(i), isi)
iki njero2 = salinan(njero)
lebokake(njero2["n" + dadi_tulisan(10)], "x", -10)
lebokake(njero2["n" + dadi_tulisan(10)], "y", 7)
nulis njero["n" + dadi_tulisan(10)]["x"], ana_kunci(njero["n" + dadi_tulisan(10)], "y")
nulis njero2["n" + dadi_tulisan(10)]["x"], njero2["n" + dadi_tulisan(10)]["y"]
iki dh: peta<tulisan, dhaptar<tulisan>> = {}
kanggo i ing 0 nganti 49:
    lebokake(dh, "d" + dadi_tulisan(i), ["a", "b"])
iki dh2 = salinan(dh)
tambah(dh2["d" + dadi_tulisan(3)], "c")
nulis dawa(dh["d" + dadi_tulisan(3)]), dawa(dh2["d" + dadi_tulisan(3)]), dh2["d" + dadi_tulisan(3)][2]
''', '100 false 0\n'
     '101 999 -1\n'
     '1 -1 100\n'
     '10 false\n'
     '-10 7\n'
     '2 3 c\n')

        kasus(tmp, "padha", '''
iki a: peta<tulisan, utuh> = {}
iki b: peta<tulisan, utuh> = {}
kanggo i ing 0 nganti 999:
    lebokake(a, "k" + dadi_tulisan(i), i)
iki i = 999
nalika i >= 0:
    lebokake(b, "k" + dadi_tulisan(i), i)
    i = i - 1
nulis a == b, a != b
lebokake(b, "k" + dadi_tulisan(500), -1)
nulis a == b, a != b
lebokake(b, "k" + dadi_tulisan(500), 500)
nulis a == b
iki c = [salinan(a), salinan(b)]
nulis c[0] == c[1], dawa(c)
iki d: peta<utuh, peta<tulisan, utuh>> = {1: salinan(a), 2: salinan(b)}
iki e: peta<utuh, peta<tulisan, utuh>> = {2: salinan(b), 1: salinan(a)}
nulis d == e
''', 'true false\n'
     'false true\n'
     'true\n'
     'true 2\n'
     'true\n')

        kasus(tmp, "kunci-jinising", '''
iki a: peta<utuh, tulisan> = {}
kanggo i ing 0 nganti 199:
    lebokake(a, i - 100, "v" + dadi_tulisan(i))
nulis a[-100], a[0], a[99], ana_kunci(a, 100), dawa(a)
iki b: peta<bolean, utuh> = {}
lebokake(b, bener, 1)
lebokake(b, salah, 0)
nulis b[bener], b[salah], dawa(b)
iki c: peta<(tulisan, utuh), utuh> = {}
kanggo i ing 0 nganti 99:
    lebokake(c, ("k", i), i * 2)
nulis c[("k", 42)], dawa(c), ana_kunci(c, ("k", 100))
iki d: peta<dhaptar<utuh>, utuh> = {}
kanggo i ing 0 nganti 49:
    lebokake(d, [i, i + 1], i)
nulis d[[10, 11]], dawa(d), ana_kunci(d, [10, 12])
iki e: peta<mbokmenawa<tulisan>, utuh> = {}
kanggo i ing 0 nganti 49:
    lebokake(e, Ana("k" + dadi_tulisan(i)), i)
lebokake(e, OraAna, -1)
nulis e[Ana("k10")], e[OraAna], dawa(e), ana_kunci(e, Ana("k99"))
iki f: peta<dhaptar<(tulisan, dhaptar<utuh>)>, utuh> = {}
kanggo i ing 0 nganti 49:
    lebokake(f, [("a", [i, i + 1])], i)
nulis f[[("a", [10, 11])]], dawa(f)
''', 'v0 v100 v199 false 200\n'
     '1 0 2\n'
     '84 100 false\n'
     '10 50 false\n'
     '10 -1 51 false\n'
     '10 50\n')

        kasus(tmp, "busak-akeh", '''
iki m: peta<utuh, utuh> = {}
kanggo i ing 0 nganti 2999:
    lebokake(m, i, i)
iki dibusak = 0
kanggo i ing 0 nganti 2999:
    yen i % 3 == 0:
        yen busak(m, i):
            dibusak = dibusak + 1
iki total = 0
kanggo i ing 0 nganti 2999:
    yen ana_kunci(m, i):
        total = total + m[i]
nulis dawa(m), dibusak, total
iki kunci = kunci_kabeh(m)
nulis kunci[0], kunci[1], kunci[dawa(kunci) - 1]
kanggo i ing 0 nganti 2999:
    yen i % 3 == 0:
        lebokake(m, i, i)
nulis dawa(m), m[0], m[2997]
iki kunci2 = kunci_kabeh(m)
nulis kunci2[2000], kunci2[2999]
kanggo i ing 0 nganti 2999:
    yen m[i] != i:
        nulis "kliru", i
nulis "rampung"
''', '2000 1000 3000000\n'
     '1 2 2999\n'
     '3000 0 2997\n'
     '0 2997\n'
     'rampung\n')

        # Skala: 50 ewu kunci. Dalan linear lawas butuh
        # menit-menitan ing ukuran iki; wates 60 detik ing
        # ngisor sing njaga, wektu nyata dicithak.
        wiwit = time.perf_counter()
        kasus(tmp, "skala-50ewu", '''
iki m: peta<tulisan, utuh> = {}
kanggo i ing 0 nganti 49999:
    lebokake(m, "kunci-" + dadi_tulisan(i), i)
iki total = 0
kanggo i ing 0 nganti 49999:
    total = total + m["kunci-" + dadi_tulisan(i)]
nulis dawa(m), total, ana_kunci(m, "kunci-50000")
''', '50000 1249975000 false\n', wates=60)
        print(f"  skala-50ewu wektu {time.perf_counter() - wiwit:.2f} detik "
              "(kalebu kompile)")

        # Kunci sing ora ana: galat runtime cetha, dudu meneng.
        kode, metu, err = kompile_lan_lakokake(tmp, "kunci-ora-ana", '''
iki m: peta<tulisan, utuh> = {}
kanggo i ing 0 nganti 99:
    lebokake(m, "k" + dadi_tulisan(i), i)
nulis m["ora-ana"]
''')
        priksa("kunci-ora-ana galat cetha",
               kode != 0 and "kunci peta ora ana" in (metu + err),
               f"kode={kode} metu={metu!r} err={err[:200]!r}")

        # Determinisme binari lan target silang.
        layang = tmp / "skala-50ewu.jowo"
        sidik = []
        for jeneng, target in [("x86_64", None),
                               ("aarch64", "aarch64-unknown-linux-musl"),
                               ("windows", "x86_64-pc-windows-gnu")]:
            pasangan = []
            for r in (1, 2):
                metu = tmp / f"det-{jeneng}-{r}"
                cmd = [str(JOWO)]
                if target:
                    cmd += ["--target", target]
                cmd += [str(layang), "-o", str(metu)]
                kode, _, err = lakokake(cmd, cwd=tmp)
                berkas = metu if metu.exists() else Path(str(metu) + ".exe")
                pasangan.append(
                    hashlib.sha256(berkas.read_bytes()).hexdigest()
                    if kode == 0 and berkas.exists() else f"galat:{err[:200]}")
            priksa(f"deterministik {jeneng}",
                   pasangan[0] == pasangan[1] and not pasangan[0].startswith("galat"),
                   f"{pasangan}")
            sidik.append(pasangan[0])

    print(f"{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL:", "; ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
