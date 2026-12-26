#!/usr/bin/env python3
"""E2E framework situs v0.21.0 ing 127.0.0.1 tenan.

Server uji .jowo: dalan GET/POST/PUT/DELETE mawa isian, formulir,
JSON, pengalihan lokal (pengalihan njaba saka dhata ditolak), 404/405
mawa Allow/500 (sing nangani panik lan sing bali tanpa wangsulan,
rinciane ora bocor), berkas ajeg anti-traversal/ndhelik, sirah
keamanan saben wangsulan, wates isi 1 MiB, cathetan tanpa pitakon/
kuki/isi, dhaptar dalan rusak/pindho ditolak. Conto absensi_situs
wutuh: kaca Indonesia tanpa CDN, tambah formulir lan JSON, golekan
server lan API, validasi (kosong/tanggal/status/pindho/JSON rusak),
escaping XSS, lan dhata tetep sawise server diuripake maneh.
Komposisi layanan (SQLite + sesi + CSRF ing sing nangani situs)
yen pustakane ana; yen ora, dilewati mawa sebab. Plus jeneng baku
dipesan, cache pustaka, jinising/silihan/handler kliru ditolak
sadurunge rustc, proyek jowo.proyek, rapikake/peling.

Jalankan: python3 uji/situs_e2e.py [jalur-jowo]
"""
import http.client
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))
for _k in ("JOWO_DALAN", "JOWO_PUSTAKA", "JOWO_TANPA_CACHE",
           "WOJO_DALAN", "WOJO_PUSTAKA", "WOJO_TANPA_CACHE"):
    ENV.pop(_k, None)
GAGAL, LEWATI, CACAH = [], [], 0
SIRAH_AMAN = ("x-content-type-options", "content-security-policy",
              "x-frame-options", "referrer-policy",
              "cross-origin-resource-policy", "permissions-policy",
              "cache-control")


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def gawe(wadhah, relatif, isi):
    berkas = wadhah / relatif
    berkas.parent.mkdir(parents=True, exist_ok=True)
    berkas.write_text(isi, encoding="utf-8")
    return berkas


def lakokake(prentah, env=None, wates=180, cwd=None):
    return subprocess.run([str(p) for p in prentah], capture_output=True,
                          text=True, env=dict(ENV, **(env or {})),
                          timeout=wates, cwd=cwd)


def kompile(sumber, binari, env=None):
    r = lakokake([JOWO, sumber, "-o", binari], env=env)
    return r.returncode == 0, r.stdout + r.stderr


def port_kosong():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Server:
    def __init__(self, binari, port, env=None, cwd=None):
        self.port = port
        self.log = tempfile.NamedTemporaryFile("w+", delete=False)
        self.proses = subprocess.Popen(
            [str(binari)], stdout=self.log, stderr=subprocess.STDOUT,
            env=dict(ENV, PORT=str(port), **(env or {})), cwd=cwd)
        for _ in range(100):
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                    return
            except OSError:
                if self.proses.poll() is not None:
                    break
                time.sleep(0.05)
        raise RuntimeError(f"server ora urip ing {port}: {self.waca_log()}")

    def njaluk(self, cara, dalan, awak=None, sirah=None):
        s = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        s.request(cara, dalan, body=awak, headers=sirah or {})
        r = s.getresponse()
        isi = r.read().decode("utf-8", "replace")
        sirah_asil = {}
        for k, v in r.getheaders():
            kunci = k.lower()
            # Set-Cookie bisa loro (sesi_jowo + mbusak sesi_wojo lawas);
            # aja ditimpa siji-sijine ing dict.
            sirah_asil[kunci] = f"{sirah_asil[kunci]}, {v}" if kunci in sirah_asil else v
        s.close()
        return r.status, sirah_asil, isi

    def waca_log(self):
        self.log.flush()
        return Path(self.log.name).read_text(encoding="utf-8", errors="replace")

    def mandheg(self):
        self.proses.terminate()
        try:
            self.proses.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.proses.kill(); self.proses.wait()
        log = self.waca_log()
        self.log.close(); os.unlink(self.log.name)
        return log


