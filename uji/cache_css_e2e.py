#!/usr/bin/env python3
"""E2E cache gaya CSS Jowo v0.2.0.

Sing dibuktekake tenan, dudu mung diwaca:

- Weton `web.css_gaya`, `web.css_gaya_warna`, `web.css_warna_bener`,
  `web.html_kaca` (kalebu gaya/naskah sing ngemot `</`), lan shim
  lawas `css`/`html` padha bita-mring-bita karo baseline Jowo v0.2.0
  ing `uji/baseline_css_0_2_0.json`. Baseline v0.1.1 tetep disimpen
  minangka sejarah cache Wojo v0.1.2, nanging weton v0.2.0 pancen
  beda kanthi disengaja: kelas/tetepan baku jowo-* / --jowo-* lan
  alias kompatibilitas wojo-*/jawa-*/jawac-* sarta
  --wojo-*/--jawa-*/--jawac-*. Berkas baseline nyimpen sumber iku,
  dawa + SHA-256 saben kasus, lan isi wutuh telung tema gaya. Kasus-e
  kalebu tema ora dikenal/kosong/Unicode/aksara gedhe/spasi/dawa,
  werna #rgb/#rrggbb sah, lan werna rusak/dawa.
- Panggilan kapisan ing proses server seger ditabrakake 64 panjaluk
  bebarengan ing 127.0.0.1 (ulir server asli, siji saben sambungan);
  kabeh kaca kudu 200 lan bitane padha baseline.
- 30.000 tema ora dikenal sing beda-beda mawa werna #rrggbb sah sing
  beda-beda ora nggedhekake cache: uji struktural (siji OnceLock awak
  gaya ing runtime, tanpa peta kunci isian) ditambah RSS puncak proses
  sing isih wajar. Cache sing ora winates saben isian bakal nyekel
  atusan MB ing kene.
- `dawa(*s)` ora nyalin tulisan maneh ing codegen (akar loop alon
  html_kaca), lan wangun dawa liyane (jembar, kolom struktur, indeks,
  asil fungsi, dhaptar/peta silihan) tetep mlaku.
- Hansip tetep: program css sing sah lolos `jowo hansip`, kode bosok
  tetep ditolak Bosok.

Ora ana pratelan wektu ing kene: angka beban iku tahap kapisah lan
mesin uji owah-owah, dadi uji regresi iki mung mriksa bener lan wates.

Lakokake: python3 uji/cache_css_e2e.py [jalur-jowo]
Mode njero `--gawe-baseline <berkas.json>` mung kanggo owahan weton
sing disengaja lan wis ditinjau (kaya rename v0.2.0); aja dilakokake
kanggo ndhelikake beda weton sing durung dingerteni sebabe.
"""
import hashlib
import http.client
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
_ARGV = sys.argv[1:]
if "--gawe-baseline" in _ARGV:
    _i = _ARGV.index("--gawe-baseline")
    _ARGV = _ARGV[:_i] + _ARGV[_i + 2:]
ARGUMEN = [a for a in _ARGV if not a.startswith("--")]
JOWO = Path(ARGUMEN[0]).resolve() if ARGUMEN else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
    or OYOD / "asil" / "jowo").resolve()
BASELINE = OYOD / "uji" / "baseline_css_0_2_0.json"
ENV = dict(os.environ, PATH=f"{Path.home()}/.cargo/bin:" + os.environ.get("PATH", ""))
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
    print(f"LEWATI {jeneng}: {sebeb}")


def literal(s):
    """Tulisan Python dadi literal tulisan Jowo siji baris."""
    return '"' + (s.replace("\\", "\\\\").replace('"', '\\"')
                  .replace("\n", "\\n").replace("\t", "\\t")) + '"'


