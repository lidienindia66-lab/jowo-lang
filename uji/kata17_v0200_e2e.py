#!/usr/bin/env python3
"""Suite khusus 17 kata kontekstual Jowo v0.20.0.

Membuktikan tetep, publik, modul, makro, bebaya, njaba,
ngasilake, coba, gabungan, paket, gawan, ngendi, dhewe, tandha,
abstrak, warisan, dan aman sebagai sintaks/semantik nyata di
backend asli, nama lama di posisi lain, penolakan Hansip Bosok
dengan Ndandani, interaksi antarfitur, proyek paket lokal,
kompile aarch64/Windows, dan galat migrasi flag lama.

Jalankan: python3 uji/kata17_v0200_e2e.py [jalur-jowo]
Binari harus punya pustaka/ satu versi di sampingnya.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil/jowo").resolve()
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))
for kunci in ("JOWO_DALAN", "JOWO_PUSTAKA", "WOJO_DALAN", "WOJO_PUSTAKA"):
    ENV.pop(kunci, None)
GAGAL = []
LEWAT = []
CACAH = 0


def priksa(nama, ok, ket=""):
    global CACAH
    CACAH += 1
    print(("OK  " if ok else "GAGAL ") + nama + ("" if ok else "  " + ket))
    if not ok:
        GAGAL.append(nama)


def lewati(nama, sebab):
    LEWAT.append(nama)
    print(f"LEWATI {nama}: {sebab}")


def jalan(cmd, cwd=None, timeout=90):
    try:
        return subprocess.run([str(x) for x in cmd], capture_output=True,
                              text=True, env=ENV, cwd=cwd, timeout=timeout)
    except subprocess.TimeoutExpired as e:
        return subprocess.CompletedProcess(cmd, 124, e.stdout or "", "timeout")


def tulis(wadah, nama, isi):
    p = wadah / nama
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(isi, encoding="utf-8")
    return p


def positif(wadah, nama, kode, keluaran):
    sumber = tulis(wadah, nama + ".jowo", kode)
    binari = wadah / (nama + ".binari")
    r = jalan([JOWO, "--backend=asli", sumber, "-o", binari])
    if r.returncode != 0:
        priksa(nama + " backend-asli", False, r.stdout + r.stderr)
    else:
        r = jalan([binari], timeout=30)
        priksa(nama + " backend-asli",
               r.returncode == 0 and r.stdout == keluaran,
               f"kode={r.returncode} keluaran={r.stdout!r} galat={r.stderr!r}")


def negatif(wadah, nama, kode, potongan=()):
    sumber = tulis(wadah, nama + ".jowo", kode)
    binari = wadah / (nama + ".binari")
    r = jalan([JOWO, sumber, "-o", binari])
    teks = r.stdout + r.stderr
    priksa(nama,
           r.returncode != 0 and "Bosok! Kode mu bosok!" in teks
           and "Ndandani:" in teks and not binari.exists()
           and all(p in teks for p in potongan),
           f"kode={r.returncode} keluaran:\n{teks}")


POSITIF = [
    ("tetep-lokal-modul", """
tetep WATES: utuh = 40 + 2
tetep SALAM = "Sugeng rawuh"
fungsi lokal() -> utuh:
    tetep tambahan = 8
    mbalekake WATES + tambahan
nulis SALAM
nulis WATES
nulis lokal()
""", "Sugeng rawuh\n42\n50\n"),
    ("publik-modul-privat", """
modul itungan:
    fungsi rahasia() -> utuh:
        mbalekake 40
    publik fungsi tambah_loro(n: utuh) -> utuh:
        mbalekake rahasia() + n
nulis itungan.tambah_loro(2)
""", "42\n"),
    ("modul-bersarang", """
modul toko:
    publik tetep PAJAK: utuh = 10
    publik modul rega:
        publik fungsi karo_pajak(n: utuh) -> utuh:
            mbalekake n + n * PAJAK / 100
nulis toko.PAJAK
nulis toko.rega.karo_pajak(15000)
""", "10\n16500\n"),
    ("makro-nama-ekspresi", """
