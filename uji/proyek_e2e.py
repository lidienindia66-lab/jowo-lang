#!/usr/bin/env python3
"""E2E piranti proyek jowo: anyar, bangun, lakokake, uji.

Sing dipriksa: alur anyar->bangun->lakokake->uji nganti binari sungguhan,
impor modul lokal saka utama lan saka uji, argumen lan kode weton
lakokake, uji gagal/ora bisa dikompile kadeteksi tanpa mandhegake liyane,
jeneng jahat ditolak sadurunge ana berkas digawe, ora nimpa sing wis ana,
jowo.proyek rusak galat rapi sing nyebut baris, target ing berkas lan
--target sing ngalahake, proyek jenenge 'uji' ora tabrakan, lan prentah
lama (-o, run, --target, --version) tetap jalan, --rust dan
backend = rust galat migrasi, backend = asli tetap diterima, dan
`jowo berkas.jowo` saiki nglakokake langsung (uji CLI kebak ing
uji/cli_e2e.py).

Jalankan: python3 uji/proyek_e2e.py
Binari utama dari argumen, JOWO_BIN/JOWO, atau asil/jowo.
"""
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
    or OYOD / "asil" / "jowo").resolve()
ENV = dict(os.environ,
           PATH=os.pathsep.join(
               p for p in os.environ.get("PATH", "").split(os.pathsep)
               if p and Path(p) != Path.home() / ".cargo/bin"),
           JOWO_CACHE=tempfile.mkdtemp(prefix="jowo-proyek-cache-"))
GAGAL = []


