#!/usr/bin/env python3
"""Benchmark jalur panas server Jowo (halo/json/db), v0.25.0.

Generator beban disalin dari ~/workspace/benchmark-laras-rust/beban.py
(asyncio, 2 proses, HTTP/1.1 keep-alive, tanpa pipelining) supaya angka
sebelum/sesudah optimasi sebanding dengan benchmark adil lawan Rust.
Server uji dikompile dari sumber tertanam di berkas ini memakai binari
jowo bootstrap (env JOWO_BIN/JOWO, bawaan asil/jowo), 4 worker,
cathetan mati. Mode --mlaku memakai web.rute_mlaku dengan
rute_atur_cathetan(salah) SEBELUM mlaku (menguji cathetan bisa dimatikan;
http_atur_cathetan menulis salinan cfg unit http, dudu unit situs).

Contoh:
  python3 uji/beban_jalur_panas.py                 # halo+json, 20 samb, 5 dtk
  python3 uji/beban_jalur_panas.py --skenario halo,json,db
  python3 uji/beban_jalur_panas.py --mlaku --skenario halo
"""
import argparse, asyncio, json, multiprocessing as mp, os, socket
import sqlite3, statistics, subprocess, sys, tempfile, time

SUMBER_SERVER = r'''
nganggo web
nganggo layanan

fungsi halo(klien: sambungan, p: panjaluk):
    web.rute_wangsulan(klien, 200, "text/plain; charset=utf-8", "Halo, iki Laras!\n")

fungsi json_kecil(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{\"kahanan\":\"siyap\",\"jeneng\":\"Laras\",\"angka\":42}")

# Query SQLite siji baris, bukak/takon/tutup saben panjaluk kaya
# benchmark adil (pool panyimpen kudu ndadekake iki cepet).
fungsi db(klien: sambungan, p: panjaluk):
    iki dalan_db = sakubeng("JALUR_PANAS_DB")
    cocogake layanan.bukak_panyimpen(dalan_db):
        Kasil(db):
            cocogake layanan.takon_panyimpen(db, "SELECT jeneng, nilai FROM barang WHERE id = ?", ["1"]):
                Kasil(baris):
                    iki _tutup = layanan.tutup_panyimpen(db)
                    yen dawa(baris) > 0:
                        web.rute_json(klien, 200, "{\"jeneng\":\"" + web.rute_json_lolos(baris[0][0]) + "\",\"nilai\":" + baris[0][1] + "}")
                    liyane:
                        web.rute_galat_json(klien, 404, "ora ketemu")
                Kliru(galat):
                    iki _tutup2 = layanan.tutup_panyimpen(db)
                    web.rute_galat_json(klien, 500, "takon gagal")
        Kliru(galat2):
            web.rute_galat_json(klien, 500, "bukak gagal")

fungsi nangani_kabeh(klien: sambungan, p: panjaluk):
    web.rute_nangani(klien, p)

fungsi utama():
    iki cacah_worker = tulisan_dadi_utuh(sakubeng("JALUR_PANAS_WORKER"))
    yen cacah_worker < 1:
        cacah_worker = 4
    iki _worker = web.http_atur_worker(cacah_worker)
    iki _sambungan = web.http_atur_sambungan_akeh(10000)
    iki _wates_ip = web.rute_atur_wates(10000, 1000000)
    iki _terus = web.http_atur_terus_sambung(10000, 60)
    iki _cathetan = web.rute_atur_cathetan(salah)
    iki a = web.rute_jupuk("/halo", halo)
    iki b = web.rute_jupuk("/json", json_kecil)
    iki c = web.rute_jupuk("/db", db)
    iki port = tulisan_dadi_utuh(sakubeng("JALUR_PANAS_PORT"))
    yen sakubeng("JALUR_PANAS_MLAKU") == "1":
        web.rute_mlaku("127.0.0.1", port)
    liyane:
        iki _siyap = web.rute_siyapake()
        iki _cathetan3 = web.http_atur_cathetan(salah)
        web.http_layani_alamat("127.0.0.1", port, nangani_kabeh)

utama()
'''

AREP = {
    "halo": ("/halo", b"Halo, iki Laras!\n"),
    "json": ("/json", b'{"kahanan":"siyap","jeneng":"Laras","angka":42}'),
    "db": ("/db", b'{"jeneng":"barang-siji","nilai":42}'),
}


