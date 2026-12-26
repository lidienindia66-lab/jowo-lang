#!/usr/bin/env python3
"""Uji WebKitGTK jowo di Xvfb: rendering asli, bukan tiruan.

Pakai: python3 uji/webkit_e2e.py [jalur-jowo] [--screenshot JALUR.png]
Butuh runtime libwebkit2gtk-4.1-0, Xvfb, dan ffmpeg untuk screenshot.
Server uji hanya loopback; HTTPS internet tidak diuji di sini.
"""
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARGS = [a for a in sys.argv[1:]]
SCREENSHOT = None
if "--screenshot" in ARGS:
    i = ARGS.index("--screenshot")
    SCREENSHOT = Path(ARGS[i + 1]).resolve()
    del ARGS[i:i + 2]
JOWO = Path(ARGS[0] if ARGS else os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or ROOT / "asil/jowo").resolve()
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))

HIT = []


def kaca(judhul, warna, isi):
    return f"""<!doctype html><html lang="id"><head><meta charset="utf-8">
<link rel="icon" href="data:,"><title>{judhul}</title><style>
body{{font-family:system-ui,sans-serif;background:#171a21;color:#eef2ff;margin:0}}
main{{max-width:720px;margin:56px auto;padding:40px;background:{warna};
border:1px solid #39415a;border-radius:20px}}
h1{{font-size:42px;margin:0 0 12px}} #x{{color:#ffd166;font-size:26px;font-weight:bold}}
#y{{color:#8ef0b3;font-size:20px}} p{{line-height:1.7;color:#c6cee2}}
</style></head><body><main><h1>{judhul}</h1>
<p>Kaca iki dirender WebKitWebView asli ing njero jendela program Jowo.</p>
<p id="x">durung</p><p id="y"></p></main><script>
document.getElementById('x').textContent = 'JS-JALAN-' + (6 * 7) + ' {isi}';
</script></body></html>""".encode()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        HIT.append(self.path)
        if self.path.startswith("/loro"):
            isi, kode = kaca("Kaca Loro", "#2a2135", "LORO"), 200
        elif self.path.startswith("/siji"):
            isi, kode = kaca("Kaca Siji", "#222836", "SIJI"), 200
        else:
            isi, kode = kaca("Ora Ketemu", "#352121", "404"), 404
        self.send_response(kode)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(isi)))
        self.end_headers()
        self.wfile.write(isi)

    def log_message(self, *a):
        pass


def cek(nama, syarat, detail=""):
    if not syarat:
        raise AssertionError(f"{nama}: {detail}")
    print("OK", nama)


def kompile(sumber, keluar, *tambah):
    r = subprocess.run([str(JOWO), *tambah, str(sumber), "-o", str(keluar)],
                       cwd=ROOT, env=ENV, text=True, capture_output=True)
    if r.returncode != 0:
        raise AssertionError(f"kompile {sumber} gagal:\n{r.stdout}{r.stderr}")
    return keluar


