#!/usr/bin/env python3
"""Uji maximize dan fullscreen jendela gui/IDE.

Yang dibuktikan:
- Statis: gaya jendela Windows memuat WS_THICKFRAME dan
  WS_MAXIMIZEBOX (tombol maximize aktif, klik ganda bilah judul,
  seret bingkai), Linux memasang resizable dan dekorasi terang-
  terangan, API gedhekake_jendela/layar_kebak_jendela ada di
  utama.jowo dan kedua runtime, IDE punya pintasan F11 dan
  tombol menu Lainnya yang memanggil API yang sama.
- Linux Xvfb: program gui kecil diukur geometrinya sebelum dan
  sesudah diubah ukurannya; bila pengelola jendela (openbox,
  fluxbox, xfwm4, mutter) tersedia, maximize dan fullscreen
  dari program sendiri harus membuat jendela memenuhi layar.
  Tanpa pengelola jendela bagian itu dilewati dengan sebab
  jelas, karena maximize/fullscreen GTK adalah permintaan ke
  pengelola jendela.
- Windows: program yang sama dikompile ke PE; bila Wine
  tersedia, geometri jendela Wine diukur sebelum/sesudah
  maximize dan fullscreen dari program sendiri.

Pakai: python3 uji/jendela_gedhe_layar_kebak_e2e.py [jalur-jowo]
Kompiler yang dipakai harus memakai pustaka repo ini; uji ini
menyetel JOWO_PUSTAKA ke pustaka/ di akar repo.
"""
import ctypes
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
    or OYOD / "asil" / "jowo")
CACAH = 0
LEWATI = []


def cek(nama, syarat, detail=""):
    global CACAH
    if not syarat:
        raise AssertionError(f"{nama}: {detail}")
    CACAH += 1
    print("OK", nama)


def lewati(nama, sebab):
    LEWATI.append(nama)
    print(f"LEWATI {nama}: {sebab}")


def waca(relatif):
    return (OYOD / relatif).read_text(encoding="utf-8")


def uji_statis():
    utama = waca("pustaka/gui/utama.jowo")
    linux = waca("pustaka/gui/asli.jowo")
    windows = waca("pustaka/gui/asli_windows.jowo")
    inti = waca("ide-jowo/inti.jowo")
    for nama in ("gedhekake_jendela", "layar_kebak_jendela"):
        cek(f"API gui.{nama} ada di utama dan kedua runtime",
            f"fungsi {nama}(" in utama
            and f"fungsi gui_{nama}(" in linux
            and f"fungsi gui_{nama}(" in windows)
    # Bit gaya Windows: WS_CAPTION + WS_SYSMENU + WS_THICKFRAME +
    # WS_MINIMIZEBOX + WS_MAXIMIZEBOX + WS_CLIPCHILDREN.
    gaya = 12582912 + 524288 + 262144 + 131072 + 65536 + 33554432
    cek("gaya jendela Windows memuat THICKFRAME dan MAXIMIZEBOX",
        gaya == 47120384
        and "12582912 + 524288 + 262144 + 131072 + 65536 + 33554432"
        in windows
        and "WS_THICKFRAME" in windows and "WS_MAXIMIZEBOX" in windows)
    cek("Linux resizable, dekorasi, maximize, fullscreen GTK",
        all(s in linux for s in (
            "gtk_window_set_resizable", "gtk_window_set_decorated",
            "gtk_window_maximize", "gtk_window_unmaximize",
            "gtk_window_fullscreen", "gtk_window_unfullscreen")))
    cek("Windows maximize SW_MAXIMIZE dan fullscreen layar utama",
        "__asli_win_ShowWindow(gw_f(indeks, 16), 3)" in windows
        and "__asli_win_GetSystemMetrics(0)" in windows
        and "__asli_win_GetSystemMetrics(1)" in windows)
    tampilan = waca("ide-jowo/tampilan.jowo")
    cek("sudut jendela sedikit bulat Windows DWM dan Linux CSS",
        "DwmSetWindowAttribute" in windows
        and "DWMWCP_ROUNDSMALL" in windows
        and "gw_sudut_bunder(hwnd)" in windows
        and "window.ed{background:" in tampilan
        and tampilan.count("border-radius:14px") >= 2)
    cek("IDE F11 dan tombol menu memanggil API yang sama",
        'gui.pintasan("utama", "F11", layar_kebak_aksi)' in inti
        and '"lain_layar_kebak"' in inti
        and '"lain_gedhekake"' in inti
        and 'gui.layar_kebak_jendela("utama"' in inti
        and 'gui.gedhekake_jendela("utama"' in inti)


