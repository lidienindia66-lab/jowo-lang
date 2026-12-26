#!/usr/bin/env python3
"""E2E Tahap 3C Jowo v0.8.0: web/HTTP/TCP/ts_ backend asli.

Program server sing padha dikompile backend Rust lan backend asli
Linux, banjur panjaluk mentah sing padha persis dikirim liwat soket
Python menyang kalorone (port bebas beda) lan wangsulane dibandhingake:
kode, sirah ternormalisasi (tanpa X-Request-Id), lan isi. Backend
asli dikompile kanthi PATH isi jebakan rustc/cc/gcc/clang/as/ld sing
nyathet log lan metu 99; log kudu kosong ing pungkasan. Sing diuji:
rute http langsung lan situs, panjaluk cacat/smuggling, berkas ajeg
anti-traversal, unggahan mili >1 MiB, handler galat, wates sambungan
503 lan wates saben IP 429, TCP mentah, cathetan JSON tanpa
pitakon/kuki, metrik/kahanan, mandheg rapi SIGTERM/SIGINT, ts_
Node/Bun lan bukak_browser ora sah, berkas logika ilang, Hansip,
beban loopback cilik, lan PE/Wine sarta aarch64/qemu yen alate ana.
Prasyarat sing ilang dilewati kanthi sebab, dudu dianggep lulus.

Jalankan: python3 uji/tahap3c_e2e.py [jalur-jowo]
"""
import hashlib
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
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
GAGAL, LEWATI, CACAH = [], [], 0
RAHASIA = "tandha-rahasia-tahap3c-7e1a"


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {str(katerangan)[:3000]}"))
    if not kahanan:
        GAGAL.append(jeneng)


def lewati(jeneng, sebab):
    LEWATI.append(jeneng)
    print(f"LEWATI {jeneng}: {sebab}")


def lakokake(prentah, cwd, env, wektu=300):
    return subprocess.run([str(p) for p in prentah], cwd=cwd, env=env,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=wektu)


def lakokake_aman(prentah, cwd, env, wektu):
    """Kaya lakokake, nanging timeout dadi asil gagal sing cetha
    (kode None + weton sauntara), dudu pengecualian sing ngambrukake
    bageyan sabanjure."""
    try:
        r = lakokake(prentah, cwd, env, wektu=wektu)
        return r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired as e:
        return None, e.stdout or b"", (e.stderr or b"") + \
            f"\nTIMEOUT sawise {wektu} dhetik".encode()


def port_kosong():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# ---------------------------------------------------------------- sumber

SERVER_HTTP = r'''
nganggo web
nganggo sistem

fungsi angka(jeneng: &tulisan, baku: utuh) -> utuh:
    cocogake sistem.sakubeng_utuh_aman(jeneng, baku, 0, 100000000):
        Kasil(n): mbalekake n
        Kliru(e): mbalekake baku

fungsi lolos(s: &tulisan) -> tulisan:
    mbalekake web.http_json_lolos(s)

fungsi nangani(klien: sambungan, p: panjaluk):
    iki cara = web.http_cara(p)
    iki jalur = web.http_jalur(p)
    yen cara == "GET" lan jalur == "/":
        web.http_kirim_json(klien, 200, "{\"jeneng\":\"" + lolos(web.http_isi_pitakon(p, "jeneng")) + "\",\"kutha\":\"" + lolos(web.http_isi_pitakon(p, "kutha")) + "\",\"pitakon\":\"" + lolos(web.http_pitakon(p)) + "\"}")
        mbalekake
    yen web.http_dalan_cocog(p, "GET", "/karyawan/:id"):
        web.http_kirim_json(klien, 200, "{\"id\":\"" + lolos(web.http_isi_dalan(p, "/karyawan/:id", "id")) + "\"}")
        mbalekake
    yen cara == "POST" lan jalur == "/formulir":
        web.http_kirim_json(klien, 201, "{\"jeneng\":\"" + lolos(web.http_isian(p, "jeneng")) + "\"}")
        mbalekake
    yen cara == "POST" lan jalur == "/api/json":
        yen ora web.http_json_bener(p):
            web.http_kirim_json(klien, 400, "{\"galat\":\"json rusak\"}")
            mbalekake
        iki aktif = 0
        yen web.http_json_bolean(p, "aktif"):
            aktif = 1
        web.http_kirim_json(klien, 200, "{\"jeneng\":\"" + lolos(web.http_json_tulisan(p, "jeneng")) + "\",\"umur\":" + dadi_tulisan(dadi_utuh(web.http_json_pecahan(p, "umur"))) + ",\"aktif\":" + dadi_tulisan(aktif) + "}")
        mbalekake
    yen cara == "GET" lan jalur == "/sirah":
        web.http_kirim_json(klien, 200, "{\"x_uji\":\"" + lolos(web.http_sirah(p, "x-uji")) + "\",\"sesi\":\"" + lolos(web.http_titipan(p, "sesi")) + "\"}")
        mbalekake
    yen cara == "GET" lan jalur == "/alih":
        web.http_alih(klien, 302, "/tujuan")
        mbalekake
    yen web.http_jalur_cocog(p, "/barang/:id") lan (cara == "PUT" utawa cara == "DELETE" utawa cara == "PATCH"):
        web.http_kirim_json(klien, 200, "{\"cara\":\"" + cara + "\",\"id\":\"" + lolos(web.http_isi_dalan(p, "/barang/:id", "id")) + "\"}")
        mbalekake
    yen cara == "HEAD" lan jalur == "/":
        web.http_kirim_json(klien, 200, "{\"sirah\":1}")
        mbalekake
    yen cara == "POST" lan jalur == "/unggah":
        iki ana = 0
        yen web.http_unggahan_ana(p):
            ana = 1
        iki dhasar = "{\"ukuran\":" + dadi_tulisan(web.http_ukuran_isi(p)) + ",\"ana\":" + dadi_tulisan(ana) + ",\"isi_dawa\":" + dadi_tulisan(dawa(web.http_isi(p))) + ",\"simpen\":\""
        cocogake web.http_unggahan_simpen(p, sakubeng("TUJUAN_UJI")):
            Kasil(dalan): web.http_kirim_json(klien, 200, dhasar + "kasil\"}")
            Kliru(e): web.http_kirim_json(klien, 200, dhasar + "kliru\"}")
        mbalekake
    yen cara == "GET" lan jalur == "/panik":
        iki d: dhaptar<utuh> = []
        iki x = d[7]
        web.http_kirim_json(klien, 200, dadi_tulisan(x))
        mbalekake
    yen cara == "GET" lan jalur == "/metrik":
        web.http_kirim_json(klien, 200, web.http_metrik_json())
        mbalekake
    yen cara == "GET" lan jalur == "/sehat":
        web.http_kirim_json(klien, 200, web.http_kahanan_json())
        mbalekake
    yen wiwitan(jalur, "/ajeg"):
        yen web.http_layani_ajeg(klien, p, sakubeng("AJEG_UJI"), "/ajeg"):
            mbalekake
    web.http_kirim_json(klien, 404, "{\"galat\":\"ora ketemu\",\"cara\":\"" + cara + "\",\"jalur\":\"" + lolos(jalur) + "\"}")

iki a = web.http_atur_mandheg_rapi(5)
iki b = bener
yen angka("SAMBUNGAN_UJI", 0) > 0:
    b = web.http_atur_sambungan_akeh(angka("SAMBUNGAN_UJI", 0))
iki c = bener
yen angka("BEBAR_UJI", 0) > 0:
    c = web.socket_atur_wates(angka("BEBAR_UJI", 0), angka("LAJU_UJI", 600))
iki d = bener
yen angka("TERUS_UJI", 0) > 0:
    d = web.http_atur_terus_sambung(angka("TERUS_UJI", 0), angka("MENENG_UJI", 5))
iki e = bener
yen angka("WATES_UNGGAHAN_UJI", 0) > 0:
    e = web.http_atur_unggahan(sakubeng("UNGGAHAN_UJI"), angka("WATES_UNGGAHAN_UJI", 0))
iki f = web.http_atur_cathetan(angka("CATHETAN_UJI", 1) != 0)
iki g = bener
yen sakubeng("RUPA_UJI") != "":
    g = web.http_atur_rupa_cathetan(sakubeng("RUPA_UJI"))
nulis "siyap", a, b, c, d, e, f, g
web.http_layani_alamat("127.0.0.1", angka("PORT_UJI", 18950), nangani)
nulis "mandheg rapi rampung"
'''

