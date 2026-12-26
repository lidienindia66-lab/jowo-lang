#!/usr/bin/env python3
"""E2E data cithakan bertipe penuh Laras Jowo v0.30.0.

Sing dibuktekake:
- Penangan nganggo wangun DataKaryawan (tulisan/utuh/pecahan/
  bolean/mbokmenawa Ana+OraAna/dhaptar loop+indeks/kapisan/
  pungkasan/wangun bersarang/cabang yen-liyane/komponen/kalebu/
  rangka-bageyan-panggon sing aman/escape XSS isi+atribut+alamat/
  mentah {{{ }}}/csrf {% csrf %}/sapa/flash pesen_sapisan) liwat
  laras.cithakan_bertipe(klien, p, 200, "karyawan.cithakan", data_kaca)
  lan laras.cithakan_render_bertipe(jeneng, data, csrf).
- jowo laras priksa/bangun ngasilake cithakan_kompile.jowo isi
  render langsung mawa akses perangan langsung (.jeneng, .gaji)
  lan tanpa cithakan_kompile_jupuk kanggo cithakan bertipe iku.
- Server produksi: kaca bertipe bener byte-per-byte pangarep;
  LARAS_CITHAKAN_DINAMIS=1 asile padha ternormalisasi tandha
  CSRF; mode pangembangan (jowo laras mlaku --dev): owahan
  cithakan nalika server mlaku langsung katon muat maneh.
- Galat bangun ing proyek galat kapisah: perangan cithakan ora
  ana ing wangun lan salah jinising (kanggo ndhuwur tulisan)
  ndadekake priksa/bangun gagal mawa pesen nyebut perangan,
  wangun, lan Ndandani.
- Model bertipe: migrasi+seed, laras.model_kabeh_bertipe
  ("karyawan", tuladha_karyawan) dadi dhaptar<Karyawan>
  ditampilake loop cithakan (jeneng/gaji/aktif),
  laras.model_golek_bertipe ketemu lan OraAna kanggo id ora ana.
- Ora bocor antar panjaluk: rong panjaluk urut data beda
  (?jeneng=) ora campur, tandha CSRF beda saben sesi/klien lan
  ganti sawise mlebu.
- Fallback JSON lawas: laras.cithakan JSON tetep bener ing
  proyek sing padha.

Lakokake: python3 uji/cithakan_bertipe_030_e2e.py [jalur-jowo]
Kompiler bootstrap: argumen, $JOWO_BIN, $JOWO, utawa
asil/jowo. Kaya uji/laras_cli_e2e.py, suite ngompile
kompiler/utama.jowo repo iki nganggo bootstrap dadi jowo uji ing
wadhah sementara (cache kompile uga sementara), supaya prentah
laras + generator cithakan sing diuji iku kode repo iki, dudu
binari bootstrap sing durung mesthi kenal prentah laras.
Pustaka repo iki diarahake liwat JOWO_PUSTAKA/JOWO_DALAN yen
durung disetel saka njaba, supaya modul laras v0.30.0 saka repo
sing diuji.
"""
import http.client
import os
import re
import shutil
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
# Diisi ing main(): jowo uji asil kompile kompiler/utama.jowo.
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

    def njaluk(self, cara, dalan):
        sirah = {}
        if self.kuki:
            sirah["Cookie"] = "; ".join(
                f"{k}={v}" for k, v in self.kuki.items())
        sambungan = http.client.HTTPConnection("127.0.0.1", self.port,
                                               timeout=15)
        sambungan.request(cara, dalan, headers=sirah)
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


def normalisasi_csrf(awak):
    return re.sub(r'(name="tandha_csrf" value=")[^"]*(")',
                  r"\1TOKEN\2", awak)


# ------------------------------------------------------------------
# Proyek Laras sementara
# ------------------------------------------------------------------

KONFIG = """jeneng = bertipe030
mode = pangembangan
alamat = 127.0.0.1
port = 8767
worker = 2
db = laras.db
db_jinis = sqlite
"""

