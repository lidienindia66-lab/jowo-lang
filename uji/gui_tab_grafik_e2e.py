#!/usr/bin/env python3
"""Uji tab, gambar, grafik native pandeleng v0.18.0 (GTK3/Cairo).

Pakai: python3 uji/gui_tab_grafik_e2e.py [jalur-jowo] [--screenshot JALUR.png]

Sing dibuktekake ing Xvfb: GtkNotebook (kaca dadi induk, callback
nalika_owah nampa nomer anyar, tab diklik XTEST sungguhan), GtkImage +
GdkPixbuf (PNG/JPG lokal, rasio, ganti/kosongake, berkas
ilang/rusak/dudu gambar/URL ditolak tanpa crash lan tanpa widget),
grafik Cairo batang/garis/bunder (bukti piksel warna persis saka
screenshot, dhata diowahi liwat klik tombol, negatif ing ngisor garis
nol, kosong/nol/gedhe-cilik banget/NaN-inf/cacah beda), gaya
peteng/padhang, conto uji/fixtures/contoh-lama/dasbor_toko saka cwd liya, penolakan
jinising (nilai tulisan/campuran ditolak; adaptasi dhaptar<utuh> mung
ing wates API, dudu fungsi pangguna), lan ldd/readelf (Cairo mung
program pandeleng, WebKit ora ana, program tanpa GUI resik).

Layar Xvfb + input XTEST dienggo bareng saka gui_native_e2e.py.
Tanpa Xvfb, GTK3, ffmpeg, utawa PIL rangkaian iki DILEWATI cetha.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gui_native_e2e as dhasar  # noqa: E402

ROOT, cek, kompile, tulis = dhasar.ROOT, dhasar.cek, dhasar.kompile, dhasar.tulis
UNGU, IJO_TOSKA, JINGGA = (107, 82, 235), (5, 158, 148), (240, 133, 20)


def cacah_warna(gambar, warna, wates=8):
    return sum(1 for p in gambar.getdata()
               if all(abs(a - b) <= wates for a, b in zip(p, warna)))


def kothak_warna(gambar, warna, wates=8):
    titik = [(x, y) for y in range(gambar.height) for x in range(gambar.width)
             if all(abs(a - b) <= wates for a, b in zip(gambar.getpixel((x, y)), warna))]
    return (min(x for x, _ in titik), min(y for _, y in titik),
            max(x for x, _ in titik), max(y for _, y in titik)) if titik else None


def panggon_tab(gambar):
    """Tengah saben tab saka screenshot: baris sing paling akeh warna
    tab (kapilih ungu #5b4bdb utawa #4c3cc4, liyane #222836/#e8eaf2)
    ing sisih ndhuwur jendela, banjur perangan sing kapisah cetha."""
    warna = [(91, 75, 219), (76, 60, 196), (34, 40, 54), (232, 234, 242)]
    paling, baris = 0, None
    for y in range(0, min(220, gambar.height)):
        xs = [x for x in range(gambar.width)
              if any(all(abs(a - b) <= 1 for a, b in zip(gambar.getpixel((x, y)), w))
                     for w in warna)]
        # Baris tab: akeh piksel nanging ora sak jembar jendela (latar).
        if 120 < len(xs) < gambar.width * 0.85 and len(xs) > paling:
            paling, baris = len(xs), (y, xs)
    assert baris, "tab ora ketemu ing screenshot"
    y, xs = baris
    perangan, wiwit, sadurunge = [], xs[0], xs[0]
    for x in xs[1:]:
        if x - sadurunge > 6:
            perangan.append((wiwit, sadurunge)); wiwit = x
        sadurunge = x
    perangan.append((wiwit, sadurunge))
    perangan = [(a, b) for a, b in perangan if b - a >= 35]
    return [((a + b) // 2, y + 6) for a, b in perangan]


def klik_tombol_ungu(layar, gambar):
    ungu = [(x, y) for y in range(gambar.height) for x in range(gambar.width)
            if (lambda r, g, b: b > 190 and 70 < r < 140 and 50 < g < 125)(
                *gambar.getpixel((x, y)))]
    saben = {}
    for x, y in ungu:
        saben[y] = saben.get(y, 0) + 1
    ys = sorted(y for y, n in saben.items() if n > 60)
    assert ys, "tombol ungu ora ketemu"
    # Tombol ing ngisor dhewe (tab kapilih uga ungu, ing ndhuwur).
    y = ys[-1] - 4
    xs = sorted(x for x, yy in ungu if yy == y)
    layar.klik(xs[len(xs) // 2], y)


API = '''
nganggo pandeleng

wadah callback_tab: utuh = 0
wadah aktif_ing_callback: utuh = -9
wadah callback_tanpa_kaca: utuh = 0

fungsi tab_owah():
    callback_tab = callback_tab + 1
    aktif_ing_callback = pandeleng.tab_aktif("tab")
    yen aktif_ing_callback < 0:
        callback_tanpa_kaca = 1

fungsi gedhe_banget() -> pecahan:
    iki n = 1.0
    iki i = 0
    nalika i < 300:
        n = n * 10.0
        i = i + 1
    mbalekake n

fungsi uji_ekstrim():
    iki gedhe = gedhe_banget()
    nulis "ekstrim:", pandeleng.atur_dhata_grafik("grafik", ["gedhe", "negatif", "cilik"], [gedhe, 0.0 - gedhe, 1.0 / gedhe])
    pandeleng.sawise(300, uji_bunder)

fungsi uji_bunder():
    iki gedhe = gedhe_banget()
    nulis "bunder gedhe:", pandeleng.atur_rupa_grafik("grafik", "batang"), pandeleng.atur_dhata_grafik("grafik", ["a", "b"], [gedhe, gedhe]), pandeleng.atur_rupa_grafik("grafik", "bunder")
    pandeleng.sawise(300, uji_nol)

fungsi uji_nol():
    nulis "nol lan kosong:", pandeleng.atur_dhata_grafik("grafik", ["a", "b"], [0, 0])
    pandeleng.sawise(300, uji_kosong)

fungsi uji_kosong():
    nulis "kosong:", pandeleng.atur_dhata_grafik("grafik", [], [])
    pandeleng.sawise(300, rampung)

fungsi rampung():
    nulis "isih urip sawise kabeh dhata ekstrim"
    pandeleng.tutup()

fungsi uji():
    nulis "tab awale:", pandeleng.cacah_tab("tab"), pandeleng.tab_aktif("tab"), pandeleng.cacah_tab("ora-ana"), pandeleng.tab_aktif("grafik"), callback_tanpa_kaca
    nulis "katon kaca:", pandeleng.katon("kaca_siji"), pandeleng.katon("kaca_loro")
    nulis "pilih ala:", pandeleng.pilih_tab("tab", 2), pandeleng.pilih_tab("tab", -1), pandeleng.pilih_tab("ora-ana", 0), pandeleng.tab_aktif("tab")
    nulis "pilih loro:", pandeleng.pilih_tab("tab", 1), pandeleng.tab_aktif("tab"), aktif_ing_callback, callback_tab >= 1
    nulis "gambar alami:", pandeleng.jembar_gambar("foto"), pandeleng.dhuwur_gambar("foto"), pandeleng.jembar_gambar("tab")
    nulis "rasio siji sisih:", pandeleng.atur_ukuran_gambar("foto", 100, -1), pandeleng.jembar_gambar("foto"), pandeleng.dhuwur_gambar("foto")
    nulis "rasio kothak:", pandeleng.atur_ukuran_gambar("foto", 90, 90), pandeleng.jembar_gambar("foto"), pandeleng.dhuwur_gambar("foto")
    nulis "rasio dhuwur:", pandeleng.atur_ukuran_gambar("foto", -1, 40), pandeleng.jembar_gambar("foto"), pandeleng.dhuwur_gambar("foto")
    nulis "ukuran ala:", pandeleng.atur_ukuran_gambar("foto", 0, -1), pandeleng.atur_ukuran_gambar("foto", -2, -1), pandeleng.atur_ukuran_gambar("foto", 99999, -1), pandeleng.jembar_gambar("foto")
    nulis "ganti ala tetep lawas:", pandeleng.atur_gambar("foto", sakubeng("UJI_ILANG")), pandeleng.atur_gambar("foto", sakubeng("UJI_RUSAK")), pandeleng.atur_gambar("foto", "https://contoh.invalid/foto.png"), pandeleng.jembar_gambar("foto"), pandeleng.dhuwur_gambar("foto")
    nulis "ganti jpg:", pandeleng.atur_gambar("foto", sakubeng("UJI_BIRU")), pandeleng.jembar_gambar("foto"), pandeleng.dhuwur_gambar("foto")
    nulis "kosongake:", pandeleng.kosongake_gambar("foto"), pandeleng.jembar_gambar("foto"), pandeleng.atur_gambar("foto", sakubeng("UJI_ABANG")), pandeleng.jembar_gambar("foto")
    iki tandha: dhaptar<tulisan> = ["A", "B", "C"]
    iki utuh_kabeh: dhaptar<utuh> = [10, 30, 20]
    nulis "dhata utuh:", pandeleng.atur_dhata_grafik("grafik", tandha, utuh_kabeh), dawa(utuh_kabeh), utuh_kabeh[1]
    nulis "dhata silihan:", pandeleng.atur_dhata_grafik("grafik", tandha, &utuh_kabeh)
    nulis "dhata pecahan:", pandeleng.atur_dhata_grafik("grafik", tandha, [1.5, 2.25, 0.5])
    iki nan = 0.0 / 0.0
    iki inf = 1.0 / 0.0
    nulis "dhata ala:", pandeleng.atur_dhata_grafik("grafik", ["A"], [1, 2]), pandeleng.atur_dhata_grafik("grafik", ["A"], [nan]), pandeleng.atur_dhata_grafik("grafik", ["A"], [inf]), pandeleng.atur_dhata_grafik("ora-ana", ["A"], [1]), pandeleng.atur_rupa_grafik("grafik", "lingkaran")
    iki akeh_tandha: dhaptar<tulisan> = []
    iki akeh_nilai: dhaptar<utuh> = []
    iki i = 0
    nalika i < 1025:
        tambah(akeh_tandha, "x")
        tambah(akeh_nilai, i)
        i = i + 1
    nulis "dhata kakehan:", pandeleng.atur_dhata_grafik("grafik", akeh_tandha, akeh_nilai)
    nulis "negatif batang:", pandeleng.atur_dhata_grafik("grafik", ["A", "B"], [10, -5]), pandeleng.atur_rupa_grafik("grafik", "bunder"), pandeleng.atur_rupa_grafik("grafik", "garis")
    nulis "bunder negatif:", pandeleng.atur_dhata_grafik("grafik", ["A", "B"], [10, 5]), pandeleng.atur_rupa_grafik("grafik", "bunder"), pandeleng.atur_dhata_grafik("grafik", ["A", "B"], [10, -1])
    pandeleng.atur_rupa_grafik("grafik", "batang")
    pandeleng.sawise(200, uji_ekstrim)

pandeleng.gaya("peteng")
pandeleng.jendela("utama", "UjiTabGrafik", 700, 480)
nulis "tab lan callback dhisik:", pandeleng.tab("utama", "tab"), pandeleng.nalika_owah("tab", tab_owah)
nulis "tab kabeh:", pandeleng.tab("utama", "tab"), pandeleng.kaca_tab("tab", "kaca_siji", "Siji"), pandeleng.kaca_tab("tab", "kaca_loro", "Loro"), pandeleng.kaca_tab("tab", "kaca_siji", "Maneh"), pandeleng.kaca_tab("utama", "ala1", "Ala"), pandeleng.kaca_tab("tab", "ala2", ""), pandeleng.tandha("tab", "ala3", "Ala")
nulis "grafik ala:", pandeleng.grafik("kaca_siji", "ala4", "lingkaran"), pandeleng.grafik("kaca_siji", "grafik", "batang")
nulis "gambar ala tanpa widget:", pandeleng.gambar("kaca_loro", "foto", sakubeng("UJI_ILANG")), pandeleng.gambar("kaca_loro", "foto", sakubeng("UJI_RUSAK")), pandeleng.gambar("kaca_loro", "foto", sakubeng("UJI_TEKS")), pandeleng.gambar("kaca_loro", "foto", sakubeng("UJI_GIF")), pandeleng.gambar("kaca_loro", "foto", sakubeng("UJI_ABANG"))
nulis "gambar kosong:", pandeleng.gambar("kaca_loro", "kosong", ""), pandeleng.jembar_gambar("kosong")
pandeleng.sawise(400, uji)
nulis "mlaku:", pandeleng.mlaku()
'''

INTERAKSI = '''
nganggo pandeleng

fungsi ganti_dhata():
    pandeleng.atur_dhata_grafik("batang", ["A", "B", "C", "D"], [38, 4, -4, 20])

fungsi ganti_gambar():
    pandeleng.atur_gambar("foto", sakubeng("UJI_BIRU"))

iki gaya = sakubeng("UJI_GAYA")
yen gaya == "":
    gaya = "peteng"
pandeleng.gaya(gaya)
pandeleng.jendela("utama", "InteraksiTab", 760, 540)
pandeleng.judhul("utama", "judhul", "Interaksi")
pandeleng.tab("utama", "tab")
pandeleng.kaca_tab("tab", "kaca_batang", "Batang")
pandeleng.grafik("kaca_batang", "batang", "batang")
pandeleng.atur_dhata_grafik("batang", ["A", "B", "C", "D"], [10, 34, -16, 0])
pandeleng.tombol("kaca_batang", "ganti", "Ganti dhata", ganti_dhata)
pandeleng.kaca_tab("tab", "kaca_garis", "Garis")
pandeleng.grafik("kaca_garis", "garis", "garis")
pandeleng.atur_dhata_grafik("garis", ["Senin", "Selasa", "Rebo", "Kemis", "Jemuah"], [4.5, 12.0, 7.5, 18.0, 11.0])
pandeleng.kaca_tab("tab", "kaca_bunder", "Bunder")
pandeleng.grafik("kaca_bunder", "bunder", "bunder")
pandeleng.atur_dhata_grafik("bunder", ["Panganan", "Omben", "Omah"], [50, 30, 20])
pandeleng.kaca_tab("tab", "kaca_gambar", "Gambar")
pandeleng.gambar("kaca_gambar", "foto", sakubeng("UJI_ABANG"))
pandeleng.atur_ukuran_gambar("foto", 360, -1)
pandeleng.tombol("kaca_gambar", "ganti_foto", "Ganti gambar", ganti_gambar)
nulis "mlaku:", pandeleng.mlaku()
'''


def gawe_gambar(td):
    from PIL import Image
    abang, biru = td / "abang.png", td / "biru.jpg"
    Image.new("RGB", (200, 100), (220, 30, 40)).save(abang)
    Image.new("RGB", (120, 120), (30, 80, 220)).save(biru, quality=95)
    Image.new("RGB", (40, 40), (0, 200, 0)).save(td / "ijo.gif")
    (td / "rusak.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"rusak" * 40)
    (td / "teks.png").write_text("dudu gambar, mung jenenge png\n")
    return {"UJI_ABANG": str(abang), "UJI_BIRU": str(biru),
            "UJI_ILANG": str(td / "ora-ana.png"), "UJI_RUSAK": str(td / "rusak.png"),
            "UJI_TEKS": str(td / "teks.png"), "UJI_GIF": str(td / "ijo.gif")}


def uji_api(layar, td, env):
    binari = kompile(tulis(td, "api.jowo", API), td / "api")
    r = dhasar.jalan_layar(layar, binari, env=env, timeout=30)
    cek("api metu dhewe tanpa crash", r.returncode == 0, r.stdout + r.stderr)
    for baris in [
        "tab lan callback dhisik: true true",
        "tab kabeh: false true true false false false false", "grafik ala: false true",
        "gambar ala tanpa widget: false false false false true",
        "gambar kosong: true 0",
        "tab awale: 2 0 -1 -1 0", "katon kaca: true false",
        "pilih ala: false false false 0", "pilih loro: true 1 1 true",
        "gambar alami: 200 100 -1", "rasio siji sisih: true 100 50",
        "rasio kothak: true 90 45", "rasio dhuwur: true 80 40",
        "ukuran ala: false false false 80",
        "ganti ala tetep lawas: false false false 80 40",
        "ganti jpg: true 40 40", "kosongake: true 0 true 80",
        "dhata utuh: true 3 30", "dhata silihan: true",
        "dhata pecahan: true",
        "dhata ala: false false false false false",
        "dhata kakehan: false", "negatif batang: true false true",
        "bunder negatif: true true false",
        "ekstrim: true", "bunder gedhe: true true true",
        "nol lan kosong: true", "kosong: true",
        "isih urip sawise kabeh dhata ekstrim", "mlaku: true",
    ]:
        cek(f"api: {baris[:46]}", baris in r.stdout, r.stdout + r.stderr)
    cek("ora ana peringatan GTK/Cairo ing stderr",
        "Gtk-WARNING" not in r.stderr and "CRITICAL" not in r.stderr, r.stderr)
    return binari


def uji_interaksi(layar, td, env):
    from PIL import Image
    binari = kompile(tulis(td, "interaksi.jowo", INTERAKSI), td / "interaksi")
    p = subprocess.Popen([str(binari)], cwd=td, env=layar.env(HOME=str(td), **env),
                         text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        cek("interaksi jendela katon", layar.fokus("InteraksiTab") is not None)
        time.sleep(0.8)
        batang = Image.open(layar.gambar(td / "batang.png")).convert("RGB")
        tab = panggon_tab(batang)
        cek("papat tab ketemu ing screenshot", len(tab) == 4, tab)
        ungu0, toska0, jingga0 = (cacah_warna(batang, w) for w in (UNGU, IJO_TOSKA, JINGGA))
        cek("batang telung warna persis katon",
            ungu0 > 1500 and toska0 > 5000 and jingga0 > 2000, (ungu0, toska0, jingga0))
        k_toska, k_jingga = kothak_warna(batang, IJO_TOSKA), kothak_warna(batang, JINGGA)
        cek("batang negatif ing ngisor batang positif",
            k_jingga[1] > k_toska[3] - 4, (k_toska, k_jingga))
        klik_tombol_ungu(layar, batang); time.sleep(0.6)
        anyar = Image.open(layar.gambar(td / "batang-anyar.png")).convert("RGB")
        ungu1, toska1 = cacah_warna(anyar, UNGU), cacah_warna(anyar, IJO_TOSKA)
        cek("klik Ganti dhata ngowahi grafik tenan",
            # Tombol ungu melu kaetung, mula ungu diukur saka mundhake.
            ungu1 > ungu0 + 1200 and toska1 < toska0 * 0.3, (ungu0, ungu1, toska0, toska1))
        layar.klik(*tab[1]); time.sleep(0.6)
        garis = Image.open(layar.gambar(td / "garis.png")).convert("RGB")
        cek("klik tab Garis: garis ungu katon, batang ilang",
            300 < cacah_warna(garis, UNGU) < 6000 and cacah_warna(garis, IJO_TOSKA) < 100,
            (cacah_warna(garis, UNGU), cacah_warna(garis, IJO_TOSKA)))
        layar.klik(*tab[2]); time.sleep(0.6)
        bunder = Image.open(layar.gambar(td / "bunder.png")).convert("RGB")
        b = [cacah_warna(bunder, w) for w in (UNGU, IJO_TOSKA, JINGGA)]
        cek("klik tab Bunder: telung bageyan miturut dhata 50/30/20",
            b[0] > b[1] > b[2] > 4000 and 1.35 < b[0] / b[1] < 2.1, b)
        layar.klik(*tab[3]); time.sleep(0.6)
        foto = Image.open(layar.gambar(td / "foto.png")).convert("RGB")
        abang = cacah_warna(foto, (220, 30, 40), 10)
        cek("klik tab Gambar: PNG abang 360x180 katon", abang > 50000, abang)
        klik_tombol_ungu(layar, foto); time.sleep(0.6)
        biru_g = Image.open(layar.gambar(td / "foto-biru.png")).convert("RGB")
        cek("klik Ganti gambar: JPG biru ngganti PNG",
            cacah_warna(biru_g, (30, 80, 220), 28) > 40000
            and cacah_warna(biru_g, (220, 30, 40), 10) < 500,
            (cacah_warna(biru_g, (30, 80, 220), 28), cacah_warna(biru_g, (220, 30, 40), 10)))
        cek("interaksi isih urip", p.poll() is None, p.poll())
    finally:
        p.terminate()
        try:
            p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            p.kill()
    # Gaya padhang: papan grafik putih, batang tetep warna persis.
    p = subprocess.Popen([str(binari)], cwd=td,
                         env=layar.env(HOME=str(td), UJI_GAYA="padhang", **env),
                         text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        cek("padhang jendela katon", layar.fokus("InteraksiTab") is not None)
        time.sleep(0.8)
        padhang = Image.open(layar.gambar(td / "padhang.png")).convert("RGB")
        cek("padhang: papan putih lan batang kebaca",
            cacah_warna(padhang, (255, 255, 255), 3) > 60000
            and cacah_warna(padhang, IJO_TOSKA) > 5000,
            (cacah_warna(padhang, (255, 255, 255), 3), cacah_warna(padhang, IJO_TOSKA)))
    finally:
        p.terminate()
        try:
            p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            p.kill()
    return binari


def uji_contoh(layar, td):
    from PIL import Image
    binari = kompile(ROOT / "uji/fixtures/contoh-lama/dasbor_toko/utama.jowo", td / "dasbor")
    ldd = subprocess.run(["ldd", str(binari)], text=True, capture_output=True).stdout
    cek("dasbor ldd: GTK+Cairo+pixbuf, tanpa WebKit",
        all(s in ldd for s in ("libgtk-3.so.0", "libcairo.so.2", "libgdk_pixbuf-2.0.so.0"))
        and "webkit" not in ldd.lower(), ldd)
    if shutil.which("readelf"):
        needed = subprocess.run(["readelf", "-d", str(binari)], text=True,
                                capture_output=True).stdout
        cek("dasbor DT_NEEDED libcairo langsung (dudu mung gumantunge GTK)",
            "libcairo.so.2" in needed, needed)
    p = subprocess.Popen([str(binari)], cwd=td, env=layar.env(HOME=str(td)),
                         text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        cek("dasbor saka cwd liya katon (berkas gawan ketemu)",
            layar.fokus("Dasbor Toko") is not None)
        time.sleep(0.9)
        ringkesan = Image.open(layar.gambar(td / "dasbor.png")).convert("RGB")
        tab = panggon_tab(ringkesan)
        cek("dasbor telung tab", len(tab) == 3, tab)
        cek("dasbor grafik stok katon",
            cacah_warna(ringkesan, UNGU) > 3000 and cacah_warna(ringkesan, IJO_TOSKA) > 3000,
            (cacah_warna(ringkesan, UNGU), cacah_warna(ringkesan, IJO_TOSKA)))
        layar.klik(*tab[2]); time.sleep(0.7)
        foto = Image.open(layar.gambar(td / "dasbor-gambar.png")).convert("RGB")
        beda = sum(1 for a, b in zip(ringkesan.getdata(), foto.getdata()) if a != b)
        cek("dasbor tab Gambar nuduhake toko.png", beda > 60000, beda)
        layar.klik(*tab[0]); time.sleep(0.7)
        tujuan = dhasar.SCREENSHOT or td / "dasbor-toko.png"
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        asil = Image.open(layar.gambar(tujuan)).convert("RGB")
        kothak = asil.convert("L").getbbox()
        if kothak:
            asil.crop((0, 0, kothak[2], kothak[3])).save(tujuan)
        cek("screenshot dasbor ana isine", tujuan.stat().st_size > 10000,
            tujuan.stat().st_size)
        cek("dasbor isih urip", p.poll() is None, p.poll())
    finally:
        p.terminate()
        try:
            p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            p.kill()


def uji_jinising_lan_ldd(td, binari_gui):
    ala = {
        "nilai grafik tulisan": 'nganggo pandeleng\npandeleng.atur_dhata_grafik("g", ["A"], ["10"])\n',
        "nilai grafik dudu dhaptar": 'nganggo pandeleng\npandeleng.atur_dhata_grafik("g", ["A"], 10)\n',
        "tandha grafik utuh": 'nganggo pandeleng\npandeleng.atur_dhata_grafik("g", [1], [10])\n',
        "dhaptar campuran": 'nganggo pandeleng\npandeleng.atur_dhata_grafik("g", ["A", "B"], [1, 2.5])\n',
        "indeks tab pecahan": 'nganggo pandeleng\nnulis pandeleng.pilih_tab("t", 1.5)\n',
        "dalan gambar utuh": 'nganggo pandeleng\npandeleng.gambar("a", "b", 42)\n',
        "callback tab dudu fungsi": 'nganggo pandeleng\npandeleng.nalika_owah("t", "dudu")\n',
        # Adaptasi dhaptar<utuh> mung wates API: fungsi pangguna ketat.
        "fungsi pangguna dhaptar pecahan": (
            'fungsi f(d: dhaptar<pecahan>) -> utuh:\n    mbalekake dawa(d)\n'
            'iki x: dhaptar<utuh> = [1, 2]\nnulis f(x)\n'),
    }
    for jeneng, isi in ala.items():
        sumber = tulis(td, f"ala_{abs(hash(jeneng)) % 99999}.jowo", isi)
        r = subprocess.run([str(dhasar.JOWO), str(sumber), "-o", str(td / "ala")],
                           cwd=ROOT, env=dhasar.ENV, text=True, capture_output=True)
        weton = r.stdout + r.stderr
        cek(f"type checker nolak {jeneng}",
            r.returncode != 0 and "rustc" not in weton, weton)
    halo = kompile(tulis(td, "halo.jowo", 'nulis "halo"\n'), td / "halo")
    ldd = subprocess.run(["ldd", str(halo)], text=True, capture_output=True).stdout.lower()
    cek("program tanpa GUI ora nautake GTK/Cairo/pixbuf/WebKit",
        not any(s in ldd for s in ("gtk", "cairo", "pixbuf", "webkit")), ldd)


def main():
    if not shutil.which("Xvfb") or not shutil.which("ffmpeg"):
        print("LEWATI gui_tab_grafik: Xvfb utawa ffmpeg ora ana")
        return 0
    try:
        import PIL  # noqa: F401
    except ImportError:
        print("LEWATI gui_tab_grafik: PIL ora ana")
        return 0
    pustaka = subprocess.run(["ldconfig", "-p"], text=True, capture_output=True).stdout
    if "libgtk-3.so.0" not in pustaka or "libcairo.so.2" not in pustaka:
        print("LEWATI gui_tab_grafik: runtime GTK3/Cairo ora ana")
        return 0
    layar = dhasar.Layar()
    try:
        with tempfile.TemporaryDirectory() as t:
            td = Path(t)
            env = gawe_gambar(td)
            uji_api(layar, td, env)
            binari = uji_interaksi(layar, td, env)
            uji_contoh(layar, td)
            uji_jinising_lan_ldd(td, binari)
    finally:
        layar.tutup()
    print(f"KABEH LULUS ({dhasar.CACAH} pamriksa)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
