#!/usr/bin/env python3
"""Fuzz parser HTTP/1.1 + HTTP/2 Jowo v0.22.0 (slice F2), deterministik.

Seed tetep (baku 20261222): ewonan kasus frame/header rusak dikirim
menyang server uji backend asli (worker 2, h2c urip) kanthi
kebebengan winates. Sing dibuktekake: worker ora tiba (pid anak padha
sadurunge/sawise, ora ana restart), lan h1 + h2c sehat (200) ing
saben priksa berkala lan ing pungkasan. Wangsulan saben kasus
diklasifikasi (kode/katutup/timeout nunggu data lanjutan) nanging
timeout ing panjaluk separo iku sah; sing gagal yaiku server mati,
worker ganti, utawa priksa sehat gagal.

Lakokake: python3 uji/fuzz_http_e2e.py [--kasus 4000] [--seed N]
Binari jowo: $JOWO_BIN, utawa asil/jowo.
"""
import argparse
import asyncio
import json
import os
import random
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ["JOWO_BIN"]).resolve() if os.environ.get("JOWO_BIN") \
    else OYOD / "asil" / "jowo"
ENV = dict(os.environ, JOWO_PUSTAKA=str(OYOD / "pustaka"))
for _k in ("JOWO_DALAN", "WOJO_DALAN", "WOJO_PUSTAKA"):
    ENV.pop(_k, None)

SERVER = r'''
nganggo web

fungsi omah(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{\"ok\":true,\"protokol\":\"" + web.http_protokol(p) + "\"}")

iki a = web.http_atur_worker(2)
iki b = web.http_atur_sambungan_akeh(2000)
iki c = web.http_atur_http2(bener)
iki d = web.http_atur_http2c(bener)
iki e = web.http_atur_wates_panjaluk(1048576, 16384)
iki f = web.rute_atur_wates(10000, 1000000)
iki _cathet = web.rute_atur_cathetan(salah)
iki g = web.rute_jupuk("/", omah)
iki h = web.rute_kirim("/", omah)
nulis "siyap", a, b, c, d, e, f, g, h, "worker", web.http_cacah_worker()
web.rute_mlaku("127.0.0.1", PORT_GANTI)
'''


def port_kosong():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def anak_pids(pid_induk):
    asil = []
    for jeneng in os.listdir("/proc"):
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


def rss_kib(pid_induk):
    total = 0
    for pid in [pid_induk] + anak_pids(pid_induk):
        try:
            for baris in Path(f"/proc/{pid}/status").read_text().splitlines():
                if baris.startswith("VmRSS:"):
                    total += int(baris.split()[1])
        except OSError:
            pass
    return total


