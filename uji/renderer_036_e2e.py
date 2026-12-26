#!/usr/bin/env python3
# Regresi renderer raster v0.36.0: timer berkala, kait
# sebelum tutup (batal lalu izin), tutup_raster, pembatas
# panel data-geser +-7px, Escape modal, data-pencet daftar
# koma, atribut style, tombol data-ikon+teks, flex:1
# textarea, absolute relatif induk, dan pre-wrap.
#
# Jalankan: python3 uji/renderer_036_e2e.py
# Seed lewat JOWO_SEED. Bukti VM Linux/Xvfb saja.

import os
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import renderer_raster_e2e as dhasar  # noqa: E402

KERJA = Path("/tmp/jowo-renderer-036-uji")
hasil = []


def catat(jeneng, lulus, detail=""):
    hasil.append((jeneng, bool(lulus)))
    print(f"[{'LULUS' if lulus else 'GAGAL'}] {jeneng}"
          + (f" — {detail}" if detail else ""), flush=True)


HTML = """<!doctype html>
<html><head><meta charset="utf-8">
<link rel="stylesheet" href="gaya.css"></head>
<body><div id="aplikasi">
<div id="bilah">
  <button id="bukak" type="button" data-prentah="bukak"
    data-pencet="ctrl+o,ctrl+p" data-ikon="wadhah-kabukak">Buka</button>
  <button id="simpen" type="button" data-prentah="simpen"
    data-ikon="simpen">Simpan</button>
  <span id="kahanan">wiwit</span>
</div>
<div id="tengah">
  <aside id="sisih"><p>Sidebar</p><div id="ngisor">ngisor</div></aside>
  <div id="geser-sisih" data-geser="mendatar" data-prentah="geser"></div>
  <section id="editor">
    <div id="area"><textarea id="kode">isi</textarea></div>
    <pre id="weton">tembung dawa banget kanggo mbungkus baris ing panel weton iki supaya katon</pre>
  </section>
</div>
<div id="modal" data-modal="bener" data-prentah="modal_tutup">
  <p>Modal uji</p>
  <button id="modal-ok" type="button" data-prentah="modal_ok">OK</button>
</div>
</div></body></html>
"""

CSS = """
* { box-sizing: border-box; }
body { margin: 0; background: #101216; color: #e8e8e8;
       font-family: sans-serif; font-size: 13px; }
#aplikasi { height: 100vh; display: flex; flex-direction: column; }
#bilah { height: 44px; padding: 6px; display: flex; gap: 8px;
         align-items: center; background: #171a20; }
button { padding: 6px 12px; background: #232833; color: #fff;
         border: 1px solid #3a4152; border-radius: 6px; }
#tengah { display: flex; flex: 1 1 0px; min-height: 0px; }
#sisih { width: 200px; flex: 0 0 auto; position: relative;
         background: #14161c; padding: 8px; }
#ngisor { position: absolute; left: 8px; bottom: 8px; }
#geser-sisih { width: 5px; flex: 0 0 auto; background: #c9a227; }
#editor { display: flex; flex-direction: column; flex: 1 1 0px;
          min-width: 0px; }
#area { display: flex; flex: 1 1 0px; min-height: 0px; }
#kode { flex: 1 1 0px; min-height: 0px; background: #0a0b0d;
        color: #eee; border: 0; padding: 8px;
        font-family: monospace; font-size: 13px; }
#weton { height: 64px; margin: 0; padding: 8px;
         font-family: monospace; white-space: pre-wrap;
         background: #14161c; }
#modal { position: fixed; left: 300px; top: 180px; width: 320px;
         background: #232b38; border: 1px solid #4a5568;
         border-radius: 10px; padding: 20px; }
"""

