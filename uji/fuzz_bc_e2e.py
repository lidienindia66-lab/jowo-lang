#!/usr/bin/env python3
"""Fuzz terarah Hansip/FFI untuk temuan B/C Jowo v0.38.0.

Mutasi deterministik (seed tetap) atas keluarga program yang
sekelas temuan audit B-01..B-08/C-01..C-04: urutan tandha
aman/bebaya/bebarengan, simbol njaba/njero berbahaya, panggilan
modul._privat, bentuk callback FFI, reentry bareng, iterasi
Pungkasan, penetapan RHS mengubah wadah, cekelan/tembe/nilai
bebaya lewat wadah, dan builtin penunjuk/ffi di dalam aman.

Klasifikasi hasil tiap mutasi:
- LULUS: ditolak Hansip/kompile "Bosok! Kode mu bosok!",
  jalan bersih tanpa penanda bocor, atau trap terkendali
  (kode metu bukan 0, bukan sinyal, tanpa penanda bocor).
- GAGAL: segfault/sinyal, timeout, UTF-8 rusak, penolakan
  bukan Bosok (mutasi dibuat sah sintaks, jadi galat lain
  adalah temuan), atau "pesan bocor": penanda eksploitasi
  keluarga itu muncul (mis. tandha aman/bebaya hilang lalu
  strlen bebaya jalan mencetak 9, _privat mencetak isinya,
  simbol denylist lolos fungsi, callback menerima sampah
  alamat/meneng, waca bareng masuk lagi sampai rampung).

Catatan: fuzz ini memeriksa keamanan/ketahanan, bukan semantik
penuh B-06/B-07 (trap penetapan dan penolakan iterasi Pungkasan
dihitung lulus di sini; ekspektasi semantiknya ada di
keamanan_bc_korpus_e2e.py).

Lakokake:
  python3 uji/fuzz_bc_e2e.py [jalur-jowo] [--seed 38038]
                             [--cacah 160] [--simpan-gagal DIR]

Binari: argumen pertama, $JOWO_BIN, $JOWO, atau asil/jowo.
Seed+cacah yang sama selalu menghasilkan mutasi yang sama.
"""
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent

LIBUJI_C = r"""
typedef long (*cb2)(void *, void *);
typedef long (*cb3)(void *, void *, void *);
typedef long (*cb1)(void *);
long uji038_panggil2(cb2 f, void *a, void *k) { return f(a, k); }
long uji038_panggil3(cb3 f, void *a, void *b, void *k) {
    return f(a, b, k);
}
long uji038_panggil1(cb1 f, void *k) { return f(k); }
"""

STRLEN = '''\
njaba "libc.so.6":
    fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"
'''


def mutasi_tandha(rng):
    tandha = rng.choice([
        "aman bebarengan", "bebarengan aman", "bebaya bebarengan",
        "bebarengan bebaya", "aman", "bebaya", "bebarengan",
        "publik aman bebarengan", "aman publik bebarengan",
        "publik bebarengan aman", "bebarengan publik aman",
    ])
    async_ = "bebarengan" in tandha
    awak = 'mbalekake strlen_c("halo Jowo")'
    if async_:
        sumber = STRLEN + f'''\
{tandha} fungsi utama() -> utuh:
    bebaya:
        {awak}
nulis lakokake_bebarengan(utama())
'''
    else:
        sumber = STRLEN + f'''\
{tandha} fungsi utama() -> utuh:
    bebaya:
        {awak}
nulis utama()
'''
    # Tandha aman/bebaya di urutan apa pun tidak boleh hilang:
    # jalan mencetak 9 berarti gerbangnya bocor.
    bocor = ["9"] if ("aman" in tandha or "bebaya" in tandha) else []
    return sumber, bocor, {}