TEMA = [
    ("padhang", "padhang"), ("peteng", "peteng"), ("otomatis", "otomatis"),
    ("kosong", ""), ("ora_dikenal", "gelap"), ("aksara_gedhe", "PETENG"),
    ("aksara_campuran", "Peteng"), ("spasi_ngarep", " peteng"),
    ("spasi_mburi", "peteng "), ("baris_baru", "otomatis\n"),
    ("tab", "\tpeteng"), ("unicode", "péteng ꦧꦱ 🌙"),
    ("dawa", "peteng" + "x" * 5000), ("kutip", 'pe"teng\\'),
]
WERNA = [
    ("rgb", "#abc"), ("rgb_gedhe", "#ABC"), ("rrggbb", "#a1B2c3"),
    ("ireng", "#000"), ("putih", "#ffffff"), ("gawan_padhang", "#175cd3"),
    ("rusak_aksara", "#12345g"), ("cendhak", "#ab"), ("papat", "#abcd"),
    ("kedawan", "#abcdef0"), ("tanpa_pager", "abcdef"), ("pager_thok", "#"),
    ("kosong", ""), ("jeneng", "merah"), ("spasi_mburi", "#abc "),
    ("spasi_ngarep", " #abc"), ("unicode", "#ééé"),
    ("baris_baru", "#12\n456"), ("dawa", "#" + "a" * 5000),
    ("injeksi", "#fff}</style><script>alert(1)</script>"),
]

# Kaca sing padha dienggo kasus baseline lan server bebarengan.
KACA_SERVER = ('web.html_kaca("Toko Jowo", "id", web.css_gaya("otomatis"), "", '
               '[web.html_isi_utama([web.html_judhul(1, "Toko Jowo"), '
               'web.html_paragraf("Kaca bergaya <b>ꦧꦱ</b> & aman.")])])')


def kasus_web():
    """(jeneng, ekspresi tulisan Jowo) kanggo program `nganggo web`."""
    k = [(f"gaya_{n}", f"web.css_gaya({literal(t)})") for n, t in TEMA]
    for tema_n, tema in (("padhang", "padhang"), ("peteng", "peteng"),
                         ("otomatis", "otomatis"), ("ora_dikenal", "gelap 🌙")):
        k += [(f"gaya_warna_{tema_n}_{n}",
               f"web.css_gaya_warna({literal(tema)}, {literal(w)})")
              for n, w in WERNA]
    k += [(f"warna_bener_{n}",
           f"bolean_tulisan(web.css_warna_bener({literal(w)}))")
          for n, w in WERNA]
    k += [
        ("kaca_otomatis", KACA_SERVER),
        ("kaca_peteng_werna",
         'web.html_kaca("Peteng", "id", web.css_gaya_warna("peteng", "#0a7"), "", [web.html_paragraf("x")])'),
        ("kaca_tanpa_gaya",
         'web.html_kaca("Kosong", "id", "", "", [web.html_paragraf("x")])'),
        # </ ing gaya lan naskah: kaping pirang-pirang, tumpang tindih,
        # ing wiwitan/pungkasan, lan jejer Unicode. Iki sing kudu tetep
        # diganti <\\/ persis kaya v0.1.1, dudu diliwati dalan cepet.
        ("kaca_gaya_nutup",
         'web.html_kaca("A", "id", "</style><script>alert(1)</script>", "", [web.html_paragraf("x")])'),
        ("kaca_naskah_nutup",
         'web.html_kaca("A", "id", web.css_gaya("padhang"), "var a=\\"</script>\\";</", [web.html_paragraf("x")])'),
        ("kaca_nutup_tumpang",
         'web.html_kaca("A", "id", "<</</a</</", "</ꦧꦱ</🌙</", [web.html_paragraf("x")])'),
        ("kaca_gaya_aturan",
         'web.html_kaca("A", "id", web.css_gaya("otomatis") + web.css_aturan(".cathetan", [("color", "#555555")]), "", [web.html_paragraf("x")])'),
        ("alamat_spasi", 'web.html_alamat_aman("/dal an/kaca siji?x=a b")'),
        ("alamat_tanpa_spasi", 'web.html_alamat_aman("https://tuladha.id/kaca")'),
        ("lolos_unicode", 'web.html_lolos("<b>ꦧꦱ & 🌙</b>")'),
        ("lolos_dawa", 'web.html_lolos(' + literal("aksara ꦧ <&> " * 400) + ')'),
    ]
    return k


