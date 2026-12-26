#!/usr/bin/env python3
"""Uji inti GUI Win32 editor Jowo v0.2.0 (editor padha wiwit Wojo v0.1.5): cross-compile + Wine/Xvfb.

Sing dibuktekake ing kene mung cross-compile x86_64-pc-windows-gnu lan
Wine ing Xvfb, DUDU PC Windows utawa Winlator sungguhan. Cakupane tab
dinamis sing digambar dhewe, wit SysTreeView32, paned seret, papan
RichEdit mawa nomer baris/kursor/warnani_jowo, subset CSS nyata, ikon
GDI, pintasan plus/equal, interaksi XTEST (klik tab, tombol tutup sing
oleh dibatalake, gulung tab luber, seret paned, Enter wit, ketik
RichEdit), screenshot, lan cross-compile source editor sing padha.

Tanpa Wine/Xvfb/ffmpeg/PIL rangkaian iki DILEWATI
mawa sebab sing cetha. Screenshot menyang --screenshot utawa
JOWO_WINDOWS_EDITOR_SCREENSHOT yen disetel.

Lakokake: python3 uji/gui_windows_editor_e2e.py [--screenshot JALUR.png]
"""
import ctypes
import ctypes.util
import importlib.util
import os
import select
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = "x86_64-pc-windows-gnu"
ENV = dict(os.environ, PATH=os.pathsep.join(
    p for p in os.environ.get("PATH", "").split(os.pathsep)
    if p and Path(p) != Path.home() / ".cargo/bin"))
PREFIX = Path(os.environ.get(
    "JOWO_WINEPREFIX", Path.home() / ".cache" / "jowo-windows-uji" / "wineprefix"))


def golek_wine():
    for calon in (shutil.which("wine64", path=ENV["PATH"]),
                  shutil.which("wine", path=ENV["PATH"]),
                  "/usr/lib/wine/wine64"):
        if calon and Path(calon).exists():
            return calon
    return None


def sebab_dilewati():
    ilang = []
    # Backend asli menulis PE sendiri: tanpa rustc/mingw.
    if not golek_wine():
        ilang.append("Wine ora ana")
    for alat in ("Xvfb", "ffmpeg"):
        if not shutil.which(alat, path=ENV["PATH"]):
            ilang.append(f"{alat} ora ana")
    if importlib.util.find_spec("PIL") is None:
        ilang.append("PIL ora ana")
    if not ctypes.util.find_library("X11"):
        ilang.append("libX11 ora ana")
    return "; ".join(ilang) if ilang else None


SEBAB = sebab_dilewati()
if SEBAB:
    print(f"LEWATI gui_windows_editor: {SEBAB}")
    sys.exit(0)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gui_native_e2e as dhasar  # noqa: E402

cek, Layar = dhasar.cek, dhasar.Layar
RETURN, CTRL, SHIFT = dhasar.RETURN, dhasar.CTRL, dhasar.SHIFT
WINE = golek_wine()


def env_wine(layar, **tambahan):
    e = dict(ENV, WINEPREFIX=str(PREFIX), WINEDEBUG="-all",
             WINEDLLOVERRIDES="mscoree,mshtml=", DISPLAY=layar.jeneng)
    e.update({k: str(v) for k, v in tambahan.items()})
    return e


def pateni_wineserver():
    server = Path(WINE).parent / "wineserver64"
    if server.exists():
        subprocess.run([str(server), "-k"],
                       env=dict(ENV, WINEPREFIX=str(PREFIX), WINEDEBUG="-all"),
                       capture_output=True)
        time.sleep(1)


def kompile_windows(td, sumber, weton):
    r = subprocess.run(
        [str(dhasar.JOWO), str(sumber), "-o", str(weton), "--target", TARGET],
        cwd=td, env=ENV, text=True, capture_output=True, timeout=300)
    exe = Path(str(weton) + ".exe")
    cek(f"cross-compile {Path(sumber).name} -> {exe.name}",
        r.returncode == 0 and exe.is_file(), r.stdout + r.stderr)
    return exe


def tulis(td, jeneng, isi):
    p = td / jeneng
    p.write_text(isi)
    return p


def dalan_windows(p):
    return "Z:" + str(p).replace("/", "\\")


def jalan_wine(layar, exe, td, env=None, wates=120):
    return subprocess.run([WINE, str(exe)], cwd=td, text=True,
                          capture_output=True, timeout=wates,
                          env=env_wine(layar, **(env or {})))