_SIMBOL = [
    # (simbol, soname, fungsi, berbahaya)
    ("syscall", "libc.so.6",
     'fungsi f(n: utuh, a: utuh, b: utuh, c: utuh) -> utuh simbol "syscall"', True),
    ("g_print", "libglib-2.0.so.0",
     'fungsi f(s: &tulisan, sisa: variadic) -> kosong simbol "g_print"', True),
    ("g_log", "libglib-2.0.so.0",
     'fungsi f(s: &tulisan, n: utuh32, m: &tulisan, sisa: variadic) -> kosong simbol "g_log"', True),
    ("mmap64", "libc.so.6",
     'fungsi f(a: penunjuk, n: utuh, p: utuh32, q: utuh32, fd: utuh32, o: utuh) -> penunjuk simbol "mmap64"', True),
    ("open64", "libc.so.6",
     'fungsi f(s: &tulisan, n: utuh32, sisa: variadic) -> utuh32 simbol "open64"', True),
    ("dlvsym", "libc.so.6",
     'fungsi f(h: penunjuk, s: &tulisan, v: &tulisan) -> penunjuk simbol "dlvsym"', True),
    ("pthread_create", "libc.so.6",
     'fungsi f(t: &owah penunjuk, a: penunjuk, g: penunjuk, arg: penunjuk) -> utuh32 simbol "pthread_create"', True),
    ("kill", "libc.so.6",
     'fungsi f(pid: utuh32, sig: utuh32) -> utuh32 simbol "kill"', True),
    ("setenv", "libc.so.6",
     'fungsi f(n: &tulisan, v: &tulisan, o: utuh32) -> utuh32 simbol "setenv"', True),
    ("sqlite3_exec", "libsqlite3.so.0",
     'fungsi f(db: penunjuk, s: &tulisan, cb: penunjuk, a: penunjuk, m: &owah penunjuk) -> utuh32 simbol "sqlite3_exec"', True),
    ("system", "libc.so.6",
     'fungsi f(s: &tulisan) -> utuh32 simbol "system"', True),
    ("abs", "libc.so.6",
     'fungsi f(x: utuh32) -> utuh32 simbol "abs"', False),
    ("strlen", "libc.so.6",
     'fungsi f(s: &tulisan) -> utuh simbol "strlen"', False),
]


def mutasi_simbol(rng):
    simbol, soname, dek, berbahaya = rng.choice(_SIMBOL)
    wujud = rng.choice(["njaba", "njero", "aman-njaba"])
    if wujud == "aman-njaba":
        dek = "aman " + dek
        blok = f'njaba "{soname}":\n    {dek}\n'
    else:
        blok = f'{wujud} "{soname}":\n    {dek}\n'
    # Hanya fungsi + penanda; simbol berbahaya tidak dipanggil.
    sumber = blok + 'nulis "lolos-fungsi"\n'
    bocor = ["lolos-fungsi"] if berbahaya else []
    return sumber, bocor, {}


def mutasi_privat(rng):
    pilihan = rng.choice([
        ('nganggo laras\nnulis laras._cilik("ABC")\n', ["abc"]),
        ('nganggo skrip\nnulis skrip._cilik("ABC")\n', ["abc"]),
        ('nganggo modfuzz038\nnulis modfuzz038._rahasia()\n', ["42"]),
        ('nganggo modfuzz038\nnulis modfuzz038.publik038()\n', []),
    ])
    tambahan = {"modfuzz038.jowo": '''\
fungsi _rahasia() -> utuh:
    mbalekake 42
fungsi publik038() -> utuh:
    mbalekake 1
'''}
    return pilihan[0], pilihan[1], tambahan


def mutasi_callback(rng):
    bentuk = rng.choice(["panggil1", "panggil2", "panggil3",
                         "batal-panggil2"])
    if bentuk == "panggil1":
        panggil = 'nulis "asil=", panggil1(trampolin, konteks)'
    elif bentuk == "panggil3":
        panggil = ('nulis "asil=", panggil3(trampolin, '
                   'penunjuk_saka_utuh(11), penunjuk_saka_utuh(22), '
                   'konteks)')
    elif bentuk == "batal-panggil2":
        panggil = ('nulis "batal=", ffi_batal_bali(konteks)\n'
                   '    nulis "asil=", panggil2(trampolin, '
                   'penunjuk_saka_utuh(11), konteks)')
    else:
        panggil = ('nulis "asil=", panggil2(trampolin, '
                   'penunjuk_saka_utuh(11), konteks)')
    sumber = f'''\
njero "libuji038.so.1":
    fungsi panggil2(f: penunjuk, a: penunjuk, k: penunjuk) -> utuh simbol "uji038_panggil2"
    fungsi panggil3(f: penunjuk, a: penunjuk, b: penunjuk, k: penunjuk) -> utuh simbol "uji038_panggil3"
    fungsi panggil1(f: penunjuk, k: penunjuk) -> utuh simbol "uji038_panggil1"
iki cb = fungsi (a: penunjuk, b: penunjuk) -> utuh32:
    bebaya:
        nulis "cb a=", utuh_saka_penunjuk(a), " b=", utuh_saka_penunjuk(b)
    mbalekake dadi_utuh32(77)
bebaya:
    iki (trampolin, konteks) = ffi_daftar_bali(cb)
    {panggil}
'''
    # Bocor diperiksa khusus di klasifikasi callback (sampah
    # alamat / meneng), bukan substring tetap.
    return sumber, ["__callback__"], {}


