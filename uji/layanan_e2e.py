#!/usr/bin/env python3
"""E2E runtime layanan Jowo.

Program uji Jowo di folder sementara dikompile binari bootstrap
backend asli, lalu uji loopback sungguhan: HTTPS OpenSSL (sertifikat self-signed yang
diverifikasi klien, TLS kuno ditolak, sertifikat rusak mandheg jelas),
SQLite berparameter (injection gagal, transaksi rollback), multipart
(nama ../../jahat aman, tidak menimpa), sesi/kuki/Argon2id, WebSocket
klien mentah RFC 6455 (mask, fragmentasi, ping/pong, close, tanpa mask
dan biner ditolak) di TCP dan TLS, smuggling CL+TE, traversal statis,
dan panic handler.

Jalankan: python3 uji/layanan_e2e.py [jalur-jowo]
Binari utama dari argumen, JOWO_BIN/JOWO, atau asil/jowo.
Butuh: openssl CLI, libssl.so.3, libcrypto.so.3, libsqlite3.so.0,
libargon2.so.1.
"""
import os
import shutil
import socket
import ssl
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOT = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
    or OYOT / "asil" / "jowo").resolve()
GAGAL = []


def cek(jeneng, bener, rinci=""):
    print(("OK   " if bener else "GAGAL") + f" {jeneng}" + ("" if bener else f"  {rinci!r}"))
    if not bener:
        GAGAL.append(jeneng)


