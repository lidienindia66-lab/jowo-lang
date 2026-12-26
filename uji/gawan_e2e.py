#!/usr/bin/env python3
"""Uji berkas gawan: wadhah_gawan/dalan_gawan lan conto sing nganggo.

Pakai: python3 uji/gawan_e2e.py [jalur-jowo]

Bug sing dijaga: conto biyen nulis dalan aset relatif cwd
("contoh/web_absensi/situs"), dadi binari mung mlaku saka oyot
proyek. Sing dipriksa ing kene, kabeh ing wadhah temp:

- saben modul nggoleki gawane dhewe; binari dipindhah dhewekan lan
  dilakokake saka cwd liya (karo umpan jenenge padha ing cwd) tetep
  ketemu, anggere wadhah proyeke isih ana;
- binari sing disalin mlebu proyek banjur proyeke dipindhah;
- galat gawan ilang nyebut kabeh dalan sing digoleki lan carane
  ndandani; dalan mutlak lan "." ditolak; jinising dipriksa typeck;
  fungsi lokal jenenge padha tetep menang;
- cache CLI: kode sing persis padha ing rong wadhah ora nuduhake
  binari (yen nuduhake, sing kapindho maca gawane sing kapisan),
  `jowo layang.jowo` langsung lan `jowo -c` mlaku;
- web_absensi nyata: -o banjur binarine dipindhah (HTML/CSS/JS/API
  liwat HTTP, bangunan ing sandhinge situs), paket binari/ +
  contoh/ sing dipindhah wutuh sawise dalan asline ilang tenan
  (kaya dikirim menyang HP; tandha ing HTML mbuktekake salinan
  paket sing dienggo, dudu proyek lawas), lakokake langsung liwat
  cache, gawan ilang metu 1 kanthi pesen cetha, lan
  WEB_SAKA/WEB_DADI tetep ngalahake gawan;
- conto sekelas: proyek_absensi, backend_lengkap (statis), lan
  olah_media (dilewati jelas tanpa ffmpeg).

Web butuh Node utawa Bun ing PATH kanggo TypeScript; tanpa kalorone
bageyan web dilewati jelas, liyane tetep mlaku. Trapan desktop
(absensi_desktop) diuji ing uji/webkit_trapan_e2e.py, amarga butuh
WebKitGTK + Xvfb.
"""
import http.client
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or ROOT / "asil/jowo").resolve()
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))
for jeneng in ("WEB_SAKA", "WEB_DADI", "ABSENSI_CSV", "ABSENSI_KELUAR",
               "MEDIA_SAKA", "MEDIA_DADI", "STATIS_JOWO", "DATA_JOWO", "PORT"):
    ENV.pop(jeneng, None)


def cek(nama, syarat, detail=""):
    if not syarat:
        raise AssertionError(f"{nama}: {detail}")
    print("OK", nama)


def kompile(sumber, metu, cwd=ROOT):
    metu.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([str(JOWO), str(sumber), "-o", str(metu)],
                       cwd=cwd, env=ENV, text=True, capture_output=True)
    if r.returncode != 0:
        raise AssertionError(f"kompile {sumber} gagal:\n{r.stdout}{r.stderr}")
    return metu


def jalan(prentah, cwd, env=None, timeout=120):
    return subprocess.run([str(p) for p in prentah], cwd=cwd,
                          env={**ENV, **(env or {})}, text=True,
                          capture_output=True, timeout=timeout)


def port_bebas():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Server:
    def __init__(self, prentah, cwd, env=None):
        self.port = port_bebas()
        self.p = subprocess.Popen(
            [str(p) for p in prentah], cwd=cwd,
            env={**ENV, "PORT": str(self.port), **(env or {})},
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            start_new_session=True)
        for _ in range(600):
            if self.p.poll() is not None:
                raise RuntimeError(f"server mati sadurunge urip:\n{self.p.stdout.read()}")
            try:
                with socket.create_connection(("127.0.0.1", self.port), .1):
                    return
            except OSError:
                time.sleep(.05)
        self.stop()
        raise RuntimeError("server ora urip")

    def stop(self):
        os.killpg(os.getpgid(self.p.pid), signal.SIGTERM)
        try:
            self.p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            os.killpg(os.getpgid(self.p.pid), signal.SIGKILL)
            self.p.wait(timeout=5)

    def req(self, dalan):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        c.request("GET", dalan)
        r = c.getresponse()
        data = r.read()
        h = {k.lower(): v for k, v in r.getheaders()}
        c.close()
        return r.status, h, data