def kasus_shim():
    k = [(f"shim_gaya_{n}", f"css.gaya({literal(t)})") for n, t in TEMA]
    k += [(f"shim_gaya_warna_{n}",
           f"css.gaya_warna({literal('otomatis')}, {literal(w)})")
          for n, w in WERNA]
    k += [
        ("shim_kaca",
         'html.kaca("Shim", "id", css.gaya("otomatis"), "</script>", [html.paragraf("x <y>")])'),
        ("shim_warna_bener", 'bolean_tulisan(css.warna_bener("#a1B2c3"))'),
        ("shim_kelas", 'css.KELAS_KOTHAK + " " + css.KELAS_BARIS + " " + css.KELAS_TENGAH + " " + css.KELAS_ADOH'),
    ]
    return k


def program_kasus(sirah, kasus):
    baris = [sirah, "",
             "fungsi bolean_tulisan(b: bolean) -> tulisan:",
             "    yen b:",
             '        mbalekake "bener"',
             '    mbalekake "salah"',
             "",
             'iki wadhah = argumen(0)']
    for i, (jeneng, ekspresi) in enumerate(kasus):
        baris.append(f'iki k{i} = nulis_berkas(wadhah + "/{jeneng}", {ekspresi})')
    baris.append('nulis "rampung"')
    return "\n".join(baris) + "\n"


def lakokake(prentah, wates=180, env=None):
    return subprocess.run([str(p) for p in prentah], capture_output=True,
                          text=True, env=dict(ENV, **(env or {})), timeout=wates)


def kompile(sumber, binari):
    r = lakokake([JOWO, sumber, "-o", binari])
    return r.returncode == 0, r.stdout + r.stderr


def jupuk_kasus(w):
    """Kompile lan lakokake program kasus web + shim; bali {jeneng: bita}."""
    asil = {}
    for jeneng, sirah, kasus in (
            ("web", "nganggo web", kasus_web()),
            ("shim", "nganggo css\nnganggo html", kasus_shim())):
        sumber = w / f"kasus_{jeneng}.jowo"
        sumber.write_text(program_kasus(sirah, kasus), encoding="utf-8")
        kasil, log = kompile(sumber, w / f"kasus_{jeneng}")
        if not kasil:
            raise RuntimeError(f"program kasus {jeneng} ora terkompile:\n{log}")
        weton = w / f"weton_{jeneng}"
        weton.mkdir()
        r = lakokake([w / f"kasus_{jeneng}", weton], wates=60)
        if r.returncode != 0 or "rampung" not in r.stdout:
            raise RuntimeError(f"program kasus {jeneng} gagal: {r.stdout}{r.stderr}")
        for n, _ in kasus:
            asil[n] = (weton / n).read_bytes()
    return asil


def gawe_baseline(tujuan):
    with tempfile.TemporaryDirectory() as d:
        kasus = jupuk_kasus(Path(d))
    dhata = {
        "sumber": ("Dijupuk 17 Desember 2026 saka pohon Jowo v0.2.0 "
                   "sawise rename final Wojo dadi Jowo lan alias CSS "
                   "kompatibilitas ditambahake kanthi disengaja. "
                   "Kasus-e ditemtokake uji/cache_css_e2e.py; baseline "
                   "v0.1.1 tetep sejarah lan ora diowahi."),
        "kasus": {n: {"bita": len(b), "sha256": hashlib.sha256(b).hexdigest()}
                  for n, b in sorted(kasus.items())},
        "isi_wutuh": {n: kasus[n].decode("utf-8")
                      for n in ("gaya_padhang", "gaya_peteng", "gaya_otomatis")},
    }
    Path(tujuan).write_text(json.dumps(dhata, ensure_ascii=False, indent=1) + "\n",
                            encoding="utf-8")
    print(f"baseline {len(kasus)} kasus -> {tujuan}")