INTI = r'''
nganggo laras
nganggo data
nganggo "model/model.jowo" dadi model_uji
nganggo "migrasi/migrasi.jowo" dadi migrasi_uji
nganggo "rute/web.jowo" dadi rute_web
nganggo "rute/api.jowo" dadi rute_api
nganggo "cithakan_kompile.jowo" dadi cithakan_kompile

fungsi _seed_karyawan(jeneng: tulisan, gaji: utuh, aktif: bolean) -> bolean:
    iki data_baris = data.json_objek_kosong()
    iki _a = data.json_atur(&owah data_baris, "jeneng", data.json_saka_tulisan(jeneng))
    iki _b = data.json_atur(&owah data_baris, "gaji", data.json_saka_utuh(gaji))
    iki _c = data.json_atur(&owah data_baris, "aktif", data.json_saka_bolean(aktif))
    cocogake laras.model_gawe("karyawan", data_baris):
        Kasil(baris):
            mbalekake bener
        Kliru(galat):
            mbalekake salah

fungsi pangolah_seed(jeneng: tulisan) -> bolean:
    yen jeneng != "dhasar":
        mbalekake salah
    iki siji = _seed_karyawan("Sari <Wulandari>", 5000, bener)
    iki loro = _seed_karyawan("Budi Hartono", 7500, salah)
    mbalekake siji lan loro

iki konfig = laras.konfig_saka_berkas("laras.konfig")
konfig.pangolah_seed = pangolah_seed
laras.wiwit(konfig)
cithakan_kompile.ndhaftarake()
model_uji.ndhaftarake()
migrasi_uji.ndhaftarake()
rute_web.ndhaftarake()
rute_api.ndhaftarake()
iki kode_prentah = laras.prentah(konfig)
yen kode_prentah >= 0:
    metu(kode_prentah)
laras.mlaku(konfig)
'''

MODEL = r'''
nganggo laras

fungsi ndhaftarake():
    iki a = laras.model_dhaftar("karyawan", "karyawan", ["jeneng:teks:wajib", "gaji:utuh", "aktif:bolean"])
'''

MIGRASI = r'''
nganggo laras

fungsi ndhaftarake():
    iki a = laras.migrasi_dhaftar(1, "gawe_karyawan", laras.migrasi_saka_model("karyawan"), "DROP TABLE karyawan")
    iki b = laras.seed_dhaftar("dhasar")
'''

PENANGAN = r'''
nganggo laras
nganggo web
nganggo data

wangun Alamat:
    kutha: tulisan
    kode_pos: utuh

wangun Barang:
    jeneng: tulisan
    rega: utuh

wangun DataKaryawan:
    jeneng: tulisan
    gaji: utuh
    skor: pecahan
    aktif: bolean
    cathetan: mbokmenawa<tulisan>
    pranala: tulisan
    situs: tulisan
    mentah: tulisan
    jeneng_situs: tulisan
    alamat: Alamat
    barang_kabeh: dhaptar<Barang>

wangun Karyawan:
    id: utuh
    jeneng: tulisan
    gaji: utuh
    aktif: bolean
    digawe: utuh
    diowahi: utuh
    dibusak: utuh

wangun DataDhaptar:
    karyawan_kabeh: dhaptar<Karyawan>

wangun DataSiji:
    karyawan: mbokmenawa<Karyawan>

fungsi _data_karyawan(p: &panjaluk) -> DataKaryawan:
    iki jeneng = laras.pitakon(p, "jeneng")
    yen dawa(jeneng) == 0:
        jeneng = "<script>alert(\"siji\")</script> & Sari"
    iki cathetan: mbokmenawa<tulisan> = Ana("cathetan <penting>")
    yen laras.pitakon(p, "cathetan") == "ora":
        cathetan = OraAna
    iki aktif = bener
    yen laras.pitakon(p, "aktif") == "0":
        aktif = salah
    mbalekake DataKaryawan { jeneng: jeneng, gaji: 5000, skor: 87.5, aktif: aktif, cathetan: cathetan, pranala: "javascript:alert(3)", situs: "https://contoh.id/?a=1&b=2", mentah: "<b>mentah-uji</b>", jeneng_situs: "Situs Bertipe", alamat: Alamat { kutha: "Semarang <kutha>", kode_pos: 50123 }, barang_kabeh: [Barang { jeneng: "Kopi", rega: 15000 }, Barang { jeneng: "Teh & <ijo>", rega: 8000 }] }

fungsi bertipe(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    iki data_kaca: DataKaryawan = _data_karyawan(p)
    laras.cithakan_bertipe(klien, p, 200, "karyawan.cithakan", data_kaca)

fungsi render_langsung(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    iki data_kaca: DataKaryawan = _data_karyawan(p)
    cocogake laras.cithakan_render_bertipe("karyawan.cithakan", data_kaca, "CSRF-UJI-123"):
        Kasil(html):
            laras.wangsul_kaca(klien, 200, html)
        Kliru(galat):
            laras.galat(klien, p, 500, "Render bertipe gagal: " + galat)

fungsi rangka(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    iki data_kaca: DataKaryawan = _data_karyawan(p)
    laras.cithakan_bertipe(klien, p, 200, "rangka_kaca.cithakan", data_kaca)

fungsi lawas(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    iki data_kaca = data.json_objek_kosong()
    iki _a = data.json_atur(&owah data_kaca, "judhul", data.json_saka_tulisan("Lawas <b>&</b>"))
    iki dhaptar_barang = data.json_dhaptar_kosong()
    iki barang1 = data.json_objek_kosong()
    iki _b = data.json_atur(&owah barang1, "jeneng", data.json_saka_tulisan("Kopi"))
    iki _c = data.json_atur(&owah barang1, "rega", data.json_saka_utuh(15000))
    iki _d = data.json_tambah(&owah dhaptar_barang, barang1)
    iki barang2 = data.json_objek_kosong()
    iki _e = data.json_atur(&owah barang2, "jeneng", data.json_saka_tulisan("Teh"))
    iki _f = data.json_atur(&owah barang2, "rega", data.json_saka_utuh(8000))
    iki _g = data.json_tambah(&owah dhaptar_barang, barang2)
    iki _h = data.json_atur(&owah data_kaca, "barang_kabeh", dhaptar_barang)
    laras.cithakan(klien, p, 200, "lawas.cithakan", data_kaca)

fungsi model_dhaptar(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    iki tuladha_karyawan = Karyawan { id: 0, jeneng: "", gaji: 0, aktif: salah, digawe: 0, diowahi: 0, dibusak: 0 }
    iki asil_kabeh: asil<dhaptar<Karyawan>, tulisan> = laras.model_kabeh_bertipe("karyawan", tuladha_karyawan)
    cocogake asil_kabeh:
        Kasil(karyawan_kabeh):
            iki karyawan_bertipe: dhaptar<Karyawan> = karyawan_kabeh
            iki data_kaca: DataDhaptar = DataDhaptar { karyawan_kabeh: karyawan_bertipe }
            laras.cithakan_bertipe(klien, p, 200, "dhaptar.cithakan", data_kaca)
        Kliru(galat):
            laras.galat(klien, p, 500, "Data karyawan ora bisa diwaca: " + galat)

fungsi model_siji(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    iki id = tulisan_dadi_utuh(laras.pitakon(p, "id"))
    iki tuladha_karyawan = Karyawan { id: 0, jeneng: "", gaji: 0, aktif: salah, digawe: 0, diowahi: 0, dibusak: 0 }
    iki asil_siji: asil<mbokmenawa<Karyawan>, tulisan> = laras.model_golek_bertipe("karyawan", id, tuladha_karyawan)
    cocogake asil_siji:
        Kasil(karyawan):
            iki karyawan_bertipe: mbokmenawa<Karyawan> = karyawan
            iki data_kaca: DataSiji = DataSiji { karyawan: karyawan_bertipe }
            laras.cithakan_bertipe(klien, p, 200, "siji.cithakan", data_kaca)
        Kliru(galat):
            laras.galat(klien, p, 500, "Karyawan ora bisa digoleki: " + galat)

fungsi flash_setel(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    laras.pesen_sapisan_simpen(klien, p, "Pesen <flash> uji")
    laras.alih(klien, "/bertipe")

fungsi mlebu_uji(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    iki _dhaftar = laras.auth_dhaftar("pengguna-uji", "pengguna@contoh.id", "sandi-uji-12345", "biasa")
    iki _mlebu = laras.auth_mlebu(klien, p, "pengguna-uji", "sandi-uji-12345", "")
'''

