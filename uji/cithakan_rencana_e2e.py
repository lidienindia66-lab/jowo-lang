#!/usr/bin/env python3
"""E2E rencana render .cithakan modul web (v0.27.0).

Sing dibuktekake: kompile_teks/render_rencana nganggo data
anyar, kompile_berkas snapshot kalebu/komponen/rangka,
galat ekspresi cabang mati dilaporake nalika kompile
(nanging ora nalika render teks biyasa), traversal ditolak
nalika kompile, lan semantik loop/escape/konteks tetep.

Lakokake: JOWO=/dalan/jowo python3 uji/cithakan_rencana_e2e.py
Binari jowo kudu duwe pustaka/ ing sandhinge.
"""
import os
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
          ("" if kahanan else f"  {str(katerangan)[:500]}"))
    if not kahanan:
        GAGAL.append(jeneng)


SUMBER = r'''
nganggo web
nganggo data

fungsi cetak(jeneng: &tulisan, asil: asil<tulisan, tulisan>):
    cocogake asil:
        Kasil(isi):
            nulis jeneng, "OK", isi
        Kliru(e):
            nulis jeneng, "GALAT", e

iki wadhah = argumen(0)
iki d = data.json_objek_kosong()
iki _1 = data.json_atur(&owah d, "judhul", data.json_saka_tulisan("Siji & <b>"))
iki dh = data.json_dhaptar_kosong()
kanggo i ing 1 nganti 2:
    iki barang = data.json_objek_kosong()
    iki _a = data.json_atur(&owah barang, "jeneng", data.json_saka_tulisan("B" + i))
    iki _b = data.json_atur(&owah barang, "rega", data.json_saka_utuh(i * 500))
    iki _c = data.json_tambah(&owah dh, barang)
iki _2 = data.json_atur(&owah d, "barang_kabeh", dh)

cocogake web.cithakan_kompile_teks("<h1>{{ judhul }}</h1>{% kanggo barang ing barang_kabeh %}{{ indeks }}:{{ barang.jeneng }}={{ barang.rega }};{% rampung %}{% csrf %}", "kaca.cithakan"):
    Kasil(rencana):
        iki rencana_owah = rencana
        cetak("rencana1", web.cithakan_render_rencana(&owah rencana_owah, d, "CSRF1"))
        iki _3 = data.json_atur(&owah d, "judhul", data.json_saka_tulisan("Loro"))
        cetak("rencana2", web.cithakan_render_rencana(&owah rencana_owah, d, "CSRF2"))
    Kliru(e):
        nulis "kompile GALAT", e

cocogake web.cithakan_kompile_teks("{% yen judhul %}{{ ( }}{% liyane %}aman{% rampung %}", "kaca.cithakan"):
    Kasil(rencana):
        nulis "kompile-cabang-mati OK"
    Kliru(e):
        nulis "kompile-cabang-mati GALAT", e

iki d_mati = data.json_objek_kosong()
iki _4 = data.json_atur(&owah d_mati, "judhul", data.json_saka_bolean(salah))
cetak("teks-cabang-mati", web.cithakan_teks("{% yen judhul %}{{ ( }}{% liyane %}aman{% rampung %}", d_mati, "kaca.cithakan"))

cocogake web.cithakan_kompile_berkas("kaca.cithakan", wadhah):
    Kasil(rencana):
        iki rencana_owah = rencana
        cetak("rencana-berkas", web.cithakan_render_rencana_oyod(&owah rencana_owah, d, wadhah, "CSRF"))
        cetak("rencana-berkas2", web.cithakan_render_rencana_oyod(&owah rencana_owah, d, wadhah, "CSRF"))
    Kliru(e):
        nulis "kompile-berkas GALAT", e

cocogake web.cithakan_kompile_berkas("../metu.cithakan", wadhah):
    Kasil(rencana):
        nulis "kompile-traversal OK"
    Kliru(e):
        nulis "kompile-traversal GALAT", e

cocogake web.cithakan_kompile_berkas("ora_ana.cithakan", wadhah):
    Kasil(rencana):
        nulis "kompile-ora-ana OK"
    Kliru(e):
        nulis "kompile-ora-ana GALAT", e
'''


def main():
    with tempfile.TemporaryDirectory() as tmp:
        w = Path(tmp)
        (w / "rangka.cithakan").write_text(
            '<html><title>{% panggon judhul %}Gawan{% rampung %}</title>'
            '<body>{% panggon isi %}{% rampung %}{% csrf %}</body></html>\n')
        (w / "kertu.cithakan").write_text(
            '<article>{{ barang.jeneng }} Rp{{ barang.rega }}</article>\n')
        (w / "kaca.cithakan").write_text(
            '{% rangka "rangka.cithakan" %}'
            '{% bageyan judhul %}{{ judhul }}{% rampung %}'
            '{% kanggo barang ing barang_kabeh %}'
            '{% komponen "kertu.cithakan" barang %}{% rampung %}\n')
        sumber = w / "uji_rencana.jowo"
        sumber.write_text(SUMBER)
        binari = w / "uji_rencana"
        env = dict(os.environ, JOWO_TANPA_CACHE="1")
        r = subprocess.run([str(JOWO), "kompile", str(sumber), "-o",
                            str(binari), "--target", "linux-x86_64"],
                           capture_output=True, text=True, timeout=300,
                           env=env)
        priksa("kompile program uji", r.returncode == 0, r.stderr)
        if r.returncode != 0:
            return 1
        r = subprocess.run([str(binari), str(w)], capture_output=True,
                           text=True, timeout=60)
        priksa("program uji mlaku", r.returncode == 0, r.stderr)
        weton = r.stdout
        priksa("rencana render data kapisan",
               "rencana1 OK <h1>Siji &amp; &lt;b&gt;</h1>"
               "0:B1=500;1:B2=1000;CSRF1" in weton, weton)
        priksa("rencana render data anyar",
               "rencana2 OK <h1>Loro</h1>0:B1=500;1:B2=1000;CSRF2"
               in weton, weton)
        priksa("kompile nglaporake galat cabang mati",
               "kompile-cabang-mati GALAT kaca.cithakan:1:" in weton, weton)
        priksa("render teks cabang mati tetep aman",
               "teks-cabang-mati OK aman" in weton, weton)
        priksa("rencana berkas rangka+komponen",
               "rencana-berkas OK <html><title>Loro</title><body>"
               "<article>B1 Rp500</article>" in weton, weton)
        priksa("rencana berkas render kapindho padha",
               weton.count("<article>B2 Rp1000</article>") == 2, weton)
        priksa("kompile traversal ditolak",
               "kompile-traversal GALAT" in weton, weton)
        priksa("kompile berkas ora ana ditolak",
               "kompile-ora-ana GALAT" in weton, weton)
    print(f"{CACAH - len(GAGAL)}/{CACAH} lulus")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
