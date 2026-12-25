#!/usr/bin/env python3
"""E2E ikon aplikasi jawascript v0.17.0 (--ikon lan `ikon =` proyek).

Yang dibuktikan: program CLI/GUI/WebKit dikompile backend asli
dengan --ikon menanam byte PNG persis di binari (tanpa jalan
sumber), plus launcher .desktop dan salinan PNG; --rust dan
--backend=rust adalah galat migrasi v0.34.0; --ikon tanpa -o,
dengan --target, di REPL/run, PNG rusak/JPG/terlalu kecil/hilang
semua ditolak tanpa binari; argumen program `-- --ikon` tetap
argumen; -c --ikon; tiga berkas di wadah dan nama dengan spasi,
isi dan izin .desktop persis, `gio launch` sungguhan bila ada,
dibangun lagi dengan ikon lain; .desktop buatan orang ditolak
sebelum kompile dan jebakan rustc tidak dipanggil; proyek
berikon (bangun/lakokake/uji tanpa ikon, template, traversal,
target host mekanisme Jowo).

Ing Xvfb: jendela GUI loro lan conto uji/fixtures/contoh-lama/ikon _NET_WM_ICON-e diwaca
saka server X sungguhan (kuwi sing diwaca taskbar X11) — ukuran lan
warna PNG persis, sanadyan berkas PNG sumber lan salinane wis
disingkirake sadurunge dilakokake; PNG CRC bener nanging IDAT karangan
ora nggagalake jendela; jendela WebKit + trapan yen pustakane ana.
Tanpa Xvfb/GTK3 bageyan jendela DILEWATI karo sebab cetha, liyane
tetep mlaku.

Jalankan: python3 uji/ikon_e2e.py
Binari utama dari JOWO_BIN/JOWO atau asil/jowo (bootstrap).
"""
import ctypes
import hashlib
import os
import platform
import shutil
import stat
import struct
import subprocess
import sys
import tempfile
import time
import zlib
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
PATH = os.pathsep.join(
    p for p in os.environ.get("PATH", "").split(os.pathsep)
    if p and Path(p) != Path.home() / ".cargo/bin")
GAGAL = []
CACAH = 0
# Warna sing ora bakal tabrakan karo ikon gawan tema apa wae.
WARNA = (0x12, 0x8A, 0xC8, 0xFF)
ARGB = 0xFF128AC8


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def env_dhasar(td, **tambahan):
    # HOME tidak diganti; proses jendela/gio diberi HOME
    # sementara sendiri. PATH tanpa ~/.cargo/bin (nol Rust).
    e = dict(os.environ, PATH=PATH, JOWO_CACHE=str(td / "cache"))
    e.pop("JOWO_TANPA_CACHE", None); e.pop("WOJO_TANPA_CACHE", None)
    e.pop("RUSTC", None)
    e.update(tambahan)
    return e


def mlaku(td, wadhah, *argumen, **tambahan):
    return subprocess.run([str(JOWO), *argumen], cwd=wadhah,
                          env=env_dhasar(td, **tambahan), text=True,
                          capture_output=True, timeout=300)


def gawe_png(jembar, dhuwur, rgba=WARNA, idat=None):
    def chunk(jinis, data):
        return (struct.pack(">I", len(data)) + jinis + data
                + struct.pack(">I", zlib.crc32(jinis + data) & 0xFFFFFFFF))
    if idat is None:
        mentah = b"".join(b"\x00" + bytes(rgba) * jembar
                          for _ in range(dhuwur))
        idat = zlib.compress(mentah)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", jembar, dhuwur,
                                         8, 6, 0, 0, 0))
            + chunk(b"IDAT", idat) + chunk(b"IEND", b""))


def kunci_desktop(dalan):
    kunci = {}
    for baris in dalan.read_text().splitlines():
        if baris and not baris.startswith(("#", "[")) and "=" in baris:
            k, n = baris.split("=", 1)
            kunci[k] = n
    return kunci


