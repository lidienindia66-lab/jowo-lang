#!/usr/bin/env python3
"""Korpus backend asli Jowo Tahap 1.

Program yang sama dikompile dua kali backend asli: sekali jalur
bawaan (tanpa flag) dan sekali --backend=asli, lalu
stdout/kode keluar/berkas keluaran dibandingkan persis. Kompile
memakai PATH yang hanya berisi jebakan
rustc/cargo/cc/gcc/clang/as/ld (gagal + mencatat bila dipanggil)
untuk membuktikan tidak ada alat luar yang dijalankan; binari
dijalankan dengan lingkungan kosong. aarch64 dikompile silang dan
dijalankan dengan qemu-aarch64 bila ada.

Lakokake: python3 uji/backend_asli_e2e.py
Binari jowo: $JOWO_BIN utawa asil/jowo.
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
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")

gagal = []
lulus = 0


def cathet(jeneng, ok, katrangan=""):
    global lulus
    if ok:
        lulus += 1
        print(f"lulus  {jeneng}")
    else:
        gagal.append(jeneng)
        print(f"GAGAL  {jeneng} {katrangan}")


def lakokake(prentah, cwd, env=None, stdin=b"", wektu=30):
    return subprocess.run(
        prentah, cwd=cwd, env=env, input=stdin,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=wektu,
    )


KASUS = [
    ("halo", 'nulis "halo donya", 1 + 2, 3.5, bener, salah\n', {}),
    ("aritmetika", """
nulis 7 + 3, 7 - 10, 6 * 7, 22 / 7, 22 % 7, -22 / 7, -22 % 7
nulis 1.5 + 2.25, 10.0 / 4.0, 5.5 % 2.0, -5.5 % 2.0
nulis 3 < 4, 3 <= 3, 4 > 5, 4 >= 4, 3 == 3, 3 != 3
nulis bener lan salah, bener utawa salah, ora bener
nulis "a" + "b", "n=" + 42, "x=" + 1.5, "b=" + bener
""", {}),
    ("pecahan-format", """
nulis 0.1 + 0.2, 1.0 / 3.0, 100.0, 0.00001, 2.5, -0.0
iki x = 1.0
kanggo i ing 1 nganti 20:
    x = x * 10.0
nulis x
nulis tulisan_dadi_pecahan("2.5"), tulisan_dadi_pecahan("0.1")
nulis tulisan_dadi_pecahan("1e20"), tulisan_dadi_pecahan("-0.00001")
nulis tulisan_dadi_pecahan("inf"), tulisan_dadi_pecahan("abc")
nulis rakit_tulisan("{:.2} {:.0} {:.0} {:08.3} {:<6}|{:^7}|{:>5}", 2.675, 2.5, 3.5, 3.14159, "ab", "cd", 42)
""", {}),
    ("fungsi-rekursi", """
fungsi fib(n: utuh) -> utuh:
    yen n < 2:
        mbalekake n
    mbalekake fib(n - 1) + fib(n - 2)
fungsi id<T>(x: T) -> T:
    mbalekake x
nulis fib(15), id(1), id("loro"), id(1.5), id(bener)
""", {}),
    ("dhaptar", """
iki d = [3, 1, 2]
tambah(d, 4)
nulis d, dawa(d), d[0], d[3]
iki e = salinan(d)
tambah(e, 9)
nulis d, e
d[1] = 99
nulis d
kanggo x ing d:
    nulis "x", x
nulis owahi_saben([1, 2, 3], fungsi (x: utuh) -> utuh: x * 10)
nulis saring([1, 2, 3, 4], fungsi (x: utuh) -> bolean: x % 2 == 0)
nulis lipet([1, 2, 3], 100, fungsi (a: utuh, x: utuh) -> utuh: a + x)
""", {}),
    ("peta", """
iki p = {"siji": 1, "loro": 2}
lebokake(p, "telu", 3)
nulis p["loro"], jupuk(p, "papat"), ana_kunci(p, "siji")
nulis dawa(kunci_kabeh(p))
busak(p, "siji")
nulis p["loro"], p["telu"], dawa(p)
p["loro"] = 22
nulis p["loro"]
""", {}),
    ("wangun-cara", """