makro gawe_salam(jeneng: nama, teks: ekspresi):
    fungsi jeneng() -> tulisan:
        iki asil = teks
        mbalekake asil
gawe_salam!(salam_arin, "Halo, Arin")
gawe_salam!(salam_budi, "Halo, Budi")
nulis salam_arin()
nulis salam_budi()
""", "Halo, Arin\nHalo, Budi\n"),
    ("makro-blok-jinising-ekspresi", """
makro pindho(isi: blok):
    kanggo putaran ing 1 nganti 2:
        isi
makro identitas(jenis: jinising, nilai: ekspresi):
    mbalekake nilai
pindho!():
    nulis "putaran"
nulis identitas!(<utuh>, 42)
""", "putaran\nputaran\n42\n"),
    ("makro-higienis", """
makro cetak_tambah(nilai: ekspresi):
    iki asil = nilai + 1
    nulis asil
fungsi utama():
    iki asil = 7
    cetak_tambah!(asil)
    nulis asil
utama()
""", "8\n7\n"),
    ("makro-publik-modul", """
modul alat:
    publik makro gawe(jeneng: nama, teks: ekspresi):
        fungsi jeneng() -> tulisan:
            mbalekake teks
alat.gawe!(salam_makro, "Halo saka makro")
nulis salam_makro()
""", "Halo saka makro\n"),
    ("bebaya-gabungan", """
gabungan Nilai:
    angka: utuh
    pecahan: pecahan
bebaya:
    iki nilai = Nilai { angka: 4607182418800017408 }
    nulis nilai.angka
    nulis nilai.pecahan
""", "4607182418800017408\n1\n"),
    ("njaba-bebaya", """
njaba "libc.so.6":
    fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"
bebaya:
    nulis strlen_c("halo Jowo")
""", "9\n"),
    ("ngasilake-kanggo-sabanjure", """
fungsi angka(wates: utuh) -> ngasilake<utuh>:
    iki i = 1
    nalika i <= wates:
        ngasilake i
        i = i + 1
kanggo x ing angka(3):
    nulis x
iki g = angka(2)
cocogake g.sabanjure():
    Ana(x): nulis x
    OraAna: nulis "rampung"
cocogake g.sabanjure():
    Ana(x): nulis x
    OraAna: nulis "rampung"
cocogake g.sabanjure():
    Ana(x): nulis x
    OraAna: nulis "rampung"
""", "1\n2\n3\n1\n2\nrampung\n"),
    ("ngasilake-kontrol", """
fungsi saringan() -> ngasilake<utuh>:
    kanggo i ing 1 nganti 6:
        yen i % 2 == 0:
            terusake
        yen i == 5:
            mandheg
        ngasilake i
kanggo x ing saringan():
    nulis x
""", "1\n3\n"),
    ("ngasilake-drop-param", """
wangun Sumber:
    jeneng: tulisan
nglakoni Pungkasan kanggo Sumber:
    fungsi pungkasan(&owah awake):
        nulis "drop", awake.jeneng
fungsi angka(s: Sumber) -> ngasilake<utuh>:
    nulis "wiwit", s.jeneng
    ngasilake 1
    ngasilake 2
kanggo x ing angka(Sumber { jeneng: "siji" }):
    nulis x
    mandheg
nulis "rampung"
""", "wiwit siji\n1\ndrop siji\nrampung\n"),
    ("coba-asil", """
fungsi para(a: utuh, b: utuh) -> asil<utuh, tulisan>:
    yen b == 0:
        mbalekake Kliru("ora bisa dipara nol")
    mbalekake Kasil(a / b)
coba:
    nulis para(20, 4)?
    nulis para(20, 0)?
    nulis "ora tau metu"
yen kliru e:
    nulis "Kliru:", e
""", "5\nKliru: ora bisa dipara nol\n"),
    ("gabungan-normalisasi", """
