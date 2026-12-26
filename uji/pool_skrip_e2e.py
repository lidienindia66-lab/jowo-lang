#!/usr/bin/env python3
"""E2E pool halaman persisten mode scripting Jowo (v0.25.0,
protokol socket loopback terauth token saben slot).

Sing dibuktekake nyata ing loopback VM: proses halaman dienggo
maneh (pid padha), isolasi keadaan (jembar, sirah, titipan,
sesi+data sesi, unggahan), fungsi/wangun/tetep ing kaca,
echo, crash diganti, timeout 504 banjur pulih, daur ulang
sawise N panjaluk, wates RSS Linux, antrean kebak bali 503
mawa Retry-After, reload dev (versi anyar pid anyar, panjaluk
lama rampung ing versi lama), produksi ora reload,
pool_urip=mati spawn saben panjaluk, kaca sing ora bisa
dibungkus tiba spawn nanging tetep mlaku, validasi konfigurasi
pool + --help, metrik Prometheus pool, lan mandheg rapi tanpa
proses pool yatim.

Bukti mung loopback VM: dudu HP/Winlator/PC/internet publik.

Jalankan: python3 uji/pool_skrip_e2e.py [jalur-jowo]
(jalur uga saka $JOWO_BIN; gawan asil/jowo utawa PATH)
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
import threading
import time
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
GAGAL, CACAH = [], 0
WADHAH = None
ENV = None
SERVER_AKTIF = []


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {str(katerangan)[:1200]}"), flush=True)
    if not kahanan:
        GAGAL.append(jeneng)


def aman(jeneng, fungsi):
    try:
        fungsi()
    except Exception as e:  # noqa: BLE001
        priksa(jeneng + " (ora ana pengecualian)", False, repr(e))


def port_kosong():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def pateni_sisa(oyod_situs):
    tandha = str(oyod_situs).encode()
    for pid in os.listdir("/proc"):
        if not pid.isdigit() or int(pid) == os.getpid():
            continue
        try:
            cmd = Path(f"/proc/{pid}/cmdline").read_bytes()
        except OSError:
            continue
        if tandha in cmd and b"pool_skrip_e2e" not in cmd:
            try:
                os.kill(int(pid), signal.SIGKILL)
            except OSError:
                pass


def gawe_situs(jeneng, berkas):
    oyod = WADHAH / jeneng
    for dalan, isi in berkas.items():
        tujuan = oyod / dalan
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        tujuan.write_text(isi)
    return oyod


class Server:
    def __init__(self, situs, jeneng="server"):
        self.situs = Path(situs)
        self.port = port_kosong()
        self.log_dalan = WADHAH / f"log-{jeneng}-{self.port}.txt"
        self.log = open(self.log_dalan, "wb")
        self.proses = subprocess.Popen(
            [str(JOWO), "layani", str(self.situs), "--alamat", "127.0.0.1",
             "--port", str(self.port)],
            env=ENV, stdout=self.log, stderr=subprocess.STDOUT,
            start_new_session=True)
        SERVER_AKTIF.append(self)
        tenggat = time.monotonic() + 240
        while time.monotonic() < tenggat:
            if self.proses.poll() is not None:
                raise RuntimeError(
                    f"server metu kode {self.proses.returncode}: "
                    + self.log_teks()[-2000:])
            try:
                kode, _, _ = self.jaluk("GET", "/sehat", timeout=2)
                if kode == 200:
                    return
            except OSError:
                pass
            time.sleep(0.25)
        raise RuntimeError("server ora siyap: " + self.log_teks()[-2000:])

    def log_teks(self):
        self.log.flush()
        return self.log_dalan.read_text(errors="replace")

    def jaluk(self, cara, dalan, awak=None, sirah=None, timeout=30):
        c = http.client.HTTPConnection("127.0.0.1", self.port,
                                       timeout=timeout)
        try:
            c.request(cara, dalan, body=awak, headers=sirah or {})
            r = c.getresponse()
            isi = r.read().decode("utf-8", "replace")
            sirah = {}
            for jeneng, nilai in r.getheaders():
                # Set-Cookie bisa akeh; gabung supaya ora ilang.
                sirah[jeneng] = (sirah[jeneng] + "\n" + nilai
                                 if jeneng in sirah else nilai)
            return r.status, sirah, isi
        finally:
            c.close()

    def mandheg(self):
        if self.proses.poll() is None:
            try:
                os.killpg(self.proses.pid, signal.SIGTERM)
            except OSError:
                pass
            try:
                self.proses.wait(timeout=20)
            except subprocess.TimeoutExpired:
                pateni_sisa(self.situs)
                self.proses.wait(timeout=10)
        pateni_sisa(self.situs)
        if self in SERVER_AKTIF:
            SERVER_AKTIF.remove(self)


def pid_saka(isi):
    m = re.search(r"pid=(\d+)", isi)
    return int(m.group(1)) if m else -1


def pid_urip(pid):
    return pid > 0 and Path(f"/proc/{pid}/stat").exists()


KONFIG_UTAMA = """mode=produksi
alamat=127.0.0.1
worker=1
sesi=sqlite
db=_data/bersama.db
csrf_wajib=mati
cathetan=mati
pool_urip=urip
halaman_wates_detik=2
pool_daur_panjaluk=3
"""

BERKAS_UTAMA = {
    "layani.konfig": KONFIG_UTAMA,
    "index.jowo": """nganggo skrip