SERVER_SITUS = r'''
nganggo web
nganggo sistem

fungsi angka(jeneng: &tulisan, baku: utuh) -> utuh:
    cocogake sistem.sakubeng_utuh_aman(jeneng, baku, 0, 100000000):
        Kasil(n): mbalekake n
        Kliru(e): mbalekake baku

fungsi omah(klien: sambungan, p: panjaluk):
    web.rute_kaca(klien, 200, web.html_kaca("Tahap 3C", "id", web.css_gaya("otomatis"), "", [web.html_isi_utama([web.html_judhul(1, "Halo " + web.rute_isi_pitakon(p, "jeneng"))])]))

fungsi karyawan(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{\"id\":\"" + web.rute_json_lolos(web.rute_isi_dalan(p, "id")) + "\",\"pola\":\"" + web.rute_json_lolos(web.rute_pola_saiki()) + "\"}")

fungsi echo(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 201, "{\"jeneng\":\"" + web.rute_json_lolos(web.rute_isian(p, "jeneng")) + "\"}")

fungsi owahi(klien: sambungan, p: panjaluk):
    web.rute_pesen_json(klien, 200, "diowahi " + web.rute_isi_dalan(p, "id"))

fungsi busak(klien: sambungan, p: panjaluk):
    web.rute_pesen_json(klien, 200, "dibusak " + web.rute_isi_dalan(p, "id"))

iki w = web.rute_atur_wates(64, 100000)
iki a = web.rute_jupuk("/", omah)
iki b = web.rute_jupuk("/karyawan/:id", karyawan)
iki c = web.rute_kirim("/echo", echo)
iki d = web.rute_dalan("PUT", "/barang/:id", owahi)
iki e = web.rute_dalan("DELETE", "/barang/:id", busak)
iki f = web.rute_ajeg("/ajeg", sakubeng("AJEG_UJI"))
iki g = web.rute_dalan_kahanan("/sehat")
iki h = web.rute_dalan_metrik("/metrik")
nulis "kadhaptar", w, a, b, c, d, e, f, g, h, web.rute_cacah_dalan()
web.rute_mlaku("127.0.0.1", angka("PORT_UJI", 18951))
nulis "mandheg rapi rampung"
'''

PROGRAM_TCP = r'''
nganggo web
nganggo sistem

fungsi angka(jeneng: &tulisan, baku: utuh) -> utuh:
    cocogake sistem.sakubeng_utuh_aman(jeneng, baku, 0, 100000000):
        Kasil(n): mbalekake n
        Kliru(e): mbalekake baku

iki port = angka("PORT_UJI", 18952)
iki apik = bener
iki server = web.socket_ngrungokake_alamat("127.0.0.1", port)
nulis "ngrungokake", web.socket_bener(server)
yen ora web.socket_bener(server):
    apik = salah
iki klien = web.socket_sambung("127.0.0.1", utuh_dadi_pecahan(port))
nulis "sambung", web.socket_bener(klien)
iki tampa = web.socket_nampa(server)
nulis "nampa", web.socket_bener(tampa)
web.socket_kirim(klien, "halo é😀")
iki isi = web.socket_waca(tampa)
nulis "server nampa:", isi
yen isi != "halo é😀":
    apik = salah
web.socket_kirim(tampa, "bali: sugeng rawuh")
iki bali = web.socket_waca(klien)
nulis "klien nampa:", bali
yen bali != "bali: sugeng rawuh":
    apik = salah
web.socket_tutup(klien)
web.socket_tutup(klien)
nulis "klien bener sawise tutup", web.socket_bener(klien)
iki putus = web.socket_waca(tampa)
nulis "putus kosong", putus == ""
yen putus != "":
    apik = salah
web.socket_tutup(tampa)
web.socket_tutup(tampa)
web.socket_kirim(tampa, "ora oleh ambruk")
nulis "tampa bener sawise tutup", web.socket_bener(tampa)
web.socket_tutup(server)
web.socket_tutup(server)
nulis "server bener sawise tutup", web.socket_bener(server)
iki gagal = web.socket_sambung("127.0.0.1", utuh_dadi_pecahan(port))
nulis "sambung port tutup bener", web.socket_bener(gagal)
yen web.socket_bener(gagal):
    apik = salah
yen apik:
    nulis "HASIL: LULUS"
liyane:
    nulis "HASIL: GAGAL"
    metu(1)
'''

PROGRAM_TS = r'''
nganggo web
nganggo jagad_maya

nulis "kasedhiya", web.ts_kasedhiya(), jagad_maya.kasedhiya()
nulis "prabote", web.ts_prabote()
nulis "alat padha", jagad_maya.alat() == web.ts_prabote()
nulis "rakit pambantu galat kosong", jagad_maya.kompile_ts("pambantu.ts", "pambantu.js") == ""
nulis "rakit utama galat kosong", web.ts_rakit_ts("utama.ts", "utama.js") == ""
nulis "lakokake:", web.ts_lakokake("utama.js", 10)
nulis "bukak file ditolak", jagad_maya.bukak_browser("file:///etc/passwd") != ""
nulis "bukak javascript ditolak", web.ts_bukak_maya("javascript:alert(1)") != ""
nulis "bukak tanpa host ditolak", jagad_maya.bukak_browser("http://") != ""
nulis "bukak spasi ditolak", web.ts_bukak_maya("https://exa mple.example/") != ""
nulis "bukak ftp ditolak", jagad_maya.bukak_browser("ftp://example.example/") != ""
'''

