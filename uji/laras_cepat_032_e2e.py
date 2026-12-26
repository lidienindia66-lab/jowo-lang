#!/usr/bin/env python3
"""E2E dalan panas Laras/web Jowo v0.32.0.

Sing dibuktekake:
- Cache angka cithakan bertipe 0..9999: asil byte persis
  dadi_tulisan kanggo ing njero/njaba wates lan negatif,
  lan mutasi tulisan asil ora ngowahi isi cache (COW).
- Lolos HTML cabang hemat (web.cithakan_bertipe_tampil_*
  lan web.html_lolos/atribut) byte persis kanggo korpus
  resik/kotor/Unicode/kosong, lan tulisan resik sing
  dibalekake berbagi ora bisa diowahi liwat salinan.
- alamat_aman siji pindai: skema sah/ora sah, javascript:/
  data: mbebayani, data:image sah, kontrol, spasi, lan
  pangkas pucuk asile persis aturan lawas.
- Pola json kosong bareng konteks entheng: mutasi liwat
  salinan ora ngotori nilai bareng (COW json).
- Server Laras produksi: template bertipe flag kosong
  nglolosake data lan bola-bali byte padha, csrf_input +
  gerbang CSRF tamu (403 tanpa tandha, 200 mawa tandha),
  flash mung sepisan lan ora dikonsumsi kaca flag kosong,
  lan owahan kebijakan rute saka berkas kahanan njaba
  katon ing wates panggilan _meta_siyap (memo rute
  pungkasan + throttle jam ora ngunci metadata lawas).

Lakokake: python3 uji/laras_cepat_032_e2e.py [jalur-jowo]
Bootstrap: argumen, $JOWO_BIN, $JOWO, utawa
asil/jowo. Pustaka repo iki diarahake liwat
JOWO_PUSTAKA/JOWO_DALAN yen durung disetel saka njaba.
"""
import http.client
import json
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


def jalan(cmd, cwd=None, timeout=300, env_tambahan=None):
    env = dict(ENV)
    if env_tambahan:
        env.update(env_tambahan)
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True,
                          text=True, timeout=timeout)


def port_bebas():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