def priksa_web(s, label, tandha=None):
    st, h, b = s.req("/")
    cek(f"{label}: HTML", st == 200 and h["content-type"].startswith("text/html")
        and b"./utama.js" in b, (st, b[:200]))
    if tandha:
        cek(f"{label}: HTML saka salinan paket", tandha in b, b[:300])
    st, h, b = s.req("/gaya.css")
    cek(f"{label}: CSS", st == 200 and h["content-type"].startswith("text/css")
        and b"color-scheme: dark" in b, (st, b[:200]))
    st, h, b = s.req("/utama.js")
    cek(f"{label}: JS asil transpile", st == 200
        and h["content-type"].startswith("text/javascript") and b'"./api.js"' in b,
        (st, b[:200]))
    st, h, b = s.req("/api/absensi")
    cek(f"{label}: API", st == 200 and len(json.loads(b)) == 5
        and json.loads(b)[0]["nama"] == "Arin", b)


def uji_dhasar(td):
    proyek = td / "dhasar/proyek"
    (proyek / "modul").mkdir(parents=True)
    (proyek / "aset").mkdir()
    (proyek / "aset/halo.txt").write_text("GAWAN-TENAN\n")
    (proyek / "modul/data.txt").write_text("GAWAN-MODUL\n")
    (proyek / "modul/alat.jowo").write_text(
        'fungsi data() -> asil<tulisan, tulisan>:\n'
        '    mbalekake dalan_gawan("data.txt")\n')
    (proyek / "utama.jowo").write_text('''nganggo "modul/alat.jowo" dadi alat

fungsi jupuk(dalan: &tulisan) -> asil<tulisan, tulisan>:
    mbalekake dalan_gawan(dalan)

fungsi mlaku() -> asil<utuh, tulisan>:
    iki jeneng = "aset/halo.txt"
    nulis "oyod:", wadhah_gawan(jeneng)?
    nulis "isi:", waca_berkas(jupuk(jeneng)?)
    nulis "jeneng isih:", jeneng
    nulis "modul:", waca_berkas(alat.data()?)
    mbalekake Kasil(1)

cocogake mlaku():
    Kasil(n): nulis "ok", n
    Kliru(e): nulis_galat(e)
cocogake dalan_gawan("ora-ana.txt"):
    Kasil(d): nulis "salah", d
    Kliru(e): nulis_galat(e)
cocogake wadhah_gawan("/etc/passwd"):
    Kasil(d): nulis "salah", d
    Kliru(e): nulis "mutlak-ditolak"
cocogake wadhah_gawan("."):
    Kasil(d): nulis "salah", d
    Kliru(e): nulis "titik-ditolak"
''')
    binari = kompile(proyek / "utama.jowo", td / "dhasar/binari/app")
    # Binari dipindhah dhewekan menyang panggon sing jerone beda, cwd
    # liya sing ngemot umpan jenenge persis padha.
    pindhah = td / "dhasar/pindhah/jero/banget/app"
    pindhah.parent.mkdir(parents=True)
    shutil.move(binari, pindhah)
    cwd = td / "dhasar/cwd"
    (cwd / "aset").mkdir(parents=True)
    (cwd / "aset/halo.txt").write_text("UMPAN-CWD\n")
    r = jalan([pindhah], cwd)
    cek("binari dipindhah + cwd liya", r.returncode == 0
        and f"oyod: {proyek}" in r.stdout and "GAWAN-TENAN" in r.stdout
        and "GAWAN-MODUL" in r.stdout and "UMPAN" not in r.stdout,
        r.stdout + r.stderr)
    cek("galat nyebut sing digoleki + cara ndandani",
        "berkas gawan 'ora-ana.txt' ora ketemu" in r.stderr
        and "relatif binari kaya nalika dikompile" in r.stderr
        and "wadhah binari dhewe" in r.stderr
        and f"{proyek}/ora-ana.txt (wadhah layang nalika dikompile)" in r.stderr
        and "Cara ndandani:" in r.stderr, r.stderr)
    cek("mutlak lan titik ditolak",
        "mutlak-ditolak" in r.stdout and "titik-ditolak" in r.stdout, r.stdout)

    # Binari disalin mlebu proyek, banjur proyeke dipindhah: dalan
    # kompile lan dalan relatif lawas kalorone ora ana maneh.
    shutil.copy(pindhah, proyek / "app")
    anyar = td / "dhasar/liya/proyek-anyar"
    anyar.parent.mkdir(parents=True)
    shutil.move(proyek, anyar)
    r = jalan([anyar / "app"], cwd)
    cek("binari ing wadhah proyek sing dipindhah", r.returncode == 0
        and f"oyod: {anyar}" in r.stdout and "GAWAN-TENAN" in r.stdout,
        r.stdout + r.stderr)

    # Jinising dipriksa typeck, dudu rustc; fungsi lokal tetep menang.
    (td / "dhasar/kliru.jowo").write_text('iki x = wadhah_gawan(1)\n')
    r = jalan([JOWO, td / "dhasar/kliru.jowo", "-o", td / "dhasar/kliru"], td)
    cek("isian utuh ditolak typeck", r.returncode != 0
        and "wadhah_gawan" in (r.stdout + r.stderr)
        and "rustc" not in (r.stdout + r.stderr), r.stdout + r.stderr)
    (td / "dhasar/lokal.jowo").write_text(
        'fungsi wadhah_gawan(x: tulisan) -> tulisan:\n'
        '    mbalekake "lokal:" + x\n\nnulis wadhah_gawan("a")\n')
    r = jalan([kompile(td / "dhasar/lokal.jowo", td / "dhasar/lokal")], td)
    cek("fungsi lokal jenenge padha menang", r.stdout == "lokal:a\n", r.stdout + r.stderr)


