#!/usr/bin/env python3
"""E2E dalan cepet database Jowo v0.31.0 (pool/statement/simbol).

Sing dibuktekake:
- Checkout pool berulang (bukak/takon/tutup) tetep bener, isian
  berparameter tetep aman (injection dadi data, dudu SQL), lan
  statement cache ora nyimpen data pangguna (parameter ganti
  asile ganti, cacah isian salah galat cetha banjur query bener
  sabanjure tetep mlaku).
- SQL dinamis (obyek tulisan anyar saben query, asil gabungan)
  lan SQL literal gantian tetep bener: dalan identitas mung
  dalan cepet, dalan hash tetep dadi dalan bener.
- Typed jalur/pegangan CRUD: utuh/pecahan/tulisan/nul bali
  bertipe, isian json dhaptar ditolak cetha.
- Tandha kotor pool: CREATE TEMP lan PRAGMA query_only liwat
  SQL literal (dalan identitas) tetep ketandha, mula sawise
  tutup/bukak obyek temp ilang lan pragma bali baku.
- Skema owah ing ngisor statement sing di-cache: SELECT *
  literal weruh kolom anyar, tabel dibuwang/digawe maneh
  query literal sing padha bali data anyar.
- Akeh pegangan bebarengan lan akeh berkas database gantian
  (tabel tandha probe/kuburan) tetep bener.
- Berkas database diganti/dibusak saka njaba nalika proses
  mlaku pola bukak/takon/tutup: ketara paling telat ing
  checkout kaping 32 sabanjure (stat pool paling kerep saben
  32 checkout wiwit v0.31.0), banjur data anyar sing diwaca.
- Papat proses bebarengan nulis database WAL sing padha pola
  bukak/insert/tutup kabeh rampung tanpa galat.
- Pragma bukak tetep WAL + synchronous=NORMAL (1): optimasi
  ora ngowahi durabilitas kanthi meneng-meneng.

Lakokake: python3 uji/db_cepat_031_e2e.py [jalur-jowo]
Kompiler: argumen, $JOWO_BIN, $JOWO, utawa asil/jowo.
Pustaka repo iki diarahake liwat JOWO_PUSTAKA/JOWO_DALAN yen
durung disetel saka njaba, supaya pustaka layanan repo iki
sing diuji.
"""
import os
import sqlite3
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

iki sken = sakubeng("UJI_SKENARIO")
iki jalur = sakubeng("UJI_DB")
iki wadhah = sakubeng("UJI_WADHAH")

fungsi priksa(kondisi: bolean, jeneng: tulisan) -> kosong:
    yen ora kondisi:
        nulis "GAGAL " + jeneng

