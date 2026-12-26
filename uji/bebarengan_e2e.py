#!/usr/bin/env python3
"""E2E async inti Jowo: bebarengan/ngenteni di executor kooperatif
satu ulir milik inti Jowo (backend asli), saluran, bareng
(Arc<Mutex>), atom_utuh, batas BisaKirim/BisaBareng, tidur async,
gaweyan, batas waktu, pembatalan, saluran async, dan TCP
nonblocking lokal.

Ulir sungguhan (ulir/wiwit_ulir/wiwit_ulir_karo/
lakokake_ulir_lingkup/gabung_ulir) dihapus berlabel migrasi async
inti sejak v0.34.0: program yang memakainya harus ditolak galat
migrasi saat kompile (tanpa binari), sedangkan penolakan Hansip
untuk tangkapan/tipe yang tidak BisaKirim tetap diperiksa supaya
tidak melemah.

Bukti bebarengan bukan hanya jam: empat tidur 250 ms bersamaan
dibatasi longgar (harus jauh di bawah 1 detik serial, tetapi tidak
flaky di VM sibuk), ditambah bukti deterministik ngalah_sedhela
(gaweyan bergantian maju) dan tik yang tetap maju saat accept TCP
menunggu. Stress terbatas dan hasilnya persis
(atom/kunci/saluran/200 gaweyan), bukan "tidak crash". TCP hanya
127.0.0.1 port 0.

Kasus negatif memakai $RUSTC palsu (jebakan) yang menulis tanda
bila dipanggil: tipe yang tidak BisaKirim dan galat ngenteni harus
berhenti di Hansip dengan berkas:baris:kolom .jowo, tidak pernah
mencapai rustc.
Jalankan: python3 uji/bebarengan_e2e.py
Binari utama dari argumen, JOWO_BIN/JOWO, atau asil/jowo.
"""
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


