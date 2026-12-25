#!/usr/bin/env python3
"""Uji deteksi host/target mekanisme Jowo sendiri (nol Rust).

Sejak v0.34.0 host dideteksi kompiler Jowo sendiri (mesin_iki dan
target bawaan binari), bukan lewat `rustc -vV`. Suite ini
membuktikannya dengan PATH jebakan rustc/cargo/jowo-rust yang
mencatat lalu gagal:

- kompile tanpa --target menghasilkan binari host (ELF dengan
  mesin yang sama dengan platform ini, atau PE di Windows);
- tiga target backend asli diterima: Linux x86_64, Linux aarch64
  (triple -gnu dan alias -musl), Windows x86_64 gnu;
- target di luar tiga itu (mis. MSVC, riscv) ditolak pesan
  migrasi yang menyebut target yang didukung, tanpa binari;
- webkit ke Windows ditolak jelas mengarah ke webview2;
- jebakan rustc/cargo/jowo-rust tidak pernah dipanggil.

Pakai: python3 uji/deteksi_host.py [jalur-jowo]
Binari utama dari argumen, JOWO_BIN/JOWO, atau asil/jowo.
"""
import os
import platform
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1] if len(sys.argv) > 1
            else os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
            or OYOD / "asil/jowo").resolve()
BROWSER = str(OYOD / "uji/fixtures/contoh-lama/browser_jowo/utama.jowo")
GAGAL = []


def cek(nama, syarat, detail=""):
    print(("OK  " if syarat else "GAGAL ") + nama
          + ("" if syarat else f"  {detail}"))
    if not syarat:
        GAGAL.append(nama)


def mesin_elf(berkas):
    """e_machine ELF, atau None bila bukan ELF."""
    data = Path(berkas).read_bytes()[:20]
    if len(data) < 20 or data[:4] != b"\x7fELF":
        return None
    return struct.unpack("<H", data[18:20])[0]


def main():
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, atau "
              "letakkan hasil bootstrap di asil/jowo)")
        return 1
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        # PATH jebakan: rustc/cargo/jowo-rust mencatat lalu gagal.
        jebakan = td / "jebakan"
        jebakan.mkdir()
        log = td / "jebakan.log"
        for nama in ("rustc", "cargo", "jowo-rust"):
            skrip = jebakan / nama
            skrip.write_text(
                "#!/bin/sh\n"
                f"echo \"{nama} dipanggil: $*\" >> \"{log}\"\n"
                "exit 99\n", encoding="utf-8")
            skrip.chmod(0o755)
        env = dict(os.environ)
        env["PATH"] = str(jebakan) + os.pathsep + os.pathsep.join(
            p for p in env.get("PATH", "").split(os.pathsep)
            if p and Path(p) != Path.home() / ".cargo/bin")
        env["RUSTC"] = str(jebakan / "rustc")

        halo = td / "halo.jowo"
        halo.write_text('nulis "halo host"\n', encoding="utf-8")

        def kompile(nama, *args):
            keluar = td / nama
            r = subprocess.run([str(JOWO), "--backend=asli", *args,
                                str(halo), "-o", str(keluar)],
                               cwd=OYOD, env=env, capture_output=True,
                               text=True, timeout=300)
            return r, keluar

        # Target bawaan = host mesin ini.
        r, keluar = kompile("bawaan")
        mesin = platform.machine().lower()
        if sys.platform.startswith("win"):
            cek("target bawaan host Windows PE",
                r.returncode == 0 and keluar.read_bytes()[:2] == b"MZ",
                r.stdout + r.stderr)
        else:
            dikarepake = 183 if mesin in ("aarch64", "arm64") else 62
            cek("target bawaan host Linux ELF",
                r.returncode == 0 and mesin_elf(keluar) == dikarepake,
                r.stdout + r.stderr)
            if r.returncode == 0:
                r2 = subprocess.run([str(keluar)], capture_output=True,
                                    text=True, timeout=60)
                cek("binari host jalan",
                    r2.returncode == 0 and r2.stdout == "halo host\n",
                    r2.stdout + r2.stderr)

        # mesin_iki: mekanisme host Jowo sendiri.
        program = td / "mesin.jowo"
        program.write_text("tulis mesin_iki()\n", encoding="utf-8")
        keluar = td / "mesin"
        r = subprocess.run([str(JOWO), "--backend=asli", str(program),
                            "-o", str(keluar)], cwd=OYOD, env=env,
                           capture_output=True, text=True, timeout=300)
        nilai = None
        if r.returncode == 0:
            r2 = subprocess.run([str(keluar)], capture_output=True,
                                text=True, timeout=60)
            nilai = r2.stdout.strip()
        cek("mesin_iki dikenal",
            nilai in ("0", "1", "2")
            and (mesin not in ("aarch64", "arm64") or nilai == "2"),
            f"mesin_iki={nilai!r} platform={mesin} {r.stdout}{r.stderr}")

        # Tiga target backend asli, termasuk alias -musl.
        for triple, mesin_dikarepake in [
                ("x86_64-unknown-linux-gnu", 62),
                ("x86_64-unknown-linux-musl", 62),
                ("aarch64-unknown-linux-gnu", 183),
                ("aarch64-unknown-linux-musl", 183)]:
            r, keluar = kompile("t-" + triple, "--target", triple)
            cek(f"target {triple} diterima",
                r.returncode == 0
                and mesin_elf(keluar) == mesin_dikarepake,
                r.stdout + r.stderr)
        r, keluar = kompile("t-windows", "--target", "x86_64-pc-windows-gnu")
        # Kompiler menambahkan .exe untuk target Windows bila nama
        # keluaran belum berakhiran .exe; terima kedua nama itu.
        keluar_exe = keluar.with_name(keluar.name + ".exe")
        berkas_pe = keluar if keluar.exists() else keluar_exe
        cek("target x86_64-pc-windows-gnu diterima PE",
            r.returncode == 0 and berkas_pe.exists()
            and berkas_pe.read_bytes()[:2] == b"MZ",
            r.stdout + r.stderr)

        # Target asing ditolak pesan migrasi, tanpa binari.
        for triple in ("x86_64-pc-windows-msvc",
                       "riscv64gc-unknown-linux-gnu",
                       "wasm32-unknown-unknown"):
            r, keluar = kompile("asing-" + triple, "--target", triple)
            weton = r.stdout + r.stderr
            cek(f"target asing {triple} ditolak migrasi",
                r.returncode != 0 and not keluar.exists()
                and "tidak didukung backend asli" in weton
                and "x86_64-pc-windows-gnu" in weton
                and "sudah dihapus pada v0.34.0" in weton,
                weton[:500])

        # WebKit ke Windows ditolak jelas mengarah webview2.
        keluar = td / "webkit-windows"
        r = subprocess.run([str(JOWO), "--backend=asli", "--target",
                            "x86_64-pc-windows-gnu", BROWSER,
                            "-o", str(keluar)],
                           cwd=OYOD, env=env, capture_output=True,
                           text=True, timeout=300)
        weton = r.stdout + r.stderr
        cek("webkit Windows ditolak jelas",
            r.returncode != 0 and not keluar.exists()
            and "webkit ora didhukung ing Windows" in weton
            and "webview2" in weton,
            weton[:500])

        cek("jebakan rustc/cargo/jowo-rust tidak dipanggil",
            not log.exists() or not log.read_text(
                encoding="utf-8").strip(),
            log.read_text(encoding="utf-8") if log.exists() else "")
    print(f"\n{'KABEH LULUS' if not GAGAL else 'GAGAL: ' + ', '.join(GAGAL)}")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