RUTE_WEB = r'''
nganggo laras
nganggo web
nganggo "../pangolah/bertipe.jowo" dadi pangolah_bertipe

fungsi bertipe(klien: sambungan, p: panjaluk):
    pangolah_bertipe.bertipe(klien, p)

fungsi render_langsung(klien: sambungan, p: panjaluk):
    pangolah_bertipe.render_langsung(klien, p)

fungsi rangka(klien: sambungan, p: panjaluk):
    pangolah_bertipe.rangka(klien, p)

fungsi lawas(klien: sambungan, p: panjaluk):
    pangolah_bertipe.lawas(klien, p)

fungsi model_dhaptar(klien: sambungan, p: panjaluk):
    pangolah_bertipe.model_dhaptar(klien, p)

fungsi model_siji(klien: sambungan, p: panjaluk):
    pangolah_bertipe.model_siji(klien, p)

fungsi flash_setel(klien: sambungan, p: panjaluk):
    pangolah_bertipe.flash_setel(klien, p)

fungsi mlebu_uji(klien: sambungan, p: panjaluk):
    pangolah_bertipe.mlebu_uji(klien, p)

fungsi ndhaftarake():
    iki a = laras.rute_jupuk!("/bertipe", bertipe)
    iki b = laras.rute_jupuk!("/render-langsung", render_langsung)
    iki c = laras.rute_jupuk!("/rangka", rangka)
    iki d = laras.rute_jupuk!("/lawas", lawas)
    iki e = laras.rute_jupuk!("/model", model_dhaptar)
    iki f = laras.rute_jupuk!("/model-siji", model_siji)
    iki g = laras.rute_jupuk!("/flash-setel", flash_setel)
    iki h = laras.rute_jupuk!("/mlebu-uji", mlebu_uji)
'''

RUTE_API = r'''
nganggo laras
nganggo web

fungsi ndhaftarake():
    iki _liwat = 0
'''

