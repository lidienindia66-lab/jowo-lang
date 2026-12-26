#!/usr/bin/env python3
# Regresi v0.45.0: kompilasi inkremental dua lapisan.
#
# Lapisan 1 (kompiler/modul.jowo): artefak frontend per modul
# (hasil lex+parse) di <cache>/frontend/*.artefak, kunci nama
# dari isi sumber persis + versi kompiler + sidik registry
# builtin + ukuran binari kompiler + format.
# Lapisan 2 (kompiler/cli_dhasar.jowo): cache binari per
# program+target di <cache>/kompile/<kunci>/ untuk jalur
# bangun/-o/laras bangun dan jalan langsung, kunci label 7
# (versi, SHA-256 registry builtin, target, ikon Windows,
# asli.jowo relevan menurut target, isi semua modul transitif).
#
# Yang dibuktikan di sini:
# - dingin vs hangat byte-sama dengan kompile bersih
#   (JOWO_TANPA_CACHE=1), hit tidak menulis ulang entri/artefak;
# - mengubah satu modul dependensi menginvalidasi hasil,
#   mengubah berkas tak terkait tetap hit;
# - artefak frontend korup/parsial dan entri binari
#   korup/hash salah gagal aman: kompile ulang byte-sama
#   bersih, bukan binari salah;
# - target linux-x86_64/aarch64/windows tidak tertukar;
# - versi kompiler masuk katrangan dan nama artefak, sidik
#   registry masuk nama artefak dan kunci binari (penjaga
#   sumber, karena registry tidak bisa diganti tanpa
#   membangun ulang kompiler);
# - Hansip tidak dilemahkan cache: sumber yang diubah jadi
#   tidak sah tetap ditolak Bosok;
# - binari di atas 8 MiB lewat cache bangun (streaming);
# - JOWO_TANPA_CACHE tidak menulis cache apa pun,
#   JOWO_CACHE_FRONTEND=0 mematikan artefak saja, dan
#   --resikake-cache menghapus kedua lapisan.
#
# Jalankan: python3 uji/inkremental_045_e2e.py
# Binari dari JOWO_BIN atau jowo di akar repo.
import hashlib
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN", ROOT / "jowo"))

LULUS = 0
GAGAL = 0


def cek(nama, ok, rincian=""):
    global LULUS, GAGAL
    if ok:
        LULUS += 1
        print("LULUS", nama, rincian)
    else:
        GAGAL += 1
        print("GAGAL", nama, rincian)


def sha(berkas):
    return hashlib.sha256(Path(berkas).read_bytes()).hexdigest()


def potret(wadhah):
    """Peta dalan relatif -> (ukuran, mtime_ns, sha256)."""
    asil = {}
    wadhah = Path(wadhah)
    if wadhah.exists():
        for berkas in sorted(wadhah.rglob("*")):
            if berkas.is_file():
                asil[str(berkas.relative_to(wadhah))] = (
                    berkas.stat().st_size,
                    berkas.stat().st_mtime_ns,
                    sha(berkas),
                )
    return asil


def entri_kompile(cache):
    oyod = Path(cache) / "kompile"
    if not oyod.exists():
        return []
    return sorted(p for p in oyod.iterdir() if p.is_dir())


def artefak_frontend(cache):
    oyod = Path(cache) / "frontend"
    if not oyod.exists():
        return []
    return sorted(oyod.glob("*.artefak"))


