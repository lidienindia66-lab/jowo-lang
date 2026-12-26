#!/usr/bin/env python3
"""E2E Windows Jowo v0.2.0 (Win32 wiwit Wojo v0.1.0): cross-compile x86_64-pc-windows-gnu saka
Linux + Wine ing Xvfb. Iki DUDU bukti PC Windows sungguhan.

Sing dipriksa: jowo.exe kompiler dhewe (kompile silang
kompiler/utama.jowo nganggo binari bootstrap, --version/--help,
--rust galat migrasi, .jawa ditolak ing Wine), program .jowo CLI +
modul lokal + data + kabeh bita 0..255 atomik (BCryptGenRandom) +
tanggal lokal, .exe miturut target (-o tanpa ekstensi, gawan,
proyek asil/), resource manifest Common Controls 6 + ikon tanpa
windres (objdump .rsrc), server web .jowo ing Wine dijawab saka
Linux kalebu traversal ..\\ lan ../, GUI .jowo Win32 tenan (isian,
tombol/callback, centhang, pilihan, tandha maju, tabel, timer,
pituduh, API durung didhukung gagal cetho) + screenshot, conto
uji/fixtures/contoh-lama/gui_jowo lan uji/fixtures/contoh-lama/halo_windows (halo berjendela siap
klik, dudu halo.jowo konsol sing langsung rampung) dikompile
kanggo Windows lan ngenteni ing Wine, gui_jowo uga kanggo Linux, webkit/layanan/
MSVC ditolak cetho nalika kompile.

Tanpa toolchain Windows/Wine/Xvfb rangkaian iki DILEWATI mawa sebab
sing cetha (metu 0), supaya kabeh.py ora abang ing mesin tanpa
mingw/Wine. Prefix Wine ing ~/.cache/jowo-windows-uji (dudu /tmp:
prefix Wine atusan MB lan /tmp cilik gampang kebak); ganti nganggo
JOWO_WINEPREFIX. Screenshot GUI menyang JOWO_WINDOWS_SCREENSHOT yen
disetel.

Kompile ing njero Windows/Wine nganggo backend asli PE tanpa
rustc; diuji ing kene lan ing uji/backend_pe_e2e.py.

Jalankan: python3 uji/windows_e2e.py
Binari utama dari JOWO_BIN/JOWO atau asil/jowo.
"""
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import re
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
TARGET = "x86_64-pc-windows-gnu"
ENV = dict(os.environ, PATH=os.pathsep.join(
    p for p in os.environ.get("PATH", "").split(os.pathsep)
    if p and Path(p) != Path.home() / ".cargo/bin"))
PREFIX = Path(os.environ.get(
    "JOWO_WINEPREFIX", Path.home() / ".cache" / "jowo-windows-uji" / "wineprefix"))
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {str(katerangan)[:700]}"))
    if not kahanan:
        GAGAL.append(jeneng)


def golek_wine():
    for calon in (shutil.which("wine64", path=ENV["PATH"]),
                  shutil.which("wine", path=ENV["PATH"]),
                  "/usr/lib/wine/wine64"):
        if calon and Path(calon).exists():
            return calon
    return None


def sebab_dilewati():
    # Backend asli menulis PE sendiri: prasyarat hanya Wine dan
    # alat screenshot, bukan rustc/mingw/Cargo.
    ilang = []
    if not JOWO.is_file():
        ilang.append(f"binari Jowo bootstrap ora ana ing {JOWO}")
    if not golek_wine():
        ilang.append("Wine ora ana")
    for alat in ("Xvfb", "ffmpeg"):
        if not shutil.which(alat, path=ENV["PATH"]):
            ilang.append(f"{alat} ora ana")
    return "; ".join(ilang) if ilang else None


WINE = golek_wine()


def env_wine(display=None, **tambahan):
    e = dict(ENV, WINEPREFIX=str(PREFIX), WINEDEBUG="-all",
             WINEDLLOVERRIDES="mscoree,mshtml=")
    if display:
        e["DISPLAY"] = display
    e.update({k: str(v) for k, v in tambahan.items()})
    return e


def pateni_wineserver():
    server = Path(WINE).parent / "wineserver64"
    if server.exists():
        subprocess.run([str(server), "-k"], env=env_wine(),
                       capture_output=True)
        time.sleep(1)


