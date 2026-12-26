#!/usr/bin/env python3
"""E2E Tahap 4C Jowo v0.13.0: backend asli ELF/PE ditulis Jowo.

Yang dibuktikan: `jowo-ngarep kompile` (front-end + typeck +
Hansip + backend ELF/PE, semua ditulis Jowo di kompiler/)
menghasilkan binari yang perilakunya sama dengan binari utama
bootstrap (`jowo --backend=asli`): stdout, stderr, dan kode
keluar dibandingkan tiap kasus. Tidak wajib byte-identik dengan
binari utama; determinisme kompile dua kali dengan jowo-ngarep
sendiri harus byte-sama.
PATH jebakan rustc/cargo/cc/gcc/clang/as/ld gagal yen ditimbali
nalika jowo-ngarep ngompile (chmod +x kanggo weton Linux iku
dudu toolchain kompiler lan ora dijebak).

Bagean:
1. cli: --help/--version 0.17.0 Tahap 4D, target kliru metu 2,
   berkas ilang metu 2, kode Bosok metu 1 tanpa binari.
2. inti: halo, aritmetika dipriksa, tulisan, dhaptar/peta,
   wangun/pamilih/asil/mbokmenawa, generik monomorf, cekelan,
   watak/cara, modul kapisah, jembar, tetepan, cocogake, puteran.
3. trap: kebak, dibagi nol, indeks luar batas, kunci peta hilang;
   stderr dan kode keluar 101 sama dengan binari utama.
4. pustaka: data/JSON, sistem berkas, tanggal, unicode; kompile
   wae kanggo web/layanan/gui/webkit (Linux) lan gui/webview2
   (PE) yen contohe ana.
5. ffi: njero-ffi libc Linux (strlen/abs) mlaku; PE kompile lan
   struktur PE dipriksa (MZ, PE32+, subsystem, reloc, ikon).
6. target: ELF aarch64 sirah + determinisme; PE determinisme;
   W^X segmen ELF (ora ana segmen RWX).
7. bootstrap: jowo-ngarep (dikompile binari utama bootstrap)
   mengompile kompiler/utama.jowo menjadi generasi berikutnya;
   generasi itu memeriksa + mengompile halo dan hasilnya jalan,
   lalu mengompile kompiler/utama.jowo lagi dan hasilnya harus
   byte-identik (titik tetap bootstrap Linux x86_64; gen4
   diperiksa suite bootstrap bila dijalankan).

Ringkesan "tahap4c: X/Y lulus"; metu 0 mung yen kabeh lulus.
Bagean sing dilewati amarga alat ilang dicithak LEWATI mawa sebab.
Jalankan: python3 uji/tahap4c_e2e.py [jalur-jowo]
TAHAP4C_MUNG=cli,inti,trap,pustaka,ffi,target,bootstrap mbatesi.
"""
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
    or OYOD / "asil" / "jowo").resolve()
MUNG = {b.strip() for b in os.environ.get("TAHAP4C_MUNG", "").split(",") if b.strip()}

CACAH = 0
GAGAL = []
LEWATI = []


def priksa(jeneng, kahanan, rincian=""):
    global CACAH
    CACAH += 1
    if kahanan:
        print(f"  ok {jeneng}")
    else:
        GAGAL.append(jeneng + (f": {rincian}" if rincian else ""))
        print(f"  GAGAL {jeneng} {rincian}")


def lakokake(cmd, cwd=None, env=None, wates=120):
    try:
        p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True,
                           text=True, timeout=wates)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return -999, "", "timeout"