# Mentah {{{ }}} diselehake pungkasan: interpolasi sawise
# mentah ditolak generator amarga konteks HTML sawise HTML
# mentah ora mesthi aman kanggo escape sabanjure.
CITHAKAN_KARYAWAN = """<!DOCTYPE html>
<html><head><title>Karyawan {{ jeneng_situs }}</title></head><body>
<h1>Halo {{ jeneng }}</h1>
<p title="{{ jeneng }}">atribut</p>
<a href="{{ pranala }}">pranala-ala</a>
<a href="{{ situs }}">situs</a>
<p>gaji={{ gaji }} bonus={{ gaji + 500 }} skor={{ skor }}</p>
{% yen gaji > 1000 %}<p>gaji-gedhe</p>{% liyane %}<p>gaji-cilik</p>{% rampung %}
{% yen aktif %}<p>aktif=iya</p>{% liyane %}<p>aktif=ora</p>{% rampung %}
{% yen cathetan %}<p>cathetan={{ cathetan }}</p>{% liyane %}<p>cathetan=ora-ana</p>{% rampung %}
<p>alamat={{ alamat.kutha }} {{ alamat.kode_pos }}</p>
<ul>{% kanggo barang ing barang_kabeh %}<li>{{ indeks }}:{{ barang.jeneng }}={{ barang.rega }}{% yen kapisan %}:kapisan{% rampung %}{% yen pungkasan %}:pungkasan{% rampung %}</li>{% komponen "bageyan/kertu_barang.cithakan" barang %}{% rampung %}</ul>
{% yen sapa %}<p>sapa={{ sapa }}</p>{% liyane %}<p>sapa=tamu</p>{% rampung %}
{% yen pesen_sapisan %}<p>flash={{ pesen_sapisan }}</p>{% rampung %}
<form method="post" action="/bertipe">{% csrf %}</form>
{% kalebu "bageyan/sikil.cithakan" %}
<div>{{{ mentah }}}</div>
</body></html>
"""

# Pangarep byte-per-byte kaca /bertipe tamu tanpa flash,
# tandha CSRF wis dinormalisasi dadi TOKEN.
PANGAREP_BERTIPE = """<!DOCTYPE html>
<html><head><title>Karyawan Situs Bertipe</title></head><body>
<h1>Halo &lt;script&gt;alert("siji")&lt;/script&gt; &amp; Sari</h1>
<p title="&lt;script&gt;alert(&quot;siji&quot;)&lt;/script&gt; &amp; Sari">atribut</p>
<a href="#">pranala-ala</a>
<a href="https://contoh.id/?a=1&amp;b=2">situs</a>
<p>gaji=5000 bonus=5500 skor=87.5</p>
<p>gaji-gedhe</p>
<p>aktif=iya</p>
<p>cathetan=cathetan &lt;penting&gt;</p>
<p>alamat=Semarang &lt;kutha&gt; 50123</p>
<ul><li>0:Kopi=15000:kapisan</li><article>kertu-Kopi:15000</article><li>1:Teh &amp; &lt;ijo&gt;=8000:pungkasan</li><article>kertu-Teh &amp; &lt;ijo&gt;:8000</article></ul>
<p>sapa=tamu</p>

<form method="post" action="/bertipe"><input type="hidden" name="tandha_csrf" value="TOKEN"></form>
<footer>sikil-Situs Bertipe</footer>
<div><b>mentah-uji</b></div>
</body></html>
"""

CITHAKAN_RANGKA = """<!DOCTYPE html>
<html><head><title>{% panggon judhul %}Judhul Baku{% rampung %}</title></head><body>
<p>{% panggon katrangan %}Katrangan baku{% rampung %}</p>
{% panggon isi %}{% rampung %}
{% kalebu "bageyan/sikil.cithakan" %}
</body></html>
"""

CITHAKAN_RANGKA_KACA = """{% rangka "rangka.cithakan" %}
{% bageyan judhul %}Judhul {{ jeneng_situs }}{% rampung %}
<h1>Rangka {{ jeneng }}</h1>
<p>sapa-{% yen sapa %}{{ sapa }}{% liyane %}tamu{% rampung %}</p>
"""

CITHAKAN_DHAPTAR = """<!DOCTYPE html>
<html><body><ul>{% kanggo karyawan ing karyawan_kabeh %}<li>{{ indeks }}:{{ karyawan.id }}:{{ karyawan.jeneng }}:{{ karyawan.gaji }}:{% yen karyawan.aktif %}aktif{% liyane %}ora-aktif{% rampung %}{% yen kapisan %}:kapisan{% rampung %}{% yen pungkasan %}:pungkasan{% rampung %}</li>{% rampung %}</ul><form method="post" action="/model">{% csrf %}</form></body></html>
"""

CITHAKAN_SIJI = """<!DOCTYPE html>
<html><body>{% yen karyawan %}<p>ketemu:{{ karyawan.id }}:{{ karyawan.jeneng }}:{{ karyawan.gaji }}</p>{% liyane %}<p>ora-ana</p>{% rampung %}</body></html>
"""