def wine(exe, *argumen, cwd=None, wates=90, **tambahan):
    return subprocess.run([WINE, str(exe), *argumen], text=True,
                          capture_output=True, cwd=cwd, timeout=wates,
                          env=env_wine(**tambahan))


def kompile(w, berkas, *argumen):
    return subprocess.run([str(JOWO), str(berkas), *argumen], text=True,
                          capture_output=True, cwd=w, timeout=300, env=ENV)


def kompile_windows(w, berkas, weton, *liyane):
    return kompile(w, berkas, "-o", weton, "--target", TARGET, *liyane)


CLI = '''nganggo hitung
nganggo data
nganggo sistem

fungsi gawe_bita() -> dhaptar<utuh>:
    iki d: dhaptar<utuh> = []
    iki i = 0
    nalika i < 1024:
        tambah(d, i % 256)
        i = i + 1
    mbalekake d

fungsi bita_mlaku() -> asil<utuh, tulisan>:
    iki n = simpen_bita("bita.bin", gawe_bita())?
    iki wali = waca_bita("bita.bin")?
    iki g = 0
    iki i = 0
    nalika i < dawa(wali):
        g = g + wali[i] * (i % 1009 + 1)
        i = i + 1
    nulis "bita", n, dawa(wali), g, wali[0], wali[255], wali[256]
    mbalekake Kasil(n)

fungsi lokal() -> tulisan:
    cocogake sistem.wektu_urai("2026-07-01T12:00:00Z"):
        Kasil(t):
            cocogake sistem.wektu_ing_lokal(t):
                Kasil(l): mbalekake sistem.wektu_dadi_iso(l)
                Kliru(e): mbalekake "KLIRU " + e
        Kliru(e): mbalekake "KLIRU " + e

iki papan = data.saka_csv("jeneng,umur\\nArin,20\\nBudi,21\\n")
nulis "cli", hitung.tikel(14), data.kothak(papan, 0, "jeneng"), data.akeh_baris(papan), argumen(0)
cocogake bita_mlaku():
    Kasil(n): nulis "bita-kasil", n
    Kliru(e):
        nulis_galat("bita kliru: " + e)
        metu(1)
nulis "atomik", nulis_berkas("cathetan.txt", "saka Jowo Windows\\n"), waca_berkas("cathetan.txt")
nulis "lokal", lokal()
'''

SERVER = '''nganggo web

fungsi omah(klien: sambungan, p: panjaluk):
    web.rute_kaca(klien, 200, "<h1>Jowo Windows</h1>")

fungsi api(klien: sambungan, p: panjaluk):
    web.rute_json(klien, 200, "{\\"basa\\":\\"jowo\\",\\"angka\\":42}")

iki a = web.rute_jupuk("/", omah)
iki b = web.rute_jupuk("/api", api)
iki c = web.rute_ajeg("/ajeg", "statis")
nulis "siyap", a, b, c
web.rute_mlaku("127.0.0.1", sakubeng_utuh("PORT_UJI", 18777))
'''

