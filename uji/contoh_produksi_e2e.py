#!/usr/bin/env python3
"""E2E contoh produksi v0.23.0, persis berkas yang dikirim ke pengguna.

uji/fixtures/contoh-lama/produksi_lokal dijalankan sungguhan di 127.0.0.1: pangaturan
rusak gagal di awal tanpa nilai sakubeng di pesannya, terus-sambung
satu soket untuk /, /sehat, /metrik, catatan tersimpan, unggahan
2 MiB mengalir utuh, Origin asing ditolak, log JSON tanpa query, dan
SIGTERM berhenti rapi kode 0. uji/fixtures/contoh-lama/produksi_postgres dikompile bila
pustaka layanan ada, dan dijalankan dua kali melawan cluster
PostgreSQL sementara (soket Unix saja, tanpa TCP, tanpa kredensial di
berkas ini) bila server dan libpq ada: migrasi baru lalu idempoten.
Yang prasyaratnya hilang DILEWATI dengan sebab, bukan dihitung lulus.

Jalankan: python3 uji/contoh_produksi_e2e.py [jalur-jowo]
"""
import hashlib
import http.client
import json
import os
import pwd
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.parse
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))
for _k in ("JOWO_DALAN", "JOWO_PUSTAKA", "WOJO_DALAN", "WOJO_PUSTAKA"):
    ENV.pop(_k, None)
GAGAL, CACAH = [], 0
PENANDA = "penanda-query-uji-contoh"


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK   " if kahanan else "GAGAL") + f" {jeneng}"
          + ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def port_kosong():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def kompile(sumber, tujuan):
    r = subprocess.run([str(JOWO), str(OYOD / sumber), "-o", str(tujuan)],
                       cwd=OYOD, env=ENV, capture_output=True, text=True, timeout=300)
    return r


def pustaka_ana(soname):
    wadhah = ("/usr/lib", "/usr/lib64", "/lib", "/lib64",
              "/usr/lib/x86_64-linux-gnu", "/lib/x86_64-linux-gnu",
              "/usr/lib/aarch64-linux-gnu", "/lib/aarch64-linux-gnu")
    if any((Path(d) / soname).exists() for d in wadhah):
        return True
    try:
        weton = subprocess.run(["ldconfig", "-p"], capture_output=True, text=True).stdout
        return any(b.strip().startswith(soname) for b in weton.splitlines())
    except OSError:
        return False


