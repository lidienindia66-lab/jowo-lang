#!/usr/bin/env python3
"""Regresi SIGBUS editor aarch64 v0.15.0 (patch v0.15.1)
dan trap tumpukan IDE aarch64/proot v0.35.0 (v0.36.0).

Akar v0.35.0: ms_wates_bali_arm memulihkan x26 dari
pasangan tersimpan x25,x26 (nilai pemanggil C), bukan ke
batas tumpukan lama di x25 seperti ms_wates_bali_x86
memulihkan rbx. Callback GTK/WebKit pertama kembali,
callback kedua masuk dispatcher Jowo dengan x26 berisi
nilai C; prolog membandingkan sp < x26 dan trap
"panggilan fungsi jero banget" keluar 101, jendela
muncul sebentar, mode HTML dan native, config kosong.
Perbaikan: str x25 ke jembar 33, mov x26,x25, lalu
ldp x25,x9 membuang pasangan tersimpan.

Akar: epilog trampolin callback varian aarch64 mendorong 5 isian
internal x 16 byte, tetapi encoding `add sp,sp,#80` salah menjadi
#20 (imm12 bit 21..10 tidak digeser), di kompiler/mesin.jowo. Callback GTK pertama (row-expanded
wit berkas editor) merusak rangka tumpukan -> SIGBUS sebelum
jendela tampil.

Uji: (1) encoding benar ada dan yang salah tidak ada di
mesin Jowo; (2) program gui.wit_berkas minimal dikompile ke aarch64
dan dijalankan qemu+Xvfb bila tersedia (akar berisi berkas:
sebelum perbaikan segfault, akar kosong lulus). Bila qemu/Xvfb
atau loader aarch64 (PT_INTERP, mis. /lib/ld-linux-aarch64.so.1)
di host/sysroot tidak ada, bagian qemu LEWATI berlabel — itu
lingkungan yang belum siap, bukan regresi; encoding tetap gerbang.

Jalankan: python3 uji/aarch64_trampolin_e2e.py [jalur-jowo]
Env: JOWO_QEMU, JOWO_SYSROOT untuk qemu/sysroot GTK aarch64.
"""
import os
import shutil
import struct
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


def ringkesan():
    print(f"aarch64-trampolin: {lulus}/{lulus + len(gagal)} lulus"
          + (f", {lewati} lewati" if lewati else ""))


def interp_elf(dalan):
    """PT_INTERP binari ELF64 (loader dinamis), atau None bila statis/
    tidak terbaca. Untuk memutuskan qemu bisa menjalankan atau tidak:
    tanpa loader aarch64 di host/sysroot, qemu pasti gagal karena
    lingkungan, bukan karena regresi trampolin."""
    try:
        data = Path(dalan).read_bytes()
    except OSError:
        return None
    if len(data) < 64 or data[:4] != b"\x7fELF" or data[4] != 2:
        return None
    endian = "<" if data[5] == 1 else ">"
    phoff = struct.unpack_from(endian + "Q", data, 32)[0]
    phentsize, phnum = struct.unpack_from(endian + "HH", data, 54)
    for i in range(phnum):
        wiwit = phoff + i * phentsize
        if phentsize < 56 or wiwit + 56 > len(data):
            break
        jinising = struct.unpack_from(endian + "I", data, wiwit)[0]
        if jinising != 3:   # PT_INTERP
            continue
        offset, _, _, filesz = struct.unpack_from(
            endian + "QQQQ", data, wiwit + 8)
        return data[offset:offset + filesz].split(b"\0")[0].decode(
            errors="replace")
    return None


