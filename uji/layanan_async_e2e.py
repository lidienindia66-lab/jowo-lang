#!/usr/bin/env python3
"""E2E layanan/data async inti backend asli (v0.27.0 tahap 3).

Tanpa nganggo laras. Sing dibuktekake: 20 panggilan upstream
alon 100 ms saka 1 worker rampung paralel lan halo tetep
cepet sajrone ngenteni, timeout klien HTTP resik banjur halo
200, SQLite saka handler bebarengan bener, kolam watesan
timeout/balekake, cache memori proses kalebu kedaluwarsa,
template web.cithakan_teks padha karo shim skrip.cithakan_teks,
antrean kerja ngenteni dibangunake antre_kerja, WebSocket
klien bebarengan, lan PostgreSQL bebarengan (checkout pool,
pg_sleep paralel, prepared, timeout mbatalake) yen server
ana; yen ora ana bageyan PostgreSQL DILEWATI karo sebab.

Lakokake: JOWO=/dalan/jowo python3 uji/layanan_async_e2e.py
Binari jowo kudu duwe pustaka/ ing sandhinge.
"""
import base64
import hashlib
import os
import pwd
import secrets
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
GAGAL = []
CACAH = 0
RAHASIA = []


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    teks = str(katerangan)
    for rahasia in RAHASIA:
        if rahasia:
            teks = teks.replace(rahasia, "***")
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {teks[:500]}"))
    if not kahanan:
        GAGAL.append(jeneng)


def kompile(w, jeneng, sumber):
    p = w / f"{jeneng}.jowo"
    p.write_text(sumber)
    binari = w / jeneng
    env = dict(os.environ, JOWO_TANPA_CACHE="1")
    r = subprocess.run([str(JOWO), "kompile", str(p), "-o", str(binari),
                        "--target", "linux-x86_64"],
                       capture_output=True, text=True, timeout=300, env=env)
    if r.returncode != 0:
        priksa(f"{jeneng} kompile", False, r.stderr)
        return None
    return binari


def lakokake(binari, env_tambahan=None, cwd=None, timeout=60):
    env = dict(os.environ, JOWO_TANPA_CACHE="1")
    if env_tambahan:
        env.update(env_tambahan)
    wiwit = time.monotonic()
    r = subprocess.run([str(binari)], capture_output=True, text=True,
                       timeout=timeout, env=env, cwd=cwd)
    return r, time.monotonic() - wiwit


SUMBER_SERVER = """
nganggo web
nganggo layanan

fungsi halo(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{\\"pesen\\":\\"halo\\"}")

bebarengan fungsi alon100(klien: sambungan, p: panjaluk) -> kosong:
    ngenteni turu_milidhetik(100)
    web.rute_json(klien, 200, "{\\"pesen\\":\\"alon100\\"}")

bebarengan fungsi alon2000(klien: sambungan, p: panjaluk) -> kosong:
    ngenteni turu_milidhetik(2000)
    web.rute_json(klien, 200, "{\\"pesen\\":\\"alon2000\\"}")

bebarengan fungsi upstream(klien: sambungan, p: panjaluk) -> kosong:
    iki asil = ngenteni layanan.http_kirim_bebarengan("GET", "http://127.0.0.1:PORT/alon100", [], "", "", 5000)
    cocogake asil:
        Kasil(w):
            web.rute_json(klien, 200, "{\\"upstream\\":" + dadi_tulisan(w.kode) + "}")
        Kliru(_sebab):
            web.rute_json(klien, 502, "{\\"galat\\":\\"upstream\\"}")

bebarengan fungsi upstream_wates(klien: sambungan, p: panjaluk) -> kosong:
    iki asil = ngenteni layanan.http_kirim_bebarengan("GET", "http://127.0.0.1:PORT/alon2000", [], "", "", 300)
    cocogake asil:
        Kasil(w):
            web.rute_json(klien, 200, "{\\"upstream\\":" + dadi_tulisan(w.kode) + "}")
        Kliru(_sebab):
            web.rute_json(klien, 502, "{\\"galat\\":\\"wates\\"}")

bebarengan fungsi db(klien: sambungan, p: panjaluk) -> kosong:
    cocogake layanan.gawe_kolam_sqlite("JALUR_DB", 2):
        Kasil(kolam):
            iki _gawe = ngenteni layanan.lakokake_sqlite_bebarengan(salinan(kolam), "CREATE TABLE IF NOT EXISTS cathetan (isi TEXT)", [], 5000)
            iki _lebok = ngenteni layanan.lakokake_sqlite_bebarengan(salinan(kolam), "INSERT INTO cathetan VALUES ('x')", [], 5000)
            iki asil = ngenteni layanan.takon_sqlite_bebarengan(salinan(kolam), "SELECT count(*) FROM cathetan", [], 5000)
            cocogake asil:
                Kasil(baris):
                    web.rute_json(klien, 200, "{\\"cacah\\":" + baris[0][0] + "}")
                Kliru(_sebab):
                    web.rute_json(klien, 500, "{\\"galat\\":\\"db\\"}")
        Kliru(_sebab2):
            web.rute_json(klien, 500, "{\\"galat\\":\\"kolam\\"}")

iki a = web.rute_jupuk("/halo", halo)
iki b = web.rute_jupuk_bebarengan("/alon100", alon100)
iki c = web.rute_jupuk_bebarengan("/alon2000", alon2000)
iki d = web.rute_jupuk_bebarengan("/upstream", upstream)
iki e = web.rute_jupuk_bebarengan("/upstream-wates", upstream_wates)
iki f = web.rute_jupuk_bebarengan("/db", db)
iki g = web.http_atur_worker(1)
iki h = web.rute_atur_cathetan(salah)
iki i = web.rute_atur_wates(10000, 1000000)
nulis "siyap"
web.rute_mlaku("127.0.0.1", PORT)
"""

