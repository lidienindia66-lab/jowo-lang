#!/usr/bin/env python3
"""E2E fondasi server publik Jowo v0.21.0 ing loopback VM.

Sing dibuktekake nyata nganggo soket mentah: server dasar IPv4, ::1,
localhost, hostname saka /etc/hosts, worker prefork (handler lambat
ora nahan handler cepet yen worker=2; worker=1 mung kontrol kacathet),
klien lambat maca berkas statis gedhe ora nahan klien cepet,
slowloris dipedhot tenggat sirah, wates sambungan cilik kebak dadi
503, keep-alive akeh panjaluk, streaming chunked urutan bener lan
galat urutan bali salah, unggahan mili wutuh, mandheg rapi SIGTERM
draining (panjaluk lambat rampung, sambungan anyar ditolak, proses
metu), metrik/health, masukan HTTP rusak fuzz dhasar server tetep
urip, fd ora bocor sawise akeh sambungan tutup, lan worker sing
dipateni diganti induk tetep nglayani.

API sing diuji (RENCANA v0.21.0): web.http_atur_worker,
web.http_cacah_worker, web.http_atur_wates_tulis,
web.http_miwiti_wangsulan / http_kirim_potongan /
http_rampung_wangsulan, web.http_atur_sambungan_akeh nganti 10000,
alamat ::1/localhost/hostname.

Bukti mung loopback VM: dudu HP, dudu internet publik.
Saben kasus nduwe timeout dhewe; proses anak mesthi dibersihake.

Jalankan: python3 uji/server_publik_e2e.py [jalur-jowo]
Binari jowo: argumen, utawa $JOWO_BIN, utawa asil/jowo,
utawa jowo ing PATH.
"""
import hashlib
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
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))
for _k in ("JOWO_DALAN", "WOJO_DALAN", "WOJO_PUSTAKA", "WOJO_TANPA_CACHE"):
    ENV.pop(_k, None)
ENV["JOWO_PUSTAKA"] = str(OYOD / "pustaka")
GAGAL, LEWATI, CACAH = [], [], 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {str(katerangan)[:2000]}"), flush=True)
    if not kahanan:
        GAGAL.append(jeneng)


def lewati(jeneng, sebab):
    LEWATI.append(jeneng)
    print(f"LEWATI {jeneng}: {sebab}", flush=True)


def port_kosong():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# ---------------------------------------------------------------- sumber

