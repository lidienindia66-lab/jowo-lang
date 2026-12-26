#!/usr/bin/env python3
# Regresi v0.46.2: ELF statis PIE (ET_DYN tanpa interpreter,
# stub relokasi mandiri, PT_DYNAMIC/RELRO) dan PE CFG
# (GUARD_CF, load config, tabel target sah urut, slot priksa).
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN", ROOT / "jowo"))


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

    with tempfile.TemporaryDirectory(prefix="jowo-pie-cfg-") as tmp:
        oyod = Path(tmp)
        halo = oyod / "halo.jowo"
        halo.write_text('nulis "halo", 42\n')
        env = dict(os.environ, JOWO_TANPA_CACHE="1")
        for target, jeneng in [
                ("x86_64-unknown-linux-gnu", "halo-x86_64"),
                ("aarch64-unknown-linux-gnu", "halo-aarch64")]:
            metu = oyod / jeneng
            r = subprocess.run(
                [str(JOWO), "bangun", str(halo), "--target", target,
                 "-o", str(metu)],
                capture_output=True, text=True, timeout=300, env=env)
            cek(f"kompile {target}", r.returncode == 0,
                (r.stdout + r.stderr).strip()[:200])
            if r.returncode != 0:
                continue
            d = metu.read_bytes()
            etype = struct.unpack_from("<H", d, 16)[0]
            cek(f"{jeneng} ET_DYN PIE", etype == 3, f"e_type={etype}")
            phnum = struct.unpack_from("<H", d, 56)[0]
            jinis_ph = []
            for i in range(phnum):
                o = 64 + i * 56
                jinis_ph.append(struct.unpack_from("<I", d, o)[0])
            cek(f"{jeneng} tanpa PT_INTERP", 3 not in jinis_ph)
            cek(f"{jeneng} ana PT_DYNAMIC", 2 in jinis_ph)
            cek(f"{jeneng} ana PT_GNU_RELRO", 1685382482 in jinis_ph)
            cek(f"{jeneng} ana PT_GNU_STACK", 1685382481 in jinis_ph)
        r = subprocess.run([str(oyod / "halo-x86_64")],
                           capture_output=True, text=True, timeout=60)
        cek("halo PIE x86_64 jalan 42",
            r.returncode == 0 and "42" in r.stdout, r.stdout.strip())
        qemu = shutil.which("qemu-aarch64")
        if qemu:
            r = subprocess.run([qemu, str(oyod / "halo-aarch64")],
                               capture_output=True, text=True, timeout=120)
            cek("qemu halo PIE aarch64 jalan 42",
                r.returncode == 0 and "42" in r.stdout,
                f"kode={r.returncode} {r.stdout.strip()}")
        else:
            print("LEWAT qemu-aarch64 tidak tersedia")
        # Regresi stub relokasi: penunjuk deskriptor rodata
        # kudu utuh sawise akeh relokasi (tampilan asil) lan
        # tugas async anak + wadah umom kudu jalan ing PIE.
        # Bug stub lawas mlumpat menyang tengah imm32 lan
        # ngrusak bita ngisor penunjuk saben puteran.
        relok = oyod / "relok.jowo"
        relok.write_text(
            "wadah umom cacah: atom_utuh = gawe_atom(0)\n"
            "bebarengan fungsi tambah_async(n: utuh) -> utuh:\n"
            "    ngenteni turu_milidhetik(1)\n"
            "    mbalekake tambah_atom(cacah, n)\n"
            "bebarengan fungsi utama_async() -> tulisan:\n"
            "    iki a = wiwit_gaweyan(tambah_async(10))\n"
            "    iki va = ngenteni a\n"
            "    mbalekake dadi_tulisan(va)\n"
            "iki vb: asil<utuh, tulisan> = Kliru(\"gagal\")\n"
            "nulis dadi_tulisan(vb)\n"
            "nulis lakokake_bebarengan(utama_async())\n")
        for target, jeneng, pelari in [
                ("x86_64-unknown-linux-gnu", "relok-x86_64", []),
                ("aarch64-unknown-linux-gnu", "relok-aarch64",
                 [qemu] if qemu else None)]:
            if pelari is None:
                print("LEWAT relok aarch64 qemu tidak tersedia")
                continue
            metu = oyod / jeneng
            r = subprocess.run(
                [str(JOWO), "bangun", str(relok), "--target", target,
                 "-o", str(metu)],
                capture_output=True, text=True, timeout=300, env=env)
            cek(f"kompile relok {target}", r.returncode == 0,
                (r.stdout + r.stderr).strip()[:200])
            if r.returncode != 0:
                continue
            r = subprocess.run(pelari + [str(metu)], capture_output=True,
                               text=True, timeout=120)
            cek(f"relok PIE {jeneng} asil+async utuh",
                r.returncode == 0 and 'Err("gagal")' in r.stdout
                and "Ok(10)" in r.stdout,
                f"kode={r.returncode} {r.stdout.strip()[:120]}")
        # PE CFG
        metu = oyod / "halo.exe"
        r = subprocess.run(
            [str(JOWO), "bangun", str(halo), "--target",
             "x86_64-pc-windows-gnu", "-o", str(metu)],
            capture_output=True, text=True, timeout=300, env=env)
        cek("kompile windows", r.returncode == 0,
            (r.stdout + r.stderr).strip()[:200])
        if r.returncode == 0:
            d = metu.read_bytes()
            pe = struct.unpack_from("<I", d, 60)[0]
            coff, opt = pe + 4, pe + 24
            dllchar = struct.unpack_from("<H", d, opt + 70)[0]
            cek("PE GUARD_CF", dllchar & 0x4000 != 0, hex(dllchar))
            cek("PE DYNAMIC_BASE+NX",
                dllchar & 0x40 != 0 and dllchar & 0x100 != 0, hex(dllchar))
            nsec = struct.unpack_from("<H", d, coff + 2)[0]
            secs = []
            for i in range(nsec):
                o = opt + 240 + i * 40
                vs, rva, rs, ro = struct.unpack_from("<IIII", d, o + 8)
                secs.append((rva, vs, ro, rs))

            def off(rva):
                for rv, vs, ro, rs in secs:
                    if rv <= rva < rv + max(vs, rs):
                        return ro + (rva - rv)
                return None

            lc_rva, lc_sz = struct.unpack_from("<II", d, opt + 112 + 80)
            cek("PE load config ana", lc_rva != 0 and lc_sz >= 200,
                f"rva={lc_rva:#x} ukuran={lc_sz}")
            o = off(lc_rva)
            cek("load config Size", struct.unpack_from("<I", d, o)[0] >= 200)
            basis = struct.unpack_from("<Q", d, opt + 24)[0]
            cek_p = struct.unpack_from("<Q", d, o + 112)[0]
            tabel = struct.unpack_from("<Q", d, o + 128)[0]
            cacah = struct.unpack_from("<Q", d, o + 136)[0]
            flags = struct.unpack_from("<I", d, o + 144)[0]
            cek("GuardCFCheckFunctionPointer ing .data",
                basis < cek_p < basis + 0x100000, hex(cek_p))
            cek("GuardFlags instrumented+tabel", flags & 0x500 == 0x500,
                hex(flags))
            cek("GuardCFFunctionCount > 0", cacah > 0, str(cacah))
            to = off(tabel - basis)
            entri = [struct.unpack_from("<I", d, to + i * 4)[0]
                     for i in range(cacah)]
            cek("tabel target urut munggah", entri == sorted(entri))
            entry = struct.unpack_from("<I", d, opt + 16)[0]
            cek("entry ana ing tabel target", entry in entri, hex(entry))
            wine = shutil.which("wine")
            if wine:
                r = subprocess.run([wine, str(metu)], capture_output=True,
                                   text=True, timeout=120)
                cek("wine halo CFG jalan 42",
                    r.returncode == 0 and "42" in r.stdout,
                    f"kode={r.returncode} {r.stdout.strip()[:100]}")
            else:
                print("LEWAT wine tidak tersedia")
    print(f"pie_cfg_0462: {lulus} lulus, {gagal} gagal")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
