#!/usr/bin/env python3
"""E2E pengerasan backend/layanan v0.13, kabeh loopback.

Program uji Jowo dikompile binari bootstrap backend asli,
banjur serang saka njaba: alamat bind pilihan (lan kabukten mung 127.0.0.1 ing
/proc/net/tcp), wates saben alamat IP (laju lan bebarengan, 429), token
CSRF kaiket sesi (formulir/sirah/multipart, lintas sesi ditolak), Origin
WebSocket (padha Host, lintas panggonan, tanpa Origin, dhaptar idin,
"null", ganda), berkas ajeg gedhe di-streaming lan >64 MiB 413, Expect
100-continue sawise validasi, LF thok ditolak, sesi awet 0600 mung
cithakan sing urip sawise urip-maneh, cathetan tanpa pitakon/rahasia,
soket rusak tanpa panic, berkas sauntara atomik, HTTPS alamat pilihan,
lan siji program .jowo liwat jowo sungguhan kalebu galat jinising.

Jalankan: python3 uji/pengerasan_e2e.py [jalur-jowo]
Binari utama dari argumen, JOWO_BIN/JOWO, atau asil/jowo.
Butuh: openssl CLI, libssl.so.3, libcrypto.so.3,
libsqlite3.so.0, libargon2.so.1. Mung Linux (maca /proc/net/tcp).
"""
import hashlib
import os
import shutil
import socket
import ssl
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOT = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
    or OYOT / "asil" / "jowo").resolve()
GAGAL = []


def cek(jeneng, bener, rinci=""):
    print(("OK   " if bener else "GAGAL") + f" {jeneng}" + ("" if bener else f"  {rinci!r}"))
    if not bener:
        GAGAL.append(jeneng)


