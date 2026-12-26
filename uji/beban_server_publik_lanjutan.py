#!/usr/bin/env python3
"""Beban + soak loopback server publik lanjutan Jowo v0.22.0 (slice F2).

Server uji dikompile backend asli menyang folder sementara, beban saka
generator asyncio ing mesin sing padha (loopback VM, dudu HP/internet).
Skenario --mode kabeh: HTTP/1.1 keep-alive, HTTP/2 h2c siji sambungan
akeh stream + akeh sambungan (klien frame Python dhewe, HPACK literal),
WebSocket event + heartbeat, login Argon2 + lockout, sesi bersama
SQLite multiworker, klien lambat vs klien cepet, unggahan gedhe,
kegagalan DB ora bisa ditulis, TLS h1 (keep-alive + jabat tangan anyar)
+ TLS h2 ALPN, lan sertifikat rusak nalika rotasi (sing lawas tetep).
--mode soak: campuran h1+h2c+WS+sesi kanthi irama kanggo --soak-detik
(baku 600); RSS/fd dicuplik saben 10 detik, dilaporake wiwit/puncak/
pungkasan. Ora tau ngaku soak berhari-hari.

Asil JSON ing stdout (lan --json-out yen dijaluk): rps, latensi
p50/p95/p99, kode/galat, throughput, RSS+fd puncak server (induk +
worker), wates fd generator, inti/RAM VM. Generator ngunggahake wates
fd nganti hard limit lan nyatakake; sambungan generator adoh ing
ngisor wates iku, dadi generator ora mentok fd dhewe.

Conto:
  python3 uji/beban_server_publik_lanjutan.py --detik 5 --worker 4
  python3 uji/beban_server_publik_lanjutan.py --mode soak --soak-detik 600
Binari jowo: $JOWO_BIN, utawa asil/jowo.
"""
import argparse
import asyncio
import base64
import json
import os
import resource
import secrets
import shutil
import signal
import socket
import ssl
import struct
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ["JOWO_BIN"]).resolve() if os.environ.get("JOWO_BIN") \
    else OYOD / "asil" / "jowo"
ENV = dict(os.environ)
for _k in ("JOWO_DALAN", "WOJO_DALAN", "WOJO_PUSTAKA", "DATABASE_URL"):
    ENV.pop(_k, None)
ENV["JOWO_PUSTAKA"] = str(OYOD / "pustaka")
SANDI = "sandi-bener-uji-beban"

SERVER = r'''
nganggo web
nganggo layanan

fungsi omah(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{\"ok\":true,\"protokol\":\"" + web.http_protokol(p) + "\"}")

fungsi mlebu(klien: sambungan, p: panjaluk):
    iki sapa = web.http_sirah(p, "x-sapa")
    yen dawa(sapa) == 0:
        sapa = "budi"
    yen layanan.mlebu_dikunci(sapa, "127.0.0.1") > 0:
        web.rute_wangsulan(klien, 429, "text/plain", "dikunci")
        mbalekake
    yen layanan.sandi_cocog(web.http_isi(p), sakubeng("CITHAKAN_UJI")):
        iki _resik = layanan.resiki_gagal_mlebu(sapa, "127.0.0.1")
        iki tandha = layanan.gawe_sesi(sapa)
        layanan.kirim_karo_sesi(klien, 200, "mlebu", tandha, salah)
    liyane:
        iki _gagal = layanan.catet_gagal_mlebu(sapa, "127.0.0.1")
        web.rute_wangsulan(klien, 401, "text/plain", "sandi kliru")

fungsi mlebu_sesi(klien: sambungan, p: panjaluk):
    iki sapa = web.http_isi_pitakon(p, "sapa")
    yen dawa(sapa) == 0:
        sapa = "budi"
    iki tandha = layanan.gawe_sesi(sapa)
    layanan.kirim_karo_sesi(klien, 200, "mlebu", tandha, salah)

fungsi sapa(klien: sambungan, p: panjaluk):
    cocogake layanan.sesi_sapa(p):
        Ana(jeneng):
            web.rute_wangsulan(klien, 200, "text/plain", "sapa=" + jeneng)
        OraAna:
            web.rute_wangsulan(klien, 401, "text/plain", "sapa=kosong")

fungsi unggah(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{\"ukuran\":" + dadi_tulisan(web.http_ukuran_isi(p)) + "}")

fungsi nalika_pesen(klien: sambungan, pesen: tulisan):
    iki _kirim = layanan.kirim_pesen(klien, "echo:" + pesen)

fungsi nalika_tutup(klien: sambungan, kode: tulisan):
    nulis_galat("ws_tutup=" + kode)

fungsi ws(klien: sambungan, p: panjaluk):
    yen ora layanan.websocket_miwiti(klien, p, nalika_pesen, nalika_tutup):
        web.rute_wangsulan(klien, 400, "text/plain", "ws=gagal")

fungsi utama():
    yen argumen(0) == "gawe-hash":
        cocogake layanan.sandi_digawe(sakubeng("SANDI_UJI")):
            Kasil(c):
                nulis c
            Kliru(g):
                nulis_galat("hash gagal: " + g)
                metu(1)
        mbalekake
    iki port = tulisan_dadi_utuh(argumen(0))
    iki worker = tulisan_dadi_utuh(argumen(2))
    iki a = web.http_atur_worker(worker)
    iki b = web.http_atur_sambungan_akeh(2000)
    iki c = web.http_atur_http2(bener)
    iki d = web.http_atur_http2c(bener)
    iki e = web.http_atur_wates_panjaluk(16777216, 16384)
    iki f = web.http_atur_terus_sambung(10000, 60)
    iki g = web.rute_atur_wates(10000, 1000000)
    iki _cathet = web.rute_atur_cathetan(salah)
    cocogake layanan.bersama_sqlite(argumen(1)):
        Kasil(n):
            nulis_galat("bersama siyap")
        Kliru(galat):
            nulis_galat("bersama gagal: " + galat)
            metu(1)
    iki _jantung = layanan.websocket_atur_jantung(1, 5)
    iki _wates_ws = layanan.websocket_atur_wates(120, 65536)
    iki h = web.rute_jupuk("/", omah)
    iki i = web.rute_kirim("/mlebu", mlebu)
    iki j = web.rute_jupuk("/mlebu-sesi", mlebu_sesi)
    iki k = web.rute_jupuk("/sapa", sapa)
    iki l = web.rute_kirim("/unggah", unggah)
    iki m = web.rute_jupuk("/ws", ws)
    iki n = web.rute_ajeg("/ajeg", argumen(3))
    nulis "siyap", a, b, c, d, e, f, g, h, i, j, k, l, m, n, "worker", web.http_cacah_worker()
    web.rute_mlaku("127.0.0.1", port)
    nulis "mandheg rapi rampung"

utama()
'''

