#!/usr/bin/env python3
"""Uji pangaturan Browser Jowo: panggolekan piyambak, proxy HTTP
loopback sungguhan, lan video HTML5 VP8+Opus lokal ing Xvfb.
Iki dudu bukti YouTube/HP."""
import os,shutil,subprocess,sys,tempfile,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
JOWO=Path(sys.argv[1] if len(sys.argv)>1 else
          os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
          or ROOT/"asil/jowo").resolve()
ENV={**os.environ,"PATH":f"{Path.home()}/.cargo/bin:"+os.environ.get("PATH","")}
HIT=[];PROXY=[];VIDEO=b""
def kaca(t): return f"<!doctype html><title>{t}</title><h1>{t}</h1>".encode()
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  HIT.append(self.path)
  if self.path=="/video.webm": isi,ct=VIDEO,"video/webm"
  elif self.path=="/video": isi,ct=b"<!doctype html><title>Video</title><video id=v src='/video.webm' autoplay muted playsinline></video>","text/html"
  else: isi,ct=kaca("Golek Piyambak"),"text/html"
  self.send_response(200);self.send_header("Content-Type",ct);self.send_header("Content-Length",str(len(isi)));self.send_header("Accept-Ranges","bytes");self.end_headers();self.wfile.write(isi)
 def log_message(self,*a):pass
class P(BaseHTTPRequestHandler):
 def do_GET(self):
  PROXY.append(self.path);isi=kaca("Liwat Proxy")
  self.send_response(200);self.send_header("Content-Type","text/html");self.send_header("Content-Length",str(len(isi)));self.send_header("Connection","close");self.end_headers();self.wfile.write(isi)
 def log_message(self,*a):pass
def cek(n,c,d=""):
 if not c: raise AssertionError(f"{n}: {d}")
 print("OK",n)
