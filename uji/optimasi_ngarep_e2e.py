#!/usr/bin/env python3
"""E2E optimasi front-end/Hansip Jowo v0.16.0.

Sing dibuktekake (semantik ora owah sawise optimasi lexer/parser/
modul/jinising/priksa/hansip):
- Urutan galat nested ing modul tetep urutan kategori lawas
  (jembar dhisik, banjur nganggo), sanajan nganggo nested katon
  luwih dhisik ing sumber.
- Pesen Bosok kanggo nganggo nested, fungsi nested, jeneng
  ganda, spasi Unicode ing wiwitan baris, lan jinising ora cocog
  tetep persis.
- Berkas UTF-8 rusak tetep ditolak kanthi pesen lawas (dudu Bosok).
- Komentar sawise tulisan sing ngandhut '#' lan program sah lolos.
- Hansip halo lan editor kasil; wektu median dicithak kanggo
  dipantau (ora ana wates kaku: VM sing kebak beban nggawe angka
  mutlak ora bisa dipercaya).

Lakokake: JOWO=<binari jowo> python3 uji/optimasi_ngarep_e2e.py
Binari sing diuji binari Jowo bootstrap backend asli
(Hansip Jowo); uji/kabeh.py ngarahake env JOWO mrana.
Tambah --kompiler kanggo uga ngukur Hansip kompiler/utama.jowo
(suwe; mung kanggo pangukuran, dudu gerbang).
"""
import os
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def hansip(dalan, env):
    return subprocess.run([str(JOWO), "hansip", str(dalan)],
                          capture_output=True, text=True, env=env,
                          timeout=300)


def ukur(jeneng, dalan, env, baleni):
    wektu = []
    for _ in range(baleni):
        wiwit = time.perf_counter()
        r = hansip(dalan, env)
        wektu.append(time.perf_counter() - wiwit)
        if r.returncode != 0:
            priksa(f"hansip {jeneng} kasil", False, r.stderr[:400])
            return
    print(f"wektu hansip {jeneng}: median "
          f"{statistics.median(wektu) * 1000:.0f} ms "
          f"saka {baleni} balenan "
          f"(min {min(wektu) * 1000:.0f}, maks {max(wektu) * 1000:.0f})")
    priksa(f"hansip {jeneng} kasil", True)


def main():
    if not JOWO.exists():
        print(f"binari jowo ora ketemu: {JOWO} (setel JOWO=...)")
        return 2
    with tempfile.TemporaryDirectory() as tmp:
        w = Path(tmp)
        env = dict(os.environ, JOWO_CACHE=str(w / "cache"))

        def layang(jeneng, sumber):
            p = w / jeneng
            if isinstance(sumber, bytes):
                p.write_bytes(sumber)
            else:
                p.write_text(sumber)
            return p

        # Urutan kategori lawas: jembar nested dilaporake dhisik
        # sanajan nganggo nested ana ing baris luwih dhisik.
        r = hansip(layang("urutan.jowo",
                          "fungsi b():\n"
                          "    nganggo gui\n"
                          "fungsi a():\n"
                          "    wadah x: utuh = 1\n"), env)
        priksa("urutan galat jembar sadurunge nganggo",
               r.returncode == 1
               and r.stderr.startswith("Bosok! Kode mu bosok!")
               and ":4:5: galat: 'jembar' mung oleh ing tataran "
                   "ndhuwur" in r.stderr,
               r.stderr[:400])

        r = hansip(layang("nganggo_nested.jowo",
                          "fungsi a():\n    nganggo gui\n"), env)
        priksa("nganggo nested ditolak persis",
               r.returncode == 1
               and ":2:5: galat import: 'nganggo' mung oleh ing "
                   "tataran ndhuwur" in r.stderr,
               r.stderr[:400])

        r = hansip(layang("dek_nested.jowo",
                          "fungsi a():\n"
                          "    fungsi b():\n"
                          "        nulis 1\n"), env)
        priksa("fungsi nested ditolak persis",
               r.returncode == 1
               and ":2:5: galat: fungsi 'b' mung oleh ing "
                   "tataran ndhuwur" in r.stderr,
               r.stderr[:400])

        r = hansip(layang("ganda.jowo",
                          "fungsi a():\n    nulis 1\n"
                          "fungsi a():\n    nulis 2\n"), env)
        priksa("jeneng ganda ditolak persis",
               r.returncode == 1
               and ":3:1: galat: nama 'a' (fungsi) ditegesi "
                   "kaping pindho" in r.stderr,
               r.stderr[:400])

        r = hansip(layang("spasi_unicode.jowo",
                          "\u00a0nulis 1\n"), env)
        priksa("spasi unicode wiwitan baris tetep galat aksara",
               r.returncode == 1
               and ":1:1: galat: aksara ora dikenal" in r.stderr,
               r.stderr[:400])

        r = hansip(layang("utf8_rusak.jowo", b'nulis "\xff"\n'), env)
        priksa("utf8 rusak ditolak pesen lawas",
               r.returncode == 1
               and "dudu tulisan UTF-8 sing sah (bita pisanan sing "
                   "rusak ing 7)" in r.stderr
               and "Bosok!" not in r.stderr,
               r.stderr[:400])

        r = hansip(layang("jinising_salah.jowo",
                          'iki x: utuh = "teks"\n'), env)
        priksa("jinising ora cocog ditolak persis",
               r.returncode == 1
               and r.stderr.startswith("Bosok! Kode mu bosok!")
               and "anotasi iki 'x' mbutuhake utuh, diwenehi "
                   "tulisan" in r.stderr,
               r.stderr[:400])

        r = hansip(layang("komentar.jowo",
                          'nulis "a#b" # komentar\nnulis "c"\n'), env)
        priksa("komentar sawise tulisan '#' lolos",
               r.returncode == 0, r.stderr[:400])

        r = hansip(layang("sah.jowo",
                          "iki d: dhaptar<utuh> = [1, 2]\n"
                          "nulis dawa(d)\n"), env)
        priksa("program sah lolos", r.returncode == 0, r.stderr[:400])

        ukur("halo", OYOD / "uji" / "fixtures" / "contoh-lama" / "halo.jowo", env, 5)
        ukur("editor", OYOD / "ide-jowo" / "inti.jowo",
             env, 5)
        if "--kompiler" in sys.argv:
            ukur("kompiler dhewe", OYOD / "kompiler" / "utama.jowo",
                 env, 3)

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lolos")
    if GAGAL:
        print("gagal:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