PROGRAM_UJI = r'''# Program uji layanan Jowo: dikompile binari bootstrap backend
# asli, lalu diuji loopback sungguhan dari Python.
nganggo layanan

fungsi folder_uji() -> tulisan:
    mbalekake sakubeng("UJI_FOLDER")

fungsi nangani(klien: sambungan, p: panjaluk):
    iki jalur = jalur_http(p)
    yen jalur == "/":
        kirim_teks(klien, 200, "halo aman")
    liyane yen wiwitan(jalur, "/statis"):
        layani_statis(klien, p, folder_uji() + "/statis", "/statis")
    liyane yen jalur == "/unggah":
        iki simpen = ""
        cocogake layanan.simpen_bageyan(p, 1, folder_uji() + "/unggahan"):
            Kasil(dalan): simpen = dalan
            Kliru(e): simpen = "GALAT:" + e
        kirim_teks(klien, 200, "cacah=" + dadi_tulisan(layanan.cacah_bageyan(p))
            + " jeneng0=" + layanan.jeneng_bageyan(p, 0)
            + " isi0=" + layanan.isi_bageyan(p, 0)
            + " berkas1=" + layanan.jeneng_berkas_bageyan(p, 1)
            + " simpen=" + simpen)
    liyane yen jalur == "/mlebu":
        iki tandha = layanan.gawe_sesi(param_query(p, "sapa"))
        layanan.kirim_karo_sesi(klien, 200, "mlebu", tandha,
            sakubeng("UJI_AMAN") != "")
    liyane yen jalur == "/sapa":
        cocogake layanan.sesi_sapa(p):
            Ana(sapa): kirim_teks(klien, 200, sapa)
            OraAna: kirim_teks(klien, 200, "ora ana")
    liyane yen jalur == "/metu":
        iki wis = layanan.metu_sesi(p)
        layanan.kirim_karo_sesi(klien, 200,
            "metu=" + dadi_tulisan(wis), "", sakubeng("UJI_AMAN") != "")
    liyane yen jalur == "/ws":
        yen ora layanan.tampani_websocket(klien, p):
            kirim_teks(klien, 400, "dudu websocket")
            mbalekake
        iki urip = bener
        nalika urip:
            cocogake layanan.waca_pesen(klien):
                Ana(pesen):
                    yen pesen == "tutupen":
                        iki _t = layanan.nutup_websocket(klien)
                        urip = salah
                    liyane:
                        urip = layanan.kirim_pesen(klien, "bali:" + pesen)
                OraAna: urip = salah
    liyane yen jalur == "/panic":
        # Trap handler (indeks njaba wates) kudu dadi 500, dudu
        # mateni server.
        iki dhaptar: dhaptar<utuh> = [1]
        nulis dhaptar[5]
    liyane yen jalur == "/panic-sawise":
        kirim_teks(klien, 200, "wis dikirim")
        iki dhaptar: dhaptar<utuh> = [1]
        nulis dhaptar[5]
    liyane:
        kirim_teks(klien, 404, "ora ana")

# Format asil kaya Debug Rust lawas supaya assert Python tetep
# maca kunci sing padha: Ok(n), Err(...), Ok([["x"]]).
fungsi fmt_utuh(asil: asil<utuh, tulisan>) -> tulisan:
    cocogake asil:
        Kasil(n): mbalekake "Ok(" + dadi_tulisan(n) + ")"
        Kliru(e): mbalekake "Err(" + e + ")"
    mbalekake "?"

fungsi fmt_baris(asil: asil<dhaptar<dhaptar<tulisan>>, tulisan>) -> tulisan:
    cocogake asil:
        Kasil(baris):
            iki weton = "Ok(["
            kanggo i ing 0 nganti dawa(baris) - 1:
                yen i > 0:
                    weton = weton + ", "
                weton = weton + "["
                kanggo j ing 0 nganti dawa(baris[i]) - 1:
                    yen j > 0:
                        weton = weton + ", "
                    weton = weton + "\\"" + baris[i][j] + "\\""
                weton = weton + "]"
            mbalekake weton + "])"
        Kliru(e): mbalekake "Err(" + e + ")"
    mbalekake "?"

fungsi lebokake_bebarengan(jalur: tulisan, i: utuh) -> asil<utuh, tulisan>:
    iki db = layanan.bukak_panyimpen(jalur)?
    mbalekake layanan.lakokake(db,
        "INSERT INTO wong (jeneng) VALUES (?)",
        ["benang" + dadi_tulisan(i)])

fungsi uji_db(jalur: tulisan) -> asil<utuh, tulisan>:
    iki db = layanan.bukak_panyimpen(jalur)?
    nulis "gawe=" + fmt_utuh(layanan.lakokake(db,
        "CREATE TABLE wong (id INTEGER PRIMARY KEY, jeneng TEXT, catetan TEXT)", []))
    iki jahat = "\\'); DROP TABLE wong; --"
    nulis "lebokake=" + fmt_utuh(layanan.lakokake(db,
        "INSERT INTO wong (jeneng, catetan) VALUES (?, ?)", [jahat, "siji"]))
    nulis "lebokake2=" + fmt_utuh(layanan.lakokake(db,
        "INSERT INTO wong (jeneng, catetan) VALUES (?, NULL)", ["Arin"]))
    # Injection lewat isian kudu mung dadi teks, tabel tetep urip.
    nulis "golek=" + fmt_baris(layanan.takon_panyimpen(db,
        "SELECT jeneng FROM wong WHERE jeneng = ?", [jahat]))
    nulis "golek_ora=" + fmt_baris(layanan.takon_panyimpen(db,
        "SELECT jeneng FROM wong WHERE jeneng = ?", ["\\' OR 1=1 --"]))
    nulis "null=" + fmt_baris(layanan.takon_panyimpen(db,
        "SELECT catetan FROM wong WHERE jeneng = ?", ["Arin"]))
    nulis "loro_prentah=" + fmt_utuh(layanan.lakokake(db,
        "SELECT 1; DROP TABLE wong", []))
    nulis "isian_salah=" + fmt_utuh(layanan.lakokake(db,
        "INSERT INTO wong (jeneng) VALUES (?)", []))
    nulis "tabel_ora_ana=" + fmt_baris(layanan.takon_panyimpen(db,
        "SELECT * FROM ora_ana", []))
    nulis "wiwit=" + fmt_utuh(layanan.wiwit_rerembugan(db))
    nulis "ing_transaksi=" + fmt_utuh(layanan.lakokake(db,
        "INSERT INTO wong (jeneng) VALUES (?)", ["Batal"]))
    nulis "batalake=" + fmt_utuh(layanan.batalake_rerembugan(db))
    nulis "sawise_batal=" + fmt_baris(layanan.takon_panyimpen(db,
        "SELECT count(*) FROM wong WHERE jeneng = ?", ["Batal"]))
    nulis "wiwit2=" + fmt_utuh(layanan.wiwit_rerembugan(db))
    nulis "wiwit_maneh=" + fmt_utuh(layanan.wiwit_rerembugan(db))
    iki _r = layanan.lakokake(db, "INSERT INTO wong (jeneng) VALUES (?)",
        ["Rampung"])
    nulis "rampungake=" + fmt_utuh(layanan.rampungake_rerembugan(db))
    # Wolung gaweyan async bebarengan, saben mbukak sambungan
    # dhewe menyang berkas WAL sing padha (ulir sungguhan wis
    # dihapus, migrasi async inti): kabeh kudu mlebu.
    iki gaweyan: dhaptar<utuh> = []
    kanggo i ing 0 nganti 7:
        tambah(gaweyan, wiwit_gaweyan(lebokake_bebarengan(jalur, i)))
    iki total = 0
    kanggo i ing 0 nganti 7:
        cocogake ngenteni gaweyan[i]:
            Kasil(n): total = total + n
            Kliru(e): nulis "benang_gagal=" + e
    nulis "benang=" + dadi_tulisan(total)
    nulis "owah=" + fmt_utuh(layanan.lakokake(db,
        "UPDATE wong SET catetan = ? WHERE jeneng LIKE ?",
        ["x", "benang%"]))
    nulis "wal=" + fmt_baris(layanan.takon_panyimpen(db,
        "PRAGMA journal_mode", []))
    mbalekake Kasil(0)

fungsi uji_sandi_sesi() -> asil<utuh, tulisan>:
    iki cithakan = layanan.sandi_digawe("sandi-rahasia-123")?
    nulis "cithakan=" + cithakan
    nulis "cocog=" + dadi_tulisan(
        layanan.sandi_cocog("sandi-rahasia-123", cithakan))
    nulis "salah=" + dadi_tulisan(
        layanan.sandi_cocog("sandi-rahasia-124", cithakan))
    nulis "cithakan_rusak=" + dadi_tulisan(
        layanan.sandi_cocog("x", "$argon2id$rusak"))
    cocogake layanan.sandi_digawe(""):
        Kasil(n): nulis "kosong=Ok(" + n + ")"
        Kliru(e): nulis "kosong=Err(" + e + ")"
    iki liya = layanan.sandi_digawe("sandi-rahasia-123")?
    nulis "uyah_beda=" + dadi_tulisan(liya != cithakan)
    nulis "lolos=" + layanan.lolos_html("<script>\\"a\\"&\\'b\\'</script>")
    # Token sesi: 64 heksa; sesi kosong ditolak. Kedaluwarsa
    # internal ora bisa dimundhurake saka njaba maneh (biyen
    # harness Rust ngowahi wektu ing njero proses); dalan metu
    # lan token palsu diuji liwat HTTP ing suite iki.
    iki tandha = layanan.gawe_sesi("Arin")
    iki heksa = bener
    kanggo i ing 0 nganti dawa(tandha) - 1:
        iki b = aksara(tandha, i)
        yen ora ((b >= 48 lan b <= 57) utawa (b >= 97 lan b <= 102)
                utawa (b >= 65 lan b <= 70)):
            heksa = salah
    nulis "tandha_dawa=" + dadi_tulisan(dawa(tandha))
        + " heksa=" + dadi_tulisan(heksa)
    nulis "sesi_kosong=" + layanan.gawe_sesi("")
    mbalekake Kasil(0)

yen argumen(0) == "http":
    layani_http(tulisan_dadi_utuh(argumen(1)), nangani)
yen argumen(0) == "https":
    layanan.layani_https(tulisan_dadi_utuh(argumen(1)),
        argumen(2), argumen(3), nangani)
yen argumen(0) == "db":
    cocogake uji_db(argumen(1)):
        Kasil(n): nulis "db rampung"
        Kliru(e): nulis_galat("db gagal: " + e)
yen argumen(0) == "sandi":
    cocogake uji_sandi_sesi():
        Kasil(n): nulis "sandi rampung"
        Kliru(e): nulis_galat("sandi gagal: " + e)
'''


