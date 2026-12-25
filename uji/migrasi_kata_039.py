#!/usr/bin/env python3
"""Regresi v0.39.0: upomo/bolean/pangolah dan alat jowo migrasi."""
import os, subprocess, sys, tempfile, pathlib
JOWO = os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or "jowo"
lulus = gagal = 0
def cek(nama, syarat, rincian=""):
    global lulus, gagal
    if syarat: lulus += 1; print(f"OK   {nama}")
    else: gagal += 1; print(f"GAGAL {nama} {rincian}")
def jalan(args, cwd=None):
    return subprocess.run([JOWO]+args, capture_output=True, text=True, cwd=cwd, timeout=120)
with tempfile.TemporaryDirectory() as td:
    d = pathlib.Path(td)
    baru = d/"baru.jowo"; baru.write_text(
        "upomo aktif(x: bolean) -> bolean:\n    mbalekake x\n"
        "iki f: upomo(bolean) -> bolean = aktif\n"
        "iki g: upomo_owah(bolean) -> bolean = upomo (x: bolean) -> bolean:\n    mbalekake x\n"
        "nulis f(bener)\nnulis g(salah)\n")
    r = jalan([str(baru)]); cek("kode baru upomo/bolean", r.returncode==0 and "true" in r.stdout and "false" in r.stdout, r.stdout+r.stderr)
    lawas = d/"lawas.jowo"; lawas.write_text("deklarasi aktif(x: kabeneran) -> kabeneran:\n    mbalekake x\nnulis aktif(bener)\n")
    r = jalan([str(lawas)]); cek("kode lama ditolak arahan migrasi", r.returncode!=0 and "jowo migrasi" in r.stdout+r.stderr and "upomo" in r.stdout+r.stderr, r.stdout+r.stderr)
    p=d/"tabrak-upomo.jowo"; p.write_text("iki upomo = 1\nnulis upomo\n")
    r=jalan([str(p)]); cek("variabel upomo ditolak (kata kunci)", r.returncode!=0, r.stdout+r.stderr)
    for nama in ("bolean","pangolah"):
        p=d/f"biasa-{nama}.jowo"; p.write_text(f"iki {nama} = 1\nnulis {nama}\n")
        r=jalan([str(p)]); cek(f"variabel {nama} biasa boleh", r.returncode==0 and "1" in r.stdout, r.stdout+r.stderr)
    # Alat migrasi: komentar/string biasa utuh, folder diganti, cadangan, idempoten.
    proj=d/"proj"; (proj/"penangan").mkdir(parents=True)
    (proj/"penangan"/"omah.jowo").write_text(
        "# deklarasi kabeneran penangan komentar\n"
        "deklarasi omah(klien: sambungan, p: panjaluk, aktif: kabeneran) -> kabeneran:\n    mbalekake aktif\n"
        "iki s = \"deklarasi kabeneran penangan biasa\"\n")
    (proj/"rute.jowo").write_text("nganggo \"penangan/omah.jowo\" dadi penangan_omah\n")
    r=jalan(["migrasi","--priksa",str(proj)]); cek("migrasi --priksa", r.returncode==0 and "Tidak ada yang ditulis" in r.stdout and (proj/"penangan").exists(), r.stdout+r.stderr)
    r=jalan(["migrasi",str(proj)]); isi=(proj/"pangolah"/"omah.jowo").read_text() if (proj/"pangolah"/"omah.jowo").exists() else ""
    cek("migrasi folder pangolah", r.returncode==0 and "upomo omah" in isi and "bolean" in isi, r.stdout+r.stderr+isi)
    cek("komentar/string biasa utuh", "# deklarasi kabeneran penangan komentar" in isi and '"deklarasi kabeneran penangan biasa"' in isi, isi)
    cek("cadangan .bak", (proj/"pangolah"/"omah.jowo.bak").exists())
    rute=(proj/"rute.jowo").read_text(); cek("impor pangolah", '"pangolah/omah.jowo" dadi pangolah_omah' in rute, rute)
    r=jalan(["migrasi",str(proj)]); cek("migrasi idempoten", r.returncode==0 and "0 berkas, 0 ganti, 0 folder" in r.stdout, r.stdout+r.stderr)
    # Tabrakan pangolah: berhenti tanpa menulis.
    proj2=d/"proj2"; proj2.mkdir(); (proj2/"a.jowo").write_text("iki pangolah = 1\niki penangan = 2\n")
    r=jalan(["migrasi",str(proj2)]); cek("tabrakan pangolah berhenti", r.returncode!=0 and (proj2/"a.jowo").read_text().count("penangan")==1, r.stdout+r.stderr)
print(f"migrasi_kata_039: {lulus} lulus, {gagal} gagal")
sys.exit(1 if gagal else 0)
