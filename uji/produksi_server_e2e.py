#!/usr/bin/env python3
"""E2E server kuwat lan operasional v0.23.0 ing 127.0.0.1 tenan.

Sing dibuktekake nyata nganggo soket mentah: terus-sambung HTTP/1.1
(akeh panjaluk siji soket, pipelining, Connection: close, HTTP/1.0,
wates panjaluk saben sambungan, wektu meneng, HEAD tanpa isi, berkas
ajeg, 500 banjur terus), panjaluk rusak lan smuggling ditolak lan
sambungane ditutup, unggahan 4 MiB mili menyang berkas sauntara wutuh
persis (Content-Length, chunked, 100-continue), kelewat wates 413
lan berkas sauntara resik, wates sambungan 503, wates laju ing
sambungan terus 429, slowloris dipedhot tenggat sirah, mandheg rapi
SIGTERM ing tengah panjaluk alon lan SIGINT mawa sambungan meneng,
cathetan JSON tanpa pitakon/kuki/Authorization, tandha panjaluk,
kahanan/metrik, pangaturan sakubeng sing dipriksa, pangaturan server
rusak ditolak, fuzz pangurai liwat soket, terus-sambung TLS yen
pustaka layanan ana, lan beban ewonan panjaluk loopback mawa angka
persis mesin iki (dudu klaim HP).

Jalankan: python3 uji/produksi_server_e2e.py [jalur-jowo]
"""
import hashlib
import json
import os
import random
import shutil
import signal
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))
for _k in ("JOWO_DALAN", "JOWO_PUSTAKA", "JOWO_TANPA_CACHE",
           "WOJO_DALAN", "WOJO_PUSTAKA", "WOJO_TANPA_CACHE"):
    ENV.pop(_k, None)
GAGAL, CACAH = [], 0
RAHASIA = "tandha-rahasia-uji-9f3c"


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def port_kosong():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


SERVER = '''nganggo web
nganggo sistem

fungsi angka(jeneng: &tulisan, baku: utuh) -> utuh:
    cocogake sistem.sakubeng_utuh_aman(jeneng, baku, 0, 100000000):
        Kasil(n): mbalekake n
        Kliru(e): mbalekake baku

fungsi omah(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{\\"tandha\\":\\"" + web.http_tandha_panjaluk(p) + "\\",\\"dalan\\":\\"" + web.http_jalur(p) + "\\"}")

fungsi wujud_isi(p: &panjaluk) -> tulisan:
    iki berkas = 0
    yen web.http_unggahan_ana(p):
        berkas = 1
    mbalekake "{\\"ukuran\\":" + dadi_tulisan(web.http_ukuran_isi(p)) + ",\\"berkas\\":" + dadi_tulisan(berkas) + ",\\"isi_dawa\\":" + dadi_tulisan(dawa(web.http_isi(p))) + "}"

fungsi kirim_isi(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, wujud_isi(p))

fungsi unggah(klien: sambungan, p: panjaluk):
    cocogake web.http_unggahan_simpen(p, sakubeng("TUJUAN_UJI")):
        Kasil(dalan): web.rute_json(klien, 201, wujud_isi(p))
        Kliru(e): web.rute_galat_json(klien, 500, e)

fungsi busak_unggahan(klien: sambungan, p: panjaluk):
    iki ana = 0
    yen web.http_unggahan_dalan(p) != "":
        ana = 1
    iki busak = 0
    yen web.http_unggahan_busak(p):
        busak = 1
    web.rute_json(klien, 200, "{\\"dalan_ana\\":" + dadi_tulisan(ana) + ",\\"busak\\":" + dadi_tulisan(busak) + "}")

fungsi lambat(klien: sambungan, p: panjaluk):
    turu(1.5)
    web.rute_json(klien, 200, "{\\"rampung\\":true}")

fungsi panik(klien: sambungan, p: panjaluk):
    iki d: dhaptar<utuh> = []
    iki x = d[7]
    web.rute_pesen_json(klien, 200, dadi_tulisan(x))

fungsi metrik_dhewe(klien: sambungan, p: panjaluk):
    iki siyap = 0
    yen web.http_siyap():
        siyap = 1
    web.rute_json(klien, 200, "{\\"panjaluk\\":" + dadi_tulisan(web.http_metrik_panjaluk()) + ",\\"kode200\\":" + dadi_tulisan(web.http_metrik_kode(200)) + ",\\"aktif\\":" + dadi_tulisan(web.http_metrik_sambungan_aktif()) + ",\\"siyap\\":" + dadi_tulisan(siyap) + ",\\"rata_ana\\":" + dadi_tulisan(dadi_utuh(web.http_metrik_rata_milidhetik() * 1000.0)) + ",\\"paling_suwe_ana\\":" + dadi_tulisan(dadi_utuh(web.http_metrik_paling_suwe_milidhetik() * 1000.0)) + "}")

iki a = web.http_atur_sambungan_akeh(angka("SAMBUNGAN_UJI", 64))
iki b = web.http_atur_terus_sambung(angka("TERUS_UJI", 100), angka("MENENG_UJI", 5))
iki c = web.http_atur_wates_wektu(angka("SIRAH_UJI", 10), angka("ISI_UJI", 30))
iki d = web.http_atur_mandheg_rapi(angka("MANDHEG_UJI", 10))
iki e = web.rute_atur_wates(angka("BEBAR_UJI", 16), angka("LAJU_UJI", 100000))
yen sakubeng("RUPA_UJI") != "":
    iki _r = web.http_atur_rupa_cathetan(sakubeng("RUPA_UJI"))
yen angka("WATES_UNGGAHAN_UJI", 0) > 0:
    iki _u = web.http_atur_unggahan(sakubeng("UNGGAHAN_UJI"), angka("WATES_UNGGAHAN_UJI", 0))
yen angka("CATHETAN_UJI", 1) == 0:
    iki _c = web.rute_atur_cathetan(salah)
iki f = web.rute_jupuk("/", omah)
iki g = web.rute_kirim("/kirim", kirim_isi)
iki h = web.rute_kirim("/unggah", unggah)
iki i = web.rute_jupuk("/lambat", lambat)
iki j = web.rute_jupuk("/panik", panik)
iki k = web.rute_jupuk("/metrik-dhewe", metrik_dhewe)
iki l = web.rute_dalan_kahanan("/sehat")
iki m = web.rute_dalan_metrik("/metrik")
iki o = web.rute_kirim("/busak", busak_unggahan)
iki n = web.rute_ajeg("/ajeg", sakubeng("AJEG_UJI"))
nulis "siyap", a, b, c, d, e, f, g, h, i, j, k, l, m, n
web.rute_mlaku("127.0.0.1", angka("PORT_UJI", 18950))
nulis "mandheg rapi rampung"
'''