def main():
    if not JOWO.exists():
        print(f"GAGAL binari jowo tidak ada: {JOWO} (setel JOWO_BIN)")
        return 1

    with tempfile.TemporaryDirectory(prefix="jowo-inkremental-045-") as tmp:
        oyod = Path(tmp)
        proyek = oyod / "proyek"
        proyek.mkdir()
        omah = oyod / "omah"
        omah.mkdir()
        cache = oyod / "cache"

        (proyek / "utama.jowo").write_text(
            'nganggo "bantu.jowo" dadi bantu\n'
            'nulis "halo", bantu.tambah_siji(41)\n'
        )
        (proyek / "bantu.jowo").write_text(
            "fungsi tambah_siji(x: utuh) -> utuh:\n    mbalekake x + 1\n"
        )
        (proyek / "ora_kaanggo.jowo").write_text(
            'nulis "ora tau diimpor"\n'
        )

        def env_dhasar(**tambahan):
            env = dict(os.environ, HOME=str(omah), JOWO_CACHE=str(cache))
            for jeneng in ("JOWO_TANPA_CACHE", "WOJO_TANPA_CACHE",
                           "JOWO_CACHE_FRONTEND", "WOJO_CACHE"):
                env.pop(jeneng, None)
            env.update(tambahan)
            return env

        def jalan(args, env=None, timeout=300):
            return subprocess.run(
                [str(JOWO)] + args, capture_output=True, text=True,
                env=env or env_dhasar(), timeout=timeout,
            )

        def bangun(metu, env=None, target=None):
            args = []
            if target:
                args += ["--target", target]
            args += [str(proyek / "utama.jowo"), "-o", str(metu)]
            return jalan(args, env=env)

        def lakokake(berkas):
            return subprocess.run([str(berkas)], capture_output=True,
                                  text=True, timeout=60)

        # --- Versi kompiler untuk kunci/katrangan/nama artefak.
        r = jalan(["--version"])
        cocog = re.search(r"jowo (\d+\.\d+\.\d+)", r.stdout + r.stderr)
        versi = cocog.group(1) if cocog else ""
        cek("versi kompiler terbaca", versi != "", r.stdout.strip())

        # --- Kompile bersih sebagai pembanding byte-sama.
        bersih = oyod / "app-bersih"
        r = bangun(bersih, env=env_dhasar(JOWO_TANPA_CACHE="1"))
        cek("kompile bersih tanpa cache", r.returncode == 0 and bersih.exists(),
            (r.stdout + r.stderr)[-300:])
        cek("tanpa cache tidak menulis cache",
            not cache.exists() or potret(cache) == {})
        sha_bersih = sha(bersih) if bersih.exists() else ""
        r = lakokake(bersih)
        cek("binari bersih jalan halo 42",
            r.returncode == 0 and "halo 42" in r.stdout, r.stdout + r.stderr)

        # --- Dingin: entri binari + artefak per modul dibuat.
        app = oyod / "app"
        r = bangun(app)
        cek("bangun dingin", r.returncode == 0 and app.exists(),
            (r.stdout + r.stderr)[-300:])
        cek("dingin byte-sama bersih", app.exists() and sha(app) == sha_bersih)
        entri = entri_kompile(cache)
        artefak = artefak_frontend(cache)
        cek("satu entri binari dingin", len(entri) == 1, str(entri))
        cek("artefak frontend per modul (utama+bantu)",
            len(artefak) == 2, str([a.name for a in artefak]))
        if entri:
            katrangan = (entri[0] / "katrangan.txt").read_text()
            cek("katrangan memuat versi kompiler",
                f"jowo = {versi}" in katrangan, katrangan.replace("\n", "; "))
            cek("katrangan kunci sama nama folder entri",
                f"kunci = {entri[0].name}" in katrangan)
            cek("katrangan target linux-x86_64",
                "target = linux-x86_64" in katrangan)
            kacathet = ""
            for baris in katrangan.splitlines():
                if baris.startswith("binari-sha256 = "):
                    kacathet = baris.split("=", 1)[1].strip()
            cek("cap sha256 entri cocok binari cache",
                kacathet == sha(entri[0] / "binari") and kacathet != "")
        pola_artefak = re.compile(
            r"^frontend-1-" + re.escape(versi) +
            r"-\d+-\d+-\d+-\d+-\d+-\d+\.artefak$")
        cek("nama artefak memuat format+versi+ukuran+sidik registry+sumber",
            bool(artefak) and all(pola_artefak.match(a.name) for a in artefak),
            str([a.name for a in artefak]))

        # Penjaga sumber: registry builtin benar-benar masuk
        # kedua kunci (tidak bisa diuji perilaku tanpa
        # membangun ulang kompiler dengan registry lain).
        sumber_modul = (ROOT / "kompiler" / "modul.jowo").read_text()
        sumber_cli = (ROOT / "kompiler" / "cli_dhasar.jowo").read_text()
        cek("sidik registry masuk nama artefak (sumber)",
            "sidik_registry_cache()" in sumber_modul
            and "data_registry_builtin" in sumber_modul)
        cek("sha256 registry masuk kunci binari (sumber)",
            "sha256_teks(&data_registry)" in sumber_cli
            and "jowo-cache-kompile-7" in sumber_cli)
        cek("versi satu sumber di modul.jowo (sumber)",
            'mbalekake "' + versi + '"' in sumber_modul)

        # --- Hangat: hit, cache tidak ditulis ulang.
        potret_dingin = potret(cache)
        r = bangun(app)
        cek("bangun hangat", r.returncode == 0, (r.stdout + r.stderr)[-300:])
        cek("hangat byte-sama bersih", sha(app) == sha_bersih)
        cek("hangat hit: cache tidak berubah sama sekali",
            potret(cache) == potret_dingin)

        # --- Berkas tak terkait berubah: tetap hit.
        (proyek / "ora_kaanggo.jowo").write_text('nulis "owah nanging ora kaanggo"\n')
        r = bangun(app)
        cek("ubah berkas tak terkait tetap hit",
            r.returncode == 0 and sha(app) == sha_bersih
            and potret(cache) == potret_dingin)

        # --- Modul dependensi berubah: invalidasi tepat.
        (proyek / "bantu.jowo").write_text(
            "fungsi tambah_siji(x: utuh) -> utuh:\n    mbalekake x + 2\n"
        )
        r = bangun(app)
        cek("bangun sesudah dependensi berubah", r.returncode == 0,
            (r.stdout + r.stderr)[-300:])
        r2 = lakokake(app)
        cek("hasil invalidasi jalan halo 43",
            r2.returncode == 0 and "halo 43" in r2.stdout, r2.stdout + r2.stderr)
        cek("binari berubah sesudah invalidasi", sha(app) != sha_bersih)
        entri = entri_kompile(cache)
        artefak = artefak_frontend(cache)
        cek("entri baru untuk dependensi baru", len(entri) == 2, str(entri))
        cek("artefak baru hanya modul yang berubah",
            len(artefak) == 3, str([a.name for a in artefak]))
        bersih43 = oyod / "app-bersih-43"
        r = bangun(bersih43, env=env_dhasar(JOWO_TANPA_CACHE="1"))
        cek("invalidasi byte-sama kompile bersih baru",
            r.returncode == 0 and sha(app) == sha(bersih43))
        sha_43 = sha(app)

        # --- Hansip tidak dilemahkan: dependensi jadi tidak sah.
        (proyek / "bantu.jowo").write_text(
            "fungsi tambah_siji(x: utuh) -> utuh:\n    mbalekake x + jeneng_ora_ana\n"
        )
        r = bangun(app)
        cek("sumber tidak sah tetap ditolak Bosok walau cache hangat",
            r.returncode != 0 and "Bosok" in (r.stdout + r.stderr),
            (r.stdout + r.stderr)[-300:])
        cek("binari lama tidak ditimpa hasil tolak", sha(app) == sha_43)
        (proyek / "bantu.jowo").write_text(
            "fungsi tambah_siji(x: utuh) -> utuh:\n    mbalekake x + 2\n"
        )
        r = bangun(app)
        cek("kembali sah hit lagi byte-sama",
            r.returncode == 0 and sha(app) == sha_43
            and len(entri_kompile(cache)) == 2)

        # --- Artefak frontend korup: parse ulang byte-sama.
        for a in artefak_frontend(cache):
            isi = bytearray(a.read_bytes())
            for i in range(0, len(isi), 7):
                isi[i] ^= 0xFF
            a.write_bytes(bytes(isi))
        r = bangun(app)
        cek("artefak korup gagal aman byte-sama bersih",
            r.returncode == 0 and sha(app) == sha_43,
            (r.stdout + r.stderr)[-300:])
        potret_pulih = potret(cache)
        r = bangun(app)
        cek("artefak pulih lalu hit lagi",
            r.returncode == 0 and potret(cache) == potret_pulih)

        # --- Artefak frontend parsial (terpotong).
        for a in artefak_frontend(cache):
            isi = a.read_bytes()
            a.write_bytes(isi[: len(isi) // 2])
        r = bangun(app)
        cek("artefak parsial gagal aman byte-sama bersih",
            r.returncode == 0 and sha(app) == sha_43,
            (r.stdout + r.stderr)[-300:])

        # --- Entri binari korup: cap sha tidak cocok.
        entri_aktif = None
        for e in entri_kompile(cache):
            if (e / "binari").exists() and sha(e / "binari") == sha_43:
                entri_aktif = e
        cek("entri aktif ketemu untuk dikorup", entri_aktif is not None)
        if entri_aktif is not None:
            binari_cache = entri_aktif / "binari"
            isi = bytearray(binari_cache.read_bytes())
            isi[len(isi) // 2] ^= 0xFF
            binari_cache.write_bytes(bytes(isi))
            r = bangun(app)
            cek("entri binari korup kompile ulang byte-sama bersih",
                r.returncode == 0 and sha(app) == sha_43,
                (r.stdout + r.stderr)[-300:])
            cek("entri korup diperbaiki cap-nya",
                sha(binari_cache) == sha_43)
            # Katrangan hash salah juga harus miss, bukan hit.
            katrangan = entri_aktif / "katrangan.txt"
            katrangan.write_text(
                katrangan.read_text().replace(sha_43, "0" * 64))
            r = bangun(app)
            cek("katrangan hash salah kompile ulang byte-sama bersih",
                r.returncode == 0 and sha(app) == sha_43,
                (r.stdout + r.stderr)[-300:])
            cek("katrangan diperbaiki sesudah hash salah",
                sha_43 in katrangan.read_text())

        # --- Target beda tidak tertukar.
        app_arm = oyod / "app-arm"
        r = bangun(app_arm, target="aarch64-unknown-linux-musl")
        cek("bangun aarch64", r.returncode == 0 and app_arm.exists(),
            (r.stdout + r.stderr)[-300:])
        if app_arm.exists():
            sirah = app_arm.read_bytes()[:20]
            cek("binari aarch64 ELF e_machine 183",
                sirah[:4] == b"\x7fELF" and sirah[18] + sirah[19] * 256 == 183)
        app_win = oyod / "app-win"
        r = bangun(app_win, target="x86_64-pc-windows-gnu")
        app_win_exe = oyod / "app-win.exe"
        cek("bangun windows", r.returncode == 0 and app_win_exe.exists(),
            (r.stdout + r.stderr)[-300:])
        if app_win_exe.exists():
            cek("binari windows PE MZ",
                app_win_exe.read_bytes()[:2] == b"MZ")
        target_katrangan = sorted(
            baris.split("=", 1)[1].strip()
            for e in entri_kompile(cache)
            for baris in (e / "katrangan.txt").read_text().splitlines()
            if baris.startswith("target = "))
        cek("entri per target terpisah",
            target_katrangan == ["linux-aarch64", "linux-x86_64",
                                 "linux-x86_64", "windows-x86_64"],
            str(target_katrangan))
        for metu, target, jeneng in (
                (app_arm, "aarch64-unknown-linux-musl", "aarch64"),
                (app_win, "x86_64-pc-windows-gnu", "windows")):
            berkas = app_win_exe if jeneng == "windows" else metu
            sha_target = sha(berkas)
            potret_sadurunge = potret(cache)
            r = bangun(metu, target=target)
            cek(f"hangat {jeneng} hit byte-sama",
                r.returncode == 0 and sha(berkas) == sha_target
                and potret(cache) == potret_sadurunge)
            bersih_target = oyod / f"app-bersih-{jeneng}"
            r = bangun(bersih_target, target=target,
                       env=env_dhasar(JOWO_TANPA_CACHE="1"))
            berkas_bersih = (oyod / f"app-bersih-{jeneng}.exe"
                             if jeneng == "windows" else bersih_target)
            cek(f"{jeneng} byte-sama kompile bersih target sama",
                r.returncode == 0 and sha(berkas) == sha(berkas_bersih))

        # --- Jalan langsung memakai entri yang sama, hit tanpa
        # gerbang ulang tetapi hasil tetap benar; dependensi
        # berubah langsung terlihat.
        potret_sadurunge = potret(cache)
        r = jalan([str(proyek / "utama.jowo")])
        cek("jalan langsung halo 43",
            r.returncode == 0 and "halo 43" in r.stdout, r.stdout + r.stderr)
        cek("jalan langsung hit entri bangun (cache tidak berubah)",
            potret(cache) == potret_sadurunge)
        (proyek / "bantu.jowo").write_text(
            "fungsi tambah_siji(x: utuh) -> utuh:\n    mbalekake x + 3\n"
        )
        r = jalan([str(proyek / "utama.jowo")])
        cek("jalan langsung invalidasi halo 44",
            r.returncode == 0 and "halo 44" in r.stdout, r.stdout + r.stderr)
        (proyek / "bantu.jowo").write_text(
            "fungsi tambah_siji(x: utuh) -> utuh:\n    mbalekake x + 2\n"
        )

        # --- JOWO_CACHE_FRONTEND=0: artefak mati, binari tetap.
        cache2 = oyod / "cache2"
        r = bangun(oyod / "app-fe-mati",
                   env=env_dhasar(JOWO_CACHE=str(cache2),
                                  JOWO_CACHE_FRONTEND="0"))
        cek("frontend mati bangun tetap jalan byte-sama",
            r.returncode == 0 and sha(oyod / "app-fe-mati") == sha_43,
            (r.stdout + r.stderr)[-300:])
        cek("frontend mati tidak menulis artefak",
            artefak_frontend(cache2) == [])
        cek("frontend mati cache binari tetap ditulis",
            len(entri_kompile(cache2)) == 1)

        # --- Binari di atas 8 MiB lewat cache bangun.
        gedhe = oyod / "gedhe"
        gedhe.mkdir()
        impor = []
        panggilan = []
        for i in range(9):
            isi = f"modul-{i:02d}-" + "x" * 950000
            (gedhe / f"modul{i:02d}.jowo").write_text(
                f'fungsi isi{i}() -> tulisan:\n    mbalekake "{isi}"\n')
            impor.append(f'nganggo "modul{i:02d}.jowo" dadi m{i}')
            panggilan.append(f"    gunggung = gunggung + dawa(m{i}.isi{i}())")
        (gedhe / "utama.jowo").write_text(
            "\n".join(impor)
            + "\nfungsi utama():\n    iki gunggung = 0\n"
            + "\n".join(panggilan)
            + '\n    nulis "gunggung", gunggung\nutama()\n')
        cache3 = oyod / "cache3"
        app_gedhe = oyod / "app-gedhe"
        r = jalan([str(gedhe / "utama.jowo"), "-o", str(app_gedhe)],
                  env=env_dhasar(JOWO_CACHE=str(cache3)), timeout=600)
        cek("bangun binari gedhe dingin", r.returncode == 0 and app_gedhe.exists(),
            (r.stdout + r.stderr)[-300:])
        if app_gedhe.exists():
            cek("binari gedhe ngliwati 8 MiB",
                app_gedhe.stat().st_size > 8388608,
                f"{app_gedhe.stat().st_size} bita")
            sha_gedhe = sha(app_gedhe)
            potret_gedhe = potret(cache3)
            r = jalan([str(gedhe / "utama.jowo"), "-o", str(app_gedhe)],
                      env=env_dhasar(JOWO_CACHE=str(cache3)), timeout=600)
            cek("binari gedhe hangat hit byte-sama streaming",
                r.returncode == 0 and sha(app_gedhe) == sha_gedhe
                and potret(cache3) == potret_gedhe)
            r = lakokake(app_gedhe)
            cek("binari gedhe jalan",
                r.returncode == 0 and "gunggung 8550081" in r.stdout,
                r.stdout + r.stderr)

        # --- Bendera --tanpa-cache: tidak memakai/menulis
        # cache di jalur -o maupun jalan langsung, dan hansip
        # tidak menulis artefak frontend.
        cache4 = oyod / "cache4"
        r = jalan(["--tanpa-cache", str(proyek / "utama.jowo"),
                   "-o", str(oyod / "app-tanpa-cache")],
                  env=env_dhasar(JOWO_CACHE=str(cache4)))
        cek("--tanpa-cache -o byte-sama bersih",
            r.returncode == 0 and sha(oyod / "app-tanpa-cache") == sha_43,
            (r.stdout + r.stderr)[-300:])
        cek("--tanpa-cache -o tidak menulis cache",
            not cache4.exists() or potret(cache4) == {})
        r = jalan(["--tanpa-cache", str(proyek / "utama.jowo")],
                  env=env_dhasar(JOWO_CACHE=str(cache4)))
        cek("--tanpa-cache jalan langsung halo 43",
            r.returncode == 0 and "halo 43" in r.stdout,
            r.stdout + r.stderr)
        cek("--tanpa-cache jalan langsung tidak menulis cache",
            not cache4.exists() or potret(cache4) == {})
        r = jalan(["hansip", str(proyek / "utama.jowo")],
                  env=env_dhasar(JOWO_CACHE=str(cache4)))
        cek("hansip lolos tanpa menulis cache",
            r.returncode == 0
            and (not cache4.exists() or potret(cache4) == {}),
            (r.stdout + r.stderr)[-300:])

        # --- --resikake-cache menghapus kedua lapisan.
        r = jalan(["--resikake-cache"])
        cek("resikake-cache jalan", r.returncode == 0,
            (r.stdout + r.stderr)[-300:])
        cek("resikake-cache menghapus kompile+frontend",
            entri_kompile(cache) == [] and artefak_frontend(cache) == [])
        r = bangun(app)
        cek("bangun sesudah resik byte-sama bersih",
            r.returncode == 0 and sha(app) == sha_43)

    print(f"INKREMENTAL-045: {LULUS} lulus, {GAGAL} gagal")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
