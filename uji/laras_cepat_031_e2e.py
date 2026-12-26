#!/usr/bin/env python3
"""E2E dalan panas Laras Jowo v0.31.0.

Sing dibuktekake:
- Saklar LARAS_CITHAKAN_DINAMIS: proses produksi tanpa
  sakubeng iku nganggo template terkompile (owahan berkas
  .cithakan sawise bangun ora katon), proses anyar mawa
  LARAS_CITHAKAN_DINAMIS=1 sing disetel sadurunge server
  miwiti nganggo jalur dinamis (owahan katon), lan mode
  pangembangan (--dev) owahan langsung katon muat maneh.
  Keputusan sakubeng di-cache sepisan saben proses, dadi
  semantik saklar tetep kanggo proses anyar.
- Konteks entheng: template bertipe/JSON flag kosong
  (ora nyebut csrf/sapa/flash) render bener lan ora
  ngonsumsi pesen sapisan; template sing butuh csrf/sapa/
  flash tetep nampa tandha CSRF panjaluk iki, sapa sesi,
  lan flash persis sepisan. cithakan_render_bertipe nganggo
  csrf parameter persis.
- Gerbang memo metadata: rute sapa_wae (halo/kosong) bola-
  bali bener, rute kebijakan mlebu tetep nolak tamu saben
  panjaluk lan mbukak sawise mlebu, POST tanpa tandha CSRF
  ditolak 403 lan mawa tandha tamu sing cocog ditampa.
- sakubeng runtime early-exit: nilai ana (kalebu ngandhut
  '='), kosong, ora ana, lan jeneng awalan saka jeneng liya
  bali persis.

Lakokake: python3 uji/laras_cepat_031_e2e.py [jalur-jowo]
Kompiler bootstrap: argumen, $JOWO_BIN, $JOWO, utawa
asil/jowo. Kaya uji/cithakan_bertipe_030_e2e.py,
suite ngompile kompiler/utama.jowo repo iki nganggo
bootstrap dadi jowo uji ing wadhah sementara, lan pustaka
repo iki diarahake liwat JOWO_PUSTAKA/JOWO_DALAN yen durung
disetel saka njaba.
"""
import http.client
import os
import re
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.parse
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
BOOTSTRAP = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN",
                   os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo"))
JOWO = BOOTSTRAP
ENV = dict(os.environ)
for _k in ("JOWO_DATABASE_URL", "DATABASE_URL", "LARAS_PORT", "LARAS_DB",
           "LARAS_DB_JINIS", "LARAS_KAHANAN", "LARAS_WORKER", "LARAS_ALAMAT",
           "LARAS_MODE", "LARAS_CITHAKAN_DINAMIS"):
    ENV.pop(_k, None)
if "JOWO_PUSTAKA" not in ENV:
    ENV["JOWO_PUSTAKA"] = str(OYOD / "pustaka")
if "JOWO_DALAN" not in ENV:
    ENV["JOWO_DALAN"] = str(OYOD / "pustaka")

lulus = 0
gagal = []


def cek(nama, kondisi, detail=""):
    global lulus
    if kondisi:
        lulus += 1
        print(f"  ok  {nama}")
    else:
        gagal.append(nama)
        print(f"GAGAL {nama} {str(detail)[:600]}")


def ringkesan():
    print(f"{lulus}/{lulus + len(gagal)} lulus")
    if gagal:
        print("gagal: " + ", ".join(gagal))
    return 1 if gagal else 0


def jalan(cmd, cwd=None, timeout=300, env_tambahan=None):
    env = dict(ENV)
    if env_tambahan:
        env.update(env_tambahan)
    return subprocess.run(cmd, capture_output=True, text=True,
                          timeout=timeout, cwd=cwd, env=env)


