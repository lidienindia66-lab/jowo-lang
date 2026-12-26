#!/usr/bin/env python3
"""Suite dependensi/registry paket Jowo v0.45.0.

Membuktikan registry direktori lokal dan HTTP statis lokal
(python http.server), tambah/hapus/pasang/daftar/terbit,
semver dan syarat versi (persis/^/~, pilihan tertinggi,
downgrade berlian, konflik), hash isi SHA-256 terverifikasi,
jowo.kunci diperluas (sumber+versi+hash), impor paket.<jeneng>
yang benar-benar dikompile, gerbang privat paket, luring dari
cache, serta penolakan traversal/symlink/hash rusak/nama paket
jahat. Tidak ada registry internet publik: semua sumber
ditentukan uji ini sendiri.

Jalankan: python3 uji/registry_045_e2e.py [jalur-jowo-baru]
Binari jowo harus dibangun dari sumber v0.45.0 (proyek.jowo
baru) dan punya pustaka/ di sampingnya atau JOWO_PUSTAKA
menunjuk pustaka repo. Semua perintah paket lewat CLI nyata
`jowo paket ...` (hook cli.jowo); uji gagal jelas bila hook
belum terpasang, tanpa harness pengganti.
"""
import hashlib
import http.server
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
    or Path.home() / "workspace/jowo-release-work-0.45.0/binari/jowo").resolve()
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""),
           JOWO_PUSTAKA=str(OYOD / "pustaka"))
GAGAL = []
CACAH = 0
PAKET = []  # perintah awalan untuk jowo paket


def priksa(nama, ok, ket=""):
    global CACAH
    CACAH += 1
    print(("OK  " if ok else "GAGAL ") + nama + ("" if ok else "  " + str(ket)[:600]))
    if not ok:
        GAGAL.append(nama)


def jalan(cmd, cwd=None, timeout=180):
    try:
        return subprocess.run([str(x) for x in cmd], capture_output=True,
                              text=True, env=ENV, cwd=cwd, timeout=timeout)
    except subprocess.TimeoutExpired as e:
        return subprocess.CompletedProcess(cmd, 124, e.stdout or "", "timeout")


def tulis(wadah, nama, isi):
    p = Path(wadah) / nama
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(isi, bytes):
        p.write_bytes(isi)
    else:
        p.write_text(isi, encoding="utf-8")
    return p


def paket(*args, cwd=None):
    return jalan(PAKET + list(args), cwd=cwd)


def hash_isi(wadah):
    """Hash isi paket persis proyek.proyek_hash_isi."""
    oyod = Path(wadah)
    rels = []
    for p in oyod.rglob("*"):
        rel = p.relative_to(oyod).as_posix()
        if rel.split("/")[0] in (".jowo-paket", "asil", ".git") or rel == "jowo.kunci":
            continue
        if p.is_file() and not p.is_symlink():
            rels.append(rel)
    h = hashlib.sha256()
    for rel in sorted(rels):
        data = (oyod / rel).read_bytes()
        h.update(f"{rel}\n{hashlib.sha256(data).hexdigest()} {len(data)}\n".encode())
    return h.hexdigest()


def gawe_paket(wadah, jeneng, versi, utama_isi, dependensi=(), berkas_extra=None):
    baris = [f"jeneng = {jeneng}", f"versi = {versi}", "utama = utama.jowo"]
    for dep_jeneng, nilai in dependensi:
        baris.append(f"paket.{dep_jeneng} = {nilai}")
    tulis(wadah, "jowo.proyek", "\n".join(baris) + "\n")
    tulis(wadah, "utama.jowo", utama_isi)
    for nama, isi in (berkas_extra or {}).items():
        tulis(wadah, nama, isi)
    return Path(wadah)


def gawe_aplikasi(wadah, utama_isi, baris_extra=()):
    baris = ["jeneng = aplikasi", "versi = 0.1.0", "utama = utama.jowo"]
    baris.extend(baris_extra)
    tulis(wadah, "jowo.proyek", "\n".join(baris) + "\n")
    tulis(wadah, "utama.jowo", utama_isi)
    return Path(wadah)


def kompile_jalan(wadah, sumber="utama.jowo", binari="aplikasi-bin"):
    r = jalan([JOWO, sumber, "-o", binari], cwd=wadah)
    if r.returncode != 0:
        return r, None
    return r, jalan([Path(wadah) / binari], cwd=wadah, timeout=30)


