#!/usr/bin/env python3
"""Generator beban loopback server publik Jowo v0.21.0, bisa dibaleni.

Nglakokake server uji dhewe (dikompile backend asli menyang folder
sementara, pustaka/ symlink saka repo), banjur ngirim beban saka
generator asyncio ing mesin sing padha. Asil dicithak JSON: rps,
latensi p50/p95/p99, galat saben kode, RSS lan fd puncak server
(induk + kabeh worker), lan wates fd generator.

Mode:
  cepat          sambungan anyar saben panjaluk GET /
  keepalive      siji sambungan saben tugas, panjaluk GET / terus-terusan
  statis         keep-alive GET berkas statis (--ukuran-statis-kib)
  lambat-handler keep-alive GET /lambat05 (handler turu 0,05 dhetik)
  klien-lambat   saben sambungan njaluk berkas gedhe lan maca alon-alon

--bertahap: tahapan sambungan 100/500/1000/2000/4000/7000/10000
(nganti --sambungan), saben tahapan --detik dhetik, mandheg rapi
yen tingkat galat tahapan > 5% utawa server mati. Ora tau ngaku
10000 sambungan yen ora tenan tekan lan rampung ing tahapan iku.

Bukti mung loopback VM: dudu HP, dudu internet publik.

Conto:
  python3 uji/beban_server_publik.py --sambungan 500 --detik 10 --worker 4
  python3 uji/beban_server_publik.py --bertahap --sambungan 10000 \\
      --detik 5 --worker 0 --mode keepalive
Binari jowo: $JOWO_BIN, utawa asil/jowo, utawa jowo ing PATH.
"""
import argparse
import asyncio
import json
import os
import resource
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent


def golek_jowo():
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

SERVER = r'''
nganggo web
nganggo sistem

fungsi angka(jeneng: &tulisan, baku: utuh) -> utuh:
    cocogake sistem.sakubeng_utuh_aman(jeneng, baku, 0, 100000000):
        Kasil(n): mbalekake n
        Kliru(e): mbalekake baku

fungsi omah(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{\"ok\":true}")

fungsi lambat_cilik(klien: sambungan, p: panjaluk):
    turu(0.05)
    web.rute_json(klien, 200, "{\"rampung\":true}")

iki w = web.http_atur_worker(angka("WORKER_UJI", 1))
iki a = web.http_atur_sambungan_akeh(angka("SAMBUNGAN_UJI", 64))
iki b = web.http_atur_terus_sambung(angka("TERUS_UJI", 10000), 60)
iki c = web.http_atur_wates_wektu(30, 60)
iki d = web.http_atur_mandheg_rapi(5)
iki t = web.http_atur_wates_tulis(30)
iki e = web.rute_atur_wates(10000, 1000000)
iki _c = web.rute_atur_cathetan(salah)
iki f = web.rute_jupuk("/", omah)
iki g = web.rute_jupuk("/lambat05", lambat_cilik)
iki n = web.rute_ajeg("/ajeg", sakubeng("AJEG_UJI"))
nulis "siyap", w, a, b, c, d, t, e, f, g, n, "worker", web.http_cacah_worker()
web.rute_mlaku("127.0.0.1", angka("PORT_UJI", 18950))
nulis "mandheg rapi rampung"
'''


def port_kosong():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def anak_pids(pid_induk):
    asil = []
    try:
        dhaptar = os.listdir("/proc")
    except OSError:
        return asil
    for jeneng in dhaptar:
        if not jeneng.isdigit():
            continue
        try:
            stat = Path(f"/proc/{jeneng}/stat").read_text()
            ppid = int(stat[stat.rindex(")") + 2:].split()[1])
        except (OSError, ValueError, IndexError):
            continue
        if ppid == pid_induk:
            asil.append(int(jeneng))
    return sorted(asil)


def rss_fd(pid_induk):
    rss_kib, fd = 0, 0
    for pid in [pid_induk] + anak_pids(pid_induk):
        try:
            for baris in Path(f"/proc/{pid}/status").read_text().splitlines():
                if baris.startswith("VmRSS:"):
                    rss_kib += int(baris.split()[1])
            fd += len(os.listdir(f"/proc/{pid}/fd"))
        except (OSError, ValueError, IndexError):
            pass
    return rss_kib, fd


def persentil(urut, p):
    if not urut:
        return None
    indeks = min(len(urut) - 1, int(round(p / 100 * (len(urut) - 1))))
    return round(urut[indeks] * 1000, 3)


