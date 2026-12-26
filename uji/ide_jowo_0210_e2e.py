#!/usr/bin/env python3
"""Suite IDE Jowo v0.21.0 (17 kata kontekstual; IDE performa v0.19.1 di atas Hitam Perak v0.19.0 tetap).

Memeriksa: struktur inti/tampilan/src/aset, HTML/CSS utama via
trapan + native cadangan, mode Otomatis|Raster|HTML/CSS|Native
tersimpan (bawaan Otomatis), 5 tema dari satu button Tema
(bawaan Hitam Perak), button utama Buka/Simpan/Jalan/Bangun
masing-masing sekali, Bantuan hanya ikon ?, tanpa
minimap/AI/Git/Terminal palsu, sidebar Ctrl+B, panel
Jalan/Masalah/Hansip Ctrl+J, Ctrl+P, dan target Bangun
Linux aarch64 | Linux x86_64 | Windows x86_64 yang terlihat
sebelum Bangun, tersimpan, HTML+native, dengan nama hasil
berakhiran target dan format binari yang benar.

Pakai: python3 uji/ide_jowo_0192_e2e.py [jalur-jowo]
Kompiler dicari dari argumen, $JOWO, lalu asil/jowo.
Bagian Xvfb dilewati berlabel bila Xvfb tidak ada. Kompile IDE
untuk Windows x86_64 adalah cek normal sejak v0.19.0:
kombinasi gui+trapan boleh berurutan (satu putaran pesan pada
satu waktu), jadi IDE HTML utama + native cadangan satu
binari PE; di Winlator jalurnya dialog lalu native karena
tidak ada WebView2 Runtime.
"""
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
IDE = OYOD / "ide-jowo"
JOWO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil/jowo")

lulus = 0
gagal = []


def cek(nama, kondisi, detail=""):
    global lulus
    if kondisi:
        lulus += 1
        print(f"  ok  {nama}")
    else:
        gagal.append(nama)
        print(f"GAGAL {nama} {detail}")


def waca(rel):
    return (IDE / rel).read_text(encoding="utf-8")


def jalan(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True,
                          timeout=kw.pop("timeout", 300), **kw)


def mesin_elf(p):
    data = p.read_bytes()[:20]
    if data[:4] != b"\x7fELF":
        return None
    return struct.unpack("<H", data[18:20])[0]


