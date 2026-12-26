#!/usr/bin/env python3
"""Regresi keamanan B-02, B-03, C-01, C-02, C-03 Jowo v0.38.0.

- B-02: denylist simbol FFI kanonis di kompiler/modul.jowo
  (normalisasi awalan glibc/_chk/akhiran 64, keluarga
  g_print/g_log, sqlite3_exec/load_extension, syscall,
  pthread_create, kill/raise, setenv/setuid, dan sekelasnya)
  untuk njero, njaba, dan aman njaba; allowlist kapabilitas
  aman njaba; simbol jinak tetap jalan. Denylist adalah
  pagar kecelakaan, bukan sandbox untuk njero/bebaya.
- B-03: callback ffi_daftar_bali konteks di argumen C
  ke-1..ke-4; sesudah batal dan konteks asing memberi
  peling stderr sekali, bukan diam.
- C-01: balik bolean FFI adalah _Bool (byte rendah);
  gboolean int32 bukan 0/1 dinyatakan utuh32.
- C-02: dlopen RTLD_LOCAL, ELF dinamis PIE ET_DYN +
  GNU_RELRO penuh + BIND_NOW + RUNPATH $ORIGIN, GNU_STACK
  tidak RWE; PE tetap ASLR/NX tanpa klaim CFG.
- C-03: variadic pecahan aarch64 diterima (kompile; jalan
  aarch64 butuh qemu/HP, di luar uji ini bila tidak ada).

Jalankan: python3 uji/keamanan_bc_ffi_e2e.py [jalur-jowo]
Binari jowo: argumen, $JOWO_BIN, $JOWO, atau asil/jowo.
Fixture C dibangun cc lokal; tanpa cc bagian jalan
dilewati berlabel, penolakan Hansip tetap digerbang.
"""
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
    or OYOD / "asil" / "jowo")

gagal = []
lulus = 0
lewati = 0


def cathet(jeneng, ok, katrangan=""):
    global lulus
    if ok:
        lulus += 1
        print(f"lulus  {jeneng}")
    else:
        gagal.append(jeneng)
        print(f"GAGAL  {jeneng} {katrangan}")


def cathet_lewati(jeneng, alesan):
    global lewati
    lewati += 1
    print(f"LEWATI {jeneng}: {alesan}")


LIBUJI_C = r"""
#include <stdarg.h>
long uji038_bool_aneh(void) {
    long v;
#if defined(__x86_64__)
    __asm__ volatile("mov $256, %%eax" : "=a"(v));
#elif defined(__aarch64__)
    __asm__ volatile("mov %0, #256" : "=r"(v));
#else
    v = 256;
#endif
    return v;
}
long uji038_bool_bener(void) { return 1; }
int uji038_pid(void) { return 4242; }
double g_vard038(long n, ...) {
    va_list ap; va_start(ap, n); double s = 0;
    for (long i = 0; i < n; i++) s += va_arg(ap, double);
    va_end(ap); return s;
}
typedef long (*cb1)(void *);
typedef long (*cb2)(void *, void *);
typedef long (*cb3)(void *, void *, void *);
typedef long (*cb4)(void *, void *, void *, void *);
long uji038_panggil1(cb1 f, void *k) { return f(k); }
long uji038_panggil2(cb2 f, void *a, void *k) { return f(a, k); }
long uji038_panggil3(cb3 f, void *a, void *b, void *k) {
    return f(a, b, k);
}
long uji038_panggil4(cb4 f, void *a, void *b, void *c, void *k) {
    return f(a, b, c, k);
}
"""
PENYEDIA_C = "int penyedia038(void) { return 42; }\n"
PEMAKAI_C = ("int penyedia038(void);\n"
             "int pemakai038(void) { return penyedia038(); }\n")


def jalan(prentah, cwd, env=None, wates=60):
    try:
        p = subprocess.run(prentah, cwd=cwd, env=env,
                           capture_output=True, timeout=wates)
        return p.returncode, p.stdout.decode("utf-8", "replace"), \
            p.stderr.decode("utf-8", "replace")
    except subprocess.TimeoutExpired as e:
        return None, (e.stdout or b"").decode("utf-8", "replace"), \
            (e.stderr or b"").decode("utf-8", "replace")


