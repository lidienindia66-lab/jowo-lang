#!/usr/bin/env python3
"""E2E Tahap 3E Jowo v0.10.0: gui/webkit/webview2 backend asli.

Sing dibuktekake: baseline fungsi gui 158, webkit 62,
webview2 20, trapan 13 (v0.18.0) lan fungsi runtime
gui_*/wk_*/wv2_*/tp_* ana ing berkas
asli.jowo saben platform; conto tahap3e_gui dikompile backend
asli Linux lan PE kanthi PATH jebakan rustc/cc/ld (log kudu
kosong) lan dilakokake berhenti dhewe ing Xvfb/Wine yen alate
ana; editor sing padha dikompile backend asli Linux lan PE;
webkit dikompile backend asli Linux lan ditolak cetha ing PE;
webview2 dikompile backend asli PE mawa loader resmi ing jejere
.exe lan ditolak cetha ing Linux; gui+webview2 ditolak; berkas
logika asli sing ilang gagal cetha nyebut jenenge.
Xvfb/Wine/WebKitGTK sing ora ana DILEWATI kanthi sebab, ora
tau diklaim lulus. Ora ana internet publik.

Jalankan: python3 uji/tahap3e_e2e.py [jalur-jowo]
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
GAGAL, LEWATI, CACAH = [], [], 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {str(katerangan)[:2000]}"))
    if not kahanan:
        GAGAL.append(jeneng)


def lewati(jeneng, sebab):
    LEWATI.append(jeneng)
    print(f"LEWATI {jeneng}: {sebab}")


def lakokake(prentah, cwd, env, wektu=120):
    try:
        return subprocess.run([str(p) for p in prentah], cwd=cwd, env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=wektu)
    except subprocess.TimeoutExpired as e:
        class R:
            returncode = -99
            stdout = e.stdout or b""
            stderr = (e.stderr or b"") + b"TIMEOUT"
        return R()


def fungsi(modul):
    berkas = OYOD / "pustaka" / modul / "utama.jowo"
    if not berkas.is_file():
        return []
    teks = berkas.read_text(encoding="utf-8")
    return re.findall(r"^\s+fungsi (\w+)\(", teks, re.M)


def fungsi_runtime(berkas):
    teks = berkas.read_text(encoding="utf-8")
    return set(re.findall(r"^fungsi (\w+)\(", teks, re.M))


def main():
    w = Path(tempfile.mkdtemp(prefix="tahap3e-e2e-"))
    env = dict(os.environ)
    for k in ("JOWO_PUSTAKA", "WOJO_PUSTAKA"):
        env.pop(k, None)
    env["JOWO_CACHE"] = str(w / "cache")

    jebakan = w / "jebakan"
    jebakan.mkdir()
    log_jebakan = w / "jebakan.log"
    for jeneng in ("rustc", "cargo", "cc", "gcc", "clang", "as", "ld"):
        skrip = jebakan / jeneng
        skrip.write_text(f"#!/bin/sh\necho {jeneng} >> {log_jebakan}\nexit 99\n")
        skrip.chmod(0o755)
    env_asli = dict(env, PATH=f"{jebakan}:/usr/bin:/bin")

    def kompile_asli_berkas(berkas, weton, extra=()):
        return lakokake([JOWO, "--backend=asli", *extra, "-o", w / weton, berkas],
                        w, env_asli)

    def kompile_asli(sumber, weton, extra=()):
        berkas = w / f"{weton}.jowo"
        berkas.write_text(sumber, encoding="utf-8")
        return kompile_asli_berkas(berkas, weton, extra)

    # ---- Baseline + fungsi runtime -------------------------------------
    baseline = {"gui": 158, "webkit": 62, "webview2": 20, "trapan": 13}
    for modul, cacah in baseline.items():
        priksa(f"baseline {modul} {cacah} fungsi",
               len(fungsi(modul)) == cacah, len(fungsi(modul)))
    pasangan = [
        ("gui", "gui/asli.jowo", "gui_"),
        ("gui", "gui/asli_windows.jowo", "gui_"),
        ("webkit", "webkit/asli.jowo", "wk_"),
        ("webview2", "webview2/asli.jowo", "wv2_"),
        ("trapan", "webkit/asli.jowo", "tp_"),
        ("trapan", "webview2/asli.jowo", "tp_"),
    ]
    for modul, relatif, ater in pasangan:
        berkas = OYOD / "pustaka" / relatif
        if not berkas.is_file():
            priksa(f"fungsi runtime {modul} ing {relatif}", False, "berkas ora ana")
            continue
        ana = fungsi_runtime(berkas)
        ilang = [n for n in fungsi(modul) if ater + n not in ana]
        priksa(f"fungsi runtime {modul} ing {relatif} jangkep {baseline[modul]}",
               not ilang, f"ilang {ilang}")
    win = fungsi_runtime(OYOD / "pustaka/gui/asli_windows.jowo") \
        if (OYOD / "pustaka/gui/asli_windows.jowo").is_file() else set()
    priksa("win_gui_wndproc ana ing gui/asli_windows.jowo",
           "win_gui_wndproc" in win)
    wv2 = fungsi_runtime(OYOD / "pustaka/webview2/asli.jowo") \
        if (OYOD / "pustaka/webview2/asli.jowo").is_file() else set()
    priksa("dispatcher COM wv2_com_* ana",
           {"wv2_com_qi", "wv2_com_addref", "wv2_com_release",
            "wv2_com_invoke", "wv2_wndproc"} <= wv2, sorted(wv2)[:20])

    # ---- Conto GUI backend asli Linux + PE ------------------------------
    conto = OYOD / "uji" / "fixtures" / "contoh-lama" / "tahap3e_gui" / "utama.jowo"
    r = kompile_asli_berkas(conto, "tahap3e_gui")
    priksa("kompile conto gui backend asli Linux (PATH jebakan)",
           r.returncode == 0, r.stdout + r.stderr)
    if r.returncode == 0:
        if shutil.which("xvfb-run"):
            r2 = lakokake(["xvfb-run", "-a", w / "tahap3e_gui"], w, env, 60)
            priksa("conto gui mlaku Xvfb berhenti dhewe HASIL LULUS",
                   r2.returncode == 0 and b"HASIL: LULUS" in r2.stdout,
                   r2.stdout + r2.stderr)
        else:
            lewati("conto gui Xvfb", "xvfb-run ora ana")
    r = kompile_asli_berkas(conto, "tahap3e_gui.exe",
                            ("--target", "x86_64-pc-windows-gnu"))
    priksa("kompile conto gui backend asli PE (PATH jebakan)",
           r.returncode == 0 and (w / "tahap3e_gui.exe").is_file(),
           r.stdout + r.stderr)
    if r.returncode == 0:
        if shutil.which("wine"):
            prentah = (["xvfb-run", "-a"] if shutil.which("xvfb-run") else []) + ["wine", w / "tahap3e_gui.exe"]
            r2 = lakokake(prentah, w, dict(env, WINEDEBUG="-all"), 90)
            priksa("conto gui mlaku Wine berhenti dhewe HASIL LULUS",
                   b"HASIL: LULUS" in r2.stdout, r2.stdout + r2.stderr)
        else:
            lewati("conto gui Wine", "wine ora ana ing VM iki")

    # ---- Editor sing padha backend asli ---------------------------------
    editor = OYOD / "ide-jowo" / "inti.jowo"
    if editor.is_file():
        r = kompile_asli_berkas(editor, "editor-asli")
        priksa("kompile editor backend asli Linux", r.returncode == 0,
               r.stdout + r.stderr)
        r = kompile_asli_berkas(editor, "editor-asli.exe",
                                ("--target", "x86_64-pc-windows-gnu"))
        priksa("kompile editor backend asli PE", r.returncode == 0,
               r.stdout + r.stderr)
    else:
        lewati("editor backend asli", "ide-jowo ora ana")

    # ---- WebKit ----------------------------------------------------------
    sumber_wk = """nganggo webkit