def aman(sirah):
    return all(k in sirah for k in SIRAH_AMAN) \
        and sirah["x-content-type-options"] == "nosniff" \
        and "default-src 'self'" in sirah["content-security-policy"] \
        and "frame-ancestors 'none'" in sirah["content-security-policy"]


SERVER_UJI = '''nganggo situs
nganggo html
nganggo css

fungsi omah(klien: sambungan, p: panjaluk):
    situs.kaca(klien, 200, html.kaca("Uji", "id", css.gaya("otomatis"), "", [html.isi_utama([html.judhul(1, "Halo " + situs.isi_pitakon(p, "jeneng"))])]))

fungsi siji(klien: sambungan, p: panjaluk):
    situs.json(klien, 200, "{\\"id\\":\\"" + situs.isi_dalan(p, "id") + "\\",\\"pola\\":\\"" + situs.pola_saiki() + "\\"}")

fungsi formulir(klien: sambungan, p: panjaluk):
    situs.pesen_json(klien, 201, "ditampa " + situs.isian(p, "jeneng"))

fungsi awak_json(klien: sambungan, p: panjaluk):
    yen ora situs.json_bener(p):
        situs.galat_json(klien, 400, "JSON rusak")
        mbalekake
    situs.pesen_json(klien, 200, situs.json_tulisan(p, "jeneng"))

fungsi owahi(klien: sambungan, p: panjaluk):
    situs.pesen_json(klien, 200, "diowahi")

fungsi busak(klien: sambungan, p: panjaluk):
    situs.pesen_json(klien, 200, "dibusak")

fungsi alihan(klien: sambungan, p: panjaluk):
    situs.alih(klien, situs.isi_pitakon(p, "tujuan"))

fungsi panik(klien: sambungan, p: panjaluk):
    iki d: dhaptar<utuh> = []
    iki x = d[7]
    situs.pesen_json(klien, 200, dadi_tulisan(x))

fungsi meneng(klien: sambungan, p: panjaluk):
    iki _x = 1

iki a = situs.jupuk("/", omah)
iki b = situs.jupuk("/api/wong/:id", siji)
iki c = situs.kirim("/formulir", formulir)
iki d = situs.kirim("/api/json", awak_json)
iki e = situs.dalan("PUT", "/api/wong/:id", owahi)
iki f = situs.dalan("DELETE", "/api/wong/:id", busak)
iki g = situs.jupuk("/alih", alihan)
iki h = situs.jupuk("/panik", panik)
iki i = situs.jupuk("/api/meneng", meneng)
iki j = situs.ajeg("/ajeg", sakubeng("AJEG_UJI"))
nulis "kadhaptar", a, b, c, d, e, f, g, h, i, j, situs.cacah_dalan()
nulis "ditolak", situs.jupuk("/", omah), situs.jupuk("tanpa-garis", omah), situs.jupuk("/x/", omah), situs.jupuk("/:1rusak", omah), situs.jupuk("/:x/:x", omah), situs.dalan("NGACO", "/x", omah), situs.ajeg("/", "/tmp"), situs.ajeg("/ajeg", "/tmp")
situs.mlaku("127.0.0.1", sakubeng_utuh("PORT", 18940))
'''