PROGRAM = r'''
nganggo web
nganggo data

fungsi priksa(jeneng: &tulisan, kondisi: bolean):
    yen kondisi:
        nulis "ok " + *jeneng
    liyane:
        nulis "GAGAL " + *jeneng

fungsi utama():
    # Cache angka: ing njero, pinggir, njaba wates, negatif.
    kanggo n ing [0, 1, 9, 10, 42, 999, 1000, 5000, 9999, 10000, 20000, 123456789]:
        priksa("angka-isi-" + n, web.cithakan_bertipe_tampil_isi_utuh(n) == dadi_tulisan(n))
        priksa("angka-atribut-" + n, web.cithakan_bertipe_tampil_atribut_utuh(n) == dadi_tulisan(n))
        priksa("angka-mentah-" + n, web.cithakan_bertipe_tampil_mentah_utuh(n) == dadi_tulisan(n))
    kanggo n ing [0 - 1, 0 - 42, 0 - 9999, 0 - 100000]:
        iki m = salinan(n)
        priksa("angka-negatif", web.cithakan_bertipe_tampil_isi_utuh(salinan(m)) == dadi_tulisan(m))
    priksa("angka-alamat", web.cithakan_bertipe_tampil_alamat_utuh(42) == "42")
    # COW cache: mutasi asil ora ngowahi cache.
    iki siji = web.cithakan_bertipe_tampil_isi_utuh(42)
    siji = siji + "x"
    priksa("angka-cow", siji == "42x" lan web.cithakan_bertipe_tampil_isi_utuh(42) == "42")
    # Pecahan format tetep.
    priksa("pecahan-wutuh", web.cithakan_bertipe_tampil_isi_pecahan(2.0) == "2")
    priksa("pecahan-bageyan", web.cithakan_bertipe_tampil_isi_pecahan(42.5) == "42.5")
    priksa("bolean", web.cithakan_bertipe_tampil_isi_bolean(bener) == "bener" lan web.cithakan_bertipe_tampil_isi_bolean(salah) == "salah")
    # Lolos korpus: bertipe padha html_lolos/atribut.
    kanggo teks ing ["", "resik wae", "<b>&\"'</b>", "a & b < c > d", "Jowo — éè <script>alert(1)</script>", "&amp; wis entitas", "&&&&", "<<<<>>>>", "\"kutip\" 'siji'"]:
        priksa("lolos-isi", web.cithakan_bertipe_tampil_isi_teks(teks) == web.html_lolos(teks))
        priksa("lolos-atribut", web.cithakan_bertipe_tampil_atribut_teks(teks) == web.html_lolos_atribut(teks))
        priksa("lolos-mentah", web.cithakan_bertipe_tampil_mentah_teks(teks) == teks)
    priksa("lolos-isi-persis", web.html_lolos("<b>&\"'</b>") == "&lt;b&gt;&amp;\"'&lt;/b&gt;")
    priksa("lolos-atribut-persis", web.html_lolos_atribut("<b>&\"'</b>") == "&lt;b&gt;&amp;&quot;&#39;&lt;/b&gt;")
    # Tulisan resik berbagi: mutasi salinan ora bocor.
    iki asal = "resik wae"
    iki lolos = web.html_lolos(asal)
    lolos = lolos + "<x>"
    priksa("lolos-cow", asal == "resik wae" lan web.html_lolos(asal) == "resik wae")
    # Alamat aman korpus.
    priksa("alamat-relatif", web.html_alamat_aman("/karyawan/123") == "/karyawan/123")
    priksa("alamat-https", web.html_alamat_aman("https://tuladha.id/a?b=c#d") == "https://tuladha.id/a?b=c#d")
    priksa("alamat-skema-gedhe", web.html_alamat_aman("HTTPS://tuladha.id/") == "HTTPS://tuladha.id/")
    priksa("alamat-mailto", web.html_alamat_aman("mailto:a@tuladha.id") == "mailto:a@tuladha.id")
    priksa("alamat-tel", web.html_alamat_aman("tel:+628123") == "tel:+628123")
    priksa("alamat-protokol-relatif", web.html_alamat_aman("//tuladha.id/x") == "//tuladha.id/x")
    priksa("alamat-javascript", web.html_alamat_aman("javascript:alert(1)") == "#")
    priksa("alamat-javascript-gedhe", web.html_alamat_aman("JaVaScRiPt:alert(1)") == "#")
    priksa("alamat-data-html", web.html_alamat_aman("data:text/html;base64,PHNjcmlwdD4=") == "#")
    priksa("alamat-data-gambar", web.html_alamat_aman("data:image/png;base64,iVBORw0KGgo=") == "data:image/png;base64,iVBORw0KGgo=")
    priksa("alamat-data-gambar-rusak", web.html_alamat_aman("data:image/png;base64,!!!") == "#")
    priksa("alamat-vbscript", web.html_alamat_aman("vbscript:msgbox") == "#")
    priksa("alamat-kosong", web.html_alamat_aman("") == "#")
    priksa("alamat-spasi-wae", web.html_alamat_aman("   ") == "#")
    priksa("alamat-titik-loro-ngarep", web.html_alamat_aman(":abc") == "#")
    priksa("alamat-spasi-tengah", web.html_alamat_aman("/a b/c d") == "/a%20b/c%20d")
    priksa("alamat-pangkas", web.html_alamat_aman("  /karyawan  ") == "/karyawan")
    priksa("alamat-skema-ora-sah-relatif", web.html_alamat_aman("a b:c") == "a%20b:c")
    priksa("alamat-angka-ngarep-relatif", web.html_alamat_aman("1http://tuladha.id") == "1http://tuladha.id")
    priksa("alamat-bertipe-javascript", web.cithakan_bertipe_tampil_alamat_teks("javascript:alert(1)") == "#")
    priksa("alamat-bertipe-https", web.cithakan_bertipe_tampil_alamat_teks("https://tuladha.id/?a=1&b=2") == "https://tuladha.id/?a=1&amp;b=2")
    # Kaca: gaya/naskah </ dilolosake, sing resik tetep.
    iki kaca = web.html_kaca("Judhul <x>", "id", "a{}</style>b", "x</script>y", ["<p>isi</p>"])
    priksa("kaca-gaya-lolos", ngandhut(kaca, "<\\/style>") lan ora ngandhut(kaca, "a{}</style>"))
    priksa("kaca-naskah-lolos", ngandhut(kaca, "<\\/script>"))
    priksa("kaca-judhul-lolos", ngandhut(kaca, "Judhul &lt;x&gt;"))
    # Pola json kosong bareng konteks entheng (COW json).
    iki bareng: dhaptar<json> = [data.json_objek_kosong(), data.json_dhaptar_kosong()]
    iki salin_objek = bareng[0]
    iki _a = data.json_atur(&owah salin_objek, "kunci", data.json_saka_utuh(7))
    iki salin_dhaptar = bareng[1]
    iki _b = data.json_tambah(&owah salin_dhaptar, data.json_saka_utuh(9))
    priksa("json-bareng-cow", data.json_cacah(bareng[0]) == 0 lan data.json_cacah(bareng[1]) == 0 lan data.json_cacah(salin_objek) == 1 lan data.json_cacah(salin_dhaptar) == 1)

utama()
'''