def uji_lokal(sementara):
    binari = sementara / "produksi_lokal"
    r = kompile("uji/fixtures/contoh-lama/produksi_lokal/utama.jowo", binari)
    priksa("contoh lokal terkompile", r.returncode == 0 and binari.is_file(),
           r.stdout + r.stderr)
    if r.returncode != 0:
        return
    r = subprocess.run([str(binari)], env=dict(ENV, PORT="wolung-ewu-xyz"),
                       capture_output=True, text=True, timeout=30)
    priksa("PORT rusak gagal di awal, nilai tidak dicetak",
           r.returncode == 2 and "PORT" in r.stderr and "wolung-ewu-xyz" not in r.stderr,
           f"kode={r.returncode} {r.stdout} {r.stderr}")

    port = port_kosong()
    data = sementara / "data"
    log = sementara / "lokal.log"
    lingkungan = dict(ENV, PORT=str(port), DATA_JOWO=str(data))
    with open(log, "w") as metu:
        proses = subprocess.Popen([str(binari)], stdout=metu,
                                  stderr=subprocess.STDOUT, env=lingkungan)
    try:
        siyap = False
        for _ in range(200):
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                    siyap = True
                    break
            except OSError:
                if proses.poll() is not None:
                    break
                time.sleep(0.05)
        priksa("contoh lokal hidup di 127.0.0.1", siyap, log.read_text())
        if not siyap:
            return
        sambungan = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        sambungan.request("GET", "/")
        w = sambungan.getresponse()
        isi = w.read().decode()
        priksa("GET / UI Indonesia", w.status == 200
               and "Produksi lokal Jowo" in isi and "Catatan baru" in isi, isi[:400])
        tandha = w.getheader("X-Request-Id") or ""
        priksa("tandha panjaluk buatan server", tandha.startswith("jowo-"), tandha)
        # Soket yang sama: ini terus-sambung, bukan sambungan baru.
        sambungan.request("GET", f"/sehat?x={PENANDA}")
        w = sambungan.getresponse()
        kahanan = json.loads(w.read())
        priksa("/sehat 200 sehat+siyap di soket yang sama",
               w.status == 200 and kahanan.get("sehat") is True
               and kahanan.get("siyap") is True, str(kahanan))
        sambungan.request("GET", "/metrik")
        w = sambungan.getresponse()
        metrik = json.loads(w.read())
        priksa("/metrik menghitung permintaan",
               w.status == 200 and metrik.get("panjaluk", 0) >= 2
               and "saben_kode" in metrik, str(metrik))
        awak = urllib.parse.urlencode({"isi": "Catatan uji contoh"}).encode()
        sambungan.request("POST", "/api/catatan", awak,
                          {"Content-Type": "application/x-www-form-urlencoded"})
        w = sambungan.getresponse()
        priksa("POST catatan 201", w.status == 201, w.read().decode())
        sambungan.request("GET", "/api/catatan")
        w = sambungan.getresponse()
        priksa("catatan tersimpan di berkas lokal",
               w.status == 200 and "Catatan uji contoh" in w.read().decode()
               and (data / "catatan.txt").is_file())
        sambungan.request("POST", "/api/catatan", awak,
                          {"Content-Type": "application/x-www-form-urlencoded",
                           "Origin": "http://asal-lain.example"})
        w = sambungan.getresponse()
        w.read()
        priksa("Origin asing ditolak 403", w.status == 403, str(w.status))
        unggahan = bytes(range(256)) * 8192  # persis 2 MiB, > 1 MiB memori
        sambungan.request("POST", "/api/unggah", unggahan,
                          {"Content-Type": "application/octet-stream"})
        w = sambungan.getresponse()
        asil = json.loads(w.read())
        berkas = list((data / "unggahan").glob("*.bin")) if (data / "unggahan").is_dir() else []
        priksa("unggahan 2 MiB mengalir utuh",
               w.status == 201 and asil.get("ukuran") == len(unggahan)
               and len(berkas) == 1
               and hashlib.sha256(berkas[0].read_bytes()).hexdigest()
               == hashlib.sha256(unggahan).hexdigest(), str(asil))
        sambungan.close()
    finally:
        if proses.poll() is None:
            proses.send_signal(signal.SIGTERM)
        try:
            kode = proses.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proses.kill()
            kode = proses.wait()
    isi_log = log.read_text()
    priksa("SIGTERM mandheg rapi kode 0",
           kode == 0 and "Mandheg rapi rampung" in isi_log, f"kode={kode}\n{isi_log}")
    baris_json = []
    for baris in isi_log.splitlines():
        baris = baris.strip()
        if baris.startswith("{"):
            try:
                baris_json.append(json.loads(baris))
            except ValueError:
                pass
    priksa("log JSON per permintaan tanpa query",
           len(baris_json) >= 5 and PENANDA not in isi_log
           and all("tandha_panjaluk" in b and "kode" in b for b in baris_json),
           isi_log)


def golek_server_postgres():
    calon = []
    if os.environ.get("JOWO_UJI_POSTGRES_BIN"):
        calon.append(Path(os.environ["JOWO_UJI_POSTGRES_BIN"]))
    calon += sorted(Path("/usr/lib/postgresql").glob("*/bin"), reverse=True)
    initdb = shutil.which("initdb", path=ENV["PATH"])
    if initdb:
        calon.append(Path(initdb).parent)
    for wadhah in calon:
        if all((wadhah / alat).is_file() for alat in ("initdb", "pg_ctl", "postgres")):
            return wadhah
    return None


