#!/usr/bin/env python3
"""Regresi v0.40.0: Bangun Laras dari IDE/CLI dan galat cithakan.

Memeriksa akar laporan pengguna:
- binari hasil Bangun Laras ada di asil/<jeneng> dan IDE
  menampilkan jalur persis + ukuran serta folder asil/ di pohon;
- template .cithakan rusak (termasuk yang tidak bertipe) gagal
  pada priksa/bangun, bukan fallback dinamis diam-diam;
- `jowo bangun inti.jowo` di proyek Laras diteruskan ke
  `jowo laras bangun`, dan berkas .jowo lepas di folder mana pun
  bisa dikompile tanpa jowo.proyek (target dan -o bekerja).

Pakai: python3 uji/laras_ide_040_e2e.py [jalur-jowo]
Bukti VM Linux saja; HP/Winlator/PC belum terbukti di sini.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil/jowo")
ENV = dict(os.environ)
ENV.setdefault("JOWO_PUSTAKA", str(OYOD / "pustaka"))

lulus = 0
gagal = []


def cek(nama, kondisi, detail=""):
    global lulus
    if kondisi:
        lulus += 1
        print(f"  ok  {nama}")
    else:
        gagal.append(nama)
        print(f"GAGAL {nama} {detail}")


def jalan(args, cwd=None):
    return subprocess.run([str(JOWO)] + args, cwd=cwd, env=ENV,
                          capture_output=True, text=True, timeout=300)


def salin_contoh(tujuan):
    shutil.copytree(OYOD / "contoh-laras", tujuan)
    shutil.rmtree(tujuan / "asil", ignore_errors=True)
    return tujuan


def main():
    print(f"kompiler: {JOWO}")
    with tempfile.TemporaryDirectory(prefix="jowo-040-") as td:
        td = Path(td)

        # --- Template rusak tidak bertipe: galat keras ---
        proyek = salin_contoh(td / "rusak")
        (proyek / "cithakan/rusak.cithakan").write_text(
            "<p>{% yen %}</p>\n", encoding="utf-8")
        r = jalan(["laras", "priksa", str(proyek)])
        cek("cithakan rusak tidak bertipe: priksa gagal",
            r.returncode != 0 and "rusak.cithakan:1" in r.stdout + r.stderr
            and "Ndandani:" in r.stdout + r.stderr,
            (r.stdout + r.stderr)[-400:])
        r = jalan(["laras", "bangun", str(proyek)])
        cek("cithakan rusak tidak bertipe: bangun gagal tanpa binari",
            r.returncode != 0 and not (proyek / "asil/contoh-laras").exists()
            and "galat cithakan:" in r.stdout + r.stderr,
            (r.stdout + r.stderr)[-400:])

        # --- Kalebu hilang dan interpolasi script ---
        for jeneng, isi, tandha in [
            ("kalebu", '{% kalebu "ora-ana.cithakan" %}\n', "ora-ana.cithakan"),
            ("script", "<script>{{ jeneng }}</script>\n", "script"),
        ]:
            proyek = salin_contoh(td / jeneng)
            (proyek / f"cithakan/{jeneng}.cithakan").write_text(
                isi, encoding="utf-8")
            r = jalan(["laras", "priksa", str(proyek)])
            cek(f"cithakan {jeneng} rusak: priksa gagal menyebut berkas",
                r.returncode != 0 and f"{jeneng}.cithakan" in r.stdout + r.stderr
                and tandha in r.stdout + r.stderr,
                (r.stdout + r.stderr)[-400:])

        # --- Contoh sah: bangun, bangun ulang, jalur persis ---
        proyek = salin_contoh(td / "sah laras")
        r = jalan(["laras", "bangun", str(proyek)])
        binari = proyek / "asil/laras-app"  # folder berspasi -> laras-app
        cek("contoh sah bangun: binari asil/laras-app ada (folder berspasi)",
            r.returncode == 0 and binari.is_file() and binari.stat().st_size > 0
            and f"Binari produksi Laras: {binari}" in r.stdout,
            (r.stdout + r.stderr)[-400:])
        r = jalan(["laras", "bangun", str(proyek)])
        cek("bangun ulang: ringkasan cithakan tetap tampil",
            r.returncode == 0 and "cithakan terkompile" in r.stdout,
            (r.stdout + r.stderr)[-400:])

        # --- jowo bangun inti.jowo di Laras + subfolder ---
        proyek = salin_contoh(td / "cli-laras")
        r = jalan(["bangun", "inti.jowo"], cwd=proyek)
        cek("jowo bangun inti.jowo di Laras diteruskan ke laras bangun",
            r.returncode == 0 and "jowo laras bangun" in r.stdout
            and (proyek / "asil/cli-laras").is_file(),
            (r.stdout + r.stderr)[-400:])
        r = jalan(["bangun", "../inti.jowo"], cwd=proyek / "pangolah")
        cek("jowo bangun ../inti.jowo dari subfolder Laras",
            r.returncode == 0 and "laras.konfig" in r.stdout,
            (r.stdout + r.stderr)[-400:])

        # --- Berkas lepas tanpa proyek, spasi, impor lokal ---
        acak = td / "folder acak"
        (acak / "sub").mkdir(parents=True)
        (acak / "pitulung.jowo").write_text(
            'fungsi sapa() -> tulisan:\n    mbalekake "halo impor"\n',
            encoding="utf-8")
        (acak / "program.jowo").write_text(
            'nganggo "pitulung.jowo" dadi pitulung\nnulis pitulung.sapa()\n',
            encoding="utf-8")
        r = jalan(["bangun", str(acak / "program.jowo")], cwd=td)
        cek("berkas lepas tanpa proyek: binari di samping berkas",
            r.returncode == 0 and (acak / "program").is_file()
            and str(acak / "program") in r.stdout,
            (r.stdout + r.stderr)[-400:])
        if (acak / "program").is_file():
            r2 = subprocess.run([str(acak / "program")], capture_output=True,
                                text=True, timeout=30)
            cek("binari berkas lepas jalan (impor lokal)",
                r2.returncode == 0 and "halo impor" in r2.stdout, r2.stdout)
        r = jalan(["bangun", "../program.jowo", "-o", "metu"],
                  cwd=acak / "sub")
        cek("berkas lepas -o dari subfolder",
            r.returncode == 0 and (acak / "sub/metu").is_file(),
            (r.stdout + r.stderr)[-400:])
        r = jalan(["bangun", str(acak / "program.jowo"), "--target",
                   "aarch64-unknown-linux-gnu", "-o", str(acak / "program-arm")])
        data = (acak / "program-arm").read_bytes()[:20] \
            if (acak / "program-arm").is_file() else b""
        cek("berkas lepas target aarch64",
            r.returncode == 0 and data[:4] == b"\x7fELF"
            and int.from_bytes(data[18:20], "little") == 183,
            (r.stdout + r.stderr)[-300:])
        r = jalan(["bangun", str(acak / "program.jowo"), "--target",
                   "x86_64-pc-windows-gnu"])
        cek("berkas lepas target Windows jadi .exe di samping berkas",
            r.returncode == 0 and (acak / "program.exe").is_file()
            and (acak / "program.exe").read_bytes()[:2] == b"MZ",
            (r.stdout + r.stderr)[-300:])
        r = jalan(["bangun"], cwd=td)
        cek("bangun tanpa berkas/proyek: pesan menyebut berkas lepas",
            r.returncode != 0 and "jowo bangun <berkas.jowo>" in r.stderr,
            r.stderr[-300:])

        # --- Proyek biasa tetap jalan ---
        biasa = td / "biasa"
        biasa.mkdir()
        r = jalan(["anyar", "halo-proyek"], cwd=biasa)
        cek("jowo anyar proyek biasa", r.returncode == 0, r.stderr[-300:])
        r = jalan(["bangun"], cwd=biasa / "halo-proyek")
        cek("jowo bangun proyek jowo.proyek",
            r.returncode == 0
            and (biasa / "halo-proyek/asil/halo-proyek").is_file(),
            (r.stdout + r.stderr)[-300:])

    # --- IDE statis: tiga mode simpan semua tab + asil terlihat ---
    ide = OYOD / "ide-jowo"
    logika = (ide / "src/logika.jowo").read_text(encoding="utf-8")
    raster = (ide / "src/raster.jowo").read_text(encoding="utf-8")
    aksi = (ide / "src/aksi.jowo").read_text(encoding="utf-8")
    inti = (ide / "inti.jowo").read_text(encoding="utf-8")
    js = (ide / "aset/aplikasi.js").read_text(encoding="utf-8")
    cek("logika ringkesan jalur+ukuran+sebab galat",
        "ringkesan_bangun_laras" in logika and "baris_galat_kapisan" in logika
        and "wadhah_abot_wit" in logika)
    cek("Raster simpan semua tab Laras + segarkan asil/cithakan",
        "r_simpen_kabeh_laras" in raster
        and "r_anyarake_wit_asil" in raster
        and "r_segarake_cithakan_kompile" in raster)
    cek("Native simpan semua tab Laras + segarkan asil/cithakan",
        "simpen_kabeh_laras" in aksi and "anyarake_wit_asil" in aksi
        and "segarake_cithakan_kompile" in aksi)
    cek("HTML backend Laras + gawe_laras + ringkesan",
        "gawe_laras" in inti and "h_ringkesan_bangun" in inti
        and '"bangun-laras"' in inti and "wadhah_abot_wit" in inti)
    cek("HTML JS perintah Laras + simpan semua tab + pohon asil",
        "cithakan-laras" in js and "simpenKabehLaras" in js
        and "anyarakePohonAsil" in js and "segarkanTabCithakan" in js)

    print(f"\n{lulus} lulus, {len(gagal)} gagal")
    if gagal:
        print("gagal:", ", ".join(gagal))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
