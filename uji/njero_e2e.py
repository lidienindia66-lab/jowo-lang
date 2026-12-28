#!/usr/bin/env python3
"""E2E fungsi njero Jowo: API gui/webkit terlihat di berkas
pustakanya sendiri, komponen GUI Jowo, badan asli di
pustaka/*/asli.jowo (nol Rust sejak v0.34.0).

Sing dibuktekake:

- Baseline beku uji/baseline_api_0_1_3.json (semua 14 extension,
  ditangkap dari tabel lama v0.1.3 sebagai riwayat): fungsi
  .jowo gui/webkit dan Tahap 3A
  data/json/tanggal/unicode kalebu alias lawas
  persis padha kajaba siji owahan jeneng sing disengaja ing Jowo
  v0.2.0, warnani_wojo dadi warnani_jowo; wiwit Tahap 3C v0.8.0
  ora ana tabel statis maneh (web/socket/http/situs/css pungkasan
  pindah menyang .jowo). Baseline lawas ora diowahi diam-diam.
- Probe drift: program Jowo dibangkitake SAKA fungsi njero iku
  dhewe, nimbali kabeh fungsi gui, webkit, lan trapan (13,
  v0.18.0; Linux lan cross Windows) mawa argumen dummy
  saben jinising lan callback mawa jeneng, dikompile Linux tanpa
  dilakokake; gui uga cross Windows yen mingw + std target ana
  (kompile saja, bukan bukti PC Windows atau Wine). Deklarasi
  baru otomatis ikut, jadi tanda tangan yang drift dari badan
  asli Jowo gagal di sini, bukan di pengguna.
- Prilaku lawas: alias baku+lawas, koersi utuh -> pecahan lan
  dhaptar<utuh> grafik, callback cekelan ditolak, pandeleng+gui
  bebarengan, variabel/fungsi lawas jeneng njero tetep mlaku,
  rapikake/peling wangun njero.
- Panolakan: njero ing kode pangguna, modul lokal, sing disarang
  (fungsi lan cekelan), -c, stdin, REPL; lan salinan JOWO_PUSTAKA
  sing rusak (blok ilang, extension ora diimpor, extension internal,
  blok kaping pindho, jinising njaba whitelist, callback wangun liya,
  utuh_lawas parameter, jeneng/alias ganda, tabrakan fungsi .jowo
  berkas dhewe lan terusan, fungsi dibusak, fungsi tanpa simbol
  runtime) — kabeh galat sakubeng pustaka rusak, dudu Bosok.
- Komponen panyurung/isian_katandha/bilah_kahanan dijalankan
  sungguhan di Xvfb, cache tidak basi saat fungsi berubah
  (tanda entri cache + jebakan rustc), dan penautan yang dipilih
  sadar: nganggo gui di Linux menautkan GTK3 bila diimpor walau
  hanya membaca tetapan, program tanpa GUI tidak.

GTK3/WebKitGTK/mingw/Xvfb sing ilang dilewati dhewe mawa sebab.
Jalankan: python3 uji/njero_e2e.py [jalur-jowo]
Binari utama dari argumen, JOWO_BIN/JOWO, atau asil/jowo.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
    or OYOD / "asil" / "jowo").resolve()
ENV = dict(os.environ, PATH=os.pathsep.join(
    p for p in os.environ.get("PATH", "").split(os.pathsep)
    if p and Path(p) != Path.home() / ".cargo/bin"))
for _k in ("JOWO_DALAN", "JOWO_PUSTAKA", "JOWO_TANPA_CACHE",
           "WOJO_DALAN", "WOJO_PUSTAKA", "WOJO_TANPA_CACHE"):
    ENV.pop(_k, None)
GAGAL, LEWATI, CACAH = [], [], 0
TARGET_WINDOWS = "x86_64-pc-windows-gnu"

# Jinising .jowo (tanpa spasi) -> jeneng varian TipeApi ing baseline.
# Sengaja ditulis maneh ing uji: iki sing nyekel drift whitelist.
JINISING = {
    "&tulisan": "RefTeks", "pecahan": "Angka", "utuh": "Utuh",
    "utuh_lawas": "UtuhLawas", "bolean": "Bool", "tulisan": "Teks", "&dhaptar<tulisan>": "RefDhaptarTulisan",
    "&dhaptar<pecahan>": "RefDhaptarPecahan",
    "dhaptar<tulisan>": "DhaptarTulisan",
    "fungsi()": "Callback",
    "fungsi(sambungan,panjaluk)": "CallbackHttp",
    "fungsi(tulisan)->tulisan": "CallbackPrentah",
    # Jinising layanan (blok njero nyusul bareng API portabel).
    "&panjaluk": "RefPanjaluk", "&sambungan": "RefSocket",
    "&panyimpen": "RefPanyimpen",
    "&dhaptar<mbokmenawa<tulisan>>": "RefDhaptarMbokTulisan",
    "asil<utuh,tulisan>": "AsilUtuh",
    "asil<tulisan,tulisan>": "AsilTulisan",
    "asil<panyimpen,tulisan>": "AsilPanyimpen",
    "asil<dhaptar<dhaptar<tulisan>>,tulisan>": "AsilBaris",
    "mbokmenawa<tulisan>": "MbokTulisan",
    # Jinising Tahap 3A data/json/tanggal/unicode.
    "&papan": "RefTabel", "papan": "Tabel",
    "&json": "RefJson", "&owahjson": "RefMutJson", "json": "Json",
    "asil<json,tulisan>": "AsilJson",
    "asil<bolean,tulisan>": "AsilKabeneran",
    "mbokmenawa<bolean>": "MbokKabeneran",
    "mbokmenawa<utuh>": "MbokUtuh",
    "mbokmenawa<pecahan>": "MbokPecahan",
    "mbokmenawa<json>": "MbokJson",
    "tanggal": "Tanggal", "asil<tanggal,tulisan>": "AsilTanggal",
    "fungsi(sambungan,panjaluk)->kosong": "CallbackHttp",
    "kosong": "Unit",
    # Jinising Tahap 3C web/socket/http/situs/css.
    "sambungan": "Sambungan", "panjaluk": "Panjaluk",
    # Jinising v0.22.0: siyap rute, WebSocket event, rerembugan
    # PG idempoten, konfigurasi.
    "fungsi()->bolean": "CallbackSiyap",
    "fungsi(sambungan,tulisan)->kosong": "CallbackWs",
    "fungsi(utuh)->bolean": "CallbackPg",
    "asil<dhaptar<tulisan>,tulisan>": "AsilDhaptarTulisan",
}
DUMMY = {
    "&tulisan": '"x"', "pecahan": "1.5", "utuh": "1",
    "bolean": "bener", "&dhaptar<tulisan>": '["x"]',
    "&dhaptar<pecahan>": "[1.5]", "fungsi()": "aksi_kosong",
    "fungsi(tulisan)->tulisan": "aksi_prentah",
}


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {str(katerangan)[:900]}"))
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


def lakokake(prentah, env=None, isian=None, cwd=None, wates=600):
    return subprocess.run([str(p) for p in prentah], capture_output=True,
                          text=True, env=dict(ENV, **(env or {})),
                          input=isian, cwd=cwd, timeout=wates)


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


def pisah(teks):
    """Pisah ing koma tataran ndhuwur (jinising ngemot <> lan ())."""
    metu, jero, saiki = [], 0, ""
    for i, aksara in enumerate(teks):
        if aksara in "<(":
            jero += 1
        elif aksara == ")" or (aksara == ">" and teks[i - 1] != "-"):
            jero -= 1
        if aksara == "," and jero == 0:
            metu.append(saiki)
            saiki = ""
        else:
            saiki += aksara
    if saiki.strip():
        metu.append(saiki)
    return [x.strip() for x in metu]


def fungsi_njero(berkas):
    """Waca blok njero saka berkas pustaka apa anane."""
    metu, ing_blok = [], False
    for baris in berkas.read_text(encoding="utf-8").splitlines():
        if re.match(r"njero _\w+:$", baris):
            ing_blok = True
            continue
        if ing_blok and baris and not baris[0].isspace():
            ing_blok = False
        if not ing_blok:
            continue
        isi = baris.strip()
        if not isi.startswith("fungsi "):
            continue
        jeneng, sisa = isi[len("fungsi "):].split("(", 1)
        jero, pungkasan = 1, None
        for i, aksara in enumerate(sisa):
            jero += (aksara == "(") - (aksara == ")")
            if jero == 0:
                pungkasan = i
                break
        params = []
        for siji in pisah(sisa[:pungkasan]):
            jeneng_param, jinising = siji.split(":", 1)
            params.append((jeneng_param.strip(),
                           re.sub(r"\s+", "", jinising)))
        buri = sisa[pungkasan + 1:].strip()
        assert buri.startswith("->"), baris
        buri = buri[2:].strip()
        lawas = None
        if " lawas " in buri:
            buri, lawas = buri.rsplit(" lawas ", 1)
        metu.append({"jeneng": jeneng.strip(), "params": params,
                     "balik": re.sub(r"\s+", "", buri),
                     "lawas": lawas.strip() if lawas else None})
    return metu


def wangun_baseline(fungsi):
    return {"jeneng": fungsi["lawas"] or fungsi["jeneng"],
            "baku": fungsi["jeneng"] if fungsi["lawas"] else None,
            "params": [JINISING.get(j, f"?{j}")
                       for _, j in fungsi["params"]],
            "balik": JINISING.get(fungsi["balik"],
                                  f"?{fungsi['balik']}")}


def program_probe(modul, fungsi):
    baris = [f"nganggo {modul}", "",
             "fungsi aksi_kosong():", '    nulis "aksi"', "",
             "fungsi aksi_prentah(isi: tulisan) -> tulisan:",
             "    mbalekake isi", ""]
    for i, d in enumerate(fungsi):
        argumen = ", ".join(DUMMY[j] for _, j in d["params"])
        baris.append(f"iki asil{i} = {modul}.{d['jeneng']}({argumen})")
    return "\n".join(baris) + "\n"


def main():
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, atau "
              "letakkan hasil bootstrap di asil/jowo)")
        return 1
    w = Path(tempfile.mkdtemp(prefix="njero-e2e-"))
    ENV["JOWO_CACHE"] = str(w / "cache-gawan")
    gtk = ana_pustaka("libgtk-3.so.0")
    webkit_ana = ana_pustaka("libwebkit2gtk-4.1.so.0")

    gui = fungsi_njero(OYOD / "pustaka" / "gui" / "utama.jowo")
    wk = fungsi_njero(OYOD / "pustaka" / "webkit" / "utama.jowo")
    berkas_trapan = OYOD / "pustaka" / "trapan" / "utama.jowo"
    trapan = fungsi_njero(berkas_trapan) if berkas_trapan.is_file() else []
    layanan = fungsi_njero(OYOD / "pustaka" / "layanan" / "utama.jowo")
    tahap3a = {
        "data": fungsi_njero(OYOD / "pustaka" / "data" / "papan.jowo"),
        "json": fungsi_njero(OYOD / "pustaka" / "lawas" / "json.jowo"),
        "tanggal": fungsi_njero(OYOD / "pustaka" / "lawas" / "tanggal.jowo"),
        "unicode": fungsi_njero(OYOD / "pustaka" / "lawas" / "unicode.jowo"),
    }
    tahap3b = {
        "proses": fungsi_njero(OYOD / "pustaka" / "lawas" / "proses.jowo"),
        "media": fungsi_njero(OYOD / "pustaka" / "media" / "utama.jowo"),
    }
    tahap3c = {
        "web": fungsi_njero(OYOD / "pustaka" / "lawas" / "jagad_maya.jowo"),
        "socket": fungsi_njero(OYOD / "pustaka" / "lawas" / "socket.jowo"),
        "http": fungsi_njero(OYOD / "pustaka" / "lawas" / "http.jowo"),
        "situs": fungsi_njero(OYOD / "pustaka" / "web" / "situs.jowo"),
        "css": fungsi_njero(OYOD / "pustaka" / "web" / "css.jowo"),
    }
    priksa("blok njero gui 160 fungsi, webkit 62, alias 8+15",
           len(gui) == 160 and len(wk) == 62
           and sum(1 for d in gui if d["lawas"]) == 8
           and sum(1 for d in wk if d["lawas"]) == 15,
           f"gui {len(gui)} webkit {len(wk)}")
    priksa("blok njero trapan 13 fungsi (v0.18.0)",
           berkas_trapan.is_file() and len(trapan) == 13,
           f"trapan {len(trapan)}"
           + ("" if berkas_trapan.is_file()
              else "; pustaka/trapan/utama.jowo ora ana"))

    # ---- Baseline beku v0.1.3 -------------------------------------------
    baseline = json.loads(
        (OYOD / "uji" / "baseline_api_0_1_3.json").read_text(encoding="utf-8"))
    # Perluasan GUI umum kanggo Kasir Windows v1.1.0 (source durung
    # rilis bahasa) nambah persis loro API gui ing pungkasan blok;
    # baseline v0.1.3 tetep beku, tambahan-e disebut wutuh ing kene.
    tambahan_gui = [
        {"jeneng": "busak_kelas", "baku": None,
         "params": ["RefTeks", "RefTeks"], "balik": "Bool"},
        {"jeneng": "tombol_kapencet", "baku": None, "params": [],
         "balik": "Teks"},
        {"jeneng": "gedhekake_jendela", "baku": None,
         "params": ["RefTeks", "Bool"], "balik": "Bool"},
        {"jeneng": "layar_kebak_jendela", "baku": None,
         "params": ["RefTeks", "Bool"], "balik": "Bool"},
    ]
    for ext, fungsi in (("gui", gui), ("webkit", wk)):
        saiki = [wangun_baseline(d) for d in fungsi]
        # Beda sing diidini saka baseline sejarah: API sing ngemot
        # jeneng lawas diganti jeneng Jowo ing v0.2.0, lan tambahan
        # gui ing ndhuwur.
        karep = [dict(d, jeneng="warnani_jowo") if d.get("jeneng") == "warnani_wojo"
                 else d for d in baseline["extension"][ext]]
        if ext == "gui":
            karep = karep + tambahan_gui
        priksa(f"fungsi {ext} .jowo persis baseline v0.1.3 + rename warnani_jowo"
               + (" + 4 API perluasan GUI" if ext == "gui" else ""),
               saiki == karep,
               next((f"{a} != {b}" for a, b in zip(saiki, karep) if a != b),
                    f"cacahe {len(saiki)} lawan {len(karep)}"))
    # Layanan pindhah menyang blok njero bareng API portabel
    # kripto/WebSocket klien/OAuth2: 47 fungsi lawas kudu persis
    # baseline (urutan diklompokake maneh ing berkas pustaka, mula
    # dibandhingake miturut jeneng). Cacah saiki 168 ing v0.29.0
    # (kalebu 8 fungsi bind/kolom bertipe SQLite/PostgreSQL
    # lan varian bebarengan njero).
    layanan_saiki = {d["jeneng"]: wangun_baseline(d) for d in layanan}
    layanan_lawas = {d["jeneng"]: d for d in baseline["extension"]["layanan"]}
    priksa("blok njero layanan 168 fungsi, 47 lawas persis baseline",
           len(layanan) == 168
           and all(layanan_saiki.get(j) == d
                   for j, d in layanan_lawas.items()),
           f"layanan {len(layanan)}; beda "
           f"{[j for j, d in layanan_lawas.items() if layanan_saiki.get(j) != d]}")
    for ext, fungsi in tahap3a.items():
        saiki = [wangun_baseline(d) for d in fungsi]
        karep = baseline["extension"][ext]
        priksa(f"fungsi {ext} .jowo persis baseline v0.1.3 (Tahap 3A)",
               saiki == karep,
               next((f"{a} != {b}" for a, b in zip(saiki, karep) if a != b),
                    f"cacahe {len(saiki)} lawan {len(karep)}"))
    # Tahap 3B: proses 23 fungsi (19 baseline + 4 API dalan
    # v0.1.5) lan media 15 fungsi saiki ing .jowo, persis baseline.
    tambahan_proses = [
        {"jeneng": "ing_windows", "baku": None, "params": [], "balik": "Bool"},
        {"jeneng": "dalan_mutlak", "baku": None, "params": ["RefTeks"],
         "balik": "Teks"},
        {"jeneng": "dalan_kanonik", "baku": None, "params": ["RefTeks"],
         "balik": "Teks"},
        {"jeneng": "dalan_padha", "baku": None,
         "params": ["RefTeks", "RefTeks"], "balik": "Bool"},
    ]
    for ext, fungsi in tahap3b.items():
        saiki = [wangun_baseline(d) for d in fungsi]
        if ext == "proses":
            # Sistem tuwuh ngluwihi baseline: 53 fungsi ing
            # v0.18.0 (proses + sistem sak paket); baseline 19 +
            # 4 API dalan kudu tetep ana persis, ora ilang/owah.
            miturut_jeneng = {d["jeneng"]: d for d in saiki}
            lawas = baseline["extension"][ext] + tambahan_proses
            priksa("fungsi proses .jowo 62, baseline v0.1.3 + 4 API dalan utuh (Tahap 3B)",
                   len(saiki) == 62
                   and all(miturut_jeneng.get(d["jeneng"]) == d
                           for d in lawas),
                   f"cacahe {len(saiki)} lawan 62; beda "
                   f"{[d['jeneng'] for d in lawas if miturut_jeneng.get(d['jeneng']) != d]}")
            continue
        karep = baseline["extension"][ext]
        priksa(f"fungsi {ext} .jowo persis baseline v0.1.3 (Tahap 3B)",
               saiki == karep,
               next((f"{a} != {b}" for a, b in zip(saiki, karep) if a != b),
                    f"cacahe {len(saiki)} lawan {len(karep)}"))
    # Tahap 3C: web 7, socket 9, css 2 persis baseline; http 68
    # (49 baseline + 6 server publik v0.21.0 + 9 v0.22.0 + 4
    # tambahan sabanjure) lan situs 24 (13 baseline + 8 v0.22.0
    # + 3 bebarengan), baseline tetep ana persis.
    cacah_3c = {"http": 68, "situs": 24}
    for ext, fungsi in tahap3c.items():
        saiki = [wangun_baseline(d) for d in fungsi]
        karep = baseline["extension"][ext]
        if ext in cacah_3c:
            miturut_jeneng = {d["jeneng"]: d for d in saiki}
            priksa(f"fungsi {ext} .jowo {cacah_3c[ext]}, baseline v0.1.3 utuh (Tahap 3C)",
                   len(saiki) == cacah_3c[ext]
                   and all(miturut_jeneng.get(d["jeneng"]) == d
                           for d in karep),
                   f"cacahe {len(saiki)} lawan {cacah_3c[ext]}; beda "
                   f"{[d['jeneng'] for d in karep if miturut_jeneng.get(d['jeneng']) != d]}")
            continue
        priksa(f"fungsi {ext} .jowo persis baseline v0.1.3 (Tahap 3C)",
               saiki == karep,
               next((f"{a} != {b}" for a, b in zip(saiki, karep) if a != b),
                    f"cacahe {len(saiki)} lawan {len(karep)}"))
    # Badan asli modul ringkas ada di pustaka/*/asli.jowo dan
    # fungsi njero di utama.jowo; tidak ada tabel statis Rust.
    priksa("badan asli pustaka Jowo ada (gui/webkit/webview2/layanan)",
           all((OYOD / "pustaka" / m / "asli.jowo").is_file()
               for m in ("gui", "webkit", "webview2", "layanan",
                         "web", "data", "sistem", "media")),
           str(sorted(p.name for p in (OYOD / "pustaka").iterdir())))

    # ---- Probe drift ------------------------------------------------------
    if not gtk:
        lewati("probe gui Linux", "libgtk-3.so.0 ora ana")
    else:
        sumber = gawe(w / "probe", "gui.jowo", program_probe("gui", gui))
        r = lakokake([JOWO, sumber, "-o", w / "probe" / "gui-app"])
        priksa("probe 160 fungsi gui kompile Linux (ora dilakokake)",
               r.returncode == 0 and (w / "probe" / "gui-app").is_file(),
               r.stdout + r.stderr)
    if not gtk or not webkit_ana:
        lewati("probe webkit Linux",
               "libgtk-3.so.0 utawa libwebkit2gtk-4.1.so.0 ora ana")
    else:
        sumber = gawe(w / "probe", "webkit.jowo", program_probe("webkit", wk))
        r = lakokake([JOWO, sumber, "-o", w / "probe" / "webkit-app"])
        priksa("probe 62 fungsi webkit kompile Linux (ora dilakokake)",
               r.returncode == 0 and (w / "probe" / "webkit-app").is_file(),
               r.stdout + r.stderr)
    if not gtk or not webkit_ana or not trapan:
        lewati("probe trapan Linux",
               "libgtk-3.so.0, libwebkit2gtk-4.1.so.0, utawa "
               "fungsi trapan ora ana")
    else:
        sumber = gawe(w / "probe", "trapan.jowo", program_probe("trapan", trapan))
        r = lakokake([JOWO, sumber, "-o", w / "probe" / "trapan-app"])
        priksa("probe 13 fungsi trapan kompile Linux (ora dilakokake)",
               r.returncode == 0 and (w / "probe" / "trapan-app").is_file(),
               r.stdout + r.stderr)
    # Cross Windows backend asli: kompile PE saja (bukan bukti
    # PC/Winlator), tanpa sysroot rustc/mingw sebagai prasyarat.
    sumber = gawe(w / "probe", "gui.jowo", program_probe("gui", gui))
    r = lakokake([JOWO, sumber, "-o", w / "probe" / "gui-win",
                  "--target", TARGET_WINDOWS])
    priksa("probe 160 fungsi gui cross Windows (kompile saja)",
           r.returncode == 0
           and (w / "probe" / "gui-win.exe").is_file(),
           r.stdout + r.stderr)
    if trapan:
        sumber = gawe(w / "probe", "trapan.jowo",
                      program_probe("trapan", trapan))
        r = lakokake([JOWO, sumber, "-o", w / "probe" / "trapan-win",
                      "--target", TARGET_WINDOWS])
        priksa("probe 13 fungsi trapan cross Windows (kompile saja)",
               r.returncode == 0
               and (w / "probe" / "trapan-win.exe").is_file(),
               r.stdout + r.stderr)
    else:
        lewati("probe trapan cross Windows", "fungsi trapan ora ana")

    # ---- Prilaku lawas ----------------------------------------------------
    sumber = gawe(w / "prilaku", "utama.jowo", '''nganggo gui
nganggo pandeleng
nganggo webkit

fungsi aksi():
    nulis "aksi"

fungsi prentah(isi: tulisan) -> tulisan:
    mbalekake isi

iki a = gui.jendela("u", "U", 800, 600)
iki b = gui.tandha("u", "t", "T")
iki c = gui.label("u", "t2", "T2")
iki d = pandeleng.isian("u", "i", "")
iki e = pandeleng.input("u", "i2", "")
iki f = gui.grafik("u", "g", "batang")
iki g = gui.atur_dhata_grafik("g", ["a", "b"], [1, 2])
iki h = gui.atur_dhata_grafik("g", ["a"], [1.5])
iki i = gui.tombol("u", "tombol", "T", aksi)
iki j = webkit.nomer_http("u") + webkit.kode_http("u") + webkit.cacah_unduhan("u")
iki k = webkit.ndhaptarake_prentah("u", "jeneng", prentah)
iki l = pandeleng.panyurung("u", "p", bener)
iki m = gui.isian_katandha("u", "jeneng", "Jeneng", "")
iki n = gui.bilah_kahanan("u", "kahanan", "Siap")
nulis gui.JEMBAR_BAKU, pandeleng.DHUWUR_BAKU, a, b, c, d, e, f, g, h, i, j, k, l, m, n
''')
    r = lakokake([JOWO, "hansip", sumber])
    priksa("alias baku+lawas, koersi utuh/dhaptar<utuh>, utuh_lawas, "
           "pandeleng+gui, komponen",
           r.returncode == 0 and "Hansip: aman" in r.stdout,
           r.stdout + r.stderr)

    sumber = gawe(w / "prilaku", "cekelan.jowo", '''nganggo gui

iki x = gui.tombol("u", "t", "T", fungsi () -> utuh: 1)
''')
    r = lakokake([JOWO, "hansip", sumber])
    priksa("callback cekelan tetep ditolak",
           r.returncode != 0
           and "callback kudu jeneng fungsi" in (r.stdout + r.stderr),
           r.stdout + r.stderr)

    sumber = gawe(w / "prilaku", "jeneng_njero.jowo", '''fungsi njero(n: utuh) -> utuh:
    mbalekake n * 2

iki njero_lawas = njero(20)
nulis njero_lawas + 2
''')
    r = lakokake([JOWO, "hansip", sumber])
    priksa("fungsi lawas jeneng njero tetep mlaku (tembung kontekstual)",
           r.returncode == 0 and "Hansip: aman" in r.stdout,
           r.stdout + r.stderr)
    sumber = gawe(w / "prilaku", "variabel_njero.jowo",
                  "iki njero = 40\nnulis njero + 2\n")
    r = lakokake([JOWO, "hansip", sumber])
    priksa("variabel lawas jeneng njero tetep mlaku",
           r.returncode == 0 and "Hansip: aman" in r.stdout,
           r.stdout + r.stderr)

    sumber = gawe(w / "prilaku", "wangun.jowo", '''nganggo _gui

njero _gui:
    fungsi tombol( jendela:&tulisan,id:&tulisan,aksi:fungsi())->bolean
    fungsi tandha(jendela: &tulisan, id: &tulisan, teks: &tulisan)->bolean   lawas   label
    fungsi berkas() -> dhaptar<tulisan> lawas berkas_diseret
    fungsi prentah(aksi: fungsi(tulisan)->tulisan) -> bolean
''')
    r = lakokake([JOWO, "rapikake", "--cithak", sumber])
    priksa("rapikake fungsi(), lawas, jinising umum + lawas, callback prentah",
           r.returncode == 0 and r.stdout == '''nganggo _gui

njero _gui:
    fungsi tombol(jendela: &tulisan, id: &tulisan, aksi: fungsi()) -> bolean
    fungsi tandha(jendela: &tulisan, id: &tulisan, teks: &tulisan) -> bolean lawas label
    fungsi berkas() -> dhaptar<tulisan> lawas berkas_diseret
    fungsi prentah(aksi: fungsi(tulisan) -> tulisan) -> bolean
''', r.stdout + r.stderr)
    r = lakokake([JOWO, "peling", "--kenceng", sumber])
    priksa("peling berkas njero tanpa peling",
           r.returncode == 0 and "ora ana peling" in r.stdout + r.stderr,
           r.stdout + r.stderr)

    # ---- Panolakan pangguna ----------------------------------------------
    blok = ('njero _gui:\n    fungsi jendela(id: &tulisan) '
            '-> bolean\n')
    kasus = [
        ("layang utama", "nganggo gui\n\n" + blok,
         "mung oleh ing berkas pustaka baku dhewe"),
        ("disarang ing fungsi",
         "fungsi f():\n    njero _gui:\n"
         "        fungsi jendela(id: &tulisan) -> bolean\n",
         "dudu ing njero fungsi, blok, utawa cekelan"),
        ("disarang ing cekelan",
         "iki f = fungsi () -> utuh:\n    njero _gui:\n"
         "        fungsi jendela(id: &tulisan) -> bolean\n"
         "    mbalekake 1\n",
         "dudu ing njero fungsi, blok, utawa cekelan"),
    ]
    for i, (jeneng, isi, tandha) in enumerate(kasus):
        sumber = gawe(w / "tolak", f"kasus{i}.jowo", isi)
        r = lakokake([JOWO, "hansip", sumber])
        priksa(f"njero pangguna ditolak Bosok: {jeneng}",
               r.returncode != 0 and tandha in r.stderr
               and "Bosok! Kode mu bosok!" in r.stderr,
               r.stdout + r.stderr)
    gawe(w / "tolak-modul", "modul.jowo", blok)
    sumber = gawe(w / "tolak-modul", "utama.jowo",
                  'nganggo "modul.jowo" dadi m\n\nnulis 1\n')
    r = lakokake([JOWO, "hansip", sumber])
    priksa("njero pangguna ditolak Bosok: modul lokal",
           r.returncode != 0
           and "mung oleh ing berkas pustaka baku dhewe" in r.stderr
           and "Bosok! Kode mu bosok!" in r.stderr,
           r.stdout + r.stderr)
    for jeneng, prentah, isian in (
            ("-c", [JOWO, "-c", blok], None),
            ("stdin", [JOWO, "-"], blok)):
        r = lakokake(prentah, isian=isian, cwd=w)
        priksa(f"njero pangguna ditolak: {jeneng}",
               r.returncode != 0
               and "mung oleh ing berkas pustaka baku dhewe" in r.stderr,
               r.stdout + r.stderr)
    r = lakokake([JOWO, "-i"], cwd=w,
                 isian="njero _gui:\n"
                       "    fungsi jendela(id: &tulisan) -> bolean\n"
                       "\n40 + 2\n")
    priksa("njero pangguna ditolak: REPL, sesi tetep urip",
           "mung oleh ing berkas pustaka baku dhewe" in r.stderr
           and "42" in r.stdout,
           r.stdout + r.stderr)

    # ---- Salinan pustaka sing rusak ---------------------------------------
    def salinan_rusak(jeneng, owahi, program=None, prentah=("hansip",)):
        d = w / f"rusak-{jeneng}"
        pustaka = d / "pustaka"
        shutil.copytree(OYOD / "pustaka", pustaka)
        owahi(pustaka)
        sumber = gawe(d, "utama.jowo",
                      program or "nganggo gui\n\nnulis gui.JEMBAR_BAKU\n")
        return lakokake([JOWO, *prentah, sumber],
                        env={"JOWO_PUSTAKA": str(pustaka)})

    def sunting(berkas, lawas, anyar):
        isi = berkas.read_text(encoding="utf-8")
        assert lawas in isi, berkas
        berkas.write_text(isi.replace(lawas, anyar, 1), encoding="utf-8")

    def priksa_rusak(jeneng, r, tandha):
        priksa(f"pustaka rusak sakubeng, dudu Bosok: {jeneng}",
               r.returncode != 0 and tandha in r.stderr
               and "pustaka baku rusak" in r.stderr
               and "Bosok!" not in r.stderr,
               r.stdout + r.stderr)

    def tanpa_blok(p):
        berkas = p / "gui" / "utama.jowo"
        isi = berkas.read_text(encoding="utf-8")
        berkas.write_text(isi[:isi.index("\nnjero _gui:\n") + 1], encoding="utf-8")
    priksa_rusak("blok gui ilang", salinan_rusak("ilang", tanpa_blok),
                 "blok 'njero' tandha tangane ora dimuat")
    priksa_rusak("extension ora diimpor berkas iku", salinan_rusak(
        "ora-diimpor",
        lambda p: sunting(p / "gui" / "utama.jowo", "\nnjero _gui:\n",
                          "\nnjero _webkit:\n")),
        "ora nyebut extension native sing diimpor berkas iki")
    priksa_rusak("blok kaping pindho", salinan_rusak(
        "kaping-pindho",
        lambda p: (p / "gui" / "utama.jowo").write_text(
            (p / "gui" / "utama.jowo").read_text(encoding="utf-8")
            + "\nnjero _gui:\n    fungsi liya() -> bolean\n",
            encoding="utf-8")),
        "kaping pindho kanggo extension '_gui'")
    priksa_rusak("blok media kaping pindho", salinan_rusak(
        "internal",
        lambda p: (p / "media" / "utama.jowo").write_text(
            (p / "media" / "utama.jowo").read_text(encoding="utf-8")
            + "\nnjero _media:\n    fungsi liya() -> bolean\n",
            encoding="utf-8"),
        program="nganggo media\n\nnulis 1\n"),
        "kaping pindho kanggo extension '_media'")
    priksa_rusak("jinising njaba whitelist", salinan_rusak(
        "jinising",
        lambda p: sunting(p / "gui" / "utama.jowo",
                          "fungsi jendela(id: &tulisan,",
                          "fungsi jendela(id: &wangun_asing,")),
        "ora ana ing whitelist extension native")
    priksa_rusak("callback wangun liya", salinan_rusak(
        "callback",
        lambda p: sunting(p / "gui" / "utama.jowo",
                          "aksi: fungsi()) -> bolean",
                          "aksi: fungsi(utuh)) -> bolean")),
        "ora ana ing whitelist extension native")
    priksa_rusak("utuh_lawas parameter", salinan_rusak(
        "utuh-lawas",
        lambda p: sunting(p / "gui" / "utama.jowo",
                          "fungsi jendela(id: &tulisan,",
                          "fungsi jendela(id: utuh_lawas,")),
        "'utuh_lawas' mung oleh dadi balen")
    priksa_rusak("jeneng ganda", salinan_rusak(
        "ganda",
        lambda p: sunting(p / "gui" / "utama.jowo", "\nnjero _gui:\n",
                          "\nnjero _gui:\n"
                          "    fungsi jendela() -> bolean\n")),
        "ing blok 'njero _gui' ganda")
    priksa_rusak("alias lawas ganda", salinan_rusak(
        "alias-ganda",
        lambda p: sunting(p / "gui" / "utama.jowo", "\nnjero _gui:\n",
                          "\nnjero _gui:\n"
                          "    fungsi label() -> bolean\n")),
        "ing blok 'njero _gui' ganda")
    priksa_rusak("tabrakan fungsi .jowo berkas dhewe", salinan_rusak(
        "tabrakan-dhewe",
        lambda p: sunting(p / "gui" / "utama.jowo", "\nnjero _gui:\n",
                          "fungsi tandha(a: &tulisan) -> bolean:\n"
                          "    mbalekake bener\n\nnjero _gui:\n")),
        "jeneng 'tandha' tabrakan")
    priksa_rusak("tabrakan terusan komponen", salinan_rusak(
        "tabrakan-terusan",
        lambda p: (p / "gui" / "komponen.jowo").write_text(
            (p / "gui" / "komponen.jowo").read_text(encoding="utf-8")
            + "\nfungsi label(a: &tulisan) -> bolean:\n"
              "    mbalekake bener\n",
            encoding="utf-8")),
        "jeneng 'label' tabrakan")
    r = salinan_rusak(
        "fungsi-dibusak",
        lambda p: sunting(p / "gui" / "utama.jowo",
                          "    fungsi jendela(id: &tulisan, judhul: "
                          "&tulisan, jembar: pecahan, dhuwur: pecahan) "
                          "-> bolean\n", ""),
        program='nganggo gui\n\niki x = gui.jendela("u", "U", 1, 1)\n')
    priksa("fungsi dibusak saka salinan: pesen cetha",
           r.returncode != 0 and "jendela" in r.stderr,
           r.stdout + r.stderr)
    r = salinan_rusak(
        "tanpa-simbol",
        lambda p: sunting(p / "gui" / "utama.jowo", "\nnjero _gui:\n",
                          "\nnjero _gui:\n"
                          "    fungsi anyar_asing() -> bolean\n"),
        prentah=("-o", "tanpa-simbol-binari"))
    priksa("fungsi tanpa simbol runtime ditolak kompile backend asli",
           r.returncode != 0 and "anyar_asing" in (r.stdout + r.stderr),
           r.stdout + r.stderr)

    # ---- Komponen Xvfb, nautake, cache ------------------------------------
    if not gtk or not shutil.which("xvfb-run", path=ENV["PATH"]):
        lewati("komponen Xvfb", "libgtk-3.so.0 utawa xvfb-run ora ana")
    else:
        sumber = gawe(w / "komponen", "utama.jowo", '''nganggo gui

fungsi uji():
    nulis "tandha:", gui.isine("jeneng_tandha")
    nulis "isian:", gui.isine("jeneng")
    nulis "kahanan:", gui.isine("kahanan")
    nulis "panyurung katon:", gui.katon("panyurung")
    gui.tutup()

nulis "jendela:", gui.jendela("utama", "Komponen", 420, 300)
nulis "isian_katandha:", gui.isian_katandha("utama", "jeneng", "Jeneng barang", "Kopi")
nulis "panyurung:", gui.panyurung("utama", "panyurung", salah)
nulis "bilah_kahanan:", gui.bilah_kahanan("utama", "kahanan", "Siap")
nulis "induk asing:", gui.isian_katandha("ora-ana", "x", "X", "")
gui.sawise(300, uji)
nulis "mlaku:", gui.mlaku()
''')
        r = lakokake([JOWO, sumber, "-o", w / "komponen" / "app"])
        r2 = (lakokake(["xvfb-run", "-a", w / "komponen" / "app"], wates=60)
              if r.returncode == 0 else None)
        weton = r2.stdout if r2 else ""
        priksa("komponen telu dilakokake ing Xvfb, gagal tanpa rollback",
               r.returncode == 0 and r2 is not None and r2.returncode == 0
               and "isian_katandha: true" in weton
               and "panyurung: true" in weton
               and "bilah_kahanan: true" in weton
               and "induk asing: false" in weton
               and "tandha: Jeneng barang" in weton
               and "isian: Kopi" in weton
               and "kahanan: Siap" in weton
               and "panyurung katon: true" in weton,
               (r.stdout + r.stderr) + (weton + r2.stderr if r2 else ""))

    if not gtk or sys.platform == "win32":
        lewati("nautake GTK3 yen diimpor", "libgtk-3.so.0 ora ana utawa Windows")
    else:
        # Jebakan rustc: penautan GTK backend asli tidak boleh
        # memanggil rustc. Bukti penautan dari ldd/byte binari.
        d = w / "nautake"
        d.mkdir(parents=True, exist_ok=True)
        tandha = d / "rustc-diundang"
        skrip = d / "rustc-jebakan"
        skrip.write_text(f'#!/bin/sh\ntouch "{tandha}"\nexit 99\n')
        skrip.chmod(0o755)
        sumber = gawe(d, "gui.jowo",
                      "nganggo gui\n\nnulis gui.JEMBAR_BAKU\n")
        r = lakokake([JOWO, sumber, "-o", d / "app-gui"],
                     env={"RUSTC": str(skrip)})
        sumber = gawe(d, "tanpa.jowo", 'nulis "halo"\n')
        r2 = lakokake([JOWO, sumber, "-o", d / "app-tanpa"],
                      env={"RUSTC": str(skrip)})
        def ldd_utawa_bita(berkas):
            if not berkas.is_file():
                return ""
            ldd = subprocess.run(["ldd", str(berkas)], text=True,
                                 capture_output=True).stdout
            return ldd + berkas.read_bytes().decode("latin1", "ignore")
        gui_bita = ldd_utawa_bita(d / "app-gui")
        tanpa_bita = ldd_utawa_bita(d / "app-tanpa")
        priksa("nganggo gui menautkan GTK3 bila diimpor, tanpa GUI tidak",
               r.returncode == 0 and r2.returncode == 0
               and not tandha.exists()
               and "libgtk-3.so.0" in gui_bita
               and "libgtk-3" not in tanpa_bita,
               (r.stdout + r.stderr + r2.stdout + r2.stderr))

    if not gtk:
        lewati("cache fungsi owah", "libgtk-3.so.0 ora ana")
    else:
        d = w / "cache-uji"
        pustaka = d / "pustaka"
        shutil.copytree(OYOD / "pustaka", pustaka)
        tandha = d / "rustc-diundang"
        skrip = d / "rustc-jebakan"
        skrip.write_text(f'#!/bin/sh\ntouch "{tandha}"\nexit 99\n')
        skrip.chmod(0o755)
        sumber = gawe(d, "utama.jowo", "nganggo gui\n\nnulis gui.JEMBAR_BAKU\n")
        env = {"JOWO_PUSTAKA": str(pustaka), "JOWO_CACHE": str(d / "cache"),
               "RUSTC": str(skrip)}
        def tandha_entri():
            folder = d / "cache" / "kompile"
            if not folder.is_dir():
                return None
            entri = [x for x in folder.iterdir()
                     if not x.name.startswith(".")]
            if len(entri) != 1:
                return ("cacah", len(entri))
            st = (entri[0] / "binari").stat()
            return (entri[0].name, st.st_ino, st.st_mtime_ns, st.st_size)
        r = lakokake([JOWO, sumber], env=env)
        tandha1 = tandha_entri()
        r2 = lakokake([JOWO, sumber], env=env)
        hit_utuh = tandha_entri() == tandha1
        # Nama parameter fungsi berubah: perilaku sama, tetapi
        # sumber modul yang dimuat berubah, cache tidak boleh basi.
        sunting(pustaka / "gui" / "utama.jowo",
                "fungsi jendela(id: &tulisan,",
                "fungsi jendela(id_jendela: &tulisan,")
        r3 = lakokake([JOWO, sumber], env=env)
        priksa("cache: hit entri utuh, fungsi berubah hasil benar, jebakan utuh",
               r.returncode == r2.returncode == r3.returncode == 0
               and r.stdout == r2.stdout == r3.stdout == "800\n"
               and hit_utuh and not tandha.exists(),
               f"tandha={tandha1} {r.stdout}{r.stderr}{r2.stdout}"
               f"{r2.stderr}{r3.stdout}{r3.stderr}")

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus, {len(GAGAL)} gagal, "
          f"{len(LEWATI)} dilewati"
          + (f"; gagal: {GAGAL}" if GAGAL else "")
          + (f"; dilewati: {LEWATI}" if LEWATI else ""))
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
