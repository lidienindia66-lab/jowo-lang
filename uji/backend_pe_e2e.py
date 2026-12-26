#!/usr/bin/env python3
"""E2E backend asli Windows PE Jowo: --backend=asli nulis PE32+ .exe
dhewe tanpa rustc/cc/as/ld/link, cross saka Linux lan dening
jowo.exe ing Wine (prefix tanpa rustc.exe). Korpus diferensial
padha karo backend_asli_e2e dibandhingake karo binari asli Linux;
PE dilakokake ing Wine. Iki bukti Wine, DUDU Winlator/PC Windows.

Tanpa Wine rangkaian iki DILEWATI mawa sebab cetha (metu 0).
Prefix Wine ing ~/.cache/jowo-pe-uji (dudu /tmp); ganti nganggo
JOWO_PE_WINEPREFIX. Binari jowo: $JOWO_BIN/$JOWO utawa asil/jowo.

Lakokake: python3 uji/backend_pe_e2e.py
"""
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(OYOD / "uji"))
from backend_asli_e2e import KASUS, GALAT  # noqa: E402

JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
TARGET = "x86_64-pc-windows-gnu"
PREFIX = Path(os.environ.get(
    "JOWO_PE_WINEPREFIX", Path.home() / ".cache" / "jowo-pe-uji" / "wineprefix"))

gagal = []
lulus = 0


def cathet(jeneng, ok, katrangan=""):
    global lulus
    if ok:
        lulus += 1
        print(f"lulus  {jeneng}")
    else:
        gagal.append(jeneng)
        print(f"GAGAL  {jeneng} {str(katrangan)[:400]}")


def lakokake(prentah, cwd, env=None, stdin=b"", wektu=90):
    return subprocess.run(prentah, cwd=cwd, env=env, input=stdin,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=wektu)


def env_wine(tambahan=None):
    env = dict(os.environ, WINEPREFIX=str(PREFIX), WINEDEBUG="-all")
    if tambahan:
        env.update(tambahan)
    return env


def wine_exe(dalan, args, cwd, env_tambahan=None, stdin=b"", wektu=90):
    return lakokake(["wine", str(dalan)] + list(args), cwd,
                    env_wine(env_tambahan), stdin, wektu)


def priksa_pe(dalan, subsystem_dikarepake):
    data = dalan.read_bytes()
    if data[:2] != b"MZ":
        return "dudu MZ"
    e_lfanew = struct.unpack_from("<I", data, 0x3c)[0]
    if data[e_lfanew:e_lfanew + 4] != b"PE\0\0":
        return "dudu PE"
    mesin, cacah_section = struct.unpack_from("<HH", data, e_lfanew + 4)
    if mesin != 0x8664:
        return f"mesin {mesin:#x}, dikarepake 0x8664"
    opt = e_lfanew + 24
    if struct.unpack_from("<H", data, opt)[0] != 0x20b:
        return "dudu PE32+"
    entry = struct.unpack_from("<I", data, opt + 16)[0]
    subsystem = struct.unpack_from("<H", data, opt + 68)[0]
    if subsystem != subsystem_dikarepake:
        return f"subsystem {subsystem}, dikarepake {subsystem_dikarepake}"
    dll_ciri = struct.unpack_from("<H", data, opt + 70)[0]
    if dll_ciri & 0x40 == 0 or dll_ciri & 0x100 == 0:
        return f"DllCharacteristics {dll_ciri:#x} tanpa ASLR/NX"
    ukuran_sirah = struct.unpack_from("<I", data, opt + 60)[0]
    jeneng = []
    entry_ing_text = False
    for i in range(cacah_section):
        o = opt + 240 + i * 40
        jeneng.append(data[o:o + 8].split(b"\0")[0].decode())
        virtual_ukuran, rva, mentah_ukuran, mentah_offset = \
            struct.unpack_from("<IIII", data, o + 8)
        ciri = struct.unpack_from("<I", data, o + 36)[0]
        if ciri & 0x80000000 and ciri & 0x20000000:
            return f"section {jeneng[-1]} W+X (dudu W^X)"
        if mentah_offset < ukuran_sirah and mentah_ukuran:
            return f"section {jeneng[-1]} nimpa sirah PE"
        if jeneng[-1] == ".text" and rva <= entry < rva + virtual_ukuran:
            entry_ing_text = True
    if not entry_ing_text:
        return "entry point ora ing .text"
    for kudu in [".text", ".rdata", ".data"]:
        if kudu not in jeneng:
            return f"section {kudu} ora ana ({jeneng})"
    # Direktori import (1), resource (2), exception (3), IAT (12).
    for indeks, label in [(1, "import"), (2, "resource"),
                          (3, "exception"), (12, "IAT")]:
        rva, ukuran = struct.unpack_from("<II", data, opt + 112 + indeks * 8)
        if rva == 0 or ukuran == 0:
            return f"direktori {label} kosong"
    return None


