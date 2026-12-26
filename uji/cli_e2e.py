#!/usr/bin/env python3
"""E2E CLI jowo (v0.14.0, sintaks v0.15.0): lakokake langsung, -c, stdin, REPL, cache.

Sing dipriksa: jeneng `jowo` wae lan undhakan, `jowo layang.jowo`
karo argumen (kalebu sing kaya bendera lan sawise --), stdin/stdout/
stderr lan kode weton program persis, layang jenenge anyar.jowo/
uji.jowo, `run` lama, cache kompile backend asli dengan jebakan
rustc/cargo (hit tidak mengubah entri cache; berkas utama atau
modul impor berubah selalu hasil baru; entri rusak tidak
dijalankan; tanpa cache, membersihkan, XDG, dan bersamaan), -c,
-, stdin pipa tanpa argumen, -o/--target, galat migrasi
--backend=rust/--backend rust/--rust (tetapi --rust sesudah --
tetap argumen program), proyek jowo.proyek dan penolakan
jawa.proyek/jawac.proyek lawas, program native layanan (lan WebKit yen pustakane ana)
liwat dalan langsung, REPL liwat stdin lan pty sungguhan (variabel/
fungsi/wangun/pamilih keri, blok multibaris, ekspresi telanjang,
galat lan panik ora mateni sesi, weton lan berkas lawas ora mbaleni,
nemtokake maneh, Ctrl-C ing prompt lan nalika program muter, Ctrl-D),
lan wektu lakokake kapisan lawan cache.

Jalankan: python3 uji/cli_e2e.py
Binari utama dari JOWO_BIN/JOWO atau asil/jowo (bootstrap).
"""
import concurrent.futures
import fcntl
import os
import platform
import pty
import re
import select
import shutil
import subprocess
import sys
import tempfile
import termios
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
# PATH tanpa ~/.cargo/bin (nol Rust); jebakan ditambah per kasus.
PATH = os.pathsep.join(
    p for p in os.environ.get("PATH", "").split(os.pathsep)
    if p and Path(p) != Path.home() / ".cargo/bin")
GAGAL = []
# Versi binari yang sedang diuji, diisi main() dari --version;
# dipakai assert banner REPL supaya tidak mengunci nomor versi
# rilis tertentu (assert basi tiap bump versi).
VERSI_BINARI = ""


def versi_tuple(versi):
    return tuple(int(x) for x in versi.split("."))


def versi_sumber():
    """Versi dari modul.versi_kompiler() di kompiler/modul.jowo.

    Sejak v0.45.0 itu satu-satunya sumber versi; cli_dhasar.versi()
    hanya meneruskan ke sana supaya kunci cache memakai versi
    yang sama dengan yang dicetak CLI.
    """
    sumber = (OYOD / "kompiler/modul.jowo").read_text()
    m = re.search(r'fungsi versi_kompiler\(\) -> tulisan:\s*\n\s*mbalekake '
                  r'"(\d+\.\d+\.\d+)"', sumber)
    return m.group(1) if m else ""


