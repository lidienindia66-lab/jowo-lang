#!/usr/bin/env python3
"""Uji Editor Heksadesimal Jowo v0.2.0 (fitur wiwit Jawascript v0.25.0) (uji/fixtures/contoh-lama/hex_editor).

Pakai: python3 uji/hex_editor_e2e.py [jalur-jowo] [--screenshot JALUR.png]

Semua interaksi SUNGGUHAN lewat XTEST di Xvfb, tanpa kaitan uji di
editornya: argumen, dialog buka/simpan GTK, seret-culake dari
program GTK lain, ketik hex dan ASCII langsung di area data,
tempelan dari clipboard, Insert/Delete, urungkan/ulangi, cari
hex/teks (termasuk pola yang menyeberangi batas halaman dan batas
potongan 64 KiB), lompat offset, navigasi halaman dan Ctrl+panah,
klik mouse di kolom hex dan ASCII, konfirmasi simpan, cadangan
.bak, berkas kosong dan baru, berkas 150.000 byte yang disunting
di beberapa halaman sekaligus, serta galat: berkas hilang,
berubah di luar editor, symlink ditolak, offset tidak sah, pola
tidak ketemu, dan konfirmasi membuang perubahan saat keluar.

Tampilan dibaca balik seperti pengguna: Ctrl+A, Ctrl+C, lalu
clipboard X11 diurai jadi byte lagi dan dibandingkan persis.
Sesudah simpan, berkas di cakram diperiksa Python byte demi byte.

Layar Xvfb + input XTEST dipakai bersama dari gui_native_e2e.py,
clipboard dari editor_e2e.py, sumber seretan dari
gui_lengkap_e2e.py. Tanpa Xvfb, GTK3, ffmpeg, atau PIL rangkaian
ini DILEWATI dengan sebab jelas.
"""
import ctypes
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gui_native_e2e as dhasar  # noqa: E402
import editor_e2e as editor  # noqa: E402  (clipboard X11)
import gui_lengkap_e2e as lengkap  # noqa: E402  (seret/geometri/sumber XDND)

ROOT, cek, kompile = dhasar.ROOT, dhasar.cek, dhasar.kompile
JOWO, ENV = dhasar.JOWO, dhasar.ENV
RETURN, ESC, ALT, CTRL, SHIFT = (dhasar.RETURN, dhasar.ESC, dhasar.ALT,
                                 dhasar.CTRL, dhasar.SHIFT)
F3, F5, F6 = 0xFFC0, 0xFFC2, 0xFFC3
INSERT, DELETE, TAB = 0xFF63, 0xFFFF, 0xFF09
KANAN, KIRI, BAWAH, ATAS = 0xFF53, 0xFF51, 0xFF54, 0xFF52
PAGE_DOWN, PAGE_UP, HOME, END = 0xFF56, 0xFF55, 0xFF50, 0xFF57
PAPAN = (30, 36, 49)        # #1e2431 area data
KAHANAN = (53, 86, 201)     # #3556c9 bilah status


def miwiti(layar, binari, cwd, argumen=(), **env):
    lingkungan = layar.env(**env)
    lingkungan.setdefault("HOME", str(cwd))
    return subprocess.Popen([str(binari), *argumen], cwd=cwd, env=lingkungan,
                            text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT)


def mandheg(p):
    if p.poll() is None:
        p.terminate()
        try:
            p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            p.kill()


def judhul_ana(layar, judhul):
    return any(j == judhul for _, j in layar.jendela())


def fokus_editor(layar):
    # Tanpa pengatur jendela di Xvfb fokus papan ketik hilang sesudah
    # dialog modal tutup; kembalikan ke jendela editor dulu.
    cocok = [w for w, j in layar.jendela() if j.endswith("Editor Heksadesimal")]
    if cocok:
        dhasar._X.XSetInputFocus(
            ctypes.c_void_p(layar.d),
            ctypes.c_ulong(cocok[-1]), 0, 0)
        dhasar._X.XFlush(ctypes.c_void_p(layar.d))
        time.sleep(0.15)