yen sken == "dhasar":
    cocogake layanan.bukak_panyimpen(jalur):
        Kasil(db):
            iki kosong: dhaptar<tulisan> = []
            cocogake layanan.lakokake(db, "CREATE TABLE barang (id INTEGER PRIMARY KEY, jeneng TEXT, nilai TEXT, rega REAL)", kosong):
                Kasil(_k):
                    priksa(bener, "gawe-tabel")
                Kliru(g):
                    nulis "GAGAL gawe-tabel " + g
            cocogake layanan.lakokake(db, "INSERT INTO barang (id, jeneng, nilai, rega) VALUES (?, ?, ?, ?)", ["1", "Kopi", "15000", "1.5"]):
                Kasil(_k2):
                    priksa(bener, "insert-1")
                Kliru(g2):
                    nulis "GAGAL insert-1 " + g2
            # Injection minangka data: kudu disimpen apa anane.
            cocogake layanan.lakokake(db, "INSERT INTO barang (id, jeneng, nilai, rega) VALUES (?, ?, ?, ?)", ["2", "x'); DROP TABLE barang; --", "0", "2.5"]):
                Kasil(_k3):
                    priksa(bener, "insert-injection")
                Kliru(g3):
                    nulis "GAGAL insert-injection " + g3
            cocogake layanan.takon_panyimpen(db, "PRAGMA journal_mode", kosong):
                Kasil(baris_j):
                    priksa(baris_j[0][0] == "wal", "pragma-wal")
                Kliru(g4):
                    nulis "GAGAL pragma-wal " + g4
            cocogake layanan.takon_panyimpen(db, "PRAGMA synchronous", kosong):
                Kasil(baris_s):
                    priksa(baris_s[0][0] == "1", "pragma-synchronous-normal")
                Kliru(g5):
                    nulis "GAGAL pragma-synchronous " + g5
            iki _tutup = layanan.tutup_panyimpen(db)
        Kliru(g0):
            nulis "GAGAL bukak " + g0
    # Checkout berulang pola handler: literal sing padha.
    iki gunggung = 0
    kanggo i ing 0 nganti 199:
        cocogake layanan.bukak_panyimpen(jalur):
            Kasil(db2):
                cocogake layanan.takon_panyimpen(db2, "SELECT jeneng, nilai FROM barang WHERE id = ?", ["1"]):
                    Kasil(baris):
                        gunggung = gunggung + dawa(baris[0][0]) + dawa(baris[0][1])
                    Kliru(g6):
                        nulis "GAGAL checkout " + g6
                iki _t2 = layanan.tutup_panyimpen(db2)
            Kliru(g7):
                nulis "GAGAL checkout-bukak " + g7
    priksa(gunggung == 200 * 9, "checkout-berulang")
    # Parameter ganti: cache statement ora nyimpen data lawas.
    cocogake layanan.bukak_panyimpen(jalur):
        Kasil(db3):
            cocogake layanan.takon_panyimpen(db3, "SELECT jeneng FROM barang WHERE id = ?", ["2"]):
                Kasil(baris2):
                    priksa(baris2[0][0] == "x'); DROP TABLE barang; --", "injection-data")
                Kliru(g8):
                    nulis "GAGAL injection-data " + g8
            cocogake layanan.takon_panyimpen(db3, "SELECT jeneng FROM barang WHERE id = ?", ["1"]):
                Kasil(baris3):
                    priksa(baris3[0][0] == "Kopi", "parameter-ganti")
                Kliru(g9):
                    nulis "GAGAL parameter-ganti " + g9
            # Cacah isian salah: galat cetha, query sabanjure bener.
            cocogake layanan.takon_panyimpen(db3, "SELECT jeneng FROM barang WHERE id = ?", []):
                Kasil(_baris4):
                    nulis "GAGAL cacah-isian-kudu-galat"
                Kliru(_g10):
                    priksa(bener, "cacah-isian-galat")
            cocogake layanan.takon_panyimpen(db3, "SELECT jeneng FROM barang WHERE id = ?", ["1"]):
                Kasil(baris5):
                    priksa(baris5[0][0] == "Kopi", "sawise-cacah-salah")
                Kliru(g11):
                    nulis "GAGAL sawise-cacah-salah " + g11
            # SQL dinamis: obyek anyar saben query.
            kanggo j ing 0 nganti 49:
                iki sql = "SELECT nilai FROM barang WHERE id = " + "?"
                cocogake layanan.takon_panyimpen(db3, sql, ["1"]):
                    Kasil(baris6):
                        priksa(baris6[0][0] == "15000", "sql-dinamis")
                    Kliru(g12):
                        nulis "GAGAL sql-dinamis " + g12
                iki sql2 = "SELECT  nilai  FROM barang WHERE id = ?"
                cocogake layanan.takon_panyimpen(db3, sql2, ["2"]):
                    Kasil(baris7):
                        priksa(baris7[0][0] == "0", "sql-dinamis-2")
                    Kliru(g13):
                        nulis "GAGAL sql-dinamis-2 " + g13
            iki _t3 = layanan.tutup_panyimpen(db3)
        Kliru(g14):
            nulis "GAGAL bukak-3 " + g14
    # Typed jalur + pegangan.
    iki rega_json = data.json_nul()
    cocogake data.json_saka_pecahan(3.25):
        Kasil(x):
            rega_json = x
        Kliru(_gx):
            nulis "GAGAL gawe-json-pecahan"
    cocogake layanan.lakokake_panyimpen_typed(jalur, "INSERT INTO barang (id, jeneng, nilai, rega) VALUES (?, ?, ?, ?)", [data.json_saka_utuh(3), data.json_saka_tulisan("Teh"), data.json_nul(), rega_json]):
        Kasil(kena):
            priksa(kena == 1, "typed-insert")
        Kliru(g15):
            nulis "GAGAL typed-insert " + g15
    kanggo k ing 0 nganti 99:
        cocogake layanan.takon_panyimpen_typed(jalur, "SELECT id, jeneng, nilai, rega FROM barang WHERE id = ?", [data.json_saka_utuh(3)]):
            Kasil(baris8):
                priksa(data.json_jinising(baris8[0][0]) == "utuh", "typed-utuh")
                priksa(data.json_jinising(baris8[0][2]) == "nul", "typed-nul")
                priksa(data.json_jinising(baris8[0][3]) == "pecahan", "typed-pecahan")
            Kliru(g16):
                nulis "GAGAL typed-takon " + g16
    cocogake layanan.takon_panyimpen_typed(jalur, "SELECT id FROM barang WHERE id = ?", [data.json_dhaptar_kosong()]):
        Kasil(_baris9):
            nulis "GAGAL typed-isian-dhaptar-kudu-galat"
        Kliru(_g17):
            priksa(bener, "typed-isian-dhaptar-galat")
    nulis "OK dhasar"

