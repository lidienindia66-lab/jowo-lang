#!/usr/bin/env python3
"""Regresi login/seed contoh Laras + Ruang Jowo (Jowo v0.43.0).

Menguji dari salinan bersih di folder sementara (basis data
repo asli tidak disentuh):

- server pengembangan sebelum seed membuat admin awal
  otomatis (sandi acak ditampilkan sekali di terminal),
  dan login sandi demo memang gagal generik;
- `jowo laras migrasi` lalu `jowo laras seed` membuat akun
  demo lokal contoh itu sendiri (contoh-laras: satu admin;
  contoh-ruang-jowo: sepuluh akun), ringkasan seed menyebut
  jumlah yang dibuat;
- seed kedua tidak menimpa akun lama: ringkasan menyebut
  akun sudah ada, cithakan sandi di basis data tidak berubah,
  dan login demo tetap berhasil;
- formulir login nyata dengan cookie jar: sandi salah
  kembali ke formulir dengan pesan generik, tandha CSRF salah
  ditolak 403, Origin `null` dari loopback diterima bila
  tandha CSRF sah, Origin luar ditolak 403, login benar
  dialihkan 303 ke /dashboard dan dashboard bisa dibuka.

Sandi demo hanya dibaca dari README contoh masing-masing
di skrip ini sebagai data uji lokal; skrip tidak mencetaknya.

Pakai: python3 uji/login_seed_043_e2e.py [jalur-jowo]
Binari dicari dari argumen, $JOWO_BIN/$JOWO, lalu asil/jowo.
JOWO_PUSTAKA diarahkan ke pustaka/ repo ini kecuali sudah
diatur dari lingkungan, supaya yang diuji framework repo ini.
Port server diganti port bebas di salinan sementara.
"""
import http.cookiejar
import os
import re
import shutil
import signal
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
LULUS = 0
GAGAL = []


def priksa(jeneng, kahanan, rinci=""):
    global LULUS
    if kahanan:
        LULUS += 1
        print(f"  ok    {jeneng}", flush=True)
    else:
        GAGAL.append(jeneng)
        print(f"  GAGAL {jeneng} {rinci}", flush=True)


def golek_jowo():
    for calon in [sys.argv[1] if len(sys.argv) > 1 else "",
                  os.environ.get("JOWO_BIN", ""), os.environ.get("JOWO", ""),
                  str(OYOD / "asil" / "jowo")]:
        if calon and Path(calon).is_file():
            return str(Path(calon).resolve())
    print("binari jowo tidak ketemu: beri argumen jalur atau atur JOWO_BIN")
    sys.exit(2)


def port_bebas():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class TanpaAlih(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def klien():
    jar = http.cookiejar.CookieJar()
    return urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(jar), TanpaAlih())


def panjaluk(opener, url, data=None, sirah=None):
    req = urllib.request.Request(url, data=data, headers=sirah or {})
    try:
        with opener.open(req, timeout=15) as r:
            return r.status, dict(r.headers), r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode("utf-8", "replace")


def tandha_csrf(html):
    m = re.search(r'name="tandha_csrf"[^>]*value="([^"]+)"', html)
    if not m:
        m = re.search(r'value="([^"]+)"[^>]*name="tandha_csrf"', html)
    return m.group(1) if m else ""


def lakokake(jowo, folder, argumen, env):
    r = subprocess.run([jowo, "laras"] + argumen, cwd=folder, env=env,
                       capture_output=True, text=True, timeout=300)
    return r.returncode, r.stdout + r.stderr


def miwiti_server(jowo, folder, env, port):
    # Sesi sendiri: `jowo laras mlaku` melahirkan binari
    # aplikasi + worker, jadi yang dimatikan harus grupnya,
    # bukan hanya pembungkusnya (pipe stdout ikut menggantung).
    proses = subprocess.Popen([jowo, "laras", "mlaku"], cwd=folder, env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, start_new_session=True)
    pungkasan = time.time() + 120
    while time.time() < pungkasan:
        if proses.poll() is not None:
            break
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1):
                return proses
        except OSError:
            time.sleep(0.25)
    return proses


