#!/usr/bin/env python3
"""E2E Tahap 3D Jowo v0.9.0: layanan backend asli.

Program sing padha dikompile backend Rust lan backend asli Linux,
wetone dibandhingake persis (kripto vektor, SQLite, Argon2id KDF
ajeg, PKCE, formulir, lolos HTML). Backend asli dikompile kanthi
PATH isi jebakan rustc/cc/gcc/clang/as/ld sing nyathet log lan metu
99; log kudu kosong. Server HTTPS backend asli diuji nganggo klien
Python ssl (sesi/CSRF/multipart/WebSocket echo), klien HTTP aman +
wss backend asli menyang server iku, penolakan CA lan jeneng inang
kliru, OAuth2 mock lokal kabeh flow, PostgreSQL sungguhan yen
server+libpq ana (yen ora, galat libpq ilang sing cetha lan bageyan
sunggunane DILEWATI kanthi sebab), PE/Wine lan aarch64/qemu yen
alate ana, lan berkas logika layanan ilang gagal cetha.
Ora ana internet publik utawa rahasia sungguhan.

Jalankan: python3 uji/tahap3d_e2e.py [jalur-jowo]
"""
import hashlib
import json
import os
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
GAGAL, LEWATI, CACAH = [], [], 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {str(katerangan)[:2000]}"))
    if not kahanan:
        GAGAL.append(jeneng)


def lewati(jeneng, sebab):
    LEWATI.append(jeneng)
    print(f"LEWATI {jeneng}: {sebab}")


def lakokake(prentah, cwd, env, wektu=180):
    return subprocess.run([str(p) for p in prentah], cwd=cwd, env=env,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=wektu)


def port_kosong():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


DIFERENSIAL = r'''
nganggo layanan

fungsi mlaku() -> asil<utuh, tulisan>:
    nulis "sha256", layanan.kripto_sha256("abc")
    nulis "sha512", layanan.kripto_sha512("abc")
    iki kunci_hmac = layanan.base64url_saka_teks("kunci-hmac-uji-123456")
    nulis "hmac", layanan.kripto_hmac_sha256(kunci_hmac, "pesen")?
    nulis "b64", layanan.base64url_saka_teks("Halo, Jowo!"), layanan.teks_saka_base64url("SGFsbywgSm93byE")?
    nulis "heksa", layanan.heksa_saka_teks("Halo"), layanan.teks_saka_heksa("48616c6f")?
    nulis "padha", layanan.padha_ajeg("abc", "abc"), layanan.padha_ajeg("abc", "abd")
    iki kunci = layanan.base64url_saka_teks("kunci-gcm-uji-0123456789abcdef01")
    iki kotak = layanan.kripto_enkripsi(kunci, "cathetan")?
    nulis "gcm wangun", potong_tulisan(kotak, 0, 6), layanan.kripto_dekripsi(kunci, kotak)?
    cocogake layanan.kripto_dekripsi(kunci, kotak + "x"):
        Kasil(x): nulis "gcm rusak lolos"
        Kliru(e): nulis "gcm rusak ditolak"
    iki kotak_k = layanan.kripto_enkripsi_konteks(kunci, "isi", "uji:1")?
    cocogake layanan.kripto_dekripsi_konteks(kunci, kotak_k, "uji:2"):
        Kasil(x): nulis "konteks kliru lolos"
        Kliru(e): nulis "konteks kliru ditolak"
    iki uyah = layanan.base64url_saka_teks("uyah-uji-1234567")
    nulis "kdf", layanan.kripto_kunci_saka_sandi("sandi-uji", uyah)?
    cocogake layanan.sandi_digawe("sandi-uji"):
        Kasil(c): nulis "argon", layanan.sandi_cocog("sandi-uji", c), layanan.sandi_cocog("liya", c), potong_tulisan(c, 0, 10)
        Kliru(e): nulis "argon kliru", e
    nulis "pkce", layanan.oauth2_pkce_tantangan("dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk")?
    nulis "form", layanan.http_form(["jeneng", "Arin Cantik", "kutha", "Solo"])?
    nulis "lolos", layanan.lolos_html("<b>\"x\"</b>")
    iki db = layanan.bukak_panyimpen(":memory:")?
    iki a = layanan.lakokake(db, "CREATE TABLE barang (jeneng TEXT, rega INT)", [])?
    iki b = layanan.lakokake(db, "INSERT INTO barang VALUES (?1, ?2)", ["kopi'; DROP TABLE barang; --", "15000"])?
    iki c = layanan.lakokake(db, "INSERT INTO barang VALUES (?1, ?2)", ["teh", "5000"])?
    iki wiwit = layanan.wiwit_rerembugan(db)?
    iki d = layanan.lakokake(db, "INSERT INTO barang VALUES ('susu', 9000)", [])?
    iki batal = layanan.batalake_rerembugan(db)?
    iki baris = layanan.takon_panyimpen(db, "SELECT jeneng, rega FROM barang ORDER BY rega", [])?
    nulis "sqlite", dawa(baris), baris[0][0], baris[0][1], baris[1][0]
    mbalekake Kasil(0)

cocogake mlaku():
    Kasil(n): nulis "rampung"
    Kliru(e): nulis "KLIRU", e
'''

