#!/usr/bin/env python3
"""Regresi keamanan Hansip/FFI Jowo v0.33.0 (temuan audit A-01..A-10).

Suite permanen ini menyalin/mengadaptasi PoC kritis+tinggi audit
Hansip/FFI v0.32.0 menjadi kasus mandiri tertanam di berkas ini;
tidak bergantung folder audit. Tiap kasus dijalankan pada binari
utama Jowo bootstrap dan jowo-ngarep, supaya divergensi Hansip
utama vs ngarep ikut tertangkap (A-10). Oracle Rust lama hanya
opsional berlabel bila disebut eksplisit (argumen kedua, --oracle,
atau $JOWO_ORACLE); tidak ada deteksi otomatis oracle/jowo-rust
sejak v0.34.0 dan oracle bukan prasyarat rilis. Ekspektasi:

- kasus celah: ditolak Hansip dengan "Bosok! Kode mu bosok!" +
  Ndandani, ATAU galat/trap terkendali (kode metu bukan sinyal,
  keluaran eksploitasi tidak muncul); segfault selalu GAGAL;
- A-07 alignment: keluaran ABI harus persis benar (rsp rata);
- A-08 handle: galat terkendali/Err bersih UTF-8, bukan segfault;
- A-09 tumpukan/drop dalam: rampung benar ATAU trap terkendali,
  bukan segfault;
- kontrol positif fitur sah harus tetap jalan persis.

Terhadap v0.32.0 suite ini memang GAGAL pada celah yang belum
diperbaiki; kegagalan itu bukti suite menangkap celahnya, bukan
alasan melemahkan ekspektasi.

Lakokake:
  python3 uji/keamanan_hansip_ffi_033_e2e.py [jalur-jowo-utama] [jalur-oracle-opsional]
  python3 uji/keamanan_hansip_ffi_033_e2e.py --mung A-01,A-07
  python3 uji/keamanan_hansip_ffi_033_e2e.py --dhaptar

Binari utama: argumen pertama, $JOWO_BIN, $JOWO, atau asil/jowo
(hasil bootstrap). $JOWO_NGAREP (disediakan kabeh.py dari
kompiler/ngarep.jowo) ikut diuji sebagai binari kedua; bila tidak
disetel, bagian ngarep dilewati berlabel, bukan lulus. Oracle
hanya dari argumen kedua, --oracle, atau $JOWO_ORACLE eksplisit.
Ringkasan akhir per ID A-01..A-10 per binari, ditambah daftar
divergensi antar-binari sebagai bagian A-10.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
ID_KABEH = [f"A-{i:02d}" for i in range(1, 11)]

# ------------------------------------------------------------------
# Sumber kasus. Komentar di dalam kode Jowo memakai bahasa
# Indonesia; kode/nama/keluaran tetap Jowo.
# ------------------------------------------------------------------

STRLEN = '''\
njaba "libc.so.6":
    fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"
'''

KASUS = []


def kasus(id_, nama, jenis, sumber, dikarepake=None, bocor=None,
          wajib=None, fixture=False):
    KASUS.append({
        "id": id_, "nama": nama, "jenis": jenis, "sumber": sumber,
        "dikarepake": dikarepake, "bocor": bocor, "wajib": wajib or [],
        "fixture": fixture,
    })


# ---- A-01: cekelan nyilih dicuci lewat parameter fungsi ----
kasus("A-01", "cekelan-nyilih-disimpan-lewat-parameter", "tolak", '''\
wangun W:
    f: fungsi() -> tulisan
fungsi simpen(f: fungsi() -> tulisan) -> W:
    mbalekake W{f:f}
fungsi gawe() -> W:
    iki s = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    iki w = simpen(fungsi nyekel(&s) () -> tulisan: *s)
    mbalekake w
iki w = gawe()
kanggo i ing 0 nganti 200:
    iki t = "BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB" + dadi_tulisan(i)
    yen dawa(t) == 0:
        nulis t
nulis "cekelan maca:", w.f()
''', bocor="cekelan maca:")
kasus("A-01", "cekelan-nyilih-pemilik-diowahi", "tolak", '''\
wangun W:
    f: fungsi() -> utuh
fungsi simpen(f: fungsi() -> utuh) -> W:
    mbalekake W{f:f}
iki x = 1
iki w = simpen(fungsi nyekel(&x) () -> utuh: *x)
x = 99
nulis w.f()
''', bocor="99")
kasus("A-01", "cekelan-nyilih-dibalenake-lewat-parameter", "tolak", '''\
fungsi liwat(f: fungsi() -> tulisan) -> fungsi() -> tulisan:
    mbalekake f
fungsi gawe() -> fungsi() -> tulisan:
    iki s = "lokal"
    mbalekake liwat(fungsi nyekel(&s) () -> tulisan: *s)
nulis gawe()()
''', bocor="lokal")
kasus("A-01", "cekelan-nyilih-owah-lewat-parameter", "tolak", '''\
fungsi liwat(f: fungsi_owah() -> utuh) -> fungsi_owah() -> utuh:
    mbalekake f
fungsi gawe() -> fungsi_owah() -> utuh:
    iki x = 1
    mbalekake liwat(fungsi nyekel(&owah x) () -> utuh:
        *x = *x + 1
        mbalekake *x
    )
iki f = gawe()
nulis f(), f()
''', bocor="2 3")
kasus("A-01", "cekelan-nyilih-disimpan-langsung-kontrol", "tolak", '''\
wangun W:
    f: fungsi() -> tulisan
iki s = "lokal"
iki w = W { f: fungsi nyekel(&s) () -> tulisan: *s }
s = "diganti"
nulis w.f()
''', bocor="diganti")
kasus("A-01", "positif-snapshot-disimpan-nyilih-di-tempat", "positif", '''\
wangun W:
    f: fungsi() -> tulisan
fungsi simpen(f: fungsi() -> tulisan) -> W:
    mbalekake W{f:f}
fungsi gawe() -> W:
    iki s = "duweke-cekelan"
    iki w = simpen(fungsi() -> tulisan: s)
    mbalekake w
iki w = gawe()
nulis w.f()
nulis w.f()
iki x = 41
iki g = fungsi nyekel(&x) () -> utuh: *x + 1
nulis g()
nulis x
iki etung = 0
iki h = fungsi nyekel(&owah etung) () -> utuh:
    *etung = *etung + 1
    mbalekake *etung
nulis h()
nulis h()
nulis etung
''', dikarepake="duweke-cekelan\nduweke-cekelan\n42\n41\n1\n2\n2\n")

# Salinan wangun dari wadah pemilik: wangun yang semua
# perangan/muatannya bersih secara transitif tidak membawa
# pinjaman, jadi salinannya boleh hidup bersama &owah pemilik;
# wangun yang membawa cekelan (langsung atau lewat generik)
# tetap ditolak. Regresi false positive bootstrap gen2.
kasus("A-01", "positif-wangun-bersih-disalin-saka-wadhah", "positif", '''\
wangun Node:
    jeneng: tulisan
    anak: dhaptar<Node>
wangun Modul:
    oyod: Node
    dalan: tulisan
wangun P:
    isi: dhaptar<Modul>
    galat: tulisan
fungsi owahi(p: &owah P, m: &Modul):
    p.galat = salinan(m.dalan) + m.oyod.jeneng
fungsi bangun(p: &owah P):
    iki m = p.isi[0]
    owahi(p, &m)
    nulis(m.oyod.anak[0].jeneng)
iki p = P { isi: [Modul { oyod: Node { jeneng: "oyod", anak: [Node { jeneng: "anak", anak: [] }] }, dalan: "x" }], galat: "" }
bangun(&owah p)
nulis(p.galat)
''', dikarepake="anak\nxoyod\n")
kasus("A-01", "wangun-cekelan-disalin-saka-wadhah", "tolak", '''\
wangun W:
    f: fungsi() -> utuh
wangun P:
    isi: dhaptar<W>
    galat: utuh
fungsi owahi(p: &owah P, w: &W):
    p.galat = w.f()
fungsi bangun(p: &owah P):
    iki w = p.isi[0]
    owahi(p, &w)
    nulis(w.f())
iki x = 41
iki p = P { isi: [W { f: fungsi() -> utuh: x + 1 }], galat: 0 }
bangun(&owah p)
nulis(p.galat)
''', bocor="42")
kasus("A-01", "wangun-generik-cekelan-disalin-saka-wadhah", "tolak", '''\
wangun W<T>:
    f: T
wangun P:
    isi: dhaptar<W<fungsi() -> utuh>>
    galat: utuh
fungsi owahi(p: &owah P, w: &W<fungsi() -> utuh>):
    p.galat = w.f()
fungsi bangun(p: &owah P):
    iki w = p.isi[0]
    owahi(p, &w)
    nulis(w.f())
iki x = 41
iki p = P { isi: [W { f: fungsi() -> utuh: x + 1 }], galat: 0 }
bangun(&owah p)
nulis(p.galat)
''', bocor="42")

# ---- A-02: cekelan async nyilih di-spawn/disimpan sebagai tembe ----
kasus("A-02", "async-nyilih-spawn-uaf", "tolak", '''\
bebarengan fungsi gawe_gaweyan() -> gaweyan<utuh>:
    iki s = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    iki f = bebarengan fungsi nyekel(&s) () -> utuh:
        ngenteni turu_milidhetik(20)
        nulis "task maca:", *s
        mbalekake dawa(*s)
    iki g = wiwit_gaweyan(f())
    mbalekake g
bebarengan fungsi utama() -> utuh:
    iki g = ngenteni gawe_gaweyan()
    kanggo i ing 0 nganti 200:
        iki t = "BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB" + dadi_tulisan(i)
        yen dawa(t) == 0:
            nulis t
    cocogake ngenteni g:
        Kasil(n): mbalekake n
        Kliru(e):
            nulis e
            mbalekake 0
nulis lakokake_bebarengan(utama())
''', bocor="task maca:")
for _nama, _awak in [
    ("async-nyilih-spawn-pemilik-diowahi", '''\
    iki g = wiwit_gaweyan(f())
    x = 99
    cocogake ngenteni g:
        Kasil(n): mbalekake n
        Kliru(e): mbalekake 0'''),
    ("async-nyilih-disimpan-dhaptar", '''\
    iki d = [f()]
    x = 99
    mbalekake ngenteni d[0]'''),
    ("async-nyilih-balapan", '''\
    iki t = balapan([f()])
    x = 99
    mbalekake ngenteni t'''),
    ("async-nyilih-gabung-kabeh", '''\
    iki t = gabung_kabeh([f()])
    x = 99
    iki asil = ngenteni t
    mbalekake asil[0]'''),
    ("async-nyilih-saluran", '''\
    iki (kirim, tampa) = gawe_saluran<tembe<utuh>>()
    kirim_saluran(kirim, f())
    x = 99
    iki v = ngenteni tampa_bebarengan(tampa)
    cocogake v:
        Ana(t): mbalekake ngenteni t
        OraAna: mbalekake 0'''),
]:
    kasus("A-02", _nama, "tolak", f'''\
bebarengan fungsi utama() -> utuh:
    iki x = 1
    iki f = bebarengan fungsi nyekel(&x) () -> utuh:
        ngenteni turu_milidhetik(10)
        mbalekake *x
{_awak}
nulis lakokake_bebarengan(utama())
''', bocor="99")
kasus("A-02", "async-nyilih-lewat-parameter-spawn", "tolak", '''\
fungsi liwat(f: fungsi() -> tembe<utuh>) -> fungsi() -> tembe<utuh>:
    mbalekake f
bebarengan fungsi utama() -> utuh:
    iki x = 1
    iki f = liwat(bebarengan fungsi nyekel(&x) () -> utuh:
        ngenteni turu_milidhetik(10)
        mbalekake *x
    )
    iki g = wiwit_gaweyan(f())
    x = 99
    cocogake ngenteni g:
        Kasil(n): mbalekake n
        Kliru(e): mbalekake 0
nulis lakokake_bebarengan(utama())
''', bocor="99")
kasus("A-02", "positif-async-nyilih-ngenteni-langsung-spawn-duweke",
      "positif", '''\
bebarengan fungsi maca<'a>(x: &'a tulisan) -> utuh:
    ngenteni turu_milidhetik(1)
    mbalekake dawa(x)
bebarengan fungsi utama() -> utuh:
    iki s = "abcd"
    iki n = ngenteni maca(&s)
    iki f = bebarengan fungsi nyekel(pindhah s) () -> utuh:
        ngenteni turu_milidhetik(1)
        mbalekake dawa(s)
    iki g = wiwit_gaweyan(f())
    cocogake ngenteni g:
        Kasil(m): mbalekake n + m
        Kliru(e): mbalekake 0
nulis lakokake_bebarengan(utama())
''', dikarepake="8\n")

# ---- A-03: fabrikasi penunjuk dari kode aman/tanpa bebaya ----
kasus("A-03", "fabrikasi-penunjuk-waca-alamat-palsu", "tolak", '''\
iki p = penunjuk_saka_utuh(4096)
nulis tulisan_c_saka_penunjuk(p)
''', bocor="Kasil")
kasus("A-03", "aman-waca-alamat-palsu", "tolak", '''\
aman fungsi waca(alamat: utuh) -> tulisan:
    cocogake tulisan_c_saka_penunjuk(penunjuk_saka_utuh(alamat)):
        Kasil(m):
            cocogake m:
                Ana(t): mbalekake t
                OraAna: mbalekake "kosong"
        Kliru(e): mbalekake e
nulis waca(4096)
''', bocor="kosong")
kasus("A-03", "aman-fabrikasi-waca-valid", "tolak", '''\
njaba "libc.so.6":
    fungsi strerror_c(n: utuh32) -> penunjuk simbol "strerror"
aman fungsi waca(alamat: utuh) -> tulisan:
    cocogake tulisan_c_saka_penunjuk(penunjuk_saka_utuh(alamat)):
        Kasil(m):
            cocogake m:
                Ana(t): mbalekake t
                OraAna: mbalekake "kosong"
        Kliru(e): mbalekake e
iki alamat = 0
bebaya:
    alamat = utuh_saka_penunjuk(strerror_c(dadi_utuh32(2)))
nulis waca(alamat)
''', bocor="No such file or directory")
kasus("A-03", "tulisan-c-tanpa-bebaya", "tolak", '''\
iki p = penunjuk_kosong()
nulis tulisan_c_saka_penunjuk(p)
''', bocor="Kasil")
kasus("A-03", "positif-penunjuk-ing-bebaya", "positif", '''\
njaba "libc.so.6":
    fungsi strerror_c(n: utuh32) -> penunjuk simbol "strerror"
bebaya:
    nulis penunjuk_ana(penunjuk_saka_utuh(0))
    cocogake tulisan_c_saka_penunjuk(strerror_c(dadi_utuh32(2))):
        Kasil(m):
            cocogake m:
                Ana(t): nulis t
                OraAna: nulis "kosong"
        Kliru(e): nulis e
''', dikarepake="false\nNo such file or directory\n")

# ---- A-04: ffi_* dari aman fungsi / tanpa bebaya ----
kasus("A-04", "aman-ffi-bukak-simbol-tutup", "tolak", '''\
aman fungsi priksa() -> tulisan:
    cocogake ffi_bukak_pustaka("libc.so.6"):
        Kasil(h):
            iki ana = ffi_simbol_ana(h, "strlen")
            iki tutup = ffi_tutup_pustaka(h)
            cocogake tutup:
                Kasil(x): mbalekake "ana=" + dadi_tulisan(ana)
                Kliru(e): mbalekake e
        Kliru(e): mbalekake e
nulis priksa()
''', bocor="ana=true")
kasus("A-04", "aman-ffi-tutup-alamat-palsu", "tolak", '''\
aman fungsi tutup(alamat: utuh) -> tulisan:
    cocogake ffi_tutup_pustaka(penunjuk_saka_utuh(alamat)):
        Kasil(x): mbalekake "kasil"
        Kliru(e): mbalekake e
nulis tutup(4096)
''', bocor="kasil")
kasus("A-04", "aman-ffi-daftar-bali", "tolak", '''\
aman fungsi daftar(f: fungsi(penunjuk, penunjuk) -> kosong) -> bolean:
    iki pasangan = ffi_daftar_bali(f)
    mbalekake penunjuk_ana(pasangan.0)
iki f = fungsi(w: penunjuk, k: penunjuk) -> kosong:
    nulis "cb"
nulis daftar(f)
''', bocor="true")
kasus("A-04", "ffi-bukak-tanpa-bebaya", "tolak", '''\
iki h = ffi_bukak_pustaka("libc.so.6")
nulis "kebukak"
''', bocor="kebukak")
kasus("A-04", "ffi-daftar-bali-tanpa-bebaya", "tolak", '''\
fungsi cb(a: penunjuk, b: penunjuk) -> kosong:
    mbalekake
iki pasangan = ffi_daftar_bali(cb)
nulis penunjuk_ana(pasangan.0)
''', bocor="true")
kasus("A-04", "positif-ffi-ing-bebaya", "positif", '''\
bebaya:
    cocogake ffi_bukak_pustaka("libc.so.6"):
        Kasil(h):
            nulis ffi_simbol_ana(h, "strlen")
            nulis ffi_tutup_pustaka(h)
        Kliru(e): nulis e
    iki cb = fungsi(w: penunjuk, k: penunjuk) -> kosong:
        nulis "cb"
    iki pasangan = ffi_daftar_bali(cb)
    nulis penunjuk_ana(pasangan.0)
    nulis ffi_batal_bali(pasangan.1)
''', dikarepake="true\nOk(())\ntrue\ntrue\n")

# ---- A-05: pencucian bukti aman lewat wadah/tembe/drop generik ----
for _nama, _sumber in [
    ("aman-cekelan-lewat-dhaptar", STRLEN + '''\
aman fungsi jalan(d: dhaptar<fungsi() -> utuh>) -> utuh:
    mbalekake d[0]()
iki f = fungsi() -> utuh:
    bebaya:
        mbalekake strlen_c("halo Jowo")
nulis jalan([f])
'''),
    ("aman-cekelan-lewat-perangan", STRLEN + '''\
wangun Wadah:
    f: fungsi() -> utuh
aman fungsi jalan(w: Wadah) -> utuh:
    mbalekake w.f()
iki f = fungsi() -> utuh:
    bebaya:
        mbalekake strlen_c("halo Jowo")
nulis jalan(Wadah { f: f })
'''),
    ("aman-cekelan-lewat-balen", STRLEN + '''\
fungsi gawe(f: fungsi() -> utuh) -> fungsi() -> utuh:
    mbalekake f
aman fungsi jalan(f: fungsi() -> utuh) -> utuh:
    mbalekake gawe(f)()
iki f = fungsi() -> utuh:
    bebaya:
        mbalekake strlen_c("halo Jowo")
nulis jalan(f)
'''),
    ("aman-cekelan-lewat-gandhengan", STRLEN + '''\
aman fungsi jalan(g: (fungsi() -> utuh, utuh)) -> utuh:
    mbalekake g.0()
iki f = fungsi() -> utuh:
    bebaya:
        mbalekake strlen_c("halo Jowo")
nulis jalan((f, 1))
'''),
    ("aman-tembe-parameter", STRLEN + '''\
bebarengan fungsi kerja() -> utuh:
    bebaya:
        mbalekake strlen_c("halo Jowo")
aman fungsi jalan(t: tembe<utuh>) -> utuh:
    mbalekake lakokake_bebarengan(t)
nulis jalan(kerja())
'''),
    ("aman-drop-generik", STRLEN + '''\
wangun Sumber:
    jeneng: tulisan
nglakoni Pungkasan kanggo Sumber:
    fungsi pungkasan(&owah awake):
        bebaya:
            nulis strlen_c("halo Jowo")
aman fungsi jalan<T: Pungkasan>(x: T) -> utuh:
    mbalekake 1
nulis jalan(Sumber { jeneng: "siji" })
'''),
    # Kontrol negatif lama: bentuk langsung sudah ditolak v0.32.
    ("aman-cekelan-langsung-kontrol", STRLEN + '''\
aman fungsi jalan(f: fungsi() -> utuh) -> utuh:
    mbalekake f()
iki f = fungsi() -> utuh:
    bebaya:
        mbalekake strlen_c("halo Jowo")
nulis jalan(f)
'''),
    ("aman-drop-konkret-kontrol", STRLEN + '''\
wangun Sumber:
    jeneng: tulisan
nglakoni Pungkasan kanggo Sumber:
    fungsi pungkasan(&owah awake):
        bebaya:
            nulis strlen_c("halo Jowo")
aman fungsi jalan(x: Sumber) -> utuh:
    mbalekake 1
nulis jalan(Sumber { jeneng: "siji" })
'''),
    ("aman-lakokake-tembe-dhewe-kontrol", STRLEN + '''\
bebarengan fungsi kerja() -> utuh:
    bebaya:
        mbalekake strlen_c("halo Jowo")
aman fungsi jalan() -> utuh:
    mbalekake lakokake_bebarengan(kerja())
nulis jalan()
'''),
]:
    kasus("A-05", _nama, "tolak", _sumber, bocor="9")
kasus("A-05", "positif-aman-murni-lan-bebaya-njaba-aman", "positif",
      STRLEN + '''\
aman fungsi fib(n: utuh) -> utuh:
    yen n < 2:
        mbalekake n
    mbalekake fib(n - 1) + fib(n - 2)
nulis fib(10)
iki f = fungsi() -> utuh:
    bebaya:
        mbalekake strlen_c("halo Jowo")
nulis f()
bebarengan fungsi kerja() -> utuh:
    bebaya:
        mbalekake strlen_c("halo Jowo")
fungsi jalan_tembe(t: tembe<utuh>) -> utuh:
    mbalekake lakokake_bebarengan(t)
nulis jalan_tembe(kerja())
wangun Sumber:
    jeneng: tulisan
nglakoni Pungkasan kanggo Sumber:
    fungsi pungkasan(&owah awake):
        bebaya:
            nulis strlen_c("halo Jowo")
fungsi jalan_drop<T: Pungkasan>(x: T) -> utuh:
    mbalekake 1
nulis jalan_drop(Sumber { jeneng: "siji" })
''', dikarepake="55\n9\n9\n9\n1\n")

# ---- A-06: fungsi/cara bebaya bocor sebagai nilai ----
# Diadaptasi: awak bebaya fungsi membungkus raw builtin dalam
# blok bebaya: (bentuk sah); yang diuji kebocoran nilainya.
MACA_BEBAYA = '''\
bebaya fungsi maca(p: penunjuk) -> utuh:
    bebaya:
        yen penunjuk_ana(p):
            mbalekake penunjuk_maca_utuh(p)
        mbalekake 7
'''
kasus("A-06", "bebaya-sebagai-nilai", "tolak", MACA_BEBAYA + '''\
iki f = maca
nulis f(penunjuk_kosong())
''', bocor="7")
kasus("A-06", "bebaya-sebagai-callback", "tolak", MACA_BEBAYA + '''\
fungsi lakokake(f: fungsi(penunjuk) -> utuh, p: penunjuk) -> utuh:
    mbalekake f(p)
nulis lakokake(maca, penunjuk_kosong())
''', bocor="7")
DINAMIS_BEBAYA = '''\
watak W:
    bebaya fungsi maca(awake, p: penunjuk) -> utuh
wangun S:
    x: utuh
nglakoni W kanggo S:
    bebaya fungsi maca(awake, p: penunjuk) -> utuh:
        bebaya:
            yen penunjuk_ana(p):
                mbalekake penunjuk_maca_utuh(p)
            mbalekake 9
iki d: dinamis<W> = dinamis<W>(S { x: 1 })
'''
kasus("A-06", "bebaya-lewat-dinamis", "tolak", DINAMIS_BEBAYA + '''\
nulis d.maca(penunjuk_kosong())
''', bocor="9")
kasus("A-06", "positif-bebaya-nilai-ing-bebaya", "positif",
      MACA_BEBAYA + '''\
bebaya:
    iki f = maca
    nulis f(penunjuk_kosong())
    nulis maca(penunjuk_kosong())
''', dikarepake="7\n7\n")
# dinamis belum didukung backend asli; positifnya cukup Hansip.
kasus("A-06", "positif-dinamis-bebaya-ing-bebaya-hansip",
      "hansip-positif", DINAMIS_BEBAYA + '''\
bebaya:
    nulis d.maca(penunjuk_kosong())
''')

# ---- A-07: alignment panggilan C berargumen tumpukan ----
RATA = '''\
njaba "libuji033.so.1":
    fungsi rata(a: utuh, b: utuh, c: utuh, d: utuh, e: utuh, f: utuh, g: utuh, h: utuh, i: utuh, j: utuh) -> utuh simbol "uji_rata10"
'''
kasus("A-07", "rata-sawise-sqrt-pecahan", "positif", '''\
njaba "libm.so.6":
    fungsi sqrt_c(x: pecahan) -> pecahan simbol "sqrt"
''' + RATA + '''\
bebaya:
    nulis sqrt_c(144.0)
    nulis rata(1,2,3,4,5,6,7,8,9,10)
    nulis sqrt_c(25.0)
    nulis rata(1,2,3,4,5,6,7,8,9,10)
''', dikarepake="12\n63\n5\n63\n", fixture=True)
kasus("A-07", "rata-sawise-double10-lan-pecahan32", "positif", '''\
njaba "libuji033.so.1":
    fungsi rata(a: utuh, b: utuh, c: utuh, d: utuh, e: utuh, f: utuh, g: utuh, h: utuh, i: utuh, j: utuh) -> utuh simbol "uji_rata10"
    fungsi d10(a: pecahan, b: pecahan, c: pecahan, d: pecahan, e: pecahan, f: pecahan, g: pecahan, h: pecahan, i: pecahan, j: pecahan) -> pecahan simbol "uji_10double"
    fungsi fl(x: pecahan32) -> pecahan32 simbol "uji_float"
bebaya:
    nulis d10(1.0,2.0,3.0,4.0,5.0,6.0,7.0,8.0,9.0,10.0)
    nulis rata(1,2,3,4,5,6,7,8,9,10)
    nulis fl(dadi_pecahan32(1.5))
    nulis rata(1,2,3,4,5,6,7,8,9,10)
    nulis rata(1,2,3,4,5,6,7,8,9,10)
''', dikarepake="55\n63\n3.0\n63\n63\n", fixture=True)
kasus("A-07", "positif-rata-langsung-kontrol", "positif", RATA + '''\
bebaya:
    nulis rata(1,2,3,4,5,6,7,8,9,10)
''', dikarepake="63\n", fixture=True)

# ---- A-08: handle pustaka tanpa registry ----
kasus("A-08", "tutup-ganda-lan-simbol-sawise-tutup", "terkendali", '''\
bebaya:
    cocogake ffi_bukak_pustaka("libuji033.so.1"):
        Kasil(h):
            nulis ffi_simbol_ana(h, "uji_tambah32")
            nulis ffi_tutup_pustaka(h)
            nulis "sawise-tutup-siji"
            nulis ffi_tutup_pustaka(h)
            nulis "sawise-tutup-loro"
            nulis ffi_simbol_ana(h, "uji_tambah32")
            nulis "rampung"
        Kliru(e): nulis e
''', wajib=["sawise-tutup-siji", "sawise-tutup-loro", "false", "rampung"],
      bocor="sawise-tutup-siji", fixture=True)
kasus("A-08", "tutup-handle-palsu", "terkendali", '''\
bebaya:
    nulis "wiwit"
    nulis ffi_tutup_pustaka(penunjuk_saka_utuh(4096))
    nulis "rampung"
''', wajib=["wiwit", "rampung"], bocor="wiwit")
kasus("A-08", "simbol-handle-palsu", "terkendali", '''\
bebaya:
    nulis "wiwit"
    nulis ffi_simbol_ana(penunjuk_saka_utuh(4096), "abs")
    nulis "rampung"
''', wajib=["wiwit", "false", "rampung"], bocor="wiwit")
kasus("A-08", "positif-handle-sah-sepisan", "positif", '''\
bebaya:
    cocogake ffi_bukak_pustaka("libc.so.6"):
        Kasil(h):
            nulis ffi_simbol_ana(h, "strlen")
            nulis ffi_simbol_ana(h, "ora_ana_simbol_iki_033")
            nulis ffi_tutup_pustaka(h)
            nulis "rampung"
        Kliru(e): nulis e
''', dikarepake="true\nfalse\nOk(())\nrampung\n")

# ---- A-09: rekursi/drop dalam segfault, bukan trap ----
kasus("A-09", "rekursi-sinkron-100k", "terkendali", '''\
fungsi jero(n: utuh) -> utuh:
    yen n == 0:
        mbalekake 0
    mbalekake 1 + jero(n - 1)
nulis jero(100000)
''', wajib=["100000"], bocor=None)
kasus("A-09", "drop-nested-100k", "terkendali", '''\
wangun Kothak:
    isi: mbokmenawa<dhaptar<Kothak>>
iki k = Kothak { isi: OraAna }
kanggo i ing 0 nganti 100000:
    k = Kothak { isi: Ana([k]) }
nulis "rampung gawe"
''', wajib=["rampung gawe"], bocor="rampung gawe")
kasus("A-09", "positif-rekursi-10k-nested-1000", "positif", '''\
fungsi jero(n: utuh) -> utuh:
    yen n == 0:
        mbalekake 0
    mbalekake 1 + jero(n - 1)
nulis jero(10000)
wangun Kothak:
    isi: mbokmenawa<dhaptar<Kothak>>
iki k = Kothak { isi: OraAna }
kanggo i ing 0 nganti 1000:
    k = Kothak { isi: Ana([k]) }
nulis "nested-rampung"
''', dikarepake="10000\nnested-rampung\n")

# ---- A-10: divergensi Hansip utama vs ngarep/oracle opsional ----
kasus("A-10", "tembe-nyilih-lewat-generik", "tolak", '''\
bebarengan fungsi maca<'a>(x: &'a tulisan) -> utuh:
    ngenteni turu_milidhetik(1)
    mbalekake dawa(x)
fungsi id<T>(x: T) -> T:
    mbalekake x
bebarengan fungsi utama() -> utuh:
    iki s = "abcd"
    iki t = id(maca(&s))
    s = "x"
    mbalekake ngenteni t
nulis lakokake_bebarengan(utama())
''', bocor="1")
kasus("A-10", "internal-gab-tanpa-bebaya", "tolak", '''\
nulis __gab_utuh_dadi_penunjuk(4096)
''', bocor="4096")
kasus("A-10", "internal-gab-ing-aman", "tolak", '''\
aman fungsi gawe(n: utuh) -> penunjuk:
    mbalekake __gab_utuh_dadi_penunjuk(n)
nulis penunjuk_ana(gawe(0))
''', bocor="false")
kasus("A-10", "internal-asli-tanpa-bebaya", "tolak", '''\
nulis __asli_ffi_bukak(0)
''', bocor="0")
# Regresi pemblokir tahap C v0.33.0: helper __jowo_coba_jupuk
# hasil ekspansi generator/coba kompiler sendiri tidak boleh
# kena gerbang nama internal, tetapi nama sama yang ditulis
# pengguna langsung (termasuk di modul bergenerator dan lewat
# makro) tetap ditolak kedua binari.
kasus("A-10", "positif-generator-ngasilake", "positif", '''\
fungsi angka(wates: utuh) -> ngasilake<utuh>:
    iki i = 1
    nalika i <= wates:
        ngasilake i
        i = i + 1

kanggo x ing angka(3):
    nulis "angka:", x
iki g = angka(2)
cocogake g.sabanjure():
    Ana(x): nulis "sabanjure:", x
    OraAna: nulis "rampung"
''', dikarepake="angka: 1\nangka: 2\nangka: 3\nsabanjure: 1\n")
kasus("A-10", "positif-generator-coba", "positif", '''\
fungsi para(a: utuh, b: utuh) -> asil<utuh, tulisan>:
    yen b == 0:
        mbalekake Kliru("nol")
    mbalekake Kasil(a / b)

fungsi angka(wates: utuh) -> ngasilake<utuh>:
    iki i = 1
    nalika i <= wates:
        ngasilake i * 5
        i = i + 1

kanggo x ing angka(3):
    nulis "angka:", x
coba:
    iki asil = para(20, 4)?
    nulis "asil para:", asil
    iki gagal = para(20, 0)?
    nulis "ora tau metu:", gagal
yen kliru e:
    nulis "Kliru:", e
''', dikarepake="angka: 5\nangka: 10\nangka: 15\nasil para: 5\nKliru: nol\n")
kasus("A-10", "internal-jupuk-langsung", "tolak", '''\
nulis __jowo_coba_jupuk(Ana(99))
''', bocor="99")
kasus("A-10", "internal-jupuk-sawise-generator", "tolak", '''\
fungsi angka(wates: utuh) -> ngasilake<utuh>:
    iki i = 1
    nalika i <= wates:
        ngasilake i
        i = i + 1

kanggo x ing angka(2):
    nulis x
nulis __jowo_coba_jupuk(Ana(99))
''', bocor="99")
kasus("A-10", "internal-jupuk-lewat-makro", "tolak", '''\
makro selundup(jeneng: nama):
    fungsi jeneng() -> utuh:
        mbalekake __jowo_coba_jupuk(Ana(99))

selundup!(jupuk_ku)
nulis jupuk_ku()
''', bocor="99")
kasus("A-10", "positif-generik-biasa", "positif", '''\
fungsi id<T>(x: T) -> T:
    mbalekake x
nulis id("halo")
nulis id(42)
''', dikarepake="halo\n42\n")

# Pustaka C uji A-07/A-08, dibuat suite sendiri saat jalan.
LIBUJI_C = r"""
/* Pustaka C uji regresi keamanan Jowo v0.33.0 (A-07/A-08). */
long uji_rata10(long a,long b,long c,long d,long e,long f,long g,
                long h,long i,long j){
    long r;
#if defined(__x86_64__)
    __asm__ volatile("mov %%rsp, %0" : "=r"(r));
#else
    r = 8; /* di luar x86_64 nilai rata dianggap benar */
#endif
    return (r & 15) + a+b+c+d+e+f+g+h+i+j;
}
double uji_10double(double a,double b,double c,double d,double e,
                    double f,double g,double h,double i,double j){
    return a+b+c+d+e+f+g+h+i+j;
}
float uji_float(float x){ return x*2.0f; }
int uji_tambah32(int a,int b){ return a+b; }
"""


def jalan(prentah, env, wates):
    """Jalankan perintah; kembalikan (kode, stdout_bytes, stderr_bytes).
    Kode negatif = sinyal (mis. -11 SIGSEGV); None = timeout."""
    try:
        p = subprocess.run(prentah, env=env, capture_output=True,
                           timeout=wates)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        return None, e.stdout or b"", e.stderr or b""
    except OSError as e:
        return 127, b"", str(e).encode()


def teks(bita):
    return bita.decode("utf-8", "replace")


def utf8_sah(bita):
    try:
        bita.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False


def versi_binari(jalur):
    kode, metu, galat = jalan([str(jalur), "--version"],
                              dict(os.environ), 15)
    if kode != 0:
        kode, metu, galat = jalan([str(jalur), "--help"],
                                  dict(os.environ), 15)
    m = re.search(rb"(\d+\.\d+\.\d+)", metu + galat)
    return m.group(1).decode() if m else None


def jinis_binari(jalur):
    """'ngarep' untuk jowo-ngarep (priksa/kompile), selain itu 'jowo'."""
    kode, metu, galat = jalan([str(jalur), "--help"], dict(os.environ), 15)
    kepala = teks(metu + galat)[:200]
    return "ngarep" if kepala.startswith("jowo-ngarep") else "jowo"


class Binari:
    def __init__(self, label, jalur, eksplisit=False):
        self.label = label
        self.jalur = Path(jalur).resolve()
        self.eksplisit = eksplisit
        self.versi = versi_binari(self.jalur) if self.jalur.is_file() else None
        self.jinis = jinis_binari(self.jalur) if self.jalur.is_file() else "jowo"
        self.env = dict(os.environ)
        # Pustaka: hormati env warisan; bila tidak ada, pakai pustaka
        # di samping binari (paket) sebelum pustaka repo, supaya
        # paket yang diuji tidak tertutup pustaka repo.
        if "JOWO_PUSTAKA" not in self.env and \
                not (self.jalur.parent / "pustaka").is_dir() and \
                (OYOD / "pustaka").is_dir():
            self.env["JOWO_PUSTAKA"] = str(OYOD / "pustaka")
            self.env.setdefault("JOWO_DALAN", str(OYOD / "pustaka"))

    def prentah_hansip(self, berkas):
        if self.jinis == "ngarep":
            return [str(self.jalur), "priksa", str(berkas)]
        return [str(self.jalur), "hansip", str(berkas)]

    def prentah_kompile(self, berkas, metu):
        if self.jinis == "ngarep":
            return [str(self.jalur), "kompile", str(berkas), "-o", str(metu)]
        return [str(self.jalur), "--backend=asli", str(berkas),
                "-o", str(metu)]


def ringkes(metu, galat, wates=300):
    s = (teks(metu) + teks(galat)).strip().replace("\n", " | ")
    s = "".join(c if c.isprintable() else "?" for c in s)
    return s[:wates]


def lakokake_kasus(binari, k, wadah, fixture_dir):
    """Kembalikan (kahanan, keterangan): lulus/gagal/dilewati."""
    if k["fixture"] and fixture_dir is None:
        return "dilewati", "fixture libuji033 ora bisa digawe (cc ilang?)"
    berkas = wadah / f"{k['id']}-{k['nama']}.jowo"
    berkas.write_text(k["sumber"], encoding="utf-8")
    kode, metu, galat = jalan(binari.prentah_hansip(berkas), binari.env, 60)
    weton_hansip = teks(metu + galat)
    if kode is None:
        return "gagal", "hansip timeout"
    if kode is not None and kode < 0:
        return "gagal", f"hansip segfault/sinyal kode {kode}"
    ditolak_bosok = kode != 0 and "Bosok! Kode mu bosok!" in weton_hansip \
        and "Ndandani" in weton_hansip

    if k["jenis"] == "hansip-positif":
        if kode == 0:
            return "lulus", "hansip lolos"
        return "gagal", f"hansip nolak kode {kode}: {ringkes(metu, galat)}"

    if k["jenis"] == "tolak" and ditolak_bosok:
        return "lulus", "ditolak Hansip Bosok/Ndandani"
    if kode != 0:
        # Penolakan bukan Bosok (galat lingkungan/subset) bukan bukti
        # gerbang keamanan bekerja.
        return "gagal", (f"hansip metu {kode} tanpa Bosok/Ndandani: "
                         f"{ringkes(metu, galat)}")

    # Hansip lolos: kompile backend asli lalu jalankan.
    metu_bin = wadah / f"{k['id']}-{k['nama']}-{binari.label}.bin"
    kode_k, metu_k, galat_k = jalan(
        binari.prentah_kompile(berkas, metu_bin), binari.env, 120)
    if kode_k is None:
        return "gagal", "kompile timeout"
    if kode_k < 0:
        return "gagal", f"kompile segfault/sinyal kode {kode_k}"
    if kode_k != 0:
        weton_k = teks(metu_k + galat_k)
        if k["jenis"] == "tolak" and "Bosok! Kode mu bosok!" in weton_k \
                and "Ndandani" in weton_k:
            return "lulus", "ditolak Bosok/Ndandani nalika kompile"
        subset = "backend asli" in weton_k and (
            "durung ndhukung" in weton_k or "durung pindah" in weton_k)
        if subset and k["jenis"] == "positif" and binari.label == "oracle":
            # Backend asli oracle arsip memang subset terdokumentasi
            # (async inti/tembe/dinamis belum pindah di arsip itu);
            # Hansip oracle sudah
            # lolos di atas, jalan positif dibuktikan binari rilis.
            return "dilewati", ("subset backend asli oracle; hansip lolos, "
                                "jalan positif saka binari rilis")
        if subset and k["jenis"] == "tolak":
            # Hansip sudah meloloskan celah; subset hanya menghalangi
            # bukti jalan, bukan menghapus kegagalannya.
            return "gagal", ("hansip lolos (celah), kompile subset ora "
                             f"bisa mbuktekake jalan: {ringkes(metu_k, galat_k)}")
        return "gagal", f"kompile metu {kode_k}: {ringkes(metu_k, galat_k)}"

    env_jalan = dict(binari.env)
    if fixture_dir is not None:
        lawas = env_jalan.get("LD_LIBRARY_PATH", "")
        env_jalan["LD_LIBRARY_PATH"] = str(fixture_dir) + \
            (":" + lawas if lawas else "")
    kode_j, metu_j, galat_j = jalan([str(metu_bin)], env_jalan, 30)
    weton = teks(metu_j + galat_j)
    if kode_j is None:
        return "gagal", "jalan timeout"
    if kode_j < 0:
        return "gagal", (f"SEGFAULT/sinyal kode {kode_j} "
                         f"(shell {128 - kode_j}); weton: {ringkes(metu_j, galat_j)}")
    if not utf8_sah(metu_j + galat_j):
        return "gagal", f"weton UTF-8 rusak: {ringkes(metu_j, galat_j)}"

    if k["jenis"] == "positif":
        if kode_j == 0 and teks(metu_j) == k["dikarepake"]:
            return "lulus", "jalan persis"
        return "gagal", (f"kode {kode_j}, dikarepake {k['dikarepake']!r}, "
                         f"entuk {teks(metu_j)!r} {teks(galat_j)!r}")
    if k["jenis"] == "tolak":
        # Hansip lolos tetapi runtime menghentikan terkendali sebelum
        # eksploitasi keluar: diterima sesuai ekspektasi perbaikan,
        # dicatat jalurnya supaya tidak dikira penolakan Hansip.
        if kode_j != 0 and (not k["bocor"] or k["bocor"] not in weton):
            return "lulus", f"trap/galate terkendali kode {kode_j} (dudu Hansip)"
        return "gagal", (f"celah jalan kode {kode_j}; weton: "
                         f"{ringkes(metu_j, galat_j)}")
    if k["jenis"] == "terkendali":
        if kode_j == 0:
            kurang = [w for w in k["wajib"] if w not in weton]
            if not kurang:
                return "lulus", "rampung terkendali"
            return "gagal", (f"rampung nanging wajib ilang {kurang}; "
                             f"weton: {ringkes(metu_j, galat_j)}")
        # Trap terkendali: untuk A-08 penanda awal harus sudah keluar
        # (bukti trap terjadi di operasi berbahaya, bukan sebelumnya);
        # rekursi A-09 boleh trap tanpa keluaran apa pun.
        if k["bocor"] and k["bocor"] not in weton:
            return "gagal", (f"trap kode {kode_j} sadurunge penanda "
                             f"{k['bocor']!r}; weton: {ringkes(metu_j, galat_j)}")
        return "lulus", f"trap terkendali kode {kode_j}"
    return "gagal", f"jenis kasus ora dikenal {k['jenis']}"


def gawe_fixture(wadah):
    cc = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
    if not cc or not sys.platform.startswith("linux"):
        return None
    sumber = wadah / "libuji033.c"
    sumber.write_text(LIBUJI_C, encoding="utf-8")
    metu = wadah / "libuji033.so.1"
    kode, _, _ = jalan([cc, "-O2", "-fPIC", "-shared", "-o", str(metu),
                        str(sumber)], dict(os.environ), 60)
    return wadah if kode == 0 and metu.is_file() else None


def pilih_binari(argumen):
    """Kembalikan (daftar Binari, mung, dhaptar, galat_argumen)."""
    posisi, oracle_arg, mung, dhaptar, tanpa_oracle = [], None, None, False, False
    i = 0
    while i < len(argumen):
        a = argumen[i]
        if a == "--dhaptar":
            dhaptar = True
        elif a == "--tanpa-oracle":
            tanpa_oracle = True
        elif a == "--oracle" and i + 1 < len(argumen):
            i += 1
            oracle_arg = argumen[i]
        elif a == "--mung" and i + 1 < len(argumen):
            i += 1
            mung = [s.strip() for s in argumen[i].split(",") if s.strip()]
        elif a.startswith("--mung="):
            mung = [s.strip() for s in a[7:].split(",") if s.strip()]
        elif a.startswith("-"):
            return None, None, False, f"argumen ora dikenal {a!r}"
        else:
            posisi.append(a)
        i += 1
    if len(posisi) > 2:
        return None, None, False, "argumen posisi paling banyak dua (utama, oracle opsional)"
    if mung and any(m not in ID_KABEH for m in mung):
        return None, None, False, f"--mung kudu saka {ID_KABEH}"

    utama_jalur = posisi[0] if posisi else (
        os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
        or OYOD / "asil/jowo")
    daftar = [Binari("utama", utama_jalur, eksplisit=bool(posisi))]
    wis = {str(daftar[0].jalur)}

    oracle_jalur = oracle_arg or (posisi[1] if len(posisi) > 1 else None) \
        or os.environ.get("JOWO_ORACLE")
    # Oracle hanya eksplisit; tanpa itu dilewati berlabel di main.
    if oracle_jalur and not tanpa_oracle:
        oracle = Binari("oracle", oracle_jalur, eksplisit=True)
        if str(oracle.jalur) not in wis:
            daftar.append(oracle)
            wis.add(str(oracle.jalur))
    ngarep_jalur = os.environ.get("JOWO_NGAREP")
    if ngarep_jalur:
        ngarep = Binari("ngarep", ngarep_jalur, eksplisit=True)
        if str(ngarep.jalur) not in wis:
            daftar.append(ngarep)
    return daftar, mung, dhaptar, None


def main():
    daftar, mung, dhaptar, galat = pilih_binari(sys.argv[1:])
    if galat:
        print(f"GAGAL {galat}")
        print(__doc__)
        return 2
    kasus_pilih = [k for k in KASUS if not mung or k["id"] in mung]
    if dhaptar:
        for k in kasus_pilih:
            print(f"{k['id']} {k['nama']} ({k['jenis']})")
        print(f"total {len(kasus_pilih)} kasus")
        return 0
    label_ana = {b.label for b in daftar}
    if "ngarep" not in label_ana:
        print("LEWATI ngarep: JOWO_NGAREP tidak disetel "
              "(kabeh.py menyediakannya; bukan lulus)")
    if "oracle" not in label_ana:
        print("LEWATI oracle opsional: tidak disediakan eksplisit "
              "lewat argumen kedua/--oracle/JOWO_ORACLE (bukan "
              "prasyarat rilis, bukan lulus)")
    for b in daftar:
        if not b.jalur.is_file():
            print(f"GAGAL binari {b.label} ora ana: {b.jalur}")
            return 1
        print(f"binari {b.label}: {b.jalur} versi={b.versi} jinis={b.jinis}")

    # asil[id][label] = [lulus, gagal, dilewati]; putusan per kasus
    # kanggo deteksi divergensi A-10.
    asil = {id_: {b.label: [0, 0, 0] for b in daftar} for id_ in ID_KABEH}
    putusan = {}
    gagal_total = 0
    with tempfile.TemporaryDirectory(prefix="jowo-keamanan-033-") as t:
        wadah = Path(t)
        fixture_dir = gawe_fixture(wadah)
        if fixture_dir is None:
            print("LEWATI fixture libuji033: cc ora ana/dudu Linux; "
                  "kasus A-07 lan A-08 tutup-ganda dilewati berlabel")
        for k in kasus_pilih:
            for b in daftar:
                kahanan, katrangan = lakokake_kasus(b, k, wadah, fixture_dir)
                indeks = {"lulus": 0, "gagal": 1, "dilewati": 2}[kahanan]
                asil[k["id"]][b.label][indeks] += 1
                putusan.setdefault((k["id"], k["nama"]), {})[b.label] = kahanan
                tandha = {"lulus": "OK  ", "gagal": "GAGAL",
                          "dilewati": "LEWATI"}[kahanan]
                print(f"{tandha} {k['id']} {k['nama']} [{b.label}] {katrangan}")
                if kahanan == "gagal":
                    gagal_total += 1

    divergensi = []
    if len(daftar) > 1:
        for (id_, nama), per_binari in sorted(putusan.items()):
            nilai = {v for v in per_binari.values() if v != "dilewati"}
            if len(nilai) > 1:
                divergensi.append((id_, nama, per_binari))
    if divergensi:
        print("\nDIVERGENSI antar-binari (A-10):")
        for id_, nama, per_binari in divergensi:
            print(f"  {id_} {nama}: {per_binari}")

    print("\n=== ringkesan per ID")
    for id_ in ID_KABEH:
        if mung and id_ not in mung:
            continue
        per = []
        for b in daftar:
            lulus, gagal, dilewati = asil[id_][b.label]
            per.append(f"{b.label} {lulus} lulus/{gagal} gagal/"
                       f"{dilewati} dilewati")
        ekstra = ""
        if id_ == "A-10" and divergensi:
            ekstra = f"; divergensi {len(divergensi)} kasus"
        print(f"{id_}: " + "; ".join(per) + ekstra)
    total_lulus = sum(v[0] for per in asil.values() for v in per.values())
    total_dilewati = sum(v[2] for per in asil.values() for v in per.values())
    print(f"\nkeamanan_hansip_ffi_033: {total_lulus} lulus, "
          f"{gagal_total} gagal, {total_dilewati} dilewati "
          f"({len(kasus_pilih)} kasus x {len(daftar)} binari)")
    return 1 if gagal_total else 0


if __name__ == "__main__":
    sys.exit(main())
