#!/usr/bin/env python3
"""Migrasi proyek Jawascript/Wojo lama menjadi Jowo v0.2.0.

Jowo hanya membaca layang `.jowo` dan berkas `jowo.proyek`;
`.jawa`, `wojo.proyek` (Wojo v0.1.x), `jawa.proyek`, dan
`jawac.proyek` ditolak kompiler dengan pesan yang menyebut alat ini.
Alat ini yang mengerjakan migrasinya:

    python3 piranti/migrasi-jowo.py <folder-atau-berkas> [...]
    python3 piranti/migrasi-jowo.py --dry-run <folder>
    python3 piranti/migrasi-jowo.py --hapus-lama <folder>

Yang diubah:
- Setiap `*.jawa` menjadi `*.jowo` di folder yang sama (folder
  ditelusuri rekursif; `target/`, `.git/`, `__pycache__/` dilewati,
  symlink tidak diikuti dan berkas symlink yang relevan ditolak).
- `wojo.proyek`/`jawa.proyek`/`jawac.proyek` menjadi `jowo.proyek`,
  dan baris `utama = ....jawa` di dalamnya menjadi `.jowo`.
- Berkas `.jowo` dan `jowo.proyek` yang SUDAH ada diperbarui di
  tempat bila masih memuat rujukan lama (env/API/impor `.jawa`/
  `utama = ....jawa`); yang sudah bersih tidak disentuh.
- Rujukan impor kutip di dalam kode: `nganggo "modul/alat.jawa"`
  menjadi `nganggo "modul/alat.jowo"`. Impor nama polos
  (`nganggo hitung`) dan paket (`toko/utama.jawa`) tidak perlu
  diubah teksnya — berkasnya saja yang berganti nama.
- Nama yang memang berganti di Jowo dan bisa muncul di kode pengguna:
  variabel lingkungan yang dikenal `JAWA_*`/`WOJO_*` menjadi
  `JOWO_*`, `BROWSER_JAWA_*`/`BROWSER_WOJO_*` menjadi
  `BROWSER_JOWO_*`, bentuk contoh resmi `*_JAWA`/`*_WOJO` yang
  dikenal menjadi `*_JOWO`, dan API `gui.warnani_jawascript`/
  `gui.warnani_wojo` menjadi `gui.warnani_jowo`.

Yang SENGAJA tidak diubah: sintaks dan kata kunci (memang sama),
tulisan dan komentar lain (termasuk kata "jawa"/"wojo" di dalam
teks), kelas CSS `wojo-*`/`jawa-*`/`jawac-*` (tetap jalan sebagai
alias runtime), nama env yang tidak dikenal, dan berkas data.
Kode yang sangat lama (kata kunci `ayo`/`kriya` pra-v0.15.0) urusan
`piranti/migrasi-tembung-kunci.py`, jalankan sesudah alat ini.

Aman secara rancangan:
- Seluruh rencana diperiksa dulu. Satu saja tujuan sudah ada
  (misalnya `utama.jowo` sudah ada di samping `utama.jawa`), tujuan
  ganda, berkas bukan UTF-8, atau symlink: SELURUH jalan ditolak,
  tidak ada satu berkas pun ditulis, keluar kode 1. Tidak pernah
  menimpa berkas lain; pembaruan di tempat ditulis atomik
  (berkas sementara di folder yang sama lalu diganti nama) dan
  isi aslinya dipulihkan bila tulisan lain gagal di tengah jalan.
- Berkas lama TIDAK dihapus secara bawaan, supaya bisa dibandingkan
  dan dibatalkan; `--hapus-lama` menghapusnya sesudah semua tulisan
  berhasil (berkas yang diperbarui di tempat tidak dihapus).
  `--dry-run` hanya mencetak rencananya.
- Menjalankan dua kali tidak menimpa hasil pertama: jalan kedua
  menolak karena tujuan sudah ada (bila berkas lama masih disimpan)
  atau tidak menemukan apa pun yang perlu dimigrasi.
"""
import os
import re
import stat
import sys
import tempfile
from pathlib import Path

LEWATI = {"target", ".git", "__pycache__"}
PROYEK_LAMA = ("wojo.proyek", "jawa.proyek", "jawac.proyek")
# Akhiran variabel lingkungan resmi yang dikenal; yang tidak dikenal
# tidak ditebak. JAWA_<akhiran> dan WOJO_<akhiran> -> JOWO_<akhiran>.
ENV_AKHIRAN = [
    "BIN", "CACHE", "DALAN", "PUSTAKA", "TANPA_CACHE", "DATABASE_URL",
    "LIBPQ", "BERKAS_GAYA", "BERKAS_PANGATURAN", "FOLDER_UNDUHAN",
    "EDITOR_WATES", "WEBKIT_RENDER", "UJI_CLIPBOARD",
    "UJI_POSTGRES_BIN", "ORA_ANA_BABAR_PISAN",
]
# BROWSER_JAWA_<x>/BROWSER_WOJO_<x> -> BROWSER_JOWO_<x>.
ENV_BROWSER_AKHIRAN = ["BIN", "URL"]
# Bentuk contoh resmi <awalan>_JAWA/<awalan>_WOJO -> <awalan>_JOWO
# (contoh backend_lengkap dan layanan_aman).
ENV_CONTOH_AWALAN = [
    "DATA", "STATIS", "PANYIMPEN", "UNGGAHAN", "ALAMAT",
    "SERTIFIKAT", "KUNCI",
]
IMPOR_KUTIP = re.compile(r'^(\s*nganggo\s+")([^"\n]+)\.jawa(")', re.MULTILINE)
UTAMA_PROYEK = re.compile(r'^(\s*utama\s*=\s*\S+)\.jawa(\s*)$', re.MULTILINE)
# Hanya API resmi lewat modul gui; fungsi pengguna bernama sama
# (fungsi warnani_wojo sendiri) tidak disentuh.
API_LAMA = re.compile(r"\bgui\.warnani_(?:jawascript|wojo)\b")


