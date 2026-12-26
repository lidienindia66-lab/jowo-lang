#!/usr/bin/env python3
"""E2E TLS SNI/ALPN/rotasi/handshake nonblocking + ACME v0.22.0.

Ngompile program Jowo nganggo backend asli, banjur nguji:
- SNI akeh sertifikat + wildcard + sertifikat bawaan, SNI ora
  dikenal/tanpa SNI tanpa bawaan gagal alert.
- ALPN curl --http2 (h2 kapilih) lan fallback --http1.1,
  ALPN sing ora didhukung ditolak.
- Rotasi berkas sertifikat liwat polling mtime saben worker;
  sertifikat rusak ora ngganti sing lawas.
- Jabat tangan alon ora nahan klien cepet ing worker sing padha.
- ACME marang CA tiruan setia protokol RFC 8555 ing suite iki
  (Pebble ora ana): direktori/nonce/akun ES256/order/authz/
  tantangan http-01 lan tls-alpn-01/finalize CSR SAN/unduh
  rantai, berkas atomik 0600, kegagalan ora ngrusak sing lawas,
  layani_https_otomatis + anyari ing latar.

Iki BUKAN uji Let's Encrypt: CA tiruan lokal nganggo openssl
CLI kanggo kunci/tandha tangan/verifikasi/nerbitake. Direktori
staging/produksi mung diuji wangun URL-e liwat acme_atur_*.

Lakokake: python3 uji/tls_acme_e2e.py
Butuh: binari jowo (asil/jowo utawa JOWO_BIN), openssl,
curl karo nghttp2, libssl.so.3/libcrypto.so.3.
"""
import base64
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
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

OYOT = Path(__file__).resolve().parent.parent
GAGAL = []


def cek(jeneng, kondisi, rincian=""):
    status = "OK  " if kondisi else "GAGAL"
    print(f"[{status}] {jeneng}" + (f" — {rincian}" if rincian and not kondisi else ""))
    if not kondisi:
        GAGAL.append(jeneng)
    return kondisi


def port_bebas():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def lakokake(prentah, **kw):
    return subprocess.run(prentah, capture_output=True, text=True, timeout=120, **kw)


def openssl(*args, **kw):
    asil = lakokake(["openssl", *args], **kw)
    if asil.returncode != 0:
        raise RuntimeError(f"openssl {args}: {asil.stderr}")
    return asil


def gawe_ca(wadhah):
    openssl("req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256",
            "-nodes", "-keyout", str(wadhah / "ca-kunci.pem"),
            "-out", str(wadhah / "ca.pem"), "-days", "30",
            "-subj", "/CN=CA Uji Jowo",
            "-addext", "basicConstraints=critical,CA:TRUE")


def gawe_sert(wadhah, jeneng, cn, san, dina=30):
    openssl("req", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256",
            "-nodes", "-keyout", str(wadhah / f"{jeneng}-kunci.pem"),
            "-out", str(wadhah / f"{jeneng}.csr"), "-subj", f"/CN={cn}")
    ekst = wadhah / f"{jeneng}.ext"
    ekst.write_text(f"subjectAltName={san}\n")
    openssl("x509", "-req", "-in", str(wadhah / f"{jeneng}.csr"),
            "-CA", str(wadhah / "ca.pem"), "-CAkey", str(wadhah / "ca-kunci.pem"),
            "-CAcreateserial", "-days", str(dina),
            "-out", str(wadhah / f"{jeneng}.pem"), "-extfile", str(ekst))


def kompile(jowo, wadhah, jeneng, sumber):
    dalan = wadhah / f"{jeneng}.jowo"
    dalan.write_text(sumber)
    binari = wadhah / jeneng
    asil = lakokake([str(jowo), str(dalan), "-o", str(binari), "--backend=asli"],
                    cwd=wadhah)
    if asil.returncode != 0:
        raise RuntimeError(f"kompile {jeneng}: {asil.stdout} {asil.stderr}")
    return binari


def wiwiti(binari, wadhah, sakubeng):
    env = dict(os.environ)
    env.update(sakubeng)
    proses = subprocess.Popen([str(binari)], cwd=wadhah, env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True)
    return proses


def ngenteni_port(port, proses, tenggat=15):
    pungkasan = time.time() + tenggat
    while time.time() < pungkasan:
        if proses.poll() is not None:
            raise RuntimeError(f"server mati awal: {proses.stdout.read()}")
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1):
                return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError(f"port {port} ora siyap")


def mandheg(proses):
    if proses and proses.poll() is None:
        proses.terminate()
        try:
            proses.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proses.kill()
            proses.wait(timeout=5)