def uji_cache(td):
    kode = '''fungsi mlaku() -> asil<utuh, tulisan>:
    nulis waca_berkas(dalan_gawan("data.txt")?)
    mbalekake Kasil(1)

cocogake mlaku():
    Kasil(n): nulis "ok"
    Kliru(e): nulis_galat(e)
'''
    cache = td / "cache"
    env = {"JOWO_CACHE": str(cache)}
    wadhah = []
    for jeneng in ("siji", "loro"):
        d = td / "cache-uji" / jeneng
        d.mkdir(parents=True)
        (d / "utama.jowo").write_text(kode)
        (d / "data.txt").write_text(f"ISI-{jeneng.upper()}\n")
        wadhah.append(d)
    cwd = td / "cache-uji/cwd"
    cwd.mkdir()
    for puteran in (1, 2):
        for d in wadhah:
            r = jalan([JOWO, d / "utama.jowo"], cwd, env)
            cek(f"langsung+cache puteran {puteran} {d.name}",
                r.returncode == 0 and f"ISI-{d.name.upper()}" in r.stdout,
                r.stdout + r.stderr)
    entri = [d for d in (cache / "kompile").iterdir() if not d.name.startswith(".")]
    cek("kode padha rong wadhah = rong entri cache", len(entri) == 2, entri)
    r = jalan([JOWO, "-c",
               'cocogake dalan_gawan("data.txt"):\n'
               '    Kasil(d): nulis waca_berkas(d)\n'
               '    Kliru(e): nulis_galat(e)\n'],
              wadhah[0], env)
    cek("-c relatif wadhah saiki", "ISI-SIJI" in r.stdout, r.stdout + r.stderr)


