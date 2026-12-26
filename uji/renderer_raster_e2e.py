#!/usr/bin/env python3
"""Uji ujung-ke-ujung renderer raster Jowo (v0.35).

Memakai kompiler seed, mengompile contoh Absensi Raster untuk Linux,
menjalankannya di Xvfb, memberi input sintetis lewat klien X11
Python murni (soket Unix + SendEvent, pola yang sama dengan
uji/platform_raster_e2e.py; tanpa xdotool), mengambil tangkapan
layar dengan ffmpeg x11grab, dan membuktikan berkas JSON data
contoh benar serta tangkapan layar berubah sesudah Simpen. Juga
menguji kontrol formulir lain
(checkbox/radio/select/textarea/password/gambar), kasus negatif
fail-closed (script tidak dijalankan, perintah tak terdaftar
ditolak, aset traversal/symlink/URL jauh ditolak), API trapan
lama tetap kompile, dan cross-compile Windows contoh (impor
user32/gdi32, tanpa WebView2Loader; hasil dicatat persis).

Jalankan: python3 uji/renderer_raster_e2e.py
Lingkungan opsional: JOWO_SEED=jalur binari jowo seed.
Hasil tangkapan layar dan artefak ditinggal di /tmp/jowo-raster-e2e.
"""

import hashlib
import json
import os
import shutil
import signal
import socket
import struct
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SEED = Path(os.environ.get(
    "JOWO_SEED",
    str(Path.home() / "workspace/jowo-release-work-0.34.0/binari/jowo")))
KERJA = Path("/tmp/jowo-raster-e2e")
PUSTAKA = REPO / "pustaka"

hasil = []          # (jeneng, kahanan, katrangan); kahanan: LULUS/GAGAL/DIKETAHUI
proses_anak = []    # proses latar yang harus dibersihkan


def catat(jeneng, lulus, katrangan=""):
    kahanan = "LULUS" if lulus else "GAGAL"
    hasil.append((jeneng, kahanan, katrangan))
    print(f"[{kahanan}] {jeneng}" + (f" -- {katrangan}" if katrangan else ""),
          flush=True)
    return lulus


def catat_diketahui(jeneng, katrangan):
    hasil.append((jeneng, "DIKETAHUI", katrangan))
    print(f"[DIKETAHUI] {jeneng} -- {katrangan}", flush=True)


def lingkungan(dasar=None):
    env = dict(os.environ if dasar is None else dasar)
    env["JOWO_PUSTAKA"] = str(PUSTAKA)
    return env


def lakokake(perintah, env=None, wates=120, cwd=None):
    """Jalankan perintah, kembalikan (kode, stdout, stderr)."""
    try:
        p = subprocess.run(perintah, env=env, cwd=cwd, timeout=wates,
                           capture_output=True, text=True)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        return -9, e.stdout or "", (e.stderr or "") + " [timeout]"


def ngenteni(kondisi, wates=15.0, jeda=0.15):
    pungkasan = time.time() + wates
    while time.time() < pungkasan:
        if kondisi():
            return True
        time.sleep(jeda)
    return kondisi()


# ---------------------------------------------------------------- X11
# Klien X11 Python murni: setup tanpa auth (Xvfb uji ini tidak
# memakai -auth), QueryTree + WM_NAME untuk mencari jendela,
# GetGeometry, GetKeyboardMapping, SendEvent untuk kejadian
# sintetis mouse/roda/tombol, ConfigureWindow untuk resize, dan
# ClientMessage WM_DELETE_WINDOW untuk menutup. Polanya mengikuti
# KlienX11 di uji/platform_raster_e2e.py. Kejadian sintetis diberi
# bit send_event oleh server; platform_linux.jowo mengurai jenis
# kejadian dengan % 128, jadi bit itu tidak mengganggu.

# Topeng kejadian X11 untuk SendEvent (harus termasuk yang dipilih
# jendela aplikasi; platform memilih mask 0x62807f).
TOPENG_TOMBOL_TEKAN = 1
TOPENG_TOMBOL_CUL = 2
TOPENG_MOUSE_TEKAN = 4
TOPENG_MOUSE_CUL = 8
TOPENG_MOUSE_GERAK = 64

# Bit state kejadian X11.
STATE_SHIFT = 1
STATE_CTRL = 4
STATE_TOMBOL1 = 256

# Keysym tombol khusus yang dipakai uji ini.
KEYSYM = {
    "Tab": 65289,
    "Return": 65293,
    "space": 32,
    "Down": 65364,
    "Up": 65362,
    "Escape": 65307,
    "BackSpace": 65288,
}

# Tabel keysym cadangan evdev+8 (pc105), sama dengan tabel cadangan
# _trp_keysym_gawan di pustaka/trapan/platform_linux.jowo: indeks 0
# = kode tombol 9 (Escape) sampai 135 (Menu). Dipakai bila peta
# papan ketik server kosong, supaya kode tombol yang dikirim uji
# ini tetap ditafsirkan platform dengan keysym yang sama.
KEYSYM_CADANGAN = [
    65307, 49, 50, 51, 52, 53, 54, 55, 56, 57, 48, 45, 61, 65288,
    65289, 113, 119, 101, 114, 116, 121, 117, 105, 111, 112, 91, 93,
    65293, 65507, 97, 115, 100, 102, 103, 104, 106, 107, 108, 59, 39,
    96, 65505, 92, 122, 120, 99, 118, 98, 110, 109, 44, 46, 47, 65506,
    65450, 65513, 32, 65509, 65470, 65471, 65472, 65473, 65474, 65475,
    65476, 65477, 65478, 65479, 65407, 65300, 65463, 65464, 65465,
    65453, 65460, 65461, 65462, 65451, 65457, 65458, 65459, 65456,
    65454, 0, 0, 0, 65480, 65481, 0, 0, 0, 0, 0, 0, 0, 65421, 65508,
    65455, 65377, 65514, 0, 65360, 65362, 65365, 65361, 65363, 65367,
    65364, 65366, 65379, 65535, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
    0, 65515, 65516, 65383,
]

# Keysym tingkat Shift untuk tanda baca pada tabel cadangan,
# sama dengan cabang tingkat > 0 di _trp_keysym_gawan.
KEYSYM_SHIFT_CADANGAN = {
    49: 33, 50: 64, 51: 35, 52: 36, 53: 37, 54: 94, 55: 38, 56: 42,
    57: 40, 48: 41, 45: 95, 61: 43, 91: 123, 93: 125, 59: 58, 39: 34,
    96: 126, 92: 124, 44: 60, 46: 62, 47: 63,
}


