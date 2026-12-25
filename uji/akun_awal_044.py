#!/usr/bin/env python3
"""Regresi admin awal otomatis + profil + daftar (v0.44.0).

Basis data kosong contoh-laras: migrasi membuat admin awal
otomatis dengan sandi acak yang ditampilkan sekali; login
wajib ganti sandi di /laras/profil (halaman lain diarahkan
ke profil); sandi lama ditolak sesudah diganti; pengguna
baru mendaftar sendiri tanpa seed dan tidak bisa menjadi
admin; seed ulang tidak menimpa sandi yang sudah diganti.
Origin null loopback dengan CSRF sah diterima.
"""
import http.cookiejar
import os
import re
import shutil
import signal
import socket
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
        print(f"LULUS {jeneng}", flush=True)
    else:
        GAGAL.append(jeneng)
        print(f"GAGAL {jeneng} {rinci}", flush=True)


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
    return m.group(1) if m else ""


def kirim(opener, url, isian, origin):
    data = urllib.parse.urlencode(isian).encode()
    return panjaluk(opener, url, data,
                    {"Content-Type": "application/x-www-form-urlencoded",
                     "Origin": origin})


def mlebu(opener, dhasar, jeneng, sandi, origin=None):
    _, _, html = panjaluk(opener, dhasar + "/laras/mlebu")
    return kirim(opener, dhasar + "/laras/mlebu",
                 {"jeneng": jeneng, "sandi": sandi,
                  "tandha_csrf": tandha_csrf(html)},
                 origin if origin is not None else dhasar)


