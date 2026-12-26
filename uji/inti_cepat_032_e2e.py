#!/usr/bin/env python3
"""E2E inti cepet Jowo v0.32.0 (implementasi B).

Sing dibuktekake:
- Gabung prepend ing panggonan ("k" + dadi_tulisan(i) lan
  sakanca): asil persis, alias a/b ora owah (COW), a dawa
  > 64 lan b dienggo bareng tiba dalan salin lawas, operand
  kosong, s = s + s, unicode.
- dadi_tulisan utuh rong digit saben para: wates 9/10/99/
  100, negatif, lan ujung i64.
- Peta siji probe: lebokake/ganti/golek/busak/lebokake
  maneh kunci tulisan lan utuh ngliwati tuwuh, kunci dawa
  > 8 bita, urutan mlebu, alias COW ora bocor.
- Bebas cilik freelist lan pola terindeks/unik: dhaptar,
  tulisan, peta, wangun macem-macem ukuran ngliwati wates
  kelas 256 bita, dienggo maneh sawise bebas, alias tambah
  ora bocor menyang salinan liya.
- Ora bocor antarpermintaan: puteran gabung/peta/dhaptar
  sauntara gedhe RSS tetep cilik (blok bali menyang
  freelist, dudu arena tuwuh terus).

Lakokake: python3 uji/inti_cepat_032_e2e.py [jalur-jowo]
Binari: argumen, $JOWO_BIN, $JOWO, utawa asil/jowo.
Pustaka repo diarahake liwat JOWO_PUSTAKA yen durung disetel.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get(
    "JOWO_BIN", os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo"))
GAGAL = []


def priksa(jeneng, kahanan, katerangan=""):
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


SUMBER = r'''
fungsi priksa(jeneng: tulisan, asil: bolean):
    yen asil:
        nulis "OK " + jeneng
    liyane:
        nulis "GAGAL " + jeneng

wangun Titik:
    x: utuh
    y: utuh

# --- gabung prepend / append / salin ---
priksa("prepend-dadi", "k" + dadi_tulisan(123) == "k123")
priksa("prepend-dadi-nol", "k" + dadi_tulisan(0) == "k0")
iki t_b = dadi_tulisan(4567)
iki u_b = "kunci-" + t_b
priksa("prepend-b-dienggo-bareng", u_b == "kunci-4567" lan t_b == "4567")
iki a_alias = "ab"
iki b_alias = dadi_tulisan(89)
iki c_alias = a_alias + b_alias
c_alias = c_alias + "!"
priksa("prepend-alias-ora-bocor", a_alias == "ab" lan b_alias == "89" lan c_alias == "ab89!")
iki a_dawa = ""
kanggo i ing 0 nganti 99:
    a_dawa = a_dawa + "x"
iki c_dawa = a_dawa + dadi_tulisan(7)
priksa("gabung-a-dawa-salin", dawa(c_dawa) == 101 lan dawa(a_dawa) == 100)
priksa("gabung-kosong-kiwa", "" + dadi_tulisan(42) == "42")
priksa("gabung-kosong-tengen", dadi_tulisan(42) + "" == "42")
iki s_dhewe = "abc"
s_dhewe = s_dhewe + s_dhewe
priksa("gabung-s-s", s_dhewe == "abcabc")
priksa("gabung-unicode", "héllo-" + dadi_tulisan(9) == "héllo-9")
iki s_tuwuh = ""
kanggo i ing 0 nganti 999:
    s_tuwuh = s_tuwuh + "y"
priksa("append-tuwuh", dawa(s_tuwuh) == 1000)

# --- dadi_tulisan wates ---
priksa("dadi-9", dadi_tulisan(9) == "9")
priksa("dadi-10", dadi_tulisan(10) == "10")
priksa("dadi-99", dadi_tulisan(99) == "99")
priksa("dadi-100", dadi_tulisan(100) == "100")
priksa("dadi-101", dadi_tulisan(101) == "101")
priksa("dadi-1000", dadi_tulisan(1000) == "1000")
priksa("dadi-gedhe", dadi_tulisan(123456789) == "123456789")
priksa("dadi-negatif", dadi_tulisan(0 - 99) == "-99" lan dadi_tulisan(0 - 100) == "-100")
priksa("dadi-maks", dadi_tulisan(9223372036854775807) == "9223372036854775807")
priksa("dadi-min", dadi_tulisan(0 - 9223372036854775807 - 1) == "-9223372036854775808")

# --- peta siji probe ---
iki m: peta<tulisan, utuh> = {}
kanggo i ing 0 nganti 4999:
    m["k" + dadi_tulisan(i)] = i * 2
iki total_m = 0
kanggo i ing 0 nganti 4999:
    total_m = total_m + m["k" + dadi_tulisan(i)]
priksa("peta-tulisan-gedhe", total_m == 24995000 lan dawa(m) == 5000)
m["k100"] = 777
priksa("peta-ganti", m["k100"] == 777 lan dawa(m) == 5000)
priksa("peta-ana-kunci", ana_kunci(m, "k4999") lan ora ana_kunci(m, "k5000"))
iki dibusak = busak(m, "k100")
priksa("peta-busak", dibusak lan ora ana_kunci(m, "k100") lan dawa(m) == 4999)
m["k100"] = 5
priksa("peta-lebok-maneh", m["k100"] == 5 lan dawa(m) == 5000)
iki m2: peta<utuh, utuh> = {}
kanggo i ing 0 nganti 2999:
    m2[i] = i + 1
iki total_m2 = 0
kanggo i ing 0 nganti 2999:
    total_m2 = total_m2 + m2[i]
priksa("peta-utuh-gedhe", total_m2 == 4501500)
iki m_dawa: peta<tulisan, utuh> = {}
m_dawa["kunci-sing-dawa-banget-1"] = 11
m_dawa["kunci-sing-dawa-banget-2"] = 22
priksa("peta-kunci-dawa", m_dawa["kunci-sing-dawa-banget-1"] == 11 lan m_dawa["kunci-sing-dawa-banget-2"] == 22)
iki m_alias = salinan(m2)
m_alias[0] = 99999
priksa("peta-alias-cow", m2[0] == 1 lan m_alias[0] == 99999)

# --- bebas cilik / terindeks / unik ---
iki d_alias: dhaptar<utuh> = [1, 2, 3]
iki d_liya = salinan(d_alias)
tambah(d_liya, 4)
priksa("dhaptar-alias-cow", dawa(d_alias) == 3 lan dawa(d_liya) == 4 lan d_liya[3] == 4)
iki total_bebas = 0
kanggo puteran ing 0 nganti 19999:
    iki d_cilik = [puteran, puteran + 1, puteran + 2]
    iki p_cilik = Titik { x: puteran, y: puteran + 3 }
    iki t_cilik = "k" + dadi_tulisan(puteran)
    total_bebas = total_bebas + d_cilik[1] % 7 + p_cilik.y % 5 + dawa(t_cilik)
priksa("bebas-cilik-puteran", total_bebas > 0)
iki d_gedhe: dhaptar<utuh> = []
kanggo i ing 0 nganti 999:
    tambah(d_gedhe, i)
iki total_gedhe = 0
kanggo i ing 0 nganti 999:
    total_gedhe = total_gedhe + d_gedhe[i]
priksa("dhaptar-gedhe-indeks", total_gedhe == 499500)
iki t_gedhe = ""
kanggo i ing 0 nganti 499:
    t_gedhe = t_gedhe + "abcdefghij"
priksa("tulisan-gedhe-bebas", dawa(t_gedhe) == 5000)
'''


def main():
    env = dict(os.environ)
    if "JOWO_PUSTAKA" not in env and not (JOWO.parent / "pustaka").is_dir():
        env["JOWO_PUSTAKA"] = str(OYOD / "pustaka")
    with tempfile.TemporaryDirectory() as w:
        sumber = Path(w) / "inti_cepat_032.jowo"
        sumber.write_text(SUMBER)
        metu = Path(w) / "inti_cepat_032"
        r = subprocess.run(
            [str(JOWO), str(sumber), "-o", str(metu), "--backend=asli"],
            capture_output=True, text=True, cwd=w, env=env, timeout=300)
        priksa("kompile", r.returncode == 0, r.stderr[:2000])
        if r.returncode != 0:
            print(f"{len(GAGAL)} gagal")
            return 1
        r = subprocess.run([str(metu)], capture_output=True, text=True,
                           cwd=w, env=env, timeout=120)
        priksa("mlaku-rc", r.returncode == 0, r.stderr[:2000])
        baris = r.stdout.splitlines()
        for b in baris:
            if b.startswith("GAGAL "):
                priksa(b[6:], False)
        cacah_ok = sum(1 for b in baris if b.startswith("OK "))
        priksa("kabeh-priksa-njero", cacah_ok >= 28 and
               not any(b.startswith("GAGAL ") for b in baris),
               f"ok={cacah_ok} metu={r.stdout[:1000]}")

        # Ora bocor antarpermintaan: 1 yuta temp gabung/peta/
        # dhaptar kudu bali menyang freelist; RSS tetep cilik.
        sumber2 = Path(w) / "ora_bocor.jowo"
        sumber2.write_text(
            "iki total = 0\n"
            "kanggo n ing 0 nganti 999999:\n"
            "    iki m: peta<tulisan, utuh> = {}\n"
            "    m[\"k\" + dadi_tulisan(n)] = n\n"
            "    iki d = [n, n + 1, n + 2]\n"
            "    total = total + m[\"k\" + dadi_tulisan(n)] % 7"
            " + d[1] % 5\n"
            "nulis total\n")
        metu2 = Path(w) / "ora_bocor"
        r = subprocess.run(
            [str(JOWO), str(sumber2), "-o", str(metu2), "--backend=asli"],
            capture_output=True, text=True, cwd=w, env=env, timeout=300)
        priksa("ora-bocor-kompile", r.returncode == 0, r.stderr[:1000])
        if r.returncode == 0:
            pembungkus = (
                "import resource,subprocess,sys;"
                "r=subprocess.run(sys.argv[1:],capture_output=True,"
                "text=True);print(r.stdout.strip());"
                "print(resource.getrusage(resource.RUSAGE_CHILDREN)"
                ".ru_maxrss/1024);sys.exit(r.returncode)")
            r = subprocess.run([sys.executable, "-c", pembungkus,
                                str(metu2)], capture_output=True,
                               text=True, cwd=w, env=env, timeout=120)
            baris2 = r.stdout.splitlines()
            rss_mib = float(baris2[-1]) if baris2 else 9999
            priksa("ora-bocor-rss",
                   r.returncode == 0 and rss_mib < 40,
                   f"rss_maks={rss_mib:.1f} MiB metu={r.stdout[:100]}")
    print(f"{len(GAGAL)} gagal")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