CITHAKAN_LAWAS = """<!DOCTYPE html>
<html><body><h1>{{ judhul }}</h1><ul>{% kanggo barang ing barang_kabeh %}<li>{{ indeks }}:{{ barang.jeneng }}={{ barang.rega }}</li>{% rampung %}</ul><form method="post" action="/lawas">{% csrf %}</form></body></html>
"""

PANGAREP_LAWAS = """<!DOCTYPE html>
<html><body><h1>Lawas &lt;b&gt;&amp;&lt;/b&gt;</h1><ul><li>0:Kopi=15000</li><li>1:Teh=8000</li></ul><form method="post" action="/lawas"><input type="hidden" name="tandha_csrf" value="TOKEN"></form></body></html>
"""

BERKAS_PROYEK = {
    "laras.konfig": KONFIG,
    "inti.jowo": INTI,
    "model/model.jowo": MODEL,
    "migrasi/migrasi.jowo": MIGRASI,
    "pangolah/bertipe.jowo": PENANGAN,
    "rute/web.jowo": RUTE_WEB,
    "rute/api.jowo": RUTE_API,
    "ajeg/gaya.css": "body { margin: 0; }\n",
    # Stub kosong kaya asil jowo laras gawe; priksa/bangun/mlaku
    # nulis maneh isi render langsung.
    "cithakan_kompile.jowo": (
        "# cithakan_kompile.jowo — berkas hasil generate, jangan diedit.\n"
        "nganggo web\nnganggo data\nnganggo laras\n\n"
        "fungsi ndhaftarake():\n    iki _liwat = 0\n"),
    "cithakan/karyawan.cithakan": CITHAKAN_KARYAWAN,
    "cithakan/rangka.cithakan": CITHAKAN_RANGKA,
    "cithakan/rangka_kaca.cithakan": CITHAKAN_RANGKA_KACA,
    "cithakan/dhaptar.cithakan": CITHAKAN_DHAPTAR,
    "cithakan/siji.cithakan": CITHAKAN_SIJI,
    "cithakan/lawas.cithakan": CITHAKAN_LAWAS,
    # Komponen/kalebu tanpa newline pungkasan supaya gabungan
    # byte-per-byte gampang dipangarepake.
    "cithakan/bageyan/kertu_barang.cithakan":
        "<article>kertu-{{ barang.jeneng }}:{{ barang.rega }}</article>",
    "cithakan/bageyan/sikil.cithakan":
        "<footer>sikil-{{ jeneng_situs }}</footer>",
}


def gawe_proyek(oyod):
    for relatif, isi in BERKAS_PROYEK.items():
        dalan = oyod / relatif
        dalan.parent.mkdir(parents=True, exist_ok=True)
        dalan.write_text(isi, encoding="utf-8")


def uji_galat(td, proyek):
    print("== galat bangun proyek kapisah ==")
    galat = td / "proyek-galat"
    shutil.copytree(
        proyek, galat,
        ignore=shutil.ignore_patterns(
            "asil", "*.db", "*.db-*", "*kahanan*", "__pycache__"))
    cithakan = galat / "cithakan" / "karyawan.cithakan"

    cithakan.write_text("<p>{{ ora_ana_field }}</p>\n", encoding="utf-8")
    r = jalan([str(JOWO), "laras", "priksa", str(galat)], cwd=td)
    metu = r.stdout + r.stderr
    cek("priksa perangan ora ana ing wangun gagal",
        r.returncode != 0, metu[-600:])
    cek("galat perangan ora ana nyebut perangan+wangun+Ndandani",
        "ora_ana_field" in metu and "DataKaryawan" in metu
        and "Ndandani" in metu, metu[-600:])
    r = jalan([str(JOWO), "laras", "bangun", str(galat)], cwd=td)
    metu = r.stdout + r.stderr
    cek("bangun perangan ora ana ing wangun gagal",
        r.returncode != 0 and "ora_ana_field" in metu
        and "Ndandani" in metu, metu[-600:])

    cithakan.write_text(
        "<p>{% kanggo aksara_siji ing jeneng %}{{ aksara_siji }}"
        "{% rampung %}</p>\n", encoding="utf-8")
    r = jalan([str(JOWO), "laras", "priksa", str(galat)], cwd=td)
    metu = r.stdout + r.stderr
    cek("priksa kanggo ndhuwur tulisan (salah jinising) gagal",
        r.returncode != 0, metu[-600:])
    cek("galat salah jinising nyebut wangun+Ndandani+sebab",
        "DataKaryawan" in metu and "Ndandani" in metu
        and ("jeneng" in metu or "tulisan" in metu
             or "dhaptar" in metu or "kanggo" in metu), metu[-600:])