def uji_program(td):
    print("== program korpus web/laras cepet 032 ==")
    sumber = td / "korpus-032.jowo"
    sumber.write_text(PROGRAM, encoding="utf-8")
    binari = td / "korpus-032"
    r = jalan([str(BOOTSTRAP), "kompile", str(sumber), "-o", str(binari)], cwd=td)
    cek("kompile program korpus", r.returncode == 0 and binari.is_file(),
        r.stdout + r.stderr)
    if not binari.is_file():
        return
    r = jalan([str(binari)], cwd=td)
    baris = [b for b in r.stdout.splitlines() if b.strip()]
    gagal_baris = [b for b in baris if b.startswith("GAGAL")]
    cek("korpus kabeh ok", r.returncode == 0 and not gagal_baris
        and len(baris) > 60, r.stdout + r.stderr)
    print(f"  korpus: {len(baris)} priksa, gagal {len(gagal_baris)}")


# ------------------------------------------------------------------
# Server Laras mini produksi
# ------------------------------------------------------------------

def gawe_proyek(oyod, port):
    berkas = {
        "laras.konfig": f"""jeneng = cepet032
mode = produksi
alamat = 127.0.0.1
port = {port}
worker = 1
db = laras.db
db_jinis = sqlite
""",
        "inti.jowo": r'''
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
''',
        "pangolah/cepat.jowo": r'''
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

fungsi kirim(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    laras.wangsul_teks(klien, 200, "kirim-ok")

fungsi flash_setel(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    laras.pesen_sapisan_simpen(klien, p, "Pesen <flash> 032")
    laras.alih(klien, "/butuh")
''',
        "rute/web.jowo": r'''
nganggo laras
nganggo web
nganggo "../pangolah/cepat.jowo" dadi pangolah_cepat

fungsi halo(klien: sambungan, p: panjaluk):
    pangolah_cepat.halo(klien, p)

fungsi kosong(klien: sambungan, p: panjaluk):
    pangolah_cepat.kosong(klien, p)

fungsi butuh(klien: sambungan, p: panjaluk):
    pangolah_cepat.butuh(klien, p)

fungsi kirim(klien: sambungan, p: panjaluk):
    pangolah_cepat.kirim(klien, p)

fungsi flash_setel(klien: sambungan, p: panjaluk):
    pangolah_cepat.flash_setel(klien, p)

fungsi ndhaftarake():
    iki a = laras.rute_jupuk!("/halo", halo)
    iki b = laras.rute_jupuk!("/kosong", kosong)
    iki c = laras.rute_jupuk!("/butuh", butuh)
    iki d = laras.rute_kirim!("/kirim", kirim)
    iki e = laras.rute_jupuk!("/flash-setel", flash_setel)
''',
        "rute/api.jowo": r'''
nganggo laras
nganggo web

fungsi ndhaftarake():
    iki _liwat = 0
''',
        "ajeg/gaya.css": "body { margin: 0; }\n",
        "cithakan_kompile.jowo": (
            "# cithakan_kompile.jowo — berkas hasil generate, jangan diedit.\n"
            "nganggo web\nnganggo data\nnganggo laras\n\n"
            "fungsi ndhaftarake():\n    iki _liwat = 0\n"),
        "cithakan/kosong.cithakan": "<h1>Kosong {{ jeneng }} {{ gaji }}</h1>\n",
        "cithakan/butuh.cithakan": (
            "<h1>Butuh {{ jeneng }}</h1>"
            "<p>sapa-{% yen sapa %}{{ sapa }}{% liyane %}tamu{% rampung %}</p>"
            "{% yen pesen_sapisan %}<p>flash={{ pesen_sapisan }}</p>{% rampung %}"
            "<form method=\"post\" action=\"/kirim\">{% csrf %}</form>\n"),
    }
    for relatif, isi in berkas.items():
        dalan = oyod / relatif
        dalan.parent.mkdir(parents=True, exist_ok=True)
        dalan.write_text(isi, encoding="utf-8")