KLI = '''nganggo web
nganggo sistem

fungsi utuh_saka(jeneng: &tulisan) -> tulisan:
    cocogake sistem.sakubeng_utuh_aman(jeneng, 8080, 1, 65535):
        Kasil(n): mbalekake dadi_tulisan(n)
        Kliru(e): mbalekake "kliru:" + e

fungsi tulisan_saka(jeneng: &tulisan) -> tulisan:
    cocogake sistem.sakubeng_tulisan_aman(jeneng, "baku"):
        Kasil(n): mbalekake n
        Kliru(e): mbalekake "kliru:" + e

fungsi bolean_saka(jeneng: &tulisan) -> tulisan:
    cocogake sistem.sakubeng_bolean_aman(jeneng, salah):
        Kasil(n): mbalekake dadi_tulisan(n)
        Kliru(e): mbalekake "kliru:" + e

nulis "utuh", utuh_saka("PORT_UJI")
nulis "tulisan", tulisan_saka("ALAMAT_UJI")
nulis "bolean", bolean_saka("URIP_UJI")
nulis "jeneng-rusak", utuh_saka("1rusak")
nulis "pangaturan-rusak", web.http_atur_sambungan_akeh(0), web.http_atur_sambungan_akeh(10001), web.http_atur_terus_sambung(0, 5), web.http_atur_terus_sambung(100, 0), web.http_atur_wates_wektu(0, 30), web.http_atur_mandheg_rapi(301), web.http_atur_unggahan("", 100), web.http_atur_unggahan("/tmp", 0), web.http_atur_rupa_cathetan("xml")
nulis "pangaturan-bener", web.http_atur_sambungan_akeh(10000), web.http_atur_terus_sambung(1, 1), web.http_atur_wates_wektu(1, 3600), web.http_atur_mandheg_rapi(0), web.http_atur_rupa_cathetan("json"), web.http_atur_rupa_cathetan("tulisan"), web.http_pateni_unggahan()
'''

TLS = '''nganggo layanan

fungsi nangani(klien: sambungan, p: panjaluk):
    kirim_tulisan(klien, 200, "tls terus\\n")

iki w = atur_wates_sambungan(16, 100000)
layanan.layani_https_alamat("127.0.0.1", sakubeng_utuh("PORT_UJI", 18951), sakubeng("SERT_UJI"), sakubeng("KUNCI_UJI"), nangani)
nulis "tls mandheg rapi"
'''


