#!/usr/bin/env python3
"""Uji FFI C-ABI + runtime Tahap 2 backend asli.

Kompile program .jowo nganggo --backend=asli (PATH jebakan
rustc/cc/as/ld), lakokake, lan priksa wetone: libc, SQLite dinamis,
callback GTK ing Xvfb yen ana, socket/proses/unicode/waktu, galat
FFI, penolakan Hansip, determinisme, ELF dinamis, lan RSS loop
alokasi/drop.

Lakokake: python3 uji/ffi_e2e.py
Binari jowo: $JOWO_BIN utawa asil/jowo.
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")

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


def lakokake(prentah, cwd, env=None, wektu=30):
    return subprocess.run(
        prentah, cwd=cwd, env=env,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=wektu,
    )


def bungkus_bebaya(sumber):
    # Fixture lawas nganggo builtin bebaya FFI; bungkus kabeh
    # isine ing blok bebaya tanpa ngowahi fixture dhewe.
    # Deklarasi njero/wangun tetep ing njaba blok.
    baris = sumber.split("\n")
    metu = []
    ing_blok = False
    for b in baris:
        if not ing_blok and b and not b[0].isspace() and \
                not b.startswith(("njero", "wangun", "pamilih",
                                  "nglakoni", "watak", "fungsi",
                                  "nganggo", "#")):
            metu.append("bebaya:")
            ing_blok = True
        if ing_blok and b.strip():
            metu.append("    " + b)
        else:
            metu.append(b)
    return "\n".join(metu)


def kompile_lan_lakokake(kerja, jeneng, sumber, env_jebakan, wektu=30):
    berkas = kerja / f"{jeneng}.jowo"
    berkas.write_text(sumber, encoding="utf-8")
    binari = kerja / jeneng
    asil = lakokake(
        [str(JOWO), "--backend=asli", str(berkas), "-o", str(binari)],
        kerja, env=env_jebakan)
    if asil.returncode != 0:
        return None, asil
    return lakokake([str(binari)], kerja, env={"PATH": "/usr/bin:/bin"},
                    wektu=wektu), asil


def main():
    global lewati
    if not JOWO.exists():
        print(f"GAGAL binari jowo ora ana: {JOWO}")
        return 1
    with tempfile.TemporaryDirectory(prefix="jowo-ffi-uji-") as tmp:
        kerja = Path(tmp)
        # PATH jebakan: rustc/cc/as/ld ora oleh diundang backend asli.
        jebakan = kerja / "jebakan"
        jebakan.mkdir()
        cathetan = kerja / "jebakan.log"
        for alat in ("rustc", "cc", "gcc", "clang", "as", "ld"):
            skrip = jebakan / alat
            skrip.write_text(
                f"#!/bin/sh\necho {alat} >> {cathetan}\nexit 99\n")
            skrip.chmod(0o755)
        env_jebakan = {"PATH": str(jebakan), "HOME": str(kerja)}

        kasus = [
            ("libc", """
njero "libc.so.6":
    fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"
    fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"
    fungsi getpid_c() -> utuh32 simbol "getpid"
tulis(abs_c(0 - 42))
tulis(strlen_c("halo Jowo"))
tulis(utuh32_dadi_utuh(getpid_c()) > 0)
""", "42\n9\ntrue\n"),
            ("pecahan-libm", """
njero "libm.so.6":
    fungsi sqrt_c(x: pecahan) -> pecahan simbol "sqrt"
    fungsi sqrtf_c(x: pecahan32) -> pecahan32 simbol "sqrtf"
    fungsi pow_c(x: pecahan, y: pecahan) -> pecahan simbol "pow"
tulis(sqrt_c(144.0))
tulis(pow_c(2.0, 10.0))
iki x: pecahan32 = dadi_pecahan32(1.5)
tulis(x + x)
""", "12\n1024\n3.0\n"),
            ("bita-out-mbok", """
njero "libc.so.6":
    fungsi memcmp_c(a: &dhaptar<utuh>, b: &dhaptar<utuh>, n: utuh) -> utuh32 simbol "memcmp"
    fungsi getenv_c(nama: &tulisan) -> mbokmenawa<tulisan> simbol "getenv"
    fungsi strtol_c(s: &tulisan, pungkasan: &owah penunjuk, dhasar: utuh32) -> utuh simbol "strtol"