SERVER = r'''
nganggo web
nganggo sistem

fungsi angka(jeneng: &tulisan, baku: utuh) -> utuh:
    cocogake sistem.sakubeng_utuh_aman(jeneng, baku, 0, 100000000):
        Kasil(n): mbalekake n
        Kliru(e): mbalekake baku

fungsi omah(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{\"ok\":true}")

fungsi lambat(klien: sambungan, p: panjaluk):
    turu(2)
    web.rute_json(klien, 200, "{\"rampung\":true}")

fungsi lambat_cilik(klien: sambungan, p: panjaluk):
    turu(0.05)
    web.rute_json(klien, 200, "{\"rampung\":true}")

fungsi stream(klien: sambungan, p: panjaluk):
    iki a = web.http_miwiti_wangsulan(klien, 200, "text/plain")
    iki b = web.http_kirim_potongan(klien, "siji\n")
    iki c = web.http_kirim_potongan(klien, "loro\n")
    iki d = web.http_kirim_potongan(klien, "telu\n")
    iki e = web.http_kirim_potongan(klien, "asil:" + dadi_tulisan(a) + "," + dadi_tulisan(b) + "," + dadi_tulisan(c) + "," + dadi_tulisan(d) + "\n")
    iki f = web.http_rampung_wangsulan(klien)
    yen ora f:
        nulis "stream rampung gagal"

fungsi stream_galat(klien: sambungan, p: panjaluk):
    iki a = web.http_kirim_potongan(klien, "durung\n")
    iki b = web.http_miwiti_wangsulan(klien, 200, "text/plain")
    iki c = web.http_miwiti_wangsulan(klien, 200, "text/plain")
    iki d = web.http_kirim_potongan(klien, "isi\n")
    iki e = web.http_kirim_potongan(klien, "asil:" + dadi_tulisan(a) + "," + dadi_tulisan(b) + "," + dadi_tulisan(c) + "," + dadi_tulisan(d) + "\n")
    iki f = web.http_rampung_wangsulan(klien)
    iki g = web.http_kirim_potongan(klien, "kliwat\n")
    iki h = web.http_rampung_wangsulan(klien)
    nulis "stream-galat rampung", f, g, h

fungsi wujud_isi(p: &panjaluk) -> tulisan:
    iki berkas = 0
    yen web.http_unggahan_ana(p):
        berkas = 1
    mbalekake "{\"ukuran\":" + dadi_tulisan(web.http_ukuran_isi(p)) + ",\"berkas\":" + dadi_tulisan(berkas) + ",\"isi_dawa\":" + dadi_tulisan(dawa(web.http_isi(p))) + "}"

fungsi kirim_isi(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, wujud_isi(p))

fungsi unggah(klien: sambungan, p: panjaluk):
    cocogake web.http_unggahan_simpen(p, sakubeng("TUJUAN_UJI")):
        Kasil(dalan): web.rute_json(klien, 201, wujud_isi(p))
        Kliru(e): web.rute_galat_json(klien, 500, e)

fungsi metrik_dhewe(klien: sambungan, p: panjaluk):
    iki siyap = 0
    yen web.http_siyap():
        siyap = 1
    web.rute_json(klien, 200, "{\"panjaluk\":" + dadi_tulisan(web.http_metrik_panjaluk()) + ",\"aktif\":" + dadi_tulisan(web.http_metrik_sambungan_aktif()) + ",\"siyap\":" + dadi_tulisan(siyap) + ",\"worker\":" + dadi_tulisan(web.http_cacah_worker()) + "}")

iki w = bener
yen angka("WORKER_UJI", 999) != 999:
    w = web.http_atur_worker(angka("WORKER_UJI", 999))
iki a = web.http_atur_sambungan_akeh(angka("SAMBUNGAN_UJI", 64))
iki b = web.http_atur_terus_sambung(angka("TERUS_UJI", 1000), angka("MENENG_UJI", 30))
iki c = web.http_atur_wates_wektu(angka("SIRAH_UJI", 10), angka("ISI_UJI", 60))
iki d = web.http_atur_mandheg_rapi(angka("MANDHEG_UJI", 10))
iki t = bener
yen angka("WATES_TULIS_UJI", 999) != 999:
    t = web.http_atur_wates_tulis(angka("WATES_TULIS_UJI", 999))
iki e = web.rute_atur_wates(angka("BEBAR_UJI", 1000), angka("LAJU_UJI", 1000000))
yen angka("WATES_UNGGAHAN_UJI", 0) > 0:
    iki _u = web.http_atur_unggahan(sakubeng("UNGGAHAN_UJI"), angka("WATES_UNGGAHAN_UJI", 0))
iki _c = web.rute_atur_cathetan(salah)
iki f = web.rute_jupuk("/", omah)
iki g = web.rute_jupuk("/lambat", lambat)
iki g2 = web.rute_jupuk("/lambat05", lambat_cilik)
iki h = web.rute_jupuk("/stream", stream)
iki h2 = web.rute_dalan("HEAD", "/stream-kepala", stream)
iki h3 = web.rute_jupuk("/stream-galat", stream_galat)
iki i = web.rute_kirim("/kirim", kirim_isi)
iki j = web.rute_kirim("/unggah", unggah)
iki k = web.rute_jupuk("/metrik-dhewe", metrik_dhewe)
iki l = web.rute_dalan_kahanan("/sehat")
iki m = web.rute_dalan_metrik("/metrik")
iki n = web.rute_ajeg("/ajeg", sakubeng("AJEG_UJI"))
iki alamat = sakubeng("ALAMAT_UJI")
yen alamat == "":
    alamat = "127.0.0.1"
nulis "siyap", w, a, b, c, d, t, e, f, g, g2, h, h2, h3, i, j, k, l, m, n, "worker", web.http_cacah_worker(), "alamat", alamat
web.rute_mlaku(alamat, angka("PORT_UJI", 18950))
nulis "mandheg rapi rampung"
'''

KLI = r'''
nganggo web

nulis "worker-rusak", web.http_atur_worker(65)
nulis "worker-loro", web.http_atur_worker(2), web.http_cacah_worker()
nulis "worker-nol", web.http_atur_worker(0), web.http_cacah_worker()
nulis "worker-siji", web.http_atur_worker(1), web.http_cacah_worker()
nulis "sambungan", web.http_atur_sambungan_akeh(10000), web.http_atur_sambungan_akeh(10001), web.http_atur_sambungan_akeh(0), web.http_atur_sambungan_akeh(1)
nulis "wates-tulis", web.http_atur_wates_tulis(5), web.http_atur_wates_tulis(0)
'''


# ---------------------------------------------------------------- klien

class Klien:
    """Klien HTTP mentah: maca Content-Length utawa chunked, dudu nganti tutup."""

    def __init__(self, host, port, wektu=10):
        self.s = socket.create_connection((host, port), timeout=wektu)
        self.berkas = self.s.makefile("rb")

    def kirim(self, mentah):
        self.s.sendall(mentah)

    def waca(self, cara="GET"):
        baris = self.berkas.readline()
        if not baris:
            return 0, {}, b"", []
        bagean = baris.split(b" ")
        kode = int(bagean[1]) if len(bagean) > 1 and bagean[1].isdigit() else 0
        sirah = {}
        while True:
            l = self.berkas.readline()
            if l in (b"\r\n", b"\n", b""):
                break
            if b":" in l:
                jeneng, nilai = l.decode("utf-8", "replace").split(":", 1)
                sirah[jeneng.strip().lower()] = nilai.strip()
        if cara == "HEAD" or kode in (100, 204, 304):
            return kode, sirah, b"", []
        if sirah.get("transfer-encoding", "").lower() == "chunked":
            isi, potongan = b"", []
            while True:
                ukuran_baris = self.berkas.readline().strip()
                if not ukuran_baris:
                    break
                ukuran = int(ukuran_baris.split(b";")[0], 16)
                if ukuran == 0:
                    # trailer nganti baris kosong
                    while True:
                        l = self.berkas.readline()
                        if l in (b"\r\n", b"\n", b""):
                            break
                    break
                potong = self.berkas.read(ukuran)
                potongan.append(potong)
                isi += potong
                self.berkas.read(2)  # CRLF
            return kode, sirah, isi, potongan
        dawa = int(sirah.get("content-length", 0) or 0)
        return kode, sirah, self.berkas.read(dawa), []

    def njaluk(self, cara="GET", dalan="/", isi=b"", sirah="", versi="HTTP/1.1"):
        self.kirim((f"{cara} {dalan} {versi}\r\nHost: localhost\r\n{sirah}"
                    f"Content-Length: {len(isi)}\r\n\r\n").encode() + isi)
        return self.waca(cara)

    def tutup(self):
        try:
            self.berkas.close()
            self.s.close()
        except OSError:
            pass


