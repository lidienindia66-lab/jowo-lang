#!/usr/bin/env python3
"""E2E lifetime bernama + MIR/CFG Jowo v0.17.0.

Sing dibuktekake:
- Lifetime gaya 'a ing daftar umum sadurunge parameter jinising:
  upomo multi-parameter, &'a owah, holder wangun/pamilih,
  cara &'a awake / &'a owah awake, generik <'a, T: BisaKaton>,
  watak/nglakoni generik lifetime, jinising cekelan
  upomo(&'a tulisan) -> &'a tulisan (pengikat kaya for<'a>),
  dinamis<'a, Ringkes>, tembe<'a, T>, 'selawase, '_ turbofish,
  silihan sarang bernama.
- Elision lawas tetep: siji parameter silihan lan cara awake.
- Outlives 'b: 'a lan variansi (& kovarian, &owah invarian isi).
- Negatif: lokal lolos (ref lan holder), loro sumber &owah,
  lifetime ora ditegesi/ditulis kaping pindho/ora dienggo,
  silihan sarang anonim, FFI njero nganggo lifetime.
- MIR intra-pernyataan: x = *m + 1 kanthi m = &owah x ditampa
  yen m ora urip sabanjure, ditolak yen m isih dienggo.
- Partial move perangan tetep sah.
- Rapikake njaga lifetime.
- Program lawas tanpa lifetime tetep mlaku.

Semua kasus lewat `jowo hansip` binari Jowo bootstrap; subset
positif juga dikompile+jalan backend asli, termasuk kasus
dinamis<'a, Watak> (dinamis disamakan di backend asli sejak
v0.34.0). Bila JOWO_NGAREP disetel, kasus yang sama juga
diperiksa dengan `jowo-ngarep priksa` (kompiler Jowo sendiri).

Lakokake: python3 uji/lifetime_mir_e2e.py
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
NGAREP = os.environ.get("JOWO_NGAREP")
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


POSITIF = {
    "multi-param": """\
upomo pilih<'a>(a: &'a tulisan, b: &'a tulisan) -> &'a tulisan:
    mbalekake a
iki s = "halo"
iki t = "jowo"
nulis *pilih(&s, &t)
""",
    "owah": """\
upomo ganti<'a>(x: &'a owah tulisan) -> &'a owah tulisan:
    mbalekake x
iki s = "lawas"
iki r = ganti(&owah s)
*r = "anyar"
nulis s
""",
    "holder-wangun": """\
wangun Panyekel<'a>:
    isi: &'a tulisan
upomo gawe<'a>(x: &'a tulisan) -> Panyekel<'a>:
    mbalekake Panyekel { isi: x}
iki s = "halo"
iki p = gawe(&s)
nulis *p.isi
""",
    "holder-pamilih": """\
pamilih Wujud<'a>:
    Teks(&'a tulisan)
    Kosong
upomo gawe<'a>(x: &'a tulisan) -> Wujud<'a>:
    mbalekake Wujud.Teks(x)
iki s = "halo"
iki w = gawe(&s)
nulis "ok"
""",
    "cara-awake": """\
wangun Panyekel<'a>:
    isi: &'a tulisan
nglakoni<'a> Panyekel<'a>:
    upomo jupuk(&awake) -> &'a tulisan:
        mbalekake awake.isi
iki s = "halo"
iki p = Panyekel { isi: &s}
nulis *p.jupuk()
""",
    "cara-owah-awake": """\
wangun Panyekel<'a>:
    isi: &'a owah tulisan
nglakoni<'a> Panyekel<'a>:
    upomo ganti<'b>(&'b owah awake, anyar: tulisan):
        *awake.isi = anyar
iki s = "lawas"
iki p = Panyekel { isi: &owah s}
p.ganti("anyar")
nulis s
""",
    "generik-watak": """\
upomo katon<'a, T: BisaKaton>(x: &'a T) -> &'a T:
    mbalekake x
iki s = "halo"
nulis *katon(&s)
""",
    "watak-dinamis": """\
watak Ringkes<'a>:
    upomo ringkes<'b>(&'b awake) -> &'a tulisan
wangun Panyekel<'a>:
    isi: &'a tulisan
nglakoni<'a> Ringkes<'a> kanggo Panyekel<'a>:
    upomo ringkes<'b>(&'b awake) -> &'a tulisan:
        mbalekake awake.isi
