#!/usr/bin/env python3
"""E2E server publik lanjutan Jowo v0.22.0 slice A ing loopback VM.

Sing dibuktekake nyata: HTTP/2 h2c prior-knowledge (curl
--http2-prior-knowledge) GET/POST/streaming/dua stream paralel ing
port sing padha karo HTTP/1.1, frame rusak ora njatuhake worker,
berkas ajeg ETag 304/Range 206/416/If-Range/pra-kompresi .gz,
CORS preflight + wangsulan tenanan, CSP nonce saben panjaluk, HSTS
(mung skema https, kalebu liwat proxy tepercaya), proxy tepercaya
X-Forwarded-For/-Proto lan sing ora tepercaya diabaikan,
Prometheus, readiness gumantung, request-id mlebu tervalidasi,
log berkas, lan atur_http2c(salah) nolak h2c nanging h1 tetep.

Bukti mung loopback VM: dudu HP, dudu internet publik, dudu h2
ALPN TLS (iku slice B). Saben kasus nduwe timeout; anak mesthi
dibersihake.

Jalankan: python3 uji/server_publik_lanjutan_e2e.py [jalur-jowo]
"""
import gzip
import http.client
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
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


SERVER = r'''
nganggo web

fungsi info(klien: sambungan, p: panjaluk):
    iki _s = web.rute_sirah(klien, "X-Uji-Sirah", "siji")
    web.rute_json(klien, 200, "{\"protokol\":\"" + web.http_protokol(p) + "\",\"alamat\":\"" + web.http_alamat_klien(p) + "\",\"skema\":\"" + web.http_skema(p) + "\",\"tandha\":\"" + web.http_tandha_panjaluk(p) + "\",\"cara\":\"" + web.http_cara(p) + "\",\"isi\":\"" + web.http_json_lolos(web.http_isi(p)) + "\",\"nonce\":\"" + web.rute_nonce_csp(p) + "\"}")

fungsi stream(klien: sambungan, p: panjaluk):
    iki a = web.http_miwiti_wangsulan(klien, 200, "text/plain")
    iki b = web.http_kirim_potongan(klien, "siji\n")
    iki c = web.http_kirim_potongan(klien, "loro\n")
    iki d = web.http_rampung_wangsulan(klien)
    yen ora (a lan b lan c lan d):
        nulis "stream gagal", a, b, c, d

fungsi lambat(klien: sambungan, p: panjaluk):
    turu(0.3)
    web.rute_json(klien, 200, "{\"lambat\":true,\"protokol\":\"" + web.http_protokol(p) + "\"}")

fungsi priksa_bener() -> bolean:
    mbalekake bener

fungsi priksa_salah() -> bolean:
    mbalekake salah

iki a = web.http_atur_http2(bener)
iki b = bener
yen sakubeng("H2C_UJI") == "0":
    b = web.http_atur_http2c(salah)
liyane:
    b = web.http_atur_http2c(bener)
iki c = bener
yen sakubeng("PROXY_UJI") == "1":
    c = web.http_atur_proxy_tepercaya(["127.0.0.0/8"])
iki d = web.http_atur_wates_panjaluk(1048576, 16384)
iki e = web.rute_atur_cors(["https://contoh.id"], "GET, POST", "X-Uji, Content-Type", 600, bener)
iki f = web.rute_atur_csp("default-src 'self'; script-src 'nonce-{nonce}'")
iki g = web.rute_atur_hsts(31536000)
iki h = bener
yen sakubeng("LOG_UJI") != "":
    h = web.http_atur_cathetan_berkas(sakubeng("LOG_UJI"), 1048576, 2)
iki _cathet = web.rute_atur_cathetan(salah)
iki i = web.rute_jupuk("/info", info)
iki j = web.rute_kirim("/info", info)
iki k = web.rute_jupuk("/stream", stream)
iki l = web.rute_jupuk("/lambat", lambat)
iki m = web.rute_dalan_siyap("/siyap", priksa_bener)
iki n = web.rute_dalan_siyap("/ora-siyap", priksa_salah)
iki o = web.rute_dalan_metrik_prometheus("/metrik-prom")
iki q = web.rute_ajeg("/ajeg", sakubeng("AJEG_UJI"))
iki r = web.rute_ajeg_atur("/ajeg", 86400, bener)
nulis "siyap", a, b, c, d, e, f, g, h, i, j, k, l, m, n, o, q, r
web.rute_mlaku("127.0.0.1", 18951)
nulis "mandheg rapi rampung"
'''