class Klien:
    def __init__(self, port):
        self.port = port
        self.cookie = {}

    def njaluk(self, cara, dalan, isi=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        sirah = {}
        if self.cookie:
            sirah["Cookie"] = "; ".join(f"{k}={v}" for k, v in self.cookie.items())
        awak = None
        if isi is not None:
            awak = urllib.parse.urlencode(isi)
            sirah["Content-Type"] = "application/x-www-form-urlencoded"
        conn.request(cara, dalan, body=awak, headers=sirah)
        wangsul = conn.getresponse()
        data = wangsul.read().decode("utf-8", "replace")
        for jeneng, nilai in wangsul.getheaders():
            if jeneng.lower() == "set-cookie":
                pasangan = nilai.split(";", 1)[0]
                if "=" in pasangan:
                    k, v = pasangan.split("=", 1)
                    self.cookie[k.strip()] = v.strip()
        kode = wangsul.status
        conn.close()
        return kode, data


def uji_server(td):
    print("== server Laras produksi cepet 032 ==")
    proyek = td / "proyek"
    proyek.mkdir()
    port = port_bebas()
    gawe_proyek(proyek, port)
    r = jalan([str(BOOTSTRAP), "laras", "bangun"], cwd=proyek)
    binari = proyek / "asil" / "cepet032"
    cek("laras bangun proyek uji", r.returncode == 0 and binari.is_file(),
        r.stdout + r.stderr)
    if not binari.is_file():
        return
    log = open(td / "server.log", "wb")
    proses = subprocess.Popen([str(binari)], cwd=proyek, env=ENV,
                              stdout=log, stderr=subprocess.STDOUT,
                              start_new_session=True)
    try:
        klien = Klien(port)
        siyap = False
        for _ in range(120):
            try:
                kode, _ = klien.njaluk("GET", "/halo")
                if kode == 200:
                    siyap = True
                    break
            except OSError:
                pass
            time.sleep(0.25)
        cek("server siyap", siyap)
        if not siyap:
            return
        # Template bertipe flag kosong: lolos + angka cache, byte ajeg.
        kode, awak = klien.njaluk(
            "GET", "/kosong?jeneng=" + urllib.parse.quote("<script>x</script>"))
        cek("kosong nglolosake jeneng",
            kode == 200 and "&lt;script&gt;x&lt;/script&gt;" in awak
            and "5000" in awak, awak)
        ajeg = True
        for _ in range(20):
            kode2, awak2 = klien.njaluk("GET", "/kosong")
            ajeg = ajeg and kode2 == 200 and awak2 == "<h1>Kosong Sari 5000</h1>\n"
        cek("kosong bola-bali byte padha", ajeg)
        # CSRF: kaca butuh ngetokake tandha; POST tanpa tandha 403,
        # mawa tandha + cookie sing cocog 200.
        kode, awak = klien.njaluk("GET", "/butuh")
        cocog = re.search(r'name="tandha_csrf" value="([^"]*)"', awak)
        tandha = cocog.group(1) if cocog else ""
        cek("butuh csrf_input ana tandha", kode == 200 and len(tandha) >= 16,
            awak)
        tamu = Klien(port)
        kode, _ = tamu.njaluk("POST", "/kirim", {"jeneng": "x"})
        cek("POST tanpa tandha CSRF 403", kode == 403, kode)
        kode, awak = klien.njaluk("POST", "/kirim",
                                  {"tandha_csrf": tandha, "jeneng": "x"})
        cek("POST mawa tandha CSRF 200", kode == 200 and awak == "kirim-ok",
            f"{kode} {awak}")
        # Flash: ora dikonsumsi kaca flag kosong, katon sepisan.
        klien.njaluk("GET", "/flash-setel")
        klien.njaluk("GET", "/kosong")
        kode, awak = klien.njaluk("GET", "/butuh")
        cek("flash katon sepisan sawise kaca kosong",
            "flash=Pesen &lt;flash&gt; 032" in awak, awak)
        kode, awak = klien.njaluk("GET", "/butuh")
        cek("flash ora katon kapindho", "flash=" not in awak, awak)
        # Owahan kebijakan saka njaba: berkas kahanan diowahi
        # proses liya; kudu katon ing wates throttle _meta_siyap
        # (16 panggilan) + jendela sedetik, dudu ngunci lawas.
        dalan_kahanan = proyek / ".laras-kahanan.json"
        kahanan = json.loads(dalan_kahanan.read_text(encoding="utf-8"))
        for rute in kahanan.get("rute", []):
            if rute.get("cara") == "GET" and rute.get("pola") == "/halo":
                rute["kebijakan"] = "mlebu"
        dalan_kahanan.write_text(json.dumps(kahanan), encoding="utf-8")
        katon = False
        for _ in range(60):
            kode, _ = Klien(port).njaluk("GET", "/halo")
            if kode != 200:
                katon = True
                break
            time.sleep(0.1)
        cek("kebijakan njaba katon ing wates", katon)
    finally:
        try:
            os.killpg(proses.pid, signal.SIGTERM)
            proses.wait(timeout=10)
        except Exception:
            try:
                os.killpg(proses.pid, signal.SIGKILL)
            except Exception:
                pass
        log.close()


def main():
    with tempfile.TemporaryDirectory(prefix="laras-cepet-032-") as td:
        uji_program(Path(td))
        uji_server(Path(td))
    print(f"{lulus}/{lulus + len(gagal)} lulus")
    if gagal:
        print("gagal: " + ", ".join(gagal))
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