gabungan Nilai:
    angka: utuh
    cilik: utuh32
    bita: utuh8
    pecahan: pecahan
    pecahan_cilik: pecahan32
    bener_salah: bolean
bebaya:
    iki nilai = Nilai { angka: 42 }
    nulis nilai.angka
    nilai.cilik = 0 - 7
    nulis nilai.cilik
    nilai.bita = 0 - 2
    nulis nilai.bita
    nilai.pecahan_cilik = 1.5
    nulis nilai.pecahan_cilik
    nilai.bener_salah = bener
    nulis nilai.bener_salah
""", "42\n-7\n-2\n1.5\ntrue\n"),
    ("gawan-param-field", """
fungsi salam(jeneng: tulisan gawan "kanca") -> tulisan:
    mbalekake "Halo, " + jeneng
wangun Siswa:
    jeneng: tulisan gawan "Arin"
    biji: utuh gawan 90
iki siswa = Siswa { }
nulis salam()
nulis salam("Budi")
nulis siswa.jeneng, siswa.biji
""", "Halo, kanca\nHalo, Budi\nArin 90\n"),
    ("gawan-watak", """
watak Salam:
    fungsi salam(awake, jeneng: tulisan gawan "kanca") -> tulisan
wangun Wong:
    jeneng: tulisan
nglakoni Salam kanggo Wong:
    fungsi salam(awake, jeneng: tulisan) -> tulisan:
        mbalekake "Sugeng, " + jeneng
iki w = Wong { jeneng: "Arin" }
nulis w.salam()
nulis w.salam("Budi")
""", "Sugeng, kanca\nSugeng, Budi\n"),
    ("ngendi-batas", """
fungsi paling_gedhe<T>(a: T, b: T) -> T ngendi T: BisaUrut:
    yen a > b:
        mbalekake a
    mbalekake b
nulis paling_gedhe(7, 12)
nulis paling_gedhe(20, 3)
""", "12\n20\n"),
    ("tandha-mandheg-terusake", """
tandha njaba:
    kanggo i ing 1 nganti 3:
        kanggo j ing 1 nganti 3:
            yen i == 1 lan j == 2:
                terusake njaba
            yen i == 2 lan j == 2:
                mandheg njaba
            nulis i, j
nulis "rampung"
""", "1 1\n2 1\nrampung\n"),
    ("abstrak-warisan-dinamis", """
abstrak wangun Kewan:
    publik jeneng: tulisan
    fungsi swara(awake) -> tulisan
    fungsi sapa(awake) -> tulisan:
        mbalekake "Halo, " + awake.jeneng
wangun Kucing warisan Kewan:
    swara_kucing: tulisan
nglakoni Kucing:
    fungsi swara(awake) -> tulisan:
        mbalekake awake.swara_kucing
    warisan fungsi sapa(awake) -> tulisan:
        mbalekake "Meong, " + awake.jeneng
fungsi rungokake(kewan: Kewan) -> tulisan:
    mbalekake kewan.sapa() + ", swarane " + kewan.swara()
iki milo = Kucing { jeneng: "Milo", swara_kucing: "meong" }
nulis rungokake(milo)
""", "Meong, Milo, swarane meong\n"),
    ("warisan-rantai", """
abstrak wangun Kewan:
    publik jeneng: tulisan
    fungsi swara(awake) -> tulisan
wangun KewanOmah warisan Kewan:
    omah: tulisan
nglakoni KewanOmah:
    fungsi swara(awake) -> tulisan:
        mbalekake "swara omah"
wangun Kucing warisan KewanOmah:
    swara_kucing: tulisan
iki k = Kucing { jeneng: "Milo", omah: "omah", swara_kucing: "meong" }
nulis k.jeneng, k.omah, k.swara()
""", "Milo omah swara omah\n"),
    ("aman-njaba-fungsi", """
njaba "libc.so.6":
    aman fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"
aman fungsi mutlak(n: utuh32) -> utuh32:
    mbalekake abs_c(n)
nulis mutlak(0 - 42)
""", "42\n"),
    ("aman-transitif", """