LAYANAN_UJI = '''nganggo situs
nganggo layanan
nganggo html

fungsi siyapake() -> asil<utuh, tulisan>:
    iki db = layanan.bukak_panyimpen(sakubeng("DB_UJI"))?
    iki n = layanan.lakokake(db, "CREATE TABLE IF NOT EXISTS cathetan (id INTEGER PRIMARY KEY, isine TEXT NOT NULL)", [])?
    mbalekake Kasil(n)

fungsi mlebu(klien: sambungan, p: panjaluk):
    layanan.kirim_karo_sesi(klien, 200, "mlebu", layanan.gawe_sesi("arin"), salah)

fungsi tandha(klien: sambungan, p: panjaluk):
    situs.json(klien, 200, "{\\"tandha\\":\\"" + layanan.tandha_csrf(p) + "\\"}")

fungsi simpen(klien: sambungan, p: panjaluk):
    yen ora layanan.csrf_bener(p):
        situs.galat_json(klien, 403, "tandha csrf ora sah")
        mbalekake
    cocogake nyimpen(situs.json_tulisan(p, "isine")):
        Kasil(n): situs.pesen_json(klien, 201, "kasimpen")
        Kliru(e): situs.galat_json(klien, 500, "galat panyimpen")

fungsi nyimpen(isine: tulisan) -> asil<utuh, tulisan>:
    iki db = layanan.bukak_panyimpen(sakubeng("DB_UJI"))?
    iki n = layanan.lakokake(db, "INSERT INTO cathetan (isine) VALUES (?)", [isine])?
    mbalekake Kasil(n)

fungsi dhaptar(klien: sambungan, p: panjaluk):
    cocogake waca_kabeh():
        Kasil(s): situs.json(klien, 200, "{\\"isine\\":\\"" + s + "\\"}")
        Kliru(e): situs.galat_json(klien, 500, "galat panyimpen")

fungsi waca_kabeh() -> asil<tulisan, tulisan>:
    iki db = layanan.bukak_panyimpen(sakubeng("DB_UJI"))?
    iki baris = layanan.takon_panyimpen(db, "SELECT isine FROM cathetan ORDER BY id", [])?
    iki weton = ""
    iki i = 0
    nalika i < dawa(baris):
        weton = weton + baris[i][0]
        i = i + 1
    mbalekake Kasil(weton)

cocogake siyapake():
    Kliru(e): nulis_galat(e)
    Kasil(n):
        iki a = situs.jupuk("/mlebu", mlebu)
        iki b = situs.jupuk("/api/tandha", tandha)
        iki c = situs.kirim("/api/simpen", simpen)
        iki d = situs.jupuk("/api/cathetan", dhaptar)
        situs.mlaku("127.0.0.1", sakubeng_utuh("PORT", 18941))
'''


def ditolak(jeneng, berkas, kudu=()):
    r = lakokake([JOWO, berkas, "-o", str(berkas) + ".binari"], wates=60)
    weton = r.stdout + r.stderr
    priksa(jeneng, r.returncode != 0 and all(k in weton for k in kudu), weton[-400:])


