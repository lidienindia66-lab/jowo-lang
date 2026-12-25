#!/usr/bin/env python3
"""Beban loopback mode scripting Jowo (jowo layani).

Halaman halo, cithakan, sesi SQLite, dan berkas ajeg diukur
dengan klien HTTP keep-alive 20 sambungan, worker 4, mode
produksi. Angka hanya loopback VM, bukan HP/internet publik.
Spawn proses halaman per panjaluk memang lebih lambat daripada
handler web biasa; angka dilaporkan apa adanya.

Jalankan: python3 uji/beban_situs_skrip.py [jalur-jowo]
          [--pool-urip|--pool-mati] [--tanpa-soak]
          [--detik N] [--sambungan N] [--worker N]

--pool-urip/--pool-mati menulis pool_urip ke layani.konfig situs
beban (v0.25.0 pool socket loopback; binari lama menolak kunci
itu, jadi untuk baseline
v0.23.0 jalankan tanpa bendera pool). Skenario bawaan tetap sama:
halo/cithakan/sesi SQLite/ajeg, worker 4, 20 sambungan, 5 detik,
pemanasan 1 detik, lalu soak halo 30 detik kecuali --tanpa-soak.
RSS/fd dihitung rekursif semua keturunan supervisor (host, worker,
proses pool halaman), bukan hanya anak langsung.
"""
import http.client
import json
import os
import re
import pathlib
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time

OYOD = pathlib.Path(__file__).resolve().parent.parent
ARGS = sys.argv[1:]
JOWO = (os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
        or str(OYOD / "asil" / "jowo"))
POOL = None
SOAK = True
DETIK, SAMBUNGAN, WORKER = 5, 20, 4
_i = 0
while _i < len(ARGS):
    _a = ARGS[_i]
    if _a == "--pool-urip":
        POOL = "urip"
    elif _a == "--pool-mati":
        POOL = "mati"
    elif _a == "--tanpa-soak":
        SOAK = False
    elif _a in ("--detik", "--sambungan", "--worker"):
        _i += 1
        if _a == "--detik":
            DETIK = int(ARGS[_i])
        elif _a == "--sambungan":
            SAMBUNGAN = int(ARGS[_i])
        else:
            WORKER = int(ARGS[_i])
    elif _a.startswith("--"):
        raise SystemExit(f"bendera ora dikenal {_a}")
    else:
        JOWO = _a
    _i += 1
ENV = dict(os.environ, JOWO_PUSTAKA=str(OYOD / "pustaka"))


def port_kosong():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def beban(port, dalan, detik=5, sambungan=20, sirah=None):
    lat, galat, kode = [], [0], {}
    mandheg = time.time() + detik
    lock = threading.Lock()

    def kerja():
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        while time.time() < mandheg:
            t0 = time.time()
            try:
                c.request("GET", dalan, headers=sirah or {})
                r = c.getresponse()
                r.read()
                with lock:
                    lat.append((time.time() - t0) * 1000)
                    kode[r.status] = kode.get(r.status, 0) + 1
            except Exception:
                with lock:
                    galat[0] += 1
                try:
                    c.close()
                except Exception:
                    pass
                c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        c.close()

    utas = [threading.Thread(target=kerja) for _ in range(sambungan)]
    t0 = time.time()
    for u in utas:
        u.start()
    for u in utas:
        u.join()
    suwene = time.time() - t0
    lat.sort()

    def pc(q):
        return round(lat[min(len(lat) - 1, int(len(lat) * q))], 2) if lat else 0

    return {"dalan": dalan, "panjaluk": len(lat),
            "rps": round(len(lat) / suwene, 1), "p50_ms": pc(.5),
            "p95_ms": pc(.95), "p99_ms": pc(.99),
            "galat_sambungan": galat[0], "kode": kode}


def rss_fd(pid):
    anak = {}
    for d in pathlib.Path("/proc").glob("[0-9]*"):
        try:
            anak.setdefault(int((d / "stat").read_text().split()[3]),
                            []).append(int(d.name))
        except Exception:
            pass
    pids, tumpukan = [], [pid]
    while tumpukan:
        q = tumpukan.pop()
        pids.append(q)
        tumpukan.extend(anak.get(q, []))
    total, fd = 0, 0
    for q in pids:
        try:
            for baris in pathlib.Path(f"/proc/{q}/status").read_text().splitlines():
                if baris.startswith("VmRSS:"):
                    total += int(baris.split()[1])
            fd += len(list(pathlib.Path(f"/proc/{q}/fd").iterdir()))
        except Exception:
            pass
    return round(total / 1024, 1), fd