SUMBER_PROGRAM = """
nganggo layanan
nganggo web
nganggo skrip
nganggo data

bebarengan fungsi gawean() -> asil<tulisan, tulisan>:
    # Kolam watesan: timeout lan balekake kakehan.
    iki kolam = layanan.gawe_kolam(1)?
    iki _g1 = (ngenteni layanan.jupuk_kolam_bebarengan(salinan(kolam), 1000))?
    iki kapindho = ngenteni layanan.jupuk_kolam_bebarengan(salinan(kolam), 100)
    cocogake kapindho:
        Kasil(_n):
            nulis "kolam=ora-timeout"
        Kliru(_sebab):
            nulis "kolam=timeout"
    nulis "balek=" + dadi_tulisan(layanan.balekake_kolam(salinan(kolam)))
    nulis "balek-kakehan=" + dadi_tulisan(layanan.balekake_kolam(salinan(kolam)))
    # Cache memori proses + kedaluwarsa.
    iki _s = (ngenteni layanan.simpen_cache_proses_bebarengan("kunci", "nilai", 1))?
    cocogake ngenteni layanan.jupuk_cache_proses_bebarengan("kunci"):
        Ana(nilai):
            nulis "cache=" + nilai
        OraAna:
            nulis "cache=kosong"
    ngenteni turu_milidhetik(1200)
    cocogake ngenteni layanan.jupuk_cache_proses_bebarengan("kunci"):
        Ana(_nilai2):
            nulis "cache-kedaluwarsa=ora"
        OraAna:
            nulis "cache-kedaluwarsa=iya"
    # Antrean kerja: penunggu dibangunake antre_kerja.
    iki penunggu = wiwit_gaweyan(layanan.jupuk_kerja_bebarengan("uji-async", 30, 5000))
    ngenteni turu_milidhetik(50)
    iki _antre = layanan.antre_kerja("uji-async", "isi-kerja", 0)
    cocogake ngenteni penunggu:
        Kasil(asil_kerja):
            cocogake asil_kerja:
                Kasil(baris):
                    nulis "kerja=" + dadi_tulisan(dawa(baris)) + ":" + baris[0][1]
                Kliru(sebab):
                    nulis "kerja=kliru:" + sebab
        Kliru(sebab_penunggu):
            nulis "kerja=kliru:" + sebab_penunggu
    iki kosong_kerja = ngenteni layanan.jupuk_kerja_bebarengan("uji-async", 30, 100)
    cocogake kosong_kerja:
        Kasil(baris2):
            nulis "kerja-kosong=" + dadi_tulisan(dawa(baris2))
        Kliru(_sebab2):
            nulis "kerja-kosong=kliru"
    # Template web padha karo shim skrip.
    iki isi_data = data.json_objek_kosong()
    iki _atur = data.json_atur(isi_data, "jeneng", data.json_saka_tulisan("<Budi>"))
    iki saka_web = web.cithakan_teks("<h1>{{ jeneng }}</h1>", isi_data, "uji")
    iki saka_skrip = skrip.cithakan_teks("<h1>{{ jeneng }}</h1>", isi_data, "uji")
    cocogake saka_web:
        Kasil(teks_web):
            cocogake saka_skrip:
                Kasil(teks_skrip):
                    nulis "cithakan=" + teks_web + "|" + dadi_tulisan(teks_web == teks_skrip)
                Kliru(sebab3):
                    nulis "cithakan=skrip-kliru:" + sebab3
        Kliru(sebab4):
            nulis "cithakan=web-kliru:" + sebab4
    mbalekake Kasil("rampung")

cocogake lakokake_bebarengan(gawean()):
    Kasil(teks):
        nulis teks
    Kliru(sebab):
        nulis "KLIRU " + sebab
"""