aman fungsi tambah(a: utuh, b: utuh) -> utuh:
    mbalekake a + b
aman fungsi tambah_loro(n: utuh) -> utuh:
    mbalekake tambah(n, 2)
nulis tambah_loro(40)
""", "42\n"),
    ("nama-lama-variabel", """
iki tetep = 1
iki publik = 2
iki modul = 3
iki makro = 4
iki bebaya = 5
iki njaba = 6
iki ngasilake = 7
iki coba = 8
iki gabungan = 9
iki paket = 10
iki gawan = 11
iki ngendi = 12
iki dhewe = 13
iki tandha = 14
iki abstrak = 15
iki warisan = 16
iki aman = 17
nulis tetep + publik + modul + makro + bebaya + njaba + ngasilake + coba + gabungan + paket + gawan + ngendi + dhewe + tandha + abstrak + warisan + aman
""", "153\n"),
    ("nama-lama-fungsi", """
fungsi tetep() -> utuh:
    mbalekake 1
fungsi publik() -> utuh:
    mbalekake 2
fungsi modul() -> utuh:
    mbalekake 3
fungsi makro() -> utuh:
    mbalekake 4
fungsi bebaya() -> utuh:
    mbalekake 5
fungsi njaba() -> utuh:
    mbalekake 6
fungsi ngasilake() -> utuh:
    mbalekake 7
fungsi coba() -> utuh:
    mbalekake 8
fungsi gabungan() -> utuh:
    mbalekake 9
fungsi paket() -> utuh:
    mbalekake 10
fungsi gawan() -> utuh:
    mbalekake 11
fungsi ngendi() -> utuh:
    mbalekake 12
fungsi dhewe() -> utuh:
    mbalekake 13
fungsi tandha() -> utuh:
    mbalekake 14
fungsi abstrak() -> utuh:
    mbalekake 15
fungsi warisan() -> utuh:
    mbalekake 16
fungsi aman() -> utuh:
    mbalekake 17
nulis tetep() + publik() + modul() + makro() + bebaya() + njaba() + ngasilake() + coba() + gabungan() + paket() + gawan() + ngendi() + dhewe() + tandha() + abstrak() + warisan() + aman()
""", "153\n"),
    ("nama-lama-param-field", """
wangun Wadah:
    tetep: utuh
    publik: utuh
    modul: utuh
    makro: utuh
    bebaya: utuh
    njaba: utuh
    ngasilake: utuh
    coba: utuh
    gabungan: utuh
    paket: utuh
    gawan: utuh
    ngendi: utuh
    dhewe: utuh
    tandha: utuh
    abstrak: utuh
    warisan: utuh
    aman: utuh
fungsi gunggung(tetep: utuh, publik: utuh, modul: utuh, makro: utuh, bebaya: utuh, njaba: utuh, ngasilake: utuh, coba: utuh, gabungan: utuh, paket: utuh, gawan: utuh, ngendi: utuh, dhewe: utuh, tandha: utuh, abstrak: utuh, warisan: utuh, aman: utuh) -> utuh:
    mbalekake tetep + publik + modul + makro + bebaya + njaba + ngasilake + coba + gabungan + paket + gawan + ngendi + dhewe + tandha + abstrak + warisan + aman
iki w = Wadah { tetep: 1, publik: 1, modul: 1, makro: 1, bebaya: 1, njaba: 1, ngasilake: 1, coba: 1, gabungan: 1, paket: 1, gawan: 1, ngendi: 1, dhewe: 1, tandha: 1, abstrak: 1, warisan: 1, aman: 1 }
nulis gunggung(w.tetep, w.publik, w.modul, w.makro, w.bebaya, w.njaba, w.ngasilake, w.coba, w.gabungan, w.paket, w.gawan, w.ngendi, w.dhewe, w.tandha, w.abstrak, w.warisan, w.aman)
""", "17\n"),
]

NEGATIF = [
    ("tetep-ditugasi", "tetep WATES = 1\nWATES = 2\n"),
    ("tetep-pinjam-owah", "tetep WATES = 1\niki p = &owah WATES\nnulis *p\n"),
    ("tetep-div-nol", "tetep WATES = 1 / 0\nnulis WATES\n"),
    ("publik-privat-modul", """
