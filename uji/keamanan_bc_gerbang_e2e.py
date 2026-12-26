#!/usr/bin/env python3
"""Regresi gerbang B-01, B-04, dan C-04 Jowo v0.38.0.

Tindak lanjut audit Hansip/FFI v0.32.0
(~/workspace/audit-hansip-ffi-0.32.0/):

- B-01: urutan tandha tak kanonis seperti
  ``bebarengan aman fungsi`` dan ``bebarengan bebaya fungsi``
  dulu diterima tetapi tandha aman/bebayanya hilang diam-diam.
  Sekarang urutan kanonisnya tunggal (publik, aman/bebaya,
  warisan, bebarengan) dan urutan lain ditolak Hansip dengan
  pesan "urutan tandha" + Ndandani. Urutan kanonis tetap
  menegakkan semantik aman/bebaya seperti sebelumnya.
- B-04: jalur ``modul._privat`` dulu bisa dipanggil langsung
  lintas berkas (mis. ``laras._cilik``). Sekarang nama berawalan
  "_" hanya hidup di berkas/modul pemiliknya pada semua jalur
  resolusi: panggilan, nilai, alias ``dadi``, tetep, konstruksi
  dan jinising wangun/pamilih, makro, dan segmen modul sebaris.
  Re-export ater (``dadi _``/``dadi x_``) tetap menyaringnya.
  Definisi hasil generate ekspansi (pembungkus abstrak, wangun
  kahanan generator) dikecualikan lewat penanda internal, bukan
  ejaan nama, jadi ``__jowo_palsu`` buatan pengguna tetap privat.
- C-04: klasifikasi builtin penunjuk/FFI per nama di registry
  kanonis ``registry/builtin.tsv``. Hanya ``penunjuk_kosong``
  dan ``penunjuk_ana`` yang Aman (jinak terbukti: membuat
  penunjuk kosong dan membandingkannya dengan kosong, tanpa
  membaca memori atau membocorkan alamat). Semua builtin
  penunjuk/FFI lain, termasuk ``penunjuk_saka_utuh(0)``,
  ``utuh_saka_penunjuk``, ``ffi_bali_aktif``, ``ffi_batal_bali``,
  ``ffi_galat_pungkasan``, dan ``ffi_daftar_bali``, adalah
  Bebaya bertaint aman: ditolak di dalam ``aman`` dan di luar
  blok ``bebaya``.

Cara menjalankan (binari yang diuji harus binari hasil bangun
ulang dari source yang berubah, bukan binari rilis lama):

    python3 uji/keamanan_bc_gerbang_e2e.py [jalur-jowo]
    JOWO_BIN=/tmp/bc1-bangun/jowo python3 uji/keamanan_bc_gerbang_e2e.py

Binari: argumen pertama, $JOWO_BIN, $JOWO, atau asil/jowo.
Kasus negatif wajib ditolak Hansip (``jowo priksa``) dengan
"Bosok! Kode mu bosok!" dan Ndandani yang relevan; kontrol
positif wajib lolos Hansip dan, untuk kasus penting, dikompile
serta dijalankan dengan keluaran persis.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
BINARI = Path(sys.argv[1] if len(sys.argv) > 1 else
              os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or
              OYOD / "asil" / "jowo")

GAGAL = []
JUMLAH = 0


def catat(nama, lulus, katerangan=""):
    global JUMLAH
    JUMLAH += 1
    print(("OK  " if lulus else "GAGAL ") + nama +
          ("" if lulus else f"  {katerangan}"))
    if not lulus:
        GAGAL.append(nama)


def lakokake(args, cwd, timeout=60):
    try:
        p = subprocess.run(args, cwd=cwd, capture_output=True,
                           text=True, timeout=timeout)
        return p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        return -99, "timeout"


def kasus(nama, jenis, sumber, tambahan=None, wajib=None,
          dikarepake=None):
    """jenis: tolak | hansip | jalan."""
    with tempfile.TemporaryDirectory() as tmp:
        oyod = Path(tmp)
        for jeneng, isi in (tambahan or {}).items():
            (oyod / jeneng).write_text(isi)
        utama = oyod / "utama.jowo"
        utama.write_text(sumber)
        if jenis == "jalan":
            exe = oyod / "utama-bin"
            rc, metu = lakokake([str(BINARI), str(utama), "-o", str(exe)],
                                oyod)
            if rc != 0:
                catat(nama, False, f"kompile rc={rc}: {metu[:400]}")
                return
            rc, metu = lakokake([str(exe)], oyod, timeout=15)
            catat(nama, rc == 0 and metu == dikarepake,
                  f"rc={rc} metu={metu!r} dikarepake={dikarepake!r}")
            return
        rc, metu = lakokake([str(BINARI), "priksa", str(utama)], oyod)
        if jenis == "hansip":
            catat(nama, rc == 0, f"rc={rc}: {metu[:400]}")
            return
        # tolak: wajib Bosok + Ndandani + semua substring wajib.
        kurang = [s for s in (wajib or []) if s not in metu]
        catat(nama,
              rc != 0 and "Bosok! Kode mu bosok!" in metu
              and "Ndandani" in metu and not kurang,
              f"rc={rc} kurang={kurang}: {metu[:400]}")


STRLEN = '''\
njaba "libc.so.6":
    fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"
'''

# ---------------- B-01: urutan tandha ----------------

kasus("B-01 bebarengan aman ditolak urutan", "tolak", STRLEN + '''\
bebarengan fungsi kerja() -> utuh:
    bebaya:
        mbalekake strlen_c("halo Jowo")
bebarengan aman fungsi utama() -> utuh:
    mbalekake ngenteni kerja()
nulis lakokake_bebarengan(utama())
''', wajib=["urutan tandha", "aman bebarengan"])
kasus("B-01 bebarengan bebaya ditolak urutan", "tolak", STRLEN + '''\
bebarengan bebaya fungsi kerja() -> utuh:
    mbalekake strlen_c("halo Jowo")
nulis lakokake_bebarengan(kerja())
''', wajib=["urutan tandha"])
kasus("B-01 aman bebarengan awak bebaya tetap ditolak", "tolak",
      STRLEN + '''\
bebarengan fungsi kerja() -> utuh:
    bebaya:
        mbalekake strlen_c("halo Jowo")
aman bebarengan fungsi utama() -> utuh:
    mbalekake ngenteni kerja()
nulis lakokake_bebarengan(utama())
''', wajib=["ora kabukten aman"])
kasus("B-01 bebaya bebarengan di luar bebaya ditolak", "tolak",
      STRLEN + '''\
bebaya bebarengan fungsi kerja() -> utuh:
    mbalekake strlen_c("halo Jowo")
nulis lakokake_bebarengan(kerja())
''', wajib=["bebaya"])
kasus("B-01 bebaya bebarengan di dalam bebaya jalan", "jalan",
      STRLEN + '''\
bebaya bebarengan fungsi kerja() -> utuh:
    mbalekake strlen_c("halo Jowo")
bebaya:
    nulis lakokake_bebarengan(kerja())
''', dikarepake="9\n")
kasus("B-01 aman bebarengan murni jalan", "jalan", '''\
aman bebarengan fungsi utama() -> utuh:
    ngenteni turu_milidhetik(1)
    mbalekake 40 + 2
nulis lakokake_bebarengan(utama())
''', dikarepake="42\n")
kasus("B-01 publik aman bebarengan jalan", "jalan", '''\
publik aman bebarengan fungsi utama() -> utuh:
    mbalekake 42
nulis lakokake_bebarengan(utama())
''', dikarepake="42\n")
kasus("B-01 publik bebaya bebarengan di luar bebaya ditolak",
      "tolak", STRLEN + '''\
publik bebaya bebarengan fungsi kerja() -> utuh:
    mbalekake strlen_c("halo Jowo")
nulis lakokake_bebarengan(kerja())
''', wajib=["bebaya"])
for jeneng, sumber in [
        ("aman publik", "aman publik fungsi f() -> utuh:\n"
         "    mbalekake 1\nnulis f()\n"),
        ("bebaya publik", "bebaya publik fungsi f() -> utuh:\n"
         "    mbalekake 1\nnulis f()\n"),
        ("bebarengan publik",
         "bebarengan publik fungsi f() -> utuh:\n"
         "    mbalekake 1\nnulis f()\n"),
        ("warisan publik cara",
         "watak W:\n    warisan publik fungsi m(awake) -> utuh\n"),
        ("bebarengan warisan cara",
         "watak W:\n    bebarengan warisan fungsi m(awake) -> utuh\n"),
        ("warisan aman cara",
         "watak W:\n    warisan aman fungsi m(awake) -> utuh\n"),
        ("bebarengan aman njaba",
         'njaba "libc.so.6":\n'
         '    bebarengan aman fungsi abs_c(x: utuh32) -> utuh32'
         ' simbol "abs"\nnulis 1\n'),
        ("bebarengan aman generator",
         "bebarengan aman fungsi angka() -> ngasilake<utuh>:\n"
         "    ngasilake 1\nnulis 1\n"),
]:
    kasus(f"B-01 urutan {jeneng} ditolak", "tolak", sumber,
          wajib=["urutan tandha"])
kasus("B-01 tandha ganda ditolak", "tolak", '''\
aman aman fungsi f() -> utuh:
    mbalekake 1
nulis f()
''', wajib=["kaping pindho"])
kasus("B-01 aman bebaya bersamaan ditolak", "tolak", '''\
aman bebaya fungsi f() -> utuh:
    mbalekake 1
nulis f()
''', wajib=["ora oleh aman lan bebaya"])
kasus("B-01 aman warisan cara jalan", "jalan", '''\
abstrak wangun Kewan:
    publik jeneng: tulisan
    aman fungsi sapa(awake) -> tulisan:
        mbalekake "Halo, " + awake.jeneng
wangun Kucing warisan Kewan:
    swara_kucing: tulisan
nglakoni Kucing:
    aman warisan fungsi sapa(awake) -> tulisan:
        mbalekake "Meong, " + awake.jeneng
iki milo = Kucing { jeneng: "Milo", swara_kucing: "meong" }
nulis milo.sapa()
''', dikarepake="Meong, Milo\n")
for jeneng, sumber in [
        ("aman makro", "aman makro gawe():\n    nulis 1\ngawe!()\n"),
        ("bebarengan makro",
         "bebarengan makro gawe():\n    nulis 1\ngawe!()\n"),
        ("aman modul", "aman modul m:\n"
         "    fungsi x() -> utuh:\n        mbalekake 1\n"
         "nulis m.x()\n"),
        ("bebarengan modul", "bebarengan modul m:\n"
         "    fungsi x() -> utuh:\n        mbalekake 1\n"
         "nulis m.x()\n"),
        ("aman tetep", "aman tetep X = 1\nnulis X\n"),
        ("bebarengan cara abstrak",
         "abstrak wangun W:\n"
         "    bebarengan fungsi m(awake) -> utuh\n"),
        ("bebarengan generator",
         "bebarengan fungsi angka() -> ngasilake<utuh>:\n"
         "    ngasilake 1\nnulis 1\n"),
        ("aman generator awak bebaya",
         "aman fungsi angka() -> ngasilake<utuh>:\n"
         "    bebaya:\n        ngasilake 1\n"
         "kanggo x ing angka():\n    nulis x\n"),
]:
    kasus(f"B-01 {jeneng} ditolak jelas", "tolak", sumber)
kasus("B-01 publik makro jalan", "jalan",
      "publik makro gawe():\n    nulis 42\ngawe!()\n",
      dikarepake="42\n")
kasus("B-01 publik modul jalan", "jalan", '''\
publik modul m:
    publik fungsi x() -> utuh:
        mbalekake 42
nulis m.x()
''', dikarepake="42\n")
kasus("B-01 publik tetep jalan", "jalan",
      "publik tetep X = 42\nnulis X\n", dikarepake="42\n")
kasus("B-01 aman njaba jalan", "jalan", '''\
njaba "libc.so.6":
    aman fungsi abs_c(x: utuh32) -> utuh32 simbol "abs"
nulis abs_c(0 - 42)
''', dikarepake="42\n")
kasus("B-01 aman generator murni jalan", "jalan", '''\
aman fungsi angka() -> ngasilake<utuh>:
    ngasilake 40
    ngasilake 2
kanggo x ing angka():
    nulis x
''', dikarepake="40\n2\n")

# ---------------- B-04: modul._privat ----------------

ALAT = '''\
fungsi _rahasia() -> utuh:
    mbalekake 42
fungsi publik_umum() -> utuh:
    mbalekake _rahasia()
tetep _WATES = 7
tetep WATES_UMUM = _WATES
wangun _Wadhah:
    isi: utuh
fungsi gawe_wadhah() -> _Wadhah:
    mbalekake _Wadhah { isi: 3 }
pamilih _Pilihan:
    Siji
    Loro(utuh)
makro _gawe():
    nulis _rahasia()
makro gawe_umum():
    nulis _rahasia()
fungsi __jowo_palsu() -> utuh:
    mbalekake 99
fungsi angka() -> ngasilake<utuh>:
    ngasilake 40
    ngasilake 2
watak Swara:
    fungsi muni(awake) -> utuh
modul njero_modul:
    publik fungsi _terbuka() -> utuh:
        mbalekake 9
publik modul terbuka_modul:
    publik fungsi _terbuka2() -> utuh:
        mbalekake 10
    publik fungsi umum2() -> utuh:
        mbalekake _terbuka2()
modul _sub:
    publik fungsi umum3() -> utuh:
        mbalekake 11
'''
BUNGKUS = 'nganggo "alat.jowo" dadi _\n'

for jeneng, sumber in [
        ("panggilan langsung",
         'nganggo "alat.jowo" dadi alat\nnulis alat._rahasia()\n'),
        ("nilai fungsi",
         'nganggo "alat.jowo" dadi alat\niki f = alat._rahasia\n'
         'nulis f()\n'),
        ("alias dadi lain",
         'nganggo "alat.jowo" dadi a\nnulis a._rahasia()\n'),
        ("tetep", 'nganggo "alat.jowo" dadi alat\nnulis alat._WATES\n'),
        ("konstruksi wangun",
         'nganggo "alat.jowo" dadi alat\n'
         'iki w = alat._Wadhah { isi: 1 }\nnulis w.isi\n'),
        ("jinising wangun",
         'nganggo "alat.jowo" dadi alat\n'
         'fungsi f(w: alat._Wadhah) -> utuh:\n'
         '    mbalekake w.isi\nnulis 1\n'),
        ("jinising pamilih",
         'nganggo "alat.jowo" dadi alat\n'
         'fungsi f(p: alat._Pilihan) -> utuh:\n'
         '    mbalekake 1\nnulis 1\n'),
        ("varian pamilih",
         'nganggo "alat.jowo" dadi alat\n'
         'iki p = alat._Pilihan.Siji\nnulis 1\n'),
        ("makro privat",
         'nganggo "alat.jowo" dadi alat\nalat._gawe!()\n'),
        ("nama generate palsu pengguna",
         'nganggo "alat.jowo" dadi alat\nnulis alat.__jowo_palsu()\n'),
        ("publik _x modul sebaris",
         'nganggo "alat.jowo" dadi alat\n'
         'nulis alat.terbuka_modul._terbuka2()\n'),
        ("segmen modul _sub",
         'nganggo "alat.jowo" dadi alat\nnulis alat._sub.umum3()\n'),
        ("re-export dadi _ langsung",
         'nganggo "alat.jowo" dadi _\nnulis _rahasia()\n'),
        ("re-export lewat pembungkus",
         'nganggo "bungkus.jowo" dadi b\nnulis b._rahasia()\n'),
        ("laras._cilik",
         'nganggo laras\nnulis laras._cilik("ABC")\n'),
        ("skrip._cilik",
         'nganggo skrip\nnulis skrip._cilik("ABC")\n'),
        ("publik _x berkas sama luar modul", '''\
modul m:
    publik fungsi _x() -> utuh:
        mbalekake 1
nulis m._x()
'''),
        ("publik modul publik _x berkas sama", '''\
publik modul m:
    publik fungsi _x() -> utuh:
        mbalekake 1
nulis m._x()
'''),
]:
    wajib = ["ora dikenal"] if jeneng.startswith("re-export dadi") \
        else ["ora ana"] if jeneng.startswith("re-export lewat") \
        else ["privat"]
    kasus(f"B-04 {jeneng} ditolak", "tolak", sumber,
          tambahan={"alat.jowo": ALAT, "bungkus.jowo": BUNGKUS},
          wajib=wajib)

kasus("B-04 same-file jalan", "jalan", '''\
fungsi _x() -> utuh:
    mbalekake 42
nulis _x()
''', dikarepake="42\n")
kasus("B-04 anggota modul yang sama jalan", "jalan", '''\
modul m:
    fungsi _x() -> utuh:
        mbalekake 42
    publik fungsi umum() -> utuh:
        mbalekake _x()
nulis m.umum()
''', dikarepake="42\n")
kasus("B-04 pembungkus publik jalan", "jalan",
      'nganggo "alat.jowo" dadi alat\nnulis alat.publik_umum()\n',
      tambahan={"alat.jowo": ALAT}, dikarepake="42\n")
kasus("B-04 makro publik memakai _privat internal jalan", "jalan",
      'nganggo "alat.jowo" dadi alat\nalat.gawe_umum!()\n',
      tambahan={"alat.jowo": ALAT}, dikarepake="42\n")
kasus("B-04 tetep publik dari _privat jalan", "jalan",
      'nganggo "alat.jowo" dadi alat\nnulis alat.WATES_UMUM\n',
      tambahan={"alat.jowo": ALAT}, dikarepake="7\n")
kasus("B-04 nilai _wangun lewat API publik jalan", "jalan",
      'nganggo "alat.jowo" dadi alat\n'
      'nulis alat.gawe_wadhah().isi\n',
      tambahan={"alat.jowo": ALAT}, dikarepake="3\n")
kasus("B-04 anggota publik modul terbuka jalan", "jalan",
      'nganggo "alat.jowo" dadi alat\n'
      'nulis alat.terbuka_modul.umum2()\n',
      tambahan={"alat.jowo": ALAT}, dikarepake="10\n")
kasus("B-04 re-export publik jalan", "jalan",
      'nganggo "bungkus.jowo" dadi b\nnulis b.publik_umum()\n',
      tambahan={"alat.jowo": ALAT, "bungkus.jowo": BUNGKUS},
      dikarepake="42\n")
kasus("B-04 generator lintas berkas jalan", "jalan",
      'nganggo "alat.jowo" dadi alat\n'
      'kanggo x ing alat.angka():\n    nulis x\n',
      tambahan={"alat.jowo": ALAT}, dikarepake="40\n2\n")
kasus("B-04 watak lintas berkas jalan", "jalan", '''\
nganggo "alat.jowo" dadi alat
wangun Kucing:
    isi: utuh
nglakoni alat.Swara kanggo Kucing:
    fungsi muni(awake) -> utuh:
        mbalekake awake.isi
iki k = Kucing { isi: 42 }
nulis k.muni()
''', tambahan={"alat.jowo": ALAT}, dikarepake="42\n")
# Pembungkus abstrak hasil generate (__jowo_abs_*) tidak ikut
# tertolak aturan _privat; penandanya internal, bukan namanya.
kasus("B-04 abstrak seberkas jalan", "jalan", '''\
abstrak wangun Kewan:
    publik jeneng: tulisan
    fungsi sapa(awake) -> tulisan:
        mbalekake "Halo, " + awake.jeneng
wangun Kucing warisan Kewan:
    swara_kucing: tulisan
iki milo = Kucing { jeneng: "Milo", swara_kucing: "meong" }
nulis milo.sapa()
''', dikarepake="Halo, Milo\n")

# ---------------- C-04: builtin penunjuk/FFI ----------------

kasus("C-04 aman penunjuk_kosong/ana jalan", "jalan", '''\
aman fungsi priksa(p: penunjuk) -> bolean:
    mbalekake penunjuk_ana(p)
nulis priksa(penunjuk_kosong())
''', dikarepake="false\n")

CB = '''\
iki cb = fungsi (a: penunjuk, b: penunjuk) -> utuh32:
    mbalekake dadi_utuh32(77)
'''
# (nama, ekspresi, awalan) yang wajib Bebaya di aman dan di luar
# bebaya, serta sah di dalam blok bebaya.
BEBAYA_BUILTIN = [
    ("penunjuk_saka_utuh(0)", "penunjuk_ana(penunjuk_saka_utuh(0))", ""),
    ("penunjuk_saka_utuh(4096)",
     "penunjuk_ana(penunjuk_saka_utuh(4096))", ""),
    ("utuh_saka_penunjuk", "utuh_saka_penunjuk(penunjuk_kosong())", ""),
    ("ffi_bali_aktif", "ffi_bali_aktif(penunjuk_kosong())", ""),
    ("ffi_batal_bali", "ffi_batal_bali(penunjuk_kosong())", ""),
    ("ffi_galat_pungkasan", "ffi_galat_pungkasan()", ""),
    ("ffi_daftar_bali", "ffi_daftar_bali(cb)", CB),
    ("ffi_bukak_pustaka", 'ffi_bukak_pustaka("libc.so.6")', ""),
    ("ffi_tutup_pustaka", "ffi_tutup_pustaka(penunjuk_kosong())", ""),
    ("ffi_simbol_ana",
     'ffi_simbol_ana(penunjuk_kosong(), "strlen")', ""),
    ("tulisan_c_saka_penunjuk",
     "tulisan_c_saka_penunjuk(penunjuk_kosong())", ""),
]
for jeneng, ekspresi, awalan in BEBAYA_BUILTIN:
    kasus(f"C-04 aman {jeneng} ditolak", "tolak", awalan + f'''\
aman fungsi priksa() -> tulisan:
    mbalekake dadi_tulisan({ekspresi})
nulis priksa()
''', wajib=["bebaya"])
    kasus(f"C-04 luar bebaya {jeneng} ditolak", "tolak",
          awalan + f"nulis {ekspresi}\n", wajib=["bebaya"])
    kasus(f"C-04 dalam bebaya {jeneng} lolos Hansip", "hansip",
          awalan + f"bebaya:\n    nulis {ekspresi}\n")

kasus("C-04 nilai ffi_galat_pungkasan ditolak", "tolak",
      "iki f = ffi_galat_pungkasan\nnulis f()\n", wajib=["bebaya"])
kasus("C-04 nilai penunjuk_saka_utuh ditolak", "tolak",
      "iki f = penunjuk_saka_utuh\nnulis f(0)\n", wajib=["bebaya"])
kasus("C-04 bayangan nama builtin bebaya tetap digerbang", "tolak",
      '''\
fungsi ffi_galat_pungkasan() -> tulisan:
    mbalekake "palsu"
nulis ffi_galat_pungkasan()
''', wajib=["bebaya"])
kasus("C-04 makro mengembang ke builtin bebaya ditolak", "tolak",
      '''\
makro gawe():
    nulis ffi_galat_pungkasan()
gawe!()
''', wajib=["bebaya"])


def priksa_registry():
    """Kunci klasifikasi per builtin di registry kanonis."""
    rows = {}
    for baris in (OYOD / "registry" / "builtin.tsv").read_text(
            ).splitlines():
        if not baris or baris.startswith("#"):
            continue
        bageyan = baris.split("\t")
        if len(bageyan) == 6:
            rows[bageyan[0]] = (bageyan[1], bageyan[3])
    dikarepake = {
        "penunjuk_kosong": ("Aman", "0"),
        "penunjuk_ana": ("Aman", "0"),
        "penunjuk_saka_utuh": ("Bebaya", "1"),
        "utuh_saka_penunjuk": ("Bebaya", "1"),
        "ffi_bali_aktif": ("Bebaya", "1"),
        "ffi_batal_bali": ("Bebaya", "1"),
        "ffi_galat_pungkasan": ("Bebaya", "1"),
        "ffi_daftar_bali": ("Bebaya", "1"),
        "ffi_bukak_pustaka": ("Bebaya", "1"),
        "ffi_tutup_pustaka": ("Bebaya", "1"),
        "ffi_simbol_ana": ("Bebaya", "1"),
        "tulisan_c_saka_penunjuk": ("Bebaya", "1"),
        "ffi_*": ("Bebaya", "1"),
        "penunjuk_*": ("Bebaya", "1"),
        "tulisan_c_*": ("Bebaya", "1"),
    }
    salah = {k: rows.get(k) for k, v in dikarepake.items()
             if rows.get(k) != v}
    catat("C-04 klasifikasi registry kanonis per builtin",
          not salah, f"salah={salah}")


priksa_registry()

print(f"\n{JUMLAH - len(GAGAL)}/{JUMLAH} lulus"
      + (f"; gagal: {', '.join(GAGAL)}" if GAGAL else ""))
sys.exit(1 if GAGAL else 0)
