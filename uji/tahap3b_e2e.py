#!/usr/bin/env python3
"""E2E Tahap 3B Jowo v0.7.0: sistem/proses/media backend asli.

Program yang sama dikompile dan dijalankan backend asli dua kali,
lalu stdout/stderr/kode keluar dibandingkan persis (determinisme).
Kompile memakai PATH berisi jebakan rustc/cargo/cc/gcc/clang/as/ld. Fixture media
kecil dibuat deterministik dengan ffmpeg setempat bila tersedia;
tanpa ffmpeg kasus media sungguhan dilewati dengan sebab, sedangkan
jalur tanpa ffmpeg tetap diuji. Contoh diuji juga di PE/Wine dan
aarch64/qemu bila alatnya ada. Di Wine, pemanggilan media diuji dengan
ffmpeg.bat/ffprobe.bat pengganti yang jelas bukan ffmpeg sungguhan.

Jalankan: python3 uji/tahap3b_e2e.py [jalur-jowo]
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
GAGAL, LEWATI, CACAH = [], [], 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {str(katerangan)[:3000]}"))
    if not kahanan:
        GAGAL.append(jeneng)


def lewati(jeneng, sebab):
    LEWATI.append(jeneng)
    print(f"LEWATI {jeneng}: {sebab}")


def lakokake(prentah, cwd, env, wektu=180):
    return subprocess.run([str(p) for p in prentah], cwd=cwd, env=env,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=wektu)


PEMBANTU = '''#!/usr/bin/env python3
import os
import sys
import time

mode = sys.argv[1] if len(sys.argv) > 1 else ""
if mode == "argumen":
    for arg in sys.argv[2:]:
        print("ARG:" + arg)
    print("STDIN:" + sys.stdin.read())
    print("CWD:" + ("sub" if os.path.basename(os.getcwd()) == "sub" else "oyod"))
    print("GALAT", file=sys.stderr)
elif mode == "metu":
    print("weton")
    print("galat", file=sys.stderr)
    raise SystemExit(int(sys.argv[2]))
elif mode == "sinyal":
    os.kill(os.getpid(), 9)
elif mode == "turu":
    time.sleep(float(sys.argv[2]))
    print("rampung turu")
elif mode == "putu":
    if os.fork() == 0:
        time.sleep(2)
        open("putu-urip.txt", "w").write("urip")
        os._exit(0)
    time.sleep(10)
elif mode == "akeh":
    sys.stdout.write("x" * 5000)
    sys.stderr.write("y" * 3000)
elif mode == "mentah":
    sys.stdout.buffer.write(b"\\xff\\xfeabc" + "é".encode() * 5000)
    sys.stdout.buffer.flush()
elif mode == "salin":
    data = sys.stdin.buffer.read()
    sys.stdout.buffer.write(data)
    sys.stdout.buffer.flush()
'''


def gawe_fixture(d, ffmpeg):
    (d / "pembantu.py").write_text(PEMBANTU, encoding="utf-8")
    (d / "pembantu.py").chmod(0o755)
    (d / "sub").mkdir(exist_ok=True)
    (d / "isi").mkdir(exist_ok=True)
    for jeneng in ("b.txt", "A.txt", "a.txt"):
        (d / "isi" / jeneng).write_text(jeneng, encoding="utf-8")
    (d / "isi" / "Z-wadhah").mkdir(exist_ok=True)
    (d / "isi" / "a-wadhah").mkdir(exist_ok=True)
    os.symlink("a-wadhah", d / "isi" / "tautan-wadhah")
    os.symlink("b.txt", d / "isi" / "tautan-berkas")
    os.symlink("ora-ana", d / "isi" / "tautan-rusak")
    (d / "asli.txt").write_text("asli", encoding="utf-8")
    os.symlink("asli.txt", d / "tautan.txt")
    if ffmpeg:
        prentah = [
            [ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
             "-f", "lavfi", "-i", "color=c=red:s=16x12:d=0.04:r=25",
             "-frames:v", "1", str(d / "gambar.png")],
            [ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
             "-f", "lavfi", "-i", "sine=frequency=440:duration=0.25",
             str(d / "swara.wav")],
            [ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
             "-f", "lavfi", "-i", "color=c=blue:s=16x12:d=0.2:r=10",
             "-f", "lavfi", "-i", "sine=frequency=330:duration=0.2",
             "-shortest", "-c:v", "mpeg4", "-c:a", "aac",
             str(d / "tontonan.mp4")],
        ]
        for p in prentah:
            r = subprocess.run(p, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if r.returncode != 0:
                raise RuntimeError(r.stderr.decode("utf-8", "replace"))


KASUS = {
    "proses-dhasar": r'''
nganggo sistem
nganggo proses

iki argumen: dhaptar<tulisan> = ["argumen", "spasi siji", "é😀", "", "; rm -rf /", "$(echo injeksi)", "petik\"siji"]
nulis sistem.lakokake("./pembantu.py", argumen, "isian stdin", "", 5, 4096)
nulis sistem.weton_pungkasan()
nulis sistem.galat_pungkasan(), sistem.kapotong_pungkasan()
nulis proses.lakokake("./pembantu.py", ["argumen"], "", "sub", 5, 1024)
nulis proses.weton_pungkasan()
nulis sistem.lakokake("pembantu.py", ["metu", "7"], "", "", 5, 1024)
nulis sistem.weton_pungkasan(), sistem.galat_pungkasan()
nulis sistem.lakokake("program-ora-ana-tahap3b", [], "", "", 5, 1024)
nulis sistem.galat_pungkasan()
nulis sistem.lakokake("./ora-ana", [], "", "", 5, 1024)
nulis sistem.galat_pungkasan()
nulis sistem.lakokake("./pembantu.py", ["metu", "3"], "", "wadhah-ora-ana", 5, 1024)
nulis sistem.galat_pungkasan()
nulis sistem.lakokake("./pembantu.py", [], "", "", 0, 1024)
nulis sistem.galat_pungkasan()
nulis sistem.lakokake("./pembantu.py", [], "", "", 3601, 1024)
nulis sistem.galat_pungkasan()
nulis sistem.lakokake("./pembantu.py", [], "", "", 5, 1023)
nulis sistem.galat_pungkasan()
nulis sistem.lakokake("./pembantu.py", [], "", "", 5, 16777217)
nulis sistem.galat_pungkasan()
nulis sistem.lakokake("./pembantu.py", ["sinyal"], "", "", 5, 1024)
nulis sistem.weton_pungkasan(), sistem.galat_pungkasan()
''',
    "proses-bates-wektu": r'''
nganggo sistem

nulis sistem.lakokake("./pembantu.py", ["akeh"], "", "", 5, 1024)
nulis dawa(sistem.weton_pungkasan()), dawa(sistem.galat_pungkasan()), sistem.kapotong_pungkasan()
nulis sistem.lakokake("./pembantu.py", ["mentah"], "", "", 5, 1024)
nulis dawa(sistem.weton_pungkasan()), sistem.kapotong_pungkasan()
nulis sistem.lakokake("./pembantu.py", ["turu", "3"], "", "", 1, 1024)
nulis sistem.weton_pungkasan() == "", sistem.galat_pungkasan() == "", sistem.kapotong_pungkasan()
nulis sistem.lakokake("./pembantu.py", ["putu"], "", "", 1, 1024)
turu(2.5)
nulis berkas_ana("putu-urip.txt")
''',
    "proses-latar": r'''
nganggo sistem

fungsi ngenteni(id: utuh) -> utuh:
    iki kahanan = sistem.priksa_latar(id)
    nalika kahanan == -3:
        turu(0.01)
        kahanan = sistem.priksa_latar(id)
    mbalekake kahanan

iki id = sistem.lakokake_latar("./pembantu.py", ["argumen", "latar spasi"], "stdin latar", "", 5, 4096)
nulis id > 0, sistem.galat_pungkasan()
nulis ngenteni(id)
nulis sistem.weton_latar(id)
nulis sistem.galat_latar(id), sistem.kapotong_latar(id)
nulis sistem.pateni_latar(id), sistem.busak_latar(id), sistem.priksa_latar(id)
nulis sistem.weton_latar(id) == "", sistem.galat_latar(id) == "", sistem.kapotong_latar(id)

iki id_turu = sistem.lakokake_latar("./pembantu.py", ["turu", "3"], "", "", 5, 1024)
nulis sistem.busak_latar(id_turu), sistem.pateni_latar(id_turu), sistem.priksa_latar(id_turu)
nulis sistem.busak_latar(id_turu)

iki id_wates = sistem.lakokake_latar("./pembantu.py", ["turu", "3"], "", "", 1, 1024)
turu(1.2)
nulis sistem.priksa_latar(id_wates), sistem.weton_latar(id_wates) == ""
nulis sistem.busak_latar(id_wates)

iki id_ilang = sistem.lakokake_latar("program-ora-ana-tahap3b", [], "", "", 5, 1024)
nulis id_ilang, sistem.galat_pungkasan()
nulis sistem.lakokake_latar("./pembantu.py", [], "", "", 0, 1024), sistem.galat_pungkasan()

iki id_akeh = sistem.lakokake_latar("./pembantu.py", ["akeh"], "", "", 5, 1024)
nulis ngenteni(id_akeh), dawa(sistem.weton_latar(id_akeh)), dawa(sistem.galat_latar(id_akeh)), sistem.kapotong_latar(id_akeh)
nulis sistem.busak_latar(id_akeh)

iki ids: dhaptar<utuh> = []
kanggo i ing 0 nganti 15:
    tambah(ids, sistem.lakokake_latar("./pembantu.py", ["turu", "3"], "", "", 5, 1024))
nulis dawa(ids), ids[0] > 0, ids[15] > ids[0]
nulis sistem.lakokake_latar("./pembantu.py", ["turu", "3"], "", "", 5, 1024), sistem.galat_pungkasan()
kanggo i ing 0 nganti 15:
    iki paten = sistem.pateni_latar(ids[i])
    iki busak = sistem.busak_latar(ids[i])
nulis sistem.priksa_latar(ids[0])
''',
    "dalan-lingkungan-isi": r'''
nganggo sistem
nganggo proses

nulis sistem.dalan_mutlak("a/./b/../c//d")
nulis sistem.dalan_mutlak("./a")
nulis sistem.dalan_mutlak("../a")
nulis sistem.dalan_mutlak("")
nulis sistem.dalan_mutlak("/")
nulis sistem.dalan_mutlak("/a/../../b")
nulis sistem.dalan_padha("a/b/../c", "a/c")
nulis sistem.dalan_padha("A", "a")
nulis sistem.dalan_padha("", "")
nulis sistem.dalan_kanonik("tautan.txt")
nulis sistem.dalan_kanonik("asli.txt")
nulis sistem.dalan_kanonik("ora-ana.txt") == ""
nulis sistem.dalan_kanonik("") == ""
nulis sistem.bisa_dilakokake("./pembantu.py"), sistem.bisa_dilakokake("asli.txt")
nulis sistem.bisa_dilakokake("isi"), sistem.bisa_dilakokake("")
nulis sistem.golek_program("sh") != "", sistem.golek_program("./pembantu.py")
nulis sistem.golek_program("pembantu.py") != ""
nulis sistem.golek_program("program-ora-ana-tahap3b") == ""
nulis sistem.golek_program("./asli.txt") == "", sistem.golek_program("") == ""
nulis sistem.isi_wadhah("isi")
nulis sistem.isi_wadhah("ora-ana"), sistem.isi_wadhah("asli.txt"), sistem.isi_wadhah("")
nulis sistem.wadhah_saiki() != "", sistem.wadhah_binari() != ""
nulis sistem.ing_windows(), proses.ing_windows()

nulis sistem.sakubeng_utuh_aman("JOWO_UJI_UTUH", 7, 1, 10)
nulis sistem.sakubeng_utuh_aman("JOWO_UJI_UTUH_BAKU", 7, 1, 10)
nulis sistem.sakubeng_utuh_aman("JOWO_UJI_UTUH_PLUS", 7, 1, 10)
nulis sistem.sakubeng_utuh_aman("JOWO_UJI_UTUH_NOL", 7, 1, 10)
nulis sistem.sakubeng_utuh_aman("JOWO_UJI_UTUH_NEGATIF", 7, -10, 10)
nulis sistem.sakubeng_utuh_aman("JOWO_UJI_UTUH_JABA", 7, 1, 10)
nulis sistem.sakubeng_utuh_aman("1ORA_SAH", 7, 1, 10)
nulis sistem.sakubeng_utuh_aman("JOWO_UJI_UTUH", 7, 10, 1)
nulis sistem.sakubeng_tulisan_aman("JOWO_UJI_TULISAN", "baku")
nulis sistem.sakubeng_tulisan_aman("JOWO_UJI_TULISAN_BAKU", "baku")
nulis sistem.sakubeng_tulisan_aman("JOWO_UJI_TULISAN_KOSONG", "baku")
nulis sistem.sakubeng_tulisan_aman("JOWO_UJI_TULISAN_KONTROL", "baku")
nulis sistem.sakubeng_tulisan_aman("ora-sah", "baku")
nulis sistem.sakubeng_bolean_aman("JOWO_UJI_BENER", salah)
nulis sistem.sakubeng_bolean_aman("JOWO_UJI_BENER_BAKU", bener)
nulis sistem.sakubeng_bolean_aman("JOWO_UJI_BENER_RUSAK", bener)
nulis sistem.sakubeng_bolean_aman("", bener)
''',
    "media": r'''
nganggo media
nganggo gambar_swara

nulis media.kasedhiya(), gambar_swara.kasedhiya()
nulis media.rupane("gambar.png"), media.jembar("gambar.png"), media.dhuwur("gambar.png")
nulis media.suwene("gambar.png")
nulis media.rupane("swara.wav"), media.jembar("swara.wav"), media.suwene("swara.wav")
nulis media.rupane("tontonan.mp4"), media.jembar("tontonan.mp4"), media.dhuwur("tontonan.mp4"), media.suwene("tontonan.mp4")
nulis ngandhut(media.katrangan("gambar.png"), "png")
nulis ngandhut(gambar_swara.info("swara.wav"), "pcm")
nulis media.rupane("ora-ana.png") == "", media.jembar("ora-ana.png"), media.suwene("ora-ana.png")
nulis media.owahi_ukuran("gambar.png", "metu/cilik.png", 8, 6) == ""
nulis media.jembar("metu/cilik.png"), media.dhuwur("metu/cilik.png"), media.rupane("metu/cilik.png")
nulis media.potong_gambar("gambar.png", "metu/potong.png", 2, 3, 5, 4) == ""
nulis media.jembar("metu/potong.png"), media.dhuwur("metu/potong.png")
nulis media.ireng_putih("gambar.png", "metu/ireng.png") == "", media.rupane("metu/ireng.png")
nulis media.puter_gambar("gambar.png", "metu/puter.png", 90) == ""
nulis media.jembar("metu/puter.png"), media.dhuwur("metu/puter.png")
nulis media.owahi_wujud("gambar.png", "metu/gambar.jpg") == "", media.rupane("metu/gambar.jpg")
nulis media.gambar_cilik("tontonan.mp4", "metu/cilik-video.png", 8, 6) == ""
nulis media.jembar("metu/cilik-video.png"), media.dhuwur("metu/cilik-video.png")
nulis media.potong_swara("swara.wav", "metu/swara-potong.wav", 0.05, 0.1) == ""
nulis media.rupane("metu/swara-potong.wav"), media.suwene("metu/swara-potong.wav") > 0.0
nulis media.potong_tontonan("tontonan.mp4", "metu/tontonan-potong.mp4", 0.0, 0.1) == ""
nulis media.rupane("metu/tontonan-potong.mp4")
nulis media.jupuk_swara("tontonan.mp4", "metu/swara-saka-video.wav") == ""
nulis media.rupane("metu/swara-saka-video.wav")
nulis media.owahi_ukuran("gambar.png", "gambar.png", 8, 6)
nulis media.owahi_ukuran("gambar.png", "tautan-gambar.png", 8, 6)
nulis media.owahi_ukuran("gambar.png", "metu/ora-sah.png", 0, 6)
nulis media.owahi_ukuran("gambar.png", "metu/ora-sah.png", 16385, 6)
nulis media.potong_gambar("gambar.png", "metu/ora-sah.png", 14, 0, 5, 4)
nulis media.puter_gambar("gambar.png", "metu/ora-sah.png", 45)
nulis media.potong_swara("swara.wav", "metu/ora-sah.wav", 9.0, 0.1)
nulis media.potong_swara("swara.wav", "metu/ora-sah.wav", 0.0, 0.0)
nulis berkas_ana("metu/ora-sah.png"), berkas_ana("metu/ora-sah.wav")
''',
    "media-ora-ana-ffmpeg": r'''
nganggo media

nulis media.kasedhiya()
nulis media.katrangan("gambar.png") == "", media.rupane("gambar.png") == ""
nulis media.jembar("gambar.png"), media.dhuwur("gambar.png"), media.suwene("gambar.png")
nulis media.owahi_ukuran("gambar.png", "metu.png", 8, 6)
nulis berkas_ana("metu.png")
''',
}


def main():
    if not JOWO.is_file():
        print(f"jowo ora ana: {JOWO}")
        return 2
    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    with tempfile.TemporaryDirectory(prefix="jowo-tahap3b-") as td:
        w = Path(td)
        jebakan = w / "jebakan"
        jebakan.mkdir()
        cathetan = w / "jebakan.log"
        for jeneng in ("rustc", "cargo", "cc", "gcc", "clang", "as", "ld"):
            skrip = jebakan / jeneng
            skrip.write_text(f"#!/bin/sh\necho {jeneng} >> {cathetan}\nexit 99\n")
            skrip.chmod(0o755)
        env = dict(os.environ)
        env.update({
            "JOWO_PUSTAKA": str(OYOD / "pustaka"),
            "PATH": os.pathsep.join([str(w), "/usr/bin", "/bin"]),
            "JOWO_UJI_UTUH": " 8 ",
            "JOWO_UJI_UTUH_PLUS": "+5",
            "JOWO_UJI_UTUH_NOL": "007",
            "JOWO_UJI_UTUH_NEGATIF": "-0",
            "JOWO_UJI_UTUH_JABA": "11",
            "JOWO_UJI_TULISAN": " nilai aman ",
            "JOWO_UJI_TULISAN_KOSONG": "   ",
            "JOWO_UJI_TULISAN_KONTROL": "a\x01b",
            "JOWO_UJI_BENER": " YA ",
            "JOWO_UJI_BENER_RUSAK": "iya",
        })
        env.pop("JOWO_UJI_UTUH_BAKU", None)
        env.pop("JOWO_UJI_TULISAN_BAKU", None)
        env.pop("JOWO_UJI_BENER_BAKU", None)
        env_asli = dict(env, PATH=str(jebakan))

        for jeneng, isi in KASUS.items():
            if jeneng == "media" and not (ffmpeg and ffprobe):
                lewati("diferensial media ffmpeg sungguhan", "ffmpeg/ffprobe ora ana")
                continue
            asil = {}
            for jalan in ("siji", "loro"):
                d = w / jeneng / jalan
                d.mkdir(parents=True)
                gawe_fixture(d, ffmpeg if jeneng.startswith("media") else None)
                if jeneng == "media":
                    os.symlink("gambar.png", d / "tautan-gambar.png")
                sumber = d / "utama.jowo"
                sumber.write_text(isi, encoding="utf-8")
                env_jalan = dict(env)
                # Entri PATH kosong ing ngarep tegese folder saiki,
                # kanggo mbuktekake golek_program/lakokake jeneng wuda.
                env_jalan["PATH"] = os.pathsep + env_jalan["PATH"]
                if jeneng == "media-ora-ana-ffmpeg":
                    kosong = d / "path-kosong"
                    kosong.mkdir()
                    env_jalan["PATH"] = str(kosong)
                binari = d / "app"
                r = lakokake([JOWO, "--backend=asli", "-o", binari, sumber],
                             d, env_asli)
                if r.returncode != 0:
                    asil[jalan] = (r.returncode, r.stdout, r.stderr)
                else:
                    r2 = lakokake([binari], d, env_jalan)
                    asil[jalan] = (r2.returncode, r2.stdout, r2.stderr)
                berkas = {}
                for f in sorted(d.rglob("*")):
                    if f.is_file() and f.name not in (
                            "utama.jowo", "app", "pembantu.py", "gambar.png",
                            "swara.wav", "tontonan.mp4") and not f.is_symlink():
                        # Isi binari media ora dibandhingake byte-byte:
                        # metadata encoder bisa beda antar-lakokake.
                        # Program dhewe wis mriksa jinising/ukuran/durasi.
                        berkas[str(f.relative_to(d))] = f.stat().st_size > 0
                asil[jalan] += (berkas,)
            for jalan in asil:
                kode, weton, galat, berkas = asil[jalan]
                weton = weton.replace(b"/siji/", b"/jalan/").replace(b"/loro/", b"/jalan/").replace(b"/siji\n", b"/jalan\n").replace(b"/loro\n", b"/jalan\n")
                galat = galat.replace(b"/siji/", b"/jalan/").replace(b"/loro/", b"/jalan/")
                asil[jalan] = (kode, weton, galat, berkas)
            priksa(f"backend asli {jeneng} deterministik kaping pindho",
                   asil["siji"][0] == 0 and asil["siji"] == asil["loro"],
                   f"siji={asil['siji']!r}\nloro={asil['loro']!r}")
        priksa("backend asli ora ngundang rustc/cc/as/ld",
               not cathetan.exists() or cathetan.read_text() == "",
               cathetan.read_text() if cathetan.exists() else "")

        contoh = OYOD / "uji" / "fixtures" / "contoh-lama" / "tahap3b_sistem_media" / "utama.jowo"
        r = lakokake([JOWO, "hansip", contoh], w, env)
        priksa("hansip contoh tahap3b_sistem_media",
               r.returncode == 0 and b"Hansip: aman" in r.stdout,
               r.stdout + r.stderr)
        d = w / "contoh"
        d.mkdir()
        binari = d / "tahap3b"
        r_kompile = lakokake([JOWO, "--backend=asli", "-o", binari, contoh],
                             d, env_asli)
        r_asli = lakokake([binari], d, env) if r_kompile.returncode == 0 else r_kompile
        priksa("contoh tahap3b jalan backend asli",
               r_asli.returncode == 0 and b"HASIL: LULUS" in r_asli.stdout,
               f"asli={r_asli.stdout!r} {r_asli.stderr!r}")

        wine = shutil.which("wine")
        if not wine:
            lewati("contoh tahap3b PE/Wine", "wine ora ana")
            lewati("media PE pengganti ffmpeg.exe", "wine ora ana")
        else:
            prefix = Path(os.environ.get(
                "JOWO_PE_WINEPREFIX",
                Path.home() / ".cache" / "jowo-pe-uji" / "wineprefix"))
            env_wine = dict(env, WINEPREFIX=str(prefix), WINEDEBUG="-all")
            exe = d / "tahap3b.exe"
            r = lakokake([JOWO, "--backend=asli", "--target",
                          "x86_64-pc-windows-gnu", "-o", exe, contoh], d, env_asli)
            r2 = lakokake([wine, exe], d, env_wine) if r.returncode == 0 else r
            priksa("contoh tahap3b PE ing Wine",
                   r.returncode == 0 and r2.returncode == 0
                   and b"ing Windows: true" in r2.stdout
                   and b"HASIL: LULUS" in r2.stdout,
                   f"kompile={r.stdout!r} {r.stderr!r}\nwine={r2.stdout!r} {r2.stderr!r}")

            # Pengganti aman: ffmpeg.exe/ffprobe.exe cilik saka
            # sumber Jowo dhewe. Mung mbuktekake logika pemanggilan
            # media PE (argumen kapisah, berkas sementara, rename),
            # dudu ffmpeg Windows sungguhan. .bat ora bisa dienggo:
            # golek_program pancen ora tau nebak .bat/.cmd.
            dm = w / "media-pe-pengganti"
            dm.mkdir()
            (dm / "gambar.png").write_bytes(b"png-palsu")
            (dm / "ffmpeg.jowo").write_text(
                'iki cacah = cacah_argumen()\n'
                'yen cacah > 0 lan argumen(0) == "-version":\n'
                '    nulis "ffmpeg-pengganti"\n'
                'liyane:\n'
                '    iki asil = nulis_berkas(argumen(cacah - 1), "asil-pengganti")\n',
                encoding="utf-8")
            (dm / "ffprobe.jowo").write_text(
                'iki cacah = cacah_argumen()\n'
                'yen cacah > 0 lan argumen(0) == "-version":\n'
                '    nulis "ffprobe-pengganti"\n'
                'liyane:\n'
                '    nulis "[STREAM]"\n'
                '    nulis "codec_type=video"\n'
                '    nulis "codec_name=png"\n'
                '    nulis "width=16"\n'
                '    nulis "height=12"\n'
                '    nulis "nb_frames=1"\n'
                '    nulis "[/STREAM]"\n'
                '    nulis "[FORMAT]"\n'
                '    nulis "format_name=image2"\n'
                '    nulis "[/FORMAT]"\n',
                encoding="utf-8")
            sumber = dm / "utama.jowo"
            sumber.write_text(
                'nganggo media\n'
                'nulis media.kasedhiya()\n'
                'nulis media.rupane("gambar.png"), media.jembar("gambar.png"), media.dhuwur("gambar.png")\n'
                'nulis media.owahi_ukuran("gambar.png", "metu/cilik.png", 8, 6) == ""\n'
                'nulis berkas_ana("metu/cilik.png")\n', encoding="utf-8")
            r_kompile_kabeh = []
            for jeneng_exe in ("ffmpeg", "ffprobe", "media"):
                sumber_exe = dm / (jeneng_exe + ".jowo") if jeneng_exe != "media" else sumber
                r_kompile_kabeh.append(lakokake(
                    [JOWO, "--backend=asli", "--target", "x86_64-pc-windows-gnu",
                     "-o", dm / (jeneng_exe + ".exe"), sumber_exe], dm, env_asli))
            dalan_wine = "Z:" + str(dm).replace("/", "\\")
            prentah_wine = f'set PATH={dalan_wine};%PATH% && media.exe'
            r2 = lakokake([wine, "cmd", "/c", prentah_wine], dm, env_wine)
            priksa("media PE logika pemanggilan nganggo pengganti .exe",
                   all(r.returncode == 0 for r in r_kompile_kabeh)
                   and r2.returncode == 0
                   and b"gambar 16 12" in r2.stdout
                   and r2.stdout.count(b"true") >= 3,
                   f"kompile={[r.stderr for r in r_kompile_kabeh]!r}\nwine={r2.stdout!r} {r2.stderr!r}")

        qemu = shutil.which("qemu-aarch64") or shutil.which("qemu-aarch64-static")
        if not qemu:
            lewati("contoh tahap3b aarch64/qemu", "qemu-aarch64 ora ana")
        else:
            binari64 = d / "tahap3b-aarch64"
            r = lakokake([JOWO, "--backend=asli", "--target",
                          "aarch64-unknown-linux-gnu", "-o", binari64, contoh],
                         d, env_asli)
            r2 = lakokake([qemu, binari64], d, env) if r.returncode == 0 else r
            priksa("contoh tahap3b aarch64 ing qemu",
                   r.returncode == 0 and r2.returncode == 0
                   and b"ing Windows: false" in r2.stdout
                   and b"dalan padha: true" in r2.stdout
                   and b"HASIL: LULUS" in r2.stdout,
                   f"kompile={r.stdout!r} {r.stderr!r}\nqemu={r2.stdout!r} {r2.stderr!r}")

        for ilang in ("sistem/asli.jowo", "media/asli.jowo"):
            salinan = w / ("pustaka-ilang-" + ilang.replace("/", "-"))
            shutil.copytree(OYOD / "pustaka", salinan)
            (salinan / ilang).unlink()
            sumber = w / ("ilang-" + ilang.replace("/", "-")) / "utama.jowo"
            sumber.parent.mkdir()
            sumber.write_text('nganggo media\nnulis media.kasedhiya()\n',
                              encoding="utf-8")
            r = lakokake([JOWO, "--backend=asli", "-o", sumber.parent / "app",
                          sumber], sumber.parent,
                         dict(env_asli, JOWO_PUSTAKA=str(salinan)))
            weton = (r.stdout + r.stderr).decode("utf-8", "replace")
            priksa(f"{ilang} ilang gagal cetha nyebut dalan",
                   r.returncode != 0 and ilang in weton, weton)

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus, {len(GAGAL)} gagal, "
          f"{len(LEWATI)} dilewati"
          + (f"; gagal: {GAGAL}" if GAGAL else "")
          + (f"; dilewati: {LEWATI}" if LEWATI else ""))
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