nganggo sistem
wadah cacah: utuh = 40
cacah = cacah + 1
yen skrip.isi_pitakon("pasang") == "1":
    iki _s = skrip.sirah_pasang("X-Uji-Pool", "ana")
    iki _t = skrip.titipan_pasang("tandha_pool", "siji", 3600, salah)
skrip.teks(200, "halo pid=" + dadi_tulisan(sistem.pid()) + " cacah=" + dadi_tulisan(cacah) + " persisten=" + dadi_tulisan(skrip.proses_persisten()) + " urut=" + dadi_tulisan(skrip.pool_urut()))
""",
    "bantu.jowo": """nganggo skrip
nganggo sistem
tetep WATES: utuh = 2
wangun Titik:
    x: utuh
fungsi tambah(a: utuh) -> utuh:
    mbalekake a + WATES
iki t = Titik { x: tambah(40) }
skrip.teks(200, "bantu pid=" + dadi_tulisan(sistem.pid()) + " x=" + dadi_tulisan(t.x))
""",
    "echo.jowo": 'nulis "echo-pool-uji"\n',
    "crash.jowo": """nganggo skrip
nganggo sistem
yen skrip.isi_pitakon("mode") == "crash":
    metu(3)
skrip.teks(200, "crash pid=" + dadi_tulisan(sistem.pid()))
""",
    "suwe.jowo": """nganggo skrip
nganggo sistem
yen skrip.isi_pitakon("cepet") == "1":
    skrip.teks(200, "cepet pid=" + dadi_tulisan(sistem.pid()))
liyane:
    turu(5.0)
    skrip.teks(200, "suwe rampung")
""",
    "mlebu.jowo": """nganggo skrip
iki sapa = skrip.isi_pitakon("sapa")
skrip.gawe_sesi(sapa)
skrip.sesi_simpen("jeneng", sapa)
skrip.teks(200, "mlebu " + sapa)
""",
    "sapa.jowo": """nganggo skrip
cocogake skrip.sesi_jupuk("jeneng"):
    Ana(v): skrip.teks(200, "sapa=" + skrip.sapa_teks() + " jeneng=" + v)
    OraAna: skrip.teks(200, "sapa=" + skrip.sapa_teks() + " jeneng=")
""",
    "metu.jowo": """nganggo skrip
skrip.metu_sesi()
skrip.teks(200, "metu")
""",
    "unggah.jowo": """nganggo skrip
yen skrip.cacah_bageyan() > 0:
    iki isi = skrip.isi_bageyan(0)
    yen isi == "" lan skrip.dalan_bageyan(0) != "":
        isi = waca_berkas(skrip.dalan_bageyan(0))
    skrip.teks(200, "bageyan=" + dadi_tulisan(skrip.cacah_bageyan()) + " isi=" + isi)
