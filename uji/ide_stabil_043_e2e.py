#!/usr/bin/env python3
"""Regresi stabilitas IDE Jowo v0.43.0.

Yang diuji perilaku, bukan substring sumber:
- Putusan penanda berantai: dua mode yang sama-sama gagal
  berurutan tidak bergantian tanpa akhir; cadangan sekali
  tetap jalan; proot tetap Raster.
- Ringkasan Bangun berkas lepas menyebut jalur + ukuran
  binari, dan binari lama tidak diklaim hasil baru.
- Aset teks tertanam sama persis dengan aset/ dan
  aset-raster/ di cakram (generator tidak basi).
- siapke_aset_ide tanpa aset samping menulis aset tertanam
  ke folder konfigurasi, menyalin font dari pustaka, dan
  berkas hasilnya sama persis dengan sumbernya.
- Daftar berkas proyek besar dibatasi (anti-beku).
- Editor hasil kompile dipindah sendiri ke folder bersih
  (aset sumber disembunyikan sesudah kompile supaya jalur
  kompile tidak menolong) membuka mode Raster di Xvfb dari
  cwd lain; log menyebut aset tertanam dan tidak ada
  fallback. Bagian ini LEWATI berlabel bila Xvfb tidak ada.

Bukti VM/Xvfb saja; HP tetap belum terbukti sampai pengguna
menguji v0.43.0 di perangkatnya.

Jalankan: JOWO=/jalur/jowo python3 uji/ide_stabil_043_e2e.py
"""
import os
import shutil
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


def lingkungan(omah):
    pustaka = JOWO.parent / "pustaka"
    if not pustaka.is_dir():
        pustaka = OYOD / "pustaka"
    return dict(os.environ, HOME=str(omah), JOWO_TANPA_CACHE="1",
                JOWO_DALAN=str(pustaka), JOWO_BIN=str(JOWO))


def jalan(prentah, env, cwd, wates=240):
    return subprocess.run(prentah, capture_output=True, text=True,
                          timeout=wates, env=env, cwd=str(cwd))


