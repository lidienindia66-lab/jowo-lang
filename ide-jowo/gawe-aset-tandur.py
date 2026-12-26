#!/usr/bin/env python3
"""Hasilkan src/aset_tandur.jowo dari aset IDE.

Aset teks IDE ditanam ke binari editor sebagai literal tulisan
supaya editor yang dipindah sendiri tetap bisa membuka mode
Raster dan HTML/CSS: saat aset di samping binari hilang atau
tidak lengkap, IDE menulis salinan tertanam ini ke folder
konfigurasi pengguna lalu memakai folder itu. Font raster,
lisensinya, dan ikon PNG ditanam sebagai base64url lalu
diuraikan src/data.jowo menjadi byte persis; folder pustaka/
tetap di samping binari jowo karena kompiler membacanya saat
mengompile program pengguna.

Jalankan sesudah mengubah berkas di aset/ atau aset-raster/:
    python3 gawe-aset-tandur.py
Regresi uji/ide_stabil_043_e2e.py memeriksa hasil generate
sama persis dengan berkas aset di cakram.
"""
import base64
import json
from pathlib import Path

OYOD = Path(__file__).resolve().parent
BERKAS = [
    ("aset/index.html", "aset_index"),
    ("aset/gaya.css", "aset_gaya"),
    ("aset/aplikasi.js", "aset_aplikasi"),
    ("aset-raster/index.html", "aset_raster_index"),
    ("aset-raster/gaya.css", "aset_raster_gaya"),
]
UKURAN_POTONGAN = 3000
BERKAS_BINER = [
    ("../pustaka/trapan/font/DejaVuSans-Jowo.ttf", "font_sans_b64"),
    ("../pustaka/trapan/font/DejaVuSansMono-Jowo.ttf", "font_mono_b64"),
    ("../pustaka/trapan/font/LISENSI-DejaVu.txt", "lisensi_font_b64"),
    ("jowo-icon-256.png", "ikon_b64"),
]


def potongan(teks):
    return [teks[i:i + UKURAN_POTONGAN]
            for i in range(0, len(teks), UKURAN_POTONGAN)] or [""]