def port_bebas():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Klien:
    """Klien HTTP prasaja mawa kuki kanggo uji server."""

    def __init__(self, port):
        self.port = port
        self.kuki = {}

    def njaluk(self, cara, dalan, isi=None):
        sirah = {}
        awak = b""
        if isi is not None:
            awak = urllib.parse.urlencode(isi).encode()
            sirah["Content-Type"] = "application/x-www-form-urlencoded"
        if self.kuki:
            sirah["Cookie"] = "; ".join(
                f"{k}={v}" for k, v in self.kuki.items())
        sambungan = http.client.HTTPConnection("127.0.0.1", self.port,
                                               timeout=15)
        sambungan.request(cara, dalan, body=awak, headers=sirah)
        wangsulan = sambungan.getresponse()
        data = wangsulan.read()
        sirah_wangsulan = {k.lower(): v for k, v in wangsulan.getheaders()}
        for jeneng, nilai in wangsulan.getheaders():
            if jeneng.lower() == "set-cookie":
                pasangan = nilai.split(";")[0]
                if "=" in pasangan:
                    k, v = pasangan.split("=", 1)
                    if v:
                        self.kuki[k.strip()] = v.strip()
                    else:
                        self.kuki.pop(k.strip(), None)
        sambungan.close()
        return wangsulan.status, sirah_wangsulan, data.decode("utf-8", "replace")

    def jupuk(self, dalan):
        return self.njaluk("GET", dalan)