def main():
    oyod = pathlib.Path("/tmp/situs-beban-skrip")
    shutil.rmtree(oyod, ignore_errors=True)
    (oyod / "ajeg").mkdir(parents=True)
    (oyod / "_cithakan").mkdir()
    (oyod / "_data").mkdir()
    konfig = ("mode=produksi\nalamat=127.0.0.1\n"
              f"worker={WORKER}\nsesi=sqlite\n"
              "db=_data/bersama.db\ncsrf_wajib=urip\ncathetan=mati\n")
    if POOL is not None:
        konfig += f"pool_urip={POOL}\n"
    (oyod / "layani.konfig").write_text(konfig)
    print("skenario", {"pool": POOL, "worker": WORKER,
                       "sambungan": SAMBUNGAN, "detik": DETIK,
                       "soak": SOAK}, flush=True)
    (oyod / "index.jowo").write_text(
        'nganggo skrip\nskrip.teks(200, "halo")\n')
    (oyod / "cithakan.jowo").write_text(
        'nganggo skrip\nnganggo data\n'
        'iki isi=data.json_objek_kosong()\n'
        'iki _a=data.json_atur(isi,"jeneng",data.json_saka_tulisan("Budi"))\n'
        'iki dh=data.json_dhaptar_kosong()\n'
        'kanggo i ing 1 nganti 10:\n'
        '    iki _t=data.json_tambah(dh,data.json_saka_tulisan("barang"))\n'
        'iki _b=data.json_atur(isi,"barang",dh)\n'
        'skrip.cithakan_kaca(200,"omah.cithakan",isi)\n')
    (oyod / "sesi.jowo").write_text(
        'nganggo skrip\nskrip.teks(200, skrip.sapa_teks())\n')
    (oyod / "mlebu.jowo").write_text(
        'nganggo skrip\nskrip.gawe_sesi("budi")\nskrip.teks(200,"ok")\n')
    (oyod / "ajeg" / "gaya.css").write_text("body{color:#111}\n" * 200)
    (oyod / "_cithakan" / "omah.cithakan").write_text(
        "<h1>Halo {{ jeneng }}</h1>"
        "{% kanggo b ing barang %}<p>{{ b }}</p>{% rampung %}")
    port = port_kosong()
    proc = subprocess.Popen([JOWO, "layani", str(oyod), "--port", str(port)],
                            env=ENV, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    asil = {}
    try:
        for _ in range(240):
            try:
                c = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
                c.request("GET", "/sehat")
                r = c.getresponse()
                r.read()
                c.close()
                if r.status == 200:
                    break
            except Exception:
                time.sleep(.5)
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        c.request("GET", "/mlebu")
        r = c.getresponse()
        r.read()
        kuki = re.search(r"sesi_jowo=[^;]+",
                         "\n".join(v for k, v in r.getheaders()
                                   if k == "Set-Cookie")).group(0)
        c.close()
        for jeneng, dalan, sirah in [
                ("halo", "/", None), ("cithakan", "/cithakan", None),
                ("sesi", "/sesi", {"Cookie": kuki}),
                ("ajeg", "/ajeg/gaya.css", None)]:
            beban(port, dalan, detik=1, sambungan=5, sirah=sirah)
            asil[jeneng] = beban(port, dalan, detik=DETIK,
                                 sambungan=SAMBUNGAN,
                                 sirah=sirah)
            print(jeneng, asil[jeneng], flush=True)
        asil["rss_mib_fd"] = rss_fd(proc.pid)
        print("rss_mib_fd", asil["rss_mib_fd"], flush=True)
        if SOAK:
            t0, total, galat = time.time(), 0, 0
            while time.time() - t0 < 30:
                h = beban(port, "/", detik=5, sambungan=SAMBUNGAN)
                total += h["panjaluk"]
                galat += h["galat_sambungan"]
            print("soak30", {"panjaluk": total,
                             "galat_sambungan": galat,
                             "rss_mib_fd": rss_fd(proc.pid)}, flush=True)
    finally:
        proc.send_signal(signal.SIGTERM)
        out, _ = proc.communicate(timeout=20)
        print("metu supervisor", proc.returncode)
    print(json.dumps(asil, default=list))


if __name__ == "__main__":
    main()
