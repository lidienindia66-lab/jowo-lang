#!/usr/bin/env python3
"""E2E API portabel layanan: kripto, WebSocket klien/server, OAuth2.

Kompile program Jowo sungguhan nganggo jowo ing folder sementara,
banjur uji:
- kripto: vektor SHA-256/512 lan HMAC RFC 4231, base64url/heksa
  ketat (padding/bit turahan ditolak), acak aman, AES-256-GCM
  roundtrip/nonce beda/tamper/kunci lan konteks kliru, Argon2id
  sandi lan kunci saka sandi, jembatan berkas biner 0..255.
- WebSocket: server biner echo + ping + teks ditolak 1003 liwat
  klien mentah Python; klien Jowo ws loopback (teks, biner, ping/
  pong loro arah, fragmentasi, tutup) lan wss TLS kaverifikasi
  nganggo CA lokal JOWO_BERKAS_CA, tanpa CA ditolak.
- OAuth2 mock lokal sungguhan (HTTP loopback lan HTTPS CA lokal):
  PKCE S256 bener/salah, state salah ditolak, Device Flow polling
  authorization_pending/slow_down, Client Credentials, refresh,
  cabut, info panganggo, panemu issuer, http non-loopback lan
  alihan ora aman ditolak, rahasia/token ora metu ing stdout.
- Hansip conto kriptografi/websocket_klien/oauth2/layanan_aman,
  lan target Windows gagal cetha kanggo pustaka layanan.

Lakokake: python3 uji/layanan_portabel_e2e.py
Butuh: cargo/rustc, openssl CLI, libssl.so.3, libcrypto.so.3,
libsqlite3.so.0, libargon2.so.1.
"""
import base64
import hashlib
import json
import os
import shutil
import socket
import ssl
import struct
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

OYOT = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOT / "asil" / "jowo")
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))
for _k in ("JOWO_DALAN", "JOWO_PUSTAKA", "JOWO_BERKAS_CA"):
    ENV.pop(_k, None)
GAGAL, CACAH = [], 0


def cek(jeneng, kahanan, rinci=""):
    global CACAH
    CACAH += 1
    print(("OK   " if kahanan else "GAGAL") + f" {jeneng}"
          + ("" if kahanan else f"  {str(rinci)[:600]!r}"))
    if not kahanan:
        GAGAL.append(jeneng)


def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def port_bebas():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def kompile(wadhah, jeneng, sumber):
    berkas = wadhah / f"{jeneng}.jowo"
    berkas.write_text(sumber, encoding="utf-8")
    binari = wadhah / jeneng
    r = subprocess.run([str(JOWO), str(berkas), "-o", str(binari)],
                       capture_output=True, text=True, env=ENV, timeout=300)
    cek(f"kompile {jeneng}", r.returncode == 0, r.stdout + r.stderr)
    return binari


def lakokake(binari, env=None, wates=60):
    return subprocess.run([str(binari)], capture_output=True, text=True,
                          env=dict(ENV, **(env or {})), timeout=wates)


def tandha(weton):
    """Baris 'kunci=nilai' dadi dict."""
    metu = {}
    for baris in weton.splitlines():
        if "=" in baris:
            k, v = baris.split("=", 1)
            metu[k.strip()] = v.strip()
    return metu