class Uji:
    def __init__(self, w):
        self.w = w
        self.tandha = w / "rustc-ditimbali"
        palsu = w / "rustc-palsu"
        palsu.write_text(f"#!/bin/sh\ntouch {self.tandha}\nexit 99\n")
        palsu.chmod(0o755)
        self.env_palsu = dict(os.environ, RUSTC=str(palsu))

    def _tulis(self, jeneng, sumber, modul):
        w = self.w / jeneng
        w.mkdir(exist_ok=True)
        for n, isi in (modul or {}).items():
            (w / n).write_text(isi)
        p = w / "utama.jowo"
        p.write_text(sumber)
        return w, p

    def _kompile(self, jeneng, sumber, modul=None):
        w, p = self._tulis(jeneng, sumber, modul)
        r = subprocess.run([str(JOWO), str(p), "-o", str(w / "bin")],
                           capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            priksa(jeneng, False, r.stdout + r.stderr)
            return None
        return w / "bin"

    def mlaku(self, jeneng, sumber, dikarepake, modul=None):
        b = self._kompile(jeneng, sumber, modul)
        if b is None:
            return
        # stderr tidak diperiksa: panik yang tertangkap menjadi
        # Kliru dapat tetap dicetak hook panik ke stderr.
        r = subprocess.run([str(b)], capture_output=True, text=True,
                           timeout=60)
        priksa(jeneng, r.returncode == 0 and r.stdout == dikarepake,
               f"dikarepake {dikarepake!r}, entuk {r.stdout!r} {r.stderr!r}")

    def galat(self, jeneng, sumber, bageyan, modul=None):
        w, p = self._tulis(jeneng, sumber, modul)
        self.tandha.unlink(missing_ok=True)
        r = subprocess.run([str(JOWO), str(p), "-o", str(w / "bin")],
                           capture_output=True, text=True, env=self.env_palsu,
                           timeout=120)
        weton = r.stdout + r.stderr
        priksa(jeneng, r.returncode != 0 and not self.tandha.exists()
               and re.search(re.escape(str(p)) + r":\d+:\d+:", weton)
               and "\n  |" in weton and "^" in weton
               and bageyan in weton and "error[" not in weton, weton)

    def tolak_migrasi_ulir(self, jeneng, sumber, modul=None):
        # Program ulir sungguhan: kompile ditolak galat migrasi
        # async inti, binari tidak dibuat, rustc jebakan tidak
        # dipanggil.
        w, p = self._tulis(jeneng, sumber, modul)
        self.tandha.unlink(missing_ok=True)
        r = subprocess.run([str(JOWO), "--backend=asli", str(p),
                            "-o", str(w / "bin")],
                           capture_output=True, text=True,
                           env=self.env_palsu, timeout=120)
        weton = r.stdout + r.stderr
        priksa(jeneng,
               r.returncode != 0 and not (w / "bin").exists()
               and not self.tandha.exists()
               and "ulir sungguhan" in weton
               and "sudah dihapus pada Jowo v0.34.0" in weton
               and "lakokake_bebarengan" in weton
               and "wiwit_gaweyan" in weton,
               weton[:800])


TURU_BANJUR = '''
bebarengan fungsi turu_banjur(suwene: utuh, nilai: utuh) -> utuh:
    ngenteni turu_milidhetik(suwene)
    mbalekake nilai
'''


def main():
    with tempfile.TemporaryDirectory() as t:
        u = Uji(Path(t))

        u.mlaku("async-saluran-kunci", '''
bebarengan fungsi pangirim_gaweyan(kirim: pangirim<utuh>, gunggung: bareng<utuh>) -> utuh:
    kanggo i ing 1 nganti 4:
        kirim_saluran(kirim, i)
        owahi_bareng(gunggung, fungsi (x: utuh) -> utuh: x + i)
        ngenteni ngalah_sedhela()
    tutup_pangirim(kirim)
    mbalekake 99

bebarengan fungsi utama_async() -> utuh:
    iki (kirim, tampa) = gawe_saluran<utuh>()
    iki gunggung = gawe_bareng(0)
    iki g = wiwit_gaweyan(pangirim_gaweyan(salinan(kirim), salinan(gunggung)))
    tutup_pangirim(kirim)
    iki total = 0
    iki mlaku = bener
    nalika mlaku:
        cocogake ngenteni tampa_bebarengan(tampa):
            Ana(n): total = total + n
            OraAna: mlaku = salah
    nulis total, waca_bareng(gunggung)
    cocogake ngenteni g:
        Kasil(n): nulis "gaweyan", n
        Kliru(e): nulis "kliru", e
    mbalekake 0

nulis lakokake_bebarengan(utama_async())
''', "10 10\ngaweyan 99\n0\n")

        u.tolak_migrasi_ulir("ulir-jeneng-pindhah-panik-galat-migrasi", '''
wangun Wong:
    jeneng: tulisan
    umur: utuh

fungsi etung() -> utuh:
    mbalekake 7

fungsi saka_tulisan(s: tulisan) -> utuh:
    mbalekake dawa(s)

cocogake gabung_ulir(wiwit_ulir(etung)):
    Kasil(n): nulis "jeneng", n
    Kliru(e): nulis "kliru", e
iki tembung = "sugeng"
cocogake gabung_ulir(wiwit_ulir_karo(tembung, saka_tulisan)):
    Kasil(n): nulis "pindhah", n
    Kliru(e): nulis "kliru", e
iki w = Wong { jeneng: "Arin", umur: 20 }
cocogake gabung_ulir(wiwit_ulir_karo(w, fungsi (x: Wong) -> Wong: Wong { jeneng: x.jeneng + "!", umur: x.umur + 1 })):
    Kasil(x): nulis x.jeneng, x.umur
    Kliru(e): nulis "kliru", e
cocogake gabung_ulir(wiwit_ulir(fungsi () -> utuh: 1 / 0)):
    Kasil(n): nulis "ora kudune", n
    Kliru(e): nulis "panik kejupuk:", ngandhut(e, "ulir panik")
iki a = gawe_atom(10)
nulis tambah_atom(a, 5), ganti_atom(a, 100), waca_atom(a)
pasang_atom(a, 3)
nulis waca_atom(a)
iki (p, t) = gawe_saluran<tulisan>()
nulis kirim_saluran(p, "siji")
tutup_panampa(t)
nulis kirim_saluran(p, "loro")
''')

        u.mlaku("atom-saluran-sinkron", '''
iki a = gawe_atom(10)
nulis tambah_atom(a, 5), ganti_atom(a, 100), waca_atom(a)
pasang_atom(a, 3)
nulis waca_atom(a)
iki (p, t) = gawe_saluran<tulisan>()
nulis kirim_saluran(p, "siji")
tutup_panampa(t)
nulis kirim_saluran(p, "loro")
''', "15 15 100\n3\ntrue\nfalse\n")

        # jembar biasa tetap salinan per worker; memakainya dari
        # ulir sungguhan kini galat migrasi async inti.
        u.tolak_migrasi_ulir("jembar-ulir-galat-migrasi", '''
wadah cacah: utuh = 1
cocogake gabung_ulir(wiwit_ulir(fungsi () -> utuh:
    cacah = 99
    mbalekake cacah
)):
    Kasil(n): nulis "njero ulir", n
    Kliru(e): nulis "kliru", e
nulis "oyod", cacah
''')

        u.tolak_migrasi_ulir("umum-bisakirim-ulir-galat-migrasi", '''
fungsi kirim_umum<T: BisaKirim>(x: T) -> asil<T, tulisan>:
    mbalekake gabung_ulir(wiwit_ulir_karo(x, fungsi (y: T) -> T: y))

cocogake kirim_umum("halo"):
    Kasil(s): nulis s
    Kliru(e): nulis "kliru", e
cocogake kirim_umum([1, 2, 3]):
    Kasil(d): nulis d
    Kliru(e): nulis "kliru", e
''')

        # Stress terbatas: 8 gaweyan, masing-masing 250 pesan +
        # 500 atom + 200 kunci. Hasilnya persis, bukan hanya
        # selesai. Paket wangun membuktikan tipe rekursif
        # (atom+bareng+pangirim di dalam wangun) dapat dibawa
        # gaweyan async.
        u.mlaku("stress-async", '''
wangun Paket:
    atom: atom_utuh
    gunggung: bareng<utuh>
    kirim: pangirim<utuh>
    nomer: utuh

bebarengan fungsi gawe(p: Paket) -> utuh:
    kanggo i ing 1 nganti 250:
        kirim_saluran(p.kirim, p.nomer)
    kanggo i ing 1 nganti 500:
        tambah_atom(p.atom, 1)
    kanggo i ing 1 nganti 200:
        owahi_bareng(p.gunggung, fungsi (x: utuh) -> utuh: x + 1)
    ngenteni ngalah_sedhela()
    mbalekake p.nomer

bebarengan fungsi utama_async() -> utuh:
    iki atom = gawe_atom(0)
    iki gunggung = gawe_bareng(0)
    iki (kirim, tampa) = gawe_saluran<utuh>()
    iki kabeh: dhaptar<gaweyan<utuh>> = []
    kanggo i ing 1 nganti 8:
        tambah(kabeh, wiwit_gaweyan(gawe(Paket { atom: salinan(atom), gunggung: salinan(gunggung), kirim: salinan(kirim), nomer: i })))
    tutup_pangirim(kirim)
    iki total = 0
    iki cacah = 0
    iki mlaku = bener
    nalika mlaku:
        cocogake ngenteni tampa_bebarengan(tampa):
            Ana(n):
                total = total + n
                cacah = cacah + 1
            OraAna: mlaku = salah
    iki bali = 0
    kanggo i ing 0 nganti 7:
        cocogake ngenteni kabeh[i]:
            Kasil(n): bali = bali + n
            Kliru(e): nulis "kliru", e
    nulis cacah, total, waca_atom(atom), waca_bareng(gunggung), bali
    mbalekake 0

nulis lakokake_bebarengan(utama_async())
''', "2000 9000 4000 1600 36\n0\n")

        # Regresi v0.37.0: salinan(atom_utuh) adalah rujukan
        # bersama ke atom yang sama (seperti bareng), bukan
        # galat runtime mutasi interior. Berlaku juga lewat
        # salinan wangun/dhaptar yang memuat atom, sedangkan
        # perangan skalar wangun hasil salinan tetap COW.
        u.mlaku("atom-salinan-bareng", '''
wangun Paket:
    atom: atom_utuh
    n: utuh

fungsi owah_n(p: &owah Paket):
    p.n = p.n + 1

iki a = gawe_atom(10)
iki b = salinan(a)
tambah_atom(b, 5)
iki p = Paket { atom: salinan(a), n: 1 }
iki q = salinan(p)
owah_n(q)
tambah_atom(q.atom, 1)
iki d = [salinan(a), salinan(a)]
tambah_atom(d[0], 100)
nulis waca_atom(a), waca_atom(b), p.n, q.n, waca_atom(d[1])
''', "116 116 1 2 116\n")

        # Papat turu 250 ms bebarengan: serial 1 detik. Wates 0,75
        # detik longgar kanggo VM sibuk nanging tetep mbuktekake
        # bebarengan; wates ngisor mbuktekake turune tenan.
        b = u._kompile("async-bebarengan-wektu", TURU_BANJUR + '''
bebarengan fungsi utama() -> utuh:
    iki kabeh: dhaptar<gaweyan<utuh>> = []
    kanggo i ing 1 nganti 4:
        tambah(kabeh, wiwit_gaweyan(turu_banjur(250, i)))
    iki total = 0
    kanggo i ing 0 nganti 3:
        cocogake ngenteni kabeh[i]:
            Kasil(n): total = total + n
            Kliru(e): nulis "kliru", e
    mbalekake total

nulis lakokake_bebarengan(utama())
''')
        if b is not None:
            wiwit = time.monotonic()
            r = subprocess.run([str(b)], capture_output=True, text=True,
                               timeout=60)
            suwene = time.monotonic() - wiwit
            priksa("async-bebarengan-wektu",
                   r.returncode == 0 and r.stdout == "10\n"
                   and 0.2 <= suwene < 0.75,
                   f"suwene {suwene:.3f}s (serial 1,0s), weton {r.stdout!r}")

        # Ngalah deterministik: loro gaweyan kudu gantian maju, dudu
        # siji rampung dhisik. Iki bukti kooperatif tanpa jam.
        b = u._kompile("async-ngalah-gantian", '''
bebarengan fungsi nulis_tandha(catetan: bareng<dhaptar<tulisan>>, tandha: tulisan):
    kanggo i ing 1 nganti 3:
        owahi_bareng(catetan, fungsi (d: dhaptar<tulisan>) -> dhaptar<tulisan>:
            tambah(d, tandha)
            mbalekake d
        )
        ngenteni ngalah_sedhela()

bebarengan fungsi utama() -> dhaptar<tulisan>:
    iki catetan = gawe_bareng(["wiwit"])
    iki a = wiwit_gaweyan(nulis_tandha(salinan(catetan), "a"))
    iki b = wiwit_gaweyan(nulis_tandha(salinan(catetan), "b"))
    cocogake ngenteni a:
        Kasil(x): nulis "a rampung"
        Kliru(e): nulis "kliru", e
    cocogake ngenteni b:
        Kasil(x): nulis "b rampung"
        Kliru(e): nulis "kliru", e
    mbalekake waca_bareng(catetan)

nulis lakokake_bebarengan(utama())
''')
        if b is not None:
            r = subprocess.run([str(b)], capture_output=True, text=True,
                               timeout=60)
            tandha = re.findall(r'"([ab])"', r.stdout)
            priksa("async-ngalah-gantian",
                   r.returncode == 0 and len(tandha) == 6
                   and tandha.count("a") == 3 and tandha.count("b") == 3
                   and tandha[0] != tandha[1] and tandha[1] != tandha[2],
                   f"urutan {tandha}, weton {r.stdout!r} {r.stderr!r}")

        u.mlaku("async-umum-rekursi-wates-batal", '''
bebarengan fungsi identitas<T>(x: T) -> T:
    ngenteni ngalah_sedhela()
    mbalekake x

bebarengan fungsi etung_mudhun(n: utuh) -> utuh:
    yen n == 0:
        mbalekake 0
    ngenteni ngalah_sedhela()
    mbalekake n + ngenteni etung_mudhun(n - 1)

bebarengan fungsi njotos() -> utuh:
    ngenteni ngalah_sedhela()
    mbalekake 1 / 0

bebarengan fungsi tanpa_balen(wadhah: bareng<dhaptar<utuh>>):
    owahi_bareng(wadhah, fungsi (d: dhaptar<utuh>) -> dhaptar<utuh>:
        tambah(d, 5)
        mbalekake d
    )

bebarengan fungsi utama() -> utuh:
    nulis ngenteni identitas("halo"), ngenteni identitas(42)
    nulis "rekursi", ngenteni etung_mudhun(5)
    iki kasimpen: dhaptar<tembe<utuh>> = [identitas(1), identitas(2)]
    nulis "kasimpen", dawa(kasimpen)
    cocogake ngenteni wates_wektu(turu_milidhetik(500), 30):
        Ana(x): nulis "ora kudune"
        OraAna: nulis "wates liwat"
    cocogake ngenteni wates_wektu(identitas(9), 500):
        Ana(n): nulis "ing wates", n
        OraAna: nulis "ora kudune"
    iki g = wiwit_gaweyan(turu_milidhetik(500))
    batalake_gaweyan(g)
    cocogake ngenteni g:
        Kasil(x): nulis "ora kudune"
        Kliru(e): nulis "batal:", e
    iki panik = wiwit_gaweyan(njotos())
    cocogake ngenteni panik:
        Kasil(n): nulis "ora kudune", n
        Kliru(e): nulis "panik gaweyan:", ngandhut(e, "gaweyan panik")
    iki wadhah = gawe_bareng([1, 2])
    ngenteni tanpa_balen(salinan(wadhah))
    nulis "tanpa balen", waca_bareng(wadhah)
    mbalekake 0

nulis lakokake_bebarengan(utama())
''', "halo 42\nrekursi 15\nkasimpen 2\nwates liwat\ning wates 9\n"
     "batal: gaweyan dibatalake\npanik gaweyan: true\n"
     "tanpa balen [1, 2, 5]\n0\n")

        # Saluran async: gaweyan pengirim membangunkan penunggu
        # saluran, dan tik tetap maju saat menunggu pesan.
        u.mlaku("saluran-async-saka-gaweyan", '''
bebarengan fungsi etung_tik(rampung: bareng<utuh>, tik: bareng<utuh>):
    nalika waca_bareng(rampung) == 0:
        owahi_bareng(tik, fungsi (x: utuh) -> utuh: x + 1)
        ngenteni turu_milidhetik(10)

bebarengan fungsi pangirim_gaweyan(kirim: pangirim<utuh>) -> utuh:
    ngenteni turu_milidhetik(150)
    kirim_saluran(kirim, 10)
    kirim_saluran(kirim, 20)
    kirim_saluran(kirim, 12)
    tutup_pangirim(kirim)
    mbalekake 0

bebarengan fungsi utama(tampa: panampa<utuh>) -> utuh:
    iki rampung = gawe_bareng(0)
    iki tik = gawe_bareng(0)
    iki g = wiwit_gaweyan(etung_tik(salinan(rampung), salinan(tik)))
    iki total = 0
    iki mlaku = bener
    nalika mlaku:
        cocogake ngenteni tampa_bebarengan(tampa):
            Ana(n): total = total + n
            OraAna: mlaku = salah
    pasang_bareng(rampung, 1)
    cocogake ngenteni g:
        Kasil(x): nulis "tik maju:", waca_bareng(tik) >= 3
        Kliru(e): nulis "kliru", e
    mbalekake total

bebarengan fungsi utama_async() -> utuh:
    iki (kirim, tampa) = gawe_saluran<utuh>()
    iki u = wiwit_gaweyan(pangirim_gaweyan(salinan(kirim)))
    tutup_pangirim(kirim)
    nulis "total", ngenteni utama(tampa)
    cocogake ngenteni u:
        Kasil(n): nulis "gaweyan rampung"
        Kliru(e): nulis "kliru", e
    mbalekake 0

nulis lakokake_bebarengan(utama_async())
''', "tik maju: true\ntotal 42\ngaweyan rampung\n0\n")

        u.mlaku("stress-async-200", TURU_BANJUR + '''
bebarengan fungsi utama() -> utuh:
    iki kabeh: dhaptar<gaweyan<utuh>> = []
    kanggo i ing 0 nganti 199:
        tambah(kabeh, wiwit_gaweyan(turu_banjur(50, i)))
    iki total = 0
    kanggo i ing 0 nganti 199:
        cocogake ngenteni kabeh[i]:
            Kasil(n): total = total + n
            Kliru(e): nulis "kliru", e
    mbalekake total

nulis lakokake_bebarengan(utama())
''', "19900\n")

        # TCP nonblocking sungguhan: klien async terlambat 200 ms,
        # tik async harus tetap maju saat accept/read menunggu.
        u.mlaku("tcp-bebarengan", '''
bebarengan fungsi layani(pangrungu: pangrungu_bebarengan, rampung: bareng<utuh>) -> asil<tulisan, tulisan>:
    iki anyar = ngenteni nampa_bebarengan(pangrungu)?
    iki isi = ngenteni waca_bebarengan(anyar, 1024)?
    iki cacah = ngenteni kirim_bebarengan(anyar, "bali:" + isi)?
    tutup_bebarengan(anyar)
    pasang_bareng(rampung, 1)
    mbalekake Kasil(isi)

bebarengan fungsi etung_tik(rampung: bareng<utuh>, tik: bareng<utuh>):
    nalika waca_bareng(rampung) == 0:
        owahi_bareng(tik, fungsi (x: utuh) -> utuh: x + 1)
        ngenteni turu_milidhetik(10)

bebarengan fungsi klien_tcp(p: utuh) -> asil<tulisan, tulisan>:
    ngenteni turu_milidhetik(200)
    iki s = ngenteni sambung_bebarengan("127.0.0.1", p)?
    iki cacah = ngenteni kirim_bebarengan(s, "halo")?
    iki bali = ngenteni waca_bebarengan(s, 1024)?
    tutup_bebarengan(s)
    mbalekake Kasil(bali)

bebarengan fungsi utama(pangrungu: pangrungu_bebarengan) -> asil<tulisan, tulisan>:
    iki port = port_pangrungu(pangrungu)
    nulis "port nyata:", port > 0
    iki klien = wiwit_gaweyan(klien_tcp(port))
    iki rampung = gawe_bareng(0)
    iki tik = gawe_bareng(0)
    iki g = wiwit_gaweyan(etung_tik(salinan(rampung), salinan(tik)))
    iki isi = ngenteni layani(pangrungu, rampung)?
    cocogake ngenteni g:
        Kasil(x): nulis "tik maju:", waca_bareng(tik) >= 5
        Kliru(e): nulis "kliru", e
    nulis "server nampa:", isi
    cocogake ngenteni klien:
        Kasil(asil_klien):
            cocogake asil_klien:
                Kasil(bali): nulis "klien nampa:", bali
                Kliru(e): nulis "klien kliru:", e
        Kliru(e): nulis "klien kliru:", e
    mbalekake Kasil(isi)

cocogake ngrungokake_bebarengan("127.0.0.1", 0):
    Kliru(e): nulis "ora bisa ngrungokake:", e
    Kasil(pangrungu):
        cocogake lakokake_bebarengan(utama(pangrungu)):
            Kasil(isi): nulis "rampung"
            Kliru(e): nulis "server kliru:", e
''', "port nyata: true\ntik maju: true\nserver nampa: halo\n"
     "klien nampa: bali:halo\nrampung\n")

        u.mlaku("antar-modul", '''
nganggo "alat.jowo" dadi alat

bebarengan fungsi utama() -> utuh:
    mbalekake ngenteni alat.turu_banjur(20, 5)

nulis "async modul", lakokake_bebarengan(utama())
''', "async modul 5\n", {"alat.jowo": '''
fungsi etung() -> utuh:
    mbalekake 8

bebarengan fungsi turu_banjur(suwene: utuh, nilai: utuh) -> utuh:
    ngenteni turu_milidhetik(suwene)
    mbalekake nilai
'''.lstrip()})

        u.tolak_migrasi_ulir("ulir-modul-galat-migrasi", '''
nganggo "alat.jowo" dadi alat

cocogake gabung_ulir(wiwit_ulir(alat.etung)):
    Kasil(n): nulis "ulir modul", n
    Kliru(e): nulis "kliru", e
''', {"alat.jowo": "fungsi etung() -> utuh:\n    mbalekake 8\n"})

        # Bebarengan fungsi dadi nilai: panggilane bali tembe.
        u.mlaku("async-dadi-nilai", TURU_BANJUR + '''
bebarengan fungsi utama() -> utuh:
    iki f = turu_banjur
    mbalekake ngenteni f(10, 5) + 1

nulis lakokake_bebarengan(utama())
''', "6\n")

        # Tembung kontekstual lan jeneng API sing ditimpa pengguna:
        # program lawas ora oleh rusak.
        u.mlaku("jeneng-lawas-tetep", '''
fungsi gawe_atom(x: utuh) -> utuh:
    mbalekake x * 2

iki ngenteni = 5
iki bebarengan = 3
nulis ngenteni + 1, ngenteni - 1, bebarengan, gawe_atom(21)
''', "6 4 3 42\n")

        # Silihan lokal boleh hidup melewati ngenteni (tembe
        # memiliki isinya sendiri).
        u.mlaku("silihan-ngliwati-await", """
bebarengan fungsi f() -> utuh:
    iki s = "halo"
    iki r = &s
    ngenteni turu_milidhetik(10)
    mbalekake dawa(r)

nulis lakokake_bebarengan(f())
""", "4\n")

        # Gabung ulir dua kali lewat salinan: kini galat migrasi
        # async inti, bukan Kliru runtime.
        u.tolak_migrasi_ulir("gabung-ulir-kapindho-galat-migrasi", """
iki u = wiwit_ulir(fungsi () -> utuh: 1)
iki u2 = salinan(u)
cocogake gabung_ulir(u):
    Kasil(n): nulis "gabung", n
    Kliru(e): nulis "kliru", e
cocogake gabung_ulir(u2):
    Kasil(n): nulis "ora kudune", n
    Kliru(e): nulis "kapindho:", e
""")

        # Contoh fixture async, dikompile dan dijalankan apa adanya.
        conto = OYOD / "uji" / "fixtures" / "contoh-lama" / "bebarengan" / "utama.jowo"
        if conto.is_file():
            w = Path(t) / "conto"
            w.mkdir(exist_ok=True)
            r = subprocess.run([str(JOWO), str(conto), "-o", str(w / "bin")],
                               capture_output=True, text=True, timeout=300)
            if r.returncode != 0:
                priksa("conto-bebarengan", False, r.stdout + r.stderr)
            else:
                r = subprocess.run([str(w / "bin")], capture_output=True,
                                   text=True, timeout=60)
                priksa("conto-bebarengan",
                       r.returncode == 0
                       and "gunggung kunci: 5050" in r.stdout
                       and "server nampa: sugeng" in r.stdout
                       and "klien nampa: bali:sugeng" in r.stdout,
                       f"{r.stdout!r} {r.stderr!r}")
        else:
            priksa("conto-bebarengan", False, f"{conto} ora ana")

        A = ("watak A:\n    fungsi a(awake) -> utuh\n"
             "wangun E:\n    n: utuh\n"
             "nglakoni A kanggo E:\n    fungsi a(awake) -> utuh:\n"
             "        mbalekake awake.n\n")
        galat = [
            ("ngenteni-njaba", "iki x = ngenteni turu_milidhetik(1)\n",
             "mung oleh ing awak bebarengan fungsi"),
            ("ngenteni-cekelan",
             "bebarengan fungsi f() -> utuh:\n"
             "    iki g = fungsi () -> utuh:\n"
             "        ngenteni turu_milidhetik(1)\n"
             "        mbalekake 1\n"
             "    mbalekake g()\n",
             "mung oleh ing awak bebarengan fungsi"),
            ("ngenteni-jinising-kliru",
             "bebarengan fungsi f() -> utuh:\n"
             "    iki x = 1\n    mbalekake ngenteni x\n",
             "mbutuhake tembe<T> utawa gaweyan<T>"),
            ("async-parameter-silihan",
             "bebarengan fungsi f(r: &tulisan) -> utuh:\n"
             "    mbalekake dawa(r)\n",
             "ora oleh silihan"),
            ("async-balen-silihan",
             "bebarengan fungsi f() -> &utuh:\n"
             "    iki x = 1\n    mbalekake &x\n",
             "ora oleh mbalekake silihan"),
            ("ulir-variabel-cekelan-rc",
             "iki f = fungsi () -> utuh: 1\niki u = wiwit_ulir(f)\n",
             "variabel cekelan iku Rc lan ora BisaKirim"),
            ("ulir-tangkapan-tembe",
             "iki t = turu_milidhetik(1)\n"
             "iki u = wiwit_ulir(fungsi () -> utuh: dawa([t]))\n",
             "ora BisaKirim"),
            ("ulir-tangkapan-sambungan",
             "iki s = sambung(\"127.0.0.1\", 1)\n"
             "iki u = wiwit_ulir(fungsi () -> utuh: dawa([s]))\n",
             "ora BisaKirim"),
            ("ulir-tangkapan-panyimpen",
             "fungsi k(p: panyimpen) -> utuh:\n"
             "    iki u = wiwit_ulir(fungsi () -> utuh: dawa([p]))\n"
             "    mbalekake 0\n",
             "ora BisaKirim"),
            ("ulir-dinamis",
             A + "iki o: dinamis<A> = dinamis<A>(E { n: 1 })\n"
             "iki u = wiwit_ulir_karo(o, fungsi (x: dinamis<A>) -> utuh: x.a())\n",
             "ora BisaKirim"),
            ("ulir-cekelan-ing-wangun",
             "wangun W:\n    f: fungsi(utuh) -> utuh\n"
             "iki u = wiwit_ulir_karo(W { f: fungsi (x: utuh) -> utuh: x }, "
             "fungsi (w: W) -> utuh: 1)\n",
             "ora BisaKirim"),
            ("ulir-parameter-silihan",
             "iki s = \"a\"\n"
             "iki u = wiwit_ulir_karo(&s, fungsi (x: &tulisan) -> utuh: dawa(x))\n",
             "ora BisaKirim"),
            ("ulir-balen-tembe",
             "iki u = wiwit_ulir(fungsi () -> tembe<kosong>: turu_milidhetik(1))\n",
             "ora BisaKirim"),
            ("ulir-gaweyan-nyabrang",
             "bebarengan fungsi f() -> utuh:\n"
             "    iki g = wiwit_gaweyan(turu_milidhetik(1))\n"
             "    iki u = wiwit_ulir(fungsi () -> utuh: dawa([g]))\n"
             "    mbalekake 0\n",
             "ora BisaKirim"),
            ("umum-tanpa-bisakirim",
             "fungsi k<T>(x: T) -> utuh:\n"
             "    iki u = wiwit_ulir_karo(x, fungsi (y: T) -> utuh: 1)\n"
             "    mbalekake 0\n",
             "ora BisaKirim"),
            ("umum-bisakirim-diwenehi-tembe",
             "fungsi kirim_umum<T: BisaKirim>(x: T) -> utuh:\n"
             "    mbalekake 1\n"
             "nulis kirim_umum(turu_milidhetik(1))\n",
             "BisaKirim"),
            ("saluran-tanpa-jinising", "iki s = gawe_saluran()\n",
             "gawe_saluran<utuh>()"),
            ("saluran-isi-kliru",
             "iki (p, t) = gawe_saluran<utuh>()\nkirim_saluran(p, \"a\")\n",
             "mbutuhake utuh"),
            ("gabung-dudu-ulir", "nulis gabung_ulir(1)\n",
             "mbutuhake ulir<...>"),
            ("lakokake-dudu-tembe", "nulis lakokake_bebarengan(1)\n",
             "mbutuhake tembe<...>"),
            ("ulir-parameter-kakehan",
             "iki u = wiwit_ulir(fungsi (x: utuh) -> utuh: x)\n",
             "tanpa parameter"),
            ("sawise-dipindhah-ulir",
             "iki s = \"halo\"\n"
             "iki u = wiwit_ulir_karo(s, fungsi (x: tulisan) -> utuh: dawa(x))\n"
             "nulis s\n",
             "sawise dipindah"),
            ("ngenteni-kapindho",
             "bebarengan fungsi f():\n"
             "    iki t = turu_milidhetik(1)\n"
             "    ngenteni t\n"
             "    ngenteni t\n",
             "sawise dipindah"),
            ("callback-bebarengan",
             "bebarengan fungsi nangani(klien: sambungan, p: panjaluk):\n"
             "    ngenteni ngalah_sedhela()\n"
             "layani_http(8080, nangani)\n",
             "ora oleh bebarengan fungsi"),
        ]
        for jeneng, sumber, bageyan in galat:
            u.galat(jeneng, sumber, bageyan)

        # Contoh gabungan: NLL/pindhah + generic/trait/dinamis
        # + async inti dalam satu program, dikompile dari berkas
        # fixture sungguhan dan keluarannya persis.
        b = Path(t) / "pangolah_laporan"
        r = subprocess.run(
            [str(JOWO), str(OYOD / "uji/fixtures/contoh-lama/pangolah_laporan/utama.jowo"),
             "-o", str(b)], capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            priksa("conto-gabungan-v016", False, r.stdout + r.stderr)
        else:
            r = subprocess.run([str(b)], capture_output=True, text=True,
                               timeout=60)
            priksa("conto-gabungan-v016",
                   r.returncode == 0 and r.stdout == (
                       "Arin 90 21\n"
                       "cathetan: rajin lan teliti biji tetep: 90\n"
                       "biji dietung: 5 gaweyan rampung: 2\n"
                       "saluran lan kunci padha: true\n"
                       "biji Arin rampung\n"
                       "cathetan Arin rampung\n"
                       "laporan: gunggung biji 344\n"
                       "laporan: rajin lan teliti\n"
                       "wis dipindhah menyang laporan\n"),
                   f"entuk {r.stdout!r} {r.stderr!r}")

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