def tekan(layar, keysym, *pangowah, ngenteni=0.3):
    layar.tombol(keysym, *pangowah)
    time.sleep(ngenteni)


def ctrl(layar, aksara, *liya, ngenteni=0.3):
    tekan(layar, ord(aksara), CTRL, *liya, ngenteni=ngenteni)


def ketik(layar, teks, ngenteni=0.35):
    layar.ketik(teks)
    time.sleep(ngenteni)


def salin_tampilan(layar):
    fokus_editor(layar)
    ctrl(layar, "a", ngenteni=0.15)
    ctrl(layar, "c", ngenteni=0.2)
    return editor.waca_clipboard(layar)


def urai_tampilan(teks):
    """Tampilan satu halaman jadi (offset awal, byte). Formatnya
    persis yang ditulis editor: kepala, lalu offset, 16 byte hex,
    dan |ASCII|; ASCII boleh memuat | jadi dipotong dari belakang
    dengan panjang tetap, bukan dipecah pada |."""
    baris = teks.splitlines()
    assert baris and baris[0].startswith("Offset"), teks[:200]
    asil = b""
    awal = None
    for siji in baris[1:]:
        if not siji or siji.startswith("("):
            continue
        lebar = len(siji) - 70
        offset = int(siji[:lebar], 16)
        if awal is None:
            awal = offset
        assert offset == awal + len(asil), (offset, awal, len(asil), siji)
        asil += bytes(int(x, 16) for x in siji[lebar + 2:-20].split())
        assert siji[-18] == "|" and siji[-1] == "|", siji
    return awal, asil


def lompat(layar, teks):
    fokus_editor(layar)
    ctrl(layar, "g")
    ketik(layar, teks)
    tekan(layar, RETURN, ngenteni=0.4)


def cari(layar, pola, teks=False):
    fokus_editor(layar)
    if teks:
        ctrl(layar, "f", SHIFT)
    else:
        ctrl(layar, "f")
    ctrl(layar, "a", ngenteni=0.15)
    ketik(layar, pola)
    tekan(layar, RETURN, ngenteni=0.6)
    tekan(layar, ESC)


def simpan(layar, jeneng):
    fokus_editor(layar)
    ctrl(layar, "s")
    cek(f"{jeneng}: konfirmasi simpan muncul",
        layar.fokus("Simpan perubahan?") is not None, layar.jendela())
    tekan(layar, ord("y"), ALT, ngenteni=0.8)  # _Ya