modul itungan:
    fungsi rahasia() -> utuh:
        mbalekake 42
nulis itungan.rahasia()
"""),
    ("modul-nganggo-di-dalam", """
modul alat:
    nganggo sistem
    publik fungsi siji() -> utuh:
        mbalekake 1
nulis alat.siji()
"""),
    ("makro-tidak-ada", "ora_ana!(1)\n"),
    ("makro-rekursi", """
makro puter():
    puter!()
puter!()
"""),
    ("makro-privat-modul", """
modul alat:
    makro gawe(jeneng: nama, teks: ekspresi):
        fungsi jeneng() -> tulisan:
            mbalekake teks
alat.gawe!(salam_makro, "Halo")
nulis salam_makro()
"""),
    ("bebaya-njaba-di-luar", """
njaba "libc.so.6":
    fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"
nulis strlen_c("halo")
"""),
    ("bebaya-gabungan-konstruksi-di-luar", """
gabungan Nilai:
    angka: utuh
    pecahan: pecahan
iki nilai = Nilai { angka: 1 }
"""),
    ("bebaya-gabungan-baca-di-luar", """
gabungan Nilai:
    angka: utuh
    pecahan: pecahan
fungsi maca(nilai: Nilai) -> pecahan:
    mbalekake nilai.pecahan
nulis "ora tau"
"""),
    ("njaba-denylist", """
njaba "libc.so.6":
    fungsi mbebayani(s: &tulisan) -> utuh simbol "system"
bebaya:
    nulis mbebayani("echo halo")
"""),
    ("ngasilake-di-luar-generator", "ngasilake 1\n"),
    ("ngasilake-lokal-pungkasan", """
wangun Sumber:
    jeneng: tulisan
nglakoni Pungkasan kanggo Sumber:
    fungsi pungkasan(&owah awake):
        nulis "drop", awake.jeneng
fungsi angka() -> ngasilake<utuh>:
    iki s = Sumber { jeneng: "siji" }
    ngasilake 1
nulis angka()
"""),
    ("coba-tanpa-pitakon", """
coba:
    nulis "halo"
yen kliru e:
    nulis e
"""),
    ("gabungan-field-heap", """
gabungan Nilai:
    angka: utuh
    teks: tulisan
bebaya:
    iki nilai = Nilai { angka: 1 }
    nulis nilai.angka
"""),
    ("gabungan-dua-field", """
gabungan Nilai:
    angka: utuh
    pecahan: pecahan
bebaya:
    iki nilai = Nilai { angka: 1, pecahan: 1.5 }
    nulis nilai.angka
"""),
    ("gawan-wajib-sesudah", """
fungsi salam(jeneng: tulisan gawan "kanca", umur: utuh) -> tulisan:
    mbalekake jeneng
nulis salam()
"""),
    ("ngendi-tidak-memenuhi", """
wangun Kotak:
    isi: utuh
fungsi paling_gedhe<T>(a: T, b: T) -> T ngendi T: BisaUrut:
    mbalekake a
nulis paling_gedhe(Kotak { isi: 1 }, Kotak { isi: 2 }).isi
"""),
    ("tandha-tidak-dikenal", """
kanggo i ing 1 nganti 3:
    mandheg ora_ana
"""),
    ("tandha-duplikat-aktif", """
tandha njaba:
    kanggo i ing 1 nganti 3:
        tandha njaba:
            kanggo j ing 1 nganti 3:
                nulis i, j
"""),
    ("abstrak-konstruksi-langsung", """
abstrak wangun Kewan:
    publik jeneng: tulisan
    fungsi swara(awake) -> tulisan
iki kewan = Kewan { jeneng: "Milo" }
nulis kewan.jeneng
"""),
    ("warisan-cara-abstrak-belum", """