iki a: dhaptar<utuh> = [72, 97, 108, 111]
iki b: dhaptar<utuh> = [72, 97, 108, 111]
tulis(memcmp_c(a, b, 4))
iki pungkasan: penunjuk = penunjuk_kosong()
tulis(strtol_c("12345", pungkasan, 10))
tulis(penunjuk_ana(pungkasan))
cocogake getenv_c("JOWO_FFI_uji_ora_ana_12345"):
    Ana(x):
        tulis(x)
    OraAna:
        tulis("ora-ana-env")
fungsi bali_siji(w: penunjuk, konteks: penunjuk) -> utuh32:
    mbalekake dadi_utuh32(7)
bebaya:
    iki pasangan = ffi_daftar_bali(bali_siji)
    tulis(penunjuk_ana(pasangan.0))
    tulis(ffi_bali_aktif(pasangan.1))
    tulis(ffi_batal_bali(pasangan.1))
    tulis(ffi_bali_aktif(pasangan.1))
    tulis(ffi_batal_bali(pasangan.1))
""", "0\n12345\ntrue\nora-ana-env\ntrue\ntrue\ntrue\nfalse\nfalse\n"),
            ("sqlite-dinamis", bungkus_bebaya(
                (OYOD / "uji/fixtures/contoh-lama/ffi_sqlite/utama.jowo")
                .read_text(encoding="utf-8")),
             None),  # weton dipriksa perangan ing ngisor
            ("dlopen-bawaan", """
bebaya fungsi priksa(jeneng: tulisan) -> kosong:
    iki asil = ffi_bukak_pustaka(jeneng)
    cocogake asil:
        Kasil(h):
            tulis("kasil")
            tulis(ffi_simbol_ana(h, "sqlite3_open"))
            tulis(ffi_simbol_ana(h, "ora_ana_simbol_iki"))
            iki tutup = ffi_tutup_pustaka(h)
            cocogake tutup:
                Kasil(x):
                    tulis("ditutup")
                Kliru(e):
                    tulis(e)
        Kliru(e):
            tulis(e)
bebaya:
    priksa("libsqlite3.so.0")
    priksa("liboraana123.so.0")
    priksa("/tmp/libjahat.so")
""", None),
            ("runtime", (OYOD / "uji/fixtures/contoh-lama/runtime_asli/utama.jowo")
             .read_text(encoding="utf-8"), None),
            ("statis-tetep", 'tulis("halo")\n', "halo\n"),
        ]
        weton = {}
        for jeneng, sumber, dikarepake in kasus:
            asil, kompile = kompile_lan_lakokake(
                kerja, jeneng.replace("-", "_"), sumber, env_jebakan)
            if asil is None:
                cathet(jeneng, False,
                       kompile.stderr.decode("utf-8", "replace")[:300])
                continue
            teks = asil.stdout.decode("utf-8", "replace")
            weton[jeneng] = teks
            if dikarepake is not None:
                cathet(jeneng, asil.returncode == 0 and teks == dikarepake,
                       f"kode={asil.returncode} weton={teks!r}")
            else:
                cathet(jeneng, asil.returncode == 0,
                       f"kode={asil.returncode} weton={teks!r} "
                       + asil.stderr.decode("utf-8", "replace")[:200])
        cathet("sqlite-isi",
               "Arin\n17\n" in weton.get("sqlite-dinamis", ""))
        cathet("dlopen-galat-cetha",
               "cannot open shared object" in weton.get("dlopen-bawaan", "")
               and "ora sah" in weton.get("dlopen-bawaan", ""))
        cathet("runtime-isi",
               "halo-soket" in weton.get("runtime", "")
               and "runtime-rampung" in weton.get("runtime", ""))
        cathet("ora-ana-piranti-njaba", not cathetan.exists())

        # ELF dinamis vs statis + determinisme.
        binari_libc = kerja / "libc"
        if binari_libc.exists() and shutil.which("readelf"):
            asil = lakokake(["readelf", "-l", "-d", str(binari_libc)], kerja)
            teks = asil.stdout.decode("utf-8", "replace")
            cathet("elf-dinamis",
                   "INTERP" in teks and "libc.so.6" in teks
                   and "RWE" not in teks)
            asil2 = lakokake(
                [str(JOWO), "--backend=asli", str(kerja / "libc.jowo"),
                 "-o", str(kerja / "libc2")], kerja, env=env_jebakan)
            cathet("deterministik",
                   asil2.returncode == 0
                   and (kerja / "libc2").read_bytes()
                   == binari_libc.read_bytes())
        binari_statis = kerja / "statis_tetep"
        if binari_statis.exists() and shutil.which("readelf"):
            asil = lakokake(["readelf", "-l", str(binari_statis)], kerja)
            cathet("elf-statis-tanpa-interp",
                   b"INTERP" not in asil.stdout)

        # Hansip nolak FFI mbebayani lan dalan pustaka.
        for jeneng, sumber in [
            ("hansip-format-string", """
