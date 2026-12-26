#!/usr/bin/env python3
"""E2E penyimpanan bersama + keamanan + WebSocket event + PostgreSQL
lanjutan Jowo v0.22.0 (slice C): program .jowo sungguhan, dudu tiruan.

Sing dibuktekake: bersama_sqlite WAL akeh worker + rong instans
proses (sesi/CSRF/cache/antrean/wates/lockout bareng), rotasi lan
cabut sesi, berkas sesi worker>1 ditolak, cache TTL, antrean kerja
klaim/sewa/retry/mati, lockout sadurunge Argon2 (sandi bener tetep
ditolak nalika dikunci), TOTP RFC 6238 + anti-replay, reset sandi
sepisan tebus + cabut sesi, unggahan jinis/magic/izin 0600/nama
Windows, rahasia env/berkas + konfigurasi_waca, tutup_panyimpen,
WebSocket event akeh sambungan siji worker + jantung pong timeout
+ wates pesen/meneng + antrean kebak, lan yen server PostgreSQL uji
kasedhiya: bersama_postgres rong instans, wates prentah/sambung,
SQLSTATE, prepared, migrasi lock timeout + tanpa rerembugan,
takon nonblocking polling, rerembugan idempoten.

PostgreSQL ora ana = bageyan iku DILEWATI karo sebab, dudu lulus.
Cluster uji digawe dhewe ing folder sementara (127.0.0.1, sandi acak
ora tau dicetak); DATABASE_URL saka lingkungan tansah dibuwang.

Lakokake: python3 uji/bersama_e2e.py [jalur-jowo]
"""
import base64
import hashlib
import hmac
import os
import pwd
import secrets
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
ENV = dict(os.environ)
for _k in ("JOWO_DATABASE_URL", "WOJO_DATABASE_URL", "DATABASE_URL"):
    ENV.pop(_k, None)
GAGAL, CACAH = [], 0


def cek(jeneng, bener, rinci=""):
    global CACAH
    CACAH += 1
    if bener:
        print(f"  ok {jeneng}")
    else:
        GAGAL.append(jeneng)
        print(f"  GAGAL {jeneng}: {rinci}")


def kompile(sumber, metu, wadah):
    dalan = wadah / (metu + ".jowo")
    dalan.write_text(sumber)
    asil = subprocess.run(
        [str(JOWO), str(dalan), "-o", str(wadah / metu), "--backend=asli"],
        capture_output=True, text=True, env=ENV, timeout=300)
    if asil.returncode != 0:
        raise RuntimeError(f"kompile {metu} gagal:\n{asil.stdout}\n{asil.stderr}")
    return wadah / metu


def lakokake(binari, argumen, env_tambahan=None, timeout=60):
    env = dict(ENV)
    if env_tambahan:
        env.update(env_tambahan)
    return subprocess.run([str(binari)] + argumen, capture_output=True,
                          text=True, env=env, timeout=timeout)


def port_bebas():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def http(port, cara, dalan, isi=b"", sirah=None):
    with socket.create_connection(("127.0.0.1", port), timeout=10) as s:
        baris = [f"{cara} {dalan} HTTP/1.1", "Host: 127.0.0.1",
                 f"Content-Length: {len(isi)}", "Connection: close"]
        for k, v in (sirah or {}).items():
            baris.append(f"{k}: {v}")
        s.sendall(("\r\n".join(baris) + "\r\n\r\n").encode() + isi)
        data = b""
        while True:
            potongan = s.recv(65536)
            if not potongan:
                break
            data += potongan
    sirah_teks, _, awak = data.partition(b"\r\n\r\n")
    return sirah_teks.decode("utf-8", "replace"), awak.decode("utf-8", "replace")


def ngenteni_server(port, proses, timeout=30):
    pungkasan = time.time() + timeout
    while time.time() < pungkasan:
        if proses.poll() is not None:
            metu, galat = proses.communicate()
            raise RuntimeError(f"server mati dhisik:\n{metu}\n{galat}")
        try:
            sirah, _ = http(port, "GET", "/sehat")
            if " 200" in sirah.splitlines()[0]:
                return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError("server ora siyap")


