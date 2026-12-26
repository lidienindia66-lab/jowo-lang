#!/usr/bin/env python3
"""Fuzzing diperluas Jowo v0.45.0: banyak permukaan, satu harness.

Permukaan yang dicakup (mutasi deterministik ber-seed dari korpus
contoh/dokumentasi/uji yang ada di repo):

- hansip   : lexer/parser/Hansip lewat `jowo hansip berkas.jowo`.
             Galat Hansip yang rapi (kode keluar 1 + pesan) = lulus.
- rapi     : `jowo rapikake --cithak` + `jowo peling` atas mutasi;
             hasil rapikake harus idempoten dan tidak mengubah
             diterima/ditolaknya berkas oleh Hansip.
- kompile  : backend asli atas mutasi yang diterima Hansip
             (`jowo berkas -o binari`), binari dijalankan terbatas;
             sebagian dikompile dua kali dan harus byte-sama.
- oracle   : program hasil generate dengan keluaran yang diketahui
             persis (aritmetika, loop, rekursi, dhaptar, tulisan,
             bolean); keluaran binari harus sama persis.
- cithakan : template Laras .cithakan lewat web.cithakan_teks dan
             web.cithakan_kompile_teks+render_rencana (driver Jowo
             dikompile sekali, kasus berkelompok). Bila dua jalur
             sama-sama berhasil, hasilnya harus sama; data berisi
             penanda XSS yang tidak boleh lolos tanpa escape.
- raster   : parser HTML/CSS subset rasterizer (dom/gaya/tata)
             lewat driver Jowo berkelompok; nilai tata letak harus
             berhingga dan tidak negatif.
- manifes  : jowo.proyek/jowo.kunci/dependensi paket lokal lewat
             `jowo kunci`, `jowo hansip`, `jowo bangun`, termasuk
             kasus oracle berlabel yang wajib ditolak (syarat versi
             tidak terpenuhi, kunci tidak cocok, traversal jeneng/
             utama).
- registry : `jowo paket tambah/hapus/pasang/daftar/terbit` atas
             registry direktori lokal (fixture diterbitkan lewat
             terbit, lalu manifest/indeks/manifes/isi/argumen
             dimutasi; oracle pasang/tambah sah dan traversal
             wajib ditolak; tambah gagal wajib mengembalikan
             manifest). Tanpa jaringan: HTTP/HTTPS tidak difuzz.
             Dilewati berlabel bila `jowo paket` belum ada.
- lsp      : JSON-RPC `jowo lsp` bila perintahnya ada (diselidiki
             dengan frame initialize sungguhan); dilewati berlabel
             bila belum ada.

Kriteria gagal di semua permukaan: segfault/sinyal, trap tidak
terkendali (kode keluar di luar 0/1 untuk kompiler, sinyal untuk
binari hasil), hang melewati batas per kasus, keluaran raksasa,
dan keluaran binari yang salah untuk kasus oracle yang diterima.
Hang/keluaran raksasa pada binari hasil mutasi dicatat sebagai
catatan, bukan temuan: mutasi bisa sah membuat program berputar
selamanya, itu bukan bukti bug kompiler. Sinyal pada binari hasil
tetap temuan.

Setiap temuan disimpan (bila --simpan-temuan diberikan) sebagai
reproduksi yang sudah diminimalkan seadanya + README berisi
perintah reproduksi. Harness ini tidak membuktikan apa pun aman
mutlak; ia hanya melaporkan kasus yang benar-benar dijalankan.

Jalankan:
  python3 uji/fuzz_045_e2e.py [jalur-jowo] [--seed N]
      [--wates-detik N] [--permukaan hansip,kompile,...]
      [--simpan-temuan DIR] [--laporan-json BERKAS]
Binari: argumen pertama, $JOWO_BIN, $JOWO, asil/jowo, atau seed
~/workspace/jowo-release-work-0.44.0/binari/jowo.
JOWO_PUSTAKA diarahkan ke pustaka/ repo ini bila belum disetel.
"""
import argparse
import hashlib
import json
import os
import random
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
SEED_BINARI = Path.home() / "workspace/jowo-release-work-0.44.0/binari/jowo"

# Tanda runtuh yang tidak pernah sah di keluaran kompiler/driver.
TANDHA_AMBRUK = (b"panicked", b"stack overflow", b"fatal runtime error",
                 b"RUST_BACKTRACE", b"internal compiler error",
                 b"segmentation fault", b"SIGSEGV", b"SIGABRT")
WATES_WETON = 4 * 1024 * 1024  # batas stdout+stderr per proses


def pilih_binari(argumen):
    if argumen:
        return Path(argumen).resolve()
    for kunci in ("JOWO_BIN", "JOWO"):
        if os.environ.get(kunci):
            return Path(os.environ[kunci]).resolve()
    if (OYOD / "asil" / "jowo").is_file():
        return OYOD / "asil" / "jowo"
    return SEED_BINARI


class Konteks:
    """Keadaan bersama satu jalan harness."""

    def __init__(self, jowo, seed, wates_detik, simpan_temuan):
        self.jowo = jowo
        self.seed = seed
        self.mulai = time.monotonic()
        self.tenggat = self.mulai + wates_detik
        self.simpan_temuan = Path(simpan_temuan) if simpan_temuan else None
        self.temuan = []
        self.kunci_temuan = threading.Lock()
        self.kunci_konfirmasi = threading.Lock()
        self.tmp = Path(tempfile.mkdtemp(prefix="fuzz045-"))
        self.env = dict(os.environ)
        if "JOWO_PUSTAKA" not in self.env:
            self.env["JOWO_PUSTAKA"] = str(OYOD / "pustaka")
        self.env["JOWO_CACHE"] = str(self.tmp / "cache")
        self.env.pop("DISPLAY", None)
        self.env.pop("WAYLAND_DISPLAY", None)

    def sisa(self):
        return self.tenggat - time.monotonic()

    def catat_temuan(self, permukaan, jenis, keterangan, repro,
                     nama_repro, perintah):
        """Simpan temuan; dedupe kasar per (permukaan, jenis, awal keterangan)."""
        with self.kunci_temuan:
            tanda = (permukaan, jenis, keterangan[:80])
            for t in self.temuan:
                if t["_tanda"] == tanda:
                    t["cacah_sama"] += 1
                    return t
            nomor = len(self.temuan) + 1
            temuan = {
                "nomor": nomor, "permukaan": permukaan, "jenis": jenis,
                "keterangan": keterangan, "perintah": perintah,
                "cacah_sama": 1, "_tanda": tanda,
                "_repro": repro, "_nama_repro": nama_repro,
            }
            self.temuan.append(temuan)
            print(f"TEMUAN {nomor} [{permukaan}/{jenis}] {keterangan}",
                  flush=True)
            return temuan

    def tulis_temuan(self):
        if not self.simpan_temuan:
            return
        self.simpan_temuan.mkdir(parents=True, exist_ok=True)
        for t in self.temuan:
            wadhah = self.simpan_temuan / (
                f"{t['nomor']:03d}-{t['permukaan']}-{t['jenis']}")
            wadhah.mkdir(parents=True, exist_ok=True)
            if t["_repro"] is not None:
                (wadhah / t["_nama_repro"]).write_bytes(t["_repro"])
            (wadhah / "README.txt").write_text(
                f"Permukaan: {t['permukaan']}\nJenis: {t['jenis']}\n"
                f"Keterangan: {t['keterangan']}\n"
                f"Kasus sama lain yang teramati: {t['cacah_sama'] - 1}\n"
                f"Seed harness: {self.seed}\n"
                f"Binari: {self.jowo}\n"
                f"Reproduksi:\n  {t['perintah']}\n",
                encoding="utf-8")
            t["wadhah"] = str(wadhah)


def lakokake(kon, perintah, wates, cwd=None, stdin=None, env_tambah=None):
    """Jalankan proses terbatas waktu dan ukuran keluaran.

    Kembalikan dict: kode (negatif = sinyal, None = timeout/dibunuh
    karena keluaran raksasa), metu, galat (bytes, terpotong pada
    batas), macet (bool), raksasa (bool), detik.
    """
    env = dict(kon.env)
    if env_tambah:
        env.update(env_tambah)
    mulai = time.monotonic()
    with tempfile.TemporaryFile() as f_metu, \
            tempfile.TemporaryFile() as f_galat:
        try:
            p = subprocess.Popen(
                perintah, cwd=str(cwd) if cwd else None, env=env,
                stdin=subprocess.PIPE if stdin is not None
                else subprocess.DEVNULL,
                stdout=f_metu, stderr=f_galat,
                start_new_session=True)
        except OSError as e:
            return {"kode": None, "metu": b"", "galat": str(e).encode(),
                    "macet": False, "raksasa": False,
                    "detik": time.monotonic() - mulai, "gagal_mulai": True}
        if stdin is not None:
            try:
                p.stdin.write(stdin)
                p.stdin.close()
            except (BrokenPipeError, OSError):
                pass
        macet = raksasa = False
        while True:
            kode = p.poll()
            if kode is not None:
                break
            if time.monotonic() - mulai > wates:
                macet = True
                break
            if f_metu.tell() + f_galat.tell() > WATES_WETON:
                # tell() pada berkas yang ditulis proses anak tidak
                # selalu mutakhir; periksa ukuran lewat fstat.
                pass
            if (os.fstat(f_metu.fileno()).st_size
                    + os.fstat(f_galat.fileno()).st_size > WATES_WETON):
                raksasa = True
                break
            time.sleep(0.002)
        if macet or raksasa:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
            kode = p.wait()
        f_metu.seek(0)
        f_galat.seek(0)
        return {"kode": None if (macet or raksasa) else kode,
                "metu": f_metu.read(WATES_WETON),
                "galat": f_galat.read(WATES_WETON),
                "macet": macet, "raksasa": raksasa,
                "detik": time.monotonic() - mulai, "gagal_mulai": False}


def masalah_proses(asil, kode_sah=(0, 1)):
    """Daftar masalah ketahanan dari satu hasil proses kompiler."""
    masalah = []
    if asil["gagal_mulai"]:
        masalah.append("proses gagal dimulai: "
                       + asil["galat"][:120].decode("utf-8", "replace"))
    if asil["macet"]:
        masalah.append("macet melewati batas waktu")
    if asil["raksasa"]:
        masalah.append("keluaran raksasa melewati batas")
    kode = asil["kode"]
    if kode is not None and kode not in kode_sah:
        masalah.append(f"kode keluar {kode}"
                       + (f" (sinyal {-kode})" if kode < 0 else ""))
    for tandha in TANDHA_AMBRUK:
        if tandha in asil["metu"] or tandha in asil["galat"]:
            masalah.append(f"tanda runtuh {tandha.decode()!r} di keluaran")
    if b"\x00" in asil["metu"] or b"\x00" in asil["galat"]:
        masalah.append("bita NUL di keluaran")
    return masalah


def konfirmasi_macet(kon, perintah, wates, cwd=None):
    """Ulangi kasus macet sendirian dengan batas longgar.

    Di VM bersama, 3 pekerja + beban lain membuat kompile sah
    5-10 detik melewati batas; hang hanya temuan bila ulangan
    sekuensial ini juga macet. Kembalikan hasil ulangan.
    """
    with kon.kunci_konfirmasi:
        return lakokake(kon, perintah, wates, cwd=cwd)


def ringkas_bita(b, wates=300):
    return b[:wates].decode("utf-8", "replace").replace("\n", " | ")


# ---------------------------------------------------------------- korpus