SUMBER_WS = """
nganggo layanan

bebarengan fungsi gawean() -> asil<tulisan, tulisan>:
    iki tandha = (ngenteni layanan.websocket_nyambung_bebarengan("ws://127.0.0.1:PORT/", 5000))?
    iki _kirim = layanan.websocket_klien_kirim_teks(tandha, "halo-ws")?
    iki wangsulan = (ngenteni layanan.websocket_klien_waca_bebarengan(tandha, 5000))?
    iki _tutup = layanan.websocket_klien_tutup(tandha, 1000)
    mbalekake Kasil(wangsulan)

nulis lakokake_bebarengan(gawean())
"""

SUMBER_PG = """
nganggo layanan

bebarengan fungsi turu_pg(pool: utuh) -> asil<tulisan, tulisan>:
    iki s = (ngenteni layanan.pg_jupuk_sambungan_bebarengan(pool, 5000))?
    iki a = (ngenteni layanan.pg_takon_bebarengan(s, "SELECT pg_sleep(0.2) IS NULL", [], 5000))?
    iki _tutup = layanan.pg_tutup_asil(a)
    iki _balek = layanan.pg_balekake_sambungan(s)
    mbalekake Kasil("turu-rampung")

bebarengan fungsi gawean() -> asil<tulisan, tulisan>:
    iki pool = layanan.pg_bukak_pool(2, 5000)?
    iki g1 = wiwit_gaweyan(turu_pg(pool))
    iki g2 = wiwit_gaweyan(turu_pg(pool))
    iki r1 = ngenteni g1
    iki r2 = ngenteni g2
    cocogake r1:
        Kasil(asil1):
            cocogake asil1:
                Kasil(t1):
                    cocogake r2:
                        Kasil(asil2):
                            cocogake asil2:
                                Kasil(t2):
                                    nulis "pg-paralel=" + t1 + "," + t2
                                Kliru(sebab_r2):
                                    nulis "pg-paralel=kliru:" + sebab_r2
                        Kliru(sebab_g2):
                            nulis "pg-paralel=kliru:" + sebab_g2
                Kliru(sebab_r1):
                    nulis "pg-paralel=kliru:" + sebab_r1
        Kliru(sebab_g1):
            nulis "pg-paralel=kliru:" + sebab_g1
    iki s = (ngenteni layanan.pg_jupuk_sambungan_bebarengan(pool, 5000))?
    iki _siyap = layanan.pg_siapake(s, "jupuk_siji", "SELECT $1::bigint + 1")?
    iki a = (ngenteni layanan.pg_takon_siyap_bebarengan(s, "jupuk_siji", ["41"], 5000))?
    cocogake layanan.pg_kothak(a, 0, 0):
        Ana(nilai):
            nulis "pg-siyap=" + nilai
        OraAna:
            nulis "pg-siyap=kosong"
    iki _tutup2 = layanan.pg_tutup_asil(a)
    iki wates = ngenteni layanan.pg_takon_bebarengan(s, "SELECT pg_sleep(2)", [], 200)
    cocogake wates:
        Kasil(_a2):
            nulis "pg-wates=ora-timeout"
        Kliru(_sebab):
            nulis "pg-wates=timeout"
    iki a3 = (ngenteni layanan.pg_takon_bebarengan(s, "SELECT 7", [], 5000))?
    cocogake layanan.pg_kothak(a3, 0, 0):
        Ana(nilai3):
            nulis "pg-sawise-wates=" + nilai3
        OraAna:
            nulis "pg-sawise-wates=kosong"
    iki _tutup3 = layanan.pg_tutup_asil(a3)
    # Checkout timeout: pool 1, sambungan siji dienggo.
    iki pool1 = layanan.pg_bukak_pool(1, 5000)?
    iki s1 = (ngenteni layanan.pg_jupuk_sambungan_bebarengan(pool1, 5000))?
    iki kapindho = ngenteni layanan.pg_jupuk_sambungan_bebarengan(pool1, 200)
    cocogake kapindho:
        Kasil(_s2):
            nulis "pg-checkout=ora-timeout"
        Kliru(_sebab2):
            nulis "pg-checkout=timeout"
    iki _balek1 = layanan.pg_balekake_sambungan(s1)
    iki _balek = layanan.pg_balekake_sambungan(s)
    mbalekake Kasil("rampung")

cocogake lakokake_bebarengan(gawean()):
    Kasil(teks):
        nulis teks
    Kliru(sebab):
        nulis "KLIRU " + sebab
"""


