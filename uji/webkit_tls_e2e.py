#!/usr/bin/env python3
"""Uji TLS WebKitGTK jowo di Xvfb.

Server HTTPS loopback dengan sertifikat self-signed (openssl, dibuat
sementara di folder uji) harus DITOLAK dulu dengan halaman galat Jowo,
lalu hanya terbuka sesudah terusake_sertifikat_lokal() eksplisit.
Dengan --umum URL, situs umum bersertifikat buruk itu harus tetap
 ditolak dan terusake_sertifikat_lokal() false. Dengan --valid URL,
 sesudah itu HTTPS valid itu juga dibuka (butuh
jaringan; tanpa flag ini tidak ada jaringan luar yang disentuh).

Pakai: python3 uji/webkit_tls_e2e.py [jalur-jowo] [--valid https://example.com/]
"""
import os
import shutil
import ssl
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARGS = [a for a in sys.argv[1:]]
VALID = ""
UMUM = ""
if "--umum" in ARGS:
    i = ARGS.index("--umum")
    UMUM = ARGS[i + 1]
    del ARGS[i:i + 2]
if "--valid" in ARGS:
    i = ARGS.index("--valid")
    VALID = ARGS[i + 1]
    del ARGS[i:i + 2]
JOWO = Path(ARGS[0] if ARGS else os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or ROOT / "asil/jowo").resolve()
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        isi = (b"<!doctype html><html><head><meta charset='utf-8'>"
               b"<link rel='icon' href='data:,'><title>Lokal Aman</title></head>"
               b"<body><h1>TLS-LOKAL-42</h1></body></html>")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(isi)))
        self.end_headers()
        self.wfile.write(isi)

    def log_message(self, *a):
        pass


def cek(nama, syarat, detail=""):
    if not syarat:
        raise AssertionError(f"{nama}: {detail}")
    print("OK", nama)


def main():
    if not shutil.which("xvfb-run") or not shutil.which("openssl"):
        print("LEWATI TLS: Xvfb/openssl ora ana")
        return
    if not any((Path(d) / "libwebkit2gtk-4.1.so.0").exists() for d in
               ("/usr/lib", "/usr/lib64", "/lib", "/lib64",
                "/usr/lib/x86_64-linux-gnu", "/lib/x86_64-linux-gnu",
                "/usr/lib/aarch64-linux-gnu", "/lib/aarch64-linux-gnu")):
        print("LEWATI TLS: libwebkit2gtk-4.1.so.0 ora ana ing mesin iki")
        return
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        subprocess.run(
            ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
             "-keyout", str(td / "kunci.pem"), "-out", str(td / "sertifikat.pem"),
             "-days", "2", "-subj", "/CN=localhost",
             "-addext", "subjectAltName=IP:127.0.0.1,DNS:localhost"],
            check=True, capture_output=True)
        konteks = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        konteks.load_cert_chain(td / "sertifikat.pem", td / "kunci.pem")
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        server.socket = konteks.wrap_socket(server.socket, server_side=True)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        server_umum = None
        umum = UMUM
        try:
            binari = td / "webkit_tls_uji"
            r = subprocess.run([str(JOWO), str(ROOT / "uji/webkit_tls_uji.jowo"),
                                "-o", str(binari)],
                               cwd=ROOT, env=ENV, text=True, capture_output=True)
            cek("kompile uji TLS", r.returncode == 0, r.stdout + r.stderr)
            env = {**ENV,
                   "WEBKIT_TLS_URL": f"https://127.0.0.1:{server.server_address[1]}/",
                   "WEBKIT_TLS_TAHAP": str(td / "tahap.txt"),
                   "WEBKIT_TLS_VALID": VALID,
                   "WEBKIT_TLS_UMUM": umum,
                   # Loopback tidak boleh lewat proxy mesin uji.
                   "no_proxy": "localhost,127.0.0.1,::1," + umum.split("/")[2].split(":")[0] if umum else "localhost,127.0.0.1,::1",
                   "NO_PROXY": "localhost,127.0.0.1,::1," + umum.split("/")[2].split(":")[0] if umum else "localhost,127.0.0.1,::1"}
            r = subprocess.run(
                ["xvfb-run", "-a", "-s", "-screen 0 1024x768x24", str(binari)],
                cwd=ROOT, env=env, text=True, capture_output=True, timeout=90)
            out = r.stdout
            print(out)
            if r.stderr.strip():
                print("STDERR:", r.stderr[-2000:])
            cek("proses keluar sendiri", r.returncode == 0 and "TIMEOUT" not in out, out)
            cek("self-signed ditolak dulu",
                "TLS-DITOLAK: galat host=127.0.0.1" in out and "lokal=bener" in out, out)
            cek("flags CA tidak dikenal", "ora dikenal" in out, out)
            cek("halaman galat Jowo", "KACA-TLS: Sertifikat TLS ora bisa dipercaya|true" in out, out)
            cek("lanjut lokal eksplisit", "TERUS-LOKAL: bener" in out or "TERUS-LOKAL: true" in out, out)
            cek("lokal terbuka sesudahnya", "LOKAL-RAMPUNG:" in out and "200" in out, out)
            cek("isi lokal asli", "ISI-LOKAL: Lokal Aman|TLS-LOKAL-42" in out, out)
            if umum:
                cek("situs umum buruk ditolak", "UMUM-DITOLAK:" in out and "lokal=salah" in out, out)
                cek("tanpa bypass umum", "TERUS-UMUM: false" in out, out)
            if VALID:
                cek("HTTPS valid", "VALID-RAMPUNG:" in out, out)
            print("TLS KABEH LULUS")
        finally:
            server.shutdown()
            if server_umum:
                server_umum.shutdown()


if __name__ == "__main__":
    main()
