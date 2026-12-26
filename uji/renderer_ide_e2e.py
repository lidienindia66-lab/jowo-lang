#!/usr/bin/env python3
# Uji renderer raster untuk kebutuhan IDE (v0.36.0): editor kode
# monospace, nomor baris/sorot sintaks, daftar virtual/pohon/tab,
# modal, ikon vektor, jalan pintas, undo/redo, clipboard, cari,
# berkas besar, RSS, dan penolakan script/svg/atribut rusak.
#
# Jalankan: python3 uji/renderer_ide_e2e.py
# Seed kompiler bawaan sama dengan uji renderer lain; ganti lewat
# variabel lingkungan JOWO_SEED bila perlu. Bukti di sini hanya
# VM Linux/Xvfb, bukan HP/Winlator/PC Windows.

import hashlib
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import renderer_raster_e2e as dhasar  # noqa: E402

REPO = dhasar.REPO
KERJA = Path("/tmp/jowo-renderer-ide-uji")
hasil = []


def catat(jeneng, lulus, detail=""):
    status = "LULUS" if lulus else "GAGAL"
    hasil.append((jeneng, status, detail))
    print(f"[{status}] {jeneng}" + (f" — {detail}" if detail else ""),
          flush=True)


HTML = """<!doctype html>
<html><head><meta charset="utf-8">
<link rel="stylesheet" href="gaya.css"></head>
<body><main>
<div id="tab" data-dhaptar="bener" data-arah="mendatar" tabindex="0"></div>
<div id="pohon" data-dhaptar="bener" tabindex="0" data-kosong="Kosong"></div>
<textarea id="editor" name="editor" data-editor="kode" data-sorot="jowo"
  data-prentah="editor_owah" data-kejadian="owah,kursor"
  placeholder="Tulis kode"></textarea>
<div id="bilah">
  <button id="simpen" type="button" data-prentah="simpen"
    data-pencet="ctrl+s"><span data-ikon="simpen"></span>Simpen</button>
  <span id="kahanan"></span>
</div>
<div id="modal" data-modal="bener" data-prentah="modal_tutup"
  data-tutup-latar="bener">
  <p>Kasimpen</p>
  <button id="modal-ok" type="button" data-prentah="modal_ok">OK</button>
</div>
</main></body></html>
"""

CSS = """
* { box-sizing: border-box; }
html, body { height: 100%; }
body { margin: 0; background: #14181f; color: #edf0f4;
       font-family: sans-serif; font-size: 14px; }
main { display: flex; flex-direction: column; height: 100vh; }
#tab { height: 36px; background: #1e242f; }
#pohon { height: 110px; background: #1a2029; }
#editor { flex: 1; background: #10131a; color: #d6deeb;
  font-family: monospace; font-size: 14px; line-height: 20px;
  border: 1px solid #333d4d; padding: 8px; }
#bilah { height: 44px; padding: 6px; background: #1e242f; }
button { padding: 6px 14px 6px 30px; background: #2b6cb0; color: #ffffff;
  border: 1px solid #2b6cb0; border-radius: 6px; }
#modal { position: fixed; left: 300px; top: 180px; width: 320px;
  background: #232b38; border: 1px solid #4a5568; border-radius: 10px;
  padding: 20px; }
"""

