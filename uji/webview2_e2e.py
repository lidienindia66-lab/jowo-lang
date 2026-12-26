#!/usr/bin/env python3
"""E2E webview2 Jowo (tahap 2 v0.1.4): browser Windows WebView2.

Sing dibuktekake, lan sing ORA:

- Statis tansah: pohon paket lan loader resmi (hash DLL persis pin,
  lisensi, ASAL.md), 20 fungsi njero (19 wiwit v0.1.4 + dialog_pesen), urutan slot saben vtable
  marang dhaptar WebView2.idl resmi ing ngisor, IID, lan pager runtime
  (settings FALSE, variabel sakubeng dibusak, loader mutlak).
- Hansip dan penolakan tanpa rustc: Hansip tidak memeriksa
  target, Linux menolak webview2, gui+webview2 ditolak, webkit di
  Windows menunjukkan webview2, _webview2 dari pengguna ditolak,
  ukuran pecahan ditolak, impor tanpa panggilan, loader
  rusak/tanpa lisensi gagal sebelum kompile, --rust galat
  migrasi dan tidak menyalin apa pun.
- Cross-compile backend asli (tanpa mingw/std rustc): probe semua
  fungsi njero, contoh browser_windows menjadi PE x64 dengan
  manifest/ikon tanpa WebView2Loader.dll sebagai impor statis,
  DLL+lisensi di samping .exe untuk -o dan asil/ proyek. Slot
  vtable/IID/pager diperiksa statis di pustaka/webview2/asli.jowo.
- Wine yen ana: tanpa DLL lan DLL resmi tanpa Runtime loro-lorone
  nampilake dialog Win32 basa Indonesia sing ngenteni (judhul
  jendela X dipriksa, screenshot, ditutup Enter XTEST) banjur metu
  kode 1 mawa pesen stderr sing padha (0x80070002 ing VM iki); banjur MOCK loader COM
  kanggo uji wae (uji/webview2_mock_loader.c, dudu WebView2 lan ora
  tau melu paket) ing Xvfb: environment -> controller -> settings ->
  kadadeyan -> bounds -> antrean navigasi, toolbar (Enter, Momot
  maneh, Bali, Maju, Bukak, Mandheg), popup gestur/tanpa gestur,
  pindhah/owahi ukuran, QueryInterface, cacah rujukan, pembersihan,
  momot_html, pratinjau ditolak, lan gagal environment/controller.

Wine tanpa Runtime lan mock DUDU bukti PC Windows sungguhan, dudu
bukti situs katon, lan dudu bukti mlebu akun utawa video. Dalan cache
mlaku langsung uga durung kabukten: kuwi butuh jowo.exe native ing
Windows (jalur binarine padha lan entri cache mriksa loader-e, nanging
ora ana sing nglakokake ing kene).

Jalankan: python3 uji/webview2_e2e.py [jalur-jowo]
Binari utama dari argumen, JOWO_BIN/JOWO, atau asil/jowo.
"""
import ctypes
import hashlib
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
    or OYOD / "asil" / "jowo").resolve()
ENV = dict(os.environ, PATH=os.pathsep.join(
    p for p in os.environ.get("PATH", "").split(os.pathsep)
    if p and Path(p) != Path.home() / ".cargo/bin"))
for _k in ("JOWO_DALAN", "JOWO_PUSTAKA", "JOWO_TANPA_CACHE",
           "WOJO_DALAN", "WOJO_PUSTAKA", "WOJO_TANPA_CACHE"):
    ENV.pop(_k, None)
GAGAL, LEWATI, CACAH = [], [], 0
TARGET = "x86_64-pc-windows-gnu"
HASH_DLL = "aab9cedc175f7c4173a864e4d8b5708ccde7a2bd5fd07ea7365e85944e6aaff3"
HASH_NUPKG = "ce932a5fc2e49a050839434eec3d31f8ff0b7cb8e2ffcc79cb541b256f4b1f2b"
PREFIX = Path(os.environ.get(
    "JOWO_WINEPREFIX", Path.home() / ".cache" / "jowo-windows-uji" / "wineprefix"))

