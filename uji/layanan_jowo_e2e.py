#!/usr/bin/env python3
"""E2E conto layanan_aman ing .jowo liwat jowo sungguhan.

Beda karo uji/layanan_e2e.py (program uji layanan), uji iki
ngompile uji/fixtures/contoh-lama/layanan_aman/utama.jowo nganggo jowo, gawe
sertifikat self-signed nganggo openssl ing folder sementara, banjur
nguji loopback HTTPS sungguhan: sertifikat kaverifikasi klien,
ndhaftar/mlebu (Argon2id + SQLite berparameter + kuki sesi Secure),
jeneng injection lan HTML, unggahan multipart sing kudu mlebu,
dhaptar unggahan saka SQLite, WebSocket echo ing ndhuwur TLS, metu.

Jalankan: python3 uji/layanan_jowo_e2e.py [jalur-jowo]
Binari utama dari argumen, JOWO_BIN/JOWO, atau asil/jowo.
Butuh: openssl CLI, libssl.so.3, libcrypto.so.3,
libsqlite3.so.0, libargon2.so.1.
"""
import os
import shutil
import socket
import sqlite3
import ssl
import struct
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).resolve().parent))
from layanan_e2e import (GAGAL, WacaWs, cek, ngenteni, panjaluk,  # noqa: E402
                         port_bebas, waca_kabeh, ws_kirim, ws_sambung)

OYOT = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
    or OYOT / "asil" / "jowo").resolve()
JENENG = "Arin<script>"
SANDI = "sandi-rahasia-uji-123"


def panjaluk_teks(port, konteks, cara, dalan, isi=b"", sirah=""):
    if isinstance(isi, str):
        isi = isi.encode()
    mentah = (f"{cara} {dalan} HTTP/1.1\r\nHost: localhost\r\n{sirah}"
              f"Content-Length: {len(isi)}\r\n\r\n").encode() + isi
    return panjaluk(port, mentah, konteks).decode(errors="replace")


def isian(port, konteks, dalan, kolom, sirah=""):
    return panjaluk_teks(port, konteks, "POST", dalan, urlencode(kolom),
                         "Content-Type: application/x-www-form-urlencoded\r\n" + sirah)


