#!/usr/bin/env python3
# Regresi v0.44.0: binari hasil kompile lebih besar dari
# 8 MiB harus tetap bisa masuk cache kompile. Sebelumnya
# binari_kanggo membaca seluruh binari dengan waca_bita yang
# menolak berkas >8.388.608 byte, sehingga Laras
# migrasi/seed/mlaku gagal di HP untuk aplikasi besar.
# Hash cache sekarang streaming per potongan.
import hashlib
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN", ROOT / "jowo"))


def main():
    lulus = 0
    gagal = 0

    def cek(nama, ok, rincian=""):
        nonlocal lulus, gagal
        if ok:
            lulus += 1
            print("LULUS", nama, rincian)
        else:
            gagal += 1
            print("GAGAL", nama, rincian)

    with tempfile.TemporaryDirectory(prefix="jowo-cache-gedhe-") as tmp:
        oyod = Path(tmp)
        proyek = oyod / "proyek"
        proyek.mkdir()
        # 40 modul, tiap modul literal unik sekitar 300 KiB,
        # sehingga binari hasil kompile melewati 8 MiB tetapi
        # tiap berkas sumber tetap di bawah batas 8 MiB.
        impor = []
        panggilan = []
        for i in range(40):
            potongan = []
            for j in range(30):
                potongan.append('"' + f"modul-{i:02d}-{j:02d}-" + "x" * 10000 + '"')
            gabung = " + ".join(potongan)
            (proyek / f"modul{i:02d}.jowo").write_text(
                f"fungsi isi{i}() -> tulisan:\n    mbalekake {gabung}\n"
            )
            impor.append(f'nganggo "modul{i:02d}.jowo" dadi m{i}')
            panggilan.append(f"    gunggung = gunggung + dawa(m{i}.isi{i}())")
        utama = "\n".join(impor) + "\nfungsi utama():\n    iki gunggung = 0\n" + "\n".join(panggilan) + '\n    nulis "gunggung", gunggung\nutama()\n'
        (proyek / "utama.jowo").write_text(utama)

        env = dict(os.environ, HOME=str(oyod / "omah"))
        (oyod / "omah").mkdir()
        env.pop("JOWO_TANPA_CACHE", None)

        def jalan():
            return subprocess.run(
                [str(JOWO), str(proyek / "utama.jowo")],
                capture_output=True, text=True, env=env, timeout=600,
            )

        r1 = jalan()
        cek("jalan pertama binari gedhe", r1.returncode == 0 and "gunggung" in r1.stdout,
            (r1.stdout + r1.stderr)[-300:])

        katrangan = list((oyod / "omah").rglob("katrangan.txt"))
        cek("katrangan cache ana", len(katrangan) == 1, str(katrangan))
        if katrangan:
            binari = katrangan[0].parent / "binari"
            ukuran = binari.stat().st_size if binari.exists() else 0
            cek("binari cache ngliwati 8 MiB", ukuran > 8388608, f"{ukuran} bita")
            kacathet = ""
            for baris in katrangan[0].read_text().splitlines():
                if baris.startswith("binari-sha256 = "):
                    kacathet = baris.split("=", 1)[1].strip()
            nyata = hashlib.sha256(binari.read_bytes()).hexdigest() if binari.exists() else ""
            cek("sha256 cache bener", kacathet == nyata and kacathet != "", kacathet[:16])
            mtime = binari.stat().st_mtime_ns if binari.exists() else 0
            r2 = jalan()
            cek("jalan kapindho cache hit", r2.returncode == 0 and "gunggung" in r2.stdout
                and binari.stat().st_mtime_ns == mtime,
                (r2.stdout + r2.stderr)[-300:])

    print(f"cache_binari_gedhe_044: {lulus} lulus, {gagal} gagal")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
