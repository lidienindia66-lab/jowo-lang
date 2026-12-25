#!/usr/bin/env python3
"""Regresi v0.41.0: IDE menampilkan asil, binari asil mengenali oyod."""
import http.client, http.cookiejar, os, re, shutil, socket, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
OYOD=Path(__file__).resolve().parent.parent
JOWO=Path(sys.argv[1]) if len(sys.argv)>1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD/"asil/jowo")
ENV=dict(os.environ); ENV.setdefault("JOWO_PUSTAKA",str(OYOD/"pustaka"))
lulus=0; gagal=[]
def cek(n,k,d=""):
 global lulus
 if k: lulus+=1; print(f"  ok  {n}")
 else: gagal.append(n); print(f"GAGAL {n} {d}")
def main():
 with tempfile.TemporaryDirectory(prefix="jowo-041-") as td:
  td=Path(td); proyek=td/"Desktop/contoh-jowo-v0.39.0/contoh-laras"
  proyek.parent.mkdir(parents=True); shutil.copytree(OYOD/"contoh-laras",proyek); shutil.rmtree(proyek/"asil",ignore_errors=True)
  r=subprocess.run([str(JOWO),"bangun","inti.jowo"],cwd=proyek,env=ENV,capture_output=True,text=True,timeout=300)
  binari=proyek/"asil/contoh-laras"
  cek("CLI bangun contoh bersarang",r.returncode==0 and binari.is_file(),(r.stdout+r.stderr)[-300:])
  # Produksi tanpa rahasia dari folder asil: nama benar + petunjuk lokal/produksi
  env=dict(ENV,LARAS_MODE="produksi"); env.pop("LARAS_KUNCI_TOTP",None); env.pop("LARAS_KUNCI",None)
  r=subprocess.run([str(binari)],cwd=proyek/"asil",env=env,capture_output=True,text=True,timeout=30)
  out=r.stdout+r.stderr
  cek("binari asil produksi: nama contoh-laras, bukan conto-laras",r.returncode!=0 and "contoh-laras:" in out and "conto-laras:" not in out,out[-500:])
  cek("petunjuk uji lokal vs produksi", "LARAS_MODE=pangembangan ./asil/contoh-laras" in out and "0600" in out,out[-500:])
  # Jalan lokal dari asil: oyod induk dikenali (mode pangembangan konfig), server loopback
  s=socket.socket(); s.bind(("127.0.0.1",0)); port=s.getsockname()[1]; s.close()
  env=dict(ENV,LARAS_PORT=str(port)); env.pop("LARAS_MODE",None)
  p=subprocess.Popen([str(binari)],cwd=proyek/"asil",env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
  try:
   ok=False; body=b""
   for _ in range(100):
    if p.poll() is not None: break
    try:
     with socket.create_connection(("127.0.0.1",port),timeout=1) as c:
      c.sendall(b"GET / HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n"); body=c.recv(65536)
     ok=b"200" in body[:20]; break
    except OSError: time.sleep(0.1)
   cek("binari dijalankan dari asil mengenali oyod induk dan melayani",ok,body[:200])
  finally:
   p.terminate()
   try:p.wait(timeout=5)
   except subprocess.TimeoutExpired:p.kill()
  # Login produksi binari asil: seed lokal dulu, lalu mode
  # produksi + kunci acak, cookie jar + header browser HP,
  # 127.0.0.1 dan localhost; token basi 403 ber-Ndandani.
  for cmd in (["migrasi"],["seed"]):
   subprocess.run([str(binari)]+cmd,cwd=proyek/"asil",env=ENV,capture_output=True,text=True,timeout=60)
  s=socket.socket(); s.bind(("127.0.0.1",0)); port=s.getsockname()[1]; s.close()
  env=dict(ENV,LARAS_PORT=str(port),LARAS_MODE="produksi",LARAS_KUNCI="acak-uji-0123456789abcdef")
  p=subprocess.Popen([str(binari)],cwd=proyek/"asil",env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
  try:
   for _ in range(80):
    try: urllib.request.urlopen(f"http://127.0.0.1:{port}/",timeout=1); break
    except Exception: time.sleep(0.1)
   ua={"User-Agent":"Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36"}
   for host in ("127.0.0.1","localhost"):
    jar=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    html=op.open(urllib.request.Request(f"http://{host}:{port}/laras/mlebu",headers=ua),timeout=5).read().decode()
    tok=re.search(r'name="tandha_csrf" value="([^"]*)"',html).group(1)
    data=urllib.parse.urlencode({"jeneng":"admin","sandi":"sandi-admin-contoh","kode_totp":"","tandha_csrf":tok}).encode()
    h=dict(ua,Origin=f"http://{host}:{port}",Referer=f"http://{host}:{port}/laras/mlebu"); h["Content-Type"]="application/x-www-form-urlencoded"
    r=op.open(urllib.request.Request(f"http://{host}:{port}/laras/mlebu",data=data,headers=h),timeout=5)
    cek(f"login produksi binari asil via {host}",r.status==200 and r.geturl().endswith("/dashboard"),r.geturl())
   # Token basi tanpa cookie: 403 sebab persis + Ndandani
   data=urllib.parse.urlencode({"jeneng":"admin","sandi":"sandi-admin-contoh","tandha_csrf":"basi"}).encode()
   h=dict(ua,Origin=f"http://127.0.0.1:{port}"); h["Content-Type"]="application/x-www-form-urlencoded"
   try:
    urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/laras/mlebu",data=data,headers=h),timeout=5)
    cek("token CSRF basi ditolak 403 ber-Ndandani",False,"lolos")
   except urllib.error.HTTPError as e:
    isi=e.read().decode()
    cek("token CSRF basi ditolak 403 ber-Ndandani",e.code==403 and "sebab: csrf-tamu" in isi and "Ndandani:" in isi,isi[:300])
   # Origin: null browser HP: loopback + token sah lolos,
   # cross-site/host publik/token salah tetap 403.
   jar=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
   html=op.open(urllib.request.Request(f"http://127.0.0.1:{port}/laras/mlebu",headers=ua),timeout=5).read().decode()
   tok=re.search(r'name="tandha_csrf" value="([^"]*)"',html).group(1)
   def post_null(tok2,fetch,host_hdr=None):
    data=urllib.parse.urlencode({"jeneng":"admin","sandi":"sandi-admin-contoh","tandha_csrf":tok2})
    c=http.client.HTTPConnection("127.0.0.1",port,timeout=5)
    hdr=dict(ua,Origin="null",Referer=f"http://127.0.0.1:{port}/laras/mlebu"); hdr["Content-Type"]="application/x-www-form-urlencoded"
    hdr["Cookie"]="; ".join(f"{c2.name}={c2.value}" for c2 in jar)
    if fetch: hdr["Sec-Fetch-Site"]=fetch
    if host_hdr: hdr["Host"]=host_hdr
    c.request("POST","/laras/mlebu",data,hdr); r=c.getresponse(); isi=r.read().decode(); c.close(); return r.status,isi
   kode,isi=post_null(tok,"same-origin")
   cek("login Origin null loopback token sah",kode in (200,302,303),f"{kode} {isi[:200]}")
   kode,isi=post_null(tok,"cross-site")
   cek("Origin null cross-site tetap 403 asal",kode==403 and "sebab: asal" in isi,f"{kode} {isi[:200]}")
   kode,isi=post_null(tok,"same-origin",host_hdr="contoh.id")
   cek("Origin null host publik tetap 403 asal",kode==403 and "sebab: asal" in isi,f"{kode} {isi[:200]}")
   kode,isi=post_null("salah","same-origin")
   cek("Origin null token salah tetap 403 csrf",kode==403 and "csrf" in isi,f"{kode} {isi[:200]}")
  finally:
   p.terminate()
   try:p.wait(timeout=5)
   except subprocess.TimeoutExpired:p.kill()
 ide=OYOD/"ide-jowo"
 raster=(ide/"src/raster.jowo").read_text(); aksi=(ide/"src/aksi.jowo").read_text(); logika=(ide/"src/logika.jowo").read_text(); js=(ide/"aset/aplikasi.js").read_text()
 cek("Raster membuka rantai folder perantara", "r_bukak_rante_wit" in raster and "r_wit_saring = \"\"" in raster)
 cek("Raster/Native/HTML pindah oyod pohon ke proyek Laras", "r_proyek = salinan(oyod)" in raster and "gui.atur_oyod_wit" in aksi and "kahanan.oyod = oyod" in js)
 cek("panel sukses wajib baris binari CLI", "ana_baris_binari" in logika and "durung kabukten" in logika)
 cek("panel menawarkan jalan uji lokal", "LARAS_MODE=pangembangan" in logika)
 cek("IDE mencari jowo pemasangan tanpa root", ".local/jowo/usr/lib/jowo/jowo" in logika)
 cek("panel menyebut jowo yang dipakai", "jowo sing dienggo IDE" in aksi+raster+(ide/"inti.jowo").read_text())
 print(f"\n{lulus} lulus, {len(gagal)} gagal")
 return 1 if gagal else 0
if __name__=="__main__": sys.exit(main())
