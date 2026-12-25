#!/usr/bin/env python3
"""Uji end-to-end backend_lengkap.

Binari fixture dikompile kabeh.py memakai binari bootstrap
backend asli lalu diteruskan sebagai argumen.
Pakai: python3 uji/backend_e2e.py /tmp/backend_lengkap
"""
import http.client, json, os, socket, subprocess, sys, tempfile, threading, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIN = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/backend_lengkap").resolve()

def port_bebas():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); return s.getsockname()[1]

class Server:
    def __init__(self, port, data):
        env = dict(os.environ, PORT=str(port), DATA_JOWO=str(data), STATIS_JOWO=str(ROOT / "uji/fixtures/contoh-lama/statis"))
        self.port, self.p = port, subprocess.Popen([str(BIN)], cwd=ROOT, env=env,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for _ in range(100):
            try:
                with socket.create_connection(("127.0.0.1", port), .1): return
            except OSError: time.sleep(.05)
        raise RuntimeError("server tidak hidup")
    def stop(self):
        self.p.terminate(); self.p.wait(timeout=5)
    def req(self, method, path, body=None, headers=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        c.request(method, path, body=body, headers=headers or {})
        r = c.getresponse(); data = r.read(); h = {k.lower(): v for k, v in r.getheaders()}
        c.close(); return r.status, h, data

def cek(nama, syarat, detail=""):
    if not syarat: raise AssertionError(f"{nama}: {detail}")
    print("OK", nama)

def main():
    port = port_bebas()
    with tempfile.TemporaryDirectory() as td:
        data = Path(td) / "data/catatan.json"
        s = Server(port, data)
        try:
            st,h,b = s.req("GET", "/api/salam?nama=Arin+Cantik%21")
            cek("GET query", st == 200 and json.loads(b)["pesan"] == "Halo, Arin Cantik!!", b)
            st,h,b = s.req("GET", "/api/panganggo/42")
            cek("parameter rute", st == 200 and json.loads(b) == {"id":"42"}, b)
            st,h,b = s.req("GET", "/api/header", headers={"X-Jowo":"sugeng", "Cookie":"a=1; sesi=abc123"})
            cek("header+kuki", json.loads(b) == {"x_jowo":"sugeng","sesi":"abc123"}, b)
            payload = {"nama":"Arin \"Cantik\"","umur":20,"aktif":True,"pesan":"x"*9000,
                       "jeru":{"daftar":[1,2,{"ok":None}]}}
            mentah = json.dumps(payload).encode()
            st,h,b = s.req("POST", "/api/json", mentah, {"Content-Type":"application/json"})
            j = json.loads(b)
            cek("POST JSON >8KiB", st == 200 and j["nama"] == payload["nama"] and j["umur"] == 20
                and j["aktif"] is True and j["dawa_isi"] == len(mentah), b[:300])
            st,h,b = s.req("POST", "/api/json", b'{"rusak":}', {"Content-Type":"application/json"})
            cek("JSON rusak 400", st == 400, b)
            st,h,b = s.req("POST", "/api/form", b"nama=Arin+Cantik&kutha=Yogyakarta%21",
                           {"Content-Type":"application/x-www-form-urlencoded"})
            cek("POST form", json.loads(b) == {"nama":"Arin Cantik","kutha":"Yogyakarta!"}, b)
            # Chunked sungguhan lewat socket mentah.
            body = b'{"nama":"Chunk","umur":7,"aktif":false}'
            with socket.create_connection(("127.0.0.1", port), 5) as c:
                c.sendall(b"POST /api/json HTTP/1.1\r\nHost: x\r\nContent-Type: application/json\r\nTransfer-Encoding: chunked\r\nConnection: close\r\n\r\n")
                for potong in (body[:10], body[10:]):
                    c.sendall(f"{len(potong):x}\r\n".encode()+potong+b"\r\n")
                c.sendall(b"0\r\nX-Trailer: ya\r\n\r\n")
                balas = b""
                while True:
                    x = c.recv(4096)
                    if not x: break
                    balas += x
            cek("chunked", b" 200 " in balas and b'"nama":"Chunk"' in balas, balas)
            st,h,b = s.req("GET", "/statis/app.css")
            cek("statis MIME", st == 200 and h["content-type"].startswith("text/css") and b"font-family" in b, (h,b))
            st,h,b = s.req("GET", "/statis/data.bin")
            cek("statis biner", st == 200 and b == bytes(range(256)), (st,len(b)))
            st,h,b = s.req("GET", "/statis/%2e%2e/%2e%2e/README.md")
            cek("traversal ditolak", st == 403, (st,b))
            st,h,b = s.req("GET", "/ora-ana"); cek("404", st == 404, b)
            st,h,b = s.req("DELETE", "/api/json"); cek("405", st == 405, b)
            st,h,b = s.req("GET", "/alih")
            cek("redirect", st == 302 and h.get("location") == "/api/salam?nama=Arin", h)
            with socket.create_connection(("127.0.0.1", port), 5) as c:
                c.sendall(b"POST /api/json HTTP/1.1\r\nHost: x\r\nContent-Length: 1048577\r\n\r\n")
                balas = c.recv(4096)
            cek("batas body 413", b" 413 " in balas, balas[:100])
            hasil = {}
            def lambat(): hasil["lambat"] = s.req("GET", "/lambat")
            t = threading.Thread(target=lambat); mulai=time.monotonic(); t.start(); time.sleep(.1)
            st,h,b = s.req("GET", "/api/salam?nama=Cepet"); cepat=time.monotonic()-mulai
            cek("concurrency", st == 200 and cepat < .8 and t.is_alive(), cepat)
            t.join(); cek("request lambat rampung", hasil["lambat"][0] == 200)
            st,h,b = s.req("POST", "/api/catatan", json.dumps({"nama":"Arin","pesan":"tetep ana"}).encode(),
                           {"Content-Type":"application/json"})
            cek("simpan persisten", st == 201 and data.is_file(), b)
        finally:
            s.stop()
        s = Server(port, data)
        try:
            st,h,b = s.req("GET", "/api/catatan")
            cek("persistensi restart", st == 200 and json.loads(b)["pesan"] == "tetep ana", b)
        finally:
            s.stop()
    print("KABEH LULUS")

if __name__ == "__main__": main()
