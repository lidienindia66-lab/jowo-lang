#!/usr/bin/env python3
"""E2E json umum bertipe, tanggal/wektu, lan unicode (v0.19.0).

JSON: urai/tulis bersarang kebak, utuh i64 persis, kunci pindho
ditolak, surrogate, galat baris/kolom/bita, wates jero/nilai/bita,
gawe/maca/ngowahi, NaN/tanpa wates. Tanggal: ISO 8601, kabisat lan
wates sasi/taun, geser tetep/UTC/lokal sistem (kalebu DST yen tzdata
ana), tambah/selisih, pola format. Unicode: titik kode (aksara Jawa,
emoji gabungan, tandha gabung), dudu grapheme lan dudu bita lawas.
Plus: penolakan pemeriksa jinising/pinjam sadurunge rustc, API lawas
(dhata.waca_json, aksara bita) tetep mlaku, lan conto absensi/lembur.

Lakokake: python3 uji/json_tanggal_unicode_e2e.py
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def kompile(wadhah, jeneng, sumber):
    layang = wadhah / f"{jeneng}.jowo"
    layang.write_text(sumber, encoding="utf-8")
    return subprocess.run([str(JOWO), str(layang), "-o", str(wadhah / jeneng)],
                          capture_output=True, text=True)


def mlaku(wadhah, jeneng, sumber, argumen=(), env=None):
    asil = kompile(wadhah, jeneng, sumber)
    if asil.returncode != 0:
        return None, asil.stdout + asil.stderr
    r = subprocess.run([str(wadhah / jeneng), *argumen],
                       capture_output=True, text=True, env=env)
    return r, r.stdout + r.stderr


def kudu(wadhah, jeneng, sumber, bageyan):
    """Program kudu mlaku lan wetone ngemot saben bageyan, urut."""
    r, weton = mlaku(wadhah, jeneng, sumber)
    panggon, urut = 0, r is not None and r.returncode == 0
    for b in bageyan:
        ketemu = weton.find(b, panggon)
        if ketemu < 0:
            urut = False
            break
        panggon = ketemu + len(b)
    priksa(jeneng, urut, f"bageyan {bageyan!r}\nweton:\n{weton}")
    return weton


SIRAH = '''nganggo json
nganggo tanggal
nganggo unicode
fungsi kj(x: asil<json, tulisan>) -> json:
    cocogake x:
        Kasil(v): mbalekake v
        Kliru(e):
            nulis_galat("KLIRU-ORA-DIKAREPAKE " + e)
            metu(1)
            mbalekake json.nul()
fungsi kt(x: asil<tanggal, tulisan>) -> tanggal:
    cocogake x:
        Kasil(v): mbalekake v
        Kliru(e):
            nulis_galat("KLIRU-ORA-DIKAREPAKE " + e)
            metu(1)
            mbalekake tanggal.saiki_utc()
fungsi ks(x: asil<tulisan, tulisan>) -> tulisan:
    cocogake x:
        Kasil(v): mbalekake v
        Kliru(e):
            nulis_galat("KLIRU-ORA-DIKAREPAKE " + e)
            metu(1)
            mbalekake ""
fungsi kliru_j(x: asil<json, tulisan>) -> tulisan:
    cocogake x:
        Kasil(v): mbalekake "DUDU-KLIRU " + json.jinising(v)
        Kliru(e): mbalekake e
fungsi kliru_t(x: asil<tanggal, tulisan>) -> tulisan:
    cocogake x:
        Kasil(v): mbalekake "DUDU-KLIRU " + tanggal.dadi_iso(v)
        Kliru(e): mbalekake e
fungsi tj(v: &json) -> tulisan:
    mbalekake ks(json.dadi_tulisan(v))
'''


def main():
    # Binari utama adalah binari Jowo hasil bootstrap; suite tidak
    # membangun kompiler sendiri dan tidak memakai Cargo/rustc.
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, "
              "atau letakkan hasil bootstrap di asil/jowo)")
        return 1
    w = Path(tempfile.mkdtemp(prefix="json-tanggal-unicode-e2e-"))

    # ---- JSON: urai/tulis, presisi, jinising, maca -------------------
    kudu(w, "json_urai_tulis", SIRAH + r'''
iki v = kj(json.urai("  { \"jeneng\" : \"Sari ꦱꦫꦶ\", \"id\": 9007199254740993, \"skor\": 1.0, \"aktif\": true, \"cathetan\": null, \"barang\": [1, 2.5, \"é😀\", {\"jero\": [true, false]}], \"kosong_d\": [], \"kosong_o\": {} } "))
nulis tj(v)
nulis json.jinising(v), json.cacah(v), json.ana_kunci(v, "id"), json.ana_kunci(v, "ora")
nulis json.kunci_kabeh(v)
iki id = kj(json.urai("9007199254740993"))
nulis json.jinising(id), json.isine_utuh(id), json.isine_pecahan(id)
cocogake json.isine_utuh(id):
    Ana(n): nulis n + 1
    OraAna: nulis "ora"
nulis tj(kj(json.urai("9223372036854775807"))), tj(kj(json.urai("-9223372036854775808")))
nulis tj(kj(json.urai("-0"))), tj(kj(json.urai("-0.0"))), tj(kj(json.urai("1e2"))), tj(kj(json.urai("1.5E-3")))
nulis tj(kj(json.urai("1e-999"))), json.jinising(kj(json.urai("1e2")))
nulis tj(kj(json.urai("\"\u00e9\ud83d\ude00\u0041\"")))
nulis tj(kj(json.urai("\"a\\nb\\tc\/d\"")))
nulis tj(kj(json.urai("\"\u0001\"")))
nulis tj(json.saka_tulisan("a\"b\\c\nd"))
iki d = kj(json.urai("[10,\"x\",null]"))
nulis json.cacah(d), json.jupuk_indeks(d, 1), json.jupuk_indeks(d, 3), json.jupuk_indeks(d, -1)
nulis json.jupuk(d, "a"), json.cacah(json.saka_utuh(1)), json.kunci_kabeh(d)
nulis json.isine_bolean(kj(json.urai("true"))), json.isine_tulisan(kj(json.urai("\"x\""))), json.isine_utuh(json.nul())
nulis json.padha(kj(json.urai("{\"a\":1,\"b\":[2]}")), kj(json.urai("{\"b\":[2],\"a\":1}")))
nulis json.padha(kj(json.urai("1")), kj(json.urai("1.0"))), json.padha(json.nul(), json.nul())
iki bali = kj(json.urai(tj(v)))
nulis json.padha(v, bali)
nulis ks(json.dadi_tulisan_rapi(kj(json.urai("{\"a\":[1,{}],\"b\":[]}")), 4))
''', [
        '{"jeneng":"Sari ꦱꦫꦶ","id":9007199254740993,"skor":1.0,"aktif":true,'
        '"cathetan":null,"barang":[1,2.5,"é😀",{"jero":[true,false]}],'
        '"kosong_d":[],"kosong_o":{}}',
        "objek 8 true false",
        '["jeneng", "id", "skor", "aktif", "cathetan", "barang", "kosong_d", "kosong_o"]',
        "utuh Some(9007199254740993) None",
        "9007199254740994",
        "9223372036854775807 -9223372036854775808",
        "0 -0.0 100.0 0.0015",
        "0.0 pecahan",
        '"é😀A"',
        r'"a\nb\tc/d"',
        r'"\u0001"',
        r'"a\"b\\c\nd"',
        '3 Some(Tulisan("x")) None None',
        "None -1 []",
        'Some(true) Some("x") None',
        "true\nfalse true",
        "true\n",
        '{\n    "a": [\n        1,\n        {}\n    ],\n    "b": []\n}',
    ])

    # ---- JSON: galat kanthi panggonan, wates jero --------------------
    kudu(w, "json_galat", SIRAH + r'''
nulis kliru_j(json.urai(""))
nulis kliru_j(json.urai("{"))
nulis kliru_j(json.urai("[1,]"))
nulis kliru_j(json.urai("{\"a\":1,\"a\":2}"))
nulis kliru_j(json.urai("{\n  \"a\": tru}"))
nulis kliru_j(json.urai("\"\ud83d\""))
nulis kliru_j(json.urai("\"\ude00\""))
nulis kliru_j(json.urai("\"\ud83d\u0041\""))
nulis kliru_j(json.urai("9223372036854775808"))
nulis kliru_j(json.urai("-9223372036854775809"))
nulis kliru_j(json.urai("1e999"))
nulis kliru_j(json.urai("NaN"))
nulis kliru_j(json.urai("[1] x"))
nulis kliru_j(json.urai("01"))
nulis kliru_j(json.urai("1."))
nulis kliru_j(json.urai("'x'"))
nulis kliru_j(json.urai("\"a\nb\""))
nulis kliru_j(json.saka_pecahan(0.0 / 0.0))
nulis kliru_j(json.saka_pecahan(1.0 / 0.0))
cocogake json.dadi_tulisan_rapi(json.nul(), 9):
    Kasil(s): nulis "DUDU-KLIRU", s
    Kliru(e): nulis e
cocogake json.dadi_tulisan_rapi(json.nul(), 0):
    Kasil(s): nulis "DUDU-KLIRU", s
    Kliru(e): nulis e
iki jero_ok = ""
iki i = 0
nalika i < 128:
    jero_ok = jero_ok + "["
    i = i + 1
i = 0
nalika i < 128:
    jero_ok = jero_ok + "]"
    i = i + 1
nulis json.jinising(kj(json.urai(jero_ok)))
nulis kliru_j(json.urai("[" + jero_ok + "]"))
''', [
        "galat json: baris 1, kolom 1, bita 0: isian rampung",
        "baris 1, kolom 2, bita 1: dikarepake tulisan ing kutip",
        "baris 1, kolom 4, bita 3: dikarepake nilai json",
        "baris 1, kolom 8, bita 7: kunci 'a' ditulis kaping pindho",
        "baris 2, kolom 8, bita 9: dikarepake true",
        "surrogate ndhuwur dhewekan",
        "surrogate ngisor dhewekan",
        "pasangan surrogate kliru",
        "utuh ing njaba i64",
        "utuh ing njaba i64",
        "pecahan ngluwihi f64",
        "dikarepake nilai json",
        "ana isian turahan sawise nilai json",
        "ana isian turahan sawise nilai json",
        "sawise titik kudu ana digit",
        "dikarepake nilai json",
        "aksara kontrol wuda",
        "pecahan NaN utawa tanpa wates ora ana ing json",
        "pecahan NaN utawa tanpa wates ora ana ing json",
        "geser 9 kliru, kudu 1 nganti 8",
        "geser 0 kliru, kudu 1 nganti 8",
        "dhaptar\n",
        "wadah bersarang jero banget, watese 128",
    ])

    # ---- JSON: wates nilai lan bita liwat berkas ---------------------
    program_wates = SIRAH + '''
iki isi = waca_berkas(argumen(0))
cocogake json.urai(isi):
    Kasil(v): nulis json.jinising(v), json.cacah(v)
    Kliru(e): nulis e
'''
    asil = kompile(w, "json_wates", program_wates)
    priksa("json_wates kompile", asil.returncode == 0, asil.stdout + asil.stderr)
    for jeneng, isi, dikarepake in [
            ("nilai 100.000 oleh", "[" + ",".join(["0"] * 99_999) + "]",
             "dhaptar 99999"),
            ("nilai 100.001 ditolak", "[" + ",".join(["0"] * 100_000) + "]",
             "nilai kakehan, watese 100000"),
            ("isian ngluwihi 8 MiB ditolak",
             '"' + "a" * (8 * 1024 * 1024) + '"', "kegedhen, watese 8388608")]:
        berkas = w / "wates.json"
        berkas.write_text(isi)
        r = subprocess.run([str(w / "json_wates"), str(berkas)],
                           capture_output=True, text=True)
        priksa(jeneng, r.returncode == 0 and dikarepake in r.stdout,
               r.stdout[:300] + r.stderr[:300])

    # ---- JSON: gawe lan ngowahi ---------------------------------------
    kudu(w, "json_owah", SIRAH + r'''
iki o: json = json.objek_kosong()
nulis json.atur(o, "jeneng", json.saka_tulisan("Sari"))
nulis json.atur(o, "jeneng", json.saka_tulisan("Budi"))
nulis json.atur(o, "nul", json.nul()), json.atur(o, "bener", json.saka_bolean(bener))
nulis json.atur(o, "skor", kj(json.saka_pecahan(2.5)))
iki d = json.dhaptar_kosong()
nulis json.tambah(d, json.saka_utuh(1)), json.tambah(d, json.saka_utuh(2))
nulis json.atur_indeks(d, 0, json.saka_utuh(9))
nulis json.atur(o, "dhaptar", d)
nulis tj(o)
nulis json.busak(o, "nul"), json.busak(o, "nul")
iki d2 = kj(json.urai("[1,2,3]"))
nulis json.busak_indeks(d2, 1), tj(d2)
nulis json.atur(d2, "a", json.nul())
nulis json.tambah(o, json.nul())
nulis json.atur_indeks(d2, 5, json.nul())
nulis json.busak(d2, "a"), json.busak_indeks(d2, -1)
# Jero sing digawe nganggo owah-owahan uga diwatesi.
iki jero = json.dhaptar_kosong()
iki i = 0
iki mandheg = ""
nalika i < 200 lan mandheg == "":
    iki anyar = json.dhaptar_kosong()
    cocogake json.tambah(anyar, jero):
        Kasil(n): jero = anyar
        Kliru(e):
            mandheg = e
            jero = json.nul()
    i = i + 1
nulis i, mandheg
''', [
        "Ok(false)\nOk(true)",
        "Ok(false) Ok(false)",
        "Ok(false)",
        "Ok(1) Ok(2)",
        "Ok(true)",
        '{"jeneng":"Budi","nul":null,"bener":true,"skor":2.5,"dhaptar":[9,2]}',
        "Ok(true) Ok(false)",
        "Ok(Utuh(2)) [1,3]",
        "atur butuh objek, diwenehi dhaptar",
        "tambah butuh dhaptar, diwenehi objek",
        "indeks 5 ing njaba dhaptar sing isine 2",
        "busak butuh objek",
        "indeks -1 ing njaba",
        "wadah bersarang 129 jero banget, watese 128",
    ])

    # ---- Tanggal -------------------------------------------------------
    kudu(w, "tanggal", SIRAH + r'''
iki nol = kt(tanggal.saka_epoch_dhetik(0))
nulis tanggal.dadi_iso(nol), tanggal.jeneng_dina(nol), tanggal.dina_minggu(nol)
iki t = kt(tanggal.saka_komponen(2026, 12, 14, 15, 22, 37, 420))
nulis tanggal.dadi_iso(t), tanggal.epoch_dhetik(t), tanggal.geser_dhetik(t)
nulis tanggal.taun(t), tanggal.sasi(t), tanggal.dina(t), tanggal.jam(t), tanggal.menit(t), tanggal.dhetik(t), tanggal.milidhetik(t)
nulis tanggal.jeneng_dina(t), tanggal.dina_minggu(t)
# tanggal Copy: t isih bisa dienggo sawise dipasrahake kaping pirang-pirang
nulis tanggal.dadi_iso(kt(tanggal.ing_utc(t))), tanggal.epoch_dhetik(kt(tanggal.ing_utc(t))) == tanggal.epoch_dhetik(t)
nulis tanggal.dadi_iso(kt(tanggal.ing_geser(t, -330)))
nulis tanggal.dadi_iso(kt(tanggal.urai("2026-12-14")))
nulis tanggal.dadi_iso(kt(tanggal.urai("2026-12-14T15:22")))
nulis tanggal.dadi_iso(kt(tanggal.urai("2026-12-14 15:22:37")))
nulis tanggal.dadi_iso(kt(tanggal.urai("2026-12-14T15:22:37.250Z")))
nulis tanggal.milidhetik(kt(tanggal.urai("2026-12-14T15:22:37.123456789Z")))
nulis tanggal.dadi_iso(kt(tanggal.urai("2026-12-14T15:22:37+0700")))
nulis tanggal.dadi_iso(kt(tanggal.urai("2026-12-14T15:22:37+07")))
nulis tanggal.dadi_iso(kt(tanggal.urai("2026-12-14T15:22:37-05:30"))), tanggal.geser_dhetik(kt(tanggal.urai("2026-12-14T15:22:37-05:30")))
nulis tanggal.dadi_iso(kt(tanggal.urai("2024-02-29"))), tanggal.jeneng_dina(kt(tanggal.urai("2024-02-29")))
nulis tanggal.dadi_iso(kt(tanggal.urai("2000-02-29")))
nulis kliru_t(tanggal.urai("2023-02-29"))
nulis kliru_t(tanggal.urai("1900-02-29"))
nulis tanggal.taun_kabisat(2024), tanggal.taun_kabisat(1900), tanggal.taun_kabisat(2000), tanggal.cacah_dina_sasi(2024, 2), tanggal.cacah_dina_sasi(2026, 13)
nulis tanggal.dadi_iso(kt(tanggal.tambah_dina(kt(tanggal.urai("2026-12-31T23:00:00+07:00")), 1)))
nulis tanggal.dadi_iso(kt(tanggal.tambah_dina(kt(tanggal.urai("2024-02-28")), 1)))
nulis tanggal.dadi_iso(kt(tanggal.tambah_dhetik(kt(tanggal.urai("2026-01-01")), -1)))
nulis tanggal.dadi_iso(kt(tanggal.tambah_jam(t, 2))), tanggal.dadi_iso(kt(tanggal.tambah_menit(t, -22)))
iki mlebu = kt(tanggal.urai("2026-12-14T08:00:00+07:00"))
iki metu_wektu = kt(tanggal.urai("2026-12-14T18:30:00.500+07:00"))
nulis tanggal.selisih_dhetik(metu_wektu, mlebu), tanggal.selisih_milidhetik(metu_wektu, mlebu)
nulis tanggal.selisih_dina(kt(tanggal.urai("2027-01-01T00:30:00+07:00")), mlebu)
nulis ks(tanggal.format(t, "%A, %d-%m-%Y %H:%M:%S %z %%"))
cocogake tanggal.format(t, "%Q"):
    Kasil(s): nulis "DUDU-KLIRU", s
    Kliru(e): nulis e
nulis tanggal.dadi_iso(kt(tanggal.urai("0001-01-01"))), tanggal.jeneng_dina(kt(tanggal.urai("0001-01-01")))
nulis tanggal.dadi_iso(kt(tanggal.urai("9999-12-31"))), tanggal.jeneng_dina(kt(tanggal.urai("9999-12-31")))
nulis kliru_t(tanggal.tambah_dina(kt(tanggal.urai("9999-12-31")), 1))
nulis kliru_t(tanggal.urai("0000-01-01"))
nulis kliru_t(tanggal.urai("2026-12-14T24:00:00Z"))
nulis kliru_t(tanggal.urai("2026-12-14T23:59:60Z"))
nulis kliru_t(tanggal.urai("2026-12-14T15:00:00+24:00"))
nulis kliru_t(tanggal.urai("14-12-2026"))
nulis kliru_t(tanggal.urai("2026-12-14T15:00:00Z turahan"))
nulis kliru_t(tanggal.saka_epoch_dhetik(999999999999999))
iki sadurunge = kt(tanggal.urai("1969-12-31T23:59:59.500Z"))
nulis tanggal.epoch_milidhetik(sadurunge), tanggal.epoch_dhetik(sadurunge)
nulis tanggal.dadi_iso(kt(tanggal.saka_epoch_milidhetik(-500)))
nulis mlebu < metu_wektu, mlebu == kt(tanggal.urai("2026-12-14T08:00:00+07:00"))
''', [
        "1970-01-01T00:00:00Z Kemis 4",
        "2026-12-14T15:22:37+07:00 1797236557 25200",
        "2026 12 14 15 22 37 0",
        "Senen 1",
        "2026-12-14T08:22:37Z true",
        "2026-12-14T02:52:37-05:30",
        "2026-12-14T00:00:00Z",
        "2026-12-14T15:22:00Z",
        "2026-12-14T15:22:37Z",
        "2026-12-14T15:22:37.250Z",
        "\n123\n",
        "2026-12-14T15:22:37+07:00",
        "2026-12-14T15:22:37+07:00",
        "2026-12-14T15:22:37-05:30 -19800",
        "2024-02-29T00:00:00Z Kemis",
        "2000-02-29T00:00:00Z",
        "dina 29 kliru kanggo 2023-02 (isine 28 dina)",
        "dina 29 kliru kanggo 1900-02 (isine 28 dina)",
        "true false true Ok(29)",
        "sasi 13 kliru",
        "2027-01-01T23:00:00+07:00",
        "2024-02-29T00:00:00Z",
        "2025-12-31T23:59:59Z",
        "2026-12-14T17:22:37+07:00 2026-12-14T15:00:37+07:00",
        "37800 37800500",
        "\n18\n",
        "Senen, 14-12-2026 15:22:37 +07:00 %",
        "pola '%Q' ora dikenal",
        "0001-01-01T00:00:00Z Senen",
        "9999-12-31T00:00:00Z Jemuah",
        "ing njaba 1 nganti 9999",
        "taun 0 ing njaba 1 nganti 9999",
        "wektu 24:0:0.0 kliru",
        "tanpa dhetik kabisat",
        "geser zona ing njaba",
        "galat tanggal:",
        "ana isian turahan sawise tanggal",
        "ing njaba taun 1 nganti 9999",
        "-500 -1",
        "1969-12-31T23:59:59.500Z",
        "true true",
    ])

    # Zona lokal sistem: TZ + tzdata mesin, kalebu DST. Dilewati kanthi
    # sebab yen tzdata ora ana (asil lokal ngetutake mesin, dudu janji).
    program_lokal = SIRAH + '''
iki panas = kt(tanggal.urai("2026-07-01T12:00:00Z"))
iki adhem = kt(tanggal.urai("2026-01-15T12:00:00Z"))
nulis tanggal.dadi_iso(kt(tanggal.ing_lokal(panas)))
nulis tanggal.dadi_iso(kt(tanggal.ing_lokal(adhem)))
nulis tanggal.epoch_dhetik(tanggal.saiki_utc()), tanggal.epoch_dhetik(tanggal.saiki())
'''
    asil = kompile(w, "tanggal_lokal", program_lokal)
    priksa("tanggal_lokal kompile", asil.returncode == 0,
           asil.stdout + asil.stderr)
    for zona, dikarepake in [
            ("Asia/Jakarta", ["2026-07-01T19:00:00+07:00",
                              "2026-01-15T19:00:00+07:00"]),
            ("America/New_York", ["2026-07-01T08:00:00-04:00",
                                  "2026-01-15T07:00:00-05:00"])]:
        if not (Path("/usr/share/zoneinfo") / zona).exists():
            print(f"LEWATI lokal {zona}: tzdata ora ana ing mesin iki")
            continue
        env = dict(os.environ, TZ=zona)
        sadurunge = int(time.time())
        r = subprocess.run([str(w / "tanggal_lokal")],
                           capture_output=True, text=True, env=env)
        baris = r.stdout.splitlines()
        saiki = [int(x) for x in baris[2].split()] if len(baris) > 2 else []
        priksa(f"lokal {zona} (DST saka tzdata sistem)",
               r.returncode == 0 and baris[:2] == dikarepake
               and len(saiki) == 2
               and all(sadurunge - 5 <= x <= int(time.time()) + 5 for x in saiki),
               r.stdout + r.stderr)

    # ---- Unicode ---------------------------------------------------------
    kudu(w, "unicode", SIRAH + '''
nulis unicode.cacah_aksara("ꦧꦱꦗꦮ"), dawa("ꦧꦱꦗꦮ"), unicode.cacah_aksara("ꦱꦫꦶ")
nulis unicode.cacah_aksara("😀"), dawa("😀"), unicode.cacah_aksara("👨‍👩‍👧"), unicode.cacah_aksara("🇮🇩")
nulis unicode.cacah_aksara("eTANDHA-GABUNG"), unicode.cacah_aksara("é")
nulis unicode.aksara_ka("a€ꦧ", 1), unicode.aksara_ka("a€", 2), unicode.aksara_ka("a", -1)
nulis unicode.kode_aksara("€", 0), unicode.saka_kode(8364), unicode.saka_kode(55296), unicode.saka_kode(1114112), unicode.saka_kode(-1)
nulis unicode.potong("ꦧꦱꦗꦮ☕", 1, 3), unicode.potong("abc", -5, 99), "[" + unicode.potong("abc", 2, 2) + "]"
nulis unicode.walik("ab€ꦧ"), unicode.walik("")
nulis unicode.gedhe("straße"), unicode.cilik("SARI ꦧ"), unicode.gedhe("sari")
nulis "[" + unicode.resik("  a b \\u00a0 ") + "]"
nulis "[" + unicode.resik_wiwit("  a  ") + "]", "[" + unicode.resik_pungkasan("  a  ") + "]"
nulis unicode.golek("ꦧꦱꦗꦮ", "ꦗ"), unicode.golek("ꦧꦱ", "x"), unicode.golek("abc", ""), unicode.golek("a€b€", "€")
nulis unicode.dhaptar_aksara("a€ꦧ"), dawa(unicode.dhaptar_aksara("a€ꦧ"))
# API bita lawas ora owah: aksara iku bita UTF-8, dawa cacah bita.
nulis aksara("€", 0), aksara("€", 1), dawa("€"), potong_tulisan("abcdef", 1, 4)
nulis ngandhut("ꦧꦱꦗꦮ", "ꦗꦮ"), wiwitan("ꦧꦱ", "ꦧ")
'''.replace("\\u00a0", "\u00a0").replace("TANDHA-GABUNG", "\u0301"), [
        "4 12 3",
        "1 4 5 2",
        "2 1",
        'Some("€") None None',
        'Some(8364) Some("€") None None None',
        "ꦱꦗ abc []",
        "ꦧ€ba",
        "STRASSE sari ꦧ SARI",
        "[a b]",
        "[a  ] [  a]",
        "Some(2) None Some(0) Some(1)",
        '["a", "€", "ꦧ"] 3',
        "226 130 3 bcd",
        "true true",
    ])

    # ---- Gabungan: wangun, dhaptar, peta, umum, saluran ------------------
    kudu(w, "gabungan", SIRAH + r'''
wangun Cathetan:
    wektu: tanggal
    isi: json
wangun Wadhah<T>:
    isi: T
iki c = Cathetan { wektu: kt(tanggal.urai("2026-12-14T08:00:00+07:00")), isi: kj(json.urai("{\"a\":1}")) }
nulis tanggal.dadi_iso(c.wektu), tj(c.isi)
iki dhaptar_j: dhaptar<json> = [json.saka_utuh(1), json.nul()]
nulis dawa(dhaptar_j), json.jinising(dhaptar_j[1])
iki peta_j: peta<tulisan, json> = {"a": json.saka_utuh(2)}
nulis tj(peta_j["a"])
iki bungkus = Wadhah { isi: kj(json.urai("[3]")) }
nulis tj(bungkus.isi), tj(salinan(bungkus.isi))
iki (kirim, tampa) = gawe_saluran<json>()
nulis kirim_saluran(kirim, kj(json.urai("{\"liwt\":\"ulir\"}")))
cocogake tampa_saluran(tampa):
    Ana(v): nulis tj(v)
    OraAna: nulis "ora ana"
iki wektu_dhaptar: dhaptar<tanggal> = [kt(tanggal.urai("2026-12-14")), kt(tanggal.urai("2026-12-15"))]
nulis tanggal.selisih_dina(wektu_dhaptar[1], wektu_dhaptar[0])
iki alias_j: json.json = json.nul()
iki alias_t: tanggal.tanggal = tanggal.saiki_utc()
nulis json.jinising(alias_j), tanggal.geser_dhetik(alias_t)
# &owah json ing perangan wangun, indeks dhaptar, lan parameter.
fungsi isiake(v: &owah json):
    iki x = json.atur(v, "saka_fungsi", json.saka_utuh(1))
    nulis x
nulis json.atur(c.isi, "b", json.saka_utuh(2))
isiake(c.isi)
iki wadah: dhaptar<json> = [json.dhaptar_kosong()]
nulis json.tambah(wadah[0], json.saka_utuh(3)), tj(c.isi), tj(wadah[0])
''', [
        '2026-12-14T08:00:00+07:00 {"a":1}',
        "2 nul",
        "\n2\n",
        "[3] [3]",
        '{"liwt":"ulir"}',
        "\n1\n",
        "nul 0",
        '{"a":1,"b":2,"saka_fungsi":1} [3]',
    ])

    # Jinising json/tanggal nyabrang modul.
    (w / "alat_json.jowo").write_text('''nganggo json
nganggo tanggal
fungsi gawe() -> json:
    mbalekake json.saka_utuh(42)
fungsi wektu() -> asil<tanggal, tulisan>:
    mbalekake tanggal.urai("2026-12-14T08:00:00+07:00")
''')
    kudu(w, "multimodul", '''nganggo "alat_json.jowo" dadi alat
nganggo json
nganggo tanggal
iki v: json = alat.gawe()
nulis json.jinising(v), json.isine_utuh(v)
cocogake alat.wektu():
    Kasil(t): nulis tanggal.dadi_iso(t)
    Kliru(e): nulis e
''', ["utuh Some(42)", "2026-12-14T08:00:00+07:00"])

    # ---- API lawas tetep mlaku -------------------------------------------
    (w / "lawas.json").write_text('[{"jeneng": "Sari", "jam": 3.5, "jam": 2}]')
    kudu(w, "lawas", f'''nganggo dhata
nganggo json
iki j = dhata.waca_json("{w}/lawas.json")
nulis dhata.akeh_baris(j), dhata.kothak(j, 0, "jeneng"), dhata.kothak_pecahan(j, 0, "jam")
nulis dhata.dadi_json(j)
nulis json.jinising(json.nul())
''', [
        # Parser lawas: kunci pindho sing pungkasan menang (2, dudu 3.5).
        "1 Sari 2",
        "Sari",
        "nul",
    ])

    # ---- Penolakan pemeriksa jinising/pinjam sadurunge rustc -------------
    galat_kasus = [
        ("urai utuh", "nganggo json\niki x = json.urai(42)\n", "galat jinising"),
        ("saka_pecahan utuh ketat", "nganggo json\niki x = json.saka_pecahan(1)\n",
         "utuh lan pecahan ora dicampur"),
        ("saka_utuh pecahan", "nganggo json\niki x = json.saka_utuh(1.5)\n",
         "galat jinising"),
        ("atur isi dudu json",
         'nganggo json\niki o = json.objek_kosong()\niki x = json.atur(o, "a", 42)\n',
         "galat jinising"),
        ("anotasi json utuh", "nganggo json\niki x: json = 42\n", "galat jinising"),
        ("anotasi tanggal json",
         "nganggo json\nnganggo tanggal\niki x: tanggal = json.nul()\n",
         "galat jinising"),
        ("tambah_dina tulisan",
         'nganggo tanggal\niki x = tanggal.tambah_dina("x", 1)\n', "galat jinising"),
        ("tambah_dina pecahan",
         "nganggo tanggal\niki x = tanggal.tambah_dina(tanggal.saiki_utc(), 1.5)\n",
         "galat jinising"),
        ("cacah_aksara utuh", "nganggo unicode\niki x = unicode.cacah_aksara(42)\n",
         "galat jinising"),
        ("jinising tanggal",
         "nganggo json\nnganggo tanggal\niki x = json.jinising(tanggal.saiki_utc())\n",
         "galat jinising"),
        ("json padha nganggo ==",
         "nganggo json\nnulis json.nul() == json.nul()\n", "galat"),
        ("fungsi ora ana", "nganggo json\niki x = json.ora_ana_iki()\n",
         "ora duwe fungsi"),
        ("isian kurang", "nganggo tanggal\niki x = tanggal.saka_komponen(2026, 12, 14)\n",
         "butuh 7 isian"),
        ("isi json dipindah",
         'nganggo json\niki a = json.saka_utuh(1)\niki o = json.objek_kosong()\n'
         'iki x = json.atur(o, "a", a)\nnulis json.jinising(a)\n', "dipindah"),
        ("silihan owah tabrakan",
         'nganggo json\niki o = json.objek_kosong()\niki r = &o\n'
         'iki x = json.atur(o, "a", json.nul())\nnulis json.jinising(r)\n',
         "silihan"),
    ]
    for i, (jeneng, sumber, bageyan) in enumerate(galat_kasus):
        asil = kompile(w, f"galat_{i}", sumber)
        weton = asil.stdout + asil.stderr
        priksa(f"ditolak: {jeneng}",
               asil.returncode != 0 and bageyan in weton and "rustc" not in weton,
               weton)

    # ---- Conto absensi/lembur ---------------------------------------------
    env = dict(os.environ, TZ="Asia/Jakarta")
    asil = subprocess.run(
        [str(JOWO), str(OYOD / "uji/fixtures/contoh-lama/json_tanggal_unicode/utama.jowo"),
         "-o", str(w / "contoh")], capture_output=True, text=True)
    priksa("contoh kompile", asil.returncode == 0, asil.stdout + asil.stderr)
    if asil.returncode == 0:
        r = subprocess.run([str(w / "contoh")], capture_output=True,
                           text=True, env=env)
        for bageyan in ["Senen, 14-12-2026 08:00 +07:00",
                        '"id": 9007199254740993',
                        '"lembur_menit": 150', '"bayaran_lembur": 50000',
                        '"gunggung_lembur": 50000',
                        "aksara toko: 11 bita: 21",
                        "aksara ꦱꦫꦶ: 3 SARI ꦧꦱꦗꦮ", "saiki lokal:"]:
            priksa(f"contoh {bageyan!r}", bageyan in r.stdout,
                   r.stdout + r.stderr)

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus"
          + (f"; gagal: {GAGAL}" if GAGAL else ""))
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
