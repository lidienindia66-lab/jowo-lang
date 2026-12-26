#!/usr/bin/env python3
"""Satu perintah uji regresi penuh Jowo v0.34.0 (nol Rust).

Jalankan: python3 uji/kabeh.py [--dhaptar] [--wates DETIK]
          [--jowo PATH] [nama...]

Binari utama adalah binari Jowo hasil bootstrap: dari --jowo,
env JOWO_BIN/JOWO, atau bawaan asil/jowo di akar repo. kabeh.py
TIDAK membangun kompiler dengan Cargo, TIDAK memakai oracle Rust,
dan TIDAK memasang symlink jowo-rust: --backend=rust/--rust/
backend = rust adalah galat migrasi sejak v0.34.0 dan suite
memeriksanya sebagai galat, bukan jalur hidup.

Semua suite dijalankan dengan PATH jebakan: rustc, cargo, dan
jowo-rust palsu di awal PATH mencatat panggilan lalu gagal, dan
~/.cargo/bin dibuang dari PATH warisan. Jadi suite yang diam-diam
memanggil Rust akan gagal terlihat, bukan lulus diam-diam.
Binari utama diteruskan ke semua suite lewat env JOWO dan
JOWO_BIN. jowo-ngarep dikompile sekali dari binari utama
(kompiler/ngarep.jowo) untuk suite yang memerlukannya lewat
JOWO_NGAREP (lifetime/closure/drop/trapan/keamanan).

Diferensial oracle/rustc bersifat opsional berlabel: hanya jalan
bila pengguna menyediakan JOWO_ORACLE (dan RUSTC untuk
diferensial_rustc) secara eksplisit; tanpa itu suite tersebut
melewati dirinya berlabel dan bukan prasyarat rilis.

Nama di argumen (misalnya `python3 uji/kabeh.py proyek typeck`)
hanya menjalankan suite yang namanya mengandung kata itu.
--dhaptar menunjukkan daftar + prasyarat tanpa menjalankan
apa pun (boleh tanpa binari). --wates mengubah batas waktu tiap
suite (bawaan 900 detik); yang melewati dianggap gagal.

Suite usang editor_e2e.py, editor_tema_kaca_perak_e2e.py, dan
editor_windows_e2e.py (IDE v0.18.2) tidak didaftarkan dan tidak
dimasukkan lagi oleh pemilih *_e2e.py lain (lihat USANG).

Keluar 0 hanya bila tidak ada yang gagal; keluar 1 bila ada yang
gagal atau binari utama tidak ada; keluar 2 bila argumen salah.
Dilewati tidak membuat gagal — tetapi bacalah sebabnya, karena di
mesin tanpa WebKit yang diuji memang lebih sedikit. Bukti di sini
adalah VM/qemu/Wine, bukan HP/Winlator/PC.
"""
import importlib.util
import os
import select
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent


