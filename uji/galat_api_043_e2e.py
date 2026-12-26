#!/usr/bin/env python3
"""Regresi v0.43.0: pesan galat dan konsistensi API.

Yang dibuktikan dari keluaran nyata binari:
- Galat kode Hansip berbentuk Bosok dengan berkas:baris:kolom,
  cuplikan, Sebabe, dan tepat satu Ndandani (Ndandani tertanam
  dari priksa/jinising/parser tidak diduplikasi saran generik).
- Galat FFI/registry (ekspansi) tidak menduplikasi baris
  berkas:baris:kolom.
- Galat lingkungan (berkas hilang, bukan .jowo, backend lama)
  bukan Bosok, berbahasa Jawa, dan membawa Ndandani contoh.
- Istilah basi deklarasi/kabeneran/jembar ditolak dengan arahan
  migrasi; penangan sebagai nama variabel biasa tetap sah.
- Alias builtin lama (lingkungan) tetap jalan tetapi peling
  J011 mengarahkan ke nama baku (sakubeng), sekali per berkas,
  dan tidak memperingatkan nama lokal yang membayanginya.
- Template Laras hilang dan db_jinis tidak sah dilaporkan
  dengan berkas/baris dan Ndandani lewat jowo laras priksa.

Jalankan: JOWO=/jalur/jowo python3 uji/galat_api_043_e2e.py
"""
import os
import subprocess
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
            or OYOD / "asil" / "jowo")
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def mlaku(args, cwd=None):
    env = dict(os.environ, JOWO_TANPA_CACHE="1",
               JOWO_DALAN=str(OYOD / "pustaka"),
               JOWO_PUSTAKA=str(OYOD / "pustaka"))
    r = subprocess.run([str(JOWO)] + args, capture_output=True,
                       text=True, timeout=120, cwd=cwd, env=env)
    return r.returncode, r.stdout + r.stderr


def berkas(w, jeneng, sumber):
    p = w / jeneng
    p.write_text(sumber)
    return p


