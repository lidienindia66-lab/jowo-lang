#!/usr/bin/env python3
"""Uji GUI native pandeleng v0.17.0 (GTK3, tanpa WebKit).

Pakai: python3 uji/gui_native_e2e.py [jalur-jowo] [--screenshot JALUR.png]

Sing dibuktekake ing Xvfb: wadah baris/kolom/gulung bersarang, tabel
(diisi/diwaca/dipilih/dibusak/dikosongake), papan tulisan akeh baris,
pilihan, isian angka, tandha maju, menu, nalika_owah, dialog modal
pesen/takon/bukak/simpen berkas sing dipencet lan diketik SUNGGUHAN
liwat XTEST, conto uji/fixtures/contoh-lama/gui_barang sing diketik lan diklik tombol
Tambah-e, ikon --ikon (_NET_WM_ICON sungguhan), regresi GUI lawas (uji/gui_uji.jowo),
penolakan jinising type checker, lan ldd (program tanpa GUI ora
nautake GTK; program GUI ora nautake WebKit).

Input XTEST ditulis dhewe ing kene (protokol X11 FakeInput liwat
soket + libX11 kanggo dhaptar jendela/keycode) amarga libXtst/xdotool
ora mesthi ana, lan XSendEvent sintetik diabaikake GDK (kabukten).
Tanpa Xvfb utawa GTK3 rangkaian iki DILEWATI karo sebab cetha.
"""
import ctypes
import os
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARGS = sys.argv[1:]
SCREENSHOT = None
if "--screenshot" in ARGS:
    i = ARGS.index("--screenshot")
    SCREENSHOT = Path(ARGS[i + 1]).resolve()
    del ARGS[i:i + 2]
JOWO = Path(ARGS[0] if ARGS else os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or ROOT / "asil/jowo").resolve()
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))
RETURN, ESC, ALT, CTRL, SHIFT = 0xff0d, 0xff1b, 0xffe9, 0xffe3, 0xffe1
CACAH = 0


def cek(nama, syarat, detail=""):
    global CACAH
    if not syarat:
        raise AssertionError(f"{nama}: {detail}")
    CACAH += 1
    print("OK", nama)


def kompile(sumber, keluar):
    r = subprocess.run([str(JOWO), str(sumber), "-o", str(keluar)],
                       cwd=ROOT, env=ENV, text=True, capture_output=True)
    if r.returncode != 0:
        raise AssertionError(f"kompile {sumber} gagal:\n{r.stdout}{r.stderr}")
    return keluar


def tulis(td, jeneng, isi):
    p = td / jeneng
    p.write_text(isi)
    return p


# ---------- Layar Xvfb + input XTEST asli ----------
_X = ctypes.CDLL("libX11.so.6")
_X.XOpenDisplay.restype = ctypes.c_void_p
_X.XDefaultRootWindow.restype = ctypes.c_ulong
_X.XKeysymToKeycode.restype = ctypes.c_ubyte


