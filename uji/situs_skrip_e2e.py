#!/usr/bin/env python3
"""E2E mode scripting situs Jowo v0.23.0 (`jowo layani`) ing loopback VM.

Sing dibuktekake nyata: routing berkas/index/subfolder/dinamis
[id]/prioritas persis>dinamis/404 khusus/405 cara_diidini, berkas
ajeg ETag+Range, traversal ../symlink metu/berkas ndhelik/
layani.konfig/source .jowo ora dilayani, pitakon bola-bali,
formulir urlencoded, JSON, titipan, sesi+data sesi+flash, CSRF
wajib (POST sesi tanpa token 403, karo token lolos, csrf_bebas
kanggo /api), unggahan multipart aman + nolak ekstensi/traversal/
kegedhen, alih lokal + njaba ditolak, sirah/status khusus, mili
streaming, echo nulis, cithakan escaping isi/atribut/alamat XSS,
mentah {{{}}}, rangka/bageyan/panggon, kalebu, komponen, kanggo,
yen, {% csrf %}, galat berkas:baris, {{}} ing script/style/
komentar/atribut tanpa kutip ditolak, puteran kalebu, cache hit,
invalidasi modul _pustaka, reload dev (owah kaca/cithakan, tambah/
busak rute, panjaluk lambat sing lagi mlaku ora tiba), produksi
ora reload, --priksa sukses+gagal, --tanpa-cache, worker 2 sesi
bersama, HTTP/2 h2c (curl --http2-prior-knowledge), CORS/CSP
nonce/HSTS (HTTPS berkas openssl lokal)/rate limit/metrik/
sehat/siyap, galat kaca terisolasi 500, timeout 504, weton
ngluwihi wates bita, lan conto-situs-skrip --priksa + smoke.

Bukti mung loopback VM: dudu HP/Winlator/PC/internet publik.
Saben kasus nduwe timeout; proses anak (supervisor+host+worker)
mesthi dibersihake, kalebu host sing urip sawise supervisor kena
SIGTERM (dipateni saka cmdline sing ngemot oyod situs uji).
HOME/cache pura-pura ing temp; port bebas saben instance.

Jalankan: python3 uji/situs_skrip_e2e.py [jalur-jowo]
(jalur uga saka $JOWO_BIN; gawan asil/jowo utawa PATH)
"""
import http.client
import json
import os
import re
import shutil
import signal
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent


def golek_jowo():
    if len(sys.argv) > 1:
        return Path(sys.argv[1]).resolve()
    if os.environ.get("JOWO_BIN"):
        return Path(os.environ["JOWO_BIN"]).resolve()
    calon = Path(os.environ.get("JOWO") or OYOD / "asil" / "jowo")
    if calon.is_file():
        return calon
    ing_path = shutil.which("jowo")
    return Path(ing_path) if ing_path else calon


JOWO = golek_jowo()
GAGAL, LEWATI, CACAH = [], [], 0
WADHAH = None          # temp root suite
ENV = None             # env anak: HOME/cache pura-pura
SERVER_AKTIF = []      # kanggo resik-resik pungkasan


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {str(katerangan)[:1500]}"), flush=True)
    if not kahanan:
        GAGAL.append(jeneng)


def lewati(jeneng, sebab):
    LEWATI.append(jeneng)
    print(f"LEWATI {jeneng}: {sebab}", flush=True)


def aman(jeneng, fungsi):
    """Siji klompok kasus: pengecualian dadi GAGAL, ora mandhegake suite."""
    try:
        fungsi()
    except Exception as e:  # noqa: BLE001 - dilaporake apa anane
        priksa(jeneng + " (ora ana pengecualian)", False, repr(e))


def port_kosong():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def pateni_sisa(oyod_situs):
    """Pateni proses apa wae sing cmdline-ne ngemot oyod situs uji
    (supervisor, host, worker). Host urip sawise supervisor kena
    SIGTERM, dadi killpg wae ora cukup."""
    tandha = str(oyod_situs).encode()
    for pid in os.listdir("/proc"):
        if not pid.isdigit() or int(pid) == os.getpid():
            continue
        try:
            cmd = Path(f"/proc/{pid}/cmdline").read_bytes()
        except OSError:
            continue
        if tandha in cmd and b"situs_skrip_e2e" not in cmd:
            try:
                os.kill(int(pid), signal.SIGKILL)
            except OSError:
                pass


class Server:
    def __init__(self, situs, argumen=(), siyap=True, tls=False, jeneng="server"):
        self.situs = Path(situs)
        self.port = port_kosong()
        self.tls = tls
        self.log_dalan = WADHAH / f"log-{jeneng}-{self.port}.txt"
        self.log = open(self.log_dalan, "wb")
        prentah = [str(JOWO), "layani", str(self.situs),
                   "--alamat", "127.0.0.1", "--port", str(self.port),
                   *argumen]
        self.proses = subprocess.Popen(
            prentah, env=ENV, stdout=self.log, stderr=subprocess.STDOUT,
            start_new_session=True)
        SERVER_AKTIF.append(self)
        self.ngenteni_siyap(siyap)

    def ngenteni_siyap(self, siyap):
        tenggat = time.monotonic() + 240
        while time.monotonic() < tenggat:
            if self.proses.poll() is not None:
                raise RuntimeError(
                    f"server metu kode {self.proses.returncode}: "
                    + self.log_dalan.read_text(errors="replace")[-2000:])
            try:
                if siyap:
                    kode, _, _ = self.panjaluk("GET", "/sehat", timeout=5)
                    if kode == 200:
                        return
                else:
                    with socket.create_connection(("127.0.0.1", self.port), 2):
                        return
            except OSError:
                time.sleep(0.4)
        raise RuntimeError("server ora siyap ing 240 detik: "
                           + self.log_dalan.read_text(errors="replace")[-2000:])

    def panjaluk(self, cara, dalan, isi=None, sirah=None, timeout=20):
        if isinstance(isi, str):
            isi = isi.encode()
        if self.tls:
            konteks = ssl._create_unverified_context()
            sambung = http.client.HTTPSConnection(
                "127.0.0.1", self.port, timeout=timeout, context=konteks)
        else:
            sambung = http.client.HTTPConnection(
                "127.0.0.1", self.port, timeout=timeout)
        sambung.request(cara, dalan, body=isi, headers=sirah or {})
        wangsulan = sambung.getresponse()
        awak = wangsulan.read()
        sirah_w = wangsulan.getheaders()
        sambung.close()
        return wangsulan.status, sirah_w, awak

    def mentah(self, dalan, timeout=10):
        """Panjaluk HTTP mentah (dalan traversal ora dinormalake klien)."""
        with socket.create_connection(("127.0.0.1", self.port), timeout) as s:
            s.sendall(f"GET {dalan} HTTP/1.1\r\nHost: 127.0.0.1\r\n"
                      "Connection: close\r\n\r\n".encode())
            potongan = []
            while True:
                data = s.recv(65536)
                if not data:
                    break
                potongan.append(data)
        kabeh = b"".join(potongan)
        sirah, _, awak = kabeh.partition(b"\r\n\r\n")
        kode = int(sirah.split(b" ")[1]) if b" " in sirah else 0
        return kode, awak

    def mandheg(self):
        try:
            os.killpg(self.proses.pid, signal.SIGTERM)
        except OSError:
            pass
        try:
            self.proses.wait(timeout=5)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(self.proses.pid, signal.SIGKILL)
            except OSError:
                pass
            self.proses.wait(timeout=5)
        pateni_sisa(self.situs)
        # Enteni port bener-bener bebas supaya instance sabanjure resik.
        tenggat = time.monotonic() + 10
        while time.monotonic() < tenggat:
            try:
                with socket.create_connection(("127.0.0.1", self.port), 1):
                    time.sleep(0.2)
            except OSError:
                break
        self.log.close()
        if self in SERVER_AKTIF:
            SERVER_AKTIF.remove(self)


def sirah_siji(sirah, jeneng):
    for k, v in sirah:
        if k.lower() == jeneng.lower():
            return v
    return None