def uji_dasar(layar, td, binari):
    asli = bytes(range(256)) + b"Jowo!" + bytes([0, 255, 128])
    berkas = td / "data.bin"
    berkas.write_bytes(asli)
    karep = bytearray(asli)
    p = miwiti(layar, binari, td, (str(berkas),))
    try:
        cek("dasar: berkas argumen terbuka",
            layar.fokus("data.bin - Editor Heksadesimal") is not None,
            layar.jendela())
        time.sleep(0.7)
        teks = salin_tampilan(layar)
        awal, bita = urai_tampilan(teks)
        cek("dasar: semua 256 byte dan teks tampil persis",
            awal == 0 and bita == asli, (awal, len(bita)))
        cek("dasar: kepala, offset, dan ASCII",
            teks.splitlines()[0].startswith("Offset    00 01")
            and "|@ABCDEFGHIJKLMNO|" in teks
            and "00000100  4A 6F 77 6F" in teks, teks[:400])

        lompat(layar, "0x10")
        ketik(layar, "DEAD")
        karep[16:18] = b"\xde\xad"
        cek("dasar: judul bertanda belum disimpan",
            judhul_ana(layar, "* data.bin - Editor Heksadesimal"),
            layar.jendela())
        ctrl(layar, "z")
        _, bita = urai_tampilan(salin_tampilan(layar))
        cek("dasar: urungkan satu nibble terakhir",
            bita[16:18] == b"\xde\xa1", bita[16:18].hex())
        fokus_editor(layar)
        ctrl(layar, "y")
        _, bita = urai_tampilan(salin_tampilan(layar))
        cek("dasar: ulangi mengembalikan nibble",
            bita[16:18] == b"\xde\xad", bita[16:18].hex())

        lompat(layar, "256")
        tekan(layar, F6)
        ketik(layar, "X")
        karep[256] = ord("X")
        # Cari hex dari belakang temuan: melingkar ke DE AD, lalu
        # satu digit membuktikan byte mana yang terpilih.
        cari(layar, "DE AD")
        ketik(layar, "B")
        karep[16] = 0xBE
        cari(layar, "owo", teks=True)
        tekan(layar, F6)
        ketik(layar, "S")
        karep[257] = ord("S")
        _, bita = urai_tampilan(salin_tampilan(layar))
        cek("dasar: edit ASCII dan cari hex/teks memilih byte benar",
            bita == bytes(karep), (bita[16:18].hex(), bita[256:264]))

        lompat(layar, "0")
        tekan(layar, INSERT)
        ketik(layar, "FF")
        karep.insert(0, 0xFF)
        lompat(layar, "2")
        tekan(layar, DELETE)
        del karep[2]
        simpan(layar, "dasar")
        cek("dasar: berkas tersimpan persis sesudah sisip/hapus",
            berkas.read_bytes() == bytes(karep),
            (len(berkas.read_bytes()), len(karep)))
        cek("dasar: cadangan .bak isi lama persis",
            (td / "data.bin.bak").read_bytes() == asli)
        cek("dasar: judul bersih sesudah simpan",
            judhul_ana(layar, "data.bin - Editor Heksadesimal"),
            layar.jendela())
        fokus_editor(layar)
        ctrl(layar, "s", ngenteni=0.5)
        cek("dasar: simpan tanpa perubahan tidak membuka dialog",
            not judhul_ana(layar, "Simpan perubahan?")
            and berkas.read_bytes() == bytes(karep), layar.jendela())
    finally:
        mandheg(p)


def uji_navigasi_mouse(layar, td, binari):
    berkas = td / "navigasi.bin"
    berkas.write_bytes(bytes(128))
    karep = bytearray(128)
    p = miwiti(layar, binari, td, (str(berkas),))
    try:
        cek("navigasi: terbuka",
            layar.fokus("navigasi.bin - Editor Heksadesimal") is not None)
        time.sleep(0.7)
        fokus_editor(layar)
        tekan(layar, HOME, CTRL)
        tekan(layar, KANAN, CTRL)
        tekan(layar, BAWAH, CTRL)
        ketik(layar, "5A")
        karep[17] = 0x5A
        lompat(layar, "0")
        tekan(layar, KANAN)  # panah GtkTextView: ke nibble bawah
        ketik(layar, "B")
        karep[0] = 0x0B
        # Tempel sungguhan: pola diketik di isian cari, disalin,
        # lalu ditempel di byte 32.
        fokus_editor(layar)
        ctrl(layar, "f")
        ketik(layar, "CA FE")
        ctrl(layar, "a", ngenteni=0.15)
        ctrl(layar, "c", ngenteni=0.2)
        tekan(layar, ESC)
        lompat(layar, "32")
        ctrl(layar, "v", ngenteni=0.5)
        karep[32:34] = b"\xca\xfe"
        lompat(layar, "64")
        tekan(layar, TAB)
        ketik(layar, "Q")
        karep[64] = ord("Q")
        _, bita = urai_tampilan(salin_tampilan(layar))
        cek("navigasi: Ctrl+panah, panah, tempel, dan Tab ke ASCII",
            bita == bytes(karep),
            [i for i in range(128) if bita[i] != karep[i]])

        # Klik mouse: lebar aksara diukur dari piksel baris data
        # pertama sendiri, bukan koordinat tebakan.
        lompat(layar, "0")
        time.sleep(0.5)
        gambar = lengkap.potret(layar, td, "mouse.png")
        baris = lengkap.baris_teks(gambar, (0, 30, 760, 320))
        cek("mouse: baris kepala dan data ketemu", len(baris) >= 3, baris)
        y = baris[1]
        padhang = [x for x in range(760)
                   if min(gambar.getpixel((x, y))) > 150]
        x0, x1 = min(padhang), max(padhang)
        jembar_aksara = (x1 - x0) / 77
        # Kolom hex byte 5 adalah 25, ASCII byte 10 adalah 71.
        layar.klik(x0 + 25.5 * jembar_aksara, y)
        time.sleep(0.3)
        ketik(layar, "A")
        _, bita = urai_tampilan(salin_tampilan(layar))
        beda = [i for i in range(128) if bita[i] != karep[i]]
        cek("mouse: klik kolom hex memilih satu byte di dekatnya",
            len(beda) == 1 and 4 <= beda[0] <= 6
            and bita[beda[0]] in (0xA0, 0x0A), beda)
        fokus_editor(layar)
        ctrl(layar, "z")
        lompat(layar, "0")
        time.sleep(0.4)
        layar.klik(x0 + 71.5 * jembar_aksara, y)
        time.sleep(0.3)
        ketik(layar, "Z")
        _, bita = urai_tampilan(salin_tampilan(layar))
        beda = [i for i in range(128) if bita[i] != karep[i]]
        cek("mouse: klik kolom ASCII menulis karakter di sana",
            len(beda) == 1 and 9 <= beda[0] <= 11
            and bita[beda[0]] == ord("Z"), beda)
        fokus_editor(layar)
        ctrl(layar, "z")
        simpan(layar, "navigasi")
        cek("navigasi: berkas tersimpan persis",
            berkas.read_bytes() == bytes(karep))
    finally:
        mandheg(p)