PROGRAM_KRIPTO = r'''
nganggo layanan

fungsi mlaku() -> asil<utuh, tulisan>:
    nulis "sha256=" + layanan.kripto_sha256("abc")
    nulis "sha512=" + layanan.kripto_sha512("abc")
    nulis "sha256_bita=" + layanan.kripto_sha256_bita("YWJj")?
    nulis "hmac=" + layanan.kripto_hmac_sha256(sakubeng("KUNCI_HMAC"), "Hi There")?
    nulis "hmac_bita=" + layanan.kripto_hmac_sha256_bita(sakubeng("KUNCI_HMAC"), layanan.base64url_saka_teks("Hi There"))?
    nulis "b64=" + layanan.base64url_saka_teks("halo?")
    nulis "b64_bali=" + layanan.teks_saka_base64url("aGFsbz8")?
    nulis "heksa=" + layanan.heksa_saka_teks("abc")
    nulis "heksa_bali=" + layanan.teks_saka_heksa("616263")?
    nulis "heksa_saka_b64=" + layanan.heksa_saka_base64url("AAEC")?
    nulis "b64_saka_heksa=" + layanan.base64url_saka_heksa("000102")?
    cocogake layanan.teks_saka_base64url("aGFsbz8="):
        Kasil(x): nulis "padding=lolos"
        Kliru(e): nulis "padding=ditolak"
    cocogake layanan.teks_saka_base64url("AB"):
        Kasil(x): nulis "bit_turahan=lolos"
        Kliru(e): nulis "bit_turahan=ditolak"
    cocogake layanan.teks_saka_base64url("A"):
        Kasil(x): nulis "dawa1=lolos"
        Kliru(e): nulis "dawa1=ditolak"
    cocogake layanan.teks_saka_heksa("abc"):
        Kasil(x): nulis "heksa_ganjil=lolos"
        Kliru(e): nulis "heksa_ganjil=ditolak"
    iki acak1 = layanan.acak_bita(32)?
    iki acak2 = layanan.acak_bita(32)?
    nulis "acak_dawa=" + dadi_tulisan(dawa(acak1))
    nulis "acak_beda=" + dadi_tulisan(acak1 != acak2)
    cocogake layanan.acak_bita(0):
        Kasil(x): nulis "acak0=lolos"
        Kliru(e): nulis "acak0=ditolak"
    cocogake layanan.acak_bita(4097):
        Kasil(x): nulis "acak_gedhe=lolos"
        Kliru(e): nulis "acak_gedhe=ditolak"
    nulis "padha=" + dadi_tulisan(layanan.padha_ajeg("tandha", "tandha"))
    nulis "padha_beda=" + dadi_tulisan(layanan.padha_ajeg("tandha", "tandhb"))
    nulis "padha_dawa=" + dadi_tulisan(layanan.padha_ajeg("tandha", "tandha1"))
    iki kunci = layanan.kripto_kunci_anyar()?
    nulis "kunci_dawa=" + dadi_tulisan(dawa(kunci))
    iki kotak1 = layanan.kripto_enkripsi(kunci, "cathetan rahasia")?
    iki kotak2 = layanan.kripto_enkripsi(kunci, "cathetan rahasia")?
    nulis "kotak_awalan=" + dadi_tulisan(wiwitan(kotak1, "jowo1."))
    nulis "kotak_nonce_beda=" + dadi_tulisan(kotak1 != kotak2)
    nulis "dekripsi=" + layanan.kripto_dekripsi(kunci, kotak1)?
    nulis "dekripsi_kosong=" + dadi_tulisan(layanan.kripto_dekripsi(kunci, layanan.kripto_enkripsi(kunci, "")?)? == "")
    cocogake layanan.kripto_dekripsi(kunci, kotak1 + "x"):
        Kasil(x): nulis "tamper=lolos"
        Kliru(e): nulis "tamper=ditolak"
    iki kunci_liya = layanan.kripto_kunci_anyar()?
    cocogake layanan.kripto_dekripsi(kunci_liya, kotak1):
        Kasil(x): nulis "kunci_kliru=lolos"
        Kliru(e): nulis "kunci_kliru=ditolak"
    cocogake layanan.kripto_enkripsi("AAEC", "isi"):
        Kasil(x): nulis "kunci_cendhak=lolos"
        Kliru(e): nulis "kunci_cendhak=ditolak"
    cocogake layanan.kripto_dekripsi(kunci, "jowo0.AAEC"):
        Kasil(x): nulis "versi_asing=lolos"
        Kliru(e): nulis "versi_asing=ditolak"
    iki kotak_konteks = layanan.kripto_enkripsi_konteks(kunci, "isi", "panganggo:7")?
    nulis "konteks_bener=" + layanan.kripto_dekripsi_konteks(kunci, kotak_konteks, "panganggo:7")?
    cocogake layanan.kripto_dekripsi_konteks(kunci, kotak_konteks, "panganggo:8"):
        Kasil(x): nulis "konteks_kliru=lolos"
        Kliru(e): nulis "konteks_kliru=ditolak"
    iki data_bita = sakubeng("DATA_BITA")
    iki kotak_bita = layanan.kripto_enkripsi_bita(kunci, data_bita)?
    nulis "bita_bali_cocog=" + dadi_tulisan(layanan.kripto_dekripsi_bita(kunci, kotak_bita)? == data_bita)
    nulis "berkas_b64=" + layanan.berkas_dadi_base64url(sakubeng("BERKAS_MLEBU"))?
    nulis "berkas_ditulis=" + dadi_tulisan(layanan.base64url_dadi_berkas(sakubeng("BERKAS_METU"), data_bita)?)
    iki cithakan = layanan.sandi_digawe("sandi-uji-123")?
    nulis "argon2id_awalan=" + dadi_tulisan(wiwitan(cithakan, "$argon2id$"))
    nulis "sandi_cocog=" + dadi_tulisan(layanan.sandi_cocog("sandi-uji-123", cithakan))
    nulis "sandi_kliru=" + dadi_tulisan(layanan.sandi_cocog("sandi-uji-124", cithakan))
    iki uyah = layanan.base64url_saka_teks("uyah-uji-16-bita")
    iki kunci_sandi1 = layanan.kripto_kunci_saka_sandi("sandi-uji-123", uyah)?
    iki kunci_sandi2 = layanan.kripto_kunci_saka_sandi("sandi-uji-123", uyah)?
    iki kunci_sandi3 = layanan.kripto_kunci_saka_sandi("sandi-uji-123", layanan.base64url_saka_teks("uyah-liya-16-bit"))?
    nulis "kunci_sandi_dawa=" + dadi_tulisan(dawa(kunci_sandi1))
    nulis "kunci_sandi_ajeg=" + dadi_tulisan(kunci_sandi1 == kunci_sandi2)
    nulis "kunci_sandi_uyah_beda=" + dadi_tulisan(kunci_sandi1 != kunci_sandi3)
    mbalekake Kasil(0)

cocogake mlaku():
    Kasil(n): nulis "rampung=0"
    Kliru(e): nulis "galat=" + e
'''


