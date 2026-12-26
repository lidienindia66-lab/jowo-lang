#!/usr/bin/env python3
"""E2E handler web bebarengan inti backend asli (v0.27.0 tahap 2).

Server uji 1 worker tanpa nganggo laras: rute sinkron lawas lan
rute bebarengan (fiber scheduler inti ing reactor worker sing
padha). Kasus: halo cepet ora kahan handler alon 200 ms, 50
sambungan alon 50 ms rampung paralel, keep-alive urut,
pipelining urut, panik handler dadi 500, klien pedhot ing
tengah handler, isian dalan :id sawise ngenteni, wates wektu
handler dadi 504, lan Hansip nolak handler sinkron kanggo
rute bebarengan.

Lakokake: JOWO=/dalan/jowo python3 uji/web_async_e2e.py
Binari jowo kudu duwe pustaka/ ing sandhinge.
"""
import os
import socket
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


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


SUMBER = """
nganggo web

fungsi halo(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{\\"pesen\\":\\"halo\\"}")

bebarengan fungsi alon200(klien: sambungan, p: panjaluk) -> kosong:
    ngenteni turu_milidhetik(200)
    web.rute_json(klien, 200, "{\\"pesen\\":\\"alon200\\"}")

bebarengan fungsi alon50(klien: sambungan, p: panjaluk) -> kosong:
    ngenteni turu_milidhetik(50)
    web.rute_json(klien, 200, "{\\"pesen\\":\\"alon50\\"}")

bebarengan fungsi alon2000(klien: sambungan, p: panjaluk) -> kosong:
    ngenteni turu_milidhetik(2000)
    web.rute_json(klien, 200, "{\\"pesen\\":\\"alon2000\\"}")

bebarengan fungsi barang(klien: sambungan, p: panjaluk) -> kosong:
    ngenteni turu_milidhetik(30)
    iki id = web.rute_isi_dalan(p, "id")
    web.rute_json(klien, 200, "{\\"id\\":\\"" + id + "\\"}")

bebarengan fungsi rusak(klien: sambungan, p: panjaluk) -> kosong:
    ngenteni turu_milidhetik(10)
    iki nol = 0
    iki asil = 1 / nol
    web.rute_json(klien, 200, "{\\"asil\\":" + dadi_tulisan(asil) + "}")

iki a = web.rute_jupuk("/halo", halo)
iki b = web.rute_jupuk_bebarengan("/alon200", alon200)
iki c = web.rute_jupuk_bebarengan("/alon50", alon50)
iki d = web.rute_jupuk_bebarengan("/alon2000", alon2000)
iki e = web.rute_dalan_bebarengan("GET", "/barang/:id", barang)
iki f = web.rute_jupuk_bebarengan("/rusak", rusak)
iki g = web.http_atur_worker(1)
iki h = web.rute_atur_wates(10000, 1000000)
iki i = web.rute_atur_cathetan(salah)
WATES_HANDLER
nulis "siyap"
web.rute_mlaku("127.0.0.1", PORT)
"""


def waca_wangsulan(s):
    """Waca siji wangsulan HTTP/1.1 (Content-Length)."""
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
    return kode, isi[:dawa].decode(errors="replace"), isi[dawa:]


def panjaluk(port, dalan, tutup=True):
    wiwit = time.monotonic()
    s = socket.create_connection(("127.0.0.1", port), timeout=10)
    s.sendall(f"GET {dalan} HTTP/1.1\r\nHost: x\r\n"
              f"{'Connection: close' if tutup else ''}\r\n\r\n".encode())
    kode, isi, _ = waca_wangsulan(s)
    s.close()
    return kode, isi, time.monotonic() - wiwit