PROGRAM_UJI = r'''# Program uji pengerasan Jowo: dikompile binari bootstrap
# backend asli, lalu diserang dari luar oleh Python.
nganggo layanan

fungsi folder_uji() -> tulisan:
    mbalekake sakubeng("UJI_FOLDER")

fungsi nangani(klien: sambungan, p: panjaluk):
    iki jalur = jalur_http(p)
    yen jalur == "/":
        kirim_teks(klien, 200, "halo kuwat")
    liyane yen wiwitan(jalur, "/statis"):
        layani_statis(klien, p, folder_uji() + "/statis", "/statis")
    liyane yen jalur == "/isi":
        kirim_teks(klien, 200, "isi=" + isi_http(p))
    liyane yen jalur == "/mlebu":
        iki tandha = layanan.gawe_sesi(param_query(p, "sapa"))
        layanan.kirim_karo_sesi(klien, 200, "mlebu", tandha, salah)
    liyane yen jalur == "/sapa":
        cocogake layanan.sesi_sapa(p):
            Ana(sapa): kirim_teks(klien, 200, sapa)
            OraAna: kirim_teks(klien, 200, "ora ana")
    liyane yen jalur == "/tandha-csrf":
        iki t = layanan.tandha_csrf(p)
        yen t == "":
            kirim_teks(klien, 401, "durung mlebu")
        liyane:
            kirim_teks(klien, 200, t)
    liyane yen jalur == "/owahi":
        yen layanan.csrf_bener(p):
            kirim_teks(klien, 200, "owah")
        liyane:
            kirim_teks(klien, 403, "csrf ora sah")
    liyane yen jalur == "/ws":
        yen ora layanan.tampani_websocket(klien, p):
            kirim_teks(klien, 400, "dudu websocket")
            mbalekake
        iki urip = bener
        nalika urip:
            cocogake layanan.waca_pesen(klien):
                Ana(pesen):
                    urip = layanan.kirim_pesen(klien, "bali:" + pesen)
                OraAna: urip = salah
    liyane:
        kirim_teks(klien, 404, "ora ana")

fungsi siyapake():
    iki wates = sakubeng("UJI_WATES")
    yen wates != "":
        iki koma = 0
        kanggo i ing 0 nganti dawa(wates) - 1:
            yen aksara(wates, i) == 44:
                koma = i
        iki ok = atur_wates_sambungan(
            tulisan_dadi_utuh(potong_tulisan(wates, 0, koma)),
            tulisan_dadi_utuh(potong_tulisan(wates, koma + 1, dawa(wates))))
        yen ora ok:
            nulis_galat("atur wates gagal")
    yen sakubeng("UJI_CATHETAN") != "":
        iki _c = atur_cathetan_layanan(bener)
    iki sesi = sakubeng("UJI_SESI")
    yen sesi != "":
        cocogake layanan.atur_berkas_sesi(sesi):
            Kasil(n): nulis "sesi_kawaca=Ok(" + dadi_tulisan(n) + ")"
            Kliru(e): nulis "sesi_kawaca=Err(" + e + ")"
    iki asal = sakubeng("UJI_ASAL")
    yen asal != "":
        yen ora layanan.ngidini_asal_websocket(asal):
            nulis_galat("ngidini asal gagal")

yen argumen(0) == "http":
    siyapake()
    layani_http_alamat(argumen(2), tulisan_dadi_utuh(argumen(1)), nangani)
yen argumen(0) == "https":
    siyapake()
    layanan.layani_https_alamat("127.0.0.1",
        tulisan_dadi_utuh(argumen(1)), argumen(2), argumen(3), nangani)
yen argumen(0) == "mentah":
    iki server = ngrungokake_alamat("127.0.0.1",
        tulisan_dadi_utuh(argumen(1)))
    iki klien = terima(server)
    iki p = waca_http(klien)
    kirim_teks(klien, 200,
        "mentah " + metode_http(p) + " " + jalur_http(p))
    tutup(klien)
yen argumen(0) == "sesi":
    cocogake layanan.atur_berkas_sesi(argumen(1)):
        Kasil(n): nulis "atur=Ok(" + dadi_tulisan(n) + ")"
        Kliru(e): nulis "atur=Err(" + e + ")"
yen argumen(0) == "rusak":
    # Kabeh iki biyen panic utawa bisa panic; saiki kudu bali rapi.
    iki a = ngrungokake_alamat("alamat-ora-ana-xyz.invalid", 8080)
    iki b = ngrungokake_alamat("127.0.0.1", 70000)
    iki c = sambung("127.0.0.1", tulisan_dadi_utuh(argumen(1)))
    iki d = terima(a)
    nulis "rusak=" + dadi_tulisan(ora sambungan_bener(a))
        + " " + dadi_tulisan(ora sambungan_bener(b))
        + " " + dadi_tulisan(ora sambungan_bener(c))
        + " " + dadi_tulisan(ora sambungan_bener(d))
        + " waca=\\"" + waca(c) + "\\""
        + " galat_http=" + dadi_tulisan(panjaluk_galat(waca_http(c)))
    nulis "wates_rusak=" + dadi_tulisan(atur_wates_sambungan(0, 10))
        + " " + dadi_tulisan(atur_wates_sambungan(16, 0))
        + " asal_rusak="
        + dadi_tulisan(layanan.ngidini_asal_websocket("dudu-asal"))
        + " " + dadi_tulisan(
            layanan.ngidini_asal_websocket("https://x.example/dalan"))
    # Atomik: symlink ing target ora ditututi, korban ora owah,
    # lan ora ana berkas sauntara sing keri.
    nulis "nulis=" + dadi_tulisan(
        nulis_berkas(folder_uji() + "/target.txt", "anyar"))
    nulis "nulis_rusak=" + dadi_tulisan(nulis_berkas("..", "x"))
'''


def port_bebas():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def waca_kabeh(s):
    potong = []
    while True:
        try:
            b = s.recv(65536)
        except (ConnectionResetError, ssl.SSLError):
            break
        if not b:
            break
        potong.append(b)
    return b"".join(potong)


