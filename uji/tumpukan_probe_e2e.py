#!/usr/bin/env python3
"""Regresi probe tumpukan x86_64 (crash kompile Windows v0.49.0).

Pengguna Windows sungguhan: Bangun contoh-gpu/inti.jowo dari
editor gagal kode -1073741819 (0xC0000005 access violation),
binari tidak ada. Prolog mesin mengalokasikan rangka fungsi
dengan satu `sub rsp, rangka` tanpa menyentuh halaman di
antaranya. Rangka kompiler sendiri mencapai 32 KiB; di Windows
halaman jaga tumpukan hanya satu halaman, jadi sentuhan pertama
di bawah rangka yang melompati halaman jaga adalah access
violation, bukan pertumbuhan tumpukan. Linux/Wine menumbuhkan
tumpukan lebih longgar sehingga jalur yang sama lolos di sana.

Uji ini tanpa Wine/Windows membuktikan bentuk kode yang benar:
setiap `sub rsp, n` dengan n >= 4096 di PE hasil (contoh GPU
dan fungsi rangka besar) didahului probe `or byte ptr
[rbp-offset], 0` untuk offset 4096, 8192, ... dan sentuhan
akhir di dasar rangka, berurutan menurun halaman demi halaman.
Ukuran prolog dan offset kode unwind .xdata fungsi rangka
besar juga harus menunjuk akhir instruksi prolog yang nyata.
Binari Linux fungsi yang sama dijalankan untuk membuktikan
probe tidak merusak nilai lokal.

Jalankan: JOWO_BIN=/jalur/jowo python3 uji/tumpukan_probe_e2e.py
"""
import os
import struct
import subprocess
import sys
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
                          capture_output=True, text=True, timeout=300)


def bagian_pe(data):
    """Peta nama bagian -> (rva, offset berkas, ukuran mentah)."""
    pe = struct.unpack_from("<I", data, 0x3C)[0]
    cacah = struct.unpack_from("<H", data, pe + 6)[0]
    opt = pe + 24
    asil = {}
    for i in range(cacah):
        o = opt + 240 + i * 40
        jeneng = data[o:o + 8].split(b"\0")[0].decode()
        _virtual, rva, mentah, offset = struct.unpack_from(
            "<IIII", data, o + 8)
        asil[jeneng] = (rva, offset, mentah)
    return pe, opt, asil


def probe_sebelum_sub(data, posisi_sub, rangka):
    """Offset probe 7-bita yang persis mendahului sub rsp, rangka.

    Probe yang benar: 4096, 8192, ... <= rangka, lalu rangka + 8
    (dasar rangka atau satu kata di bawahnya), masing-masing
    `or byte ptr [rbp-offset], 0` = 80 8D <disp32> 00.
    """
    dikarepake = list(range(4096, rangka + 1, 4096)) + [rangka + 8]
    wiwit = posisi_sub - 7 * len(dikarepake)
    if wiwit < 0:
        return None
    ketemu = []
    for i in range(len(dikarepake)):
        o = wiwit + 7 * i
        if data[o] != 0x80 or data[o + 1] != 0x8D or data[o + 6] != 0:
            return None
        disp = struct.unpack_from("<i", data, o + 2)[0]
        ketemu.append(-disp)
    return ketemu if ketemu == dikarepake else None


def priksa_probe_pe(jeneng, dalan):
    """Semua sub rsp >= 4096 di .text wajib berprobe lengkap."""
    data = dalan.read_bytes()
    _pe, _opt, bagian = bagian_pe(data)
    rva, offset, ukuran = bagian[".text"]
    teks = data[offset:offset + ukuran]
    gedhe = 0
    tanpa_probe = []
    i = 0
    while i + 7 <= len(teks):
        if teks[i:i + 3] == b"\x48\x81\xec":
            rangka = struct.unpack_from("<I", teks, i + 3)[0]
            if 4096 <= rangka <= 0x100000:
                gedhe += 1
                if probe_sebelum_sub(teks, i, rangka) is None:
                    tanpa_probe.append((hex(rva + i), hex(rangka)))
        i += 1
    priksa(f"{jeneng}-ana-rangka-gedhe", gedhe > 0,
           "tidak ada sub rsp >= 4096, uji tidak membuktikan apa-apa")
    priksa(f"{jeneng}-probe-lengkap", not tanpa_probe,
           f"{len(tanpa_probe)} rangka besar tanpa probe: "
           f"{tanpa_probe[:5]}")
    return data, bagian