def utama():
    baris = [
        "# aset_tandur — salinan tertanam aset teks IDE Jowo.",
        "#",
        "# Berkas ini DIHASILKAN oleh gawe-aset-tandur.py dari",
        "# aset/ dan aset-raster/; jangan diubah tangan. Ubah",
        "# berkas asetnya lalu jalankan generator itu lagi.",
        "# Isinya ditanam ke binari editor supaya editor yang",
        "# dipindah sendiri tetap bisa membuka mode Raster dan",
        "# HTML/CSS: src/data.jowo menulis salinan ini ke folder",
        "# konfigurasi pengguna bila aset di samping binari",
        "# hilang atau tidak lengkap. Font raster, lisensinya,",
        "# dan ikon PNG ditanam sebagai base64url di bawah;",
        "# src/data.jowo menguraikannya menjadi byte persis.",
        "",
    ]
    for relatif, jeneng in BERKAS:
        isi = (OYOD / relatif).read_text(encoding="utf-8")
        baris.append(f"# Isi persis {relatif} ({len(isi.encode())} bita).")
        baris.append(f"fungsi {jeneng}() -> tulisan:")
        potong = potongan(isi)
        for i, siji in enumerate(potong):
            awalan = "    iki isi = " if i == 0 else "    isi = isi + "
            baris.append(awalan + json.dumps(siji, ensure_ascii=False))
        baris.append("    mbalekake isi")
        baris.append("")
    for relatif, jeneng in BERKAS_BINER:
        isi = (OYOD / relatif).read_bytes()
        kode = base64.urlsafe_b64encode(isi).decode("ascii")
        baris.append(f"# Base64url persis {relatif} ({len(isi)} bita).")
        baris.append(f"fungsi {jeneng}() -> tulisan:")
        potong = potongan(kode)
        for i, siji in enumerate(potong):
            awalan = "    iki isi = " if i == 0 else "    isi = isi + "
            baris.append(awalan + json.dumps(siji))
        baris.append("    mbalekake isi")
        baris.append("")
    baris += [
        "# Nilai satu aksara base64url; -1 bila bukan aksara sah.",
        "fungsi nilai_b64(b: utuh) -> utuh:",
        "    yen b >= 65 lan b <= 90:",
        "        mbalekake b - 65",
        "    yen b >= 97 lan b <= 122:",
        "        mbalekake b - 71",
        "    yen b >= 48 lan b <= 57:",
        "        mbalekake b + 4",
        "    yen b == 45:",
        "        mbalekake 62",
        "    yen b == 95:",
        "        mbalekake 63",
        "    mbalekake -1",
        "",
        "# Uraikan base64url tertanam menjadi byte persis.",
        "fungsi bita_b64(s: tulisan) -> dhaptar<utuh>:",
        "    iki asil: dhaptar<utuh> = []",
        "    iki dawa_s = dawa(s)",
        "    nalika dawa_s > 0 lan aksara(s, dawa_s - 1) == 61:",
        "        dawa_s = dawa_s - 1",
        "    yen dawa_s % 4 == 1:",
        "        mbalekake asil",
        "    kanggo i ing 0 nganti dawa_s - 1:",
        "        yen nilai_b64(aksara(s, i)) < 0:",
        "            mbalekake []",
        "    iki i = 0",
        "    nalika i + 4 <= dawa_s:",
        "        iki a = nilai_b64(aksara(s, i))",
        "        iki b = nilai_b64(aksara(s, i + 1))",
        "        iki c = nilai_b64(aksara(s, i + 2))",
        "        iki d = nilai_b64(aksara(s, i + 3))",
        "        tambah(asil, a * 4 + b / 16)",
        "        tambah(asil, (b % 16) * 16 + c / 4)",
        "        tambah(asil, (c % 4) * 64 + d)",
        "        i = i + 4",
        "    iki sisa = dawa_s - i",
        "    yen sisa == 2:",
        "        iki a = nilai_b64(aksara(s, i))",
        "        iki b = nilai_b64(aksara(s, i + 1))",
        "        tambah(asil, a * 4 + b / 16)",
        "    yen sisa == 3:",
        "        iki a = nilai_b64(aksara(s, i))",
        "        iki b = nilai_b64(aksara(s, i + 1))",
        "        iki c = nilai_b64(aksara(s, i + 2))",
        "        tambah(asil, a * 4 + b / 16)",
        "        tambah(asil, (b % 16) * 16 + c / 4)",
        "    mbalekake asil",
        "",
        "# Byte berkas biner tertanam menurut nama berkasnya.",
        "fungsi bita_aset(jeneng: tulisan) -> dhaptar<utuh>:",
        '    yen jeneng == "DejaVuSans-Jowo.ttf":',
        "        mbalekake bita_b64(font_sans_b64())",
        '    yen jeneng == "DejaVuSansMono-Jowo.ttf":',
        "        mbalekake bita_b64(font_mono_b64())",
        '    yen jeneng == "LISENSI-DejaVu.txt":',
        "        mbalekake bita_b64(lisensi_font_b64())",
        '    yen jeneng == "jowo-icon-256.png":',
        "        mbalekake bita_b64(ikon_b64())",
        "    mbalekake []",
        "",
        "# Ukuran byte berkas biner tertanam; 0 bila tidak ada.",
        "fungsi ukuran_bita_aset(jeneng: tulisan) -> utuh:",
        '    yen jeneng == "DejaVuSans-Jowo.ttf":',
        f"        mbalekake {(OYOD / '../pustaka/trapan/font/DejaVuSans-Jowo.ttf').stat().st_size}",
        '    yen jeneng == "DejaVuSansMono-Jowo.ttf":',
        f"        mbalekake {(OYOD / '../pustaka/trapan/font/DejaVuSansMono-Jowo.ttf').stat().st_size}",
        '    yen jeneng == "LISENSI-DejaVu.txt":',
        f"        mbalekake {(OYOD / '../pustaka/trapan/font/LISENSI-DejaVu.txt').stat().st_size}",
        '    yen jeneng == "jowo-icon-256.png":',
        f"        mbalekake {(OYOD / 'jowo-icon-256.png').stat().st_size}",
        "    mbalekake 0",
        "",
        "# Isi aset tertanam menurut jalur relatifnya; \"\" bila",
        "# jalur itu bukan aset teks IDE yang ditanam.",
        "fungsi isi_aset(relatif: tulisan) -> tulisan:",
    ]
    for relatif, jeneng in BERKAS:
        baris.append(f'    yen relatif == "{relatif}":')
        baris.append(f"        mbalekake {jeneng}()")
    baris += [
        '    mbalekake ""',
        "",
        "# Daftar berkas wajib satu mode tampilan, relatif",
        "# terhadap folder asetnya.",
        "fungsi berkas_wajib(jinising: tulisan) -> dhaptar<tulisan>:",
        '    yen jinising == "raster":',
        '        iki raster: dhaptar<tulisan> = ["index.html", "gaya.css"]',
        "        mbalekake raster",
        '    iki html: dhaptar<tulisan> = ["index.html", "gaya.css", "aplikasi.js"]',
        "    mbalekake html",
        "",
        "# Nama folder aset satu mode tampilan.",
        "fungsi wadhah_aset(jinising: tulisan) -> tulisan:",
        '    yen jinising == "raster":',
        '        mbalekake "aset-raster"',
        '    mbalekake "aset"',
        "",
    ]
    tujuan = OYOD / "src" / "aset_tandur.jowo"
    tujuan.write_text("\n".join(baris), encoding="utf-8")
    print(f"{tujuan} ({tujuan.stat().st_size} bita)")


if __name__ == "__main__":
    utama()
