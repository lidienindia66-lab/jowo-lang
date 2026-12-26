#!/usr/bin/env python3
"""Uji GUI lengkap v0.24.0 (GTK3/Cairo, tanpa WebKit).

Pakai: python3 uji/gui_lengkap_e2e.py [jalur-jowo] [--screenshot JALUR.png]

Sing dibuktekake ing Xvfb kanthi input XTEST SUNGGUHAN, dudu mung
nimbali API: wit berkas diklik/dibukak nganggo papan ketik lan
diaktifake, menu konteks klik tengen ing baris sing diklik, tab
dinamis diklik lan ditutup nganggo tombol x-ne, pamisah paned
diseret, kothak tabel diowahi ing panggone lan diketik, slider/
saklar/kalender/tombol warna/popover diklik, kanvas digambar
nganggo seretan mouse (bukti piksel), berkas diseret saka program
GTK LIYA menyang jendela Jowo, clipboard antar proses,
saringan ekstensi dialog (bukti piksel dhaptar berkas), animasi
luntur, timer saben, proses latar sing ora ngalangi jendela, conto
galeri GUI, penolakan jinising, lan shim pandeleng.

Widget ketemu saka warna CSS sing unik ing screenshot utawa geometri
jendela X11, dudu koordinat sing ditebak. Layar Xvfb + XTEST dienggo
bareng saka gui_native_e2e.py. Tanpa Xvfb, GTK3, ffmpeg, utawa PIL
rangkaian iki DILEWATI cetha.

Notifikasi desktop lan tray ora diuji amarga pancen ora digawe: ora
ana daemon notifikasi/tray ing Xvfb utawa proot HP (pustaka/gui/asli.jowo).
"""
import ctypes
import os
import select
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gui_native_e2e as dhasar  # noqa: E402

ROOT, cek, kompile, tulis = dhasar.ROOT, dhasar.cek, dhasar.kompile, dhasar.tulis
RETURN, ESC, CTRL = dhasar.RETURN, dhasar.ESC, dhasar.CTRL
NENGEN, MUDHUN, NGIWA = 0xFF53, 0xFF54, 0xFF51


# ---------- Input XTEST tambahan ----------
def gerak(layar, x, y, ngenteni=0.05):
    layar.fake(6, 0, int(x), int(y))
    time.sleep(ngenteni)


def klik_tengen(layar, x, y):
    gerak(layar, x, y, 0.15)
    layar.fake(4, 3, int(x), int(y)); time.sleep(0.08)
    layar.fake(5, 3, int(x), int(y)); time.sleep(0.45)


def klik_pindho(layar, x, y):
    gerak(layar, x, y, 0.15)
    for _ in range(2):
        layar.fake(4, 1, int(x), int(y)); time.sleep(0.05)
        layar.fake(5, 1, int(x), int(y)); time.sleep(0.07)
    time.sleep(0.45)


def seret(layar, x1, y1, x2, y2, langkah=14, ngenteni=0.05):
    gerak(layar, x1, y1, 0.2)
    layar.fake(4, 1, int(x1), int(y1)); time.sleep(0.2)
    for i in range(1, langkah + 1):
        gerak(layar, x1 + (x2 - x1) * i / langkah,
              y1 + (y2 - y1) * i / langkah, ngenteni)
    time.sleep(0.2)
    layar.fake(5, 1, int(x2), int(y2)); time.sleep(0.45)


def geometri(layar, w):
    oyod = ctypes.c_ulong()
    x, y = ctypes.c_int(), ctypes.c_int()
    j, d, b, jeru = (ctypes.c_uint() for _ in range(4))
    dhasar._X.XGetGeometry(ctypes.c_void_p(layar.d), ctypes.c_ulong(w),
                           ctypes.byref(oyod), ctypes.byref(x), ctypes.byref(y),
                           ctypes.byref(j), ctypes.byref(d), ctypes.byref(b),
                           ctypes.byref(jeru))
    return x.value, y.value, j.value, d.value


def jendela_anyar(layar, sadurunge, wates=5):
    """Jendela X11 sing lagi metu (menu/popover/tooltip/dialog)."""
    pungkasan = time.time() + wates
    while time.time() < pungkasan:
        anyar = [w for w, _ in layar.jendela() if w not in sadurunge]
        # Sing katon tenan wae: ukuran-e lumrah.
        anyar = [w for w in anyar if geometri(layar, w)[2] > 20
                 and geometri(layar, w)[3] > 10]
        if anyar:
            return anyar[-1]
        time.sleep(0.15)
    return None


# ---------- Screenshot ----------
def potret(layar, td, jeneng):
    from PIL import Image
    return Image.open(layar.gambar(td / jeneng)).convert("RGB")


def titik_warna(gambar, warna, wates=10, kothak=None):
    x1, y1, x2, y2 = kothak or (0, 0, gambar.width, gambar.height)
    return [(x, y) for y in range(y1, min(y2, gambar.height))
            for x in range(x1, min(x2, gambar.width))
            if all(abs(a - b) <= wates
                   for a, b in zip(gambar.getpixel((x, y)), warna))]


def kothak_saka(titik):
    return (min(x for x, _ in titik), min(y for _, y in titik),
            max(x for x, _ in titik), max(y for _, y in titik))


def temokake(gambar, warna, jeneng, wates=10, kothak=None, paling_sithik=40):
    titik = titik_warna(gambar, warna, wates, kothak)
    cek(f"{jeneng} ketemu ing screenshot", len(titik) >= paling_sithik,
        f"{len(titik)} piksel {warna}")
    return kothak_saka(titik)


def tengah(kothak):
    return (kothak[0] + kothak[2]) // 2, (kothak[1] + kothak[3]) // 2


def gugus(nilai, lowongan=4):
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


