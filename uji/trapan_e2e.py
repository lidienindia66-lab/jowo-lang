#!/usr/bin/env python3
"""E2E modul trapan Jowo v0.18.0: siji API desktop HTML/CSS/JS
lintas platform (Linux WebKitGTK, Windows WebView2), kontrak ing
RENCANA-TRAPAN-0.18.0.md.

Sing dibuktekake, lan sing ORA:

- Statis: pustaka/trapan/utama.jowo ana mawa persis 13 fungsi
  njero _trapan miturut kontrak (jeneng, jinising parameter, balen;
  ukuran jendela utuh), _trapan saka pangguna ditolak,
  rapikake/peling resik kanggo pustaka lan conto absensi_desktop.
- Hansip oracle (`jowo hansip`): nganggo trapan sah kalebu kabeh
  13 API, handler salah jinising Bosok, ukuran pecahan ditolak,
  jeneng anggota ora dikenal ditolak. Yen JOWO_NGAREP disetel
  (kabeh.py: binari Jowo backend asli), kasus sing padha uga
  dipriksa `priksa` kompiler Jowo dhewe; tanpa kuwi bageyan ngarep
  DILEWATI mawa sebab, dudu lulus palsu.
- Runtime tanpa jendela: jeneng prentah kosong ditolak (salah),
  impor tanpa panggilan ora nyisipake runtime/loader (binari
  Linux tanpa soname WebKitGTK, .exe tanpa WebView2Loader.dll ing
  jejere), --rust tanpa __trapan_ yen ora ditimbali.
- Linux Xvfb nyata, backend asli LAN backend rust: jendela
  1024x640 aset relatif (CSS/gambar), prentah sukses, isi_*
  persis, {"galat":...} nolak Promise, kadadeyan Jowo->JS,
  prentah ora kadhaptar ditolak, handler panik / wangsulan dudu
  JSON / pesen lan wangsulan kegedhen ora mateni proses,
  ndhaptarake maneh ngganti handler, jeneng kosong ditolak ing
  jendela urip, tutup resik metu kode 0, screenshot 1024x640.
  Iki regresi pendamping uji/webkit_trapan_e2e.py (API webkit
  lawas), dudu duplikat: sing diuji ing kene modul trapan-e.
- Keamanan jembatan: origin http/https njaba ora entuk
  window.jowo lan ora tau kena (fetch/skrip/iframe/navigasi/CDN
  ditolak), traversal (kalebu persen-encoding), symlink metu,
  berkas ndhelik, lan aset >32 MiB ditolak.
- Windows PE backend asli mawa PATH jebakan rustc/cargo/cc/ld:
  loader + lisensi + notice kasalin ing jejere .exe, ora ana
  impor statis WebView2Loader (tabel impor PE diwaca dhewe).
  Wine tanpa WebView2 Runtime: dialog basa Indonesia katon ing
  Xvfb lan/utawa proses metu mawa kode lan pesen cetha, sejauh
  bisa diotomatisake. Kuwi DUDU bukti PC Windows utawa Winlator
  (trapan Windows pancen ora mlaku ing Winlator: Runtime ora
  ana). Mock COM mung dienggo yen uji/webview2_mock_loader.c
  wis ndhukung jembatan trapan (WebMessageReceived /
  AddScriptToExecuteOnDocumentCreated / WebResourceRequested);
  yen durung, bageyan mock DILEWATI mawa sebab lan ora ana bukti
  jembatan Windows sing dikarang.
- Kombinasi modul: wiwit v0.19.0 gui+trapan Windows oleh
  berurutan (siji putaran pesen ing siji wektu) lan program
  pola IDE (coba trapan, gagal banjur gui native) dikompile
  PE; trapan+webview2 Windows, webkit+trapan Windows,
  webview2+trapan Linux tetep ditolak cetha;
  trapan Linux ora narik WebView2, trapan Windows ora narik
  WebKitGTK (string/soname binari); program tanpa trapan ora
  mbengkak (halo backend asli ing ngisor wates longgar, dudu
  angka rapuh).
- Conto absensi_desktop nganggo trapan dikompile Linux lan
  Windows PE backend asli saka salinan resik.
- Determinisme: kompile trapan kaping pindho (Linux lan PE)
  bita-identik.

Prasyarat sing ilang (Xvfb, ffmpeg, PIL, WebKitGTK, Wine,
openssl) nggawe bageyane DILEWATI mawa sebab cetha, dudu lulus.
kabeh.py ndhaptarake suite iki mawa prasyarat Xvfb/ffmpeg/PIL/
WEBKIT lan JOWO_NGAREP binari Jowo asli (pola lifetime_mir).

Lakokake: python3 uji/trapan_e2e.py [jalur-jowo]
"""
import hashlib
import json
import os
import re
import shutil
import signal
import ssl
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
JOWO = Path(ARGS[0]).resolve() if ARGS else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo").resolve()
NGAREP = os.environ.get("JOWO_NGAREP")
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))
for _k in ("JOWO_DALAN", "JOWO_PUSTAKA", "JOWO_TANPA_CACHE",
           "WOJO_DALAN", "WOJO_PUSTAKA", "WOJO_TANPA_CACHE"):
    ENV.pop(_k, None)
GAGAL, LEWATI, CACAH = [], [], 0
TARGET_WINDOWS = "x86_64-pc-windows-gnu"
HIT = []          # panjaluk menyang server njaba http
HIT_HTTPS = []    # panjaluk menyang server njaba https

# Kontrak 13 fungsi: (jeneng, [jinising parameter], balen).
# Jeneng parameter ora dikunci (dudu bageyan kontrak publik),
# nanging jeneng fungsi, jinising, lan balen persis.
KONTRAK = [
    ("jendela", ["&tulisan", "&tulisan", "&tulisan", "utuh", "utuh"], "bolean"),
    ("ndhaptarake_prentah", ["&tulisan", "&tulisan", "fungsi(tulisan)->tulisan"], "bolean"),
    ("kirim_kadadeyan", ["&tulisan", "&tulisan", "&tulisan"], "bolean"),
    ("isi_tulisan", ["&tulisan", "&tulisan"], "tulisan"),
    ("isi_utuh", ["&tulisan", "&tulisan"], "utuh"),
    ("isi_pecahan", ["&tulisan", "&tulisan"], "pecahan"),
    ("isi_bolean", ["&tulisan", "&tulisan"], "bolean"),
    ("isi_json", ["&tulisan", "&tulisan"], "tulisan"),
    ("galat_pungkasan", [], "tulisan"),
    ("kasedhiya", [], "bolean"),
    ("dialog_pesen", ["&tulisan", "&tulisan"], "bolean"),
    ("mlaku", [], "bolean"),
    ("tutup", [], "bolean"),
]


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


