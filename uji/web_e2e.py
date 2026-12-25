#!/usr/bin/env python3
"""Uji end-to-end pustaka `jagad_maya`: contoh web_absensi + API-nya.

Pakai: python3 uji/web_e2e.py [jalur-jowo]
Butuh Node atau Bun ing PATH (dilewati jelas bila loro-lorone ora ana).
JavaScript hasil build sing dilayani server bener-bener dieksekusi ing
Node nganggo DOM tiruan, dudu mung dipriksa tekse. Semua berkas
sementara di folder temp.
"""
import http.client
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or ROOT / "asil/jowo").resolve()
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))

# Data contoh web_absensi (utama.jowo lan alat/data.ts). Total lan
# rata-rata diitung saka kene, ora ditebak: 11 jam, 2.2 jam.
DATA = [
    {"nama": "Arin", "hari": "Senen", "tanggal": "2026-12-07", "jam_lembur": 3.5},
    {"nama": "Arin", "hari": "Selasa", "tanggal": "2026-12-08", "jam_lembur": 2},
    {"nama": "Budi", "hari": "Senen", "tanggal": "2026-12-07", "jam_lembur": 4},
    {"nama": "Budi", "hari": "Rebo", "tanggal": "2026-12-09", "jam_lembur": 1.5},
    {"nama": "Citra", "hari": "Senen", "tanggal": "2026-12-07", "jam_lembur": 0},
]
TOTAL = sum(d["jam_lembur"] for d in DATA)
RATA = TOTAL / len(DATA)


def cek(nama, syarat, detail=""):
    if not syarat:
        raise AssertionError(f"{nama}: {detail}")
    print("OK", nama)


def kompile(sumber, keluar):
    r = subprocess.run([str(JOWO), str(sumber), "-o", str(keluar)],
                       cwd=ROOT, env=ENV, text=True, capture_output=True)
    if r.returncode != 0:
        raise AssertionError(f"kompile {sumber} gagal:\n{r.stdout}{r.stderr}")
    return keluar


def jalan(binari, env=None, timeout=60):
    r = subprocess.run([str(binari)], cwd=ROOT, env={**ENV, **(env or {})},
                       text=True, capture_output=True, timeout=timeout)
    if r.returncode != 0:
        raise AssertionError(f"{binari} gagal:\n{r.stdout}{r.stderr}")
    return r.stdout


def port_bebas():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Server:
    def __init__(self, binari, port, bangunan):
        env = dict(ENV, PORT=str(port), WEB_DADI=str(bangunan))
        env.pop("WEB_SAKA", None)  # situs bawaan uji/fixtures/contoh-lama/web_absensi/situs
        self.port = port
        self.p = subprocess.Popen([str(binari)], cwd=ROOT, env=env,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True)
        # Bangun situs dhisik (nyeluk Node/Bun), dadi wenehi wektu.
        for _ in range(300):
            if self.p.poll() is not None:
                raise RuntimeError(f"server mati sadurunge urip:\n{self.p.stdout.read()}")
            try:
                with socket.create_connection(("127.0.0.1", port), .1):
                    return
            except OSError:
                time.sleep(.05)
        self.stop()
        raise RuntimeError("server tidak hidup")

    def stop(self):
        self.p.terminate()
        self.p.wait(timeout=5)

    def req(self, method, path):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        c.request(method, path)
        r = c.getresponse()
        data = r.read()
        h = {k.lower(): v for k, v in r.getheaders()}
        c.close()
        return r.status, h, data