def main():
    with tempfile.TemporaryDirectory() as td:
        w = Path(td)

        # Galat kode: Bosok + lokasi + Sebabe + satu Ndandani.
        p = berkas(w, "jeneng.jowo",
                   "fungsi utama():\n    nulis jeneng_ora_ana\n")
        kode, metu = mlaku(["hansip", str(p)])
        priksa("galat jeneng Bosok lokasi Sebabe Ndandani",
               kode != 0 and "Bosok! Kode mu bosok!" in metu
               and f"{p}:2:5:" in metu and "Sebabe:" in metu
               and metu.count("Ndandani:") == 1, metu)

        # Ndandani tertanam (wadah umom) tidak diduplikasi.
        p = berkas(w, "wadah.jowo",
                   "wadah umom cacah: utuh = 0\n"
                   "fungsi utama():\n    nulis cacah\n")
        kode, metu = mlaku(["hansip", str(p)])
        priksa("wadah umom siji Ndandani persis",
               kode != 0 and "Bosok!" in metu
               and metu.count("Ndandani:") == 1
               and "gawe_atom(0)" in metu
               and "wadah umom iku data sing dienggo bareng" in metu,
               metu)

        # Istilah basi diarahkan migrasi, tepat satu Ndandani.
        for jeneng, sumber, baku in [
                ("deklarasi", "deklarasi utama():\n    nulis 1\n",
                 "fungsi"),
                ("kabeneran",
                 "fungsi utama():\n    iki x: kabeneran = bener\n",
                 "bolean"),
                ("jembar", "jembar x = 1\nfungsi utama():\n"
                 "    nulis x\n", "wadah")]:
            p = berkas(w, f"lawas_{jeneng}.jowo", sumber)
            kode, metu = mlaku(["hansip", str(p)])
            priksa(f"istilah basi {jeneng} ditolak menyang {baku}",
                   kode != 0 and "Bosok!" in metu and baku in metu
                   and metu.count("Ndandani:") == 1, metu)

        # penangan sebagai nama variabel biasa tetap sah.
        p = berkas(w, "penangan.jowo",
                   "fungsi utama():\n    iki penangan = 1\n"
                   "    nulis penangan\n")
        kode, metu = mlaku(["hansip", str(p)])
        priksa("penangan nama variabel sah", kode == 0, metu)

        # FFI/registry: baris lokasi tidak dobel.
        p = berkas(w, "ffi.jowo",
                   "fungsi utama():\n"
                   "    iki q = penunjuk_saka_utuh(0)\n    nulis q\n")
        kode, metu = mlaku(["hansip", str(p)])
        priksa("FFI bebaya Bosok tanpa baris dobel",
               kode != 0 and "Bosok!" in metu
               and metu.count("builtin bebaya") == 1
               and f"{p}:2:13:" in metu
               and metu.count("Ndandani:") == 1, metu)

        # Galat lingkungan: bukan Bosok, Jawa, ada Ndandani.
        kode, metu = mlaku(["hansip", "ora-ana-xyz.jowo"], cwd=w)
        priksa("berkas hilang dudu Bosok + Ndandani",
               kode != 0 and "Bosok" not in metu
               and "berkas utawa wadhah ora ketemu" in metu
               and "No such file" not in metu
               and "Ndandani:" in metu, metu)
        kode, metu = mlaku(["hansip", str(w)])
        priksa("dudu layang .jowo + Ndandani",
               kode != 0 and "Bosok" not in metu
               and "Ndandani:" in metu, metu)
        kode, metu = mlaku(["--backend=rust", "x.jowo"], cwd=w)
        priksa("backend lawas Jawa + Ndandani",
               kode != 0 and "Bosok" not in metu
               and "wis dibusak" in metu and "Ndandani:" in metu
               and "sudah dihapus" not in metu, metu)
        kode, metu = mlaku(["--xyz"], cwd=w)
        priksa("pilihan ora dikenal dudu Bosok",
               kode != 0 and "Bosok" not in metu
               and "pilihan ora dikenal" in metu, metu)

        # Alias lama: jalan, peling J011 sekali, arah nama baku.
        p = berkas(w, "alias.jowo",
                   "fungsi utama():\n"
                   "    nulis lingkungan(\"HOME\")\n"
                   "    nulis lingkungan(\"PATH\")\n")
        kode, metu = mlaku(["hansip", str(p)])
        priksa("alias lingkungan isih jalan Hansip", kode == 0, metu)
        kode, metu = mlaku(["peling", str(p)])
        priksa("peling J011 lingkungan menyang sakubeng sepisan",
               kode == 0 and metu.count("J011") == 1
               and "'lingkungan'" in metu and "sakubeng" in metu,
               metu)
        kode, metu = mlaku(["peling", "--kenceng", str(p)])
        priksa("peling J011 kenceng metu 1", kode == 1, metu)
        p = berkas(w, "bayangan.jowo",
                   "fungsi utama():\n"
                   "    iki lingkungan = \"x\"\n    nulis lingkungan\n")
        kode, metu = mlaku(["peling", str(p)])
        priksa("bayangan lokal lingkungan ora J011",
               "J011" not in metu, metu)
        p = berkas(w, "baku.jowo",
                   "fungsi utama():\n    nulis sakubeng(\"HOME\")\n")
        kode, metu = mlaku(["peling", str(p)])
        priksa("jeneng baku sakubeng ora J011",
               "J011" not in metu, metu)

        # Laras: template hilang + db_jinis tidak sah.
        kode, metu = mlaku(["laras", "gawe", "appuji"], cwd=w)
        priksa("laras gawe kanggo uji galat", kode == 0, metu)
        app = w / "appuji"
        cithakan = app / "cithakan" / "omah.cithakan"
        isi_cithakan = cithakan.read_text()
        cithakan.unlink()
        kode, metu = mlaku(["laras", "priksa", str(app)])
        priksa("template ilang berkas:baris + Ndandani",
               "omah.cithakan" in metu and "Ndandani:" in metu
               and "pangolah/omah.jowo:17:" in metu, metu)
        cithakan.write_text(isi_cithakan)
        konfig = app / "laras.konfig"
        kode, metu = mlaku(["laras", "gawe-penangan", "Barang"],
                           cwd=app)
        priksa("gawe-penangan lawas diarahkan gawe-pangolah",
               kode != 0 and "gawe-penangan" in metu
               and "gawe-pangolah" in metu and "Ndandani:" in metu,
               metu)
        kode, metu = mlaku(["laras", "gawe-pangolah", "Barang"],
                           cwd=app)
        priksa("gawe-pangolah anyar jalan",
               kode == 0
               and (app / "pangolah" / "barang.jowo").exists(), metu)
        konfig.write_text(konfig.read_text().replace(
            "db_jinis = sqlite", "db_jinis = oracle"))
        kode, metu = mlaku(["laras", "priksa", str(app)])
        priksa("db_jinis ora sah baris + Ndandani",
               "db_jinis ora sah: 'oracle'" in metu
               and "laras.konfig:" in metu and "Ndandani:" in metu,
               metu)

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
