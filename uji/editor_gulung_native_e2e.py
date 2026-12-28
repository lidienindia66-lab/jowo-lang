#!/usr/bin/env python3
"""Regresi gulir tetikus editor Native GTK3 (Linux x86_64).

Gejala: berkas panjang di editor tidak bisa digeser naik-turun
dengan tetikus dan klik bilah gulir tidak mau. Akarnya bilah
gulir melayang (overlay) dengan jempol hanya titik 8px di tepi
kanan: tekan-seret di titik itu malah menyeleksi teks, alurnya
transparan, dan area kode pada jendela bawaan hanya memuat
tiga-empat baris. Perbaikannya di pustaka/gui/asli.jowo
(gui_gulung mematikan overlay), ide-jowo/tampilan.jowo (jempol
12x40px, alur terlihat), dan ide-jowo/src/aksi.jowo (tinggi
minimum area kode 150px).

Uji ini mengompile editor sungguhan, membuka berkas 300 baris di
Xvfb, lalu mengemudikan tetikus dengan xdotool: roda turun/naik,
seret jempol bilah gulir, klik alur di atas jempol, dan PageDown.
Bergesernya tampilan dibuktikan dari berubahnya piksel area teks
dan berpindahnya centroid jempol pada tangkapan layar, bukan dari
keadaan dalam program. Panah stepper GTK3 tidak diuji karena
tidak dipakai: di GTK 3.24 panahnya tergambar tetapi kliknya
tidak melangkah.

Jalankan: python3 uji/editor_gulung_native_e2e.py
Lingkungan opsional: JOWO_SEED=jalur binari jowo seed.
Bukti di sini hanya VM Linux/Xvfb, bukan HP/proot/Windows.
"""

import hashlib
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KERJA = Path("/tmp/jowo-editor-gulung-native-uji")
LAYAR = ":97"
hasil = []


def catat(jeneng, lulus, detail=""):
    hasil.append((jeneng, lulus))
    print(f"[{'LULUS' if lulus else 'GAGAL'}] {jeneng}"
          + (f" -- {detail}" if detail else ""), flush=True)
    return lulus


def jalan(perintah, env=None, cwd=None, wates=120):
    return subprocess.run(perintah, env=env, cwd=cwd, text=True,
                          capture_output=True, timeout=wates)


