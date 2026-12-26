#!/usr/bin/env python3
"""E2E Tahap 4B Jowo v0.12.0: priksa semantik ditulis Jowo.

Sing dibuktekake: binari pendamping `jowo-ngarep` (kompiler/ngarep.jowo
lan kanca-kancane) dikompile nganggo backend asli menyang folder
sementara kanthi PATH jebakan rustc/cargo/cc/gcc/clang/as/ld sing
gagal yen ditimbali, banjur `jowo-ngarep priksa` (bawaan: front-end +
resolver/typeck/Hansip Jowo) dibandingkan dengan binari utama
bootstrap `jowo hansip` (oracle arsip hanya bila JOWO_ORACLE
disediakan eksplisit). Ora ana beda tahap maneh: sing ditampa Hansip kudu
ditampa, sing ditolak Hansip kudu ditolak kategori Bosok lan
panggonan berkas:baris:kolom kapisan sing padha, kanthi wangun Bosok
kebak (baris kapisan stderr persis "Bosok! Kode mu bosok!", label
jinising, cuplikan + ^, Sebabe:, Ndandani:). Galat lingkungan/argumen
metu 2 tanpa Bosok. Peling bocor (wadhah ing `nalika bener`) oleh ana
ing stderr program sah; anane dibandingkan dengan binari utama.

Bagean:
1. cli: --help/--version 0.17.0 Tahap 4D, determinisme
   --ringkes/--ast/--token kaping pindho byte-padha, argumen kliru
   lan berkas ilang metu 2 tanpa Bosok, galat jinising metu 1 Bosok
   kebak, program sah metu 0, --sintaks nampa galat jinising/memori
   sing priksa bawaan nolak (bukti beda mode) nanging tetep nolak
   sintaks, --siji-berkas fragmen pustaka sah, peling bocor padha
   karo utama.
2. korpus: kabeh .jowo ing pustaka/, uji/fixtures/contoh-lama/, lan ide-jowo/ nganggo
   --siji-berkas lawan binari utama sintaks siji berkas
   `jowo rapikake --cithak` (kaya Tahap 4A), tanpa ambruk.
3. penuh: program wutuh diferensial lawan `jowo hansip`: conto
   pilihan, sintetis impor 8 modul utama + 8 jeneng lawas + alias,
   editor, hex editor, kasir yen ana ing repo, kompiler/utama.jowo
   dhewe, lan uji/fixtures/contoh-lama/galat-*.jowo sing wajib ditolak kategori lan
   panggonan kapisan padha. Tanpa pengecualian beda tahap.
4. sintetis: program cilik saben kategori (jeneng, jinising kalebu
   generik/watak/dinamis/cekelan/ngenteni/njero-FFI, memori kalebu
   two-phase/reborrow/NLL sah, modul), saben panolakan mawa kontrol
   sah padanane. Kabeh dibandhingake karo binari utama hansip
   (ditampa/ditolak + kategori + panggonan); kategori sing
   dikarepake dicathet supaya kasus pancen nglatih dalane.
5. fuzz: deterministik wiji 20261220, >=300 kasus mutasi semantik
   (ganti identifier, literal 1 -> "teks", busak fungsi,
   duplikasi &owah, ijol isian beda jinising, potong/sisip) lan
   mutasi sintaks Tahap 4A, binari utama `jowo hansip` program wutuh.
   Invarian: kode metu mung 0/1/2, tanpa sinyal/timeout, stderr
   <=8192 bita tanpa NUL/tandha panik, ditolak kategori+panggonan
   padha binari utama, ditampa binari utama uga nampa.
6. bench: wektu priksa editor, kompiler/utama.jowo, kasir/contoh
   gedhe, lan program pengimpor modul pustaka paling gedhe, 3x
   median, dicetak lawan waktu `jowo hansip` binari utama. Mung gagal yen
   timeout (wates longgar 120 dtk saben mlaku) utawa program sah
   ditolak.

Pungkasan log PATH jebakan kudu kosong. Ringkesan
"tahap4b: X/Y lulus" dicithak lan kode metu 0 mung yen kabeh lulus;
bagean sing dilewati amarga alat ilang dicithak LEWATI mawa sebabe,
dudu diam-diam lulus.

Jalankan saka oyod proyek: python3 uji/tahap4b_e2e.py [jalur-jowo]
Kanggo pangembangan, TAHAP4B_MUNG=cli,korpus,penuh,sintetis,fuzz,bench
mbatesi bagean sing dilakokake (bawaan: kabeh).
"""
import concurrent.futures
import os
import random
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
    or OYOD / "asil" / "jowo").resolve()
# Pembanding diferensial: binari utama bootstrap secara bawaan
# (utama vs ngarep, nol Rust). Oracle arsip hanya bila disediakan
# eksplisit lewat JOWO_ORACLE; tanpa itu tidak ada utama dan
# bagian diferensial tetap jalan utama-vs-ngarep.
PEMBANDING = Path(os.environ["JOWO_ORACLE"]).resolve() \
    if os.environ.get("JOWO_ORACLE") else JOWO
MUNG = {b.strip() for b in os.environ.get("TAHAP4B_MUNG", "").split(",") if b.strip()}
BOSOK = "Bosok! Kode mu bosok!"

LABEL_KATEGORI = {
    "sintakse salah": "sintaks",
    "module utawa impore salah": "modul",
    "jenenge ora ketemu": "jeneng",
    "jinisinge ora cocog": "jinising",
    "memorine mbebayani": "memori",
    "kodene ora sah": "kode",
}

CACAH = 0
GAGAL = []
LEWATI_ALAT = []    # dilewati amarga alat ilang: dudu lulus
LEWATI_OPSIONAL = []  # berkas opsional (kasir) ora ana ing repo