SERVER = r'''
nganggo layanan
nganggo web

fungsi nangani(klien: sambungan, p: panjaluk):
    iki dalan = web.http_jalur(p)
    yen dalan == "/ws" lan layanan.websocket_ana(p):
        yen layanan.tampani_websocket(klien, p):
            cocogake layanan.waca_pesen(klien):
                Ana(t): iki _k = layanan.kirim_pesen(klien, "echo:" + t)
                OraAna: nulis_galat("ws ora ana")
            iki _t = layanan.nutup_websocket(klien)
        mbalekake
    yen dalan == "/sesi":
        iki tandha = layanan.gawe_sesi("Arin")
        layanan.kirim_karo_sesi(klien, 200, "sesi digawe", tandha, bener)
        mbalekake
    yen dalan == "/sapa":
        cocogake layanan.sesi_sapa(p):
            Ana(s): web.http_kirim_tulisan(klien, 200, "sapa:" + s)
            OraAna: web.http_kirim_tulisan(klien, 401, "ora mlebu")
        mbalekake
    yen dalan == "/csrf":
        iki tandha2 = layanan.tandha_csrf(p)
        web.http_kirim_tulisan(klien, 200, "csrf:" + tandha2)
        mbalekake
    yen dalan == "/priksa-csrf":
        yen layanan.csrf_bener(p):
            web.http_kirim_tulisan(klien, 200, "csrf bener")
        liyane:
            web.http_kirim_tulisan(klien, 403, "csrf kliru")
        mbalekake
    yen dalan == "/unggah":
        yen layanan.cacah_bageyan(p) > 0:
            web.http_kirim_tulisan(klien, 200, layanan.jeneng_bageyan(p, 0) + "=" + layanan.isi_bageyan(p, 0) + "/" + layanan.jeneng_berkas_bageyan(p, 0))
        liyane:
            web.http_kirim_tulisan(klien, 400, "ora ana bageyan")
        mbalekake
    web.http_kirim_tulisan(klien, 200, "halo https")

layanan.layani_https_alamat("127.0.0.1", PORT_GANTI, SERT_GANTI, KUNCI_GANTI, nangani)
'''

KLIEN = r'''
nganggo layanan
fungsi mlaku() -> asil<utuh, tulisan>:
    iki kode = layanan.http_kirim("GET", sakubeng("LAY_URL"), [], "", "")?
    nulis "kode", kode
    nulis "isi", layanan.http_isi_pungkasan()
    iki ws = layanan.websocket_nyambung(sakubeng("LAY_WS"), 5000)?
    iki _k = layanan.websocket_klien_kirim_teks(ws, "halo")?
    nulis "ws", layanan.websocket_klien_waca(ws, 5000)?
    iki _t = layanan.websocket_klien_tutup(ws, 1000)?
    mbalekake Kasil(0)
cocogake mlaku():
    Kasil(n): nulis "rampung"
    Kliru(e): nulis "KLIRU", e
'''