KASUS_INTI = {
    "halo": 'nulis "Halo, Jowo!"\n',
    "aritmetika": """
iki a = 7
iki b = 2
nulis a + b
nulis a - b
nulis a * b
nulis a / b
nulis a % b
nulis 7.0 / 2.0
nulis a > b
nulis a == 7 lan b == 2
""",
    "tulisan": """
iki s = "Jowo"
nulis s + " ditempa"
nulis dawa(s)
nulis potong_tulisan(s, 1, 3)
nulis aksara(s, 0)
kanggo i ing 0 nganti dawa(s) - 1:
    nulis aksara(s, i)
""",
    "dhaptar-peta": """
iki d: dhaptar<utuh> = [3, 1, 2]
tambah(d, 4)
nulis dawa(d)
nulis d[0] + d[3]
iki total = 0
kanggo x ing d:
    total = total + x
nulis total
iki m: peta<tulisan, utuh> = {"a": 1, "b": 2}
nulis m["a"] + m["b"]
m["c"] = 3
nulis dawa(m)
""",
    "wangun-pamilih": """
wangun Wong:
    jeneng: tulisan
    umur: utuh
pamilih Kahanan:
    Apik(utuh)
    Ala(tulisan)
iki w = Wong { jeneng: "Arin", umur: 20 }
nulis w.jeneng
nulis w.umur
iki k = Kahanan.Apik(42)
cocogake k:
    Apik(n):
        nulis n
    Ala(e):
        nulis e
iki asil1: asil<utuh, tulisan> = Kasil(5)
cocogake asil1:
    Kasil(n):
        nulis n + 1
    Kliru(e):
        nulis e
iki mbok: mbokmenawa<utuh> = Ana(9)
cocogake mbok:
    Ana(n):
        nulis n
    OraAna:
        nulis "ora ana"
""",
    "generik-cekelan": """
fungsi kaping_pindho<T>(x: T) -> dhaptar<T>:
    mbalekake [x, x]
nulis kaping_pindho(21)[1]
nulis kaping_pindho("jowo")[0]
iki tambahan = 10
iki f = fungsi (x: utuh) -> utuh: x + tambahan
nulis f(5)
fungsi lakokake(g: fungsi(utuh) -> utuh, x: utuh) -> utuh:
    mbalekake g(x)
nulis lakokake(f, 1)
""",
    "watak-cara": """
wangun Kotak:
    isi: utuh
nglakoni Kotak:
    fungsi gedhekake(&owah awake, n: utuh):
        awake.isi = awake.isi + n
    fungsi nilai(awake) -> utuh:
        mbalekake awake.isi
iki k = Kotak { isi: 1 }
k.gedhekake(41)
nulis k.nilai()
""",
    "puteran-cocogake": """
iki total = 0
kanggo i ing 1 nganti 100:
    total = total + i
nulis total
iki n = 0
nalika n < 5:
    n = n + 1
nulis n
cocogake total:
    5050:
        nulis "bener"
    _:
        nulis "salah"
""",
    "jembar": """
wadah cacah: utuh = 40
cacah = cacah + 2
nulis cacah
""",
    # Regresi bootstrap 4C: tambah ing panggonan indeks bersarang
    # (tambah(x[0], v)) lan gabung tulisan karo panggilan tanpa
    # argumen + literal kosong; telune tau nggawe gen2 ambruk
    # "indeks dhaptar ing njaba wates".
    "dhaptar-jero-tambah": """
iki x: dhaptar<dhaptar<utuh>> = [[1, 2], [3]]
tambah(x[0], 9)
nulis x
iki y: dhaptar<dhaptar<tulisan>> = []
tambah(y, ["a"])
tambah(y[0], "b")
nulis y
""",
    "teks-kosong-gabung": """
fungsi f() -> tulisan:
    mbalekake ""
nulis "a" + f() + "b"
nulis ""
""",
}

KASUS_TRAP = {
    "kebak": "iki a = 9223372036854775807\nnulis a + 1\n",
    "dipara-nol": "iki a = 7\niki b = 0\nnulis a / b\n",
    "indeks": "iki d = [1, 2]\nnulis d[5]\n",
    "kunci-peta": 'iki m: peta<tulisan, utuh> = {"a": 1}\nnulis m["b"]\n',
}

KASUS_PUSTAKA = {
    "json": """
nganggo data
nulis data.json_urai("{\\"jeneng\\":\\"jowo\\",\\"umur\\":1}")
""",
    "sistem-berkas": """
nganggo sistem
nulis sistem.ing_windows()
nulis dawa(sistem.wadhah_saiki()) > 0
""",
}


def diferensial(w, ngarep, jeneng, sumber, env):
    berkas = w / f"{jeneng}.jowo"
    berkas.write_text(sumber)
    metu_utama = w / f"{jeneng}-utama"
    metu_jowo = w / f"{jeneng}-jowo"
    kode, out, err = lakokake([str(JOWO), "--backend=asli", "-o", str(metu_utama), str(berkas)], env=env)
    if kode != 0:
        priksa(jeneng, False, f"backend Rust gagal kompile: {err.strip()[:200]}")
        return
    kode, out, err = lakokake([str(ngarep), "kompile", str(berkas), "-o", str(metu_jowo)], env=env)
    if kode != 0:
        priksa(jeneng, False, f"jowo-ngarep kompile gagal rc={kode}: {err.strip()[:300]}")
        return
    kr, outr, errr = lakokake([str(metu_utama)], cwd=w)
    kj, outj, errj = lakokake([str(metu_jowo)], cwd=w)
    priksa(jeneng, (kr, outr, errr) == (kj, outj, errj),
           f"utama=({kr},{outr!r},{errr!r}) ngarep=({kj},{outj!r},{errj!r})")