# Dhaptar metode WebView2.idl resmi Microsoft.Web.WebView2
# 1.0.4402.50 sawise IUnknown, sengaja ditulis maneh ing uji: iki sing
# nyekel slot runtime sing geser. (interface, IID, [metode slot 3..])
IDL = [
    ("ICoreWebView2Environment", "b96d755e-0319-4e92-a296-23436f46a1fc",
     ['CreateCoreWebView2Controller', 'CreateWebResourceResponse',
      'get_BrowserVersionString', 'add_NewBrowserVersionAvailable',
      'remove_NewBrowserVersionAvailable']),
    ("ICoreWebView2Controller", "4d00c0d1-9434-4eb6-8078-8697a560334f",
     ['get_IsVisible', 'put_IsVisible', 'get_Bounds', 'put_Bounds',
      'get_ZoomFactor', 'put_ZoomFactor', 'add_ZoomFactorChanged',
      'remove_ZoomFactorChanged', 'SetBoundsAndZoomFactor', 'MoveFocus',
      'add_MoveFocusRequested', 'remove_MoveFocusRequested', 'add_GotFocus',
      'remove_GotFocus', 'add_LostFocus', 'remove_LostFocus',
      'add_AcceleratorKeyPressed', 'remove_AcceleratorKeyPressed',
      'get_ParentWindow', 'put_ParentWindow',
      'NotifyParentWindowPositionChanged', 'Close', 'get_CoreWebView2']),
    ("ICoreWebView2", "76eceacb-0462-4d94-ac83-423a6793775e",
     ['get_Settings', 'get_Source', 'Navigate', 'NavigateToString',
      'add_NavigationStarting', 'remove_NavigationStarting',
      'add_ContentLoading', 'remove_ContentLoading', 'add_SourceChanged',
      'remove_SourceChanged', 'add_HistoryChanged', 'remove_HistoryChanged',
      'add_NavigationCompleted', 'remove_NavigationCompleted',
      'add_FrameNavigationStarting', 'remove_FrameNavigationStarting',
      'add_FrameNavigationCompleted', 'remove_FrameNavigationCompleted',
      'add_ScriptDialogOpening', 'remove_ScriptDialogOpening',
      'add_PermissionRequested', 'remove_PermissionRequested',
      'add_ProcessFailed', 'remove_ProcessFailed',
      'AddScriptToExecuteOnDocumentCreated',
      'RemoveScriptToExecuteOnDocumentCreated', 'ExecuteScript',
      'CapturePreview', 'Reload', 'PostWebMessageAsJson',
      'PostWebMessageAsString', 'add_WebMessageReceived',
      'remove_WebMessageReceived', 'CallDevToolsProtocolMethod',
      'get_BrowserProcessId', 'get_CanGoBack', 'get_CanGoForward', 'GoBack',
      'GoForward', 'GetDevToolsProtocolEventReceiver', 'Stop',
      'add_NewWindowRequested', 'remove_NewWindowRequested',
      'add_DocumentTitleChanged', 'remove_DocumentTitleChanged',
      'get_DocumentTitle', 'AddHostObjectToScript',
      'RemoveHostObjectFromScript', 'OpenDevToolsWindow',
      'add_ContainsFullScreenElementChanged',
      'remove_ContainsFullScreenElementChanged',
      'get_ContainsFullScreenElement', 'add_WebResourceRequested',
      'remove_WebResourceRequested', 'AddWebResourceRequestedFilter',
      'RemoveWebResourceRequestedFilter', 'add_WindowCloseRequested',
      'remove_WindowCloseRequested']),
    ("ICoreWebView2Settings", "e562e4f0-d7fa-43ac-8d71-c05150499f00",
     ['get_IsScriptEnabled', 'put_IsScriptEnabled', 'get_IsWebMessageEnabled',
      'put_IsWebMessageEnabled', 'get_AreDefaultScriptDialogsEnabled',
      'put_AreDefaultScriptDialogsEnabled', 'get_IsStatusBarEnabled',
      'put_IsStatusBarEnabled', 'get_AreDevToolsEnabled',
      'put_AreDevToolsEnabled', 'get_AreDefaultContextMenusEnabled',
      'put_AreDefaultContextMenusEnabled', 'get_AreHostObjectsAllowed',
      'put_AreHostObjectsAllowed', 'get_IsZoomControlEnabled',
      'put_IsZoomControlEnabled', 'get_IsBuiltInErrorPageEnabled',
      'put_IsBuiltInErrorPageEnabled']),
    ("ICoreWebView2NavigationStartingEventArgs",
     "5b495469-e119-438a-9b18-7604f25f2e49",
     ['get_Uri', 'get_IsUserInitiated', 'get_IsRedirected',
      'get_RequestHeaders', 'get_Cancel', 'put_Cancel', 'get_NavigationId']),
    ("ICoreWebView2NavigationCompletedEventArgs",
     "30d68b7d-20d9-4752-a9ca-ec8448fbb5c1",
     ['get_IsSuccess', 'get_WebErrorStatus', 'get_NavigationId']),
    ("ICoreWebView2SourceChangedEventArgs",
     "31e0e545-1dba-4266-8914-f63848a1f7d7", ['get_IsNewDocument']),
    ("ICoreWebView2NewWindowRequestedEventArgs",
     "34acb11c-fc37-4418-9132-f9c21d1eafb9",
     ['get_Uri', 'put_NewWindow', 'get_NewWindow', 'put_Handled',
      'get_Handled', 'get_IsUserInitiated', 'GetDeferral',
      'get_WindowFeatures']),
    ("ICoreWebView2ProcessFailedEventArgs",
     "8155a9a4-1474-4a86-8cae-151b0fa6b8ca", ['get_ProcessFailedKind']),
]
IID_HANDLER = [
    "4e8a3389-c9d8-4bd2-b6b5-124fee6cc14d",
    "6c4819f3-c9b7-4260-8127-c9f5bde7f68c",
    "9adbe429-f36d-432b-9ddc-f8881fbd76e3",
    "d33a35bf-1c49-4f98-93ab-006e0533fe1c",
    "3c067f9f-5388-4772-8b48-79f7ef1ab37c",
    "c79a420c-efd9-4058-9295-3e8b4bcab645",
    "f5f2b923-953e-4042-9f95-f3a118e1afd4",
    "d4c185fe-c81c-4989-97af-2d3fa7ab5651",
    "79e0aea4-990b-42d9-aa1d-0fcc2e5bc7f1",
    "5c19e9e0-092f-486b-affa-ca8231913039",
]
DEKLARASI = [
    "fungsi kasedhiya() -> bolean",
    "fungsi nomer_undhakan() -> tulisan",
    "fungsi galat_pungkasan() -> tulisan",
    "fungsi dialog_pesen(judhul: &tulisan, pesen: &tulisan) -> bolean",
    "fungsi jendela(id: &tulisan, judhul: &tulisan, jembar: utuh, dhuwur: utuh, profil: &tulisan) -> bolean",
    "fungsi bukak(id: &tulisan, alamat: &tulisan) -> bolean",
    "fungsi momot_html(id: &tulisan, html: &tulisan) -> bolean",
    "fungsi bali(id: &tulisan) -> bolean",
    "fungsi maju(id: &tulisan) -> bolean",
    "fungsi momot_maneh(id: &tulisan) -> bolean",
    "fungsi mandheg(id: &tulisan) -> bolean",
    "fungsi bisa_bali(id: &tulisan) -> bolean",
    "fungsi bisa_maju(id: &tulisan) -> bolean",
    "fungsi lagi_momot(id: &tulisan) -> bolean",
    "fungsi alamat(id: &tulisan) -> tulisan",
    "fungsi judhul_kaca(id: &tulisan) -> tulisan",
    "fungsi kahanan(id: &tulisan) -> tulisan",
    "fungsi galat(id: &tulisan) -> tulisan",
    "fungsi mlaku() -> bolean",
    "fungsi tutup() -> bolean",
]


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {str(katerangan)[:900]}"))
    if not kahanan:
        GAGAL.append(jeneng)