OAUTH = r'''
nganggo layanan
fungsi mlaku() -> asil<utuh, tulisan>:
    iki dhasar = sakubeng("LAY_OAUTH")
    iki verifier = layanan.oauth2_pkce_verifier_anyar()?
    iki tantangan = layanan.oauth2_pkce_tantangan(verifier)?
    iki kahanan = layanan.oauth2_kahanan_anyar()?
    iki nonce = layanan.oauth2_nonce_anyar()?
    iki url = layanan.oauth2_url_idin(dhasar + "/idin", "klien-uji", "http://127.0.0.1:9999/bali", "waca", kahanan, tantangan, nonce)?
    nulis "url", dawa(url) > 0
    iki kode = layanan.oauth2_urai_alih("http://127.0.0.1:9999/bali?code=kode-uji&state=" + kahanan, kahanan)?
    iki token = layanan.oauth2_tukar_kode(dhasar + "/token", "klien-uji", "rahasia-uji", kode, "http://127.0.0.1:9999/bali", verifier)?
    nulis "akses", layanan.oauth2_isi(token, "access_token"), layanan.oauth2_isi_utuh(token, "expires_in")
    iki token2 = layanan.oauth2_kredensial_klien(dhasar + "/token", "klien-uji", "rahasia-uji", "waca")?
    nulis "kredensial", layanan.oauth2_isi(token2, "access_token")
    iki piranti = layanan.oauth2_piranti_wiwit(dhasar + "/piranti", "klien-uji", "rahasia-uji", "waca")?
    nulis "piranti", layanan.oauth2_isi(piranti, "user_code")
    cocogake layanan.oauth2_piranti_takon(dhasar + "/token", "klien-uji", "rahasia-uji", layanan.oauth2_isi(piranti, "device_code")):
        Kasil(t): nulis "piranti token", layanan.oauth2_isi(t, "access_token")
        Kliru(e): nulis "piranti kliru", e
    iki token3 = layanan.oauth2_anyari(dhasar + "/token", "klien-uji", "rahasia-uji", "refresh-uji")?
    nulis "anyari", layanan.oauth2_isi(token3, "access_token")
    nulis "cabut", layanan.oauth2_cabut(dhasar + "/cabut", "klien-uji", "rahasia-uji", "akses-uji", "access_token")?
    iki info = layanan.oauth2_info_panganggo(dhasar + "/info", "akses-uji")?
    nulis "info", layanan.oauth2_isi(info, "name")
    iki panemu = layanan.oauth2_panemu(dhasar)?
    nulis "panemu", layanan.oauth2_isi(panemu, "issuer")
    mbalekake Kasil(0)
cocogake mlaku():
    Kasil(n): nulis "rampung"
    Kliru(e): nulis "KLIRU", e
'''