njero "libc.so.6":
    fungsi printf_c(s: &tulisan) -> utuh32 simbol "printf"
tulis(printf_c("halo"))
"""),
            ("hansip-dalan-pustaka", """
njero "/tmp/libjahat.so":
    fungsi x() -> utuh32
tulis(x())
"""),
            ("hansip-system", """
njero "libc.so.6":
    fungsi system_c(s: &tulisan) -> utuh32 simbol "system"
tulis(system_c("ls"))
"""),
        ]:
            berkas = kerja / f"{jeneng}.jowo"
            berkas.write_text(sumber, encoding="utf-8")
            asil = lakokake([str(JOWO), "hansip", str(berkas)], kerja,
                            env=env_jebakan)
            cathet(jeneng,
                   asil.returncode != 0
                   and b"Bosok!" in asil.stderr + asil.stdout,
                   asil.stderr.decode("utf-8", "replace")[:200])

        # Flag lama --backend=rust adalah galat migrasi v0.34.0:
        # ditolak jelas, tidak menjalankan kompiler apa pun, dan
        # tidak menghasilkan binari.
        asil = lakokake(
            [str(JOWO), "--backend=rust", str(kerja / "libc.jowo"),
             "-o", str(kerja / "libc_rust")], kerja, env=env_jebakan)
        cathet("backend-rust-galat-migrasi",
               asil.returncode != 0
               and b"sudah dihapus pada Jowo v0.34.0" in asil.stderr + asil.stdout
               and not (kerja / "libc_rust").exists())

        # Galat dlopen fungsi dinamis: trap Jawa, dudu segfault.
        asil, kompile = kompile_lan_lakokake(kerja, "dinamis_gagal", """
njero dinamis "liboraana123.so.0":
    fungsi x() -> utuh32
tulis(x())
""", env_jebakan)
        cathet("dinamis-gagal-cetha",
               asil is not None and asil.returncode == 101
               and b"ora bisa mbukak pustaka" in asil.stderr,
               "" if asil is None else
               f"kode={asil.returncode} {asil.stderr[:200]!r}")

        # Perbaikan A-07/A-08: pustaka uji dhewe kanggo
        # alignment argumen tumpukan sawise bali pecahan,
        # registry cekelan pustaka, lan callback sawise tutup.
        cc = shutil.which("cc") or shutil.which("gcc")
        if cc:
            (kerja / "libuji.c").write_text("""
long uji_rata10(long a,long b,long c,long d,long e,long f,
                long g,long h,long i,long j){
    return a+b+c+d+e+f+g+h+i+j+8;}
double uji_rata_double(double a,double b,double c,double d,
                       double e,double f,double g,double h,
                       double i,double j){
    return a+b+c+d+e+f+g+h+i+j+8.0;}
int uji_tambah32(int a,int b){return a+b;}
static int (*cb_simpan)(void*,void*); static void* k_simpan;
void uji_simpan_cb(void* f, void* k){
    cb_simpan=(int(*)(void*,void*))f; k_simpan=k;}
long uji_jalankan_simpan(void){
    if(!cb_simpan) return -1;
    return cb_simpan((void*)222,k_simpan);}
""")
            gawe = lakokake(
                [cc, "-shared", "-fPIC", "-o",
                 str(kerja / "libuji.so.1"), str(kerja / "libuji.c")],
                kerja)
            env_uji = {"PATH": "/usr/bin:/bin",
                       "LD_LIBRARY_PATH": str(kerja)}
            for jeneng, sumber, dikarepake in [
                ("rata-sawise-pecahan", """
