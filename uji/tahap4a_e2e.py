#!/usr/bin/env python3
"""E2E Tahap 4A Jowo v0.11.0: front-end kompiler ditulis Jowo.

Sing dibuktekake: binari pendamping `jowo-ngarep` (kompiler/ngarep.jowo
lan kanca-kancane) dikompile nganggo backend asli menyang folder
sementara kanthi PATH jebakan rustc/cargo/cc/gcc/clang/as/ld sing
gagal yen ditimbali, banjur:

1. CLI --help/--version, halo --ringkes/--ast/--token deterministik
   (kaping pindho padha persis), galat argumen kode metu 2.
2. Korpus kabeh .jowo ing pustaka/, uji/fixtures/contoh-lama/, lan ide-jowo/ nganggo --siji-berkas
   lawan binari utama sintaks siji berkas `jowo rapikake --cithak`:
   ditampa/ditolak kudu padha; sing ditolak kategori Bosok lan
   panggonan baris:kolom kapisan kudu padha.
3. Program wutuh: conto utama pilihan, sintetis impor saben modul
   utama (web gui data sistem media layanan webkit webview2) lan
   sawetara jeneng lawas, editor, lan kompiler/utama.jowo dhewe,
   lawan binari utama `jowo hansip`. Hansip nampa kudu ditampa; Hansip
   nolak kategori sintaks/modul/kode kudu ditolak kategori lan
   panggonan sing padha; Hansip nolak jeneng/jinising/memori oleh
   ditampa front-end (beda tahap, dietung dhewe, dudu gagal).
4. Program sintetis sah/galat: sintaks, indentasi, identifier
   Unicode, wates literal i64/pecahan inf, generik/watak/cekelan/
   cocogake, modul ilang/puteran/alias ganda/alias tabrakan/isi
   modul/jembar/njero pangguna/FFI soname/simbol dilarang/variadic/
   jinising, .jawa, berkas ilang, UTF-8 rusak, berkas >8MiB,
   ekstensi kliru. Dibandhingake kode metu, kategori Bosok, lan
   panggonan lawan Hansip. Galat lingkungan: binari utama metu 1
   tanpa Bosok, jowo-ngarep kudu metu 2 (spek Tahap 4A).
5. Fuzz deterministik wiji tetep 200 kasus: mutasi/potong/acak
   Unicode/indentasi rusak saka conto cilik. Ora oleh ambruk
   (kode metu mung 0/1/2, tanpa sinyal/timeout) lan ditampa/ditolak
   sintaks kudu padha karo rapikake --cithak.
6. Benchmark ringkes: wektu priksa editor lan berkas pustaka gedhe,
   ukuran binari; dicithak, mung gagal yen timeout utawa ditolak.

Suite mandheg dhewe, nyithak ringkesan lulus/gagal lan dhaptar
kegagalan, kode metu 0 mung yen kabeh lulus.

Jalankan saka oyod proyek: python3 uji/tahap4a_e2e.py [jalur-jowo]
Kanggo pangembangan, TAHAP4A_MUNG=cli,korpus,penuh,sintetis,fuzz,bench
mbatesi bagean sing dilakokake (bawaan: kabeh).
"""
import concurrent.futures
import os
import random
import re
import shutil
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
MUNG = {b.strip() for b in os.environ.get("TAHAP4A_MUNG", "").split(",") if b.strip()}

LABEL_KATEGORI = {
    "sintakse salah": "sintaks",
    "module utawa impore salah": "modul",
    "jenenge ora ketemu": "jeneng",
    "jinisinge ora cocog": "jinising",
    "memorine mbebayani": "memori",
    "kodene ora sah": "kode",
}
KATEGORI_BEDA_TAHAP = {"jeneng", "jinising", "memori"}
KATEGORI_KUDU_PADHA = {"sintaks", "modul", "kode"}

CACAH = 0
GAGAL = []
BEDA_TAHAP = []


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
        # Tahap 4B: priksa bawaan saiki semantik; suite 4A iki
        # nguji front-end, dadi nganggo --sintaks (beda tahap
        # jeneng/jinising/memori tetep dietung, dudu gagal).
        return lakokake([self.ngarep, "priksa", berkas, "--sintaks", *extra],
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
             and panggonan(o_teks) == panggonan(f_teks))
    return cathet(jeneng, padha,
                  f"utama {ringkes_galat(o_kode, o_metu, o_galat)}\n"
                  f"front  {ringkes_galat(f_kode, f_metu, f_galat)}")