class Layar:
    def __init__(self, ukuran=(1024, 768)):
        # Ukuran layar Xvfb; gawan 1024x768 persis lawas. Suite sing
        # butuh jendela luwih amba (tuladha screenshot 1180x760 tema
        # Kaca Perak) menehi ukuran dhewe, gambar() ngetutake.
        self.ukuran = ukuran
        for nomer in range(90, 200):
            if not Path(f"/tmp/.X11-unix/X{nomer}").exists():
                break
        self.jeneng = f":{nomer}"
        self.xvfb = subprocess.Popen(
            ["Xvfb", self.jeneng, "-screen", "0",
             f"{ukuran[0]}x{ukuran[1]}x24", "-nocursor"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.7)
        self.d = _X.XOpenDisplay(self.jeneng.encode())
        assert self.d, "Xvfb ora bisa dibukak"
        self.root = _X.XDefaultRootWindow(ctypes.c_void_p(self.d))
        op, ev, er = ctypes.c_int(), ctypes.c_int(), ctypes.c_int()
        assert _X.XQueryExtension(ctypes.c_void_p(self.d), b"XTEST",
                                  ctypes.byref(op), ctypes.byref(ev), ctypes.byref(er))
        self.op = op.value
        self.s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.s.connect(f"/tmp/.X11-unix/X{nomer}")
        self.s.sendall(struct.pack("<BxHHHHH", ord("l"), 11, 0, 0, 0, 0))
        sirah = self._waca(8)
        assert sirah[0] == 1, sirah
        self._waca(struct.unpack("<H", sirah[6:8])[0] * 4)

    def _waca(self, n):
        data = b""
        while len(data) < n:
            potongan = self.s.recv(n - len(data))
            if not potongan:
                raise EOFError("soket X11 tutup")
            data += potongan
        return data

    def env(self, **tambah):
        return dict(ENV, DISPLAY=self.jeneng, **tambah)

    def fake(self, tipe, detail, x=0, y=0):
        # xXTestFakeInputReq (xtestproto.h): 36 bita, minor 2.
        self.s.sendall(struct.pack("<BBHBBHIIIIhhIHBB", self.op, 2, 9, tipe,
                                   detail, 0, 0, self.root, 0, 0, x, y, 0, 0, 0, 0))

    def keycode(self, keysym):
        return _X.XKeysymToKeycode(ctypes.c_void_p(self.d), ctypes.c_ulong(keysym))

    def tombol(self, keysym, *pangowah):
        for k in pangowah:
            self.fake(2, self.keycode(k))
        time.sleep(0.03)
        self.fake(2, self.keycode(keysym))
        time.sleep(0.03)
        self.fake(3, self.keycode(keysym))
        for k in reversed(pangowah):
            self.fake(3, self.keycode(k))
        time.sleep(0.08)

    def ketik(self, teks):
        for c in teks:
            if c.isupper() or c in '~!@#$%^&*()_+{}|:"<>?':
                self.tombol(ord(c), SHIFT)
            else:
                self.tombol(ord(c))

    def klik(self, x, y):
        self.fake(6, 0, int(x), int(y)); time.sleep(0.15)
        self.fake(4, 1, int(x), int(y)); time.sleep(0.08)
        self.fake(5, 1, int(x), int(y)); time.sleep(0.35)

    def jendela(self):
        r, par, anak, n = (ctypes.c_ulong(), ctypes.c_ulong(),
                           ctypes.POINTER(ctypes.c_ulong)(), ctypes.c_uint())
        _X.XQueryTree(ctypes.c_void_p(self.d), ctypes.c_ulong(self.root),
                      ctypes.byref(r), ctypes.byref(par), ctypes.byref(anak),
                      ctypes.byref(n))
        asil = []
        for i in range(n.value):
            jeneng = ctypes.c_char_p()
            _X.XFetchName(ctypes.c_void_p(self.d), ctypes.c_ulong(anak[i]),
                          ctypes.byref(jeneng))
            asil.append((anak[i], jeneng.value.decode() if jeneng.value else ""))
        return asil

    def fokus(self, judhul, wates=10):
        pungkasan = time.time() + wates
        while time.time() < pungkasan:
            cocok = [w for w, j in self.jendela() if j == judhul]
            if cocok:
                _X.XSetInputFocus(ctypes.c_void_p(self.d), ctypes.c_ulong(cocok[-1]), 0, 0)
                _X.XFlush(ctypes.c_void_p(self.d))
                time.sleep(0.3)
                return cocok[-1]
            time.sleep(0.2)
        return None

    def gambar(self, jalur):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "x11grab",
                        "-draw_mouse", "0", "-video_size",
                        f"{self.ukuran[0]}x{self.ukuran[1]}", "-i",
                        self.jeneng, "-frames:v", "1", str(jalur)],
                       check=True, env=self.env())
        return jalur

    def tutup(self):
        self.xvfb.terminate()


def jalan_layar(layar, binari, env=None, timeout=30, cwd=None):
    r = subprocess.run([str(binari)], cwd=cwd or ROOT,
                       env=layar.env(**(env or {})), text=True,
                       capture_output=True, timeout=timeout)
    return r