def port_bebas():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def waca_kabeh(s):
    potong = []
    while True:
        try:
            b = s.recv(65536)
        except (ConnectionResetError, ssl.SSLError):
            break
        if not b:
            break
        potong.append(b)
    return b"".join(potong)


def panjaluk(port, mentah, konteks=None):
    # v0.23.0 server terus-sambung kanthi baku; klien mentah iki maca
    # nganti sokete tutup, dadi njaluk close cetha kajaba panjaluke
    # wis duwe sirah Connection dhewe (tuladhane Upgrade).
    sirah, pamisah, isi = mentah.partition(b"\r\n\r\n")
    if pamisah and b"connection:" not in sirah.lower():
        mentah = sirah + b"\r\nConnection: close" + pamisah + isi
    s = socket.create_connection(("127.0.0.1", port), timeout=10)
    if konteks is not None:
        s = konteks.wrap_socket(s, server_hostname="localhost")
    s.sendall(mentah)
    asil = waca_kabeh(s)
    s.close()
    return asil


def ngenteni(port, proses):
    for _ in range(100):
        if proses.poll() is not None:
            raise RuntimeError(f"server mati: {proses.stderr.read()}")
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1):
                return
        except OSError:
            time.sleep(0.05)
    raise RuntimeError("server ora tangi")