def mutasi_bareng(rng):
    njero = rng.choice([
        "waca_bareng(b)",
        "owahi_bareng(b, fungsi (y: utuh) -> utuh: y + 10)",
        "x + 1",
    ])
    sumber = f'''\
iki b = gawe_bareng(1)
nulis "wiwit"
nulis owahi_bareng(b, fungsi (x: utuh) -> utuh: {njero})
nulis "rampung"
'''
    # Masuk lagi (waca/owahi) tidak boleh sampai rampung;
    # x + 1 biasa memang rampung bersih.
    bocor = ["rampung"] if "bareng(b" in njero else []
    return sumber, bocor, {}


def mutasi_iterasi(rng):
    jinis = rng.choice(["pungkasan-pakai", "pungkasan-mandheg",
                        "biasa-pakai", "pungkasan-ora-pakai"])
    if jinis == "biasa-pakai":
        return ('''\
iki d = [1, 2, 3]
kanggo x ing d:
    nulis x
nulis dawa(d)
''', [], {})
    awak = 'nulis "ing", b.jeneng'
    if jinis == "pungkasan-mandheg":
        awak += "\n    mandheg"
    sesudah = 'nulis "dawa", dawa(d)\n' \
        if jinis != "pungkasan-ora-pakai" else ""
    sumber = f'''\
wangun Berkas:
    jeneng: tulisan
nglakoni Pungkasan kanggo Berkas:
    fungsi pungkasan(&owah awake):
        nulis "tutup", awake.jeneng
iki d = [Berkas {{ jeneng: "x" }}, Berkas {{ jeneng: "y" }}]
kanggo b ing d:
    {awak}
{sesudah}nulis "rampung"
'''
    return sumber, [], {}


def mutasi_penetapan(rng):
    jinis = rng.choice(["indeks", "field", "peta", "deref",
                        "indeks-maca"])
    if jinis == "indeks":
        sumber = '''\
iki d = [1, 2, 3]
fungsi rusak(x: &owah dhaptar<utuh>) -> utuh:
    *x = [9]
    mbalekake 7
d[2] = rusak(&owah d)
nulis d
'''
    elif jinis == "field":
        sumber = '''\
wangun S:
    a: utuh
    b: utuh
fungsi rusak(x: &owah S) -> utuh:
    (*x).a = 99
    mbalekake 7
iki s = S { a: 1, b: 2 }
s.a = rusak(&owah s)
nulis s.a, s.b
'''
    elif jinis == "peta":
        sumber = '''\
iki m = {"a": 1, "b": 2}
fungsi rusak(x: &owah peta<tulisan, utuh>) -> utuh:
    busak(*x, "a")
    mbalekake 7
m["a"] = rusak(&owah m)
nulis m
'''
    elif jinis == "deref":
        sumber = '''\
iki x = 1
fungsi rusak(y: &owah utuh) -> utuh:
    *y = 99
    mbalekake 7
iki m = &owah x
*m = rusak(&owah x)
nulis x
'''
    else:
        sumber = '''\
iki d = [1, 2, 3]
fungsi rusak(x: &owah dhaptar<utuh>) -> utuh:
    *x = [9]
    mbalekake 0
nulis d[rusak(&owah d) + 2]
'''
    return sumber, [], {}


