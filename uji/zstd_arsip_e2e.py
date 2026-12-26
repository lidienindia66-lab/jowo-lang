#!/usr/bin/env python3
"""Regresi modul zstd dan aplikasi contoh-arsip.

Memeriksa: Hansip program yang memakai zstd lolos, kompile
amd64 berhasil, kasedhiya/versi, roundtrip kompres-bukak
(kosong, unicode, tingkat 0/1/19/negatif), penolakan hasil
yang melebihi wates (anti bom, termasuk rangka tanpa ukuran
isi yang dicatat), data rusak ditolak jelas, tingkat dan
wates yang tidak sah ditolak, masukan melebihi 64 MiB
ditolak, interoperabilitas rangka dengan pustaka Zstandard
sistem lewat ctypes (rangka dari luar dibuka Jowo, rangka
Jowo dibuka di luar, rangka gabungan, dan rangka skippable),
kompile aarch64, dan kompile Windows. Bagian arsip
mengompile contoh-arsip/inti.jowo dengan modul asli (tanpa
JOWO_DALAN), menjalankan --uji-diri, alur CLI gawe/daftar/
bukak polos dan bersandi (termasuk sandi salah ditolak),
serta kompile Windows dan aarch64 contoh arsip.

Bila pustaka Zstandard tidak ada di mesin uji, bagian
roundtrip dilewati berlabel dan yang diperiksa hanya galatnya
yang jelas.
"""
import base64
import ctypes
import ctypes.util
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

OYOD = pathlib.Path(__file__).resolve().parent.parent
JOWO = os.environ.get("JOWO_BIN", "jowo")

PROGRAM = """
nganggo zstd

nulis "kasedhiya=" + dadi_tulisan(zstd.kasedhiya())
nulis "versi=" + zstd.versi()
nulis "galat-awal=" + zstd.galat()

fungsi priksa_roundtrip(jeneng: tulisan, asli: &tulisan, tingkat: utuh):
    cocogake zstd.kompres(asli, tingkat):
        Kasil(ringkes):
            cocogake zstd.bukak(&ringkes, 16777216):
                Kasil(bali):
                    nulis jeneng + "=" + dadi_tulisan(bali == *asli)
                Kliru(sebab):
                    nulis jeneng + "=bukak-gagal:" + sebab
        Kliru(sebab):
            nulis jeneng + "=kompres-gagal:" + sebab

iki gedhe = ""
kanggo i ing 0 nganti 1999:
    gedhe = gedhe + "halo Jowo, iki tulisan sing diulang supaya ringkes. "
priksa_roundtrip("roundtrip-gedhe", &gedhe, 3)
priksa_roundtrip("roundtrip-kosong", &"", 3)
priksa_roundtrip("roundtrip-siji", &"a", 3)
priksa_roundtrip("roundtrip-unicode", &"sugeng rawuh — aksara élan, emoji 😀, lan aksara Jawa ꦲꦤꦕꦫꦏ", 3)
priksa_roundtrip("roundtrip-tingkat-0", &gedhe, 0)
priksa_roundtrip("roundtrip-tingkat-1", &gedhe, 1)
priksa_roundtrip("roundtrip-tingkat-19", &gedhe, 19)
priksa_roundtrip("roundtrip-tingkat-negatif", &gedhe, -5)

cocogake zstd.kompres(&gedhe, 3):
    Kasil(ringkes):
        nulis "ringkes=" + ringkes
        cocogake zstd.bukak(&ringkes, 1000):
            Kasil(bali):
                nulis "bom=lolos:" + dadi_tulisan(dawa(bali))
            Kliru(sebab):
                nulis "bom=ditolak:" + sebab
        iki pedhot = potong_tulisan(ringkes, 0, dawa(ringkes) / 2)
        cocogake zstd.bukak(&pedhot, 16777216):
            Kasil(bali):
                nulis "pedhot=lolos:" + dadi_tulisan(dawa(bali))
            Kliru(sebab):
                nulis "pedhot=ditolak:" + sebab
        iki padding = ringkes + "="
        cocogake zstd.bukak(&padding, 16777216):
            Kasil(bali):
                nulis "padding=" + dadi_tulisan(bali == gedhe)
            Kliru(sebab):
                nulis "padding=ditolak:" + sebab
    Kliru(sebab):
        nulis "ringkes=kompres-gagal:" + sebab

cocogake zstd.bukak(&"aGVsbG8", 1000):
    Kasil(bali):
        nulis "dudu-rangka=lolos:" + bali
    Kliru(sebab):
        nulis "dudu-rangka=ditolak:" + sebab
cocogake zstd.bukak(&"dudu base64!", 1000):
    Kasil(bali):
        nulis "dudu-base64=lolos:" + bali
    Kliru(sebab):
        nulis "dudu-base64=ditolak:" + sebab
cocogake zstd.bukak(&"", 1000):
    Kasil(bali):
        nulis "kosong=lolos:" + dadi_tulisan(dawa(bali))
    Kliru(sebab):
        nulis "kosong=ditolak:" + sebab
cocogake zstd.kompres(&"halo", 999):
    Kasil(ringkes):
        nulis "tingkat-ora-sah=lolos"
    Kliru(sebab):
        nulis "tingkat-ora-sah=ditolak:" + sebab
cocogake zstd.bukak(&"KLUv_WCQ", -1):
    Kasil(bali):
        nulis "wates-negatif=lolos"
    Kliru(sebab):
        nulis "wates-negatif=ditolak:" + sebab

iki kegedhen = "a"
kanggo i ing 0 nganti 25:
    kegedhen = kegedhen + kegedhen
kegedhen = kegedhen + "a"
cocogake zstd.kompres(&kegedhen, 3):
    Kasil(ringkes):
        nulis "kegedhen=lolos:" + dadi_tulisan(dawa(ringkes))
    Kliru(sebab):
        nulis "kegedhen=ditolak:" + sebab
nulis "rampung=bener"
"""