def kuki_saka(sirah, jar=None):
    jar = dict(jar or {})
    for k, v in sirah:
        if k.lower() == "set-cookie":
            perangan = v.split(";")[0].strip()
            if "=" in perangan:
                jar[perangan.split("=", 1)[0]] = perangan
    return jar


def sirah_kuki(jar):
    return {"Cookie": "; ".join(jar.values())} if jar else {}


def token_csrf(awak):
    m = re.search(rb'name="(?:_csrf|tandha_csrf)" value="([^"]+)"', awak)
    return m.group(1).decode() if m else ""


def nulis_berkas(oyod, relatif, isi):
    """Tulis atomik (sauntara ndhelik + rename), kaya editor tenan:
    supervisor dev ora tau maca berkas separo katulis."""
    dalan = Path(oyod) / relatif
    dalan.parent.mkdir(parents=True, exist_ok=True)
    sauntara = dalan.parent / f".{dalan.name}.tmp-uji"
    if isinstance(isi, bytes):
        sauntara.write_bytes(isi)
    else:
        sauntara.write_text(isi)
    os.replace(sauntara, dalan)
    return dalan


KONFIG_DHASAR = {
    "mode": "dev", "alamat": "127.0.0.1", "port": "8765", "worker": "2",
    "sesi": "sqlite", "db": "_data/bersama.db",
    "csrf_wajib": "urip", "csrf_bebas": "/api",
    "cors_asal": "https://contoh.id", "cors_cara": "GET,POST,OPTIONS",
    "cors_sirah": "Content-Type,X-Uji",
    "csp": "default-src 'self'; script-src 'nonce-{nonce}'",
    "unggahan_wadhah": "_data/unggahan-sauntara",
    "unggahan_wates": "65536",
    "halaman_wates_detik": "4", "halaman_wates_bita": "131072",
    "wates_ip_menit": "6000", "jeneng_situs": "Situs Uji Skrip",
}


def teks_konfig(timpa=None):
    konfig = dict(KONFIG_DHASAR)
    konfig.update(timpa or {})
    return "".join(f"{k} = {v}\n" for k, v in konfig.items())