def cathet(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    if not kahanan:
        GAGAL.append(jeneng)
        print(f"GAGAL {jeneng}")
        if katerangan:
            for baris in str(katerangan).splitlines()[:12]:
                print(f"      {baris[:300]}")
    return kahanan


def lewati(jeneng, sebab, opsional=False):
    (LEWATI_OPSIONAL if opsional else LEWATI_ALAT).append(jeneng)
    print(f"LEWATI{' (opsional)' if opsional else ''} {jeneng}: {sebab}")


def lakokake(prentah, cwd, env, wektu=60):
    """Bali (kode_metu, stdout, stderr, detik, timeout)."""
    wiwit = time.monotonic()
    try:
        r = subprocess.run([str(p) for p in prentah], cwd=cwd, env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           timeout=wektu)
        return r.returncode, r.stdout, r.stderr, time.monotonic() - wiwit, False
    except subprocess.TimeoutExpired as e:
        return -99, e.stdout or b"", (e.stderr or b"") + b"\nTIMEOUT", \
            time.monotonic() - wiwit, True
    except OSError as e:
        return -98, b"", f"OSError: {e}".encode(), time.monotonic() - wiwit, False


def teks(bita):
    return bita.decode("utf-8", "replace")


def kategori(weton):
    m = re.search(r"Hansip nolak kodene: ([^.]+)\.", weton)
    if not m:
        return None
    return LABEL_KATEGORI.get(m.group(1).strip(), "ora-dikenal:" + m.group(1).strip())


def panggonan(weton):
    """(berkas, baris, kolom) saka baris diagnostik kapisan, utawa None."""
    m = re.search(r"(?m)^(.+?):(\d+):(\d+): ", weton)
    if not m:
        return None
    return m.group(1), int(m.group(2)), int(m.group(3))


def wangun_bosok_kebak(galat_bita):
    """Wangun panolakan kebak ing stderr: Bosok persis ing baris
    kapisan, label jinising, panggonan berkas:baris:kolom, cuplikan
    + ^, Sebabe: lan Ndandani:."""
    galat = teks(galat_bita)
    return (galat.splitlines()[:1] == [BOSOK]
            and kategori(galat) is not None
            and panggonan(galat) is not None
            and "\n  |" in galat and "^" in galat
            and "\nSebabe: " in galat
            and "\nNdandani: " in galat)


def cacah_peling(galat_bita):
    return teks(galat_bita).count("Peling Hansip")


def ringkes_galat(kode, metu, galat):
    gabung = teks(metu + galat).strip().splitlines()
    sirah = " | ".join(gabung[:3]) if gabung else "(kosong)"
    return f"rc={kode} kat={kategori(teks(metu + galat))} " \
           f"panggonan={panggonan(teks(metu + galat))} :: {sirah[:400]}"


class Lingkungan:
    def __init__(self, w):
        self.w = w
        self.jebakan = w / "jebakan"
        self.jebakan.mkdir()
        self.log_jebakan = w / "jebakan.log"
        for jeneng in ("rustc", "cargo", "cc", "gcc", "clang", "as", "ld"):
            skrip = self.jebakan / jeneng
            skrip.write_text(f"#!/bin/sh\necho {jeneng} >> {self.log_jebakan}\nexit 99\n")
            skrip.chmod(0o755)
        env = dict(os.environ)
        for k in ("JOWO_DALAN", "WOJO_PUSTAKA", "WOJO_DALAN"):
            env.pop(k, None)
        env["JOWO_PUSTAKA"] = str(OYOD / "pustaka")
        env["JOWO_CACHE"] = str(w / "cache")
        env["PATH"] = f"{self.jebakan}:/usr/bin:/bin"
        self.env = env
        self.ngarep = w / "jowo-ngarep"

    def utama_siji(self, berkas, wektu=60):
        return lakokake([PEMBANDING, "rapikake", "--cithak", berkas], self.w, self.env, wektu)

    def utama_penuh(self, berkas, wektu=90, env=None):
        return lakokake([PEMBANDING, "hansip", berkas], self.w, env or self.env, wektu)

    def front(self, berkas, extra=(), wektu=90, env=None):
        return lakokake([self.ngarep, "priksa", berkas, *extra],
                        self.w, env or self.env, wektu)

    def front_argumen(self, argumen, wektu=30):
        return lakokake([self.ngarep, *argumen], self.w, self.env, wektu)


def banding_siji(jeneng, utama, front):
    """Utama rapikake --cithak lawan front-end --siji-berkas."""
    o_kode, o_metu, o_galat, _, o_timeout = utama
    f_kode, f_metu, f_galat, _, f_timeout = front
    if o_timeout or f_timeout or f_kode not in (0, 1, 2) or o_kode not in (0, 1):
        return cathet(jeneng, False,
                      f"utama {ringkes_galat(o_kode, o_metu, o_galat)}\n"
                      f"front  {ringkes_galat(f_kode, f_metu, f_galat)}")
    if o_kode == 0:
        return cathet(jeneng, f_kode == 0,
                      f"utama nampa, front nolak: {ringkes_galat(f_kode, f_metu, f_galat)}")
    o_teks, f_teks = teks(o_metu + o_galat), teks(f_metu + f_galat)
    padha = (f_kode == 1 and kategori(o_teks) == kategori(f_teks)
             and panggonan(o_teks) == panggonan(f_teks)
             and wangun_bosok_kebak(f_galat))
    return cathet(jeneng, padha,
                  f"utama {ringkes_galat(o_kode, o_metu, o_galat)}\n"
                  f"front  {ringkes_galat(f_kode, f_metu, f_galat)}")


def banding_penuh(jeneng, utama, front):
    """Utama hansip lawan priksa semantik program wutuh (Tahap 4B).

    Tanpa beda tahap: ditampa/ditolak, kategori Bosok, lan panggonan
    kapisan kudu padha; panolakan kudu wangun Bosok kebak; galat
    lingkungan utama (metu 1 tanpa Bosok, utawa metu 2) kudu metu 2
    tanpa Bosok ing front-end. Peling bocor ing program sah: anane
    kudu padha karo utama (cacah beda mung dicathet).
    """
    o_kode, o_metu, o_galat, _, o_timeout = utama
    f_kode, f_metu, f_galat, _, f_timeout = front
    if o_timeout or f_timeout or f_kode not in (0, 1, 2):
        return cathet(jeneng, False,
                      f"utama {ringkes_galat(o_kode, o_metu, o_galat)}\n"
                      f"front  {ringkes_galat(f_kode, f_metu, f_galat)}")
    if o_kode == 0:
        o_peling, f_peling = cacah_peling(o_galat), cacah_peling(f_galat)
        lulus = cathet(
            jeneng, f_kode == 0 and (o_peling > 0) == (f_peling > 0),
            f"Hansip nampa (peling {o_peling}), front "
            f"{ringkes_galat(f_kode, f_metu, f_galat)} peling {f_peling}")
        if lulus and o_peling != f_peling:
            print(f"CATHEETAN {jeneng}: cacah peling bocor utama "
                  f"{o_peling} lawan front {f_peling} (anane padha)")
        return lulus
    if o_kode == 2:
        return cathet(jeneng, f_kode == 2 and BOSOK.encode() not in f_galat,
                      f"utama galat lingkungan rc2, front: "
                      f"{ringkes_galat(f_kode, f_metu, f_galat)}")
    if o_kode != 1:
        return cathet(jeneng, False,
                      f"utama rc ora dikarepake: {ringkes_galat(o_kode, o_metu, o_galat)}")
    o_teks, f_teks = teks(o_metu + o_galat), teks(f_metu + f_galat)
    o_kat = kategori(o_teks)
    if o_kat is None:
        # Hansip menolak tanpa Bosok = galat lingkungan di binari
        # pembanding (keluar 1); jowo-ngarep harus keluar 2.
        return cathet(jeneng, f_kode == 2 and kategori(f_teks) is None
                      and BOSOK.encode() not in f_galat,
                      f"utama galat lingkungan {ringkes_galat(o_kode, o_metu, o_galat)}\n"
                      f"front  {ringkes_galat(f_kode, f_metu, f_galat)}")
    padha = (f_kode == 1 and kategori(f_teks) == o_kat
             and panggonan(f_teks) == panggonan(o_teks)
             and wangun_bosok_kebak(f_galat))
    return cathet(jeneng, padha,
                  f"utama {ringkes_galat(o_kode, o_metu, o_galat)}\n"
                  f"front  {ringkes_galat(f_kode, f_metu, f_galat)}")


def berkas_editor():
    for calon in ("ide-jowo/inti.jowo",):
        if (OYOD / calon).is_file():
            return OYOD / calon
    return None


def berkas_kasir():
    calon = sorted((OYOD / "uji/fixtures/contoh-lama").glob("kasir*/utama.jowo")) + \
        sorted((OYOD / "uji/fixtures/contoh-lama").glob("kasir*.jowo"))
    return calon[0] if calon else None


def bagean_cli(ling):
    print("\n== CLI ==")
    halo = OYOD / "uji" / "fixtures" / "contoh-lama" / "halo.jowo"
    for jeneng, argumen in [("--help", ["--help"]), ("-h", ["-h"]),
                            ("tanpa argumen nampilake pitulung", [])]:
        kode, metu, galat, _, timeout = ling.front_argumen(argumen)
        isi = teks(metu).lower()
        cathet(f"cli {jeneng} nyebut priksa semantik lan --sintaks",
               kode == 0 and not timeout and "jowo-ngarep priksa" in isi
               and "semantik" in isi and "--sintaks" in isi,
               ringkes_galat(kode, metu, galat))
    kode, metu, galat, _, timeout = ling.front_argumen(["--version"])
    cathet("cli --version 0.34.0 Tahap 4D",
           kode == 0 and not timeout
           and teks(metu).startswith("jowo-ngarep 0.34.0")
           and "Tahap 4D" in teks(metu),
           ringkes_galat(kode, metu, galat))
    for jeneng, mode, tandha in [
            ("ringkes bawaan", [], b"format: jowo-ngarep-ringkes-1"),
            ("--ringkes", ["--ringkes"], b"format: jowo-ngarep-ringkes-1"),
            ("--ast", ["--ast"], b"program @"),
            ("--token", ["--token"], b" eof"),
            ("--sintaks", ["--sintaks"], b"format: jowo-ngarep-ringkes-1")]:
        siji = ling.front(halo, mode, wektu=30)
        loro = ling.front(halo, mode, wektu=30)
        cathet(f"cli halo {jeneng} deterministik kaping pindho",
               siji[0] == 0 and loro[0] == 0 and siji[1] == loro[1]
               and siji[2] == loro[2] and tandha in siji[1],
               f"rc={siji[0]}/{loro[0]} padha={siji[1] == loro[1]} "
               f"{ringkes_galat(siji[0], siji[1], siji[2])}")
    for jeneng, argumen in [
            ("prentah ora dikenal", ["mlaku", str(halo)]),
            ("priksa tanpa berkas", ["priksa"]),
            ("priksa berkas kakehan", ["priksa", str(halo), str(halo)]),
            ("priksa argumen ora dikenal", ["priksa", str(halo), "--aneh"]),
            ("priksa mode ora dikenal", ["priksa", "--mode=ast", str(halo)]),
            ("priksa mode dobel", ["priksa", str(halo), "--ast", "--token"])]:
        kode, metu, galat, _, timeout = ling.front_argumen(argumen)
        cathet(f"cli galat argumen {jeneng} rc2 tanpa Bosok",
               kode == 2 and not timeout and b"galat:" in galat
               and BOSOK.encode() not in galat,
               ringkes_galat(kode, metu, galat))

    wadhah = ling.w / "cli"
    wadhah.mkdir()
    ilang = wadhah / "ora-ana.jowo"
    kode, metu, galat, _, timeout = ling.front(ilang, wektu=30)
    cathet("cli berkas ilang rc2 tanpa Bosok",
           kode == 2 and not timeout and BOSOK.encode() not in galat,
           ringkes_galat(kode, metu, galat))

    sah = wadhah / "sah.jowo"
    sah.write_text("iki x: utuh = 42\nnulis x\n", encoding="utf-8")
    kode, metu, galat, _, timeout = ling.front(sah, wektu=30)
    cathet("cli program sah rc0", kode == 0 and not timeout,
           ringkes_galat(kode, metu, galat))

    galat_jinising = wadhah / "galat-jinising.jowo"
    galat_jinising.write_text('iki x: utuh = "halo"\nnulis x\n', encoding="utf-8")
    kode, metu, galat, _, timeout = ling.front(galat_jinising, wektu=30)
    cathet("cli galat jinising rc1 Bosok wangun kebak",
           kode == 1 and not timeout and wangun_bosok_kebak(galat)
           and kategori(teks(galat)) == "jinising",
           ringkes_galat(kode, metu, galat))

    # Beda mode: --sintaks (front-end wae, prilaku 4A) nampa galat
    # jinising lan memori sing priksa semantik bawaan nolak, nanging
    # galat sintaks tetep ditolak loro-lorone.
    galat_memori = wadhah / "galat-memori.jowo"
    galat_memori.write_text(
        "fungsi jupuk(s: tulisan) -> tulisan:\n    mbalekake s\n\n"
        'iki jeneng = "Arin"\niki pindhahan = jupuk(jeneng)\nnulis jeneng\n',
        encoding="utf-8")
    for jeneng, berkas, kat in [("jinising", galat_jinising, "jinising"),
                                ("memori", galat_memori, "memori")]:
        bawaan = ling.front(berkas, wektu=30)
        sintaks = ling.front(berkas, ["--sintaks"], wektu=30)
        cathet(f"cli --sintaks nampa galat {jeneng} sing bawaan nolak",
               bawaan[0] == 1 and kategori(teks(bawaan[2])) == kat
               and sintaks[0] == 0,
               f"bawaan {ringkes_galat(bawaan[0], bawaan[1], bawaan[2])}\n"
               f"sintaks {ringkes_galat(sintaks[0], sintaks[1], sintaks[2])}")
    galat_sintaks = wadhah / "galat-sintaks.jowo"
    galat_sintaks.write_text("iki x = \n", encoding="utf-8")
    for jeneng, mode in [("bawaan", []), ("--sintaks", ["--sintaks"])]:
        kode, metu, galat, _, timeout = ling.front(galat_sintaks, mode, wektu=30)
        cathet(f"cli galat sintaks ditolak mode {jeneng} rc1 Bosok",
               kode == 1 and not timeout and wangun_bosok_kebak(galat)
               and kategori(teks(galat)) == "sintaks",
               ringkes_galat(kode, metu, galat))

    # --siji-berkas: fragmen pustaka (fungsi njero tanpa program
    # wutuh) sah; tanpa mode iku dudu program sing sah.
    fragmen = None
    for calon in ("pustaka/gui/utama.jowo", "pustaka/data/utama.jowo",
                  "pustaka/sistem/utama.jowo"):
        if (OYOD / calon).is_file():
            fragmen = OYOD / calon
            break
    if fragmen is None:
        lewati("cli --siji-berkas fragmen pustaka",
               "ora ana pustaka/*/utama.jowo ing repo")
    else:
        kode, metu, galat, _, timeout = ling.front(
            fragmen, ["--siji-berkas"], wektu=60)
        cathet(f"cli --siji-berkas fragmen pustaka sah ({fragmen.name})",
               kode == 0 and not timeout,
               ringkes_galat(kode, metu, galat))

    # Peling bocor: program sah metu 0, peling ing stderr, anane
    # padha karo binari utama hansip.
    bocor = wadhah / "bocor.jowo"
    bocor.write_text("iki d: dhaptar<utuh> = []\nnalika bener:\n"
                     "    tambah(d, 1)\n", encoding="utf-8")
    banding_penuh("cli peling bocor padha utama",
                  ling.utama_penuh(bocor, wektu=30),
                  ling.front(bocor, wektu=30))


def bagean_korpus(ling):
    print("\n== Korpus pustaka/ + fixture contoh-lama + ide-jowo (--siji-berkas lawan rapikake) ==")
    berkas_kabeh = sorted(
        list((OYOD / "pustaka").rglob("*.jowo"))
        + list((OYOD / "uji/fixtures/contoh-lama").rglob("*.jowo"))
        + list((OYOD / "ide-jowo").rglob("*.jowo")))
    cathet("korpus ketemu berkas .jowo", len(berkas_kabeh) >= 100,
           f"mung {len(berkas_kabeh)}")

    def siji(berkas):
        utama = ling.utama_siji(berkas, wektu=60)
        front = ling.front(berkas, ["--siji-berkas"], wektu=90)
        return berkas, utama, front

    ditampa = ditolak = 0
    wiwit = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as kolam:
        asil = list(kolam.map(siji, berkas_kabeh))
    for berkas, utama, front in asil:
        relatif = berkas.relative_to(OYOD)
        if utama[0] == 0:
            ditampa += 1
        elif utama[0] == 1:
            ditolak += 1
        banding_siji(f"korpus {relatif}", utama, front)
    print(f"korpus: {len(berkas_kabeh)} berkas, utama nampa {ditampa}, "
          f"nolak {ditolak}, {time.monotonic() - wiwit:.1f} dtk (4 worker)")


def bagean_penuh(ling):
    print("\n== Program wutuh (lawan hansip, tanpa beda tahap) ==")
    conto = [
        "uji/fixtures/contoh-lama/halo.jowo", "uji/fixtures/contoh-lama/fungsi.jowo", "uji/fixtures/contoh-lama/kondisi.jowo",
        "uji/fixtures/contoh-lama/loop.jowo", "uji/fixtures/contoh-lama/daftar.jowo", "uji/fixtures/contoh-lama/struktur.jowo",
        "uji/fixtures/contoh-lama/cocogake.jowo", "uji/fixtures/contoh-lama/fondasi.jowo", "uji/fixtures/contoh-lama/pinjam.jowo",
        "uji/fixtures/contoh-lama/input.jowo", "uji/fixtures/contoh-lama/umum_watak/utama.jowo",
        "uji/fixtures/contoh-lama/modul_proyek/utama.jowo", "uji/fixtures/contoh-lama/modul_ringkas/utama.jowo",
        "uji/fixtures/contoh-lama/laporan_biji/utama.jowo", "uji/fixtures/contoh-lama/ffi_libc/utama.jowo",
        "uji/fixtures/contoh-lama/tahap3a_data/utama.jowo",
        "uji/fixtures/contoh-lama/tahap3b_sistem_media/utama.jowo",
        "uji/fixtures/contoh-lama/tahap3c_web/utama.jowo", "uji/fixtures/contoh-lama/tahap3d_layanan/utama.jowo",
        "uji/fixtures/contoh-lama/tahap3e_gui/utama.jowo", "uji/fixtures/contoh-lama/gui_jowo/utama.jowo",
        "uji/fixtures/contoh-lama/browser_windows/utama.jowo",
        "uji/fixtures/contoh-lama/hex_editor/utama.jowo",
        "kompiler/utama.jowo",
        # Sengaja salah memori: ing Tahap 4B wajib ditolak kategori
        # lan panggonan kapisan padha karo Hansip.
        "uji/fixtures/contoh-lama/galat-dua-mut.jowo", "uji/fixtures/contoh-lama/galat-gantung.jowo",
        "uji/fixtures/contoh-lama/galat-pindah.jowo",
    ]
    tugas = [(f"penuh {c}", OYOD / c) for c in conto]
    editor = berkas_editor()
    if editor is None:
        lewati("penuh editor",
               "ide-jowo/inti.jowo "
               "ora ana ing repo")
    else:
        tugas.append((f"penuh editor {editor.relative_to(OYOD)}", editor))
    kasir = berkas_kasir()
    if kasir is None:
        lewati("penuh kasir", "ora ana contoh kasir ing repo", opsional=True)
    else:
        tugas.append((f"penuh kasir {kasir.relative_to(OYOD)}", kasir))

    sintetis = ling.w / "penuh-sintetis"
    sintetis.mkdir()
    for modul in ("web", "gui", "data", "sistem", "media", "layanan",
                  "webkit", "webview2"):
        berkas = sintetis / f"impor-{modul}.jowo"
        berkas.write_text(f"nganggo {modul}\nnulis 1\n", encoding="utf-8")
        tugas.append((f"penuh impor modul utama {modul}", berkas))
    for modul in ("json", "http", "situs", "dhata", "proses", "pandeleng",
                  "tanggal", "unicode"):
        berkas = sintetis / f"impor-lawas-{modul}.jowo"
        berkas.write_text(f"nganggo {modul}\nnulis 1\n", encoding="utf-8")
        tugas.append((f"penuh impor jeneng lawas {modul}", berkas))
    berkas = sintetis / "impor-alias.jowo"
    berkas.write_text("nganggo gui dadi g\nnganggo data dadi d\nnulis 1\n",
                      encoding="utf-8")
    tugas.append(("penuh impor alias modul utama", berkas))

    def siji(tugas_siji):
        jeneng, berkas = tugas_siji
        if not berkas.is_file():
            return jeneng, None, None
        return jeneng, ling.utama_penuh(berkas), ling.front(berkas)

    wiwit = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as kolam:
        asil = list(kolam.map(siji, tugas))
    for jeneng, utama, front in asil:
        if utama is None:
            cathet(jeneng, False, "berkas ora ana")
        else:
            banding_penuh(jeneng, utama, front)
    print(f"penuh: {len(tugas)} program, {time.monotonic() - wiwit:.1f} dtk "
          f"(4 worker)")


def kasus_sintetis():
    """(jeneng, {berkas: isi}, berkas_utama, rc_front_dikarepake,
    kategori_dikarepake).

    Kabeh dibandhingake karo binari utama `jowo hansip` (ditampa/ditolak +
    kategori + panggonan kapisan) ing bagean_sintetis; rc lan
    kategori dikarepake njaga supaya kasus pancen nglatih dalan sing
    dimaksud, dudu galat liya sing kebeneran padha loro-lorone.
    Saben panolakan mawa kontrol sah padanane (pasang()).
    """
    k = []

    def tambah(jeneng, isi, rc, kat=None, utama="utama.jowo"):
        if isinstance(isi, (str, bytes)):
            isi = {utama: isi}
        k.append((jeneng, isi, utama, rc, kat))

    def pasang(jeneng, galat, sah, kat):
        tambah(jeneng + " [ditolak]", galat, 1, kat)
        tambah(jeneng + " [kontrol sah]", sah, 0)

    # ---- Jeneng ora ketemu ----------------------------------------
    pasang("sintetis jeneng variabel ora dikenal",
           "nulis ora_ana_xyz\n",
           "iki ora_ana_xyz = 1\nnulis ora_ana_xyz\n", "jeneng")
    pasang("sintetis jeneng fungsi ora dikenal",
           "nulis ora_ana_fungsi(1)\n",
           "fungsi ora_ana_fungsi(n: utuh) -> utuh:\n"
           "    mbalekake n\nnulis ora_ana_fungsi(1)\n", "jeneng")
    pasang("sintetis jeneng anggota modul ora dikenal",
           "nganggo data\nnulis data.ora_ana_xyz\n",
           "nganggo data\nnulis 1\n", "modul")
    pasang("sintetis jeneng perangan wangun ora dikenal",
           "wangun Titik:\n    x: utuh\niki t = Titik { x: 1 }\nnulis t.y\n",
           "wangun Titik:\n    x: utuh\niki t = Titik { x: 1 }\nnulis t.x\n",
           "jeneng")
    pasang("sintetis jeneng cara ora dikenal",
           "wangun Titik:\n    x: utuh\nnglakoni Titik:\n"
           "    fungsi ana(awake) -> utuh:\n        mbalekake awake.x\n"
           "iki t = Titik { x: 1 }\nnulis t.ora_ana()\n",
           "wangun Titik:\n    x: utuh\nnglakoni Titik:\n"
           "    fungsi ana(awake) -> utuh:\n        mbalekake awake.x\n"
           "iki t = Titik { x: 1 }\nnulis t.ana()\n", "jeneng")
    pasang("sintetis jeneng jinising ora dikenal",
           "iki x: OraAna = 1\nnulis x\n",
           "iki x: utuh = 1\nnulis x\n", "jeneng")
    pasang("sintetis jeneng varian ora dikenal",
           "pamilih K:\n    Siap\niki k = K.OraAna\nnulis k\n",
           "pamilih K:\n    Siap\niki k = K.Siap\n"
           "cocogake k:\n    Siap: nulis 1\n", "jeneng")
    pasang("sintetis jeneng tetepan ora dikenal",
           "durung_ana = 1\n",
           "iki durung_ana = 0\ndurung_ana = 1\nnulis durung_ana\n", "jeneng")

    # ---- Jinising: inisialisasi, isian, balen ----------------------
    pasang("sintetis jinising inisialisasi",
           'iki x: utuh = "halo"\nnulis x\n',
           "iki x: utuh = 42\nnulis x\n", "jinising")
    pasang("sintetis jinising tetepan maneh",
           'iki n = 1\nn = "loro"\nnulis n\n',
           "iki n = 1\nn = 2\nnulis n\n", "jinising")
    pasang("sintetis jinising isian fungsi",
           'fungsi f(x: utuh) -> utuh:\n    mbalekake x\nnulis f("siji")\n',
           "fungsi f(x: utuh) -> utuh:\n    mbalekake x\nnulis f(1)\n",
           "jinising")
    pasang("sintetis jinising cacah isian",
           "fungsi f(x: utuh) -> utuh:\n    mbalekake x\nnulis f(1, 2)\n",
           "fungsi f(x: utuh) -> utuh:\n    mbalekake x\nnulis f(1)\n",
           "kode")
    pasang("sintetis jinising balen",
           'fungsi f() -> utuh:\n    mbalekake "x"\nnulis f()\n',
           "fungsi f() -> utuh:\n    mbalekake 1\nnulis f()\n", "jinising")
    pasang("sintetis jinising dalan tanpa balen",
           "fungsi f(n: utuh) -> utuh:\n    yen n > 0:\n        mbalekake n\n"
           "nulis f(1)\n",
           "fungsi f(n: utuh) -> utuh:\n    yen n > 0:\n        mbalekake n\n"
           "    mbalekake 0\nnulis f(1)\n", "jinising")
    pasang("sintetis jinising balen kosong",
           "fungsi f(n: utuh) -> utuh:\n    yen n > 0:\n        mbalekake\n"
           "    mbalekake n\nnulis f(1)\n",
           "fungsi f(n: utuh) -> utuh:\n    yen n > 0:\n        mbalekake n\n"
           "    mbalekake 0\nnulis f(1)\n", "jinising")

    # ---- Jinising: operator lan kahanan ----------------------------
    pasang("sintetis jinising operator campur utuh pecahan",
           "iki a = 1\nnulis a + 2.5\n",
           "iki a = 1\nnulis a + 2\nnulis 1.5 + 2.5\n", "jinising")
    pasang("sintetis jinising operator tulisan",
           'nulis "a" - "b"\n',
           'nulis "a" + "b"\n', "jinising")
    pasang("sintetis jinising operator dhaptar",
           "nulis [1] + [2]\n",
           "iki d = [1]\ntambah(d, 2)\nnulis d\n", "jinising")
    pasang("sintetis jinising bandhing beda jinising",
           'nulis 1 == "siji"\n',
           "nulis 1 == 1\n", "jinising")
    pasang("sintetis jinising lan dudu bolean",
           "nulis bener lan 1\n",
           "nulis bener lan salah\n", "jinising")
    pasang("sintetis jinising ora dudu bolean",
           "nulis ora 1\n",
           "nulis ora bener\n", "jinising")
    pasang("sintetis jinising kahanan yen",
           "yen 1:\n    nulis 1\n",
           "yen bener:\n    nulis 1\n", "jinising")
    pasang("sintetis jinising kahanan nalika",
           'nalika "x":\n    nulis 1\n',
           "iki i = 0\nnalika i < 1:\n    i = i + 1\nnulis i\n", "jinising")
    pasang("sintetis jinising wates kanggo campur",
           "kanggo i ing 0 nganti 2.5:\n    nulis i\n",
           "kanggo i ing 0 nganti 2:\n    nulis i\n", "jinising")

    # ---- Jinising: dhaptar, peta, gandhengan -----------------------
    pasang("sintetis jinising dhaptar campur",
           'iki d = [1, "loro"]\nnulis d\n',
           "iki d = [1, 2]\nnulis d\n", "jinising")
    pasang("sintetis jinising dhaptar kosong tanpa kahanan",
           "iki d = []\nnulis d\n",
           "iki d: dhaptar<utuh> = []\nnulis d\n", "jinising")
    pasang("sintetis jinising tambah kliru",
           'iki d = [1]\ntambah(d, "loro")\nnulis d\n',
           "iki d = [1]\ntambah(d, 2)\nnulis d\n", "jinising")
    pasang("sintetis jinising indeks pecahan",
           "iki d = [1]\nnulis d[0.5]\n",
           "iki d = [1]\nnulis d[0]\n", "jinising")
    pasang("sintetis jinising indeks tulisan",
           'iki s = "halo"\nnulis s[0]\n',
           'iki s = "halo"\nnulis dawa(s)\n', "jinising")
    pasang("sintetis jinising peta kunci pecahan",
           "iki m = {1.5: 2}\nnulis m\n",
           'iki m = {"a": 2}\nnulis m["a"]\n', "jinising")
    pasang("sintetis jinising peta isi campur",
           'iki m = {"a": 1, "b": "loro"}\nnulis m\n',
           'iki m = {"a": 1, "b": 2}\nnulis m["b"]\n', "jinising")
    pasang("sintetis jinising peta indeks kliru",
           'iki m = {"a": 1}\nnulis m[1]\n',
           'iki m = {"a": 1}\nnulis m["a"]\n', "jinising")
    pasang("sintetis jinising lebokake kliru",
           'iki m = {"a": 1}\nlebokake(m, "b", "loro")\nnulis m\n',
           'iki m = {"a": 1}\nlebokake(m, "b", 2)\nnulis m["b"]\n',
           "jinising")
    pasang("sintetis jinising gandhengan perangan kliru",
           'iki t = (1, "a")\niki x: utuh = t.1\nnulis x\n',
           'iki t = (1, "a")\niki x: utuh = t.0\nnulis x, t.1\n', "jinising")
    pasang("sintetis jinising gandhengan indeks ngluwihi",
           'iki t = (1, "a")\nnulis t.2\n',
           'iki t = (1, "a")\nnulis t.0, t.1\n', "jinising")
    pasang("sintetis jinising gandhengan destruktur cacah kliru",
           "iki (a, b) = (1, 2, 3)\nnulis a, b\n",
           "iki (a, b) = (1, 2)\nnulis a, b\n", "jinising")

    # ---- Jinising: asil, mbokmenawa, ? -----------------------------
    pasang("sintetis jinising asil tanpa kahanan",
           "iki a = Kasil(1)\nnulis a\n",
           "iki a: asil<utuh, tulisan> = Kasil(1)\n"
           "cocogake a:\n    Kasil(n): nulis n\n    Kliru(e): nulis e\n",
           "jinising")
    pasang("sintetis jinising mbokmenawa tanpa kahanan",
           "iki a = OraAna\nnulis a\n",
           "iki a: mbokmenawa<utuh> = OraAna\n"
           "cocogake a:\n    Ana(n): nulis n\n    OraAna: nulis 0\n",
           "jinising")
    pasang("sintetis jinising asil muatan kliru",
           'iki a: asil<utuh, tulisan> = Kasil("siji")\nnulis a\n',
           "iki a: asil<utuh, tulisan> = Kasil(1)\n"
           "cocogake a:\n    Kasil(n): nulis n\n    Kliru(e): nulis e\n",
           "jinising")
    pasang("sintetis jinising tandha pitakon njaba asil",
           "fungsi f() -> utuh:\n"
           "    iki a: asil<utuh, tulisan> = Kasil(1)\n    mbalekake a?\n"
           "nulis f()\n",
           "fungsi f() -> asil<utuh, tulisan>:\n"
           "    iki a: asil<utuh, tulisan> = Kasil(1)\n"
           "    iki n = a?\n    mbalekake Kasil(n)\n"
           "cocogake f():\n    Kasil(n): nulis n\n    Kliru(e): nulis e\n",
           "jinising")
    pasang("sintetis jinising tandha pitakon galat beda",
           "fungsi f() -> asil<utuh, utuh>:\n"
           "    iki a: asil<utuh, tulisan> = Kasil(1)\n"
           "    iki n = a?\n    mbalekake Kasil(n)\nnulis f()\n",
           "fungsi f() -> asil<utuh, tulisan>:\n"
           "    iki a: asil<utuh, tulisan> = Kasil(1)\n"
           "    iki n = a?\n    mbalekake Kasil(n)\n"
           "cocogake f():\n    Kasil(n): nulis n\n    Kliru(e): nulis e\n",
           "jinising")

    # ---- Jinising: cocogake, wangun, varian ------------------------
    pasang("sintetis jinising cocogake ora tuntas",
           "pamilih K:\n    Siap\n    Gagal(tulisan)\niki k = K.Siap\n"
           "cocogake k:\n    Siap: nulis 1\n",
           "pamilih K:\n    Siap\n    Gagal(tulisan)\niki k = K.Siap\n"
           "cocogake k:\n    Siap: nulis 1\n    Gagal(e): nulis e\n",
           "kode")
    pasang("sintetis jinising cocogake tanpa pang liyane",
           "cocogake 1:\n    1: nulis 1\n",
           "cocogake 1:\n    1: nulis 1\n    _: nulis 2\n", "kode")
    pasang("sintetis jinising cocogake pola kliru",
           'cocogake 1:\n    "siji": nulis 1\n    _: nulis 2\n',
           "cocogake 1:\n    1: nulis 1\n    _: nulis 2\n", "jinising")
    pasang("sintetis jinising cocogake ikatan cacah kliru",
           'pamilih K:\n    Loro(utuh, tulisan)\niki k = K.Loro(1, "x")\n'
           "cocogake k:\n    Loro(n): nulis n\n",
           'pamilih K:\n    Loro(utuh, tulisan)\niki k = K.Loro(1, "x")\n'
           "cocogake k:\n    Loro(n, t): nulis n, t\n", "jinising")
    pasang("sintetis jinising wangun perangan kurang",
           "wangun Titik:\n    x: utuh\n    y: utuh\niki t = Titik { x: 1 }\n"
           "nulis t.x\n",
           "wangun Titik:\n    x: utuh\n    y: utuh\n"
           "iki t = Titik { x: 1, y: 2 }\nnulis t.x, t.y\n", "jinising")
    pasang("sintetis jinising wangun perangan luwih",
           "wangun Titik:\n    x: utuh\niki t = Titik { x: 1, z: 2 }\n"
           "nulis t.x\n",
           "wangun Titik:\n    x: utuh\niki t = Titik { x: 1 }\nnulis t.x\n",
           "jeneng")
    pasang("sintetis jinising wangun perangan salah jinising",
           'wangun Titik:\n    x: utuh\niki t = Titik { x: "siji" }\n'
           "nulis t.x\n",
           "wangun Titik:\n    x: utuh\niki t = Titik { x: 1 }\nnulis t.x\n",
           "jinising")
    pasang("sintetis jinising akses perangan saka utuh",
           "iki n = 1\nnulis n.x\n",
           "wangun Titik:\n    x: utuh\niki t = Titik { x: 1 }\nnulis t.x\n",
           "jinising")
    pasang("sintetis jinising wangun muter tanpa wates",
           "wangun A:\n    b: B\nwangun B:\n    a: A\nnulis 1\n",
           "wangun A:\n    b: utuh\nwangun B:\n    a: A\n"
           "iki x = B { a: A { b: 1 } }\nnulis x.a.b\n", "jinising")
    pasang("sintetis jinising varian muatan kliru",
           "pamilih K:\n    Siap\n    Gagal(tulisan)\niki k = K.Gagal(1)\n"
           "nulis k\n",
           'pamilih K:\n    Siap\n    Gagal(tulisan)\niki k = K.Gagal("x")\n'
           "cocogake k:\n    Siap: nulis 1\n    Gagal(e): nulis e\n",
           "jinising")
    pasang("sintetis jinising varian cacah muatan",
           "pamilih K:\n    Loro(utuh, tulisan)\niki k = K.Loro(1)\nnulis k\n",
           'pamilih K:\n    Loro(utuh, tulisan)\niki k = K.Loro(1, "x")\n'
           "cocogake k:\n    Loro(n, t): nulis n, t\n", "kode")

    # ---- Jinising: generik, watak, dinamis, cekelan ----------------
    pasang("sintetis jinising generik wates watak wangun",
           "wangun Wadhah<T: BisaUrut>:\n    isi: T\nwangun Q:\n    x: utuh\n"
           "iki w = Wadhah { isi: Q { x: 1 } }\nnulis w.isi.x\n",
           "wangun Wadhah<T: BisaUrut>:\n    isi: T\n"
           "iki w = Wadhah { isi: 1 }\nnulis w.isi\n", "jinising")
    pasang("sintetis jinising generik wates watak fungsi",
           "watak Tandha\nwangun A:\n    n: utuh\nwangun B:\n    n: utuh\n"
           "nglakoni Tandha kanggo A\n"
           "fungsi butuh<T: Tandha>(x: T) -> utuh:\n    mbalekake 1\n"
           "nulis butuh(B { n: 1 })\n",
           "watak Tandha\nwangun A:\n    n: utuh\n"
           "nglakoni Tandha kanggo A\n"
           "fungsi butuh<T: Tandha>(x: T) -> utuh:\n    mbalekake 1\n"
           "nulis butuh(A { n: 1 })\n", "jinising")
    pasang("sintetis jinising generik wuda tanpa isian jinising",
           "wangun Wadhah<T>:\n    isi: T\n"
           "iki w: Wadhah = Wadhah { isi: 1 }\nnulis w.isi\n",
           "wangun Wadhah<T>:\n    isi: T\n"
           "iki w: Wadhah<utuh> = Wadhah { isi: 1 }\nnulis w.isi\n",
           "jinising")
    pasang("sintetis jinising generik cacah isian jinising",
           "wangun Wadhah<T>:\n    isi: T\n"
           "iki w: Wadhah<utuh, tulisan> = Wadhah { isi: 1 }\nnulis w.isi\n",
           "wangun Wadhah<T>:\n    isi: T\n"
           "iki w: Wadhah<utuh> = Wadhah { isi: 1 }\nnulis w.isi\n",
           "jinising")
    pasang("sintetis jinising generik ora bisa disimpulake",
           "fungsi kosongku<T>() -> dhaptar<T>:\n"
           "    iki d: dhaptar<T> = []\n    mbalekake d\n"
           "iki x = kosongku()\nnulis x\n",
           "fungsi kosongku<T>() -> dhaptar<T>:\n"
           "    iki d: dhaptar<T> = []\n    mbalekake d\n"
           "iki x: dhaptar<utuh> = kosongku()\nnulis dawa(x)\n", "jinising")
    pasang("sintetis jinising watak gandheng kurang",
           "watak Sumber:\n    jinising Asil: BisaKaton\n"
           "    fungsi jupuk(awake) -> Awake.Asil\n"
           "wangun E:\n    n: utuh\n"
           "nglakoni Sumber kanggo E:\n"
           "    fungsi jupuk(awake) -> utuh:\n        mbalekake awake.n\n"
           "nulis E { n: 1 }.jupuk()\n",
           "watak Sumber:\n    jinising Asil: BisaKaton\n"
           "    fungsi jupuk(awake) -> Awake.Asil\n"
           "wangun E:\n    n: utuh\n"
           "nglakoni Sumber kanggo E:\n    jinising Asil = utuh\n"
           "    fungsi jupuk(awake) -> utuh:\n        mbalekake awake.n\n"
           "nulis E { n: 1 }.jupuk()\n", "jinising")
    pasang("sintetis jinising dinamis tanpa nglakoni",
           "watak A:\n    fungsi a(awake) -> utuh\nwangun E:\n    n: utuh\n"
           "iki o = dinamis<A>(E { n: 1 })\nnulis o.a()\n",
           "watak A:\n    fungsi a(awake) -> utuh\nwangun E:\n    n: utuh\n"
           "nglakoni A kanggo E:\n"
           "    fungsi a(awake) -> utuh:\n        mbalekake awake.n\n"
           "iki o: dinamis<A> = dinamis<A>(E { n: 1 })\nnulis o.a()\n",
           "jinising")
    pasang("sintetis jinising dinamis gandheng ora diiket",
           "watak Sumber:\n    jinising Asil: BisaKaton\n"
           "    fungsi jupuk(awake) -> Awake.Asil\n"
           "wangun E:\n    n: utuh\n"
           "nglakoni Sumber kanggo E:\n    jinising Asil = utuh\n"
           "    fungsi jupuk(awake) -> utuh:\n        mbalekake awake.n\n"
           "iki o: dinamis<Sumber> = dinamis<Sumber>(E { n: 1 })\n"
           "nulis o.jupuk()\n",
           "watak Sumber:\n    jinising Asil: BisaKaton\n"
           "    fungsi jupuk(awake) -> Awake.Asil\n"
           "wangun E:\n    n: utuh\n"
           "nglakoni Sumber kanggo E:\n    jinising Asil = utuh\n"
           "    fungsi jupuk(awake) -> utuh:\n        mbalekake awake.n\n"
           "iki o: dinamis<Sumber<Asil=utuh>> = "
           "dinamis<Sumber<Asil=utuh>>(E { n: 1 })\nnulis o.jupuk()\n",
           "jinising")
    pasang("sintetis jinising dinamis cara umum",
           "watak A:\n    fungsi a<T>(awake, x: T) -> T\n"
           "wangun E:\n    n: utuh\n"
           "nglakoni A kanggo E:\n"
           "    fungsi a<T>(awake, x: T) -> T:\n        mbalekake x\n"
           "iki o: dinamis<A> = dinamis<A>(E { n: 1 })\nnulis o.a(1)\n",
           "watak A:\n    fungsi a(awake) -> utuh\nwangun E:\n    n: utuh\n"
           "nglakoni A kanggo E:\n"
           "    fungsi a(awake) -> utuh:\n        mbalekake awake.n\n"
           "iki o: dinamis<A> = dinamis<A>(E { n: 1 })\nnulis o.a()\n",
           "jinising")
    pasang("sintetis jinising cekelan isian kliru",
           'iki f = fungsi (x: utuh) -> utuh: x + 1\nnulis f("siji")\n',
           "iki f = fungsi (x: utuh) -> utuh: x + 1\nnulis f(1)\n",
           "jinising")
    pasang("sintetis jinising cekelan tandatangan kliru",
           "iki f: fungsi(utuh) -> utuh = "
           "fungsi (x: tulisan) -> tulisan: x\nnulis f(1)\n",
           "iki f: fungsi(utuh) -> utuh = "
           "fungsi (x: utuh) -> utuh: x\nnulis f(1)\n", "jinising")
    pasang("sintetis jinising cekelan callback kliru",
           "fungsi terima(g: fungsi(utuh) -> utuh) -> utuh:\n"
           "    mbalekake g(1)\n"
           "nulis terima(fungsi (x: tulisan) -> tulisan: x)\n",
           "fungsi terima(g: fungsi(utuh) -> utuh) -> utuh:\n"
           "    mbalekake g(1)\n"
           "nulis terima(fungsi (x: utuh) -> utuh: x + 1)\n", "jinising")

    # ---- Jinising: silihan, ngenteni, njero/FFI --------------------
    pasang("sintetis jinising silihan owah saka biasa",
           "fungsi f(x: &owah utuh):\n    *x = 1\niki n = 0\nf(&n)\n"
           "nulis n\n",
           "fungsi f(x: &owah utuh):\n    *x = 1\niki n = 0\nf(n)\n"
           "nulis n\n", "jinising")
    pasang("sintetis jinising deref dudu silihan",
           "iki n = 1\nnulis *n\n",
           "iki n = 1\niki r = &n\nnulis *r\n", "jinising")
    pasang("sintetis jinising ngenteni njaba bebarengan",
           "iki x = ngenteni turu_milidhetik(1)\nnulis x\n",
           "bebarengan fungsi f() -> utuh:\n"
           "    ngenteni turu_milidhetik(1)\n    mbalekake 1\n"
           "nulis lakokake_bebarengan(f())\n", "jinising")
    pasang("sintetis jinising ngenteni dudu tembe",
           "bebarengan fungsi f() -> utuh:\n    iki x = 1\n"
           "    mbalekake ngenteni x\nnulis lakokake_bebarengan(f())\n",
           "bebarengan fungsi f() -> utuh:\n"
           "    ngenteni turu_milidhetik(1)\n    mbalekake 1\n"
           "nulis lakokake_bebarengan(f())\n", "jinising")
    pasang("sintetis memori bebarengan parameter silihan",
           "bebarengan fungsi f(r: &tulisan) -> utuh:\n"
           "    mbalekake dawa(r)\nnulis 1\n",
           "bebarengan fungsi f(s: tulisan) -> utuh:\n"
           "    mbalekake dawa(s)\nnulis lakokake_bebarengan(f(\"halo\"))\n",
           "memori")
    pasang("sintetis kode njero FFI tandatangan parameter",
           'njero "libc.so.6":\n'
           '    fungsi f_c(s: tulisan) -> utuh simbol "strlen"\nnulis 1\n',
           'njero "libc.so.6":\n'
           '    fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"\n'
           'nulis strlen_c("halo")\n', "kode")
    pasang("sintetis kode njero FFI tandatangan balen",
           'njero "libc.so.6":\n'
           '    fungsi f_c() -> &tulisan simbol "getenv"\nnulis 1\n',
           'njero "libc.so.6":\n'
           '    fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"\n'
           "nulis abs_c(0 - 42)\n", "kode")
    pasang("sintetis kode njero FFI simbol dilarang",
           'njero "libc.so.6":\n'
           '    fungsi printf_c(s: &tulisan) -> utuh32 simbol "printf"\n'
           "nulis 1\n",
           'njero "libc.so.6":\n'
           '    fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"\n'
           "nulis abs_c(0 - 42)\n", "kode")
    pasang("sintetis jinising njero FFI isian kliru",
           'njero "libc.so.6":\n'
           '    fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"\n'
           'nulis abs_c("x")\n',
           'njero "libc.so.6":\n'
           '    fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"\n'
           "nulis abs_c(0 - 42)\n", "jinising")

    # ---- Memori: pindhah, silihan, balen, cekelan ------------------
    pasang("sintetis memori nganggo sawise dipindah",
           "fungsi jupuk(s: tulisan) -> tulisan:\n    mbalekake s\n\n"
           'iki jeneng = "Arin"\niki pindhahan = jupuk(jeneng)\n'
           "nulis jeneng\n",
           "fungsi jupuk(s: tulisan) -> tulisan:\n    mbalekake s\n\n"
           'iki jeneng = "Arin"\niki pindhahan = jupuk(jeneng)\n'
           "nulis pindhahan\n", "memori")
    pasang("sintetis memori dhaptar dipindah menyang wangun",
           "wangun W:\n    isi: dhaptar<utuh>\niki d = [1]\n"
           "iki u = W { isi: d }\nnulis d\n",
           "wangun W:\n    isi: dhaptar<utuh>\niki d = [1]\n"
           "iki u = W { isi: d }\nnulis u.isi\n", "memori")
    pasang("sintetis memori silihan owah loro",
           "iki skor = 10\niki m1 = &owah skor\niki m2 = &owah skor\n"
           "nulis *m1, *m2\n",
           "iki skor = 10\niki m1 = &owah skor\n*m1 = 20\nnulis skor\n",
           "memori")
    pasang("sintetis memori silihan owah lan biasa bebarengan",
           "iki x = 1\niki a = &owah x\niki b = &x\nnulis *a, *b\n",
           "iki x = 1\niki a = &x\niki b = &x\nnulis *a, *b\n", "memori")
    pasang("sintetis memori mutasi nalika dipinjam biasa",
           'iki s = "a"\niki r = &s\ns = "b"\nnulis *r\n',
           'iki s = "a"\niki r = &s\nnulis *r\ns = "b"\nnulis s\n',
           "memori")
    pasang("sintetis memori maca nalika silihan owah urip",
           "iki x = 1\niki a = &owah x\nnulis x\nnulis *a\n",
           "iki x = 1\niki a = &owah x\n*a = 2\nnulis x\n", "memori")
    pasang("sintetis memori mindhah nalika dipinjam",
           'iki s = "a"\niki r = &s\niki t = s\nnulis *r\n',
           'iki s = "a"\niki r = &s\nnulis *r\niki t = s\nnulis t\n',
           "memori")
    pasang("sintetis memori balen silihan lokal",
           "fungsi k(r: &tulisan) -> &tulisan:\n"
           '    iki lokal = "a"\n    mbalekake &lokal\n\n'
           'iki x = "b"\nnulis *k(&x)\n',
           "fungsi k(r: &tulisan) -> &tulisan:\n    mbalekake r\n\n"
           'iki x = "b"\nnulis *k(&x)\n', "memori")
    pasang("sintetis memori balen silihan sauntara",
           "fungsi k(r: &tulisan) -> &tulisan:\n"
           '    mbalekake &"a"\n\niki x = "b"\nnulis *k(&x)\n',
           "fungsi k(r: &tulisan) -> &tulisan:\n    mbalekake r\n\n"
           'iki x = "b"\nnulis *k(&x)\n', "memori")
    pasang("sintetis memori silihan balen banjur diowahi",
           "fungsi pilih(r: &tulisan) -> &tulisan:\n    mbalekake r\n"
           'iki s = "a"\niki r = pilih(&s)\ns = "b"\nnulis *r\n',
           "fungsi pilih(r: &tulisan) -> &tulisan:\n    mbalekake r\n"
           'iki s = "a"\niki r = pilih(&s)\nnulis *r\ns = "b"\nnulis s\n',
           "memori")
    pasang("sintetis memori cekelan nalika silihan owah urip",
           "iki x = 1\niki m = &owah x\n"
           "iki f = fungsi () -> utuh: x\nnulis *m, f()\n",
           "iki x = 1\niki m = &owah x\n*m = 2\n"
           "iki f = fungsi () -> utuh: x\nnulis f()\n", "memori")
    pasang("sintetis memori cekelan variabel dipindah",
           'iki s = "a"\niki t = s\n'
           "iki f = fungsi () -> tulisan: s\nnulis f()\n",
           'iki s = "a"\n'
           "iki f = fungsi () -> tulisan: s\nnulis f()\n", "memori")
    pasang("sintetis memori pindhah perangan banjur maca",
           "wangun W:\n    jeneng: tulisan\n    umur: utuh\n"
           'iki u = W { jeneng: "a", umur: 1 }\n'
           "iki s = pindhah(u.jeneng)\nnulis u.jeneng\n",
           "wangun W:\n    jeneng: tulisan\n    umur: utuh\n"
           'iki u = W { jeneng: "a", umur: 1 }\n'
           'iki s = pindhah(u.jeneng)\nu.jeneng = "b"\nnulis s, u.jeneng\n',
           "memori")
    pasang("sintetis memori pindhah perangan kaping pindho",
           "wangun W:\n    jeneng: tulisan\n    umur: utuh\n"
           'iki u = W { jeneng: "a", umur: 1 }\n'
           "iki s = pindhah(u.jeneng)\niki t = pindhah(u.jeneng)\n"
           "nulis s, t\n",
           "wangun W:\n    jeneng: tulisan\n    umur: utuh\n"
           'iki u = W { jeneng: "a", umur: 1 }\n'
           'iki s = pindhah(u.jeneng)\nu.jeneng = "b"\n'
           "iki t = pindhah(u.jeneng)\nnulis s, t\n", "memori")
    pasang("sintetis memori mindhah ing puteran",
           'iki s = "a"\niki i = 0\nnalika i < 2:\n    iki t = s\n'
           "    i = i + 1\nnulis i\n",
           'iki s = "a"\niki i = 0\nnalika i < 2:\n    iki t = salinan(s)\n'
           "    nulis t\n    i = i + 1\nnulis s\n", "memori")
    pasang("sintetis memori mindhah ing cabang banjur nganggo",
           'iki s = "a"\nyen bener:\n    iki t = s\nnulis s\n',
           'iki s = "a"\nyen bener:\n    iki t = salinan(s)\n    nulis t\n'
           "nulis s\n", "memori")
    pasang("sintetis memori isian tabrakan silihan",
           "fungsi f(a: &owah utuh, b: &utuh) -> utuh:\n"
           "    mbalekake *b\niki x = 1\nnulis f(&owah x, &x)\n",
           "fungsi f(a: &owah utuh, b: &utuh) -> utuh:\n"
           "    mbalekake *b\niki x = 1\niki y = 2\nnulis f(&owah x, &y)\n",
           "memori")
    pasang("sintetis memori cara owah nalika perangan dipinjam",
           "wangun W:\n    jeneng: tulisan\n    umur: utuh\n"
           "nglakoni W:\n"
           "    fungsi nambah(&owah awake):\n"
           "        awake.umur = awake.umur + 1\n"
           'iki u = W { jeneng: "a", umur: 1 }\n'
           "iki r = &u.jeneng\nu.nambah()\nnulis *r\n",
           "wangun W:\n    jeneng: tulisan\n    umur: utuh\n"
           "nglakoni W:\n"
           "    fungsi nambah(&owah awake):\n"
           "        awake.umur = awake.umur + 1\n"
           'iki u = W { jeneng: "a", umur: 1 }\n'
           "iki r = &u.jeneng\nnulis *r\nu.nambah()\nnulis u.umur\n",
           "memori")
    pasang("sintetis memori tambah nalika dipinjam biasa",
           "iki d = [1]\niki r = &d\ntambah(d, 2)\nnulis dawa(r)\n",
           "iki d = [1]\niki r = &d\nnulis dawa(r)\ntambah(d, 2)\n"
           "nulis d\n", "memori")

    # Kontrol sah memori sing kudu ora ditolak (NLL, reborrow,
    # two-phase, perangan kapisah, isi maneh sawise pindhah).
    tambah("sintetis sah memori NLL sawise panganggone pungkasan", """\
iki skor = 10
iki m = &owah skor
*m = 20
nulis skor
iki jeneng = "Arin"
iki r = &jeneng
nulis *r
jeneng = "Dien"
nulis jeneng
""", 0)
    tambah("sintetis sah memori reborrow", """\
fungsi owahi(m: &owah utuh):
    iki n = &owah *m
    *n = *n + 1
    *m = *m + 10
iki x = 1
owahi(x)
iki m = &owah x
iki s = &*m
nulis *s
*m = 99
owahi(m)
nulis x
""", 0)
    tambah("sintetis sah memori two-phase tambah lan cara", """\
wangun W:
    umur: utuh
nglakoni W:
    fungsi nambah(&owah awake, n: utuh):
        awake.umur = awake.umur + n
iki d = [1, 2]
tambah(d, dawa(d))
tambah(d, d[0])
iki m = {"a": 1}
lebokake(m, "n", dawa(m))
iki u = W { umur: 20 }
u.nambah(u.umur)
nulis d, m["n"], u.umur
""", 0)
    tambah("sintetis sah memori perangan kapisah", """\
wangun W:
    jeneng: tulisan
    umur: utuh
    biji: utuh
iki u = W { jeneng: "Arin", umur: 20, biji: 3 }
iki a = &owah u.umur
iki b = &owah u.biji
*a = 21
*b = 4
iki r = &u.jeneng
u.umur = 22
nulis *r, u.umur, u.biji
""", 0)

    # ---- Modul -----------------------------------------------------
    pasang("sintetis modul impor ilang",
           "nganggo ora_ana_modul_xyz\nnulis 1\n",
           "nganggo data\nnulis 1\n", "modul")
    pasang("sintetis modul impor kutip berkas ilang",
           'nganggo "ora-ana.jowo" dadi x\nnulis 1\n',
           {"utama.jowo": 'nganggo "alat.jowo" dadi x\nnulis x.f()\n',
            "alat.jowo": "fungsi f() -> utuh:\n    mbalekake 1\n"},
           "modul")
    pasang("sintetis modul puteran impor",
           {"utama.jowo": "nganggo a\nnulis a.f()\n",
            "a.jowo": "nganggo b\n\nfungsi f() -> utuh:\n"
                      "    mbalekake b.g()\n",
            "b.jowo": "nganggo a\n\nfungsi g() -> utuh:\n"
                      "    mbalekake 1\n"},
           {"utama.jowo": "nganggo a\nnulis a.f()\n",
            "a.jowo": "nganggo b\n\nfungsi f() -> utuh:\n"
                      "    mbalekake b.g()\n",
            "b.jowo": "fungsi g() -> utuh:\n    mbalekake 1\n"},
           "modul")
    pasang("sintetis modul alias ganda",
           "nganggo data dadi x\nnganggo sistem dadi x\nnulis 1\n",
           "nganggo data dadi x\nnganggo sistem dadi y\nnulis 1\n", "modul")
    pasang("sintetis modul alias tabrakan jeneng lokal",
           "fungsi data() -> utuh:\n    mbalekake 1\n"
           "nganggo sistem dadi data\nnulis data()\n",
           "fungsi data() -> utuh:\n    mbalekake 1\n"
           "nganggo sistem dadi s\nnulis data()\n", "modul")
    pasang("sintetis modul isi pranyatan",
           {"utama.jowo": "nganggo a\nnulis a.f()\n",
            "a.jowo": 'nulis "mlaku"\n\nfungsi f() -> utuh:\n'
                      "    mbalekake 1\n"},
           {"utama.jowo": "nganggo a\nnulis a.f()\n",
            "a.jowo": "fungsi f() -> utuh:\n    mbalekake 1\n"},
           "modul")
    pasang("sintetis modul galat jinising ing modul impor",
           {"utama.jowo": "nganggo alat\nnulis alat.f()\n",
            "alat.jowo": 'fungsi f() -> utuh:\n'
                         '    mbalekake "saka modul"\n'},
           {"utama.jowo": "nganggo alat\nnulis alat.f()\n",
            "alat.jowo": "fungsi f() -> utuh:\n    mbalekake 1\n"},
           "jinising")
    pasang("sintetis modul galat jeneng ing modul impor",
           {"utama.jowo": "nganggo alat\nnulis alat.f()\n",
            "alat.jowo": "fungsi f() -> utuh:\n    mbalekake ora_ana\n"},
           {"utama.jowo": "nganggo alat\nnulis alat.f()\n",
            "alat.jowo": "fungsi f() -> utuh:\n    mbalekake 1\n"},
           "jeneng")
    pasang("sintetis modul isian anggota modul kliru",
           {"utama.jowo": 'nganggo "alat.jowo" dadi alat\n'
                          'nulis alat.pindho("siji")\n',
            "alat.jowo": "fungsi pindho(n: utuh) -> utuh:\n"
                         "    mbalekake n * 2\n"},
           {"utama.jowo": 'nganggo "alat.jowo" dadi alat\n'
                          "nulis alat.pindho(21)\n",
            "alat.jowo": "fungsi pindho(n: utuh) -> utuh:\n"
                         "    mbalekake n * 2\n"},
           "jinising")

    # ---- Sintaks, kode, berkas/lingkungan (warisan 4A) -------------
    pasang("sintetis sintaks ekspresi kosong",
           "iki x = \n", "iki x = 1\nnulis x\n", "sintaks")
    pasang("sintetis sintaks indentasi ora ajeg",
           "yen bener:\n    nulis 1\n   nulis 2\n",
           "yen bener:\n    nulis 1\n    nulis 2\n", "sintaks")
    pasang("sintetis sintaks literal i64 ngluwihi wates",
           "iki x = 9223372036854775808\nnulis x\n",
           "iki x = 9223372036854775807\nnulis x\n", "sintaks")
    pasang("sintetis kode fungsi ganda",
           "fungsi f() -> utuh:\n    mbalekake 1\n"
           "fungsi f() -> utuh:\n    mbalekake 2\nnulis f()\n",
           "fungsi f() -> utuh:\n    mbalekake 1\nnulis f()\n", "kode")
    tambah("sintetis sah dhasar kaya fitur", """\
wangun Siswa:
    jeneng: tulisan
    biji: utuh
pamilih Kahanan:
    Siap
    Gagal(tulisan)
fungsi para(a: utuh, b: utuh) -> asil<utuh, tulisan>:
    yen b == 0:
        mbalekake Kliru("nol")
    mbalekake Kasil(a / b)
fungsi etung() -> asil<utuh, tulisan>:
    iki n = para(84, 2)?
    mbalekake Kasil(n)
iki kelas = [Siswa { jeneng: "Arin", biji: 82 }]
iki bonus = 5
iki tambah_bonus = fungsi (x: utuh) -> utuh: x + bonus
cocogake etung():
    Kasil(n): nulis n, kelas[0].jeneng, tambah_bonus(1)
    Kliru(e): nulis e
iki k = Kahanan.Siap
cocogake k:
    Siap: nulis "siap"
    Gagal(e): nulis e
""", 0)
    tambah("sintetis galat berkas .jawa lawas", "nulis 1\n", 2,
           utama="utama.jawa")
    tambah("sintetis galat ekstensi .txt", "nulis 1\n", 2,
           utama="utama.txt")
    tambah("sintetis galat UTF-8 rusak", b'nulis "halo \xff\xfe"\n', 2)
    return k


def bagean_sintetis(ling):
    print("\n== Sintetis semantik (lawan hansip) ==")
    oyod = ling.w / "sintetis"
    oyod.mkdir()
    kasus = kasus_sintetis()
    tugas = []
    for indeks, (jeneng, berkas_kabeh, utama, rc_karep, kat_karep) \
            in enumerate(kasus):
        wadhah = oyod / f"kasus-{indeks:03d}"
        wadhah.mkdir()
        for relatif, isi in berkas_kabeh.items():
            dalan = wadhah / relatif
            dalan.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(isi, bytes):
                dalan.write_bytes(isi)
            else:
                dalan.write_text(isi, encoding="utf-8")
        tugas.append((jeneng, wadhah / utama, rc_karep, kat_karep))

    def siji(tugas_siji):
        jeneng, berkas, rc_karep, kat_karep = tugas_siji
        return (jeneng, rc_karep, kat_karep,
                ling.utama_penuh(berkas, wektu=60),
                ling.front(berkas, wektu=60))

    wiwit = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as kolam:
        asil = list(kolam.map(siji, tugas))
    for jeneng, rc_karep, kat_karep, utama, front in asil:
        banding_penuh(jeneng, utama, front)
        if front[0] != rc_karep:
            cathet(jeneng + " [rc front dikarepake]", False,
                   f"dikarepake rc={rc_karep}, front "
                   f"{ringkes_galat(front[0], front[1], front[2])}; "
                   f"utama {ringkes_galat(utama[0], utama[1], utama[2])}")
        if kat_karep is not None:
            o_kat = kategori(teks(utama[1] + utama[2]))
            if o_kat != kat_karep:
                cathet(jeneng + " [kategori utama dikarepake]", False,
                       f"dikarepake kategori {kat_karep}, utama "
                       f"{ringkes_galat(utama[0], utama[1], utama[2])}")

    # Berkas khusus sing ora bisa ditulis minangka isi biasa.
    khusus = oyod / "khusus"
    khusus.mkdir()
    ilang = khusus / "ora-ana.jowo"
    banding_penuh("sintetis galat berkas ilang",
                  ling.utama_penuh(ilang, wektu=30),
                  ling.front(ilang, wektu=30))
    cathet("sintetis galat berkas ilang rc2 front tanpa Bosok",
           ling.front(ilang, wektu=30)[0] == 2)
    wadhah_direktori = khusus / "direktori.jowo"
    wadhah_direktori.mkdir()
    banding_penuh("sintetis galat direktori dadi berkas",
                  ling.utama_penuh(wadhah_direktori, wektu=30),
                  ling.front(wadhah_direktori, wektu=30))

    gedhe = khusus / "gedhe.jowo"
    with open(gedhe, "wb") as f:
        f.write(b"# gedhe\n")
        f.truncate(8 * 1024 * 1024 + 1)
    utama = ling.utama_penuh(gedhe, wektu=60)
    front = ling.front(gedhe, wektu=60)
    banding_penuh("sintetis galat berkas luwih 8MiB", utama, front)
    cathet("sintetis galat berkas luwih 8MiB utama rc1 lingkungan front rc2",
           utama[0] == 1 and front[0] == 2,
           f"utama {ringkes_galat(utama[0], utama[1], utama[2])}\n"
           f"front  {ringkes_galat(front[0], front[1], front[2])}")

    # Pustaka baku ora ketemu: galat lingkungan, dudu Bosok.
    berkas_gui = khusus / "impor-gui.jowo"
    berkas_gui.write_text("nganggo gui\nnulis 1\n", encoding="utf-8")
    env_tanpa = dict(ling.env, JOWO_PUSTAKA=str(khusus / "pustaka-ora-ana"))
    utama = ling.utama_penuh(berkas_gui, wektu=60, env=env_tanpa)
    front = ling.front(berkas_gui, wektu=60, env=env_tanpa)
    banding_penuh("sintetis galat pustaka baku ora ketemu", utama, front)
    print(f"sintetis: {len(kasus)} kasus isi + 4 kasus berkas khusus, "
          f"{time.monotonic() - wiwit:.1f} dtk (4 worker)")


BASIS_FUZZ = [
    """wangun Siswa:
    jeneng: tulisan
    biji: utuh

fungsi campur(a: utuh, b: tulisan) -> tulisan:
    mbalekake b + a

fungsi tambah_siji(n: utuh) -> utuh:
    mbalekake n + 1

iki kelas = [Siswa { jeneng: "Arin", biji: 82 }]
iki skor = 10
iki m = &owah skor
*m = tambah_siji(*m)
nulis campur(1, "biji"), kelas[0].jeneng, skor
iki dhaptar = [1, 2, 3]
iki gunggung = 0
kanggo i ing 1 nganti 3:
    gunggung = gunggung + dhaptar[i - 1]
yen gunggung > 5 lan ora salah:
    nulis "gedhe", gunggung
liyane:
    nulis "cilik"
""",
    """pamilih Kahanan:
    Siap
    Gagal(tulisan)

fungsi para(a: utuh, b: utuh) -> asil<utuh, tulisan>:
    yen b == 0:
        mbalekake Kliru("nol")
    mbalekake Kasil(a / b)

fungsi etung() -> asil<utuh, tulisan>:
    iki n = para(84, 2)?
    mbalekake Kasil(n + 1)

iki peta_biji = {"arin": 82}
iki bonus = 5
iki tambah_bonus = fungsi (x: utuh) -> utuh: x + bonus
iki k = Kahanan.Siap
cocogake k:
    Siap: nulis "siap", tambah_bonus(1)
    Gagal(e): nulis e
cocogake etung():
    Kasil(n): nulis n, peta_biji["arin"]
    Kliru(e): nulis e
iki mbok: mbokmenawa<utuh> = Ana(3)
cocogake mbok:
    Ana(n): nulis n
    OraAna: nulis 0
""",
    """wangun Wadhah<T> turunan BisaSalin, BisaPadha:
    isi: T

nglakoni<T> Wadhah<T>:
    fungsi jupuk(awake) -> T:
        mbalekake awake.isi

watak Etung:
    fungsi cacah(awake) -> utuh

wangun E:
    n: utuh

nglakoni Etung kanggo E:
    fungsi cacah(awake) -> utuh:
        mbalekake awake.n

bebarengan fungsi turu_banjur(suwene: utuh, nilai: utuh) -> utuh:
    ngenteni turu_milidhetik(suwene)
    mbalekake nilai

iki w = Wadhah { isi: 2 }
iki o: dinamis<Etung> = dinamis<Etung>(E { n: 1 })
iki jeneng = "Arin"
iki r = &jeneng
nulis w.jupuk(), o.cacah(), *r, lakokake_bebarengan(turu_banjur(1, 7))
jeneng = "Dien"
nulis jeneng
""",
]

TEMBUNG_KUNCI_FUZZ = {
    "iki", "fungsi", "mbalekake", "yen", "liyane", "kanggo", "ing",
    "nganti", "nalika", "bener", "salah", "lan", "ora", "wangun",
    "pamilih", "cocogake", "nglakoni", "watak", "turunan", "nganggo",
    "dadi", "jembar", "bebarengan", "ngenteni", "dinamis", "nulis",
    "utuh", "tulisan", "pecahan", "bolean", "dhaptar", "peta",
    "asil", "mbokmenawa", "awake", "owah", "variadic", "njero",
    "simbol", "lawas", "jinising", "kanggo", "pindhah", "salinan",
}


def mutasi_semantik(rng, basis):
    """Mutasi sing biasane tetep lolos sintaks nanging ngrusak
    semantik: ganti identifier, literal utuh dadi tulisan, busak
    fungsi, duplikasi &owah, ijol isian beda jinising,
    potong/sisip pranyatan."""
    for _ in range(8):
        jinis = rng.randrange(7)
        asil = basis
        if jinis == 0:  # ganti siji identifier
            panggonan = [m for m in re.finditer(r"[A-Za-z_][A-Za-z0-9_]*", basis)
                         if m.group(0) not in TEMBUNG_KUNCI_FUZZ]
            if panggonan:
                m = rng.choice(panggonan)
                ganti = rng.choice(["ora_ana_xyz", "skor", "jeneng", "biji"])
                asil = basis[:m.start()] + ganti + basis[m.end():]
        elif jinis == 1:  # literal utuh -> "teks"
            panggonan = list(re.finditer(r'(?<![\w".])\d+(?![\w.])', basis))
            if panggonan:
                m = rng.choice(panggonan)
                asil = basis[:m.start()] + '"teks"' + basis[m.end():]
        elif jinis == 2:  # busak blok fungsi utawa baris iki
            baris = basis.split("\n")
            wiwit = [i for i, b in enumerate(baris)
                     if re.match(r"(bebarengan )?fungsi ", b)]
            if wiwit and rng.random() < 0.7:
                i = rng.choice(wiwit)
                j = i + 1
                while j < len(baris) and (baris[j].startswith((" ", "\t"))
                                          or not baris[j].strip()):
                    j += 1
                asil = "\n".join(baris[:i] + baris[j:])
            else:
                calon = [i for i, b in enumerate(baris)
                         if b.startswith("iki ")]
                if calon:
                    i = rng.choice(calon)
                    asil = "\n".join(baris[:i] + baris[i + 1:])
        elif jinis == 3:  # duplikasi &owah ing variabel sing padha
            m = re.search(r"&owah ([A-Za-z_][A-Za-z0-9_.]*)", basis)
            if m:
                pungkasan_baris = basis.find("\n", m.end())
                selipan = f"\niki m_aneh = &owah {m.group(1)}\nnulis *m_aneh"
                asil = (basis[:pungkasan_baris] + selipan
                        + basis[pungkasan_baris:])
            else:
                asil = basis + "iki skor_aneh = 1\n" \
                       "iki a_aneh = &owah skor_aneh\n" \
                       "iki b_aneh = &owah skor_aneh\nnulis *a_aneh, *b_aneh\n"
        elif jinis == 4:  # ijol isian beda jinising (utuh, tulisan)
            m = re.search(r'(\w+)\((\d+), ("[^"]*")\)', basis)
            if m:
                asil = (basis[:m.start()]
                        + f"{m.group(1)}({m.group(3)}, {m.group(2)})"
                        + basis[m.end():])
            else:
                asil = basis + 'nulis 1 + "teks"\n'
        elif jinis == 5:  # potong siji baris
            baris = basis.split("\n")
            calon = [i for i, b in enumerate(baris) if b.strip()]
            i = rng.choice(calon)
            asil = "\n".join(baris[:i] + baris[i + 1:])
        else:  # sisip pranyatan ngrusak semantik ing pungkasan
            asil = basis + rng.choice([
                "nulis ora_ana_xyz\n",
                'iki z_aneh: utuh = "teks"\nnulis z_aneh\n',
                'nulis 1 + "teks"\n',
                "iki d_aneh = [1, \"loro\"]\nnulis d_aneh\n",
            ])
        if asil != basis:
            return asil
    return basis + "nulis ora_ana_xyz\n"


POTONGAN_FUZZ = [
    "yen", "liyane:", "fungsi", "iki", "nulis", "nganggo", "njero",
    "(", ")", "[", "]", "{", "}", '"', "'", ":", ",", "=", "==", "+",
    "-", "*", "<", ">", "&owah", "->", "# komentar\n", "\n", "    ",
    "\t", "9223372036854775808", "3.14", "bener", "salah", "café",
    "ꦱꦸꦒꦼꦁ", "\U0001f600", "é", "α", "日本", "\u0301", "$", "@",
    "\\", "cocogake", "watak", "jembar", "variadic", "0", "_",
]


def mutasi_sintaks(rng, basis):
    """Mutasi sintaks Tahap 4A: potong/busak/selip/ganti aksara/
    rusak indentasi/baleni-ijol baris."""
    jinis = rng.randrange(6)
    if jinis == 0:
        return basis[:rng.randrange(len(basis) + 1)]
    if jinis == 1:
        wiwit = rng.randrange(len(basis))
        pungkasan = min(len(basis), wiwit + rng.randrange(1, 40))
        return basis[:wiwit] + basis[pungkasan:]
    if jinis == 2:
        panggonan = rng.randrange(len(basis) + 1)
        potongan = "".join(rng.choice(POTONGAN_FUZZ)
                           for _ in range(rng.randrange(1, 4)))
        return basis[:panggonan] + potongan + basis[panggonan:]
    if jinis == 3:
        aksara = list(basis)
        for _ in range(rng.randrange(1, 6)):
            if aksara:
                aksara[rng.randrange(len(aksara))] = rng.choice(
                    "abcxyz0123 \t\n:()[]{}\"'=+-<>#éα\U0001f600")
        return "".join(aksara)
    if jinis == 4:
        baris = basis.split("\n")
        for _ in range(rng.randrange(1, 4)):
            i = rng.randrange(len(baris))
            baris[i] = rng.choice(["", " ", "  ", "   ", "     ", "\t",
                                   "\t ", " \t"]) + baris[i].lstrip(" \t")
        return "\n".join(baris)
    baris = basis.split("\n")
    i = rng.randrange(len(baris))
    if rng.random() < 0.5:
        baris.insert(i, baris[i])
    else:
        j = rng.randrange(len(baris))
        baris[i], baris[j] = baris[j], baris[i]
    return "\n".join(baris)


def bagean_fuzz(ling):
    cacah_semantik, cacah_sintaks = 240, 120
    gunggung = cacah_semantik + cacah_sintaks
    print(f"\n== Fuzz deterministik (wiji 20261220, {gunggung} kasus: "
          f"{cacah_semantik} semantik + {cacah_sintaks} sintaks) ==")
    rng = random.Random(20261220)
    wadhah = ling.w / "fuzz"
    wadhah.mkdir()
    berkas_kabeh = []
    for i in range(gunggung):
        basis = BASIS_FUZZ[i % len(BASIS_FUZZ)]
        if i < cacah_semantik:
            isi, jinis = mutasi_semantik(rng, basis), "semantik"
        else:
            isi, jinis = mutasi_sintaks(rng, basis), "sintaks"
        berkas = wadhah / f"fuzz-{i:03d}.jowo"
        berkas.write_text(isi, encoding="utf-8")
        berkas_kabeh.append((i, jinis, berkas, isi))

    def siji(tugas):
        i, jinis, berkas, isi = tugas
        utama = ling.utama_penuh(berkas, wektu=30)
        front = ling.front(berkas, wektu=30)
        return i, jinis, isi, utama, front

    ditampa = ditolak = 0
    wiwit = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as kolam:
        asil = list(kolam.map(siji, berkas_kabeh))
    for i, jinis, isi, utama, front in asil:
        o_kode, o_metu, o_galat, _, o_timeout = utama
        f_kode, f_metu, f_galat, _, f_timeout = front
        if o_kode == 0:
            ditampa += 1
        elif o_kode == 1:
            ditolak += 1
        # Invarian: tanpa sinyal/timeout, stderr winates tanpa NUL
        # utawa tandha panik; ditolak kategori+panggonan padha
        # utama, ditampa binari utama uga nampa.
        invarian = (not o_timeout and not f_timeout
                    and f_kode in (0, 1, 2)
                    and len(f_galat) <= 8192
                    and b"\x00" not in f_galat
                    and b"panic" not in f_galat.lower()
                    and "panik" not in teks(f_galat).lower())
        o_teks, f_teks = teks(o_metu + o_galat), teks(f_metu + f_galat)
        if o_kode == 0:
            padha = f_kode == 0
        elif o_kode == 1 and kategori(o_teks) is not None:
            padha = (f_kode == 1 and kategori(f_teks) == kategori(o_teks)
                     and panggonan(f_teks) == panggonan(o_teks)
                     and wangun_bosok_kebak(f_galat))
        elif o_kode in (1, 2):
            padha = f_kode == 2 and BOSOK.encode() not in f_galat
        else:
            padha = False
        lulus = cathet(
            f"fuzz-{jinis}-{i:03d}", invarian and padha,
            f"utama {ringkes_galat(o_kode, o_metu, o_galat)}\n"
            f"front  {ringkes_galat(f_kode, f_metu, f_galat)} "
            f"stderr={len(f_galat)} bita")
        if not lulus:
            print(f"      isi fuzz-{i:03d}: {isi!r}"[:600])
    print(f"fuzz: {gunggung} kasus, utama nampa {ditampa}, "
          f"nolak {ditolak}, {time.monotonic() - wiwit:.1f} dtk (4 worker)")


def bagean_bench(ling):
    print("\n== Benchmark priksa semantik (3x median, wates 120 dtk) ==")
    ukuran = ling.ngarep.stat().st_size
    print(f"ukuran binari jowo-ngarep: {ukuran} bita "
          f"({ukuran / 1024:.1f} KiB)")
    cathet("bench binari ana lan ora kosong", ukuran > 0)

    tugas = []
    editor = berkas_editor()
    if editor is None:
        lewati("bench editor", "berkas editor ora ana ing repo")
    else:
        tugas.append(("editor", editor))
    tugas.append(("kompiler/utama.jowo", OYOD / "kompiler" / "utama.jowo"))
    kasir = berkas_kasir()
    if kasir is not None:
        tugas.append((f"kasir {kasir.relative_to(OYOD)}", kasir))
    else:
        # Conto paling gedhe sing sah (dudu galat-*) dadi gantine.
        conto = [b for b in (OYOD / "uji/fixtures/contoh-lama").rglob("*.jowo")
                 if not b.name.startswith("galat-")]
        if conto:
            gedhe = max(conto, key=lambda b: b.stat().st_size)
            tugas.append((f"contoh gedhe {gedhe.relative_to(OYOD)}", gedhe))
        else:
            lewati("bench kasir/contoh gedhe",
                   "ora ana kasir utawa contoh ing repo", opsional=True)
    # Program wutuh pengimpor modul saka berkas pustaka paling gedhe.
    pustaka = list((OYOD / "pustaka").rglob("*.jowo"))
    if pustaka:
        gedhe = max(pustaka, key=lambda b: b.stat().st_size)
        modul = gedhe.relative_to(OYOD / "pustaka").parts[0]
        pengimpor = ling.w / "bench-pengimpor.jowo"
        pengimpor.write_text(f"nganggo {modul}\nnulis 1\n", encoding="utf-8")
        tugas.append((f"pengimpor {modul} (pustaka paling gedhe "
                      f"{gedhe.relative_to(OYOD)})", pengimpor))
    else:
        lewati("bench pengimpor pustaka paling gedhe",
               "ora ana berkas pustaka ing repo")

    for jeneng, berkas in tugas:
        if not berkas.is_file():
            lewati(f"bench {jeneng}", f"{berkas} ora ana")
            continue
        wektu_front, wektu_utama = [], []
        sah = True
        katerangan = ""
        for _ in range(3):
            kode, metu, galat, detik, timeout = ling.front(berkas, wektu=120)
            wektu_front.append(detik)
            if kode != 0 or timeout:
                sah = False
                katerangan = ringkes_galat(kode, metu, galat)
            kode, metu, galat, detik, timeout = ling.utama_penuh(
                berkas, wektu=120)
            wektu_utama.append(detik)
            if kode != 0 or timeout:
                sah = False
                katerangan = "utama: " + ringkes_galat(kode, metu, galat)
        print(f"bench priksa {jeneng}: jowo-ngarep median "
              f"{statistics.median(wektu_front):.2f} dtk, jowo hansip "
              f"median {statistics.median(wektu_utama):.2f} dtk")
        cathet(f"bench {jeneng} sah tanpa timeout", sah, katerangan)


def main():
    bagean = [("cli", bagean_cli), ("korpus", bagean_korpus),
              ("penuh", bagean_penuh), ("sintetis", bagean_sintetis),
              ("fuzz", bagean_fuzz), ("bench", bagean_bench)]
    jeneng_bagean = {jeneng for jeneng, _ in bagean}
    if not JOWO.is_file():
        for jeneng, _ in bagean:
            if not MUNG or jeneng in MUNG:
                lewati(f"bagean {jeneng}",
                       f"binari Jowo bootstrap ora ketemu: {JOWO}")
        print(f"\ntahap4b: 0/0 lulus, 0 gagal, "
              f"{len(LEWATI_ALAT)} dilewati amarga alat ilang")
        return 1
    w = Path(tempfile.mkdtemp(prefix="tahap4b-e2e-"))
    try:
        ling = Lingkungan(w)
        print(f"folder sementara: {w}")
        print("== Kompile jowo-ngarep backend asli (PATH jebakan) ==")
        kode, metu, galat, detik, timeout = lakokake(
            [JOWO, "--backend=asli", "-o", ling.ngarep,
             OYOD / "kompiler" / "ngarep.jowo"],
            w, ling.env, wektu=300)
        print(f"kompile: {detik:.2f} dtk rc={kode}")
        if not cathet("kompile jowo-ngarep backend asli",
                      kode == 0 and not timeout and ling.ngarep.is_file(),
                      ringkes_galat(kode, metu, galat)):
            for jeneng, _ in bagean:
                if not MUNG or jeneng in MUNG:
                    lewati(f"bagean {jeneng}",
                           "jowo-ngarep gagal dikompile backend asli")
            print(f"\ntahap4b: {CACAH - len(GAGAL)}/{CACAH} lulus, "
                  f"{len(GAGAL)} gagal, {len(LEWATI_ALAT)} dilewati "
                  f"amarga alat ilang")
            return 1

        ora_dikenal = MUNG - jeneng_bagean
        if ora_dikenal:
            cathet("TAHAP4B_MUNG jeneng bagean dikenal", False,
                   f"ora dikenal: {sorted(ora_dikenal)}; sing ana: "
                   f"{sorted(jeneng_bagean)}")
        for jeneng, fungsi in bagean:
            if MUNG and jeneng not in MUNG:
                print(f"\n== {jeneng} dilewati (TAHAP4B_MUNG) ==")
                continue
            fungsi(ling)

        log = ling.log_jebakan.read_text() if ling.log_jebakan.exists() else ""
        cathet("jebakan rustc/cargo/cc/gcc/clang/as/ld ora tau ditimbali",
               log == "", log)

        print(f"\ntahap4b: {CACAH - len(GAGAL)}/{CACAH} lulus, "
              f"{len(GAGAL)} gagal, {len(LEWATI_ALAT)} dilewati amarga "
              f"alat ilang, {len(LEWATI_OPSIONAL)} dilewati opsional")
        if LEWATI_ALAT:
            print("LEWATI (alat ilang):")
            for b in LEWATI_ALAT:
                print(f"  - {b}")
        if GAGAL:
            print("GAGAL:")
            for g in GAGAL:
                print(f"  - {g}")
            return 1
        return 1 if LEWATI_ALAT else 0
    finally:
        shutil.rmtree(w, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