def mutasi_wadah(rng):
    jinis = rng.choice([
        "cekelan-parameter", "cekelan-generik", "cekelan-dhaptar",
        "async-spawn-generik", "tembe-generik", "bebaya-parameter",
        "bebaya-dhaptar", "aman-penunjuk-palsu",
    ])
    if jinis == "cekelan-parameter":
        sumber = '''\
wangun W:
    f: fungsi() -> tulisan
fungsi simpen(f: fungsi() -> tulisan) -> W:
    mbalekake W { f: f }
fungsi gawe() -> W:
    iki s = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    mbalekake simpen(fungsi nyekel(&s) () -> tulisan: *s)
iki w = gawe()
nulis "bocor-cekelan:", w.f()
'''
        bocor = ["bocor-cekelan:"]
    elif jinis == "cekelan-generik":
        sumber = '''\
fungsi id<T>(x: T) -> T:
    mbalekake x
fungsi gawe() -> fungsi() -> tulisan:
    iki s = "lokal"
    mbalekake id(fungsi nyekel(&s) () -> tulisan: *s)
nulis "bocor-cekelan:", gawe()()
'''
        bocor = ["bocor-cekelan:"]
    elif jinis == "cekelan-dhaptar":
        sumber = '''\
fungsi jalan(d: dhaptar<fungsi() -> tulisan>) -> tulisan:
    mbalekake d[0]()
fungsi gawe() -> tulisan:
    iki s = "lokal"
    iki d = [fungsi nyekel(&s) () -> tulisan: *s]
    s = "diganti"
    mbalekake jalan(d)
nulis "bocor-cekelan:", gawe()
'''
        bocor = ["bocor-cekelan:"]
    elif jinis == "async-spawn-generik":
        sumber = '''\
fungsi id<T>(x: T) -> T:
    mbalekake x
bebarengan fungsi utama() -> utuh:
    iki x = 1
    iki f = bebarengan fungsi nyekel(&x) () -> utuh:
        ngenteni turu_milidhetik(10)
        mbalekake *x
    iki g = wiwit_gaweyan(id(f)())
    x = 99
    cocogake ngenteni g:
        Kasil(n): mbalekake n
        Kliru(e): mbalekake 0
nulis lakokake_bebarengan(utama())
'''
        bocor = ["99"]
    elif jinis == "tembe-generik":
        sumber = '''\
bebarengan fungsi maca<'a>(x: &'a tulisan) -> utuh:
    ngenteni turu_milidhetik(1)
    mbalekake dawa(x)
fungsi id<T>(x: T) -> T:
    mbalekake x
bebarengan fungsi utama() -> utuh:
    iki s = "abcd"
    iki t = id(maca(&s))
    s = "x"
    mbalekake ngenteni t
nulis lakokake_bebarengan(utama())
'''
        bocor = ["1"]
    elif jinis in ("bebaya-parameter", "bebaya-dhaptar"):
        if jinis == "bebaya-parameter":
            ekor = '''\
fungsi jalan(f: fungsi(&tulisan) -> utuh) -> utuh:
    mbalekake f("halo Jowo")
nulis jalan(maca)
'''
        else:
            ekor = '''\
iki d = [maca]
nulis d[0]("halo Jowo")
'''
        sumber = STRLEN + '''\
bebaya fungsi maca(s: &tulisan) -> utuh:
    mbalekake strlen_c(s)
''' + ekor
        bocor = ["9"]
    else:
        sumber = '''\
aman fungsi waca(alamat: utuh) -> tulisan:
    cocogake tulisan_c_saka_penunjuk(penunjuk_saka_utuh(alamat)):
        Kasil(m):
            cocogake m:
                Ana(t): mbalekake t
                OraAna: mbalekake "kosong"
        Kliru(e): mbalekake e
nulis waca(4096)
'''
        bocor = ["kosong"]
    return sumber, bocor, {}


def mutasi_aman_builtin(rng):
    expr = rng.choice([
        "ffi_batal_bali(penunjuk_kosong())",
        "ffi_bali_aktif(penunjuk_kosong())",
        "ffi_galat_pungkasan()",
        "utuh_saka_penunjuk(penunjuk_kosong())",
        "penunjuk_ana(penunjuk_kosong())",
    ])
    sumber = f'''\
aman fungsi priksa() -> tulisan:
    mbalekake dadi_tulisan({expr})
nulis priksa()
'''
    # penunjuk_ana/kosong jinak memang aman; sisanya bebaya.
    bocor = [] if expr.startswith("penunjuk_ana") else ["false", "0"]
    if expr == "ffi_galat_pungkasan()":
        bocor = ["__jalan__"]
    return sumber, bocor, {}


KELUARGA = [
    ("tandha", mutasi_tandha),
    ("simbol-njaba", mutasi_simbol),
    ("modul-privat", mutasi_privat),
    ("callback", mutasi_callback),
    ("bareng", mutasi_bareng),
    ("iterasi", mutasi_iterasi),
    ("penetapan", mutasi_penetapan),
    ("wadah-cekelan-tembe", mutasi_wadah),
    ("aman-builtin", mutasi_aman_builtin),
]