def main():
    print(f"IDE: {IDE}\nkompiler: {JOWO}")
    # --- Struktur ---
    for rel in ["inti.jowo", "tampilan.jowo", "src/data.jowo",
                "src/aksi.jowo", "src/kahanan.jowo", "src/logika.jowo",
                "aset/index.html", "aset/gaya.css", "aset/aplikasi.js",
                "README.md", "jowo-editor.desktop", "jowo-icon-256.png"]:
        cek(f"struktur {rel}", (IDE / rel).is_file())

    html = waca("aset/index.html")
    js = waca("aset/aplikasi.js")
    css = waca("aset/gaya.css")
    inti = waca("inti.jowo")
    tampilan = waca("tampilan.jowo")
    aksi = waca("src/aksi.jowo")
    data = waca("src/data.jowo")
    logika = waca("src/logika.jowo")
    kahanan = waca("src/kahanan.jowo")

    # --- Button utama sekali, Bantuan ikon ?, tanpa palsu ---
    for bid, label in [("btn-buka", "Buka"), ("btn-simpen", "Simpan"),
                       ("btn-jalan", "Jalan"), ("btn-bangun", "Bangun")]:
        cek(f"HTML {label} sekali", html.count(f'id="{bid}"') == 1
            and html.count(f"<span>{label}</span>") == 1)
    cek("HTML Bantuan hanya ikon ?",
        html.count('id="btn-bantuan"') == 1 and ">?</button>" in html
        and 'data-perintah="bantuan"' not in html)
    cek("HTML satu button Tema, 5 tema",
        html.count('id="btn-tema"') == 1
        and html.count("pilihan-tema") == 5
        and all(t in html for t in ["Hitam Perak", "Teal Baja",
                "Biru Profesional", "Terang Bersih", "Gelap"]))
    cek("HTML mode Otomatis/Raster/HTML/CSS/Native di Tema",
        html.count("pilihan-mode") == 4
        and all(m in html for m in ["Otomatis", "Raster", "HTML/CSS", "Native"]))
    cek("HTML bawaan Hitam Perak", 'data-tema="hitam-perak"' in html)
    cek("HTML tanpa minimap/AI/Git/Terminal palsu",
        all(x not in html for x in ["minimap", "Minimap", ">AI<",
            ">Git<", ">Terminal<", "terminal"]))
    cek("HTML sidebar Proyek+Struktur, panel Jalan/Masalah/Hansip",
        all(x in html for x in ["PROYEK", "STRUKTUR", 'data-panel="jalan"',
            'data-panel="masalah"', 'data-panel="hansip"', "breadcrumb",
            "bilah-status", "Ctrl+P"]))

    # --- Target picker HTML terlihat sebelum Bangun ditekan ---
    cek("HTML target picker terlihat sesudah Bangun",
        html.count('id="btn-target"') == 1
        and html.count("pilihan-target") == 3
        and html.index('id="btn-bangun"') < html.index('id="btn-target"')
        < html.index('id="btn-tema"')
        and all(t in html for t in ["Linux aarch64", "Linux x86_64",
                "Windows x86_64", "Target: Linux x86_64"]))
    cek("JS target tersimpan via atur_target + Ctrl+P",
        '"atur_target"' in js and "gantiTarget" in js
        and all(c in js for c in ["target-linux-aarch64",
            "target-linux-x86_64", "target-windows-x86_64"]))
    cek("JS panel sementara tidak menimpa pilihan tersimpan",
        "panelKaton" in js
        and "kahanan.panel = true;\n    terapanTampilan();\n    cathetTampilan();"
            not in js)
    cek("JS Batalake sembunyi saat idle",
        "anyariTombolBatalake(); /* Batalake" in js
        and "#btn-batalake[hidden]" in css)
    cek("CSS scroll keluaran panel utuh",
        "overflow-y: auto" in css and "scrollbar-gutter: stable" in css)

    # --- Native: target, toggle terlihat, glyph aman, ukuran ---
    cek("native tombol target + popover 3 pilihan",
        '"tombol_target"' in inti and '"popover_target"' in tampilan
        and all(x in inti for x in ["target_linux_aarch64",
            "target_linux_x86_64", "target_windows_x86_64"])
        and "tandhani_target" in tampilan)
    cek("native toggle Sidebar/Panel terlihat",
        '"tombol_sisih_toggle"' in inti and '"tombol_panel_toggle"' in inti)
    cek("native tanpa glyph tofu chevron/bullet",
        all(g not in tampilan for g in ["›", "●", "○"]))
    cek("native pencarian/breadcrumb tidak terpotong (ukuran eksplisit)",
        'atur_ukuran("isian_golek_global", 280, 34)' in tampilan
        and 'atur_ukuran("breadcrumb", -1, 34)' in tampilan)
    cek("native Ctrl+B/Ctrl+J/Ctrl+P",
        all(x in inti for x in ['"ctrl+b"', '"ctrl+j"', '"ctrl+p"']))
    cek("fallback pesan Indonesia lalu native, panel dipaksa tampil",
        "tampilan native cadangan" in inti
        and "aksi.tampilake_panel(rakit())" in inti
        and "WebView2 Runtime" in inti)
    cek("mode berlaku sesudah restart (disimpan, dibaca saat mulai)",
        "muat_pengaturan" in inti and "mode_tampilan" in kahanan
        and '"otomatis"' in data)

    # --- Logika target: triple nyata, akhiran, catatan modul ---
    cek("triple target nyata CLI",
        all(t in logika for t in ["aarch64-unknown-linux-gnu",
            "x86_64-unknown-linux-gnu", "x86_64-pc-windows-gnu"]))
    cek("akhiran hasil per target",
        all(t in logika for t in ["-linux-aarch64", "-linux-x86_64",
            "-windows-x86_64.exe"]))
    cek("catatan modul per target + Jalan mesin saat ini",
        "cathetan_target" in logika and "cathetan_jalan" in logika
        and "tidak dijalankan di mesin ini" in logika
        and "webkit tidak tersedia di Windows" in logika
        and "webview2 hanya untuk Windows" in logika)
    cek("target tersimpan di pengaturan",
        "target=" in data and "target_bangun" in kahanan
        and "atur_target_editor" in aksi)
    cek("Bangun native+HTML memakai triple target terpilih",
        "triple_target(salinan(k.target_bangun))" in aksi
        and "triple_target(salinan(target_bangun))" in inti
        and "dalan_binari_target" in aksi and "dalan_binari_target" in inti)

    # --- v0.19.1: performa + Otomatis cerdas ---
    # Versi dinamis (tahan bump rilis berikutnya): versi editor
    # di data.jowo, aplikasi.js, dan pill HTML wajib sama persis
    # satu sama lain DAN sama dengan versi sumber kompiler
    # (modul.versi_kompiler() di kompiler/modul.jowo, sumber versi tunggal sejak v0.45.0). Bump yang lupa salah
    # satu tempat tetap gagal, tanpa mengunci nomor rilis di uji.
    # JOWO_VERSI_DIKAREPAKE mengunci persis untuk rilis.
    def _versi(pola, teks):
        m = re.search(pola, teks)
        return m.group(1) if m else ""
    v_kompiler = _versi(
        r'fungsi versi_kompiler\(\) -> tulisan:\s*\n\s*mbalekake '
        r'"(\d+\.\d+\.\d+)"',
        (OYOD / "kompiler/modul.jowo").read_text(encoding="utf-8"))
    v_data = _versi(r'fungsi versi\(\) -> tulisan:\s*\n\s*'
                    r'mbalekake "(\d+\.\d+\.\d+)"', data)
    v_js = _versi(r'versi:\s*"(\d+\.\d+\.\d+)"', js)
    v_html = _versi(r'id="pill-versi">v(\d+\.\d+\.\d+)<', html)
    dikarepake = os.environ.get("JOWO_VERSI_DIKAREPAKE", "")
    cek("versi fungsional editor padha karo versi sumber kompiler"
        + (f" persis {dikarepake}" if dikarepake else ""),
        bool(v_kompiler)
        and v_data == v_js == v_html == v_kompiler
        and (not dikarepake or v_kompiler == dikarepake),
        f"kompiler={v_kompiler!r} data={v_data!r} js={v_js!r} "
        f"html={v_html!r} dikarepake={dikarepake!r}")
    kata17 = ["tetep", "publik", "modul", "makro", "bebaya", "njaba",
              "ngasilake", "coba", "gabungan", "paket", "gawan", "ngendi",
              "dhewe", "tandha", "abstrak", "warisan", "aman"]
    cek("pewarnaan 17 kata v0.21.0", all(f'"{w}"' in js for w in kata17))
    logika = (IDE / "src/logika.jowo").read_text()
    cek("struktur 17 kata v0.21.0",
        "tandha_struktur_ing_wiwitan" in logika
        and all(f'"{w}"' in logika for w in
                ["modul", "makro", "gabungan", "tetep", "publik",
                 "aman", "bebaya", "warisan", "abstrak"]))
    cek("CSS tanpa will-change", "will-change" not in css)
    cek("status mode aktif HTML+native tanpa button duplikat",
        'id="status-mode"' in html and '"mode_status"' in tampilan
        and html.count('id="btn-tema"') == 1)
    cek("Otomatis cerdas: putusan murni + alasan Indonesia",
        "putusan_mode" in logika and "proot_terdeteksi" in logika
        and "ram_total_kb" in logika and "4194304" in logika
        and "mode_aktif_saiki" in inti and "sebab_html = alasan_mode" in inti)
    cek("native debounce 230ms + breadcrumb struktur tersimpan",
        "gui.saben(\"priksa_semua\", 230" in inti
        and "anyarake_warna_struktur" in aksi
        and "fungsi_ing_baris(isi" not in aksi)
    cek("JS hemat: masalah hanya berubah, simpan tak kotor dilewati",
        "masalah_owah" in js and "if (!tab.kotor && tab.dalan && !minangka)" in js
        and "tandhaniAsilAktif" in js)
    webkit = (OYOD / "pustaka/webkit/asli.jowo").read_text(encoding="utf-8")
    cek("jembatan trapan tanpa parse/serialisasi ulang",
        "wk_json_objek_mentah" in webkit and "wk_json_galat_wangsulan" in webkit
        and "data_json = wk_json_tulis" not in webkit)
    data_asli = (OYOD / "pustaka/data/asli.jowo").read_text(encoding="utf-8")
    cek("JSON jalur cepat string tanpa escape",
        "jalur cepat" in data_asli.lower() or "potong_tulisan(t, i, pindai)" in data_asli)
    # --- Anti-beku P0/P1 v0.19.1 ---
    gui_asli = (OYOD / "pustaka/gui/asli.jowo").read_text(encoding="utf-8")
    gui_win = (OYOD / "pustaka/gui/asli_windows.jowo").read_text(encoding="utf-8")
    sistem_lawas = (OYOD / "pustaka/lawas/proses.jowo").read_text(encoding="utf-8")
    cek("anti-beku crash trapan banner+reload+fallback",
        "wk_handler_crash_muat_maneh" in webkit and "muat(mlebu, 512)" in webkit
        and "panel_crash_trapan" in webkit and "mati dua kali" in webkit)
    cek("anti-beku penanda mode-aman otomatis/manual",
        "editor-mode-aman.txt" in data and "ana_penanda_mode_aman" in inti
        and "siyap_html" in inti and "siyap_html" in js
        and "Mode aman" in inti)
    cek("anti-beku native cap 120k + debounce 600ms + kotor gendera",
        "120000" in gui_asli and "120000" in gui_win
        and "saiki - k.owah_wektu < 600" in aksi
        and "tab_kotor" in aksi and "wis_owah_persis" in aksi)
    cek("anti-beku Ctrl+P symlink/skip/cache/wates",
        "jinising_dalan" in logika and "wadhah_abot" in logika
        and "daftar_berkas_proyek" in logika and "saring_berkas" in aksi
        and "isi_wadhah_wates" in sistem_lawas)
    cek("anti-beku poll weton offset",
        "weton_latar_potongan" in sistem_lawas
        and "piranti_weton_offset" in aksi and "h_weton_offset" in inti)

    if not JOWO.is_file():
        cek("kompiler tersedia", False, f"tidak ada: {JOWO}")
        return ringkesan()

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        # --- Unit logika target lewat program Jowo nyata ---
        unit = td / "unit.jowo"
        unit.write_text(
            f'nganggo "{IDE}/src/logika.jowo" dadi logika\n'
            'nulis logika.dalan_binari_target("/tmp/program.jowo", "linux-aarch64")\n'
            'nulis logika.dalan_binari_target("/tmp/program.jowo", "linux-x86_64")\n'
            'nulis logika.dalan_binari_target("/tmp/program.jowo", "windows-x86_64")\n'
            'nulis logika.target_saka_lawas("x86_64-pc-windows-gnu")\n'
            'nulis logika.cathetan_target("nganggo webkit\\nnulis 1\\n", "windows-x86_64")\n'
            'nulis logika.cathetan_jalan("windows-x86_64")\n')
        r = jalan([str(JOWO), str(unit)])
        cek("unit dalan_binari_target/cathetan",
            r.returncode == 0
            and "/tmp/program-linux-aarch64" in r.stdout
            and "/tmp/program-linux-x86_64" in r.stdout
            and "/tmp/program-windows-x86_64.exe" in r.stdout
            and "webkit tidak tersedia di Windows" in r.stdout,
            r.stdout + r.stderr)

        # --- Unit putusan Otomatis cerdas (tabel) ---
        unit_mode = td / "unit_mode.jowo"
        unit_mode.write_text(
            f'nganggo "{IDE}/src/logika.jowo" dadi logika\n'
            'nulis logika.putusan_mode("otomatis", salah, bener, bener, 8388608).0\n'
            'nulis logika.putusan_mode("otomatis", salah, salah, salah, 2097152).0\n'
            'nulis logika.putusan_mode("otomatis", salah, salah, salah, 8388608).0\n'
            'nulis logika.putusan_mode("otomatis", bener, salah, salah, 0).0\n'
            'nulis logika.putusan_mode("otomatis", salah, bener, salah, 0).0\n'
            'nulis logika.putusan_mode("otomatis", salah, bener, salah, 8388608).0\n'
            'nulis logika.putusan_mode("html", salah, bener, bener, 2097152).0\n'
            'nulis logika.putusan_mode("native", salah, salah, salah, 8388608).0\n')
        r = jalan([str(JOWO), str(unit_mode)])
        cek("unit putusan Otomatis tabel",
            r.returncode == 0
            and r.stdout.split() == ["raster", "raster", "raster", "raster",
                                     "raster", "raster", "raster", "native"],
            r.stdout + r.stderr)

        # --- JSON string 16k/32k linear (regresi kuadratik) ---
        unit_json = td / "unit_json.jowo"
        unit_json.write_text(
            'nganggo data\n'
            'kanggo ukuran ing [16000, 32000]:\n'
            '    iki isi = ""\n'
            '    nalika dawa(isi) < ukuran:\n'
            '        isi = isi + "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"\n'
            '    isi = potong_tulisan(isi, 0, ukuran)\n'
            '    iki teks = "{\\"isi\\":\\"" + isi + "\\"}"\n'
            '    cocogake data.json_urai(teks):\n'
            '        Kasil(v):\n'
            '            cocogake data.json_dadi_tulisan(v):\n'
            '                Kasil(w):\n'
            '                    nulis(ukuran, dawa(w), w == teks)\n'
            '                Kliru(p2):\n'
            '                    nulis(p2)\n'
            '        Kliru(pesen):\n'
            '            nulis(pesen)\n')
        wiwit = time.monotonic()
        r = jalan([str(JOWO), str(unit_json)], timeout=120)
        suwene = time.monotonic() - wiwit
        cek("JSON 16k/32k benar dan linear (<20 dtk total)",
            r.returncode == 0 and "(16000, 16010, true)" in r.stdout
            and "(32000, 32010, true)" in r.stdout and suwene < 20,
            f"{suwene:.1f}dtk " + r.stdout + r.stderr)

        # --- Pengaturan: tema/mode/target roundtrip ---
        home = td / "home"
        home.mkdir()
        atur = td / "atur.jowo"
        atur.write_text(
            f'nganggo "{IDE}/src/data.jowo" dadi data_editor\n'
            'data_editor.simpen_pengaturan("teal-baja", "native", salah, bener, "/tmp/proyek", "/tmp/proyek/inti.jowo", "windows-x86_64")\n'
            'iki p = data_editor.muat_pengaturan()\n'
            'nulis p.0, p.1, p.6\n')
        env = dict(os.environ, HOME=str(home))
        env.pop("XDG_CONFIG_HOME", None)
        r = jalan([str(JOWO), str(atur)], env=env)
        berkas_atur = home / ".config/jowo/editor-pengaturan.txt"
        cek("pengaturan tema/mode/target tersimpan+terbaca",
            r.returncode == 0 and "teal-baja native windows-x86_64" in r.stdout
            and berkas_atur.is_file()
            and "target=windows-x86_64" in berkas_atur.read_text(),
            r.stdout + r.stderr)

        # --- Bangun tiga target: format binari benar ---
        prog = td / "program.jowo"
        prog.write_text('nulis "Halo target"\n')
        target_uji = [
            ("linux-aarch64", "aarch64-unknown-linux-gnu",
             "program-linux-aarch64", 183),
            ("linux-x86_64", "x86_64-unknown-linux-gnu",
             "program-linux-x86_64", 62),
            ("windows-x86_64", "x86_64-pc-windows-gnu",
             "program-windows-x86_64.exe", None),
        ]
        for nama, triple, hasil, mesin in target_uji:
            metu = td / hasil
            r = jalan([str(JOWO), "--backend=asli", "--target", triple,
                       str(prog), "-o", str(metu)])
            if mesin is not None:
                ok = r.returncode == 0 and mesin_elf(metu) == mesin
            else:
                ok = (r.returncode == 0 and metu.is_file()
                      and metu.read_bytes()[:2] == b"MZ")
            cek(f"Bangun {nama} format benar ({hasil})", ok,
                r.stdout + r.stderr)
        r = jalan([str(td / "program-linux-x86_64")])
        cek("hasil Linux x86_64 jalan", "Halo target" in r.stdout)

        # --- Modul tak tersedia per target ditolak CLI ---
        for modul, triple, pesan in [
                ("webkit", "x86_64-pc-windows-gnu", "webkit"),
                ("webview2", "x86_64-unknown-linux-gnu", "webview2")]:
            sumber = td / f"mod_{modul}.jowo"
            sumber.write_text(f"nganggo {modul}\nnulis 1\n")
            r = jalan([str(JOWO), "--backend=asli", "--target", triple,
                       str(sumber), "-o", str(td / f"mod_{modul}")])
            cek(f"modul {modul} ditolak target {triple}",
                r.returncode != 0 and pesan in (r.stdout + r.stderr),
                r.stdout + r.stderr)

        # --- Kompile IDE Linux x86_64 + aarch64 ---
        editor = td / "jowo-editor"
        r = jalan([str(JOWO), "--backend=asli", str(IDE / "inti.jowo"),
                   "-o", str(editor)], cwd=IDE)
        cek("kompile IDE Linux x86_64", r.returncode == 0
            and mesin_elf(editor) == 62, r.stdout + r.stderr)
        editor_arm = td / "jowo-editor-aarch64"
        r = jalan([str(JOWO), "--backend=asli", "--target",
                   "aarch64-unknown-linux-gnu", str(IDE / "inti.jowo"),
                   "-o", str(editor_arm)], cwd=IDE)
        cek("kompile IDE Linux aarch64", r.returncode == 0
            and mesin_elf(editor_arm) == 183, r.stdout + r.stderr)

        # --- Kompile IDE Windows (gui+trapan berurutan v0.19.0) ---
        editor_exe = td / "jowo-editor.exe"
        r = jalan([str(JOWO), "--backend=asli", "--target",
                   "x86_64-pc-windows-gnu", str(IDE / "inti.jowo"),
                   "-o", str(editor_exe)], cwd=IDE)
        cek("kompile IDE Windows x86_64 (gui+trapan berurutan)",
            r.returncode == 0 and editor_exe.is_file()
            and editor_exe.read_bytes()[:2] == b"MZ"
            and (td / "WebView2Loader.dll").is_file(),
            (r.stdout + r.stderr).strip()[:300])

        # --- Smoke Xvfb native + fallback HTML ---
        if shutil.which("Xvfb") and editor.is_file():
            shutil.copytree(IDE / "aset", td / "aset")
            for mode in ["native", "html"]:
                home2 = td / f"home-{mode}"
                cfg = home2 / ".config/jowo"
                cfg.mkdir(parents=True)
                (cfg / "editor-pengaturan.txt").write_text(
                    f"gaya=hitam-perak\nmode={mode}\nsisih=1\npanel=0\n"
                    "target=linux-aarch64\n")
                env = dict(os.environ, HOME=str(home2))
                env.pop("XDG_CONFIG_HOME", None)
                p = subprocess.Popen(
                    ["xvfb-run", "-a", "-s", "-screen 0 1280x800x24",
                     str(editor), str(IDE / "inti.jowo")],
                    cwd=IDE, env=env, stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, text=True)
                time.sleep(7)
                hidup = p.poll() is None
                if hidup:
                    p.terminate()
                    try:
                        p.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        p.kill()
                cek(f"smoke Xvfb mode {mode} hidup (fallback bila perlu)",
                    hidup)
        else:
            print("LEWATI smoke Xvfb: Xvfb/editor tidak ada")

    return ringkesan()


def ringkesan():
    print(f"\nIDE v0.21.0: {lulus} lulus, {len(gagal)} gagal")
    for g in gagal:
        print(f"  GAGAL: {g}")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