# ---------- Program uji widget ----------
WIDGET = '''
nganggo pandeleng

wadah cacah_owah: utuh = 0
wadah menu_klik: utuh = 0

fungsi owah_aksi():
    cacah_owah = cacah_owah + 1

fungsi menu_aksi():
    menu_klik = menu_klik + 1

fungsi uji():
    nulis "katon:", pandeleng.katon("utama"), pandeleng.katon("tabel"), pandeleng.katon("cathetan")
    nulis "cacah:", pandeleng.cacah_baris_tabel("tabel"), pandeleng.cacah_baris_tabel("ora-ana")
    nulis "kothak:", pandeleng.kothak_tabel("tabel", 1, 0), pandeleng.kothak_tabel("tabel", 1, 2), "[" + pandeleng.kothak_tabel("tabel", 9, 0) + "]"
    nulis "kapilih awale:", pandeleng.baris_kapilih("tabel")
    nulis "pilih:", pandeleng.pilih_baris("tabel", 2), pandeleng.baris_kapilih("tabel")
    nulis "pilih ala:", pandeleng.pilih_baris("tabel", 99), pandeleng.pilih_baris("tabel", -1)
    nulis "baris ala:", pandeleng.nambah_baris_tabel("tabel", ["siji"]), pandeleng.nambah_baris_tabel("ora-ana", ["a", "b", "c"])
    pandeleng.atur_isi("cathetan", "baris siji\\nbaris loro")
    nulis "papan:", pandeleng.isine("cathetan")
    nulis "pilihan:", pandeleng.isine("kategori"), pandeleng.atur_isi("kategori", "Omben"), pandeleng.isine("kategori"), pandeleng.atur_isi("kategori", "Ora ana")
    pandeleng.atur_angka("stok", 999)
    nulis "angka dijepit:", pandeleng.isine_angka("stok"), pandeleng.isine_angka("rega")
    pandeleng.atur_maju("maju", 1.7)
    nulis "maju dijepit:", pandeleng.majune("maju")
    nulis "menu nutul:", pandeleng.nutul("menu_siji"), menu_klik
    nulis "dialog tanpa jendela:", pandeleng.dialog_takon("ora-ana", "x", "y"), "[" + pandeleng.dialog_bukak_berkas("ora-ana", "x") + "]"
    nulis "busak:", pandeleng.busak_baris_tabel("tabel", 0), pandeleng.cacah_baris_tabel("tabel"), pandeleng.kothak_tabel("tabel", 0, 0)
    nulis "kosong:", pandeleng.kosongake_tabel("tabel"), pandeleng.cacah_baris_tabel("tabel"), pandeleng.baris_kapilih("tabel")
    nulis "owah paling sithik loro:", cacah_owah >= 2
    pandeleng.tutup()

nulis "gaya:", pandeleng.gaya("peteng")
pandeleng.jendela("utama", "UjiNative", 640, 480)
nulis "menu kabeh:", pandeleng.bilah_menu("utama", "bilah"), pandeleng.menu("bilah", "m", "Berkas"), pandeleng.menu_tumindak("m", "menu_siji", "Siji", menu_aksi), pandeleng.pamisah_menu("m"), pandeleng.menu("utama", "ala", "Ala")
pandeleng.baris("utama", "ndhuwur")
pandeleng.kolom("ndhuwur", "kiwa")
pandeleng.isian("kiwa", "jeneng", "")
pandeleng.pilihan("kiwa", "kategori", ["Panganan", "Omben", "Liyane"])
pandeleng.isian_angka("kiwa", "stok", 0, 100, 5)
pandeleng.isian_angka("kiwa", "rega", 0.5, 9.5, 2.5)
nulis "angka ala:", pandeleng.isian_angka("kiwa", "ala1", 10, 1, 5), pandeleng.pilihan("kiwa", "ala2", []), pandeleng.tabel("kiwa", "ala3", [])
pandeleng.kolom("ndhuwur", "tengen")
nulis "ngembang ukuran:", pandeleng.atur_ngembang("tengen", bener), pandeleng.atur_ukuran("tengen", 200, -1), pandeleng.atur_ukuran("tengen", 99999, -1), pandeleng.atur_ngembang("ora-ana", bener)
pandeleng.gulung("tengen", "gulung_tabel")
nulis "tabel:", pandeleng.tabel("gulung_tabel", "tabel", ["Jeneng", "Kategori", "Stok"])
nulis "gulung kapindho ditolak:", pandeleng.tandha("gulung_tabel", "x", "x"), pandeleng.tandha("tabel", "y", "y")
pandeleng.nambah_baris_tabel("tabel", ["Kopi", "Omben", "12"])
pandeleng.nambah_baris_tabel("tabel", ["Teh", "Omben", "7"])
pandeleng.nambah_baris_tabel("tabel", ["Roti", "Panganan", "3"])
pandeleng.gulung("utama", "gulung_cathetan")
pandeleng.papan_tulisan("gulung_cathetan", "cathetan", "awal")
pandeleng.centhang("utama", "centhang", "Centhang", bener)
pandeleng.tandha_maju("utama", "maju")
nulis "nalika owah:", pandeleng.nalika_owah("kategori", owah_aksi), pandeleng.nalika_owah("cathetan", owah_aksi), pandeleng.nalika_owah("tabel", owah_aksi), pandeleng.nalika_owah("centhang", owah_aksi), pandeleng.nalika_owah("maju", owah_aksi)
pandeleng.sawise(400, uji)
nulis "mlaku:", pandeleng.mlaku()
'''