BERKAS_SITUS = {
    "index.jowo": r'''nganggo skrip
iki _s = skrip.sirah_pasang("X-Uji-Situs", "skrip")
iki kunjungan_teks = skrip.titipan("kunjungan")
iki kunjungan = 0
yen dawa(kunjungan_teks) > 0:
    kunjungan = tulisan_dadi_utuh(kunjungan_teks)
kunjungan = kunjungan + 1
iki _t = skrip.titipan_pasang("kunjungan", dadi_tulisan(kunjungan), 3600, salah)
iki tag = skrip.pitakon_akeh("tag")
iki gabung = ""
yen dawa(tag) > 0:
    kanggo i ing 0 nganti dawa(tag) - 1:
        yen i > 0:
            gabung = gabung + ","
        gabung = gabung + tag[i]
skrip.teks(200, "omah-uji jeneng=" + skrip.isi_pitakon("jeneng") + " tag=" + gabung + " kunjungan=" + dadi_tulisan(kunjungan) + " umur=" + dadi_tulisan(skrip.pitakon_utuh("umur", 7)) + " situs=" + skrip.konfig("jeneng_situs", "-"))
''',
    "barang/index.jowo": 'nganggo skrip\nskrip.teks(200, "dhaptar-barang-uji")\n',
    "barang/[id].jowo": 'nganggo skrip\nskrip.teks(200, "barang-dinamis id=" + skrip.isi_dalan("id"))\n',
    "barang/persis.jowo": 'nganggo skrip\nskrip.teks(200, "barang-persis-uji")\n',
    "api/info.jowo": r'''nganggo skrip
nganggo data
yen ora skrip.cara_diidini(["GET", "POST"]):
    skrip.rampung()
liyane:
    yen skrip.cara() == "POST":
        yen ora skrip.json_ana():
            skrip.galat_json(400, "Awak panjaluk kudu JSON.")
        liyane:
            iki wangsulan = data.json_objek_kosong()
            iki _a = data.json_atur(wangsulan, "sapa", data.json_saka_tulisan("Halo, " + skrip.json_teks("jeneng")))
            iki _b = data.json_atur(wangsulan, "umur", data.json_saka_utuh(skrip.json_utuh("umur", 0)))
            skrip.json_saka(200, wangsulan)
    liyane:
        skrip.json(200, "{\"kahanan\":\"apik\",\"cara\":\"GET\"}")
''',
    "formulir.jowo": r'''nganggo skrip
yen skrip.cara() == "POST":
    yen ora skrip.csrf_bener():
        skrip.galat(403, "Token CSRF ora cocog.")
    liyane:
        iki setuju = "salah"
        yen skrip.isian_bolean("setuju", salah):
            setuju = "bener"
        skrip.kaca(200, "<p>pesen=" + skrip.lolos(skrip.isian("pesen")) + " umur=" + dadi_tulisan(skrip.isian_utuh("umur", 0)) + " setuju=" + setuju + "</p>")
liyane:
    skrip.kaca(200, "<form method=\"post\" action=\"/formulir\">" + skrip.csrf_isian() + "<input name=\"pesen\"><input name=\"umur\"><input type=\"checkbox\" name=\"setuju\" value=\"bener\"><button>Kirim</button></form>")
''',
    "mlebu.jowo": r'''nganggo skrip
yen skrip.cara() == "POST":
    yen dawa(skrip.sapa_teks()) > 0 lan ora skrip.csrf_bener():
        skrip.galat(403, "Token CSRF ora cocog.")
    liyane:
        iki jeneng = skrip.isian("jeneng")
        yen jeneng == "budi" lan skrip.isian("sandi") == "sandi-uji":
            skrip.gawe_sesi(salinan(jeneng))
            skrip.sesi_simpen("kota", "Solo")
            skrip.pesen_sapisan_simpen("Sugeng rawuh")
            skrip.alih("/sapa")
        liyane:
            skrip.galat(401, "Jeneng utawa sandi kliru.")
liyane:
    skrip.kaca(200, "<form method=\"post\" action=\"/mlebu\">" + skrip.csrf_isian() + "<input name=\"jeneng\"><input name=\"sandi\" type=\"password\"><button>Mlebu</button></form>")
''',
    "sapa.jowo": r'''nganggo skrip
iki sapisan = "-"
cocogake skrip.pesen_sapisan_jupuk():
    Ana(v):
        sapisan = v
    OraAna:
        sapisan = "-"
iki kota = "-"
cocogake skrip.sesi_jupuk("kota"):
    Ana(v):
        kota = v
    OraAna:
        kota = "-"
skrip.teks(200, "sapa=" + skrip.sapa_teks() + " kota=" + kota + " sapisan=" + sapisan + " csrf=" + skrip.tandha_csrf())
''',
    "metu.jowo": r'''nganggo skrip
yen skrip.cara() == "POST":
    yen ora skrip.csrf_bener():
        skrip.galat(403, "Token CSRF ora cocog.")
    liyane:
        skrip.metu_sesi()
        skrip.alih("/")
liyane:
    skrip.kaca(200, "<form method=\"post\" action=\"/metu\">" + skrip.csrf_isian() + "<button>Metu</button></form>")
''',
    "unggah.jowo": r'''nganggo skrip
yen skrip.cara() == "POST":
    yen ora skrip.csrf_bener():
        skrip.galat(403, "Token CSRF ora cocog.")
    liyane:
        cocogake skrip.berkas_unggahan("berkas"):
            Ana(indeks):
                cocogake skrip.simpen_unggahan(indeks, "_data/unggahan", ["txt", "png"]):
                    Kasil(jeneng_asil):
                        skrip.teks(200, "kasimpen=" + jeneng_asil + " asli=" + skrip.jeneng_berkas_bageyan(indeks))
                    Kliru(pesen):
                        skrip.galat(400, "Unggahan ditolak: " + pesen)
            OraAna:
                skrip.galat(400, "Ora ana berkas sing diunggah.")
liyane:
    skrip.kaca(200, "<form method=\"post\" action=\"/unggah\" enctype=\"multipart/form-data\">" + skrip.csrf_isian() + "<input type=\"file\" name=\"berkas\"><button>Unggah</button></form>")
''',
    "alih.jowo": r'''nganggo skrip
iki tujuan = skrip.isi_pitakon("tujuan")
yen dawa(tujuan) == 0:
    tujuan = "/sapa"
skrip.alih(tujuan)
''',
    "sirah.jowo": r'''nganggo skrip
iki _s = skrip.sirah_pasang("X-Uji-Khusus", "siji")
skrip.teks(201, "sirah-uji nonce=" + skrip.nonce_csp() + " protokol=" + skrip.protokol() + " skema=" + skrip.skema())
''',
    "mili.jowo": r'''nganggo skrip
skrip.miwiti(200, "text/plain; charset=utf-8")
skrip.kirim("mili-wiwit\n")
kanggo i ing 1 nganti 4:
    turu(0.25)
    skrip.kirim("potongan " + dadi_tulisan(i) + "\n")
skrip.kirim("mili-rampung\n")
skrip.rampung()
''',
    "echo.jowo": 'nulis "echo-uji-123"\n',
    "galat.jowo": "nganggo skrip\nmetu(3)\n",
    "lambat.jowo": 'nganggo skrip\nturu(2.0)\nskrip.teks(200, "lambat-v1")\n',
    "suwe.jowo": 'nganggo skrip\nturu(10.0)\nskrip.teks(200, "suwe-rampung")\n',
    "gedhe.jowo": r'''nganggo skrip
iki isi = "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
kanggo i ing 1 nganti 12:
    isi = isi + isi
skrip.teks(200, isi)
''',
    "owah.jowo": 'nganggo skrip\nskrip.teks(200, "owah-v1")\n',
    "pustaka.jowo": 'nganggo skrip\nnganggo "_pustaka/data.jowo" dadi data_situs\n'
                   'skrip.teks(200, "nilai=" + data_situs.nilai())\n',
    "_pustaka/data.jowo": 'fungsi nilai() -> tulisan:\n    mbalekake "siji"\n',
    "cithakan.jowo": r'''nganggo skrip
nganggo data
iki isi = data.json_objek_kosong()
iki _a = data.json_atur(isi, "jeneng_situs", data.json_saka_tulisan("Situs Uji"))
iki jeneng = skrip.isi_pitakon("jeneng")
yen dawa(jeneng) == 0:
    jeneng = "<script>alert(1)</script>"
iki _b = data.json_atur(isi, "jeneng", data.json_saka_tulisan(jeneng))
iki _c = data.json_atur(isi, "atribut", data.json_saka_tulisan("\"><svg onload=alert(2)>"))
iki _d = data.json_atur(isi, "alamat", data.json_saka_tulisan("javascript:alert(3)"))
iki _e = data.json_atur(isi, "mentah", data.json_saka_tulisan("<b>mentah-uji</b>"))
iki _f = data.json_atur(isi, "wis_mlebu", data.json_saka_bolean(bener))
iki dhaptar = data.json_dhaptar_kosong()
iki barang1 = data.json_objek_kosong()
iki _g = data.json_atur(barang1, "jeneng", data.json_saka_tulisan("Kopi"))
iki barang2 = data.json_objek_kosong()
iki _h = data.json_atur(barang2, "jeneng", data.json_saka_tulisan("Teh"))
iki _i = data.json_tambah(dhaptar, barang1)
iki _j = data.json_tambah(dhaptar, barang2)
iki _k = data.json_atur(isi, "barang_kabeh", dhaptar)
iki t = skrip.isi_pitakon("t")
yen dawa(t) == 0:
    t = "utama"
cocogake skrip.cithakan(t + ".cithakan", isi):
    Kasil(html):
        skrip.kaca(200, html)
    Kliru(pesen):
        skrip.teks(500, "cithakan-galat: " + pesen)
''',
    "_galat/404.jowo": r'''nganggo skrip
skrip.kaca(404, "<h1>404-khusus-uji</h1><p>" + skrip.lolos(skrip.dalan()) + "</p>")
''',
    "_galat/500.jowo": r'''nganggo skrip
skrip.kaca(500, "<h1>500-khusus-uji</h1><p>tandha=" + skrip.lolos(skrip.tandha_panjaluk()) + "</p>")
''',
    "_cithakan/rangka.cithakan":
        '<!DOCTYPE html><html><head><title>{% panggon judhul %}Judhul Baku'
        '{% rampung %}</title></head><body><main>{% panggon isi %}{% rampung %}'
        '</main>{% kalebu "bageyan/sikil.cithakan" %}</body></html>\n',
    "_cithakan/utama.cithakan": '''{% rangka "rangka.cithakan" %}
{% bageyan judhul %}Judhul {{ jeneng_situs }}{% rampung %}
<h1>Halo {{ jeneng }}</h1>
<p title="{{ atribut }}">atribut</p>
<a href="{{ alamat }}">pranala</a>
<div>{{{ mentah }}}</div>
{% yen wis_mlebu %}<p>wis-mlebu</p>{% liyane %}<p>durung</p>{% rampung %}
<ul>{% kanggo barang ing barang_kabeh %}<li>{{ indeks }}:{{ barang.jeneng }}{% yen kapisan %}:kapisan{% rampung %}{% yen pungkasan %}:pungkasan{% rampung %}</li>{% komponen "bageyan/kertu.cithakan" barang %}{% rampung %}</ul>
<form method="post" action="/formulir">{% csrf %}</form>
''',
    "_cithakan/bageyan/kertu.cithakan": "<article>kertu-{{ barang.jeneng }}</article>\n",
    "_cithakan/bageyan/sikil.cithakan": "<footer>sikil-uji-v1</footer>\n",
    "_cithakan/ala_script.cithakan":
        '<p>ok</p>\n<script>var x = "{{ jeneng }}";</script>\n',
    "_cithakan/ala_style.cithakan":
        '<p>ok</p>\n<style>.a { content: "{{ jeneng }}"; }</style>\n',
    "_cithakan/ala_komentar.cithakan": "<p>ok</p>\n<!-- {{ jeneng }} -->\n",
    "_cithakan/ala_atribut.cithakan": "<p>ok</p>\n<p title={{ atribut }}>x</p>\n",
    "_cithakan/ala_puter1.cithakan": '{% kalebu "ala_puter2.cithakan" %}\n',
    "_cithakan/ala_puter2.cithakan": '{% kalebu "ala_puter1.cithakan" %}\n',
    "_cithakan/ala_variabel.cithakan": "<p>siji</p>\n<p>loro</p>\n<p>{{ ora_ana_iki }}</p>\n",
    "ajeg/data.txt": "0123456789abcdefghijklmnopqrstuvwxyz\n",
    "ajeg/gaya.css": "body { color: #111; }\n",
    "ajeg/sub/berkas.txt": "berkas-sub-uji\n",
    "ajeg/.ndhelik": "ndhelik-aja-diwaca\n",
    "rahasia.txt": "rahasia-aja-diwaca\n",
    ".ndhelik.jowo": 'nganggo skrip\nskrip.teks(200, "ndhelik-kaca")\n',
}


def gawe_situs(oyod):
    oyod = Path(oyod)
    oyod.mkdir(parents=True, exist_ok=True)
    for relatif, isi in BERKAS_SITUS.items():
        nulis_berkas(oyod, relatif, isi)
    nulis_berkas(oyod, "layani.konfig", teks_konfig())
    tautan = oyod / "ajeg" / "metu.txt"
    if not tautan.is_symlink():
        tautan.symlink_to("../rahasia.txt")
    return oyod


def lakokake_jowo(argumen, timeout=240):
    wiwit = time.monotonic()
    r = subprocess.run([str(JOWO), *argumen], env=ENV, capture_output=True,
                       text=True, timeout=timeout)
    return r, time.monotonic() - wiwit