def main():
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, atau "
              "letakkan hasil bootstrap di asil/jowo)")
        return 1
    sementara = Path(tempfile.mkdtemp(prefix="layanan-jowo-e2e-"))
    proses = None
    try:
        binari = sementara / "layanan_aman"
        asil = subprocess.run(
            [str(JOWO),
             str(OYOT / "uji/fixtures/contoh-lama/layanan_aman/utama.jowo"), "-o", str(binari)],
            capture_output=True, text=True)
        cek("jowo ngompile uji/fixtures/contoh-lama/layanan_aman/utama.jowo",
            asil.returncode == 0 and binari.exists(), asil.stdout + asil.stderr)
        if asil.returncode:
            return 1

        sertifikat, kunci = sementara / "sert.pem", sementara / "kunci.pem"
        subprocess.run(
            ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
             "-keyout", str(kunci), "-out", str(sertifikat), "-days", "1",
             "-subj", "/CN=localhost",
             "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1",
             "-addext", "basicConstraints=critical,CA:TRUE"],
            check=True, capture_output=True)
        port = port_bebas()
        lingkungan = dict(
            os.environ, PORT=str(port), SERTIFIKAT_JOWO=str(sertifikat),
            KUNCI_JOWO=str(kunci), PANYIMPEN_JOWO=str(sementara / "layanan.db"),
            UNGGAHAN_JOWO=str(sementara / "unggahan"))
        proses = subprocess.Popen([str(binari)], env=lingkungan,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  text=True)
        ngenteni(port, proses)
        konteks = ssl.create_default_context(cafile=str(sertifikat))

        s = konteks.wrap_socket(socket.create_connection(("127.0.0.1", port), timeout=10),
                                server_hostname="localhost")
        versi = s.version()
        s.sendall(b"GET / HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")
        wangsulan = waca_kabeh(s).decode()
        s.close()
        print(f"     TLS {versi}")
        cek("HTTPS kaverifikasi + kaca wiwitan",
            versi in ("TLSv1.2", "TLSv1.3") and "Layanan aman Jowo" in wangsulan,
            (versi, wangsulan))
        cek("HTTP polos ing port TLS ora diwangsuli",
            b"Layanan aman" not in panjaluk(port, b"GET / HTTP/1.1\r\nHost: x\r\n\r\n"))
        cek("/sapa tanpa kuki 401",
            " 401 " in panjaluk_teks(port, konteks, "GET", "/sapa"))
        cek("dalan ora ana 404",
            " 404 " in panjaluk_teks(port, konteks, "GET", "/ora-ana"))

        # Ndhaftar + mlebu: Argon2id, SQLite berparameter, kuki sesi.
        cek("isian kosong 400", " 400 " in isian(port, konteks, "/daftar",
                                                 {"jeneng": "", "sandi": ""}))
        wangsulan = isian(port, konteks, "/daftar", {"jeneng": JENENG, "sandi": SANDI})
        cek("ndhaftar 201", " 201 " in wangsulan and "kadhaptar" in wangsulan, wangsulan)
        cek("jeneng padha 409 (ora ditimpa)",
            " 409 " in isian(port, konteks, "/daftar",
                             {"jeneng": JENENG, "sandi": "sandi-liyane"}))
        cek("sandi kliru 401",
            " 401 " in isian(port, konteks, "/mlebu",
                             {"jeneng": JENENG, "sandi": SANDI + "x"}))
        cek("injection ing jeneng 401, dudu prentah SQL",
            " 401 " in isian(port, konteks, "/mlebu",
                             {"jeneng": "' OR 1=1 --", "sandi": SANDI}))
        wangsulan = isian(port, konteks, "/mlebu", {"jeneng": JENENG, "sandi": SANDI})
        kabeh_kuki = [b for b in wangsulan.split("\r\n") if b.startswith("Set-Cookie:")]
        kuki = [b for b in kabeh_kuki if "sesi_jowo=" in b]
        cek("mlebu 200 + kuki sesi Secure HttpOnly + mbusak sesi_wojo lawas",
            " 200 " in wangsulan and len(kuki) == 1 and "; Secure" in kuki[0]
            and "HttpOnly" in kuki[0] and "SameSite=Lax" in kuki[0]
            and any("sesi_wojo=;" in b and "Max-Age=0" in b and "; Secure" in b
                    for b in kabeh_kuki), wangsulan)
        tandha = kuki[0].split("sesi_jowo=")[1].split(";")[0]
        sirah_kuki = f"Cookie: sesi_jowo={tandha}\r\n"
        wangsulan = panjaluk_teks(port, konteks, "GET", "/sapa", sirah=sirah_kuki)
        cek("/sapa kenal sesi + jeneng ka-escape HTML",
            "Arin&lt;script&gt;" in wangsulan and "<script>" not in wangsulan, wangsulan)

        db = sqlite3.connect(sementara / "layanan.db")
        baris = db.execute("SELECT jeneng, cithakan FROM panganggo").fetchall()
        cek("SQLite: siji panganggo, cithakan Argon2id wae",
            len(baris) == 1 and baris[0][0] == JENENG
            and baris[0][1].startswith("$argon2id$"), baris)
        cek("sandi mentah ora ana ing berkas panyimpen",
            SANDI.encode() not in (sementara / "layanan.db").read_bytes())

        # Multipart: kudu mlebu, jeneng berkas jahat diamanke, kacathet.
        isi_berkas = bytes(range(256)) * 4 + b"\r\n--dudu-boundary\r\n"
        boundary = "----UjiJowoAman"
        body = (
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"catetan\"\r\n\r\n"
            "catetan pisanan\r\n"
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"berkas\"; "
            "filename=\"../../jahat.txt\"\r\nContent-Type: application/octet-stream\r\n\r\n"
        ).encode() + isi_berkas + f"\r\n--{boundary}--\r\n".encode()
        sirah_mp = f"Content-Type: multipart/form-data; boundary={boundary}\r\n"
        cek("unggah tanpa sesi 401",
            " 401 " in panjaluk_teks(port, konteks, "POST", "/unggah", body, sirah_mp))
        cek("tandha csrf tanpa sesi 401",
            " 401 " in panjaluk_teks(port, konteks, "GET", "/tandha-csrf"))
        wangsulan = panjaluk_teks(port, konteks, "GET", "/tandha-csrf",
                                  sirah=sirah_kuki)
        csrf = wangsulan.split("\r\n\r\n", 1)[1].strip()
        cek("tandha csrf 64 heksa kanggo sesi iki",
            len(csrf) == 64 and all(c in "0123456789abcdef" for c in csrf), wangsulan)
        cek("unggah karo sesi tanpa csrf 403",
            " 403 " in panjaluk_teks(port, konteks, "POST", "/unggah", body,
                                     sirah_mp + sirah_kuki))
        sirah_csrf = f"X-Tandha-CSRF: {csrf}\r\n"
        wangsulan = panjaluk_teks(port, konteks, "POST", "/unggah", body,
                                  sirah_mp + sirah_kuki + sirah_csrf)
        cek("unggah karo sesi 201",
            " 201 " in wangsulan and "jahat.txt" in wangsulan, wangsulan)
        cek("berkas persis byte ing folder unggahan, ora lolos",
            (sementara / "unggahan/jahat.txt").read_bytes() == isi_berkas
            and not (sementara / "jahat.txt").exists())
        wangsulan = panjaluk_teks(port, konteks, "GET", "/unggahan", sirah=sirah_kuki)
        cek("/unggahan saka SQLite",
            "catetan pisanan\t" in wangsulan and "jahat.txt" in wangsulan, wangsulan)
        baris = db.execute("SELECT panganggo, catetan FROM unggahan").fetchall()
        cek("baris unggahan kacathet kanggo panganggone",
            baris == [(JENENG, "catetan pisanan")], baris)
        db.close()

        # WebSocket echo ing ndhuwur TLS, loro pesen banjur tutup.
        s, sirah, sisa = ws_sambung(port, konteks)
        cek("ws 101 ing TLS", b"101 Switching Protocols" in sirah, sirah)
        w = WacaWs(s, sisa)
        ws_kirim(s, 1, "halo")
        cek("ws echo pisanan", w.frame() == (True, 1, b"bali:halo"))
        ws_kirim(s, 1, "sugeng rawuh")
        cek("ws echo keloro (sambungan padha)",
            w.frame() == (True, 1, b"bali:sugeng rawuh"))
        ws_kirim(s, 8, struct.pack(">H", 1000))
        fin, opcode, isi = w.frame()
        cek("ws close diwangsuli 1000",
            opcode == 8 and struct.unpack(">H", isi)[0] == 1000, (opcode, isi))
        s.close()
        cek("/ws tanpa upgrade 400",
            " 400 " in panjaluk_teks(port, konteks, "GET", "/ws"))

        cek("metu tanpa csrf 403",
            " 403 " in panjaluk_teks(port, konteks, "POST", "/metu", sirah=sirah_kuki))
        wangsulan = panjaluk_teks(port, konteks, "POST", "/metu",
                                  sirah=sirah_kuki + sirah_csrf)
        cek("metu mbusak kuki", " 200 " in wangsulan and "Max-Age=0" in wangsulan,
            wangsulan)
        cek("token lawas mati sawise metu",
            " 401 " in panjaluk_teks(port, konteks, "GET", "/sapa", sirah=sirah_kuki))
        cek("server isih urip sawise kabeh", proses.poll() is None)

        print()
        if GAGAL:
            print(f"GAGAL {len(GAGAL)}: {GAGAL}")
            return 1
        print("KABEH LULUS")
        return 0
    finally:
        if proses is not None:
            proses.kill()
        shutil.rmtree(sementara, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