class MockOAuth(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def kirim(self, obj, kode=200):
        b = json.dumps(obj).encode()
        self.send_response(kode)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        port = self.server.server_port
        if self.path == "/.well-known/openid-configuration":
            self.kirim({"issuer": f"http://127.0.0.1:{port}",
                        "authorization_endpoint": f"http://127.0.0.1:{port}/idin",
                        "token_endpoint": f"http://127.0.0.1:{port}/token"})
        elif self.path == "/info":
            if self.headers.get("Authorization") != "Bearer akses-uji":
                self.kirim({"error": "ora_idin"}, 401)
            else:
                self.kirim({"name": "Arin"})
        else:
            self.kirim({"error": "ora_ana"}, 404)

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        isi = parse_qs(self.rfile.read(n).decode())
        if self.path == "/token":
            grant = isi.get("grant_type", [""])[0]
            if grant == "authorization_code":
                if isi["code"][0] != "kode-uji" or isi["client_secret"][0] != "rahasia-uji" \
                        or len(isi["code_verifier"][0]) < 43:
                    self.kirim({"error": "invalid_grant"}, 400)
                else:
                    self.kirim({"access_token": "akses-uji", "refresh_token": "refresh-uji", "expires_in": 3600})
            elif grant == "client_credentials":
                self.kirim({"access_token": "akses-kredensial", "expires_in": 60})
            elif grant == "urn:ietf:params:oauth:grant-type:device_code":
                self.kirim({"access_token": "akses-piranti", "expires_in": 60})
            elif grant == "refresh_token":
                self.kirim({"access_token": "akses-anyar", "expires_in": 60})
            else:
                self.kirim({"error": "grant_ora_dikenal"}, 400)
        elif self.path == "/piranti":
            self.kirim({"device_code": "piranti-uji", "user_code": "ABCD-EFGH",
                        "verification_uri": "http://127.0.0.1/piranti",
                        "expires_in": 600, "interval": 1})
        elif self.path == "/cabut":
            self.kirim({})
        else:
            self.kirim({"error": "ora_ana"}, 404)


def panjaluk_https(port, dalan, cara="GET", sirah=None, isi=b""):
    ctx = ssl._create_unverified_context()
    with socket.create_connection(("127.0.0.1", port), timeout=10) as mentah:
        with ctx.wrap_socket(mentah, server_hostname="localhost") as s:
            baris = [f"{cara} {dalan} HTTP/1.1", "Host: localhost", "Connection: close"]
            for k, v in (sirah or {}).items():
                baris.append(f"{k}: {v}")
            if isi:
                baris.append(f"Content-Length: {len(isi)}")
            s.sendall(("\r\n".join(baris) + "\r\n\r\n").encode() + isi)
            data = b""
            while True:
                potongan = s.recv(65536)
                if not potongan:
                    break
                data += potongan
    sirah_b, _, awak = data.partition(b"\r\n\r\n")
    return sirah_b.decode("utf-8", "replace"), awak.decode("utf-8", "replace")


def main():
    w = Path(tempfile.mkdtemp(prefix="tahap3d-e2e-"))
    env = dict(os.environ)
    for k in ("JOWO_PUSTAKA", "WOJO_PUSTAKA", "JOWO_BERKAS_CA",
              "JOWO_DATABASE_URL", "DATABASE_URL", "JOWO_LIBPQ"):
        env.pop(k, None)
    env["JOWO_CACHE"] = str(w / "cache")

    # Jebakan rustc/cc/ld kanggo kompile backend asli.
    jebakan = w / "jebakan"
    jebakan.mkdir()
    log_jebakan = w / "jebakan.log"
    for jeneng in ("rustc", "cargo", "cc", "gcc", "clang", "as", "ld"):
        skrip = jebakan / jeneng
        skrip.write_text(f"#!/bin/sh\necho {jeneng} >> {log_jebakan}\nexit 99\n")
        skrip.chmod(0o755)
    env_asli = dict(env, PATH=f"{jebakan}:/usr/bin:/bin")

    def kompile_asli(sumber, weton, extra=()):
        berkas = w / f"{weton}.jowo"
        berkas.write_text(sumber)
        r = lakokake([JOWO, "--backend=asli", *extra, "-o", w / weton, berkas], w, env_asli)
        return r

    # ---- Diferensial Rust vs asli -------------------------------------
    (w / "diferensial.jowo").write_text(DIFERENSIAL)
    r_rust = lakokake([JOWO, "-o", w / "diferensial-rust", w / "diferensial.jowo"], w, env)
    priksa("kompile diferensial backend Rust", r_rust.returncode == 0,
           r_rust.stdout + r_rust.stderr)
    r_asli = kompile_asli(DIFERENSIAL, "diferensial-asli")
    priksa("kompile diferensial backend asli (PATH jebakan)", r_asli.returncode == 0,
           r_asli.stdout + r_asli.stderr)
    if r_rust.returncode == 0 and r_asli.returncode == 0:
        weton_rust = lakokake([w / "diferensial-rust"], w, env)
        weton_asli = lakokake([w / "diferensial-asli"], w, env)
        priksa("diferensial Rust vs asli persis",
               weton_rust.stdout == weton_asli.stdout and weton_asli.returncode == 0,
               f"rust={weton_rust.stdout!r}\nasli={weton_asli.stdout!r} {weton_asli.stderr!r}")
        priksa("vektor sha256/hmac/pkce bener",
               b"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad" in weton_asli.stdout
               and b"E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM" in weton_asli.stdout,
               weton_asli.stdout)
    priksa("jebakan rustc/cc/ld ora tau ditimbali",
           not log_jebakan.exists() or log_jebakan.read_text() == "")

    # ---- HTTPS server + sesi/CSRF/multipart/WS -------------------------
    if not shutil.which("openssl"):
        lewati("HTTPS server", "openssl ora ana")
    else:
        port = port_kosong()
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048",
                        "-keyout", str(w / "key.pem"), "-out", str(w / "cert.pem"),
                        "-days", "2", "-nodes", "-subj", "/CN=localhost",
                        "-addext", "subjectAltName=DNS:localhost"],
                       check=True, capture_output=True)
        sumber_server = SERVER.replace("PORT_GANTI", str(port)) \
            .replace("SERT_GANTI", f'"{w}/cert.pem"').replace("KUNCI_GANTI", f'"{w}/key.pem"')
        r = kompile_asli(sumber_server, "server-https")
        priksa("kompile server HTTPS backend asli", r.returncode == 0, r.stdout + r.stderr)
        r_klien = kompile_asli(KLIEN, "klien-https")
        priksa("kompile klien HTTP/wss backend asli", r_klien.returncode == 0,
               r_klien.stdout + r_klien.stderr)
        if r.returncode == 0:
            proses = subprocess.Popen([str(w / "server-https")], cwd=w, env=env,
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                siyap = False
                for _ in range(50):
                    try:
                        sirah, awak = panjaluk_https(port, "/")
                        siyap = "halo https" in awak
                        break
                    except OSError:
                        time.sleep(0.1)
                priksa("HTTPS server mangsuli", siyap)
                if siyap:
                    sirah, awak = panjaluk_https(port, "/sesi")
                    kuki = ""
                    for baris in sirah.split("\r\n"):
                        if baris.lower().startswith("set-cookie: sesi_jowo=") and "Max-Age=43200" in baris:
                            kuki = baris.split(":", 1)[1].strip().split(";")[0]
                    priksa("sesi digawe + kuki aman", awak == "sesi digawe" and kuki.startswith("sesi_jowo=")
                           and "HttpOnly" in sirah and "Secure" in sirah, sirah)
                    sirah, awak = panjaluk_https(port, "/sapa", sirah={"Cookie": kuki})
                    priksa("sesi_sapa saka kuki", awak == "sapa:Arin", awak)
                    sirah, awak = panjaluk_https(port, "/csrf", sirah={"Cookie": kuki})
                    tandha_csrf = awak.removeprefix("csrf:")
                    priksa("tandha_csrf digawe", len(tandha_csrf) == 64, awak)
                    sirah, awak = panjaluk_https(port, "/priksa-csrf", cara="POST",
                                                 sirah={"Cookie": kuki, "X-Tandha-CSRF": tandha_csrf})
                    priksa("csrf_bener nampa tandha bener", awak == "csrf bener", awak)
                    sirah, awak = panjaluk_https(port, "/priksa-csrf", cara="POST",
                                                 sirah={"Cookie": kuki, "X-Tandha-CSRF": "0" * 64})
                    priksa("csrf_bener nolak tandha kliru", awak == "csrf kliru", awak)
                    wates = "----jowo-uji-wates"
                    isi_mp = (f"--{wates}\r\nContent-Disposition: form-data; name=\"berkas\"; "
                              f"filename=\"uji.txt\"\r\nContent-Type: text/plain\r\n\r\n"
                              f"isi-berkas-uji\r\n--{wates}--\r\n").encode()
                    sirah, awak = panjaluk_https(
                        port, "/unggah", cara="POST",
                        sirah={"Content-Type": f"multipart/form-data; boundary={wates}"},
                        isi=isi_mp)
                    priksa("multipart bageyan diwaca", awak == "berkas=isi-berkas-uji/uji.txt", awak)
                    if r_klien.returncode == 0:
                        env_klien = dict(env, JOWO_BERKAS_CA=str(w / "cert.pem"),
                                         LAY_URL=f"https://localhost:{port}/",
                                         LAY_WS=f"wss://localhost:{port}/ws")
                        rk = lakokake([w / "klien-https"], w, env_klien, wektu=30)
                        priksa("klien HTTP aman + wss echo",
                               b"kode 200" in rk.stdout and b"isi halo https" in rk.stdout
                               and b"ws teks:echo:halo" in rk.stdout,
                               rk.stdout + rk.stderr)
                        env_ca_kliru = dict(env, LAY_URL=f"https://localhost:{port}/",
                                            LAY_WS=f"wss://localhost:{port}/ws")
                        rk = lakokake([w / "klien-https"], w, env_ca_kliru, wektu=30)
                        priksa("CA ora dikenal ditolak",
                               b"KLIRU" in rk.stdout and b"kode 200" not in rk.stdout,
                               rk.stdout + rk.stderr)
                        env_jeneng_kliru = dict(env, JOWO_BERKAS_CA=str(w / "cert.pem"),
                                                LAY_URL=f"https://127.0.0.1:{port}/",
                                                LAY_WS=f"wss://localhost:{port}/ws")
                        rk = lakokake([w / "klien-https"], w, env_jeneng_kliru, wektu=30)
                        priksa("jeneng inang kliru ditolak",
                               b"KLIRU" in rk.stdout and b"kode 200" not in rk.stdout,
                               rk.stdout + rk.stderr)
                    # Server isih urip sawise kabeh iku (SIGPIPE ora mateni).
                    sirah, awak = panjaluk_https(port, "/")
                    priksa("server HTTPS isih urip ing pungkasan", awak == "halo https", awak)
            finally:
                proses.terminate()
                try:
                    proses.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proses.kill()

    # ---- OAuth2 mock ----------------------------------------------------
    mock = HTTPServer(("127.0.0.1", 0), MockOAuth)
    ulir = threading.Thread(target=mock.serve_forever, daemon=True)
    ulir.start()
    try:
        r = kompile_asli(OAUTH, "oauth-asli")
        priksa("kompile OAuth2 backend asli", r.returncode == 0, r.stdout + r.stderr)
        if r.returncode == 0:
            env_oauth = dict(env, LAY_OAUTH=f"http://127.0.0.1:{mock.server_port}")
            rk = lakokake([w / "oauth-asli"], w, env_oauth, wektu=60)
            diarep = [b"url true", b"akses akses-uji 3600", b"kredensial akses-kredensial",
                      b"piranti ABCD-EFGH", b"piranti token akses-piranti",
                      b"anyari akses-anyar", b"cabut 1", b"info Arin", b"rampung"]
            priksa("OAuth2 kabeh flow mock lokal",
                   all(x in rk.stdout for x in diarep)
                   and b"rahasia-uji" not in rk.stdout + rk.stderr,
                   rk.stdout + rk.stderr)
    finally:
        mock.shutdown()

    # ---- PostgreSQL ------------------------------------------------------
    pg_program = r'''
nganggo layanan
fungsi mlaku() -> asil<utuh, tulisan>:
    iki pool = layanan.pg_bukak_pool(2, 5000)?
    iki s = layanan.pg_jupuk_sambungan(pool)?
    nulis "versi", layanan.pg_versi_server(s)
    iki mig = layanan.pg_migrasi(s, 1, "gawe_tabel", "CREATE TABLE IF NOT EXISTS barang3d (jeneng TEXT, rega INT)")?
    iki mig2 = layanan.pg_migrasi(s, 1, "gawe_tabel", "CREATE TABLE IF NOT EXISTS barang3d (jeneng TEXT, rega INT)")?
    nulis "migrasi", mig, mig2
    iki _resik = layanan.pg_lakokake(s, "DELETE FROM barang3d", [])?
    iki _lebok = layanan.pg_lakokake(s, "INSERT INTO barang3d VALUES ($1, $2)", ["kopi", "15000"])?
    iki asil = layanan.pg_takon(s, "SELECT jeneng, rega FROM barang3d", [])?
    nulis "baris", layanan.pg_cacah_baris(asil), layanan.pg_jeneng_kolom(asil, 0)
    cocogake layanan.pg_kothak(asil, 0, 0):
        Ana(t): nulis "isi", t
        OraAna: nulis "isi NULL"
    iki _bali = layanan.pg_balekake_sambungan(s)?
    iki _tutup = layanan.pg_tutup_pool(pool)?
    mbalekake Kasil(0)
cocogake mlaku():
    Kasil(n): nulis "rampung"
    Kliru(e): nulis "KLIRU", e
'''
    r = kompile_asli(pg_program, "pg-asli")
    priksa("kompile PostgreSQL backend asli", r.returncode == 0, r.stdout + r.stderr)
    if r.returncode == 0:
        env_pg_kliru = dict(env, JOWO_LIBPQ="/ora/ana/libpq.so.5",
                            JOWO_DATABASE_URL="host=127.0.0.1 port=1 user=x dbname=y")
        rk = lakokake([w / "pg-asli"], w, env_pg_kliru, wektu=30)
        priksa("libpq ilang galat cetha tanpa sandi",
               b"KLIRU" in rk.stdout and b"libpq" in rk.stdout, rk.stdout + rk.stderr)
        pgbin = None
        for calon in sorted(Path("/usr/lib/postgresql").glob("*/bin")) \
                if Path("/usr/lib/postgresql").exists() else []:
            if (calon / "initdb").exists():
                pgbin = calon
        libpq_ana = any(Path(d).glob("libpq.so.5*") for d in
                        ("/usr/lib/x86_64-linux-gnu", "/usr/lib64", "/usr/lib"))
        if pgbin is None or not libpq_ana:
            lewati("PostgreSQL sungguhan backend asli",
                   "server PostgreSQL/libpq ora ana ing mesin iki")
        else:
            data = w / "pgdata"
            port_pg = port_kosong()
            # initdb nolak mlaku dadi root; ing VM root, jalanake
            # dadi nobody liwat su.
            awalan = []
            if os.geteuid() == 0:
                awalan = ["su", "-s", "/bin/sh", "nobody", "-c"]
                w.chmod(0o777)
            def pg_prentah(argumen):
                if awalan:
                    import shlex
                    return awalan + [" ".join(shlex.quote(str(a)) for a in argumen)]
                return [str(a) for a in argumen]
            subprocess.run(pg_prentah([pgbin / "initdb", "-D", data, "-U", "jowo",
                                       "--auth=trust"]),
                           check=True, capture_output=True)
            subprocess.run(pg_prentah([pgbin / "pg_ctl", "-D", data, "-o",
                                       f"-p {port_pg} -k {w} -c listen_addresses=127.0.0.1",
                                       "-l", w / "pg.log", "start"]),
                           check=True, capture_output=True)
            try:
                env_pg = dict(env, JOWO_DATABASE_URL=
                              f"host=127.0.0.1 port={port_pg} user=jowo dbname=postgres connect_timeout=5")
                rk = lakokake([w / "pg-asli"], w, env_pg, wektu=60)
                priksa("PostgreSQL sungguhan pool/migrasi/takon",
                       b"migrasi 1 0" in rk.stdout and b"isi kopi" in rk.stdout
                       and b"rampung" in rk.stdout, rk.stdout + rk.stderr)
            finally:
                subprocess.run(pg_prentah([pgbin / "pg_ctl", "-D", data, "stop"]),
                               capture_output=True)

    # ---- PE/Wine lan aarch64/qemu ---------------------------------------
    r = kompile_asli(DIFERENSIAL, "diferensial-pe",
                     extra=("--target", "x86_64-pc-windows-gnu"))
    # weton PE otomatis .exe
    pe = w / "diferensial-pe.exe"
    priksa("kompile PE layanan backend asli", r.returncode == 0 and pe.exists(),
           r.stdout + r.stderr)
    wine = shutil.which("wine")
    if not wine:
        lewati("PE layanan ing Wine", "wine ora ana ing mesin iki")
    elif pe.exists():
        env_wine = dict(env, WINEDEBUG="-all")
        rk = lakokake([wine, pe], w, env_wine, wektu=120)
        # Program diferensial mandheg ing KDF Argon2id sing ditolak
        # cetha ing Windows; kripto sadurunge kudu persis.
        priksa("PE layanan mlaku ing Wine (kripto BCrypt, Argon2 ditolak cetha)",
               b"sha256 ba7816bf" in rk.stdout and b"gcm wangun jowo1. cathetan" in rk.stdout
               and b"Argon2id butuh libargon2" in rk.stdout,
               rk.stdout + rk.stderr)
    r = kompile_asli(DIFERENSIAL, "diferensial-arm",
                     extra=("--target", "aarch64-unknown-linux-gnu"))
    priksa("kompile aarch64 layanan backend asli", r.returncode == 0,
           r.stdout + r.stderr)
    qemu = shutil.which("qemu-aarch64")
    if not qemu:
        lewati("aarch64 layanan ing qemu", "qemu-aarch64 ora ana ing mesin iki")
    elif r.returncode == 0 and not Path("/usr/aarch64-linux-gnu/lib/ld-linux-aarch64.so.1").exists():
        lewati("aarch64 layanan ing qemu", "sysroot aarch64 ora ana ing mesin iki")
    elif r.returncode == 0:
        rk = lakokake([qemu, "-L", "/usr/aarch64-linux-gnu", w / "diferensial-arm"],
                      w, env, wektu=120)
        priksa("aarch64 layanan mlaku ing qemu",
               b"sha256 ba7816bf" in rk.stdout and b"rampung" in rk.stdout,
               rk.stdout + rk.stderr)

    # ---- Berkas logika ilang ---------------------------------------------
    salinan = w / "pustaka-rusak"
    shutil.copytree(OYOD / "pustaka", salinan)
    (salinan / "layanan" / "asli.jowo").unlink()
    env_rusak = dict(env_asli, JOWO_PUSTAKA=str(salinan))
    rk = lakokake([JOWO, "--backend=asli", "-o", w / "rusak", w / "diferensial.jowo"],
                  w, env_rusak)
    priksa("berkas logika layanan ilang gagal cetha",
           rk.returncode != 0 and b"layanan/asli.jowo" in rk.stdout + rk.stderr,
           rk.stdout + rk.stderr)

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus, {len(LEWATI)} dilewati")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