TS_PAMBANTU = '''interface Wong { jeneng: string; }
export const wong: Wong = { jeneng: "Arin" };
'''

TS_UTAMA = '''import { wong } from "./pambantu.ts";
const sapa: string = "halo " + wong.jeneng;
console.log(sapa);
'''


def gawe_fixture(d):
    """Fixture statis/unggahan kapisah saben backend, isi padha."""
    ajeg = d / "ajeg"
    ajeg.mkdir(parents=True, exist_ok=True)
    (ajeg / "index.html").write_text("<!doctype html><title>Ajeg 3C</title><p>kaca ajeg</p>\n",
                                     encoding="utf-8")
    (ajeg / "gaya.css").write_text("body { color: #123456; }\n", encoding="utf-8")
    (ajeg / "halo.txt").write_text("berkas ajeg\n", encoding="utf-8")
    (d / "rahasia.txt").write_text("RAHASIA-TAHAP3C-ING-JABA\n", encoding="utf-8")
    (d / "unggahan").mkdir(exist_ok=True)
    return ajeg


# ---------------------------------------------------------------- klien

class Klien:
    """Klien HTTP mentah: maca miturut Content-Length, dudu nganti tutup."""

    def __init__(self, port, wektu=10):
        self.s = socket.create_connection(("127.0.0.1", port), timeout=wektu)
        self.berkas = self.s.makefile("rb")

    def kirim(self, mentah):
        self.s.sendall(mentah)

    def waca(self, cara="GET"):
        baris = self.berkas.readline()
        if not baris:
            return 0, {}, b""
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
            isi = b""
        else:
            isi = self.berkas.read(int(sirah.get("content-length", 0) or 0))
        # Normalisasi: X-Request-Id mesthi beda saben panjaluk.
        sirah.pop("x-request-id", None)
        return kode, tuple(sorted(sirah.items())), isi

    def sisa_nganti_tutup(self):
        return self.berkas.read()

    def tutup(self):
        try:
            self.berkas.close()
            self.s.close()
        except OSError:
            pass


def sirah_dadi_dict(wangsulan):
    return dict(wangsulan[1])


def ringkes_wangsulan(wangsulan):
    kode, sirah, isi = wangsulan
    return (f"({kode}, {sirah}, isi {len(isi)} bita "
            f"{isi[:160]!r}...{isi[-80:]!r})")


def njaluk_mentah(port, mentah, cara="GET", wektu=10):
    k = Klien(port, wektu)
    try:
        try:
            k.kirim(mentah)
        except OSError:
            pass  # server bisa wis mangsuli banjur nutup (431/413)
        return k.waca(cara)
    finally:
        k.tutup()


def panjaluk(cara, dalan, isi=b"", sirah=b"", versi=b"HTTP/1.1"):
    mentah = cara.encode() + b" " + dalan.encode() + b" " + versi + b"\r\nHost: 127.0.0.1\r\n" + sirah
    if isi or cara in ("POST", "PUT", "PATCH", "DELETE"):
        mentah += b"Content-Length: " + str(len(isi)).encode() + b"\r\n"
    return mentah + b"\r\n" + isi


class Server:
    """Siji proses server uji; mesthi dibersihake terminate->tunggu->kill."""

    def __init__(self, binari, wadhah, env, cwd):
        self.port = port_kosong()
        self.log = wadhah / f"log-{self.port}.txt"
        lingkungan = dict(env, PORT_UJI=str(self.port))
        metu = open(self.log, "wb")
        self.proses = subprocess.Popen([str(binari)], cwd=cwd, env=lingkungan,
                                       stdout=metu, stderr=subprocess.STDOUT)
        metu.close()
        tenggat = time.monotonic() + 15
        while time.monotonic() < tenggat:
            if self.proses.poll() is not None:
                raise RuntimeError(f"server mati sadurunge urip: {self.waca_log()}")
            try:
                with socket.create_connection(("127.0.0.1", self.port), timeout=0.2):
                    return
            except OSError:
                time.sleep(0.05)
        self.mandheg()
        raise RuntimeError(f"server ora urip: {self.waca_log()}")

    def waca_log(self):
        try:
            return self.log.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return ""

    def mandheg(self, sinyal=None, wektu=10):
        if self.proses.poll() is None:
            if sinyal is None:
                self.proses.terminate()
            else:
                self.proses.send_signal(sinyal)
            try:
                self.proses.wait(timeout=wektu)
            except subprocess.TimeoutExpired:
                self.proses.kill()
                self.proses.wait(timeout=5)
        return self.proses.returncode, self.waca_log()


class Konteks:
    def __init__(self, w, env_jalan, env_rust, env_asli):
        self.w = w
        self.env_jalan = env_jalan
        self.env_rust = env_rust
        self.env_asli = env_asli
        self.binari = {}
        self.server_kabeh = []

    def kompile(self, jeneng, backend, sumber, target=None, pustaka=None):
        d = self.w / jeneng / backend
        d.mkdir(parents=True, exist_ok=True)
        binari = d / ("app.exe" if target and "windows" in target else "app")
        env = self.env_asli if backend == "asli" else self.env_rust
        if pustaka is not None:
            env = dict(env, JOWO_PUSTAKA=str(pustaka))
        prentah = [JOWO, f"--backend={backend}"]
        if target:
            prentah += ["--target", target]
        prentah += ["-o", binari, sumber]
        r = lakokake(prentah, d, env)
        return binari, r

    def uripake(self, jeneng, backend, env_tambahan=None):
        binari = self.binari.get((jeneng, backend))
        if binari is None:
            return None
        d = self.w / jeneng / backend
        ajeg = gawe_fixture(d)
        env = dict(self.env_jalan,
                   AJEG_UJI=str(ajeg),
                   UNGGAHAN_UJI=str(d / "unggahan"),
                   TUJUAN_UJI=str(d / "asil-unggahan.bin"),
                   **(env_tambahan or {}))
        try:
            s = Server(binari, d, env, d)
        except (RuntimeError, OSError) as e:
            priksa(f"server {jeneng} {backend} urip", False, e)
            return None
        self.server_kabeh.append(s)
        return s

    def resikake_server(self):
        for s in self.server_kabeh:
            if s.proses.poll() is None:
                s.mandheg()
        self.server_kabeh = []


def diferensial(konteks, jeneng, server_rust, server_asli, kasus):
    """Kirim panjaluk mentah padha menyang kalorone, bandhingake persis."""
    for jeneng_kasus, mentah, cara, harap in kasus:
        try:
            asil_rust = njaluk_mentah(server_rust.port, mentah, cara)
            asil_asli = njaluk_mentah(server_asli.port, mentah, cara)
        except Exception as e:  # soket pedhot/timeout = gagal, dudu ambruk
            priksa(f"{jeneng}: {jeneng_kasus}", False, repr(e))
            continue
        priksa(f"{jeneng}: {jeneng_kasus} rust padha asli"
               + (f" lan kode {harap}" if harap else ""),
               asil_rust == asil_asli and (harap is None or asil_asli[0] == harap),
               f"rust={ringkes_wangsulan(asil_rust)}\nasli={ringkes_wangsulan(asil_asli)}")


