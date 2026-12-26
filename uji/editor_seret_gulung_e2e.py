#!/usr/bin/env python3
"""Regresi seret bilah gulir dan gulir manual editor Raster.

Gejala dari HP: berkas 334 baris terbuka dengan caret di baris 1,
teks tidak bisa digeser naik-turun dengan seretan tetikus,
sedangkan roda tetikus bisa. Uji ini mengemudikan jendela Xvfb
sungguhan dengan kejadian X11 sintetis (klien yang sama dengan
uji/renderer_raster_e2e.py): tekan, gerak beruntun dengan tombol
masih ditekan, lalu lepas. Posisi tampilan dibuktikan lewat baris
caret sesudah klik pada baris teratas yang terlihat, yang
dilaporkan pangolah lewat peristiwa kursor; bukan hanya hash
tangkapan layar yang bisa berubah karena kedip caret.

Yang diperiksa:
- Seret jempol bilah gulir tegak dari dekat caret baris 1 ke
  bawah memindahkan tampilan jauh, dan tampilan tidak memantul
  kembali ke caret sesudah jeda kedip caret.
- Pegangan jempol memakai offset titik tekan, jadi seretan kecil
  dari tepi bawah jempol tidak membuat tampilan melompat.
- Roda tetikus menggulir dan hasilnya bertahan.
- Panah bawah sesudah gulir manual mengembalikan tampilan
  mengikuti caret.
- Seret pilihan melewati tepi bawah area kode menggulir
  otomatis selama tetikus bergerak di luar tepi itu.

Jalankan: python3 uji/editor_seret_gulung_e2e.py
Lingkungan opsional: JOWO_SEED=jalur binari jowo seed.
Bukti di sini hanya VM Linux/Xvfb, bukan HP/Winlator/PC Windows.
"""

import os
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import renderer_raster_e2e as dhasar  # noqa: E402

KERJA = Path("/tmp/jowo-editor-seret-gulung-uji")
hasil = []

# Geometri jendela uji: 800x520, editor 800x400 di atas, bilah
# status 60px di bawahnya sebagai daerah seret melewati tepi.
# Editor: border 1px, padding 8px, baris 20px, jadi isi mulai
# (9, 9), lebar isi 782, tinggi isi 382, terlihat 19 baris, dan
# tepi kanan isi pada x=791 tempat bilah gulir tegak digambar.
X_TEKS = 200
Y_ATAS = 19
Y_BAWAH = 380
X_BILAH = 786  # di dalam bilah gulir tegak yang digambar
X_BILAH_LEBAR = 779  # 12px dari tepi kanan isi


def catat(jeneng, lulus, detail=""):
    hasil.append((jeneng, lulus))
    print(f"[{'LULUS' if lulus else 'GAGAL'}] {jeneng}"
          + (f" -- {detail}" if detail else ""), flush=True)
    return lulus


HTML = """<!doctype html>
<html><head><meta charset="utf-8">
<link rel="stylesheet" href="gaya.css"></head>
<body><main>
<textarea id="editor" name="editor" data-editor="kode" data-sorot="jowo"
  data-prentah="editor_owah" data-kejadian="owah,kursor"
  placeholder="Tulis kode"></textarea>
<div id="bilah"><span id="kahanan">siap</span></div>
</main></body></html>
"""

CSS = """
* { box-sizing: border-box; }
html, body { height: 100%; }
body { margin: 0; background: #14181f; color: #edf0f4;
       font-family: sans-serif; font-size: 14px; }
main { display: flex; flex-direction: column; }
#editor { width: 800px; height: 400px; background: #10131a;
  color: #d6deeb; font-family: monospace; font-size: 14px;
  line-height: 20px; border: 1px solid #333d4d; padding: 8px; }
#bilah { width: 800px; height: 60px; padding: 6px;
  background: #1e242f; }
"""

PROGRAM = r'''
nganggo trapan

fungsi editor_owah(data: tulisan) -> tulisan:
    iki pesen = trapan.isi_tulisan(data, "_kejadian") + " " + trapan.isi_tulisan(data, "_baris") + ":" + trapan.isi_tulisan(data, "_kolom")
    iki _a = nambah_berkas("/tmp/jowo-editor-seret-gulung-uji/cathetan.txt", pesen + "\n")
    mbalekake "{}"

fungsi utama():
    yen ora trapan.jendela_raster("seret", "Editor Seret Uji", "/tmp/jowo-editor-seret-gulung-uji/aset", 800, 520):
        nulis_galat("GAGAL: " + trapan.galat_raster())
        metu(3)
    iki _a = trapan.ndhaptarake_prentah_raster("seret", "editor_owah", editor_owah)
    iki isi = ""
    iki i = 1
    nalika i <= 334:
        isi = isi + "iki nilai_" + i + " = " + i + "\n"
        i = i + 1
    iki _b = trapan.atur_nilai_raster("editor", isi, 0)
    iki _c = trapan.fokus_raster("editor")
    yen ora trapan.mlaku_raster():
        nulis_galat("GAGAL: " + trapan.galat_raster())
        metu(3)

utama()
'''


