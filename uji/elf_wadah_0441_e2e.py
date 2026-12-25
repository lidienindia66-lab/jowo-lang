#!/usr/bin/env python3
# Regresi v0.44.1: segmen wadah ELF tidak boleh filesz=0.
# Di v0.44.0 wadah ditulis sebagai BSS filesz=0 dengan
# p_offset persis akhir berkas; semua binari aarch64 kena
# Bus error saat startup di proot HP (jowo --version dan
# editor mati sebelum keluaran apa pun), walau qemu dan
# Linux biasa lulus. Bentuk yang terbukti di HP adalah
# v0.43.0: wadah nol ditulis di berkas, filesz=memsz.
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN", ROOT / "jowo"))


def priksa_elf(nama, dalan, cek):
    data = Path(dalan).read_bytes()
    cek(nama + " sirah ELF", data[:4] == b"\x7fELF" and data[4] == 2)
    phoff = struct.unpack_from("<Q", data, 32)[0]
    phentsize = struct.unpack_from("<H", data, 54)[0]
    phnum = struct.unpack_from("<H", data, 56)[0]
    ana_wadah = False
    for i in range(phnum):
        o = phoff + i * phentsize
        p_type, p_flags = struct.unpack_from("<II", data, o)
        p_offset, p_vaddr, _p_paddr, p_filesz, p_memsz, p_align = (
            struct.unpack_from("<QQQQQQ", data, o + 8))
        if p_type != 1:  # PT_LOAD
            continue
        cek(f"{nama} LOAD{i} filesz<=memsz", p_filesz <= p_memsz,
            f"filesz={p_filesz} memsz={p_memsz}")
        cek(f"{nama} LOAD{i} bukan BSS filesz=0 di akhir berkas",
            not (p_filesz == 0 and p_memsz > 0),
            f"offset={p_offset:#x} ukuran berkas={len(data):#x}")
        cek(f"{nama} LOAD{i} isi di dalam berkas",
            p_offset + p_filesz <= len(data))
        if p_align > 1:
            cek(f"{nama} LOAD{i} vaddr/offset kongruen modulo align",
                p_vaddr % p_align == p_offset % p_align)
        if p_flags & 2 and p_memsz > 0:  # RW: wadah
            ana_wadah = True
            cek(f"{nama} LOAD{i} wadah RW filesz=memsz",
                p_filesz == p_memsz,
                f"filesz={p_filesz} memsz={p_memsz}")
    cek(nama + " ana segmen wadah RW", ana_wadah)


def main():
    lulus = gagal = 0

    def cek(nama, ok, rincian=""):
        nonlocal lulus, gagal
        if ok:
            lulus += 1
            print("LULUS", nama, rincian)
        else:
            gagal += 1
            print("GAGAL", nama, rincian)

    with tempfile.TemporaryDirectory(prefix="jowo-elf-wadah-") as tmp:
        oyod = Path(tmp)
        halo = oyod / "halo.jowo"
        halo.write_text('nulis "halo", 42\n')
        for target, jeneng in [
                ("aarch64-unknown-linux-gnu", "halo-aarch64"),
                ("x86_64-unknown-linux-gnu", "halo-x86_64")]:
            metu = oyod / jeneng
            r = subprocess.run(
                [str(JOWO), "bangun", str(halo), "--target", target,
                 "-o", str(metu)],
                capture_output=True, text=True, timeout=300)
            cek(f"kompile {target}", r.returncode == 0,
                (r.stdout + r.stderr).strip()[:200])
            if r.returncode == 0:
                priksa_elf(jeneng, metu, cek)
        qemu = shutil.which("qemu-aarch64")
        if qemu and (oyod / "halo-aarch64").exists():
            r = subprocess.run([qemu, str(oyod / "halo-aarch64")],
                               capture_output=True, text=True, timeout=120)
            cek("qemu halo aarch64 jalan 42",
                r.returncode == 0 and "42" in r.stdout,
                f"kode={r.returncode} {r.stdout.strip()}")
        else:
            print("LEWAT qemu-aarch64 tidak tersedia (bukan bukti HP)")
        # Binari tambahan (mis. editor/jowo aarch64 hasil
        # bootstrap) bisa diperiksa lewat argumen.
        for arg in sys.argv[1:]:
            priksa_elf(Path(arg).name, arg, cek)
    print(f"elf_wadah_0441: {lulus} lulus, {gagal} gagal")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
