#!/usr/bin/env python3
"""E2E rename Jowo v0.2.0 (saka Wojo v0.1.x, sadurunge Jawascript).

Slogan: "Jowo, ditempa kaya wojo". Sing dipriksa: versi/banner/REPL
Jowo, layang .jowo mlaku, layang .jawa lawas DITOLAK kanthi pesen
migrasi ing kabeh dalan (CLI langsung, -o, rapikake, peling, impor
kutip, modul jeneng polos sing mung ana .jawa-ne, utama .jawa ing
jowo.proyek, uji/ sing mung .jawa), berkas proyek lawas
wojo.proyek/jawa.proyek/jawac.proyek ditolak cetha (ora diwaca
meneng-meneng; jowo.proyek sing ana menang), modul lokal + paket
utama.jowo + JOWO_DALAN lan fallback WOJO_DALAN/WOJO_CACHE,
proyek anyar/bangun/uji/lakokake nganggo jowo.proyek, cache ing
~/.cache/jowo lan --resikake-cache uga ngresiki cache lawas
~/.cache/wojo, kode linter J001-J010, ikon Jowo liwat --ikon
(X-Jowo-Digawe ing .desktop) + aset desktop/MIME Jowo, API
gui.warnani_jowo (warnani_wojo ditolak), kelas CSS jowo-* kanthi
alias runtime wojo-*/jawa-*/jawac-* (web dilakokake tenan, native
dipriksa sumber-e amarga butuh jendela), pustaka kabeh .jowo lan
ora ana berkas .jawa ing pohon proyek, ora ana merek aktif Wojo ing
permukaan rilis kajaba sejarah/kompatibilitas sing dilabeli, lan
piranti/migrasi-jowo.py wutuh: .jawa->.jowo, proyek lawas
(wojo/jawa/jawac)->jowo.proyek, impor kutip, env dikenal
JAWA_*/WOJO_*/BROWSER_*/bentuk *_WOJO dadi JOWO, warnani lawas dadi
warnani_jowo, berkas .jowo/jowo.proyek sing wis ana dianyari ing
panggonan, tulisan/komentar/CSS/env ora dikenal ora disentuh, ora
nimpa (siji tabrakan/symlink/bukan UTF-8 nolak kabeh tanpa nulis),
--dry-run, berkas lawas disimpen gawan lan --hapus-lama, mlaku
kapindho ora nimpa asil kapisan, banjur asil migrasi dilakokake
sungguhan.

Editor lan hex editor dikompile lan diuji jendelane ing
uji/editor_e2e.py lan uji/hex_editor_e2e.py, dudu ing kene maneh.
Iki uji VM; dudu bukti HP/Winlator/PC Windows.

Lakokake: python3 uji/jowo_rename_e2e.py
$JOWO ngganti binari sing diuji.
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
PATH = os.pathsep.join(p for p in os.environ.get("PATH", "").split(os.pathsep)
                       if p and Path(p) != Path.home() / ".cargo/bin")
GAGAL = []
CACAH = [0]


def priksa(jeneng, kahanan, katerangan=""):
    CACAH[0] += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def mlaku(wadhah, cache, *argumen, isian=None, **tambahan):
    e = dict(os.environ, PATH=PATH)
    # Resiki env Jowo/Wojo warisan supaya saben kasus resik; kasus
    # fallback masang WOJO_* dhewe liwat tambahan.
    for kunci in list(e):
        if kunci.startswith(("JOWO_", "WOJO_", "BROWSER_JOWO_",
                             "BROWSER_WOJO_")):
            e.pop(kunci)
    if cache is not None:
        e["JOWO_CACHE"] = str(cache)
    else:
        e.pop("XDG_CACHE_HOME", None)
    e.update(tambahan)
    return subprocess.run([str(JOWO), *argumen], cwd=wadhah, env=e,
                          input=isian, capture_output=True, text=True,
                          timeout=300)


def migrasi(*argumen):
    return subprocess.run(
        [sys.executable, str(OYOD / "piranti/migrasi-jowo.py"), *argumen],
        capture_output=True, text=True, timeout=60)


def ditolak_lawas(r):
    return (r.returncode == 1 and ".jawa lawas" in r.stderr
            and ".jowo" in r.stderr and "migrasi-jowo.py" in r.stderr)


def ditolak_proyek_lawas(r, jeneng):
    return (r.returncode == 1 and jeneng in r.stderr
            and "jowo.proyek" in r.stderr
            and "migrasi-jowo.py" in r.stderr)


def priksa_merek_aktif():
    """Ora ana merek aktif Wojo ing permukaan rilis.

    Sejarah (catatan rilis lama, arsip/, screenshot lawas, baseline) lan
    kompatibilitas sing dilabeli (alias env WOJO_* minangka fallback,
    wojo.proyek ing dhaptar penolakan, kelas alias, kuki/sesi/tabel
    lawas) oleh keri. Sing digoleki ing kene mung tandha merek aktif:
    klaim versi saiki, slogan/API lawas minangka sing baku, env
    *_WOJO/WOJO_* minangka siji-sijine jeneng (tanpa pasangan JOWO
    ing berkas sing padha), lan wojo.proyek ing njaba dhaptar
    penolakan/alat migrasi.
    """
    pola_aktif = [
        re.compile(r"\b(?:saiki|sekarang) Wojo\b"),
        re.compile(r"\bWojo v0\.2\b"),
        re.compile(r"(?:basa|bahasa) pamrograman Wojo|bahasa pemrograman Wojo"),
        re.compile(r"\bgui\.warnani_(?:wojo|jawascript)\b"),
    ]
    temuan = []
    # contoh/ = contoh baru pengguna; ide-jowo/ lan fixture contoh-lama
    # biyen kepindai liwat contoh/, saiki disebut dhewe supaya cakupan padha.
    for oyod in ("kompiler", "pustaka", "contoh", "ide-jowo",
                 "uji/fixtures/contoh-lama", "piranti", "aset"):
        for p in sorted((OYOD / oyod).rglob("*")):
            if not p.is_file() or p.suffix not in (
                    ".rs", ".jowo", ".py", ".sh", ".md", ".desktop",
                    ".xml", ".toml"):
                continue
            if p == OYOD / "piranti/migrasi-jowo.py":
                continue  # alat migrasi pancen nyebut jeneng lawas
            teks = p.read_text(encoding="utf-8", errors="replace")
            for i, baris in enumerate(teks.splitlines(), 1):
                for pola in pola_aktif:
                    # Pituduh migrasi Hansip nyebut API lawas kanggo
                    # nuduhake gantine; iku kompatibilitas, dudu merek aktif.
                    if pola.search(baris) and "migrasi-jowo.py" not in baris:
                        temuan.append(f"{p.relative_to(OYOD)}:{i}: {baris.strip()[:100]}")
                if ("wojo.proyek" in baris and p not in (
                        OYOD / "kompiler/proyek.jowo",  # daftar penolakan
                        OYOD / "kompiler/cli.jowo",     # bantuan menyebut lama
                        OYOD / "kompiler/utama.jowo")): # komentar sejarah rename
                    temuan.append(f"{p.relative_to(OYOD)}:{i}: wojo.proyek ing njaba penolakan")
            # Env lawas minangka siji-sijine jeneng = merek aktif;
            # fallback sing bener tansah duwe pasangan JOWO ing berkas.
            env_lawas = set(re.findall(
                r'sakubeng\("((?:WOJO|BROWSER_WOJO)_[A-Z_]+'
                r'|[A-Z]+_WOJO)"\)', teks))
            for env in sorted(env_lawas):
                pasangan = env.replace("WOJO", "JOWO")
                if f'"{pasangan}"' not in teks:
                    temuan.append(
                        f"{p.relative_to(OYOD)}: env {env} tanpa pasangan {pasangan}")
    priksa("ora ana merek aktif Wojo (kajaba sejarah/kompatibilitas)",
           not temuan, temuan[:12])
    jeneng_wojo = []
    for p in OYOD.rglob("*wojo*"):
        rel = p.relative_to(OYOD)
        if rel.parts[0] in ("target", ".git", "arsip", "screenshot"):
            continue
        if p.name.startswith("CATATAN-WOJO-"):
            continue  # catatan rilis sejarah
        jeneng_wojo.append(str(rel))
    priksa("ora ana berkas jeneng wojo ing njaba sejarah",
           not jeneng_wojo, jeneng_wojo)


def main():
    with tempfile.TemporaryDirectory() as t:
        w = Path(t)
        cache = w / "cache"

        # ---- jeneng, versi, pitulung ----
        r = mlaku(w, cache, "--version")
        priksa("--version Jowo 0.34.0", r.returncode == 0
               and r.stdout.strip() == "jowo 0.34.0 — basa pamrograman Jowo",
               r.stdout + r.stderr)
        r = mlaku(w, cache, "--help")
        priksa("--help .jowo/jowo.proyek, proyek lawas kabeh disebut",
               r.returncode == 0 and "jowo <layang.jowo>" in r.stdout
               and "jowo.proyek" in r.stdout and "<layang.jawa>" not in r.stdout
               and "wojo.proyek" in r.stdout and "jawa.proyek" in r.stdout
               and "migrasi-jowo.py" in r.stdout, r.stdout)
        readme = (OYOD / "README.md").read_text(encoding="utf-8")
        priksa("slogan Jowo, ditempa kaya wojo",
               "Jowo, ditempa kaya wojo" in readme)
        r = mlaku(w, cache, "-c", 'nulis "saka -c"')
        priksa("-c mlaku", r.returncode == 0 and r.stdout.strip() == "saka -c",
               r.stdout + r.stderr)
        r = mlaku(w, cache, "-i", isian="1 + 2\nmetu\n")
        priksa("REPL banner lan prompt jowo>", "REPL basa Jowo" in r.stdout
               and "jowo> 3" in r.stdout, r.stdout + r.stderr)
        r = mlaku(OYOD, cache, "uji/fixtures/contoh-lama/halo.jowo")
        priksa("uji/fixtures/contoh-lama/halo.jowo mlaku", r.returncode == 0
               and "Sugeng rawuh, donya!" in r.stdout, r.stdout + r.stderr)

        # ---- .jawa ditolak ing kabeh dalan ----
        (w / "lawas.jawa").write_text('nulis "lawas"\n')
        priksa(".jawa langsung ditolak", ditolak_lawas(mlaku(w, cache, "lawas.jawa")))
        r = mlaku(w, cache, "lawas.jawa", "-o", "lawas")
        priksa(".jawa -o ditolak, ora ana binari", ditolak_lawas(r)
               and not (w / "lawas").exists(), r.stdout + r.stderr)
        priksa(".jawa rapikake ditolak",
               ditolak_lawas(mlaku(w, cache, "rapikake", "lawas.jawa")))
        priksa(".jawa peling ditolak",
               ditolak_lawas(mlaku(w, cache, "peling", "lawas.jawa")))
        priksa(".jawa sing ora ana uga pesen migrasi",
               ditolak_lawas(mlaku(w, cache, "ora-ana.jawa")))
        (w / "impor.jowo").write_text(
            'nganggo "lawas.jawa" dadi lawas\nnulis "ora oleh"\n')
        priksa("impor kutip .jawa ditolak",
               ditolak_lawas(mlaku(w, cache, "impor.jowo")))
        m = w / "modul-lawas"; m.mkdir()
        (m / "hitung.jawa").write_text(
            "fungsi tikel(n: utuh) -> utuh:\n    mbalekake n * 2\n")
        (m / "utama.jowo").write_text("nganggo hitung\nnulis hitung.tikel(21)\n")
        r = mlaku(m, cache, "utama.jowo")
        priksa("modul polos mung .jawa: pesen migrasi, dudu ora ketemu",
               ditolak_lawas(r) and "hitung.jawa" in r.stderr,
               r.stdout + r.stderr)
        (w / "teks.txt").write_text('nulis "x"\n')
        r = mlaku(w, cache, "teks.txt")
        priksa("ekstensi liya tetep galat cetha", r.returncode == 1
               and "dudu layang .jowo" in r.stderr, r.stdout + r.stderr)

        # ---- berkas proyek lawas ditolak, ora diwaca ----
        for jeneng_lawas in ("wojo.proyek", "jawa.proyek", "jawac.proyek"):
            pl = w / f"proyek-{jeneng_lawas}"; pl.mkdir()
            (pl / jeneng_lawas).write_text(
                "jeneng = lawasku\nutama = utama.jowo\n")
            (pl / "utama.jowo").write_text('nulis "ora oleh mlaku"\n')
            r = mlaku(pl, cache, "bangun")
            priksa(f"{jeneng_lawas} ditolak kanthi pesen migrasi",
                   ditolak_proyek_lawas(r, jeneng_lawas)
                   and not (pl / "asil").exists(), r.stdout + r.stderr)
            r = mlaku(pl, cache, "hansip")
            priksa(f"{jeneng_lawas} hansip uga ditolak",
                   ditolak_proyek_lawas(r, jeneng_lawas),
                   r.stdout + r.stderr)
        # jowo.proyek sing ana menang; sing lawas ora dideleng.
        kalorone = w / "proyek-kalorone"; kalorone.mkdir()
        (kalorone / "jowo.proyek").write_text(
            "jeneng = kalorone\nutama = utama.jowo\n")
        (kalorone / "wojo.proyek").write_text(
            "jeneng = lawas\nutama = ora-ana.jawa\n")
        (kalorone / "utama.jowo").write_text('nulis "jowo menang"\n')
        r = mlaku(kalorone, cache, "lakokake")
        priksa("jowo.proyek menang saka wojo.proyek",
               r.returncode == 0 and "jowo menang" in r.stdout,
               r.stdout + r.stderr)

        # ---- modul lokal, paket, JOWO_DALAN + fallback WOJO ----
        p = w / "modul"; (p / "toko").mkdir(parents=True)
        (p / "hitung.jowo").write_text(
            "iki PAJAK = 10\n\nfungsi tikel(n: utuh) -> utuh:\n"
            "    mbalekake n * 2\n")
        (p / "toko/utama.jowo").write_text(
            'iki JENENG = "Toko Jowo"\n\nfungsi rega() -> utuh:\n'
            "    mbalekake 21\n")
        njaba = w / "njaba"; njaba.mkdir()
        (njaba / "alat.jowo").write_text(
            "fungsi tambah_siji(n: utuh) -> utuh:\n    mbalekake n + 1\n")
        (p / "utama.jowo").write_text(
            "nganggo hitung\nnganggo toko\nnganggo alat\n"
            "nulis toko.JENENG, hitung.tikel(toko.rega()), "
            "alat.tambah_siji(hitung.PAJAK)\n")
        r = mlaku(p, cache, "utama.jowo", JOWO_DALAN=str(njaba))
        priksa("modul lokal + paket utama.jowo + JOWO_DALAN",
               r.returncode == 0 and r.stdout.strip() == "Toko Jowo 42 11",
               r.stdout + r.stderr)
        r = mlaku(p, cache, "utama.jowo", WOJO_DALAN=str(njaba))
        priksa("fallback WOJO_DALAN isih mlaku",
               r.returncode == 0 and r.stdout.strip() == "Toko Jowo 42 11",
               r.stdout + r.stderr)
        r = mlaku(p, cache, "utama.jowo", JOWO_DALAN=str(njaba),
                  WOJO_DALAN=str(w / "ora-ana"))
        priksa("JOWO_DALAN menang saka WOJO_DALAN",
               r.returncode == 0 and r.stdout.strip() == "Toko Jowo 42 11",
               r.stdout + r.stderr)

        # ---- proyek ----
        r = mlaku(w, cache, "anyar", "proyekku")
        pr = w / "proyekku"
        priksa("anyar: jowo.proyek + utama.jowo + uji/*.jowo",
               r.returncode == 0 and (pr / "jowo.proyek").is_file()
               and (pr / "utama.jowo").is_file()
               and list((pr / "uji").glob("*.jowo"))
               and not list(pr.rglob("*.jawa")), r.stdout + r.stderr)
        r = mlaku(pr, cache, "bangun")
        priksa("bangun", r.returncode == 0 and (pr / "asil/proyekku").is_file(),
               r.stdout + r.stderr)
        r = mlaku(pr, cache, "uji")
        priksa("uji proyek", r.returncode == 0 and "1 lulus" in r.stdout,
               r.stdout + r.stderr)
        r = mlaku(pr, cache, "lakokake")
        priksa("lakokake proyek", r.returncode == 0
               and "Sugeng rawuh saka proyekku!" in r.stdout, r.stdout + r.stderr)
        (pr / "jowo.proyek").write_text(
            "jeneng = proyekku\nutama = utama.jawa\n")
        priksa("utama .jawa ing jowo.proyek ditolak kanthi migrasi",
               ditolak_lawas(mlaku(pr, cache, "bangun")))
        (pr / "jowo.proyek").write_text("jeneng = proyekku\n")
        for f in (pr / "uji").glob("*.jowo"):
            f.rename(f.with_suffix(".jawa"))
        priksa("uji/ mung .jawa ditolak kanthi migrasi",
               ditolak_lawas(mlaku(pr, cache, "uji")))

        # ---- cache, linter, ikon ----
        omah = w / "omah"; omah.mkdir()
        (omah / "p.jowo").write_text('nulis "cache"\n')
        # HOME sementara; kompiler bootstrap tidak butuh toolchain.
        r = mlaku(omah, None, "p.jowo", HOME=str(omah))
        priksa("cache gawan ~/.cache/jowo", r.returncode == 0
               and (omah / ".cache/jowo/kompile").is_dir()
               and not (omah / ".cache/jawa").exists(), r.stdout + r.stderr)
        # Fallback WOJO_CACHE: cache kompile mlebu kana.
        cache_wojo = w / "cache-wojo"
        r = mlaku(omah, None, "p.jowo", WOJO_CACHE=str(cache_wojo),
                  HOME=str(omah))
        priksa("fallback WOJO_CACHE isih mlaku", r.returncode == 0
               and (cache_wojo / "kompile").is_dir(), r.stdout + r.stderr)
        # --resikake-cache ngresiki cache Jowo lan cache lawas Wojo,
        # nanging oyod lan berkas liya ing njerone ora disentuh.
        for oyod_cache in (omah / ".cache/jowo", omah / ".cache/wojo"):
            (oyod_cache / "kompile").mkdir(parents=True, exist_ok=True)
            (oyod_cache / "kompile/tandha").write_text("x")
            (oyod_cache / "tetep.txt").write_text("aja dibusak")
        r = mlaku(omah, None, "--resikake-cache", HOME=str(omah))
        priksa("--resikake-cache: jowo + wojo lawas resik, liyane tetep",
               r.returncode == 0
               and not (omah / ".cache/jowo/kompile").exists()
               and not (omah / ".cache/wojo/kompile").exists()
               and (omah / ".cache/jowo/tetep.txt").is_file()
               and (omah / ".cache/wojo/tetep.txt").is_file(),
               r.stdout + r.stderr)
        # Linter J001-J010 kabeh kena ing tuladha sing digawe.
        (w / "lint.jowo").write_text(
            "# TODO iki\n"
            "nganggo data\n"
            "fungsi f(x: utuh) -> utuh:\n"
            "    iki nganggur = 1\n"
            "    yen bener:\n"
            "        nulis x\n"
            "    kanggo i ing 5 nganti 1:\n"
            "        nulis i\n"
            "    iki y = x\n"
            "    y = y\n"
            "    yen x == x:\n"
            '        nulis "padha"\n'
            "    mbalekake x\n"
            '    nulis "ora kejangkau"\n'
            "fungsi g(k: asil<utuh, tulisan>) -> utuh:\n"
            "    cocogake k:\n"
            "        _:\n"
            "            mbalekake 0\n"
            "        Kasil(n):\n"
            "            mbalekake n\n")
        dawa = ["fungsi dawa() -> utuh:"]
        dawa += [f"    iki _a{i} = {i}" for i in range(105)]
        dawa.append("    mbalekake _a0")
        (w / "dawa.jowo").write_text("\n".join(dawa) + "\n")
        r = mlaku(w, cache, "peling", "lint.jowo", "dawa.jowo")
        kurang = [f"J{n:03d}" for n in range(1, 11)
                  if f"peling[J{n:03d}]" not in r.stdout]
        priksa("linter kode J001-J010 kabeh", not kurang,
               f"kurang {kurang}: {r.stdout[-500:]}{r.stderr}")
        (w / "halo.jowo").write_text('nulis "halo jowo"\n')
        r = mlaku(w, cache, "halo.jowo", "-o", "halo-jowo", "--ikon",
                  str(OYOD / "aset/jowo-icon-512.png"))
        desktop = w / "halo-jowo.desktop"
        priksa("--ikon ikon Jowo: binari + .desktop X-Jowo-Digawe + PNG",
               r.returncode == 0 and (w / "halo-jowo").is_file()
               and desktop.is_file()
               and "X-Jowo-Digawe=true" in desktop.read_text()
               and "X-Wojo-Digawe" not in desktop.read_text()
               and (w / "halo-jowo-ikon.png").is_file(), r.stdout + r.stderr)
        aset_desktop = (OYOD / "aset/jowo-editor.desktop").read_text()
        aset_mime = (OYOD / "aset/jowo-mime.xml").read_text()
        priksa("aset desktop/MIME Jowo",
               "Name=Editor Jowo" in aset_desktop
               and "Exec=/usr/bin/jowo-editor %F" in aset_desktop
               and "TryExec=/usr/bin/jowo-editor" in aset_desktop
               and "text/x-jowo" in aset_desktop
               and 'type="text/x-jowo"' in aset_mime
               and 'pattern="*.jowo"' in aset_mime)

        # ---- API warnani_jowo + kelas CSS ----
        gui_api = (OYOD / "pustaka/gui/utama.jowo").read_text()
        priksa("pustaka gui: warnani_jowo ana, warnani_wojo ora",
               "fungsi warnani_jowo" in gui_api
               and "warnani_wojo" not in gui_api
               and "warnani_jawascript" not in gui_api)
        (w / "warnani-lawas.jowo").write_text(
            'nganggo gui\nnulis gui.warnani_wojo("kode")\n')
        r = mlaku(w, cache, "hansip", "warnani-lawas.jowo")
        priksa("gui.warnani_wojo ditolak Hansip", r.returncode == 1
               and "warnani_wojo" in r.stdout + r.stderr,
               r.stdout + r.stderr)
        (w / "css.jowo").write_text(
            'nganggo web\nnulis web.css_gaya("padhang")\n')
        r = mlaku(w, cache, "css.jowo")
        priksa("CSS web jowo-* + alias wojo-/jawa-/jawac-",
               r.returncode == 0 and ".jowo-kertu" in r.stdout
               and "--jowo-latar" in r.stdout
               and ".wojo-kertu" in r.stdout
               and ".jawa-kertu" in r.stdout
               and ".jawac-kertu" in r.stdout,
               (r.stdout[:300] + r.stderr))
        # Alias kelas native (GTK/WebKit/Win32) butuh jendela kanggo
        # dibuktekake; ing kene sumber-e dipriksa, jendelane ing uji
        # gui/webkit dhewe.
        alias_native = True
        for berkas in ("pustaka/gui/asli.jowo", "pustaka/webkit/asli.jowo",
                       "pustaka/gui/asli_windows.jowo"):
            teks = (OYOD / berkas).read_text(encoding="utf-8")
            alias_native &= all(
                ater in teks for ater in ('"wojo-"', '"jawa-"', '"jawac-"')) \
                or all(ater in teks
                       for ater in ('b"wojo-"', 'b"jawa-"', 'b"jawac-"'))
        priksa("alias kelas CSS native wojo-/jawa-/jawac- ada di sumber Jowo",
               alias_native)

        # ---- pohon proyek resik ----
        sisa = [str(x.relative_to(OYOD)) for x in OYOD.rglob("*.jawa")
                if "target" not in x.parts]
        priksa("ora ana berkas .jawa ing pohon", not sisa, sisa)
        # v0.1.3: pustaka paket, dudu datar; tahap 1 v0.1.4 nambah
        # gui/komponen.jowo lan tahap 2 webview2/utama.jowo. Pohon persis-e diuji
        # uji/struktur_pustaka_e2e.py; ing kene cukup gunggung-e.
        pustaka = sorted(str(x.relative_to(OYOD / "pustaka"))
                         for x in (OYOD / "pustaka").rglob("*.jowo"))
        priksa("pustaka paket .jowo (utama + web + komponen + lawas, tanpa datar)",
               len(pustaka) == 49  # v0.28.0: skrip + laras + layanan async/db/bersama/sesi/net
               and not list((OYOD / "pustaka").glob("*.jowo"))
               and not (OYOD / "pustaka" / "njero").exists(),
               pustaka)
        priksa("aset ikon Jowo ana", (OYOD / "aset/jowo-icon.png").is_file()
               and (OYOD / "aset/jowo-icon-512.png").is_file())
        priksa_merek_aktif()

        # ---- migrasi-jowo.py: proyek Wojo + Jawascript ----
        lawas = w / "proyek-lawas"
        (lawas / "modul").mkdir(parents=True)
        (lawas / "toko").mkdir()
        (lawas / "modul/alat.jawa").write_text(
            "fungsi tikel(n: utuh) -> utuh:\n    mbalekake n * 2\n")
        (lawas / "toko/utama.jawa").write_text(
            "fungsi rega() -> utuh:\n    mbalekake 21\n")
        (lawas / "utama.jawa").write_text(
            'nganggo "modul/alat.jawa" dadi alat\n'
            "nganggo toko\n"
            '# komentar bab wojo lan jawa lan .jawa ora diowahi\n'
            'nulis alat.tikel(toko.rega()), sakubeng("WOJO_EDITOR_WATES"), '
            'sakubeng("BROWSER_WOJO_URL"), sakubeng("DATA_WOJO"), '
            'sakubeng("WOJO_RAHASIA"), "wojo tetep wojo", '
            '".wojo-kertu tetep"\n')
        (lawas / "editor.jawa").write_text(
            "nganggo gui\n"
            'fungsi warnani():\n    gui.warnani_wojo("kode")\n'
            'fungsi liya():\n    gui.warnani_jawascript("kode")\n'
            "fungsi warnani_wojo():\n    mbalekake 1\n")
        (lawas / "wojo.proyek").write_text(
            "jeneng = lawasku\nutama = utama.jawa\n")
        # Berkas .jowo sing wis ana nanging isih rujukan lawas:
        # dianyari ing panggonan, dudu ditimpa/digawe anyar.
        (lawas / "wis.jowo").write_text(
            'nulis sakubeng("JAWA_CACHE"), sakubeng("KUNCI_JAWA"), '
            'sakubeng("BROWSER_JAWA_BIN")\n')
        (lawas / "resik.jowo").write_text('nulis "resik"\n')
        r = migrasi("--dry-run", str(lawas))
        priksa("migrasi --dry-run ora nulis", r.returncode == 0
               and "utama.jowo" in r.stdout
               and "diperbarui di tempat" in r.stdout
               and not (lawas / "utama.jowo").exists()
               and "JAWA_CACHE" in (lawas / "wis.jowo").read_text(),
               r.stdout + r.stderr)
        r = migrasi(str(lawas))
        isi = (lawas / "utama.jowo").read_text() if (lawas / "utama.jowo").exists() else ""
        priksa("migrasi: kabeh berkas, lawas disimpen",
               r.returncode == 0 and (lawas / "utama.jowo").is_file()
               and (lawas / "modul/alat.jowo").is_file()
               and (lawas / "toko/utama.jowo").is_file()
               and (lawas / "jowo.proyek").is_file()
               and (lawas / "utama.jawa").is_file()
               and (lawas / "wojo.proyek").is_file(), r.stdout + r.stderr)
        priksa("migrasi: impor kutip + env + proyek diowahi",
               'nganggo "modul/alat.jowo" dadi alat' in isi
               and 'sakubeng("JOWO_EDITOR_WATES")' in isi
               and 'sakubeng("BROWSER_JOWO_URL")' in isi
               and 'sakubeng("DATA_JOWO")' in isi
               and "utama = utama.jowo" in (lawas / "jowo.proyek").read_text(),
               isi)
        priksa("migrasi: .jowo wis ana dianyari ing panggonan",
               'sakubeng("JOWO_CACHE")' in (lawas / "wis.jowo").read_text()
               and 'sakubeng("KUNCI_JOWO")' in (lawas / "wis.jowo").read_text()
               and 'sakubeng("BROWSER_JOWO_BIN")' in (lawas / "wis.jowo").read_text()
               and (lawas / "resik.jowo").read_text() == 'nulis "resik"\n',
               (lawas / "wis.jowo").read_text())
        editor_isi = (lawas / "editor.jowo").read_text()
        priksa("migrasi: warnani_jowo, tulisan/komentar/CSS/env asing utuh",
               editor_isi.count("gui.warnani_jowo") == 2
               and "fungsi warnani_wojo()" in editor_isi
               and '"wojo tetep wojo"' in isi
               and '".wojo-kertu tetep"' in isi
               and 'sakubeng("WOJO_RAHASIA")' in isi
               and "# komentar bab wojo lan jawa lan .jawa ora diowahi" in isi,
               isi + editor_isi)
        r = mlaku(lawas, cache, "lakokake", JOWO_EDITOR_WATES="7",
                  BROWSER_JOWO_URL="http://127.0.0.1/", DATA_JOWO="/data")
        priksa("asil migrasi dilakokake liwat jowo.proyek",
               r.returncode == 0
               and "42 7 http://127.0.0.1/ /data WOJO_RAHASIA" not in r.stdout
               and "42 7 http://127.0.0.1/ /data" in r.stdout
               and "wojo tetep wojo" in r.stdout, r.stdout + r.stderr)
        r = migrasi(str(lawas))
        priksa("migrasi kapindho ditolak (tujuan wis ana)", r.returncode == 1
               and "sudah ada" in r.stderr, r.stdout + r.stderr)

        # Proyek Jawascript lawas (jawa.proyek) lan jawac.proyek.
        for jeneng_lawas in ("jawa.proyek", "jawac.proyek"):
            pl = w / f"mig-{jeneng_lawas}"; pl.mkdir()
            (pl / "utama.jawa").write_text('nulis "lawas"\n')
            (pl / jeneng_lawas).write_text(
                "jeneng = lawas\nutama = utama.jawa\n")
            r = migrasi("--hapus-lama", str(pl))
            priksa(f"migrasi {jeneng_lawas} -> jowo.proyek",
                   r.returncode == 0 and (pl / "jowo.proyek").is_file()
                   and "utama = utama.jowo" in (pl / "jowo.proyek").read_text()
                   and not (pl / jeneng_lawas).exists()
                   and not (pl / "utama.jawa").exists(),
                   r.stdout + r.stderr)
            r = migrasi(str(pl))
            priksa(f"migrasi kapindho {jeneng_lawas}: ora ana sing diowahi",
                   r.returncode == 1 and "sudah Jowo" in r.stderr
                   and (pl / "utama.jowo").read_text() == 'nulis "lawas"\n',
                   r.stdout + r.stderr)
        # jowo.proyek sing wis ana nanging utama .jawa: ing panggonan.
        jp = w / "mig-jowo-proyek"; jp.mkdir()
        (jp / "utama.jawa").write_text('nulis "utama"\n')
        (jp / "jowo.proyek").write_text("jeneng = jp\nutama = utama.jawa\n")
        r = migrasi(str(jp))
        priksa("migrasi: jowo.proyek utama .jawa dianyari ing panggonan",
               r.returncode == 0
               and "utama = utama.jowo" in (jp / "jowo.proyek").read_text()
               and (jp / "utama.jowo").is_file(), r.stdout + r.stderr)
        # Berkas .jowo siji sing isih lawas: dianyari; sing resik ditolak.
        siji = w / "siji.jowo"
        siji.write_text('nulis sakubeng("WOJO_BIN")\n')
        r = migrasi(str(siji))
        priksa("migrasi berkas .jowo siji ing panggonan",
               r.returncode == 0
               and siji.read_text() == 'nulis sakubeng("JOWO_BIN")\n',
               r.stdout + r.stderr)
        r = migrasi(str(siji))
        priksa("berkas .jowo resik ditolak cetha", r.returncode == 1
               and "sudah Jowo" in r.stderr, r.stdout + r.stderr)

        # Tabrakan, tujuan ganda, symlink, bukan UTF-8: kabeh nolak
        # sakabehe tanpa nulis apa-apa.
        tabrakan = w / "tabrakan"; tabrakan.mkdir()
        (tabrakan / "a.jawa").write_text('nulis "a"\n')
        (tabrakan / "b.jawa").write_text('nulis "b"\n')
        (tabrakan / "b.jowo").write_text('nulis "b anyar dhewe"\n')
        (tabrakan / "c.jowo").write_text('nulis sakubeng("WOJO_BIN")\n')
        r = migrasi(str(tabrakan))
        priksa("siji tabrakan nolak kabeh, ora ana sing ditulis/diowahi",
               r.returncode == 1 and not (tabrakan / "a.jowo").exists()
               and (tabrakan / "b.jowo").read_text() == 'nulis "b anyar dhewe"\n'
               and 'sakubeng("WOJO_BIN")' in (tabrakan / "c.jowo").read_text(),
               r.stdout + r.stderr)
        (tabrakan / "b.jowo").unlink()
        r = migrasi("--hapus-lama", str(tabrakan))
        priksa("--hapus-lama (sing ing panggonan ora dibusak)",
               r.returncode == 0
               and (tabrakan / "a.jowo").is_file()
               and not (tabrakan / "a.jawa").exists()
               and not (tabrakan / "b.jawa").exists()
               and 'sakubeng("JOWO_BIN")' in (tabrakan / "c.jowo").read_text(),
               r.stdout + r.stderr)
        ganda = w / "ganda"; ganda.mkdir()
        (ganda / "utama.jawa").write_text('nulis "x"\n')
        (ganda / "wojo.proyek").write_text("jeneng = x\n")
        (ganda / "jawa.proyek").write_text("jeneng = x\n")
        r = migrasi(str(ganda))
        priksa("proyek lawas ganda nolak kabeh",
               r.returncode == 1 and "tujuan ganda" in r.stderr
               and not (ganda / "jowo.proyek").exists()
               and not (ganda / "utama.jowo").exists(), r.stdout + r.stderr)
        rusak = w / "rusak"; rusak.mkdir()
        (rusak / "apik.jawa").write_text('nulis "apik"\n')
        (rusak / "rusak.jowo").write_bytes(b'nulis "\xff\xfe"\n')
        r = migrasi(str(rusak))
        priksa("bukan UTF-8 nolak kabeh tanpa nulis",
               r.returncode == 1 and "bukan UTF-8" in r.stderr
               and not (rusak / "apik.jowo").exists(), r.stdout + r.stderr)
        sambungan = w / "sambungan"; sambungan.mkdir()
        (sambungan / "asli.jawa").write_text('nulis "asli"\n')
        (sambungan / "tautan.jawa").symlink_to(sambungan / "asli.jawa")
        r = migrasi(str(sambungan))
        priksa("symlink .jawa nolak kabeh tanpa nulis",
               r.returncode == 1 and "symlink ditolak" in r.stderr
               and not (sambungan / "asli.jowo").exists(),
               r.stdout + r.stderr)
        r = migrasi(str(sambungan / "tautan.jawa"))
        priksa("argumen symlink ditolak", r.returncode == 1
               and "symlink ditolak" in r.stderr, r.stdout + r.stderr)

    print(f"\njowo_rename: {CACAH[0] - len(GAGAL)}/{CACAH[0]} lulus"
          + (f"; GAGAL: {', '.join(GAGAL)}" if GAGAL else ""))
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