DIALOG = '''
nganggo pandeleng

fungsi uji():
    nulis "pesen:", pandeleng.dialog_pesen("utama", "PesenUji", "Halo saka dialog")
    nulis "takon ya:", pandeleng.dialog_takon("utama", "TakonUji", "Terusake?")
    nulis "takon batal:", pandeleng.dialog_takon("utama", "TakonUji2", "Terusake maneh?")
    nulis "bukak:[" + pandeleng.dialog_bukak_berkas("utama", "BukakUji") + "]"
    nulis "simpen:[" + pandeleng.dialog_simpen_berkas("utama", "SimpenUji", "asil.txt") + "]"
    pandeleng.tutup()

pandeleng.jendela("utama", "DialogUji", 400, 200)
pandeleng.tandha("utama", "t", "Siap")
pandeleng.sawise(400, uji)
nulis "mlaku:", pandeleng.mlaku()
'''


def uji_widget(layar, td):
    binari = kompile(tulis(td, "widget.jowo", WIDGET), td / "widget")
    r = jalan_layar(layar, binari)
    cek("widget metu dhewe", r.returncode == 0, r.stdout + r.stderr)
    dikarepake = [
        "gaya: true", "menu kabeh: true true true true false",
        "angka ala: false false false",
        "ngembang ukuran: true true false false", "tabel: true",
        "gulung kapindho ditolak: false false",
        "nalika owah: true true true true false",
        "katon: true true true", "cacah: 3 -1", "kothak: Teh 7 []",
        "kapilih awale: -1", "pilih: true 2", "pilih ala: false false",
        "baris ala: false false", "papan: baris siji\nbaris loro",
        "pilihan: Panganan true Omben false", "angka dijepit: 100 2.5",
        "maju dijepit: 1", "menu nutul: true 1",
        "dialog tanpa jendela: false []", "busak: true 2 Teh",
        "kosong: true 0 -1", "owah paling sithik loro: true", "mlaku: true",
    ]
    for baris in dikarepake:
        cek(f"widget: {baris.splitlines()[0][:44]}", baris in r.stdout, r.stdout)
    return binari


