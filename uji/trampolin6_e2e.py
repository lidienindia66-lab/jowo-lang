#!/usr/bin/env python3
"""Uji trampolin callback 6 isian + stat utuh Jowo v0.22.0 (slice D).

Kontrak sing diuji:
- __asli_cb_trampolin(6): callback C (a,b,c,d,e,konteks), konteks
  pungkasan. Dispatcher runtime cb_bali_jalan6(konteks,a,b,c,d,e,f)
  kanthi f == konteks; fungsi kadhaptar liwat cb_daftar nampa
  (data,a,b,c,d,e,f); balene diterusake menyang C. Nomer varian
  njero 9, amarga 6..8 wis dienggo COM WebView2. Konteks sing
  dibatalake (cb_batal) bali 0 tanpa nimbali fungsi.
- Varian 5 lawas ora regresi (kalebu offset isian tumpukan
  Windows [rbp+48]).
- web_os_stat_utuh(jalur,nututi) -> (asil,mode,ukuran,mtime_ns,
  inode); Windows inode 0 lan mtime saka ftLastWriteTime.
- Loader layanan/bersama_asli.jowo sawise db_asli sadurunge
  sesi_asli ing kabeh daftar, mung dimuat yen layanan dibutuhake.

Cara: salinan pustaka sauntara ditambahi stub ing
layanan/bersama_asli.jowo sing nimpa lay_kripto_sha256 (mbuktekake
urutan loader: bersama menang saka asli/db) lan nimbali callback
C tenanan ing pustaka C cilik sing dikompile cc/mingw. Target:
Linux x86_64 (mlaku), Windows PE (wine yen ana), aarch64 (qemu
yen ana, panggilan ABI C langsung amarga ora ana loader/GTK
aarch64), lan kompiler gen2 (backend Jowo/mesin.jowo) yen ora
dipateni nganggo JOWO_UJI6_TANPA_GEN2=1.

Lakokake: python3 uji/trampolin6_e2e.py [jalur-jowo]
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")

gagal = []
lulus = 0
lewati = 0


def cathet(jeneng, ok, katrangan=""):
    global lulus
    if ok:
        lulus += 1
        print(f"lulus  {jeneng}")
    else:
        gagal.append(jeneng)
        print(f"GAGAL  {jeneng} {katrangan}")


def cathet_lewati(jeneng, alesan):
    global lewati
    lewati += 1
    print(f"LEWATI {jeneng}: {alesan}")


STUB = r'''
# Stub uji trampolin6 (mung ing salinan pustaka sauntara):
# nimpa lay_kripto_sha256 saka asli.jowo kanggo mbuktekake
# bersama_asli dimuat sawise db_asli lan sadurunge sesi_asli.
# Isian teks: "mode,alamat_panggil,tandha" utawa "stat,nututi,jalur".
fungsi uji6_handler(data: utuh, a: utuh, b: utuh, c: utuh, d: utuh, e: utuh, f: utuh) -> utuh:
    iki tandha_f = 0
    yen f != 0:
        tandha_f = 1000000
    mbalekake data + a * 2 + b * 3 + c * 4 + d * 5 + e * 6 + tandha_f

fungsi uji5_handler(data: utuh, a: utuh, b: utuh, c: utuh, d: utuh) -> utuh:
    mbalekake data + a * 2 + b * 3 + c * 4 + d * 5

fungsi uji6_angka(teks: tulisan, wiwit: utuh) -> (utuh, utuh):
    iki nilai = 0
    iki i = wiwit
    nalika i < dawa(teks) lan aksara(teks, i) >= 48 lan aksara(teks, i) <= 57:
        nilai = nilai * 10 + aksara(teks, i) - 48
        i = i + 1
    mbalekake (nilai, i)

fungsi lay_kripto_sha256(teks: tulisan) -> tulisan:
    yen dawa(teks) > 5 lan potong_tulisan(teks, 0, 5) == "stat,":
        iki nututi = aksara(teks, 5) - 48
        iki jalur = potong_tulisan(teks, 7, dawa(teks))
        iki (asil, mode, ukuran, mtime_ns, inode) = web_os_stat_utuh(jalur, nututi != 0)
        mbalekake utuh_dadi_teks(asil) + "," + utuh_dadi_teks(mode) + "," + utuh_dadi_teks(ukuran) + "," + utuh_dadi_teks(mtime_ns) + "," + utuh_dadi_teks(inode)
    iki (mode, pos) = uji6_angka(teks, 0)
    iki (panggil, pos2) = uji6_angka(teks, pos + 1)
    iki (tandha, pos3) = uji6_angka(teks, pos2 + 1)
    yen mode == 6:
        iki konteks = cb_daftar(__asli_alamat_rt("uji6_handler"), tandha)
        iki asil = __asli_timbali_c(panggil, __asli_cb_trampolin(6), konteks)
        iki batal = cb_batal(konteks)
        iki asil2 = __asli_timbali_c(panggil, __asli_cb_trampolin(6), konteks)
        mbalekake utuh_dadi_teks(asil) + "," + utuh_dadi_teks(asil2) + "," + utuh_dadi_teks(batal)
    yen mode == 5:
        iki konteks5 = cb_daftar(__asli_alamat_rt("uji5_handler"), tandha)
        iki asil5 = __asli_timbali_c(panggil, __asli_cb_trampolin(5), konteks5)
        mbalekake utuh_dadi_teks(asil5)
    yen mode == 7:
        iki konteks7 = cb_daftar(__asli_alamat_rt("uji6_handler"), tandha)
        iki asil7 = __asli_timbali_c(__asli_cb_trampolin(6), 11, 22, 33, 44, 55, konteks7)
        iki batal7 = cb_batal(konteks7)
        iki asil8 = __asli_timbali_c(__asli_cb_trampolin(6), 11, 22, 33, 44, 55, konteks7)
        mbalekake utuh_dadi_teks(asil7) + "," + utuh_dadi_teks(asil8) + "," + utuh_dadi_teks(batal7)
    yen mode == 8:
        iki konteks8 = cb_daftar(__asli_alamat_rt("uji5_handler"), tandha)
        mbalekake utuh_dadi_teks(__asli_timbali_c(__asli_cb_trampolin(5), 11, 22, 33, 44, konteks8))
    mbalekake "mode-ora-dikenal"
'''

SUMBER_C = r"""
typedef long (*cb6)(long,long,long,long,long,void*);
typedef long (*cb5)(long,long,long,long,void*);
long panggil6(cb6 cb, void* ctx){ return cb(11,22,33,44,55,ctx) + 1000; }
long panggil5(cb5 cb, void* ctx){ return cb(11,22,33,44,ctx) + 1000; }
void* panggil6_alamat(void){ return (void*)panggil6; }
void* panggil5_alamat(void){ return (void*)panggil5; }
"""

# data=7, a..e=11,22,33,44,55: 7+22+66+132+220+330 = 777.
ASIL6 = "1001777,1000,1"   # +1000 saka C, +1000000 tandha f; batal -> 1000
ASIL5 = "1447"
ASIL6_LANGSUNG = "1000777,0,1"
ASIL5_LANGSUNG = "447"


def lakokake(prentah, cwd, env=None, wektu=180):
    return subprocess.run(prentah, cwd=cwd, env=env, capture_output=True,
                          text=True, timeout=wektu)


def priksa_loader():
    for dalan in ("kompiler/backend.jowo", "kompiler/cli_dhasar.jowo"):
        teks = (OYOD / dalan).read_text(encoding="utf-8")
        i_db = teks.find("layanan/db_asli.jowo")
        i_bersama = teks.find("layanan/bersama_asli.jowo")
        i_sesi = teks.find("layanan/sesi_asli.jowo")
        cathet(f"loader-urutan-{dalan}",
               0 <= i_db < i_bersama < i_sesi,
               f"db={i_db} bersama={i_bersama} sesi={i_sesi}")


def gawe_pustaka_uji(kerja):
    pustaka = kerja / "pustaka"
    shutil.copytree(OYOD / "pustaka", pustaka)
    bersama = pustaka / "layanan" / "bersama_asli.jowo"
    if bersama.exists():
        with bersama.open("a", encoding="utf-8") as f:
            f.write(STUB)
    else:
        bersama.write_text(STUB, encoding="utf-8")
    return pustaka


def program_teks(so, dalan_stat, dalan_pranala, dalan_hilang):
    return f'''nganggo layanan
njero "{so}":
    fungsi panggil6_alamat() -> utuh simbol "panggil6_alamat"
    fungsi panggil5_alamat() -> utuh simbol "panggil5_alamat"
tulis(layanan.kripto_sha256("6," + dadi_tulisan(panggil6_alamat()) + ",7"))
tulis(layanan.kripto_sha256("5," + dadi_tulisan(panggil5_alamat()) + ",7"))
tulis(layanan.kripto_sha256("stat,1,{dalan_stat}"))
tulis(layanan.kripto_sha256("stat,0,{dalan_pranala}"))
tulis(layanan.kripto_sha256("stat,1,{dalan_hilang}"))
'''


def priksa_weton(jeneng, weton, berkas_stat, windows=False):
    baris = weton.strip().splitlines()
    if len(baris) < 5:
        cathet(jeneng, False, f"weton={weton!r}")
        return
    cathet(f"{jeneng}-trampolin6", baris[0] == ASIL6, baris[0])
    cathet(f"{jeneng}-trampolin5", baris[1] == ASIL5, baris[1])
    st = os.stat(berkas_stat)
    perangan = baris[2].split(",")
    ok = (len(perangan) == 5 and perangan[0] == "0"
          and int(perangan[2]) == st.st_size)
    if windows:
        # inode 0 jujur; mtime granularitas 100ns saka FILETIME.
        ok = ok and perangan[4] == "0" and abs(
            int(perangan[3]) - st.st_mtime_ns) < 1000
    else:
        ok = ok and int(perangan[1]) == st.st_mode and \
            int(perangan[3]) == st.st_mtime_ns and \
            int(perangan[4]) == st.st_ino
    cathet(f"{jeneng}-stat-utuh", ok, baris[2])
    cathet(f"{jeneng}-stat-hilang", baris[4] == "-2,0,0,0,0", baris[4])


def main():
    if not JOWO.exists():
        print(f"GAGAL binari jowo ora ana: {JOWO}")
        return 1
    priksa_loader()
    with tempfile.TemporaryDirectory(prefix="jowo-trampolin6-") as tmp:
        kerja = Path(tmp)
        pustaka = gawe_pustaka_uji(kerja)
        env = dict(os.environ, JOWO_PUSTAKA=str(pustaka))
        berkas_stat = kerja / "berkas-stat.txt"
        berkas_stat.write_text("isi berkas kanggo stat utuh\n", encoding="utf-8")
        pranala = kerja / "pranala-stat.txt"
        try:
            pranala.symlink_to(berkas_stat.name)
        except OSError:
            pranala = berkas_stat

        # --- Linux x86_64: callback C tenanan liwat .so ---
        cc = shutil.which("cc") or shutil.which("gcc")
        if cc:
            (kerja / "panggil.c").write_text(SUMBER_C, encoding="utf-8")
            asil_cc = lakokake([cc, "-shared", "-fPIC", "-o",
                                str(kerja / "libuji6.so"),
                                str(kerja / "panggil.c")], kerja)
            cathet("cc-libuji6", asil_cc.returncode == 0, asil_cc.stderr[:200])
            prog = kerja / "program.jowo"
            prog.write_text(program_teks(
                "libuji6.so", berkas_stat, pranala,
                kerja / "ora-ana-berkas-iki"), encoding="utf-8")
            kompile = lakokake([str(JOWO), "--backend=asli", str(prog),
                                "-o", str(kerja / "program")], kerja, env=env)
            cathet("kompile-linux", kompile.returncode == 0,
                   kompile.stderr[:300])
            if kompile.returncode == 0:
                env_run = dict(os.environ, LD_LIBRARY_PATH=str(kerja))
                asil = lakokake([str(kerja / "program")], kerja, env=env_run)
                cathet("mlaku-linux", asil.returncode == 0, asil.stderr[:200])
                priksa_weton("linux", asil.stdout, berkas_stat)
                lst = os.lstat(pranala)
                baris = asil.stdout.strip().splitlines()
                if len(baris) >= 4 and pranala != berkas_stat:
                    p = baris[3].split(",")
                    cathet("linux-stat-pranala-ora-nututi",
                           len(p) == 5 and int(p[1]) == lst.st_mode
                           and int(p[4]) == lst.st_ino, baris[3])
        else:
            cathet_lewati("linux-callback-c", "cc/gcc ora ana")

        # --- Loader: tanpa layanan bersama ora dibutuhake ---
        pustaka_tanpa = kerja / "pustaka-tanpa"
        shutil.copytree(pustaka, pustaka_tanpa)
        (pustaka_tanpa / "layanan" / "bersama_asli.jowo").unlink()
        env_tanpa = dict(os.environ, JOWO_PUSTAKA=str(pustaka_tanpa))
        halo = kerja / "halo.jowo"
        halo.write_text('tulis("halo")\n', encoding="utf-8")
        asil = lakokake([str(JOWO), "--backend=asli", str(halo),
                         "-o", str(kerja / "halo")], kerja, env=env_tanpa)
        cathet("loader-tanpa-layanan", asil.returncode == 0,
               asil.stderr[:200])
        halo_lay = kerja / "halo_lay.jowo"
        halo_lay.write_text('nganggo layanan\ntulis("halo")\n',
                            encoding="utf-8")
        asil = lakokake([str(JOWO), "--backend=asli", str(halo_lay),
                         "-o", str(kerja / "halo_lay")], kerja, env=env_tanpa)
        cathet("loader-layanan-bersama-hilang-galat-cetha",
               asil.returncode != 0
               and "bersama_asli.jowo" in asil.stderr, asil.stderr[:200])

        # --- Windows PE: mingw DLL + wine ---
        mingw = shutil.which("x86_64-w64-mingw32-gcc")
        wine = shutil.which("wine")
        if mingw and wine:
            (kerja / "panggil.c").write_text(SUMBER_C, encoding="utf-8")
            asil_cc = lakokake([mingw, "-shared", "-o",
                                str(kerja / "libuji6.dll"),
                                str(kerja / "panggil.c")], kerja)
            cathet("mingw-libuji6", asil_cc.returncode == 0,
                   asil_cc.stderr[:200])
            dalan_win = "Z:" + str(berkas_stat).replace("/", "\\\\")
            prog_win = kerja / "program_win.jowo"
            prog_win.write_text(program_teks(
                "libuji6.dll", dalan_win, dalan_win,
                "Z:\\\\ora-ana-berkas-iki"), encoding="utf-8")
            kompile = lakokake(
                [str(JOWO), "--backend=asli", "--target",
                 "x86_64-pc-windows-gnu", str(prog_win),
                 "-o", str(kerja / "program.exe")], kerja, env=env)
            cathet("kompile-windows", kompile.returncode == 0,
                   kompile.stderr[:300])
            if kompile.returncode == 0:
                # Prefix ajeg kaya backend_pe_e2e: prefix anyar
                # saben mlaku ndadekake wine free(): invalid pointer.
                prefix = Path(os.environ.get(
                    "JOWO_PE_WINEPREFIX",
                    Path.home() / ".cache" / "jowo-pe-uji" / "wineprefix"))
                env_wine = dict(os.environ, WINEPREFIX=str(prefix),
                                WINEDEBUG="-all")
                # TMPDIR tanpa "/" pungkasan ngrusak wine
                # (free(): invalid pointer).
                env_wine.pop("TMPDIR", None)
                asil = lakokake([wine, "program.exe"], kerja,
                                env=env_wine, wektu=300)
                cathet("mlaku-windows-wine", asil.returncode == 0,
                       asil.stderr[:200])
                priksa_weton("windows", asil.stdout, berkas_stat,
                             windows=True)
        else:
            cathet_lewati("windows-wine", "mingw/wine ora ana")

        # --- aarch64: qemu, panggilan ABI C langsung ---
        qemu = shutil.which("qemu-aarch64")
        prog_arm = kerja / "program_arm.jowo"
        prog_arm.write_text(
            'nganggo layanan\n'
            'tulis(layanan.kripto_sha256("7,0,7"))\n'
            'tulis(layanan.kripto_sha256("8,0,7"))\n', encoding="utf-8")
        kompile = lakokake(
            [str(JOWO), "--backend=asli", "--target",
             "aarch64-unknown-linux-gnu", str(prog_arm),
             "-o", str(kerja / "program_arm")], kerja, env=env)
        cathet("kompile-aarch64", kompile.returncode == 0,
               kompile.stderr[:300])
        if kompile.returncode == 0 and qemu:
            asil = lakokake([qemu, str(kerja / "program_arm")], kerja)
            baris = asil.stdout.strip().splitlines()
            cathet("aarch64-qemu-trampolin6",
                   asil.returncode == 0 and baris[:1] == [ASIL6_LANGSUNG],
                   asil.stdout + asil.stderr[:200])
            cathet("aarch64-qemu-trampolin5",
                   baris[1:2] == [ASIL5_LANGSUNG], asil.stdout)
        elif kompile.returncode == 0:
            cathet_lewati("aarch64-qemu", "qemu-aarch64 ora ana")

        # --- Backend Jowo (mesin.jowo): gen2 kompile program uji ---
        if os.environ.get("JOWO_UJI6_TANPA_GEN2") == "1":
            cathet_lewati("gen2-backend-jowo", "JOWO_UJI6_TANPA_GEN2=1")
        elif cc:
            gen2 = kerja / "gen2"
            kompile = lakokake(
                [str(JOWO), "--backend=asli",
                 str(OYOD / "kompiler" / "utama.jowo"),
                 "-o", str(gen2)], kerja, env=env, wektu=600)
            cathet("gen2-kompile-kompiler", kompile.returncode == 0,
                   kompile.stderr[:300])
            if kompile.returncode == 0:
                kompile2 = lakokake(
                    [str(gen2), "kompile", str(kerja / "program.jowo"),
                     "-o", str(kerja / "program_gen2")],
                    kerja, env=env, wektu=300)
                cathet("gen2-kompile-program", kompile2.returncode == 0,
                       kompile2.stderr[:300])
                if kompile2.returncode == 0:
                    env_run = dict(os.environ, LD_LIBRARY_PATH=str(kerja))
                    asil = lakokake([str(kerja / "program_gen2")], kerja,
                                    env=env_run)
                    cathet("gen2-mlaku", asil.returncode == 0,
                           asil.stderr[:200])
                    priksa_weton("gen2", asil.stdout, berkas_stat)
    print(f"trampolin6: {lulus}/{lulus + len(gagal)} lulus"
          + (f", {lewati} lewati" if lewati else ""))
    if gagal:
        print("gagal:", ", ".join(gagal))
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
