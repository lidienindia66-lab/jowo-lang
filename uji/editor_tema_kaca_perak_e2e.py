#!/usr/bin/env python3
"""
USANG sejak v0.19.0: suite ini mengunci tema Glossy/Terang/Gelap IDE v0.18.2. IDE baru Hitam Perak (5 tema, satu button Tema, mode Otomatis|HTML/CSS|Native) diuji uji/ide_jowo_0190_e2e.py; suite ini TIDAK lagi dijalankan uji/kabeh.py.

Regresi tema Glossy/Terang/Gelap IDE Jowo v0.18.2 (nama berkas lama dipertahankan untuk runner) (Linux Xvfb + Windows/Wine).

Pakai:
  python3 uji/editor_tema_kaca_perak_e2e.py [jalur-jowo]
      [--screenshot JALUR.png | --screenshot-dir WADHAH]
      [--tanpa-linux] [--tanpa-windows] [--statis]

Yang dibuktikan, tanpa koordinat tetap dan tanpa mengunci palet persis:
- Menu Tampilan punya pilihan berlabel persis "Gaya: Glossy".
  Posisi item (termasuk bila di submenu Tema) dibaca dari
  ide-jowo/inti.jowo (+ tampilan.jowo, src/data.jowo), lalu dipilih sungguhan dengan klik
  judul menu + panah + Enter, persis pengguna papan ketik. Tema lama
  yang masuk akal diterima: item eksplisit peteng/gelap + padhang/
  terang, ATAU satu item toggle "Ganti gaya peteng/padhang" yang
  sudah ada; dari Glossy harus bisa kembali ke gelap DAN terang.
- Tema tersimpan antarjalan: HOME/XDG (Linux) dan HOME/APPDATA +
  prefix Wine (Windows) diarahkan ke wadah sementara yang sama untuk
  tiga kali jalan. Jalan ke-2 harus langsung Glossy tanpa klik,
  jalan ke-3 harus langsung tema terakhir yang dipilih. Berkas
  pengaturan yang berubah di HOME ikut dipindai (nilai terbaca
  kaca/perak/tema/gaya diharapkan; bukti utama tetap visual).
- Bantuan tidak kosong: isi sumber (cerita kenapa Jowo dibuat,
  perjalanan nama, Hansip, mulai belajar) dan dialognya sungguhan
  dibuka di kedua platform. Versi diterima v0.18.0 atau lebih baru,
  tidak dikunci membabi buta ke satu versi.
- Kontras/teks penting dari piksel: papan kode, penjelajah, dan
  bilah menu harus punya teks yang kontras terhadap latarnya di
  setiap tema; Glossy adalah kaca gelap glossy berpinggir perak
  (konsep pengguna: glossy hampir transparan, tombol perak menyala
  dalam lingkaran hitam kecil; di Xvfb/proot tanpa compositor alpha
  digambar di atas gelap) — jadi yang dibuktikan: latar netral
  berchroma rendah, sorotan perak, lingkaran hitam kecil menyolok,
  dan berbeda nyata dari gelap maupun terang biasa. Varian latar
  perak terang juga diterima bila implementasi berubah arah.
- Sidebar penjelajah dan panel keluaran terbuka berisi berkas/teks
  sungguhan (proyek tiga berkas + Hansip), di screenshot
  1180x760 dan 1024x640, Linux Xvfb dan Windows/Wine.

Screenshot disimpan sebagai tema-glossy-{linux,windows}-
{1180x760,1024x640}.png (+ -bantuan.png) di --screenshot-dir, atau
wadah sementara bila tidak diberikan (jalurnya dicetak).

Keterbatasannya: Windows di sini cross-compile + Wine/Xvfb prefix khusus,
BUKAN PC Windows dan BUKAN Winlator; di Winlator tema harus dibuktikan
lagi di HP (Win32 sama, tetapi ukuran jendela dan penyimpanan
pengaturan di profil Winlator belum terbukti). Tanpa Xvfb/ffmpeg/PIL/
GTK3 bagian Linux DILEWATI jelas; tanpa toolchain Windows/Wine bagian
Windows DILEWATI jelas; pemeriksaan sumber selalu jalan.

Asumsi koordinasi implementasi (ditulis supaya tidak ditebak diam-diam):
label persis "Gaya: Glossy" di menu Tampilan (boleh submenu),
pengaturan persisten di bawah HOME/XDG di Linux dan profil pengguna/
APPDATA (atau HOME) di Windows.
Bila label belum ada, suite tetap menjalankan smoke harness tema lama
lalu gagal dengan sebab persis itu.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

# Argumen suite ini dibuang dari sys.argv SEBELUM gui_native_e2e
# mengurai argv-nya sendiri ([jalur-jowo] [--screenshot JALUR]).
SHOT_DIR = os.environ.get("JOWO_TEMA_KACA_PERAK_SCREENSHOT_DIR")
SHOT_AWALAN = "tema-glossy"
TANPA_LINUX = "--tanpa-linux" in sys.argv
TANPA_WINDOWS = "--tanpa-windows" in sys.argv
STATIS = "--statis" in sys.argv
_argv = []
_i = 1
while _i < len(sys.argv):
    _a = sys.argv[_i]
    if _a == "--screenshot-dir" and _i + 1 < len(sys.argv):
        SHOT_DIR = sys.argv[_i + 1]
        _i += 2
    elif _a in ("--tanpa-linux", "--tanpa-windows", "--statis"):
        _i += 1
    else:
        _argv.append(_a)
        _i += 1
sys.argv = [sys.argv[0]] + _argv

sys.path.insert(0, str(Path(__file__).resolve().parent))
import editor_e2e as ed  # noqa: E402
import gui_native_e2e as dhasar  # noqa: E402

ROOT, cek = dhasar.ROOT, dhasar.cek
RETURN, ESC, CTRL = dhasar.RETURN, dhasar.ESC, dhasar.CTRL
NGISOR, TENGEN = 0xff54, 0xff53
MASALAH = []


def cek_lembut(nama, syarat, detail=""):
    """Pemeriksaan sumber: kegagalan dicatat dan dilaporkan di akhir,
    supaya smoke harness tetap jalan dan sebabnya persis."""
    if syarat:
        print("OK", nama)
    else:
        print("GAGAL", nama, detail)
        MASALAH.append(f"{nama}: {detail}")
    return bool(syarat)


# ---------- Menu dibaca dari sumber, bukan ditebak ----------

def urai_menu(sumber):
    """Item menu editor menurut urutan sumber, tanpa pemisah (panah
    papan ketik memang melompatinya). Mengembalikan menu atas dan
    item per induk: {induk: [(id, label), ...]}."""
    pola = re.compile(
        r'gui\.(menu_tumindak|menu)\("([^"]+)",\s*"([^"]+)",\s*'
        r'"((?:[^"\\]|\\.)*)"')
    ndhuwur, item = [], {}
    for m in pola.finditer(sumber):
        jinising, induk, id_, label = m.groups()
        label = label.strip()
        if jinising == "menu" and induk == "bilah":
            ndhuwur.append((id_, label))
        else:
            item.setdefault(induk, []).append((id_, label))
    return ndhuwur, item


def dalan_item(item, induk, id_):
    """Langkah papan ketik dari judul Tampilan ke satu item, termasuk
    bila itemnya di submenu (ngisor ke submenu, tengen, ngisor lagi)."""
    for i, (id_item, _label) in enumerate(item.get(induk, [])):
        if id_item == id_:
            return [("ngisor", i + 1)]
    for i, (id_sub, _label) in enumerate(item.get("menu_tampilan", [])):
        for j, (id_item, _l) in enumerate(item.get(id_sub, [])):
            if id_item == id_:
                return [("ngisor", i + 1), ("tengen",), ("ngisor", j + 1)]
    return None


def golek_item(item, induk, cocok):
    for id_, label in item.get(induk, []):
        if cocok(label):
            return id_, label, dalan_item(item, induk, id_)
    for id_sub, _ in item.get("menu_tampilan", []):
        for id_, label in item.get(id_sub, []):
            if cocok(label):
                return id_, label, dalan_item(item, id_sub, id_)
    return None


class Menu:
    def __init__(self, sumber):
        self.ndhuwur, self.item = urai_menu(sumber)
        self.judhul = [label for _id, label in self.ndhuwur]

    def indeks(self, label):
        return self.judhul.index(label) if label in self.judhul else -1

    def tampilan(self, cocok):
        return golek_item(self.item, "menu_tampilan", cocok)

    def ing(self, induk, cocok):
        for i, (id_, label) in enumerate(self.item.get(induk, [])):
            if cocok(label):
                return i, label
        return -1, ""


def priksa_sumber():
    oyod = ROOT / "ide-jowo"
    berkas = ["inti.jowo", "tampilan.jowo", "src/data.jowo",
              "src/kahanan.jowo", "src/aksi.jowo", "src/logika.jowo"]
    cek_lembut("struktur IDE inti/tampilan/src/data ana, utama lawas ilang",
               all((oyod / b).is_file() for b in berkas)
               and not (oyod / "utama.jowo").exists(), berkas)
    sumber = "\n".join((oyod / b).read_text(encoding="utf-8")
                       for b in berkas)
    menu = Menu(sumber)
    cek_lembut("menu atas Berkas/Edit/Jalan/Tampilan/Bantuan",
               menu.judhul == ["Berkas", "Edit", "Jalan", "Tampilan",
                               "Bantuan"], menu.judhul)
    kaca_persis = menu.tampilan(
        lambda l: l in ("Gaya: Glossy", "Tema Glossy")
        or l.startswith("Gaya: Glossy ")
        or l.startswith("Tema Glossy "))
    # Label final v0.18.1 "Gaya: Glossy" sejajar Gaya: Peteng/
    # Padhang lan dokumentasi; label longgar sing mung ngemot
    # Glossy tetep dilakokake nanging ora dianggep persis.
    kaca = kaca_persis or menu.tampilan(lambda l: "Glossy" in l)
    isi_tampilan = [label for _id, label in menu.item.get("menu_tampilan", [])]
    cek_lembut('menu Tampilan ana label persis "Gaya: Glossy"',
               kaca_persis is not None,
               f"label Glossy saiki: {kaca[1] if kaca else None!r}; "
               f"item Tampilan: {isi_tampilan}")
    peteng = menu.tampilan(lambda l: l == "Gaya: Gelap")
    padhang = menu.tampilan(lambda l: l == "Gaya: Terang")
    ganti = None
    cek_lembut("gaya Gelap+Terang eksplisit ing menu Tampilan",
               bool((peteng and padhang) or ganti),
               f"peteng={peteng} padhang={padhang} ganti={ganti} "
               f"item={isi_tampilan}")
    versi = re.findall(r"IDE Jowo v[0-9.]+", sumber)
    cek_lembut("Bantuan versi v0.18.0 utawa luwih anyar (ora dikunci persis)",
               bool(re.search(r"IDE Jowo v0\.(?:1[89]|[2-9]\d)\.\d+", sumber)),
               versi)
    wajib = ["Bantuan / Tentang Jowo", "Jowo, ditempa kaya wojo",
             "KENAPA JOWO DIBUAT", "Jawascript", "Wojo", "Hansip",
             "MULAI BELAJAR", "jowo hansip", "nganggo trapan"]
    cek_lembut("Bantuan isi lengkap ora kosong",
               all(w in sumber for w in wajib)
               and 'gui.dialog_pesen("utama", "Bantuan / Tentang Jowo",'
               in sumber and "data_editor.teks_bantuan()" in sumber,
               [w for w in wajib if w not in sumber])
    return menu, kaca, peteng, padhang, ganti


# ---------- Metrik piksel generik (tanpa palet ajeg) ----------

def _lum(p):
    return 0.2126 * p[0] + 0.7152 * p[1] + 0.0722 * p[2]


def _persentil(urut, q):
    return urut[min(len(urut) - 1, max(0, int(q * len(urut))))]


def metrik(gambar, kothak):
    x1, y1, x2, y2 = kothak
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(gambar.width, x2), min(gambar.height, y2)
    lum, kroma = [], []
    ireng = perak = jenuh = 0
    for y in range(y1, y2, 2):
        for x in range(x1, x2, 2):
            p = gambar.getpixel((x, y))
            l, c = _lum(p), max(p) - min(p)
            lum.append(l)
            kroma.append(c)
            ireng += l < 22 and max(p) < 38
            perak += l > 165 and c < 30
            jenuh += c > 60
    lum.sort()
    kroma.sort()
    tengah = _persentil(lum, 0.5)
    # Teks = piksel sing adoh saka latar (median); kontras WCAG
    # kira-kira antarane median latar lan median teks sisih adoh.
    teks = [l for l in lum if abs(l - tengah) > 60]
    kontras = 1.0
    if teks and 0.001 < len(teks) / len(lum) < 0.45:
        teks.sort()
        l_teks = _persentil(teks, 0.5)
        hi, lo = max(tengah, l_teks), min(tengah, l_teks)
        kontras = ((hi / 255) ** 2.2 + 0.05) / ((lo / 255) ** 2.2 + 0.05)
    n = max(1, len(lum))
    return {"tengah": tengah, "kroma": _persentil(kroma, 0.5),
            "ireng": ireng / n, "perak": perak / n, "jenuh": jenuh / n,
            "teks": len(teks) / n, "kontras": kontras}


def beda(g1, g2, kothak=None):
    x1, y1, x2, y2 = kothak or (0, 0, min(g1.width, g2.width),
                                min(g1.height, g2.height))
    beda_cacah = gunggung = 0
    for y in range(y1, min(y2, g1.height, g2.height), 3):
        for x in range(x1, min(x2, g1.width, g2.width), 3):
            gunggung += 1
            beda_cacah += max(abs(a - b) for a, b in
                              zip(g1.getpixel((x, y)), g2.getpixel((x, y)))) > 30
    return beda_cacah / max(1, gunggung)


def rata_beda(g1, g2, kothak):
    x1, y1, x2, y2 = kothak
    gunggung = cacah = 0
    for y in range(y1, min(y2, g1.height, g2.height), 3):
        for x in range(x1, min(x2, g1.width, g2.width), 3):
            cacah += 1
            gunggung += max(abs(a - b) for a, b in
                            zip(g1.getpixel((x, y)), g2.getpixel((x, y))))
    return gunggung / max(1, cacah)


def wilayah(gambar, kode=None, sisih=None, windows=False):
    w, h = gambar.width, gambar.height
    # Windows: menu native + ruang ndhuwur 26px nggeser sirah/pill
    # mudhun; wilayah pill ngetutake tata letak tenan.
    geser = 32 if windows else 6
    return {
        "menu": (0, 0, w, 52 + geser),
        "aktivitas": (0, 52 + geser, w, 108 + geser),
        "sisih": sisih or (0, 108 + geser, 232, h - 28),
        "kode": kode or (300, 200, w - 110, h - 190),
        "panel": (232, h - 175, w - 10, h - 28),
        "kahanan": (0, h - 28, w, h),
    }


def klasifikasi(gambar, kode=None):
    m = metrik(gambar, wilayah(gambar, kode=kode)["kode"])
    if m["tengah"] < 85 and m["kroma"] >= 25:
        return "glossy", m
    if m["tengah"] < 85:
        return "peteng", m
    if m["tengah"] > 140:
        return "padhang/kaca", m
    return "tengah", m


def priksa_kontras(jeneng, gambar, kode=None, sisih=None):
    wil = wilayah(gambar, kode=kode, sisih=sisih, windows="Windows" in jeneng)
    asil = {}
    for bageyan, wates in (("kode", 3.5), ("sisih", 3.0), ("aktivitas", 3.0)):
        m = metrik(gambar, wil[bageyan])
        asil[bageyan] = m
        cek(f"{jeneng}: teks {bageyan} kontras lan katon",
            m["kontras"] >= wates and m["teks"] > 0.003,
            {k: round(v, 3) for k, v in m.items()})
    return asil


def priksa_peteng(jeneng, gambar, kode=None, sisih=None):
    jinising, m = klasifikasi(gambar, kode)
    cek(f"{jeneng}: tema Gelap tenan (latar kode peteng)",
        jinising == "peteng", {k: round(v, 3) for k, v in m.items()})
    priksa_kontras(jeneng, gambar, kode, sisih)
    return gambar


def priksa_padhang(jeneng, gambar, peteng_gambar, kode=None, sisih=None):
    jinising, m = klasifikasi(gambar, kode)
    cek(f"{jeneng}: tema Terang tenan (latar kode padhang)",
        jinising == "padhang/kaca" and m["tengah"] > 175,
        {k: round(v, 3) for k, v in m.items()})
    cek(f"{jeneng}: Terang beda nyata saka Gelap",
        beda(gambar, peteng_gambar) > 0.25, round(beda(gambar, peteng_gambar), 3))
    priksa_kontras(jeneng, gambar, kode, sisih)
    return gambar


def priksa_kaca(jeneng, gambar, peteng_gambar, padhang_gambar=None,
                kode=None, sisih=None):
    """Glossy v0.18.2: kaca teal gelap berlapis, pill perak terang,
    Jalan teal menyala; beda nyata saka Gelap lan Terang."""
    wil = wilayah(gambar, kode=kode, sisih=sisih, windows="Windows" in jeneng)
    m_kode = metrik(gambar, wil["kode"])
    m_sisih = metrik(gambar, wil["sisih"])
    m_akt = metrik(gambar, wil["aktivitas"])
    print(f"metrik {jeneng}: kode={ {k: round(v, 3) for k, v in m_kode.items()} } "
          f"sisih={ {k: round(v, 3) for k, v in m_sisih.items()} } "
          f"pill_perak={m_akt['perak']:.3f} pill_jenuh={m_akt['jenuh']:.3f}")
    cek(f"{jeneng}: Glossy teal gelap (latar kode peteng, kroma teal dhuwur)",
        m_kode["tengah"] < 110 and m_kode["kroma"] > 22,
        (round(m_kode["tengah"], 1), round(m_kode["kroma"], 1)))
    cek(f"{jeneng}: pill perak terang + aksen teal katon",
        m_akt["perak"] > 0.06 and m_akt["jenuh"] > 0.015,
        (round(m_akt["perak"], 3), round(m_akt["jenuh"], 3)))
    beda_sirah = max(beda(gambar, peteng_gambar, wil["menu"]),
                     beda(gambar, peteng_gambar, wil["aktivitas"]),
                     beda(gambar, peteng_gambar, wil["sisih"]))
    cek(f"{jeneng}: Glossy beda nyata saka Gelap",
        beda(gambar, peteng_gambar) > 0.015 and beda_sirah > 0.07,
        (round(beda(gambar, peteng_gambar), 3), round(beda_sirah, 3)))
    if padhang_gambar is not None:
        cek(f"{jeneng}: Glossy beda saka Terang biyasa",
            beda(gambar, padhang_gambar) > 0.08,
            round(beda(gambar, padhang_gambar), 3))
    cek(f"{jeneng}: pewarnaan sintaks isih katon ing kode",
        m_kode["jenuh"] > 0.002, round(m_kode["jenuh"], 4))
    priksa_kontras(jeneng, gambar, kode, sisih)
    return gambar


# ---------- Screenshot ----------

class Potret:
    def __init__(self, td):
        if dhasar.SCREENSHOT:
            self.wadhah = dhasar.SCREENSHOT.parent
            self.awalan = dhasar.SCREENSHOT.stem
        elif SHOT_DIR:
            self.wadhah = Path(SHOT_DIR).expanduser().resolve()
            self.awalan = SHOT_AWALAN
        else:
            self.wadhah = td / "screenshot-tema-glossy"
            self.awalan = SHOT_AWALAN
        self.wadhah.mkdir(parents=True, exist_ok=True)

    def simpen(self, gambar, jeneng):
        tujuan = self.wadhah / f"{self.awalan}-{jeneng}.png"
        gambar.save(tujuan)
        print(f"screenshot: {tujuan} ({gambar.width}x{gambar.height}, "
              f"{tujuan.stat().st_size} bita)")
        cek(f"screenshot {jeneng} ana isine", tujuan.stat().st_size > 8000,
            tujuan.stat().st_size)
        return tujuan


# ---------- Berkas pengaturan ----------

def potret_berkas(oyod):
    asil = {}
    if not oyod or not Path(oyod).is_dir():
        return asil
    for p in Path(oyod).rglob("*"):
        try:
            if p.is_file() and not p.is_symlink():
                st = p.stat()
                asil[str(p)] = (st.st_size, st.st_mtime_ns)
        except OSError:
            pass
    return asil


def golek_token(oyod, sadurunge):
    """Berkas anyar/owah ing ngisor oyod sing isine nyebut tema."""
    kuat, lemah, owah = [], [], []
    for dalan, tandha in potret_berkas(oyod).items():
        if sadurunge.get(dalan) == tandha:
            continue
        owah.append(dalan)
        p = Path(dalan)
        try:
            if p.stat().st_size > 2_000_000:
                continue
            isi = p.read_bytes().decode("utf-8", "ignore")
        except OSError:
            continue
        if re.search(r"glossy", isi, re.I):
            kuat.append(dalan)
        elif re.search(r"tema|theme|gaya|terang|gelap|peteng|padhang", isi, re.I):
            lemah.append(dalan)
    return kuat, lemah, owah


# ---------- Proyek isi ----------

UTAMA = '''# Kasir toko cilik — IDE Jowo Glossy
# Ngetung blanja, diskon, lan susuk.
nganggo sistem

wangun Barang:
    jeneng: tulisan
    rega: utuh
    cacah: utuh

fungsi gunggung(dhaptar_blanja: &dhaptar<Barang>) -> utuh:
    iki total = 0
    kanggo b ing dhaptar_blanja:
        total = total + b.rega * b.cacah
    mbalekake total

fungsi diskon(total: utuh) -> utuh:
    yen total >= 200000 lan bener:
        mbalekake total * 10 / 100
    yen total >= 100000:
        mbalekake total * 5 / 100
    mbalekake 0

iki beras = Barang { jeneng: "Beras 5 kg", rega: 68000, cacah: 2 }
iki gula = Barang { jeneng: "Gula pasir", rega: 17500, cacah: 3 }
iki lenga = Barang { jeneng: "Lenga goreng", rega: 42000, cacah: 1 }
iki blanja = [beras, gula, lenga]

iki total = gunggung(&blanja)
iki potongan = diskon(total)
nulis "Gunggung :", total
nulis "Diskon   :", potongan
nulis "Kudu bayar:", total - potongan
'''


def gawe_proyek(td, jeneng):
    proyek = td / jeneng
    (proyek / "src").mkdir(parents=True)
    (proyek / "inti.jowo").write_text(UTAMA, encoding="utf-8")
    (proyek / "tampilan.jowo").write_text(
        "# Tampilan\nfungsi judhul() -> tulisan:\n"
        '    mbalekake "Kasir"\n')
    (proyek / "src" / "data.jowo").write_text(
        "# Data\nfungsi rega_dhasar() -> utuh:\n"
        "    mbalekake 1000\n")
    (proyek / "README.md").write_text("# Toko\n")
    return proyek


# ---------- Linux Xvfb ----------

_X = dhasar._X


def geometri(layar, w):
    oyod, x, y = dhasar.ctypes.c_ulong(), dhasar.ctypes.c_int(), dhasar.ctypes.c_int()
    jembar, dhuwur = dhasar.ctypes.c_uint(), dhasar.ctypes.c_uint()
    pinggir, jero = dhasar.ctypes.c_uint(), dhasar.ctypes.c_uint()
    _X.XGetGeometry(dhasar.ctypes.c_void_p(layar.d), dhasar.ctypes.c_ulong(w),
                    dhasar.ctypes.byref(oyod), dhasar.ctypes.byref(x),
                    dhasar.ctypes.byref(y), dhasar.ctypes.byref(jembar),
                    dhasar.ctypes.byref(dhuwur), dhasar.ctypes.byref(pinggir),
                    dhasar.ctypes.byref(jero))
    return x.value, y.value, jembar.value, dhuwur.value


def jendela_editor(layar):
    cocok = [(w, j) for w, j in layar.jendela() if j.endswith("Jowo IDE")]
    return cocok[-1] if cocok else (None, "")


def owahi_ukuran(layar, jembar, dhuwur):
    w, _judhul = jendela_editor(layar)
    cek("jendela editor ana kanggo diowahi ukurane", w is not None,
        layar.jendela())
    _X.XResizeWindow(dhasar.ctypes.c_void_p(layar.d),
                     dhasar.ctypes.c_ulong(w), jembar, dhuwur)
    _X.XFlush(dhasar.ctypes.c_void_p(layar.d))
    time.sleep(0.9)
    x, y, j, d = geometri(layar, w)
    cek(f"jendela Linux {jembar}x{dhuwur} tenan",
        abs(j - jembar) <= 2 and abs(d - dhuwur) <= 2, (x, y, j, d))
    return x, y, j, d


def potret_linux(layar, td, jeneng="layar.png"):
    from PIL import Image
    gambar = Image.open(layar.gambar(td / jeneng)).convert("RGB")
    w, _ = jendela_editor(layar)
    x, y, j, d = geometri(layar, w)
    return gambar.crop((x, y, x + j, y + d))


def pusat_menu(gambar):
    """Pusat judhul menu ing header glossy: logo+judhul+versi kiwa,
    menu tengah x~240-560 y12-38, pencarian tengen. Gugus teks ing
    wilayah menu wae, median baris nglawan gradasi."""
    w = gambar.width
    x_awal, x_akhir = 280, min(w - 320, 640)
    median_baris = []
    for y in range(10, 40):
        lum = sorted(_lum(gambar.getpixel((x, y)))
                     for x in range(x_awal, x_akhir, 2))
        median_baris.append(_persentil(lum, 0.5))
    kolom = []
    for x in range(x_awal, x_akhir):
        cacah = sum(1 for i, y in enumerate(range(10, 40))
                    if abs(_lum(gambar.getpixel((x, y))) - median_baris[i]) > 65)
        if cacah >= 3:
            kolom.append(x)
    gugus = []
    for x in kolom:
        if gugus and x - gugus[-1][-1] <= 9:
            gugus[-1].append(x)
        else:
            gugus.append([x])
    return [((g[0] + g[-1]) // 2, 25) for g in gugus if g[-1] - g[0] >= 7]


def klik_dalan_linux(layar, pusat, indeks_menu, dalane):
    ed.fokus_editor(layar)
    layar.klik(*pusat[indeks_menu])
    time.sleep(0.45)
    for langkah in dalane:
        if langkah[0] == "tengen":
            layar.tombol(TENGEN)
            time.sleep(0.35)
        else:
            for _ in range(langkah[1]):
                layar.tombol(NGISOR)
                time.sleep(0.12)
    layar.tombol(RETURN)
    time.sleep(0.85)


def miwiti_linux(layar, binari, proyek, omah):
    berkas = [str(proyek / n) for n in ("inti.jowo", "tampilan.jowo",
                                        "src/data.jowo")]
    p = ed.miwiti_editor(
        layar, binari, proyek, tuple(berkas), HOME=str(omah),
        XDG_CONFIG_HOME=str(omah / ".config"),
        XDG_DATA_HOME=str(omah / ".local" / "share"),
        XDG_CACHE_HOME=str(omah / ".cache"), JOWO_BIN=str(ed.JOWO))
    cek("editor Linux katon", layar.fokus("inti.jowo - Jowo IDE") is not None,
        layar.jendela())
    time.sleep(0.8)
    return p


def tutup_linux(layar, p):
    _w, judhul = jendela_editor(layar)
    ed.nutup_jendela(layar, judhul)
    try:
        kode = p.wait(timeout=10)
    except subprocess.TimeoutExpired:
        ed.mandheg(p)
        raise AssertionError(f"editor Linux ora metu saka {judhul!r}: "
                             f"{layar.jendela()}")
    cek("editor Linux metu resik (pengaturan kasimpen sadurunge metu)",
        kode == 0, kode)


def bantuan_linux(layar, td, pusat, menu, potret):
    indeks, _label = menu.ing("menu_pitulung",
                              lambda l: l.startswith("Bantuan / Tentang"))
    klik_dalan_linux(layar, pusat, menu.indeks("Bantuan"),
                     [("ngisor", indeks + 1)])
    w = layar.fokus("Bantuan / Tentang Jowo", wates=6)
    cek("dialog Bantuan Linux katon", w is not None, layar.jendela())
    time.sleep(0.7)
    x, y, j, d = geometri(layar, w)
    from PIL import Image
    gambar = Image.open(layar.gambar(td / "bantuan-linux.png")).convert("RGB")
    dialog = gambar.crop((x, y, x + j, y + d))
    m = metrik(dialog, (8, 30, j - 8, d - 44))
    potret.simpen(dialog, "linux-bantuan")
    cek("dialog Bantuan Linux ora kosong (teks katon, ukuran cukup)",
        j > 320 and d > 220 and m["teks"] > 0.01 and m["kontras"] >= 2.5,
        (j, d, {k: round(v, 3) for k, v in m.items()}))
    for tumindak in ("enter", "escape", "klik"):
        if tumindak == "enter":
            layar.tombol(RETURN)
        elif tumindak == "escape":
            layar.tombol(ESC)
        else:
            layar.klik(x + j - 56, y + d - 24)
        time.sleep(0.6)
        if not any(judhul == "Bantuan / Tentang Jowo"
                   for _w, judhul in layar.jendela()):
            break
    cek("dialog Bantuan Linux bisa ditutup, editor isih urip",
        not any(judhul == "Bantuan / Tentang Jowo"
                for _w, judhul in layar.jendela())
        and jendela_editor(layar)[0] is not None, layar.jendela())


def uji_linux(td, menu, kaca, peteng, padhang, ganti, potret):
    if not shutil.which("Xvfb") or not shutil.which("ffmpeg"):
        print("LEWATI tema Linux: Xvfb utawa ffmpeg ora ana")
        return
    pustaka = subprocess.run(["ldconfig", "-p"], text=True,
                             capture_output=True).stdout
    if "libgtk-3.so.0" not in pustaka:
        print("LEWATI tema Linux: GTK3 ora ana")
        return
    try:
        import PIL  # noqa: F401
    except ImportError:
        print("LEWATI tema Linux: PIL ora ana")
        return
    if not ed.JOWO.is_file():
        print(f"LEWATI tema Linux: binari jowo durung ana ing {ed.JOWO}")
        return
    binari = dhasar.kompile(ROOT / "ide-jowo/inti.jowo",
                           td / "editor_jowo")
    proyek = gawe_proyek(td, "proyek-linux")
    omah = td / "omah-linux"
    omah.mkdir()
    sadurunge = potret_berkas(omah)
    layar = dhasar.Layar(ukuran=(1280, 820))
    pusat = [(262, 25), (312, 25), (362, 25), (425, 25), (505, 25)]
    try:
        # --- Jalan 1: peteng -> (panel isi) -> Glossy -> metu ---
        p = miwiti_linux(layar, binari, proyek, omah)
        try:
            owahi_ukuran(layar, 1180, 760)
            gambar = potret_linux(layar, td, "linux-awal.png")
            ketemu = pusat_menu(gambar)
            cek("limang judhul menu katon ing 1180x760", len(ketemu) == 5,
                ketemu)
            if len(ketemu) == 5:
                pusat = ketemu
            jinising, _m = klasifikasi(gambar)
            print(f"tema awal Linux (HOME anyar): {jinising}")
            if peteng:
                klik_dalan_linux(layar, pusat, menu.indeks("Tampilan"),
                                 peteng[2])
            elif jinising != "peteng" and ganti:
                for _ in range(3):
                    klik_dalan_linux(layar, pusat, menu.indeks("Tampilan"),
                                     ganti[2])
                    if klasifikasi(potret_linux(layar, td, "linux-ganti.png"))[0] \
                            == "peteng":
                        break
            gambar_peteng = potret_linux(layar, td, "linux-peteng.png")
            priksa_peteng("Linux 1180x760", gambar_peteng)
            # Panel weton diisi Hansip tenan: sidebar + panel terbuka
            # berisi, dudu kothak kosong, kanggo screenshot tema.
            indeks_hansip, _ = menu.ing("menu_edit",
                                        lambda l: "Hansip" in l)
            sadurunge_panel = gambar_peteng
            klik_dalan_linux(layar, pusat, menu.indeks("Edit"),
                             [("ngisor", indeks_hansip + 1)])
            # Hansip mlaku ing latar: enteni panel-e isi tenan,
            # dudu turu ajeg sing rapuh ing mesin alon.
            gambar = m_panel = wil = None
            for _ in range(20):
                time.sleep(0.7)
                gambar = potret_linux(layar, td, "linux-panel.png")
                wil = wilayah(gambar)
                m_panel = metrik(gambar, wil["panel"])
                if beda(gambar, sadurunge_panel, wil["panel"]) > 0.02 \
                        and m_panel["teks"] > 0.004:
                    break
            cek("Linux panel weton terbuka berisi asil Hansip",
                beda(gambar, sadurunge_panel, wil["panel"]) > 0.02
                and m_panel["teks"] > 0.004 and m_panel["kontras"] >= 3.0,
                {k: round(v, 3) for k, v in m_panel.items()})
            m_sisih = metrik(gambar, wil["sisih"])
            cek("Linux penjelajah terbuka berisi berkas proyek",
                m_sisih["teks"] > 0.01 and m_sisih["kontras"] >= 3.0,
                {k: round(v, 3) for k, v in m_sisih.items()})
            if not kaca:
                # Smoke harness tema lama: ukuran cilik + Bantuan,
                # banjur gagal ing pungkasan mawa sebab persis.
                owahi_ukuran(layar, 1024, 640)
                cilik = potret_linux(layar, td, "linux-cilik.png")
                cek("smoke Linux 1024x640 menu isih limang",
                    len(pusat_menu(cilik)) == 5, pusat_menu(cilik))
                potret.simpen(cilik, "linux-1024x640-peteng-smoke")
                owahi_ukuran(layar, 1180, 760)
                bantuan_linux(layar, td, pusat, menu, potret)
                tutup_linux(layar, p)
                p = None
                return
            klik_dalan_linux(layar, pusat, menu.indeks("Tampilan"), kaca[2])
            gambar_kaca = potret_linux(layar, td, "linux-kaca.png")
            priksa_kaca("Linux 1180x760", gambar_kaca, gambar_peteng)
            potret.simpen(gambar_kaca, "linux-1180x760")
            owahi_ukuran(layar, 1024, 640)
            cilik = potret_linux(layar, td, "linux-kaca-cilik.png")
            cek("Linux Glossy 1024x640 menu ora kepotong",
                len(pusat_menu(cilik)) == 5, pusat_menu(cilik))
            priksa_kaca("Linux 1024x640", cilik, gambar_peteng.crop(
                (0, 0, 1024, 640)))
            m_sisih = metrik(cilik, wilayah(cilik)["sisih"])
            m_panel = metrik(cilik, wilayah(cilik)["panel"])
            cek("Linux 1024x640 penjelajah + panel isih berisi",
                m_sisih["teks"] > 0.008 and m_panel["teks"] > 0.003,
                (round(m_sisih["teks"], 4), round(m_panel["teks"], 4)))
            potret.simpen(cilik, "linux-1024x640")
            owahi_ukuran(layar, 1180, 760)
            bantuan_linux(layar, td, pusat, menu, potret)
            tutup_linux(layar, p)
            p = None
        finally:
            if p is not None:
                ed.mandheg(p)
        kuat, lemah, owah = golek_token(omah, sadurunge)
        print(f"berkas pengaturan Linux owah: {owah}; token tema: "
              f"kuat={kuat} lemah={lemah}")
        cek("pengaturan tema kasimpen ing HOME/XDG sauntara",
            bool(kuat or lemah), owah)

        # --- Jalan 2: langsung Glossy, bali Terang, bali Gelap ---
        p = miwiti_linux(layar, binari, proyek, omah)
        try:
            owahi_ukuran(layar, 1180, 760)
            gambar = potret_linux(layar, td, "linux-jalan2.png")
            ketemu = pusat_menu(gambar)
            if len(ketemu) == 5:
                pusat = ketemu
            priksa_kaca("Linux jalan kapindho (persistensi Glossy)",
                        gambar, gambar_peteng)
            if padhang and peteng:
                klik_dalan_linux(layar, pusat, menu.indeks("Tampilan"),
                                 padhang[2])
                gambar_padhang = potret_linux(layar, td, "linux-padhang.png")
                priksa_padhang("Linux bali Terang", gambar_padhang,
                               gambar_peteng)
                priksa_kaca("Linux Glossy lawan padhang (gambar jalan 1)",
                            gambar, gambar_peteng, gambar_padhang)
                klik_dalan_linux(layar, pusat, menu.indeks("Tampilan"),
                                 peteng[2])
                priksa_peteng("Linux bali Gelap",
                              potret_linux(layar, td, "linux-peteng2.png"))
                pungkasan = "peteng"
            else:
                # Toggle wae: loro ganti kudu ngunjungi peteng lan
                # padhang kalorone, urutane oleh saka endi wae.
                katon = []
                for _ in range(2):
                    klik_dalan_linux(layar, pusat, menu.indeks("Tampilan"),
                                     ganti[2])
                    gambar = potret_linux(layar, td, "linux-toggle.png")
                    jinising, _m = klasifikasi(gambar)
                    katon.append(jinising)
                    if jinising == "peteng":
                        priksa_peteng("Linux toggle menyang Gelap", gambar)
                    else:
                        priksa_padhang("Linux toggle menyang Terang", gambar,
                                       gambar_peteng)
                cek("Linux toggle saka Glossy tekan gelap lan terang",
                    sorted(katon) == ["padhang/kaca", "peteng"], katon)
                pungkasan = "peteng" if katon[-1] == "peteng" else "padhang"
            tutup_linux(layar, p)
            p = None
        finally:
            if p is not None:
                ed.mandheg(p)

        # --- Jalan 3: tema pungkasan tetep kasimpen ---
        p = miwiti_linux(layar, binari, proyek, omah)
        try:
            owahi_ukuran(layar, 1180, 760)
            gambar = potret_linux(layar, td, "linux-jalan3.png")
            if pungkasan == "peteng":
                priksa_peteng("Linux jalan katelu (persistensi Gelap)",
                              gambar)
            else:
                priksa_padhang("Linux jalan katelu (persistensi Terang)",
                               gambar, gambar_peteng)
            tutup_linux(layar, p)
            p = None
        finally:
            if p is not None:
                ed.mandheg(p)
    finally:
        layar.tutup()


# ---------- Windows/Wine ----------

def sebab_windows():
    ilang = []
    env = dict(os.environ, PATH=os.pathsep.join(
        p for p in os.environ.get("PATH", "").split(os.pathsep)
        if p and Path(p) != Path.home() / ".cargo/bin"))
    # Suite usang berlabel; gerbang tanpa rustc/Cargo.
    for alat in ("x86_64-w64-mingw32-gcc", "Xvfb", "ffmpeg"):
        if not shutil.which(alat, path=env["PATH"]):
            ilang.append(f"{alat} ora ana")
    if not (shutil.which("wine64", path=env["PATH"])
            or shutil.which("wine", path=env["PATH"])
            or Path("/usr/lib/wine/wine64").exists()):
        ilang.append("Wine ora ana")
    try:
        import PIL  # noqa: F401
    except ImportError:
        ilang.append("PIL ora ana")
    return "; ".join(ilang) if ilang else None


def uji_windows(td, menu, kaca, peteng, padhang, ganti, potret):
    sebab = sebab_windows()
    if sebab:
        print(f"LEWATI tema Windows/Wine: {sebab}")
        return
    # Impor mung sakwise prasyarat cetha ana: editor_windows_e2e
    # metu dhewe nalika diimpor yen toolchain-e ora ana.
    import editor_windows_e2e as win

    paket, harness = win.bangun(td)
    proyek = gawe_proyek(td, "proyek-windows")
    omah = td / "omah-windows"
    omah.mkdir()
    prefix = Path(os.environ.get(
        "JOWO_TEMA_KACA_PERAK_WINEPREFIX",
        Path.home() / ".cache" / "jowo-editor-tema-kaca-perak-uji"
        / "wineprefix"))
    prefix.parent.mkdir(parents=True, exist_ok=True)
    env_tambah = {
        "HOME": str(omah),
        "XDG_CONFIG_HOME": str(omah / ".config"),
        "APPDATA": win.dalan_windows(omah / "AppData" / "Roaming"),
        "LOCALAPPDATA": win.dalan_windows(omah / "AppData" / "Local"),
        "USERPROFILE": win.dalan_windows(omah),
    }
    (omah / "AppData" / "Roaming").mkdir(parents=True)
    (omah / "AppData" / "Local").mkdir(parents=True)

    def pateni_server():
        server = Path(win.WINE).parent / "wineserver64"
        prentah = ([str(server), "-k"] if server.exists()
                   else ["wineserver", "-k"])
        subprocess.run(prentah, capture_output=True,
                       env=dict(win.ENV, WINEPREFIX=str(prefix),
                                WINEDEBUG="-all"))
        time.sleep(0.6)

    layar = dhasar.Layar(ukuran=(1280, 820))
    argumen = [win.dalan_windows(proyek / n) for n in
               ("inti.jowo", "tampilan.jowo", "src/data.jowo")]

    def miwiti():
        return win.Editor(layar, paket, harness, prefix, proyek, argumen,
                          env_tambah=env_tambah)

    def owahi(editor, jembar, dhuwur):
        # Wine nambahi pigura (judhul+pinggir) ing njaba ukuran sing
        # dijaluk XResizeWindow: ukur selisihe, banjur jaluk maneh
        # supaya kothak utama tenan persis ukuran screenshot.
        w, _ = jendela_editor(layar)
        cek("jendela editor Windows ana", w is not None, layar.jendela())
        jaluk_j, jaluk_d = jembar, dhuwur
        kothak = j = d = None
        for _ in range(3):
            _X.XResizeWindow(dhasar.ctypes.c_void_p(layar.d),
                             dhasar.ctypes.c_ulong(w), jaluk_j, jaluk_d)
            _X.XFlush(dhasar.ctypes.c_void_p(layar.d))
            time.sleep(1.0)
            editor.anyarake()
            kothak = editor.utama()["kothak"]
            j, d = kothak[2] - kothak[0], kothak[3] - kothak[1]
            if abs(j - jembar) <= 4 and abs(d - dhuwur) <= 4:
                break
            jaluk_j -= j - jembar
            jaluk_d -= d - dhuwur
        print(f"jendela Windows dijaluk {jembar}x{dhuwur}, "
              f"utama kothak {j}x{d} ing {kothak}")
        cek(f"jendela Windows persis {jembar}x{dhuwur}",
            abs(j - jembar) <= 4 and abs(d - dhuwur) <= 4, kothak)
        return kothak

    def potret_editor(editor, jeneng):
        editor.anyarake()
        kothak = editor.utama()["kothak"]
        gambar = editor.potret(td / jeneng)
        x1, y1, x2, y2 = kothak
        crop = gambar.crop((max(0, x1), max(0, y1),
                            min(gambar.width, x2), min(gambar.height, y2)))
        kode = editor.kode()["kothak"]
        kode_rel = (kode[0] - x1, kode[1] - y1, kode[2] - x1, kode[3] - y1)
        wit = editor.golek("SysTreeView32")
        sisih_rel = None
        if wit and wit["katon"]:
            k = wit["kothak"]
            sisih_rel = (k[0] - x1, k[1] - y1, k[2] - x1, k[3] - y1)
        return crop, kode_rel, sisih_rel

    def pilih(editor, item, jeneng):
        editor.klik_menu(td, menu.indeks("Tampilan"), 0, jeneng,
                         dalane=item[2])
        time.sleep(0.6)

    def metu(editor):
        indeks, _ = menu.ing("menu_berkas", lambda l: l == "Metu")
        editor.klik_menu(td, menu.indeks("Berkas"), indeks, "Berkas > Metu")
        kode = editor.p.wait(timeout=15)
        cek("editor Windows metu resik", kode == 0, kode)

    pateni_server()
    try:
        sadurunge_omah = potret_berkas(omah)
        sadurunge_prefix = potret_berkas(prefix / "drive_c" / "users")
        # --- Jalan 1 ---
        editor = miwiti()
        try:
            owahi(editor, 1180, 760)
            gambar, kode, sisih = potret_editor(editor, "windows-awal.png")
            print(f"tema awal Windows: {klasifikasi(gambar, kode)[0]}")
            if peteng:
                pilih(editor, peteng, "Tampilan > peteng")
            elif klasifikasi(gambar, kode)[0] != "peteng" and ganti:
                for _ in range(3):
                    pilih(editor, ganti, "Tampilan > ganti gaya")
                    gambar, kode, sisih = potret_editor(
                        editor, "windows-ganti.png")
                    if klasifikasi(gambar, kode)[0] == "peteng":
                        break
            gambar_peteng, kode, sisih = potret_editor(
                editor, "windows-peteng.png")
            priksa_peteng("Windows 1180x760", gambar_peteng, kode, sisih)
            wit, kahanan_wit = editor.wit()
            cek("Windows penjelajah terbuka berisi berkas proyek",
                wit["katon"] and len(kahanan_wit["baris"]) >= 5, kahanan_wit)
            indeks_hansip, _ = menu.ing("menu_edit", lambda l: "Hansip" in l)
            editor.klik_menu(td, menu.indeks("Edit"), indeks_hansip,
                             "Edit > Priksa Hansip")
            editor.tunggu(lambda: "Hansip: aman" in editor.weton(),
                          "Hansip aman ing panel Windows", wates=40)
            cek("Windows panel weton terbuka berisi asil Hansip",
                editor.weton_kontrol()["katon"]
                and "Hansip: aman" in editor.weton(), editor.weton())
            if not kaca:
                owahi(editor, 1024, 640)
                cilik, kode, sisih = potret_editor(editor, "windows-cilik.png")
                potret.simpen(cilik, "windows-1024x640-peteng-smoke")
                metu(editor)
                editor = None
                return
            pilih(editor, kaca, "Tampilan > Gaya: Glossy")
            gambar_kaca, kode, sisih = potret_editor(editor, "windows-kaca.png")
            potret.simpen(gambar_kaca, "windows-1180x760")
            priksa_kaca("Windows 1180x760", gambar_kaca, gambar_peteng,
                        kode=kode, sisih=sisih)
            owahi(editor, 1024, 640)
            cilik, kode, sisih = potret_editor(editor, "windows-kaca-cilik.png")
            priksa_kaca("Windows 1024x640", cilik,
                        gambar_peteng.crop((0, 0, cilik.width, cilik.height)),
                        kode=kode, sisih=sisih)
            wit, kahanan_wit = editor.wit()
            cek("Windows 1024x640 penjelajah + panel isih berisi",
                wit["katon"] and len(kahanan_wit["baris"]) >= 5
                and editor.weton_kontrol()["katon"], kahanan_wit)
            potret.simpen(cilik, "windows-1024x640")
            owahi(editor, 1180, 760)
            # Bantuan: teks dialog diwaca harness, dudu ditebak piksel.
            indeks, _ = menu.ing("menu_pitulung",
                                 lambda l: l.startswith("Bantuan / Tentang"))
            editor.klik_menu(td, menu.indeks("Bantuan"), indeks,
                             "Bantuan / Tentang Jowo")
            editor.tunggu(lambda: editor.dialog() is not None,
                          "dialog Bantuan Windows", wates=15)
            dialog = editor.dialog()
            teks = "\n".join(k["teks"] for k in editor.kontrol
                             if k["induk"] == dialog["hwnd"]
                             and k["kelas"] == "Static")
            cek("dialog Bantuan Windows ora kosong (teks harness)",
                len(teks) > 400 and "KENAPA JOWO DIBUAT" in teks
                and bool(re.search(r"IDE Jowo v0\.(?:1[89]|[2-9]\d)\.\d+",
                                   teks)),
                teks[:300])
            gambar = editor.potret(td / "bantuan-windows.png")
            k = dialog["kothak"]
            potret.simpen(gambar.crop((max(0, k[0]), max(0, k[1]),
                                       min(gambar.width, k[2]),
                                       min(gambar.height, k[3]))),
                          "windows-bantuan")
            # Dialog MessageBox dhuwur banget (tombol OK ing ngisor
            # layar Xvfb): tutup nganggo papan ketik dhisik.
            for kunci in (ESC, RETURN):
                editor.tombol(kunci)
                time.sleep(0.6)
                editor.anyarake()
                if editor.dialog() is None:
                    break
            if editor.dialog() is not None:
                ok = next((k2 for k2 in editor.kontrol
                           if k2["kelas"] == "Button"
                           and k2["induk"] == dialog["hwnd"]
                           and k2["id"] == 1), None)
                if ok:
                    editor.klik(ok)
            editor.tunggu(lambda: editor.dialog() is None,
                          "dialog Bantuan Windows tutup", wates=10)
            metu(editor)
            editor = None
        finally:
            if editor is not None:
                editor.pateni()
        kuat, lemah, owah = golek_token(omah, sadurunge_omah)
        kuat2, lemah2, _ = golek_token(prefix / "drive_c" / "users",
                                       sadurunge_prefix)
        print(f"berkas pengaturan Windows: omah owah={owah} "
              f"token kuat={kuat + kuat2} lemah={lemah + lemah2}")
        # Bukti utama persistensi iku jalan kapindho ing ngisor;
        # token berkas mung dicathet amarga Wine oleh nimpa APPDATA
        # lan nyimpen ing registry prefix.
        # --- Jalan 2: langsung Glossy, bali Terang/peteng ---
        editor = miwiti()
        try:
            owahi(editor, 1180, 760)
            gambar, kode, sisih = potret_editor(editor, "windows-jalan2.png")
            priksa_kaca("Windows jalan kapindho (persistensi Glossy)",
                        gambar, gambar_peteng, kode=kode, sisih=sisih)
            if padhang and peteng:
                pilih(editor, padhang, "Tampilan > padhang")
                gambar_padhang, kode, sisih = potret_editor(
                    editor, "windows-padhang.png")
                priksa_padhang("Windows bali Terang", gambar_padhang,
                               gambar_peteng, kode, sisih)
                priksa_kaca("Windows Glossy lawan padhang (gambar jalan 1)",
                            gambar, gambar_peteng, gambar_padhang,
                            kode=kode, sisih=sisih)
                pilih(editor, peteng, "Tampilan > peteng maneh")
                gambar, kode, sisih = potret_editor(
                    editor, "windows-peteng2.png")
                priksa_peteng("Windows bali Gelap", gambar, kode, sisih)
                pungkasan = "peteng"
            else:
                katon = []
                for _ in range(2):
                    pilih(editor, ganti, "Tampilan > ganti gaya")
                    gambar, kode, sisih = potret_editor(
                        editor, "windows-toggle.png")
                    jinising = klasifikasi(gambar, kode)[0]
                    katon.append(jinising)
                    if jinising == "peteng":
                        priksa_peteng("Windows toggle menyang Gelap",
                                      gambar, kode, sisih)
                    else:
                        priksa_padhang("Windows toggle menyang Terang",
                                       gambar, gambar_peteng, kode, sisih)
                cek("Windows toggle saka Glossy tekan gelap lan terang",
                    sorted(katon) == ["padhang/kaca", "peteng"], katon)
                pungkasan = "peteng" if katon[-1] == "peteng" else "padhang"
            metu(editor)
            editor = None
        finally:
            if editor is not None:
                editor.pateni()
        # --- Jalan 3: tema pungkasan kasimpen ---
        editor = miwiti()
        try:
            owahi(editor, 1180, 760)
            gambar, kode, sisih = potret_editor(editor, "windows-jalan3.png")
            if pungkasan == "peteng":
                priksa_peteng("Windows jalan katelu (persistensi Gelap)",
                              gambar, kode, sisih)
            else:
                priksa_padhang("Windows jalan katelu (persistensi Terang)",
                               gambar, gambar_peteng, kode, sisih)
            metu(editor)
            editor = None
        finally:
            if editor is not None:
                editor.pateni()
    finally:
        layar.tutup()
        pateni_server()


def main():
    menu, kaca, peteng, padhang, ganti = priksa_sumber()
    if STATIS:
        if MASALAH:
            raise AssertionError("statis tema Glossy gagal:\n- "
                                 + "\n- ".join(MASALAH))
        print("statis tema Glossy lulus")
        return 0
    with tempfile.TemporaryDirectory(prefix="jowo-tema-glossy-") as t:
        td = Path(t)
        potret = Potret(td)
        if not TANPA_LINUX:
            uji_linux(td, menu, kaca, peteng, padhang, ganti, potret)
        if not TANPA_WINDOWS:
            uji_windows(td, menu, kaca, peteng, padhang, ganti, potret)
    if MASALAH:
        raise AssertionError(
            "tema Glossy durung jangkep (harness smoke wis mlaku):\n- "
            + "\n- ".join(MASALAH))
    print(f"KABEH LULUS tema Glossy ({dhasar.CACAH} pamriksa piksel/"
          "menu/persistensi; Windows = Wine/Xvfb, dudu PC/Winlator)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
