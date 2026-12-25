#!/usr/bin/env python3
"""Uji pilihan Tampilan ing Setelan Browser Jowo ing Xvfb.

Pakai: python3 uji/webkit_tampilan_e2e.py [jalur-jowo]
       [--screenshot JALUR.png] [--screenshot-cilik JALUR.png]

Tombol tema dipencet sungguhan liwat XTest (klik X11), dudu API:
tombol ketemu saka warna temane dhewe ing screenshot. Mriksa piksel
toolbar, tampilan= ing berkas pangaturan, urip maneh, berkas dhewe
sing ora ditimpa, CSS ala/ilang, prioritas JOWO_BERKAS_GAYA, lan
jendela cilik.
"""
import ctypes, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ARGS = list(sys.argv[1:]); SCREENSHOT = CILIK = None
for jeneng in ("--screenshot", "--screenshot-cilik"):
    if jeneng in ARGS:
        i = ARGS.index(jeneng)
        if jeneng == "--screenshot": SCREENSHOT = Path(ARGS[i+1]).resolve()
        else: CILIK = Path(ARGS[i+1]).resolve()
        del ARGS[i:i+2]
JOWO = Path(ARGS[0] if ARGS else os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or ROOT / "asil/jowo").resolve()
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))

# Warna toolbar saben tema lan warna tombol pilihane (padha, kajaba dhewe)
TOOLBAR = {"peteng": (25,30,39), "padhang": (247,248,250), "alas": (18,53,40),
           "wengi": (22,32,74), "kembang": (53,26,61), "kopi": (56,39,22),
           "dhewe": (91,31,77)}
TOMBOL = dict(TOOLBAR, dhewe=(74,58,18))

def cek(nama, kahanan, rincian=""):
    if not kahanan: raise AssertionError(f"{nama}: {rincian}")
    print("OK", nama)

def cedhak(piksel, warna, wates=8):
    return all(abs(int(a)-b) <= wates for a, b in zip(piksel[:3], warna))

_X11 = ctypes.CDLL("libX11.so.6"); _XTST = ctypes.CDLL("libXtst.so.6")
_X11.XOpenDisplay.restype = ctypes.c_void_p
def klik(layar, x, y):
    d = _X11.XOpenDisplay(layar.encode())
    assert d, layar
    try:
        _XTST.XTestFakeMotionEvent(ctypes.c_void_p(d), -1, int(x), int(y), 0)
        _X11.XFlush(ctypes.c_void_p(d)); time.sleep(.15)
        _XTST.XTestFakeButtonEvent(ctypes.c_void_p(d), 1, 1, 0)
        _X11.XFlush(ctypes.c_void_p(d)); time.sleep(.08)
        _XTST.XTestFakeButtonEvent(ctypes.c_void_p(d), 1, 0, 0)
        _X11.XFlush(ctypes.c_void_p(d))
    finally:
        _X11.XCloseDisplay(ctypes.c_void_p(d))
    time.sleep(.6)