# Program uji: pangolah mencatat peristiwa ke berkas supaya uji
# Python bisa memeriksa kontrak muatan tanpa membaca layar saja.
PROGRAM = r'''
nganggo trapan
nganggo sistem

fungsi cathet(teks: tulisan):
    iki _a = nambah_berkas("/tmp/jowo-renderer-ide-uji/cathetan.txt", teks + "\n")

fungsi editor_owah(data: tulisan) -> tulisan:
    iki pesen = trapan.isi_tulisan(data, "_kejadian") + " " + trapan.isi_tulisan(data, "_baris") + ":" + trapan.isi_tulisan(data, "_kolom") + " caret=" + trapan.isi_tulisan(data, "_caret")
    cathet(pesen)
    mbalekake "{}"

fungsi simpen(data: tulisan) -> tulisan:
    iki isi = trapan.jupuk_nilai_raster("editor")
    iki _a = nulis_berkas("/tmp/jowo-renderer-ide-uji/hasil.txt", isi)
    cathet("simpen " + trapan.isi_tulisan(data, "_pencet"))
    mbalekake "{\"modal\":{\"modal\":\"bener\"},\"teks\":{\"kahanan\":\"kasimpen\"}}"

fungsi modal_ok(data: tulisan) -> tulisan:
    cathet("modal_ok")
    mbalekake "{\"modal\":{\"modal\":\"ora\"},\"fokus\":\"editor\"}"

fungsi modal_tutup(data: tulisan) -> tulisan:
    cathet("modal_tutup " + trapan.isi_tulisan(data, "_kejadian"))
    mbalekake "{\"modal\":{\"modal\":\"ora\"},\"fokus\":\"editor\"}"

fungsi pilih_berkas(data: tulisan) -> tulisan:
    cathet("pilih " + trapan.isi_tulisan(data, "_data") + " " + trapan.isi_tulisan(data, "_indeks"))
    mbalekake "{\"teks\":{\"kahanan\":\"pilih\"}}"

fungsi tutup_tab(data: tulisan) -> tulisan:
    cathet("tutup_tab " + trapan.isi_tulisan(data, "_data"))
    mbalekake "{}"

fungsi utama():
    yen ora trapan.jendela_raster("ide", "IDE Raster Uji", "/tmp/jowo-renderer-ide-uji/aset", 960, 620):
        nulis_galat("GAGAL: " + trapan.galat_raster())
        metu(3)
    iki _a = trapan.ndhaptarake_prentah_raster("ide", "editor_owah", editor_owah)
    iki _b = trapan.ndhaptarake_prentah_raster("ide", "simpen", simpen)
    iki _c = trapan.ndhaptarake_prentah_raster("ide", "modal_ok", modal_ok)
    iki _d = trapan.ndhaptarake_prentah_raster("ide", "modal_tutup", modal_tutup)
    iki _e = trapan.ndhaptarake_prentah_raster("ide", "pilih_berkas", pilih_berkas)
    iki _f = trapan.ndhaptarake_prentah_raster("ide", "tutup_tab", tutup_tab)
    iki isi = ""
    iki i = 1
    nalika i <= 5000:
        isi = isi + "iki nilai_" + i + " = " + i + " # baris\n"
        i = i + 1
    iki _g = trapan.atur_nilai_raster("editor", isi, 0)
    iki larik = ""
    i = 0
    nalika i < 5000:
        yen i > 0:
            larik = larik + ","
        larik = larik + "{\"teks\":\"berkas_" + i + ".jowo\",\"ikon\":\"berkas\",\"jeru\":1,\"prentah\":\"pilih_berkas\",\"data\":\"src/berkas_" + i + ".jowo\"}"
        i = i + 1
    iki json = "{\"dhaptar\":{\"tab\":[{\"teks\":\"utama.jowo\",\"prentah\":\"pilih_berkas\",\"data\":\"utama.jowo\",\"ikon\":\"berkas\",\"tutup\":\"tutup_tab\",\"kelas\":\"aktif kotor\"},{\"teks\":\"gaya.css\",\"prentah\":\"pilih_berkas\",\"data\":\"gaya.css\",\"tutup\":\"tutup_tab\"}],\"pohon\":{\"larik\":[" + larik + "],\"kapilih\":0}},\"golek\":{\"editor\":\"nilai_42\"},\"tandha\":{\"editor\":[[3,\"galat\"],[5,\"peling\"]]}}"
    iki _h = trapan.kirim_kadadeyan_raster("ide", "kahanan", json)
    iki _i = trapan.fokus_raster("editor")
    yen ora trapan.mlaku_raster():
        nulis_galat("GAGAL: " + trapan.galat_raster())
        metu(3)

utama()
'''


def sidik(berkas):
    if not berkas.exists():
        return ""
    return hashlib.sha256(berkas.read_bytes()).hexdigest()


def ngenteni_berkas(berkas, teks, wates=10):
    pungkasan = time.time() + wates
    while time.time() < pungkasan:
        if berkas.exists() and teks in berkas.read_text(
                encoding="utf-8", errors="replace"):
            return True
        time.sleep(0.1)
    return False


def rss_kib(pid):
    try:
        for baris in Path(f"/proc/{pid}/status").read_text().splitlines():
            if baris.startswith("VmRSS:"):
                return int(baris.split()[1])
    except Exception:
        pass
    return 0