def uji_kripto(wadhah):
    berkas_mlebu = wadhah / "bita.bin"
    berkas_metu = wadhah / "bita-metu.bin"
    kabeh_bita = bytes(range(256))
    berkas_mlebu.write_bytes(kabeh_bita)
    binari = kompile(wadhah, "kripto", PROGRAM_KRIPTO)
    r = lakokake(binari, {
        "KUNCI_HMAC": b64url(b"\x0b" * 20),
        "DATA_BITA": b64url(kabeh_bita),
        "BERKAS_MLEBU": str(berkas_mlebu),
        "BERKAS_METU": str(berkas_metu),
    })
    t = tandha(r.stdout)
    cek("program kripto mlaku", r.returncode == 0 and t.get("rampung") == "0",
        r.stdout + r.stderr)
    cek("vektor SHA-256 abc",
        t.get("sha256") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad", t)
    cek("vektor SHA-512 abc",
        t.get("sha512") == "ddaf35a193617abacc417349ae20413112e6fa4e89a97ea20a9eeee64b55d39a2192992a274fc1a836ba3c23a3feebbd454d4423643ce80e2a9ac94fa54ca49f", t)
    cek("SHA-256 bita base64url", t.get("sha256_bita") == t.get("sha256"), t)
    # RFC 4231 kasus 1: kunci 20 x 0x0b, data "Hi There".
    cek("vektor HMAC-SHA256 RFC 4231",
        t.get("hmac") == "b0344c61d8db38535ca8afceaf0bf12b881dc200c9833da726e9376c2e32cff7", t)
    cek("HMAC bita padha", t.get("hmac_bita") == t.get("hmac"), t)
    cek("base64url/heksa roundtrip",
        t.get("b64") == "aGFsbz8" and t.get("b64_bali") == "halo?"
        and t.get("heksa") == "616263" and t.get("heksa_bali") == "abc"
        and t.get("heksa_saka_b64") == "000102"
        and t.get("b64_saka_heksa") == "AAEC", t)
    cek("base64url/heksa rusak ditolak",
        t.get("padding") == "ditolak" and t.get("bit_turahan") == "ditolak"
        and t.get("dawa1") == "ditolak" and t.get("heksa_ganjil") == "ditolak", t)
    cek("acak aman dawa/beda/wates",
        t.get("acak_dawa") == "43" and t.get("acak_beda") == "true"
        and t.get("acak0") == "ditolak" and t.get("acak_gedhe") == "ditolak", t)
    cek("padha_ajeg",
        t.get("padha") == "true" and t.get("padha_beda") == "false"
        and t.get("padha_dawa") == "false", t)
    cek("AES-256-GCM roundtrip nonce beda wangun jowo1",
        t.get("kunci_dawa") == "43" and t.get("kotak_awalan") == "true"
        and t.get("kotak_nonce_beda") == "true"
        and t.get("dekripsi") == "cathetan rahasia"
        and t.get("dekripsi_kosong") == "true", t)
    cek("AES-256-GCM tamper/kunci/versi ditolak",
        t.get("tamper") == "ditolak" and t.get("kunci_kliru") == "ditolak"
        and t.get("kunci_cendhak") == "ditolak"
        and t.get("versi_asing") == "ditolak", t)
    cek("AES-256-GCM konteks AAD",
        t.get("konteks_bener") == "isi" and t.get("konteks_kliru") == "ditolak", t)
    cek("enkripsi bita 0..255 roundtrip", t.get("bita_bali_cocog") == "true", t)
    cek("berkas dadi base64url 0..255",
        t.get("berkas_b64") == b64url(kabeh_bita), t.get("berkas_b64"))
    cek("base64url dadi berkas atomik 0..255",
        t.get("berkas_ditulis") == "256"
        and berkas_metu.read_bytes() == kabeh_bita, t)
    cek("Argon2id sandi_digawe/sandi_cocog",
        t.get("argon2id_awalan") == "true" and t.get("sandi_cocog") == "true"
        and t.get("sandi_kliru") == "false", t)
    cek("kunci saka sandi Argon2id ajeg/uyah beda",
        t.get("kunci_sandi_dawa") == "43"
        and t.get("kunci_sandi_ajeg") == "true"
        and t.get("kunci_sandi_uyah_beda") == "true", t)


# ------------------------------------------------------------ mock OAuth2

class KahananMock:
    def __init__(self):
        self.tantangan = ""
        self.polling_piranti = 0
        self.panjaluk = []


MOCK = KahananMock()
RAHASIA_UJI = "rahasia-uji-ora-oleh-metu"
TOKEN_UJI = "token-akses-uji-ora-oleh-metu"


class NanganiMock(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def wangsuli(self, kode, objek):
        isi = json.dumps(objek).encode() if objek is not None else b""
        self.send_response(kode)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(isi)))
        self.end_headers()
        if isi:
            self.wfile.write(isi)

    def do_GET(self):
        MOCK.panjaluk.append(("GET", self.path))
        if self.path == "/.well-known/openid-configuration":
            inang = self.headers.get("Host", "")
            skema = "https" if isinstance(self.connection, ssl.SSLSocket) else "http"
            penerbit = f"{skema}://{inang}"
            self.wangsuli(200, {
                "issuer": penerbit,
                "authorization_endpoint": penerbit + "/oauth/authorize",
                "token_endpoint": penerbit + "/oauth/token",
                "device_authorization_endpoint": penerbit + "/oauth/device",
                "revocation_endpoint": penerbit + "/oauth/revoke",
                "userinfo_endpoint": penerbit + "/oauth/userinfo",
            })
        elif self.path == "/oauth/userinfo":
            if self.headers.get("Authorization") == f"Bearer {TOKEN_UJI}":
                self.wangsuli(200, {"sub": "panganggo-1", "name": "Panganggo Uji"})
            else:
                self.wangsuli(401, {"error": "invalid_token"})
        else:
            self.wangsuli(404, {"error": "not_found"})

    def do_POST(self):
        dawa = int(self.headers.get("Content-Length", "0"))
        mentah = self.rfile.read(dawa).decode()
        MOCK.panjaluk.append(("POST", self.path, mentah,
                              self.headers.get("Content-Type", "")))
        if self.path == "/echo-json":
            self.wangsuli(200, {"ditampa": json.loads(mentah or "{}"),
                                "sirah_uji": self.headers.get("X-Uji", "")})
            return
        isian = {k: v[0] for k, v in parse_qs(mentah).items()}
        if self.path == "/oauth/device":
            if isian.get("client_id") != "klien-uji":
                self.wangsuli(401, {"error": "invalid_client"})
                return
            MOCK.polling_piranti = 0
            self.wangsuli(200, {
                "device_code": "kode-piranti-uji",
                "user_code": "ABCD-EFGH",
                "verification_uri": "http://127.0.0.1/device",
                "expires_in": 600,
                "interval": 1,
            })
            return
        if self.path == "/oauth/revoke":
            if isian.get("token") == TOKEN_UJI and \
                    isian.get("client_id") == "klien-uji":
                self.wangsuli(200, None)
            else:
                self.wangsuli(400, {"error": "invalid_request"})
            return
        if self.path != "/oauth/token":
            self.wangsuli(404, {"error": "not_found"})
            return
        grant = isian.get("grant_type", "")
        if grant == "authorization_code":
            verifier = isian.get("code_verifier", "")
            tantangan = b64url(hashlib.sha256(verifier.encode()).digest())
            if isian.get("code") != "kode-uji" or \
                    isian.get("redirect_uri") != "http://127.0.0.1:8765/callback" or \
                    isian.get("client_id") != "klien-uji" or \
                    tantangan != MOCK.tantangan:
                self.wangsuli(400, {"error": "invalid_grant",
                                    "error_description": "kode utawa verifier ora cocog"})
                return
            self.wangsuli(200, {"access_token": TOKEN_UJI,
                                "refresh_token": "refresh-uji",
                                "token_type": "Bearer", "expires_in": 3600})
        elif grant == "client_credentials":
            if isian.get("client_id") != "klien-uji" or \
                    isian.get("client_secret") != RAHASIA_UJI:
                self.wangsuli(401, {"error": "invalid_client"})
                return
            self.wangsuli(200, {"access_token": TOKEN_UJI,
                                "token_type": "Bearer", "expires_in": 3600})
        elif grant == "urn:ietf:params:oauth:grant-type:device_code":
            if isian.get("device_code") != "kode-piranti-uji":
                self.wangsuli(400, {"error": "invalid_grant"})
                return
            MOCK.polling_piranti += 1
            if MOCK.polling_piranti == 1:
                self.wangsuli(400, {"error": "authorization_pending"})
            elif MOCK.polling_piranti == 2:
                self.wangsuli(400, {"error": "slow_down"})
            else:
                self.wangsuli(200, {"access_token": TOKEN_UJI,
                                    "token_type": "Bearer", "expires_in": 3600})
        elif grant == "refresh_token":
            if isian.get("refresh_token") != "refresh-uji":
                self.wangsuli(400, {"error": "invalid_grant"})
                return
            self.wangsuli(200, {"access_token": TOKEN_UJI,
                                "refresh_token": "refresh-uji-anyar",
                                "token_type": "Bearer", "expires_in": 3600})
        else:
            self.wangsuli(400, {"error": "unsupported_grant_type"})