def uji_besar(layar, td, binari):
    # 150.000 byte acak deterministik: jauh di atas satu halaman,
    # dengan penanda yang menyeberangi batas halaman (1.020) dan
    # batas potongan cari 64 KiB (65.534).
    data = bytearray(random.Random(42).randbytes(150000))
    data[1020:1034] = b"JOWO-HEX"
    data[65534:65540] = b"\xde\xad\xbe\xef\xca\xfe"
    asli = bytes(data)
    assert asli.count(b"JOWO-HEX") == 1
    assert asli.count(b"\xde\xad\xbe\xef\xca\xfe") == 1
    berkas = td / "besar.bin"
    berkas.write_bytes(asli)
    karep = bytearray(asli)
    p = miwiti(layar, binari, td, (str(berkas),))
    try:
        cek("besar: terbuka per halaman",
            layar.fokus("besar.bin - Editor Heksadesimal") is not None)
        time.sleep(0.8)
        awal, bita = urai_tampilan(salin_tampilan(layar))
        cek("besar: halaman pertama 1.024 byte persis",
            awal == 0 and bita == asli[:1024], (awal, len(bita)))
        fokus_editor(layar)
        tekan(layar, PAGE_DOWN, CTRL)
        awal, bita = urai_tampilan(salin_tampilan(layar))
        cek("besar: Ctrl+PageDown ke halaman kedua",
            awal == 1024 and bita == asli[1024:2048], (awal, len(bita)))
        fokus_editor(layar)
        tekan(layar, HOME, CTRL)
        cari(layar, "JOWO-HEX", teks=True)
        ketik(layar, "00")
        karep[1020] = 0
        cari(layar, "DEADBEEFCAFE")
        ketik(layar, "00")
        karep[65534] = 0
        awal, bita = urai_tampilan(salin_tampilan(layar))
        cek("besar: cari menyeberangi halaman dan potongan 64 KiB",
            awal == 64512 and bita[65534 - 64512] == 0
            and bita[65535 - 64512] == 0xAD, (awal, len(bita)))
        # Sisip di depan, sunting byte terakhir, hapus di tengah:
        # tiga halaman belum disimpan sekaligus, offset bergeser.
        lompat(layar, "10")
        tekan(layar, INSERT)
        ketik(layar, "FF")
        karep.insert(10, 0xFF)
        fokus_editor(layar)
        tekan(layar, END, CTRL)
        ketik(layar, "5A")
        karep[-1] = 0x5A
        lompat(layar, "2000")
        tekan(layar, DELETE)
        del karep[2000]
        simpan(layar, "besar")
        cek("besar: banyak halaman tersimpan persis, ukuran tetap",
            berkas.read_bytes() == bytes(karep),
            (len(berkas.read_bytes()), len(karep)))
        cek("besar: cadangan .bak isi lama persis",
            (td / "besar.bin.bak").read_bytes() == asli)
        fokus_editor(layar)
        tekan(layar, END, CTRL)
        awal, bita = urai_tampilan(salin_tampilan(layar))
        cek("besar: halaman terakhir sesudah simpan",
            awal == 149504 and bita == bytes(karep[149504:]),
            (awal, len(bita)))
    finally:
        mandheg(p)