liyane:
    skrip.teks(200, "bageyan=0")
""",
    "_galat/404.jowo": """nganggo skrip
nganggo sistem
skrip.teks(404, "ora-ana-pool pid=" + dadi_tulisan(sistem.pid()))
""",
    "_galat/500.jowo": """nganggo skrip
skrip.teks(500, "galat-pool-khusus")
""",
    "rusak.jowo": """nganggo skrip
metu(3)
""",
}


def uji_utama():
    situs = gawe_situs("utama", BERKAS_UTAMA)
    (situs / "_data").mkdir(exist_ok=True)
    s = Server(situs, "utama")
    try:
        # Daur ulang N=3: pid padha kaping 3, kaping 4 anyar.
        pids, awak = [], []
        for _ in range(4):
            kode, sirah, isi = s.jaluk("GET", "/")
            pids.append(pid_saka(isi))
            awak.append(isi)
        priksa("pool urip gawan lan proses dienggo maneh (pid padha)",
               pids[0] > 0 and pids[0] == pids[1] == pids[2]
               and "persisten=true" in awak[0], (pids, awak))
        priksa("jembar diisi maneh saben panjaluk (cacah tetep 41)",
               all("cacah=41" in a for a in awak), awak)
        priksa("pool_urut mundhak ing proses padha",
               "urut=1" in awak[0] and "urut=3" in awak[2], awak)
        priksa("daur ulang sawise pool_daur_panjaluk=3 (pid anyar)",
               pids[3] > 0 and pids[3] != pids[0], pids)
        priksa("proses lawas daur ulang wis mati", not pid_urip(pids[0]),
               pids)

        # Isolasi sirah/titipan: pasang sepisan, sabanjure ora bocor.
        kode, sirah, isi = s.jaluk("GET", "/?pasang=1")
        ana_sirah = sirah.get("X-Uji-Pool") == "ana"
        ana_titipan = "tandha_pool=siji" in sirah.get("Set-Cookie", "")
        kode2, sirah2, isi2 = s.jaluk("GET", "/")
        priksa("sirah/titipan dipasang ing panjaluk sing njaluk",
               kode == 200 and ana_sirah and ana_titipan, sirah)
        priksa("sirah/titipan ora bocor menyang panjaluk sabanjure",
               "X-Uji-Pool" not in sirah2
               and "tandha_pool" not in sirah2.get("Set-Cookie", ""), sirah2)

        # Definisi kaca lan echo tetep mlaku ing pool.
        kode, _, isi = s.jaluk("GET", "/bantu")
        pid_bantu = pid_saka(isi)
        kode2, _, isi2 = s.jaluk("GET", "/bantu")
        priksa("fungsi/wangun/tetep kaca mlaku lan dienggo maneh",
               kode == 200 and "x=42" in isi
               and pid_bantu > 0 and pid_saka(isi2) == pid_bantu,
               (isi, isi2))
        kode, _, isi = s.jaluk("GET", "/echo")
        kode2, _, isi2 = s.jaluk("GET", "/echo")
        priksa("echo nulis tetep 200 ing pool",
               kode == 200 and "echo-pool-uji" in isi and isi2 == isi,
               (isi, isi2))

        # Crash diganti.
        _, _, isi = s.jaluk("GET", "/crash")
        pid_crash = pid_saka(isi)
        kode, _, _ = s.jaluk("GET", "/crash?mode=crash")
        kode2, _, isi2 = s.jaluk("GET", "/crash")
        pid_anyar = pid_saka(isi2)
        kode3, _, isi3 = s.jaluk("GET", "/crash")
        priksa("crash kaca bali 500", kode == 500, kode)
        priksa("crash diganti proses anyar lan banjur dienggo maneh",
               kode2 == 200 and pid_anyar > 0 and pid_anyar != pid_crash
               and pid_saka(isi3) == pid_anyar, (pid_crash, isi2, isi3))

        # Timeout banjur pulih.
        wiwit = time.monotonic()
        kode, _, _ = s.jaluk("GET", "/suwe", timeout=20)
        suwene = time.monotonic() - wiwit
        kode2, _, isi2 = s.jaluk("GET", "/suwe?cepet=1")
        priksa("timeout pool bali 504 ing wates halaman",
               kode == 504 and suwene < 4.5, (kode, suwene))
        priksa("sawise timeout kaca pulih nganggo proses anyar",
               kode2 == 200 and "cepet pid=" in isi2, isi2)

        # Sesi lan data sesi ora bocor antar mlebu.
        _, sirah, _ = s.jaluk("GET", "/mlebu?sapa=budi")
        kuki = re.search(r"sesi_jowo=[^;\n]+", sirah.get("Set-Cookie", "")).group(0)
        _, _, isi = s.jaluk("GET", "/sapa", sirah={"Cookie": kuki})
        priksa("sesi lan data sesi mlaku ing pool",
               isi == "sapa=budi jeneng=budi", isi)
        s.jaluk("GET", "/metu", sirah={"Cookie": kuki})
        _, sirah, _ = s.jaluk("GET", "/mlebu?sapa=ani")
        kuki2 = re.search(r"sesi_jowo=[^;\n]+", sirah.get("Set-Cookie", "")).group(0)
        _, _, isi = s.jaluk("GET", "/sapa", sirah={"Cookie": kuki2})
        priksa("data sesi ora bocor menyang sesi sabanjure",
               isi == "sapa=ani jeneng=ani", isi)
        _, _, isi = s.jaluk("GET", "/sapa")
        priksa("tanpa kuki sesi kosong", isi == "sapa= jeneng=", isi)

        # Unggahan ora bocor.
        wates = "----pooluji1234"
        awak_mp = (f"--{wates}\r\nContent-Disposition: form-data; "
                   f"name=\"berkas\"; filename=\"cathetan.txt\"\r\n"
                   f"Content-Type: text/plain\r\n\r\nisi-unggahan-pool\r\n"
                   f"--{wates}--\r\n").encode()
        kode, _, isi = s.jaluk(
            "POST", "/unggah", awak=awak_mp,
            sirah={"Content-Type":
                   f"multipart/form-data; boundary={wates}"})
        kode2, _, isi2 = s.jaluk("GET", "/unggah")
        priksa("unggahan multipart mlaku ing pool",
               kode == 200 and "isi=isi-unggahan-pool" in isi, isi)
        priksa("unggahan ora bocor menyang panjaluk sabanjure",
               isi2 == "bageyan=0", isi2)

        # Kaca galat khusus pool.
        kode, _, isi = s.jaluk("GET", "/ora-ana-babar")
        priksa("404 khusus mlaku ing pool",
               kode == 404 and "ora-ana-pool" in isi, (kode, isi))
        kode, _, isi = s.jaluk("GET", "/rusak")
        priksa("500 khusus kanggo kaca rusak",
               kode == 500 and "galat-pool-khusus" in isi, (kode, isi))

        # Metrik pool.
        kode, _, isi = s.jaluk("GET", "/metrik")
        priksa("metrik pool Prometheus ana lan cacah bener",
               kode == 200 and "jowo_skrip_pool_urip 1" in isi
               and "jowo_skrip_pool_proses{kahanan=\"nganggur\"}" in isi
               and re.search(r"jowo_skrip_pool_urip_maneh_total [1-9]",
                             isi) is not None
               and re.search(r"jowo_skrip_pool_daur_total [1-9]", isi)
               is not None
               and re.search(r"jowo_skrip_pool_crash_total [1-9]", isi)
               is not None
               and re.search(r"jowo_skrip_pool_timeout_total [1-9]", isi)
               is not None
               and 'jowo_skrip_pool_protokol{protokol="soket-loopback"} 1'
               in isi
               and "jowo_skrip_pool_soket_gagal_total" in isi,
               isi[-1500:])
        priksa("sentinel pool ora bocor menyang awak klien",
               "JOWO-POOL-RAMPUNG" not in isi, isi[-500:])

        # Mandheg rapi: pid pool pungkasan kudu mati.
        _, _, isi = s.jaluk("GET", "/bantu")
        pid_pungkasan = pid_saka(isi)
        s.mandheg()
        tenggat = time.monotonic() + 5
        while pid_urip(pid_pungkasan) and time.monotonic() < tenggat:
            time.sleep(0.1)
        priksa("mandheg rapi tanpa proses pool yatim",
               not pid_urip(pid_pungkasan), pid_pungkasan)
    finally:
        s.mandheg()


def uji_antrean():
    situs = gawe_situs("antrean", {
        "layani.konfig": """mode=produksi
