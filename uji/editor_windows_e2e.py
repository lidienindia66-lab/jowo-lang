#!/usr/bin/env python3
"""
USANG sejak v0.19.0: suite ini mengunci tata letak IDE v0.18.2 di Windows/Wine (minimap, panel weton bawaan, pill Tema muter Glossy). IDE baru Hitam Perak diuji uji/ide_jowo_0190_e2e.py; suite ini TIDAK lagi dijalankan uji/kabeh.py.

E2E editor Jowo yang SAMA di Windows/Wine untuk Jowo v0.2.0 (editor sama sejak Wojo v0.1.5).

Dari tata letak bersih sementara (bukan paket final): jowo.exe
(kompile silang backend asli), jowo-editor.exe dari ide-jowo/
inti.jowo (tampilan.jowo + src/data.jowo) yang sama persis dengan Linux, dan pustaka/ di akar yang
sama, tanpa variabel lingkungan Jowo. Dijalankan di Wine + Xvfb
dengan WINEPREFIX khusus di ~/.cache, jadi yang terbukti hanya
cross-compile x86_64-pc-windows-gnu + Wine — BUKAN PC Windows,
bukan Winlator, dan bukan WebView2. Di dalam Wine tidak ada rustc
Windows: Hansip/Rapikake/Peling memang harus jalan tanpanya dan
Bangun harus menolak dengan pesan jelas; kompile sungguhan di
Windows memakai backend asli tanpa rustc.

Interaksi pengguna sungguhan lewat XTEST (ketik, pintasan, klik
tab/pohon/tombol/menu Win32 asli + panah + Enter, seret paned,
dialog modal). Membaca keadaan kontrol asli lewat harness uji
Win32 kecil (uji/editor_windows_harness.c, dikompile mingw, bukan
bagian produk): teks RichEdit/EDIT/STATIC, geometri, dan baris
pohon; satu-satunya aksinya SetFocus. Bukti berupa isi disk persis
(LF/Unicode), judul,
bilah status, panel weton, dan piksel screenshot — bukan sekadar
proses hidup.

Tanpa toolchain Windows/Wine/Xvfb/ffmpeg/PIL rangkaian ini DILEWATI
dengan sebab jelas. Screenshot final ke --screenshot atau
JOWO_EDITOR_WINDOWS_SCREENSHOT bila disetel.

Jalankan: python3 uji/editor_windows_e2e.py [--screenshot JALUR.png]
"""
import ctypes
import ctypes.util
import importlib.util
import os
import re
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
for _k in ("JOWO_DALAN", "JOWO_PUSTAKA", "JOWO_BIN",
           "WOJO_DALAN", "WOJO_PUSTAKA", "WOJO_BIN", "RUSTC", "CARGO_HOME"):
    ENV.pop(_k, None)


def golek_wine():
    for calon in (shutil.which("wine64", path=ENV["PATH"]),
                  shutil.which("wine", path=ENV["PATH"]),
                  "/usr/lib/wine/wine64"):
        if calon and Path(calon).exists():
            return calon
    return None


def sebab_dilewati():
    ilang = []
    # Suite usang berlabel; gerbang tanpa rustc/Cargo.
    for alat in ("x86_64-w64-mingw32-gcc", "Xvfb", "ffmpeg"):
        if not shutil.which(alat, path=ENV["PATH"]):
            ilang.append(f"{alat} ora ana")
    if not golek_wine():
        ilang.append("Wine ora ana")
    if importlib.util.find_spec("PIL") is None:
        ilang.append("PIL ora ana")
    if not ctypes.util.find_library("X11"):
        ilang.append("libX11 ora ana")
    return "; ".join(ilang) if ilang else None


SEBAB = sebab_dilewati()
if SEBAB:
    print(f"LEWATI editor_windows: {SEBAB}")
    sys.exit(0)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gui_native_e2e as dhasar  # noqa: E402

cek, Layar = dhasar.cek, dhasar.Layar
RETURN, ESC, CTRL, SHIFT = dhasar.RETURN, dhasar.ESC, dhasar.CTRL, dhasar.SHIFT
HOME, END, KIWA, TENGEN, NDHUWUR, NGISOR = 0xff50, 0xff57, 0xff51, 0xff53, 0xff52, 0xff54
WINE = golek_wine()
AKSEN_PETENG = (45, 212, 191)       # #2dd4bf, garis tab aktif glossy/gelap
AKSEN_LAWAS = (124, 108, 255)       # #7c6cff, aksen runtime peteng
PAPAN_PETENG = (17, 26, 31)         # #111a1f, papan gaya Gelap v0.18.2
KAHANAN = (19, 78, 74)              # #134e4a, status bar teal gaya Gelap


def dalan_windows(p):
    return "Z:" + str(p).replace("/", "\\")


def dekode(teks):
    """Keluaran harness: ASCII + \\uXXXX per unit UTF-16."""
    unit = []
    i = 0
    while i < len(teks):
        if teks.startswith("\\\\", i):
            unit.append(0x5C); i += 2
        elif teks.startswith("\\u", i):
            unit.append(int(teks[i + 2:i + 6], 16)); i += 6
        else:
            unit.append(ord(teks[i])); i += 1
    return b"".join(u.to_bytes(2, "little") for u in unit).decode(
        "utf-16-le", "surrogatepass")