def uji_produksi(td, proyek, binari):
    print("== server produksi bertipe ==")
    port = port_bebas()
    with Server([str(binari), "--produksi", "--port", str(port)],
                proyek, port, td / "produksi.log") as server:
        siyap = server.ngenteni()
        cek("server produksi siyap", siyap, server.isi_log())
        if not siyap:
            return None

        tamu1 = Klien(port)
        kode, _, awak1 = tamu1.jupuk("/bertipe")
        token1 = tandha_csrf(awak1)
        cek("produksi /bertipe 200 + tandha CSRF ana",
            kode == 200 and len(token1) >= 16, (kode, awak1[:400]))
        cek("produksi /bertipe byte-per-byte pangarep",
            normalisasi_csrf(awak1) == PANGAREP_BERTIPE,
            repr(normalisasi_csrf(awak1))[:800])
        cek("escape isi XSS ora ana <script> urip",
            "<script>alert" not in awak1
            and "&lt;script&gt;alert" in awak1, awak1[:400])
        cek("escape atribut kutip dadi &quot;",
            'title="&lt;script&gt;alert(&quot;siji&quot;)' in awak1,
            awak1[:400])
        cek("escape alamat javascript: dadi # lan & dadi &amp;",
            'href="#"' in awak1 and "javascript:" not in awak1
            and 'href="https://contoh.id/?a=1&amp;b=2"' in awak1,
            awak1[:400])

        tamu2 = Klien(port)
        kode2, _, awak2 = tamu2.jupuk("/bertipe")
        token2 = tandha_csrf(awak2)
        cek("tandha CSRF beda saben klien/sesi",
            kode2 == 200 and token2 and token2 != token1,
            (token1, token2))
        cek("awak padha ternormalisasi CSRF antar klien",
            normalisasi_csrf(awak2) == normalisasi_csrf(awak1))

        # Ora bocor antar panjaluk urut data beda.
        klien = Klien(port)
        _, _, awak_a = klien.jupuk("/bertipe?jeneng=" +
                                   urllib.parse.quote("JenengAAA"))
        _, _, awak_b = klien.jupuk("/bertipe?jeneng=" +
                                   urllib.parse.quote("JenengBBB"))
        _, _, awak_bali = klien.jupuk("/bertipe")
        cek("ora bocor antar panjaluk ?jeneng= urut",
            "Halo JenengAAA" in awak_a and "JenengBBB" not in awak_a
            and "Halo JenengBBB" in awak_b and "JenengAAA" not in awak_b
            and "JenengAAA" not in awak_bali
            and "JenengBBB" not in awak_bali,
            (awak_a[:200], awak_b[:200], awak_bali[:200]))

        _, _, awak_varian = Klien(port).jupuk(
            "/bertipe?jeneng=Budi&aktif=0&cathetan=ora")
        cek("cabang liyane aktif=salah + cathetan OraAna",
            "<h1>Halo Budi</h1>" in awak_varian
            and "<p>aktif=ora</p>" in awak_varian
            and "<p>cathetan=ora-ana</p>" in awak_varian
            and "cathetan &lt;penting&gt;" not in awak_varian,
            awak_varian[:500])

        kode, _, awak_render = Klien(port).jupuk("/render-langsung")
        cek("cithakan_render_bertipe nganggo csrf parameter",
            kode == 200 and tandha_csrf(awak_render) == "CSRF-UJI-123",
            (kode, awak_render[:400]))
        cek("cithakan_render_bertipe padha kaca bertipe ternormalisasi",
            normalisasi_csrf(awak_render) == PANGAREP_BERTIPE,
            repr(normalisasi_csrf(awak_render))[:800])

        kode, _, awak_rangka = Klien(port).jupuk("/rangka")
        cek("rangka/bageyan/panggon/kalebu bertipe",
            kode == 200
            and "<title>Judhul Situs Bertipe</title>" in awak_rangka
            and "<p>Katrangan baku</p>" in awak_rangka
            and "<h1>Rangka &lt;script&gt;" in awak_rangka
            and "<p>sapa-tamu</p>" in awak_rangka
            and "<footer>sikil-Situs Bertipe</footer>" in awak_rangka,
            (kode, awak_rangka[:600]))

        kode, _, awak_lawas = Klien(port).jupuk("/lawas")
        cek("fallback JSON lawas laras.cithakan tetep bener",
            kode == 200
            and normalisasi_csrf(awak_lawas) == PANGAREP_LAWAS,
            (kode, repr(normalisasi_csrf(awak_lawas))[:600]))

        # Flash pesen_sapisan: disimpen, katon sapisan, ilang.
        klien_flash = Klien(port)
        kode, sirah, _ = klien_flash.jupuk("/flash-setel")
        cek("flash-setel ngalih menyang /bertipe",
            kode in (302, 303)
            and sirah.get("location", "").endswith("/bertipe"),
            (kode, sirah))
        _, _, awak_flash = klien_flash.jupuk("/bertipe")
        _, _, awak_flash2 = klien_flash.jupuk("/bertipe")
        cek("flash pesen_sapisan katon sapisan wae + dilolosake",
            "<p>flash=Pesen &lt;flash&gt; uji</p>" in awak_flash
            and "flash=" not in awak_flash2,
            (awak_flash[:500], awak_flash2[:500]))

        # Sapa: tamu banjur mlebu, sapa keisi + CSRF ganti.
        klien_mlebu = Klien(port)
        _, _, awak_tamu = klien_mlebu.jupuk("/bertipe")
        token_tamu = tandha_csrf(awak_tamu)
        kode, _, awak_mlebu = klien_mlebu.jupuk("/mlebu-uji")
        _, _, awak_sapa = klien_mlebu.jupuk("/bertipe")
        cek("sapa keisi sawise mlebu",
            kode == 200 and "<p>sapa=tamu</p>" in awak_tamu
            and "<p>sapa=pengguna-uji</p>" in awak_sapa,
            (kode, awak_mlebu[:300], awak_sapa[:500]))
        cek("tandha CSRF ganti sawise mlebu",
            token_tamu and tandha_csrf(awak_sapa)
            and tandha_csrf(awak_sapa) != token_tamu,
            (token_tamu, tandha_csrf(awak_sapa)))

        # Model bertipe.
        kode, _, awak_model = Klien(port).jupuk("/model")
        cek("model_kabeh_bertipe dhaptar<Karyawan> loop jeneng/gaji",
            kode == 200
            and ":Sari &lt;Wulandari&gt;:5000:aktif:kapisan" in awak_model
            and ":Budi Hartono:7500:ora-aktif:pungkasan" in awak_model
            and len(tandha_csrf(awak_model)) >= 16,
            (kode, awak_model[:600]))
        cocog_id = re.search(r"<li>0:(\d+):Sari", awak_model)
        cek("model dhaptar ngemot id karyawan kapisan",
            cocog_id is not None, awak_model[:400])
        if cocog_id:
            kode, _, awak_siji = Klien(port).jupuk(
                f"/model-siji?id={cocog_id.group(1)}")
            cek("model_golek_bertipe ketemu",
                kode == 200
                and f"ketemu:{cocog_id.group(1)}:"
                    "Sari &lt;Wulandari&gt;:5000" in awak_siji,
                (kode, awak_siji[:400]))
        kode, _, awak_ora = Klien(port).jupuk("/model-siji?id=999999")
        cek("model_golek_bertipe OraAna kanggo id ora ana",
            kode == 200 and "<p>ora-ana</p>" in awak_ora
            and "ketemu:" not in awak_ora, (kode, awak_ora[:400]))
        return normalisasi_csrf(awak1)