def panjaluk(port, mentah, konteks=None):
    # v0.23.0 server terus-sambung kanthi baku; klien mentah iki maca
    # nganti sokete tutup, dadi njaluk close cetha kajaba panjaluke
    # wis duwe sirah Connection dhewe (tuladhane Upgrade).
    sirah, pamisah, isi = mentah.partition(b"\r\n\r\n")
    if pamisah and b"connection:" not in sirah.lower():
        mentah = sirah + b"\r\nConnection: close" + pamisah + isi
    s = socket.create_connection(("127.0.0.1", port), timeout=10)
    if konteks is not None:
        s = konteks.wrap_socket(s, server_hostname="localhost")
    s.sendall(mentah)
    asil = waca_kabeh(s)
    s.close()
    return asil


def takon(port, cara="GET", dalan="/", isi=b"", sirah=""):
    if isinstance(isi, str):
        isi = isi.encode()
    mentah = (f"{cara} {dalan} HTTP/1.1\r\nHost: localhost:{port}\r\n{sirah}"
              f"Content-Length: {len(isi)}\r\n\r\n").encode() + isi
    return panjaluk(port, mentah)


KUNCI_WS = "dGhlIHNhbXBsZSBub25jZQ=="


def ws_sirah(port, tambahan="", host=None):
    s = socket.create_connection(("127.0.0.1", port), timeout=10)
    s.sendall((
        f"GET /ws HTTP/1.1\r\nHost: {host or f'localhost:{port}'}\r\n{tambahan}"
        "Upgrade: websocket\r\nConnection: Upgrade\r\n"
        f"Sec-WebSocket-Key: {KUNCI_WS}\r\nSec-WebSocket-Version: 13\r\n\r\n"
    ).encode())
    buffer = b""
    while b"\r\n\r\n" not in buffer:
        b = s.recv(4096)
        if not b:
            break
        buffer += b
    s.close()
    return buffer


def ngenteni(port, proses):
    """Siji sambungan probe sing kasil (dietung wates, elinga ing uji laju)."""
    for _ in range(200):
        if proses.poll() is not None:
            raise RuntimeError(f"server mati: {proses.stderr.read()}")
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1):
                return
        except OSError:
            time.sleep(0.05)
    raise RuntimeError("server ora tangi")


def alamat_ngrungokake(port):
    """Alamat lokal soket LISTEN ing /proc/net/tcp (0100007F = 127.0.0.1)."""
    for baris in Path("/proc/net/tcp").read_text().splitlines()[1:]:
        perangan = baris.split()
        alamat, p = perangan[1].rsplit(":", 1)
        if int(p, 16) == port and perangan[3] == "0A":
            return alamat
    return None