# Port tetep ing sumber diganti port kosong saben server liwat teks.
KLI = r'''
nganggo web

fungsi priksa_bener() -> bolean:
    mbalekake bener

nulis "http2", web.http_atur_http2(bener), web.http_atur_http2(salah), web.http_atur_http2(bener)
nulis "http2c", web.http_atur_http2c(salah), web.http_atur_http2c(bener)
nulis "proxy", web.http_atur_proxy_tepercaya(["127.0.0.0/8", "::1/128"]), web.http_atur_proxy_tepercaya(["dudu-cidr"]), web.http_atur_proxy_tepercaya(["10.0.0.0/99"])
nulis "wates", web.http_atur_wates_panjaluk(1048576, 16384), web.http_atur_wates_panjaluk(10, 16384), web.http_atur_wates_panjaluk(1048576, 99999999)
nulis "cors", web.rute_atur_cors(["https://contoh.id"], "GET", "X-Uji", 60, salah), web.rute_atur_cors(["contoh.id"], "GET", "X-Uji", 60, salah), web.rute_atur_cors(["https://contoh.id/dalan"], "GET", "X-Uji", 60, salah)
nulis "hsts", web.rute_atur_hsts(31536000), web.rute_atur_hsts(999999999)
nulis "ajeg-atur", web.rute_ajeg_atur("/ajeg", 60, bener), web.rute_ajeg_atur("ajeg", 60, bener)
nulis "siyap", web.rute_dalan_siyap("/siyap", priksa_bener), web.rute_dalan_siyap("/siyap", priksa_bener)
nulis "prom", web.rute_dalan_metrik_prometheus("/metrik-prom")
nulis "metrik-ana", dawa(web.http_metrik_prometheus()) > 0
'''


class Server:
    def __init__(self, binari, wadhah, env):
        self.port = port_kosong()
        self.log = wadhah / f"log-{self.port}.txt"
        lingkungan = dict(ENV, **env)
        metu = open(self.log, "wb")
        self.proses = subprocess.Popen(
            [str(binari)], stdout=metu, stderr=subprocess.STDOUT,
            env=lingkungan, cwd=wadhah, start_new_session=True)
        metu.close()
        tenggat = time.monotonic() + 15
        while time.monotonic() < tenggat:
            if self.proses.poll() is not None:
                raise RuntimeError(f"server mati: {self.waca_log()}")
            try:
                with socket.create_connection(("127.0.0.1", self.port), timeout=0.3):
                    return
            except OSError:
                time.sleep(0.05)
        self.pateni()
        raise RuntimeError(f"server ora urip: {self.waca_log()}")

    def waca_log(self):
        try:
            return self.log.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return ""

    def mandheg(self):
        if self.proses.poll() is None:
            self.proses.terminate()
            try:
                self.proses.wait(timeout=12)
            except subprocess.TimeoutExpired:
                self.pateni()
        return self.proses.returncode, self.waca_log()

    def pateni(self):
        if self.proses.poll() is None:
            try:
                os.killpg(self.proses.pid, signal.SIGKILL)
            except OSError:
                self.proses.kill()
            try:
                self.proses.wait(timeout=5)
            except subprocess.TimeoutExpired:
                pass


def kompile(wadhah, jeneng, sumber):
    dalan = wadhah / f"{jeneng}.jowo"
    dalan.write_text(sumber, encoding="utf-8")
    binari = wadhah / jeneng
    r = subprocess.run([str(JOWO), "--backend=asli", str(dalan), "-o", str(binari)],
                       capture_output=True, text=True, env=ENV, timeout=300)
    return binari, r


def h1(port, cara, dalan, isi=None, sirah=None):
    k = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        k.request(cara, dalan, body=isi, headers=sirah or {})
        w = k.getresponse()
        awak = w.read()
        return w.status, {j.lower(): n for j, n in w.getheaders()}, awak
    finally:
        k.close()