def waca_wangsulan(s):
    data = b""
    while b"\r\n\r\n" not in data:
        potongan = s.recv(65536)
        if not potongan:
            break
        data += potongan
    sirah, _, isi = data.partition(b"\r\n\r\n")
    dawa = 0
    for baris in sirah.split(b"\r\n")[1:]:
        if baris.lower().startswith(b"content-length:"):
            dawa = int(baris.split(b":", 1)[1])
    while len(isi) < dawa:
        potongan = s.recv(65536)
        if not potongan:
            break
        isi += potongan
    kode = int(sirah.split(b" ")[1]) if sirah else 0
    return kode, isi[:dawa].decode(errors="replace")


def panjaluk(port, dalan):
    wiwit = time.monotonic()
    s = socket.create_connection(("127.0.0.1", port), timeout=15)
    s.sendall(f"GET {dalan} HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n".encode())
    kode, isi = waca_wangsulan(s)
    s.close()
    return kode, isi, time.monotonic() - wiwit


def port_kosong():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def uji_server(w):
    port = port_kosong()
    sumber = SUMBER_SERVER.replace("PORT", str(port)).replace(
        "JALUR_DB", str(w / "uji.db"))
    binari = kompile(w, "server", sumber)
    if binari is None:
        return
    proc = subprocess.Popen([str(binari)], stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, cwd=w)
    try:
        siyap = False
        for _ in range(100):
            try:
                kode, _, _ = panjaluk(port, "/halo")
                if kode == 200:
                    siyap = True
                    break
            except OSError:
                time.sleep(0.05)
        priksa("server layanan async siyap", siyap)
        if not siyap:
            return
        # 20 upstream 100 ms bebarengan saka 1 worker.
        asil = [None] * 20

        def njupuk(i):
            asil[i] = panjaluk(port, "/upstream")

        wiwit = time.monotonic()
        ulir = [threading.Thread(target=njupuk, args=(i,)) for i in range(20)]
        for t in ulir:
            t.start()
        time.sleep(0.03)
        kode_halo, _, suwene_halo = panjaluk(port, "/halo")
        for t in ulir:
            t.join()
        total = time.monotonic() - wiwit
        priksa("20 upstream 100ms paralel (<1.0 dtk, serial 2 dtk)",
               all(a and a[0] == 200 for a in asil) and total < 1.0,
               f"total={total:.3f} kode={[a[0] if a else None for a in asil]}")
        print(f"     20 upstream total {total:.3f} dtk")
        priksa("halo cepet sajrone upstream ngenteni (<0.5 dtk)",
               kode_halo == 200 and suwene_halo < 0.5,
               f"kode={kode_halo} suwene={suwene_halo:.3f}")
        # Timeout klien HTTP resik, banjur halo 200.
        kode, isi, suwene = panjaluk(port, "/upstream-wates")
        priksa("timeout klien HTTP dadi 502 cepet",
               kode == 502 and suwene < 1.5, f"kode={kode} suwene={suwene:.3f}")
        kode, _, _ = panjaluk(port, "/halo")
        priksa("halo 200 sawise timeout klien", kode == 200, f"kode={kode}")
        # SQLite handler bebarengan: 10 lebok, cacah pungkasan 10.
        asil_db = [None] * 10

        def njupuk_db(i):
            asil_db[i] = panjaluk(port, "/db")

        ulir = [threading.Thread(target=njupuk_db, args=(i,)) for i in range(10)]
        for t in ulir:
            t.start()
        for t in ulir:
            t.join()
        kode_db, isi_db, _ = panjaluk(port, "/db")
        priksa("SQLite handler bebarengan 10 lebok + 1 pungkasan = 11",
               all(a and a[0] == 200 for a in asil_db)
               and kode_db == 200 and isi_db == '{"cacah":11}',
               f"asil={asil_db} pungkasan={kode_db} {isi_db}")
        kode, _, suwene_halo = panjaluk(port, "/halo")
        priksa("halo 200 sawise SQLite bebarengan",
               kode == 200 and suwene_halo < 0.5, f"kode={kode}")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


