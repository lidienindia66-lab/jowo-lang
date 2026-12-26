#!/usr/bin/env python3
"""Regresi v0.42.0: wadah, wadah umom, dan pengaman data bersama.

Yang dibuktikan:
- wadah biasa menggantikan jembar global; jembar lama ditolak
  dengan pesan migrasi (Bosok/Ndandani + jowo migrasi).
- wadah/umom kontekstual: variabel bernama wadah/umom tetap sah.
- wadah umom wajib pengaman atom_utuh/tandha_atom/kancing<T>/
  kancing_waca<T>/kunci_waca<T>/sapisan<T>/kancing_async<T>;
  tipe biasa tanpa pengaman ditolak Hansip.
- Data bersama nyata satu proses antar fiber/async: atom,
  kancing, kancing_waca, sapisan, dan kunci async dengan
  kontensi. Antarworker proses terpisah adalah salinan sendiri;
  uji dua proses di bawah melabeli batas itu, bukan mengklaim
  bersama antarproses.
- jowo migrasi jembar->wadah: syntax-aware, .bak, idempoten,
  komentar/string tidak rusak, tabrakan wadah/umom berhenti
  tanpa menulis.
- Laras memakai wadah umom dari inti tanpa runtime khusus Laras.

Jalankan: JOWO=/jalur/jowo python3 uji/wadah_umom_042.py
Binari jowo harus mempunyai pustaka/ di sampingnya.
"""
import os
import subprocess
import sys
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


def kompile_lan_mlaku(w, jeneng, sumber, wates=30):
    p = w / f"{jeneng}.jowo"
    p.write_text(sumber)
    binari = w / jeneng
    env = dict(os.environ, JOWO_TANPA_CACHE="1",
               JOWO_DALAN=str(OYOD / "pustaka"))
    r = subprocess.run([str(JOWO), str(p), "-o", str(binari)],
                       capture_output=True, text=True, timeout=120, env=env)
    if r.returncode != 0:
        return r.returncode, "", r.stderr
    try:
        r2 = subprocess.run([str(binari)], capture_output=True, text=True,
                            timeout=wates, env=env)
        return r2.returncode, r2.stdout, r2.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "timeout"


def kasus(w, jeneng, sumber, dikarepake):
    kode, metu, galat = kompile_lan_mlaku(w, jeneng, sumber)
    priksa(jeneng, kode == 0 and metu == dikarepake,
           f"kode={kode} metu={metu!r} galat={galat!r}")


def ditolak(w, jeneng, sumber, potongan):
    p = w / f"{jeneng}.jowo"
    p.write_text(sumber)
    env = dict(os.environ, JOWO_TANPA_CACHE="1",
               JOWO_DALAN=str(OYOD / "pustaka"))
    r = subprocess.run([str(JOWO), str(p), "-o", str(w / jeneng)],
                       capture_output=True, text=True, timeout=120, env=env)
    gabung = r.stdout + r.stderr
    priksa(jeneng, r.returncode != 0 and all(x in gabung for x in potongan),
           f"kode={r.returncode} metu={gabung!r}")