def baris_caret_terakhir():
    berkas = KERJA / "cathetan.txt"
    if not berkas.exists():
        return -1
    baris = -1
    for teks in berkas.read_text(encoding="utf-8",
                                  errors="replace").splitlines():
        bagean = teks.split()
        if len(bagean) == 2 and bagean[0] == "kursor":
            try:
                baris = int(bagean[1].split(":")[0])
            except ValueError:
                pass
    return baris


def tekan(layar, jendela, x, y):
    klien = layar.klien
    klien.gerak(jendela, x, y)
    time.sleep(0.12)
    klien.kirim_kedadeyan(
        jendela, dhasar.TOPENG_MOUSE_TEKAN,
        klien._kedadeyan_pointer(4, 1, jendela, x, y))
    time.sleep(0.15)


def gerak_tekan(layar, jendela, x, y):
    klien = layar.klien
    klien.kirim_kedadeyan(
        jendela, dhasar.TOPENG_MOUSE_GERAK,
        klien._kedadeyan_pointer(6, 0, jendela, x, y,
                                 dhasar.STATE_TOMBOL1))
    time.sleep(0.05)


def lepas(layar, jendela, x, y):
    klien = layar.klien
    klien.kirim_kedadeyan(
        jendela, dhasar.TOPENG_MOUSE_CUL,
        klien._kedadeyan_pointer(5, 1, jendela, x, y,
                                 dhasar.STATE_TOMBOL1))
    time.sleep(0.3)


