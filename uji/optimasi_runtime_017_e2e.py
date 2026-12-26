#!/usr/bin/env python3
"""E2E optimasi backend/runtime Jowo v0.17.0: dead stripping + dalan cepet.

Sing dibuktekake:

- DCE penurunan: cabang konstan mati (yen salah, nalika salah,
  salah lan X, bener utawa X, pranyatan sawise mbalekake) ora
  diturunake babar pisan — ora gawe tugas, rodata, simbol FFI,
  needed, utawa tandha gui. Semantik sing diputusake kanthi
  cetha: galat backend ing cabang mati ora maneh dadi galat
  kompile, nanging Hansip tetep mvalidasi sintaks/jeneng/
  jinising/memori ing cabang mati sadurunge backend.
- Ukuran halo mudhun adoh saka 74.144 B (v0.16.0): cithak/
  dadi_tulisan skalar/tulisan dalan langsung, pembebas khusus
  jinising dikenal, inline godhong, lan dead stripping IR
  ora narik tampil_bita generik lan kanca-kancane.
- Spesialisasi semantik: dadi_tulisan/cithak utuh (kalebu
  -9223372036854775808), bolean, tulisan padha persis
  karo dalan generik lawas.
- Tulisan append: pola s = s + rhs nempel ing panggonan yen
  unik (kapasitas geometris), alias ora owah, tangkapan
  cekelan snapshot ora owah, cache literal ora kemutasi,
  RHS sing maca s ndeleng nilai lawas.
- Peta: urutan mlebu, nimpa, busak tengah, lebokake maneh,
  COW/alias, kunci skalar/tulisan/heap, busak massal banjur
  golek/lebokake maneh tetep bener.
- Regresi cache literal tulisan: busak kunci literal banjur
  nganggo literal sing padha maneh ora oleh penunjuk basi
  (audit v0.16.0: bisa uga wis mari dening ndandani
  double-decref; regresi literal persis tetep ditambah).
- Alokasi/dhaptar/cekelan: semantik ora owah, kalebu
  cekelan dikenal sing didevirtualisasi lan cekelan sing
  ditugasake maneh (ora oleh didevirtualisasi).
- Trap tetep metu 101; kompile kaping pindho byte-identik;
  target aarch64 lan Windows tetep kekompile, cabang mati
  FFI/gui ing Windows ora narik simbol/subsystem GUI.

Jalankan: python3 uji/optimasi_runtime_017_e2e.py [jalur-jowo]
jalur-jowo = binari Jowo backend asli; mbangun:
asil/jowo --backend=asli kompiler/utama.jowo -o <jowo>
karo symlink pustaka ing sandhinge binari.
"""
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")

CACAH = 0
GAGAL = []


def priksa(jeneng, kahanan, rincian=""):
    global CACAH
    CACAH += 1
    if kahanan:
        print(f"  ok {jeneng}")
    else:
        GAGAL.append(jeneng + (f": {rincian}" if rincian else ""))
        print(f"  GAGAL {jeneng} {rincian}")


def lakokake(cmd, cwd=None, wates=120):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True,
                           text=True, timeout=wates)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return -999, "", "timeout"


def kompile(tmp, jeneng, sumber, target=None):
    layang = tmp / f"{jeneng}.jowo"
    layang.write_text(sumber)
    cmd = [str(JOWO), str(layang), "-o", str(tmp / jeneng)]
    if target:
        cmd += ["--target", target]
    kode, _, err = lakokake(cmd, cwd=tmp)
    return kode, err


def kasus(tmp, jeneng, sumber, dikarepake, wates=120):
    kode, err = kompile(tmp, jeneng, sumber)
    if kode != 0:
        priksa(jeneng, False, f"kompile kode={kode} err={err[:400]!r}")
        return
    kode, metu, err = lakokake([str(tmp / jeneng)], cwd=tmp, wates=wates)
    priksa(jeneng, kode == 0 and metu == dikarepake,
           f"kode={kode} metu={metu!r} dikarepake={dikarepake!r} err={err[:400]!r}")