def baris_teks(gambar, kothak, padhang=170):
    """Tengah saben baris tulisan padhang ing kothak (wit/tabel peteng)."""
    x1, y1, x2, y2 = kothak
    ys = []
    for y in range(y1, y2):
        n = sum(1 for x in range(x1, x2)
                if min(gambar.getpixel((x, y))) > padhang)
        if n >= 4:
            ys.append(y)
    return [(g[0] + g[-1]) // 2 for g in gugus(ys, 3) if len(g) >= 4]


class Proses:
    """Program GUI sing wetone diwaca baris-baris sajrone isih mlaku."""

    def __init__(self, layar, binari, cwd=None, env=None, argumen=()):
        self.p = subprocess.Popen(
            [str(binari), *argumen], cwd=cwd or ROOT,
            env=layar.env(**(env or {})), stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT)
        self.weton = ""

    def _kuras(self, ngenteni=0.1):
        siap, _, _ = select.select([self.p.stdout], [], [], ngenteni)
        if siap:
            potongan = os.read(self.p.stdout.fileno(), 65536)
            self.weton += potongan.decode(errors="replace")

    def tunggu(self, teks, wates=12):
        pungkasan = time.time() + wates
        while time.time() < pungkasan:
            if teks in self.weton:
                return True
            if self.p.poll() is not None:
                self._kuras(0.2)
                return teks in self.weton
            self._kuras(0.1)
        return teks in self.weton

    def rampung(self, wates=15):
        try:
            sisa, _ = self.p.communicate(timeout=wates)
            self.weton += (sisa or b"").decode(errors="replace")
        except subprocess.TimeoutExpired:
            self.p.kill()
            raise AssertionError(f"program ora rampung:\n{self.weton}")
        return self.p.returncode

    def pateni(self):
        if self.p.poll() is None:
            self.p.terminate()
            try:
                self.p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.p.kill()


def panah_baris(gambar, y):
    """X panah bukak wit: gugus piksel padhang paling kiwa ing baris."""
    xs = [x for yy in range(y - 7, y + 8) for x in range(0, 200)
          if min(gambar.getpixel((x, yy))) > 170]
    g = gugus(xs, 3)
    # Panggon klik panah GTK rada ing kiwane gambar panah-e.
    return max(4, (g[0][0] + g[0][-1]) // 2 - 6) if g else 12


def bukak_baris_wit(layar, td, gambar, y, cacah_sadurunge, jeneng):
    """Klik panah wit nganti barise tambah: klik kapisan ing Xvfb
    tanpa pengatur jendela asring mung kanggo fokus."""
    for _ in range(4):
        layar.klik(panah_baris(gambar, y), y)
        time.sleep(0.4)
        gambar = potret(layar, td, jeneng)
        if len(baris_teks(gambar, (0, 0, 520, 360))) > cacah_sadurunge:
            return gambar
    return gambar


def gawe_oyod(td):
    oyod = td / "proyek"
    (oyod / "src" / "modul").mkdir(parents=True)
    (oyod / "kosong").mkdir()
    (oyod / "src" / "utama.jowo").write_text('nulis "halo"\n')
    (oyod / "src" / "modul" / "aksi.jowo").write_text("# aksi\n")
    (oyod / "cathetan.txt").write_text("cathetan\n")
    (oyod / ".ndhelik").write_text("ndhelik\n")
    return oyod


# ---------- API programatik: wates, penolakan, kahanan ----------
API = '''
nganggo gui

wadah cacah_saben: utuh = 0
wadah cacah_owah: utuh = 0

fungsi oyod() -> tulisan:
    mbalekake sakubeng("OYOD_UJI")

fungsi aksi_kosong():
    cacah_owah = cacah_owah + 1

fungsi arep_tutup():
    nulis "arep tutup saka program:", gui.kaca_arep_tutup()

fungsi timer_saben():
    cacah_saben = cacah_saben + 1

fungsi uji_pungkasan():
    nulis "saben mandheg:", gui.mandheg_saben("timer"), gui.mandheg_saben("timer"), cacah_saben >= 3
    nulis "animasi rampung:", gui.katon("tandha_animasi"), gui.kabeningan("tandha_animasi")
    nulis "animasi mlebu:", gui.animasi_katon("tandha_animasi", bener, 0), gui.katon("tandha_animasi")
    gui.tutup()

fungsi uji_tengah():
    iki k = gui.kabeningan("tandha_animasi")
    nulis "animasi tengah samar:", k > 0.0 lan k < 1.0
    gui.sawise(500, uji_pungkasan)

fungsi uji():
    nulis "wit kapilih awale:[" + gui.dalan_wit_kapilih("wit") + "]"
    nulis "wit pilih jero:", gui.pilih_wit("wit", oyod() + "/src/modul/aksi.jowo"), gui.dalan_wit_kapilih("wit")
    nulis "wit kabukak:", gui.simpul_wit_kabukak("wit", oyod() + "/src"), gui.simpul_wit_kabukak("wit", oyod() + "/src/modul")
    nulis "wit tutup:", gui.tutup_simpul_wit("wit", oyod() + "/src"), gui.simpul_wit_kabukak("wit", oyod() + "/src")
    nulis "wit bukak:", gui.bukak_simpul_wit("wit", oyod() + "/src"), gui.simpul_wit_kabukak("wit", oyod() + "/src"), gui.bukak_simpul_wit("wit", oyod() + "/kosong")
    nulis "wit ala:", gui.pilih_wit("wit", oyod() + "/.ndhelik"), gui.pilih_wit("wit", "/etc"), gui.pilih_wit("wit", oyod() + "/ora-ana"), gui.bukak_simpul_wit("wit", oyod() + "/cathetan.txt"), gui.atur_oyod_wit("wit", oyod() + "/ora-ana")
    nulis_berkas(oyod() + "/anyar.txt", "anyar")
    nulis "wit anyarake:", gui.anyarake_wit("wit"), gui.pilih_wit("wit", oyod() + "/anyar.txt"), gui.dalan_wit_kapilih("wit")
    nulis "tab awale:", gui.cacah_tab("tab"), gui.kaca_tab_aktif("tab"), gui.nomer_kaca_tab("kaca_b")
    nulis "tab reged:", gui.atur_reged_tab("kaca_b", bener), gui.reged_tab("kaca_b"), gui.tandha_tab("kaca_b")
    nulis "tab judhul:", gui.atur_tandha_tab("kaca_b", "loro.jowo"), gui.tandha_tab("kaca_b"), gui.reged_tab("kaca_b"), gui.atur_tandha_tab("kaca_b", "")
    nulis "tab pilih:", gui.pilih_kaca_tab("kaca_b"), gui.kaca_tab_aktif("tab"), gui.tab_aktif("tab")
    nulis "tab tutup:", gui.tutup_kaca_tab("kaca_a"), gui.cacah_tab("tab"), gui.nomer_kaca_tab("kaca_b"), "[" + gui.isine("papan_a") + "]", gui.katon("papan_a")
    nulis "tab id dienggo maneh:", gui.kaca_tab_bisa_tutup("tab", "kaca_a", "anyar.jowo", arep_tutup), gui.papan_kode("kaca_a", "papan_a", "isi anyar"), gui.isine("papan_a"), gui.cacah_tab("tab")
    nulis "tab ala:", gui.tutup_kaca_tab("wit"), gui.nomer_kaca_tab("wit"), gui.pilih_kaca_tab("ora-ana")
    nulis "paned:", gui.atur_panggonan_paned("paned", 190), gui.panggonan_paned("paned") >= 150, gui.panggonan_paned("wit")
    nulis "tabel owah program:", gui.atur_kothak_tabel("tabel", 0, 1, "99"), gui.kothak_tabel("tabel", 0, 1), gui.atur_kothak_tabel("tabel", 9, 0, "x"), gui.atur_kothak_tabel("tabel", 0, 9, "x"), gui.baris_kothak_owah("tabel")
    gui.atur_angka("slider", 999)
    nulis "slider dijepit:", gui.isine_angka("slider")
    nulis "saklar:", gui.saklar_urip("saklar"), gui.atur_saklar("saklar", bener), gui.saklar_urip("saklar")
    nulis "kalender:", gui.atur_kalender("kalender", 2024, 2, 29), gui.tanggal_kalender("kalender"), gui.atur_kalender("kalender", 2026, 2, 29), gui.atur_kalender("kalender", 2026, 13, 1), gui.tanggal_kalender("kalender")
    nulis "warna:", gui.warna_kapilih("warna"), gui.atur_warna("warna", "#0A80Ff"), gui.warna_kapilih("warna"), gui.atur_warna("warna", "biru"), gui.atur_warna("warna", "#12345")
    nulis "tooltip:", gui.atur_tooltip("slider", "Geser aku"), gui.tooltip("slider"), gui.atur_tooltip("slider", ""), "[" + gui.tooltip("slider") + "]"
    nulis "clipboard dhewe:", gui.salin_clipboard("halo clipboard"), gui.isi_clipboard()
    nulis "saringan ala:[" + gui.dialog_bukak_berkas_saringan("utama", "x", [".jowo"]) + "][" + gui.dialog_bukak_berkas_saringan("utama", "x", []) + "][" + gui.dialog_simpen_berkas_saringan("utama", "x", "a", ["ja wa"]) + "]"
    nulis "kanvas ala:", gui.garis_kanvas("kanvas", 0, 0, 999999, 1), gui.kothak_kanvas("kanvas", 0, 0, 0, 10, bener), gui.bunder_kanvas("kanvas", 5, 5, -1, bener), gui.tulisan_kanvas("kanvas", 0, 0, "", 12), gui.atur_warna_kanvas("kanvas", "abang"), gui.atur_kandel_kanvas("kanvas", 0), gui.mouse_kanvas_x("wit")
    nulis "kanvas:", gui.atur_warna_kanvas("kanvas", "#11223344"), gui.latar_kanvas("kanvas", "#ffffff"), gui.latar_kanvas("kanvas", ""), gui.kosongake_kanvas("kanvas"), "[" + gui.kadadeyan_mouse_kanvas("kanvas") + "]", gui.mouse_kanvas_kapencet("kanvas")
    nulis "saben:", gui.saben("timer", 50, timer_saben), gui.saben("timer", 50, timer_saben), gui.saben("ala", 1, timer_saben)
    nulis "animasi wiwit:", gui.animasi_katon("tandha_animasi", salah, 600), gui.animasi_katon("utama", salah, 100), gui.kabeningan("ora-ana")
    gui.sawise(180, uji_tengah)

gui.gaya("peteng")
gui.jendela("utama", "ApiUji", 920, 660)
nulis "wit ala oyod:", gui.wit_berkas("utama", "wit_ala", "/ora-ana-babar-blas"), gui.wit_berkas("utama", "wit_ala2", oyod() + "/cathetan.txt")
gui.paned("utama", "paned", "mendatar")
nulis "paned ala:", gui.paned("utama", "paned_ala", "miring"), gui.bageyan_paned("paned", "kiwa", 1), gui.bageyan_paned("paned", "kiwa2", 1), gui.bageyan_paned("paned", "tengen", 2), gui.bageyan_paned("paned", "telu", 3)
gui.gulung("kiwa", "gulung_wit")
nulis "wit:", gui.wit_berkas("gulung_wit", "wit", oyod()), gui.nalika_aktif_wit("wit", aksi_kosong), gui.nalika_aktif_wit("wit", aksi_kosong), gui.nalika_owah("wit", aksi_kosong)
gui.tab("tengen", "tab")
gui.kaca_tab_bisa_tutup("tab", "kaca_a", "siji.jowo", arep_tutup)
gui.papan_kode("kaca_a", "papan_a", "isi siji")
gui.kaca_tab_bisa_tutup("tab", "kaca_b", "loro", arep_tutup)
gui.papan_kode("kaca_b", "papan_b", "isi loro")
gui.grid("utama", "grid")
nulis "grid:", gui.kothak_grid("grid", "g00", 0, 0, 2, 1), gui.kothak_grid("grid", "g_tumpuk", 1, 0, 1, 1), gui.kothak_grid("grid", "g20", 2, 0, 1, 1), gui.kothak_grid("grid", "g_ala", 63, 0, 2, 1), gui.kothak_grid("grid", "g_ala2", 0, 1, 0, 1), gui.atur_grid_ajeg("grid", bener), gui.atur_jarak("grid", 6)
gui.tabel("g00", "tabel", ["Jeneng", "Stok"])
gui.nambah_baris_tabel("tabel", ["Kopi", "12"])
nulis "tabel bisa diowahi:", gui.atur_tabel_bisa_diowahi("tabel", bener), gui.nalika_kothak_tabel_owah("tabel", aksi_kosong), gui.nalika_kothak_tabel_owah("tabel", aksi_kosong)
gui.slider("g20", "slider", 0, 100, 25)
gui.saklar("g20", "saklar", salah)
gui.kalender("g20", "kalender")
gui.pilihan_warna("g20", "warna", "#3366cc")
nulis "widget ala:", gui.slider("g20", "slider_ala", 10, 1, 5), gui.pilihan_warna("g20", "warna_ala", "#123")
gui.kanvas("utama", "kanvas")
gui.tandha("utama", "tandha_animasi", "Animasi")
gui.tombol("utama", "tombol", "Tombol", aksi_kosong)
nulis "konteks popover:", gui.menu_konteks("wit", "konteks"), gui.menu_konteks("wit", "konteks2"), gui.menu_tumindak("konteks", "konteks_bukak", "Bukak", aksi_kosong), gui.pamisah_menu("konteks"), gui.popover("tombol", "popover"), gui.tandha("popover", "isi_popover", "Halo"), gui.atur_katon("popover", bener)
nulis "seret kosong:", dawa(gui.berkas_diseret()), gui.nalika_berkas_diseret("utama", aksi_kosong)
gui.sawise(450, uji)
nulis "mlaku:", gui.mlaku()
'''


def uji_api(layar, td, oyod):
    binari = kompile(tulis(td, "api.jowo", API), td / "api")
    r = dhasar.jalan_layar(layar, binari, env={"OYOD_UJI": str(oyod)}, timeout=30)
    cek("api metu dhewe", r.returncode == 0, r.stdout + r.stderr)
    dikarepake = [
        "wit ala oyod: false false",
        "paned ala: false true false true false",
        "wit: true true false true",
        "grid: true false true false false true true",
        "tabel bisa diowahi: true true false",
        "widget ala: false false",
        "konteks popover: true false true true true true false",
        "seret kosong: 0 true",
        f"wit kapilih awale:[{oyod}]",
        f"wit pilih jero: true {oyod}/src/modul/aksi.jowo",
        "wit kabukak: true true",
        "wit tutup: true false",
        "wit bukak: true true true",
        "wit ala: false false false false false",
        f"wit anyarake: true true {oyod}/anyar.txt",
        "tab awale: 2 kaca_a 1",
        "tab reged: true true loro",
        "tab judhul: true loro.jowo true false",
        "tab pilih: true kaca_b 1",
        "tab tutup: true 1 0 [] false",
        "tab id dienggo maneh: true true isi anyar 2",
        "tab ala: false -1 false",
        "paned: true true -1",
        "tabel owah program: true 99 false false -1",
        "slider dijepit: 100",
        "saklar: false true true",
        "kalender: true 2024-02-29 false false 2024-02-29",
        "warna: #3366cc true #0a80ff false false",
        "tooltip: true Geser aku true []",
        "clipboard dhewe: true halo clipboard",
        "saringan ala:[][][]",
        "kanvas ala: false false false false false false -1",
        "kanvas: true true true true [] false",
        "saben: true false false",
        "animasi wiwit: true false -1",
        "animasi tengah samar: true",
        "saben mandheg: true false true",
        "animasi rampung: false 1",
        "animasi mlebu: true true",
        "mlaku: true",
    ]
    for baris in dikarepake:
        cek(f"api: {baris[:52]}", baris in r.stdout, r.stdout + r.stderr)


# ---------- Klik sungguhan: wit + menu konteks ----------
WIT = '''
nganggo gui

fungsi kapilih():
    nulis "kapilih:", gui.dalan_wit_kapilih("wit")

fungsi aktif():
    nulis "aktif:", gui.dalan_wit_kapilih("wit")

fungsi konteks_bukak():
    nulis "konteks bukak:", gui.dalan_wit_kapilih("wit")

fungsi konteks_anyarake():
    nulis "konteks anyarake"

gui.jendela("utama", "WitUji", 520, 420)
gui.atur_pinggir("utama", 0)
gui.atur_jarak("utama", 0)
gui.gaya_css("treeview.jowo-wit{background:#182030;color:#ffffff;font-size:18px;} treeview.jowo-wit:selected{background:#7a3cff;color:#ffffff;}")
gui.gulung("utama", "gulung")
gui.wit_berkas("gulung", "wit", sakubeng("OYOD_UJI"))
gui.nalika_owah("wit", kapilih)
gui.nalika_aktif_wit("wit", aktif)
gui.menu_konteks("wit", "konteks")
gui.menu_tumindak("konteks", "k_bukak", "Bukak berkas iki", konteks_bukak)
gui.menu_tumindak("konteks", "k_anyarake", "Anyarake", konteks_anyarake)
nulis "mlaku:", gui.mlaku()
'''


def uji_wit_klik(layar, td, oyod):
    binari = kompile(tulis(td, "wit.jowo", WIT), td / "wit")
    p = Proses(layar, binari, env={"OYOD_UJI": str(oyod)})
    try:
        cek("wit jendela katon", layar.fokus("WitUji") is not None)
        time.sleep(0.7)
        gambar = potret(layar, td, "wit1.png")
        # Baris: proyek, kosong, src, anyar.txt/cathetan.txt (wadhah
        # dhisik). Baris katelu iku src.
        baris = baris_teks(gambar, (0, 0, 520, 300))
        cek("wit baris katon", len(baris) >= 4, baris)
        layar.klik(180, baris[2])
        cek("wit klik src kapilih", p.tunggu(f"kapilih: {oyod}/src\n"), p.weton)
        gambar = bukak_baris_wit(layar, td, gambar, baris[2], len(baris), "wit1b.png")
        layar.tombol(MUDHUN); time.sleep(0.3)
        cek("wit mudhun menyang modul",
            p.tunggu(f"kapilih: {oyod}/src/modul\n"), p.weton)
        baris = baris_teks(gambar, (0, 0, 520, 360))
        gambar = bukak_baris_wit(layar, td, gambar, baris[3], len(baris), "wit1c.png")
        layar.tombol(MUDHUN); time.sleep(0.3)
        cek("wit mudhun menyang aksi.jowo",
            p.tunggu(f"kapilih: {oyod}/src/modul/aksi.jowo\n"), p.weton)
        layar.tombol(RETURN); time.sleep(0.4)
        cek("wit Enter ngaktifake berkas",
            p.tunggu(f"aktif: {oyod}/src/modul/aksi.jowo"), p.weton)
        # Klik tengen ing baris liya (cathetan/anyar ing ngisor):
        # pilihan kudu pindhah dhisik, menu konteks nggarap baris kuwi.
        gambar = potret(layar, td, "wit2.png")
        baris = baris_teks(gambar, (0, 0, 520, 340))
        cek("wit baris sakwise dibukak", len(baris) >= 6, baris)
        sadurunge = {w for w, _ in layar.jendela()}
        klik_tengen(layar, 180, baris[-1])
        menu = jendela_anyar(layar, sadurunge)
        cek("menu konteks metu saka klik tengen", menu is not None,
            layar.jendela())
        x, y, j, d = geometri(layar, menu)
        layar.klik(x + j // 2, y + max(10, d // 4))
        # Baris pungkasan iku berkas pungkasan urutan jeneng.
        cek("menu konteks nggarap baris sing diklik tengen",
            p.tunggu("konteks bukak: " + str(oyod) + "/")
            and "aksi.jowo" not in p.weton.split("konteks bukak:")[-1],
            p.weton)
    finally:
        p.pateni()


# ---------- Klik sungguhan: tab dinamis ----------
TAB = '''
nganggo gui

fungsi arep_tutup():
    iki id = gui.kaca_arep_tutup()
    nulis "arep tutup:", id
    nulis "ditutup:", gui.tutup_kaca_tab(salinan(id)), gui.cacah_tab("tab"), gui.kaca_tab_aktif("tab")

fungsi tab_owah():
    nulis "tab aktif:", gui.kaca_tab_aktif("tab")

gui.gaya("peteng")
gui.jendela("utama", "TabUji", 640, 380)
gui.gaya_css("button.jowo-tab-tutup{background-image:none;background-color:#e01010;color:#ffffff;padding:2px 8px;}")
gui.tab("utama", "tab")
gui.kaca_tab_bisa_tutup("tab", "kaca_a", "siji.jowo", arep_tutup)
gui.papan_kode("kaca_a", "papan_a", "isi siji")
gui.kaca_tab_bisa_tutup("tab", "kaca_b", "loro.jowo", arep_tutup)
gui.papan_kode("kaca_b", "papan_b", "isi loro")
gui.atur_reged_tab("kaca_b", bener)
gui.nalika_owah("tab", tab_owah)
nulis "mlaku:", gui.mlaku()
'''


def uji_tab_klik(layar, td):
    binari = kompile(tulis(td, "tab.jowo", TAB), td / "tab")
    p = Proses(layar, binari)
    try:
        cek("tab jendela katon", layar.fokus("TabUji") is not None)
        time.sleep(0.7)
        gambar = potret(layar, td, "tab1.png")
        abang = titik_warna(gambar, (224, 16, 16), 12, (0, 0, 640, 160))
        cek("tombol tutup tab loro katon", len(abang) > 100, len(abang))
        gugus_x = gugus([x for x, _ in abang], 8)
        cek("tombol tutup kapisah loro", len(gugus_x) >= 2, gugus_x)
        y = (min(y for _, y in abang) + max(y for _, y in abang)) // 2
        # Klik tandha tab kapindho (ing kiwane tombol x-ne).
        layar.klik(gugus_x[1][0] - 45, y)
        cek("tab kapindho diklik aktif", p.tunggu("tab aktif: kaca_b"), p.weton)
        gambar = potret(layar, td, "tab2.png")
        abang = titik_warna(gambar, (224, 16, 16), 12, (0, 0, 640, 160))
        gugus_x = gugus([x for x, _ in abang], 8)
        y = (min(y for _, y in abang) + max(y for _, y in abang)) // 2
        layar.klik((gugus_x[1][0] + gugus_x[1][-1]) // 2, y)
        cek("tombol x njaluk nutup kaca sing bener",
            p.tunggu("arep tutup: kaca_b"), p.weton)
        cek("kaca ditutup callback, bali menyang kaca_a",
            p.tunggu("ditutup: true 1 kaca_a"), p.weton)
    finally:
        p.pateni()


# ---------- Klik sungguhan: grid, paned, slider, saklar, popover ----------
WIDGET = '''
nganggo gui

fungsi slider_owah():
    nulis "slider:", gui.isine_angka("slider")

fungsi saklar_owah():
    nulis "saklar:", gui.saklar_urip("saklar")

fungsi bukak_popover():
    nulis "popover:", gui.tampilake_popover("popover")

fungsi isi_popover_aksi():
    nulis "isi popover diklik"
    gui.tutup_popover("popover")

fungsi lapor_paned():
    nulis "paned saiki:", gui.panggonan_paned("paned")

gui.jendela("utama", "WidgetUji", 780, 560)
gui.atur_pinggir("utama", 0)
gui.atur_jarak("utama", 0)
gui.gaya_css("box.kiwa{background-color:#204060;} box.tengen{background-color:#406020;} paned.jowo-paned > separator{background-color:#ff00ff;min-width:10px;} box.ga{background-color:#c03028;} box.gb{background-color:#28c060;} box.gc{background-color:#2860c0;} button.pop{background-image:none;background-color:#e08010;color:#ffffff;} button.njero{background-image:none;background-color:#10c8c8;color:#000000;} button.lapor{background-image:none;background-color:#8040e0;color:#ffffff;} scale.jowo-slider trough{background-color:#304050;min-height:10px;} scale.jowo-slider trough highlight{background-color:#304050;} switch.jowo-saklar{background-color:#585858;}")
gui.paned("utama", "paned", "mendatar")
gui.atur_ukuran("paned", -1, 150)
gui.atur_ngembang("paned", salah)
gui.bageyan_paned("paned", "kiwa", 1)
gui.atur_kelas("kiwa", "kiwa")
gui.tandha("kiwa", "t_kiwa", "Kiwa")
gui.bageyan_paned("paned", "tengen", 2)
gui.atur_kelas("tengen", "tengen")
gui.tandha("tengen", "t_tengen", "Tengen")
gui.atur_panggonan_paned("paned", 220)
gui.grid("utama", "grid")
gui.atur_ukuran("grid", -1, 110)
gui.atur_grid_ajeg("grid", bener)
gui.kothak_grid("grid", "ga", 0, 0, 2, 1)
gui.atur_kelas("ga", "ga")
gui.kothak_grid("grid", "gb", 2, 0, 1, 1)
gui.atur_kelas("gb", "gb")
gui.kothak_grid("grid", "gc", 0, 1, 1, 1)
gui.atur_kelas("gc", "gc")
gui.kolom("utama", "ngisor")
gui.atur_pinggir("ngisor", 14)
gui.slider("ngisor", "slider", 0, 100, 10)
gui.nalika_owah("slider", slider_owah)
gui.saklar("ngisor", "saklar", salah)
gui.nalika_owah("saklar", saklar_owah)
gui.tombol("ngisor", "tombol_pop", "Bukak popover", bukak_popover)
gui.atur_kelas("tombol_pop", "pop")
gui.atur_tooltip("tombol_pop", "Iki tooltip uji")
gui.popover("tombol_pop", "popover")
gui.tombol("popover", "njero", "Ing njero popover", isi_popover_aksi)
gui.atur_kelas("njero", "njero")
gui.tombol("ngisor", "lapor", "Lapor paned", lapor_paned)
gui.atur_kelas("lapor", "lapor")
nulis "mlaku:", gui.mlaku()
'''


def uji_widget_klik(layar, td):
    binari = kompile(tulis(td, "widget2.jowo", WIDGET), td / "widget2")
    p = Proses(layar, binari)
    try:
        cek("widget jendela katon", layar.fokus("WidgetUji") is not None)
        time.sleep(0.8)
        gambar = potret(layar, td, "widget1.png")
        # Grid: ga jembar rong kothak ing kiwa, gb ing tengene,
        # gc ing ngisore ga. Dibuktekake saka piksel, dudu API.
        ga = temokake(gambar, (192, 48, 40), "kothak grid ga")
        gb = temokake(gambar, (40, 192, 96), "kothak grid gb")
        gc = temokake(gambar, (40, 96, 192), "kothak grid gc")
        cek("grid gb ing tengene ga", gb[0] > ga[2], (ga, gb))
        cek("grid gc ing ngisore ga", gc[1] > ga[3], (ga, gc))
        cek("grid span ga luwih jembar tinimbang gb",
            ga[2] - ga[0] > (gb[2] - gb[0]) * 1.4, (ga, gb))
        # Paned: seret pamisah magenta menyang tengen.
        pamisah = temokake(gambar, (255, 0, 255), "pamisah paned", wates=30)
        x, y = tengah(pamisah)
        seret(layar, x, y, x + 130, y)
        gambar = potret(layar, td, "widget2.png")
        pamisah2 = temokake(gambar, (255, 0, 255), "pamisah sakwise diseret", wates=30)
        cek("pamisah paned pindhah diseret",
            tengah(pamisah2)[0] > x + 70, (pamisah, pamisah2))
        lapor = temokake(gambar, (128, 64, 224), "tombol lapor")
        layar.klik(*tengah(lapor))
        cek("panggonan paned anyar dilaporake", p.tunggu("paned saiki: 3"), p.weton)
        # Slider: klik cedhak pucuk tengen dalane.
        gambar = potret(layar, td, "widget3.png")
        pop = temokake(gambar, (224, 128, 16), "tombol popover")
        dalan = temokake(gambar, (48, 64, 80), "dalan slider",
                         kothak=(0, 300, 780, pop[1]))
        layar.klik(dalan[2] - 30, (dalan[1] + dalan[3]) // 2)
        time.sleep(0.4)
        p._kuras(0.3)
        nilai = [b for b in p.weton.splitlines() if b.startswith("slider:")]
        cek("slider diklik owah gedhe",
            bool(nilai) and float(nilai[-1].split(":")[1]) > 60, p.weton)
        gambar = potret(layar, td, "widget3b.png")
        saklar = temokake(gambar, (88, 88, 88), "saklar", wates=16,
                          kothak=(0, dalan[3], 300, pop[1]))
        layar.klik(*tengah(saklar))
        cek("saklar diklik urip", p.tunggu("saklar: true"), p.weton)
        # Tooltip: panuding meneng ing tombol.
        sadurunge = {w for w, _ in layar.jendela()}
        gerak(layar, *tengah(pop), ngenteni=0.2)
        tooltip = jendela_anyar(layar, sadurunge, wates=4)
        cek("tooltip metu nalika panuding meneng", tooltip is not None,
            layar.jendela())
        gerak(layar, 760, 540, ngenteni=0.4)
        # Popover: klik tombol, banjur klik tombol ing njerone.
        layar.klik(*tengah(pop))
        cek("popover ditampilake", p.tunggu("popover: true"), p.weton)
        time.sleep(0.6)
        gambar = potret(layar, td, "widget4.png")
        njero = temokake(gambar, (16, 200, 200), "tombol ing njero popover")
        layar.klik(*tengah(njero))
        cek("isi popover diklik tenan", p.tunggu("isi popover diklik"), p.weton)
    finally:
        p.pateni()


# ---------- Klik sungguhan: kalender, warna, edit kothak tabel ----------
KALENDER = '''
nganggo gui

fungsi kalender_owah():
    nulis "tanggal:", gui.tanggal_kalender("kalender")

fungsi warna_owah():
    nulis "warna:", gui.warna_kapilih("warna")

gui.jendela("utama", "KalenderUji", 420, 380)
gui.atur_pinggir("utama", 0)
gui.atur_jarak("utama", 0)
gui.gaya_css("calendar.jowo-kalender{background-color:#203848;color:#ffffff;font-size:16px;}")
gui.kalender("utama", "kalender")
gui.atur_kalender("kalender", 2026, 12, 1)
gui.nalika_owah("kalender", kalender_owah)
gui.pilihan_warna("utama", "warna", "#3366cc")
gui.nalika_owah("warna", warna_owah)
nulis "mlaku:", gui.mlaku()
'''

TABEL_EDIT = '''
nganggo gui

fungsi kothak_owah():
    nulis "kothak owah:", gui.baris_kothak_owah("tabel"), gui.kolom_kothak_owah("tabel"), gui.kothak_tabel("tabel", gui.baris_kothak_owah("tabel"), gui.kolom_kothak_owah("tabel"))

gui.jendela("utama", "TabelEditUji", 560, 300)
gui.atur_pinggir("utama", 0)
gui.atur_jarak("utama", 0)
gui.gaya_css("treeview.jowo-tabel{background:#182030;color:#ffffff;font-size:18px;} treeview.jowo-tabel:selected{background:#7a3cff;color:#ffffff;}")
gui.gulung("utama", "gulung")
gui.tabel("gulung", "tabel", ["Jeneng", "Stok"])
gui.nambah_baris_tabel("tabel", ["Kopi", "12"])
gui.nambah_baris_tabel("tabel", ["Teh", "7"])
gui.atur_tabel_bisa_diowahi("tabel", bener)
gui.nalika_kothak_tabel_owah("tabel", kothak_owah)
nulis "mlaku:", gui.mlaku()
'''


def uji_kalender_warna(layar, td):
    binari = kompile(tulis(td, "kalender.jowo", KALENDER), td / "kalender")
    p = Proses(layar, binari)
    try:
        cek("kalender jendela katon", layar.fokus("KalenderUji") is not None)
        time.sleep(0.8)
        gambar = potret(layar, td, "kalender1.png")
        kal = temokake(gambar, (32, 56, 72), "kalender", wates=14)
        # Klik tengah kothak dina (ing ngisore sirah sasi/dina).
        x = (kal[0] + kal[2]) // 2
        y = kal[1] + (kal[3] - kal[1]) * 2 // 3
        layar.klik(x, y)
        time.sleep(0.4)
        p._kuras(0.3)
        tanggal = [b for b in p.weton.splitlines() if b.startswith("tanggal:")]
        cek("kalender dina diklik owah saka tanggal 1",
            bool(tanggal) and tanggal[-1].startswith("tanggal: 2026-12-")
            and not tanggal[-1].endswith("-01"), p.weton)
        # Tombol warna: klik mbukak dialog pamilih GTK tenan.
        warna = temokake(gambar, (51, 102, 204), "tombol warna", wates=14)
        sadurunge = {w for w, _ in layar.jendela()}
        layar.klik(*tengah(warna))
        dialog = jendela_anyar(layar, sadurunge, wates=6)
        cek("dialog pamilih warna GTK metu", dialog is not None, layar.jendela())
        dhasar._X.XSetInputFocus(ctypes.c_void_p(layar.d),
                                 ctypes.c_ulong(dialog), 0, 0)
        dhasar._X.XFlush(ctypes.c_void_p(layar.d))
        time.sleep(0.4)
        layar.tombol(ESC); time.sleep(0.5)
        cek("dialog warna ditutup, program isih urip", p.p.poll() is None, p.weton)
    finally:
        p.pateni()


def uji_tabel_edit(layar, td):
    binari = kompile(tulis(td, "tabel_edit.jowo", TABEL_EDIT), td / "tabel_edit")
    p = Proses(layar, binari)
    try:
        cek("tabel edit jendela katon", layar.fokus("TabelEditUji") is not None)
        time.sleep(0.8)
        gambar = potret(layar, td, "tabel1.png")
        baris = baris_teks(gambar, (0, 0, 560, 220))
        cek("tabel sirah lan baris katon", len(baris) >= 3, baris)
        # Klik dhisik kanggo fokus/pilihan, banjur klik pindho kothak
        # kapisan lan ketik isi anyar.
        layar.klik(90, baris[1])
        klik_pindho(layar, 90, baris[1])
        time.sleep(0.4)
        layar.tombol(ord("a"), CTRL); time.sleep(0.2)
        layar.ketik("Susu")
        layar.tombol(RETURN); time.sleep(0.5)
        cek("kothak tabel diowahi ing panggone lan callback bener",
            p.tunggu("kothak owah: 0 0 Susu"), p.weton)
    finally:
        p.pateni()


# ---------- Kanvas: wangun lan seretan mouse ----------
KANVAS = '''
nganggo gui

wadah sadurunge_x: utuh = 0
wadah sadurunge_y: utuh = 0
wadah cacah_seret: utuh = 0

fungsi mouse_aksi():
    iki jinising = gui.kadadeyan_mouse_kanvas("kanvas")
    iki x = gui.mouse_kanvas_x("kanvas")
    iki y = gui.mouse_kanvas_y("kanvas")
    yen jinising == "seret":
        gui.atur_warna_kanvas("kanvas", "#e01010")
        gui.atur_kandel_kanvas("kanvas", 5)
        gui.garis_kanvas("kanvas", sadurunge_x, sadurunge_y, x, y)
        cacah_seret = cacah_seret + 1
    yen jinising == "ucul":
        nulis "mouse ucul:", cacah_seret >= 3, gui.mouse_kanvas_kapencet("kanvas")
    sadurunge_x = pecahan_dadi_utuh(x)
    sadurunge_y = pecahan_dadi_utuh(y)

gui.jendela("utama", "KanvasUji", 520, 360)
gui.atur_pinggir("utama", 0)
gui.atur_jarak("utama", 0)
gui.kanvas("utama", "kanvas")
gui.latar_kanvas("kanvas", "#ffffff")
gui.atur_warna_kanvas("kanvas", "#1040c8")
gui.kothak_kanvas("kanvas", 30, 30, 120, 70, bener)
gui.atur_warna_kanvas("kanvas", "#10a050")
gui.bunder_kanvas("kanvas", 240, 65, 38, bener)
gui.atur_warna_kanvas("kanvas", "#202020")
gui.atur_kandel_kanvas("kanvas", 3)
gui.kothak_kanvas("kanvas", 330, 30, 90, 70, salah)
gui.tulisan_kanvas("kanvas", 30, 150, "Kanvas Jowo", 22)
gui.nalika_mouse_kanvas("kanvas", mouse_aksi)
nulis "mlaku:", gui.mlaku()
'''


def uji_kanvas(layar, td):
    binari = kompile(tulis(td, "kanvas.jowo", KANVAS), td / "kanvas")
    p = Proses(layar, binari)
    try:
        cek("kanvas jendela katon", layar.fokus("KanvasUji") is not None)
        time.sleep(0.8)
        gambar = potret(layar, td, "kanvas1.png")
        kothak = temokake(gambar, (16, 64, 200), "kothak kanvas", wates=8)
        cek("kothak kanvas panggon lan ukurane persis",
            abs(kothak[0] - 30) <= 2 and abs(kothak[1] - 30) <= 2
            and abs(kothak[2] - 149) <= 3 and abs(kothak[3] - 99) <= 3, kothak)
        bunder = temokake(gambar, (16, 160, 80), "bunder kanvas", wates=8)
        cek("bunder kanvas ing panggone",
            abs((bunder[0] + bunder[2]) // 2 - 240) <= 3
            and abs((bunder[1] + bunder[3]) // 2 - 65) <= 3, bunder)
        peteng = sum(1 for y in range(115, 165) for x in range(20, 300)
                     if max(gambar.getpixel((x, y))) < 90)
        cek("tulisan kanvas kegambar", peteng > 150, peteng)
        abang_sadurunge = len(titik_warna(gambar, (224, 16, 16), 14))
        seret(layar, 60, 300, 430, 210, langkah=18)
        cek("mouse kanvas kapencet/seret/ucul",
            p.tunggu("mouse ucul: true false"), p.weton)
        gambar = potret(layar, td, "kanvas2.png")
        abang = titik_warna(gambar, (224, 16, 16), 14)
        cek("seretan mouse nggambar garis tenan",
            len(abang) > abang_sadurunge + 700, (abang_sadurunge, len(abang)))
        k = kothak_saka(abang)
        cek("garis seretan nutupi dalan sing diseret",
            k[0] < 90 and k[2] > 400 and k[1] < 240 and k[3] > 280, k)
    finally:
        p.pateni()


# ---------- Seret-culake saka program liya, clipboard antar proses ----------
SERET_SUMBER = '''
# Program GTK3 sumber seretan, ditulis nganggo ctypes ing uji supaya
# seret-culake dibuktekake antar proses tenan (XDND), dudu nimbali
# handler dhewe. Dudu bageyan produk.
import ctypes, sys
gtk = ctypes.CDLL("libgtk-3.so.0")
gobj = ctypes.CDLL("libgobject-2.0.so.0")
for jeneng in ("gtk_window_new", "gtk_event_box_new", "gtk_label_new"):
    getattr(gtk, jeneng).restype = ctypes.c_void_p
class Sasaran(ctypes.Structure):
    _fields_ = [("sasaran", ctypes.c_char_p), ("gendera", ctypes.c_uint),
                ("nomer", ctypes.c_uint)]
gtk.gtk_init(None, None)
jendela = gtk.gtk_window_new(0)
gtk.gtk_window_set_title(ctypes.c_void_p(jendela), b"SumberSeret")
gtk.gtk_window_set_default_size(ctypes.c_void_p(jendela), 220, 140)
gtk.gtk_window_move(ctypes.c_void_p(jendela), 560, 60)
kothak = gtk.gtk_event_box_new()
gtk.gtk_container_add(ctypes.c_void_p(kothak),
                      ctypes.c_void_p(gtk.gtk_label_new(b"SERET BERKAS IKI")))
gtk.gtk_container_add(ctypes.c_void_p(jendela), ctypes.c_void_p(kothak))
sasaran = Sasaran(b"text/uri-list", 0, 0)
# GDK_BUTTON1_MASK 1<<8, GDK_ACTION_COPY 2
gtk.gtk_drag_source_set(ctypes.c_void_p(kothak), 1 << 8,
                        ctypes.byref(sasaran), 1, 2)
uri = (ctypes.c_char_p * 3)(sys.argv[1].encode(), b"https://example.com/x.txt", None)
JINISING = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_void_p,
                            ctypes.c_void_p, ctypes.c_uint, ctypes.c_uint,
                            ctypes.c_void_p)
def wenehi(_w, _k, data, _n, _t, _d):
    gtk.gtk_selection_data_set_uris(ctypes.c_void_p(data), uri)
callback = JINISING(wenehi)
gobj.g_signal_connect_data(ctypes.c_void_p(kothak), b"drag-data-get",
                           callback, None, None, 0)
gtk.gtk_widget_show_all(ctypes.c_void_p(jendela))
print("sumber siyap", flush=True)
gtk.gtk_main()
'''

SERET = '''
nganggo gui

fungsi berkas_teka():
    kanggo dalan ing gui.berkas_diseret():
        nulis "berkas diseret:", dalan
    nulis "cacah diseret:", dawa(gui.berkas_diseret())

gui.jendela("utama", "SeretUji", 460, 300)
gui.tandha("utama", "t", "Culake berkas ing kene")
gui.nalika_berkas_diseret("utama", berkas_teka)
nulis "mlaku:", gui.mlaku()
'''

CLIPBOARD_SUMBER = '''
nganggo gui

fungsi salin():
    nulis "disalin:", gui.salin_clipboard("saka program siji 123")

gui.jendela("utama", "ClipboardSumber", 360, 180)
gui.gaya_css("button.jowo-tombol{background-image:none;background-color:#c82060;color:#ffffff;}")
gui.tombol("utama", "salin", "Salin", salin)
nulis "mlaku:", gui.mlaku()
'''

CLIPBOARD_WACA = '''
nganggo gui

fungsi uji():
    nulis "clipboard diwaca:", gui.isi_clipboard()
    gui.tutup()

gui.jendela("utama", "ClipboardWaca", 300, 140)
gui.tandha("utama", "t", "Maca")
gui.sawise(350, uji)
nulis "mlaku:", gui.mlaku()
'''


def uji_seret_clipboard(layar, td):
    berkas = td / "berkas seret.jowo"
    berkas.write_text('nulis "halo"\n')
    binari = kompile(tulis(td, "seret.jowo", SERET), td / "seret")
    p = Proses(layar, binari)
    sumber = None
    try:
        cek("seret jendela katon", layar.fokus("SeretUji") is not None)
        uri = "file://" + str(berkas).replace(" ", "%20")
        sumber = subprocess.Popen(
            [sys.executable, str(tulis(td, "sumber_seret.py", SERET_SUMBER)), uri],
            env=layar.env(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        cek("program sumber seretan katon",
            layar.fokus("SumberSeret") is not None)
        time.sleep(0.8)
        w = [w for w, j in layar.jendela() if j == "SumberSeret"][-1]
        x, y, j, d = geometri(layar, w)
        # Seret alus: XDND butuh wektu kanggo rembugan antar program.
        seret(layar, x + j // 2, y + d // 2, 220, 150, langkah=24, ngenteni=0.08)
        cek("berkas lokal diseret saka program liya, URI jaringan dibuwang",
            p.tunggu(f"berkas diseret: {berkas}", wates=8)
            and p.tunggu("cacah diseret: 1", wates=4), p.weton)
    finally:
        p.pateni()
        if sumber:
            sumber.terminate()

    sumber_binari = kompile(tulis(td, "clip_sumber.jowo", CLIPBOARD_SUMBER),
                            td / "clip_sumber")
    waca_binari = kompile(tulis(td, "clip_waca.jowo", CLIPBOARD_WACA),
                          td / "clip_waca")
    p = Proses(layar, sumber_binari)
    try:
        cek("clipboard sumber katon", layar.fokus("ClipboardSumber") is not None)
        time.sleep(0.7)
        gambar = potret(layar, td, "clipboard.png")
        tombol = temokake(gambar, (200, 32, 96), "tombol salin")
        layar.klik(*tengah(tombol))
        cek("clipboard disalin nganggo klik", p.tunggu("disalin: true"), p.weton)
        r = dhasar.jalan_layar(layar, waca_binari, timeout=20)
        cek("clipboard diwaca proses liya",
            "clipboard diwaca: saka program siji 123" in r.stdout,
            r.stdout + r.stderr)
    finally:
        p.pateni()


# ---------- Saringan ekstensi dialog ----------
SARINGAN = '''
nganggo gui

fungsi uji():
    nulis "kasaring batal:[" + gui.dialog_bukak_berkas_saringan("utama", "SaringanUji", ["jowo"]) + "]"
    nulis "tanpa saringan batal:[" + gui.dialog_bukak_berkas("utama", "TanpaSaringanUji") + "]"
    nulis "kasaring:[" + gui.dialog_bukak_berkas_saringan("utama", "SaringanUji2", ["jowo"]) + "]"
    gui.tutup()

gui.jendela("utama", "DialogSaringanUji", 400, 200)
gui.tandha("utama", "t", "Siap")
gui.sawise(400, uji)
nulis "mlaku:", gui.mlaku()
'''


def uji_saringan(layar, td):
    omah = td / "omah_saringan"
    omah.mkdir()
    (omah / "siji.jowo").write_text('nulis "halo"\n')
    for i in range(14):
        (omah / f"cathetan-dawa-{i:02d}.txt").write_text("x\n")
    binari = kompile(tulis(td, "saringan.jowo", SARINGAN), td / "saringan")
    p = Proses(layar, binari, cwd=omah, env={"HOME": str(omah)})

    def piksel_teks(gambar, w):
        x, y, j, d = geometri(layar, w)
        return sum(1 for yy in range(y, min(y + d, gambar.height))
                   for xx in range(x, min(x + j, gambar.width))
                   if max(gambar.getpixel((xx, yy))) < 90)

    def menyang_omah(w):
        # Dialog GTK mbukak ing Recent (biru); Home persis ing
        # ngisore ing sisih kiwa.
        time.sleep(0.8)
        gambar = potret(layar, td, "saringan_sidebar.png")
        biru = [(x, y) for y in range(0, 200) for x in range(0, 300)
                if gambar.getpixel((x, y))[2] > 180
                and gambar.getpixel((x, y))[0] < 110]
        k = kothak_saka(biru)
        layar.klik((k[0] + k[2]) // 2, k[3] + (k[3] - k[1]) // 2 + 4)
        time.sleep(1.0)

    try:
        w = layar.fokus("SaringanUji")
        cek("dialog kasaring katon", w is not None)
        menyang_omah(w)
        kasaring = piksel_teks(potret(layar, td, "saringan1.png"), w)
        layar.tombol(ESC); time.sleep(0.5)
        w = layar.fokus("TanpaSaringanUji")
        cek("dialog tanpa saringan katon", w is not None)
        menyang_omah(w)
        wutuh = piksel_teks(potret(layar, td, "saringan2.png"), w)
        # 14 berkas .txt sing jenenge dawa: dhaptar tanpa saringan
        # kudu adoh luwih akeh tulisan peteng tinimbang sing mung
        # nampilake siji .jowo.
        cek("saringan ekstensi ndhelikake berkas liya ing dhaptar",
            wutuh > kasaring + 800, (kasaring, wutuh))
        layar.tombol(ESC); time.sleep(0.5)
        cek("dialog kasaring kapindho katon",
            layar.fokus("SaringanUji2") is not None)
        time.sleep(0.8)
        layar.tombol(ord("l"), CTRL); time.sleep(0.4)
        layar.ketik(str(omah / "siji.jowo")); time.sleep(0.4)
        layar.tombol(RETURN)
        cek("dialog kasaring bali dalan persis",
            p.tunggu(f"kasaring:[{omah / 'siji.jowo'}]", wates=10), p.weton)
        cek("dialog batal tetep kosong",
            "kasaring batal:[]" in p.weton
            and "tanpa saringan batal:[]" in p.weton, p.weton)
    finally:
        p.pateni()


# ---------- Proses latar ----------
LATAR_GUI = '''
nganggo gui
nganggo sistem

wadah gaweyan: utuh = 0
wadah diklik: utuh = 0
wadah wiwit_katon: bolean = salah

fungsi tombol_aksi():
    diklik = diklik + 1
    nulis "tombol diklik sajrone proses:", diklik, sistem.priksa_latar(gaweyan)

fungsi priksa():
    yen ngandhut(sistem.weton_latar(gaweyan), "wiwit") lan ora wiwit_katon:
        wiwit_katon = bener
        nulis "weton mili sadurunge rampung:", sistem.priksa_latar(gaweyan)
    iki kode = sistem.priksa_latar(gaweyan)
    yen kode != -3:
        gui.mandheg_saben("priksa")
        nulis "proses rampung:", kode, ngandhut(sistem.weton_latar(gaweyan), "rampung"), diklik >= 1
        nulis "busak:", sistem.busak_latar(gaweyan), sistem.priksa_latar(gaweyan)
        gui.tutup()

fungsi wiwit():
    gaweyan = sistem.lakokake_latar(sakubeng("PYTHON_UJI"), ["-c", "import sys,time; print('wiwit',flush=True); time.sleep(6); print('rampung',flush=True)"], "", "", 20, 65536)
    nulis "gaweyan:", gaweyan > 0, sistem.priksa_latar(gaweyan)
    gui.saben("priksa", 80, priksa)

gui.jendela("utama", "LatarUji", 420, 220)
gui.gaya_css("button.jowo-tombol{background-image:none;background-color:#10a060;color:#ffffff;}")
gui.tombol("utama", "tombol", "Pencet sajrone proses", tombol_aksi)
gui.sawise(300, wiwit)
nulis "mlaku:", gui.mlaku()
'''

LATAR = '''
nganggo sistem

fungsi python() -> tulisan:
    mbalekake sakubeng("PYTHON_UJI")

fungsi enteni(id: utuh) -> utuh:
    iki kode = sistem.priksa_latar(id)
    nalika kode == -3:
        turu(0.05)
        kode = sistem.priksa_latar(id)
    mbalekake kode

# Kode weton, stdin, stderr, lan argumen mawa spasi/tandha cangkang.
iki a = sistem.lakokake_latar(python(), ["-c", "import sys; print(sys.argv[1]); print(sys.stdin.read()); print('galat-iki',file=sys.stderr); sys.exit(7)", "a b; $(id)"], "isian-iki", "", 20, 65536)
nulis "a mlaku utawa rampung:", a > 0
nulis "a kode:", enteni(a)
nulis "a weton:", ngandhut(sistem.weton_latar(a), "a b; $(id)"), ngandhut(sistem.weton_latar(a), "isian-iki"), ngandhut(sistem.galat_latar(a), "galat-iki"), sistem.kapotong_latar(a)
nulis "a busak:", sistem.busak_latar(a), sistem.busak_latar(a)
# Wates wektu: sak grombolane, kalebu putune.
iki b = sistem.lakokake_latar(python(), ["-c", "import subprocess,sys,time; subprocess.Popen([sys.executable,'-c',\\"import sys,time; time.sleep(3); open(sys.argv[1],'w').write('urip')\\",sys.argv[1]]); print('urip',flush=True); time.sleep(30)", sakubeng("TANDHA_UJI")], "", "", 1, 65536)
nulis "b busak isih mlaku ditolak:", sistem.busak_latar(b)
nulis "b wates wektu:", enteni(b), ngandhut(sistem.weton_latar(b), "urip")
sistem.busak_latar(b)
# Dipateni pangguna.
iki c = sistem.lakokake_latar(python(), ["-c", "import time; time.sleep(30)"], "", "", 60, 65536)
turu(0.2)
nulis "c dipateni:", sistem.pateni_latar(c), sistem.priksa_latar(c), sistem.pateni_latar(c)
sistem.busak_latar(c)
# Wates bita: sing disimpen diwatesi, anak ora macet ing pipa kebak.
iki d = sistem.lakokake_latar(python(), ["-c", "print('x'*200000)"], "", "", 20, 1024)
nulis "d kode:", enteni(d), dawa(sistem.weton_latar(d)), sistem.kapotong_latar(d)
sistem.busak_latar(d)
nulis "ala:", sistem.lakokake_latar("/ora-ana-babar-blas", [], "", "", 20, 65536), sistem.lakokake_latar(python(), [], "", "/ora-ana", 20, 65536), sistem.lakokake_latar(python(), [], "", "", 0, 65536), sistem.lakokake_latar(python(), [], "", "", 20, 10), sistem.priksa_latar(999)
nulis "sebab ala ana:", dawa(sistem.galat_pungkasan()) > 0
turu(3.5)
nulis "putu melu mati:", ora berkas_ana(sakubeng("TANDHA_UJI"))
'''


def uji_proses_latar(layar, td):
    python = sys.executable
    binari = kompile(tulis(td, "latar_gui.jowo", LATAR_GUI), td / "latar_gui")
    p = Proses(layar, binari, env={"PYTHON_UJI": python})
    try:
        cek("latar jendela katon", layar.fokus("LatarUji") is not None)
        cek("proses latar wiwit tanpa ngalangi",
            p.tunggu("gaweyan: true -3"), p.weton)
        # Proses turu 6 detik (biyen 1,6): screenshot ffmpeg + nggoleki
        # tombol ing VM sing lagi kebak bisa luwih suwe tinimbang 1,6
        # detik, dadi klik tiba sawise jendela tutup — kuwi ngukur beban
        # mesin, dudu UI sing beku. Sing dibuktekake tetep padha: klik
        # ditampa sajrone proses isih mlaku (-3).
        gambar = potret(layar, td, "latar.png")
        tombol = temokake(gambar, (16, 160, 96), "tombol sajrone proses")
        layar.klik(*tengah(tombol))
        cek("jendela isih nampa klik sajrone proses mlaku",
            p.tunggu("tombol diklik sajrone proses: 1 -3", wates=5), p.weton)
        cek("weton proses mili sadurunge rampung",
            p.tunggu("weton mili sadurunge rampung: -3", wates=5), p.weton)
        cek("proses latar rampung lan dibusak",
            p.tunggu("proses rampung: 0 true true", wates=20)
            and p.tunggu("busak: true -1", wates=5), p.weton)
        cek("latar GUI metu dhewe", p.rampung() == 0, p.weton)
    finally:
        p.pateni()

    binari = kompile(tulis(td, "latar.jowo", LATAR), td / "latar")
    wiwit = time.time()
    r = subprocess.run([str(binari)], cwd=td,
                       env=dict(os.environ, PYTHON_UJI=python,
                                TANDHA_UJI=str(td / "putu.txt")),
                       text=True, capture_output=True, timeout=40)
    cek("proses latar tanpa GUI metu", r.returncode == 0, r.stdout + r.stderr)
    # Wates wektu 1 detik + dipateni: kabeh kudu adoh ing ngisore
    # turu 30 detik anake.
    cek("wates wektu lan pateni tenan cepet", time.time() - wiwit < 15,
        time.time() - wiwit)
    for baris in [
        "a mlaku utawa rampung: true", "a kode: 7",
        "a weton: true true true false", "a busak: true false",
        "b busak isih mlaku ditolak: false", "b wates wektu: -2 true",
        "c dipateni: true -4 false", "d kode: 0 1024 true",
        "ala: -1 -1 -1 -1 -1", "sebab ala ana: true",
        "putu melu mati: true",
    ]:
        cek(f"latar: {baris[:44]}", baris in r.stdout, r.stdout + r.stderr)


# ---------- Conto galeri, shim, jinising ----------
def uji_galeri(layar, td, oyod):
    binari = kompile(ROOT / "uji/fixtures/contoh-lama/galeri_gui/utama.jowo", td / "galeri")
    cek("galeri tanpa WebKit ing ldd",
        "webkit" not in subprocess.run(["ldd", str(binari)], text=True,
                                       capture_output=True).stdout.lower())
    p = Proses(layar, binari, cwd=oyod, env={"HOME": str(td)})
    try:
        cek("galeri jendela katon",
            layar.fokus("Galeri GUI Jowo") is not None)
        time.sleep(1.0)
        tujuan = dhasar.SCREENSHOT or td / "galeri-gui.png"
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        gambar = potret(layar, td, "galeri_wutuh.png")
        gambar.crop((0, 0, 880, 580)).save(tujuan)
        cek("screenshot galeri ana isine", tujuan.stat().st_size > 12000,
            tujuan.stat().st_size)
        # Wit, kalender, lan tombol katon bebarengan ing siji jendela.
        cek("galeri wit katon ing kiwa",
            len(titik_warna(gambar, (26, 31, 43), 8, (0, 60, 260, 540))) > 3000)
        cek("galeri isih urip", p.p.poll() is None, p.weton)
        # Klik tab Kanvas (tandha tab katelu), banjur gambar sathithik.
        ungu = titik_warna(gambar, (91, 75, 219), 12, (200, 40, 880, 140))
        cek("galeri tab aktif katon", len(ungu) > 200, len(ungu))
        k = kothak_saka(ungu)
        layar.klik(k[2] + 230, (k[1] + k[3]) // 2)
        time.sleep(0.7)
        gambar = potret(layar, td, "galeri_kanvas.png")
        cek("galeri kanvas katon sakwise tab diklik",
            len(titik_warna(gambar, (18, 165, 148), 14)) > 400
            or len(titik_warna(gambar, (106, 88, 232), 14)) > 400,
            "wangun kanvas ora ketemu")
    finally:
        p.pateni()


def uji_shim_lan_jinising(layar, td):
    # Shim pandeleng isine padha persis: API anyar mlaku ing kana uga,
    # lan sistem/proses kanggo latar.
    shim = tulis(td, "shim.jowo", '''
nganggo pandeleng
nganggo proses

fungsi aksi():
    nulis "shim:", pandeleng.saklar_urip("saklar"), pandeleng.tanggal_kalender("kalender"), pandeleng.kaca_tab_aktif("tab"), proses.priksa_latar(999)
    pandeleng.tutup()

pandeleng.jendela("utama", "ShimUji", 420, 300)
pandeleng.tab("utama", "tab")
pandeleng.kaca_tab_bisa_tutup("tab", "kaca", "Siji", aksi)
pandeleng.saklar("kaca", "saklar", bener)
pandeleng.kalender("kaca", "kalender")
pandeleng.atur_kalender("kalender", 2026, 12, 15)
pandeleng.kanvas("kaca", "kanvas")
pandeleng.sawise(350, aksi)
nulis "mlaku:", pandeleng.mlaku()
''')
    r = dhasar.jalan_layar(layar, kompile(shim, td / "shim"), timeout=20)
    cek("shim pandeleng lan proses API anyar padha",
        "shim: true 2026-12-15 kaca -1" in r.stdout, r.stdout + r.stderr)

    ala = {
        "wit dudu tulisan": 'nganggo gui\ngui.wit_berkas("a", "b", 12)\n',
        "indeks grid pecahan": 'nganggo gui\ngui.kothak_grid("a", "b", 0.5, 0, 1, 1)\n',
        "reged dudu bolean": 'nganggo gui\ngui.atur_reged_tab("a", "ya")\n',
        "saringan dudu dhaptar": 'nganggo gui\nnulis gui.dialog_bukak_berkas_saringan("a", "b", "jowo")\n',
        "saringan dhaptar utuh": 'nganggo gui\nnulis gui.dialog_bukak_berkas_saringan("a", "b", [1])\n',
        "callback seret dudu fungsi": 'nganggo gui\ngui.nalika_berkas_diseret("a", "dudu")\n',
        "kanvas tulisan ing koordinat": 'nganggo gui\ngui.garis_kanvas("a", 0, 0, "x", 1)\n',
        "kalender tulisan": 'nganggo gui\ngui.atur_kalender("a", "2026", 12, 1)\n',
        "saben pecahan": 'nganggo gui\nfungsi a():\n    nulis "a"\ngui.saben("t", 50.5, a)\n',
        "latar wates tulisan": 'nganggo sistem\nnulis sistem.lakokake_latar("x", [], "", "", "20", 1024)\n',
        "priksa latar tulisan": 'nganggo sistem\nnulis sistem.priksa_latar("siji")\n',
        "berkas diseret dudu tulisan": 'nganggo gui\niki x: tulisan = gui.berkas_diseret()\n',
    }
    for jeneng, isi in ala.items():
        sumber = tulis(td, f"ala24_{abs(hash(jeneng)) % 99999}.jowo", isi)
        r = subprocess.run([str(dhasar.JOWO), str(sumber), "-o", str(td / "ala24")],
                           cwd=ROOT, env=dhasar.ENV, text=True, capture_output=True)
        weton = r.stdout + r.stderr
        cek(f"type checker nolak {jeneng}",
            r.returncode != 0 and "rustc" not in weton, weton)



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
    """busak_kelas/tombol_kapencet lan CSS sing padha karo Win32 ing
    GTK: border/border-bottom/border-color/border-radius GTK dhewe,
    text-align diwaca runtime (GTK3 ora duwe properti iku), klik
    XTEST tenan ngowahi slot aktif."""
    binari = kompile(tulis(td, "slot.jowo", SLOT), td / "slot")
    p = Proses(layar, binari, cwd=td)
    try:
        cek("slot GTK siap", p.tunggu("siap potret: slot1 slot1"), p.weton)
        for baris in SLOT_WETON:
            cek(f"slot weton: {baris[:44]}", baris in p.weton, p.weton)
        cek("ora ana peringatan text-align GTK",
            "text-align" not in p.weton, p.weton)
        time.sleep(0.8)
        gambar = potret(layar, td, "slot-css-gtk.png")
        aktif = temokake(gambar, (15, 118, 110), "slot aktif teal CSS")
        temokake(gambar, (245, 158, 11), "border-color aktif + border-bottom total")
        slot2 = kothak_baris_pisanan(
            gambar, (31, 41, 55),
            (0, aktif[3] + 1, gambar.width, gambar.height))
        cek("slot ora aktif latar CSS ketemu",
            slot2[2] > slot2[0] + 200, slot2)
        putih = titik_warna(gambar, (255, 255, 255), 12,
                            (slot2[0], slot2[1] + 6, slot2[2] + 1, slot2[3] - 5))
        cek("text-align left tombol slot2 GTK",
            putih and min(x for x, _ in putih) < slot2[0] + 40
            and max(x for x, _ in putih) < (slot2[0] + slot2[2]) // 2,
            (slot2, putih[:3]))
        total = kothak_baris_pisanan(
            gambar, (17, 24, 39), (0, 0, gambar.width, gambar.height), wates=3)
        cek("tandha total latar CSS ketemu", total[2] > total[0] + 200, total)
        putih_total = titik_warna(gambar, (255, 255, 255), 12,
                                  (total[0], total[1] + 6, total[2] + 1, total[3] - 5))
        cek("text-align right tandha total GTK",
            putih_total and max(x for x, _ in putih_total) > total[2] - 40
            and min(x for x, _ in putih_total) > (total[0] + total[2]) // 2,
            total)
        tengah_k = temokake(gambar, (30, 58, 95), "tandha tengah latar CSS")
        putih_tengah = titik_warna(
            gambar, (255, 255, 255), 12,
            (tengah_k[0], tengah_k[1] + 6, tengah_k[2] + 1, tengah_k[3] - 5))
        cek("text-align center tandha tengah GTK",
            putih_tengah
            and min(x for x, _ in putih_tengah) > tengah_k[0] + 60
            and max(x for x, _ in putih_tengah) < tengah_k[2] - 60,
            tengah_k)
        layar.klik(*tengah(slot2))
        cek("klik XTEST slot2 kacathet tombol_kapencet GTK",
            p.tunggu("slot kapencet: slot2"), p.weton)
        time.sleep(0.8)
        gambar = potret(layar, td, "slot-css-gtk-2.png")
        aktif2 = temokake(gambar, (15, 118, 110), "slot2 dadi aktif GTK")
        cek("aktif pindhah menyang slot2 sakwise klik GTK",
            aktif2[1] > aktif[3], (aktif, aktif2))
        lawas = kothak_baris_pisanan(
            gambar, (31, 41, 55),
            (0, tengah_k[3] + 1, gambar.width, aktif2[1]))
        cek("slot1 bali ora aktif GTK ketemu",
            lawas[2] > lawas[0] + 200, lawas)
        cek("busak_kelas mbusak rupa aktif slot1 GTK",
            lawas[1] < aktif2[1], (lawas, aktif2))
    finally:
        p.pateni()


HALAMAN = '''
nganggo gui

fungsi ganti():
    nulis "ganti kaca:", gui.atur_katon("kaca_siji", salah), gui.atur_katon("kaca_loro", bener)

fungsi siap():
    nulis "kaca siap"

gui.gaya_css("window{background:#101820;} label{color:#ffffff;font-size:16px;} button{background:#0f766e;color:#ffffff;}")
gui.jendela("utama", "KacaUji", 420, 300)
gui.kolom("utama", "kaca_siji")
gui.tandha("kaca_siji", "siji", "Kaca siji katon")
gui.tombol("kaca_siji", "ganti", "Ganti kaca", ganti)
gui.kolom("utama", "kaca_loro")
kanggo i ing 1 nganti 40:
    gui.tandha("kaca_loro", "loro" + dadi_tulisan(i), "Kaca loro baris dawa banget nomer " + dadi_tulisan(i))
nulis "ndhelik kaca loro:", gui.atur_katon("kaca_loro", salah)
gui.sawise(400, siap)
nulis "mlaku:", gui.mlaku()
'''


def uji_kaca_ndhelik(layar, td):
    """Kaca sing didhelikake sadurunge mlaku ora oleh nggedhekake
    jendela wiwitan (show_all lawas: jendela sak isi kabeh kaca),
    lan atur_katon(true) mengko nuduhake isine tenan."""
    binari = kompile(tulis(td, "kaca.jowo", HALAMAN), td / "kaca")
    p = Proses(layar, binari, cwd=td)
    try:
        cek("kaca ndhelik siap", p.tunggu("kaca siap"), p.weton)
        cek("ndhelik kaca loro true",
            "ndhelik kaca loro: true" in p.weton, p.weton)
        time.sleep(0.8)
        gambar = potret(layar, td, "kaca-ndhelik.png")
        latar = titik_warna(gambar, (16, 24, 32), 8)
        cek("latar jendela kaca ketemu", len(latar) > 1000, len(latar))
        dhuwur = max(y for _, y in latar) - min(y for _, y in latar)
        cek("jendela ora melu isi kaca ndhelik",
            dhuwur < 500, dhuwur)
        tombol = temokake(gambar, (15, 118, 110), "tombol ganti kaca")
        layar.klik(*tengah(tombol))
        cek("ganti kaca kacathet",
            p.tunggu("ganti kaca: true true"), p.weton)
        time.sleep(0.8)
        gambar = potret(layar, td, "kaca-loro.png")
        putih = titik_warna(gambar, (255, 255, 255), 12)
        cek("isi kaca loro katon sakwise atur_katon",
            len(putih) > 200
            and max(y for _, y in putih) - min(y for _, y in putih) > 150,
            len(putih))
    finally:
        p.pateni()


def main():
    if not shutil.which("Xvfb") or not shutil.which("ffmpeg"):
        print("LEWATI gui_lengkap: Xvfb utawa ffmpeg ora ana")
        return 0
    try:
        import PIL  # noqa: F401
    except ImportError:
        print("LEWATI gui_lengkap: PIL ora ana")
        return 0
    pustaka = subprocess.run(["ldconfig", "-p"], text=True,
                             capture_output=True).stdout
    if "libgtk-3.so.0" not in pustaka:
        print("LEWATI gui_lengkap: runtime GTK3 libgtk-3.so.0 ora ana")
        return 0
    layar = dhasar.Layar()
    try:
        with tempfile.TemporaryDirectory() as t:
            td = Path(t)
            oyod = gawe_oyod(td)
            uji_api(layar, td, oyod)
            uji_slot_css(layar, td)
            uji_kaca_ndhelik(layar, td)
            uji_wit_klik(layar, td, oyod)
            uji_tab_klik(layar, td)
            uji_widget_klik(layar, td)
            uji_kalender_warna(layar, td)
            uji_tabel_edit(layar, td)
            uji_kanvas(layar, td)
            uji_seret_clipboard(layar, td)
            uji_saringan(layar, td)
            uji_proses_latar(layar, td)
            uji_galeri(layar, td, oyod)
            uji_shim_lan_jinising(layar, td)
    finally:
        layar.tutup()
    print(f"KABEH LULUS ({dhasar.CACAH} pamriksa)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
