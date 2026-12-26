#!/usr/bin/env python3
"""Suite CLI Laras + IDE mengenali Laras (Jowo v0.24.0).

Memeriksa perintah `jowo laras ...` (kompiler/laras_cli.jowo,
cabang di kompiler/cli.jowo) dan pengenalan proyek Laras di IDE
(ide-jowo/src/logika.jowo, aksi.jowo, data.jowo):

- gawe proyek lengkap (inti/rute/pangolah/model/migrasi/
  cithakan/ajeg/laras.konfig/README), tolak folder berisi tanpa
  --peksa, --peksa tidak menghapus berkas lain, nama tidak sah.
- generator gawe-model/gawe-migrasi (nomor urut)/gawe-pangolah/
  gawe-rute (tambah + tolak ganda + --api)/gawe-kerja, tolak
  timpa tanpa --peksa, oyod dicari naik dari subfolder.
- priksa struktur+konfig+Hansip, bangun binari produksi
  (inti sederhana tanpa pustaka laras, termasuk --target
  aarch64), mlaku (argumen internal --oyod/--dev/--port
  diteruskan, URL TIDAK dicetak CLI sebelum server siap),
  uji proyek, penerusan migrasi/migrasi-mundur/migrasi-kahanan/
  seed/kerja/jadwal ke binari aplikasi.
- regresi kontrak mlaku/bangun/binari produksi persis laporan
  HP: salin contoh-laras bersih, bangun, mlaku GET
  127.0.0.1:8767/ 200 dan hidup sampai SIGINT, migrasi/seed/
  kerja/jadwal/bantuan, binari produksi tanpa argumen sampai
  SIGTERM, port sibuk galat jelas tanpa URL, proyek baru
  gawe situsku lalu mlaku GET 200. Di sesi binari produksi
  yang sama: regresi formulir browser cookie jar (laporan HP
  tambah karyawan 403 sesudah login): tamu GET /karyawan
  dialihkan login, login formulir admin redirect ke
  /karyawan, GET formulir, POST tambah karyawan redirect dan
  data tersimpan, Origin alias loopback diterima, tandha
  kliru/Origin luar tetap 403 dengan sebab jelas.
- galat proyek tidak dikenali, perintah tidak dikenal, --help.
- IDE: unit logika/data (oyod Laras dari laras.konfig, URL,
  daftar berkas rute/model/migrasi/cithakan/ajeg tanpa asil/,
  cithakan proyek), pemeriksaan statis aksi (Jalan/Bangun/
  Hansip Laras, Ctrl+P, tanpa button baru di berkas milik
  pekerja ini), dan kompile source IDE inti.jowo.

Pakai: python3 uji/laras_cli_e2e.py [jalur-jowo-bootstrap]
Kompiler bootstrap dicari dari argumen, $JOWO_BIN/$JOWO,
lalu asil/jowo. Suite mengompile kompiler/utama.jowo
dengan bootstrap itu menjadi jowo uji di folder sementara
(cache kompile juga sementara), jadi perintah laras yang
diuji adalah kode repo ini, bukan binari rilis lama.
JOWO_PUSTAKA diarahkan ke pustaka/ repo ini.

Keterbatasannya: pustaka/laras adalah pekerjaan lain; bila modul
laras belum ada di pustaka/, priksa proyek hasil gawe (inti
nganggo laras) memang gagal di Hansip dan suite memeriksa
itu apa adanya, lalu memakai inti sederhana tanpa impor
laras untuk membuktikan bangun/mlaku/penerusan/uji. GUI IDE
tidak dijalankan (tanpa layar/HP/Winlator di suite ini);
yang dibuktikan unit logika/data + statis aksi + kompile IDE.
Mode HTML IDE (inti.jowo/aset) di luar kepemilikan berkas
suite ini; sidebar/Ctrl+P HTML memakai daftar berkas umum
yang sama, Jalan/Bangun Laras HTML butuh sambungan di inti.
"""
import http.cookiejar
import http.client
import json
import os
import re
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
IDE = OYOD / "ide-jowo"


def golek_bootstrap():
    if len(sys.argv) > 1:
        return Path(sys.argv[1])
    if os.environ.get("JOWO_BIN"):
        return Path(os.environ["JOWO_BIN"])
    if os.environ.get("JOWO"):
        return Path(os.environ["JOWO"])
    return OYOD / "asil/jowo"


BOOTSTRAP = golek_bootstrap()
ENV = dict(os.environ)
for _k in ("JOWO_DATABASE_URL", "DATABASE_URL", "LARAS_PORT",
           "LARAS_DB", "LARAS_DB_JINIS", "LARAS_KAHANAN",
           "LARAS_WORKER", "LARAS_ALAMAT", "LARAS_MODE"):
    ENV.pop(_k, None)
ENV["JOWO_PUSTAKA"] = str(OYOD / "pustaka")

lulus = 0
gagal = []


def cek(nama, kondisi, detail=""):
    global lulus
    if kondisi:
        lulus += 1
        print(f"  ok  {nama}")
    else:
        gagal.append(nama)
        print(f"GAGAL {nama} {detail}")


def jalan(cmd, cwd=None, timeout=180):
    return subprocess.run(cmd, capture_output=True, text=True,
                          timeout=timeout, cwd=cwd, env=ENV)


def get_omah(port=8767):
    sambungan = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    sambungan.request("GET", "/")
    wangsulan = sambungan.getresponse()
    isi = wangsulan.read().decode("utf-8", "replace")
    sambungan.close()
    return wangsulan.status, isi


def port_bebas(port=8767):
    # SO_REUSEADDR: soket TIME_WAIT sisa sambungan server
    # tidak dihitung port sibuk; pendengar aktif tetap gagal.
    try:
        with socket.socket() as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind(("127.0.0.1", port))
        return True
    except OSError:
        return False


def port_bebas_tunggu(port=8767, timeout=15):
    batas = time.time() + timeout
    while time.time() < batas:
        if port_bebas(port):
            return True
        time.sleep(0.25)
    return port_bebas(port)