alamat=127.0.0.1
worker=8
sesi=mati
cathetan=mati
halaman_wates_detik=10
pool_urip=urip
pool_saben_kaca=1
pool_total=8
pool_antre=1
""",
        "index.jowo": """nganggo skrip
nganggo sistem
turu(1.5)
skrip.teks(200, "lambat pid=" + dadi_tulisan(sistem.pid()))
""",
    })
    s = Server(situs, "antrean")
    try:
        asil = []
        kunci = threading.Lock()

        def kerja():
            try:
                kode, sirah, isi = s.jaluk("GET", "/", timeout=20)
            except Exception as e:  # noqa: BLE001
                kode, sirah, isi = -1, {}, repr(e)
            with kunci:
                asil.append((kode, sirah, isi))

        utas = [threading.Thread(target=kerja) for _ in range(8)]
        for u in utas:
            u.start()
        for u in utas:
            u.join()
        kode_kabeh = sorted(a[0] for a in asil)
        # Distribusi sambungan menyang worker ora mesthi rata:
        # sing mesthi yaiku ana sing mlaku/antre lolos (200) lan
        # ana sing ditolak 503 amarga saben_kaca=1, antre=1.
        priksa("antrean kebak: ana 200 lan ana 503, ora ana 500",
               200 in kode_kabeh and 503 in kode_kabeh
               and all(k in (200, 503) for k in kode_kabeh), kode_kabeh)
        priksa("503 antrean mawa Retry-After",
               all(a[1].get("Retry-After") for a in asil if a[0] == 503),
               asil)
        # Metrik saben worker: conto bola-bali nganti worker
        # sing nolak 503 kena.
        ketemu = False
        for _ in range(16):
            kode, _, isi = s.jaluk("GET", "/metrik")
            if re.search(r"jowo_skrip_pool_503_total [1-9]", isi):
                ketemu = True
                break
        priksa("metrik antrean/503 kacathet", ketemu, isi[-800:])
    finally:
        s.mandheg()


def uji_rss():
    situs = gawe_situs("rss", {
        "layani.konfig": """mode=produksi