def jalan(*argumen, lingkungan=None):
    env = dict(os.environ)
    env["JOWO_PUSTAKA"] = str(OYOD / "pustaka")
    # Modul zstd terdaftar di kompiler sejak v0.48.0, jadi
    # nganggo zstd ditemukan tanpa JOWO_DALAN.
    env.pop("JOWO_DALAN", None)
    env["JOWO_TANPA_CACHE"] = "1"
    if lingkungan:
        env.update(lingkungan)
    return subprocess.run(
        [JOWO, *argumen], capture_output=True, text=True, env=env, timeout=300
    )


def b64url(bita):
    return base64.urlsafe_b64encode(bita).decode().rstrip("=")


def main():
    lulus = 0
    gagal = []
    lewati = []

    def priksa(jeneng, kahanan, katrangan=""):
        nonlocal lulus
        if kahanan:
            lulus += 1
            print(f"LULUS {jeneng}")
        else:
            gagal.append(jeneng)
            print(f"GAGAL {jeneng} {katrangan}")

    def skip(jeneng, sebab):
        lewati.append(jeneng)
        print(f"LEWATI {jeneng}: {sebab}")

    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        sumber = tmp / "inti.jowo"
        sumber.write_text(PROGRAM, encoding="utf-8")

        asil = jalan("hansip", str(sumber))
        priksa("hansip-zstd", asil.returncode == 0, asil.stderr)

        binari = str(tmp / "inti")
        asil = jalan(str(sumber), "-o", binari)
        priksa("kompile-amd64", asil.returncode == 0, asil.stderr)
        nilai = {}
        if asil.returncode == 0:
            lakokake = subprocess.run(
                [binari], capture_output=True, text=True, timeout=120
            )
            priksa("lakokake", lakokake.returncode == 0, lakokake.stderr)
            for baris in lakokake.stdout.splitlines():
                if "=" in baris:
                    kunci, isi = baris.split("=", 1)
                    nilai[kunci] = isi
            priksa("rampung", nilai.get("rampung") == "bener", lakokake.stdout)

        if nilai.get("kasedhiya") != "true":
            # Pustaka Zstandard tidak ada: galatnya harus jelas,
            # bukan program berhenti tanpa keterangan.
            priksa(
                "ora-kasedhiya-galat-jelas",
                "ora ketemu" in nilai.get("galat-awal", "")
                or "ora ketemu" in nilai.get("roundtrip-gedhe", ""),
                str(nilai),
            )
            priksa("ora-kasedhiya-versi-kosong", nilai.get("versi") == "")
            skip("roundtrip", "pustaka Zstandard tidak ada di mesin uji")
        else:
            priksa(
                "versi-wangun",
                len(nilai.get("versi", "").split(".")) == 3
                and all(b.isdigit() for b in nilai["versi"].split(".")),
                nilai.get("versi", ""),
            )
            for jeneng in [
                "roundtrip-gedhe",
                "roundtrip-kosong",
                "roundtrip-siji",
                "roundtrip-unicode",
                "roundtrip-tingkat-0",
                "roundtrip-tingkat-1",
                "roundtrip-tingkat-19",
                "roundtrip-tingkat-negatif",
                "padding",
            ]:
                priksa(jeneng, nilai.get(jeneng) == "true", nilai.get(jeneng, ""))
            priksa(
                "bom-ditolak",
                nilai.get("bom", "").startswith("ditolak:")
                and "wates" in nilai.get("bom", ""),
                nilai.get("bom", ""),
            )
            for jeneng in [
                "pedhot",
                "dudu-rangka",
                "dudu-base64",
                "kosong",
                "tingkat-ora-sah",
                "wates-negatif",
                "kegedhen",
            ]:
                priksa(
                    jeneng + "-ditolak",
                    nilai.get(jeneng, "").startswith("ditolak:"),
                    nilai.get(jeneng, ""),
                )
            priksa(
                "kegedhen-64mib",
                "64 MiB" in nilai.get("kegedhen", ""),
                nilai.get("kegedhen", ""),
            )

            # Interoperabilitas dengan pustaka Zstandard sistem.
            jeneng_lib = ctypes.util.find_library("zstd")
            if not jeneng_lib:
                skip("interoperabilitas", "libzstd tidak ditemukan lewat ctypes")
            else:
                lib = ctypes.CDLL(jeneng_lib)
                lib.ZSTD_compressBound.restype = ctypes.c_size_t
                lib.ZSTD_compress.restype = ctypes.c_size_t
                lib.ZSTD_decompress.restype = ctypes.c_size_t
                lib.ZSTD_getFrameContentSize.restype = ctypes.c_ulonglong
                lib.ZSTD_isError.restype = ctypes.c_uint

                def kompres_njaba(data, tingkat=3):
                    cap = lib.ZSTD_compressBound(len(data))
                    dst = ctypes.create_string_buffer(cap)
                    n = lib.ZSTD_compress(
                        dst, cap, data, len(data), tingkat
                    )
                    assert not lib.ZSTD_isError(n)
                    return dst.raw[:n]

                def bukak_njaba(rangka, cap):
                    dst = ctypes.create_string_buffer(cap)
                    n = lib.ZSTD_decompress(dst, cap, rangka, len(rangka))
                    assert not lib.ZSTD_isError(n)
                    return dst.raw[:n]

                # Rangka Jowo dibuka di luar.
                ringkes = nilai.get("ringkes", "")
                rangka = base64.urlsafe_b64decode(
                    ringkes + "=" * (-len(ringkes) % 4)
                )
                dikarepake = (
                    "halo Jowo, iki tulisan sing diulang supaya ringkes. "
                    * 2000
                ).encode()
                priksa(
                    "rangka-jowo-dibukak-njaba",
                    bukak_njaba(rangka, len(dikarepake)) == dikarepake,
                )

                # Rangka luar dibuka Jowo: rangka biasa, rangka
                # gabungan, rangka skippable + rangka biasa, dan
                # rangka skippable saja.
                teks = "rangka saka njaba, dibukak modul zstd. " * 300
                rangka_biasa = kompres_njaba(teks.encode())
                rangka_gabung = kompres_njaba(b"bageyan siji. " * 100) + (
                    kompres_njaba(b"bageyan loro. " * 100)
                )
                skippable = (
                    (0x184D2A50).to_bytes(4, "little")
                    + (5).to_bytes(4, "little")
                    + b"liman"
                )
                kasus = [
                    ("njaba-biasa", rangka_biasa, teks, 1048576),
                    (
                        "njaba-gabung",
                        rangka_gabung,
                        "bageyan siji. " * 100 + "bageyan loro. " * 100,
                        1048576,
                    ),
                    ("njaba-skippable", skippable + rangka_biasa, teks, 1048576),
                    ("njaba-skippable-thok", skippable, "", 1048576),
                    ("njaba-bom", rangka_biasa, None, 100),
                ]
                # Rangka tanpa ukuran isi yang dicatat, bila ada
                # alat zstd: kompres dari stdin menghasilkan
                # rangka streaming.
                piranti = shutil.which("zstd")
                if piranti:
                    isi_stream = ("isi streaming tanpa ukuran. " * 2000).encode()
                    asil_cli = subprocess.run(
                        [piranti, "-q", "-c"],
                        input=isi_stream,
                        capture_output=True,
                        timeout=60,
                    )
                    rangka_stream = asil_cli.stdout
                    ukuran = lib.ZSTD_getFrameContentSize(
                        rangka_stream, len(rangka_stream)
                    )
                    if ukuran == 0xFFFFFFFFFFFFFFFF:
                        kasus.append(
                            (
                                "njaba-streaming",
                                rangka_stream,
                                isi_stream.decode(),
                                1048576,
                            )
                        )
                        kasus.append(
                            ("njaba-streaming-bom", rangka_stream, None, 1000)
                        )
                    else:
                        skip(
                            "njaba-streaming",
                            "rangka CLI mencatat ukuran isi di mesin ini",
                        )
                else:
                    skip("njaba-streaming", "alat zstd tidak ada")

                baris_program = ["nganggo zstd", ""]
                for jeneng, rangka_kasus, _teks, wates in kasus:
                    baris_program.append(
                        f'cocogake zstd.bukak(&"{b64url(rangka_kasus)}", {wates}):'
                    )
                    baris_program.append("    Kasil(bali):")
                    baris_program.append(
                        f'        nulis "{jeneng}=" + dadi_tulisan(dawa(bali))'
                        f' + ":" + bali'
                    )
                    baris_program.append("    Kliru(sebab):")
                    baris_program.append(
                        f'        nulis "{jeneng}=ditolak:" + sebab'
                    )
                sumber2 = tmp / "njaba.jowo"
                sumber2.write_text("\n".join(baris_program) + "\n", encoding="utf-8")
                binari2 = str(tmp / "njaba")
                asil2 = jalan(str(sumber2), "-o", binari2)
                priksa("kompile-njaba", asil2.returncode == 0, asil2.stderr)
                if asil2.returncode == 0:
                    lakokake2 = subprocess.run(
                        [binari2], capture_output=True, text=True, timeout=120
                    )
                    nilai2 = {}
                    for baris in lakokake2.stdout.splitlines():
                        if "=" in baris:
                            kunci, isi = baris.split("=", 1)
                            nilai2[kunci] = isi
                    for jeneng, _rangka, teks_karep, _wates in kasus:
                        if teks_karep is None:
                            priksa(
                                jeneng + "-ditolak",
                                nilai2.get(jeneng, "").startswith("ditolak:")
                                and "wates" in nilai2.get(jeneng, ""),
                                nilai2.get(jeneng, ""),
                            )
                        else:
                            priksa(
                                jeneng,
                                nilai2.get(jeneng)
                                == f"{len(teks_karep.encode())}:{teks_karep}",
                                nilai2.get(jeneng, "")[:120],
                            )

        # Pustaka tidak ada: libzstd.so.1 palsu di awal jalur
        # pencarian membuat dlopen gagal; program harus tetap
        # berjalan dengan galat yang jelas.
        if sys.platform.startswith("linux") and nilai.get("kasedhiya") == "true":
            wadah_palsu = tmp / "palsu"
            wadah_palsu.mkdir()
            (wadah_palsu / "libzstd.so.1").write_bytes(b"dudu elf")
            env_palsu = dict(os.environ)
            env_palsu["LD_LIBRARY_PATH"] = str(wadah_palsu)
            tanpa = subprocess.run(
                [binari], capture_output=True, text=True,
                env=env_palsu, timeout=120,
            )
            priksa(
                "tanpa-pustaka-galat-jelas",
                tanpa.returncode == 0
                and "kasedhiya=false" in tanpa.stdout
                and "ora ketemu" in tanpa.stdout
                and "rampung=bener" in tanpa.stdout,
                tanpa.stdout + tanpa.stderr,
            )

        # Kompile silang modul: aarch64 dan Windows (jalur
        # platform zstd dipetakan ke platform_windows.jowo).
        asil = jalan(
            str(sumber),
            "-o",
            str(tmp / "inti-aarch64"),
            "--target",
            "aarch64-unknown-linux-gnu",
        )
        priksa("kompile-aarch64", asil.returncode == 0, asil.stderr)

        asil = jalan(
            str(sumber),
            "-o",
            str(tmp / "inti.exe"),
            "--target",
            "x86_64-pc-windows-gnu",
        )
        priksa("kompile-windows", asil.returncode == 0, asil.stderr)

        # --- Bagian aplikasi arsip (contoh-arsip) ---
        sumber_arsip = OYOD / "contoh-arsip" / "inti.jowo"
        asil = jalan("hansip", str(sumber_arsip))
        priksa("arsip-hansip", asil.returncode == 0, asil.stderr)
        binari_arsip = str(tmp / "arsip-jowo")
        asil = jalan(str(sumber_arsip), "-o", binari_arsip)
        priksa("arsip-kompile", asil.returncode == 0, asil.stderr)
        if asil.returncode == 0 and nilai.get("kasedhiya") == "true":
            uji = subprocess.run(
                [binari_arsip, "--uji-diri", str(tmp / "folder-uji")],
                capture_output=True, text=True, timeout=300,
            )
            priksa("arsip-uji-diri", uji.returncode == 0,
                   uji.stdout + uji.stderr)
            dok = tmp / "dok"
            (dok / "sub").mkdir(parents=True)
            (dok / "satu.txt").write_text("isi satu\n", encoding="utf-8")
            (dok / "sub" / "dua.txt").write_text("isi dua\n",
                                                 encoding="utf-8")
            (dok / "kosong").mkdir()

            def cli(*argumen, masukan=None):
                return subprocess.run(
                    [binari_arsip, *argumen], input=masukan,
                    capture_output=True, text=True, timeout=120,
                )

            polos = tmp / "polos.jarsip"
            r = cli("gawe", str(polos), str(dok))
            priksa("arsip-gawe-polos", r.returncode == 0, r.stderr)
            r = cli("daftar", str(polos))
            priksa("arsip-daftar-polos",
                   r.returncode == 0 and "dok/satu.txt" in r.stdout,
                   r.stdout + r.stderr)
            r = cli("bukak", str(polos), str(tmp / "hasil"))
            priksa("arsip-bukak-polos",
                   r.returncode == 0
                   and (tmp / "hasil/dok/satu.txt").read_text(
                       encoding="utf-8") == "isi satu\n"
                   and (tmp / "hasil/dok/sub/dua.txt").read_text(
                       encoding="utf-8") == "isi dua\n"
                   and (tmp / "hasil/dok/kosong").is_dir(),
                   r.stdout + r.stderr)
            rahasia = tmp / "rahasia.jarsip"
            r = cli("gawe", str(rahasia), str(dok), "--sandi",
                    masukan="sandi-uji-123\nsandi-uji-123\n")
            priksa("arsip-gawe-sandi", r.returncode == 0, r.stderr)
            if rahasia.is_file():
                priksa("arsip-sandi-nama-tersembunyi",
                       "satu" not in rahasia.read_text(encoding="utf-8"))
            r = cli("daftar", str(rahasia), "--sandi",
                    masukan="sandi-uji-123\n")
            priksa("arsip-daftar-sandi",
                   r.returncode == 0 and "dok/satu.txt" in r.stdout,
                   r.stdout + r.stderr)
            r = cli("bukak", str(rahasia), str(tmp / "hasil2"),
                    "--sandi", masukan="sandi-uji-123\n")
            priksa("arsip-bukak-sandi",
                   r.returncode == 0
                   and (tmp / "hasil2/dok/satu.txt").read_text(
                       encoding="utf-8") == "isi satu\n",
                   r.stdout + r.stderr)
            r = cli("daftar", str(rahasia), "--sandi",
                    masukan="sandi-kliru-99\n")
            priksa("arsip-sandi-salah-ditolak", r.returncode != 0,
                   r.stdout + r.stderr)
        elif asil.returncode == 0:
            skip("arsip-jalan", "pustaka Zstandard tidak ada di mesin uji")
        asil = jalan(str(sumber_arsip), "-o",
                     str(tmp / "arsip-jowo-aarch64"),
                     "--target", "aarch64-unknown-linux-gnu")
        priksa("arsip-kompile-aarch64", asil.returncode == 0, asil.stderr)
        asil = jalan(str(sumber_arsip), "-o",
                     str(tmp / "arsip-jowo.exe"),
                     "--target", "x86_64-pc-windows-gnu")
        priksa("arsip-kompile-windows", asil.returncode == 0, asil.stderr)

    print(
        f"zstd_arsip: {lulus} lulus, "
        f"{len(gagal)} gagal, {len(lewati)} dilewati"
    )
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