KASUS_HTTP = [
    ("GET / pitakon", panjaluk("GET", "/?jeneng=Arin&kutha=Semarang"), "GET", 200),
    ("GET /karyawan/:id pola dalan_cocog/isi_dalan",
     panjaluk("GET", "/karyawan/42"), "GET", 200),
    ("POST formulir", panjaluk("POST", "/formulir", b"jeneng=Arin+Cantik",
                                b"Content-Type: application/x-www-form-urlencoded\r\n"),
     "POST", 201),
    ("POST JSON", panjaluk("POST", "/api/json",
                           b'{"jeneng":"Sari","umur":7,"aktif":true}',
                           b"Content-Type: application/json\r\n"), "POST", 200),
    ("POST JSON rusak", panjaluk("POST", "/api/json", b"{rusak",
                                 b"Content-Type: application/json\r\n"), "POST", 400),
    ("sirah lan kuki diwaca",
     panjaluk("GET", "/sirah", b"", b"X-Uji: nilai-123\r\nCookie: sesi=abc123; liya=xyz\r\n"),
     "GET", 200),
    ("redirect 302", panjaluk("GET", "/alih"), "GET", 302),
    ("404", panjaluk("GET", "/ora-ana"), "GET", 404),
    ("PUT /barang/:id", panjaluk("PUT", "/barang/9", b"isi"), "PUT", 200),
    ("DELETE /barang/:id", panjaluk("DELETE", "/barang/9"), "DELETE", 200),
    ("PATCH /barang/:id", panjaluk("PATCH", "/barang/9", b"isi"), "PATCH", 200),
    ("chunked sah", b"POST /formulir HTTP/1.1\r\nHost: 127.0.0.1\r\n"
     b"Content-Type: application/x-www-form-urlencoded\r\n"
     b"Transfer-Encoding: chunked\r\n\r\n7\r\njeneng=\r\n4\r\nSari\r\n0\r\n\r\n",
     "POST", 201),
    ("berkas ajeg index.html", panjaluk("GET", "/ajeg/"), "GET", 200),
    ("berkas ajeg index cetha", panjaluk("GET", "/ajeg/index.html"), "GET", 200),
    ("berkas ajeg MIME css", panjaluk("GET", "/ajeg/gaya.css"), "GET", 200),
    ("berkas ajeg txt", panjaluk("GET", "/ajeg/halo.txt"), "GET", 200),
    ("berkas ajeg ilang 404", panjaluk("GET", "/ajeg/ora-ana.txt"), "GET", 404),
    ("traversal ../ ditolak", panjaluk("GET", "/ajeg/../rahasia.txt"), "GET", None),
    ("traversal %2e%2e ditolak", panjaluk("GET", "/ajeg/%2e%2e/rahasia.txt"), "GET", None),
    ("handler galat 500", panjaluk("GET", "/panik"), "GET", 500),
    ("server isih urip sawise handler galat", panjaluk("GET", "/?jeneng=Isih"), "GET", 200),
]

KASUS_CACAT = [
    ("Content-Length + Transfer-Encoding 400",
     b"POST /formulir HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Length: 3\r\n"
     b"Transfer-Encoding: chunked\r\n\r\nabc", "POST", 400),
    ("sirah tanpa titik loro 400",
     b"GET / HTTP/1.1\r\nHost: 127.0.0.1\r\nSirahRusak\r\n\r\n", "GET", 400),
    ("LF wae 400", b"GET / HTTP/1.1\nHost: 127.0.0.1\n\n", "GET", 400),
    ("sirah >16KiB 431",
     b"GET / HTTP/1.1\r\nHost: 127.0.0.1\r\nX-Gedhe: " + b"a" * 17000 + b"\r\n\r\n",
     "GET", 431),
]

KASUS_SITUS = [
    ("GET / kaca", panjaluk("GET", "/?jeneng=Arin"), "GET", 200),
    ("GET /karyawan/:id isi_dalan/pola_saiki",
     panjaluk("GET", "/karyawan/7"), "GET", 200),
    ("POST /echo kirim", panjaluk("POST", "/echo", b"jeneng=Sari",
                                  b"Content-Type: application/x-www-form-urlencoded\r\n"),
     "POST", 201),
    ("PUT /barang/:id dalan", panjaluk("PUT", "/barang/3", b"x"), "PUT", 200),
    ("DELETE /barang/:id dalan", panjaluk("DELETE", "/barang/3"), "DELETE", 200),
    ("404 situs", panjaluk("GET", "/ora-ana"), "GET", 404),
    ("405 + Allow", panjaluk("POST", "/karyawan/7", b"x"), "POST", 405),
    ("ajeg statis css", panjaluk("GET", "/ajeg/gaya.css"), "GET", 200),
    ("ajeg index", panjaluk("GET", "/ajeg/"), "GET", 200),
    ("ajeg traversal ../", panjaluk("GET", "/ajeg/../rahasia.txt"), "GET", None),
    ("ajeg traversal %2e%2e", panjaluk("GET", "/ajeg/%2e%2e/rahasia.txt"), "GET", None),
]