def port_kosong():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def uji_server_bebarengan(w, baseline):
    port = port_kosong()
    sumber = w / "server.jowo"
    sumber.write_text(f'''nganggo web

fungsi omah(klien: sambungan, p: panjaluk):
    turu(0.3)
    web.rute_kaca(klien, 200, {KACA_SERVER})

iki a = web.rute_atur_wates(512, 1000000)
iki b = web.rute_atur_cathetan(salah)
iki c = web.rute_jupuk("/", omah)
nulis "siyap", a, b, c
web.rute_mlaku("127.0.0.1", {port})
''', encoding="utf-8")
    kasil, log = kompile(sumber, w / "server")
    priksa("server cache terkompile", kasil, log[-800:])
    if not kasil:
        return
    proses = subprocess.Popen([str(w / "server")], stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, env=ENV, text=True)
    try:
        for _ in range(100):
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                    break
            except OSError:
                if proses.poll() is not None:
                    break
                time.sleep(0.05)
        asil, galat = [], []
        wiwit = threading.Barrier(64)

        def njaluk():
            try:
                wiwit.wait(timeout=10)
                s = http.client.HTTPConnection("127.0.0.1", port, timeout=15)
                s.request("GET", "/")
                r = s.getresponse()
                asil.append((r.status, r.read()))
                s.close()
            except Exception as e:  # dicathet, dudu didhelikake
                galat.append(repr(e))

        ulir = [threading.Thread(target=njaluk) for _ in range(64)]
        for u in ulir:
            u.start()
        for u in ulir:
            u.join(timeout=20)
        karep = baseline["kasus"]["kaca_otomatis"]
        priksa("64 panggilan kapisan bebarengan: kabeh 200 tanpa galat",
               len(asil) == 64 and not galat
               and all(kode == 200 for kode, _ in asil),
               f"asil {len(asil)}, galat {galat[:3]}")
        priksa("64 kaca bebarengan bitane padha baseline v0.2.0",
               all(len(b) == karep["bita"]
                   and hashlib.sha256(b).hexdigest() == karep["sha256"]
                   for _, b in asil),
               f"dawa {sorted({len(b) for _, b in asil})}, karep {karep}")
        # Panjaluk sawise cache kebak uga persis.
        s = http.client.HTTPConnection("127.0.0.1", port, timeout=15)
        s.request("GET", "/")
        r = s.getresponse()
        b = r.read()
        s.close()
        priksa("kaca sawise cache kebak tetep padha baseline",
               r.status == 200 and hashlib.sha256(b).hexdigest() == karep["sha256"])
    finally:
        proses.terminate()
        try:
            proses.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proses.kill()
            proses.wait()