alamat=127.0.0.1
worker=1
sesi=mati
cathetan=mati
pool_urip=urip
pool_rss_mib=1
""",
        "index.jowo": """nganggo skrip
nganggo sistem
iki gedhe = "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
kanggo i ing 1 nganti 15:
    gedhe = gedhe + gedhe
skrip.teks(200, "rss pid=" + dadi_tulisan(sistem.pid()) + " dawa=" + dadi_tulisan(dawa(gedhe)))
""",
    })
    s = Server(situs, "rss")
    try:
        kode, _, isi = s.jaluk("GET", "/")
        pid1 = pid_saka(isi)
        kode2, _, isi2 = s.jaluk("GET", "/")
        pid2 = pid_saka(isi2)
        # RSS proses halaman mesthi ngluwihi 1 MiB: saben
        # panjaluk didaur/dipateni, pid tansah anyar nanging
        # wangsulan tetep 200 utawa 500 RSS sing cetha.
        priksa("wates RSS Linux dipeksa (pid ganti saben panjaluk)",
               pid1 > 0 and pid2 > 0 and pid1 != pid2, (isi, isi2))
        kode, _, isi = s.jaluk("GET", "/metrik")
        priksa("metrik RSS kacathet",
               re.search(r"jowo_skrip_pool_rss_total [1-9]", isi)
               is not None, isi[-800:])
    finally:
        s.mandheg()


def uji_dev_produksi():
    # Dev: reload versi anyar, panjaluk lama rampung ing lama.
    situs = gawe_situs("dev", {
        "layani.konfig": """mode=dev
