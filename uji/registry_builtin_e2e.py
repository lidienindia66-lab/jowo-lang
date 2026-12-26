#!/usr/bin/env python3
"""Tes sinkronisasi registry kanonis builtin Jowo.

Satu sumber klasifikasi keamanan builtin/intrinsik global adalah
`registry/builtin.tsv`. Tes ini gagal bila:

- ada nama persis ganda, klasifikasi tidak dikenal, alias menunjuk
  nama yang tidak ada, atau Bebaya/Internal tanpa taint aman;
- nama di daftar FFI backend Jowo (kompiler/backend.jowo) tidak
  sama persis dengan nama registry berjalur FFI/penunjuk/
  konversi-skalar (di luar internal-gabungan __gab_*);
- nama di daftar cermin Jowo (kanonik_bawaan di hansip/repl dan
  fungsi builtin_ffi/cacah_builtin_ffi/builtin_ffi_ana di
  kompiler Jowo) yatim, yaitu tidak terklasifikasi di registry;
- pemeriksaan cermin src/*.rs Rust sudah dibuang sejak v0.34.0
  (nol Rust); yang dijaga adalah TSV kanonis <-> sumber Jowo
  secara fail-closed;
- `kompiler/registry_builtin.jowo` tidak sama dengan hasil
  generator dari TSV (jalankan `--gawe` untuk memperbaruinya);
- perilaku gerbang binari utama bootstrap menyimpang pada kasus
  PoC audit A-03/A-04/A-05/A-06/A-10 di bawah.

Jalankan: python3 uji/registry_builtin_e2e.py [--gawe]
Binari perilaku: argumen, $JOWO_BIN/$JOWO, atau asil/jowo.
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
TSV = OYOD / "registry" / "builtin.tsv"
REGISTRY_JOWO = OYOD / "kompiler" / "registry_builtin.jowo"
GAGAL = []


def priksa(jeneng, kahanan, katerangan=""):
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def waca_registry():
    rows = []
    for baris in TSV.read_text().splitlines():
        if not baris or baris.startswith("#"):
            continue
        bageyan = baris.split("\t")
        if len(bageyan) != 6:
            priksa(f"registry baris sah: {baris[:40]}", False,
                   f"{len(bageyan)} kolom, harus 6")
            continue
        rows.append(dict(zip(
            ("nama", "klasifikasi", "jalur", "taint", "alias", "catatan"),
            bageyan)))
    return rows


def gawe_registry_jowo(rows):
    """Hasilkan kompiler/registry_builtin.jowo dari registry TSV."""
    persis = [r for r in rows if "*" not in r["nama"]]
    potongan = []
    saiki = ""
    for r in persis:
        baris = f"\\n{r['nama']}\\t{r['klasifikasi']}\\t{r['taint']}"
        if len(saiki) + len(baris) > 700:
            potongan.append(saiki)
            saiki = baris
        else:
            saiki += baris
    if saiki:
        potongan.append(saiki)
    data = "\n".join(
        f'    s = s + "{p}"' for p in potongan)
    jeneng_jalur = " utawa ".join(
        f'*nama == "{r["nama"]}"' for r in persis
        if r["jalur"].startswith("jalur-"))
    return f'''# registry_builtin.jowo — cermin registry kanonis builtin.
#
# Berkas ini DIHASILKAN dari registry/builtin.tsv oleh
# uji/registry_builtin_e2e.py --gawe. Jangan edit manual: ubah
# TSV-nya, jalankan generator, lalu tes sinkronisasi akan gagal
# bila cermin ini tertinggal.
#
# Klasifikasi: Aman boleh tanpa bebaya dan tidak mengotori bukti
# aman; Bebaya wajib di dalam bebaya; Internal tidak boleh disebut
# pengguna; Tepercaya implementasi tepercaya boleh tanpa bebaya.
# Nama persis menang atas pola. Nama belum terdaftar yang cocok
# pola ffi_*/penunjuk_*/tulisan_c_* adalah Bebaya dan pola __*
# adalah Internal (fail-closed).

fungsi data_registry_builtin() -> tulisan:
    iki s = ""
{data}
    mbalekake s + "\\n"

fungsi wiwit_awalan_builtin(s: &tulisan, pola: &tulisan) -> bolean:
    yen dawa(*s) < dawa(*pola):
        mbalekake salah
    mbalekake potong_tulisan(s, 0, dawa(*pola)) == *pola

# Tabel registry diurai sekali menjadi daftar sejajar supaya
# konsultasi registry untuk setiap nama yang disebut pengguna
# tidak membangun dan memindai ulang teks tabelnya setiap kali.
# Memo satu nama terakhir membantu nama yang disebut berurutan.
wadah _registry_jeneng: dhaptar<tulisan> = []
wadah _registry_klasifikasi: dhaptar<tulisan> = []
wadah _registry_taint: dhaptar<bolean> = []
wadah _registry_memo_jeneng: tulisan = ""
wadah _registry_memo_indeks: utuh = -2

fungsi pesthekake_registry_builtin():
    yen dawa(_registry_jeneng) > 0:
        mbalekake
    iki data = data_registry_builtin()
    iki wiwit = 1
    nalika wiwit < dawa(data):
        iki tab1 = wiwit
        nalika tab1 < dawa(data) lan aksara(&data, tab1) != 9:
            tab1 = tab1 + 1
        iki tab2 = tab1 + 1
        nalika tab2 < dawa(data) lan aksara(&data, tab2) != 9:
            tab2 = tab2 + 1
        iki pungkasan = tab2 + 1
        nalika pungkasan < dawa(data) lan aksara(&data, pungkasan) != 10:
            pungkasan = pungkasan + 1
        yen tab1 > wiwit:
            tambah(_registry_jeneng, potong_tulisan(&data, wiwit, tab1))
            tambah(_registry_klasifikasi, potong_tulisan(&data, tab1 + 1, tab2))
            tambah(_registry_taint, potong_tulisan(&data, tab2 + 1, pungkasan) == "1")
        wiwit = pungkasan + 1

fungsi indeks_registry_builtin(nama: &tulisan) -> utuh:
    pesthekake_registry_builtin()
    yen _registry_memo_indeks >= -1 lan _registry_memo_jeneng == *nama:
        mbalekake _registry_memo_indeks
    iki asil = -1
    kanggo i ing 0 nganti dawa(_registry_jeneng) - 1:
        yen _registry_jeneng[i] == *nama:
            asil = i
            mandheg
    _registry_memo_jeneng = salinan(*nama)
    _registry_memo_indeks = asil
    mbalekake asil

fungsi golek_baris_registry_builtin(nama: &tulisan) -> tulisan:
    iki i = indeks_registry_builtin(nama)
    yen i < 0:
        mbalekake ""
    iki tandha_taint = "0"
    yen _registry_taint[i]:
        tandha_taint = "1"
    mbalekake _registry_klasifikasi[i] + "\\t" + tandha_taint

# Klasifikasi nama persis, "" bila tidak terdaftar.
fungsi klasifikasi_persis_builtin(nama: &tulisan) -> tulisan:
    iki i = indeks_registry_builtin(nama)
    yen i < 0:
        mbalekake ""
    mbalekake _registry_klasifikasi[i]

# Klasifikasi pola fail-closed untuk nama yang tidak terdaftar
# persis, "" bila pola berisiko tidak cocok.
fungsi klasifikasi_pola_builtin(nama: &tulisan) -> tulisan:
    yen wiwit_awalan_builtin(nama, "__"):
        mbalekake "Internal"
    yen wiwit_awalan_builtin(nama, "ffi_") utawa wiwit_awalan_builtin(nama, "penunjuk_") utawa wiwit_awalan_builtin(nama, "tulisan_c_"):
        mbalekake "Bebaya"
    mbalekake ""

# Catatan registry satu kali konsultasi: (klasifikasi persis
# atau pola, nama terdaftar persis, mengotori bukti aman).
# Nama yang sama sekali tidak dikenal klasifikasinya "" dan
# taint-nya bener, karena panggilan yang tidak terklasifikasi
# tidak pernah dianggap aman.
fungsi catatan_builtin(nama: &tulisan) -> (tulisan, bolean, bolean):
    iki i = indeks_registry_builtin(nama)
    yen i >= 0:
        iki klasifikasi = _registry_klasifikasi[i]
        mbalekake (klasifikasi, bener, _registry_taint[i] utawa klasifikasi == "Bebaya" utawa klasifikasi == "Internal")
    iki pola = klasifikasi_pola_builtin(nama)
    mbalekake (pola, salah, bener)

# Apakah menyebut nama ini sebagai panggilan mengotori bukti
# aman? Nama belum terklasifikasi tidak pernah dianggap aman.
fungsi taint_aman_builtin(nama: &tulisan) -> bolean:
    iki (klasifikasi, persis, taint) = catatan_builtin(nama)
    mbalekake taint

# Apakah menyebut nama ini sebagai nilai mengotori bukti aman?
# Berbeda dari panggilan, nama tak dikenal sebagai nilai bukan
# builtin sehingga tidak mengotori; kekeliruan namanya ditolak
# tahap nama. Pola berisiko tetap mengotori.
fungsi taint_nilai_builtin(nama: &tulisan) -> bolean:
    iki i = indeks_registry_builtin(nama)
    yen i >= 0:
        iki klasifikasi = _registry_klasifikasi[i]
        mbalekake _registry_taint[i] utawa klasifikasi == "Bebaya" utawa klasifikasi == "Internal"
    mbalekake klasifikasi_pola_builtin(nama) != ""

# Klasifikasi persis atau pola fail-closed, "" bila bukan builtin
# yang dikenal registry.
fungsi klasifikasi_builtin(nama: &tulisan) -> tulisan:
    iki (klasifikasi, persis, taint) = catatan_builtin(nama)
    mbalekake klasifikasi

# Kandidat gerbang bebaya/internal untuk ekspansi.
fungsi kandidat_gerbang_builtin(nama: &tulisan) -> bolean:
    yen jeneng_jalur_builtin(nama):
        mbalekake salah
    iki klasifikasi = klasifikasi_builtin(nama)
    mbalekake klasifikasi == "Bebaya" utawa klasifikasi == "Internal"

# Nama jalur pseudo registry bukan nama builtin yang bisa
# disebut pengguna; nama itu hanya penanda taint untuk jalur
# FFI dan nilai. Gerbang nama tidak boleh memperlakukannya
# sebagai builtin Bebaya, karena nama seperti gabungan juga
# sah dipakai sebagai nama variabel pengguna.
fungsi jeneng_jalur_builtin(nama: &tulisan) -> bolean:
    mbalekake {jeneng_jalur}
'''


JENENG_JINISING = {
    "utuh", "utuh32", "utuh8", "pecahan", "pecahan32", "bolean",
    "penunjuk", "tulisan", "kosong", "asil", "mbokmenawa", "dhaptar",
}


def jeneng_ing_teks(teks):
    # Nama jinising di tanda tangan bukan nama builtin.
    return set(re.findall(r'"([A-Za-z_][A-Za-z0-9_]*)"', teks)) \
        - JENENG_JINISING


def blok(teks, wiwit, pungkasan):
    i = teks.index(wiwit)
    j = teks.index(pungkasan, i)
    return teks[i:j]


def priksa_cermin(rows):
    persis = {r["nama"]: r for r in rows if "*" not in r["nama"]}
    priksa("registry nama persis unik",
           len(persis) == len([r for r in rows if "*" not in r["nama"]]))
    priksa("registry klasifikasi sah",
           all(r["klasifikasi"] in ("Aman", "Bebaya", "Internal",
                                    "Tepercaya") for r in rows))
    priksa("registry Bebaya/Internal taint aman",
           all(r["taint"] == "1" for r in rows
               if r["klasifikasi"] in ("Bebaya", "Internal")))
    priksa("registry alias sah",
           all(r["alias"] in persis
               and persis[r["alias"]]["klasifikasi"] == r["klasifikasi"]
               for r in rows if r["alias"]))
    for pola in ("ffi_*", "penunjuk_*", "tulisan_c_*", "__*"):
        priksa(f"registry pola {pola} ana",
               any(r["nama"] == pola for r in rows))
    for jalur in ("njero-soname", "njaba-nonaman", "njaba-aman",
                  "fungsi-bebaya", "cara-bebaya", "gabungan"):
        priksa(f"registry jalur {jalur} ana", jalur in persis)

    # Daftar FFI backend Jowo harus sama persis dengan registry
    # berjalur FFI/penunjuk/konversi-skalar (internal-gabungan
    # __gab_* adalah nama internal, bukan daftar backend ini).
    registry_ffi = {r["nama"] for r in rows if r["jalur"] in (
        "builtin-ffi-dlopen", "builtin-ffi-callback",
        "penunjuk-konversi", "penunjuk-mentah",
        "konversi-skalar-ffi")}
    backend = (OYOD / "kompiler/backend.jowo").read_text()
    baris_ffi = next(ln for ln in backend.splitlines()
                     if "ffi_bukak_pustaka" in ln and "jeneng ==" in ln)
    daftar_ffi = jeneng_ing_teks(baris_ffi)
    priksa("daftar FFI backend.jowo sama registry FFI",
           daftar_ffi == registry_ffi,
           f"yatim backend={sorted(daftar_ffi - registry_ffi)} "
           f"yatim registry={sorted(registry_ffi - daftar_ffi)}")

    # Alias baku di cermin Jowo (hansip + repl) harus sama dengan
    # alias registry, 19 pasangan, tidak yatim.
    for berkas in ("kompiler/hansip.jowo", "kompiler/repl.jowo"):
        teks = (OYOD / berkas).read_text()
        i = teks.index("fungsi kanonik_bawaan")
        j = teks.index("\nfungsi ", i + 10)
        pasangan = re.findall(
            r'== "([a-z_]+)":\s*\n\s*mbalekake "([a-z_]+)"',
            teks[i:j])
        priksa(f"{berkas} kanonik_bawaan sama alias registry",
               len(pasangan) == 19 and all(
                   a in persis and persis[a]["alias"] == b
                   for a, b in pasangan),
               f"pasangan={pasangan}")

    for berkas, fungsi in (
            ("kompiler/priksa.jowo", "fungsi builtin_ffi"),
            ("kompiler/hansip.jowo", "fungsi builtin_ffi"),
            ("kompiler/jinising.jowo", "fungsi cacah_builtin_ffi"),
            ("kompiler/modul.jowo", "fungsi builtin_ffi_ana")):
        teks = (OYOD / berkas).read_text()
        i = teks.index(fungsi)
        # Badan fungsi: sampai fungsi berikutnya di kolom 0.
        j = teks.index("\nfungsi ", i + len(fungsi))
        jeneng_cermin = jeneng_ing_teks(teks[i:j])
        priksa(f"{berkas} {fungsi} ora yatim",
               jeneng_cermin <= set(persis),
               f"yatim={sorted(jeneng_cermin - set(persis))}")

    ekspansi_jowo = (OYOD / "kompiler/ekspansi.jowo").read_text()
    priksa("ekspansi Jowo nganggo registry",
           "registry_builtin.jowo" in ekspansi_jowo)


KASUS_TOLAK = {
    "ffi-tanpa-bebaya": 'iki h = ffi_bukak_pustaka("libc.so.6")\n',
    "penunjuk-fabrikasi": "iki p = penunjuk_saka_utuh(4096)\n",
    "tulisan-c": "bebaya:\n    iki p = penunjuk_saka_utuh(4096)\niki s = tulisan_c_saka_penunjuk(p)\n",
    "callback-ffi": "fungsi cb(a: penunjuk, b: penunjuk) -> kosong:\n    mbalekake\niki p = ffi_daftar_bali(cb)\n",
    "gab-internal": "nulis __gab_utuh_dadi_penunjuk(4096)\n",
    "gab-internal-bebaya": "bebaya:\n    nulis __gab_utuh_dadi_penunjuk(4096)\n",
    "aman-ffi": 'aman fungsi x() -> utuh:\n    iki h = ffi_bukak_pustaka("libc.so.6")\n    mbalekake 1\nnulis x()\n',
    "aman-njero": 'njero "libc.so.6":\n    fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"\naman fungsi x() -> utuh32:\n    mbalekake abs_c(-3)\nnulis x()\n',
    "bebaya-nilai": "bebaya fungsi maca(p: penunjuk) -> utuh:\n    mbalekake penunjuk_maca_utuh(p)\niki f = maca\nnulis f(penunjuk_kosong())\n",
    "bebaya-callback": "bebaya fungsi maca(p: penunjuk) -> utuh:\n    mbalekake penunjuk_maca_utuh(p)\nfungsi lakokake(f: fungsi(penunjuk) -> utuh, p: penunjuk) -> utuh:\n    mbalekake f(p)\nnulis lakokake(maca, penunjuk_kosong())\n",
    "dinamis-bebaya": "watak W:\n    bebaya fungsi maca(awake, p: penunjuk) -> utuh\nwangun S:\n    x: utuh\nnglakoni W kanggo S:\n    bebaya fungsi maca(awake, p: penunjuk) -> utuh:\n        mbalekake penunjuk_maca_utuh(p)\niki s = S { x: 1 }\niki d: dinamis<W> = dinamis<W>(s)\nnulis d.maca(penunjuk_kosong())\n",
    "shadow-bebaya": "fungsi penunjuk_maca_utuh(p: penunjuk) -> utuh:\n    mbalekake 42\nnulis penunjuk_maca_utuh(penunjuk_kosong())\n",
    "makro-bebaya": "makro maca(p: ekspresi):\n    mbalekake penunjuk_maca_utuh(p)\nnulis maca!(penunjuk_kosong())\n",
    "ffi-anyar-fail-closed": "nulis ffi_anyar_durung_ana(1)\n",
    "aman-tembe": "bebarengan fungsi kerja() -> utuh:\n    bebaya:\n        mbalekake 9\naman fungsi jalan(t: tembe<utuh>) -> utuh:\n    mbalekake lakokake_bebarengan(t)\nnulis jalan(kerja())\n",
}

KASUS_TERIMA = {
    "bebaya-ffi": 'bebaya:\n    iki h = ffi_bukak_pustaka("libc.so.6")\n    cocogake h:\n        Kasil(handle):\n            nulis ffi_simbol_ana(handle, "strlen")\n            iki tutup = ffi_tutup_pustaka(handle)\n        Kliru(galat):\n            nulis galat\n',
    "aman-murni": "aman fungsi tambah(a: utuh, b: utuh) -> utuh:\n    mbalekake a + b\nnulis tambah(2, 3)\n",
    "njero-luar-aman": 'njero "libc.so.6":\n    fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"\nnulis abs_c(0 - 3)\n',
    "gabungan-internal": "gabungan U:\n    a: utuh\n    p: penunjuk\nbebaya:\n    iki u = U { a: 7 }\n    nulis u.a\n",
    "bebaya-nilai-ing-bebaya": "bebaya fungsi maca(p: penunjuk) -> utuh:\n    mbalekake penunjuk_maca_utuh(p)\nbebaya:\n    iki f = maca\n    nulis penunjuk_ana(penunjuk_kosong())\n",
}


def priksa_perilaku():
    argumen = [a for a in sys.argv[1:] if not a.startswith("-")]
    binari = Path(argumen[0] if argumen
                  else os.environ.get("JOWO_BIN")
                  or os.environ.get("JOWO")
                  or OYOD / "asil" / "jowo")
    if not binari.exists():
        print(f"LEWATI perilaku gerbang: binari utama bootstrap "
              f"{binari} tidak ada (bukan lulus)")
        return
    with tempfile.TemporaryDirectory() as wadhah:
        wadhah = Path(wadhah)
        for jeneng, sumber in KASUS_TOLAK.items():
            layang = wadhah / f"{jeneng}.jowo"
            layang.write_text(sumber)
            asil = subprocess.run([str(binari), "hansip", str(layang)],
                                  capture_output=True, text=True)
            priksa(f"tolak {jeneng}", asil.returncode != 0,
                   asil.stdout + asil.stderr)
        for jeneng, sumber in KASUS_TERIMA.items():
            layang = wadhah / f"{jeneng}.jowo"
            layang.write_text(sumber)
            asil = subprocess.run([str(binari), "hansip", str(layang)],
                                  capture_output=True, text=True)
            priksa(f"terima {jeneng}", asil.returncode == 0,
                   asil.stdout + asil.stderr)


def main():
    rows = waca_registry()
    if "--gawe" in sys.argv:
        REGISTRY_JOWO.write_text(gawe_registry_jowo(rows))
        print(f"digawé {REGISTRY_JOWO}")
        return 0
    priksa_cermin(rows)
    priksa("registry_builtin.jowo sinkron generator",
           REGISTRY_JOWO.exists()
           and REGISTRY_JOWO.read_text() == gawe_registry_jowo(rows),
           "jalankan python3 uji/registry_builtin_e2e.py --gawe")
    priksa_perilaku()
    if GAGAL:
        print(f"\n{len(GAGAL)} GAGAL: {GAGAL}")
        return 1
    print("\nKabeh OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