def uji_cari_simpan_sebagai(layar, td, binari):
    data = bytearray(3000)
    for o in (100, 1500, 2500):
        data[o:o + 2] = b"\xaa\xbb"
    berkas = td / "cari.bin"
    berkas.write_bytes(bytes(data))
    karep = bytearray(data)
    p = miwiti(layar, binari, td, (str(berkas),))
    try:
        cek("cari: terbuka",
            layar.fokus("cari.bin - Editor Heksadesimal") is not None)
        time.sleep(0.7)
        # Tanpa menyalin tampilan di antaranya: Ctrl+A memang
        # memindahkan kursor GtkTextView ke awal, jadi temuan
        # berikut dibuktikan oleh suntingan terakhirnya.
        cari(layar, "AABB")
        tekan(layar, F3, ngenteni=0.6)
        tekan(layar, F3, ngenteni=0.6)
        tekan(layar, F3, SHIFT, ngenteni=0.6)
        ketik(layar, "00")
        karep[1500] = 0
        fokus_editor(layar)
        tekan(layar, PAGE_UP, CTRL)
        awal, _ = urai_tampilan(salin_tampilan(layar))
        cek("cari: Ctrl+PageUp kembali ke halaman pertama", awal == 0, awal)
        fokus_editor(layar)
        ctrl(layar, "z")
        awal, bita = urai_tampilan(salin_tampilan(layar))
        cek("cari: urungkan melompat ke halaman suntingannya",
            awal == 1024 and bita[1500 - 1024] == 0x0A, awal)  # satu nibble
        fokus_editor(layar)
        ctrl(layar, "y")
        ctrl(layar, "s", SHIFT)
        cek("simpan sebagai: dialog GTK muncul",
            layar.fokus("Simpan sebagai") is not None, layar.jendela())
        time.sleep(0.6)
        ctrl(layar, "a", ngenteni=0.3)
        ketik(layar, "salinan.bin")
        tekan(layar, ord("s"), ALT, ngenteni=1.0)  # _Simpen
        cek("simpan sebagai: F3/Shift+F3 dan isi persis, asli utuh",
            (td / "salinan.bin").read_bytes() == bytes(karep)
            and berkas.read_bytes() == bytes(data),
            (td / "salinan.bin").read_bytes()[1498:1504].hex())
        cek("simpan sebagai: judul pindah ke berkas baru",
            judhul_ana(layar, "salinan.bin - Editor Heksadesimal"),
            layar.jendela())
    finally:
        mandheg(p)