async def siji_sambungan(port, dalan, pungkasan, asil, arep):
    panjaluk = (f"GET {dalan} HTTP/1.1\r\nHost: 127.0.0.1\r\n"
                f"Connection: keep-alive\r\n\r\n").encode()
    waca = nulis = None
    while time.perf_counter() < pungkasan:
        try:
            if nulis is None:
                waca, nulis = await asyncio.open_connection("127.0.0.1", port)
            wiwit = time.perf_counter()
            nulis.write(panjaluk)
            sirah_data = await waca.readuntil(b"\r\n\r\n")
            kode = int(sirah_data.split(b" ", 2)[1])
            c = sirah_data.lower()
            isi = b""
            titik = c.find(b"content-length:")
            dawa = int(c[titik + 15:c.find(b"\r\n", titik)]) if titik >= 0 else 0
            if dawa:
                isi = await waca.readexactly(dawa)
            suwene = (time.perf_counter() - wiwit) * 1000.0
            if kode != 200 or isi != arep:
                asil["galat"] += 1
                asil["contoh_galat"] = f"kode={kode} isi={isi[:80]!r}"
                return
            asil["latensi"].append(suwene)
            if b"connection: close" in c:
                nulis.close(); waca = nulis = None
                asil["sambung_maneh"] += 1
        except (asyncio.IncompleteReadError, ConnectionResetError, BrokenPipeError):
            if nulis is not None:
                nulis.close()
            waca = nulis = None
            asil["sambung_maneh"] += 1
            if asil["sambung_maneh"] > 10000:
                asil["galat"] += 1
                asil["contoh_galat"] = "sambung maneh kakehan"
                return
        except Exception as e:  # noqa: BLE001
            asil["galat"] += 1
            asil["contoh_galat"] = repr(e)
            return
    if nulis is not None:
        nulis.close()


async def mlaku(port, dalan, sambungan, suwene_detik, arep):
    asil = {"latensi": [], "galat": 0, "contoh_galat": "", "sambung_maneh": 0}
    pungkasan = time.perf_counter() + suwene_detik
    wiwit = time.perf_counter()
    await asyncio.gather(*[
        siji_sambungan(port, dalan, pungkasan, asil, arep)
        for _ in range(sambungan)])
    asil["detik_nyata"] = time.perf_counter() - wiwit
    return asil


def pekerja(args):
    port, dalan, sambungan, suwene, arep = args
    return asyncio.run(mlaku(port, dalan, sambungan, suwene, arep))


def beban(port, dalan, arep, sambungan, pemanasan, ukur, proses=2):
    bagi = [sambungan // proses + (1 if i < sambungan % proses else 0)
            for i in range(proses)]
    asil = None
    for suwene, diukur in ((pemanasan, False), (ukur, True)):
        if suwene <= 0:
            continue
        tugas = [(port, dalan, n, suwene, arep) for n in bagi]
        with mp.Pool(proses) as pool:
            perangan = pool.map(pekerja, tugas)
        if diukur:
            lat = sorted(x for p in perangan for x in p["latensi"])
            nyata = max(p["detik_nyata"] for p in perangan)

            def pct(p):
                return lat[min(len(lat) - 1, int(p / 100.0 * len(lat)))] if lat else 0.0

            asil = {
                "panjaluk": len(lat),
                "galat": sum(p["galat"] for p in perangan),
                "sambung_maneh": sum(p["sambung_maneh"] for p in perangan),
                "contoh_galat": next((p["contoh_galat"] for p in perangan
                                      if p["contoh_galat"]), ""),
                "detik_nyata": round(nyata, 3),
                "rps": round(len(lat) / nyata, 1) if nyata else 0,
                "p50_ms": round(statistics.median(lat), 3) if lat else 0,
                "p95_ms": round(pct(95), 3),
                "p99_ms": round(pct(99), 3),
                "sambungan": sambungan,
            }
    return asil


def rss_mib(pid):
    """VmRSS proses + anak langsung, MiB."""
    total_kib = 0
    pids = [pid]
    try:
        for jeneng in os.listdir("/proc"):
            if not jeneng.isdigit():
                continue
            try:
                with open(f"/proc/{jeneng}/stat") as f:
                    perangan = f.read().rsplit(") ", 1)[1].split()
                if int(perangan[1]) == pid:
                    pids.append(int(jeneng))
            except (OSError, IndexError, ValueError):
                pass
    except OSError:
        pass
    for p in pids:
        try:
            with open(f"/proc/{p}/status") as f:
                for baris in f:
                    if baris.startswith("VmRSS:"):
                        total_kib += int(baris.split()[1])
        except OSError:
            pass
    return round(total_kib / 1024.0, 1), len(pids)


