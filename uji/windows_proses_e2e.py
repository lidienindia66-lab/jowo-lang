#!/usr/bin/env python3
"""E2E portabilitas editor + proses Jowo v0.2.0 (editor padha wiwit Wojo v0.1.5) (non-GUI).

Sumber editor siji kanggo Linux lan Windows; ing kene sing dibuktekake
bageyan sing ora butuh jendela, ing Linux tenan lan cross-compile +
Wine (DUDU PC Windows, dudu Winlator):

- API dalan native sistem (ing_windows/dalan_mutlak/dalan_kanonik/
  dalan_padha): POSIX persis editor lawas kalebu backslash minangka
  aksara jeneng berkas, Windows drive C:\\ lan C:/, UNC, verbatim
  \\\\?\\, relatif, relatif-oyod, relatif-drive, ./.. tanpa liwat oyod,
  lan padha tanpa preduli aksara gedhe/cilik.
- Logika editor sing DIEKSTRAK saka struktur anyar
  ide-jowo/src/logika.jowo apa anane (dudu salinan/fork
  ing uji): jeneng/wadhah/gabung, sinkron wit (dalan_ing_ngisor),
  oyod_wiwitan kalebu System32, dalan_binari .exe, lan mlumpat
  galat kompiler kanonik/verbatim. Urutan golek binari jowo saiki
  urip ing logika.golek_jowo_dalan (dienggo bareng native lan
  HTML), mula fungsi kuwi uga diekstrak saka logika.jowo;
  golek_jowo ing src/aksi.jowo mung bungkus Kahanan sing nelpon
  golek_jowo_dalan lan nuduhake galate, diekstrak kanthi
  transformasi mekanis tanda tangan Kahanan (probe tanpa GUI):
  logika dipindhah menyang probe, weton_katon dadi stub, asil
  tuple dadi tulisan. rustc_ana/priksa_rustc ora ana maneh wiwit
  backend asli dadi gawan (ora butuh rustc).
- golek_program Windows: backslash/drive dudu jeneng PATH, .exe/.com
  miturut PATHEXT, .bat/.cmd ora tau ditebak.
- Proses Windows: argumen spasi/petik/kosong wutuh, stdin, weton
  mili latar, wates wektu lan pembatalan mateni anak LAN putune
  (Job Object), lan KILL_ON_JOB_CLOSE mateni putu sing kari sawise
  anake rampung normal (sinkron lan busak_latar). Anak/putu ing uji
  program Jowo sing nglakokake putune nganggo sistem.lakokake_latar,
  persis jowo.exe nglakokake program.
- Tata letak Windows tenan jowo-editor (probe) + jowo.exe + pustaka/
  ing oyod sing padha tanpa sakubeng: Hansip, Rapikake, lan Peling
  mlaku tanpa rustc, lan galat Hansip tenan saka jowo.exe (dalan
  kanonik verbatim) dikenali logika mlumpat editor.

GUI Win32 dhewe urusan uji GUI; kompile ing njero Windows/Wine
nganggo backend asli tanpa rustc. Tanpa Wine bageyan Windows
DILEWATI cetha, Linux tetep mlaku. Prefix Wine padha karo
windows_e2e.py (JOWO_WINEPREFIX).

Jalankan: python3 uji/windows_proses_e2e.py [jalur-jowo]
Binari utama dari argumen, JOWO_BIN/JOWO, atau asil/jowo.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
    or OYOD / "asil" / "jowo").resolve()
TARGET = "x86_64-pc-windows-gnu"
ENV = dict(os.environ, PATH=os.pathsep.join(
    p for p in os.environ.get("PATH", "").split(os.pathsep)
    if p and Path(p) != Path.home() / ".cargo/bin"))
for _k in ("JOWO_DALAN", "JOWO_PUSTAKA", "JOWO_BIN",
           "WOJO_DALAN", "WOJO_PUSTAKA", "WOJO_BIN", "RUSTC"):
    ENV.pop(_k, None)
PREFIX = Path(os.environ.get(
    "JOWO_WINEPREFIX", Path.home() / ".cache" / "jowo-windows-uji" / "wineprefix"))
GAGAL, LEWATI, CACAH = [], [], 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {str(katerangan)[:700]}"))
    if not kahanan:
        GAGAL.append(jeneng)


def lewati(jeneng, sebab):
    LEWATI.append(jeneng)
    print(f"LEWATI {jeneng}: {sebab}")


def golek_wine():
    for calon in (shutil.which("wine64", path=ENV["PATH"]),
                  shutil.which("wine", path=ENV["PATH"]),
                  "/usr/lib/wine/wine64"):
        if calon and Path(calon).exists():
            return calon
    return None


WINE = golek_wine()


def sebab_windows():
    # Backend asli menulis PE sendiri: prasyarat hanya Wine dan
    # binari bootstrap, bukan rustc/mingw/Cargo.
    ilang = []
    if not JOWO.is_file():
        ilang.append(f"binari Jowo bootstrap ora ana ing {JOWO}")
    if not WINE:
        ilang.append("Wine ora ana")
    return "; ".join(ilang) if ilang else None


def env_wine(**tambahan):
    e = dict(ENV, WINEPREFIX=str(PREFIX), WINEDEBUG="-all",
             WINEDLLOVERRIDES="mscoree,mshtml=")
    e.update({k: str(v) for k, v in tambahan.items()})
    return e


def wine(exe, *argumen, cwd=None, wates=90, **tambahan):
    return subprocess.run([WINE, str(exe), *argumen], text=True,
                          capture_output=True, cwd=cwd, timeout=wates,
                          env=env_wine(**tambahan))


def dalan_windows(dalan):
    """Dalan Unix ing ngisor / dadi Z:\\... (peta gawan Wine)."""
    return "Z:" + str(dalan).replace("/", "\\")


def wine_cmd(exe, *argumen, cwd=None, wates=90, sakubeng=None):
    """Wine nimpa PATH/PATHEXT/USERPROFILE saka Unix, mula skenario
    sakubeng Windows dilebokake liwat cmd.exe Wine dhewe. Argumen ing
    uji iki tanpa spasi lan tanpa & (wadhah sauntara), dadi prentah
    cmd-e prasaja lan cetha."""
    perangan = [f"set {k}={v}" for k, v in (sakubeng or {}).items()]
    perangan.append(" ".join([dalan_windows(exe), *argumen]))
    return subprocess.run([WINE, "cmd", "/c", "&& ".join(perangan)],
                          text=True, capture_output=True, cwd=cwd,
                          timeout=wates, env=env_wine())


def kompile(berkas, weton, windows=False):
    prentah = [str(JOWO), str(berkas), "-o", str(weton)]
    if windows:
        prentah += ["--target", TARGET]
    return subprocess.run(prentah, text=True, capture_output=True,
                          timeout=300, env=ENV)


# Deklarasi editor sing diuji, diekstrak apa anane: blok wiwit
# `fungsi jeneng(` ing kolom nol nganti baris kolom nol sabanjure.
DEKLARASI_LOGIKA = (
    "pamisah_dalan", "aksara_pamisah", "aksara_cilik", "gabung_dalan",
    "panggon_pamisah", "jeneng_saka_dalan", "wadhah_saka_dalan", "mutlak",
    "dalan_ing_ngisor", "oyod_wiwitan", "jeneng_jowo",
    "cocog_ing", "golek_saka", "cocog_dalan_ing", "golek_dalan_saka",
    "tandha_verbatim", "angka_sawise", "pungkasan_angka", "golek_galat",
    "karo_mlumpat_galat", "tandha_dipateni", "dipungkasi_exe",
    "dalan_binari",
    # Urutan pencarian binari jowo pindhah menyang logika.jowo
    # (golek_jowo ing aksi.jowo mung bungkus Kahanan); tanpa iki
    # probe gagal Hansip "golek_jowo_dalan ora dikenal".
    # pustaka_jejer_jowo dipanggil golek_jowo_dalan kanggo
    # ndhisikake calon sing pustaka-ne jangkep ing sampingnya.
    "pustaka_jejer_jowo", "golek_jowo_dalan",
)


def _ekstrak(baris, jeneng):
    wiwit = next(i for i, b in enumerate(baris)
                 if b.startswith(f"fungsi {jeneng}("))
    pungkasan = wiwit + 1
    while pungkasan < len(baris) and (
            not baris[pungkasan] or baris[pungkasan][0].isspace()):
        pungkasan += 1
    return "\n".join(baris[wiwit:pungkasan]).rstrip()


def ekstrak_editor():
    oyod = OYOD / "ide-jowo"
    logika = (oyod / "src" / "logika.jowo").read_text(
        encoding="utf-8").splitlines()
    metu = [_ekstrak(logika, jeneng) for jeneng in DEKLARASI_LOGIKA]
    # golek_jowo ing aksi nampa/mbalekake Kahanan lan nelpon
    # logika.golek_jowo_dalan (diekstrak ing dhuwur saka
    # logika.jowo); probe non-GUI ngilangi bungkus Kahanan kuwi
    # kanthi mekanis, logika urutan goleke tetep persis saka
    # sumber.
    aksi = (oyod / "src" / "aksi.jowo").read_text(
        encoding="utf-8").splitlines()
    golek = _ekstrak(aksi, "golek_jowo")
    golek = golek.replace(
        "fungsi golek_jowo(k: kahanan.Kahanan) -> (kahanan.Kahanan, tulisan):",
        "fungsi golek_jowo() -> tulisan:")
    golek = golek.replace("logika.", "")
    golek = re.sub(r"k = weton_katon\(k, ", "weton_katon(", golek)
    golek = re.sub(r"mbalekake \(k, (.*)\)$", r"mbalekake \1",
                   golek, flags=re.M)
    metu.append(golek)
    return "\n\n".join(metu)


PROBE = r'''
nganggo sistem

wadah tab_dalan: dhaptar<tulisan> = []
wadah galat_baris: utuh = 0
wadah galat_kolom: utuh = 0
wadah pesen_editor: tulisan = ""

fungsi weton_katon(teks: tulisan):
    pesen_editor = teks

__EDITOR__

fungsi tuduh(jeneng: tulisan, nilai: tulisan):
    nulis jeneng + "=" + nilai

fungsi mode_dalan():
    tuduh("win", dadi_tulisan(sistem.ing_windows()))
    tuduh("saiki", sistem.wadhah_saiki())
    tuduh("drive", sistem.dalan_mutlak("C:\\Proyek\\sub\\..\\.\\A.jowo"))
    tuduh("drive_miring", sistem.dalan_mutlak("c:/Proyek//A.jowo"))
    tuduh("unc", sistem.dalan_mutlak("\\\\server\\share\\sub\\..\\..\\..\\A.jowo"))
    tuduh("unc_miring", sistem.dalan_mutlak("//server/share/A.jowo"))
    tuduh("verbatim", sistem.dalan_mutlak("\\\\?\\C:\\Proyek\\A.jowo"))
    tuduh("verbatim_unc", sistem.dalan_mutlak("\\\\?\\UNC\\server\\share\\A.jowo"))
    tuduh("piranti", sistem.dalan_mutlak("\\\\.\\C:"))
    tuduh("oyod_relatif", sistem.dalan_mutlak("\\oyod.jowo"))
    tuduh("relatif", sistem.dalan_mutlak("sub\\..\\x.jowo"))
    tuduh("posix", sistem.dalan_mutlak("/a//b/../c"))
    tuduh("posix_oyod", sistem.dalan_mutlak("/..//."))
    tuduh("drive_oyod", sistem.dalan_mutlak("C:\\..\\.."))
    tuduh("share_oyod", sistem.dalan_mutlak("\\\\server\\share"))
    tuduh("unc_durung", sistem.dalan_mutlak("\\\\server"))
    tuduh("drive_relatif_asing", sistem.dalan_mutlak("Q:berkas.jowo"))
    tuduh("kosong", sistem.dalan_mutlak(""))
    tuduh("padha_kasus", dadi_tulisan(sistem.dalan_padha("C:\\Proyek\\A.jowo", "c:/proyek/a.jowo")))
    tuduh("padha_posix_kasus", dadi_tulisan(sistem.dalan_padha("/Proyek/A.jowo", "/proyek/a.jowo")))
    tuduh("padha_relatif", dadi_tulisan(sistem.dalan_padha("x.jowo", "./sub/../x.jowo")))
    tuduh("padha_kosong", dadi_tulisan(sistem.dalan_padha("", ".")))
    tuduh("kanonik", sistem.dalan_kanonik("."))
    tuduh("kanonik_ilang", "[" + sistem.dalan_kanonik("ora-ana-jowo-uji.jowo") + "]")
    tuduh("jeneng_drive", jeneng_saka_dalan("C:\\Proyek\\A.jowo"))
    tuduh("wadhah_drive_oyod", wadhah_saka_dalan("C:\\A.jowo"))
    tuduh("wadhah_unc", wadhah_saka_dalan("\\\\server\\share\\A.jowo"))
    tuduh("wadhah_posix_oyod", wadhah_saka_dalan("/A.jowo"))
    tuduh("jeneng_backslash", jeneng_saka_dalan("/x/a\\b.jowo"))
    tuduh("gabung_oyod", gabung_dalan(sistem.dalan_mutlak("/"), "a.jowo"))
    tuduh("ngisor", dadi_tulisan(dalan_ing_ngisor(mutlak("sub/a.jowo"), mutlak("."))))
    tuduh("ngisor_oyod", dadi_tulisan(dalan_ing_ngisor(mutlak("a.jowo"), sistem.dalan_mutlak("/"))))
    tuduh("ngisor_awalan", dadi_tulisan(dalan_ing_ngisor("C:\\proyek-liya\\a.jowo", "C:\\proyek")))
    tuduh("ngisor_unc", dadi_tulisan(dalan_ing_ngisor("\\\\SERVER\\Share\\sub\\a.jowo", "\\\\server\\share")))
    tuduh("oyod_argumen", oyod_wiwitan(sistem.wadhah_saiki(), "sub/a.jowo"))
    tuduh("oyod_asing", oyod_wiwitan(mutlak("asing"), ""))
    tuduh("oyod_system32", oyod_wiwitan("C:\\Windows\\System32", ""))
    tuduh("wadhah_binari", sistem.wadhah_binari())
    tuduh("dipateni", tandha_dipateni())
    tuduh("binari", dalan_binari(mutlak("program.jowo")))
    tuduh("binari_exe", dalan_binari(mutlak("a.exe.jowo")))
    tuduh("binari_txt", dalan_binari(mutlak("cathetan.txt")))
    iki tandha = mutlak("Proyek/Berkas.jowo")
    iki weton = "Bosok\n" + tandha_verbatim(salinan(tandha)) + ":3:7: salah\n"
    iki asil = karo_mlumpat_galat(weton, salinan(tandha))
    tuduh("galat_verbatim_baris", dadi_tulisan(asil.1))
    tuduh("galat_verbatim_kolom", dadi_tulisan(asil.2))
    tuduh("galat_verbatim_pesen", dadi_tulisan(ngandhut(asil.0, "Kursor dipindhah menyang baris 3")))

fungsi mode_golek_jowo():
    iki ketemu = golek_jowo()
    tuduh("jowo", ketemu)
    nulis "pesen-wiwit"
    nulis pesen_editor
    nulis "pesen-pungkasan"

fungsi mode_piranti():
    # Persis piranti editor: jowo saka golek_jowo, Hansip berkas
    # tenan, Rapikake/Peling liwat stdin, banjur galat Hansip tenan
    # diliwati logika mlumpat mawa tandha tab sing aksara-ne diganti.
    iki jowo = golek_jowo()
    tuduh("jowo", salinan(jowo))
    iki kode = sistem.lakokake(jowo, ["hansip", argumen(1)], "", "", 30, 1048576)
    tuduh("hansip_kode", dadi_tulisan(kode))
    tuduh("hansip_aman", dadi_tulisan(ngandhut(sistem.weton_pungkasan(), "Hansip: aman")))
    iki jowo2 = golek_jowo()
    kode = sistem.lakokake(jowo2, ["rapikake", "-"], "nulis    1+2\n", "", 30, 1048576)
    tuduh("rapikake_kode", dadi_tulisan(kode))
    tuduh("rapikake_isi", dadi_tulisan(ngandhut(sistem.weton_pungkasan(), "nulis")))
    iki jowo3 = golek_jowo()
    kode = sistem.lakokake(jowo3, ["peling", "-"], "nulis \"halo\"\n", "", 30, 1048576)
    tuduh("peling_kode", dadi_tulisan(kode))
    iki jowo4 = golek_jowo()
    kode = sistem.lakokake(jowo4, ["hansip", argumen(2)], "", "", 30, 1048576)
    tuduh("galat_kode", dadi_tulisan(kode))
    iki galat = sistem.galat_pungkasan()
    nulis "galat-wiwit"
    nulis galat
    nulis "galat-pungkasan"
    iki asil = karo_mlumpat_galat(galat, argumen(3))
    tuduh("galat_baris", dadi_tulisan(asil.1))
    tuduh("galat_kolom", dadi_tulisan(asil.2))
    tuduh("galat_mlumpat", dadi_tulisan(ngandhut(asil.0, "Kursor dipindhah")))

fungsi enteni_latar(id: utuh) -> utuh:
    iki i = 0
    nalika i < 300:
        iki kode = sistem.priksa_latar(id)
        yen kode != -3:
            mbalekake kode
        turu(0.1)
        i = i + 1
    mbalekake -99

fungsi mode_proses():
    iki jinising = argumen(1)
    iki anak = argumen(2)
    iki tandha = argumen(3)
    yen jinising == "argumen":
        iki kode = sistem.lakokake(salinan(anak), ["argumen", "a b", "x\"y", ";$(id)", "-o", ""], "isi stdin", "", 10, 4096)
        tuduh("kode", dadi_tulisan(kode))
        nulis sistem.weton_pungkasan()
    yen jinising == "wates":
        iki kode = sistem.lakokake(salinan(anak), ["anak-turu", salinan(tandha), salinan(anak)], "", "", 1, 4096)
        tuduh("kode", dadi_tulisan(kode))
    yen jinising == "rampung":
        iki kode = sistem.lakokake(salinan(anak), ["anak-rampung", salinan(tandha), salinan(anak)], "", "", 10, 4096)
        tuduh("kode", dadi_tulisan(kode))
    yen jinising == "latar-wates":
        iki id = sistem.lakokake_latar(salinan(anak), ["anak-turu", salinan(tandha), salinan(anak)], "", "", 1, 4096)
        turu(1.6)
        tuduh("kode", dadi_tulisan(sistem.priksa_latar(id)))
    yen jinising == "latar-batal":
        iki id = sistem.lakokake_latar(salinan(anak), ["anak-turu", salinan(tandha), salinan(anak)], "", "", 60, 4096)
        turu(1.0)
        tuduh("dipateni", dadi_tulisan(sistem.pateni_latar(id)))
        tuduh("kode", dadi_tulisan(sistem.priksa_latar(id)))
    yen jinising == "latar-busak":
        iki id = sistem.lakokake_latar(salinan(anak), ["anak-rampung", salinan(tandha), salinan(anak)], "", "", 60, 4096)
        tuduh("kode", dadi_tulisan(enteni_latar(id)))
        tuduh("dibusak", dadi_tulisan(sistem.busak_latar(id)))
    yen jinising == "mili":
        iki id = sistem.lakokake_latar(salinan(anak), ["mili"], "", "", 30, 4096)
        iki katon_dhisik = salah
        iki i = 0
        nalika i < 100 lan ora katon_dhisik:
            yen ngandhut(sistem.weton_latar(id), "siji") lan ora ngandhut(sistem.weton_latar(id), "loro") lan sistem.priksa_latar(id) == -3:
                katon_dhisik = bener
            turu(0.05)
            i = i + 1
        tuduh("mili_dhisik", dadi_tulisan(katon_dhisik))
        tuduh("kode", dadi_tulisan(enteni_latar(id)))
        tuduh("mili_wutuh", dadi_tulisan(ngandhut(sistem.weton_latar(id), "loro")))

yen argumen(0) == "dalan":
    mode_dalan()
yen argumen(0) == "golek-jowo":
    mode_golek_jowo()
yen argumen(0) == "golek":
    tuduh("asil", sistem.golek_program(argumen(1)))
yen argumen(0) == "piranti":
    mode_piranti()
yen argumen(0) == "proses":
    mode_proses()
'''

# Anak/putu program Jowo: putu dijalankan sistem.lakokake_latar,
# persis jowo.exe menjalankan program. Jalur .exe anak sendiri
# diteruskan probe sebagai argumen terakhir mode anak-*.
ANAK_JOWO = '''nganggo sistem

fungsi wiwit_putu(tandha: tulisan, exe: tulisan):
    iki id = sistem.lakokake_latar(exe, ["putu", tandha], "", "", 400, 4096)

yen argumen(0) == "argumen":
    kanggo i ing 1 nganti cacah_argumen() - 1:
        nulis "<" + argumen(i) + ">"
    cocogake sistem.waca_stdin_kabeh():
        Kasil(isi):
            nulis "stdin=<" + isi + ">"
        Kliru(e):
            nulis "stdin=<gagal>"
yen argumen(0) == "putu":
    kanggo i ing 0 nganti 2999:
        nulis_berkas(argumen(1), dadi_tulisan(i))
        turu(0.1)
yen argumen(0) == "anak-turu":
    wiwit_putu(argumen(1), argumen(2))
    turu(120.0)
yen argumen(0) == "anak-rampung":
    wiwit_putu(argumen(1), argumen(2))
    turu(0.6)
    nulis "anak rampung"
yen argumen(0) == "mili":
    nulis "siji"
    turu(2.5)
    nulis "loro"
'''


def waca_tuduh(weton):
    metu = {}
    for baris in weton.splitlines():
        if "=" in baris and not baris.startswith("<"):
            kunci, nilai = baris.split("=", 1)
            if kunci.replace("_", "").isalnum():
                metu[kunci] = nilai
    return metu


def gawe_berkas(dalan, isi="palsu", bisa=False):
    dalan.parent.mkdir(parents=True, exist_ok=True)
    dalan.write_text(isi)
    if bisa:
        dalan.chmod(0o755)
    return dalan


def putu_mati(tandha):
    """Tandha putu ana (pancen tau urip) lan ora owah maneh."""
    if not tandha.is_file():
        return False
    time.sleep(0.4)
    a = tandha.read_text(errors="replace")
    time.sleep(0.8)
    return a != "" and a == tandha.read_text(errors="replace")


def uji_linux(w, probe):
    omah = w / "linux"
    omah.mkdir()
    r = subprocess.run([str(probe), "dalan"], text=True, capture_output=True,
                       cwd=omah, timeout=60, env=ENV)
    d = waca_tuduh(r.stdout)
    saiki = str(omah)
    priksa("Linux dalan POSIX persis lawas, backslash aksara berkas",
           d.get("win") == "false" and d.get("posix") == "/a/c"
           and d.get("posix_oyod") == "/"
           and d.get("relatif") == f"{saiki}/sub\\..\\x.jowo"
           and d.get("jeneng_backslash") == "a\\b.jowo"
           and d.get("kosong") == saiki and d.get("kanonik") == saiki
           and d.get("kanonik_ilang") == "[]", r.stdout + r.stderr)
    priksa("Linux padha persis (aksara gedhe/cilik beda), wit lan binari",
           d.get("padha_posix_kasus") == "false"
           and d.get("padha_relatif") == "true"
           and d.get("padha_kosong") == "false"
           and d.get("ngisor") == "true" and d.get("ngisor_oyod") == "true"
           and d.get("oyod_argumen") == f"{saiki}/sub"
           and d.get("oyod_asing") == f"{saiki}/asing"
           and d.get("binari") == f"{saiki}/program"
           and d.get("binari_txt") == f"{saiki}/cathetan.txt-binari"
           and d.get("dipateni") == "sak grombolan prosese dipateni",
           r.stdout + r.stderr)
    # golek_jowo: jejere, induk (bug zip binari/), PATH, JOWO_BIN ala.
    for jeneng, panggon_probe, panggon_jowo in (
            ("jejere", omah / "jejere" / "probe", omah / "jejere" / "jowo"),
            ("induk", omah / "zip" / "binari" / "probe", omah / "zip" / "jowo")):
        panggon_probe.parent.mkdir(parents=True)
        shutil.copy2(probe, panggon_probe)
        gawe_berkas(panggon_jowo, bisa=True)
        r = subprocess.run([str(panggon_probe), "golek-jowo"], text=True,
                           capture_output=True, cwd=omah, timeout=60,
                           env=dict(ENV, PATH="/ora-ana"))
        priksa(f"Linux golek_jowo {jeneng} tanpa PATH",
               waca_tuduh(r.stdout).get("jowo") == str(panggon_jowo),
               r.stdout + r.stderr)
    path = omah / "path"
    gawe_berkas(path / "jowo", bisa=True)
    dhewe = omah / "dhewe"
    dhewe.mkdir()
    shutil.copy2(probe, dhewe / "probe")
    r = subprocess.run([str(dhewe / "probe"), "golek-jowo"], text=True,
                       capture_output=True, cwd=omah, timeout=60,
                       env=dict(ENV, PATH=str(path)))
    priksa("Linux golek_jowo PATH",
           waca_tuduh(r.stdout).get("jowo") == str(path / "jowo"),
           r.stdout + r.stderr)
    r = subprocess.run([str(dhewe / "probe"), "golek-jowo"], text=True,
                       capture_output=True, cwd=omah, timeout=60,
                       env=dict(ENV, PATH=str(path), JOWO_BIN="/ora/ana/jowo"))
    priksa("Linux JOWO_BIN ala cetha, ora tiba menyang PATH",
           waca_tuduh(r.stdout).get("jowo") == ""
           and "JOWO_BIN disetel" in r.stdout, r.stdout + r.stderr)
    if not any(Path(x).exists() for x in ("/usr/lib/jowo/jowo", "/usr/bin/jowo")):
        r = subprocess.run([str(dhewe / "probe"), "golek-jowo"], text=True,
                           capture_output=True, cwd=omah, timeout=60,
                           env=dict(ENV, PATH="/ora-ana"))
        priksa("Linux jowo ora ketemu nyebut induk lan .deb",
               "wadhah induk-e" in r.stdout and "/usr/bin/jowo" in r.stdout,
               r.stdout + r.stderr)


def uji_windows(w, probe):
    omah = w / "windows"
    omah.mkdir()
    r = wine(probe, "dalan", cwd=omah)
    d = waca_tuduh(r.stdout)
    saiki = dalan_windows(omah)
    priksa("Windows drive/C:/UNC/verbatim/oyod ing Wine",
           d.get("win") == "true"
           and d.get("drive") == "C:\\Proyek\\A.jowo"
           and d.get("drive_miring") == "C:\\Proyek\\A.jowo"
           and d.get("unc") == "\\\\server\\share\\A.jowo"
           and d.get("unc_miring") == "\\\\server\\share\\A.jowo"
           and d.get("verbatim") == "C:\\Proyek\\A.jowo"
           and d.get("verbatim_unc") == "\\\\server\\share\\A.jowo"
           and d.get("piranti") == "\\\\.\\C:"
           and d.get("drive_oyod") == "C:\\"
           and d.get("share_oyod") == "\\\\server\\share\\"
           and d.get("unc_durung") == "\\\\server", r.stdout + r.stderr)
    priksa("Windows relatif/oyod-relatif/drive-relatif/kanonik tanpa verbatim",
           d.get("relatif") == f"{saiki}\\x.jowo"
           and d.get("oyod_relatif") == "Z:\\oyod.jowo"
           and d.get("drive_relatif_asing") == "Q:\\berkas.jowo"
           and d.get("kosong") == saiki and d.get("kanonik") == saiki
           and d.get("kanonik_ilang") == "[]", r.stdout + r.stderr)
    priksa("Windows tab padha tanpa aksara gedhe/cilik, wit, System32, .exe",
           d.get("padha_kasus") == "true" and d.get("padha_relatif") == "true"
           and d.get("jeneng_drive") == "A.jowo"
           and d.get("wadhah_drive_oyod") == "C:\\"
           and d.get("wadhah_unc") == "\\\\server\\share"
           and d.get("ngisor") == "true" and d.get("ngisor_oyod") == "true"
           and d.get("ngisor_awalan") == "false"
           and d.get("ngisor_unc") == "true"
           and d.get("oyod_system32") == d.get("wadhah_binari")
           and d.get("oyod_asing") == f"{saiki}\\asing"
           and d.get("binari") == f"{saiki}\\program.exe"
           and d.get("binari_exe") == f"{saiki}\\a.exe"
           and d.get("binari_txt") == f"{saiki}\\cathetan.txt-binari.exe"
           and "Job Object" in d.get("dipateni", ""), r.stdout + r.stderr)
    priksa("Windows galat verbatim dikenali logika mlumpat editor",
           d.get("galat_verbatim_baris") == "3"
           and d.get("galat_verbatim_kolom") == "7"
           and d.get("galat_verbatim_pesen") == "true", r.stdout + r.stderr)

    # golek_program: PATHEXT, bat ora ditebak, dalan backslash/drive.
    path = omah / "path"
    for jeneng in ("jowo.exe", "alat.exe", "alat.com", "batch.bat", "tanpa"):
        gawe_berkas(path / jeneng)
    path_w = dalan_windows(path)
    r = wine_cmd(probe, "golek", "alat", cwd=omah,
                 sakubeng={"PATH": path_w, "PATHEXT": ".COM;.EXE;.BAT"})
    priksa("golek_program PATHEXT .COM dhisik",
           waca_tuduh(r.stdout).get("asil") == f"{path_w}\\alat.com",
           r.stdout + r.stderr)
    r = wine_cmd(probe, "golek", "alat", cwd=omah,
                 sakubeng={"PATH": path_w, "PATHEXT": ".BAT;.CMD"})
    priksa("golek_program .exe tetep dicoba sanajan PATHEXT mung batch",
           waca_tuduh(r.stdout).get("asil") == f"{path_w}\\alat.exe",
           r.stdout + r.stderr)
    r = wine_cmd(probe, "golek", "batch", cwd=omah,
                 sakubeng={"PATH": path_w, "PATHEXT": ".COM;.EXE;.BAT;.CMD"})
    priksa("golek_program ora nebak .bat",
           waca_tuduh(r.stdout).get("asil") == "", r.stdout + r.stderr)
    r = wine_cmd(probe, "golek", "batch.bat", cwd=omah,
                 sakubeng={"PATH": path_w})
    priksa("golek_program .bat cetha tetep ketemu",
           waca_tuduh(r.stdout).get("asil") == f"{path_w}\\batch.bat",
           r.stdout + r.stderr)
    for jeneng, dijaluk, karep in (
            ("dalan drive tanpa ekstensi", f"{path_w}\\jowo", f"{path_w}\\jowo.exe"),
            ("dalan backslash relatif", "path\\jowo", "path\\jowo.exe"),
            ("dalan miring", "path/jowo", "path/jowo.exe"),
            ("tanpa ekstensi dudu program", f"{path_w}\\tanpa", "")):
        r = wine_cmd(probe, "golek", dijaluk, cwd=omah,
                     sakubeng={"PATH": "Z:\\ora-ana", "PATHEXT": ".EXE;.COM"})
        priksa(f"golek_program {jeneng}",
               waca_tuduh(r.stdout).get("asil") == karep, r.stdout + r.stderr)

    # golek_jowo: jejere, induk, PATH, JOWO_BIN, ora ketemu.
    for jeneng, panggon_probe, panggon_jowo in (
            ("jejere", omah / "jejere" / "probe.exe", omah / "jejere" / "jowo.exe"),
            ("induk", omah / "zip" / "binari" / "probe.exe", omah / "zip" / "jowo.exe")):
        panggon_probe.parent.mkdir(parents=True)
        shutil.copy2(probe, panggon_probe)
        gawe_berkas(panggon_jowo)
        r = wine_cmd(panggon_probe, "golek-jowo", cwd=omah,
                     sakubeng={"PATH": "Z:\\ora-ana"})
        priksa(f"Windows golek_jowo {jeneng} tanpa PATH",
               waca_tuduh(r.stdout).get("jowo") == dalan_windows(panggon_jowo),
               r.stdout + r.stderr)
    dhewe = omah / "dhewe"
    dhewe.mkdir()
    shutil.copy2(probe, dhewe / "probe.exe")
    r = wine_cmd(dhewe / "probe.exe", "golek-jowo", cwd=omah,
                 sakubeng={"PATH": path_w, "PATHEXT": ".EXE;.COM"})
    priksa("Windows golek_jowo PATH .exe",
           waca_tuduh(r.stdout).get("jowo") == f"{path_w}\\jowo.exe",
           r.stdout + r.stderr)
    r = wine(dhewe / "probe.exe", "golek-jowo", cwd=omah,
             JOWO_BIN="Z:\\ora\\ana\\jowo.exe")
    priksa("Windows JOWO_BIN ala cetha",
           waca_tuduh(r.stdout).get("jowo") == ""
           and "JOWO_BIN disetel" in r.stdout, r.stdout + r.stderr)
    r = wine(dhewe / "probe.exe", "golek-jowo", cwd=omah,
             JOWO_BIN=f"{path_w}\\jowo")
    priksa("Windows JOWO_BIN tanpa ekstensi dadi .exe mutlak",
           waca_tuduh(r.stdout).get("jowo") == f"{path_w}\\jowo.exe",
           r.stdout + r.stderr)
    r = wine_cmd(dhewe / "probe.exe", "golek-jowo", cwd=omah,
                 sakubeng={"PATH": "Z:\\ora-ana"})
    priksa("Windows jowo.exe ora ketemu nyebut paket, dudu /usr",
           "jowo-editor.exe, jowo.exe, lan wadhah pustaka" in r.stdout
           and "/usr" not in r.stdout, r.stdout + r.stderr)

    return omah


def uji_proses_windows(w, probe, omah):
    sumber = w / "anak.jowo"
    sumber.write_text(ANAK_JOWO)
    anak = omah / "anak-uji.exe"
    r = kompile(sumber, omah / "anak-uji", windows=True)
    priksa("anak/putu Jowo cross-compile backend asli",
           r.returncode == 0 and anak.is_file(),
           r.stdout + r.stderr)
    if r.returncode != 0:
        return
    anak_w = dalan_windows(anak)
    r = wine(probe, "proses", "argumen", anak_w, "-", cwd=omah)
    priksa("proses Windows argumen spasi/petik/kosong/stdin wutuh",
           waca_tuduh(r.stdout).get("kode") == "0"
           and "<a b>" in r.stdout and '<x"y>' in r.stdout
           and "<;$(id)>" in r.stdout and "<-o>" in r.stdout
           and "<>" in r.stdout and "stdin=<isi stdin>" in r.stdout,
           r.stdout + r.stderr)
    r = wine_cmd(probe, "proses", "argumen", "anak-uji", "-", cwd=omah,
                 sakubeng={"PATH": dalan_windows(omah)})
    priksa("proses Windows jeneng wuda saka PATH",
           waca_tuduh(r.stdout).get("kode") == "0" and "<a b>" in r.stdout,
           r.stdout + r.stderr)
    r = wine(probe, "proses", "mili", anak_w, "-", cwd=omah)
    d = waca_tuduh(r.stdout)
    priksa("proses latar Windows weton mili sadurunge rampung",
           d.get("mili_dhisik") == "true" and d.get("kode") == "0"
           and d.get("mili_wutuh") == "true", r.stdout + r.stderr)
    for jinising, kode_karep, jeneng in (
            ("wates", "-2", "wates wektu sinkron mateni anak+putu (Job Object)"),
            ("latar-wates", "-2", "wates wektu latar mateni anak+putu"),
            ("latar-batal", "-4", "pembatalan latar mateni anak+putu"),
            ("rampung", "0", "KILL_ON_JOB_CLOSE sinkron: putu kari dipateni"),
            ("latar-busak", "0", "KILL_ON_JOB_CLOSE busak_latar: putu kari dipateni")):
        tandha = omah / f"putu-{jinising}.txt"
        r = wine(probe, "proses", jinising, anak_w, dalan_windows(tandha),
                 cwd=omah, wates=60)
        priksa(jeneng,
               waca_tuduh(r.stdout).get("kode") == kode_karep
               and putu_mati(tandha),
               r.stdout + r.stderr + f" tandha={tandha.is_file()}")


def uji_piranti_windows(w, probe, omah):
    # jowo.exe dari kompile silang sumber kompiler Jowo memakai
    # binari bootstrap backend asli, bukan Cargo.
    jowo_exe = w / "jowo.exe"
    r = subprocess.run([str(JOWO), str(OYOD / "kompiler" / "utama.jowo"),
                        "-o", str(jowo_exe), "--target", TARGET,
                        "--backend=asli"],
                       text=True, capture_output=True, cwd=OYOD,
                       timeout=900, env=ENV)
    priksa("jowo.exe cross-compile backend asli kanggo tata letak paket",
           r.returncode == 0 and jowo_exe.is_file(), (r.stdout + r.stderr)[-700:])
    if r.returncode != 0:
        return
    paket = omah / "paket"
    paket.mkdir()
    shutil.copy2(jowo_exe, paket / "jowo.exe")
    shutil.copytree(OYOD / "pustaka", paket / "pustaka")
    shutil.copy2(probe, paket / "jowo-editor.exe")
    proyek = omah / "Proyek"
    proyek.mkdir()
    sah = proyek / "Sah.jowo"
    sah.write_text('nganggo sistem\nnulis sistem.wadhah_saiki()\n')
    ala = proyek / "Berkas.jowo"
    ala.write_text('nulis "siji"\nnulis "loro"\nnulis ora_ana_babar_blas\n')
    # Tandha tab aksara cilik kabeh: kompiler nulis kanonik verbatim
    # mawa aksara tenane, logika mlumpat kudu isih ketemu.
    r = wine(paket / "jowo-editor.exe", "piranti", dalan_windows(sah),
             dalan_windows(ala), dalan_windows(ala).lower(), cwd=proyek,
             wates=120)
    d = waca_tuduh(r.stdout)
    priksa("paket Windows tanpa sakubeng: editor ketemu jowo.exe+pustaka",
           d.get("jowo") == dalan_windows(paket / "jowo.exe")
           and d.get("hansip_kode") == "0" and d.get("hansip_aman") == "true",
           r.stdout + r.stderr)
    priksa("Rapikake/Peling Windows tanpa rustc liwat stdin",
           d.get("rapikake_kode") == "0" and d.get("rapikake_isi") == "true"
           and d.get("peling_kode") == "0", r.stdout + r.stderr)
    # Kompiler saiki nulis dalan kanonik biasa (Z:\...), dudu
    # verbatim \\?\Z:\...; loro-lorone kudu dikenali logika
    # mlumpat. Wujud verbatim dhewe diuji probe ing dhuwur
    # ("Windows galat verbatim dikenali logika mlumpat editor").
    priksa("galat Hansip tenan dikenali, mlumpat baris 3",
           d.get("galat_kode") not in (None, "0")
           and d.get("galat_baris") == "3" and d.get("galat_mlumpat") == "true",
           r.stdout + r.stderr)


def main():
    w = Path(tempfile.mkdtemp(prefix="jowo-windows-proses-"))
    print(f"wadhah uji: {w} (Linux + Wine, dudu PC Windows/Winlator)")
    sumber = w / "probe.jowo"
    sumber.write_text(PROBE.replace("__EDITOR__", ekstrak_editor()),
                      encoding="utf-8")
    priksa("fungsi editor diekstrak apa anane saka sumber editor",
           all(f"fungsi {j}(" in sumber.read_text() for j in DEKLARASI_LOGIKA))
    r = kompile(sumber, w / "probe-linux")
    priksa("probe editor/proses kompile Linux",
           r.returncode == 0 and (w / "probe-linux").is_file(),
           r.stdout + r.stderr)
    if r.returncode == 0:
        uji_linux(w, w / "probe-linux")
    sebab = sebab_windows()
    if sebab:
        lewati("Windows proses/editor", sebab)
    else:
        PREFIX.parent.mkdir(parents=True, exist_ok=True)
        r = kompile(sumber, w / "probe-win", windows=True)
        priksa("probe editor/proses cross-compile Windows tanpa peling",
               r.returncode == 0 and (w / "probe-win.exe").is_file()
               and "warning" not in r.stderr, r.stdout + r.stderr)
        if r.returncode == 0:
            omah = uji_windows(w, w / "probe-win.exe")
            uji_proses_windows(w, w / "probe-win.exe", omah)
            uji_piranti_windows(w, w / "probe-win.exe", omah)
    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus"
          + (f", dilewati: {', '.join(LEWATI)}" if LEWATI else "")
          + (f", GAGAL: {', '.join(GAGAL)}" if GAGAL else ""))
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
