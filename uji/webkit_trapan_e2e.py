#!/usr/bin/env python3
"""Uji trapan desktop HTML/CSS/JS Jowo ing Xvfb (fitur wiwit v0.11.0, alias lawas Jowo v0.2.0).

Pakai: python3 uji/webkit_trapan_e2e.py [jalur-jowo] [--screenshot JALUR.png]
Mriksa aset relatif, jembatan JS<->Jowo (Promise, galat, panik, data
rusak/kegedhen, akeh panggilan), traversal/berkas ndhelik, alamat njaba
ditolak, browser lawas tanpa jembatan, lan conto absensi_desktop nyata
(isi formulir -> Jowo nyimpen berkas) karo screenshot + RAM.
"""
import json, os, shutil, signal, subprocess, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARGS = list(sys.argv[1:]); SCREENSHOT = None
if "--screenshot" in ARGS:
    i = ARGS.index("--screenshot"); SCREENSHOT = Path(ARGS[i+1]).resolve(); del ARGS[i:i+2]
JOWO = Path(ARGS[0] if ARGS else os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or ROOT / "asil/jowo").resolve()
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))
HIT = []

def cek(nama, kahanan, rincian=""):
    if not kahanan: raise AssertionError(f"{nama}: {rincian}")
    print("OK", nama)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        HIT.append(self.path)
        isi = (b"<!doctype html><title>njaba</title><script>"
               b"fetch('/asil?j='+typeof window.jowo+'&m='+"
               b"((window.webkit&&window.webkit.messageHandlers)?Object.keys(window.webkit.messageHandlers).join(','):'ora-ana'))"
               b"</script><h1>njaba</h1>") if self.path == "/" else b"ok"
        self.send_response(200); self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(isi))); self.end_headers(); self.wfile.write(isi)
    def log_message(self, *a): pass

def kompile(sumber, metu):
    r = subprocess.run([str(JOWO), str(sumber), "-o", str(metu)], cwd=ROOT, env=ENV,
                       text=True, capture_output=True)
    cek(f"kompile {sumber.name}", r.returncode == 0, r.stdout + r.stderr)

def pss_mib(pgid):
    total = 0
    for p in Path("/proc").glob("[0-9]*"):
        try:
            if int((p/"stat").read_text().rsplit(") ", 1)[1].split()[2]) != pgid: continue
            for baris in (p/"smaps_rollup").read_text().splitlines():
                if baris.startswith("Pss:"): total += int(baris.split()[1])
        except Exception: pass
    return total / 1024