def utama():
    with tempfile.TemporaryDirectory(prefix="wadah-umom-042-") as td:
        w = Path(td)

        kasus(w, "wadah-biasa", """
wadah cacah: utuh = 40
fungsi nambah():
    cacah = cacah + 1
nambah()
nambah()
nulis cacah
""", "42\n")

        kasus(w, "wadah-umom-kontekstual", """
iki wadah = 3
iki umom = 4
wadah umom: utuh = 10
wadah wadah: tulisan = "halo"
nulis wadah + umom
""", "7\n")

        kasus(w, "umom-atom-kancing-rw-sapisan", """
wadah umom atom: atom_utuh = gawe_atom(10)
wadah umom kunci: kancing<utuh> = gawe_kancing(5)
wadah umom rw: kancing_waca<tulisan> = gawe_kancing_waca("halo")
wadah umom lawas: kunci_waca<utuh> = gawe_kunci_waca(1)
wadah umom sap: sapisan<utuh> = gawe_sapisan()
nulis tambah_atom(atom, 5)
iki asil = karo_kancing(kunci, fungsi (x: &owah utuh) -> utuh:
    *x = *x + 1
    mbalekake *x
)
nulis asil
iki waca = karo_waca_kancing_waca(rw, fungsi (x: &tulisan) -> tulisan:
    mbalekake *x + " donya"
)
nulis waca
iki owah_asil = karo_owah_kancing_waca(rw, fungsi (x: &owah tulisan) -> tulisan:
    *x = "sugeng"
    mbalekake *x
)
nulis owah_asil
iki lawas_asil = karo_owah_kunci(lawas, fungsi (x: &owah utuh) -> utuh:
    *x = *x + 41
    mbalekake *x
)
nulis lawas_asil
nulis ana_sapisan(sap)
nulis isi_sapisan(sap, 42)
nulis isi_sapisan(sap, 7)
nulis ana_sapisan(sap)
cocogake waca_sapisan(sap):
    Ana(v):
        nulis v
    OraAna:
        nulis "ora ana"
cocogake karo_sapisan(sap, fungsi (x: &utuh) -> utuh:
    mbalekake *x + 1
):
    Ana(v2):
        nulis v2
    OraAna:
        nulis "ora ana"
""", "15\n6\nhalo donya\nsugeng\n42\nfalse\ntrue\nfalse\ntrue\n42\n43\n")

        kasus(w, "umom-async-atom-kancing", """
wadah umom cacah: atom_utuh = gawe_atom(0)
wadah umom kunci: kancing<utuh> = gawe_kancing(0)
bebarengan fungsi tambah_atom_async(n: utuh) -> utuh:
    ngenteni turu_milidhetik(1)
    mbalekake tambah_atom(cacah, n)
bebarengan fungsi tambah_kunci(n: utuh) -> utuh:
    ngenteni turu_milidhetik(1)
    iki asil = karo_kancing(kunci, fungsi (x: &owah utuh) -> utuh:
        *x = *x + n
        mbalekake *x
    )
    mbalekake asil
bebarengan fungsi utama_async() -> tulisan:
    iki a = wiwit_gaweyan(tambah_atom_async(10))
    iki b = wiwit_gaweyan(tambah_atom_async(32))
    iki va = ngenteni a
    iki vb = ngenteni b
    iki c = wiwit_gaweyan(tambah_kunci(20))
    iki vc = ngenteni c
    iki d = wiwit_gaweyan(tambah_kunci(22))
    iki vd = ngenteni d
    mbalekake dadi_tulisan(va) + "," + dadi_tulisan(vb) + "," + dadi_tulisan(vc) + "," + dadi_tulisan(vd) + "," + dadi_tulisan(waca_atom(cacah))
nulis lakokake_bebarengan(utama_async())
""", "Ok(10),Ok(42),Ok(20),Ok(42),42\n")

        # Kontensi kunci async: pemegang tidur sambil memegang,
        # penunggu gagal coba-cekel lalu menunggu dengan
        # turu_milidhetik(1) sampai kunci dilepas. Tidak deadlock.
        kasus(w, "kancing-async-kontensi", """
wadah umom kunci: kancing_async<utuh> = gawe_kancing_async(0)
bebarengan fungsi nyekel_suwe() -> utuh:
    nalika ora coba_cekel_kancing_async(kunci):
        ngenteni turu_milidhetik(1)
    ngenteni turu_milidhetik(30)
    iki asil = karo_kancing_async(kunci, fungsi (x: &owah utuh) -> utuh:
        *x = *x + 20
        mbalekake *x
    )
    mbalekake asil
bebarengan fungsi utama_async() -> tulisan:
    iki a = wiwit_gaweyan(nyekel_suwe())
    iki b = wiwit_gaweyan(nyekel_suwe())
    iki va = ngenteni a
    iki vb = ngenteni b
    mbalekake dadi_tulisan(va) + "," + dadi_tulisan(vb)
nulis lakokake_bebarengan(utama_async())
""", "Ok(20),Ok(40)\n")

        # Batas antarproses: dua jalan binari yang sama masing-
        # masing mulai dari nol. Ini salinan per proses, bukan
        # data bersama antarproses.
        kode1, metu1, _ = kompile_lan_mlaku(w, "antarproses", """
wadah umom cacah: atom_utuh = gawe_atom(0)
nulis tambah_atom(cacah, 1)
""")
        r2 = subprocess.run([str(w / "antarproses")], capture_output=True,
                            text=True, timeout=30)
        priksa("antarproses-salinan-sendiri",
               kode1 == 0 and metu1 == "1\n" and r2.stdout == "1\n",
               f"metu1={metu1!r} metu2={r2.stdout!r}")

        kasus(w, "laras-wadah-umom-inti", """
nganggo laras
wadah umom cacah: atom_utuh = gawe_atom(0)
iki _simpen = laras.cache_simpen("wadah-umom-042", "iya", 60)
tambah_atom(cacah, 41)
tambah_atom(cacah, 1)
cocogake laras.cache_jupuk("wadah-umom-042"):
    Ana(nilai):
        nulis nilai, waca_atom(cacah)
    OraAna:
        nulis "ora ana"
""", "iya 42\n")

        ditolak(w, "jembar-lawas-ditolak",
                "jembar cacah: utuh = 0\nnulis cacah\n",
                ["Bosok", "Ndandani", "jowo migrasi", "wadah"])
        ditolak(w, "umom-utuh-tanpa-pengaman",
                "wadah umom x: utuh = 0\nnulis x\n",
                ["Bosok", "Ndandani", "atom_utuh", "kancing"])
        ditolak(w, "umom-tulisan-tanpa-pengaman",
                'wadah umom x: tulisan = ""\nnulis x\n',
                ["Bosok", "pengaman"])
        ditolak(w, "umom-dhaptar-tanpa-pengaman",
                "wadah umom x: dhaptar<utuh> = []\nnulis dawa(x)\n",
                ["Bosok", "pengaman"])
        ditolak(w, "umom-peta-tanpa-pengaman",
                "wadah umom x: peta<tulisan, utuh> = {}\nnulis dawa(x)\n",
                ["Bosok", "pengaman"])
        ditolak(w, "pengaman-tanpa-umom",
                "wadah x: atom_utuh = gawe_atom(0)\nnulis waca_atom(x)\n",
                ["Bosok", "wadah umom"])
        ditolak(w, "umom-iwitan-dudu-gawe",
                "wadah umom x: kancing<utuh> = gawe_kancing(1 + 2)\nnulis 1\n",
                ["Bosok"])
        ditolak(w, "umom-ditetepake-maneh",
                "wadah umom x: kancing<utuh> = gawe_kancing(0)\nx = gawe_kancing(1)\n",
                ["Bosok", "ora oleh ditetepake maneh"])
        ditolak(w, "ngenteni-ing-kunci-sinkron", """
wadah umom kunci: kancing<utuh> = gawe_kancing(0)
bebarengan fungsi ala() -> utuh:
    iki asil = karo_kancing(kunci, fungsi (x: &owah utuh) -> utuh:
        ngenteni turu_milidhetik(1)
        mbalekake *x
    )
    mbalekake asil
nulis lakokake_bebarengan(ala())
""", ["Bosok", "ngenteni ora oleh", "kancing_async"])

        # Migrasi jembar -> wadah.
        berkas = w / "lawas.jowo"
        asli = ("# jembar ing komentar ora owah\n"
                "jembar cacah: utuh = 0\n"
                "iki teks = \"jembar cacah: utuh = 9\"\n"
                "iki jembar = 5\n"
                "nulis cacah, teks, jembar\n")
        berkas.write_text(asli)
        env = dict(os.environ, JOWO_TANPA_CACHE="1")
        r = subprocess.run([str(JOWO), "migrasi", str(berkas)],
                           capture_output=True, text=True, timeout=60, env=env)
        anyar = berkas.read_text()
        priksa("migrasi-jembar-wadah",
               r.returncode == 0 and "wadah cacah: utuh = 0" in anyar
               and "# jembar ing komentar ora owah" in anyar
               and '"jembar cacah: utuh = 9"' in anyar
               and "iki jembar = 5" in anyar,
               f"kode={r.returncode} anyar={anyar!r} galat={r.stderr!r}")
        priksa("migrasi-bak",
               (w / "lawas.jowo.bak").exists()
               and (w / "lawas.jowo.bak").read_text() == asli)
        r2 = subprocess.run([str(JOWO), "migrasi", str(berkas)],
                            capture_output=True, text=True, timeout=60, env=env)
        priksa("migrasi-idempoten",
               r2.returncode == 0 and berkas.read_text() == anyar
               and "0 berkas" in r2.stdout,
               f"kode={r2.returncode} metu={r2.stdout!r}")

        # Tabrakan wadah/umom: berhenti tanpa menulis berkas mana pun.
        tabrak = w / "tabrak.jowo"
        isi_tabrak = ("jembar cacah: utuh = 0\n"
                      "fungsi wadah() -> utuh:\n"
                      "    mbalekake 1\n")
        tabrak.write_text(isi_tabrak)
        liya = w / "liya.jowo"
        liya.write_text("jembar x: utuh = 0\nnulis x\n")
        r3 = subprocess.run([str(JOWO), "migrasi", str(tabrak), str(liya)],
                            capture_output=True, text=True, timeout=60, env=env)
        priksa("migrasi-tabrakan-tanpa-nulis",
               r3.returncode != 0 and tabrak.read_text() == isi_tabrak
               and liya.read_text() == "jembar x: utuh = 0\nnulis x\n",
               f"kode={r3.returncode} metu={r3.stdout!r} galat={r3.stderr!r}")

    print(f"wadah_umom_042: {CACAH - len(GAGAL)}/{CACAH} lulus")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(utama())