njero "libm.so.6":
    fungsi sqrt_c(x: pecahan) -> pecahan simbol "sqrt"
    fungsi sqrtf_c(x: pecahan32) -> pecahan32 simbol "sqrtf"
njero "libuji.so.1":
    fungsi rata(a: utuh, b: utuh, c: utuh, d: utuh, e: utuh, f: utuh, g: utuh, h: utuh, i: utuh, j: utuh) -> utuh simbol "uji_rata10"
    fungsi ratad(a: pecahan, b: pecahan, c: pecahan, d: pecahan, e: pecahan, f: pecahan, g: pecahan, h: pecahan, i: pecahan, j: pecahan) -> pecahan simbol "uji_rata_double"
tulis(sqrt_c(144.0))
tulis(rata(1,2,3,4,5,6,7,8,9,10))
tulis(sqrtf_c(dadi_pecahan32(16.0)))
tulis(rata(1,2,3,4,5,6,7,8,9,10))
tulis(ratad(1.0,2.0,3.0,4.0,5.0,6.0,7.0,8.0,9.0,10.0))
tulis(rata(1,2,3,4,5,6,7,8,9,10))
""", "12\n63\n4.0\n63\n63\n63\n"),
                ("registry-cekelan-pustaka", """
njero dinamis "libuji.so.1":
    fungsi tambah32_c(a: utuh32, b: utuh32) -> utuh32 simbol "uji_tambah32"
bebaya:
    tulis(ffi_tutup_pustaka(penunjuk_saka_utuh(4096)))
    tulis(ffi_simbol_ana(penunjuk_saka_utuh(4096), "uji_tambah32"))
    tulis(ffi_tutup_pustaka(penunjuk_kosong()))
    cocogake ffi_bukak_pustaka("libuji.so.1"):
        Kasil(h):
            tulis(ffi_simbol_ana(h, "uji_tambah32"))
            tulis(ffi_tutup_pustaka(h))
            tulis(ffi_tutup_pustaka(h))
            tulis(ffi_simbol_ana(h, "uji_tambah32"))
            cocogake ffi_bukak_pustaka("libuji.so.1"):
                Kasil(h2):
                    tulis(ffi_simbol_ana(h2, "uji_tambah32"))
                    tulis(ffi_tutup_pustaka(h2))
                Kliru(e): tulis(e)
        Kliru(e): tulis(e)
    tulis(tambah32_c(20, 22))
    tulis("rampung")
""", None),
                ("callback-sawise-tutup", """
njero "libuji.so.1":
    fungsi simpan_cb(f: penunjuk, k: penunjuk) -> kosong simbol "uji_simpan_cb"
    fungsi jalankan_simpan() -> utuh simbol "uji_jalankan_simpan"
iki cb = fungsi (a: penunjuk, b: penunjuk) -> utuh32:
    tulis("cb-mlaku")
    mbalekake dadi_utuh32(5)
bebaya:
    iki (trampolin, konteks) = ffi_daftar_bali(cb)
    simpan_cb(trampolin, konteks)
    tulis(jalankan_simpan())
    cocogake ffi_bukak_pustaka("libuji.so.1"):
        Kasil(h):
            tulis(ffi_tutup_pustaka(h))
        Kliru(e): tulis(e)
    tulis(ffi_bali_aktif(konteks))
    tulis(jalankan_simpan())
    tulis("rampung")
