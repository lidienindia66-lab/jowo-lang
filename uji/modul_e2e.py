#!/usr/bin/env python3
"""E2E modul v0.20.0: lokal, paket wadhah, lan pustaka baku berkas.

Sing dibuktekake nyata (dikompile lan dilakokake, dudu mung diwaca):
`nganggo hitung` (hitung.jowo ing wadhah sing ngimpor), `nganggo toko`
(toko/utama.jowo, kalebu modul ing njero paket dhewe), transitif,
alias `dadi` (lokal lan baku), urutan lokal -> JOWO_DALAN (pamisah dalan sistem)
-> pustaka baku, impor kutip lawas (kalebu berkas lokal sing jenenge
padha karo baku liwat kutip), lan modul baku saka berkas
paket pustaka/ (utama pustaka/<jeneng>/utama.jowo, lawas
pustaka/lawas/<jeneng>.jowo): json/tanggal/unicode/dhata, socket echo
127.0.0.1 (contoh echo.jowo + klien Jowo socket.sambung, plus
ngrungokake_alamat langsung), http (contoh server.jowo, panjaluk
/, /api, 404), gui ing Xvfb yen ana (dilewati cetha yen ora).

Penolakan cetha: puteran impor, modul ilang (pesen nyebut sing
digoleki), jeneng baku dipesan (lokal senama ora nimpa), berkas+paket rancu,
`_gui` saka njaba pustaka, pustaka ilang (JOWO_PUSTAKA ora sah lan
wadhah kosong), lan jinising kliru liwat modul anyar sadurunge rustc.
Plus: conto uji/fixtures/contoh-lama/modul_proyek persis wetone, rapikake --priksa lan
peling --kenceng ing conto, CLI langsung lan -c nganggo json, cache
owah yen modul lokal owah, lan berkas pustaka pancen dienggo (salinan
pustaka sing konstanta tanggal.MENIT_SADINA-ne diowahi ngowahi asil).

Port jaringan tansah port bebas saka sistem ing 127.0.0.1, dudu port
tetep. socket.ngrungokake lan http.layani (kabeh antarmuka) mung
dibuktekake bisa dikompile, ora dilakokake ing kene.

Lakokake: python3 uji/modul_e2e.py [jalur-jowo]
Tanpa argumen: JOWO_BIN/JOWO utawa asil/jowo hasil bootstrap.
Karo argumen: binari iku sing
diuji apa anane (pustaka/-ne kudu ing jejere, utawa JOWO_PUSTAKA).
"""
import os
import select
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
CONTOH = OYOD / "uji" / "fixtures" / "contoh-lama" / "modul_proyek"
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))
# Isolasi: saben kasus sing butuh JOWO_DALAN/JOWO_PUSTAKA masang dhewe.
for _kunci in ("JOWO_DALAN", "JOWO_PUSTAKA", "JOWO_TANPA_CACHE",
               "WOJO_DALAN", "WOJO_PUSTAKA", "WOJO_TANPA_CACHE"):
    ENV.pop(_kunci, None)
GAGAL = []
LEWATI = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def lewati(jeneng, sebab):
    LEWATI.append(jeneng)
    print(f"LEWATI {jeneng}: {sebab}")


def gawe(wadhah, relatif, isi):
    berkas = wadhah / relatif
    berkas.parent.mkdir(parents=True, exist_ok=True)
    berkas.write_text(isi, encoding="utf-8")
    return berkas


def lakokake(prentah, env=None, wates=120, cwd=None):
    return subprocess.run([str(p) for p in prentah], capture_output=True,
                          text=True, env=dict(ENV, **(env or {})),
                          timeout=wates, cwd=cwd)


def kompile(sumber, metu, env=None):
    return lakokake([JOWO, sumber, "-o", metu], env=env)


def kompile_mlaku(sumber, env=None, argumen=()):
    """(asil_mlaku utawa None, weton) — None yen kompile gagal."""
    binari = Path(sumber).with_suffix(".binari")
    asil = kompile(sumber, binari, env=env)
    if asil.returncode != 0:
        return None, asil.stdout + asil.stderr
    r = lakokake([binari, *argumen], env=env, wates=30)
    return r, r.stdout + r.stderr