def uji_dinamis(td, proyek, binari, pangarep_produksi):
    print("== server produksi LARAS_CITHAKAN_DINAMIS=1 ==")
    port = port_bebas()
    with Server([str(binari), "--produksi", "--port", str(port)],
                proyek, port, td / "dinamis.log",
                {"LARAS_CITHAKAN_DINAMIS": "1"}) as server:
        siyap = server.ngenteni()
        cek("server dinamis siyap", siyap, server.isi_log())
        if not siyap:
            return
        kode, _, awak = Klien(port).jupuk("/bertipe")
        cek("dinamis padha produksi ternormalisasi CSRF",
            kode == 200
            and normalisasi_csrf(awak) == pangarep_produksi
            and normalisasi_csrf(awak) == PANGAREP_BERTIPE,
            (kode, repr(normalisasi_csrf(awak))[:800]))
        kode, _, awak_model = Klien(port).jupuk("/model")
        cek("dinamis model bertipe tetep bener",
            kode == 200 and "Sari &lt;Wulandari&gt;:5000" in awak_model
            and "Budi Hartono:7500" in awak_model,
            (kode, awak_model[:400]))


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
        kode, _, awak = klien.jupuk("/bertipe")
        cek("pangembangan kaca bertipe awal",
            kode == 200 and "<h1>Halo " in awak, (kode, awak[:400]))
        cithakan = proyek / "cithakan" / "karyawan.cithakan"
        isi = cithakan.read_text(encoding="utf-8")
        cithakan.write_text(isi.replace("<h1>Halo", "<h1>Sugeng"),
                            encoding="utf-8")
        katon = False
        awak_anyar = ""
        pungkasan = time.time() + 15
        while time.time() < pungkasan:
            kode, _, awak_anyar = klien.jupuk("/bertipe")
            if kode == 200 and "<h1>Sugeng " in awak_anyar:
                katon = True
                break
            time.sleep(0.5)
        cek("pangembangan owahan cithakan langsung katon muat maneh",
            katon and "<h1>Halo " not in awak_anyar,
            awak_anyar[:400])