def gawe_app():
    aset = KERJA / "aset"
    aset.mkdir(parents=True, exist_ok=True)
    (aset / "index.html").write_text(HTML, encoding="utf-8")
    (aset / "gaya.css").write_text(CSS, encoding="utf-8")
    sumber = KERJA / "utama.jowo"
    sumber.write_text(PROGRAM, encoding="utf-8")
    binari = KERJA / "ide-uji"
    kode, _, galat, suwe = dhasar.kompile(sumber, binari)
    catat("kompile program IDE raster (API anyar)", kode == 0,
          f"{suwe:.1f} dhetik; {galat.strip()[:160]}")
    return binari


def uji_ide(layar, binari):
    cathetan = KERJA / "cathetan.txt"
    hasil_berkas = KERJA / "hasil.txt"
    for berkas in (cathetan, hasil_berkas):
        if berkas.exists():
            berkas.unlink()
    wiwit = time.time()
    proses = dhasar.miwiti_aplikasi(layar, binari, {}, KERJA)
    jendela = layar.golek_jendela("IDE Raster Uji")
    catat("jendela IDE raster kabukak", jendela is not None,
          f"{time.time() - wiwit:.2f} dhetik")
    if not jendela:
        return
    time.sleep(1.0)
    layar.jepret(KERJA / "01-awal.png")
    rss = rss_kib(proses.pid)
    catat("RSS berkas 5000 baris + pohon 5000", 0 < rss < 200 * 1024,
          f"{rss / 1024:.1f} MiB")

    # Klik editor lalu ketik; peristiwa owah/kursor wajib teka.
    layar.klik(jendela, 220, 220)
    time.sleep(0.3)
    wiwit = time.time()
    layar.ketik(jendela, "iki anyar = 7")
    suwe_ketik = time.time() - wiwit
    catat("ketik 13 aksara ing editor gedhe", suwe_ketik < 5,
          f"{suwe_ketik * 1000:.0f} ms total kalebu X11")
    catat("peristiwa owah editor", ngenteni_berkas(cathetan, "owah "))
    catat("peristiwa kursor editor", ngenteni_berkas(cathetan, "kursor "))

    # Tab indentasi, Enter indentasi otomatis.
    layar.tombol(jendela, "Tab")
    layar.ketik(jendela, "yen bener:")
    layar.tombol(jendela, "Return")
    layar.ketik(jendela, "tulis(1)")
    time.sleep(0.4)
    layar.jepret(KERJA / "02-sunting.png")
    catat("layar owah sawise sunting",
          sidik(KERJA / "01-awal.png") != sidik(KERJA / "02-sunting.png"))

    # Ctrl+S liwat data-pencet: nyimpen isi editor + modal kabukak.
    layar.tombol(jendela, "ctrl+s")
    catat("ctrl+s data-pencet", ngenteni_berkas(cathetan, "simpen ctrl+s"))
    catat("jupuk_nilai_raster isi editor",
          hasil_berkas.exists() and
          "iki anyar = 7" in hasil_berkas.read_text(encoding="utf-8") and
          "nilai_5000" in hasil_berkas.read_text(encoding="utf-8"))
    time.sleep(0.5)
    layar.jepret(KERJA / "03-modal.png")
    catat("modal kabukak ngowahi layar",
          sidik(KERJA / "02-sunting.png") != sidik(KERJA / "03-modal.png"))

    # Esc nutup modal liwat pangolah data-prentah modal.
    layar.tombol(jendela, "Escape")
    catat("esc modal -> pangolah tutup",
          ngenteni_berkas(cathetan, "modal_tutup tutup"))

    # Undo mbalekake ketikan pungkasan, redo mbalekake maneh.
    layar.tombol(jendela, "ctrl+z")
    time.sleep(0.3)
    layar.tombol(jendela, "ctrl+s")
    ngenteni_berkas(cathetan, "simpen ctrl+s")
    time.sleep(0.3)
    isi_undo = hasil_berkas.read_text(encoding="utf-8")
    catat("undo editor", "tulis(1)" not in isi_undo)
    layar.tombol(jendela, "Escape")
    ngenteni_berkas(cathetan, "modal_tutup tutup")
    layar.tombol(jendela, "ctrl+shift+z")
    time.sleep(0.3)
    layar.tombol(jendela, "ctrl+s")
    time.sleep(0.5)
    isi_redo = hasil_berkas.read_text(encoding="utf-8")
    catat("redo editor", "tulis(1)" in isi_redo)
    layar.tombol(jendela, "Escape")
    time.sleep(0.4)

    # Klik baris pohon lan tab.
    layar.klik(jendela, 120, 36 + 12)
    catat("klik baris pohon virtual",
          ngenteni_berkas(cathetan, "pilih src/berkas_"))
    layar.klik(jendela, 70, 18)
    catat("klik tab", ngenteni_berkas(cathetan, "pilih utama.jowo 0"))

    # Roda ing editor nggulung baris; layar kudu owah.
    layar.jepret(KERJA / "04-sadurunge-gulung.png")
    layar.gulung(jendela, 400, 300, mudhun=True, cacah=6)
    time.sleep(0.5)
    layar.jepret(KERJA / "05-gulung.png")
    catat("roda editor nggulung",
          sidik(KERJA / "04-sadurunge-gulung.png") !=
          sidik(KERJA / "05-gulung.png"))

    # Roda ing pohon nggulung daftar virtual gedhe.
    layar.gulung(jendela, 200, 90, mudhun=True, cacah=8)
    time.sleep(0.5)
    layar.jepret(KERJA / "06-pohon-gulung.png")
    catat("roda pohon virtual nggulung",
          sidik(KERJA / "05-gulung.png") !=
          sidik(KERJA / "06-pohon-gulung.png"))

    kode = dhasar.nutup_aplikasi(layar, proses, jendela)
    catat("tutup jendela resik", kode == 0, f"kode metu {kode}")