def tunggu_server(proses, port=8767, timeout=240):
    """GET / sampai 200, proses mati, atau timeout. Bali (kode, isi)."""
    batas = time.time() + timeout
    while time.time() < batas:
        if proses.poll() is not None:
            return None, ""
        try:
            return get_omah(port)
        except OSError:
            time.sleep(0.5)
    return None, ""


def mandhegake(proses, sinyal):
    """Kirim sinyal ke grup proses, tunggu keluar, bali keluarannya."""
    try:
        os.killpg(proses.pid, sinyal)
    except (ProcessLookupError, PermissionError):
        pass
    try:
        metu, _ = proses.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proses.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
        metu, _ = proses.communicate(timeout=30)
    return metu


def miwiti_server(cmd, cwd):
    return subprocess.Popen(cmd, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True,
                            cwd=cwd, env=ENV, start_new_session=True)


def mesin_elf(p):
    if not p.is_file():
        return None
    data = p.read_bytes()[:20]
    if data[:4] != b"\x7fELF":
        return None
    return struct.unpack("<H", data[18:20])[0]


def main():
    print(f"repo: {OYOD}\nbootstrap: {BOOTSTRAP}\n"
          f"JOWO_PUSTAKA: {ENV['JOWO_PUSTAKA']}")
    if not BOOTSTRAP.is_file():
        cek("kompiler bootstrap tersedia", False, f"tidak ada: {BOOTSTRAP}")
        return ringkesan()

    # --- Statis: cabang CLI + berkas milik pekerja D ---
    cli = (OYOD / "kompiler/cli.jowo").read_text(encoding="utf-8")
    laras_cli = (OYOD / "kompiler/laras_cli.jowo").read_text(encoding="utf-8")
    logika = (IDE / "src/logika.jowo").read_text(encoding="utf-8")
    aksi = (IDE / "src/aksi.jowo").read_text(encoding="utf-8")
    data = (IDE / "src/data.jowo").read_text(encoding="utf-8")
    cek("cli.jowo cabang laras pola layani",
        'nganggo "laras_cli.jowo" dadi laras_cli' in cli
        and 'yen kapisan == "laras":' in cli
        and "laras_cli.mlaku(&sisa_args)" in cli
        and "jowo laras gawe <jeneng>" in cli)
    impor_cli = [b for b in laras_cli.splitlines()
                 if b.startswith("nganggo ")]
    cek("laras_cli tidak mengimpor pustaka laras/web",
        impor_cli == ['nganggo "modul.jowo" dadi modul',
                      'nganggo "cli_dhasar.jowo" dadi dhasar',
                      'nganggo sistem'], str(impor_cli))
    cek("IDE logika kenali oyod Laras + URL + perintah",
        "ana_tandha_laras" in logika and "oyod_laras" in logika
        and '"laras.konfig"' in logika and "url_laras" in logika
        and all(k in logika for k in
                ["cithakan-laras", "jalan-laras", "bangun-laras",
                 "priksa-laras"]))
    cek("IDE aksi Jalan/Bangun/Hansip/cithakan Laras",
        "wiwit_laras" in aksi and '"laras", salinan(cara), salinan(oyod)' in aksi
        and "hansip-laras" in aksi and "cithakan_laras_aksi" in aksi
        and "(Laras)" in aksi
        and all(f'kode == "{k}"' in aksi for k in
                ["cithakan-laras", "jalan-laras", "bangun-laras",
                 "priksa-laras"]))
    cek("IDE data cithakan Laras + bantuan Laras",
        "cithakan_laras_berkas" in data and "cithakan_laras_isi" in data
        and data.count("FRAMEWORK LARAS (v0.24.0)") == 2)
    berkas_cithakan = ["laras.konfig", "inti.jowo", "rute/web.jowo",
                       "rute/api.jowo", "pangolah/omah.jowo",
                       "model/README.md", "migrasi/README.md",
                       "cithakan/omah.cithakan", "ajeg/gaya.css",
                       "README.md"]
    cek("daftar cithakan CLI dan IDE sama",
        all(f'"{b}"' in laras_cli and f'"{b}"' in data
            for b in berkas_cithakan))

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        ENV["JOWO_CACHE"] = str(td / "cache")

        # Kompile kompiler repo ini dengan bootstrap.
        jowo = td / "jowo-uji"
        r = jalan([str(BOOTSTRAP), "--backend=asli",
                   str(OYOD / "kompiler/utama.jowo"), "-o", str(jowo)],
                  cwd=OYOD, timeout=900)
        cek("kompile kompiler/utama.jowo (dengan laras_cli)",
            r.returncode == 0 and jowo.is_file(),
            (r.stdout + r.stderr).strip()[:400])
        if not jowo.is_file():
            return ringkesan()
        J = [str(jowo)]

        # --- Bantuan ---
        r = jalan(J + ["laras", "--help"], cwd=td)
        perintah = ["gawe", "gawe-model", "gawe-migrasi", "gawe-pangolah",
                    "gawe-rute", "gawe-kerja", "mlaku", "bangun", "priksa",
                    "uji", "migrasi", "migrasi-mundur", "migrasi-kahanan",
                    "seed", "kerja", "jadwal", "bantuan"]
        cek("laras --help lengkap Indonesia",
            r.returncode == 0
            and all(f"jowo laras {p}" in r.stdout for p in perintah)
            and "laras.konfig" in r.stdout
            and "tidak ditimpa" in r.stdout, r.stdout[:300])
        r = jalan(J + ["laras"], cwd=td)
        cek("laras tanpa argumen menampilkan bantuan",
            r.returncode == 0 and "jowo laras gawe" in r.stdout)
        r = jalan(J + ["--help"], cwd=td)
        cek("jowo --help memuat bagian Laras",
            r.returncode == 0 and "Framework Laras" in r.stdout
            and "jowo laras --help" in r.stdout)
        r = jalan(J + ["laras", "perintah-aneh"], cwd=td)
        cek("perintah laras tidak dikenal ditolak jelas",
            r.returncode == 1 and "tidak dikenal" in r.stderr
            and "jowo laras --help" in r.stderr, r.stderr)

        # --- Galat proyek tidak dikenali ---
        kosong = td / "kosong"
        kosong.mkdir()
        for args in [["priksa"], ["mlaku"], ["bangun"], ["uji"],
                     ["migrasi"], ["seed"], ["gawe-model", "Pangguna"]]:
            r = jalan(J + ["laras"] + args, cwd=kosong)
            cek(f"laras {' '.join(args)} di bukan proyek ditolak",
                r.returncode == 1 and "bukan proyek Laras" in r.stderr
                and "laras.konfig" in r.stderr, r.stderr)

        # --- gawe proyek ---
        r = jalan(J + ["laras", "gawe", "tokoku"], cwd=td)
        proyek = td / "tokoku"
        cek("gawe proyek berhasil + petunjuk mlaku",
            r.returncode == 0 and "jowo laras mlaku" in r.stdout,
            r.stdout + r.stderr)
        for rel in berkas_cithakan:
            cek(f"gawe berkas {rel}", (proyek / rel).is_file())
        for rel in ["rute", "pangolah", "model", "migrasi", "cithakan",
                    "ajeg"]:
            cek(f"gawe folder {rel}/", (proyek / rel).is_dir())
        inti = (proyek / "inti.jowo").read_text(encoding="utf-8")
        konfig = (proyek / "laras.konfig").read_text(encoding="utf-8")
        cek("inti cithakan nganggo laras + prentah/mlaku framework",
            "nganggo laras" in inti
            and "laras.konfig_saka_berkas" in inti
            and "laras.wiwit(konfig)" in inti
            and "laras.prentah(konfig)" in inti
            and "laras.mlaku(konfig)" in inti
            and "rute_web.ndhaftarake()" in inti)
        cek("laras.konfig cithakan tanpa rahasia",
            "jeneng = tokoku" in konfig and "port = 8767" in konfig
            and "mode = pangembangan" in konfig
            and "sandi" not in konfig.split("Jangan")[0].lower()
            or "rahasia" in konfig)
        (proyek / "cathetan-pribadi.txt").write_text("aja dibusak\n",
                                                     encoding="utf-8")
        r = jalan(J + ["laras", "gawe", "tokoku"], cwd=td)
        cek("gawe folder berisi ditolak tanpa --peksa",
            r.returncode == 1 and "tidak menimpanya" in r.stderr
            and "--peksa" in r.stderr, r.stderr)
        r = jalan(J + ["laras", "gawe", "tokoku", "--peksa"], cwd=td)
        cek("gawe --peksa menulis cithakan, berkas lain utuh",
            r.returncode == 0
            and (proyek / "cathetan-pribadi.txt").read_text(
                encoding="utf-8") == "aja dibusak\n",
            r.stdout + r.stderr)
        r = jalan(J + ["laras", "gawe", "../ala"], cwd=td)
        cek("gawe nama ../ ditolak", r.returncode == 1
            and "tidak boleh" in r.stderr, r.stderr)
        (td / "berkas-biasa").write_text("x\n", encoding="utf-8")
        r = jalan(J + ["laras", "gawe", "berkas-biasa"], cwd=td)
        cek("gawe menimpa berkas ditolak", r.returncode == 1
            and "bukan folder" in r.stderr, r.stderr)

        # --- Generator ---
        r = jalan(J + ["laras", "gawe-model", "Pangguna"], cwd=proyek)
        cek("gawe-model Pangguna",
            r.returncode == 0
            and (proyek / "model/pangguna.jowo").is_file()
            and "laras.model_dhaftar" in
            (proyek / "model/pangguna.jowo").read_text(encoding="utf-8"),
            r.stdout + r.stderr)
        isi_model = (proyek / "model/pangguna.jowo").read_text(
            encoding="utf-8")
        r = jalan(J + ["laras", "gawe-model", "Pangguna"], cwd=proyek)
        cek("gawe-model tolak timpa tanpa --peksa",
            r.returncode == 1 and "sudah ada dan tidak ditimpa" in r.stderr
            and (proyek / "model/pangguna.jowo").read_text(
                encoding="utf-8") == isi_model, r.stderr)
        r = jalan(J + ["laras", "gawe-model", "Pangguna", "--peksa"],
                  cwd=proyek)
        cek("gawe-model --peksa menimpa", r.returncode == 0,
            r.stdout + r.stderr)
        r = jalan(J + ["laras", "gawe-model", "pangguna"], cwd=proyek)
        cek("gawe-model nama kecil ditolak", r.returncode == 1
            and "aksara besar" in r.stderr, r.stderr)
        # Oyod dicari naik dari subfolder.
        r = jalan(J + ["laras", "gawe-pangolah", "Barang"],
                  cwd=proyek / "rute")
        cek("gawe-pangolah dari subfolder menemukan oyod",
            r.returncode == 0
            and (proyek / "pangolah/barang.jowo").is_file(),
            r.stdout + r.stderr)
        r = jalan(J + ["laras", "gawe-kerja", "KirimSurel"], cwd=proyek)
        cek("gawe-kerja KirimSurel",
            r.returncode == 0
            and (proyek / "kerja/kirim_surel.jowo").is_file(),
            r.stdout + r.stderr)
        r1 = jalan(J + ["laras", "gawe-migrasi", "gawe_tabel_pangguna"],
                   cwd=proyek)
        r2 = jalan(J + ["laras", "gawe-migrasi", "tambah_kolom"],
                   cwd=proyek)
        cek("gawe-migrasi nomor urut 0001/0002",
            r1.returncode == 0 and r2.returncode == 0
            and (proyek / "migrasi/0001_gawe_tabel_pangguna.jowo").is_file()
            and (proyek / "migrasi/0002_tambah_kolom.jowo").is_file(),
            r1.stdout + r2.stdout + r1.stderr + r2.stderr)
        r = jalan(J + ["laras", "gawe-rute", "GET", "/barang", "barang"],
                  cwd=proyek)
        rute_web = (proyek / "rute/web.jowo").read_text(encoding="utf-8")
        cek("gawe-rute menambah impor + pendaftaran",
            r.returncode == 0
            and 'nganggo "../pangolah/barang.jowo" dadi pangolah_barang'
            in rute_web
            and 'laras.rute_jupuk!("/barang", barang_get)' in rute_web
            and "fungsi barang_get(klien: sambungan, p: panjaluk):"
            in rute_web
            and "pangolah_barang.barang(klien, p)" in rute_web,
            r.stdout + r.stderr)
        r = jalan(J + ["laras", "gawe-rute", "GET", "/barang", "barang"],
                  cwd=proyek)
        cek("gawe-rute ganda ditolak tanpa --peksa",
            r.returncode == 1 and "sudah terdaftar" in r.stderr, r.stderr)
        r = jalan(J + ["laras", "gawe-rute", "POST", "/api/barang",
                       "barang", "--api"], cwd=proyek)
        cek("gawe-rute --api ke rute/api.jowo",
            r.returncode == 0
            and 'laras.rute_kirim!("/api/barang", barang_post)'
            in (proyek / "rute/api.jowo").read_text(encoding="utf-8"),
            r.stdout + r.stderr)
        # Berkas rute tanpa penanda laras-rute (pola contoh-laras):
        # pendaftaran disisipkan di akhir badan ndhaftarake().
        rute_web_asli = (proyek / "rute/web.jowo").read_text(
            encoding="utf-8")
        (proyek / "rute/web.jowo").write_text(
            "nganggo laras\nnganggo web\nnganggo data\n\n"
            "fungsi ndhaftarake():\n"
            '    iki a = laras.rute_jupuk!("/", barang_get)\n',
            encoding="utf-8")
        r = jalan(J + ["laras", "gawe-rute", "DELETE", "/barang/:id",
                       "barang"], cwd=proyek)
        rute_web = (proyek / "rute/web.jowo").read_text(encoding="utf-8")
        cek("gawe-rute tanpa penanda menyisip di ndhaftarake",
            r.returncode == 0
            and 'laras.rute_busak!("/barang/:id", barang_delete)'
            in rute_web
            and rute_web.index("fungsi ndhaftarake()")
            < rute_web.index("rute_busak!")
            < rute_web.index("fungsi barang_delete"),
            r.stdout + r.stderr + rute_web)
        r = jalan(J + ["laras", "gawe-rute", "MABUR", "/x", "barang"],
                  cwd=proyek)
        cek("gawe-rute cara tidak dikenal ditolak",
            r.returncode == 1 and "tidak dikenal" in r.stderr, r.stderr)
        r = jalan(J + ["laras", "gawe-rute", "GET", "barang", "barang"],
                  cwd=proyek)
        cek("gawe-rute dalan tanpa / ditolak",
            r.returncode == 1 and "diawali '/'" in r.stderr, r.stderr)

        # Pulihkan rute/web.jowo asli hasil gawe (uji tanpa
        # penanda di atas menimpanya dengan barang_get tak
        # terdefinisi) supaya priksa Hansip menguji proyek
        # hasil gawe + generator apa adanya.
        (proyek / "rute/web.jowo").write_text(rute_web_asli,
                                             encoding="utf-8")

        # --- priksa proyek hasil gawe ---
        r = jalan(J + ["laras", "priksa"], cwd=proyek)
        struktur_ok = all(f"ok    {rel}" in r.stdout for rel in
                          ["laras.konfig", "inti.jowo", "rute/web.jowo",
                           "rute/api.jowo", "pangolah", "model",
                           "migrasi", "cithakan", "ajeg"])
        cek("priksa struktur proyek gawe ok", struktur_ok, r.stdout)
        modul_jowo = (OYOD / "kompiler/modul.jowo").read_text(
            encoding="utf-8")
        if (OYOD / "pustaka/laras").is_dir() and '"laras"' in modul_jowo:
            cek("priksa proyek gawe lolos (modul laras terdaftar)",
                r.returncode == 0, r.stdout + r.stderr)
        else:
            print("  cathetan: modul laras belum terdaftar di kompiler"
                  " (pekerjaan lain); Hansip inti nganggo laras"
                  " memang gagal")
            cek("priksa tanpa modul laras gagal Hansip apa adanya",
                r.returncode == 1 and "GAGAL Hansip" in r.stdout
                and "laras" in r.stderr, r.stdout + r.stderr)

        # Inti sederhana tanpa pustaka laras untuk bangun/mlaku/dst.
        (proyek / "inti.jowo").write_text(
            "# inti sederhana uji CLI Laras (tanpa pustaka laras).\n"
            'nulis "aplikasi mlaku"\n'
            "kanggo i ing 0 nganti cacah_argumen() - 1:\n"
            "    nulis argumen(i)\n", encoding="utf-8")
        r = jalan(J + ["laras", "priksa"], cwd=proyek)
        cek("priksa inti sederhana lolos + catatan nganggo laras",
            r.returncode == 0 and "proyek Laras sah" in r.stdout
            and "catatan inti.jowo tidak memuat 'nganggo laras'"
            in r.stdout, r.stdout + r.stderr)
        (proyek / "rute/api.jowo").unlink()
        r = jalan(J + ["laras", "priksa"], cwd=proyek)
        cek("priksa struktur kurang gagal jelas",
            r.returncode == 1 and "GAGAL rute/api.jowo" in r.stdout,
            r.stdout)
        (proyek / "rute/api.jowo").write_text("nganggo laras\n",
                                              encoding="utf-8")
        konfig_asli = (proyek / "laras.konfig").read_text(encoding="utf-8")
        (proyek / "laras.konfig").write_text(
            konfig_asli + "sandi_db = rahasia\n", encoding="utf-8")
        r = jalan(J + ["laras", "priksa"], cwd=proyek)
        cek("priksa menolak rahasia di laras.konfig",
            r.returncode == 1 and "tidak boleh ada di laras.konfig"
            in r.stdout, r.stdout)
        (proyek / "laras.konfig").write_text(konfig_asli, encoding="utf-8")

        # --- bangun ---
        r = jalan(J + ["laras", "bangun"], cwd=proyek)
        binari = proyek / "asil/tokoku"
        cek("bangun binari produksi ke asil/<jeneng>",
            r.returncode == 0 and binari.is_file()
            and os.access(binari, os.X_OK)
            and mesin_elf(binari) in (62, 183),
            r.stdout + r.stderr)
        r = jalan([str(binari)], cwd=td)
        cek("binari hasil bangun jalan",
            r.returncode == 0 and "aplikasi mlaku" in r.stdout,
            r.stdout + r.stderr)
        r = jalan(J + ["laras", "bangun", "--target",
                       "aarch64-unknown-linux-musl",
                       "-o", str(td / "tokoku-aarch64")], cwd=proyek)
        cek("bangun --target aarch64 ELF ARM64",
            r.returncode == 0
            and mesin_elf(td / "tokoku-aarch64") == 183,
            r.stdout + r.stderr)
        r = jalan(J + ["laras", "bangun", "--target", "target-aneh"],
                  cwd=proyek)
        cek("bangun target tidak dikenal ditolak",
            r.returncode == 1 and "target" in r.stderr, r.stderr)

        # --- mlaku ---
        r = jalan(J + ["laras", "mlaku", "--port", "8899"], cwd=proyek)
        cek("mlaku argumen --oyod/--dev/--port ke aplikasi, tanpa URL dini",
            r.returncode == 0
            and "http://127.0.0.1:8899/" not in r.stdout
            and "URL tampil sesudah server siap" in r.stdout
            and "--oyod" in r.stdout and str(proyek) in r.stdout
            and "--dev" in r.stdout and "--port" in r.stdout
            and "8899" in r.stdout, r.stdout + r.stderr)
        r = jalan(J + ["laras", "mlaku", str(proyek), "--produksi"],
                  cwd=td)
        cek("mlaku [folder] --produksi dari folder lain",
            r.returncode == 0 and "--produksi" in r.stdout
            and "mode produksi" in r.stdout, r.stdout + r.stderr)
        r = jalan(J + ["laras", "mlaku", "--port", "99999"], cwd=proyek)
        cek("mlaku --port tidak sah ditolak",
            r.returncode == 1 and "--port tidak sah" in r.stderr, r.stderr)

        # --- Penerusan ke aplikasi ---
        for perintah in ["migrasi", "migrasi-mundur", "migrasi-kahanan",
                         "seed", "kerja", "jadwal"]:
            r = jalan(J + ["laras", perintah], cwd=proyek)
            cek(f"terusake {perintah} ke binari aplikasi",
                r.returncode == 0 and perintah in r.stdout.splitlines()
                and "--oyod" in r.stdout, r.stdout + r.stderr)
        r = jalan(J + ["laras", "migrasi", "--", "--peksa", "siji"],
                  cwd=proyek)
        cek("argumen sesudah -- diteruskan apa adanya",
            r.returncode == 0 and "--peksa" in r.stdout
            and "siji" in r.stdout, r.stdout + r.stderr)
        r = jalan(J + ["laras", "seed", "--folder", str(proyek)], cwd=td)
        cek("terusake --folder menunjuk oyod",
            r.returncode == 0 and "seed" in r.stdout.splitlines(),
            r.stdout + r.stderr)

        # --- uji proyek ---
        r = jalan(J + ["laras", "uji"], cwd=proyek)
        cek("uji tanpa folder uji jelas, kode 0",
            r.returncode == 0 and "Belum ada uji proyek" in r.stdout,
            r.stdout + r.stderr)
        (proyek / "uji").mkdir()
        (proyek / "uji/tuladha.jowo").write_text(
            'nulis "tuladha lulus"\n', encoding="utf-8")
        (proyek / "uji/gagal.jowo").write_text(
            'nulis_galat("sengaja gagal")\nmetu(1)\n', encoding="utf-8")
        r = jalan(J + ["laras", "uji"], cwd=proyek)
        cek("uji campuran lulus/gagal dihitung",
            r.returncode == 1 and "1 lulus, 1 gagal" in r.stdout,
            r.stdout + r.stderr)
        (proyek / "uji/gagal.jowo").unlink()
        r = jalan(J + ["laras", "uji"], cwd=proyek)
        cek("uji semua lulus kode 0",
            r.returncode == 0 and "1 lulus, 0 gagal" in r.stdout,
            r.stdout + r.stderr)

        # --- Regresi kontrak mlaku/bangun/binari produksi ---
        # Persis laporan HP Ubuntu ARM64: di contoh-laras hasil
        # ekstrak, bangun berhasil tetapi mlaku mencetak URL
        # lalu aplikasi menjawab "prentah ora dikenal: --oyod".
        bebas_8767 = port_bebas(8767)
        cek("port 8767 bebas untuk regresi contoh-laras", bebas_8767,
            "port 8767 sedang dipakai proses lain")
        if bebas_8767:
            contoh = td / "contoh-laras"
            shutil.copytree(
                OYOD / "contoh-laras", contoh,
                ignore=shutil.ignore_patterns(
                    "asil", "*.db", "*.db-*", ".laras-kahanan.json",
                    "simpen"))
            r = jalan(J + ["laras", "bangun"], cwd=contoh, timeout=600)
            binari_contoh = contoh / "asil/contoh-laras"
            cek("regresi contoh-laras bangun asil/contoh-laras",
                r.returncode == 0 and binari_contoh.is_file()
                and os.access(binari_contoh, os.X_OK),
                r.stdout + r.stderr)
            proses = miwiti_server(J + ["laras", "mlaku"], contoh)
            kode, isi = tunggu_server(proses)
            hidup = proses.poll() is None
            metu = mandhegake(proses, signal.SIGINT)
            cek("regresi contoh-laras mlaku GET / 200 hidup sampai SIGINT",
                kode == 200 and hidup and "Conto Laras" in isi
                and "http://127.0.0.1:8767/" in metu
                and "prentah ora dikenal" not in metu
                and port_bebas_tunggu(8767),
                f"kode={kode} hidup={hidup}\n{metu}")
            r = jalan(J + ["laras", "migrasi", "--folder", str(contoh)],
                      cwd=td, timeout=600)
            cek("regresi contoh-laras migrasi dari folder lain",
                r.returncode == 0 and "migrasi rampung" in r.stdout,
                r.stdout + r.stderr)
            r = jalan(J + ["laras", "seed", "--folder", str(contoh)],
                      cwd=td, timeout=600)
            cek("regresi contoh-laras seed dari folder lain",
                r.returncode == 0 and "seed rampung" in r.stdout,
                r.stdout + r.stderr)
            for perintah, tandha in [("kerja", "worker kerja"),
                                     ("jadwal", "jadwal mlaku")]:
                proses = miwiti_server(
                    J + ["laras", perintah, "--folder", str(contoh)], td)
                time.sleep(8)
                hidup = proses.poll() is None
                metu = mandhegake(proses, signal.SIGTERM)
                cek(f"regresi contoh-laras {perintah} hidup sampai SIGTERM",
                    hidup and tandha in metu, metu)
            r = jalan(J + ["laras", "bantuan"], cwd=td)
            cek("regresi jowo laras bantuan",
                r.returncode == 0 and "jowo laras mlaku" in r.stdout,
                r.stdout + r.stderr)
            for args_bantuan in [["bantuan"], ["--help"], ["-h"],
                                 ["migrasi", "--help"]]:
                r = jalan([str(binari_contoh)] + args_bantuan, cwd=contoh)
                cek(f"regresi binari produksi {' '.join(args_bantuan)}",
                    r.returncode == 0 and "migrasi" in r.stdout
                    and "migrasi rampung" not in r.stdout,
                    r.stdout + r.stderr)
            r = jalan([str(binari_contoh), "perintah-aneh"], cwd=contoh)
            cek("regresi binari produksi perintah tidak dikenal kode 2",
                r.returncode == 2
                and "prentah ora dikenal: perintah-aneh" in r.stderr,
                r.stdout + r.stderr)
            proses = miwiti_server([str(binari_contoh)], contoh)
            kode, isi = tunggu_server(proses)
            hidup = proses.poll() is None
            # Regresi formulir browser cookie jar persis laporan
            # HP: login admin lewat formulir, tambah karyawan
            # tidak boleh 403 dan data harus tersimpan.
            jar = http.cookiejar.CookieJar()

            class TanpaAlih(urllib.request.HTTPRedirectHandler):
                def redirect_request(self, *args, **kwargs):
                    return None

            pembuka = urllib.request.build_opener(
                urllib.request.HTTPCookieProcessor(jar), TanpaAlih)
            basis = "http://127.0.0.1:8767"

            def njaluk_browser(cara, dalan, data=None, asal=None):
                awak = (urllib.parse.urlencode(data).encode()
                        if data is not None else None)
                panjaluk = urllib.request.Request(
                    basis + dalan, data=awak, method=cara)
                if data is not None:
                    panjaluk.add_header(
                        "Content-Type",
                        "application/x-www-form-urlencoded")
                    panjaluk.add_header("Origin", asal or basis)
                    panjaluk.add_header("Referer", basis + dalan)
                try:
                    with pembuka.open(panjaluk, timeout=15) as w:
                        return (w.status, w.headers,
                                w.read().decode("utf-8", "replace"))
                except urllib.error.HTTPError as galat_http:
                    return (galat_http.code, galat_http.headers,
                            galat_http.read().decode("utf-8", "replace"))

            def tandha_formulir(html):
                cocog = re.search(
                    r'name="tandha_csrf" value="([^"]*)"', html)
                return cocog.group(1) if cocog else None

            def kuki_jar(jeneng):
                for kuki in jar:
                    if kuki.name == jeneng:
                        return kuki.value
                return None

            kode_tamu, sirah_tamu, _ = njaluk_browser("GET", "/karyawan")
            cek("regresi browser tamu /karyawan dialihkan login bali",
                kode_tamu in (302, 303)
                and "/laras/mlebu?bali=/karyawan"
                in sirah_tamu.get("Location", ""),
                f"kode={kode_tamu} location={sirah_tamu.get('Location')}")
            kode_mlebu, _, isi_mlebu = njaluk_browser(
                "GET", "/laras/mlebu?bali=/karyawan")
            tandha_mlebu = tandha_formulir(isi_mlebu)
            cek("regresi browser kaca login tandha = titipan tamu",
                kode_mlebu == 200 and bool(tandha_mlebu)
                and tandha_mlebu == kuki_jar("laras_csrf_tamu")
                and "/laras/mlebu?bali=/karyawan" in isi_mlebu,
                isi_mlebu[:300])
            kode_kliru, sirah_kliru, _ = njaluk_browser(
                "POST", "/laras/mlebu?bali=/karyawan",
                {"tandha_csrf": tandha_mlebu or "", "jeneng": "admin",
                 "sandi": "kliru", "kode_totp": ""})
            kode_mlebu2, _, isi_mlebu2 = njaluk_browser(
                "GET", "/laras/mlebu?bali=/karyawan")
            cek("regresi browser login sandi kliru redirect + pesen",
                kode_kliru in (302, 303) and kode_mlebu2 == 200
                and "Jeneng utawa sandi kliru" in isi_mlebu2,
                f"kode={kode_kliru} location={sirah_kliru.get('Location')}")
            tamu_lawas = kuki_jar("laras_csrf_tamu")
            kode_login, sirah_login, _ = njaluk_browser(
                "POST", "/laras/mlebu?bali=/karyawan",
                {"tandha_csrf": tandha_formulir(isi_mlebu2) or "",
                 "jeneng": "admin", "sandi": "sandi-admin-contoh",
                 "kode_totp": ""})
            cek("regresi browser login formulir redirect /karyawan + rotasi",
                kode_login in (302, 303)
                and sirah_login.get("Location") == "/karyawan"
                and bool(kuki_jar("sesi_jowo"))
                and bool(kuki_jar("laras_csrf_tamu"))
                and kuki_jar("laras_csrf_tamu") != tamu_lawas,
                f"kode={kode_login} location={sirah_login.get('Location')}")
            kode_karyawan, _, isi_karyawan = njaluk_browser(
                "GET", "/karyawan")
            tandha_karyawan = tandha_formulir(isi_karyawan)
            cocog_dep = re.search(r'<option value="(\d+)"', isi_karyawan)
            departemen_id = cocog_dep.group(1) if cocog_dep else "1"
            cek("regresi browser GET /karyawan formulir tandha titipan",
                kode_karyawan == 200 and bool(tandha_karyawan)
                and tandha_karyawan == kuki_jar("laras_csrf_tamu"),
                isi_karyawan[:300])
            kode_tambah, sirah_tambah, isi_tambah = njaluk_browser(
                "POST", "/karyawan",
                {"tandha_csrf": tandha_karyawan or "",
                 "jeneng": "Karyawan Browser",
                 "email": "browser@contoh.id",
                 "departemen_id": departemen_id, "gaji": "5000000"})
            kode_dhaptar, _, isi_dhaptar = njaluk_browser(
                "GET", "/karyawan")
            cek("regresi browser POST tambah karyawan redirect + tersimpan",
                kode_tambah in (302, 303)
                and sirah_tambah.get("Location") == "/karyawan"
                and kode_dhaptar == 200
                and "Karyawan Browser" in isi_dhaptar,
                f"kode={kode_tambah} isi={isi_tambah[:300]}")
            kode_alias, sirah_alias, isi_alias = njaluk_browser(
                "POST", "/karyawan",
                {"tandha_csrf": tandha_formulir(isi_dhaptar) or "",
                 "jeneng": "Karyawan Alias",
                 "email": "alias@contoh.id",
                 "departemen_id": departemen_id, "gaji": "1"},
                asal="http://localhost:8767")
            cek("regresi browser Origin alias loopback diterima",
                kode_alias in (302, 303)
                and sirah_alias.get("Location") == "/karyawan",
                f"kode={kode_alias} isi={isi_alias[:300]}")
            kode_403, _, isi_403 = njaluk_browser(
                "POST", "/karyawan",
                {"tandha_csrf": "kliru-kliru-kliru-kliru",
                 "jeneng": "Karyawan Kliru",
                 "email": "kliru@contoh.id",
                 "departemen_id": departemen_id, "gaji": "1"})
            cek("regresi browser tandha kliru 403 sebab csrf-sesi",
                kode_403 == 403 and "sebab: csrf-sesi" in isi_403,
                isi_403[:300])
            _, _, isi_karyawan2 = njaluk_browser("GET", "/karyawan")
            kode_asal, _, isi_asal = njaluk_browser(
                "POST", "/karyawan",
                {"tandha_csrf": tandha_formulir(isi_karyawan2) or "",
                 "jeneng": "Karyawan Asal",
                 "email": "asal@contoh.id",
                 "departemen_id": departemen_id, "gaji": "1"},
                asal="https://ala.example")
            cek("regresi browser Origin luar 403 sebab asal",
                kode_asal == 403 and "sebab: asal" in isi_asal,
                isi_asal[:300])
            # Logout formulir -> beranda publik; login tanpa
            # bali -> dashboard; bali luar ditolak (open
            # redirect); API JSON eksplisit tetap JSON.
            kode_dash, _, isi_dash = njaluk_browser("GET", "/dashboard")
            cek("regresi browser GET /dashboard 200 HTML admin",
                kode_dash == 200 and "Dashboard" in isi_dash
                and "admin" in isi_dash, isi_dash[:300])
            kode_metu, sirah_metu, _ = njaluk_browser(
                "POST", "/laras/metu",
                {"tandha_csrf": tandha_formulir(isi_dash) or ""})
            kode_omah, _, _ = njaluk_browser("GET", "/")
            kode_dash_tamu, sirah_dash_tamu, _ = njaluk_browser(
                "GET", "/dashboard")
            cek("regresi browser logout formulir redirect beranda publik",
                kode_metu in (302, 303)
                and sirah_metu.get("Location") == "/"
                and kode_omah == 200
                and kode_dash_tamu in (302, 303)
                and "/laras/mlebu" in sirah_dash_tamu.get("Location", ""),
                f"metu={kode_metu} omah={kode_omah} dash={kode_dash_tamu}")
            for bali in ("", "?bali=https://ala.example",
                         "?bali=//ala.example"):
                _, _, isi_login = njaluk_browser(
                    "GET", "/laras/mlebu" + bali)
                kode_login2, sirah_login2, _ = njaluk_browser(
                    "POST", "/laras/mlebu" + bali,
                    {"tandha_csrf": tandha_formulir(isi_login) or "",
                     "jeneng": "admin",
                     "sandi": "sandi-admin-contoh", "kode_totp": ""})
                kode_dash2, _, isi_dash2 = njaluk_browser(
                    "GET", "/dashboard")
                cek(f"regresi browser login bali {bali or '(kosong)'}"
                    " redirect dashboard",
                    kode_login2 in (302, 303)
                    and sirah_login2.get("Location") == "/dashboard"
                    and kode_dash2 == 200 and "Dashboard" in isi_dash2,
                    f"kode={kode_login2} "
                    f"location={sirah_login2.get('Location')}")
                njaluk_browser(
                    "POST", "/laras/metu",
                    {"tandha_csrf": tandha_formulir(isi_dash2) or ""})
            njaluk_browser("GET", "/laras/mlebu")
            panjaluk_json = urllib.request.Request(
                basis + "/laras/mlebu",
                data=json.dumps(
                    {"jeneng": "admin",
                     "sandi": "sandi-admin-contoh"}).encode(),
                method="POST")
            panjaluk_json.add_header("Content-Type", "application/json")
            panjaluk_json.add_header("Accept", "application/json")
            panjaluk_json.add_header(
                "X-Tandha-CSRF", kuki_jar("laras_csrf_tamu") or "")
            with pembuka.open(panjaluk_json, timeout=15) as wangsulan:
                kode_json = wangsulan.status
                isi_json = wangsulan.read().decode("utf-8", "replace")
            cek("regresi API login JSON eksplisit tetap JSON",
                kode_json == 200
                and json.loads(isi_json).get("sapa") == "admin",
                isi_json[:300])
            metu = mandhegake(proses, signal.SIGTERM)
            cek("regresi binari produksi tanpa argumen GET / 200 SIGTERM",
                kode == 200 and hidup
                and "http://127.0.0.1:8767/" in metu
                and "403 sebab=csrf-sesi" in metu
                and "403 sebab=asal" in metu
                and port_bebas_tunggu(8767),
                f"kode={kode} hidup={hidup}\n{metu}")
            # Port sibuk: galat jelas, URL tidak dicetak.
            penahan = socket.socket()
            penahan.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            penahan.bind(("127.0.0.1", 8767))
            penahan.listen(1)
            try:
                r = jalan(J + ["laras", "mlaku"], cwd=contoh, timeout=600)
            finally:
                penahan.close()
            cek("regresi mlaku port sibuk galat jelas tanpa URL",
                r.returncode != 0
                and "http://127.0.0.1:8767/" not in r.stdout
                and ("ora bisa miwiti" in r.stderr
                     or "ora bisa ngrungokake" in r.stderr),
                r.stdout + r.stderr)
            # Proyek baru persis perintah pengguna.
            r = jalan(J + ["laras", "gawe", "situsku"], cwd=td)
            situsku = td / "situsku"
            cek("regresi gawe situsku",
                r.returncode == 0 and (situsku / "inti.jowo").is_file(),
                r.stdout + r.stderr)
            r = jalan(J + ["laras", "priksa"], cwd=situsku, timeout=600)
            cek("regresi situsku priksa lolos", r.returncode == 0,
                r.stdout + r.stderr)
            proses = miwiti_server(J + ["laras", "mlaku"], situsku)
            kode, isi = tunggu_server(proses)
            hidup = proses.poll() is None
            metu = mandhegake(proses, signal.SIGINT)
            cek("regresi situsku mlaku GET / 200 hidup sampai SIGINT",
                kode == 200 and hidup and "situsku" in isi
                and "http://127.0.0.1:8767/" in metu
                and "prentah ora dikenal" not in metu
                and port_bebas_tunggu(8767),
                f"kode={kode} hidup={hidup}\n{metu}")
            for perintah in ["migrasi", "seed"]:
                r = jalan(J + ["laras", perintah], cwd=situsku,
                          timeout=600)
                cek(f"regresi situsku {perintah}",
                    r.returncode == 0 and "rampung" in r.stdout,
                    r.stdout + r.stderr)

        # --- IDE unit logika/data ---
        for rel in ["rute", "pangolah", "model", "migrasi", "cithakan",
                    "ajeg"]:
            (proyek / rel).mkdir(exist_ok=True)
        (proyek / "cithakan/omah.cithakan").write_text("<h1>omah</h1>\n",
                                                      encoding="utf-8")
        unit = td / "unit_laras_ide.jowo"
        unit.write_text(
            f'nganggo "{IDE}/src/logika.jowo" dadi logika\n'
            f'nganggo "{IDE}/src/data.jowo" dadi data_editor\n'
            f'nulis logika.oyod_laras("{proyek}/rute/web.jowo", "")\n'
            f'nulis logika.oyod_laras("{proyek}/cithakan/omah.cithakan", "")\n'
            f'nulis logika.oyod_laras("{kosong}/program.jowo", "{kosong}")\n'
            f'nulis logika.url_laras("{proyek}")\n'
            'nulis logika.iku_berkas_laras("/a/laras.konfig"), '
            'logika.iku_berkas_laras("/a/omah.cithakan"), '
            'logika.iku_berkas_laras("/a/program.exe")\n'
            f'kanggo dalan ing logika.daftar_berkas_proyek("{proyek}"):\n'
            '    nulis dalan\n'
            'nulis dawa(logika.perintah_kode()), dawa(logika.perintah_label())\n'
            'kanggo b ing data_editor.cithakan_laras_berkas():\n'
            '    nulis b, dawa(data_editor.cithakan_laras_isi('
            'salinan(b), "laras-anyar"))\n', encoding="utf-8")
        r = jalan([str(BOOTSTRAP), str(unit)], cwd=td)
        metu = r.stdout
        cek("IDE unit oyod Laras saka rute + cithakan",
            r.returncode == 0 and metu.count(str(proyek)) >= 2,
            metu + r.stderr)
        cek("IDE unit URL Laras gawan + iku_berkas_laras",
            "http://127.0.0.1:8767/" in metu
            and "true true false" in metu, metu)
        for rel in ["laras.konfig", "inti.jowo", "rute/web.jowo",
                    "pangolah/barang.jowo", "model/pangguna.jowo",
                    "migrasi/0001_gawe_tabel_pangguna.jowo",
                    "cithakan/omah.cithakan", "ajeg/gaya.css"]:
            cek(f"IDE Ctrl+P daftar memuat {rel}",
                f"{proyek}/{rel}" in metu, metu)
        cek("IDE Ctrl+P asil/ hasil bangun dilewati",
            f"{proyek}/asil/tokoku" not in metu, metu)
        cek("IDE perintah kode/label sejajar",
            any(len(b.split()) == 2 and b.split()[0].isdigit()
                and b.split()[0] == b.split()[1]
                for b in metu.splitlines()), metu)
        for rel in berkas_cithakan:
            cek(f"IDE cithakan Laras {rel} isi ora kosong",
                any(b.startswith(rel + " ")
                    and int(b.rsplit(" ", 1)[1]) > 0
                    for b in metu.splitlines()), metu)

        # Kompile source IDE utuh (aksi/logika/data Laras).
        editor = td / "jowo-editor"
        r = jalan([str(BOOTSTRAP), "--backend=asli",
                   str(IDE / "inti.jowo"), "-o", str(editor)],
                  cwd=IDE, timeout=600)
        cek("kompile IDE inti.jowo backend asli",
            r.returncode == 0 and editor.is_file()
            and mesin_elf(editor) in (62, 183),
            (r.stdout + r.stderr).strip()[:400])

    return ringkesan()


def ringkesan():
    print(f"\nCLI Laras + IDE Laras: {lulus} lulus, {len(gagal)} gagal")
    for g in gagal:
        print(f"  GAGAL: {g}")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