def lewati(jeneng, sebab):
    LEWATI.append(jeneng)
    print(f"LEWATI {jeneng}: {sebab}")


def gawe(wadhah, relatif, isi):
    berkas = wadhah / relatif
    berkas.parent.mkdir(parents=True, exist_ok=True)
    berkas.write_text(isi, encoding="utf-8")
    return berkas


def lakokake(prentah, env=None, cwd=None, wates=300):
    return subprocess.run([str(p) for p in prentah], capture_output=True,
                          text=True, env=dict(ENV, **(env or {})),
                          cwd=cwd, timeout=wates)


def golek_wine():
    for calon in (shutil.which("wine64", path=ENV["PATH"]),
                  shutil.which("wine", path=ENV["PATH"]),
                  "/usr/lib/wine/wine64"):
        if calon and Path(calon).exists():
            return calon
    return None


PROGRAM_MOCK = '''nganggo webview2

nulis "kasedhiya", webview2.kasedhiya(), webview2.nomer_undhakan()
nulis "jendela", webview2.jendela("utama", "Browser Uji", 900, 650, "profil-uji")
nulis "antre", webview2.bukak("utama", "https://example.com/")
nulis "mlaku", webview2.mlaku()
nulis "alamat", webview2.alamat("utama")
nulis "judhul", webview2.judhul_kaca("utama")
nulis "kahanan", webview2.kahanan("utama")
nulis "galat", webview2.galat("utama")
nulis "pungkasan", webview2.galat_pungkasan()
nulis "bisa", webview2.bisa_bali("utama"), webview2.bisa_maju("utama"), webview2.lagi_momot("utama")
'''

PROGRAM_HTML = '''nganggo webview2

nulis "jendela", webview2.jendela("utama", "HTML Uji", 900, 650, "profil-html")
nulis "antre", webview2.momot_html("utama", "<h1>Halo Jowo</h1>")
nulis "mlaku", webview2.mlaku()
nulis "alamat", webview2.alamat("utama")
nulis "kahanan", webview2.kahanan("utama")
'''


