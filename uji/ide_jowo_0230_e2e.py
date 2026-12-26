#!/usr/bin/env python3
"""Suite IDE Jowo v0.28.0 mode scripting web.

Memeriksa integrasi IDE scripting di ide-jowo/: kenali situs
dari layani.konfig/_cithakan, sidebar Proyek + Ctrl+P memuat
berkas situs (_cithakan, ajeg, layani.konfig, .cithakan,
.css/.html/.txt) tanpa symlink folder dan tanpa mengulang
freeze v0.19.0 (batas cacah/ukuran existing), dialog
Buka/Simpan menerima ekstensi situs, pewarnaan .cithakan
HTML/CSS ({{}}, {{{}}}, {% %}, {# #}, HTML, direktif
yen/liyane/rampung/kanggo/ing/kalebu/komponen/rangka/
bageyan/panggon/csrf) dengan debounce/batas existing,
Hansip halaman normal dan pesan jujur template (diperiksa
jowo layani --priksa sebatas pindai/kompile halaman+host,
sintaks template saat halaman dirender), Jalan situs =
jowo layani di latar + URL/log panel + Batalake, Bangun
situs = jowo layani --priksa + pesan deploy bukan satu
binari, cithakan situs multi-berkas yang benar-benar
membuat struktur berkas, dan versi IDE 0.23.0 di semua
tempat (grep 0.22.0/0.21.0 di ide-jowo bersih).

Pakai: python3 uji/ide_jowo_0230_e2e.py [jalur-jowo]
Kompiler dicari dari argumen, $JOWO_BIN/$JOWO, lalu
asil/jowo. JOWO_PUSTAKA diarahkan ke pustaka/
repo ini bila belum disetel. Kompile inti.jowo backend
asli ke folder sementara (tidak menimpa binari rilis).

Keterbatasannya: binari v0.22.0 belum punya perintah layani
(itu inti v0.23.0 subagen lain), jadi suite ini tidak
menjalankan server sungguhan; yang dibuktikan statis +
unit logika/data + pewarnaan JS (node bila ada) + kompile
IDE. Xvfb/HP proot/Winlator belum terbukti di sini.
"""
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
IDE = OYOD / "ide-jowo"


def golek_jowo():
    if len(sys.argv) > 1:
        return Path(sys.argv[1])
    if os.environ.get("JOWO_BIN"):
        return Path(os.environ["JOWO_BIN"])
    if os.environ.get("JOWO"):
        return Path(os.environ["JOWO"])
    return OYOD / "asil/jowo"


JOWO = golek_jowo()
ENV = dict(os.environ)
ENV.setdefault("JOWO_PUSTAKA", str(OYOD / "pustaka"))

lulus = 0
gagal = []


def cek(nama, kondisi, detail=""):
    global lulus
    if kondisi:
        lulus += 1
        print(f"  ok  {nama}")
    else:
        gagal.append(nama)
        print(f"GAGAL {nama} {detail}")


def waca(rel):
    return (IDE / rel).read_text(encoding="utf-8")


def jalan(cmd, **kw):
    kw.setdefault("env", ENV)
    return subprocess.run(cmd, capture_output=True, text=True,
                          timeout=kw.pop("timeout", 300), **kw)


def mesin_elf(p):
    if not p.is_file():
        return None
    data = p.read_bytes()[:20]
    if data[:4] != b"\x7fELF":
        return None
    return struct.unpack("<H", data[18:20])[0]


