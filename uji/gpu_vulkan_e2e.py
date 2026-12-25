#!/usr/bin/env python3
"""Regresi modul gpu Vulkan v0.46.0.

Memeriksa: Hansip contoh GPU lolos, kompile amd64 berhasil,
--priksa mencetak versi Vulkan, dan tanpa driver Vulkan contoh
berhenti dengan galat Jawa yang jelas (bukan hilang diam-diam).
Gambar kubus sungguhan butuh driver Vulkan; di mesin tanpa
driver bagian itu dilewati berlabel, bukan diklaim lulus.
"""
import os
import pathlib
import subprocess
import sys
import tempfile

OYOD = pathlib.Path(__file__).resolve().parent.parent
JOWO = os.environ.get("JOWO_BIN", "jowo")


def jalan(*argumen, lingkungan=None):
    env = dict(os.environ)
    env["JOWO_PUSTAKA"] = str(OYOD / "pustaka")
    env["JOWO_TANPA_CACHE"] = "1"
    if lingkungan:
        env.update(lingkungan)
    return subprocess.run(
        [JOWO, *argumen], capture_output=True, text=True, env=env, timeout=300
    )


def main():
    lulus = 0
    gagal = []

    def priksa(jeneng, kahanan, katrangan=""):
        nonlocal lulus
        if kahanan:
            lulus += 1
            print(f"LULUS {jeneng}")
        else:
            gagal.append(jeneng)
            print(f"GAGAL {jeneng} {katrangan}")

    contoh = OYOD / "contoh-gpu" / "inti.jowo"
    asil = jalan("hansip", str(contoh))
    priksa("hansip-contoh-gpu", asil.returncode == 0, asil.stderr)

    with tempfile.TemporaryDirectory() as tmp:
        binari = str(pathlib.Path(tmp) / "kubus")
        asil = jalan(str(contoh), "-o", binari)
        priksa("kompile-amd64", asil.returncode == 0, asil.stderr)
        if asil.returncode == 0:
            priksa_asil = subprocess.run(
                [binari, "--priksa"], capture_output=True, text=True, timeout=60
            )
            priksa(
                "priksa-versi-vulkan",
                priksa_asil.returncode == 0
                and priksa_asil.stdout.startswith("Vulkan: "),
                priksa_asil.stdout + priksa_asil.stderr,
            )
            # Tanpa ICD Vulkan dan tanpa layar, galatnya harus jelas.
            env = dict(os.environ)
            env["VK_ICD_FILENAMES"] = "/tidak-ada/icd.json"
            env.pop("DISPLAY", None)
            tanpa = subprocess.run(
                [binari], capture_output=True, text=True, env=env, timeout=60
            )
            priksa(
                "tanpa-driver-galat-jelas",
                tanpa.returncode != 0 and "Galat:" in tanpa.stderr,
                tanpa.stdout + tanpa.stderr,
            )

    print(f"gpu_vulkan: {lulus} lulus, {len(gagal)} gagal")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