def uji_proyek(td):
    # jowo bangun: wetone asil/<jeneng>, dadi cathetan relatife ".."
    # lan proyek sing dipindhah wutuh ketemu gawane.
    proyek = td / "proyek-uji/app"
    proyek.mkdir(parents=True)
    (proyek / "jowo.proyek").write_text("jeneng = app\nutama = utama.jowo\n")
    (proyek / "data.txt").write_text("GAWAN-ASIL\n")
    (proyek / "utama.jowo").write_text(
        'cocogake dalan_gawan("data.txt"):\n'
        '    Kasil(d): nulis waca_berkas(d)\n'
        '    Kliru(e): nulis_galat(e)\n')
    r = jalan([JOWO, "bangun"], proyek)
    cek("jowo bangun", r.returncode == 0 and (proyek / "asil/app").is_file(),
        r.stdout + r.stderr)
    anyar = td / "proyek-uji/dipindhah"
    shutil.move(proyek, anyar)
    r = jalan([anyar / "asil/app"], td)
    cek("proyek asil dipindhah wutuh", "GAWAN-ASIL" in r.stdout, r.stdout + r.stderr)


def uji_web(td):
    if not (shutil.which("node", path=ENV["PATH"]) or shutil.which("bun", path=ENV["PATH"])):
        print("LEWATI web_absensi: Node/Bun ora ana ing PATH")
        return
    cwd = td / "web/cwd"
    (cwd / "situs").mkdir(parents=True)
    (cwd / "situs/index.html").write_text("UMPAN-CWD")

    # -o, banjur binarine dipindhah dhewekan; proyeke isih ana.
    proyek = td / "web/proyek"
    shutil.copytree(ROOT / "uji/fixtures/contoh-lama/web_absensi", proyek,
                    ignore=shutil.ignore_patterns("bangunan"))
    binari = kompile(proyek / "utama.jowo", td / "web/weton/web_absensi")
    pindhah = td / "web/pindhah/jero/web_absensi"
    pindhah.parent.mkdir(parents=True)
    shutil.move(binari, pindhah)
    s = Server([pindhah], cwd)
    try:
        priksa_web(s, "web binari dipindhah")
    finally:
        s.stop()
    cek("bangunan ing sandhinge situs", (proyek / "bangunan/utama.js").is_file()
        and not (cwd / "bangunan").exists())

    # Lakokake langsung (binari ing cache, dudu ing proyek).
    s = Server([JOWO, proyek / "utama.jowo"], cwd,
               {"JOWO_CACHE": str(td / "web/cache")})
    try:
        priksa_web(s, "web jowo layang langsung")
    finally:
        s.stop()

    # Paket kaya sing dikirim: binari/ ing sandhinge contoh/,
    # dikompile menyang panggonan pungkasan iku, banjur pakete
    # dipindhah wutuh — dalan mutlak mesin pangrakit ilang tenan.
    asli = td / "paket-asli"
    shutil.copytree(ROOT / "uji/fixtures/contoh-lama/web_absensi", asli / "contoh/web_absensi",
                    ignore=shutil.ignore_patterns("bangunan"))
    html = asli / "contoh/web_absensi/situs/index.html"
    html.write_text(html.read_text() + "<!-- TANDA-PAKET-HP -->\n")
    kompile(asli / "contoh/web_absensi/utama.jowo", asli / "binari/web_absensi")
    hp = td / "paket-hp"
    shutil.move(asli, hp)
    cek("dalan sumber asli paket ilang tenan", not asli.exists())
    s = Server([hp / "binari/web_absensi"], cwd)
    try:
        priksa_web(s, "web paket dipindhah", b"TANDA-PAKET-HP")
    finally:
        s.stop()
    cek("bangunan paket ing njero paket",
        (hp / "contoh/web_absensi/bangunan/utama.js").is_file())

    # Gawan ilang: metu 1, pesen nyebut dalan lan carane ndandani,
    # dudu server sing urip nanging 404 kabeh.
    ilang = td / "web/ilang"
    shutil.copytree(ROOT / "uji/fixtures/contoh-lama/web_absensi", ilang / "proyek",
                    ignore=shutil.ignore_patterns("bangunan"))
    binari = kompile(ilang / "proyek/utama.jowo", ilang / "binari/web_absensi")
    shutil.rmtree(ilang / "proyek")
    r = jalan([binari], cwd, timeout=30)
    cek("gawan ilang metu 1", r.returncode == 1, (r.returncode, r.stdout, r.stderr))
    cek("galat gawan ilang cetha",
        "berkas gawan 'situs/index.html' ora ketemu" in r.stderr
        and f"{ilang}/proyek/situs/index.html" in r.stderr
        and "Cara ndandani:" in r.stderr and "WEB_SAKA/WEB_DADI" in r.stderr,
        r.stderr)
    # Sakubeng kalorone tetep ngalahake gawan sing ilang iku.
    situs = ilang / "situs-dhewe"
    situs.mkdir(parents=True)
    (situs / "index.html").write_text("<h1>situs dhewe</h1>")
    s = Server([binari], cwd, {"WEB_SAKA": str(situs),
                               "WEB_DADI": str(ilang / "bangunan-dhewe")})
    try:
        st, h, b = s.req("/")
        cek("WEB_SAKA/WEB_DADI ngalahake gawan", st == 200 and b"situs dhewe" in b,
            (st, b))
    finally:
        s.stop()