PROGRAM_OAUTH = r'''
nganggo layanan

fungsi mlaku() -> asil<utuh, tulisan>:
    iki pangkalan = sakubeng("PANGKALAN")
    iki titik_token = pangkalan + "/oauth/token"
    iki verifier = sakubeng("VERIFIER_UJI")
    yen verifier == "":
        verifier = layanan.oauth2_pkce_verifier_anyar()?
    nulis "verifier_anyar_dawa=" + dadi_tulisan(dawa(layanan.oauth2_pkce_verifier_anyar()?))
    iki tantangan = layanan.oauth2_pkce_tantangan(verifier)?
    nulis "tantangan=" + tantangan
    iki kahanan = layanan.oauth2_kahanan_anyar()?
    iki url = layanan.oauth2_url_idin(pangkalan + "/oauth/authorize", "klien-uji", "http://127.0.0.1:8765/callback", "openid profil", kahanan, tantangan, layanan.oauth2_nonce_anyar()?)? 
    nulis "url_s256=" + dadi_tulisan(ngandhut(url, "code_challenge_method=S256"))
    nulis "url_kahanan=" + dadi_tulisan(ngandhut(url, "state=" + kahanan))
    nulis "url_alih_kode=" + dadi_tulisan(ngandhut(url, "redirect_uri=http%3A%2F%2F127.0.0.1%3A8765%2Fcallback"))
    iki alih_bener = "http://127.0.0.1:8765/callback?code=kode-uji&state=" + kahanan
    nulis "urai_kode=" + layanan.oauth2_urai_alih(alih_bener, kahanan)?
    cocogake layanan.oauth2_urai_alih("http://127.0.0.1:8765/callback?code=kode-uji&state=salah", kahanan):
        Kasil(x): nulis "state_salah=lolos"
        Kliru(e): nulis "state_salah=ditolak"
    cocogake layanan.oauth2_urai_alih("http://127.0.0.1:8765/callback?error=access_denied&state=" + kahanan, kahanan):
        Kasil(x): nulis "error_alih=lolos"
        Kliru(e): nulis "error_alih=" + e
    cocogake layanan.oauth2_url_idin(pangkalan + "/oauth/authorize", "klien-uji", "http://contoh.id/callback", "", kahanan, tantangan, ""):
        Kasil(x): nulis "alih_http_asing=lolos"
        Kliru(e): nulis "alih_http_asing=ditolak"
    cocogake layanan.oauth2_kredensial_klien("http://contoh.id/oauth/token", "klien-uji", sakubeng("RAHASIA"), ""):
        Kasil(x): nulis "http_asing=lolos"
        Kliru(e): nulis "http_asing=ditolak"
    # Verifier salah: mock mriksa S256 lan nolak invalid_grant.
    iki verifier_salah = layanan.oauth2_pkce_verifier_anyar()?
    cocogake layanan.oauth2_tukar_kode(titik_token, "klien-uji", "", "kode-uji", "http://127.0.0.1:8765/callback", verifier_salah):
        Kasil(x): nulis "pkce_salah=lolos"
        Kliru(e): nulis "pkce_salah=" + e
    iki token = layanan.oauth2_tukar_kode(titik_token, "klien-uji", "", "kode-uji", "http://127.0.0.1:8765/callback", verifier)?
    nulis "tukar_kode=jinis:" + layanan.oauth2_isi(token, "token_type") + " umur:" + dadi_tulisan(layanan.oauth2_isi_utuh(token, "expires_in"))
    iki token_cc = layanan.oauth2_kredensial_klien(titik_token, "klien-uji", sakubeng("RAHASIA"), "maca")?
    nulis "kredensial_klien=" + layanan.oauth2_isi(token_cc, "token_type")
    cocogake layanan.oauth2_kredensial_klien(titik_token, "klien-uji", "rahasia-salah", ""):
        Kasil(x): nulis "rahasia_salah=lolos"
        Kliru(e): nulis "rahasia_salah=" + e
    iki piranti = layanan.oauth2_piranti_wiwit(pangkalan + "/oauth/device", "klien-uji", "", "")?
    nulis "piranti_kode_panganggo=" + layanan.oauth2_isi(piranti, "user_code")
    nulis "piranti_interval=" + dadi_tulisan(layanan.oauth2_isi_utuh(piranti, "interval"))
    iki kode_piranti = layanan.oauth2_isi(piranti, "device_code")
    cocogake layanan.oauth2_piranti_takon(titik_token, "klien-uji", "", kode_piranti):
        Kasil(x): nulis "polling1=lolos"
        Kliru(e): nulis "polling1=" + e
    cocogake layanan.oauth2_piranti_takon(titik_token, "klien-uji", "", kode_piranti):
        Kasil(x): nulis "polling2=lolos"
        Kliru(e): nulis "polling2=" + e
    iki token_piranti = layanan.oauth2_piranti_takon(titik_token, "klien-uji", "", kode_piranti)?
    nulis "polling3=" + layanan.oauth2_isi(token_piranti, "token_type")
    iki token_anyar = layanan.oauth2_anyari(titik_token, "klien-uji", "", layanan.oauth2_isi(token, "refresh_token"))?
    nulis "anyari=" + layanan.oauth2_isi(token_anyar, "token_type")
    nulis "cabut=" + dadi_tulisan(layanan.oauth2_cabut(pangkalan + "/oauth/revoke", "klien-uji", "", layanan.oauth2_isi(token, "access_token"), "access_token")?)
    iki info = layanan.oauth2_info_panganggo(pangkalan + "/oauth/userinfo", layanan.oauth2_isi(token, "access_token"))?
    nulis "info_sub=" + layanan.oauth2_isi(info, "sub")
    iki panemu = layanan.oauth2_panemu(pangkalan)?
    nulis "panemu_token=" + layanan.oauth2_isi(panemu, "token_endpoint")
    iki kode_http = layanan.http_kirim("POST", pangkalan + "/echo-json", ["X-Uji: halo"], "{\"a\":1}", "application/json")?
    nulis "http_kode=" + dadi_tulisan(kode_http)
    nulis "http_isi=" + layanan.http_isi_pungkasan()
    nulis "http_sirah=" + layanan.http_sirah_pungkasan("content-type")
    nulis "form=" + layanan.http_form(["a b", "c&d", "kunci", "nilai"])?
    mbalekake Kasil(0)

cocogake mlaku():
    Kasil(n): nulis "rampung=0"
    Kliru(e): nulis "galat=" + e
'''