def banding_penuh(jeneng, utama, front):
    """Utama hansip lawan front-end program wutuh.

    Bali 'beda-tahap' yen Hansip nolak jeneng/jinising/memori nanging
    front-end nampa (iku bener: tahap iku durung digarap front-end).
    """
    o_kode, o_metu, o_galat, _, o_timeout = utama
    f_kode, f_metu, f_galat, _, f_timeout = front
    if o_timeout or f_timeout or f_kode not in (0, 1, 2):
        cathet(jeneng, False,
               f"utama {ringkes_galat(o_kode, o_metu, o_galat)}\n"
               f"front  {ringkes_galat(f_kode, f_metu, f_galat)}")
        return None
    if o_kode == 0:
        cathet(jeneng, f_kode == 0,
               f"Hansip nampa, front nolak: {ringkes_galat(f_kode, f_metu, f_galat)}")
        return None
    if o_kode == 2:
        cathet(jeneng, f_kode == 2,
               f"utama galat lingkungan rc2, front: {ringkes_galat(f_kode, f_metu, f_galat)}")
        return None
    if o_kode != 1:
        cathet(jeneng, False,
               f"utama rc ora dikarepake: {ringkes_galat(o_kode, o_metu, o_galat)}")
        return None
    o_teks, f_teks = teks(o_metu + o_galat), teks(f_metu + f_galat)
    o_kat = kategori(o_teks)
    if o_kat is None:
        # Hansip menolak tanpa Bosok = galat lingkungan di binari
        # pembanding (keluar 1); jowo-ngarep harus keluar 2.
        cathet(jeneng, f_kode == 2 and kategori(f_teks) is None,
               f"utama galat lingkungan {ringkes_galat(o_kode, o_metu, o_galat)}\n"
               f"front  {ringkes_galat(f_kode, f_metu, f_galat)}")
        return None
    if o_kat in KATEGORI_BEDA_TAHAP:
        if f_kode == 0:
            BEDA_TAHAP.append(f"{jeneng} ({o_kat})")
            cathet(jeneng, True)
            return "beda-tahap"
        padha = (f_kode == 1 and kategori(f_teks) == o_kat
                 and panggonan(f_teks) == panggonan(o_teks))
        cathet(jeneng, padha,
               f"utama {ringkes_galat(o_kode, o_metu, o_galat)}\n"
               f"front  {ringkes_galat(f_kode, f_metu, f_galat)}")
        return None
    if o_kat in KATEGORI_KUDU_PADHA:
        padha = (f_kode == 1 and kategori(f_teks) == o_kat
                 and panggonan(f_teks) == panggonan(o_teks))
        cathet(jeneng, padha,
               f"utama {ringkes_galat(o_kode, o_metu, o_galat)}\n"
               f"front  {ringkes_galat(f_kode, f_metu, f_galat)}")
        return None
    cathet(jeneng, False,
           f"kategori utama ora dikenal: {ringkes_galat(o_kode, o_metu, o_galat)}")
    return None


