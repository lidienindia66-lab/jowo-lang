#!/usr/bin/env python3
"""E2E lapisan platform jendela raster trapan (v0.35).

Linux: kompile program uji yang mengimpor
pustaka/trapan/platform_linux.jowo, jalankan di Xvfb dengan
auth cookie MIT-MAGIC-COOKIE-1, lalu periksa dari klien X11
Python murni (soket Unix, tanpa python-xlib): jendela muncul
dengan judul benar, piksel PutImage persis di empat kuadran
(GetImage), kejadian sintetis mouse/roda/tombol/teks/resize/
WM_DELETE_WINDOW sampai sebagai tuple tr_platform_*, dan
clipboard selection dua arah (Jowo pemilik -> Python membaca,
Python pemilik -> Jowo membaca). Tanpa cookie yang benar
pembukaan harus gagal jelas.

Windows: kompile silang program yang sama dengan
platform_windows.jowo menjadi PE32+, periksa impor
user32/gdi32, periksa statis kelas jendela BUTTON +
BS_OWNERDRAW dan gaya WS_OVERLAPPEDWINDOW (regresi
maximize: kelas STATIC+SS_NOTIFY menjawab WM_NCHITTEST
HTCLIENT untuk caption/tombol maximize/bingkai sehingga
jendela tidak bisa di-maximize/dipindah/diubah ukurannya),
lalu smoke di Wine bila wine/wine64 tersedia (buka jendela,
SetDIBitsToDevice, clipboard tulis/baca, hit-test
caption/tombol maximize/bingkai/klien lewat WM_NCHITTEST,
tutup). Tanpa Wine bagian itu dilewati dengan sebab jelas.
Ini bukti VM/Xvfb/Wine, BUKAN bukti HP/proot/Winlator/PC.

Binari jowo: $JOWO_BIN/$JOWO, atau seed
~/workspace/jowo-release-work-0.34.0/binari/jowo, atau jowo
di PATH. Prefix Wine: $JOWO_PE_WINEPREFIX atau
~/.cache/jowo-pe-uji/wineprefix.

Jalankan: python3 uji/platform_raster_e2e.py
"""
import os
import select
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
SEED = Path.home() / "workspace" / "jowo-release-work-0.34.0" / "binari" / "jowo"
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
            or (SEED if SEED.exists() else shutil.which("jowo") or "jowo"))
PREFIX_WINE = Path(os.environ.get(
    "JOWO_PE_WINEPREFIX",
    Path.home() / ".cache" / "jowo-pe-uji" / "wineprefix"))

gagal = []
lulus = 0


def cathet(jeneng, ok, katrangan=""):
    global lulus
    if ok:
        lulus += 1
        print(f"lulus  {jeneng}")
    else:
        gagal.append(jeneng)
        print(f"GAGAL  {jeneng} {str(katrangan)[:500]}")


SUMBER_UJI = r'''
nganggo "{dalan_platform}" dadi platform
{hittest_def}

fungsi gawe_piksel(jembar: utuh, dhuwur: utuh) -> dhaptar<utuh>:
    iki piksel: dhaptar<utuh> = []
    kanggo y ing 0 nganti dhuwur - 1:
        kanggo x ing 0 nganti jembar - 1:
            yen x < jembar / 2 lan y < dhuwur / 2:
                tambah(piksel, 4294901760)
            liyane:
                yen x >= jembar / 2 lan y < dhuwur / 2:
                    tambah(piksel, 4278255360)
                liyane:
                    yen x < jembar / 2:
                        tambah(piksel, 4278190335)
                    liyane:
                        tambah(piksel, 4294967295)
    mbalekake piksel

iki mode = "jendela"
yen cacah_argumen() > 0:
    mode = argumen(0)
yen ora platform.tr_platform_buka("Uji Platform Raster", 320, 240):
    nulis_galat("GAGAL BUKA " + platform.tr_platform_galat())
    metu(1)
iki piksel = gawe_piksel(320, 240)
iki tampil_ok = platform.tr_platform_tampil(&piksel, 320, 240, 0, 0, 0, 0)
# Daerah kotor: kuadran kiwa-ndhuwur diganti putih wae.
kanggo y ing 0 nganti 119:
    kanggo x ing 0 nganti 159:
        piksel[y * 320 + x] = 4294967295
iki reged_ok = platform.tr_platform_tampil(&piksel, 320, 240, 0, 0, 160, 120)
tampil_ok = tampil_ok lan reged_ok
nulis "SIAP", platform.tr_platform_jembar(), platform.tr_platform_dhuwur(), tampil_ok
yen mode == "clip-tulis":
    nulis "CLIP-TULIS", platform.tr_platform_clipboard_tulis("halo clipboard raster")
yen mode == "clip-waca":
    nulis "CLIP=" + platform.tr_platform_clipboard_waca() + " GALAT=" + platform.tr_platform_galat()
yen mode == "smoke":
    nulis "CLIP-TULIS", platform.tr_platform_clipboard_tulis("halo clipboard windows")
    nulis "CLIP=" + platform.tr_platform_clipboard_waca()
    {hittest_call}
iki wates = 10000
yen mode == "smoke":
    wates = 500
iki rampung = salah
nalika ora rampung:
    iki (kode, x, y, tombol, kunci, pangowah, teks) = platform.tr_platform_tunggu(wates)
    nulis "KEJADIAN", kode, x, y, tombol, kunci, pangowah, teks
    yen kode == 9:
        iki _tampil_maneh = platform.tr_platform_tampil(&piksel, 320, 240, 0, 0, 0, 0)
    yen kode == 0 utawa kode == 12:
        rampung = bener
nulis "TUTUP", platform.tr_platform_tutup()
nulis "RAMPUNG"
'''


