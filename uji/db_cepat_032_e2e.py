#!/usr/bin/env python3
"""E2E dalan cepet database Jowo v0.32.0 (tabel simbol + sel).

Sing dibuktekake:
- Konversi sel teks siji pindai (lay_sqlite_sel_teks) persis
  dalan lawas: ASCII dawa/cendhak, UTF-8 sah (aksara 2/3/4
  bita, kalebu ing buntut sawise wates 8 bita), blob bita
  ora sah dadi lossy (ora ilang, ora dadi kosong), blob
  ngemot NUL, lan NULL tetep "" ing dalan teks lan nul ing
  dalan typed.
- Tabel simbol SQLite siji blok ora ngowahi prilaku:
  checkout/takon/tutup berulang, typed jalur/pegangan,
  lakokake cacah kena, parameter injection tetep data,
  cacah isian salah galat cetha banjur query bener mlaku.
- Bersama SQLite (pid diwaca sepisan saben prentah):
  cache simpen/jupuk/busak lan wates_oleh tetep bener.

Lakokake: python3 uji/db_cepat_032_e2e.py [jalur-jowo]
Kompiler: argumen, $JOWO_BIN, $JOWO, utawa asil/jowo.
Pustaka repo iki diarahake liwat JOWO_PUSTAKA/JOWO_DALAN yen
durung disetel saka njaba.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN",
                   os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo"))
ENV = dict(os.environ)
if "JOWO_PUSTAKA" not in ENV:
    ENV["JOWO_PUSTAKA"] = str(OYOD / "pustaka")
if "JOWO_DALAN" not in ENV:
    ENV["JOWO_DALAN"] = str(OYOD / "pustaka")

lulus = 0
gagal = []


def cek(nama, kondisi, detail=""):
    global lulus
    if kondisi:
        lulus += 1
        print(f"  ok {nama}")
    else:
        gagal.append(nama)
        print(f"  GAGAL {nama} {detail}")


PROGRAM = r'''
nganggo layanan
nganggo data

iki jalur = sakubeng("UJI_DB")
iki jalur_bersama = sakubeng("UJI_DB_BERSAMA")

fungsi priksa(kondisi: bolean, jeneng: tulisan) -> kosong:
    yen ora kondisi:
        nulis "GAGAL " + jeneng

cocogake layanan.bukak_panyimpen(jalur):
    Kasil(db):
        iki kosong: dhaptar<tulisan> = []
        iki _a = layanan.lakokake(db, "CREATE TABLE sel (id INTEGER PRIMARY KEY, nilai BLOB)", kosong)
        # ASCII cendhak, persis 8, dawa ngliwati wates SWAR.
        iki _b = layanan.lakokake(db, "INSERT INTO sel VALUES (1, 'Kopi')", kosong)
        iki _c = layanan.lakokake(db, "INSERT INTO sel VALUES (2, '12345678')", kosong)
        iki _d = layanan.lakokake(db, "INSERT INTO sel VALUES (3, '123456789abcdefg123456789')", kosong)
        # UTF-8 sah: 2 bita (e aksen), 3 bita, 4 bita emoji,
        # lan aksara dhuwur ing buntut sawise 8 bita ASCII.
        iki _e = layanan.lakokake(db, "INSERT INTO sel VALUES (4, 'caf\u00e9')", kosong)
        iki _f = layanan.lakokake(db, "INSERT INTO sel VALUES (5, '\u20ac\u4e2d\u6587')", kosong)
        iki _g = layanan.lakokake(db, "INSERT INTO sel VALUES (6, '12345678\u00e9')", kosong)
        iki _h = layanan.lakokake(db, "INSERT INTO sel VALUES (7, 'kopi \U0001f600 enak')", kosong)
        # Blob bita ora sah, blob ngemot NUL, NULL.
        iki _i = layanan.lakokake(db, "INSERT INTO sel VALUES (8, x'fffe61')", kosong)
        iki _j = layanan.lakokake(db, "INSERT INTO sel VALUES (9, x'610062')", kosong)
        iki _k = layanan.lakokake(db, "INSERT INTO sel VALUES (10, NULL)", kosong)
        iki _l = layanan.lakokake(db, "INSERT INTO sel VALUES (11, x'c328')", kosong)
        cocogake layanan.takon_panyimpen(db, "SELECT nilai FROM sel ORDER BY id", kosong):
            Kasil(baris):
                priksa(dawa(baris) == 11, "sel-cacah")
                priksa(baris[0][0] == "Kopi", "sel-ascii")
                priksa(baris[1][0] == "12345678", "sel-ascii-8")
                priksa(baris[2][0] == "123456789abcdefg123456789", "sel-ascii-dawa")
                priksa(baris[3][0] == "caf\u00e9", "sel-utf8-2")
                priksa(baris[4][0] == "\u20ac\u4e2d\u6587", "sel-utf8-3")
                priksa(baris[5][0] == "12345678\u00e9", "sel-utf8-buntut")
                priksa(baris[6][0] == "kopi \U0001f600 enak", "sel-utf8-4")
                # Lossy: ora kosong lan ora padha bita mentah;
                # 'a' ing buntut tetep ana.
                priksa(dawa(baris[7][0]) > 1, "sel-blob-lossy")
                priksa(dawa(baris[8][0]) == 3, "sel-blob-nul")
                priksa(baris[9][0] == "", "sel-null-teks")
                priksa(dawa(baris[10][0]) > 1, "sel-blob-rusak")
            Kliru(g):
                nulis "GAGAL sel-takon " + g
        # Typed: NULL nul, teks UTF-8 wutuh.
        cocogake layanan.takon_panyimpen_typed_ing(db, "SELECT nilai FROM sel WHERE id IN (4, 10) ORDER BY id", []):
            Kasil(baris2):
                cocogake data.json_isine_tulisan(baris2[0][0]):
                    Ana(teks_typed):
                        priksa(teks_typed == "caf\u00e9", "typed-utf8")
                    OraAna:
                        nulis "GAGAL typed-utf8 kosong"
                priksa(data.json_jinising(baris2[1][0]) == "nul", "typed-null")
            Kliru(g2):
                nulis "GAGAL typed-sel " + g2
        # Injection tetep data, cacah isian salah galat cetha.
        cocogake layanan.lakokake(db, "INSERT INTO sel VALUES (12, ?)", ["x'); DROP TABLE sel; --"]):
            Kasil(kena):
                priksa(kena == 1, "injection-kena")
            Kliru(g3):
                nulis "GAGAL injection " + g3
        cocogake layanan.takon_panyimpen(db, "SELECT nilai FROM sel WHERE id = ?", []):
            Kasil(_baris3):
                nulis "GAGAL cacah-isian-kudu-galat"
            Kliru(_g4):
                priksa(bener, "cacah-isian-galat")
        cocogake layanan.takon_panyimpen(db, "SELECT nilai FROM sel WHERE id = ?", ["12"]):
            Kasil(baris4):
                priksa(baris4[0][0] == "x'); DROP TABLE sel; --", "injection-data")
            Kliru(g5):
                nulis "GAGAL injection-data " + g5
        iki _tutup = layanan.tutup_panyimpen(db)
    Kliru(g0):
        nulis "GAGAL bukak " + g0

# Checkout berulang pola handler + typed jalur.
iki gunggung = 0
kanggo i ing 0 nganti 99:
    cocogake layanan.bukak_panyimpen(jalur):
        Kasil(db2):
            cocogake layanan.takon_panyimpen(db2, "SELECT nilai FROM sel WHERE id = ?", ["3"]):
                Kasil(baris5):
                    gunggung = gunggung + dawa(baris5[0][0])
                Kliru(g6):
                    nulis "GAGAL checkout " + g6
            iki _t2 = layanan.tutup_panyimpen(db2)
        Kliru(g7):
            nulis "GAGAL checkout-bukak " + g7
    cocogake layanan.takon_panyimpen_typed(jalur, "SELECT nilai FROM sel WHERE id = ?", [data.json_saka_utuh(1)]):
        Kasil(baris6):
            cocogake data.json_isine_tulisan(baris6[0][0]):
                Ana(teks6):
                    gunggung = gunggung + dawa(teks6)
                OraAna:
                    nulis "GAGAL typed-jalur kosong"
        Kliru(g8):
            nulis "GAGAL typed-jalur " + g8
priksa(gunggung == 100 * 29, "checkout-berulang")

# Bersama SQLite: cache + wates liwat dalan pid sepisan.
cocogake layanan.bersama_sqlite(jalur_bersama):
    Kasil(_siyap):
        priksa(bener, "bersama-siyap")
    Kliru(g9):
        nulis "GAGAL bersama-siyap " + g9
cocogake layanan.simpen_cache("kunci-uji", "nilai-\u00e9", 3600):
    Kasil(_simpen):
        priksa(bener, "bersama-cache-simpen")
    Kliru(g10):
        nulis "GAGAL bersama-cache-simpen " + g10
cocogake layanan.jupuk_cache("kunci-uji"):
    Ana(nilai):
        priksa(nilai == "nilai-\u00e9", "bersama-cache-jupuk")
    OraAna:
        nulis "GAGAL bersama-cache-jupuk kosong"
cocogake layanan.jupuk_busak_cache("kunci-uji"):
    Ana(nilai2):
        priksa(nilai2 == "nilai-\u00e9", "bersama-cache-jupuk-busak")
    OraAna:
        nulis "GAGAL bersama-cache-jupuk-busak kosong"
cocogake layanan.jupuk_cache("kunci-uji"):
    Ana(_nilai3):
        nulis "GAGAL bersama-cache-kudu-ilang"
    OraAna:
        priksa(bener, "bersama-cache-ilang")
priksa(layanan.wates_oleh("uji-wates", 2, 60), "bersama-wates-1")
priksa(layanan.wates_oleh("uji-wates", 2, 60), "bersama-wates-2")
priksa(ora layanan.wates_oleh("uji-wates", 2, 60), "bersama-wates-3")

nulis "OK db-032"
'''


def main():
    sementara = Path(tempfile.mkdtemp(prefix="db-cepat-032-"))
    sumber = sementara / "uji.jowo"
    sumber.write_text(PROGRAM)
    binari = sementara / "uji-db"
    asil = subprocess.run([str(JOWO), str(sumber), "-o", str(binari)],
                          env=ENV, capture_output=True, text=True, timeout=300)
    cek("kompile", asil.returncode == 0, asil.stderr[-500:])
    if asil.returncode != 0:
        print(f"\n{lulus} lulus, {len(gagal)} gagal")
        return 1
    env = dict(ENV, UJI_DB=str(sementara / "uji.db"),
               UJI_DB_BERSAMA=str(sementara / "bersama.db"))
    r = subprocess.run([str(binari)], env=env, capture_output=True,
                       text=True, timeout=120)
    cek("db-032", r.returncode == 0 and "OK db-032" in r.stdout
        and "GAGAL" not in r.stdout, r.stdout[-600:] + r.stderr[-600:])
    print(f"\n{lulus} lulus, {len(gagal)} gagal")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