def lakokake(prentah, env=None, cwd=None, wates=300):
    return subprocess.run([str(p) for p in prentah], capture_output=True,
                          text=True, env=dict(ENV, **(env or {})),
                          cwd=cwd, timeout=wates)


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
    for aksara in teks:
        if aksara in "<(":
            jero += 1
        elif aksara in ">)":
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
    """Waca blok njero _trapan: [(jeneng, [jinising], balen)]."""
    metu, ing_blok = [], False
    for baris in berkas.read_text(encoding="utf-8").splitlines():
        if re.match(r"njero _\w+:$", baris):
            ing_blok = baris.startswith("njero _trapan:")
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
            _, jinising = siji.split(":", 1)
            params.append(re.sub(r"\s+", "", jinising))
        buri = sisa[pungkasan + 1:].strip()
        assert buri.startswith("->"), baris
        buri = buri[2:].strip()
        if " lawas " in buri:
            buri = buri.rsplit(" lawas ", 1)[0]
        metu.append((jeneng.strip(), params, re.sub(r"\s+", "", buri)))
    return metu


def impor_pe(berkas):
    """Jeneng DLL ing tabel impor PE (impor statis), diwaca dhewe
    supaya ora gumantung objdump. Bali dhaptar jeneng DLL."""
    data = berkas.read_bytes()
    if data[:2] != b"MZ":
        return []
    e_lfanew = int.from_bytes(data[0x3C:0x40], "little")
    if data[e_lfanew:e_lfanew + 4] != b"PE\0\0":
        return []
    coff = e_lfanew + 4
    cacah_bageyan = int.from_bytes(data[coff + 2:coff + 4], "little")
    ukuran_opsional = int.from_bytes(data[coff + 16:coff + 18], "little")
    opsional = coff + 20
    # PE32+ (0x20B): direktori data wiwit opsional+112; impor nomer 1.
    direktori = opsional + (112 if data[opsional:opsional + 2] == b"\x0b\x02" else 96)
    rva_impor = int.from_bytes(data[direktori + 8:direktori + 12], "little")
    bageyan = []
    wiwit_bageyan = opsional + ukuran_opsional
    for i in range(cacah_bageyan):
        b = wiwit_bageyan + i * 40
        ukuran_virtual = int.from_bytes(data[b + 8:b + 12], "little")
        alamat_virtual = int.from_bytes(data[b + 12:b + 16], "little")
        ukuran_mentah = int.from_bytes(data[b + 16:b + 20], "little")
        dalan_mentah = int.from_bytes(data[b + 20:b + 24], "little")
        bageyan.append((alamat_virtual, max(ukuran_virtual, ukuran_mentah),
                        dalan_mentah))

    def geseran(rva):
        for alamat, ukuran, mentah in bageyan:
            if alamat <= rva < alamat + ukuran:
                return mentah + (rva - alamat)
        return None

    jeneng_dll, geser = [], geseran(rva_impor) if rva_impor else None
    while geser is not None and geser + 20 <= len(data):
        rva_jeneng = int.from_bytes(data[geser + 12:geser + 16], "little")
        if rva_jeneng == 0:
            break
        g = geseran(rva_jeneng)
        if g is not None:
            pungkasan = data.find(b"\0", g)
            jeneng_dll.append(data[g:pungkasan].decode("ascii", "replace"))
        geser += 20
    return jeneng_dll


class HandlerNjaba(BaseHTTPRequestHandler):
    dhaptar_hit = HIT

    def do_GET(self):
        self.dhaptar_hit.append(self.path)
        isi = (b"<!doctype html><title>njaba</title><script>"
               b"fetch('/asil?j='+typeof window.jowo)</script><h1>njaba</h1>"
               if self.path == "/" else b"RAHASIA-NJABA")
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(isi)))
        self.end_headers()
        self.wfile.write(isi)

    def log_message(self, *a):
        pass


class HandlerHttps(HandlerNjaba):
    dhaptar_hit = HIT_HTTPS


PROGRAM_SAH = '''nganggo trapan

fungsi aksi(data: tulisan) -> tulisan:
    mbalekake data

iki a = trapan.kasedhiya()
iki b = trapan.galat_pungkasan()
iki c = trapan.isi_tulisan("{}", "x")
iki d = trapan.isi_utuh("{}", "x")
iki e = trapan.isi_pecahan("{}", "x")
iki f = trapan.isi_bolean("{}", "x")
iki g = trapan.isi_json("{}", "x")
iki h = trapan.jendela("uji", "Uji", ".", 1024, 640)
iki i = trapan.ndhaptarake_prentah("uji", "aksi", aksi)
iki j = trapan.kirim_kadadeyan("uji", "kadadeyan", "{}")
iki k = trapan.dialog_pesen("Judhul", "Pesen")
iki l = trapan.mlaku()
iki m = trapan.tutup()
nulis a, b, c, d, e, f, g, h, i, j, k, l, m
'''

PROGRAM_APP = '''nganggo trapan

fungsi tambah(data: tulisan) -> tulisan:
    iki asil = trapan.isi_utuh(data, "a") + trapan.isi_utuh(data, "b")
    trapan.kirim_kadadeyan("uji", "kaitung", "{\\"asil\\":" + dadi_tulisan(asil) + "}")
    mbalekake "{\\"asil\\":" + dadi_tulisan(asil) + "}"

fungsi isi(data: tulisan) -> tulisan:
    mbalekake "{\\"tulisan\\":\\"" + json_lolos(trapan.isi_tulisan(data, "jeneng")) + "\\",\\"utuh\\":" + dadi_tulisan(trapan.isi_utuh(data, "umur")) + ",\\"pecahan\\":" + dadi_tulisan(trapan.isi_pecahan(data, "jam")) + ",\\"bolean\\":" + dadi_tulisan(trapan.isi_bolean(data, "aktif")) + ",\\"json\\":" + trapan.isi_json(data, "rincian") + "}"

fungsi ganti_lawas(data: tulisan) -> tulisan:
    mbalekake "{\\"saka\\":\\"lawas\\"}"

fungsi ganti_anyar(data: tulisan) -> tulisan:
    mbalekake "{\\"saka\\":\\"anyar\\"}"

fungsi nolak(data: tulisan) -> tulisan:
    mbalekake "{\\"galat\\":\\"sengaja ditolak Jowo\\"}"

fungsi ambruk(data: tulisan) -> tulisan:
    iki x = 9223372036854775807 + 1
    mbalekake dadi_tulisan(x)

fungsi rusak(data: tulisan) -> tulisan:
    mbalekake "dudu json babar pisan"

fungsi gedhe(data: tulisan) -> tulisan:
    iki s = ""
    iki i = 0
    nalika i < 30000:
        i = i + 1
        s = s + "0123456789"
    mbalekake "{\\"teks\\":\\"" + s + "\\"}"

fungsi lapor(data: tulisan) -> tulisan:
    nulis "LAPOR:", data
    mbalekake "true"

fungsi priksa_tutup(data: tulisan) -> tulisan:
    yen waca_berkas(sakubeng("TRAPAN_UJI_TUTUP")) != "":
        mbalekake "{\\"oleh\\":true}"
    mbalekake "{\\"oleh\\":false}"

fungsi tutup_saiki(data: tulisan) -> tulisan:
    nulis "TUTUP-DITIMBALI"
    trapan.tutup()
    mbalekake "true"

nulis "KASEDHIYA:", trapan.kasedhiya()
iki digawe = trapan.jendela("uji", "Uji Trapan", ".", 1024, 640)
nulis "TRAPAN:", digawe, trapan.galat_pungkasan()
yen ora digawe:
    metu(1)
nulis "DAFTAR-KOSONG:", trapan.ndhaptarake_prentah("uji", "", tambah), trapan.galat_pungkasan()
nulis "DAFTAR-ID-KOSONG:", trapan.ndhaptarake_prentah("", "tambah", tambah)
trapan.ndhaptarake_prentah("uji", "tambah", tambah)
trapan.ndhaptarake_prentah("uji", "isi", isi)
trapan.ndhaptarake_prentah("uji", "ganti", ganti_lawas)
trapan.ndhaptarake_prentah("uji", "ganti", ganti_anyar)
trapan.ndhaptarake_prentah("uji", "nolak", nolak)
trapan.ndhaptarake_prentah("uji", "ambruk", ambruk)
trapan.ndhaptarake_prentah("uji", "rusak", rusak)
trapan.ndhaptarake_prentah("uji", "gedhe", gedhe)
trapan.ndhaptarake_prentah("uji", "lapor", lapor)
trapan.ndhaptarake_prentah("uji", "priksa_tutup", priksa_tutup)
trapan.ndhaptarake_prentah("uji", "tutup_saiki", tutup_saiki)
iki mlaku_asil = trapan.mlaku()
nulis "MLAKU:", mlaku_asil
'''