def seret(layar, jendela, x0, y0, x1, y1, langkah=10):
    tekan(layar, jendela, x0, y0)
    for i in range(1, langkah + 1):
        gerak_tekan(layar, jendela,
                    x0 + (x1 - x0) * i // langkah,
                    y0 + (y1 - y0) * i // langkah)
    lepas(layar, jendela, x1, y1)


def klik_baris(layar, jendela, y):
    """Klik teks pada y, kembalikan baris caret yang dilaporkan."""
    # Gerak kecil selagi ditekan supaya peristiwa kursor terkirim;
    # klik diam saja tidak mengirimkannya.
    tekan(layar, jendela, X_TEKS, y)
    gerak_tekan(layar, jendela, X_TEKS, y)
    lepas(layar, jendela, X_TEKS, y)
    time.sleep(0.3)
    return baris_caret_terakhir()


def utama():
    seed = Path(os.environ.get(
        "JOWO_SEED",
        str(Path.home()
            / "workspace/jowo-release-work-0.48.1/binari/jowo")))
    if not seed.exists():
        seed = dhasar.SEED
    if not seed.exists():
        print(f"seed ora ana: {seed}", file=sys.stderr)
        return 2
    dhasar.SEED = seed
    for alat in ("Xvfb", "ffmpeg"):
        if not shutil.which(alat):
            print(f"alat ora ana: {alat}", file=sys.stderr)
            return 2
    if KERJA.exists():
        shutil.rmtree(KERJA)
    aset = KERJA / "aset"
    aset.mkdir(parents=True)
    (aset / "index.html").write_text(HTML, encoding="utf-8")
    (aset / "gaya.css").write_text(CSS, encoding="utf-8")
    sumber = KERJA / "utama.jowo"
    sumber.write_text(PROGRAM, encoding="utf-8")
    binari = KERJA / "editor-seret-uji"
    kode, _, galat, suwe = dhasar.kompile(sumber, binari)
    if not catat("kompile program editor uji", kode == 0,
                 f"{suwe:.1f} dhetik; {galat.strip()[:160]}"):
        return 1
    layar = None
    proses = None
    jendela = None
    try:
        layar = dhasar.Layar()
        print(f"seed: {seed}\nXvfb: {layar.display}", flush=True)
        proses = dhasar.miwiti_aplikasi(layar, binari, {}, KERJA)
        jendela = layar.golek_jendela("Editor Seret Uji")
        if not catat("jendela editor kabukak", jendela is not None):
            return 1
        time.sleep(1.0)

        baris_awal = klik_baris(layar, jendela, Y_ATAS)
        catat("caret awal baris 1", baris_awal == 1,
              f"baris={baris_awal}")

        # Pegangan offset: tekan dekat tepi bawah jempol (jempol
        # awal kira-kira y=9..33) lalu seret 10px saja; tampilan
        # hanya boleh bergeser sedikit, bukan melompat ke tengah.
        seret(layar, jendela, X_BILAH, 30, X_BILAH, 40, langkah=4)
        time.sleep(0.7)  # lewati satu kedip caret
        baris_offset = klik_baris(layar, jendela, Y_ATAS)
        catat("offset pegangan jempol tidak melompat",
              1 < baris_offset <= 14, f"baris atas={baris_offset}")

        # Kembalikan caret ke baris 1, lalu seret bilah jauh ke
        # bawah. Inilah gejala HP: caret baris 1, tampilan harus
        # bisa pindah jauh dan bertahan sesudah kedip caret.
        baris_reset = klik_baris(layar, jendela, Y_ATAS)
        # Seret bilah ke atas agar tampilan kembali dekat awal;
        # caret tetap di baris hasil klik sebelumnya.
        seret(layar, jendela, X_BILAH, 40, X_BILAH, 12, langkah=6)
        time.sleep(0.7)
        baris_atas_lagi = klik_baris(layar, jendela, Y_ATAS)
        catat("seret bilah ke atas kembali dekat awal",
              1 <= baris_atas_lagi <= 14,
              f"baris atas={baris_atas_lagi} (sebelumnya {baris_reset})")

        seret(layar, jendela, X_BILAH, 20, X_BILAH, 210, langkah=12)
        time.sleep(0.8)  # kedip caret tidak boleh menarik balik
        baris_seret = klik_baris(layar, jendela, Y_ATAS)
        catat("seret bilah tegak memindahkan tampilan dan bertahan",
              baris_seret >= 80, f"baris atas={baris_seret}")

        # Area tangkap bilah cukup lebar: tekan 12px dari tepi
        # kanan isi (di luar lebar lama 10px) pada jempol yang
        # kini berada kira-kira di y=170, seret ke atas; tampilan
        # harus ikut naik, bukan memilih teks.
        seret(layar, jendela, X_BILAH_LEBAR, 175, X_BILAH_LEBAR, 60,
              langkah=8)
        time.sleep(0.8)
        baris_lebar = klik_baris(layar, jendela, Y_ATAS)
        catat("area tangkap bilah gulir cukup lebar",
              baris_lebar < baris_seret - 40,
              f"baris atas={baris_lebar} (sebelumnya {baris_seret})")
        baris_seret = baris_lebar

        # Roda tetikus: gulir 10 takik (30 baris) dari caret yang
        # kini di baris teratas; hasil harus bertahan juga.
        layar.gulung(jendela, 400, 200, mudhun=True, cacah=10)
        time.sleep(0.8)
        baris_roda = klik_baris(layar, jendela, Y_ATAS)
        catat("roda tetikus menggulir dan bertahan",
              baris_roda >= baris_seret + 20,
              f"baris atas={baris_roda} (sebelum roda {baris_seret})")

        # Gulir manual menjauhi caret ke atas, lalu panah bawah:
        # tampilan wajib kembali mengikuti caret, jadi klik baris
        # terbawah terlihat mendarat dekat caret, bukan di daerah
        # guliran manual.
        layar.gulung(jendela, 400, 200, mudhun=False, cacah=10)
        time.sleep(0.8)
        layar.tombol(jendela, "Down")
        time.sleep(0.4)
        baris_panah = klik_baris(layar, jendela, Y_BAWAH)
        catat("panah sesudah gulir manual mengikuti caret lagi",
              baris_panah >= baris_roda,
              f"baris bawah={baris_panah} (caret roda {baris_roda})")

        # Seret pilihan melewati tepi bawah: tekan baris terbawah,
        # tahan tetikus sedikit di bawah editor, kirim gerak
        # beruntun di titik yang sama; caret harus terus maju
        # melewati baris terbawah yang semula terlihat.
        baris_bawah_awal = baris_panah
        tekan(layar, jendela, X_TEKS, Y_BAWAH)
        for _ in range(24):
            gerak_tekan(layar, jendela, X_TEKS, 415)
        lepas(layar, jendela, X_TEKS, 415)
        time.sleep(0.4)
        baris_pilih = baris_caret_terakhir()
        catat("seret pilihan melewati tepi bawah menggulir otomatis",
              baris_pilih >= baris_bawah_awal + 10,
              f"caret={baris_pilih} (bawah awal {baris_bawah_awal})")

        kode_tutup = dhasar.nutup_aplikasi(layar, proses, jendela)
        proses = None
        catat("tutup jendela resik", kode_tutup == 0,
              f"kode metu {kode_tutup}")
    finally:
        if proses is not None and proses.poll() is None:
            proses.kill()
        dhasar.resiki()
    lulus = sum(1 for _, k in hasil if k)
    print(f"\nRINGKESAN: {lulus} lulus, {len(hasil) - lulus} gagal")
    print(f"artefak: {KERJA}")
    return 0 if lulus == len(hasil) else 1


if __name__ == "__main__":
    sys.exit(utama())
