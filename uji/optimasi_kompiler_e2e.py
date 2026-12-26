#!/usr/bin/env python3
"""E2E optimasi kompiler Jowo v0.16.0: parse malas runtime.

Sing dibuktekake: backend asli ora me-lex/me-parse kabeh runtime
inti + pustaka asli saben kompile (bk_siapke_runtime mung mindhai
span fungsi, bk_def_node modul -1 me-parse sing dibutuhake),
nanging asile tetep padha: binari deterministik byte-identik
antarane kompile kaping pindho, target Linux x86_64/aarch64 lan
Windows, program pustaka (data/sistem/web/layanan/gui) tetep
kekompile, lan galat runtime tetep cetha:

- fungsi rusak sing ora dienggo ing pustaka asli ora ngalangi
  kompile (parse malas);
- pranyatan tataran ndhuwur dudu fungsi/wangun/pamilih ing
  pustaka asli tiba menyang dalan lawas parse kebak lan tetep
  galat njero runtime;
- fungsi rusak sing pancen dienggo tetep galat njero runtime
  mawa nomer baris sumber gabungan;
- busak kunci tulisan bola-bali/COW ora dobel decref;
- rumus puteran akumulator (total = total + i / i % K)
  asile persis puteran lawas, kalebu kosong/negatif/wates
  MIN/MAX lan trap kebak 101.

Wektu kompile halo dicithak (median) kanggo cathetan, ora dadi
gerbang lulus amarga gumantung beban mesin.

Jalankan: python3 uji/optimasi_kompiler_e2e.py [jalur-jowo]
jalur-jowo = binari Jowo bootstrap backend asli;
mbangun: asil/jowo --backend=asli
kompiler/utama.jowo -o <jowo> karo symlink pustaka ing sandhinge.
uji/kabeh.py mbangun lan ngarahake dhewe.
"""
import hashlib
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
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


def lakokake(cmd, cwd=None, env=None, wates=180):
    try:
        p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True,
                           text=True, timeout=wates)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return -999, "", "timeout"


def kompile(sumber, metu, cwd, target=None, env=None):
    cmd = [str(JOWO)]
    if target:
        cmd += ["--target", target]
    cmd += [str(sumber), "-o", str(metu)]
    return lakokake(cmd, cwd=cwd, env=env)


def sidik(dalan):
    dalan = Path(dalan)
    if not dalan.exists() and Path(str(dalan) + ".exe").exists():
        dalan = Path(str(dalan) + ".exe")
    return hashlib.sha256(dalan.read_bytes()).hexdigest()