def njaluk_cepat(host, port, dalan="/", cara="GET", isi=b"", wektu=10):
    k = Klien(host, port, wektu)
    try:
        return k.njaluk(cara, dalan, isi, sirah="Connection: close\r\n")
    finally:
        k.tutup()


# ---------------------------------------------------------------- server

def anak_pids(pid_induk):
    asil = []
    for jeneng in os.listdir("/proc"):
        if not jeneng.isdigit():
            continue
        try:
            stat = Path(f"/proc/{jeneng}/stat").read_text()
            # comm ing jero kurung bisa ngemot spasi; ppid sawise ") "
            ppid = int(stat[stat.rindex(")") + 2:].split()[1])
        except (OSError, ValueError, IndexError):
            continue
        if ppid == pid_induk:
            asil.append(int(jeneng))
    return sorted(asil)


def cacah_fd(pid_induk):
    gunggung = 0
    for pid in [pid_induk] + anak_pids(pid_induk):
        try:
            gunggung += len(os.listdir(f"/proc/{pid}/fd"))
        except OSError:
            pass
    return gunggung


class Server:
    """Siji proses server uji (induk + worker); mesthi dibersihake."""

    def __init__(self, binari, wadhah, env, host_sambung="127.0.0.1"):
        self.port = port_kosong()
        self.host = host_sambung
        self.log = wadhah / f"log-{self.port}.txt"
        lingkungan = dict(ENV, PORT_UJI=str(self.port), **env)
        metu = open(self.log, "wb")
        self.proses = subprocess.Popen(
            [str(binari)], stdout=metu, stderr=subprocess.STDOUT,
            env=lingkungan, cwd=wadhah, start_new_session=True)
        metu.close()
        tenggat = time.monotonic() + 15
        while time.monotonic() < tenggat:
            if self.proses.poll() is not None:
                raise RuntimeError(f"server mati sadurunge urip: {self.waca_log()}")
            try:
                with socket.create_connection((host_sambung, self.port), timeout=0.3):
                    return
            except OSError:
                time.sleep(0.05)
        self.pateni_kabeh()
        raise RuntimeError(f"server ora urip ing {host_sambung}:{self.port}: "
                           f"{self.waca_log()}")

    def waca_log(self):
        try:
            return self.log.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return ""

    def mandheg(self, wektu=12):
        """SIGTERM menyang induk wae (nguji diterusake menyang worker)."""
        if self.proses.poll() is None:
            self.proses.terminate()
            try:
                self.proses.wait(timeout=wektu)
            except subprocess.TimeoutExpired:
                self.pateni_kabeh()
        return self.proses.returncode, self.waca_log()

    def pateni_kabeh(self):
        if self.proses.poll() is None:
            try:
                os.killpg(self.proses.pid, signal.SIGKILL)
            except OSError:
                self.proses.kill()
            try:
                self.proses.wait(timeout=5)
            except subprocess.TimeoutExpired:
                pass


class Konteks:
    def __init__(self, wadhah, binari, env_dhasar):
        self.w = wadhah
        self.binari = binari
        self.env_dhasar = env_dhasar
        self.server_kabeh = []

    def uripake(self, env=None, host="127.0.0.1"):
        s = Server(self.binari, self.w, dict(self.env_dhasar, **(env or {})), host)
        self.server_kabeh.append(s)
        return s

    def resikake(self):
        for s in self.server_kabeh:
            s.pateni_kabeh()
        self.server_kabeh = []


def kompile(wadhah, jeneng, sumber):
    dalan = wadhah / f"{jeneng}.jowo"
    dalan.write_text(sumber, encoding="utf-8")
    binari = wadhah / jeneng
    r = subprocess.run([str(JOWO), "--backend=asli", str(dalan), "-o", str(binari)],
                       capture_output=True, text=True, env=ENV, timeout=300)
    return binari, r


# ---------------------------------------------------------------- kasus

