#!/usr/bin/env python3
"""
USANG sejak v0.19.0: suite ini mengunci IDE v0.18.2 kaca teal glossy/minimap/pill Tema muter gaya. IDE baru Hitam Perak diuji uji/ide_jowo_0190_e2e.py; suite ini TIDAK lagi dijalankan uji/kabeh.py dan tidak dipaksa lulus untuk IDE baru. Bagian pustaka proses/API pandeleng di dalamnya riwayat v0.24.0.

Uji Editor Jowo native GTK3 lan pustaka proses (v0.19.0, editor v0.24.0).

Pakai: python3 uji/editor_e2e.py [jalur-jowo] [--screenshot JALUR.png]

Sing dibuktekake:
- Pustaka proses tanpa GUI: argumen spasi/`;`/`$(...)` wutuh siji
  argumen (ora ana cangkang), stdin, wadhah gaweyan, kode weton,
  sinyal 128+n, wates weton kapotong, wates wektu mateni sak
  grombolan (anak LAN putune mati tenan), penolakan, golek_program,
  lan ldd resik saka GTK.
- API pandeleng anyar ing Xvfb: papan kode, nomer baris urip/mati,
  kursor baris/kolom (aksara, dudu bita) lan dijepit, callback
  kursor, cegat nutup sepisan, judhul jendela, fokus, anyarake_layar.
- Editor ide-jowo diketik lan diklik SUNGGUHAN liwat
  XTEST: tandha durung kasimpen ing judhul jendela, simpen liwat
  dialog GTK, Rapikake ngowahi isi (lan ora ngrusak yen gagal ana ing
  dalan galat kompile), Peling J010, Kompile ngasilake binari sing
  mlaku, Lakokake nuduhake wetone, galat kompile katon, konfirmasi
  mbuwang owahan (batal lan ya), nutup jendela dicegat liwat pesen
  WM_DELETE_WINDOW tenan, JOWO_BIN ala ditolak cetha, jowo ing jejere
  editor ketemu tanpa PATH, jeneng berkas spasi/`;`/`$(...)` aman,
  wadhah gaweyan berkas, lan wates wektu Lakokake.
  v0.23.0: pewarnaan sintaks (piksel warna tembung kunci/tulisan/
  komentar/angka/jinising persis), golek-ganti lan ganti kabeh
  (UTF-8 ora rusak), cithakan Dhasar/GUI/Web sing dikompile saka isi
  editor tenan, ukuran aksara, gaya peteng/padhang, kursor mlumpat
  menyang baris galat, rustc ilang kanthi pesen cetha, lan
  LD_PRELOAD dilepas mung kanggo rustc (rustc palsu sing nyathet
  sakubeng-e; editor GUI tetep nampa).
  Rancangan ulang modern v0.23.0: menu ramping diklik lan
  dinavigasi panah tenan, ikon Kompile/Lakokake/aktivitas, pintasan
  Ctrl+N/O/S/F/B/J, Ctrl++/-, F5, Escape, panel lan penjelajah
  ditutup-dibukak, penjelajah mbukak berkas lan mlebu/munggah
  wadhah, baris aktif, lan papan kode dominan diukur saka piksel
  kalebu screenshot 680x480. API gui modern lan sistem.isi_wadhah
  diuji dhewe kalebu penolakane.
  v0.24.0: wit berkas tenan (wadhah dibukak panah-e, berkas
  dipencet dibukak, sing wis kabukak ora dobel), akeh tab (isi,
  kahanan reged, lan kursor ora ilang nalika pindhah; nutup sing
  reged liwat tombol x takon dhisik), pamisah paned diseret,
  dialog saringan .jowo, berkas diseret saka program GTK liya,
  menu konteks lan tooltip, lan piranti LATAR: weton mili sadurunge
  rampung, jendela tetep bisa dienggo lan diketik sajrone program
  alon mlaku, Batalake mateni grombolane, galat mlumpat menyang tab
  sing digarap sanajan pangguna wis pindhah tab, lan asil Rapikake
  dibuwang yen isi tab owah sajrone mlaku.
  Panel weton diwaca bali kanthi cara pangguna tenan: diklik,
  Ctrl+A, Ctrl+C, banjur clipboard X11 diwaca — dudu ditebak saka
  piksel lan dudu kaitan uji ing editor-e.

Layar Xvfb + input XTEST dienggo bareng saka gui_native_e2e.py.
Tanpa Xvfb, GTK3, ffmpeg, utawa PIL rangkaian GUI DILEWATI cetha;
bageyan proses tetep mlaku.
"""
import ctypes
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gui_native_e2e as dhasar  # noqa: E402
import gui_lengkap_e2e as lengkap  # noqa: E402  (seret/klik tengen/sumber XDND)

ROOT, cek, kompile, tulis = dhasar.ROOT, dhasar.cek, dhasar.kompile, dhasar.tulis
JOWO, ENV = dhasar.JOWO, dhasar.ENV
RETURN, ESC, ALT, CTRL = dhasar.RETURN, dhasar.ESC, dhasar.ALT, dhasar.CTRL
_X = dhasar._X
_X.XInternAtom.restype = ctypes.c_ulong
_X.XCreateSimpleWindow.restype = ctypes.c_ulong
_X.XPending.restype = ctypes.c_int

# Jendela bisa ilang ing antarane dhaptar jendela lan XSetInputFocus
# (dialog tutup, jendela diowahi ukurane): galat X11 kaya ngono ora
# oleh mateni uji kabeh. Handler-e disimpen supaya ora kabuwang GC.
_X_HANDLER = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p)(
    lambda layar, galat: 0)
_X.XSetErrorHandler(_X_HANDLER)


# ---------- Pustaka proses (tanpa layar) ----------

ANAK = '''
import os, subprocess, sys, time
cara = sys.argv[1]
if cara == "metu":
    print("arg:" + "|".join(sys.argv[2:]))
    print("stdin:" + sys.stdin.read())
    print("galat-anak", file=sys.stderr)
    sys.exit(3)
if cara == "wadhah":
    print(os.getcwd())
if cara == "akeh":
    sys.stdout.write("x" * 100000)
if cara == "sinyal":
    os.kill(os.getpid(), 15)
if cara == "turu":
    p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    Path = open(sys.argv[2], "w"); Path.write(f"{os.getpid()} {p.pid}"); Path.close()
    time.sleep(60)
'''


def uji_bantuan_isi():
    # Regresi v0.18.0: Bantuan IDE ora oleh kosong. Isi kudu
    # crita kenapa Jowo digawe + petunjuk miwiti + versi, lan
    # dialog Linux kudu digulir supaya ora katon kosong.
    oyod_editor = ROOT / "ide-jowo"
    berkas_editor = [oyod_editor / "inti.jowo",
                     oyod_editor / "tampilan.jowo",
                     oyod_editor / "src" / "data.jowo",
                     oyod_editor / "src" / "kahanan.jowo",
                     oyod_editor / "src" / "aksi.jowo",
                     oyod_editor / "src" / "logika.jowo"]
    cek("struktur IDE inti/tampilan/src-data ana, utama lawas ilang",
        all(b.is_file() for b in berkas_editor)
        and not (oyod_editor / "utama.jowo").exists(),
        [str(b) for b in berkas_editor if not b.is_file()])
    sumber = "\n".join(b.read_text(encoding="utf-8")
                         for b in berkas_editor)
    # Versi Bantuan ora dikunci persis v0.18.0: v0.18.1 (tema Kaca
    # Perak) lan sabanjure oleh, sing wajib isi-ne ora kosong.
    import re as _re
    cek("bantuan IDE versi v0.18.0 utawa luwih anyar",
        bool(_re.search(r"IDE Jowo v0\.(?:1[89]|[2-9]\d)\.\d+", sumber)),
        _re.findall(r"IDE Jowo v[0-9.]+", sumber))
    wajib = ["Bantuan / Tentang Jowo",
             "Jowo, ditempa kaya wojo", "KENAPA JOWO DIBUAT",
             "Jawascript", "Wojo", "waja, baja", "Hansip",
             "MULAI BELAJAR", "jowo halo.jowo", "jowo hansip",
             "nganggo gui", "nganggo trapan"]
    cek("bantuan IDE isi lengkap ora kosong",
        all(w in sumber for w in wajib)
        and 'gui.dialog_pesen("utama", "Bantuan / Tentang Jowo",'
        in sumber
        and "data_editor.teks_bantuan()" in sumber,
        [w for w in wajib if w not in sumber])
    dialog = (ROOT / "pustaka" / "gui" / "asli.jowo").read_text(
        encoding="utf-8")
    cek("dialog pesen Linux digulir + wates jembar aksara",
        "gtk_scrolled_window_new" in dialog
        and "gtk_label_set_max_width_chars" in dialog)


def uji_proses(td):
    anak = tulis(td, "anak.py", ANAK)
    wadhah = td / "wadhah gaweyan"
    wadhah.mkdir()
    pid_berkas = td / "pid.txt"
    python = sys.executable
    sumber = tulis(td, "proses.jowo", f'''
nganggo proses

nulis "sadurunge:[" + proses.weton_pungkasan() + "]", proses.kapotong_pungkasan()
nulis "kode:", proses.lakokake("{python}", ["{anak}", "metu", "a b; $(id)", "x'y", "-o"], "isi stdin", "", 10, 4096)
nulis proses.weton_pungkasan()
nulis "galat:[" + proses.galat_pungkasan() + "]"
nulis "wadhah kode:", proses.lakokake("{python}", ["{anak}", "wadhah"], "", "{wadhah}", 10, 4096)
nulis "wadhah:" + proses.weton_pungkasan()
nulis "akeh:", proses.lakokake("{python}", ["{anak}", "akeh"], "", "", 10, 1024), dawa(proses.weton_pungkasan()), proses.kapotong_pungkasan()
nulis "sinyal:", proses.lakokake("{python}", ["{anak}", "sinyal"], "", "", 10, 4096)
nulis "ilang:", proses.lakokake("/ora/ana/program", [], "", "", 5, 4096), proses.galat_pungkasan()
nulis "wates ala:", proses.lakokake("{python}", [], "", "", 0, 4096), proses.lakokake("{python}", [], "", "", 5, 10), proses.lakokake("{python}", [], "", "/ora/ana/wadhah", 5, 4096)
nulis "turu:", proses.lakokake("{python}", ["{anak}", "turu", "{pid_berkas}"], "", "", 1, 4096)
nulis "golek:", proses.golek_program("printf") != "", "[" + proses.golek_program("program-ora-ana-jowo-uji") + "]", proses.golek_program("{python}")
nulis "bisa:", proses.bisa_dilakokake("{python}"), proses.bisa_dilakokake("{anak}"), proses.bisa_dilakokake("{td}")
nulis "panggonan:", proses.wadhah_binari(), "|", proses.wadhah_saiki()
''')
    binari = kompile(sumber, td / "proses-uji")
    wiwit = time.time()
    r = subprocess.run([str(binari)], cwd=td, env=ENV, text=True,
                       capture_output=True, timeout=60)
    suwene = time.time() - wiwit
    cek("proses metu 0", r.returncode == 0, r.stdout + r.stderr)
    for baris in [
        "sadurunge:[] false", "kode: 3",
        "arg:a b; $(id)|x'y|-o", "stdin:isi stdin",
        "galat:[galat-anak\n]", "wadhah kode: 0", f"wadhah:{wadhah}",
        "akeh: 0 1024 true", "sinyal: 143", "ilang: -1",
        "ora bisa dilakokake", "wates ala: -1 -1 -1", "turu: -2",
        "golek: true []", python, "bisa: true false false",
        f"panggonan: {td} | {td}",
    ]:
        cek(f"proses: {baris.splitlines()[0][:44]}", baris in r.stdout, r.stdout)
    cek("proses wates wektu ora ngenteni 60 detik", suwene < 20, suwene)
    pid = [int(x) for x in pid_berkas.read_text().split()]
    cek("proses anak lan putu kacathet", len(pid) == 2, pid)
    for siji in pid:
        # SIGKILL sak grombolan: kalorone kudu wis ora ana. Enteni
        # sedhela kanggo init ngresiki putu sing lola.
        pungkasan = time.time() + 5
        urip = True
        while time.time() < pungkasan:
            try:
                os.kill(siji, 0)
            except ProcessLookupError:
                urip = False
                break
            except PermissionError:
                break
            time.sleep(0.1)
        cek(f"proses grombolan mati tenan (pid {siji})", not urip, siji)
    ldd = subprocess.run(["ldd", str(binari)], text=True,
                         capture_output=True).stdout.lower()
    cek("program proses tanpa GUI ora nautake GTK/WebKit",
        "gtk" not in ldd and "webkit" not in ldd, ldd)
    # isi_wadhah: wadhah dhisik mawa /, urut jeneng, ora rekursif,
    # sing ora ana kosong.
    toko = td / "isi-wadhah"
    (toko / "zeta").mkdir(parents=True)
    (toko / "alfa").mkdir()
    (toko / "zeta" / "njero.jowo").write_text("x")
    for jeneng in ("b.jowo", "a.jowo", ".didhelikake"):
        (toko / jeneng).write_text("x")
    sumber = tulis(td, "isi.jowo", f'''
nganggo sistem
kanggo jeneng ing sistem.isi_wadhah("{toko}"):
    nulis jeneng
nulis "cacah ora ana:", dawa(sistem.isi_wadhah("/ora/ana/wadhah")), dawa(sistem.isi_wadhah("{toko}/a.jowo"))
''')
    r = subprocess.run([str(kompile(sumber, td / "isi-uji"))], env=ENV,
                       text=True, capture_output=True, timeout=30)
    cek("isi_wadhah urut wadhah dhisik, ora rekursif",
        r.stdout == "alfa/\nzeta/\n.didhelikake\na.jowo\nb.jowo\n"
        "cacah ora ana: 0 0\n", r.stdout + r.stderr)
    return binari