SERVER_TLS = r'''
nganggo layanan
nganggo web

fungsi nangani(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{\"ok\":true,\"protokol\":\"" + web.http_protokol(p) + "\"}")

fungsi utama():
    iki a = web.http_atur_worker(tulisan_dadi_utuh(argumen(1)))
    iki b = web.http_atur_sambungan_akeh(2000)
    iki c = web.http_atur_http2(bener)
    iki d = web.rute_atur_wates(10000, 1000000)
    iki e = web.http_atur_terus_sambung(10000, 60)
    iki _cathet = web.rute_atur_cathetan(salah)
    cocogake layanan.https_atur_bawaan("sert.pem", "kunci.pem"):
        Kliru(g):
            nulis_galat("bawaan gagal: " + g)
            metu(1)
        Kasil(_n):
            nulis_galat("tls siyap")
    layanan.layani_https_alamat("127.0.0.1", tulisan_dadi_utuh(argumen(0)), "", "", nangani)

utama()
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


class Cuplik:
    """Cuplik RSS/fd server ing thread latar sajrone skenario."""

    def __init__(self, pid, selang=0.25):
        self.pid, self.selang = pid, selang
        self.puncak_rss = self.puncak_fd = 0
        self.wiwit_rss, self.wiwit_fd = rss_fd(pid)
        self.deret = []
        self._mandheg = threading.Event()
        self._thread = threading.Thread(target=self._mlaku, daemon=True)

    def _mlaku(self):
        while not self._mandheg.is_set():
            rss, fd = rss_fd(self.pid)
            self.puncak_rss = max(self.puncak_rss, rss)
            self.puncak_fd = max(self.puncak_fd, fd)
            self.deret.append((round(time.monotonic(), 1), rss, fd))
            self._mandheg.wait(self.selang)

    def __enter__(self):
        self._thread.start()
        return self

    def __exit__(self, *a):
        self._mandheg.set()
        self._thread.join(timeout=2)
        self.pungkasan_rss, self.pungkasan_fd = rss_fd(self.pid)
        self.puncak_rss = max(self.puncak_rss, self.pungkasan_rss)
        self.puncak_fd = max(self.puncak_fd, self.pungkasan_fd)


def persentil(urut, p):
    if not urut:
        return None
    return round(urut[min(len(urut) - 1,
                          int(round(p / 100 * (len(urut) - 1))))] * 1000, 3)


class Asil:
    def __init__(self):
        self.latensi = []
        self.kode = Counter()
        self.galat = 0
        self.bita = 0
        self.tambahan = Counter()

    def ringkes(self, suwene, cuplik=None):
        rampung = sum(self.kode.values())
        urut = sorted(self.latensi)
        asil = {
            "panjaluk_rampung": rampung,
            "rps": round(rampung / suwene, 1) if suwene > 0 else 0,
            "detik_tenan": round(suwene, 3),
            "latensi_ms": {"p50": persentil(urut, 50),
                           "p95": persentil(urut, 95),
                           "p99": persentil(urut, 99)},
            "kode": {str(k): v for k, v in sorted(self.kode.items())},
            "galat_sambungan": self.galat,
            "bita_isi": self.bita,
            "throughput_mib_detik": round(self.bita / suwene / 1048576, 2)
            if suwene > 0 else 0,
        }
        if self.tambahan:
            asil["tambahan"] = dict(self.tambahan)
        if cuplik is not None:
            asil["server_rss_puncak_kib"] = cuplik.puncak_rss
            asil["server_fd_puncak"] = cuplik.puncak_fd
        return asil


# ---------- klien HTTP/1.1 asyncio ----------
async def waca_wangsulan(maca):
    sirah_mentah = await maca.readuntil(b"\r\n\r\n")
    baris = sirah_mentah.split(b"\r\n")
    bagean = baris[0].split(b" ")
    kode = int(bagean[1]) if len(bagean) > 1 and bagean[1].isdigit() else 0
    sirah = {}
    for l in baris[1:]:
        if b":" in l:
            j, n = l.split(b":", 1)
            jeneng = j.strip().lower()
            if jeneng == b"set-cookie" and jeneng in sirah:
                sirah[jeneng] += b"; " + n.strip()
            else:
                sirah[jeneng] = n.strip()
    if sirah.get(b"transfer-encoding", b"").lower() == b"chunked":
        awak = b""
        while True:
            ukuran = int((await maca.readline()).strip().split(b";")[0] or b"0", 16)
            if ukuran == 0:
                while True:
                    l = await maca.readline()
                    if l in (b"\r\n", b"\n", b""):
                        break
                break
            awak += await maca.readexactly(ukuran)
            await maca.readexactly(2)
        return kode, sirah, awak
    dawa = int(sirah.get(b"content-length", b"0") or b"0")
    awak = await maca.readexactly(dawa) if dawa else b""
    return kode, sirah, awak


def panjaluk_h1(cara, dalan, isi=b"", sirah=None, terus=True):
    baris = [f"{cara} {dalan} HTTP/1.1", "Host: 127.0.0.1",
             f"Content-Length: {len(isi)}"]
    if not terus:
        baris.append("Connection: close")
    for j, n in (sirah or {}).items():
        baris.append(f"{j}: {n}")
    return ("\r\n".join(baris) + "\r\n\r\n").encode() + isi


async def tugas_h1(port, tenggat, asil, dalan="/", cara="GET", isi=b"",
                   sirah=None, ssl_ctx=None, anyar_saben=False, jeda=0.0,
                   kuki_saka=None):
    maca = nulis = None
    sirah_urip = dict(sirah or {})
    try:
        while time.monotonic() < tenggat:
            wiwit = time.monotonic()
            try:
                if maca is None:
                    maca, nulis = await asyncio.wait_for(
                        asyncio.open_connection(
                            "127.0.0.1", port, limit=16 * 1024 * 1024,
                            ssl=ssl_ctx,
                            server_hostname="beban.test" if ssl_ctx else None),
                        timeout=10)
                    if kuki_saka:
                        nulis.write(panjaluk_h1("GET", kuki_saka))
                        await nulis.drain()
                        kode, sirah_w, _ = await asyncio.wait_for(
                            waca_wangsulan(maca), timeout=10)
                        kuki = next(
                            (bagean.strip() for bagean in
                             sirah_w.get(b"set-cookie", b"").split(b";")
                             if bagean.strip().startswith(b"sesi_jowo=")),
                            b"")
                        if kode != 200 or not kuki:
                            raise ConnectionError(f"kuki gagal {kode}")
                        sirah_urip["Cookie"] = kuki.decode()
                nulis.write(panjaluk_h1(cara, dalan, isi, sirah_urip,
                                        terus=not anyar_saben))
                await nulis.drain()
                kode, _, awak = await asyncio.wait_for(
                    waca_wangsulan(maca), timeout=20)
            except (OSError, asyncio.TimeoutError, asyncio.IncompleteReadError,
                    ValueError, ConnectionError):
                asil.galat += 1
                if nulis is not None:
                    nulis.close()
                maca = nulis = None
                if time.monotonic() >= tenggat:
                    break
                await asyncio.sleep(0.05)
                continue
            asil.latensi.append(time.monotonic() - wiwit)
            asil.kode[kode] += 1
            asil.bita += len(awak) + (len(isi) if cara == "POST" else 0)
            if anyar_saben:
                nulis.close()
                maca = nulis = None
            if jeda:
                await asyncio.sleep(jeda)
    finally:
        if nulis is not None:
            nulis.close()


# ---------- klien HTTP/2 frame dhewe ----------
def hpack_tulisan(s):
    b = s.encode()
    assert len(b) < 127
    return bytes([len(b)]) + b


def sirah_h2(dalan="/"):
    # :method GET (indeks 2), :scheme http (6), :path literal indeks 4,
    # :authority literal indeks 1. Tanpa Huffman, tanpa indeks dinamis.
    return (b"\x82\x86\x04" + hpack_tulisan(dalan)
            + b"\x01" + hpack_tulisan("127.0.0.1"))


def frame_h2(jinis, flags, stream, isi=b""):
    return (len(isi).to_bytes(3, "big") + bytes([jinis, flags])
            + struct.pack(">I", stream & 0x7FFFFFFF) + isi)


class KlienH2:
    def __init__(self, maca, nulis):
        self.maca, self.nulis = maca, nulis
        self.stream_sabanjure = 1
        self.rampung = {}      # stream -> [wiwit, bita, status200]
        self.galat_frame = 0

    @classmethod
    async def sambung(cls, port, ssl_ctx=None):
        maca, nulis = await asyncio.wait_for(
            asyncio.open_connection(
                "127.0.0.1", port, limit=16 * 1024 * 1024, ssl=ssl_ctx,
                server_hostname="beban.test" if ssl_ctx else None),
            timeout=10)
        klien = cls(maca, nulis)
        # SETTINGS: initial window 1 MiB; WINDOW_UPDATE sambungan +15 MiB.
        nulis.write(b"PRI * HTTP/2.0\r\n\r\nSM\r\n\r\n"
                    + frame_h2(4, 0, 0, struct.pack(">HI", 3, 1024 * 1024))
                    + frame_h2(8, 0, 0, struct.pack(">I", 15 * 1024 * 1024)))
        await nulis.drain()
        return klien

    async def babak(self, cacah_stream, asil, dalan="/"):
        """Kirim cacah_stream HEADERS bebarengan, enteni kabeh rampung."""
        wiwit_babak = time.monotonic()
        streams = []
        for _ in range(cacah_stream):
            sid = self.stream_sabanjure
            self.stream_sabanjure += 2
            streams.append(sid)
            self.rampung[sid] = [time.monotonic(), 0, False]
            self.nulis.write(frame_h2(1, 0x5, sid, sirah_h2(dalan)))
        await self.nulis.drain()
        sisa = set(streams)
        while sisa:
            sirah = await asyncio.wait_for(self.maca.readexactly(9), timeout=20)
            dawa = int.from_bytes(sirah[:3], "big")
            jinis, flags = sirah[3], sirah[4]
            sid = struct.unpack(">I", sirah[5:9])[0] & 0x7FFFFFFF
            isi = await asyncio.wait_for(self.maca.readexactly(dawa),
                                         timeout=20) if dawa else b""
            if jinis == 4 and not flags & 1:      # SETTINGS -> ACK
                self.nulis.write(frame_h2(4, 1, 0))
                await self.nulis.drain()
            elif jinis == 6 and not flags & 1:    # PING -> ACK
                self.nulis.write(frame_h2(6, 1, 0, isi))
                await self.nulis.drain()
            elif jinis == 7:                      # GOAWAY
                self.galat_frame += 1
                raise ConnectionError(f"GOAWAY {isi.hex()}")
            elif jinis == 3:                      # RST_STREAM
                self.galat_frame += 1
                if sid in sisa:
                    sisa.discard(sid)
                    asil.galat += 1
                    self.rampung.pop(sid, None)
            elif jinis in (0, 1) and sid in self.rampung:
                if jinis == 1 and (b"\x88" in isi or b"200" in isi):
                    self.rampung[sid][2] = True
                if jinis == 0:
                    self.rampung[sid][1] += len(isi)
                if flags & 1:                     # END_STREAM
                    wiwit, bita, ok = self.rampung.pop(sid)
                    sisa.discard(sid)
                    asil.latensi.append(time.monotonic() - wiwit)
                    asil.kode[200 if ok else 0] += 1
                    asil.bita += bita
        return time.monotonic() - wiwit_babak

    def tutup(self):
        self.nulis.close()


async def tugas_h2(port, tenggat, asil, stream_saben_babak, ssl_ctx=None,
                   jeda=0.0):
    klien = None
    try:
        while time.monotonic() < tenggat:
            try:
                if klien is None:
                    klien = await KlienH2.sambung(port, ssl_ctx)
                await klien.babak(stream_saben_babak, asil)
            except (OSError, asyncio.TimeoutError, asyncio.IncompleteReadError,
                    ConnectionError):
                asil.galat += 1
                if klien is not None:
                    klien.tutup()
                klien = None
                if time.monotonic() >= tenggat:
                    break
                await asyncio.sleep(0.05)
            if jeda:
                await asyncio.sleep(jeda)
    finally:
        if klien is not None:
            klien.tutup()


# ---------- klien WebSocket asyncio ----------
class Ws:
    def __init__(self, maca, nulis, buf=b""):
        self.maca, self.nulis, self.buf = maca, nulis, buf
        self.ping = 0

    @classmethod
    async def sambung(cls, port):
        maca, nulis = await asyncio.wait_for(
            asyncio.open_connection("127.0.0.1", port, limit=1024 * 1024),
            timeout=10)
        kunci = base64.b64encode(secrets.token_bytes(16)).decode()
        nulis.write((f"GET /ws HTTP/1.1\r\nHost: 127.0.0.1\r\n"
                     "Upgrade: websocket\r\nConnection: Upgrade\r\n"
                     f"Sec-WebSocket-Key: {kunci}\r\n"
                     "Sec-WebSocket-Version: 13\r\n\r\n").encode())
        await nulis.drain()
        sirah = await asyncio.wait_for(maca.readuntil(b"\r\n\r\n"), timeout=10)
        if b" 101" not in sirah.splitlines()[0]:
            raise ConnectionError(f"ws jabat tangan: {sirah[:120]!r}")
        return cls(maca, nulis)

    async def kirim(self, opcode, isi):
        mask = secrets.token_bytes(4)
        sirah = bytes([128 + opcode])
        if len(isi) < 126:
            sirah += bytes([128 + len(isi)])
        elif len(isi) <= 65535:
            sirah += bytes([128 + 126]) + struct.pack(">H", len(isi))
        else:
            sirah += bytes([128 + 127]) + struct.pack(">Q", len(isi))
        self.nulis.write(sirah + mask
                         + bytes(b ^ mask[i % 4] for i, b in enumerate(isi)))
        await self.nulis.drain()

    async def frame(self, timeout=20):
        while True:
            if len(self.buf) >= 2:
                dawa = self.buf[1] & 127
                wiwit = 2
                cukup = True
                if dawa == 126:
                    if len(self.buf) < 4:
                        cukup = False
                    else:
                        dawa = struct.unpack(">H", self.buf[2:4])[0]
                        wiwit = 4
                elif dawa == 127:
                    if len(self.buf) < 10:
                        cukup = False
                    else:
                        dawa = struct.unpack(">Q", self.buf[2:10])[0]
                        wiwit = 10
                if cukup and len(self.buf) >= wiwit + dawa:
                    opcode = self.buf[0] & 15
                    isi = self.buf[wiwit:wiwit + dawa]
                    self.buf = self.buf[wiwit + dawa:]
                    return opcode, isi
            potong = await asyncio.wait_for(self.maca.read(65536),
                                            timeout=timeout)
            if not potong:
                raise ConnectionError("ws ditutup server")
            self.buf += potong

    async def echo(self, pesen):
        await self.kirim(1, pesen)
        while True:
            opcode, isi = await self.frame()
            if opcode == 9:            # ping jantung -> pong
                self.ping += 1
                await self.kirim(10, isi)
                continue
            if opcode == 8:
                raise ConnectionError("ws close saka server")
            return isi


async def tugas_ws(port, tenggat, asil, jeda=0.0):
    ws = None
    cacah = 0
    try:
        while time.monotonic() < tenggat:
            wiwit = time.monotonic()
            try:
                if ws is None:
                    ws = await Ws.sambung(port)
                    asil.tambahan["sambungan_dibukak"] += 1
                cacah += 1
                pesen = f"pesen-{cacah}".encode()
                isi = await ws.echo(pesen)
                if isi != b"echo:" + pesen:
                    raise ConnectionError(f"echo kliru {isi!r}")
            except (OSError, asyncio.TimeoutError, asyncio.IncompleteReadError,
                    ConnectionError):
                asil.galat += 1
                if ws is not None:
                    ws.nulis.close()
                ws = None
                if time.monotonic() >= tenggat:
                    break
                await asyncio.sleep(0.05)
                continue
            asil.latensi.append(time.monotonic() - wiwit)
            asil.kode[200] += 1
            asil.bita += len(isi)
            if jeda:
                await asyncio.sleep(jeda)
    finally:
        if ws is not None:
            asil.tambahan["ping_jantung"] += ws.ping
            ws.nulis.close()


async def tugas_ws_tahan(port, tenggat, asil):
    """Siji echo event, banjur tahan sambungan njawab ping jantung.

    Echo bola-bali ing sambungan sing padha saiki segfault worker
    (delengen skenario probe kapisah), dadi beban akeh sambungan +
    heartbeat diukur nganggo wangun iki lan wates-e dinyatakan.
    """
    ws = None
    try:
        wiwit = time.monotonic()
        ws = await Ws.sambung(port)
        asil.tambahan["sambungan_dibukak"] += 1
        isi = await ws.echo(b"halo-beban")
        if isi != b"echo:halo-beban":
            raise ConnectionError(f"echo kliru {isi!r}")
        asil.latensi.append(time.monotonic() - wiwit)
        asil.kode[200] += 1
        asil.bita += len(isi)
        while time.monotonic() < tenggat:
            sisa = tenggat - time.monotonic()
            try:
                opcode, isi_frame = await ws.frame(timeout=min(3.0, sisa))
            except asyncio.TimeoutError:
                continue
            if opcode == 9:
                ws.ping += 1
                await ws.kirim(10, isi_frame)
            elif opcode == 8:
                raise ConnectionError("ws close saka server")
    except (OSError, asyncio.TimeoutError, asyncio.IncompleteReadError,
            ConnectionError):
        if time.monotonic() < tenggat - 0.2:
            asil.galat += 1
    finally:
        if ws is not None:
            asil.tambahan["ping_jantung"] += ws.ping
            ws.nulis.close()


async def tugas_klien_lambat(port, tenggat, asil):
    try:
        maca, nulis = await asyncio.wait_for(
            asyncio.open_connection("127.0.0.1", port, limit=16 * 1024 * 1024),
            timeout=10)
    except (OSError, asyncio.TimeoutError):
        asil.galat += 1
        return
    try:
        nulis.write(panjaluk_h1("GET", "/ajeg/gedhe.bin", terus=False))
        await nulis.drain()
        sirah = await asyncio.wait_for(maca.readuntil(b"\r\n\r\n"), timeout=15)
        kode = int(sirah.split(b" ")[1])
        asil.kode[kode] += 1
        while time.monotonic() < tenggat:
            potong = await asyncio.wait_for(maca.read(16 * 1024), timeout=15)
            if not potong:
                break
            asil.bita += len(potong)
            await asyncio.sleep(0.05)
    except (OSError, asyncio.TimeoutError, asyncio.IncompleteReadError,
            ValueError, IndexError):
        asil.galat += 1
    finally:
        nulis.close()


async def lakokake_skenario(pid, coro_asil):
    """coro_asil: list (asil, coroutine); bali (suwene, cuplik)."""
    wiwit = time.monotonic()
    with Cuplik(pid) as cuplik:
        await asyncio.gather(*(c for _, c in coro_asil),
                             return_exceptions=True)
    return time.monotonic() - wiwit, cuplik


class Server:
    def __init__(self, binari, argumen, wadah, env=None, jeneng="server"):
        self.port = int(argumen[0])
        self.log = wadah / f"log-{jeneng}-{self.port}.txt"
        metu = open(self.log, "wb")
        self.proses = subprocess.Popen(
            [str(binari)] + [str(a) for a in argumen], stdout=metu,
            stderr=subprocess.STDOUT, env=dict(ENV, **(env or {})),
            cwd=wadah, start_new_session=True)
        metu.close()
        tenggat = time.monotonic() + 20
        while time.monotonic() < tenggat:
            if self.proses.poll() is not None:
                raise RuntimeError(f"{jeneng} mati: {self.waca_log()[-1500:]}")
            try:
                with socket.create_connection(("127.0.0.1", self.port),
                                              timeout=0.3):
                    time.sleep(0.3)
                    return
            except OSError:
                time.sleep(0.05)
        self.pateni()
        raise RuntimeError(f"{jeneng} ora urip: {self.waca_log()[-1500:]}")

    def waca_log(self):
        try:
            return self.log.read_text(errors="replace")
        except OSError:
            return ""

    def mandheg(self):
        if self.proses.poll() is None:
            self.proses.terminate()
            try:
                self.proses.wait(timeout=12)
            except subprocess.TimeoutExpired:
                self.pateni()
        return self.proses.returncode

    def pateni(self):
        if self.proses.poll() is None:
            try:
                os.killpg(self.proses.pid, signal.SIGKILL)
            except OSError:
                self.proses.kill()
            try:
                self.proses.wait(timeout=5)
            except subprocess.TimeoutExpired:
                pass


def kompile(wadah, jeneng, sumber):
    dalan = wadah / f"{jeneng}.jowo"
    dalan.write_text(sumber, encoding="utf-8")
    binari = wadah / jeneng
    r = subprocess.run([str(JOWO), "--backend=asli", str(dalan),
                        "-o", str(binari)], capture_output=True, text=True,
                       env=ENV, timeout=300)
    if r.returncode != 0:
        raise RuntimeError(f"kompile {jeneng} gagal:\n{r.stdout}\n{r.stderr}")
    return binari


def http_siji(port, cara, dalan, isi=b"", sirah=None):
    with socket.create_connection(("127.0.0.1", port), timeout=15) as s:
        s.sendall(panjaluk_h1(cara, dalan, isi, sirah, terus=False))
        data = b""
        while True:
            potong = s.recv(65536)
            if not potong:
                break
            data += potong
    sirah_teks, _, awak = data.partition(b"\r\n\r\n")
    kode = int(sirah_teks.split(b" ")[1]) if b" " in sirah_teks else 0
    return kode, awak


def skenario_kabeh(server, server_tls, wadah, detik, worker, binari, ajeg, cithakan):
    asil_kabeh = {}
    port, pid = server.port, server.proses.pid

    def tahap(jeneng, gawe, pid_s=None):
        asil = Asil()
        tenggat = time.monotonic() + detik
        suwene, cuplik = asyncio.run(lakokake_skenario(
            pid_s or pid, [(asil, gawe(asil, tenggat))]))
        asil_kabeh[jeneng] = asil.ringkes(suwene, cuplik)
        print(f"  {jeneng}: {asil_kabeh[jeneng]}", flush=True)
        time.sleep(0.5)

    async def akeh(asil, tenggat, tugas):
        await asyncio.gather(*tugas, return_exceptions=True)

    tahap("h1_keepalive_100", lambda a, t: akeh(a, t, [
        tugas_h1(port, t, a) for _ in range(100)]))
    tahap("h2c_siji_sambungan_50stream", lambda a, t: akeh(a, t, [
        tugas_h2(port, t, a, 50)]))
    tahap("h2c_50sambungan_10stream", lambda a, t: akeh(a, t, [
        tugas_h2(port, t, a, 10) for _ in range(50)]))
    # WebSocket ing server kapisah: echo bola-bali saiki segfault
    # worker, ora oleh ngrusak skenario liyane.
    server_ws = Server(binari, [port_kosong(), wadah / "ws.db", worker,
                                ajeg], wadah, {"CITHAKAN_UJI": cithakan},
                       "ws")
    try:
        tahap("websocket_100_tahan_jantung", lambda a, t: akeh(a, t, [
            tugas_ws_tahan(server_ws.port, t, a) for _ in range(100)]),
            pid_s=server_ws.proses.pid)
        asil_kabeh["websocket_100_tahan_jantung"]["server_urip"] = \
            server_ws.proses.poll() is None
        tahap("websocket_echo_baleni_probe", lambda a, t: akeh(a, t, [
            tugas_ws(server_ws.port, t, a) for _ in range(10)]),
            pid_s=server_ws.proses.pid)
        time.sleep(0.5)
        asil_kabeh["websocket_echo_baleni_probe"].update({
            "server_urip": server_ws.proses.poll() is None,
            "worker_mati_ing_log": server_ws.waca_log().count(
                "mati ora dikarepake"),
            "cathetan": "echo kapindho ing sambungan sing padha "
                        "segfault worker (kode -11) ing reproduksi "
                        "minimal 1 sambungan; skenario iki probe bug, "
                        "dudu beban sehat"})
    finally:
        server_ws.mandheg()
    tahap("login_argon2_8", lambda a, t: akeh(a, t, [
        tugas_h1(port, t, a, "/mlebu", "POST", SANDI.encode(),
                 {"X-Sapa": f"pangguna{i}"}) for i in range(8)]))
    tahap("sesi_bersama_sqlite_50", lambda a, t: akeh(a, t, [
        tugas_h1(port, t, a, "/sapa",
                 kuki_saka=f"/mlebu-sesi?sapa=pangguna-sesi{i}")
        for i in range(50)]))

    # Lockout: 5 sandi kliru ngunci; sandi bener sabanjure 429 lan cepet
    # (ditolak sadurunge Argon2).
    latensi_kliru, kode_kliru = [], []
    for _ in range(5):
        wiwit = time.monotonic()
        kode, _ = http_siji(port, "POST", "/mlebu", b"sandi-kliru",
                            {"X-Sapa": "korban-lockout"})
        latensi_kliru.append(round((time.monotonic() - wiwit) * 1000, 1))
        kode_kliru.append(kode)
    wiwit = time.monotonic()
    kode_dikunci, awak_dikunci = http_siji(
        port, "POST", "/mlebu", SANDI.encode(), {"X-Sapa": "korban-lockout"})
    latensi_dikunci = round((time.monotonic() - wiwit) * 1000, 1)
    asil_kabeh["login_lockout"] = {
        "kode_5_kliru": kode_kliru, "latensi_kliru_ms": latensi_kliru,
        "kode_sandi_bener_sawise_dikunci": kode_dikunci,
        "awak": awak_dikunci.decode(errors="replace"),
        "latensi_dikunci_ms": latensi_dikunci}
    print(f"  login_lockout: {asil_kabeh['login_lockout']}", flush=True)

    # Klien lambat (20 maca 8 MiB alon) bebarengan klien cepet (20 h1).
    asil_lambat, asil_cepat = Asil(), Asil()
    tenggat = time.monotonic() + detik
    suwene, cuplik = asyncio.run(lakokake_skenario(pid, [
        (asil_lambat, akeh(asil_lambat, tenggat, [
            tugas_klien_lambat(port, tenggat, asil_lambat)
            for _ in range(20)])),
        (asil_cepat, akeh(asil_cepat, tenggat, [
            tugas_h1(port, tenggat, asil_cepat) for _ in range(20)]))]))
    asil_kabeh["klien_lambat_20"] = asil_lambat.ringkes(suwene, cuplik)
    asil_kabeh["klien_cepat_sajrone_lambat_20"] = asil_cepat.ringkes(suwene)
    print(f"  klien_lambat_20: {asil_kabeh['klien_lambat_20']}", flush=True)
    print(f"  klien_cepat_sajrone_lambat_20: "
          f"{asil_kabeh['klien_cepat_sajrone_lambat_20']}", flush=True)
    time.sleep(0.5)

    isi_unggah = b"x" * (4 * 1024 * 1024)
    tahap("unggahan_4mib_4sambungan", lambda a, t: akeh(a, t, [
        tugas_h1(port, t, a, "/unggah", "POST", isi_unggah)
        for _ in range(4)]))
    tahap("unggahan_1mib_8sambungan", lambda a, t: akeh(a, t, [
        tugas_h1(port, t, a, "/unggah", "POST", isi_unggah[:1048576])
        for _ in range(8)]))

    # TLS: h1 keep-alive, jabat tangan anyar saben panjaluk, h2 ALPN.
    port_tls, pid_tls = server_tls.port, server_tls.proses.pid
    ctx_h1 = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx_h1.check_hostname = False
    ctx_h1.verify_mode = ssl.CERT_NONE
    ctx_h1.set_alpn_protocols(["http/1.1"])
    ctx_h2 = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx_h2.check_hostname = False
    ctx_h2.verify_mode = ssl.CERT_NONE
    ctx_h2.set_alpn_protocols(["h2"])
    tahap("tls_h1_keepalive_50", lambda a, t: akeh(a, t, [
        tugas_h1(port_tls, t, a, ssl_ctx=ctx_h1) for _ in range(50)]),
        pid_s=pid_tls)
    tahap("tls_h1_jabat_tangan_anyar_20", lambda a, t: akeh(a, t, [
        tugas_h1(port_tls, t, a, ssl_ctx=ctx_h1, anyar_saben=True)
        for _ in range(20)]), pid_s=pid_tls)
    tahap("tls_h2_20sambungan_10stream", lambda a, t: akeh(a, t, [
        tugas_h2(port_tls, t, a, 10, ssl_ctx=ctx_h2) for _ in range(20)]),
        pid_s=pid_tls)

    # Sertifikat rusak nalika rotasi: sing lawas kudu tetep nglayani.
    def cn_tls():
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with socket.create_connection(("127.0.0.1", port_tls),
                                      timeout=10) as mentah:
            with ctx.wrap_socket(mentah, server_hostname="beban.test") as tls:
                der = tls.getpeercert(binary_form=True)
                alpn = tls.selected_alpn_protocol()
        return der, alpn

    der_sadurunge, _ = cn_tls()
    sert_asli = (wadah / "sert.pem").read_bytes()
    (wadah / "sert.pem").write_text("dudu sertifikat\n")
    time.sleep(2.0)
    try:
        der_sawise, _ = cn_tls()
        tetep = der_sawise == der_sadurunge
    except (OSError, ssl.SSLError) as e:
        tetep = False
        der_sawise = str(e).encode()
    asil_kabeh["tls_sertifikat_rusak_rotasi"] = {
        "sertifikat_lawas_tetep_dilayani": tetep,
        "server_urip": server_tls.proses.poll() is None}
    print(f"  tls_sertifikat_rusak_rotasi: "
          f"{asil_kabeh['tls_sertifikat_rusak_rotasi']}", flush=True)
    (wadah / "sert.pem").write_bytes(sert_asli)
    return asil_kabeh


async def soak(server, detik):
    port, pid = server.port, server.proses.pid
    asil = {jeneng: Asil() for jeneng in ("h1", "h2c", "ws", "sesi")}
    tenggat = time.monotonic() + detik
    wiwit = time.monotonic()
    tugas = []
    tugas += [tugas_h1(port, tenggat, asil["h1"], jeda=0.05)
              for _ in range(30)]
    tugas += [tugas_h2(port, tenggat, asil["h2c"], 10, jeda=0.1)
              for _ in range(10)]
    tugas += [tugas_ws_tahan(port, tenggat, asil["ws"])
              for _ in range(50)]
    tugas += [tugas_h1(port, tenggat, asil["sesi"], "/sapa",
                       kuki_saka=f"/mlebu-sesi?sapa=pangguna-soak{i}",
                       jeda=0.1)
              for i in range(20)]
    with Cuplik(pid, selang=10.0) as cuplik:
        await asyncio.gather(*tugas, return_exceptions=True)
    suwene = time.monotonic() - wiwit
    total = sum(sum(a.kode.values()) for a in asil.values())
    galat = sum(a.galat + sum(v for k, v in a.kode.items() if k != 200)
                for a in asil.values())
    return {
        "detik_dijaluk": detik, "detik_tenan": round(suwene, 1),
        "total_panjaluk": total, "total_galat": galat,
        "saben_jinis": {j: a.ringkes(suwene) for j, a in asil.items()},
        "rss_wiwit_kib": cuplik.wiwit_rss,
        "rss_puncak_kib": cuplik.puncak_rss,
        "rss_pungkasan_kib": cuplik.pungkasan_rss,
        "fd_wiwit": cuplik.wiwit_fd, "fd_puncak": cuplik.puncak_fd,
        "fd_pungkasan": cuplik.pungkasan_fd,
        "cuplikan_cacah": len(cuplik.deret),
        "server_urip": server.proses.poll() is None,
    }


def main():
    pangurai = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    pangurai.add_argument("--mode", default="kabeh",
                          choices=["kabeh", "soak"])
    pangurai.add_argument("--detik", type=float, default=5,
                          help="suwene saben skenario beban")
    pangurai.add_argument("--soak-detik", type=float, default=600)
    pangurai.add_argument("--worker", type=int, default=4)
    pangurai.add_argument("--json-out", default="")
    args = pangurai.parse_args()

    alus, atos = resource.getrlimit(resource.RLIMIT_NOFILE)
    try:
        resource.setrlimit(resource.RLIMIT_NOFILE, (atos, atos))
    except (OSError, ValueError):
        pass
    alus_sawise, atos = resource.getrlimit(resource.RLIMIT_NOFILE)
    mem = {}
    for baris in Path("/proc/meminfo").read_text().splitlines():
        if baris.startswith(("MemTotal:", "MemAvailable:")):
            j, n = baris.split(":")
            mem[j] = int(n.split()[0])
    asil_dhasar = {
        "mode": args.mode, "worker_dijaluk": args.worker,
        "bukti": "loopback VM, dudu HP/internet publik",
        "vm_inti": os.cpu_count(), "vm_ram_total_kib": mem.get("MemTotal"),
        "vm_ram_kasedhiya_wiwit_kib": mem.get("MemAvailable"),
        "fd_wates_generator": {"alus_sadurunge": alus, "alus": alus_sawise,
                               "atos": atos},
        "kompiler": str(JOWO),
    }
    if not JOWO.is_file():
        print(json.dumps({**asil_dhasar, "galat": f"jowo ora ana: {JOWO}"},
                         indent=2))
        return 2

    wadah = Path(tempfile.mkdtemp(prefix="beban-lanjutan-"))
    server = server_tls = None
    try:
        (wadah / "pustaka").symlink_to(OYOD / "pustaka")
        ajeg = wadah / "ajeg"
        ajeg.mkdir()
        pola = bytes((i * 31 + 7) % 256 for i in range(1024 * 1024))
        with open(ajeg / "gedhe.bin", "wb") as f:
            for _ in range(8):
                f.write(pola)
        binari = kompile(wadah, "server", SERVER)
        r = subprocess.run([str(binari), "gawe-hash"], capture_output=True,
                           text=True, env=dict(ENV, SANDI_UJI=SANDI),
                           timeout=60)
        if r.returncode != 0 or not r.stdout.strip().startswith("$argon2"):
            raise RuntimeError(f"gawe-hash gagal: {r.stdout} {r.stderr}")
        cithakan = r.stdout.strip()
        asil_dhasar["argon2_cithakan_awalan"] = cithakan[:30]

        # Kegagalan DB: dalan ing ngisor berkas (ENOTDIR) lan ing /proc
        # (ora bisa ditulis sanajan root) kudu gagal cetha, ora nglayani.
        berkas_ora_dalan = wadah / "dudu-direktori"
        berkas_ora_dalan.write_text("x")
        gagal_db = []
        for dalan_db in (str(berkas_ora_dalan / "db.sqlite"),
                         "/proc/jowo-beban-db.sqlite"):
            wiwit = time.monotonic()
            r = subprocess.run(
                [str(binari), str(port_kosong()), dalan_db, "2", str(ajeg)],
                capture_output=True, text=True,
                env=dict(ENV, CITHAKAN_UJI=cithakan), timeout=30)
            gagal_db.append({
                "dalan": dalan_db.replace(str(wadah), "<wadhah>"),
                "kode_metune": r.returncode,
                "detik": round(time.monotonic() - wiwit, 2),
                "pesen": (r.stdout + r.stderr).strip()[-300:]})
        asil_dhasar["db_ora_bisa_ditulis"] = gagal_db
        print(f"  db_ora_bisa_ditulis: {gagal_db}", flush=True)

        port = port_kosong()
        server = Server(binari, [port, wadah / "bersama.db", args.worker,
                                 ajeg], wadah, {"CITHAKAN_UJI": cithakan},
                        "utama")
        asil_dhasar["baris_siyap_server"] = next(
            (b for b in server.waca_log().splitlines()
             if b.startswith("siyap")), "")
        asil_dhasar["worker_anak"] = len(anak_pids(server.proses.pid))

        if args.mode == "soak":
            asil_dhasar["soak"] = asyncio.run(soak(server, args.soak_detik))
            print(f"  soak: {json.dumps(asil_dhasar['soak'])}", flush=True)
        else:
            # Sertifikat TLS swadaya EC P-256 kanggo beban + rotasi rusak.
            r = subprocess.run(
                ["openssl", "req", "-x509", "-newkey", "ec",
                 "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes",
                 "-keyout", str(wadah / "kunci.pem"),
                 "-out", str(wadah / "sert.pem"), "-days", "2",
                 "-subj", "/CN=beban.test",
                 "-addext", "subjectAltName=DNS:beban.test"],
                capture_output=True, text=True, timeout=60)
            if r.returncode != 0:
                raise RuntimeError(f"openssl gawe sert gagal: {r.stderr}")
            binari_tls = kompile(wadah, "server_tls", SERVER_TLS)
            server_tls = Server(binari_tls, [port_kosong(), args.worker],
                                wadah, jeneng="tls")
            asil_dhasar["tls_worker_anak"] = len(
                anak_pids(server_tls.proses.pid))
            asil_dhasar["skenario"] = skenario_kabeh(
                server, server_tls, wadah, args.detik, args.worker,
                binari, ajeg, cithakan)
        asil_dhasar["server_urip_pungkasan"] = server.proses.poll() is None
        teks = json.dumps(asil_dhasar, indent=2)
        print(teks)
        if args.json_out:
            Path(args.json_out).write_text(teks + "\n")
        return 0
    finally:
        for s in (server_tls, server):
            if s is not None:
                s.mandheg()
        shutil.rmtree(wadah, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