def golek_jowo_utama(argumen_jowo=None):
    """Binari Jowo bootstrap: --jowo, JOWO_BIN, JOWO, asil/jowo."""
    calon = (argumen_jowo or os.environ.get("JOWO_BIN")
             or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
    return Path(calon).expanduser().resolve()


def path_tanpa_cargo():
    """PATH warisan tanpa ~/.cargo/bin (nol Rust)."""
    cargo_bin = str(Path.home() / ".cargo" / "bin")
    bageyan = [p for p in os.environ.get("PATH", "").split(os.pathsep)
               if p and Path(p).expanduser() != Path(cargo_bin)]
    return os.pathsep.join(bageyan)


ENV = dict(os.environ, PATH=path_tanpa_cargo())
# Oracle/rustc opsional eksplisit hanya diteruskan bila pengguna
# menyediakannya; selain itu dibuang supaya tidak ada deteksi
# otomatis oracle dari sisa binari lama.
ORACLE_EKSPLISIT = os.environ.get("JOWO_ORACLE")
RUSTC_EKSPLISIT = os.environ.get("RUSTC")
WADHAH_PUSTAKA = ("/usr/lib", "/usr/lib64", "/lib", "/lib64",
                  "/usr/lib/x86_64-linux-gnu", "/lib/x86_64-linux-gnu",
                  "/usr/lib/aarch64-linux-gnu", "/lib/aarch64-linux-gnu")


# Prasyarat: saben fungsi mbalekake None yen ana, utawa sebab dilewati.
def alat(jeneng):
    return lambda: None if shutil.which(jeneng, path=ENV["PATH"]) else f"alat {jeneng} ora ana ing PATH"


def siji_saka(*jeneng):
    return lambda: (None if any(shutil.which(j, path=ENV["PATH"]) for j in jeneng)
                    else f"ora ana siji-sijia saka {'/'.join(jeneng)} ing PATH")


def pustaka(soname):
    def priksa():
        if any((Path(d) / soname).exists() for d in WADHAH_PUSTAKA):
            return None
        try:
            weton = subprocess.run(["ldconfig", "-p"], capture_output=True, text=True).stdout
            if any(b.strip().startswith(soname) for b in weton.splitlines()):
                return None
        except OSError:
            pass
        return f"pustaka {soname} ora ana ing mesin iki"
    return priksa


def modul_python(jeneng):
    return lambda: None if importlib.util.find_spec(jeneng) else f"modul Python {jeneng} ora ana"


def gtk_yen_xvfb():
    """serbaguna nglewati pandeleng dhewe tanpa Xvfb, nanging yen Xvfb
    ana dheweke ngompile GUI — tanpa GTK3 kuwi gagal linker, dudu
    regresi. Tanpa Xvfb rangkaian isih migunani, dadi ora dilewati."""
    if not shutil.which("xvfb-run", path=ENV["PATH"]):
        return None
    return pustaka("libgtk-3.so.0")()


WEBKIT = [pustaka("libwebkit2gtk-4.1.so.0"), pustaka("libgtk-3.so.0")]
LAYANAN = [pustaka(s) for s in ("libssl.so.3", "libcrypto.so.3",
                                "libsqlite3.so.0", "libargon2.so.1")]

# (berkas, prasyarat). Urutan: sing cepet lan dhasar dhisik, WebKit keri.
DHAPTAR = [
    ("jowo_rename_e2e.py", []),              # Jowo v0.2.0: rename final, .jowo, panolakan lawas, migrasi
    ("windows_e2e.py", []),                  # Jowo v0.2.0 Windows/Win32; nglewati dhewe tanpa mingw/Wine/Xvfb
    ("windows_proses_e2e.py", []),  # v0.1.5 dalan/proses/editor non-GUI; Linux tansah, Windows nglewati dhewe tanpa mingw/Wine
    ("deteksi_host.py", []),                    # host/target mekanisme Jowo + jebakan rustc/cargo
    ("tembung_kunci_e2e.py", []),                # iki/fungsi, galat lawas, migrasi
    ("contoh_kata_e2e.py", []),                 # v0.20.0 contoh 57 kata khusus (57 aktif/kontekstual + 0 cadangan), komentar Indonesia
    ("kata17_v0200_e2e.py", []),                # v0.20.0 17 kata kontekstual: semantik, Bosok, nama lama, paket lokal, target
    ("mandheg_terusake_e2e.py", []),            # v0.18.4 mandheg/terusake kontekstual: perulangan terdalam, Bosok di luar, nama lama
    ("proyek_e2e.py", []),
    ("cli_e2e.py", []),                     # native/WebKit dilewati dhewe yen pustakane ora ana
    ("bootstrap_e2e.py", []),
    ("bita_e2e.py", []),                   # v0.25.0 bita mentah; izin mudhun nobody yen root
    ("typeck_e2e.py", []),
    ("ownership_e2e.py", []),               # NLL, reborrow, two-phase, pindhah
    ("hansip_e2e.py", []),                  # Hansip: Bosok, jowo hansip, galat migrasi flag lama, jebakan rustc/cargo
    ("cache_css_e2e.py", []),               # v0.1.2 cache awak gaya CSS: baseline bita v0.1.1, bebarengan, wates
    ("fitur_rust_e2e.py", []),  # nama berkas riwayat; isinya fitur backend asli + jebakan RUSTC
    ("umum_watak_e2e.py", []),              # umum/watak fase 2
    ("bebarengan_e2e.py", []),              # async inti + galat migrasi ulir, TCP 127.0.0.1 port 0
    ("fondasi_e2e.py", LAYANAN),                # uga ngompile layanan SQLite
    ("backend_e2e.py", []),                     # binarine dikompile kabeh.py
    ("serbaguna_e2e.py", [gtk_yen_xvfb]),       # ffmpeg/Xvfb dilewati dhewe
    ("web_e2e.py", [siji_saka("node", "bun")]),
    ("gawan_e2e.py", []),                     # web/media dilewati dhewe tanpa Node/ffmpeg
    ("layanan_e2e.py", [alat("openssl"), *LAYANAN]),
    ("layanan_jowo_e2e.py", [alat("openssl"), *LAYANAN]),
    ("layanan_portabel_e2e.py", [alat("openssl"), *LAYANAN]),  # v0.3.0 kripto/WebSocket/OAuth2 portabel
    ("backend_asli_e2e.py", []),  # v0.3.0 Tahap 1A backend asli tanpa rustc
    ("backend_pe_e2e.py", []),  # v0.5.0 backend asli Windows PE tanpa rustc; nglewati dhewe tanpa Wine
    ("ffi_e2e.py", []),  # Tahap 2 FFI C-ABI/ELF dinamis/callback/SQLite/GTK/RSS; GTK dilewati dhewe tanpa Xvfb
    ("fuzz_kompiler.py", []),                   # deterministik, tanpa prasyarat khusus
    ("pengerasan_e2e.py", [alat("openssl"), *LAYANAN]),
    ("server_publik_e2e.py", []),  # v0.21.0 epoll/worker/DNS/IPv6/streaming/backpressure/draining loopback VM
    ("produksi_server_e2e.py", []),  # v0.23.0 terus-sambung/mandheg/unggahan/beban; TLS dilewati dhewe
    ("situs_skrip_e2e.py", [alat("openssl"), *LAYANAN]),  # v0.23.0 mode scripting jowo layani: routing berkas/cithakan/sesi/CSRF/unggahan/cache/reload dev-produksi/h2c/TLS berkas loopback VM; # binari utama bootstrap saka kabeh liwat JOWO_BIN
    ("cithakan_rencana_e2e.py", []),  # v0.27.0 rencana render .cithakan web: kompile_teks/berkas snapshot, galat cabang mati nalika kompile, traversal ditolak; # binari utama bootstrap saka kabeh liwat JOWO
    ("optimasi_struktur_028_e2e.py", []),  # v0.28.0 handler/struktur: alokasi/dhaptar/peta/tulisan/fib, COW/drop, target aarch64/Windows; # binari utama bootstrap saka kabeh
    ("postgres_e2e.py", LAYANAN),               # SQLite tanpa libpq tansah; server/libpq dilewati dhewe yen ora ana
    ("contoh_produksi_e2e.py", []),  # conto lokal tansah; PostgreSQL dilewati dhewe tanpa pustaka/server
    ("gui_tab_grafik_e2e.py", [alat("Xvfb"), alat("ffmpeg"), modul_python("PIL"),
                               pustaka("libgtk-3.so.0"), pustaka("libcairo.so.2")]),
    ("json_tanggal_unicode_e2e.py", []),  # json/tanggal/unicode v0.19.0, mung std+libc
    ("tahap3a_e2e.py", []),  # v0.6.0 Tahap 3A data/JSON/tanggal/Unicode backend asli; Wine/qemu dilewati dhewe yen ora ana
    ("tahap3b_e2e.py", []),  # v0.7.0 Tahap 3B sistem/proses/media backend asli; ffmpeg/Wine/qemu dilewati dhewe yen ora ana
    ("tahap3c_e2e.py", []),  # v0.8.0 Tahap 3C web/HTTP/TCP/ts_ backend asli; Node/Bun/Wine/qemu dilewati dhewe yen ora ana
    ("tahap3d_e2e.py", []),  # v0.9.0 Tahap 3D layanan backend asli; PostgreSQL/Wine/qemu dilewati dhewe yen ora ana
    ("tahap3e_e2e.py", []),  # v0.10.0 Tahap 3E gui/webkit/webview2 backend asli; Xvfb/Wine/WebKit dilewati dhewe yen ora ana
    ("tahap4a_e2e.py", []),  # Tahap 4A front-end Jowo (ngarep); diferensial oracle opsional berlabel
    ("tahap4b_e2e.py", []),  # Tahap 4B Hansip/typeck Jowo (ngarep); diferensial oracle opsional berlabel
    ("tahap4c_e2e.py", []),  # Tahap 4C backend ELF/PE Jowo + bootstrap; Wine/qemu dilewati dhewe yen ora ana
    ("tahap4d_e2e.py", []),  # Tahap 4D CLI Jowo bootstrap; galat migrasi flag lama, PATH jebakan, bootstrap gen berikutnya
    ("tahap5_e2e.py", []),  # v0.15.0 optimasi kecepatan kompiler; semantik literal COW/bit/trap/cache/rapikake ora owah, smoke kecepatan longgar
    ("aarch64_trampolin_e2e.py", []),  # v0.15.1 regresi SIGBUS editor aarch64: epilog trampolin varian add sp,#80
    ("optimasi_kompiler_e2e.py", []),  # v0.16.0 parse malas runtime/pustaka, rumus puteran akumulator, busak kunci heap; # binari utama bootstrap saka kabeh
    ("optimasi_mesin_e2e.py", []),  # v0.16.0 peephole pola multi-op x86_64+aarch64, FFI variadic pecahan32; # binari utama bootstrap saka kabeh liwat env JOWO_BIN
    ("optimasi_ngarep_e2e.py", []),  # v0.16.0 front-end/Hansip luwih cepet, semantik galat tetep; # binari utama bootstrap saka kabeh liwat env JOWO
    ("optimasi_peta_e2e.py", []),  # v0.16.0 indeks hash peta, urutan/layout tetep; # binari utama bootstrap saka kabeh
    ("lifetime_mir_e2e.py", []),  # v0.17.0 lifetime bernama/elision/outlives/variansi + MIR intra-pernyataan; binari utama + JOWO_NGAREP saka kabeh
    ("closure_async_send_sync_e2e.py", []),  # v0.17.0 kelas Fn/FnMut/FnOnce, nyekel(...), async lifetime, BisaBareng, galat migrasi ulir; binari utama + JOWO_NGAREP saka kabeh
    ("drop_interior_e2e.py", []),  # v0.17.0 Pungkasan/drop order, kothak/owah_njero/kunci_waca/tandha_atom; binari utama + JOWO_NGAREP saka kabeh
    ("optimasi_runtime_017_e2e.py", []),  # dead stripping + dalan cepet runtime; binari utama bootstrap saka kabeh
    ("diferensial_rustc_e2e.py", []),  # diferensial Hansip lawan rustc OPSIONAL: dilewati berlabel tanpa JOWO_ORACLE+RUSTC eksplisit
    ("modul_ringkas_e2e.py", []),  # v0.22.0 pitu modul utama; GTK/layanan/WebKit dilewati dhewe
    ("struktur_pustaka_e2e.py", []),  # paket pustaka; Hansip + kompile backend asli, tanpa pustaka sistem
    ("njero_e2e.py", []),  # tahap 1 v0.1.4 fungsi njero/komponen/native; GTK/WebKit/mingw/Xvfb dilewati dhewe
    ("webview2_e2e.py", []),  # tahap 2 v0.1.4 WebView2 Windows; cross/Wine/Xvfb dilewati dhewe, mock dudu WebView2
    ("gui_lengkap_e2e.py", [alat("Xvfb"), alat("ffmpeg"), modul_python("PIL"),
                               pustaka("libgtk-3.so.0"), pustaka("libcairo.so.2")]),  # v0.24.0 GUI lengkap + proses latar + conto galeri_gui
    ("ide_jowo_0210_e2e.py", []),  # v0.21.0 IDE Hitam Perak + sintaks 17 kata: struktur inti/tampilan/src/aset, mode Otomatis|HTML/CSS|Native, 5 tema, target Bangun; bageyan Xvfb dilewati dhewe mawa label
    ("gui_windows_editor_e2e.py", []),  # v0.1.5 inti GUI Win32 editor; nglewati dhewe tanpa mingw/Wine/Xvfb/ffmpeg/PIL
    ("hex_editor_e2e.py", [alat("Xvfb"), alat("ffmpeg"), modul_python("PIL"),
                           pustaka("libgtk-3.so.0"), pustaka("libcairo.so.2")]),  # v0.25.0 editor heksa conto/hex_editor, XTEST tenan
    ("webkit_e2e.py", [alat("xvfb-run"), *WEBKIT]),
    ("webkit_unduhan_e2e.py", [alat("xvfb-run"), *WEBKIT]),
    ("webkit_tls_e2e.py", [alat("xvfb-run"), alat("openssl"), *WEBKIT]),
    ("webkit_pangaturan_e2e.py", [alat("xvfb-run"), alat("ffmpeg"), *WEBKIT]),
    ("webkit_gaya_e2e.py", [alat("Xvfb"), alat("ffmpeg"), modul_python("PIL"), *WEBKIT]),
    ("webkit_tampilan_e2e.py", [alat("Xvfb"), alat("ffmpeg"), modul_python("PIL"), *WEBKIT]),
    ("webkit_piranti_e2e.py", [alat("Xvfb"), alat("ffmpeg"), alat("openssl"),
                               modul_python("PIL"), *WEBKIT]),
    ("webkit_trapan_e2e.py", [alat("Xvfb"), alat("ffmpeg"), modul_python("PIL"), *WEBKIT]),
    ("trapan_e2e.py", [alat("Xvfb"), alat("ffmpeg"), modul_python("PIL"), *WEBKIT]),  # modul trapan lintas platform; binari utama + JOWO_NGAREP, Windows/Wine/mock nglewati dhewe mawa label
]


# Suite usang: ngunci IDE v0.18.2 glossy/minimap, diganti
# ide_jowo_0191_e2e.py wiwit v0.19.0. Ora oleh mlebu maneh liwat
# pamilih *_e2e.py liyane ing rangkaian().
USANG = {"editor_e2e.py", "editor_tema_kaca_perak_e2e.py",
         "editor_windows_e2e.py"}


def rangkaian():
    kadhaptar = {berkas for berkas, _ in DHAPTAR}
    liyane = sorted(b.name for b in (OYOD / "uji").glob("*_e2e.py")
                    if b.name not in kadhaptar and b.name not in USANG)
    return DHAPTAR + [(berkas, []) for berkas in liyane]


def sebab_dilewati(berkas, prasyarat):
    if not (OYOD / "uji" / berkas).is_file():
        return "berkas durung ana"
    sebab = [s for s in (p() for p in prasyarat) if s]
    return "; ".join(sebab) if sebab else None


# Suite yang memerlukan jowo-ngarep (pemeriksaan Hansip kedua
# lewat kompiler/ngarep.jowo yang dikompile binari utama).
PERLU_NGAREP = {"lifetime_mir_e2e.py",
                "closure_async_send_sync_e2e.py",
                "drop_interior_e2e.py",
                "trapan_e2e.py",
                "keamanan_hansip_ffi_033_e2e.py"}

# Suite diferensial opsional: oracle hanya bila disediakan
# eksplisit lewat JOWO_ORACLE (dan RUSTC untuk diferensial_rustc).
SUITE_ORACLE_OPSIONAL = {"diferensial_rustc_e2e.py",
                         "tahap4a_e2e.py", "tahap4b_e2e.py",
                         "keamanan_hansip_ffi_033_e2e.py"}


def gawe_jebakan(wadhah):
    """PATH jebakan rustc/cargo/jowo-rust: mencatat lalu gagal.

    Mengembalikan (folder_jebakan, berkas_log). Suite yang diam-diam
    memanggil Rust akan gagal terlihat dan tercatat di log.
    """
    folder = Path(wadhah) / "jebakan-rust"
    folder.mkdir()
    log = Path(wadhah) / "jebakan-rust.log"
    for jeneng in ("rustc", "cargo", "jowo-rust"):
        skrip = folder / jeneng
        skrip.write_text(
            "#!/bin/sh\n"
            f"echo \"{jeneng} dipanggil: $*\" >> \"{log}\"\n"
            f"echo \"jebakan kabeh: {jeneng} tidak boleh dipanggil "
            "pada Jowo v0.34.0 (nol Rust)\" >&2\n"
            "exit 99\n", encoding="utf-8")
        skrip.chmod(0o755)
    return folder, log


def bangun_ngarep(wadhah, jowo_utama, env, wates):
    """Kompile jowo-ngarep sekali dari binari utama bootstrap.

    Mengembalikan (jalur_ngarep, None) atau (None, sebab_gagal).
    Gagal mengompile ngarep adalah GAGAL sungguhan untuk suite yang
    memerlukannya, bukan dilewati diam-diam.
    """
    ngarep = Path(wadhah) / "jowo-ngarep"
    print("=== kompile jowo-ngarep dari binari utama bootstrap "
          "(kompiler/ngarep.jowo)")
    try:
        r = subprocess.run([str(jowo_utama), "--backend=asli",
                            str(OYOD / "kompiler" / "ngarep.jowo"),
                            "-o", str(ngarep)],
                           cwd=OYOD, env=env, capture_output=True,
                           text=True, timeout=max(wates, 300))
    except subprocess.TimeoutExpired:
        return None, "mengompile jowo-ngarep melewati batas waktu"
    if r.returncode != 0 or not ngarep.is_file():
        print(r.stdout + r.stderr)
        return None, "jowo-ngarep tidak bisa dikompile dari binari utama"
    return ngarep, None


def lakokake(prentah, wates, env=None):
    """Lakokake, wetone mili langsung (rangkaian WebKit suwe), lan baris
    LEWATI dikumpulake kanggo ringkesan. Mbalekake (kode, baris_lewati)."""
    proses = subprocess.Popen(prentah, cwd=OYOD, env=env or ENV,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    lewati, wiwit, sisa = [], time.monotonic(), b""
    # select, dudu maca baris biyasa: rangkaian sing nggantung meneng
    # (ora nulis apa-apa) uga kudu kena wates.
    while True:
        isih = wates - (time.monotonic() - wiwit)
        if isih <= 0:
            proses.kill(); proses.wait()
            print(f"kabeh: ngliwati wates {wates} detik, dipateni")
            return None, lewati
        siap, _, _ = select.select([proses.stdout], [], [], min(isih, 1.0))
        if not siap:
            if proses.poll() is not None:
                break
            continue
        potongan = os.read(proses.stdout.fileno(), 65536)
        if not potongan:
            break
        sys.stdout.write(potongan.decode("utf-8", "replace")); sys.stdout.flush()
        sisa += potongan
        *baris_baris, sisa = sisa.split(b"\n")
        lewati += [b.decode("utf-8", "replace").strip()
                   for b in baris_baris if b"LEWATI" in b]
    # Wetone wis tutup, nanging prosese bisa isih nggantung: tetep wates.
    try:
        return proses.wait(timeout=max(0.1, wates - (time.monotonic() - wiwit))), lewati
    except subprocess.TimeoutExpired:
        proses.kill(); proses.wait()
        print(f"kabeh: ngliwati wates {wates} detik, dipateni")
        return None, lewati


def main():
    argumen, wates, dhaptar_wae, saringan = sys.argv[1:], 900, False, []
    argumen_jowo = None
    i = 0
    while i < len(argumen):
        if argumen[i] == "--dhaptar":
            dhaptar_wae = True
        elif argumen[i] == "--wates" and i + 1 < len(argumen) and argumen[i + 1].isdigit():
            i += 1
            wates = int(argumen[i])
        elif argumen[i] == "--jowo" and i + 1 < len(argumen):
            i += 1
            argumen_jowo = argumen[i]
        elif argumen[i].startswith("--jowo="):
            argumen_jowo = argumen[i].split("=", 1)[1]
        elif argumen[i].startswith("-"):
            print(f"kabeh: argumen tidak dikenal '{argumen[i]}' "
                  "(caranya: python3 uji/kabeh.py [--dhaptar] "
                  "[--wates DETIK] [--jowo PATH] [nama...])")
            return 2
        else:
            saringan.append(argumen[i])
        i += 1

    kabeh = rangkaian()
    if saringan:
        dipilih = [(b, p) for b, p in kabeh if any(s in b for s in saringan)]
        ilang = [s for s in saringan if not any(s in b for b, _ in kabeh)]
        if ilang:
            print(f"kabeh: tidak ada suite yang namanya mengandung {', '.join(ilang)}")
            return 2
        kabeh = dipilih

    if dhaptar_wae:
        for berkas, prasyarat in kabeh:
            sebab = sebab_dilewati(berkas, prasyarat)
            print(f"{'DILEWATI' if sebab else 'siap    '}  uji/{berkas}"
                  + (f"  ({sebab})" if sebab else ""))
        return 0

    jowo_utama = golek_jowo_utama(argumen_jowo)
    if not jowo_utama.is_file() or not os.access(jowo_utama, os.X_OK):
        print(f"kabeh: binari Jowo bootstrap tidak ditemukan/tidak "
              f"dapat dieksekusi: {jowo_utama}")
        print("kabeh: beri --jowo PATH, setel JOWO_BIN/JOWO, atau "
              "letakkan hasil bootstrap di asil/jowo. kabeh.py tidak "
              "membangun kompiler dengan Cargo (nol Rust v0.34.0).")
        return 1
    print(f"=== binari utama bootstrap: {jowo_utama}")

    asil = []   # (berkas, kahanan, katerangan)
    ngarep, ngarep_gagal = None, None   # dikompile malas, sekali
    with tempfile.TemporaryDirectory() as t:
        folder_jebakan, log_jebakan = gawe_jebakan(t)
        env_dhasar = dict(ENV)
        env_dhasar["PATH"] = (str(folder_jebakan) + os.pathsep
                              + env_dhasar.get("PATH", ""))
        env_dhasar["JOWO"] = str(jowo_utama)
        env_dhasar["JOWO_BIN"] = str(jowo_utama)
        env_dhasar.pop("JOWO_PUSTAKA", None)
        env_dhasar.pop("JOWO_RUST_BIN", None)
        env_dhasar["JOWO_CACHE"] = str(Path(t) / "cache-uji")
        # Oracle/rustc opsional eksplisit tidak masuk env dasar;
        # hanya diteruskan ke suite diferensial opsional di bawah.
        env_dhasar.pop("JOWO_ORACLE", None)
        env_dhasar.pop("RUSTC", None)
        for berkas, prasyarat in kabeh:
            sebab = sebab_dilewati(berkas, prasyarat)
            if sebab:
                print(f"\n=== uji/{berkas}: DILEWATI ({sebab})")
                asil.append((berkas, "dilewati", sebab))
                continue
            prentah = [sys.executable, str(OYOD / "uji" / berkas)]
            env = dict(env_dhasar)
            if berkas == "backend_e2e.py":
                # Satu-satunya yang meminta binari fixture sebagai
                # argumen; fixture dikompile binari utama backend asli.
                binari = Path(t) / "backend_lengkap"
                r = subprocess.run(
                    [str(jowo_utama), "--backend=asli",
                     str(OYOD / "uji/fixtures/contoh-lama/backend_lengkap.jowo"),
                     "-o", str(binari)], cwd=OYOD, env=env,
                    capture_output=True, text=True)
                if r.returncode != 0:
                    print(f"\n=== uji/{berkas}\n{r.stdout}{r.stderr}")
                    asil.append((berkas, "GAGAL", "fixture backend_lengkap.jowo tidak bisa dikompile binari utama"))
                    continue
                prentah.append(str(binari))
            if berkas in PERLU_NGAREP:
                if ngarep is None and ngarep_gagal is None:
                    ngarep, ngarep_gagal = bangun_ngarep(
                        t, jowo_utama, env_dhasar, wates)
                if ngarep_gagal:
                    print(f"\n=== uji/{berkas}")
                    asil.append((berkas, "GAGAL", ngarep_gagal))
                    continue
                env["JOWO_NGAREP"] = str(ngarep)
            if berkas in SUITE_ORACLE_OPSIONAL and ORACLE_EKSPLISIT:
                # Diferensial opsional berlabel: oracle/rustc hanya
                # dari penyediaan eksplisit pengguna.
                env["JOWO_ORACLE"] = ORACLE_EKSPLISIT
                if RUSTC_EKSPLISIT:
                    env["RUSTC"] = RUSTC_EKSPLISIT
            print(f"\n=== uji/{berkas}")
            wiwit = time.monotonic()
            kode, lewati = lakokake(prentah, wates, env)
            suwe = time.monotonic() - wiwit
            if kode == 0:
                cathetan = f"{suwe:.0f} detik" + (
                    f"; ada bagian dilewati: {' | '.join(lewati)}" if lewati else "")
                asil.append((berkas, "lulus", cathetan))
            else:
                asil.append((berkas, "GAGAL",
                             f"melewati batas {wates} detik" if kode is None
                             else f"keluar kode {kode} sesudah {suwe:.0f} detik"))
        if log_jebakan.is_file() and log_jebakan.read_text(
                encoding="utf-8", errors="replace").strip():
            print("\n=== jebakan rustc/cargo/jowo-rust tercatat dipanggil:")
            print(log_jebakan.read_text(encoding="utf-8",
                                        errors="replace"))

    print("\n=== ringkesan")
    for berkas, kahanan, katerangan in asil:
        print(f"{kahanan:9} uji/{berkas}  ({katerangan})")
    cacah = {k: sum(1 for _, kahanan, _ in asil if kahanan == k)
             for k in ("lulus", "GAGAL", "dilewati")}
    print(f"\nkabeh: {cacah['lulus']} lulus, {cacah['GAGAL']} gagal, "
          f"{cacah['dilewati']} dilewati (dari {len(asil)})")
    return 1 if cacah["GAGAL"] else 0


if __name__ == "__main__":
    sys.exit(main())