iki s = "halo"
iki p = Panyekel { isi: &s}
iki d: dinamis<Ringkes<'_>> = dinamis<Ringkes<'_>>(p)
nulis *d.ringkes()
""",
    "dinamis-bound": """\
watak Ringkes:
    upomo ringkes(&awake) -> tulisan
wangun Wong:
    jeneng: tulisan
nglakoni Ringkes kanggo Wong:
    upomo ringkes(&awake) -> tulisan:
        mbalekake awake.jeneng
upomo tampil<'a>(d: dinamis<'a, Ringkes>) -> tulisan:
    mbalekake d.ringkes()
iki w = Wong { jeneng: "Arin"}
nulis tampil(dinamis<'_, Ringkes>(w))
""",
    "jinising-cekelan": """\
iki f: upomo(&'a tulisan) -> &'a tulisan = upomo(x: &tulisan) -> &tulisan:
    mbalekake x
iki s = "halo"
nulis *f(&s)
""",
    "tembe": """\
upomo simpen<'a>(x: tembe<'a, utuh>) -> tembe<'a, utuh>:
    mbalekake x
nulis "ok"
""",
    "outlives": """\
upomo luwih_dawa<'a, 'b: 'a>(x: &'b tulisan) -> &'a tulisan:
    mbalekake x
iki s = "halo"
nulis *luwih_dawa(&s)
""",
    "sarang-bernama": """\
upomo njero<'a, 'b>(x: &'a &'b tulisan) -> &'b tulisan:
    mbalekake *x
iki s = "halo"
iki r = &s
nulis *njero(&r)
""",
    "selawase": """\
upomo tetep(x: &'selawase tulisan) -> &'selawase tulisan:
    mbalekake x
nulis *tetep("halo")
""",
    "turbofish": """\
upomo pilih<'a>(a: &'a tulisan, b: &'a tulisan) -> &'a tulisan:
    mbalekake a
iki s = "halo"
nulis *pilih<'_>(&s, &s)
""",
    "elision-lawas": """\
upomo siji(a: &tulisan) -> &tulisan:
    mbalekake a
iki s = "halo"
nulis *siji(&s)
""",
    "mir-intra-pernyataan": """\
iki x = 1
iki m = &owah x
x = *m + 1
nulis x
""",
    "partial-move": """\
wangun Wong:
    jeneng: tulisan
    umur: utuh
iki w = Wong { jeneng: "Arin", umur: 3}
iki j = pindhah(w.jeneng)
nulis j
nulis w.umur
""",
    "program-lawas": """\
upomo tambah(a: utuh, b: utuh) -> utuh:
    mbalekake a + b
nulis tambah(2, 3)
""",
    "invarian-scope-padha": """\
upomo tetepake<'a>(r: &owah &'a tulisan, s: &'a tulisan):
    *r = s
iki dawa = "dawa"
iki sijine = "sijine"
iki r = &dawa
tetepake(&owah r, &sijine)
nulis *r
""",
    "invarian-ora-dienggo-sawise-blok": """\
upomo tetepake<'a>(r: &owah &'a tulisan, s: &'a tulisan):
    *r = s
iki dawa = "dawa"
iki r = &dawa
yen bener:
    iki cendhak = "cendhak"
    tetepake(&owah r, &cendhak)
    nulis *r
nulis dawa
""",
}

# Jeneng -> cuplikan pesen sing kudu ana ing penolakan.
NEGATIF = {
    # Regresi audit v0.33.0 A-10: tembe yang meminjam lewat
    # generik id<T> tetap menahan pemiliknya.
    "a10-tembe-nyilih-generik": ("""\
bebarengan upomo maca<'a>(x: &'a tulisan) -> utuh:
    ngenteni turu_milidhetik(1)
    mbalekake dawa(x)
upomo id<T>(x: T) -> T:
    mbalekake x
bebarengan upomo utama() -> utuh:
    iki s = "abcd"
    iki t = id(maca(&s))
    s = "x"
    mbalekake ngenteni t
nulis lakokake_bebarengan(utama())
""", "lagi dienggo"),
    "lokal-lolos": ("""\
upomo gawe<'a>(x: &'a tulisan) -> &'a tulisan:
    iki lokal = "lokal"
    mbalekake &lokal
nulis "ok"
""", "ora bisa mbalekake silihan menyang variabel lokal"),
    "holder-lokal-lolos": ("""\