def main():
    global JOWO
    print(f"repo: {OYOD}\nbootstrap: {BOOTSTRAP}")
    if not BOOTSTRAP.is_file():
        cek("kompiler bootstrap tersedia", False, f"ora ana: {BOOTSTRAP}")
        return ringkesan()

    with tempfile.TemporaryDirectory(prefix="cithakan-bertipe-030-") as td_s:
        td = Path(td_s)
        ENV["JOWO_CACHE"] = str(td / "cache")
        # Kompile kompiler repo iki nganggo bootstrap, kaya
        # uji/laras_cli_e2e.py: prentah laras + generator
        # cithakan sing diuji kudu kode repo iki.
        JOWO = td / "jowo-uji"
        r = jalan([str(BOOTSTRAP), "--backend=asli",
                   str(OYOD / "kompiler" / "utama.jowo"),
                   "-o", str(JOWO)], cwd=OYOD, timeout=900)
        cek("kompile kompiler/utama.jowo (karo laras_cli)",
            r.returncode == 0 and JOWO.is_file(),
            (r.stdout + r.stderr).strip()[:600])
        if not JOWO.is_file():
            return ringkesan()
        proyek = td / "bertipe030"
        gawe_proyek(proyek)

        print("== priksa + cithakan_kompile.jowo ==")
        r = jalan([str(JOWO), "laras", "priksa", str(proyek)], cwd=td)
        cek("jowo laras priksa proyek bertipe lulus",
            r.returncode == 0, (r.stdout + r.stderr)[-600:])
        kompil = proyek / "cithakan_kompile.jowo"
        isi_kompil = (kompil.read_text(encoding="utf-8")
                      if kompil.is_file() else "")
        cek("priksa ngasilake cithakan_kompile.jowo",
            bool(isi_kompil) and "ndhaftarake" in isi_kompil
            and "karyawan.cithakan" in isi_kompil,
            isi_kompil[:400])
        cek("render langsung akses perangan .jeneng/.gaji",
            ".jeneng" in isi_kompil and ".gaji" in isi_kompil,
            isi_kompil[:600])
        cek("render langsung nyebut wangun DataKaryawan/Karyawan",
            "DataKaryawan" in isi_kompil
            and re.search(r"\bKaryawan\b", isi_kompil) is not None,
            isi_kompil[:600])
        # Siji berkas ngemot loro render kanggo cithakan sing
        # padha: render JSON lawas (_render_<jeneng>_... mawa
        # d: &json, oleh lookup cithakan_kompile_jupuk*) lan
        # render bertipe (_render_bertipe_<jeneng>_... mawa
        # d: &<Wangun>). Sing dilarang lookup JSON iku badan
        # fungsi render bertipe wae; baris jupuk ing render
        # JSON karyawan.cithakan dudu pelanggaran.
        potongan_bertipe = [
            p for p in re.split(r"(?m)^(?=fungsi )", isi_kompil)
            if p.startswith("fungsi _render_bertipe_")]
        karyawan_bertipe = [
            p for p in potongan_bertipe
            if p.startswith("fungsi _render_bertipe_karyawan_cithakan_")
            and "DataKaryawan" in p.splitlines()[0]]
        baris_jupuk_bertipe = [
            b.strip() for p in potongan_bertipe
            for b in p.splitlines()
            if "cithakan_kompile_jupuk" in b]
        cek("ora ana cithakan_kompile_jupuk kanggo cithakan bertipe",
            len(potongan_bertipe) >= 4
            and bool(karyawan_bertipe)
            and "d.alamat.kutha" in karyawan_bertipe[0]
            and "d.alamat.kode_pos" in karyawan_bertipe[0]
            and ".jeneng" in karyawan_bertipe[0]
            and ".rega" in karyawan_bertipe[0]
            and not baris_jupuk_bertipe,
            baris_jupuk_bertipe
            or [p.splitlines()[0] for p in potongan_bertipe])

        print("== bangun + migrasi + seed ==")
        r = jalan([str(JOWO), "laras", "bangun", str(proyek)], cwd=td,
                  timeout=600)
        binari = proyek / "asil" / "bertipe030"
        cek("jowo laras bangun binari produksi",
            r.returncode == 0 and binari.is_file(),
            (r.stdout + r.stderr)[-600:])
        if not binari.is_file():
            uji_galat(td, proyek)
            return ringkesan()
        r = jalan([str(binari), "migrasi"], cwd=proyek, timeout=120)
        cek("binari migrasi model karyawan", r.returncode == 0,
            r.stdout + r.stderr)
        r = jalan([str(binari), "seed"], cwd=proyek, timeout=120)
        cek("binari seed karyawan", r.returncode == 0,
            r.stdout + r.stderr)

        pangarep_produksi = uji_produksi(td, proyek, binari)
        if pangarep_produksi is not None:
            uji_dinamis(td, proyek, binari, pangarep_produksi)
        uji_pangembangan(td, proyek)
        uji_galat(td, proyek)
    return ringkesan()


if __name__ == "__main__":
    sys.exit(main())