def priksa(jeneng, kahanan, katerangan=""):
    print(("OK  " if kahanan else "GAGAL ") + jeneng + ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def env_karo(cache, **tambahan):
    e = dict(os.environ, PATH=PATH, JOWO_CACHE=str(cache))
    e.pop("JOWO_TANPA_CACHE", None); e.pop("WOJO_TANPA_CACHE", None)
    e.update(tambahan)
    return e


def mlaku(wadhah, cache, *argumen, isian=None, **tambahan):
    return subprocess.run([str(JOWO), *argumen], cwd=wadhah,
                          env=env_karo(cache, **tambahan), input=isian,
                          capture_output=True, text=True, timeout=300)


def host_triple():
    # Host dari mekanisme platform/Jowo sendiri, bukan rustc -vV:
    # tiga target backend asli saja.
    if sys.platform.startswith("win"):
        return "x86_64-pc-windows-gnu"
    if platform.machine().lower() in ("aarch64", "arm64"):
        return "aarch64-unknown-linux-gnu"
    return "x86_64-unknown-linux-gnu"


def jebakan_toolchain(wadhah):
    """Jebakan rustc/cargo/jowo-rust: mencatat lalu gagal.

    Cache backend asli tidak boleh memanggil toolchain Rust;
    panggilan apa pun tercatat dan membuat kasus gagal.
    Mengembalikan (folder_jebakan, fungsi_cacah_panggilan).
    """
    folder = wadhah / "jebakan"
    folder.mkdir(exist_ok=True)
    cacah = wadhah / "cacah-jebakan.txt"
    for nama in ("rustc", "cargo", "jowo-rust"):
        skrip = folder / nama
        skrip.write_text(
            "#!/bin/sh\n"
            f'echo "{nama} $*" >> "{cacah}"\n'
            "exit 99\n")
        skrip.chmod(0o755)
    return folder, lambda: len(cacah.read_text().splitlines()) \
        if cacah.exists() else 0


def tandha_entri(cache):
    """Tanda entri cache (inode+mtime+ukuran binari) atau None."""
    folder = Path(cache) / "kompile"
    if not folder.is_dir():
        return None
    entri = [d for d in folder.iterdir()
             if not d.name.startswith(".")]
    if len(entri) != 1:
        return ("cacah", len(entri))
    binari = entri[0] / "binari"
    if not binari.is_file():
        return ("tanpa-binari", entri[0].name)
    st = binari.stat()
    return (entri[0].name, st.st_ino, st.st_mtime_ns, st.st_size)


def ana_pustaka(soname):
    wadhah = ("/usr/lib", "/usr/lib64", "/lib", "/lib64",
              "/usr/lib/x86_64-linux-gnu", "/lib/x86_64-linux-gnu",
              "/usr/lib/aarch64-linux-gnu", "/lib/aarch64-linux-gnu")
    if any((Path(d) / soname).exists() for d in wadhah):
        return True
    try:
        weton = subprocess.run(["ldconfig", "-p"], capture_output=True, text=True).stdout
        return any(b.strip().startswith(soname) for b in weton.splitlines())
    except OSError:
        return False


def uji_pty(w, cache):
    """REPL ing terminal sungguhan: tanpa argumen, prompt, blok,
    Ctrl-C, Ctrl-D. Dudu pipa sing diaku terminal."""
    master, slave = pty.openpty()

    def sesi_anyar():
        os.setsid()
        fcntl.ioctl(0, termios.TIOCSCTTY, 0)

    proses = subprocess.Popen([str(JOWO)], cwd=w, env=env_karo(cache),
                               stdin=slave, stdout=slave, stderr=slave,
                               preexec_fn=sesi_anyar, close_fds=True)
    os.close(slave)
    wadhah = b""

    def ngenteni(tandha, wates=90):
        nonlocal wadhah
        pungkasan = time.monotonic() + wates
        while tandha.encode() not in wadhah:
            isih = pungkasan - time.monotonic()
            if isih <= 0 or proses.poll() is not None and not select.select([master], [], [], 0)[0]:
                break
            siap, _, _ = select.select([master], [], [], min(isih, 0.5))
            if siap:
                try:
                    potongan = os.read(master, 65536)
                except OSError:
                    break
                if not potongan:
                    break
                wadhah += potongan
        ketemu = tandha.encode() in wadhah
        if ketemu:
            wadhah = wadhah.split(tandha.encode(), 1)[1]
        return ketemu

    def kirim(teks):
        os.write(master, teks.encode() if isinstance(teks, str) else teks)

    try:
        priksa("pty: tanpa argumen dadi REPL",
               ngenteni("REPL basa Jowo") and ngenteni("jowo> "))
        kirim("iki x = 20\n")
        priksa("pty: prompt bali sawise iki", ngenteni("jowo> "))
        kirim("x + 22\n")
        priksa("pty: ekspresi telanjang dituduhake", ngenteni("42") and ngenteni("jowo> "))
        kirim("fungsi tikel(n: utuh) -> utuh:\n")
        ana_terus = ngenteni("...   ")
        kirim("    mbalekake n * 2\n")
        ana_terus = ana_terus and ngenteni("...   ")
        kirim("\n")
        priksa("pty: blok multibaris karo prompt lanjutan",
               ana_terus and ngenteni("jowo> "))
        kirim("tikel(x + 1)\n")
        priksa("pty: fungsi keri ing sesi", ngenteni("42") and ngenteni("jowo> "))

        kirim(b"\x03")  # Ctrl-C ing prompt
        priksa("pty: Ctrl-C ing prompt ora mateni REPL",
               ngenteni("Ctrl-C") and ngenteni("jowo> ") and proses.poll() is None)

        # Program sing muter tanpa mandheg: wetone mili langsung,
        # Ctrl-C mateni programe, REPL urip lan x ora owah.
        kirim("yen bener:\n")
        ngenteni("...   ")
        kirim('    nulis "wiwit" + " muter"\n')
        ngenteni("...   ")
        kirim("    nalika bener:\n")
        ngenteni("...   ")
        kirim("        x = x + 1\n")
        ngenteni("...   ")
        kirim("\n")
        mili = ngenteni("wiwit muter")
        kirim(b"\x03")
        priksa("pty: Ctrl-C mateni program sing muter, REPL urip",
               mili and ngenteni("ora disimpen ing sesi") and ngenteni("jowo> ")
               and proses.poll() is None)
        kirim("x\n")
        priksa("pty: masukan sing dipateni ora ngowahi sesi",
               ngenteni("20") and ngenteni("jowo> "))

        kirim(b"\x04")  # Ctrl-D
        try:
            kode = proses.wait(timeout=30)
        except subprocess.TimeoutExpired:
            kode = None
        priksa("pty: Ctrl-D metu kode 0", kode == 0, f"kode={kode}")
    finally:
        if proses.poll() is None:
            proses.kill()
            proses.wait()
        os.close(master)


def main():
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(setel JOWO_BIN/JOWO atau letakkan hasil bootstrap "
              "di asil/jowo)")
        return 1
    host = host_triple()
    with tempfile.TemporaryDirectory() as t:
        w = Path(t)
        cache = w / "cache"

        # ---- nama dan versi dari sumber Jowo, bukan Cargo.toml ----
        # Assert versi dinamis (tahan bump rilis berikutnya): versi
        # sumber dibaca dari modul.versi_kompiler() di kompiler/modul.jowo dan
        # versi binari dari --version. Binari seed boleh lebih lama
        # dari sumber selama pengembangan (mis. seed 0.36.0 saat
        # sumber sudah 0.37.0), tetapi tidak boleh lebih baru dari
        # sumber, dan keduanya harus semver yang sah. Untuk rilis,
        # koordinator bisa mengunci persis lewat
        # JOWO_VERSI_DIKAREPAKE=0.37.0: sumber DAN binari wajib
        # sama persis dengan nilai itu.
        global VERSI_BINARI
        v_sumber = versi_sumber()
        dikarepake = os.environ.get("JOWO_VERSI_DIKAREPAKE", "")
        priksa("versi sumber Jowo semver"
               + (f" persis {dikarepake}" if dikarepake else ""),
               bool(v_sumber)
               and (not dikarepake or v_sumber == dikarepake),
               f"versi_sumber={v_sumber!r} dikarepake={dikarepake!r}")
        r = mlaku(w, cache, "--version")
        m = re.match(r"jowo (\d+\.\d+\.\d+) — ", r.stdout)
        VERSI_BINARI = m.group(1) if m else ""
        priksa("--version semver, ora ngluwihi versi sumber"
               + (f", persis {dikarepake}" if dikarepake else ""),
               r.returncode == 0 and bool(VERSI_BINARI)
               and bool(v_sumber)
               and versi_tuple(VERSI_BINARI) <= versi_tuple(v_sumber)
               and (not dikarepake or VERSI_BINARI == dikarepake),
               r.stdout + r.stderr
               + f" versi_sumber={v_sumber!r}")
        r = mlaku(w, cache, "--help")
        priksa("--help cetha", r.returncode == 0 and "jowo <layang.jowo> [argumen...]" in r.stdout
               and "jowo -c" in r.stdout and "REPL" in r.stdout
               and "jowo anyar <jeneng>" in r.stdout and "--resikake-cache" in r.stdout
               and "dudu interpreter" in r.stdout, r.stdout + r.stderr)

        # ---- lakokake langsung ----
        (w / "p.jowo").write_text(
            'nulis "halo", cacah_argumen(), argumen(0), argumen(1), argumen(2)\n'
            'iki jeneng = takon("")\n'
            'nulis "stdin:", jeneng\n'
            'nulis_galat("galat-program")\n'
            'metu(7)\n')
        r = mlaku(w, cache, "p.jowo", "--bebas", "-x", "telung", isian="Arin\n")
        priksa("langsung: argumen kaya bendera + stdin + stderr + kode 7",
               r.returncode == 7 and r.stdout == "halo 3 --bebas -x telung\nstdin: Arin\n"
               and r.stderr == "galat-program\n" and not (w / "p").exists(),
               f"{r.returncode} {r.stdout!r} {r.stderr!r}")
        r = mlaku(w, cache, "p.jowo", "--", "-o", "--target", "--rust", isian="B\n")
        priksa("langsung: -- nglolosake -o/--target/--rust dadi argumen",
               r.returncode == 7 and r.stdout.startswith("halo 3 -o --target --rust\n"),
               r.stdout + r.stderr)
        r = subprocess.run([str(JOWO), "p.jowo", b"\xff\xfe"], cwd=w,
                           env=env_karo(cache), input=b"C\n", capture_output=True, timeout=300)
        priksa("langsung: argumen dudu UTF-8 ora panik",
               r.returncode == 7 and b"halo 1" in r.stdout, f"{r.returncode} {r.stdout!r} {r.stderr!r}")
        (w / "anyar.jowo").write_text('nulis "layang anyar"\n')
        (w / "uji.jowo").write_text('nulis "layang uji"\n')
        r1 = mlaku(w, cache, "anyar.jowo")
        r2 = mlaku(w, cache, "uji.jowo")
        priksa("anyar.jowo lan uji.jowo iku layang, dudu prentah proyek",
               r1.stdout == "layang anyar\n" and r2.stdout == "layang uji\n",
               r1.stdout + r1.stderr + r2.stdout + r2.stderr)
        r = mlaku(w, cache, "run", "uji.jowo")
        priksa("run lawas isih nglakokake", r.returncode == 0 and r.stdout == "layang uji\n",
               r.stdout + r.stderr)
        r = mlaku(w, cache, "ora-ana.jowo")
        priksa("berkas ilang", r.returncode == 1 and r.stderr.startswith("jowo: ")
               and "ora-ana.jowo" in r.stderr, r.stdout + r.stderr)
        r = mlaku(w, cache, "--ora-dikenal")
        priksa("pilihan ora dikenal", r.returncode == 1 and "pilihan ora dikenal" in r.stderr
               and "--help" in r.stderr, r.stdout + r.stderr)
        (w / "salah.jowo").write_text('iki n: utuh = "dudu angka"\n')
        r = mlaku(w, cache, "salah.jowo")
        priksa("langsung: galat jinising tetep galat jowo", r.returncode == 1
               and "salah.jowo:1:" in r.stderr, r.stdout + r.stderr)

        # ---- cache backend asli + jebakan toolchain ----
        c = w / "cache-uji"; c.mkdir()
        (c / "modul").mkdir()
        (c / "modul/hitung.jowo").write_text(
            "fungsi tikel(n: utuh) -> utuh:\n    mbalekake n * 2\n")
        (c / "utama.jowo").write_text(
            'nganggo "modul/hitung.jowo" dadi hitung\nnulis hitung.tikel(21)\n')
        folder_jebakan, cacah_jebakan = jebakan_toolchain(c)
        env_jebakan = {
            "PATH": str(folder_jebakan) + os.pathsep + PATH,
            "RUSTC": str(folder_jebakan / "rustc"),
        }
        cache_c = c / "cache"
        r = mlaku(c, cache_c, "utama.jowo", **env_jebakan)
        tandha1 = tandha_entri(cache_c)
        priksa("cache: pertama mengompile dan membuat entri",
               r.returncode == 0 and r.stdout == "42\n"
               and tandha1 is not None and cacah_jebakan() == 0,
               f"tandha={tandha1} jebakan={cacah_jebakan()} {r.stdout}{r.stderr}")
        r = mlaku(c, cache_c, "utama.jowo", **env_jebakan)
        priksa("cache: hit tidak mengubah entri",
               r.returncode == 0 and r.stdout == "42\n"
               and tandha_entri(cache_c) == tandha1
               and cacah_jebakan() == 0,
               f"tandha={tandha_entri(cache_c)} jebakan={cacah_jebakan()}")
        # Waktu berkas diubah tanpa isi berubah: tetap hit (kunci isi).
        os.utime(c / "utama.jowo", (time.time() + 3600, time.time() + 3600))
        r = mlaku(c, cache_c, "utama.jowo", **env_jebakan)
        priksa("cache: mtime saja tidak membuat entri baru",
               tandha_entri(cache_c) == tandha1 and r.stdout == "42\n",
               f"tandha={tandha_entri(cache_c)}")
        (c / "utama.jowo").write_text(
            'nganggo "modul/hitung.jowo" dadi hitung\nnulis hitung.tikel(22)\n')
        r = mlaku(c, cache_c, "utama.jowo", **env_jebakan)
        priksa("cache: berkas utama berubah hasil baru",
               r.stdout == "44\n" and cacah_jebakan() == 0,
               f"jebakan={cacah_jebakan()} {r.stdout}{r.stderr}")
        (c / "modul/hitung.jowo").write_text(
            "fungsi tikel(n: utuh) -> utuh:\n    mbalekake n * 3\n")
        r = mlaku(c, cache_c, "utama.jowo", **env_jebakan)
        priksa("cache: modul impor berubah hasil baru, tidak basi",
               r.stdout == "66\n" and cacah_jebakan() == 0,
               f"jebakan={cacah_jebakan()} {r.stdout}{r.stderr}")
        tandha66 = tandha_entri(cache_c)
        r = mlaku(c, cache_c, "--tanpa-cache", "utama.jowo", **env_jebakan)
        r2 = mlaku(c, cache_c, "utama.jowo", JOWO_TANPA_CACHE="1",
                   **env_jebakan)
        priksa("--tanpa-cache dan JOWO_TANPA_CACHE hasil benar, entri utuh",
               r.stdout == r2.stdout == "66\n"
               and tandha_entri(cache_c) == tandha66
               and cacah_jebakan() == 0,
               f"tandha={tandha_entri(cache_c)} jebakan={cacah_jebakan()}")
        r = mlaku(c, cache_c, "--resikake-cache", **env_jebakan)
        priksa("--resikake-cache menghapus entri",
               r.returncode == 0 and "wis diresiki" in r.stdout
               and not (cache_c / "kompile").exists(),
               r.stdout + r.stderr)
        r2 = mlaku(c, cache_c, "utama.jowo", **env_jebakan)
        priksa("sesudah resikake mengompile lagi",
               r2.stdout == "66\n" and tandha_entri(cache_c) is not None
               and cacah_jebakan() == 0,
               f"jebakan={cacah_jebakan()} {r2.stdout}{r2.stderr}")
        # Entri rusak tidak pernah dijalankan.
        entri = [d for d in (cache_c / "kompile").iterdir() if not d.name.startswith(".")]
        priksa("cache: satu entri untuk satu kode", len(entri) == 1, str(entri))
        with open(entri[0] / "binari", "ab") as f:
            f.write(b"rusak")
        r = mlaku(c, cache_c, "utama.jowo", **env_jebakan)
        priksa("cache: binari rusak dikompile ulang, bukan dijalankan",
               r.returncode == 0 and r.stdout == "66\n"
               and cacah_jebakan() == 0,
               f"jebakan={cacah_jebakan()} {r.stdout}{r.stderr}")
        # XDG_CACHE_HOME bila JOWO_CACHE tidak ada.
        e = env_karo(cache_c, XDG_CACHE_HOME=str(c / "xdg"))
        del e["JOWO_CACHE"]
        r = subprocess.run([str(JOWO), "utama.jowo"], cwd=c, env=e,
                           capture_output=True, text=True, timeout=300)
        priksa("cache: XDG_CACHE_HOME/jowo", r.stdout == "66\n"
               and (c / "xdg/jowo/kompile").is_dir(), r.stdout + r.stderr)
        # Bersamaan: empat proses, satu entri utuh.
        cache_bebarengan = c / "cache-bebarengan"
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as kolam:
            asil = list(kolam.map(lambda _: mlaku(c, cache_bebarengan, "utama.jowo"), range(4)))
        entri = [d for d in (cache_bebarengan / "kompile").iterdir() if not d.name.startswith(".")]
        priksa("cache: empat proses bersamaan, satu entri utuh",
               all(r.returncode == 0 and r.stdout == "66\n" for r in asil) and len(entri) == 1,
               f"{[(r.returncode, r.stdout, r.stderr) for r in asil]} {entri}")

        # ---- -c lan stdin ----
        r = mlaku(w, cache, "-c", 'nulis "halo", cacah_argumen(), argumen(0)', "siji")
        priksa("-c karo argumen", r.returncode == 0 and r.stdout == "halo 1 siji\n",
               r.stdout + r.stderr)
        r = mlaku(w, cache, "-c", "metu(9)")
        priksa("-c kode weton persis", r.returncode == 9, r.stdout + r.stderr)
        r = mlaku(w, cache, "-c", 'iki n: utuh = "x"')
        priksa("-c galat nganggo label <prentah>, dudu layang sauntara",
               r.returncode == 1 and "<prentah>:1:" in r.stderr and "sauntara" not in r.stderr,
               r.stdout + r.stderr)
        r = mlaku(c, cache, "-c",
                  'nganggo "modul/hitung.jowo" dadi hitung\nnulis hitung.tikel(10)')
        priksa("-c impor relatif marang wadhah saiki", r.stdout == "30\n", r.stdout + r.stderr)
        priksa("layang sauntara -c ora keri", not list(c.glob(".jowo-sauntara-*"))
               and not list(w.glob(".jowo-sauntara-*")))
        r = mlaku(w, cache, "-", "arg-siji",
                  isian='nulis "saka stdin", argumen(0)\niki s = takon("")\nnulis "stdin programe:", dawa(s)\n')
        priksa("- maca program saka stdin, stdin programe entek",
               r.returncode == 0 and r.stdout == "saka stdin arg-siji\nstdin programe: 0\n",
               r.stdout + r.stderr)
        r = mlaku(w, cache, isian='nulis "pipa tanpa argumen"\n')
        priksa("tanpa argumen + stdin pipa = program saka stdin",
               r.returncode == 0 and r.stdout == "pipa tanpa argumen\n", r.stdout + r.stderr)
        r = mlaku(w, cache, isian="")
        priksa("stdin kosong metu 0", r.returncode == 0 and r.stdout == "", r.stdout + r.stderr)
        r = mlaku(w, cache, "-c")
        priksa("-c tanpa kode galat rapi", r.returncode == 1 and "sawise '-c'" in r.stderr,
               r.stdout + r.stderr)

        # ---- kompile cetha tetep ----
        (w / "halo.jowo").write_text('nulis "halo kompile"\n')
        r = mlaku(w, cache, "halo.jowo", "-o", "sapaan")
        priksa("-o sawise layang", r.returncode == 0
               and r.stdout == "jowo: 'halo.jowo' -> binari 'sapaan'\n"
               and subprocess.run([str(w / "sapaan")], capture_output=True, text=True).stdout
               == "halo kompile\n", r.stdout + r.stderr)
        r = mlaku(w, cache, "halo.jowo", "-o", "halo-target", "--target", host)
        priksa("-o banjur --target (urutan lawas)", r.returncode == 0
               and (w / "halo-target").is_file(), r.stdout + r.stderr)
        r = mlaku(w, cache, "--target", host, "halo.jowo")
        priksa("--target tanpa -o dadi jeneng layang", r.returncode == 0
               and (w / "halo").is_file(), r.stdout + r.stderr)
        # Flag lama galat migrasi; --backend=asli tetap diterima.
        for jeneng, args in (
                ("--rust", ("--rust", "halo.jowo")),
                ("--rust -c", ("--rust", "-c", 'nulis "x"')),
                ("--backend=rust", ("--backend=rust", "halo.jowo")),
                ("--backend rust", ("--backend", "rust", "halo.jowo"))):
            r = mlaku(w, cache, *args)
            priksa(f"galat migrasi {jeneng}",
                   r.returncode != 0 and "fn main" not in r.stdout
                   and "wis dibusak ing Jowo v0.34.0" in r.stderr,
                   r.stdout[:300] + r.stderr)
        r = mlaku(w, cache, "--backend=asli", "halo.jowo", "-o", "halo-asli")
        priksa("--backend=asli tetap diterima",
               r.returncode == 0 and (w / "halo-asli").is_file(),
               r.stdout + r.stderr)
        r = mlaku(w, cache, "halo.jowo", "-o", "x", "argumen-program")
        priksa("argumen program ing cara kompile ditolak cetha", r.returncode == 1
               and "cara kompile" in r.stderr, r.stdout + r.stderr)

        # ---- native liwat dalan langsung ----
        if all(ana_pustaka(s) for s in ("libssl.so.3", "libcrypto.so.3",
                                        "libsqlite3.so.0", "libargon2.so.1")):
            (w / "lay.jowo").write_text('nganggo layanan\nnulis layanan.lolos_html("<arin>")\n')
            r = mlaku(w, cache, "lay.jowo")
            priksa("langsung: layanan native (OpenSSL/SQLite/Argon2)",
                   r.returncode == 0 and r.stdout == "&lt;arin&gt;\n", r.stdout + r.stderr)
        else:
            print("LEWATI layanan native: pustaka layanan ora ana ing mesin iki")
        if ana_pustaka("libwebkit2gtk-4.1.so.0") and ana_pustaka("libgtk-3.so.0"):
            (w / "web.jowo").write_text('nganggo webkit\nnulis webkit.nomer_undhakan()\n')
            r = mlaku(w, cache, "web.jowo")
            priksa("langsung: WebKit native", r.returncode == 0
                   and r.stdout.strip().split(".")[0].isdigit(), r.stdout + r.stderr)
        else:
            print("LEWATI WebKit native: libwebkit2gtk-4.1.so.0 ora ana ing mesin iki")

        # ---- proyek: jowo.proyek lan migrasi ----
        r = mlaku(w, cache, "anyar", "proyekku")
        p = w / "proyekku"
        priksa("anyar gawe jowo.proyek wae", r.returncode == 0
               and (p / "jowo.proyek").is_file() and not (p / "jawac.proyek").exists()
               and "jowo lakokake" in r.stdout, r.stdout + r.stderr)
        r = mlaku(p, cache, "lakokake")
        priksa("proyek anyar lakokake", r.returncode == 0
               and "Sugeng rawuh saka proyekku!" in r.stdout, r.stdout + r.stderr)

        # Berkas proyek lawas DITOLAK kanthi pesen migrasi, dudu diwaca
        # meneng-meneng lan dudu "ora ana proyek" (uji lengkap alat
        # migrasine ing uji/jowo_rename_e2e.py).
        for jeneng_lawas in ("jawa.proyek", "jawac.proyek"):
            lawas = w / f"proyek-{jeneng_lawas}"; lawas.mkdir()
            isi_lawas = "jeneng = lawasku\nutama = utama.jawa\n"
            (lawas / jeneng_lawas).write_text(isi_lawas)
            (lawas / "utama.jawa").write_text('nulis "saka proyek lawas"\n')
            r = mlaku(lawas, cache, "lakokake")
            priksa(f"{jeneng_lawas} ditolak kanthi pesen migrasi",
                   r.returncode == 1 and jeneng_lawas in r.stderr
                   and "jowo.proyek" in r.stderr
                   and "migrasi-jowo.py" in r.stderr
                   and (lawas / jeneng_lawas).read_text() == isi_lawas
                   and not (lawas / "jowo.proyek").exists()
                   and not (lawas / "asil").exists(), r.stdout + r.stderr)
        lawas = w / "proyek-jawa.proyek"
        (lawas / "jowo.proyek").write_text("jeneng = anyarku\n")
        (lawas / "utama.jowo").write_text('nulis "anyar"\n')
        r = mlaku(lawas, cache, "bangun")
        priksa("loro-lorone ana: jowo.proyek menang, sing lawas ora dideleng",
               r.returncode == 0 and (lawas / "asil/anyarku").is_file(),
               r.stdout + r.stderr)
        kosong = w / "kosong"; kosong.mkdir()
        r = mlaku(kosong, cache, "bangun")
        priksa("tanpa berkas proyek galat cetha", r.returncode == 1
               and "ora ana jowo.proyek utawa laras.konfig ing wadhah iki" in r.stderr
               and "jowo bangun <berkas.jowo>" in r.stderr,
               r.stdout + r.stderr)

        # ---- REPL liwat stdin ----
        repl = w / "repl"; repl.mkdir()
        (repl / "modul").mkdir()
        (repl / "modul/hitung.jowo").write_text(
            "fungsi tikel(n: utuh) -> utuh:\n    mbalekake n * 2\n")
        masukan = "\n".join([
            "1 + 2",
            "iki x = 20",
            "x + 22",
            'nulis "sepisan wae"',
            "x = x + 1",
            "x",
            "fungsi tikel(n: utuh) -> utuh:",
            "    mbalekake n * 2",
            "",
            "tikel(x)",
            "yen x > 10:",
            "    x = x + 100",
            "liyane:",
            "    x = 0",
            "",
            "x",
            'iki n: utuh = "dudu angka"',
            "iki rusak =",
            "1 / 0",
            "x",
            "iki gunggung = 0",
            "kanggo i ing 1 nganti 5:",
            "    gunggung = gunggung + i",
            "",
            "gunggung",
            "cocogake gunggung:",
            '    15: nulis "lima las"',
            '    _: nulis "liya"',
            "",
            "iki d = [1, 2]",
            "tambah(d, 3)",
            "d",
            "wangun Wong:",
            "    jeneng: tulisan",
            "    umur: utuh",
            "",
            'iki wong = Wong { jeneng: "Arin", umur: 20 }',
            "wong.jeneng",
            "pamilih Kahanan:",
            "    Siap",
            "    Gagal(tulisan)",
            "",
            'iki kk = Kahanan.Gagal("ajur")',
            "cocogake kk:",
            '    Siap: nulis "siap"',
            '    Gagal(e): nulis "gagal", e',
            "",
            'nganggo "modul/hitung.jowo" dadi hitung',
            "hitung.tikel(21)",
            "fungsi f() -> utuh:",
            "    mbalekake 1",
            "",
            "f()",
            "fungsi f() -> utuh:",
            "    mbalekake 2",
            "",
            "f()",
            'nambah_berkas("cathetan.txt", "x")',
            "x",
            "x",
            'iki wangsulan = takon("Sapa? ")',
            "dawa(wangsulan)",
            "wadah cacah: utuh = 0",
            "fungsi tambah_siji():",
            "    cacah = cacah + 1",
            "",
            "tambah_siji()",
            "tambah_siji()",
            "cacah",
            "metu(3)",
            "cacah",
            "pitulung",
            "wiwit_maneh",
            "x",
            "metu",
            ""]) + "\n"
        r = mlaku(repl, cache, "-i", isian=masukan)
        weton = r.stdout
        # Banner REPL wajib versi binari yang sama dengan --version
        # (dinamis, bukan nomor rilis yang dikunci di uji).
        priksa("REPL stdin: metu 0 lan prompt", r.returncode == 0
               and bool(VERSI_BINARI)
               and weton.startswith(f"jowo {VERSI_BINARI} — REPL")
               and "jowo> " in weton and "...   " in weton,
               weton + r.stderr)
        for tandha, jeneng in [
                ("jowo> 3\n", "ekspresi telanjang 1+2"),
                ("42\n", "variabel keri"),
                ("121\n", "blok yen/liyane ngowahi variabel"),
                ("15\n", "kanggo multibaris"),
                ("lima las\n", "cocogake"),
                ("[1, 2, 3]\n", "tambah dhaptar keri"),
                ("Arin\n", "wangun keri"),
                ("gagal ajur\n", "pamilih + cocogake"),
                ("sesi wis dikosongake\n", "wiwit_maneh")]:
            priksa(f"REPL: {jeneng}", tandha in weton, weton + r.stderr)
        priksa("REPL: weton lawas ora tau mbaleni",
               weton.count("sepisan wae") == 1 and weton.count("lima las") == 1
               and weton.count("gagal ajur") == 1, weton)
        priksa("REPL: berkas pranyatan sing dibuang ora ditulis maneh",
               (repl / "cathetan.txt").read_text() == "x",
               repr((repl / "cathetan.txt").read_text()))
        priksa("REPL: nemtokake maneh fungsi ngganti sing lawas",
               "jowo> 1\n" in weton and "jowo> 2\n" in weton, weton + r.stderr)
        priksa("REPL: galat jinising/sintaks nganggo <repl> lan sesi urip",
               "<repl>:1:" in r.stderr and "galat jinising" in r.stderr
               and weton.count("121\n") >= 2, weton + r.stderr)
        priksa("REPL: panik ora mateni lan ora disimpen",
               "dipara nol" in weton and "ora disimpen ing sesi" in r.stderr,
               weton + r.stderr)
        priksa("REPL: fungsi sing ngowahi jembar keri, metu(3) ora disimpen",
               weton.count("jowo> 2\n") >= 2 and "metu kode 3" in r.stderr,
               weton + r.stderr)
        priksa("REPL: takon jujur stdin kosong",
               "takon() ing REPL entuk stdin kosong" in r.stderr, r.stderr)
        priksa("REPL: pitulung jujur bab kompile lan efek samping",
               "dudu\ninterpreter" in weton or "dudu interpreter" in weton, weton)
        priksa("REPL: sawise wiwit_maneh variabel ilang",
               "variabel 'x' ora dikenal" in r.stderr, r.stderr)
        r = mlaku(repl, cache, "--repl", isian="iki a = 5\na * 2\n")
        priksa("REPL: EOF tanpa metu metu 0", r.returncode == 0 and "10\n" in r.stdout,
               r.stdout + r.stderr)

        # ---- REPL pty sungguhan ----
        uji_pty(repl, cache)

        # ---- wektu: kapisan lawan cache ----
        gedhe = w / "gedhe.jowo"
        gedhe.write_text("".join(
            f"fungsi f{i}(n: utuh) -> utuh:\n    mbalekake n + {i}\n" for i in range(200))
            + 'nulis "gedhe", f199(1), f100(2)\n')
        ukuran = [("halo", w / "halo.jowo"),
                  ("uji/fixtures/contoh-lama/fondasi.jowo", OYOD / "uji/fixtures/contoh-lama/fondasi.jowo"),
                  ("200 fungsi", gedhe)]
        if (w / "lay.jowo").exists():
            ukuran.append(("layanan native", w / "lay.jowo"))
        for jeneng, layang in ukuran:
            cache_ukur = w / f"cache-ukur-{jeneng.split()[0].replace('/', '-')}"
            wiwit = time.monotonic()
            r1 = mlaku(w, cache_ukur, str(layang))
            kapisan = time.monotonic() - wiwit
            wiwit = time.monotonic()
            r2 = mlaku(w, cache_ukur, str(layang))
            kapindho = time.monotonic() - wiwit
            print(f"wektu {jeneng}: kapisan {kapisan:.3f} detik, cache {kapindho:.3f} detik")
            priksa(f"wektu {jeneng}: cache luwih cepet lan asil padha",
                   r1.returncode == r2.returncode == 0 and r1.stdout == r2.stdout
                   and kapindho < kapisan,
                   f"kapisan={kapisan:.3f} cache={kapindho:.3f} {r1.stdout}{r1.stderr}{r2.stdout}{r2.stderr}")

    print(f"\ncli: {'KABEH LULUS' if not GAGAL else str(len(GAGAL)) + ' GAGAL: ' + ', '.join(GAGAL)}")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
