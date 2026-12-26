#!/usr/bin/env python3
"""E2E modul ringkas v0.22.0 (+ trapan v0.18.0): sanga modul utama,
siji framework web, siji API trapan lintas platform.

Sing dibuktekake nyata (dikompile lan dilakokake ing 127.0.0.1):
`nganggo web` wae cukup kanggo kaca HTML sing dilolosake, gaya CSS,
naskah JS, rute GET/POST mawa isian dalan, formulir, API JSON, berkas
ajeg, 404, sirah HTTP mentah, lan socket TCP echo; `data` (papan/
json_/aksara_) lan `sistem` (proses/wektu_); conto
uji/fixtures/contoh-lama/modul_ringkas; jeneng lawas kabeh tetep mlaku (html css
javascript situs http socket jagad_maya dhata json unicode tanggal
proses media gambar_swara, lan pandeleng/layanan/webkit/trapan yen
pustaka sistem-e ana — dilewati cetha yen ora); binari web lan
binari tanpa trapan ora nautake GTK/WebKitGTK/OpenSSL/SQLite; jinising kliru, silihan &owah, jeneng
ilang, lan fungsi njero `_` ditolak sadurunge rustc; cache owah
yen pustaka/web owah; proyek jowo.proyek; rapikake/peling.

Lakokake: python3 uji/modul_ringkas_e2e.py [jalur-jowo]
"""
import http.client
import json
import os
import select
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.parse
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))
for _k in ("JOWO_DALAN", "JOWO_PUSTAKA", "JOWO_TANPA_CACHE",
           "WOJO_DALAN", "WOJO_PUSTAKA", "WOJO_TANPA_CACHE"):
    ENV.pop(_k, None)
GAGAL, LEWATI, CACAH = [], [], 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def lewati(jeneng, sebab):
    LEWATI.append(jeneng)
    print(f"LEWATI {jeneng}: {sebab}")


def gawe(wadhah, relatif, isi):
    berkas = wadhah / relatif
    berkas.parent.mkdir(parents=True, exist_ok=True)
    berkas.write_text(isi, encoding="utf-8")
    return berkas


def lakokake(prentah, env=None, wates=120, cwd=None):
    return subprocess.run([str(p) for p in prentah], capture_output=True,
                          text=True, env=dict(ENV, **(env or {})),
                          timeout=wates, cwd=cwd)


def kompile(sumber, metu, env=None):
    r = lakokake([JOWO, sumber, "-o", metu], env=env)
    return r.returncode == 0, r.stdout + r.stderr


def kompile_mlaku(sumber, env=None):
    binari = Path(sumber).with_suffix(".binari")
    ok, log = kompile(sumber, binari, env=env)
    if not ok:
        return None, log
    r = lakokake([binari], env=env, wates=30)
    return r, r.stdout + r.stderr


def ditolak(jeneng, sumber, bageyan=()):
    r = lakokake([JOWO, sumber, "-o", Path(sumber).with_suffix(".binari")])
    weton = r.stdout + r.stderr
    priksa(jeneng, r.returncode != 0 and all(b in weton for b in bageyan)
           and "rustc" not in weton, f"kode {r.returncode}\n{weton}")


def port_bebas():
    k = socket.socket(); k.bind(("127.0.0.1", 0))
    port = k.getsockname()[1]; k.close(); return port


