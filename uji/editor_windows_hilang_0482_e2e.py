#!/usr/bin/env python3
"""Regresi editor Windows hilang diam-diam (v0.48.3).

Yang dibuktikan:
- Statis: GetMessageW -1 adalah galat ber-GetLastError (bukan
  WM_QUIT), hasil gui.jendela/gui.mlaku/dialog/log/penanda
  diperiksa, log startup ditulis sebelum pengaturan dibaca,
  rantai folder cadangan Windows berurutan APPDATA ->
  USERPROFILE -> LOCALAPPDATA -> samping binari -> TEMP, dan
  dokumentasi menyebut subsystem GUI editor apa adanya.
- Perilaku Linux: HOME/XDG kosong tetap memberi folder
  konfigurasi cadangan di samping binari, log terverifikasi
  tertulis, dan rantai penanda terbaca kembali. Editor
  dengan pengaturan rusak tetap membuka jendela dan log
  awalnya tercatat.
- Wine (bila tersedia): mode HTML tersimpan tanpa WebView2
  Runtime jatuh ke native cadangan dan tercatat, mode
  Raster tampil, dan pengaturan rusak tetap membuka editor
  dengan log startup sejak tahap paling awal. Wine menimpa
  APPDATA/USERPROFILE/LOCALAPPDATA dari profilnya, jadi
  APPDATA kosong tidak bisa disimulasikan lewat lingkungan
  di Wine; jalur itu dibuktikan statis + analog Linux di
  atas, dan PC Windows sungguhan tetap belum terbukti.

Jalankan: JOWO_BIN=/jalur/jowo python3 uji/editor_windows_hilang_0482_e2e.py
"""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
            or OYOD / "asil" / "jowo")
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def waca(relatif):
    return (OYOD / relatif).read_text(errors="replace")


def uji_statis():
    gui_win = waca("pustaka/gui/asli_windows.jowo")
    inti = waca("ide-jowo/inti.jowo")
    data = waca("ide-jowo/src/data.jowo")
    priksa("getmessage-negatif-galat",
           "yen asil < 0:" in gui_win
           and "__asli_win_GetLastError()" in gui_win
           and "gagal_pesan = bener" in gui_win
           and "yen asil <= 0:" not in gui_win)
    priksa("getmessage-quit-normal",
           "yen asil == 0:" in gui_win and "WM_QUIT" in gui_win)
    priksa("jendela-native-diperiksa",
           "yen ora gui.jendela(\"utama\"" in inti
           and "fungsi mlaku_native() -> bolean:" in inti)
    priksa("mlaku-native-diperiksa",
           "yen ora gui.mlaku():" in inti
           and "yen ora mlaku_native():" in inti
           and "gagal_akhir(" in inti)
    priksa("dialog-diperiksa",
           "yen trapan.dialog_pesen(" in inti
           and "dialog gagal ditampilkan" in inti)
    awal = inti.index("startup mulai versi=")
    muat = inti.index("data_editor.muat_pengaturan()")
    priksa("log-sebelum-pengaturan", awal < muat)
    for tahap in ("tahap=pengaturan-kawaca", "tahap=raster-mulai",
                  "tahap=html-mulai", "tahap=native-mulai",
                  "tahap=native-putaran-pesan"):
        priksa(f"log-{tahap}", tahap in inti)
    urutan = [data.index('sakubeng("APPDATA")'),
              data.index('sakubeng("USERPROFILE")'),
              data.index('sakubeng("LOCALAPPDATA")'),
              data.index("sistem.wadhah_binari()"),
              data.index('sakubeng("TEMP")')]
    priksa("rantai-folder-windows", urutan == sorted(urutan),
           f"urutan={urutan}")
    priksa("log-hasil-diperiksa",
           "fungsi tulis_log_startup(pesen: tulisan) -> bolean:" in data
           and "ngandhut(waca_berkas(salinan(dalan)), salinan(pesen))"
           in data)
    priksa("penanda-hasil-diperiksa",
           "fungsi tulis_penanda_startup(mode_aktif: tulisan, "
           "mode_sadurunge: tulisan) -> bolean:" in data
           and '"Sadurunge mode "' in data)
    for berkas in ("dokumentasi/17-editor.md", "WINDOWS.md"):
        isi = waca(berkas)
        priksa(f"subsystem-gui-{berkas}",
               "subsystem GUI" in isi
               and "Subsystem tetap konsol" not in isi
               and "editor-startup.log" in isi)


def lingkungan(omah, **tambahan):
    pustaka = JOWO.parent / "pustaka"
    if not pustaka.is_dir():
        pustaka = OYOD / "pustaka"
    env = dict(os.environ, HOME=str(omah), JOWO_TANPA_CACHE="1",
               JOWO_DALAN=str(pustaka), JOWO_BIN=str(JOWO))
    env.update(tambahan)
    return env