class KlienX11:
    """Klien X11 minimal untuk mengemudikan jendela aplikasi uji."""

    def __init__(self, nomer):
        self.soket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.soket.settimeout(10)
        self.soket.connect(f"/tmp/.X11-unix/X{nomer}")
        # Setup tanpa auth: Xvfb uji ini dijalankan tanpa -auth.
        self.soket.sendall(struct.pack("<BBHHHHH", 0x6C, 0, 11, 0, 0, 0, 0))
        sirah = self._waca_pasti(8)
        if sirah[0] != 1:
            raise RuntimeError(f"setup X11 ditolak: {sirah!r}")
        isi = self._waca_pasti(struct.unpack_from("<H", sirah, 6)[0] * 4)
        paket = sirah + isi
        self.tombol_sithik = paket[34]
        self.tombol_akeh = paket[35]
        cacah_format = paket[29]
        geser = 40 + (struct.unpack_from("<H", paket, 24)[0] + 3) // 4 * 4
        geser += cacah_format * 8
        self.oyod = struct.unpack_from("<I", paket, geser)[0]
        self.urutan = 0
        self.penyangga = b""
        self.geometri_simpan = {}
        # keysym -> (kode tombol, state tambahan, mis. Shift)
        self.peta_tombol = {}
        self._muat_peta_tombol()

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
        paket, self.penyangga = (self.penyangga[:gunggung],
                                 self.penyangga[gunggung:])
        return paket

    def _wangsulan(self, urutan):
        while True:
            paket = self._waca_paket()
            if paket[0] == 1 and \
                    struct.unpack_from("<H", paket, 2)[0] == urutan % 65536:
                return paket
            if paket[0] == 0:
                raise RuntimeError(
                    f"galat X11 kode {paket[1]} urutan "
                    f"{struct.unpack_from('<H', paket, 2)[0]}")
            # Kejadian untuk klien ini tidak diharapkan (tidak memilih
            # topeng kejadian apa pun); abaikan saja.

    def _muat_peta_tombol(self):
        """Isi peta keysym -> (kode, state) dari GetKeyboardMapping.

        Tingkat 0 lebih dipilih daripada tingkat Shift. Bila peta
        server kosong, pakai tabel cadangan evdev yang sama dengan
        cadangan platform, supaya tafsir kedua sisi tetap cocok.
        """
        cacah = self.tombol_akeh - self.tombol_sithik + 1
        panjaluk = struct.pack("<BBHBBBB", 101, self.tombol_sithik, 2,
                               cacah, 0, 0, 0)
        wangsulan = self._wangsulan(self._kirim(panjaluk))
        saben = wangsulan[1]
        # Xvfb tanpa data xkb membalas keysym-per-kode 0 dan tanpa
        # muatan; itu keadaan kosong, bukan galat protokol.
        if saben == 0 or len(wangsulan) < 36:
            saben = 0
        for tingkat in (0, 1):
            if tingkat >= saben:
                break
            for i in range(cacah):
                ks = struct.unpack_from(
                    "<I", wangsulan, 32 + (i * saben + tingkat) * 4)[0]
                if ks and ks not in self.peta_tombol:
                    self.peta_tombol[ks] = (
                        self.tombol_sithik + i,
                        STATE_SHIFT if tingkat else 0)
        if not self.peta_tombol:
            print("cathetan: peta papan ketik server kosong, "
                  "memakai tabel cadangan evdev", flush=True)
            for i, ks in enumerate(KEYSYM_CADANGAN):
                if not ks:
                    continue
                kode = 9 + i
                self.peta_tombol.setdefault(ks, (kode, 0))
                if 97 <= ks <= 122:
                    self.peta_tombol.setdefault(ks - 32, (kode, STATE_SHIFT))
                elif ks in KEYSYM_SHIFT_CADANGAN:
                    self.peta_tombol.setdefault(
                        KEYSYM_SHIFT_CADANGAN[ks], (kode, STATE_SHIFT))

    def atom(self, jeneng):
        data = jeneng.encode()
        panjaluk = struct.pack("<BBHHH", 16, 0, 0, len(data), 0)
        panjaluk += data + b"\0" * (-len(data) % 4)
        panjaluk = (panjaluk[:2] + struct.pack("<H", len(panjaluk) // 4)
                    + panjaluk[4:])
        wangsulan = self._wangsulan(self._kirim(panjaluk))
        return struct.unpack_from("<I", wangsulan, 8)[0]

    def properti_teks(self, jendela, properti):
        panjaluk = struct.pack("<BBHIIIII", 20, 0, 6, jendela, properti,
                               0, 0, 1024)
        wangsulan = self._wangsulan(self._kirim(panjaluk))
        if wangsulan[1] != 8:
            return ""
        cacah = struct.unpack_from("<I", wangsulan, 16)[0]
        return wangsulan[32:32 + cacah].decode("utf-8", "replace")

    def golek_jendela(self, judhul):
        """Cari anak root yang WM_NAME-nya persis judhul; 0 bila tak ada."""
        panjaluk = struct.pack("<BBHI", 15, 0, 2, self.oyod)
        wangsulan = self._wangsulan(self._kirim(panjaluk))
        cacah = struct.unpack_from("<H", wangsulan, 16)[0]
        for jendela in struct.unpack_from(f"<{cacah}I", wangsulan, 32):
            if self.properti_teks(jendela, 39) == judhul:
                return jendela
        return 0

    def geometri(self, jendela):
        """(x, y, jembar, dhuwur) jendela relatif root, tersimpan."""
        if jendela not in self.geometri_simpan:
            panjaluk = struct.pack("<BBHI", 14, 0, 2, jendela)
            wangsulan = self._wangsulan(self._kirim(panjaluk))
            x, y, jembar, dhuwur = struct.unpack_from("<hhHH", wangsulan, 12)
            self.geometri_simpan[jendela] = (x, y, jembar, dhuwur)
        return self.geometri_simpan[jendela]

    def kirim_kedadeyan(self, jendela, topeng, kedadeyan):
        assert len(kedadeyan) == 32
        panjaluk = struct.pack("<BBHII", 25, 0, 11, jendela, topeng)
        self._kirim(panjaluk + kedadeyan)

    def _kedadeyan_pointer(self, jinis, rincian, jendela, x, y, state=0):
        # Medan event_x/event_y relatif jendela; root_x/root_y diisi
        # dari geometri supaya konsisten seperti kejadian sungguhan.
        gx, gy, _, _ = self.geometri(jendela)
        return struct.pack("<BBHIIIIhhhhHB", jinis, rincian, 0, 0,
                           self.oyod, jendela, 0, gx + x, gy + y, x, y,
                           state, 1) + b"\0"

    def gerak(self, jendela, x, y):
        self.kirim_kedadeyan(jendela, TOPENG_MOUSE_GERAK,
                             self._kedadeyan_pointer(6, 0, jendela, x, y))

    def klik(self, jendela, x, y, tombol=1):
        self.gerak(jendela, x, y)
        time.sleep(0.12)
        self.kirim_kedadeyan(
            jendela, TOPENG_MOUSE_TEKAN,
            self._kedadeyan_pointer(4, tombol, jendela, x, y))
        time.sleep(0.08)
        self.kirim_kedadeyan(
            jendela, TOPENG_MOUSE_CUL,
            self._kedadeyan_pointer(5, tombol, jendela, x, y,
                                    STATE_TOMBOL1))
        time.sleep(0.25)

    def gulung(self, jendela, x, y, mudhun=True, cacah=1):
        """Roda mouse: tombol 5 = gulung mudhun, 4 = munggah."""
        tombol = 5 if mudhun else 4
        self.gerak(jendela, x, y)
        for _ in range(cacah):
            self.kirim_kedadeyan(
                jendela, TOPENG_MOUSE_TEKAN,
                self._kedadeyan_pointer(4, tombol, jendela, x, y))
            self.kirim_kedadeyan(
                jendela, TOPENG_MOUSE_CUL,
                self._kedadeyan_pointer(5, tombol, jendela, x, y))
            time.sleep(0.08)
        time.sleep(0.4)

    def tombol_keysym(self, jendela, keysym, state=0):
        if keysym not in self.peta_tombol:
            raise RuntimeError(f"keysym {keysym} tidak ada di peta papan ketik")
        kode, state_peta = self.peta_tombol[keysym]
        state = state | state_peta
        for jinis, topeng in ((2, TOPENG_TOMBOL_TEKAN),
                              (3, TOPENG_TOMBOL_CUL)):
            self.kirim_kedadeyan(
                jendela, topeng,
                self._kedadeyan_pointer(jinis, kode, jendela, 10, 10, state))
            time.sleep(0.03)

    def ketik(self, jendela, teks):
        # Keysym aksara ASCII tercetak sama dengan kode ASCII-nya;
        # huruf besar/tanda baca Shift ditangani peta tombol.
        for aksara in teks:
            self.tombol_keysym(jendela, ord(aksara))
            time.sleep(0.02)
        time.sleep(0.2)

    def tombol(self, jendela, *jeneng):
        """Tombol bernama gaya xdotool lama: Tab, Return, space,
        Down, shift+Tab, ctrl+a/c/x/v."""
        for siji in jeneng:
            bagean = siji.split("+")
            state = 0
            for pangowah in bagean[:-1]:
                if pangowah == "shift":
                    state |= STATE_SHIFT
                elif pangowah == "ctrl":
                    state |= STATE_CTRL
                else:
                    raise RuntimeError(f"pengubah tombol tak dikenal: {siji}")
            kunci = bagean[-1]
            keysym = KEYSYM.get(kunci)
            if keysym is None and len(kunci) == 1:
                keysym = ord(kunci)
            if keysym is None:
                raise RuntimeError(f"nama tombol tak dikenal: {siji}")
            self.tombol_keysym(jendela, keysym, state)
            time.sleep(0.12)
        time.sleep(0.1)

    def owahi_ukuran(self, jendela, jembar, dhuwur):
        panjaluk = struct.pack("<BBHIH", 12, 0, 5, jendela, 0x0C)
        panjaluk += b"\0\0" + struct.pack("<II", jembar, dhuwur)
        self._kirim(panjaluk)
        self.geometri_simpan.pop(jendela, None)
        time.sleep(0.6)

    def tutup_jendela(self, jendela):
        atom_protokol = self.atom("WM_PROTOCOLS")
        atom_tutup = self.atom("WM_DELETE_WINDOW")
        kedadeyan = struct.pack("<BBHII", 33, 32, 0, jendela, atom_protokol)
        kedadeyan += struct.pack("<I", atom_tutup) + b"\0" * 16
        self.kirim_kedadeyan(jendela, 0, kedadeyan)


class Layar:
    """Xvfb khusus + klien X11 murni + tangkapan ffmpeg x11grab."""

    def __init__(self):
        self.display = None
        self.proses = None
        for nomer in range(99, 120):
            if not Path(f"/tmp/.X11-unix/X{nomer}").exists() and \
                    not Path(f"/tmp/.X{nomer}-lock").exists():
                self.display = f":{nomer}"
                self.nomer = nomer
                break
        if self.display is None:
            raise RuntimeError("tidak ada display X bebas")
        self.proses = subprocess.Popen(
            ["Xvfb", self.display, "-screen", "0", "1280x900x24"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        proses_anak.append(self.proses)
        if not ngenteni(lambda: Path(
                f"/tmp/.X11-unix/X{self.display[1:]}").exists(), 10):
            raise RuntimeError("Xvfb tidak siap")
        self.klien = KlienX11(self.nomer)

    def env(self, dasar=None):
        env = lingkungan(dasar)
        env["DISPLAY"] = self.display
        return env

    def golek_jendela(self, judhul, wates=20):
        ketemu = []

        def coba():
            jendela = self.klien.golek_jendela(judhul)
            if jendela:
                ketemu.append(jendela)
                return True
            return False

        if ngenteni(coba, wates):
            return ketemu[0]
        return None

    def klik(self, jendela, x, y):
        self.klien.klik(jendela, x, y)

    def ketik(self, jendela, teks):
        self.klien.ketik(jendela, teks)

    def tombol(self, jendela, *jeneng):
        self.klien.tombol(jendela, *jeneng)

    def gulung(self, jendela, x, y, mudhun=True, cacah=1):
        self.klien.gulung(jendela, x, y, mudhun, cacah)

    def owahi_ukuran(self, jendela, jembar, dhuwur):
        self.klien.owahi_ukuran(jendela, jembar, dhuwur)

    def geometri(self, jendela):
        return self.klien.geometri(jendela)

    def jepret(self, berkas):
        kode, _, _ = lakokake(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
             "-f", "x11grab", "-video_size", "1280x900",
             "-i", self.display, "-frames:v", "1", str(berkas)], wates=30)
        return kode == 0 and berkas.exists() and berkas.stat().st_size > 3000


def sidik_berkas(berkas):
    """Hash isi berkas untuk membuktikan tangkapan layar berubah."""
    if not berkas.exists():
        return ""
    return hashlib.sha256(berkas.read_bytes()).hexdigest()


def miwiti_aplikasi(layar, binari, env_tambahan, cwd):
    env = layar.env()
    env.update(env_tambahan)
    p = subprocess.Popen([str(binari)], env=env, cwd=str(cwd),
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         text=True)
    proses_anak.append(p)
    return p


def nutup_aplikasi(layar, proses, jendela, wates=12):
    if jendela:
        layar.klien.tutup_jendela(jendela)
    try:
        kode = proses.wait(timeout=wates)
        return kode
    except subprocess.TimeoutExpired:
        proses.kill()
        proses.wait(timeout=5)
        return None


# ---------------------------------------------------------------- utama

def hansip(berkas):
    return lakokake([str(SEED), "hansip", str(berkas)], env=lingkungan(),
                    wates=180)


def kompile(sumber, metu, target=None):
    # Sintaks seed: jowo [--target triple] <berkas.jowo> -o <metu>
    perintah = [str(SEED)]
    if target:
        perintah += ["--target", target]
    perintah += [str(sumber), "-o", str(metu)]
    wiwit = time.time()
    kode, metu_teks, galat = lakokake(perintah, env=lingkungan(), wates=300)
    return kode, metu_teks, galat, time.time() - wiwit


def uji_hansip_dan_salin_contoh():
    kode, _, galat = hansip(PUSTAKA / "trapan/renderer.jowo")
    catat("hansip renderer.jowo", kode == 0, galat.strip()[:200])
    # Hansip langsung ing utama.jowo ditolak seed (blok njero mung oleh
    # ing berkas pustaka baku), mula utama diuji liwat program sing
    # ngimpor trapan lan ndemek API lawas + API raster.
    berkas_hansip = KERJA / "hansip-trapan.jowo"
    berkas_hansip.write_text(
        "nganggo trapan\n\n"
        "iki _a: tulisan = trapan.galat_raster()\n"
        "iki _b: tulisan = trapan.isi_tulisan(\"{}\", \"x\")\n", encoding="utf-8")
    kode, _, galat = hansip(berkas_hansip)
    catat("hansip program ngimpor trapan (utama+renderer)", kode == 0,
          galat.strip()[:200])

    sumber = REPO / "contoh-raster-jowo"
    kode, _, galat = hansip(sumber / "utama.jowo")
    catat("hansip contoh apa adanya", kode == 0, galat.strip()[:200])

    # Salinan di folder kerja supaya aset index.html/gaya.css tetap
    # di samping sumber yang dikompile, persis seperti contoh repo.
    app = KERJA / "app"
    app.mkdir(parents=True, exist_ok=True)
    for jeneng in ("index.html", "gaya.css", "utama.jowo"):
        shutil.copy(sumber / jeneng, app / jeneng)
    kode, _, galat = hansip(app / "utama.jowo")
    catat("hansip salinan contoh", kode == 0, galat.strip()[:200])
    return app


def uji_contoh_xvfb(layar, app):
    binari = KERJA / "absensi-raster"
    kode, _, galat, suwe = kompile(app / "utama.jowo", binari)
    if not catat("kompile contoh Linux", kode == 0 and binari.exists(),
                 f"{suwe:.1f} dhetik, {binari.stat().st_size if binari.exists() else 0} bita; "
                 + galat.strip()[:200]):
        return
    data = KERJA / "data"
    data.mkdir(exist_ok=True)
    berkas_data = data / "absensi.json"
    if berkas_data.exists():
        berkas_data.unlink()

    proses = miwiti_aplikasi(layar, binari,
                             {"ABSENSI_RASTER_WADHAH": str(data)}, app)
    jendela = layar.golek_jendela("Absensi Lembur Raster")
    if not catat("jendela contoh tampil di Xvfb", jendela is not None):
        nutup_aplikasi(layar, proses, jendela)
        return
    time.sleep(0.8)
    jepretan_awal = KERJA / "contoh-awal.png"
    catat("tangkapan layar awal", layar.jepret(jepretan_awal),
          str(jepretan_awal))

    # Isi formulir: klik Jeneng, Tab berurutan, klik Simpen.
    layar.klik(jendela, 180, 208)
    layar.ketik(jendela, "Sari")
    layar.tombol(jendela, "Tab")
    layar.ketik(jendela, "2026-12-24")
    layar.tombol(jendela, "Tab")
    layar.ketik(jendela, "3,5")
    layar.tombol(jendela, "Tab")
    layar.ketik(jendela, "25000")
    layar.klik(jendela, 829, 275)

    def data_bener():
        try:
            isi = json.loads(berkas_data.read_text(encoding="utf-8"))
            return (len(isi) == 1 and isi[0].get("jeneng") == "Sari"
                    and isi[0].get("tanggal") == "2026-12-24"
                    and isi[0].get("jam") == 3.5
                    and isi[0].get("upah_sajam") == 25000
                    and isi[0].get("gunggung") == 87500)
        except Exception:
            return False

    catat("klik Simpen nyimpen JSON bener (total 87500)",
          ngenteni(data_bener, 10),
          berkas_data.read_text(encoding="utf-8")[:200]
          if berkas_data.exists() else "berkas data ora ana")
    jepretan = KERJA / "contoh-sawise-simpen.png"
    catat("tangkapan layar sawise simpen berubah saka awal",
          layar.jepret(jepretan)
          and sidik_berkas(jepretan) != sidik_berkas(jepretan_awal),
          str(jepretan))

    # Enter ing isian = submit formulir (cathetan kapindho).
    layar.klik(jendela, 180, 208)
    layar.ketik(jendela, "Budi")
    layar.tombol(jendela, "Tab", "Tab")
    layar.ketik(jendela, "2")
    layar.tombol(jendela, "Return")

    def data_loro():
        try:
            isi = json.loads(berkas_data.read_text(encoding="utf-8"))
            return len(isi) == 2 and isi[1].get("gunggung") == 50000
        except Exception:
            return False

    catat("Enter submit nambah cathetan kapindho", ngenteni(data_loro, 10))

    # Anyari muat ulang saka berkas; banjur Resikake rong klik.
    layar.klik(jendela, 130, 275)
    catat("klik Anyari ora crash", proses.poll() is None)
    layar.klik(jendela, 253, 275)
    catat("Resikake klik kapisan njaluk konfirmasi (data isih ana)",
          proses.poll() is None and data_loro())
    layar.klik(jendela, 253, 275)

    def data_kosong():
        try:
            return json.loads(berkas_data.read_text(encoding="utf-8")) == []
        except Exception:
            return False

    catat("Resikake klik kapindho ngosongake data",
          ngenteni(data_kosong, 10))

    # Owah ukuran jendela ora crash, banjur bali menyang ukuran awal.
    layar.owahi_ukuran(jendela, 760, 520)
    time.sleep(0.4)
    jepretan = KERJA / "contoh-resize.png"
    catat("resize 760x520 ora crash + tangkapan",
          proses.poll() is None and layar.jepret(jepretan), str(jepretan))
    layar.owahi_ukuran(jendela, 960, 620)
    time.sleep(0.4)
    catat("resize bali 960x620 ora crash", proses.poll() is None)

    kode = nutup_aplikasi(layar, proses, jendela)
    catat("tutup jendela metu resik kode 0", kode == 0, f"kode={kode}")

    # Muat awal: data wis ana, kirim antre sadurunge mlaku kudu katon.
    berkas_data.write_text(json.dumps([{
        "jeneng": "Sari", "tanggal": "2026-12-24", "jam": 3.5,
        "upah_sajam": 25000, "gunggung": 87500}]), encoding="utf-8")
    proses = miwiti_aplikasi(layar, binari,
                             {"ABSENSI_RASTER_WADHAH": str(data)}, app)
    jendela = layar.golek_jendela("Absensi Lembur Raster")
    time.sleep(0.8)
    jepretan = KERJA / "contoh-muat-awal.png"
    catat("muat awal saka data ana (antre sadurunge mlaku)",
          jendela is not None and layar.jepret(jepretan), str(jepretan))
    kode = nutup_aplikasi(layar, proses, jendela)
    catat("tutup kapindho metu resik kode 0", kode == 0, f"kode={kode}")


KONTROL_HTML = """<!doctype html>
<html lang="jv"><head><meta charset="utf-8"><title>Kontrol Raster</title>
<link rel="stylesheet" href="gaya.css"></head>
<body>
<h1 id="status">Kontrol</h1>
<form>
<label><input id="setuju" name="setuju" type="checkbox" value="ya"> Setuju</label>
<label><input id="pil-a" name="pilihan" type="radio" value="siji"> Siji</label>
<label><input id="pil-b" name="pilihan" type="radio" value="loro"> Loro</label>
<label>Kutha <select id="kutha" name="kutha">
<option value="jogja">Jogja</option>
<option value="solo">Solo</option>
<option value="semarang">Semarang</option>
</select></label>
<label>Cathetan <textarea id="cathetan" name="cathetan" rows="3" cols="30"
 placeholder="Tulis cathetan"></textarea></label>
<label>Sandhi <input id="sandhi" name="sandhi" type="password"></label>
<img id="gambar" src="gambar.ppm" alt="Gambar uji" width="96" height="64">
<button id="tombol-uji" type="button" data-prentah="uji">Kirim uji</button>
<button id="tombol-rusak" type="button" data-prentah="rusak">Balasan rusak</button>
</form>
<div class="dawa">
<p>Baris dawa 1</p><p>Baris dawa 2</p><p>Baris dawa 3</p><p>Baris dawa 4</p>
<p>Baris dawa 5</p><p>Baris dawa 6</p><p>Baris dawa 7</p><p>Baris dawa 8</p>
<p>Baris dawa 9</p><p>Baris dawa 10</p><p>Baris dawa 11</p><p>Baris dawa 12</p>
</div>
</body></html>
"""

KONTROL_CSS = """
body { margin: 0; padding: 16px; background: #101418; color: #e8edf2;
  font-size: 15px; }
h1 { font-size: 22px; margin: 0 0 12px 0; }
label { display: block; margin: 0 0 10px 0; }
input, select, textarea { background: #1b222b; color: #e8edf2;
  border: 1px solid #3a4656; border-radius: 6px; padding: 6px 8px; }
/* Tombol blok: inline-block kapisan ing wadah blok salah posisi ing
   tata.jowo saiki (kaetung 0,0), mula uji iki nganggo blok. */
button { display: block; background: #d9a441; color: #171207;
  border: 1px solid #d9a441; border-radius: 6px; padding: 8px 14px;
  margin: 0 0 8px 0; }
img { display: block; margin: 10px 0; border: 1px solid #3a4656; }
.dawa p { margin: 0 0 18px 0; }
"""

KONTROL_JOWO = """nganggo trapan

fungsi gagal(pesen: tulisan):
    nulis_galat(pesen)
    metu(1)

fungsi uji(muatan: tulisan) -> tulisan:
    iki dalan: tulisan = sakubeng("KONTROL_MUATAN")
    yen dalan != "":
        iki _ = nulis_berkas(dalan, muatan)
    mbalekake "{\\"teks\\":{\\"status\\":\\"Wis dikirim\\"}}"

fungsi rusak(muatan: tulisan) -> tulisan:
    # Balasan iki sengaja rusak: kunci asing kudu nolak kabeh, kalebu
    # owahan teks sing katon sah, supaya tampilan lawas tetep utuh.
    mbalekake "{\\"teks\\":{\\"status\\":\\"OWAH\\"},\\"kunci_asing\\":1}"

iki wadhah: tulisan = sakubeng("KONTROL_WADHAH")
yen ora trapan.jendela_raster("kontrol", "Kontrol Raster", wadhah, 640, 560):
    gagal("GALAT: " + trapan.galat_raster())
iki _a: bolean = trapan.ndhaptarake_prentah_raster("kontrol", "uji", uji)
iki _b: bolean = trapan.ndhaptarake_prentah_raster("kontrol", "rusak", rusak)
yen ora trapan.mlaku_raster():
    gagal("GALAT: " + trapan.galat_raster())
"""


def gawe_ppm(dalan, jembar=96, dhuwur=64):
    """Gambar PPM P6 gradien sederhana kanggo uji <img>."""
    bita = bytearray(f"P6\n{jembar} {dhuwur}\n255\n".encode("ascii"))
    for y in range(dhuwur):
        for x in range(jembar):
            bita += bytes((x * 255 // jembar, y * 255 // dhuwur, 160))
    dalan.write_bytes(bytes(bita))


def uji_kontrol(layar):
    wadhah = KERJA / "kontrol"
    wadhah.mkdir(exist_ok=True)
    (wadhah / "index.html").write_text(KONTROL_HTML, encoding="utf-8")
    (wadhah / "gaya.css").write_text(KONTROL_CSS, encoding="utf-8")
    (wadhah / "utama.jowo").write_text(KONTROL_JOWO, encoding="utf-8")
    gawe_ppm(wadhah / "gambar.ppm")
    binari = KERJA / "kontrol-raster"
    kode, _, galat, _ = kompile(wadhah / "utama.jowo", binari)
    if not catat("kompile aplikasi kontrol", kode == 0, galat.strip()[:200]):
        return
    berkas_muatan = KERJA / "muatan-kontrol.json"
    if berkas_muatan.exists():
        berkas_muatan.unlink()
    proses = miwiti_aplikasi(layar, binari, {
        "KONTROL_WADHAH": str(wadhah),
        "KONTROL_MUATAN": str(berkas_muatan)}, wadhah)
    jendela = layar.golek_jendela("Kontrol Raster")
    if not catat("jendela kontrol tampil", jendela is not None):
        nutup_aplikasi(layar, proses, jendela)
        return
    time.sleep(0.8)
    layar.klik(jendela, 520, 30)  # fokus jendela, dudu kontrol

    # Navigasi Tab miturut urutan DOM: checkbox, radio a, radio b,
    # select, textarea, password, tombol uji, tombol rusak.
    layar.tombol(jendela, "Tab")            # checkbox
    layar.tombol(jendela, "space")
    layar.tombol(jendela, "Tab", "Tab")     # radio loro
    layar.tombol(jendela, "space")
    layar.tombol(jendela, "Tab")            # select
    layar.tombol(jendela, "space")          # bukak dhaptar pilihan
    time.sleep(0.4)
    jepretan = KERJA / "kontrol-select-bukak.png"
    layar.jepret(jepretan)
    layar.tombol(jendela, "Down")
    layar.tombol(jendela, "Return")         # pilih Solo
    layar.tombol(jendela, "Tab")            # textarea
    layar.ketik(jendela, "halo")
    layar.tombol(jendela, "Return")
    layar.ketik(jendela, "jowo")
    layar.tombol(jendela, "Tab")            # password
    layar.ketik(jendela, "rahasia")
    jepretan = KERJA / "kontrol-isi.png"
    catat("tangkapan kontrol ka isi (password samar)",
          layar.jepret(jepretan), str(jepretan))
    # Bukti piksel <img> PPM benar-benar digambar: gradien uji punya
    # pojok magenta (r dhuwur, g cendhek, b watara 160) lan pojok
    # cyan (g dhuwur, r cendhek, b watara 160); warna iku ora ana
    # ing kontrol liyane.
    ana_magenta = ana_cyan = False
    try:
        from PIL import Image
        gambar = Image.open(jepretan).convert("RGB")
        gx, gy, gj, gd = layar.geometri(jendela)
        for y in range(gy, min(gambar.size[1], gy + gd), 3):
            for x in range(gx, min(gambar.size[0], gx + gj), 3):
                r, g, b = gambar.getpixel((x, y))
                if 130 < b < 190 and r > 170 and g < 80:
                    ana_magenta = True
                if 130 < b < 190 and g > 170 and r < 80:
                    ana_cyan = True
    except Exception as e:
        print(f"cathetan: priksa piksel gambar gagal: {e}", flush=True)
    catat("gambar PPM gradien katon ing tangkapan (magenta+cyan)",
          ana_magenta and ana_cyan, str(jepretan))
    layar.tombol(jendela, "Tab")            # tombol uji
    layar.tombol(jendela, "Return")

    def muatan_bener():
        try:
            m = json.loads(berkas_muatan.read_text(encoding="utf-8"))
            return (m.get("setuju") == "ya" and m.get("pilihan") == "loro"
                    and m.get("kutha") == "solo"
                    and "halo" in m.get("cathetan", "")
                    and "jowo" in m.get("cathetan", "")
                    and m.get("sandhi") == "rahasia"
                    and m.get("_prentah") == "uji"
                    and m.get("_kejadian") == "klik")
        except Exception:
            return False

    catat("muatan checkbox/radio/select/textarea/password bener",
          ngenteni(muatan_bener, 10),
          berkas_muatan.read_text(encoding="utf-8")[:220]
          if berkas_muatan.exists() else "muatan ora ana")

    # Clipboard: bali menyang textarea, salin kabeh, potong, tempel maneh.
    layar.tombol(jendela, "shift+Tab", "shift+Tab")   # tombol -> password -> textarea
    layar.tombol(jendela, "ctrl+a")
    layar.tombol(jendela, "ctrl+c")
    layar.tombol(jendela, "ctrl+x")
    layar.tombol(jendela, "ctrl+v")
    layar.tombol(jendela, "Tab", "Tab")               # password, tombol uji
    layar.tombol(jendela, "Return")
    catat("clipboard salin/potong/tempel njaga isi textarea",
          ngenteni(muatan_bener, 10))

    # Gulung kaca nganggo roda mouse (tombol 5 mudhun, 4 munggah).
    layar.gulung(jendela, 320, 300, mudhun=True, cacah=6)
    jepretan = KERJA / "kontrol-gulung.png"
    catat("roda mouse nggulung kaca ora crash",
          proses.poll() is None and layar.jepret(jepretan), str(jepretan))
    layar.gulung(jendela, 320, 300, mudhun=False, cacah=10)

    # Balasan pangolah rusak: tampilan lawas utuh + strip pesen galat.
    # Fokus isih ing tombol uji; Tab sapisan menyang tombol rusak.
    layar.tombol(jendela, "Tab")
    layar.tombol(jendela, "Return")
    time.sleep(0.8)
    jepretan = KERJA / "kontrol-balasan-rusak.png"
    ana_strip = False
    if layar.jepret(jepretan):
        try:
            from PIL import Image
            gambar = Image.open(jepretan).convert("RGB")
            jembar, dhuwur = gambar.size
            # Strip galat abang ing ngisor jendela kontrol; daerah
            # pindai diitung saka geometri jendela tenan, dudu
            # nganggep pojok 0,0.
            gx, gy, gj, gd = layar.geometri(jendela)
            for y in range(gy + gd - 80, min(dhuwur, gy + gd + 20)):
                for x in range(gx, min(jembar, gx + gj + 60), 7):
                    r, g, b = gambar.getpixel((x, y))
                    if r > 110 and g < 70 and b < 70:
                        ana_strip = True
                        break
                if ana_strip:
                    break
        except Exception as e:
            print(f"cathetan: priksa piksel strip gagal: {e}", flush=True)
    catat("balasan rusak ditolak atomik + strip galat katon",
          proses.poll() is None and ana_strip, str(jepretan))

    kode = nutup_aplikasi(layar, proses, jendela)
    catat("tutup kontrol metu resik kode 0", kode == 0, f"kode={kode}")


NEGATIF_JOWO = """nganggo trapan

fungsi gagal(pesen: tulisan):
    nulis_galat(pesen)
    metu(1)

iki wadhah: tulisan = sakubeng("NEGATIF_WADHAH")
yen ora trapan.jendela_raster("negatif", "Negatif", wadhah, 480, 360):
    gagal("DITOLAK: " + trapan.galat_raster())
yen ora trapan.mlaku_raster():
    gagal("DITOLAK-MLAKU: " + trapan.galat_raster())
nulis "MLAKU-OK"
"""

KIRIM_JOWO = """nganggo trapan

fungsi gagal(pesen: tulisan):
    nulis_galat(pesen)
    metu(1)

iki wadhah: tulisan = sakubeng("NEGATIF_WADHAH")
yen ora trapan.jendela_raster("kirim", "Kirim", wadhah, 480, 360):
    gagal("DITOLAK: " + trapan.galat_raster())
# Id asing kudu ditolak wutuh.
yen trapan.kirim_kadadeyan_raster("kirim", "pembaruan", "{\\"teks\\":{\\"asing\\":\\"x\\"}}"):
    gagal("LOLOS-ID-ASING")
nulis "ID-ASING-DITOLAK: " + trapan.galat_raster()
# Nilai dudu tulisan kudu ditolak.
yen trapan.kirim_kadadeyan_raster("kirim", "pembaruan", "{\\"nilai\\":{\\"jeneng\\":123}}"):
    gagal("LOLOS-NILAI-ANGKA")
nulis "NILAI-ANGKA-DITOLAK: " + trapan.galat_raster()
# Kunci ndhuwur asing kudu ditolak.
yen trapan.kirim_kadadeyan_raster("kirim", "pembaruan", "{\\"aneh\\":{}}"):
    gagal("LOLOS-KUNCI-ASING")
nulis "KUNCI-ASING-DITOLAK: " + trapan.galat_raster()
# Pembaruan sah ditampa lan diantre.
yen ora trapan.kirim_kadadeyan_raster("kirim", "pembaruan", "{\\"teks\\":{\\"status\\":\\"Halo\\"}}"):
    gagal("SAH-DITOLAK: " + trapan.galat_raster())
nulis "SAH-DITAMPA"
"""


def uji_negatif():
    dhasar = KERJA / "negatif"
    dhasar.mkdir(exist_ok=True)
    (dhasar / "utama.jowo").write_text(NEGATIF_JOWO, encoding="utf-8")
    (dhasar / "kirim.jowo").write_text(KIRIM_JOWO, encoding="utf-8")
    binari = KERJA / "negatif-raster"
    kode, _, galat, _ = kompile(dhasar / "utama.jowo", binari)
    if not catat("kompile program negatif", kode == 0, galat.strip()[:200]):
        return
    binari_kirim = KERJA / "kirim-raster"
    kode, _, galat, _ = kompile(dhasar / "kirim.jowo", binari_kirim)
    catat("kompile program kirim", kode == 0, galat.strip()[:200])

    # Rahasia ing njaba wadhah kanggo uji traversal lan symlink.
    (KERJA / "rahasia.css").write_text("body{color:red}", encoding="utf-8")
    (KERJA / "rahasia.ppm").write_bytes(b"P6\n1 1\n255\n\xff\x00\x00")

    kasus = [
        ("script ditolak",
         "<html><body><script>alert(1)</script></body></html>", "script"),
        ("onclick ditolak",
         '<html><body><button onclick="x()">A</button></body></html>',
         "on"),
        ("javascript: ditolak",
         '<html><body><a href="javascript:alert(1)">A</a></body></html>',
         "javascript"),
        ("traversal link ../ ditolak",
         '<html><head><link rel="stylesheet" href="../rahasia.css"></head>'
         "<body>A</body></html>", "wadhah"),
        ("img URL adoh ditolak",
         '<html><body><img src="https://example.com/x.ppm"></body></html>',
         "URL"),
        ("data-prentah asing mlaku gagal",
         '<html><body><button data-prentah="asing">A</button></body></html>',
         "asing"),
        ("iframe ditolak",
         '<html><body><iframe src="x.html"></iframe></body></html>',
         "iframe"),
    ]
    env_dhasar = lingkungan()
    env_dhasar.pop("DISPLAY", None)
    for jeneng, html, tembung in kasus:
        wadhah = dhasar / jeneng.split()[0].replace(":", "")
        wadhah.mkdir(exist_ok=True)
        (wadhah / "index.html").write_text(html, encoding="utf-8")
        env = dict(env_dhasar)
        env["NEGATIF_WADHAH"] = str(wadhah)
        kode, metu, galat = lakokake([str(binari)], env=env, wates=30)
        gabungan = metu + galat
        catat(f"negatif: {jeneng}",
              kode != 0 and "DITOLAK" in gabungan
              and tembung.lower() in gabungan.lower(),
              f"kode={kode} {gabungan.strip()[:180]}")

    # Symlink ing njero wadhah sing nunjuk metu kudu ditolak.
    wadhah = dhasar / "symlink"
    wadhah.mkdir(exist_ok=True)
    (wadhah / "index.html").write_text(
        '<html><body><img src="gambar.ppm"></body></html>', encoding="utf-8")
    tautan = wadhah / "gambar.ppm"
    if tautan.exists() or tautan.is_symlink():
        tautan.unlink()
    tautan.symlink_to(KERJA / "rahasia.ppm")
    env = dict(env_dhasar)
    env["NEGATIF_WADHAH"] = str(wadhah)
    kode, metu, galat = lakokake([str(binari)], env=env, wates=30)
    catat("negatif: symlink gambar metu wadhah ditolak",
          kode != 0 and "DITOLAK" in metu + galat,
          f"kode={kode} {(metu + galat).strip()[:180]}")

    # Kontrak pembaruan JSON liwat kirim_kadadeyan_raster.
    wadhah = dhasar / "kirim"
    wadhah.mkdir(exist_ok=True)
    (wadhah / "index.html").write_text(
        '<html><body><p id="status">Awal</p>'
        '<input id="jeneng" name="jeneng" type="text"></body></html>',
        encoding="utf-8")
    env = dict(env_dhasar)
    env["NEGATIF_WADHAH"] = str(wadhah)
    kode, metu, galat = lakokake([str(binari_kirim)], env=env, wates=30)
    catat("pembaruan JSON: id asing/nilai angka/kunci asing ditolak, sah ditampa",
          kode == 0 and "ID-ASING-DITOLAK" in metu
          and "NILAI-ANGKA-DITOLAK" in metu
          and "KUNCI-ASING-DITOLAK" in metu and "SAH-DITAMPA" in metu,
          f"kode={kode} {metu.strip()[:300]} {galat.strip()[:120]}")


WEBVIEW_LAWAS_JOWO = """nganggo trapan

fungsi gagal(pesen: tulisan):
    nulis_galat(pesen)
    metu(1)

# API lawas isih ana lan kompile: isi_* murni parsing, kasedhiya
# lan galat_pungkasan tanpa mbukak jendela WebView.
iki isi: tulisan = trapan.isi_tulisan("{\\"jeneng\\":\\"Sari\\"}", "jeneng")
nulis "ISI=" + isi
yen isi != "Sari":
    gagal("ISI-SALAH")
yen trapan.isi_utuh("{\\"umur\\":30}", "umur") != 30:
    gagal("ISI-UTUH-SALAH")
yen trapan.isi_pecahan("{\\"jam\\":3.5}", "jam") != 3.5:
    gagal("ISI-PECAHAN-SALAH")
yen ora trapan.isi_bolean("{\\"setuju\\":true}", "setuju"):
    gagal("ISI-KABENERAN-SALAH")
iki _kasedhiya: bolean = trapan.kasedhiya()
iki _galat: tulisan = trapan.galat_pungkasan()
nulis "API-LAWAS-OK"
"""


def uji_webview_lawas_dan_windows(app):
    berkas = KERJA / "webview-lawas.jowo"
    berkas.write_text(WEBVIEW_LAWAS_JOWO, encoding="utf-8")
    binari = KERJA / "webview-lawas"
    kode, _, galat, _ = kompile(berkas, binari)
    if catat("kompile program API trapan lawas (isi_*/kasedhiya/"
             "galat_pungkasan)", kode == 0,
             galat.strip()[:200]):
        kode, metu, galat = lakokake([str(binari)], env=lingkungan(),
                                     wates=30)
        catat("API trapan lawas mlaku",
              kode == 0 and "ISI=Sari" in metu and "API-LAWAS-OK" in metu,
              metu.strip()[:120])

    # Cross-compile Windows contoh raster: hasil dicatat persis.
    # Bila PE jadi, impornya wajib user32/gdi32 dan tidak boleh ada
    # WebView2Loader (renderer raster tidak memakai WebView2).
    # Bila seed belum bisa (remap platform_linux.jowo ->
    # platform_windows.jowo urusan kompiler koordinator), galatnya
    # dicatat apa adanya sebagai DIKETAHUI, bukan dianggep lulus.
    metu_exe = KERJA / "absensi-raster.exe"
    kode, metu, galat, _ = kompile(app / "utama.jowo", metu_exe,
                                   target="x86_64-pc-windows-gnu")
    gabungan = (metu + galat).strip()
    if kode == 0 and metu_exe.exists():
        isi_exe = metu_exe.read_bytes()
        isi_cilik = isi_exe.lower()
        catat("cross-compile Windows PE contoh: impor user32/gdi32, "
              "tanpa WebView2Loader",
              isi_exe[:2] == b"MZ" and b"user32.dll" in isi_cilik
              and b"gdi32.dll" in isi_cilik
              and b"webview2loader" not in isi_cilik,
              f"{metu_exe.stat().st_size} bita, {metu_exe}")
        if shutil.which("wine"):
            env = lingkungan()
            env["WINEDEBUG"] = "-all"
            kode_w, metu_w, galat_w = lakokake(
                ["wine", str(metu_exe)], env=env, wates=45)
            catat_diketahui("Wine smoke",
                            f"kode={kode_w} {(metu_w + galat_w).strip()[:200]}")
        else:
            catat_diketahui("Wine smoke dilewati",
                            "wine tidak ada di VM ini")
    else:
        catat_diketahui(
            "cross-compile Windows PE contoh durung bisa nganggo seed",
            f"kode={kode}; galat persis: " + gabungan[:400])

def resiki():
    for p in reversed(proses_anak):
        if p.poll() is None:
            try:
                p.send_signal(signal.SIGTERM)
                p.wait(timeout=5)
            except Exception:
                try:
                    p.kill()
                except Exception:
                    pass


def utama():
    if not SEED.exists():
        print(f"seed ora ana: {SEED}", file=sys.stderr)
        return 2
    for alat in ("Xvfb", "ffmpeg"):
        if not shutil.which(alat):
            print(f"alat ora ana: {alat}", file=sys.stderr)
            return 2
    if KERJA.exists():
        shutil.rmtree(KERJA)
    KERJA.mkdir(parents=True)
    print(f"seed: {SEED}")
    print(f"folder kerja: {KERJA}")
    layar = None
    try:
        app = uji_hansip_dan_salin_contoh()
        layar = Layar()
        print(f"Xvfb: {layar.display}", flush=True)
        uji_contoh_xvfb(layar, app)
        uji_kontrol(layar)
        uji_negatif()
        uji_webview_lawas_dan_windows(app)
    finally:
        resiki()
    lulus = sum(1 for _, k, _ in hasil if k == "LULUS")
    gagal = sum(1 for _, k, _ in hasil if k == "GAGAL")
    diketahui = sum(1 for _, k, _ in hasil if k == "DIKETAHUI")
    print(f"\nRINGKESAN: {lulus} lulus, {gagal} gagal, {diketahui} diketahui")
    print(f"artefak lan tangkapan layar: {KERJA}")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(utama())
