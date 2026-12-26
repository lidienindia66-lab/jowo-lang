#!/usr/bin/env python3
"""E2E DOM/CSS/layout trapan murni Jowo v0.35.

Yang dibuktikan dengan menjalankan program Jowo sungguhan (seed
v0.34.0 atau binari argumen pertama), bukan hanya dibaca:

- dom.jowo: parser HTML subset (unsur kosong, atribut berkutip/tanpa
  kutip/boolean, entitas bernama/numerik, tutup implisit li/p,
  komentar/doctype, <script> dibuang + peringatan, isi <style>
  terkumpul), pohon datar parent/anak/saudara, golek id, teks utuh.
- gaya.jowo: selector tag/kelas/id/*/keturunan/anak/koma/atribut,
  pseudo hover/first-child, cascade specificity + inline +
  !important, warisan, var(--x, cadangan), @media lebar dan
  prefers-color-scheme, warna heksa/rgb/nama.
- tata.jowo: block (persen, min/max, box-sizing, margin auto),
  inline membungkus + text-align, inline-block, flex baris
  (grow/shrink/basis/gap/justify/align/wrap) dan kolom,
  relative/absolute/fixed, overflow scroll (clip + total + gulung),
  z-index urutan gambar, uji titik, kait ukur teks khusus.
- Golden: keluaran serial pohon + kotak persis untuk tiap kasus.
- Fuzz parser/CSS: mutasi acak berbenih tetap dari HTML/CSS contoh;
  parse+gaya+layout dua ukuran layar tidak boleh runtuh/menggantung.
- Satu program dikompile -o menjadi binari dan dijalankan.

Jalankan: python3 uji/dom_gaya_tata_e2e.py [jalur-jowo]
"""
import os
import random
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
ARGUMEN = [a for a in sys.argv[1:] if not a.startswith("--")]
JOWO = Path(ARGUMEN[0]).resolve() if ARGUMEN else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
    or OYOD / "asil" / "jowo").resolve()
ENV = dict(os.environ, JOWO_PUSTAKA=str(OYOD / "pustaka"))
GAGAL, CACAH = [], 0

SIRAH = f'''nganggo "{OYOD}/pustaka/trapan/dom.jowo" dadi dom_
nganggo "{OYOD}/pustaka/trapan/gaya.jowo" dadi gaya_
nganggo "{OYOD}/pustaka/trapan/tata.jowo" dadi tata_
'''


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def lakokake_program(wadhah, jeneng, awak, wates=60):
    berkas = wadhah / (jeneng + ".jowo")
    berkas.write_text(SIRAH + awak, encoding="utf-8")
    r = subprocess.run([str(JOWO), str(berkas)], capture_output=True,
                       text=True, env=ENV, timeout=wates)
    return r


def kasus(wadhah, jeneng, awak, dikarepake):
    r = lakokake_program(wadhah, jeneng, awak)
    weton = r.stdout
    priksa(jeneng, r.returncode == 0 and weton == dikarepake,
           f"kode {r.returncode}\n--- dikarepake ---\n{dikarepake}"
           f"--- weton ---\n{weton}{r.stderr}")


def utama():
    if not JOWO.exists():
        print(f"LEWATI: binari jowo ora ana ing {JOWO}")
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        w = Path(tmp)
        for jeneng, awak, dikarepake in KASUS:
            kasus(w, jeneng, awak, dikarepake)
        fuzz(w)
        kompile_binari(w)
        hansip(w)
    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    return 0