def kudu(jeneng, sumber, bageyan, env=None):
    """Program kudu mlaku metu 0 lan wetone ngemot saben bageyan, urut."""
    r, weton = kompile_mlaku(sumber, env=env)
    panggon, urut = 0, r is not None and r.returncode == 0
    for b in bageyan:
        ketemu = weton.find(b, panggon)
        if ketemu < 0:
            urut = False
            break
        panggon = ketemu + len(b)
    priksa(jeneng, urut, f"bageyan {bageyan!r}\nweton:\n{weton}")
    return weton


def ditolak(jeneng, sumber, bageyan, env=None):
    asil = kompile(sumber, Path(sumber).with_suffix(".binari"), env=env)
    weton = asil.stdout + asil.stderr
    priksa(jeneng, asil.returncode != 0 and all(b in weton for b in bageyan)
           and "rustc" not in weton,
           f"kode {asil.returncode}, bageyan {bageyan!r}\nweton:\n{weton}")


def port_bebas():
    karo = socket.socket()
    karo.bind(("127.0.0.1", 0))
    port = karo.getsockname()[1]
    karo.close()
    return port


def waca_baris(proses, wates=15):
    """Baris stdout kapisan server (tandha wis ngrungokake), utawa ''."""
    isi, pungkasan = b"", time.monotonic() + wates
    while b"\n" not in isi and time.monotonic() < pungkasan:
        siap, _, _ = select.select([proses.stdout], [], [], 0.5)
        if siap:
            potongan = os.read(proses.stdout.fileno(), 4096)
            if not potongan:
                break
            isi += potongan
        elif proses.poll() is not None:
            break
    return isi.decode("utf-8", "replace")


def uripake(binari, env):
    return subprocess.Popen([str(binari)], stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, env=dict(ENV, **env))


def takon_tcp(port, isi):
    karo = socket.create_connection(("127.0.0.1", port), timeout=10)
    karo.sendall(isi)
    wangsulan = b""
    while True:
        potongan = karo.recv(4096)
        if not potongan:
            break
        wangsulan += potongan
    karo.close()
    return wangsulan


def takon_http(port, jalur):
    return takon_tcp(port, f"GET {jalur} HTTP/1.1\r\nHost: 127.0.0.1\r\n"
                           "Connection: close\r\n\r\n".encode())


def ana_pustaka(soname):
    wadhah = ("/usr/lib", "/usr/lib64", "/lib", "/lib64",
              "/usr/lib/x86_64-linux-gnu", "/lib/x86_64-linux-gnu",
              "/usr/lib/aarch64-linux-gnu", "/lib/aarch64-linux-gnu")
    if any((Path(d) / soname).exists() for d in wadhah):
        return True
    try:
        weton = subprocess.run(["ldconfig", "-p"], capture_output=True,
                               text=True).stdout
        return any(b.strip().startswith(soname) for b in weton.splitlines())
    except OSError:
        return False


HITUNG = '''iki PAJAK_PERSEN = 10

fungsi tikel(n: utuh) -> utuh:
    mbalekake n * 3
'''