class Uji:
    def __init__(self, kerja):
        self.kerja = kerja
        self.env = dict(os.environ)
        self.env.pop("LD_LIBRARY_PATH", None)
        if "JOWO_PUSTAKA" not in self.env and \
                not (JOWO.parent / "pustaka").is_dir() and \
                (OYOD / "pustaka").is_dir():
            self.env["JOWO_PUSTAKA"] = str(OYOD / "pustaka")

    def kompile(self, jeneng, sumber, target=None):
        berkas = self.kerja / f"{jeneng}.jowo"
        berkas.write_text(sumber, encoding="utf-8")
        binari = self.kerja / jeneng
        prentah = [str(JOWO), str(berkas), "-o", str(binari)]
        if target:
            prentah = [str(JOWO), "--target", target,
                       str(berkas), "-o", str(binari)]
        kode, metu, galat = jalan(prentah, self.kerja, self.env)
        return kode, metu, galat, binari

    def kompile_lan_jalan(self, jeneng, sumber):
        kode, metu, galat, binari = self.kompile(jeneng, sumber)
        if kode != 0:
            return kode, metu, galat
        return jalan([str(binari)], self.kerja, self.env)

    def ditolak(self, jeneng, sumber, tandha="dilarang"):
        kode, metu, galat, _ = self.kompile(jeneng, sumber)
        cathet(jeneng, kode not in (0, None) and tandha in galat,
               f"kode={kode} galat={galat[:200]!r}")