PROGRAM = r'''
nganggo trapan

wadah cacah_timer: utuh = 0
wadah cacah_kait: utuh = 0
wadah ambane_sisih: utuh = 200

fungsi cathet(teks: tulisan):
    iki _a = nambah_berkas("/tmp/jowo-renderer-036-uji/cathetan.txt", teks + "\n")

fungsi pangolah(data: tulisan) -> tulisan:
    iki prentah = trapan.isi_tulisan(data, "_prentah")
    iki kejadian = trapan.isi_tulisan(data, "_kejadian")
    cathet(prentah + " " + kejadian + " " + trapan.isi_tulisan(data, "_pencet") + " " + trapan.isi_tulisan(data, "_sumber") + " " + trapan.isi_tulisan(data, "_data"))
    yen prentah == "bukak":
        mbalekake "{\"modal\":{\"modal\":\"bener\"}}"
    yen prentah == "modal_tutup" utawa prentah == "modal_ok":
        mbalekake "{\"modal\":{\"modal\":\"ora\"}}"
    yen prentah == "geser":
        ambane_sisih = ambane_sisih + tulisan_dadi_utuh(trapan.isi_tulisan(data, "_data"))
        mbalekake "{\"atribut\":{\"sisih\":{\"style\":\"width:" + dadi_tulisan(ambane_sisih) + "px\"}}}"
    yen prentah == "simpen":
        iki _t = trapan.tutup_raster()
    mbalekake "{}"

fungsi pangolah_timer(data: tulisan) -> tulisan:
    cacah_timer = cacah_timer + 1
    cathet("timer " + trapan.isi_tulisan(data, "_prentah") + " " + dadi_tulisan(cacah_timer))
    mbalekake "{\"teks\":{\"kahanan\":\"timer " + dadi_tulisan(cacah_timer) + "\"}}"

fungsi pangolah_kait(data: tulisan) -> tulisan:
    cacah_kait = cacah_kait + 1
    cathet("kait " + trapan.isi_tulisan(data, "_kejadian") + " " + dadi_tulisan(cacah_kait))
    yen cacah_kait == 1:
        mbalekake "{\"tutup\":\"ora\",\"teks\":{\"kahanan\":\"tutup dibatalake\"}}"
    mbalekake "{}"

fungsi utama():
    yen ora trapan.jendela_raster("uji036", "Renderer 036 Uji", "/tmp/jowo-renderer-036-uji/aset", 900, 560):
        nulis_galat("GAGAL: " + trapan.galat_raster())
        metu(3)
    iki _a = trapan.ndhaptarake_prentah_raster("uji036", "bukak", pangolah)
    iki _b = trapan.ndhaptarake_prentah_raster("uji036", "simpen", pangolah)
    iki _c = trapan.ndhaptarake_prentah_raster("uji036", "modal_tutup", pangolah)
    iki _d = trapan.ndhaptarake_prentah_raster("uji036", "modal_ok", pangolah)
    iki _e = trapan.ndhaptarake_prentah_raster("uji036", "geser", pangolah)
    yen ora trapan.ndhaptarake_timer_raster("uji036", "poll", 200, pangolah_timer):
        nulis_galat("GAGAL timer: " + trapan.galat_raster())
        metu(3)
    yen ora trapan.ndhaptarake_kait_tutup_raster("uji036", pangolah_kait):
        nulis_galat("GAGAL kait: " + trapan.galat_raster())
        metu(3)
    yen ora trapan.mlaku_raster():
        nulis_galat("GAGAL: " + trapan.galat_raster())
        metu(3)
    cathet("rampung resik")

utama()
'''


def ngenteni_berkas(berkas, teks, wates=10):
    pungkasan = time.time() + wates
    while time.time() < pungkasan:
        if berkas.exists() and teks in berkas.read_text(
                encoding="utf-8", errors="replace"):
            return True
        time.sleep(0.1)
    return False