class Server:
    def __init__(self, binari, wadhah, env=None):
        self.port = port_kosong()
        self.log = wadhah / f"log-{self.port}.txt"
        lingkungan = dict(ENV, PORT_UJI=str(self.port), **(env or {}))
        with open(self.log, "w") as metu:
            self.proses = subprocess.Popen([str(binari)], stdout=metu,
                                           stderr=subprocess.STDOUT, env=lingkungan)
        for _ in range(200):
            try:
                with socket.create_connection(("127.0.0.1", self.port), timeout=0.2):
                    return
            except OSError:
                if self.proses.poll() is not None:
                    break
                time.sleep(0.05)
        raise RuntimeError(f"server ora urip: {self.waca_log()}")

    def waca_log(self):
        return self.log.read_text(encoding="utf-8", errors="replace")

    def mandheg(self):
        if self.proses.poll() is None:
            self.proses.terminate()
            try:
                self.proses.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proses.kill()
                self.proses.wait()
        return self.waca_log()


class Sambungan:
    """Klien HTTP mentah sing maca Content-Length, dudu nganti tutup."""

    def __init__(self, port, konteks=None, wates=10):
        self.s = socket.create_connection(("127.0.0.1", port), timeout=wates)
        if konteks is not None:
            self.s = konteks.wrap_socket(self.s, server_hostname="localhost")
        self.berkas = self.s.makefile("rb")

    def kirim(self, mentah):
        self.s.sendall(mentah)

    def waca(self, cara="GET"):
        baris = self.berkas.readline()
        if not baris:
            return 0, {}, b""
        kode = int(baris.split(b" ")[1])
        sirah = {}
        while True:
            l = self.berkas.readline()
            if l in (b"\r\n", b"\n", b""):
                break
            jeneng, nilai = l.decode("utf-8", "replace").split(":", 1)
            sirah[jeneng.lower()] = nilai.strip()
        if cara == "HEAD" or kode in (100, 204, 304):
            return kode, sirah, b""
        return kode, sirah, self.berkas.read(int(sirah.get("content-length", 0)))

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


def kompile(wadhah, jeneng, sumber):
    dalan = wadhah / f"{jeneng}.jowo"
    dalan.write_text(sumber, encoding="utf-8")
    binari = wadhah / jeneng
    r = subprocess.run([str(JOWO), str(dalan), "-o", str(binari)],
                       capture_output=True, text=True, env=ENV, timeout=300)
    return binari, r