def uji_contoh_laine(td):
    cwd = td / "conto/cwd"
    cwd.mkdir(parents=True)

    proyek = td / "conto/proyek_absensi"
    shutil.copytree(ROOT / "uji/fixtures/contoh-lama/proyek_absensi", proyek,
                    ignore=shutil.ignore_patterns("keluaran"))
    binari = kompile(proyek / "utama.jowo", td / "conto/weton/absensi")
    pindhah = td / "conto/pindhah/absensi"
    pindhah.parent.mkdir(parents=True)
    shutil.move(binari, pindhah)
    r = jalan([pindhah], cwd)
    cek("proyek_absensi dipindhah", r.returncode == 0 and "Baris: 5" in r.stdout
        and (proyek / "keluaran/lembur.csv").is_file(), r.stdout + r.stderr)

    conto = td / "conto/backend/contoh"
    conto.mkdir(parents=True)
    shutil.copy(ROOT / "uji/fixtures/contoh-lama/backend_lengkap.jowo", conto)
    shutil.copytree(ROOT / "uji/fixtures/contoh-lama/statis", conto / "statis")
    binari = kompile(conto / "backend_lengkap.jowo", td / "conto/weton/backend")
    pindhah = td / "conto/pindhah/jero/backend"
    pindhah.parent.mkdir(parents=True)
    shutil.move(binari, pindhah)
    s = Server([pindhah], cwd, {"DATA_JOWO": str(td / "conto/data/catatan.json")})
    try:
        st, h, b = s.req("/statis/halo.txt")
        cek("backend statis dipindhah", st == 200 and b"Halo saka berkas statis" in b,
            (st, b))
        st, h, b = s.req("/api/salam?nama=Arin")
        cek("backend API", st == 200 and b"Arin" in b, (st, b))
    finally:
        s.stop()

    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        print("LEWATI olah_media: ffmpeg/ffprobe ora ana")
        return
    media = td / "conto/olah_media"
    shutil.copytree(ROOT / "uji/fixtures/contoh-lama/olah_media", media,
                    ignore=shutil.ignore_patterns("keluaran"))
    binari = kompile(media / "utama.jowo", td / "conto/weton/media")
    pindhah = td / "conto/pindhah/media"
    shutil.move(binari, pindhah)
    r = jalan([pindhah], cwd)
    cek("olah_media dipindhah", r.returncode == 0
        and "Gambar lan swara rampung" in r.stdout
        and (media / "keluaran/foto-cilik.png").is_file()
        and (media / "keluaran/sampul.png").is_file(), r.stdout + r.stderr)


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        uji_dhasar(td)
        uji_cache(td)
        uji_proyek(td)
        uji_web(td)
        uji_contoh_laine(td)
    print("GAWAN KABEH LULUS")


if __name__ == "__main__":
    main()