# ----------------------------------------------------------- klien WS mentah
KUNCI_WS = "dGhlIHNhbXBsZSBub25jZQ=="  # conto RFC 6455


def ws_sambung(port, konteks=None, kunci=KUNCI_WS):
    s = socket.create_connection(("127.0.0.1", port), timeout=10)
    if konteks is not None:
        s = konteks.wrap_socket(s, server_hostname="localhost")
    s.sendall((
        "GET /ws HTTP/1.1\r\nHost: localhost\r\nUpgrade: websocket\r\n"
        "Connection: keep-alive, Upgrade\r\n"
        f"Sec-WebSocket-Key: {kunci}\r\nSec-WebSocket-Version: 13\r\n\r\n"
    ).encode())
    buffer = b""
    while b"\r\n\r\n" not in buffer:
        b = s.recv(4096)
        if not b:
            break
        buffer += b
    sirah, _, sisa = buffer.partition(b"\r\n\r\n")
    return s, sirah, sisa


def ws_kirim(s, opcode, isi=b"", fin=True, mask=True):
    if isinstance(isi, str):
        isi = isi.encode()
    frame = bytes([(0x80 if fin else 0) | opcode])
    tandha = 0x80 if mask else 0
    if len(isi) < 126:
        frame += bytes([tandha | len(isi)])
    elif len(isi) <= 0xFFFF:
        frame += bytes([tandha | 126]) + struct.pack(">H", len(isi))
    else:
        frame += bytes([tandha | 127]) + struct.pack(">Q", len(isi))
    if mask:
        kunci = b"\x37\xfa\x21\x3d"
        frame += kunci + bytes(b ^ kunci[i % 4] for i, b in enumerate(isi))
    else:
        frame += isi
    s.sendall(frame)


class WacaWs:
    def __init__(self, s, sisa=b""):
        self.s, self.buffer = s, sisa

    def persis(self, n):
        while len(self.buffer) < n:
            b = self.s.recv(65536)
            if not b:
                raise ConnectionError("sambungan WS putus")
            self.buffer += b
        asil, self.buffer = self.buffer[:n], self.buffer[n:]
        return asil

    def frame(self):
        a, b = self.persis(2)
        dawa = b & 0x7F
        if dawa == 126:
            dawa = struct.unpack(">H", self.persis(2))[0]
        elif dawa == 127:
            dawa = struct.unpack(">Q", self.persis(8))[0]
        assert not (b & 0x80), "frame server ora oleh dimask"
        return bool(a & 0x80), a & 0x0F, self.persis(dawa)