abstrak wangun Kewan:
    publik jeneng: tulisan
    fungsi swara(awake) -> tulisan
wangun Kucing warisan Kewan:
    swara_kucing: tulisan
iki milo = Kucing { jeneng: "Milo", swara_kucing: "meong" }
nulis milo.jeneng
"""),
    ("warisan-override-tanpa-penanda", """
abstrak wangun Kewan:
    publik jeneng: tulisan
    fungsi sapa(awake) -> tulisan:
        mbalekake awake.jeneng
wangun Kucing warisan Kewan:
    swara_kucing: tulisan
nglakoni Kucing:
    fungsi sapa(awake) -> tulisan:
        mbalekake "Meong"
iki milo = Kucing { jeneng: "Milo", swara_kucing: "meong" }
nulis milo.sapa()
"""),
    ("aman-melanggar-bebaya", """
aman fungsi mbebayani() -> utuh:
    bebaya:
        mbalekake 42
nulis mbebayani()
"""),
    ("aman-melanggar-njaba", """
njaba "libc.so.6":
    fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"
aman fungsi dawa(s: &tulisan) -> utuh:
    mbalekake strlen_c(s)
nulis dawa("halo")
"""),
]


def uji_paket(wadah):
    aplikasi = wadah / "paket-uji/aplikasi"
    itungan = wadah / "paket-uji/itungan"
    tulis(aplikasi, "jowo.proyek",
          "jeneng = aplikasi\nversi = 0.1.0\nutama = utama.jowo\n"
          "paket.itungan = ../itungan@^0.2.0\n")
    tulis(aplikasi, "alat.jowo",
          'fungsi salam() -> tulisan:\n    mbalekake "Halo saka dhewe"\n')
    tulis(aplikasi, "utama.jowo", """
nganggo paket.itungan
nganggo dhewe.alat
nulis itungan.tambah(2, 3)
nulis itungan.VERSI
nulis alat.salam()
""")
    tulis(itungan, "jowo.proyek",
          "jeneng = itungan\nversi = 0.2.0\nutama = utama.jowo\n")
    tulis(itungan, "utama.jowo", """
publik tetep VERSI: tulisan = "0.2.0"
fungsi rahasia() -> utuh:
    mbalekake 0
publik fungsi tambah(a: utuh, b: utuh) -> utuh:
    mbalekake a + b + rahasia()
""")
    r = jalan([JOWO, "kunci"], cwd=aplikasi)
    kunci = aplikasi / "jowo.kunci"
    priksa("paket jowo kunci", r.returncode == 0 and kunci.is_file()
           and "itungan" in kunci.read_text() and "0.2.0" in kunci.read_text(),
           r.stdout + r.stderr)
    positif(aplikasi, "paket-dhewe", (aplikasi / "utama.jowo").read_text(),
            "5\n0.2.0\nHalo saka dhewe\n")
    # Akses privat paket dependensi harus Bosok.
    sumber = tulis(aplikasi, "privat.jowo",
                   "nganggo paket.itungan\nnulis itungan.rahasia()\n")
    r = jalan([JOWO, sumber, "-o", aplikasi / "privat.binari"])
    teks = r.stdout + r.stderr
    priksa("paket privat ditolak", r.returncode != 0
           and "Bosok! Kode mu bosok!" in teks and "Ndandani:" in teks, teks)
    # Versi tidak memenuhi syarat harus ditolak jelas.
    tulis(itungan, "jowo.proyek",
          "jeneng = itungan\nversi = 0.3.0\nutama = utama.jowo\n")
    r = jalan([JOWO, aplikasi / "utama.jowo", "-o", aplikasi / "salah-versi.binari"])
    teks = r.stdout + r.stderr
    priksa("paket versi tidak cocok ditolak", r.returncode != 0
           and "0.3.0" in teks and "^0.2.0" in teks, teks)


def uji_trap_penunjuk(wadah):
    sumber = tulis(wadah, "trap-penunjuk.jowo", """
bebaya:
    nulis penunjuk_maca_utuh(penunjuk_kosong())