yen sken == "temp_pragma":
    cocogake layanan.bukak_panyimpen(jalur):
        Kasil(db):
            iki kosong: dhaptar<tulisan> = []
            iki _a = layanan.lakokake(db, "CREATE TABLE utama (nilai TEXT)", kosong)
            iki _b = layanan.lakokake(db, "CREATE TEMP TABLE sauntara (nilai TEXT)", kosong)
            iki _c = layanan.lakokake(db, "INSERT INTO sauntara VALUES ('x')", kosong)
            iki _t = layanan.tutup_panyimpen(db)
        Kliru(g):
            nulis "GAGAL temp-bukak " + g
    # Temp kudu ilang sawise parkir/checkout (tandha CREATE).
    cocogake layanan.bukak_panyimpen(jalur):
        Kasil(db2):
            iki kosong2: dhaptar<tulisan> = []
            cocogake layanan.takon_panyimpen(db2, "SELECT nilai FROM sauntara", kosong2):
                Kasil(_baris):
                    nulis "GAGAL temp-isih-ana"
                Kliru(_g2):
                    priksa(bener, "temp-ilang")
            iki _p = layanan.lakokake(db2, "PRAGMA query_only=ON", kosong2)
            iki _t2 = layanan.tutup_panyimpen(db2)
        Kliru(g3):
            nulis "GAGAL temp-bukak-2 " + g3
    # Pragma kudu bali baku sawise checkout (tandha PRAGMA).
    cocogake layanan.bukak_panyimpen(jalur):
        Kasil(db3):
            cocogake layanan.lakokake(db3, "INSERT INTO utama VALUES (?)", ["mlaku"]):
                Kasil(_k):
                    priksa(bener, "pragma-bali-baku")
                Kliru(g4):
                    nulis "GAGAL pragma-bali-baku " + g4
            iki _t3 = layanan.tutup_panyimpen(db3)
        Kliru(g5):
            nulis "GAGAL temp-bukak-3 " + g5
    nulis "OK temp_pragma"

yen sken == "skema":
    cocogake layanan.bukak_panyimpen(jalur):
        Kasil(db):
            iki kosong: dhaptar<tulisan> = []
            iki _a = layanan.lakokake(db, "CREATE TABLE barang (nilai TEXT)", kosong)
            iki _b = layanan.lakokake(db, "INSERT INTO barang VALUES ('lawas')", kosong)
            cocogake layanan.takon_panyimpen(db, "SELECT * FROM barang", kosong):
                Kasil(baris):
                    priksa(dawa(baris[0]) == 1, "skema-awal")
                Kliru(g):
                    nulis "GAGAL skema-awal " + g
            iki sql_owah = "ALTER TABLE barang ADD COLUMN " + "tambahan TEXT"
            iki _c = layanan.lakokake(db, sql_owah, kosong)
            cocogake layanan.takon_panyimpen(db, "SELECT * FROM barang", kosong):
                Kasil(baris2):
                    priksa(dawa(baris2[0]) == 2, "skema-kolom-anyar")
                Kliru(g2):
                    nulis "GAGAL skema-kolom-anyar " + g2
            iki _d = layanan.lakokake(db, "DROP TABLE barang", kosong)
            iki _e = layanan.lakokake(db, "CREATE TABLE barang (nilai TEXT)", kosong)
            iki _f = layanan.lakokake(db, "INSERT INTO barang VALUES ('anyar')", kosong)
            cocogake layanan.takon_panyimpen(db, "SELECT * FROM barang", kosong):
                Kasil(baris3):
                    priksa(baris3[0][0] == "anyar", "skema-gawe-maneh")
                Kliru(g3):
                    nulis "GAGAL skema-gawe-maneh " + g3
            iki _t = layanan.tutup_panyimpen(db)
        Kliru(g4):
            nulis "GAGAL skema-bukak " + g4
    nulis "OK skema"