def uji_oauth(wadhah, pangkalan, env_tambahan=None, jeneng="oauth"):
    verifier = b64url(bytes(range(32)))
    MOCK.tantangan = b64url(hashlib.sha256(verifier.encode()).digest())
    MOCK.polling_piranti = 0
    binari = kompile(wadhah, jeneng, PROGRAM_OAUTH)
    env = {"PANGKALAN": pangkalan, "RAHASIA": RAHASIA_UJI,
           "VERIFIER_UJI": verifier}
    env.update(env_tambahan or {})
    r = lakokake(binari, env)
    t = tandha(r.stdout)
    cek(f"program oauth {jeneng} mlaku",
        r.returncode == 0 and t.get("rampung") == "0", r.stdout + r.stderr)
    cek("PKCE verifier anyar 43 aksara, tantangan S256 persis",
        t.get("verifier_anyar_dawa") == "43"
        and t.get("tantangan") == MOCK.tantangan, t)
    cek("URL idin S256/state/alih kakode",
        t.get("url_s256") == "true" and t.get("url_kahanan") == "true"
        and t.get("url_alih_kode") == "true", t)
    cek("urai alih kode bener, state salah lan error ditolak",
        t.get("urai_kode") == "kode-uji"
        and t.get("state_salah") == "ditolak"
        and t.get("error_alih", "").startswith("access_denied"), t)
    cek("alihan http asing lan titik http asing ditolak",
        t.get("alih_http_asing") == "ditolak"
        and t.get("http_asing") == "ditolak", t)
    cek("PKCE verifier salah ditolak mock invalid_grant",
        t.get("pkce_salah", "").startswith("invalid_grant"), t)
    cek("tukar kode PKCE bener dadi token",
        t.get("tukar_kode") == "jinis:Bearer umur:3600", t)
    cek("client credentials bener, rahasia salah ditolak",
        t.get("kredensial_klien") == "Bearer"
        and t.get("rahasia_salah", "").startswith("invalid_client"), t)
    cek("device flow polling pending/slow_down/rampung",
        t.get("piranti_kode_panganggo") == "ABCD-EFGH"
        and t.get("piranti_interval") == "1"
        and t.get("polling1", "").startswith("authorization_pending")
        and t.get("polling2", "").startswith("slow_down")
        and t.get("polling3") == "Bearer", t)
    cek("refresh lan cabut token",
        t.get("anyari") == "Bearer" and t.get("cabut") == "1", t)
    cek("info panganggo Bearer lan panemu issuer",
        t.get("info_sub") == "panganggo-1"
        and t.get("panemu_token") == pangkalan + "/oauth/token", t)
    cek("http_kirim POST JSON + sirah, http_form kakode",
        t.get("http_kode") == "200"
        and '"sirah_uji": "halo"' in t.get("http_isi", "")
        and "application/json" in t.get("http_sirah", "")
        and t.get("form") == "a%20b=c%26d&kunci=nilai", t)
    cek("rahasia lan token ora metu ing stdout/stderr program",
        RAHASIA_UJI not in r.stdout + r.stderr
        and TOKEN_UJI not in r.stdout + r.stderr
        and verifier not in r.stdout + r.stderr, r.stdout)
    return r