def s_client(port, sni=None, alpn="http/1.1"):
    prentah = ["openssl", "s_client", "-connect", f"127.0.0.1:{port}",
               "-alpn", alpn]
    if sni:
        prentah += ["-servername", sni]
    else:
        prentah += ["-noservername"]
    asil = subprocess.run(prentah, input="", capture_output=True, text=True,
                          timeout=15)
    return asil.stdout + asil.stderr


def curl(port, inang, ca, *ekstra):
    prentah = ["curl", "-sS", "-v", "--noproxy", "*", "--cacert", str(ca),
               "--resolve", f"{inang}:{port}:127.0.0.1",
               *ekstra, f"https://{inang}:{port}/"]
    asil = subprocess.run(prentah, capture_output=True, text=True, timeout=20)
    return asil.returncode, asil.stdout, asil.stderr


# ===== CA ACME tiruan setia protokol =====

def b64url_urai(teks):
    return base64.urlsafe_b64decode(teks + "=" * (-len(teks) % 4))


def b64url(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def der_dawa(n):
    if n < 128:
        return bytes([n])
    b = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([128 | len(b)]) + b


def der_tlv(tag, isi):
    return bytes([tag]) + der_dawa(len(isi)) + isi


def spki_ec_p256(x, y):
    # SubjectPublicKeyInfo EC P-256 saka titik JWK (pengkodean
    # ASN.1 wae; verifikasi tandha tangan tetep openssl).
    oid_ec = bytes.fromhex("06072a8648ce3d0201")
    oid_p256 = bytes.fromhex("06082a8648ce3d030107")
    algoritma = der_tlv(0x30, oid_ec + oid_p256)
    titik = b"\x04" + x + y
    return der_tlv(0x30, algoritma + der_tlv(0x03, b"\x00" + titik))


def tandha_der(sig_mentah):
    def integer(b):
        b = b.lstrip(b"\x00") or b"\x00"
        if b[0] >= 128:
            b = b"\x00" + b
        return der_tlv(0x02, b)
    return der_tlv(0x30, integer(sig_mentah[:32]) + integer(sig_mentah[32:]))


class CaAcmeTiruan:
    """CA ACME lokal: nonce siji-siji, JWS ES256 diverifikasi
    openssl, validasi http-01/tls-alpn-01 tenanan, CSR
    diverifikasi lan sertifikat diterbitake openssl."""

    def __init__(self, wadhah, port_http, port_tls, dina_sert=90):
        self.wadhah = wadhah
        self.port_http = port_http
        self.port_tls = port_tls
        self.dina_sert = dina_sert
        self.nonce = set()
        self.akun = {}       # kid -> (x, y, thumbprint)
        self.order = {}
        self.authz = {}
        self.tantangan = {}
        self.cacah_order = 0
        self.gagal_order_sabanjure = False
        self.kunci = threading.Lock()
        self.port = port_bebas()
        self.dhasar = f"http://127.0.0.1:{self.port}"
        ca = self

        class Nangani(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def wangsuli(self, kode, isi=b"", jinis="application/json",
                         sirah=None):
                nonce = b64url(os.urandom(16))
                with ca.kunci:
                    ca.nonce.add(nonce)
                self.send_response(kode)
                self.send_header("Replay-Nonce", nonce)
                self.send_header("Content-Type", jinis)
                self.send_header("Content-Length", str(len(isi)))
                for k, v in (sirah or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(isi)

            def problem(self, kode, jinis, rincian):
                isi = json.dumps({"type": f"urn:ietf:params:acme:error:{jinis}",
                                  "detail": rincian}).encode()
                self.wangsuli(kode, isi, "application/problem+json")

            def do_HEAD(self):
                self.wangsuli(200)

            def do_GET(self):
                if self.path == "/directory":
                    isi = json.dumps({
                        "newNonce": ca.dhasar + "/new-nonce",
                        "newAccount": ca.dhasar + "/new-account",
                        "newOrder": ca.dhasar + "/new-order",
                        "revokeCert": ca.dhasar + "/revoke-cert",
                        "keyChange": ca.dhasar + "/key-change",
                        "meta": {"termsOfService": ca.dhasar + "/tos"},
                    }).encode()
                    self.wangsuli(200, isi)
                else:
                    self.problem(404, "malformed", "dalan ora dikenal")

            def do_POST(self):
                dawa = int(self.headers.get("Content-Length", 0))
                mentah = self.rfile.read(dawa)
                try:
                    jws = json.loads(mentah)
                    protected = json.loads(b64url_urai(jws["protected"]))
                    payload_mentah = b64url_urai(jws["payload"]) if jws["payload"] else b""
                    payload = json.loads(payload_mentah) if payload_mentah else None
                    sig = b64url_urai(jws["signature"])
                except Exception:
                    return self.problem(400, "malformed", "JWS rusak")
                with ca.kunci:
                    nonce_sah = protected.get("nonce") in ca.nonce
                    ca.nonce.discard(protected.get("nonce"))
                if not nonce_sah:
                    return self.problem(400, "badNonce", "nonce ora sah")
                if protected.get("alg") != "ES256":
                    return self.problem(400, "malformed", "alg kudu ES256")
                if protected.get("url") != ca.dhasar + self.path:
                    return self.problem(400, "malformed", "url protected ora cocog")
                # Temtokake kunci akun: jwk (akun anyar) utawa kid.
                if "jwk" in protected:
                    jwk = protected["jwk"]
                    if jwk.get("kty") != "EC" or jwk.get("crv") != "P-256":
                        return self.problem(400, "malformed", "jwk kudu EC P-256")
                    x, y = b64url_urai(jwk["x"]), b64url_urai(jwk["y"])
                    thumb = b64url(hashlib.sha256(json.dumps(
                        {"crv": "P-256", "kty": "EC", "x": jwk["x"], "y": jwk["y"]},
                        separators=(",", ":"), sort_keys=True).encode()).digest())
                    kid = None
                elif protected.get("kid") in ca.akun:
                    kid = protected["kid"]
                    x, y, thumb = ca.akun[kid]
                else:
                    return self.problem(400, "accountDoesNotExist", "kid ora dikenal")
                if not ca.verifikasi(x, y, jws, sig):
                    return self.problem(401, "unauthorized", "tandha tangan JWS ora sah")
                ca.lakokake(self, kid, x, y, thumb, payload)

        self.server = ThreadingHTTPServer(("127.0.0.1", self.port), Nangani)
        self.ulir = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.ulir.start()

    @property
    def direktori(self):
        return self.dhasar + "/directory"

    def verifikasi(self, x, y, jws, sig):
        spki = spki_ec_p256(x, y)
        pem = ("-----BEGIN PUBLIC KEY-----\n"
               + base64.encodebytes(spki).decode()
               + "-----END PUBLIC KEY-----\n")
        berkas_kunci = self.wadhah / "akun-publik.pem"
        berkas_kunci.write_text(pem)
        berkas_sig = self.wadhah / "tandha.der"
        berkas_sig.write_bytes(tandha_der(sig))
        berkas_pesen = self.wadhah / "pesen.jws"
        berkas_pesen.write_text(jws["protected"] + "." + jws["payload"])
        asil = lakokake(["openssl", "dgst", "-sha256", "-verify",
                         str(berkas_kunci), "-signature", str(berkas_sig),
                         str(berkas_pesen)])
        return asil.returncode == 0 and b"Verified OK" in asil.stdout.encode()

    def lakokake(self, h, kid, x, y, thumb, payload):
        dalan = h.path
        if dalan == "/new-account":
            if not payload or payload.get("termsOfServiceAgreed") is not True:
                return h.problem(400, "malformed", "termsOfServiceAgreed kudu true")
            for kid_lawas, (x2, y2, _t) in self.akun.items():
                if (x2, y2) == (x, y):
                    return h.wangsuli(200, json.dumps(
                        {"status": "valid"}).encode(),
                        sirah={"Location": kid_lawas})
            kid_anyar = self.dhasar + f"/account/{len(self.akun) + 1}"
            self.akun[kid_anyar] = (x, y, thumb)
            return h.wangsuli(201, json.dumps({"status": "valid"}).encode(),
                              sirah={"Location": kid_anyar})
        if dalan == "/new-order":
            if self.gagal_order_sabanjure:
                self.gagal_order_sabanjure = False
                return h.problem(500, "serverInternal", "gagal disengaja kanggo uji")
            identifiers = (payload or {}).get("identifiers", [])
            if not identifiers or any(i.get("type") != "dns" for i in identifiers):
                return h.problem(400, "malformed", "identifiers kudu dns")
            self.cacah_order += 1
            oid = str(self.cacah_order)
            authz_urls = []
            for idx, ident in enumerate(identifiers):
                aid = f"{oid}-{idx}"
                token = b64url(os.urandom(24))
                self.authz[aid] = {"domain": ident["value"], "status": "pending",
                                   "token": token, "thumb": thumb, "order": oid}
                authz_urls.append(self.dhasar + f"/authz/{aid}")
            self.order[oid] = {"status": "pending", "identifiers": identifiers,
                               "authz": authz_urls, "sertifikat": None}
            isi = {"status": "pending", "identifiers": identifiers,
                   "authorizations": authz_urls,
                   "finalize": self.dhasar + f"/finalize/{oid}"}
            return h.wangsuli(201, json.dumps(isi).encode(),
                              sirah={"Location": self.dhasar + f"/order/{oid}"})
        if dalan.startswith("/authz/"):
            aid = dalan.split("/")[-1]
            authz = self.authz.get(aid)
            if not authz:
                return h.problem(404, "malformed", "authz ora ana")
            isi = {"status": authz["status"],
                   "identifier": {"type": "dns", "value": authz["domain"]},
                   "challenges": [
                       {"type": "http-01", "status": authz["status"],
                        "url": self.dhasar + f"/challenge/{aid}/http-01",
                        "token": authz["token"]},
                       {"type": "tls-alpn-01", "status": authz["status"],
                        "url": self.dhasar + f"/challenge/{aid}/tls-alpn-01",
                        "token": authz["token"],
                        **({"error": {"type": "urn:ietf:params:acme:error:connection",
                                      "detail": authz.get("galat", "")}}
                           if authz["status"] == "invalid" else {})}]}
            return h.wangsuli(200, json.dumps(isi).encode())
        if dalan.startswith("/challenge/"):
            _k, aid, jinis = dalan.strip("/").split("/")
            authz = self.authz.get(aid)
            if not authz:
                return h.problem(404, "malformed", "tantangan ora ana")
            key_auth = authz["token"] + "." + authz["thumb"]
            sah, rincian = (self.validasi_http(authz, key_auth)
                            if jinis == "http-01"
                            else self.validasi_tls(authz, key_auth))
            authz["status"] = "valid" if sah else "invalid"
            authz["galat"] = rincian
            if sah:
                order = self.order[authz["order"]]
                if all(self.authz[a.split("/")[-1]]["status"] == "valid"
                       for a in order["authz"]):
                    order["status"] = "ready"
            isi = {"type": jinis, "status": authz["status"],
                   "url": self.dhasar + dalan, "token": authz["token"]}
            if not sah:
                isi["error"] = {"type": "urn:ietf:params:acme:error:connection",
                                "detail": rincian}
            return h.wangsuli(200, json.dumps(isi).encode())
        if dalan.startswith("/finalize/"):
            oid = dalan.split("/")[-1]
            order = self.order.get(oid)
            if not order or order["status"] != "ready":
                return h.problem(403, "orderNotReady", "order durung ready")
            csr_der = b64url_urai((payload or {}).get("csr", ""))
            berkas_csr = self.wadhah / f"order-{oid}.csr.der"
            berkas_csr.write_bytes(csr_der)
            teks = lakokake(["openssl", "req", "-inform", "DER", "-in",
                             str(berkas_csr), "-noout", "-text", "-verify"])
            if teks.returncode != 0:
                order["status"] = "invalid"
                return h.problem(400, "badCSR", "CSR ora sah")
            for ident in order["identifiers"]:
                if f"DNS:{ident['value']}" not in teks.stdout:
                    order["status"] = "invalid"
                    return h.problem(400, "badCSR", "SAN CSR ora nyakup domain")
            san = ",".join(f"DNS:{i['value']}" for i in order["identifiers"])
            ekst = self.wadhah / f"order-{oid}.ext"
            ekst.write_text(f"subjectAltName={san}\n")
            berkas_sert = self.wadhah / f"order-{oid}.pem"
            asil = lakokake(["openssl", "x509", "-req", "-inform", "DER",
                             "-in", str(berkas_csr),
                             "-CA", str(self.wadhah / "ca.pem"),
                             "-CAkey", str(self.wadhah / "ca-kunci.pem"),
                             "-CAcreateserial", "-days", str(self.dina_sert),
                             "-out", str(berkas_sert), "-extfile", str(ekst)])
            if asil.returncode != 0:
                order["status"] = "invalid"
                return h.problem(500, "serverInternal", "nerbitake gagal")
            order["status"] = "valid"
            order["sertifikat"] = (berkas_sert.read_text()
                                   + (self.wadhah / "ca.pem").read_text())
            return h.wangsuli(200, json.dumps(self.isi_order(oid)).encode())
        if dalan.startswith("/order/"):
            oid = dalan.split("/")[-1]
            if oid not in self.order:
                return h.problem(404, "malformed", "order ora ana")
            return h.wangsuli(200, json.dumps(self.isi_order(oid)).encode())
        if dalan.startswith("/certificate/"):
            oid = dalan.split("/")[-1]
            order = self.order.get(oid)
            if not order or not order["sertifikat"]:
                return h.problem(404, "malformed", "sertifikat ora ana")
            return h.wangsuli(200, order["sertifikat"].encode(),
                              "application/pem-certificate-chain")
        return h.problem(404, "malformed", "dalan ora dikenal")

    def isi_order(self, oid):
        order = self.order[oid]
        isi = {"status": order["status"], "identifiers": order["identifiers"],
               "authorizations": order["authz"],
               "finalize": self.dhasar + f"/finalize/{oid}"}
        if order["sertifikat"]:
            isi["certificate"] = self.dhasar + f"/certificate/{oid}"
        return isi

    def validasi_http(self, authz, key_auth):
        url = (f"http://127.0.0.1:{self.port_http}"
               f"/.well-known/acme-challenge/{authz['token']}")
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            with opener.open(url, timeout=5) as wangsulan:
                isi = wangsulan.read().decode().strip()
        except Exception as e:
            return False, f"ora bisa njupuk {url}: {e}"
        return isi == key_auth, "keyAuthorization ora cocog"

    def validasi_tls(self, authz, key_auth):
        konteks = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        konteks.check_hostname = False
        konteks.verify_mode = ssl.CERT_NONE
        konteks.set_alpn_protocols(["acme-tls/1"])
        try:
            with socket.create_connection(("127.0.0.1", self.port_tls),
                                          timeout=5) as mentah:
                with konteks.wrap_socket(mentah,
                                         server_hostname=authz["domain"]) as tls:
                    if tls.selected_alpn_protocol() != "acme-tls/1":
                        return False, "ALPN dudu acme-tls/1"
                    der = tls.getpeercert(binary_form=True)
        except Exception as e:
            return False, f"jabat tangan tls-alpn-01 gagal: {e}"
        berkas = self.wadhah / "tantangan.der"
        berkas.write_bytes(der)
        teks = lakokake(["openssl", "x509", "-inform", "DER", "-in",
                         str(berkas), "-noout", "-text"]).stdout
        if f"DNS:{authz['domain']}" not in teks:
            return False, "SAN sertifikat tantangan ora cocog"
        cithakan = hashlib.sha256(key_auth.encode()).digest()
        oid_acme = bytes.fromhex("06082b0601050507011f")
        if oid_acme not in der or b"\x04\x20" + cithakan not in der:
            return False, "ekstensi acmeIdentifier ora cocog"
        return True, ""


SUMBER_SERVER_SNI = """
nganggo layanan
nganggo web

fungsi nangani(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{\\"halo\\":\\"tls\\"}")

fungsi utama():
    iki a = layanan.https_tambah_inang("a.test", "a.pem", "a-kunci.pem")
    iki w = layanan.https_tambah_inang("*.wild.test", "wild.pem", "wild-kunci.pem")
    cocogake a:
        Kliru(g):
            nulis_galat("galat a: " + g)
            metu(1)
        Kasil(_n):
            nulis("sni siyap")
    cocogake w:
        Kliru(g2):
            nulis_galat("galat wild: " + g2)
            metu(1)
        Kasil(_n2):
            nulis("wild siyap")
    yen sakubeng("BAWAAN") == "1":
        iki b = layanan.https_atur_bawaan("bawaan.pem", "bawaan-kunci.pem")
        cocogake b:
            Kliru(g3):
                nulis_galat("galat bawaan: " + g3)
                metu(1)
            Kasil(_n3):
                nulis("bawaan siyap")
    iki port_teks = sakubeng("PORT")
    iki port = 18443
    yen dawa(port_teks) > 0:
        port = tulisan_dadi_utuh(port_teks)
    layanan.layani_https_alamat("127.0.0.1", port, "", "", nangani)

utama()
"""

SUMBER_MUAT_MANEH = """
nganggo layanan

fungsi utama():
    iki a = layanan.https_tambah_inang("a.test", "a.pem", "a-kunci.pem")
    cocogake a:
        Kliru(g):
            nulis_galat("galat a: " + g)
            metu(1)
        Kasil(_n):
            nulis_galat("MUAT-SIYAP")
    kanggo i ing 0 nganti 59:
        iki m = layanan.https_muat_maneh()
        cocogake m:
            Kliru(g2):
                nulis_galat("MUAT-KLIRU " + g2)
            Kasil(n2):
                nulis_galat("MUAT " + dadi_tulisan(n2))
        turu(0.5)

utama()
"""

SUMBER_ACME = """
nganggo layanan

fungsi utama():
    iki a = layanan.acme_atur_direktori(sakubeng("DIREKTORI"))
    iki b = layanan.acme_atur_kontak("uji@example.test")
    iki c = layanan.acme_atur_wadhah(sakubeng("WADHAH_ACME"))
    iki d = layanan.acme_atur_tantangan(sakubeng("TANTANGAN"))
    yen ora a utawa ora b utawa ora c utawa ora d:
        nulis_galat("pangaturan ACME ditolak")
        metu(1)
    iki asil = layanan.acme_entekake(["localhost"])
    cocogake asil:
        Kliru(g):
            nulis("KLIRU " + g)
            metu(2)
        Kasil(dalan):
            nulis("SERTIFIKAT " + dalan)
    iki priksa = layanan.acme_priksa_anyari(["localhost"])
    cocogake priksa:
        Kliru(g2):
            nulis("KLIRU-PRIKSA " + g2)
            metu(3)
        Kasil(n):
            nulis("PRIKSA " + dadi_tulisan(n))

utama()
"""

SUMBER_OTOMATIS = """
nganggo layanan
nganggo web

fungsi nangani(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{\\"halo\\":\\"otomatis\\"}")

fungsi utama():
    iki a = layanan.acme_atur_direktori(sakubeng("DIREKTORI"))
    iki c = layanan.acme_atur_wadhah(sakubeng("WADHAH_ACME"))
    iki d = layanan.acme_atur_tantangan(sakubeng("TANTANGAN"))
    yen ora a utawa ora c utawa ora d:
        nulis_galat("pangaturan ACME ditolak")
        metu(1)
    iki port_teks = sakubeng("PORT")
    iki port = 18443
    yen dawa(port_teks) > 0:
        port = tulisan_dadi_utuh(port_teks)
    layanan.layani_https_otomatis("127.0.0.1", port, ["localhost"], nangani)

utama()
"""


def main():
    jowo = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOT / "asil/jowo")
    if not jowo.exists():
        print(f"binari jowo ora ana: {jowo} (setel JOWO_BIN)")
        return 1
    wadhah = Path(tempfile.mkdtemp(prefix="tls-acme-e2e-"))
    proses_kabeh = []
    try:
        gawe_ca(wadhah)
        gawe_sert(wadhah, "a", "a.test", "DNS:a.test")
        gawe_sert(wadhah, "wild", "wild.test", "DNS:*.wild.test")
        gawe_sert(wadhah, "bawaan", "bawaan.test", "DNS:bawaan.test")
        server_sni = kompile(jowo, wadhah, "server_sni", SUMBER_SERVER_SNI)

        # --- SNI + bawaan + ALPN ---
        port = port_bebas()
        proses = wiwiti(server_sni, wadhah, {"PORT": str(port), "BAWAAN": "1"})
        proses_kabeh.append(proses)
        ngenteni_port(port, proses)
        kode, isi, galat = curl(port, "a.test", wadhah / "ca.pem", "--http1.1")
        cek("curl http1.1 SNI a.test", kode == 0 and '"halo"' in isi, galat)
        cek("ALPN http/1.1 kapilih", "ALPN" in galat and "http/1.1" in galat, galat)
        kode2, isi2, galat2 = curl(port, "a.test", wadhah / "ca.pem", "--http2")
        cek("curl --http2 ALPN h2 kapilih",
            "h2" in galat2 and "ALPN" in galat2, galat2)
        print(f"       cathetan h2: kode={kode2} isi={isi2.strip()[:60]!r} "
              "(isi gumantung slice A HTTP/2)")
        metu_wild = s_client(port, "b.wild.test")
        cek("SNI wildcard *.wild.test", "CN = wild.test" in metu_wild
            or "CN=wild.test" in metu_wild, metu_wild[:400])
        metu_asing = s_client(port, "asing.test")
        cek("SNI ora dikenal nganggo bawaan",
            "bawaan.test" in metu_asing, metu_asing[:400])
        metu_alpn = s_client(port, "a.test", alpn="spdy/3")
        cek("ALPN ora didhukung ditolak alert",
            "alert" in metu_alpn.lower(), metu_alpn[:400])

        # --- Jabat tangan alon ora nahan klien cepet ---
        alon = socket.create_connection(("127.0.0.1", port), timeout=5)
        # ClientHello separo: rekaman TLS durung lengkap.
        alon.sendall(bytes([22, 3, 1, 0, 200, 1, 0, 0, 196, 3, 3]) + os.urandom(20))
        wiwit = time.time()
        kode3, isi3, galat3 = curl(port, "a.test", wadhah / "ca.pem", "--http1.1")
        suwene = time.time() - wiwit
        cek("klien cepet ora ketahan jabat tangan alon (worker padha)",
            kode3 == 0 and suwene < 3, f"{suwene:.2f}s {galat3}")
        alon.close()

        # --- Rotasi + sertifikat rusak ---
        gawe_sert(wadhah, "a-anyar", "rotasi.test", "DNS:a.test")
        shutil.copy(wadhah / "a-anyar.pem", wadhah / "a.pem")
        shutil.copy(wadhah / "a-anyar-kunci.pem", wadhah / "a-kunci.pem")
        time.sleep(1.6)
        metu_rotasi = s_client(port, "a.test")
        cek("rotasi sertifikat liwat polling mtime",
            "rotasi.test" in metu_rotasi, metu_rotasi[:400])
        (wadhah / "a.pem").write_text("dudu sertifikat\n")
        time.sleep(1.6)
        metu_rusak = s_client(port, "a.test")
        cek("sertifikat rusak ora ngganti sing lawas",
            "rotasi.test" in metu_rusak, metu_rusak[:400])
        mandheg(proses)
        proses_kabeh.remove(proses)
        shutil.copy(wadhah / "a-anyar.pem", wadhah / "a.pem")

        # --- Tanpa bawaan: SNI asing/tanpa SNI gagal ---
        port2 = port_bebas()
        proses2 = wiwiti(server_sni, wadhah, {"PORT": str(port2), "BAWAAN": "0"})
        proses_kabeh.append(proses2)
        ngenteni_port(port2, proses2)
        metu_asing2 = s_client(port2, "asing.test")
        cek("SNI ora dikenal tanpa bawaan gagal",
            "alert" in metu_asing2.lower(), metu_asing2[:400])
        metu_tanpa = s_client(port2, None)
        cek("tanpa SNI tanpa bawaan gagal",
            "alert" in metu_tanpa.lower(), metu_tanpa[:400])
        metu_bener = s_client(port2, "a.test")
        cek("SNI dikenal tanpa bawaan tetep mlaku",
            "rotasi.test" in metu_bener, metu_bener[:400])
        mandheg(proses2)
        proses_kabeh.remove(proses2)

        # --- https_muat_maneh eksplisit ---
        program_muat = kompile(jowo, wadhah, "muat_maneh", SUMBER_MUAT_MANEH)
        proses_muat = wiwiti(program_muat, wadhah, {})
        proses_kabeh.append(proses_muat)
        baris_muat = []
        def waca_nganti(tandha, tenggat_detik=15):
            pungkasan = time.time() + tenggat_detik
            while time.time() < pungkasan:
                baris = proses_muat.stdout.readline()
                if not baris:
                    break
                baris_muat.append(baris.strip())
                if tandha in baris:
                    return True
            return False
        cek("https_muat_maneh tanpa owahan bali Kasil(0)",
            waca_nganti("MUAT 0"), "; ".join(baris_muat))
        time.sleep(0.05)
        shutil.copy(wadhah / "bawaan.pem", wadhah / "a.pem")
        shutil.copy(wadhah / "bawaan-kunci.pem", wadhah / "a-kunci.pem")
        cek("https_muat_maneh rotasi bali Kasil(1)",
            waca_nganti("MUAT 1"), "; ".join(baris_muat))
        time.sleep(0.05)
        (wadhah / "a.pem").write_text("dudu sertifikat\n")
        cek("https_muat_maneh sertifikat rusak bali Kliru",
            waca_nganti("MUAT-KLIRU"), "; ".join(baris_muat))
        mandheg(proses_muat)
        proses_kabeh.remove(proses_muat)
        shutil.copy(wadhah / "a-anyar.pem", wadhah / "a.pem")
        shutil.copy(wadhah / "a-anyar-kunci.pem", wadhah / "a-kunci.pem")

        # --- ACME http-01 lan tls-alpn-01 ---
        program_acme = kompile(jowo, wadhah, "acme_jaluk", SUMBER_ACME)
        for jinis in ("http-01", "tls-alpn-01"):
            port_http, port_tls = port_bebas(), port_bebas()
            ca = CaAcmeTiruan(wadhah, port_http, port_tls)
            wadhah_acme = wadhah / f"acme-{jinis}"
            env = dict(os.environ, DIREKTORI=ca.direktori,
                       WADHAH_ACME=str(wadhah_acme), TANTANGAN=jinis,
                       JOWO_ACME_PORT_HTTP=str(port_http),
                       JOWO_ACME_PORT_TLS=str(port_tls))
            asil = lakokake([str(program_acme)], cwd=wadhah, env=env)
            cek(f"ACME {jinis} entekake sukses",
                asil.returncode == 0 and "SERTIFIKAT" in asil.stdout,
                asil.stdout + asil.stderr)
            cek(f"ACME {jinis} priksa_anyari bali 0 (isih suwe)",
                "PRIKSA 0" in asil.stdout, asil.stdout)
            dalan_sert = wadhah_acme / "localhost.sertifikat.pem"
            dalan_kunci = wadhah_acme / "localhost.kunci.pem"
            for berkas in (dalan_sert, dalan_kunci,
                           wadhah_acme / "akun.kunci.pem",
                           wadhah_acme / "akun.json",
                           wadhah_acme / "localhost.kahanan.json"):
                mode = oct(berkas.stat().st_mode & 0o777) if berkas.exists() else "-"
                cek(f"ACME {jinis} {berkas.name} mode 0600", mode == "0o600", mode)
            verif = lakokake(["openssl", "verify", "-CAfile",
                              str(wadhah / "ca.pem"), str(dalan_sert)])
            cek(f"ACME {jinis} rantai kaverifikasi CA tiruan",
                verif.returncode == 0, verif.stdout + verif.stderr)
            teks_sert = lakokake(["openssl", "x509", "-in", str(dalan_sert),
                                  "-noout", "-text"]).stdout
            cek(f"ACME {jinis} SAN localhost + kunci EC P-256",
                "DNS:localhost" in teks_sert and "prime256v1" in teks_sert,
                teks_sert[:400])
            # Kegagalan CA ora ngrusak sertifikat lawas.
            sadurunge = dalan_sert.read_bytes()
            ca.gagal_order_sabanjure = True
            asil_gagal = lakokake([str(program_acme)], cwd=wadhah, env=env)
            cek(f"ACME {jinis} gagal CA: Kliru lan sertifikat lawas utuh",
                asil_gagal.returncode == 2 and "KLIRU" in asil_gagal.stdout
                and dalan_sert.read_bytes() == sadurunge,
                asil_gagal.stdout + asil_gagal.stderr)
            ca.server.shutdown()

        # --- layani_https_otomatis tls-alpn-01 + anyari latar ---
        program_otomatis = kompile(jowo, wadhah, "otomatis", SUMBER_OTOMATIS)
        port_oto = port_bebas()
        # Sertifikat cendhak 10 dina (<30) supaya pengawas anyari.
        ca_oto = CaAcmeTiruan(wadhah, port_bebas(), port_oto, dina_sert=10)
        wadhah_oto = wadhah / "acme-otomatis"
        proses_oto = wiwiti(program_otomatis, wadhah, {
            "PORT": str(port_oto), "DIREKTORI": ca_oto.direktori,
            "WADHAH_ACME": str(wadhah_oto), "TANTANGAN": "tls-alpn-01",
            "JOWO_ACME_PORT_TLS": str(port_oto),
            "JOWO_ACME_PRIKSA_DETIK": "2"})
        proses_kabeh.append(proses_oto)
        ngenteni_port(port_oto, proses_oto, tenggat=30)
        # Port sing padha dienggo pendengar tantangan sauntara
        # nalika njaluk sertifikat pisanan; baleni nganti server
        # HTTPS tenanan sing mangsuli.
        kode_oto, isi_oto, galat_oto = 1, "", ""
        tenggat_oto = time.time() + 20
        while time.time() < tenggat_oto:
            kode_oto, isi_oto, galat_oto = curl(port_oto, "localhost",
                                                wadhah / "ca.pem", "--http1.1")
            if kode_oto == 0 and "otomatis" in isi_oto:
                break
            time.sleep(0.5)
        cek("layani_https_otomatis nglayani sertifikat ACME",
            kode_oto == 0 and "otomatis" in isi_oto, galat_oto)
        order_awal = ca_oto.cacah_order
        sert_awal = (wadhah_oto / "localhost.sertifikat.pem").read_bytes()
        tenggat = time.time() + 30
        sert_anyar = sert_awal
        while time.time() < tenggat:
            sert_anyar = (wadhah_oto / "localhost.sertifikat.pem").read_bytes()
            if ca_oto.cacah_order > order_awal and sert_anyar != sert_awal:
                break
            time.sleep(0.5)
        cek("pengawas anyari sertifikat cendhak ing latar",
            ca_oto.cacah_order > order_awal and sert_anyar != sert_awal,
            f"order {order_awal} -> {ca_oto.cacah_order}, "
            f"sertifikat owah={sert_anyar != sert_awal}")
        kode_oto2, isi_oto2, galat_oto2 = curl(port_oto, "localhost",
                                               wadhah / "ca.pem", "--http1.1")
        cek("server tetep nglayani sawise anyari (rotasi)",
            kode_oto2 == 0 and "otomatis" in isi_oto2, galat_oto2)
        mandheg(proses_oto)
        proses_kabeh.remove(proses_oto)
        ca_oto.server.shutdown()
    finally:
        for proses in proses_kabeh:
            mandheg(proses)
    print()
    if GAGAL:
        print(f"GAGAL {len(GAGAL)}: {', '.join(GAGAL)}")
        print(f"wadhah uji: {wadhah}")
        return 1
    print("KABEH LULUS tls_acme_e2e")
    shutil.rmtree(wadhah, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