def bagean_cli(ling):
    print("\n== CLI ==")
    halo = OYOD / "uji" / "fixtures" / "contoh-lama" / "halo.jowo"
    for jeneng, argumen, kudu_ana in [
            ("--help", ["--help"], "jowo-ngarep priksa"),
            ("-h", ["-h"], "jowo-ngarep priksa"),
            ("tanpa argumen nampilake pitulung", [], "jowo-ngarep priksa"),
            ("--version 0.34.0", ["--version"], "jowo-ngarep 0.34.0")]:
        kode, metu, galat, _, timeout = ling.front_argumen(argumen)
        cathet(f"cli {jeneng}", kode == 0 and not timeout
               and kudu_ana.encode() in metu,
               ringkes_galat(kode, metu, galat))
    for jeneng, mode, tandha in [
            ("ringkes", [], b"format: jowo-ngarep-ringkes-1"),
            ("--ringkes", ["--ringkes"], b"format: jowo-ngarep-ringkes-1"),
            ("--ast", ["--ast"], b"program @"),
            ("--token", ["--token"], b" eof")]:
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
            ("priksa mode ora dikenal", ["priksa", "--mode=ast", str(halo)])]:
        kode, metu, galat, _, timeout = ling.front_argumen(argumen)
        cathet(f"cli galat argumen {jeneng} rc2",
               kode == 2 and not timeout and b"galat:" in galat,
               ringkes_galat(kode, metu, galat))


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
    print("\n== Program wutuh (lawan hansip) ==")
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
        "uji/fixtures/contoh-lama/hex_editor/utama.jowo", "ide-jowo/inti.jowo",
        "kompiler/utama.jowo",
        # Sengaja salah memori: front-end oleh nampa (beda tahap).
        "uji/fixtures/contoh-lama/galat-dua-mut.jowo", "uji/fixtures/contoh-lama/galat-gantung.jowo",
        "uji/fixtures/contoh-lama/galat-pindah.jowo",
    ]
    tugas = [(f"penuh {c}", OYOD / c) for c in conto]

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
    """(jeneng, {berkas: isi}, berkas_utama, rc_front_dikarepake).

    rc 0 = sah, 1 = Bosok front-end, 2 = galat lingkungan,
    None = beda tahap oleh (Hansip nolak jeneng/jinising/memori).
    Kabeh dibandhingake karo Hansip; rc dikarepake njaga supaya
    kasus pancen nglatih dalan sing dimaksud.
    """
    k = []

    def tambah(jeneng, isi, rc, utama="utama.jowo"):
        if isinstance(isi, (str, bytes)):
            isi = {utama: isi}
        k.append((jeneng, isi, utama, rc))

    # ---- Sah ------------------------------------------------------
    tambah("sintetis sah dhasar", """\
fungsi tambah(a: utuh, b: utuh) -> utuh:
    mbalekake a + b

iki gunggung = 0
kanggo i ing 1 nganti 5:
    gunggung = gunggung + tambah(i, 1)
yen gunggung > 10 lan ora salah:
    nulis "gedhe", gunggung
liyane:
    nulis "cilik"
iki dhaptar = [1, 2, 3]
nulis dhaptar[0], dawa(dhaptar), "teks\\nbaris"
""", 0)
    tambah("sintetis sah indentasi tab lan spasi beda blok", """\
yen bener:
\tnulis "tab"
yen bener:
  nulis "rong spasi"
  yen bener:
      nulis "jero"
""", 0)
    tambah("sintetis sah identifier Unicode",
           "iki café = 1\niki αβγ = 2\niki ꦱꦸꦒꦼꦁ = 3\niki 日本語 = 4\n"
           "nulis café + αβγ + ꦱꦸꦒꦼꦁ + 日本語\n", 0)
    tambah("sintetis sah literal wates i64 lan pecahan", """\
iki gedhe = 9223372036854775807
iki cilik = -9223372036854775808
iki pecahan = 3.14159
iki nol = 0.0
nulis gedhe, cilik, pecahan, nol
""", 0)
    tambah("sintetis sah generik watak cekelan cocogake", """\
wangun Wadhah<T> turunan BisaSalin, BisaPadha:
    isi: T

nglakoni<T> Wadhah<T>:
    fungsi jupuk(awake) -> T:
        mbalekake awake.isi

pamilih Pilihan<T, E> turunan BisaPadha:
    Kasilku(T)
    Kliruku(E)
    Kosong

watak Sumber:
    jinising Asil: BisaKaton
    fungsi jupuk(awake) -> Awake.Asil

wangun Etungan:
    n: utuh

nglakoni Sumber kanggo Etungan:
    jinising Asil = utuh
    fungsi jupuk(awake) -> utuh:
        mbalekake awake.n

fungsi asile<T: Sumber>(x: T) -> T.Asil:
    mbalekake x.jupuk()

iki bonus = 5
iki tambah_bonus = fungsi (x: utuh) -> utuh: x + bonus
iki w = Wadhah { isi: 2 }
nulis w.jupuk(), tambah_bonus(1), asile(Etungan { n: 7 })
iki p: Pilihan<utuh, tulisan> = Pilihan.Kasilku(3)
cocogake p:
    Kasilku(n) yen n > 10: nulis "gedhe"
    Kasilku(n): nulis n
    Kliruku(e): nulis e
    Kosong: nulis "kosong"
""", 0)
    tambah("sintetis sah modul lokal alias lan paket", {
        "utama.jowo": "nganggo hitung\nnganggo toko dadi t\n"
                      "nulis hitung.tikel(2), t.rega(), hitung.PAJAK\n",
        "hitung.jowo": "iki PAJAK = 10\n\nfungsi tikel(n: utuh) -> utuh:\n"
                       "    mbalekake n * 3\n",
        "toko/utama.jowo": "fungsi rega() -> utuh:\n    mbalekake 15000\n",
    }, 0)
    tambah("sintetis sah jembar tataran ndhuwur", """\
wadah cacah: utuh = 0
wadah jeneng: tulisan = "kasir"
fungsi nambah():
    cacah = cacah + 1
nambah()
nulis cacah, jeneng
""", 0)
    tambah("sintetis sah FFI lan variadic GTK", """\
njero "libc.so.6":
    fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"
    fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"
njero "libgobject-2.0.so.0":
    fungsi g_object_set(objek: penunjuk, jeneng: &tulisan, sisa: variadic) -> kosong

nulis abs_c(0 - 42), strlen_c("halo")
""", 0)
    tambah("sintetis sah berkas kosong lan mung komentar",
           "# mung komentar\n\n# ora ana pranyatan\n", 0)
    tambah("sintetis sah CRLF lan tanpa newline pungkasan",
           b"nulis 1\r\nnulis 2", 0)
    tambah("sintetis sah BOM UTF-8", "﻿nulis 1\n", 0)

    # ---- Sintaks / indentasi / literal ----------------------------
    tambah("sintetis galat ekspresi kosong", "iki x = \n", 1)
    tambah("sintetis galat kurung ora ditutup", "nulis (1 + 2\n", 1)
    tambah("sintetis galat titik loro ilang", "yen bener nulis 1\n", 1)
    tambah("sintetis galat tulisan ora ditutup", 'nulis "halo\n', 1)
    tambah("sintetis galat aksara ora dikenal", "iki x = 1 $ 2\n", 1)
    tambah("sintetis galat emoji ing njaba tulisan", "iki x = \U0001f600\n", 1)
    tambah("sintetis galat identifier diwiwiti angka Unicode",
           "iki ١٢٣ = 1\n", 1)
    tambah("sintetis galat indentasi ora cocog", """\
yen bener:
    nulis 1
   nulis 2
""", 1)
    tambah("sintetis galat indentasi mundhak tanpa blok",
           "nulis 1\n    nulis 2\n", 1)
    tambah("sintetis sah indentasi tab padha 4 spasi",
           "yen bener:\n\tnulis 1\n    nulis 2\n", 0)
    tambah("sintetis galat indentasi dedent ora cocog",
           "yen bener:\n        nulis 1\n    nulis 2\n", 1)
    tambah("sintetis galat literal i64 ngluwihi wates",
           "iki x = 9223372036854775808\nnulis x\n", 1)
    tambah("sintetis galat literal i64 ngisor wates",
           "iki x = -9223372036854775809\nnulis x\n", 1)
    tambah("sintetis galat literal pecahan inf",
           "iki x = " + "9" * 400 + ".0\nnulis x\n", 1)
    tambah("sintetis galat generik rusak",
           "wangun Wadhah<T: >:\n    isi: T\nnulis 1\n", 1)
    tambah("sintetis galat watak tanpa isi", "watak Kosong:\nnulis 1\n", 1)
    tambah("sintetis galat cekelan parameter tanpa jinising",
           "iki f = fungsi (x) -> utuh: x + 1\nnulis f(1)\n", 1)
    tambah("sintetis galat cocogake tanpa cabang",
           "iki x = 1\ncocogake x:\nnulis x\n", 1)
    tambah("sintetis galat fungsi ganda", """\
fungsi f() -> utuh:
    mbalekake 1
fungsi f() -> utuh:
    mbalekake 2
nulis f()
""", 1)
    tambah("sintetis galat bita NUL ing sumber", b"nulis 1\n\x00nulis 2\n", 1)

    # ---- Beda tahap (oleh ditampa front-end) ----------------------
    tambah("sintetis beda tahap jeneng ora dikenal",
           "nulis ora_ana_xyz\n", None)
    tambah("sintetis beda tahap jinising ora cocog",
           'iki x: utuh = "halo"\nnulis x\n', None)
    tambah("sintetis beda tahap memori sawise dipindah", """\
fungsi jupuk(s: tulisan) -> tulisan:
    mbalekake s

iki jeneng = "Arin"
iki pindhahan = jupuk(jeneng)
nulis jeneng
""", None)

    # ---- Modul -----------------------------------------------------
    tambah("sintetis galat modul ilang", "nganggo ora_ana_modul_xyz\nnulis 1\n", 1)
    tambah("sintetis galat impor kutip berkas ilang",
           'nganggo "ora-ana.jowo" dadi x\nnulis 1\n', 1)
    tambah("sintetis galat puteran impor", {
        "utama.jowo": "nganggo a\nnulis a.f()\n",
        "a.jowo": "nganggo b\n\nfungsi f() -> utuh:\n    mbalekake b.g()\n",
        "b.jowo": "nganggo a\n\nfungsi g() -> utuh:\n    mbalekake 1\n",
    }, 1)
    tambah("sintetis galat impor awake dhewe",
           'nganggo "utama.jowo" dadi awake\nnulis 1\n', 1)
    tambah("sintetis galat alias ganda",
           "nganggo data dadi x\nnganggo sistem dadi x\nnulis 1\n", 1)
    tambah("sintetis galat alias tabrakan jeneng lokal", """\
fungsi data() -> utuh:
    mbalekake 1
nganggo sistem dadi data
nulis data()
""", 1)
    tambah("sintetis galat alias tabrakan wangun", """\
wangun Data:
    n: utuh
nganggo sistem dadi Data
nulis 1
""", 1)
    tambah("sintetis galat isi modul pranyatan", {
        "utama.jowo": "nganggo a\nnulis a.f()\n",
        "a.jowo": "nulis \"mlaku\"\n\nfungsi f() -> utuh:\n    mbalekake 1\n",
    }, 1)
    tambah("sintetis galat isi modul tetepan ora literal", {
        "utama.jowo": "nganggo a\nnulis a.X\n",
        "a.jowo": "iki X = 1 + 2\n",
    }, 1)
    # Wiwit v0.29.0 jembar modul impor sah (privat modul-e dhewe);
    # sing tetep galat publik wadah. Akses alias.jeneng ditolak uga,
    # nanging panggonan galat utama (kolom pranyatan) lan front-end
    # (kolom ekspresi) beda, mula kasus iku ana ing bootstrap/fuzz/
    # jembar_modul_029, dudu bandhingan panggonan persis ing kene.
    tambah("sintetis sah jembar ing modul impor", {
        "utama.jowo": "nganggo a\nnulis a.f(), a.f()\n",
        "a.jowo": "wadah cacah: utuh = 0\n\nfungsi f() -> utuh:\n"
                  "    cacah = cacah + 1\n    mbalekake cacah\n",
    }, 0)
    tambah("sintetis galat publik wadah ing modul impor", {
        "utama.jowo": "nganggo a\nnulis a.f()\n",
        "a.jowo": "publik wadah cacah: utuh = 0\n\nfungsi f() -> utuh:\n"
                  "    mbalekake cacah\n",
    }, 1)
    tambah("sintetis galat jembar ing njero fungsi", """\
fungsi f():
    wadah x: utuh = 1
nulis 1
""", 1)
    tambah("sintetis galat nganggo ing njero fungsi", """\
fungsi f():
    nganggo data
nulis 1
""", 1)
    tambah("sintetis galat njero extension pangguna",
           "nganggo _gui\nnulis 1\n", 1)
    tambah("sintetis galat blok njero pangguna",
           "njero gui:\n    fungsi f() -> utuh\nnulis 1\n", 1)
    tambah("sintetis galat modul rancu berkas lan paket", {
        "utama.jowo": "nganggo a\nnulis 1\n",
        "a.jowo": "fungsi f() -> utuh:\n    mbalekake 1\n",
        "a/utama.jowo": "fungsi g() -> utuh:\n    mbalekake 2\n",
    }, 1)
    tambah("sintetis galat impor kutip ekstensi kliru", {
        "utama.jowo": 'nganggo "data.txt" dadi d\nnulis 1\n',
        "data.txt": "nulis 1\n",
    }, 1)

    # ---- FFI -------------------------------------------------------
    def ffi(isi_blok, soname="libc.so.6"):
        return f'njero "{soname}":\n{isi_blok}\nnulis 1\n'

    tambah("sintetis galat FFI soname dalan",
           ffi('    fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"',
               "../libc.so.6"), 1)
    tambah("sintetis galat FFI soname tanpa ekstensi",
           ffi('    fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"',
               "libc"), 1)
    tambah("sintetis galat FFI blok kosong", 'njero "libc.so.6":\nnulis 1\n', 1)
    tambah("sintetis galat FFI simbol dilarang printf",
           ffi('    fungsi printf_c(s: &tulisan) -> utuh32 simbol "printf"'), 1)
    tambah("sintetis galat FFI simbol dilarang system",
           ffi('    fungsi system_c(s: &tulisan) -> utuh32 simbol "system"'), 1)
    tambah("sintetis galat FFI simbol dilarang malloc",
           ffi('    fungsi malloc_c(n: utuh) -> penunjuk simbol "malloc"'), 1)
    tambah("sintetis galat FFI simbol ora sah",
           ffi('    fungsi abs_c(n: utuh32) -> utuh32 simbol "abs-1"'), 1)
    tambah("sintetis galat FFI variadic dudu GTK",
           ffi('    fungsi abs_c(n: utuh32, sisa: variadic) -> utuh32 simbol "abs"'), 1)
    tambah("sintetis galat FFI variadic tanpa parameter tetep",
           ffi('    fungsi g_aneh(sisa: variadic) -> kosong',
               "libgobject-2.0.so.0"), 1)
    tambah("sintetis galat FFI variadic ora pungkasan",
           ffi('    fungsi g_aneh(sisa: variadic, n: utuh) -> kosong',
               "libgobject-2.0.so.0"), 1)
    tambah("sintetis galat FFI jinising parameter ora didhukung",
           ffi('    fungsi f_c(s: tulisan) -> utuh simbol "strlen"'), 1)
    tambah("sintetis galat FFI jinising balen ora didhukung",
           ffi('    fungsi f_c() -> &tulisan simbol "getenv"'), 1)
    tambah("sintetis galat FFI parameter kakehan",
           ffi("    fungsi f_c("
               + ", ".join(f"p{i}: utuh" for i in range(13))
               + ') -> utuh simbol "abs"'), 1)
    tambah("sintetis galat FFI jeneng tabrakan builtin",
           ffi('    fungsi ffi_bukak_pustaka(s: &tulisan) -> penunjuk simbol "abs"'), 1)
    tambah("sintetis galat FFI jeneng ganda",
           ffi('    fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"\n'
               '    fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"'), 1)
    tambah("sintetis galat FFI lawas pangguna",
           ffi('    fungsi abs_c(n: utuh32) -> utuh32 lawas'), 1)
    tambah("sintetis galat FFI ing njero fungsi", """\
fungsi f():
    njero "libc.so.6":
        fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"
nulis 1
""", 1)

    # ---- Berkas / lingkungan --------------------------------------
    tambah("sintetis galat berkas .jawa lawas", "nulis 1\n", 2,
           utama="utama.jawa")
    tambah("sintetis galat impor modul .jawa lawas ana berkase", {
        "utama.jowo": "nganggo lawas\nnulis 1\n",
        "lawas.jawa": "nulis 1\n",
    }, 2)
    tambah("sintetis galat ekstensi .txt", "nulis 1\n", 2, utama="utama.txt")
    tambah("sintetis galat tanpa ekstensi", "nulis 1\n", 2, utama="utama")
    tambah("sintetis galat UTF-8 rusak", b'nulis "halo \xff\xfe"\n', 2)
    return k