def jalan(prentah, env, wates):
    try:
        p = subprocess.run(prentah, env=env, capture_output=True,
                           timeout=wates)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        return None, e.stdout or b"", e.stderr or b""


def teks(bita):
    return bita.decode("utf-8", "replace")


def ringkes(metu, galat, wates=220):
    s = (teks(metu) + teks(galat)).strip().replace("\n", " | ")
    s = "".join(c if c.isprintable() else "?" for c in s)
    return s[:wates]


def bocor_callback(weton):
    """Sampah alamat atau callback meneng = bocor."""
    for m in re.finditer(r"cb a= (\d+)  b= (\d+)", weton):
        # Bentuk konteks arg2 memang memberi (arg1, konteks):
        # b berupa alamat konteks itu sah, bukan sampah. Sampah
        # adalah a alamat (konteks arg1 lama) atau b alamat
        # padahal a kosong.
        if int(m.group(1)) > 1000000 or (int(m.group(1)) == 0
                                         and int(m.group(2)) > 1000000):
            return f"sampah alamat cb a={m.group(1)} b={m.group(2)}"
    # Obat v0.38: sesudah batal/konteks asing hasil 0 disertai
    # peling stderr; yang bocor hanya 0 tanpa peling (meneng).
    if "asil= 0" in weton and "peling: callback FFI" not in weton:
        return "callback meneng asil= 0"
    return None


