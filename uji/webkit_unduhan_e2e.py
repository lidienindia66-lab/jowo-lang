#!/usr/bin/env python3
"""Uji unduhan Browser Jowo di Xvfb dengan server loopback saja.

Memeriksa byte biner persis, tabrakan nama, Content-Disposition
dengan nama berbahaya, galat jaringan, dan unduhan otomatis yang
diblokir. --screenshot mengambil UI contoh dengan panel unduhan.
"""
import os, shutil, socket, subprocess, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARGS = list(sys.argv[1:])
SCREENSHOT = None
if "--screenshot" in ARGS:
    i = ARGS.index("--screenshot"); SCREENSHOT = Path(ARGS[i+1]).resolve(); del ARGS[i:i+2]
JOWO = Path(ARGS[0] if ARGS else os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or ROOT / "asil/jowo").resolve()
ENV = dict(os.environ, PATH=os.pathsep.join(
    p for p in os.environ.get("PATH", "").split(os.pathsep)
    if p and Path(p) != Path.home() / ".cargo/bin"))
BINER = bytes(range(256))*4096 + b"\x00JOWO\xff"
LAMPIRAN = b"isi lampiran aman\n"

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/berkas.bin":
            isi, tipe, extra = BINER, "application/octet-stream", {}
        elif self.path == "/lampiran":
            isi, tipe = LAMPIRAN, "text/plain"
            extra = {"Content-Disposition": 'attachment; filename="../../jahat.txt"'}
        elif self.path == "/jahat.bin":
            isi, tipe, extra = b"ora oleh mlebu", "application/octet-stream", {}
        elif self.path == "/otomatis":
            isi = b"<!doctype html><title>Otomatis</title><script>location.href='/jahat.bin'</script>"
            tipe, extra = "text/html; charset=utf-8", {}
        else:
            isi = b"<!doctype html><title>Kaca Siji</title><h1>Siji</h1><a href='/berkas.bin'>Unduh berkas</a>"
            tipe, extra = "text/html; charset=utf-8", {}
        self.send_response(200)
        self.send_header("Content-Type", tipe)
        self.send_header("Cache-Control", "no-store")
        for k,v in extra.items(): self.send_header(k,v)
        self.send_header("Content-Length", str(len(isi)))
        self.end_headers(); self.wfile.write(isi)
    def log_message(self,*a): pass

def cek(nama, syarat, detail=""):
    if not syarat: raise AssertionError(f"{nama}: {detail}")
    print("OK", nama)

def port_tutup():
    with socket.socket() as s:
        s.bind(("127.0.0.1",0)); return s.getsockname()[1]

def main():
    if not shutil.which("xvfb-run"):
        print("LEWATI: Xvfb ora ana"); return
    if not any((Path(d)/"libwebkit2gtk-4.1.so.0").exists() for d in
               ("/usr/lib","/usr/lib64","/lib","/lib64","/usr/lib/x86_64-linux-gnu",
                "/lib/x86_64-linux-gnu","/usr/lib/aarch64-linux-gnu","/lib/aarch64-linux-gnu")):
        print("LEWATI unduhan: libwebkit2gtk-4.1.so.0 ora ana ing mesin iki "
              "(sudo apt install libwebkit2gtk-4.1-0)"); return
    server = ThreadingHTTPServer(("127.0.0.1",0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    dasar = f"http://127.0.0.1:{server.server_address[1]}"
    with tempfile.TemporaryDirectory() as td:
        td = Path(td); unduhan = td/"Downloads"
        binari = td/"uji_unduhan"
        r = subprocess.run([str(JOWO), str(ROOT/"uji/webkit_unduhan_uji.jowo"), "-o", str(binari)],
                           cwd=ROOT, env=ENV, text=True, capture_output=True)
        cek("kompile uji unduhan", r.returncode==0, r.stdout+r.stderr)
        env = {**ENV, "WEBKIT_UJI_URL": dasar, "WEBKIT_UJI_TAHAP": str(td/"tahap.txt"),
               "WEBKIT_UJI_GAGAL": f"http://127.0.0.1:{port_tutup()}",
               "JOWO_FOLDER_UNDUHAN": str(unduhan)}
        r = subprocess.run(["xvfb-run","-a","-s","-screen 0 1024x768x24",str(binari)],
                           cwd=ROOT, env=env, text=True, capture_output=True, timeout=90)
        print(r.stdout)
        if r.stderr.strip(): print("STDERR:", r.stderr[-2000:])
        out = r.stdout
        cek("proses rampung tanpa timeout", r.returncode==0 and "RAMPUNG-KABEH" in out and "TIMEOUT" not in out)
        cek("biner persis byte", (unduhan/"berkas.bin").read_bytes()==BINER)
        cek("tabrakan tidak menimpa", (unduhan/"berkas (1).bin").read_bytes()==BINER)
        cek("nama berbahaya diamankan di folder unduhan",
            (unduhan/"jahat.txt").read_bytes()==LAMPIRAN and not (td/"jahat.txt").exists())
        cek("galat jaringan dilaporkan", "UNDUH-GALAT:" in out and "UNDUH-GALAT: \n" not in out)
        cek("unduhan otomatis diblokir", "diblokir" in out and not (unduhan/"jahat.bin").exists())
        cek("wadhah API", f"WADHAH: {unduhan}" in out)
        if SCREENSHOT:
            contoh = td/"browser_jowo"
            r = subprocess.run([str(JOWO), str(ROOT/"uji/fixtures/contoh-lama/browser_jowo/utama.jowo"), "-o", str(contoh)],
                               cwd=ROOT, env=ENV, text=True, capture_output=True)
            cek("kompile contoh", r.returncode==0, r.stdout+r.stderr)
            # Xvfb sendiri supaya ffmpeg bisa menangkap layar yang sama.
            tampilan = ":97"
            xvfb = subprocess.Popen(["Xvfb",tampilan,"-screen","0","1000x700x24"])
            try:
                time.sleep(1)
                proc = subprocess.Popen([str(contoh)], cwd=ROOT,
                    env={**ENV,"DISPLAY":tampilan,"JOWO_FOLDER_UNDUHAN":str(unduhan)},
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                time.sleep(6)
                SCREENSHOT.parent.mkdir(parents=True, exist_ok=True)
                r = subprocess.run(["ffmpeg","-y","-loglevel","error","-f","x11grab",
                    "-video_size","1000x700","-i",tampilan,"-frames:v","1",str(SCREENSHOT)],
                    text=True, capture_output=True)
                proc.terminate()
                cek("screenshot UI asli", r.returncode==0 and SCREENSHOT.exists() and SCREENSHOT.stat().st_size>5000, r.stderr)
            finally:
                xvfb.terminate()
    print("UNDUHAN KABEH LULUS")

if __name__ == "__main__":
    main()