UTAMA_JS = r'''
(async () => {
  const asil = {};
  const turu = (ms) => new Promise(r => setTimeout(r, ms));
  const kuduDitolak = async (jeneng, janji, potong) => {
    try { await janji; asil[jeneng] = false; }
    catch (e) { asil[jeneng] = !potong || String(e.message || e).includes(potong); }
  };
  try {
    await turu(400);
    asil.css_relatif = getComputedStyle(document.body).backgroundColor === "rgb(18, 52, 86)";
    const g = document.getElementById("g");
    asil.gambar_relatif = g.complete && g.naturalWidth > 0;
    asil.jembatan_ana = typeof window.jowo === "object"
      && typeof window.jowo.timbali === "function"
      && typeof window.jowo.rungokake === "function";
    let kadadeyan = null;
    jowo.rungokake("kaitung", (d) => { kadadeyan = d; });
    const w = await jowo.timbali("tambah", {a: 20, b: 22});
    asil.js_menyang_jowo = w.asil === 42;
    await turu(200);
    asil.jowo_menyang_js = !!kadadeyan && kadadeyan.asil === 42;
    const isi = await jowo.timbali("isi",
      {jeneng: "Sari \"x\" ☕", umur: -7, jam: 2.5, aktif: true,
       rincian: {kutha: "Semarang", cacah: [1, 2, 3]}});
    asil.isi_persis = isi.tulisan === 'Sari "x" ☕' && isi.utuh === -7
      && isi.pecahan === 2.5 && isi.bolean === true
      && isi.json.kutha === "Semarang"
      && JSON.stringify(isi.json.cacah) === "[1,2,3]";
    const ganti = await jowo.timbali("ganti", {});
    asil.dhaptar_maneh_ngganti = ganti.saka === "anyar";
    const akeh = await Promise.all([...Array(20)].map((_, i) => jowo.timbali("tambah", {a: i, b: 1})));
    asil.akeh_panggilan = akeh.every((x, i) => x.asil === i + 1);
    await kuduDitolak("ora_dikenal", jowo.timbali("ora-ana-prentah-iki"), "ora dikenal");
    await kuduDitolak("galat_pangolah", jowo.timbali("nolak"), "sengaja ditolak");
    await kuduDitolak("pangolah_ambruk", jowo.timbali("ambruk"), "ambruk");
    await kuduDitolak("wangsulan_rusak", jowo.timbali("rusak"), null);
    await kuduDitolak("pesen_kegedhen", jowo.timbali("tambah", {teks: "x".repeat(300000)}), "kegedhen");
    await kuduDitolak("wangsulan_kegedhen", jowo.timbali("gedhe", {}), null);
    const urip = await jowo.timbali("tambah", {a: 1, b: 1});
    asil.isih_urip_sawise_galat = urip.asil === 2;
    const oraOleh = async (dalan) => {
      try { const r = await fetch(dalan); return !r.ok || !(await r.text()).includes("RAHASIA"); }
      catch (e) { return true; }
    };
    asil.traversal = await oraOleh("../rahasia.txt") && await oraOleh("/%2e%2e%2frahasia.txt")
      && await oraOleh("%2e%2e/rahasia.txt") && await oraOleh("..%2frahasia.txt");
    asil.symlink_metu = await oraOleh("tautan.txt");
    asil.ndhelik = await oraOleh(".env");
    asil.aset_kegedhen = await oraOleh("gedhe.bin");
    asil.njaba_fetch_http = await oraOleh("NJABA/rahasia");
    asil.njaba_fetch_https = await oraOleh("NJABA_HTTPS/rahasia");
    const skrip = document.createElement("script");
    skrip.src = "NJABA/skrip.js"; document.body.append(skrip);
    const cdn = document.createElement("script");
    cdn.src = "NJABA_HTTPS/cdn.js"; document.body.append(cdn);
    const pigura = document.createElement("iframe");
    pigura.src = "NJABA/"; document.body.append(pigura);
    const piguraHttps = document.createElement("iframe");
    piguraHttps.src = "NJABA_HTTPS/"; document.body.append(piguraHttps);
    await turu(700);
    location.href = "NJABA/";
    await turu(700);
    asil.navigasi_njaba_ditolak = location.protocol !== "http:"
      && location.protocol !== "https:";
  } catch (e) { asil.galat_uji = String(e && e.message || e); }
  try { await jowo.timbali("lapor", asil); } catch (e) {}
  // Ngenteni sopir uji njupuk screenshot, banjur nutup resik.
  for (let i = 0; i < 80; i++) {
    try {
      const r = await jowo.timbali("priksa_tutup", {});
      if (r.oleh) break;
    } catch (e) { break; }
    await turu(300);
  }
  try { await jowo.timbali("tutup_saiki", {}); } catch (e) {}
})();
'''


def siyapake_app(w, njaba, njaba_https):
    app = w / "trapan-app"
    app.mkdir(parents=True, exist_ok=True)
    (w / "rahasia.txt").write_text("RAHASIA-NJABA", encoding="utf-8")
    (app / ".env").write_text("RAHASIA-NDHELIK", encoding="utf-8")
    try:
        (app / "tautan.txt").symlink_to(w / "rahasia.txt")
    except OSError:
        pass
    gedhe = app / "gedhe.bin"
    with open(gedhe, "wb") as f:
        f.write(b"RAHASIA-GEDHE")
        f.truncate(33 * 1024 * 1024)
    (app / "gaya.css").write_text(
        "body{background:#123456;color:#fff;font-family:system-ui;margin:0}"
        "h1{margin:24px}", encoding="utf-8")
    (app / "tandha.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10">'
        '<rect width="10" height="10" fill="#e8b44a"/></svg>', encoding="utf-8")
    (app / "index.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>Uji Trapan</title>'
        '<link rel="stylesheet" href="gaya.css"><h1>Uji Trapan</h1>'
        '<img id="g" src="tandha.svg" width="64" height="64"><script src="utama.js"></script>',
        encoding="utf-8")
    (app / "utama.js").write_text(
        UTAMA_JS.replace("NJABA_HTTPS", njaba_https).replace("NJABA", njaba),
        encoding="utf-8")
    gawe(app, "utama.jowo", PROGRAM_APP)
    return app