def uji_jinising(td):
    ala = {
        "argumen proses dudu dhaptar":
            'nganggo proses\nnulis proses.lakokake("x", "a", "", "", 5, 4096)\n',
        "wates proses pecahan":
            'nganggo proses\nnulis proses.lakokake("x", [], "", "", 1.5, 4096)\n',
        "kursor tulisan":
            'nganggo pandeleng\nnulis pandeleng.atur_kursor("k", "siji", 1)\n',
        "cegat nutup dudu fungsi":
            'nganggo pandeleng\nnulis pandeleng.nalika_arep_tutup("utama", "metu")\n',
        "nomer baris dudu bolean":
            'nganggo pandeleng\nnulis pandeleng.atur_nomer_baris("k", "ya")\n',
        "warnani utuh":
            'nganggo gui\nnulis gui.warnani_jowo(7)\n',
        "pilih tulisan tulisan":
            'nganggo gui\nnulis gui.pilih_tulisan("k", "siji", 2)\n',
        "ukuran aksara pecahan":
            'nganggo gui\nnulis gui.atur_ukuran_aksara("k", 13.5)\n',
        "katon dudu bolean":
            'nganggo gui\nnulis gui.atur_katon("k", "ya")\n',
        "pintasan dudu fungsi":
            'nganggo gui\nnulis gui.pintasan("utama", "ctrl+s", "simpen")\n',
        "isi wadhah utuh":
            'nganggo sistem\nnulis sistem.isi_wadhah(7)\n',
    }
    for jeneng, isi in ala.items():
        sumber = tulis(td, f"ala_{abs(hash(jeneng)) % 99999}.jowo", isi)
        r = subprocess.run([str(JOWO), str(sumber), "-o", str(td / "ala")],
                           cwd=ROOT, env=ENV, text=True, capture_output=True)
        weton = r.stdout + r.stderr
        cek(f"type checker nolak {jeneng}",
            r.returncode != 0 and "rustc" not in weton, weton)


# ---------- API pandeleng anyar ----------

API = '''
nganggo pandeleng
nganggo gui

wadah kursor_owah: utuh = 0
wadah arep_tutup: utuh = 0
wadah owah_cacah: utuh = 0

fungsi kursor_aksi():
    kursor_owah = kursor_owah + 1

fungsi tutup_aksi():
    arep_tutup = arep_tutup + 1

fungsi owah_aksi():
    owah_cacah = owah_cacah + 1

fungsi uji():
    nulis "katon:", pandeleng.katon("kode"), pandeleng.katon("weton")
    nulis "kursor awale:", pandeleng.baris_kursor("kode"), pandeleng.kolom_kursor("kode")
    nulis "atur kursor:", pandeleng.atur_kursor("kode", 2, 7), pandeleng.baris_kursor("kode"), pandeleng.kolom_kursor("kode")
    nulis "dijepit gedhe:", pandeleng.atur_kursor("kode", 99, 99), pandeleng.baris_kursor("kode"), pandeleng.kolom_kursor("kode")
    nulis "dijepit cilik:", pandeleng.atur_kursor("kode", 0, 0), pandeleng.baris_kursor("kode"), pandeleng.kolom_kursor("kode")
    nulis "callback kursor:", kursor_owah >= 3
    nulis "nomer baris:", pandeleng.atur_nomer_baris("kode", salah), pandeleng.atur_nomer_baris("kode", bener), pandeleng.atur_nomer_baris("biyasa", bener), pandeleng.atur_nomer_baris("ora-ana", bener)
    nulis "bisa diowahi:", pandeleng.atur_bisa_diowahi("weton", salah), pandeleng.atur_bisa_diowahi("utama", salah)
    pandeleng.atur_isi("weton", "weton anyar")
    nulis "weton ora oleh diowahi isih ditulis program:", pandeleng.isine("weton")
    nulis "ora ana:", pandeleng.baris_kursor("ora-ana"), pandeleng.kolom_kursor("utama"), pandeleng.atur_kursor("ora-ana", 1, 1), pandeleng.nalika_kursor_owah("utama", kursor_aksi)
    nulis "judhul fokus layar:", pandeleng.atur_judhul_jendela("utama", "ApiEditorAnyar"), pandeleng.atur_judhul_jendela("kode", "x"), pandeleng.fokus("kode"), pandeleng.fokus("ora-ana"), pandeleng.anyarake_layar()
    nulis "cegat kapindho:", pandeleng.nalika_arep_tutup("utama", tutup_aksi), pandeleng.nalika_arep_tutup("kode", tutup_aksi), arep_tutup
    nulis "warnani:", gui.warnani_jowo("kode"), gui.warnani_jowo("ora-ana"), gui.warnani_jowo("utama"), owah_cacah
    nulis "pilih bita:", gui.pilih_tulisan("kode", 10, 12), gui.panggonan_kursor_bita("kode"), gui.baris_kursor("kode"), gui.kolom_kursor("kode")
    nulis "pilih ala:", gui.pilih_tulisan("ora-ana", 0, 1), gui.pilih_tulisan("kode", 10, 2), gui.panggonan_kursor_bita("ora-ana")
    nulis "ukuran aksara:", gui.atur_ukuran_aksara("kode", 18), gui.atur_ukuran_aksara("kode", 7), gui.atur_ukuran_aksara("kode", 33), gui.atur_ukuran_aksara("utama", 14)
    pandeleng.tutup()

pandeleng.gaya("peteng")
pandeleng.jendela("utama", "ApiEditor", 640, 420)
pandeleng.gulung("utama", "gulung_kode")
nulis "papan kode:", pandeleng.papan_kode("gulung_kode", "kode", "siji\\nloro é\\ntelu")
pandeleng.gulung("utama", "gulung_weton")
pandeleng.papan_kode("gulung_weton", "weton", "weton")
pandeleng.papan_tulisan("utama", "biyasa", "biyasa")
nulis "callback lan cegat:", pandeleng.nalika_kursor_owah("kode", kursor_aksi), pandeleng.nalika_arep_tutup("utama", tutup_aksi)
gui.nalika_owah("kode", owah_aksi)
pandeleng.atur_kursor("kode", 1, 1)
pandeleng.sawise(400, uji)
nulis "mlaku:", pandeleng.mlaku()
'''


def uji_api(layar, td):
    binari = kompile(tulis(td, "api.jowo", API), td / "api")
    r = dhasar.jalan_layar(layar, binari)
    cek("api editor metu dhewe sanajan nutupe dicegat",
        r.returncode == 0, r.stdout + r.stderr)
    for baris in [
        "papan kode: true", "callback lan cegat: true true",
        "katon: true true", "kursor awale: 1 1",
        "atur kursor: true 2 7", "dijepit gedhe: true 3 5",
        "dijepit cilik: true 1 1", "callback kursor: true",
        "nomer baris: true true false false",
        "bisa diowahi: true false",
        "weton ora oleh diowahi isih ditulis program: weton anyar",
        "ora ana: -1 -1 false false",
        "judhul fokus layar: true false true false true",
        "cegat kapindho: false false 0",
        "warnani: true false false 0",
        "pilih bita: true 10 2 6",
        "pilih ala: false false -1",
        "ukuran aksara: true false false false", "mlaku: true",
    ]:
        cek(f"api: {baris[:44]}", baris in r.stdout, r.stdout)


API_MODERN = '''
nganggo gui

fungsi aksi():
    nulis "aksi"

fungsi uji():
    nulis "ndhelik wiwitan:", gui.katon("panel"), gui.katon("isi_tandha")
    gui.atur_katon("panel", bener)
    gui.anyarake_layar()
    nulis "katon maneh:", gui.katon("panel")
    gui.atur_katon("panel", salah)
    gui.anyarake_layar()
    nulis "ndhelik maneh:", gui.katon("panel"), gui.atur_katon("utama", salah), gui.atur_katon("ora-ana", bener)
    gui.tutup()

gui.gaya("peteng")
nulis "css:", gui.gaya_css("box.uji-panel{background:#123456;}"), gui.gaya_css("")
gui.jendela("utama", "ApiModern", 520, 360)
nulis "pinggir jarak:", gui.atur_pinggir("utama", 0), gui.atur_jarak("utama", 0), gui.atur_pinggir("utama", 201), gui.atur_jarak("ora-ana", 0)
gui.kolom("utama", "panel")
gui.tandha("panel", "panel_tandha", "Panel")
nulis "kelas:", gui.atur_kelas("panel", "uji-panel"), gui.atur_kelas("panel", "a b"), gui.atur_kelas("panel", "a;background:red"), gui.atur_kelas("ora-ana", "x"), gui.busak_kelas("panel", "uji-panel"), gui.busak_kelas("panel", "uji-panel"), gui.busak_kelas("panel", "a b"), gui.busak_kelas("ora-ana", "x")
gui.atur_katon("panel", salah)
gui.tandha("utama", "isi_tandha", "Isi sing dawane banget nganti kudu dicendhakake ing layar cilik")
nulis "cendhak:", gui.cendhakake_tandha("isi_tandha"), gui.cendhakake_tandha("panel")
gui.tabel("utama", "dhaptar", ["Berkas"])
nulis "judhul tabel:", gui.atur_judhul_tabel("dhaptar", salah), gui.atur_judhul_tabel("isi_tandha", salah)
nulis "ikon:", gui.tombol_ikon("utama", "ikon_dikenal", "lakokake", "Lakokake", aksi), gui.tombol_ikon("utama", "ikon_tema_ora_ana", "ikon-ora-ana-jowo-uji", "Tulisan cadangan", aksi), gui.tombol_ikon("utama", "ikon_kosong", "", "X", aksi)
nulis "ngembang arah:", gui.atur_ngembang_arah("isi_tandha", bener, salah), gui.atur_ngembang_arah("utama", bener, bener)
nulis "pintasan:", gui.pintasan("utama", "ctrl+s", aksi), gui.pintasan("utama", "ctrl+shift+s", aksi), gui.pintasan("utama", "F5", aksi), gui.pintasan("utama", "ctrl+s", aksi), gui.pintasan("utama", "meta+s", aksi), gui.pintasan("utama", "ctrl+KunciOraAnaBabar", aksi), gui.pintasan("utama", "ctrl+", aksi), gui.pintasan("panel", "ctrl+x", aksi)
gui.sawise(400, uji)
nulis "mlaku:", gui.mlaku()
'''


def uji_api_modern(layar, td):
    binari = kompile(tulis(td, "api-modern.jowo", API_MODERN), td / "api-modern")
    r = dhasar.jalan_layar(layar, binari)
    cek("api modern metu dhewe", r.returncode == 0, r.stdout + r.stderr)
    for baris in [
        "css: true false", "pinggir jarak: true true false false",
        "kelas: true false false false true true false false", "cendhak: true false",
        "judhul tabel: true false", "ikon: true true false",
        "ngembang arah: true false",
        "pintasan: true true true false false false false false",
        "ndhelik wiwitan: false true", "katon maneh: true",
        "ndhelik maneh: false false false", "mlaku: true",
    ]:
        cek(f"api modern: {baris[:44]}", baris in r.stdout, r.stdout)