def jalan(prentah, env, cwd, wates=300):
    return subprocess.run(prentah, capture_output=True, text=True,
                          timeout=wates, env=env, cwd=str(cwd))


def uji_data_linux(w):
    # HOME dan XDG kosong: folder cadangan di samping binari
    # program uji ini yang harus dipilih, log benar-benar
    # tertulis, dan rantai penanda terbaca kembali.
    sumber = w / "uji-data.jowo"
    data = OYOD / "ide-jowo/src/data.jowo"
    sumber.write_text(
        f'nganggo "{data}" dadi data_editor\n'
        'nulis "dalan", data_editor.dalan_pengaturan_editor()\n'
        'nulis "log-ok", data_editor.tulis_log_startup("uji log 0482")\n'
        'nulis "log-dalan", data_editor.dalan_log_startup_terakhir()\n'
        'nulis "penanda-ok", data_editor.tulis_penanda_startup('
        '"native", "raster")\n'
        'nulis "penanda-mode", data_editor.mode_penanda_startup()\n'
        'nulis "penanda-rante", data_editor.mode_penanda_sadurunge()\n')
    omah = w / "omah"
    omah.mkdir()
    env = lingkungan(omah, XDG_CONFIG_HOME="")
    r = jalan([str(JOWO), str(sumber), "-o", str(w / "uji-data")], env, w)
    priksa("data-kompile", r.returncode == 0, r.stdout + r.stderr)
    if r.returncode != 0:
        return
    env2 = dict(env, HOME="", XDG_CONFIG_HOME="",
                TMPDIR=str(w / "sementara"))
    r2 = jalan([str(w / "uji-data")], env2, w, wates=60)
    metu = r2.stdout
    priksa("data-jalan-home-kosong", r2.returncode == 0,
           f"kode={r2.returncode} metu={metu!r} galat={r2.stderr!r}")
    priksa("folder-cadangan-samping-binari",
           f"dalan {w}/.jowo/editor-pengaturan.txt" in metu, metu)
    priksa("log-tertulis-terverifikasi",
           "log-ok true" in metu
           and (w / ".jowo/editor-startup.log").is_file()
           and "uji log 0482" in
           (w / ".jowo/editor-startup.log").read_text(), metu)
    priksa("penanda-rante-terbaca",
           "penanda-ok true" in metu
           and "penanda-mode native" in metu
           and "penanda-rante raster" in metu, metu)


def kompile_editor(w, target=None):
    metu = w / ("jowo-editor.exe" if target else "jowo-editor")
    prentah = [str(JOWO), "--backend=asli"]
    if target:
        prentah += ["--target", target]
    prentah += ["inti.jowo", "-o", str(metu)]
    env = lingkungan(w / "omah-kompile")
    (w / "omah-kompile").mkdir(exist_ok=True)
    r = jalan(prentah, env, OYOD / "ide-jowo", wates=600)
    return metu, r


def jalan_editor_hidup(prentah, env, cwd, detik=18):
    """Jalankan editor; hidup sampai batas waktu = jendela tampil."""
    try:
        r = subprocess.run(prentah, capture_output=True, text=True,
                           timeout=detik, env=env, cwd=str(cwd))
        return r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired as e:
        metu = e.stdout or ""
        if isinstance(metu, bytes):
            metu = metu.decode(errors="replace")
        galat = e.stderr or ""
        if isinstance(galat, bytes):
            galat = galat.decode(errors="replace")
        return 124, metu + galat


def uji_editor_linux_rusak(w, editor):
    if not shutil.which("xvfb-run"):
        print("LEWATI editor-linux-rusak: xvfb-run tidak ada")
        return
    omah = w / "omah-rusak"
    konfig = omah / ".config/jowo"
    konfig.mkdir(parents=True)
    (konfig / "editor-pengaturan.txt").write_text(
        "isi rusak tanpa kunci\nmode=ora-dikenal\ngaya=\n\x00\x01\n")
    env = lingkungan(omah, JOWO_IDE_UJI_MULAI="1")
    kode, metu = jalan_editor_hidup(
        ["xvfb-run", "-a", str(editor)], env, w)
    log = konfig / "editor-startup.log"
    isi_log = log.read_text(errors="replace") if log.exists() else ""
    priksa("linux-pengaturan-rusak-tetap-buka", kode == 124,
           f"kode={kode} metu={metu[:300]!r}")
    priksa("linux-log-awal-tercatat",
           "startup mulai versi=0.48.3 tahap=muat-pengaturan" in isi_log
           and "mode_tersimpan=otomatis" in isi_log, isi_log[-600:])