""", "cb-mlaku\n5\nOk(())\nfalse\n0\nrampung\n"),
            ]:
                berkas = kerja / f"{jeneng.replace('-', '_')}.jowo"
                berkas.write_text(sumber, encoding="utf-8")
                kompile = lakokake(
                    [str(JOWO), "--backend=asli", str(berkas),
                     "-o", str(kerja / jeneng.replace("-", "_"))],
                    kerja, env=env_jebakan)
                if kompile.returncode != 0 or gawe.returncode != 0:
                    cathet(jeneng, False,
                           kompile.stderr.decode("utf-8", "replace")[:300])
                    continue
                asil = lakokake(
                    [str(kerja / jeneng.replace("-", "_"))],
                    kerja, env=env_uji)
                try:
                    teks = asil.stdout.decode("utf-8")  # kudu sah
                    utf8_sah = True
                except UnicodeDecodeError:
                    teks = asil.stdout.decode("utf-8", "replace")
                    utf8_sah = False
                if dikarepake is not None:
                    ok = (asil.returncode == 0 and teks == dikarepake
                          and utf8_sah)
                else:
                    ok = (asil.returncode == 0 and utf8_sah
                          and teks.count("ora dikenal utawa wis ditutup") == 2
                          and "true\nOk(())\n" in teks
                          and "false\ntrue\nOk(())\n42\nrampung\n" in teks)
                cathet(jeneng, ok,
                       f"kode={asil.returncode} weton={teks!r} "
                       + asil.stderr.decode("utf-8", "replace")[:200])
        else:
            lewati += 1
            print("lewati rata/registry/callback (cc ora ana)")

        # Callback GTK ing Xvfb yen ana.
        if shutil.which("xvfb-run"):
            sumber = bungkus_bebaya(
                (OYOD / "uji/fixtures/contoh-lama/ffi_gtk/utama.jowo")
                .read_text(encoding="utf-8"))
            berkas = kerja / "ffi_gtk.jowo"
            berkas.write_text(sumber, encoding="utf-8")
            kompile = lakokake(
                [str(JOWO), "--backend=asli", str(berkas),
                 "-o", str(kerja / "ffi_gtk")], kerja, env=env_jebakan)
            if kompile.returncode != 0:
                cathet("gtk-callback", False,
                       kompile.stderr.decode("utf-8", "replace")[:300])
            else:
                asil = lakokake(
                    ["xvfb-run", "-a", str(kerja / "ffi_gtk")], kerja,
                    env={"PATH": "/usr/bin:/bin", "HOME": str(kerja)},
                    wektu=60)
                teks = asil.stdout.decode("utf-8", "replace")
                cathet("gtk-callback",
                       asil.returncode == 0
                       and teks.count("callback-mlaku") == 1
                       and "gtk-rampung" in teks,
                       f"kode={asil.returncode} weton={teks!r}")
        else:
            lewati += 1
            print("lewati gtk-callback (xvfb-run ora ana)")

        # RSS loop alokasi/drop: anget dhisik, banjur ukur tuwuh.
        asil, kompile = kompile_lan_lakokake(kerja, "rss", """
fungsi rss_kb() -> utuh:
    iki isi = waca_berkas("/proc/self/status")
    iki wiwit = 0
    kanggo i ing 0 nganti dawa(isi) - 6:
        yen potong_tulisan(isi, i, i + 6) == "VmRSS:":
            wiwit = i + 6
    iki n = 0
    iki i = wiwit
    nalika i < dawa(isi) lan aksara(isi, i) != 10:
        iki b = aksara(isi, i)
        yen b >= 48 lan b <= 57:
            n = n * 10 + b - 48
        i = i + 1
    mbalekake n
fungsi puteran(cacah: utuh) -> utuh:
    iki gunggung = 0
    kanggo p ing 0 nganti cacah:
        iki d: dhaptar<tulisan> = []
        kanggo i ing 0 nganti 50:
            tambah(d, "tulisan-" + dadi_tulisan(i) + "-kanggo-uji")
        gunggung = gunggung + dawa(d)
    mbalekake gunggung
tulis(puteran(2000))
tulis(rss_kb())
tulis(puteran(20000))
tulis(rss_kb())
""", env_jebakan, wektu=120)
        if asil is None or asil.returncode != 0:
            cathet("rss-stabil", False,
                   "" if asil is None else asil.stderr.decode()[:200])
        else:
            baris = asil.stdout.decode().strip().split("\n")
            try:
                rss1, rss2 = int(baris[1]), int(baris[3])
                cathet("rss-stabil", rss2 - rss1 < 4096,
                       f"rss {rss1} -> {rss2} kB")
            except (IndexError, ValueError):
                cathet("rss-stabil", False, f"weton={baris!r}")

    print(f"\nffi_e2e: {lulus} lulus, {len(gagal)} gagal, {lewati} lewati")
    if gagal:
        print("gagal:", ", ".join(gagal))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