# ---------- generator kasus h1 ----------
def kasus_h1(rng):
    jinis = rng.randrange(14)
    acak = bytes(rng.randrange(256) for _ in range(rng.randrange(1, 512)))
    if jinis == 0:
        return acak
    if jinis == 1:  # panjaluk bener dipotong ing titik acak
        utuh = b"GET / HTTP/1.1\r\nHost: x\r\nContent-Length: 5\r\n\r\nhello"
        return utuh[:rng.randrange(len(utuh))]
    if jinis == 2:  # cara/versi/dalan aneh
        cara = rng.choice([b"GET", b"G\x00T", b"X" * 200, b"get", b"",
                           b"GET\x7f", "GÉT".encode()])
        versi = rng.choice([b"HTTP/1.1", b"HTTP/9.9", b"HTTP/1.1.1",
                            b"HTP/1.1", b"HTTP/0.9", b""])
        dalan = rng.choice([b"/", b"*" , b"http://x/", b"/" + b"a" * 8000,
                            b"/\x00", b""])
        return cara + b" " + dalan + b" " + versi + b"\r\nHost: x\r\n\r\n"
    if jinis == 3:  # Content-Length rusak/konflik/gedhe
        cl = rng.choice([b"-1", b"abc", b"99999999999999999999", b"5, 6",
                         b" 5 ", b"+5", b"0x10", b""])
        return (b"POST / HTTP/1.1\r\nHost: x\r\nContent-Length: " + cl
                + b"\r\nContent-Length: 3\r\n\r\nabc")
    if jinis == 4:  # chunked rusak
        awak = rng.choice([b"zz\r\nabc\r\n0\r\n\r\n", b"5\r\nab",
                           b"fffffffff\r\n", b"-3\r\nabc\r\n",
                           b"3;ext=\x00\r\nabc\r\n0\r\nX: y\r\n\r\n",
                           b"3\r\nabcXX0\r\n\r\n"])
        return (b"POST / HTTP/1.1\r\nHost: x\r\n"
                b"Transfer-Encoding: chunked\r\n\r\n" + awak)
    if jinis == 5:  # TE + CL bebarengan (smuggling wangun)
        return (b"POST / HTTP/1.1\r\nHost: x\r\nContent-Length: 4\r\n"
                b"Transfer-Encoding: chunked\r\n\r\n0\r\n\r\nGET / HTTP/1.1\r\n"
                b"Host: x\r\n\r\n")
    if jinis == 6:  # header akeh/gedhe/tanpa titik loro/NUL
        baris = []
        for i in range(rng.choice([50, 200, 500])):
            baris.append(f"X-{i}: v".encode())
        if rng.random() < 0.5:
            baris.append(b"X-Gedhe: " + b"v" * rng.choice([8000, 30000]))
        if rng.random() < 0.5:
            baris.append(rng.choice([b"tanpa-titik-loro", b": nilai",
                                     b"X\x00Y: v", b" X-Lipat: v",
                                     b"X: a\rX: b"]))
        return b"GET / HTTP/1.1\r\nHost: x\r\n" + b"\r\n".join(baris) + b"\r\n\r\n"
    if jinis == 7:  # Host ilang/dobel/aneh
        host = rng.choice([b"", b"Host: a\r\nHost: b\r\n",
                           b"Host: " + b"a" * 5000 + b"\r\n",
                           b"Host:\x00x\r\n"])
        return b"GET / HTTP/1.1\r\n" + host + b"\r\n"
    if jinis == 8:  # bener banjur sampah pipelined
        return (b"GET / HTTP/1.1\r\nHost: x\r\n\r\n" + acak)
    if jinis == 9:  # baris kosong/CR/LF campur ing ngarep
        return rng.choice([b"\r\n\r\n", b"\n\n\n", b"\r\r\r",
                           b"  GET / HTTP/1.1\r\nHost: x\r\n\r\n",
                           b"GET / HTTP/1.1\nHost: x\n\n",
                           b"GET / HTTP/1.1\rHost: x\r\r"])
    if jinis == 10:  # isi luwih cendhak/dawa saka CL, banjur tutup
        return (b"POST / HTTP/1.1\r\nHost: x\r\nContent-Length: 100\r\n\r\n"
                + acak[:20])
    if jinis == 11:  # mutasi bita acak saka panjaluk bener
        data = bytearray(b"POST / HTTP/1.1\r\nHost: x\r\n"
                         b"Content-Type: text/plain\r\nContent-Length: 4\r\n"
                         b"\r\nabcd")
        for _ in range(rng.randrange(1, 12)):
            data[rng.randrange(len(data))] = rng.randrange(256)
        return bytes(data)
    if jinis == 12:  # upgrade/connection aneh
        return (b"GET / HTTP/1.1\r\nHost: x\r\nConnection: "
                + rng.choice([b"Upgrade", b"keep-alive, close", b"\x00",
                              b"a" * 4000])
                + b"\r\nUpgrade: " + rng.choice([b"h2c", b"websocket",
                                                 b"TLS/1.2"]) + b"\r\n\r\n")
    # header nilai kontrol/obs-text
    return (b"GET / HTTP/1.1\r\nHost: x\r\nX-Uji: "
            + bytes(rng.choice([0, 1, 9, 31, 127, 128, 255])
                    for _ in range(64)) + b"\r\n\r\n")


# ---------- generator kasus h2 ----------
def frame(jinis, flags, stream, isi=b""):
    return (len(isi).to_bytes(3, "big") + bytes([jinis, flags])
            + struct.pack(">I", stream & 0x7FFFFFFF) + isi)


def hpack_tulisan(s):
    b = s if isinstance(s, bytes) else s.encode()
    if len(b) < 127:
        return bytes([len(b)]) + b
    return bytes([127, len(b) - 127]) + b