# ---------- Clipboard lan pesen nutup X11 asli ----------

def _atom(layar, jeneng):
    return _X.XInternAtom(ctypes.c_void_p(layar.d), jeneng, 0)


def waca_clipboard(layar, wates=3):
    if not hasattr(layar, "jendela_uji"):
        layar.jendela_uji = _X.XCreateSimpleWindow(
            ctypes.c_void_p(layar.d), ctypes.c_ulong(layar.root),
            0, 0, 1, 1, 0, 0, 0)
    prop = _atom(layar, b"JOWO_UJI_CLIPBOARD")
    _X.XConvertSelection(ctypes.c_void_p(layar.d), _atom(layar, b"CLIPBOARD"),
                         _atom(layar, b"UTF8_STRING"), prop,
                         ctypes.c_ulong(layar.jendela_uji), 0)
    _X.XFlush(ctypes.c_void_p(layar.d))
    pungkasan = time.time() + wates
    while time.time() < pungkasan:
        while _X.XPending(ctypes.c_void_p(layar.d)):
            kadadeyan = ctypes.create_string_buffer(192)
            _X.XNextEvent(ctypes.c_void_p(layar.d), kadadeyan)
            if ctypes.c_int.from_buffer(kadadeyan).value == 31:  # SelectionNotify
                tipe, fmt = ctypes.c_ulong(), ctypes.c_int()
                n, sisa = ctypes.c_ulong(), ctypes.c_ulong()
                data = ctypes.POINTER(ctypes.c_ubyte)()
                _X.XGetWindowProperty(
                    ctypes.c_void_p(layar.d), ctypes.c_ulong(layar.jendela_uji),
                    ctypes.c_ulong(prop), 0, 1 << 20, 0, 0,
                    ctypes.byref(tipe), ctypes.byref(fmt), ctypes.byref(n),
                    ctypes.byref(sisa), ctypes.byref(data))
                if not data:
                    return ""
                return bytes(bytearray(data[:n.value])).decode("utf-8", "replace")
        time.sleep(0.05)
    return ""


class _PesenKlien(ctypes.Structure):
    _fields_ = [("tipe", ctypes.c_int), ("serial", ctypes.c_ulong),
                ("kirim", ctypes.c_int), ("layar", ctypes.c_void_p),
                ("jendela", ctypes.c_ulong), ("jinising", ctypes.c_ulong),
                ("format", ctypes.c_int), ("data", ctypes.c_ulong * 5)]


def nutup_jendela(layar, judhul):
    """Pesen WM_DELETE_WINDOW persis sing dikirim pangatur jendela."""
    cocok = [w for w, j in layar.jendela() if j == judhul]
    assert cocok, f"jendela {judhul!r} ora ana: {layar.jendela()}"
    pesen = _PesenKlien()
    pesen.tipe = 33  # ClientMessage
    pesen.layar = layar.d
    pesen.jendela = cocok[-1]
    pesen.jinising = _atom(layar, b"WM_PROTOCOLS")
    pesen.format = 32
    pesen.data[0] = _atom(layar, b"WM_DELETE_WINDOW")
    _X.XSendEvent(ctypes.c_void_p(layar.d), ctypes.c_ulong(cocok[-1]),
                  0, 0, ctypes.byref(pesen))
    _X.XFlush(ctypes.c_void_p(layar.d))


# ---------- Editor-e dhewe: tata letak modern ----------
# Panggonan ora tau koordinat ajeg sing ditebak: menu, ikon, papan
# kode, panel, sisih, lan bilah kahanan digoleki saka werna tata
# letak ing screenshot, mula ukuran aksara mesin liya oleh beda
# sithik. Werna ing kene persis palet peteng editor.

# Palet glossy v0.18.2 (gawan): sidebar/panel kaca teal peteng,
# papan kode gradasi teal, pinggir nomer baris runtime kaca-perak,
# status bar teal padhang. Gaya Terang/Gelap dideteksi best-effort
# saka struktur sing padha (status bar tetep teal ing telung gaya).
SISIH = (6, 32, 42)         # #06202a sidebar glossy
PAPAN = (24, 72, 74)        # gradasi teal papan kode glossy
AKTIF = (38, 45, 64)        # #262d40 baris aktif runtime
PANEL = (5, 28, 36)         # #051c24 papan panel/remah glossy
KAHANAN = (43, 205, 186)    # status bar teal padhang (gradasi)
AKTIVITAS = (20, 24, 33)    # isian golek-ganti (palet runtime)
PINGGIR = (26, 32, 46)      # pinggir nomer baris runtime kaca-perak
KAPILIH = (14, 134, 124)    # pilihan wit/tab teal
NGASO = (37, 44, 62)        # tombol cilik golek-ganti
DOWN = 0xff54
F5 = 0xffc2


def _gugus(nilai, celah=9):
    gugus = []
    for n in nilai:
        if gugus and n - gugus[-1][-1] <= celah:
            gugus[-1].append(n)
        else:
            gugus.append([n])
    return [(g[0], g[-1]) for g in gugus]


def gambar_saiki(layar, td, jeneng="layar.png"):
    from PIL import Image
    return Image.open(layar.gambar(td / jeneng)).convert("RGB")


def _kontras(q, latar):
    return sum(abs(q[i] - latar[i]) for i in range(3)) > 110