def uji_kosong_baru(layar, td, binari):
    omah = td / "omah"
    omah.mkdir()
    kosong = omah / "kosong.bin"
    kosong.write_bytes(b"")
    liyane = omah / "dari-dialog.bin"
    liyane.write_bytes(b"\x7fELF" + bytes(60))
    p = miwiti(layar, binari, omah, (str(kosong),))
    try:
        cek("kosong: terbuka",
            layar.fokus("kosong.bin - Editor Heksadesimal") is not None)
        time.sleep(0.7)
        cek("kosong: tampilan mengatakannya",
            "(berkas kosong" in salin_tampilan(layar))
        fokus_editor(layar)
        tekan(layar, INSERT)
        ketik(layar, "41")
        tekan(layar, INSERT, CTRL)  # sisip sesudah byte terpilih
        ketik(layar, "42")
        simpan(layar, "kosong")
        cek("kosong: dua byte tersimpan persis",
            kosong.read_bytes() == b"AB", kosong.read_bytes())

        fokus_editor(layar)
        ctrl(layar, "n")
        cek("baru: tanpa judul",
            judhul_ana(layar, "Tanpa judul - Editor Heksadesimal"),
            layar.jendela())
        tekan(layar, INSERT)
        ketik(layar, "FF")
        fokus_editor(layar)
        ctrl(layar, "s")
        cek("baru: Ctrl+S membuka dialog simpan sebagai GTK",
            layar.fokus("Simpan sebagai") is not None, layar.jendela())
        time.sleep(0.6)
        tekan(layar, ord("s"), ALT, ngenteni=0.8)  # _Simpen
        cek("baru: tersimpan dengan nama bawaan",
            (omah / "tanpa-judul.bin").read_bytes() == b"\xff",
            list(omah.iterdir()))

        fokus_editor(layar)
        ctrl(layar, "o")
        cek("dialog: buka GTK muncul",
            layar.fokus("Buka berkas") is not None, layar.jendela())
        time.sleep(0.6)
        ctrl(layar, "l", ngenteni=0.4)
        ketik(layar, str(liyane))
        tekan(layar, RETURN, ngenteni=0.8)
        cek("dialog: berkas dari dialog terbuka",
            judhul_ana(layar, "dari-dialog.bin - Editor Heksadesimal"),
            layar.jendela())
        _, bita = urai_tampilan(salin_tampilan(layar))
        cek("dialog: isinya persis", bita == liyane.read_bytes())
    finally:
        mandheg(p)