GUI = '''nganggo gui

fungsi tambah_barang():
    iki jeneng = gui.isine("jeneng")
    yen gui.dicenthang("penting"):
        jeneng = jeneng + " *"
    gui.nambah_baris_tabel("tabel", [jeneng, gui.isine("kategori"), "24"])
    gui.atur_maju("maju", 0.65)
    gui.atur_isi("kahanan", "Katambah: " + jeneng)

fungsi uji():
    gui.atur_isi("jeneng", "Kopi tubruk")
    gui.nutul("tambah")
    iki bukti = "katon=" + dadi_tulisan(gui.katon("utama"))
    bukti = bukti + " baris=" + dadi_tulisan(gui.cacah_baris_tabel("tabel"))
    bukti = bukti + " kothak=" + gui.kothak_tabel("tabel", 0, 0)
    bukti = bukti + " kategori=" + gui.kothak_tabel("tabel", 0, 1)
    bukti = bukti + " centhang=" + dadi_tulisan(gui.dicenthang("penting"))
    bukti = bukti + " maju=" + dadi_tulisan(gui.majune("maju"))
    bukti = bukti + " kahanan=" + gui.isine("kahanan")
    bukti = bukti + " tab=" + dadi_tulisan(gui.tab("utama", "tab_uji"))
    bukti = bukti + " css=" + dadi_tulisan(gui.gaya_css("label { color: red; }"))
    bukti = bukti + " kapencet=" + gui.tombol_kapencet()
    bukti = bukti + " busak=" + dadi_tulisan(gui.busak_kelas("tambah", "aktif"))
    bukti = bukti + " busak_ala=" + dadi_tulisan(gui.busak_kelas("ora-ana", "aktif"))
    bukti = bukti + " css_optin=" + dadi_tulisan(gui.gaya_css("button{border:2px solid #f59e0b;border-radius:10px;text-align:left;} label{border-bottom:2px solid #f59e0b;text-align:right;}"))
    bukti = bukti + " grid=" + dadi_tulisan(gui.grid("utama", "grid_uji"))
    nulis_berkas("bukti-gui.txt", bukti + "\\n")
    nulis "bukti", bukti

fungsi rampung():
    gui.tutup()

gui.gaya("peteng")
gui.jendela("utama", "Barang Toko Jowo", 760, 520)
gui.judhul("utama", "judhul", "Barang Toko Jowo")
gui.baris("utama", "isi")
gui.atur_ngembang("isi", bener)
gui.kolom("isi", "formulir")
gui.atur_ukuran("formulir", 230, -1)
gui.tandha("formulir", "tandha_jeneng", "Jeneng barang")
gui.isian("formulir", "jeneng", "")
nulis "pituduh:", gui.pituduh("jeneng", "Tuladha: Kopi tubruk")
gui.tandha("formulir", "tandha_kategori", "Kategori")
gui.pilihan("formulir", "kategori", ["Panganan", "Omben", "Liyane"])
gui.centhang("formulir", "penting", "Barang penting", bener)
gui.tombol("formulir", "tambah", "Tambah", tambah_barang)
gui.kolom("isi", "tengen")
gui.atur_ngembang("tengen", bener)
gui.gulung("tengen", "gulung_tabel")
gui.tabel("gulung_tabel", "tabel", ["Jeneng", "Kategori", "Stok"])
gui.tandha_maju("tengen", "maju")
gui.tandha("tengen", "kahanan", "Siap")
gui.sawise(700, uji)
gui.sawise(6000, rampung)
nulis "mlaku:", gui.mlaku()
'''


def panjaluk_mentah(port, dalan):
    with socket.create_connection(("127.0.0.1", port), timeout=10) as s:
        s.sendall(f"GET {dalan} HTTP/1.1\r\nHost: 127.0.0.1\r\n"
                  "Connection: close\r\n\r\n".encode())
        isi = b""
        while True:
            potong = s.recv(65536)
            if not potong:
                break
            isi += potong
    return isi.decode("utf-8", "replace")


