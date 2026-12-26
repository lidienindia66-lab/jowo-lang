#!/usr/bin/env python3
"""Regresi migrasi kata: v0.39.0 bolean/pangolah, v0.47.0 fungsi."""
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
        "fungsi aktif(x: bolean) -> bolean:\n    mbalekake x\n"
        "iki f: fungsi(bolean) -> bolean = aktif\n"
        "iki g: fungsi_owah(bolean) -> bolean = fungsi (x: bolean) -> bolean:\n    mbalekake x\n"
        "nulis f(bener)\nnulis g(salah)\n")
    r = jalan([str(baru)]); cek("kode baru fungsi/bolean", r.returncode==0 and "true" in r.stdout and "false" in r.stdout, r.stdout+r.stderr)
    lawas = d/"lawas.jowo"; lawas.write_text("deklarasi aktif(x: kabeneran) -> kabeneran:\n    mbalekake x\nnulis aktif(bener)\n")
    r = jalan([str(lawas)]); cek("kode lama ditolak arahan migrasi", r.returncode!=0 and "jowo migrasi" in r.stdout+r.stderr and "fungsi" in r.stdout+r.stderr, r.stdout+r.stderr)
    p=d/"tabrak-fungsi.jowo"; p.write_text("iki fungsi = 1\nnulis fungsi\n")
    r=jalan([str(p)]); cek("variabel fungsi ditolak (kata kunci)", r.returncode!=0, r.stdout+r.stderr)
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
    cek("migrasi folder pangolah", r.returncode==0 and "fungsi omah" in isi and "bolean" in isi, r.stdout+r.stderr+isi)
    cek("komentar/string biasa utuh", "# deklarasi kabeneran penangan komentar" in isi and '"deklarasi kabeneran penangan biasa"' in isi, isi)
    cek("cadangan .bak", (proj/"pangolah"/"omah.jowo.bak").exists())
    rute=(proj/"rute.jowo").read_text(); cek("impor pangolah", '"pangolah/omah.jowo" dadi pangolah_omah' in rute, rute)
    r=jalan(["migrasi",str(proj)]); cek("migrasi idempoten", r.returncode==0 and "0 berkas, 0 ganti, 0 folder" in r.stdout, r.stdout+r.stderr)
    # Tabrakan pangolah: berhenti tanpa menulis.
    proj2=d/"proj2"; proj2.mkdir(); (proj2/"a.jowo").write_text("iki pangolah = 1\niki penangan = 2\n")
    r=jalan(["migrasi",str(proj2)]); cek("tabrakan pangolah berhenti", r.returncode!=0 and (proj2/"a.jowo").read_text().count("penangan")==1, r.stdout+r.stderr)
    # v0.47.0: upomo lama ditolak, migrasi memperbarui.
    lawas47 = d/"lawas47.jowo"; lawas47.write_text(
        "# komentar upomo tetap\n"
        "upomo siji(a: utuh) -> utuh:\n    mbalekake a + 1\n"
        "iki f: upomo(utuh) -> utuh = siji\n"
        "iki s = \"upomo biasa\"\n"
        "nulis f(41)\n")
    r = jalan([str(lawas47)]); cek("upomo ditolak arahan migrasi", r.returncode!=0 and "'upomo'" in r.stdout+r.stderr and "jowo migrasi" in r.stdout+r.stderr, r.stdout+r.stderr)
    r = jalan(["migrasi", str(lawas47)]); isi47 = lawas47.read_text()
    cek("migrasi upomo menjadi fungsi", r.returncode==0 and "fungsi siji" in isi47 and "fungsi(utuh)" in isi47 and "# komentar upomo tetap" in isi47 and '"upomo biasa"' in isi47, r.stdout+r.stderr+isi47)
    cek("cadangan .bak v0.47", (d/"lawas47.jowo.bak").exists())
    r = jalan([str(lawas47)]); cek("hasil migrasi jalan 42", r.returncode==0 and "42" in r.stdout, r.stdout+r.stderr)
    r = jalan(["migrasi", str(lawas47)]); cek("migrasi v0.47 idempoten", r.returncode==0 and "0 berkas, 0 ganti" in r.stdout, r.stdout+r.stderr)
    tabrak47 = d/"tabrak47.jowo"; tabrak47.write_text("iki fungsi = 1\nupomo siji() -> utuh:\n    mbalekake 1\n")
    r = jalan(["migrasi", str(tabrak47)]); cek("tabrakan fungsi berhenti tanpa menulis", r.returncode!=0 and "upomo siji" in tabrak47.read_text(), r.stdout+r.stderr)
print(f"migrasi_kata_039: {lulus} lulus, {gagal} gagal")
sys.exit(1 if gagal else 0)