def mlebu_sesi(server):
    """Login budi liwat formulir (token CSRF anonim yen ana);
    bali (kode, jar_kuki, token_csrf_sawise_mlebu, awak_sapa)."""
    _, sirah_form, awak_form = server.panjaluk("GET", "/mlebu")
    jar_form = kuki_saka(sirah_form)
    token_form = token_csrf(awak_form)
    isi = {"jeneng": "budi", "sandi": "sandi-uji"}
    if token_form:
        isi["tandha_csrf"] = token_form
    kode, sirah, awak = server.panjaluk(
        "POST", "/mlebu", urllib.parse.urlencode(isi),
        {"Content-Type": "application/x-www-form-urlencoded",
         **sirah_kuki(jar_form)})
    jar = kuki_saka(sirah, jar_form)
    kode2, _, awak2 = server.panjaluk("GET", "/sapa", sirah=sirah_kuki(jar))
    m = re.search(rb"csrf=(\S+)", awak2)
    return kode, jar, (m.group(1).decode() if m else ""), awak2


def multipart(bageyan):
    """bageyan: [(jeneng, jeneng_berkas|None, jinis, isi_bytes)]"""
    wates = "----wates-uji-skrip-1234"
    potongan = []
    for jeneng, berkas, jinis, isi in bageyan:
        sirah = f'--{wates}\r\nContent-Disposition: form-data; name="{jeneng}"'
        if berkas is not None:
            sirah += f'; filename="{berkas}"'
        sirah += "\r\n"
        if jinis:
            sirah += f"Content-Type: {jinis}\r\n"
        potongan.append(sirah.encode() + b"\r\n" + isi + b"\r\n")
    potongan.append(f"--{wates}--\r\n".encode())
    return b"".join(potongan), f"multipart/form-data; boundary={wates}"


def uji_routing_ajeg(s):
    kode, sirah, awak = s.panjaluk(
        "GET", "/?jeneng=Budi&tag=a&tag=b&tag=c&umur=33")
    priksa("routing index / + pitakon bola-bali + pitakon_utuh + konfig",
           kode == 200 and b"omah-uji jeneng=Budi tag=a,b,c" in awak
           and b"umur=33" in awak and b"situs=Situs Uji Skrip" in awak,
           (kode, awak))
    priksa("sirah khusus index + titipan kunjungan dipasang",
           sirah_siji(sirah, "X-Uji-Situs") == "skrip"
           and any("kunjungan=1" in v for k, v in sirah
                   if k.lower() == "set-cookie"), sirah)
    kode, _, awak = s.panjaluk("GET", "/", sirah={"Cookie": "kunjungan=5"})
    priksa("titipan diwaca lan ditambah (5 -> 6)",
           kode == 200 and b"kunjungan=6" in awak, (kode, awak))
    kode, _, awak = s.panjaluk("GET", "/barang")
    priksa("routing subfolder index /barang",
           kode == 200 and b"dhaptar-barang-uji" in awak, (kode, awak))
    kode, _, awak = s.panjaluk("GET", "/barang/7")
    priksa("routing dinamis [id] /barang/7",
           kode == 200 and b"barang-dinamis id=7" in awak, (kode, awak))
    kode, _, awak = s.panjaluk("GET", "/barang/persis")
    priksa("prioritas persis > dinamis /barang/persis",
           kode == 200 and b"barang-persis-uji" in awak, (kode, awak))
    kode, sirah, _ = s.panjaluk("GET", "/barang/")
    priksa("garis miring pungkasan 308 menyang /barang",
           kode == 308 and sirah_siji(sirah, "Location") == "/barang",
           (kode, sirah))
    kode, _, awak = s.panjaluk("GET", "/ora-ana-iki")
    priksa("404 khusus _galat/404.jowo",
           kode == 404 and b"404-khusus-uji" in awak
           and b"/ora-ana-iki" in awak, (kode, awak))
    kode, sirah, awak = s.panjaluk("DELETE", "/api/info")
    allow = sirah_siji(sirah, "Allow") or ""
    priksa("405 cara_diidini + sirah Allow",
           kode == 405 and "GET" in allow and "POST" in allow,
           (kode, allow, awak[:200]))
    kode, sirah, awak = s.panjaluk("GET", "/sirah")
    m = re.search(rb"nonce=(\S+)", awak)
    csp = sirah_siji(sirah, "Content-Security-Policy") or ""
    priksa("status 201 + sirah khusus + nonce CSP padha karo sirah",
           kode == 201 and sirah_siji(sirah, "X-Uji-Khusus") == "siji"
           and m and f"'nonce-{m.group(1).decode()}'" in csp
           and b"skema=http" in awak, (kode, csp, awak))
    kode, sirah2, awak2 = s.panjaluk("GET", "/sirah")
    m2 = re.search(rb"nonce=(\S+)", awak2)
    priksa("CSP nonce ganti saben panjaluk, HSTS ora ana ing http",
           m and m2 and m.group(1) != m2.group(1)
           and sirah_siji(sirah2, "Strict-Transport-Security") is None,
           (awak, awak2))
    kode, _, awak = s.panjaluk("GET", "/echo")
    priksa("echo nulis tanpa frame dadi 200 text/html",
           kode == 200 and b"echo-uji-123" in awak, (kode, awak))

    kode, sirah, awak = s.panjaluk("GET", "/ajeg/data.txt")
    etag = sirah_siji(sirah, "ETag")
    priksa("ajeg dilayani + ETag", kode == 200 and etag
           and awak.startswith(b"0123456789"), (kode, etag, awak))
    kode, _, awak = s.panjaluk("GET", "/ajeg/data.txt",
                                sirah={"If-None-Match": etag})
    priksa("ajeg If-None-Match -> 304", kode == 304 and awak == b"",
           (kode, awak))
    kode, sirah, awak = s.panjaluk("GET", "/ajeg/data.txt",
                                    sirah={"Range": "bytes=2-5"})
    priksa("ajeg Range -> 206 + Content-Range",
           kode == 206 and awak == b"2345"
           and (sirah_siji(sirah, "Content-Range") or "") == "bytes 2-5/37",
           (kode, awak, sirah))
    kode, _, _ = s.panjaluk("GET", "/ajeg/data.txt",
                             sirah={"Range": "bytes=999-1000"})
    priksa("ajeg Range ora bisa -> 416", kode == 416, kode)
    kode, _, awak = s.panjaluk("GET", "/ajeg/sub/berkas.txt")
    priksa("ajeg subfolder", kode == 200 and b"berkas-sub-uji" in awak,
           (kode, awak))
    for dalan in ("/ajeg/../rahasia.txt", "/ajeg/%2e%2e/rahasia.txt",
                  "/ajeg/..%2frahasia.txt", "/ajeg/sub/../../rahasia.txt"):
        kode, awak = s.mentah(dalan)
        priksa(f"traversal ajeg ditolak {dalan}",
               kode in (400, 403, 404) and b"rahasia-aja-diwaca" not in awak,
               (kode, awak[:200]))
    kode, _, awak = s.panjaluk("GET", "/ajeg/metu.txt")
    priksa("symlink ajeg metu ditolak",
           kode in (403, 404) and b"rahasia-aja-diwaca" not in awak,
           (kode, awak[:200]))
    kode, _, awak = s.panjaluk("GET", "/ajeg/.ndhelik")
    priksa("ora dilayani apa anane /ajeg/.ndhelik (403/404)",
           kode in (403, 404) and b"ndhelik-aja-diwaca" not in awak,
           (kode, awak[:200]))
    for dalan in ("/layani.konfig", "/index.jowo",
                  "/_pustaka/data.jowo", "/_cithakan/utama.cithakan",
                  "/_data/bersama.db", "/rahasia.txt", "/.ndhelik",
                  "/_galat/404.jowo"):
        kode, _, awak = s.panjaluk("GET", dalan)
        priksa(f"ora dilayani apa anane {dalan}",
               kode == 404 and b"rahasia-aja-diwaca" not in awak
               and b"ndhelik-aja-diwaca" not in awak
               and b"csrf_wajib" not in awak, (kode, awak[:200]))