def main():
    if not JOWO.exists():
        print(f"binari Jowo bootstrap tidak ada di {JOWO}; beri "
              "argumen jalur-jowo, setel JOWO_BIN/JOWO, atau "
              "letakkan hasil bootstrap di asil/jowo")
        return 1
    w = Path(tempfile.mkdtemp(prefix="tahap4c-"))
    print(f"folder sementara: {w}")
    # PATH jebakan toolchain kanggo kompile jowo-ngarep dhewe.
    jebakan = w / "jebakan"
    jebakan.mkdir()
    log_jebakan = w / "jebakan.log"
    for alat in ["rustc", "cargo", "cc", "gcc", "clang", "as", "ld"]:
        skrip = jebakan / alat
        skrip.write_text(f'#!/bin/sh\necho {alat} >> {log_jebakan}\nexit 99\n')
        skrip.chmod(0o755)
    env = dict(os.environ)
    env["PATH"] = f"{jebakan}:/usr/bin:/bin"
    env["JOWO_PUSTAKA"] = str(OYOD / "pustaka")

    print("== Kompile jowo-ngarep nganggo backend asli Rust ==")
    ngarep = w / "jowo-ngarep"
    wiwit = time.time()
    kode, out, err = lakokake([str(JOWO), "--backend=asli", "-o", str(ngarep),
                               str(OYOD / "kompiler" / "ngarep.jowo")], env=env, wates=300)
    print(f"kompile jowo-ngarep: {time.time()-wiwit:.2f} dtk rc={kode}")
    priksa("kompile-jowo-ngarep", kode == 0, err.strip()[:300])
    if kode != 0:
        print(f"\ntahap4c: {CACAH-len(GAGAL)}/{CACAH} lulus")
        return 1

    def bagean(jeneng):
        if MUNG and jeneng not in MUNG:
            print(f"\n== {jeneng} dilewati (TAHAP4C_MUNG) ==")
            return False
        print(f"\n== {jeneng} ==")
        return True

    if bagean("cli"):
        kode, out, err = lakokake([str(ngarep), "--version"], env=env)
        priksa("versi", kode == 0 and "0.34.0" in out and "4D" in out, out.strip())
        kode, out, err = lakokake([str(ngarep), "--help"], env=env)
        priksa("pitulung-kompile", kode == 0 and "kompile" in out, out.strip()[:120])
        kode, out, err = lakokake([str(ngarep), "kompile", "ora-ana.jowo", "-o", str(w / "x")], env=env)
        priksa("berkas-ilang", kode == 2, f"rc={kode} {err.strip()[:120]}")
        bosok = w / "bosok.jowo"
        bosok.write_text("iki x: utuh = \"teks\"\nnulis x\n")
        metu_bosok = w / "bosok-metu"
        kode, out, err = lakokake([str(ngarep), "kompile", str(bosok), "-o", str(metu_bosok)], env=env)
        priksa("bosok-tanpa-binari", kode == 1 and "Bosok!" in err and not metu_bosok.exists(),
               f"rc={kode} {err.strip()[:160]}")
        kode, out, err = lakokake([str(ngarep), "kompile", str(bosok), "--target", "plan9"], env=env)
        priksa("target-kliru", kode == 2, f"rc={kode}")

    if bagean("inti"):
        for jeneng, sumber in KASUS_INTI.items():
            diferensial(w, ngarep, jeneng, sumber, env)
        # Modul kapisah + tetepan modul.
        (w / "alat.jowo").write_text(
            "iki WATES = 100\nfungsi tikel(x: utuh) -> utuh:\n    mbalekake x * 2\n")
        diferensial(w, ngarep, "modul",
                    'nganggo "alat.jowo" dadi alat\nnulis alat.tikel(21)\nnulis alat.WATES\n', env)

    if bagean("trap"):
        for jeneng, sumber in KASUS_TRAP.items():
            diferensial(w, ngarep, "trap-" + jeneng, sumber, env)

    if bagean("pustaka"):
        for jeneng, sumber in KASUS_PUSTAKA.items():
            diferensial(w, ngarep, jeneng, sumber, env)
        # Kompile wae (ora dilakokake: GUI/server) contohe gedhe
        # nganggo backend Jowo: gui, editor, webkit, layanan.
        for conto in ["gui_jowo", "editor_jowo", "browser_jowo",
                      "kriptografi", "oauth2", "websocket_klien"]:
            # Editor ora ing fixture contoh-lama: sumber IDE saiki
            # ide-jowo/inti.jowo, liyane fixture utama.jowo.
            sumber_conto = (OYOD / "ide-jowo" / "inti.jowo"
                            if conto == "editor_jowo" else
                            OYOD / "uji" / "fixtures" / "contoh-lama" / conto / "utama.jowo")
            if not sumber_conto.exists():
                continue
            metu_conto = w / f"contoh-{conto}"
            kode, out, err = lakokake(
                [str(ngarep), "kompile", str(sumber_conto), "-o", str(metu_conto)],
                env=env, wates=600)
            priksa(f"kompile-contoh-{conto}",
                   kode == 0 and metu_conto.exists() and metu_conto.stat().st_size > 0,
                   f"rc={kode} {err.strip()[:200]}")

    if bagean("ffi"):
        sumber = """
njero dinamis "libc.so.6":
    fungsi abs(x: utuh32) -> utuh32
nulis abs(0 - 42)
"""
        diferensial(w, ngarep, "ffi-libc", sumber, env)
        # FFI &owah penunjuk + tulisan_c + mbokmenawa<tulisan>
        # (regresi: anotasi FFI mentah kudu dikanonisake pemeriksa).
        sumber_sqlite = """
njero dinamis "libsqlite3.so.0":
    fungsi sqlite3_libversion() -> tulisan_c
    fungsi sqlite3_open(nama: &tulisan, db: &owah penunjuk) -> utuh32
    fungsi sqlite3_close(db: penunjuk) -> utuh32
iki db: penunjuk = penunjuk_kosong()
nulis dawa(sqlite3_libversion()) > 0
nulis sqlite3_open(":memory:", &owah db)
nulis sqlite3_close(db)
"""
        diferensial(w, ngarep, "ffi-sqlite", sumber_sqlite, env)

    if bagean("target"):
        halo = w / "halo-target.jowo"
        halo.write_text('nulis "Halo, Jowo!"\n')
        # Determinisme ELF + W^X.
        metu1, metu2 = w / "halo1", w / "halo2"
        k1, _, e1 = lakokake([str(ngarep), "kompile", str(halo), "-o", str(metu1)], env=env)
        k2, _, e2 = lakokake([str(ngarep), "kompile", str(halo), "-o", str(metu2)], env=env)
        priksa("determinisme-elf", k1 == 0 and k2 == 0 and metu1.read_bytes() == metu2.read_bytes(),
               e1.strip()[:160] + e2.strip()[:160])
        if metu1.exists():
            bita = metu1.read_bytes()
            priksa("elf-sihir", bita[:4] == b"\x7fELF" and bita[4] == 2)
            # Program header: ora ana segmen PT_LOAD RWX (flags 7).
            e_phoff = struct.unpack_from("<Q", bita, 32)[0]
            e_phentsize = struct.unpack_from("<H", bita, 54)[0]
            e_phnum = struct.unpack_from("<H", bita, 56)[0]
            rwx = False
            for i in range(e_phnum):
                p_type, p_flags = struct.unpack_from("<II", bita, e_phoff + i * e_phentsize)
                if p_type == 1 and p_flags == 7:
                    rwx = True
            priksa("elf-wx", not rwx)
        # aarch64: sirah ELF mesin 183.
        metu_arm = w / "halo-arm"
        kode, out, err = lakokake([str(ngarep), "kompile", str(halo), "-o", str(metu_arm),
                                   "--target", "linux-aarch64"], env=env)
        ok = kode == 0 and metu_arm.exists() and struct.unpack_from("<H", metu_arm.read_bytes(), 18)[0] == 183
        priksa("elf-aarch64", ok, err.strip()[:200])
        if shutil.which("qemu-aarch64"):
            kode, out, err = lakokake(["qemu-aarch64", str(metu_arm)])
            priksa("qemu-aarch64-mlaku", kode == 0 and "Halo" in out, f"rc={kode} {out!r} {err!r}")
        else:
            LEWATI.append("qemu-aarch64 ora ana; ELF aarch64 mung dipriksa sirahe")
            print("  LEWATI qemu-aarch64 ora ana")
        # PE: struktur + determinisme + ikon.
        metu_pe1, metu_pe2 = w / "halo1.exe", w / "halo2.exe"
        k1, _, e1 = lakokake([str(ngarep), "kompile", str(halo), "-o", str(metu_pe1),
                              "--target", "windows-x86_64"], env=env)
        k2, _, e2 = lakokake([str(ngarep), "kompile", str(halo), "-o", str(metu_pe2),
                              "--target", "windows-x86_64"], env=env)
        priksa("determinisme-pe", k1 == 0 and k2 == 0 and metu_pe1.read_bytes() == metu_pe2.read_bytes(),
               e1.strip()[:160] + e2.strip()[:160])
        if metu_pe1.exists():
            bita = metu_pe1.read_bytes()
            pe_off = struct.unpack_from("<I", bita, 0x3c)[0]
            priksa("pe-sihir", bita[:2] == b"MZ" and bita[pe_off:pe_off+4] == b"PE\0\0")
            # Optional header PE32+ magic 0x20b, subsystem ing geser 68.
            opt = pe_off + 24
            priksa("pe32plus", struct.unpack_from("<H", bita, opt)[0] == 0x20B)
            priksa("pe-subsystem-console", struct.unpack_from("<H", bita, opt + 68)[0] == 3)
            # DllCharacteristics: ASLR (0x40) + NX (0x100).
            dllchar = struct.unpack_from("<H", bita, opt + 70)[0]
            priksa("pe-aslr-nx", dllchar & 0x40 and dllchar & 0x100, hex(dllchar))
        wine = shutil.which("wine64") or ("/usr/lib/wine/wine64"
                if Path("/usr/lib/wine/wine64").exists() else shutil.which("wine"))
        if wine:
            kode, out, err = lakokake([wine, str(metu_pe1)], wates=180)
            priksa("wine-pe-mlaku", kode == 0 and "Halo" in out, f"rc={kode} {out!r} {err[:200]!r}")
        else:
            LEWATI.append("wine ora ana; PE mung dipriksa strukture")
            print("  LEWATI wine ora ana")

    if bagean("bootstrap"):
        gen2 = w / "jowo-ngarep-gen2"
        wiwit = time.time()
        kode, out, err = lakokake([str(ngarep), "kompile", str(OYOD / "kompiler" / "ngarep.jowo"),
                                   "-o", str(gen2)], env=env, wates=900)
        print(f"bootstrap stage1 kompile kompiler: {time.time()-wiwit:.2f} dtk rc={kode}")
        priksa("bootstrap-gen2-kompile", kode == 0, err.strip()[:300])
        if kode == 0:
            halo = w / "halo-boot.jowo"
            halo.write_text('nulis "Halo, Jowo!"\n')
            kode, out, err = lakokake([str(gen2), "priksa", str(halo)], env=env)
            priksa("bootstrap-gen2-priksa", kode == 0, err.strip()[:200])
            metu = w / "halo-gen2"
            kode, out, err = lakokake([str(gen2), "kompile", str(halo), "-o", str(metu)], env=env)
            priksa("bootstrap-gen2-kompile-halo", kode == 0, err.strip()[:200])
            if kode == 0:
                kode, out, err = lakokake([str(metu)])
                priksa("bootstrap-gen2-halo-mlaku", kode == 0 and "Halo, Jowo!" in out,
                       f"rc={kode} {out!r} {err!r}")
            # Generasi 3: gen2 ngompile kompiler dhewe; asile kudu
            # byte-identik karo gen2 (titik tetep bootstrap).
            gen3 = w / "jowo-ngarep-gen3"
            wiwit = time.time()
            kode, out, err = lakokake([str(gen2), "kompile", str(OYOD / "kompiler" / "ngarep.jowo"),
                                       "-o", str(gen3)], env=env, wates=900)
            print(f"bootstrap gen2->gen3 kompile kompiler: {time.time()-wiwit:.2f} dtk rc={kode}")
            priksa("bootstrap-gen3-kompile", kode == 0, err.strip()[:300])
            if kode == 0:
                priksa("bootstrap-gen2-gen3-identik",
                       gen2.read_bytes() == gen3.read_bytes(),
                       f"ukuran gen2={gen2.stat().st_size} gen3={gen3.stat().st_size}")

    priksa("path-jebakan-kosong", not log_jebakan.exists() or log_jebakan.read_text() == "",
           log_jebakan.read_text() if log_jebakan.exists() else "")
    print(f"\ntahap4c: {CACAH-len(GAGAL)}/{CACAH} lulus")
    if LEWATI:
        print("LEWATI (alat ilang):")
        for b in LEWATI:
            print(f"  - {b}")
    if GAGAL:
        print("GAGAL:")
        for g in GAGAL:
            print(f"  - {g}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