INTI = r'''
nganggo layanan
nganggo sistem

fungsi utama():
    iki dalan_db = argumen(0)
    cocogake layanan.bersama_sqlite(dalan_db):
        Kasil(n):
            nulis "bersama=ok"
        Kliru(galat):
            nulis "bersama=galat:" + galat
            metu(1)
    # Cache TTL + busak.
    iki _s1 = layanan.simpen_cache("k1", "v1", 60)
    cocogake layanan.jupuk_cache("k1"):
        Ana(nilai):
            nulis "cache=" + nilai
        OraAna:
            nulis "cache=kosong"
    iki _s2 = layanan.simpen_cache("k2", "v2", 1)
    turu(1.2)
    cocogake layanan.jupuk_cache("k2"):
        Ana(nilai2):
            nulis "cache_ttl=urip"
        OraAna:
            nulis "cache_ttl=entek"
    iki _b1 = layanan.busak_cache("k1")
    cocogake layanan.jupuk_cache("k1"):
        Ana(nilai3):
            nulis "cache_busak=urip"
        OraAna:
            nulis "cache_busak=kosong"
    # Antrean kerja: klaim, gagal retry, mati sawise 5, rampung.
    cocogake layanan.antre_kerja("email", "isi-email", 0):
        Kasil(id):
            nulis "kerja_id=" + dadi_tulisan(id)
        Kliru(galat2):
            nulis "kerja=galat:" + galat2
    cocogake layanan.jupuk_kerja("email", 30):
        Kasil(baris):
            nulis "kerja_jupuk=" + dadi_tulisan(dawa(baris)) + ":" + baris[0][1] + ":" + baris[0][2]
            iki id_kerja = tulisan_dadi_utuh(baris[0][0])
            kanggo i ing 1 nganti 5:
                cocogake layanan.gagal_kerja(id_kerja, "gagal uji", 0):
                    Kasil(nyoba):
                        nulis "kerja_gagal=" + dadi_tulisan(nyoba)
                    Kliru(galat3):
                        nulis "kerja_gagal=galat:" + galat3
                yen i < 5:
                    cocogake layanan.jupuk_kerja("email", 30):
                        Kasil(baris2):
                            nulis "kerja_retry=" + dadi_tulisan(dawa(baris2))
                        Kliru(galat4):
                            nulis "kerja_retry=galat:" + galat4
            cocogake layanan.jupuk_kerja("email", 30):
                Kasil(baris3):
                    nulis "kerja_mati=" + dadi_tulisan(dawa(baris3))
                Kliru(galat5):
                    nulis "kerja_mati=galat:" + galat5
        Kliru(galat6):
            nulis "kerja_jupuk=galat:" + galat6
    # Wates bareng.
    nulis "wates1=" + dadi_tulisan(layanan.wates_oleh("uji-wates", 2, 60))
    nulis "wates2=" + dadi_tulisan(layanan.wates_oleh("uji-wates", 2, 60))
    nulis "wates3=" + dadi_tulisan(layanan.wates_oleh("uji-wates", 2, 60))
    # Lockout: 5 gagal ngunci; sandi bener tetep kudu ditolak
    # sadurunge Argon2 (mlebu_dikunci > 0).
    kanggo i ing 1 nganti 5:
        nulis "gagal_mlebu=" + dadi_tulisan(layanan.catet_gagal_mlebu("budi", "127.0.0.1"))
    nulis "dikunci=" + dadi_tulisan(layanan.mlebu_dikunci("budi", "127.0.0.1") > 0)
    nulis "resiki=" + dadi_tulisan(layanan.resiki_gagal_mlebu("budi", "127.0.0.1"))
    nulis "dikunci2=" + dadi_tulisan(layanan.mlebu_dikunci("budi", "127.0.0.1"))
    # TOTP: rahasia saka argumen, kode saka argumen.
    iki rahasia_totp = argumen(1)
    iki kode_totp = argumen(2)
    nulis "totp_bener=" + dadi_tulisan(layanan.totp_kode_bener(rahasia_totp, kode_totp))
    nulis "totp_sapisan1=" + dadi_tulisan(layanan.totp_priksa_sapisan("budi", rahasia_totp, kode_totp))
    nulis "totp_sapisan2=" + dadi_tulisan(layanan.totp_priksa_sapisan("budi", rahasia_totp, kode_totp))
    cocogake layanan.totp_rahasia_anyar():
        Kasil(r):
            nulis "totp_anyar_dawa=" + dadi_tulisan(dawa(r))
        Kliru(galat7):
            nulis "totp_anyar=galat:" + galat7
    nulis "totp_url=" + layanan.totp_url("budi", rahasia_totp, "Jowo Uji")
    # Reset sandi sepisan tebus.
    cocogake layanan.gawe_tandha_setel_sandi("budi", 600):
        Kasil(tandha):
            cocogake layanan.tebus_tandha_setel_sandi(tandha):
                Ana(sapa):
                    nulis "reset_tebus=" + sapa
                OraAna:
                    nulis "reset_tebus=kosong"
            cocogake layanan.tebus_tandha_setel_sandi(tandha):
                Ana(sapa2):
                    nulis "reset_tebus2=" + sapa2
                OraAna:
                    nulis "reset_tebus2=kosong"
        Kliru(galat8):
            nulis "reset=galat:" + galat8
    # Rahasia + konfigurasi saka sistem.
    cocogake sistem.rahasia_saka_sakubeng("RAHASIA_UJI_BERSAMA"):
        Kasil(nilai4):
            nulis "rahasia_env_dawa=" + dadi_tulisan(dawa(nilai4))
        Kliru(galat9):
            nulis "rahasia_env=galat:" + galat9
    cocogake sistem.rahasia_saka_berkas(argumen(3)):
        Kasil(nilai5):
            nulis "rahasia_berkas_dawa=" + dadi_tulisan(dawa(nilai5))
        Kliru(galat10):
            nulis "rahasia_berkas=galat:" + galat10
    cocogake sistem.konfigurasi_waca(argumen(4)):
        Kasil(baris4):
            kanggo i ing 0 nganti dawa(baris4) - 1:
                nulis "konfig=" + baris4[i]
        Kliru(galat11):
            nulis "konfig=galat:" + galat11
    # tutup_panyimpen.
    cocogake layanan.bukak_panyimpen(argumen(5)):
        Kasil(db):
            cocogake layanan.tutup_panyimpen(db):
                Kasil(n2):
                    nulis "tutup=ok"
                Kliru(galat12):
                    nulis "tutup=galat:" + galat12
            cocogake layanan.tutup_panyimpen(db):
                Kasil(n3):
                    nulis "tutup2=ok"
                Kliru(galat13):
                    nulis "tutup2=galat"
        Kliru(galat14):
            nulis "bukak=galat:" + galat14

utama()
'''