class Asil:
    def __init__(self):
        self.latensi = []
        self.kode = Counter()
        self.galat_sambungan = 0
        self.bita = 0


async def waca_wangsulan(maca):
    """Waca siji wangsulan HTTP; bali (kode, dawa_isi)."""
    sirah_mentah = await maca.readuntil(b"\r\n\r\n")
    baris = sirah_mentah.split(b"\r\n")
    bagean = baris[0].split(b" ")
    kode = int(bagean[1]) if len(bagean) > 1 and bagean[1].isdigit() else 0
    sirah = {}
    for l in baris[1:]:
        if b":" in l:
            jeneng, nilai = l.split(b":", 1)
            sirah[jeneng.strip().lower()] = nilai.strip().lower()
    if sirah.get(b"transfer-encoding") == b"chunked":
        dawa = 0
        while True:
            ukuran = int((await maca.readline()).strip().split(b";")[0] or b"0", 16)
            if ukuran == 0:
                while True:
                    l = await maca.readline()
                    if l in (b"\r\n", b"\n", b""):
                        break
                break
            await maca.readexactly(ukuran)
            await maca.readexactly(2)
            dawa += ukuran
        return kode, dawa
    dawa = int(sirah.get(b"content-length", b"0") or b"0")
    if dawa:
        await maca.readexactly(dawa)
    return kode, dawa


async def tugas_biasa(port, dalan, terus, tenggat, asil):
    maca = nulis = None
    try:
        while time.monotonic() < tenggat:
            wiwit = time.monotonic()
            try:
                if maca is None:
                    maca, nulis = await asyncio.wait_for(
                        asyncio.open_connection("127.0.0.1", port,
                                                limit=16 * 1024 * 1024),
                        timeout=10)
                nulis.write((f"GET {dalan} HTTP/1.1\r\nHost: localhost\r\n"
                             + ("" if terus else "Connection: close\r\n")
                             + "\r\n").encode())
                await nulis.drain()
                kode, dawa = await asyncio.wait_for(waca_wangsulan(maca),
                                                    timeout=15)
            except (OSError, asyncio.TimeoutError, asyncio.IncompleteReadError,
                    ValueError):
                asil.galat_sambungan += 1
                if nulis is not None:
                    nulis.close()
                maca = nulis = None
                if time.monotonic() >= tenggat:
                    break
                await asyncio.sleep(0.05)
                continue
            asil.latensi.append(time.monotonic() - wiwit)
            asil.kode[kode] += 1
            asil.bita += dawa
            if not terus:
                nulis.close()
                maca = nulis = None
    finally:
        if nulis is not None:
            nulis.close()


async def tugas_klien_lambat(port, tenggat, asil):
    """Njaluk berkas gedhe, maca 16 KiB saben 50 ms nganti tenggat."""
    try:
        maca, nulis = await asyncio.wait_for(
            asyncio.open_connection("127.0.0.1", port, limit=16 * 1024 * 1024),
            timeout=10)
    except (OSError, asyncio.TimeoutError):
        asil.galat_sambungan += 1
        return
    try:
        wiwit = time.monotonic()
        nulis.write(b"GET /ajeg/gedhe.bin HTTP/1.1\r\nHost: localhost\r\n"
                    b"Connection: close\r\n\r\n")
        await nulis.drain()
        sirah_mentah = await asyncio.wait_for(maca.readuntil(b"\r\n\r\n"),
                                              timeout=15)
        bagean = sirah_mentah.split(b" ")
        kode = int(bagean[1]) if len(bagean) > 1 and bagean[1].isdigit() else 0
        asil.kode[kode] += 1
        while time.monotonic() < tenggat:
            potong = await asyncio.wait_for(maca.read(16 * 1024), timeout=15)
            if not potong:
                break
            asil.bita += len(potong)
            await asyncio.sleep(0.05)
        asil.latensi.append(time.monotonic() - wiwit)
    except (OSError, asyncio.TimeoutError, asyncio.IncompleteReadError):
        asil.galat_sambungan += 1
    finally:
        nulis.close()


