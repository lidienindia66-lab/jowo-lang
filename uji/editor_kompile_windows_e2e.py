#!/usr/bin/env python3
"""Regresi jalur kompile editor Jowo di Windows (v0.48.3).

Pengguna Windows sungguhan melaporkan tidak bisa kompile dari
editor. Yang dibuktikan di sini, tanpa mengklaim PC Windows:

- Statis: Bangun/Jalan panel menyebut jowo persis yang dipakai
  di mode Raster, Native, dan HTML; target Raster tidak
  dikenal kembali ke mesin saat ini (bukan linux-x86_64);
  golek_jowo_dalan mendahulukan calon yang pustaka/-nya ada di
  sampingnya; kuras proses latar berbatas tetapi sampai pipa
  kosong.
- Perilaku Linux dengan probe yang mengimpor logika editor
  apa adanya: jowo di samping editor tanpa pustaka dilewati
  demi jowo lengkap di PATH, jowo lengkap di samping editor
  tetap menang, argumen Bangun persis editor
  (--backend=asli --target x86_64-pc-windows-gnu <berkas> -o
  <weton>) menghasilkan PE dari folder ber-spasi, argumen
  Jalan persis editor menjalankan program, induk akar drive
  Windows C:\\program.exe adalah C:\\, dan satu periksa
  proses latar menguras weton anak jauh di atas satu potongan
  pipa 8192 bita.
- Cross-compile probe dan editor (ide-jowo/inti.jowo) ke
  Windows x86_64 menghasilkan PE. Bila Wine tersedia, probe
  PE dijalankan di Wine dengan tata letak paket Windows
  (jowo.exe + pustaka di akar sama, folder ber-spasi) dan
  Bangun dari dalam Windows/Wine menghasilkan .exe; tanpa
  Wine bagian itu dilewati dengan sebab jelas. Wine bukan
  bukti PC Windows/RDP sungguhan.

Jalankan: JOWO_BIN=/jalur/jowo python3 uji/editor_kompile_windows_e2e.py
"""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
            or OYOD / "asil" / "jowo")
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {str(katerangan)[:700]}"))
    if not kahanan:
        GAGAL.append(jeneng)


def waca(relatif):
    return (OYOD / relatif).read_text(errors="replace")


def uji_statis():
    logika = waca("ide-jowo/src/logika.jowo")
    aksi = waca("ide-jowo/src/aksi.jowo")
    inti = waca("ide-jowo/inti.jowo")
    sistem = waca("pustaka/sistem/asli.jowo")
    priksa("golek-utamakan-pustaka-jejer",
           "fungsi pustaka_jejer_jowo" in logika
           and "yen pustaka_jejer_jowo(salinan(siji)):" in logika
           and "JOWO_PUSTAKA" in logika)
    priksa("raster-ide-sudah-dihapus",
           not (OYOD / "ide-jowo/src/raster.jowo").exists()
           and "raster_ide" not in inti)
    priksa("panel-sebut-jowo-native",
           aksi.count("cathetan_jowo_dienggo") >= 2)
    priksa("panel-sebut-jowo-html",
           inti.count("cathetan_jowo_dienggo") >= 2)
    priksa("target-native-fallback-mesin",
           "target_saka_lawas" in logika
           and "target_mesin_saiki" in logika)
    priksa("kuras-latar-berbatas-sampai-kosong",
           "fungsi sis_latar_kuras_siji" in sistem
           and "nalika ana_data lan puteran < 64:" in sistem)
    priksa("bangun-argumen-target-windows",
           '"--backend=asli", "--target", triple'
           in aksi
           and '"x86_64-pc-windows-gnu"' in logika)
    priksa("jeneng-jowo-exe-windows",
           'mbalekake "jowo.exe"' in logika)