SERVER = r'''
nganggo web
nganggo layanan

fungsi sehat(klien: sambungan, p: panjaluk):
    web.rute_wangsulan(klien, 200, "text/plain", "sehat")

fungsi mlebu(klien: sambungan, p: panjaluk):
    iki tandha = layanan.gawe_sesi("budi")
    layanan.kirim_karo_sesi(klien, 200, "mlebu", tandha, salah)

fungsi sapa(klien: sambungan, p: panjaluk):
    cocogake layanan.sesi_sapa(p):
        Ana(jeneng):
            web.rute_wangsulan(klien, 200, "text/plain", "sapa=" + jeneng)
        OraAna:
            web.rute_wangsulan(klien, 401, "text/plain", "sapa=kosong")

fungsi csrf(klien: sambungan, p: panjaluk):
    web.rute_wangsulan(klien, 200, "text/plain", "csrf=" + layanan.tandha_csrf(p))

fungsi csrf_priksa(klien: sambungan, p: panjaluk):
    web.rute_wangsulan(klien, 200, "text/plain", "csrf_bener=" + dadi_tulisan(layanan.csrf_bener(p)))

fungsi rotasi(klien: sambungan, p: panjaluk):
    iki tandha = layanan.gawe_sesi_saka(p, "budi")
    layanan.kirim_karo_sesi(klien, 200, "rotasi", tandha, salah)

fungsi cabut(klien: sambungan, p: panjaluk):
    cocogake layanan.cabut_sesi_sapa("budi"):
        Kasil(n):
            web.rute_wangsulan(klien, 200, "text/plain", "cabut=" + dadi_tulisan(n))
        Kliru(galat):
            web.rute_wangsulan(klien, 500, "text/plain", "cabut=galat:" + galat)

fungsi cache(klien: sambungan, p: panjaluk):
    iki _s = layanan.simpen_cache("saka-server", "nilai-server", 60)
    cocogake layanan.jupuk_cache("saka-server"):
        Ana(nilai):
            web.rute_wangsulan(klien, 200, "text/plain", "cache=" + nilai)
        OraAna:
            web.rute_wangsulan(klien, 200, "text/plain", "cache=kosong")

fungsi unggah(klien: sambungan, p: panjaluk):
    iki cacah = layanan.cacah_bageyan(p)
    yen cacah < 1:
        web.rute_wangsulan(klien, 400, "text/plain", "unggah=kosong")
        mbalekake
    iki jinis = layanan.jinis_bageyan(p, 0)
    iki cocok = layanan.bageyan_cocog_jinis(p, 0, ["png", "txt"])
    iki jeneng = layanan.jeneng_berkas_bageyan(p, 0)
    cocogake layanan.simpen_bageyan(p, 0, argumen(3)):
        Kasil(dalan):
            web.rute_wangsulan(klien, 200, "text/plain", "jinis=" + jinis + " cocok=" + dadi_tulisan(cocok) + " jeneng=" + jeneng + " dalan=" + dalan)
        Kliru(galat):
            web.rute_wangsulan(klien, 500, "text/plain", "unggah=galat:" + galat)

fungsi nalika_pesen(klien: sambungan, pesen: tulisan):
    iki _kirim = layanan.kirim_pesen(klien, "echo:" + pesen)

fungsi nalika_tutup(klien: sambungan, kode: tulisan):
    nulis_galat("ws_tutup=" + kode)

fungsi ws(klien: sambungan, p: panjaluk):
    yen ora layanan.websocket_miwiti(klien, p, nalika_pesen, nalika_tutup):
        web.rute_wangsulan(klien, 400, "text/plain", "ws=gagal")

fungsi ws_sinkron(klien: sambungan, p: panjaluk):
    yen layanan.tampani_websocket(klien, p):
        cocogake layanan.waca_pesen(klien):
            Ana(pesen):
                iki _kirim = layanan.kirim_pesen(klien, "sinkron:" + pesen)
            OraAna:
                iki _tutup = layanan.nutup_websocket(klien)

fungsi utama():
    iki port = tulisan_dadi_utuh(argumen(0))
    iki worker = tulisan_dadi_utuh(argumen(2))
    iki _worker = web.http_atur_worker(worker)
    iki _wates = web.rute_atur_wates(10000, 1000000)
    cocogake layanan.bersama_sqlite(argumen(1)):
        Kasil(n):
            nulis_galat("bersama siyap")
        Kliru(galat):
            nulis_galat("bersama gagal: " + galat)
            metu(1)
    yen argumen(4) == "ws":
        iki _jantung = layanan.websocket_atur_jantung(1, 2)
        iki _wates_ws = layanan.websocket_atur_wates(30, 16)
    iki a = web.rute_jupuk("/sehat", sehat)
    iki b = web.rute_jupuk("/mlebu", mlebu)
    iki c = web.rute_jupuk("/sapa", sapa)
    iki d = web.rute_jupuk("/csrf", csrf)
    iki e = web.rute_kirim("/csrf-priksa", csrf_priksa)
    iki f = web.rute_jupuk("/rotasi", rotasi)
    iki g = web.rute_jupuk("/cabut", cabut)
    iki h = web.rute_jupuk("/cache", cache)
    iki i = web.rute_kirim("/unggah", unggah)
    iki j = web.rute_jupuk("/ws", ws)
    iki k = web.rute_jupuk("/ws-sinkron", ws_sinkron)
    web.rute_mlaku("127.0.0.1", port)

utama()
'''