class Proses:
    """Program Wine sing wetone diwaca sajrone isih mlaku."""

    def __init__(self, layar, exe, td, env=None):
        self.p = subprocess.Popen(
            [WINE, str(exe)], cwd=td, env=env_wine(layar, **(env or {})),
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.weton = ""

    def _kuras(self, ngenteni=0.1):
        siap, _, _ = select.select([self.p.stdout], [], [], ngenteni)
        if siap:
            potongan = os.read(self.p.stdout.fileno(), 65536)
            self.weton += potongan.decode(errors="replace")

    def tunggu(self, teks, wates=15):
        pungkasan = time.time() + wates
        while time.time() < pungkasan:
            if teks in self.weton:
                return True
            if self.p.poll() is not None:
                self._kuras(0.2)
                return teks in self.weton
            self._kuras(0.1)
        return teks in self.weton

    def pateni(self):
        if self.p.poll() is None:
            self.p.terminate()
            try:
                self.p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.p.kill()
        pateni_wineserver()


# ---------- Screenshot lan input XTEST ----------
def potret(layar, jalur):
    from PIL import Image
    jalur.parent.mkdir(parents=True, exist_ok=True)
    return Image.open(layar.gambar(jalur)).convert("RGB")


def titik_warna(gambar, warna, wates=10, kothak=None):
    x1, y1, x2, y2 = kothak or (0, 0, gambar.width, gambar.height)
    return [(x, y) for y in range(y1, min(y2, gambar.height))
            for x in range(x1, min(x2, gambar.width))
            if all(abs(a - b) <= wates
                   for a, b in zip(gambar.getpixel((x, y)), warna))]


def kothak_saka(titik):
    return (min(x for x, _ in titik), min(y for _, y in titik),
            max(x for x, _ in titik), max(y for _, y in titik))


def temokake(gambar, warna, jeneng, wates=10, paling_sithik=40):
    titik = titik_warna(gambar, warna, wates)
    cek(f"{jeneng} ketemu ing screenshot", len(titik) >= paling_sithik,
        f"{len(titik)} piksel {warna}")
    return kothak_saka(titik)


def tengah(kothak):
    return (kothak[0] + kothak[2]) // 2, (kothak[1] + kothak[3]) // 2


def gugus(nilai, lowongan=8):
    nilai = sorted(set(nilai))
    if not nilai:
        return []
    asil, saiki = [], [nilai[0]]
    for n in nilai[1:]:
        if n - saiki[-1] <= lowongan:
            saiki.append(n)
        else:
            asil.append(saiki); saiki = [n]
    asil.append(saiki)
    return asil


def geometri(layar, w):
    oyod = ctypes.c_ulong()
    x, y = ctypes.c_int(), ctypes.c_int()
    j, d, b, jeru = (ctypes.c_uint() for _ in range(4))
    dhasar._X.XGetGeometry(ctypes.c_void_p(layar.d), ctypes.c_ulong(w),
                           ctypes.byref(oyod), ctypes.byref(x), ctypes.byref(y),
                           ctypes.byref(j), ctypes.byref(d), ctypes.byref(b),
                           ctypes.byref(jeru))
    return x.value, y.value, j.value, d.value


def seret(layar, x1, y1, x2, y2, langkah=16):
    layar.fake(6, 0, int(x1), int(y1)); time.sleep(0.2)
    layar.fake(4, 1, int(x1), int(y1)); time.sleep(0.2)
    for i in range(1, langkah + 1):
        layar.fake(6, 0, int(x1 + (x2 - x1) * i / langkah),
                   int(y1 + (y2 - y1) * i / langkah))
        time.sleep(0.05)
    time.sleep(0.2)
    layar.fake(5, 1, int(x2), int(y2)); time.sleep(0.45)


def gawe_oyod(td):
    oyod = td / "proyek"
    (oyod / "Src" / "Modul").mkdir(parents=True)
    (oyod / "kosong").mkdir()
    (oyod / "Src" / "utama.jowo").write_text('nulis "halo"\n')
    (oyod / "Src" / "Modul" / "Aksi.jowo").write_text("# aksi\n")
    (oyod / "cathetan.txt").write_text("cathetan\n")
    (oyod / ".ndhelik").write_text("ndhelik\n")
    return oyod


# ---------- API programatik ----------
API = '''
nganggo gui

wadah tab_callback: utuh = 0
wadah tab_kosong: utuh = 0
wadah wit_callback: utuh = 0
wadah kode_owah: utuh = 0
wadah kode_kursor: utuh = 0
wadah aksi_cacah: utuh = 0

fungsi oyod() -> tulisan:
    mbalekake sakubeng("OYOD_UJI")

fungsi aksi():
    aksi_cacah = aksi_cacah + 1

fungsi tab_owah():
    tab_callback = tab_callback + 1
    yen gui.tab_aktif("tab") < 0:
        tab_kosong = 1

fungsi wit_owah():
    wit_callback = wit_callback + 1

fungsi kode_owah_aksi():
    kode_owah = kode_owah + 1

fungsi kode_kursor_aksi():
    kode_kursor = kode_kursor + 1

fungsi arep_tutup():
    nulis "arep tutup program:", gui.kaca_arep_tutup()

fungsi uji():
    nulis "wit awale:[" + gui.dalan_wit_kapilih("wit") + "]", gui.simpul_wit_kabukak("wit", oyod()), wit_callback
    iki pilih_jero = gui.pilih_wit("wit", sakubeng("OYOD_MIRING") + "/src/modul/aksi.jowo")
    nulis "wit pilih jero:", pilih_jero, gui.dalan_wit_kapilih("wit"), wit_callback >= 1
    nulis "wit kabukak:", gui.simpul_wit_kabukak("wit", oyod() + "/Src"), gui.simpul_wit_kabukak("wit", oyod() + "/Src/Modul")
    nulis "wit tutup bukak:", gui.tutup_simpul_wit("wit", oyod() + "/Src"), gui.simpul_wit_kabukak("wit", oyod() + "/Src"), gui.bukak_simpul_wit("wit", oyod() + "/Src"), gui.bukak_simpul_wit("wit", oyod() + "/kosong"), gui.simpul_wit_kabukak("wit", oyod() + "/kosong")
    nulis "wit ala tetep:", gui.pilih_wit("wit", oyod() + "/.ndhelik"), gui.pilih_wit("wit", oyod() + "/../njaba"), gui.pilih_wit("wit", oyod() + "/ora-ana"), gui.bukak_simpul_wit("wit", oyod() + "/cathetan.txt"), gui.atur_oyod_wit("wit", oyod() + "/ora-ana"), gui.dalan_wit_kapilih("wit")
    nulis_berkas(oyod() + "/anyar.txt", "anyar")
    nulis "wit anyarake:", gui.anyarake_wit("wit"), gui.pilih_wit("wit", oyod() + "/anyar.txt"), gui.dalan_wit_kapilih("wit")
    nulis "wit relatif:", gui.dalan_wit_kapilih("wit_ala")
    nulis "katon kaca:", gui.katon("kode"), gui.katon("biyasa")
    nulis "kursor unicode:", gui.atur_kursor("kode", 1, 7), gui.panggonan_kursor_bita("kode"), gui.baris_kursor("kode"), gui.kolom_kursor("kode")
    nulis "pilih bita:", gui.pilih_tulisan("kode", 5, 9), gui.panggonan_kursor_bita("kode"), gui.kolom_kursor("kode"), gui.pilih_tulisan("kode", 9, 2)
    iki owah_sadurunge = kode_owah
    iki kursor_sadurunge = kode_kursor
    iki isi_sadurunge = gui.isine("kode")
    iki kasil_warnani = gui.warnani_jowo("kode")
    nulis "warnani ajeg:", kasil_warnani, gui.isine("kode") == isi_sadurunge, gui.panggonan_kursor_bita("kode"), kode_owah == owah_sadurunge, kode_kursor == kursor_sadurunge, gui.warnani_jowo("ora-ana"), gui.warnani_jowo("utama")
    nulis "nomer baris:", gui.atur_nomer_baris("kode", salah), gui.atur_nomer_baris("kode", bener), gui.atur_nomer_baris("biyasa", bener), gui.atur_nomer_baris("ora-ana", bener)
    gui.atur_isi("biyasa", waca_berkas(sakubeng("BERKAS_BARIS")))
    nulis "baris dinormalake:", gui.isine("biyasa") == "siji\\nloro\\ntelu\\npapat", dawa(gui.isine("biyasa"))
    iki kursor_2 = kode_kursor
    gui.atur_kursor("kode", 2, 3)
    nulis "callback kursor program:", kode_kursor > kursor_2, gui.panggonan_kursor_bita("kode")
    nulis "tab reged:", gui.atur_reged_tab("kaca_b", bener), gui.reged_tab("kaca_b"), gui.atur_tandha_tab("kaca_b", "loro.jowo"), gui.tandha_tab("kaca_b"), gui.reged_tab("kaca_b"), gui.atur_tandha_tab("kaca_b", "")
    gui.atur_katon("kiwa", salah)
    nulis "paned ndhelik:", gui.katon("kiwa"), gui.katon("tengen"), gui.panggonan_paned("paned")
    gui.atur_katon("kiwa", bener)
    nulis "paned bali:", gui.katon("kiwa"), gui.panggonan_paned("paned"), gui.panggonan_paned("paned_ngadeg"), gui.panggonan_paned("wit")
    iki cb = tab_callback
    nulis "tab padha:", gui.pilih_tab("tab", 0), tab_callback == cb
    cb = tab_callback
    nulis "tab pilih b:", gui.pilih_kaca_tab("kaca_b"), gui.kaca_tab_aktif("tab"), gui.tab_aktif("tab"), tab_callback == cb + 1
    nulis "tab isi awet:", gui.pilih_kaca_tab("kaca_a"), gui.panggonan_kursor_bita("kode"), dawa(gui.isine("kode")) > 20
    gui.pilih_kaca_tab("kaca_b")
    cb = tab_callback
    nulis "tab tutup ora aktif:", gui.tutup_kaca_tab("kaca_a"), gui.cacah_tab("tab"), gui.kaca_tab_aktif("tab"), gui.nomer_kaca_tab("kaca_b"), tab_callback == cb, "[" + gui.isine("kode") + "]", gui.katon("kode")
    nulis "tab id maneh:", gui.kaca_tab_bisa_tutup("tab", "kaca_a", "anyar.jowo", arep_tutup), gui.papan_kode("kaca_a", "kode", "isi anyar"), gui.isine("kode"), gui.cacah_tab("tab"), gui.kaca_tab_aktif("tab")
    gui.pilih_kaca_tab("kaca_c")
    cb = tab_callback
    nulis "tab tutup aktif:", gui.tutup_kaca_tab("kaca_c"), gui.kaca_tab_aktif("tab"), gui.cacah_tab("tab"), tab_callback == cb + 1
    gui.pilih_kaca_tab("kaca_a")
    cb = tab_callback
    nulis "tab tutup pungkasan:", gui.tutup_kaca_tab("kaca_a"), gui.kaca_tab_aktif("tab"), gui.cacah_tab("tab"), tab_callback == cb + 1
    nulis "tab tutup d:", gui.tutup_kaca_tab("kaca_d"), gui.kaca_tab_aktif("tab"), gui.cacah_tab("tab")
    cb = tab_callback
    nulis "tab kosong:", gui.tutup_kaca_tab("kaca_b"), gui.cacah_tab("tab"), gui.tab_aktif("tab"), "[" + gui.kaca_tab_aktif("tab") + "]", tab_callback == cb, tab_kosong
    nulis "tab ala:", gui.cacah_tab("ora-ana"), gui.tab_aktif("wit"), gui.pilih_tab("tab", 0), gui.nomer_kaca_tab("wit"), gui.tutup_kaca_tab("wit")
    gui.tutup()

gui.gaya("peteng")
nulis "css:", gui.gaya_css("box.uji-panel{background:#123456;color:#ffffff;} notebook.uji-tab>header>tabs>tab:checked{background:#0f766e;} textview.uji-kode text{background:#0b1020;color:#e5e7eb;}"), gui.gaya_css(""), gui.gaya_css("box { color red; }"), gui.gaya_css("box { color: red;"), gui.gaya_css("/* ora ditutup"), gui.gaya_css(waca_berkas(sakubeng("CSS_GEDHE"))), gui.gaya_css(waca_berkas(sakubeng("CSS_NUL")))
gui.jendela("utama", "ApiWindowsEditor", 920, 660)
gui.atur_pinggir("utama", 0)
gui.atur_jarak("utama", 0)
nulis "bilah menu:", gui.bilah_menu("utama", "bilah"), gui.menu("bilah", "menu_berkas", "Berkas"), gui.menu_tumindak("menu_berkas", "menu_bukak", "Bukak", aksi), gui.atur_kelas("bilah", "uji-menu")
gui.baris("utama", "sirah")
nulis "ikon:", gui.tombol_ikon("sirah", "ikon_wadhah", "wadhah", "Penjelajah berkas sing dawane banget (Ctrl+B)", aksi), gui.tombol_ikon("sirah", "ikon_ala", "ikon-ora-ana", "Cadangan", aksi), gui.tombol_ikon("sirah", "ikon_kosong", "", "X", aksi), gui.tooltip("ikon_wadhah")
nulis "kelas ala:", gui.atur_kelas("sirah", "uji-panel"), gui.atur_kelas("sirah", "a b"), gui.atur_kelas("sirah", ""), gui.atur_kelas("sirah", "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"), gui.atur_kelas("ora-ana", "x")
nulis "wit oyod ala:", gui.wit_berkas("utama", "wit_ala", oyod() + "/ora-ana"), gui.wit_berkas("utama", "wit_berkas_ala", oyod() + "/cathetan.txt")
nulis "paned gawe:", gui.paned("utama", "paned_ala", "miring"), gui.paned("utama", "paned", "mendatar"), gui.bageyan_paned("paned", "kiwa", 1), gui.bageyan_paned("paned", "kiwa2", 1), gui.bageyan_paned("paned", "tengen", 2), gui.bageyan_paned("paned", "telu", 3), gui.atur_panggonan_paned("paned", 196), gui.atur_panggonan_paned("paned", -1), gui.atur_panggonan_paned("paned", 16385), gui.panggonan_paned("paned")
gui.gulung("kiwa", "gulung_wit")
nulis "wit gawe:", gui.wit_berkas("gulung_wit", "wit", oyod()), gui.nalika_owah("wit", wit_owah), gui.nalika_aktif_wit("wit", aksi), gui.nalika_aktif_wit("wit", aksi), gui.menu_konteks("wit", "konteks_wit"), gui.menu_tumindak("konteks_wit", "konteks_wit_bukak", "Bukak", aksi)
gui.tab("tengen", "tab")
gui.atur_kelas("tab", "uji-tab")
nulis "induk ala:", gui.tandha("tab", "ala_tab", "Ala"), gui.tandha("paned", "ala_paned", "Ala"), gui.nalika_owah("tab", tab_owah)
gui.kaca_tab_bisa_tutup("tab", "kaca_a", "siji.jowo", arep_tutup)
gui.papan_kode("kaca_a", "kode", "a é 😀 z\\niki x: utuh = 42 # komentar\\nnulis \\"halo\\"\\n")
gui.atur_kelas("kode", "uji-kode")
gui.nalika_owah("kode", kode_owah_aksi)
gui.nalika_kursor_owah("kode", kode_kursor_aksi)
gui.menu_konteks("kode", "konteks_kode")
gui.menu_tumindak("konteks_kode", "konteks_kode_salin", "Salin", aksi)
gui.kaca_tab_bisa_tutup("tab", "kaca_b", "loro", arep_tutup)
gui.papan_tulisan("kaca_b", "biyasa", "biyasa")
gui.kaca_tab_bisa_tutup("tab", "kaca_c", "telu.jowo", arep_tutup)
nulis "wit relatif id maneh:", gui.wit_berkas("kaca_c", "wit_ala", "proyek")
gui.paned("kaca_c", "paned_ngadeg", "ngadeg")
gui.bageyan_paned("paned_ngadeg", "ndhuwur", 1)
gui.tandha("ndhuwur", "t_ndhuwur", "Ndhuwur")
gui.bageyan_paned("paned_ngadeg", "ngisor", 2)
gui.tandha("ngisor", "t_ngisor", "Ngisor")
gui.atur_panggonan_paned("paned_ngadeg", 80)
gui.kaca_tab_bisa_tutup("tab", "kaca_d", "papat.jowo", arep_tutup)
gui.tandha("kaca_d", "tandha_d", "Papat")
gui.atur_tooltip("tandha_d", "Tooltip papat")
gui.menu_konteks("tandha_d", "konteks_d")
gui.menu_tumindak("konteks_d", "konteks_d_aksi", "Aksi", aksi)
nulis "tab gawe:", tab_callback, tab_kosong, gui.cacah_tab("tab"), gui.tab_aktif("tab"), gui.kaca_tab_aktif("tab"), gui.nomer_kaca_tab("kaca_b"), gui.tandha_tab("kaca_b"), "[" + gui.kaca_arep_tutup() + "]"
nulis "pintasan:", gui.pintasan("utama", "ctrl+plus", aksi), gui.pintasan("utama", "ctrl+equal", aksi), gui.pintasan("utama", "ctrl+plus", aksi)
nulis "durung:", gui.grid("utama", "grid_ala"), gui.kanvas("utama", "kanvas_ala")
gui.sawise(500, uji)
nulis "mlaku:", gui.mlaku()
'''


def uji_api(layar, td, oyod):
    baris = td / "baris.txt"
    baris.write_bytes(b"siji\r\nloro\rtelu\npapat")
    css_gedhe = td / "css-gedhe.txt"
    css_gedhe.write_text("box{color:#ffffff;}" + " " * 66000)
    css_nul = td / "css-nul.txt"
    css_nul.write_bytes(b"box{color:#ffffff;}\x00")
    exe = kompile_windows(td, tulis(td, "api.jowo", API), td / "api")
    env = {
        "OYOD_UJI": dalan_windows(oyod),
        "OYOD_MIRING": "Z:" + str(oyod),
        "BERKAS_BARIS": dalan_windows(baris),
        "CSS_GEDHE": dalan_windows(css_gedhe),
        "CSS_NUL": dalan_windows(css_nul),
    }
    r = jalan_wine(layar, exe, td, env)
    cek("api Wine metu dhewe tanpa crash", r.returncode == 0,
        r.stdout + r.stderr)
    o = dalan_windows(oyod)
    aksi = o + "\\Src\\Modul\\Aksi.jowo"
    for baris_uji in [
        "css: true false false false false false false",
        "bilah menu: true true true true",
        "ikon: true true false Penjelajah berkas sing dawane banget (Ctrl+B)",
        "kelas ala: true false false false false",
        "wit oyod ala: false false",
        "paned gawe: false true true false true false true false false 196",
        "wit gawe: true true true false true true",
        "induk ala: false false true",
        "wit relatif id maneh: true",
        "tab gawe: 1 0 4 0 kaca_a 1 loro []",
        "pintasan: true true false",
        "durung: false false",
        f"wit awale:[{o}] true 0",
        f"wit pilih jero: true {aksi} true",
        "wit kabukak: true true",
        "wit tutup bukak: true false true true true",
        f"wit ala tetep: false false false false false {aksi}",
        f"wit anyarake: true true {o}\\anyar.txt",
        f"wit relatif: {o}",
        "katon kaca: true false",
        "kursor unicode: true 10 1 7",
        "pilih bita: true 5 5 false",
        "warnani ajeg: true true 5 true true false false",
        "nomer baris: true true false false",
        "baris dinormalake: true 20",
        "callback kursor program: true 14",
        "tab reged: true true true loro.jowo true false",
        "paned ndhelik: false true 196",
        "paned bali: true 196 80 -1",
        "tab padha: true true",
        "tab pilih b: true kaca_b 1 true",
        "tab isi awet: true 14 true",
        "tab tutup ora aktif: true 3 kaca_b 0 true [] false",
        "tab id maneh: true true isi anyar 4 kaca_b",
        "tab tutup aktif: true kaca_d 3 true",
        "tab tutup pungkasan: true kaca_d 2 true",
        "tab tutup d: true kaca_b 1",
        "tab kosong: true 0 -1 [] true 0",
        "tab ala: -1 -1 false -1 false",
        "mlaku: true",
    ]:
        cek(f"api: {baris_uji[:54]}", baris_uji in r.stdout,
            r.stdout + r.stderr)
    cek("stub grid/kanvas gagal cetho ing stderr",
        "durung didhukung ing Windows" in r.stderr, r.stderr)


GEDHE = '''
nganggo gui

fungsi uji():
    gui.atur_isi("kode", waca_berkas(sakubeng("TEKS_GEDHE")))
    nulis "gedhe:", dawa(gui.isine("kode")), gui.warnani_jowo("kode")
    gui.atur_isi("kode", waca_berkas(sakubeng("TEKS_100")))
    nulis "satus ewu:", dawa(gui.isine("kode")), gui.warnani_jowo("kode")
    gui.tutup()

gui.gaya("peteng")
gui.jendela("utama", "GedheWine", 720, 480)
gui.papan_kode("utama", "kode", "")
gui.sawise(300, uji)
nulis "mlaku:", gui.mlaku()
'''


def uji_gedhe(layar, td):
    pola = "iki x: utuh = 42 # komentar\n"
    gedhe = td / "gedhe.txt"
    gedhe.write_text((pola * (2_000_000 // len(pola) + 1))[:2_000_000])
    satus = td / "satus.txt"
    satus.write_text((pola * (100_000 // len(pola) + 1))[:100_000])
    exe = kompile_windows(td, tulis(td, "gedhe.jowo", GEDHE), td / "gedhe")
    wiwit = time.time()
    r = jalan_wine(layar, exe, td, {
        "TEKS_GEDHE": dalan_windows(gedhe),
        "TEKS_100": dalan_windows(satus),
    }, wates=180)
    cek("RichEdit 2.000.000 bita kamot, warnani >500 ewu ditolak",
        r.returncode == 0 and "gedhe: 2000000 false" in r.stdout,
        r.stdout + r.stderr)
    cek("warnani 100.000 aksara kasil ing Wine",
        "satus ewu: 100000 true" in r.stdout and "mlaku: true" in r.stdout,
        r.stdout + r.stderr)
    print(f"gedhe Wine: {time.time() - wiwit:.1f} detik sak proses-e")


# ---------- Interaksi XTEST lan screenshot ----------
INTERAKSI = '''
nganggo gui

wadah tutup_cacah: utuh = 0
wadah kode_owah: utuh = 0

fungsi aksi():
    nulis "aksi ikon"

fungsi tab_owah():
    nulis "tab aktif:", gui.kaca_tab_aktif("tab")

fungsi arep_tutup():
    tutup_cacah = tutup_cacah + 1
    iki id = gui.kaca_arep_tutup()
    yen tutup_cacah == 1:
        nulis "arep tutup batal:", id, gui.cacah_tab("tab")
    liyane:
        nulis "arep tutup tenan:", salinan(id), gui.tutup_kaca_tab(salinan(id)), gui.cacah_tab("tab"), gui.kaca_tab_aktif("tab")

fungsi wit_kapilih():
    nulis "wit kapilih:", gui.dalan_wit_kapilih("wit")

fungsi wit_aktif():
    nulis "wit aktif:", gui.dalan_wit_kapilih("wit")

fungsi kode_owah_aksi():
    kode_owah = kode_owah + 1
    nulis "kode owah:", kode_owah, dawa(gui.isine("kode"))
    gui.warnani_jowo("kode")

fungsi lapor():
    nulis "lapor:", gui.panggonan_paned("paned"), gui.kaca_tab_aktif("tab"), gui.dalan_wit_kapilih("wit")

fungsi pintasan_equal():
    nulis "pintasan equal"

fungsi pintasan_plus():
    nulis "pintasan plus"

fungsi fokus_wit():
    gui.fokus("wit")

gui.gaya("peteng")
gui.gaya_css("window.uji{background:#101820;color:#ffffff;} box.aktivitas{background:#202830;} button.ikon-uji{background:#304050;color:#ffffff;} treeview.uji-wit{background:#182030;color:#ffffff;font-size:18px;} treeview.uji-wit:selected{background:#7a3cff;color:#ffffff;} paned.uji-paned>separator{background:#ff00ff;} notebook.uji-tab>header{background:#202838;} notebook.uji-tab>header>tabs>tab{background:#283448;color:#dbeafe;} notebook.uji-tab>header>tabs>tab:checked{background:#0f766e;color:#ffffff;border-top:3px solid #f59e0b;} notebook.uji-tab>header>tabs>tab label{color:#dbeafe;} notebook.uji-tab>header>tabs>tab:checked label{color:#ffffff;} button.jowo-tab-tutup{background:#e01010;color:#ffffff;} textview.uji-kode text{background:#0b1020;color:#e5e7eb;font-size:16px;} box.kaca-uji{background:#111827;} button.lapor{background:#8040e0;color:#ffffff;} label.status{background:#111827;color:#ffffff;}")
gui.jendela("utama", "EditorWineUji", 900, 620)
gui.atur_kelas("utama", "uji")
gui.atur_pinggir("utama", 0)
gui.atur_jarak("utama", 0)
gui.baris("utama", "awak")
gui.atur_ngembang("awak", bener)
gui.atur_jarak("awak", 0)
gui.kolom("awak", "aktivitas")
gui.atur_ukuran("aktivitas", 46, -1)
gui.atur_kelas("aktivitas", "aktivitas")
gui.atur_jarak("aktivitas", 6)
gui.tombol_ikon("aktivitas", "ikon_wadhah", "wadhah", "Penjelajah berkas sing dawane banget (Ctrl+B)", aksi)
gui.atur_kelas("ikon_wadhah", "ikon-uji")
gui.tombol_ikon("aktivitas", "ikon_golek", "golek", "Golek lan ganti (Ctrl+F)", aksi)
gui.atur_kelas("ikon_golek", "ikon-uji")
gui.tombol_ikon("aktivitas", "ikon_weton", "weton", "Panel weton (Ctrl+J)", aksi)
gui.atur_kelas("ikon_weton", "ikon-uji")
gui.tombol_ikon("aktivitas", "ikon_gaya", "gaya", "Tema peteng utawa padhang", aksi)
gui.atur_kelas("ikon_gaya", "ikon-uji")
gui.paned("awak", "paned", "mendatar")
gui.atur_kelas("paned", "uji-paned")
gui.bageyan_paned("paned", "kiwa", 1)
gui.bageyan_paned("paned", "tengen", 2)
gui.atur_panggonan_paned("paned", 196)
gui.gulung("kiwa", "gulung_wit")
gui.wit_berkas("gulung_wit", "wit", sakubeng("OYOD_UJI"))
gui.atur_kelas("wit", "uji-wit")
gui.nalika_owah("wit", wit_kapilih)
gui.nalika_aktif_wit("wit", wit_aktif)
gui.menu_konteks("wit", "konteks_wit")
gui.menu_tumindak("konteks_wit", "konteks_wit_bukak", "Bukak", aksi)
gui.tab("tengen", "tab")
gui.atur_kelas("tab", "uji-tab")
gui.nalika_owah("tab", tab_owah)
gui.kaca_tab_bisa_tutup("tab", "kaca_a", "utama.jowo", arep_tutup)
gui.atur_pinggir("kaca_a", 0)
gui.atur_jarak("kaca_a", 0)
gui.atur_kelas("kaca_a", "kaca-uji")
gui.papan_kode("kaca_a", "kode", "# Editor Jowo ing Wine\\nnganggo gui\\n\\nfungsi sapa(jeneng: tulisan) -> tulisan:\\n    mbalekake \\"Halo \\" + jeneng\\n\\niki cacah: utuh = 42\\niki rega: pecahan = 12.5\\nnulis sapa(\\"Arin\\"), cacah, rega\\n")
gui.atur_kelas("kode", "uji-kode")
gui.warnani_jowo("kode")
gui.nalika_owah("kode", kode_owah_aksi)
gui.menu_konteks("kode", "konteks_kode")
gui.menu_tumindak("konteks_kode", "konteks_kode_salin", "Salin", aksi)
gui.kaca_tab_bisa_tutup("tab", "kaca_b", "editor.jowo", arep_tutup)
gui.atur_pinggir("kaca_b", 0)
gui.papan_kode("kaca_b", "kode_b", "isi loro\\n")
gui.atur_kelas("kode_b", "uji-kode")
gui.atur_reged_tab("kaca_b", bener)
gui.kaca_tab_bisa_tutup("tab", "kaca_c", "modul_siji.jowo", arep_tutup)
gui.tandha("kaca_c", "t_c", "Modul siji")
gui.kaca_tab_bisa_tutup("tab", "kaca_d", "modul_loro.jowo", arep_tutup)
gui.tandha("kaca_d", "t_d", "Modul loro")
gui.kaca_tab_bisa_tutup("tab", "kaca_e", "cathetan.jowo", arep_tutup)
gui.tandha("kaca_e", "t_e", "Cathetan")
gui.kaca_tab_bisa_tutup("tab", "kaca_f", "proyek.jowo", arep_tutup)
gui.tandha("kaca_f", "t_f", "Proyek")
gui.kaca_tab_bisa_tutup("tab", "kaca_g", "bantuan.jowo", arep_tutup)
gui.tandha("kaca_g", "t_g", "Bantuan")
gui.baris("utama", "status")
gui.atur_jarak("status", 0)
gui.tandha("status", "tandha_status", "Jowo v0.2.0 - Wine, dudu PC Windows")
gui.atur_kelas("tandha_status", "status")
gui.atur_ngembang("tandha_status", bener)
gui.tombol("status", "tombol_lapor", "Lapor", lapor)
gui.atur_kelas("tombol_lapor", "lapor")
gui.pilih_wit("wit", sakubeng("OYOD_UJI") + "/Src/Modul/Aksi.jowo")
gui.pintasan("utama", "ctrl+equal", pintasan_equal)
gui.pintasan("utama", "ctrl+plus", pintasan_plus)
gui.sawise(300, fokus_wit)
nulis "mlaku:", gui.mlaku()
'''


def gugus_tutup(gambar):
    abang = titik_warna(gambar, (224, 16, 16), 14)
    cek("tombol tutup tab katon", len(abang) > 100, len(abang))
    y = (min(y for _, y in abang) + max(y for _, y in abang)) // 2
    return gugus([x for x, _ in abang], 8), y


def uji_interaksi(layar, td, oyod):
    exe = kompile_windows(td, tulis(td, "interaksi.jowo", INTERAKSI),
                          td / "interaksi")
    p = Proses(layar, exe, td, {"OYOD_UJI": dalan_windows(oyod)})
    try:
        # Judhul Wine katon sadurunge jendela-ne viewable; fokus
        # langsung bisa BadMatch lan mateni proses uji. Enteni
        # judhul-e, wenehi wektu map, lagi fokus.
        pungkasan = time.time() + 20
        while time.time() < pungkasan and not any(
                j == "EditorWineUji" for _, j in layar.jendela()):
            time.sleep(0.2)
        time.sleep(2.0)
        w = layar.fokus("EditorWineUji", wates=20)
        cek("interaksi jendela Wine katon", w is not None, layar.jendela())
        time.sleep(1.0)
        screenshot = Path(os.environ.get(
            "JOWO_WINDOWS_EDITOR_SCREENSHOT",
            dhasar.SCREENSHOT or td / "gui-windows-editor-wine.png"))
        gambar = potret(layar, screenshot)
        print(f"screenshot: {screenshot}")
        temokake(gambar, (32, 40, 48), "bilah aktivitas CSS", paling_sithik=500)
        temokake(gambar, (24, 32, 48), "latar wit CSS", paling_sithik=500)
        kapilih = temokake(gambar, (122, 60, 255), "wit kapilih CSS",
                           wates=16, paling_sithik=100)
        temokake(gambar, (255, 0, 255), "pamisah paned CSS", wates=30)
        temokake(gambar, (15, 118, 110), "tab aktif CSS", paling_sithik=500)
        temokake(gambar, (11, 16, 32), "latar RichEdit CSS", wates=0, paling_sithik=1000)
        pinggir = temokake(gambar, (29, 34, 48), "pinggir nomer baris",
                           wates=0, paling_sithik=500)
        nomer = [(x, y) for y in range(pinggir[1], pinggir[3] + 1)
                 for x in range(pinggir[0], pinggir[2] + 1)
                 if sum(gambar.getpixel((x, y))) > 240]
        cek("nomer baris akeh baris, dudu tumpuk siji",
            len(gugus([y for _, y in nomer], 3)) >= 6,
            (pinggir, gugus([y for _, y in nomer], 3)))
        for warna, jeneng in [
                ((183, 166, 255), "tembung kunci warnani"),
                ((140, 233, 154), "tulisan warnani"),
                ((255, 184, 107), "angka warnani"),
                ((125, 211, 252), "jinising warnani")]:
            temokake(gambar, warna, jeneng, wates=18, paling_sithik=4)

        # Wit asli: klik baris kapilih banjur Enter.
        layar.klik(*tengah(kapilih))
        layar.tombol(RETURN)
        cek("wit Enter ngaktifake berkas",
            p.tunggu("wit aktif: " + dalan_windows(oyod)
                     + "\\Src\\Modul\\Aksi.jowo"), p.weton)

        # Tab: klik tab kapindho, tombol x dibatalake dhisik, lagi
        # klik kapindho tenan nutup.
        gambar = potret(layar, td / "interaksi-tab.png")
        gugus_x, y = gugus_tutup(gambar)
        cek("tombol tutup tab kapisah", len(gugus_x) >= 3, gugus_x)
        layar.klik(gugus_x[1][0] - 45, y)
        cek("tab kapindho diklik XTEST", p.tunggu("tab aktif: kaca_b"), p.weton)
        gambar = potret(layar, td / "interaksi-tab2.png")
        gugus_x, y = gugus_tutup(gambar)
        layar.klik((gugus_x[1][0] + gugus_x[1][-1]) // 2, y)
        cek("tombol x oleh dibatalake callback",
            p.tunggu("arep tutup batal: kaca_b 7"), p.weton)
        gambar = potret(layar, td / "interaksi-tab3.png")
        gugus_x, y = gugus_tutup(gambar)
        layar.klik((gugus_x[1][0] + gugus_x[1][-1]) // 2, y)
        cek("tombol x kapindho nutup tenan",
            p.tunggu("arep tutup tenan: kaca_b true 6 kaca_c"), p.weton)
        gambar = potret(layar, td / "interaksi-tab4.png")
        gugus_x, y = gugus_tutup(gambar)
        layar.klik(gugus_x[0][0] - 45, y)
        cek("bali menyang tab kapisan", p.tunggu("tab aktif: kaca_a"), p.weton)

        # Tab luber: tombol gulung tengen nggeser sirah, kiwa mbalekake.
        gambar = potret(layar, td / "interaksi-luber1.png")
        sadurunge, y = gugus_tutup(gambar)
        x_jendela, _, j_jendela, _ = geometri(layar, w)
        layar.klik(x_jendela + j_jendela - 20, y)
        time.sleep(0.4)
        gambar = potret(layar, td / "interaksi-luber2.png")
        sakwise, y = gugus_tutup(gambar)
        cek("tombol gulung tab luber nggeser sirah",
            [g[0] for g in sakwise] != [g[0] for g in sadurunge],
            (sadurunge, sakwise))
        layar.klik(x_jendela + j_jendela - 44, y)
        time.sleep(0.4)

        # Paned: seret pamisah magenta, banjur lapor saka API.
        gambar = potret(layar, td / "interaksi-paned1.png")
        pamisah = temokake(gambar, (255, 0, 255), "pamisah sadurunge diseret",
                           wates=30)
        x, y = tengah(pamisah)
        seret(layar, x, y, x + 90, y)
        gambar = potret(layar, td / "interaksi-paned2.png")
        pamisah2 = temokake(gambar, (255, 0, 255), "pamisah sakwise diseret",
                            wates=30)
        cek("pamisah paned pindhah diseret XTEST",
            tengah(pamisah2)[0] > x + 55, (pamisah, pamisah2))
        lapor = temokake(gambar, (128, 64, 224), "tombol lapor")
        layar.klik(*tengah(lapor))
        cek("lapor paned metu", p.tunggu("lapor: "), p.weton)
        baris = [b for b in p.weton.splitlines() if b.startswith("lapor:")][-1]
        cek("panggonan paned anyar luwih saka 250",
            int(baris.split()[1]) > 250, baris)

        # RichEdit: klik papan, ketik tenan; callback warnani maneh
        # tanpa muter. Pintasan equal lan plus loro-lorone.
        gambar = potret(layar, td / "interaksi-kode.png")
        kode = temokake(gambar, (11, 16, 32), "papan kode kanggo diketik",
                        wates=0, paling_sithik=1000)
        layar.klik(kode[0] + 120, kode[1] + 80)
        time.sleep(0.5)
        layar.ketik("x")
        cek("ketik RichEdit ngundang nalika_owah sepisan",
            p.tunggu("kode owah: 1 "), p.weton)
        layar.tombol(ord("="), CTRL)
        cek("pintasan ctrl+equal XTEST", p.tunggu("pintasan equal"), p.weton)
        layar.tombol(ord("="), CTRL, SHIFT)
        cek("pintasan ctrl+plus XTEST", p.tunggu("pintasan plus"), p.weton)
        cek("screenshot editor Wine kasimpen",
            screenshot.is_file() and screenshot.stat().st_size > 5000,
            screenshot)
    finally:
        p.pateni()



# ---------- Perluasan GUI umum: busak_kelas, tombol_kapencet, CSS ----------
SLOT = '''
nganggo gui

wadah aktif: tulisan = ""

fungsi slot():
    iki id = gui.tombol_kapencet()
    nulis "slot kapencet:", id
    yen aktif != "":
        nulis "busak lawas:", gui.busak_kelas(salinan(aktif), "aktif")
    aktif = salinan(id)
    nulis "atur aktif:", gui.atur_kelas(salinan(id), "aktif")

fungsi njaba():
    nulis "njaba wiwit:", gui.tombol_kapencet()
    nulis "nested nutul:", gui.nutul("slot3")
    nulis "njaba sakwise nested:", gui.tombol_kapencet()

fungsi menu_aksi():
    nulis "menu aksi, kapencet:", gui.tombol_kapencet()

fungsi siap():
    nulis "siap potret:", gui.tombol_kapencet(), aktif

nulis "kapencet awale:[" + gui.tombol_kapencet() + "]"
gui.gaya_css("window{background:#101820;} button.slot{background:#1f2937;color:#ffffff;border:2px solid #64748b;border-radius:14px;text-align:left;font-size:16px;} button.aktif{background:#0f766e;border-color:#f59e0b;} label.total{background:#111827;color:#ffffff;border-bottom:3px solid #f59e0b;border-radius:10px;text-align:right;font-size:20px;} label.tengah{background:#1e3a5f;color:#ffffff;border:1px solid #38bdf8;border-radius:8px;text-align:center;font-size:16px;} button.lawas{background:#334155;color:#ffffff;}")
gui.jendela("utama", "SlotUji", 640, 460)
gui.atur_pinggir("utama", 18)
gui.atur_jarak("utama", 10)
gui.bilah_menu("utama", "bilah")
gui.menu("bilah", "menu_berkas", "Berkas")
gui.menu_tumindak("menu_berkas", "menu_bukak", "Bukak", menu_aksi)
gui.tandha("utama", "total", "Total Rp 125.000")
gui.atur_kelas("total", "total")
gui.atur_ukuran("total", 420, 46)
gui.atur_ngembang("total", bener)
gui.tandha("utama", "tengah", "Tandha tengah")
gui.atur_kelas("tengah", "tengah")
gui.atur_ukuran("tengah", 420, 38)
gui.tombol("utama", "slot1", "Slot siji - Kopi", slot)
gui.atur_kelas("slot1", "slot")
gui.atur_ukuran("slot1", 420, 48)
gui.tombol("utama", "slot2", "Slot loro - Teh", slot)
gui.atur_kelas("slot2", "slot")
gui.atur_ukuran("slot2", 420, 48)
gui.tombol_ikon("utama", "slot3", "golek", "Slot telu ikon", slot)
gui.atur_kelas("slot3", "slot")
gui.tombol("utama", "njaba", "Nested", njaba)
gui.tombol("utama", "lawas", "Tombol lawas", slot)
gui.atur_kelas("lawas", "lawas")
nulis "atur isi tombol:", gui.atur_isi("slot2", "Slot loro - Teh anyar"), gui.isine("slot2")
nulis "atur isi ikon:", gui.atur_isi("slot3", "Slot telu anyar"), gui.isine("slot3"), gui.atur_isi("ora-ana", "x")
nulis "busak ala:", gui.busak_kelas("slot1", "a b"), gui.busak_kelas("slot1", ""), gui.busak_kelas("ora-ana", "aktif"), gui.busak_kelas("slot1", "aktif")
nulis "nutul slot1:", gui.nutul("slot1")
nulis "nutul menu:", gui.nutul("menu_bukak")
nulis "nutul njaba:", gui.nutul("njaba")
nulis "nutul slot1 maneh:", gui.nutul("slot1")
gui.sawise(400, siap)
nulis "mlaku:", gui.mlaku()
'''


def kothak_baris_pisanan(gambar, warna, kothak, wates=10):
    """Kothak gugus baris pisanan warna iki (slot2, dudu slot3
    sak ngisore sing warnane padha)."""
    titik = titik_warna(gambar, warna, wates, kothak)
    baris = gugus([y for _, y in titik], 4)
    if not baris:
        return (0, 0, 0, 0)
    y1, y2 = baris[0][0], baris[0][-1]
    return kothak_saka([(x, y) for x, y in titik if y1 <= y <= y2])

SLOT_WETON = [
    "kapencet awale:[]",
    "atur isi tombol: true Slot loro - Teh anyar",
    "atur isi ikon: true Slot telu anyar false",
    "busak ala: false false false true",
    "slot kapencet: slot1",
    "menu aksi, kapencet: slot1",
    "njaba wiwit: njaba",
    "slot kapencet: slot3",
    "njaba sakwise nested: slot3",
    "siap potret: slot1 slot1",
]


def uji_slot_css(layar, td):
    """busak_kelas/tombol_kapencet lan subset CSS opt-in ing Wine:
    border/border-bottom/border-color/border-radius/text-align
    tombol+tandha, klik XTEST tenan ngowahi slot aktif."""
    exe = kompile_windows(td, tulis(td, "slot.jowo", SLOT), td / "slot")
    p = Proses(layar, exe, td)
    try:
        cek("slot Wine siap", p.tunggu("siap potret: slot1 slot1"), p.weton)
        for baris in SLOT_WETON:
            cek(f"slot weton: {baris[:44]}", baris in p.weton, p.weton)
        time.sleep(0.8)
        gambar = potret(layar, td / "slot-css-wine.png")
        print(f"screenshot slot Wine: {td / 'slot-css-wine.png'}")
        aktif = temokake(gambar, (15, 118, 110), "slot aktif teal CSS")
        temokake(gambar, (245, 158, 11), "border-color aktif + border-bottom total")
        slot2 = kothak_baris_pisanan(
            gambar, (31, 41, 55),
            (0, aktif[3] + 1, gambar.width, gambar.height))
        cek("slot ora aktif latar CSS ketemu",
            slot2[2] > slot2[0] + 200, slot2)
        # Pojok bunder: pojok kothak pinggir slot2 iku latar jendela,
        # dudu latar/pinggir tombol; pinggir ndhuwur tengah slate.
        pinggir = titik_warna(gambar, (100, 116, 139), 12,
                              (slot2[0] - 4, slot2[1] - 4, slot2[2] + 5, slot2[3] + 5))
        cek("pinggir border slot2 katon", len(pinggir) >= 40, len(pinggir))
        kx1, ky1, kx2, ky2 = kothak_saka(pinggir)
        pojok = gambar.getpixel((kx1, ky1))
        cek("border-radius: pojok slot2 latar jendela",
            all(abs(a - b) <= 14 for a, b in zip(pojok, (16, 24, 32))), pojok)
        putih = [(x, y) for x, y in titik_warna(
            gambar, (255, 255, 255), 12,
            (slot2[0], slot2[1] + 6, slot2[2] + 1, slot2[3] - 5))]
        cek("text-align left tombol slot2",
            putih and min(x for x, _ in putih) < slot2[0] + 40
            and max(x for x, _ in putih) < (slot2[0] + slot2[2]) // 2,
            (slot2, putih[:3]))
        total = kothak_baris_pisanan(
            gambar, (17, 24, 39), (0, 0, gambar.width, gambar.height), wates=3)
        cek("tandha total latar CSS ketemu", total[2] > total[0] + 200, total)
        putih_total = titik_warna(gambar, (255, 255, 255), 12,
                                  (total[0], total[1] + 6, total[2] + 1, total[3] - 5))
        cek("text-align right tandha total",
            putih_total and max(x for x, _ in putih_total) > total[2] - 40
            and min(x for x, _ in putih_total) > (total[0] + total[2]) // 2,
            total)
        tengah_k = kothak_baris_pisanan(
            gambar, (30, 58, 95),
            (0, total[3] + 1, gambar.width, aktif[1]))
        cek("tandha tengah latar CSS ketemu ing screenshot",
            tengah_k[2] > tengah_k[0] + 200, tengah_k)
        putih_tengah = titik_warna(
            gambar, (255, 255, 255), 12,
            (tengah_k[0], tengah_k[1] + 6, tengah_k[2] + 1, tengah_k[3] - 5))
        cek("text-align center tandha tengah",
            putih_tengah
            and min(x for x, _ in putih_tengah) > tengah_k[0] + 60
            and max(x for x, _ in putih_tengah) < tengah_k[2] - 60,
            tengah_k)
        # Klik tenan slot2: callback bareng maca id, aktif pindhah,
        # busak_kelas mbusak rupa aktif slot1.
        layar.klik(*tengah(slot2))
        cek("klik XTEST slot2 kacathet tombol_kapencet",
            p.tunggu("slot kapencet: slot2"), p.weton)
        time.sleep(0.8)
        gambar = potret(layar, td / "slot-css-wine-2.png")
        aktif2 = temokake(gambar, (15, 118, 110), "slot2 dadi aktif")
        cek("aktif pindhah menyang slot2 sakwise klik",
            aktif2[1] > aktif[3], (aktif, aktif2))
        lawas = kothak_baris_pisanan(
            gambar, (31, 41, 55),
            (0, tengah_k[3] + 1, gambar.width, aktif2[1]))
        cek("slot1 bali ora aktif ketemu",
            lawas[2] > lawas[0] + 200, lawas)
        cek("busak_kelas mbusak rupa aktif slot1",
            lawas[1] < aktif2[1], (lawas, aktif2))
    finally:
        p.pateni()

def main():
    PREFIX.parent.mkdir(parents=True, exist_ok=True)
    layar = Layar()
    try:
        with tempfile.TemporaryDirectory(prefix="jowo-gui-windows-editor-") as t:
            td = Path(t)
            oyod = gawe_oyod(td)
            uji_api(layar, td, oyod)
            pateni_wineserver()
            uji_gedhe(layar, td)
            pateni_wineserver()
            uji_interaksi(layar, td, oyod)
            pateni_wineserver()
            uji_slot_css(layar, td)
            pateni_wineserver()
            kompile_windows(td, ROOT / "uji/fixtures/contoh-lama/gui_jowo/utama.jowo",
                            td / "gui-jowo-windows")
            # Source editor sing padha (dudu fork): cross-compile
            # banjur dibukak tenan ing Wine nganti judhul-e katon.
            editor = kompile_windows(
                td, ROOT / "ide-jowo/inti.jowo",
                td / "editor-jowo-windows")
            proses = Proses(layar, editor, td)
            try:
                pungkasan = time.time() + 25
                katon = False
                while time.time() < pungkasan and proses.p.poll() is None:
                    if any(j.endswith("Jowo IDE")
                           for _, j in layar.jendela()):
                        katon = True
                        break
                    time.sleep(0.3)
                time.sleep(1.0)
                cek("source editor sing padha mbukak ing Wine",
                    katon and proses.p.poll() is None,
                    (layar.jendela(), proses.weton))
                # Screenshot editor tenan: border/border-radius
                # opt-in CSS editor (ed-cilik/ed-ikon) ora oleh
                # ngrusak tata letak utawa nggawe tombol ilang.
                potret_editor = Path(os.environ.get(
                    "JOWO_EDITOR_WINE_SCREENSHOT",
                    td / "editor-jowo-wine.png"))
                gambar_editor = potret(layar, potret_editor)
                print(f"screenshot editor Wine: {potret_editor}")
                cek("screenshot editor Wine kasimpen",
                    potret_editor.is_file()
                    and potret_editor.stat().st_size > 5000
                    and gambar_editor.width >= 800,
                    potret_editor)
            finally:
                proses.pateni()
    finally:
        pateni_wineserver()
        layar.tutup()
    print(f"gui_windows_editor: {dhasar.CACAH} pamriksa lulus "
          "(cross-compile + Wine/Xvfb, dudu PC Windows/Winlator)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