PREFACE = b"PRI * HTTP/2.0\r\n\r\nSM\r\n\r\n"
HEADERS_BENER = b"\x82\x86\x04\x01/\x01\x09" + b"127.0.0.1"


def kasus_h2(rng):
    jinis = rng.randrange(16)
    acak = bytes(rng.randrange(256) for _ in range(rng.randrange(1, 256)))
    dhasar = PREFACE + frame(4, 0, 0)
    if jinis == 0:  # preface rusak/separo
        return rng.choice([PREFACE[:rng.randrange(len(PREFACE))],
                           b"PRI * HTTP/2.0\r\n\r\nXX\r\n\r\n" + frame(4, 0, 0),
                           acak])
    if jinis == 1:  # frame pisanan dudu SETTINGS
        return PREFACE + frame(rng.choice([0, 1, 6, 8, 99]), 0,
                               rng.choice([0, 1, 3]), acak[:20])
    if jinis == 2:  # SETTINGS nilai ora sah
        setelan = b"".join(struct.pack(">HI", i, v) for i, v in
                           rng.choice([[(3, 0xFFFFFFFF)], [(4, 0x80000000)],
                                       [(5, 100)], [(2, 2)], [(9, 1)],
                                       [(1, 0)], [(3, 65535), (3, 1)]]))
        return PREFACE + frame(4, 0, 0, setelan)
    if jinis == 3:  # HEADERS HPACK sampah/mutasi
        isi = bytearray(HEADERS_BENER)
        for _ in range(rng.randrange(1, 10)):
            isi[rng.randrange(len(isi))] = rng.randrange(256)
        return dhasar + frame(1, 0x5, 1, bytes(isi))
    if jinis == 4:  # HPACK Huffman/index ngluwihi tabel
        isi = rng.choice([b"\xff\xff\xff", b"\x82\x86\x04\x81\xff",
                          b"\xbe", b"\x00\x03abc\x03def",
                          b"\x40\x84" + b"\xff" * 20,
                          b"\x82\x86\x04\x01/\x01\x09" + b"\xff" * 9])
        return dhasar + frame(1, 0x5, 1, isi)
    if jinis == 5:  # pseudo-header dobel/ilang/urutan kliru
        isi = rng.choice([
            b"\x82\x82\x86\x04\x01/",                 # :method dobel
            b"\x86\x04\x01/",                          # tanpa :method
            b"\x82\x04\x01/",                          # tanpa :scheme
            b"\x82\x86",                               # tanpa :path
            b"\x04\x01/\x82\x86",                      # pseudo sawise reguler? path dhisik
            HEADERS_BENER + b"\x82",                   # pseudo ing mburi
            b"\x83\x86\x04\x01/",                      # POST tanpa isi, END_STREAM
        ])
        return dhasar + frame(1, 0x5, 1, isi)
    if jinis == 6:  # header larangan: uppercase/connection-specific
        isi = HEADERS_BENER + rng.choice([
            b"\x00\x03X-A\x01v", b"\x00\x0aconnection\x05close",
            b"\x00\x02te\x08trailers", b"\x00\x02te\x04gzip",
            b"\x00\x0fcontent-length\x03333",
            b"\x00\x0fcontent-length\x01x"])
        return dhasar + frame(1, 0x5, 1, isi)
    if jinis == 7:  # DATA ing stream meneng/genap/ora ana
        return dhasar + frame(0, 1, rng.choice([1, 2, 99, 0]), acak[:100])
    if jinis == 8:  # stream id genap/kanggo HEADERS, id mudhun
        return (dhasar + frame(1, 0x5, rng.choice([2, 4, 0]), HEADERS_BENER)
                + frame(1, 0x5, 1, HEADERS_BENER))
    if jinis == 9:  # WINDOW_UPDATE 0/overflow/stream meneng
        return dhasar + frame(8, 0, rng.choice([0, 1, 3]),
                              struct.pack(">I", rng.choice(
                                  [0, 0x7FFFFFFF, 0xFFFFFFFF])))
    if jinis == 10:  # PING dawa kliru / GOAWAY saka klien
        return dhasar + rng.choice([
            frame(6, 0, 0, acak[:rng.choice([0, 4, 16])]),
            frame(6, 1, 0, b"12345678"),
            frame(7, 0, 0, struct.pack(">II", 1, 2)),
            frame(7, 0, 1, b"12345678")])
    if jinis == 11:  # CONTINUATION tanpa HEADERS / HEADERS tanpa END_HEADERS banjur liya
        return dhasar + rng.choice([
            frame(9, 0x4, 1, HEADERS_BENER),
            frame(1, 0x1, 1, HEADERS_BENER) + frame(6, 0, 0, b"12345678"),
            frame(1, 0x1, 1, HEADERS_BENER) + frame(9, 0x4, 3, b"\x00")])
    if jinis == 12:  # dawa frame ngaku gedhe, isi ora dikirim
        sirah = (rng.choice([0xFFFFFF, 1000000, 16385])).to_bytes(3, "big") \
            + bytes([rng.choice([0, 1, 4]), 0]) + struct.pack(">I", 1)
        return dhasar + sirah + acak[:50]
    if jinis == 13:  # padding HEADERS/DATA rusak
        return dhasar + rng.choice([
            frame(1, 0x5 | 0x8, 1, bytes([200]) + HEADERS_BENER),
            frame(1, 0x5 | 0x8, 1, bytes([5]) + HEADERS_BENER + b"\x00" * 5),
            frame(1, 0x4, 1, HEADERS_BENER) + frame(0, 0x9, 1,
                                                    bytes([250]) + b"x")])
    if jinis == 14:  # akeh stream RST/priority/unknown frame
        potong = [dhasar]
        for i in range(rng.randrange(5, 60)):
            potong.append(frame(rng.choice([2, 3, 11, 99, 255]), 0,
                                1 + 2 * i, acak[:rng.choice([0, 4, 5, 20])]))
        return b"".join(potong)
    # HEADERS bener banjur sampah frame acak
    return dhasar + frame(1, 0x5, 1, HEADERS_BENER) + acak