async def lakokake_tahap(port, pid_server, sambungan, detik, mode):
    asil = Asil()
    puncak = {"rss_kib": 0, "fd": 0}
    mandheg_sampel = asyncio.Event()

    async def sampel():
        while not mandheg_sampel.is_set():
            rss, fd = rss_fd(pid_server)
            puncak["rss_kib"] = max(puncak["rss_kib"], rss)
            puncak["fd"] = max(puncak["fd"], fd)
            try:
                await asyncio.wait_for(mandheg_sampel.wait(), timeout=0.25)
            except asyncio.TimeoutError:
                pass

    dalan, terus = {
        "cepat": ("/", False),
        "keepalive": ("/", True),
        "statis": ("/ajeg/statis.bin", True),
        "lambat-handler": ("/lambat05", True),
    }.get(mode, ("/", True))
    tenggat = time.monotonic() + detik
    wiwit = time.monotonic()
    tugas_sampel = asyncio.create_task(sampel())
    if mode == "klien-lambat":
        tugas = [asyncio.create_task(tugas_klien_lambat(port, tenggat, asil))
                 for _ in range(sambungan)]
    else:
        tugas = [asyncio.create_task(
            tugas_biasa(port, dalan, terus, tenggat, asil))
            for _ in range(sambungan)]
    await asyncio.gather(*tugas, return_exceptions=True)
    suwene = time.monotonic() - wiwit
    mandheg_sampel.set()
    await tugas_sampel
    rss, fd = rss_fd(pid_server)
    puncak["rss_kib"] = max(puncak["rss_kib"], rss)
    puncak["fd"] = max(puncak["fd"], fd)

    rampung = sum(asil.kode.values())
    apik = asil.kode.get(200, 0)
    galat = rampung - apik + asil.galat_sambungan
    urut = sorted(asil.latensi)
    return {
        "sambungan": sambungan,
        "detik_dijaluk": detik,
        "detik_tenan": round(suwene, 3),
        "panjaluk_rampung": rampung,
        "rps": round(rampung / suwene, 1) if suwene > 0 else 0,
        "latensi_ms": {"p50": persentil(urut, 50), "p95": persentil(urut, 95),
                       "p99": persentil(urut, 99)},
        "kode": {str(k): v for k, v in sorted(asil.kode.items())},
        "galat_sambungan": asil.galat_sambungan,
        "tingkat_galat": round(galat / (rampung + asil.galat_sambungan), 4)
        if (rampung + asil.galat_sambungan) else 1.0,
        "bita_isi": asil.bita,
        "throughput_mib_detik": round(asil.bita / suwene / 1048576, 2)
        if suwene > 0 else 0,
        "server_rss_puncak_kib": puncak["rss_kib"],
        "server_fd_puncak": puncak["fd"],
    }