def uji_logika_dan_aset(w):
    omah = w / "omah"
    (omah / ".config" / "jowo").mkdir(parents=True)
    binari_lawas = w / "program-linux-x86_64"
    binari_lawas.write_bytes(b"x" * 1234)
    sumber = w / "uji.jowo"
    logika = OYOD / "ide-jowo/src/logika.jowo"
    data = OYOD / "ide-jowo/src/data.jowo"
    tandur = OYOD / "ide-jowo/src/aset_tandur.jowo"
    sumber.write_text(
        f'nganggo "{logika}" dadi logika\n'
        f'nganggo "{data}" dadi data_editor\n'
        f'nganggo "{tandur}" dadi aset_tandur\n'
        # Rantai penanda: (mode tersimpan, penanda, rantai, proot)
        'nulis logika.putusan_penanda_rante("raster", "raster", "", salah).0\n'
        'nulis logika.putusan_penanda_rante("raster", "native", "raster", salah).0\n'
        'nulis logika.putusan_penanda_rante("native", "raster", "native", salah).0\n'
        'nulis logika.putusan_penanda_rante("native", "native", "", salah).0\n'
        'nulis logika.putusan_penanda_rante("raster", "raster", "native", bener).0\n'
        'nulis logika.putusan_penanda_rante("otomatis", "", "", salah).0\n'
        # Ringkasan Bangun berkas lepas.
        f'nulis logika.ringkesan_bangun_berkas("{binari_lawas}", 0, "")\n'
        f'nulis logika.ringkesan_bangun_berkas("{binari_lawas}", 1, "galat: conto\\n")\n'
        f'nulis logika.ringkesan_bangun_berkas("{w}/ora-ana-binari", 0, "")\n'
        # Pesan berkas/proyek terakhir hilang.
        'nulis logika.pesen_berkas_terakhir_ilang("/ora/ana.jowo")\n'
        'nulis logika.pesen_proyek_terakhir_ilang("/ora/proyek")\n'
        # Aset tertanam ditulis apa adanya untuk dibandingkan.
        'iki _a = nulis_berkas(argumen(0) + "/aset-index.html", aset_tandur.isi_aset("aset/index.html"))\n'
        'iki _b = nulis_berkas(argumen(0) + "/aset-gaya.css", aset_tandur.isi_aset("aset/gaya.css"))\n'
        'iki _c = nulis_berkas(argumen(0) + "/aset-aplikasi.js", aset_tandur.isi_aset("aset/aplikasi.js"))\n'
        'iki _d = nulis_berkas(argumen(0) + "/raster-index.html", aset_tandur.isi_aset("aset-raster/index.html"))\n'
        'iki _e = nulis_berkas(argumen(0) + "/raster-gaya.css", aset_tandur.isi_aset("aset-raster/gaya.css"))\n'
        # Siapkan aset tanpa folder samping (sumber uji ini di
        # folder bersih, jadi wadhah_gawan tidak menemukan aset).
        'iki siap_raster = data_editor.siapke_aset_ide("raster")\n'
        'nulis "siap-raster", siap_raster.0, siap_raster.1\n'
        'nulis siap_raster.2\n'
        'iki siap_html = data_editor.siapke_aset_ide("html")\n'
        'nulis "siap-html", siap_html.0, siap_html.1\n'
        'nulis siap_html.2\n'
        # Folder proyek besar: daftar dibatasi.
        'nulis "cacah-daftar", dawa(logika.daftar_berkas_proyek(argumen(1)))\n')
    proyek_gedhe = w / "proyek-gedhe"
    proyek_gedhe.mkdir()
    for i in range(2100):
        (proyek_gedhe / f"berkas-{i:04d}.jowo").write_text(
            'nulis "halo"\n')
    env = lingkungan(omah)
    r = jalan([str(JOWO), str(sumber), "-o", str(w / "uji")], env, w)
    priksa("logika-aset-kompile", r.returncode == 0, r.stdout + r.stderr)
    if r.returncode != 0:
        return
    r2 = jalan([str(w / "uji"), str(w), str(proyek_gedhe)], env, w,
               wates=120)
    metu = r2.stdout
    priksa("logika-aset-jalan", r2.returncode == 0,
           f"kode={r2.returncode} galat={r2.stderr!r}")
    baris = metu.splitlines()
    priksa("penanda-rante-ora-loop",
           baris[:6] == ["native", "raster", "native",
                         "raster", "raster", "otomatis"],
           f"baris={baris[:6]!r}")
    priksa("bangun-berkas-jalur-ukuran",
           f"Bangun rampung. Binari: {binari_lawas} (1234 bita)." in metu)
    priksa("bangun-berkas-gagal-binari-lawas",
           "ora dianyari" in metu and "Sebab: galat: conto" in metu)
    priksa("bangun-berkas-kode0-tanpa-binari",
           "binari ora ketemu utawa kosong" in metu)
    priksa("berkas-proyek-ilang-pesen",
           "Berkas terakhir tersimpan tidak ditemukan lagi: /ora/ana.jowo"
           in metu
           and "Folder proyek terakhir tersimpan tidak ditemukan lagi: "
           "/ora/proyek" in metu)
    pasangan = [
        ("aset-index.html", "ide-jowo/aset/index.html"),
        ("aset-gaya.css", "ide-jowo/aset/gaya.css"),
        ("aset-aplikasi.js", "ide-jowo/aset/aplikasi.js"),
        ("raster-index.html", "ide-jowo/aset-raster/index.html"),
        ("raster-gaya.css", "ide-jowo/aset-raster/gaya.css"),
    ]
    for hasil, asal in pasangan:
        priksa(f"aset-tandur-padha-{hasil}",
               (w / hasil).read_bytes() == (OYOD / asal).read_bytes())
    priksa("siap-aset-tertanam",
           "siap-raster true" in metu and "siap-html true" in metu
           and metu.count("aset tertanam IDE v0.48.1 dipakai") == 2,
           metu[-800:])
    oyod_aset = omah / ".config/jowo/aset-ide-0.48.1"
    for relatif in ["aset-raster/index.html", "aset-raster/gaya.css",
                    "aset/index.html", "aset/gaya.css",
                    "aset/aplikasi.js"]:
        priksa(f"aset-ekstrak-{relatif}",
               (oyod_aset / relatif).read_bytes()
               == (OYOD / "ide-jowo" / relatif).read_bytes())
    pustaka = Path(env["JOWO_DALAN"])
    for jeneng in ["DejaVuSans-Jowo.ttf", "DejaVuSansMono-Jowo.ttf",
                   "LISENSI-DejaVu.txt"]:
        priksa(f"font-tandur-{jeneng}",
               (oyod_aset / "aset-raster/font" / jeneng).read_bytes()
               == (pustaka / "trapan/font" / jeneng).read_bytes())
    priksa("ikon-tandur",
           (oyod_aset / "aset-raster/jowo-icon-256.png").read_bytes()
           == (OYOD / "ide-jowo/jowo-icon-256.png").read_bytes())
    cacah = [b for b in baris if b.startswith("cacah-daftar")]
    priksa("proyek-gedhe-daftar-diwatesi",
           len(cacah) == 1 and 0 < int(cacah[0].split()[-1]) <= 2000,
           f"{cacah!r}")