PROGRAM = """nganggo gui

fungsi langkah_gedhe():
    nulis "gedhe:", gui.gedhekake_jendela("utama", bener), gui.gedhekake_jendela("ora-ana", bener)

fungsi langkah_kebak():
    nulis "kebak:", gui.layar_kebak_jendela("utama", bener), gui.layar_kebak_jendela("ora-ana", bener)

fungsi langkah_bali():
    nulis "bali:", gui.layar_kebak_jendela("utama", salah), gui.gedhekake_jendela("utama", salah)

fungsi langkah_metu():
    gui.tutup()

gui.jendela("utama", "Uji Gedhe Kebak", 640, 420)
gui.tandha("utama", "tandha", "Jendela uji maximize fullscreen")
gui.atur_ngembang_arah("tandha", bener, bener)
gui.sawise(1200, langkah_gedhe)
gui.sawise(3200, langkah_kebak)
gui.sawise(5200, langkah_bali)
gui.sawise(7000, langkah_metu)
gui.mlaku()
nulis "rampung"
"""


class Atribut(ctypes.Structure):
    _fields_ = [("x", ctypes.c_int), ("y", ctypes.c_int),
                ("width", ctypes.c_int), ("height", ctypes.c_int),
                ("border_width", ctypes.c_int), ("depth", ctypes.c_int),
                ("visual", ctypes.c_void_p), ("root", ctypes.c_ulong),
                ("class_", ctypes.c_int), ("bit_gravity", ctypes.c_int),
                ("win_gravity", ctypes.c_int),
                ("backing_store", ctypes.c_int),
                ("backing_planes", ctypes.c_ulong),
                ("backing_pixel", ctypes.c_ulong),
                ("save_under", ctypes.c_int),
                ("colormap", ctypes.c_ulong),
                ("map_installed", ctypes.c_int),
                ("map_state", ctypes.c_int),
                ("all_event_masks", ctypes.c_long),
                ("your_event_mask", ctypes.c_long),
                ("do_not_propagate_mask", ctypes.c_long),
                ("override_redirect", ctypes.c_int),
                ("screen", ctypes.c_void_p)]