def uji_galat(layar, td, binari):
    p = miwiti(layar, binari, td, (str(td / "tidak-ada.bin"),))
    try:
        cek("galat: berkas hilang dialog jelas",
            layar.fokus("Gagal membuka berkas") is not None, layar.jendela())
        tekan(layar, ESC, ngenteni=0.5)
        cek("galat: jendela sambutan tetap hidup",
            p.poll() is None and judhul_ana(layar, "Editor Heksadesimal"),
            layar.jendela())
        cek("galat: sambutan menerangkan cara membuka",
            "Ctrl+O" in salin_tampilan(layar))
    finally:
        mandheg(p)

    # Berubah di luar: ukuran sama, halaman yang disunting beda.
    berkas = td / "luar.bin"
    berkas.write_bytes(bytes(64))
    p = miwiti(layar, binari, td, (str(berkas),))
    try:
        cek("luar: terbuka",
            layar.fokus("luar.bin - Editor Heksadesimal") is not None)
        time.sleep(0.7)
        ketik(layar, "FF")
        njaba = bytearray(64)
        njaba[1] = 0x77
        berkas.write_bytes(bytes(njaba))
        fokus_editor(layar)
        ctrl(layar, "s")
        cek("luar: simpan ditolak dengan dialog",
            layar.fokus("Berkas berubah di luar") is not None,
            layar.jendela())
        tekan(layar, ESC, ngenteni=0.5)
        cek("luar: cakram tidak ditimpa",
            berkas.read_bytes() == bytes(njaba))
        fokus_editor(layar)
        tekan(layar, F5)
        cek("luar: muat ulang minta konfirmasi membuang",
            layar.fokus("Buang perubahan?") is not None, layar.jendela())
        tekan(layar, ord("y"), ALT, ngenteni=0.7)
        _, bita = urai_tampilan(salin_tampilan(layar))
        cek("luar: sesudah muat ulang isi cakram yang tampil",
            bita == bytes(njaba), bita[:4].hex())
    finally:
        mandheg(p)

    # Symlink: dibuka mengikuti tujuan, ditolak saat menyimpan.
    tujuan = td / "tujuan.bin"
    tujuan.write_bytes(bytes(range(32)))
    tautan = td / "tautan.bin"
    tautan.symlink_to(tujuan)
    p = miwiti(layar, binari, td, (str(tautan),))
    try:
        cek("symlink: terbuka",
            layar.fokus("tautan.bin - Editor Heksadesimal") is not None)
        time.sleep(0.7)
        ketik(layar, "FF")
        simpan(layar, "symlink")
        cek("symlink: galat simpan jelas",
            layar.fokus("Gagal menyimpan") is not None, layar.jendela())
        tekan(layar, ESC, ngenteni=0.5)
        cek("symlink: tujuan dan tautan utuh",
            tujuan.read_bytes() == bytes(range(32)) and tautan.is_symlink())
    finally:
        mandheg(p)

    # Offset tidak sah, pola tidak ketemu, keluar dengan konfirmasi.
    berkas = td / "salah.bin"
    berkas.write_bytes(bytes(64))
    p = miwiti(layar, binari, td, (str(berkas),))
    try:
        cek("salah: terbuka",
            layar.fokus("salah.bin - Editor Heksadesimal") is not None)
        time.sleep(0.7)
        lompat(layar, "xyz")
        tekan(layar, ESC)
        ketik(layar, "A")
        _, bita = urai_tampilan(salin_tampilan(layar))
        cek("salah: offset tidak sah tidak memindahkan pilihan",
            bita[0] == 0xA0 and not any(bita[1:]), bita[:4].hex())
        lompat(layar, "0")
        cari(layar, "FFFF")
        _, bita = urai_tampilan(salin_tampilan(layar))
        cek("salah: pola tidak ketemu tidak mengubah apa-apa",
            bita[0] == 0xA0 and not any(bita[1:]))
        fokus_editor(layar)
        ctrl(layar, "q")
        cek("salah: keluar kotor minta konfirmasi",
            layar.fokus("Buang perubahan?") is not None, layar.jendela())
        tekan(layar, ESC, ngenteni=0.5)
        cek("salah: batal keluar tetap hidup", p.poll() is None)
        fokus_editor(layar)
        ctrl(layar, "q")
        cek("salah: konfirmasi keluar lagi",
            layar.fokus("Buang perubahan?") is not None)
        tekan(layar, ord("y"), ALT, ngenteni=0.3)
        cek("salah: keluar sesudah Ya, berkas tidak tersimpan",
            p.wait(timeout=10) == 0 and berkas.read_bytes() == bytes(64))
    finally:
        mandheg(p)