def panggon(layar, td, jeneng="layar.png"):
    """Tata letak IDE v0.18.2 saka screenshot: menu sirah, pill
    Buka/Simpan/Jalan/Bangun/Tema, papan kode, panel ngisor
    (None yen ndhelik), sidebar, status bar.

    Kunci bali tetep kaya suite lawas: ikon = [Bangun, Jalan]
    (pill), aktivitas = limang pill kiwa (pungkasan Tema, kanggo
    muter gaya), kode = (ndhuwur, ngisor) papan kode, kode_x =
    pinggir kiwa nomer baris, kahanan = ndhuwur status bar."""
    g = gambar_saiki(layar, td, jeneng)
    # Status bar teal padhang ing ngisor: baris amba g>90, g>r+40.
    strip = []
    for y in range(g.height):
        xs = [x for x in range(0, g.width, 4)
              if g.getpixel((x, y))[1] > 90
              and g.getpixel((x, y))[1] > g.getpixel((x, y))[0] + 40
              and g.getpixel((x, y))[2] > g.getpixel((x, y))[0] + 20]
        if len(xs) > g.width / 16:
            strip.append((y, max(xs)))
    assert strip, "status bar teal ora ketemu"
    kahanan = strip[-1][0]
    while kahanan > 0 and any(y == kahanan - 1 for y, _ in strip):
        kahanan -= 1
    dhuwur = strip[-1][0] + 1
    jembar = min(g.width, max(x for _, x in strip) + 4)
    # Menu sirah: gugus tulisan kontras ing y 12..38, x 240..560
    # (sawise logo/judhul/pill versi, sadurunge pencarian).
    latar_sirah = g.getpixel((560, 25))
    xs = [x for x in range(240, min(560, jembar))
          if sum(_kontras(g.getpixel((x, y)), latar_sirah)
                 for y in range(12, 39)) >= 5]
    menu = [((a + b) // 2, 25) for a, b in _gugus(xs, 7) if b - a >= 14]
    # Pill kiwa: gugus padhet kontras ing baris pill y 62..96,
    # x < 470 (Buka/Simpan/Jalan/Bangun/Tema; jeneng proyek
    # tulisan tipis ora padhet, segmen/Hansip ing tengen).
    latar_pill = g.getpixel((600, 79)) if jembar > 620 else g.getpixel((jembar - 20, 79))
    xs = [x for x in range(0, min(470, jembar))
          if sum(_kontras(g.getpixel((x, y)), latar_pill)
                 for y in range(62, 97)) >= 18]
    pill = [((a + b) // 2, 79) for a, b in _gugus(xs, 7) if b - a >= 34]
    assert len(pill) >= 5, f"pill Buka..Tema ora ketemu: {pill}"
    ikon = [pill[3], pill[2]]  # Bangun, Jalan (urutan suite lawas)
    aktivitas = pill[:5]
    # Papan kode: baris sing ana pinggir nomer baris-e (glossy/
    # gelap) utawa latar kode padhang (terang), paling dawa ing
    # ngisor sirah+pill+tab+remah.
    runs, wiwit = [], None
    for y in range(100, kahanan + 1):
        ing = False
        if y < kahanan:
            conto = [g.getpixel((x, y)) for x in range(0, jembar, 4)]
            # Pinggir nomer baris mung ana ing papan kode (dudu
            # tab/remah/panel/minimap), dhuwure sak papan kode.
            pinggir = sum(q in (PINGGIR, (29, 34, 48)) for q in conto)
            ing = pinggir >= 3
        if ing and wiwit is None:
            wiwit = y
        if not ing and wiwit is not None:
            runs.append((wiwit, y))
            wiwit = None
    assert runs, "papan kode ora ketemu"
    kode = max(runs, key=lambda r: r[1] - r[0])
    # Panel ngisor katon yen ing ngisor papan kode isih ana papan
    # panel (tab Jalan/Weton/Masalah/Hansip + weton) sadurunge
    # status bar; ndhelik yen kode tekan status bar.
    panel = (kode[1], kahanan) if kahanan - kode[1] > 60 else None
    # Sidebar katon yen pinggir nomer baris adoh saka kiwa.
    kode_x = min(x for y in range(kode[0] + 4, kode[1], 17)
                 for x in range(jembar)
                 if g.getpixel((x, y)) in (PINGGIR, (29, 34, 48)))
    sisih = kode_x > 120
    return {"gambar": g, "jembar": jembar, "kahanan": kahanan,
            "menu": menu, "ikon": ikon, "kode": kode, "panel": panel,
            "sisih": sisih, "aktivitas": aktivitas,
            "dhuwur": dhuwur, "kode_x": kode_x}


def klik_menu(layar, td, menu, item):
    """Klik menu tenan, banjur panah ngisor lan Enter: item dietung
    tanpa pamisah, persis pangguna papan ketik."""
    fokus_editor(layar)
    p = panggon(layar, td, "menu.png")
    layar.klik(*p["menu"][menu])
    time.sleep(0.4)
    for _ in range(item + 1):
        layar.tombol(DOWN)
    layar.tombol(RETURN)
    time.sleep(0.5)


def klik_kode(layar, td):
    fokus_editor(layar)
    p = panggon(layar, td, "kode.png")
    layar.klik(p["kode_x"] + 180, p["kode"][0] + 26)
    return p


def panggon_golek(layar, td):
    """Isian lan tombol golek-ganti glossy sing lagi katon.

    Isian ed-isian latar #0a2e38 (loro, kiwa), tombol ed-cilik
    padhang padhet (Golek/Ganti/Ganti kabeh) ing tengene."""
    p = panggon(layar, td, "golek.png")
    g, x0 = p["gambar"], p["kode_x"]
    ys = [y for y in range(104, p["kode"][0] - 60)
          if sum(g.getpixel((x, y)) == (10, 46, 56)
                 for x in range(x0, min(850, p["jembar"]))) > 120]
    assert ys, "baris golek-ganti ora katon"
    tengah = (ys[0] + ys[-1]) // 2
    isian = [((a + b) // 2, tengah) for a, b in _gugus(
        [x for x in range(x0, min(850, p["jembar"]))
         if g.getpixel((x, tengah)) == (10, 46, 56)], 4)
        if b - a > 60][:2]
    tombol = [((a + b) // 2, tengah) for a, b in _gugus(
        [x for x in range(x0, min(900, p["jembar"]))
         if sum(min(g.getpixel((x, y))) > 180
                for y in range(tengah - 18, tengah + 19)) >= 24], 3)
        if b - a > 25]
    return isian, tombol


def miwiti_editor(layar, binari, cwd, argumen=(), **env):
    lingkungan = layar.env(**env)
    if "JOWO_BIN" not in env:
        lingkungan.pop("JOWO_BIN", None); lingkungan.pop("WOJO_BIN", None)
    return subprocess.Popen([str(binari), *argumen], cwd=cwd, env=lingkungan,
                            text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT)


def mandheg(p):
    if p.poll() is None:
        p.terminate()
        try:
            p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            p.kill()


def ketik_kode(layar, kode):
    for i, baris in enumerate(kode.split("\n")):
        if i:
            layar.tombol(RETURN)
        layar.ketik(baris)


def fokus_editor(layar):
    # Tanpa pangatur jendela ing Xvfb, fokus papan ketik ilang sawise
    # dialog modal tutup; klik isih tekan nanging Ctrl+A ora tekan
    # ngendi-ngendi. Balekake menyang jendela editor dhisik.
    cocok = [w for w, j in layar.jendela() if j.endswith("Jowo IDE")]
    if cocok:
        _X.XSetInputFocus(ctypes.c_void_p(layar.d), ctypes.c_ulong(cocok[-1]), 0, 0)
        _X.XFlush(ctypes.c_void_p(layar.d))
        time.sleep(0.15)


def salin_weton(layar, td):
    fokus_editor(layar)
    p = panggon(layar, td, "weton.png")
    if p["panel"] is None:
        return ""
    layar.klik(p["kode_x"] + 220, (p["panel"][0] + p["panel"][1]) // 2 + 12)
    layar.tombol(ord("a"), CTRL)
    layar.tombol(ord("c"), CTRL)
    time.sleep(0.2)
    return waca_clipboard(layar)


def enteni_weton(layar, td, digoleki, wates=60):
    pungkasan = time.time() + wates
    pungkasan_weton = ""
    while time.time() < pungkasan:
        time.sleep(0.7)
        pungkasan_weton = salin_weton(layar, td)
        # Piranti latar: judhul lan weton wiwitan katon sadurunge
        # rampung, mula sing dienteni oleh luwih saka siji tandha
        # (tuladha wetone LAN kode weton-e).
        if all(t in pungkasan_weton for t in
               (digoleki if isinstance(digoleki, tuple) else (digoleki,))):
            return pungkasan_weton
    return pungkasan_weton


def judhul_ana(layar, judhul):
    return any(j == judhul for _, j in layar.jendela())


KODE = '# TODO\nfungsi f() -> utuh:\n    iki x=40+2\n    mbalekake x\nnulis "ASIL",f()'


def uji_editor(layar, td, binari):
    omah = td / "omah"
    omah.mkdir()
    p = miwiti_editor(layar, binari, omah, HOME=str(omah), JOWO_BIN=str(JOWO))
    try:
        cek("editor jendela katon",
            layar.fokus("durung ana jenenge - Jowo IDE") is not None)
        time.sleep(0.8)
        tata = panggon(layar, td)
        cek("editor v0.18.2: limang menu, pill Bangun/Jalan, limang pill kiwa",
            len(tata["menu"]) == 5 and len(tata["ikon"]) == 2
            and len(tata["aktivitas"]) == 5,
            (tata["menu"], tata["ikon"], tata["aktivitas"]))
        cek("editor v0.18.2: sidebar lan panel ngisor kabukak gawan",
            tata["sisih"] and tata["panel"] is not None, tata)
        dhuwur_kode = tata["kode"][1] - tata["kode"][0]
        jembar_kode = tata["jembar"] - tata["kode_x"]
        cek("editor v0.18.2: papan kode wilayah paling gedhe jendela",
            dhuwur_kode > tata["kahanan"] * 0.45
            and jembar_kode * dhuwur_kode > tata["jembar"] * tata["kahanan"] * 0.38,
            (tata["kode"], tata["jembar"], tata["kahanan"]))
        kompile_t, lakokake_t = tata["ikon"]

        klik_kode(layar, td)
        layar.tombol(ord("a"), CTRL)
        ketik_kode(layar, KODE)
        time.sleep(0.5)
        cek("editor judhul tandha durung kasimpen",
            judhul_ana(layar, "* durung ana jenenge - Jowo IDE"),
            layar.jendela())

        fokus_editor(layar)
        layar.tombol(ord("s"), CTRL)  # pintasan Simpen
        cek("editor Ctrl+S mbukak dialog simpen GTK",
            layar.fokus("Simpen berkas Jowo") is not None)
        time.sleep(0.6)
        layar.tombol(ord("s"), ALT)  # _Simpen
        time.sleep(0.8)
        berkas = omah / "program.jowo"
        cek("editor berkas kasimpen persis mawa ganti baris",
            berkas.read_text() == KODE + "\n", berkas.read_text() if berkas.exists() else "-")
        cek("editor judhul resik sawise simpen",
            judhul_ana(layar, "program.jowo - Jowo IDE"), layar.jendela())

        klik_menu(layar, td, 1, 2)  # Edit > Rapikake
        weton = enteni_weton(layar, td, "wis dirapikake", 20)
        cek("editor rapikake saka menu nglaporake", "wis dirapikake" in weton, weton)
        cek("editor panel katon dhewe nalika piranti mlaku",
            panggon(layar, td)["panel"] is not None)
        cek("editor rapikake durung kasimpen",
            judhul_ana(layar, "* program.jowo - Jowo IDE"), layar.jendela())
        fokus_editor(layar)
        layar.tombol(ord("s"), CTRL)
        time.sleep(0.6)
        isi = berkas.read_text()
        cek("editor isi rapi tenan",
            "    iki x = 40 + 2\n" in isi and 'nulis "ASIL", f()\n' in isi, isi)

        klik_menu(layar, td, 1, 3)  # Edit > Peling
        weton = enteni_weton(layar, td, ("J010", "Kode weton:"), 20)
        cek("editor peling J010 ing panel",
            "J010" in weton and "Kode weton: 0" in weton, weton)

        # v0.1.1: Priksa Hansip saka menu Edit. Berkas wis kasimpen,
        # kodene sah, lan ora ana binari sing digawe (binari lagi ana
        # sawise ikon Kompile ing ngisor).
        klik_menu(layar, td, 1, 4)  # Edit > Priksa Hansip
        weton = enteni_weton(layar, td, ("Hansip: aman.", "Kode weton:"), 30)
        cek("editor Hansip aman ing panel tanpa binari",
            "Hansip: aman." in weton and "Kode weton: 0" in weton
            and not (omah / "program").exists(), weton)

        fokus_editor(layar)
        layar.klik(*kompile_t)  # ikon Kompile
        weton = enteni_weton(layar, td, (f"Bangun {berkas} dadi", "Kode weton:"), 90)
        cek("editor kompile saka ikon kasil ing panel",
            "Bangun" in weton and "Kode weton: 0" in weton, weton)
        asil = subprocess.run([str(omah / "program")], text=True,
                              capture_output=True, timeout=10)
        cek("editor binari asil kompile mlaku",
            asil.returncode == 0 and "ASIL 42" in asil.stdout, asil.stdout + asil.stderr)

        fokus_editor(layar)
        layar.klik(*lakokake_t)  # ikon Lakokake
        weton = enteni_weton(layar, td, ("ASIL 42", "Kode weton:"), 90)
        cek("editor lakokake saka ikon wetone ing panel",
            "ASIL 42" in weton and "Kode weton: 0" in weton, weton)

        # Panel lan penjelajah bisa ditutup babar blas: kode entuk
        # panggone kabeh, banjur dibalekake.
        fokus_editor(layar)
        layar.tombol(ord("j"), CTRL)
        time.sleep(0.5)
        tata = panggon(layar, td)
        cek("editor Ctrl+J nutup panel, kode luwih dhuwur",
            tata["panel"] is None and tata["kode"][1] - tata["kode"][0] > 500, tata)
        layar.tombol(ord("b"), CTRL)
        time.sleep(0.5)
        tata = panggon(layar, td)
        cek("editor Ctrl+B nutup penjelajah, kode luwih jembar",
            not tata["sisih"] and tata["kode_x"] < 70, tata)
        layar.tombol(ord("b"), CTRL)
        layar.tombol(ord("j"), CTRL)
        time.sleep(0.5)
        tata = panggon(layar, td)
        cek("editor penjelajah lan panel bali",
            tata["sisih"] and tata["panel"] is not None, tata)
        # Nomer baris: pinggir kiwa papan kode latar-e dhewe lan ana
        # angka padhang ing njerone, dudu kothak kosong.
        gambar = tata["gambar"]
        pinggir = [gambar.getpixel((x, y))
                   for y in range(tata["kode"][0] + 2, tata["kode"][0] + 90)
                   for x in range(tata["kode_x"] + 2, tata["kode_x"] + 54)]
        cek("editor nomer baris kagambar ing pinggir",
            sum(1 for q in pinggir if q in (PINGGIR, (29, 34, 48))) > 1000
            and sum(1 for q in pinggir if sum(q) > 330) > 30,
            (sum(1 for q in pinggir if q in (PINGGIR, (29, 34, 48))),
             sum(1 for q in pinggir if sum(q) > 330),
             tata["kode"], tata["kode_x"], tata["panel"]))
        cek("editor baris aktif ditandhani",
            any(gambar.getpixel((700, y)) == AKTIF
                for y in range(tata["kode"][0], tata["kode"][1])))

        klik_kode(layar, td)
        layar.tombol(ord("a"), CTRL)
        ketik_kode(layar, "nulis ora_ana")
        fokus_editor(layar)
        layar.klik(*kompile_t)
        weton = enteni_weton(layar, td, ("ora dikenal", "Kode weton:"), 30)
        cek("editor galat kompile ing panel",
            "ora dikenal" in weton and "Kode weton: 1" in weton, weton)
        cek("editor kompile nyimpen dhisik",
            berkas.read_text() == "nulis ora_ana\n", berkas.read_text())
        cek("editor galat kompile iku Bosok Hansip",
            "Bosok! Kode mu bosok!" in weton and "Sebabe: " in weton
            and "Ndandani: " in weton, weton)

        # Priksa Hansip ing kode sing padha: Bosok ing panel lan
        # kursor mlumpat menyang baris salahe, tanpa rustc.
        klik_menu(layar, td, 1, 4)  # Edit > Priksa Hansip
        weton = enteni_weton(layar, td, ("Priksa Hansip", "Bosok! Kode mu bosok!",
                                         "Kode weton:"), 30)
        cek("editor Hansip bosok ing panel lan mlumpat",
            "Bosok! Kode mu bosok!" in weton and "Kode weton: 1" in weton
            and "Kursor dipindhah menyang baris 1" in weton, weton)

        klik_menu(layar, td, 1, 2)
        weton = enteni_weton(layar, td, "wis rapi", 20)
        cek("editor rapikake sing wis rapi", "wis rapi" in weton, weton)
        klik_kode(layar, td)
        layar.tombol(ord("a"), CTRL)
        ketik_kode(layar, "iki x =")
        klik_menu(layar, td, 1, 2)
        weton = enteni_weton(layar, td, "isi editor ora diowahi", 20)
        cek("editor rapikake gagal ora ngrusak", "ora diowahi" in weton, weton)
        klik_kode(layar, td)
        layar.tombol(ord("a"), CTRL)
        layar.tombol(ord("c"), CTRL)
        time.sleep(0.2)
        cek("editor isi isih persis sawise rapikake gagal",
            waca_clipboard(layar) == "iki x =", waca_clipboard(layar))

        # v0.24.0: Anyar iku tab anyar, dudu mbuwang owahan tab lawas.
        fokus_editor(layar)
        layar.tombol(ord("n"), CTRL)  # Anyar
        time.sleep(0.6)
        cek("editor Ctrl+N tab anyar tanpa konfirmasi mbuwang",
            judhul_ana(layar, "durung ana jenenge 2 - Jowo IDE")
            and not judhul_ana(layar, "Owahan durung kasimpen"), layar.jendela())
        cek("editor tab reged lawas isih ana ing sandhinge",
            len(tab_tab(layar, td)) == 2, tab_tab(layar, td))

        nutup_jendela(layar, "durung ana jenenge 2 - Jowo IDE")
        cek("editor nutup jendela dicegat konfirmasi",
            layar.fokus("Owahan durung kasimpen") is not None)
        layar.tombol(ESC)
        time.sleep(0.5)
        cek("editor isih urip sawise batal nutup", p.poll() is None, p.poll())
        nutup_jendela(layar, "durung ana jenenge 2 - Jowo IDE")
        cek("editor konfirmasi nutup maneh",
            layar.fokus("Owahan durung kasimpen") is not None)
        layar.tombol(ord("y"), ALT)  # _Ya
        cek("editor metu sawise Ya", p.wait(timeout=10) == 0, p.poll())
    finally:
        mandheg(p)


def uji_editor_liyane(layar, td, binari):
    # Bukak liwat dialog GTK, banjur JOWO_BIN ala: galat cetha, ora
    # tiba meneng-meneng.
    dibukak = td / "omah" / "dibukak.jowo"
    dibukak.write_text('nulis "saka dialog"\n')
    p = miwiti_editor(layar, binari, td, HOME=str(td), JOWO_BIN="/ora/ana/jowo")
    try:
        cek("editor JOWO_BIN ala katon",
            layar.fokus("durung ana jenenge - Jowo IDE") is not None)
        time.sleep(0.8)
        fokus_editor(layar)
        layar.tombol(ord("o"), CTRL)  # Bukak
        cek("editor dialog bukak GTK",
            layar.fokus("Bukak berkas Jowo") is not None)
        time.sleep(0.6)
        layar.tombol(ord("l"), CTRL)
        time.sleep(0.4)
        layar.ketik(str(dibukak))
        time.sleep(0.4)
        layar.tombol(RETURN)
        time.sleep(0.8)
        cek("editor berkas saka dialog kabukak",
            judhul_ana(layar, "dibukak.jowo - Jowo IDE"), layar.jendela())
        klik_menu(layar, td, 1, 3)  # Peling
        weton = enteni_weton(layar, td, "JOWO_BIN disetel", 20)
        cek("editor JOWO_BIN ala ditolak cetha", "ora bisa dilakokake" in weton, weton)
    finally:
        mandheg(p)

    # jowo ing jejere editor (tanpa JOWO_BIN, PATH tanpa jowo), jeneng
    # berkas sing bakal njeblug ing cangkang, lan wadhah berkas. F5.
    (td / "jowo").symlink_to(JOWO)
    omah = td / "omah"
    berkas = omah / "program aku; $(id).jowo"
    berkas.write_text('nulis_berkas("asil-relatif.txt", "saka wadhah berkas")\n'
                      'nulis "AMAN"\n')
    p = miwiti_editor(layar, binari, td, (str(berkas),), HOME=str(omah),
                      PATH="/usr/bin:/bin")
    try:
        cek("editor berkas argumen katon",
            layar.fokus("program aku; $(id).jowo - Jowo IDE") is not None,
            layar.jendela())
        time.sleep(0.8)
        fokus_editor(layar)
        layar.tombol(F5)
        weton = enteni_weton(layar, td, ("AMAN", "Kode weton:"), 90)
        cek("editor F5: jeneng berkas cangkang aman lan jowo jejere ketemu",
            "AMAN" in weton and "Kode weton: 0" in weton, weton)
        cek("editor program mlaku ing wadhah berkas",
            (omah / "asil-relatif.txt").read_text() == "saka wadhah berkas"
            and not (td / "asil-relatif.txt").exists())
    finally:
        mandheg(p)

    # Wates wektu Lakokake: program turu suwe dipateni lan dilaporake.
    suwe = omah / "suwe.jowo"
    suwe.write_text("turu(60)\nnulis \"ora tau tekan kene\"\n")
    p = miwiti_editor(layar, binari, td, (str(suwe),), HOME=str(omah),
                      JOWO_BIN=str(JOWO), JOWO_EDITOR_WATES="8")
    try:
        cek("editor berkas suwe katon",
            layar.fokus("suwe.jowo - Jowo IDE") is not None)
        time.sleep(0.8)
        tata = panggon(layar, td, "suwe.png")
        wiwit = time.time()
        fokus_editor(layar)
        layar.klik(*tata["ikon"][1])
        weton = enteni_weton(layar, td, "Wates wektu 8 detik liwat", 40)
        cek("editor wates wektu dilaporake",
            "sak grombolan prosese dipateni" in weton
            and "ora tau tekan kene" not in weton.split("[weton]")[-1], weton)
        cek("editor ora nggantung salawase", time.time() - wiwit < 35,
            time.time() - wiwit)
        cek("editor isih urip sawise wates", p.poll() is None, p.poll())
    finally:
        mandheg(p)



# ---------- v0.23.0: LD_PRELOAD mung kanggo rustc ----------

def uji_ld_preload(td):
    """rustc palsu nyathet sakubeng-e: jowo kudu nglepas LD_PRELOAD
    mung kanggo rustc (jemalloc PocketLinux), sanajan jowo dhewe
    dilakokake mawa LD_PRELOAD."""
    cathetan = td / "rustc-palsu.log"
    palsu = td / "rustc-palsu"
    palsu.write_text(
        "#!/bin/sh\n"
        f'echo "LD_PRELOAD=[$LD_PRELOAD] $*" >> {cathetan}\n'
        'if [ "$1" = "-vV" ]; then echo "rustc 1.0.0-palsu"; '
        'echo "host: x86_64-unknown-linux-gnu"; exit 0; fi\n'
        'weton=""\n'
        'nalika=0\n'
        'for a in "$@"; do if [ "$nalika" = 1 ]; then weton="$a"; nalika=0; fi; '
        'if [ "$a" = "-o" ]; then nalika=1; fi; done\n'
        'printf "#!/bin/sh\\necho halo-saka-rustc-palsu\\n" > "$weton"\n'
        'chmod +x "$weton"\n')
    palsu.chmod(0o755)
    sumber = tulis(td, "preload.jowo", 'nulis "halo"\n')
    lingkungan = dict(ENV, RUSTC=str(palsu), HOME=str(td),
                      LD_PRELOAD="/lib/x86_64-linux-gnu/libz.so.1")
    r = subprocess.run([str(JOWO), str(sumber)], cwd=td, env=lingkungan,
                       text=True, capture_output=True, timeout=60)
    cek("jowo mawa LD_PRELOAD tetep mlaku nganti program-e",
        r.returncode == 0 and "halo-saka-rustc-palsu" in r.stdout,
        r.stdout + r.stderr)
    isi = cathetan.read_text() if cathetan.exists() else ""
    cek("rustc -vV lan kompile kalorone tanpa LD_PRELOAD",
        isi.count("LD_PRELOAD=[]") >= 2 and "libz" not in isi, isi)


# ---------- v0.23.0: fitur editor anyar, diklik sungguhan ----------

WARNA = {"tembung kunci": (201, 167, 255), "tulisan": (255, 184, 107),
         "komentar": (143, 160, 186), "angka": (255, 158, 122),
         "jinising": (110, 231, 216)}  # palet glossy kaca-perak v0.18.2


def cacah_warna(gambar, warna, papan):
    return sum(1 for y in range(papan[0], papan[1])
               for x in range(0, gambar.width)
               if gambar.getpixel((x, y)) == warna)


def salin_kode(layar, td):
    klik_kode(layar, td)
    layar.tombol(ord("a"), CTRL)
    layar.tombol(ord("c"), CTRL)
    time.sleep(0.2)
    return waca_clipboard(layar)


def uji_editor_v023(layar, td, binari):
    omah = td / "omah"
    berkas = omah / "warna.jowo"
    berkas.write_text(
        '# Komentar é Jowo\n'
        'fungsi etung(biji: utuh) -> tulisan:\n'
        '    yen biji >= 17 lan bener:\n'
        '        mbalekake "lulus # dudu komentar"\n'
        '    mbalekake "durung"\n'
        '\n'
        'nulis etung(42), 1.5\n')
    p = miwiti_editor(layar, binari, omah, (str(berkas),), HOME=str(omah),
                      JOWO_BIN=str(JOWO))
    try:
        cek("v023 editor katon", layar.fokus("warna.jowo - Jowo IDE") is not None)
        time.sleep(0.8)
        tata = panggon(layar, td, "v023.png")
        cek("v023/v0.18.2: sidebar lan panel kabukak, golek-ganti ndhelik",
            tata["panel"] is not None and tata["sisih"], tata)
        for jeneng, warna in WARNA.items():
            cek(f"v023 pewarnaan {jeneng} ing layar",
                cacah_warna(tata["gambar"], warna, tata["kode"]) > 15,
                cacah_warna(tata["gambar"], warna, tata["kode"]))

        # Golek-ganti mung katon nalika dijaluk (Ctrl+F), pilihan
        # tenan, banjur ganti siji lan ganti kabeh sisane; é ing
        # komentar ora rusak. Escape nutup maneh.
        fokus_editor(layar)
        layar.tombol(ord("f"), CTRL)
        time.sleep(0.5)
        isian, tombol = panggon_golek(layar, td)
        cek("v023 Ctrl+F mbukak golek-ganti: loro isian, telung tombol",
            len(isian) == 2 and len(tombol) == 3, (isian, tombol))
        golek_t, ganti_t, ganti_kabeh_t = tombol
        layar.klik(*isian[0])
        layar.ketik("biji")
        layar.klik(*golek_t)
        weton = enteni_weton(layar, td, "Ketemu", 15)
        cek("v023 golek ketemu baris 2", 'Ketemu "biji" ing baris 2' in weton, weton)
        fokus_editor(layar)
        isian, tombol = panggon_golek(layar, td)
        golek_t, ganti_t, ganti_kabeh_t = tombol
        layar.klik(*isian[1])
        layar.ketik("skor")
        layar.klik(*ganti_t)
        weton = enteni_weton(layar, td, "ing baris 3", 15)
        cek("v023 ganti siji banjur nuduhake sabanjure",
            'Ketemu "biji" ing baris 3' in weton, weton)
        fokus_editor(layar)
        layar.klik(*ganti_kabeh_t)
        weton = enteni_weton(layar, td, "Wis diganti 1 panggonan", 15)
        cek("v023 ganti kabeh sisane", "Wis diganti 1 panggonan" in weton, weton)
        fokus_editor(layar)
        layar.tombol(ord("s"), CTRL)
        time.sleep(0.6)
        isi = berkas.read_text()
        cek("v023 asil ganti kasimpen, UTF-8 wutuh",
            "biji" not in isi and isi.count("skor") == 2
            and "# Komentar é Jowo" in isi, isi)
        layar.klik(*golek_t)
        weton = enteni_weton(layar, td, "Ora ketemu", 15)
        cek("v023 golek sing ora ana cetha", 'Ora ketemu: "biji"' in weton, weton)
        fokus_editor(layar)
        layar.tombol(ESC)
        time.sleep(0.5)
        tata = panggon(layar, td)
        dhuwur_tutup = tata["kode"][1] - tata["kode"][0]
        cek("v023 Escape nutup golek-ganti, kode bali jembar",
            dhuwur_tutup > 330, tata["kode"])

        # Ukuran aksara liwat pintasan: Ctrl++ kaping telu
        # nggedhekake piksel tembung kunci; Ctrl+- mbalekake.
        sadurunge = cacah_warna(tata["gambar"], WARNA["tembung kunci"], tata["kode"])
        fokus_editor(layar)
        for _ in range(3):
            layar.tombol(ord("="), CTRL)
        time.sleep(0.6)
        gedhe = panggon(layar, td, "v023-gedhe.png")
        cek("v023 aksara luwih gedhe tenan",
            cacah_warna(gedhe["gambar"], WARNA["tembung kunci"], gedhe["kode"]) > sadurunge,
            (sadurunge, cacah_warna(gedhe["gambar"], WARNA["tembung kunci"], gedhe["kode"])))
        for _ in range(3):
            layar.tombol(ord("-"), CTRL)
        time.sleep(0.5)

        # Gaya Terang saka pill Tema: papan kode putih, banjur
        # muter Gelap lan bali Glossy.
        tata = panggon(layar, td)
        tata_aktivitas = tata["aktivitas"][-1]
        fokus_editor(layar)
        layar.klik(*tata_aktivitas)
        time.sleep(0.7)
        padhang = gambar_saiki(layar, td, "v023-padhang.png")
        cek("v023 gaya terang tenan",
            sum(min(padhang.getpixel((800, y))) > 225
                for y in range(tata["kode"][0], tata["kode"][1])) > 200,
            padhang.getpixel((800, tata["kode"][0] + 60)))
        # Pill Tema muter kabeh gaya (v0.18.2: glossy -> terang ->
        # gelap -> glossy); klik nganti papan glossy bali.
        tata = None
        for _ in range(3):
            fokus_editor(layar)
            layar.klik(*tata_aktivitas)
            time.sleep(0.7)
            try:
                # panggon mung cocog glossy (pill perak padhet);
                # Terang/Gelap gagal deteksi pill, dadi sukses
                # panggon = wis bali glossy.
                tata = panggon(layar, td, "v023-peteng.png")
                break
            except AssertionError:
                tata = None
                continue
        cek("v023 bali gaya glossy lan warna bali",
            tata is not None
            and cacah_warna(tata["gambar"], WARNA["tembung kunci"], tata["kode"]) > 15,
            tata["gambar"].getpixel((800, tata["kode"][0] + 60)) if tata else None)

        # Cithakan saka menu Berkas: isi dijupuk saka editor
        # (clipboard) lan dikompile tenan, dudu mung katon.
        for item, jeneng, tandha in (
                (5, "dhasar", "Gunggung 1 nganti 5"),
                (6, "gui", "nganggo gui"),
                (7, "web", "nganggo web")):
            klik_menu(layar, td, 0, item)
            time.sleep(0.4)
            isi = salin_kode(layar, td)
            cek(f"v023 cithakan {jeneng} ing editor", tandha in isi, isi[:200])
            asil = kompile(tulis(td, f"cithakan-{jeneng}.jowo", isi),
                           td / f"cithakan-{jeneng}")
            cek(f"v023 cithakan {jeneng} dikompile", asil.exists(), asil)
            if jeneng == "dhasar":
                r = subprocess.run([str(asil)], text=True, capture_output=True,
                                   timeout=10)
                cek("v023 cithakan dhasar mlaku",
                    "Gunggung 1 nganti 5: 15" in r.stdout, r.stdout)
    finally:
        mandheg(p)

    # Galat kompile: kursor mlumpat menyang baris galat (diketik ing
    # kana, dudu mung pesen), editor mawa LD_PRELOAD kaya PocketLinux.
    galat = omah / "galat.jowo"
    galat.write_text('nulis "siji"\nnulis "loro"\nnulis ora_ana_babar_blas\n')
    lingkungan = {}
    if Path("/lib/x86_64-linux-gnu/libz.so.1").exists():
        lingkungan["LD_PRELOAD"] = "/lib/x86_64-linux-gnu/libz.so.1"
    p = miwiti_editor(layar, binari, omah, (str(galat),), HOME=str(omah),
                      JOWO_BIN=str(JOWO), **lingkungan)
    try:
        cek("v023 editor galat katon (LD_PRELOAD urip)",
            layar.fokus("galat.jowo - Jowo IDE") is not None)
        time.sleep(0.8)
        tata = panggon(layar, td, "v023-galat.png")
        fokus_editor(layar)
        layar.klik(*tata["ikon"][0])  # Kompile
        weton = enteni_weton(layar, td, "Kursor dipindhah menyang baris 3", 60)
        cek("v023 galat lan pesen mlumpat ing panel",
            "ora dikenal" in weton
            and "Kursor dipindhah menyang baris 3" in weton, weton)
    finally:
        mandheg(p)
    p = miwiti_editor(layar, binari, omah, (str(galat),), HOME=str(omah),
                      JOWO_BIN=str(JOWO))
    try:
        layar.fokus("galat.jowo - Jowo IDE")
        time.sleep(0.8)
        tata = panggon(layar, td, "v023-galat2.png")
        fokus_editor(layar)
        layar.klik(*tata["ikon"][0])
        time.sleep(6)  # kompile galat cendhak; UI meneng nganti rampung
        fokus_editor(layar)
        layar.ketik("z")
        time.sleep(0.4)
        layar.tombol(ord("s"), CTRL)
        time.sleep(0.6)
        baris_isi = galat.read_text().splitlines()
        cek("v023 ketikan sawise galat mlebu baris 3",
            baris_isi[0] == 'nulis "siji"' and baris_isi[1] == 'nulis "loro"'
            and "z" in baris_isi[2] and "ora_ana_babar_blas" in baris_isi[2],
            baris_isi)
    finally:
        mandheg(p)

    # Tanpa rustc: backend asli gawan (Tahap 4D) tetep bisa kompile,
    # ora nggantung lan binari digawe tenan.
    omah_kosong = td / "omah-tanpa-rustc"
    omah_kosong.mkdir()
    berkas2 = omah_kosong / "halo.jowo"
    berkas2.write_text('nulis "halo"\n')
    p = miwiti_editor(layar, binari, omah_kosong, (str(berkas2),),
                      HOME=str(omah_kosong), JOWO_BIN=str(JOWO),
                      PATH="/usr/bin:/bin")
    try:
        cek("v023 editor tanpa rustc katon",
            layar.fokus("halo.jowo - Jowo IDE") is not None)
        time.sleep(0.8)
        tata = panggon(layar, td, "v023-rustc.png")
        if shutil.which("rustc", path="/usr/bin:/bin") or Path("/usr/bin/rustc").exists():
            print("LEWATI rustc ilang: rustc sistem ana ing mesin iki")
        else:
            fokus_editor(layar)
            layar.klik(*tata["ikon"][0])  # Kompile
            weton = enteni_weton(layar, td, "Kode weton: 0", 20)
            cek("kompile tanpa rustc kasil backend asli",
                "Kode weton: 0" in weton, weton)
            cek("binari digawe tanpa rustc",
                (omah_kosong / "halo").exists())
    finally:
        mandheg(p)



# ---------- v0.24.0: wit, akeh tab, piranti latar, diklik sungguhan ----------

def tab_tab(layar, td):
    """Tab notebook saka piksel: gugus tulisan tandha lan gugus
    cilik tombol x ing sandhinge, urut kiwa menyang tengen.
    Baris tab ana ndhuwur breadcrumb (kode[0]-70..-30)."""
    lengkap.gerak(layar, 600, 79, ngenteni=0.15)
    p = panggon(layar, td, "tab.png")
    g = p["gambar"]
    y_tab = p["kode"][0] - 48
    xs = [x for x in range(p["kode_x"] - 10, p["jembar"] - 100)
          if any(min(g.getpixel((x, y))) > 110
                 for y in range(y_tab - 9, y_tab + 10))]
    asil = []
    for a, b in _gugus(xs, 9):
        if b - a > 15:
            asil.append({"tandha": ((a + b) // 2, y_tab),
                         "kiwa": a, "tengen": b})
        elif asil and "tutup" not in asil[-1]:
            asil[-1]["tutup"] = ((a + b) // 2, y_tab)
    return asil


def baris_wit(layar, td):
    """Baris wit PROYEK sing katon saka piksel sidebar glossy.

    Mung wilayah wit (ngisor judhul PROYEK, ndhuwur STRUKTUR):
    latar sidebar peteng teal utawa pilihan teal dudu tulisan."""
    p = panggon(layar, td, "wit.png")
    g = p["gambar"]
    def latar(q):
        # Latar sidebar gradasi teal (ndhuwur luwih padhang) lan
        # pilihan teal dudu tulisan; tulisan wit padhang >150.
        return max(q) < 150
    # Pinggir tengen sidebar (garis cyan) ora diitung: mung
    # wilayah tulisan wit, lan baris kudu ana >=2 piksel tulisan.
    x_akhir = p["kode_x"] - 45
    ys = [y for y in range(155, p["kahanan"] - 155)
          if sum(not latar(g.getpixel((x, y)))
                 for x in range(14, x_akhir)) >= 2]
    asil = []
    for a, b in _gugus(ys, 4):
        if b - a < 4:
            continue
        xs = [x for x in range(14, x_akhir)
              if any(not latar(g.getpixel((x, y))) for y in range(a, b + 1))]
        asil.append({"y": (a + b) // 2, "kiwa": min(xs), "tengen": max(xs)})
    return asil


def klik_baris_wit(layar, baris):
    fokus_editor(layar)
    layar.klik(baris["kiwa"] + 28, baris["y"])
    time.sleep(0.5)


def tombol_batalake(layar, td):
    """Tombol Batalake (ed-cilik padhang) ing sirah panel ngisor,
    utawa None yen ndhelik. Sirah panel = panel[0]..panel[0]+44;
    Batalake ana tengen, sadurunge tombol tutup panel."""
    p = panggon(layar, td, "batalake.png")
    if p["panel"] is None:
        return None
    g, y1 = p["gambar"], p["panel"][0]
    xs = [x for x in range(p["jembar"] // 2, p["jembar"] - 30)
          if sum(min(g.getpixel((x, y))) > 180
                 for y in range(y1 + 4, y1 + 42)) > 16]
    gugus = [(a, b) for a, b in _gugus(xs, 4) if b - a > 40]
    if not gugus:
        return None
    a, b = gugus[-1]
    return (a + b) // 2, y1 + 23


def klik_tutup_reged(layar, td, indeks):
    # Klik x nganti dialog-e katon: klik kapisan ing Xvfb tanpa
    # pangatur jendela asring mung kanggo fokus, persis panah wit.
    for _ in range(4):
        fokus_editor(layar)
        layar.klik(*tab_tab(layar, td)[indeks]["tutup"])
        time.sleep(0.5)
        if judhul_ana(layar, "Owahan durung kasimpen"):
            return True
    return False


def uji_editor_v024(layar, td, binari):
    proyek = td / "v024"
    (proyek / "njero").mkdir(parents=True)
    (proyek / "njero" / "c.jowo").write_text('nulis "C"\n')
    (proyek / "a.jowo").write_text('nulis "A"\n')
    (proyek / "b.jowo").write_text('nulis "B"\n')
    (proyek / "suwe.jowo").write_text(
        'nulis "WETON-WIWITAN"\nturu(30)\nnulis "RAMPUNG-SUWE"\n')
    (proyek / ".didhelikake.jowo").write_text('nulis "x"\n')
    p = miwiti_editor(layar, binari, proyek, (str(proyek / "a.jowo"),),
                      HOME=str(proyek), JOWO_BIN=str(JOWO))
    sumber = None
    try:
        cek("v024 editor katon", layar.fokus("a.jowo - Jowo IDE") is not None)
        time.sleep(0.8)
        baris = baris_wit(layar, td)
        cek("v024 wit: oyod, wadhah nutup, telung berkas (sing didhelikake ora)",
            len(baris) == 5 and len(tab_tab(layar, td)) == 1,
            (baris, tab_tab(layar, td)))
        klik_baris_wit(layar, baris[3])  # b.jowo
        cek("v024 berkas saka wit dadi tab kapindho",
            judhul_ana(layar, "b.jowo - Jowo IDE")
            and len(tab_tab(layar, td)) == 2, layar.jendela())
        # Panah wadhah dibukak: isi njero lagi katon saiki (malas).
        # Klik panah nganti barise tambah: klik kapisan ing Xvfb
        # tanpa pangatur jendela asring mung kanggo fokus.
        for _ in range(4):
            baris = baris_wit(layar, td)
            if len(baris) > 5:
                break
            fokus_editor(layar)
            layar.klik(baris[1]["kiwa"] + 3, baris[1]["y"])
            time.sleep(0.5)
        baris = baris_wit(layar, td)
        cek("v024 wadhah wit kabukak ing panggone", len(baris) == 6, baris)
        klik_baris_wit(layar, baris[2])  # njero/c.jowo
        cek("v024 berkas njero wadhah dadi tab katelu",
            judhul_ana(layar, "c.jowo - Jowo IDE")
            and len(tab_tab(layar, td)) == 3, layar.jendela())
        klik_baris_wit(layar, baris_wit(layar, td)[3])  # a.jowo maneh
        cek("v024 berkas sing wis kabukak ora dobel saka wit",
            judhul_ana(layar, "a.jowo - Jowo IDE")
            and len(tab_tab(layar, td)) == 3, layar.jendela())

        # Owahi loro tab, pindhah-pindhah: isi, reged, lan kursor
        # saben tab ora ilang. Ketikan "-bali" kudu tiba ing pungkasan
        # komentar a, papan kursor-e ditinggal.
        klik_kode(layar, td)
        layar.tombol(ord("a"), CTRL)
        ketik_kode(layar, 'nulis "A-ASIL"\n# tandha-a')
        fokus_editor(layar)
        layar.klik(*tab_tab(layar, td)[1]["tandha"])  # b
        time.sleep(0.4)
        klik_kode(layar, td)
        layar.tombol(ord("a"), CTRL)
        ketik_kode(layar, 'nulis "B-OWAH"\n# tandha-b')
        fokus_editor(layar)
        layar.klik(*tab_tab(layar, td)[0]["tandha"])  # a maneh
        time.sleep(0.4)
        cek("v024 tab a isih reged sawise pindhah",
            judhul_ana(layar, "* a.jowo - Jowo IDE"), layar.jendela())
        fokus_editor(layar)
        layar.ketik("-bali")
        time.sleep(0.3)
        cek("v024 isi lan kursor tab a wutuh",
            salin_kode(layar, td) == 'nulis "A-ASIL"\n# tandha-a-bali',
            salin_kode(layar, td))
        fokus_editor(layar)
        layar.klik(*tab_tab(layar, td)[1]["tandha"])
        time.sleep(0.4)
        cek("v024 isi tab b dhewe, ora ketuker a",
            salin_kode(layar, td) == 'nulis "B-OWAH"\n# tandha-b'
            and judhul_ana(layar, "* b.jowo - Jowo IDE"),
            layar.jendela())

        # Nutup tab reged liwat tombol x-ne: batal njaga, Ya mbuwang,
        # berkas ing disk ora owah.
        cek("v024 nutup tab reged takon dhisik",
            klik_tutup_reged(layar, td, 1)
            and layar.fokus("Owahan durung kasimpen") is not None,
            layar.jendela())
        layar.tombol(ESC)
        time.sleep(0.5)
        cek("v024 batal nutup njaga tab reged", len(tab_tab(layar, td)) == 3)
        cek("v024 konfirmasi nutup maneh",
            klik_tutup_reged(layar, td, 1)
            and layar.fokus("Owahan durung kasimpen") is not None,
            layar.jendela())
        layar.tombol(ord("y"), ALT)
        time.sleep(0.6)
        cek("v024 tab reged katutup, disk ora owah",
            len(tab_tab(layar, td)) == 2
            and (proyek / "b.jowo").read_text() == 'nulis "B"\n',
            tab_tab(layar, td))

        # Kompile tab aktif (a, dudu c sing uga kabukak) ing latar.
        fokus_editor(layar)
        layar.klik(*tab_tab(layar, td)[0]["tandha"])
        time.sleep(0.4)
        tata = panggon(layar, td, "v024-kompile.png")
        fokus_editor(layar)
        layar.klik(*tata["ikon"][0])
        weton = enteni_weton(
            layar, td, (f"Bangun {proyek / 'a.jowo'} dadi", "Kode weton: 0"), 90)
        cek("v024 kompile tab aktif kasil", "Kode weton: 0" in weton, weton)
        r = subprocess.run([str(proyek / "a")], text=True,
                           capture_output=True, timeout=10)
        cek("v024 binari tab aktif mlaku",
            r.returncode == 0 and "A-ASIL" in r.stdout, r.stdout + r.stderr)
        cek("v024 tab c ora melu kasimpen utawa dikompile",
            not (proyek / "njero" / "c").exists())

        # Dialog saringan .jowo kaping pindho: sing kapisan mbukak b,
        # kapindho mung milih tab-e.
        for cacah in (3, 3):
            fokus_editor(layar)
            layar.tombol(ord("o"), CTRL)
            cek("v024 dialog bukak saringan",
                layar.fokus("Bukak berkas Jowo") is not None)
            time.sleep(0.6)
            layar.tombol(ord("l"), CTRL)
            time.sleep(0.4)
            layar.ketik(str(proyek / "b.jowo"))
            time.sleep(0.4)
            layar.tombol(RETURN)
            time.sleep(0.8)
            cek(f"v024 dialog: tab tetep {cacah}, b aktif",
                judhul_ana(layar, "b.jowo - Jowo IDE")
                and len(tab_tab(layar, td)) == cacah, layar.jendela())

        fokus_editor(layar)
        layar.tombol(ord("n"), CTRL)
        time.sleep(0.5)
        cek("v024 Ctrl+N tab cithakan anyar", len(tab_tab(layar, td)) == 4)
        fokus_editor(layar)
        layar.tombol(ord("w"), CTRL)
        time.sleep(0.5)
        cek("v024 Ctrl+W nutup tab resik tanpa takon",
            len(tab_tab(layar, td)) == 3
            and not judhul_ana(layar, "Owahan durung kasimpen"), layar.jendela())

        # Pamisah paned diseret tenan, banjur dibalekake.
        tata = panggon(layar, td, "v024-paned.png")
        lengkap.seret(layar, tata["kode_x"] - 2, 380, tata["kode_x"] + 78, 380)
        jembar_anyar = panggon(layar, td, "v024-paned2.png")["kode_x"]
        cek("v024 pamisah paned pindhah diseret",
            jembar_anyar > tata["kode_x"] + 40, (tata["kode_x"], jembar_anyar))
        lengkap.seret(layar, jembar_anyar - 2, 380, tata["kode_x"] - 2, 380)
        time.sleep(0.4)

        # Menu konteks papan kode lan tooltip ikon.
        tata = panggon(layar, td, "v024-konteks.png")
        sadurunge = {w for w, _ in layar.jendela()}
        fokus_editor(layar)
        lengkap.klik_tengen(layar, tata["kode_x"] + 220, tata["kode"][0] + 60)
        cek("v024 menu konteks editor katon",
            lengkap.jendela_anyar(layar, sadurunge) is not None, layar.jendela())
        layar.tombol(ESC)
        time.sleep(0.5)
        sadurunge = {w for w, _ in layar.jendela()}
        lengkap.gerak(layar, *tata["ikon"][0], ngenteni=0.2)
        cek("v024 tooltip ikon kompile katon",
            lengkap.jendela_anyar(layar, sadurunge, wates=4) is not None,
            layar.jendela())
        lengkap.gerak(layar, 500, 400, ngenteni=0.2)

        # Berkas diseret saka program GTK liya menyang papan kode.
        seretan = td / "seretan.jowo"
        seretan.write_text('nulis "saka seretan"\n')
        sumber = subprocess.Popen(
            [sys.executable,
             str(tulis(td, "sumber_seret_editor.py", lengkap.SERET_SUMBER)),
             "file://" + str(seretan)],
            env=layar.env(), stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True)
        cek("v024 program sumber seretan katon",
            layar.fokus("SumberSeret") is not None)
        time.sleep(0.8)
        w = [w for w, j in layar.jendela() if j == "SumberSeret"][-1]
        x, y, j, d = lengkap.geometri(layar, w)
        lengkap.seret(layar, x + j // 2, y + d // 2, 360, 420,
                      langkah=24, ngenteni=0.08)
        time.sleep(0.8)
        cek("v024 berkas diseret kabukak dadi tab",
            judhul_ana(layar, "seretan.jowo - Jowo IDE"), layar.jendela())
        # Jendela sumber nutupi baris pill; tutup dhisik sadurunge
        # ngetung tab saka piksel.
        sumber.terminate()
        sumber = None
        time.sleep(0.6)
        cek("v024 tab seretan dadi tab kapapat",
            len(tab_tab(layar, td)) == 4, layar.jendela())

        # Program alon ing latar: weton wiwitan mili sadurunge
        # rampung, jendela tetep bisa pindhah tab lan diketik, banjur
        # dibatalake saka panel.
        klik_baris_wit(layar, baris_wit(layar, td)[5])  # suwe.jowo
        cek("v024 tab suwe kabukak",
            judhul_ana(layar, "suwe.jowo - Jowo IDE"), layar.jendela())
        tata = panggon(layar, td, "v024-suwe.png")
        fokus_editor(layar)
        layar.klik(*tata["ikon"][1])  # Lakokake
        weton = enteni_weton(layar, td, "WETON-WIWITAN", 90)
        cek("v024 weton mili sadurunge rampung",
            "WETON-WIWITAN" in weton and "Kode weton:" not in weton
            and "Lagi mlaku ing latar" in weton, weton)
        cek("v024 tombol Batalake katon sajrone mlaku",
            tombol_batalake(layar, td) is not None)
        fokus_editor(layar)
        layar.klik(*tab_tab(layar, td)[0]["tandha"])  # a
        time.sleep(0.4)
        klik_kode(layar, td)
        layar.tombol(0xff57, CTRL)  # Ctrl+End
        layar.ketik("# urip")
        time.sleep(0.4)
        cek("v024 jendela bisa diketik sajrone piranti mlaku",
            judhul_ana(layar, "* a.jowo - Jowo IDE"), layar.jendela())
        fokus_editor(layar)
        layar.klik(*tombol_batalake(layar, td))
        weton = enteni_weton(layar, td, "Dibatalake pangguna", 20)
        cek("v024 batalake mateni grombolan, program ora rampung",
            "Dibatalake pangguna" in weton
            and "RAMPUNG-SUWE" not in weton.split("[weton]")[-1]
            and "WETON-WIWITAN" in weton, weton)
        cek("v024 tombol Batalake ndhelik maneh",
            tombol_batalake(layar, td) is None)
        cek("v024 ketikan sajrone mlaku ora ilang",
            salin_kode(layar, td).endswith("# urip"), salin_kode(layar, td))
    finally:
        if sumber:
            sumber.terminate()
        mandheg(p)

    # Kompiler alon (pembungkus JOWO_BIN sing turu dhisik): galat
    # kudu mlumpat menyang tab sing digarap sanajan pangguna wis
    # pindhah, lan asil Rapikake dibuwang yen isi owah sajrone mlaku.
    alon = td / "jowo-alon"
    alon.write_text(f'#!/bin/sh\nsleep 4\nexec "{JOWO}" "$@"\n')
    alon.chmod(0o755)
    omah = td / "v024-alon"
    omah.mkdir()
    galat = omah / "galat.jowo"
    galat.write_text('nulis "siji"\nnulis "loro"\nnulis ora_ana_babar_blas\n')
    (omah / "liyane.jowo").write_text('nulis "liyane"\n')
    p = miwiti_editor(layar, binari, omah,
                      (str(galat), str(omah / "liyane.jowo")),
                      HOME=str(omah), JOWO_BIN=str(alon))
    try:
        cek("v024 editor alon katon",
            layar.fokus("galat.jowo - Jowo IDE") is not None)
        time.sleep(0.8)
        tata = panggon(layar, td, "v024-alon.png")
        fokus_editor(layar)
        layar.klik(*tata["ikon"][0])  # Kompile galat, 4 detik turu
        fokus_editor(layar)
        layar.klik(*tab_tab(layar, td)[1]["tandha"])  # pindhah liyane
        time.sleep(0.3)
        cek("v024 pindhah tab sajrone kompile alon",
            judhul_ana(layar, "liyane.jowo - Jowo IDE"), layar.jendela())
        # Enteni judhul-e bali (dudu panel: nyalin panel mindhah
        # fokus saka papan kode sing lagi wae mlumpat).
        pungkasan = time.time() + 40
        while time.time() < pungkasan and not judhul_ana(
                layar, "galat.jowo - Jowo IDE"):
            time.sleep(0.25)
        cek("v024 galat mlumpat bali menyang tab sing digarap",
            judhul_ana(layar, "galat.jowo - Jowo IDE"),
            layar.jendela())
        fokus_editor(layar)
        layar.ketik("z")
        time.sleep(0.3)
        layar.tombol(ord("s"), CTRL)
        time.sleep(0.6)
        baris_isi = galat.read_text().splitlines()
        cek("v024 ketikan sawise mlumpat mlebu baris 3 tab galat",
            baris_isi[0] == 'nulis "siji"' and "z" in baris_isi[2]
            and (omah / "liyane.jowo").read_text() == 'nulis "liyane"\n',
            baris_isi)
        weton = salin_weton(layar, td)
        cek("v024 galat lan pesen mlumpat ing panel",
            "ora dikenal" in weton
            and "Kursor dipindhah menyang baris 3" in weton, weton)

        klik_kode(layar, td)
        layar.tombol(ord("a"), CTRL)
        ketik_kode(layar, "iki x=1\nnulis x")
        klik_menu(layar, td, 1, 2)  # Rapikake alon
        klik_kode(layar, td)
        layar.tombol(0xff57, CTRL)
        layar.tombol(RETURN)
        layar.ketik("# anyar")
        weton = enteni_weton(layar, td, "asile dibuwang", 40)
        cek("v024 rapikake dibuwang yen isi owah sajrone mlaku",
            "ketikan anyar ora ilang" in weton, weton)
        isi = salin_kode(layar, td)
        cek("v024 ketikan anyar wutuh, ora ketimpa asil rapi",
            "iki x=1" in isi and "# anyar" in isi, isi)
    finally:
        mandheg(p)


# ---------- Screenshot modern: proyek tenan, ukuran biyasa lan cilik ----------

def uji_editor_v0182(layar, td, binari):
    """v0.18.2: migrasi gaya kaca-perak -> Glossy, Ctrl+P berkas,
    STRUKTUR klik lompat, minimap klik lompat, panel
    Masalah/Hansip nyata, pengaturan gaya/proyek/berkas kasimpen."""
    proyek = td / "proyek0182"
    (proyek / "src").mkdir(parents=True)
    (proyek / "inti.jowo").write_text(
        '# inti\nfungsi siji() -> utuh:\n    mbalekake 1\n'
        'nulis siji()\n')
    (proyek / "tampilan.jowo").write_text(
        '# tampilan\nfungsi judhul() -> tulisan:\n'
        '    mbalekake "Proyek"\n')
    (proyek / "src" / "data.jowo").write_text(
        '# data\n' + "".join(
            f"fungsi nilai{n}() -> utuh:\n    mbalekake {n}\n\n"
            for n in range(1, 30)))
    omah = td / "omah0182"
    pengaturan = omah / ".config" / "jowo" / "editor-pengaturan.txt"
    pengaturan.parent.mkdir(parents=True)
    pengaturan.write_text("gaya=kaca-perak\n")
    p = miwiti_editor(layar, binari, proyek,
                      (str(proyek / "inti.jowo"),),
                      HOME=str(omah), JOWO_BIN=str(JOWO))
    try:
        cek("v0182 editor katon",
            layar.fokus("inti.jowo - Jowo IDE") is not None,
            layar.jendela())
        time.sleep(0.8)
        tata = panggon(layar, td, "v0182-glossy.png")
        cek("v0182 migrasi kaca-perak dadi Glossy (pill perak + sidebar)",
            tata["sisih"] and tata["panel"] is not None, tata["kode"])
        # Ctrl+P: cari berkas proyek, klik hasil mbukak tab data.
        fokus_editor(layar)
        layar.tombol(ord("p"), CTRL)
        time.sleep(0.5)
        layar.ketik("data")
        time.sleep(0.8)
        layar.klik(600, 145)
        time.sleep(0.8)
        cek("v0182 Ctrl+P mbukak src/data.jowo",
            judhul_ana(layar, "data.jowo - Jowo IDE"), layar.jendela())
        # STRUKTUR: klik fungsi ngisor, tampilan kode mlumpat.
        sadurunge = gambar_saiki(layar, td, "v0182-sadurunge.png")
        tata = panggon(layar, td)
        layar.klik(80, tata["kahanan"] - 65)
        time.sleep(0.8)
        sakwise = gambar_saiki(layar, td, "v0182-struktur.png")
        beda_kode = sum(
            1 for y in range(tata["kode"][0] + 30, tata["kode"][1], 3)
            for x in range(tata["kode_x"] + 60, 900, 3)
            if sadurunge.getpixel((x, y)) != sakwise.getpixel((x, y)))
        cek("v0182 klik STRUKTUR mlumpat menyang fungsi",
            beda_kode > 200, beda_kode)
        # Minimap: klik ngisor minimap, kode mlumpat adoh.
        sadurunge = sakwise
        layar.klik(tata["jembar"] - 55, tata["kode"][1] - 40)
        time.sleep(0.8)
        sakwise = gambar_saiki(layar, td, "v0182-minimap.png")
        beda_kode = sum(
            1 for y in range(tata["kode"][0] + 30, tata["kode"][1], 3)
            for x in range(tata["kode_x"] + 60, 900, 3)
            if sadurunge.getpixel((x, y)) != sakwise.getpixel((x, y)))
        cek("v0182 klik minimap mlumpat ing kode", beda_kode > 200,
            beda_kode)
        # Panel Masalah lan Hansip: isi nyata, dudu tab palsu.
        tata = panggon(layar, td)
        layar.klik(tata["kode_x"] + 150, tata["panel"][0] + 20)
        time.sleep(0.6)
        cek("v0182 panel Masalah isi nyata",
            "Ora ana masalah" in salin_weton(layar, td),
            salin_weton(layar, td)[:120])
        tata = panggon(layar, td)
        layar.klik(tata["kode_x"] + 220, tata["panel"][0] + 20)
        time.sleep(0.6)
        cek("v0182 panel Hansip isi nyata",
            "Hansip durung dipriksa" in salin_weton(layar, td),
            salin_weton(layar, td)[:120])
        klik_menu(layar, td, 0, 8)  # Berkas > Metu
        kode = p.wait(timeout=10)
        cek("v0182 metu resik", kode == 0, kode)
        isi = pengaturan.read_text()
        cek("v0182 pengaturan gaya/proyek/berkas kasimpen glossy",
            "gaya=glossy" in isi and "proyek=" in isi
            and "data.jowo" in isi, isi)
    finally:
        mandheg(p)


def uji_screenshot(layar, td, binari):
    toko = td / "toko"
    (toko / "dhata").mkdir(parents=True)
    (toko / "contoh").mkdir()
    (toko / "utama.jowo").write_text(
        '# Kasir toko cilik — Jowo\n'
        '# Ngetung blanja, diskon, lan susuk.\n'
        'nganggo sistem\n'
        '\n'
        'wangun Barang:\n'
        '    jeneng: tulisan\n'
        '    rega: utuh\n'
        '    cacah: utuh\n'
        '\n'
        'fungsi gunggung(dhaptar_blanja: &dhaptar<Barang>) -> utuh:\n'
        '    iki total = 0\n'
        '    kanggo b ing dhaptar_blanja:\n'
        '        total = total + b.rega * b.cacah\n'
        '    mbalekake total\n'
        '\n'
        'fungsi diskon(total: utuh) -> utuh:\n'
        '    yen total >= 200000 lan bener:\n'
        '        mbalekake total * 10 / 100\n'
        '    yen total >= 100000:\n'
        '        mbalekake total * 5 / 100\n'
        '    mbalekake 0\n'
        '\n'
        'iki beras = Barang { jeneng: "Beras 5 kg", rega: 68000, cacah: 2 }\n'
        'iki gula = Barang { jeneng: "Gula pasir", rega: 17500, cacah: 3 }\n'
        'iki lenga = Barang { jeneng: "Lenga goreng", rega: 42000, cacah: 1 }\n'
        'iki blanja = [beras, gula, lenga]\n'
        '\n'
        'iki total = gunggung(&blanja)\n'
        'iki potongan = diskon(total)\n'
        'nulis "Gunggung :", total\n'
        'nulis "Diskon   :", potongan\n'
        'nulis "Kudu bayar:", total - potongan\n')
    for jeneng in ("kasir.jowo", "laporan.jowo", "README.md", "jowo.proyek"):
        (toko / jeneng).write_text("# x\n")
    # Isi screenshot kudu program tenan, dudu hiasan: dikompile lan
    # dilakokake dhisik.
    asil = kompile(toko / "utama.jowo", td / "toko-utama")
    r = subprocess.run([str(asil)], text=True, capture_output=True, timeout=10)
    cek("screenshot: program ing layar mlaku tenan",
        r.returncode == 0 and "Kudu bayar:" in r.stdout, r.stdout + r.stderr)
    (toko / "kasir.jowo").write_text('# Kasir\nnulis "kasir"\n')
    (toko / "laporan.jowo").write_text('# Laporan\nnulis "laporan"\n')
    p = miwiti_editor(layar, binari, toko,
                      (str(toko / "utama.jowo"), str(toko / "kasir.jowo"),
                       str(toko / "laporan.jowo")),
                      HOME=str(toko), JOWO_BIN=str(JOWO))
    try:
        cek("screenshot editor katon",
            layar.fokus("utama.jowo - Jowo IDE") is not None)
        time.sleep(1.0)
        tata = panggon(layar, td, "modern.png")
        dhuwur_kode = tata["kode"][1] - tata["kode"][0]
        cek("screenshot v0.18.2: kode paling gedhe, panel+sidebar kabukak",
            tata["panel"] is not None and tata["sisih"]
            and dhuwur_kode > tata["kahanan"] * 0.45
            and (tata["jembar"] - tata["kode_x"]) * dhuwur_kode
            > tata["jembar"] * tata["kahanan"] * 0.38, tata)
        cek("screenshot v024: telung tab berkas lan wit proyek katon",
            len(tab_tab(layar, td)) == 3 and len(baris_wit(layar, td)) >= 7,
            (tab_tab(layar, td), baris_wit(layar, td)))
        tujuan = dhasar.SCREENSHOT or td / "editor-jowo.png"
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        tata["gambar"].crop((0, 0, tata["jembar"], tata["dhuwur"])).save(tujuan)
        cek("screenshot modern ana isine", tujuan.stat().st_size > 20000,
            tujuan.stat().st_size)
        # Ukuran cilik 1024x640 (Winlator/HP landscape): jendela
        # diowahi ukurane liwat X11, penjelajah ditutup, kode
        # tetep dominan. Lebar minimum IDE glossy ~920 amarga
        # header+pill+segmen; 680 ora dijanjikake.
        cocok = [w for w, j in layar.jendela() if j == "utama.jowo - Jowo IDE"]
        _X.XResizeWindow(ctypes.c_void_p(layar.d), ctypes.c_ulong(cocok[-1]), 1024, 640)
        _X.XFlush(ctypes.c_void_p(layar.d))
        time.sleep(0.8)
        tata = panggon(layar, td, "modern-cilik-sisih.png")
        cek("screenshot cilik: wit lan tab isih kamot ing 1024x640",
            tata["sisih"] and tata["kode"][1] - tata["kode"][0] > 80
            and len(tab_tab(layar, td)) == 3, tata)
        fokus_editor(layar)
        layar.tombol(ord("b"), CTRL)
        time.sleep(0.6)
        tata = panggon(layar, td, "modern-cilik.png")
        dhuwur_kode = tata["kode"][1] - tata["kode"][0]
        cek("screenshot cilik: sidebar katutup, kode luwih jembar ing 1024x640",
            not tata["sisih"]
            and dhuwur_kode > 80
            and tata["jembar"] - tata["kode_x"] > tata["jembar"] * 0.8, tata)
        cilik = tujuan.with_name(tujuan.stem + "-cilik.png")
        tata["gambar"].crop((0, 0, tata["jembar"], tata["dhuwur"])).save(cilik)
        cek("screenshot cilik ana isine", cilik.stat().st_size > 10000,
            cilik.stat().st_size)
    finally:
        mandheg(p)


def main():
    with tempfile.TemporaryDirectory() as t:
        td = Path(t)
        uji_bantuan_isi()
        uji_proses(td)
        uji_jinising(td)
        uji_ld_preload(td)
        if not shutil.which("Xvfb"):
            print("LEWATI editor GUI: Xvfb ora ana")
            print(f"KABEH LULUS ({dhasar.CACAH} pamriksa)")
            return 0
        pustaka = subprocess.run(["ldconfig", "-p"], text=True,
                                 capture_output=True).stdout
        if "libgtk-3.so.0" not in pustaka or not shutil.which("ffmpeg"):
            print("LEWATI editor GUI: GTK3 utawa ffmpeg ora ana")
            print(f"KABEH LULUS ({dhasar.CACAH} pamriksa)")
            return 0
        try:
            import PIL  # noqa: F401
        except ImportError:
            print("LEWATI editor GUI: PIL ora ana")
            print(f"KABEH LULUS ({dhasar.CACAH} pamriksa)")
            return 0
        binari = kompile(ROOT / "ide-jowo/inti.jowo",
                         td / "editor_jowo")
        ldd = subprocess.run(["ldd", str(binari)], text=True,
                             capture_output=True).stdout.lower()
        cek("editor GTK3 tanpa WebKit lan tanpa GtkSourceView",
            "libgtk-3.so.0" in ldd and "webkit" not in ldd
            and "gtksourceview" not in ldd, ldd)
        r = subprocess.run([str(JOWO), "peling",
                            str(ROOT / "ide-jowo/inti.jowo")],
                           cwd=ROOT, env=ENV, text=True, capture_output=True)
        cek("editor dhewe resik peling", "ora ana peling" in r.stdout, r.stdout)
        layar = dhasar.Layar(ukuran=(1280, 820))
        try:
            uji_api(layar, td)
            uji_api_modern(layar, td)
            uji_editor(layar, td, binari)
            uji_editor_liyane(layar, td, binari)
            uji_editor_v023(layar, td, binari)
            uji_editor_v024(layar, td, binari)
            uji_editor_v0182(layar, td, binari)
            uji_screenshot(layar, td, binari)
        finally:
            layar.tutup()
    print(f"KABEH LULUS ({dhasar.CACAH} pamriksa)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
