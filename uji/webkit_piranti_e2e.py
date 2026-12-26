#!/usr/bin/env python3
"""Uji panel Piranti (pemeriksa kaca aman) ing Xvfb.

Pakai: python3 uji/webkit_piranti_e2e.py [jalur-jowo] [--screenshot JALUR.png]

Server loopback dhewe: header kurang + pangalihan + kuki, header
lengkap, kaca berkas, lan HTTPS self-signed sing kudu ditolak.
Tombol Piranti dipencet sungguhan liwat XTest. Panel mung maca
wangsulan utama WebKit; cacah panjaluk server mbuktekake ora ana
panjaluk anyar nalika panel dibukak.
"""
import ctypes, os, shutil, socket, ssl, subprocess, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ARGS = list(sys.argv[1:]); SCREENSHOT = None
if "--screenshot" in ARGS:
    i = ARGS.index("--screenshot"); SCREENSHOT = Path(ARGS[i+1]).resolve(); del ARGS[i:i+2]
JOWO = Path(ARGS[0] if ARGS else os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or ROOT / "asil/jowo").resolve()
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))
HIT = []
RAHASIA_KUKI = "NILAI-KUKI-RAHASIA-12345"
RAHASIA_QUERY = "TOKEN-QUERY-RAHASIA-67890"

def cek(nama, kahanan, rincian=""):
    if not kahanan: raise AssertionError(f"{nama}: {rincian}")
    print("OK", nama)

class Handler(BaseHTTPRequestHandler):
    server_version = "UjiJowo/9.9"
    sys_version = ""
    def log_message(self, *a): pass
    def kirim(self, kode, isi, header=()):
        b = isi.encode()
        self.send_response(kode)
        for k, v in header: self.send_header(k, v)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(b))); self.end_headers()
        self.wfile.write(b)
    def do_GET(self):
        HIT.append(self.path)
        kaca = ("<!doctype html><title>Kaca uji</title>"
                "<style>body{font-family:system-ui;background:#dfe5ea;color:#17202a;padding:42px}"
                "h1{font-size:30px}</style><h1>Kaca uji Browser Jowo</h1>"
                "<p>Panel Piranti ing ndhuwur mriksa wangsulan kaca iki.</p>")
        if self.path == "/wiwit":
            self.send_response(302)
            self.send_header("Location", f"/kurang?token={RAHASIA_QUERY}")
            self.send_header("Content-Length", "0"); self.end_headers()
        elif self.path.startswith("/kurang"):
            self.kirim(200, kaca, [
                ("X-Content-Type-Options", "nosniff"),
                ("X-Powered-By", "UjiRahasia/1.2"),
                ("Set-Cookie", f"sesi={RAHASIA_KUKI}; Path=/"),
                ("Set-Cookie", "eling=uga-rahasia; Path=/; HttpOnly; Secure; SameSite=Lax"),
            ])
        elif self.path == "/lengkap":
            self.kirim(200, kaca, [
                ("Strict-Transport-Security", "max-age=31536000; includeSubDomains"),
                ("Content-Security-Policy", "default-src 'self'; style-src 'unsafe-inline'; frame-ancestors 'none'"),
                ("X-Content-Type-Options", "nosniff"),
                ("Referrer-Policy", "no-referrer"),
                ("Permissions-Policy", "camera=(), microphone=(), geolocation=()"),
                ("Cross-Origin-Opener-Policy", "same-origin"),
                ("Cross-Origin-Resource-Policy", "same-origin"),
            ])
        else:
            self.kirim(404, "<title>Ora ana</title>ora ana")

_X11 = ctypes.CDLL("libX11.so.6"); _XTST = ctypes.CDLL("libXtst.so.6")
_X11.XOpenDisplay.restype = ctypes.c_void_p
def klik(layar, x, y):
    d = _X11.XOpenDisplay(layar.encode()); assert d, layar
    try:
        _XTST.XTestFakeMotionEvent(ctypes.c_void_p(d), -1, int(x), int(y), 0)
        _X11.XFlush(ctypes.c_void_p(d)); time.sleep(.15)
        _XTST.XTestFakeButtonEvent(ctypes.c_void_p(d), 1, 1, 0)
        _X11.XFlush(ctypes.c_void_p(d)); time.sleep(.08)
        _XTST.XTestFakeButtonEvent(ctypes.c_void_p(d), 1, 0, 0)
        _X11.XFlush(ctypes.c_void_p(d))
    finally: _X11.XCloseDisplay(ctypes.c_void_p(d))
    time.sleep(.7)