def main():
 global VIDEO
 if not shutil.which("xvfb-run") or not shutil.which("ffmpeg"): print("LEWATI");return
 server=ThreadingHTTPServer(("127.0.0.1",0),H);proxy=ThreadingHTTPServer(("127.0.0.1",0),P)
 for x in(server,proxy):threading.Thread(target=x.serve_forever,daemon=True).start()
 dasar=f"http://127.0.0.1:{server.server_address[1]}"
 with tempfile.TemporaryDirectory() as td:
  td=Path(td)
  subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i","testsrc=duration=4:size=320x180:rate=15","-f","lavfi","-i","sine=duration=4","-c:v","libvpx","-b:v","300k","-pix_fmt","yuv420p","-c:a","libopus","-shortest",str(td/"v.webm")],check=True)
  VIDEO=(td/"v.webm").read_bytes()
  sumber=td/"uji.jowo";sumber.write_text('''nganggo webkit
fungsi tahap() -> tulisan:
    mbalekake waca_berkas(sakubeng("TAHAP"))
fungsi atur(t: tulisan):
    nulis_berkas(sakubeng("TAHAP"), t)
fungsi priksa_video():
    webkit.lakokake_js("utama", "(()=>{let v=document.getElementById('v');return v.readyState+'|'+v.currentTime.toFixed(2)+'|'+v.videoWidth+'x'+v.videoHeight+'|'+(v.error?v.error.code:0)})()")
fungsi owah_kahanan():
    iki t = tahap()
    yen t == "0" lan webkit.kahanan("utama") == "rampung":
        atur("1")
        nulis "GOLEK:", webkit.judhul_kaca("utama"), webkit.alamat("utama")
        nulis "PROXY-ATUR:", webkit.atur_proxy("manual", sakubeng("PROXY"), "localhost")
        webkit.bukak("utama", "http://situs-uji.invalid/halaman")
        mbalekake
    yen t == "1" lan webkit.kahanan("utama") == "rampung":
        atur("2")
        nulis "PROXY:", webkit.judhul_kaca("utama"), webkit.proxy()
        webkit.atur_proxy("ora", "", "localhost,127.0.0.1")
        webkit.bukak("utama", sakubeng("DASAR") + "/video")
        mbalekake
    yen t == "2" lan webkit.kahanan("utama") == "rampung":
        atur("3")
        webkit.sawise(3500, priksa_video)
        mbalekake
    yen t == "3" lan webkit.asil_js("utama") != "":
        atur("4")
        nulis "VIDEO:", webkit.asil_js("utama")
        nulis "RAMPUNG-KABEH"
        webkit.tutup()
fungsi watchdog():
    nulis "TIMEOUT", tahap(), webkit.kahanan("utama"), webkit.galat("utama")
    webkit.tutup()
atur("0")
nulis "ALA-CITHAKAN:", webkit.atur_panggolekan("piyambak", "https://tuladha.org/")
nulis "ALA-SANDI:", webkit.atur_proxy("manual", "http://panganggo:sandi@127.0.0.1:8080", "")
nulis "PANGELING-GAWAN:", webkit.pangeling()
nulis "ALA-PANGELING:", webkit.atur_pangeling("gedhe")
nulis "PANGELING-ATUR:", webkit.atur_pangeling("irit"), webkit.pangeling()
webkit.gaya("peteng")
webkit.jendela("utama", "Uji Pangaturan", 900, 620)
webkit.nalika_owah("utama", owah_kahanan)
nulis "GOLEK-ATUR:", webkit.atur_panggolekan("piyambak", sakubeng("DASAR") + "/golek?q={pitakon}")
webkit.golek("utama", "halo donya & jowo")
webkit.sawise(30000, watchdog)
nulis "MLAKU:", webkit.mlaku()
''')
  r=subprocess.run([str(JOWO),str(sumber),"-o",str(td/"uji")],cwd=ROOT,env=ENV,text=True,capture_output=True)
  cek("kompile",r.returncode==0,r.stdout+r.stderr)
  env={**ENV,"DASAR":dasar,"PROXY":f"http://127.0.0.1:{proxy.server_address[1]}","TAHAP":str(td/"tahap"),"JOWO_BERKAS_PANGATURAN":str(td/"pangaturan"),"JOWO_WEBKIT_RENDER":"cpu"}
  r=subprocess.run(["xvfb-run","-a","-s","-screen 0 1024x768x24",str(td/"uji")],cwd=ROOT,env=env,text=True,capture_output=True,timeout=90)
  print(r.stdout);print(r.stderr,file=sys.stderr)
  cek("rampung",r.returncode==0 and "RAMPUNG-KABEH" in r.stdout and "TIMEOUT" not in r.stdout,r.stdout+r.stderr)
  cek("cithakan ala ditolak","ALA-CITHAKAN: false" in r.stdout)
  cek("sandi proxy ditolak","ALA-SANDI: false" in r.stdout)
  cek("panggolekan piyambak encoding",any(x=="/golek?q=halo+donya+%26+jowo" for x in HIT),HIT)
  cek("proxy loopback nampa URI mutlak",PROXY==["http://situs-uji.invalid/halaman"],PROXY)
  cek("kaca proxy","manual;" in r.stdout,r.stdout)
  cek("pangaturan disimpen",(td/"pangaturan").exists() and "panggolekan=piyambak" in (td/"pangaturan").read_text() and "pangeling=irit" in (td/"pangaturan").read_text())
  cek("pangeling gawan irit ing CPU","PANGELING-GAWAN: irit" in r.stdout and "ALA-PANGELING: false" in r.stdout and "PANGELING-ATUR: true irit" in r.stdout,r.stdout)
  line=[x for x in r.stdout.splitlines() if x.startswith("VIDEO:")][0]
  cek("video VP8 lokal dimuat","320x180|0" in line and not line.startswith("VIDEO: 0|"),line)
  print("PANGATURAN KABEH LULUS")
if __name__=="__main__":main()