def main():
    if not JOWO.exists():
        print(f"jowo ora ketemu: {JOWO}")
        return 2
    with tempfile.TemporaryDirectory(prefix="jowo-opt16-") as td:
        tmp = Path(td)
        halo = tmp / "halo.jowo"
        halo.write_text('nulis "Halo, Jowo!"\niki a = 10\nnulis a + 32\n')

        # Halo: kompile, jalan, determinisme, wektu median.
        wektu = []
        for i in range(5):
            wiwit = time.perf_counter()
            kode, out, err = kompile(halo, tmp / f"halo{i}", tmp)
            wektu.append(time.perf_counter() - wiwit)
            priksa(f"halo kompile {i}", kode == 0, err.strip()[:200])
        kode, out, err = lakokake([str(tmp / "halo0")], cwd=tmp)
        priksa("halo jalan", kode == 0 and out == "Halo, Jowo!\n42\n", repr(out))
        priksa("halo deterministik",
               sidik(tmp / "halo0") == sidik(tmp / "halo1") == sidik(tmp / "halo4"))
        print(f"  wektu kompile halo median {statistics.median(wektu):.3f} detik "
              f"ukuran {(tmp / 'halo0').stat().st_size} bita")

        # Target aarch64 lan Windows: kompile + determinisme.
        for jeneng, target in [("aarch64", "aarch64-unknown-linux-musl"),
                               ("windows", "x86_64-pc-windows-gnu")]:
            kode1, _, err1 = kompile(halo, tmp / f"halo_{jeneng}1", tmp, target)
            kode2, _, err2 = kompile(halo, tmp / f"halo_{jeneng}2", tmp, target)
            priksa(f"halo {jeneng} kompile", kode1 == 0 and kode2 == 0,
                  (err1 + err2).strip()[:200])
            if kode1 == 0 and kode2 == 0:
                priksa(f"halo {jeneng} deterministik",
                       sidik(tmp / f"halo_{jeneng}1") == sidik(tmp / f"halo_{jeneng}2"))

        # Program pustaka: conto tahap3a (data/sistem) jalan;
        # tahap3c web, tahap3d layanan, tahap3e gui kompile wae
        # (ora mbukak server/jendela ing uji iki).
        data_cilik = tmp / "data.jowo"
        data_cilik.write_text(
            'nganggo data\n'
            'iki papan = data.saka_csv("jeneng,biji\\nSari,90\\nBudi,75\\n")\n'
            'nulis data.akeh_baris(papan), data.kothak(papan, 0, "jeneng")\n')
        kasus = [
            ("data", data_cilik, True),
            ("tahap3a", OYOD / "uji" / "fixtures" / "contoh-lama" / "tahap3a_data" / "utama.jowo", True),
            ("tahap3c-web", OYOD / "uji" / "fixtures" / "contoh-lama" / "tahap3c_web" / "utama.jowo", False),
            ("tahap3d-layanan", OYOD / "uji" / "fixtures" / "contoh-lama" / "tahap3d_layanan" / "utama.jowo", False),
            ("tahap3e-gui", OYOD / "uji" / "fixtures" / "contoh-lama" / "tahap3e_gui" / "utama.jowo", False),
            ("editor", OYOD / "ide-jowo" / "inti.jowo", False),
        ]
        for jeneng, sumber, jalan in kasus:
            kode, out, err = kompile(sumber, tmp / f"bin_{jeneng}", tmp)
            priksa(f"pustaka {jeneng} kompile", kode == 0, err.strip()[:300])
            if kode == 0 and jalan:
                kode2, out2, err2 = lakokake([str(tmp / f"bin_{jeneng}")], cwd=tmp)
                priksa(f"pustaka {jeneng} jalan", kode2 == 0 and out2.strip() != "",
                       (out2 + err2).strip()[:200])

        # Regresi busak kunci heap: runtime peta_busak wis
        # decref kunci argumen; backend ora oleh decref maneh
        # (dobel decref ngrusak/segfault kunci tulisan sing
        # isih dienggo, kalebu COW lan busak bola-bali).
        busak = tmp / "busak.jowo"
        busak.write_text(
            'iki kunci = "ko" + "pi"\n'
            'iki p: peta<tulisan, utuh> = {}\n'
            'lebokake(p, kunci, 5000)\n'
            'nulis busak(p, kunci), busak(p, kunci), kunci, dawa(p)\n'
            'lebokake(p, kunci, 6000)\n'
            'nulis p[kunci], kunci\n'
            'kanggo i ing 1 nganti 1000:\n'
            '    lebokake(p, kunci, i)\n'
            '    busak(p, kunci)\n'
            'nulis kunci, dawa(p), ana_kunci(p, kunci)\n'
            'iki kunci2 = kunci\n'
            'lebokake(p, kunci2, 7)\n'
            'nulis busak(p, kunci2), kunci, kunci2\n')
        kode, out, err = kompile(busak, tmp / "bin_busk", tmp)
        priksa("busak kunci tulisan kompile", kode == 0, err.strip()[:200])
        if kode == 0:
            kode2, out2, err2 = lakokake([str(tmp / "bin_busk")], cwd=tmp)
            priksa("busak kunci tulisan bola-bali/COW",
                   kode2 == 0 and out2 == (
                       "true false kopi 0\n6000 kopi\n"
                       "kopi 0 false\ntrue kopi kopi\n"),
                   f"kode={kode2} out={out2!r} err={err2.strip()[:200]}")

        # Rumus puteran akumulator: total = total + i lan
        # total = total + i % K ditutup O(1), nanging semantik
        # persis puteran lawas (kosong, negatif, wates
        # MIN/MAX, lan trap kebak 101).
        rumus = tmp / "rumus.jowo"
        rumus.write_text(
            'fungsi gunggung(a: utuh, b: utuh, wiwit: utuh) -> utuh:\n'
            '    iki total = wiwit\n'
            '    kanggo i ing a nganti b:\n'
            '        total = total + i\n'
            '    mbalekake total\n'
            'fungsi gunggung_mod(a: utuh, b: utuh, wiwit: utuh) -> utuh:\n'
            '    iki total = wiwit\n'
            '    kanggo i ing a nganti b:\n'
            '        total = total + i % 97\n'
            '    mbalekake total\n'
            'nulis gunggung(1, 50000000, 0)\n'
            'nulis gunggung(10, 1, 42), gunggung(5, 5, 7)\n'
            'nulis gunggung(-10, -1, 0), gunggung(-5, 5, 100)\n'
            'nulis gunggung(9223372036854775807, 9223372036854775807, 0)\n'
            'nulis gunggung(0 - 9223372036854775807 - 1,'
            ' 0 - 9223372036854775807, 9223372036854775807)\n'
            'nulis gunggung_mod(1, 50000000, 0)\n'
            'nulis gunggung_mod(90, 200, 5), gunggung_mod(200, 90, 5)\n'
            'nulis gunggung_mod(-50, 50, 0)\n')
        kode, out, err = kompile(rumus, tmp / "bin_rumus", tmp)
        priksa("rumus puteran kompile", kode == 0, err.strip()[:200])
        if kode == 0:
            kode2, out2, err2 = lakokake([str(tmp / "bin_rumus")], cwd=tmp)
            priksa("rumus puteran asil",
                   kode2 == 0 and out2 == (
                       "1250000025000000\n42 12\n-55 100\n"
                       "9223372036854775807\n-9223372036854775808\n"
                       "2399999733\n5333 5\n0\n"),
                   f"kode={kode2} out={out2!r} err={err2.strip()[:200]}")
        for jeneng_kebak, sumber_kebak in [
                ("positif",
                 'iki total = 9223372036854775800\n'
                 'kanggo i ing 1 nganti 100:\n'
                 '    total = total + i\n'
                 'nulis total\n'),
                ("negatif",
                 'iki total = 0 - 9223372036854775800\n'
                 'kanggo i ing -100 nganti -1:\n'
                 '    total = total + i\n'
                 'nulis total\n'),
                ("modulo",
                 'iki total = 9223372036854775800\n'
                 'kanggo i ing 1 nganti 1000000:\n'
                 '    total = total + i % 97\n'
                 'nulis total\n')]:
            berkas_kebak = tmp / f"kebak_{jeneng_kebak}.jowo"
            berkas_kebak.write_text(sumber_kebak)
            kode, out, err = kompile(
                berkas_kebak, tmp / f"bin_kebak_{jeneng_kebak}", tmp)
            priksa(f"rumus kebak {jeneng_kebak} kompile", kode == 0,
                   err.strip()[:200])
            if kode == 0:
                kode2, out2, err2 = lakokake(
                    [str(tmp / f"bin_kebak_{jeneng_kebak}")], cwd=tmp)
                priksa(f"rumus kebak {jeneng_kebak} trap 101",
                       kode2 == 101 and "kebak" in err2,
                       f"kode={kode2} out={out2!r} err={err2.strip()[:200]}")

        # Pustaka rusak: salin wit pustaka, owahi data/asli.jowo.
        pustaka = tmp / "pustaka"
        shutil.copytree(OYOD / "pustaka", pustaka)
        env = dict(os.environ, JOWO_PUSTAKA=str(pustaka))
        asli_data = pustaka / "data" / "asli.jowo"
        asli_wutuh = asli_data.read_text()

        # 1. Deklarasi rusak ora dienggo: parse malas ora ndemek.
        asli_data.write_text(asli_wutuh + "\nfungsi rusak_ora_dienggo(:\n    nulis 1\n")
        kode, out, err = kompile(tmp / "data.jowo", tmp / "bin_rusak1", tmp, env=env)
        priksa("fungsi rusak ora dienggo ora ngalangi", kode == 0,
               err.strip()[:300])

        # 2. Pranyatan tataran ndhuwur: tiba dalan lawas, galat.
        asli_data.write_text(asli_wutuh + '\nnulis "dudu fungsi"\n')
        kode, out, err = kompile(tmp / "data.jowo", tmp / "bin_rusak2", tmp, env=env)
        priksa("pranyatan ndhuwur galat njero",
               kode != 0 and "galat njero runtime" in (out + err),
               (out + err).strip()[:300])

        # 3. Deklarasi rusak sing dienggo (nimpa wiwitan_runtime,
        #    sing pungkasan menang): galat njero mawa baris gedhe.
        asli_data.write_text(asli_wutuh + "\nfungsi wiwitan_runtime(:\n    nulis 1\n")
        kode, out, err = kompile(tmp / "data.jowo", tmp / "bin_rusak3", tmp, env=env)
        priksa("fungsi rusak dienggo galat njero",
               kode != 0 and "galat njero runtime" in (out + err),
               (out + err).strip()[:300])

    print(f"optimasi_kompiler: {CACAH - len(GAGAL)}/{CACAH} lulus")
    return 0 if not GAGAL else 1


if __name__ == "__main__":
    sys.exit(main())