def muat_korpus_jowo():
    """Seed .jowo dari contoh/, cuplikan dokumentasi, dan uji/fixtures."""
    korpus = []
    for dalan in sorted((OYOD / "contoh").rglob("*.jowo")):
        isi = dalan.read_bytes()
        if 0 < len(isi) <= 16384:
            korpus.append((str(dalan.relative_to(OYOD)), isi))
    pola = re.compile(r"```jowo\n(.*?)```", re.S)
    for dalan in sorted((OYOD / "dokumentasi").glob("*.md")):
        teks = dalan.read_text(encoding="utf-8", errors="replace")
        for i, m in enumerate(pola.finditer(teks)):
            isi = m.group(1).encode()
            if 0 < len(isi) <= 8192:
                korpus.append((f"{dalan.name}#cuplikan{i}", isi))
    for dalan in sorted((OYOD / "uji" / "fixtures").rglob("*.jowo")):
        isi = dalan.read_bytes()
        if 0 < len(isi) <= 16384:
            korpus.append((str(dalan.relative_to(OYOD)), isi))
    # Seed buatan tangan yang kaya fitur, supaya mutasi menyentuh
    # banyak jalur Hansip/backend sekaligus.
    korpus.append(("buatan/sugih", BENIH_SUGIH.encode()))
    korpus.append(("buatan/async-wadah", BENIH_ASYNC.encode()))
    # Dedupe berdasarkan isi.
    katon, unik = set(), []
    for jeneng, isi in korpus:
        kunci = hashlib.sha256(isi).digest()
        if kunci not in katon:
            katon.add(kunci)
            unik.append((jeneng, isi))
    return unik


BENIH_SUGIH = '''wadah cacah: utuh = 0
wangun Panganggo:
    jeneng: tulisan
    umur: utuh
    biji: dhaptar<utuh>
pamilih Kahanan:
    Siap
    Gagal(tulisan)
fungsi golek(peta_skor: &peta<tulisan, utuh>, kunci: tulisan) -> mbokmenawa<utuh>:
    mbalekake jupuk(peta_skor, kunci)
fungsi utama() -> utuh:
    iki wong = Panganggo { jeneng: "Arin", umur: 20, biji: [1, 2, 3] }
    iki total = 0
    kanggo b ing wong.biji:
        total = total + b
    yen total > 3 lan wong.umur >= 20:
        nulis wong.jeneng, total
    liyane:
        nulis "cilik"
    cocogake golek({"a": 1}, "a"):
        Ana(n):
            nulis n
        OraAna:
            nulis "ora ana"
    mbalekake total
nulis utama()
'''

BENIH_ASYNC = '''wadah umom gunggung: atom_utuh = gawe_atom(0)
bebarengan fungsi kerja(n: utuh) -> utuh:
    ngenteni turu_milidhetik(1)
    mbalekake n * 2
fungsi utama() -> utuh:
    iki asil = lakokake_bebarengan(kerja(21))
    nulis asil
    mbalekake asil
nulis utama()
'''


def muat_korpus_cithakan():
    korpus = []
    for oyod in ("contoh-laras/cithakan", "contoh-ruang-jowo/cithakan",
                 "contoh-situs-skrip/_cithakan"):
        for dalan in sorted((OYOD / oyod).rglob("*.cithakan")):
            isi = dalan.read_bytes()
            if 0 < len(isi) <= 16384:
                korpus.append((str(dalan.relative_to(OYOD)), isi))
    korpus.append(("buatan/dhasar", (
        "<h1>{{ judhul }}</h1>{% yen aktif %}<p>{{ jeneng }}</p>"
        "{% liyane %}<p>mati</p>{% rampung %}"
        "{% kanggo b ing biji %}<li>{{ indeks }}:{{ b }}</li>{% rampung %}"
        "{% csrf %}<a href=\"{{ url_publik }}\">{{ sapa }}</a>"
    ).encode()))
    return korpus


def muat_korpus_raster():
    korpus = []
    for dalan in (OYOD / "ide-jowo/aset-raster/index.html",
                  OYOD / "ide-jowo/aset/index.html"):
        if dalan.is_file():
            korpus.append((str(dalan.relative_to(OYOD)),
                           dalan.read_bytes()[:32768]))
    korpus.append(("buatan/kaya", BENIH_HTML.encode()))
    return korpus


BENIH_HTML = """<!DOCTYPE html><html><head><style>
body { margin: 0; font-size: 16px; color: #222; background: #fff; }
.kothak { display: flex; flex-direction: row; gap: 8px; padding: 12px;
          width: 80%; max-width: 720px; border: 1px solid #999; }
#x { width: 200px; height: 48px; background: rgb(10, 20, 30);
     color: hsl(120, 50%, 40%); font-weight: bold; }
p.teks { line-height: 1.5; margin: 4px 0; }
@media (max-width: 400px) { .kothak { flex-direction: column; } }
a:hover { color: #06c; }
</style></head><body>
<div class="kothak"><div id="x">Halo &amp; sugeng</div>
<p class="teks">Isi <b>kandel</b> lan <a href="https://example.invalid/">tautan</a></p>
<input type="text" value="isian"><button data-prentah="uji">Pencet</button>
<ul><li>siji</li><li>loro</li></ul></div>
</body></html>
"""


# ---------------------------------------------------------------- mutasi

TEMBUNG_KUNCI = [
    "iki", "owah", "yen", "liyane", "nalika", "kanggo", "ing", "nganti",
    "fungsi", "mbalekake", "wangun", "pamilih", "cocogake", "nganggo",
    "publik", "wadah", "umom", "bebarengan", "ngenteni", "bebaya",
    "aman", "njaba", "njero", "dinamis", "watak", "nglakoni", "dhewe",
    "bener", "salah", "utuh", "pecahan", "tulisan", "bolean", "dhaptar",
    "peta", "mbokmenawa", "asil", "lan", "utawa", "ora", "mandheg",
    "terusake", "nulis", "dadi", "tetep", "selawase", "nyekel", "pindhah",
    "turunan", "jinising", "variadic", "ngasilake", "coba", "gabungan",
    "paket", "gawan", "ngendi", "tandha", "abstrak", "warisan",
    "pangolah", "fungsi", "bolean",
]
ANGKA_EKSTREM = ["0", "1", "-1", "9223372036854775807",
                 "9223372036854775808", "-9223372036854775808",
                 "18446744073709551615", "99999999999999999999999999999",
                 "0x", "0b2", "1e999", "1.5e-999", "00", "1_000", ".5",
                 "5.", "0o17"]
SISIPAN = [b"\x00", b"\xff\xfe", b"\xc3\x28", b"\xef\xbb\xbf", b"\t",
           b"    ", b"(", b")", b"{{", b"}}", b"{%", b"%}", b'"', b"'",
           b"\\", b"\xe2\x80\xa8", "ꦲꦤꦕꦫꦏ".encode(), "😀".encode(),
           b" yen bener:", b" nalika bener:", b"/*", b"*/", b"#",
           b"999999999999999999999", b"../", b"../../etc/passwd"]


def mutasi_bita(rng, isi):
    """Mutasi tingkat bita: potong, balik, sisip, duplikat potongan."""
    data = bytearray(isi)
    for _ in range(rng.randint(1, 4)):
        if not data:
            data += rng.choice(SISIPAN)
            continue
        cara = rng.randrange(6)
        pos = rng.randrange(len(data) + 1)
        if cara == 0 and len(data) > 1:  # potong
            data = data[:rng.randrange(len(data))]
        elif cara == 1:  # sisip sisipan galak
            data[pos:pos] = rng.choice(SISIPAN)
        elif cara == 2 and pos < len(data):  # balik satu bita
            data[pos] ^= 1 << rng.randrange(8)
        elif cara == 3:  # duplikat potongan
            wiwit = rng.randrange(len(data))
            dawa = rng.randint(1, max(1, min(200, len(data) - wiwit)))
            data[pos:pos] = data[wiwit:wiwit + dawa]
        elif cara == 4 and len(data) > 2:  # hapus potongan
            wiwit = rng.randrange(len(data))
            dawa = rng.randint(1, max(1, min(200, len(data) - wiwit)))
            del data[wiwit:wiwit + dawa]
        else:  # tukar dua potongan
            a = rng.randrange(len(data))
            b = rng.randrange(len(data))
            data[a], data[b] = data[b], data[a]
    return bytes(data[:65536])


def mutasi_teks(rng, isi):
    """Mutasi tingkat token/baris; hasil tetap teks UTF-8 sah."""
    try:
        teks = isi.decode("utf-8")
    except UnicodeDecodeError:
        return mutasi_bita(rng, isi)
    for _ in range(rng.randint(1, 3)):
        cara = rng.randrange(7)
        baris = teks.split("\n")
        if cara == 0 and baris:  # hapus/duplikat/tukar baris
            i = rng.randrange(len(baris))
            sub = rng.randrange(3)
            if sub == 0:
                del baris[i]
            elif sub == 1:
                baris.insert(i, baris[i])
            elif len(baris) > 1:
                j = rng.randrange(len(baris))
                baris[i], baris[j] = baris[j], baris[i]
            teks = "\n".join(baris)
        elif cara == 1:  # ganti kata kunci dengan kata kunci lain
            tembung = re.findall(r"[A-Za-z_][A-Za-z0-9_]*", teks)
            if tembung:
                lawas = rng.choice(tembung)
                teks = re.sub(r"\b" + re.escape(lawas) + r"\b",
                              rng.choice(TEMBUNG_KUNCI), teks, count=1)
        elif cara == 2:  # angka ekstrem
            if re.search(r"\d", teks):
                teks = re.sub(r"\d+(?:\.\d+)?", rng.choice(ANGKA_EKSTREM),
                              teks, count=1)
            else:
                teks += "\nnulis " + rng.choice(ANGKA_EKSTREM) + "\n"
        elif cara == 3:  # rusak indentasi
            if baris:
                i = rng.randrange(len(baris))
                baris[i] = rng.choice(["", " ", "  ", "\t", "        ",
                                       " \t "]) + baris[i].lstrip()
                teks = "\n".join(baris)
        elif cara == 4:  # kurung/operator bersarang
            sisipan = rng.choice([
                "(" * rng.randint(5, 200), ")" * rng.randint(5, 200),
                " + 1" * rng.randint(5, 100), " * 2" * rng.randint(5, 60),
                "[" * rng.randint(5, 100), "<" * rng.randint(5, 50),
                " yen bener:" * rng.randint(2, 20),
                "{{ " + "x" * rng.randint(10, 500) + " }}",
                "{%" + " yen bener" * rng.randint(2, 30) + " %}",
            ])
            pos = rng.randrange(len(teks) + 1)
            teks = teks[:pos] + sisipan + teks[pos:]
        elif cara == 5:  # buka kutip tulisan / sisip penanda template
            pos = rng.randrange(len(teks) + 1)
            teks = (teks[:pos] + rng.choice(
                ['"', "'", "{{", "}}", "{%", "%}", "{{{", "}}}",
                 "{% rampung %}", "{% yen bener %}", "<div>", "</div>",
                 "<style>", "width: 999999999px;", "color: #zzz;"])
                + teks[pos:])
        else:  # duplikat blok teks
            if len(teks) > 10:
                wiwit = rng.randrange(len(teks) - 5)
                dawa = rng.randint(5, min(1000, len(teks) - wiwit))
                pos = rng.randrange(len(teks) + 1)
                teks = teks[:pos] + teks[wiwit:wiwit + dawa] + teks[pos:]
    return teks.encode()[:65536]


def mutasi(rng, isi):
    return mutasi_bita(rng, isi) if rng.random() < 0.4 \
        else mutasi_teks(rng, isi)


def gawe_kasus(korpus, cacah, seed, ekstrem):
    """Daftar kasus deterministik: ekstrem tetap + mutasi ber-seed."""
    kasus = [(f"ekstrem/{jeneng}", isi) for jeneng, isi in ekstrem]
    rng = random.Random(seed)
    for i in range(cacah):
        jeneng, isi = korpus[rng.randrange(len(korpus))]
        kasus.append((f"mutasi-{i}/{jeneng}", mutasi(rng, isi)))
    return kasus