PROBE = r'''
nganggo "LOGIKA" dadi logika
nganggo "DHASAR" dadi dhasar
nganggo sistem

fungsi enteni_latar(id: utuh) -> utuh:
    iki kode = sistem.priksa_latar(id)
    nalika kode == 0 - 3:
        turu(0.05)
        kode = sistem.priksa_latar(id)
    mbalekake kode

nulis "target-mesin", logika.target_mesin_saiki()
nulis "triple-win", logika.triple_target("windows-x86_64")
nulis "binari-win", logika.dalan_binari_target("C:\\proyek saya\\program.jowo", "windows-x86_64")
nulis "induk-oyod", dhasar.induk("C:\\program.exe")
nulis "induk-biyasa", dhasar.induk("C:\\proyek\\program.exe")
yen cacah_argumen() > 0 lan argumen(0) == "golek":
    iki ketemu = logika.golek_jowo_dalan()
    nulis "golek", ketemu.0
    nulis "galat", ketemu.1
yen cacah_argumen() > 3 lan argumen(0) == "bangun":
    # Argumen persis tombol Bangun editor berkas lepas.
    iki weton = logika.dalan_binari_target(argumen(2), "windows-x86_64")
    iki id = sistem.lakokake_latar(argumen(1), ["--backend=asli", "--target", logika.triple_target("windows-x86_64"), argumen(2), "-o", weton], "", argumen(3), 900, 1048576)
    yen id < 0:
        nulis "bangun-gagal-miwiti", sistem.galat_pungkasan()
    liyane:
        iki kode = enteni_latar(id)
        nulis "bangun-kode", kode
        nulis "bangun-weton", sistem.weton_latar(id)
        nulis "bangun-galat", sistem.galat_latar(id)
        nulis "ringkesan", logika.ringkesan_bangun_berkas(weton, kode, sistem.weton_latar(id))
        iki _busak = sistem.busak_latar(id)
yen cacah_argumen() > 3 lan argumen(0) == "jalan":
    # Argumen persis tombol Jalan editor berkas lepas.
    iki id2 = sistem.lakokake_latar(argumen(1), ["--backend=asli", argumen(2)], "", argumen(3), 60, 1048576)
    yen id2 < 0:
        nulis "jalan-gagal-miwiti", sistem.galat_pungkasan()
    liyane:
        iki kode2 = enteni_latar(id2)
        nulis "jalan-kode", kode2
        nulis "jalan-weton", sistem.weton_latar(id2)
        nulis "jalan-galat", sistem.galat_latar(id2)
        iki _busak2 = sistem.busak_latar(id2)
yen cacah_argumen() > 1 lan argumen(0) == "kuras":
    iki id3 = sistem.lakokake_latar(argumen(1), [], "", "", 60, 1048576)
    yen id3 < 0:
        nulis "kuras-gagal-miwiti", sistem.galat_pungkasan()
    liyane:
        # Beri anak waktu memenuhi pipa; satu periksa sesudah
        # itu harus menguras jauh di atas satu potongan 8192.
        turu(2.0)
        iki kode3 = sistem.priksa_latar(id3)
        nulis "kuras-siji-priksa", sistem.dawa_weton_latar(id3), kode3
        iki kode4 = enteni_latar(id3)
        nulis "kuras-kode", kode4
        nulis "kuras-dawa", sistem.dawa_weton_latar(id3)
        iki _busak3 = sistem.busak_latar(id3)
'''


def lingkungan(omah, **tambahan):
    env = dict(os.environ, HOME=str(omah), JOWO_TANPA_CACHE="1")
    for kunci in ("JOWO_BIN", "WOJO_BIN", "JOWO_PUSTAKA",
                  "WOJO_PUSTAKA", "JOWO_DALAN", "WOJO_DALAN"):
        env.pop(kunci, None)
    env.update(tambahan)
    return env


def lingkungan_kompile(omah):
    # Kompile probe/editor memakai pustaka repo yang sedang
    # diubah, bukan pustaka lama di samping binari rilis.
    # Lingkungan runtime uji tetap tanpa JOWO_PUSTAKA agar
    # pilihan calon jowo diuji apa adanya.
    return lingkungan(omah, JOWO_PUSTAKA=str(OYOD / "pustaka"))


def jalan(prentah, env, cwd, wates=600):
    return subprocess.run(prentah, capture_output=True, text=True,
                          timeout=wates, env=env, cwd=str(cwd))


def kompile_probe(w, target=None):
    sumber = w / "probe.jowo"
    sumber.write_text(PROBE.replace(
        "LOGIKA", str(OYOD / "ide-jowo/src/logika.jowo")).replace(
        "DHASAR", str(OYOD / "kompiler/cli_dhasar.jowo")))
    metu = w / ("probe.exe" if target else "probe")
    prentah = [str(JOWO), "--backend=asli"]
    if target:
        prentah += ["--target", target]
    prentah += [str(sumber), "-o", str(metu)]
    r = jalan(prentah, lingkungan_kompile(w / "omah"), w)
    return metu, r