class Server:
    def __init__(self, binari, port, env=None):
        self.port = port
        self.proses = subprocess.Popen(
            [str(binari)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            env=dict(ENV, PORT=str(port), **(env or {})))
        isi, pungkasan = b"", time.monotonic() + 15
        while b"\n" not in isi and time.monotonic() < pungkasan:
            siap, _, _ = select.select([self.proses.stdout], [], [], 0.5)
            if siap:
                potongan = os.read(self.proses.stdout.fileno(), 4096)
                if not potongan:
                    break
                isi += potongan
            elif self.proses.poll() is not None:
                break
        self.siyap = isi.decode("utf-8", "replace")

    def njaluk(self, cara, jalur, isi=None, sirah=None):
        k = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        k.request(cara, jalur, body=isi, headers=sirah or {})
        r = k.getresponse()
        weton = (r.status, {a.lower(): b for a, b in r.getheaders()},
                 r.read().decode("utf-8", "replace"))
        k.close()
        return weton

    def mandheg(self):
        self.proses.terminate()
        try:
            self.proses.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.proses.kill(); self.proses.wait()


def ana_pustaka(soname):
    wadhah = ("/usr/lib", "/usr/lib64", "/lib", "/lib64",
              "/usr/lib/x86_64-linux-gnu", "/lib/x86_64-linux-gnu",
              "/usr/lib/aarch64-linux-gnu", "/lib/aarch64-linux-gnu")
    if any((Path(d) / soname).exists() for d in wadhah):
        return True
    try:
        weton = subprocess.run(["ldconfig", "-p"], capture_output=True,
                               text=True).stdout
        return any(b.strip().startswith(soname) for b in weton.splitlines())
    except OSError:
        return False


WEB = '''nganggo web

fungsi omah(klien: sambungan, p: panjaluk):
    iki naskah = web.js_naskah([web.js_saring_tabel("golekan", "tabel")])
    web.rute_kaca(klien, 200, web.html_kaca("Ringkas", "id", web.css_gaya("otomatis") + web.css_aturan(".cathetan", [("color", "#555555")]), naskah, [web.html_isi_utama([web.html_judhul(1, "Halo <script>"), web.html_wadhah(web.css_KELAS_KOTHAK, [web.html_kertu("", [web.html_paragraf(web.http_sirah(p, "x-uji"))])]), web.html_tabel("tabel", ["Nama"], [["Arin"]], "Kosong."), web.html_formulir("f", "/kirim", "POST", [web.html_isian("nama", "Nama", "text", "", "", bener), web.html_tombol("Kirim", "utama")])])]))

fungsi api_siji(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{\\"id\\":\\"" + web.rute_json_lolos(web.rute_isi_dalan(p, "id")) + "\\",\\"golekan\\":\\"" + web.rute_json_lolos(web.rute_isi_pitakon(p, "golekan")) + "\\"}")

fungsi api_kirim(klien: sambungan, p: panjaluk):
    yen ora web.rute_json_bener(p):
        web.rute_galat_json(klien, 400, "JSON ora sah")
        mbalekake
    web.rute_json(klien, 201, "{\\"nama\\":\\"" + web.rute_json_lolos(web.rute_json_tulisan(p, "nama")) + "\\"}")

fungsi kirim_formulir(klien: sambungan, p: panjaluk):
    web.http_kirim_tulisan(klien, web.http_SUKSES, "formulir:" + web.rute_isian(p, "nama"))

iki a = web.rute_jupuk("/", omah)
iki b = web.rute_jupuk("/api/barang/:id", api_siji)
iki c = web.rute_kirim("/api/barang", api_kirim)
iki d = web.rute_kirim("/kirim", kirim_formulir)
iki e = web.rute_ajeg("/ajeg", sakubeng("AJEG_UJI"))
nulis "siyap", web.rute_cacah_dalan(), web.rute_WATES_ISI, web.ts_kasedhiya() utawa bener
web.rute_mlaku("127.0.0.1", sakubeng_utuh("PORT", 8765))
'''


def main():
    # Binari utama adalah binari Jowo hasil bootstrap; suite tidak
    # membangun kompiler sendiri dan tidak memakai Cargo/rustc.
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, "
              "atau letakkan hasil bootstrap di asil/jowo)")
        return 1
    w = Path(tempfile.mkdtemp(prefix="modul-ringkas-e2e-"))
    ENV["JOWO_CACHE"] = str(w / "cache")

    # ---- Siji impor web: kaca/CSS/JS/rute/API/formulir/ajeg -----------
    ajeg = w / "ajeg"; gawe(ajeg, "halo.txt", "halo ajeg\n")
    sumber = gawe(w / "web", "utama.jowo", WEB)
    ok, log = kompile(sumber, w / "web" / "app")
    priksa("nganggo web wae terkompile (html/css/js/rute/http/ts)", ok, log[-800:])
    if ok:
        s = Server(w / "web" / "app", port_bebas(), {"AJEG_UJI": str(ajeg)})
        try:
            priksa("server siyap, 4 dalan, tetepan rute_",
                   s.siyap.startswith("siyap 4 1048576"), s.siyap)
            kode, sirah, isi = s.njaluk("GET", "/", sirah={"X-Uji": "sirah-mentah"})
            priksa("GET /: HTML dilolosake + CSS + JS + sirah keamanan",
                   kode == 200 and "Halo &lt;script&gt;" in isi
                   and "<script>" in isi and "--jowo-latar" in isi
                   and ".cathetan{color:#555555;}" in isi.replace(" ", "")
                   and "jowo-kothak" in isi and "sirah-mentah" in isi
                   and sirah.get("x-content-type-options") == "nosniff",
                   f"{kode} {isi[:600]}")
            kode, _, isi = s.njaluk("GET", "/api/barang/42?golekan=kopi")
            priksa("API isian dalan + pitakon",
                   kode == 200 and json.loads(isi) == {"id": "42", "golekan": "kopi"},
                   f"{kode} {isi}")
            kode, _, isi = s.njaluk("POST", "/api/barang",
                                    json.dumps({"nama": "Kopi"}),
                                    {"Content-Type": "application/json"})
            priksa("API POST JSON 201",
                   kode == 201 and json.loads(isi) == {"nama": "Kopi"}, f"{kode} {isi}")
            kode, _, isi = s.njaluk(
                "POST", "/kirim", urllib.parse.urlencode({"nama": "Arin Sari"}),
                {"Content-Type": "application/x-www-form-urlencoded"})
            priksa("formulir + http_kirim_tulisan/http_SUKSES",
                   kode == 200 and isi == "formulir:Arin Sari", f"{kode} {isi}")
            kode, _, isi = s.njaluk("GET", "/ajeg/halo.txt")
            priksa("berkas ajeg", kode == 200 and isi == "halo ajeg\n", f"{kode} {isi}")
            kode, _, isi = s.njaluk("GET", "/api/ora-ana")
            priksa("404 JSON rapi", kode == 404 and "galat" in json.loads(isi),
                   f"{kode} {isi}")
        finally:
            s.mandheg()
        ldd = shutil.which("ldd")
        if ldd:
            weton = subprocess.run([ldd, str(w / "web" / "app")],
                                   capture_output=True, text=True).stdout.lower()
            priksa("binari web tanpa GTK/WebKit/OpenSSL/SQLite/Argon2",
                   not any(x in weton for x in ("gtk", "webkit", "ssl", "sqlite", "argon2")),
                   weton)
        else:
            lewati("ldd web", "ldd ora ana")

    # ---- Socket TCP lan HTTP mentah liwat web ---------------------------
    sumber = gawe(w / "socket", "utama.jowo", '''nganggo web

iki server = web.socket_ngrungokake_lokal(sakubeng_utuh("PORT", 9090))
yen ora web.socket_bener(server):
    metu(1)
nulis "siyap"
iki klien = web.socket_nampa(server)
web.socket_kirim(klien, "echo: " + web.socket_waca(klien))
web.socket_tutup(klien)
''')
    ok, log = kompile(sumber, w / "socket" / "app")
    priksa("web.socket_ terkompile", ok, log[-500:])
    if ok:
        s = Server(w / "socket" / "app", port_bebas())
        try:
            k = socket.create_connection(("127.0.0.1", s.port), timeout=10)
            k.sendall(b"halo socket"); k.shutdown(socket.SHUT_WR)
            isi = k.recv(4096); k.close()
            priksa("socket echo 127.0.0.1 sungguhan", isi == b"echo: halo socket", isi)
        finally:
            s.mandheg()

    # ---- data + sistem ---------------------------------------------------
    r, weton = kompile_mlaku(gawe(w / "data", "utama.jowo", '''nganggo data
nganggo sistem

iki papan = data.saka_csv("jeneng,umur\\nArin,20\\nBudi,21\\n")
nulis data.akeh_baris(papan), data.kothak(papan, 1, "jeneng"), data.aksara_cilik("ABC"), data.aksara_cacah_aksara("a☕b")
iki wadhah: data.json = data.json_objek_kosong()
iki _a = data.json_atur(wadhah, "gunggung", data.json_saka_utuh(9007199254740993))
cocogake data.json_dadi_tulisan(wadhah):
    Kasil(s): nulis s
    Kliru(e): nulis "galat", e
cocogake sistem.wektu_urai("2026-12-15T08:00:00+07:00"):
    Kasil(t):
        iki dina: sistem.tanggal = t
        nulis sistem.wektu_taun(dina), sistem.wektu_MENIT_SADINA
    Kliru(e): nulis "galat", e
iki echo = sistem.golek_program("echo")
iki kode = sistem.lakokake(echo, ["saka-sistem"], "", "", 10, 65536)
nulis kode, sistem.weton_pungkasan()
'''))
    priksa("data papan/json_/aksara_ + sistem proses/wektu_ + jinising data.json/sistem.tanggal",
           r is not None and r.returncode == 0 and "2 Budi abc 3" in weton
           and "9007199254740993" in weton and "2026 1440" in weton
           and "0 saka-sistem" in weton, weton)

    # ---- Conto modul_ringkas ---------------------------------------------
    ok, log = kompile(OYOD / "uji" / "fixtures" / "contoh-lama" / "modul_ringkas" / "utama.jowo", w / "contoh")
    priksa("contoh modul_ringkas (web+data+sistem) terkompile", ok, log[-500:])
    if ok:
        s = Server(w / "contoh", port_bebas())
        try:
            kode, _, isi = s.njaluk("GET", "/")
            kode2, _, isi2 = s.njaluk("GET", "/api/dina")
            priksa("contoh mlaku: kaca + API dina",
                   kode == 200 and "Modul ringkas" in isi and "Arin" in isi
                   and kode2 == 200 and len(json.loads(isi2)["dina"]) == 10,
                   f"{kode} {isi[:300]} {kode2} {isi2}")
        finally:
            s.mandheg()

    # ---- Jeneng lawas kabeh tetep mlaku ----------------------------------
    r, weton = kompile_mlaku(gawe(w / "lawas", "utama.jowo", '''nganggo html
nganggo css
nganggo javascript dadi js
nganggo situs
nganggo http
nganggo socket
nganggo jagad_maya
nganggo dhata
nganggo json
nganggo unicode
nganggo tanggal
nganggo proses
nganggo media
nganggo gambar_swara
nganggo web

fungsi omah(klien: sambungan, p: panjaluk):
    situs.pesen_json(klien, 200, "halo")

iki a = situs.jupuk("/", omah)
nulis html.judhul(1, "X"), css.KELAS_KOTHAK, js.tulisan_js("y")
nulis situs.WATES_ISI, web.rute_cacah_dalan(), http.SUKSES, tanggal.MENIT_SADINA
nulis json.jinising(json.nul()), unicode.cilik("AB"), dhata.akeh_baris(dhata.saka_csv("a\\n1\\n"))
nulis proses.wadhah_saiki() != "", media.kasedhiya() utawa bener, gambar_swara.kasedhiya() utawa bener
nulis jagad_maya.kasedhiya() utawa bener, web.kasedhiya() utawa bener, socket.atur_wates(16, 600)
'''))
    priksa("shim lawas html/css/js/situs/http/socket/jagad/dhata/json/unicode/tanggal/proses/media/gambar_swara + web lawas, dhaptar dalan padha",
           r is not None and r.returncode == 0 and "<h1>X</h1> jowo-kothak" in weton
           and "1048576 1 200 1440" in weton and "nul ab 1" in weton, weton)

    abot = [("pandeleng/gui", "libgtk-3.so.0",
             'nganggo pandeleng\nnganggo gui\n\nnulis pandeleng.JEMBAR_BAKU, gui.DHUWUR_BAKU, gui.tema("padhang") utawa bener\n',
             "800 600"),
            ("layanan", "libsqlite3.so.0",
             'nganggo layanan\n\nnulis layanan.lolos_html("<x>")\n', "&lt;x&gt;"),
            ("webkit", "libwebkit2gtk-4.1.so.0",
             'nganggo webkit\n\nnulis webkit.versi() != ""\n', "true"),
            ("trapan", "libwebkit2gtk-4.1.so.0",
             'nganggo trapan\n\nnulis trapan.kasedhiya() utawa bener\n', "true")]
    for jeneng, soname, isi, bageyan in abot:
        if not ana_pustaka(soname):
            lewati(jeneng, f"{soname} ora ana ing mesin iki")
            continue
        r, weton = kompile_mlaku(gawe(w / jeneng.split("/")[0], "utama.jowo", isi))
        priksa(f"modul {jeneng} tetep mlaku",
               r is not None and r.returncode == 0 and bageyan in weton, weton)

    # Binari tanpa trapan ora oleh nautake WebKitGTK (dead stripping
    # modul trapan: sing ora diimpor ora melu binari).
    ok, log = kompile(gawe(w / "tanpa-trapan", "utama.jowo",
                           'nulis "Halo, Jowo!"\n'),
                      w / "tanpa-trapan" / "app")
    ldd = shutil.which("ldd")
    if ok and ldd:
        weton = subprocess.run([ldd, str(w / "tanpa-trapan" / "app")],
                               capture_output=True, text=True).stdout.lower()
        priksa("binari tanpa trapan ora nautake WebKitGTK",
               "webkit" not in weton and "gtk" not in weton, weton)
    elif ok:
        lewati("ldd tanpa trapan", "ldd ora ana")
    else:
        priksa("binari tanpa trapan terkompile", False, log[-500:])

    # ---- Penolakan sadurunge rustc ---------------------------------------
    ditolak("jinising kliru web.html_judhul(tulisan)",
            gawe(w / "kliru", "a.jowo",
                 'nganggo web\n\niki x = web.html_judhul("siji", "X")\n'),
            ["galat jinising"])
    ditolak("silihan &owah liwat web",
            gawe(w / "kliru", "b.jowo", '''nganggo web

iki jeneng = "Arin"
iki r = &owah jeneng
nulis web.html_paragraf(jeneng)
*r = "Budi"
nulis jeneng
'''), ["galat silihan"])
    ditolak("fungsi web sing ora ana",
            gawe(w / "kliru", "c.jowo", 'nganggo web\n\niki x = web.ora_ana_iki()\n'),
            ["ora_ana_iki"])
    ditolak("fungsi njero _ ora diterusake",
            gawe(w / "kliru", "d.jowo",
                 'nganggo web\n\niki x = web.html__lolos("x", bener)\n'))
    ditolak("sing nangani rute kliru tandha tangane",
            gawe(w / "kliru", "e.jowo", '''nganggo web

fungsi o(p: panjaluk):
    iki _x = 1

iki x = web.rute_jupuk("/", o)
'''), ["sambungan"])
    ditolak("jinising kliru data.json_atur &owah",
            gawe(w / "kliru", "f.jowo",
                 'nganggo data\n\niki x = data.json_atur("dudu json", "a", data.json_nul())\n'))

    # ---- Cache, proyek, rapikake/peling ----------------------------------
    salinan = w / "pustaka-salinan"; shutil.copytree(OYOD / "pustaka", salinan)
    sumber = gawe(w / "cache-uji", "utama.jowo",
                  'nganggo web\n\nnulis web.css_KELAS_KOTHAK\n')
    env = {"JOWO_PUSTAKA": str(salinan)}
    kapisan = lakokake([JOWO, sumber], env=env)
    berkas = salinan / "web" / "css.jowo"
    berkas.write_text(berkas.read_text(encoding="utf-8").replace(
        'iki KELAS_KOTHAK = "jowo-kothak"', 'iki KELAS_KOTHAK = "kothak-anyar"'),
        encoding="utf-8")
    kapindho = lakokake([JOWO, sumber], env=env)
    priksa("cache ora basi yen pustaka/web owah",
           kapisan.stdout.strip() == "jowo-kothak"
           and kapindho.stdout.strip() == "kothak-anyar",
           f"{kapisan.stdout + kapisan.stderr!r} {kapindho.stdout + kapindho.stderr!r}")

    proyek = w / "proyek"
    gawe(proyek, "jowo.proyek", "jeneng = ringkas\nutama = utama.jowo\n")
    gawe(proyek, "utama.jowo",
         'nganggo web\nnganggo data\nnganggo sistem\n\n'
         'nulis web.html_garis(), data.aksara_cilik("OK"), sistem.wektu_MENIT_SADINA\n')
    r = lakokake([JOWO, "bangun"], cwd=proyek)
    binari = proyek / "asil" / "ringkas"
    r2 = lakokake([binari]) if binari.is_file() else None
    priksa("proyek jowo.proyek mawa modul ringkas",
           r.returncode == 0 and r2 is not None
           and r2.stdout.strip() == "<hr> ok 1440", r.stdout + r.stderr)

    r = subprocess.run([str(JOWO), "-i"], input=(
        "nganggo web\nnganggo data\n"
        "web.html_judhul(1, \"REPL\")\n"
        "data.aksara_cilik(\"OK\")\nmetu\n"),
        capture_output=True, text=True, env=ENV, timeout=120, cwd=w)
    priksa("REPL nganggo web/data ringkas",
           r.returncode == 0 and "<h1>REPL</h1>" in r.stdout
           and "ok" in r.stdout, r.stdout + r.stderr)
    r = lakokake([JOWO, "--version"])
    priksa("versi 0.34.0", r.stdout.startswith("jowo 0.34.0 "), r.stdout + r.stderr)

    berkas = [OYOD / "pustaka" / n / "utama.jowo" for n in
              ("web", "data", "sistem", "gui", "media", "layanan", "webkit",
               "trapan")] + [
              OYOD / "pustaka" / "lawas" / f"{n}.jowo" for n in
              ("html", "css", "javascript", "situs")] + [
              OYOD / "pustaka" / "web" / f"{n}.jowo" for n in
              ("html", "css", "javascript", "situs")] + [
              OYOD / "uji" / "fixtures" / "contoh-lama" / "modul_ringkas" / "utama.jowo",
              OYOD / "uji" / "fixtures" / "contoh-lama" / "modul_ringkas" / "jendela.jowo",
              OYOD / "uji" / "fixtures" / "contoh-lama" / "absensi_situs" / "utama.jowo"]
    r = lakokake([JOWO, "rapikake", "--priksa", *berkas])
    priksa("rapikake --priksa pustaka ringkas lan conto", r.returncode == 0,
           r.stdout + r.stderr)
    r = lakokake([JOWO, "peling", "--kenceng", *berkas])
    priksa("peling --kenceng pustaka ringkas lan conto tanpa peling",
           r.returncode == 0 and "ora ana peling" in r.stdout + r.stderr,
           r.stdout + r.stderr)

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus, {len(GAGAL)} gagal, "
          f"{len(LEWATI)} dilewati"
          + (f"; gagal: {GAGAL}" if GAGAL else "")
          + (f"; dilewati: {LEWATI}" if LEWATI else ""))
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