def main():
    print(f"IDE: {IDE}\nkompiler: {JOWO}\nJOWO_PUSTAKA: {ENV['JOWO_PUSTAKA']}")
    for rel in ["inti.jowo", "tampilan.jowo", "src/data.jowo",
                "src/aksi.jowo", "src/kahanan.jowo", "src/logika.jowo",
                "aset/index.html", "aset/gaya.css", "aset/aplikasi.js",
                "README.md"]:
        cek(f"struktur {rel}", (IDE / rel).is_file())

    html = waca("aset/index.html")
    js = waca("aset/aplikasi.js")
    css = waca("aset/gaya.css")
    inti = waca("inti.jowo")
    aksi = waca("src/aksi.jowo")
    data = waca("src/data.jowo")
    logika = waca("src/logika.jowo")
    readme = waca("README.md")

    # --- Versi 0.23.0 di semua tempat IDE ---
    cek("versi data.jowo 0.28.0", 'mbalekake "0.28.0"' in data)
    cek("versi pill index.html", '<span id="pill-versi">v0.28.0</span>' in html)
    cek("versi aplikasi.js komentar+versi",
        "Jowo IDE v0.28.0" in js and 'versi: "0.28.0"' in js)
    cek("versi inti.jowo komentar", "IDE Jowo v0.28.0" in inti)
    cek("versi README judul+nama zip",
        readme.startswith("# Source IDE Jowo v0.28.0")
        and "ide-jowo-source-v0.28.0.zip" in readme)
    lawas = []
    for berkas in IDE.rglob("*"):
        if berkas.is_file() and berkas.suffix in (
                ".jowo", ".js", ".html", ".css", ".md", ".desktop"):
            teks = berkas.read_text(encoding="utf-8", errors="ignore")
            if "0.22.0" in teks or "0.21.0" in teks:
                lawas.append(str(berkas.relative_to(IDE)))
    cek("grep 0.22.0/0.21.0 di ide-jowo bersih", not lawas, str(lawas))

    # --- Button utama sekali, tanpa palsu/duplikat ---
    for bid, label in [("btn-buka", "Buka"), ("btn-simpen", "Simpan"),
                       ("btn-jalan", "Jalan"), ("btn-bangun", "Bangun")]:
        cek(f"HTML {label} sekali", html.count(f'id="{bid}"') == 1
            and html.count(f"<span>{label}</span>") == 1)
    cek("HTML menu cithakan situs sekali, tanpa minimap palsu",
        html.count('data-perintah="cithakan-situs"') == 1
        and "minimap" not in html and ">Terminal<" not in html)
    cek("native menu cithakan situs sekali",
        inti.count('gui.tombol("kolom_lainnya", "lain_cithakan_situs"') == 1)

    # --- Kenali situs + sidebar/Ctrl+P anti-beku ---
    cek("logika kenali situs layani.konfig/_cithakan",
        "ana_tandha_situs" in logika and "oyod_situs_skrip" in logika
        and '"layani.konfig"' in logika and '"_cithakan"' in logika
        and 'jinising_dalan' in logika)
    cek("Ctrl+P cache/anggaran/tautan/wadhah abot existing",
        "daftar_berkas_proyek" in logika and "anggaran_kunjungan" in logika
        and "wadhah_abot" in logika
        and 'sistem.jinising_dalan(salinan(dalan)) != "tautan"' in logika
        and "isi_wadhah_wates" in logika)
    cek("HTML daftar_wadhah lewati symlink folder + tandha situs",
        'iku_wadhah lan sistem.jinising_dalan(salinan(dalan_entri)) == "tautan"'
        in inti and '"situs":' in inti.replace('\\"', '"')
        and "situs skrip" in js)
    cek("label proyek situs native+HTML",
        "(situs skrip)" in aksi and "(situs skrip)" in js
        and "oyod_situs" in inti)

    # --- Dialog Buka/Simpan ekstensi situs ---
    saringan = '["jowo", "cithakan", "konfig", "css", "html", "txt"]'
    cek("dialog native Buka/Simpan saringan situs",
        aksi.count(saringan) == 2
        and "dialog_bukak_berkas_saringan" in aksi
        and "dialog_simpen_berkas_saringan" in aksi)
    cek("modal HTML hint ekstensi situs",
        "(.jowo, .cithakan, .konfig, .css, .html, .txt)" in js)

    # --- Pewarnaan .cithakan HTML/CSS + native sejauh ada ---
    direktif = ["yen", "liyane", "rampung", "kanggo", "ing", "kalebu",
                "komponen", "rangka", "bageyan", "panggon", "csrf"]
    cek("JS direktif cithakan lengkap",
        all(f'"{d}"' in js for d in direktif)
        and "wernaCithakan" in js and "DIREKTIF_CITHAKAN" in js)
    cek("JS delimitasi cithakan + kelas CSS",
        all(x in js for x in [r"\{#", r"\{\{\{", r"\{\{", r"\{%",
                              "sin-cithakan", "sin-direktif", "sin-tag"])
        and all(x in css for x in [".sin-cithakan", ".sin-direktif",
                                   ".sin-tag"]))
    cek("pewarnaan debounce/batas existing",
        "WATES_WERNA = 120000" in js and "jadwalWerna" in js
        and "120000" in aksi and "600" in aksi)
    cek("native pewarnaan Jowo existing tetap dipakai",
        "gui.warnani_jowo" in aksi)

    # --- Hansip jujur template ---
    cek("pesan Hansip cithakan jujur di logika",
        "Hansip ora mriksa sintaks template" in logika
        and "sintaks template dhewe dipriksa host nalika halaman dirender"
        in logika and "--priksa" in logika)
    cek("Hansip cithakan/konfig -> layani --priksa native+HTML",
        "hansip-cithakan" in aksi and "hansip-cithakan" in inti
        and "layani --priksa lolos; sintaks template dipriksa" in aksi
        and "layani --priksa lolos; sintaks template dipriksa" in inti)
    cek("Hansip statis ora ngaku dipriksa",
        "pesen_hansip_berkas_situs" in logika
        and "ora diaku wis dipriksa" in logika
        and "asil.pesen" in js)
    cek("Rapikake/Peling mung .jowo",
        "Rapikake mung kanggo kode .jowo" in aksi
        and "Peling mung kanggo kode .jowo" in aksi
        and "mung kanggo kode .jowo" in js)

    # --- Jalan/Bangun situs ---
    cek("Jalan situs layani latar + URL + Batalake native",
        'wiwit_layani' in aksi and '"layani", salinan(oyod)' in aksi
        and "pesen_jalan_situs" in logika and "url_situs_skrip" in logika
        and "Batalake kanggo mandhegake server" in logika
        and "3600" in aksi and "pateni_latar" in aksi)
    cek("Jalan situs layani latar HTML",
        '"layani", salinan(oyod_situs)' in inti and "3600" in inti
        and "piranti_batalake" in inti and "pateni_latar" in inti)
    cek("Bangun situs --priksa + deploy bukan satu binari",
        '"--priksa"' in aksi and '"--priksa"' in inti
        and "Deploy situs scripting dudu siji binari" in logika
        and "folder situs" in logika and "pustaka/" in logika)
    cek("perintah situs/berkas Ctrl+P native+HTML",
        all(k in logika for k in ["cithakan-situs", "jalan-situs",
                                  "priksa-situs", "jalan-berkas",
                                  "bangun-berkas"])
        and all(f'kode == "{k}"' in aksi for k in
                ["cithakan-situs", "jalan-situs", "priksa-situs",
                 "jalan-berkas", "bangun-berkas"])
        and all(f'case "{k}"' in js for k in
                ["cithakan-situs", "jalan-situs", "priksa-situs",
                 "jalan-berkas", "bangun-berkas"]))

    # --- Cithakan situs multi-berkas nyata ---
    cek("cithakan situs data + gawe eksklusif native+HTML",
        "cithakan_situs_berkas" in data and "cithakan_situs_isi" in data
        and "gawe_wadhah_anyar" in aksi and "gawe_berkas_anyar" in aksi
        and "gawe_situs" in inti and "gawe_wadhah_anyar" in inti
        and "situs-anyar" in aksi and "situs-anyar" in inti
        and "gaweSitus" in js)

    if not JOWO.is_file():
        cek("kompiler tersedia", False, f"tidak ada: {JOWO}")
        return ringkesan()

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        # Situs uji nyata + symlink folder + folder berat.
        situs = td / "situsku"
        (situs / "_cithakan/bageyan").mkdir(parents=True)
        (situs / "ajeg").mkdir()
        (situs / "target").mkdir()
        (situs / "layani.konfig").write_text(
            "# konfig uji\njeneng_situs = Situs Uji\nport = 8791\n"
            "alamat = 127.0.0.1\n", encoding="utf-8")
        (situs / "index.jowo").write_text("nganggo skrip\n", encoding="utf-8")
        (situs / "_cithakan/omah.cithakan").write_text(
            "{% yen sapa %}Halo {{ sapa }}{% rampung %}\n", encoding="utf-8")
        (situs / "_cithakan/bageyan/sikil.cithakan").write_text(
            "<footer>sikil</footer>\n", encoding="utf-8")
        (situs / "ajeg/gaya.css").write_text("body {}\n", encoding="utf-8")
        (situs / "ajeg/cathetan.txt").write_text("ajeg\n", encoding="utf-8")
        (situs / "target/abot.txt").write_text("abot\n", encoding="utf-8")
        njaba = td / "njaba"
        njaba.mkdir()
        (njaba / "rahasia.txt").write_text("rahasia\n", encoding="utf-8")
        try:
            (situs / "tautan-njaba").symlink_to(njaba, target_is_directory=True)
            ana_symlink = True
        except OSError:
            ana_symlink = False
        polos = td / "polos"
        polos.mkdir()
        (polos / "program.jowo").write_text('nulis "halo"\n', encoding="utf-8")

        unit = td / "unit_skrip.jowo"
        unit.write_text(
            f'nganggo "{IDE}/src/logika.jowo" dadi logika\n'
            f'nganggo "{IDE}/src/data.jowo" dadi data_editor\n'
            f'nulis logika.oyod_situs_skrip("{situs}/_cithakan/bageyan/sikil.cithakan", "")\n'
            f'nulis logika.oyod_situs_skrip("{situs}/ajeg/gaya.css", "")\n'
            f'nulis logika.oyod_situs_skrip("{polos}/program.jowo", "{polos}")\n'
            f'nulis logika.url_situs_skrip("{situs}")\n'
            f'nulis logika.url_situs_skrip("{polos}")\n'
            'nulis logika.pungkasan_berkas("/a/Omah.CITHAKAN")\n'
            'nulis logika.iku_berkas_situs("/a/layani.konfig"), '
            'logika.iku_berkas_situs("/a/gaya.css"), '
            'logika.iku_berkas_situs("/a/program.exe")\n'
            f'kanggo dalan ing logika.daftar_berkas_proyek("{situs}"):\n'
            '    nulis dalan\n'
            'nulis dawa(logika.perintah_kode()), dawa(logika.perintah_label())\n'
            'kanggo b ing data_editor.cithakan_situs_berkas():\n'
            '    nulis b, dawa(data_editor.cithakan_situs_isi(salinan(b)))\n'
            'nulis data_editor.versi()\n', encoding="utf-8")
        r = jalan([str(JOWO), str(unit)])
        metu = r.stdout
        cek("unit oyod situs saka cithakan nested + ajeg",
            r.returncode == 0 and metu.count(str(situs)) >= 2,
            metu + r.stderr)
        cek("unit berkas polos dudu situs + URL gawan",
            "http://127.0.0.1:8765/" in metu, metu + r.stderr)
        cek("unit URL saka layani.konfig",
            "http://127.0.0.1:8791/" in metu, metu + r.stderr)
        cek("unit ekstensi + iku_berkas_situs",
            ".cithakan" in metu and "true true false" in metu,
            metu + r.stderr)
        for rel in ["layani.konfig", "index.jowo", "_cithakan/omah.cithakan",
                    "_cithakan/bageyan/sikil.cithakan", "ajeg/gaya.css",
                    "ajeg/cathetan.txt"]:
            cek(f"Ctrl+P daftar memuat {rel}", f"{situs}/{rel}" in metu)
        cek("Ctrl+P folder berat target dilewati",
            "target/abot.txt" not in metu)
        if ana_symlink:
            cek("Ctrl+P symlink folder ora ditututi",
                "rahasia.txt" not in metu and "tautan-njaba" not in metu)
        else:
            print("LEWATI symlink: ora bisa nggawe symlink ing mesin iki")
        cek("perintah kode/label sejajar cacah padha",
            any(len(b.split()) == 2 and b.split()[0].isdigit()
                and b.split()[0] == b.split()[1]
                for b in metu.splitlines()), metu)
        for rel in ["layani.konfig", "index.jowo",
                    "_cithakan/rangka.cithakan", "_cithakan/omah.cithakan",
                    "ajeg/gaya.css"]:
            cek(f"cithakan situs berkas {rel} isi ora kosong",
                any(b.startswith(rel + " ") and int(b.rsplit(" ", 1)[1]) > 0
                    for b in metu.splitlines()))
        cek("unit versi data 0.28.0", metu.strip().endswith("0.28.0"))

        # Pewarnaan JS nyata nganggo node yen ana.
        node = shutil.which("node")
        if node:
            uji_js = td / "uji_werna.js"
            uji_js.write_text(
                'const fs = require("fs");\n'
                f'const s = fs.readFileSync("{IDE}/aset/aplikasi.js", "utf8");\n'
                'const uwal = s.slice(s.indexOf("function uwalHtml"),'
                ' s.indexOf("function wernaSintaks"));\n'
                'const seg = s.slice(s.indexOf("const DIREKTIF_CITHAKAN"),'
                ' s.indexOf("function anyariWerna"));\n'
                'eval(uwal + seg);\n'
                'const t = "{# komentar #}{% rangka \\"r.cithakan\\" %}" +\n'
                '  "{% yen sapa %}<h1>Halo {{ sapa }}</h1>{{{ mentah }}}" +\n'
                '  "{% kanggo b ing barang %}{% komponen \\"k.cithakan\\" b %}" +\n'
                '  "{% rampung %}{% liyane %}{{ csrf }}{% rampung %}" +\n'
                '  "{% kalebu \\"sikil.cithakan\\" %}{% bageyan isi %}" +\n'
                '  "{% panggon isi %}{% rampung %}{% rampung %}";\n'
                'console.log(wernaCithakan(t));\n'
                'console.log(wernaKonfig("# k\\nport = 8791"));\n',
                encoding="utf-8")
            r = jalan([node, str(uji_js)])
            cek("node wernaCithakan delimitasi+direktif+tag uwal",
                r.returncode == 0
                and 'class="sin-komentar">{# komentar #}' in r.stdout
                and 'class="sin-direktif">rangka' in r.stdout
                and 'class="sin-direktif">yen' in r.stdout
                and 'class="sin-direktif">kanggo' in r.stdout
                and 'class="sin-direktif">komponen' in r.stdout
                and 'class="sin-direktif">kalebu' in r.stdout
                and 'class="sin-direktif">bageyan' in r.stdout
                and 'class="sin-direktif">panggon' in r.stdout
                and 'class="sin-direktif">csrf' in r.stdout
                and "&lt;h1&gt;" in r.stdout
                and "{{{" in r.stdout and "}}}" in r.stdout,
                r.stdout + r.stderr)
            cek("node wernaKonfig komentar+kunci",
                'class="sin-komentar"># k' in r.stdout
                and 'class="sin-kunci">port' in r.stdout,
                r.stdout + r.stderr)
        else:
            print("LEWATI pewarnaan JS node: node ora ana")

        # Kompile IDE inti.jowo backend asli ke sementara.
        editor = td / "jowo-editor"
        r = jalan([str(JOWO), "--backend=asli", str(IDE / "inti.jowo"),
                   "-o", str(editor)], cwd=IDE)
        cek("kompile IDE inti.jowo backend asli (mesin iki)",
            r.returncode == 0 and editor.is_file()
            and mesin_elf(editor) in (62, 183),
            (r.stdout + r.stderr).strip()[:400])

    return ringkesan()


def ringkesan():
    print(f"\nIDE v0.23.0 scripting: {lulus} lulus, {len(gagal)} gagal")
    for g in gagal:
        print(f"  GAGAL: {g}")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