def uji_program(w):
    binari = kompile(w, "program", SUMBER_PROGRAM)
    if binari is None:
        return
    r, suwene = lakokake(binari, cwd=w)
    weton = r.stdout
    print("     " + "\n     ".join(weton.strip().splitlines()))
    for diarep in ("kolam=timeout", "balek=true", "balek-kakehan=false",
                   "cache=nilai", "cache-kedaluwarsa=iya",
                   "kerja=1:isi-kerja", "kerja-kosong=0",
                   "cithakan=<h1>&lt;Budi&gt;</h1>|true", "rampung"):
        priksa(f"program {diaarani(diarep)}", diarep in weton,
               weton + r.stderr)


def diaarani(teks):
    return teks


def server_ws(port, siyap):
    """Server WebSocket minimal: jabat tangan + gema siji pesen teks."""
    srv = socket.socket()
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", port))
    srv.listen(1)
    siyap.set()
    conn, _ = srv.accept()
    data = b""
    while b"\r\n\r\n" not in data:
        potongan = conn.recv(4096)
        if not potongan:
            return
        data += potongan
    kunci = ""
    for baris in data.split(b"\r\n"):
        if baris.lower().startswith(b"sec-websocket-key:"):
            kunci = baris.split(b":", 1)[1].strip().decode()
    tampa = base64.b64encode(hashlib.sha1(
        (kunci + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode()
    conn.sendall(("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\n"
                  f"Connection: Upgrade\r\nSec-WebSocket-Accept: {tampa}\r\n\r\n").encode())
    sirah = conn.recv(2)
    if len(sirah) < 2:
        return
    dawa = sirah[1] & 0x7F
    katutup = sirah[1] & 0x80
    kunci_tutup = conn.recv(4) if katutup else b"\0\0\0\0"
    isi = b""
    while len(isi) < dawa:
        isi += conn.recv(dawa - len(isi))
    isi = bytes(b ^ kunci_tutup[i % 4] for i, b in enumerate(isi))
    conn.sendall(bytes([0x81, len(isi)]) + isi)
    time.sleep(0.2)
    conn.close()
    srv.close()


def uji_ws(w):
    port = port_kosong()
    siyap = threading.Event()
    ulir = threading.Thread(target=server_ws, args=(port, siyap), daemon=True)
    ulir.start()
    siyap.wait(5)
    binari = kompile(w, "ws", SUMBER_WS.replace("PORT", str(port)))
    if binari is None:
        return
    r, _ = lakokake(binari, cwd=w)
    priksa("websocket klien bebarengan gema",
           "teks:halo-ws" in r.stdout, r.stdout + r.stderr)


def golek_server_pg():
    calon = []
    if os.environ.get("JOWO_UJI_POSTGRES_BIN"):
        calon.append(Path(os.environ["JOWO_UJI_POSTGRES_BIN"]))
    calon += sorted(Path("/usr/lib/postgresql").glob("*/bin"), reverse=True)
    initdb = shutil.which("initdb")
    if initdb:
        calon.append(Path(initdb).parent)
    for wadhah in calon:
        if all((wadhah / alat).is_file() for alat in ("initdb", "pg_ctl", "postgres")):
            return wadhah
    return None


def golek_libpq(server):
    if os.environ.get("JOWO_LIBPQ"):
        dalan = Path(os.environ["JOWO_LIBPQ"])
        return dalan if dalan.is_file() else None
    for d in ("/usr/lib/x86_64-linux-gnu", "/usr/lib/aarch64-linux-gnu",
              "/usr/lib64", "/usr/lib", "/lib/x86_64-linux-gnu",
              "/lib/aarch64-linux-gnu"):
        dalan = Path(d) / "libpq.so.5"
        if dalan.is_file():
            return dalan
    if server is not None:
        for oyod in server.parents:
            for dalan in oyod.glob("lib/*/libpq.so.5"):
                return dalan
    return None


def uji_pg(w):
    server = golek_server_pg()
    libpq = golek_libpq(server)
    if server is None or libpq is None:
        sebab = []
        if server is None:
            sebab.append("server PostgreSQL (initdb/pg_ctl) ora ana")
        if libpq is None:
            sebab.append("libpq.so.5 ora ana")
        print(f"LEWATI PostgreSQL bebarengan: {'; '.join(sebab)}")
        return
    binari = kompile(w, "pg", SUMBER_PG)
    if binari is None:
        return
    sandi = secrets.token_urlsafe(24)
    RAHASIA.append(sandi)
    oyod = w / "cluster"
    data, soket = oyod / "data", oyod / "soket"
    soket.mkdir(parents=True)
    berkas_sandi = oyod / "sandi"
    berkas_sandi.write_text(sandi + "\n")
    berkas_sandi.chmod(0o600)
    pangguna = None
    if os.geteuid() == 0:
        for jeneng in ("postgres", "nobody"):
            try:
                pangguna = pwd.getpwnam(jeneng)
                break
            except KeyError:
                continue
        if pangguna is None:
            print("LEWATI PostgreSQL bebarengan: root tanpa pangguna postgres/nobody")
            return
        for dalan in (w, oyod, soket, berkas_sandi):
            os.chown(dalan, pangguna.pw_uid, pangguna.pw_gid)
    env = dict(os.environ, JOWO_LIBPQ=str(libpq), LC_ALL="C.UTF-8",
               LD_LIBRARY_PATH=str(libpq.parent))
    opsi = ({"user": pangguna.pw_uid, "group": pangguna.pw_gid,
             "extra_groups": []} if pangguna else {})
    r = subprocess.run([str(server / "initdb"), "-D", str(data), "-U",
                        "jowo_uji", "-E", "UTF8", "--auth=scram-sha-256",
                        f"--pwfile={berkas_sandi}"],
                       env=env, capture_output=True, text=True, timeout=120,
                       **opsi)
    berkas_sandi.unlink(missing_ok=True)
    if r.returncode != 0:
        priksa("initdb cluster sementara", False, r.stdout[-1000:] + r.stderr[-1000:])
        return
    port = port_kosong()
    r = subprocess.run([str(server / "pg_ctl"), "-D", str(data), "-l",
                        str(oyod / "server.log"), "-w", "-t", "30",
                        "-o", f"-p {port} -h 127.0.0.1 -k {soket}", "start"],
                       env=env, capture_output=True, text=True, timeout=60,
                       **opsi)
    if r.returncode != 0:
        priksa("server PostgreSQL sementara urip", False, r.stdout + r.stderr)
        return
    try:
        dsn = f"postgresql://jowo_uji:{sandi}@127.0.0.1:{port}/postgres?connect_timeout=5"
        RAHASIA.append(dsn)
        r, suwene = lakokake(binari, dict(env, JOWO_DATABASE_URL=dsn), cwd=w)
        weton = r.stdout
        print("     " + "\n     ".join(weton.strip().splitlines()))
        print(f"     program PG total {suwene:.3f} dtk")
        for diarep in ("pg-paralel=turu-rampung,turu-rampung", "pg-siyap=42",
                       "pg-wates=timeout", "pg-sawise-wates=7",
                       "pg-checkout=timeout", "rampung"):
            priksa(f"pg {diaarani(diarep)}", diarep in weton,
                   weton + r.stderr)
        priksa("pg total < 3 dtk (paralel + timeout cendhak)",
               suwene < 3.0, f"suwene={suwene:.3f}")
    finally:
        subprocess.run([str(server / "pg_ctl"), "-D", str(data), "-w",
                        "-t", "30", "stop"], env=env, capture_output=True,
                       text=True, timeout=60, **opsi)


def main():
    with tempfile.TemporaryDirectory(prefix="layanan-async-e2e-") as td:
        w = Path(td)
        uji_server(w)
        uji_program(w)
        uji_ws(w)
        uji_pg(w)
    print(f"\nlayanan_async_e2e: {CACAH - len(GAGAL)}/{CACAH} lulus")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