async def kirim_kasus(port, data, semaphore, asil):
    async with semaphore:
        try:
            maca, nulis = await asyncio.wait_for(
                asyncio.open_connection("127.0.0.1", port,
                                        limit=1024 * 1024), timeout=5)
        except (OSError, asyncio.TimeoutError):
            asil["sambung_gagal"] += 1
            return
        try:
            nulis.write(data)
            await nulis.drain()
            try:
                wangsulan = await asyncio.wait_for(maca.read(4096),
                                                   timeout=0.2)
                if not wangsulan:
                    asil["katutup_tanpa_wangsulan"] += 1
                elif wangsulan.startswith(b"HTTP/"):
                    bagean = wangsulan.split(b" ")
                    kode = bagean[1].decode(errors="replace") \
                        if len(bagean) > 1 else "?"
                    asil[f"h1_kode_{kode}"] += 1
                else:
                    asil["h2_frame_wangsulan"] += 1
            except asyncio.TimeoutError:
                asil["timeout_nunggu"] += 1
        except (OSError, asyncio.IncompleteReadError):
            asil["galat_tulis_waca"] += 1
        finally:
            nulis.close()


def sehat_h1(port):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=10) as s:
            s.sendall(b"GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n")
            data = b""
            while True:
                potong = s.recv(4096)
                if not potong:
                    break
                data += potong
        return b" 200" in data.splitlines()[0] and b'"http/1.1"' in data
    except (OSError, IndexError):
        return False


def sehat_h2(port):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=10) as s:
            s.sendall(PREFACE + frame(4, 0, 0)
                      + frame(1, 0x5, 1, HEADERS_BENER))
            data = b""
            s.settimeout(5)
            while b'"h2c"' not in data and len(data) < 65536:
                potong = s.recv(4096)
                if not potong:
                    break
                data += potong
        return b'"h2c"' in data
    except OSError:
        return False


async def lakokake(port, kasus, kebebengan):
    semaphore = asyncio.Semaphore(kebebengan)
    asil = Counter()
    await asyncio.gather(*(kirim_kasus(port, data, semaphore, asil)
                           for data in kasus))
    return asil