def main():
    pangurai = argparse.ArgumentParser(
        description="Generator beban loopback server publik Jowo (JSON).")
    pangurai.add_argument("--sambungan", type=int, default=100,
                          help="cacah sambungan bebarengan (1..10000)")
    pangurai.add_argument("--detik", type=float, default=5,
                          help="suwene saben tahapan, dhetik")
    pangurai.add_argument("--worker", type=int, default=1,
                          help="worker server: 0 = cacah inti, 1..64")
    pangurai.add_argument("--mode", default="keepalive",
                          choices=["cepat", "keepalive", "statis",
                                   "lambat-handler", "klien-lambat"])
    pangurai.add_argument("--bertahap", action="store_true",
                          help="tahapan 100/500/1000/2000/... nganti "
                               "--sambungan, mandheg yen galat > 5%%")
    pangurai.add_argument("--ukuran-statis-kib", type=int, default=256,
                          help="ukuran berkas statis mode statis, KiB")
    args = pangurai.parse_args()
    if not 1 <= args.sambungan <= 10000:
        pangurai.error("--sambungan kudu 1..10000")
    if not 0 <= args.worker <= 64:
        pangurai.error("--worker kudu 0..64")
    if args.detik <= 0:
        pangurai.error("--detik kudu > 0")

    # Wates fd generator diunggahake nganti hard limit; dilaporake apa anane.
    alus, atos = resource.getrlimit(resource.RLIMIT_NOFILE)
    try:
        resource.setrlimit(resource.RLIMIT_NOFILE, (atos, atos))
    except (OSError, ValueError):
        pass
    alus_sawise, atos = resource.getrlimit(resource.RLIMIT_NOFILE)

    asil_dhasar = {
        "mode": args.mode,
        "worker_dijaluk": args.worker,
        "bukti": "loopback VM, dudu HP/internet",
        "fd_wates_generator": {"alus_sadurunge": alus, "alus": alus_sawise,
                               "atos": atos},
        "kompiler": str(JOWO),
    }
    if not JOWO.is_file():
        print(json.dumps({**asil_dhasar, "galat": f"jowo ora ana: {JOWO}"},
                         indent=2))
        return 2

    sementara = Path(tempfile.mkdtemp(prefix="beban-server-publik-"))
    proses = None
    try:
        try:
            (sementara / "pustaka").symlink_to(OYOD / "pustaka")
        except OSError:
            pass
        ajeg = sementara / "ajeg"
        ajeg.mkdir()
        pola = bytes((i * 31 + 7) % 256 for i in range(1024 * 1024))
        with open(ajeg / "statis.bin", "wb") as f:
            sisa = args.ukuran_statis_kib * 1024
            while sisa > 0:
                potong = pola[:min(sisa, len(pola))]
                f.write(potong)
                sisa -= len(potong)
        with open(ajeg / "gedhe.bin", "wb") as f:
            for _ in range(8):
                f.write(pola)

        sumber = sementara / "server.jowo"
        sumber.write_text(SERVER, encoding="utf-8")
        binari = sementara / "server"
        r = subprocess.run([str(JOWO), "--backend=asli", str(sumber),
                            "-o", str(binari)],
                           capture_output=True, text=True, env=ENV, timeout=300)
        if r.returncode != 0:
            print(json.dumps({**asil_dhasar,
                              "galat": "kompile server uji gagal",
                              "weton_kompiler": (r.stdout + r.stderr)[-2000:]},
                             indent=2))
            return 1

        port = port_kosong()
        wates_sambungan = min(10000, max(64, args.sambungan + 16))
        lingkungan = dict(ENV, PORT_UJI=str(port),
                          WORKER_UJI=str(args.worker),
                          SAMBUNGAN_UJI=str(wates_sambungan),
                          AJEG_UJI=str(ajeg))
        log = sementara / "log.txt"
        metu = open(log, "wb")
        proses = subprocess.Popen([str(binari)], stdout=metu,
                                  stderr=subprocess.STDOUT, env=lingkungan,
                                  cwd=sementara, start_new_session=True)
        metu.close()
        tenggat = time.monotonic() + 15
        urip = False
        while time.monotonic() < tenggat:
            if proses.poll() is not None:
                break
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=0.3):
                    urip = True
                    break
            except OSError:
                time.sleep(0.05)
        if not urip:
            print(json.dumps({**asil_dhasar, "galat": "server ora urip",
                              "log": log.read_text(errors="replace")[-2000:]},
                             indent=2))
            return 1
        time.sleep(0.3)
        baris_siyap = (log.read_text(errors="replace").splitlines() or [""])[0]

        if args.bertahap:
            tahapan = [n for n in (100, 500, 1000, 2000, 4000, 7000, 10000)
                       if n < args.sambungan]
            tahapan.append(args.sambungan)
        else:
            tahapan = [args.sambungan]

        asil_tahap = []
        mandheg_sebab = None
        for sambungan in tahapan:
            tahap = asyncio.run(lakokake_tahap(
                port, proses.pid, sambungan, args.detik, args.mode))
            tahap["worker_anak_urip"] = len(anak_pids(proses.pid))
            asil_tahap.append(tahap)
            if proses.poll() is not None:
                mandheg_sebab = "server mati ing tahapan iki"
                break
            if args.bertahap and tahap["tingkat_galat"] > 0.05:
                mandheg_sebab = (f"tingkat galat {tahap['tingkat_galat']} "
                                 f"> 0.05 ing {sambungan} sambungan")
                break
            time.sleep(0.5)  # jatah sambungan bali sadurunge tahapan sabanjure

        print(json.dumps({
            **asil_dhasar,
            "sambungan_dijaluk": args.sambungan,
            "wates_sambungan_server": wates_sambungan,
            "bertahap": args.bertahap,
            "baris_siyap_server": baris_siyap,
            "tahapan": asil_tahap,
            "sambungan_paling_akeh_rampung": max(
                (t["sambungan"] for t in asil_tahap
                 if t["tingkat_galat"] <= 0.05), default=0),
            "mandheg_sebab": mandheg_sebab,
        }, indent=2))
        return 0
    finally:
        if proses is not None and proses.poll() is None:
            proses.terminate()
            try:
                proses.wait(timeout=10)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(proses.pid, signal.SIGKILL)
                except OSError:
                    proses.kill()
                proses.wait(timeout=5)
        shutil.rmtree(sementara, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