def main():
    global PAKET
    priksa("jowo ada", JOWO.is_file(), str(JOWO))
    if not JOWO.is_file():
        print(f"HASIL: {CACAH - len(GAGAL)}/{CACAH} lulus")
        return 1
    wadah = Path(tempfile.mkdtemp(prefix="jowo-registry-045-"))
    try:
        # Perintah paket wajib lewat CLI nyata jowo paket.
        r = jalan([JOWO, "paket", "--help"], timeout=60)
        priksa("hook CLI jowo paket terpasang",
               r.returncode == 0 and "jowo paket tambah" in r.stdout
               and "ora ana registry" in r.stdout,
               r.stdout + r.stderr)
        if GAGAL:
            print(f"HASIL: {CACAH - len(GAGAL)}/{CACAH} lulus")
            return 1
        PAKET = [JOWO, "paket"]
        # Bantuan utama juga menyebut jowo paket.
        r = jalan([JOWO, "--help"], timeout=60)
        priksa("jowo --help menyebut jowo paket",
               r.returncode == 0 and "jowo paket tambah/hapus/pasang/daftar/terbit" in r.stdout,
               r.stdout + r.stderr)

        # --- Terbit dan pasang direktori lokal -------------------
        itungan = gawe_paket(
            wadah / "sumber/itungan", "itungan", "0.2.0",
            'publik tetep VERSI: tulisan = "0.2.0"\n'
            "fungsi rahasia() -> utuh:\n    mbalekake 0\n"
            "publik fungsi tambah(a: utuh, b: utuh) -> utuh:\n"
            "    mbalekake a + b + rahasia()\n")
        registry = wadah / "registry"
        r = paket("terbit", itungan, registry)
        priksa("terbit direktori lokal", r.returncode == 0, r.stdout + r.stderr)
        indeks = (registry / "indeks.txt").read_text()
        priksa("indeks registry format dan hash isi",
               f"paket itungan 0.2.0 {hash_isi(itungan)}" in indeks, indeks)
        manifes = (registry / "paket/itungan/0.2.0/manifes.txt").read_text()
        priksa("manifes registry lengkap",
               "jeneng = itungan" in manifes and "hash-isi = " in manifes
               and "berkas utama.jowo " in manifes, manifes)
        r = paket("terbit", itungan, registry)
        priksa("terbit ulang isi sama idempoten", r.returncode == 0,
               r.stdout + r.stderr)
        tulis(itungan, "utama.jowo",
              'publik tetep VERSI: tulisan = "owah"\n'
              "publik fungsi tambah(a: utuh, b: utuh) -> utuh:\n"
              "    mbalekake a + b\n")
        r = paket("terbit", itungan, registry)
        priksa("terbit ulang versi sama isi beda ditolak",
               r.returncode != 0 and "ora oleh diganti" in r.stderr,
               r.stdout + r.stderr)
        # Kembalikan isi asli untuk hash yang sudah terbit.
        gawe_paket(itungan, "itungan", "0.2.0",
                   'publik tetep VERSI: tulisan = "0.2.0"\n'
                   "fungsi rahasia() -> utuh:\n    mbalekake 0\n"
                   "publik fungsi tambah(a: utuh, b: utuh) -> utuh:\n"
                   "    mbalekake a + b + rahasia()\n")

        aplikasi = gawe_aplikasi(
            wadah / "aplikasi",
            "nganggo paket.itungan\nnulis itungan.tambah(2, 3)\nnulis itungan.VERSI\n")
        r = paket("tambah", "itungan@^0.2.0", "--saka", "../registry", cwd=aplikasi)
        priksa("tambah registry direktori lokal", r.returncode == 0,
               r.stdout + r.stderr)
        kunci = (aplikasi / "jowo.kunci").read_text()
        priksa("jowo.kunci mencatat sumber versi hash",
               "paket.itungan = 0.2.0 @ .jowo-paket/itungan-0.2.0" in kunci
               and "sumber = registry:../registry" in kunci
               and f"hash = {hash_isi(itungan)}" in kunci, kunci)
        r, run = kompile_jalan(aplikasi)
        priksa("impor paket registry dikompile dan jalan",
               run is not None and run.returncode == 0
               and run.stdout == "5\n0.2.0\n",
               (r.stdout + r.stderr) + ("" if run is None else run.stdout + run.stderr))
        tulis(aplikasi, "privat.jowo",
              "nganggo paket.itungan\nnulis itungan.rahasia()\n")
        r = jalan([JOWO, "privat.jowo", "-o", "privat-bin"], cwd=aplikasi)
        priksa("gerbang privat paket registry tetap",
               r.returncode != 0 and "privat" in (r.stdout + r.stderr),
               r.stdout + r.stderr)
        kunci_sadurunge = (aplikasi / "jowo.kunci").read_bytes()
        r = paket("pasang", cwd=aplikasi)
        priksa("pasang ulang kunci deterministik",
               r.returncode == 0
               and (aplikasi / "jowo.kunci").read_bytes() == kunci_sadurunge,
               r.stdout + r.stderr)
        r = paket("daftar", cwd=aplikasi)
        priksa("daftar menampilkan sumber dan hash apik",
               r.returncode == 0 and "itungan 0.2.0" in r.stdout
               and "registry:../registry" in r.stdout and "hash apik" in r.stdout,
               r.stdout + r.stderr)

        # Hash terpasang rusak: kompile ditolak, pasang memperbaiki.
        utama_terpasang = aplikasi / ".jowo-paket/itungan-0.2.0/utama.jowo"
        utama_terpasang.write_text(utama_terpasang.read_text() + "# owah\n")
        r = jalan([JOWO, "utama.jowo", "-o", "aplikasi-bin"], cwd=aplikasi)
        priksa("hash terpasang rusak ditolak saat kompile",
               r.returncode != 0 and "hash" in (r.stdout + r.stderr),
               r.stdout + r.stderr)
        r = paket("pasang", cwd=aplikasi)
        r2, run = kompile_jalan(aplikasi)
        priksa("pasang memperbaiki isi terpasang dari cache",
               r.returncode == 0 and run is not None and run.stdout == "5\n0.2.0\n",
               r.stdout + r.stderr)

        # --- Transitif registry ----------------------------------
        gawe_paket(wadah / "sumber/dasar", "dasar", "1.0.0",
                   "publik fungsi nilai() -> utuh:\n    mbalekake 40\n")
        gawe_paket(wadah / "sumber/ndhuwur", "ndhuwur", "1.1.0",
                   "nganggo paket.dasar\n"
                   "publik fungsi nilai() -> utuh:\n"
                   "    mbalekake dasar.nilai() + 2\n",
                   dependensi=[("dasar", "registry@^1.0.0")])
        paket("terbit", wadah / "sumber/dasar", registry)
        paket("terbit", wadah / "sumber/ndhuwur", registry)
        aplikasi2 = gawe_aplikasi(
            wadah / "aplikasi2",
            "nganggo paket.ndhuwur\nnulis ndhuwur.nilai()\n")
        r = paket("tambah", "ndhuwur@^1.0.0", "--saka", "../registry",
                  cwd=aplikasi2)
        priksa("tambah transitif registry", r.returncode == 0,
               r.stdout + r.stderr)
        priksa("transitif terpasang dan manifest ditulis ulang saudara",
               (aplikasi2 / ".jowo-paket/dasar-1.0.0/utama.jowo").is_file()
               and "../dasar-1.0.0@^1.0.0" in
               (aplikasi2 / ".jowo-paket/ndhuwur-1.1.0/jowo.proyek").read_text())
        r, run = kompile_jalan(aplikasi2)
        priksa("impor transitif dikompile dan jalan",
               run is not None and run.stdout == "42\n",
               r.stdout + r.stderr)
        kunci2 = (aplikasi2 / "jowo.kunci").read_text()
        priksa("kunci transitif memuat hash-pasang beda",
               "paket.ndhuwur = 1.1.0" in kunci2 and "hash-pasang = " in kunci2,
               kunci2)

        # --- Pilihan versi, downgrade berlian, konflik ------------
        for versi in ("1.2.9", "1.5.0", "2.0.0"):
            gawe_paket(wadah / f"sumber/alpha-{versi}", "alpha", versi,
                       f'publik tetep VERSI: tulisan = "{versi}"\n')
            paket("terbit", wadah / f"sumber/alpha-{versi}", registry)
        gawe_paket(wadah / "sumber/beta", "beta", "1.0.0",
                   "nganggo paket.alpha\n"
                   "publik fungsi versi_alpha() -> tulisan:\n"
                   "    mbalekake alpha.VERSI\n",
                   dependensi=[("alpha", "registry@~1.2.0")])
        paket("terbit", wadah / "sumber/beta", registry)
        aplikasi3 = gawe_aplikasi(
            wadah / "aplikasi3",
            "nganggo paket.alpha\nnganggo paket.beta\n"
            "nulis alpha.VERSI\nnulis beta.versi_alpha()\n",
            baris_extra=["registry = ../registry",
                         "paket.alpha = registry@^1.0.0",
                         "paket.beta = registry@^1.0.0"])
        r = paket("pasang", cwd=aplikasi3)
        kunci3 = (aplikasi3 / "jowo.kunci").read_text() if r.returncode == 0 else ""
        priksa("downgrade berlian memilih versi netepi semua syarat",
               r.returncode == 0 and "paket.alpha = 1.2.9" in kunci3,
               r.stdout + r.stderr + kunci3)
        r, run = kompile_jalan(aplikasi3)
        priksa("hasil downgrade dikompile",
               run is not None and run.stdout == "1.2.9\n1.2.9\n",
               r.stdout + r.stderr)

        gawe_paket(wadah / "sumber/gamma", "gamma", "1.0.0",
                   "nganggo paket.alpha\n"
                   "publik fungsi versi_alpha() -> tulisan:\n"
                   "    mbalekake alpha.VERSI\n",
                   dependensi=[("alpha", "registry@^2.0.0")])
        paket("terbit", wadah / "sumber/gamma", registry)
        manifest3 = (aplikasi3 / "jowo.proyek").read_text()
        r = paket("tambah", "gamma@^1.0.0", cwd=aplikasi3)
        priksa("konflik versi galat jelas dan manifest kembali",
               r.returncode != 0 and "alpha" in r.stderr
               and ("syarat" in r.stderr)
               and (aplikasi3 / "jowo.proyek").read_text() == manifest3,
               r.stdout + r.stderr)

        # Syarat persis dan tilde lewat pilihan versi.
        aplikasi3b = gawe_aplikasi(
            wadah / "aplikasi3b", "nganggo paket.alpha\nnulis alpha.VERSI\n",
            baris_extra=["registry = ../registry",
                         "paket.alpha = registry@1.5.0"])
        r = paket("pasang", cwd=aplikasi3b)
        priksa("syarat persis memilih versi persis",
               r.returncode == 0
               and "paket.alpha = 1.5.0" in (aplikasi3b / "jowo.kunci").read_text(),
               r.stdout + r.stderr)

        # --anyari meng-upgrade dalam syarat, pasang biasa tidak.
        registry_anyari = wadah / "registry-anyari"
        gawe_paket(wadah / "sumber/delta-1.0.0", "delta", "1.0.0",
                   'publik tetep VERSI: tulisan = "1.0.0"\n')
        paket("terbit", wadah / "sumber/delta-1.0.0", registry_anyari)
        aplikasi_anyari = gawe_aplikasi(
            wadah / "aplikasi-anyari", "nganggo paket.delta\nnulis delta.VERSI\n")
        paket("tambah", "delta@^1.0.0", "--saka", "../registry-anyari",
              cwd=aplikasi_anyari)
        gawe_paket(wadah / "sumber/delta-1.1.0", "delta", "1.1.0",
                   'publik tetep VERSI: tulisan = "1.1.0"\n')
        paket("terbit", wadah / "sumber/delta-1.1.0", registry_anyari)
        r = paket("pasang", cwd=aplikasi_anyari)
        priksa("pasang biasa menjaga versi terkunci",
               "paket.delta = 1.0.0" in (aplikasi_anyari / "jowo.kunci").read_text(),
               r.stdout + r.stderr)
        r = paket("pasang", "--anyari", cwd=aplikasi_anyari)
        priksa("pasang --anyari memilih versi tertinggi dalam syarat",
               r.returncode == 0
               and "paket.delta = 1.1.0" in (aplikasi_anyari / "jowo.kunci").read_text(),
               r.stdout + r.stderr)

        # --- Lokal tambah/hapus, hash lokal, kunci lawas ----------
        lokal = gawe_paket(wadah / "lokal-itung", "lokal_itung", "0.3.0",
                           "publik fungsi ping() -> utuh:\n    mbalekake 7\n")
        aplikasi4 = gawe_aplikasi(
            wadah / "aplikasi4",
            "nganggo paket.lokal_itung\nnulis lokal_itung.ping()\n")
        r = paket("tambah", "lokal_itung", "../lokal-itung@^0.3.0", cwd=aplikasi4)
        kunci4 = (aplikasi4 / "jowo.kunci").read_text() if r.returncode == 0 else ""
        priksa("tambah lokal dan kunci hash lokal",
               r.returncode == 0 and "sumber = lokal" in kunci4
               and f"hash = {hash_isi(lokal)}" in kunci4,
               r.stdout + r.stderr + kunci4)
        r, run = kompile_jalan(aplikasi4)
        priksa("impor lokal dikompile", run is not None and run.stdout == "7\n",
               r.stdout + r.stderr)
        tulis(lokal, "utama.jowo",
              "publik fungsi ping() -> utuh:\n    mbalekake 8\n")
        r = jalan([JOWO, "utama.jowo", "-o", "aplikasi-bin"], cwd=aplikasi4)
        priksa("isi lokal berubah dari kunci ditolak",
               r.returncode != 0 and "jowo kunci" in (r.stdout + r.stderr),
               r.stdout + r.stderr)
        r = jalan([JOWO, "kunci"], cwd=aplikasi4)
        r2, run = kompile_jalan(aplikasi4)
        priksa("jowo kunci mengunci ulang isi lokal",
               r.returncode == 0 and run is not None and run.stdout == "8\n",
               r.stdout + r.stderr)
        # Format kunci lawas (sebelum v0.45.0) tetap dibaca.
        tulis(aplikasi4, "jowo.kunci",
              "# jowo.kunci lawas\npaket.lokal_itung = 0.3.0 @ ../lokal-itung\n")
        r, run = kompile_jalan(aplikasi4)
        priksa("format jowo.kunci lawas tetap jalan",
               run is not None and run.stdout == "8\n", r.stdout + r.stderr)
        r = paket("hapus", "lokal_itung", cwd=aplikasi4)
        priksa("hapus dependensi lokal",
               r.returncode == 0
               and "paket.lokal_itung" not in (aplikasi4 / "jowo.proyek").read_text()
               and "lokal_itung" not in (aplikasi4 / "jowo.kunci").read_text(),
               r.stdout + r.stderr)

        # Hapus registry membersihkan folder terpasang.
        r = paket("hapus", "itungan", cwd=aplikasi)
        priksa("hapus registry membersihkan terpasang dan kunci",
               r.returncode == 0
               and not (aplikasi / ".jowo-paket/itungan-0.2.0").exists()
               and "itungan" not in (aplikasi / "jowo.kunci").read_text(),
               r.stdout + r.stderr)

        # --- HTTP statis lokal + berkas biner ----------------------
        biner = bytes(range(256)) * 20
        gawe_paket(wadah / "sumber/aset", "aset", "1.0.0",
                   'publik tetep VERSI: tulisan = "1.0.0"\n',
                   berkas_extra={"data/biner.bin": biner,
                                 "cathetan.txt": "halo donya — aksara unicode\n"})
        r = paket("terbit", wadah / "sumber/aset", registry)
        priksa("terbit paket berberkas biner", r.returncode == 0,
               r.stdout + r.stderr)
        manifes_aset = (registry / "paket/aset/1.0.0/manifes.txt").read_text()
        priksa("berkas biner disimpan base64url",
               "berkas data/biner.bin " in manifes_aset
               and " base64url" in manifes_aset, manifes_aset)

        class Meneng(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *args):
                pass

        handler = lambda *a, **kw: Meneng(*a, directory=str(registry), **kw)
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        port = server.server_address[1]
        ulir = threading.Thread(target=server.serve_forever, daemon=True)
        ulir.start()
        try:
            aplikasi_http = gawe_aplikasi(
                wadah / "aplikasi-http",
                "nganggo paket.aset\nnulis aset.VERSI\n")
            r = paket("tambah", "aset@^1.0.0", "--saka",
                      f"http://127.0.0.1:{port}", cwd=aplikasi_http)
            priksa("tambah registry HTTP statis lokal", r.returncode == 0,
                   r.stdout + r.stderr)
            terpasang_biner = (aplikasi_http
                               / ".jowo-paket/aset-1.0.0/data/biner.bin")
            priksa("berkas biner HTTP terpasang persis",
                   terpasang_biner.is_file()
                   and terpasang_biner.read_bytes() == biner)
            r, run = kompile_jalan(aplikasi_http)
            priksa("impor paket HTTP dikompile",
                   run is not None and run.stdout == "1.0.0\n",
                   r.stdout + r.stderr)
        finally:
            server.shutdown()
            server.server_close()

        # Luring: server mati, folder terpasang dihapus, cache dipakai.
        shutil.rmtree(aplikasi_http / ".jowo-paket/aset-1.0.0")
        r = paket("pasang", "--luring", cwd=aplikasi_http)
        priksa("pasang luring dari cache terverifikasi",
               r.returncode == 0
               and (aplikasi_http / ".jowo-paket/aset-1.0.0/utama.jowo").is_file(),
               r.stdout + r.stderr)
        r, run = kompile_jalan(aplikasi_http)
        priksa("hasil luring dikompile",
               run is not None and run.stdout == "1.0.0\n", r.stdout + r.stderr)

        # Luring tanpa cache: galat jelas, bukan crash, manifest kembali.
        aplikasi_mati = gawe_aplikasi(
            wadah / "aplikasi-mati", "nganggo paket.aset\nnulis aset.VERSI\n")
        manifest_mati = (aplikasi_mati / "jowo.proyek").read_text()
        r = paket("tambah", "aset@^1.0.0", "--saka",
                  f"http://127.0.0.1:{port}", cwd=aplikasi_mati)
        priksa("registry mati galat jelas dan manifest kembali",
               r.returncode == 1 and "galat paket" in r.stderr
               and (aplikasi_mati / "jowo.proyek").read_text() == manifest_mati
               and not (aplikasi_mati / "jowo.kunci").exists(),
               r.stdout + r.stderr)

        # --- Keamanan ----------------------------------------------
        # Hash isi registry rusak.
        registry_rusak = wadah / "registry-rusak"
        shutil.copytree(registry, registry_rusak)
        isi_rusak = registry_rusak / "paket/itungan/0.2.0/isi/utama.jowo"
        isi_rusak.write_text(isi_rusak.read_text().replace("0.2.0", "0.2.9"))
        aplikasi_rusak = gawe_aplikasi(
            wadah / "aplikasi-rusak",
            "nganggo paket.itungan\nnulis itungan.VERSI\n")
        r = paket("tambah", "itungan@^0.2.0", "--saka", "../registry-rusak",
                  cwd=aplikasi_rusak)
        priksa("hash berkas registry rusak ditolak, tidak terpasang",
               r.returncode != 0 and "hash" in r.stderr
               and not (aplikasi_rusak / ".jowo-paket/itungan-0.2.0").exists(),
               r.stdout + r.stderr)

        # Manifes traversal buatan tangan.
        registry_jahat = wadah / "registry-jahat"
        tulis(registry_jahat, "indeks.txt",
              "paket jahat 1.0.0 " + "0" * 64 + "\n")
        tulis(registry_jahat, "paket/jahat/1.0.0/manifes.txt",
              "jeneng = jahat\nversi = 1.0.0\nutama = utama.jowo\n"
              "hash-isi = " + "0" * 64 + "\n"
              "berkas jowo.proyek " + "0" * 64 + " 10 teks\n"
              "berkas utama.jowo " + "0" * 64 + " 10 teks\n"
              "berkas ../metu.jowo " + "0" * 64 + " 10 teks\n")
        aplikasi_jahat = gawe_aplikasi(
            wadah / "aplikasi-jahat", "nganggo paket.jahat\nnulis 1\n")
        r = paket("tambah", "jahat@^1.0.0", "--saka", "../registry-jahat",
                  cwd=aplikasi_jahat)
        priksa("traversal manifes ditolak",
               r.returncode != 0 and "ora oleh" in r.stderr
               and not (wadah / "metu.jowo").exists()
               and not (aplikasi_jahat / ".jowo-paket/metu.jowo").exists(),
               r.stdout + r.stderr)

        # Nama paket jahat di indeks dan di perintah tambah.
        tulis(registry_jahat, "indeks.txt",
              "paket ../jahat 1.0.0 " + "0" * 64 + "\n")
        r = paket("tambah", "jahat@^1.0.0", "--saka", "../registry-jahat",
                  cwd=aplikasi_jahat)
        priksa("nama paket jahat di indeks ditolak",
               r.returncode != 0 and "ora oleh" in r.stderr,
               r.stdout + r.stderr)
        r = paket("tambah", "../jahat@^1.0.0", "--saka", "../registry",
                  cwd=aplikasi_jahat)
        priksa("nama paket jahat di tambah ditolak",
               r.returncode != 0 and "ora oleh" in r.stderr,
               r.stdout + r.stderr)

        # Symlink di isi registry dan di paket lokal saat terbit.
        registry_tautan = wadah / "registry-tautan"
        shutil.copytree(registry, registry_tautan)
        tautan = registry_tautan / "paket/itungan/0.2.0/isi/utama.jowo"
        tautan.unlink()
        tautan.symlink_to("/etc/hostname")
        aplikasi_tautan = gawe_aplikasi(
            wadah / "aplikasi-tautan",
            "nganggo paket.itungan\nnulis itungan.VERSI\n")
        r = paket("tambah", "itungan@^0.2.0", "--saka", "../registry-tautan",
                  cwd=aplikasi_tautan)
        priksa("symlink isi registry ditolak",
               r.returncode != 0 and "tautan" in r.stderr,
               r.stdout + r.stderr)
        paket_tautan = gawe_paket(wadah / "sumber/tautan", "tautan", "1.0.0",
                                  "publik fungsi x() -> utuh:\n    mbalekake 1\n")
        (paket_tautan / "sambungan.jowo").symlink_to("/etc/hostname")
        r = paket("terbit", paket_tautan, wadah / "registry-anyar")
        priksa("symlink paket lokal ditolak saat terbit",
               r.returncode != 0 and "tautan" in r.stderr,
               r.stdout + r.stderr)

        # Registry bernama dan paket lokal dalam proyek berdependensi
        # registry (konfigurasi registry dari oyod proyek).
        aplikasi_jeneng = gawe_aplikasi(
            wadah / "aplikasi-jeneng",
            "nganggo paket.itungan\nnulis itungan.tambah(1, 1)\n",
            baris_extra=["registry.sumberku = ../registry",
                         "paket.itungan = registry:sumberku@^0.2.0"])
        r = paket("pasang", cwd=aplikasi_jeneng)
        r2, run = kompile_jalan(aplikasi_jeneng)
        priksa("registry bernama jalan",
               r.returncode == 0 and run is not None and run.stdout == "2\n",
               r.stdout + r.stderr)

        aplikasi_lib = gawe_aplikasi(
            wadah / "aplikasi-lib",
            "nganggo paket.lib\nnulis lib.jumlah()\n",
            baris_extra=["registry = ../registry",
                         "paket.lib = ./lib@^0.1.0"])
        gawe_paket(aplikasi_lib / "lib", "lib", "0.1.0",
                   "nganggo paket.itungan\n"
                   "publik fungsi jumlah() -> utuh:\n"
                   "    mbalekake itungan.tambah(20, 22)\n",
                   dependensi=[("itungan", "registry@^0.2.0")])
        r = paket("pasang", cwd=aplikasi_lib)
        r2, run = kompile_jalan(aplikasi_lib)
        priksa("paket lokal dalam proyek berdependensi registry",
               r.returncode == 0 and run is not None and run.stdout == "42\n",
               r.stdout + r.stderr + r2.stdout + r2.stderr)

        # Dependensi registry belum dipasang: galat impor menyebut pasang.
        aplikasi_durung = gawe_aplikasi(
            wadah / "aplikasi-durung",
            "nganggo paket.itungan\nnulis itungan.VERSI\n",
            baris_extra=["registry = ../registry",
                         "paket.itungan = registry@^0.2.0"])
        r = jalan([JOWO, "utama.jowo", "-o", "aplikasi-bin"], cwd=aplikasi_durung)
        priksa("belum dipasang galat impor menyebut jowo paket pasang",
               r.returncode != 0
               and "durung-dipasang-lakokake-jowo-paket-pasang" in (r.stdout + r.stderr),
               r.stdout + r.stderr)
    finally:
        if not GAGAL:
            shutil.rmtree(wadah, ignore_errors=True)
        else:
            print(f"wadah uji ditinggalake kanggo dipriksa: {wadah}")
    print(f"HASIL: {CACAH - len(GAGAL)}/{CACAH} lulus")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