def priksa(jeneng, kahanan, katerangan=""):
    print(("OK  " if kahanan else "GAGAL ") + jeneng + ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def mlaku(wadhah, *argumen):
    return subprocess.run([str(JOWO), *argumen], cwd=wadhah, env=ENV,
                          capture_output=True, text=True, timeout=300)


def host_triple():
    # Host dari mekanisme platform/Jowo sendiri, bukan rustc -vV:
    # tiga target backend asli saja.
    if sys.platform.startswith("win"):
        return "x86_64-pc-windows-gnu"
    if platform.machine().lower() in ("aarch64", "arm64"):
        return "aarch64-unknown-linux-gnu"
    return "x86_64-unknown-linux-gnu"


def main():
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, atau "
              "letakkan hasil bootstrap di asil/jowo)")
        return 1
    host = host_triple()
    silang = ("x86_64-unknown-linux-musl" if host.startswith("aarch64")
              else "aarch64-unknown-linux-musl")
    with tempfile.TemporaryDirectory() as t:
        w = Path(t)

        # ---- anyar + alur dhasar ----
        r = mlaku(w, "anyar", "halo")
        p = w / "halo"
        priksa("anyar gawe proyek", r.returncode == 0
               and (p / "jowo.proyek").is_file() and (p / "utama.jowo").is_file()
               and (p / "uji/tuladha.jowo").is_file()
               and "jeneng = halo" in (p / "jowo.proyek").read_text(),
               r.stdout + r.stderr)
        (p / "utama.jowo").write_text("# tandha dhewe\n" + (p / "utama.jowo").read_text())
        r = mlaku(w, "anyar", "halo")
        priksa("anyar ora nimpa sing wis ana", r.returncode != 0 and "wis ana" in r.stderr
               and (p / "utama.jowo").read_text().startswith("# tandha dhewe"),
               r.stdout + r.stderr)
        (w / "berkas-biyasa").write_text("aja ditimpa")
        r = mlaku(w, "anyar", "berkas-biyasa")
        priksa("anyar ora nimpa berkas", r.returncode != 0
               and (w / "berkas-biyasa").read_text() == "aja ditimpa", r.stdout + r.stderr)

        r = mlaku(p, "bangun")
        binari = p / "asil/halo"
        priksa("bangun dadi asil/<jeneng>", r.returncode == 0 and binari.is_file(),
               r.stdout + r.stderr)
        r = subprocess.run([str(binari)], capture_output=True, text=True)
        priksa("binari asil jalan", r.returncode == 0 and r.stdout == "Sugeng rawuh saka halo!\n",
               r.stdout + r.stderr)
        r = mlaku(p, "uji")
        priksa("uji tuladha gawan lulus", r.returncode == 0
               and "uji: 1 lulus, 0 gagal (saka 1)" in r.stdout, r.stdout + r.stderr)

        # Impor lokal saka utama lan saka uji (ora ana registry/jaringan).
        (p / "modul").mkdir()
        (p / "modul/hitung.jowo").write_text(
            "fungsi tikel(n: utuh) -> utuh:\n    mbalekake n * 2\n")
        (p / "utama.jowo").write_text(
            'nganggo "modul/hitung.jowo" dadi hitung\n'
            'nulis hitung.tikel(21), cacah_argumen(), argumen(0)\n')
        (p / "uji/hitung.jowo").write_text(
            'nganggo "../modul/hitung.jowo" dadi hitung\n'
            "yen hitung.tikel(3) != 6:\n    metu(1)\n")
        r = mlaku(p, "lakokake", "--", "sugeng", "donyane")
        priksa("lakokake + argumen sawise --", r.returncode == 0
               and "42 2 sugeng\n" in r.stdout, r.stdout + r.stderr)
        r = mlaku(p, "uji")
        priksa("uji impor lokal lulus kabeh", r.returncode == 0
               and "uji: 2 lulus, 0 gagal (saka 2)" in r.stdout, r.stdout + r.stderr)
        r = mlaku(p, "lakokake", "tanpa-tandha")
        priksa("lakokake argumen tanpa -- ditolak", r.returncode != 0
               and "carane:" in r.stderr, r.stdout + r.stderr)

        # Kode weton program diterusake apa anane.
        (p / "utama.jowo").write_text('nulis "sadurunge metu"\nmetu(7)\n')
        r = mlaku(p, "lakokake")
        priksa("lakokake nerusake kode weton 7", r.returncode == 7
               and "sadurunge metu" in r.stdout, f"{r.returncode} {r.stdout}{r.stderr}")
        (p / "utama.jowo").write_text('nulis "halo maneh"\n')

        # ---- uji gagal ----
        (p / "uji/ala.jowo").write_text(
            'nulis_galat("sebab-gagal-uji")\nmetu(3)\n')
        (p / "uji/rusak.jowo").write_text("iki n: utuh = \"dudu angka\"\n")
        r = mlaku(p, "uji")
        priksa("uji metu dudu 0 + ora bisa dikompile kadeteksi, liyane tetep jalan",
               r.returncode == 1 and "GAGAL  uji/ala.jowo" in r.stdout
               and "sebab-gagal-uji" in r.stdout and "GAGAL  uji/rusak.jowo" in r.stdout
               and "lulus  uji/tuladha.jowo" in r.stdout
               and "uji: 2 lulus, 2 gagal (saka 4)" in r.stdout, r.stdout + r.stderr)
        (p / "uji/ala.jowo").unlink(); (p / "uji/rusak.jowo").unlink()
        r = mlaku(p, "uji", "siji-wae")
        priksa("uji nganggo argumen ditolak", r.returncode != 0 and "carane:" in r.stderr,
               r.stdout + r.stderr)

        # ---- jeneng jahat ----
        for jeneng in ("../jahat", "a/b", "..", ".", "-o", "a b", "", "9halo",
                       "/tmp/jahat-jowo", "halo.jowo", "a" * 65):
            r = mlaku(w, "anyar", jeneng)
            priksa(f"jeneng jahat {jeneng!r} ditolak", r.returncode != 0
                   and "ora oleh" in r.stderr, r.stdout + r.stderr)
        priksa("jeneng jahat ora gawe apa-apa",
               not (w.parent / "jahat").exists() and not Path("/tmp/jahat-jowo").exists()
               and not (w / "a").exists())
        for argumen in (("anyar",), ("anyar", "siji", "loro")):
            r = mlaku(w, *argumen)
            priksa(f"anyar argumen kliru {argumen}", r.returncode != 0 and "carane:" in r.stderr,
                   r.stdout + r.stderr)

        # ---- jowo.proyek rusak / ora ana ----
        kosong = w / "kosong"; kosong.mkdir()
        r = mlaku(kosong, "bangun")
        priksa("bangun tanpa jowo.proyek", r.returncode != 0
               and "ora ana jowo.proyek" in r.stderr and "jowo anyar" in r.stderr,
               r.stdout + r.stderr)
        rusak = [
            ("kunci ora dikenal", "jeneng = halo\nwarna = abang\n", "jowo.proyek:2:"),
            ("kunci ganda", "jeneng = halo\njeneng = liya\n", "kaping pindho"),
            ("baris tanpa =", "jeneng halo\n", "jowo.proyek:1:"),
            ("nilai kosong", "jeneng =\n", "kosong"),
            ("tanpa jeneng", "utama = utama.jowo\n", "ora ana `jeneng"),
            ("jeneng jahat ing berkas", "jeneng = ../jahat\n", "ora oleh"),
            ("utama traversal", "jeneng = halo\nutama = ../njaba.jowo\n", "ing njero proyek"),
            ("utama mutlak", "jeneng = halo\nutama = /tmp/x.jowo\n", "ing njero proyek"),
            ("utama dudu .jowo", "jeneng = halo\nutama = utama.txt\n", "ing njero proyek"),
            ("target dudu triple", "jeneng = halo\ntarget = -C linker=jahat\n", "ora oleh"),
        ]
        for jeneng_uji, isi, tandha in rusak:
            (kosong / "jowo.proyek").write_text(isi)
            r = mlaku(kosong, "bangun")
            priksa(f"proyek rusak: {jeneng_uji}", r.returncode != 0 and tandha in r.stderr
                   and "panik" not in r.stderr.lower(), r.stdout + r.stderr)
        (kosong / "jowo.proyek").write_text("jeneng = halo\n")
        r = mlaku(kosong, "bangun")
        priksa("utama ilang galat rapi", r.returncode != 0
               and "berkas utama 'utama.jowo' ora ana" in r.stderr, r.stdout + r.stderr)
        (kosong / "utama.jowo").write_text('nulis "x"\n')
        r = mlaku(kosong, "uji")
        priksa("uji kosong dudu lulus meneng-meneng", r.returncode != 0
               and "ora ana uji/*.jowo" in r.stderr, r.stdout + r.stderr)

        # Utama ing subwadhah + komentar/baris kosong + target host.
        (kosong / "kode").mkdir()
        (kosong / "kode/wiwit.jowo").write_text('nulis "saka kode/"\n')
        (kosong / "jowo.proyek").write_text(
            f"# komentar\n\njeneng=halo\nutama = kode/wiwit.jowo\ntarget = {host}\n")
        r = mlaku(kosong, "lakokake")
        priksa("utama subwadhah + target host", r.returncode == 0
               and "saka kode/\n" in r.stdout, r.stdout + r.stderr)

        # Target silang ing berkas: lakokake/uji ditolak cetha sadurunge
        # kompile; bangun --target ngalahake berkas.
        (kosong / "jowo.proyek").write_text(
            f"jeneng = halo\nutama = kode/wiwit.jowo\ntarget = {silang}\n")
        (kosong / "uji").mkdir()
        (kosong / "uji/siji.jowo").write_text('nulis "uji"\n')
        for prentah in ("lakokake", "uji"):
            r = mlaku(kosong, prentah)
            priksa(f"{prentah} target silang ditolak", r.returncode != 0
                   and silang in r.stderr and "ora bisa dilakokake ing kene" in r.stderr,
                   r.stdout + r.stderr)
        r = mlaku(kosong, "bangun", "--target", host)
        priksa("bangun --target ngalahake berkas", r.returncode == 0
               and (kosong / "asil/halo").is_file(), r.stdout + r.stderr)
        r = mlaku(kosong, "bangun", "--target")
        priksa("bangun --target tanpa triple", r.returncode != 0 and "sawise '--target'" in r.stderr,
               r.stdout + r.stderr)

        # Proyek jenenge 'uji': asil/uji lan asil/.uji/ ora tabrakan.
        r = mlaku(w, "anyar", "uji")
        r2 = mlaku(w / "uji", "bangun")
        r3 = mlaku(w / "uji", "uji")
        priksa("proyek jenenge uji ora tabrakan",
               r.returncode == r2.returncode == r3.returncode == 0
               and (w / "uji/asil/uji").is_file() and (w / "uji/asil/.uji").is_dir(),
               r.stdout + r.stderr + r2.stdout + r2.stderr + r3.stdout + r3.stderr)

        # ---- prentah lawas; berkas tanpa -o saiki langsung ----
        lawas = w / "lawas"; lawas.mkdir()
        (lawas / "halo.jowo").write_text('nulis "halo lawas"\n')
        (lawas / "uji.jowo").write_text('nulis "berkas jenenge uji"\n')
        r = mlaku(lawas, "halo.jowo")
        priksa("jowo berkas.jowo nglakokake langsung, ora ninggalake binari",
               r.returncode == 0 and r.stdout == "halo lawas\n"
               and not (lawas / "halo").exists(), r.stdout + r.stderr)
        r = mlaku(lawas, "halo.jowo", "-o", "sapaan")
        priksa("lawas: -o", r.returncode == 0 and (lawas / "sapaan").is_file()
               and "-> binari 'sapaan'" in r.stdout, r.stdout + r.stderr)
        r = mlaku(lawas, "run", "halo.jowo")
        priksa("lawas: run", r.returncode == 0 and "halo lawas\n" in r.stdout,
               r.stdout + r.stderr)
        r = mlaku(lawas, "run", "uji.jowo")
        priksa("lawas: run uji.jowo dudu prentah proyek", r.returncode == 0
               and "berkas jenenge uji\n" in r.stdout, r.stdout + r.stderr)
        r = mlaku(lawas, "--rust", "halo.jowo")
        priksa("lama: --rust galat migrasi", r.returncode != 0
               and "fn main" not in r.stdout
               and "sudah dihapus pada Jowo v0.34.0" in r.stderr,
               r.stdout[:400] + r.stderr)
        r = mlaku(lawas, "--backend=rust", "halo.jowo")
        priksa("lama: --backend=rust galat migrasi", r.returncode != 0
               and "sudah dihapus pada Jowo v0.34.0" in r.stderr,
               r.stdout[:400] + r.stderr)
        # backend = rust/asli di jowo.proyek.
        migrasi = w / "migrasi"; migrasi.mkdir()
        (migrasi / "utama.jowo").write_text('nulis "migrasi proyek"\n')
        (migrasi / "jowo.proyek").write_text(
            "jeneng = migrasi\nutama = utama.jowo\nbackend = rust\n")
        r = mlaku(migrasi, "lakokake")
        priksa("backend = rust proyek galat migrasi",
               r.returncode != 0
               and "sudah dihapus pada Jowo v0.34.0" in r.stderr,
               r.stdout + r.stderr)
        (migrasi / "jowo.proyek").write_text(
            "jeneng = migrasi\nutama = utama.jowo\nbackend = asli\n")
        r = mlaku(migrasi, "lakokake")
        # lakokake proyek memang membangun dulu ke asil/<jeneng>
        # dan mencetak baris bangunnya sebelum keluaran program
        # (sama seperti lakokake lain di suite ini); assert lama
        # yang hanya mengharapkan keluaran program itu basi,
        # bukan bug backend = asli.
        priksa("backend = asli proyek tetap diterima",
               r.returncode == 0
               and r.stdout == "jowo: 'utama.jowo' -> binari "
                               "'asil/migrasi'\nmigrasi proyek\n"
               and (migrasi / "asil/migrasi").is_file(),
               r.stdout + r.stderr)
        r = mlaku(lawas, "--target", host, "halo.jowo", "-o", "halo-target")
        priksa("lawas: --target", r.returncode == 0 and (lawas / "halo-target").is_file(),
               r.stdout + r.stderr)
        r = mlaku(lawas, "--version")
        priksa("lawas: --version", r.returncode == 0 and r.stdout.startswith("jowo "),
               r.stdout + r.stderr)
        r = mlaku(lawas, "--help")
        priksa("bantuan nyebut prentah lawas + proyek", r.returncode == 0
               and "jowo run <layang.jowo>" in r.stdout
               and "jowo anyar <jeneng>" in r.stdout and "jowo uji" in r.stdout,
               r.stdout + r.stderr)
        (lawas / "salah.jowo").write_text("iki n: utuh = \"dudu angka\"\n")
        r = mlaku(lawas, "salah.jowo")
        priksa("lawas: galat jinising tetep galat jowo", r.returncode != 0
               and "salah.jowo:1:" in r.stderr, r.stdout + r.stderr)
        r = mlaku(lawas, "ora-ana.jowo")
        priksa("lawas: berkas ilang", r.returncode != 0 and r.stderr.startswith("jowo: "),
               r.stdout + r.stderr)

    print(f"\nproyek: {'KABEH LULUS' if not GAGAL else str(len(GAGAL)) + ' GAGAL: ' + ', '.join(GAGAL)}")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