def miwiti_server(w, jeneng, port, wates_handler=""):
    sumber = SUMBER.replace("PORT", str(port)).replace(
        "WATES_HANDLER", wates_handler)
    p = w / f"{jeneng}.jowo"
    p.write_text(sumber)
    binari = w / jeneng
    env = dict(os.environ, JOWO_TANPA_CACHE="1")
    r = subprocess.run([str(JOWO), "kompile", str(p), "-o", str(binari),
                        "--target", "linux-x86_64"],
                       capture_output=True, text=True, timeout=180, env=env)
    if r.returncode != 0:
        priksa(f"{jeneng} kompile", False, r.stderr[:400])
        return None
    proc = subprocess.Popen([str(binari)], stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    for _ in range(100):
        try:
            kode, _, _ = panjaluk(port, "/halo")
            if kode == 200:
                return proc
        except OSError:
            time.sleep(0.05)
    priksa(f"{jeneng} siyap", False, "server ora mangsuli")
    proc.kill()
    return None


def main():
    with tempfile.TemporaryDirectory() as td:
        w = Path(td)
        port = 18771
        proc = miwiti_server(w, "server", port)
        if proc is None:
            print(f"GAGAL {len(GAGAL)}/{CACAH}")
            return 1
        try:
            kode, isi, _ = panjaluk(port, "/halo")
            priksa("halo sinkron 200", kode == 200 and "halo" in isi,
                   f"{kode} {isi}")

            # Handler alon 200 ms ora nahan halo ing worker sing padha.
            asil = {}
            def jalan(jeneng, dalan):
                asil[jeneng] = panjaluk(port, dalan)
            th = [threading.Thread(target=jalan, args=("alon", "/alon200")),
                  threading.Thread(target=jalan, args=("halo", "/halo"))]
            wiwit = time.monotonic()
            for t in th:
                t.start()
            for t in th:
                t.join()
            total = time.monotonic() - wiwit
            priksa("halo ora kahan alon200",
                   asil["halo"][0] == 200 and asil["halo"][2] < 0.12
                   and asil["alon"][0] == 200 and asil["alon"][2] >= 0.18,
                   f"halo={asil['halo']} alon={asil['alon']} total={total:.3f}")

            # 50 sambungan alon 50 ms paralel (serial 2,5 dhetik).
            asil50 = [None] * 50
            def jalan50(i):
                asil50[i] = panjaluk(port, "/alon50")
            th = [threading.Thread(target=jalan50, args=(i,))
                  for i in range(50)]
            wiwit = time.monotonic()
            for t in th:
                t.start()
            for t in th:
                t.join()
            total50 = time.monotonic() - wiwit
            priksa("50x alon50 paralel",
                   all(x and x[0] == 200 for x in asil50) and total50 < 1.5,
                   f"total={total50:.3f} kode={[x[0] if x else None for x in asil50]}")
            print(f"     wektu 50x alon50: {total50:.3f} dhetik")

            # Keep-alive urut ing siji sambungan.
            s = socket.create_connection(("127.0.0.1", port), timeout=10)
            s.sendall(b"GET /alon50 HTTP/1.1\r\nHost: x\r\n\r\n")
            k1, i1, sisa = waca_wangsulan(s)
            s.sendall(b"GET /halo HTTP/1.1\r\nHost: x\r\n"
                      b"Connection: close\r\n\r\n")
            k2, i2, _ = waca_wangsulan(s)
            s.close()
            priksa("keep-alive urut",
                   k1 == 200 and "alon50" in i1 and k2 == 200
                   and "halo" in i2, f"{k1} {i1} {k2} {i2}")

            # Pipelining: loro panjaluk sakaligus, urutan tetep.
            s = socket.create_connection(("127.0.0.1", port), timeout=10)
            s.sendall(b"GET /alon50 HTTP/1.1\r\nHost: x\r\n\r\n"
                      b"GET /halo HTTP/1.1\r\nHost: x\r\n"
                      b"Connection: close\r\n\r\n")
            data = b""
            while True:
                potongan = s.recv(65536)
                if not potongan:
                    break
                data += potongan
            s.close()
            teks = data.decode(errors="replace")
            priksa("pipelining urut",
                   teks.find("alon50") >= 0
                   and teks.find("alon50") < teks.find("halo"),
                   teks[:300])

            # Isian dalan sawise ngenteni.
            kode, isi, _ = panjaluk(port, "/barang/42")
            priksa("isi_dalan sawise ngenteni",
                   kode == 200 and '"id":"42"' in isi, f"{kode} {isi}")

            # Panik handler dadi 500, server tetep urip.
            kode, isi, _ = panjaluk(port, "/rusak")
            kode2, isi2, _ = panjaluk(port, "/halo")
            priksa("panik handler 500 banjur halo 200",
                   kode == 500 and kode2 == 200, f"{kode} {kode2}")

            # Klien pedhot ing tengah handler alon.
            s = socket.create_connection(("127.0.0.1", port), timeout=10)
            s.sendall(b"GET /alon2000 HTTP/1.1\r\nHost: x\r\n\r\n")
            time.sleep(0.1)
            s.close()
            time.sleep(0.2)
            kode, isi, suwene = panjaluk(port, "/halo")
            priksa("klien pedhot banjur halo 200",
                   kode == 200 and suwene < 0.5, f"{kode} {suwene:.3f}")
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                priksa("mandheg rapi", False, "server nggantung sawise SIGTERM")

        # Wates wektu handler 1 dhetik: alon2000 dadi 504.
        port2 = 18772
        proc2 = miwiti_server(
            w, "server_wates", port2,
            "iki j = web.http_atur_wates_handler(1)")
        if proc2 is not None:
            try:
                kode, isi, suwene = panjaluk(port2, "/alon2000")
                kode2, _, _ = panjaluk(port2, "/halo")
                priksa("wates handler 504 banjur halo 200",
                       kode == 504 and 0.8 < suwene < 1.8 and kode2 == 200,
                       f"{kode} {suwene:.3f} {kode2}")
            finally:
                proc2.terminate()
                try:
                    proc2.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc2.kill()

        # rute_atur_wates nilai gedhe: 100000/1000000 ditampa
        # (v0.27.0), njaba 1..1000000 ditolak cetha (salah).
        p = w / "wates.jowo"
        p.write_text("""
nganggo web
nulis dadi_tulisan(web.rute_atur_wates(100000, 1000000))
nulis dadi_tulisan(web.rute_atur_wates(1000001, 10))
nulis dadi_tulisan(web.rute_atur_wates(10, 1000001))
nulis dadi_tulisan(web.rute_atur_wates(0, 10))
""")
        env = dict(os.environ, JOWO_TANPA_CACHE="1")
        r = subprocess.run([str(JOWO), "kompile", str(p), "-o",
                            str(w / "wates"), "--target", "linux-x86_64"],
                           capture_output=True, text=True, timeout=120,
                           env=env)
        metu = ""
        if r.returncode == 0:
            metu = subprocess.run([str(w / "wates")], capture_output=True,
                                  text=True, timeout=30).stdout
        priksa("rute_atur_wates 100000/1000000 ditampa, njaba wates ditolak",
               metu.split() == ["true", "false", "false", "false"],
               f"metu={metu!r} galat={r.stderr[:300]}")

        # Hansip nolak handler sinkron kanggo rute bebarengan.
        p = w / "salah.jowo"
        p.write_text("""
nganggo web
fungsi halo(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{}")
iki a = web.rute_jupuk_bebarengan("/halo", halo)
web.rute_mlaku("127.0.0.1", 18773)
""")
        env = dict(os.environ, JOWO_TANPA_CACHE="1")
        r = subprocess.run([str(JOWO), "kompile", str(p), "-o",
                            str(w / "salah"), "--target", "linux-x86_64"],
                           capture_output=True, text=True, timeout=120,
                           env=env)
        priksa("Hansip nolak handler sinkron ing rute bebarengan",
               r.returncode != 0 and "bebarengan" in r.stderr,
               f"kode={r.returncode} galat={r.stderr[:300]}")

    print(f"{'GAGAL' if GAGAL else 'LULUS'} {CACAH - len(GAGAL)}/{CACAH}")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