def main():
    sementara = Path(tempfile.mkdtemp(prefix="produksi-server-e2e-"))
    server_kabeh = []
    try:
        binari, r = kompile(sementara, "server", SERVER)
        priksa("server uji dikompile", r.returncode == 0, r.stdout + r.stderr)
        if r.returncode != 0:
            return 1
        ajeg = sementara / "ajeg"
        ajeg.mkdir()
        (ajeg / "halo.txt").write_text("berkas ajeg\n")
        unggahan = sementara / "sauntara"
        tujuan = sementara / "asil" / "unggahan.bin"
        dhasar = {"AJEG_UJI": str(ajeg), "UNGGAHAN_UJI": str(unggahan),
                  "TUJUAN_UJI": str(tujuan)}

        def uripake(env=None):
            s = Server(binari, sementara, dict(dhasar, **(env or {})))
            server_kabeh.append(s)
            return s

        # ------------------------------------------------ terus-sambung
        s = uripake({"WATES_UNGGAHAN_UJI": str(6 * 1024 * 1024), "RUPA_UJI": "json"})
        k = Sambungan(s.port)
        asil = [k.njaluk() for _ in range(20)]
        tandha = [h.get("x-request-id", "") for _, h, _ in asil]
        priksa("terus-sambung 20 panjaluk siji soket, tandha unik lan padha isi",
               all(kode == 200 and h.get("connection") == "keep-alive"
                   and h.get("keep-alive") == "timeout=5"
                   and json.loads(isi)["tandha"] == h["x-request-id"]
                   for kode, h, isi in asil)
               and len(set(tandha)) == 20 and all(t.startswith("jowo-") for t in tandha),
               tandha[:3])
        k.kirim(b"GET / HTTP/1.1\r\nHost: x\r\n\r\n" * 3)
        pipa = [k.waca() for _ in range(3)]
        priksa("pipelining telu panjaluk siji kiriman",
               [x[0] for x in pipa] == [200, 200, 200], pipa)
        kode, sirah, _ = k.njaluk("HEAD")
        kode2, _, _ = k.njaluk()
        priksa("HEAD 405 tanpa isi, sambungan tetep resik",
               kode == 405 and kode2 == 200, (kode, kode2))
        kode, _, isi = k.njaluk(dalan="/ajeg/halo.txt")
        kode2, _, _ = k.njaluk()
        priksa("berkas ajeg banjur panjaluk maneh siji soket",
               kode == 200 and isi == b"berkas ajeg\n" and kode2 == 200, (kode, isi, kode2))
        kode, _, _ = k.njaluk(dalan="/panik")
        kode2, _, _ = k.njaluk()
        priksa("500 panik banjur sambungan tetep bisa dienggo",
               kode == 500 and kode2 == 200, (kode, kode2))
        kode, sirah, _ = k.njaluk(sirah="Connection: close\r\n")
        priksa("Connection: close diajeni lan sokete tutup",
               kode == 200 and sirah.get("connection") == "close"
               and k.berkas.read() == b"", sirah)
        k.tutup()

        k = Sambungan(s.port)
        kode, sirah, _ = k.njaluk(versi="HTTP/1.0")
        priksa("HTTP/1.0 baku tutup",
               kode == 200 and sirah.get("connection") == "close"
               and k.berkas.read() == b"", sirah)
        k.tutup()
        k = Sambungan(s.port)
        kode, sirah, _ = k.njaluk(versi="HTTP/1.0", sirah="Connection: keep-alive\r\n")
        kode2, _, _ = k.njaluk(versi="HTTP/1.0")
        priksa("HTTP/1.0 terus mung yen dijaluk cetha",
               kode == 200 and sirah.get("connection") == "keep-alive" and kode2 == 200,
               (kode, sirah, kode2))
        k.tutup()

        rusak = [
            b"GET / HTTP/1.1\nHost: x\n\n",
            b"POST /kirim HTTP/1.1\r\nHost: x\r\nContent-Length: 3\r\n"
            b"Transfer-Encoding: chunked\r\n\r\nabc",
            b"POST /kirim HTTP/1.1\r\nHost: x\r\nContent-Length: 3\r\n"
            b"Content-Length: 4\r\n\r\nabc",
            b"GET / HTTP/9.9\r\nHost: x\r\n\r\n",
            b"\x00\x01\x02\r\n\r\n",
        ]
        kode_rusak = []
        for mentah in rusak:
            k = Sambungan(s.port)
            k.kirim(mentah)
            kode, sirah, _ = k.waca()
            kode_rusak.append((kode, sirah.get("connection"), k.berkas.read()))
            k.tutup()
        k = Sambungan(s.port)
        k.kirim(b"GET / HTTP/1.1\r\nHost: x\r\n\r\nGET / HTTP/1.1\nHost: x\n\n")
        apik, ala = k.waca(), k.waca()
        priksa("panjaluk rusak/smuggling 400 lan ditutup, pipelining rusak ora nerus",
               all(x == (400, "close", b"") for x in kode_rusak)
               and apik[0] == 200 and ala[0] == 400 and k.berkas.read() == b"",
               (kode_rusak, apik[0], ala[0]))
        k.tutup()

        # ------------------------------------------------ unggahan
        isi_cilik = b"x" * 1000
        k = Sambungan(s.port)
        kode, _, isi = k.njaluk("POST", "/kirim", isi_cilik)
        priksa("isi cilik tetep ing memori",
               kode == 200 and json.loads(isi) == {"ukuran": 1000, "berkas": 0,
                                                   "isi_dawa": 1000}, isi)
        k.tutup()

        gedhe = bytes((i * 37 + 11) % 256 for i in range(4 * 1024 * 1024))
        k = Sambungan(s.port, wates=30)
        kode, _, isi = k.njaluk("POST", "/unggah", gedhe)
        kode2, _, _ = k.njaluk()
        priksa("unggahan 4 MiB mili, wutuh persis, sauntara resik, sambungan terus",
               kode == 201 and json.loads(isi)["ukuran"] == len(gedhe)
               and json.loads(isi)["berkas"] == 1 and json.loads(isi)["isi_dawa"] == 0
               and tujuan.is_file()
               and hashlib.sha256(tujuan.read_bytes()).digest()
               == hashlib.sha256(gedhe).digest()
               and list(unggahan.iterdir()) == [] and kode2 == 200,
               (kode, isi, list(unggahan.iterdir()) if unggahan.exists() else None))
        k.tutup()

        k = Sambungan(s.port, wates=30)
        k.kirim(b"POST /kirim HTTP/1.1\r\nHost: x\r\nTransfer-Encoding: chunked\r\n\r\n")
        for wiwit in range(0, 2 * 1024 * 1024, 256 * 1024):
            potong = gedhe[wiwit:wiwit + 256 * 1024]
            k.kirim(f"{len(potong):x}\r\n".encode() + potong + b"\r\n")
        k.kirim(b"0\r\n\r\n")
        kode, _, isi = k.waca("POST")
        time.sleep(0.2)
        priksa("chunked 2 MiB menyang berkas, ora disimpen = dibusak server",
               kode == 200 and json.loads(isi)["ukuran"] == 2 * 1024 * 1024
               and json.loads(isi)["berkas"] == 1 and list(unggahan.iterdir()) == [],
               (kode, isi))
        k.tutup()

        k = Sambungan(s.port, wates=30)
        k.kirim(f"POST /kirim HTTP/1.1\r\nHost: x\r\nContent-Length: {2*1024*1024}\r\n"
                "Expect: 100-continue\r\n\r\n".encode())
        kode100, _, _ = k.waca("POST")
        k.kirim(gedhe[:2 * 1024 * 1024])
        kode, _, isi = k.waca("POST")
        priksa("100-continue kanggo unggahan gedhe",
               kode100 == 100 and kode == 200
               and json.loads(isi)["ukuran"] == 2 * 1024 * 1024, (kode100, kode, isi))
        k.tutup()

        k = Sambungan(s.port)
        k.kirim(f"POST /kirim HTTP/1.1\r\nHost: x\r\n"
                f"Content-Length: {6*1024*1024+1}\r\n\r\n".encode())
        kode, _, _ = k.waca("POST")
        k.tutup()
        k = Sambungan(s.port, wates=30)
        k.kirim(b"POST /kirim HTTP/1.1\r\nHost: x\r\nTransfer-Encoding: chunked\r\n\r\n")
        potong = gedhe[:2 * 1024 * 1024]
        k.kirim(f"{len(potong):x}\r\n".encode() + potong + b"\r\n")
        k.kirim(f"{5*1024*1024:x}\r\n".encode())
        kode_chunked, _, _ = k.waca("POST")
        k.tutup()
        time.sleep(0.2)
        priksa("kelewat wates unggahan 413 (dawa lan chunked), sauntara resik",
               kode == 413 and kode_chunked == 413 and list(unggahan.iterdir()) == [],
               (kode, kode_chunked, list(unggahan.iterdir())))

        k = Sambungan(s.port, wates=30)
        kode, _, isi = k.njaluk("POST", "/busak", gedhe[:2 * 1024 * 1024])
        k.tutup()
        priksa("unggahan_dalan ana lan unggahan_busak mbusak sauntara",
               kode == 200 and json.loads(isi) == {"dalan_ana": 1, "busak": 1}
               and list(unggahan.iterdir()) == [], (kode, isi))

        # --------------------------------------- cathetan, kahanan, metrik
        k = Sambungan(s.port)
        k.njaluk(dalan=f"/?tandha={RAHASIA}",
                 sirah=f"Cookie: sesi={RAHASIA}\r\nAuthorization: Bearer {RAHASIA}\r\n"
                       f"X-Request-Id: {RAHASIA}\r\n")
        kode, _, isi = k.njaluk(dalan="/sehat")
        kahanan = json.loads(isi)
        kode2, _, isi2 = k.njaluk(dalan="/metrik")
        metrik = json.loads(isi2)
        kode3, _, isi3 = k.njaluk(dalan="/metrik-dhewe")
        dhewe = json.loads(isi3)
        k.tutup()
        priksa("kahanan sehat/siyap lan metrik JSON + API dhewe",
               kode == 200 and kahanan["sehat"] is True and kahanan["siyap"] is True
               and kode2 == 200 and metrik["panjaluk"] >= 40
               and metrik["saben_kode"].get("200", 0) >= 30
               and metrik["saben_kode"].get("413") == 2
               and metrik["sambungan_aktif"] >= 1
               and metrik["paling_suwe_milidhetik"] >= metrik["rata_milidhetik"] > 0
               and kode3 == 200 and dhewe["siyap"] == 1 and dhewe["aktif"] >= 1
               and dhewe["kode200"] >= 30 and dhewe["paling_suwe_ana"] > 0,
               (kahanan, metrik, dhewe))
        time.sleep(0.2)
        log = s.waca_log()
        baris_json = [json.loads(x) for x in log.splitlines() if x.startswith("{")]
        priksa("cathetan JSON tanpa pitakon/kuki/Authorization/tandha klien",
               len(baris_json) >= 40 and RAHASIA not in log
               and all(set(x) == {"wektu_unix_milidhetik", "tandha_panjaluk", "cara",
                                  "dalan", "kode", "suwene_milidhetik", "bita_isi"}
                       for x in baris_json)
               and any(x["dalan"] == "/unggah" and x["bita_isi"] == 4 * 1024 * 1024
                       for x in baris_json),
               baris_json[:2])
        s.mandheg()

        # ------------------------------- wates panjaluk, meneng, slowloris
        s = uripake({"TERUS_UJI": "3", "MENENG_UJI": "1", "SIRAH_UJI": "2", "ISI_UJI": "2"})
        k = Sambungan(s.port)
        asil = [k.njaluk() for _ in range(3)]
        priksa("wates panjaluk saben sambungan: katelu close",
               [h.get("connection") for _, h, _ in asil]
               == ["keep-alive", "keep-alive", "close"] and k.berkas.read() == b"",
               asil)
        k.tutup()
        k = Sambungan(s.port)
        k.njaluk()
        wiwit = time.monotonic()
        k.s.settimeout(6)
        sisa = k.berkas.read()
        suwene = time.monotonic() - wiwit
        priksa("wektu meneng 1 dhetik nutup sambungan",
               sisa == b"" and suwene < 4, suwene)
        k.tutup()
        k = Sambungan(s.port, wates=8)
        wiwit = time.monotonic()
        wangsulan = b""
        try:
            for bita in b"GET / HTTP/1.1\r\nHost: x\r\n":
                k.kirim(bytes([bita]))
                time.sleep(0.3)
                if time.monotonic() - wiwit > 6:
                    break
        except OSError:
            pass
        try:
            k.s.settimeout(3)
            while True:
                potong = k.s.recv(4096)
                if not potong:
                    break
                wangsulan += potong
        except OSError:
            pass
        suwene = time.monotonic() - wiwit
        k2 = Sambungan(s.port)
        isih = k2.njaluk()[0]
        k2.tutup()
        priksa("slowloris dipedhot tenggat sirah 408, server isih urip",
               b" 408 " in wangsulan and suwene < 7 and isih == 200,
               (wangsulan[:80], suwene, isih))
        k.tutup()
        k = Sambungan(s.port, wates=8)
        k.kirim(b"POST /kirim HTTP/1.1\r\nHost: x\r\nContent-Length: 100\r\n\r\n"
                + b"x" * 10)
        wiwit = time.monotonic()
        kode, _, _ = k.waca("POST")
        priksa("isi sing ora jangkep dipedhot tenggat isi 408",
               kode == 408 and time.monotonic() - wiwit < 6, kode)
        k.tutup()
        s.mandheg()

        # Sambungan ndhuwur baku 64 tenan, dudu mung pangaturan ditampa.
        s = uripake({"SAMBUNGAN_UJI": "128", "BEBAR_UJI": "128"})
        cekel = []
        for _ in range(70):
            k = Sambungan(s.port)
            k.kirim(b"GET / HTTP/1.1\r\n")
            cekel.append(k)
        time.sleep(0.3)
        k = Sambungan(s.port)
        kode = k.njaluk(sirah="Connection: close\r\n")[0]
        k.tutup()
        for k in cekel:
            k.tutup()
        priksa("70 sambungan bebarengan mawa wates 128, panjaluk isih dilayani",
               kode == 200, kode)
        s.mandheg()

        # ------------------------------------------ wates sambungan lan laju
        s = uripake({"SAMBUNGAN_UJI": "2"})
        time.sleep(0.3)
        cekel = []
        for _ in range(2):
            k = Sambungan(s.port)
            k.kirim(b"GET / HTTP/1.1\r\n")
            cekel.append(k)
        time.sleep(0.3)
        k = Sambungan(s.port)
        kode, sirah, _ = k.njaluk()
        k.tutup()
        cekel[0].tutup()
        bali = 0
        for _ in range(50):
            k = Sambungan(s.port)
            bali = k.njaluk(sirah="Connection: close\r\n")[0]
            k.tutup()
            if bali == 200:
                break
            time.sleep(0.1)
        priksa("server kebak 503 + Retry-After, jatah bali sawise tutup",
               kode == 503 and sirah.get("retry-after") == "1" and bali == 200,
               (kode, sirah, bali))
        cekel[1].tutup()
        # Unggahan ora diuripake ing server iki.
        k = Sambungan(s.port)
        k.kirim(b"POST /kirim HTTP/1.1\r\nHost: x\r\nContent-Length: 2097152\r\n\r\n")
        priksa("tanpa atur_unggahan isi > 1 MiB tetep 413", k.waca("POST")[0] == 413)
        k.tutup()
        s.mandheg()

        s = uripake({"LAJU_UJI": "5"})
        k = Sambungan(s.port)
        kode_kabeh = []
        for _ in range(8):
            kode, sirah, _ = k.njaluk()
            kode_kabeh.append(kode)
            if kode == 429:
                break
        priksa("wates laju saben alamat uga ngitung sambungan terus",
               kode_kabeh[-1] == 429 and kode_kabeh.count(200) >= 2
               and sirah.get("retry-after") is not None, kode_kabeh)
        k.tutup()
        s.mandheg()

        # --------------------------------------------------- mandheg rapi
        s = uripake({"MANDHEG_UJI": "10"})
        asil_lambat = {}

        def njaluk_lambat():
            k = Sambungan(s.port, wates=15)
            asil_lambat["asil"] = k.njaluk(dalan="/lambat")
            k.tutup()

        ulir = threading.Thread(target=njaluk_lambat)
        ulir.start()
        time.sleep(0.4)
        s.proses.send_signal(signal.SIGTERM)
        time.sleep(0.3)
        ditolak = False
        try:
            socket.create_connection(("127.0.0.1", s.port), timeout=1).close()
        except OSError:
            ditolak = True
        ulir.join(timeout=10)
        kode_metu = s.proses.wait(timeout=10)
        priksa("SIGTERM: panjaluk alon rampung, anyar ditolak, metu 0",
               asil_lambat.get("asil", (0,))[0] == 200
               and json.loads(asil_lambat["asil"][2]) == {"rampung": True}
               and ditolak and kode_metu == 0
               and "mandheg rapi rampung" in s.waca_log(),
               (asil_lambat, ditolak, kode_metu))

        s = uripake({"MANDHEG_UJI": "10", "MENENG_UJI": "60"})
        k = Sambungan(s.port)
        k.njaluk()
        wiwit = time.monotonic()
        s.proses.send_signal(signal.SIGINT)
        kode_metu = s.proses.wait(timeout=10)
        suwene = time.monotonic() - wiwit
        priksa("SIGINT mawa sambungan meneng: metu 0 tanpa ngenteni meneng",
               kode_metu == 0 and suwene < 6, (kode_metu, suwene))
        k.tutup()

        # ------------------------------------------- sakubeng lan pangaturan
        kli, r = kompile(sementara, "kli", KLI)
        priksa("program sakubeng dikompile", r.returncode == 0, r.stdout + r.stderr)

        def lakokake_kli(env):
            r = subprocess.run([str(kli)], capture_output=True, text=True,
                               env=dict(ENV, **env), timeout=30)
            return r.stdout + r.stderr

        baku = lakokake_kli({})
        bener = lakokake_kli({"PORT_UJI": "9090", "ALAMAT_UJI": "127.0.0.1",
                              "URIP_UJI": "bener"})
        rusak = lakokake_kli({"PORT_UJI": RAHASIA, "ALAMAT_UJI": "",
                              "URIP_UJI": "mbokmenawa"})
        njaba = lakokake_kli({"PORT_UJI": "70000"})
        priksa("sakubeng aman: baku, bener, rusak Kliru tanpa mbocorake nilai",
               "utuh 8080" in baku and "tulisan baku" in baku
               and "bolean false" in baku and "utuh 9090" in bener
               and "tulisan 127.0.0.1" in bener and "bolean true" in bener
               and rusak.count("kliru:") >= 3 and RAHASIA not in rusak
               and "ing njaba rentang" in njaba and "jeneng-rusak kliru:" in baku,
               (baku, bener, rusak, njaba))
        priksa("pangaturan server rusak ditolak, sing bener ditampa",
               "pangaturan-rusak false false false false false false false false false" in baku
               and "pangaturan-bener true true true true true true true" in baku,
               baku)

        # ------------------------------------------------------------ fuzz
        s = uripake({"SIRAH_UJI": "3", "BEBAR_UJI": "64"})
        acak = random.Random(20261215)
        kasus = [bytes(acak.randrange(256) for _ in range(acak.randrange(1, 600)))
                 for _ in range(160)]
        kasus += [
            b"POST /kirim HTTP/1.1\r\nHost: x\r\nContent-Length: 99999999999999999999\r\n\r\n",
            b"POST /kirim HTTP/1.1\r\nHost: x\r\nTransfer-Encoding: chunked\r\n\r\nzz\r\n",
            b"POST /kirim HTTP/1.1\r\nHost: x\r\nTransfer-Encoding: chunked\r\n\r\n5\r\nab",
            b"GET /" + b"a" * 30000 + b" HTTP/1.1\r\nHost: x\r\n\r\n",
            b"GET / HTTP/1.1\r\n" + b"X-A: b\r\n" * 200 + b"Host: x\r\n\r\n",
            b"GET /%zz HTTP/1.1\r\nHost: x\r\n\r\n",
            b"GET / HTTP/1.1\r\nHost: x\r\nContent-Length: -5\r\n\r\n",
            b"\r\n\r\n\r\n",
        ]
        for mentah in kasus:
            try:
                karo = socket.create_connection(("127.0.0.1", s.port), timeout=3)
                karo.sendall(mentah)
                karo.shutdown(socket.SHUT_WR)
                karo.settimeout(3)
                while karo.recv(4096):
                    pass
                karo.close()
            except OSError:
                pass
        k = Sambungan(s.port)
        kode = k.njaluk()[0]
        k.tutup()
        priksa(f"fuzz pangurai {len(kasus)} kasus soket, server ora mati",
               kode == 200 and s.proses.poll() is None, kode)
        s.mandheg()

        # ------------------------------------------------------------- TLS
        pustaka = subprocess.run(["ldconfig", "-p"], capture_output=True, text=True).stdout
        if shutil.which("openssl") and all(x in pustaka for x in
                                           ("libssl.so.3", "libsqlite3.so.0",
                                            "libargon2.so.1")):
            sert, kunci = sementara / "sert.pem", sementara / "kunci.pem"
            subprocess.run(
                ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
                 "-keyout", str(kunci), "-out", str(sert), "-days", "1",
                 "-subj", "/CN=localhost",
                 "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"],
                check=True, capture_output=True)
            binari_tls, r = kompile(sementara, "tls", TLS)
            if r.returncode == 0:
                s = Server(binari_tls, sementara,
                           {"SERT_UJI": str(sert), "KUNCI_UJI": str(kunci)})
                server_kabeh.append(s)
                konteks = ssl.create_default_context(cafile=str(sert))
                k = Sambungan(s.port, konteks=konteks)
                asil = [k.njaluk() for _ in range(3)]
                k.tutup()
                s.proses.send_signal(signal.SIGTERM)
                kode_metu = s.proses.wait(timeout=10)
                priksa("TLS terus-sambung telu panjaluk lan mandheg rapi",
                       [x[0] for x in asil] == [200, 200, 200]
                       and all(x[2] == b"tls terus\n" for x in asil)
                       and kode_metu == 0, (asil, kode_metu))
            else:
                priksa("TLS dikompile", False, r.stdout + r.stderr)
        else:
            print("LEWATI TLS: openssl/pustaka layanan ora ana")

        # ----------------------------------------------------------- beban
        s = uripake({"TERUS_UJI": "10000", "CATHETAN_UJI": "0", "BEBAR_UJI": "64"})
        ulir_cacah, saben = 8, 500
        galat = []
        rampung = [0] * ulir_cacah

        def beban(indeks):
            try:
                k = Sambungan(s.port, wates=30)
                for _ in range(saben):
                    kode, _, isi = k.njaluk()
                    if kode != 200 or b'"tandha"' not in isi:
                        galat.append((indeks, kode, isi[:60]))
                        break
                    rampung[indeks] += 1
                k.tutup()
            except OSError as e:
                galat.append((indeks, str(e)))

        ulir_kabeh = [threading.Thread(target=beban, args=(i,))
                      for i in range(ulir_cacah)]
        wiwit = time.monotonic()
        for u in ulir_kabeh:
            u.start()
        for u in ulir_kabeh:
            u.join(timeout=180)
        suwene = time.monotonic() - wiwit
        gunggung = sum(rampung)
        print(f"BEBAN VM: {gunggung} panjaluk, {ulir_cacah} sambungan terus, "
              f"{suwene:.3f} dhetik, {gunggung / suwene:.1f} panjaluk/dhetik, "
              f"galat {len(galat)}")
        k = Sambungan(s.port)
        metrik = json.loads(k.njaluk(dalan="/metrik")[2])
        k.tutup()
        priksa("beban 4000 panjaluk loopback tanpa galat, metrik cocog",
               gunggung == ulir_cacah * saben and not galat
               and metrik["panjaluk"] >= gunggung
               and metrik["saben_kode"].get("200", 0) >= gunggung,
               (gunggung, galat[:3], metrik))
        s.mandheg()

        print()
        if GAGAL:
            print(f"GAGAL {len(GAGAL)}/{CACAH}: {GAGAL}")
            return 1
        print(f"KABEH LULUS {CACAH}/{CACAH}")
        return 0
    finally:
        for s in server_kabeh:
            if s.proses.poll() is None:
                s.proses.kill()
        shutil.rmtree(sementara, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