def curl_h2c(port, dalan, cara="GET", isi=None, sirah=None):
    prentah = ["curl", "-sS", "--http2-prior-knowledge", "--max-time", "10",
               "-i", "-X", cara]
    for j, n in (sirah or {}).items():
        prentah += ["-H", f"{j}: {n}"]
    if isi is not None:
        prentah += ["--data-binary", isi]
    prentah.append(f"http://127.0.0.1:{port}{dalan}")
    r = subprocess.run(prentah, capture_output=True, timeout=20)
    mentah = r.stdout
    pisah = mentah.find(b"\r\n\r\n")
    if pisah < 0:
        return r.returncode, 0, {}, mentah, r.stderr.decode("utf-8", "replace")
    sirah_mentah = mentah[:pisah].decode("utf-8", "replace")
    baris = sirah_mentah.split("\r\n")
    kode = int(baris[0].split()[1]) if len(baris[0].split()) > 1 else 0
    sirah_d = {}
    for l in baris[1:]:
        if ":" in l:
            j, n = l.split(":", 1)
            sirah_d[j.strip().lower()] = n.strip()
    return r.returncode, kode, sirah_d, mentah[pisah + 4:], r.stderr.decode("utf-8", "replace")


def utama():
    curl = shutil.which("curl")
    priksa("curl kasedhiya", curl is not None)
    if curl:
        v = subprocess.run([curl, "--version"], capture_output=True, text=True)
        priksa("curl ndhukung nghttp2", "nghttp2" in v.stdout, v.stdout[:200])
    with tempfile.TemporaryDirectory(prefix="jowo-lanjutan-") as tmp:
        w = Path(tmp)
        ajeg = w / "ajeg"
        ajeg.mkdir()
        isi_ajeg = b"0123456789ABCDEFGHIJ" * 4  # 80 bita
        (ajeg / "berkas.txt").write_bytes(isi_ajeg)
        gz = gzip.compress(isi_ajeg, mtime=0)
        (ajeg / "berkas.txt.gz").write_bytes(gz)
        log_berkas = w / "server.log"

        # Server dikompile sepisan; port diganti ing sumber saben
        # instans amarga rute_mlaku port-e tetep ing kode.
        server_kabeh = []

        def uripake(env):
            port = port_kosong()
            sumber = SERVER.replace("18951", str(port))
            binari, r = kompile(w, f"server{port}", sumber)
            if r.returncode != 0:
                raise RuntimeError(f"kompile server gagal: {r.stdout} {r.stderr}")
            s = Server.__new__(Server)
            s.port = port
            s.log = w / f"log-{port}.txt"
            metu = open(s.log, "wb")
            s.proses = subprocess.Popen(
                [str(binari)], stdout=metu, stderr=subprocess.STDOUT,
                env=dict(ENV, AJEG_UJI=str(ajeg), LOG_UJI=str(log_berkas), **env),
                cwd=w, start_new_session=True)
            metu.close()
            tenggat = time.monotonic() + 15
            while time.monotonic() < tenggat:
                if s.proses.poll() is not None:
                    raise RuntimeError(f"server mati: {s.waca_log()}")
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=0.3):
                        break
                except OSError:
                    time.sleep(0.05)
            else:
                s.pateni()
                raise RuntimeError(f"server ora urip: {s.waca_log()}")
            server_kabeh.append(s)
            return s

        try:
            kli, r_kli = kompile(w, "kli", KLI)
            priksa("program pangaturan v0.22.0 dikompile backend asli",
                   r_kli.returncode == 0, r_kli.stdout + r_kli.stderr)
            if r_kli.returncode != 0:
                # Kompile server bakal gagal sebab sing padha
                # (tuladha whitelist/loader slice D/E durung
                # mendarat): laporkan resik, aja traceback.
                print(f"\n{CACAH - len(GAGAL)}/{CACAH} lolos")
                print("GAGAL:", ", ".join(GAGAL))
                return 1
            if r_kli.returncode == 0:
                r = subprocess.run([str(kli)], capture_output=True, text=True,
                                   env=ENV, timeout=30)
                metu = r.stdout
                for baris in ("http2 true true true", "http2c true true",
                              "proxy true false false", "wates true false false",
                              "cors true false false", "hsts true false",
                              "ajeg-atur true false", "siyap true false",
                              "prom true", "metrik-ana true"):
                    priksa(f"pangaturan: {baris}", baris in metu, metu)

            s = uripake({"PROXY_UJI": "1"})
            log = s.waca_log()
            priksa("pangaturan server kabeh ditampa (siyap tanpa false)",
                   "siyap true" in log and "false" not in (log.splitlines() or [""])[0],
                   log[:500])

            # --- HTTP/1.1 lan h2c ing port sing padha
            kode, sirah, awak = h1(s.port, "GET", "/info")
            info = json.loads(awak)
            priksa("h1 GET 200 protokol http/1.1",
                   kode == 200 and info["protokol"] == "http/1.1"
                   and info["skema"] == "http" and info["alamat"] == "127.0.0.1",
                   (kode, info))
            priksa("rute_sirah tambahan tekan klien",
                   sirah.get("x-uji-sirah") == "siji", sirah)
            priksa("HSTS ora dikirim ing http polos",
                   "strict-transport-security" not in sirah, sirah)

            if curl:
                rc, kode, sirah2, awak, galat = curl_h2c(s.port, "/info")
                info2 = json.loads(awak) if awak else {}
                priksa("curl h2c prior-knowledge GET 200 protokol h2c",
                       rc == 0 and kode == 200 and info2.get("protokol") == "h2c",
                       (rc, kode, awak, galat))
                priksa("h2c sirah wangsulan (x-request-id, CSP nonce)",
                       bool(sirah2.get("x-request-id"))
                       and info2.get("nonce", "") != ""
                       and f"'nonce-{info2.get('nonce')}'" in sirah2.get("content-security-policy", ""),
                       sirah2)
                rc, kode, _, awak, galat = curl_h2c(
                    s.port, "/info", cara="POST", isi="halo-h2c",
                    sirah={"Content-Type": "text/plain"})
                info3 = json.loads(awak) if awak else {}
                priksa("curl h2c POST awak tekan sing nangani",
                       rc == 0 and kode == 200 and info3.get("cara") == "POST"
                       and info3.get("isi") == "halo-h2c"
                       and info3.get("protokol") == "h2c",
                       (rc, kode, awak, galat))
                rc, kode, _, awak, galat = curl_h2c(s.port, "/stream")
                priksa("curl h2c streaming potongan urut",
                       rc == 0 and kode == 200 and awak == b"siji\nloro\n",
                       (rc, kode, awak, galat))
                # Dua stream paralel: curl --parallel nganggo siji
                # sambungan h2c kanggo loro URL ing inang sing padha.
                f1, f2 = w / "par1.txt", w / "par2.txt"
                r = subprocess.run(
                    [curl, "-sS", "-v", "--parallel",
                     "--http2-prior-knowledge", "--max-time", "10",
                     "-o", str(f1), f"http://127.0.0.1:{s.port}/lambat",
                     "-o", str(f2), f"http://127.0.0.1:{s.port}/info"],
                    capture_output=True, text=True, timeout=30)
                awak1 = f1.read_bytes() if f1.exists() else b""
                awak2 = f2.read_bytes() if f2.exists() else b""
                priksa("curl h2c paralel loro stream rampung 200",
                       r.returncode == 0 and b'"lambat":true' in awak1
                       and b'"protokol":"h2c"' in awak2,
                       (r.returncode, awak1, awak2, r.stderr[-1000:]))
                sambungan = r.stderr.count("Connected to")
                priksa("curl h2c paralel siji sambungan (multiplex)",
                       sambungan == 1 or "Reusing existing connection" in r.stderr,
                       f"Connected to x{sambungan}: {r.stderr[-1000:]}")

            if curl:
                # Regresi: stream/berkas (DATA tertunda) bola-bali
                # ing sambungan anyar ora oleh njatuhake worker
                # (use-after-free stream ing tengah handler).
                urut_ok = True
                rincian_urut = []
                for dalan_urut in ("/stream", "/stream", "/ajeg/berkas.txt",
                                   "/ajeg/berkas.txt", "/info"):
                    rc, kode, _, awak, galat = curl_h2c(s.port, dalan_urut)
                    rincian_urut.append((dalan_urut, rc, kode))
                    urut_ok = urut_ok and rc == 0 and kode == 200
                priksa("h2c stream/ajeg bola-bali sambungan anyar tetep 200",
                       urut_ok, rincian_urut)

            # --- Frame rusak ora njatuhake worker
            preface = b"PRI * HTTP/2.0\r\n\r\nSM\r\n\r\n"
            rusak = [
                preface + b"\x00\x00\x00\xff\x00\x00\x00\x00\x01",  # jinis ora dikenal
                preface + b"\x00\x00\x00\x04\x00\x00\x00\x00\x01",  # SETTINGS ing stream 1
                preface + b"\x00\x00\x04\x01\x05\x00\x00\x00\x01\xff\xff\xff\xff",  # HPACK rusak
                preface + b"\x00\x10\x00\x00\x00\x00\x00\x00\x01" + b"x" * 10,  # DATA kegedhen/truncated
                preface[:10],  # preface truncated banjur tutup
                b"\x00\x01\x02\x03garbagegarbage",
            ]
            for i, data in enumerate(rusak):
                try:
                    with socket.create_connection(("127.0.0.1", s.port), timeout=5) as sok:
                        sok.sendall(data)
                        sok.shutdown(socket.SHUT_WR)
                        sok.settimeout(2)
                        try:
                            while sok.recv(4096):
                                pass
                        except OSError:
                            pass
                except OSError:
                    pass
                kode, _, awak = h1(s.port, "GET", "/info")
                priksa(f"frame rusak #{i + 1}: server tetep mangsuli h1 200",
                       kode == 200 and json.loads(awak)["protokol"] == "http/1.1",
                       (kode, awak))
            if curl:
                rc, kode, _, awak, galat = curl_h2c(s.port, "/info")
                priksa("sawise frame rusak curl h2c tetep 200",
                       rc == 0 and kode == 200, (rc, kode, awak, galat))

            # --- Berkas ajeg: ETag/Range/If-Range/.gz
            kode, sirah, awak = h1(s.port, "GET", "/ajeg/berkas.txt")
            etag = sirah.get("etag", "")
            owah = sirah.get("last-modified", "")
            priksa("ajeg GET 200 ETag lemah + Last-Modified + immutable",
                   kode == 200 and awak == isi_ajeg and etag.startswith('W/"')
                   and bool(owah) and "max-age=86400" in sirah.get("cache-control", "")
                   and "immutable" in sirah.get("cache-control", "")
                   and sirah.get("accept-ranges") == "bytes",
                   (kode, sirah))
            kode, sirah304, awak = h1(s.port, "GET", "/ajeg/berkas.txt",
                                      sirah={"If-None-Match": etag})
            priksa("ajeg If-None-Match cocog -> 304 tanpa awak",
                   kode == 304 and awak == b"" and sirah304.get("etag") == etag,
                   (kode, sirah304, awak))
            kode, _, awak = h1(s.port, "GET", "/ajeg/berkas.txt",
                               sirah={"If-None-Match": 'W/"ora-cocog"'})
            priksa("ajeg If-None-Match ora cocog -> 200 wutuh",
                   kode == 200 and awak == isi_ajeg, (kode, awak))
            kode, _, awak = h1(s.port, "GET", "/ajeg/berkas.txt",
                               sirah={"If-Modified-Since": owah})
            priksa("ajeg If-Modified-Since -> 304", kode == 304 and awak == b"",
                   (kode, awak))
            kode, sirah206, awak = h1(s.port, "GET", "/ajeg/berkas.txt",
                                      sirah={"Range": "bytes=2-5"})
            priksa("ajeg Range 2-5 -> 206 + Content-Range",
                   kode == 206 and awak == isi_ajeg[2:6]
                   and sirah206.get("content-range") == f"bytes 2-5/{len(isi_ajeg)}",
                   (kode, sirah206, awak))
            kode, sirah416, _ = h1(s.port, "GET", "/ajeg/berkas.txt",
                                   sirah={"Range": "bytes=9999-"})
            priksa("ajeg Range ngluwihi -> 416 + Content-Range */ukuran",
                   kode == 416
                   and sirah416.get("content-range") == f"bytes */{len(isi_ajeg)}",
                   (kode, sirah416))
            kode, _, awak = h1(s.port, "GET", "/ajeg/berkas.txt",
                               sirah={"Range": "bytes=0-3", "If-Range": owah})
            priksa("ajeg If-Range tanggal cocog -> 206",
                   kode == 206 and awak == isi_ajeg[:4], (kode, awak))
            kode, _, awak = h1(s.port, "GET", "/ajeg/berkas.txt",
                               sirah={"Range": "bytes=0-3",
                                      "If-Range": "Wed, 01 Jan 2020 00:00:00 GMT"})
            priksa("ajeg If-Range basi -> Range diabaikan 200 wutuh",
                   kode == 200 and awak == isi_ajeg, (kode, awak))
            kode, sirah_gz, awak = h1(s.port, "GET", "/ajeg/berkas.txt",
                                      sirah={"Accept-Encoding": "gzip"})
            priksa("ajeg pra-kompresi .gz dikirim apa anane",
                   kode == 200 and awak == gz
                   and sirah_gz.get("content-encoding") == "gzip"
                   and "accept-encoding" in sirah_gz.get("vary", "").lower(),
                   (kode, sirah_gz, len(awak), len(gz)))
            kode, sirah_id, awak = h1(s.port, "GET", "/ajeg/berkas.txt",
                                      sirah={"Accept-Encoding": "identity"})
            priksa("ajeg tanpa Accept-Encoding gzip -> identitas",
                   kode == 200 and awak == isi_ajeg
                   and "content-encoding" not in sirah_id,
                   (kode, sirah_id))

            # --- CORS
            kode, sirah, awak = h1(s.port, "OPTIONS", "/info", sirah={
                "Origin": "https://contoh.id",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "X-Uji"})
            priksa("CORS preflight 204 sirah lengkap",
                   kode == 204 and awak == b""
                   and sirah.get("access-control-allow-origin") == "https://contoh.id"
                   and "POST" in sirah.get("access-control-allow-methods", "")
                   and "X-Uji" in sirah.get("access-control-allow-headers", "")
                   and sirah.get("access-control-max-age") == "600"
                   and sirah.get("access-control-allow-credentials") == "true",
                   (kode, sirah))
            kode, sirah, _ = h1(s.port, "GET", "/info",
                                sirah={"Origin": "https://contoh.id"})
            priksa("CORS wangsulan tenanan ACAO + kredensial",
                   kode == 200
                   and sirah.get("access-control-allow-origin") == "https://contoh.id"
                   and sirah.get("access-control-allow-credentials") == "true",
                   (kode, sirah))
            kode, sirah, _ = h1(s.port, "GET", "/info",
                                sirah={"Origin": "https://ala.id"})
            priksa("CORS asal ora kadhaptar tanpa ACAO",
                   kode == 200 and "access-control-allow-origin" not in sirah,
                   (kode, sirah))

            # --- CSP nonce
            kode, sirah, awak = h1(s.port, "GET", "/info")
            nonce1 = json.loads(awak)["nonce"]
            kode, sirah_b, awak = h1(s.port, "GET", "/info")
            nonce2 = json.loads(awak)["nonce"]
            priksa("CSP nonce ing sirah padha karo rute_nonce_csp(p)",
                   len(nonce1) >= 16
                   and f"'nonce-{nonce1}'" in sirah.get("content-security-policy", ""),
                   (nonce1, sirah.get("content-security-policy")))
            priksa("CSP nonce ganti saben panjaluk",
                   nonce1 != nonce2 and len(nonce2) >= 16, (nonce1, nonce2))

            # --- Proxy tepercaya + HSTS liwat X-Forwarded-Proto
            kode, sirah, awak = h1(s.port, "GET", "/info", sirah={
                "X-Forwarded-For": "203.0.113.7, 127.0.0.1",
                "X-Forwarded-Proto": "https",
                "X-Forwarded-Host": "contoh.id"})
            info_p = json.loads(awak)
            priksa("proxy tepercaya: alamat_klien saka XFF",
                   kode == 200 and info_p["alamat"] == "203.0.113.7", info_p)
            priksa("proxy tepercaya: skema https saka X-Forwarded-Proto",
                   info_p["skema"] == "https", info_p)
            priksa("HSTS dikirim nalika skema https",
                   sirah.get("strict-transport-security", "").startswith("max-age=31536000"),
                   sirah)

            # --- Prometheus + readiness
            kode, sirah, awak = h1(s.port, "GET", "/metrik-prom")
            teks = awak.decode("utf-8", "replace")
            m = re.search(r"^jowo_http_panjaluk_total (\d+)$", teks, re.M)
            m2 = re.search(r"^jowo_http2_stream_total (\d+)$", teks, re.M)
            priksa("Prometheus format + cacah panjaluk/stream h2",
                   kode == 200 and "text/plain" in sirah.get("content-type", "")
                   and "# TYPE jowo_http_panjaluk_total counter" in teks
                   and m is not None and int(m.group(1)) > 0
                   and m2 is not None and int(m2.group(1)) > 0
                   and "jowo_http_wangsulan_total{kode=\"200\"}" in teks,
                   (kode, teks[:800]))
            kode, _, awak = h1(s.port, "GET", "/siyap")
            priksa("readiness priksa bener -> 200 siyap true",
                   kode == 200 and json.loads(awak) == {"siyap": True}, (kode, awak))
            kode, _, awak = h1(s.port, "GET", "/ora-siyap")
            priksa("readiness priksa salah -> 503 siyap false",
                   kode == 503 and json.loads(awak) == {"siyap": False}, (kode, awak))

            # --- Request-id mlebu
            kode, sirah, awak = h1(s.port, "GET", "/info",
                                   sirah={"X-Request-Id": "uji-123_ABC.1"})
            priksa("request-id mlebu sah diterusake",
                   kode == 200 and sirah.get("x-request-id") == "uji-123_ABC.1"
                   and json.loads(awak)["tandha"] == "uji-123_ABC.1",
                   (kode, sirah, awak))
            kode, sirah, awak = h1(s.port, "GET", "/info",
                                   sirah={"X-Request-Id": "ala id; suntik"})
            tandha = sirah.get("x-request-id", "")
            priksa("request-id mlebu ora sah diganti gawean server",
                   kode == 200 and tandha != "ala id; suntik"
                   and re.fullmatch(r"[A-Za-z0-9._-]+", tandha or "") is not None
                   and json.loads(awak)["tandha"] == tandha,
                   (kode, sirah, awak))

            # --- Log berkas
            tenggat = time.monotonic() + 5
            isi_log = ""
            while time.monotonic() < tenggat:
                if log_berkas.exists():
                    isi_log = log_berkas.read_text(encoding="utf-8", errors="replace")
                    if "/info" in isi_log:
                        break
                time.sleep(0.1)
            priksa("log berkas nulis baris panjaluk",
                   "GET /info 200" in isi_log, isi_log[:500])

            kode_mandheg, _ = s.mandheg()
            priksa("server mandheg rapi SIGTERM", kode_mandheg == 0, kode_mandheg)

            # --- Proxy ora tepercaya: XFF/XFP diabaikan, tanpa HSTS
            s2 = uripake({"PROXY_UJI": "0"})
            kode, sirah, awak = h1(s2.port, "GET", "/info", sirah={
                "X-Forwarded-For": "203.0.113.7",
                "X-Forwarded-Proto": "https"})
            info_u = json.loads(awak)
            priksa("proxy ora tepercaya: XFF/XFP diabaikan",
                   kode == 200 and info_u["alamat"] == "127.0.0.1"
                   and info_u["skema"] == "http"
                   and "strict-transport-security" not in sirah,
                   (info_u, sirah))
            s2.mandheg()

            # --- h2c dipateni: h2c gagal, h1 tetep
            if curl:
                s3 = uripake({"H2C_UJI": "0"})
                rc, kode, _, awak, galat = curl_h2c(s3.port, "/info")
                priksa("atur_http2c(salah): curl h2c ora oleh 200",
                       not (rc == 0 and kode == 200), (rc, kode, awak, galat))
                kode, _, awak = h1(s3.port, "GET", "/info")
                priksa("atur_http2c(salah): h1 tetep 200",
                       kode == 200 and json.loads(awak)["protokol"] == "http/1.1",
                       (kode, awak))
                s3.mandheg()
        finally:
            for s in server_kabeh:
                s.pateni()

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lolos"
          + (f", {len(LEWATI)} dilewati" if LEWATI else ""))
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(utama())
