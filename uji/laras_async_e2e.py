#!/usr/bin/env python3
"""E2E Laras bebarengan (async) v0.27.0 tahap 4.

Laras mung framework konsumen runtime async inti: rute
bebarengan, sumber CRUD bebarengan, model/auth/antrean
*_bebarengan, rute njero auth bebarengan, lan campuran
rute sinkron+bebarengan ing siji worker. Sing dibuktekake:
handler alon ora nahan halo/dashboard, akeh handler alon
mlaku paralel, CRUD model async bener bebarengan, mlebu
formulir 303 dashboard (dudu JSON), tambah karyawan cookie
jar 303 ora 403, rong sesi bebarengan ora tertukar
flash/isi, panik handler async 500 banjur halo 200, klien
pedhot nalika handler ngenteni, job async diproses worker
(parkir jupuk_kerja_bebarengan), Hansip nolak pangolah
sinkron kanggo rute bebarengan lan suwalike, lan conto
glowing bangun+mlaku GET / 200 nganti SIGINT (regresi
--oyod) mawa rute statistik bebarengan.

Lakokake: python3 uji/laras_async_e2e.py [jalur-jowo]
Bukti VM loopback wae; HP/Winlator/PC/internet durung.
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
import threading
import time
import urllib.parse
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
ENV = dict(os.environ)
for _k in ("JOWO_DATABASE_URL", "DATABASE_URL", "LARAS_PORT", "LARAS_DB",
           "LARAS_DB_JINIS", "LARAS_KAHANAN", "LARAS_WORKER"):
    ENV.pop(_k, None)
ENV["JOWO_DALAN"] = str(OYOD / "pustaka")
ENV["JOWO_TANPA_CACHE"] = "1"
GAGAL, CACAH = [], 0


def cek(jeneng, bener, rinci=""):
    global CACAH
    CACAH += 1
    if bener:
        print(f"  ok {jeneng}")
    else:
        GAGAL.append(jeneng)
        print(f"  GAGAL {jeneng}: {str(rinci)[:400]}")


def port_bebas():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Klien:
    """Klien HTTP mawa kuki lan CSRF (kaya laras_e2e)."""

    def __init__(self, port):
        self.port = port
        self.kuki = {}
        self.csrf = ""
        self.csrf_tamu = ""

    def njaluk(self, cara, dalan, isi=None, sirah=None, json_isi=True):
        awak = b""
        sirah_kabeh = {}
        if isi is not None:
            if json_isi and isinstance(isi, (dict, list)):
                awak = json.dumps(isi).encode()
                sirah_kabeh["Content-Type"] = "application/json"
            elif isinstance(isi, dict):
                awak = urllib.parse.urlencode(isi).encode()
                sirah_kabeh["Content-Type"] = "application/x-www-form-urlencoded"
            else:
                awak = isi if isinstance(isi, bytes) else str(isi).encode()
        if self.kuki:
            sirah_kabeh["Cookie"] = "; ".join(
                f"{k}={v}" for k, v in self.kuki.items())
        if cara not in ("GET", "HEAD") and (self.csrf or self.csrf_tamu):
            sirah_kabeh["X-Tandha-CSRF"] = self.csrf or self.csrf_tamu
        sirah_kabeh.update(sirah or {})
        sambungan = http.client.HTTPConnection("127.0.0.1", self.port, timeout=20)
        sambungan.request(cara, dalan, body=awak, headers=sirah_kabeh)
        wangsulan = sambungan.getresponse()
        data = wangsulan.read()
        sirah_wangsulan = {k.lower(): v for k, v in wangsulan.getheaders()}
        sambungan.close()
        for jeneng, nilai in wangsulan.getheaders():
            if jeneng.lower() == "set-cookie":
                pasangan = nilai.split(";")[0]
                if "=" in pasangan:
                    k, v = pasangan.split("=", 1)
                    if v:
                        self.kuki[k.strip()] = v.strip()
                    else:
                        self.kuki.pop(k.strip(), None)
        # Titipan CSRF tamu dirotasi nalika mlebu; tindakake.
        if self.kuki.get("laras_csrf_tamu"):
            self.csrf_tamu = self.kuki["laras_csrf_tamu"]
        return wangsulan.status, sirah_wangsulan, data.decode("utf-8", "replace")

    def jupuk_csrf_tamu(self):
        self.njaluk("GET", "/laras/mlebu")
        self.csrf_tamu = self.kuki.get("laras_csrf_tamu", "")
        return self.csrf_tamu

    def mlebu_formulir(self, jeneng, sandi):
        self.jupuk_csrf_tamu()
        return self.njaluk("POST", "/laras/mlebu",
                           {"jeneng": jeneng, "sandi": sandi},
                           json_isi=False)


def ngenteni_server(port, proses, timeout=30):
    pungkasan = time.time() + timeout
    while time.time() < pungkasan:
        if proses.poll() is not None:
            metu, galat = proses.communicate()
            raise RuntimeError(f"server mati dhisik:\n{metu}\n{galat}")
        try:
            kode, _, _ = Klien(port).njaluk("GET", "/laras/sehat")
            if kode == 200:
                return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError("server ora siyap ing wektu")


APP = r'''
nganggo laras
nganggo web
nganggo data

# Penangan job bebarengan: nulis cathetan nganggo storage
# bebarengan; job panik kudu dadi gagal katon, dudu worker mati.
bebarengan fungsi pangolah_kerja_bebarengan(jeneng: tulisan, isi: tulisan) -> bolean:
    yen jeneng == "tulis-cathetan":
        ngenteni turu_milidhetik(10)
        cocogake ngenteni laras.simpen_berkas_bebarengan("cathetan.txt", isi):
            Kasil(dalan):
                mbalekake bener
            Kliru(galat):
                mbalekake salah
    yen jeneng == "panik-job":
        iki nol = 0
        iki asil = 1 / nol
        mbalekake asil == 1
    mbalekake salah

fungsi halo(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    laras.wangsul_teks(klien, 200, "halo")

bebarengan fungsi alon200(klien: sambungan, p: panjaluk) -> kosong:
    yen ora ngenteni laras.panjaluk_miwiti_bebarengan(klien, p):
        mbalekake
    ngenteni turu_milidhetik(200)
    laras.wangsul_teks(klien, 200, "alon200")

bebarengan fungsi alon50(klien: sambungan, p: panjaluk) -> kosong:
    yen ora ngenteni laras.panjaluk_miwiti_bebarengan(klien, p):
        mbalekake
    ngenteni turu_milidhetik(50)
    laras.wangsul_teks(klien, 200, "alon50")

bebarengan fungsi alon2000(klien: sambungan, p: panjaluk) -> kosong:
    yen ora ngenteni laras.panjaluk_miwiti_bebarengan(klien, p):
        mbalekake
    ngenteni turu_milidhetik(2000)
    laras.wangsul_teks(klien, 200, "alon2000")

bebarengan fungsi rusak(klien: sambungan, p: panjaluk) -> kosong:
    yen ora ngenteni laras.panjaluk_miwiti_bebarengan(klien, p):
        mbalekake
    ngenteni turu_milidhetik(10)
    iki nol = 0
    iki asil = 1 / nol
    laras.wangsul_teks(klien, 200, dadi_tulisan(asil))

fungsi dashboard(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    cocogake laras.sapa(p):
        Ana(jeneng):
            laras.wangsul_teks(klien, 200, "dashboard " + jeneng)
        OraAna:
            laras.wangsul_teks(klien, 200, "dashboard tamu")

fungsi kaca_karyawan(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    iki isi = ""
    cocogake laras.pesen_sapisan_jupuk(p):
        Ana(pesen):
            isi = isi + "PESEN:" + pesen + "\n"
        OraAna:
            isi = isi + "PESEN:\n"
    cocogake laras.model_kabeh("karyawan"):
        Kasil(baris_kabeh):
            kanggo i ing 0 nganti data.json_cacah(baris_kabeh) - 1:
                cocogake data.json_jupuk_indeks(baris_kabeh, i):
                    Ana(baris):
                        isi = isi + laras.nilai_teks(baris, "jeneng") + "\n"
                    OraAna:
                        isi = isi + "?\n"
        Kliru(galat):
            isi = isi + "galat " + galat
    laras.wangsul_teks(klien, 200, isi)

fungsi tambah_karyawan(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    iki aturan = ["jeneng:wajib|teks|dawa_min:3|dawa_maks:80", "email:wajib|email|dawa_maks:120", "departemen_id:wajib|utuh"]
    cocogake laras.validasi_utawa_galat(klien, p, aturan):
        Ana(data_bersih):
            iki _aktif = data.json_atur(&owah data_bersih, "aktif", data.json_saka_bolean(bener))
            cocogake laras.model_gawe("karyawan", data_bersih):
                Kasil(baris):
                    laras.pesen_sapisan_simpen(klien, p, "Karyawan " + laras.nilai_teks(baris, "jeneng") + " wis ditambah.")
                    laras.alih(klien, "/karyawan")
                Kliru(galat):
                    laras.galat(klien, p, 422, galat)
        OraAna:
            iki _liwat = 0

bebarengan fungsi statistik(klien: sambungan, p: panjaluk) -> kosong:
    yen ora ngenteni laras.panjaluk_miwiti_bebarengan(klien, p):
        mbalekake
    iki q = laras.takon("karyawan")
    iki cacah = 0
    cocogake ngenteni laras.takon_cacah_bebarengan(q):
        Kasil(n):
            cacah = n
        Kliru(galat):
            cacah = 0 - 1
    iki objek = data.json_objek_kosong()
    iki _a = data.json_atur(&owah objek, "cacah_karyawan", data.json_saka_utuh(cacah))
    iki _b = data.json_atur(&owah objek, "bebarengan", data.json_saka_bolean(bener))
    laras.wangsul_json(klien, 200, objek)

bebarengan fungsi gawe_async(klien: sambungan, p: panjaluk) -> kosong:
    yen ora ngenteni laras.panjaluk_miwiti_bebarengan(klien, p):
        mbalekake
    ngenteni turu_milidhetik(20)
    iki aturan = ["jeneng:wajib|teks|dawa_min:3|dawa_maks:80", "email:wajib|email|dawa_maks:120", "departemen_id:wajib|utuh"]
    cocogake ngenteni laras.validasi_utawa_galat_bebarengan(klien, p, aturan):
        Ana(data_bersih):
            iki _aktif = data.json_atur(&owah data_bersih, "aktif", data.json_saka_bolean(bener))
            cocogake ngenteni laras.model_gawe_bebarengan("karyawan", data_bersih):
                Kasil(baris):
                    iki wadhah = data.json_objek_kosong()
                    iki _a = data.json_atur(&owah wadhah, "data", baris)
                    laras.wangsul_json(klien, 201, wadhah)
                Kliru(galat):
                    laras.galat_json(klien, 422, galat)
        OraAna:
            iki _liwat = 0

bebarengan fungsi sapa_async(klien: sambungan, p: panjaluk) -> kosong:
    yen ora ngenteni laras.panjaluk_miwiti_bebarengan(klien, p):
        mbalekake
    cocogake ngenteni laras.auth_sapa_bebarengan(p):
        Ana(panganggo):
            laras.wangsul_json(klien, 200, panganggo)
        OraAna:
            laras.galat_json(klien, 401, "Durung mlebu.")

bebarengan fungsi kerja_async(klien: sambungan, p: panjaluk) -> kosong:
    yen ora ngenteni laras.panjaluk_miwiti_bebarengan(klien, p):
        mbalekake
    iki isi = data.json_objek_kosong()
    iki _a = data.json_atur(&owah isi, "isi", data.json_saka_tulisan(laras.isian(p, "isi")))
    cocogake ngenteni laras.kerja_kirim_bebarengan(laras.isian(p, "job"), isi):
        Kasil(id):
            laras.pesen_json(klien, 200, "kerja kaantre")
        Kliru(galat):
            laras.galat_json(klien, 422, galat)

iki konfig = laras.konfig_gawan()
konfig.port = tulisan_dadi_utuh(sakubeng("LARAS_PORT"))
konfig.worker = 1
konfig.mode = "pangembangan"
konfig.pangolah_kerja_bebarengan = pangolah_kerja_bebarengan
konfig.pangolah_kerja_bebarengan_urip = bener
laras.wiwit(konfig)
iki _m1 = laras.model_dhaftar("departemen", "departemen", ["jeneng:teks:wajib:unik", "katrangan:teks"])
iki _m2 = laras.model_dhaftar("karyawan", "karyawan", ["jeneng:teks:wajib", "email:teks:wajib:unik:email", "departemen_id:utuh:wajib", "aktif:bolean"])
iki _r1 = laras.relasi_dhaftar("karyawan", "departemen", "duweke", "departemen", "departemen_id")
iki _t1 = laras.sql_lakokake("CREATE TABLE IF NOT EXISTS departemen (id INTEGER PRIMARY KEY AUTOINCREMENT, jeneng TEXT NOT NULL UNIQUE, katrangan TEXT, digawe INTEGER NOT NULL DEFAULT 0, diowahi INTEGER NOT NULL DEFAULT 0, dibusak INTEGER NOT NULL DEFAULT 0)", [])
iki _t2 = laras.sql_lakokake("CREATE TABLE IF NOT EXISTS karyawan (id INTEGER PRIMARY KEY AUTOINCREMENT, jeneng TEXT NOT NULL, email TEXT NOT NULL UNIQUE, departemen_id INTEGER NOT NULL, aktif INTEGER, digawe INTEGER NOT NULL DEFAULT 0, diowahi INTEGER NOT NULL DEFAULT 0, dibusak INTEGER NOT NULL DEFAULT 0)", [])
iki _admin = laras.auth_dhaftar("admin", "admin@contoh.id", "sandi-admin-contoh", "admin")
iki data_dep = data.json_objek_kosong()
iki _d1 = data.json_atur(&owah data_dep, "jeneng", data.json_saka_tulisan("Teknik"))
iki _d2 = data.json_atur(&owah data_dep, "katrangan", data.json_saka_tulisan("Tim teknik"))
iki _dep = laras.model_gawe("departemen", data_dep)
iki _j1 = laras.kerja_dhaftar("tulis-cathetan", 2, 10)
iki _j2 = laras.kerja_dhaftar("panik-job", 1, 10)
iki a = laras.rute_jupuk!("/halo", halo)
iki b = laras.rute_jupuk_bebarengan!("/alon200", alon200)
iki c = laras.rute_jupuk_bebarengan!("/alon50", alon50)
iki d = laras.rute_jupuk_bebarengan!("/alon2000", alon2000)
iki e = laras.rute_jupuk_bebarengan!("/rusak", rusak)
iki f = laras.rute_jupuk!("/dashboard", dashboard)
iki _kf = laras.rute_kebijakan("GET", "/dashboard", "mlebu")
iki g = laras.rute_jupuk!("/karyawan", kaca_karyawan)
iki _kg = laras.rute_kebijakan("GET", "/karyawan", "mlebu")
iki h = laras.rute_kirim!("/karyawan", tambah_karyawan)
iki _kh = laras.rute_kebijakan("POST", "/karyawan", "mlebu")
iki i = laras.rute_jupuk_bebarengan!("/api/statistik-bebarengan", statistik)
iki j = laras.rute_kirim_bebarengan!("/api/gawe-async", gawe_async)
iki _kj = laras.rute_kebijakan("POST", "/api/gawe-async", "mlebu")
iki k = laras.rute_jupuk_bebarengan!("/api/sapa-async", sapa_async)
iki _kk = laras.rute_kebijakan("GET", "/api/sapa-async", "mlebu")
iki l = laras.rute_kirim_bebarengan!("/api/kerja-async", kerja_async)
iki _kl = laras.rute_kebijakan("POST", "/api/kerja-async", "mlebu")
iki m = laras.rute_sumber_bebarengan("/api/karyawan-async", "karyawan", "mlebu")
iki _wates = web.rute_atur_wates(10000, 1000000)
iki kode_prentah = laras.prentah(konfig)
yen kode_prentah >= 0:
    metu(kode_prentah)
laras.mlaku(konfig)
'''


def kompile(sumber, metu, wadah):
    dalan = wadah / (metu + ".jowo")
    dalan.write_text(sumber)
    asil = subprocess.run(
        [str(JOWO), "kompile", str(dalan), "-o", str(wadah / metu),
         "--target", "linux-x86_64"],
        capture_output=True, text=True, env=ENV, timeout=600, cwd=wadah)
    return asil


def uji_hansip(wadah):
    print("== Hansip pangolah bebarengan ==")
    salah1 = ('nganggo laras\nnganggo web\n'
              'fungsi halo(klien: sambungan, p: panjaluk):\n'
              '    laras.wangsul_teks(klien, 200, "halo")\n'
              'iki a = laras.rute_jupuk_bebarengan!("/halo", halo)\n')
    asil = kompile(salah1, "salah1", wadah)
    cek("Hansip nolak pangolah sinkron rute bebarengan",
        asil.returncode != 0 and "Bosok" in (asil.stdout + asil.stderr),
        asil.stdout + asil.stderr)
    salah2 = ('nganggo laras\nnganggo web\n'
              'bebarengan fungsi halo(klien: sambungan, p: panjaluk) -> kosong:\n'
              '    laras.wangsul_teks(klien, 200, "halo")\n'
              'iki a = laras.rute_jupuk!("/halo", halo)\n')
    asil = kompile(salah2, "salah2", wadah)
    cek("Hansip nolak pangolah bebarengan rute sinkron",
        asil.returncode != 0 and "Bosok" in (asil.stdout + asil.stderr),
        asil.stdout + asil.stderr)


def uji_app(wadah):
    print("== aplikasi Laras bebarengan 1 worker ==")
    asil = kompile(APP, "app", wadah)
    cek("app kompile", asil.returncode == 0, asil.stdout + asil.stderr)
    if asil.returncode != 0:
        return
    binari = wadah / "app"
    port = port_bebas()
    env = {**ENV, "LARAS_PORT": str(port)}
    proses = subprocess.Popen([str(binari)], cwd=wadah, env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              text=True)
    try:
        ngenteni_server(port, proses)
        tamu = Klien(port)
        kode, _, awak = tamu.njaluk("GET", "/halo")
        cek("halo sinkron 200", kode == 200 and awak == "halo", awak)

        # Handler alon ora nahan halo (1 worker).
        asil_alon = {}

        def njaluk_alon():
            wiwit = time.time()
            k = Klien(port)
            kode2, _, awak2 = k.njaluk("GET", "/alon200")
            asil_alon["kode"] = kode2
            asil_alon["suwene"] = time.time() - wiwit

        utas = threading.Thread(target=njaluk_alon)
        utas.start()
        time.sleep(0.03)
        wiwit = time.time()
        kode, _, awak = tamu.njaluk("GET", "/halo")
        suwene_halo = time.time() - wiwit
        utas.join(timeout=10)
        cek("halo cepet nalika alon200 mlaku",
            kode == 200 and suwene_halo < 0.15,
            f"halo {suwene_halo:.3f}dtk")
        cek("alon200 rampung ~200ms",
            asil_alon.get("kode") == 200 and asil_alon.get("suwene", 0) >= 0.17,
            str(asil_alon))

        # 30 handler alon50 paralel (serial 1,5 dtk).
        kode_kabeh = []

        def njaluk_alon50():
            k = Klien(port)
            kode2, _, _ = k.njaluk("GET", "/alon50")
            kode_kabeh.append(kode2)

        utas_kabeh = [threading.Thread(target=njaluk_alon50) for _ in range(30)]
        wiwit = time.time()
        for u in utas_kabeh:
            u.start()
        for u in utas_kabeh:
            u.join(timeout=15)
        suwene = time.time() - wiwit
        cek("30x alon50 paralel",
            len(kode_kabeh) == 30 and all(k == 200 for k in kode_kabeh)
            and suwene < 0.9,
            f"{len(kode_kabeh)} kode, {suwene:.3f}dtk")
        print(f"     30x alon50: {suwene:.3f}dtk")

        # Dashboard tanpa mlebu -> alih login; mlebu formulir
        # 303 dashboard (dudu JSON).
        kode, sirah, _ = tamu.njaluk("GET", "/dashboard")
        cek("dashboard tamu alih login",
            kode in (302, 303) and "/laras/mlebu" in sirah.get("location", ""),
            f"{kode} {sirah}")
        admin = Klien(port)
        kode, sirah, awak = admin.mlebu_formulir("admin", "sandi-admin-contoh")
        cek("mlebu formulir 303 dashboard dudu JSON",
            kode == 303 and sirah.get("location") == "/dashboard"
            and "sesi_jowo" in admin.kuki,
            f"{kode} {sirah} {awak[:200]}")
        kode, _, awak = admin.njaluk("GET", "/dashboard")
        cek("dashboard admin 200", kode == 200 and "dashboard admin" in awak, awak)
        kode, _, awak = admin.njaluk("GET", "/api/sapa-async")
        cek("auth_sapa_bebarengan",
            kode == 200 and json.loads(awak)["peran"] == "admin", awak)

        # Tambah karyawan formulir cookie jar: 303, ora 403.
        kode, sirah, awak = admin.njaluk(
            "POST", "/karyawan",
            {"jeneng": "Arin Sari", "email": "arin@contoh.id",
             "departemen_id": "1"}, json_isi=False)
        cek("tambah karyawan 303 ora 403",
            kode == 303 and sirah.get("location") == "/karyawan",
            f"{kode} {sirah} {awak[:200]}")
        kode, _, awak = admin.njaluk("GET", "/karyawan")
        cek("karyawan kesimpen + pesen sapisan",
            kode == 200 and "Arin Sari" in awak
            and "PESEN:Karyawan Arin Sari wis ditambah." in awak, awak)

        # Rong sesi bebarengan: tambah karyawan bebarengan,
        # flash ora tertukar.
        liyane = Klien(port)
        liyane.jupuk_csrf_tamu()
        kode, sirah, awak = liyane.njaluk(
            "POST", "/laras/dhaftar",
            {"jeneng": "budi", "email": "budi@contoh.id",
             "sandi": "sandi-budi-123"}, json_isi=False)
        cek("dhaftar formulir 303 dashboard",
            kode == 303 and sirah.get("location") == "/dashboard",
            f"{kode} {sirah} {awak[:200]}")
        asil_tambah = {}

        def tambah(klien, jeneng, email, kunci):
            kode2, sirah2, _ = klien.njaluk(
                "POST", "/karyawan",
                {"jeneng": jeneng, "email": email, "departemen_id": "1"},
                json_isi=False)
            asil_tambah[kunci] = (kode2, sirah2.get("location"))

        u1 = threading.Thread(target=tambah,
                              args=(admin, "Citra Lestari", "citra@contoh.id", "admin"))
        u2 = threading.Thread(target=tambah,
                              args=(liyane, "Dodi Pratama", "dodi@contoh.id", "budi"))
        u1.start(); u2.start(); u1.join(timeout=15); u2.join(timeout=15)
        cek("rong tambah karyawan bebarengan 303",
            asil_tambah.get("admin") == (303, "/karyawan")
            and asil_tambah.get("budi") == (303, "/karyawan"),
            str(asil_tambah))
        _, _, awak_admin = admin.njaluk("GET", "/karyawan")
        _, _, awak_budi = liyane.njaluk("GET", "/karyawan")
        cek("flash rong sesi ora tertukar",
            "PESEN:Karyawan Citra Lestari wis ditambah." in awak_admin
            and "PESEN:Karyawan Dodi Pratama wis ditambah." in awak_budi
            and "Citra Lestari" in awak_budi and "Dodi Pratama" in awak_admin,
            awak_admin + "---" + awak_budi)
        _, _, awak_admin2 = admin.njaluk("GET", "/dashboard")
        _, _, awak_budi2 = liyane.njaluk("GET", "/dashboard")
        cek("sesi rong panganggo ora tertukar",
            "dashboard admin" in awak_admin2 and "dashboard budi" in awak_budi2,
            awak_admin2 + "/" + awak_budi2)

        # Sumber CRUD bebarengan.
        kode, _, awak = tamu.njaluk("GET", "/api/karyawan-async")
        cek("sumber async tamu 401", kode == 401, awak)
        kode, _, awak = admin.njaluk(
            "POST", "/api/karyawan-async",
            {"jeneng": "Eka Wulandari", "email": "eka@contoh.id",
             "departemen_id": 1, "aktif": True})
        data_eka = json.loads(awak) if kode == 201 else {}
        id_eka = data_eka.get("data", {}).get("id", 0)
        cek("sumber async gawe 201", kode == 201 and id_eka > 0, awak)
        kode, _, awak = admin.njaluk(
            "GET", f"/api/karyawan-async/{id_eka}?karo=departemen")
        cek("sumber async tampil+karo eager",
            kode == 200
            and json.loads(awak)["data"]["departemen"]["jeneng"] == "Teknik",
            awak)
        kode, _, awak = admin.njaluk(
            "PUT", f"/api/karyawan-async/{id_eka}",
            {"jeneng": "Eka Wulandari Anyar"})
        cek("sumber async owahi",
            kode == 200 and "Eka Wulandari Anyar" in awak, awak)
        kode, _, awak = admin.njaluk(
            "POST", "/api/karyawan-async",
            {"jeneng": "X", "email": "dudu-email", "departemen_id": 1})
        cek("sumber async validasi 422", kode == 422, awak)
        kode, _, awak = admin.njaluk("DELETE", f"/api/karyawan-async/{id_eka}")
        cek("sumber async busak", kode == 200, awak)
        kode, _, awak = admin.njaluk("GET", f"/api/karyawan-async/{id_eka}")
        cek("sumber async 404 sawise busak", kode == 404, awak)

        # Model async CRUD bebarengan: 20 gawe paralel.
        kode, _, awak = tamu.njaluk("GET", "/api/statistik-bebarengan")
        cacah_awal = json.loads(awak)["cacah_karyawan"]
        asil_gawe = []

        def gawe(nomer):
            k = Klien(port)
            k.kuki = dict(admin.kuki)
            k.csrf_tamu = admin.csrf_tamu
            kode2, _, awak2 = k.njaluk(
                "POST", "/api/gawe-async",
                {"jeneng": f"Karyawan Async {nomer}",
                 "email": f"async{nomer}@contoh.id", "departemen_id": 1})
            id2 = 0
            if kode2 == 201:
                id2 = json.loads(awak2)["data"]["id"]
            asil_gawe.append((kode2, id2))

        utas_kabeh = [threading.Thread(target=gawe, args=(n,)) for n in range(20)]
        wiwit = time.time()
        for u in utas_kabeh:
            u.start()
        for u in utas_kabeh:
            u.join(timeout=20)
        suwene = time.time() - wiwit
        cek("20 model gawe bebarengan bener",
            len(asil_gawe) == 20
            and all(k == 201 for k, _ in asil_gawe)
            and len({i for _, i in asil_gawe}) == 20,
            f"{asil_gawe} {suwene:.3f}dtk")
        kode, _, awak = tamu.njaluk("GET", "/api/statistik-bebarengan")
        cek("statistik bebarengan cacah mundhak 20",
            kode == 200
            and json.loads(awak)["cacah_karyawan"] == cacah_awal + 20
            and json.loads(awak)["bebarengan"] is True, awak)

        # Panik handler async -> 500, server urip.
        kode, _, awak = tamu.njaluk("GET", "/rusak")
        kode2, _, awak2 = tamu.njaluk("GET", "/halo")
        cek("panik handler async 500 banjur halo 200",
            kode == 500 and kode2 == 200, f"{kode} {kode2}")

        # Klien pedhot nalika handler ngenteni.
        soket = socket.create_connection(("127.0.0.1", port), timeout=5)
        soket.sendall(b"GET /alon2000 HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
        time.sleep(0.15)
        soket.close()
        time.sleep(0.3)
        kode, _, awak = tamu.njaluk("GET", "/halo")
        cek("klien pedhot banjur halo 200", kode == 200 and awak == "halo", awak)

        # Antre job async saka handler bebarengan.
        kode, _, awak = admin.njaluk(
            "POST", "/api/kerja-async",
            {"job": "tulis-cathetan", "isi": "cathetan async rampung"})
        cek("kerja_kirim_bebarengan kaantre", kode == 200, awak)
        kode, _, awak = admin.njaluk(
            "POST", "/api/kerja-async", {"job": "panik-job", "isi": "x"})
        cek("job panik kaantre", kode == 200, awak)
    finally:
        proses.send_signal(signal.SIGINT)
        try:
            proses.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proses.kill()
            proses.wait(timeout=5)

    # Worker sapisan: pangolah bebarengan diproses, panik
    # dadi gagal katon, proses metu 0.
    asil = subprocess.run([str(binari), "kerja-sapisan"], cwd=wadah, env=env,
                          capture_output=True, text=True, timeout=120)
    cek("kerja-sapisan pangolah bebarengan",
        asil.returncode == 0 and "kerja diproses: 2" in asil.stdout,
        asil.stdout + asil.stderr)
    cathetan = wadah / "simpen" / "cathetan.txt"
    cek("job async nulis storage",
        cathetan.exists() and "cathetan async rampung" in cathetan.read_text(),
        str(cathetan))
    asil = subprocess.run([str(binari), "kerja-gagal"], cwd=wadah, env=env,
                          capture_output=True, text=True, timeout=120)
    cek("job panik katon ing kerja-gagal",
        asil.returncode == 0 and "panik-job" in asil.stdout,
        asil.stdout + asil.stderr)


def uji_contoh_glowing(wadah):
    print("== conto-laras glowing bangun+mlaku ==")
    conto = wadah / "conto-laras"
    shutil.copytree(OYOD / "contoh-laras", conto)
    env = {**ENV, "LARAS_MODE": "pangembangan"}
    for args, jeneng in [(["laras", "migrasi"], "migrasi"),
                         (["laras", "seed"], "seed"),
                         (["laras", "bangun"], "bangun")]:
        asil = subprocess.run([str(JOWO)] + args, cwd=conto, env=env,
                              capture_output=True, text=True, timeout=600)
        cek(f"contoh jowo laras {jeneng}", asil.returncode == 0,
            asil.stdout + asil.stderr)
        if asil.returncode != 0:
            return
    binari = conto / "asil" / "conto-laras"
    cek("binari asil bangun ana", binari.exists(), str(binari))
    port = port_bebas()
    # mlaku liwat CLI (regresi --oyod): server kudu urip
    # nganti SIGINT, dudu metu "prentah ora dikenal".
    proses = subprocess.Popen(
        [str(JOWO), "laras", "mlaku", "--port", str(port)],
        cwd=conto, env=env, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        ngenteni_server(port, proses, timeout=60)
        tamu = Klien(port)
        kode, _, awak = tamu.njaluk("GET", "/")
        cek("contoh GET / glowing 200",
            kode == 200 and "Conto Laras" in awak, awak[:200])
        kode, _, awak = tamu.njaluk("GET", "/api/statistik-bebarengan")
        data_stat = json.loads(awak) if kode == 200 else {}
        cek("contoh statistik bebarengan",
            kode == 200 and data_stat.get("bebarengan") is True
            and data_stat.get("cacah_karyawan", 0) >= 2, awak)
        admin = Klien(port)
        kode, sirah, awak = admin.mlebu_formulir("admin", "sandi-admin-contoh")
        cek("contoh mlebu formulir 303 dashboard",
            kode == 303 and sirah.get("location") == "/dashboard",
            f"{kode} {sirah} {awak[:200]}")
        kode, _, awak = admin.njaluk("GET", "/dashboard")
        cek("contoh dashboard 200", kode == 200, awak[:200])
        kode, sirah, awak = admin.njaluk(
            "POST", "/karyawan",
            {"jeneng": "Fajar Nugroho", "email": "fajar@contoh.id",
             "departemen_id": "1", "gaji": "5000000"}, json_isi=False)
        cek("contoh tambah karyawan 303 ora 403",
            kode == 303 and sirah.get("location") == "/karyawan",
            f"{kode} {sirah} {awak[:200]}")
        cek("contoh mlaku isih urip sadurunge SIGINT",
            proses.poll() is None, str(proses.poll()))
    finally:
        # Ctrl-C terminal ngirim SIGINT menyang sak grup.
        os.killpg(proses.pid, signal.SIGINT)
        try:
            metu, galat = proses.communicate(timeout=15)
        except subprocess.TimeoutExpired:
            os.killpg(proses.pid, signal.SIGKILL)
            metu, galat = proses.communicate(timeout=5)
    cek("contoh mlaku tanpa galat --oyod",
        "prentah ora dikenal" not in (metu + galat), metu + galat)


def main():
    with tempfile.TemporaryDirectory(prefix="laras-async-") as tmp:
        wadah = Path(tmp)
        uji_hansip(wadah)
        uji_app(wadah)
        uji_contoh_glowing(wadah)
    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