class Server:
    """Proses server mawa log berkas; tansah dipateni resik."""

    def __init__(self, cmd, cwd, port, log, env_tambahan=None):
        self.port = port
        self.log = log
        env = dict(ENV)
        if env_tambahan:
            env.update(env_tambahan)
        self._log_berkas = open(log, "w", encoding="utf-8")
        self.proses = subprocess.Popen(
            cmd, cwd=cwd, env=env, stdout=self._log_berkas,
            stderr=subprocess.STDOUT, text=True, start_new_session=True)

    def ngenteni(self, timeout=180):
        pungkasan = time.time() + timeout
        while time.time() < pungkasan:
            if self.proses.poll() is not None:
                return False
            try:
                kode, _, _ = Klien(self.port).jupuk("/laras/sehat")
                if kode == 200:
                    return True
            except OSError:
                time.sleep(0.2)
        return False

    def isi_log(self):
        try:
            self._log_berkas.flush()
            return Path(self.log).read_text(encoding="utf-8",
                                            errors="replace")[-2000:]
        except OSError:
            return ""

    def mandheg(self):
        try:
            os.killpg(self.proses.pid, signal.SIGTERM)
        except (ProcessLookupError, PermissionError):
            pass
        try:
            self.proses.wait(timeout=30)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(self.proses.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
            self.proses.wait(timeout=30)
        self._log_berkas.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.mandheg()
        return False


def tandha_csrf(awak):
    cocog = re.search(r'name="tandha_csrf" value="([^"]*)"', awak)
    return cocog.group(1) if cocog else ""


# ------------------------------------------------------------------
# Proyek Laras sementara
# ------------------------------------------------------------------

KONFIG = """jeneng = cepet031
mode = pangembangan
alamat = 127.0.0.1
port = 8767
worker = 2
db = laras.db
db_jinis = sqlite
"""

INTI = r'''
nganggo laras
nganggo "rute/web.jowo" dadi rute_web
nganggo "rute/api.jowo" dadi rute_api
nganggo "cithakan_kompile.jowo" dadi cithakan_kompile

iki konfig = laras.konfig_saka_berkas("laras.konfig")
laras.wiwit(konfig)
cithakan_kompile.ndhaftarake()
rute_web.ndhaftarake()
rute_api.ndhaftarake()
iki kode_prentah = laras.prentah(konfig)
yen kode_prentah >= 0:
    metu(kode_prentah)
laras.mlaku(konfig)
'''

PENANGAN = r'''
nganggo laras
nganggo web
nganggo data

wangun DataKosong:
    jeneng: tulisan
    gaji: utuh

wangun DataButuh:
    jeneng: tulisan

fungsi halo(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    laras.wangsul_teks(klien, 200, "halo-cepet")

fungsi kosong(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    iki jeneng = laras.pitakon(p, "jeneng")
    yen dawa(jeneng) == 0:
        jeneng = "Sari"
    iki data_kaca: DataKosong = DataKosong { jeneng: jeneng, gaji: 5000 }
    laras.cithakan_bertipe(klien, p, 200, "kosong.cithakan", data_kaca)

fungsi butuh(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    iki data_kaca: DataButuh = DataButuh { jeneng: "Sari" }
    laras.cithakan_bertipe(klien, p, 200, "butuh.cithakan", data_kaca)

fungsi butuh_csrf(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    iki data_kaca: DataButuh = DataButuh { jeneng: "Sari" }
    laras.cithakan_bertipe(klien, p, 200, "butuh_csrf.cithakan", data_kaca)

fungsi render_csrf(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    iki data_kaca: DataButuh = DataButuh { jeneng: "Sari" }
    cocogake laras.cithakan_render_bertipe("butuh_csrf.cithakan", data_kaca, "CSRF-031-UJI"):
        Kasil(html):
            laras.wangsul_kaca(klien, 200, html)
        Kliru(galat):
            laras.galat(klien, p, 500, "Render gagal: " + galat)

fungsi lawas_kosong(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    iki data_kaca = data.json_objek_kosong()
    iki _a = data.json_atur(&owah data_kaca, "judhul", data.json_saka_tulisan("Lawas Kosong"))
    laras.cithakan(klien, p, 200, "lawas_kosong.cithakan", data_kaca)

fungsi lawas_butuh(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    iki data_kaca = data.json_objek_kosong()
    iki _a = data.json_atur(&owah data_kaca, "judhul", data.json_saka_tulisan("Lawas Butuh"))
    laras.cithakan(klien, p, 200, "lawas_butuh.cithakan", data_kaca)

fungsi rahasia(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    laras.wangsul_teks(klien, 200, "rahasia-ok")

fungsi kirim(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    laras.wangsul_teks(klien, 200, "kirim-ok")

fungsi flash_setel(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    laras.pesen_sapisan_simpen(klien, p, "Pesen <flash> 031")
    laras.alih(klien, "/butuh")

fungsi mlebu_uji(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    iki _dhaftar = laras.auth_dhaftar("pengguna-031", "pengguna031@contoh.id", "sandi-uji-12345", "biasa")
    iki _mlebu = laras.auth_mlebu(klien, p, "pengguna-031", "sandi-uji-12345", "")
'''

RUTE_WEB = r'''
nganggo laras
nganggo web
nganggo "../pangolah/cepat.jowo" dadi pangolah_cepat

fungsi halo(klien: sambungan, p: panjaluk):
    pangolah_cepat.halo(klien, p)

fungsi kosong(klien: sambungan, p: panjaluk):
    pangolah_cepat.kosong(klien, p)

fungsi butuh(klien: sambungan, p: panjaluk):
    pangolah_cepat.butuh(klien, p)

fungsi butuh_csrf(klien: sambungan, p: panjaluk):
    pangolah_cepat.butuh_csrf(klien, p)

fungsi render_csrf(klien: sambungan, p: panjaluk):
    pangolah_cepat.render_csrf(klien, p)

fungsi lawas_kosong(klien: sambungan, p: panjaluk):
    pangolah_cepat.lawas_kosong(klien, p)

fungsi lawas_butuh(klien: sambungan, p: panjaluk):
    pangolah_cepat.lawas_butuh(klien, p)

fungsi rahasia(klien: sambungan, p: panjaluk):
    pangolah_cepat.rahasia(klien, p)

fungsi kirim(klien: sambungan, p: panjaluk):
    pangolah_cepat.kirim(klien, p)

fungsi flash_setel(klien: sambungan, p: panjaluk):
    pangolah_cepat.flash_setel(klien, p)

fungsi mlebu_uji(klien: sambungan, p: panjaluk):
    pangolah_cepat.mlebu_uji(klien, p)

fungsi ndhaftarake():
    iki a = laras.rute_jupuk!("/halo", halo)
    iki b = laras.rute_jupuk!("/kosong", kosong)
    iki c = laras.rute_jupuk!("/butuh", butuh)
    iki d = laras.rute_jupuk!("/butuh-csrf", butuh_csrf)
    iki e = laras.rute_jupuk!("/render-csrf", render_csrf)
    iki f = laras.rute_jupuk!("/lawas-kosong", lawas_kosong)
    iki g = laras.rute_jupuk!("/lawas-butuh", lawas_butuh)
    iki h = laras.rute_jupuk!("/rahasia", rahasia)
    iki i = laras.rute_kirim!("/kirim", kirim)
    iki j = laras.rute_jupuk!("/flash-setel", flash_setel)
    iki k = laras.rute_jupuk!("/mlebu-uji", mlebu_uji)
    iki _kebijakan = laras.rute_kebijakan("GET", "/rahasia", "mlebu")
'''

RUTE_API = r'''
nganggo laras
nganggo web

fungsi ndhaftarake():
    iki _liwat = 0
'''

# Flag kosong: ora nyebut csrf/sapa/pesen_sapisan babar pisan.
CITHAKAN_KOSONG = "<h1>Kosong {{ jeneng }} {{ gaji }}</h1>\n"
# Flag c wae.
CITHAKAN_BUTUH_CSRF = ("<h1>Csrf {{ jeneng }}</h1>"
                       "<form method=\"post\" action=\"/kirim\">{% csrf %}</form>\n")
# Flag c+s+f.
CITHAKAN_BUTUH = ("<h1>Butuh {{ jeneng }}</h1>"
                  "<p>sapa-{% yen sapa %}{{ sapa }}{% liyane %}tamu{% rampung %}</p>"
                  "{% yen pesen_sapisan %}<p>flash={{ pesen_sapisan }}</p>{% rampung %}"
                  "<form method=\"post\" action=\"/kirim\">{% csrf %}</form>\n")
CITHAKAN_LAWAS_KOSONG = "<h1>{{ judhul }}</h1>\n"
CITHAKAN_LAWAS_BUTUH = ("<h1>{{ judhul }}</h1>"
                        "<p>sapa-{% yen sapa %}{{ sapa }}{% liyane %}tamu{% rampung %}</p>"
                        "{% yen pesen_sapisan %}<p>flash={{ pesen_sapisan }}</p>{% rampung %}"
                        "<form method=\"post\" action=\"/kirim\">{% csrf %}</form>\n")

BERKAS_PROYEK = {
    "laras.konfig": KONFIG,
    "inti.jowo": INTI,
    "pangolah/cepat.jowo": PENANGAN,
    "rute/web.jowo": RUTE_WEB,
    "rute/api.jowo": RUTE_API,
    "ajeg/gaya.css": "body { margin: 0; }\n",
    "cithakan_kompile.jowo": (
        "# cithakan_kompile.jowo — berkas hasil generate, jangan diedit.\n"
        "nganggo web\nnganggo data\nnganggo laras\n\n"
        "fungsi ndhaftarake():\n    iki _liwat = 0\n"),
    "cithakan/kosong.cithakan": CITHAKAN_KOSONG,
    "cithakan/butuh_csrf.cithakan": CITHAKAN_BUTUH_CSRF,
    "cithakan/butuh.cithakan": CITHAKAN_BUTUH,
    "cithakan/lawas_kosong.cithakan": CITHAKAN_LAWAS_KOSONG,
    "cithakan/lawas_butuh.cithakan": CITHAKAN_LAWAS_BUTUH,
}

SAKUBENG_PROGRAM = r'''
nulis("ANA=" + sakubeng("UJI_ANA"))
nulis("AWALAN=" + sakubeng("UJI_AN"))
nulis("KOSONG=[" + sakubeng("UJI_KOSONG") + "]")
nulis("ORAANA=[" + sakubeng("UJI_ORA_ANA_XYZ") + "]")
nulis("PADHA=" + sakubeng("UJI_PADHA"))
'''


def gawe_proyek(oyod):
    for relatif, isi in BERKAS_PROYEK.items():
        dalan = oyod / relatif
        dalan.parent.mkdir(parents=True, exist_ok=True)
        dalan.write_text(isi, encoding="utf-8")


def uji_sakubeng(td):
    print("== sakubeng runtime early-exit ==")
    sumber = td / "sakubeng-uji.jowo"
    sumber.write_text(SAKUBENG_PROGRAM, encoding="utf-8")
    binari = td / "sakubeng-uji"
    r = jalan([str(JOWO), "--backend=asli", str(sumber), "-o", str(binari)],
              cwd=td)
    cek("kompile program sakubeng", r.returncode == 0 and binari.is_file(),
        (r.stdout + r.stderr)[-600:])
    if not binari.is_file():
        return
    r = jalan([str(binari)], cwd=td, env_tambahan={
        "UJI_ANA": "isi-ana", "UJI_AN": "isi-awalan", "UJI_KOSONG": "",
        "UJI_PADHA": "a=b=c"})
    pangarep = ("ANA=isi-ana\nAWALAN=isi-awalan\nKOSONG=[]\n"
                "ORAANA=[]\nPADHA=a=b=c\n")
    cek("sakubeng ana/awalan/kosong/ora-ana/nilai-ngandhut-padha persis",
        r.returncode == 0 and r.stdout == pangarep,
        (r.returncode, r.stdout, r.stderr[-400:]))


def uji_produksi(td, proyek, binari):
    print("== server produksi (tanpa saklar dinamis) ==")
    port = port_bebas()
    with Server([str(binari), "--produksi", "--port", str(port)],
                proyek, port, td / "produksi.log") as server:
        siyap = server.ngenteni()
        cek("server produksi siyap", siyap, server.isi_log())
        if not siyap:
            return

        # Halo + kosong bola-bali: memo gerbang/metadata kena
        # panjaluk kapindho lan sabanjure, asil tetep padha.
        klien = Klien(port)
        asil_halo = [klien.jupuk("/halo") for _ in range(3)]
        cek("halo bola-bali 200 halo-cepet",
            all(k == 200 and a == "halo-cepet" for k, _, a in asil_halo),
            asil_halo)
        asil_kosong = [klien.jupuk("/kosong") for _ in range(3)]
        cek("kosong flag kosong bola-bali render padha",
            all(k == 200 and a == "<h1>Kosong Sari 5000</h1>\n"
                for k, _, a in asil_kosong),
            asil_kosong)
        _, _, awak_jeneng = klien.jupuk("/kosong?jeneng=Budi")
        _, _, awak_bali = klien.jupuk("/kosong")
        cek("ora bocor data antar panjaluk kosong",
            "Kosong Budi" in awak_jeneng and "Budi" not in awak_bali,
            (awak_jeneng, awak_bali))

        kode, _, awak = Klien(port).jupuk("/lawas-kosong")
        cek("lawas JSON flag kosong render bener",
            kode == 200 and awak == "<h1>Lawas Kosong</h1>\n",
            (kode, awak))

        # Butuh csrf wae (flag c, tanpa flash): tandha ana lan
        # beda saben klien; render_bertipe nganggo parameter.
        tamu1 = Klien(port)
        kode, _, awak1 = tamu1.jupuk("/butuh-csrf")
        token1 = tandha_csrf(awak1)
        kode2, _, awak2 = Klien(port).jupuk("/butuh-csrf")
        token2 = tandha_csrf(awak2)
        cek("butuh-csrf tandha ana lan beda saben klien",
            kode == 200 and kode2 == 200 and len(token1) >= 16
            and token2 and token2 != token1,
            (token1, token2, awak1[:300]))
        kode, _, awak_render = Klien(port).jupuk("/render-csrf")
        cek("cithakan_render_bertipe csrf parameter persis",
            kode == 200 and tandha_csrf(awak_render) == "CSRF-031-UJI",
            (kode, awak_render[:300]))

        # Flash: kaca flag kosong ora ngonsumsi, kaca butuh
        # nampilake sapisan banjur ilang.
        klien_flash = Klien(port)
        kode, sirah, _ = klien_flash.jupuk("/flash-setel")
        cek("flash-setel ngalih menyang /butuh",
            kode in (302, 303)
            and sirah.get("location", "").endswith("/butuh"),
            (kode, sirah))
        _, _, awak_kosong = klien_flash.jupuk("/kosong")
        _, _, awak_flash = klien_flash.jupuk("/butuh")
        _, _, awak_flash2 = klien_flash.jupuk("/butuh")
        cek("flash ora dikonsumsi kaca flag kosong, katon sapisan ing butuh",
            "flash=" not in awak_kosong
            and "<p>flash=Pesen &lt;flash&gt; 031</p>" in awak_flash
            and "flash=" not in awak_flash2,
            (awak_kosong[:300], awak_flash[:400], awak_flash2[:400]))

        # Lawas butuh: sapa tamu + csrf ana.
        kode, _, awak_lawas = Klien(port).jupuk("/lawas-butuh")
        cek("lawas JSON butuh sapa tamu + tandha csrf",
            kode == 200 and "<p>sapa-tamu</p>" in awak_lawas
            and len(tandha_csrf(awak_lawas)) >= 16,
            (kode, awak_lawas[:400]))

        # Gerbang kebijakan: tamu ditolak saben panjaluk
        # (memo ora mbukak), sawise mlebu ditampa.
        tamu_rahasia = Klien(port)
        asil_tamu = [tamu_rahasia.jupuk("/rahasia") for _ in range(3)]
        cek("rahasia tamu ditolak saben panjaluk",
            all(k in (302, 303, 401) and "rahasia-ok" not in a
                for k, _, a in asil_tamu),
            asil_tamu)
        kode, _, awak_mlebu = tamu_rahasia.jupuk("/mlebu-uji")
        asil_mlebu = [tamu_rahasia.jupuk("/rahasia") for _ in range(2)]
        cek("rahasia sawise mlebu ditampa bola-bali",
            kode == 200 and "pengguna-031" in awak_mlebu
            and all(k == 200 and a == "rahasia-ok"
                    for k, _, a in asil_mlebu),
            (kode, awak_mlebu, asil_mlebu))
        _, _, awak_sapa = tamu_rahasia.jupuk("/butuh")
        cek("butuh sapa keisi sawise mlebu",
            "<p>sapa-pengguna-031</p>" in awak_sapa, awak_sapa[:400])

        # CSRF POST tamu: tanpa tandha 403, mawa tandha saka
        # formulir + titipan sing cocog ditampa.
        klien_kirim = Klien(port)
        kode, _, awak_form = klien_kirim.jupuk("/butuh-csrf")
        token_form = tandha_csrf(awak_form)
        kode_tanpa, _, awak_tanpa = klien_kirim.njaluk(
            "POST", "/kirim", {"jeneng": "Sari"})
        cek("POST kirim tanpa tandha CSRF ditolak 403",
            kode_tanpa == 403 and "kirim-ok" not in awak_tanpa,
            (kode_tanpa, awak_tanpa[:300]))
        kode_kanthi, _, awak_kanthi = klien_kirim.njaluk(
            "POST", "/kirim", {"jeneng": "Sari", "tandha_csrf": token_form})
        cek("POST kirim mawa tandha CSRF cocog ditampa",
            kode == 200 and kode_kanthi == 200
            and awak_kanthi == "kirim-ok",
            (kode_kanthi, awak_kanthi[:300]))

        # Owahan berkas cithakan sawise bangun ora katon ing
        # produksi terkompile (saklar dinamis mati).
        cithakan = proyek / "cithakan" / "kosong.cithakan"
        cithakan.write_text("<h1>OWAH {{ jeneng }} {{ gaji }}</h1>\n",
                            encoding="utf-8")
        kode, _, awak_owah = Klien(port).jupuk("/kosong")
        cek("produksi terkompile ora ndeleng owahan berkas cithakan",
            kode == 200 and awak_owah == "<h1>Kosong Sari 5000</h1>\n",
            (kode, awak_owah[:300]))


def uji_dinamis(td, proyek, binari):
    print("== server produksi LARAS_CITHAKAN_DINAMIS=1 ==")
    port = port_bebas()
    with Server([str(binari), "--produksi", "--port", str(port)],
                proyek, port, td / "dinamis.log",
                {"LARAS_CITHAKAN_DINAMIS": "1"}) as server:
        siyap = server.ngenteni()
        cek("server dinamis siyap", siyap, server.isi_log())
        if not siyap:
            return
        # Berkas kosong.cithakan wis diowahi dadi OWAH ing uji
        # produksi; proses anyar mawa saklar dinamis kudu
        # ndeleng owahan iku liwat jalur dinamis.
        kode, _, awak = Klien(port).jupuk("/kosong")
        cek("dinamis=1 ndeleng owahan berkas cithakan",
            kode == 200 and awak == "<h1>OWAH Sari 5000</h1>\n",
            (kode, awak[:300]))
        kode, _, awak_butuh = Klien(port).jupuk("/butuh")
        cek("dinamis=1 butuh csrf/sapa tetep bener",
            kode == 200 and "<p>sapa-tamu</p>" in awak_butuh
            and len(tandha_csrf(awak_butuh)) >= 16,
            (kode, awak_butuh[:400]))


def uji_pangembangan(td, proyek):
    print("== mode pangembangan jowo laras mlaku --dev ==")
    port = port_bebas()
    with Server([str(JOWO), "laras", "mlaku", str(proyek),
                 "--dev", "--port", str(port)],
                td, port, td / "pangembangan.log") as server:
        siyap = server.ngenteni(timeout=300)
        cek("server pangembangan siyap", siyap, server.isi_log())
        if not siyap:
            return
        klien = Klien(port)
        kode, _, awak = klien.jupuk("/kosong")
        cek("pangembangan kaca kosong awal saka berkas saiki",
            kode == 200 and "OWAH Sari" in awak, (kode, awak[:300]))
        cithakan = proyek / "cithakan" / "kosong.cithakan"
        cithakan.write_text("<h1>DEV {{ jeneng }} {{ gaji }}</h1>\n",
                            encoding="utf-8")
        katon = False
        awak_anyar = ""
        pungkasan = time.time() + 15
        while time.time() < pungkasan:
            kode, _, awak_anyar = klien.jupuk("/kosong")
            if kode == 200 and awak_anyar == "<h1>DEV Sari 5000</h1>\n":
                katon = True
                break
            time.sleep(0.5)
        cek("pangembangan owahan cithakan langsung katon muat maneh",
            katon, awak_anyar[:300])


def main():
    global JOWO
    print(f"repo: {OYOD}\nbootstrap: {BOOTSTRAP}")
    if not BOOTSTRAP.is_file():
        cek("kompiler bootstrap tersedia", False, f"ora ana: {BOOTSTRAP}")
        return ringkesan()

    with tempfile.TemporaryDirectory(prefix="laras-cepet-031-") as td_s:
        td = Path(td_s)
        ENV["JOWO_CACHE"] = str(td / "cache")
        JOWO = td / "jowo-uji"
        r = jalan([str(BOOTSTRAP), "--backend=asli",
                   str(OYOD / "kompiler" / "utama.jowo"),
                   "-o", str(JOWO)], cwd=OYOD, timeout=900)
        cek("kompile kompiler/utama.jowo (karo laras_cli)",
            r.returncode == 0 and JOWO.is_file(),
            (r.stdout + r.stderr).strip()[:600])
        if not JOWO.is_file():
            return ringkesan()

        uji_sakubeng(td)

        proyek = td / "cepet031"
        gawe_proyek(proyek)
        print("== bangun ==")
        r = jalan([str(JOWO), "laras", "bangun", str(proyek)], cwd=td,
                  timeout=600)
        binari = proyek / "asil" / "cepet031"
        cek("jowo laras bangun binari produksi",
            r.returncode == 0 and binari.is_file(),
            (r.stdout + r.stderr)[-600:])
        if not binari.is_file():
            return ringkesan()

        uji_produksi(td, proyek, binari)
        uji_dinamis(td, proyek, binari)
        uji_pangembangan(td, proyek)
    return ringkesan()


if __name__ == "__main__":
    sys.exit(main())