def uji_negatif(layar, binari):
    kasus = [
        ("script ditolak",
         HTML.replace("</main>", "<script>alert(1)</script></main>")),
        ("svg ditolak, diarahake data-ikon",
         HTML.replace("</main>", "<svg></svg></main>")),
        ("data-pencet rusak ditolak",
         HTML.replace('data-pencet="ctrl+s"', 'data-pencet="ctrl+"')),
        ("data-editor rusak ditolak",
         HTML.replace('data-editor="kode"', 'data-editor="sembarang"')),
        ("data-ikon ora dikenal ditolak",
         HTML.replace('data-ikon="simpen"', 'data-ikon="sembarang"')),
        ("onclick ditolak",
         HTML.replace('id="simpen"', 'id="simpen" onclick="x()"')),
    ]
    aset = KERJA / "aset"
    asli = (aset / "index.html").read_text(encoding="utf-8")
    for jeneng, html in kasus:
        (aset / "index.html").write_text(html, encoding="utf-8")
        env = layar.env()
        try:
            p = subprocess.run([str(binari)], env=env, cwd=str(KERJA),
                               capture_output=True, text=True, timeout=15)
            catat(jeneng, p.returncode == 3 and "GAGAL:" in p.stderr,
                  (p.stderr.strip().splitlines() or [""])[0][:140])
        except subprocess.TimeoutExpired:
            catat(jeneng, False, "ora metu (timeout)")
    (aset / "index.html").write_text(asli, encoding="utf-8")


def utama():
    if not dhasar.SEED.exists():
        print(f"seed ora ana: {dhasar.SEED}", file=sys.stderr)
        return 2
    for alat in ("Xvfb", "ffmpeg"):
        if not shutil.which(alat):
            print(f"alat ora ana: {alat}", file=sys.stderr)
            return 2
    if KERJA.exists():
        shutil.rmtree(KERJA)
    KERJA.mkdir(parents=True)
    print(f"seed: {dhasar.SEED}")
    print(f"folder kerja: {KERJA}")
    layar = None
    try:
        binari = gawe_app()
        layar = dhasar.Layar()
        print(f"Xvfb: {layar.display}", flush=True)
        uji_ide(layar, binari)
        uji_negatif(layar, binari)
    finally:
        dhasar.resiki()
    lulus = sum(1 for _, k, _ in hasil if k == "LULUS")
    gagal = sum(1 for _, k, _ in hasil if k == "GAGAL")
    print(f"\nRINGKESAN: {lulus} lulus, {gagal} gagal")
    print(f"artefak lan tangkapan layar: {KERJA}")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(utama())
