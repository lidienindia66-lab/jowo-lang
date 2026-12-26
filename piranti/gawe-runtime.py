#!/usr/bin/env python3
"""Gawe maneh kompiler/runtime.jowo saka RUNTIME src/asli.rs.

Sumber bener runtime backend asli iku konstanta
RUNTIME..RUNTIME8 lan RUNTIME_WIN ing src/asli.rs (oracle
Rust). Kompiler Jowo nggawa salinane minangka tulisan ing
kompiler/runtime.jowo (sumber_inti/sumber_windows) supaya
bootstrap ora butuh Rust. Yen runtime Rust owah, lakokake:

    python3 piranti/gawe-runtime.py

Skrip nulis ulang runtime.jowo kanthi potongan ~4000 aksara
lan mriksa asil dekode potongan persis padha karo sumber
Rust; gagal yen ora padha utawa konstanta ora ketemu.
"""
import re
import sys
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
ASLI = OYOD / "src/asli.rs"
WETON = OYOD / "kompiler/runtime.jowo"

SIRAH = """# runtime.jowo — sumber runtime backend asli sing ditanam, ditulis
# Jowo (Tahap 4C). Isine persis RUNTIME..RUNTIME8 lan RUNTIME_WIN
# src/asli.rs: fungsi runtime sing di-parse backend minangka
# modul runtime (id -1) lan diturunake menyang kode mesin kaya
# program pangguna, kanthi intrinsik __asli_*. Logika pustaka
# Tahap 3 (pustaka/*/asli.jowo) tetep diwaca saka wadhah pustaka
# ing jejere binari, persis backend Rust. Berkas iki digawe saka
# src/asli.rs nganggo piranti/gawe-runtime.py; yen runtime Rust
# owah, gawe maneh lan priksa diferensial tahap4c.
"""


def jupuk_konstanta(teks, jeneng):
    pola = re.compile(
        r"const " + jeneng + r": &str = r#\"(.*?)\"#;", re.S)
    m = pola.search(teks)
    if not m:
        sys.exit(f"GAGAL: konstanta {jeneng} ora ketemu ing src/asli.rs")
    return m.group(1)


def lolos(s):
    return (s.replace("\\", "\\\\").replace('"', '\\"')
             .replace("\n", "\\n").replace("\t", "\\t"))


def potongan(sumber):
    """Potong sumber dadi baris s = s + \"...\" ~4000 aksara."""
    baris = []
    saiki = ""
    for baris_sumber in sumber.splitlines(keepends=True):
        lolos_baris = lolos(baris_sumber)
        if saiki and len(saiki) + len(lolos_baris) > 4000:
            baris.append(saiki)
            saiki = ""
        saiki += lolos_baris
    if saiki:
        baris.append(saiki)
    return baris


def dekode(potongan_kabeh):
    asil = ""
    for p in potongan_kabeh:
        asil += (p.replace("\\n", "\n").replace("\\t", "\t")
                  .replace('\\"', '"').replace("\\\\", "\\"))
    return asil


def fungsi(jeneng, sumber):
    pot = potongan(sumber)
    # Priksa urutan ganti dekode ora ngrusak \\n literal ing
    # sumber: bandhingake langsung, gagal yen beda.
    if dekode(pot) != sumber:
        # Sumber ngandhut urutan sing ambigu kanggo dekode
        # prasaja; priksa nganggo urai aksara siji-siji.
        asil = ""
        for p in pot:
            i = 0
            while i < len(p):
                if p[i] == "\\" and i + 1 < len(p):
                    e = p[i + 1]
                    asil += {"n": "\n", "t": "\t", '"': '"',
                             "\\": "\\"}[e]
                    i += 2
                else:
                    asil += p[i]
                    i += 1
        if asil != sumber:
            sys.exit(f"GAGAL: potongan {jeneng} ora padha sumber")
    baris = [f"fungsi {jeneng}() -> tulisan:", '    iki s = ""']
    for p in pot:
        baris.append(f'    s = s + "{p}"')
    baris.append("    mbalekake s")
    return "\n".join(baris)


def main():
    teks = ASLI.read_text()
    inti = "".join(jupuk_konstanta(teks, jeneng) for jeneng in
                   ["RUNTIME"] + [f"RUNTIME{i}" for i in range(2, 9)])
    windows = jupuk_konstanta(teks, "RUNTIME_WIN")
    isi = (SIRAH + "\n" + fungsi("sumber_inti", inti) +
           "\n\n" + fungsi("sumber_windows", windows) + "\n")
    WETON.write_text(isi)
    print(f"runtime.jowo digawe: inti {len(inti)} aksara, "
          f"windows {len(windows)} aksara")


if __name__ == "__main__":
    main()