def kasus_dhasar_ipv4(k):
    s = k.uripake()
    kode, _, isi, _ = njaluk_cepat(s.host, s.port)
    log = s.waca_log()
    priksa("server dasar IPv4 127.0.0.1 mangsuli 200",
           kode == 200 and json.loads(isi) == {"ok": True}, (kode, isi))
    priksa("pangaturan awal kabeh ditampa (baris siyap tanpa false)",
           "siyap true" in log and "false" not in log.splitlines()[0]
           if log.splitlines() else False, log[:500])
    kode_m, _, isi_m, _ = njaluk_cepat(s.host, s.port, "/metrik-dhewe")
    dhewe = json.loads(isi_m)
    priksa("worker baku cacah_worker >= 1 lan siyap",
           kode_m == 200 and dhewe["worker"] >= 1 and dhewe["siyap"] == 1, dhewe)
    s.mandheg()

    s = k.uripake({"SAMBUNGAN_UJI": "10000", "BEBAR_UJI": "10000"})
    kode, _, isi, _ = njaluk_cepat(s.host, s.port)
    log = s.waca_log()
    priksa("atur_sambungan_akeh(10000) ditampa lan server urip "
           "(dudu bukti 10000 sambungan tenan)",
           kode == 200 and "false" not in (log.splitlines() or [""])[0],
           (kode, log[:500]))
    s.mandheg()


def kasus_ipv6(k):
    try:
        with socket.socket(socket.AF_INET6) as coba:
            coba.bind(("::1", 0))
    except OSError as e:
        lewati("server ::1", f"IPv6 loopback ora kasedhiya: {e}")
        return
    s = k.uripake({"ALAMAT_UJI": "::1"}, host="::1")
    kode, _, isi, _ = njaluk_cepat("::1", s.port)
    priksa("server ngrungokake ::1 lan mangsuli liwat IPv6",
           kode == 200 and json.loads(isi) == {"ok": True}, (kode, isi))
    s.mandheg()


def kasus_localhost(k):
    s = k.uripake({"ALAMAT_UJI": "localhost"}, host="localhost")
    kode, _, isi, _ = njaluk_cepat("localhost", s.port)
    priksa("server ngrungokake localhost lan mangsuli",
           kode == 200 and json.loads(isi) == {"ok": True},
           (kode, isi, s.waca_log()[:300]))
    s.mandheg()


def kasus_hostname(k):
    jeneng = socket.gethostname()
    kadhaptar = set()
    try:
        for baris in Path("/etc/hosts").read_text().splitlines():
            bagean = baris.split("#")[0].split()
            kadhaptar.update(bagean[1:])
    except OSError:
        pass
    if jeneng not in kadhaptar:
        lewati("server hostname", f"{jeneng!r} ora ana ing /etc/hosts VM iki")
        return
    s = k.uripake({"ALAMAT_UJI": jeneng}, host=jeneng)
    kode, _, isi, _ = njaluk_cepat(jeneng, s.port)
    priksa(f"server ngrungokake hostname {jeneng} (saka /etc/hosts) lan mangsuli",
           kode == 200 and json.loads(isi) == {"ok": True},
           (kode, isi, s.waca_log()[:300]))
    s.mandheg()


def _lambat_vs_cepat(s):
    asil = {}

    def njaluk_lambat():
        wiwit = time.monotonic()
        asil["lambat"] = njaluk_cepat(s.host, s.port, "/lambat", wektu=15)
        asil["lambat_suwene"] = time.monotonic() - wiwit

    ulir = threading.Thread(target=njaluk_lambat, daemon=True)
    ulir.start()
    time.sleep(0.4)  # handler lambat wis mlaku
    # SO_REUSEPORT mbagi miturut hash: siji panjaluk cepat bisa
    # kebetulan kena worker sibuk. Enem panjaluk cepat bebarengan,
    # sing paling cepat kudu rampung <1 dhetik (worker liyane bebas).
    asil_cepat = []
    def njaluk_cepat_siji():
        wiwit = time.monotonic()
        r = njaluk_cepat(s.host, s.port, "/", wektu=15)
        asil_cepat.append((r, time.monotonic() - wiwit))
    ulir_cepat = [threading.Thread(target=njaluk_cepat_siji, daemon=True)
                  for _ in range(6)]
    for u in ulir_cepat:
        u.start()
    for u in ulir_cepat:
        u.join(timeout=15)
    ulir.join(timeout=15)
    asil_cepat.sort(key=lambda x: x[1])
    return asil_cepat[0][0], asil_cepat[0][1], asil


def kasus_worker_lambat(k):
    s = k.uripake({"WORKER_UJI": "2"})
    cepat, suwene, asil = _lambat_vs_cepat(s)
    priksa("worker=2: panjaluk cepet rampung <1 dhetik nalika handler "
           "lambat (turu 2) isih mlaku",
           cepat[0] == 200 and suwene < 1.0
           and asil.get("lambat", (0,))[0] == 200,
           (cepat[0], round(suwene, 3), asil.get("lambat_suwene"),
            s.waca_log()[:300]))
    s.mandheg()

    # Kontrol kacathet: worker=1 ora dipeksa alon utawa cepet ing kene,
    # angkane mung dicathet kanggo mbandhingake.
    s = k.uripake({"WORKER_UJI": "1"})
    cepat, suwene, asil = _lambat_vs_cepat(s)
    print(f"KONTROL worker=1: panjaluk cepet {suwene:.3f} dhetik, "
          f"lambat {asil.get('lambat_suwene', -1):.3f} dhetik", flush=True)
    priksa("kontrol worker=1: kalorone tetep rampung 200 (wektu kacathet)",
           cepat[0] == 200 and asil.get("lambat", (0,))[0] == 200,
           (cepat[0], round(suwene, 3)))
    s.mandheg()