def uji_api_sesi_csrf(s):
    kode, _, awak = s.panjaluk("GET", "/api/info")
    priksa("JSON GET /api/info", kode == 200
           and json.loads(awak).get("kahanan") == "apik", (kode, awak))
    kode, _, awak = s.panjaluk(
        "POST", "/api/info", json.dumps({"jeneng": "Budi", "umur": 20}),
        {"Content-Type": "application/json"})
    isi = json.loads(awak) if kode == 200 else {}
    priksa("JSON POST diwaca json_teks/json_utuh",
           kode == 200 and isi.get("sapa") == "Halo, Budi"
           and isi.get("umur") == 20, (kode, awak))
    kode, _, awak = s.panjaluk("POST", "/api/info", "dudu json",
                                {"Content-Type": "application/json"})
    priksa("JSON rusak -> 400 galat_json",
           kode == 400 and b"galat" in awak, (kode, awak))

    kode, _, awak = s.panjaluk("POST", "/mlebu",
                                "jeneng=budi&sandi=kliru",
                                {"Content-Type":
                                 "application/x-www-form-urlencoded"})
    priksa("mlebu sandi kliru -> 401", kode == 401, (kode, awak[:200]))
    kode, jar, token, awak_sapa = mlebu_sesi(s)
    priksa("mlebu bener -> 303 + titipan sesi HttpOnly",
           kode == 303 and any(k.startswith("sesi_") for k in jar),
           (kode, jar))
    priksa("sesi + data sesi + flash sapisan kapisan",
           b"sapa=budi" in awak_sapa and b"kota=Solo" in awak_sapa
           and b"sapisan=Sugeng rawuh" in awak_sapa and len(token) >= 16,
           awak_sapa)
    kode, _, awak = s.panjaluk("GET", "/sapa", sirah=sirah_kuki(jar))
    priksa("flash mung sapisan (kapindho kosong)",
           kode == 200 and b"sapa=budi" in awak and b"sapisan=-" in awak,
           (kode, awak))
    asil = [s.panjaluk("GET", "/sapa", sirah=sirah_kuki(jar))[2]
            for _ in range(12)]
    priksa("worker 2 sesi bersama (12 panjaluk kabeh sapa=budi)",
           all(b"sapa=budi" in a for a in asil), asil[:3])

    kode, _, awak = s.panjaluk(
        "POST", "/formulir", "pesen=halo&umur=33",
        {"Content-Type": "application/x-www-form-urlencoded",
         **sirah_kuki(jar)})
    priksa("CSRF wajib: POST sesi tanpa token -> 403",
           kode == 403, (kode, awak[:200]))
    kode, _, awak_form = s.panjaluk("GET", "/formulir",
                                     sirah=sirah_kuki(jar))
    token_form = token_csrf(awak_form)
    priksa("formulir GET ngemot isian tandha_csrf token sesi",
           kode == 200 and len(token_form) >= 32, (kode, awak_form[:300]))
    kode, _, awak = s.panjaluk(
        "POST", "/formulir",
        urllib.parse.urlencode({"tandha_csrf": token_form,
                                "pesen": "<b>halo</b>",
                                "umur": "33", "setuju": "bener"}),
        {"Content-Type": "application/x-www-form-urlencoded",
         **sirah_kuki(jar)})
    priksa("CSRF karo token lolos + formulir urlencoded + lolos",
           kode == 200 and b"pesen=&lt;b&gt;halo&lt;/b&gt;" in awak
           and b"umur=33" in awak and b"setuju=bener" in awak,
           (kode, awak))
    kode, _, awak = s.panjaluk(
        "POST", "/api/info", json.dumps({"jeneng": "Budi"}),
        {"Content-Type": "application/json", **sirah_kuki(jar)})
    priksa("csrf_bebas /api: POST sesi tanpa token tetep lolos",
           kode == 200, (kode, awak[:200]))
    kode, sirah, _ = s.panjaluk("GET", "/alih?tujuan=/sapa")
    priksa("alih lokal -> 303 Location /sapa",
           kode == 303 and sirah_siji(sirah, "Location") == "/sapa",
           (kode, sirah))
    for tujuan in ("https://jahat.example/", "//jahat.example/",
                   "javascript:alert(1)"):
        kode, sirah, awak = s.panjaluk(
            "GET", "/alih?tujuan=" + urllib.parse.quote(tujuan, safe=""))
        lokasi = sirah_siji(sirah, "Location") or ""
        priksa(f"alih njaba ditolak {tujuan}",
               kode == 500 and "jahat" not in lokasi
               and "javascript" not in lokasi, (kode, lokasi, awak[:200]))

    _, _, awak_metu = s.panjaluk("GET", "/metu", sirah=sirah_kuki(jar))
    kode, sirah, _ = s.panjaluk(
        "POST", "/metu",
        urllib.parse.urlencode({"tandha_csrf": token_csrf(awak_metu)}),
        {"Content-Type": "application/x-www-form-urlencoded",
         **sirah_kuki(jar)})
    jar2 = kuki_saka(sirah, jar)
    kode2, _, awak2 = s.panjaluk("GET", "/sapa", sirah=sirah_kuki(jar2))
    priksa("metu_sesi: sawise metu sapa kosong",
           kode == 303 and kode2 == 200 and b"sapa= kota" in awak2,
           (kode, kode2, awak2))
    return jar, token


def uji_unggahan(s, situs):
    _, jar, token, _ = mlebu_sesi(s)

    def unggah(berkas, isi, jinis="text/plain", karo_token=True):
        bageyan = []
        if karo_token:
            bageyan.append(("tandha_csrf", None, None, token.encode()))
        bageyan.append(("berkas", berkas, jinis, isi))
        awak, jinis_isi = multipart(bageyan)
        return s.panjaluk("POST", "/unggah", awak,
                          {"Content-Type": jinis_isi, **sirah_kuki(jar)})

    kode, _, awak = unggah("cathetan.txt", b"isi berkas uji\n",
                           karo_token=False)
    priksa("unggahan POST sesi tanpa CSRF -> 403", kode == 403,
           (kode, awak[:200]))
    kode, _, awak = unggah("cathetan.txt", b"isi berkas uji\n")
    m = re.search(rb"kasimpen=(\S+)", awak)
    jeneng_asil = m.group(1).decode() if m else ""
    dalan_asil = Path(situs) / jeneng_asil
    priksa("unggahan txt aman kasimpen jeneng server ing _data/unggahan",
           kode == 200 and jeneng_asil.startswith("_data/unggahan/")
           and Path(jeneng_asil).name != "cathetan.txt"
           and dalan_asil.is_file()
           and dalan_asil.read_bytes() == b"isi berkas uji\n",
           (kode, awak, jeneng_asil))
    kode, _, awak = unggah("../../jahat.txt", b"isi traversal\n")
    priksa("unggahan jeneng traversal ora metu wadhah",
           kode == 200 and not (Path(situs) / "jahat.txt").exists()
           and not (Path(situs).parent / "jahat.txt").exists(),
           (kode, awak))
    for berkas, isi in (("jahat.exe", b"MZ\x90\x00"),
                        ("berkas.txt.exe", b"MZ\x90\x00"),
                        ("berkas.exe.txt", b"isi teks\n"),
                        ("gambar.png", b"dudu png tenan\n")):
        kode, _, awak = unggah(berkas, isi, "application/octet-stream")
        priksa(f"unggahan ditolak {berkas}", kode == 400,
               (kode, awak[:300]))
    kode, _, awak = unggah("gedhe.txt", b"x" * 70000)
    priksa("unggahan ngluwihi unggahan_wates ditolak",
           kode in (400, 413), (kode, awak[:300]))
    kode, _, awak = s.panjaluk("GET", "/")
    priksa("server tetep urip sawise unggahan ditolak", kode == 200, kode)