wangun Wong:
    jeneng: tulisan
    umur: utuh
nglakoni Wong:
    fungsi sapa(awake) -> tulisan:
        mbalekake "halo " + awake.jeneng
    fungsi ulang_tahun(&owah awake):
        awake.umur = awake.umur + 1
iki w = Wong { jeneng: "Arin", umur: 20 }
w.ulang_tahun()
nulis w.sapa(), w.umur, w
""", {}),
    ("pamilih-cocogake", """
pamilih Etungan:
    Kosong
    Isi(utuh, tulisan)
iki et = Etungan.Isi(5, "lima")
cocogake et:
    Etungan.Kosong:
        nulis "kosong"
    Etungan.Isi(n, t) yen n > 10:
        nulis "gedhe", n, t
    Etungan.Isi(n, t):
        nulis "isi", n, t
cocogake 3:
    1:
        nulis "siji"
    3:
        nulis "telu"
    _:
        nulis "liya"
""", {}),
    ("asil-mbokmenawa", """
fungsi para(a: utuh, b: utuh) -> asil<utuh, tulisan>:
    yen b == 0:
        mbalekake Kliru("nol")
    mbalekake Kasil(a / b)
fungsi itung() -> asil<utuh, tulisan>:
    iki x = para(20, 4)?
    iki y = para(x, 0)?
    mbalekake Kasil(y)
cocogake para(10, 3):
    Kasil(n):
        nulis "kasil", n
    Kliru(t):
        nulis "kliru", t
cocogake itung():
    Kasil(n):
        nulis "itung", n
    Kliru(t):
        nulis "itung kliru", t
iki a: mbokmenawa<utuh> = Ana(7)
iki b: mbokmenawa<utuh> = OraAna
nulis a, b
""", {}),
    ("cekelan", """
iki basis = 100
iki g = fungsi (x: utuh) -> utuh: x + basis
basis = 1
nulis g(1), basis
fungsi tikel(x: utuh) -> utuh:
    mbalekake x * 2
iki h = tikel
nulis h(21)
iki dhaptar_g = [fungsi (x: utuh) -> utuh: x + 1, fungsi (x: utuh) -> utuh: x + 2]
nulis dhaptar_g[0](10), dhaptar_g[1](10)
""", {}),
    ("jembar-silihan", """
wadah cacah: utuh = 40
wadah jeneng: tulisan = "jowo"
fungsi nambah(x: &owah utuh):
    *x = *x + 1
iki n = 1
nambah(n)
cacah = cacah + 2
nulis n, cacah, jeneng
""", {}),
    ("perulangan", """
kanggo i ing 1 nganti 3:
    nulis "i", i
kanggo x ing ["a", "b"]:
    nulis "x", x
iki total = 0
nalika total < 5:
    total = total + 2
nulis total
yen total == 6:
    nulis "enem"
liyane:
    nulis "dudu enem"
""", {}),
    ("tulisan-builtin", """