# Regresi maximize Windows: WM_NCHITTEST (132) di caption,
# tombol maximize, dan bingkai kiri tidak boleh menjawab
# HTCLIENT (1) seperti kelas STATIC+SS_NOTIFY dulu; klien
# harus tetap HTCLIENT. Hanya disisipkan ke sumber Windows
# karena memakai FFI user32.dll langsung.
HITTEST_DEF = r'''
njero dinamis "user32.dll":
    fungsi uji_c_GetForegroundWindow() -> penunjuk simbol "GetForegroundWindow"
    fungsi uji_c_GetWindowRect(hwnd: penunjuk, rect: &owah utuh) -> utuh32 simbol "GetWindowRect"
    fungsi uji_c_SendMessageW(hwnd: penunjuk, pesen: utuh32, wparam: utuh, lparam: utuh) -> utuh simbol "SendMessageW"

fungsi uji_i32_ngisor(kata: utuh) -> utuh:
    iki v = kata % 4294967296
    yen v < 0:
        v = v + 4294967296
    yen v >= 2147483648:
        mbalekake v - 4294967296
    mbalekake v

fungsi uji_i32_ndhuwur(kata: utuh) -> utuh:
    iki ngisor = kata % 4294967296
    yen ngisor < 0:
        ngisor = ngisor + 4294967296
    iki v = (kata - ngisor) / 4294967296
    yen v < 0:
        v = v + 4294967296
    yen v >= 2147483648:
        mbalekake v - 4294967296
    mbalekake v

fungsi uji_hittest() -> kosong:
    bebaya:
        iki hwnd = uji_c_GetForegroundWindow()
        yen ora penunjuk_ana(hwnd):
            nulis "HITTEST ora-ketemu"
            mbalekake
        iki rect: dhaptar<utuh> = [0, 0]
        iki _sah = uji_c_GetWindowRect(hwnd, &owah rect[0])
        iki kiwa = uji_i32_ngisor(rect[0])
        iki ndhuwur = uji_i32_ndhuwur(rect[0])
        iki tengen = uji_i32_ngisor(rect[1])
        iki ngisor = uji_i32_ndhuwur(rect[1])
        iki tengah_x = (kiwa + tengen) / 2
        iki tengah_y = (ndhuwur + ngisor) / 2
        iki caption = uji_c_SendMessageW(hwnd, 132, 0, tengah_x + (ndhuwur + 10) * 65536)
        iki maxbtn = uji_c_SendMessageW(hwnd, 132, 0, tengen - 67 + (ndhuwur + 10) * 65536)
        iki border = uji_c_SendMessageW(hwnd, 132, 0, kiwa + 2 + tengah_y * 65536)
        iki klien = uji_c_SendMessageW(hwnd, 132, 0, tengah_x + tengah_y * 65536)
        nulis "HITTEST", caption, maxbtn, border, klien
'''


