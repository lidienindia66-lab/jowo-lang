#!/usr/bin/env python3
"""Regresi pencarian cithakan Laras di Windows (v0.49.2).

Pengguna Windows/RDP: Bangun contoh-laras gagal kode 1,
pangolah/kaca.jowo:145 cithakan bertipe 'babagan.cithakan'
dianggap tidak ketemu atau keluar dari wadah, padahal berkasnya
ada di cithakan/. Sebabnya jalur kanonik Windows memakai
pemisah \\ (GetFinalPathNameByHandleW), sedangkan pemeriksaan
di kompiler/laras_cli.jowo hanya menerima awalan wadah + "/".

Perbaikan: _ck_ing_wadhah menerima pemisah / dan \\ serta
tidak peka besar-kecil huruf di Windows, sama seperti
_ing_ngisor di pustaka/web/cithakan.jowo.

Bukti jalan: jowo.exe hasil kompile ulang source ini di Wine,
`laras bangun` di contoh-laras paket Windows v0.49.2 berhasil
menghasilkan asil/contoh-laras.exe (sebelumnya gagal kode 1
dengan pesan persis di atas). Uji ini menjaga bentuk statisnya.

Jalankan: python3 uji/laras_cithakan_windows_e2e.py
"""
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng)
    if not kahanan:
        GAGAL.append(jeneng)


def main():
    laras_cli = (OYOD / "kompiler" / "laras_cli.jowo").read_text(
        errors="replace")
    priksa("helper-ing-wadhah-ada",
           "fungsi _ck_ing_wadhah(dalan: &tulisan, wadhah: &tulisan)"
           in laras_cli)
    priksa("pemisah-backslash-khusus-windows",
           "mbalekake sistem.ing_windows() lan b == 92" in laras_cli
           and "mbalekake b == 47 utawa b == 92" not in laras_cli)
    priksa("linux-pemisah-garis-miring-tetap",
           "yen b == 47:" in laras_cli
           and 'iki dalan = g.wadhah_kanonik + "/" + *jeneng' in laras_cli)
    priksa("tanpa-penggantian-pemisah-global",
           "ganti_kabeh" not in laras_cli.split("_ck_ing_wadhah")[1].split("fungsi _ck_waca_cithakan")[0])
    priksa("windows-tidak-peka-huruf",
           "yen sistem.ing_windows():" in laras_cli
           and "_ck_cilik(&d)" in laras_cli)
    priksa("tanpa-awalan-garis-miring-saja",
           'wiwitan(kanonik, g.wadhah_kanonik + "/")' not in laras_cli)
    priksa("waca-cithakan-memakai-helper",
           "_ck_ing_wadhah(&kanonik, &g.wadhah_kanonik)" in laras_cli)
    print(f"{CACAH - len(GAGAL)}/{CACAH} lulus")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    raise SystemExit(main())