def main():
    sementara = Path(tempfile.mkdtemp(prefix="pengerasan-e2e-"))
    proses_kabeh = []

    def uripake(args, lingkungan, port=None):
        proses = subprocess.Popen(args, env=lingkungan, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, text=True)
        proses_kabeh.append(proses)
        if port:
            ngenteni(port, proses)
        return proses

    try:
        if not JOWO.is_file():
            print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
                  "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, atau "
                  "letakkan hasil bootstrap di asil/jowo)")
            return 1
        (sementara / "uji.jowo").write_text(PROGRAM_UJI, encoding="utf-8")
        asil = subprocess.run(
            [str(JOWO), str(sementara / "uji.jowo"), "-o",
             str(sementara / "uji"), "--backend=asli"],
            capture_output=True, text=True, timeout=300)
        cek("kompile program uji pengerasan backend asli",
            asil.returncode == 0, (asil.stdout + asil.stderr)[-2000:])
        if asil.returncode:
            return 1
        binari = str(sementara / "uji")
        lingkungan = dict(os.environ, UJI_FOLDER=str(sementara))

        # ---- soket rusak, wates/asal rusak, nulis atomik (tanpa server)
        (sementara / "korban.txt").write_text("korban wutuh")
        os.symlink(sementara / "korban.txt", sementara / "target.txt")
        metu = subprocess.run([binari, "rusak", str(port_bebas())], env=lingkungan,
                              capture_output=True, text=True, timeout=20)
        cek("ngiket/nyambung/nampa rusak tanpa panic, kode 0",
            metu.returncode == 0 and "rusak=true true true true" in metu.stdout
            and "panic" not in metu.stderr, (metu.stdout, metu.stderr))
        cek("waca soket rusak kosong, waca_http 400",
            'waca="" galat_http=400' in metu.stdout, metu.stdout)
        cek("wates lan asal rusak ditolak",
            "wates_rusak=false false asal_rusak=false false" in metu.stdout, metu.stdout)
        cek("nulis_berkas ora nututi symlink, ora ana sauntara keri",
            (sementara / "korban.txt").read_text() == "korban wutuh"
            and (sementara / "target.txt").read_text() == "anyar"
            and not (sementara / "target.txt").is_symlink()
            and not list(sementara.glob("*jowo-sementara*"))
            and "nulis=true" in metu.stdout and "nulis_rusak=false" in metu.stdout,
            metu.stdout)

        # ---- berkas sesi rusak / izin longgar
        longgar = sementara / "longgar.sesi"
        longgar.write_text("jowo-sesi-1\n"); longgar.chmod(0o644)
        metu = subprocess.run([binari, "sesi", str(longgar)], capture_output=True, text=True)
        cek("berkas sesi 0644 ditolak", "atur=Err(" in metu.stdout and "600" in metu.stdout,
            metu.stdout)
        rusak = sementara / "rusak.sesi"
        rusak.write_text("jowo-sesi-1\nsapa wae iki\n"); rusak.chmod(0o600)
        metu = subprocess.run([binari, "sesi", str(rusak)], capture_output=True, text=True)
        cek("berkas sesi rusak Kliru, dudu sesi kosong meneng-meneng",
            "atur=Err(" in metu.stdout, metu.stdout)
        # Berkas sesi Wojo v0.1.x: sirah lawas diwaca, sesi urip ora ilang.
        lawas = sementara / "lawas.sesi"
        tandha_lawas = "a" * 64
        cithakan_lawas = hashlib.sha256(tandha_lawas.encode()).hexdigest()
        entek_lawas = int(time.time()) + 3600
        lawas.write_text(
            f"wojo-sesi-1\n{cithakan_lawas} {entek_lawas} - "
            f"{'Arin'.encode().hex()}\n")
        lawas.chmod(0o600)
        metu = subprocess.run([binari, "sesi", str(lawas)], capture_output=True, text=True)
        cek("berkas sesi lawas wojo-sesi-1 diwaca siji sesi urip",
            "atur=Ok(1)" in metu.stdout, metu.stdout + metu.stderr)

        # ---- server utama: 127.0.0.1, cathetan, sesi awet, asal diidini
        (sementara / "statis").mkdir()
        isi_gedhe = bytes(range(256)) * 8192          # 2 MiB
        (sementara / "statis/gedhe.bin").write_bytes(isi_gedhe)
        with open(sementara / "statis/kegedhen.bin", "wb") as f:
            f.truncate(64 * 1024 * 1024 + 1)          # sparse, cepet
        berkas_sesi = sementara / "sesi.jowo"
        env_utama = dict(lingkungan, UJI_CATHETAN="1", UJI_SESI=str(berkas_sesi),
                         UJI_ASAL="http://localhost:5173")
        port = port_bebas()
        proses = uripake([binari, "http", str(port), "127.0.0.1"], env_utama, port)
        cek("ngiket mung 127.0.0.1, dudu 0.0.0.0",
            alamat_ngrungokake(port) == "0100007F", alamat_ngrungokake(port))
        cek("http jalan", b"halo kuwat" in takon(port, dalan="/?rahasia=aja-dicathet"))

        # LF thok / campuran
        cek("LF thok 400", b" 400 " in panjaluk(
            port, b"GET / HTTP/1.1\nHost: x\n\n"))
        cek("LF thok ing tengah sirah CRLF 400", b" 400 " in panjaluk(
            port, b"GET / HTTP/1.1\r\nHost: x\nX-A: b\r\n\r\n"))
        cek("chunked LF thok 400", b" 400 " in panjaluk(
            port, b"POST /isi HTTP/1.1\r\nHost: x\r\nTransfer-Encoding: chunked\r\n\r\n"
                  b"3\nabc\r\n0\r\n\r\n"))
        cek("isi sing ngandhut LF tetep wutuh",
            b"isi=a\nb\nc" in takon(port, "POST", "/isi", b"a\nb\nc"))

        # Expect 100-continue sawise validasi
        wangsulan = panjaluk(port, b"POST /isi HTTP/1.1\r\nHost: x\r\n"
                             b"Content-Length: 1048577\r\nExpect: 100-continue\r\n\r\n")
        cek("Expect isi kegedhen: 413 tanpa 100",
            b" 413 " in wangsulan and b"100 Continue" not in wangsulan, wangsulan)
        wangsulan = panjaluk(port, b"POST /isi HTTP/1.1\r\nHost: x\r\n"
                             b"Transfer-Encoding: gzip\r\nExpect: 100-continue\r\n\r\n")
        cek("Expect TE ora didhukung: 501 tanpa 100",
            b" 501 " in wangsulan and b"100 Continue" not in wangsulan, wangsulan)
        with socket.create_connection(("127.0.0.1", port), timeout=10) as s:
            s.sendall(b"POST /isi HTTP/1.1\r\nHost: x\r\nContent-Length: 4\r\n"
                      b"Expect: 100-continue\r\nConnection: close\r\n\r\n")
            wiwitan = s.recv(4096)
            s.sendall(b"sah!")
            pungkasan = waca_kabeh(s)
        cek("Expect sah: 100 banjur 200",
            b"100 Continue" in wiwitan and b" 200 " in pungkasan
            and b"isi=sah!" in pungkasan, (wiwitan, pungkasan))

        # Berkas ajeg
        wangsulan = takon(port, dalan="/statis/gedhe.bin")
        sirah, _, isi = wangsulan.partition(b"\r\n\r\n")
        cek("berkas 2 MiB di-streaming persis byte",
            b" 200 " in sirah and hashlib.sha256(isi).digest()
            == hashlib.sha256(isi_gedhe).digest(), (sirah, len(isi)))
        cek("berkas >64 MiB 413", b" 413 " in takon(port, dalan="/statis/kegedhen.bin"))
        cek("HEAD berkas gedhe tanpa isi",
            takon(port, "HEAD", "/statis/gedhe.bin").endswith(b"\r\n\r\n"))

        # CSRF
        def mlebu(sapa):
            w = takon(port, dalan=f"/mlebu?sapa={sapa}").decode()
            return [b for b in w.split("\r\n") if b.startswith("Set-Cookie:")][0] \
                .split("sesi_jowo=")[1].split(";")[0]

        tandha_a, tandha_b = mlebu("Arin"), mlebu("Budi")
        kuki_a = f"Cookie: sesi_jowo={tandha_a}\r\n"
        kuki_b = f"Cookie: sesi_jowo={tandha_b}\r\n"
        cek("tandha csrf tanpa sesi 401", b" 401 " in takon(port, dalan="/tandha-csrf"))
        csrf = takon(port, dalan="/tandha-csrf", sirah=kuki_a) \
            .split(b"\r\n\r\n", 1)[1].decode()
        cek("tandha csrf 64 heksa", len(csrf) == 64, csrf)
        formulir = "Content-Type: application/x-www-form-urlencoded\r\n"
        cek("csrf formulir sesi dhewe 200", b" 200 " in takon(
            port, "POST", "/owahi", f"tandha_csrf={csrf}", formulir + kuki_a))
        cek("csrf lintas sesi 403", b" 403 " in takon(
            port, "POST", "/owahi", f"tandha_csrf={csrf}", formulir + kuki_b))
        cek("tanpa tandha csrf 403", b" 403 " in takon(
            port, "POST", "/owahi", "", formulir + kuki_a))
        cek("csrf palsu 403", b" 403 " in takon(
            port, "POST", "/owahi", "tandha_csrf=" + "0" * 64, formulir + kuki_a))
        cek("csrf sirah X-Tandha-CSRF 200", b" 200 " in takon(
            port, "POST", "/owahi", "", kuki_a + f"X-Tandha-CSRF: {csrf}\r\n"))
        boundary = "----UjiCsrf"
        body = (f"--{boundary}\r\nContent-Disposition: form-data; "
                f"name=\"tandha_csrf\"\r\n\r\n{csrf}\r\n--{boundary}--\r\n").encode()
        cek("csrf bageyan multipart 200", b" 200 " in takon(
            port, "POST", "/owahi", body,
            f"Content-Type: multipart/form-data; boundary={boundary}\r\n" + kuki_a))

        # Origin WebSocket
        cek("ws Origin padha Host 101", b" 101 " in ws_sirah(
            port, f"Origin: http://localhost:{port}\r\n"))
        cek("ws Origin lintas panggonan 400", b" 400 " in ws_sirah(
            port, "Origin: https://jahat.example\r\n"))
        cek("ws Origin port liya 400", b" 400 " in ws_sirah(
            port, f"Origin: http://localhost:{port + 1}\r\n"))
        cek("ws tanpa Origin (klien dudu browser) 101", b" 101 " in ws_sirah(port))
        cek("ws Origin ing dhaptar idin 101", b" 101 " in ws_sirah(
            port, "Origin: http://localhost:5173\r\n"))
        cek("ws Origin null 400", b" 400 " in ws_sirah(port, "Origin: null\r\n"))
        cek("ws Origin ganda 400", b" 400 " in ws_sirah(
            port, f"Origin: http://localhost:{port}\r\nOrigin: https://jahat.example\r\n"))

        # Berkas sesi + cathetan, banjur urip-maneh
        cek("berkas sesi 0600",
            stat.S_IMODE(berkas_sesi.stat().st_mode) == 0o600,
            oct(berkas_sesi.stat().st_mode))
        isi_sesi = berkas_sesi.read_text()
        cek("tandha mentah ora ana ing berkas sesi, mung cithakan",
            tandha_a not in isi_sesi and csrf not in isi_sesi
            and hashlib.sha256(tandha_a.encode()).hexdigest() in isi_sesi, isi_sesi)
        proses.kill()
        _, cathetan = proses.communicate(timeout=10)
        cek("cathetan cara/dalan/kode/wektu",
            "GET / 200 " in cathetan and "ms" in cathetan, cathetan[-800:])
        cek("cathetan tanpa pitakon lan tandha",
            "aja-dicathet" not in cathetan and tandha_a not in cathetan
            and csrf not in cathetan, cathetan[-800:])
        proses = uripake([binari, "http", str(port), "127.0.0.1"], env_utama, port)
        cek("sesi urip sawise urip-maneh",
            takon(port, dalan="/sapa", sirah=kuki_a).endswith(b"Arin"))
        cek("tandha csrf lawas isih sah sawise urip-maneh", b" 200 " in takon(
            port, "POST", "/owahi", f"tandha_csrf={csrf}", formulir + kuki_a))
        proses.kill(); proses.communicate(timeout=10)

        # ---- alamat rusak / port dienggo: mandheg cetha, dudu panic
        metu = subprocess.run([binari, "http", str(port_bebas()),
                               "alamat-ora-ana-xyz.invalid"],
                              env=lingkungan, capture_output=True, text=True, timeout=20)
        cek("alamat rusak: kode 1, pesen cetha, tanpa panic",
            metu.returncode == 1 and "ora bisa ngrungokake" in metu.stderr
            and "panic" not in metu.stderr, (metu.returncode, metu.stderr))
        with socket.socket() as cekel:
            cekel.bind(("127.0.0.1", 0)); cekel.listen(1)
            metu = subprocess.run([binari, "http", str(cekel.getsockname()[1]),
                                   "127.0.0.1"], env=lingkungan,
                                  capture_output=True, text=True, timeout=20)
        cek("port wis dienggo: kode 1 tanpa panic",
            metu.returncode == 1 and "panic" not in metu.stderr, metu.stderr)

        # ---- laju: probe dietung 1, wates 5/menit
        port = port_bebas()
        proses = uripake([binari, "http", str(port), "127.0.0.1"],
                         dict(lingkungan, UJI_WATES="16,5"), port)
        asil = [takon(port) for _ in range(4)]
        cek("laju ing njero wates 200", all(b" 200 " in w for w in asil), asil)
        wangsulan = takon(port)
        cek("laju ngluwihi wates 429 + Retry-After",
            b" 429 " in wangsulan and b"Retry-After:" in wangsulan, wangsulan)
        proses.kill(); proses.communicate(timeout=10)

        # ---- bebarengan: 2 sambungan meneng nyekel jatah alamat
        port = port_bebas()
        proses = uripake([binari, "http", str(port), "127.0.0.1"],
                         dict(lingkungan, UJI_WATES="2,1000"), port)
        time.sleep(0.3)   # probe rampung dhisik
        meneng = []
        for _ in range(2):
            s = socket.create_connection(("127.0.0.1", port), timeout=10)
            s.sendall(b"GET / HTTP/1.1\r\n")     # sirah durung jangkep
            meneng.append(s)
        time.sleep(0.4)
        cek("sambungan katelu saka alamat padha 429", b" 429 " in takon(port))
        for s in meneng:
            s.close()
        bali = False
        for _ in range(50):
            if b" 200 " in takon(port):
                bali = True
                break
            time.sleep(0.1)
        cek("jatah bali sawise sambungan ditutup", bali)
        proses.kill(); proses.communicate(timeout=10)

        # ---- TCP mentah alamat pilihan
        port = port_bebas()
        proses = uripake([binari, "mentah", str(port)], lingkungan)
        for _ in range(200):
            try:
                wangsulan = panjaluk(port, b"GET /mentah HTTP/1.1\r\nHost: x\r\n\r\n")
                break
            except OSError:
                time.sleep(0.05)
        cek("ngrungokake_alamat mentah jalan", b"mentah GET /mentah" in wangsulan,
            wangsulan)
        proses.wait(timeout=10)

        # ---- HTTPS alamat pilihan
        sertifikat, kunci = sementara / "sert.pem", sementara / "kunci.pem"
        subprocess.run(
            ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
             "-keyout", str(kunci), "-out", str(sertifikat), "-days", "1",
             "-subj", "/CN=localhost",
             "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1",
             "-addext", "basicConstraints=critical,CA:TRUE"],
            check=True, capture_output=True)
        port = port_bebas()
        proses = uripake([binari, "https", str(port), str(sertifikat), str(kunci)],
                         lingkungan, port)
        cek("https ngiket mung 127.0.0.1", alamat_ngrungokake(port) == "0100007F",
            alamat_ngrungokake(port))
        konteks = ssl.create_default_context(cafile=str(sertifikat))
        cek("https alamat pilihan jalan", b"halo kuwat" in panjaluk(
            port, b"GET / HTTP/1.1\r\nHost: localhost\r\n\r\n", konteks))
        proses.kill(); proses.communicate(timeout=10)
        # Wates TLS dipriksa sadurunge jabat tangan: probe dietung 1,
        # sambungan sabanjure mung ditutup (dudu 429 ing njero TLS).
        port = port_bebas()
        proses = uripake([binari, "https", str(port), str(sertifikat), str(kunci)],
                         dict(lingkungan, UJI_WATES="16,1"), port)
        try:
            konteks.wrap_socket(socket.create_connection(("127.0.0.1", port),
                                                         timeout=10),
                                server_hostname="localhost")
            ditutup = False
        except (ssl.SSLError, ConnectionResetError, OSError):
            ditutup = True
        cek("https ngluwihi wates ditutup sadurunge jabat tangan", ditutup)
        proses.kill(); proses.communicate(timeout=10)

        # ---- program .jowo liwat jowo sungguhan
        port = port_bebas()
        port_mentah = port_bebas()
        berkas_sesi_jowo = sementara / "sesi-jowo.jowo"
        (sementara / "kuwat.jowo").write_text(f'''
nganggo layanan

fungsi nangani(klien: sambungan, p: panjaluk):
    yen dalan_cocog(p, "GET", "/ws"):
        yen ora layanan.tampani_websocket(klien, p):
            kirim_tulisan(klien, 400, "dudu websocket\\n")
        mbalekake
    kirim_tulisan(klien, 200, "jowo kuwat\\n")

iki w = atur_wates_sambungan(8, 300)
iki c = atur_cathetan_layanan(bener)
iki a = layanan.ngidini_asal_websocket("http://localhost:5173")
iki mentah = ngrungokake_alamat("127.0.0.1", {port_mentah})
cocogake layanan.atur_berkas_sesi("{berkas_sesi_jowo}"):
    Kasil(n): nulis w, c, a, n
    Kliru(e): nulis "sesi galat", e
layani_http_alamat("127.0.0.1", {port}, nangani)
''')
        asil = subprocess.run([str(JOWO),
                               str(sementara / "kuwat.jowo"),
                               "-o", str(sementara / "kuwat")],
                              capture_output=True, text=True)
        cek("jowo ngompile API pengerasan", asil.returncode == 0,
            asil.stdout + asil.stderr)
        if asil.returncode == 0:
            proses = uripake([str(sementara / "kuwat")], dict(os.environ), port)
            cek("program jowo ngiket 127.0.0.1 lan ngladeni",
                alamat_ngrungokake(port) == "0100007F"
                and b"jowo kuwat" in takon(port))
            cek("program jowo: berkas sesi 0600 lan pendengar mentah urip",
                stat.S_IMODE(berkas_sesi_jowo.stat().st_mode) == 0o600
                and alamat_ngrungokake(port_mentah) == "0100007F")
            cek("program jowo: Origin lintas panggonan 400",
                b" 400 " in ws_sirah(port, "Origin: https://jahat.example\r\n"))
            proses.kill(); proses.communicate(timeout=10)
        (sementara / "kliru.jowo").write_text('''
fungsi nangani(klien: sambungan, p: panjaluk):
    kirim_tulisan(klien, 200, "x")

layani_http_alamat("127.0.0.1", "wolung ewu", nangani)
''')
        asil = subprocess.run([str(JOWO),
                               str(sementara / "kliru.jowo"),
                               "-o", str(sementara / "kliru")],
                              capture_output=True, text=True)
        cek("port tulisan ditolak pemeriksa jinising",
            asil.returncode != 0 and "jinising" in (asil.stdout + asil.stderr),
            asil.stdout + asil.stderr)

        print()
        if GAGAL:
            print(f"GAGAL {len(GAGAL)}: {GAGAL}")
            return 1
        print("KABEH LULUS")
        return 0
    finally:
        for proses in proses_kabeh:
            if proses.poll() is None:
                proses.kill()
        shutil.rmtree(sementara, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