def main():
    if not JOWO.exists():
        print(f"GAGAL binari jowo ora ana: {JOWO}")
        return 1
    with tempfile.TemporaryDirectory(prefix="jowo-bc-ffi-") as tmp:
        kerja = Path(tmp)
        u = Uji(kerja)
        cc = shutil.which("cc") or shutil.which("gcc")
        ana_fixture = False
        if cc:
            (kerja / "libuji038.c").write_text(LIBUJI_C)
            (kerja / "penyedia.c").write_text(PENYEDIA_C)
            (kerja / "pemakai.c").write_text(PEMAKAI_C)
            ok = True
            for sumber, metu in [
                    ("libuji038.c", "libuji038.so.1"),
                    ("penyedia.c", "libpenyedia038.so.1"),
                    ("pemakai.c", "libpemakai038.so.1")]:
                kode, _, galat = jalan(
                    [cc, "-O2", "-fPIC", "-shared", "-o", metu, sumber],
                    kerja, u.env)
                ok = ok and kode == 0
                if kode != 0:
                    print(f"fixture {metu} gagal: {galat[:200]}")
            ana_fixture = ok
        if not ana_fixture:
            cathet_lewati("fixture-c", "cc ora ana/gagal; "
                          "bagian jalan dilewati")

        # ---- B-02: denylist njero/njaba/aman njaba ----
        simbol_b02 = [
            ("syscall", "libc.so.6",
             'fungsi sc(n: utuh, a: utuh, b: utuh, c: utuh) '
             '-> utuh simbol "syscall"'),
            ("g_print", "libglib-2.0.so.0",
             'fungsi gp(s: &tulisan, sisa: variadic) '
             '-> kosong simbol "g_print"'),
            ("g_printerr", "libglib-2.0.so.0",
             'fungsi gp(s: &tulisan, sisa: variadic) '
             '-> kosong simbol "g_printerr"'),
            ("g_message", "libglib-2.0.so.0",
             'fungsi gp(s: &tulisan, sisa: variadic) '
             '-> kosong simbol "g_message"'),
            ("g_log", "libglib-2.0.so.0",
             'fungsi gp(d: &tulisan, l: utuh32, s: &tulisan, '
             'sisa: variadic) -> kosong simbol "g_log"'),
            ("mmap64", "libc.so.6",
             'fungsi mm(a: penunjuk, n: utuh, p: utuh32, '
             'f: utuh32, fd: utuh32, o: utuh) -> penunjuk '
             'simbol "mmap64"'),
            ("dlvsym", "libc.so.6",
             'fungsi dv(h: penunjuk, s: &tulisan, v: &tulisan) '
             '-> penunjuk simbol "dlvsym"'),
            ("dlmopen", "libc.so.6",
             'fungsi dv(n: utuh, s: &tulisan, f: utuh32) '
             '-> penunjuk simbol "dlmopen"'),
            ("pthread_create", "libc.so.6",
             'fungsi pc(t: &owah penunjuk, a: penunjuk, '
             'f: penunjuk, arg: penunjuk) -> utuh32 '
             'simbol "pthread_create"'),
            ("kill", "libc.so.6",
             'fungsi kl(pid: utuh32, sig: utuh32) -> utuh32 '
             'simbol "kill"'),
            ("raise", "libc.so.6",
             'fungsi rs(sig: utuh32) -> utuh32 simbol "raise"'),
            ("sqlite3_load_extension", "libsqlite3.so.0",
             'fungsi le(db: penunjuk, f: &tulisan, e: &tulisan, '
             'm: &owah penunjuk) -> utuh32 '
             'simbol "sqlite3_load_extension"'),
            ("sqlite3_exec", "libsqlite3.so.0",
             'fungsi ex(db: penunjuk, s: &tulisan, cb: penunjuk, '
             'a: penunjuk, m: &owah penunjuk) -> utuh32 '
             'simbol "sqlite3_exec"'),
            ("setenv", "libc.so.6",
             'fungsi se(n: &tulisan, v: &tulisan, o: utuh32) '
             '-> utuh32 simbol "setenv"'),
            ("unsetenv", "libc.so.6",
             'fungsi ue(n: &tulisan) -> utuh32 simbol "unsetenv"'),
            ("setuid", "libc.so.6",
             'fungsi su(n: utuh32) -> utuh32 simbol "setuid"'),
            ("printf_chk", "libc.so.6",
             'fungsi pc2(f: utuh32, s: &tulisan, sisa: variadic) '
             '-> utuh32 simbol "__printf_chk"'),
            ("libc_system", "libc.so.6",
             'fungsi sy(s: &tulisan) -> utuh32 '
             'simbol "__libc_system"'),
            ("wprintf", "libc.so.6",
             'fungsi wp(s: &tulisan, sisa: variadic) -> utuh32 '
             'simbol "wprintf"'),
            ("syslog", "libc.so.6",
             'fungsi sl(p: utuh32, s: &tulisan, sisa: variadic) '
             '-> kosong simbol "syslog"'),
            ("execveat", "libc.so.6",
             'fungsi ex(fd: utuh32, s: &tulisan, a: penunjuk, '
             'e: penunjuk, f: utuh32) -> utuh32 simbol "execveat"'),
            ("g_spawn_async", "libglib-2.0.so.0",
             'fungsi gs(d: &tulisan, a: penunjuk, e: penunjuk, '
             'f: utuh32, c: penunjuk, u: penunjuk, p: &owah utuh32, '
             'g: &owah penunjuk) -> bolean '
             'simbol "g_spawn_async"'),
            ("g_module_open", "libgmodule-2.0.so.0",
             'fungsi gm(s: &tulisan, f: utuh32) -> penunjuk '
             'simbol "g_module_open"'),
            ("setenvironmentvariablew", "kernel32.dll",
             'fungsi se(n: &tulisan, v: &tulisan) -> utuh32 '
             'simbol "SetEnvironmentVariableW"'),
        ]
        for simbol, soname, dek in simbol_b02:
            for blok in ("njero", "njaba"):
                u.ditolak(
                    f"b02-{blok}-{simbol}",
                    f'{blok} "{soname}":\n    {dek}\nnulis 1\n')
        u.ditolak("b02-aman-njaba-syscall", '''\
njaba "libc.so.6":
    aman fungsi sc(n: utuh, a: utuh, b: utuh, c: utuh) -> utuh simbol "syscall"
nulis 1
''')
        u.ditolak("b02-aman-njaba-g-print", '''\
njaba "libglib-2.0.so.0":
    aman fungsi gp(s: &tulisan, sisa: variadic) -> kosong simbol "g_print"
nulis 1
''')
        # Allowlist aman njaba: simbol asing ditolak klaim
        # aman-nya, simbol jinak diterima dan jalan.
        u.ditolak("b02-aman-njaba-asing", '''\
njaba "libuji038.so.1":
    aman fungsi pid() -> utuh32 simbol "uji038_pid"
nulis pid()
''', tandha="allowlist")
        kode, metu, galat = u.kompile_lan_jalan("b02-aman-jinak", '''\
njaba "libc.so.6":
    aman fungsi abs_c(x: utuh32) -> utuh32 simbol "abs"
    aman fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"
nulis abs_c(0 - 5), strlen_c("halo")
''')
        cathet("b02-aman-jinak", kode == 0 and metu == "5 4\n",
               f"kode={kode} metu={metu!r} galat={galat[:200]!r}")
        # Simbol yang sengaja diizinkan (socket) tetap
        # bisa dinyatakan; denylist bukan sandbox.
        kode, _, galat, _ = u.kompile("b02-socket-oleh", '''\
njero "libc.so.6":
    fungsi socket_c(d: utuh32, j: utuh32, p: utuh32) -> utuh32 simbol "socket"
nulis 1
''')
        cathet("b02-socket-oleh", kode == 0,
               f"kode={kode} galat={galat[:200]!r}")
        if ana_fixture:
            kode, metu, galat = u.kompile_lan_jalan(
                "b02-bebaya-njaba-asing", '''\
njaba "libuji038.so.1":
    bebaya fungsi pid() -> utuh32 simbol "uji038_pid"
bebaya:
    nulis pid()
''')
            cathet("b02-bebaya-njaba-asing",
                   kode == 0 and metu == "4242\n",
                   f"kode={kode} metu={metu!r} galat={galat[:200]!r}")

        # ---- B-03 + C-01: callback lan _Bool ----
        if ana_fixture:
            awal_cb = '''\
njero "libuji038.so.1":
    fungsi panggil1(f: penunjuk, k: penunjuk) -> utuh simbol "uji038_panggil1"
    fungsi panggil2(f: penunjuk, a: penunjuk, k: penunjuk) -> utuh simbol "uji038_panggil2"
    fungsi panggil3(f: penunjuk, a: penunjuk, b: penunjuk, k: penunjuk) -> utuh simbol "uji038_panggil3"
    fungsi panggil4(f: penunjuk, a: penunjuk, b: penunjuk, c: penunjuk, k: penunjuk) -> utuh simbol "uji038_panggil4"
iki cb = fungsi (a: penunjuk, b: penunjuk) -> utuh32:
    bebaya:
        nulis "cb a=", utuh_saka_penunjuk(a), " b=", utuh_saka_penunjuk(b)
    mbalekake dadi_utuh32(77)
'''
            kode, metu, galat = u.kompile_lan_jalan("b03-posisi", awal_cb + '''\
bebaya:
    iki (trampolin, konteks) = ffi_daftar_bali(cb)
    nulis "asil2=", panggil2(trampolin, penunjuk_saka_utuh(11), konteks)
    nulis "asil3=", panggil3(trampolin, penunjuk_saka_utuh(11), penunjuk_saka_utuh(22), konteks)
    nulis "asil4=", panggil4(trampolin, penunjuk_saka_utuh(11), penunjuk_saka_utuh(22), penunjuk_saka_utuh(33), konteks)
    nulis "asil1=", panggil1(trampolin, konteks)
''')
            cathet("b03-posisi-konteks",
                   kode == 0 and "cb a= 11" in metu
                   and metu.count("b= 22") == 2
                   and "cb a= 0  b= 0" in metu
                   and metu.count("= 77") == 4,
                   f"kode={kode} metu={metu!r} galat={galat[:200]!r}")
            kode, metu, galat = u.kompile_lan_jalan("b03-batal", awal_cb + '''\
bebaya:
    iki (trampolin, konteks) = ffi_daftar_bali(cb)
    nulis "batal=", ffi_batal_bali(konteks)
    nulis "asil=", panggil2(trampolin, penunjuk_saka_utuh(11), konteks)
    nulis "asil=", panggil2(trampolin, penunjuk_saka_utuh(11), konteks)
''')
            cathet("b03-sawise-batal-peling",
                   kode == 0 and "batal= true" in metu
                   and "cb a=" not in metu
                   and galat.count("peling: callback") == 1,
                   f"kode={kode} metu={metu!r} galat={galat[:200]!r}")
            kode, metu, galat = u.kompile_lan_jalan("b03-asing", awal_cb + '''\
bebaya:
    iki (trampolin, konteks) = ffi_daftar_bali(cb)
    nulis "asil=", panggil2(trampolin, penunjuk_saka_utuh(11), penunjuk_saka_utuh(12345))
''')
            cathet("b03-konteks-asing-peling",
                   kode == 0 and "asil= 0" in metu
                   and "cb a=" not in metu
                   and "peling: callback" in galat,
                   f"kode={kode} metu={metu!r} galat={galat[:200]!r}")

            kode, metu, galat = u.kompile_lan_jalan("c01-bool", '''\
njero "libuji038.so.1":
    fungsi boolaneh() -> bolean simbol "uji038_bool_aneh"
    fungsi boolbener() -> bolean simbol "uji038_bool_bener"
    fungsi gboolean_aneh() -> utuh32 simbol "uji038_bool_aneh"
tulis(boolaneh())
tulis(boolbener())
nulis gboolean_aneh() != 0
''')
            cathet("c01-bool-byte-ngisor",
                   kode == 0 and metu == "false\ntrue\ntrue\n",
                   f"kode={kode} metu={metu!r} galat={galat[:200]!r}")
        else:
            cathet_lewati("b03-c01", "fixture C ora ana")

        # ---- C-02: ELF hardening + RTLD_LOCAL ----
        kode, _, galat, binari = u.kompile("c02-elf", '''\
njaba "libc.so.6":
    fungsi abs_c(x: utuh32) -> utuh32 simbol "abs"
bebaya:
    nulis abs_c(0 - 5)
''')
        cathet("c02-elf-kompile", kode == 0, f"galat={galat[:200]!r}")
        if kode == 0 and shutil.which("readelf"):
            _, metu_h, _ = jalan(["readelf", "-hW", str(binari)],
                                 kerja, u.env)
            _, metu_l, _ = jalan(["readelf", "-lW", str(binari)],
                                 kerja, u.env)
            _, metu_d, _ = jalan(["readelf", "-dW", str(binari)],
                                 kerja, u.env)
            cathet("c02-elf-pie", "Type:                              DYN"
                   in metu_h, metu_h[:200])
            cathet("c02-elf-relro", "GNU_RELRO" in metu_l, metu_l[:300])
            cathet("c02-elf-bindnow", "BIND_NOW" in metu_d
                   and "FLAGS_1" in metu_d, metu_d[:300])
            cathet("c02-elf-runpath-origin", "$ORIGIN" in metu_d,
                   metu_d[:300])
            tumpukan = [b for b in metu_l.splitlines()
                        if "GNU_STACK" in b]
            cathet("c02-elf-stack-ora-rwe",
                   bool(tumpukan) and "RWE" not in tumpukan[0],
                   str(tumpukan))
            kode2, metu2, _ = jalan([str(binari)], kerja, u.env)
            cathet("c02-elf-jalan", kode2 == 0 and metu2 == "5\n",
                   f"kode={kode2} metu={metu2!r}")
            # Determinisme: kompile kapindho byte padha.
            kode3, _, _, binari3 = u.kompile("c02-elf2", '''\
njaba "libc.so.6":
    fungsi abs_c(x: utuh32) -> utuh32 simbol "abs"
bebaya:
    nulis abs_c(0 - 5)
''')
            cathet("c02-elf-deterministik",
                   kode3 == 0
                   and binari.read_bytes() == binari3.read_bytes())
        elif kode == 0:
            cathet_lewati("c02-elf-readelf", "readelf ora ana")

        if ana_fixture:
            # Pustaka ing jejere exe ketemu liwat RUNPATH
            # $ORIGIN tanpa LD_LIBRARY_PATH.
            kode, metu, galat = u.kompile_lan_jalan("c02-origin", '''\
njero "libuji038.so.1":
    fungsi pid() -> utuh32 simbol "uji038_pid"
nulis pid()
''')
            cathet("c02-runpath-origin-jalan",
                   kode == 0 and metu == "4242\n",
                   f"kode={kode} metu={metu!r} galat={galat[:200]!r}")
            # RTLD_LOCAL: pemakai ora oleh numpang simbol
            # penyedia sing wis kabukak.
            kode, metu, galat = u.kompile_lan_jalan("c02-lokal", '''\
bebaya:
    cocogake ffi_bukak_pustaka("libpenyedia038.so.1"):
        Kasil(h1):
            nulis "penyedia kabukak"
            cocogake ffi_bukak_pustaka("libpemakai038.so.1"):
                Kasil(h2):
                    nulis "pemakai kabukak GLOBAL"
                Kliru(e):
                    nulis "pemakai gagal LOCAL"
        Kliru(e):
            nulis "penyedia gagal:", e
''')
            cathet("c02-dlopen-lokal",
                   kode == 0 and "penyedia kabukak" in metu
                   and "pemakai gagal LOCAL" in metu
                   and "GLOBAL" not in metu,
                   f"kode={kode} metu={metu!r} galat={galat[:200]!r}")

        # PE: ASLR/NX lan CFG diklaim wiwit v0.46.2 (bit
        # GUARD_CF + load config + tabel target + priksa
        # panggilan ora langsung; rincian pie_cfg_0462).
        kode, _, galat, binari_pe = u.kompile("c02-pe", '''\
njaba "msvcrt.dll":
    fungsi abs_c(x: utuh32) -> utuh32 simbol "abs"
bebaya:
    nulis abs_c(0 - 5)
''', target="x86_64-pc-windows-gnu")
        pe = Path(str(binari_pe) + ".exe")
        if kode == 0 and pe.exists():
            data = pe.read_bytes()
            pe_off = struct.unpack_from("<I", data, 60)[0]
            opt = pe_off + 24
            dll_char = struct.unpack_from("<H", data, opt + 70)[0]
            cathet("c02-pe-aslr-nx",
                   dll_char & 0x0040 and dll_char & 0x0100
                   and dll_char & 0x0020,
                   f"DllCharacteristics={dll_char:#06x}")
            # v0.46.2: CFG saiki diklaim (GUARD_CF + load
            # config + tabel target; rincian ing
            # pie_cfg_0462_e2e.py).
            cathet("c02-pe-cfg-diklaim",
                   bool(dll_char & 0x4000),
                   f"DllCharacteristics={dll_char:#06x}")
        else:
            cathet("c02-pe-kompile", False,
                   f"kode={kode} galat={galat[:200]!r}")

        # ---- C-03: variadic pecahan aarch64 ----
        sumber_var = '''\
njero "libuji038.so.1":
    fungsi gvard(n: utuh, sisa: variadic) -> pecahan simbol "g_vard038"
tulis(gvard(2, 1.5, 2.5))
'''
        kode, _, galat, binari_arm = u.kompile(
            "c03-arm", sumber_var, target="aarch64-unknown-linux-musl")
        cathet("c03-aarch64-variadic-kompile", kode == 0,
               f"kode={kode} galat={galat[:200]!r}")
        if kode == 0 and shutil.which("readelf"):
            _, metu_h, _ = jalan(["readelf", "-hW", str(binari_arm)],
                                 kerja, u.env)
            cathet("c03-aarch64-pie",
                   "AArch64" in metu_h and "DYN" in metu_h,
                   metu_h[:200])
        kode, _, galat, _ = u.kompile("c03-arm32", '''\
njero "libuji038.so.1":
    fungsi gvard(n: utuh, sisa: variadic) -> pecahan simbol "g_vard038"
iki x: pecahan32 = dadi_pecahan32(1.5)
tulis(gvard(2, x, 2.5))
''', target="aarch64-unknown-linux-musl")
        cathet("c03-aarch64-variadic-pecahan32-kompile", kode == 0,
               f"kode={kode} galat={galat[:200]!r}")
        if ana_fixture:
            kode, metu, galat = u.kompile_lan_jalan("c03-x86", sumber_var)
            cathet("c03-x86-variadic-jalan",
                   kode == 0 and metu == "4\n",
                   f"kode={kode} metu={metu!r} galat={galat[:200]!r}")

    print(f"keamanan-bc-ffi: {lulus}/{lulus + len(gagal)} lulus"
          + (f", {lewati} lewati" if lewati else ""))
    if gagal:
        print("gagal:", ", ".join(gagal))
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