def main():
    jowo = ""
    for calon in [sys.argv[1] if len(sys.argv) > 1 else "",
                  os.environ.get("JOWO_BIN", ""), os.environ.get("JOWO", "")]:
        if calon and Path(calon).is_file():
            jowo = str(Path(calon).resolve())
            break
    if not jowo:
        print("binari jowo tidak ketemu")
        return 2
    env = dict(os.environ)
    env.setdefault("JOWO_PUSTAKA", str(OYOD / "pustaka"))
    for kunci in ["LARAS_SEED_SANDI", "LARAS_ADMIN_JENENG", "LARAS_ADMIN_EMAIL"]:
        env.pop(kunci, None)
    with tempfile.TemporaryDirectory(prefix="akun-awal-044-") as tmp:
        folder = Path(tmp) / "contoh-laras"
        shutil.copytree(OYOD / "contoh-laras", folder,
                        ignore=shutil.ignore_patterns(
                            "asil", "simpen", "*.db", "*.db-wal", "*.db-shm"))
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        konfig = folder / "laras.konfig"
        konfig.write_text(re.sub(r"^port=.*$", f"port={port}",
                                 konfig.read_text(), flags=re.M))
        dhasar = f"http://127.0.0.1:{port}"

        r = subprocess.run([jowo, "laras", "migrasi"], cwd=folder, env=env,
                           capture_output=True, text=True, timeout=300)
        keluaran = r.stdout + r.stderr
        m = re.search(r"Sandi awal acak \(mung ditampilake sepisan iki\): (\S+)",
                      keluaran)
        priksa("migrasi database kosong membuat admin awal otomatis",
               r.returncode == 0 and m is not None, keluaran[-500:])
        if not m:
            print(f"akun_awal_044: {LULUS} lulus, {len(GAGAL)} gagal")
            return 1
        sandi_awal = m.group(1)
        sandi_anyar = "sandi-anyar-admin-044"

        proses = subprocess.Popen([jowo, "laras", "mlaku"], cwd=folder,
                                  env=env, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True,
                                  start_new_session=True)
        try:
            pungkasan = time.time() + 120
            while time.time() < pungkasan:
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=1):
                        break
                except OSError:
                    time.sleep(0.25)
            opener = klien()
            status, sirah, _ = mlebu(opener, dhasar, "admin", sandi_awal,
                                     origin="null")
            priksa("login admin awal Origin null diarahkan wajib ganti sandi",
                   status in (302, 303)
                   and "/laras/profil" in sirah.get("Location", ""),
                   f"status={status} location={sirah.get('Location')}")
            status, sirah, _ = panjaluk(opener, dhasar + "/dashboard")
            priksa("dashboard diarahkan ke profil sebelum sandi diganti",
                   status in (302, 303)
                   and "/laras/profil" in sirah.get("Location", ""),
                   f"status={status} location={sirah.get('Location')}")
            _, _, html = panjaluk(opener, dhasar + "/laras/profil")
            status, sirah, _ = kirim(
                opener, dhasar + "/laras/profil",
                {"jeneng": "admin", "email": "admin@contoh.id",
                 "sandi_lawas": sandi_awal, "sandi_anyar": sandi_anyar,
                 "tandha_csrf": tandha_csrf(html)}, "null")
            priksa("ganti sandi di profil berhasil, sesi dicabut",
                   status in (302, 303)
                   and "/laras/mlebu" in sirah.get("Location", ""),
                   f"status={status} location={sirah.get('Location')}")
            opener2 = klien()
            status, sirah, _ = mlebu(opener2, dhasar, "admin", sandi_awal)
            priksa("sandi awal lama ditolak sesudah diganti",
                   status in (302, 303)
                   and "/laras/mlebu" in sirah.get("Location", ""),
                   f"status={status} location={sirah.get('Location')}")
            status, sirah, _ = mlebu(opener2, dhasar, "admin", sandi_anyar)
            priksa("login sandi anyar masuk dashboard",
                   status in (302, 303)
                   and "/dashboard" in sirah.get("Location", ""),
                   f"status={status} location={sirah.get('Location')}")
            status, _, html = panjaluk(opener2, dhasar + "/laras/panganggo")
            priksa("admin membuka kelola panganggo",
                   status == 200 and "admin" in html, f"status={status}")

            # Daftar pengguna baru tanpa seed; peran admin diabaikan.
            opener3 = klien()
            _, _, html = panjaluk(opener3, dhasar + "/laras/dhaftar")
            status, sirah, _ = kirim(
                opener3, dhasar + "/laras/dhaftar",
                {"jeneng": "panganggoanyar", "email": "anyar@contoh.id",
                 "sandi": "sandi-panganggo-044", "peran": "admin",
                 "tandha_csrf": tandha_csrf(html)}, "null")
            priksa("daftar pengguna baru tanpa seed langsung masuk",
                   status in (302, 303), f"status={status}")
            status, _, _ = panjaluk(opener3, dhasar + "/laras/panganggo")
            priksa("pengguna baru tidak bisa akses kelola panganggo",
                   status == 403, f"status={status}")
            status, _, html = panjaluk(opener3, dhasar + "/laras/sapa")
            priksa("peran pengguna baru panganggo, bukan admin",
                   status == 200 and '"peran":"panganggo"' in html.replace(" ", ""),
                   f"status={status} {html[:200]}")
        finally:
            if proses.poll() is None:
                os.killpg(proses.pid, signal.SIGTERM)
                try:
                    proses.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    os.killpg(proses.pid, signal.SIGKILL)
                    proses.wait(timeout=15)

        # Seed ulang tidak menimpa sandi yang sudah diganti.
        r = subprocess.run([jowo, "laras", "seed"], cwd=folder, env=env,
                           capture_output=True, text=True, timeout=300)
        priksa("seed ulang berhasil", r.returncode == 0,
               (r.stdout + r.stderr)[-500:])
        proses = subprocess.Popen([jowo, "laras", "mlaku"], cwd=folder,
                                  env=env, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True,
                                  start_new_session=True)
        try:
            pungkasan = time.time() + 120
            while time.time() < pungkasan:
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=1):
                        break
                except OSError:
                    time.sleep(0.25)
            opener = klien()
            status, sirah, _ = mlebu(opener, dhasar, "admin", sandi_anyar)
            priksa("seed ulang tidak menimpa sandi anyar admin",
                   status in (302, 303)
                   and "/dashboard" in sirah.get("Location", ""),
                   f"status={status} location={sirah.get('Location')}")
        finally:
            if proses.poll() is None:
                os.killpg(proses.pid, signal.SIGTERM)
                try:
                    proses.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    os.killpg(proses.pid, signal.SIGKILL)
                    proses.wait(timeout=15)
    print(f"akun_awal_044: {LULUS} lulus, {len(GAGAL)} gagal")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