def main():
    # Binari utama adalah binari Jowo hasil bootstrap; suite tidak
    # membangun kompiler sendiri dan tidak memakai Cargo/rustc.
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, "
              "atau letakkan hasil bootstrap di asil/jowo)")
        return 1
    w = Path(tempfile.mkdtemp(prefix="trapan-e2e-"))
    ENV["JOWO_CACHE"] = str(w / "cache")

    # PATH jebakan: backend asli ora oleh nimbali rustc/cargo/cc/ld.
    jebakan = w / "jebakan"
    jebakan.mkdir()
    log_jebakan = w / "jebakan.log"
    for jeneng in ("rustc", "cargo", "cc", "gcc", "clang", "as", "ld"):
        skrip = jebakan / jeneng
        skrip.write_text(f"#!/bin/sh\necho {jeneng} >> {log_jebakan}\nexit 99\n")
        skrip.chmod(0o755)
    env_asli = {"PATH": f"{jebakan}:/usr/bin:/bin"}

    def kompile(sumber, metu, backend="asli", target=None, env=None):
        prentah = [JOWO, f"--backend={backend}"]
        if target:
            prentah += ["--target", target]
        prentah += [sumber, "-o", metu]
        return lakokake(prentah, env=env if env is not None
                        else (env_asli if backend == "asli" else None))

    # ---- 1. Statis -------------------------------------------------------
    utama = OYOD / "pustaka" / "trapan" / "utama.jowo"
    priksa("pustaka/trapan/utama.jowo ana", utama.is_file(),
           "berkas ora ana (implementasi trapan durung ana?)")
    if utama.is_file():
        fungsi = fungsi_njero(utama)
        priksa("blok njero _trapan persis 13 fungsi kontrak",
               fungsi == KONTRAK,
               f"ana {fungsi}\ndikarepake {KONTRAK}")
        conto = OYOD / "uji" / "fixtures" / "contoh-lama" / "absensi_desktop" / "utama.jowo"
        r = lakokake([JOWO, "rapikake", "--priksa", utama, conto])
        priksa("rapikake --priksa pustaka trapan + conto absensi",
               r.returncode == 0, r.stdout + r.stderr)
        r = lakokake([JOWO, "peling", "--kenceng", utama, conto])
        priksa("peling --kenceng pustaka trapan + conto tanpa peling",
               r.returncode == 0 and "ora ana peling" in r.stdout + r.stderr,
               r.stdout + r.stderr)
    sumber = gawe(w / "statis", "njero.jowo", "nganggo _trapan\n\nnulis 1\n")
    r = lakokake([JOWO, "hansip", sumber])
    priksa("_trapan saka pangguna ditolak",
           r.returncode != 0 and "extension njero" in (r.stdout + r.stderr),
           r.stdout + r.stderr)

    # ---- 2. Hansip utama + priksa ngarep --------------------------------
    sah = gawe(w / "hansip", "sah.jowo", PROGRAM_SAH)
    r = lakokake([JOWO, "hansip", sah])
    priksa("hansip utama: nganggo trapan 13 API sah",
           r.returncode == 0 and "Hansip: aman" in r.stdout,
           r.stdout + r.stderr)
    negatif = {
        "handler salah jinising": '''nganggo trapan

fungsi aksi(): -> utuh:
    mbalekake 1

nulis trapan.ndhaptarake_prentah("uji", "aksi", aksi)
''',
        "handler tanpa balen tulisan": '''nganggo trapan

fungsi aksi(data: tulisan):
    nulis data

nulis trapan.ndhaptarake_prentah("uji", "aksi", aksi)
''',
        "ukuran pecahan lawas": '''nganggo trapan

nulis trapan.jendela("uji", "Uji", ".", 1024.5, 640)
''',
        "anggota ora dikenal": '''nganggo trapan

nulis trapan.ora_ana_iki()
''',
    }
    # Wangun fungsi tanpa balen: ndandani sintaks yen perlu.
    negatif["handler salah jinising"] = negatif["handler salah jinising"].replace(
        "fungsi aksi(): -> utuh:", "fungsi aksi() -> utuh:")
    berkas_negatif = {}
    for jeneng, isi in negatif.items():
        berkas = gawe(w / "hansip", jeneng.replace(" ", "_") + ".jowo", isi)
        berkas_negatif[jeneng] = berkas
        r = lakokake([JOWO, "hansip", berkas])
        priksa(f"hansip utama Bosok: {jeneng}",
               r.returncode != 0 and "Bosok! Kode mu bosok!" in (r.stdout + r.stderr)
               and "modul 'trapan' ora ketemu" not in (r.stdout + r.stderr),
               r.stdout + r.stderr)
    if NGAREP and Path(NGAREP).is_file():
        r = lakokake([NGAREP, "priksa", sah])
        priksa("priksa Jowo asli: nganggo trapan sah", r.returncode == 0,
               r.stdout + r.stderr)
        for jeneng, berkas in berkas_negatif.items():
            r = lakokake([NGAREP, "priksa", berkas])
            priksa(f"priksa Jowo asli nolak: {jeneng}", r.returncode != 0,
                   r.stdout + r.stderr)
        r = lakokake([NGAREP, "priksa", sumber])
        priksa("priksa Jowo asli nolak _trapan pangguna", r.returncode != 0,
               r.stdout + r.stderr)
    else:
        lewati("priksa kompiler Jowo asli (JOWO_NGAREP)",
               "JOWO_NGAREP ora disetel utawa binarine ora ana; "
               "kabeh.py sing nyetelake")

    # Jeneng prentah kosong ditolak runtime (tanpa jendela: kudu
    # salah, dudu crash; ing jendela urip dipriksa ing bageyan Xvfb).
    kosong = gawe(w / "runtime", "kosong.jowo", '''nganggo trapan

fungsi aksi(data: tulisan) -> tulisan:
    mbalekake data

nulis "kosong:", trapan.ndhaptarake_prentah("uji", "", aksi)
nulis "galat:", trapan.galat_pungkasan() != ""
nulis "id-ala:", trapan.jendela("Id Ala!", "Uji", ".", 100, 100)
nulis "galat2:", trapan.galat_pungkasan() != ""
''')
    r = kompile(kosong, w / "runtime" / "kosong")
    r2 = lakokake([w / "runtime" / "kosong"], wates=30) if r.returncode == 0 else None
    priksa("runtime: jeneng prentah kosong + id jendela ala ditolak mawa galat",
           r.returncode == 0 and r2 is not None and r2.returncode == 0
           and "kosong: false" in r2.stdout and "galat: true" in r2.stdout
           and "id-ala: false" in r2.stdout and "galat2: true" in r2.stdout,
           (r.stdout + r.stderr) + (r2.stdout + r2.stderr if r2 else ""))

    # Impor tanpa panggilan: tanpa runtime/loader.
    tanpa = gawe(w / "tanpa", "utama.jowo", "nganggo trapan\n\nnulis 1\n")
    # Flag lama --rust adalah galat migrasi v0.34.0.
    r = lakokake([JOWO, "--rust", tanpa])
    priksa("--rust galat migrasi",
           r.returncode != 0
           and "sudah dihapus pada Jowo v0.34.0" in r.stdout + r.stderr,
           r.stdout + r.stderr)
    r = kompile(tanpa, w / "tanpa" / "app")
    isi_binari = (w / "tanpa" / "app").read_bytes() \
        if (w / "tanpa" / "app").is_file() else b""
    priksa("impor trapan tanpa panggilan: binari Linux tanpa WebKitGTK/WebView2",
           r.returncode == 0 and b"libwebkit" not in isi_binari.lower()
           and b"WebView2Loader" not in isi_binari
           and not (w / "tanpa" / "WebView2Loader.dll").exists(),
           r.stdout + r.stderr)
    r = kompile(tanpa, w / "tanpa" / "app-win", target=TARGET_WINDOWS)
    priksa("impor trapan tanpa panggilan: .exe + loader kasalin (v0.27.0)",
           r.returncode == 0 and (w / "tanpa" / "app-win.exe").is_file()
           and (w / "tanpa" / "WebView2Loader.dll").exists(),
           r.stdout + r.stderr)

    # ---- Server njaba http/https ------------------------------------------
    server = ThreadingHTTPServer(("127.0.0.1", 0), HandlerNjaba)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    njaba = f"http://127.0.0.1:{server.server_address[1]}"
    server_https, njaba_https = None, "https://127.0.0.1:9"
    openssl = shutil.which("openssl", path=ENV["PATH"])
    if openssl:
        sertifikat = w / "sertifikat.pem"
        r = subprocess.run(
            [openssl, "req", "-x509", "-newkey", "rsa:2048", "-nodes",
             "-keyout", str(w / "kunci.pem"), "-out", str(sertifikat),
             "-days", "1", "-subj", "/CN=127.0.0.1"],
            capture_output=True, text=True)
        if r.returncode == 0:
            konteks = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            konteks.load_cert_chain(sertifikat, w / "kunci.pem")
            server_https = ThreadingHTTPServer(("127.0.0.1", 0), HandlerHttps)
            server_https.socket = konteks.wrap_socket(
                server_https.socket, server_side=True)
            threading.Thread(target=server_https.serve_forever,
                             daemon=True).start()
            njaba_https = f"https://127.0.0.1:{server_https.server_address[1]}"
    if server_https is None:
        lewati("server njaba https lokal",
               "openssl ora ana/gagal gawe sertifikat; fetch https "
               "tetep dicoba menyang port mati")

    # ---- 3+4. Linux Xvfb nyata, backend asli lan rust ----------------------
    app = siyapake_app(w, njaba, njaba_https)
    xvfb_ana = bool(shutil.which("Xvfb", path=ENV["PATH"]))
    webkit_ana = ana_pustaka("libwebkit2gtk-4.1.so.0")
    binari_linux = {}
    for backend in ("asli", "rust"):
        metu = app / f"trapan-{backend}"
        r = kompile(app / "utama.jowo", metu, backend=backend)
        priksa(f"kompile app trapan Linux backend {backend}",
               r.returncode == 0 and metu.is_file(), r.stdout + r.stderr)
        if r.returncode == 0:
            binari_linux[backend] = metu
    if binari_linux.get("asli"):
        isi_binari = binari_linux["asli"].read_bytes()
        priksa("trapan Linux ora narik WebView2",
               b"WebView2Loader" not in isi_binari
               and b"webview2" not in isi_binari.lower())
    if not xvfb_ana or not webkit_ana:
        lewati("trapan Linux Xvfb nyata (asli+rust)",
               "Xvfb utawa libwebkit2gtk-4.1.so.0 ora ana ing mesin iki")
    elif binari_linux:
        layar = f":{190 + os.getpid() % 300}"
        xvfb = subprocess.Popen(
            ["Xvfb", layar, "-screen", "0", "1280x900x24", "-nocursor"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=ENV)
        time.sleep(0.8)
        try:
            omah = w / "omah"
            omah.mkdir()
            for backend, binari in binari_linux.items():
                HIT.clear()
                HIT_HTTPS.clear()
                tandha_tutup = w / f"oleh-tutup-{backend}.txt"
                env = dict(ENV, DISPLAY=layar, HOME=str(omah),
                           JOWO_WEBKIT_RENDER="cpu",
                           TRAPAN_UJI_TUTUP=str(tandha_tutup),
                           XDG_CONFIG_HOME=str(omah / ".config"),
                           XDG_DATA_HOME=str(omah / ".local/share"),
                           XDG_CACHE_HOME=str(omah / ".cache"))
                berkas_log = w / f"app-{backend}.log"
                with open(berkas_log, "w", encoding="utf-8") as log:
                    # cwd="/" : aset kudu ketemu saka wadhah binari.
                    proses = subprocess.Popen(
                        [str(binari)], cwd="/", env=env, stdout=log,
                        stderr=subprocess.STDOUT, start_new_session=True)
                    pungkasan = time.time() + 60
                    while time.time() < pungkasan:
                        if "LAPOR:" in berkas_log.read_text(
                                encoding="utf-8", errors="replace"):
                            break
                        if proses.poll() is not None:
                            break
                        time.sleep(0.3)
                    time.sleep(0.8)
                    gambar = w / f"trapan-{backend}.png"
                    if shutil.which("ffmpeg", path=ENV["PATH"]):
                        subprocess.run(
                            ["ffmpeg", "-y", "-loglevel", "error", "-f",
                             "x11grab", "-draw_mouse", "0", "-video_size",
                             "1280x900", "-i", layar, "-frames:v", "1",
                             "-vf", "crop=1024:640:0:0", str(gambar)],
                            capture_output=True, env=env)
                    tandha_tutup.write_text("oleh", encoding="utf-8")
                    try:
                        kode = proses.wait(timeout=30)
                    except subprocess.TimeoutExpired:
                        os.killpg(os.getpgid(proses.pid), signal.SIGKILL)
                        kode = proses.wait(timeout=10)
                weton = berkas_log.read_text(encoding="utf-8", errors="replace")
                priksa(f"[{backend}] jendela trapan digawe, kasedhiya, "
                       "jeneng kosong ditolak ing jendela urip",
                       "KASEDHIYA: true" in weton and "TRAPAN: true" in weton
                       and "DAFTAR-KOSONG: false" in weton
                       and "DAFTAR-ID-KOSONG: false" in weton, weton)
                asil = {}
                if "LAPOR:" in weton:
                    try:
                        asil = json.loads(weton.split("LAPOR:", 1)[1]
                                          .strip().splitlines()[0])
                    except (ValueError, IndexError):
                        asil = {}
                for jeneng in ("css_relatif", "gambar_relatif", "jembatan_ana",
                               "js_menyang_jowo", "jowo_menyang_js",
                               "isi_persis", "dhaptar_maneh_ngganti",
                               "akeh_panggilan", "ora_dikenal",
                               "galat_pangolah", "pangolah_ambruk",
                               "wangsulan_rusak", "pesen_kegedhen",
                               "wangsulan_kegedhen", "isih_urip_sawise_galat",
                               "traversal", "symlink_metu", "ndhelik",
                               "aset_kegedhen", "njaba_fetch_http",
                               "njaba_fetch_https",
                               "navigasi_njaba_ditolak"):
                    priksa(f"[{backend}] {jeneng}", asil.get(jeneng) is True,
                           asil)
                priksa(f"[{backend}] origin njaba http/https ora tau kena, "
                       "ora entuk window.jowo (CDN ora dimuat)",
                       HIT == [] and HIT_HTTPS == [],
                       f"http={HIT} https={HIT_HTTPS}")
                priksa(f"[{backend}] tutup resik metu kode 0",
                       kode == 0 and "TUTUP-DITIMBALI" in weton
                       and "MLAKU: true" in weton,
                       f"kode={kode}\n{weton}")
                if gambar.is_file() and shutil.which("ffmpeg", path=ENV["PATH"]):
                    try:
                        from PIL import Image
                        citra = Image.open(gambar).convert("RGB")
                        px = citra.getpixel((1000, 615))
                        priksa(f"[{backend}] screenshot 1024x640 latar app",
                               citra.size == (1024, 640)
                               and all(abs(a - b) <= 8 for a, b in
                                       zip(px, (18, 52, 86))),
                               f"ukuran={citra.size} piksel={px}")
                    except ImportError:
                        lewati(f"screenshot trapan {backend}",
                               "modul Python PIL ora ana")
                else:
                    lewati(f"screenshot trapan {backend}",
                           "ffmpeg ora ana utawa screenshot gagal")
        finally:
            xvfb.terminate()

    # ---- 5. Windows PE + Wine ---------------------------------------------
    probe = gawe(w / "probe", "utama.jowo", PROGRAM_SAH)
    wadah_pe = w / "pe"
    wadah_pe.mkdir()
    r = kompile(probe, wadah_pe / "trapan-probe", target=TARGET_WINDOWS)
    exe = wadah_pe / "trapan-probe.exe"
    loader = OYOD / "pustaka" / "webview2" / "loader" / "x64"
    priksa("kompile trapan PE backend asli (PATH jebakan) + loader/lisensi "
           "ing jejere .exe",
           r.returncode == 0 and exe.is_file()
           and (wadah_pe / "WebView2Loader.dll").is_file()
           and (wadah_pe / "WebView2Loader-LICENSE.txt").is_file()
           and (wadah_pe / "WebView2Loader-NOTICE.txt").is_file()
           and (not (loader / "LICENSE.txt").is_file()
                or (wadah_pe / "WebView2Loader-LICENSE.txt").read_bytes()
                == (loader / "LICENSE.txt").read_bytes()),
           r.stdout + r.stderr)
    if exe.is_file():
        dll_impor = impor_pe(exe)
        priksa("PE trapan: ora ana impor statis WebView2Loader",
               dll_impor and not any("webview2loader" in d.lower()
                                     for d in dll_impor), dll_impor)
        isi_exe = exe.read_bytes().lower()
        priksa("trapan Windows ora narik WebKitGTK",
               b"webkit2gtk" not in isi_exe and b"libwebkit" not in isi_exe)

    # App trapan PE kanggo Wine (jendela gagal -> dialog Indonesia).
    app_pe = w / "app-pe"
    app_pe.mkdir()
    sumber_pe = gawe(app_pe, "utama.jowo", '''nganggo trapan

fungsi gagal():
    nulis_galat("Trapan belum bisa dibuka: " + trapan.galat_pungkasan())
    iki pesen_dialog = "Aplikasi trapan ini membutuhkan Microsoft Edge WebView2 Runtime (Evergreen) di Windows. Di Winlator belum didukung karena Runtime tidak tersedia. Detail: " + trapan.galat_pungkasan()
    trapan.dialog_pesen("Trapan belum bisa dibuka", pesen_dialog)
    metu(1)

nulis "KASEDHIYA:", trapan.kasedhiya()
yen ora trapan.kasedhiya():
    gagal()
yen ora trapan.jendela("uji", "Uji Trapan", ".", 1024, 640):
    gagal()
yen ora trapan.mlaku():
    gagal()
nulis "MLAKU: true"
''')
    (app_pe / "index.html").write_text("<!doctype html><h1>Uji</h1>",
                                       encoding="utf-8")
    r = kompile(sumber_pe, app_pe / "trapan-app", target=TARGET_WINDOWS)
    priksa("kompile app trapan PE backend asli",
           r.returncode == 0 and (app_pe / "trapan-app.exe").is_file(),
           r.stdout + r.stderr)
    wine = shutil.which("wine64", path=ENV["PATH"]) or shutil.which(
        "wine", path=ENV["PATH"])
    if not wine or not (app_pe / "trapan-app.exe").is_file():
        lewati("Wine trapan tanpa Runtime",
               "Wine ora ana utawa app PE gagal dikompile; "
               "dudu bukti PC/Winlator")
    else:
        prefix = Path(os.environ.get(
            "JOWO_WINEPREFIX",
            Path.home() / ".cache" / "jowo-windows-uji" / "wineprefix"))
        layar = f":{490 + os.getpid() % 300}"
        xvfb = None
        if xvfb_ana:
            xvfb = subprocess.Popen(
                ["Xvfb", layar, "-screen", "0", "1280x900x24"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=ENV)
            time.sleep(0.8)
        env_wine = dict(ENV, WINEPREFIX=str(prefix), WINEDEBUG="-all",
                        WINEDLLOVERRIDES="mscoree,mshtml=")
        if xvfb:
            env_wine["DISPLAY"] = layar
        berkas_log = w / "wine-trapan.log"
        try:
            with open(berkas_log, "w", encoding="utf-8") as log:
                proses = subprocess.Popen(
                    [wine, str(app_pe / "trapan-app.exe")], cwd=app_pe,
                    env=env_wine, stdout=log, stderr=subprocess.STDOUT,
                    start_new_session=True)
                try:
                    kode = proses.wait(timeout=45)
                    dialog_ngenteni = False
                except subprocess.TimeoutExpired:
                    # Dialog modal ngenteni ing Xvfb iku dhewe bukti
                    # dialog katon; potret banjur pateni. Ora diklaim
                    # bukti PC/Winlator.
                    dialog_ngenteni = proses.poll() is None
                    if xvfb and shutil.which("ffmpeg", path=ENV["PATH"]):
                        subprocess.run(
                            ["ffmpeg", "-y", "-loglevel", "error", "-f",
                             "x11grab", "-draw_mouse", "0", "-video_size",
                             "1280x900", "-i", layar, "-frames:v", "1",
                             str(w / "wine-trapan-dialog.png")],
                            capture_output=True, env=env_wine)
                        print(f"screenshot dialog Wine: "
                              f"{w / 'wine-trapan-dialog.png'}")
                    os.killpg(os.getpgid(proses.pid), signal.SIGKILL)
                    kode = proses.wait(timeout=10)
            weton = berkas_log.read_text(encoding="utf-8", errors="replace")
            priksa("Wine tanpa Runtime: dialog/pesen Indonesia + kode metu "
                   "cetha (dudu bukti PC/Winlator)",
                   "belum bisa dibuka" in weton
                   and (dialog_ngenteni or kode == 1),
                   f"kode={kode} dialog_ngenteni={dialog_ngenteni}\n{weton}")
        finally:
            server_wine = Path(wine).parent / "wineserver64"
            if server_wine.exists():
                subprocess.run([str(server_wine), "-k"],
                               env=dict(ENV, WINEPREFIX=str(prefix)),
                               capture_output=True)
            if xvfb:
                xvfb.terminate()

    # Mock COM trapan: loader palsu (dudu WebView2, dudu bukti
    # PC/Winlator) nglakokake skenario aset/jembatan/izin/popup/
    # navigasi njaba ing Wine.
    mock = OYOD / "uji" / "webview2_mock_loader.c"
    mingw = shutil.which("x86_64-w64-mingw32-gcc", path=ENV["PATH"])
    if not wine or not mingw or not mock.is_file():
        lewati("mock COM jembatan trapan Windows",
               "Wine/mingw/mock ora ana; dudu bukti PC/Winlator")
    else:
        sumber_mock = gawe(w / "mock-trapan", "utama.jowo", """nganggo trapan

fungsi simpen(data: tulisan) -> tulisan:
    yen trapan.isi_tulisan(data, "jeneng") == "":
        mbalekake "{\\"galat\\":\\"jeneng kosong\\"}"
    trapan.kirim_kadadeyan("uji", "kasimpen", "{\\"jeneng\\":\\"" + json_lolos(trapan.isi_tulisan(data, "jeneng")) + "\\"}")
    mbalekake "{\\"kasimpen\\":true,\\"jam\\":" + dadi_tulisan(trapan.isi_pecahan(data, "jam")) + ",\\"upah\\":" + dadi_tulisan(trapan.isi_utuh(data, "upah")) + "}"

nulis "KASEDHIYA:", trapan.kasedhiya()
yen ora trapan.jendela("uji", "Uji Trapan", ".", 1024, 640):
    nulis_galat("JENDELA GAGAL: " + trapan.galat_pungkasan())
    metu(1)
trapan.ndhaptarake_prentah("uji", "simpen", simpen)
iki mlaku_asil = trapan.mlaku()
nulis "MLAKU:", mlaku_asil
""")
        for jeneng, isi in (("index.html", "<!doctype html><h1>Uji</h1>"),
                            ("gaya.css", "body{margin:0}"),
                            ("utama.js", "console.log(1)")):
            (w / "mock-trapan" / jeneng).write_text(isi, encoding="utf-8")
        r = kompile(sumber_mock, w / "mock-trapan" / "app",
                    target=TARGET_WINDOWS)
        mock_dll = w / "WebView2Loader-mock.dll"
        r_mock = lakokake([mingw, "-shared", "-O2", "-Wall", "-o",
                           mock_dll, mock, "-lole32"])
        priksa("mock trapan: app PE + mock loader bisa dibangun "
               "(dudu WebView2)",
               r.returncode == 0 and r_mock.returncode == 0
               and mock_dll.is_file(),
               r.stdout + r.stderr + r_mock.stdout + r_mock.stderr)
        if r.returncode == 0 and mock_dll.is_file():
            d = w / "mock-trapan-mlaku"
            d.mkdir(exist_ok=True)
            shutil.copy2(w / "mock-trapan" / "app.exe", d / "app.exe")
            shutil.copy2(mock_dll, d / "WebView2Loader.dll")
            for jeneng in ("index.html", "gaya.css", "utama.js"):
                shutil.copy2(w / "mock-trapan" / jeneng, d / jeneng)
            prefix = Path(os.environ.get(
                "JOWO_WINEPREFIX",
                Path.home() / ".cache" / "jowo-windows-uji" / "wineprefix"))
            layar = f":{490 + os.getpid() % 300}"
            xvfb = None
            if xvfb_ana:
                xvfb = subprocess.Popen(
                    ["Xvfb", layar, "-screen", "0", "1280x900x24"],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                    env=ENV)
                time.sleep(0.8)
            env_wine = dict(ENV, WINEPREFIX=str(prefix), WINEDEBUG="-all",
                            WINEDLLOVERRIDES="mscoree,mshtml=",
                            JOWO_WEBVIEW2_MOCK_CARA="trapan")
            if xvfb:
                env_wine["DISPLAY"] = layar
            try:
                try:
                    r2 = subprocess.run([wine, str(d / "app.exe")], cwd=d,
                                        env=env_wine, capture_output=True,
                                        text=True, timeout=90)
                    weton2 = r2.stdout + r2.stderr
                    kode2 = r2.returncode
                except subprocess.TimeoutExpired as e:
                    weton2 = (e.stdout or b"").decode("utf-8", "replace") \
                        if isinstance(e.stdout, bytes) else (e.stdout or "")
                    kode2 = -1
            finally:
                server_wine = Path(wine).parent / "wineserver64"
                if server_wine.exists():
                    subprocess.run([str(server_wine), "-k"],
                                   env=dict(ENV, WINEPREFIX=str(prefix)),
                                   capture_output=True)
                if xvfb:
                    xvfb.terminate()
            cathetan = (d / "mock-cathetan.txt").read_text(
                encoding="utf-8", errors="replace") \
                if (d / "mock-cathetan.txt").is_file() else ""
            priksa("mock trapan: jendela tanpa toolbar, skrip jembatan "
                   "origin, filter aset, settings aman",
                   kode2 == 0 and "MLAKU: true" in weton2
                   and "trapan toolbar tombol=0 kolom=0" in cathetan
                   and "AddScript origin=1 timbali=1 rungokake=1" in cathetan
                   and "AddWebResourceRequestedFilter" in cathetan
                   and "settings IsWebMessageEnabled=1" in cathetan
                   and "settings AreHostObjectsAllowed=0" in cathetan,
                   f"kode={kode2}\n{weton2}\n{cathetan}")
            priksa("mock trapan: aset lokal 200, traversal/tersembunyi/"
                   "njaba/POST/ora-ana ditolak fail-closed",
                   cathetan.count("wangsulan status=200") >= 2
                   and cathetan.count("wangsulan status=403") >= 4
                   and "RAHASIA" not in cathetan, cathetan)
            priksa("mock trapan: prentah simpen, ora dikenal, galat "
                   "Jowo, origin njaba, kadadeyan kasimpen",
                   "PostWebMessageAsJson" in cathetan
                   and "kasimpen" in cathetan
                   and "ora dikenal" in cathetan
                   and "jeneng kosong" in cathetan
                   and '"id":4' not in cathetan,
                   cathetan)
            priksa("mock trapan: izin DENY, popup ditolak, navigasi "
                   "njaba dibatalake",
                   "izin state=2" in cathetan
                   and "popup handled=1" in cathetan
                   and "navigasi cancel=1" in cathetan, cathetan)

    # ---- 6. Kombinasi modul + ukuran tanpa trapan --------------------------
    # gui+trapan Windows wiwit v0.19.0 oleh berurutan: program
    # pola IDE (coba trapan dhisik, gagal banjur gui native ing
    # proses sing padha) kudu dikompile PE lan loader kasalin.
    sumber_gt = gawe(w / "kombinasi", "gui-trapan.jowo", """nganggo gui
nganggo trapan

fungsi pangolah(data: tulisan) -> tulisan:
    mbalekake "{\\"ok\\":true}"

iki html_ok = salah
yen trapan.kasedhiya() lan trapan.jendela("uji", "Uji", "aset", 800, 600):
    yen trapan.ndhaptarake_prentah("uji", "uji", pangolah):
        html_ok = trapan.mlaku()
yen ora html_ok:
    trapan.dialog_pesen("Uji", trapan.galat_pungkasan())
    gui.jendela("utama", "Native", 800, 600)
    gui.tandha("utama", "tandha", "Native")
    gui.mlaku()
""")
    r_gt = kompile(sumber_gt, w / "kombinasi" / "gui-trapan",
                   target=TARGET_WINDOWS)
    priksa("kombinasi gui+trapan Windows berurutan dikompile PE "
           "(v0.19.0, pola IDE) + loader ing jejere",
           r_gt.returncode == 0
           and (w / "kombinasi" / "gui-trapan.exe").is_file()
           and (w / "kombinasi" / "WebView2Loader.dll").is_file(),
           r_gt.stdout + r_gt.stderr)
    kombinasi = [
        ("trapan+webview2 Windows", "nganggo trapan\nnganggo webview2\n\n"
         "nulis trapan.kasedhiya(), webview2.kasedhiya()\n", TARGET_WINDOWS),
        ("webkit+trapan Windows", "nganggo webkit\nnganggo trapan\n\n"
         "nulis webkit.nomer_undhakan(), trapan.kasedhiya()\n", TARGET_WINDOWS),
        ("webview2+trapan Linux", "nganggo webview2\nnganggo trapan\n\n"
         "nulis webview2.kasedhiya(), trapan.kasedhiya()\n", None),
    ]
    for i, (jeneng, isi, target) in enumerate(kombinasi):
        sumber = gawe(w / "kombinasi", f"kasus{i}.jowo", isi)
        r = kompile(sumber, w / "kombinasi" / f"kasus{i}", target=target)
        weton = r.stdout + r.stderr
        priksa(f"kombinasi {jeneng} ditolak cetha",
               r.returncode != 0
               and ("trapan" in weton.lower() or "webview2" in weton.lower()
                    or "webkit" in weton.lower() or "gui" in weton.lower())
               and "modul 'trapan' ora ketemu" not in weton, weton)
    halo = gawe(w / "halo", "utama.jowo", 'nulis "Halo, Jowo!"\n')
    r = kompile(halo, w / "halo" / "halo")
    ukuran = (w / "halo" / "halo").stat().st_size \
        if (w / "halo" / "halo").is_file() else 0
    priksa("program tanpa trapan ora mbengkak (halo asli < 512 KiB, "
           "tanpa WebKitGTK)",
           r.returncode == 0 and 0 < ukuran < 512 * 1024
           and b"libwebkit" not in (w / "halo" / "halo").read_bytes().lower(),
           f"ukuran={ukuran}\n{r.stdout + r.stderr}")

    # ---- 7. Conto absensi_desktop saka salinan resik -----------------------
    conto_asal = OYOD / "uji" / "fixtures" / "contoh-lama" / "absensi_desktop"
    if not conto_asal.is_dir():
        priksa("uji/fixtures/contoh-lama/absensi_desktop ana", False, "wadhah conto ora ana")
    else:
        conto = w / "absensi_desktop"
        shutil.copytree(conto_asal, conto,
                        ignore=shutil.ignore_patterns(
                            "absensi_desktop", "absensi_desktop.exe",
                            "WebView2Loader*.dll", "WebView2Loader-*.txt"))
        isi_conto = (conto / "utama.jowo").read_text(encoding="utf-8")
        priksa("conto absensi_desktop nganggo trapan (dudu webkit lawas)",
               "nganggo trapan" in isi_conto
               and "nganggo webkit" not in isi_conto, isi_conto[:400])
        r = kompile(conto / "utama.jowo", conto / "absensi_desktop")
        priksa("conto absensi_desktop kompile Linux backend asli",
               r.returncode == 0 and (conto / "absensi_desktop").is_file(),
               r.stdout + r.stderr)
        r = kompile(conto / "utama.jowo", conto / "absensi-win",
                    target=TARGET_WINDOWS)
        priksa("conto absensi_desktop kompile Windows PE backend asli "
               "+ loader ing jejere",
               r.returncode == 0 and (conto / "absensi-win.exe").is_file()
               and (conto / "WebView2Loader.dll").is_file(),
               r.stdout + r.stderr)

    # ---- 8. Determinisme ----------------------------------------------------
    if binari_linux.get("asli"):
        metu2 = w / "deterministik" / "trapan-asli-2"
        metu2.parent.mkdir(parents=True, exist_ok=True)
        # Sumber padha, wadhah metu beda: bita kudu identik.
        r = kompile(app / "utama.jowo", metu2)
        priksa("determinisme: kompile trapan Linux asli kaping pindho "
               "bita-identik",
               r.returncode == 0 and metu2.is_file()
               and hashlib.sha256(metu2.read_bytes()).hexdigest()
               == hashlib.sha256(binari_linux["asli"].read_bytes()).hexdigest(),
               r.stdout + r.stderr)
    if exe.is_file():
        wadah2 = w / "pe-2"
        wadah2.mkdir()
        r = kompile(probe, wadah2 / "trapan-probe", target=TARGET_WINDOWS)
        exe2 = wadah2 / "trapan-probe.exe"
        priksa("determinisme: kompile trapan PE asli kaping pindho "
               "bita-identik",
               r.returncode == 0 and exe2.is_file()
               and hashlib.sha256(exe2.read_bytes()).hexdigest()
               == hashlib.sha256(exe.read_bytes()).hexdigest(),
               r.stdout + r.stderr)

    priksa("jebakan rustc/cargo/cc/ld ora tau ditimbali backend asli",
           not log_jebakan.exists() or log_jebakan.read_text() == "",
           log_jebakan.read_text() if log_jebakan.exists() else "")

    server.shutdown()
    if server_https:
        server_https.shutdown()
    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus, {len(GAGAL)} gagal, "
          f"{len(LEWATI)} dilewati"
          + (f"; gagal: {GAGAL}" if GAGAL else "")
          + (f"; dilewati: {LEWATI}" if LEWATI else ""))
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