class Layar:
    """Xvfb 1280x800 plus pengelola jendela bila tersedia."""

    def __init__(self):
        self.x = ctypes.CDLL("libX11.so.6")
        self.x.XOpenDisplay.restype = ctypes.c_void_p
        self.x.XDefaultRootWindow.restype = ctypes.c_ulong
        penangan = ctypes.CFUNCTYPE(
            ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p)(
                lambda d, e: 0)
        self._penangan = penangan
        self.x.XSetErrorHandler(penangan)
        for nomer in range(90, 200):
            if not Path(f"/tmp/.X11-unix/X{nomer}").exists():
                break
        self.jeneng = f":{nomer}"
        self.xvfb = subprocess.Popen(
            ["Xvfb", self.jeneng, "-screen", "0", "1280x800x24",
             "-nocursor"], stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL)
        time.sleep(0.8)
        self.d = self.x.XOpenDisplay(self.jeneng.encode())
        assert self.d, "Xvfb tidak bisa dibuka"
        self.root = self.x.XDefaultRootWindow(ctypes.c_void_p(self.d))
        self.wm = None
        self.wm_jeneng = ""
        for calon in ("openbox", "fluxbox", "xfwm4", "mutter"):
            dalan = shutil.which(calon)
            if dalan:
                self.wm_jeneng = calon
                self.wm = subprocess.Popen(
                    [dalan], env=self.env(),
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                time.sleep(1.0)
                break

    def env(self, **tambah):
        return dict(os.environ, DISPLAY=self.jeneng, **tambah)

    def jendela(self, induk=None, jero=0):
        # Rekursif: dengan pengelola jendela, jendela klien menjadi
        # anak bingkai dekorasi, bukan anak langsung root.
        if induk is None:
            induk = self.root
        r, par, anak, n = (ctypes.c_ulong(), ctypes.c_ulong(),
                           ctypes.POINTER(ctypes.c_ulong)(),
                           ctypes.c_uint())
        self.x.XQueryTree(ctypes.c_void_p(self.d),
                          ctypes.c_ulong(induk), ctypes.byref(r),
                          ctypes.byref(par), ctypes.byref(anak),
                          ctypes.byref(n))
        asil = []
        for i in range(n.value):
            jeneng = ctypes.c_char_p()
            self.x.XFetchName(ctypes.c_void_p(self.d),
                              ctypes.c_ulong(anak[i]),
                              ctypes.byref(jeneng))
            a = Atribut()
            self.x.XGetWindowAttributes(
                ctypes.c_void_p(self.d), ctypes.c_ulong(anak[i]),
                ctypes.byref(a))
            asil.append((anak[i],
                         jeneng.value.decode() if jeneng.value else "",
                         a.x, a.y, a.width, a.height, a.map_state))
            if jero < 4:
                asil += self.jendela(anak[i], jero + 1)
        return asil

    def golek(self, judhul):
        cocok = [w for w in self.jendela()
                 if judhul in w[1] and w[6] == 2 and w[4] > 200]
        return max(cocok, key=lambda w: w[4] * w[5]) if cocok else None

    def ukur_sampai(self, judhul, wates_detik, proc):
        """Catat geometri terbesar yang terlihat selama menunggu."""
        pungkasan = time.time() + wates_detik
        awal = None
        paling = None
        while time.time() < pungkasan:
            w = self.golek(judhul)
            if w:
                if awal is None:
                    awal = w
                if paling is None or w[4] * w[5] > paling[4] * paling[5]:
                    paling = w
            if proc.poll() is not None:
                break
            time.sleep(0.2)
        return awal, paling

    def tutup(self):
        if self.wm:
            self.wm.terminate()
        self.xvfb.terminate()


def kompile(sumber, keluar, target=None):
    env = dict(os.environ, JOWO_PUSTAKA=str(OYOD / "pustaka"))
    prentah = [str(JOWO)]
    if target:
        prentah += ["--target", target]
    prentah += [str(sumber), "-o", str(keluar)]
    r = subprocess.run(prentah, cwd=OYOD, env=env, text=True,
                       capture_output=True, timeout=300)
    if r.returncode != 0:
        raise AssertionError(
            f"kompile {sumber} gagal:\n{r.stdout}{r.stderr}")
    return keluar


def uji_linux(td):
    if not shutil.which("Xvfb"):
        lewati("linux xvfb", "Xvfb tidak ada")
        return
    sumber = td / "uji_gedhe.jowo"
    sumber.write_text(PROGRAM, encoding="utf-8")
    binari = kompile(sumber, td / "uji_gedhe")
    layar = Layar()
    try:
        proc = subprocess.Popen([str(binari)], cwd=td, env=layar.env(),
                                stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True)
        awal, paling = layar.ukur_sampai("Uji Gedhe Kebak", 12, proc)
        weton = proc.communicate(timeout=10)[0]
        print("linux geometri awal:", awal)
        print("linux geometri terbesar:", paling)
        print("linux weton:", weton.strip().replace("\n", " | "))
        cek("program Linux selesai dan API menjawab benar",
            proc.returncode == 0 and "gedhe: true false" in weton
            and "kebak: true false" in weton
            and "bali: true true" in weton and "rampung" in weton,
            weton)
        cek("jendela Linux awal 640x420 terukur", awal is not None
            and 600 <= awal[4] <= 700 and 380 <= awal[5] <= 470, awal)
        if layar.wm:
            cek(f"maximize/fullscreen Linux memenuhi layar "
                f"({layar.wm_jeneng})",
                paling is not None and paling[4] >= 1200
                and paling[5] >= 740, paling)
        else:
            lewati("maximize/fullscreen Linux dengan pengelola jendela",
                   "openbox/fluxbox/xfwm4/mutter tidak ada di mesin uji; "
                   "permintaan GTK tidak bisa dibuktikan tanpa "
                   "pengelola jendela")
    finally:
        layar.tutup()


def uji_windows(td):
    sumber = td / "uji_gedhe.jowo"
    if not sumber.exists():
        sumber.write_text(PROGRAM, encoding="utf-8")
    exe = kompile(sumber, td / "uji_gedhe_win",
                  target="x86_64-pc-windows-gnu")
    exe = Path(str(exe) + ".exe")
    cek("kompile PE Windows", exe.is_file()
        and exe.read_bytes()[:2] == b"MZ", exe)
    wine = shutil.which("wine64") or shutil.which("wine") \
        or ("/usr/lib/wine/wine64"
            if Path("/usr/lib/wine/wine64").exists() else None)
    if not wine or not shutil.which("Xvfb"):
        lewati("wine maximize/fullscreen",
               "Wine atau Xvfb tidak ada di mesin uji")
        return
    layar = Layar()
    try:
        prefix = Path(os.environ.get(
            "JOWO_WINEPREFIX",
            Path.home() / ".cache" / "jowo-windows-uji" / "wineprefix"))
        env = layar.env(WINEPREFIX=str(prefix), WINEDEBUG="-all",
                        WINEDLLOVERRIDES="mscoree,mshtml=")
        proc = subprocess.Popen([wine, str(exe)], cwd=td, env=env,
                                stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True)
        awal, paling = layar.ukur_sampai("Uji Gedhe Kebak", 25, proc)
        try:
            weton = proc.communicate(timeout=15)[0]
        except subprocess.TimeoutExpired:
            proc.kill()
            weton = proc.communicate()[0]
        print("wine geometri awal:", awal)
        print("wine geometri terbesar:", paling)
        print("wine weton:", weton.strip().replace("\n", " | "))
        cek("program Wine selesai dan API menjawab benar",
            "gedhe: true false" in weton
            and "kebak: true false" in weton and "rampung" in weton,
            weton)
        cek("maximize/fullscreen Wine memenuhi layar",
            paling is not None and paling[4] >= 1200
            and paling[5] >= 740, paling)
    finally:
        layar.tutup()
        server = shutil.which("wineserver64") or shutil.which("wineserver")
        if server:
            subprocess.run([server, "-k"], env=dict(
                os.environ, WINEPREFIX=str(prefix), WINEDEBUG="-all"),
                capture_output=True)


def main():
    uji_statis()
    with tempfile.TemporaryDirectory(prefix="jendela-gedhe-") as t:
        td = Path(t)
        uji_linux(td)
        uji_windows(td)
    print(f"LULUS {CACAH} pemeriksaan, dilewati {len(LEWATI)}: {LEWATI}")


if __name__ == "__main__":
    main()