def kasus_klien_lambat_statis(k):
    s = k.uripake({"WORKER_UJI": "1"})
    # Klien lambat: njaluk berkas statis gedhe, banjur meh ora maca.
    mentah = socket.socket()
    mentah.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 4096)
    mentah.settimeout(10)
    mentah.connect((s.host, s.port))
    mentah.sendall(b"GET /ajeg/gedhe.bin HTTP/1.1\r\nHost: x\r\n"
                   b"Connection: close\r\n\r\n")
    wiwitan = mentah.recv(4096)
    time.sleep(0.5)  # antrean tulis server kebak, klien ora maca maneh
    wiwit = time.monotonic()
    cepat = njaluk_cepat(s.host, s.port, "/", wektu=10)
    suwene = time.monotonic() - wiwit
    mentah.close()
    priksa("klien lambat maca statis gedhe ora nahan klien cepet "
           "(worker=1, cepet <2 dhetik)",
           wiwitan.startswith(b"HTTP/1.1 200") and cepat[0] == 200
           and suwene < 2.0,
           (wiwitan[:40], cepat[0], round(suwene, 3)))
    kode, _, isi, _ = njaluk_cepat(s.host, s.port, "/ajeg/cilik.txt")
    priksa("berkas statis cilik wutuh sawise klien lambat pedhot",
           kode == 200 and isi == b"berkas ajeg\n", (kode, isi))
    s.mandheg()


def kasus_slowloris(k):
    s = k.uripake({"SIRAH_UJI": "2"})
    kli = Klien(s.host, s.port, wektu=10)
    wiwit = time.monotonic()
    wangsulan = b""
    try:
        # Tetes alon nganti 3 dhetik wae: tenggat sirah 2 dhetik kudu
        # wis medhot (mutlak) utawa medhot sawise meneng (idle).
        for bita in b"GET / HTTP/1.1\r\nHost: x\r\n":
            kli.kirim(bytes([bita]))
            time.sleep(0.25)
            if time.monotonic() - wiwit > 3:
                break
    except OSError:
        pass
    try:
        kli.s.settimeout(4)
        while True:
            potong = kli.s.recv(4096)
            if not potong:
                break
            wangsulan += potong
    except OSError:
        pass
    suwene = time.monotonic() - wiwit
    kli.tutup()
    isih = njaluk_cepat(s.host, s.port)[0]
    priksa("slowloris sirah dipedhot tenggat (408 utawa tutup) <7 dhetik, "
           "server isih urip",
           suwene < 7 and isih == 200
           and (b" 408 " in wangsulan or wangsulan == b""),
           (wangsulan[:80], round(suwene, 2), isih))
    s.mandheg()


def kasus_wates_sambungan(k):
    s = k.uripake({"SAMBUNGAN_UJI": "8", "SIRAH_UJI": "30"})
    time.sleep(0.5)  # sambungan priksa siyap kudu wis bebas
    cekel = []
    for _ in range(8):
        kli = Klien(s.host, s.port)
        kli.kirim(b"GET / HTTP/1.1\r\n")  # sirah durung jangkep, nyekel jatah
        cekel.append(kli)
    time.sleep(0.5)
    kode, sirah, _, _ = njaluk_cepat(s.host, s.port)
    for kli in cekel:
        kli.tutup()
    bali = 0
    for _ in range(50):
        bali = njaluk_cepat(s.host, s.port)[0]
        if bali == 200:
            break
        time.sleep(0.1)
    priksa("wates sambungan 8 kebak -> 503 + Retry-After, jatah bali "
           "sawise tutup",
           kode == 503 and sirah.get("retry-after") is not None and bali == 200,
           (kode, sirah, bali))
    s.mandheg()


def kasus_keepalive(k):
    s = k.uripake({"TERUS_UJI": "1000", "MENENG_UJI": "30"})
    kli = Klien(s.host, s.port, wektu=15)
    kode_kabeh = []
    for _ in range(200):
        kode, _, isi, _ = kli.njaluk()
        kode_kabeh.append(kode)
        if kode != 200 or json.loads(isi) != {"ok": True}:
            break
    kli.tutup()
    priksa("keep-alive 200 panjaluk siji soket kabeh 200",
           kode_kabeh == [200] * 200, kode_kabeh[:10])
    s.mandheg()


