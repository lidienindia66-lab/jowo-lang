#!/usr/bin/env python3
"""Regresi commit arena Windows bertahap (v0.49.2).

Pengguna Windows/RDP v0.49.1: Bangun contoh-gpu dari editor
tetap gagal -1073741819 (0xC0000005) sesudah sekitar 11 detik,
walau stack probing v0.49.1 sudah ada. Diagnosis: win_syscall
mmap Windows dulu memanggil VirtualAlloc MEM_COMMIT|MEM_RESERVE
(12288) untuk seluruh arena 4 GiB sekaligus di tiap proses
Jowo. Editor + kompiler anak berarti commit charge 8 GiB; di
mesin RDP terbatas sentuhan halaman arena berikutnya menjadi
access violation di tengah kompile.

Perbaikan v0.49.2 di kompiler/runtime.jowo: win_syscall nomor 7
kini MEM_RESERVE (8192) dulu lalu commit awal paling banyak
64 MiB (67108864); a0 != 0 berarti commit lanjutan di alamat
itu. Helper arena_commit(pungkasan) di jalur bump alokasi_inti
meng-commit potongan 64 MiB berikutnya saat bump melewati tanda
commit (watermark di dasar arena + 4080).

Yang dibuktikan di sini, tanpa mengklaim PC Windows/RDP:
- Statis: tidak ada lagi VirtualAlloc commit 12288/4 GiB
  sekaligus; ada MEM_RESERVE 8192, commit awal 67108864,
  commit lanjutan a0 != 0, arena_commit di bump alokasi_inti,
  dan watermark 4080.
- Program alokasi besar (>128 MiB tulisan hasil penggandaan)
  dikompile target Windows menjadi PE dan versi Linux-nya
  dijalankan sampai keluar benar.
- contoh-gpu/inti.jowo dikompile target Windows berhasil
  menghasilkan PE (kasus persis yang gagal di RDP).

Jalankan: JOWO_BIN=/jalur/jowo python3 uji/arena_commit_windows_e2e.py
"""
import os
import subprocess
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
            or OYOD / "asil" / "jowo")
TARGET = "x86_64-pc-windows-gnu"
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {str(katerangan)[:500]}"))
    if not kahanan:
        GAGAL.append(jeneng)


def jalan(*argumen, cwd=None):
    env = dict(os.environ, JOWO_TANPA_CACHE="1",
               JOWO_PUSTAKA=str(OYOD / "pustaka"))
    return subprocess.run([str(JOWO), *argumen], cwd=cwd, env=env,
                          capture_output=True, text=True, timeout=600)


def uji_statis():
    runtime = (OYOD / "kompiler" / "runtime.jowo").read_text(
        errors="replace")
    priksa("tanpa-commit-12288-sekaligus",
           "12288, 4)" not in runtime
           and "VirtualAlloc(0, a1, 12288" not in runtime)
    priksa("mem-reserve-8192",
           "VirtualAlloc(0, a1, 8192, 4)" in runtime)
    priksa("commit-awal-64mib",
           "wiwitan > 67108864" in runtime
           and "wiwitan = 67108864" in runtime
           and "VirtualAlloc(alamat, wiwitan, 4096, 4)" in runtime)
    priksa("commit-lanjutan-a0",
           "yen a0 != 0:" in runtime
           and "VirtualAlloc(a0, a1, 4096, 4)" in runtime)
    priksa("arena-commit-ada",
           "fungsi arena_commit(pungkasan: utuh)" in runtime)
    priksa("arena-commit-di-bump",
           "arena_commit(pungkasan)" in runtime)
    priksa("watermark-4080",
           "muat(dhasar, 4080)" in runtime
           and "simpen(dhasar, 4080, wis)" in runtime)
    priksa("commit-per-64mib",
           "iki potongan = 67108864" in runtime
           and "__asli_syscall(7, wis, potongan" in runtime)


PROGRAM_BESAR = """\
iki s = "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
iki i = 0
nalika i < 22:
    s = s + s
    i = i + 1
nulis "dawa:", dawa(s)
"""


def uji_program_besar(kerja):
    sumber = kerja / "alokasi-besar.jowo"
    sumber.write_text(PROGRAM_BESAR)
    # 64 bita digandakan 22 kali = 268.435.456 bita (>128 MiB).
    r = jalan("--backend=asli", "--target", TARGET,
              str(sumber), "-o", str(kerja / "alokasi-besar.exe"))
    pe = kerja / "alokasi-besar.exe"
    priksa("alokasi-besar-kompile-windows",
           r.returncode == 0 and pe.exists()
           and pe.read_bytes()[:2] == b"MZ",
           r.stdout + r.stderr)
    r = jalan("--backend=asli", str(sumber),
              "-o", str(kerja / "alokasi-besar"))
    priksa("alokasi-besar-kompile-linux", r.returncode == 0,
           r.stdout + r.stderr)
    if r.returncode == 0:
        r = subprocess.run([str(kerja / "alokasi-besar")],
                           capture_output=True, text=True, timeout=300)
        priksa("alokasi-besar-jalan-linux",
               r.returncode == 0 and "268435456" in r.stdout,
               r.stdout + r.stderr)


def uji_contoh_gpu(kerja):
    r = jalan("--backend=asli", "--target", TARGET,
              str(OYOD / "contoh-gpu" / "inti.jowo"),
              "-o", str(kerja / "contoh-gpu.exe"))
    pe = kerja / "contoh-gpu.exe"
    priksa("contoh-gpu-kompile-windows",
           r.returncode == 0 and pe.exists()
           and pe.read_bytes()[:2] == b"MZ",
           r.stdout + r.stderr)


def main():
    uji_statis()
    with tempfile.TemporaryDirectory() as tmp:
        kerja = Path(tmp)
        uji_program_besar(kerja)
        uji_contoh_gpu(kerja)
    print(f"arena_commit_windows: {CACAH - len(GAGAL)}/{CACAH} lulus")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    raise SystemExit(main())