def uji_cithakan(s):
    _, jar, token, _ = mlebu_sesi(s)
    kode, _, awak = s.panjaluk("GET", "/cithakan", sirah=sirah_kuki(jar))
    teks = awak.decode("utf-8", "replace")
    priksa("cithakan rangka/bageyan/panggon/kalebu",
           kode == 200 and "<title>Judhul Situs Uji</title>" in teks
           and "sikil-uji-v1" in teks, (kode, teks[:500]))
    priksa("cithakan escaping isi XSS <script> dadi teks",
           "&lt;script&gt;alert(1)&lt;/script&gt;" in teks
           and "<script>alert(1)</script>" not in teks, teks[:800])
    priksa("cithakan escaping atribut kutip/svg",
           'title="&quot;&gt;&lt;svg' in teks
           and '"><svg onload' not in teks, teks[:800])
    priksa("cithakan alamat javascript: ing href dinetralake",
           'href="javascript:' not in teks, teks[:800])
    priksa("cithakan mentah {{{}}} ora dilolosake",
           "<b>mentah-uji</b>" in teks, teks[:800])
    priksa("cithakan yen/liyane + kanggo indeks/kapisan/pungkasan",
           "wis-mlebu" in teks and "0:Kopi:kapisan" in teks
           and "1:Teh:pungkasan" in teks, teks[:1000])
    priksa("cithakan komponen kertu saben barang",
           "kertu-Kopi" in teks and "kertu-Teh" in teks, teks[:1000])
    priksa("cithakan {% csrf %} isian token sesi",
           len(token_csrf(awak)) >= 32, teks[-400:])
    for t, berkas in (("ala_script", "ala_script.cithakan:2"),
                      ("ala_style", "ala_style.cithakan:2"),
                      ("ala_komentar", "ala_komentar.cithakan:2"),
                      ("ala_atribut", "ala_atribut.cithakan:2"),
                      ("ala_variabel", "ala_variabel.cithakan:3")):
        kode, _, awak = s.panjaluk("GET", f"/cithakan?t={t}")
        priksa(f"cithakan {t} ditolak galat berkas:baris",
               kode == 500 and berkas.encode() in awak, (kode, awak[:400]))
    kode, _, awak = s.panjaluk("GET", "/cithakan?t=ala_puter1")
    priksa("cithakan puteran kalebu ditolak",
           kode == 500 and b"cithakan-galat" in awak, (kode, awak[:400]))
    kode, _, awak = s.panjaluk(
        "GET", "/cithakan?t=" + urllib.parse.quote("../../layani", safe=""))
    priksa("cithakan dalan metu _cithakan ditolak",
           kode == 500 and b"csrf_wajib" not in awak, (kode, awak[:400]))


def uji_mili_galat_wates(s):
    # Streaming: potongan kapisan teka sadurunge awak rampung.
    wiwit = time.monotonic()
    with socket.create_connection(("127.0.0.1", s.port), 10) as soket:
        soket.sendall(b"GET /mili HTTP/1.1\r\nHost: 127.0.0.1\r\n"
                      b"Connection: close\r\n\r\n")
        data = b""
        wektu_kapisan = None
        while True:
            potongan = soket.recv(65536)
            if not potongan:
                break
            data += potongan
            if wektu_kapisan is None and b"mili-wiwit" in data:
                wektu_kapisan = time.monotonic() - wiwit
    suwene = time.monotonic() - wiwit
    priksa("mili streaming potongan teka bertahap",
           wektu_kapisan is not None and wektu_kapisan < 0.8
           and suwene >= 0.9 and b"potongan 4" in data
           and b"mili-rampung" in data,
           (wektu_kapisan, suwene, data[:300]))

    kode, _, awak = s.panjaluk("GET", "/galat")
    priksa("galat kaca (metu 3) -> 500 khusus + tandha panjaluk",
           kode == 500 and b"500-khusus-uji" in awak
           and b"tandha=jowo-" in awak, (kode, awak))
    kode, _, awak = s.panjaluk("GET", "/")
    priksa("galat kaca terisolasi, kaca liya tetep mlaku",
           kode == 200 and b"omah-uji" in awak, (kode, awak))
    wiwit = time.monotonic()
    kode, _, awak = s.panjaluk("GET", "/suwe", timeout=20)
    suwene = time.monotonic() - wiwit
    priksa("kaca ngluwihi halaman_wates_detik -> 504",
           kode == 504 and suwene < 9, (kode, suwene, awak[:300]))
    kode, _, _ = s.panjaluk("GET", "/")
    priksa("server tetep urip sawise timeout kaca", kode == 200, kode)
    kode, _, awak = s.panjaluk("GET", "/gedhe")
    priksa("weton kaca ngluwihi halaman_wates_bita kapotong",
           kode == 200 and 0 < len(awak) <= 131072
           and len(awak) < 327680, (kode, len(awak)))
    kode, _, _ = s.panjaluk("GET", "/")
    priksa("server tetep urip sawise weton kegedhen", kode == 200, kode)


def uji_cors_kahanan_h2c(s):
    kode, sirah, _ = s.panjaluk(
        "OPTIONS", "/api/info",
        sirah={"Origin": "https://contoh.id",
               "Access-Control-Request-Method": "POST",
               "Access-Control-Request-Headers": "X-Uji"})
    priksa("CORS preflight asal diidini",
           kode in (200, 204)
           and sirah_siji(sirah, "Access-Control-Allow-Origin")
           == "https://contoh.id"
           and "POST" in (sirah_siji(sirah, "Access-Control-Allow-Methods")
                          or ""), (kode, sirah))
    kode, sirah, _ = s.panjaluk("GET", "/api/info",
                                 sirah={"Origin": "https://contoh.id"})
    priksa("CORS wangsulan tenanan asal diidini",
           kode == 200 and sirah_siji(sirah, "Access-Control-Allow-Origin")
           == "https://contoh.id", (kode, sirah))
    kode, sirah, _ = s.panjaluk("GET", "/api/info",
                                 sirah={"Origin": "https://jahat.example"})
    priksa("CORS asal jahat ora entuk ACAO",
           sirah_siji(sirah, "Access-Control-Allow-Origin") is None,
           (kode, sirah))
    kode, _, awak = s.panjaluk("GET", "/sehat")
    priksa("health /sehat JSON sehat+siyap",
           kode == 200 and json.loads(awak).get("sehat") is True,
           (kode, awak))
    kode, _, awak = s.panjaluk("GET", "/siyap")
    priksa("readiness /siyap", kode == 200
           and json.loads(awak).get("siyap") is True, (kode, awak))
    kode, sirah, awak = s.panjaluk("GET", "/metrik")
    priksa("metrik Prometheus /metrik loopback",
           kode == 200 and b"jowo_http_panjaluk_total" in awak
           and "text/plain" in (sirah_siji(sirah, "Content-Type") or ""),
           (kode, awak[:300]))

    curl = shutil.which("curl")
    if not curl:
        lewati("HTTP/2 h2c prior-knowledge", "curl ora ana ing PATH")
        return
    r = subprocess.run(
        [curl, "-sS", "--http2-prior-knowledge", "--max-time", "15",
         "-w", "\n%{http_version} %{http_code}",
         f"http://127.0.0.1:{s.port}/api/info"],
        capture_output=True, text=True, timeout=30)
    if r.returncode != 0 and ("http2" in r.stderr.lower()
                              or "not supported" in r.stderr.lower()):
        lewati("HTTP/2 h2c prior-knowledge",
               f"curl ora ndhukung h2c: {r.stderr.strip()[:200]}")
        return
    priksa("HTTP/2 h2c prior-knowledge GET /api/info",
           r.returncode == 0 and '"kahanan":"apik"' in r.stdout
           and r.stdout.rstrip().endswith("2 200"),
           (r.returncode, r.stdout[:300], r.stderr[:300]))


def ngenteni_isi(s, dalan, tandha, timeout=90):
    tenggat = time.monotonic() + timeout
    pungkasan = (0, b"")
    while time.monotonic() < tenggat:
        try:
            kode, _, awak = s.panjaluk("GET", dalan, timeout=10)
            pungkasan = (kode, awak)
            if kode == 200 and tandha in awak:
                return True, pungkasan
        except OSError:
            pass
        time.sleep(0.5)
    return False, pungkasan