def bageyan_http(k):
    env = {"BEBAR_UJI": "64", "LAJU_UJI": "100000", "TERUS_UJI": "1000",
           "WATES_UNGGAHAN_UJI": str(4 * 1024 * 1024), "CATHETAN_UJI": "0"}
    rust = k.uripake("server", "rust", env)
    asli = k.uripake("server", "asli", env)
    if rust is None or asli is None:
        lewati("diferensial http utama", "server ora urip (delengen gagal ing dhuwur)")
        return
    try:
        diferensial(k, "http", rust, asli, KASUS_HTTP)
        # Traversal: kode 403/404 miturut kontrak, isi rahasia ora tau metu.
        for dalan in ("/ajeg/../rahasia.txt", "/ajeg/%2e%2e/rahasia.txt"):
            for jeneng, s in (("rust", rust), ("asli", asli)):
                kode, _, isi = njaluk_mentah(s.port, panjaluk("GET", dalan))
                priksa(f"http traversal {dalan} {jeneng} 403/404 tanpa isi rahasia",
                       kode in (403, 404) and b"RAHASIA-TAHAP3C" not in isi,
                       (kode, isi[:100]))
        kode, sirah, _ = njaluk_mentah(asli.port, panjaluk("GET", "/ajeg/gaya.css"))
        priksa("http ajeg MIME css asli",
               kode == 200 and sirah_dadi_dict((kode, sirah, b"")).get(
                   "content-type", "").startswith("text/css"), (kode, sirah))
        kode, sirah, isi = njaluk_mentah(asli.port, panjaluk("GET", "/alih"))
        priksa("http redirect Location asli",
               kode == 302 and sirah_dadi_dict((kode, sirah, isi)).get("location") == "/tujuan",
               (kode, sirah))

        # Terus-sambung: 2 panjaluk 1 sambungan, kalorone backend padha.
        asil = {}
        for jeneng, s in (("rust", rust), ("asli", asli)):
            kli = Klien(s.port)
            try:
                kli.kirim(panjaluk("GET", "/?jeneng=Siji"))
                siji = kli.waca()
                kli.kirim(panjaluk("GET", "/karyawan/5"))
                loro = kli.waca()
                asil[jeneng] = (siji, loro)
            finally:
                kli.tutup()
        priksa("http terus-sambung 2 panjaluk 1 sambungan rust padha asli",
               asil["rust"] == asil["asli"]
               and [x[0] for x in asil["asli"]] == [200, 200], asil)

        # HEAD: tanpa isi, sambungan tetep resik kanggo panjaluk sabanjure.
        asil = {}
        for jeneng, s in (("rust", rust), ("asli", asli)):
            kli = Klien(s.port)
            try:
                kli.kirim(panjaluk("HEAD", "/"))
                sirah_wae = kli.waca("HEAD")
                kli.kirim(panjaluk("GET", "/?jeneng=SawiseHead"))
                sabanjure = kli.waca()
                asil[jeneng] = (sirah_wae, sabanjure)
            finally:
                kli.tutup()
        priksa("http HEAD tanpa isi banjur GET resik rust padha asli",
               asil["rust"] == asil["asli"] and asil["asli"][0][0] == 200
               and asil["asli"][0][2] == b"" and asil["asli"][1][0] == 200, asil)

        # HTTP/1.0 baku nutup sambungan.
        asil = {}
        for jeneng, s in (("rust", rust), ("asli", asli)):
            kli = Klien(s.port)
            try:
                kli.kirim(panjaluk("GET", "/?jeneng=Lawas", versi=b"HTTP/1.0"))
                wangsulan = kli.waca()
                asil[jeneng] = (wangsulan, kli.sisa_nganti_tutup())
            finally:
                kli.tutup()
        priksa("http HTTP/1.0 nutup rust padha asli",
               asil["rust"] == asil["asli"] and asil["asli"][0][0] == 200
               and sirah_dadi_dict(asil["asli"][0]).get("connection") == "close"
               and asil["asli"][1] == b"", asil)

        # Panjaluk cacat/smuggling.
        diferensial(k, "http cacat", rust, asli, KASUS_CACAT)
        kode, _, _ = njaluk_mentah(asli.port, panjaluk("GET", "/?jeneng=SawiseCacat"))
        priksa("http server isih urip sawise panjaluk cacat", kode == 200, kode)

        # Unggahan mili 1,5 MiB: Expect 100-continue dhisik (simpen
        # kasil), banjur unggahan padha maneh (tujuan wis ana = Kliru).
        isi_unggah = bytes((i * 37 + 11) % 256 for i in range(3 * 1024 * 1024 // 2))
        asil = {}
        for jeneng, s in (("rust", rust), ("asli", asli)):
            kli = Klien(s.port, wektu=30)
            try:
                kli.kirim(b"POST /unggah HTTP/1.1\r\nHost: 127.0.0.1\r\n"
                          b"Content-Length: " + str(len(isi_unggah)).encode() +
                          b"\r\nExpect: 100-continue\r\n\r\n")
                interim = kli.waca("POST")
                kli.kirim(isi_unggah)
                pungkasan = kli.waca("POST")
            finally:
                kli.tutup()
            kapindho = njaluk_mentah(
                s.port, panjaluk("POST", "/unggah", isi_unggah), "POST", wektu=30)
            tujuan = k.w / "server" / jeneng / "asil-unggahan.bin"
            asil[jeneng] = (interim, pungkasan, kapindho,
                            hashlib.sha256(tujuan.read_bytes()).hexdigest()
                            if tujuan.is_file() else "",
                            tujuan.stat().st_size if tujuan.is_file() else -1)
        priksa("unggahan 1,5MiB Expect 100-continue rust padha asli",
               asil["rust"][:3] == asil["asli"][:3]
               and asil["asli"][0][0] == 100 and asil["asli"][1][0] == 200,
               {j: v[:3] for j, v in asil.items()})
        awak = json.loads(asil["asli"][1][2])
        awak2 = json.loads(asil["asli"][2][2])
        priksa("unggahan ukuran_isi/ana/simpen lan tujuan ana = Kliru",
               awak == {"ukuran": len(isi_unggah), "ana": 1, "isi_dawa": 0,
                        "simpen": "kasil"}
               and awak2["simpen"] == "kliru"
               and asil["asli"][3] == hashlib.sha256(isi_unggah).hexdigest()
               and asil["rust"][3] == asil["asli"][3],
               (awak, awak2, "diarepake", len(isi_unggah),
                hashlib.sha256(isi_unggah).hexdigest(),
                "rust", asil["rust"][4], asil["rust"][3],
                "asli", asil["asli"][4], asil["asli"][3]))

        # Beban loopback cilik: 200 panjaluk terus-sambung, angka
        # dilaporake, dudu dianggep janji kinerja.
        for jeneng, s in (("rust", rust), ("asli", asli)):
            kli = Klien(s.port, wektu=30)
            kode_kabeh = []
            wiwit = time.monotonic()
            try:
                for _ in range(200):
                    kli.kirim(panjaluk("GET", "/?jeneng=beban"))
                    kode_kabeh.append(kli.waca()[0])
            finally:
                kli.tutup()
            suwene = time.monotonic() - wiwit
            print(f"BEBAN {jeneng}: 200 panjaluk terus-sambung, {suwene:.3f} dhetik, "
                  f"{200 / suwene:.1f} panjaluk/dhetik")
            priksa(f"beban loopback 200 panjaluk {jeneng} kabeh 200",
                   kode_kabeh == [200] * 200, kode_kabeh[:10])
    finally:
        rust.mandheg()
        asli.mandheg()

    # Isi >1 MiB tanpa atur_unggahan: 413 saka sirah wae.
    env_tanpa = {"BEBAR_UJI": "64", "LAJU_UJI": "100000", "CATHETAN_UJI": "0"}
    rust = k.uripake("server", "rust", env_tanpa)
    asli = k.uripake("server", "asli", env_tanpa)
    if rust is None or asli is None:
        lewati("isi >1MiB tanpa unggahan 413", "server ora urip")
        return
    try:
        mentah = (b"POST /formulir HTTP/1.1\r\nHost: 127.0.0.1\r\n"
                  b"Content-Length: 1048577\r\n\r\n")
        diferensial(k, "http tanpa unggahan", rust, asli,
                    [("isi >1MiB tanpa unggahan 413", mentah, "POST", 413)])
    finally:
        rust.mandheg()
        asli.mandheg()


def bageyan_situs(k):
    rust = k.uripake("situs", "rust", {"CATHETAN_UJI": "0"})
    asli = k.uripake("situs", "asli", {"CATHETAN_UJI": "0"})
    if rust is None or asli is None:
        lewati("diferensial situs", "server ora urip")
        return
    try:
        diferensial(k, "situs", rust, asli, KASUS_SITUS)
        for dalan in ("/ajeg/../rahasia.txt", "/ajeg/%2e%2e/rahasia.txt"):
            kode, _, isi = njaluk_mentah(asli.port, panjaluk("GET", dalan))
            priksa(f"situs traversal {dalan} asli 403/404 tanpa isi rahasia",
                   kode in (403, 404) and b"RAHASIA-TAHAP3C" not in isi,
                   (kode, isi[:100]))
        kode, sirah, isi = njaluk_mentah(asli.port, panjaluk("GET", "/karyawan/7"))
        d = sirah_dadi_dict((kode, sirah, isi))
        priksa("situs sirah keamanan CSP/X-Frame-Options asli",
               kode == 200 and "content-security-policy" in d
               and d.get("x-frame-options") == "DENY"
               and json.loads(isi) == {"id": "7", "pola": "/karyawan/:id"},
               (kode, d, isi))
        kode, sirah, isi = njaluk_mentah(asli.port, panjaluk("POST", "/karyawan/7", b"x"))
        priksa("situs 405 Allow asli",
               kode == 405 and sirah_dadi_dict((kode, sirah, isi)).get("allow") == "GET",
               (kode, sirah))
    finally:
        _, log_rust = rust.mandheg()
        _, log_asli = asli.mandheg()
    for jeneng, log in (("rust", log_rust), ("asli", log_asli)):
        baris = [l for l in log.splitlines() if l.startswith("kadhaptar")]
        priksa(f"situs rute kadhaptar kabeh {jeneng}",
               bool(baris) and "false" not in baris[0] and baris[0].endswith(" 7"),
               log[:500])


def bageyan_wates(k):
    # Urutan cek server: wates global dhisik (503), banjur saben IP
    # (429). Mula kasus 429 nganggo wates global baku (64) lan
    # atur_wates_sambungan(1, 600) liwat socket_atur_wates.
    for backend in ("rust", "asli"):
        s = k.uripake("server", backend,
                      {"SAMBUNGAN_UJI": "2", "CATHETAN_UJI": "0"})
        if s is None:
            lewati(f"wates sambungan global 503 {backend}", "server ora urip")
            continue
        try:
            time.sleep(0.5)  # sambungan priksa siyap kudu wis bebas
            cekel = []
            for _ in range(2):
                kli = Klien(s.port)
                kli.kirim(b"GET / HTTP/1.1\r\n")
                cekel.append(kli)
            time.sleep(0.4)
            kode, sirah, _ = njaluk_mentah(s.port, panjaluk("GET", "/"))
            for kli in cekel:
                kli.tutup()
            bali = 0
            for _ in range(50):
                kode_bali, _, _ = njaluk_mentah(
                    s.port, panjaluk("GET", "/", sirah=b"Connection: close\r\n"))
                bali = kode_bali
                if bali == 200:
                    break
                time.sleep(0.1)
            priksa(f"wates sambungan global atur_sambungan_akeh(2) katelu 503 {backend}",
                   kode == 503
                   and sirah_dadi_dict((kode, sirah, b"")).get("retry-after") is not None
                   and bali == 200, (kode, sirah, bali))
        finally:
            s.mandheg()

        s = k.uripake("server", backend,
                      {"BEBAR_UJI": "1", "LAJU_UJI": "600", "CATHETAN_UJI": "0"})
        if s is None:
            lewati(f"wates saben IP 429 {backend}", "server ora urip")
            continue
        try:
            time.sleep(0.5)
            cekel = Klien(s.port)
            cekel.kirim(b"GET / HTTP/1.1\r\n")
            time.sleep(0.4)
            kode, sirah, _ = njaluk_mentah(s.port, panjaluk("GET", "/"))
            cekel.tutup()
            bali = 0
            for _ in range(50):
                kode_bali, _, _ = njaluk_mentah(
                    s.port, panjaluk("GET", "/", sirah=b"Connection: close\r\n"))
                bali = kode_bali
                if bali == 200:
                    break
                time.sleep(0.1)
            priksa(f"wates saben IP atur_wates_sambungan(1,600) kapindho 429 {backend}",
                   kode == 429
                   and sirah_dadi_dict((kode, sirah, b"")).get("retry-after") is not None
                   and bali == 200, (kode, sirah, bali))
        finally:
            s.mandheg()


def bageyan_cathetan_metrik(k):
    asil = {}
    for backend in ("rust", "asli"):
        s = k.uripake("server", backend,
                      {"BEBAR_UJI": "64", "LAJU_UJI": "100000",
                       "CATHETAN_UJI": "1", "RUPA_UJI": "json"})
        if s is None:
            lewati(f"cathetan JSON/metrik {backend}", "server ora urip")
            continue
        try:
            njaluk_mentah(s.port, panjaluk(
                "GET", f"/?jeneng=Arin&tandha={RAHASIA}", b"",
                f"Cookie: sesi={RAHASIA}\r\nAuthorization: Bearer {RAHASIA}\r\n".encode()))
            kode_sehat, _, isi_sehat = njaluk_mentah(s.port, panjaluk("GET", "/sehat"))
            kode_metrik, _, isi_metrik = njaluk_mentah(s.port, panjaluk("GET", "/metrik"))
            time.sleep(0.3)
        finally:
            _, log = s.mandheg()
        asil[backend] = (kode_sehat, json.loads(isi_sehat),
                         kode_metrik, json.loads(isi_metrik), log)
    if len(asil) != 2:
        return
    for backend, (kode_sehat, sehat, kode_metrik, metrik, log) in asil.items():
        baris_json = []
        for l in log.splitlines():
            if l.startswith("{"):
                try:
                    baris_json.append(json.loads(l))
                except ValueError:
                    pass
        priksa(f"cathetan JSON tanpa pitakon/kuki {backend}",
               len(baris_json) >= 3 and RAHASIA not in log
               and any(x.get("dalan") == "/" and x.get("kode") == 200
                       for x in baris_json),
               log[:1000])
        priksa(f"kahanan_json sehat/siyap {backend}",
               kode_sehat == 200 and sehat.get("sehat") is True
               and sehat.get("siyap") is True, (kode_sehat, sehat))
        priksa(f"metrik_json wujud {backend}",
               kode_metrik == 200 and metrik.get("panjaluk", 0) >= 2
               and isinstance(metrik.get("saben_kode"), dict)
               and "sambungan_aktif" in metrik
               and "rata_milidhetik" in metrik
               and "paling_suwe_milidhetik" in metrik,
               (kode_metrik, metrik))
    priksa("metrik panjaluk/saben_kode rust padha asli",
           asil["rust"][3].get("panjaluk") == asil["asli"][3].get("panjaluk")
           and asil["rust"][3].get("saben_kode") == asil["asli"][3].get("saben_kode"),
           (asil["rust"][3], asil["asli"][3]))


def bageyan_mandheg_rapi(k):
    if not sys.platform.startswith("linux"):
        lewati("mandheg rapi SIGTERM/SIGINT", "dudu Linux")
        return
    for backend, sinyal, jeneng_sinyal in (
            ("asli", signal.SIGTERM, "SIGTERM"),
            ("asli", signal.SIGINT, "SIGINT"),
            ("rust", signal.SIGTERM, "SIGTERM")):
        s = k.uripake("server", backend,
                      {"BEBAR_UJI": "64", "LAJU_UJI": "100000",
                       "TERUS_UJI": "100", "MENENG_UJI": "60",
                       "CATHETAN_UJI": "0"})
        if s is None:
            lewati(f"mandheg rapi {jeneng_sinyal} {backend}", "server ora urip")
            continue
        kli = Klien(s.port)
        try:
            kli.kirim(panjaluk("GET", "/?jeneng=mandheg"))
            kode = kli.waca()[0]
            wiwit = time.monotonic()
            kode_metu, log = s.mandheg(sinyal=sinyal, wektu=10)
            suwene = time.monotonic() - wiwit
        finally:
            kli.tutup()
            if s.proses.poll() is None:
                s.mandheg()
        priksa(f"mandheg rapi {jeneng_sinyal} {backend} metu 0 dhewe",
               kode == 200 and kode_metu == 0 and suwene < 9
               and "mandheg rapi rampung" in log,
               (kode, kode_metu, suwene, log[:500]))


def bageyan_tcp(k):
    asil = {}
    for backend in ("rust", "asli"):
        binari = k.binari.get(("tcp", backend))
        if binari is None:
            lewati(f"TCP mentah {backend}", "kompile gagal")
            continue
        env = dict(k.env_jalan, PORT_UJI=str(port_kosong()))
        asil[backend] = lakokake_aman([binari], k.w, env, wektu=15)
    if len(asil) == 2:
        # Stderr ngemot port bebas sing beda saben backend;
        # normalake nomer port sadurunge dibandhingake.
        normal = {b: (v[0], v[1], re.sub(rb":\d+:", b":PORT:", v[2]))
                  for b, v in asil.items()}
        priksa("TCP mentah echo/tutup kaping pindho/putus rust padha asli",
               normal["rust"] == normal["asli"] and asil["asli"][0] == 0
               and b"HASIL: LULUS" in asil["asli"][1]
               and "server nampa: halo é😀".encode() in asil["asli"][1]
               and b"tampa bener sawise tutup false" in asil["asli"][1],
               asil)


def bageyan_ts(k):
    alat = shutil.which("node") or shutil.which("bun")
    asil = {}
    for backend in ("rust", "asli"):
        binari = k.binari.get(("ts", backend))
        if binari is None:
            lewati(f"ts_ {backend}", "kompile gagal")
            continue
        d = k.w / "ts" / backend
        (d / "pambantu.ts").write_text(TS_PAMBANTU, encoding="utf-8")
        (d / "utama.ts").write_text(TS_UTAMA, encoding="utf-8")
        (d / "package.json").write_text('{"type": "module"}\n', encoding="utf-8")
        if alat:
            r = lakokake([binari], d, k.env_jalan, wektu=120)
            asil[backend] = (r.returncode, r.stdout, r.stderr)
            utama_js = (d / "utama.js").read_text(encoding="utf-8") \
                if (d / "utama.js").is_file() else ""
            priksa(f"ts_ kompile .ts import relatif ditulis ulang .js {backend}",
                   r.returncode == 0 and '"./pambantu.js"' in utama_js
                   and ".ts\"" not in utama_js and "halo Arin" in r.stdout.decode(
                       "utf-8", "replace"),
                   (r.stdout, r.stderr, utama_js))
        # Tanpa alat: PATH mung wadhah kosong, galat kudu cetha lan
        # bukak_browser ora sah tetep ditolak tanpa mbukak apa-apa.
        kosong = d / "path-kosong"
        kosong.mkdir(exist_ok=True)
        env_kosong = dict(k.env_jalan, PATH=str(kosong))
        r = lakokake([binari], d, env_kosong, wektu=60)
        weton = r.stdout.decode("utf-8", "replace")
        priksa(f"ts_ tanpa Node/Bun galat cetha {backend}",
               r.returncode == 0 and "kasedhiya false false" in weton
               and "rakit pambantu galat kosong false" in weton
               and "GALAT" in weton, (r.stdout, r.stderr))
        priksa(f"bukak_browser URL ora sah ditolak {backend}",
               weton.count("ditolak true") == 5, weton)
    if not alat:
        lewati("ts_ kompile .ts nganggo Node/Bun", "node lan bun ora ana ing PATH")
    elif len(asil) == 2:
        priksa("ts_ kasedhiya/alat konsisten rust padha asli",
               asil["rust"] == asil["asli"] and asil["asli"][0] == 0, asil)



def bageyan_berkas_ilang(k, sumber_server, sumber_ts):
    for ilang, sumber in (("web/asli.jowo", sumber_server),
                          ("web/ts_asli.jowo", sumber_ts)):
        salinan = k.w / ("pustaka-ilang-" + ilang.replace("/", "-"))
        shutil.copytree(OYOD / "pustaka", salinan)
        (salinan / ilang).unlink()
        binari, r = k.kompile("ilang-" + ilang.replace("/", "-"), "asli",
                              sumber, pustaka=salinan)
        weton = (r.stdout + r.stderr).decode("utf-8", "replace")
        priksa(f"{ilang} ilang kompile asli gagal cetha nyebut dalan",
               r.returncode != 0 and ilang in weton, weton[-1500:])


def bageyan_pe_qemu(k, sumber_tcp):
    contoh = OYOD / "uji" / "fixtures" / "contoh-lama" / "tahap3c_web" / "utama.jowo"
    wine = shutil.which("wine")
    if not wine:
        lewati("tahap3c PE/Wine server+TCP mode ganda", "wine ora ana")
    else:
        d = k.w / "pe"
        d.mkdir(exist_ok=True)
        exe = d / "tahap3c_web.exe"
        r = lakokake([JOWO, "--backend=asli", "--target", "x86_64-pc-windows-gnu",
                      "-o", exe, contoh], d, k.env_asli)
        prefix = Path(os.environ.get(
            "JOWO_PE_WINEPREFIX",
            Path.home() / ".cache" / "jowo-pe-uji" / "wineprefix"))
        env_wine = dict(k.env_jalan, WINEPREFIX=str(prefix), WINEDEBUG="-all",
                        JOWO_UJI_PORT=str(port_kosong()))
        kode2, weton2, galat2 = lakokake_aman([wine, exe], d, env_wine, wektu=180) \
            if r.returncode == 0 else (None, b"", b"")
        priksa("contoh tahap3c_web PE ing Wine mandheg dhewe HASIL LULUS",
               r.returncode == 0 and kode2 == 0 and b"HASIL: LULUS" in weton2,
               f"kompile={r.stdout!r} {r.stderr!r}\nwine kode={kode2} {weton2[:1500]!r} {galat2[:500]!r}")
        exe_tcp = d / "tcp.exe"
        r = lakokake([JOWO, "--backend=asli", "--target", "x86_64-pc-windows-gnu",
                      "-o", exe_tcp, sumber_tcp], d, k.env_asli)
        env_tcp = dict(env_wine, PORT_UJI=str(port_kosong()))
        kode2, weton2, galat2 = lakokake_aman([wine, exe_tcp], d, env_tcp, wektu=120) \
            if r.returncode == 0 else (None, b"", b"")
        priksa("TCP mentah PE ing Wine HASIL LULUS",
               r.returncode == 0 and kode2 == 0 and b"HASIL: LULUS" in weton2,
               f"kompile={r.stdout!r} {r.stderr!r}\nwine kode={kode2} {weton2[:1500]!r} {galat2[:500]!r}")

    qemu = shutil.which("qemu-aarch64") or shutil.which("qemu-aarch64-static")
    if not qemu:
        lewati("tahap3c aarch64/qemu server+TCP lokal", "qemu-aarch64 ora ana")
        return
    d = k.w / "aarch64"
    d.mkdir(exist_ok=True)
    binari_tcp = d / "tcp-aarch64"
    r = lakokake([JOWO, "--backend=asli", "--target", "aarch64-unknown-linux-gnu",
                  "-o", binari_tcp, sumber_tcp], d, k.env_asli)
    env_tcp = dict(k.env_jalan, PORT_UJI=str(port_kosong()))
    kode2, weton2, galat2 = lakokake_aman([qemu, binari_tcp], d, env_tcp, wektu=30) \
        if r.returncode == 0 else (None, b"", b"")
    priksa("TCP mentah aarch64 ing qemu HASIL LULUS",
           r.returncode == 0 and kode2 == 0 and b"HASIL: LULUS" in weton2,
           f"kompile={r.stdout!r} {r.stderr!r}\nqemu kode={kode2} {weton2[:1500]!r} {galat2[:500]!r}")

    binari_server = d / "tahap3c_web-aarch64"
    r = lakokake([JOWO, "--backend=asli", "--target", "aarch64-unknown-linux-gnu",
                  "-o", binari_server, contoh], d, k.env_asli)
    if r.returncode != 0:
        priksa("contoh tahap3c_web aarch64 server lokal ing qemu", False,
               r.stdout + r.stderr)
        return
    port = port_kosong()
    env_server = dict(k.env_jalan, JOWO_UJI_PORT=str(port))
    proses = subprocess.Popen([qemu, str(binari_server), "server"], cwd=d,
                              env=env_server, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT)
    try:
        kode, isi = 0, b""
        tenggat = time.monotonic() + 20
        while time.monotonic() < tenggat and proses.poll() is None:
            try:
                kode, _, isi = njaluk_mentah(
                    port, panjaluk("GET", "/karyawan/7"), wektu=3)
                break
            except OSError:
                time.sleep(0.1)
        priksa("contoh tahap3c_web aarch64 server lokal ing qemu",
               kode == 200 and b'"id":"7"' in isi, (kode, isi[:200]))
    finally:
        if proses.poll() is None:
            proses.terminate()
            try:
                proses.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proses.kill()
                proses.wait(timeout=5)


def main():
    if not JOWO.is_file():
        print(f"jowo ora ana: {JOWO}")
        return 2
    with tempfile.TemporaryDirectory(prefix="jowo-tahap3c-") as td:
        w = Path(td)
        jebakan = w / "jebakan"
        jebakan.mkdir()
        cathetan = w / "jebakan.log"
        for jeneng in ("rustc", "cc", "gcc", "clang", "as", "ld"):
            skrip = jebakan / jeneng
            skrip.write_text(f"#!/bin/sh\necho {jeneng} >> {cathetan}\nexit 99\n")
            skrip.chmod(0o755)
        rustc = shutil.which("rustc") or str(Path.home() / ".cargo" / "bin" / "rustc")
        env_dhasar = dict(os.environ, JOWO_PUSTAKA=str(OYOD / "pustaka"))
        env_rust = dict(env_dhasar, PATH=os.pathsep.join(
            [str(Path(rustc).parent), "/usr/bin", "/bin"]))
        env_asli = dict(env_dhasar, PATH=str(jebakan))
        k = Konteks(w, env_dhasar, env_rust, env_asli)

        sumber = {}
        for jeneng, isi in (("server", SERVER_HTTP), ("situs", SERVER_SITUS),
                            ("tcp", PROGRAM_TCP), ("ts", PROGRAM_TS)):
            dalan = w / f"{jeneng}.jowo"
            dalan.write_text(isi, encoding="utf-8")
            sumber[jeneng] = dalan

        try:
            r = lakokake([JOWO, "hansip", sumber["server"]], w, env_rust, wektu=120)
            priksa("hansip program web sah",
                   r.returncode == 0 and b"Hansip: aman" in r.stdout,
                   r.stdout + r.stderr)

            for jeneng in ("server", "situs", "tcp", "ts"):
                for backend in ("rust", "asli"):
                    binari, r = k.kompile(jeneng, backend, sumber[jeneng])
                    priksa(f"kompile {jeneng} backend {backend}",
                           r.returncode == 0, r.stdout + r.stderr)
                    k.binari[(jeneng, backend)] = binari if r.returncode == 0 else None

            for jeneng_bageyan, fungsi in (
                    ("http", lambda: bageyan_http(k)),
                    ("situs", lambda: bageyan_situs(k)),
                    ("wates", lambda: bageyan_wates(k)),
                    ("cathetan/metrik", lambda: bageyan_cathetan_metrik(k)),
                    ("mandheg rapi", lambda: bageyan_mandheg_rapi(k)),
                    ("tcp", lambda: bageyan_tcp(k)),
                    ("ts", lambda: bageyan_ts(k)),
                    ("berkas ilang",
                     lambda: bageyan_berkas_ilang(k, sumber["server"], sumber["ts"])),
                    ("pe/qemu", lambda: bageyan_pe_qemu(k, sumber["tcp"])),
            ):
                try:
                    fungsi()
                except Exception as e:
                    priksa(f"bageyan {jeneng_bageyan} ora ambruk", False, repr(e))
                finally:
                    k.resikake_server()

            priksa("backend asli ora ngundang rustc/cc/gcc/clang/as/ld",
                   not cathetan.exists() or cathetan.read_text() == "",
                   cathetan.read_text() if cathetan.exists() else "")
        finally:
            k.resikake_server()

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus, {len(GAGAL)} gagal, "
          f"{len(LEWATI)} dilewati"
          + (f"; gagal: {GAGAL}" if GAGAL else "")
          + (f"; dilewati: {LEWATI}" if LEWATI else ""))
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
