#!/usr/bin/env python3
"""Regresi peluncur menu aplikasi Jowo v0.45.2.

Latar: di HP editor terbuka normal dari terminal, tetapi
ikon menu aplikasi tidak membuka apa-apa. Lingkungan menu
jauh lebih terbatas daripada terminal (PATH, DISPLAY,
XAUTHORITY, HOME, folder kerja) dan galat editor tidak
punya terminal untuk tampil, jadi kegagalan tampak seperti
tidak terjadi apa-apa.

Yang diuji di sini, dengan editor palsu yang mencatat
lingkungannya dan, bila tersedia, editor sungguhan di Xvfb:
- Template .desktop sistem ber-Exec/TryExec absolut ke
  peluncur jowo-editor-luncur tanpa kutip.
- Penguraian Exec sesuai spesifikasi desktop-entry,
  termasuk jalur ber-spasi yang dikutip dan %F.
- Peluncuran persis penjalan desktop (gio launch bila ada,
  selain itu Exec diurai lalu dieksekusi) dengan lingkungan
  menu minimal env -i, folder kerja "/", hanya menu
  pengguna, dan hanya menu sistem.
- HOME sesi grafis berbeda dari HOME pemasangan: editor
  tetap ditemukan dari lokasi peluncur, log masuk ke HOME
  sesi grafis.
- Normalisasi lingkungan: DISPLAY kosong diisi dari soket
  X yang ada, XAUTHORITY diisi dari ~/.Xauthority, nilai
  sesi yang benar tidak ditimpa, PATH dilengkapi, folder
  kerja "/" diganti HOME.
- Editor gagal (kode bukan nol), editor berhenti terlalu
  cepat dengan kode nol, dan editor tidak ditemukan:
  ketiganya wajib menulis ~/.cache/jowo/launcher.log dan
  menampilkan dialog galat bahasa Indonesia (zenity palsu
  mencatat panggilannya), tidak hilang diam-diam.
- Editor sungguhan (bila binarinya tersedia lewat
  JOWO_EDITOR_UJI atau di samping JOWO/JOWO_BIN) hidup di
  Xvfb dari folder kerja "/" dengan lingkungan menu
  minimal, dan sambungan X yang pedhot di tengah sesi
  berakhir sebagai kegagalan berlog, bukan kode nol diam.

Bukti VM/Xvfb saja; menu aplikasi di HP belum terbukti
sampai pengguna mencobanya.

Jalankan: JOWO=/jalur/jowo python3 uji/menu_luncur_0452_e2e.py
"""
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
PELUNCUR_SUMBER = OYOD / "ide-jowo/jowo-editor-luncur.sh"
DESKTOP_SUMBER = OYOD / "ide-jowo/jowo-editor.desktop"
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def tulis_eksekusi(jalur, isi):
    jalur.parent.mkdir(parents=True, exist_ok=True)
    jalur.write_text(isi, encoding="utf-8")
    jalur.chmod(0o755)


EDITOR_PALSU = """#!/bin/sh
# Editor palsu: mencatat lingkungan persis yang diterimanya,
# lalu tidur dan keluar dengan kode yang diminta pengujian.
{
  echo "argv: $*"
  echo "HOME=$HOME"
  echo "DISPLAY=$DISPLAY"
  echo "XAUTHORITY=$XAUTHORITY"
  echo "PATH=$PATH"
  echo "cwd=$(pwd)"
} > "$HOME/rekaman-editor.txt"
echo "keluaran editor palsu"
sleep "${EDITOR_PALSU_TIDUR:-0}"
if [ "${EDITOR_PALSU_KODE:-0}" != "0" ]; then
  echo "galat editor palsu" >&2
fi
exit "${EDITOR_PALSU_KODE:-0}"
"""

ZENITY_PALSU = """#!/bin/sh
# Zenity palsu: mencatat dialog yang diminta peluncur.
printf '%s\\n' "$*" >> "$HOME/rekaman-zenity.txt"
exit 0
"""


def buat_pemasangan_pengguna(akar):
    """Layout pemasangan tanpa root: peluncur di .local/bin,
    editor di .local/jowo/usr/lib/jowo/editor_jowo."""
    rumah = akar / "rumah"
    peluncur = rumah / ".local/bin/jowo-editor-luncur"
    tulis_eksekusi(peluncur, PELUNCUR_SUMBER.read_text(encoding="utf-8"))
    editor = rumah / ".local/jowo/usr/lib/jowo/editor_jowo"
    tulis_eksekusi(editor, EDITOR_PALSU)
    tulis_eksekusi(rumah / ".local/bin/zenity", ZENITY_PALSU)
    return rumah, peluncur, editor