def mandheg_server(proses):
    if proses.poll() is None:
        try:
            os.killpg(proses.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            proses.wait(timeout=15)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proses.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proses.wait(timeout=15)
    try:
        keluaran, _ = proses.communicate(timeout=10)
    except subprocess.TimeoutExpired:
        keluaran = ""
    return keluaran or ""


def cithakan_sandi(db, jeneng):
    with sqlite3.connect(db) as sambung:
        baris = sambung.execute(
            "SELECT sandi_cithakan FROM laras_panganggo WHERE jeneng = ?",
            (jeneng,)).fetchone()
    return baris[0] if baris else ""


def uji_contoh(jowo, env, jeneng_contoh, pangguna, sandi, ringkesan_gawe,
               ringkesan_maneh, db_jeneng):
    print(f"== {jeneng_contoh}", flush=True)
    with tempfile.TemporaryDirectory(prefix="login-seed-043-") as tmp:
        folder = Path(tmp) / jeneng_contoh
        shutil.copytree(OYOD / jeneng_contoh, folder,
                        ignore=shutil.ignore_patterns(
                            "asil", "simpen", "*.db", "*.db-wal", "*.db-shm",
                            "__pycache__"))
        port = port_bebas()
        konfig = folder / "laras.konfig"
        isi = re.sub(r"^port=.*$", f"port={port}", konfig.read_text(),
                     flags=re.M)
        konfig.write_text(isi)
        dhasar = f"http://127.0.0.1:{port}"

        # 1. Server sebelum seed: peringatan urutan + login gagal.
        proses = miwiti_server(jowo, folder, env, port)
        try:
            opener = klien()
            status, _, html = panjaluk(opener, dhasar + "/laras/mlebu")
            tandha = tandha_csrf(html)
            data = urllib.parse.urlencode(
                {"jeneng": pangguna, "sandi": sandi,
                 "tandha_csrf": tandha}).encode()
            status_gagal, sirah, _ = panjaluk(
                opener, dhasar + "/laras/mlebu", data,
                {"Content-Type": "application/x-www-form-urlencoded",
                 "Origin": dhasar})
            priksa("login sebelum seed kembali ke formulir",
                   status_gagal in (302, 303)
                   and "/laras/mlebu" in sirah.get("Location", ""),
                   f"status={status_gagal} location={sirah.get('Location')}")
        finally:
            keluaran = mandheg_server(proses)
        priksa("admin awal otomatis dibuat sebelum seed (sandi acak sekali)",
               "admin awal digawe" in keluaran
               and "Sandi awal acak" in keluaran,
               keluaran[-400:])

        # 2. Migrasi lalu seed, dua kali; seed tidak menimpa.
        kode, keluaran = lakokake(jowo, folder, ["migrasi"], env)
        priksa("migrasi berhasil", kode == 0, keluaran[-400:])
        kode, keluaran = lakokake(jowo, folder, ["seed"], env)
        priksa("seed pertama membuat akun demo contoh ini",
               kode == 0 and ringkesan_gawe in keluaran, keluaran[-400:])
        db = folder / db_jeneng
        cithakan1 = cithakan_sandi(db, pangguna)
        priksa("akun demo tersimpan dengan cithakan sandi",
               len(cithakan1) > 20)
        kode, keluaran = lakokake(jowo, folder, ["seed"], env)
        priksa("seed kedua menyebut akun sudah ada, tidak ditimpa",
               kode == 0 and ringkesan_maneh in keluaran, keluaran[-400:])
        priksa("cithakan sandi tidak berubah oleh seed kedua",
               cithakan_sandi(db, pangguna) == cithakan1)

        # 3. Formulir login nyata dengan cookie jar.
        proses = miwiti_server(jowo, folder, env, port)
        try:
            opener = klien()
            status, _, html = panjaluk(opener, dhasar + "/laras/mlebu")
            tandha = tandha_csrf(html)
            priksa("formulir login memberi tandha CSRF",
                   status == 200 and bool(tandha), f"status={status}")

            def mlebu(sandi_coba, tandha_coba, asal):
                data = urllib.parse.urlencode(
                    {"jeneng": pangguna, "sandi": sandi_coba,
                     "tandha_csrf": tandha_coba}).encode()
                return panjaluk(
                    opener, dhasar + "/laras/mlebu", data,
                    {"Content-Type": "application/x-www-form-urlencoded",
                     "Origin": asal})

            status, sirah, _ = mlebu("sandi-salah-uji", tandha, dhasar)
            priksa("sandi salah kembali ke formulir login",
                   status in (302, 303)
                   and "/laras/mlebu" in sirah.get("Location", ""),
                   f"status={status} location={sirah.get('Location')}")
            status, _, html = panjaluk(opener, dhasar + "/laras/mlebu")
            priksa("pesan gagal generik, tidak membedakan sebab",
                   "Jeneng utawa sandi kliru" in html)
            tandha = tandha_csrf(html) or tandha

            status, _, _ = mlebu(sandi, "tandha-kliru-uji", dhasar)
            priksa("tandha CSRF salah ditolak 403", status == 403,
                   f"status={status}")

            status, sirah, _ = mlebu(sandi, tandha, "https://contoh-luar.invalid")
            priksa("Origin luar ditolak 403 walau CSRF sah",
                   status == 403, f"status={status}")

            status, sirah, _ = mlebu(sandi, tandha, "null")
            priksa("Origin null loopback + CSRF sah: login dialihkan",
                   status in (302, 303)
                   and sirah.get("Location", "").endswith("/dashboard"),
                   f"status={status} location={sirah.get('Location')}")
            status, _, html = panjaluk(opener, dhasar + "/dashboard")
            priksa("dashboard terbuka sesudah login", status == 200,
                   f"status={status}")
        finally:
            mandheg_server(proses)
        priksa("proses server dibersihkan", proses.poll() is not None)


def main():
    jowo = golek_jowo()
    env = dict(os.environ)
    env.setdefault("JOWO_PUSTAKA", str(OYOD / "pustaka"))
    # Sandi demo lokal masing-masing contoh (README contohnya).
    uji_contoh(jowo, env, "contoh-laras", "admin", "sandi-admin-contoh",
               "akun admin lokal digawe", "akun admin wis ana lan ora ditimpa",
               "laras.db")
    uji_contoh(jowo, env, "contoh-ruang-jowo", "admin",
               "sandi-admin-ruang-jowo",
               "10 akun demo lokal digawe, 0 akun wis ana",
               "0 akun demo lokal digawe, 10 akun wis ana",
               "ruang-jowo.db")
    print(f"login_seed_043: {LULUS} lulus, {len(GAGAL)} gagal")
    if GAGAL:
        print("gagal:", "; ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