""")
    binari = wadah / "trap-penunjuk.binari"
    r = jalan([JOWO, sumber, "-o", binari])
    if r.returncode != 0:
        priksa("bebaya penunjuk kosong trap 101", False, r.stdout + r.stderr)
        return
    r = jalan([binari], timeout=30)
    priksa("bebaya penunjuk kosong trap 101", r.returncode == 101,
           f"kode={r.returncode} keluaran={r.stdout!r} galat={r.stderr!r}")


def uji_target(wadah):
    sumber = tulis(wadah, "target.jowo", """
tetep WATES = 42
gabungan Nilai:
    angka: utuh
    pecahan: pecahan
bebaya:
    iki nilai = Nilai { angka: WATES }
    nulis nilai.angka
""")
    for nama, target, akhiran in (
            ("aarch64", "aarch64-unknown-linux-musl", ""),
            ("windows", "x86_64-pc-windows-gnu", ".exe")):
        metu = wadah / f"target-{nama}{akhiran}"
        r = jalan([JOWO, "--target", target, sumber, "-o", metu])
        teks = r.stdout + r.stderr
        if nama == "windows" and r.returncode != 0 and "mingw" in teks:
            lewati("kompile target windows",
                   "kompile PE butuh mingw ing mesin iki; native PE "
                   "dibuktikan terpisah")
            continue
        priksa(f"kompile target {nama}", r.returncode == 0 and metu.is_file()
               and metu.stat().st_size > 0, teks)


def main():
    priksa("jowo ada", JOWO.is_file(), str(JOWO))
    if not JOWO.is_file():
        print(f"HASIL: {CACAH - len(GAGAL)}/{CACAH} lulus")
        return 1
    # Assert versi dinamis (tahan bump rilis berikutnya): versi
    # sumber dibaca dari modul.versi_kompiler() di kompiler/modul.jowo, versi
    # binari dari --version. Binari seed boleh lebih lama dari
    # sumber selama pengembangan, tidak boleh lebih baru, dan
    # tidak boleh lebih lama dari v0.20.0 (rilis 17 kata ini).
    # JOWO_VERSI_DIKAREPAKE mengunci persis untuk rilis.
    sumber = (OYOD / "kompiler/modul.jowo").read_text()
    m_sumber = re.search(r'fungsi versi_kompiler\(\) -> tulisan:\s*\n\s*'
                         r'mbalekake "(\d+\.\d+\.\d+)"', sumber)
    v_sumber = m_sumber.group(1) if m_sumber else ""
    r = jalan([JOWO, "--version"])
    m = re.match(r"jowo (\d+\.\d+\.\d+) — ", r.stdout)
    v_binari = m.group(1) if m else ""
    dikarepake = os.environ.get("JOWO_VERSI_DIKAREPAKE", "")
    priksa("versi binari semver >=0.20.0, ora ngluwihi versi sumber"
           + (f", persis {dikarepake}" if dikarepake else ""),
           r.returncode == 0 and bool(v_binari) and bool(v_sumber)
           and (0, 20, 0) <= tuple(int(x) for x in v_binari.split("."))
           <= tuple(int(x) for x in v_sumber.split("."))
           and (not dikarepake
                or v_binari == v_sumber == dikarepake),
           r.stdout + r.stderr + f" versi_sumber={v_sumber!r}")
    with tempfile.TemporaryDirectory(prefix="jowo-kata17-") as td:
        wadah = Path(td)
        for nama, kode, keluaran in POSITIF:
            positif(wadah, nama, kode, keluaran)
        for nama, kode in NEGATIF:
            negatif(wadah, nama, kode)
        uji_paket(wadah)
        uji_trap_penunjuk(wadah)
        uji_target(wadah)
    if LEWAT:
        print("DILEWATI: " + "; ".join(LEWAT))
    print(f"HASIL: {CACAH - len(GAGAL)}/{CACAH} lulus")
    return 1 if GAGAL else 0


if __name__ == "__main__":
    raise SystemExit(main())