alamat=127.0.0.1
worker=1
sesi=mati
cathetan=mati
pool_urip=urip
halaman_wates_detik=10
""",
        "index.jowo": """nganggo skrip
nganggo sistem
skrip.teks(200, "owah-v1 pid=" + dadi_tulisan(sistem.pid()))
""",
        "lambat.jowo": """nganggo skrip
nganggo sistem
turu(2.0)
skrip.teks(200, "lambat-v1 pid=" + dadi_tulisan(sistem.pid()))
""",
    })
    s = Server(situs, "dev")
    try:
        _, _, isi = s.jaluk("GET", "/")
        pid1 = pid_saka(isi)
        asil_lambat = {}

        def kerja_lambat():
            asil_lambat["asil"] = s.jaluk("GET", "/lambat", timeout=20)

        utas = threading.Thread(target=kerja_lambat)
        utas.start()
        time.sleep(0.5)
        (situs / "lambat.jowo").write_text("""nganggo skrip
nganggo sistem
skrip.teks(200, "lambat-v2 pid=" + dadi_tulisan(sistem.pid()))
""")
        (situs / "index.jowo").write_text("""nganggo skrip
nganggo sistem
skrip.teks(200, "owah-v2 pid=" + dadi_tulisan(sistem.pid()))
""")
        utas.join()
        kode, _, isi_lambat = asil_lambat["asil"]
        priksa("reload dev: panjaluk lama rampung ing versi lama",
               kode == 200 and "lambat-v1" in isi_lambat, isi_lambat)
        isi_anyar = ""
        tenggat = time.monotonic() + 30
        while time.monotonic() < tenggat:
            _, _, isi_anyar = s.jaluk("GET", "/")
            if "owah-v2" in isi_anyar:
                break
            time.sleep(0.5)
        priksa("reload dev: versi anyar dilayani proses pool anyar",
               "owah-v2" in isi_anyar and pid_saka(isi_anyar) != pid1,
               (isi, isi_anyar))
        _, _, isi_lambat2 = s.jaluk("GET", "/lambat")
        priksa("reload dev: kaca lambat saiki versi anyar",
               "lambat-v2" in isi_lambat2, isi_lambat2)
    finally:
        s.mandheg()

    # Produksi: owahan berkas ora ngefek.
    situs = gawe_situs("produksi", {
        "layani.konfig": """mode=produksi
alamat=127.0.0.1
worker=1
sesi=mati
cathetan=mati
pool_urip=urip
""",
        "index.jowo": """nganggo skrip
nganggo sistem
skrip.teks(200, "tetep-v1 pid=" + dadi_tulisan(sistem.pid()))
""",
    })
    s = Server(situs, "produksi")
    try:
        _, _, isi = s.jaluk("GET", "/")
        pid1 = pid_saka(isi)
        (situs / "index.jowo").write_text("""nganggo skrip
nganggo sistem
skrip.teks(200, "tetep-v2 pid=" + dadi_tulisan(sistem.pid()))
""")
        time.sleep(1.5)
        _, _, isi2 = s.jaluk("GET", "/")
        priksa("produksi ora reload lan pid pool tetep",
               "tetep-v1" in isi2 and pid_saka(isi2) == pid1, isi2)
    finally:
        s.mandheg()


def uji_spawn_lan_fallback():
    situs = gawe_situs("spawn", {
        "layani.konfig": """mode=produksi
alamat=127.0.0.1
worker=1
sesi=mati
cathetan=mati
pool_urip=mati
""",
        "index.jowo": """nganggo skrip