yen sken == "akeh":
    # Akeh berkas gantian: tabel tandha probe + kuburan.
    kanggo putaran ing 0 nganti 2:
        kanggo i ing 0 nganti 23:
            iki dalan = wadhah + "/db" + dadi_tulisan(i) + ".db"
            cocogake layanan.bukak_panyimpen(dalan):
                Kasil(db):
                    iki kosong: dhaptar<tulisan> = []
                    yen putaran == 0:
                        iki _a = layanan.lakokake(db, "CREATE TABLE t (nilai TEXT)", kosong)
                        cocogake layanan.lakokake(db, "INSERT INTO t VALUES (?)", [dadi_tulisan(i)]):
                            Kasil(_k):
                                priksa(bener, "akeh-insert")
                            Kliru(g):
                                nulis "GAGAL akeh-insert " + g
                    cocogake layanan.takon_panyimpen(db, "SELECT nilai FROM t", kosong):
                        Kasil(baris):
                            priksa(baris[0][0] == dadi_tulisan(i), "akeh-nilai")
                        Kliru(g2):
                            nulis "GAGAL akeh-nilai " + g2
                    iki _t = layanan.tutup_panyimpen(db)
                Kliru(g3):
                    nulis "GAGAL akeh-bukak " + g3
    # Akeh pegangan bebarengan ing database sing padha.
    iki pegangan_kabeh: dhaptar<panyimpen> = []
    kanggo j ing 0 nganti 39:
        cocogake layanan.bukak_panyimpen(jalur):
            Kasil(db2):
                tambah(pegangan_kabeh, db2)
            Kliru(g4):
                nulis "GAGAL akeh-pegangan " + g4
    priksa(dawa(pegangan_kabeh) == 40, "akeh-pegangan-cacah")
    kanggo k ing 0 nganti dawa(pegangan_kabeh) - 1:
        cocogake layanan.takon_panyimpen(pegangan_kabeh[k], "SELECT 1", []):
            Kasil(_baris2):
                priksa(bener, "akeh-pegangan-takon")
            Kliru(g5):
                nulis "GAGAL akeh-pegangan-takon " + g5
    kanggo m ing 0 nganti dawa(pegangan_kabeh) - 1:
        iki _t2 = layanan.tutup_panyimpen(pegangan_kabeh[m])
    nulis "OK akeh"

yen sken == "puter":
    kanggo i ing 0 nganti 299:
        cocogake layanan.bukak_panyimpen(jalur):
            Kasil(db):
                cocogake layanan.takon_panyimpen(db, "SELECT nilai FROM barang WHERE id = ?", ["1"]):
                    Kasil(baris):
                        nulis baris[0][0]
                    Kliru(g):
                        nulis "GALAT " + g
                iki _t = layanan.tutup_panyimpen(db)
            Kliru(g2):
                nulis "GALAT " + g2
        turu(0.01)

yen sken == "proses":
    iki jeneng = sakubeng("UJI_JENENG")
    kanggo i ing 0 nganti 99:
        cocogake layanan.bukak_panyimpen(jalur):
            Kasil(db):
                cocogake layanan.lakokake(db, "INSERT INTO cathet (sapa, nomer) VALUES (?, ?)", [jeneng, dadi_tulisan(i)]):
                    Kasil(_k):
                        priksa(bener, "proses-insert")
                    Kliru(g):
                        nulis "GAGAL proses-insert " + g
                iki _t = layanan.tutup_panyimpen(db)
            Kliru(g2):
                nulis "GAGAL proses-bukak " + g2
    nulis "OK proses"