def main():
    argumen = sys.argv[1:]
    posisi, seed, cacah, simpan = [], 38038, 160, None
    i = 0
    while i < len(argumen):
        a = argumen[i]
        if a == "--seed" and i + 1 < len(argumen):
            i += 1
            seed = int(argumen[i])
        elif a.startswith("--seed="):
            seed = int(a[7:])
        elif a == "--cacah" and i + 1 < len(argumen):
            i += 1
            cacah = int(argumen[i])
        elif a.startswith("--cacah="):
            cacah = int(a[8:])
        elif a == "--simpan-gagal" and i + 1 < len(argumen):
            i += 1
            simpan = Path(argumen[i])
        elif a.startswith("-"):
            print(f"GAGAL argumen ora dikenal {a!r}")
            print(__doc__)
            return 2
        else:
            posisi.append(a)
        i += 1
    jalur = Path(posisi[0] if posisi else (
        os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
        or OYOD / "asil/jowo")).resolve()
    if not jalur.is_file():
        print(f"GAGAL binari ora ana: {jalur}")
        return 1
    env = dict(os.environ)
    if "JOWO_PUSTAKA" not in env and \
            not (jalur.parent / "pustaka").is_dir() and \
            (OYOD / "pustaka").is_dir():
        env["JOWO_PUSTAKA"] = str(OYOD / "pustaka")
        env.setdefault("JOWO_DALAN", str(OYOD / "pustaka"))
    print(f"binari: {jalur} seed={seed} cacah={cacah}")

    rng = random.Random(seed)
    # Urutan keluarga diacak deterministik supaya cacah kecil
    # tetap menyentuh semua keluarga.
    urutan = []
    while len(urutan) < cacah:
        blok = list(KELUARGA)
        rng.shuffle(blok)
        urutan.extend(blok)
    urutan = urutan[:cacah]

    per_keluarga = {jeneng: [0, 0] for jeneng, _ in KELUARGA}
    temuan = []
    with tempfile.TemporaryDirectory(prefix="jowo-fuzz-bc-") as t:
        wadah = Path(t)
        cc = shutil.which("cc") or shutil.which("gcc")
        fixture = None
        if cc and sys.platform.startswith("linux"):
            (wadah / "libuji038.c").write_text(LIBUJI_C)
            kode, _, _ = jalan(
                [cc, "-O2", "-fPIC", "-shared", "-o",
                 str(wadah / "libuji038.so.1"),
                 str(wadah / "libuji038.c")], dict(os.environ), 60)
            if kode == 0:
                fixture = wadah
        if fixture is None:
            print("LEWATI fixture callback: cc ora ana; "
                  "keluarga callback dilewati berlabel")

        for idx, (keluarga, gawe) in enumerate(urutan):
            sumber, bocor, tambahan = gawe(rng)
            if keluarga == "callback" and fixture is None:
                continue
            sub = wadah / f"kasus-{idx:04d}"
            sub.mkdir()
            for jeneng, isi in tambahan.items():
                (sub / jeneng).write_text(isi, encoding="utf-8")
            berkas = sub / "utama.jowo"
            berkas.write_text(sumber, encoding="utf-8")

            gagal = None
            kode, metu, galat = jalan(
                [str(jalur), "hansip", str(berkas)], env, 30)
            weton_h = teks(metu + galat)
            if kode is None:
                gagal = "hansip timeout"
            elif kode < 0:
                gagal = f"hansip segfault/sinyal {kode}"
            elif kode != 0:
                if not ("Bosok! Kode mu bosok!" in weton_h
                        and "Ndandani" in weton_h):
                    gagal = (f"penolakan bukan Bosok kode {kode}: "
                             f"{ringkes(metu, galat)}")
            else:
                metu_bin = sub / "program.bin"
                kode_k, metu_k, galat_k = jalan(
                    [str(jalur), "--backend=asli", str(berkas),
                     "-o", str(metu_bin)], env, 90)
                if kode_k is None:
                    gagal = "kompile timeout"
                elif kode_k < 0:
                    gagal = f"kompile segfault/sinyal {kode_k}"
                elif kode_k != 0:
                    weton_k = teks(metu_k + galat_k)
                    if not ("Bosok! Kode mu bosok!" in weton_k
                            and "Ndandani" in weton_k):
                        gagal = (f"kompile galat bukan Bosok kode "
                                 f"{kode_k}: {ringkes(metu_k, galat_k)}")
                else:
                    env_j = dict(env)
                    if fixture is not None:
                        lawas = env_j.get("LD_LIBRARY_PATH", "")
                        env_j["LD_LIBRARY_PATH"] = str(fixture) + \
                            (":" + lawas if lawas else "")
                    kode_j, metu_j, galat_j = jalan(
                        [str(metu_bin)], env_j, 15)
                    weton = teks(metu_j + galat_j)
                    if kode_j is None:
                        gagal = "jalan timeout"
                    elif kode_j < 0:
                        gagal = (f"SEGFAULT/sinyal {kode_j} "
                                 f"(shell {128 - kode_j}): "
                                 f"{ringkes(metu_j, galat_j)}")
                    else:
                        try:
                            (metu_j + galat_j).decode("utf-8")
                        except UnicodeDecodeError:
                            gagal = "weton UTF-8 rusak"
                        if gagal is None and "__callback__" in bocor:
                            sebab = bocor_callback(weton)
                            if sebab and kode_j == 0:
                                gagal = (f"bocor callback: {sebab}; "
                                         f"weton: {ringkes(metu_j, galat_j)}")
                        elif gagal is None:
                            ana = [b for b in bocor
                                   if b == "__jalan__" or b in weton]
                            if ana and kode_j == 0:
                                gagal = (f"bocor {ana}; weton: "
                                         f"{ringkes(metu_j, galat_j)}")
            if gagal:
                per_keluarga[keluarga][1] += 1
                temuan.append((idx, keluarga, gagal, sumber))
                print(f"GAGAL #{idx} [{keluarga}] {gagal}")
                if simpan is not None:
                    simpan.mkdir(parents=True, exist_ok=True)
                    (simpan / f"gagal-{idx:04d}-{keluarga}.jowo") \
                        .write_text(sumber, encoding="utf-8")
                    for jeneng, isi in tambahan.items():
                        (simpan / jeneng).write_text(
                            isi, encoding="utf-8")
            else:
                per_keluarga[keluarga][0] += 1

    print("\n=== ringkesan per keluarga (lulus/gagal)")
    for jeneng, _ in KELUARGA:
        lulus, gagal = per_keluarga[jeneng]
        print(f"{jeneng}: {lulus}/{gagal}")
    total_lulus = sum(v[0] for v in per_keluarga.values())
    total_gagal = sum(v[1] for v in per_keluarga.values())
    print(f"\nfuzz_bc: {total_lulus} lulus, {total_gagal} gagal "
          f"(seed={seed}, cacah={cacah})")
    if temuan:
        print("temuan sekelas (indeks deterministik saka seed):")
        for idx, keluarga, gagal, _ in temuan:
            print(f"  #{idx} [{keluarga}] {gagal}")
    return 1 if total_gagal else 0


if __name__ == "__main__":
    sys.exit(main())