def uji_situs(td):
    binari = kompile(ROOT / "uji/fixtures/contoh-lama/web_absensi/utama.jowo", td / "web_absensi")
    (td / "rahasia.txt").write_text("RAHASIA-ING-JABA-BANGUNAN\n")
    s = Server(binari, port_bebas(), td / "bangunan")
    try:
        st, h, b = s.req("GET", "/")
        cek("GET / HTML", st == 200 and h["content-type"].startswith("text/html"), (st, h))
        cek("HTML nunjuk utama.js", b"./utama.js" in b and b"utama.ts" not in b, b)
        cek("HTML wadah daftar+ringkesan",
            b'id="daftar-absensi"' in b and b'id="ringkesan"' in b, b)
        st, h, b = s.req("GET", "/gaya.css")
        cek("CSS", st == 200 and h["content-type"].startswith("text/css")
            and b"color-scheme: dark" in b, (st, h, b[:200]))

        js = {}
        for nama in ("utama", "api", "hitung"):
            st, h, b = s.req("GET", f"/{nama}.js")
            cek(f"{nama}.js text/javascript",
                st == 200 and h["content-type"].startswith("text/javascript"), (st, h))
            cek(f"{nama}.js tanpa specifier .ts",
                not re.search(rb"""(?:from|import)\s*\(?\s*["'][^"']*\.ts["']""", b), b)
            js[nama] = b
        cek("utama.js specifier .js",
            b'"./api.js"' in js["utama"] and b'"./hitung.js"' in js["utama"], js["utama"])
        cek("api.js nyeluk API", b"/api/absensi" in js["api"], js["api"])
        cek("hitung.js enum dadi runtime", b"ora lembur" in js["hitung"], js["hitung"])

        st, h, b = s.req("GET", "/api/absensi")
        cek("GET /api/absensi", st == 200 and json.loads(b) == DATA, b)
        st, h, b = s.req("GET", "/api/ringkesan")
        cek("GET /api/ringkesan", st == 200 and json.loads(b) == {
            "catatan": len(DATA), "total_jam_lembur": TOTAL, "rata_rata": RATA}, b)
        for jalur in ("/%2e%2e/rahasia.txt", "/..%2frahasia.txt"):
            st, h, b = s.req("GET", jalur)
            cek(f"traversal ditolak {jalur}",
                st in (403, 404) and b"RAHASIA" not in b, (st, b))
        st, h, b = s.req("GET", "/ora-ana.html")
        cek("404", st == 404, (st, b))

        uji_js_dieksekusi(td, s.port, js)
    finally:
        s.stop()


def uji_js_dieksekusi(td, port, js):
    """Eksekusi JS sing lagi wae dilayani server, nganggo DOM tiruan.

    Berkas .js ora diowahi babar pisan; package.json mung nandhani
    module kanggo Node, padha karo type="module" ing browser.
    fetch dibungkus supaya jalur relatif /api/absensi tumuju server uji.
    """
    folder = td / "js_terlayani"
    folder.mkdir()
    for nama, isi in js.items():
        (folder / f"{nama}.js").write_bytes(isi)
    (folder / "package.json").write_text('{"type": "module"}\n')
    harness = '''
const basis = __BASIS__;

class Elemen {
  constructor(tag) { this.tagName = tag; this.children = []; this._teks = ""; }
  set textContent(nilai) { this._teks = String(nilai); this.children = []; }
  get textContent() {
    return [this._teks, ...this.children.map((c) => c.textContent)]
      .filter(Boolean).join(" ");
  }
  appendChild(anak) { this.children.push(anak); return anak; }
}

const wadah = { "daftar-absensi": new Elemen("tbody"), "ringkesan": new Elemen("p") };
globalThis.document = {
  getElementById: (id) => wadah[id] ?? null,
  createElement: (tag) => new Elemen(tag),
};
const fetchAsli = globalThis.fetch;
globalThis.fetch = (url, opsi) => fetchAsli(new URL(url, basis), opsi);

await import("./utama.js");
for (let i = 0; i < 200; i++) {
  const teks = wadah["ringkesan"].textContent;
  if (teks.includes("Total lembur") || teks.startsWith("Galat")) break;
  await new Promise((rampung) => setTimeout(rampung, 50));
}
console.log(JSON.stringify({
  daftar: wadah["daftar-absensi"].textContent,
  baris: wadah["daftar-absensi"].children.length,
  ringkesan: wadah["ringkesan"].textContent,
}));
'''
    (folder / "harness.mjs").write_text(
        harness.replace("__BASIS__", json.dumps(f"http://127.0.0.1:{port}/")))
    alat = shutil.which("node") or shutil.which("bun")
    r = subprocess.run([alat, str(folder / "harness.mjs")], cwd=folder, env=ENV,
                       text=True, capture_output=True, timeout=30)
    cek("JS hasil build jalan ing Node", r.returncode == 0, r.stdout + r.stderr)
    asil = json.loads(r.stdout.strip().splitlines()[-1])
    cek("JS nggambar kabeh baris", asil["baris"] == len(DATA), asil)
    for d in DATA:
        cek(f"JS nggambar {d['nama']} {d['tanggal']}",
            d["nama"] in asil["daftar"] and d["tanggal"] in asil["daftar"]
            and f"{d['jam_lembur']:g}" in asil["daftar"], asil)
    cek("JS kategori enum", "ora lembur" in asil["daftar"], asil)
    cek("JS total bener", f"Total lembur: {TOTAL:g} jam saka {len(DATA)} catatan"
        in asil["ringkesan"], asil)
    cek("JS rata-rata bener", f"rata-rata {RATA:g} jam" in asil["ringkesan"], asil)