def kasus_streaming(k):
    s = k.uripake({"WORKER_UJI": "1"})
    kli = Klien(s.host, s.port)
    kode, sirah, isi, potongan = kli.njaluk(dalan="/stream")
    gabung = b"".join(potongan)
    priksa("streaming chunked: urutan potongan bener lan kabeh bali true",
           kode == 200
           and sirah.get("transfer-encoding", "").lower() == "chunked"
           and gabung.startswith(b"siji\nloro\ntelu\n")
           and b"asil:true,true,true,true" in gabung
           and isi == gabung,
           (kode, sirah, potongan))
    kode2, _, isi2, _ = kli.njaluk()  # sambungan sing padha isih resik
    priksa("sawise streaming rampung keep-alive isih bisa dienggo",
           kode2 == 200 and json.loads(isi2) == {"ok": True}, (kode2, isi2))
    kli.tutup()

    kli = Klien(s.host, s.port)
    kode, sirah, isi, potongan = kli.njaluk(dalan="/stream-galat")
    gabung = b"".join(potongan)
    kode2, _, _, _ = kli.njaluk()
    kli.tutup()
    # a=kirim sadurunge miwiti (salah), b=miwiti (bener),
    # c=miwiti kapindho (salah), d=kirim (bener). Sawise rampung,
    # kirim/rampung maneh ora oleh ngrusak sambungan (kode2 200).
    priksa("streaming galat urutan bali salah, sambungan tetep resik",
           kode == 200 and b"isi\n" in gabung
           and b"durung" not in gabung and b"kliwat" not in gabung
           and b"asil:false,true,false,true" in gabung and kode2 == 200,
           (kode, potongan, kode2, s.waca_log()[-300:]))

    kli = Klien(s.host, s.port)
    kode, sirah, isi, _ = kli.njaluk(cara="HEAD", dalan="/stream-kepala")
    kode2, _, isi2, _ = kli.njaluk()
    kli.tutup()
    priksa("streaming HEAD tanpa awak, sambungan tetep resik",
           kode == 200 and isi == b"" and kode2 == 200
           and json.loads(isi2) == {"ok": True},
           (kode, sirah, isi, kode2))
    s.mandheg()


def kasus_unggahan(k):
    s = k.uripake({"WATES_UNGGAHAN_UJI": str(6 * 1024 * 1024)})
    gedhe = bytes((i * 37 + 11) % 256 for i in range(4 * 1024 * 1024))
    kli = Klien(s.host, s.port, wektu=30)
    kode, _, isi, _ = kli.njaluk("POST", "/unggah", gedhe)
    kode2, _, _, _ = kli.njaluk()
    kli.tutup()
    tujuan = Path(k.env_dhasar["TUJUAN_UJI"])
    priksa("unggahan 4 MiB mili wutuh persis (hash padha), sambungan terus",
           kode == 201 and json.loads(isi)["ukuran"] == len(gedhe)
           and json.loads(isi)["berkas"] == 1
           and tujuan.is_file()
           and hashlib.sha256(tujuan.read_bytes()).digest()
           == hashlib.sha256(gedhe).digest()
           and kode2 == 200,
           (kode, isi, kode2))
    s.mandheg()


def kasus_mandheg_rapi(k):
    s = k.uripake({"WORKER_UJI": "2", "MANDHEG_UJI": "10"})
    asil = {}

    def njaluk_lambat():
        try:
            asil["asil"] = njaluk_cepat(s.host, s.port, "/lambat", wektu=15)
        except OSError as e:
            asil["galat"] = repr(e)

    ulir = threading.Thread(target=njaluk_lambat, daemon=True)
    ulir.start()
    time.sleep(0.4)
    s.proses.send_signal(signal.SIGTERM)
    time.sleep(0.3)
    # Sambungan anyar ora oleh dilayani: worker sing nganggur
    # langsung nolak, worker sing pangolahe mblokir bisa nampa
    # handshake menyang backlog dhisik banjur nolak sawise
    # pangolah rampung (wates jujur v0.21.0, dudu dilayani 200).
    ditolak = False
    try:
        soket_anyar = socket.create_connection((s.host, s.port), timeout=1)
        soket_anyar.settimeout(6)
        soket_anyar.sendall(b"GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n")
        data_anyar = soket_anyar.recv(4096)
        ditolak = b" 200 " not in data_anyar
        soket_anyar.close()
    except OSError:
        ditolak = True
    ulir.join(timeout=15)
    try:
        kode_metu = s.proses.wait(timeout=12)
    except subprocess.TimeoutExpired:
        kode_metu = None
        s.pateni_kabeh()
    priksa("SIGTERM draining worker=2: panjaluk lambat rampung 200, "
           "sambungan anyar ora dilayani, proses metu 0",
           asil.get("asil", (0,))[0] == 200
           and json.loads(asil["asil"][2]) == {"rampung": True}
           and ditolak and kode_metu == 0
           and "mandheg rapi rampung" in s.waca_log(),
           (asil, ditolak, kode_metu, s.waca_log()[-300:]))


def kasus_metrik_health(k):
    s = k.uripake({"WORKER_UJI": "2"})
    for _ in range(4):
        njaluk_cepat(s.host, s.port)
    kode, _, isi, _ = njaluk_cepat(s.host, s.port, "/sehat")
    kahanan = json.loads(isi)
    kode2, _, isi2, _ = njaluk_cepat(s.host, s.port, "/metrik")
    metrik = json.loads(isi2)
    kode3, _, isi3, _ = njaluk_cepat(s.host, s.port, "/metrik-dhewe")
    dhewe = json.loads(isi3)
    # Metrik per worker (RENCANA): cacah ora dipeksa persis, wujude iya.
    priksa("health sehat/siyap lan metrik JSON + cacah_worker=2",
           kode == 200 and kahanan.get("sehat") is True
           and kahanan.get("siyap") is True
           and kode2 == 200 and metrik.get("panjaluk", 0) >= 1
           and isinstance(metrik.get("saben_kode"), dict)
           and "sambungan_aktif" in metrik
           and kode3 == 200 and dhewe.get("worker") == 2
           and dhewe.get("siyap") == 1,
           (kahanan, metrik, dhewe))
    s.mandheg()


