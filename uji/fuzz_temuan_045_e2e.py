#!/usr/bin/env python3
"""Regresi temuan fuzzing Jowo v0.45.0 (seed 20261225/20261226).

Dua kelas temuan yang diperbaiki dan dikunci di sini:

1. Template sarang sangat dalam menjebak proses (kode 101)
   alih-alih mengembalikan Kliru rapi dari API asil<...>.
   Batas sekarang: blok {% yen %}/{% kanggo %}/{% panggon %}
   sarang paling banyak 64 tingkat, rekursi ekspresi
   (kurung/ora/negatif/indeks) paling banyak 64 tingkat, dan
   kedalaman pohon ekspresi (rantai operator) paling banyak
   128. Template wajar dan yang tepat di batas tetap jalan,
   lewat cithakan_teks maupun cithakan_kompile_teks.
2. Bita NUL lolos/tergema: komentar .jowo berisi NUL diterima
   Hansip dan digemakan rapikake; nilai manifes berisi NUL
   digemakan mentah di pesan galat. Sekarang lexer menolak
   NUL di mana pun (komentar/literal/kode) dengan Bosok +
   Ndandani dan posisi baris:kolom yang benar, dan pembaca
   jowo.proyek/jowo.kunci menolak NUL di awal tanpa menggemakan
   nilainya. Berkas sah (tab, CR/LF, UTF-8) tetap diterima.

Jalankan: python3 uji/fuzz_temuan_045_e2e.py [jalur-jowo]
Binari: argumen pertama, $JOWO_BIN, $JOWO, atau asil/jowo.
JOWO_PUSTAKA diarahkan ke pustaka/ repo ini bila belum disetel.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1] if len(sys.argv) > 1 else
            os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or
            OYOD / "asil" / "jowo")
ENV = dict(os.environ)
ENV.setdefault("JOWO_PUSTAKA", str(OYOD / "pustaka"))
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def mlaku(*argumen, cwd=None, env=None, mlebu=None):
    return subprocess.run([str(JOWO), *map(str, argumen)], cwd=cwd,
                          env=env or ENV, input=mlebu,
                          capture_output=True, timeout=120)


DRIVER = r'''
nganggo web
nganggo data
iki isi = waca_berkas(sakubeng("TPL"))
iki d = data.json_objek_kosong()
iki _a = data.json_atur(&owah d, "jeneng", data.json_saka_tulisan("Arin"))
iki biji = data.json_dhaptar_kosong()
iki _b = data.json_tambah(&owah biji, data.json_saka_utuh(1))
iki _c = data.json_tambah(&owah biji, data.json_saka_utuh(2))
iki _e = data.json_atur(&owah d, "biji", biji)
cocogake web.cithakan_teks(isi, d, "kasus.cithakan"):
    Kasil(s):
        nulis "TEKS OK", s
    Kliru(e):
        nulis "TEKS GALAT", e
cocogake web.cithakan_kompile_teks(isi, "kasus.cithakan"):
    Kasil(rencana):
        iki rencana_owah = rencana
        cocogake web.cithakan_render_rencana(&owah rencana_owah, d, ""):
            Kasil(s2):
                nulis "KOMPILE OK", s2
            Kliru(e2):
                nulis "KOMPILE GALAT", e2
    Kliru(e3):
        nulis "KOMPILE GALAT", e3
nulis "RAMPUNG"
'''


def uji_cithakan(w):
    (w / "driver.jowo").write_text(DRIVER)
    asil = mlaku(w / "driver.jowo", "-o", w / "driver")
    priksa("driver cithakan dikompile", asil.returncode == 0,
           asil.stderr.decode(errors="replace")[:400])
    if asil.returncode != 0:
        return

    def render(jeneng, isi):
        tpl = w / "kasus.cithakan"
        tpl.write_bytes(isi if isinstance(isi, bytes) else isi.encode())
        env = dict(ENV, TPL=str(tpl))
        r = subprocess.run([str(w / "driver")], env=env,
                           capture_output=True, timeout=30)
        return r

    def galat_jero(jeneng, isi):
        r = render(jeneng, isi)
        metu = r.stdout.decode(errors="replace")
        priksa(jeneng + ": proses tidak trap, Kliru ber-Ndandani",
               r.returncode == 0 and b"\x00" not in r.stdout + r.stderr
               and "TEKS GALAT" in metu and "KOMPILE GALAT" in metu
               and "keseron jero" in metu and "Ndandani:" in metu
               and "RAMPUNG" in metu,
               f"kode={r.returncode} metu={metu[:300]!r} "
               f"galat={r.stderr[:200]!r}")

    def ok(jeneng, isi, diarep):
        r = render(jeneng, isi)
        metu = r.stdout.decode(errors="replace")
        priksa(jeneng + ": tetap jalan",
               r.returncode == 0 and f"TEKS OK {diarep}" in metu
               and f"KOMPILE OK {diarep}" in metu,
               f"kode={r.returncode} metu={metu[:300]!r}")

    # Reproduksi fuzz: yen ~1600 lapis dan kurung ~803.
    galat_jero("yen 1600 lapis",
               "{% yen bener %}" * 1600 + "isi" + "{% rampung %}" * 1600)
    galat_jero("kurung 803",
               "{{ " + "(" * 803 + "1" + ")" * 803 + " }}")
    # Kelas yang sama: kanggo, unary, indeks, rantai operator.
    galat_jero("kanggo 500 lapis",
               "{% kanggo b ing biji %}" * 500 + "x" +
               "{% rampung %}" * 500)
    galat_jero("ora 3000", "{{ " + "ora " * 3000 + "bener }}")
    galat_jero("negatif 3000", "{{ " + "-" * 3000 + "1 }}")
    galat_jero("indeks 1000",
               "{{ " + "biji[" * 1000 + "0" + "]" * 1000 + " }}")
    galat_jero("rantai tambah 30000",
               "{{ " + "+".join(["1"] * 30000) + " }}")
    galat_jero("rantai lan 3000",
               "{{ " + " lan ".join(["bener"] * 3000) + " }}")
    # Tepat di batas dan template wajar tetap jalan.
    ok("yen 64 lapis",
       "{% yen bener %}" * 64 + "isi" + "{% rampung %}" * 64, "isi")
    ok("kurung 64", "{{ " + "(" * 64 + "1" + ")" * 64 + " }}", "1")
    ok("rantai tambah 100", "{{ " + "+".join(["1"] * 100) + " }}", "100")
    ok("template wajar",
       "{% yen bener %}{% kanggo b ing biji %}{{ jeneng }}:{{ b }};"
       "{% rampung %}{% rampung %}", "Arin:1;Arin:2;")
    galat_jero("yen 65 lapis",
               "{% yen bener %}" * 65 + "isi" + "{% rampung %}" * 65)
    galat_jero("kurung 65",
               "{{ " + "(" * 65 + "1" + ")" * 65 + " }}")


def uji_nul_sumber(w):
    kasus = [
        ("komentar", b"# komentar \x00 nul\nnulis 1\n", "1:12"),
        ("literal", b'nulis "a\x00b"\n', "1:9"),
        ("kode", b"nulis 1 \x00\n", "1:9"),
        ("baris kedua utf8", "# é—\nnulis \x00\n".encode(), "2:7"),
    ]
    for jeneng, isi, posisi in kasus:
        berkas = w / f"nul-{jeneng.replace(' ', '-')}.jowo"
        berkas.write_bytes(isi)
        for perintah in (["hansip", berkas],
                         ["rapikake", "--cithak", berkas]):
            r = mlaku(*perintah)
            kabeh = r.stdout + r.stderr
            priksa(f"NUL {jeneng} ditolak {' '.join(perintah[:1])} "
                   f"posisi {posisi} tanpa gema",
                   r.returncode == 1 and b"\x00" not in kabeh
                   and b"Bosok! Kode mu bosok!" in kabeh
                   and b"Ndandani:" in kabeh
                   and f":{posisi}:".encode() in kabeh,
                   f"kode={r.returncode} metu={kabeh[:300]!r}")
    # Berkas sah: tab, CRLF, UTF-8 di komentar dan literal.
    sah = w / "sah.jowo"
    sah.write_bytes("# komentar é— utf8\r\nnulis\t\"halo é\"\r\n".encode())
    r = mlaku("hansip", sah)
    priksa("berkas sah tab/CRLF/UTF-8 diterima Hansip",
           r.returncode == 0, r.stderr.decode(errors="replace")[:300])
    r = mlaku("rapikake", "--cithak", sah)
    priksa("berkas sah tab/CRLF/UTF-8 dirapikake tanpa NUL",
           r.returncode == 0 and b"\x00" not in r.stdout
           and "halo é".encode() in r.stdout,
           f"kode={r.returncode} metu={r.stdout[:200]!r}")


def uji_nul_manifes(w):
    proyek = w / "proyek"
    proyek.mkdir()
    (proyek / "utama.jowo").write_text('nulis "halo"\n')
    kasus = [
        ("versi", b"jeneng = utama\nversi = 0.1.\x000\n"
                  b"utama = utama.jowo\n", "jowo.proyek:2:13"),
        ("kunci tak dikenal", b"jeneng = utama\nkunci\x00jahat = x\n"
                              b"utama = utama.jowo\n", "jowo.proyek:2:6"),
        ("utama", b"jeneng = utama\nutama = utama\x00.jowo\n",
                  "jowo.proyek:2:14"),
        ("komentar", b"# \x00\njeneng = utama\nutama = utama.jowo\n",
                     "jowo.proyek:1:3"),
    ]
    for jeneng, isi, posisi in kasus:
        (proyek / "jowo.proyek").write_bytes(isi)
        for perintah in (["hansip"], ["paket", "tambah", "contoh@^0.1.0"]):
            r = mlaku(*perintah, cwd=proyek)
            kabeh = r.stdout + r.stderr
            priksa(f"NUL manifes {jeneng} ditolak "
                   f"{' '.join(perintah)} tanpa gema",
                   r.returncode != 0 and b"\x00" not in kabeh
                   and posisi.encode() in kabeh
                   and b"Ndandani:" in kabeh,
                   f"kode={r.returncode} metu={kabeh[:300]!r}")
    # jowo.kunci berisi NUL juga ditolak tanpa gema.
    (proyek / "jowo.proyek").write_bytes(
        b"jeneng = utama\nversi = 0.1.0\nutama = utama.jowo\n")
    (proyek / "jowo.kunci").write_bytes(
        b"paket.contoh = 0.1.\x000 @ ../contoh\n")
    r = mlaku("hansip", cwd=proyek)
    kabeh = r.stdout + r.stderr
    # Hansip proyek tanpa dependensi mungkin tidak membaca kunci;
    # yang wajib: tidak ada NUL tergema dan tidak trap.
    priksa("NUL jowo.kunci tidak tergema/trap di hansip",
           r.returncode in (0, 1) and b"\x00" not in kabeh,
           f"kode={r.returncode} metu={kabeh[:300]!r}")
    # Manifes sah tetap diterima.
    (proyek / "jowo.kunci").unlink()
    r = mlaku("hansip", cwd=proyek)
    priksa("manifes sah diterima Hansip", r.returncode == 0,
           r.stderr.decode(errors="replace")[:300])


def main():
    if not JOWO.exists():
        print(f"binari jowo tidak ketemu: {JOWO}")
        return 2
    with tempfile.TemporaryDirectory(prefix="fuzz-temuan-045-") as tmp:
        w = Path(tmp)
        uji_cithakan(w)
        uji_nul_sumber(w)
        uji_nul_manifes(w)
    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