class Editor:
    """Satu proses jowo-editor.exe di Wine + pembaca harness-nya."""

    def __init__(self, layar, paket, harness, prefix, cwd, argumen,
                 env_tambah=None):
        self.layar, self.harness, self.prefix = layar, harness, prefix
        # PATH Unix sengaja tanpa ~/.cargo/bin: di dalam Wine tidak
        # boleh ada rustc yang kebetulan ketemu, supaya "tanpa
        # rustc" pada Hansip/Kompile itu keadaan sungguhan.
        self.env = dict(ENV, PATH="/usr/bin:/bin", WINEPREFIX=str(prefix),
                        WINEDEBUG="-all", WINEDLLOVERRIDES="mscoree,mshtml=",
                        DISPLAY=layar.jeneng)
        # env_tambah: suite tema Kaca Perak nyetel HOME/XDG/APPDATA
        # sauntara supaya persistensi tema bisa diuji antarjalan
        # tanpa ndemek omah tenan. Wine oleh nimpa APPDATA/USERPROFILE
        # saka prefix-e; kuwi sebab suite uga mindhai prefix.
        if env_tambah:
            self.env.update(env_tambah)
        self.p = subprocess.Popen(
            [WINE, str(paket / "jowo-editor.exe"), *argumen], cwd=cwd,
            env=self.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        self.kontrol = []
        # Prefix pertama kali butuh wineboot; tunggu jendela X-nya
        # dulu (harness yang start bareng wineserver yang baru
        # bangun pernah menggantung), baru kontrol sungguhannya.
        pungkasan = time.time() + 120
        while time.time() < pungkasan and self.p.poll() is None:
            if any(j.endswith("Jowo IDE") for _, j in layar.jendela()):
                break
            time.sleep(0.3)
        time.sleep(1.0)
        self.tunggu(lambda: self.utama() and self.kode(),
                    "jendela editor + papan kode", wates=60)
        self.fokus_x()
        time.sleep(0.6)

    # --- harness ---
    def _harness(self, *argumen):
        for coba in range(2):
            try:
                return subprocess.run(
                    [WINE, str(self.harness), *argumen], env=self.env,
                    text=True, capture_output=True, timeout=30)
            except subprocess.TimeoutExpired:
                if coba:
                    raise
                time.sleep(1.0)

    def anyarake(self):
        r = self._harness("list")
        kontrol = []
        for baris in r.stdout.splitlines():
            f = baris.split("\t")
            if len(f) < 8 or f[0] != "W":
                continue
            kontrol.append({
                "hwnd": int(f[1]), "induk": int(f[2]), "kelas": dekode(f[3]),
                "katon": f[4] == "1",
                "kothak": tuple(int(x) for x in f[5].split(",")),
                "id": int(f[6]), "teks": dekode(f[7]),
            })
        self.kontrol = kontrol
        return kontrol

    def tunggu(self, syarat, jeneng, wates=25):
        pungkasan = time.time() + wates
        while time.time() < pungkasan:
            self.anyarake()
            if syarat():
                return True
            if self.p.poll() is not None:
                break
            time.sleep(0.35)
        metu = ""
        if self.p.poll() is not None:
            metu = (self.p.stdout.read() or "")[-600:]
        raise AssertionError(
            f"ngenteni {jeneng} ora kelakon; judhul="
            f"{[k['teks'] for k in self.kontrol if k['kelas'] == 'JowoJendela']} "
            f"proses={self.p.poll()} weton={self.weton()!r} metu={metu!r}")

    def utama(self):
        return next((k for k in self.kontrol
                     if k["kelas"] == "JowoJendela"), None)

    def judhul(self):
        u = self.utama()
        return u["teks"] if u else ""

    def _ing_tab(self, k):
        induk = {x["hwnd"]: x for x in self.kontrol}
        saiki = k
        while saiki and saiki["induk"] in induk:
            saiki = induk[saiki["induk"]]
            if saiki["kelas"] == "JowoTab":
                return True
        return False

    def kabeh_kode(self):
        # Backend asli: papan kode tab RichEdit amba+dhuwur;
        # minimap sempit 90, weton panel cendhek ing ngisor.
        return [k for k in self.kontrol
                if k["kelas"].startswith("RichEdit")
                and k["kothak"][2] - k["kothak"][0] > 250
                and k["kothak"][3] - k["kothak"][1] > 200]

    def kode(self):
        return next((k for k in self.kabeh_kode() if k["katon"]), None)

    def isi_kode(self):
        k = self.kode()
        return k["teks"].replace("\r\n", "\n").replace("\r", "\n") if k else ""

    def weton_kontrol(self):
        # RichEdit njaba tab ana loro: minimap (sempit, tengen) lan
        # panel weton (amba, ngisor). Panel sing amba >250.
        calon = [k for k in self.kontrol
                 if k["kelas"].startswith("RichEdit")
                 and k not in self.kabeh_kode()
                 and k["kothak"][2] - k["kothak"][0] > 250]
        # Panel weton paling ngisor; minimap ing ndhuwur tengen.
        return max(calon, key=lambda k: k["kothak"][1]) if calon else None

    def weton(self):
        k = self.weton_kontrol()
        return k["teks"].replace("\r\n", "\n").replace("\r", "\n") if k else ""

    def tandha(self, wiwit):
        return next((k["teks"] for k in self.kontrol
                     if k["kelas"] == "Static"
                     and k["teks"].startswith(wiwit)), "")

    def kahanan(self):
        for wiwit in ("Kasimpen", "Owahan", "Berkas anyar"):
            if self.tandha(wiwit):
                return self.tandha(wiwit)
        return ""

    def kursor(self):
        return self.tandha("Baris ")

    def golek(self, kelas, teks=None, katon=None):
        return next((k for k in self.kontrol if k["kelas"] == kelas
                     and (teks is None or k["teks"] == teks)
                     and (katon is None or k["katon"] == katon)), None)

    def wit(self):
        wit = self.golek("SysTreeView32")
        r = self._harness("wit", str(wit["hwnd"]))
        asil = {"baris": []}
        for baris in r.stdout.splitlines():
            f = baris.split("\t")
            if f[0] in ("cacah", "dhuwur", "kapilih"):
                asil[f[0]] = int(f[1])
            elif f[0] == "baris":
                asil["baris"].append(int(f[2]))
        return wit, asil

    def menu_gugus(self, td):
        """Lima judhul menu Win32 asli saka piksel bilah menu putih
        (HMENU lintas proses ora bisa diwaca ing Wine, lan klik
        tenan pancen bukti sing luwih apik)."""
        self.anyarake()
        u = self.utama()["kothak"]
        gambar = self.potret(td / "menu.png")
        ys = [y for y in range(max(0, u[1]), min(gambar.height, u[1] + 90))
              if sum(1 for x in range(max(0, u[0]), min(gambar.width, u[2]))
                     if min(gambar.getpixel((x, y))) > 165)
              > (u[2] - u[0]) // 2]
        cek("bilah menu Win32 katon", bool(ys), u)
        # Bilah menu iku strip padhang kapisan; ing gaya padhang
        # sirah editor uga padhang lan nyambung, mula mung ~23
        # piksel kapisan sing dianggep bilah menu.
        ndhuwur_strip = min(ys)
        ngisor_strip = ndhuwur_strip + 19
        xs = sorted({x for y in range(ndhuwur_strip, ngisor_strip)
                     for x in range(u[0] + 6, u[2] - 60)
                     if max(gambar.getpixel((x, y))) < 140})
        # Celah antar judhul luwih amba tinimbang antar aksara,
        # nanging ambange beda saben gaya: coba saka amba menyang
        # sempit, jupuk sing ngasilake persis limang judhul kiwa.
        gugus = []
        for celah in (12, 9, 7, 5):
            calon, wiwit, sadurunge = [], xs[0], xs[0]
            for x in xs[1:]:
                if x - sadurunge > celah:
                    calon.append((wiwit, sadurunge)); wiwit = x
                sadurunge = x
            calon.append((wiwit, sadurunge))
            calon = [(a, b) for a, b in calon
                     if b - a >= 8 and a - u[0] < 420]
            gugus = calon
            if len(calon) == 5:
                break
        cek("lima menu: Berkas Edit Jalan Tampilan Bantuan",
            len(gugus) == 5, gugus)
        return gugus, ndhuwur_strip + 9, ngisor_strip

    def klik_menu(self, td, menu, item, jeneng, dalane=None):
        """Klik judhul menu tenan, priksa popup-e metu, banjur panah
        ngisor lan Enter (item dietung tanpa pamisah, persis
        pangguna papan ketik lan uji editor Linux). dalane kanggo
        submenu: dhaptar ("ngisor", cacah) / ("tengen",) sing
        ngganteni item. Popup dibuktekake saka beda piksel sadurunge/
        sakwise klik, dudu werna putih ajeg: tema Kaca Perak popup-e
        perak, dudu putih Win32 biyasa."""
        gugus, y, ngisor_strip = self.menu_gugus(td)
        a, b = gugus[menu]
        sadurunge = self.potret(td / "menu-sadurunge.png")
        self.fokus_x()
        self.layar.klik((a + b) // 2, y)
        time.sleep(0.7)
        gambar = self.potret(td / "menu-popup.png")
        beda = sum(1 for yy in range(ngisor_strip + 1,
                                     min(ngisor_strip + 260, gambar.height))
                   for x in range(max(0, a - 12), min(a + 320, gambar.width))
                   if gambar.getpixel((x, yy)) != sadurunge.getpixel((x, yy)))
        # Popup siji item (Bantuan) bedane ~3,8 ewu piksel.
        cek(f"popup menu {jeneng} metu", beda > 1500, beda)
        if dalane is None:
            dalane = [("ngisor", item + 1)]
        for langkah in dalane:
            if langkah[0] == "tengen":
                self.layar.tombol(TENGEN)
                time.sleep(0.35)
            else:
                for _ in range(langkah[1]):
                    self.layar.tombol(NGISOR)
                    time.sleep(0.15)
        self.layar.tombol(RETURN)
        time.sleep(0.6)
        self.anyarake()

    # --- interaksi XTEST ---
    def fokus_x(self):
        for w, j in self.layar.jendela():
            if j.endswith("Jowo IDE"):
                dhasar._X.XSetInputFocus(ctypes.c_void_p(self.layar.d),
                                         ctypes.c_ulong(w), 0, 0)
                dhasar._X.XFlush(ctypes.c_void_p(self.layar.d))
                return
        raise AssertionError(f"jendela X editor ora ketemu: {self.layar.jendela()}")

    def fokus(self, k):
        self.fokus_x()
        self._harness("fokus", str(k["hwnd"]))
        time.sleep(0.25)

    def klik(self, k):
        x1, y1, x2, y2 = k["kothak"]
        self.fokus_x()
        self.layar.klik((x1 + x2) // 2, (y1 + y2) // 2)
        time.sleep(0.3)
        self.anyarake()

    def tombol(self, kunci, *pangowah):
        self.fokus_x()
        self.layar.tombol(kunci, *pangowah)
        time.sleep(0.3)
        self.anyarake()

    def ketik(self, teks):
        self.fokus_x()
        self.layar.ketik(teks)
        time.sleep(0.35)
        self.anyarake()

    def potret(self, jalur):
        from PIL import Image
        time.sleep(0.5)
        jalur.parent.mkdir(parents=True, exist_ok=True)
        return Image.open(self.layar.gambar(jalur)).convert("RGB")

    def aksen_tab(self, td):
        """Rentang x tab aktif dari garis aksen teal di sirah tab
        (tab digambar runtime backend asli, bukan kontrol)."""
        self.anyarake()
        kode = self.kode()
        gambar = self.potret(td / "tab.png")
        x1, y1 = kode["kothak"][0] - 56, kode["kothak"][1] - 58
        x2 = kode["kothak"][2]
        titik = [x for y in range(y1, y1 + 40) for x in range(x1, x2)
                 if any(all(abs(a - b) <= 16
                            for a, b in zip(gambar.getpixel((x, y)), w))
                        for w in (AKSEN_PETENG, AKSEN_LAWAS))]
        cek("garis aksen tab aktif katon", len(titik) > 40, len(titik))
        tab = {"kothak": (x1, y1, x2, kode["kothak"][1])}
        return tab, min(titik), max(titik)

    def klik_tab_sabanjure(self, td):
        # Tab paling sempit 72 piksel, zona tutup 26 terakhir:
        # +30 dari wates aksen mesthi awak tab sabanjure.
        tab, _, tengen = self.aksen_tab(td)
        self.fokus_x()
        self.layar.klik(tengen + 30, tab["kothak"][1] + 16)
        time.sleep(0.4)
        self.anyarake()

    def klik_tab_sadurunge(self, td):
        tab, kiwa, _ = self.aksen_tab(td)
        self.fokus_x()
        self.layar.klik(kiwa - 40, tab["kothak"][1] + 16)
        time.sleep(0.4)
        self.anyarake()

    def klik_tutup_tab_aktif(self, td):
        tab, _, tengen = self.aksen_tab(td)
        self.fokus_x()
        self.layar.klik(tengen - 12, tab["kothak"][1] + 16)
        time.sleep(0.5)
        self.anyarake()

    def dialog(self):
        return self.golek("#32770")

    def metu_resik(self, td):
        self.klik_menu(td, 0, 8, "Berkas > Metu")
        try:
            kode = self.p.wait(timeout=15)
        except subprocess.TimeoutExpired:
            self.anyarake()
            raise AssertionError(
                f"editor ora metu; dialog={self.dialog()} judhul={self.judhul()}")
        return kode

    def pateni(self):
        if self.p.poll() is None:
            self.p.terminate()
            try:
                self.p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.p.kill()


def cacah_warna(gambar, warna, kothak=None, wates=8):
    x1, y1, x2, y2 = kothak or (0, 0, gambar.width, gambar.height)
    return sum(1 for y in range(y1, min(y2, gambar.height))
               for x in range(x1, min(x2, gambar.width))
               if all(abs(a - b) <= wates
                      for a, b in zip(gambar.getpixel((x, y)), warna)))


def bangun(td):
    paket = td / "paket"
    paket.mkdir()
    # jowo.exe dari kompile silang sumber kompiler Jowo memakai
    # binari bootstrap (dhasar.JOWO), bukan Cargo.
    r = subprocess.run(
        [str(dhasar.JOWO), str(ROOT / "kompiler" / "utama.jowo"),
         "-o", str(paket / "jowo.exe"), "--target", TARGET,
         "--backend=asli"],
        cwd=ROOT, env=ENV, text=True, capture_output=True, timeout=600)
    cek("bangun jowo.exe backend asli", r.returncode == 0,
        (r.stdout + r.stderr)[-800:])
    shutil.copytree(ROOT / "pustaka", paket / "pustaka")
    # Editor paket dibangun backend asli; suite membuktikan
    # binari yang sama, bukan codegen Rust oracle.
    r = subprocess.run(
        [str(dhasar.JOWO), "--backend=asli",
         str(ROOT / "ide-jowo/inti.jowo"),
         "-o", str(paket / "jowo-editor"), "--target", TARGET],
        cwd=td, env=ENV, text=True, capture_output=True, timeout=300)
    cek("cross-compile source editor sing padha dadi jowo-editor.exe",
        r.returncode == 0 and (paket / "jowo-editor.exe").is_file(),
        r.stdout + r.stderr)
    harness = td / "editor-windows-harness.exe"
    r = subprocess.run(
        ["x86_64-w64-mingw32-gcc", "-O2", "-o", str(harness),
         str(ROOT / "uji/editor_windows_harness.c"), "-lcomctl32"],
        env=ENV, text=True, capture_output=True, timeout=120)
    cek("harness uji Win32 kakompile mingw",
        r.returncode == 0 and harness.is_file(), r.stdout + r.stderr)
    cek("tata letak bersih: editor+jowo.exe+pustaka ing oyod padha",
        sorted(p.name for p in paket.iterdir())
        == ["jowo-editor.exe", "jowo.exe", "pustaka"],
        sorted(p.name for p in paket.iterdir()))
    return paket, harness


SIJI = "# siji é 😀\niki x: utuh = 1\nnulis \"halo é\"\n"
SIJI_ANYAR = SIJI + "nulis \"anyar\"\n"
LORO = "# loro\niki tembung: tulisan = \"tembung lawas\"\nnulis tembung\n"
LORO_ANYAR = LORO.replace("tembung", "kecap")
TELU = "# telu\n" + "".join(
    f"iki nilai{n}: utuh = {n * 7}\n" for n in range(1, 10)) + "nulis nilai9\n"


def sesi_edit(layar, td, paket, harness, prefix):
    proyek = td / "proyek"
    (proyek / "sub").mkdir(parents=True)
    for jeneng, isi in (("siji.jowo", SIJI), ("loro.jowo", LORO),
                        ("telu.jowo", TELU)):
        (proyek / jeneng).write_text(isi, encoding="utf-8", newline="")
    ed = Editor(layar, paket, harness, prefix, proyek, [
        dalan_windows(proyek / "siji.jowo"),
        dalan_windows(proyek / "loro.jowo"),
        # Berkas padha, aksara gedhe kabeh: dalan Windows ora preduli
        # kasus, mula ora oleh dadi tab katelu.
        dalan_windows(proyek / "SIJI.JOWO"),
    ])
    try:
        cek("loro argumen + siji dobel kasus = loro tab, kapisan aktif",
            len(ed.kabeh_kode()) == 2
            and ed.judhul() == "siji.jowo - Jowo IDE",
            (ed.judhul(), len(ed.kabeh_kode())))
        cek("isi siji persis kalebu Unicode",
            ed.isi_kode() == SIJI, repr(ed.isi_kode()))
        cek("kahanan Kasimpen mawa dalan Windows",
            ed.kahanan().startswith("Kasimpen")
            and ed.kahanan().endswith("\\proyek\\siji.jowo"), ed.kahanan())
        wit, kahanan_wit = ed.wit()
        cek("wit SysTreeView32: oyod+sub+telu berkas katon",
            wit["katon"] and len(kahanan_wit["baris"]) == 5
            and kahanan_wit["dhuwur"] > 0, kahanan_wit)
        _, aksen_kiwa, aksen_tengen = ed.aksen_tab(td)
        jembar_resik = aksen_tengen - aksen_kiwa

        # Ketik tenan ing RichEdit.
        ed.fokus(ed.kode())
        ed.tombol(END, CTRL)
        ed.ketik("nulis \"anyar\"")
        ed.tombol(RETURN)
        cek("ketikan XTEST mlebu papan persis",
            ed.isi_kode() == SIJI_ANYAR, repr(ed.isi_kode()))
        cek("tandha kotor: judhul * lan kahanan durung kasimpen",
            ed.judhul() == "* siji.jowo - Jowo IDE"
            and ed.kahanan().startswith("Owahan durung kasimpen"),
            (ed.judhul(), ed.kahanan()))
        _, kiwa, tengen = ed.aksen_tab(td)
        cek("tandha reged tab (titik) ngambakake tab aktif",
            tengen - kiwa > jembar_resik + 4, (jembar_resik, tengen - kiwa))
        ed.tombol(HOME, CTRL)
        ed.tombol(NGISOR)
        for _ in range(3):
            ed.tombol(TENGEN)
        cek("kursor ing bilah kahanan", ed.kursor() == "Baris 2, kolom 4",
            ed.kursor())

        # Pindhah tab: isi lan kursor saben tab awet.
        ed.klik_tab_sabanjure(td)
        cek("klik tab loro", ed.judhul() == "loro.jowo - Jowo IDE"
            and ed.isi_kode() == LORO, (ed.judhul(), repr(ed.isi_kode())))
        ed.klik_tab_sadurunge(td)
        cek("bali siji: owahan lan kursor awet",
            ed.judhul() == "* siji.jowo - Jowo IDE"
            and ed.isi_kode() == SIJI_ANYAR
            and ed.kursor() == "Baris 2, kolom 4",
            (ed.judhul(), ed.kursor(), repr(ed.isi_kode())))
        for _ in range(4):
            ed.klik(ed.kode())
            ed.tombol(ord("s"), CTRL)
            time.sleep(0.6)
            ed.anyarake()
            if ed.judhul() == "siji.jowo - Jowo IDE":
                break
        cek("Ctrl+S: judhul resik maneh",
            ed.judhul() == "siji.jowo - Jowo IDE"
            and ed.kahanan().startswith("Kasimpen"), (ed.judhul(), ed.kahanan(), (proyek / "siji.jowo").read_bytes()))
        cek("disk persis: LF wae, Unicode wutuh, tanpa CR",
            (proyek / "siji.jowo").read_bytes()
            == SIJI_ANYAR.encode("utf-8"),
            (proyek / "siji.jowo").read_bytes())

        # Wit: klik baris telu.jowo (urutan wadhah dhisik banjur
        # jeneng: oyod, sub, loro, siji, telu) mbukak tab anyar.
        ed.anyarake()
        wit, kahanan_wit = ed.wit()
        # Kena tulisan baris-e: wit Win32 mawa garis ora milih yen
        # sing diklik panggon kosong ing tengen tulisan.
        x = wit["kothak"][0] + 55
        y = wit["kothak"][1] + 4 * kahanan_wit["dhuwur"] + kahanan_wit["dhuwur"] // 2
        ed.fokus_x()
        layar.klik(x, y)
        ed.tunggu(lambda: ed.judhul() == "telu.jowo - Jowo IDE",
                  "klik wit mbukak telu")
        cek("klik wit mbukak telu dadi tab katelu",
            len(ed.kabeh_kode()) == 3 and ed.isi_kode() == TELU,
            (len(ed.kabeh_kode()), repr(ed.isi_kode())))
        _, kahanan_wit = ed.wit()
        cek("baris wit kapilih iku baris sing diklik",
            kahanan_wit["kapilih"] == kahanan_wit["baris"][4], kahanan_wit)

        # Paned diseret loro arah, Ctrl+B, Ctrl+J.
        ed.anyarake()
        wit = ed.golek("SysTreeView32")
        jembar_awal = wit["kothak"][2] - wit["kothak"][0]
        pamisah = wit["kothak"][2] + 2
        tengah_y = (wit["kothak"][1] + wit["kothak"][3]) // 2
        ed.fokus_x()
        layar.fake(6, 0, pamisah, tengah_y); time.sleep(0.2)
        layar.fake(4, 1, pamisah, tengah_y); time.sleep(0.2)
        for i in range(1, 13):
            layar.fake(6, 0, pamisah + 70 * i // 12, tengah_y)
            time.sleep(0.05)
        layar.fake(5, 1, pamisah + 70, tengah_y); time.sleep(0.5)
        ed.anyarake()
        wit = ed.golek("SysTreeView32")
        cek("seret paned ngambakake sisih",
            wit["kothak"][2] - wit["kothak"][0] > jembar_awal + 40,
            (jembar_awal, wit["kothak"]))
        pamisah = wit["kothak"][2] + 2
        layar.fake(6, 0, pamisah, tengah_y); time.sleep(0.2)
        layar.fake(4, 1, pamisah, tengah_y); time.sleep(0.2)
        for i in range(1, 13):
            layar.fake(6, 0, pamisah - 70 * i // 12, tengah_y)
            time.sleep(0.05)
        layar.fake(5, 1, pamisah - 70, tengah_y); time.sleep(0.5)
        ed.anyarake()
        wit = ed.golek("SysTreeView32")
        cek("seret paned bali cedhak asal",
            abs((wit["kothak"][2] - wit["kothak"][0]) - jembar_awal) <= 12,
            (jembar_awal, wit["kothak"]))
        ed.fokus(ed.kode())
        ed.tombol(ord("b"), CTRL)
        cek("Ctrl+B ndhelikake penjelajah",
            not ed.golek("SysTreeView32")["katon"], ed.golek("SysTreeView32"))
        ed.tombol(ord("b"), CTRL)
        cek("Ctrl+B maneh nuduhake penjelajah",
            ed.golek("SysTreeView32")["katon"], ed.golek("SysTreeView32"))
        cek("panel weton mbukak gawan v0.18.2", ed.weton_kontrol()["katon"],
            ed.weton_kontrol())
        ed.tombol(ord("j"), CTRL)
        cek("Ctrl+J nutup panel", not ed.weton_kontrol()["katon"],
            ed.weton_kontrol())
        ed.tombol(ord("j"), CTRL)
        cek("Ctrl+J maneh mbukak panel", ed.weton_kontrol()["katon"],
            ed.weton_kontrol())

        # Golek-ganti ing loro.
        ed.klik_tab_sadurunge(td)
        cek("tab loro kanggo golek-ganti",
            ed.judhul() == "loro.jowo - Jowo IDE", ed.judhul())
        ed.tombol(ord("f"), CTRL)
        tombol_golek = ed.golek("Button", "Golek", katon=True)
        ganti_kabeh = ed.golek("Button", "Ganti kabeh", katon=True)
        cek("Ctrl+F mbukak baris golek-ganti",
            tombol_golek is not None and ganti_kabeh is not None, ed.kontrol)
        cek("kabeh baris golek-ganti kamot ing jendela (bug isian 220)",
            ganti_kabeh["kothak"][2] <= ed.utama()["kothak"][2]
            and tombol_golek["kothak"][0] >= ed.kode()["kothak"][0] - 56,
            (ganti_kabeh["kothak"], ed.utama()["kothak"]))
        ed.ketik("tembung")
        ed.klik(ed.golek("Button", "Golek", katon=True))
        ed.tunggu(lambda: "Ketemu" in ed.weton(), "asil golek")
        cek("golek ketemu baris 2 kolom 5 ing panel",
            'Ketemu "tembung" ing baris 2, kolom 5' in ed.weton()
            and ed.weton_kontrol()["katon"], ed.weton())
        baris_y = tombol_golek["kothak"][1]
        isian = [k for k in ed.kontrol
                 if k["kelas"] == "Edit" and k["katon"] and k["teks"] == ""
                 and abs(k["kothak"][1] - baris_y) < 12]
        cek("isian ganti kosong katon", len(isian) == 1, isian)
        ed.klik(isian[0])
        ed.ketik("kecap")
        ed.klik(ed.golek("Button", "Ganti kabeh", katon=True))
        ed.tunggu(lambda: "Wis diganti 3" in ed.weton(), "asil ganti kabeh")
        cek("ganti kabeh 3 panggonan, isi persis, kotor",
            ed.isi_kode() == LORO_ANYAR
            and ed.judhul() == "* loro.jowo - Jowo IDE",
            (repr(ed.isi_kode()), ed.weton()))
        ed.tombol(ESC)
        cek("Escape nutup baris golek-ganti",
            ed.golek("Button", "Golek", katon=True) is None, ed.kontrol)
        ed.tombol(ord("s"), CTRL)
        cek("ganti kabeh kasimpen persis ing disk",
            (proyek / "loro.jowo").read_bytes() == LORO_ANYAR.encode()
            and ed.judhul() == "loro.jowo - Jowo IDE",
            (proyek / "loro.jowo").read_bytes())
        ed.tombol(ord("j"), CTRL)   # panel weton ditutup maneh

        # Tutup tab kotor: batal (Ora) banjur tenan (Ya).
        ed.fokus(ed.kode())
        ed.tombol(END, CTRL)
        ed.ketik("# owah")
        cek("loro kotor maneh", ed.judhul().startswith("* loro"), ed.judhul())
        ed.klik_tutup_tab_aktif(td)
        ed.tunggu(lambda: ed.dialog() is not None, "dialog durung kasimpen")
        dialog = ed.dialog()
        cek("dialog modal Owahan durung kasimpen",
            dialog["teks"] == "Owahan durung kasimpen", dialog)
        ora = next(k for k in ed.kontrol if k["kelas"] == "Button"
                   and k["induk"] == dialog["hwnd"] and k["id"] == 7)
        ed.klik(ora)
        ed.tunggu(lambda: ed.dialog() is None, "dialog tutup sakwise Ora")
        cek("Ora mbatalake tutup: tab lan owahan tetep",
            len(ed.kabeh_kode()) == 3 and "# owah" in ed.isi_kode(),
            (len(ed.kabeh_kode()), repr(ed.isi_kode())))
        ed.klik_tutup_tab_aktif(td)
        ed.tunggu(lambda: ed.dialog() is not None, "dialog kapindho")
        dialog = ed.dialog()
        ya = next(k for k in ed.kontrol if k["kelas"] == "Button"
                  and k["induk"] == dialog["hwnd"] and k["id"] == 6)
        ed.klik(ya)
        ed.tunggu(lambda: ed.dialog() is None and len(ed.kabeh_kode()) == 2,
                  "tab tutup sakwise Ya")
        cek("Ya nutup tab, disk ora owah",
            (proyek / "loro.jowo").read_bytes() == LORO_ANYAR.encode()
            and ed.judhul() == "telu.jowo - Jowo IDE",
            (ed.judhul(), (proyek / "loro.jowo").read_bytes()))

        # Ukuran aksara lan gaya: piksel tenan owah.
        ed.fokus(ed.kode())
        sadurunge = ed.potret(td / "aksara1.png")
        kothak_kode = ed.kode()["kothak"]
        for _ in range(3):
            ed.tombol(ord("="), CTRL)
        sakwise = ed.potret(td / "aksara2.png")
        x1, y1, x2, y2 = kothak_kode
        beda = sum(1 for y in range(y1, min(y1 + 260, y2))
                   for x in range(x1, x2)
                   if sadurunge.getpixel((x, y)) != sakwise.getpixel((x, y)))
        cek("Ctrl+= kaping telu nggedhekake aksara (piksel owah akeh)",
            beda > 400, beda)
        for _ in range(3):
            ed.tombol(ord("-"), CTRL)
        # Pill Tema muter Glossy -> Terang -> Gelap; gaya awal saka
        # pengaturan kasimpen prefix bisa apa wae, mula klik nganti
        # papan putih (Terang), banjur nganti papan Gelap.
        padhang = None
        for _ in range(3):
            ed.klik(ed.golek("Button", "Tema", katon=True))
            padhang = ed.potret(td / "padhang.png")
            if cacah_warna(padhang, (255, 255, 255), ed.kode()["kothak"], 4) > 100000:
                break
        cek("gaya Terang: latar papan putih",
            cacah_warna(padhang, (255, 255, 255), ed.kode()["kothak"], 4)
            > 100000, cacah_warna(padhang, (255, 255, 255),
                                  ed.kode()["kothak"], 4))
        peteng = None
        for _ in range(3):
            ed.klik(ed.golek("Button", "Tema", katon=True))
            peteng = ed.potret(td / "peteng.png")
            if cacah_warna(peteng, PAPAN_PETENG, ed.kode()["kothak"], 4) > 100000:
                break
        cek("gaya Gelap bali: latar papan editor",
            cacah_warna(peteng, PAPAN_PETENG, ed.kode()["kothak"], 4) > 100000,
            cacah_warna(peteng, PAPAN_PETENG, ed.kode()["kothak"], 4))

        # Screenshot final: siji aktif, sisih katon, panel ndhelik.
        ed.klik_tab_sadurunge(td)
        cek("siji aktif kanggo screenshot final",
            ed.judhul() == "siji.jowo - Jowo IDE", ed.judhul())
        screenshot = Path(os.environ.get(
            "JOWO_EDITOR_WINDOWS_SCREENSHOT",
            dhasar.SCREENSHOT or td / "editor-jowo-wine.png"))
        gambar = ed.potret(screenshot)
        print(f"screenshot: {screenshot}")
        u, kode = ed.utama(), ed.kode()
        tab = {"kothak": (kode["kothak"][0] - 56, kode["kothak"][1] - 58,
                          kode["kothak"][2], kode["kothak"][3])}
        amba = lambda k: (k["kothak"][2] - k["kothak"][0]) * (k["kothak"][3] - k["kothak"][1])  # noqa: E731
        cek("papan tab/kode dominan ing jendela",
            amba(tab) > 0.40 * amba(u)
            and kode["kothak"][3] - kode["kothak"][1]
            > 0.60 * (u["kothak"][3] - u["kothak"][1]),
            (u["kothak"], tab["kothak"], kode["kothak"]))
        cek("piksel papan Gelap + aksen tab + bilah kahanan teal",
            cacah_warna(gambar, PAPAN_PETENG, wates=4) > 150000
            and cacah_warna(gambar, AKSEN_PETENG, wates=12) + cacah_warna(gambar, AKSEN_LAWAS, wates=12) > 80
            and cacah_warna(gambar, KAHANAN, wates=8) > 5000,
            (cacah_warna(gambar, PAPAN_PETENG, wates=4),
             cacah_warna(gambar, AKSEN_PETENG, wates=12) + cacah_warna(gambar, AKSEN_LAWAS, wates=12),
             cacah_warna(gambar, KAHANAN, wates=8)))
        # Tepi putih CLIENTEDGE lawas wis ilang saka pinggir papan.
        x1, y1, x2, y2 = kode["kothak"]
        pinggir = ([gambar.getpixel((x, y1)) for x in range(x1, x2)]
                   + [gambar.getpixel((x1, y)) for y in range(y1, y2)])
        cek("ora ana garis putih padhang ing pinggir papan kode",
            sum(1 for p in pinggir if min(p) > 200) < 20,
            sum(1 for p in pinggir if min(p) > 200))
        cek("screenshot final kasimpen",
            screenshot.is_file() and screenshot.stat().st_size > 5000,
            screenshot)
        cek("Metu resik tanpa dialog", ed.metu_resik(td) == 0, ed.p.poll())
    finally:
        ed.pateni()


def sesi_piranti(layar, td, paket, harness, prefix):
    proyek = td / "piranti"
    proyek.mkdir()
    (proyek / "rusak.jowo").write_text(
        "# rusak\niki x: utuh = 1\nnulis ora_ana\n", newline="")
    rapi_awal = "# TODO: rapikake\niki   x:utuh=1\nnulis x\n"
    rapi_asil = "# TODO: rapikake\niki x: utuh = 1\nnulis x\n"
    (proyek / "rapi.jowo").write_text(rapi_awal, newline="")
    ed = Editor(layar, paket, harness, prefix, proyek, [
        dalan_windows(proyek / "rusak.jowo"),
        dalan_windows(proyek / "rapi.jowo"),
    ])
    try:
        ed.menu_gugus(td)   # lima menu Win32 asli, dipriksa piksel-e

        # Hansip: jowo.exe jejere editor dilakokake ing latar, tanpa
        # rustc ing Wine iki, galat lan lompatan kursor tenan.
        ed.klik_menu(td, 1, 4, "Edit > Priksa Hansip")
        ed.tunggu(lambda: "Bosok! Kode mu bosok!" in ed.weton(),
                  "galat Hansip ing panel", wates=40)
        cek("Hansip galat saka jowo.exe mawa dalan:baris",
            re.search(r"rusak\.jowo:3:\d+", ed.weton())
            and "ora_ana" in ed.weton() and ed.weton_kontrol()["katon"],
            ed.weton())
        cek("kursor mlumpat menyang baris galat Hansip",
            ed.kursor().startswith("Baris 3,")
            and "Kursor dipindhah menyang baris 3" in ed.weton()
            and ed.kahanan().endswith("\\piranti\\rusak.jowo"),
            (ed.kursor(), ed.kahanan(), ed.weton()))
        cek("Hansip ora nggawe binari",
            not (proyek / "rusak.exe").exists()
            and not (proyek / "rusak").exists(), list(proyek.iterdir()))

        ed.klik_tab_sabanjure(td)
        cek("tab rapi aktif", ed.judhul() == "rapi.jowo - Jowo IDE",
            ed.judhul())
        ed.klik_menu(td, 1, 2, "Edit > Rapikake")
        ed.tunggu(lambda: "wis dirapikake" in ed.weton(),
                  "Rapikake rampung", wates=40)
        cek("Rapikake liwat jowo.exe stdin: isi persis, kotor",
            ed.isi_kode() == rapi_asil
            and ed.judhul() == "* rapi.jowo - Jowo IDE",
            (repr(ed.isi_kode()), ed.weton()))
        ed.klik_menu(td, 1, 3, "Edit > Peling")
        ed.tunggu(lambda: "J010" in ed.weton(), "Peling J010", wates=40)
        cek("Peling J010 ing panel lan kursor mlumpat",
            "<stdin>:1:3" in ed.weton() and ed.kursor() == "Baris 1, kolom 3",
            (ed.weton(), ed.kursor()))

        # Bangun tanpa rustc Windows: backend asli gawan (Tahap 4D)
        # tetep bisa kompile, binari digawe, owahan ora ilang.
        ed.klik(ed.golek("Button", "Bangun", katon=True))
        ed.tunggu(lambda: "Kode weton: 0" in ed.weton(),
                  "kompile tanpa rustc kasil")
        cek("Bangun tanpa rustc kasil backend asli",
            "Kode weton: 0" in ed.weton()
            and ed.isi_kode() == rapi_asil, ed.weton())
        cek("binari kompile digawe tanpa rustc",
            (proyek / "rapi.exe").exists(), list(proyek.iterdir()))
        ed.fokus(ed.kode())
        ed.tombol(ord("s"), CTRL)
        cek("asil Rapikake kasimpen persis",
            (proyek / "rapi.jowo").read_bytes() == rapi_asil.encode()
            and ed.judhul() == "rapi.jowo - Jowo IDE",
            (proyek / "rapi.jowo").read_bytes())
        cek("Metu resik sesi piranti", ed.metu_resik(td) == 0, ed.p.poll())
    finally:
        ed.pateni()


def main():
    layar = Layar()
    try:
        with tempfile.TemporaryDirectory(prefix="jowo-editor-windows-") as t:
            td = Path(t)
            paket, harness = bangun(td)
            # Prefix khusus rangkaian iki ing ~/.cache, dudu /tmp
            # (prefix Wine atusan MB; tmpfs cilik kebak lan wineboot
            # gagal "No space left") lan dudu prefix bebarengan uji
            # liya (sisa prosese melu katon ing EnumWindows).
            prefix = Path(os.environ.get(
                "JOWO_EDITOR_WINEPREFIX",
                Path.home() / ".cache" / "jowo-editor-windows-uji"
                / "wineprefix"))
            prefix.parent.mkdir(parents=True, exist_ok=True)

            def pateni_server():
                server = Path(WINE).parent / "wineserver64"
                prentah = ([str(server), "-k"] if server.exists()
                           else ["wineserver", "-k"])
                subprocess.run(prentah, capture_output=True,
                               env=dict(ENV, WINEPREFIX=str(prefix),
                                        WINEDEBUG="-all"))
                time.sleep(0.6)

            pateni_server()   # sisa mlaku sadurunge, yen ana
            try:
                sesi_edit(layar, td, paket, harness, prefix)
                sesi_piranti(layar, td, paket, harness, prefix)
            finally:
                pateni_server()
    finally:
        layar.tutup()
    print(f"editor_windows: {dhasar.CACAH} pamriksa lulus "
          "(cross-compile + Wine/Xvfb prefix khusus, dudu PC Windows/"
          "Winlator; kompile ing Windows tetep butuh rustc gnu)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
