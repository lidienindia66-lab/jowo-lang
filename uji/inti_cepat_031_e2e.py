#!/usr/bin/env python3
"""E2E inti cepet Jowo v0.31.0 (implementasi B).

Sing dibuktekake:
- Escape cithakan bertipe byte-sama karo web.html_lolos /
  html_lolos_atribut / html_alamat_aman kanggo korpus resik,
  kotor, kutip, unicode, lan alamat mbebayani
  (javascript: -> #), ing papat konteks isi/atribut/alamat/
  mentah.
- Tulisan resik sing dibalekake escape iku berbagi (dudu
  salinan jero): ngowahi asil escape utawa nilai asal ora
  bocor menyang sijine (COW/refcount), kalebu liwat &owah.
- Rante konkatenasi s = s + a + b + ... semantik padha
  append siji-siji: operand maca s lawas, s = s + s + s,
  urutan efek samping kiwa-menyang-tengen, operand sing
  ngowahi s liwat &owah (tiba dalan umum), target jembar
  mawa panggilan sing ngowahi jembar, jinising campuran
  utuh/pecahan/bolean, lan alias liya tetep utuh.
- Format pecahan: integral ing jangkauan, -0.0/0.0, ora
  integral, integral gedhe ing njaba 2^53 (digit terpendek
  beda karo eksak), NaN/tanpa wates, liwat "" + x,
  dadi_tulisan(x), lan nulis x.
- Gelombang fiber 250 lan 500 tugas langsung rampung bener
  (pool tumpukan 512/worker), kalebu gelombang kapindho
  sawise pool kebak lan tugas turu bebarengan.

Lakokake: python3 uji/inti_cepat_031_e2e.py [jalur-jowo]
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
nganggo web

wadah g_s: tulisan = "G"
wadah g_log: dhaptar<tulisan> = []

fungsi tandha(jeneng: tulisan) -> tulisan:
    tambah(g_log, jeneng)
    mbalekake jeneng

fungsi owahi_s(x: &owah tulisan) -> tulisan:
    *x = *x + "!"
    mbalekake "?"

fungsi owahi_g() -> tulisan:
    g_s = g_s + "!"
    mbalekake "?"

fungsi priksa(jeneng: tulisan, asil: bolean):
    yen asil:
        nulis "OK " + jeneng
    liyane:
        nulis "GAGAL " + jeneng

bebarengan fungsi langsung(nilai: utuh) -> utuh:
    mbalekake nilai

bebarengan fungsi turu_banjur(suwene: utuh, nilai: utuh) -> utuh:
    ngenteni turu_milidhetik(suwene)
    mbalekake nilai

bebarengan fungsi gelombang(cacah: utuh, putaran: utuh, suwene: utuh) -> utuh:
    iki total = 0
    kanggo r ing 0 nganti putaran - 1:
        iki gaweyan_kabeh: dhaptar<gaweyan<utuh>> = []
        kanggo i ing 0 nganti cacah - 1:
            yen suwene > 0:
                tambah(gaweyan_kabeh, wiwit_gaweyan(turu_banjur(suwene, 1)))
            liyane:
                tambah(gaweyan_kabeh, wiwit_gaweyan(langsung(1)))
        kanggo i ing 0 nganti cacah - 1:
            cocogake ngenteni gaweyan_kabeh[i]:
                Kasil(n):
                    total = total + n
                Kliru(e):
                    nulis_galat(e)
    mbalekake total

# --- Escape byte-sama -------------------------------------------
iki korpus: dhaptar<tulisan> = ["", "Budi Santoso", "a<b>c&d", "\"kutip\" 'siji'", "<script>alert(1)</script>", "&amp; wis entitas", "unicode éè — Jawa ꦲꦤꦕꦫꦏ", "baris\nanyar\ttab", "javascript:alert(1)", "JaVaScRiPt:alert(1)", "  javascript:alert(1)  ", "data:text/html,<b>x</b>", "https://tuladha.id/dalan?a=1&b=2", "/relatif/<dalan>", "#jangkar", "mailto:a@b.id", "vbscript:x", "////", "a b c"]
iki escape_bener = bener
kanggo siji ing korpus:
    yen web.cithakan_bertipe_tampil_isi_teks(&siji) != web.html_lolos(&siji):
        escape_bener = salah
        nulis_galat("isi beda: " + siji)
    yen web.cithakan_bertipe_tampil_atribut_teks(&siji) != web.html_lolos_atribut(&siji):
        escape_bener = salah
        nulis_galat("atribut beda: " + siji)
    yen web.cithakan_bertipe_tampil_alamat_teks(&siji) != web.html_lolos_atribut(web.html_alamat_aman(&siji)):
        escape_bener = salah
        nulis_galat("alamat beda: " + siji)
    yen web.cithakan_bertipe_tampil_mentah_teks(&siji) != siji:
        escape_bener = salah
        nulis_galat("mentah beda: " + siji)
priksa("escape-korpus-byte-sama", escape_bener)
priksa("alamat-javascript", web.cithakan_bertipe_tampil_alamat_teks("javascript:alert(1)") == "#")

# COW: asil escape resik berbagi karo asal; owahan ora bocor.
iki asal = "Budi Santoso Wibowo"
iki lolos = web.cithakan_bertipe_tampil_isi_teks(&asal)
lolos = lolos + " <b>anyar</b>"
priksa("cow-asil-ora-bocor-menyang-asal", asal == "Budi Santoso Wibowo")
iki lolos2 = web.cithakan_bertipe_tampil_atribut_teks(&asal)
asal = asal + " diganti"
priksa("cow-asal-ora-bocor-menyang-asil", lolos2 == "Budi Santoso Wibowo")
iki mentah = web.cithakan_bertipe_tampil_mentah_teks(&lolos2)
iki _owah = owahi_s(&owah mentah)
priksa("cow-mentah-owah-ora-bocor", lolos2 == "Budi Santoso Wibowo" lan mentah == "Budi Santoso Wibowo!")

# --- Rante konkatenasi ------------------------------------------
iki s = "A"
s = s + "b" + "c" + "d"
priksa("rante-dhasar", s == "Abcd")
s = "xy"
s = s + s + s
priksa("rante-s-dhewe", s == "xyxyxy")
s = "A"
s = s + dawa(s) + s + (dawa(s) * 10)
priksa("rante-operand-maca-s-lawas", s == "A1A10")
s = ""
kanggo i ing 0 nganti 19:
    s = s + "<tr><td>" + i + "</td><td>" + (i * 1500) + "</td></tr>"
iki s_append = ""
kanggo i ing 0 nganti 19:
    s_append = s_append + "<tr><td>"
    s_append = s_append + i
    s_append = s_append + "</td><td>"
    s_append = s_append + (i * 1500)
    s_append = s_append + "</td></tr>"
priksa("rante-padha-append", s == s_append)
g_log = []
s = ">"
s = s + tandha("a") + tandha("b") + tandha("c")
priksa("rante-urutan-efek", s == ">abc" lan g_log[0] == "a" lan g_log[1] == "b" lan g_log[2] == "c")
s = "A"
s = s + owahi_s(s) + "B"
priksa("rante-operand-owah-s", s == "A?B")
g_s = "G"
g_s = g_s + owahi_g() + "B"
priksa("rante-jembar-panggilan", g_s == "G?B")
g_s = "G"
g_s = g_s + "x" + 42 + "y"
priksa("rante-jembar-campuran", g_s == "Gx42y")
s = "z"
s = s + 1.5 + "-" + bener + "-" + 2.0
priksa("rante-jinising-campuran", s == "z1.5-true-2")
iki alias = "tetep"
s = alias + ""
s = s + "x" + "y" + "z"
priksa("rante-alias-utuh", alias == "tetep" lan s == "tetepxyz")
s = "A"
iki s_lawas = s + ""
s = s + s_lawas + s_lawas
priksa("rante-alias-operand", s == "AAA" lan s_lawas == "A")

# --- Format pecahan ---------------------------------------------
priksa("pecahan-integral", "" + 2.0 == "2" lan "" + -3.0 == "-3" lan "" + 1000000.0 == "1000000")
priksa("pecahan-nol", "" + 0.0 == "0" lan "" + (0.0 - 0.0) == "0")
iki neg_nol: pecahan = 0.0 / (0.0 - 1.0)
# -0.0 saka -1.0 * 0.0
iki neg_nol2: pecahan = -1.0 * 0.0
priksa("pecahan-neg-nol", "" + neg_nol2 == "-0")
priksa("pecahan-ora-integral", "" + 1.5 == "1.5" lan "" + 0.1 == "0.1" lan "" + (1.0 / 3.0) == "0.3333333333333333")
priksa("pecahan-gedhe-eksak", "" + 4503599627370496.0 == "4503599627370496")
priksa("pecahan-wates-2p53", "" + 9007199254740992.0 == "9007199254740992")
priksa("pecahan-gedhe-terpendek", "" + 123456789012345680.0 == "123456789012345680")
priksa("pecahan-nan-inf", "" + (0.0 / 0.0) == "NaN" lan "" + (1.0 / 0.0) == "inf" lan "" + (-1.0 / 0.0) == "-inf")
priksa("pecahan-dadi-tulisan", dadi_tulisan(42.0) == "42" lan dadi_tulisan(42.5) == "42.5")
nulis 7.0
nulis 7.5

# --- Fiber gelombang --------------------------------------------
priksa("fiber-250", lakokake_bebarengan(gelombang(250, 20, 0)) == 5000)
priksa("fiber-500", lakokake_bebarengan(gelombang(500, 10, 0)) == 5000)
priksa("fiber-250-turu", lakokake_bebarengan(gelombang(250, 4, 5)) == 1000)
priksa("fiber-600-ngluwihi-pool", lakokake_bebarengan(gelombang(600, 5, 0)) == 3000)
'''


def main():
    env = dict(os.environ)
    if "JOWO_PUSTAKA" not in env and not (JOWO.parent / "pustaka").is_dir():
        env["JOWO_PUSTAKA"] = str(OYOD / "pustaka")
    with tempfile.TemporaryDirectory() as w:
        sumber = Path(w) / "inti_cepat.jowo"
        sumber.write_text(SUMBER)
        metu = Path(w) / "inti_cepat"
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
        priksa("kabeh-priksa-njero", cacah_ok >= 25 and
               not any(b.startswith("GAGAL ") for b in baris),
               f"ok={cacah_ok} metu={r.stdout[:1000]}")
        priksa("nulis-pecahan", "7\n7.5\n" in r.stdout, r.stdout[:500])
        # Regresi bocor RSS: intrinsik epoch_dhetik kudu
        # decref argumen tanggal; 2 yuta panggilan biyen
        # ninggal ±80 MiB blok tanggal.
        sumber2 = Path(w) / "tanggal_bocor.jowo"
        sumber2.write_text(
            "nganggo sistem\n"
            "iki total = 0\n"
            "kanggo n ing 0 nganti 1999999:\n"
            "    total = total + sistem.wektu_epoch_dhetik("
            "sistem.wektu_saiki_utc()) % 7\n"
            "nulis total\n")
        metu2 = Path(w) / "tanggal_bocor"
        r = subprocess.run(
            [str(JOWO), str(sumber2), "-o", str(metu2), "--backend=asli"],
            capture_output=True, text=True, cwd=w, env=env, timeout=300)
        priksa("tanggal-kompile", r.returncode == 0, r.stderr[:1000])
        if r.returncode == 0:
            # ru_maxrss anak ing proses iki wis kena kompiler;
            # ukur liwat pembungkus Python sing mung nglakokake
            # binari uji.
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
            priksa("tanggal-ora-bocor-rss",
                   r.returncode == 0 and rss_mib < 40,
                   f"rss_maks={rss_mib:.1f} MiB metu={r.stdout[:100]}")
    print(f"{len(GAGAL)} gagal")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