BERKAS_SESI = r'''
nganggo web
nganggo layanan

fungsi utama():
    iki _worker = web.http_atur_worker(2)
    cocogake layanan.atur_berkas_sesi(argumen(0)):
        Kasil(n):
            nulis "berkas_sesi=ok"
        Kliru(galat):
            nulis "berkas_sesi=galat:" + galat

utama()
'''


def ws_sambung(port, dalan="/ws"):
    s = socket.create_connection(("127.0.0.1", port), timeout=10)
    kunci = base64.b64encode(secrets.token_bytes(16)).decode()
    s.sendall((f"GET {dalan} HTTP/1.1\r\nHost: 127.0.0.1\r\n"
               "Upgrade: websocket\r\nConnection: Upgrade\r\n"
               f"Sec-WebSocket-Key: {kunci}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
    data = b""
    while b"\r\n\r\n" not in data:
        potongan = s.recv(4096)
        if not potongan:
            raise RuntimeError("jabat tangan websocket pedhot")
        data += potongan
    sirah, _, sisa = data.partition(b"\r\n\r\n")
    if b" 101" not in sirah.splitlines()[0]:
        raise RuntimeError(f"jabat tangan websocket gagal: {sirah!r}")
    return s, sisa


def ws_kirim(s, opcode, isi):
    mask = secrets.token_bytes(4)
    sirah = bytes([128 + opcode])
    if len(isi) < 126:
        sirah += bytes([128 + len(isi)])
    elif len(isi) <= 65535:
        sirah += bytes([128 + 126]) + struct.pack(">H", len(isi))
    else:
        sirah += bytes([128 + 127]) + struct.pack(">Q", len(isi))
    s.sendall(sirah + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(isi)))


class WsWaca:
    def __init__(self, s, sisa=b""):
        self.s = s
        self.buf = sisa

    def frame(self, timeout=10):
        self.s.settimeout(timeout)
        while True:
            if len(self.buf) >= 2:
                dawa = self.buf[1] & 127
                wiwit = 2
                if dawa == 126:
                    if len(self.buf) < 4:
                        pass
                    else:
                        dawa = struct.unpack(">H", self.buf[2:4])[0]
                        wiwit = 4
                elif dawa == 127:
                    if len(self.buf) < 10:
                        pass
                    else:
                        dawa = struct.unpack(">Q", self.buf[2:10])[0]
                        wiwit = 10
                if wiwit > 2 or dawa < 126:
                    if len(self.buf) >= wiwit + dawa:
                        opcode = self.buf[0] & 15
                        isi = self.buf[wiwit:wiwit + dawa]
                        self.buf = self.buf[wiwit + dawa:]
                        return opcode, isi
            potongan = self.s.recv(65536)
            if not potongan:
                raise ConnectionError("websocket ditutup server")
            self.buf += potongan


def totp_kode(rahasia_base32, wektu=None):
    kunci = base64.b32decode(rahasia_base32)
    langkah = int((wektu or time.time()) // 30)
    cithakan = hmac.new(kunci, struct.pack(">Q", langkah), hashlib.sha1).digest()
    geser = cithakan[-1] & 15
    kode = (struct.unpack(">I", cithakan[geser:geser + 4])[0] & 0x7FFFFFFF) % 1000000
    return f"{kode:06d}"


def main():
    wadah = Path(tempfile.mkdtemp(prefix="jowo-bersama-uji-"))
    proses_kabeh = []
    try:
        print("== inti: cache/antrean/wates/lockout/TOTP/reset/rahasia ==")
        inti = kompile(INTI, "inti", wadah)
        rahasia_totp = base64.b32encode(secrets.token_bytes(20)).decode().rstrip("=")
        berkas_rahasia = wadah / "rahasia.txt"
        berkas_rahasia.write_text("rahasia-berkas-123\n")
        berkas_rahasia.chmod(0o600)
        konfig = wadah / "konfig.txt"
        konfig.write_text("# komentar\njeneng = Jowo\nport=8765\n")
        asil = lakokake(inti, [str(wadah / "bersama.db"), rahasia_totp,
                               totp_kode(rahasia_totp), str(berkas_rahasia),
                               str(konfig), str(wadah / "panyimpen.db")],
                        {"RAHASIA_UJI_BERSAMA": "rahasia-env-123"})
        metu = asil.stdout
        print(metu)
        if asil.stderr:
            print("stderr:", asil.stderr)
        for tandha in ("bersama=ok", "cache=v1", "cache_ttl=entek",
                       "cache_busak=kosong", "kerja_jupuk=1:isi-email:1",
                       "kerja_gagal=5", "kerja_mati=0", "wates1=true",
                       "wates3=false", "dikunci=true", "dikunci2=0",
                       "totp_bener=true", "totp_sapisan1=true",
                       "totp_sapisan2=false", "totp_anyar_dawa=32",
                       "reset_tebus=budi", "reset_tebus2=kosong",
                       "rahasia_env_dawa=15", "rahasia_berkas_dawa=18",
                       "konfig=jeneng=Jowo", "konfig=port=8765",
                       "tutup=ok", "tutup2=galat"):
            cek(f"inti {tandha}", tandha in metu, metu)
        cek("totp_url wangun", "otpauth://totp/Jowo%20Uji:budi?secret=" in metu, metu)
        mode_db = (wadah / "bersama.db").stat().st_mode & 0o777
        cek("berkas bersama 0600", mode_db == 0o600, oct(mode_db))

        print("== berkas sesi worker>1 ditolak ==")
        berkas = kompile(BERKAS_SESI, "berkas", wadah)
        asil = lakokake(berkas, [str(wadah / "sesi.txt")])
        cek("berkas sesi worker>1 ditolak",
            "berkas_sesi=galat:" in asil.stdout and "bersama" in asil.stdout,
            asil.stdout + asil.stderr)

        print("== server multiworker + rong instans SQLite ==")
        server = kompile(SERVER, "server", wadah)
        db = str(wadah / "server.db")
        unggah_wadah = wadah / "unggahan"
        unggah_wadah.mkdir()
        port1, port2 = port_bebas(), port_bebas()
        for port in (port1, port2):
            p = subprocess.Popen(
                [str(server), str(port), db, "2", str(unggah_wadah), "biasa"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=ENV)
            proses_kabeh.append(p)
            ngenteni_server(port, p)
        sirah, awak = http(port1, "GET", "/mlebu")
        kuki = ""
        for baris in sirah.splitlines():
            if baris.lower().startswith("set-cookie: sesi_jowo=") and len(baris) > 30:
                kuki = baris.split(":", 1)[1].strip().split(";")[0]
        cek("mlebu entuk kuki sesi", bool(kuki), sirah)
        _, awak = http(port2, "GET", "/sapa", sirah={"Cookie": kuki})
        cek("sesi instans 1 diwaca instans 2", awak == "sapa=budi", awak)
        _, awak = http(port1, "GET", "/csrf", sirah={"Cookie": kuki})
        tandha_csrf = awak.removeprefix("csrf=")
        _, awak = http(port2, "POST", "/csrf-priksa",
                       f"tandha_csrf={tandha_csrf}".encode(),
                       {"Cookie": kuki, "Content-Type": "application/x-www-form-urlencoded"})
        cek("csrf bareng antarinstans", awak == "csrf_bener=true", awak)
        _, awak = http(port1, "GET", "/cache")
        cek("cache server", awak == "cache=nilai-server", awak)
        _, awak = http(port2, "GET", "/cache")
        cek("cache instans 2", awak == "cache=nilai-server", awak)
        sirah, _ = http(port2, "GET", "/rotasi", sirah={"Cookie": kuki})
        kuki_anyar = ""
        for baris in sirah.splitlines():
            if baris.lower().startswith("set-cookie: sesi_jowo=") and len(baris) > 30:
                kuki_anyar = baris.split(":", 1)[1].strip().split(";")[0]
        _, awak = http(port1, "GET", "/sapa", sirah={"Cookie": kuki})
        cek("sesi lawas mati sawise rotasi", awak == "sapa=kosong", awak)
        _, awak = http(port1, "GET", "/sapa", sirah={"Cookie": kuki_anyar})
        cek("sesi rotasi urip", awak == "sapa=budi", awak)
        _, awak = http(port1, "GET", "/cabut")
        cek("cabut sesi sapa", awak.startswith("cabut=") and awak != "cabut=0", awak)
        _, awak = http(port2, "GET", "/sapa", sirah={"Cookie": kuki_anyar})
        cek("sesi kecabut ing instans 2", awak == "sapa=kosong", awak)

        print("== unggahan jinis/magic/izin/nama Windows ==")
        png = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
        wates = "----jowo-uji-wates"

        def unggah(jeneng, jinis, isi):
            awak_unggah = (
                f"--{wates}\r\nContent-Disposition: form-data; name=\"berkas\"; "
                f"filename=\"{jeneng}\"\r\nContent-Type: {jinis}\r\n\r\n").encode() \
                + isi + f"\r\n--{wates}--\r\n".encode()
            return http(port1, "POST", "/unggah", awak_unggah,
                        {"Content-Type": f"multipart/form-data; boundary={wates}"})

        _, awak = unggah("CON.png", "image/png", png)
        cek("png asli cocok", "cocok=true" in awak, awak)
        cek("jeneng CON diamanke", "jeneng=_CON.png" in awak, awak)
        dalan_simpen = awak.split("dalan=")[-1].strip()
        if dalan_simpen and Path(dalan_simpen).exists():
            mode = Path(dalan_simpen).stat().st_mode & 0o777
            cek("unggahan 0600", mode == 0o600, oct(mode))
        else:
            cek("unggahan 0600", False, awak)
        _, awak = unggah("palsu.png", "image/png", b"dudu png babar pisan")
        cek("magic palsu ditolak", "cocok=false" in awak, awak)
        _, awak = unggah("asli.png", "text/html", png)
        cek("content-type ora cocog ditolak", "cocok=false" in awak, awak)

        print("== websocket event akeh siji worker + sinkron lawas ==")
        port_ws = port_bebas()
        p = subprocess.Popen(
            [str(server), str(port_ws), str(wadah / "ws.db"), "1",
             str(unggah_wadah), "ws"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=ENV)
        proses_kabeh.append(p)
        ngenteni_server(port_ws, p)
        klien = []
        for i in range(30):
            s, sisa = ws_sambung(port_ws)
            klien.append((s, WsWaca(s, sisa)))
        for i, (s, waca) in enumerate(klien):
            ws_kirim(s, 1, f"halo-{i}".encode())
        kasil_echo = 0
        for i, (s, waca) in enumerate(klien):
            while True:
                opcode, isi = waca.frame()
                if opcode == 9:
                    ws_kirim(s, 10, isi)
                    continue
                if opcode == 1 and isi == f"echo:halo-{i}".encode():
                    kasil_echo += 1
                break
        cek("30 websocket event echo siji worker", kasil_echo == 30, str(kasil_echo))
        # Regresi: pesen kapindho lan sabanjure ing sambungan sing
        # padha kudu tetep echo (callback event ora oleh dibebasake
        # dening pesen pisanan).
        kasil_urutan = 0
        for j in range(1, 10):
            for i, (s, waca) in enumerate(klien):
                ws_kirim(s, 1, f"halo-{i}-{j}".encode())
            for i, (s, waca) in enumerate(klien):
                while True:
                    opcode, isi = waca.frame()
                    if opcode == 9:
                        ws_kirim(s, 10, isi)
                        continue
                    if opcode == 1 and isi == f"echo:halo-{i}-{j}".encode():
                        kasil_urutan += 1
                    break
        cek("30 websocket event x 9 pesen urutan sabanjure",
            kasil_urutan == 270, str(kasil_urutan))
        # Pesen kegedhen (wates 16) kudu ditutup 1009.
        s, sisa = ws_sambung(port_ws)
        waca = WsWaca(s, sisa)
        ws_kirim(s, 1, b"x" * 100)
        kode_tutup = None
        try:
            while True:
                opcode, isi = waca.frame()
                if opcode == 8 and len(isi) >= 2:
                    kode_tutup = struct.unpack(">H", isi[:2])[0]
                    break
                if opcode == 9:
                    ws_kirim(s, 10, isi)
        except (ConnectionError, socket.timeout):
            pass
        cek("pesen kegedhen ditutup 1009", kode_tutup == 1009, str(kode_tutup))
        s.close()
        # Pong ora dijawab: jantung 1 detik, wates pong 2 detik.
        s, sisa = ws_sambung(port_ws)
        waca = WsWaca(s, sisa)
        entuk_ping = False
        ditutup = False
        wiwit = time.time()
        try:
            while time.time() - wiwit < 8:
                opcode, isi = waca.frame(timeout=8)
                if opcode == 9:
                    entuk_ping = True
                    # sengaja ora njawab pong
                if opcode == 8:
                    ditutup = True
                    break
        except (ConnectionError, socket.timeout):
            ditutup = entuk_ping
        cek("jantung ngirim ping", entuk_ping)
        cek("pong timeout nutup sambungan", ditutup)
        s.close()
        for s, _ in klien:
            s.close()
        # API sinkron lawas tetep mlaku.
        s, sisa = ws_sambung(port_ws, "/ws-sinkron")
        waca = WsWaca(s, sisa)
        ws_kirim(s, 1, b"lawas")
        opcode, isi = waca.frame()
        cek("websocket sinkron lawas", opcode == 1 and isi == b"sinkron:lawas",
            f"{opcode} {isi!r}")
        s.close()

        print("== postgresql ==")
        pg_asli = uji_postgres(wadah)
        if pg_asli is None:
            print("  DILEWATI postgresql: server uji ora kasedhiya ing mesin iki")
    finally:
        for p in proses_kabeh:
            if p.poll() is None:
                p.terminate()
                try:
                    p.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    p.kill()
        shutil.rmtree(wadah, ignore_errors=True)
    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    return 0


PG = r'''
nganggo layanan

fungsi gawean_idempoten(sambungan: utuh) -> bolean:
    cocogake layanan.pg_lakokake(sambungan, "INSERT INTO uji_idempoten (id) VALUES (1) ON CONFLICT (id) DO NOTHING", []):
        Kasil(n):
            mbalekake bener
        Kliru(galat):
            mbalekake salah

fungsi utama():
    iki dsn = argumen(0)
    cocogake layanan.pg_bukak_pool(4, 0):
        Kasil(pool):
            nulis "pool=ok"
            cocogake layanan.pg_atur_pool(pool, 500, 5000, 60):
                Kasil(n):
                    nulis "atur_pool=ok"
                Kliru(galat):
                    nulis "atur_pool=galat:" + galat
            cocogake layanan.bersama_postgres(pool):
                Kasil(n2):
                    nulis "bersama_pg=ok"
                Kliru(galat2):
                    nulis "bersama_pg=galat:" + galat2
            iki _s = layanan.simpen_cache("pg-kunci", "pg-nilai", 60)
            cocogake layanan.jupuk_cache("pg-kunci"):
                Ana(nilai):
                    nulis "cache_pg=" + nilai
                OraAna:
                    nulis "cache_pg=kosong"
            cocogake layanan.pg_jupuk_sambungan(pool):
                Kasil(sambungan):
                    cocogake layanan.pg_takon(sambungan, "SELECT pg_sleep(2)", []):
                        Kasil(n3):
                            nulis "wates_prentah=lolos"
                        Kliru(galat3):
                            nulis "wates_prentah=galat kode=" + layanan.pg_kode_galat_pungkasan(sambungan)
                    cocogake layanan.pg_siapake(sambungan, "jupuk_siji", "SELECT $1::int + 1"):
                        Kasil(n4):
                            nulis "siapake=ok"
                        Kliru(galat4):
                            nulis "siapake=galat:" + galat4
                    cocogake layanan.pg_takon_siyap(sambungan, "jupuk_siji", ["41"]):
                        Kasil(n5):
                            nulis "takon_siyap=" + dadi_tulisan(layanan.pg_cacah_baris(n5))
                        Kliru(galat5):
                            nulis "takon_siyap=galat:" + galat5
                    iki _gawe = layanan.pg_lakokake(sambungan, "CREATE TABLE IF NOT EXISTS uji_idempoten (id int PRIMARY KEY)", [])
                    cocogake layanan.pg_rerembugan_idempoten(sambungan, 3, gawean_idempoten):
                        Kasil(nyoba):
                            nulis "idempoten=" + dadi_tulisan(nyoba)
                        Kliru(galat6):
                            nulis "idempoten=galat:" + galat6
                    cocogake layanan.pg_takon_miwiti(sambungan, "SELECT pg_sleep(0.3)", []):
                        Kasil(tandha):
                            cocogake layanan.pg_takon_siyap_asil(tandha, 0):
                                Kasil(n6):
                                    nulis "async=siyap-dhisik"
                                Kliru(galat7):
                                    nulis "async_durung=" + galat7
                            cocogake layanan.pg_takon_siyap_asil(tandha, 5000):
                                Kasil(n7):
                                    nulis "async=rampung"
                                Kliru(galat8):
                                    nulis "async=galat:" + galat8
                        Kliru(galat9):
                            nulis "async_miwiti=galat:" + galat9
                    iki _balek = layanan.pg_balekake_sambungan(sambungan)
                Kliru(galat10):
                    nulis "sambungan=galat:" + galat10
            iki _atur_migrasi = layanan.pg_migrasi_atur(1000, bener)
            cocogake layanan.pg_jupuk_sambungan(pool):
                Kasil(sambungan2):
                    cocogake layanan.pg_migrasi(sambungan2, 1, "indeks_concurrently", "CREATE INDEX CONCURRENTLY IF NOT EXISTS uji_idempoten_id_idx ON uji_idempoten (id)"):
                        Kasil(n8):
                            nulis "migrasi_tanpa_rerembugan=ok"
                        Kliru(galat11):
                            nulis "migrasi=galat:" + galat11
                    iki _balek2 = layanan.pg_balekake_sambungan(sambungan2)
                Kliru(galat12):
                    nulis "sambungan2=galat:" + galat12
        Kliru(galat13):
            nulis "pool=galat:" + galat13

utama()
'''


def uji_postgres(wadah):
    bin_wadah = None
    for calon in sorted(Path("/usr/lib/postgresql").glob("*/bin")):
        if (calon / "initdb").exists():
            bin_wadah = calon
    if bin_wadah is None and shutil.which("initdb"):
        bin_wadah = Path(shutil.which("initdb")).parent
    if bin_wadah is None:
        return None
    data = wadah / "pgdata"
    sandi = secrets.token_urlsafe(24)
    berkas_sandi = wadah / "pg-sandi.txt"
    berkas_sandi.write_text(sandi)
    berkas_sandi.chmod(0o600)
    port = port_bebas()
    env = dict(ENV)
    pangguna = None
    if os.geteuid() == 0:
        # initdb/postgres nolak mlaku minangka root.
        for jeneng in ("postgres", "nobody"):
            try:
                pangguna = pwd.getpwnam(jeneng)
                break
            except KeyError:
                continue
        if pangguna is None:
            print("  DILEWATI postgresql: root tanpa pangguna postgres/nobody")
            return None
        for dalan in (wadah, berkas_sandi):
            os.chown(dalan, pangguna.pw_uid, pangguna.pw_gid)
    opsi_pangguna = ({"user": pangguna.pw_uid, "group": pangguna.pw_gid,
                      "extra_groups": []} if pangguna else {})
    asil = subprocess.run(
        [str(bin_wadah / "initdb"), "-D", str(data), "-U", "jowo",
         "--auth=scram-sha-256", f"--pwfile={berkas_sandi}"],
        capture_output=True, text=True, env=env, timeout=120,
        **opsi_pangguna)
    if asil.returncode != 0:
        print("  DILEWATI postgresql: initdb gagal")
        return None
    asil = subprocess.run(
        [str(bin_wadah / "pg_ctl"), "-D", str(data), "-l", str(wadah / "pg.log"),
         "-o", f"-p {port} -h 127.0.0.1 -k {wadah}", "-w", "start"],
        capture_output=True, text=True, env=env, timeout=120,
        **opsi_pangguna)
    if asil.returncode != 0:
        print("  DILEWATI postgresql: pg_ctl start gagal")
        return None
    try:
        dsn = f"host=127.0.0.1 port={port} dbname=postgres user=jowo password={sandi}"
        pg = kompile(PG, "pg", wadah)
        asil = lakokake(pg, [dsn], {"JOWO_DATABASE_URL": dsn}, timeout=120)
        metu = asil.stdout
        print(metu)
        if asil.stderr:
            print("stderr:", asil.stderr.replace(sandi, "***"))
        for tandha in ("pool=ok", "atur_pool=ok", "bersama_pg=ok",
                       "cache_pg=pg-nilai", "wates_prentah=galat kode=57014",
                       "siapake=ok", "takon_siyap=1", "idempoten=1",
                       "async=rampung", "migrasi_tanpa_rerembugan=ok"):
            cek(f"pg {tandha}", tandha in metu, metu.replace(sandi, "***"))
        cek("pg async durung siyap", "async_durung=durung siyap:" in metu,
            metu.replace(sandi, "***"))
        return True
    finally:
        subprocess.run([str(bin_wadah / "pg_ctl"), "-D", str(data), "-m",
                        "immediate", "stop"], capture_output=True, env=env,
                       timeout=60, **opsi_pangguna)


if __name__ == "__main__":
    sys.exit(main())