def main():
    pangurai = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    pangurai.add_argument("--kasus", type=int, default=4000,
                          help="total kasus (separo h1, separo h2)")
    pangurai.add_argument("--seed", type=int, default=20261222)
    pangurai.add_argument("--kebebengan", type=int, default=50)
    args = pangurai.parse_args()
    if not JOWO.is_file():
        print(json.dumps({"galat": f"jowo ora ana: {JOWO}"}))
        return 2

    rng = random.Random(args.seed)
    cacah_h1 = args.kasus // 2
    kasus = [kasus_h1(rng) for _ in range(cacah_h1)] \
        + [kasus_h2(rng) for _ in range(args.kasus - cacah_h1)]
    rng.shuffle(kasus)

    wadah = Path(tempfile.mkdtemp(prefix="fuzz-http-"))
    proses = None
    try:
        (wadah / "pustaka").symlink_to(OYOD / "pustaka")
        port = port_kosong()
        sumber = wadah / "server.jowo"
        sumber.write_text(SERVER.replace("PORT_GANTI", str(port)))
        binari = wadah / "server"
        r = subprocess.run([str(JOWO), "--backend=asli", str(sumber),
                            "-o", str(binari)], capture_output=True,
                           text=True, env=ENV, timeout=300)
        if r.returncode != 0:
            print(json.dumps({"galat": "kompile gagal",
                              "weton": (r.stdout + r.stderr)[-2000:]}))
            return 1
        log = wadah / "log.txt"
        metu = open(log, "wb")
        proses = subprocess.Popen([str(binari)], stdout=metu,
                                  stderr=subprocess.STDOUT, env=ENV,
                                  cwd=wadah, start_new_session=True)
        metu.close()
        tenggat = time.monotonic() + 20
        while time.monotonic() < tenggat and not sehat_h1(port):
            if proses.poll() is not None:
                break
            time.sleep(0.1)
        if proses.poll() is not None or not sehat_h2(port):
            print(json.dumps({"galat": "server ora sehat wiwit",
                              "log": log.read_text(errors="replace")[-1500:]}))
            return 1
        pid_sadurunge = anak_pids(proses.pid)
        rss_sadurunge = rss_kib(proses.pid)
        print(f"server siyap port={port} worker_pid={pid_sadurunge} "
              f"rss_kib={rss_sadurunge}", flush=True)

        asil_total = Counter()
        priksa = []
        wiwit = time.monotonic()
        ukuran_potongan = 500
        for i in range(0, len(kasus), ukuran_potongan):
            potongan = kasus[i:i + ukuran_potongan]
            asil_total += asyncio.run(
                lakokake(port, potongan, args.kebebengan))
            urip = proses.poll() is None
            h1_ok, h2_ok = sehat_h1(port), sehat_h2(port)
            pid_saiki = anak_pids(proses.pid)
            priksa.append({"sawise_kasus": i + len(potongan), "urip": urip,
                           "h1_200": h1_ok, "h2c_200": h2_ok,
                           "worker_pid_padha": pid_saiki == pid_sadurunge})
            print(f"  {priksa[-1]}", flush=True)
            if not (urip and h1_ok and h2_ok):
                break
        suwene = time.monotonic() - wiwit
        pid_sawise = anak_pids(proses.pid)
        ringkes = {
            "seed": args.seed, "kasus_total": len(kasus),
            "kasus_h1": cacah_h1, "kasus_h2": len(kasus) - cacah_h1,
            "kebebengan": args.kebebengan,
            "detik": round(suwene, 2),
            "kasus_saben_detik": round(len(kasus) / suwene, 1),
            "klasifikasi": dict(sorted(asil_total.items())),
            "priksa_berkala": priksa,
            "worker_pid_sadurunge": pid_sadurunge,
            "worker_pid_sawise": pid_sawise,
            "worker_ora_tiba": pid_sawise == pid_sadurunge
            and proses.poll() is None,
            "rss_sadurunge_kib": rss_sadurunge,
            "rss_sawise_kib": rss_kib(proses.pid),
            "sehat_pungkasan": {"h1_200": sehat_h1(port),
                                "h2c_200": sehat_h2(port)},
        }
        print(json.dumps(ringkes, indent=2))
        lulus = (ringkes["worker_ora_tiba"]
                 and ringkes["sehat_pungkasan"]["h1_200"]
                 and ringkes["sehat_pungkasan"]["h2c_200"]
                 and all(p["urip"] and p["h1_200"] and p["h2c_200"]
                         for p in priksa))
        print("ASIL:", "LULUS" if lulus else "GAGAL")
        return 0 if lulus else 1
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
        shutil.rmtree(wadah, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