'''


def gawe_db(dalan, nilai):
    if dalan.exists():
        dalan.unlink()
    for buntut in ("-wal", "-shm"):
        p = Path(str(dalan) + buntut)
        if p.exists():
            p.unlink()
    c = sqlite3.connect(dalan)
    c.execute("CREATE TABLE barang (id INTEGER PRIMARY KEY, nilai TEXT)")
    c.execute("INSERT INTO barang VALUES (1, ?)", (nilai,))
    c.commit()
    c.close()


def mlaku(binari, sken, db, wadhah, tambahan=None):
    env = dict(ENV, UJI_SKENARIO=sken, UJI_DB=str(db), UJI_WADHAH=str(wadhah))
    if tambahan:
        env.update(tambahan)
    return subprocess.run([str(binari)], env=env, capture_output=True,
                          text=True, timeout=120)


def main():
    sementara = Path(tempfile.mkdtemp(prefix="db-cepat-031-"))
    sumber = sementara / "uji.jowo"
    sumber.write_text(PROGRAM)
    binari = sementara / "uji-db"
    asil = subprocess.run([str(JOWO), str(sumber), "-o", str(binari)],
                          env=ENV, capture_output=True, text=True, timeout=300)
    cek("kompile", asil.returncode == 0, asil.stderr[-500:])
    if asil.returncode != 0:
        print(f"\n{lulus} lulus, {len(gagal)} gagal")
        return 1

    for sken in ("dhasar", "temp_pragma", "skema"):
        wadhah = sementara / sken
        wadhah.mkdir()
        r = mlaku(binari, sken, wadhah / "uji.db", wadhah)
        cek(sken, r.returncode == 0 and f"OK {sken}" in r.stdout
            and "GAGAL" not in r.stdout,
            r.stdout[-400:] + r.stderr[-400:])

    wadhah = sementara / "akeh"
    wadhah.mkdir()
    gawe_db(wadhah / "utama.db", "utama")
    r = mlaku(binari, "akeh", wadhah / "utama.db", wadhah)
    cek("akeh", r.returncode == 0 and "OK akeh" in r.stdout
        and "GAGAL" not in r.stdout, r.stdout[-400:] + r.stderr[-400:])

    # Berkas diganti banjur dibusak nalika proses mlaku.
    wadhah = sementara / "ganti"
    wadhah.mkdir()
    db = wadhah / "uji.db"
    gawe_db(db, "lawas")
    env = dict(ENV, UJI_SKENARIO="puter", UJI_DB=str(db),
               UJI_WADHAH=str(wadhah))
    proses = subprocess.Popen([str(binari)], env=env,
                              stdout=subprocess.PIPE, text=True)
    try:
        baris_lawas = 0
        while baris_lawas < 3:
            baris = proses.stdout.readline().strip()
            cek("puter-lawas", baris == "lawas", baris)
            baris_lawas += 1
        anyar = wadhah / "anyar.db"
        gawe_db(anyar, "anyar")
        os.replace(anyar, db)
        for buntut in ("-wal", "-shm"):
            p = Path(str(db) + buntut)
            if p.exists():
                p.unlink()
        ketemu = -1
        for i in range(40):
            baris = proses.stdout.readline().strip()
            if baris == "anyar":
                ketemu = i
                break
        cek("ganti-ketara-32", 0 <= ketemu < 32, f"ketemu={ketemu}")
        # Busak berkas: checkout sabanjure kudu mbukak berkas
        # anyar kosong (tabel ilang -> GALAT), dudu inode lawas.
        db.unlink()
        for buntut in ("-wal", "-shm"):
            p = Path(str(db) + buntut)
            if p.exists():
                p.unlink()
        ketemu = -1
        for i in range(40):
            baris = proses.stdout.readline().strip()
            if baris.startswith("GALAT"):
                ketemu = i
                break
        cek("busak-ketara-32", 0 <= ketemu < 32, f"ketemu={ketemu}")
        cek("busak-berkas-anyar", db.exists())
    finally:
        proses.kill()
        proses.wait()

    # Papat proses nulis WAL sing padha bebarengan.
    wadhah = sementara / "proses"
    wadhah.mkdir()
    db = wadhah / "uji.db"
    c = sqlite3.connect(db)
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("CREATE TABLE cathet (sapa TEXT, nomer TEXT)")
    c.commit()
    c.close()
    kabeh = []
    for i in range(4):
        env = dict(ENV, UJI_SKENARIO="proses", UJI_DB=str(db),
                   UJI_WADHAH=str(wadhah), UJI_JENENG=f"worker{i}")
        kabeh.append(subprocess.Popen([str(binari)], env=env,
                                      stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE, text=True))
    apik = True
    for p in kabeh:
        metu, galat = p.communicate(timeout=180)
        apik = apik and p.returncode == 0 and "OK proses" in metu \
            and "GAGAL" not in metu
        if "GAGAL" in metu:
            print(metu[-400:], galat[-400:])
    cek("proses-bebarengan", apik)
    c = sqlite3.connect(db)
    cacah = c.execute("SELECT count(*) FROM cathet").fetchone()[0]
    c.close()
    cek("proses-cacah", cacah == 400, str(cacah))

    print(f"\n{lulus} lulus, {len(gagal)} gagal")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
