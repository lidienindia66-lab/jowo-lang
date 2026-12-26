#!/usr/bin/env python3
"""E2E cache pid runtime + invalidasi cabang v0.32.0.

Induk mbukak database dhisik (cache pid runtime kebak lan
sambungan pool parkir kanthi tandha pid induk), banjur
server web cabang 2 worker. Saben worker kudu:
- nglaporake pid-e dhewe liwat sistem.pid(), dudu pid induk
  (cache pid disegerake ing anak web_os_cabang);
- query database kanthi bener liwat sambungane dhewe,
  dudu sambungan SQLite warisan induk (penjaga pid pool
  nolak entri warisan amarga pid wis beda).

Yen cache pid ora diinvalidasi, worker katon nganggo pid
induk lan uji iki gagal.

Lakokake: python3 uji/pid_cabang_032_e2e.py [jalur-jowo]
"""
import http.client
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN",
                   os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo"))
ENV = dict(os.environ)
if "JOWO_PUSTAKA" not in ENV:
    ENV["JOWO_PUSTAKA"] = str(OYOD / "pustaka")
if "JOWO_DALAN" not in ENV:
    ENV["JOWO_DALAN"] = str(OYOD / "pustaka")

PROGRAM = r'''
nganggo web
nganggo layanan
nganggo data
nganggo sistem

iki jalur = sakubeng("UJI_DB_CABANG")

fungsi pangolah(klien: sambungan, p: panjaluk):
    iki nilai = "?"
    cocogake layanan.takon_panyimpen_typed(sakubeng("UJI_DB_CABANG"), "SELECT nilai FROM sel WHERE id = ?", [data.json_saka_utuh(1)]):
        Kasil(baris):
            yen dawa(baris) > 0:
                cocogake data.json_isine_tulisan(baris[0][0]):
                    Ana(teks):
                        nilai = teks
                    OraAna:
                        nilai = "kosong"
        Kliru(e):
            nilai = "galat:" + e
    web.rute_wangsulan(klien, 200, "text/plain", dadi_tulisan(sistem.pid()) + " " + nilai)

# Induk: isi cache pid + parkir sambungan pool sadurunge cabang.
cocogake layanan.bukak_panyimpen(jalur):
    Kasil(db):
        iki kosong: dhaptar<tulisan> = []
        iki _a = layanan.lakokake(db, "CREATE TABLE sel (id INTEGER PRIMARY KEY, nilai TEXT)", kosong)
        iki _b = layanan.lakokake(db, "INSERT INTO sel VALUES (1, 'kopi')", kosong)
        iki _t = layanan.tutup_panyimpen(db)
    Kliru(e):
        nulis_galat("galat bukak induk: " + e)
        metu(1)

nulis "INDUK " + dadi_tulisan(sistem.pid())
iki _w = web.http_atur_worker(2)
iki _r = web.rute_jupuk("/pid", pangolah)
web.rute_mlaku("127.0.0.1", tulisan_dadi_utuh(sakubeng("UJI_PORT")))
'''


def port_bebas():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    gagal = []
    with tempfile.TemporaryDirectory() as tmp:
        w = Path(tmp)
        (w / "utama.jowo").write_text(PROGRAM)
        r = subprocess.run(
            [str(JOWO), "kompile", str(w / "utama.jowo"),
             "-o", str(w / "server"), "--target", "linux-x86_64"],
            capture_output=True, text=True, env=ENV, timeout=300)
        if r.returncode != 0:
            print("GAGAL kompile", r.stdout, r.stderr)
            sys.exit(1)
        port = port_bebas()
        env = dict(ENV, UJI_DB_CABANG=str(w / "uji.db"),
                   UJI_PORT=str(port))
        proc = subprocess.Popen(
            [str(w / "server")], stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, env=env,
            start_new_session=True)
        try:
            induk = None
            tenggat = time.time() + 30
            while time.time() < tenggat and induk is None:
                baris = proc.stdout.readline()
                if not baris:
                    break
                if baris.startswith("INDUK "):
                    induk = int(baris.split()[1])
            if induk is None:
                gagal.append("induk-ora-nglaporake-pid")
                print("GAGAL induk ora nglaporake pid")
            else:
                print(f"ok induk pid={induk}")
                pids = set()
                for i in range(40):
                    try:
                        conn = http.client.HTTPConnection(
                            "127.0.0.1", port, timeout=5)
                        conn.request("GET", "/pid")
                        resp = conn.getresponse()
                        isi = resp.read().decode()
                        conn.close()
                    except OSError as e:
                        if pids:
                            gagal.append(f"sambungan-{i}")
                            print(f"GAGAL sambungan {i}: {e}")
                        time.sleep(0.2)
                        continue
                    perangan = isi.split()
                    if resp.status != 200 or len(perangan) != 2 \
                            or perangan[1] != "kopi":
                        gagal.append(f"wangsulan-{i}")
                        print(f"GAGAL wangsulan {i}: {resp.status} {isi!r}")
                        continue
                    pids.add(int(perangan[0]))
                print(f"pid worker: {sorted(pids)}")
                if induk in pids:
                    gagal.append("worker-nganggo-pid-induk")
                    print("GAGAL worker nganggo pid induk "
                          "(cache pid ora diinvalidasi)")
                elif pids:
                    print("ok worker pid dhewe + query bener")
                else:
                    gagal.append("ora-ana-wangsulan")
        finally:
            try:
                os.killpg(proc.pid, signal.SIGTERM)
                proc.wait(timeout=10)
            except Exception:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except Exception:
                    pass
    if gagal:
        print(f"GAGAL {len(gagal)}: {', '.join(gagal)}")
        sys.exit(1)
    print("KABEH LULUS pid_cabang_032")


if __name__ == "__main__":
    main()