def gawe_jebakan(wadhah):
    jebakan = wadhah / "jebakan"
    jebakan.mkdir()
    cathetan = wadhah / "jebakan.log"
    for jeneng in ["rustc", "cargo", "cc", "gcc", "clang", "as", "ld",
                   "link", "windres", "rc", "x86_64-w64-mingw32-gcc",
                   "x86_64-w64-mingw32-ld", "wine"]:
        skrip = jebakan / jeneng
        skrip.write_text(
            f'#!/bin/sh\necho "{jeneng} $@" >> "{cathetan}"\nexit 99\n')
        skrip.chmod(0o755)
    return jebakan, cathetan


FFI = """
njero "msvcrt.dll":
    fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"
    fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"
njero dinamis "kernel32.dll":
    fungsi pid_c() -> utuh32 simbol "GetCurrentProcessId"
nulis abs_c(0 - 42), strlen_c("halo Jowo"), utuh32_dadi_utuh(pid_c()) > 0
bebaya:
    cocogake ffi_bukak_pustaka("user32.dll"):
        Kasil(h):
            nulis ffi_simbol_ana(h, "MessageBoxW"), ffi_simbol_ana(h, "OraAna123")
            nulis ffi_tutup_pustaka(h)
            nulis ffi_tutup_pustaka(h)
            nulis ffi_simbol_ana(h, "MessageBoxW")
        Kliru(t):
            nulis "kliru", t
    cocogake ffi_bukak_pustaka("oraana123.dll"):
        Kasil(h):
            nulis "ora kudune"
        Kliru(t):
            nulis "kliru cetha", dawa(t) > 0
    nulis ffi_tutup_pustaka(penunjuk_saka_utuh(4096))
    nulis ffi_simbol_ana(penunjuk_saka_utuh(4096), "MessageBoxW")
"""

# DLL pangguna jejer .exe (kaya sqlite3.dll): kudu ketemu liwat
# LOAD_LIBRARY_SEARCH_APPLICATION_DIR. Regresi v0.5.0: tandha
# DLL_LOAD_DIR kanggo basename ndadekake LoadLibraryExW galat 87.
FFI_DLL_PANGGUNA = """
njero dinamis "uji.dll":
    fungsi tambah_c(a: utuh32, b: utuh32) -> utuh32 simbol "tambah"
bebaya:
    cocogake ffi_bukak_pustaka("uji.dll"):
        Kasil(h):
            nulis "uji.dll ketemu", ffi_simbol_ana(h, "tambah")
            nulis ffi_tutup_pustaka(h)
        Kliru(t):
            nulis "uji.dll kliru", t
nulis tambah_c(20, 22)
"""

PROSES = """
nganggo sistem
nulis sistem.ing_windows()
nulis sistem.golek_program("cmd.exe") != ""
iki asil = sistem.lakokake("cmd.exe", ["/c", "echo halo-proses"], "", "", 5, 4096)
nulis asil
nulis sistem.weton_pungkasan()
nulis sistem.wadhah_saiki() != ""
nulis sistem.wadhah_binari() != ""
"""

