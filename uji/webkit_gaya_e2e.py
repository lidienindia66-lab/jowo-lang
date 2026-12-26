#!/usr/bin/env python3
"""Uji gaya CSS GTK Browser Jowo ing Xvfb.

Pakai: python3 uji/webkit_gaya_e2e.py [jalur-jowo] [--screenshot JALUR.png]
Mriksa piksel toolbar asli: gawan, conto gaya.css, CSS ala, berkas
ilang/kegedhen, migrasi folder config browser-wojo dadi browser-jowo,
lan momot maneh nalika program isih urip.
"""
import os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ARGS = list(sys.argv[1:]); SCREENSHOT = None
if "--screenshot" in ARGS:
    i = ARGS.index("--screenshot"); SCREENSHOT = Path(ARGS[i+1]).resolve(); del ARGS[i:i+2]
JOWO = Path(ARGS[0] if ARGS else os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or ROOT / "asil/jowo").resolve()
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))

def cek(nama, kahanan, rincian=""):
    if not kahanan: raise AssertionError(f"{nama}: {rincian}")
    print("OK", nama)

def cedhak(piksel, warna, wates=8):
    return all(abs(int(a)-b) <= wates for a, b in zip(piksel[:3], warna))

def main():
    if not shutil.which("Xvfb") or not shutil.which("ffmpeg"):
        print("LEWATI: Xvfb/ffmpeg ora ana"); return
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        sumber = td/"uji.jowo"
        sumber.write_text('''nganggo webkit

fungsi owahi():
    nulis_berkas(sakubeng("BERKAS_GAYA"), "box.jawac-webkit-toolbar { background: #5b1f4d; }")
    nulis "MANEH:", webkit.momot_maneh_gaya(), webkit.galat_gaya()

fungsi rampung():
    nulis "RAMPUNG"
    webkit.tutup()

webkit.gaya(sakubeng("TEMA"))
webkit.jendela("utama", "Uji Gaya", 900, 620)
webkit.momot_html("utama", "<title>Uji Gaya</title><style>body{font-family:system-ui;background:#f4f6f8;color:#17202a;padding:48px}h1{font-size:34px}</style><h1>Gaya Browser Jowo</h1><p>Toolbar lan Setelan ing ndhuwur diowahi gaya.css.</p>")
webkit.bukak_setelan("utama")
nulis "AWAL:", webkit.berkas_gaya(), "|", webkit.galat_gaya()
yen sakubeng("CARA") == "api":
    nulis "API:", webkit.gaya_berkas(sakubeng("BERKAS_GAYA")), "|", webkit.galat_gaya()
yen sakubeng("CARA") == "maneh":
    webkit.sawise(700, owahi)
webkit.sawise(3500, rampung)
nulis "MLAKU:", webkit.mlaku()
''')
        app = td/"uji"
        r = subprocess.run([str(JOWO), str(sumber), "-o", str(app)], cwd=ROOT,
                           env=ENV, text=True, capture_output=True)
        cek("kompile", r.returncode == 0, r.stdout+r.stderr)

        nomer = [120]
        def lakokake(nama, *, config=None, cara="", berkas="", tema="peteng", screenshot=None,
                     lawas=False, kalorone=False):
            omah = td/nama; wadhah = omah/".config/browser-jowo"
            if lawas or kalorone:
                wadhah_lawas = omah/".config/browser-wojo"; wadhah_lawas.mkdir(parents=True)
                if config is not None: (wadhah_lawas/"gaya.css").write_bytes(config)
            if not lawas or kalorone:
                wadhah.mkdir(parents=True, exist_ok=True)
                if kalorone:
                    # Folder anyar sing menang; folder lawas ora digabung/dibuwang.
                    (wadhah/"gaya.css").write_bytes(conto)
                elif config is not None:
                    (wadhah/"gaya.css").write_bytes(config)
            nomer[0] += 1; layar = f":{nomer[0]}"
            xvfb = subprocess.Popen(["Xvfb", layar, "-screen", "0", "1024x768x24", "-nocursor"],
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            try:
                time.sleep(.7)
                env = dict(ENV, DISPLAY=layar, HOME=str(omah), XDG_CONFIG_HOME=str(omah/".config"),
                           JOWO_WEBKIT_RENDER="cpu", CARA=cara, BERKAS_GAYA=str(berkas), TEMA=tema)
                env.pop("JOWO_BERKAS_GAYA", None); env.pop("WOJO_BERKAS_GAYA", None); env.pop("JOWO_BERKAS_PANGATURAN", None); env.pop("WOJO_BERKAS_PANGATURAN", None)
                p = subprocess.Popen([str(app)], cwd=ROOT, env=env, text=True,
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                time.sleep(2.2)
                cek(nama+" isih urip", p.poll() is None, p.poll())
                gambar = screenshot or td/f"{nama}.png"
                gambar.parent.mkdir(parents=True, exist_ok=True)
                subprocess.run(["ffmpeg","-y","-loglevel","error","-f","x11grab","-draw_mouse","0",
                                "-video_size","1024x768","-i",layar,"-frames:v","1",
                                "-vf","crop=900:620:0:0",str(gambar)], check=True, env=env)
                out, err = p.communicate(timeout=10)
                piksel = Image.open(gambar).convert("RGB").getpixel((450, 4))
                print(nama, "piksel toolbar", piksel)
                return out, err, piksel, wadhah/"gaya.css"
            finally:
                xvfb.terminate(); xvfb.wait(timeout=10)

        conto = (ROOT/"uji/fixtures/contoh-lama/browser_jowo/gaya.css").read_bytes()
        out, err, px, _ = lakokake("ilang")
        cek("berkas gawan ilang meneng lan gawan", cedhak(px,(25,30,39)) and "RAMPUNG" in out and "ora dienggo" not in err, (px,out,err))

        out, err, px, _ = lakokake("conto", config=conto, screenshot=SCREENSHOT)
        cek("conto gaya.css katon", cedhak(px,(18,53,40)) and "RAMPUNG" in out, (px,out,err))

        out, err, px, _ = lakokake("padhang", config=conto, tema="padhang")
        cek("gaya pangguna nimpa padhang", cedhak(px,(18,53,40)), (px,out,err))

        out, err, px, berkas_anyar = lakokake("migrasi-lawas", config=conto, lawas=True)
        cek("folder browser-wojo dipindhah dadi browser-jowo tanpa ilang gaya",
            cedhak(px,(18,53,40)) and berkas_anyar.read_bytes() == conto
            and not (td/"migrasi-lawas/.config/browser-wojo").exists(),
            (px,out,err))
        out, err, px, berkas_anyar = lakokake(
            "kalorone-ana", config=b"box.jowo-webkit-toolbar { background: #ff0000; }",
            kalorone=True)
        cek("browser-jowo lan browser-wojo kalorone ana: anyar menang, lawas utuh",
            cedhak(px,(18,53,40)) and berkas_anyar.read_bytes() == conto
            and (td/"kalorone-ana/.config/browser-wojo/gaya.css").read_bytes()
                == b"box.jowo-webkit-toolbar { background: #ff0000; }",
            (px,out,err))

        out, err, px, _ = lakokake("rusak", config=b"box.jowo-webkit-toolbar { warna-aneh: 1; }")
        cek("CSS rusak bali gawan", cedhak(px,(25,30,39)) and "ora dienggo" in err and "warna-aneh" in err, (px,out,err))

        ilang = td/"ora-ana.css"
        out, err, px, _ = lakokake("api-ilang", cara="api", berkas=ilang)
        cek("API berkas ilang galat jelas", "API: false" in out and "ora dienggo" in out and cedhak(px,(25,30,39)), (px,out,err))

        gedhe = td/"gedhe.css"; gedhe.write_bytes(b"/*" + b"x"*(256*1024) + b"*/")
        out, err, px, _ = lakokake("gedhe", cara="api", berkas=gedhe)
        cek("CSS kegedhen ditolak", "API: false" in out and "kegedhen" in out, (out,err))

        # Berkas config diowahi program dhewe sawise 700 ms, banjur
        # (sengaja nganggo kelas LAWAS jawac-* ing owahi(): alias
        # kompatibilitas v0.14.0 kudu tetep mlaku kanggo gaya.css lawas;
        # conto gaya.css dhewe wis nganggo jowo-* anyar.)
        # momot_maneh_gaya(): screenshot kudu ungu tanpa miwiti maneh.
        omah = td/"maneh"; berkas = omah/".config/browser-jowo/gaya.css"
        out, err, px, _ = lakokake("maneh", config=conto, cara="maneh", berkas=berkas)
        cek("momot maneh nalika urip", "MANEH: true" in out and cedhak(px,(91,31,77)), (px,out,err))
        print("GAYA KABEH LULUS")

if __name__ == "__main__": main()