def port_tutup():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    if not shutil.which("xvfb-run"):
        print("LEWATI WebKit: Xvfb ora ana")
        return
    if not any((Path(d) / "libwebkit2gtk-4.1.so.0").exists() for d in
               ("/usr/lib", "/usr/lib64", "/lib", "/lib64",
                "/usr/lib/x86_64-linux-gnu", "/lib/x86_64-linux-gnu",
                "/usr/lib/aarch64-linux-gnu", "/lib/aarch64-linux-gnu")):
        print("LEWATI WebKit: libwebkit2gtk-4.1.so.0 ora ana ing mesin iki "
              "(sudo apt install libwebkit2gtk-4.1-0); kode Jowo isih bisa "
              "dipriksa nganggo jowo --rust")
        return
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    dasar = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            berkas = td / "kaca.html"
            berkas.write_bytes(kaca("Kaca Berkas", "#21352a", "BERKAS"))
            binari = kompile(ROOT / "uji/webkit_uji.jowo", td / "webkit_uji")
            env = {**ENV, "WEBKIT_UJI_URL": dasar,
                   "WEBKIT_UJI_TAHAP": str(td / "tahap.txt"),
                   "WEBKIT_UJI_BERKAS": berkas.as_uri(),
                   "WEBKIT_UJI_GAGAL": f"http://127.0.0.1:{port_tutup()}/"}
            r = subprocess.run(
                ["xvfb-run", "-a", "-s", "-screen 0 1024x768x24", str(binari)],
                cwd=ROOT, env=env, text=True, capture_output=True, timeout=90)
            out = r.stdout
            print(out)
            cek("proses keluar sendiri", r.returncode == 0 and "TIMEOUT" not in out,
                r.stdout + r.stderr)
            for nama, potong in [
                ("nomer undhakan WebKit", "NOMER-UNDHAKAN: 2."),
                ("gaya ala ditolak", "GAYA-ALA: false"),
                ("JS kaca + JS saka Jowo", "JS: JS-JALAN-42 SIJI|SAKA-JOWO|Kaca Siji"),
                ("alamat", f"ALAMAT: {dasar}/siji"),
                ("judhul", "JUDHUL: Kaca Siji"),
                ("nomer HTTP 200", "NOMER-HTTP: 200"),
                ("jendela mapped", "KATON: true"),
                ("mandheg", "MANDHEG: true"),
                ("loro bisa bali", f"LORO: {dasar}/loro true"),
                ("bali", f"BALI: {dasar}/siji true"),
                ("maju", f"MAJU: {dasar}/loro"),
                ("momot maneh", f"MOMOT-MANEH: {dasar}/loro 200"),
                ("momot_html + JS", "HTML: HTML-JS-42|Kaca HTML"),
                ("file://", f"BERKAS: {berkas.as_uri()}"),
                ("load gagal", "GAGAL: "),
                ("skema javascript ditolak", "ALA: false alamat ora sah"),
                ("rampung kabeh", "RAMPUNG-KABEH"),
                ("silihan tulisan", f"PINJAM: {dasar}/siji"),
            ]:
                cek(nama, potong in out, out)
            cek("reload fetch maneh", HIT.count("/loro") >= 2, HIT)

            # Contoh browser + screenshot asli toolbar lan kaca.
            browser = kompile(ROOT / "uji/fixtures/contoh-lama/browser_jowo/utama.jowo", td / "browser_jowo")
            ldd = subprocess.run(["ldd", str(browser)], text=True, capture_output=True).stdout
            cek("ldd WebKitGTK", "libwebkit2gtk-4.1.so.0" in ldd
                and "libjavascriptcoregtk-4.1.so.0" in ldd, ldd)
            if shutil.which("ffmpeg"):
                tujuan = SCREENSHOT or td / "browser.png"
                tujuan.parent.mkdir(parents=True, exist_ok=True)
                layar = ":97"
                xvfb = subprocess.Popen(["Xvfb", layar, "-screen", "0", "1024x768x24",
                                         "-nocursor"], stdout=subprocess.DEVNULL,
                                        stderr=subprocess.DEVNULL)
                try:
                    time.sleep(1)
                    app = subprocess.Popen(
                        [str(browser)], cwd=ROOT,
                        env={**ENV, "DISPLAY": layar, "BROWSER_JOWO_URL": dasar + "/siji"},
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                    try:
                        time.sleep(5)
                        cek("browser isih jalan", app.poll() is None)
                        subprocess.run(
                            ["ffmpeg", "-y", "-loglevel", "error", "-f", "x11grab",
                             "-draw_mouse", "0", "-video_size", "1024x768", "-i", layar,
                             "-frames:v", "1", "-vf", "crop=1000:700:0:0", str(tujuan)],
                            check=True, env={**ENV, "DISPLAY": layar})
                    finally:
                        app.terminate()
                        app.wait(timeout=10)
                finally:
                    xvfb.terminate()
                    xvfb.wait(timeout=10)
                cek("screenshot ana isine", tujuan.is_file() and tujuan.stat().st_size > 10000,
                    tujuan.stat().st_size if tujuan.exists() else "ora ana")
                print("SCREENSHOT:", tujuan, tujuan.stat().st_size)

            # Campuran pandeleng+webkit: simbol FFI ganda, init loro, siji main loop.
            campuran = td / "campuran.jowo"
            campuran.write_text('''nganggo pandeleng
nganggo webkit

fungsi rampung():
    nulis "CAMPURAN:", pandeleng.katon("g"), webkit.katon("w")
    pandeleng.tutup()

pandeleng.jendela("g", "Pandeleng", 300, 200)
pandeleng.tandha("g", "l", "Pandeleng Jowo")
webkit.jendela("w", "WebKit", 640, 420)
webkit.momot_html("w", "<title>Campuran</title><h1>WebKit</h1>")
pandeleng.sawise(1500, rampung)
nulis "MLAKU:", pandeleng.mlaku()
''')
            b = kompile(campuran, td / "campuran")
            r = subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 1024x768x24", str(b)],
                               cwd=ROOT, env=ENV, text=True, capture_output=True, timeout=60)
            cek("pandeleng+webkit siji loop", r.returncode == 0 and "CAMPURAN: true true" in r.stdout,
                r.stdout + r.stderr)

            # Borrow checker: pakai sawisé dipindah tetep ditolak.
            ala = td / "ala.jowo"
            ala.write_text('''nganggo webkit

fungsi jupuk(s: tulisan) -> tulisan:
    mbalekake s

iki alamat = "http://127.0.0.1/"
nulis jupuk(alamat)
webkit.bukak("utama", alamat)
''')
            r = subprocess.run([str(JOWO), str(ala), "-o", str(td / "ala")],
                               cwd=ROOT, env=ENV, text=True, capture_output=True)
            cek("borrow webkit ditolak", r.returncode != 0 and "dipindah" in (r.stdout + r.stderr),
                r.stdout + r.stderr)

            # Target ARM64/Termux ditolak jelas.
            r = subprocess.run(
                [str(JOWO), "--target", "aarch64-unknown-linux-musl",
                 str(ROOT / "uji/fixtures/contoh-lama/browser_jowo/utama.jowo"), "-o", str(td / "x")],
                cwd=ROOT, env=ENV, text=True, capture_output=True)
            cek("target ARM64 ditolak", r.returncode != 0
                and "ora didhukung" in (r.stdout + r.stderr)
                and "WebKitGTK" in (r.stdout + r.stderr), r.stdout + r.stderr)
    finally:
        server.shutdown()
    print("KABEH LULUS")


if __name__ == "__main__":
    main()