def main():
    sementara = Path(tempfile.mkdtemp(prefix="layanan-e2e-"))
    proses_kabeh = []
    try:
        if not JOWO.is_file():
            print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
                  "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, atau "
                  "letakkan hasil bootstrap di asil/jowo)")
            return 1
        (sementara / "uji.jowo").write_text(PROGRAM_UJI, encoding="utf-8")
        asil = subprocess.run(
            [str(JOWO), str(sementara / "uji.jowo"), "-o",
             str(sementara / "uji"), "--backend=asli"],
            capture_output=True, text=True, timeout=300)
        cek("kompile program uji layanan backend asli",
            asil.returncode == 0, (asil.stdout + asil.stderr)[-2000:])
        if asil.returncode:
            return 1
        binari = str(sementara / "uji")

        # ---- SQLite + sandi/sesi (tanpa server)
        db = sementara / "uji.db"
        metu = subprocess.run([binari, "db", str(db)], capture_output=True, text=True)
        print(metu.stdout)
        t = metu.stdout
        cek("sqlite insert berparameter", "lebokake=Ok(1)" in t and "lebokake2=Ok(1)" in t, t)
        cek("sql injection mung dadi teks",
            'golek=Ok([["\'); DROP TABLE wong; --"]])' in t, t)
        cek("injection OR 1=1 ora ketemu", "golek_ora=Ok([])" in t, t)
        cek("NULL dadi teks kosong", 'null=Ok([[""]])' in t, t)
        cek("prentah keloro ditolak", "loro_prentah=Err(" in t, t)
        cek("cacah isian salah ditolak", "isian_salah=Err(" in t, t)
        cek("galat sqlite diterusake", "tabel_ora_ana=Err(" in t and "no such table" in t, t)
        cek("transaksi rollback", 'sawise_batal=Ok([["0"]])' in t, t)
        cek("transaksi kaping pindho galat", "wiwit_maneh=Err(" in t, t)
        cek("transaksi commit", "rampungake=Ok(0)" in t, t)
        cek("8 gaweyan async sambungan dhewe", "benang=8" in t and "owah=Ok(8)" in t, t)
        cek("WAL urip", 'wal=Ok([["wal"]])' in t, t)
        if shutil.which("sqlite3"):
            cek_cli = subprocess.run(
                ["sqlite3", str(db), "SELECT count(*) FROM wong;"],
                capture_output=True, text=True)
            cek("berkas diwaca sqlite3 CLI (11 baris)", cek_cli.stdout.strip() == "11",
                cek_cli.stdout + cek_cli.stderr)

        metu = subprocess.run([binari, "sandi"], capture_output=True, text=True)
        print(metu.stdout)
        t = metu.stdout
        cek("argon2id encoded t=2 m=19456 p=1",
            "cithakan=$argon2id$v=19$m=19456,t=2,p=1$" in t, t)
        cek("argon2id cocog/salah/rusak",
            "cocog=true" in t and "salah=false" in t and "cithakan_rusak=false" in t, t)
        cek("uyah acak beda", "uyah_beda=true" in t, t)
        cek("sandi kosong ditolak", "kosong=Err(" in t, t)
        cek("lolos html",
            "lolos=&lt;script&gt;&quot;a&quot;&amp;&#39;b&#39;&lt;/script&gt;" in t, t)
        cek("token 64 heksa", "tandha_dawa=64 heksa=true" in t, t)
        cek("sesi kosong ditolak",
            "sesi_kosong=\n" in t or t.rstrip().endswith("sesi_kosong="), t)

        # ---- server HTTP
        (sementara / "statis").mkdir()
        (sementara / "statis/index.html").write_text("statis ok")
        (sementara / "rahasia.txt").write_text("RAHASIA")
        (sementara / "statis/.env").write_text("RAHASIA")
        os.symlink(sementara / "rahasia.txt", sementara / "statis/bocor.txt")
        lingkungan = dict(os.environ, UJI_FOLDER=str(sementara))
        port = port_bebas()
        proses = subprocess.Popen([binari, "http", str(port)], env=lingkungan,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        proses_kabeh.append(proses)
        ngenteni(port, proses)

        cek("http polos isih jalan",
            b"halo aman" in panjaluk(port, b"GET / HTTP/1.1\r\nHost: x\r\n\r\n"))
        cek("smuggling CL+TE 400", b" 400 " in panjaluk(port,
            b"POST / HTTP/1.1\r\nHost: x\r\nContent-Length: 4\r\n"
            b"Transfer-Encoding: chunked\r\n\r\n0\r\n\r\n"))
        cek("CL ganda 400", b" 400 " in panjaluk(port,
            b"POST / HTTP/1.1\r\nHost: x\r\nContent-Length: 0\r\nContent-Length: 0\r\n\r\n"))
        cek("Host ganda 400", b" 400 " in panjaluk(port,
            b"GET / HTTP/1.1\r\nHost: x\r\nHost: y\r\n\r\n"))
        cek("body > 1 MiB 413", b" 413 " in panjaluk(port,
            b"POST / HTTP/1.1\r\nHost: x\r\nContent-Length: 1048577\r\n\r\n"))
        trailer = b"".join(b"X-T-%d: y\r\n" % i for i in range(101))
        cek("trailer chunked tanpa wates 400", b" 400 " in panjaluk(port,
            b"POST / HTTP/1.1\r\nHost: x\r\nTransfer-Encoding: chunked\r\n\r\n"
            b"0\r\n" + trailer + b"\r\n"))
        cek("traversal statis 403", b" 403 " in panjaluk(port,
            b"GET /statis/%2e%2e/rahasia.txt HTTP/1.1\r\nHost: x\r\n\r\n"))
        wangsulan = panjaluk(port, b"GET /statis/bocor.txt HTTP/1.1\r\nHost: x\r\n\r\n")
        cek("symlink metu folder 403", b" 403 " in wangsulan and b"RAHASIA" not in wangsulan,
            wangsulan)
        wangsulan = panjaluk(port, b"GET /statis/.env HTTP/1.1\r\nHost: x\r\n\r\n")
        cek("berkas tersembunyi 403", b" 403 " in wangsulan and b"RAHASIA" not in wangsulan,
            wangsulan)
        cek("statis bener", b"statis ok" in panjaluk(port,
            b"GET /statis/ HTTP/1.1\r\nHost: x\r\n\r\n"))
        cek("panic handler 500", b" 500 " in panjaluk(port,
            b"GET /panic HTTP/1.1\r\nHost: x\r\n\r\n"))
        wangsulan = panjaluk(port, b"GET /panic-sawise HTTP/1.1\r\nHost: x\r\n\r\n")
        cek("panic sawise nulis ora nambah respons",
            wangsulan.count(b"HTTP/1.1") == 1 and b"wis dikirim" in wangsulan, wangsulan)

        # multipart: field + berkas biner jeneng jahat, kaping pindho ora nimpa
        isi_berkas = bytes(range(256)) * 4 + b"\r\n--dudu-boundary\r\n"
        boundary = "----UjiJowo1234"
        body = (
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"catetan\"\r\n\r\n"
            "halo; donya\r\n"
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"berkas\"; "
            "filename=\"../../jahat.txt\"\r\nContent-Type: application/octet-stream\r\n\r\n"
        ).encode() + isi_berkas + f"\r\n--{boundary}--\r\n".encode()
        mentah = (f"POST /unggah HTTP/1.1\r\nHost: x\r\nContent-Type: "
                  f"multipart/form-data; boundary={boundary}\r\n"
                  f"Content-Length: {len(body)}\r\n\r\n").encode() + body
        wangsulan = panjaluk(port, mentah).decode()
        cek("multipart field+berkas",
            "cacah=2 jeneng0=catetan isi0=halo; donya berkas1=jahat.txt" in wangsulan,
            wangsulan)
        cek("berkas persis byte ing folder unggahan",
            (sementara / "unggahan/jahat.txt").read_bytes() == isi_berkas)
        cek("ora ana sing lolos menyang induk", not (sementara / "jahat.txt").exists())
        wangsulan = panjaluk(port, mentah).decode()
        cek("unggahan kaping pindho jeneng unik",
            "jahat (1).txt" in wangsulan
            and (sementara / "unggahan/jahat (1).txt").read_bytes() == isi_berkas,
            wangsulan)

        # sesi lewat kuki
        wangsulan = panjaluk(port, b"GET /mlebu?sapa=Arin HTTP/1.1\r\nHost: x\r\n\r\n").decode()
        kabeh_kuki = [b for b in wangsulan.split("\r\n") if b.startswith("Set-Cookie:")]
        kuki = [b for b in kabeh_kuki if "sesi_jowo=" in b][0]
        tandha = kuki.split("sesi_jowo=")[1].split(";")[0]
        cek("kuki HttpOnly SameSite Path Max-Age, tanpa Secure ing HTTP",
            "HttpOnly" in kuki and "SameSite=Lax" in kuki and "Path=/" in kuki
            and "Max-Age=43200" in kuki and "Secure" not in kuki and len(tandha) == 64, kuki)
        cek("mlebu nulis sesi_jowo lan mbusak kuki lawas sesi_wojo",
            any("sesi_wojo=;" in b and "Max-Age=0" in b for b in kabeh_kuki),
            kabeh_kuki)
        karo = f"Cookie: sesi_jowo={tandha}\r\n".encode()
        cek("sesi dikenal", panjaluk(port, b"GET /sapa HTTP/1.1\r\nHost: x\r\n" + karo
            + b"\r\n").endswith(b"Arin"))
        karo_lawas = f"Cookie: sesi_wojo={tandha}\r\n".encode()
        cek("kuki lawas sesi_wojo isih dikenal kanggo kompatibilitas",
            panjaluk(port, b"GET /sapa HTTP/1.1\r\nHost: x\r\n" + karo_lawas
                     + b"\r\n").endswith(b"Arin"))
        palsu = ("0" if tandha[0] != "0" else "1") + tandha[1:]
        cek("token diowahi ditolak", panjaluk(port, b"GET /sapa HTTP/1.1\r\nHost: x\r\n"
            + f"Cookie: sesi_jowo={palsu}\r\n\r\n".encode()).endswith(b"ora ana"))
        wangsulan = panjaluk(port, b"GET /metu HTTP/1.1\r\nHost: x\r\n" + karo_lawas + b"\r\n")
        cek("metu liwat kuki lawas mbusak kuki Jowo lan Wojo",
            b"metu=true" in wangsulan and b"sesi_jowo=;" in wangsulan
            and b"sesi_wojo=;" in wangsulan and wangsulan.count(b"Max-Age=0") >= 2,
            wangsulan)
        cek("token lawas mati", panjaluk(port, b"GET /sapa HTTP/1.1\r\nHost: x\r\n" + karo
            + b"\r\n").endswith(b"ora ana"))

        # WebSocket TCP
        s, sirah, sisa = ws_sambung(port)
        cek("ws 101 + accept RFC 6455",
            b"101 Switching Protocols" in sirah
            and b"Sec-WebSocket-Accept: s3pPLMBiTxaQ9kYGzzhZRbK+xOo=" in sirah, sirah)
        w = WacaWs(s, sisa)
        ws_kirim(s, 1, "halo")
        cek("ws echo teks bermask", w.frame() == (True, 1, b"bali:halo"))
        ws_kirim(s, 1, "pe", fin=False)
        ws_kirim(s, 9, b"ping-nyela")          # kontrol oleh nyela fragmentasi
        cek("ws ping->pong", w.frame() == (True, 10, b"ping-nyela"))
        ws_kirim(s, 0, "cahan")
        cek("ws fragmentasi digabung", w.frame() == (True, 1, b"bali:pecahan"))
        gedhe = "a" * 1000
        ws_kirim(s, 1, gedhe)
        cek("ws frame 126", w.frame() == (True, 1, ("bali:" + gedhe).encode()))
        ws_kirim(s, 1, "tutupen")
        fin, opcode, isi = w.frame()
        cek("ws close server 1000", opcode == 8 and struct.unpack(">H", isi)[0] == 1000)
        s.close()

        s, sirah, sisa = ws_sambung(port)
        w = WacaWs(s, sisa)
        ws_kirim(s, 8, struct.pack(">H", 1000))
        fin, opcode, isi = w.frame()
        cek("ws close klien diwangsuli", opcode == 8 and struct.unpack(">H", isi)[0] == 1000)
        s.close()

        for jeneng, kirim, kode in [
            ("ws tanpa mask ditolak 1002", lambda s: ws_kirim(s, 1, "x", mask=False), 1002),
            ("ws biner ditolak 1003", lambda s: ws_kirim(s, 2, b"\x00\x01"), 1003),
            ("ws UTF-8 rusak 1007", lambda s: ws_kirim(s, 1, b"\xff\xfe"), 1007),
            ("ws frame kegedhen 1009",
             lambda s: s.sendall(b"\x81\xff" + struct.pack(">Q", 70000) + b"\x00" * 4), 1009),
        ]:
            s, sirah, sisa = ws_sambung(port)
            w = WacaWs(s, sisa)
            kirim(s)
            fin, opcode, isi = w.frame()
            cek(jeneng, opcode == 8 and struct.unpack(">H", isi)[0] == kode,
                (opcode, isi))
            s.close()
        # Frame ing paket sing padha karo handshake: byte sisa sing wis
        # kawaca parser HTTP kudu tetep tekan WebSocket, ora ilang.
        s = socket.create_connection(("127.0.0.1", port), timeout=10)
        kunci = b"\x37\xfa\x21\x3d"
        isi = b"siji paket"
        frame = bytes([0x81, 0x80 | len(isi)]) + kunci + bytes(
            b ^ kunci[i % 4] for i, b in enumerate(isi))
        s.sendall((
            "GET /ws HTTP/1.1\r\nHost: localhost\r\nUpgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {KUNCI_WS}\r\nSec-WebSocket-Version: 13\r\n\r\n"
        ).encode() + frame)
        buffer = b""
        while b"\r\n\r\n" not in buffer:
            buffer += s.recv(4096)
        w = WacaWs(s, buffer.partition(b"\r\n\r\n")[2])
        cek("ws frame siji paket karo handshake", w.frame() == (True, 1, b"bali:siji paket"))
        s.close()
        cek("ws kunci rusak dudu upgrade", b" 400 " in panjaluk(port,
            b"GET /ws HTTP/1.1\r\nHost: x\r\nUpgrade: websocket\r\n"
            b"Connection: Upgrade\r\nSec-WebSocket-Key: cekak\r\n"
            b"Sec-WebSocket-Version: 13\r\n\r\n"))

        # ---- HTTPS
        sertifikat, kunci = sementara / "sert.pem", sementara / "kunci.pem"
        subprocess.run(
            ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
             "-keyout", str(kunci), "-out", str(sertifikat), "-days", "1",
             "-subj", "/CN=localhost",
             "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1",
             "-addext", "basicConstraints=critical,CA:TRUE"],
            check=True, capture_output=True)
        rusak = subprocess.run([binari, "https", str(port_bebas()),
                                str(sementara / "ora-ana.pem"), str(kunci)],
                               capture_output=True, text=True, timeout=20)
        cek("sertifikat ilang mandheg karo sebab OpenSSL, dudu panic",
            rusak.returncode == 1 and "panic" not in rusak.stderr and "ora bisa muat sertifikat PEM" in rusak.stderr
            and "error" in rusak.stderr.lower(), rusak.stderr[-500:])

        port_tls = port_bebas()
        proses = subprocess.Popen(
            [binari, "https", str(port_tls), str(sertifikat), str(kunci)],
            env=dict(lingkungan, UJI_AMAN="1"),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        proses_kabeh.append(proses)
        ngenteni(port_tls, proses)
        konteks = ssl.create_default_context(cafile=str(sertifikat))
        s = konteks.wrap_socket(socket.create_connection(("127.0.0.1", port_tls), timeout=10),
                                server_hostname="localhost")
        versi, cipher = s.version(), s.cipher()
        s.sendall(b"GET / HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")
        wangsulan = waca_kabeh(s)
        s.close()
        print(f"     TLS {versi} {cipher}")
        cek("https isi + sertifikat kaverifikasi", b"halo aman" in wangsulan, wangsulan)
        cek("TLS >= 1.2", versi in ("TLSv1.2", "TLSv1.3"), versi)
        wangsulan = panjaluk(port_tls, b"GET /mlebu?sapa=Arin HTTP/1.1\r\n"
                             b"Host: localhost\r\n\r\n", konteks).decode()
        cek("kuki Secure ing HTTPS", "; Secure" in wangsulan, wangsulan)
        # TLS 1.1 kudu ditolak server, dudu mung klien: s_client dipeksa
        # ngomong TLS 1.1 karo cipher lawas.
        lawas = subprocess.run(
            ["openssl", "s_client", "-connect", f"127.0.0.1:{port_tls}",
             "-tls1_1", "-cipher", "DEFAULT@SECLEVEL=0", "-brief"],
            input="", capture_output=True, text=True, timeout=20)
        cek("TLS 1.1 ditolak server",
            lawas.returncode != 0 or "alert" in (lawas.stdout + lawas.stderr).lower()
            or "handshake failure" in (lawas.stdout + lawas.stderr).lower()
            or "protocol version" in (lawas.stdout + lawas.stderr).lower(),
            (lawas.stdout + lawas.stderr)[-500:])
        print("     s_client -tls1_1:", (lawas.stdout + lawas.stderr).strip().splitlines()[-1:]
              if (lawas.stdout + lawas.stderr).strip() else lawas.returncode)
        konteks12 = ssl.create_default_context(cafile=str(sertifikat))
        konteks12.maximum_version = ssl.TLSVersion.TLSv1_2
        s = konteks12.wrap_socket(
            socket.create_connection(("127.0.0.1", port_tls), timeout=10),
            server_hostname="localhost")
        versi12 = s.version()
        s.sendall(b"GET / HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")
        wangsulan = waca_kabeh(s)
        s.close()
        cek("TLS 1.2 dipeksa isih jalan", versi12 == "TLSv1.2" and b"halo aman" in wangsulan,
            versi12)
        cek("http polos ing port TLS ora diwangsuli HTTP",
            b"halo aman" not in panjaluk(port_tls, b"GET / HTTP/1.1\r\nHost: x\r\n\r\n"))
        s, sirah, sisa = ws_sambung(port_tls, konteks)
        w = WacaWs(s, sisa)
        ws_kirim(s, 1, "ing tls")
        cek("websocket ing ndhuwur TLS", w.frame() == (True, 1, b"bali:ing tls"))
        ws_kirim(s, 8, struct.pack(">H", 1000))
        s.close()
        cek("smuggling ing TLS 400", b" 400 " in panjaluk(port_tls,
            b"POST / HTTP/1.1\r\nHost: x\r\nContent-Length: 4\r\n"
            b"Transfer-Encoding: chunked\r\n\r\n0\r\n\r\n", konteks))

        print()
        if GAGAL:
            print(f"GAGAL {len(GAGAL)}: {GAGAL}")
            return 1
        print("KABEH LULUS")
        return 0
    finally:
        for proses in proses_kabeh:
            proses.kill()
        shutil.rmtree(sementara, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
