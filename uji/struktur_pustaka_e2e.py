#!/usr/bin/env python3
"""E2E struktur pustaka Jowo v0.2.0 (paket wiwit Wojo v0.1.3/v0.1.4) (paket v0.1.3 + njero/komponen/webview2): paket pustaka.

Yang dibuktikan tanpa pustaka sistem (Hansip dan kompile
backend asli, jadi gui/layanan/webkit tidak butuh
GTK/OpenSSL/WebKit di mesin ini):
pohon persis 49 berkas .jowo (9 paket utama kalebu webview2 tahap 2
lan trapan v0.18.0,
4 berkas paket web, gui/komponen.jowo, data/papan.jowo,
data/asli.jowo lan sistem/asli.jowo Tahap 3A, media/asli.jowo Tahap 3B,
14 jeneng lawas ing lawas/,
ora ana .jowo datar, ora ana wadhah njero/),
kabeh 9+14 jeneng baku ketemu mawa simbol sing dikenal, utama+lawas
bebarengan (web+html+css+javascript+situs+http, data+json+unicode,
sistem+tanggal) dikompile dan dijalankan backend asli, alias,
berkas lokal web.jowo + web/utama.jowo sing ora nimpa baku lan ora
rancu, salinan JOWO_PUSTAKA sing pancen dienggo, berkas ilang sing
nyebut dalan anyar (gui/utama.jowo, gui/komponen.jowo, web/css.jowo,
lawas/json.jowo),
instalasi datar lawas sing gagal cetha tanpa fallback, `_gui` saka
pangguna ditolak, lan rapikake/peling kabeh 49 berkas. Deklarasi njero/komponen/nautake
GTK dhewe urusane uji/njero_e2e.py, loader lan runtime webview2
urusane uji/webview2_e2e.py.

Wakil keluaran CSS baseline Jowo v0.2.0 (web dan shim)
dikompile backend asli dan dijalankan; baseline lengkapnya
urusan uji/cache_css_e2e.py.

Lakokake: python3 uji/struktur_pustaka_e2e.py [jalur-jowo]
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))
for _k in ("JOWO_DALAN", "JOWO_PUSTAKA", "JOWO_TANPA_CACHE",
           "WOJO_DALAN", "WOJO_PUSTAKA", "WOJO_TANPA_CACHE"):
    ENV.pop(_k, None)
GAGAL, LEWATI, CACAH = [], [], 0

UTAMA = ("web", "gui", "data", "sistem", "media", "layanan", "webkit", "webview2", "trapan")
LAWAS = ("html", "css", "javascript", "situs", "http", "socket",
         "jagad_maya", "pandeleng", "dhata", "json", "unicode",
         "proses", "tanggal", "gambar_swara")
# Simbol dikenal saben jeneng: cukup kanggo mbuktekake berkas-e
# ketemu lan isine diwaca, tanpa nglakokake pustaka sistem apa-apa.
SIMBOL = {
    "web": 'nulis web.html_garis(), web.css_KELAS_KOTHAK',
    "gui": 'nulis gui.JEMBAR_BAKU',
    "data": 'nulis data.aksara_cilik("OK")',
    "sistem": 'nulis sistem.wektu_MENIT_SADINA',
    "media": 'nulis media.kasedhiya() utawa bener',
    "layanan": 'nulis layanan.lolos_html("<x>")',
    "webkit": 'nulis webkit.versi()',
    "webview2": 'nulis webview2.kasedhiya() utawa bener',
    "trapan": 'nulis trapan.kasedhiya() utawa bener',
    "html": 'nulis html.garis()',
    "css": 'nulis css.KELAS_KOTHAK',
    "javascript": 'nulis javascript.tulisan_js("y")',
    "situs": 'nulis situs.WATES_ISI',
    "http": 'nulis http.SUKSES',
    "socket": 'nulis socket.atur_wates(16, 600)',
    "jagad_maya": 'nulis jagad_maya.kasedhiya() utawa bener',
    "pandeleng": 'nulis pandeleng.JEMBAR_BAKU',
    "dhata": 'nulis dhata.akeh_baris(dhata.saka_csv("a\\n1\\n"))',
    "json": 'nulis json.jinising(json.nul())',
    "unicode": 'nulis unicode.cilik("AB")',
    "proses": 'nulis proses.wadhah_saiki() != ""',
    "tanggal": 'nulis tanggal.MENIT_SADINA',
    "gambar_swara": 'nulis gambar_swara.kasedhiya() utawa bener',
}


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


def lakokake(prentah, env=None, wates=120):
    return subprocess.run([str(p) for p in prentah], capture_output=True,
                          text=True, env=dict(ENV, **(env or {})),
                          timeout=wates)


def dalan_weton(r):
    """Weton mawa pamisah dalan dinormalake, supaya asersi dalan padha
    ing Unix lan Windows."""
    return (r.stdout + r.stderr).replace("\\", "/")


def kompile_lan_mlaku(sumber, binari, env=None):
    """Kompile backend asli lalu jalankan; kembalikan hasil jalan
    atau hasil kompile bila kompile gagal."""
    r = lakokake([JOWO, "--backend=asli", sumber, "-o", binari], env=env)
    if r.returncode != 0:
        return r
    return lakokake([binari], env=env)


def main():
    # Binari utama adalah binari Jowo hasil bootstrap; suite tidak
    # membangun kompiler sendiri dan tidak memakai Cargo/rustc.
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, "
              "atau letakkan hasil bootstrap di asil/jowo)")
        return 1
    w = Path(tempfile.mkdtemp(prefix="struktur-pustaka-e2e-"))
    ENV["JOWO_CACHE"] = str(w / "cache")

    # ---- Pohon persis ----------------------------------------------------
    oyod = OYOD / "pustaka"
    pohon = sorted(str(x.relative_to(oyod)).replace(os.sep, "/")
                   for x in oyod.rglob("*.jowo"))
    dikarepake = sorted(
        [f"{n}/utama.jowo" for n in UTAMA]
        + [f"web/{n}.jowo" for n in ("html", "css", "javascript", "situs")]
        + ["gui/komponen.jowo", "data/papan.jowo",
           "data/asli.jowo", "sistem/asli.jowo", "media/asli.jowo",
           "web/asli.jowo", "web/ts_asli.jowo",
           "layanan/asli.jowo", "layanan/db_asli.jowo",
           "layanan/sesi_asli.jowo", "layanan/net_asli.jowo",
           "gui/asli.jowo", "gui/asli_windows.jowo",
           "webkit/asli.jowo", "webview2/asli.jowo",
           # v0.24.0-v0.27.0: laras, skrip, async inti/layanan.
           "laras/utama.jowo", "skrip/utama.jowo", "skrip/host.jowo",
           "intine/asli.jowo", "layanan/async.jowo",
           "layanan/bersama_asli.jowo", "web/cithakan.jowo"]
        + [f"lawas/{n}.jowo" for n in LAWAS])
    priksa("pohon persis 49 .jowo (9 utama + laras/skrip + 4 web + cithakan + komponen + papan + asli + 14 lawas)",
           pohon == dikarepake and len(pohon) == 49,
           f"ana {pohon}\ndikarepake {dikarepake}")
    priksa("ora ana .jowo datar, ora ana njero/, README ana",
           not list(oyod.glob("*.jowo"))
           and not (oyod / "njero").exists()
           and (oyod / "README.md").is_file())

    # ---- Kabeh jeneng ketemu ---------------------------------------------
    for jeneng in UTAMA + LAWAS:
        sumber = gawe(w / "jeneng", f"{jeneng}_uji.jowo",
                      f"nganggo {jeneng}\n\n{SIMBOL[jeneng]}\n")
        r = lakokake([JOWO, "hansip", sumber])
        priksa(f"hansip nganggo {jeneng} mawa simbol dikenal",
               r.returncode == 0 and "Hansip: aman" in r.stdout,
               r.stdout + r.stderr)

    # ---- Utama + lawas bebarengan, tanpa fungsi ganda -----------------
    # Berkas sing padha (web/html.jowo lsp., lawas/json.jowo) ditekani
    # saka loro dalan; dedupe dalan kanonik kudu njaga siji salinan.
    kasus = [
        ("web+html+css+javascript+situs+http", '''nganggo web
nganggo html
nganggo css
nganggo javascript dadi js
nganggo situs
nganggo http

nulis web.html_garis(), html.garis(), web.css_gaya("padhang") == css.gaya("padhang"), js.tulisan_js("y"), web.js_tulisan_js("y"), situs.WATES_ISI, web.rute_WATES_ISI, http.SUKSES, web.http_SUKSES
''', ("garis", "gaya", "tulisan_js", "kaca_galat", "ngrungokake_lokal")),
        ("data+json+unicode", '''nganggo data
nganggo json
nganggo unicode

nulis data.json_jinising(data.json_nul()), json.jinising(json.nul()), data.aksara_cilik("AB"), unicode.cilik("AB"), unicode.kosong(""), data.aksara_kosong("")
''', ("tulisan_kosong", "kosong")),
        # tanggal mung tetepan + extension native, ora ana fungsi
        # .jowo; sing dibuktekake ing kene loro jeneng-e urip bebarengan
        # lan weton-e tanpa fungsi modul ganda.
        ("sistem+tanggal", '''nganggo sistem
nganggo tanggal

nulis sistem.wektu_MENIT_SADINA, tanggal.MENIT_SADINA
''', ()),
    ]
    for i, (jeneng, isi, wakil) in enumerate(kasus):
        sumber = gawe(w / "bebarengan", f"kasus{i}.jowo", isi)
        r = lakokake([JOWO, "hansip", sumber])
        priksa(f"hansip {jeneng} bebarengan",
               r.returncode == 0 and "Hansip: aman" in r.stdout,
               r.stdout + r.stderr)
        # Berkas yang sama lewat dua jalur nama tidak boleh
        # dimuat ganda: kompile+jalan backend asli harus berhasil
        # dan mencetak keluaran programnya.
        r = kompile_lan_mlaku(sumber, w / "bebarengan" / f"kasus{i}-bin")
        priksa(f"backend asli {jeneng} bebarengan jalan",
               r.returncode == 0 and r.stdout.strip() != "",
               f"kode {r.returncode}\n{r.stdout}\n{r.stderr}")

    sumber = gawe(w / "bebarengan", "alias.jowo", '''nganggo web dadi w
nganggo json dadi j
nganggo gui dadi g
nganggo tanggal dadi t

nulis w.html_garis(), j.jinising(j.nul()), g.JEMBAR_BAKU, t.MENIT_SADINA
''')
    r = lakokake([JOWO, "hansip", sumber])
    priksa("alias modul utama lan lawas",
           r.returncode == 0 and "Hansip: aman" in r.stdout,
           r.stdout + r.stderr)

    # ---- Lokal ora nimpa baku, ora rancu ---------------------------------
    d = w / "lokal"
    gawe(d, "web.jowo", 'iki SAKA = "berkas lokal"\n')
    gawe(d, "web/utama.jowo", 'iki SAKA = "paket lokal"\n')
    sumber = gawe(d, "utama.jowo",
                  'nganggo web\n\nnulis web.html_garis(), web.css_KELAS_KOTHAK\n')
    r = lakokake([JOWO, "hansip", sumber])
    priksa("web.jowo + web/utama.jowo lokal ora nimpa baku, ora rancu",
           r.returncode == 0 and "Hansip: aman" in r.stdout
           and "rancu" not in (r.stdout + r.stderr),
           r.stdout + r.stderr)

    # ---- Salinan JOWO_PUSTAKA pancen dienggo -----------------------------
    salinan = w / "pustaka-salinan"
    shutil.copytree(oyod, salinan)
    berkas = salinan / "web" / "css.jowo"
    berkas.write_text(berkas.read_text(encoding="utf-8").replace(
        'iki KELAS_KOTHAK = "jowo-kothak"', 'iki KELAS_KOTHAK = "kothak-salinan"'),
        encoding="utf-8")
    sumber = gawe(w / "salinan-uji", "utama.jowo",
                  'nganggo web\nnganggo json\n\n'
                  'nulis web.css_KELAS_KOTHAK, json.jinising(json.nul())\n')
    r = kompile_lan_mlaku(sumber, w / "salinan-uji" / "app",
                          env={"JOWO_PUSTAKA": str(salinan)})
    priksa("JOWO_PUSTAKA salinan mlaku lan isine sing dienggo",
           r.returncode == 0 and "kothak-salinan" in r.stdout,
           f"kode {r.returncode}\n{r.stdout}\n{r.stderr}")

    # ---- Berkas ilang nyebut dalan anyar ---------------------------------
    ilang = [
        ("gui/utama.jowo", "gui", 'nulis gui.JEMBAR_BAKU\n',
         "berkas pustaka baku"),
        ("gui/komponen.jowo", "gui", 'nulis gui.JEMBAR_BAKU\n', "ora ketemu"),
        ("web/css.jowo", "web", 'nulis web.html_garis()\n', "ora ketemu"),
        ("lawas/json.jowo", "json", 'nulis json.jinising(json.nul())\n',
         "berkas pustaka baku"),
    ]
    for i, (relatif, jeneng, isi, tandha) in enumerate(ilang):
        salinan = w / f"pustaka-ilang-{i}"
        shutil.copytree(oyod, salinan)
        (salinan / relatif).unlink()
        sumber = gawe(w / f"ilang-{i}", "utama.jowo",
                      f"nganggo {jeneng}\n\n{isi}")
        r = lakokake([JOWO, "hansip", sumber],
                     env={"JOWO_PUSTAKA": str(salinan)})
        weton = dalan_weton(r)
        priksa(f"berkas ilang {relatif} gagal nyebut dalan anyar",
               r.returncode != 0 and relatif in weton and tandha in weton,
               weton)

    # ---- Instalasi datar lawas: gagal cetha, tanpa fallback --------------
    datar = w / "pustaka-datar"
    datar.mkdir()
    for jeneng, asal in (("gui", "gui/utama.jowo"), ("web", "web/utama.jowo"),
                         ("json", "lawas/json.jowo")):
        shutil.copy2(oyod / asal, datar / f"{jeneng}.jowo")
    for jeneng, dalan_anyar in (("gui", "gui/utama.jowo"),
                                ("json", "lawas/json.jowo")):
        sumber = gawe(w / f"datar-{jeneng}", "utama.jowo",
                      f"nganggo {jeneng}\n\n{SIMBOL[jeneng]}\n")
        r = lakokake([JOWO, "hansip", sumber],
                     env={"JOWO_PUSTAKA": str(datar)})
        weton = dalan_weton(r)
        priksa(f"instalasi datar lawas {jeneng}.jowo ditolak, nyebut {dalan_anyar}",
               r.returncode != 0 and dalan_anyar in weton and "ilang" in weton,
               weton)

    # ---- Extension njero lan rapikake/peling -----------------------------
    sumber = gawe(w / "njero", "utama.jowo", 'nganggo _gui\n\nnulis 1\n')
    r = lakokake([JOWO, "hansip", sumber])
    priksa("_gui saka pangguna ditolak",
           r.returncode != 0
           and "'_gui' iku extension njero" in (r.stdout + r.stderr),
           r.stdout + r.stderr)

    berkas = [oyod / n for n in dikarepake]
    r = lakokake([JOWO, "rapikake", "--priksa", *berkas])
    priksa("rapikake --priksa kabeh 49 berkas pustaka",
           r.returncode == 0, r.stdout + r.stderr)
    r = lakokake([JOWO, "peling", "--kenceng", *berkas])
    cacah_peling = (r.stdout + r.stderr).count("peling[")
    priksa("peling --kenceng 49 berkas: 60 peling dikenal persis",
           cacah_peling == 60,
           f"cacah={cacah_peling}\n" + r.stdout + r.stderr)

    # ---- Wakil keluaran CSS baseline ------------------------------------
    if True:
        baseline = json.loads(
            (OYOD / "uji" / "baseline_css_0_2_0.json").read_text(encoding="utf-8"))
        d = w / "css"
        sumber = gawe(d, "utama.jowo", '''nganggo web
nganggo css

iki wadhah = argumen(0)
iki a = nulis_berkas(wadhah + "/gaya_padhang", web.css_gaya("padhang"))
iki b = nulis_berkas(wadhah + "/shim_gaya_padhang", css.gaya("padhang"))
nulis "rampung"
''')
        r = lakokake([JOWO, sumber, "-o", d / "app"], wates=180)
        r2 = lakokake([d / "app", d], wates=60) if r.returncode == 0 else None
        cocog = []
        for jeneng in ("gaya_padhang", "shim_gaya_padhang"):
            berkas = d / jeneng
            bita = berkas.read_bytes() if berkas.is_file() else b""
            dikarepake_kasus = baseline["kasus"][jeneng]
            cocog.append(len(bita) == dikarepake_kasus["bita"]
                         and hashlib.sha256(bita).hexdigest()
                         == dikarepake_kasus["sha256"])
        priksa("wakil CSS web + shim bitane padha baseline v0.2.0",
               r.returncode == 0 and r2 is not None and r2.returncode == 0
               and all(cocog),
               (r.stdout + r.stderr) + (r2.stdout + r2.stderr if r2 else ""))

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus, {len(GAGAL)} gagal, "
          f"{len(LEWATI)} dilewati"
          + (f"; gagal: {GAGAL}" if GAGAL else "")
          + (f"; dilewati: {LEWATI}" if LEWATI else ""))
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