def uji_reload_dev(s, situs):
    situs = Path(situs)
    kode, _, awak = s.panjaluk("GET", "/owah")
    priksa("reload dev: kaca wiwitan owah-v1",
           kode == 200 and b"owah-v1" in awak, (kode, awak))
    nulis_berkas(situs, "owah.jowo",
                 'nganggo skrip\nskrip.teks(200, "owah-v2")\n')
    ok, pungkasan = ngenteni_isi(s, "/owah", b"owah-v2")
    priksa("reload dev: owah kaca dimuat tanpa restart", ok, pungkasan)

    kode, _, awak = s.panjaluk("GET", "/pustaka")
    priksa("invalidasi modul: nilai wiwitan siji",
           kode == 200 and b"nilai=siji" in awak, (kode, awak))
    nulis_berkas(situs, "_pustaka/data.jowo",
                 'fungsi nilai() -> tulisan:\n    mbalekake "loro"\n')
    ok, pungkasan = ngenteni_isi(s, "/pustaka", b"nilai=loro")
    priksa("invalidasi modul _pustaka owah dimuat dev", ok, pungkasan)

    sikil = situs / "_cithakan" / "bageyan" / "sikil.cithakan"
    nulis_berkas(situs, "_cithakan/bageyan/sikil.cithakan",
                 "<footer>sikil-uji-v2</footer>\n")
    ok, pungkasan = ngenteni_isi(s, "/cithakan", b"sikil-uji-v2")
    priksa("reload dev: owah cithakan kalebu dimuat", ok, pungkasan)

    # Panjaluk lambat lagi mlaku nalika kaca-ne diowahi: sing lagi
    # mlaku kudu rampung nganggo versi lawas, sabanjure versi anyar.
    asil = {}

    def njaluk_lambat():
        try:
            asil["wangsulan"] = s.panjaluk("GET", "/lambat", timeout=30)
        except Exception as e:  # noqa: BLE001
            asil["galat"] = repr(e)

    ulir = threading.Thread(target=njaluk_lambat)
    ulir.start()
    time.sleep(0.6)
    nulis_berkas(situs, "lambat.jowo",
                 'nganggo skrip\nturu(0.1)\nskrip.teks(200, "lambat-v2")\n')
    ulir.join(timeout=30)
    wangsulan = asil.get("wangsulan", (0, [], b""))
    priksa("reload dev ora njatuhake panjaluk lambat sing lagi mlaku",
           wangsulan[0] == 200 and b"lambat-v1" in wangsulan[2],
           (asil, wangsulan))
    ok, pungkasan = ngenteni_isi(s, "/lambat", b"lambat-v2")
    priksa("reload dev: kaca lambat anyar kanggo panjaluk sabanjure",
           ok, pungkasan)

    nulis_berkas(situs, "anyar.jowo",
                 'nganggo skrip\nskrip.teks(200, "anyar-uji")\n')
    ok, pungkasan = ngenteni_isi(s, "/anyar", b"anyar-uji")
    priksa("reload dev: tambah rute anyar", ok, pungkasan)
    (situs / "anyar.jowo").unlink()
    tenggat = time.monotonic() + 90
    kode = 200
    while time.monotonic() < tenggat:
        kode, _, _ = s.panjaluk("GET", "/anyar", timeout=10)
        if kode == 404:
            break
        time.sleep(0.5)
    priksa("reload dev: busak rute dadi 404", kode == 404, kode)

    # Baliake owahan supaya instance produksi/TLS/rate resik.
    nulis_berkas(situs, "owah.jowo",
                 'nganggo skrip\nskrip.teks(200, "owah-v1")\n')
    nulis_berkas(situs, "_pustaka/data.jowo",
                 'fungsi nilai() -> tulisan:\n    mbalekake "siji"\n')
    nulis_berkas(situs, "lambat.jowo",
                 'nganggo skrip\nturu(2.0)\nskrip.teks(200, "lambat-v1")\n')
    nulis_berkas(situs, "_cithakan/bageyan/sikil.cithakan",
                 "<footer>sikil-uji-v1</footer>\n")
    ngenteni_isi(s, "/owah", b"owah-v1")


def uji_produksi(situs):
    s = Server(situs, ["--produksi"], jeneng="produksi")
    try:
        kode, _, awak = s.panjaluk("GET", "/owah")
        priksa("produksi: kaca mlaku owah-v1",
               kode == 200 and b"owah-v1" in awak, (kode, awak))
        nulis_berkas(situs, "owah.jowo",
                     'nganggo skrip\nskrip.teks(200, "owah-produksi-anyar")\n')
        time.sleep(3)
        kode, _, awak = s.panjaluk("GET", "/owah")
        priksa("produksi ora reload owahan berkas",
               kode == 200 and b"owah-v1" in awak
               and b"owah-produksi-anyar" not in awak, (kode, awak))
        kode, _, awak = s.panjaluk("GET", "/galat")
        priksa("produksi: 500 khusus tanpa rincian galat njero",
               kode == 500 and b"500-khusus-uji" in awak
               and b"metu" not in awak, (kode, awak))
        kode, _, awak = s.panjaluk("GET", "/ora-ana")
        priksa("produksi: 404 khusus tetep",
               kode == 404 and b"404-khusus-uji" in awak, (kode, awak))
    finally:
        nulis_berkas(situs, "owah.jowo",
                     'nganggo skrip\nskrip.teks(200, "owah-v1")\n')
        s.mandheg()