# ------------------------------------------------------------ WebSocket

def ws_frame(opcode, isi, mask=None, fin=True):
    sirah = bytes([(0x80 if fin else 0) | opcode])
    bit_mask = 0x80 if mask else 0
    if len(isi) < 126:
        sirah += bytes([bit_mask | len(isi)])
    elif len(isi) <= 0xFFFF:
        sirah += bytes([bit_mask | 126]) + struct.pack(">H", len(isi))
    else:
        sirah += bytes([bit_mask | 127]) + struct.pack(">Q", len(isi))
    if mask:
        sirah += mask
        isi = bytes(b ^ mask[i % 4] for i, b in enumerate(isi))
    return sirah + isi


def ws_waca_frame(soket):
    def persis(n):
        data = b""
        while len(data) < n:
            potong = soket.recv(n - len(data))
            if not potong:
                raise ConnectionError("sambungan ditutup")
            data += potong
        return data
    a, b = persis(2)
    fin, opcode = bool(a & 0x80), a & 0x0F
    dimask, dawa = bool(b & 0x80), b & 0x7F
    if dawa == 126:
        dawa = struct.unpack(">H", persis(2))[0]
    elif dawa == 127:
        dawa = struct.unpack(">Q", persis(8))[0]
    mask = persis(4) if dimask else None
    isi = persis(dawa) if dawa else b""
    if mask:
        isi = bytes(x ^ mask[i % 4] for i, x in enumerate(isi))
    return fin, opcode, dimask, isi