class Browser:
    nomer = 210
    def __init__(self, app, omah, td, url, *, cilik=False):
        Browser.nomer += 1; self.layar = f":{Browser.nomer}"
        self.td = td; self.ukuran = (520, 420) if cilik else (900, 680)
        self.laporan = omah/"laporan.txt"; self.tahap = omah/"tahap.txt"
        omah.mkdir(parents=True, exist_ok=True)
        self.xvfb = subprocess.Popen(["Xvfb", self.layar, "-screen", "0", "1024x800x24", "-nocursor"],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(.7)
        env = dict(ENV, DISPLAY=self.layar, HOME=str(omah), XDG_CONFIG_HOME=str(omah/".config"),
                   JOWO_WEBKIT_RENDER="cpu", URL_UJI=url, LAPORAN=str(self.laporan),
                   TAHAP=str(self.tahap), CILIK="1" if cilik else "",
                   no_proxy="localhost,127.0.0.1,::1", NO_PROXY="localhost,127.0.0.1,::1")
        for k in ("JOWO_BERKAS_GAYA", "WOJO_BERKAS_GAYA", "JOWO_BERKAS_PANGATURAN", "WOJO_BERKAS_PANGATURAN"): env.pop(k, None)
        self.env = env
        self.p = subprocess.Popen([str(app)], cwd=ROOT, env=env, text=True,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        wates = time.time() + 25
        while time.time() < wates and not self.laporan.exists():
            if self.p.poll() is not None: break
            time.sleep(.2)
        cek("laporan kaca ana", self.laporan.exists(), self.p.poll())
        time.sleep(.5)
    def gambar(self, jalur=None):
        jalur = jalur or self.td/f"layar{Browser.nomer}-{time.time_ns()}.png"
        jalur.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "x11grab", "-draw_mouse", "0",
                        "-video_size", "1024x800", "-i", self.layar, "-frames:v", "1",
                        "-vf", f"crop={self.ukuran[0]}:{self.ukuran[1]}:0:0", str(jalur)],
                       check=True, env=self.env)
        return Image.open(jalur).convert("RGB")
    def pencet_piranti(self):
        # Tombol teks Piranti lan kolom alamat padha-padha #222933 ing
        # tema peteng; gugus paling tengen ing toolbar iku tombule.
        g = self.gambar(); warna = (34, 41, 51)
        xs = sorted({x for y in range(5, 60) for x in range(g.width) if g.getpixel((x, y)) == warna})
        gugus = []
        for x in xs:
            if gugus and x - gugus[-1][-1] <= 3: gugus[-1].append(x)
            else: gugus.append([x])
        gugus = [x for x in gugus if len(x) > 20]
        cek("tombol Piranti ketemu ing toolbar", len(gugus) >= 2, [(x[0], x[-1]) for x in gugus])
        tombol = gugus[-1]
        klik(self.layar, (tombol[0]+tombol[-1])//2, 28)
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
    if not Path("/usr/lib/x86_64-linux-gnu/libwebkit2gtk-4.1.so.0").exists() and \
       not list(Path("/usr/lib").glob("*/libwebkit2gtk-4.1.so.0")):
        print("LEWATI: libwebkit2gtk-4.1.so.0 ora ana"); return
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    dasar = f"http://127.0.0.1:{server.server_address[1]}"
    with tempfile.TemporaryDirectory() as td:
        td = Path(td); sumber = td/"uji.jowo"
        sumber.write_text('''nganggo webkit

fungsi owahan():
    yen waca_berkas(sakubeng("TAHAP")) == "0" lan (webkit.kahanan("utama") == "rampung" utawa webkit.kahanan("utama") == "galat"):
        nulis_berkas(sakubeng("TAHAP"), "1")
        webkit.sawise(900, tulis_laporan)

fungsi tulis_laporan():
    nulis_berkas(sakubeng("LAPORAN"), webkit.katrangan_piranti("utama"))

fungsi watchdog():
    nulis "TIMEOUT", webkit.kahanan("utama"), webkit.galat("utama")
    webkit.tutup()

nulis_berkas(sakubeng("TAHAP"), "0")
webkit.gaya("peteng")
yen sakubeng("CILIK") == "1":
    webkit.jendela("utama", "Browser Jowo", 520, 420)
liyane:
    webkit.jendela("utama", "Browser Jowo", 900, 680)
webkit.nalika_owah("utama", owahan)
webkit.bukak("utama", sakubeng("URL_UJI"))
webkit.sawise(30000, watchdog)
nulis "MLAKU:", webkit.mlaku()
''')
        app = td/"uji"
        r = subprocess.run([str(JOWO), str(sumber), "-o", str(app)], cwd=ROOT,
                           env=ENV, text=True, capture_output=True)
        cek("kompile", r.returncode == 0, r.stdout+r.stderr)

        # Pangalihan + header kurang + kuki, dibukak kanthi klik sungguhan.
        b = Browser(app, td/"kurang", td, dasar+"/wiwit")
        laporan = b.laporan.read_text()
        sadurunge = list(HIT)
        b.pencet_piranti()
        g = b.gambar()
        # Panel peteng #1e242f kudu katon ing ngisor toolbar.
        piksel = sum(1 for y in range(60, 300) for x in range(0, g.width, 4)
                     if g.getpixel((x, y)) == (30, 36, 47))
        cek("klik Piranti mbukak panel", piksel > 500, piksel)
        cek("panel ora ngirim panjaluk anyar", HIT == sadurunge, (sadurunge, HIT))
        b.tutup()
        print(laporan)
        cek("status lan alamat pungkasan", "Status: 200" in laporan and "/kurang" in laporan, laporan)
        cek("pangalihan katon", "/wiwit" in laporan and "Pangalihan" in laporan, laporan)
        cek("skor header kurang", "Header keamanan: 1/8" in laporan, laporan)
        cek("server lan x-powered-by dielingake", "UjiJowo/9.9" in laporan and "UjiRahasia/1.2" in laporan, laporan)
        cek("kuki tanpa bendera", "sesi" in laporan and "sesi — tanpa: HttpOnly" in laporan, laporan)
        cek("nilai kuki lan token query ora bocor",
            RAHASIA_KUKI not in laporan and RAHASIA_QUERY not in laporan and "uga-rahasia" not in laporan, laporan)

        b = Browser(app, td/"lengkap", td, dasar+"/lengkap")
        laporan = b.laporan.read_text()
        if SCREENSHOT:
            b.pencet_piranti(); b.gambar(SCREENSHOT)
        b.tutup()
        cek("header lengkap 8/8", "Header keamanan: 8/8" in laporan, laporan)

        berkas = td/"kaca.html"; berkas.write_text("<title>Lokal</title><h1>berkas</h1>")
        b = Browser(app, td/"berkas", td, berkas.as_uri())
        laporan = b.laporan.read_text(); b.tutup()
        cek("kaca berkas cetha", "ora ana wangsulan HTTP" in laporan, laporan)

        # HTTPS self-signed: ditolak, panel ngomong cetha, ora crash.
        kunci, sertifikat = td/"kunci.pem", td/"sertifikat.pem"
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
                        "-keyout", str(kunci), "-out", str(sertifikat), "-days", "2",
                        "-subj", "/CN=localhost",
                        "-addext", "subjectAltName=IP:127.0.0.1,DNS:localhost"],
                       check=True, capture_output=True)
        tls = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        konteks = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        konteks.load_cert_chain(sertifikat, kunci)
        tls.socket = konteks.wrap_socket(tls.socket, server_side=True)
        threading.Thread(target=tls.serve_forever, daemon=True).start()
        b = Browser(app, td/"tls", td, f"https://127.0.0.1:{tls.server_address[1]}/lengkap")
        laporan = b.laporan.read_text()
        cek("browser urip sawise TLS ditolak", b.p.poll() is None)
        b.tutup(); tls.shutdown()
        cek("self-signed ditolak ing panel", "DITOLAK" in laporan, laporan)

        # Jendela cilik HP: tombol isih bisa dipencet lan panel katon.
        b = Browser(app, td/"cilik", td, dasar+"/lengkap", cilik=True)
        b.pencet_piranti(); g = b.gambar()
        piksel = sum(1 for y in range(60, 300) for x in range(0, g.width, 4)
                     if g.getpixel((x, y)) == (30, 36, 47))
        cek("panel ing jendela cilik", piksel > 300, piksel)
        b.tutup()
        print("PIRANTI KABEH LULUS")
    server.shutdown()

if __name__ == "__main__": main()