def uji_api(td):
    a = td / "api"
    a.mkdir()
    (a / "siji.ts").write_text('''interface Wong { nama: string; jam: number; }
enum Status { Aktif = "aktif", Pensiun = "pensiun" }
function jumlah<T>(daftar: readonly T[], ambil: (item: T) => number): number {
  return daftar.reduce((g, item) => g + ambil(item), 0);
}
const wong: Wong[] = [{ nama: "Arin", jam: 3.5 }, { nama: "Budi", jam: 2 }];
const status: Status = Status.Aktif;
console.log(`siji:${jumlah(wong, (w) => w.jam)}:${status}:${wong[0].nama}`);
''')
    (a / "rusak.ts").write_text("const x: number = ;\n")
    (a / "rusak.js").write_text("LAMA-UTUH\n")
    (a / "halo.js").write_text('console.log("halo-js");\n')
    (a / "turu.js").write_text('setTimeout(() => console.log("tanghi"), 30000);\n')

    tabrakan = a / "situs_tabrakan"
    tabrakan.mkdir()
    (tabrakan / "index.html").write_text("<p>halo</p>\n")
    (tabrakan / "a.ts").write_text("const x: number = 1;\nconsole.log(x);\n")
    (tabrakan / "a.js").write_text("console.log(2);\n")

    baris_symlink = ""
    situs_symlink = a / "situs_symlink"
    situs_symlink.mkdir()
    (situs_symlink / "index.html").write_text("<p>halo</p>\n")
    (a / "ing_jaba.txt").write_text("RAHASIA\n")
    try:
        (situs_symlink / "bocor.txt").symlink_to(a / "ing_jaba.txt")
        baris_symlink = (f'iki galat_symlink = jagad_maya.rakit_panggonan("{situs_symlink}", '
                         f'"{a}/bangunan_symlink")\n'
                         'nulis "symlink_galat:", galat_symlink != ""\n')
    except OSError:
        print("LEWATI symlink: ora bisa gawe symlink ing kene")

    (a / "api_uji.jowo").write_text(f'''nganggo jagad_maya

nulis "kasedhiya:", jagad_maya.kasedhiya()
nulis "prabote:", jagad_maya.prabote()
iki galat_siji = jagad_maya.rakit_ts("{a}/siji.ts", "{a}/siji.js")
nulis "rakit_ts_kasil:", galat_siji == ""
nulis "asil_rakitan:", jagad_maya.lakokake("{a}/siji.js", 10)
iki galat_rusak = jagad_maya.rakit_ts("{a}/rusak.ts", "{a}/rusak.js")
nulis "rusak_galat:", galat_rusak != ""
iki galat_hilang = jagad_maya.rakit_ts("{a}/ora-ana.ts", "{a}/ora-ana.js")
nulis "hilang_galat:", galat_hilang != ""
nulis "asil_js:", jagad_maya.lakokake("{a}/halo.js", 10)
nulis "asil_ts_mulai"
nulis jagad_maya.lakokake("{ROOT}/uji/fixtures/contoh-lama/web_absensi/alat/hitung.ts", 10)
nulis "asil_ts_rampung"
iki asil_turu = jagad_maya.lakokake("{a}/turu.js", 1)
nulis "timeout_galat:", wiwitan(asil_turu, "GALAT: ")
iki asil_hilang = jagad_maya.lakokake("{a}/ora-ana.js", 5)
nulis "lakokake_hilang_galat:", wiwitan(asil_hilang, "GALAT: ")
iki galat_tabrakan = jagad_maya.rakit_panggonan("{tabrakan}", "{a}/bangunan_tabrakan")
nulis "tabrakan_galat:", galat_tabrakan != ""
{baris_symlink}''')
    out = jalan(kompile(a / "api_uji.jowo", a / "api_bin"))
    cek("jagad_maya.kasedhiya", "kasedhiya: true" in out, out)
    cek("jagad_maya.prabote node/bun + nomer undhakan", re.search(r"(?m)^prabote: (node|bun) \S+", out), out)
    cek("rakit_ts interface+generic+enum", "rakit_ts_kasil: true" in out, out)
    siji = (a / "siji.js").read_text()
    cek("asil rakit_ts tanpa tipe", "interface" not in siji and "aktif" in siji, siji)
    cek("asil rakit_ts jalan", "siji:5.5:aktif:Arin" in out, out)
    cek("TS rusak galat", "rusak_galat: true" in out, out)
    cek("TS rusak output lama utuh", (a / "rusak.js").read_text() == "LAMA-UTUH\n")
    cek("berkas hilang galat", "hilang_galat: true" in out, out)
    cek("lakokake JS", "halo-js" in out, out)
    cek("lakokake TS alat/ total", f"Total lembur: {TOTAL:g} jam" in out, out)
    cek("lakokake TS alat/ rata-rata", f"Rata-rata: {RATA:g} jam" in out, out)
    cek("lakokake TS alat/ paling akeh", "Paling akeh: Budi 4 jam" in out, out)
    cek("timeout GALAT", "timeout_galat: true" in out, out)
    cek("lakokake hilang GALAT", "lakokake_hilang_galat: true" in out, out)
    cek("rakit_panggonan tabrakan a.ts+a.js ditolak", "tabrakan_galat: true" in out, out)
    if baris_symlink:
        cek("rakit_panggonan symlink ditolak", "symlink_galat: true" in out, out)

    # Alat ora ana: PATH mung folder kosong. Binari disebu nganggo jalur
    # mutlak, dadi binarine dhewe ora butuh PATH.
    (a / "ora_ana_alat.jowo").write_text(f'''nganggo jagad_maya

nulis "kasedhiya:", jagad_maya.kasedhiya()
nulis "prabote_kosong:", jagad_maya.prabote() == ""
iki galat = jagad_maya.rakit_ts("{a}/siji.ts", "{a}/ora_oleh.js")
nulis "rakit_galat:", galat != ""
iki asil = jagad_maya.lakokake("{a}/halo.js", 5)
nulis "lakokake_galat:", wiwitan(asil, "GALAT: ")
''')
    binari = kompile(a / "ora_ana_alat.jowo", a / "ora_ana_alat_bin")
    kosong = a / "path_kosong"
    kosong.mkdir()
    r = subprocess.run([str(binari)], cwd=ROOT, text=True, capture_output=True,
                       timeout=30, env={"PATH": str(kosong), "HOME": str(Path.home())})
    cek("tanpa alat binari tetep jalan", r.returncode == 0, r.stdout + r.stderr)
    cek("tanpa alat kasedhiya salah", "kasedhiya: false" in r.stdout, r.stdout)
    cek("tanpa prabot prabote() kosong", "prabote_kosong: true" in r.stdout, r.stdout)
    cek("tanpa prabot rakit_ts galat", "rakit_galat: true" in r.stdout, r.stdout)
    cek("tanpa prabot lakokake GALAT", "lakokake_galat: true" in r.stdout, r.stdout)


def main():
    if not (shutil.which("node") or shutil.which("bun")):
        print("LEWATI jagad_maya: node lan bun loro-lorone ora ketemu ing PATH "
              "(Termux: pkg install nodejs)")
        return
    with tempfile.TemporaryDirectory() as t:
        td = Path(t)
        uji_situs(td)
        uji_api(td)
    print("KABEH LULUS")


if __name__ == "__main__":
    main()