nganggo sistem
skrip.teks(200, "spawn pid=" + dadi_tulisan(sistem.pid()) + " persisten=" + dadi_tulisan(skrip.proses_persisten()))
""",
    })
    s = Server(situs, "spawn")
    try:
        _, _, isi = s.jaluk("GET", "/")
        _, _, isi2 = s.jaluk("GET", "/")
        priksa("pool_urip=mati spawn saben panjaluk (pid beda)",
               pid_saka(isi) > 0 and pid_saka(isi) != pid_saka(isi2)
               and "persisten=false" in isi, (isi, isi2))
        kode, _, metrik = s.jaluk("GET", "/metrik")
        priksa("metrik pool mati nuduhake 0",
               "jowo_skrip_pool_urip 0" in metrik, metrik[-500:])
    finally:
        s.mandheg()

    # Kaca sing ora bisa dibungkus: fungsi maca iki tingkat
    # atas. Kudu tetep mlaku cara spawn mava cathetan.
    situs = gawe_situs("fallback", {
        "layani.konfig": """mode=produksi
alamat=127.0.0.1
worker=1
sesi=mati
cathetan=mati
pool_urip=urip
""",
        "index.jowo": """nganggo skrip
nganggo sistem
iki dhasar = 40
fungsi jupuk() -> utuh:
    mbalekake dhasar + 2
skrip.teks(200, "fallback pid=" + dadi_tulisan(sistem.pid()) + " nilai=" + dadi_tulisan(jupuk()))
""",
    })
    s = Server(situs, "fallback")
    try:
        kode, _, isi = s.jaluk("GET", "/")
        kode2, _, isi2 = s.jaluk("GET", "/")
        priksa("kaca ora bisa dibungkus tetep mlaku cara spawn",
               kode == 200 and "nilai=42" in isi
               and pid_saka(isi) != pid_saka(isi2), (isi, isi2))
        priksa("fallback spawn dicathet ing log supervisor",
               "ora bisa dibungkus pool" in s.log_teks(),
               s.log_teks()[-1000:])
    finally:
        s.mandheg()


def uji_konfig():
    asil = subprocess.run([str(JOWO), "layani", "--help"], env=ENV,
                          capture_output=True, text=True, timeout=60)
    priksa("--help nyebut kunci pool lan watesane",
           asil.returncode == 0 and "pool_urip" in asil.stdout
           and "pool_saben_kaca 1..16" in asil.stdout
           and "pool_daur_panjaluk" in asil.stdout, asil.stdout[-800:])
    for jeneng, konfig in [
            ("pool_saben_kaca ngluwihi wates ditolak",
             "pool_saben_kaca=99\n"),
            ("pool_total ngluwihi wates latar ditolak",
             "pool_total=17\n"),
            ("pool_urip dudu urip/mati ditolak", "pool_urip=urip2\n"),
            ("pool_daur_detik ngluwihi 3600 ditolak",
             "pool_daur_detik=3601\n"),
            ("pool_antre negatif ditolak", "pool_antre=-1\n")]:
        situs = gawe_situs("konfig-" + jeneng.split()[0], {
            "layani.konfig": "mode=produksi\nworker=1\n" + konfig,
            "index.jowo": 'nganggo skrip\nskrip.teks(200, "halo")\n',
        })
        asil = subprocess.run(
            [str(JOWO), "layani", str(situs), "--priksa"], env=ENV,
            capture_output=True, text=True, timeout=120)
        priksa(jeneng, asil.returncode != 0
               and "pool_" in (asil.stdout + asil.stderr),
               (asil.returncode, asil.stdout[-500:], asil.stderr[-500:]))


def main():
    global WADHAH, ENV
    WADHAH = Path(tempfile.mkdtemp(prefix="pool-skrip-e2e-"))
    omah = WADHAH / "omah"
    omah.mkdir()
    ENV = dict(os.environ, HOME=str(omah),
               JOWO_PUSTAKA=str(OYOD / "pustaka"))
    print(f"jowo: {JOWO}\nwadhah uji: {WADHAH}", flush=True)
    try:
        aman("utama", uji_utama)
        aman("antrean", uji_antrean)
        aman("rss", uji_rss)
        aman("dev/produksi", uji_dev_produksi)
        aman("spawn/fallback", uji_spawn_lan_fallback)
        aman("konfig", uji_konfig)
    finally:
        for s in list(SERVER_AKTIF):
            s.mandheg()
    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lolos"
          + (f"; gagal: {GAGAL}" if GAGAL else ""), flush=True)
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