def main():
    sebab = sebab_dilewati()
    if sebab:
        print(f"LEWATI windows: {sebab}")
        return 0
    PREFIX.parent.mkdir(parents=True, exist_ok=True)
    w = Path(tempfile.mkdtemp(prefix="jowo-windows-e2e-"))
    print(f"wadhah uji: {w} (Wine, dudu PC Windows)")

    # ---- jowo.exe kompiler dhewe ----
    # jowo.exe dibangun kompile silang sumber kompiler Jowo memakai
    # binari bootstrap backend asli, bukan Cargo.
    jowo_exe = w / "jowo.exe"
    r = subprocess.run([str(JOWO), str(OYOD / "kompiler" / "utama.jowo"),
                        "-o", str(jowo_exe), "--target", TARGET,
                        "--backend=asli"],
                       text=True, capture_output=True, cwd=OYOD,
                       timeout=900, env=ENV)
    priksa("jowo.exe cross-compile backend asli",
           r.returncode == 0 and jowo_exe.is_file(),
           r.stdout + r.stderr)
    # Tata letak sing bakal ditampa pangguna: jowo.exe + pustaka/.
    omah = w / "jowo-windows"
    omah.mkdir()
    shutil.copy2(jowo_exe, omah / "jowo.exe")
    shutil.copytree(OYOD / "pustaka", omah / "pustaka")
    versi = re.search(r'mbalekake "([0-9.]+)"',
                       (OYOD / "kompiler" / "cli_dhasar.jowo").read_text(),
                       re.M).group(1)
    r = wine(omah / "jowo.exe", "--version", cwd=omah)
    priksa("jowo.exe --version ing Wine",
           r.returncode == 0 and f"jowo {versi}" in r.stdout, r.stdout + r.stderr)
    r = wine(omah / "jowo.exe", "--help", cwd=omah)
    priksa("jowo.exe --help ing Wine",
           r.returncode == 0 and "x86_64-pc-windows-gnu" in r.stdout,
           r.stdout + r.stderr)
    (omah / "lawas.jawa").write_text('nulis "lawas"\n')
    r = wine(omah / "jowo.exe", "lawas.jawa", cwd=omah)
    priksa(".jawa ditolak ing jowo.exe",
           r.returncode != 0 and ".jowo" in (r.stdout + r.stderr),
           r.stdout + r.stderr)
    # --rust di jowo.exe sekarang galat migrasi, bukan codegen.
    (omah / "jendela.jowo").write_text(
        'nganggo gui\ngui.jendela("utama", "X", 300, 200)\ngui.mlaku()\n')
    r = wine(omah / "jowo.exe", "--rust", "jendela.jowo", cwd=omah)
    priksa("jowo.exe --rust galat migrasi",
           r.returncode != 0
           and "sudah dihapus pada Jowo v0.34.0" in r.stderr,
           (r.stdout + r.stderr)[:500])
    # Kompile di dalam Wine tanpa rustc: jalur bawaan dan
    # --backend=asli sama-sama menulis PE sendiri.
    (omah / "halo.jowo").write_text('nulis "halo"\n')
    r = wine(omah / "jowo.exe", "halo.jowo", "-o", "halo", cwd=omah)
    priksa("jowo.exe kompile PE bawaan tanpa rustc",
           r.returncode == 0 and (omah / "halo.exe").is_file()
           and not list(PREFIX.rglob("rustc.exe")),
           r.stdout + r.stderr)
    r = wine(omah / "jowo.exe", "halo.jowo", "-o", "halo-asli",
             "--backend=asli", cwd=omah)
    priksa("jowo.exe --backend=asli kompile PE tanpa rustc",
           r.returncode == 0 and (omah / "halo-asli.exe").is_file(),
           r.stdout + r.stderr)
    r = wine(omah / "halo-asli.exe", cwd=omah)
    priksa("halo-asli.exe asil kompile ing Wine mlaku",
           r.returncode == 0 and "halo" in r.stdout, r.stdout + r.stderr)
    objdump = shutil.which("x86_64-w64-mingw32-objdump", path=ENV["PATH"])
    if objdump:
        x = subprocess.run([objdump, "-x", str(omah / "jowo.exe")], text=True,
                           capture_output=True).stdout
        priksa("jowo.exe .rsrc manifest+ikon",
               "Resource Directory" in x and "0x000018" in x and "0x000003" in x)

    # ---- CLI/data/bita/modul lokal ----
    (w / "hitung.jowo").write_text(
        "fungsi tikel(n: utuh) -> utuh:\n    mbalekake n * 3\n")
    (w / "utama.jowo").write_text(CLI)
    r = kompile_windows(w, "utama.jowo", "program")
    priksa("CLI cross-compile, -o tanpa ekstensi dadi .exe",
           r.returncode == 0 and (w / "program.exe").is_file()
           and "program.exe" in r.stdout, r.stdout + r.stderr)
    r = wine(w / "program.exe", "sugeng", cwd=w)
    g = sum((i % 256) * (i % 1009 + 1) for i in range(1024))
    priksa("CLI+modul lokal+data ing Wine",
           r.returncode == 0 and "cli 42 Arin 2 sugeng" in r.stdout,
           r.stdout + r.stderr)
    priksa("kabeh bita 0..255 atomik ing Wine (BCrypt)",
           f"bita 1024 1024 {g} 0 255 0" in r.stdout
           and (w / "bita.bin").read_bytes() == bytes(i % 256 for i in range(1024)),
           r.stdout + r.stderr)
    priksa("nulis_berkas atomik + tanggal lokal Windows",
           "atomik true saka Jowo Windows" in r.stdout
           and "lokal 2026-07-01T" in r.stdout and "KLIRU" not in r.stdout,
           r.stdout + r.stderr)
    if objdump:
        x = subprocess.run([objdump, "-x", str(w / "program.exe")], text=True,
                           capture_output=True).stdout
        isi = (w / "program.exe").read_bytes()
        priksa(".exe asil kompile: .rsrc + manifest Common Controls 6 + ikon PNG",
               "0x000018" in x and b"Microsoft.Windows.Common-Controls" in isi
               and b"\x89PNG" in isi)
        dll = subprocess.run([objdump, "-p", str(w / "program.exe")], text=True,
                             capture_output=True).stdout
        priksa("impor bcrypt.dll, tanpa DLL mingw",
               "bcrypt.dll" in dll and "libgcc" not in dll
               and "libwinpthread" not in dll, dll[-600:])

    # Weton gawan lan proyek.
    (w / "gawan.jowo").write_text('nulis "gawan"\n')
    r = kompile(w, "gawan.jowo", "--target", TARGET)
    priksa("weton gawan .exe", r.returncode == 0 and (w / "gawan.exe").is_file(),
           r.stdout + r.stderr)
    p = w / "proyek"; p.mkdir()
    (p / "jowo.proyek").write_text(f"jeneng = aplikasiku\ntarget = {TARGET}\n")
    (p / "utama.jowo").write_text('nulis "saka proyek"\n')
    r = subprocess.run([str(JOWO), "bangun"], text=True, capture_output=True,
                       cwd=p, timeout=300, env=ENV)
    priksa("proyek bangun target Windows dadi asil/aplikasiku.exe",
           r.returncode == 0 and (p / "asil" / "aplikasiku.exe").is_file(),
           r.stdout + r.stderr)
    r = wine(p / "asil" / "aplikasiku.exe", cwd=p)
    priksa("asil proyek mlaku ing Wine", "saka proyek" in r.stdout,
           r.stdout + r.stderr)

    # --ikon pangguna karo target Windows oleh; MSVC/webkit/layanan ora.
    r = kompile_windows(w, "gawan.jowo", "berikon", "--ikon",
                        str(OYOD / "aset" / "jowo-icon-256.png"))
    priksa("--ikon + --target Windows oleh, tanpa .desktop",
           r.returncode == 0 and (w / "berikon.exe").is_file()
           and not list(w.glob("*.desktop")), r.stdout + r.stderr)
    r = kompile(w, "gawan.jowo", "-o", "x", "--target", "x86_64-pc-windows-msvc")
    priksa("MSVC ditolak cetho",
           r.returncode != 0 and "durung didhukung" in r.stderr
           and TARGET in r.stderr, r.stdout + r.stderr)
    (w / "situs.jowo").write_text(
        'nganggo webkit\nwebkit.jendela("utama", "X", 800, 600)\nwebkit.mlaku()\n')
    r = kompile_windows(w, "situs.jowo", "situs")
    priksa("webkit ditolak cetho kanggo Windows",
           r.returncode != 0 and "webkit ora didhukung ing Windows" in r.stderr
           and "nganggo webview2" in r.stderr,
           r.stdout + r.stderr)
    (w / "db.jowo").write_text(
        'nganggo layanan\nfungsi bukak() -> asil<utuh, tulisan>:\n'
        '    iki db = layanan.bukak_panyimpen("x.db")?\n    mbalekake Kasil(1)\n'
        'nulis "db"\n')
    r = kompile_windows(w, "db.jowo", "db")
    priksa("layanan ditolak cetho kanggo Windows",
           r.returncode != 0 and "layanan durung didhukung ing Windows" in r.stderr,
           r.stdout + r.stderr)

    # Media oleh dikompile (ffmpeg Windows liwat PATH, ora dibundel).
    (w / "media.jowo").write_text(
        'nganggo media\nnulis "ffmpeg ana:", media.kasedhiya()\n')
    r = kompile_windows(w, "media.jowo", "media")
    priksa("media cross-compile Windows", r.returncode == 0, r.stdout + r.stderr)
    r = wine(w / "media.exe", cwd=w)
    priksa("media mlaku ing Wine tanpa ffmpeg, ora crash",
           r.returncode == 0 and "ffmpeg ana:" in r.stdout, r.stdout + r.stderr)

    # ---- Server web ing Wine, dijawab saka Linux ----
    (w / "statis").mkdir(exist_ok=True)
    (w / "statis" / "halo.txt").write_text("berkas ajeg Jowo\n")
    (w / "rahasia.txt").write_text("RAHASIA-ORA-OLEH-METU\n")
    (w / "server.jowo").write_text(SERVER)
    r = kompile_windows(w, "server.jowo", "server")
    priksa("server web cross-compile", r.returncode == 0, r.stdout + r.stderr)
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    pateni_wineserver()
    server = subprocess.Popen([WINE, str(w / "server.exe")], cwd=w,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, env=env_wine(PORT_UJI=port))
    try:
        siyap = False
        for _ in range(120):
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=1):
                    siyap = True; break
            except OSError:
                if server.poll() is not None:
                    break
                time.sleep(0.5)
        priksa("server .jowo ing Wine ngrungokake", siyap, f"port {port}")
        if siyap:
            omah_w = panjaluk_mentah(port, "/")
            api = panjaluk_mentah(port, "/api")
            ajeg = panjaluk_mentah(port, "/ajeg/halo.txt")
            priksa("HTTP saka Linux: kaca + JSON + berkas ajeg",
                   "200" in omah_w.splitlines()[0] and "Jowo Windows" in omah_w
                   and '"angka":42' in api and "berkas ajeg Jowo" in ajeg,
                   omah_w[:300] + api[:300] + ajeg[:300])
            for jeneng, dalan in [
                    ("traversal ..\\ (persen)", "/ajeg/..%5Crahasia.txt"),
                    ("traversal ../ (persen)", "/ajeg/..%2Frahasia.txt"),
                    ("traversal titik loro", "/ajeg/C%3A%5Crahasia.txt")]:
                wangsulan = panjaluk_mentah(port, dalan)
                priksa(jeneng + " ditolak",
                       "RAHASIA-ORA-OLEH-METU" not in wangsulan
                       and " 200 " not in wangsulan.splitlines()[0],
                       wangsulan[:300])
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()
        pateni_wineserver()

    # ---- GUI .jowo Win32 + screenshot ----
    (w / "gui.jowo").write_text(GUI)
    r = kompile_windows(w, "gui.jowo", "gui")
    priksa("GUI .jowo cross-compile Win32", r.returncode == 0,
           r.stdout + r.stderr)
    if objdump:
        dll = subprocess.run([objdump, "-p", str(w / "gui.exe")], text=True,
                             capture_output=True).stdout
        priksa("GUI nautake USER32/GDI32/COMCTL32/comdlg32/SHELL32",
               all(d in dll for d in ("USER32.dll", "GDI32.dll", "COMCTL32.dll",
                                      "comdlg32.dll", "SHELL32.dll")), dll[-800:])
    disp = f":{200 + os.getpid() % 400}"
    xvfb = subprocess.Popen(["Xvfb", disp, "-screen", "0", "1280x900x24"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            env=ENV)
    time.sleep(1)
    try:
        proses = subprocess.Popen([WINE, str(w / "gui.exe")], cwd=w,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  text=True, env=env_wine(display=disp))
        bukti = w / "bukti-gui.txt"
        for _ in range(80):
            if bukti.is_file() or proses.poll() is not None:
                break
            time.sleep(0.5)
        time.sleep(1)
        png = Path(os.environ.get("JOWO_WINDOWS_SCREENSHOT",
                                  w / "gui-jowo-wine.png"))
        png.parent.mkdir(parents=True, exist_ok=True)
        s = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f",
                            "x11grab", "-draw_mouse", "0", "-video_size",
                            "1280x900", "-i", disp, "-frames:v", "1", str(png)],
                           capture_output=True, env=dict(ENV, DISPLAY=disp))
        weton, galat = proses.communicate(timeout=60)
        isi_bukti = bukti.read_text() if bukti.is_file() else ""
        priksa("GUI mlaku: pituduh (manifest) + callback timer/tombol",
               proses.returncode == 0 and "pituduh: true" in weton
               and "mlaku: true" in weton, weton + galat)
        priksa("GUI bukti: tabel/centhang/pilihan/maju/kahanan",
               "katon=true" in isi_bukti and "baris=1" in isi_bukti
               and "kothak=Kopi tubruk *" in isi_bukti
               and "kategori=Panganan" in isi_bukti
               and "centhang=true" in isi_bukti and "maju=0.65" in isi_bukti
               and "kahanan=Katambah: Kopi tubruk *" in isi_bukti, isi_bukti)
        priksa("tab/CSS v0.1.5 mlaku, grid isih gagal cetho",
               "tab=true" in isi_bukti and "css=true" in isi_bukti
               and "kapencet=tambah" in isi_bukti
               and "busak=true" in isi_bukti
               and "busak_ala=false" in isi_bukti
               and "css_optin=true" in isi_bukti
               and "grid=false" in isi_bukti
               and "durung didhukung ing Windows" in galat, isi_bukti + galat)
        priksa("screenshot GUI Wine+Xvfb",
               s.returncode == 0 and png.is_file() and png.stat().st_size > 5000,
               f"{png} {png.stat().st_size if png.is_file() else 0}")
        print(f"screenshot: {png}")
    finally:
        pateni_wineserver()
        xvfb.terminate()

    # ---- Conto gui_jowo loro-lorone ----
    conto = OYOD / "uji" / "fixtures" / "contoh-lama" / "gui_jowo" / "utama.jowo"
    r = kompile_windows(w, conto, "barang-windows")
    priksa("uji/fixtures/contoh-lama/gui_jowo dadi .exe Win32",
           r.returncode == 0 and (w / "barang-windows.exe").is_file(),
           r.stdout + r.stderr)
    r = kompile_windows(w, OYOD / "uji" / "fixtures" / "contoh-lama" / "halo_windows" / "utama.jowo",
                        "halo-windows")
    priksa("uji/fixtures/contoh-lama/halo_windows dadi .exe Win32 siap klik",
           r.returncode == 0 and (w / "halo-windows.exe").is_file(),
           r.stdout + r.stderr)
    if sys.platform.startswith("linux") and Path("/usr/lib/x86_64-linux-gnu/libgtk-3.so.0").exists():
        r = kompile(w, conto, "-o", "barang-linux")
        priksa("uji/fixtures/contoh-lama/gui_jowo kode sing padha dadi Linux GTK",
               r.returncode == 0 and (w / "barang-linux").is_file(),
               r.stdout + r.stderr)
    else:
        print("LEWATI conto Linux GTK: GTK3 ora ana ing mesin iki")

    # Conto sing padha dilakokake tenan loro-lorone: jendela kudu isih
    # urip sawise sawetara detik ing Xvfb (ora crash nalika mbukak).
    disp = f":{600 + os.getpid() % 300}"
    xvfb = subprocess.Popen(["Xvfb", disp, "-screen", "0", "1280x900x24"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            env=ENV)
    time.sleep(1)
    try:
        proses = subprocess.Popen([WINE, str(w / "barang-windows.exe")], cwd=w,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, env=env_wine(display=disp))
        time.sleep(6)
        urip = proses.poll() is None
        priksa("uji/fixtures/contoh-lama/gui_jowo .exe mbukak ing Wine+Xvfb", urip)
        proses.terminate()
        try:
            proses.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proses.kill()
        pateni_wineserver()
        # Halo siap klik kudu NGENTENI (ora langsung metu kaya
        # halo.jowo konsol): isih urip sawise sawetara detik, banjur
        # dipotret lan dipateni uji.
        proses = subprocess.Popen([WINE, str(w / "halo-windows.exe")], cwd=w,
                                  stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT,
                                  text=True, env=env_wine(display=disp))
        time.sleep(6)
        priksa("uji/fixtures/contoh-lama/halo_windows .exe ngenteni ing Wine+Xvfb (ora metu dhewe)",
               proses.poll() is None)
        png_halo = w / "halo-windows-wine.png"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f",
                        "x11grab", "-draw_mouse", "0", "-video_size",
                        "1280x900", "-i", disp, "-frames:v", "1",
                        str(png_halo)], capture_output=True,
                       env=dict(ENV, DISPLAY=disp))
        print(f"screenshot halo_windows: {png_halo}")
        proses.terminate()
        try:
            proses.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proses.kill()
        pateni_wineserver()
        if (w / "barang-linux").is_file():
            proses = subprocess.Popen([str(w / "barang-linux")], cwd=w,
                                      stdout=subprocess.PIPE,
                                      stderr=subprocess.STDOUT, text=True,
                                      env=dict(ENV, DISPLAY=disp))
            time.sleep(4)
            priksa("uji/fixtures/contoh-lama/gui_jowo Linux GTK mbukak ing Xvfb",
                   proses.poll() is None)
            proses.terminate()
            try:
                proses.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proses.kill()
    finally:
        pateni_wineserver()
        xvfb.terminate()

    print(f"windows: {CACAH - len(GAGAL)}/{CACAH} lulus (cross-compile + Wine, "
          "dudu PC Windows)")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