def main():
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, atau "
              "letakkan hasil bootstrap di asil/jowo)")
        return 1
    w = Path(tempfile.mkdtemp(prefix="webview2-e2e-"))
    ENV["JOWO_CACHE"] = str(w / "cache")

    # ---- Statis: paket, loader, fungsi, vtable -----------------------
    paket = OYOD / "pustaka" / "webview2"
    loader = paket / "loader" / "x64"
    pohon = sorted(str(x.relative_to(paket)).replace(os.sep, "/")
                   for x in paket.rglob("*") if x.is_file())
    priksa("pohon paket webview2 persis",
           pohon == ["asli.jowo", "loader/x64/ASAL.md",
                     "loader/x64/LICENSE.txt", "loader/x64/NOTICE.txt",
                     "loader/x64/WebView2Loader.dll", "utama.jowo"], pohon)
    dll = loader / "WebView2Loader.dll"
    priksa("loader x64 resmi: 195424 bita, SHA-256 persis pin",
           dll.is_file() and dll.stat().st_size == 195424
           and hashlib.sha256(dll.read_bytes()).hexdigest() == HASH_DLL
           and HASH_DLL in (OYOD / "kompiler" / "cli_dhasar.jowo").read_text(encoding="utf-8"))
    asal = (loader / "ASAL.md").read_text(encoding="utf-8")
    lisensi = (loader / "LICENSE.txt").read_text(encoding="utf-8")
    priksa("ASAL.md versi/URL/hash/tanggal + lisensi Microsoft wutuh",
           all(x in asal for x in ("1.0.4402.50", HASH_DLL, HASH_NUPKG,
                                   "api.nuget.org/v3-flatcontainer",
                                   "16 Desember 2026", "endorsement"))
           and "Copyright (C) Microsoft Corporation" in lisensi
           and (loader / "NOTICE.txt").stat().st_size > 0)
    utama = (paket / "utama.jowo").read_text(encoding="utf-8")
    fungsi = [b.strip() for b in utama.splitlines()
                 if b.strip().startswith("fungsi ")]
    priksa("blok njero _webview2 persis 20 fungsi",
           "njero _webview2:" in utama and fungsi == DEKLARASI, fungsi)

    runtime = (paket / "asli.jowo").read_text(encoding="utf-8")
    # Slot vtable yang dipakai dicatat di kepala asli.jowo dari
    # WebView2.idl resmi; periksa frasa slot kunci per interface
    # supaya slot yang bergeser tertangkap di sini.
    for frasa in ("CreateController 3", "get_BrowserVersionString 5",
                  "put_IsVisible 4", "put_Bounds 6", "MoveFocus 12",
                  "Close 24", "get_CoreWebView2 25",
                  "get_Settings 3", "Navigate 5",
                  "NavigateToString 6", "Reload 31",
                  "get_CanGoBack 38", "GoBack 40", "GoForward 41",
                  "Stop 43", "get_DocumentTitle 48",
                  "put_IsWebMessageEnabled", "put_AreHostObjectsAllowed 16"):
        priksa(f"slot vtable asli.jowo: {frasa}", frasa in runtime)
    priksa("IID handler semua di asli.jowo (heksa 32 digit)",
           all(i.replace("-", "") in runtime for i in IID_HANDLER))
    priksa("pager runtime asli.jowo: settings FALSE, lingkungan dibuang, loader mutlak",
           "IsWebMessageEnabled lan AreHostObjectsAllowed kalorone FALSE" in runtime
           and all(x in runtime for x in (
               "WEBVIEW2_BROWSER_EXECUTABLE_FOLDER",
               "GetModuleFileNameW", "CoInitializeEx"))
           and "additionalBrowserArguments" not in runtime)

    # ---- Hansip dan penolakan sebelum kompile ----------------------------
    sumber = gawe(w / "dhasar", "utama.jowo",
                  'nganggo webview2\n\nnulis webview2.kasedhiya()\n')
    r = lakokake([JOWO, "hansip", sumber])
    priksa("hansip webview2 aman (Hansip ora mriksa target)",
           r.returncode == 0 and "Hansip: aman" in r.stdout,
           r.stdout + r.stderr)
    r = lakokake([JOWO, sumber, "-o", w / "dhasar" / "app"])
    priksa("Linux nolak webview2 cetha, nuduhake webkit",
           r.returncode != 0 and "mung kanggo Windows x64" in r.stderr
           and "nganggo webkit" in r.stderr
           and not (w / "dhasar" / "app").exists(), r.stdout + r.stderr)
    campuran = gawe(w / "dhasar", "campuran.jowo", '''nganggo gui
nganggo webview2

nulis gui.JEMBAR_BAKU, webview2.kasedhiya()
''')
    r = lakokake([JOWO, campuran, "-o", w / "dhasar" / "campuran",
                  "--target", TARGET])
    priksa("gui+webview2 ditolak (loro putaran pesen)",
           r.returncode != 0 and "ora oleh bebarengan" in r.stderr
           and "putaran pesen" in r.stderr, r.stdout + r.stderr)
    wk = gawe(w / "dhasar", "webkit.jowo",
              'nganggo webkit\n\nnulis webkit.nomer_undhakan()\n')
    r = lakokake([JOWO, wk, "-o", w / "dhasar" / "wk", "--target", TARGET])
    priksa("webkit ing Windows ditolak nuduhake webview2",
           r.returncode != 0 and "nganggo webview2" in r.stderr
           and "WebKitGTK" in r.stderr, r.stdout + r.stderr)
    njero = gawe(w / "dhasar", "njero.jowo", 'nganggo _webview2\n\nnulis 1\n')
    r = lakokake([JOWO, "hansip", njero])
    priksa("_webview2 saka pangguna ditolak",
           r.returncode != 0 and "extension njero" in (r.stdout + r.stderr),
           r.stdout + r.stderr)
    pecahan = gawe(w / "dhasar", "pecahan.jowo", '''nganggo webview2

nulis webview2.jendela("u", "U", 900.5, 650, "profil")
''')
    r = lakokake([JOWO, "hansip", pecahan])
    priksa("ukuran pecahan ditolak (utuh asli, dudu lawas f64)",
           r.returncode != 0, r.stdout + r.stderr)
    tanpa = gawe(w / "dhasar", "tanpa.jowo", 'nganggo webview2\n\nnulis 1\n')
    r = lakokake([JOWO, "--rust", tanpa])
    priksa("--rust galat migrasi (impor tanpa panggilan pun ditolak)",
           r.returncode != 0
           and "sudah dihapus pada Jowo v0.34.0" in r.stderr,
           r.stdout + r.stderr)
    r = lakokake([JOWO, "hansip", tanpa])
    priksa("impor tanpa panggilan lolos Hansip",
           r.returncode == 0, r.stdout + r.stderr)
    r = lakokake([JOWO, "rapikake", "--priksa", paket / "utama.jowo",
                  OYOD / "uji" / "fixtures" / "contoh-lama" / "browser_windows" / "utama.jowo"])
    priksa("rapikake --priksa pustaka lan conto webview2",
           r.returncode == 0, r.stdout + r.stderr)
    r = lakokake([JOWO, "peling", "--kenceng", paket / "utama.jowo",
                  OYOD / "uji" / "fixtures" / "contoh-lama" / "browser_windows" / "utama.jowo"])
    priksa("peling --kenceng pustaka lan conto webview2",
           r.returncode == 0 and "ora ana peling" in r.stdout + r.stderr,
           r.stdout + r.stderr)

    # Loader rusak / tanpa lisensi: gagal sebelum kompile, dan
    # --rust galat migrasi tidak menyalin apa pun.
    for jeneng, owahi, tandha in (
            ("dll-rusak", lambda d: (d / "webview2/loader/x64/WebView2Loader.dll")
             .write_bytes(b"DLL palsu"), "SHA-256"),
            ("dll-ilang", lambda d: (d / "webview2/loader/x64/WebView2Loader.dll")
             .unlink(), "ilang"),
            ("lisensi-ilang", lambda d: (d / "webview2/loader/x64/LICENSE.txt")
             .unlink(), "LICENSE.txt")):
        salinan = w / f"pustaka-{jeneng}"
        shutil.copytree(OYOD / "pustaka", salinan)
        owahi(salinan)
        weton = w / jeneng
        weton.mkdir()
        r = lakokake([JOWO, sumber, "-o", weton / "app", "--target", TARGET],
                     env={"JOWO_PUSTAKA": str(salinan)})
        priksa(f"loader {jeneng} gagal jelas sebelum kompile",
               r.returncode != 0 and "pustaka baku rusak" in r.stderr
               and tandha in r.stderr and not list(weton.iterdir()),
               r.stdout + r.stderr)
        if jeneng == "dll-rusak":
            r = lakokake([JOWO, "--rust", sumber, "--target", TARGET],
                         env={"JOWO_PUSTAKA": str(salinan)}, cwd=weton)
            priksa("--rust galat migrasi dan tidak menyalin loader",
                   r.returncode != 0
                   and "sudah dihapus pada Jowo v0.34.0" in r.stderr
                   and not list(weton.iterdir()), r.stderr)

    # ---- Cross-compile backend asli --------------------------------
    # Backend asli menulis PE sendiri: mingw/objdump hanya untuk
    # pemeriksaan PE opsional, bukan prasyarat kompile.
    objdump = shutil.which("x86_64-w64-mingw32-objdump", path=ENV["PATH"])

    # Probe njero: kabeh fungsi ditimbali, dikompile wae.
    baris = ["nganggo webview2", ""]
    for i, d in enumerate(DEKLARASI):
        jeneng = d.split("(")[0].split()[-1]
        params = d[d.index("(") + 1:d.rindex(")")]
        argumen = []
        if params.strip():
            for p in params.split(", "):
                argumen.append("1" if p.endswith(": utuh") else '"x"')
        baris.append(f"iki asil{i} = webview2.{jeneng}({', '.join(argumen)})")
    probe = gawe(w / "probe", "utama.jowo", "\n".join(baris) + "\n")
    r = lakokake([JOWO, probe, "-o", w / "probe" / "app", "--target", TARGET])
    priksa("probe 20 fungsi njero webview2 cross Windows",
           r.returncode == 0 and (w / "probe" / "app.exe").is_file(),
           r.stdout + r.stderr)

    conto = w / "conto"
    conto.mkdir()
    r = lakokake([JOWO, OYOD / "uji" / "fixtures" / "contoh-lama" / "browser_windows" / "utama.jowo",
                  "-o", conto / "browser-jowo", "--target", TARGET])
    exe = conto / "browser-jowo.exe"
    priksa("conto/browser_windows cross Windows + loader/lisensi ing jejere",
           r.returncode == 0 and exe.is_file()
           and hashlib.sha256((conto / "WebView2Loader.dll").read_bytes())
           .hexdigest() == HASH_DLL
           and (conto / "WebView2Loader-LICENSE.txt").read_bytes()
           == (loader / "LICENSE.txt").read_bytes()
           and (conto / "WebView2Loader-NOTICE.txt").read_bytes()
           == (loader / "NOTICE.txt").read_bytes(),
           r.stdout + r.stderr)
    if objdump and exe.is_file():
        x = subprocess.run([objdump, "-x", str(exe)], text=True,
                           capture_output=True).stdout
        p = subprocess.run([objdump, "-p", str(exe)], text=True,
                           capture_output=True).stdout
        isi = exe.read_bytes()
        priksa("PE x64, manifest Common Controls 6 + ikon, loader dudu impor statis",
               "file format pei-x86-64" in x and "0x000018" in x
               and b"Microsoft.Windows.Common-Controls" in isi
               and b"\x89PNG" in isi
               and "WebView2Loader" not in p
               and "USER32.dll" in p and "ole32.dll" in p,
               x[:400] + p[-600:])
    else:
        lewati("PE/manifest/impor conto", "x86_64-w64-mingw32-objdump ora ana")

    proyek = w / "proyek"
    gawe(proyek, "jowo.proyek", f"jeneng = browserku\ntarget = {TARGET}\n")
    gawe(proyek, "utama.jowo", PROGRAM_MOCK)
    r = lakokake([JOWO, "bangun"], cwd=proyek)
    priksa("proyek asil/ entuk .exe + loader + lisensi",
           r.returncode == 0
           and (proyek / "asil" / "browserku.exe").is_file()
           and hashlib.sha256((proyek / "asil" / "WebView2Loader.dll")
                              .read_bytes()).hexdigest() == HASH_DLL
           and (proyek / "asil" / "WebView2Loader-LICENSE.txt").is_file()
           and (proyek / "asil" / "WebView2Loader-NOTICE.txt").is_file(),
           r.stdout + r.stderr)

    # ---- Wine: tanpa DLL, DLL resmi tanpa Runtime, mock -------------------
    wine = golek_wine()
    if not wine:
        lewati("Wine webview2", "Wine ora ana")
        return ringkesan()
    xvfb = None
    disp = None
    if shutil.which("Xvfb", path=ENV["PATH"]):
        disp = f":{300 + os.getpid() % 400}"
        xvfb = subprocess.Popen(["Xvfb", disp, "-screen", "0", "1280x900x24"],
                                stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, env=ENV)
        time.sleep(1)

    def mlaku_wine(exe, cwd, wates=90, **tambahan):
        e = dict(ENV, WINEPREFIX=str(PREFIX), WINEDEBUG="-all",
                 WINEDLLOVERRIDES="mscoree,mshtml=")
        if disp:
            e["DISPLAY"] = disp
        e.update({k: str(v) for k, v in tambahan.items()})
        return subprocess.run([wine, str(exe)], text=True, capture_output=True,
                              cwd=cwd, timeout=wates, env=e)


    class HasilDialog:
        def __init__(self, returncode, stdout, stderr, katon, png):
            self.returncode, self.stdout, self.stderr = returncode, stdout, stderr
            self.katon, self.png = katon, png

    def mlaku_wine_dialog(exe, cwd, png):
        """Lakokake conto browser sing kudu gagal mawa dialog modal:
        priksa judhul dialog katon ing Xvfb, potret, tutup nganggo
        Enter XTEST sungguhan, banjur waca kode metu lan stderr-e.
        Tanpa Xvfb dialog ora bisa katon lan proses metu dhewe."""
        e = dict(ENV, WINEPREFIX=str(PREFIX), WINEDEBUG="-all",
                 WINEDLLOVERRIDES="mscoree,mshtml=")
        if disp:
            e["DISPLAY"] = disp
        berkas_out = open(cwd / "dialog-stdout.txt", "w", encoding="utf-8")
        berkas_err = open(cwd / "dialog-stderr.txt", "w", encoding="utf-8")
        proses = subprocess.Popen([wine, str(exe)], cwd=cwd, env=e,
                                  stdout=berkas_out, stderr=berkas_err,
                                  text=True)
        katon = False
        if disp:
            katon = _tunggu_lan_tutup_dialog(proses, png)
        try:
            kode = proses.wait(timeout=30)
        except subprocess.TimeoutExpired:
            proses.kill()
            kode = proses.wait(timeout=10)
        berkas_out.close(); berkas_err.close()
        return HasilDialog(
            kode,
            (cwd / "dialog-stdout.txt").read_text(encoding="utf-8", errors="replace"),
            (cwd / "dialog-stderr.txt").read_text(encoding="utf-8", errors="replace"),
            katon, png)

    def _tunggu_lan_tutup_dialog(proses, png):
        """Tunggu jendela X mawa judhul dialog browser, potret nganggo
        ffmpeg yen ana, fokus, banjur Enter liwat XTEST (protokol
        FakeInput soket X11, pola sing padha karo gui_native_e2e.py).
        Bali True mung yen judhul dialog-e tenan katon."""
        try:
            x11 = ctypes.CDLL("libX11.so.6")
        except OSError:
            return False
        x11.XOpenDisplay.restype = ctypes.c_void_p
        x11.XDefaultRootWindow.restype = ctypes.c_ulong
        x11.XKeysymToKeycode.restype = ctypes.c_ubyte
        d = x11.XOpenDisplay(disp.encode())
        if not d:
            return False
        root = x11.XDefaultRootWindow(ctypes.c_void_p(d))
        judhul_dialog = "Browser Jowo belum bisa dibuka"
        pungkasan = time.time() + 90
        sasaran = None
        while time.time() < pungkasan and proses.poll() is None:
            r, par, anak, n = (ctypes.c_ulong(), ctypes.c_ulong(),
                               ctypes.POINTER(ctypes.c_ulong)(), ctypes.c_uint())
            x11.XQueryTree(ctypes.c_void_p(d), ctypes.c_ulong(root),
                           ctypes.byref(r), ctypes.byref(par),
                           ctypes.byref(anak), ctypes.byref(n))
            judhul = []
            for i in range(n.value):
                jeneng = ctypes.c_char_p()
                x11.XFetchName(ctypes.c_void_p(d), ctypes.c_ulong(anak[i]),
                               ctypes.byref(jeneng))
                teks = jeneng.value.decode(errors="replace") if jeneng.value else ""
                judhul.append(teks)
                if teks == judhul_dialog:
                    sasaran = anak[i]
            if sasaran:
                break
            if "Browser Jowo" in judhul:
                break  # Runtime ana: jendela browser, dudu dialog galat
            time.sleep(0.3)
        if not sasaran:
            return False
        time.sleep(0.5)
        if shutil.which("ffmpeg", path=ENV["PATH"]):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f",
                            "x11grab", "-draw_mouse", "0", "-video_size",
                            "1280x900", "-i", disp, "-frames:v", "1",
                            str(png)], capture_output=True,
                           env=dict(ENV, DISPLAY=disp))
            print(f"screenshot dialog: {png}")
        x11.XSetInputFocus(ctypes.c_void_p(d), ctypes.c_ulong(sasaran), 0, 0)
        x11.XFlush(ctypes.c_void_p(d))
        op, ev, er = ctypes.c_int(), ctypes.c_int(), ctypes.c_int()
        if not x11.XQueryExtension(ctypes.c_void_p(d), b"XTEST",
                                   ctypes.byref(op), ctypes.byref(ev),
                                   ctypes.byref(er)):
            return True
        nomer = int(disp[1:].split(".")[0])
        soket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        soket.connect(f"/tmp/.X11-unix/X{nomer}")
        soket.sendall(struct.pack("<BxHHHHH", ord("l"), 11, 0, 0, 0, 0))
        sirah = soket.recv(8)
        sisa = struct.unpack("<H", sirah[6:8])[0] * 4
        while sisa > 0:
            sisa -= len(soket.recv(sisa))
        keycode = x11.XKeysymToKeycode(ctypes.c_void_p(d), ctypes.c_ulong(0xff0d))
        for tipe in (2, 3):  # KeyPress, KeyRelease kanggo Return
            soket.sendall(struct.pack(
                "<BBHBBHIIIIhhIHBB", op.value, 2, 9, tipe, keycode,
                0, 0, root, 0, 0, 0, 0, 0, 0, 0, 0))
            time.sleep(0.1)
        soket.close()
        return True

    try:
        tanpa_dll = w / "tanpa-dll"
        tanpa_dll.mkdir()
        shutil.copy2(exe, tanpa_dll / "browser-jowo.exe")
        r = mlaku_wine_dialog(tanpa_dll / "browser-jowo.exe", tanpa_dll,
                              w / "dialog-tanpa-dll.png")
        priksa("Wine tanpa DLL: dialog katon, ditutup Enter, metu kode 1",
               (r.katon or not disp) and r.returncode == 1
               and "Browser ini belum bisa dibuka" in r.stderr
               and "belum didukung di Winlator" in r.stderr
               and "WebView2Loader.dll ora ketemu ing jejere .exe" in r.stderr
               and "developer.microsoft.com/en-us/microsoft-edge/webview2"
               in r.stderr, r.stdout + r.stderr)
        r = mlaku_wine_dialog(exe, conto, w / "dialog-tanpa-runtime.png")
        # Ing VM iki loader resmi mangsuli 0x80070002
        # (ERROR_FILE_NOT_FOUND). Mesin Wine sing kebeneran duwe
        # Runtime ora dianggep gagal ing kene, nanging uga ora diklaim
        # bukti situs katon.
        if "ora ketemu" in r.stderr:
            priksa("Wine DLL resmi tanpa Runtime: dialog katon, metu kode 1",
                   (r.katon or not disp) and r.returncode == 1
                   and "Browser ini belum bisa dibuka" in r.stderr
                   and "belum didukung di Winlator" in r.stderr
                   and "WebView2 Runtime (Evergreen) ora ketemu" in r.stderr
                   and re.search(r"\(0x[0-9A-F]{8}\)", r.stderr),
                   r.stdout + r.stderr)
            print("cathetan: loader resmi ing Wine mesin iki: "
                  + r.stderr.strip().splitlines()[0])
        else:
            lewati("Wine DLL resmi tanpa Runtime",
                   "Wine mesin iki ora mangsuli Runtime ora ketemu: "
                   + (r.stdout + r.stderr)[:200])

        if not xvfb:
            lewati("mock loader COM", "Xvfb ora ana kanggo jendela Wine")
            return ringkesan()
        mock_dll = w / "WebView2Loader-mock.dll"
        r = lakokake([mingw, "-shared", "-O2", "-Wall", "-o", mock_dll,
                      OYOD / "uji" / "webview2_mock_loader.c", "-lole32"])
        priksa("mock loader COM kanggo uji bisa dibangun (dudu WebView2)",
               r.returncode == 0 and mock_dll.is_file(), r.stdout + r.stderr)

        def siyapake_mock(jeneng, binari):
            d = w / jeneng
            d.mkdir()
            shutil.copy2(binari, d / "app.exe")
            shutil.copy2(mock_dll, d / "WebView2Loader.dll")
            return d

        aplikasi = proyek / "asil" / "browserku.exe"
        d = siyapake_mock("mock-lancar", aplikasi)
        r = mlaku_wine(d / "app.exe", d,
                       WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS="--jahat",
                       WEBVIEW2_BROWSER_EXECUTABLE_FOLDER="C:\\jahat",
                       WEBVIEW2_USER_DATA_FOLDER="C:\\jahat",
                       WEBVIEW2_CHANNEL_SEARCH_KIND="1",
                       WEBVIEW2_RELEASE_CHANNELS="beta")
        cathetan = (d / "mock-cathetan.txt").read_text(encoding="utf-8") \
            if (d / "mock-cathetan.txt").is_file() else ""
        priksa("mock: environment Evergreen, profil cetha, sakubeng resik",
               r.returncode == 0
               and "GetAvailableCoreWebView2BrowserVersionString wadhah=(null)"
               in cathetan
               and "browser=(null)" in cathetan and "options=(null)" in cathetan
               and "jowo\\webview2\\profil-uji" in cathetan
               and cathetan.count("=(ora ana)") == 5
               and "--jahat" not in cathetan, cathetan)
        qi = [b for b in cathetan.splitlines() if b.startswith("qi ")]
        priksa("mock: QueryInterface 10 handler (IUnknown+dhewe, asing ditolak)",
               len(qi) == 10
               and all("unknown=00000000 dhewe=00000000 asing=80004002 "
                       "weton_asing=null" in b for b in qi), qi)
        priksa("mock: settings aman sadurunge navigasi, kadadeyan wolu",
               "settings IsWebMessageEnabled=0" in cathetan
               and "settings AreHostObjectsAllowed=0" in cathetan
               and cathetan.index("AreHostObjectsAllowed")
               < cathetan.index("webview Navigate")
               and all(f"tandha={1000 + i}" in cathetan for i in range(8))
               and "controller put_IsVisible=1" in cathetan, cathetan)
        bounds = re.findall(r"put_Bounds (\d+),(\d+),(\d+),(\d+)", cathetan)
        priksa("mock: bounds toolbar, pindhah notify, owahi ukuran bounds anyar",
               len(bounds) >= 2 and bounds[0][:2] == ("0", "40")
               and bounds[1][:2] == ("0", "40") and bounds[0] != bounds[1]
               and "NotifyParentWindowPositionChanged" in cathetan, bounds)
        navigasi = [b for b in cathetan.splitlines()
                    if b.startswith("webview Navigate ")]
        priksa("mock: antrean, toolbar Enter localhost, popup, Bukak",
               navigasi == ["webview Navigate https://example.com/",
                            "webview Navigate http://localhost:8080/toolbar",
                            "webview Navigate https://example.org/popup",
                            "webview Navigate https://example.com/mandheg"]
               and "jahat.example" not in cathetan
               and cathetan.count("popup handled=1") == 2, navigasi)
        priksa("mock: Reload/GoBack/GoForward/Stop saka toolbar urip",
               all(x in cathetan for x in (
                   "klik Momot maneh ketemu=1 urip=1", "webview Reload",
                   "klik Bali ketemu=1 urip=1", "webview GoBack",
                   "klik Maju ketemu=1 urip=1", "webview GoForward",
                   "klik Mandheg ketemu=1 urip=1", "webview Stop")), cathetan)
        priksa("mock: pembersihan remove token, Close, rujukan persis",
               all(f"remove_{n} tandha={1000 + i}" in cathetan for i, n in
                   enumerate(("NavigationStarting", "NavigationCompleted",
                              "SourceChanged", "HistoryChanged",
                              "DocumentTitleChanged", "NewWindowRequested",
                              "ProcessFailed", "WindowCloseRequested")))
               and cathetan.index("remove_WindowCloseRequested")
               < cathetan.index("controller Close")
               and "rujukan webview bebas=0" in cathetan
               and "rujukan settings bebas=0" in cathetan
               and "rujukan controller bebas=1" in cathetan
               and "rujukan environment bebas=1" in cathetan, cathetan)
        priksa("mock: kahanan Jowo pungkasan (alamat/judhul/proses gagal)",
               "mlaku true" in r.stdout
               and "alamat https://example.org/popup" in r.stdout
               and "judhul Judhul https://example.org/popup" in r.stdout
               and "proses GPU metu (ProcessFailedKind 6)" in r.stdout
               and "bisa true false false" in r.stdout, r.stdout + r.stderr)

        html = gawe(w / "html", "utama.jowo", PROGRAM_HTML)
        r = lakokake([JOWO, html, "-o", w / "html" / "app", "--target", TARGET])
        d = siyapake_mock("mock-html", w / "html" / "app.exe") \
            if r.returncode == 0 else None
        r2 = mlaku_wine(d / "app.exe", d, JOWO_WEBVIEW2_MOCK_CARA="cendhak") \
            if d else None
        cathetan = (d / "mock-cathetan.txt").read_text(encoding="utf-8") \
            if d and (d / "mock-cathetan.txt").is_file() else ""
        priksa("mock: momot_html antri dadi NavigateToString",
               r2 is not None and r2.returncode == 0
               and "NavigateToString <h1>Halo Jowo</h1>" in cathetan
               and "mlaku true" in r2.stdout
               and "alamat about:blank" in r2.stdout,
               cathetan + (r2.stdout + r2.stderr if r2 else r.stdout + r.stderr))

        for cara, tandha in (("pratinjau", "pratinjau"),
                             ("gagal_environment", "environment WebView2 (0x80004005)"),
                             ("gagal_controller", "controller WebView2 (0x80004005)")):
            d = siyapake_mock(f"mock-{cara}", aplikasi)
            r = mlaku_wine(d / "app.exe", d, JOWO_WEBVIEW2_MOCK_CARA=cara)
            priksa(f"mock {cara}: mlaku false mawa galat cetha, ora nggantung",
                   r.returncode == 0 and "mlaku false" in r.stdout
                   and tandha in r.stdout, r.stdout + r.stderr)
    finally:
        server = Path(wine).parent / "wineserver64"
        if server.exists():
            subprocess.run([str(server), "-k"],
                           env=dict(ENV, WINEPREFIX=str(PREFIX)),
                           capture_output=True)
        if xvfb:
            xvfb.terminate()
    return ringkesan()


def ringkesan():
    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus, {len(GAGAL)} gagal, "
          f"{len(LEWATI)} dilewati"
          + (f"; gagal: {GAGAL}" if GAGAL else "")
          + (f"; dilewati: {LEWATI}" if LEWATI else ""))
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
