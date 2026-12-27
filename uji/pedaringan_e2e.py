#!/usr/bin/env python3
"""Regresi Pedaringan .pdn: B+tree, WAL, transaksi, CRC."""
import os, subprocess, sys, tempfile, pathlib
JOWO = os.environ.get("JOWO", str(pathlib.Path.home()/"workspace/jowo-release-work-0.50.0/binari/jowo"))
SRC = '''
nganggo pedaringan
fungsi gagal(pesen: tulisan):
    nulis_galat(pesen)
    metu(1)
fungsi utama():
    cocogake pedaringan.bukak("uji.pdn"):
        Kasil(_o): iki _a = bener
        Kliru(e): gagal(e)
    pedaringan.transaksi_miwiti()
    kanggo i ing 0 nganti 4999:
        yen ora pedaringan.simpen("kunci-" + dadi_tulisan(i), "isi-" + dadi_tulisan(i * 7)):
            gagal(pedaringan.galat())
    yen ora pedaringan.transaksi_rampung():
        gagal(pedaringan.galat())
    yen pedaringan.cacah() != 5000:
        gagal("cacah salah")
    cocogake pedaringan.jupuk("kunci-4999"):
        Ana(v):
            yen v != "isi-34993":
                gagal("isi salah")
        OraAna: gagal("ora ketemu")
    yen dawa(pedaringan.kunci_awalan("kunci-499")) != 11:
        gagal("awalan salah")
    yen ora pedaringan.busak("kunci-0"):
        gagal("busak gagal")
    yen pedaringan.ana("kunci-0"):
        gagal("isih ana")
    yen ora pedaringan.priksa():
        gagal(pedaringan.galat())
    pedaringan.tutup()
    cocogake pedaringan.bukak("uji.pdn"):
        Kasil(_o): iki _b = bener
        Kliru(e): gagal(e)
    yen pedaringan.cacah() != 4999:
        gagal("cacah bukak maneh salah")
    yen ora pedaringan.vakum():
        gagal(pedaringan.galat())
    yen ora pedaringan.priksa():
        gagal(pedaringan.galat())
    pedaringan.tutup()
    nulis "PEDARINGAN OK"
utama()
'''
def main():
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d)
        (p/"uji.jowo").write_text(SRC)
        r = subprocess.run([JOWO, "uji.jowo"], cwd=d, capture_output=True, text=True, timeout=300)
        print(r.stdout, r.stderr)
        assert r.returncode == 0 and "PEDARINGAN OK" in r.stdout
        assert (p/"uji.pdn").read_bytes()[:4] == b"PDN1"
        # WAL rusak harus ditolak jelas, bukan data hilang diam-diam
        (p/"uji.pdn-wal").write_bytes(b"PDNWrusak")
        r = subprocess.run([JOWO, "uji.jowo"], cwd=d, capture_output=True, text=True, timeout=300)
        assert r.returncode != 0
    print("pedaringan_e2e: lulus")
if __name__ == "__main__":
    main()