wangun Panyekel<'a>:
    isi: &'a tulisan
upomo gawe<'a>(x: &'a tulisan) -> Panyekel<'a>:
    iki lokal = "lokal"
    mbalekake Panyekel { isi: &lokal}
nulis "ok"
""", "ora urip cukup dawa"),
    "loro-sumber-owah": ("""\
upomo pilih<'a>(a: &'a owah tulisan, b: &'a owah tulisan) -> &'a owah tulisan:
    mbalekake a
nulis "ok"
""", "persis siji sumber &owah"),
    "ora-ditegesi": ("""\
upomo f(x: &'a tulisan) -> &'a tulisan:
    mbalekake x
nulis "ok"
""", "ora ditegesi"),
    "kaping-pindho": ("""\
upomo f<'a, 'a>(x: &'a tulisan) -> &'a tulisan:
    mbalekake x
nulis "ok"
""", "ditulis kaping pindho"),
    "ora-dienggo": ("""\
wangun P<'a>:
    isi: tulisan
nulis "ok"
""", "ora dienggo"),
    "sarang-anonim": ("""\
wangun P:
    isi: &&tulisan
nulis "ok"
""", "durung duwe jeneng lifetime"),
    "ffi": ("""\
njero "libc.so.6":
    upomo njaba(x: &'a tulisan) -> utuh
nulis "ok"
""", "FFI"),
    "outlives-kurang": ("""\
upomo luwih_dawa<'a, 'b>(x: &'b tulisan) -> &'a tulisan:
    mbalekake x
iki s = "halo"
nulis *luwih_dawa(&s)
""", "ora ana parameter utawa awake"),
    "variansi-owah": ("""\
upomo ganti<'a, 'b>(x: &'a owah &'b tulisan) -> &'a owah &'a tulisan:
    mbalekake x
nulis "ok"
""", "ora urip cukup dawa"),
    "mir-isih-urip": ("""\
iki x = 1
iki m = &owah x
x = *m + 1
nulis *m
""", "lagi dienggo &owah"),
    "multi-anonim-lawas": ("""\
upomo pilih(a: &tulisan, b: &tulisan) -> &tulisan:
    mbalekake a
nulis "ok"
""", "durung duwe jeneng lifetime"),
    "invarian-owah-sarang": ("""\
upomo tetepake<'a>(r: &owah &'a tulisan, s: &'a tulisan):
    *r = s
iki dawa = "dawa"
iki r = &dawa
yen bener:
    iki cendhak = "cendhak"
    tetepake(&owah r, &cendhak)
nulis *r
""", "invarian &owah"),
    "invarian-holder-cara": ("""\
wangun Panyekel<'a>:
    isi: &'a tulisan
nglakoni<'a> Panyekel<'a>:
    upomo ganti<'b>(&'b owah awake, anyar: &'a tulisan):
        awake.isi = anyar
iki dawa = "dawa"
iki p = Panyekel { isi: &dawa}
yen bener:
    iki cendhak = "cendhak"
    p.ganti(&cendhak)
nulis *p.isi
""", "invarian &owah"),
}

# Subset positif yang juga dikompile + jalan backend asli:
# jeneng -> baris pungkasan stdout sing dikarepake.
MLAKU = {
    "multi-param": "halo",
    "owah": "anyar",
    "holder-wangun": "halo",
    "cara-awake": "halo",
    "cara-owah-awake": "anyar",
    "watak-dinamis": "halo",
    "dinamis-bound": "Arin",
    "jinising-cekelan": "halo",
    "outlives": "halo",
    "sarang-bernama": "halo",
    "selawase": "halo",
    "mir-intra-pernyataan": "2",
    "partial-move": "3",
    "program-lawas": "5",
}


# Backend asli: lifetime generik kudu mlaku, dudu mung Hansip.
# Jeneng -> stdout persis sing dikarepake.
ASLI = {
    "asli-pilih": ("""\
upomo pilih<'a>(a: &'a tulisan, b: &'a tulisan) -> &'a tulisan:
    mbalekake a
iki x = "halo"
iki y = "jowo"
nulis *pilih(&x, &y)
""", "halo\n"),
    "asli-holder": ("""\
wangun Panyekel<'a>:
    isi: &'a owah tulisan
nglakoni<'a> Panyekel<'a>:
    upomo ganti<'b>(&'b owah awake, anyar: tulisan):
        *awake.isi = anyar
iki s = "lawas"
iki p = Panyekel { isi: &owah s}
p.ganti("anyar")
nulis s
""", "anyar\n"),
    "asli-turbofish-lifetime": ("""\
upomo pilih<'a>(a: &'a tulisan, b: &'a tulisan) -> &'a tulisan:
    mbalekake a
wangun Panyekel<'a>:
    isi: &'a owah tulisan
nglakoni<'a> Panyekel<'a>:
    upomo ganti<'b>(&'b owah awake, anyar: tulisan):
        *awake.isi = anyar
iki x = "halo"
iki y = "jowo"
nulis *pilih<'_>(&x, &y)
iki s = "lawas"
iki p: Panyekel<'_> = Panyekel<'_> { isi: &owah s}
p.ganti<'_>("anyar")
nulis s
""", "halo\nanyar\n"),
}


def mlaku(*args):
    return subprocess.run([str(JOWO), *args], capture_output=True, text=True)


def main():
    if not JOWO.exists():
        print(f"GAGAL binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(setel JOWO_BIN/JOWO atau letakkan di asil/jowo)")
        return 1
    with tempfile.TemporaryDirectory() as w:
        w = Path(w)
        for jeneng, kode in POSITIF.items():
            dalan = w / f"{jeneng}.jowo"
            dalan.write_text(kode)
            r = mlaku("hansip", str(dalan))
            priksa(f"hansip positif {jeneng}", r.returncode == 0,
                   (r.stdout + r.stderr)[:300])
            if NGAREP:
                r = subprocess.run([NGAREP, "priksa", str(dalan)],
                                   capture_output=True, text=True)
                priksa(f"ngarep positif {jeneng}", r.returncode == 0,
                       (r.stdout + r.stderr)[:300])
        for jeneng, (kode, cuplikan) in NEGATIF.items():
            dalan = w / f"{jeneng}.jowo"
            dalan.write_text(kode)
            r = mlaku("hansip", str(dalan))
            metu = r.stdout + r.stderr
            priksa(f"hansip negatif {jeneng}",
                   r.returncode != 0 and cuplikan in metu, metu[:300])
            if NGAREP:
                r = subprocess.run([NGAREP, "priksa", str(dalan)],
                                   capture_output=True, text=True)
                priksa(f"ngarep negatif {jeneng}", r.returncode != 0,
                       (r.stdout + r.stderr)[:300])
        for jeneng, karep in MLAKU.items():
            dalan = w / f"{jeneng}.jowo"
            binari = w / f"{jeneng}-bin"
            r = mlaku(str(dalan), "-o", str(binari), "--backend=asli")
            if r.returncode != 0:
                priksa(f"kompile+mlaku {jeneng}", False,
                       (r.stdout + r.stderr)[:300])
                continue
            r = subprocess.run([str(binari)], capture_output=True, text=True)
            baris = r.stdout.strip().splitlines()
            priksa(f"kompile+mlaku {jeneng}",
                   r.returncode == 0 and baris and baris[-1] == karep,
                   f"stdout={r.stdout!r} stderr={r.stderr[:200]!r}")
        for jeneng, (kode, karep) in ASLI.items():
            dalan = w / f"{jeneng}.jowo"
            dalan.write_text(kode)
            r = mlaku("--backend=asli", str(dalan))
            priksa(f"backend asli {jeneng}",
                   r.returncode == 0 and r.stdout == karep,
                   f"stdout={r.stdout!r} stderr={r.stderr[:300]!r}")
        # Rapikake njaga lifetime lan idempoten.
        dalan = w / "rapi.jowo"
        dalan.write_text(
            "upomo pilih<'a>(a:&'a tulisan,b:&'a owah tulisan)"
            "->&'a tulisan:\n    mbalekake a\n"
            "wangun Panyekel<'a>:\n    isi:&'a tulisan\n")
        r = mlaku("rapikake", "--cithak", str(dalan))
        priksa("rapikake lifetime",
               r.returncode == 0
               and "pilih<'a>(a: &'a tulisan, b: &'a owah tulisan)"
                   " -> &'a tulisan:" in r.stdout
               and "isi: &'a tulisan" in r.stdout,
               (r.stdout + r.stderr)[:300])
    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("Gagal:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