def main():
    if not JOWO.exists():
        print(f"jowo ora ketemu: {JOWO}")
        return 2
    with tempfile.TemporaryDirectory(prefix="jowo-opt017-") as td:
        tmp = Path(td)

        # --- Ukuran halo + determinisme ---
        kode, err = kompile(tmp, "halo", 'nulis "Halo, Jowo!"\n')
        ukuran = (tmp / "halo").stat().st_size if kode == 0 else -1
        kode2, metu, _ = lakokake([str(tmp / "halo")], cwd=tmp) if kode == 0 else (-1, "", "")
        priksa("halo-ukuran", kode == 0 and kode2 == 0 and metu == "Halo, Jowo!\n"
               and 0 < ukuran < 30000,
               f"ukuran={ukuran} (v0.16.0: 74144) metu={metu!r} err={err[:200]!r}")
        print(f"    ukuran halo: {ukuran} B")
        kode, err = kompile(tmp, "halo2", 'nulis "Halo, Jowo!"\n')
        priksa("determinisme",
               kode == 0 and (tmp / "halo").read_bytes() == (tmp / "halo2").read_bytes(),
               f"err={err[:200]!r}")

        # --- DCE cabang mati: rodata ora digawe ---
        sumber_dce = '''
fungsi f() -> utuh:
    mbalekake 7
    nulis "RODATA_MATI_SAWISE_BALEK_XYZ"

yen salah:
    nulis "RODATA_MATI_YEN_XYZ"
nalika salah:
    nulis "RODATA_MATI_NALIKA_XYZ"
iki a = salah lan f() == 7
iki b = bener utawa f() == 7
iki c = bener lan f() == 7
iki d = salah utawa f() == 7
yen bener:
    nulis "urip", f(), a, b, c, d
liyane:
    nulis "RODATA_MATI_LIYANE_XYZ"
'''
        kode, err = kompile(tmp, "dce", sumber_dce)
        bita = (tmp / "dce").read_bytes() if kode == 0 else b""
        kode2, metu, _ = lakokake([str(tmp / "dce")], cwd=tmp) if kode == 0 else (-1, "", "")
        priksa("dce-cabang-mati",
               kode == 0 and kode2 == 0 and metu == "urip 7 false true true true\n"
               and b"RODATA_MATI" not in bita,
               f"kode={kode} metu={metu!r} err={err[:300]!r}")

        # Hansip tetep mvalidasi cabang mati: jeneng ora dikenal
        # ing cabang mati kudu tetep ditolak.
        kode, err = kompile(tmp, "dce_hansip", '''
yen salah:
    nulis jeneng_ora_ana_xyz
nulis "urip"
''')
        priksa("dce-hansip-tetep-mvalidasi", kode != 0,
               f"kode={kode} err={err[:200]!r}")

        # --- DCE FFI mati: simbol/needed ora ditarik ---
        kode, err = kompile(tmp, "dce_ffi", '''
njero "libmati_xyz_017.so":
    fungsi mati_c(n: utuh32) -> utuh32 simbol "simbol_mati_xyz_017"

yen salah:
    nulis mati_c(1)
nulis "urip ffi"
''')
        bita = (tmp / "dce_ffi").read_bytes() if kode == 0 else b""
        kode2, metu, _ = lakokake([str(tmp / "dce_ffi")], cwd=tmp) if kode == 0 else (-1, "", "")
        priksa("dce-ffi-mati",
               kode == 0 and kode2 == 0 and metu == "urip ffi\n"
               and b"libmati_xyz_017" not in bita
               and b"simbol_mati_xyz_017" not in bita,
               f"kode={kode} metu={metu!r} err={err[:300]!r}")

        # --- DCE gui mati ing Windows: subsystem tetep konsol ---
        kode, err = kompile(tmp, "dce_gui.exe", '''
nganggo gui

yen salah:
    gui.jendela("utama", "Judhul Mati XYZ 017", 800, 600)
nulis "urip gui"
''', target="x86_64-pc-windows-gnu")
        subsystem = -1
        bita = b""
        if kode == 0:
            bita = (tmp / "dce_gui.exe").read_bytes()
            pe = struct.unpack_from("<I", bita, 0x3C)[0]
            subsystem = struct.unpack_from("<H", bita, pe + 4 + 20 + 68)[0]
        priksa("dce-gui-mati-windows",
               kode == 0 and subsystem == 3 and b"Judhul Mati XYZ 017" not in bita,
               f"kode={kode} subsystem={subsystem} err={err[:300]!r}")

        # Target aarch64 tetep kekompile.
        kode, err = kompile(tmp, "halo_arm", 'nulis "Halo, Jowo!"\n',
                            target="aarch64-unknown-linux-musl")
        mesin = -1
        if kode == 0:
            mesin = struct.unpack_from("<H", (tmp / "halo_arm").read_bytes(), 18)[0]
        priksa("target-aarch64", kode == 0 and mesin == 183,
               f"kode={kode} mesin={mesin} err={err[:200]!r}")

        # --- Spesialisasi cithak/dadi_tulisan ---
        kasus(tmp, "cithak-skalar", '''
nulis 0, 1, 0 - 1, 9223372036854775807
nulis dadi_tulisan(0 - 9223372036854775807 - 1)
nulis dadi_tulisan(bener), dadi_tulisan(salah)
nulis bener, salah, "tulisan apa anane"
iki s = "gabung"
nulis s + 42, s + bener, 42 + s
nulis dadi_tulisan(s)
''', '0 1 -1 9223372036854775807\n'
     '-9223372036854775808\n'
     'true false\n'
     'true false tulisan apa anane\n'
     'gabung42 gabungtrue 42gabung\n'
     'gabung\n')

        # --- Tulisan append: alias/snapshot/literal/RHS maca s ---
        kasus(tmp, "tulisan-append", '''
iki s = "wiwit"
iki alias = salinan(s)
s = s + "-tambah"
nulis s, alias
iki f = fungsi () -> tulisan: s
s = s + "-maneh"
nulis f(), s
iki t = "literal-tetep"
iki u = salinan(t)
t = t + "-owah"
nulis t, u, "literal-tetep"
iki v = "abc"
v = v + v
nulis v
iki w = ""
iki i = 0
nalika i < 20000:
    w = w + "abc"
    i = i + 1
nulis dawa(w)
iki x = "kunci-"
iki j = 0
iki gunggunge = 0
nalika j < 1000:
    iki k = x + dadi_tulisan(j)
    gunggunge = gunggunge + dawa(k)
    j = j + 1
nulis gunggunge, x
''', 'wiwit-tambah wiwit\n'
     'wiwit-tambah wiwit-tambah-maneh\n'
     'literal-tetep-owah literal-tetep literal-tetep\n'
     'abcabc\n'
     '60000\n'
     '8890 kunci-\n')

        # --- Peta: urutan/COW/busak massal/kunci heap ---
        kasus(tmp, "peta-017", '''
iki p: peta<utuh, utuh> = {}
iki i = 0
nalika i < 5000:
    lebokake(p, i, i * 2)
    i = i + 1
nulis dawa(p), p[0], p[4999]
iki q = salinan(p)
lebokake(q, 7, 777)
nulis p[7], q[7], dawa(p), dawa(q)
iki j = 0
nalika j < 5000:
    busak(p, j)
    j = j + 1
nulis dawa(p), ana_kunci(p, 7)
lebokake(p, 7, 70)
lebokake(p, 8, 80)
nulis kunci_kabeh(p), p[7], p[8]
iki r: peta<tulisan, dhaptar<utuh>> = {"a": [1, 2], "b": [3]}
nulis busak(r, "a"), dawa(r), r["b"][0]
lebokake(r, "a", [9])
nulis kunci_kabeh(r), r["a"][0]
iki s: peta<bolean, tulisan> = {bener: "ya", salah: "ora"}
nulis s[bener], s[salah], busak(s, bener), dawa(s)
''', '5000 0 9998\n'
     '14 777 5000 5000\n'
     '0 false\n'
     '[7, 8] 70 80\n'
     'true 1 3\n'
     '["b", "a"] 9\n'
     'ya ora true 1\n')

        # --- Regresi cache literal: busak kunci literal ---
        kasus(tmp, "literal-busak", '''
iki p: peta<tulisan, utuh> = {}
lebokake(p, "kunci-literal-017", 1)
nulis busak(p, "kunci-literal-017"), dawa(p)
nulis "kunci-literal-017"
iki s = "kunci-literal-017"
s = s + "-anyar"
nulis s, "kunci-literal-017"
lebokake(p, "kunci-literal-017", 2)
nulis p["kunci-literal-017"], busak(p, "kunci-literal-017")
iki i = 0
nalika i < 1000:
    lebokake(p, "kunci-literal-017", i)
    busak(p, "kunci-literal-017")
    i = i + 1
nulis "kunci-literal-017", dawa(p)
''', 'true 0\n'
     'kunci-literal-017\n'
     'kunci-literal-017-anyar kunci-literal-017\n'
     '2 true\n'
     'kunci-literal-017 0\n')

        # --- Alokasi/dhaptar/cekelan ---
        kasus(tmp, "alokasi-dhaptar-cekelan", '''
wangun Barang:
    jeneng: tulisan
    rega: utuh

iki d: dhaptar<utuh> = []
iki i = 0
nalika i < 100000:
    tambah(d, i)
    i = i + 1
iki gunggunge = 0
iki j = 0
nalika j < dawa(d):
    gunggunge = gunggunge + d[j]
    j = j + 1
nulis dawa(d), gunggunge
iki b = Barang { jeneng: "barang-" + dadi_tulisan(42), rega: 42 }
nulis b.jeneng, b.rega
iki f = fungsi (x: utuh) -> utuh: x * 3 + 1
iki k = 0
iki total = 0
nalika k < 100000:
    total = total + f(k)
    k = k + 1
nulis total
iki g = fungsi (x: utuh) -> utuh: x + 1
g = fungsi (x: utuh) -> utuh: x + 2
nulis g(10)
iki dhasar = 100
iki h = fungsi (x: utuh) -> utuh: x + dhasar
dhasar = 200
nulis h(1), dhasar
''', '100000 4999950000\n'
     'barang-42 42\n'
     '14999950000\n'
     '12\n'
     '101 200\n')

        # --- Regresi rante propagasi IR: nilai konstanta sing
        # padha karo nomer slot entri sabanjure ora oleh
        # dicocogake maneh (temp argumen 5 banjur temp 0). ---
        kasus(tmp, "prop-rante-konstanta", '''
fungsi gabung5(a: utuh, b: utuh, c: utuh, d: utuh, e: utuh) -> utuh:
    mbalekake a * 10000 + b * 1000 + c * 100 + d * 10 + e

fungsi f(x: utuh, y: utuh) -> utuh:
    mbalekake gabung5(x, 5, y, 0, 0)

nulis f(1, 2)
''', '15200\n')

        # --- Trap metu 101 ---
        kode, err = kompile(tmp, "trap", '''
iki a = 9223372036854775807
nulis a + 1
''')
        kode2, metu, err2 = lakokake([str(tmp / "trap")], cwd=tmp) if kode == 0 else (-1, "", "")
        priksa("trap-101", kode == 0 and kode2 == 101,
               f"kompile={kode} metu_kode={kode2} metu={metu!r} err={err2[:200]!r}")

    print(f"optimasi_runtime_017: {CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        for g in GAGAL:
            print(f"  gagal: {g}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