def uji_dialog(layar, td):
    omah = td / "omah"
    omah.mkdir()
    masukan = omah / "masukan.txt"
    masukan.write_text("isi\n")
    binari = kompile(tulis(td, "dialog.jowo", DIALOG), td / "dialog")
    p = subprocess.Popen([str(binari)], cwd=omah,
                         env=layar.env(HOME=str(omah)), text=True,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        cek("dialog pesen katon", layar.fokus("PesenUji") is not None)
        layar.tombol(RETURN); time.sleep(0.4)
        cek("dialog takon katon", layar.fokus("TakonUji") is not None)
        layar.tombol(ord("y"), ALT); time.sleep(0.4)   # _Ya
        cek("dialog takon kapindho katon", layar.fokus("TakonUji2") is not None)
        layar.tombol(ESC); time.sleep(0.4)
        cek("dialog bukak katon", layar.fokus("BukakUji") is not None)
        time.sleep(0.6)
        layar.tombol(ord("l"), CTRL); time.sleep(0.4)
        layar.ketik(str(masukan)); time.sleep(0.4)
        layar.tombol(RETURN); time.sleep(0.6)
        cek("dialog simpen katon", layar.fokus("SimpenUji") is not None)
        time.sleep(0.6)
        layar.tombol(ord("s"), ALT); time.sleep(0.6)   # _Simpen
        out, _ = p.communicate(timeout=10)
    except Exception:
        p.kill()
        raise
    cek("dialog pesen ditampa", "pesen: true" in out, out)
    cek("dialog takon Ya", "takon ya: true" in out, out)
    cek("dialog takon Escape dudu Ya", "takon batal: false" in out, out)
    cek("dialog bukak dalan persis", f"bukak:[{masukan}]" in out, out)
    cek("dialog simpen jeneng awal ing omah",
        f"simpen:[{omah / 'asil.txt'}]" in out, out)
    cek("dialog mlaku rampung", "mlaku: true" in out, out)


def uji_contoh(layar, td):
    binari = kompile(ROOT / "uji/fixtures/contoh-lama/gui_barang/utama.jowo", td / "barang")
    cek("contoh GUI tanpa WebKit ing ldd",
        "webkit" not in subprocess.run(["ldd", str(binari)], text=True,
                                       capture_output=True).stdout.lower())
    if not shutil.which("ffmpeg"):
        print("LEWATI screenshot conto: ffmpeg ora ana")
        return
    try:
        from PIL import Image
    except ImportError:
        print("LEWATI screenshot conto: PIL ora ana")
        return
    p = subprocess.Popen([str(binari)], cwd=td, env=layar.env(HOME=str(td)),
                         text=True, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT)
    try:
        cek("contoh jendela Barang Toko", layar.fokus("Barang Toko") is not None)
        time.sleep(0.8)
        sadurunge = Image.open(layar.gambar(td / "sadurunge.png")).convert("RGB")
        # Isian jeneng sing fokus wiwitan diketik sungguhan, banjur
        # tombol Tambah ketemu saka ungu tema peteng lan diklik XTEST.
        layar.ketik("Susu seger")
        ungu = [(x, y) for y in range(sadurunge.height)
                for x in range(0, 320)
                if (lambda r, g, b: b > 180 and 60 < r < 150 and g < 135)(
                    *sadurunge.getpixel((x, y)))]
        cek("tombol ungu ketemu ing screenshot", len(ungu) > 500, len(ungu))
        # Bingkai fokus isian uga ungu nanging tipis; tombol kebak
        # atusan piksel ungu saben baris.
        saben = {}
        for x, y in ungu:
            saben[y] = saben.get(y, 0) + 1
        ys = sorted(y for y, n in saben.items() if n > 80)
        gugus, saiki = [], [ys[0]]
        for y in ys[1:]:
            if y - saiki[-1] <= 3:
                saiki.append(y)
            else:
                gugus.append(saiki); saiki = [y]
        gugus.append(saiki)
        gugus = [g for g in gugus if len(g) > 10]
        cek("loro tombol formulir katon", len(gugus) >= 2, gugus)
        tambah_y = (gugus[0][0] + gugus[0][-1]) // 2
        tambah_x = sorted(x for x, y in ungu if y == tambah_y)[len(
            [x for x, y in ungu if y == tambah_y]) // 2]
        layar.klik(tambah_x, tambah_y)
        time.sleep(0.6)
        tujuan = SCREENSHOT or td / "gui-barang-native.png"
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        sawise = Image.open(layar.gambar(tujuan)).convert("RGB")
        kothak = sawise.convert("L").getbbox()
        if kothak:
            sawise.crop((0, 0, kothak[2], kothak[3])).save(tujuan)
        # Tabel ing tengen kudu owah (baris anyar + kahanan anyar).
        beda = sum(1 for y in range(80, 560) for x in range(300, 780)
                   if sadurunge.getpixel((x, y)) != sawise.getpixel((x, y)))
        cek("klik Tambah ngowahi tabel/kahanan", beda > 300, beda)
        cek("screenshot conto ana isine", tujuan.stat().st_size > 10000,
            tujuan.stat().st_size)
        cek("contoh isih urip sawise interaksi", p.poll() is None, p.poll())
    finally:
        p.terminate()
        try:
            p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            p.kill()


def uji_ikon(layar, td):
    # Jalur ikon satu (kompiler/ikon.jowo): --ikon liwat CLI sungguhan, dudu
    # simbol runtime GUI dhewe. Bukti paling nyata ing X11 iku
    # _NET_WM_ICON jendela sing lagi mlaku — kuwi sing diwaca taskbar.
    # Rincian --ikon liyane ing uji/ikon_e2e.py.
    def chunk(jinis, data):
        return (struct.pack(">I", len(data)) + jinis + data
                + struct.pack(">I", zlib.crc32(jinis + data) & 0xFFFFFFFF))
    mentah = b"".join(b"\x00" + bytes((0x12, 0x8A, 0xC8, 0xFF)) * 32
                      for _ in range(32))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 32, 32, 8, 6, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(mentah)) + chunk(b"IEND", b""))
    (td / "ikon.png").write_bytes(png)
    (td / "rusak.png").write_bytes(b"dudu gambar")
    sumber = tulis(td, "ikon.jowo", '''
nganggo pandeleng
pandeleng.jendela("utama", "IkonUji", 300, 180)
pandeleng.tandha("utama", "t", "halo")
nulis "mlaku:", pandeleng.mlaku()
''')
    r = subprocess.run([str(JOWO), str(sumber), "-o", str(td / "ikon-ala"),
                        "--ikon", str(td / "rusak.png")],
                       cwd=ROOT, env=ENV, text=True, capture_output=True)
    cek("ikon rusak ditolak tanpa binari",
        r.returncode != 0 and "dudu PNG" in r.stderr
        and not (td / "ikon-ala").exists(), r.stdout + r.stderr)
    r = subprocess.run([str(JOWO), str(sumber), "-o", str(td / "ikon"),
                        "--ikon", str(td / "ikon.png")],
                       cwd=ROOT, env=ENV, text=True, capture_output=True)
    cek("ikon: kompile -o --ikon", r.returncode == 0, r.stdout + r.stderr)
    cek("ikon: telu berkas (binari, .desktop, salinan PNG)",
        (td / "ikon").is_file() and (td / "ikon.desktop").is_file()
        and (td / "ikon-ikon.png").read_bytes() == png)
    cek("ikon: bita PNG ditanam ing binari", png in (td / "ikon").read_bytes())
    cek("ikon: libgdk_pixbuf ketaaut",
        "libgdk_pixbuf-2.0.so.0" in subprocess.run(
            ["ldd", str(td / "ikon")], text=True, capture_output=True).stdout)
    _X.XInternAtom.restype = ctypes.c_ulong
    atom = _X.XInternAtom(ctypes.c_void_p(layar.d), b"_NET_WM_ICON", 0)
    p = subprocess.Popen([str(td / "ikon")], cwd=td, env=layar.env(HOME=str(td)),
                         text=True, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT)
    try:
        w = layar.fokus("IkonUji")
        cek("ikon: jendela katon", w is not None)
        tipe, fmt, n, sisa = (ctypes.c_ulong(), ctypes.c_int(),
                              ctypes.c_ulong(), ctypes.c_ulong())
        data = ctypes.POINTER(ctypes.c_ubyte)()
        _X.XGetWindowProperty(
            ctypes.c_void_p(layar.d), ctypes.c_ulong(w), ctypes.c_ulong(atom),
            0, 1 << 20, 0, 0, ctypes.byref(tipe), ctypes.byref(fmt),
            ctypes.byref(n), ctypes.byref(sisa), ctypes.byref(data))
        nilai = ctypes.cast(data, ctypes.POINTER(ctypes.c_ulong))
        cek("ikon: _NET_WM_ICON 32x32 warna PNG persis",
            fmt.value == 32 and n.value == 2 + 32 * 32
            and (nilai[0], nilai[1]) == (32, 32)
            and {nilai[i] & 0xFFFFFFFF for i in range(2, n.value)}
            == {0xFF128AC8},
            (fmt.value, n.value))
        cek("ikon: proses isih urip", p.poll() is None, p.poll())
    finally:
        p.terminate()
        try:
            p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            p.kill()