def kasus_fuzz(k):
    s = k.uripake({"SIRAH_UJI": "3"})
    kasus = [
        ("sirah raksasa", b"GET / HTTP/1.1\r\nHost: x\r\nX-Gedhe: "
         + b"a" * 65536 + b"\r\n\r\n"),
        ("cara aneh", b"FOOAN / HTTP/1.1\r\nHost: x\r\n\r\n"),
        ("Content-Length bentrok",
         b"POST /kirim HTTP/1.1\r\nHost: x\r\nContent-Length: 3\r\n"
         b"Content-Length: 4\r\n\r\nabc"),
        ("Content-Length + chunked",
         b"POST /kirim HTTP/1.1\r\nHost: x\r\nContent-Length: 3\r\n"
         b"Transfer-Encoding: chunked\r\n\r\nabc"),
        ("chunk rusak",
         b"POST /kirim HTTP/1.1\r\nHost: x\r\n"
         b"Transfer-Encoding: chunked\r\n\r\nzz\r\n"),
        ("chunk ukuran raksasa",
         b"POST /kirim HTTP/1.1\r\nHost: x\r\n"
         b"Transfer-Encoding: chunked\r\n\r\nfffffffff\r\n"),
        ("versi aneh", b"GET / HTTP/9.9\r\nHost: x\r\n\r\n"),
        ("bita acak", bytes(range(256)) * 2),
        ("sirah tanpa titik loro", b"GET / HTTP/1.1\r\nHost: x\r\nRusak\r\n\r\n"),
    ]
    asil = []
    for jeneng, mentah in kasus:
        kode = 0
        try:
            karo = socket.create_connection((s.host, s.port), timeout=3)
            try:
                karo.sendall(mentah)
            except OSError:
                pass
            karo.settimeout(3)
            data = b""
            try:
                while b"\r\n" not in data and len(data) < 4096:
                    potong = karo.recv(4096)
                    if not potong:
                        break
                    data += potong
            except OSError:
                pass
            bagean = data.split(b" ")
            if len(bagean) > 1 and bagean[1].isdigit():
                kode = int(bagean[1])
            karo.close()
        except OSError:
            kode = -1
        asil.append((jeneng, kode))
    isih = njaluk_cepat(s.host, s.port)[0]
    priksa("fuzz masukan rusak: saben kasus ditolak/ditutup "
           "(dudu 200), server tetep urip",
           all(kode != 200 for _, kode in asil) and isih == 200
           and s.proses.poll() is None,
           (asil, isih))
    s.mandheg()


def kasus_fd(k):
    s = k.uripake({"WORKER_UJI": "1"})
    for _ in range(20):
        njaluk_cepat(s.host, s.port)
    time.sleep(0.7)
    sadurunge = cacah_fd(s.proses.pid)
    for _ in range(200):
        njaluk_cepat(s.host, s.port)
    time.sleep(1.0)
    sawise = cacah_fd(s.proses.pid)
    print(f"FD server (induk+worker): sadurunge {sadurunge}, "
          f"sawise 200 sambungan {sawise}", flush=True)
    priksa("fd ora bocor sawise 200 sambungan tutup (toleransi +4)",
           sawise <= sadurunge + 4, (sadurunge, sawise))
    s.mandheg()


def kasus_worker_dipateni(k):
    s = k.uripake({"WORKER_UJI": "2"})
    time.sleep(0.5)
    anak = anak_pids(s.proses.pid)
    if len(anak) < 2:
        priksa("worker=2 nduwe 2 proses anak kanggo dipateni siji",
               False, (anak, s.waca_log()[:300]))
        s.mandheg()
        return
    os.kill(anak[0], signal.SIGKILL)
    nglayani = False
    tenggat = time.monotonic() + 8
    while time.monotonic() < tenggat:
        try:
            if njaluk_cepat(s.host, s.port, wektu=3)[0] == 200:
                nglayani = True
                break
        except OSError:
            time.sleep(0.2)
    diganti = False
    tenggat = time.monotonic() + 8
    while time.monotonic() < tenggat:
        saiki = anak_pids(s.proses.pid)
        if len(saiki) >= 2 and anak[0] not in saiki:
            diganti = True
            break
        time.sleep(0.2)
    isih = njaluk_cepat(s.host, s.port)[0] if nglayani else 0
    priksa("worker dipateni SIGKILL: induk tetep nglayani lan worker diganti",
           nglayani and diganti and isih == 200
           and s.proses.poll() is None,
           (anak, anak_pids(s.proses.pid), nglayani, diganti, isih,
            s.waca_log()[-300:]))
    s.mandheg()