def uji_perilaku_linux(w, probe):
    # Tata letak paket lengkap ber-spasi: jowo + pustaka sejajar.
    paket = w / "paket saya"
    paket.mkdir()
    shutil.copy(JOWO, paket / "jowo")
    pustaka = JOWO.parent / "pustaka"
    if not pustaka.is_dir():
        pustaka = OYOD / "pustaka"
    (paket / "pustaka").symlink_to(pustaka, target_is_directory=True)
    proyek = w / "proyek saya"
    proyek.mkdir()
    berkas = proyek / "program saya.jowo"
    berkas.write_text('nganggo sistem\nnulis "halo saka program"\n')

    # Probe di folder editor tanpa pustaka: jowo palsu di
    # samping probe tidak lengkap, jowo lengkap hanya di PATH.
    editor = w / "editor-tanpa-pustaka"
    editor.mkdir()
    shutil.copy(probe, editor / "probe")
    palsu = editor / "jowo"
    palsu.write_text("#!/bin/sh\nexit 99\n")
    palsu.chmod(0o755)
    env = lingkungan(w / "omah-golek",
                     PATH=f"{paket}:/usr/bin:/bin")
    r = jalan([str(editor / "probe"), "golek"], env, w, wates=60)
    priksa("golek-lewati-jowo-tanpa-pustaka",
           f"golek {paket}/jowo" in r.stdout, r.stdout + r.stderr)
    priksa("induk-akar-drive-windows",
           "induk-oyod C:\\" in r.stdout
           and "induk-biyasa C:\\proyek" in r.stdout, r.stdout)
    priksa("binari-target-windows-exe",
           "binari-win C:\\proyek saya\\program-windows-x86_64.exe"
           in r.stdout, r.stdout)

    # Probe di dalam paket lengkap: jowo samping probe menang
    # atas PATH yang menunjuk jowo tanpa pustaka.
    shutil.copy(probe, paket / "probe")
    env2 = lingkungan(w / "omah-golek2",
                      PATH=f"{editor}:/usr/bin:/bin")
    r2 = jalan([str(paket / "probe"), "golek"], env2, w, wates=60)
    priksa("golek-jowo-lengkap-samping-editor-menang",
           f"golek {paket}/jowo" in r2.stdout, r2.stdout + r2.stderr)

    # Bangun persis argumen editor, target Windows, folder
    # ber-spasi, program memakai modul baku.
    r3 = jalan([str(paket / "probe"), "bangun", str(paket / "jowo"),
                str(berkas), str(proyek)],
               lingkungan(w / "omah-bangun"), w)
    weton = proyek / "program saya-windows-x86_64.exe"
    priksa("bangun-editor-target-windows-pe",
           "bangun-kode 0" in r3.stdout and weton.is_file()
           and weton.read_bytes()[:2] == b"MZ",
           r3.stdout + r3.stderr)
    priksa("ringkesan-bangun-sebut-binari",
           "Bangun rampung. Binari:" in r3.stdout
           and "program saya-windows-x86_64.exe" in r3.stdout,
           r3.stdout)

    # Jalan persis argumen editor.
    r4 = jalan([str(paket / "probe"), "jalan", str(paket / "jowo"),
                str(berkas), str(proyek)],
               lingkungan(w / "omah-jalan"), w)
    priksa("jalan-editor-weton-program",
           "jalan-kode 0" in r4.stdout
           and "halo saka program" in r4.stdout,
           r4.stdout + r4.stderr)

    # Kuras pipa: anak menulis 256 KiB sekali jalan.
    anak_sumber = w / "anak-gedhe.jowo"
    anak_sumber.write_text(
        'iki isi = "0123456789abcdef"\n'
        "kanggo i ing 0 nganti 13:\n"
        "    isi = isi + isi\n"
        "nulis isi\n")
    anak = w / "anak-gedhe"
    rk = jalan([str(JOWO), str(anak_sumber), "-o", str(anak)],
               lingkungan_kompile(w / "omah-anak"), w)
    priksa("anak-gedhe-kompile", rk.returncode == 0,
           rk.stdout + rk.stderr)
    if rk.returncode == 0:
        r5 = jalan([str(paket / "probe"), "kuras", str(anak)],
                   lingkungan(w / "omah-kuras"), w, wates=120)
        siji = 0
        for baris in r5.stdout.splitlines():
            if baris.startswith("kuras-siji-priksa "):
                siji = int(baris.split()[1])
        priksa("kuras-satu-periksa-di-atas-satu-potongan",
               siji > 65536, r5.stdout + r5.stderr)
        priksa("kuras-rampung-weton-utuh",
               "kuras-kode 0" in r5.stdout
               and "kuras-dawa 262145" in r5.stdout,
               r5.stdout + r5.stderr)
    return paket, proyek, berkas