def uji_lawas_lan_ldd(layar, td):
    binari = kompile(ROOT / "uji/gui_uji.jowo", td / "lawas")
    csv_jalur = td / "absensi-gui.csv"
    r = jalan_layar(layar, binari, env={"ABSENSI_GUI_CSV": str(csv_jalur)})
    cek("regresi GUI lawas mapped+callback",
        r.returncode == 0 and "katon: true" in r.stdout
        and "kahanan: Kasimpen: Arin, Cantik" in r.stdout, r.stdout + r.stderr)
    cek("regresi GUI lawas CSV", "Arin, Cantik" in csv_jalur.read_text()
        or '"Arin, Cantik"' in csv_jalur.read_text(), csv_jalur.read_text())
    halo = kompile(tulis(td, "halo.jowo", 'nulis "halo"\n'), td / "halo")
    ldd = subprocess.run(["ldd", str(halo)], text=True, capture_output=True).stdout
    cek("program tanpa GUI ora nautake GTK/WebKit",
        "gtk" not in ldd.lower() and "webkit" not in ldd.lower(), ldd)


def uji_jinising(td):
    ala = {
        "tabel dudu dhaptar": 'nganggo pandeleng\npandeleng.tabel("a", "b", "Jeneng")\n',
        "indeks tabel tulisan": 'nganggo pandeleng\nnulis pandeleng.pilih_baris("t", "siji")\n',
        "indeks tabel pecahan": 'nganggo pandeleng\nnulis pandeleng.kothak_tabel("t", 1.5, 0)\n',
        "dialog isian kurang": 'nganggo pandeleng\nnulis pandeleng.dialog_takon("utama", "x")\n',
        "pilihan dhaptar utuh": 'nganggo pandeleng\npandeleng.pilihan("a", "b", [1, 2])\n',
        "callback menu dudu fungsi": 'nganggo pandeleng\npandeleng.menu_tumindak("m", "i", "L", "dudu")\n',
        "ngembang dudu bolean": 'nganggo pandeleng\npandeleng.atur_ngembang("a", "ya")\n',
    }
    for jeneng, isi in ala.items():
        sumber = tulis(td, f"ala_{abs(hash(jeneng)) % 99999}.jowo", isi)
        r = subprocess.run([str(JOWO), str(sumber), "-o", str(td / "ala")],
                           cwd=ROOT, env=ENV, text=True, capture_output=True)
        weton = r.stdout + r.stderr
        cek(f"type checker nolak {jeneng}",
            r.returncode != 0 and "rustc" not in weton, weton)


def main():
    if not shutil.which("Xvfb"):
        print("LEWATI gui_native: Xvfb ora ana")
        return 0
    pustaka = subprocess.run(["ldconfig", "-p"], text=True, capture_output=True).stdout
    if "libgtk-3.so.0" not in pustaka:
        print("LEWATI gui_native: runtime GTK3 libgtk-3.so.0 ora ana")
        return 0
    layar = Layar()
    try:
        with tempfile.TemporaryDirectory() as t:
            td = Path(t)
            uji_widget(layar, td)
            uji_dialog(layar, td)
            uji_contoh(layar, td)
            uji_ikon(layar, td)
            uji_lawas_lan_ldd(layar, td)
            uji_jinising(td)
    finally:
        layar.tutup()
    print(f"KABEH LULUS ({CACAH} pamriksa)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
