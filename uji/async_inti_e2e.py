#!/usr/bin/env python3
"""E2E runtime async inti backend asli (v0.27.0).

Kabeh kasus mlaku ing backend asli (gawan, tanpa --backend=rust):
fiber stackful kooperatif siji ulir ing pustaka/intine/asli.jowo.
Oracle Rust diuji kapisah ing uji/bebarengan_e2e.py; berkas iki
mbuktekake dalan backend asli sing padha kanggo pangguna HP.

Kasus: timer paralel, spawn/join, panik/batal/timeout kanthi
urutan drop, saluran, bareng/atom, TCP loopback nganggo
sambung_bebarengan, rekursi async, generik, cekelan async,
fungsi async dadi nilai, tembe ing dhaptar/wangun,
gabung_kabeh/balapan/jadwal_saben, deadlock cetha, lan
1000 gaweyan timer, lan regresi wates tumpukan
per fiber A-09 (akeh fiber parkir + trap jero fiber).

Lakokake: JOWO=/dalan/jowo python3 uji/async_inti_e2e.py
Binari jowo kudu duwe pustaka/ ing sandhinge.
"""
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def jalan(w, jeneng, sumber, wates=20):
    p = w / f"{jeneng}.jowo"
    p.write_text(sumber)
    wiwit = time.monotonic()
    try:
        env = dict(os.environ, JOWO_TANPA_CACHE="1")
        r = subprocess.run([str(JOWO), str(p)], capture_output=True,
                           text=True, timeout=wates, env=env)
        return r.returncode, r.stdout, r.stderr, time.monotonic() - wiwit
    except subprocess.TimeoutExpired:
        return -1, "", "timeout", time.monotonic() - wiwit


def kasus(w, jeneng, sumber, dikarepake, wates=20):
    kode, metu, galat, suwene = jalan(w, jeneng, sumber, wates)
    priksa(jeneng, kode == 0 and metu == dikarepake,
           f"kode={kode} metu={metu!r} galat={galat!r}")
    return suwene


def kasus_binari(w, jeneng, sumber, dikarepake, wates=20):
    """Kompile dhisik, banjur ukur wektu binari asile wae.

    Kanggo timer paralel: wektu kompile ora oleh melu diukur,
    yen ora 4x250ms katon serial amarga kompile dhewe.
    """
    p = w / f"{jeneng}.jowo"
    p.write_text(sumber)
    binari = w / jeneng
    env = dict(os.environ, JOWO_TANPA_CACHE="1")
    r = subprocess.run([str(JOWO), "kompile", str(p), "-o", str(binari),
                        "--target", "linux-x86_64"],
                       capture_output=True, text=True, timeout=60, env=env)
    if r.returncode != 0:
        priksa(jeneng, False, f"kompile gagal: {r.stderr!r}")
        return 999.0
    wiwit = time.monotonic()
    try:
        r = subprocess.run([str(binari)], capture_output=True,
                           text=True, timeout=wates)
        suwene = time.monotonic() - wiwit
        priksa(jeneng, r.returncode == 0 and r.stdout == dikarepake,
               f"kode={r.returncode} metu={r.stdout!r} galat={r.stderr!r}")
        return suwene
    except subprocess.TimeoutExpired:
        priksa(jeneng, False, "timeout binari")
        return time.monotonic() - wiwit