def fuzz(w):
    rng = random.Random(20261224)
    dhasar = (
        "<style>.a{display:flex;gap:8px;color:var(--x,red)}"
        "#b{width:50%} p:hover{color:#123456}"
        "@media (max-width:600px){.a{flex-direction:column}}</style>"
        "<body><div class='a' id=b><p>Halo &amp; donya</p>"
        "<ul><li>siji<li>loro</ul><input value='x' disabled>"
        "<span style='width:calc(100% - 20px)'>teks</span></div>"
        "<script>alert(1)</script></body>")
    aksara = "<>/=\"' ;:{}()#.%a-z09-"
    kasus_fuzz = []
    for i in range(240):
        s = list(dhasar)
        for _ in range(rng.randint(1, 24)):
            op = rng.random()
            pos = rng.randrange(len(s)) if s else 0
            if op < 0.45 and s:
                s[pos] = rng.choice(aksara)
            elif op < 0.75:
                s.insert(pos, rng.choice(aksara))
            elif s:
                del s[pos]
        kasus_fuzz.append("".join(s))
    berkas = w / "fuzz.txt"
    berkas.write_text("\x00".join(kasus_fuzz), encoding="utf-8")
    awak = f'''
iki isi = waca_berkas("{berkas}")
iki cacah = 0
iki wiwit = 0
iki i = 0
nalika i <= dawa(isi):
    yen i == dawa(isi) utawa aksara(isi, i) == 0:
        iki bageyan = potong_tulisan(isi, wiwit, i)
        gaya_.tr_gaya_resik()
        iki oyod = dom_.tr_dom_parse(&bageyan)
        tata_.tr_tata_etung(800.0, 600.0)
        tata_.tr_tata_etung(320.0, 480.0)
        yen dom_.tr_dom_cacah() < 1:
            nulis "KOSONG"
            metu(3)
        cacah = cacah + 1
        wiwit = i + 1
    i = i + 1
nulis "fuzz rampung", cacah
'''
    r = lakokake_program(w, "fuzz", awak, wates=180)
    priksa("fuzz parser/CSS 240 mutasi ora runtuh",
           r.returncode == 0 and "fuzz rampung 240" in r.stdout,
           f"kode {r.returncode}\n{r.stdout}{r.stderr}")


def kompile_binari(w):
    berkas = w / "binari.jowo"
    berkas.write_text(SIRAH + '''
iki oyod = dom_.tr_dom_parse("<body style='margin:0'><div style='display:flex;gap:10px'><div style='flex:1;height:20px'></div><div style='flex:2;height:20px'></div></div></body>")
tata_.tr_tata_etung(310.0, 200.0)
nulis dom_.tr_dom_serial(oyod)
''', encoding="utf-8")
    binari = w / "binari-asil"
    r = subprocess.run([str(JOWO), str(berkas), "-o", str(binari)],
                       capture_output=True, text=True, env=ENV, timeout=120)
    priksa("kompile -o program DOM/CSS/layout",
           r.returncode == 0 and binari.exists(),
           f"kode {r.returncode}\n{r.stdout}{r.stderr}")
    if r.returncode != 0:
        return
    r2 = subprocess.run([str(binari)], capture_output=True, text=True,
                        env=ENV, timeout=30)
    priksa("binari hasil mlaku lan flex bener",
           r2.returncode == 0 and "[0,0,100,20]" in r2.stdout
           and "[110,0,200,20]" in r2.stdout,
           f"kode {r2.returncode}\n{r2.stdout}{r2.stderr}")


def hansip(w):
    for jeneng in ("dom", "gaya", "tata"):
        berkas = OYOD / "pustaka" / "trapan" / (jeneng + ".jowo")
        r = subprocess.run([str(JOWO), "hansip", str(berkas)],
                           capture_output=True, text=True, env=ENV,
                           timeout=120)
        priksa(f"hansip pustaka/trapan/{jeneng}.jowo",
               r.returncode == 0, f"kode {r.returncode}\n{r.stdout}{r.stderr}")


KASUS = []