def uji_postgres(sementara):
    kurang = [s for s in ("libssl.so.3", "libcrypto.so.3", "libsqlite3.so.0",
                          "libargon2.so.1") if not pustaka_ana(s)]
    if kurang:
        print(f"LEWATI contoh PostgreSQL: pustaka layanan hilang {', '.join(kurang)}")
        return
    binari = sementara / "produksi_postgres"
    r = kompile("uji/fixtures/contoh-lama/produksi_postgres/utama.jowo", binari)
    priksa("contoh PostgreSQL terkompile", r.returncode == 0 and binari.is_file(),
           r.stdout + r.stderr)
    if r.returncode != 0:
        return
    server = golek_server_postgres()
    if server is None or not pustaka_ana("libpq.so.5"):
        print("LEWATI contoh PostgreSQL jalan: server PostgreSQL atau libpq.so.5 tidak ada")
        return
    pangguna = None
    if os.geteuid() == 0:
        for jeneng in ("postgres", "nobody"):
            try:
                pangguna = pwd.getpwnam(jeneng)
                break
            except KeyError:
                continue
        if pangguna is None:
            print("LEWATI contoh PostgreSQL jalan: root tanpa pengguna postgres/nobody")
            return
    oyod = sementara / "cluster"
    data, soket = oyod / "data", oyod / "soket"
    soket.mkdir(parents=True)
    sementara.chmod(0o755)
    if pangguna:
        for dalan in (oyod, soket):
            os.chown(dalan, pangguna.pw_uid, pangguna.pw_gid)
    opsi = ({"user": pangguna.pw_uid, "group": pangguna.pw_gid, "extra_groups": []}
            if pangguna else {})
    lingkungan = dict(ENV, LC_ALL="C.UTF-8")
    # Cluster uji sekali pakai: soket Unix saja (listen_addresses
    # kosong di bawah), jadi trust di sini tidak membuka jaringan.
    # Server sungguhan tetap urusan operator; contohnya sendiri tidak
    # memuat kredensial apa pun.
    r = subprocess.run([str(server / "initdb"), "-D", str(data), "-U", "jowo_contoh",
                        "-E", "UTF8", "--auth=trust"],
                       env=lingkungan, capture_output=True, text=True, timeout=120, **opsi)
    priksa("cluster PostgreSQL sementara dibuat", r.returncode == 0,
           r.stdout[-1000:] + r.stderr[-1000:])
    if r.returncode != 0:
        return
    port = port_kosong()
    with open(data / "postgresql.conf", "a") as f:
        f.write(f"\nlisten_addresses = ''\nport = {port}\n"
                f"unix_socket_directories = '{soket}'\n")
    if pangguna:
        os.chown(data / "postgresql.conf", pangguna.pw_uid, pangguna.pw_gid)
    r = subprocess.run([str(server / "pg_ctl"), "-D", str(data), "-l",
                        str(oyod / "server.log"), "-w", "-t", "30", "start"],
                       env=lingkungan, capture_output=True, text=True, timeout=60, **opsi)
    priksa("cluster PostgreSQL sementara hidup", r.returncode == 0,
           r.stdout + r.stderr)
    if r.returncode != 0:
        return
    try:
        alamat = f"host={soket} port={port} dbname=postgres user=jowo_contoh"
        lingkungan_contoh = dict(ENV, JOWO_DATABASE_URL=alamat)
        lingkungan_contoh.pop("DATABASE_URL", None)
        siji = subprocess.run([str(binari)], env=lingkungan_contoh,
                              capture_output=True, text=True, timeout=60)
        priksa("contoh PostgreSQL jalan pertama: migrasi baru + rerembugan",
               siji.returncode == 0 and "Migrasi: 1=1 2=1" in siji.stdout
               and "Tersimpan 1 baris" in siji.stdout
               and "Catatan contoh produksi PostgreSQL" in siji.stdout,
               siji.stdout + siji.stderr)
        loro = subprocess.run([str(binari)], env=lingkungan_contoh,
                              capture_output=True, text=True, timeout=60)
        priksa("contoh PostgreSQL jalan kedua: migrasi idempoten",
               loro.returncode == 0 and "Migrasi: 1=0 2=0" in loro.stdout
               and "Rampung." in loro.stdout, loro.stdout + loro.stderr)
    finally:
        subprocess.run([str(server / "pg_ctl"), "-D", str(data), "-w", "-t", "30",
                        "-m", "fast", "stop"],
                       env=lingkungan, capture_output=True, text=True, timeout=60, **opsi)


def main():
    if not JOWO.is_file():
        print(f"contoh_produksi_e2e: jowo tidak ada di {JOWO}")
        return 1
    with tempfile.TemporaryDirectory(prefix="contoh-produksi-") as t:
        sementara = Path(t)
        uji_lokal(sementara)
        uji_postgres(sementara)
    print(f"\ncontoh_produksi_e2e: {CACAH - len(GAGAL)}/{CACAH} lulus"
          + (f", GAGAL: {', '.join(GAGAL)}" if GAGAL else ""))
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