def uji_wates_cache(w, baseline):
    sumber = w / "akeh.jowo"
    sumber.write_text('''nganggo web

fungsi heksa(n: utuh) -> tulisan:
    mbalekake potong_tulisan("0123456789abcdef", n, n + 1)

fungsi werna(i: utuh) -> tulisan:
    mbalekake "#" + heksa(i / 1048576 % 16) + heksa(i / 65536 % 16) + heksa(i / 4096 % 16) + heksa(i / 256 % 16) + heksa(i / 16 % 16) + heksa(i % 16)

iki total = 0
iki i = 0
nalika i < 30000:
    total = total + dawa(web.css_gaya_warna("tema-ora-dikenal-" + dadi_tulisan(i), werna(i)))
    i = i + 1
nulis "rampung", total
turu(5.0)
''', encoding="utf-8")
    kasil, log = kompile(sumber, w / "akeh")
    priksa("program 30.000 isian beda terkompile", kasil, log[-800:])
    if not kasil:
        return
    proses = subprocess.Popen([str(w / "akeh")], stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, env=ENV, text=True)
    try:
        baris = proses.stdout.readline().strip()
        karep = 30000 * baseline["kasus"]["gaya_padhang"]["bita"]
        priksa("30.000 tema/werna beda: dawa weton tetep persis",
               baris == f"rampung {karep}", f"{baris!r}, karep rampung {karep}")
        kahanan = Path(f"/proc/{proses.pid}/status")
        if kahanan.is_file():
            cocog = re.search(r"VmHWM:\s+(\d+) kB", kahanan.read_text())
            rss = int(cocog.group(1)) / 1024 if cocog else 0
            # Cache saben isian tanpa wates: 30.000 x watara 5 KB gaya
            # wutuh iku atusan MB. Wates ing kene adoh ing ndhuwur proses
            # biyasa, adoh ing ngisor kuwi.
            priksa(f"RSS puncak wajar sawise 30.000 isian ({rss:.1f} MiB < 64 MiB)",
                   0 < rss < 64, f"VmHWM {rss} MiB")
        else:
            lewati("RSS puncak cache", "/proc ora ana ing mesin iki")
    finally:
        proses.terminate()
        proses.wait(timeout=5)

    # Pemeriksaan struktural membaca sumber Jowo badan asli web:
    # cache awak gaya adalah satu simpanan bersama, bukan peta
    # per isian yang tumbuh tanpa batas.
    runtime = (OYOD / "pustaka" / "web" / "asli.jowo").read_text(encoding="utf-8")
    css = (OYOD / "pustaka" / "web" / "css.jowo").read_text(encoding="utf-8")
    priksa("struktural: cache awak gaya siji simpanan ing sumber Jowo",
           "awak_gaya" in runtime and "simpen_awak_gaya" in runtime,
           "simbol cache awak gaya ora ketemu ing pustaka/web/asli.jowo")
    priksa("struktural: css.jowo mung ngimpor extension _css kanggo awak gaya",
           "nganggo _css" in css and "_css.awak_gaya()" in css
           and "_css.simpen_awak_gaya(" in css)


def uji_dawa_lan_hansip(w):
    sumber = w / "dawa.jowo"
    sumber.write_text('''nganggo web

wadah simpenan: tulisan = "jembar-ꦧ"

wangun Wadhah:
    isi: tulisan
    dhaptar: dhaptar<tulisan>

fungsi gawe() -> tulisan:
    mbalekake "asil-fungsi"

fungsi dawa_silihan(s: &tulisan, d: &dhaptar<tulisan>) -> utuh:
    mbalekake dawa(*s) + dawa(*d) + dawa(s)

iki x = Wadhah { isi: "kolom", dhaptar: ["a", "bb"] }
iki peta: peta<tulisan, tulisan> = {"a": "siji"}
nulis dawa_silihan("ꦧꦱ", ["a", "b", "c"]), dawa(x.isi), dawa(x.dhaptar), dawa(x.dhaptar[1]), dawa(gawe()), dawa(simpenan), dawa(peta), dawa(web.css_gaya("peteng"))
''', encoding="utf-8")
    kasil, log = kompile(sumber, w / "dawa")
    priksa("wangun dawa kabeh terkompile", kasil, log[-800:])
    if kasil:
        r = lakokake([w / "dawa"], wates=30)
        # ꦧꦱ = 6 bita: 6+3+6=15; kolom 5; dhaptar 2; "bb" 2;
        # asil-fungsi 14; jembar- + ꦧ(3) = 10; peta 1.
        priksa("wangun dawa kabeh bener",
               r.stdout.split()[:7] == ["15", "5", "2", "2", "14", "10", "1"],
               r.stdout + r.stderr)
    # Flag lama --rust adalah galat migrasi v0.34.0.
    r = lakokake([JOWO, "--rust", sumber], wates=60)
    priksa("--rust galat migrasi",
           r.returncode != 0
           and "sudah dihapus pada Jowo v0.34.0" in r.stdout + r.stderr,
           (r.stdout + r.stderr)[-800:])

    r = lakokake([JOWO, "hansip", sumber], wates=60)
    priksa("Hansip: program web/css sing sah lolos",
           r.returncode == 0 and "Hansip: aman" in r.stdout, r.stdout + r.stderr)
    bosok = w / "bosok.jowo"
    bosok.write_text('nganggo web\n\niki x: utuh = web.css_gaya("peteng")\n',
                     encoding="utf-8")
    r = lakokake([JOWO, "hansip", bosok], wates=60)
    priksa("Hansip: jinising kliru tetep Bosok",
           r.returncode != 0 and r.stderr.startswith("Bosok! Kode mu bosok!"),
           r.stdout + r.stderr)
    # Extension njero ora oleh diimpor pangguna: cache ora bisa diracuni
    # saka kode njaba pustaka baku.
    racun = w / "racun.jowo"
    racun.write_text('nganggo _css\n\nnulis _css.awak_gaya()\n', encoding="utf-8")
    r = lakokake([JOWO, "hansip", racun], wates=60)
    priksa("extension _css ditolak kanggo kode pangguna",
           r.returncode != 0 and "extension njero" in (r.stdout + r.stderr),
           r.stdout + r.stderr)