def port_bebas():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def panjaluk_siji(port, dalan):
    with socket.create_connection(("127.0.0.1", port), timeout=5) as s:
        s.sendall(f"GET {dalan} HTTP/1.1\r\nHost: 127.0.0.1\r\n"
                  f"Connection: close\r\n\r\n".encode())
        data = b""
        while True:
            potongan = s.recv(65536)
            if not potongan:
                break
            data += potongan
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skenario", default="halo,json")
    ap.add_argument("--sambungan", type=int, default=20)
    ap.add_argument("--pemanasan", type=float, default=1.0)
    ap.add_argument("--ukur", type=float, default=5.0)
    ap.add_argument("--worker", type=int, default=4)
    ap.add_argument("--mlaku", action="store_true",
                    help="pakai web.rute_mlaku (cathetan dipateni sadurunge)")
    a = ap.parse_args()

    oyod = Path(__file__).resolve().parent.parent
    jowo = (os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
            or str(oyod / "asil" / "jowo"))
    skenario = [s.strip() for s in a.skenario.split(",") if s.strip()]
    for s in skenario:
        if s not in AREP:
            print(f"skenario ora dingerteni: {s}", file=sys.stderr)
            return 2

    with tempfile.TemporaryDirectory(prefix="jalur-panas-") as tmp:
        sumber = os.path.join(tmp, "server.jowo")
        binari = os.path.join(tmp, "server")
        dalan_db = os.path.join(tmp, "uji.db")
        with open(sumber, "w") as f:
            f.write(SUMBER_SERVER)
        conn = sqlite3.connect(dalan_db)
        conn.execute("CREATE TABLE barang (id INTEGER PRIMARY KEY, "
                     "jeneng TEXT, nilai INTEGER)")
        conn.execute("INSERT INTO barang VALUES (1, 'barang-siji', 42)")
        conn.commit()
        conn.close()

        wiwit_kompile = time.perf_counter()
        kompile = subprocess.run([jowo, sumber, "-o", binari],
                                 capture_output=True, text=True, timeout=300)
        if kompile.returncode != 0:
            print("kompile gagal:\n" + kompile.stdout + kompile.stderr,
                  file=sys.stderr)
            return 1
        print(json.dumps({"kompile_detik": round(
            time.perf_counter() - wiwit_kompile, 2),
            "binari_bita": os.path.getsize(binari)}))

        port = port_bebas()
        env = dict(os.environ, JALUR_PANAS_PORT=str(port),
                   JALUR_PANAS_DB=dalan_db,
                   JALUR_PANAS_MLAKU="1" if a.mlaku else "0",
                   JALUR_PANAS_WORKER=str(a.worker))
        log = open(os.path.join(tmp, "server.log"), "wb")
        server = subprocess.Popen([binari], env=env, stdout=log,
                                  stderr=subprocess.STDOUT)
        try:
            tenggat = time.time() + 15
            while True:
                if server.poll() is not None:
                    log.flush()
                    with open(os.path.join(tmp, "server.log")) as f:
                        print("server mati:\n" + f.read(), file=sys.stderr)
                    return 1
                try:
                    wangsulan = panjaluk_siji(port, "/halo")
                    break
                except OSError:
                    if time.time() > tenggat:
                        print("server ora siyap", file=sys.stderr)
                        return 1
                    time.sleep(0.05)
            sirah = wangsulan.split(b"\r\n\r\n")[0].decode("latin1")
            print(json.dumps({"sirah_halo": sirah.split("\r\n")}))
            gagal = 0
            for s in skenario:
                dalan, arep = AREP[s]
                load_wiwit = [round(x, 2) for x in os.getloadavg()]
                asil = beban(port, dalan, arep, a.sambungan,
                             a.pemanasan, a.ukur)
                rss, cacah_proses = rss_mib(server.pid)
                asil.update({"skenario": s, "dalan": dalan,
                             "rss_mib": rss, "proses": cacah_proses,
                             "load_wiwit": load_wiwit,
                             "load_pungkasan": [round(x, 2)
                                                for x in os.getloadavg()],
                             "mlaku": a.mlaku})
                print(json.dumps(asil))
                if asil["galat"] or not asil["panjaluk"]:
                    gagal = 1
            return gagal
        finally:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()
            log.close()


if __name__ == "__main__":
    sys.exit(main())