nulis dawa("halo"), ngandhut("halo donya", "don"), wiwitan("halo", "ha")
nulis aksara("ABC", 1), potong_tulisan("halo donya", 5, 10)
nulis dadi_tulisan(42), dadi_utuh(3.9), dadi_pecahan(3)
nulis tulisan_dadi_utuh(" 42 "), tulisan_dadi_utuh("abc")
nulis metode("GET /dalane HTTP"), jalur("GET /dalane HTTP")
nulis json_lolos("a\\"b\\nc")
""", {}),
    ("argumen-lingkungan", """
nulis cacah_argumen(), argumen(0), argumen(1), argumen(9)
nulis lingkungan("JOWO_UJI_ASLI"), lingkungan("JOWO_UJI_ILANG")
nulis lingkungan_angka("JOWO_UJI_ANGKA", 9.5)
""", {"args": ["siji", "loro"],
      "env": {"JOWO_UJI_ASLI": "ana", "JOWO_UJI_ANGKA": "2.5"}}),
    ("takon", """
iki jeneng = takon("jeneng? ")
nulis "halo", jeneng
""", {"stdin": b"Arin\r\n"}),
    ("berkas", """
nulis nulis_berkas("asil/cathetan.txt", "isi berkas\\n")
nulis berkas_ana("asil/cathetan.txt"), waca_berkas("asil/cathetan.txt")
nulis nambah_berkas("asil/cathetan.txt", "baris loro\\n")
nulis waca_berkas("asil/cathetan.txt")
nulis waca_berkas("asil/ilang.txt") == ""
""", {"berkas": ["asil/cathetan.txt"]}),
    ("bita", """
cocogake simpen_bita("data.bin", [0, 1, 2, 255]):
    Kasil(n):
        nulis "simpen", n
    Kliru(t):
        nulis "kliru", t
cocogake waca_bita("data.bin"):
    Kasil(b):
        nulis "waca", b
    Kliru(t):
        nulis "kliru", t
cocogake ukuran_berkas("data.bin"):
    Kasil(n):
        nulis "ukuran", n
    Kliru(t):
        nulis "kliru", t
cocogake waca_bita_bageyan("data.bin", 1, 2):
    Kasil(b):
        nulis "bageyan", b
    Kliru(t):
        nulis "kliru", t
cocogake ganti_bita_bageyan("data.bin", 1, 1, [9, 9]):
    Kasil(n):
        nulis "ganti", n
    Kliru(t):
        nulis "kliru", t
cocogake waca_bita("data.bin"):
    Kasil(b):
        nulis "pungkasan", b
    Kliru(t):
        nulis "kliru", t
cocogake waca_bita("ilang.bin"):
    Kasil(b):
        nulis "waca", b
    Kliru(t):
        nulis "kliru", t
""", {"berkas": ["data.bin"]}),
    ("gandhengan-debug", """
nulis (1, "loro", bener), [1, 2], {"a": 1}
nulis dadi_tulisan((1, "loro", bener))
""", {}),
    ("silihan", """
iki jeneng = "Arin"
iki r1 = &jeneng
iki r2 = &jeneng
nulis *r1, *r2, jeneng
iki skor = 10
iki m = &owah skor
*m = 20
nulis skor
wangun Siswa:
    jeneng: tulisan
    biji: utuh
    umur: utuh
iki s = Siswa { jeneng: "Arin", biji: 80, umur: 20 }
iki b = &owah s.biji
iki u = &owah s.umur
*b = *b + 10
*u = *u + 1
nulis s.biji, s.umur
iki d = [1, 2]
tambah(d, dawa(d))
nulis d
iki jeneng_pindhah = pindhah(s.jeneng)
nulis jeneng_pindhah, s.biji
s.jeneng = "Dien"
nulis s.jeneng
""", {}),
    ("watak-gawan", """
watak Sapa:
    fungsi jeneng(awake) -> tulisan
    fungsi sapa(awake) -> tulisan:
        mbalekake "halo " + awake.jeneng()
wangun Wong:
    nama: tulisan
nglakoni Sapa kanggo Wong:
    fungsi jeneng(awake) -> tulisan:
        mbalekake awake.nama
iki w = Wong { nama: "Arin" }
nulis w.sapa()
""", {}),
    ("generik-rekursif", """
wangun Kothak<T>:
    isi: T
pamilih Wit:
    Godhong(utuh)
    Pang(dhaptar<Wit>)
fungsi gunggung(w: Wit) -> utuh:
    cocogake w:
        Wit.Godhong(n):
            mbalekake n
        Wit.Pang(anak):
            iki total = 0
            kanggo a ing anak:
                total = total + gunggung(a)
            mbalekake total
iki k = Kothak { isi: "isi kothak" }
nulis k.isi
iki wit = Wit.Pang([Wit.Godhong(1), Wit.Pang([Wit.Godhong(2), Wit.Godhong(3)])])
nulis gunggung(wit), wit
""", {}),
    ("alokasi-loop", """
iki total = 0
kanggo i ing 1 nganti 20000:
    iki d = [i, i + 1]
    iki t = "teks" + dadi_tulisan(i)
    total = total + dawa(d) + dawa(t)
nulis total
""", {}),
]

GALAT = [
    ("overflow", "nulis 9223372036854775807 + 1\n",
     b"galat: etungan utuh kebak utawa dipara nol"),
    ("para-nol", "iki x = 10\niki y = 0\nnulis x / y\n",
     b"galat: etungan utuh kebak utawa dipara nol"),
    ("sisa-nol", "iki x = 10\niki y = 0\nnulis x % y\n",
     b"galat: etungan utuh kebak utawa dipara nol"),
    ("indeks", "iki d = [1]\nnulis d[5]\n", b"galat: indeks"),
    ("kunci-peta", 'iki p = {"a": 1}\nnulis p["b"]\n',
     b"galat: kunci peta ora ana"),
    # Perbaikan A-09: rekursi sinkron 100 ribu kudu trap
    # terkendali kode 101, dudu segfault tumpukan.
    ("rekursi-jero-100k", """
fungsi jero(n: utuh) -> utuh:
    yen n == 0:
        mbalekake 0
    mbalekake 1 + jero(n - 1)
tulis(jero(100000))
""", b"galat: panggilan fungsi jero banget"),
]


def gawe_jebakan(wadhah):
    jebakan = wadhah / "jebakan"
    jebakan.mkdir()
    cathetan = wadhah / "jebakan.log"
    for jeneng in ["rustc", "cargo", "cc", "gcc", "clang", "as", "ld"]:
        skrip = jebakan / jeneng
        skrip.write_text(
            f'#!/bin/sh\necho "{jeneng} $@" >> "{cathetan}"\nexit 99\n')
        skrip.chmod(0o755)
    return jebakan, cathetan


def priksa_elf(dalan, mesin_dikarepake):
    data = dalan.read_bytes()
    if data[:4] != b"\x7fELF" or data[4] != 2 or data[5] != 1:
        return "dudu ELF64 little-endian"
    mesin = struct.unpack_from("<H", data, 18)[0]
    if mesin != mesin_dikarepake:
        return f"mesin ELF {mesin}, dikarepake {mesin_dikarepake}"
    phoff = struct.unpack_from("<Q", data, 32)[0]
    phentsize = struct.unpack_from("<H", data, 54)[0]
    phnum = struct.unpack_from("<H", data, 56)[0]
    for i in range(phnum):
        jinis, tandha = struct.unpack_from("<II", data, phoff + i * phentsize)
        if jinis == 1 and (tandha & 0x2) and (tandha & 0x1):
            return "ana segmen LOAD sing W+X (dudu W^X)"
        if jinis == 0x6474E551 and (tandha & 0x1):
            return "GNU_STACK bisa dilakokake"
    return None


def main():
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(setel JOWO_BIN/JOWO atau letakkan hasil bootstrap "
              "di asil/jowo)")
        return 1

    with tempfile.TemporaryDirectory(prefix="jowo-backend-asli-") as sauntara:
        oyod = Path(sauntara)
        jebakan, cathetan_jebakan = gawe_jebakan(oyod)
        env_asli = {"PATH": str(jebakan)}

        for jeneng, sumber, pilihan in KASUS:
            wadhah = oyod / jeneng
            (wadhah / "bawaan").mkdir(parents=True)
            (wadhah / "asli").mkdir()
            layang = wadhah / "program.jowo"
            layang.write_text(sumber)
            args = pilihan.get("args", [])
            stdin = pilihan.get("stdin", b"")
            env_program = dict(pilihan.get("env", {}))

            # Jalur bawaan tanpa flag juga memakai PATH jebakan:
            # tidak ada rustc/cargo yang boleh dipanggil.
            asil_bawaan = lakokake(
                [str(JOWO), str(layang), "-o", "program"],
                wadhah / "bawaan", env_asli)
            if asil_bawaan.returncode != 0:
                cathet(jeneng, False,
                       f"kompile bawaan gagal: {asil_bawaan.stderr.decode(errors='replace')[:300]}")
                continue
            mlaku_bawaan = lakokake(
                [str(wadhah / "bawaan" / "program")] + args,
                wadhah / "bawaan", env_program, stdin)

            asil_asli = lakokake(
                [str(JOWO), str(layang), "-o", "program", "--backend=asli"],
                wadhah / "asli", env_asli)
            if asil_asli.returncode != 0:
                cathet(jeneng, False,
                       f"kompile asli gagal: {asil_asli.stderr.decode(errors='replace')[:300]}")
                continue
            # Lingkungan kosong kanggo binari asli (kajaba env kasus).
            mlaku_asli = lakokake(
                [str(wadhah / "asli" / "program")] + args,
                wadhah / "asli", env_program, stdin)
            ok = (mlaku_bawaan.stdout == mlaku_asli.stdout
                  and mlaku_bawaan.returncode == mlaku_asli.returncode)
            katrangan = ""
            if not ok:
                katrangan = (f"bawaan=({mlaku_bawaan.returncode}, {mlaku_bawaan.stdout!r}) "
                             f"asli=({mlaku_asli.returncode}, {mlaku_asli.stdout!r}) "
                             f"stderr-asli={mlaku_asli.stderr!r}")
            for berkas in pilihan.get("berkas", []):
                isi_bawaan = (wadhah / "bawaan" / berkas).read_bytes() \
                    if (wadhah / "bawaan" / berkas).is_file() else None
                isi_asli = (wadhah / "asli" / berkas).read_bytes() \
                    if (wadhah / "asli" / berkas).is_file() else None
                if isi_bawaan != isi_asli:
                    ok = False
                    katrangan += f" berkas {berkas} beda: {isi_bawaan!r} vs {isi_asli!r}"
            cathet(jeneng, ok, katrangan)

        # Regresi satuan wates proses: 1 harus berarti 1 detik di
        # backend asli, bukan 1 milidetik. Proses turu 0,2
        # detik rampung; proses turu 2 detik kena wates 1 detik (-2);
        # wates wektu/bita ing njaba kontrak ditolak -1.
        wadhah = oyod / "proses-wates-detik"
        (wadhah / "bawaan").mkdir(parents=True)
        (wadhah / "asli").mkdir()
        layang = wadhah / "program.jowo"
        layang.write_text(f"""
nganggo sistem
nulis sistem.lakokake("{sys.executable}", ["-c", "import time; time.sleep(0.2)"], "", "", 1, 4096)
nulis sistem.lakokake("{sys.executable}", ["-c", "import time; time.sleep(2)"], "", "", 1, 4096)
nulis sistem.galat_pungkasan()
nulis sistem.lakokake("{sys.executable}", [], "", "", 0, 4096)
nulis sistem.lakokake("{sys.executable}", [], "", "", 3601, 4096)
nulis sistem.lakokake("{sys.executable}", [], "", "", 1, 1023)
nulis sistem.lakokake("{sys.executable}", [], "", "", 1, 16777217)
""")
        asil_kompile = [
            lakokake([str(JOWO), str(layang), "-o", "program"],
                     wadhah / "bawaan", env_asli),
            lakokake([str(JOWO), str(layang), "-o", "program",
                      "--backend=asli"], wadhah / "asli", env_asli),
        ]
        mlaku_proses = []
        suwene_proses = []
        for jeneng_backend in ["bawaan", "asli"]:
            wiwit = time.monotonic()
            mlaku_proses.append(lakokake(
                [str(wadhah / jeneng_backend / "program")],
                wadhah / jeneng_backend, {}))
            suwene_proses.append(time.monotonic() - wiwit)
        # Timeout tidak menambah pesan ke galat_pungkasan
        # (kode -2 adalah tandanya).
        dikarepake_proses = b"0\n-2\n\n-1\n-1\n-1\n-1\n"
        kode_proses = [
            [baris for baris in mlaku.stdout.splitlines()
             if baris in (b"0", b"-2", b"-1")]
            for mlaku in mlaku_proses]
        cathet("proses-wates-detik",
               all(asil.returncode == 0 for asil in asil_kompile)
               and kode_proses[0] == kode_proses[1]
               == [b"0", b"-2", b"-1", b"-1", b"-1", b"-1"]
               and mlaku_proses[0].stdout == dikarepake_proses
               and mlaku_proses[1].stdout == dikarepake_proses
               and all(0.9 <= suwene <= 6.0
                       for suwene in suwene_proses),
               f"suwene={suwene_proses!r} "
               f"bawaan={mlaku_proses[0].stdout!r} "
               f"asli={mlaku_proses[1].stdout!r}")

        # Galat runtime: kode weton 101 lan pesen Jawa.
        for jeneng, sumber, pesen in GALAT:
            wadhah = oyod / f"galat-{jeneng}"
            wadhah.mkdir()
            layang = wadhah / "program.jowo"
            layang.write_text(sumber)
            asil = lakokake(
                [str(JOWO), str(layang), "-o", "program", "--backend=asli"],
                wadhah, env_asli)
            if asil.returncode != 0:
                cathet(f"galat-{jeneng}", False, "kompile asli gagal")
                continue
            mlaku = lakokake([str(wadhah / "program")], wadhah, {})
            cathet(f"galat-{jeneng}",
                   mlaku.returncode == 101 and pesen in mlaku.stderr,
                   f"kode={mlaku.returncode} stderr={mlaku.stderr!r}")

        # Perbaikan A-09 (backend asli wae): drop/decref
        # bersarang 100 ribu rampung tanpa segfault, lan
        # rekursi normal ing ngisor wates tetep mlaku.
        for jeneng, sumber, dikarepake in [
            ("drop-jero-100k", """
wangun Kothak:
    isi: mbokmenawa<dhaptar<Kothak>>
fungsi gawe() -> kosong:
    iki k = Kothak { isi: OraAna }
    kanggo i ing 0 nganti 99999:
        k = Kothak { isi: Ana([k]) }
    tulis("rampung gawe")
gawe()
tulis("rampung")
""", b"rampung gawe\nrampung\n"),
            ("rekursi-normal-10000", """
fungsi jero(n: utuh) -> utuh:
    yen n == 0:
        mbalekake 0
    mbalekake 1 + jero(n - 1)
tulis(jero(10000))
""", b"10000\n"),
        ]:
            wadhah = oyod / jeneng
            wadhah.mkdir()
            layang = wadhah / "program.jowo"
            layang.write_text(sumber)
            asil = lakokake(
                [str(JOWO), str(layang), "-o", "program", "--backend=asli"],
                wadhah, env_asli)
            if asil.returncode != 0:
                cathet(jeneng, False, "kompile asli gagal: "
                       + asil.stderr.decode(errors="replace")[:200])
                continue
            mlaku = lakokake([str(wadhah / "program")], wadhah, {},
                             wektu=60)
            cathet(jeneng,
                   mlaku.returncode == 0
                   and mlaku.stdout == dikarepake,
                   f"kode={mlaku.returncode} stdout={mlaku.stdout!r} "
                   f"stderr={mlaku.stderr[:200]!r}")

        # Deterministik: kompile kaping pindho bita padha persis.
        wadhah = oyod / "deterministik"
        wadhah.mkdir()
        layang = wadhah / "program.jowo"
        layang.write_text(KASUS[3][1])
        lakokake([str(JOWO), str(layang), "-o", "siji", "--backend=asli"],
                 wadhah, env_asli)
        lakokake([str(JOWO), str(layang), "-o", "loro", "--backend=asli"],
                 wadhah, env_asli)
        cathet("deterministik",
               (wadhah / "siji").read_bytes() == (wadhah / "loro").read_bytes())
        masalah = priksa_elf(wadhah / "siji", 62)  # EM_X86_64
        cathet("elf-wx-x86_64", masalah is None, masalah or "")

        # Ora ana rustc/cc/as/ld sing diundang backend asli.
        cathet("ora-exec-piranti-njaba",
               not cathetan_jebakan.exists()
               or cathetan_jebakan.read_text() == "",
               cathetan_jebakan.read_text() if cathetan_jebakan.exists() else "")
        strace = shutil.which("strace")
        if strace:
            asil = lakokake(
                [strace, "-f", "-e", "trace=execve", str(JOWO), str(layang),
                 "-o", "telu", "--backend=asli"], wadhah, env_asli)
            larik_exec = [b for b in asil.stderr.decode(errors="replace").splitlines()
                          if "execve(" in b]
            ala = [b for b in larik_exec
                   if any(f"/{j}" in b or f'"{j}"' in b
                          for j in ["rustc", "cargo", "cc", "gcc", "clang", "as", "ld"])]
            cathet("strace-ora-exec-rustc-cargo", not ala, "; ".join(ala))

        # aarch64: kompile silang + qemu yen ana.
        qemu = shutil.which("qemu-aarch64")
        for jeneng, sumber, pilihan in KASUS[:8]:
            wadhah = oyod / f"aarch64-{jeneng}"
            wadhah.mkdir()
            layang = wadhah / "program.jowo"
            layang.write_text(sumber)
            asil = lakokake(
                [str(JOWO), str(layang), "-o", "program", "--backend=asli",
                 "--target", "aarch64-unknown-linux-gnu"],
                wadhah, env_asli)
            if asil.returncode != 0:
                cathet(f"aarch64-{jeneng}", False,
                       asil.stderr.decode(errors="replace")[:200])
                continue
            masalah = priksa_elf(wadhah / "program", 183)  # EM_AARCH64
            if masalah:
                cathet(f"aarch64-{jeneng}", False, masalah)
                continue
            if not qemu:
                cathet(f"aarch64-{jeneng}-elf", True)
                continue
            mlaku = lakokake([qemu, str(wadhah / "program")], wadhah, {})
            # Bandhingake karo weton x86_64 asli saka kasus sing padha.
            x86 = oyod / jeneng / "asli" / "program"
            mlaku_x86 = lakokake([str(x86)], wadhah, {})
            cathet(f"aarch64-{jeneng}",
                   mlaku.stdout == mlaku_x86.stdout
                   and mlaku.returncode == mlaku_x86.returncode,
                   f"qemu=({mlaku.returncode}, {mlaku.stdout!r}) "
                   f"x86=({mlaku_x86.returncode}, {mlaku_x86.stdout!r})")

        # Panolakan cetha, tanpa binari tiba-tiba.
        panolakan = [
            ("target-windows-msvc", 'nulis "halo"\n',
             ["--backend=asli", "--target", "x86_64-pc-windows-msvc"]),
            ("target-ora-dikenal", 'nulis "halo"\n',
             ["--backend=asli", "--target", "riscv64-unknown-linux-gnu"]),
            ("rust-galat-migrasi", 'nulis "halo"\n',
             ["--backend=asli", "--rust"]),
            ("backend-rust-galat-migrasi", 'nulis "halo"\n',
             ["--backend=rust"]),
            ("backend-ora-dikenal", 'nulis "halo"\n',
             ["--backend=llvm"]),
            # gui backend asli wis didhukung wiwit Tahap 3E v0.10.0,
            # dudu panolakan maneh (diuji tahap3e_e2e).
            ("socket", "iki server = ngrungokake(8080)\nnulis server\n", ["--backend=asli"]),
        ]
        for jeneng, sumber, bendera in panolakan:
            wadhah = oyod / f"tolak-{jeneng}"
            wadhah.mkdir()
            layang = wadhah / "program.jowo"
            layang.write_text(sumber)
            asil = lakokake(
                [str(JOWO), str(layang), "-o", "program"] + bendera,
                wadhah, env_asli)
            migrasi = jeneng.endswith("galat-migrasi")
            cathet(f"tolak-{jeneng}",
                   asil.returncode != 0 and not (wadhah / "program").exists()
                   and (not migrasi
                        or b"sudah dihapus pada Jowo v0.34.0" in asil.stderr),
                   f"kode={asil.returncode} stderr={asil.stderr.decode(errors='replace')[:200]}")

        # Hansip tetep gerbang ing backend asli.
        wadhah = oyod / "bosok"
        wadhah.mkdir()
        layang = wadhah / "program.jowo"
        layang.write_text("iki d = [1, 2]\niki e = d\ntambah(e, 9)\nnulis dawa(d)\n")
        asil = lakokake(
            [str(JOWO), str(layang), "-o", "program", "--backend=asli"],
            wadhah, env_asli)
        cathet("hansip-gerbang",
               asil.returncode != 0
               and b"Bosok! Kode mu bosok!" in asil.stderr
               and not (wadhah / "program").exists(),
               asil.stderr.decode(errors="replace")[:200])

    print(f"\nbackend asli: {lulus} lulus, {len(gagal)} gagal")
    if gagal:
        print("gagal:", ", ".join(gagal))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