def bagean_sintetis(ling):
    print("\n== Sintetis sah/galat (lawan hansip) ==")
    oyod = ling.w / "sintetis"
    oyod.mkdir()
    kasus = kasus_sintetis()
    for indeks, (jeneng, berkas_kabeh, utama, rc_karep) in enumerate(kasus):
        wadhah = oyod / f"kasus-{indeks:03d}"
        wadhah.mkdir()
        for relatif, isi in berkas_kabeh.items():
            dalan = wadhah / relatif
            dalan.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(isi, bytes):
                dalan.write_bytes(isi)
            else:
                dalan.write_text(isi, encoding="utf-8")
        berkas = wadhah / utama
        utama = ling.utama_penuh(berkas, wektu=60)
        front = ling.front(berkas, wektu=60)
        asil = banding_penuh(jeneng, utama, front)
        if rc_karep is not None and front[0] != rc_karep:
            cathet(jeneng + " [rc front dikarepake]", False,
                   f"dikarepake rc={rc_karep}, front "
                   f"{ringkes_galat(front[0], front[1], front[2])}; "
                   f"utama {ringkes_galat(utama[0], utama[1], utama[2])}")
        elif rc_karep is None and asil != "beda-tahap" and front[0] != 0:
            # Front-end nolak padha karo Hansip uga oleh, nanging kasus
            # iki dimaksudake mbuktekake beda tahap; catheten wae.
            print(f"CATHEETAN {jeneng}: front nolak padha karo Hansip, "
                  f"dudu beda tahap")

    # Berkas khusus sing ora bisa ditulis minangka isi biasa.
    khusus = oyod / "khusus"
    khusus.mkdir()
    ilang = khusus / "ora-ana.jowo"
    banding_penuh("sintetis galat berkas ilang",
                  ling.utama_penuh(ilang, wektu=30),
                  ling.front(ilang, wektu=30))
    cathet("sintetis galat berkas ilang rc2 front",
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
    print(f"sintetis: {len(kasus)} kasus isi + 4 kasus berkas khusus")


BASIS_FUZZ = [
    """fungsi tambah(a: utuh, b: utuh) -> utuh:
    mbalekake a + b

iki café = tambah(20, 22)
yen café > 40:
    nulis "gedhe", café
liyane:
    nulis "cilik"
kanggo i ing 1 nganti 3:
    nulis i * 2
""",
    """wangun Siswa:
    jeneng: tulisan
    biji: utuh

iki kelas = [Siswa { jeneng: "Arin", biji: 82 }]
iki f = fungsi (x: utuh) -> utuh: x + 1
cocogake kelas[0].biji:
    82: nulis f(1)
    _: nulis "liyane"
""",
    """iki dhaptar = [1, 2, 3]
iki gunggung = 0
nalika gunggung < 10:
    gunggung = gunggung + dhaptar[0]
nulis "gunggung", gunggung, dawa(dhaptar)
iki teks = "halo \\"Jowo\\""
nulis teks
""",
]

POTONGAN_FUZZ = [
    "yen", "liyane:", "fungsi", "iki", "nulis", "nganggo", "njero",
    "(", ")", "[", "]", "{", "}", '"', "'", ":", ",", "=", "==", "+",
    "-", "*", "<", ">", "&owah", "->", "# komentar\n", "\n", "    ",
    "\t", "9223372036854775808", "3.14", "bener", "salah", "café",
    "ꦱꦸꦒꦼꦁ", "\U0001f600", "é", "α", "日本", "\u0301", "$", "@",
    "\\", "cocogake", "watak", "jembar", "variadic", "0", "_",
]


def mutasi_fuzz(rng, basis):
    teks_asli = basis
    jinis = rng.randrange(6)
    if jinis == 0:  # potong ing panggonan acak
        return teks_asli[:rng.randrange(len(teks_asli) + 1)]
    if jinis == 1:  # busak rentang
        wiwit = rng.randrange(len(teks_asli))
        pungkasan = min(len(teks_asli), wiwit + rng.randrange(1, 40))
        return teks_asli[:wiwit] + teks_asli[pungkasan:]
    if jinis == 2:  # selipake potongan acak (kalebu Unicode)
        panggonan = rng.randrange(len(teks_asli) + 1)
        potongan = "".join(rng.choice(POTONGAN_FUZZ)
                           for _ in range(rng.randrange(1, 4)))
        return teks_asli[:panggonan] + potongan + teks_asli[panggonan:]
    if jinis == 3:  # ganti aksara acak
        aksara = list(teks_asli)
        for _ in range(rng.randrange(1, 6)):
            if aksara:
                aksara[rng.randrange(len(aksara))] = rng.choice(
                    "abcxyz0123 \t\n:()[]{}\"'=+-<>#éα\U0001f600")
        return "".join(aksara)
    if jinis == 4:  # rusak indentasi baris acak
        baris = teks_asli.split("\n")
        for _ in range(rng.randrange(1, 4)):
            i = rng.randrange(len(baris))
            baris[i] = rng.choice(["", " ", "  ", "   ", "     ", "\t",
                                   "\t ", " \t"]) + baris[i].lstrip(" \t")
        return "\n".join(baris)
    # Baleni utawa ijolake baris.
    baris = teks_asli.split("\n")
    i = rng.randrange(len(baris))
    if rng.random() < 0.5:
        baris.insert(i, baris[i])
    else:
        j = rng.randrange(len(baris))
        baris[i], baris[j] = baris[j], baris[i]
    return "\n".join(baris)


def bagean_fuzz(ling):
    print("\n== Fuzz deterministik (wiji 20261219, 200 kasus) ==")
    rng = random.Random(20261219)
    wadhah = ling.w / "fuzz"
    wadhah.mkdir()
    berkas_kabeh = []
    for i in range(200):
        basis = BASIS_FUZZ[i % len(BASIS_FUZZ)]
        isi = mutasi_fuzz(rng, basis)
        berkas = wadhah / f"fuzz-{i:03d}.jowo"
        berkas.write_text(isi, encoding="utf-8")
        berkas_kabeh.append((i, berkas, isi))

    def siji(tugas):
        i, berkas, isi = tugas
        utama = ling.utama_siji(berkas, wektu=30)
        front = ling.front(berkas, ["--siji-berkas"], wektu=30)
        return i, isi, utama, front

    ditampa = ditolak = 0
    wiwit = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as kolam:
        asil = list(kolam.map(siji, berkas_kabeh))
    for i, isi, utama, front in asil:
        if utama[0] == 0:
            ditampa += 1
        elif utama[0] == 1:
            ditolak += 1
        lulus = banding_siji(f"fuzz-{i:03d}", utama, front)
        if not lulus:
            print(f"      isi fuzz-{i:03d}: {isi!r}"[:600])
    print(f"fuzz: 200 kasus, utama nampa {ditampa}, nolak {ditolak}, "
          f"{time.monotonic() - wiwit:.1f} dtk (4 worker)")


def bagean_bench(ling):
    print("\n== Benchmark ringkes ==")
    ukuran = ling.ngarep.stat().st_size
    print(f"ukuran binari jowo-ngarep: {ukuran} bita "
          f"({ukuran / 1024:.1f} KiB)")
    cathet("bench binari ana lan ora kosong", ukuran > 0)
    for jeneng, berkas, extra, wates in [
            ("editor program wutuh", OYOD / "ide-jowo/inti.jowo",
             (), 120),
            ("pustaka/gui/asli_windows.jowo siji berkas",
             OYOD / "pustaka/gui/asli_windows.jowo", ("--siji-berkas",), 120),
            ("kompiler/utama.jowo program wutuh", OYOD / "kompiler/utama.jowo",
             (), 120)]:
        kode, metu, galat, detik, timeout = ling.front(
            berkas, extra, wektu=wates)
        print(f"bench priksa {jeneng}: {detik:.2f} dtk rc={kode}")
        cathet(f"bench {jeneng} rampung tanpa timeout",
               kode == 0 and not timeout,
               ringkes_galat(kode, metu, galat))


def main():
    if not JOWO.is_file():
        print(f"GAGAL binari Jowo bootstrap ora ketemu: {JOWO}")
        return 1
    w = Path(tempfile.mkdtemp(prefix="tahap4a-e2e-"))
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
            return 1

        bagean = [("cli", bagean_cli), ("korpus", bagean_korpus),
                  ("penuh", bagean_penuh), ("sintetis", bagean_sintetis),
                  ("fuzz", bagean_fuzz), ("bench", bagean_bench)]
        for jeneng, fungsi in bagean:
            if MUNG and jeneng not in MUNG:
                print(f"\n== {jeneng} dilewati (TAHAP4A_MUNG) ==")
                continue
            fungsi(ling)

        log = ling.log_jebakan.read_text() if ling.log_jebakan.exists() else ""
        cathet("jebakan rustc/cargo/cc/gcc/clang/as/ld ora tau ditimbali",
               log == "", log)

        print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus, {len(GAGAL)} gagal, "
              f"{len(BEDA_TAHAP)} beda tahap (Hansip nolak "
              f"jeneng/jinising/memori, front-end nampa)")
        if BEDA_TAHAP:
            print("BEDA TAHAP:")
            for b in BEDA_TAHAP:
                print(f"  - {b}")
        if GAGAL:
            print("GAGAL:")
            for g in GAGAL:
                print(f"  - {g}")
            return 1
        return 0
    finally:
        shutil.rmtree(w, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