def ws_jabat_tangan(soket):
    data = b""
    while b"\r\n\r\n" not in data:
        potong = soket.recv(4096)
        if not potong:
            raise ConnectionError("jabat tangan pedhot")
        data += potong
    sirah, sisa = data.split(b"\r\n\r\n", 1)
    kunci = ""
    for baris in sirah.decode(errors="replace").split("\r\n")[1:]:
        if baris.lower().startswith("sec-websocket-key:"):
            kunci = baris.split(":", 1)[1].strip()
    terima = base64.b64encode(hashlib.sha1(
        (kunci + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode()
    soket.sendall((
        "HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\n"
        f"Connection: Upgrade\r\nSec-WebSocket-Accept: {terima}\r\n\r\n"
    ).encode())
    return sisa


class ServerWsMock(threading.Thread):
    """Server WebSocket mentah kanggo klien Jowo (ws lan wss)."""

    def __init__(self, konteks_tls=None):
        super().__init__(daemon=True)
        self.port = port_bebas()
        self.konteks_tls = konteks_tls
        self.galat = ""
        self.pong_ditampa = []

    def run(self):
        try:
            with socket.socket() as pendengar:
                pendengar.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                pendengar.bind(("127.0.0.1", self.port))
                pendengar.listen(4)
                pendengar.settimeout(30)
                while True:
                    try:
                        sambungan, _ = pendengar.accept()
                    except socket.timeout:
                        return
                    threading.Thread(target=self.nangani,
                                     args=(sambungan,), daemon=True).start()
        except Exception as e:  # noqa: BLE001
            self.galat = str(e)

    def nangani(self, sambungan):
        try:
            sambungan.settimeout(15)
            if self.konteks_tls:
                sambungan = self.konteks_tls.wrap_socket(sambungan, server_side=True)
            ws_jabat_tangan(sambungan)
            while True:
                fin, opcode, dimask, isi = ws_waca_frame(sambungan)
                if not dimask:
                    sambungan.sendall(ws_frame(8, struct.pack(">H", 1002)))
                    return
                if opcode == 9:  # ping klien -> pong + tandha teks
                    sambungan.sendall(ws_frame(10, isi))
                    sambungan.sendall(ws_frame(1, b"pong-ditampa"))
                elif opcode == 10:  # pong saka klien (wangsulan ping kita)
                    self.pong_ditampa.append(isi)
                    sambungan.sendall(ws_frame(1, b"pong-bener:" + isi))
                elif opcode == 8:
                    sambungan.sendall(ws_frame(8, isi[:2]))
                    return
                elif opcode == 1 and isi == b"pingana":
                    sambungan.sendall(ws_frame(9, b"saka-server"))
                elif opcode == 1 and isi == b"pecah":
                    sambungan.sendall(ws_frame(1, b"pe", fin=False))
                    sambungan.sendall(ws_frame(0, b"cah"))
                elif opcode == 1 and isi == b"tutupen":
                    sambungan.sendall(ws_frame(8, struct.pack(">H", 1000)))
                    return
                elif opcode == 1:
                    sambungan.sendall(ws_frame(1, b"bali:" + isi))
                elif opcode == 2:
                    sambungan.sendall(ws_frame(2, isi))
        except Exception:  # noqa: BLE001
            pass
        finally:
            try:
                sambungan.close()
            except Exception:  # noqa: BLE001
                pass


PROGRAM_WS_KLIEN = r'''
nganggo layanan

fungsi mlaku() -> asil<utuh, tulisan>:
    iki tandha = layanan.websocket_nyambung(sakubeng("WS_URL"), 10000)?
    iki a = layanan.websocket_klien_kirim_teks(tandha, "halo")?
    nulis "teks=" + layanan.websocket_klien_waca(tandha, 10000)?
    iki data = sakubeng("DATA_BITA")
    iki b = layanan.websocket_klien_kirim_bita(tandha, data)?
    nulis "bita_cocog=" + dadi_tulisan(layanan.websocket_klien_waca(tandha, 10000)? == "bita:" + data)
    iki c = layanan.websocket_klien_ping(tandha, layanan.base64url_saka_teks("x"))?
    nulis "ping=" + layanan.websocket_klien_waca(tandha, 10000)?
    iki d = layanan.websocket_klien_kirim_teks(tandha, "pingana")?
    nulis "ping_server=" + layanan.websocket_klien_waca(tandha, 10000)?
    iki e = layanan.websocket_klien_kirim_teks(tandha, "pecah")?
    nulis "pecah=" + layanan.websocket_klien_waca(tandha, 10000)?
    iki f = layanan.websocket_klien_kirim_teks(tandha, "tutupen")?
    nulis "tutup=" + layanan.websocket_klien_waca(tandha, 10000)?
    cocogake layanan.websocket_klien_kirim_teks(tandha, "sawise tutup"):
        Kasil(x): nulis "sawise_tutup=lolos"
        Kliru(g): nulis "sawise_tutup=ditolak"
    mbalekake Kasil(0)

cocogake mlaku():
    Kasil(n): nulis "rampung=0"
    Kliru(e): nulis "galat=" + e
'''


def uji_ws_klien(wadhah, url, env_tambahan=None, jeneng="ws_klien"):
    binari = kompile(wadhah, jeneng, PROGRAM_WS_KLIEN)
    env = {"WS_URL": url, "DATA_BITA": b64url(bytes(range(256)))}
    env.update(env_tambahan or {})
    r = lakokake(binari, env)
    t = tandha(r.stdout)
    cek(f"klien websocket {jeneng} teks/biner/ping/fragmentasi/tutup",
        r.returncode == 0 and t.get("rampung") == "0"
        and t.get("teks") == "teks:bali:halo"
        and t.get("bita_cocog") == "true"
        and t.get("ping") == "teks:pong-ditampa"
        and t.get("ping_server") == "teks:pong-bener:saka-server"
        and t.get("pecah") == "teks:pecah"
        and t.get("tutup") == "tutup:1000"
        and t.get("sawise_tutup") == "ditolak",
        r.stdout + r.stderr)
    return r


PROGRAM_WS_SERVER = r'''
nganggo layanan

fungsi nangani(klien: sambungan, p: panjaluk):
    yen ora layanan.tampani_websocket(klien, p):
        kirim_tulisan(klien, 400, "dudu websocket\n")
        mbalekake
    cocogake layanan.waca_pesen_bita(klien):
        Ana(data):
            iki a = layanan.kirim_pesen_bita(klien, data)
            iki b = layanan.websocket_ping(klien, layanan.base64url_saka_teks("saka-server"))
            # Waca sabanjure: teks kudu ditolak close 1003.
            cocogake layanan.waca_pesen_bita(klien):
                Ana(data2): iki c = layanan.nutup_websocket_kode(klien, 1000)
                OraAna: iki d = bener
        OraAna: iki e = bener

iki port = sakubeng_utuh("PORT_UJI", 8765)
layani_http_alamat("127.0.0.1", port, nangani)
'''


def uji_ws_server(wadhah):
    binari = kompile(wadhah, "ws_server", PROGRAM_WS_SERVER)
    port = port_bebas()
    proses = subprocess.Popen([str(binari)], env=dict(ENV, PORT_UJI=str(port)),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              text=True)
    try:
        for _ in range(100):
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=1):
                    break
            except OSError:
                time.sleep(0.05)
        kunci = base64.b64encode(b"0123456789abcdef").decode()
        with socket.create_connection(("127.0.0.1", port), timeout=10) as s:
            s.sendall((
                "GET /ws HTTP/1.1\r\nHost: 127.0.0.1\r\nUpgrade: websocket\r\n"
                "Connection: Upgrade\r\n"
                f"Sec-WebSocket-Key: {kunci}\r\nSec-WebSocket-Version: 13\r\n\r\n"
            ).encode())
            data = b""
            while b"\r\n\r\n" not in data:
                data += s.recv(4096)
            cek("server websocket Jowo nampa upgrade 101",
                b" 101 " in data.split(b"\r\n")[0], data[:200])
            isi_bita = bytes(range(256))
            s.sendall(ws_frame(2, isi_bita, mask=b"\x01\x02\x03\x04"))
            fin, opcode, dimask, isi = ws_waca_frame(s)
            cek("server websocket biner echo 0..255 tanpa mask",
                opcode == 2 and isi == isi_bita and not dimask,
                (opcode, len(isi), dimask))
            fin, opcode, dimask, isi = ws_waca_frame(s)
            cek("server websocket ngirim ping",
                opcode == 9 and isi == b"saka-server", (opcode, isi))
            s.sendall(ws_frame(10, isi, mask=b"\x05\x06\x07\x08"))
            s.sendall(ws_frame(1, b"teks ora dikarepake", mask=b"\x09\x0a\x0b\x0c"))
            fin, opcode, dimask, isi = ws_waca_frame(s)
            kode = struct.unpack(">H", isi[:2])[0] if len(isi) >= 2 else 0
            cek("server websocket biner nolak teks close 1003",
                opcode == 8 and kode == 1003, (opcode, kode))
    finally:
        proses.terminate()
        try:
            proses.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proses.kill()


def gawe_sertifikat(wadhah):
    """CA lokal + sertifikat server DNS:localhost (tanpa IP SAN)."""
    def openssl(*args):
        subprocess.run(["openssl", *args], cwd=wadhah, check=True,
                       capture_output=True, text=True)
    openssl("req", "-x509", "-newkey", "rsa:2048", "-nodes",
            "-keyout", "ca-kunci.pem", "-out", "ca.pem", "-days", "2",
            "-subj", "/CN=CA Uji Jowo",
            "-addext", "basicConstraints=critical,CA:TRUE")
    openssl("req", "-newkey", "rsa:2048", "-nodes",
            "-keyout", "server-kunci.pem", "-out", "server.csr",
            "-subj", "/CN=localhost")
    (wadhah / "server.ext").write_text(
        "subjectAltName=DNS:localhost\n", encoding="utf-8")
    openssl("x509", "-req", "-in", "server.csr", "-CA", "ca.pem",
            "-CAkey", "ca-kunci.pem", "-CAcreateserial",
            "-out", "server.pem", "-days", "2",
            "-extfile", "server.ext")
    konteks = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    konteks.minimum_version = ssl.TLSVersion.TLSv1_2
    konteks.load_cert_chain(wadhah / "server.pem", wadhah / "server-kunci.pem")
    return konteks, wadhah / "ca.pem"


def main():
    # Binari utama adalah binari Jowo hasil bootstrap; suite tidak
    # membangun kompiler sendiri dan tidak memakai Cargo/rustc.
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, "
              "atau letakkan hasil bootstrap di asil/jowo)")
        return 1
    wadhah = Path(tempfile.mkdtemp(prefix="layanan-portabel-e2e-"))
    server_http = server_https = None
    try:
        for conto in ("kriptografi", "websocket_klien", "oauth2", "layanan_aman"):
            r = subprocess.run(
                [str(JOWO), "hansip", str(OYOT / "uji" / "fixtures" / "contoh-lama" / conto / "utama.jowo")],
                capture_output=True, text=True, env=ENV, timeout=120)
            cek(f"hansip uji/fixtures/contoh-lama/{conto}", r.returncode == 0,
                r.stdout + r.stderr)

        uji_kripto(wadhah)

        # Mock OAuth2 HTTP loopback.
        server_http = ThreadingHTTPServer(("127.0.0.1", 0), NanganiMock)
        threading.Thread(target=server_http.serve_forever, daemon=True).start()
        pangkalan_http = f"http://127.0.0.1:{server_http.server_address[1]}"
        uji_oauth(wadhah, pangkalan_http, jeneng="oauth_http")

        # WebSocket klien ws loopback + server biner Jowo.
        mock_ws = ServerWsMock()
        mock_ws.start()
        time.sleep(0.2)
        uji_ws_klien(wadhah, f"ws://127.0.0.1:{mock_ws.port}/ws",
                     jeneng="ws_klien_loopback")
        # ws menyang inang asing kudu ditolak sadurunge nyambung.
        binari_ws = wadhah / "ws_klien_loopback"
        r = lakokake(binari_ws, {"WS_URL": "ws://contoh.id/ws",
                                 "DATA_BITA": b64url(b"x")})
        cek("ws inang asing ditolak (kudu wss)",
            "galat=" in r.stdout and "wss" in r.stdout, r.stdout + r.stderr)
        uji_ws_server(wadhah)

        # HTTPS/WSS nganggo CA lokal operator.
        konteks_tls, berkas_ca = gawe_sertifikat(wadhah)
        server_https = ThreadingHTTPServer(("127.0.0.1", 0), NanganiMock)
        server_https.socket = konteks_tls.wrap_socket(
            server_https.socket, server_side=True)
        threading.Thread(target=server_https.serve_forever, daemon=True).start()
        pangkalan_https = f"https://localhost:{server_https.server_address[1]}"
        uji_oauth(wadhah, pangkalan_https,
                  {"JOWO_BERKAS_CA": str(berkas_ca)}, jeneng="oauth_https")
        # Tanpa CA operator, sertifikat CA lokal ora dipercaya.
        binari_oauth = wadhah / "oauth_https"
        verifier = b64url(bytes(range(32)))
        r = lakokake(binari_oauth, {
            "PANGKALAN": pangkalan_https, "RAHASIA": RAHASIA_UJI,
            "VERIFIER_UJI": verifier})
        cek("https CA ora dikenal ditolak tanpa JOWO_BERKAS_CA",
            "galat=" in r.stdout and "rampung=0" not in r.stdout,
            r.stdout + r.stderr)
        # Jeneng inang ora cocog karo sertifikat (IP lawan DNS SAN).
        r = lakokake(binari_oauth, {
            "PANGKALAN": f"https://127.0.0.1:{server_https.server_address[1]}",
            "RAHASIA": RAHASIA_UJI, "VERIFIER_UJI": verifier,
            "JOWO_BERKAS_CA": str(berkas_ca)})
        cek("https jeneng inang ora cocog sertifikat ditolak",
            "galat=" in r.stdout and "rampung=0" not in r.stdout,
            r.stdout + r.stderr)

        mock_wss = ServerWsMock(konteks_tls)
        mock_wss.start()
        time.sleep(0.2)
        uji_ws_klien(wadhah, f"wss://localhost:{mock_wss.port}/ws",
                     {"JOWO_BERKAS_CA": str(berkas_ca)},
                     jeneng="ws_klien_wss")
        r = lakokake(wadhah / "ws_klien_wss", {
            "WS_URL": f"wss://localhost:{mock_wss.port}/ws",
            "DATA_BITA": b64url(b"x")})
        cek("wss CA ora dikenal ditolak tanpa JOWO_BERKAS_CA",
            "galat=" in r.stdout and "rampung=0" not in r.stdout,
            r.stdout + r.stderr)

        # Windows: pustaka layanan durung ana backend-e, gagal cetha
        # nalika kompile, dudu meneng utawa setengah mlaku.
        sumber = wadhah / "windows.jowo"
        sumber.write_text(
            'nganggo layanan\nnulis layanan.kripto_sha256("abc")\n',
            encoding="utf-8")
        r = subprocess.run(
            [str(JOWO), str(sumber), "-o", str(wadhah / "windows.exe"),
             "--target", "x86_64-pc-windows-gnu"],
            capture_output=True, text=True, env=ENV, timeout=120)
        cek("target Windows layanan gagal cetha nalika kompile",
            r.returncode != 0 and "Windows" in r.stdout + r.stderr,
            r.stdout + r.stderr)
    finally:
        for server in (server_http, server_https):
            if server is not None:
                server.shutdown()
        shutil.rmtree(wadhah, ignore_errors=True)
    print(f"\n{CACAH - len(GAGAL)}/{CACAH} pemeriksaan lolos")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
