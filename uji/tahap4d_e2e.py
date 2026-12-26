#!/usr/bin/env python3
"""E2E Tahap 4D Jowo v0.15.0: CLI/editor/alat ditulis Jowo.

Yang dibuktikan: binari utama `jowo` yang dikompile dari
kompiler/utama.jowo (CLI, REPL, proyek, rapikake, peling, ikon,
cache — semua ditulis Jowo) berperilaku sama dengan binari utama
bootstrap untuk permukaan CLI, dengan backend asli sebagai
satu-satunya jalur (nol Rust): --backend=rust, --backend rust,
--rust, dan backend = rust adalah galat migrasi v0.34.0,
--backend=asli tetap diterima, teks bantuan/versi 0.34.0.

Suite ini membangun binari Jowo generasi berikutnya memakai
binari utama bootstrap --backend=asli ke wadah sementara,
meletakkan pustaka/ di sampingnya (tanpa salinan jowo-rust),
lalu menguji. Bootstrap titik tetap ada di bagian bootstrap
(gen berikutnya byte-identik Linux x86_64).

Ringkesan "tahap4d: X/Y lulus"; metu 0 mung yen kabeh lulus.
Bagean sing dilewati amarga alat ilang dicithak LEWATI mawa sebab.
Jalankan: python3 uji/tahap4d_e2e.py [jalur-jowo-bootstrap]
TAHAP4D_MUNG=versi,lakokake,kompile,hansip,piranti,proyek,cache,
migrasi,repl,ngarep,jebakan,bootstrap mbatesi bagean.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
UTAMA = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
    or OYOD / "asil" / "jowo").resolve()
MUNG = {b.strip() for b in os.environ.get("TAHAP4D_MUNG", "").split(",") if b.strip()}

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


def lakokake(cmd, cwd=None, env=None, isian=None, wates=300):
    try:
        p = subprocess.run(cmd, cwd=cwd, env=env, input=isian,
                           capture_output=True, text=True, timeout=wates)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return -999, "", "timeout"


def bagean(jeneng):
    return not MUNG or jeneng in MUNG


def main():
    if not UTAMA.exists():
        print(f"LEWATI kabeh: binari Jowo bootstrap ora ana ing {UTAMA} "
              "(bukan lulus)")
        return 0
    kerja = Path(tempfile.mkdtemp(prefix="jowo-tahap4d-"))
    binari = kerja / "binari"
    binari.mkdir()
    jowo = binari / "jowo"
    kode, metu, galat = lakokake(
        [str(UTAMA), "--backend=asli", str(OYOD / "kompiler" / "utama.jowo"),
         "-o", str(jowo)], wates=600)
    if kode != 0:
        print(f"GAGAL mbangun binari Jowo gen1: {metu} {galat}")
        return 1
    # Tanpa salinan jowo-rust: flag lama harus galat migrasi,
    # bukan delegasi ke pendamping Rust.
    os.symlink(OYOD / "pustaka", binari / "pustaka")
    env = dict(os.environ)
    env["JOWO_CACHE"] = str(kerja / "cache")
    env.pop("JOWO_UTAMA_BIN", None)

    def j(*args, cwd=None, isian=None, env_tambahan=None, wates=300):
        e = dict(env)
        if env_tambahan:
            e.update(env_tambahan)
        return lakokake([str(jowo), *args], cwd=cwd or kerja, env=e,
                        isian=isian, wates=wates)

    def r(*args, cwd=None, isian=None, wates=300):
        return lakokake([str(UTAMA), *args], cwd=cwd or kerja, env=env,
                        isian=isian, wates=wates)

    halo = kerja / "halo.jowo"
    halo.write_text('nulis "Halo, Jowo!"\n')

    if bagean("versi"):
        print("== versi/bantuan")
        kode, metu, _ = j("--version")
        priksa("versi", kode == 0 and metu.strip() == "jowo 0.34.0 — basa pamrograman Jowo", metu)
        kode, metu, _ = j("--help")
        priksa("bantuan menyebut backend asli satu-satunya jalur",
               kode == 0 and "backend asli" in metu, metu[:300])
        kode, metu, galat = j("--pilihan-aneh")
        priksa("pilihan ora dikenal metu 1", kode == 1 and "ora dikenal" in galat, galat)
        kode, metu, galat = j("ora-ana.jowo")
        priksa("berkas ilang metu 1", kode == 1 and galat.startswith("jowo: "), galat)

    if bagean("lakokake"):
        print("== lakokake langsung/-c/stdin")
        kode, metu, galat = j(str(halo))
        priksa("lakokake berkas", kode == 0 and metu == "Halo, Jowo!\n", f"{kode} {metu} {galat}")
        kode, metu, _ = j("-c", 'nulis "saka -c"', "siji", "loro")
        priksa("-c", kode == 0 and metu == "saka -c\n", metu)
        kode, metu, _ = j("-c", "nulis cacah_argumen()\nnulis argumen(1)", "siji", "-o")
        priksa("argumen program -c apa anane", kode == 0 and metu == "2\n-o\n", metu)
        kode, metu, _ = j("-", isian='nulis "saka stdin"\n')
        priksa("stdin -", kode == 0 and metu == "saka stdin\n", metu)
        kode, metu, _ = j(isian='nulis "pipa"\n')
        priksa("stdin pipa tanpa argumen", kode == 0 and metu == "pipa\n", metu)
        kode, metu, galat = j("-c", "iki x: utuh = \"20\"")
        priksa("Bosok -c label <prentah>",
               kode == 1 and galat.startswith("Bosok! Kode mu bosok!") and "<prentah>" in galat, galat)
        kode, metu, galat = j("-", isian="iki x: utuh = \"20\"\n")
        priksa("Bosok stdin label <stdin>",
               kode == 1 and "<stdin>" in galat, galat)
        metu_kode = kerja / "metu.jowo"
        metu_kode.write_text("metu(7)\n")
        kode, metu, galat = j(str(metu_kode))
        priksa("kode metu program diterusake", kode == 7, str(kode))
        # Diferensial lawan binari utama backend asli.
        for jeneng, args, isian in [
            ("halo", [str(halo)], None),
            ("-c aritmetika", ["-c", "nulis 7 / 2\nnulis 7.0 / 2.0"], None),
            ("stdin", ["-"], 'nulis "padha"\n'),
        ]:
            kj, mj, gj = j(*args, isian=isian)
            kr, mr, gr = r("--backend=asli", *args, isian=isian)
            priksa(f"diferensial {jeneng}", (kj, mj) == (kr, mr),
                   f"gen=({kj},{mj!r}) utama=({kr},{mr!r})")

    if bagean("kompile"):
        print("== kompile/target/ikon")
        weton = kerja / "halo-binari"
        kode, metu, galat = j(str(halo), "-o", str(weton))
        priksa("kompile -o", kode == 0 and weton.exists() and "-> binari" in metu, galat)
        if weton.exists():
            kode, metu, _ = lakokake([str(weton)])
            priksa("binari asil mlaku", kode == 0 and metu == "Halo, Jowo!\n", metu)
        weton_pe = kerja / "halo-windows"
        kode, metu, galat = j("--target", "x86_64-pc-windows-gnu", str(halo),
                              "-o", str(weton_pe))
        exe = kerja / "halo-windows.exe"
        priksa("kompile PE nambah .exe",
               kode == 0 and exe.exists() and exe.read_bytes()[:2] == b"MZ", galat)
        kode, metu, galat = j("--target", "x86_64-pc-windows-msvc", str(halo),
                              "-o", str(kerja / "x"))
        priksa("target MSVC ditolak jelas migrasi",
               kode == 1 and "tidak didukung backend asli" in galat
               and "x86_64-pc-windows-gnu" in galat, galat)
        kode, metu, galat = j("--target", "sparc64-unknown-linux-gnu", str(halo),
                              "-o", str(kerja / "x"))
        priksa("target asing ditolak menyebut tiga target asli",
               kode == 1 and "tidak didukung backend asli" in galat
               and "sudah dihapus pada v0.34.0" in galat, galat)
        # Regresi: anotasi ekstensi asil<mbokmenawa<tulisan>,tulisan>
        # (waca_baris_stdin) lan mbokmenawa<utuh> (rampung_gabung)
        # kudu dikompile backend Jowo tanpa panik indeks.
        mbok = kerja / "mbok.jowo"
        mbok.write_text(
            "nganggo sistem\n"
            'cocogake sistem.waca_baris_stdin("prompt> "):\n'
            "    Kasil(mbok):\n"
            "        cocogake mbok:\n"
            "            Ana(baris):\n"
            "                nulis baris\n"
            "            OraAna:\n"
            '                nulis "eof"\n'
            "    Kliru(e):\n"
            "        nulis e\n")
        weton_mbok = kerja / "mbok-binari"
        kode, metu, galat = j(str(mbok), "-o", str(weton_mbok))
        priksa("kompile waca_baris_stdin ora panik",
               kode == 0 and weton_mbok.exists(), galat)
        if weton_mbok.exists():
            kode, metu, _ = lakokake([str(weton_mbok)], isian="halo\n")
            priksa("waca_baris_stdin mlaku",
                   kode == 0 and metu == "prompt> halo\n", metu)
        # Regresi: simpen_bita ngliwati 8 MiB (binari kompiler dhewe
        # 8,9 MB) kudu kasil; pesen galat bita ora sah kudu nyebut
        # angka indeks/regane, dudu "<fungsi>".
        gedhe = kerja / "gedhe.jowo"
        gedhe.write_text(
            "iki bita: dhaptar<utuh> = []\n"
            "kanggo i ing 0 nganti 9000000:\n"
            "    tambah(bita, 65)\n"
            f'cocogake simpen_bita("{kerja}/gedhe.bin", bita):\n'
            "    Kasil(n):\n"
            "        nulis n\n"
            "    Kliru(e):\n"
            "        nulis e\n"
            f'cocogake simpen_bita("{kerja}/gedhe2.bin", [65, 300]):\n'
            "    Kasil(n):\n"
            "        nulis n\n"
            "    Kliru(e):\n"
            "        nulis e\n")
        kode, metu, galat = j("--tanpa-cache", str(gedhe))
        priksa("simpen_bita 9 MiB lan pesen indeks angka",
               kode == 0 and "9000001" in metu
               and "indeks 1 regane 300" in metu, metu + galat)
        # Regresi: contoh web rute_mlaku (http.layani_alamat +
        # isi_dalan) kudu bisa dikompile kompiler Jowo; biyen
        # gagal 'web_layani_alamat'/'web_isi_dalan' ora ana.
        tahap3c = OYOD / "uji" / "fixtures" / "contoh-lama" / "tahap3c_web" / "utama.jowo"
        weton_3c = kerja / "tahap3c"
        kode, metu, galat = j("kompile", str(tahap3c), "-o", str(weton_3c))
        ok3c = kode == 0 and weton_3c.exists()
        if ok3c:
            kode2, metu2, galat2 = lakokake([str(weton_3c)], wates=60)
            ok3c = kode2 == 0 and "HASIL: LULUS" in metu2
            metu, galat = metu2, galat2
        priksa("kompile+jlan contoh tahap3c web rute", ok3c, metu + galat)
        ikon = OYOD / "aset" / "jowo-icon-512.png"
        if ikon.exists():
            weton_ikon = kerja / "halo-ikon"
            kode, metu, galat = j(str(halo), "-o", str(weton_ikon),
                                  "--ikon", str(ikon))
            desktop = kerja / "halo-ikon.desktop"
            salinan = kerja / "halo-ikon-ikon.png"
            priksa("ikon Linux launcher .desktop",
                   kode == 0 and desktop.exists() and salinan.exists()
                   and "Exec=" in desktop.read_text(), f"{kode} {galat}")
            kode, metu, galat = j(str(halo), "--ikon", str(ikon))
            priksa("ikon tanpa -o ditolak", kode == 1, galat)
        else:
            LEWATI.append("ikon: aset/jowo-icon-512.png ora ana")

    if bagean("hansip"):
        print("== hansip")
        kode, metu, galat = j("hansip", str(halo))
        priksa("hansip aman", kode == 0 and metu.startswith("Hansip: aman."), metu)
        bosok = kerja / "bosok.jowo"
        bosok.write_text('iki x: utuh = "20"\n')
        kode, metu, galat = j("hansip", str(bosok))
        priksa("hansip Bosok", kode == 1 and galat.startswith("Bosok! Kode mu bosok!"), galat)
        kode, metu, galat = j("hansip", "--help")
        priksa("hansip --help", kode == 0 and "hansip" in metu.lower(), metu[:80])
        kode, metu, galat = j("hansip", "-", isian='nulis "aman"\n')
        priksa("hansip stdin", kode == 0 and "<stdin>" in metu, metu)

    if bagean("piranti"):
        print("== rapikake/peling")
        kode, metu, galat = j("rapikake", "-", isian="iki   x=1\nnulis x\n")
        priksa("rapikake stdin", kode == 0 and metu == "iki x = 1\nnulis x\n", repr(metu))
        kode, metu, galat = j("rapikake", "--priksa", "-", isian="iki   x=1\n")
        priksa("rapikake --priksa durung rapi metu 1",
               kode == 1 and "durung rapi" in metu, f"{kode} {metu}")
        kode, metu, galat = j("peling", "-", isian="fungsi f() -> utuh:\n    iki x = 1\n    mbalekake 2\nnulis f()\n")
        priksa("peling J002", kode == 0 and "peling[J002]" in metu, metu)
        kode, metu, galat = j("peling", "--kenceng", "-", isian="fungsi f() -> utuh:\n    iki x = 1\n    mbalekake 2\nnulis f()\n")
        priksa("peling --kenceng metu 1", kode == 1, str(kode))
        kode, metu, galat = j("peling", "-", isian='nulis "resik"\n')
        priksa("peling resik", kode == 0 and "ora ana peling" in metu, metu)

    if bagean("proyek"):
        print("== proyek")
        wadhah = kerja / "proyek-uji"
        wadhah.mkdir()
        kode, metu, galat = j("anyar", "tuladha", cwd=wadhah)
        proyek = wadhah / "tuladha"
        priksa("anyar", kode == 0 and (proyek / "jowo.proyek").exists()
               and (proyek / "utama.jowo").exists(), galat)
        kode, metu, galat = j("anyar", "tuladha", cwd=wadhah)
        priksa("anyar nimpa ditolak", kode == 1, galat)
        kode, metu, galat = j("bangun", cwd=proyek)
        priksa("bangun", kode == 0 and (proyek / "asil" / "tuladha").exists(), galat)
        kode, metu, galat = j("lakokake", cwd=proyek)
        priksa("lakokake proyek", kode == 0 and metu.strip() != "", f"{kode} {galat}")
        kode, metu, galat = j("uji", cwd=proyek)
        priksa("uji proyek", kode == 0 and "lulus" in metu, f"{kode} {metu} {galat}")
        kode, metu, galat = j("hansip", cwd=proyek)
        priksa("hansip proyek", kode == 0 and "Hansip:" in metu, metu)

    if bagean("cache"):
        print("== cache")
        cache = kerja / "cache-uji"
        e = {"JOWO_CACHE": str(cache)}
        kode, metu, _ = j(str(halo), env_tambahan=e)
        entri = list((cache / "kompile").glob("*/binari")) if (cache / "kompile").exists() else []
        priksa("cache miss nulis entri", kode == 0 and len(entri) == 1, str(entri))
        if entri:
            mtime = entri[0].stat().st_mtime_ns
            time.sleep(0.02)
            kode, metu, _ = j(str(halo), env_tambahan=e)
            priksa("cache hit ora kompile maneh",
                   kode == 0 and entri[0].stat().st_mtime_ns == mtime)
            # Rusak entri: kudu dikompile maneh, ora dilakokake.
            with open(entri[0], "ab") as f:
                f.write(b"rusak")
            kode, metu, galat = j(str(halo), env_tambahan=e)
            priksa("cache rusak dikompile maneh",
                   kode == 0 and metu == "Halo, Jowo!\n", f"{kode} {galat}")
        kode, metu, galat = j("--resikake-cache", env_tambahan=e)
        priksa("resikake-cache", kode == 0 and not (cache / "kompile").exists(), metu)
        kode, metu, galat = j("--tanpa-cache", str(halo), env_tambahan=e)
        priksa("tanpa-cache ora nulis",
               kode == 0 and not (cache / "kompile").exists(), metu)

    if bagean("migrasi"):
        print("== galat migrasi flag lama (nol Rust)")
        bebarengan = kerja / "bebarengan.jowo"
        bebarengan.write_text(
            "bebarengan fungsi halo() -> tulisan:\n"
            "    mbalekake \"halo\"\n"
            "nulis lakokake_bebarengan(halo())\n")
        kode, metu, galat = j(str(bebarengan))
        priksa("bebarengan bawaan asli jalan (async inti)",
               kode == 0 and metu == "halo\n", f"{kode} {metu} {galat}")
        kode, metu, galat = j("--backend=asli", "-c", 'nulis "asli"')
        priksa("--backend=asli tetap diterima",
               kode == 0 and metu == "asli\n", f"{kode} {metu} {galat}")
        for jeneng, args in (
                ("--backend=rust", ("--backend=rust", "-c", 'nulis "x"')),
                ("--backend rust", ("--backend", "rust", "-c", 'nulis "x"')),
                ("--rust", ("--rust", str(halo)))):
            kode, metu, galat = j(*args)
            priksa(f"galat migrasi {jeneng}",
                   kode != 0 and metu == ""
                   and "sudah dihapus pada Jowo v0.34.0" in galat,
                   f"{kode} {metu!r} {galat}")
        kode, metu, galat = j("--backend=aneh", str(halo))
        priksa("backend ora dikenal", kode == 1 and "ora dikenal" in galat, galat)
        # backend = rust di berkas proyek juga galat migrasi;
        # backend = asli tetap diterima.
        proyek = kerja / "proyek-migrasi"
        proyek.mkdir()
        (proyek / "utama.jowo").write_text('nulis "proyek"\n')
        (proyek / "jowo.proyek").write_text(
            "jeneng = migrasi\nutama = utama.jowo\nbackend = rust\n")
        kode, metu, galat = j("lakokake", cwd=proyek)
        priksa("galat migrasi backend = rust proyek",
               kode != 0 and "sudah dihapus pada Jowo v0.34.0" in galat,
               f"{kode} {metu!r} {galat}")
        (proyek / "jowo.proyek").write_text(
            "jeneng = migrasi\nutama = utama.jowo\nbackend = asli\n")
        kode, metu, galat = j("lakokake", cwd=proyek)
        priksa("backend = asli proyek tetap diterima",
               kode == 0 and metu == "proyek\n",
               f"{kode} {metu!r} {galat}")

    if bagean("repl"):
        print("== repl")
        kode, metu, galat = j("-i", isian="iki x = 20\nx + 22\nmetu\n")
        priksa("repl sesi lan ekspresi",
               kode == 0 and "42" in metu and "jowo> " in metu, f"{metu} {galat}")
        kode, metu, galat = j("-i", isian="yen bener:\n    nulis \"blok\"\n\nmetu\n")
        priksa("repl blok", kode == 0 and "blok" in metu, f"{metu} {galat}")
        kode, metu, galat = j("-i", isian="pitulung\nmetu\n")
        priksa("repl pitulung", kode == 0 and "metu" in metu, metu[:200])

    if bagean("ngarep"):
        print("== kompatibilitas priksa/kompile")
        kode, metu, galat = j("priksa", str(halo))
        priksa("priksa ringkes", kode == 0 and metu.strip() != "", galat)
        kode, metu, galat = j("priksa", "--sintaks", str(halo))
        priksa("priksa --sintaks", kode == 0, galat)
        weton = kerja / "halo-ngarep"
        kode, metu, galat = j("kompile", str(halo), "-o", str(weton))
        priksa("kompile ngarep", kode == 0 and weton.exists(), galat)
        kode, metu, galat = j("kompile", "--target", "aneh", str(halo))
        priksa("kompile target aneh metu 2", kode == 2, str(kode))
        bosok = kerja / "bosok2.jowo"
        bosok.write_text('iki x: utuh = "20"\n')
        kode, metu, galat = j("priksa", str(bosok))
        priksa("priksa Bosok metu 1", kode == 1 and galat.startswith("Bosok!"), galat)

    if bagean("jebakan"):
        print("== PATH jebakan toolchain")
        jebakan = kerja / "jebakan"
        jebakan.mkdir()
        tandha = kerja / "toolchain-ditimbali"
        for jeneng in ["rustc", "cargo", "cc", "gcc", "clang", "as", "ld"]:
            skrip = jebakan / jeneng
            skrip.write_text(f"#!/bin/sh\ntouch {tandha}\nexit 99\n")
            skrip.chmod(0o755)
        e = {"PATH": f"{jebakan}:/usr/bin:/bin"}
        kode, metu, galat = j(str(halo), env_tambahan=e)
        priksa("lakokake gawan tanpa toolchain",
               kode == 0 and metu == "Halo, Jowo!\n" and not tandha.exists(),
               f"{kode} {galat}")
        weton = kerja / "halo-jebakan"
        kode, metu, galat = j(str(halo), "-o", str(weton), env_tambahan=e)
        priksa("kompile gawan tanpa toolchain",
               kode == 0 and weton.exists() and not tandha.exists(), galat)

    if bagean("bootstrap"):
        print("== bootstrap gen2=gen3")
        gen2 = kerja / "jowo-gen2"
        kode, metu, galat = lakokake(
            [str(jowo), "kompile", str(OYOD / "kompiler" / "utama.jowo"),
             "-o", str(gen2)], cwd=kerja, env=env, wates=1800)
        priksa("gen1 ngompile kompiler dadi gen2", kode == 0 and gen2.exists(), galat[-500:])
        if gen2.exists():
            # Binari Jowo butuh pustaka/ ing jejere; gen2 ana ing
            # wadhah kerja, dadi pasang symlink pustaka repo ing kana.
            tautan = kerja / "pustaka"
            if not tautan.exists():
                tautan.symlink_to(OYOD / "pustaka")
            gen3 = kerja / "jowo-gen3"
            kode, metu, galat = lakokake(
                [str(gen2), "kompile", str(OYOD / "kompiler" / "utama.jowo"),
                 "-o", str(gen3)], cwd=kerja, env=env, wates=1800)
            padha = gen3.exists() and gen2.read_bytes() == gen3.read_bytes()
            priksa("gen2=gen3 byte-identik", kode == 0 and padha, galat[-500:])
            kode, metu, galat = lakokake([str(gen2), "--version"], env=env)
            priksa("gen2 mlaku", kode == 0 and "0.34.0" in metu, metu)

    for lewati in LEWATI:
        print(f"LEWATI {lewati}")
    print(f"tahap4d: {CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        for g in GAGAL:
            print(f"  GAGAL {g}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