SOKET = """
nganggo web
iki server = web.socket_ngrungokake_alamat("127.0.0.1", 18937)
iki klien = web.socket_sambung("127.0.0.1", 18937)
iki tampa = web.socket_nampa(server)
web.socket_kirim(klien, "halo-soket")
nulis web.socket_waca(tampa)
web.socket_tutup(klien)
web.socket_tutup(tampa)
web.socket_tutup(server)
nulis "soket-rampung"
"""

GUI = """
nganggo gui
njero "user32.dll":
    fungsi golek_jendela(kelas: penunjuk, judhul: &tulisan) -> penunjuk simbol "FindWindowA"
    fungsi jupuk_kontrol(induk: penunjuk, id: utuh32) -> penunjuk simbol "GetDlgItem"
    fungsi kirim_pesen(hwnd: penunjuk, pesen: utuh32, w: utuh, l: penunjuk) -> utuh simbol "SendMessageW"
fungsi tutup_aksi():
    nulis_berkas("klik.txt", "tombol diklik\\n")
    nulis "callback tombol", gui.nutul("tutup")
    gui.tutup()
fungsi timer_aksi():
    iki hwnd = golek_jendela(penunjuk_kosong(), "GUI PE")
    iki tombol = jupuk_kontrol(hwnd, dadi_utuh32(1003))
    kirim_pesen(hwnd, dadi_utuh32(273), 1003, tombol)
nulis gui.jendela("utama", "GUI PE", 420, 280)
gui.judhul("utama", "judhul", "Halo GUI PE")
gui.tandha("utama", "tandha", "backend asli")
gui.tombol("utama", "tutup", "Tutup", tutup_aksi)
nulis gui.sawise(300.0, timer_aksi)
nulis gui.mlaku()
nulis "rampung"
"""