def uji_cross_windows(w):
    probe_exe, r = kompile_probe(w, "x86_64-pc-windows-gnu")
    priksa("probe-cross-compile-windows-pe",
           r.returncode == 0 and probe_exe.is_file()
           and probe_exe.read_bytes()[:2] == b"MZ",
           r.stdout + r.stderr)
    editor_exe = w / "jowo-editor.exe"
    r2 = jalan([str(JOWO), "--backend=asli", "--target",
                "x86_64-pc-windows-gnu", "inti.jowo",
                "-o", str(editor_exe)],
               lingkungan_kompile(w / "omah-editor"), OYOD / "ide-jowo")
    priksa("editor-cross-compile-windows-pe",
           r2.returncode == 0 and editor_exe.is_file()
           and editor_exe.read_bytes()[:2] == b"MZ",
           r2.stdout + r2.stderr)
    return probe_exe if r.returncode == 0 else None


def uji_wine(w, probe_exe):
    wine = shutil.which("wine64") or shutil.which("wine")
    if not wine or probe_exe is None:
        print("LEWATI wine: wine tidak ada atau probe PE gagal; "
              "Bangun di dalam Windows belum terbukti di sini")
        return
    # Tata letak paket Windows: probe + jowo.exe + pustaka
    # sejajar, folder ber-spasi. jowo.exe dibangun silang dari
    # source kompiler yang sama.
    paket = w / "paket windows saya"
    paket.mkdir()
    shutil.copy(probe_exe, paket / "probe.exe")
    r = jalan([str(JOWO), "--backend=asli", "--target",
               "x86_64-pc-windows-gnu",
               str(OYOD / "kompiler/utama.jowo"),
               "-o", str(paket / "jowo.exe")],
              lingkungan_kompile(w / "omah-jowo-exe"), w)
    priksa("jowo-exe-cross-compile", r.returncode == 0,
           r.stdout + r.stderr)
    if r.returncode != 0:
        return
    pustaka = JOWO.parent / "pustaka"
    if not pustaka.is_dir():
        pustaka = OYOD / "pustaka"
    shutil.copytree(pustaka, paket / "pustaka")
    proyek = w / "proyek windows saya"
    proyek.mkdir()
    berkas = proyek / "program saya.jowo"
    berkas.write_text('nganggo sistem\nnulis "halo windows"\n')

    def dalan_windows(p):
        return "Z:" + str(p).replace("/", "\\")

    prefix = Path(os.environ.get(
        "JOWO_WINEPREFIX_KOMPILE",
        Path.home() / ".cache/jowo-windows-uji/wineprefix"))
    prefix.parent.mkdir(parents=True, exist_ok=True)
    env = lingkungan(w / "omah-wine", WINEPREFIX=str(prefix),
                     WINEDEBUG="-all")
    r2 = jalan([wine, str(paket / "probe.exe"), "bangun",
                dalan_windows(paket / "jowo.exe"),
                dalan_windows(berkas), dalan_windows(proyek)],
               env, w, wates=300)
    weton = proyek / "program saya-windows-x86_64.exe"
    priksa("wine-bangun-dalam-windows-exe",
           "bangun-kode 0" in r2.stdout and weton.is_file()
           and weton.read_bytes()[:2] == b"MZ",
           r2.stdout + r2.stderr)
    server = shutil.which("wineserver64") or shutil.which("wineserver")
    if server:
        subprocess.run([server, "-k"], capture_output=True,
                       env=env, timeout=60)


def utama():
    uji_statis()
    if not JOWO.is_file():
        priksa("jowo-bin-ada", False, f"JOWO_BIN={JOWO} tidak ada")
        print(f"editor_kompile_windows: "
              f"{CACAH - len(GAGAL)}/{CACAH} lulus")
        return 1
    with tempfile.TemporaryDirectory(
            prefix="editor-kompile-windows-",
            dir=Path.home() / "workspace") as td:
        w = Path(td)
        probe, r = kompile_probe(w)
        priksa("probe-kompile-linux", r.returncode == 0,
               r.stdout + r.stderr)
        if r.returncode == 0:
            uji_perilaku_linux(w, probe)
        probe_exe = uji_cross_windows(w)
        uji_wine(w, probe_exe)
    print(f"editor_kompile_windows: {CACAH - len(GAGAL)}/{CACAH} lulus")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    raise SystemExit(utama())