def uji_wine(w, editor_exe):
    wine = shutil.which("wine64") or shutil.which("wine")
    if not wine or not shutil.which("xvfb-run"):
        print("LEWATI wine: wine/xvfb-run tidak ada")
        return
    paket = w / "paket-wine"
    (paket / "aset").mkdir(parents=True)
    (paket / "aset-raster").mkdir()
    shutil.copy(editor_exe, paket / "jowo-editor.exe")
    loader = editor_exe.parent / "WebView2Loader.dll"
    if loader.exists():
        shutil.copy(loader, paket / "WebView2Loader.dll")
    for asal, tujuan in (("ide-jowo/aset", "aset"),
                         ("ide-jowo/aset-raster", "aset-raster")):
        for berkas in (OYOD / asal).iterdir():
            if berkas.is_file():
                shutil.copy(berkas, paket / tujuan / berkas.name)
    prefix = Path(os.environ.get(
        "JOWO_WINEPREFIX_0482",
        Path.home() / ".cache/jowo-windows-uji-0482/wineprefix"))
    prefix.parent.mkdir(parents=True, exist_ok=True)
    env_dasar = dict(os.environ, WINEPREFIX=str(prefix),
                     WINEDEBUG="-all", JOWO_IDE_UJI_MULAI="1")
    for kunci in ("APPDATA", "USERPROFILE", "LOCALAPPDATA"):
        env_dasar.pop(kunci, None)
    # Siapkan prefix sekali agar folder profil ada.
    subprocess.run(["xvfb-run", "-a", wine, "wineboot", "--init"],
                   capture_output=True, text=True, timeout=300,
                   env=env_dasar, cwd=str(w))
    calon = sorted(prefix.glob(
        "drive_c/users/*/AppData/Roaming"))
    if not calon:
        priksa("wine-prefix-siap", False, f"prefix={prefix}")
        return
    konfig = calon[0] / "Jowo"

    def skenario(jeneng, isi_pengaturan, wajib_log, terlarang_log=()):
        if konfig.exists():
            shutil.rmtree(konfig)
        konfig.mkdir(parents=True)
        (konfig / "editor-pengaturan.txt").write_text(isi_pengaturan)
        kode, metu = jalan_editor_hidup(
            ["xvfb-run", "-a", wine, str(paket / "jowo-editor.exe")],
            env_dasar, w, detik=25)
        server = shutil.which("wineserver64") or shutil.which("wineserver")
        if server:
            subprocess.run([server, "-k"], capture_output=True,
                           env=env_dasar, timeout=60)
        log = konfig / "editor-startup.log"
        isi_log = log.read_text(errors="replace") if log.exists() else ""
        priksa(f"wine-{jeneng}-hidup", kode == 124,
               f"kode={kode} metu={metu[:300]!r}")
        for teks in wajib_log:
            priksa(f"wine-{jeneng}-log-{teks[:28]}", teks in isi_log,
                   isi_log[-800:])
        for teks in terlarang_log:
            priksa(f"wine-{jeneng}-tanpa-{teks[:28]}",
                   teks not in isi_log, isi_log[-800:])

    skenario(
        "html-tersimpan",
        "gaya=hitam-perak\nmode=html\nsisih=1\npanel=1\n"
        "target=windows-x86_64\n",
        ["startup mulai versi=0.48.3 tahap=muat-pengaturan",
         "mode_tersimpan=html",
         "tahap=html-mulai",
         "fallback html menyang native",
         "tahap=native-putaran-pesan"])
    skenario(
        "raster",
        "gaya=hitam-perak\nmode=raster\nsisih=1\npanel=1\n"
        "target=windows-x86_64\n",
        ["startup mulai versi=0.48.3 tahap=muat-pengaturan",
         "tahap=raster-mulai"],
        terlarang_log=["fallback raster menyang native"])
    skenario(
        "pengaturan-rusak",
        "isi rusak\nmode=ora-dikenal\n",
        ["startup mulai versi=0.48.3 tahap=muat-pengaturan",
         "mode_tersimpan=otomatis"])


def utama():
    uji_statis()
    if not JOWO.is_file():
        priksa("jowo-bin-ada", False, f"JOWO_BIN={JOWO} tidak ada")
        print(f"editor_windows_hilang_0482: "
              f"{CACAH - len(GAGAL)}/{CACAH} lulus")
        return 1
    with tempfile.TemporaryDirectory(
            prefix="editor-hilang-0482-",
            dir=Path.home() / "workspace") as td:
        w = Path(td)
        uji_data_linux(w)
        editor, r = kompile_editor(w)
        priksa("editor-linux-kompile", r.returncode == 0,
               r.stdout + r.stderr)
        if r.returncode == 0:
            uji_editor_linux_rusak(w, editor)
        editor_exe, r2 = kompile_editor(w, "x86_64-pc-windows-gnu")
        priksa("editor-windows-kompile", r2.returncode == 0,
               r2.stdout + r2.stderr)
        if r2.returncode == 0:
            uji_wine(w, editor_exe)
    print(f"editor_windows_hilang_0482: {CACAH - len(GAGAL)}/{CACAH} lulus")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    raise SystemExit(utama())
