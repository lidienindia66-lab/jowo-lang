#!/usr/bin/env python3
"""Regresi blocker HP v0.41.0 -> v0.42.0: IDE di Ubuntu HP/proot.

Log HP persis (pengguna, /usr/lib/jowo, ./editor_jowo):
dbind-WARNING AT-SPI org.a11y.Bus tidak ada;
GLib-GObject-CRITICAL g_closure_unref assertion
'old_flags.flags.ref_count > 0' failed; lalu
`galat: panggilan fungsi jero banget, ngliwati wates tumpukan;
rekursi utawa drop bersarang kudu dikurangi` dan kembali ke
prompt. Artinya jalur pengguna masih masuk GTK lalu trap,
bukan Raster. AT-SPI bukan akar.

Perbaikan yang digerbang di sini:
- Mode Native tersimpan di proot diganti Raster (seperti HTML
  tersimpan), pengaturan tidak diubah.
- Raster yang gagal di proot tidak jatuh ke native GTK;
  berhenti dengan log + pesan Indonesia jelas.
- Sesi Raster abnormal sebelumnya di proot tidak diganti
  native GTK pada startup berikutnya.

Bukti di sini VM saja; HP tetap belum terbukti sampai
pengguna menguji v0.42.0 di perangkatnya.

Jalankan: JOWO=/jalur/jowo python3 uji/ide_proot_042_e2e.py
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


def utama():
    logika = (OYOD / "ide-jowo/src/logika.jowo").read_text()
    inti = (OYOD / "ide-jowo/inti.jowo").read_text()
    priksa("sumber-native-proot-raster",
           "Mode Native tersimpan, tetapi di HP/proot IDE memakai Raster"
           in logika)
    priksa("sumber-fallback-proot-ora-gtk",
           "raster gagal ing proot, ora tiba menyang native GTK" in inti
           and "native GTK ora dicoba" in inti)
    priksa("sumber-penanda-proot-ora-native",
           "putusan_penanda" in inti and "penanda_mode=" in inti
           and "mode_awal=" in inti)

    with tempfile.TemporaryDirectory(prefix="ide-proot-042-") as td:
        w = Path(td)
        sumber = w / "putusan.jowo"
        dalan_logika = OYOD / "ide-jowo/src/logika.jowo"
        sumber.write_text(
            f'nganggo "{dalan_logika}" dadi logika\n'
            'nulis logika.putusan_mode("native", salah, bener, bener, 8388608).0\n'
            'nulis logika.putusan_mode("native", salah, salah, salah, 8388608).0\n'
            'nulis logika.putusan_mode("html", salah, bener, bener, 8388608).0\n'
            'nulis logika.putusan_mode("otomatis", salah, bener, bener, 8388608).0\n'
            'nulis logika.putusan_mode("raster", salah, bener, bener, 8388608).0\n'
            # Simulasi loop HP: Raster abnormal -> cadangan
            # Native -> Native abnormal -> startup ketiga
            # kembali Raster, bukan Native lagi. Di proot
            # Raster abnormal tetap Raster.
            'nulis logika.putusan_penanda("raster", "raster", salah).0\n'
            'nulis logika.putusan_penanda("raster", "native", salah).0\n'
            'nulis logika.putusan_penanda("raster", "raster", bener).0\n'
            'nulis logika.putusan_penanda("native", "native", salah).0\n'
            'nulis logika.putusan_penanda("native", "raster", salah).0\n'
            'nulis logika.putusan_penanda("otomatis", "", salah).0\n')
        env = dict(os.environ, JOWO_TANPA_CACHE="1",
                   JOWO_DALAN=str(OYOD / "pustaka"))
        r = subprocess.run([str(JOWO), str(sumber), "-o", str(w / "putusan")],
                           capture_output=True, text=True, timeout=180, env=env)
        priksa("putusan-kompile", r.returncode == 0, r.stdout + r.stderr)
        if r.returncode == 0:
            r2 = subprocess.run([str(w / "putusan")], capture_output=True,
                                text=True, timeout=30, env=env)
            priksa("putusan-mode-proot",
                   r2.returncode == 0
                   and r2.stdout == "raster\nnative\nraster\nraster\nraster\nnative\nraster\nraster\nraster\nnative\notomatis\n",
                   f"kode={r2.returncode} metu={r2.stdout!r} "
                   f"galat={r2.stderr!r}")

    print(f"ide_proot_042: {CACAH - len(GAGAL)}/{CACAH} lulus")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    raise SystemExit(utama())