def main():
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(setel JOWO_BIN/JOWO atau letakkan hasil bootstrap di asil/jowo)")
        return 1
    if not shutil.which("wine"):
        print("LEWATI backend PE: wine ora ana ing PATH")
        return 0
    PREFIX.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="jowo-backend-pe-") as sauntara:
        oyod = Path(sauntara)
        jebakan, cathetan_jebakan = gawe_jebakan(oyod)
        env_asli = {"PATH": str(jebakan)}

        # Korpus diferensial: PE ing Wine lawan binari asli Linux.
        for jeneng, sumber, pilihan in KASUS:
            wadhah = oyod / jeneng
            (wadhah / "linux" / "asil").mkdir(parents=True)
            (wadhah / "windows" / "asil").mkdir(parents=True)
            layang = wadhah / "program.jowo"
            layang.write_text(sumber)
            args = pilihan.get("args", [])
            stdin = pilihan.get("stdin", b"")
            env_program = dict(pilihan.get("env", {}))

            r = lakokake([str(JOWO), str(layang), "-o", "program",
                          "--backend=asli"], wadhah / "linux", env_asli)
            if r.returncode != 0:
                cathet(jeneng, False, "kompile linux gagal: "
                       + r.stderr.decode(errors="replace")[:300])
                continue
            mlaku_linux = lakokake([str(wadhah / "linux" / "program")] + args,
                                   wadhah / "linux", env_program, stdin)

            r = lakokake([str(JOWO), str(layang), "-o", "program",
                          "--backend=asli", "--target", TARGET],
                         wadhah / "windows", env_asli)
            exe = wadhah / "windows" / "program.exe"
            if r.returncode != 0 or not exe.is_file():
                cathet(jeneng, False, "kompile PE gagal: "
                       + r.stderr.decode(errors="replace")[:300])
                continue
            mlaku_pe = wine_exe(exe, args, wadhah / "windows",
                                env_program, stdin)
            stdout_linux = mlaku_linux.stdout
            stdout_pe = mlaku_pe.stdout
            if jeneng == "argumen-lingkungan":
                # argumen(0) dalan binari beda platform; liyane kudu padha.
                stdout_linux = b"\n".join(stdout_linux.split(b"\n")[1:])
                stdout_pe = b"\n".join(stdout_pe.split(b"\n")[1:])
            ok = (stdout_linux == stdout_pe
                  and mlaku_linux.returncode == mlaku_pe.returncode)
            for berkas in pilihan.get("berkas", []):
                isi_linux = (wadhah / "linux" / berkas).read_bytes() \
                    if (wadhah / "linux" / berkas).exists() else None
                isi_pe = (wadhah / "windows" / berkas).read_bytes() \
                    if (wadhah / "windows" / berkas).exists() else None
                ok = ok and isi_linux == isi_pe
            cathet(jeneng, ok,
                   f"linux=({mlaku_linux.returncode}, {mlaku_linux.stdout!r}) "
                   f"pe=({mlaku_pe.returncode}, {mlaku_pe.stdout!r}, "
                   f"{mlaku_pe.stderr[:200]!r})")

        # Galat runtime Jawa kode 101 ing PE.
        for jeneng, sumber, pesen in GALAT:
            wadhah = oyod / f"galat-{jeneng}"
            wadhah.mkdir()
            layang = wadhah / "program.jowo"
            layang.write_text(sumber)
            r = lakokake([str(JOWO), str(layang), "-o", "program",
                          "--backend=asli", "--target", TARGET],
                         wadhah, env_asli)
            if r.returncode != 0:
                cathet(f"galat-{jeneng}", False, "kompile PE gagal")
                continue
            mlaku = wine_exe(wadhah / "program.exe", [], wadhah)
            cathet(f"galat-{jeneng}",
                   mlaku.returncode == 101 and pesen in mlaku.stderr,
                   f"kode={mlaku.returncode} stderr={mlaku.stderr!r}")

        # FFI DLL, proses tanpa shell, socket TCP.
        for jeneng, sumber, dikarepake in [
                ("ffi-dll", FFI, b"42 9 true\ntrue false\nOk(())\n"),
                ("proses-windows", PROSES, b"true\ntrue\n0\nhalo-proses\r\n"),
                ("soket-tcp", SOKET, b"halo-soket\nsoket-rampung\n")]:
            wadhah = oyod / jeneng
            wadhah.mkdir()
            layang = wadhah / "program.jowo"
            layang.write_text(sumber)
            r = lakokake([str(JOWO), str(layang), "-o", "program",
                          "--backend=asli", "--target", TARGET],
                         wadhah, env_asli)
            if r.returncode != 0:
                cathet(jeneng, False, r.stderr.decode(errors="replace")[:300])
                continue
            mlaku = wine_exe(wadhah / "program.exe", [], wadhah)
            cathet(jeneng, mlaku.returncode == 0
                   and dikarepake in mlaku.stdout,
                   f"kode={mlaku.returncode} stdout={mlaku.stdout!r} "
                   f"stderr={mlaku.stderr[:200]!r}")

        # Regresi satuan wates proses PE: 1 kudu tegese 1 detik,
        # dudu 1 milidetik. Echo cepet rampung; program turu 2 detik
        # kena wates 1 detik (-2); wates ala ditolak -1.
        wadhah = oyod / "proses-wates-detik"
        wadhah.mkdir()
        layang_turu = wadhah / "turu.jowo"
        layang_turu.write_text('turu(2.0)\nnulis "rampung"\n')
        r_turu = lakokake([str(JOWO), str(layang_turu), "-o", "turu",
                           "--backend=asli", "--target", TARGET],
                          wadhah, env_asli)
        layang = wadhah / "program.jowo"
        layang.write_text("""
nganggo sistem
iki turu = sistem.wadhah_binari() + "\\\\turu.exe"
nulis sistem.lakokake("cmd.exe", ["/c", "echo cepet"], "", "", 1, 4096)
nulis sistem.weton_pungkasan()
nulis sistem.lakokake(turu, [], "", "", 1, 4096)
nulis sistem.galat_pungkasan()
nulis sistem.lakokake("cmd.exe", [], "", "", 0, 4096)
nulis sistem.lakokake("cmd.exe", [], "", "", 3601, 4096)
nulis sistem.lakokake("cmd.exe", [], "", "", 1, 1023)
nulis sistem.lakokake("cmd.exe", [], "", "", 1, 16777217)
""")
        r = lakokake([str(JOWO), str(layang), "-o", "program",
                      "--backend=asli", "--target", TARGET],
                     wadhah, env_asli)
        wiwit = time.monotonic()
        mlaku = wine_exe(wadhah / "program.exe", [], wadhah) \
            if r.returncode == 0 and r_turu.returncode == 0 else None
        suwene = time.monotonic() - wiwit
        cathet("proses-wates-detik",
               mlaku is not None and mlaku.returncode == 0
               and b"0\ncepet\r\n\n-2\n\n-1\n" in mlaku.stdout
               # Tahap 3B: timeout ora nambah pesen, persis backend Rust.
               and b"wates wektu" not in mlaku.stdout
               and mlaku.stdout.count(b"-1\n") >= 4
               and 0.8 <= suwene <= 8.0,
               f"suwene={suwene:.3f} "
               f"stdout={mlaku.stdout!r} " if mlaku else
               f"kompile gagal: {r.stderr.decode(errors='replace')[:300]}")

        # DLL pangguna jejer .exe kudu bisa dimuat (regresi sqlite3.dll).
        mingw = shutil.which("x86_64-w64-mingw32-gcc")
        if mingw:
            wadhah = oyod / "ffi-dll-pangguna"
            wadhah.mkdir()
            (wadhah / "uji.c").write_text(
                "__declspec(dllexport) int tambah(int a, int b)"
                " { return a + b; }\n"
                "__declspec(dllexport) long long rata10("
                "long long a,long long b,long long c,long long d,"
                "long long e,long long f,long long g,long long h,"
                "long long i,long long j)"
                " { return a+b+c+d+e+f+g+h+i+j+8; }\n"
                "__declspec(dllexport) double ratad("
                "double a,double b,double c,double d,double e,"
                "double f,double g,double h,double i,double j)"
                " { return a+b+c+d+e+f+g+h+i+j+8.0; }\n")
            gawe_dll = subprocess.run(
                [mingw, "-shared", "-o", str(wadhah / "uji.dll"),
                 str(wadhah / "uji.c")], text=True, capture_output=True)
            layang = wadhah / "program.jowo"
            layang.write_text(FFI_DLL_PANGGUNA)
            r = lakokake([str(JOWO), str(layang), "-o", "program",
                          "--backend=asli", "--target", TARGET],
                         wadhah, env_asli)
            mlaku = wine_exe(wadhah / "program.exe", [], wadhah) \
                if r.returncode == 0 else None
            cathet("ffi-dll-pangguna-jejer-exe",
                   gawe_dll.returncode == 0 and r.returncode == 0
                   and mlaku is not None and mlaku.returncode == 0
                   and b"uji.dll ketemu true" in mlaku.stdout
                   and mlaku.stdout.rstrip().endswith(b"42"),
                   f"dll={gawe_dll.stderr[:200]!r} "
                   f"stdout={mlaku.stdout!r} " if mlaku else
                   f"kompile gagal: {r.stderr.decode(errors='replace')[:300]}")
            # Perbaikan A-07 PE: argumen tumpukan luwih saka 4
            # sawise bali pecahan kudu tetep rata lan bener.
            layang = wadhah / "rata.jowo"
            layang.write_text("""
njero "msvcrt.dll":
    fungsi sqrt_c(x: pecahan) -> pecahan simbol "sqrt"
njero "uji.dll":
    fungsi rata(a: utuh, b: utuh, c: utuh, d: utuh, e: utuh, f: utuh, g: utuh, h: utuh, i: utuh, j: utuh) -> utuh simbol "rata10"
    fungsi ratad(a: pecahan, b: pecahan, c: pecahan, d: pecahan, e: pecahan, f: pecahan, g: pecahan, h: pecahan, i: pecahan, j: pecahan) -> pecahan simbol "ratad"
tulis(sqrt_c(144.0))
tulis(rata(1,2,3,4,5,6,7,8,9,10))
tulis(ratad(1.0,2.0,3.0,4.0,5.0,6.0,7.0,8.0,9.0,10.0))
tulis(rata(1,2,3,4,5,6,7,8,9,10))
""")
            r = lakokake([str(JOWO), str(layang), "-o", "rata",
                          "--backend=asli", "--target", TARGET],
                         wadhah, env_asli)
            mlaku = wine_exe(wadhah / "rata.exe", [], wadhah) \
                if r.returncode == 0 else None
            cathet("ffi-rata-sawise-pecahan-pe",
                   mlaku is not None and mlaku.returncode == 0
                   and mlaku.stdout == b"12\n63\n63\n63\n",
                   f"stdout={mlaku.stdout!r} " if mlaku else
                   f"kompile gagal: {r.stderr.decode(errors='replace')[:300]}")
        else:
            print("LEWATI ffi-dll-pangguna-jejer-exe: mingw ora ana")

        # Argumen Unicode + spasi lan lingkungan ora peka aksara gedhe.
        wadhah = oyod / "argumen-unicode"
        wadhah.mkdir()
        layang = wadhah / "program.jowo"
        layang.write_text(
            'nulis cacah_argumen(), argumen(0), argumen(1)\n'
            'nulis lingkungan("jowo_uji_pe")\n')
        r = lakokake([str(JOWO), str(layang), "-o", "program",
                      "--backend=asli", "--target", TARGET], wadhah, env_asli)
        mlaku = wine_exe(wadhah / "program.exe",
                         ["siji loro", "ꦱꦫꦶ"], wadhah,
                         {"JOWO_UJI_PE": "ana"})
        cathet("argumen-unicode-spasi",
               r.returncode == 0 and mlaku.returncode == 0
               and "2 siji loro ꦱꦫꦶ".encode() in mlaku.stdout
               and b"ana" in mlaku.stdout,
               f"stdout={mlaku.stdout!r} stderr={mlaku.stderr[:200]!r}")

        # GUI Win32 subset: jendela, tombol callback klik, timer, tutup.
        wadhah = oyod / "gui"
        wadhah.mkdir()
        layang = wadhah / "program.jowo"
        layang.write_text(GUI)
        r = lakokake([str(JOWO), str(layang), "-o", "program",
                      "--backend=asli", "--target", TARGET], wadhah, env_asli)
        exe = wadhah / "program.exe"
        masalah = priksa_pe(exe, 2) if exe.is_file() else "exe ora ana"
        cathet("pe-gui-subsystem-resource", r.returncode == 0
               and masalah is None, masalah or r.stderr.decode(errors="replace")[:300])
        if shutil.which("xvfb-run"):
            mlaku = lakokake(["xvfb-run", "-a", "wine", str(exe)], wadhah,
                             env_wine(), wektu=60)
            cathet("gui-tombol-callback-timer",
                   mlaku.returncode == 0
                   and b"callback tombol true" in mlaku.stdout
                   and b"rampung" in mlaku.stdout
                   and (wadhah / "klik.txt").read_bytes() == b"tombol diklik\n"
                   if (wadhah / "klik.txt").exists() else False,
                   f"kode={mlaku.returncode} stdout={mlaku.stdout!r}")
        else:
            print("LEWATI gui-tombol-callback-timer: xvfb-run ora ana")

        # Struktur PE konsol + deterministik + -o tanpa .exe.
        wadhah = oyod / "deterministik"
        wadhah.mkdir()
        layang = wadhah / "program.jowo"
        layang.write_text(KASUS[3][1])
        for jeneng in ["siji", "loro"]:
            lakokake([str(JOWO), str(layang), "-o", jeneng,
                      "--backend=asli", "--target", TARGET], wadhah, env_asli)
        cathet("deterministik",
               (wadhah / "siji.exe").read_bytes()
               == (wadhah / "loro.exe").read_bytes())
        masalah = priksa_pe(wadhah / "siji.exe", 3)
        cathet("pe-konsol-wx-aslr-nx", masalah is None, masalah or "")
        objdump = shutil.which("x86_64-w64-mingw32-objdump")
        if objdump:
            x = subprocess.run([objdump, "-x", str(wadhah / "siji.exe")],
                               text=True, capture_output=True).stdout
            cathet("pe-objdump-import-resource",
                   "kernel32.dll" in x and "Resource Directory" in x
                   and "Exception Directory" in x, x[:400])

        # Panolakan cetha tanpa .exe setengah dadi.
        panolakan = [
            ("layanan", "nganggo layanan\nnulis layanan.kripto_sha256(\"halo\")\n"),
            ("webkit", "nganggo webkit\nnulis webkit.jendela(\"u\", \"X\", 300, 200)\n"),
            ("webview2", "nganggo webview2\nnulis webview2.jendela(\"u\", \"X\", 300, 200, \"\")\n"),
            ("ffi-so-ing-windows",
             'njero "libc.so.6":\n    fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"\nnulis abs_c(0 - 1)\n'),
            ("gui-durung-pindah",
             'nganggo gui\ngui.kanvas("utama", "k", 100, 100)\n'),
            ("hansip-bosok",
             "iki d = [1, 2]\niki e = d\ntambah(e, 9)\nnulis dawa(d)\n"),
        ]
        for jeneng, sumber in panolakan:
            wadhah = oyod / f"tolak-{jeneng}"
            wadhah.mkdir()
            layang = wadhah / "program.jowo"
            layang.write_text(sumber)
            r = lakokake([str(JOWO), str(layang), "-o", "program",
                          "--backend=asli", "--target", TARGET],
                         wadhah, env_asli)
            cathet(f"tolak-{jeneng}",
                   r.returncode != 0 and not (wadhah / "program.exe").exists()
                   and not (wadhah / "program").exists(),
                   f"kode={r.returncode} stderr={r.stderr.decode(errors='replace')[:300]}")

        cathet("ora-exec-piranti-njaba",
               not cathetan_jebakan.exists()
               or cathetan_jebakan.read_text() == "",
               cathetan_jebakan.read_text() if cathetan_jebakan.exists() else "")

        # Kompile oleh jowo.exe di Wine tanpa rustc: jowo.exe
        # dibangun kompile silang sumber kompiler Jowo memakai
        # binari bootstrap, lalu prefix tanpa rustc.exe.
        jowo_exe = oyod / "jowo.exe"
        r = subprocess.run([str(JOWO), str(OYOD / "kompiler" / "utama.jowo"),
                            "-o", str(jowo_exe), "--target", TARGET,
                            "--backend=asli"],
                           text=True, capture_output=True, cwd=OYOD,
                           timeout=900)
        cathet("jowo-exe-cross-compile-backend-asli",
               r.returncode == 0 and jowo_exe.is_file(),
               r.stdout + r.stderr[-500:])
        if r.returncode == 0:
            omah = oyod / "folder uji"
            omah.mkdir()
            shutil.copy2(jowo_exe, omah / "jowo.exe")
            shutil.copytree(OYOD / "pustaka", omah / "pustaka")
            (omah / "halo.jowo").write_text(
                'nulis "kompile ing Wine tanpa rustc", 6 * 7\n')
            r = wine_exe(omah / "jowo.exe",
                         ["--backend=asli", "halo.jowo", "-o", "halo"], omah)
            cathet("jowo-exe-kompile-pe-tanpa-rustc",
                   r.returncode == 0 and (omah / "halo.exe").is_file()
                   and not list(PREFIX.rglob("rustc.exe")),
                   r.stdout.decode(errors="replace")
                   + r.stderr.decode(errors="replace")[:300])
            mlaku = wine_exe(omah / "halo.exe", [], omah)
            cathet("halo-exe-asil-wine-mlaku",
                   mlaku.returncode == 0
                   and b"kompile ing Wine tanpa rustc 42" in mlaku.stdout,
                   f"kode={mlaku.returncode} stdout={mlaku.stdout!r}")

    print(f"\nbackend PE: {lulus} lulus, {len(gagal)} gagal")
    if gagal:
        print("gagal:", ", ".join(gagal))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