def main():
    if not shutil.which("Xvfb") or not any((Path(d)/"libwebkit2gtk-4.1.so.0").exists() for d in
            ("/usr/lib/x86_64-linux-gnu", "/lib/x86_64-linux-gnu",
             "/usr/lib/aarch64-linux-gnu", "/lib/aarch64-linux-gnu")):
        print("LEWATI trapan: Xvfb/libwebkit2gtk-4.1.so.0 ora ana"); return
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    njaba = f"http://127.0.0.1:{server.server_address[1]}"
    layar = ":187"
    xvfb = subprocess.Popen(["Xvfb", layar, "-screen", "0", "1024x768x24", "-nocursor"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(.7)
    try:
        with tempfile.TemporaryDirectory() as td:
            td = Path(td); omah = td/"omah"; omah.mkdir()
            env = dict(ENV, DISPLAY=layar, HOME=str(omah), JOWO_WEBKIT_RENDER="cpu",
                       XDG_CONFIG_HOME=str(omah/".config"), XDG_DATA_HOME=str(omah/".local/share"),
                       XDG_CACHE_HOME=str(omah/".cache"))
            env.pop("JOWO_BERKAS_GAYA", None); env.pop("WOJO_BERKAS_GAYA", None)

            # ---- Trapan uji dhewe ----
            app = td/"trapan"; app.mkdir()
            (td/"rahasia.txt").write_text("RAHASIA-NJABA")
            (app/".env").write_text("RAHASIA-NDHELIK")
            (app/"gaya.css").write_text("body{background:#123456;color:#fff;font-family:system-ui}")
            (app/"tandha.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><rect width="10" height="10" fill="#e8b44a"/></svg>')
            (app/"index.html").write_text(
                '<!doctype html><meta charset="utf-8"><title>Uji Trapan</title>'
                '<link rel="stylesheet" href="gaya.css"><h1>Uji Trapan</h1>'
                '<img id="g" src="tandha.svg"><script src="utama.js"></script>')
            (app/"utama.js").write_text(UTAMA_JS.replace("NJABA", njaba))
            (app/"utama.jowo").write_text('''nganggo webkit

fungsi tambah(data: tulisan) -> tulisan:
    iki asil = webkit.isi_utuh(data, "a") + webkit.isi_utuh(data, "b")
    webkit.kirim_kadadeyan("uji", "kaitung", "{\\"asil\\":" + dadi_tulisan(asil) + "}")
    mbalekake "{\\"asil\\":" + dadi_tulisan(asil) + ",\\"jeneng\\":\\"" + json_lolos(webkit.isi_tulisan(data, "jeneng")) + "\\"}"

fungsi nolak(data: tulisan) -> tulisan:
    mbalekake "{\\"galat\\":\\"sengaja ditolak Jowo\\"}"

fungsi ambruk(data: tulisan) -> tulisan:
    iki x = 9223372036854775807 + 1
    mbalekake dadi_tulisan(x)

fungsi rampung():
    webkit.tutup()

fungsi lapor(data: tulisan) -> tulisan:
    nulis "LAPOR:", data
    webkit.sawise(100, rampung)
    mbalekake "true"

nulis "TRAPAN:", webkit.jendela_trapan("uji", "Uji Trapan", ".", 700, 500)
webkit.ndhaptarake_prentah("uji", "tambah", tambah)
webkit.ndhaptarake_prentah("uji", "nolak", nolak)
webkit.ndhaptarake_prentah("uji", "ambruk", ambruk)
webkit.ndhaptarake_prentah("uji", "lapor", lapor)
webkit.sawise(25000, rampung)
webkit.mlaku()
''')
            kompile(app/"utama.jowo", app/"trapan")
            # Saka cwd liya: aset kudu ketemu saka wadhah binari.
            r = subprocess.run([str(app/"trapan")], cwd="/", env=env, text=True,
                               capture_output=True, timeout=40)
            print(r.stdout, r.stderr[-500:] if r.stderr else "")
            cek("trapan mlaku", "TRAPAN: true" in r.stdout and "LAPOR:" in r.stdout, r.stdout + r.stderr)
            asil = json.loads(r.stdout.split("LAPOR:", 1)[1].strip().splitlines()[0])
            for jeneng, kahanan in asil.items():
                cek("trapan " + jeneng, kahanan is True, asil)
            cek("server njaba ora tau kena trapan", HIT == [], HIT)

            # "." saka binari ing wadhah liya: wadhah binari tansah ana
            # nanging tanpa index.html, dadi calon cwd kudu isih dicoba
            # (biyen wadhah binari menang dhisik lan trapan gagal).
            (td/"trapan-cwd.jowo").write_text(
                'nganggo webkit\n'
                'nulis "TRAPAN:", webkit.jendela_trapan("cwd", "Cwd", ".", 300, 200)\n')
            lain = td/"lain"; lain.mkdir()
            kompile(td/"trapan-cwd.jowo", lain/"trapan-cwd")
            r = subprocess.run([str(lain/"trapan-cwd")], cwd=app, env=env,
                               text=True, capture_output=True, timeout=30)
            cek("trapan titik tiba menyang cwd", "TRAPAN: true" in r.stdout,
                r.stdout + r.stderr)
            r = subprocess.run([str(lain/"trapan-cwd")], cwd=td, env=env,
                               text=True, capture_output=True, timeout=30)
            cek("galat trapan nyebut sing digoleki",
                "TRAPAN: false" in r.stdout and "index.html" in r.stderr
                and "relatif wadhah binari" in r.stderr
                and "Cara ndandani:" in r.stderr, r.stdout + r.stderr)

            # ---- Browser lawas: ora ana window.jowo / pangolah pesen ----
            (td/"browser.jowo").write_text(f'''nganggo webkit

fungsi rampung():
    webkit.tutup()

webkit.jendela("utama", "Browser", 700, 500)
webkit.bukak("utama", "{njaba}/")
webkit.sawise(6000, rampung)
webkit.mlaku()
''')
            kompile(td/"browser.jowo", td/"browser")
            subprocess.run([str(td/"browser")], cwd=ROOT, env=env, text=True,
                           capture_output=True, timeout=30)
            cek("browser lawas tanpa jembatan",
                any(h.startswith("/asil?j=undefined&m=ora-ana") or
                    h.startswith("/asil?j=undefined&m=&") or h == "/asil?j=undefined&m="
                    for h in HIT), HIT)

            # ---- Conto absensi_desktop nyata (+ sopir uji) ----
            conto = td/"absensi_desktop"
            shutil.copytree(ROOT/"uji/fixtures/contoh-lama/absensi_desktop", conto,
                            ignore=shutil.ignore_patterns("absensi_desktop"))
            (conto/"uji.js").write_text('''
(async () => {
  const turu = (ms) => new Promise(r => setTimeout(r, ms));
  await turu(600);
  const isi = async (jeneng, jam, upah) => {
    document.getElementById("jeneng").value = jeneng;
    document.getElementById("tanggal").value = "2026-12-12";
    document.getElementById("jam").value = jam;
    document.getElementById("upah").value = upah;
    document.getElementById("simpen").click();
    await turu(500);
  };
  await isi("Sari", "3.5", "25000");
  await isi("Budi", "2", "30000");
  document.title = "UJI-RAMPUNG " + document.getElementById("gunggung").textContent;
})();
''')
            html = (conto/"index.html").read_text()
            (conto/"index.html").write_text(html.replace("</body>", '<script src="uji.js"></script></body>'))
            kompile(conto/"utama.jowo", conto/"absensi_desktop")
            # Binarine banjur dipindhah dhewekan lan dilakokake saka
            # cwd liya: aset-e berkas gawan (wadhah_gawan), dudu "."
            # relatif binari/cwd kaya biyen.
            pindhah = td/"pindhah/jero/absensi_desktop"
            pindhah.parent.mkdir(parents=True)
            shutil.move(conto/"absensi_desktop", pindhah)
            data = td/"data/absensi.json"
            p = subprocess.Popen([str(pindhah)], cwd="/",
                                 env=dict(env, ABSENSI_DESKTOP_DATA=str(data)),
                                 text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 start_new_session=True)
            try:
                wates = time.time() + 25; isi = None
                while time.time() < wates:
                    if data.exists():
                        try: isi = json.loads(data.read_text())
                        except Exception: isi = None
                        if isi and len(isi) == 2: break
                    time.sleep(.3)
                cek("conto: Jowo nyimpen berkas", bool(isi) and len(isi) == 2, isi)
                cek("conto: gunggung dietung Jowo",
                    isi[0]["jeneng"] == "Sari" and isi[0]["gunggung"] == 87500
                    and isi[1]["gunggung"] == 60000, isi)
                time.sleep(1.2)
                ram = pss_mib(os.getpgid(p.pid))
                print(f"RAM conto absensi (PSS kabeh proses): {ram:.1f} MiB")
                cek("conto isih urip", p.poll() is None)
                gambar = SCREENSHOT or td/"absensi.png"
                gambar.parent.mkdir(parents=True, exist_ok=True)
                subprocess.run(["ffmpeg","-y","-loglevel","error","-f","x11grab","-draw_mouse","0",
                                "-video_size","1024x768","-i",layar,"-frames:v","1",
                                "-vf","crop=880:640:0:0",str(gambar)], check=True, env=env)
                from PIL import Image
                px = Image.open(gambar).convert("RGB").getpixel((440, 4))
                print("piksel ndhuwur", px)
                cek("ora ana toolbar browser (ndhuwur latar kaca dhewe)",
                    all(abs(a-b) <= 6 for a, b in zip(px, (20, 24, 31))), px)
            finally:
                os.killpg(os.getpgid(p.pid), signal.SIGTERM)
                try: p.communicate(timeout=10)
                except Exception: os.killpg(os.getpgid(p.pid), signal.SIGKILL)
            print("TRAPAN KABEH LULUS")
    finally:
        xvfb.terminate(); server.shutdown()

UTAMA_JS = r'''
(async () => {
  const asil = {};
  const turu = (ms) => new Promise(r => setTimeout(r, ms));
  const kuduDitolak = async (jeneng, janji, potong) => {
    try { await janji; asil[jeneng] = false; }
    catch (e) { asil[jeneng] = String(e.message || e).includes(potong); }
  };
  try {
    await turu(400);
    asil.css_relatif = getComputedStyle(document.body).backgroundColor === "rgb(18, 52, 86)";
    const g = document.getElementById("g");
    asil.gambar_relatif = g.complete && g.naturalWidth > 0;
    asil.jembatan_ana = typeof window.jowo === "object";
    asil.alias_window_lawas = window.wojo === window.jowo;
    const w_lawas = await window.wojo.timbali("tambah", {a: 1, b: 2, jeneng: "lawas"});
    asil.alias_window_lawas_mlaku = w_lawas.asil === 3;
    const r_lawas = await fetch("trapan-wojo://uji/gaya.css");
    asil.skema_lawas = r_lawas.ok && (await r_lawas.text()).includes("#123456");
    let kadadeyan = null;
    jowo.rungokake("kaitung", (d) => { kadadeyan = d; });
    const w = await jowo.timbali("tambah", {a: 20, b: 22, jeneng: "Sari \"x\""});
    asil.js_menyang_jowo = w.asil === 42 && w.jeneng === 'Sari "x"';
    await turu(200);
    asil.jowo_menyang_js = !!kadadeyan && kadadeyan.asil === 42;
    const akeh = await Promise.all([...Array(20)].map((_, i) => jowo.timbali("tambah", {a: i, b: 1})));
    asil.akeh_panggilan = akeh.every((x, i) => x.asil === i + 1);
    await kuduDitolak("ora_dikenal", jowo.timbali("ora-ana"), "ora dikenal");
    await kuduDitolak("galat_pangolah", jowo.timbali("nolak"), "sengaja ditolak");
    await kuduDitolak("pangolah_ambruk", jowo.timbali("ambruk"), "ambruk");
    await kuduDitolak("data_rusak",
      window.webkit.messageHandlers.jowo.postMessage("{rusak"), "JSON");
    await kuduDitolak("kegedhen", jowo.timbali("tambah", {teks: "x".repeat(300000)}), "kegedhen");
    const oraOleh = async (dalan) => {
      try { const r = await fetch(dalan); return !r.ok || !(await r.text()).includes("RAHASIA"); }
      catch (e) { return true; }
    };
    asil.traversal = await oraOleh("../rahasia.txt") && await oraOleh("/%2e%2e%2frahasia.txt")
      && await oraOleh("%2e%2e/rahasia.txt");
    asil.ndhelik = await oraOleh(".env");
    asil.njaba_fetch = await oraOleh("NJABA/rahasia");
    const skrip = document.createElement("script");
    skrip.src = "NJABA/skrip.js"; document.body.append(skrip);
    const pigura = document.createElement("iframe");
    pigura.src = "NJABA/"; document.body.append(pigura);
    await turu(600);
    location.href = "NJABA/";
    await turu(600);
    asil.navigasi_njaba_ditolak = location.protocol === "trapan-jowo:";
  } catch (e) { asil.galat_uji = String(e && e.message || e); }
  jowo.timbali("lapor", asil);
})();
'''

if __name__ == "__main__": main()