KASUS = [
    ("dasar IPv4 + wates 10000 ditampa", kasus_dhasar_ipv4, 30),
    ("alamat ::1", kasus_ipv6, 30),
    ("alamat localhost", kasus_localhost, 30),
    ("alamat hostname", kasus_hostname, 30),
    ("worker lambat vs cepet", kasus_worker_lambat, 40),
    ("klien lambat statis gedhe", kasus_klien_lambat_statis, 40),
    ("slowloris sirah", kasus_slowloris, 30),
    ("wates sambungan 8 -> 503", kasus_wates_sambungan, 30),
    ("keep-alive 200", kasus_keepalive, 40),
    ("streaming chunked", kasus_streaming, 30),
    ("unggahan mili 4 MiB", kasus_unggahan, 60),
    ("mandheg rapi SIGTERM draining", kasus_mandheg_rapi, 40),
    ("metrik/health", kasus_metrik_health, 30),
    ("fuzz masukan rusak", kasus_fuzz, 60),
    ("fd ora bocor", kasus_fd, 90),
    ("worker dipateni diganti", kasus_worker_dipateni, 40),
]


def main():
    if not JOWO.is_file():
        print(f"jowo ora ana: {JOWO}")
        return 2
    print(f"Kompiler: {JOWO} (bukti loopback VM, dudu HP/internet)")
    sementara = Path(tempfile.mkdtemp(prefix="server-publik-e2e-"))
    konteks = None
    try:
        # pustaka/ ing sandhinge binari uji (symlink saka repo), saliyane
        # JOWO_PUSTAKA sing wis disetel ing ENV.
        try:
            (sementara / "pustaka").symlink_to(OYOD / "pustaka")
        except OSError:
            pass
        binari, r = kompile(sementara, "server", SERVER)
        priksa("server uji dikompile backend asli", r.returncode == 0,
              r.stdout + r.stderr)
        kli, r_kli = kompile(sementara, "kli", KLI)
        priksa("program pangaturan dikompile backend asli",
              r_kli.returncode == 0, r_kli.stdout + r_kli.stderr)
        if r.returncode != 0 or r_kli.returncode != 0:
            print("Kompile gagal: kasus server ora dilakokake "
                  "(API v0.21.0 durung ana ing kompiler iki?)")
            return 1

        r = subprocess.run([str(kli)], capture_output=True, text=True,
                           env=ENV, timeout=30)
        weton = r.stdout + r.stderr
        baris = {l.split()[0]: l for l in weton.splitlines() if l.split()}
        priksa("atur_worker: 65 ditolak, 2/1 persis, 0 = cacah inti >=1",
               baris.get("worker-rusak", "").endswith("false")
               and baris.get("worker-loro", "").endswith("true 2")
               and baris.get("worker-siji", "").endswith("true 1")
               and "worker-nol true " in weton
               and int(baris["worker-nol"].split()[-1]) >= 1,
               weton)
        priksa("atur_sambungan_akeh: 10000 lan 1 ditampa, 10001 lan 0 ditolak",
               baris.get("sambungan") == "sambungan true false false true",
               weton)
        priksa("atur_wates_tulis(5) ditampa (nilai 0 kacathet wae)",
               baris.get("wates-tulis", "").startswith("wates-tulis true"),
               weton)

        ajeg = sementara / "ajeg"
        ajeg.mkdir()
        (ajeg / "cilik.txt").write_text("berkas ajeg\n")
        pola = bytes((i * 31 + 7) % 256 for i in range(1024 * 1024))
        with open(ajeg / "gedhe.bin", "wb") as f:
            for _ in range(32):
                f.write(pola)
        env_dhasar = {"AJEG_UJI": str(ajeg),
                      "UNGGAHAN_UJI": str(sementara / "sauntara"),
                      "TUJUAN_UJI": str(sementara / "asil-unggahan.bin")}
        konteks = Konteks(sementara, binari, env_dhasar)

        for jeneng, fungsi, wates in KASUS:
            ulir = threading.Thread(target=_lakokake_kasus,
                                    args=(konteks, jeneng, fungsi),
                                    daemon=True)
            ulir.start()
            ulir.join(timeout=wates)
            if ulir.is_alive():
                priksa(f"kasus {jeneng} rampung ing {wates} dhetik", False,
                       "timeout; server dipateni kanggo mbukak soket")
                konteks.resikake()
                ulir.join(timeout=10)
            konteks.resikake()

        print()
        if GAGAL:
            print(f"GAGAL {len(GAGAL)}/{CACAH}: {GAGAL}")
            if LEWATI:
                print(f"Dilewati {len(LEWATI)}: {LEWATI}")
            return 1
        print(f"KABEH LULUS {CACAH}/{CACAH}"
              + (f", dilewati {len(LEWATI)}: {LEWATI}" if LEWATI else ""))
        return 0
    finally:
        if konteks is not None:
            konteks.resikake()
        shutil.rmtree(sementara, ignore_errors=True)


def _lakokake_kasus(konteks, jeneng, fungsi):
    try:
        fungsi(konteks)
    except Exception as e:
        priksa(f"kasus {jeneng} ora ambruk", False, repr(e))
    finally:
        konteks.resikake()


if __name__ == "__main__":
    sys.exit(main())