class Editor:
    def __init__(self, binari, proyek):
        self.env = dict(os.environ, DISPLAY=LAYAR,
                        HOME=str(KERJA / "home"),
                        JOWO_BIN=str(SEED))
        (KERJA / "home").mkdir(parents=True, exist_ok=True)
        self.xvfb = subprocess.Popen(
            ["Xvfb", LAYAR, "-screen", "0", "1280x800x24", "-nocursor"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
        self.proses = subprocess.Popen(
            [str(binari), "dawa.jowo"], cwd=proyek, env=self.env,
            stdout=open(KERJA / "editor.log", "w"),
            stderr=subprocess.STDOUT)
        time.sleep(3.5)

    def xdo(self, *argumen):
        jalan(["xdotool", *argumen], env=self.env, wates=15)

    def gambar(self, jeneng):
        jalur = KERJA / jeneng
        jalan(["ffmpeg", "-y", "-loglevel", "error", "-f", "x11grab",
               "-draw_mouse", "0", "-video_size", "1280x800",
               "-i", LAYAR, "-frames:v", "1", str(jalur)],
              env=self.env, wates=30)
        return jalur

    def tutup(self):
        self.proses.terminate()
        try:
            self.proses.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.proses.kill()
        self.xvfb.terminate()


def hash_area_teks(jalur):
    """Hash piksel area teks kode (tanpa bilah gulir)."""
    from PIL import Image
    gambar = Image.open(jalur).convert("RGB").crop((260, 290, 900, 445))
    return hashlib.sha256(gambar.tobytes()).hexdigest()[:16]


def centroid_jempol(jalur):
    """Centroid piksel terang jempol bilah gulir tegak editor.

    Jempol tema bawaan terang di atas alur gelap pada tepi kanan
    area kode. Mengembalikan (x, y, cacah piksel) atau None.
    """
    from PIL import Image
    gambar = Image.open(jalur).convert("RGB")
    titik = [(x, y) for y in range(280, 460) for x in range(950, 1024)
             if sum(gambar.getpixel((x, y))) > 330]
    if len(titik) < 100:
        return None
    return (sum(t[0] for t in titik) / len(titik),
            sum(t[1] for t in titik) / len(titik), len(titik))


def cacah_biru_pilihan(jalur):
    """Piksel biru jenuh pilihan teks; seret jempol tidak boleh
    menyeleksi teks."""
    from PIL import Image
    gambar = Image.open(jalur).convert("RGB").crop((260, 290, 950, 445))
    return sum(1 for r, g, b in gambar.getdata()
               if b > 150 and b > r + 60 and b > g + 40)


SEED = Path(os.environ.get(
    "JOWO_SEED",
    str(Path.home() / "workspace/jowo-release-work-0.50.0/binari/jowo")))


def utama():
    if not SEED.exists():
        print(f"seed ora ana: {SEED}", file=sys.stderr)
        return 2
    for alat in ("Xvfb", "xdotool", "ffmpeg"):
        if not shutil.which(alat):
            print(f"alat ora ana: {alat}", file=sys.stderr)
            return 2
    try:
        import PIL  # noqa: F401
    except ImportError:
        print("PIL ora ana", file=sys.stderr)
        return 2
    if KERJA.exists():
        shutil.rmtree(KERJA)
    proyek = KERJA / "proyek"
    proyek.mkdir(parents=True)
    (proyek / "dawa.jowo").write_text(
        "".join(f"# baris {i:03d} iki nilai_{i} = {i}\n"
                for i in range(1, 301)), encoding="utf-8")
    binari = KERJA / "jowo-editor"
    env = dict(os.environ, JOWO_PUSTAKA=str(ROOT / "pustaka"))
    r = jalan([str(SEED), str(ROOT / "ide-jowo/inti.jowo"),
               "-o", str(binari)], env=env, cwd=ROOT, wates=300)
    if not catat("kompile editor Linux x86_64", r.returncode == 0,
                 (r.stdout + r.stderr).strip()[-200:]):
        return 1
    print(f"seed: {SEED}\nbinari editor: {binari.stat().st_size} bita",
          flush=True)
    editor = Editor(binari, proyek)
    try:
        awal = editor.gambar("00-awal.png")
        jempol_awal = centroid_jempol(awal)
        if not catat("jempol bilah gulir terlihat dan cukup besar",
                     jempol_awal is not None and jempol_awal[2] >= 300,
                     f"centroid={jempol_awal}"):
            return 1
        # Klik teks dulu supaya fokus di papan kode, lalu roda.
        editor.xdo("mousemove", "600", "330", "click", "1")
        time.sleep(0.6)
        sadurunge = editor.gambar("01-sadurunge-roda.png")
        hash_awal = hash_area_teks(sadurunge)
        for _ in range(5):
            editor.xdo("mousemove", "600", "360", "click", "5")
            time.sleep(0.3)
        time.sleep(0.8)
        roda_turun = editor.gambar("02-roda-turun.png")
        catat("roda tetikus menggulir turun",
              hash_area_teks(roda_turun) != hash_awal)
        for _ in range(5):
            editor.xdo("mousemove", "600", "360", "click", "4")
            time.sleep(0.3)
        time.sleep(0.8)
        roda_naik = editor.gambar("03-roda-naik.png")
        catat("roda tetikus menggulir naik kembali",
              hash_area_teks(roda_naik) == hash_awal)
        # Seret jempol ke bawah: tampilan pindah jauh, jempol ikut
        # turun, dan tidak ada pilihan teks yang terbentuk.
        jempol = centroid_jempol(roda_naik)
        x, y = int(jempol[0]), int(jempol[1])
        editor.xdo("mousemove", str(x), str(y), "mousedown", "1")
        time.sleep(0.4)
        for langkah in (30, 55, 80):
            editor.xdo("mousemove", str(x), str(y + langkah))
            time.sleep(0.3)
        editor.xdo("mouseup", "1")
        time.sleep(0.8)
        seret = editor.gambar("04-seret-jempol.png")
        jempol_seret = centroid_jempol(seret)
        catat("seret jempol bilah gulir memindahkan tampilan",
              hash_area_teks(seret) != hash_awal
              and jempol_seret is not None
              and jempol_seret[1] > jempol[1] + 20,
              f"centroid y {jempol[1]:.0f} -> "
              f"{jempol_seret[1]:.0f}" if jempol_seret else "jempol ilang")
        catat("seret jempol tidak menyeleksi teks",
              cacah_biru_pilihan(seret) < 500,
              f"piksel biru={cacah_biru_pilihan(seret)}")
        # Klik alur di atas jempol: tampilan melompat naik.
        editor.xdo("mousemove", str(x), "315", "click", "1")
        time.sleep(0.8)
        alur = editor.gambar("05-klik-alur-atas.png")
        jempol_alur = centroid_jempol(alur)
        catat("klik alur di atas jempol menggulir naik",
              hash_area_teks(alur) != hash_area_teks(seret)
              and jempol_alur is not None
              and jempol_alur[1] < jempol_seret[1] - 20,
              f"centroid y {jempol_seret[1]:.0f} -> "
              f"{jempol_alur[1]:.0f}" if jempol_alur else "jempol ilang")
        # PageDown tetap bekerja sesudah gulir tetikus.
        editor.xdo("mousemove", "600", "330", "click", "1")
        time.sleep(0.5)
        sadurunge_pd = editor.gambar("06-sadurunge-pagedown.png")
        editor.xdo("key", "Next")
        time.sleep(0.8)
        pagedown = editor.gambar("07-pagedown.png")
        catat("PageDown tetap menggulir",
              hash_area_teks(pagedown) != hash_area_teks(sadurunge_pd))
    finally:
        editor.tutup()
    lulus = sum(1 for _, k in hasil if k)
    print(f"\nRINGKESAN: {lulus} lulus, {len(hasil) - lulus} gagal")
    print(f"artefak: {KERJA}")
    return 0 if lulus == len(hasil) else 1


if __name__ == "__main__":
    sys.exit(utama())