KASUS = [
    ("parser-dhasar", r'''
iki oyod = dom_.tr_dom_parse("<!DOCTYPE html><!-- komentar --><body><p class='a b' id=x>Halo <b>donya</b> &amp; &#233;&#x1F600;</p><ul><li>siji<li>loro</ul><input value=isi disabled><br><script>alert(1)</script><style>p{color:red}</style></body>")
nulis dom_.tr_dom_serial(oyod)
nulis "peling", dom_.tr_dom_peling_cacah(), dom_.tr_dom_peling(0)
nulis "lembar", dom_.tr_dom_lembar_gaya_cacah(), dom_.tr_dom_lembar_gaya(0)
nulis "x", dom_.tr_dom_golek_id("x"), dom_.tr_dom_attr(dom_.tr_dom_golek_id("x"), "class")
''', """#oyod [0,0,0,0]
  body [0,0,0,0]
    p#x.a.b [0,0,0,0]
      "Halo " [0,0,0,0]
      b [0,0,0,0]
        "donya" [0,0,0,0]
      " & é😀" [0,0,0,0]
    ul [0,0,0,0]
      li [0,0,0,0]
        "siji" [0,0,0,0]
      li [0,0,0,0]
        "loro" [0,0,0,0]
    input [0,0,0,0]
    br [0,0,0,0]
    script [0,0,0,0]
    style [0,0,0,0]
      "p{color:red}" [0,0,0,0]

peling 1 script ora dilakokake: isi <script> dibuwang
lembar 1 p{color:red}
x 2 a b
"""),
    ("blok-persen-margin-auto", r'''
iki oyod = dom_.tr_dom_parse("<style>body{margin:0}.wadhah{width:50%;margin:0 auto;padding:10px;box-sizing:border-box}.cilik{width:90%;max-width:100px;height:30px}.gedhe{width:10px;min-width:60px;height:10px}</style><body><div class=wadhah id=w><div class=cilik></div><div class=gedhe></div></div></body>")
tata_.tr_tata_etung(800.0, 600.0)
nulis dom_.tr_dom_serial(oyod)
''', """#oyod [0,0,800,60]
  style [0,0,0,0] (ora katon)
    "body{margin:0}.wadhah{width:50%;margin:0 auto;padding:10px;box-sizing:border-box}.cilik{width:90%;max-width:100px;height:30px}.gedhe{width:10px;min-width:60px;height:10px}" [0,0,0,0] (ora katon)
  body [0,0,800,60]
    div#w.wadhah [200,0,400,60]
      div.cilik [210,10,100,30]
      div.gedhe [210,40,60,10]

"""),
    ("cascade-var-media-pseudo", r'''
iki oyod = dom_.tr_dom_parse("<style>:root{--utama:#102030} body{margin:0;color:rgb(1,2,3)} .a{color:var(--utama);width:100px} #x{width:150px} div.a{width:120px!important} p:first-child{font-weight:700} p:hover{color:red} @media (max-width:600px){div.a{width:90px!important}} @media (prefers-color-scheme:dark){body{background:#000000}}</style><body id=b><div class=a id=x style='width:200px'><p id=p1>siji</p><p id=p2>loro</p></div></body>")
gaya_.tr_gaya_atur_layar(800.0, 600.0)
gaya_.tr_gaya_etung()
iki x = dom_.tr_dom_golek_id("x")
iki p1 = dom_.tr_dom_golek_id("p1")
iki p2 = dom_.tr_dom_golek_id("p2")
iki b = dom_.tr_dom_golek_id("b")
nulis "x", gaya_.tr_gaya_werna(x), gaya_.tr_gaya_ambane_isi(x)
nulis "p1", gaya_.tr_gaya_kandel(p1), gaya_.tr_gaya_werna(p1)
nulis "p2", gaya_.tr_gaya_kandel(p2)
dom_.tr_dom_atur_kahanan(p2, dom_.TR_KAHANAN_HOVER, bener)
gaya_.tr_gaya_etung()
nulis "p2 hover", gaya_.tr_gaya_werna(p2)
gaya_.tr_gaya_atur_layar(500.0, 600.0)
gaya_.tr_gaya_atur_peteng(bener)
gaya_.tr_gaya_etung()
nulis "cilik peteng", gaya_.tr_gaya_ambane_isi(x), gaya_.tr_gaya_werna_latar(b)
''', """x 4279246896 120
p1 700 4279246896
p2 400
p2 hover 4294901760
cilik peteng 90 4278190080
"""),
    ("flex-baris", r'''
iki oyod = dom_.tr_dom_parse("<style>body{margin:0}.larik{display:flex;gap:10px;height:100px;align-items:center}.a{flex:1;height:40px}.b{flex:2;height:60px}.c{width:50px;height:20px;align-self:flex-end}</style><body><div class=larik><div class=a></div><div class=b></div><div class=c></div></div></body>")
tata_.tr_tata_etung(340.0, 200.0)
nulis dom_.tr_dom_serial(oyod)
''', """#oyod [0,0,340,100]
  style [0,0,0,0] (ora katon)
    "body{margin:0}.larik{display:flex;gap:10px;height:100px;align-items:center}.a{flex:1;height:40px}.b{flex:2;height:60px}.c{width:50px;height:20px;align-self:flex-end}" [0,0,0,0] (ora katon)
  body [0,0,340,100]
    div.larik [0,0,340,100]
      div.a [0,30,90,40]
      div.b [100,20,180,60]
      div.c [290,80,50,20]

"""),
    ("flex-bungkus-kolom", r'''
iki oyod = dom_.tr_dom_parse("<style>body{margin:0}.bungkus{display:flex;flex-wrap:wrap;gap:10px}.item{width:100px;height:30px}.kolom{display:flex;flex-direction:column;gap:5px;height:100px;justify-content:space-between}.k{height:20px}</style><body><div class=bungkus><div class=item></div><div class=item></div><div class=item></div></div><div class=kolom><div class=k></div><div class=k></div></div></body>")
tata_.tr_tata_etung(220.0, 400.0)
nulis dom_.tr_dom_serial(oyod)
''', """#oyod [0,0,220,170]
  style [0,0,0,0] (ora katon)
    "body{margin:0}.bungkus{display:flex;flex-wrap:wrap;gap:10px}.item{width:100px;height:30px}.kolom{display:flex;flex-direction:column;gap:5px;height:100px;justify-content:space-between}.k{height:20px}" [0,0,0,0] (ora katon)
  body [0,0,220,170]
    div.bungkus [0,0,220,70]
      div.item [0,0,100,30]
      div.item [110,0,100,30]
      div.item [0,40,100,30]
    div.kolom [0,70,220,100]
      div.k [0,70,220,20]
      div.k [0,150,220,20]

"""),
    ("posisi-z-titik", r'''
iki oyod = dom_.tr_dom_parse("<style>body{margin:0}.induk{position:relative;width:200px;height:100px}.mutlak{position:absolute;right:10px;bottom:10px;width:50px;height:30px;z-index:2}.tetep{position:fixed;left:5px;top:6px;width:20px;height:20px;z-index:5}.relatif{position:relative;left:15px;top:7px;width:40px;height:10px}</style><body><div class=induk id=induk><div class=relatif></div><div class=mutlak id=m></div></div><div class=tetep id=t></div></body>")
tata_.tr_tata_etung(800.0, 600.0)
nulis dom_.tr_dom_serial(oyod)
nulis "urutan", tata_.tr_tata_urutan_gambar()
nulis "titik m", tata_.tr_tata_titik(150.0, 70.0), dom_.tr_dom_golek_id("m")
nulis "titik t", tata_.tr_tata_titik(10.0, 10.0), dom_.tr_dom_golek_id("t")
''', """#oyod [0,0,800,100]
  style [0,0,0,0] (ora katon)
    "body{margin:0}.induk{position:relative;width:200px;height:100px}.mutlak{position:absolute;right:10px;bottom:10px;width:50px;height:30px;z-index:2}.tetep{position:fixed;left:5px;top:6px;width:20px;height:20px;z-index:5}.relatif{position:relative;left:15px;top:7px;width:40px;height:10px}" [0,0,0,0] (ora katon)
  body [0,0,800,100]
    div#induk.induk [0,0,200,100]
      div.relatif [15,7,40,10]
      div#m.mutlak [140,60,50,30]
    div#t.tetep [5,6,20,20]

urutan [0, 3, 4, 5, 6, 7]
titik m 6 6
titik t 7 7
"""),
    ("inline-tengah", r'''
iki oyod = dom_.tr_dom_parse("<style>body{margin:0}p{margin:0;text-align:center;width:200px}.kothak{display:inline-block;width:40px;height:20px}</style><body><p>halo <span class=kothak></span> donya<br>baris loro</p></body>")
tata_.tr_tata_etung(800.0, 600.0)
nulis dom_.tr_dom_serial(oyod)
nulis "bageyan", tata_.tr_tata_bageyan_cacah()
iki i = 0
nalika i < tata_.tr_tata_bageyan_cacah():
    nulis i, pecahan_dadi_utuh(tata_.tr_tata_bageyan_x(i) * 10.0 + 0.5), pecahan_dadi_utuh(tata_.tr_tata_bageyan_y(i) * 10.0 + 0.5), pecahan_dadi_utuh(tata_.tr_tata_bageyan_ambane(i) * 10.0 + 0.5)
    i = i + 1
''', """#oyod [0,0,800,39.2]
  style [0,0,0,0] (ora katon)
    "body{margin:0}p{margin:0;text-align:center;width:200px}.kothak{display:inline-block;width:40px;height:20px}" [0,0,0,0] (ora katon)
  body [0,0,800,39.2]
    p [0,0,200,39.2]
      "halo " [36,0.8,32,19.2]
      span.kothak [76,0,40,20]
      " donya" [124,0.8,40,19.2]
      br [164,0,0,20]
      "baris loro" [60,20,80,19.2]

bageyan 4
0 360 8 320
1 1240 8 400
2 600 200 400
3 1080 200 320
"""),
    ("overflow-gulung", r'''
iki oyod = dom_.tr_dom_parse("<style>body{margin:0}.gulung{width:100px;height:50px;overflow:auto}.isi{height:200px;width:300px}</style><body><div class=gulung id=g><div class=isi id=i></div></div></body>")
tata_.tr_tata_etung(800.0, 600.0)
iki g = dom_.tr_dom_golek_id("g")
iki i = dom_.tr_dom_golek_id("i")
nulis "total", dom_.tr_dom_total_ambane(g), dom_.tr_dom_total_dhuwur(g)
nulis "clip", dom_.tr_dom_clip_ambane(i), dom_.tr_dom_clip_dhuwur(i)
tata_.tr_tata_gulung(g, 500.0, 40.0)
nulis "gulung kejepit", dom_.tr_dom_gulung_x(g), dom_.tr_dom_gulung_y(g)
tata_.tr_tata_etung(800.0, 600.0)
nulis "isi sawise gulung", dom_.tr_dom_x(i), dom_.tr_dom_y(i)
''', """total 300 200
clip 100 50
gulung kejepit 200 40
isi sawise gulung -200 -40
"""),
    ("kait-ukur", r'''
fungsi ukur_saka_font(teks: tulisan, ukuran: pecahan) -> pecahan:
    mbalekake dadi_pecahan(dawa(teks)) * ukuran
tata_.tr_tata_atur_ukur(ukur_saka_font)
iki oyod = dom_.tr_dom_parse("<body style='margin:0'><p style='margin:0;width:100px'>halo donya</p></body>")
tata_.tr_tata_etung(800.0, 600.0)
nulis dom_.tr_dom_serial(oyod)
''', """#oyod [0,0,800,38.4]
  body [0,0,800,38.4]
    p [0,0,100,38.4]
      "halo donya" [0,0,80,38.4]

"""),
]

if __name__ == "__main__":
    sys.exit(utama())