def uji_tls(situs_gedhe):
    # Situs cilik dhewe: startup ora mbayar parse 21 kaca situs gedhe.
    situs = WADHAH / "situs-tls"
    situs.mkdir(parents=True, exist_ok=True)
    for relatif in ("index.jowo", "sirah.jowo", "mlebu.jowo", "sapa.jowo",
                    "_galat/404.jowo", "_galat/500.jowo"):
        nulis_berkas(situs, relatif, BERKAS_SITUS[relatif])
    nulis_berkas(situs, "layani.konfig", teks_konfig({"worker": "1"}))
    openssl = shutil.which("openssl")
    if not openssl:
        lewati("TLS berkas + HSTS https", "openssl ora ana ing PATH")
        return
    wadhah_tls = Path(situs) / "_data" / "tls"
    wadhah_tls.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(
        [openssl, "req", "-x509", "-newkey", "rsa:2048", "-nodes",
         "-keyout", str(wadhah_tls / "kunci.pem"),
         "-out", str(wadhah_tls / "sertifikat.pem"),
         "-days", "2", "-subj", "/CN=127.0.0.1"],
        capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        lewati("TLS berkas + HSTS https",
               f"openssl gagal gawe sertifikat: {r.stderr[:300]}")
        return
    konfig = WADHAH / "konfig-tls.txt"
    konfig.write_text(teks_konfig({
        "tls": "berkas", "sertifikat": "_data/tls/sertifikat.pem",
        "tls_kunci": "_data/tls/kunci.pem", "worker": "1"}))
    s = Server(situs, ["--konfig", str(konfig)], tls=True, jeneng="tls")
    try:
        kode, sirah, awak = s.panjaluk("GET", "/sirah")
        hsts = sirah_siji(sirah, "Strict-Transport-Security") or ""
        priksa("TLS berkas: HTTPS mlaku + skema https + HSTS",
               kode == 201 and b"skema=https" in awak
               and "max-age=" in hsts, (kode, hsts, awak))
        kode, jar, token, awak_sapa = mlebu_sesi(s)
        priksa("TLS berkas: sesi HTTPS mlaku",
               kode == 303 and b"sapa=budi" in awak_sapa,
               (kode, awak_sapa))
    finally:
        s.mandheg()


def uji_rate_limit(situs_gedhe):
    situs = WADHAH / "situs-rate"
    situs.mkdir(parents=True, exist_ok=True)
    nulis_berkas(situs, "index.jowo", BERKAS_SITUS["index.jowo"])
    nulis_berkas(situs, "layani.konfig",
                 teks_konfig({"worker": "1", "sesi": "mati"}))
    konfig = WADHAH / "konfig-rate.txt"
    konfig.write_text(teks_konfig({"worker": "1", "sesi": "mati",
                                   "wates_ip_menit": "6"}))
    s = Server(situs, ["--konfig", str(konfig)], siyap=False, jeneng="rate")
    try:
        kode_kabeh = []
        for _ in range(14):
            kode, _, _ = s.panjaluk("GET", "/", timeout=15)
            kode_kabeh.append(kode)
            if kode == 429:
                break
        priksa("rate limit wates_ip_menit=6 -> 429 sawise jatah",
               429 in kode_kabeh and kode_kabeh.count(200) >= 2,
               kode_kabeh)
    finally:
        s.mandheg()


def uji_contoh():
    sumber = OYOD / "contoh-situs-skrip"
    if not sumber.is_dir():
        lewati("contoh-situs-skrip --priksa + smoke",
               "folder contoh-situs-skrip ora ana")
        return
    salinan = WADHAH / "contoh-situs-skrip"
    shutil.copytree(sumber, salinan)
    r, _ = lakokake_jowo(["layani", str(salinan), "--priksa"])
    priksa("contoh-situs-skrip --priksa metu 0",
           r.returncode == 0, (r.returncode, r.stdout[-800:], r.stderr[-800:]))
    if r.returncode != 0:
        lewati("contoh-situs-skrip smoke HTTP",
               "--priksa conto gagal, smoke ora dilakokake")
        return
    s = Server(salinan, [], jeneng="contoh")
    try:
        kode, _, awak = s.panjaluk("GET", "/")
        priksa("contoh smoke GET / omah",
               kode == 200 and b"Situs Conto Jowo" in awak,
               (kode, awak[:300]))
        kode, _, awak = s.panjaluk("GET", "/barang/2")
        priksa("contoh smoke GET /barang/2",
               kode == 200 and b"Teh Melati" in awak, (kode, awak[:300]))
        kode, _, awak = s.panjaluk("GET", "/api/info")
        priksa("contoh smoke GET /api/info JSON",
               kode == 200 and b"barang_kabeh" in awak, (kode, awak[:300]))
        kode, sirah, awak = s.panjaluk("GET", "/mlebu")
        jar = kuki_saka(sirah)
        token = token_csrf(awak)
        isi = urllib.parse.urlencode(
            {"tandha_csrf": token, "jeneng": "budi", "sandi": "sandi-contoh"})
        kode, sirah, awak = s.panjaluk(
            "POST", "/mlebu", isi,
            {"Content-Type": "application/x-www-form-urlencoded",
             **sirah_kuki(jar)})
        jar = kuki_saka(sirah, jar)
        kode2, _, awak2 = s.panjaluk("GET", "/", sirah=sirah_kuki(jar))
        priksa("contoh smoke mlebu demo + sesi ing omah",
               kode in (302, 303) and kode2 == 200 and b"budi" in awak2,
               (kode, awak[:300], kode2, awak2[:300]))
    finally:
        s.mandheg()


def uji_priksa_cache_tanpa_cache():
    situs_b = WADHAH / "situs-b"
    situs_b.mkdir(parents=True)
    nulis_berkas(situs_b, "index.jowo",
                 'nganggo skrip\nskrip.teks(200, "situs-b-v1")\n')
    nulis_berkas(situs_b, "layani.konfig",
                 teks_konfig({"worker": "1", "sesi": "mati"}))
    r1, suwene1 = lakokake_jowo(["layani", str(situs_b), "--priksa"])
    priksa("--priksa situs sehat metu 0",
           r1.returncode == 0 and "siyap dilayani" in r1.stdout,
           (r1.returncode, r1.stdout[-500:], r1.stderr[-500:]))
    r2, suwene2 = lakokake_jowo(["layani", str(situs_b), "--priksa"])
    cache_binari = list((WADHAH / "cache").rglob("binari"))
    priksa("cache kompile kapindho luwih cepet + binari cache ana",
           r2.returncode == 0 and suwene2 < suwene1 and cache_binari,
           (suwene1, suwene2, len(cache_binari)))

    situs_c = WADHAH / "situs-c"
    situs_c.mkdir(parents=True)
    nulis_berkas(situs_c, "index.jowo",
                 'nganggo skrip\nskrip.teks(200, "ora ditutup"\n')
    nulis_berkas(situs_c, "layani.konfig", teks_konfig({"worker": "1"}))
    r, _ = lakokake_jowo(["layani", str(situs_c), "--priksa"])
    priksa("--priksa kaca rusak metu 1 + galat kasebut",
           r.returncode == 1 and "gagal kompile" in r.stdout,
           (r.returncode, r.stdout[-500:], r.stderr[-500:]))

    s = Server(situs_b, ["--tanpa-cache"], jeneng="tanpa-cache")
    try:
        kode, _, awak = s.panjaluk("GET", "/")
        priksa("--tanpa-cache tetep nglayani",
               kode == 200 and b"situs-b-v1" in awak, (kode, awak))
        nulis_berkas(situs_b, "index.jowo",
                     'nganggo skrip\nskrip.teks(200, "situs-b-v2")\n')
        ok, pungkasan = ngenteni_isi(s, "/", b"situs-b-v2")
        priksa("--tanpa-cache dev reload owahan kaca", ok, pungkasan)
    finally:
        s.mandheg()


def main():
    global WADHAH, ENV
    if not JOWO.is_file():
        print(f"GAGAL binari jowo ora ketemu: {JOWO} "
              "(wenehi argumen jalur-jowo utawa $JOWO_BIN)")
        return 1
    with tempfile.TemporaryDirectory(prefix="uji-situs-skrip-") as t:
        WADHAH = Path(t)
        (WADHAH / "omah").mkdir()
        (WADHAH / "cache").mkdir()
        ENV = dict(os.environ)
        for kunci in ("JOWO_ALAMAT", "JOWO_PORT", "JOWO_DOMAIN",
                      "JOWO_TANPA_CACHE", "WOJO_TANPA_CACHE", "WOJO_CACHE",
                      "XDG_CACHE_HOME"):
            ENV.pop(kunci, None)
        ENV["HOME"] = str(WADHAH / "omah")
        ENV["JOWO_CACHE"] = str(WADHAH / "cache")
        ENV["JOWO_PUSTAKA"] = str(OYOD / "pustaka")
        situs = gawe_situs(WADHAH / "situs")
        try:
            r, suwene = lakokake_jowo(["layani", str(situs), "--priksa"])
            priksa("--priksa situs uji metu 0 (kompile kabeh kaca)",
                   r.returncode == 0,
                   (r.returncode, r.stdout[-800:], r.stderr[-800:]))
            def klompok_dev():
                s = Server(situs, [], jeneng="dev")
                try:
                    aman("routing/ajeg", lambda: uji_routing_ajeg(s))
                    aman("api/sesi/csrf", lambda: uji_api_sesi_csrf(s))
                    aman("unggahan", lambda: uji_unggahan(s, situs))
                    aman("cithakan", lambda: uji_cithakan(s))
                    aman("mili/galat/wates", lambda: uji_mili_galat_wates(s))
                    aman("cors/kahanan/h2c", lambda: uji_cors_kahanan_h2c(s))
                    aman("reload dev", lambda: uji_reload_dev(s, situs))
                finally:
                    s.mandheg()
            aman("instance dev", klompok_dev)
            aman("produksi", lambda: uji_produksi(situs))
            aman("tls", lambda: uji_tls(situs))
            aman("rate limit", lambda: uji_rate_limit(situs))
            aman("contoh", uji_contoh)
            aman("priksa/cache/tanpa-cache", uji_priksa_cache_tanpa_cache)
        finally:
            for server in list(SERVER_AKTIF):
                try:
                    server.mandheg()
                except Exception:  # noqa: BLE001
                    pateni_sisa(server.situs)
    print(f"\nsitus_skrip_e2e: {CACAH - len(GAGAL)} lulus, "
          f"{len(GAGAL)} gagal, {len(LEWATI)} lewati (saka {CACAH} kasus)")
    if GAGAL:
        print("gagal: " + "; ".join(GAGAL))
    if LEWATI:
        print("lewati: " + "; ".join(LEWATI))
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
