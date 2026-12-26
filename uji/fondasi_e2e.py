#!/usr/bin/env python3
"""E2E fondasi jawascript v0.9: utuh/pecahan, galat berbaris, pamilih,
asil/mbokmenawa/'?', dhaptar kosong, peta, alias lawas, multifile,
silihan jinising anyar, lan layanan (SQLite) liwat codegen.

Lakokake: python3 uji/fondasi_e2e.py
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
GAGAL = []


def priksa(jeneng, kahanan, katerangan=""):
    print(("OK  " if kahanan else "GAGAL ") + jeneng + ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def kompile(wadhah, jeneng, sumber, ekstra=()):
    layang = wadhah / f"{jeneng}.jowo"
    layang.write_text(sumber)
    return layang, subprocess.run(
        [str(JOWO), str(layang), "-o", str(wadhah / jeneng), *ekstra],
        capture_output=True, text=True)


def mlaku(wadhah, jeneng, sumber):
    _, asil = kompile(wadhah, jeneng, sumber)
    if asil.returncode != 0:
        return None, asil.stdout + asil.stderr
    r = subprocess.run([str(wadhah / jeneng)], capture_output=True, text=True)
    return r, r.stdout + r.stderr


def kudu(wadhah, jeneng, sumber, dikarepake):
    r, weton = mlaku(wadhah, jeneng, sumber)
    priksa(jeneng, r is not None and r.returncode == 0 and r.stdout == dikarepake,
           f"dikarepake {dikarepake!r}, entuk {weton!r}")


def galat(wadhah, jeneng, sumber, baris, bageyan):
    """Galat kudu nyebut layang:baris:kolom, cuplikan, lan tandha ^."""
    layang, asil = kompile(wadhah, jeneng, sumber)
    weton = asil.stdout + asil.stderr
    pola = re.escape(str(layang)) + rf":{baris}:\d+:"
    priksa(jeneng, asil.returncode != 0 and re.search(pola, weton)
           and "\n  |" in weton and "^" in weton and bageyan in weton, weton)


def main():
    # Binari utama adalah binari Jowo hasil bootstrap; suite tidak
    # membangun kompiler sendiri dan tidak memakai Cargo/rustc.
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, "
              "atau letakkan hasil bootstrap di asil/jowo)")
        return 1
    w = Path(tempfile.mkdtemp(prefix="fondasi-e2e-"))

    kudu(w, "angka", '''
iki gedhe = 9007199254740993
nulis gedhe + 1
nulis 9223372036854775807
nulis -9223372036854775808
nulis 7 / 2, 7 % 3, 1.5 + 2.25
nulis dadi_utuh(7.9), dadi_utuh(-7.9), dadi_utuh("42"), tulisan_dadi_utuh("x")
nulis utuh_dadi_pecahan(3) + 0.5, pecahan_dadi_utuh(9.99), dadi_tulisan(42) + "!"
iki skor = 10
yen bener:
    iki m = &owah skor
    *m = 20
nulis skor
kanggo i ing 0 nganti 2:
    nulis i * 10
cocogake -2:
    -2: nulis "minus loro"
    _: nulis "liyane"
turu(0)
''', "9007199254740994\n9223372036854775807\n-9223372036854775808\n3 1 3.75\n"
     "7 -7 42 0\n3.5 9 42!\n20\n0\n10\n20\nminus loro\n")

    kudu(w, "jinising_anyar", '''
pamilih Kahanan:
    Siap
    Gagal(tulisan)
    Etungan(utuh, tulisan)
fungsi para(a: utuh, b: utuh) -> asil<utuh, tulisan>:
    yen b == 0:
        mbalekake Kliru("nol")
    mbalekake Kasil(a / b)
fungsi etung(b: utuh) -> asil<utuh, tulisan>:
    iki n = para(84, b)?
    mbalekake Kasil(n + 1)
fungsi golek(n: utuh) -> mbokmenawa<utuh>:
    yen n > 0:
        mbalekake Ana(n * 2)
    mbalekake OraAna
fungsi pindho(n: utuh) -> mbokmenawa<utuh>:
    iki x = golek(n)?
    mbalekake Ana(x + 1)
cocogake etung(2):
    Kasil(n): nulis "kasil", n
    Kliru(e): nulis "kliru", e
cocogake etung(0):
    Kasil(n): nulis n
    Kliru(e): nulis "kliru", e
cocogake pindho(0):
    Ana(x): nulis x
    OraAna: nulis "ora ana"
iki k = Kahanan.Etungan(5, "lima")
cocogake k:
    Siap: nulis "siap"
    Gagal(e): nulis e
    Etungan(n, t): nulis n, t
iki kosong: dhaptar<utuh> = []
tambah(kosong, 41)
kosong[0] = 42
nulis kosong[0], dawa(kosong)
iki m: peta<tulisan, utuh> = {}
m["a"] = 1
lebokake(m, "b", 2)
nulis m["a"] + m["b"], ana_kunci(m, "b"), busak(m, "b"), dawa(m), dawa(kunci_kabeh(m))
fungsi gunggung(d: dhaptar<utuh>) -> utuh:
    mbalekake d[0] + d[1]
nulis gunggung([20, 22])
''', "kasil 43\nkliru nol\nora ana\n5 lima\n42 1\n3 true true 1 1\n42\n")

    # Alias lawas (deprecated) lan jeneng baku pustaka/builtin.
    # `fungsi` ora ing kene maneh: wiwit v0.15.0 iku galat migrasi
    # menyang `fungsi` (uji/tembung_kunci_e2e.py), kaya kriya/ayo.
    kudu(w, "alias", '''
nganggo data
struktur Panganggo:
    jeneng: teks
    umur: angka
fungsi sapa(nama: teks, bener_ta: bool) -> teks:
    balekake "Halo " + nama
iki u = Panganggo { jeneng: "Arin", umur: 20.0 }
tulis sapa(u.jeneng, bener), u.umur
iki t = data.saka_csv("jeneng,umur\\nArin,20\\nBudi,22\\n")
tulis data.sel(t, 0, "jeneng"), data.akeh_baris(t) + 40
iki x = 1
yen bener:
    iki m = &mut x
    *m = 2
tulis x
''', "Halo Arin 20\nArin 42\n2\n")
    kudu(w, "baku", '''
nganggo dhata
iki t = dhata.saka_csv("jeneng,umur\\nArin,20\\nBudi,22\\n")
nulis dhata.kothak(t, 1, "jeneng"), dhata.kothak_utuh(t, 0, "umur") + 22
nulis dhata.gunggung(t, "umur")
nulis sakubeng_utuh("JOWO_ORA_ANA_BABAR_PISAN", 42)
''', "Budi 42\n42\n42\n")

    # Multifile: pamilih/asil/tetepan utuh antar layang.
    (w / "alat.jowo").write_text('''
iki WATES = 9007199254740993
pamilih Kahanan:
    Siap
    Gagal(tulisan)
fungsi gawe() -> Kahanan:
    mbalekake Kahanan.Gagal("saka alat")
fungsi para(a: utuh, b: utuh) -> asil<utuh, tulisan>:
    yen b == 0:
        mbalekake Kliru("nol")
    mbalekake Kasil(a / b)
''')
    kudu(w, "multifile", '''
nganggo "alat.jowo" dadi alat
nulis alat.WATES + 1
iki k: alat.Kahanan = alat.gawe()
cocogake k:
    Siap: nulis "siap"
    Gagal(e): nulis e
cocogake alat.para(84, 2):
    Kasil(n): nulis n
    Kliru(e): nulis e
''', "9007199254740994\nsaka alat\n42\n")

    # Galat berbaris: lexer, parser, silihan, semantik.
    galat(w, "g_lexer", 'nulis 1\niki x = 2 @ 3\n', 2, "aksara ora dikenal")
    galat(w, "g_overflow", 'nulis 9223372036854775809\n', 1, "kegedhen")
    galat(w, "g_overflow2", 'iki a = 1\nnulis 9223372036854775808\n', 2, "kegedhen")
    galat(w, "g_parser", 'iki a = 1\nyen a > 0\n    nulis a\n', 2, "dikarepake")
    galat(w, "g_silihan", 'iki r: asil<utuh, tulisan> = Kasil(1)\niki s = r\nnulis r\n',
          3, "sawise dipindah")
    galat(w, "g_silihan_fungsi", 'fungsi f() -> utuh:\n    iki t = "a"\n    iki u = t\n    nulis t\n    mbalekake 1\nnulis f()\n',
          4, "sawise dipindah")
    galat(w, "g_campur", 'iki a = 1\nnulis a + 2.5\n', 2, "ora dicampur")
    galat(w, "g_campur_fungsi",
          'fungsi f(x: pecahan) -> pecahan:\n    mbalekake x\nnulis f(1)\n', 3, "ora dicampur")
    galat(w, "g_kosong", 'iki x = []\n', 1, "anotasi")
    galat(w, "g_cocogake",
          'fungsi f() -> asil<utuh, tulisan>:\n    mbalekake Kasil(1)\ncocogake f():\n    Kasil(n): nulis n\n',
          3, "Kliru")
    galat(w, "g_pitakon",
          'fungsi f() -> asil<utuh, tulisan>:\n    mbalekake Kasil(1)\niki x = f()?\n', 3, "'?'")
    galat(w, "g_varian", 'pamilih K:\n    Siap\niki k = K.OraAnaVarian\n', 3, "ora ana")
    galat(w, "g_jinising", 'iki x: ora_ana_jinising = 1\n', 1, "ora dikenal")

    # Overflow utuh runtime: panik cetha, dudu mbungkus meneng.
    r, weton = mlaku(w, "kebak", 'iki a = 9223372036854775807\nnulis a + 1\n')
    priksa("kebak_runtime", r is not None and r.returncode != 0 and "kebak" in weton, weton)

    # Layanan: SQLite asli liwat asil/'?', lan target silang ditolak.
    db = w / "uji.db"
    kudu(w, "layanan", f'''
nganggo layanan
fungsi mlaku() -> asil<utuh, tulisan>:
    iki db = layanan.bukak_panyimpen("{db}")?
    iki a = layanan.lakokake(db, "CREATE TABLE t (jeneng TEXT)", [])?
    iki b = layanan.lakokake(db, "INSERT INTO t VALUES (?)", ["Arin"])?
    iki baris = layanan.takon_panyimpen(db, "SELECT jeneng FROM t", [])?
    nulis baris[0][0], dawa(baris)
    mbalekake Kasil(b)
cocogake mlaku():
    Kasil(n): nulis "ok", n
    Kliru(e): nulis "galat", e
nulis layanan.lolos_html("<b>")
''', "Arin 1\nok 1\n&lt;b&gt;\n")
    _, asil = kompile(w, "layanan_silang", 'nganggo layanan\nnulis layanan.lolos_html("x")\n',
                      ("--target", "aarch64-unknown-linux-musl"))
    priksa("layanan_silang_ditolak", asil.returncode != 0
           and "mung kanggo Linux native" in asil.stderr, asil.stderr)

    # Kabeh API layanan liwat codegen (kompile+taut; server ora dilakokake).
    kudu(w, "layanan_api", '''
nganggo layanan
fungsi nangani(klien: sambungan, p: panjaluk):
    yen layanan.websocket_ana(p):
        iki ditampa = layanan.tampani_websocket(klien, p)
        cocogake layanan.waca_pesen(klien):
            Ana(x): nulis layanan.kirim_pesen(klien, x)
            OraAna: nulis "rampung"
        iki ditutup = layanan.nutup_websocket(klien)
    iki n = layanan.cacah_bageyan(p)
    nulis n, layanan.jeneng_bageyan(p, 0), layanan.isi_bageyan(p, 0), layanan.jeneng_berkas_bageyan(p, 0)
    cocogake layanan.simpen_bageyan(p, 0, "/tmp"):
        Kasil(x): nulis x
        Kliru(e): nulis e
    cocogake layanan.sesi_sapa(p):
        Ana(sapa): nulis sapa, layanan.metu_sesi(p)
        OraAna: nulis "tamu"
    layanan.kirim_karo_sesi(klien, 200, "ok", layanan.gawe_sesi("Arin"), bener)
fungsi wiwit():
    layanan.layani_https(8443, "s.pem", "k.pem", nangani)
cocogake layanan.sandi_digawe("sandi-uji"):
    Kasil(c): nulis layanan.sandi_cocog("sandi-uji", c)
    Kliru(e): nulis e
''', "true\n")

    # Conto fondasi kudu mlaku.
    r = subprocess.run([str(JOWO), str(OYOD / "uji/fixtures/contoh-lama/fondasi.jowo"), "-o", str(w / "fondasi")],
                       capture_output=True, text=True)
    weton = subprocess.run([str(w / "fondasi")], capture_output=True, text=True) \
        if r.returncode == 0 else None
    priksa("contoh_fondasi", weton is not None and "9007199254740994" in weton.stdout
           and "kasil 43" in weton.stdout, r.stderr + (weton.stdout if weton else ""))

    print()
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    print("KABEH LULUS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