def minimalake(isi, predikat, wates_langkah=60, wates_detik=45):
    """Kecilkan reproduksi: buang baris/potongan selama predikat tahan.

    predikat(bytes) -> bool, True bila kegagalan masih terjadi.
    Anggaran langkah dibatasi supaya minimisasi tidak makan waktu.
    """
    langkah = [0]
    tenggat = time.monotonic() + wates_detik

    def coba(cal):
        if langkah[0] >= wates_langkah or cal == isi or not cal \
                or time.monotonic() > tenggat:
            return False
        langkah[0] += 1
        try:
            return bool(predikat(cal))
        except Exception:
            return False

    saiki = isi
    # Buang baris satu per satu (kasar lalu halus lewat pengulangan).
    owah = True
    while owah and langkah[0] < wates_langkah:
        owah = False
        baris = saiki.split(b"\n")
        if len(baris) <= 1:
            break
        i = 0
        while i < len(baris) and langkah[0] < wates_langkah:
            cal = b"\n".join(baris[:i] + baris[i + 1:])
            if coba(cal):
                saiki = cal
                baris = saiki.split(b"\n")
                owah = True
            else:
                i += 1
    # Potong ekor separuh-separuh.
    while len(saiki) > 16 and langkah[0] < wates_langkah:
        cal = saiki[:len(saiki) // 2]
        if coba(cal):
            saiki = cal
        else:
            break
    return saiki


# ---------------------------------------------------------------- hansip

EKSTREM_JOWO = [
    ("kosong", b""),
    ("komentar-thok", b"# mung komentar\n"),
    ("nul", b"nulis 1\x00\n"),
    ("utf8-rusak", b"nulis \"\xff\xfe\"\n"),
    ("bom", b"\xef\xbb\xbfnulis 1\n"),
    ("crlf", b"iki x = 1\r\nnulis x\r\n"),
    ("kurung-jero", ("nulis " + "(" * 5000 + "1" + ")" * 5000 + "\n").encode()),
    ("kurung-bukak-thok", ("nulis " + "(" * 20000 + "\n").encode()),
    ("rante-operator", ("nulis " + "1 + " * 5000 + "1\n").encode()),
    ("blok-jero", "".join("    " * i + "yen bener:\n" for i in range(300)).encode()
     + ("    " * 300 + "nulis 1\n").encode()),
    ("tulisan-gedhe", ('nulis "' + "a" * 200000 + '"\n').encode()),
    ("baris-akeh", b"nulis 1\n" * 20000),
    ("angka-raksasa", b"nulis 99999999999999999999999999999999999999999\n"),
    ("jeneng-unicode", "iki ꦲꦤꦕ = 1\nnulis ꦲꦤꦕ\n".encode()),
    ("emoji", "nulis \"😀😀😀\"\n".encode()),
    ("rekursi-tipe", b"wangun A:\n    x: dhaptar<A>\n"),
    ("impor-dhewe", b"nganggo dhewe.utama\n"),
    ("impor-traversal", b"nganggo \"../../../etc/passwd\"\n"),
    ("kutip-bukak", b'nulis "ora ditutup\n'),
    ("tab-indentasi", b"yen bener:\n\tnulis 1\n"),
]


IMPOR_GEDHE = re.compile(
    rb"nganggo (laras|web|trapan|gui|layanan|webkit|webview2|skrip)\b")


def wates_kanggo(isi, dhasar):
    """Impor modul besar (laras/web/...) dan berkas sangat besar sah
    memakan detik-detik Hansip/kompile; batasnya diskala supaya
    tidak jadi temuan palsu. Kelambatan tetap dicatat statistik."""
    wates = dhasar + len(isi) / 20000.0
    if IMPOR_GEDHE.search(isi):
        wates = max(wates, 30)
    return wates


def permukaan_hansip(kon, cacah, pekerja):
    korpus = muat_korpus_jowo()
    # Korpus asli juga diperiksa apa adanya (bukan temuan bila ditolak
    # rapi; cuplikan dokumentasi memang banyak yang berupa potongan).
    # Seed berimpor besar tidak masuk kolam mutasi: satu kasusnya
    # memakan detik, ribuan mutasi akan habis untuk itu saja.
    kolam_mutasi = [(j, i) for j, i in korpus
                    if not IMPOR_GEDHE.search(i)]
    kasus = [(f"asli/{j}", isi) for j, isi in korpus]
    kasus += gawe_kasus(kolam_mutasi, cacah, kon.seed + 101,
                        EKSTREM_JOWO)
    statistik = {"kasus": 0, "ditampa": 0, "ditolak_rapi": 0,
                 "gagal": 0, "korpus": len(korpus),
                 "korpus_mutasi": len(kolam_mutasi)}
    ditampa = []
    paling_alon = []
    kunci = threading.Lock()
    wadhah = kon.tmp / "hansip"
    wadhah.mkdir(exist_ok=True)

    def siji(pasangan):
        idx, (jeneng, isi) = pasangan
        if kon.sisa() <= 0:
            return
        berkas = wadhah / f"kasus-{idx % (pekerja * 4)}.jowo"
        # Tiap utas menulis berkasnya sendiri lewat nama unik per idx
        # modulo; tabrakan dihindari karena jumlah pekerja terbatas
        # dan berkas ditulis sebelum proses dimulai.
        berkas = wadhah / f"kasus-{threading.get_ident()}.jowo"
        berkas.write_bytes(isi)
        asil = lakokake(kon, [str(kon.jowo), "hansip", str(berkas)],
                        wates_kanggo(isi, 5))
        if asil["macet"]:
            asil = konfirmasi_macet(
                kon, [str(kon.jowo), "hansip", str(berkas)], 60)
            if not asil["macet"]:
                with kunci:
                    statistik["macet_palsu_beban"] = \
                        statistik.get("macet_palsu_beban", 0) + 1
        masalah = masalah_proses(asil)
        if asil["kode"] == 1 and not asil["galat"].strip():
            masalah.append("ditolak tanpa pesan galat")
        if asil["kode"] == 0 and b"Hansip:" not in asil["metu"]:
            masalah.append("diterima tanpa laporan Hansip")
        with kunci:
            statistik["kasus"] += 1
            paling_alon.append((round(asil["detik"], 2), jeneng,
                                len(isi)))
            if asil["kode"] == 0:
                statistik["ditampa"] += 1
                if len(ditampa) < 4000:
                    ditampa.append((jeneng, isi))
            elif asil["kode"] == 1:
                statistik["ditolak_rapi"] += 1
        if masalah:
            with kunci:
                statistik["gagal"] += 1

            def predikat(cal):
                berkas2 = wadhah / f"min-{threading.get_ident()}.jowo"
                berkas2.write_bytes(cal)
                a2 = lakokake(kon, [str(kon.jowo), "hansip", str(berkas2)],
                              wates_kanggo(cal, 5))
                return bool(masalah_proses(a2))

            repro = minimalake(isi, predikat)
            kon.catat_temuan(
                "hansip", "ambruk",
                f"{jeneng}: {'; '.join(masalah)} :: "
                f"{ringkas_bita(asil['galat'] or asil['metu'])}",
                repro, "repro.jowo",
                f"JOWO_PUSTAKA={OYOD}/pustaka {kon.jowo} hansip repro.jowo")

    mulai = time.monotonic()
    with ThreadPoolExecutor(max_workers=pekerja) as kolam:
        list(kolam.map(siji, enumerate(kasus)))
    statistik["detik"] = round(time.monotonic() - mulai, 2)
    statistik["paling_alon"] = sorted(paling_alon, reverse=True)[:5]
    return statistik, ditampa


def permukaan_rapi(kon, cacah, pekerja):
    """rapikake --cithak + peling atas mutasi segar."""
    korpus = [(j, i) for j, i in muat_korpus_jowo()
              if not IMPOR_GEDHE.search(i)]
    kasus = gawe_kasus(korpus, cacah, kon.seed + 202, EKSTREM_JOWO[:8])
    statistik = {"kasus": 0, "rapi_ok": 0, "rapi_ditolak": 0,
                 "peling_ok": 0, "gagal": 0}
    kunci = threading.Lock()
    wadhah = kon.tmp / "rapi"
    wadhah.mkdir(exist_ok=True)

    def siji(pasangan):
        idx, (jeneng, isi) = pasangan
        if kon.sisa() <= 0:
            return
        berkas = wadhah / f"kasus-{threading.get_ident()}.jowo"
        berkas.write_bytes(isi)
        masalah = []
        rapi = lakokake(kon, [str(kon.jowo), "rapikake", "--cithak",
                              str(berkas)], 5)
        masalah += [f"rapikake: {m}" for m in masalah_proses(rapi)]
        peling = lakokake(kon, [str(kon.jowo), "peling", str(berkas)], 5)
        masalah += [f"peling: {m}" for m in masalah_proses(peling)]
        if rapi["kode"] == 0 and not masalah:
            # Idempoten: rapikake hasil rapikake harus sama persis.
            berkas2 = wadhah / f"rapi2-{threading.get_ident()}.jowo"
            berkas2.write_bytes(rapi["metu"])
            rapi2 = lakokake(kon, [str(kon.jowo), "rapikake", "--cithak",
                                   str(berkas2)], 5)
            if rapi2["kode"] != 0:
                masalah.append("hasil rapikake ditolak rapikake lagi: "
                               + ringkas_bita(rapi2["galat"], 160))
            elif rapi2["metu"] != rapi["metu"]:
                masalah.append("rapikake tidak idempoten")
            # Diterima/ditolak Hansip tidak boleh berubah karena rapi.
            h1 = lakokake(kon, [str(kon.jowo), "hansip", str(berkas)],
                          wates_kanggo(isi, 5))
            h2 = lakokake(kon, [str(kon.jowo), "hansip", str(berkas2)],
                          wates_kanggo(isi, 5))
            if (h1["kode"] == 0) != (h2["kode"] == 0):
                masalah.append(
                    f"Hansip berubah sesudah rapikake: {h1['kode']} -> "
                    f"{h2['kode']}")
        with kunci:
            statistik["kasus"] += 1
            if rapi["kode"] == 0:
                statistik["rapi_ok"] += 1
            elif rapi["kode"] == 1:
                statistik["rapi_ditolak"] += 1
            if peling["kode"] in (0, 1):
                statistik["peling_ok"] += 1
        if masalah:
            with kunci:
                statistik["gagal"] += 1
            kon.catat_temuan(
                "rapi", "ora-konsisten",
                f"{jeneng}: {'; '.join(masalah)}",
                isi, "repro.jowo",
                f"JOWO_PUSTAKA={OYOD}/pustaka {kon.jowo} rapikake "
                f"--cithak repro.jowo")

    mulai = time.monotonic()
    with ThreadPoolExecutor(max_workers=pekerja) as kolam:
        list(kolam.map(siji, enumerate(kasus)))
    statistik["detik"] = round(time.monotonic() - mulai, 2)
    return statistik


# ---------------------------------------------------------------- kompile

# Token yang membuat binari hasil mutasi tidak dijalankan (hanya
# dikompile): server/jaringan/berkas/FFI bisa menggantung atau
# menyentuh lingkungan, dan itu bukan yang diuji di sini.
TOKEN_BEBAYA_LAKU = (b"nganggo web", b"nganggo gui", b"nganggo trapan",
                     b"nganggo layanan", b"njaba", b"bebaya",
                     b"rute_mlaku", b"layani", b"mbusak_berkas",
                     b"nulis_berkas", b"prentah_sistem", b"soket",
                     b"nganggo laras", b"nganggo skrip")


def permukaan_kompile(kon, ditampa, cacah, cacah_deterministik, pekerja):
    """Kompile mutasi yang diterima Hansip; jalankan binari terbatas."""
    rng = random.Random(kon.seed + 303)
    calon = [(j, i) for j, i in ditampa if not IMPOR_GEDHE.search(i)]
    rng.shuffle(calon)
    calon = calon[:cacah]
    statistik = {"kasus": 0, "kompile_ok": 0, "kompile_ditolak": 0,
                 "binari_mlaku": 0, "binari_trap_terkendali": 0,
                 "binari_macet_catatan": 0, "binari_raksasa_catatan": 0,
                 "deterministik_dipriksa": 0, "gagal": 0}
    kunci = threading.Lock()
    wadhah = kon.tmp / "kompile"
    wadhah.mkdir(exist_ok=True)

    def siji(pasangan):
        idx, (jeneng, isi) = pasangan
        if kon.sisa() <= 0:
            return
        papan = wadhah / f"p{threading.get_ident()}"
        papan.mkdir(exist_ok=True)
        berkas = papan / "kasus.jowo"
        berkas.write_bytes(isi)
        binari = papan / "kasus-bin"
        if binari.exists():
            binari.unlink()
        asil = lakokake(kon, [str(kon.jowo), str(berkas), "-o",
                              str(binari)], wates_kanggo(isi, 15))
        if asil["macet"]:
            asil = konfirmasi_macet(
                kon, [str(kon.jowo), str(berkas), "-o", str(binari)], 90)
            if not asil["macet"]:
                with kunci:
                    statistik["macet_palsu_beban"] = \
                        statistik.get("macet_palsu_beban", 0) + 1
        masalah = [f"kompile: {m}" for m in masalah_proses(asil)]
        if asil["kode"] == 1 and b"Bosok!" in asil["galat"]:
            # Hansip menerima tetapi kompile menolak sebagai Bosok:
            # gerbang yang sama seharusnya memberi keputusan sama.
            masalah.append("Hansip menerima, kompile menolak Bosok: "
                           + ringkas_bita(asil["galat"], 200))
        with kunci:
            statistik["kasus"] += 1
            if asil["kode"] == 0:
                statistik["kompile_ok"] += 1
            elif asil["kode"] == 1:
                statistik["kompile_ditolak"] += 1
        if asil["kode"] == 0 and binari.is_file() and not masalah:
            if idx < cacah_deterministik:
                binari2 = papan / "kasus-bin2"
                asil2 = lakokake(kon, [str(kon.jowo), str(berkas), "-o",
                                       str(binari2)],
                                 wates_kanggo(isi, 15))
                if asil2["macet"]:
                    asil2 = konfirmasi_macet(
                        kon, [str(kon.jowo), str(berkas), "-o",
                              str(binari2)], 90)
                with kunci:
                    statistik["deterministik_dipriksa"] += 1
                if asil2["macet"]:
                    masalah.append("kompile kedua macet (terkonfirmasi)")
                elif asil2["kode"] != 0 or not binari2.is_file():
                    masalah.append(
                        f"kompile kedua gagal kode={asil2['kode']}: "
                        + ringkas_bita(asil2["galat"], 160))
                elif binari.read_bytes() != binari2.read_bytes():
                    masalah.append("kompile dua kali tidak byte-sama")
            if not any(t in isi for t in TOKEN_BEBAYA_LAKU):
                laku = lakokake(kon, [str(binari)], 3, cwd=papan)
                with kunci:
                    if laku["macet"]:
                        statistik["binari_macet_catatan"] += 1
                    elif laku["raksasa"]:
                        statistik["binari_raksasa_catatan"] += 1
                    elif laku["kode"] == 0:
                        statistik["binari_mlaku"] += 1
                    elif laku["kode"] is not None and laku["kode"] > 0:
                        statistik["binari_trap_terkendali"] += 1
                if laku["kode"] is not None and laku["kode"] < 0:
                    masalah.append(
                        f"binari hasil mati sinyal {-laku['kode']}: "
                        + ringkas_bita(laku["galat"], 200))
                for tandha in TANDHA_AMBRUK:
                    if tandha in laku["galat"]:
                        masalah.append("tanda runtuh di stderr binari: "
                                       + tandha.decode())
        if masalah:
            with kunci:
                statistik["gagal"] += 1
            kon.catat_temuan(
                "kompile", "ambruk",
                f"{jeneng}: {'; '.join(masalah)}",
                isi, "repro.jowo",
                f"JOWO_PUSTAKA={OYOD}/pustaka {kon.jowo} repro.jowo "
                f"-o repro-bin && ./repro-bin")

    mulai = time.monotonic()
    with ThreadPoolExecutor(max_workers=pekerja) as kolam:
        list(kolam.map(siji, enumerate(calon)))
    statistik["detik"] = round(time.monotonic() - mulai, 2)
    return statistik


# ---------------------------------------------------------------- oracle

def _ekspresi_oracle(rng, jero):
    """Ekspresi utuh + nilai Python-nya (semantik Jowo: bagi potong
    ke nol, modulo se-tanda pembagi-awal, nilai dibatasi kecil)."""
    if jero == 0 or rng.random() < 0.3:
        n = rng.randint(-50, 50)
        return (f"({n})" if n < 0 else str(n)), n
    kiwa_teks, kiwa = _ekspresi_oracle(rng, jero - 1)
    tengen_teks, tengen = _ekspresi_oracle(rng, jero - 1)
    op = rng.choice(["+", "-", "*", "/", "%"])
    if op in ("/", "%") and tengen == 0:
        tengen_teks, tengen = "7", 7
    if op == "+":
        nilai = kiwa + tengen
    elif op == "-":
        nilai = kiwa - tengen
    elif op == "*":
        nilai = kiwa * tengen
    elif op == "/":
        nilai = abs(kiwa) // abs(tengen)
        if (kiwa < 0) != (tengen < 0):
            nilai = -nilai
    else:
        nilai = abs(kiwa) % abs(tengen)
        if kiwa < 0:
            nilai = -nilai
    if abs(nilai) > 10 ** 12:
        return "3", 3
    return f"({kiwa_teks} {op} {tengen_teks})", nilai


def gawe_program_oracle(rng, idx):
    """Program dengan keluaran yang diketahui persis."""
    jinis = idx % 5
    if jinis == 0:
        baris, pangarep = [], []
        for _ in range(rng.randint(1, 6)):
            teks, nilai = _ekspresi_oracle(rng, rng.randint(1, 4))
            baris.append(f"nulis {teks}")
            pangarep.append(str(nilai))
        return "\n".join(baris) + "\n", "\n".join(pangarep) + "\n"
    if jinis == 1:
        wiwit, pungkasan, langkah = (rng.randint(-20, 0),
                                     rng.randint(0, 60),
                                     rng.randint(1, 9))
        total = sum(range(wiwit, pungkasan + 1))
        program = (f"iki total = 0\n"
                   f"kanggo i ing {wiwit} nganti {pungkasan}:\n"
                   f"    yen i % {langkah} == 0:\n"
                   f"        total = total + i\n"
                   f"nulis total\n")
        pangarep = str(sum(i for i in range(wiwit, pungkasan + 1)
                           if i % langkah == 0)) + "\n"
        return program, pangarep
    if jinis == 2:
        n = rng.randint(0, 18)
        a, b = 0, 1
        for _ in range(n):
            a, b = b, a + b
        program = ("fungsi fib(n: utuh) -> utuh:\n"
                   "    yen n < 2:\n"
                   "        mbalekake n\n"
                   "    mbalekake fib(n - 1) + fib(n - 2)\n"
                   f"nulis fib({n})\n")
        return program, f"{a}\n"
    if jinis == 3:
        isi = [rng.randint(-99, 99) for _ in range(rng.randint(0, 12))]
        dhaptar = "[" + ", ".join(str(x) for x in isi) + "]"
        program = (f"iki dh: dhaptar<utuh> = {dhaptar}\n"
                   "iki total = 0\n"
                   "kanggo x ing dh:\n"
                   "    total = total + x\n"
                   "nulis dawa(dh), total\n")
        return program, f"{len(isi)} {sum(isi)}\n"
    tembung = [rng.choice(["halo", "jowo", "arin", "wojo", "laras", ""])
               for _ in range(rng.randint(1, 5))]
    gabung = " + ".join(f'"{t}"' for t in tembung)
    a, b = rng.randint(-99, 99), rng.randint(-99, 99)
    program = (f"nulis {gabung}\n"
               f"nulis {a} < {b}, {a} == {b}, {a} >= {b}\n")
    pangarep = ("".join(tembung) + "\n"
                + f"{str(a < b).lower()} {str(a == b).lower()} "
                + f"{str(a >= b).lower()}\n")
    return program, pangarep


def permukaan_oracle(kon, cacah, pekerja):
    rng = random.Random(kon.seed + 404)
    kasus = [gawe_program_oracle(rng, i) for i in range(cacah)]
    statistik = {"kasus": 0, "cocog": 0, "gagal": 0}
    kunci = threading.Lock()
    wadhah = kon.tmp / "oracle"
    wadhah.mkdir(exist_ok=True)

    def siji(pasangan):
        idx, (program, pangarep) = pasangan
        if kon.sisa() <= 0:
            return
        papan = wadhah / f"p{threading.get_ident()}"
        papan.mkdir(exist_ok=True)
        berkas = papan / "oracle.jowo"
        berkas.write_text(program, encoding="utf-8")
        binari = papan / "oracle-bin"
        kompile = lakokake(kon, [str(kon.jowo), str(berkas), "-o",
                                 str(binari)], 15)
        masalah = [f"kompile: {m}" for m in masalah_proses(kompile)]
        if kompile["kode"] != 0:
            masalah.append("program oracle ditolak: "
                           + ringkas_bita(kompile["galat"], 200))
        elif binari.is_file():
            laku = lakokake(kon, [str(binari)], 5, cwd=papan)
            if laku["macet"] or laku["raksasa"]:
                masalah.append("binari oracle macet/raksasa")
            elif laku["kode"] != 0:
                masalah.append(f"binari oracle kode {laku['kode']}: "
                               + ringkas_bita(laku["galat"], 200))
            elif laku["metu"].decode("utf-8", "replace") != pangarep:
                masalah.append(
                    f"keluaran salah: dikarepake {pangarep!r} entuk "
                    f"{laku['metu'][:200]!r}")
        with kunci:
            statistik["kasus"] += 1
            if masalah:
                statistik["gagal"] += 1
            else:
                statistik["cocog"] += 1
        if masalah:
            kon.catat_temuan(
                "oracle", "keluaran-salah",
                f"oracle-{idx}: {'; '.join(masalah)}",
                program.encode(), "repro.jowo",
                f"JOWO_PUSTAKA={OYOD}/pustaka {kon.jowo} repro.jowo "
                f"-o repro-bin && ./repro-bin  # pangarep: "
                f"{pangarep!r}")

    mulai = time.monotonic()
    with ThreadPoolExecutor(max_workers=pekerja) as kolam:
        list(kolam.map(siji, enumerate(kasus)))
    statistik["detik"] = round(time.monotonic() - mulai, 2)
    return statistik


# ------------------------------------------------- driver berkelompok

def kompile_driver(kon, jeneng, sumber):
    """Kompile driver Jowo sekali; kembalikan dalan binari atau None."""
    wadhah = kon.tmp / "driver"
    wadhah.mkdir(exist_ok=True)
    berkas = wadhah / (jeneng + ".jowo")
    berkas.write_text(sumber, encoding="utf-8")
    binari = wadhah / (jeneng + "-bin")
    asil = lakokake(kon, [str(kon.jowo), str(berkas), "-o", str(binari)],
                    300)
    if asil["kode"] != 0 or not binari.is_file():
        kon.catat_temuan(
            "driver", "kompile-gagal",
            f"driver {jeneng} gagal dikompile: "
            + ringkas_bita(asil["galat"] or asil["metu"], 400),
            sumber.encode(), jeneng + ".jowo",
            f"JOWO_PUSTAKA={OYOD}/pustaka {kon.jowo} {jeneng}.jowo "
            f"-o {jeneng}-bin")
        return None
    return binari


def lakokake_kelompok(kon, binari, wadhah_kasus, cacah, ekstensi,
                      wates_per_kasus=2.0):
    """Jalankan driver atas berkas kasus 0..cacah-1 berkelompok 100.

    Driver membaca KASUS_WADHAH/KASUS_WIWIT/KASUS_CACAH dan mencetak
    satu baris "KASUS <i> ..." per kasus lalu "RAMPUNG <n>".
    Kembalikan (baris_per_kasus, masalah_kelompok): baris yang hilang
    atau proses runtuh/macet ditandai supaya pemanggil mengisolasi
    kasus penyebabnya satu per satu.
    """
    baris = {}
    masalah = []
    wiwit = 0
    while wiwit < cacah:
        if kon.sisa() <= 0:
            masalah.append("tenggat harness habis")
            break
        n = min(100, cacah - wiwit)
        asil = lakokake(
            kon, [str(binari)], 30 + n * wates_per_kasus,
            env_tambah={"KASUS_WADHAH": str(wadhah_kasus),
                        "KASUS_WIWIT": str(wiwit),
                        "KASUS_CACAH": str(n)})
        for baris_metu in asil["metu"].decode("utf-8", "replace").splitlines():
            bageyan = baris_metu.split()
            if len(bageyan) >= 2 and bageyan[0] == "KASUS":
                try:
                    baris[int(bageyan[1])] = baris_metu
                except ValueError:
                    pass
        ilang = [i for i in range(wiwit, wiwit + n) if i not in baris]
        if asil["macet"] or asil["raksasa"] or asil["kode"] not in (0,) \
                or ilang:
            masalah.append(
                f"kelompok {wiwit}..{wiwit + n - 1}: kode={asil['kode']} "
                f"macet={asil['macet']} raksasa={asil['raksasa']} "
                f"baris ilang={ilang[:10]} :: "
                + ringkas_bita(asil["galat"], 200))
            # Isolasi: ulangi tiap kasus kelompok ini satu per satu.
            for i in range(wiwit, wiwit + n):
                if i in baris and not (asil["macet"] or asil["kode"] != 0):
                    continue
                siji = lakokake(
                    kon, [str(binari)], 15,
                    env_tambah={"KASUS_WADHAH": str(wadhah_kasus),
                                "KASUS_WIWIT": str(i),
                                "KASUS_CACAH": "1"})
                ketemu = False
                for baris_metu in siji["metu"].decode(
                        "utf-8", "replace").splitlines():
                    bageyan = baris_metu.split()
                    if len(bageyan) >= 2 and bageyan[0] == "KASUS" \
                            and bageyan[1] == str(i):
                        baris[i] = baris_metu
                        ketemu = True
                if siji["macet"] or siji["raksasa"] \
                        or siji["kode"] != 0 or not ketemu:
                    baris[i] = (f"KASUS {i} AMBRUK kode={siji['kode']} "
                                f"macet={siji['macet']} "
                                f"raksasa={siji['raksasa']}")
        wiwit += n
    return baris, masalah


def urai_baris(baris):
    """'KASUS 3 kunci=nilai ...' -> dict kunci->nilai."""
    asil = {}
    for potongan in baris.split()[2:]:
        if "=" in potongan:
            kunci, nilai = potongan.split("=", 1)
            asil[kunci] = nilai
    return asil


# ---------------------------------------------------------------- cithakan

DRIVER_CITHAKAN = r'''
nganggo web
nganggo data

fungsi gawe_barang() -> json:
    iki barang = data.json_objek_kosong()
    iki _x = data.json_atur(&owah barang, "jeneng", data.json_saka_tulisan("Kopi <enak>"))
    iki _y = data.json_atur(&owah barang, "rega", data.json_saka_utuh(5000))
    mbalekake barang

fungsi gawe_kabeh() -> json:
    iki kabeh = data.json_dhaptar_kosong()
    iki _aa = data.json_tambah(&owah kabeh, gawe_barang())
    iki _ab = data.json_tambah(&owah kabeh, gawe_barang())
    mbalekake kabeh

fungsi gawe_data() -> json:
    iki d = data.json_objek_kosong()
    iki _a = data.json_atur(&owah d, "jeneng", data.json_saka_tulisan("XSSMARK<\"&"))
    iki _b = data.json_atur(&owah d, "jeneng_situs", data.json_saka_tulisan("Ruang <Jowo>"))
    iki _c = data.json_atur(&owah d, "judhul", data.json_saka_tulisan("Judhul & Isi"))
    iki _d = data.json_atur(&owah d, "sapa", data.json_saka_tulisan("Arin"))
    iki _e = data.json_atur(&owah d, "peran", data.json_saka_tulisan("admin"))
    iki _f = data.json_atur(&owah d, "url_publik", data.json_saka_tulisan("https://example.invalid/?a=1&b=2"))
    iki _g = data.json_atur(&owah d, "dalan_kaca", data.json_saka_tulisan("/omah"))
    iki _h = data.json_atur(&owah d, "katrangan", data.json_saka_tulisan("Katrangan <b>kandel</b>"))
    iki _i = data.json_atur(&owah d, "pesen_galat", data.json_saka_tulisan(""))
    iki _j = data.json_atur(&owah d, "pesen_sapisan", data.json_saka_tulisan("Sugeng rawuh"))
    iki _k = data.json_atur(&owah d, "golek", data.json_saka_tulisan("golek"))
    iki _l = data.json_atur(&owah d, "umur", data.json_saka_utuh(20))
    iki _m = data.json_atur(&owah d, "cacah_karyawan", data.json_saka_utuh(7))
    iki _n = data.json_atur(&owah d, "cacah_departemen", data.json_saka_utuh(3))
    iki _o = data.json_atur(&owah d, "cacah_artikel", data.json_saka_utuh(5))
    iki _p = data.json_atur(&owah d, "cacah_rilis", data.json_saka_utuh(2))
    iki _q = data.json_atur(&owah d, "cacah_kegiatan", data.json_saka_utuh(4))
    iki _r = data.json_atur(&owah d, "cacah_contoh", data.json_saka_utuh(6))
    iki _s = data.json_atur(&owah d, "aktif", data.json_saka_bolean(bener))
    iki biji = data.json_dhaptar_kosong()
    iki _t = data.json_tambah(&owah biji, data.json_saka_utuh(1))
    iki _u = data.json_tambah(&owah biji, data.json_saka_utuh(2))
    iki _v = data.json_tambah(&owah biji, data.json_saka_utuh(3))
    iki _w = data.json_atur(&owah d, "biji", biji)
    iki _z = data.json_atur(&owah d, "barang", gawe_barang())
    iki _ac = data.json_atur(&owah d, "barang_kabeh", gawe_kabeh())
    iki _ad = data.json_atur(&owah d, "karyawan_kabeh", gawe_kabeh())
    iki _ae = data.json_atur(&owah d, "artikel_kabeh", gawe_kabeh())
    iki karyawan = data.json_objek_kosong()
    iki _af = data.json_atur(&owah karyawan, "jeneng", data.json_saka_tulisan("Sari"))
    iki _ag = data.json_atur(&owah karyawan, "gaji", data.json_saka_utuh(7500000))
    iki _ah = data.json_atur(&owah d, "karyawan", karyawan)
    iki departemen = data.json_objek_kosong()
    iki _ai = data.json_atur(&owah departemen, "jeneng", data.json_saka_tulisan("Operasi"))
    iki _aj = data.json_atur(&owah d, "departemen", departemen)
    mbalekake d

fungsi ana_penanda(s: &tulisan) -> bolean:
    # Penanda mentah "XSSMARK<" hanya muncul bila escape gagal;
    # bentuk ter-escape adalah "XSSMARK&lt;".
    iki penanda = "XSSMARK<"
    iki i = 0
    nalika i + dawa(penanda) <= dawa(*s):
        iki cocog = bener
        iki j = 0
        nalika j < dawa(penanda):
            yen aksara(*s, i + j) != aksara(penanda, j):
                cocog = salah
            j = j + 1
        yen cocog:
            mbalekake bener
        i = i + 1
    mbalekake salah

fungsi checksum(s: &tulisan) -> utuh:
    iki gunggung = 0
    iki i = 0
    nalika i < dawa(*s):
        gunggung = (gunggung * 31 + aksara(*s, i)) % 1000000007
        i = i + 1
    mbalekake gunggung

iki wadhah = sakubeng("KASUS_WADHAH")
iki wiwit = tulisan_dadi_utuh(sakubeng("KASUS_WIWIT"))
iki cacah = tulisan_dadi_utuh(sakubeng("KASUS_CACAH"))
iki d = gawe_data()
iki i = 0
nalika i < cacah:
    iki isi = waca_berkas(wadhah + "/" + dadi_tulisan(wiwit + i) + ".cithakan")
    iki teks_kahanan = "GALAT"
    iki teks_dawa = 0
    iki teks_checksum = 0
    iki mentah = salah
    cocogake web.cithakan_teks(isi, d, "kasus.cithakan"):
        Kasil(s):
            teks_kahanan = "OK"
            teks_dawa = dawa(s)
            teks_checksum = checksum(&s)
            mentah = ana_penanda(&s)
        Kliru(e):
            iki _e = e
    iki kompile_kahanan = "GALAT"
    iki kompile_dawa = 0
    iki kompile_checksum = 0
    cocogake web.cithakan_kompile_teks(isi, "kasus.cithakan"):
        Kasil(rencana):
            iki rencana_owah = rencana
            # Samakan dengan cithakan_teks: {% csrf %} menjadi
            # isian hidden kosong yang sama persis.
            cocogake web.cithakan_render_rencana(&owah rencana_owah, d, "<input type=\"hidden\" name=\"tandha_csrf\" value=\"\">"):
                Kasil(s2):
                    kompile_kahanan = "OK"
                    kompile_dawa = dawa(s2)
                    kompile_checksum = checksum(&s2)
                Kliru(e2):
                    iki _e2 = e2
        Kliru(e3):
            iki _e3 = e3
    nulis "KASUS", wiwit + i, "teks=" + teks_kahanan, "kompile=" + kompile_kahanan, "dawa=" + dadi_tulisan(teks_dawa), "checksum=" + dadi_tulisan(teks_checksum), "dawa2=" + dadi_tulisan(kompile_dawa), "checksum2=" + dadi_tulisan(kompile_checksum), "mentah=" + dadi_tulisan(mentah)
    i = i + 1
nulis "RAMPUNG", cacah
'''

EKSTREM_CITHAKAN = [
    ("kosong", b""),
    ("bukak-thok", b"{{"),
    ("blok-bukak", b"{%"),
    ("yen-jero", b"{% yen bener %}" * 2000),
    ("rampung-thok", b"{% rampung %}" * 1000),
    ("ekspresi-jero", ("{{ " + "(" * 2000 + "1" + ")" * 2000 + " }}").encode()),
    ("jeneng-dawa", ("{{ " + "a" * 100000 + " }}").encode()),
    ("nul", b"halo\x00{{ jeneng }}"),
    ("utf8-rusak", b"\xff\xfe{{ jeneng }}"),
    ("kalebu-traversal", b'{% kalebu "../../etc/passwd" %}'),
    ("rangka-traversal", b'{% rangka "../../../etc/passwd" %}'),
    ("komponen-traversal", b'{% komponen "../rahasia.cithakan" barang %}'),
    ("mentah-jeneng", b"{{{ jeneng }}}"),
    ("csrf", b"{% csrf %}"),
    ("kanggo-jero", b"{% kanggo b ing biji %}" * 500),
]


def permukaan_cithakan(kon, cacah):
    korpus = muat_korpus_cithakan()
    kasus = [(f"asli/{j}", isi) for j, isi in korpus]
    kasus += gawe_kasus(korpus, cacah, kon.seed + 505, EKSTREM_CITHAKAN)
    statistik = {"kasus": 0, "teks_ok": 0, "teks_galat": 0,
                 "kompile_ok": 0, "beda_kahanan_catatan": 0, "gagal": 0,
                 "korpus": len(korpus)}
    binari = kompile_driver(kon, "driver-cithakan", DRIVER_CITHAKAN)
    if binari is None:
        statistik["dilewati"] = "driver gagal dikompile"
        return statistik
    wadhah = kon.tmp / "cithakan-kasus"
    wadhah.mkdir(exist_ok=True)
    for i, (_, isi) in enumerate(kasus):
        (wadhah / f"{i}.cithakan").write_bytes(isi)
    mulai = time.monotonic()
    baris, masalah_kelompok = lakokake_kelompok(
        kon, binari, wadhah, len(kasus), ".cithakan")
    for i, (jeneng, isi) in enumerate(kasus):
        if i not in baris:
            continue
        statistik["kasus"] += 1
        nilai = urai_baris(baris[i])
        masalah = []
        if "AMBRUK" in baris[i]:
            masalah.append("driver runtuh/macet pada kasus ini: "
                           + baris[i])
        else:
            if nilai.get("teks") == "OK":
                statistik["teks_ok"] += 1
            else:
                statistik["teks_galat"] += 1
            if nilai.get("kompile") == "OK":
                statistik["kompile_ok"] += 1
            if nilai.get("teks") != nilai.get("kompile"):
                # Kompile memvalidasi cabang mati, render teks tidak;
                # beda keadaan sah, hanya dicatat.
                statistik["beda_kahanan_catatan"] += 1
            elif nilai.get("teks") == "OK" and (
                    nilai.get("dawa") != nilai.get("dawa2")
                    or nilai.get("checksum") != nilai.get("checksum2")):
                masalah.append(
                    "hasil cithakan_teks dan kompile+render beda: "
                    + baris[i])
            if nilai.get("mentah") == "true" and b"{{{" not in isi:
                masalah.append(
                    "penanda XSS lolos tanpa escape lewat {{ }}: "
                    + baris[i])
        if masalah:
            statistik["gagal"] += 1
            kon.catat_temuan(
                "cithakan", "ambruk",
                f"{jeneng}: {'; '.join(masalah)}",
                isi, "repro.cithakan",
                "render repro.cithakan lewat web.cithakan_teks "
                "dengan data jeneng=XSSMARK<\"& (driver di "
                "uji/fuzz_045_e2e.py DRIVER_CITHAKAN)")
    statistik["masalah_kelompok"] = masalah_kelompok
    statistik["detik"] = round(time.monotonic() - mulai, 2)
    return statistik


# ---------------------------------------------------------------- raster

DRIVER_RASTER = r'''
nganggo "{oyod}/pustaka/trapan/dom.jowo" dadi dom_
nganggo "{oyod}/pustaka/trapan/gaya.jowo" dadi gaya_
nganggo "{oyod}/pustaka/trapan/tata.jowo" dadi tata_

iki wadhah = sakubeng("KASUS_WADHAH")
iki wiwit = tulisan_dadi_utuh(sakubeng("KASUS_WIWIT"))
iki cacah = tulisan_dadi_utuh(sakubeng("KASUS_CACAH"))
iki i = 0
nalika i < cacah:
    iki html = waca_berkas(wadhah + "/" + dadi_tulisan(wiwit + i) + ".html")
    gaya_.tr_gaya_resik()
    iki oyod = dom_.tr_dom_parse(&html)
    gaya_.tr_gaya_atur_layar(800.0, 600.0)
    gaya_.tr_gaya_etung()
    tata_.tr_tata_etung(800.0, 600.0)
    tata_.tr_tata_etung(320.0, 480.0)
    iki x = dom_.tr_dom_golek_id("x")
    iki baris = "KASUS " + dadi_tulisan(wiwit + i)
    baris = baris + " node=" + dadi_tulisan(dom_.tr_dom_cacah())
    baris = baris + " peling=" + dadi_tulisan(dom_.tr_dom_peling_cacah())
    baris = baris + " oyod_w=" + dadi_tulisan(dom_.tr_dom_ambane(oyod))
    baris = baris + " oyod_h=" + dadi_tulisan(dom_.tr_dom_dhuwur(oyod))
    yen x >= 0:
        baris = baris + " x_w=" + dadi_tulisan(dom_.tr_dom_ambane(x))
        baris = baris + " x_h=" + dadi_tulisan(dom_.tr_dom_dhuwur(x))
        baris = baris + " x_ambane=" + dadi_tulisan(gaya_.tr_gaya_ambane_isi(x))
        baris = baris + " x_aksara=" + dadi_tulisan(gaya_.tr_gaya_ukuran_aksara(x))
    nulis baris
    i = i + 1
nulis "RAMPUNG", cacah
'''

EKSTREM_RASTER = [
    ("kosong", b""),
    ("div-jero", b"<div>" * 5000 + b"x" + b"</div>" * 5000),
    ("div-bukak-thok", b"<div>" * 20000),
    ("css-jero", ("<style>" + ".a{" * 2000 + "</style><div id=x>y</div>").encode()),
    ("css-ekstrem", b"<style>#x{width:-999999999px;height:999999999999px;"
     b"font-size:1e999px;color:#zzzzzz;margin:-50%}</style><div id=x>y</div>"),
    ("script", b"<script>alert(1)</script><div id=x onclick=\"jahat()\">y</div>"),
    ("entitas-rusak", b"<div id=x>&#x110000;&#-1;&oraana;&amp</div>"),
    ("nul", b"<div id=x>a\x00b</div>"),
    ("utf8-rusak", b"<div id=x>\xff\xfe</div>"),
    ("atribut-gedhe", ("<div id=x title=\"" + "a" * 200000 + "\">y</div>").encode()),
    ("flex-akeh", ("<style>.k{display:flex}</style><div class=k>"
                   + "<div id=x>item</div>" * 2000 + "</div>").encode()),
    ("calc-var", b"<style>:root{--a:var(--b);--b:var(--a)}"
     b"#x{width:calc(var(--a) + 1px)}</style><div id=x>y</div>"),
]


def permukaan_raster(kon, cacah):
    korpus = muat_korpus_raster()
    kasus = [(f"asli/{j}", isi) for j, isi in korpus]
    kasus += gawe_kasus(korpus, cacah, kon.seed + 606, EKSTREM_RASTER)
    statistik = {"kasus": 0, "gagal": 0, "korpus": len(korpus),
                 "gaya_negatif_catatan": 0}
    sumber = DRIVER_RASTER.replace("{oyod}", str(OYOD))
    binari = kompile_driver(kon, "driver-raster", sumber)
    if binari is None:
        statistik["dilewati"] = "driver gagal dikompile"
        return statistik
    wadhah = kon.tmp / "raster-kasus"
    wadhah.mkdir(exist_ok=True)
    for i, (_, isi) in enumerate(kasus):
        (wadhah / f"{i}.html").write_bytes(isi)
    mulai = time.monotonic()
    baris, masalah_kelompok = lakokake_kelompok(
        kon, binari, wadhah, len(kasus), ".html")
    for i, (jeneng, isi) in enumerate(kasus):
        if i not in baris:
            continue
        statistik["kasus"] += 1
        nilai = urai_baris(baris[i])
        masalah = []
        if "AMBRUK" in baris[i]:
            masalah.append("driver runtuh/macet pada kasus ini: "
                           + baris[i])
        for kunci in ("oyod_w", "oyod_h", "x_w", "x_h", "x_ambane",
                      "x_aksara"):
            if kunci in nilai:
                try:
                    angka = float(nilai[kunci])
                except ValueError:
                    masalah.append(f"{kunci} bukan angka: {nilai[kunci]}")
                    continue
                if angka != angka or angka in (float("inf"),
                                                float("-inf")):
                    masalah.append(f"{kunci} tidak berhingga: {angka}")
                elif angka < 0 and kunci in ("oyod_w", "oyod_h",
                                             "x_w", "x_h"):
                    masalah.append(f"kotak tata {kunci} negatif: {angka}")
                elif angka < 0:
                    # Nilai gaya terhitung negatif (mis. width:-999px
                    # tidak di-clamp di gaya, tetapi kotak tata
                    # sudah 0): dicatat, bukan temuan.
                    statistik["gaya_negatif_catatan"] += 1
        if masalah:
            statistik["gagal"] += 1
            kon.catat_temuan(
                "raster", "nilai-ora-sah",
                f"{jeneng}: {'; '.join(masalah)} :: {baris[i]}",
                isi, "repro.html",
                "parse+tata repro.html lewat driver raster di "
                "uji/fuzz_045_e2e.py DRIVER_RASTER")
    statistik["masalah_kelompok"] = masalah_kelompok
    statistik["detik"] = round(time.monotonic() - mulai, 2)
    return statistik


# ---------------------------------------------------------------- manifes

PROYEK_DHASAR = ("jeneng = utama\nversi = 0.1.0\nutama = utama.jowo\n"
                 "paket.dep = ../dep@^1.0.0\n")
KUNCI_DHASAR = ("# jowo.kunci — dikunci jowo kunci; aja disunting "
                "nganggo tangan.\n"
                "# Wangun: paket.<jeneng> = versi @ "
                "dalan-relatif-saka-oyod, urut jeneng.\n"
                "paket.dep = 1.2.3 @ ../dep\n")
DEP_PROYEK_DHASAR = "jeneng = dep\nversi = 1.2.3\nutama = utama.jowo\n"

# Kasus oracle berlabel: (jeneng, proyek, kunci, dep_proyek, perintah,
# wajib_ditolak). Semua sudah diverifikasi perilakunya di v0.44.
KASUS_MANIFES_ORACLE = [
    ("syarat-ora-ketemu", PROYEK_DHASAR.replace("@^1.0.0", "@^2.0.0"),
     KUNCI_DHASAR, DEP_PROYEK_DHASAR, "kunci", True),
    ("syarat-ora-ketemu-hansip",
     PROYEK_DHASAR.replace("@^1.0.0", "@~1.3.0"),
     KUNCI_DHASAR, DEP_PROYEK_DHASAR, "hansip", True),
    ("kunci-versi-ora-cocog", PROYEK_DHASAR,
     KUNCI_DHASAR.replace("1.2.3", "9.9.9"),
     DEP_PROYEK_DHASAR, "hansip", True),
    ("kunci-dalan-ora-cocog", PROYEK_DHASAR,
     KUNCI_DHASAR.replace("@ ../dep", "@ ../dep2"),
     DEP_PROYEK_DHASAR, "hansip", True),
    ("jeneng-traversal",
     PROYEK_DHASAR.replace("jeneng = utama", "jeneng = ../jahat"),
     KUNCI_DHASAR, DEP_PROYEK_DHASAR, "bangun", True),
    ("jeneng-mutlak",
     PROYEK_DHASAR.replace("jeneng = utama", "jeneng = /tmp/jahat"),
     KUNCI_DHASAR, DEP_PROYEK_DHASAR, "bangun", True),
    ("utama-traversal",
     PROYEK_DHASAR.replace("utama = utama.jowo",
                           "utama = ../dep/utama.jowo"),
     KUNCI_DHASAR, DEP_PROYEK_DHASAR, "hansip", True),
    ("utama-mutlak",
     PROYEK_DHASAR.replace("utama = utama.jowo",
                           "utama = /etc/passwd.jowo"),
     KUNCI_DHASAR, DEP_PROYEK_DHASAR, "hansip", True),
    ("paket-ora-ana",
     PROYEK_DHASAR.replace("../dep@", "../ora-ana@"),
     KUNCI_DHASAR, DEP_PROYEK_DHASAR, "kunci", True),
    ("dep-versi-rusak", PROYEK_DHASAR, KUNCI_DHASAR,
     DEP_PROYEK_DHASAR.replace("1.2.3", "siji.loro"), "kunci", True),
    ("syarat-rusak",
     PROYEK_DHASAR.replace("@^1.0.0", "@>=1.0.0"),
     KUNCI_DHASAR, DEP_PROYEK_DHASAR, "kunci", True),
    ("dhasar-sah-kunci", PROYEK_DHASAR, KUNCI_DHASAR,
     DEP_PROYEK_DHASAR, "kunci", False),
    ("dhasar-sah-hansip", PROYEK_DHASAR, KUNCI_DHASAR,
     DEP_PROYEK_DHASAR, "hansip", False),
    ("dhasar-sah-bangun", PROYEK_DHASAR, KUNCI_DHASAR,
     DEP_PROYEK_DHASAR, "bangun", False),
]


def gawe_kasus_manifes(cacah, seed):
    rng = random.Random(seed + 707)
    kasus = list(KASUS_MANIFES_ORACLE)
    dhasar = [PROYEK_DHASAR, KUNCI_DHASAR, DEP_PROYEK_DHASAR]
    for i in range(cacah):
        proyek, kunci, dep = dhasar
        # Mutasi satu-dua dari tiga berkas manifes.
        for _ in range(rng.randint(1, 2)):
            pilihan = rng.randrange(3)
            if pilihan == 0:
                proyek = mutasi(rng, proyek.encode()).decode(
                    "utf-8", "replace")
            elif pilihan == 1:
                kunci = mutasi(rng, kunci.encode()).decode(
                    "utf-8", "replace")
            else:
                dep = mutasi(rng, dep.encode()).decode(
                    "utf-8", "replace")
        perintah = rng.choice(["kunci", "hansip", "bangun"])
        kasus.append((f"mutasi-{i}", proyek, kunci, dep, perintah, None))
    return kasus


def permukaan_manifes(kon, cacah, pekerja):
    kasus = gawe_kasus_manifes(cacah, kon.seed)
    statistik = {"kasus": 0, "ditampa": 0, "ditolak_rapi": 0,
                 "oracle_dipriksa": 0, "gagal": 0}
    kunci_utas = threading.Lock()
    oyod = kon.tmp / "manifes"
    oyod.mkdir(exist_ok=True)

    def siji(pasangan):
        idx, (jeneng, proyek, kunci_isi, dep_proyek, perintah,
              wajib_ditolak) = pasangan
        if kon.sisa() <= 0:
            return
        papan = oyod / f"p{threading.get_ident()}"
        utama = papan / "utama"
        dep = papan / "dep"
        utama.mkdir(parents=True, exist_ok=True)
        dep.mkdir(parents=True, exist_ok=True)
        (dep / "jowo.proyek").write_text(dep_proyek, encoding="utf-8",
                                         errors="replace")
        (dep / "utama.jowo").write_text(
            'publik fungsi halo() -> tulisan:\n    mbalekake "halo"\n',
            encoding="utf-8")
        (utama / "jowo.proyek").write_text(proyek, encoding="utf-8",
                                           errors="replace")
        (utama / "jowo.kunci").write_text(kunci_isi, encoding="utf-8",
                                          errors="replace")
        (utama / "utama.jowo").write_text(
            "nganggo paket.dep\nnulis dep.halo()\n", encoding="utf-8")
        shutil.rmtree(utama / "asil", ignore_errors=True)
        sadurunge = {str(p.relative_to(papan))
                     for p in papan.rglob("*") if p.is_file()}
        asil = lakokake(kon, [str(kon.jowo), perintah], 10, cwd=utama)
        masalah = [f"{perintah}: {m}" for m in masalah_proses(asil)]
        if asil["kode"] == 1 and not (asil["galat"].strip()
                                      or asil["metu"].strip()):
            masalah.append("ditolak tanpa pesan")
        # Berkas baru hanya boleh di utama/asil/ atau jowo.kunci;
        # di luar itu berarti traversal lolos.
        for dalan in papan.rglob("*"):
            if dalan.is_file():
                relatif = str(dalan.relative_to(papan))
                if relatif not in sadurunge and not (
                        relatif.startswith("utama/asil/")
                        or relatif == "utama/jowo.kunci"):
                    masalah.append(f"berkas baru di luar asil/: {relatif}")
        if wajib_ditolak is True and asil["kode"] == 0:
            masalah.append("kasus oracle wajib ditolak tetapi diterima")
        if wajib_ditolak is False and asil["kode"] != 0:
            masalah.append("kasus oracle sah tetapi ditolak: "
                           + ringkas_bita(asil["galat"], 200))
        with kunci_utas:
            statistik["kasus"] += 1
            if wajib_ditolak is not None:
                statistik["oracle_dipriksa"] += 1
            if asil["kode"] == 0:
                statistik["ditampa"] += 1
            elif asil["kode"] == 1:
                statistik["ditolak_rapi"] += 1
        if masalah:
            with kunci_utas:
                statistik["gagal"] += 1
            repro = (f"--- utama/jowo.proyek ---\n{proyek}\n"
                     f"--- utama/jowo.kunci ---\n{kunci_isi}\n"
                     f"--- dep/jowo.proyek ---\n{dep_proyek}\n"
                     ).encode("utf-8", "replace")
            kon.catat_temuan(
                "manifes", "ambruk",
                f"{jeneng} ({perintah}): {'; '.join(masalah)} :: "
                + ringkas_bita(asil["galat"] or asil["metu"], 200),
                repro, "repro-manifes.txt",
                f"gawe struktur utama/+dep/ kaya repro-manifes.txt, "
                f"banjur ing utama/: {kon.jowo} {perintah}")

    mulai = time.monotonic()
    with ThreadPoolExecutor(max_workers=pekerja) as kolam:
        list(kolam.map(siji, enumerate(kasus)))
    statistik["detik"] = round(time.monotonic() - mulai, 2)
    # Selidiki permukaan registry: format/perintahnya belum ada di
    # v0.44 (pekerja registry paralel); labeli jujur.
    statistik["registry"] = selidiki_registry(kon)
    return statistik


def selidiki_registry(kon):
    bantuan = lakokake(kon, [str(kon.jowo), "--help"], 5)
    teks = (bantuan["metu"] + bantuan["galat"]).decode("utf-8", "replace")
    if "jowo paket" in teks:
        return "jowo paket ada; difuzz di permukaan registry"
    for perintah in ("registry", "registri"):
        asil = lakokake(kon, [str(kon.jowo), perintah, "--help"], 5)
        if asil["kode"] == 0:
            return (f"perintah '{perintah}' ada; fuzz registry "
                    "khusus menyusul")
    return "dilewati: belum ada perintah/format registry di binari ini"


# ---------------------------------------------------------------- registry

def permukaan_registry(kon, cacah):
    """Fuzz `jowo paket` + registry direktori lokal (tanpa jaringan).

    Fixture registry sah dibuat sekali lewat `paket terbit`, lalu
    tiap kasus menyalinnya dan memutasi satu-dua dari: manifest
    aplikasi, indeks.txt, manifes.txt paket, isi paket, argumen
    tambah/hapus. Kriteria gagal sama seperti manifes, ditambah:
    berkas baru di luar papan kasus (traversal), dan manifest
    aplikasi berubah sesudah tambah yang gagal.
    """
    bantuan = lakokake(kon, [str(kon.jowo), "paket", "--help"], 10)
    if bantuan["kode"] != 0 or b"jowo paket tambah" not in bantuan["metu"]:
        return {"kasus": 0,
                "dilewati": "jowo paket belum ada di binari ini"}
    oyod = kon.tmp / "registry"
    oyod.mkdir(exist_ok=True)
    # Fixture: paket itungan 0.2.0 diterbitkan ke registry lokal.
    sumber = oyod / "sumber-itungan"
    sumber.mkdir(exist_ok=True)
    (sumber / "jowo.proyek").write_text(
        "jeneng = itungan\nversi = 0.2.0\nutama = utama.jowo\n")
    (sumber / "utama.jowo").write_text(
        "publik fungsi tambah(a: utuh, b: utuh) -> utuh:\n"
        "    mbalekake a + b\n")
    cithakan_registry = oyod / "cithakan-registry"
    asil_terbit = lakokake(
        kon, [str(kon.jowo), "paket", "terbit", str(sumber),
              str(cithakan_registry)], 15, cwd=oyod)
    if asil_terbit["kode"] != 0:
        return {"kasus": 0, "dilewati": "terbit fixture gagal: "
                + ringkas_bita(asil_terbit["galat"], 200)}
    indeks_dhasar = (cithakan_registry / "indeks.txt").read_text()
    manifes_dalan = (cithakan_registry / "paket/itungan/0.2.0"
                     / "manifes.txt")
    manifes_dhasar = manifes_dalan.read_text()
    proyek_dhasar = ("jeneng = aplikasi\nversi = 0.1.0\n"
                     "utama = utama.jowo\nregistry = ../registry\n"
                     "paket.itungan = registry@^0.2.0\n")
    # Oracle: (jeneng, proyek, perintah, wajib_ditolak)
    oracle = [
        ("pasang-sah", proyek_dhasar, ["pasang"], False),
        ("daftar-sah", proyek_dhasar, ["daftar"], False),
        ("tambah-sah",
         proyek_dhasar.replace("paket.itungan = registry@^0.2.0\n", ""),
         ["tambah", "itungan@^0.2.0", "--saka", "../registry"], False),
        ("tambah-traversal", proyek_dhasar,
         ["tambah", "../jahat@^1.0.0"], True),
        ("tambah-jeneng-mutlak", proyek_dhasar,
         ["tambah", "/tmp/jahat@^1.0.0"], True),
        ("pasang-syarat-ora-ketemu",
         proyek_dhasar.replace("@^0.2.0", "@^9.0.0"), ["pasang"], True),
        ("pasang-registry-ora-ana",
         proyek_dhasar.replace("../registry", "../ora-ana"),
         ["pasang"], True),
        ("pasang-luring-tanpa-cache", proyek_dhasar,
         ["pasang", "--luring"], True),
    ]
    rng = random.Random(kon.seed + 909)
    kasus = [(j, p, c, w, None, None, None) for j, p, c, w in oracle]
    jeneng_mutasi = ["itungan", "../jahat", "a/b", "", "itungan@^9.9.9",
                     "itungan@>=0.1.0", "itungan@~0.2.0", "x" * 300,
                     "itungan@^0.2.0", "oraana@^1.0.0"]
    sumber_mutasi = ["../registry", "../ora-ana", "../../etc",
                     "/tmp/ora-ana-registry", "../registry/paket",
                     "../aplikasi", ""]
    for i in range(cacah):
        proyek, indeks, manifes, isi = (proyek_dhasar, indeks_dhasar,
                                        manifes_dhasar, None)
        for _ in range(rng.randint(1, 2)):
            pilihan = rng.randrange(4)
            if pilihan == 0:
                proyek = mutasi(rng, proyek.encode()).decode(
                    "utf-8", "replace")
            elif pilihan == 1:
                indeks = mutasi(rng, indeks.encode()).decode(
                    "utf-8", "replace")
            elif pilihan == 2:
                manifes = mutasi(rng, manifes.encode()).decode(
                    "utf-8", "replace")
            else:
                isi = mutasi(rng, (sumber / "utama.jowo")
                             .read_bytes()).decode("utf-8", "replace")
        cara = rng.randrange(5)
        if cara == 0:
            perintah = ["pasang"] + rng.choice(
                [[], ["--luring"], ["--anyari"], ["--ora-dikenal"]])
        elif cara == 1:
            perintah = ["daftar"]
        elif cara == 2:
            perintah = ["tambah", rng.choice(jeneng_mutasi),
                        "--saka", rng.choice(sumber_mutasi)]
        elif cara == 3:
            perintah = ["hapus", rng.choice(
                ["itungan", "../jahat", "oraana", "", "a/b"])]
        else:
            perintah = [rng.choice(["pasang", "daftar", "tambah",
                                    "hapus", "terbit", "oraana"]),
                        rng.choice(jeneng_mutasi)]
        kasus.append((f"mutasi-{i}", proyek, perintah, None,
                      indeks, manifes, isi))
    statistik = {"kasus": 0, "ditampa": 0, "ditolak_rapi": 0,
                 "oracle_dipriksa": 0, "gagal": 0,
                 "catatan": "registry direktori lokal saja; "
                            "HTTP/HTTPS tidak difuzz (tanpa jaringan)"}
    papan = oyod / "papan"
    mulai = time.monotonic()
    for jeneng, proyek, perintah, wajib, indeks, manifes, isi in kasus:
        if kon.sisa() <= 0:
            break
        shutil.rmtree(papan, ignore_errors=True)
        aplikasi = papan / "aplikasi"
        aplikasi.mkdir(parents=True)
        shutil.copytree(cithakan_registry, papan / "registry")
        if indeks is not None:
            (papan / "registry/indeks.txt").write_text(
                indeks, encoding="utf-8", errors="replace")
        if manifes is not None:
            (papan / "registry/paket/itungan/0.2.0"
             / "manifes.txt").write_text(
                manifes, encoding="utf-8", errors="replace")
        if isi is not None:
            for dalan in (papan / "registry").rglob("utama.jowo"):
                dalan.write_text(isi, encoding="utf-8",
                                 errors="replace")
        (aplikasi / "jowo.proyek").write_text(
            proyek, encoding="utf-8", errors="replace")
        (aplikasi / "utama.jowo").write_text(
            "nganggo paket.itungan\nnulis itungan.tambah(1, 2)\n")
        sadurunge_luar = {str(p.relative_to(oyod))
                          for p in oyod.rglob("*") if p.is_file()
                          and papan not in p.parents}
        asil = lakokake(kon, [str(kon.jowo), "paket"] + perintah, 10,
                        cwd=aplikasi)
        statistik["kasus"] += 1
        if wajib is not None:
            statistik["oracle_dipriksa"] += 1
        if asil["kode"] == 0:
            statistik["ditampa"] += 1
        elif asil["kode"] == 1:
            statistik["ditolak_rapi"] += 1
        masalah = [f"paket {' '.join(perintah)}: {m}"
                   for m in masalah_proses(asil)]
        if asil["kode"] == 1 and not (asil["galat"].strip()
                                      or asil["metu"].strip()):
            masalah.append("ditolak tanpa pesan")
        if wajib is True and asil["kode"] == 0:
            masalah.append("kasus oracle wajib ditolak tetapi diterima")
        if wajib is False and asil["kode"] != 0:
            masalah.append("kasus oracle sah tetapi ditolak: "
                           + ringkas_bita(asil["galat"], 200))
        # Tambah yang gagal wajib mengembalikan manifest aplikasi.
        if perintah[:1] == ["tambah"] and asil["kode"] not in (0, None):
            saiki = (aplikasi / "jowo.proyek").read_text(
                encoding="utf-8", errors="replace")
            if saiki != proyek:
                masalah.append("manifest berubah sesudah tambah gagal")
        for dalan in oyod.rglob("*"):
            if dalan.is_file() and papan not in dalan.parents:
                relatif = str(dalan.relative_to(oyod))
                if relatif not in sadurunge_luar:
                    masalah.append(
                        f"berkas baru di luar papan kasus: {relatif}")
        if masalah:
            statistik["gagal"] += 1
            repro = (f"--- aplikasi/jowo.proyek ---\n{proyek}\n"
                     f"--- perintah ---\njowo paket "
                     f"{' '.join(perintah)}\n"
                     f"--- registry/indeks.txt ---\n"
                     f"{indeks if indeks is not None else indeks_dhasar}\n"
                     f"--- manifes.txt ---\n"
                     f"{manifes if manifes is not None else manifes_dhasar}\n"
                     ).encode("utf-8", "replace")
            kon.catat_temuan(
                "registry", "ambruk",
                f"{jeneng}: {'; '.join(masalah)} :: "
                + ringkas_bita(asil["galat"] or asil["metu"], 200),
                repro, "repro-registry.txt",
                "gawe aplikasi/+registry/ kaya repro-registry.txt "
                f"(fixture sah: paket terbit itungan 0.2.0), banjur "
                f"ing aplikasi/: {kon.jowo} paket "
                f"{' '.join(perintah)}")
    statistik["detik"] = round(time.monotonic() - mulai, 2)
    return statistik


# ---------------------------------------------------------------- lsp

def frame_lsp(isi):
    bita = isi if isinstance(isi, bytes) else isi.encode()
    return b"Content-Length: " + str(len(bita)).encode() + b"\r\n\r\n" + bita


INITIALIZE = json.dumps({
    "jsonrpc": "2.0", "id": 1, "method": "initialize",
    "params": {"processId": None, "rootUri": None, "capabilities": {}},
})


def selidiki_lsp(kon):
    """True bila `jowo lsp` menjawab initialize JSON-RPC sungguhan."""
    asil = lakokake(kon, [str(kon.jowo), "lsp"], 5,
                    stdin=frame_lsp(INITIALIZE))
    metu = asil["metu"]
    return b"Content-Length" in metu and (
        b"capabilities" in metu or b'"result"' in metu)


def gawe_kasus_lsp(cacah, seed):
    rng = random.Random(seed + 808)
    pesen_dhasar = [
        INITIALIZE,
        json.dumps({"jsonrpc": "2.0", "method": "initialized",
                    "params": {}}),
        json.dumps({"jsonrpc": "2.0", "method": "textDocument/didOpen",
                    "params": {"textDocument": {
                        "uri": "file:///uji.jowo", "languageId": "jowo",
                        "version": 1, "text": "iki x = 1\nnulis x\n"}}}),
        json.dumps({"jsonrpc": "2.0", "id": 2,
                    "method": "textDocument/completion",
                    "params": {"textDocument": {"uri": "file:///uji.jowo"},
                               "position": {"line": 0, "character": 3}}}),
        json.dumps({"jsonrpc": "2.0", "id": 3,
                    "method": "textDocument/hover",
                    "params": {"textDocument": {"uri": "file:///uji.jowo"},
                               "position": {"line": 0, "character": 4}}}),
        json.dumps({"jsonrpc": "2.0", "id": 4, "method": "shutdown"}),
        json.dumps({"jsonrpc": "2.0", "method": "exit"}),
    ]
    kasus = []
    for i in range(cacah):
        pesen = rng.choice(pesen_dhasar)
        cara = rng.randrange(6)
        if cara == 0:
            isi = mutasi(rng, pesen.encode())
            frame = frame_lsp(isi)
        elif cara == 1:  # Content-Length berbohong
            frame = (b"Content-Length: "
                     + str(rng.choice([0, 1, 999999, -1])).encode()
                     + b"\r\n\r\n" + pesen.encode())
        elif cara == 2:  # frame terpotong
            wutuh = frame_lsp(pesen)
            frame = wutuh[:rng.randrange(len(wutuh))]
        elif cara == 3:  # header rusak
            frame = rng.choice([
                b"Content-Length: abc\r\n\r\n{}",
                b"Content-Type: application/vscode-jsonrpc; charset=utf-8"
                b"\r\n\r\n{}",
                b"\r\n\r\n{}", b"halo\r\n\r\n", b"Content-Length:5\n\n{}",
            ])
        elif cara == 4:  # JSON sah, bentuk aneh
            isi = rng.choice([
                "null", "[]", "{}", '{"jsonrpc":"2.0","id":"x",'
                '"method":"ora/ana","params":[1,2,3]}',
                '{"jsonrpc":"2.0","id":1,"method":"initialize",'
                '"params":null}',
                '{"id":1,"method":"textDocument/didOpen","params":'
                '{"textDocument":{"uri":123,"text":null}}}',
            ])
            frame = frame_lsp(isi)
        else:  # didOpen dengan teks mutasi korpus
            teks = mutasi_teks(rng, b"iki x = 1\nnulis x\n").decode(
                "utf-8", "replace")
            frame = frame_lsp(json.dumps({
                "jsonrpc": "2.0", "method": "textDocument/didOpen",
                "params": {"textDocument": {
                    "uri": "file:///uji.jowo", "languageId": "jowo",
                    "version": rng.randint(-5, 100), "text": teks}}}))
        kasus.append((f"lsp-{i}", frame))
    return kasus


def permukaan_lsp(kon, cacah):
    if not selidiki_lsp(kon):
        return {"kasus": 0,
                "dilewati": "jowo lsp belum ada di binari ini; "
                            "permukaan LSP menyusul sesudah pekerja "
                            "LSP selesai"}
    kasus = gawe_kasus_lsp(cacah, kon.seed)
    statistik = {"kasus": 0, "gagal": 0}
    mulai = time.monotonic()
    for jeneng, frame in kasus:
        if kon.sisa() <= 0:
            break
        # Frame mutasi diikuti initialize sah; server harus menjawab
        # atau keluar bersih, tidak macet/sinyal.
        asil = lakokake(kon, [str(kon.jowo), "lsp"], 5,
                        stdin=frame + frame_lsp(INITIALIZE))
        statistik["kasus"] += 1
        masalah = []
        if asil["macet"]:
            masalah.append("macet melewati batas")
        if asil["raksasa"]:
            masalah.append("keluaran raksasa")
        if asil["kode"] is not None and asil["kode"] < 0:
            masalah.append(f"sinyal {-asil['kode']}")
        for tandha in TANDHA_AMBRUK:
            if tandha in asil["metu"] or tandha in asil["galat"]:
                masalah.append("tanda runtuh: " + tandha.decode())
        if masalah:
            statistik["gagal"] += 1
            kon.catat_temuan(
                "lsp", "ambruk",
                f"{jeneng}: {'; '.join(masalah)} :: "
                + ringkas_bita(asil["galat"], 200),
                frame, "repro-lsp.bin",
                f"{kon.jowo} lsp < repro-lsp.bin")
    statistik["detik"] = round(time.monotonic() - mulai, 2)
    return statistik


# ---------------------------------------------------------------- utama

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jowo", nargs="?", help="jalur binari jowo")
    parser.add_argument("--seed", type=int, default=20261225)
    parser.add_argument("--wates-detik", type=float, default=900)
    parser.add_argument("--pekerja", type=int, default=3)
    parser.add_argument("--permukaan", default="kabeh",
                        help="daftar pisah koma: hansip,rapi,kompile,"
                             "oracle,cithakan,raster,manifes,registry,lsp")
    parser.add_argument("--kasus-hansip", type=int, default=3000)
    parser.add_argument("--kasus-rapi", type=int, default=400)
    parser.add_argument("--kasus-kompile", type=int, default=250)
    parser.add_argument("--kasus-oracle", type=int, default=150)
    parser.add_argument("--kasus-cithakan", type=int, default=1500)
    parser.add_argument("--kasus-raster", type=int, default=1500)
    parser.add_argument("--kasus-manifes", type=int, default=600)
    parser.add_argument("--kasus-lsp", type=int, default=200)
    parser.add_argument("--kasus-registry", type=int, default=300)
    parser.add_argument("--simpan-temuan", default=None)
    parser.add_argument("--laporan-json", default=None)
    arg = parser.parse_args()

    jowo = pilih_binari(arg.jowo)
    if not jowo.is_file():
        print(f"binari jowo ora ketemu: {jowo}", file=sys.stderr)
        return 2
    kon = Konteks(jowo, arg.seed, arg.wates_detik, arg.simpan_temuan)
    permukaan = (["hansip", "rapi", "kompile", "oracle", "cithakan",
                  "raster", "manifes", "registry", "lsp"]
                 if arg.permukaan == "kabeh"
                 else [p.strip() for p in arg.permukaan.split(",")])
    versi = lakokake(kon, [str(jowo), "--version"], 5)
    print(f"fuzz 0.45: binari={jowo} "
          f"versi={ringkas_bita(versi['metu'] + versi['galat'], 80)} "
          f"seed={arg.seed} permukaan={','.join(permukaan)}", flush=True)

    asil = {}
    ditampa = []
    try:
        if "hansip" in permukaan or "kompile" in permukaan:
            asil["hansip"], ditampa = permukaan_hansip(
                kon, arg.kasus_hansip, arg.pekerja)
            print(f"hansip: {asil['hansip']}", flush=True)
        if "rapi" in permukaan:
            asil["rapi"] = permukaan_rapi(kon, arg.kasus_rapi,
                                          arg.pekerja)
            print(f"rapi: {asil['rapi']}", flush=True)
        if "kompile" in permukaan:
            asil["kompile"] = permukaan_kompile(
                kon, ditampa, arg.kasus_kompile, 30, arg.pekerja)
            print(f"kompile: {asil['kompile']}", flush=True)
        if "oracle" in permukaan:
            asil["oracle"] = permukaan_oracle(kon, arg.kasus_oracle,
                                              arg.pekerja)
            print(f"oracle: {asil['oracle']}", flush=True)
        if "cithakan" in permukaan:
            asil["cithakan"] = permukaan_cithakan(kon, arg.kasus_cithakan)
            print(f"cithakan: {asil['cithakan']}", flush=True)
        if "raster" in permukaan:
            asil["raster"] = permukaan_raster(kon, arg.kasus_raster)
            print(f"raster: {asil['raster']}", flush=True)
        if "manifes" in permukaan:
            asil["manifes"] = permukaan_manifes(kon, arg.kasus_manifes,
                                                arg.pekerja)
            print(f"manifes: {asil['manifes']}", flush=True)
        if "registry" in permukaan:
            asil["registry"] = permukaan_registry(kon, arg.kasus_registry)
            print(f"registry: {asil['registry']}", flush=True)
        if "lsp" in permukaan:
            asil["lsp"] = permukaan_lsp(kon, arg.kasus_lsp)
            print(f"lsp: {asil['lsp']}", flush=True)
    finally:
        kon.tulis_temuan()

    total_kasus = sum(s.get("kasus", 0) for s in asil.values())
    ringkesan = {
        "binari": str(jowo),
        "versi": (versi["metu"] + versi["galat"]).decode(
            "utf-8", "replace").strip(),
        "seed": arg.seed,
        "detik_total": round(time.monotonic() - kon.mulai, 2),
        "total_kasus": total_kasus,
        "permukaan": asil,
        "temuan": [{k: v for k, v in t.items() if not k.startswith("_")}
                   for t in kon.temuan],
    }
    print(f"TOTAL: {total_kasus} kasus, {len(kon.temuan)} temuan, "
          f"{ringkesan['detik_total']} detik")
    if arg.laporan_json:
        Path(arg.laporan_json).write_text(
            json.dumps(ringkesan, indent=2, ensure_ascii=False),
            encoding="utf-8")
        print(f"laporan json: {arg.laporan_json}")
    shutil.rmtree(kon.tmp, ignore_errors=True)
    return 1 if kon.temuan else 0


if __name__ == "__main__":
    sys.exit(main())