def uji_seret(layar, td, binari):
    berkas = td / "berkas seret.bin"
    berkas.write_bytes(b"\xde\xad\xbe\xef" + bytes(60))
    p = miwiti(layar, binari, td)
    sumber = None
    try:
        cek("seret: jendela sambutan",
            layar.fokus("Editor Heksadesimal") is not None)
        time.sleep(0.7)
        uri = "file://" + str(berkas).replace(" ", "%20")
        sumber_py = td / "sumber_seret.py"
        sumber_py.write_text(lengkap.SERET_SUMBER)
        sumber = subprocess.Popen(
            [sys.executable, str(sumber_py), uri], env=layar.env(),
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        cek("seret: program sumber GTK lain muncul",
            layar.fokus("SumberSeret") is not None)
        time.sleep(0.8)
        w = [w for w, j in layar.jendela() if j == "SumberSeret"][-1]
        x, y, j, d = lengkap.geometri(layar, w)
        lengkap.seret(layar, x + j // 2, y + d // 2, 220, 320,
                      langkah=24, ngenteni=0.08)
        time.sleep(0.8)
        cek("seret: berkas yang dijatuhkan terbuka",
            judhul_ana(layar, "berkas seret.bin - Editor Heksadesimal"),
            layar.jendela())
        _, bita = urai_tampilan(salin_tampilan(layar))
        cek("seret: isinya persis", bita == berkas.read_bytes())
    finally:
        mandheg(p)
        if sumber:
            sumber.terminate()


def uji_screenshot(layar, td, binari):
    # Screenshot berkas sungguhan: binari editornya sendiri.
    p = miwiti(layar, binari, td, (str(binari),))
    try:
        cek("screenshot: binari sendiri terbuka",
            layar.fokus(f"{binari.name} - Editor Heksadesimal") is not None,
            layar.jendela())
        time.sleep(0.9)
        _, bita = urai_tampilan(salin_tampilan(layar))
        cek("screenshot: kepala ELF sungguhan di halaman pertama",
            bita[:4] == b"\x7fELF" and len(bita) == 1024, bita[:8].hex())
        fokus_editor(layar)
        tekan(layar, HOME, CTRL, ngenteni=0.6)
        gambar = lengkap.potret(layar, td, "hex.png")
        biru = [(x, y) for y in range(gambar.height)
                for x in range(0, gambar.width, 4)
                if gambar.getpixel((x, y)) == KAHANAN]
        cek("screenshot: bilah status ketemu", bool(biru))
        jembar = max(x for x, _ in biru) + 4
        status_y = min(y for _, y in biru)
        dhuwur = max(y for _, y in biru) + 1
        papan = [y for y in range(dhuwur)
                 if sum(1 for x in range(0, jembar, 4)
                        if gambar.getpixel((x, y)) == PAPAN) > jembar // 8]
        cek("screenshot: area data mendominasi jendela",
            papan and max(papan) - min(papan) > dhuwur * 0.8
            and status_y > dhuwur * 0.9,
            (min(papan), max(papan), dhuwur))
        tujuan = dhasar.SCREENSHOT or td / "hex-editor.png"
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        gambar.crop((0, 0, jembar, dhuwur)).save(tujuan)
        cek("screenshot: ada isinya", tujuan.stat().st_size > 20000,
            tujuan.stat().st_size)
    finally:
        mandheg(p)


def main():
    with tempfile.TemporaryDirectory() as t:
        td = Path(t)
        if not shutil.which("Xvfb"):
            print("LEWATI hex editor GUI: Xvfb ora ana")
            print(f"KABEH LULUS ({dhasar.CACAH} pamriksa)")
            return 0
        pustaka = subprocess.run(["ldconfig", "-p"], text=True,
                                 capture_output=True).stdout
        if "libgtk-3.so.0" not in pustaka or not shutil.which("ffmpeg"):
            print("LEWATI hex editor GUI: GTK3 utawa ffmpeg ora ana")
            print(f"KABEH LULUS ({dhasar.CACAH} pamriksa)")
            return 0
        try:
            import PIL  # noqa: F401
        except ImportError:
            print("LEWATI hex editor GUI: PIL ora ana")
            print(f"KABEH LULUS ({dhasar.CACAH} pamriksa)")
            return 0
        binari = kompile(ROOT / "uji/fixtures/contoh-lama/hex_editor/utama.jowo",
                         td / "hex_editor")
        ldd = subprocess.run(["ldd", str(binari)], text=True,
                             capture_output=True).stdout.lower()
        cek("hex editor GTK3 tanpa WebKit dan tanpa GtkSourceView",
            "libgtk-3.so.0" in ldd and "webkit" not in ldd
            and "gtksourceview" not in ldd, ldd)
        r = subprocess.run([str(JOWO), "peling",
                            str(ROOT / "uji/fixtures/contoh-lama/hex_editor/utama.jowo")],
                           cwd=ROOT, env=ENV, text=True, capture_output=True)
        cek("hex editor bersih peling", "ora ana peling" in r.stdout, r.stdout)
        layar = dhasar.Layar()
        try:
            uji_dasar(layar, td, binari)
            uji_navigasi_mouse(layar, td, binari)
            uji_besar(layar, td, binari)
            uji_cari_simpan_sebagai(layar, td, binari)
            uji_kosong_baru(layar, td, binari)
            uji_galat(layar, td, binari)
            uji_seret(layar, td, binari)
            uji_screenshot(layar, td, binari)
        finally:
            layar.tutup()
    print(f"KABEH LULUS ({dhasar.CACAH} pamriksa)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