def priksa_unwind_gedhe(data, bagian):
    """Xdata fungsi rangka terbesar: prolog/unwind menunjuk nyata."""
    rva_text, offset_text, ukuran_text = bagian[".text"]
    teks = data[offset_text:offset_text + ukuran_text]
    # Sub rsp terbesar dan posisinya (rangka fungsi gedhe).
    posisi_sub = -1
    rangka_max = 0
    for i in range(len(teks) - 6):
        if teks[i:i + 3] == b"\x48\x81\xec":
            rangka = struct.unpack_from("<I", teks, i + 3)[0]
            if rangka > rangka_max:
                rangka_max = rangka
                posisi_sub = i
    priksa("unwind-rangka-gedhe", rangka_max >= 16384, hex(rangka_max))
    if posisi_sub < 0:
        return
    rva_sub = rva_text + posisi_sub
    # Direktori exception (3) menunjuk .pdata di .rdata.
    pe = struct.unpack_from("<I", data, 0x3C)[0]
    opt = pe + 24
    rva_pdata, ukuran_pdata = struct.unpack_from(
        "<II", data, opt + 112 + 3 * 8)

    def offset_saka_rva(rva):
        for rva_b, offset_b, ukuran_b in bagian.values():
            if rva_b <= rva < rva_b + ukuran_b:
                return offset_b + (rva - rva_b)
        return None

    ketemu = None
    for o in range(offset_saka_rva(rva_pdata),
                   offset_saka_rva(rva_pdata) + ukuran_pdata, 12):
        wiwit, pungkasan, rva_xdata = struct.unpack_from("<III", data, o)
        if wiwit <= rva_sub < pungkasan:
            ketemu = (wiwit, pungkasan, rva_xdata)
            break
    priksa("unwind-fungsi-ketemu", ketemu is not None, hex(rva_sub))
    if ketemu is None:
        return
    wiwit, _pungkasan, rva_xdata = ketemu
    o = offset_saka_rva(rva_xdata)
    _versi, ukuran_prolog, cacah_kode, _rangka_reg = data[o:o + 4]
    # Prolog nyata: priksa jero 9 + push/mov/and 8 + probe + sub 7.
    prolog_nyata = (rva_sub + 7) - wiwit
    priksa("unwind-ukuran-prolog", ukuran_prolog == prolog_nyata,
           f"xdata {ukuran_prolog}, nyata {prolog_nyata}")
    kode = [struct.unpack_from("<H", data, o + 4 + 2 * i)[0]
            for i in range(cacah_kode)]
    # Kode urutan walik: alloc (op 1, offset akhir prolog),
    # set-fp (op 3, offset 13), push rbp (op 0, info 5, offset 10).
    priksa("unwind-kode-alloc",
           bool(kode) and kode[0] & 0xFF == ukuran_prolog
           and (kode[0] >> 8) & 0xF == 1, [hex(k) for k in kode])
    # Alloc besar memakai dua slot (kode + ukuran/8), kecil satu.
    sisa = kode[2:] if kode and (kode[0] >> 12) == 0 else kode[1:]
    priksa("unwind-kode-setfp-push",
           len(sisa) >= 2 and sisa[0] & 0xFF == 13
           and (sisa[0] >> 8) & 0xF == 3
           and sisa[1] & 0xFF == 10 and (sisa[1] >> 8) & 0xF == 0
           and (sisa[1] >> 12) == 5, [hex(k) for k in kode])


def sumber_gedhe():
    n = 900
    baris = ["fungsi gedhe() -> utuh:", "    iki total = 0"]
    baris += [f"    iki v{i} = {i}" for i in range(n)]
    for s in range(0, n, 100):
        baris.append("    total = total + " + " + ".join(
            f"v{i}" for i in range(s, min(s + 100, n))))
    baris += ["    mbalekake total", "nulis gedhe()"]
    return "\n".join(baris) + "\n"


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        # Kasus laporan: contoh GPU target Windows dari Linux.
        inti = tmp / "inti.exe"
        asil = jalan("bangun", str(OYOD / "contoh-gpu" / "inti.jowo"),
                     "--target", TARGET, "-o", str(inti), cwd=tmp)
        priksa("gpu-kompile-windows", asil.returncode == 0 and inti.exists(),
               asil.stdout + asil.stderr)
        if inti.exists():
            priksa_probe_pe("gpu", inti)

        # Fungsi rangka besar yang terkendali.
        sumber = tmp / "gedhe.jowo"
        sumber.write_text(sumber_gedhe())
        gedhe_exe = tmp / "gedhe.exe"
        asil = jalan("bangun", str(sumber), "--target", TARGET,
                     "-o", str(gedhe_exe), cwd=tmp)
        priksa("gedhe-kompile-windows",
               asil.returncode == 0 and gedhe_exe.exists(),
               asil.stdout + asil.stderr)
        if gedhe_exe.exists():
            data, bagian = priksa_probe_pe("gedhe", gedhe_exe)
            priksa_unwind_gedhe(data, bagian)

        # Probe tidak merusak nilai: binari Linux jalan benar.
        gedhe = tmp / "gedhe"
        asil = jalan("bangun", str(sumber), "-o", str(gedhe), cwd=tmp)
        priksa("gedhe-kompile-linux", asil.returncode == 0,
               asil.stdout + asil.stderr)
        if asil.returncode == 0:
            mlaku = subprocess.run([str(gedhe)], capture_output=True,
                                   text=True, timeout=60)
            priksa("gedhe-jalan-linux",
                   mlaku.returncode == 0 and "404550" in mlaku.stdout,
                   mlaku.stdout + mlaku.stderr)

    print(f"tumpukan_probe: {CACAH - len(GAGAL)} lulus, "
          f"{len(GAGAL)} gagal")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