def main():
    if "--gawe-baseline" in sys.argv:
        gawe_baseline(sys.argv[sys.argv.index("--gawe-baseline") + 1])
        return 0
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as d:
        w = Path(d)
        kasus = jupuk_kasus(w)
        priksa("dhaptar kasus padha baseline",
               set(kasus) == set(baseline["kasus"]),
               f"beda {sorted(set(kasus) ^ set(baseline['kasus']))}")
        for jeneng in sorted(baseline["kasus"]):
            karep, b = baseline["kasus"][jeneng], kasus.get(jeneng, b"")
            priksa(f"bita v0.2.0: {jeneng}",
                   len(b) == karep["bita"]
                   and hashlib.sha256(b).hexdigest() == karep["sha256"],
                   f"dawa {len(b)}/{karep['bita']}, "
                   f"sha256 {hashlib.sha256(b).hexdigest()}/{karep['sha256']}")
        for jeneng, isi in sorted(baseline["isi_wutuh"].items()):
            priksa(f"isi wutuh v0.2.0: {jeneng}",
                   kasus.get(jeneng) == isi.encode("utf-8"))
        gaya = kasus.get("gaya_padhang", b"").decode("utf-8", "replace")
        priksa("css baku jowo-* lan alias kelas wojo/jawa/jawac ana",
               ":is(.jowo-kertu,.wojo-kertu,.jawa-kertu,.jawac-kertu)" in gaya
               and ":is(.jowo-tombol-utama,.wojo-tombol-utama,"
                   ".jawa-tombol-utama,.jawac-tombol-utama)" in gaya
               and kasus.get("shim_kelas") == b"jowo-kothak jowo-baris jowo-tengah jowo-adoh",
               gaya[:800])
        priksa("tetepan baku --jowo-* lan alias --wojo/--jawa/--jawac ana",
               "--jowo-utama:#175cd3;" in gaya
               and "--wojo-utama:var(--jowo-utama);" in gaya
               and "--jawa-utama:var(--jowo-utama);" in gaya
               and "--jawac-utama:var(--jowo-utama);" in gaya,
               gaya[:800])
        uji_server_bebarengan(w, baseline)
        uji_wates_cache(w, baseline)
        uji_dawa_lan_hansip(w)
    print(f"\ncache_css: {CACAH - len(GAGAL)}/{CACAH} lulus, "
          f"{len(LEWATI)} dilewati")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