def main():
    # Binari utama adalah binari Jowo hasil bootstrap; suite tidak
    # membangun kompiler sendiri dan tidak memakai Cargo/rustc.
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, "
              "atau letakkan hasil bootstrap di asil/jowo)")
        return 1
    w = Path(tempfile.mkdtemp(prefix="modul-e2e-"))
    ENV["JOWO_CACHE"] = str(w / "cache")

    # ---- Lokal, paket wadhah, modul baku, transitif ing paket --------
    d = w / "dhasar"
    gawe(d, "hitung.jowo", HITUNG)
    gawe(d, "toko/rega.jowo", '''fungsi kopi() -> utuh:
    mbalekake 15000
''')
    gawe(d, "toko/utama.jowo", '''nganggo rega

iki JENENG = "Toko Sari"

fungsi rega_kopi() -> utuh:
    mbalekake rega.kopi()
''')
    kudu("lokal + paket + baku json/tanggal/unicode/dhata",
         gawe(d, "utama.jowo", '''nganggo hitung
nganggo toko
nganggo json
nganggo tanggal
nganggo unicode
nganggo dhata

nulis hitung.tikel(4), hitung.PAJAK_PERSEN, toko.JENENG, toko.rega_kopi()
nulis json.jinising(json.nul()), tanggal.MENIT_SADINA, unicode.cacah_aksara("ꦧꦱ")
nulis dhata.kothak_csv("kopi")
'''), ["12 10 Toko Sari 15000", "nul 1440 2", "kopi"])

    # ---- Transitif: utama -> tengah -> jero + baku --------------------
    d = w / "transitif"
    gawe(d, "jero.jowo", '''fungsi tikel(n: utuh) -> utuh:
    mbalekake n * 3
''')
    gawe(d, "tengah.jowo", '''nganggo jero
nganggo tanggal

fungsi asil(n: utuh) -> utuh:
    mbalekake jero.tikel(n) + tanggal.MENIT_SADINA
''')
    kudu("transitif lokal lan baku",
         gawe(d, "utama.jowo", 'nganggo tengah\n\nnulis tengah.asil(4)\n'),
         ["1452"])

    # ---- Alias dadi: lokal lan baku -----------------------------------
    d = w / "alias"
    gawe(d, "hitung.jowo", HITUNG)
    kudu("alias dadi lokal lan baku",
         gawe(d, "utama.jowo", '''nganggo hitung dadi etung
nganggo json dadi js

nulis etung.tikel(5), js.jinising(js.saka_utuh(1))
'''), ["15 utuh"])

    # ---- JOWO_DALAN: ketemu, urutan ':', lokal ngalahake --------------
    lib1, lib2 = w / "dalan1", w / "dalan2"
    gawe(lib1, "bareng.jowo", 'iki SAKA = "dalan siji"\n')
    gawe(lib2, "bareng.jowo", 'iki SAKA = "dalan loro"\n')
    gawe(lib2, "mung_loro/utama.jowo", 'iki SAKA = "paket dalan loro"\n')
    d = w / "dalan"
    kudu("JOWO_DALAN ':' sing kapisan menang, paket ing dalan kapindho ketemu",
         gawe(d, "utama.jowo", '''nganggo bareng
nganggo mung_loro

nulis bareng.SAKA
nulis mung_loro.SAKA
'''), ["dalan siji", "paket dalan loro"],
         env={"JOWO_DALAN": f"{lib1}:{lib2}"})
    gawe(d, "bareng.jowo", 'iki SAKA = "lokal"\n')
    kudu("lokal ngalahake JOWO_DALAN",
         gawe(d, "lokal_menang.jowo", 'nganggo bareng\n\nnulis bareng.SAKA\n'),
         ["lokal"], env={"JOWO_DALAN": f"{lib1}:{lib2}"})

    # ---- Impor kutip lawas, kalebu jeneng padha karo baku -------------
    d = w / "kutip"
    gawe(d, "alat_lawas.jowo", '''fungsi salam() -> tulisan:
    mbalekake "salam lawas"
''')
    gawe(d, "json.jowo", 'iki SAKA = "json lokal liwat kutip"\n')
    kudu("impor kutip lawas lan json.jowo lokal liwat kutip",
         gawe(d, "utama.jowo", '''nganggo "alat_lawas.jowo" dadi alat
nganggo "json.jowo" dadi jsonku

nulis alat.salam()
nulis jsonku.SAKA
'''), ["salam lawas", "json lokal liwat kutip"])

    # ---- Penolakan cetha ----------------------------------------------
    d = w / "puteran"
    gawe(d, "a.jowo", 'nganggo b\n\niki A = 1\n')
    gawe(d, "b.jowo", 'nganggo a\n\niki B = 2\n')
    ditolak("puteran impor ditolak",
            gawe(d, "utama.jowo", 'nganggo a\n\nnulis a.A\n'),
            ["puteran impor"])

    d = w / "ilang"
    ditolak("modul ilang, pesen nyebut sing digoleki",
            gawe(d, "utama.jowo", 'nganggo ora_ana_modul\n\nnulis 1\n'),
            ["modul 'ora_ana_modul' ora ketemu",
             str(d / "ora_ana_modul.jowo"),
             str(d / "ora_ana_modul" / "utama.jowo"),
             "modul baku:"])

    d = w / "tabrakan"
    gawe(d, "json.jowo", 'iki SAKA = "lokal"\n')
    kudu("jeneng baku dipesan, lokal senama ora nimpa",
         gawe(d, "utama.jowo", 'nganggo json\n\nnulis json.jinising(json.saka_utuh(1))\n'),
         ["utuh"])

    d = w / "rancu"
    gawe(d, "toko.jowo", 'iki SAKA = "berkas"\n')
    gawe(d, "toko/utama.jowo", 'iki SAKA = "paket"\n')
    ditolak("berkas + paket rancu ditolak",
            gawe(d, "utama.jowo", 'nganggo toko\n\nnulis toko.SAKA\n'),
            ["'toko' rancu", "toko.jowo", "toko/utama.jowo"])

    d = w / "njero"
    ditolak("_gui saka njaba pustaka ditolak",
            gawe(d, "utama.jowo", 'nganggo _gui\n\nnulis 1\n'),
            ["'_gui' iku extension njero"])

    # ---- Pustaka ilang: JOWO_PUSTAKA ora sah lan wadhah kosong --------
    d = w / "pustaka_ilang"
    sumber = gawe(d, "utama.jowo",
                  'nganggo json\n\nnulis json.jinising(json.nul())\n')
    ditolak("JOWO_PUSTAKA ora sah: butuh pustaka", sumber,
            ["modul baku 'json' butuh wadhah pustaka/", "JOWO_PUSTAKA"],
            env={"JOWO_PUSTAKA": str(w / "ora-ana-wadhah-iki")})
    kosong = w / "pustaka_kosong"
    kosong.mkdir()
    ditolak("wadhah pustaka kosong: berkas baku ilang", sumber,
            ["berkas pustaka baku", str(Path("lawas") / "json.jowo"), "ilang"],
            env={"JOWO_PUSTAKA": str(kosong)})

    # ---- Berkas pustaka pancen dienggo --------------------------------
    salinan = w / "pustaka_salinan"
    shutil.copytree(OYOD / "pustaka", salinan)
    tanggal = salinan / "lawas" / "tanggal.jowo"
    isi = tanggal.read_text(encoding="utf-8")
    priksa("pustaka/lawas/tanggal.jowo ngemot MENIT_SADINA = 1440",
           "MENIT_SADINA = 1440" in isi, isi)
    tanggal.write_text(isi.replace("MENIT_SADINA = 1440",
                                   "MENIT_SADINA = 999"), encoding="utf-8")
    d = w / "pustaka_dienggo"
    kudu("konstanta salinan pustaka ngowahi asil (JOWO_PUSTAKA)",
         gawe(d, "utama.jowo",
              'nganggo tanggal\n\nnulis tanggal.MENIT_SADINA\n'),
         ["999"], env={"JOWO_PUSTAKA": str(salinan)})

    # ---- Pemeriksa jinising liwat modul anyar --------------------------
    d = w / "jinising"
    gawe(d, "hitung.jowo", HITUNG)
    ditolak("jinising: socket.sambung(123, 1)",
            gawe(d, "a.jowo",
                 'nganggo socket\n\niki s = socket.sambung(123, 1)\n'),
            ["galat jinising", "socket.sambung"])
    ditolak("jinising: hitung.tikel(tulisan)",
            gawe(d, "b.jowo", 'nganggo hitung\n\nnulis hitung.tikel("x")\n'),
            ["galat jinising", "hitung.tikel"])
    ditolak("jinising: http.layani_alamat port tulisan",
            gawe(d, "c.jowo", '''nganggo http

fungsi nangani(klien: sambungan, p: panjaluk):
    http.kirim(klien, http.SUKSES, "x")

http.layani_alamat("127.0.0.1", "wolung ewu", nangani)
'''), ["galat jinising"])

    # ngrungokake/layani kabeh antarmuka: kompile wae, ora dilakokake.
    kudu("socket.ngrungokake + http.layani + http.SUKSES bisa dikompile",
         gawe(d, "kompile_wae.jowo", '''nganggo socket
nganggo http

fungsi nangani(klien: sambungan, p: panjaluk):
    http.kirim(klien, http.SUKSES, http.cara(p) + " " + http.jalur(p))

fungsi ora_dilakokake():
    iki s = socket.ngrungokake(0)
    nulis socket.bener(s)
    http.layani(0, nangani)

nulis "kompile wae", http.SUKSES, http.ORA_KETEMU
'''), ["kompile wae 200 404"])

    # ---- Socket echo: conto + klien Python + klien Jowo ---------
    d = w / "jaringan"
    d.mkdir()
    asil = kompile(CONTOH / "echo.jowo", d / "echo")
    priksa("contoh echo.jowo kompile", asil.returncode == 0,
           asil.stdout + asil.stderr)
    klien = gawe(d, "klien.jowo", '''nganggo socket

iki port = sakubeng_utuh("PORT", 0)
iki s = socket.sambung("127.0.0.1", port)
nulis "bener:", socket.bener(s)
socket.kirim(s, "halo jowo")
nulis socket.waca(s)
socket.tutup(s)
''')
    asil_klien = kompile(klien, d / "klien")
    priksa("klien socket.sambung kompile", asil_klien.returncode == 0,
           asil_klien.stdout + asil_klien.stderr)
    if asil.returncode == 0 and asil_klien.returncode == 0:
        port = port_bebas()
        proses = uripake(d / "echo", {"PORT": str(port)})
        try:
            siap = waca_baris(proses)
            priksa("echo ngrungokake_lokal ing 127.0.0.1 port bebas",
                   f"127.0.0.1 port {port}" in siap, siap)
            priksa("echo wangsulan klien Python",
                   takon_tcp(port, b"sugeng") == b"echo: sugeng")
            r = lakokake([d / "klien"], env={"PORT": str(port)}, wates=30)
            priksa("echo wangsulan klien Jowo socket.sambung",
                   r.returncode == 0 and "bener: true" in r.stdout
                   and "echo: halo jowo" in r.stdout,
                   r.stdout + r.stderr)
        finally:
            proses.kill()
            proses.wait(timeout=10)

    # ngrungokake_alamat langsung, siji klien banjur metu dhewe.
    port = port_bebas()
    server = gawe(d, "alamat.jowo", f'''nganggo socket

iki s = socket.ngrungokake_alamat("127.0.0.1", {port})
nulis "siap", socket.bener(s)
iki klien = socket.nampa(s)
socket.kirim(klien, "alamat: " + socket.waca(klien))
socket.tutup(klien)
''')
    asil = kompile(server, d / "alamat")
    priksa("socket.ngrungokake_alamat kompile", asil.returncode == 0,
           asil.stdout + asil.stderr)
    if asil.returncode == 0:
        proses = uripake(d / "alamat", {})
        try:
            siap = waca_baris(proses)
            wangsulan = takon_tcp(port, b"langsung")
            kode = proses.wait(timeout=10)
            priksa("socket.ngrungokake_alamat nyata, metu 0",
                   "siap true" in siap and wangsulan == b"alamat: langsung"
                   and kode == 0, f"{siap!r} {wangsulan!r} kode {kode}")
        finally:
            if proses.poll() is None:
                proses.kill()
                proses.wait(timeout=10)

    # ---- HTTP: conto server.jowo, /, /api, 404 ------------------------
    asil = kompile(CONTOH / "server.jowo", d / "server")
    priksa("contoh server.jowo kompile", asil.returncode == 0,
           asil.stdout + asil.stderr)
    if asil.returncode == 0:
        port = port_bebas()
        proses = uripake(d / "server", {"PORT": str(port)})
        try:
            # Baris "mlaku" ditulis sadurunge ngiket; coba panjaluk
            # nyata nganti server wangsulan, wates cetha.
            omah, pungkasan = b"", time.monotonic() + 15
            while time.monotonic() < pungkasan and proses.poll() is None:
                try:
                    omah = takon_http(port, "/")
                    break
                except OSError:
                    time.sleep(0.1)
            priksa("http GET / 200 Toko Sari",
                   b" 200 " in omah.split(b"\r\n", 1)[0]
                   and b"Toko Sari" in omah, omah[:400])
            api = takon_http(port, "/api")
            priksa("http GET /api kirim_json",
                   b" 200 " in api.split(b"\r\n", 1)[0]
                   and b'{"toko":"Toko Sari","kopi":15000}' in api, api[:400])
            ilang = takon_http(port, "/ora-ana")
            priksa("http GET /ora-ana 404",
                   b" 404 " in ilang.split(b"\r\n", 1)[0], ilang[:400])
        finally:
            proses.kill()
            proses.wait(timeout=10)

    # ---- GUI ing Xvfb yen ana ------------------------------------------
    if not shutil.which("xvfb-run", path=ENV["PATH"]):
        lewati("gui Xvfb", "xvfb-run ora ana ing PATH")
    elif not ana_pustaka("libgtk-3.so.0"):
        lewati("gui Xvfb", "pustaka libgtk-3.so.0 ora ana ing mesin iki")
    else:
        d = w / "gui"
        sumber = gawe(d, "utama.jowo", '''nganggo gui

fungsi rampung():
    nulis "sawise mlaku"
    gui.tutup()

nulis "wadah baku:", gui.JEMBAR_BAKU, gui.DHUWUR_BAKU
nulis "jendela:", gui.jendela("utama", "UjiModul", 320, 200)
nulis "tandha:", gui.tandha("utama", "kahanan", "Siap")
nulis "tombol:", gui.tombol("utama", "halo", "Halo", rampung)
gui.sawise(300, rampung)
nulis "mlaku:", gui.mlaku()
''')
        asil = kompile(sumber, d / "gui")
        priksa("gui kompile", asil.returncode == 0, asil.stdout + asil.stderr)
        asil_contoh = kompile(CONTOH / "jendela.jowo", d / "jendela")
        priksa("contoh jendela.jowo kompile", asil_contoh.returncode == 0,
               asil_contoh.stdout + asil_contoh.stderr)
        if asil.returncode == 0:
            r = lakokake(["xvfb-run", "-a", d / "gui"], wates=60)
            weton = r.stdout + r.stderr
            priksa("gui jendela/tandha/tombol/sawise/tutup ing Xvfb",
                   r.returncode == 0
                   and all(b in weton for b in (
                       "wadah baku: 800 600", "jendela: true",
                       "tandha: true", "tombol: true",
                       "sawise mlaku", "mlaku: true")), weton)

    # ---- Conto utama persis, rapikake, peling --------------------------
    d = w / "contoh"
    d.mkdir()
    asil = kompile(CONTOH / "utama.jowo", d / "utama")
    priksa("contoh utama.jowo kompile", asil.returncode == 0,
           asil.stdout + asil.stderr)
    if asil.returncode == 0:
        r = lakokake([d / "utama"], wates=30)
        priksa("contoh utama.jowo weton persis",
               r.returncode == 0 and r.stdout == (
                   "Toko Sari\nkopi: 15000\ntikel kopi: 45000\n"
                   "loro kopi karo pajak 10 persen: 33000\n"
                   "menit sadina: 1440\n"
                   '{"toko":"Toko Sari","gunggung":33000}\n'),
               r.stdout + r.stderr)
    berkas_contoh = sorted(CONTOH.glob("*.jowo")) + [CONTOH / "toko" / "utama.jowo"]
    r = lakokake([JOWO, "rapikake", "--priksa", *berkas_contoh])
    priksa("rapikake --priksa conto modul", r.returncode == 0,
           r.stdout + r.stderr)
    r = lakokake([JOWO, "peling", "--kenceng", *berkas_contoh])
    priksa("peling --kenceng conto modul tanpa peling",
           r.returncode == 0 and "ora ana peling" in r.stdout + r.stderr,
           r.stdout + r.stderr)

    # ---- CLI langsung lan -c nganggo json ------------------------------
    d = w / "cli"
    sumber = gawe(d, "utama.jowo",
                  'nganggo json\n\nnulis "langsung", json.jinising(json.saka_utuh(7))\n')
    r = lakokake([JOWO, sumber], wates=60)
    priksa("CLI langsung nganggo json",
           r.returncode == 0 and "langsung utuh" in r.stdout,
           r.stdout + r.stderr)
    r = lakokake([JOWO, "-c",
                  'nganggo json\nnulis "saka -c", json.jinising(json.nul())'],
                 wates=60)
    priksa("CLI -c nganggo json",
           r.returncode == 0 and "saka -c nul" in r.stdout,
           r.stdout + r.stderr)

    # ---- Cache owah yen modul lokal owah -------------------------------
    d = w / "cache_modul"
    gawe(d, "hitung.jowo", HITUNG)
    sumber = gawe(d, "utama.jowo", 'nganggo hitung\n\nnulis hitung.tikel(4)\n')
    kapisan = lakokake([JOWO, sumber], wates=60)
    gawe(d, "hitung.jowo", HITUNG.replace("n * 3", "n * 10"))
    kapindho = lakokake([JOWO, sumber], wates=60)
    priksa("cache ora basi: modul lokal owah, asil owah",
           kapisan.returncode == 0 and kapisan.stdout.strip() == "12"
           and kapindho.returncode == 0 and kapindho.stdout.strip() == "40",
           f"kapisan {kapisan.stdout + kapisan.stderr!r} "
           f"kapindho {kapindho.stdout + kapindho.stderr!r}")

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus, {len(GAGAL)} gagal, "
          f"{len(LEWATI)} dilewati"
          + (f"; gagal: {GAGAL}" if GAGAL else "")
          + (f"; dilewati: {LEWATI}" if LEWATI else ""))
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