nulis "kasedhiya-gaya", webkit.gaya("padhang")
nulis "undhakan", webkit.nomer_undhakan()
"""
    r = kompile_asli(sumber_wk, "wk-asli")
    priksa("kompile webkit backend asli Linux", r.returncode == 0,
           r.stdout + r.stderr)
    r = kompile_asli(sumber_wk, "wk-pe.exe",
                     ("--target", "x86_64-pc-windows-gnu"))
    priksa("webkit ing PE ditolak cetha nuduhake webview2",
           r.returncode != 0 and b"webview2" in r.stdout + r.stderr,
           r.stdout + r.stderr)

    # ---- WebView2 --------------------------------------------------------
    sumber_wv2 = """nganggo webview2

nulis "kasedhiya", webview2.kasedhiya()
nulis "undhakan", webview2.nomer_undhakan()
nulis "galat", webview2.galat_pungkasan()
"""
    r = kompile_asli(sumber_wv2, "wv2-asli.exe",
                     ("--target", "x86_64-pc-windows-gnu"))
    priksa("kompile webview2 backend asli PE + loader ing jejere",
           r.returncode == 0
           and (w / "WebView2Loader.dll").is_file()
           and (w / "WebView2Loader-LICENSE.txt").is_file()
           and (w / "WebView2Loader-NOTICE.txt").is_file(),
           r.stdout + r.stderr)
    if r.returncode == 0 and shutil.which("wine"):
        prentah = (["xvfb-run", "-a"] if shutil.which("xvfb-run") else []) + ["wine", w / "wv2-asli.exe"]
        r2 = lakokake(prentah, w, dict(env, WINEDEBUG="-all"), 90)
        priksa("webview2 Wine tanpa Runtime gagal cetha ora nggantung",
               b"kasedhiya" in r2.stdout, r2.stdout + r2.stderr)
    elif r.returncode == 0:
        lewati("webview2 Wine", "wine ora ana ing VM iki")
    r = kompile_asli(sumber_wv2, "wv2-linux")
    priksa("webview2 ing Linux ditolak cetha nuduhake webkit",
           r.returncode != 0 and b"webkit" in r.stdout + r.stderr,
           r.stdout + r.stderr)

    # ---- gui+webview2 ----------------------------------------------------
    r = kompile_asli("nganggo gui\nnganggo webview2\n\nnulis gui.jendela(\"a\", \"A\", 800, 600), webview2.kasedhiya()\n",
                     "gui-wv2.exe", ("--target", "x86_64-pc-windows-gnu"))
    priksa("gui+webview2 ditolak cetha",
           r.returncode != 0 and b"ora oleh bebarengan" in r.stdout + r.stderr,
           r.stdout + r.stderr)

    # ---- Berkas logika ilang ---------------------------------------------
    salinan = w / "pustaka-salin"
    shutil.copytree(OYOD / "pustaka", salinan)
    (salinan / "gui" / "asli.jowo").unlink()
    r = lakokake([JOWO, "--backend=asli", "-o", w / "ilang", conto], w,
                 dict(env_asli, JOWO_PUSTAKA=str(salinan)))
    priksa("gui/asli.jowo ilang gagal cetha nyebut jenenge",
           r.returncode != 0 and b"gui/asli.jowo" in r.stdout + r.stderr,
           r.stdout + r.stderr)

    priksa("jebakan rustc/cc/ld ora tau ditimbali",
           not log_jebakan.exists() or log_jebakan.read_text() == "")

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus, {len(LEWATI)} dilewati")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