def utama():
    if KERJA.exists():
        shutil.rmtree(KERJA)
    aset = KERJA / "aset"
    aset.mkdir(parents=True)
    (aset / "index.html").write_text(HTML, encoding="utf-8")
    (aset / "gaya.css").write_text(CSS, encoding="utf-8")
    sumber = KERJA / "utama.jowo"
    sumber.write_text(PROGRAM, encoding="utf-8")
    binari = KERJA / "uji036"
    kode, _, galat, suwe = dhasar.kompile(sumber, binari)
    catat("kompile program renderer 0.36", kode == 0,
          f"{suwe:.1f} dhetik; {galat.strip()[:160]}")
    if kode != 0:
        return 1
    layar = dhasar.Layar()
    cathetan = KERJA / "cathetan.txt"
    proses = dhasar.miwiti_aplikasi(layar, binari, {}, KERJA)
    jendela = layar.golek_jendela("Renderer 036 Uji")
    catat("jendela kabukak", jendela is not None)
    if not jendela:
        proses.kill()
        return 1
    time.sleep(0.8)
    layar.jepret(KERJA / "01-awal.png")
    catat("timer berkala mlaku", ngenteni_berkas(cathetan, "timer poll 3"))
    # Ctrl+P saka daftar koma data-pencet mbukak modal.
    layar.tombol(jendela, "ctrl+p")
    time.sleep(0.5)
    layar.jepret(KERJA / "02-modal.png")
    catat("data-pencet daftar koma (ctrl+p)",
          ngenteni_berkas(cathetan, "bukak pencet ctrl+p"))
    # Escape nutup modal liwat kejadian tutup.
    layar.tombol(jendela, "Escape")
    catat("Escape modal kejadian tutup",
          ngenteni_berkas(cathetan, "modal_tutup tutup"))
    time.sleep(0.4)
    layar.jepret(KERJA / "03-sawise-escape.png")
    catat("modal ora kabukak maneh",
          dhasar.sidik_berkas(KERJA / "02-modal.png")
          != dhasar.sidik_berkas(KERJA / "03-sawise-escape.png"))
    # Seret pembatas: tekan 6px ing kiwa pembatas (x=205),
    # yaiku ing njero daerah tangkap +-7px, geser +40px.
    klien = layar.klien
    klien.gerak(jendela, 199, 300)
    time.sleep(0.15)
    klien.kirim_kedadeyan(
        jendela, dhasar.TOPENG_MOUSE_TEKAN,
        klien._kedadeyan_pointer(4, 1, jendela, 199, 300))
    time.sleep(0.15)
    klien.gerak(jendela, 239, 300)
    time.sleep(0.3)
    klien.kirim_kedadeyan(
        jendela, dhasar.TOPENG_MOUSE_CUL,
        klien._kedadeyan_pointer(5, 1, jendela, 239, 300,
                                 dhasar.STATE_TOMBOL1))
    catat("data-geser hit +-7px + delta",
          ngenteni_berkas(cathetan, "geser geser  geser-sisih 40"))
    time.sleep(0.4)
    layar.jepret(KERJA / "04-geser.png")
    catat("atribut style ambane panel owah",
          dhasar.sidik_berkas(KERJA / "03-sawise-escape.png")
          != dhasar.sidik_berkas(KERJA / "04-geser.png"))
    # Kait tutup: sepisan dibatalake, kapindho diidinake.
    layar.klien.tutup_jendela(jendela)
    catat("kait tutup mbatalake",
          ngenteni_berkas(cathetan, "kait tutup-jendela 1"))
    time.sleep(0.5)
    catat("proses isih urip sawise batal tutup",
          proses.poll() is None)
    layar.klien.tutup_jendela(jendela)
    try:
        kode_metu = proses.wait(timeout=10)
    except Exception:
        kode_metu = None
        proses.kill()
    catat("kait tutup ngidinake + metu resik",
          kode_metu == 0
          and ngenteni_berkas(cathetan, "kait tutup-jendela 2")
          and ngenteni_berkas(cathetan, "rampung resik"),
          f"kode={kode_metu}")
    gagal = [j for j, ok in hasil if not ok]
    print(f"\nRINGKESAN: {len(hasil) - len(gagal)} lulus, "
          f"{len(gagal)} gagal")
    print(f"artefak: {KERJA}")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(utama())