def pustaka_ana(soname):
    ldconfig = shutil.which("ldconfig") or "/sbin/ldconfig"
    try:
        weton = subprocess.run([ldconfig, "-p"], text=True,
                               capture_output=True).stdout
    except OSError:
        weton = ""
    return soname in weton or any(
        (Path(d) / soname).exists() for d in
        ("/usr/lib/x86_64-linux-gnu", "/lib/x86_64-linux-gnu",
         "/usr/lib/aarch64-linux-gnu", "/lib/aarch64-linux-gnu",
         "/usr/lib", "/usr/lib64"))


# ---------- Layar Xvfb + _NET_WM_ICON saka server X ----------
class Layar:
    def __init__(self):
        self.X = ctypes.CDLL("libX11.so.6")
        self.X.XOpenDisplay.restype = ctypes.c_void_p
        self.X.XDefaultRootWindow.restype = ctypes.c_ulong
        self.X.XInternAtom.restype = ctypes.c_ulong
        for nomer in range(90, 200):
            if not Path(f"/tmp/.X11-unix/X{nomer}").exists():
                break
        self.jeneng = f":{nomer}"
        self.xvfb = subprocess.Popen(
            ["Xvfb", self.jeneng, "-screen", "0", "1024x768x24", "-nocursor"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(50):
            self.d = self.X.XOpenDisplay(self.jeneng.encode())
            if self.d:
                break
            time.sleep(0.1)
        assert self.d, "Xvfb ora bisa dibukak"
        self.root = self.X.XDefaultRootWindow(ctypes.c_void_p(self.d))
        self.atom = self.X.XInternAtom(ctypes.c_void_p(self.d),
                                       b"_NET_WM_ICON", 0)

    def jendela(self):
        r, par, anak, n = (ctypes.c_ulong(), ctypes.c_ulong(),
                           ctypes.POINTER(ctypes.c_ulong)(), ctypes.c_uint())
        self.X.XQueryTree(ctypes.c_void_p(self.d), ctypes.c_ulong(self.root),
                          ctypes.byref(r), ctypes.byref(par),
                          ctypes.byref(anak), ctypes.byref(n))
        asil = []
        for i in range(n.value):
            jeneng = ctypes.c_char_p()
            self.X.XFetchName(ctypes.c_void_p(self.d),
                              ctypes.c_ulong(anak[i]), ctypes.byref(jeneng))
            asil.append((anak[i], jeneng.value.decode("utf-8", "replace")
                         if jeneng.value else ""))
        return asil

    def enteni(self, judhul, wates=15):
        """Jendela sing judhule ngandhut `judhul` (WebKit nambah judhul
        kaca ing ngarepe judhul jendela)."""
        pungkasan = time.time() + wates
        while time.time() < pungkasan:
            cocok = [w for w, j in self.jendela() if judhul in j]
            if cocok:
                return cocok[-1]
            time.sleep(0.2)
        return None

    def ikon(self, w):
        """(jembar, dhuwur, dhaptar piksel ARGB) utawa None."""
        tipe, fmt, n, sisa = (ctypes.c_ulong(), ctypes.c_int(),
                              ctypes.c_ulong(), ctypes.c_ulong())
        data = ctypes.POINTER(ctypes.c_ubyte)()
        self.X.XGetWindowProperty(
            ctypes.c_void_p(self.d), ctypes.c_ulong(w),
            ctypes.c_ulong(self.atom), 0, 1 << 22, 0, 0, ctypes.byref(tipe),
            ctypes.byref(fmt), ctypes.byref(n), ctypes.byref(sisa),
            ctypes.byref(data))
        if fmt.value != 32 or n.value < 2:
            return None
        nilai = ctypes.cast(data, ctypes.POINTER(ctypes.c_ulong))
        return (nilai[0], nilai[1],
                [nilai[i] & 0xFFFFFFFF for i in range(2, n.value)])

    def tutup(self):
        self.xvfb.terminate()


def lakokake_jendela(layar, td, binari, judhul, cwd=None):
    """Lakokake binari, enteni kabeh judhul, mbalekake {judhul: ikon}."""
    p = subprocess.Popen(
        [str(binari)], cwd=cwd or td,
        env=env_dhasar(td, DISPLAY=layar.jeneng, HOME=str(td),
                       JOWO_WEBKIT_RENDER="cpu",
                       XDG_CONFIG_HOME=str(td / ".config"),
                       XDG_DATA_HOME=str(td / ".local/share"),
                       XDG_CACHE_HOME=str(td / ".cache")),
        text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        asil = {}
        for j in judhul:
            w = layar.enteni(j)
            asil[j] = layar.ikon(w) if w is not None else "ora-ana-jendela"
        asil["__urip"] = p.poll() is None
        return asil
    finally:
        p.terminate()
        try:
            p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            p.kill()


# ---------- Bageyan tanpa layar ----------
def uji_ikon_backend_asli(td):
    w = td / "cli"
    w.mkdir()
    (w / "halo.jowo").write_text('nulis "halo ikon"\n')
    png = gawe_png(32, 32)
    (w / "rahasia-jeneng-ikon.png").write_bytes(png)

    # Tanpa ikon: binari backend asli jalan, tidak ada launcher.
    r = mlaku(td, w, "halo.jowo", "-o", "halo-tanpa-ikon")
    priksa("CLI tanpa ikon backend asli jalan tanpa launcher",
           r.returncode == 0 and (w / "halo-tanpa-ikon").is_file()
           and not (w / "halo-tanpa-ikon.desktop").exists()
           and subprocess.run([str(w / "halo-tanpa-ikon")], text=True,
                              capture_output=True).stdout == "halo ikon\n",
           r.stdout + r.stderr)
    r = mlaku(td, w, "--help")
    priksa("bantuan menyebut --ikon, -o, dan jujur soal ELF",
           "--ikon <ikon.png>" in r.stdout and "butuh -o" in r.stdout
           and "ELF Linux ora duwe ikon berkas" in r.stdout
           and "ikon = ikon.png" in r.stdout, r.stdout)

    # Dengan ikon: byte PNG tertanam persis, tiga berkas, jalan
    # sumber tidak bocor ke binari.
    r = mlaku(td, w, "halo.jowo", "-o", "halo-ikon",
              "--ikon", "rahasia-jeneng-ikon.png")
    priksa("--ikon backend asli: PNG tertanam, launcher+salinan",
           r.returncode == 0 and (w / "halo-ikon").is_file()
           and png in (w / "halo-ikon").read_bytes()
           and b"rahasia-jeneng" not in (w / "halo-ikon").read_bytes()
           and (w / "halo-ikon.desktop").is_file()
           and (w / "halo-ikon-ikon.png").read_bytes() == png,
           r.stdout + r.stderr)

    # Flag lama galat migrasi, tanpa binari/launcher.
    for jeneng, argumen in (
            ("--rust", ("--rust", "halo.jowo")),
            ("--rust --ikon", ("--rust", "--ikon",
                               "rahasia-jeneng-ikon.png", "halo.jowo")),
            ("--backend=rust", ("--backend=rust", "halo.jowo"))):
        r = mlaku(td, w, *argumen)
        priksa(f"galat migrasi {jeneng}",
               r.returncode != 0 and "fn main" not in r.stdout
               and "sudah dihapus pada Jowo v0.34.0" in r.stderr,
               r.stdout[:300] + r.stderr)

    # GUI/WebKit/trapan dikompile backend asli dengan ikon
    # (kompile saja; jendela sungguhan di bagian Xvfb).
    (w / "gui.jowo").write_text(
        'nganggo pandeleng\npandeleng.jendela("u", "Gui", 300, 200)\n')
    (w / "campuran.jowo").write_text(
        'nganggo pandeleng\nnganggo webkit\n'
        'pandeleng.jendela("g", "Gui", 300, 200)\n'
        'webkit.jendela("w", "Web", 400, 300)\n'
        'webkit.jendela_trapan("t", "Trapan", "aset", 300, 200)\n')
    (w / "webkit.jowo").write_text(
        'nganggo webkit\nwebkit.jendela("w", "Web", 400, 300)\n')
    for jeneng in ("gui", "campuran", "webkit"):
        r = mlaku(td, w, f"{jeneng}.jowo", "-o", f"{jeneng}-ikon",
                  "--ikon", "rahasia-jeneng-ikon.png")
        priksa(f"{jeneng} --ikon backend asli terkompile, PNG tertanam",
               r.returncode == 0 and (w / f"{jeneng}-ikon").is_file()
               and png in (w / f"{jeneng}-ikon").read_bytes(),
               r.stdout + r.stderr)

    # Penolakan prentah.
    kasus = [
        ("--ikon tanpa -o", ("halo.jowo", "--ikon", "rahasia-jeneng-ikon.png"),
         "--ikon butuh -o"),
        ("--ikon ing ngarep tanpa -o",
         ("--ikon", "rahasia-jeneng-ikon.png", "halo.jowo"), "--ikon butuh -o"),
        ("--ikon karo --target",
         ("halo.jowo", "-o", "x", "--ikon", "rahasia-jeneng-ikon.png",
          "--target", "aarch64-unknown-linux-musl"),
         "--ikon ora bisa digabung --target"),
        ("--ikon tanpa berkas", ("--ikon", "rahasia-jeneng-ikon.png"),
         "ikon"),
        ("--ikon tanpa nilai", ("halo.jowo", "-o", "x", "--ikon"),
         "sawise '--ikon'"),
        ("REPL karo --ikon", ("-i", "--ikon", "rahasia-jeneng-ikon.png"),
         "ikon"),
        ("run karo --ikon",
         ("run", "halo.jowo", "--ikon", "rahasia-jeneng-ikon.png", "-o", "x"),
         "ora bisa digabung -o/--target/--ikon/--backend"),
    ]
    for jeneng, argumen, tandha in kasus:
        r = mlaku(td, w, *argumen)
        priksa(f"ditolak: {jeneng}",
               r.returncode != 0 and tandha in r.stderr
               and not (w / "x").exists() and not (w / "halo").exists(),
               r.stdout + r.stderr)

    (w / "kepotong.png").write_bytes(png[:len(png) - 20])
    rusak_crc = bytearray(png)
    rusak_crc[len(rusak_crc) // 2] ^= 0xFF
    (w / "crc.png").write_bytes(bytes(rusak_crc))
    (w / "foto.jpg").write_bytes(b"\xFF\xD8\xFF\xE0" + b"jpeg" * 40)
    (w / "cilik.png").write_bytes(gawe_png(8, 8))
    for jeneng, berkas, tandha in [
            ("PNG kepotong", "kepotong.png", "rusak"),
            ("PNG CRC ora cocog", "crc.png", "CRC"),
            ("JPG dudu PNG", "foto.jpg", "dudu PNG"),
            ("PNG 8x8 kaciliken", "cilik.png", "saben sisi"),
            ("ikon ilang", "ora-ana.png", "ora ana")]:
        r = mlaku(td, w, "halo.jowo", "-o", "x", "--ikon", berkas)
        priksa(f"ditolak tanpa binari: {jeneng}",
               r.returncode != 0 and tandha in r.stderr
               and not (w / "x").exists(), r.stdout + r.stderr)

    # Argumen program lan dalan langsung/cache ora ndeleng ikon.
    (w / "arg.jowo").write_text('nulis cacah_argumen(), argumen(0), argumen(1)\n')
    r = mlaku(td, w, "arg.jowo", "--", "--ikon", "ikon.png")
    priksa("-- --ikon tetep argumen program langsung",
           r.returncode == 0 and r.stdout == "2 --ikon ikon.png\n",
           r.stdout + r.stderr)
    r = mlaku(td, w, "--ikon", "rahasia-jeneng-ikon.png", "-o", "saka-c",
              "-c", 'nulis "saka c"')
    priksa("-c -o --ikon: telu berkas lan binarine mlaku",
           r.returncode == 0 and (w / "saka-c.desktop").is_file()
           and (w / "saka-c-ikon.png").read_bytes() == png
           and subprocess.run([str(w / "saka-c")], text=True,
                              capture_output=True).stdout == "saka c\n",
           r.stdout + r.stderr)


def uji_desktop_lan_tabrakan(td):
    w = td / "desktop"
    (w / "aplikasi apik").mkdir(parents=True)
    (w / "kasir.jowo").write_text(
        'nulis_berkas("tandha.txt", "mlaku")\nnulis "kasir"\n')
    png = gawe_png(32, 32)
    (w / "ikon.png").write_bytes(png)
    binari = w / "aplikasi apik" / "kasir apik"
    r = mlaku(td, w, "kasir.jowo", "-o", "aplikasi apik/kasir apik",
              "--ikon", "ikon.png")
    desktop = Path(str(binari) + ".desktop")
    salinan = Path(str(binari) + "-ikon.png")
    priksa("kompile --ikon ing wadhah/jeneng nganggo spasi",
           r.returncode == 0 and "ikon -> launcher" in r.stdout
           and binari.is_file() and desktop.is_file()
           and salinan.read_bytes() == png and png in binari.read_bytes(),
           r.stdout + r.stderr)
    kunci = kunci_desktop(desktop)
    priksa("isi .desktop persis (dalan mutlak, Exec dipetik)",
           desktop.read_text().splitlines()[1] == "[Desktop Entry]"
           and kunci == {
               "Type": "Application", "Name": "kasir apik",
               "Exec": f'"{binari}"', "Icon": str(salinan),
               "Terminal": "false", "Categories": "Utility;",
               "X-Jowo-Digawe": "true"}, desktop.read_text())
    priksa("idin .desktop 755 lan salinan 644",
           stat.S_IMODE(desktop.stat().st_mode) == 0o755
           and stat.S_IMODE(salinan.stat().st_mode) == 0o644)
    if shutil.which("gio"):
        r = subprocess.run(["gio", "launch", str(desktop)], cwd=w,
                           env=env_dhasar(td, HOME=str(td)), text=True,
                           capture_output=True, timeout=30)
        for _ in range(50):
            if (w / "tandha.txt").exists():
                break
            time.sleep(0.1)
        priksa("gio launch .desktop sungguhan nglakokake binari",
               r.returncode == 0 and (w / "tandha.txt").exists()
               and (w / "tandha.txt").read_text() == "mlaku",
               r.stdout + r.stderr)
    else:
        print("LEWATI gio launch: gio ora ana")

    png2 = gawe_png(16, 16, (0xC8, 0x30, 0x12, 0xFF))
    (w / "ikon2.png").write_bytes(png2)
    r = mlaku(td, w, "kasir.jowo", "-o", "aplikasi apik/kasir apik",
              "--ikon", "ikon2.png")
    priksa("dibangun maneh nganggo ikon liya nimpa pasangan dhewe",
           r.returncode == 0 and salinan.read_bytes() == png2
           and png2 in binari.read_bytes() and png not in binari.read_bytes()
           and kunci_desktop(desktop)["Name"] == "kasir apik",
           r.stdout + r.stderr)

    # .desktop buatan orang: ditolak sebelum kompile, dan jebakan
    # rustc tidak dipanggil sama sekali (nol Rust).
    tandha = w / "rustc-diundang"
    palsu = w / "rustc-palsu"
    palsu.write_text(f'#!/bin/sh\ntouch "{tandha}"\nexit 99\n')
    palsu.chmod(0o755)
    (w / "gui.jowo").write_text(
        'nganggo pandeleng\npandeleng.jendela("u", "Gui", 300, 200)\n')
    duweke_wong = "[Desktop Entry]\nType=Application\nName=Dhewe\n"
    (w / "korban.desktop").write_text(duweke_wong)
    r = mlaku(td, w, "gui.jowo", "-o", "korban", "--ikon", "ikon.png",
              RUSTC=str(palsu))
    priksa(".desktop orang ditolak sebelum kompile, jebakan utuh",
           r.returncode != 0 and "dudu asil gawean jowo" in r.stderr
           and not tandha.exists() and not (w / "korban").exists()
           and (w / "korban.desktop").read_text() == duweke_wong,
           r.stdout + r.stderr)
    (w / "korban2-ikon.png").write_bytes(gawe_png(16, 16))
    r = mlaku(td, w, "gui.jowo", "-o", "korban2", "--ikon", "ikon.png",
              RUSTC=str(palsu))
    priksa("salinan PNG orang yang beda juga ditolak, jebakan utuh",
           r.returncode != 0 and "isine beda" in r.stderr
           and not tandha.exists() and not (w / "korban2").exists(),
           r.stdout + r.stderr)


def uji_proyek(td):
    w = td / "proyek"
    w.mkdir()
    r = mlaku(td, w, "anyar", "cithakan")
    priksa("template anyar ngandhut tuladha ikon berkomentar",
           r.returncode == 0
           and "# ikon = ikon.png" in (w / "cithakan" / "jowo.proyek").read_text(),
           r.stdout + r.stderr)

    p = w / "kasirku"
    (p / "aset").mkdir(parents=True)
    (p / "uji").mkdir()
    png = gawe_png(32, 32)
    (p / "aset" / "ikon.png").write_bytes(png)
    (p / "jowo.proyek").write_text(
        "jeneng = kasirku\nutama = utama.jowo\nikon = aset/ikon.png\n")
    (p / "utama.jowo").write_text('nulis "kasir proyek"\n')
    (p / "uji" / "siji.jowo").write_text('nulis "uji lulus"\n')
    r = mlaku(td, p, "bangun")
    binari = p / "asil" / "kasirku"
    priksa("proyek berikon: bangun telu berkas, Name jeneng proyek",
           r.returncode == 0 and binari.is_file()
           and (p / "asil" / "kasirku-ikon.png").read_bytes() == png
           and png in binari.read_bytes()
           and kunci_desktop(p / "asil" / "kasirku.desktop")["Name"] == "kasirku"
           and kunci_desktop(p / "asil" / "kasirku.desktop")["Exec"]
           == f'"{binari}"', r.stdout + r.stderr)
    r = mlaku(td, p, "lakokake")
    priksa("proyek berikon: lakokake dibangun maneh lan mlaku",
           r.returncode == 0 and "kasir proyek" in r.stdout,
           r.stdout + r.stderr)
    r = mlaku(td, p, "uji")
    priksa("proyek berikon: uji tanpa ikon/launcher",
           r.returncode == 0 and "1 lulus" in r.stdout
           and not list((p / "asil" / ".uji").glob("*.desktop"))
           and not list((p / "asil" / ".uji").glob("*-ikon.png")),
           r.stdout + r.stderr)
    # Host mekanisme Jowo/platform, bukan rustc -vV.
    host = ("x86_64-pc-windows-gnu" if sys.platform.startswith("win")
            else "aarch64-unknown-linux-gnu"
            if platform.machine().lower() in ("aarch64", "arm64")
            else "x86_64-unknown-linux-gnu")
    r = mlaku(td, p, "bangun", "--target", host)
    priksa("proyek berikon: bangun --target host tetep ditolak",
           r.returncode != 0 and "ora bisa digabung target" in r.stderr,
           r.stdout + r.stderr)
    (p / "jowo.proyek").write_text(
        f"jeneng = kasirku\nikon = aset/ikon.png\ntarget = {host}\n")
    r = mlaku(td, p, "bangun")
    priksa("proyek berikon: target ing berkas ditolak",
           r.returncode != 0 and "ora bisa digabung target" in r.stderr,
           r.stdout + r.stderr)
    for jeneng, isi, tandha in [
            ("ikon traversal", "jeneng = kasirku\nikon = ../ikon.png\n",
             "ing njero proyek"),
            ("ikon mutlak", "jeneng = kasirku\nikon = /tmp/ikon.png\n",
             "ing njero proyek"),
            ("ikon ganda", "jeneng = kasirku\nikon = a.png\nikon = b.png\n",
             "kaping pindho"),
            ("kunci ora dikenal nyebut ikon", "jeneng = kasirku\nwarna = abang\n",
             "jeneng, utama, target, ikon")]:
        (p / "jowo.proyek").write_text(isi)
        r = mlaku(td, p, "bangun")
        priksa(f"proyek ditolak: {jeneng}",
               r.returncode != 0 and tandha in r.stderr, r.stdout + r.stderr)
    (p / "jowo.proyek").write_text("jeneng = kasirku\nikon = ora-ana.png\n")
    r = mlaku(td, p, "bangun")
    priksa("proyek ikon ilang: bangun gagal cetha",
           r.returncode != 0 and "ora-ana.png" in r.stderr, r.stdout + r.stderr)
    r = mlaku(td, p, "uji")
    priksa("proyek ikon ilang: uji tetep mlaku (tanpa ikon)",
           r.returncode == 0 and "1 lulus" in r.stdout, r.stdout + r.stderr)


# ---------- Bageyan jendela ----------
def uji_jendela(td):
    if not shutil.which("Xvfb"):
        print("LEWATI jendela ikon: Xvfb ora ana")
        return
    if not pustaka_ana("libgtk-3.so.0"):
        print("LEWATI jendela ikon: runtime GTK3 libgtk-3.so.0 ora ana")
        return
    w = td / "jendela"
    w.mkdir()
    layar = Layar()
    try:
        png = gawe_png(32, 32)
        (w / "ikon.png").write_bytes(png)
        (w / "gui.jowo").write_text(
            'nganggo pandeleng\n'
            'pandeleng.jendela("utama", "IkonSiji", 320, 200)\n'
            'pandeleng.jendela("loro", "IkonLoro", 200, 120)\n'
            'pandeleng.tandha("utama", "t", "halo")\n'
            'nulis "mlaku:", pandeleng.mlaku()\n')
        r = mlaku(td, w, "gui.jowo", "-o", "gui", "--ikon", "ikon.png")
        priksa("GUI -o --ikon: telu berkas + gdk-pixbuf ketaaut",
               r.returncode == 0 and (w / "gui.desktop").is_file()
               and (w / "gui-ikon.png").read_bytes() == png
               and "libgdk_pixbuf-2.0.so.0" in subprocess.run(
                   ["ldd", str(w / "gui")], text=True,
                   capture_output=True).stdout, r.stdout + r.stderr)
        # Binari ora oleh maca berkas PNG nalika mlaku.
        (w / "ikon.png").rename(w / "ikon-disingkirake.png")
        (w / "gui-ikon.png").rename(w / "salinan-disingkirake.png")
        asil = lakokake_jendela(layar, td, w / "gui",
                                ["IkonSiji", "IkonLoro"], cwd=w)
        for judhul in ("IkonSiji", "IkonLoro"):
            ikon = asil[judhul]
            priksa(f"GUI {judhul}: _NET_WM_ICON 32x32 warna persis "
                   "saka bita tertanam",
                   isinstance(ikon, tuple) and ikon[:2] == (32, 32)
                   and len(ikon[2]) == 32 * 32
                   and set(ikon[2]) == {ARGB}, ikon if not isinstance(ikon, tuple)
                   else (ikon[:2], len(ikon[2]), set(ikon[2][:4])))
        priksa("GUI berikon isih urip", asil["__urip"])

        # CRC benar tetapi IDAT karangan: lolos pemeriksaan
        # kompile, ditolak GdkPixbuf saat jalan, jendela tetap
        # terbuka.
        (w / "karangan.png").write_bytes(gawe_png(32, 32, idat=b"karangan"))
        (w / "gui2.jowo").write_text(
            'nganggo pandeleng\n'
            'pandeleng.jendela("utama", "IkonKarangan", 300, 180)\n'
            'nulis "mlaku:", pandeleng.mlaku()\n')
        r = mlaku(td, w, "gui2.jowo", "-o", "gui2", "--ikon", "karangan.png")
        asil = lakokake_jendela(layar, td, w / "gui2", ["IkonKarangan"], cwd=w) \
            if r.returncode == 0 else {}
        # GTK oleh masang ikon gawan dhewe, dadi sing dipriksa dudu
        # "ora ana _NET_WM_ICON" nanging warna PNG karangan ora kepasang.
        ikon = asil.get("IkonKarangan")
        priksa("PNG IDAT karangan: jendela tetep bukak, warna ora kepasang",
               r.returncode == 0 and asil.get("__urip")
               and ikon != "ora-ana-jendela"
               and not (isinstance(ikon, tuple) and set(ikon[2]) == {ARGB}),
               r.stdout + r.stderr
               + str(ikon[:2] if isinstance(ikon, tuple) else ikon))

        r = mlaku(td, w, str(OYOD / "uji/fixtures/contoh-lama/ikon/utama.jowo"),
                  "-o", "tuladha-ikon", "--ikon",
                  str(OYOD / "uji/fixtures/contoh-lama/ikon/ikon.png"))
        asil = lakokake_jendela(layar, td, w / "tuladha-ikon",
                                ["Tuladha Ikon Jowo"], cwd=w) \
            if r.returncode == 0 else {}
        ikon = asil.get("Tuladha Ikon Jowo")
        priksa("uji/fixtures/contoh-lama/ikon: _NET_WM_ICON 256x256 kebak",
               r.returncode == 0 and isinstance(ikon, tuple)
               and ikon[:2] == (256, 256) and len(ikon[2]) == 256 * 256
               and len(set(ikon[2])) > 10,
               r.stdout + r.stderr + str(ikon[:2] if isinstance(ikon, tuple)
                                         else ikon))

        if not pustaka_ana("libwebkit2gtk-4.1.so.0"):
            print("LEWATI jendela WebKit ikon: libwebkit2gtk-4.1.so.0 ora ana "
                  "(kompile backend asli sudah diperiksa di atas)")
            return
        (w / "aset").mkdir()
        (w / "aset" / "index.html").write_text("<h1>halo</h1>")
        (w / "web.jowo").write_text(
            'nganggo webkit\n'
            'webkit.jendela("w", "IkonWeb", 400, 300)\n'
            'webkit.jendela_trapan("t", "IkonTrapan", "aset", 300, 200)\n'
            'nulis "mlaku:", webkit.mlaku()\n')
        r = mlaku(td, w, "web.jowo", "-o", "web", "--ikon",
                  "ikon-disingkirake.png")
        asil = lakokake_jendela(layar, td, w / "web",
                                ["IkonWeb", "IkonTrapan"], cwd=w) \
            if r.returncode == 0 else {}
        for judhul in ("IkonWeb", "IkonTrapan"):
            ikon = asil.get(judhul)
            priksa(f"WebKit {judhul}: _NET_WM_ICON 32x32 warna persis",
                   r.returncode == 0 and isinstance(ikon, tuple)
                   and ikon[:2] == (32, 32) and set(ikon[2]) == {ARGB},
                   r.stdout + r.stderr + str(ikon[:2] if isinstance(ikon, tuple)
                                             else ikon))
    finally:
        layar.tutup()


def main():
    with tempfile.TemporaryDirectory() as t:
        td = Path(t)
        uji_ikon_backend_asli(td)
        uji_desktop_lan_tabrakan(td)
        uji_proyek(td)
        uji_jendela(td)
    print(f"\nikon: {'KABEH LULUS' if not GAGAL else str(len(GAGAL)) + ' GAGAL: ' + ', '.join(GAGAL)}"
          f" ({CACAH} pamriksa)")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