def uji_editor_sendiri(w):
    if not shutil.which("xvfb-run"):
        print("LEWATI editor-sendiri-xvfb: xvfb-run tidak ada")
        return
    sumber = w / "sumber-ide"
    shutil.copytree(OYOD / "ide-jowo", sumber)
    basis = w / "basis-bersih"
    basis.mkdir()
    omah = w / "omah-editor"
    (omah / ".config" / "jowo").mkdir(parents=True)
    (omah / ".config/jowo/editor-pengaturan.txt").write_text(
        "gaya=hitam-perak\nmode=raster\nsisih=1\npanel=1\n"
        "proyek=/ora/ana/proyek\nberkas=/ora/ana/berkas.jowo\n"
        "target=linux-x86_64\n")
    env = lingkungan(omah)
    r = jalan([str(JOWO), "--backend=asli", "inti.jowo",
               "-o", str(basis / "jowo-editor")], env, sumber)
    priksa("editor-kompile", r.returncode == 0, r.stdout + r.stderr)
    if r.returncode != 0:
        return
    # Sembunyikan aset sumber sesudah kompile: editor yang
    # dipindah sendiri tidak boleh ditolong jalur kompile.
    (sumber / "aset").rename(sumber / "aset-singid")
    (sumber / "aset-raster").rename(sumber / "aset-raster-singid")
    env2 = dict(env, JOWO_IDE_UJI_MULAI="1")
    try:
        r2 = subprocess.run(
            ["xvfb-run", "-a", str(basis / "jowo-editor")],
            capture_output=True, text=True, timeout=15,
            env=env2, cwd=str(w))
        kode = r2.returncode
        metu = r2.stdout + r2.stderr
    except subprocess.TimeoutExpired as e:
        kode = 124
        metu = (e.stdout or b"").decode(errors="replace") \
            if isinstance(e.stdout, bytes) else (e.stdout or "")
    log = omah / ".config/jowo/editor-startup.log"
    isi_log = log.read_text() if log.exists() else ""
    priksa("editor-sendiri-raster-mbuka",
           kode == 124 and "mode_aktif=raster" in metu,
           f"kode={kode} metu={metu[:400]!r}")
    priksa("editor-sendiri-aset-tertanam",
           "aset tertanam IDE v0.48.1 dipakai" in isi_log
           and "fallback" not in isi_log,
           isi_log[-600:])
    priksa("editor-sendiri-berkas-ilang-pesen",
           "Berkas terakhir tersimpan tidak ditemukan lagi" in metu
           and "Folder proyek terakhir tersimpan tidak ditemukan lagi"
           in metu)


def utama():
    with tempfile.TemporaryDirectory(prefix="ide-stabil-043-") as td:
        w = Path(td)
        uji_logika_dan_aset(w)
        uji_editor_sendiri(w)
    print(f"ide_stabil_043: {CACAH - len(GAGAL)}/{CACAH} lulus")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    raise SystemExit(utama())