def main():
    # Binari utama adalah binari Jowo hasil bootstrap; suite tidak
    # membangun kompiler sendiri dan tidak memakai Cargo/rustc.
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, "
              "atau letakkan hasil bootstrap di asil/jowo)")
        return 1
    with tempfile.TemporaryDirectory() as t:
        w = Path(t)
        ajeg = w / "ajeg"
        gawe(ajeg, "halo.txt", "halo ajeg\n")
        gawe(ajeg, ".rahasia", "RAHASIA\n")
        gawe(w, "njaba.txt", "NJABA\n")
        sumber = gawe(w / "uji", "utama.jowo", SERVER_UJI)
        kasil, log = kompile(sumber, w / "uji" / "app")
        priksa("server uji situs terkompile", kasil, log[-600:])
        if not kasil:
            print(f"\n0/{CACAH}"); return 1
        s = Server(w / "uji" / "app", port_kosong(), {"AJEG_UJI": str(ajeg)})
        try:
            kode, sirah, isi = s.njaluk("GET", "/?jeneng=%3Cscript%3Ealert(1)%3C/script%3E&tandha=RAHASIA-PITAKON",
                                        sirah={"Cookie": "sesi=RAHASIA-KUKI"})
            priksa("GET kaca: 200, escaping, sirah keamanan, no-store",
                   kode == 200 and "&lt;script&gt;" in isi and "<script>alert" not in isi
                   and aman(sirah) and sirah["cache-control"] == "no-store", f"{kode} {sirah}")
            kode, sirah, isi = s.njaluk("GET", "/api/wong/42")
            priksa("isian dalan lan pola_saiki",
                   kode == 200 and json.loads(isi) == {"id": "42", "pola": "/api/wong/:id"}
                   and aman(sirah), isi)
            kode, _, isi = s.njaluk("POST", "/formulir", "jeneng=Arin+Cantik",
                                    {"Content-Type": "application/x-www-form-urlencoded"})
            priksa("POST formulir urlencoded", kode == 201
                   and json.loads(isi) == {"pesen": "ditampa Arin Cantik"}, isi)
            kode, _, isi = s.njaluk("POST", "/api/json", '{"jeneng":"Sari"}',
                                    {"Content-Type": "application/json"})
            kode2, _, isi2 = s.njaluk("POST", "/api/json", "{rusak",
                                      {"Content-Type": "application/json"})
            priksa("POST JSON lan JSON rusak 400 {galat}",
                   kode == 200 and json.loads(isi) == {"pesen": "Sari"}
                   and kode2 == 400 and "galat" in json.loads(isi2), f"{isi} {isi2}")
            asil = [s.njaluk(c, "/api/wong/42")[0] for c in ("PUT", "DELETE")]
            priksa("PUT lan DELETE liwat dalan()", asil == [200, 200], str(asil))
            kode, sirah, _ = s.njaluk("GET", "/alih?tujuan=/api/wong/7")
            kode2, sirah2, _ = s.njaluk("GET", "/alih?tujuan=https://ala.example/x")
            kode3, sirah3, _ = s.njaluk("GET", "/alih?tujuan=//ala.example/x")
            priksa("pengalihan 303 lokal wae, njaba saka dhata dadi oyod",
                   kode == 303 and sirah.get("location") == "/api/wong/7" and aman(sirah)
                   and sirah2.get("location") == "/" and sirah3.get("location") == "/",
                   f"{sirah} {sirah2} {sirah3}")
            kode, sirah, isi = s.njaluk("GET", "/ora-ana")
            kode2, sirah2, isi2 = s.njaluk("GET", "/api/ora-ana")
            priksa("404 kaca rapi lan 404 JSON kanggo /api/",
                   kode == 404 and "404 — Halaman tidak ditemukan" in isi and aman(sirah)
                   and kode2 == 404 and "galat" in json.loads(isi2) and aman(sirah2),
                   f"{kode} {kode2} {isi2}")
            kode, sirah, isi = s.njaluk("POST", "/api/wong/42")
            priksa("405 mawa Allow wutuh",
                   kode == 405 and sirah.get("allow") == "GET, PUT, DELETE"
                   and aman(sirah), f"{kode} {sirah}")
            kode, sirah, isi = s.njaluk("GET", "/panik")
            kode2, sirah2, isi2 = s.njaluk("GET", "/api/meneng")
            priksa("500 panik lan tanpa wangsulan, rincian ora bocor",
                   kode == 500 and "500 — Galat di server" in isi
                   and "panicked" not in isi and "out of bounds" not in isi
                   and ".rs" not in isi and "runtime" not in isi and aman(sirah)
                   and kode2 == 500 and "galat" in json.loads(isi2),
                   f"{kode} {isi[-300:]} {kode2} {isi2}")
            kode, sirah, isi = s.njaluk("GET", "/ajeg/halo.txt")
            kode_h, _, isi_h = s.njaluk("HEAD", "/ajeg/halo.txt")
            priksa("berkas ajeg 200/HEAD mawa sirah keamanan",
                   kode == 200 and isi == "halo ajeg\n" and aman(sirah)
                   and "max-age=3600" in sirah["cache-control"]
                   and kode_h == 200 and isi_h == "", f"{kode} {sirah}")
            kasus = [s.njaluk("GET", d) for d in
                     ("/ajeg/../njaba.txt", "/ajeg/%2e%2e/njaba.txt",
                      "/ajeg/.rahasia", "/ajeg/ora-ana.txt")]
            kode_m, sirah_m, _ = s.njaluk("POST", "/ajeg/halo.txt")
            priksa("ajeg: traversal/ndhelik 403, ilang 404, POST 405 Allow",
                   [k[0] for k in kasus] == [403, 403, 403, 404]
                   and all("RAHASIA" not in k[2] and "NJABA" not in k[2] for k in kasus)
                   and all(aman(k[1]) for k in kasus)
                   and kode_m == 405 and sirah_m.get("allow") == "GET, HEAD",
                   f"{[(k[0], k[2][-80:]) for k in kasus]} {kode_m} {sirah_m}")
            # Sirah mentah wae: parser nolak saka Content-Length sadurunge
            # awak diwaca, dadi ngirim awak wutuh mung dadi pipa pedhot.
            with socket.create_connection(("127.0.0.1", s.port), timeout=10) as mentah:
                mentah.sendall(b"POST /api/json HTTP/1.1\r\nHost: 127.0.0.1\r\n"
                               b"Content-Type: application/json\r\n"
                               b"Content-Length: 1048577\r\n\r\n{}")
                kode = int(mentah.recv(4096).split(b" ")[1])
            priksa("wates isi runtime 1 MiB: 413 sadurunge sing nangani",
                   kode == 413, str(kode))
        finally:
            log = s.mandheg()
        priksa("dhaptar sah kabeh, rusak/pindho ditolak salah",
               "kadhaptar true true true true true true true true true true 9" in log
               and "ditolak false false false false false false false false" in log, log)
        priksa("cathetan cara/dalan/kode tanpa pitakon, kuki, isi",
               "GET / 200" in log and "POST /api/wong/42 405" in log
               and "RAHASIA-PITAKON" not in log and "RAHASIA-KUKI" not in log
               and "Arin Cantik" not in log, log)

        # ---- Conto absensi_situs wutuh --------------------------------
        kasil, log = kompile(OYOD / "uji" / "fixtures" / "contoh-lama" / "absensi_situs" / "utama.jowo", w / "absensi")
        priksa("contoh absensi_situs terkompile", kasil, log[-600:])
        dhata = w / "absensi.json"
        env = {"ABSENSI_SITUS_DATA": str(dhata)}
        s = Server(w / "absensi", port_kosong(), env)
        try:
            kode, sirah, isi = s.njaluk("GET", "/")
            priksa("absensi: kaca Indonesia responsif, tanpa CDN/njaba",
                   kode == 200 and "Absensi karyawan" in isi and "Tambah absensi" in isi
                   and 'name="viewport"' in isi and "http://" not in isi
                   and "https://" not in isi and "<link" not in isi
                   and 'src="' not in isi and aman(sirah), isi[:400])
            kode, _, isi = s.njaluk(
                "POST", "/api/absensi",
                json.dumps({"nama": "Sari <script>alert(1)</script>",
                            "tanggal": "2026-12-15", "status": "Hadir",
                            "catatan": "pagi"}),
                {"Content-Type": "application/json"})
            priksa("absensi: POST JSON 201 pesen+id",
                   kode == 201 and json.loads(isi)["id"] == 1, isi)
            kode, sirah, _ = s.njaluk(
                "POST", "/absensi", "nama=Budi&tanggal=2026-12-15&status=Telat&catatan=macet",
                {"Content-Type": "application/x-www-form-urlencoded"})
            priksa("absensi: formulir biyasa 303 menyang kaca kasil",
                   kode == 303 and sirah.get("location") == "/?kasil=1", f"{kode} {sirah}")
            kode, _, isi = s.njaluk("GET", "/")
            priksa("absensi: dhaptar mawa escaping XSS lan tandha kahanan",
                   "Sari &lt;script&gt;alert(1)&lt;/script&gt;" in isi
                   and "<script>alert" not in isi and "Budi" in isi
                   and "jowo-tandha-sukses" in isi and "jowo-tandha-eling" in isi, "")
            kode, _, isi = s.njaluk("GET", "/?golekan=budi")
            kode2, _, isi2 = s.njaluk("GET", "/api/absensi?golekan=TELAT")
            priksa("absensi: golekan server lan API ora mbedakake aksara",
                   "Budi" in isi and "Sari &lt;" not in isi
                   and [x["nama"] for x in json.loads(isi2)["dhata"]] == ["Budi"],
                   isi2)
            kode, _, isi = s.njaluk("GET", "/api/absensi/2")
            kode2, _, isi2 = s.njaluk("GET", "/api/absensi/99")
            priksa("absensi: API siji liwat :id lan 404 JSON",
                   kode == 200 and json.loads(isi)["nama"] == "Budi"
                   and kode2 == 404 and "galat" in json.loads(isi2), f"{isi} {isi2}")
            kasus = [
                {"nama": "  ", "tanggal": "2026-12-15", "status": "Hadir", "catatan": ""},
                {"nama": "Cici", "tanggal": "2026-02-30", "status": "Hadir", "catatan": ""},
                {"nama": "Cici", "tanggal": "2026-12-15", "status": "Mbolos", "catatan": ""},
                {"nama": "Budi", "tanggal": "2026-12-15", "status": "Hadir", "catatan": ""},
                {"nama": "Cici", "tanggal": "2026-12-15", "status": "Hadir", "catatan": "x" * 601},
            ]
            asil = [s.njaluk("POST", "/api/absensi", json.dumps(k),
                             {"Content-Type": "application/json"}) for k in kasus]
            kode_r, _, _ = s.njaluk("POST", "/api/absensi", "{rusak",
                                    {"Content-Type": "application/json"})
            priksa("absensi: validasi kosong/tanggal/status/pindho/dawa 422, JSON rusak 400",
                   [a[0] for a in asil] == [422] * 5
                   and all("galat" in json.loads(a[2]) for a in asil)
                   and kode_r == 400, f"{[(a[0], a[2]) for a in asil]} {kode_r}")
        finally:
            s.mandheg()
        s = Server(w / "absensi", port_kosong(), env)
        try:
            kode, _, isi = s.njaluk("GET", "/api/absensi")
            priksa("absensi: dhata JSON atomik tetep sawise restart",
                   kode == 200 and len(json.loads(isi)["dhata"]) == 2
                   and json.loads(dhata.read_text(encoding="utf-8"))[1]["nama"] == "Budi",
                   isi)
        finally:
            s.mandheg()

        # ---- Komposisi layanan: SQLite + sesi + CSRF -------------------
        pustaka_ana = all(any((Path(d) / n).exists() for d in
                              ("/usr/lib/x86_64-linux-gnu", "/usr/lib/aarch64-linux-gnu",
                               "/usr/lib", "/lib/x86_64-linux-gnu"))
                          for n in ("libssl.so.3", "libsqlite3.so.0", "libargon2.so.1"))
        if not pustaka_ana:
            LEWATI.append("layanan")
            print("LEWATI layanan: libssl3/libsqlite3-0/libargon2-1 ora ana")
        else:
            sumber = gawe(w / "layanan", "utama.jowo", LAYANAN_UJI)
            kasil, log = kompile(sumber, w / "layanan" / "app")
            priksa("situs + layanan terkompile", kasil, log[-600:])
            if kasil:
                s = Server(w / "layanan" / "app", port_kosong(),
                           {"DB_UJI": str(w / "uji.db")})
                try:
                    kode, sirah, _ = s.njaluk("GET", "/mlebu")
                    kuki = sirah.get("set-cookie", "").split(";")[0]
                    kode2, _, isi = s.njaluk("GET", "/api/tandha", sirah={"Cookie": kuki})
                    tandha = json.loads(isi)["tandha"]
                    awak = json.dumps({"isine": "halo-sqlite"})
                    tanpa = s.njaluk("POST", "/api/simpen", awak,
                                     {"Content-Type": "application/json", "Cookie": kuki})
                    karo = s.njaluk("POST", "/api/simpen", awak,
                                    {"Content-Type": "application/json", "Cookie": kuki,
                                     "X-Tandha-CSRF": tandha})
                    kode3, _, isi3 = s.njaluk("GET", "/api/cathetan")
                    priksa("situs + sesi/CSRF/SQLite: tanpa tandha 403, mawa tandha kasimpen",
                           kode == 200 and kuki and len(tandha) == 64
                           and tanpa[0] == 403 and karo[0] == 201
                           and json.loads(isi3) == {"isine": "halo-sqlite"},
                           f"{kode} {kuki!r} {tanpa} {karo} {isi3}")
                finally:
                    s.mandheg()

        # ---- Jeneng dipesan, cache, proyek, galat sadurunge rustc ------
        d = w / "dipesan"
        gawe(d, "situs.jowo", 'fungsi cacah_dalan() -> utuh:\n    mbalekake 99\n')
        sumber = gawe(d, "utama.jowo", 'nganggo situs\n\nnulis situs.WATES_ISI, situs.cacah_dalan()\n')
        r = lakokake([JOWO, sumber], wates=60)
        priksa("jeneng baku situs dipesan: situs.jowo lokal ora nimpa",
               r.returncode == 0 and r.stdout.strip() == "1048576 0",
               r.stdout + r.stderr)
        salinan = w / "pustaka-salinan"
        shutil.copytree(OYOD / "pustaka", salinan)
        env = {"JOWO_PUSTAKA": str(salinan)}
        kapisan = lakokake([JOWO, sumber], env=env, wates=60)
        berkas = salinan / "web" / "situs.jowo"  # v0.1.3: paket web
        berkas.write_text(berkas.read_text(encoding="utf-8").replace(
            "iki WATES_ISI = 1048576", "iki WATES_ISI = 12345"), encoding="utf-8")
        kapindho = lakokake([JOWO, sumber], env=env, wates=60)
        priksa("berkas pustaka situs diwaca tenan lan cache ora basi",
               kapisan.stdout.strip() == "1048576 0"
               and kapindho.stdout.strip() == "12345 0",
               f"{kapisan.stdout + kapisan.stderr!r} {kapindho.stdout + kapindho.stderr!r}")

        proyek = w / "proyek"
        gawe(proyek, "jowo.proyek", "jeneng = situs-proyek\nutama = utama.jowo\n")
        gawe(proyek, "utama.jowo",
             'nganggo situs\n\nfungsi omah(klien: sambungan, p: panjaluk):\n'
             '    situs.pesen_json(klien, 200, "halo")\n\n'
             'iki a = situs.jupuk("/", omah)\nnulis situs.cacah_dalan()\n')
        r = lakokake([JOWO, "bangun"], cwd=proyek, wates=120)
        binari = proyek / "asil" / "situs-proyek"
        r2 = lakokake([binari], wates=30) if binari.is_file() else None
        priksa("proyek jowo.proyek mawa modul situs dibangun lan mlaku",
               r.returncode == 0 and r2 is not None and r2.stdout.strip() == "1",
               r.stdout + r.stderr)

        ditolak("jinising kliru: pola dudu tulisan",
                gawe(w / "kliru", "a.jowo",
                     'nganggo situs\n\nfungsi o(klien: sambungan, p: panjaluk):\n'
                     '    situs.pesen_json(klien, 200, "x")\n\niki x = situs.jupuk(7, o)\n'))
        ditolak("sing nangani kliru tandha tangane",
                gawe(w / "kliru", "b.jowo",
                     'nganggo situs\n\nfungsi o(p: panjaluk):\n    iki _x = 1\n\n'
                     'iki x = situs.jupuk("/", o)\n'), ["sambungan"])
        ditolak("cekelan dudu sing nangani (kudu fungsi mawa jeneng)",
                gawe(w / "kliru", "c.jowo",
                     'nganggo situs\n\niki o = fungsi (klien: sambungan, p: panjaluk): situs.pesen_json(klien, 200, "x")\n'
                     'iki x = situs.jupuk("/", o)\n'))
        ditolak("silihan &owah sing isih urip ditolak liwat situs",
                gawe(w / "kliru", "d.jowo",
                     'nganggo situs\n\niki jeneng = "Arin"\niki r = &owah jeneng\n'
                     'nulis situs.kaca_galat(404, "X", jeneng)\n*r = "Budi"\nnulis jeneng\n'),
                ["galat silihan"])
        ditolak("fungsi situs sing ora ana ditolak cetha",
                gawe(w / "kliru", "e.jowo",
                     'nganggo situs\n\niki x = situs.ora_ana_iki()\n'), ["ora_ana_iki"])

        berkas = [OYOD / "pustaka" / "web" / "situs.jowo",
                  OYOD / "uji" / "fixtures" / "contoh-lama" / "absensi_situs" / "utama.jowo"]
        r = lakokake([JOWO, "rapikake", "--priksa", *berkas])
        priksa("rapikake --priksa situs lan conto", r.returncode == 0,
               r.stdout + r.stderr)
        r = lakokake([JOWO, "peling", "--kenceng", *berkas])
        priksa("peling --kenceng situs lan conto tanpa peling",
               r.returncode == 0 and "ora ana peling" in r.stdout + r.stderr,
               r.stdout + r.stderr)

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus, {len(GAGAL)} gagal, "
          f"{len(LEWATI)} dilewati"
          + (f"; gagal: {GAGAL}" if GAGAL else "")
          + (f"; dilewati: {LEWATI}" if LEWATI else ""))
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