class Browser:
    nomer = 140
    def __init__(self, app, omah, td, *, cilik=False, env_tambahan=None):
        Browser.nomer += 1; self.layar = f":{Browser.nomer}"
        self.omah = omah; self.td = td; self.ukuran = (520,420) if cilik else (900,680)
        (omah/".config/browser-jowo").mkdir(parents=True, exist_ok=True)
        self.xvfb = subprocess.Popen(["Xvfb", self.layar, "-screen", "0", "1024x800x24", "-nocursor"],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(.7)
        env = dict(ENV, DISPLAY=self.layar, HOME=str(omah),
                   XDG_CONFIG_HOME=str(omah/".config"), JOWO_WEBKIT_RENDER="cpu",
                   CILIK="1" if cilik else "")
        env.pop("JOWO_BERKAS_GAYA", None); env.pop("WOJO_BERKAS_GAYA", None); env.pop("JOWO_BERKAS_PANGATURAN", None); env.pop("WOJO_BERKAS_PANGATURAN", None)
        env.update(env_tambahan or {})
        self.env = env
        self.p = subprocess.Popen([str(app)], cwd=ROOT, env=env, text=True,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        time.sleep(2.4)
        cek("browser urip", self.p.poll() is None, self.p.poll())
    def gambar(self, jalur=None):
        jalur = jalur or self.td/f"layar{Browser.nomer}-{time.time_ns()}.png"
        jalur.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg","-y","-loglevel","error","-f","x11grab","-draw_mouse","0",
                        "-video_size","1024x800","-i",self.layar,"-frames:v","1",
                        "-vf",f"crop={self.ukuran[0]}:{self.ukuran[1]}:0:0",str(jalur)],
                       check=True, env=self.env)
        return Image.open(jalur).convert("RGB")
    def toolbar(self):
        return self.gambar().getpixel((self.ukuran[0]//2, 4))
    def pencet(self, tema):
        g = self.gambar(); warna = TOMBOL[tema]
        titik = [(x,y) for y in range(80, min(360, g.height)) for x in range(g.width)
                 if g.getpixel((x,y)) == warna]  # persis: anti-alias teks ora kena
        cek(f"tombol {tema} katon ing Setelan", len(titik) > 200, len(titik))
        xs = [x for x,_ in titik]; ys = [y for _,y in titik]
        klik(self.layar, (min(xs)+max(xs))//2, (min(ys)+max(ys))//2)
    def pangaturan(self):
        b = self.omah/".config/browser-jowo/pangaturan"
        if not b.exists(): return {}
        return dict(l.split("=",1) for l in b.read_text().splitlines() if "=" in l)
    def tutup(self):
        self.p.terminate()
        try: out, err = self.p.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            self.p.kill(); out, err = self.p.communicate(timeout=10)
        self.xvfb.terminate(); self.xvfb.wait(timeout=10)
        return out, err

def main():
    if not shutil.which("Xvfb") or not shutil.which("ffmpeg"):
        print("LEWATI: Xvfb/ffmpeg ora ana"); return
    with tempfile.TemporaryDirectory() as td:
        td = Path(td); sumber = td/"uji.jowo"
        sumber.write_text('''nganggo webkit

webkit.gaya("peteng")
yen sakubeng("CILIK") == "1":
    webkit.jendela("utama", "Browser Jowo", 520, 420)
liyane:
    webkit.jendela("utama", "Browser Jowo", 900, 680)
webkit.momot_html("utama", "<title>Browser Jowo</title><style>body{font-family:system-ui;background:#dfe5ea;color:#17202a;padding:48px}h1{font-size:32px}</style><h1>Browser Jowo</h1><p>Pilih tampilan ing Setelan ndhuwur.</p>")
webkit.bukak_setelan("utama")
nulis "MLAKU:", webkit.mlaku()
''')
        app = td/"uji"
        r = subprocess.run([str(JOWO), str(sumber), "-o", str(app)], cwd=ROOT,
                           env=ENV, text=True, capture_output=True)
        cek("kompile", r.returncode == 0, r.stdout+r.stderr)

        # Klik tema siji-siji ing panel; kabeh langsung lan kasimpen.
        omah = td/"utama"; b = Browser(app, omah, td)
        cek("wiwit peteng", cedhak(b.toolbar(), TOOLBAR["peteng"]), b.toolbar())
        for tema in ("alas", "wengi", "kembang", "kopi", "padhang", "wengi"):
            b.pencet(tema)
            cek(f"klik {tema} langsung", cedhak(b.toolbar(), TOOLBAR[tema]), (tema, b.toolbar()))
            cek(f"klik {tema} kasimpen", b.pangaturan().get("tampilan") == tema, b.pangaturan())
        if SCREENSHOT: b.gambar(SCREENSHOT)
        b.tutup()

        # Urip maneh: pilihan UI ngalahake gaya("peteng") program.
        b = Browser(app, omah, td)
        cek("wengi tetep sawise dibukak maneh", cedhak(b.toolbar(), TOOLBAR["wengi"]), b.toolbar())
        gaya = omah/".config/browser-jowo/gaya.css"
        isi = "box.jowo-webkit-toolbar { background: #5b1f4d; }\n"
        gaya.write_text(isi)
        b.pencet("dhewe")
        cek("berkas dhewe dipasang", cedhak(b.toolbar(), TOOLBAR["dhewe"]) and b.pangaturan().get("tampilan") == "dhewe", b.toolbar())
        b.pencet("kopi")
        cek("kopi maneh, gaya.css ora ditimpa", cedhak(b.toolbar(), TOOLBAR["kopi"]) and gaya.read_text() == isi, b.toolbar())
        b.tutup()

        b = Browser(app, omah, td)
        cek("kopi tetep, gaya.css ora nimpa pilihan", cedhak(b.toolbar(), TOOLBAR["kopi"]), b.toolbar())
        gaya.write_text("box.jowo-webkit-toolbar { warna-aneh: 1; }\n")
        b.pencet("dhewe")
        cek("CSS ala bali kopi lan ora kasimpen",
            cedhak(b.toolbar(), TOOLBAR["kopi"]) and b.pangaturan().get("tampilan") == "kopi", b.toolbar())
        out, err = b.tutup()
        cek("galat CSS ala jelas", "warna-aneh" in err, err)

        # Berkas dhewe durung ana.
        b = Browser(app, td/"ilang", td)
        b.pencet("dhewe")
        cek("berkas ilang tetep peteng", cedhak(b.toolbar(), TOOLBAR["peteng"])
            and b.pangaturan().get("tampilan") != "dhewe", (b.toolbar(), b.pangaturan()))
        out, err = b.tutup()
        cek("galat berkas ilang jelas", "berkas durung ana" in err, err)

        # JOWO_BERKAS_GAYA eksplisit dipasang dhisik, klik UI menang
        # kanggo proses iku, bukakan sabanjure env masang maneh.
        omah = td/"env"; berkas = td/"saka-env.css"
        berkas.write_text("box.jowo-webkit-toolbar { background: #5b1f4d; }\n")
        env = {"JOWO_BERKAS_GAYA": str(berkas)}
        b = Browser(app, omah, td, env_tambahan=env)
        cek("env eksplisit dhisik", cedhak(b.toolbar(), TOOLBAR["dhewe"]), b.toolbar())
        b.pencet("alas")
        cek("klik UI ngalahake env ing proses iki", cedhak(b.toolbar(), TOOLBAR["alas"])
            and b.pangaturan().get("tampilan") == "alas", b.toolbar())
        b.tutup()
        b = Browser(app, omah, td, env_tambahan=env)
        cek("env masang maneh nalika dibukak maneh", cedhak(b.toolbar(), TOOLBAR["dhewe"]), b.toolbar())
        b.tutup()

        # Jendela cilik HP: pilihan isih katon lan bisa dipencet.
        b = Browser(app, td/"cilik", td, cilik=True)
        b.pencet("alas")
        cek("jendela cilik bisa milih tema", cedhak(b.toolbar(), TOOLBAR["alas"]), b.toolbar())
        if CILIK: b.gambar(CILIK)
        b.tutup()
        print("TAMPILAN KABEH LULUS")

if __name__ == "__main__": main()