def main():
    if not JOWO.exists():
        print(f"binari jowo ora ketemu: {JOWO} (pasang JOWO=...)")
        return 1
    with tempfile.TemporaryDirectory() as td:
        w = Path(td)

        suwene = kasus_binari(w, "timer-paralel", """
bebarengan fungsi turu_banjur(suwene: utuh, nilai: utuh) -> utuh:
    ngenteni turu_milidhetik(suwene)
    mbalekake nilai

bebarengan fungsi utama_async() -> utuh:
    iki g1 = wiwit_gaweyan(turu_banjur(250, 1))
    iki g2 = wiwit_gaweyan(turu_banjur(250, 2))
    iki g3 = wiwit_gaweyan(turu_banjur(250, 3))
    iki g4 = wiwit_gaweyan(turu_banjur(250, 4))
    iki total = 0
    cocogake ngenteni g1:
        Kasil(n): total = total + n
        Kliru(e): nulis e
    cocogake ngenteni g2:
        Kasil(n): total = total + n
        Kliru(e): nulis e
    cocogake ngenteni g3:
        Kasil(n): total = total + n
        Kliru(e): nulis e
    cocogake ngenteni g4:
        Kasil(n): total = total + n
        Kliru(e): nulis e
    mbalekake total

nulis lakokake_bebarengan(utama_async())
""", "10\n")
        priksa("timer-paralel-wektu", 0.2 <= suwene < 0.75,
               f"suwene={suwene:.3f}s (serial bakal 1.0s)")

        kasus(w, "ngalah-gantian", """
bebarengan fungsi tandha(bareng_tandha: bareng<tulisan>, aksara: tulisan) -> kosong:
    kanggo i ing 0 nganti 2:
        pasang_bareng(bareng_tandha, waca_bareng(bareng_tandha) + aksara)
        ngenteni ngalah_sedhela()

bebarengan fungsi utama_async() -> tulisan:
    iki b = gawe_bareng("")
    iki g1 = wiwit_gaweyan(tandha(salinan(b), "a"))
    iki g2 = wiwit_gaweyan(tandha(salinan(b), "b"))
    iki _r1 = ngenteni g1
    iki _r2 = ngenteni g2
    mbalekake waca_bareng(b)

nulis lakokake_bebarengan(utama_async())
""", "ababab\n")

        kasus(w, "panik-batal-timeout-drop", """
wangun Berkas:
    jeneng: tulisan

nglakoni Pungkasan kanggo Berkas:
    fungsi pungkasan(&owah awake):
        nulis "tutup", awake.jeneng

bebarengan fungsi suwe() -> utuh:
    iki a = Berkas { jeneng: "a" }
    iki b = Berkas { jeneng: "b" }
    ngenteni turu_milidhetik(5000)
    nulis a.jeneng, b.jeneng
    mbalekake 1

bebarengan fungsi panik() -> utuh:
    iki c = Berkas { jeneng: "c" }
    ngenteni turu_milidhetik(1)
    iki nol = 0
    mbalekake 1 / nol

bebarengan fungsi utama_async() -> kosong:
    iki g = wiwit_gaweyan(suwe())
    ngenteni turu_milidhetik(10)
    batalake_gaweyan(g)
    cocogake ngenteni g:
        Kasil(n): nulis "kasil", n
        Kliru(e): nulis "kliru", e
    cocogake ngenteni wates_wektu(suwe(), 10):
        Ana(n): nulis "ana", n
        OraAna: nulis "ora ana"
    iki g2 = wiwit_gaweyan(panik())
    cocogake ngenteni g2:
        Kasil(n): nulis "kasil", n
        Kliru(e): nulis "kliru", e

lakokake_bebarengan(utama_async())
nulis "rampung"
""", "tutup b\ntutup a\nkliru gaweyan dibatalake\n"
     "tutup b\ntutup a\nora ana\n"
     "tutup c\nkliru gaweyan panik: galat: etungan utuh kebak utawa dipara nol\n"
     "rampung\n")

        kasus(w, "saluran", """
bebarengan fungsi pangirim(p: pangirim<utuh>) -> kosong:
    kanggo i ing 1 nganti 3:
        ngenteni turu_milidhetik(5)
        iki ok = kirim_saluran(p, i * 10)
        yen ora ok:
            nulis "kirim gagal"
    tutup_pangirim(p)

bebarengan fungsi utama_async() -> utuh:
    iki (p, t) = gawe_saluran<utuh>()
    iki p2 = salinan(p)
    iki g = wiwit_gaweyan(pangirim(p2))
    tutup_pangirim(p)
    iki total = 0
    iki urip = bener
    nalika urip:
        cocogake ngenteni tampa_bebarengan(t):
            Ana(n): total = total + n
            OraAna: urip = salah
    iki _r = ngenteni g
    mbalekake total

nulis lakokake_bebarengan(utama_async())
""", "60\n")

        kasus(w, "bareng-atom", """
bebarengan fungsi utama_async() -> utuh:
    iki b = gawe_bareng([1, 2])
    iki owahi_f = fungsi (x: dhaptar<utuh>) -> dhaptar<utuh>:
        tambah(x, 3)
        mbalekake x
    iki anyar = owahi_bareng(b, owahi_f)
    iki a = gawe_atom(10)
    iki _l1 = tambah_atom(a, 5)
    iki _l2 = ganti_atom(a, 20)
    ngenteni turu_milidhetik(1)
    mbalekake dawa(waca_bareng(b)) * 100 + dawa(anyar) * 10 + waca_atom(a)

nulis lakokake_bebarengan(utama_async())
""", "350\n")

        kasus(w, "tcp-loopback", """
bebarengan fungsi server(pangrungu: pangrungu_bebarengan) -> asil<tulisan, tulisan>:
    iki sambungan = ngenteni nampa_bebarengan(pangrungu)?
    iki data = ngenteni waca_bebarengan(sambungan, 64)?
    iki _n = ngenteni kirim_bebarengan(sambungan, "wangsulan:" + data)?
    tutup_bebarengan(sambungan)
    mbalekake Kasil(data)

bebarengan fungsi utama_async() -> asil<tulisan, tulisan>:
    iki pangrungu = ngrungokake_bebarengan("127.0.0.1", 0)?
    iki port = port_pangrungu(pangrungu)
    iki g = wiwit_gaweyan(server(pangrungu))
    iki klien = ngenteni sambung_bebarengan("127.0.0.1", port)?
    iki _n = ngenteni kirim_bebarengan(klien, "halo")?
    iki wangsulan = ngenteni waca_bebarengan(klien, 64)?
    tutup_bebarengan(klien)
    cocogake ngenteni g:
        Kasil(asil_server):
            cocogake asil_server:
                Kasil(data): nulis "server tampa:", data
                Kliru(e): nulis "server kliru:", e
        Kliru(e): nulis "server kliru:", e
    mbalekake Kasil(wangsulan)

cocogake lakokake_bebarengan(utama_async()):
    Kasil(w): nulis w
    Kliru(e): nulis e
""", "server tampa: halo\nwangsulan:halo\n")

        kasus(w, "rekursi-generik-cekelan-nilai", """
bebarengan fungsi etung_mudhun(n: utuh) -> utuh:
    yen n == 0:
        mbalekake 0
    ngenteni ngalah_sedhela()
    mbalekake n + ngenteni etung_mudhun(n - 1)

bebarengan fungsi identitas<T>(x: T) -> T:
    ngenteni turu_milidhetik(1)
    mbalekake x

bebarengan fungsi turu_banjur(suwene: utuh, nilai: utuh) -> utuh:
    ngenteni turu_milidhetik(suwene)
    mbalekake nilai

bebarengan fungsi utama_async() -> utuh:
    iki f = turu_banjur
    iki cekel = bebarengan fungsi (x: utuh) -> utuh:
        ngenteni turu_milidhetik(1)
        mbalekake x * 2
    iki a = ngenteni etung_mudhun(5)
    iki b = ngenteni identitas("tulisan")
    iki c = ngenteni f(1, 5)
    iki d = ngenteni cekel(21)
    nulis b
    mbalekake a + c + d

nulis lakokake_bebarengan(utama_async())
""", "tulisan\n62\n")

        kasus(w, "tembe-dhaptar-wangun-gabung-balapan", """
wangun Wadhah:
    gaweyan: gaweyan<utuh>

bebarengan fungsi turu_banjur(suwene: utuh, nilai: utuh) -> utuh:
    ngenteni turu_milidhetik(suwene)
    mbalekake nilai

bebarengan fungsi utama_async() -> utuh:
    iki dhaptar_tembe: dhaptar<tembe<utuh>> = [turu_banjur(30, 1), turu_banjur(10, 2), turu_banjur(20, 3)]
    iki asil = ngenteni gabung_kabeh(dhaptar_tembe)
    iki menang = ngenteni balapan([turu_banjur(50, 9), turu_banjur(5, 7)])
    iki wadhah = Wadhah { gaweyan: wiwit_gaweyan(turu_banjur(1, 40)) }
    iki total = asil[0] + asil[1] + asil[2] + menang
    cocogake ngenteni wadhah.gaweyan:
        Kasil(n): total = total + n
        Kliru(e): nulis e
    mbalekake total

nulis lakokake_bebarengan(utama_async())
""", "53\n")

        kasus(w, "jadwal", """
bebarengan fungsi utama_async() -> utuh:
    iki tugas = bebarengan fungsi () -> kosong:
        nulis "tik"
    iki g = jadwal_saben(10, tugas)
    ngenteni turu_milidhetik(35)
    batalake_gaweyan(g)
    cocogake ngenteni g:
        Kasil(n): nulis "kasil"
        Kliru(e): nulis e
    mbalekake 3

nulis lakokake_bebarengan(utama_async())
""", "tik\ntik\ntik\ngaweyan dibatalake\n3\n")

        kode, metu, galat, _ = jalan(w, "deadlock", """
bebarengan fungsi utama_async() -> kosong:
    iki (p, t) = gawe_saluran<utuh>()
    iki asil = ngenteni tampa_bebarengan(t)
    nulis asil

lakokake_bebarengan(utama_async())
""", wates=10)
        priksa("deadlock-cetha",
               kode != 0 and "deadlock" in galat,
               f"kode={kode} metu={metu!r} galat={galat!r}")

        # Regresi A-09: batas tumpukan per fiber, bukan
        # penghitung kedalaman global proses. 250 tugas
        # masing-masing memegang rantai 32 fiber yang parkir
        # di ngenteni bersamaan; jumlah kedalaman gabungannya
        # jauh melewati batas lama 32768 dan dulu worker
        # mati trap, sekarang harus selesai semua.
        kasus(w, "fiber-parkir-akeh-wates-per-fiber", """
bebarengan fungsi rantai(n: utuh) -> utuh:
    yen n == 0:
        ngenteni turu_milidhetik(50)
        mbalekake 0
    mbalekake 1 + ngenteni rantai(n - 1)

bebarengan fungsi utama_async() -> utuh:
    iki gaweyan: dhaptar<gaweyan<utuh>> = []
    kanggo i ing 0 nganti 249:
        tambah(gaweyan, wiwit_gaweyan(rantai(32)))
    iki total = 0
    kanggo i ing 0 nganti 249:
        cocogake ngenteni gaweyan[i]:
            Kasil(n): total = total + n
            Kliru(e): nulis e
    mbalekake total

nulis lakokake_bebarengan(utama_async())
""", "8000\n", wates=30)

        # Pasangan regresi di atas: rekursi sinkron dalam
        # di satu fiber tetap trap terkendali (jadi Kliru
        # gaweyan), bukan segfault dan bukan tak terbatas,
        # dan scheduler tetap hidup sesudahnya.
        kasus(w, "jero-fiber-trap-terkendali", """
fungsi jero(n: utuh) -> utuh:
    yen n == 0:
        mbalekake 0
    mbalekake 1 + jero(n - 1)

bebarengan fungsi tugas_jero() -> utuh:
    ngenteni turu_milidhetik(1)
    mbalekake jero(100000)

bebarengan fungsi utama_async() -> kosong:
    iki g = wiwit_gaweyan(tugas_jero())
    cocogake ngenteni g:
        Kasil(n): nulis "kasil", n
        Kliru(e): nulis "kliru", e

lakokake_bebarengan(utama_async())
nulis "rampung"
""", "kliru gaweyan panik: galat: panggilan fungsi jero "
     "banget, ngliwati wates tumpukan; rekursi utawa drop "
     "bersarang kudu dikurangi\nrampung\n")

        kasus(w, "sewu-gaweyan-timer", """
bebarengan fungsi turu_banjur(nilai: utuh) -> utuh:
    ngenteni turu_milidhetik(50)
    mbalekake nilai

bebarengan fungsi utama_async() -> utuh:
    iki kabeh: dhaptar<gaweyan<utuh>> = []
    kanggo i ing 0 nganti 999:
        tambah(kabeh, wiwit_gaweyan(turu_banjur(i)))
    iki total = 0
    kanggo g ing kabeh:
        cocogake ngenteni g:
            Kasil(n): total = total + n
            Kliru(e): nulis e
    mbalekake total

nulis lakokake_bebarengan(utama_async())
""", "499500\n", wates=30)

    print(f"{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("gagal:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