def main():
    mesin = (OYOD / "kompiler" / "mesin.jowo").read_text()
    # 2432779263 = 0x910143ff add sp,sp,#80; 2432717823 = #20 salah.
    cathet("encoding-mesin-jowo",
           "2432779263" in mesin and "ms_i(&owah e, 2432717823)" not in mesin)
    # 2853766138 = 0xaa1903fa mov x26,x25 (x26 kembali ke
    # batas lama); 2831230969 = 0xa8c127f9 ldp x25,x9,[sp],16
    # (pasangan tersimpan dibuang tanpa menimpa x26).
    # Encoding lama ldp x25,x26 di ms_wates_bali_arm
    # (2831248377) hanya boleh tersisa di GantiTumpukan.
    bali_arm = mesin.split("fungsi ms_wates_bali_arm", 1)[1] \
        .split("\nfungsi ", 1)[0]
    cathet("encoding-wates-bali-arm-x26",
           "2853766138" in bali_arm and "2831230969" in bali_arm
           and "2831248377" not in bali_arm)
    # Regresi Pemutar MP3 Jowo aarch64/HP 25 Des 2026:
    # ms_wates_callback_arm hanya mengisi x26 pada jalur
    # sp di luar jendela konteks; jalur di dalam jendela
    # melompat melewatinya, jadi x26 berisi nilai rangka C
    # pemanggil (GTK) dan prolog fungsi pertama trap keluar
    # 101 bila nilai itu di atas sp. Perbaikan: mov x26,x25
    # (2853766138) selalu, sebelum cmp sp terhadap jendela
    # (3943367007 = cmp x10,x11), persis x86 selalu memuat
    # rbx dari wadah 33. Dibuktikan qemu-aarch64 dengan
    # pustaka C yang memegang x26=-1 saat memanggil
    # callback: sebelum perbaikan keluar 101 dengan pesan
    # yang sama seperti di HP, sesudahnya callback jalan.
    callback_arm = mesin.split("fungsi ms_wates_callback_arm", 1)[1] \
        .split("\nfungsi ", 1)[0]
    cathet("encoding-wates-callback-arm-x26",
           "2853766138" in callback_arm
           and callback_arm.index("2853766138")
           < callback_arm.index("3943367007"))

    if not JOWO.exists():
        cathet_lewati("kompile/qemu", f"jowo ora ana ing {JOWO}")
        ringkesan()
        return 1 if gagal else 0

    kerja = Path(tempfile.mkdtemp(prefix="jowo-trampolin-"))
    oyod_wit = kerja / "oyod"
    oyod_wit.mkdir()
    (oyod_wit / "berkas.txt").write_text("halo\n")
    sumber = kerja / "wit.jowo"
    sumber.write_text(f'''nganggo gui
gui.gaya("peteng")
gui.jendela("utama", "Uji", 640, 420)
gui.gulung("utama", "gulung_wit")
iki ok = gui.wit_berkas("gulung_wit", "wit", "{oyod_wit}")
nulis "wit rampung"
nulis ok
''')
    binari = kerja / "wit-aarch64"
    # CLI Jowo bootstrap: `jowo kompile`, cadangan berkas -o --backend=asli.
    asil = subprocess.run(
        [str(JOWO), "kompile", str(sumber), "-o", str(binari),
         "--target", "linux-aarch64"],
        capture_output=True, text=True, timeout=300, cwd=OYOD)
    if asil.returncode != 0:
        asil = subprocess.run(
            [str(JOWO), str(sumber), "-o", str(binari),
             "--backend=asli", "--target", "aarch64-unknown-linux-gnu"],
            capture_output=True, text=True, timeout=300, cwd=OYOD)
    cathet("kompile-wit-aarch64", asil.returncode == 0 and binari.exists(),
           asil.stdout + asil.stderr)
    if asil.returncode != 0:
        ringkesan()
        return 1

    qemu = os.environ.get("JOWO_QEMU") or shutil.which("qemu-aarch64") \
        or shutil.which("qemu-aarch64-static")
    if qemu and not (Path(qemu).is_file() or shutil.which(qemu)):
        qemu = None
    sysroot = os.environ.get("JOWO_SYSROOT", "")
    xvfb = shutil.which("xvfb-run")
    if not qemu or not xvfb:
        cathet_lewati("wit-aarch64-qemu",
                      "qemu-aarch64/xvfb-run ora ana ing lingkungan iki")
    else:
        # Binari wit dinamis (GTK): qemu butuh loader aarch64
        # (PT_INTERP) di host atau sysroot. Bila absen, itu lingkungan
        # yang belum siap — LEWATI jelas, bukan GAGAL; encoding di
        # atas tetap jadi gerbang regresi SIGBUS.
        interp = interp_elf(binari)
        oyod_sysroot = [sysroot] if sysroot else \
            ["", "/usr/aarch64-linux-gnu", "/usr/aarch64-linux-musl"]
        ketemu = None
        if interp:
            for oyod in oyod_sysroot:
                if (Path(oyod) / interp.lstrip("/")).is_file():
                    ketemu = oyod
                    break
        if interp and ketemu is None:
            cathet_lewati(
                "wit-aarch64-qemu",
                f"loader aarch64 {interp} ora ana"
                + (f" ing sysroot {sysroot}" if sysroot else
                   " ing host/sysroot gawan")
                + "; setel JOWO_SYSROOT menyang sysroot aarch64 (GTK) "
                  "kanggo nglakokake")
        else:
            cmd = [xvfb, "-a", qemu]
            if ketemu:
                cmd += ["-L", ketemu]
            cmd.append(str(binari))
            try:
                mlaku = subprocess.run(cmd, capture_output=True, text=True,
                                       timeout=60, cwd=kerja)
                weton = mlaku.stdout + mlaku.stderr
                if "error while loading shared libraries" in weton or \
                        ("Could not open" in weton and "ld-" in weton):
                    # Loader ada tapi pustaka aarch64 (GTK) absen di
                    # sysroot: lingkungan, bukan regresi trampolin
                    # (SIGBUS berbunyi lain dan tetap GAGAL di bawah).
                    cathet_lewati(
                        "wit-aarch64-qemu",
                        "pustaka aarch64 ora ana ing sysroot: "
                        + weton.strip()[:200])
                else:
                    cathet("wit-aarch64-qemu",
                           mlaku.returncode == 0
                           and "wit rampung" in mlaku.stdout,
                           f"kode={mlaku.returncode} metu={mlaku.stdout!r} "
                           f"galat={mlaku.stderr!r}")
            except subprocess.TimeoutExpired:
                cathet("wit-aarch64-qemu", False, "timeout")

    ringkesan()
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