def buat_desktop(jalur, exec_jalur, kutip=False, ikon="jowo"):
    if kutip:
        lolos = (str(exec_jalur).replace("%", "%%").replace("\\", "\\\\")
                 .replace('"', '\\"').replace("`", "\\`")
                 .replace("$", "\\$"))
        baris_exec = f'Exec="{lolos}" %F'
        baris_try = ""
    else:
        baris_exec = f"Exec={exec_jalur} %F"
        baris_try = f"TryExec={exec_jalur}\n"
    tulis_eksekusi(jalur, f"""[Desktop Entry]
Type=Application
Name=Jowo IDE
Comment=IDE basa pamrograman Jowo
{baris_try}{baris_exec}
Icon={ikon}
Terminal=false
Categories=Development;TextEditor;IDE;
MimeType=text/x-jowo;text/plain;
StartupNotify=true
""")
    return jalur


def urai_exec(desktop, berkas=()):
    """Urai Exec sesuai spesifikasi desktop-entry: kutip
    ganda mengelompokkan, garis miring terbalik meng-escape
    tanda kutip, aksen, dolar, dan garis miring terbalik di
    dalam kutip, %% adalah persen harfiah, %F daftar berkas."""
    baris = [b for b in desktop.read_text(encoding="utf-8").splitlines()
             if b.startswith("Exec=")][0][5:]
    argumen, kini, dalam_kutip, i = [], "", False, 0
    while i < len(baris):
        aksara = baris[i]
        if dalam_kutip and aksara == "\\" and i + 1 < len(baris) \
                and baris[i + 1] in '"`$\\':
            kini += baris[i + 1]
            i += 2
            continue
        if aksara == '"':
            dalam_kutip = not dalam_kutip
            i += 1
            continue
        if aksara == " " and not dalam_kutip:
            if kini:
                argumen.append(kini)
                kini = ""
            i += 1
            continue
        kini += aksara
        i += 1
    if kini:
        argumen.append(kini)
    hasil = []
    for arg in argumen:
        if arg == "%F":
            hasil.extend(str(b) for b in berkas)
        elif arg in ("%f", "%u", "%U", "%i", "%c", "%k"):
            continue
        else:
            hasil.append(arg.replace("%%", "%"))
    return hasil


def jalan(argv, env, cwd="/", timeout=30):
    return subprocess.run(argv, env=env, cwd=cwd, capture_output=True,
                          text=True, timeout=timeout)


def tunggu_berkas(jalur, detik=15):
    pungkasan = time.time() + detik
    while time.time() < pungkasan:
        if jalur.is_file() and jalur.stat().st_size > 0:
            return True
        time.sleep(0.2)
    return jalur.is_file()