def gawe_sumber(wadhah, berkas_platform):
    dalan = os.path.relpath(OYOD / "pustaka" / "trapan" / berkas_platform, wadhah)
    sumber = wadhah / "uji_platform.jowo"
    isi = SUMBER_UJI.replace("{dalan_platform}", dalan)
    if berkas_platform == "platform_windows.jowo":
        isi = isi.replace("{hittest_def}", HITTEST_DEF)
        isi = isi.replace("{hittest_call}", "uji_hittest()")
    else:
        isi = isi.replace("{hittest_def}", "")
        isi = isi.replace("{hittest_call}", "")
    sumber.write_text(isi)
    return sumber


def lakokake(prentah, cwd, env=None, wektu=60):
    return subprocess.run(prentah, cwd=cwd, env=env,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=wektu)


class KlienX11:
    """Klien X11 minimal: setup+cookie, atom, pohon jendela,
    GetImage, SendEvent, ConfigureWindow, selection."""

    def __init__(self, nomer, cookie):
        self.soket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.soket.settimeout(10)
        self.soket.connect(f"/tmp/.X11-unix/X{nomer}")
        jeneng = b"MIT-MAGIC-COOKIE-1"
        panjaluk = struct.pack("<BBHHHHH", 0x6C, 0, 11, 0,
                               len(jeneng), len(cookie), 0)
        panjaluk += jeneng + b"\0" * (-len(jeneng) % 4)
        panjaluk += cookie + b"\0" * (-len(cookie) % 4)
        self.soket.sendall(panjaluk)
        sirah = self._waca_pasti(8)
        if sirah[0] != 1:
            raise RuntimeError(f"setup X11 ditolak: {sirah!r}")
        dawa = struct.unpack_from("<H", sirah, 6)[0] * 4
        isi = self._waca_pasti(dawa)
        paket = sirah + isi
        self.rid_dhasar = struct.unpack_from("<I", paket, 12)[0]
        self.rid_sabanjure = 1
        self.tombol_sithik = paket[34]
        self.tombol_akeh = paket[35]
        cacah_format = paket[29]
        geser = 40 + (struct.unpack_from("<H", paket, 24)[0] + 3) // 4 * 4
        geser += cacah_format * 8
        self.oyod = struct.unpack_from("<I", paket, geser)[0]
        self.visual_oyod = struct.unpack_from("<I", paket, geser + 32)[0]
        self.jero_oyod = paket[geser + 38]
        self.urutan = 0
        self.penyangga = b""
        self.kedadeyan = []

    def _waca_pasti(self, cacah):
        data = b""
        while len(data) < cacah:
            potongan = self.soket.recv(cacah - len(data))
            if not potongan:
                raise RuntimeError("sambungan X11 pedhot")
            data += potongan
        return data

    def _kirim(self, data):
        self.urutan += 1
        self.soket.sendall(data)
        return self.urutan

    def _waca_paket(self):
        while len(self.penyangga) < 32:
            self.penyangga += self.soket.recv(65536)
        jinis = self.penyangga[0]
        gunggung = 32
        if jinis == 1:
            gunggung += struct.unpack_from("<I", self.penyangga, 4)[0] * 4
        while len(self.penyangga) < gunggung:
            self.penyangga += self.soket.recv(65536)
        paket, self.penyangga = self.penyangga[:gunggung], self.penyangga[gunggung:]
        return paket

    def _wangsulan(self, urutan):
        while True:
            paket = self._waca_paket()
            if paket[0] == 1 and struct.unpack_from("<H", paket, 2)[0] == urutan % 65536:
                return paket
            if paket[0] == 0:
                raise RuntimeError(f"galat X11 kode {paket[1]} urutan "
                                   f"{struct.unpack_from('<H', paket, 2)[0]}")
            # Kejadian kanggo klien iki disimpen kanggo sing
            # mbutuhake (SelectionRequest/Notify).
            self.kedadeyan.append(paket)

    def atom(self, jeneng, mung_ana=0):
        data = jeneng.encode()
        panjaluk = struct.pack("<BBHHH", 16, mung_ana, 0, len(data), 0)
        panjaluk += data + b"\0" * (-len(data) % 4)
        panjaluk = panjaluk[:2] + struct.pack("<H", len(panjaluk) // 4) + panjaluk[4:]
        wangsulan = self._wangsulan(self._kirim(panjaluk))
        return struct.unpack_from("<I", wangsulan, 8)[0]

    def id_anyar(self):
        asil = self.rid_dhasar + self.rid_sabanjure
        self.rid_sabanjure += 1
        return asil

    def gawe_jendela(self):
        jendela = self.id_anyar()
        panjaluk = struct.pack("<BBHIIhhHHHHI", 1, self.jero_oyod, 8,
                               jendela, self.oyod, 0, 0, 10, 10, 0, 1,
                               self.visual_oyod)
        panjaluk += struct.pack("<I", 0)
        self._kirim(panjaluk)
        return jendela

    def golek_jendela(self, judhul):
        panjaluk = struct.pack("<BBHI", 15, 0, 2, self.oyod)
        wangsulan = self._wangsulan(self._kirim(panjaluk))
        cacah = struct.unpack_from("<H", wangsulan, 16)[0]
        anak = struct.unpack_from(f"<{cacah}I", wangsulan, 32)
        for jendela in anak:
            if self.properti_teks(jendela, 39) == judhul:
                return jendela
        return 0

    def properti_teks(self, jendela, properti):
        panjaluk = struct.pack("<BBHIIIII", 20, 0, 6, jendela, properti,
                               0, 0, 1024)
        wangsulan = self._wangsulan(self._kirim(panjaluk))
        if wangsulan[1] != 8:
            return ""
        cacah = struct.unpack_from("<I", wangsulan, 16)[0]
        return wangsulan[32:32 + cacah].decode("utf-8", "replace")

    def gambar(self, jendela, jembar, dhuwur):
        panjaluk = struct.pack("<BBHIhhHHI", 73, 2, 5, jendela, 0, 0,
                               jembar, dhuwur, 0xFFFFFFFF)
        wangsulan = self._wangsulan(self._kirim(panjaluk))
        return wangsulan[1], wangsulan[32:]

    def kirim_kedadeyan(self, jendela, topeng, kedadeyan):
        assert len(kedadeyan) == 32
        panjaluk = struct.pack("<BBHII", 25, 0, 11, jendela, topeng)
        self._kirim(panjaluk + kedadeyan)

    def kedadeyan_mouse(self, jinis, rincian, jendela, x, y, state=0):
        return struct.pack("<BBHIIIIhhhhHB", jinis, rincian, 0, 0,
                           self.oyod, jendela, 0, x, y, x, y, state, 1) + b"\0"

    def kedadeyan_tombol(self, jendela, kode_tombol, state=0):
        return self.kedadeyan_mouse(2, kode_tombol, jendela, 10, 10, state)

    def kode_tombol_keysym(self, keysym):
        cacah = self.tombol_akeh - self.tombol_sithik + 1
        panjaluk = struct.pack("<BBHBBBB", 101, self.tombol_sithik, 2,
                               cacah, 0, 0, 0)
        wangsulan = self._wangsulan(self._kirim(panjaluk))
        saben = wangsulan[1]
        if len(wangsulan) < 36:
            return 0
        for i in range(cacah):
            for tingkat in range(saben):
                ks = struct.unpack_from("<I", wangsulan,
                                        32 + (i * saben + tingkat) * 4)[0]
                if ks == keysym:
                    return self.tombol_sithik + i
        return 0

    def owahi_ukuran(self, jendela, jembar, dhuwur):
        panjaluk = struct.pack("<BBHIH", 12, 0, 5, jendela, 0x0C)
        panjaluk += b"\0\0" + struct.pack("<II", jembar, dhuwur)
        self._kirim(panjaluk)

    def tutup_jendela(self, jendela, atom_protokol, atom_tutup):
        kedadeyan = struct.pack("<BBHII", 33, 32, 0, jendela, atom_protokol)
        kedadeyan += struct.pack("<I", atom_tutup) + b"\0" * 16
        self.kirim_kedadeyan(jendela, 0, kedadeyan)

    def waca_clipboard(self, jendela, atom_clipboard, atom_utf8, atom_properti):
        panjaluk = struct.pack("<BBHIIIII", 24, 0, 6, jendela,
                               atom_clipboard, atom_utf8, atom_properti, 0)
        self._kirim(panjaluk)
        tenggat = time.time() + 5
        while time.time() < tenggat:
            paket = self._waca_paket()
            if paket[0] % 128 == 31:
                properti = struct.unpack_from("<I", paket, 20)[0]
                if properti == 0:
                    return ""
                return self.properti_teks(jendela, properti)
            self.kedadeyan.append(paket)
        return ""

    def duweni_clipboard(self, jendela, atom_clipboard):
        panjaluk = struct.pack("<BBHIII", 22, 0, 4, jendela,
                               atom_clipboard, 0)
        self._kirim(panjaluk)
        # Sinkron: GetSelectionOwner mesthekake server wis
        # ndhaftar kepemilikan sadurunge program Jowo njaluk.
        panjaluk = struct.pack("<BBHI", 23, 0, 2, atom_clipboard)
        wangsulan = self._wangsulan(self._kirim(panjaluk))
        pamilik = struct.unpack_from("<I", wangsulan, 8)[0]
        assert pamilik == jendela, (pamilik, jendela)

    def wangsuli_pilihan(self, teks, atom_utf8):
        """Tunggu SelectionRequest lalu wangsuli nganggo teks."""
        tenggat = time.time() + 10
        while time.time() < tenggat:
            paket = None
            for i, calon in enumerate(self.kedadeyan):
                if calon[0] % 128 == 30:
                    paket = self.kedadeyan.pop(i)
                    break
            if paket is None:
                self.soket.settimeout(max(0.1, tenggat - time.time()))
                try:
                    paket = self._waca_paket()
                except (socket.timeout, TimeoutError):
                    return False
                if paket[0] % 128 != 30:
                    self.kedadeyan.append(paket)
                    continue
            wektu, _pamilik, sing_njaluk, pilihan, sasaran, properti = \
                struct.unpack_from("<IIIIII", paket, 4)
            if properti == 0:
                properti = sasaran
            data = teks.encode()
            panjaluk = struct.pack("<BBHIIIBBBB I".replace(" ", ""), 18, 0, 0,
                                   sing_njaluk, properti, atom_utf8,
                                   8, 0, 0, 0, len(data))
            panjaluk += data + b"\0" * (-len(data) % 4)
            panjaluk = panjaluk[:2] + struct.pack("<H", len(panjaluk) // 4) + panjaluk[4:]
            self._kirim(panjaluk)
            kedadeyan = struct.pack("<BBHIIIII", 31, 0, 0, wektu,
                                    sing_njaluk, pilihan, sasaran, properti)
            kedadeyan += b"\0" * 8
            self.kirim_kedadeyan(sing_njaluk, 0, kedadeyan)
            return True
        return False


def waca_baris(proses, tenggat_detik=15):
    """Waca baris stdout proses nganti tenggat; bali dhaptar."""
    baris = []
    tenggat = time.time() + tenggat_detik
    penyangga = b""
    while time.time() < tenggat:
        siap, _, _ = select.select([proses.stdout], [], [], 0.2)
        if siap:
            potongan = os.read(proses.stdout.fileno(), 1)
            if not potongan:
                break
            penyangga += potongan
            while b"\n" in penyangga:
                siji, penyangga = penyangga.split(b"\n", 1)
                baris.append(siji.decode("utf-8", "replace"))
            if any(b.startswith("SIAP") for b in baris):
                return baris
        if proses.poll() is not None:
            sisa = proses.stdout.read()
            if sisa:
                baris += sisa.decode("utf-8", "replace").splitlines()
            break
    return baris


def rampungake(proses, wektu=15):
    try:
        metu, galat = proses.communicate(timeout=wektu)
    except subprocess.TimeoutExpired:
        proses.kill()
        metu, galat = proses.communicate()
        return metu.decode("utf-8", "replace"), galat.decode("utf-8", "replace"), -1
    return (metu.decode("utf-8", "replace"),
            galat.decode("utf-8", "replace"), proses.returncode)


def uji_linux(wadhah):
    sumber = gawe_sumber(wadhah, "platform_linux.jowo")
    asil = lakokake([str(JOWO), "hansip", str(sumber)], wadhah)
    cathet("linux-hansip", asil.returncode == 0, asil.stderr)
    binari = wadhah / "uji_platform"
    asil = lakokake([str(JOWO), str(sumber), "-o", str(binari)], wadhah)
    cathet("linux-kompile", asil.returncode == 0 and binari.exists(),
           asil.stderr)
    if asil.returncode != 0:
        return
    if not shutil.which("Xvfb"):
        print("LEWATI linux-xvfb: Xvfb ora ana ing PATH")
        return
    # Golek nomer tampilan bebas lan gawe cookie auth.
    nomer = None
    for calon in range(90, 130):
        if not Path(f"/tmp/.X11-unix/X{calon}").exists() and \
                not Path(f"/tmp/.X{calon}-lock").exists():
            nomer = calon
            break
    cookie = os.urandom(16)
    berkas_auth = wadhah / "Xauthority"
    inang = socket.gethostname().encode()
    cathetan = struct.pack(">H", 256) + struct.pack(">H", len(inang)) + inang
    cathetan += struct.pack(">H", len(str(nomer))) + str(nomer).encode()
    jeneng_auth = b"MIT-MAGIC-COOKIE-1"
    cathetan += struct.pack(">H", len(jeneng_auth)) + jeneng_auth
    cathetan += struct.pack(">H", len(cookie)) + cookie
    berkas_auth.write_bytes(cathetan)
    xvfb = subprocess.Popen(
        ["Xvfb", f":{nomer}", "-screen", "0", "1024x768x24",
         "-auth", str(berkas_auth)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            if Path(f"/tmp/.X11-unix/X{nomer}").exists():
                break
            time.sleep(0.1)
        env = dict(os.environ, DISPLAY=f":{nomer}",
                   XAUTHORITY=str(berkas_auth))
        # Tanpa cookie sing bener kudu gagal cetha.
        env_ala = dict(env, XAUTHORITY=str(wadhah / "ora-ana"))
        asil_ala = lakokake([str(binari), "jendela"], wadhah,
                            env=env_ala, wektu=15)
        cathet("linux-auth-ditolak-tanpa-cookie",
               asil_ala.returncode == 1 and b"GAGAL BUKA" in asil_ala.stderr,
               asil_ala.stdout + asil_ala.stderr)
        klien = KlienX11(nomer, cookie)
        klien.kedadeyan = []
        atom_protokol = klien.atom("WM_PROTOCOLS")
        atom_tutup = klien.atom("WM_DELETE_WINDOW")
        atom_clipboard = klien.atom("CLIPBOARD")
        atom_utf8 = klien.atom("UTF8_STRING")
        atom_properti = klien.atom("JOWO_CLIPBOARD")

        proses = subprocess.Popen([str(binari), "jendela"], cwd=wadhah,
                                  env=env, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE)
        baris = waca_baris(proses)
        cathet("linux-jendela-kabukak",
               any(b.startswith("SIAP 320 240 true") for b in baris), baris)
        jendela = 0
        for _ in range(50):
            jendela = klien.golek_jendela("Uji Platform Raster")
            if jendela:
                break
            time.sleep(0.1)
        cathet("linux-jendela-ketemu-judhul", jendela != 0)
        if jendela:
            jero, piksel = klien.gambar(jendela, 320, 240)
            def werna(x, y):
                geser = (y * 320 + x) * 4
                return tuple(piksel[geser:geser + 3])
            cathet("linux-putimage-piksel",
                   jero in (24, 32) and werna(80, 60) == (255, 255, 255)
                   and werna(240, 60) == (0, 255, 0)
                   and werna(80, 180) == (255, 0, 0)
                   and werna(240, 180) == (255, 255, 255),
                   (jero, werna(80, 60), werna(240, 60),
                    werna(80, 180), werna(240, 180)))
            ppm = wadhah / "platform-linux.ppm"
            with open(ppm, "wb") as berkas:
                berkas.write(b"P6\n320 240\n255\n")
                for i in range(0, 320 * 240 * 4, 4):
                    berkas.write(bytes([piksel[i + 2], piksel[i + 1],
                                        piksel[i]]))
            print(f"tangkapan layar PPM: {ppm}")
            # Kejadian sintetis: mouse, roda, tombol, teks.
            klien.kirim_kedadeyan(jendela, 4, klien.kedadeyan_mouse(
                4, 1, jendela, 10, 20))
            klien.kirim_kedadeyan(jendela, 8, klien.kedadeyan_mouse(
                5, 1, jendela, 10, 20))
            klien.kirim_kedadeyan(jendela, 64, klien.kedadeyan_mouse(
                6, 0, jendela, 30, 40))
            klien.kirim_kedadeyan(jendela, 4, klien.kedadeyan_mouse(
                4, 4, jendela, 30, 40))
            kode_a = klien.kode_tombol_keysym(97)
            if kode_a == 0:
                # Xvfb tanpa data xkb: peta inti kosong, platform
                # nganggo tabel cadangan evdev (a = kode 38).
                kode_a = 38
                print("cathetan: peta papan ketik server kosong, "
                      "nguji tabel cadangan evdev")
            cathet("linux-kode-tombol-a-ketemu", kode_a != 0)
            klien.kirim_kedadeyan(jendela, 1,
                                  klien.kedadeyan_tombol(jendela, kode_a))
            klien.kirim_kedadeyan(jendela, 1,
                                  klien.kedadeyan_tombol(jendela, kode_a, 1))
            klien.owahi_ukuran(jendela, 400, 300)
            time.sleep(0.5)
            klien.tutup_jendela(jendela, atom_protokol, atom_tutup)
        metu, galat, kode_metu = rampungake(proses)
        kabeh = "\n".join(baris) + "\n" + metu
        print(kabeh)
        cathet("linux-kejadian-mouse-tekan",
               "KEJADIAN 2 10 20 1" in kabeh, kabeh)
        cathet("linux-kejadian-mouse-cul", "KEJADIAN 3 10 20 1" in kabeh)
        cathet("linux-kejadian-mouse-gerak", "KEJADIAN 1 30 40" in kabeh)
        cathet("linux-kejadian-gulung", "KEJADIAN 4 30 40 1 0" in kabeh)
        cathet("linux-kejadian-teks-a",
               "KEJADIAN 7 0 0 0 97 0 a" in kabeh, kabeh)
        cathet("linux-kejadian-teks-A-shift",
               "KEJADIAN 7 0 0 0 65 1 A" in kabeh, kabeh)
        cathet("linux-kejadian-owah-ukuran",
               "KEJADIAN 8 400 300" in kabeh, kabeh)
        cathet("linux-kejadian-tutup", "KEJADIAN 12" in kabeh)
        cathet("linux-rampung-resik",
               kode_metu == 0 and "RAMPUNG" in kabeh, (kode_metu, galat))

        # Clipboard: Jowo pamilik, Python maca.
        proses = subprocess.Popen([str(binari), "clip-tulis"], cwd=wadhah,
                                  env=env, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE)
        baris = waca_baris(proses)
        jendela = 0
        for _ in range(50):
            jendela = klien.golek_jendela("Uji Platform Raster")
            if jendela:
                break
            time.sleep(0.1)
        jendela_python = klien.gawe_jendela()
        teks = klien.waca_clipboard(jendela_python, atom_clipboard,
                                     atom_utf8, atom_properti)
        cathet("linux-clipboard-jowo-menyang-python",
               teks == "halo clipboard raster", teks)
        if jendela:
            klien.tutup_jendela(jendela, atom_protokol, atom_tutup)
        metu, galat, kode_metu = rampungake(proses)
        cathet("linux-clip-tulis-rampung", kode_metu == 0,
               (kode_metu, metu, galat))

        # Clipboard: Python pamilik, Jowo maca.
        klien.duweni_clipboard(jendela_python, atom_clipboard)
        proses = subprocess.Popen([str(binari), "clip-waca"], cwd=wadhah,
                                  env=env, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE)
        wangsuli = klien.wangsuli_pilihan("saka python", atom_utf8)
        metu, galat, kode_metu = rampungake(proses)
        cathet("linux-clipboard-python-menyang-jowo",
               wangsuli and "CLIP=saka python" in metu,
               (wangsuli, metu, galat))
    finally:
        xvfb.terminate()
        try:
            xvfb.wait(timeout=5)
        except subprocess.TimeoutExpired:
            xvfb.kill()


def uji_windows(wadhah):
    sumber = gawe_sumber(wadhah, "platform_windows.jowo")
    exe = wadhah / "uji_platform.exe"
    asil = lakokake([str(JOWO), "--target", "x86_64-pc-windows-gnu",
                     str(sumber), "-o", str(exe)], wadhah)
    cathet("windows-kompile-pe", asil.returncode == 0 and exe.exists(),
           asil.stderr)
    if asil.returncode != 0:
        return
    isi = exe.read_bytes()
    cathet("windows-pe32plus-impor",
           isi[:2] == b"MZ" and b"user32.dll" in isi
           and b"gdi32.dll" in isi and b"SetDIBitsToDevice" in isi
           and b"CreateWindowExW" in isi)
    # Regresi maximize/fullscreen: kelas jendela utama harus
    # BUTTON+BS_OWNERDRAW dengan WS_OVERLAPPEDWINDOW
    # (WS_THICKFRAME|WS_MAXIMIZEBOX), bukan STATIC+SS_NOTIFY
    # yang menjawab HTCLIENT untuk caption/tombol
    # maximize/bingkai. Gaya 282001419 = 0x10CF000B:
    # WS_VISIBLE|WS_CAPTION|WS_SYSMENU|WS_THICKFRAME|
    # WS_MINIMIZEBOX|WS_MAXIMIZEBOX|BS_OWNERDRAW.
    sumber_platform = (OYOD / "pustaka" / "trapan"
                       / "platform_windows.jowo").read_text()
    gaya = 282001419
    cathet("windows-kelas-button-gaya-maximize",
           'iki kelas_teks = "BUTTON"' in sumber_platform
           and f"iki gaya = {gaya}" in sumber_platform
           and gaya & 0x00040000 and gaya & 0x00010000
           and gaya & 0x00C00000 and gaya & 0x00080000
           and gaya & 0x0F == 0x0B and not gaya & 0x100
           and b"BUTTON" in isi,
           "kelas/gaya jendela utama berubah; periksa hit-test "
           "caption/maximize/bingkai sebelum mengubahnya")
    wine = shutil.which("wine") or shutil.which("wine64") \
        or ("/usr/lib/wine/wine64"
            if Path("/usr/lib/wine/wine64").exists() else None)
    if not wine:
        print("LEWATI windows-wine: wine/wine64 ora ana")
        return
    if not shutil.which("Xvfb"):
        print("LEWATI windows-wine: Xvfb ora ana kanggo layar Wine")
        return
    nomer = None
    for calon in range(90, 130):
        if not Path(f"/tmp/.X11-unix/X{calon}").exists() and \
                not Path(f"/tmp/.X{calon}-lock").exists():
            nomer = calon
            break
    xvfb = subprocess.Popen(
        ["Xvfb", f":{nomer}", "-screen", "0", "1024x768x24"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            if Path(f"/tmp/.X11-unix/X{nomer}").exists():
                break
            time.sleep(0.1)
        PREFIX_WINE.mkdir(parents=True, exist_ok=True)
        env = dict(os.environ, DISPLAY=f":{nomer}",
                   WINEPREFIX=str(PREFIX_WINE), WINEDEBUG="-all")
        asil = lakokake([wine, str(exe), "smoke"], wadhah, env=env, wektu=90)
        metu = asil.stdout.decode("utf-8", "replace")
        print(metu)
        cathet("windows-wine-smoke",
               asil.returncode == 0 and "SIAP 320 240 true" in metu
               and "CLIP-TULIS true" in metu
               and "CLIP=halo clipboard windows" in metu
               and "RAMPUNG" in metu,
               (asil.returncode, metu, asil.stderr[:500]))
        # HTCLIENT=1 hanya untuk area klien; caption harus
        # HTCAPTION=2 dan titik tombol maximize/bingkai tidak
        # boleh HTCLIENT, kalau tidak maximize/seret mati.
        baris_hit = [b for b in metu.splitlines()
                     if b.startswith("HITTEST ")]
        hit = []
        if baris_hit:
            try:
                hit = [int(v) for v in baris_hit[0].split()[1:5]]
            except ValueError:
                hit = []
        cathet("windows-wine-hittest-maximize",
               len(hit) == 4 and hit[0] == 2 and hit[1] != 1
               and hit[2] != 1 and hit[3] == 1,
               baris_hit)
    finally:
        xvfb.terminate()
        try:
            xvfb.wait(timeout=5)
        except subprocess.TimeoutExpired:
            xvfb.kill()


def main():
    if not Path(JOWO).exists():
        print(f"GAGAL binari jowo ora ketemu: {JOWO}")
        return 1
    with tempfile.TemporaryDirectory(prefix="platform-raster-") as sementara:
        wadhah = Path(sementara)
        uji_linux(wadhah)
        uji_windows(wadhah)
    print(f"\n{lulus} lulus, {len(gagal)} gagal"
          + (f": {', '.join(gagal)}" if gagal else ""))
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