def _peta_env():
    peta = {}
    for akhiran in ENV_AKHIRAN:
        for lama in ("JAWA", "WOJO"):
            peta[f"{lama}_{akhiran}"] = f"JOWO_{akhiran}"
    for akhiran in ENV_BROWSER_AKHIRAN:
        for lama in ("JAWA", "WOJO"):
            peta[f"BROWSER_{lama}_{akhiran}"] = f"BROWSER_JOWO_{akhiran}"
    for awalan in ENV_CONTOH_AWALAN:
        for lama in ("JAWA", "WOJO"):
            peta[f"{awalan}_{lama}"] = f"{awalan}_JOWO"
    return peta


ENV_LAMA = _peta_env()
# Satu pola untuk semua nama dikenal, terpanjang dulu supaya
# BROWSER_WOJO_URL tidak tertangkap sebagian; batas kata menjaga
# nama yang lebih panjang (WOJO_BIN_KU) tidak ikut berubah.
ENV_POLA = re.compile(
    r"\b(?:" + "|".join(sorted(map(re.escape, ENV_LAMA),
                                 key=len, reverse=True)) + r")\b")


def ubah_kode(teks):
    teks, _ = IMPOR_KUTIP.subn(r"\1\2.jowo\3", teks)
    teks = API_LAMA.sub("gui.warnani_jowo", teks)
    teks = ENV_POLA.sub(lambda m: ENV_LAMA[m.group(0)], teks)
    return teks


def ubah_proyek(teks):
    return UTAMA_PROYEK.sub(r"\1.jowo\2", teks)


def _relevan(p):
    return (p.suffix in (".jawa", ".jowo") or p.name in PROYEK_LAMA
            or p.name == "jowo.proyek")


def _calon(p):
    """(tujuan, jenis) untuk berkas relevan; tujuan == p berarti
    pembaruan di tempat (hanya masuk rencana bila isinya berubah)."""
    if p.suffix == ".jawa":
        return p.with_suffix(".jowo"), "kode"
    if p.name in PROYEK_LAMA:
        return p.with_name("jowo.proyek"), "proyek"
    if p.name == "jowo.proyek":
        return p, "proyek-di-tempat"
    return p, "kode-di-tempat"  # .jowo


def kumpulkan(jalur, galat):
    """Daftar (sumber, tujuan, jenis) calon dari satu argumen."""
    hasil = []
    if jalur.is_symlink():
        galat.append(f"{jalur}: symlink ditolak; migrasikan berkas aslinya")
        return hasil
    if jalur.is_file():
        if _relevan(jalur):
            tujuan, jenis = _calon(jalur)
            hasil.append((jalur, tujuan, jenis))
        else:
            galat.append(f"{jalur}: bukan berkas .jawa/.jowo atau berkas proyek")
        return hasil
    if not jalur.is_dir():
        galat.append(f"{jalur}: tidak ketemu")
        return hasil
    for oyod, wadhah, berkas in os.walk(jalur, followlinks=False):
        oyod = Path(oyod)
        # Folder lewati dan symlink folder tidak ditelusuri; symlink
        # folder yang namanya relevan tetap dilaporkan, bukan diikuti.
        tetap = []
        for nama in sorted(wadhah):
            p = oyod / nama
            if nama in LEWATI:
                continue
            if p.is_symlink():
                if _relevan(p):
                    galat.append(f"{p}: symlink ditolak; migrasikan berkas aslinya")
                continue
            tetap.append(nama)
        wadhah[:] = tetap
        for nama in sorted(berkas):
            p = oyod / nama
            if not _relevan(p):
                continue
            if p.is_symlink():
                galat.append(f"{p}: symlink ditolak; migrasikan berkas aslinya")
                continue
            tujuan, jenis = _calon(p)
            hasil.append((p, tujuan, jenis))
    return hasil


def _tulis_baru(tujuan, data, mode):
    # "xb": tujuan yang muncul di tengah jalan pun tidak ditimpa.
    with open(tujuan, "xb") as f:
        f.write(data)
    os.chmod(tujuan, mode)