class Xvfb:
    def __init__(self, nomor):
        self.nomor = nomor
        self.proses = None

    def __enter__(self):
        if not shutil.which("Xvfb"):
            return None
        self.proses = subprocess.Popen(
            ["Xvfb", f":{self.nomor}", "-screen", "0", "1280x800x24"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        soket = Path(f"/tmp/.X11-unix/X{self.nomor}")
        for _ in range(50):
            if soket.exists():
                return f":{self.nomor}"
            time.sleep(0.1)
        return None

    def __exit__(self, *args):
        if self.proses and self.proses.poll() is None:
            self.proses.terminate()
            try:
                self.proses.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.proses.kill()


def nomor_display_bebas():
    for nomor in range(93, 120):
        if not Path(f"/tmp/.X11-unix/X{nomor}").exists():
            return nomor
    return 93


def main():
    # --- Template .desktop sistem ---
    isi_desktop = DESKTOP_SUMBER.read_text(encoding="utf-8")
    priksa("desktop sistem Exec absolut peluncur tanpa kutip",
           "Exec=/usr/bin/jowo-editor-luncur %F" in isi_desktop
           and "TryExec=/usr/bin/jowo-editor-luncur" in isi_desktop
           and 'Exec="' not in isi_desktop, isi_desktop)

    with tempfile.TemporaryDirectory(prefix="menu-luncur-0452-") as tmp:
        akar = Path(tmp)
        rumah, peluncur, editor = buat_pemasangan_pengguna(akar)

        # --- Penguraian Exec ---
        desktop = buat_desktop(
            rumah / ".local/share/applications/jowo-editor.desktop",
            peluncur)
        priksa("Exec tanpa kutip terurai ke peluncur absolut",
               urai_exec(desktop) == [str(peluncur)],
               str(urai_exec(desktop)))
        desktop_spasi = buat_desktop(akar / "spasi.desktop",
                                     "/rumah spasi/bin/jowo-editor-luncur",
                                     kutip=True)
        priksa("Exec dikutip jalur ber-spasi terurai utuh",
               urai_exec(desktop_spasi, ["/tmp/a b.jowo"])
               == ["/rumah spasi/bin/jowo-editor-luncur", "/tmp/a b.jowo"],
               str(urai_exec(desktop_spasi, ["/tmp/a b.jowo"])))

        nomor = nomor_display_bebas()
        with Xvfb(nomor) as display:
            priksa("Xvfb tersedia untuk uji menu", display is not None)
            if display is None:
                print(f"\nmenu_luncur_0452: {CACAH - len(GAGAL)}/{CACAH} lulus")
                return 1 if GAGAL else 0

            # --- Lingkungan menu minimal, hanya menu pengguna ---
            env_menu = {"HOME": str(rumah), "PATH": "/usr/bin:/bin",
                        "DISPLAY": display,
                        "EDITOR_PALSU_TIDUR": "3.2"}
            if shutil.which("gio"):
                r = jalan(["gio", "launch", str(desktop)], env_menu)
                priksa("gio launch desktop menu pengguna diterima",
                       r.returncode == 0, r.stderr)
                ana = tunggu_berkas(rumah / "rekaman-editor.txt")
                priksa("editor hidup dari gio launch lingkungan menu",
                       ana)
                # Tunggu peluncur selesai mencatat kode keluar.
                log = rumah / ".cache/jowo/launcher.log"
                for _ in range(50):
                    if log.is_file() and "kode_keluar=0" in \
                            log.read_text(encoding="utf-8", errors="ignore"):
                        break
                    time.sleep(0.2)
            else:
                r = jalan(urai_exec(desktop), env_menu)
                priksa("Exec menu pengguna jalan lingkungan minimal",
                       r.returncode == 0, r.stderr)
            rekaman = (rumah / "rekaman-editor.txt").read_text(
                encoding="utf-8", errors="ignore")
            priksa("cwd menu '/' dinormalkan ke HOME",
                   f"cwd={rumah}" in rekaman, rekaman)
            priksa("PATH menu dilengkapi .local/bin dan /usr/bin",
                   f"{rumah}/.local/bin" in rekaman
                   and "/usr/bin" in rekaman, rekaman)
            priksa("DISPLAY sesi yang benar tidak ditimpa",
                   f"DISPLAY={display}" in rekaman, rekaman)
            log = rumah / ".cache/jowo/launcher.log"
            isi_log = log.read_text(encoding="utf-8", errors="ignore") \
                if log.is_file() else ""
            priksa("launcher.log mencatat argv, HOME, DISPLAY, editor, kode",
                   "peluncur=" in isi_log and f"HOME={rumah}" in isi_log
                   and f"DISPLAY={display}" in isi_log
                   and f"editor={editor}" in isi_log
                   and "kode_keluar=0" in isi_log, isi_log[-400:])

            # --- DISPLAY kosong diisi dari soket X yang ada ---
            (rumah / "rekaman-editor.txt").unlink(missing_ok=True)
            env = {"HOME": str(rumah), "PATH": "/usr/bin:/bin",
                   "EDITOR_PALSU_TIDUR": "3.2"}
            r = jalan([str(peluncur)], env)
            rekaman = (rumah / "rekaman-editor.txt").read_text(
                encoding="utf-8", errors="ignore")
            baris_display = [b for b in rekaman.splitlines()
                             if b.startswith("DISPLAY=")]
            nomor_terisi = baris_display[0][9:].lstrip(":") \
                if baris_display else ""
            priksa("DISPLAY kosong diisi soket X yang benar-benar ada",
                   r.returncode == 0 and nomor_terisi.isdigit()
                   and Path(f"/tmp/.X11-unix/X{nomor_terisi}").exists(),
                   rekaman)

            # --- XAUTHORITY kosong diisi, yang benar dipertahankan ---
            (rumah / ".Xauthority").write_bytes(b"cookie-palsu")
            (rumah / "rekaman-editor.txt").unlink(missing_ok=True)
            env = {"HOME": str(rumah), "PATH": "/usr/bin:/bin",
                   "DISPLAY": display, "EDITOR_PALSU_TIDUR": "3.2"}
            jalan([str(peluncur)], env)
            rekaman = (rumah / "rekaman-editor.txt").read_text(
                encoding="utf-8", errors="ignore")
            priksa("XAUTHORITY kosong diisi ~/.Xauthority",
                   f"XAUTHORITY={rumah}/.Xauthority" in rekaman, rekaman)
            (rumah / "rekaman-editor.txt").unlink(missing_ok=True)
            env["XAUTHORITY"] = str(rumah / ".Xauthority")
            jalan([str(peluncur)], env)
            rekaman = (rumah / "rekaman-editor.txt").read_text(
                encoding="utf-8", errors="ignore")
            priksa("XAUTHORITY sesi yang benar tidak ditimpa",
                   f"XAUTHORITY={rumah}/.Xauthority" in rekaman, rekaman)

            # --- HOME sesi grafis berbeda dari pemasangan ---
            rumah_gui = akar / "rumah-gui"
            rumah_gui.mkdir()
            env = {"HOME": str(rumah_gui), "PATH": "/usr/bin:/bin",
                   "DISPLAY": display, "EDITOR_PALSU_TIDUR": "3.2"}
            r = jalan(urai_exec(desktop), env)
            rekaman_gui = rumah_gui / "rekaman-editor.txt"
            priksa("HOME GUI beda: editor ditemukan dari lokasi peluncur",
                   r.returncode == 0 and rekaman_gui.is_file(),
                   r.stderr)
            log_gui = rumah_gui / ".cache/jowo/launcher.log"
            priksa("HOME GUI beda: log masuk HOME sesi grafis",
                   log_gui.is_file()
                   and f"editor={editor}" in log_gui.read_text(
                       encoding="utf-8", errors="ignore"))

            # --- Hanya menu sistem ---
            usr = akar / "usr"
            peluncur_sistem = usr / "bin/jowo-editor-luncur"
            tulis_eksekusi(peluncur_sistem,
                           PELUNCUR_SUMBER.read_text(encoding="utf-8"))
            editor_sistem = usr / "lib/jowo/editor_jowo"
            tulis_eksekusi(editor_sistem, EDITOR_PALSU)
            desktop_sistem = buat_desktop(
                usr / "share/applications/jowo-editor.desktop",
                peluncur_sistem)
            rumah_sistem = akar / "rumah-sistem"
            rumah_sistem.mkdir()
            env = {"HOME": str(rumah_sistem), "PATH": "/usr/bin:/bin",
                   "DISPLAY": display, "EDITOR_PALSU_TIDUR": "3.2"}
            r = jalan(urai_exec(desktop_sistem), env)
            priksa("hanya menu sistem: editor sistem ditemukan relocatable",
                   r.returncode == 0
                   and (rumah_sistem / "rekaman-editor.txt").is_file(),
                   r.stderr)

            # --- HOME ber-spasi lewat Exec dikutip ---
            akar_spasi = akar / "rumah spasi"
            rumah_spasi, peluncur_spasi, _ = \
                buat_pemasangan_pengguna(akar_spasi)
            desktop_spasi2 = buat_desktop(
                rumah_spasi / ".local/share/applications/jowo-editor.desktop",
                peluncur_spasi, kutip=True)
            env = {"HOME": str(rumah_spasi), "PATH": "/usr/bin:/bin",
                   "DISPLAY": display, "EDITOR_PALSU_TIDUR": "3.2"}
            if shutil.which("gio"):
                r = jalan(["gio", "launch", str(desktop_spasi2)], env)
                ana = tunggu_berkas(rumah_spasi / "rekaman-editor.txt")
                priksa("HOME ber-spasi: gio launch Exec dikutip jalan",
                       r.returncode == 0 and ana, r.stderr)
                time.sleep(3.7)
            else:
                r = jalan(urai_exec(desktop_spasi2), env)
                priksa("HOME ber-spasi: Exec dikutip jalan",
                       r.returncode == 0
                       and (rumah_spasi / "rekaman-editor.txt").is_file(),
                       r.stderr)

            # --- Editor gagal: log + dialog Indonesia ---
            for jeneng, tidur, kode, tanda in (
                    ("editor kode keluar 7", "0", "7", "kode keluar 7"),
                    ("editor berhenti terlalu cepat kode 0", "0", "0",
                     "berhenti terlalu cepat")):
                (rumah / "rekaman-zenity.txt").unlink(missing_ok=True)
                env = {"HOME": str(rumah), "PATH": "/usr/bin:/bin",
                       "DISPLAY": display,
                       "EDITOR_PALSU_TIDUR": tidur,
                       "EDITOR_PALSU_KODE": kode}
                r = jalan([str(peluncur), "/tmp/contoh.jowo"], env)
                isi_log = (rumah / ".cache/jowo/launcher.log").read_text(
                    encoding="utf-8", errors="ignore")
                zenity = rumah / "rekaman-zenity.txt"
                isi_zenity = zenity.read_text(encoding="utf-8",
                                              errors="ignore") \
                    if zenity.is_file() else ""
                priksa(f"{jeneng}: kode peluncur diteruskan",
                       r.returncode == int(kode), str(r.returncode))
                priksa(f"{jeneng}: log mencatat kode dan argv",
                       f"kode_keluar={kode}" in isi_log
                       and "/tmp/contoh.jowo" in isi_log, isi_log[-300:])
                priksa(f"{jeneng}: dialog Indonesia menyebut sebab dan log",
                       tanda in isi_zenity
                       and "launcher.log" in isi_zenity, isi_zenity)

            # --- Editor tidak ditemukan ---
            peluncur_yatim = akar / "yatim/jowo-editor-luncur"
            tulis_eksekusi(peluncur_yatim,
                           PELUNCUR_SUMBER.read_text(encoding="utf-8"))
            rumah_yatim = akar / "rumah-yatim"
            tulis_eksekusi(rumah_yatim / ".local/bin/zenity", ZENITY_PALSU)
            env = {"HOME": str(rumah_yatim), "PATH": "/usr/bin:/bin",
                   "DISPLAY": display,
                   "JOWO_LUNCUR_TANPA_CADANGAN": "1"}
            r = jalan([str(peluncur_yatim)], env)
            log_yatim = rumah_yatim / ".cache/jowo/launcher.log"
            zenity_yatim = rumah_yatim / "rekaman-zenity.txt"
            priksa("editor hilang: kode 127, log, dan dialog Indonesia",
                   r.returncode == 127 and log_yatim.is_file()
                   and "editor tidak ditemukan" in log_yatim.read_text(
                       encoding="utf-8", errors="ignore")
                   and zenity_yatim.is_file()
                   and "tidak ditemukan" in zenity_yatim.read_text(
                       encoding="utf-8", errors="ignore"),
                   str(r.returncode))

            # --- Editor sungguhan, lingkungan menu minimal ---
            editor_nyata = os.environ.get("JOWO_EDITOR_UJI", "")
            if not editor_nyata:
                jowo = Path(os.environ.get("JOWO_BIN")
                            or os.environ.get("JOWO") or "")
                for calon in ("editor-linux-x86_64", "editor_jowo"):
                    if jowo.name and (jowo.parent / calon).is_file():
                        editor_nyata = str(jowo.parent / calon)
                        break
            if editor_nyata and Path(editor_nyata).is_file():
                rumah_nyata = akar / "rumah-nyata"
                peluncur_nyata = rumah_nyata / ".local/bin/jowo-editor-luncur"
                tulis_eksekusi(peluncur_nyata,
                               PELUNCUR_SUMBER.read_text(encoding="utf-8"))
                tujuan_editor = rumah_nyata / \
                    ".local/jowo/usr/lib/jowo/editor_jowo"
                tujuan_editor.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(editor_nyata, tujuan_editor)
                tujuan_editor.chmod(0o755)
                # Aset dan pustaka sejajar editor bila tersedia,
                # seperti layout paket sungguhan.
                sumber_editor = Path(editor_nyata).parent
                for nama in ("aset", "aset-raster", "pustaka"):
                    if (sumber_editor / nama).is_dir():
                        shutil.copytree(sumber_editor / nama,
                                        tujuan_editor.parent / nama)
                tulis_eksekusi(rumah_nyata / ".local/bin/zenity",
                               ZENITY_PALSU)
                env = {"HOME": str(rumah_nyata), "PATH": "/usr/bin:/bin",
                       "DISPLAY": display}
                proses = subprocess.Popen(
                    [str(peluncur_nyata)], env=env, cwd="/",
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                time.sleep(5)
                priksa("editor sungguhan hidup dari cwd '/' env menu minimal",
                       proses.poll() is None,
                       f"rc={proses.poll()}")
                if proses.poll() is None:
                    proses.terminate()
                    try:
                        proses.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proses.kill()
                # DISPLAY bogus bentuk host tidak dinormalkan
                # peluncur (hanya DISPLAY lokal kosong/soket hilang
                # yang dilengkapi), jadi editor benar-benar gagal
                # dan kegagalannya wajib berlog serta berdialog.
                (rumah_nyata / "rekaman-zenity.txt").unlink(missing_ok=True)
                env = {"HOME": str(rumah_nyata), "PATH": "/usr/bin:/bin",
                       "DISPLAY": "localhost:199"}
                r = jalan([str(peluncur_nyata)], env, timeout=60)
                log_nyata = rumah_nyata / ".cache/jowo/launcher.log"
                isi_log = log_nyata.read_text(encoding="utf-8",
                                              errors="ignore") \
                    if log_nyata.is_file() else ""
                priksa("editor sungguhan DISPLAY bogus: gagal berlog+dialog",
                       r.returncode != 0
                       and "kode_keluar=" in isi_log
                       and (rumah_nyata / "rekaman-zenity.txt").is_file(),
                       f"rc={r.returncode} log={isi_log[-300:]}")
            else:
                print("LEWAT editor sungguhan (binari editor tidak "
                      "tersedia; atur JOWO_EDITOR_UJI)")

        # --- Sambungan X pedhot di tengah sesi editor nyata ---
        editor_nyata = os.environ.get("JOWO_EDITOR_UJI", "")
        if not editor_nyata:
            jowo = Path(os.environ.get("JOWO_BIN")
                        or os.environ.get("JOWO") or "")
            for calon in ("editor-linux-x86_64", "editor_jowo"):
                if jowo.name and (jowo.parent / calon).is_file():
                    editor_nyata = str(jowo.parent / calon)
                    break
        if editor_nyata and Path(editor_nyata).is_file() \
                and shutil.which("Xvfb"):
            rumah_pedhot = akar / "rumah-pedhot"
            peluncur_pedhot = rumah_pedhot / ".local/bin/jowo-editor-luncur"
            tulis_eksekusi(peluncur_pedhot,
                           PELUNCUR_SUMBER.read_text(encoding="utf-8"))
            tujuan_editor = rumah_pedhot / \
                ".local/jowo/usr/lib/jowo/editor_jowo"
            tujuan_editor.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(editor_nyata, tujuan_editor)
            tujuan_editor.chmod(0o755)
            sumber_editor = Path(editor_nyata).parent
            for nama in ("aset", "aset-raster", "pustaka"):
                if (sumber_editor / nama).is_dir():
                    shutil.copytree(sumber_editor / nama,
                                    tujuan_editor.parent / nama)
            tulis_eksekusi(rumah_pedhot / ".local/bin/zenity", ZENITY_PALSU)
            nomor2 = nomor_display_bebas()
            xvfb = subprocess.Popen(
                ["Xvfb", f":{nomor2}", "-screen", "0", "1280x800x24"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            try:
                for _ in range(50):
                    if Path(f"/tmp/.X11-unix/X{nomor2}").exists():
                        break
                    time.sleep(0.1)
                env = {"HOME": str(rumah_pedhot), "PATH": "/usr/bin:/bin",
                       "DISPLAY": f":{nomor2}",
                       "PROOT_TMP_DIR": str(akar)}
                proses = subprocess.Popen(
                    [str(peluncur_pedhot)], env=env, cwd="/",
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                time.sleep(5)
                hidup = proses.poll() is None
                priksa("editor nyata hidup sebelum X pedhot", hidup,
                       f"rc={proses.poll()}")
                xvfb.terminate()
                try:
                    kode = proses.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    proses.kill()
                    kode = None
                log_pedhot = rumah_pedhot / ".cache/jowo/launcher.log"
                isi_log = log_pedhot.read_text(encoding="utf-8",
                                               errors="ignore") \
                    if log_pedhot.is_file() else ""
                priksa("X pedhot: editor berakhir gagal berlog, bukan "
                       "kode nol diam",
                       kode not in (0, None)
                       and "pedhot" in isi_log.lower()
                       and "kode_keluar=" in isi_log
                       and "kode_keluar=0" not in isi_log.split(
                           "editor selesai:")[-1],
                       f"rc={kode} log={isi_log[-300:]}")
            finally:
                if xvfb.poll() is None:
                    xvfb.terminate()
        else:
            print("LEWAT X pedhot editor nyata (binari/Xvfb tidak ada)")

    print(f"\nmenu_luncur_0452: {CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL:", GAGAL)
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