def _tulis_di_tempat(jalur, data, mode):
    # Atomik: berkas sementara di folder yang sama, lalu ganti nama;
    # pembaca tidak pernah melihat isi setengah tertulis.
    fd, sementara = tempfile.mkstemp(dir=jalur.parent,
                                     prefix=".migrasi-jowo-")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.chmod(sementara, mode)
        os.replace(sementara, jalur)
    except BaseException:
        try:
            os.unlink(sementara)
        except OSError:
            pass
        raise


def main(argv):
    kering = "--dry-run" in argv
    hapus = "--hapus-lama" in argv
    arg = [a for a in argv if a not in ("--dry-run", "--hapus-lama")]
    if not arg or any(a.startswith("-") for a in arg):
        print(__doc__, file=sys.stderr)
        return 2

    galat, calon, terlihat = [], [], set()
    for a in arg:
        for sumber, tujuan, jenis in kumpulkan(Path(a), galat):
            kunci = os.path.abspath(sumber)
            if kunci in terlihat:
                continue
            terlihat.add(kunci)
            calon.append((sumber, tujuan, jenis))

    # Periksa semuanya dulu: satu masalah menolak seluruh jalan.
    # Rencana akhir hanya memuat yang benar-benar berubah; berkas
    # .jowo/jowo.proyek yang sudah bersih dilewati diam-diam.
    rencana = []  # (sumber, tujuan, jenis, data_baru, data_asli, mode)
    tujuan_semua = {}
    for sumber, tujuan, jenis in calon:
        try:
            data_asli = sumber.read_bytes()
            mode = stat.S_IMODE(sumber.stat().st_mode)
        except OSError as e:
            galat.append(f"{sumber}: tidak bisa dibaca: {e}")
            continue
        try:
            teks = data_asli.decode("utf-8")
        except UnicodeDecodeError:
            galat.append(f"{sumber}: bukan UTF-8 yang sah")
            continue
        baru = (ubah_proyek(teks) if jenis.startswith("proyek")
                else ubah_kode(teks))
        if tujuan == sumber and baru == teks:
            continue  # sudah Jowo bersih; tidak disentuh
        if tujuan != sumber:
            kunci_tujuan = os.path.abspath(tujuan)
            # casefold: di berkas sistem tak peka huruf besar/kecil
            # (Windows/macOS) A.jowo dan a.jowo adalah tujuan sama.
            kunci_lipat = kunci_tujuan.casefold()
            if kunci_lipat in tujuan_semua:
                galat.append(
                    f"{tujuan}: tujuan ganda (juga dari "
                    f"{tujuan_semua[kunci_lipat]}); periksa berkas proyek "
                    f"lama yang berlebih")
            tujuan_semua[kunci_lipat] = sumber
            if tujuan.exists() or tujuan.is_symlink():
                galat.append(f"{tujuan}: sudah ada; migrasi tidak menimpa "
                             f"(periksa/singkirkan dulu, lalu jalankan lagi)")
        rencana.append((sumber, tujuan, jenis,
                        baru.encode("utf-8"), data_asli, mode))

    if galat:
        for g in galat:
            print(f"GALAT: {g}", file=sys.stderr)
        print("migrasi ditolak: tidak ada berkas yang ditulis", file=sys.stderr)
        return 1
    if not rencana:
        print("tidak ada berkas lama atau rujukan lama yang ditemukan; "
              "sudah Jowo", file=sys.stderr)
        return 1

    for sumber, tujuan, jenis, *_ in rencana:
        awalan = "rencana: " if kering else ""
        if tujuan == sumber:
            print(f"{awalan}{sumber} (diperbarui di tempat)")
        else:
            print(f"{awalan}{sumber} -> {tujuan}")
    if kering:
        print(f"dry-run: {len(rencana)} berkas, tidak ada yang ditulis")
        return 0

    ditulis_baru, diperbarui = [], []
    try:
        for sumber, tujuan, jenis, data_baru, data_asli, mode in rencana:
            if tujuan == sumber:
                _tulis_di_tempat(sumber, data_baru, mode)
                diperbarui.append((sumber, data_asli, mode))
            else:
                _tulis_baru(tujuan, data_baru, mode)
                ditulis_baru.append(tujuan)
    except OSError as e:
        # Pulihkan pembaruan di tempat dan singkirkan berkas baru
        # yang sudah terlanjur ditulis: jalan gagal = tidak berubah.
        for jalur, data_asli, mode in diperbarui:
            try:
                _tulis_di_tempat(jalur, data_asli, mode)
            except OSError:
                pass
        for tujuan in ditulis_baru:
            try:
                tujuan.unlink()
            except OSError:
                pass
        print(f"GALAT: gagal menulis di tengah jalan: {e}", file=sys.stderr)
        print("semua tulisan dibatalkan; berkas lama tidak dihapus",
              file=sys.stderr)
        return 1

    if hapus:
        for sumber, tujuan, *_ in rencana:
            if tujuan != sumber:
                sumber.unlink()
        print(f"migrasi selesai: {len(rencana)} berkas, berkas lama dihapus")
    else:
        print(f"migrasi selesai: {len(rencana)} berkas; berkas lama "
              f"DISIMPAN (hapus sendiri sesudah diperiksa, atau ulangi "
              f"dari salinan dengan --hapus-lama)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
