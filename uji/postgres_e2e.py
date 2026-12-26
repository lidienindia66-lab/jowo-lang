#!/usr/bin/env python3
"""E2E PostgreSQL v0.23.0: server sungguhan, dudu tiruan.

Sing dibuktekake: program SQLite lawas mlaku tanpa libpq (ora ana ing
DT_NEEDED lan JOWO_LIBPQ dituduhake menyang dalan sing ora ana), banjur
yen server PostgreSQL lan libpq ana ing mesin, cluster sementara
digawe ing folder dhewe (127.0.0.1 wae, sandi acak sing ora tau
dicetak utawa disimpen), lan program .jowo sungguhan nguji pool
berbatas + wates entuk + sambungan rusak dibuwang, isian $1..$n
anti-injection, NULL tenan kapisah saka tulisan kosong, jeneng
kolom/SQLSTATE, rerembugan rollback lan sing rusak, migrasi urut
idempoten + isi owah/keri ditolak + migrasi gagal ora ninggal separo
skema, tabel cathetan lawas wojo_migrasi diganti jeneng jowo_migrasi
tanpa nglakokake migrasi lawas maneh (lan kalorone ana ditolak),
pool saka akeh ulir, lan galat sambungan (sandi kliru, server
ora ana, DSN rusak, libpq ora ana) tanpa sandi ing pesene. Cluster
dipateni lan dibusak ing pungkasan, kasil utawa gagal.

Server/libpq ora ana = bageyan PostgreSQL DILEWATI karo sebab, dudu
dianggep lulus; bageyan SQLite tetep dilakokake. Binari server digoleki
ing JOWO_UJI_POSTGRES_BIN, /usr/lib/postgresql/*/bin, lan PATH; libpq
ing JOWO_LIBPQ, ldconfig, lan folder pustaka biyasa.

Lakokake: python3 uji/postgres_e2e.py [jalur-jowo]
Butuh: cargo/rustc lan pustaka layanan; kanggo bageyan PostgreSQL,
server PostgreSQL (initdb/pg_ctl) lan libpq5.
"""
import hashlib
import os
import pwd
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))
for _k in ("JOWO_DALAN", "JOWO_PUSTAKA", "WOJO_DALAN", "WOJO_PUSTAKA",
           "JOWO_DATABASE_URL", "WOJO_DATABASE_URL", "DATABASE_URL"):
    ENV.pop(_k, None)
GAGAL, CACAH, RAHASIA = [], 0, []


def resiki(teks):
    teks = str(teks)
    for rahasia in RAHASIA:
        if rahasia:
            teks = teks.replace(rahasia, "***")
    return teks


def cek(jeneng, bener, rinci=""):
    global CACAH
    CACAH += 1
    print(("OK   " if bener else "GAGAL") + f" {jeneng}"
          + ("" if bener else f"  {resiki(rinci)!r}"))
    if not bener:
        GAGAL.append(jeneng)


SQLITE_LAWAS = '''
nganggo layanan

fungsi mlaku() -> asil<utuh, tulisan>:
    iki db = layanan.bukak_panyimpen(":memory:")?
    iki a = layanan.lakokake(db, "CREATE TABLE wong (jeneng TEXT)", [])?
    iki b = layanan.lakokake(db, "INSERT INTO wong (jeneng) VALUES (?)", ["Arin"])?
    iki baris = layanan.takon_panyimpen(db, "SELECT jeneng FROM wong", [])?
    nulis "sqlite=" + baris[0][0] + "," + dadi_tulisan(b)
    mbalekake Kasil(a)

cocogake mlaku():
    Kasil(n): nulis "rampung"
    Kliru(e): nulis "KLIRU " + e
'''

UTAMA = '''
nganggo layanan

fungsi kothak(a: utuh, b: utuh, k: utuh) -> tulisan:
    cocogake layanan.pg_kothak(a, b, k):
        Ana(t): mbalekake t
        OraAna: mbalekake "<NULL>"

fungsi ditolak(a: asil<utuh, tulisan>) -> tulisan:
    cocogake a:
        Kasil(n): mbalekake "ditampa:" + dadi_tulisan(n)
        Kliru(e): mbalekake "ditolak"

fungsi galate(a: asil<utuh, tulisan>) -> tulisan:
    cocogake a:
        Kasil(n): mbalekake "ditampa:" + dadi_tulisan(n)
        Kliru(e): mbalekake e

fungsi etung(s: utuh, sql: &tulisan, isian: &dhaptar<tulisan>) -> asil<tulisan, tulisan>:
    iki a = layanan.pg_takon(s, sql, isian)?
    iki t = kothak(a, 0, 0)
    iki x = layanan.pg_tutup_asil(a)?
    mbalekake Kasil(t)

fungsi mlaku() -> asil<utuh, tulisan>:
    iki pool = layanan.pg_bukak_pool(2, 2000)?
    iki s = layanan.pg_jupuk_sambungan(pool)?
    nulis "versi=" + layanan.pg_versi_server(s)
    iki m1 = layanan.pg_migrasi(s, 1, "gawe_wong", "CREATE TABLE wong (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, jeneng text NOT NULL UNIQUE, umur bigint); CREATE INDEX wong_umur ON wong (umur);")?
    iki m2 = layanan.pg_migrasi(s, 2, "tambah_catetan", "ALTER TABLE wong ADD COLUMN catetan text;")?
    nulis "migrasi=" + dadi_tulisan(m1) + "," + dadi_tulisan(m2)
    iki m1b = layanan.pg_migrasi(s, 1, "gawe_wong", "CREATE TABLE wong (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, jeneng text NOT NULL UNIQUE, umur bigint); CREATE INDEX wong_umur ON wong (umur);")?
    iki m2b = layanan.pg_migrasi(s, 2, "tambah_catetan", "ALTER TABLE wong ADD COLUMN catetan text;")?
    nulis "migrasi_maneh=" + dadi_tulisan(m1b) + "," + dadi_tulisan(m2b)
    nulis "owah=" + ditolak(layanan.pg_migrasi(s, 1, "gawe_wong", "CREATE TABLE wong (id bigint);"))
    iki m4 = layanan.pg_migrasi(s, 4, "papat", "CREATE TABLE papat (id bigint);")?
    nulis "papat=" + dadi_tulisan(m4) + ",keri=" + ditolak(layanan.pg_migrasi(s, 3, "telu", "CREATE TABLE telu (id bigint);"))
    nulis "separo=" + ditolak(layanan.pg_migrasi(s, 5, "separo", "CREATE TABLE separo (id bigint); SELECT * FROM tabel_ora_ana_xyz;"))
    iki separo_ana = etung(s, "SELECT to_regclass('separo')::text", [])?
    nulis "separo_tabel=" + separo_ana
    iki jahat = "'); DROP TABLE wong; --"
    iki i1 = layanan.pg_lakokake(s, "INSERT INTO wong (jeneng, umur, catetan) VALUES ($1, $2, $3)", [jahat, "20", "siji"])?
    iki i2 = layanan.pg_lakokake_nul(s, "INSERT INTO wong (jeneng, umur, catetan) VALUES ($1, $2, $3)", [Ana("Arin"), OraAna, Ana("")])?
    nulis "lebokake=" + dadi_tulisan(i1) + "," + dadi_tulisan(i2)
    iki a = layanan.pg_takon(s, "SELECT jeneng, umur, catetan FROM wong WHERE jeneng = $1", [jahat])?
    nulis "jahat=" + dadi_tulisan(layanan.pg_cacah_baris(a)) + "," + dadi_tulisan(layanan.pg_cacah_kolom(a)) + "," + layanan.pg_jeneng_kolom(a, 0) + "," + layanan.pg_jeneng_kolom(a, 2)
    nulis "jahat_isi=" + kothak(a, 0, 0) + "|" + kothak(a, 0, 1) + "|" + kothak(a, 0, 2)
    iki tutup_a = layanan.pg_tutup_asil(a)?
    iki ora_ketemu = layanan.pg_takon(s, "SELECT jeneng FROM wong WHERE jeneng = $1", ["' OR 1=1 --"])?
    nulis "injection_ora_ketemu=" + dadi_tulisan(layanan.pg_cacah_baris(ora_ketemu))
    iki tutup_ora = layanan.pg_tutup_asil(ora_ketemu)?
    iki arin = layanan.pg_takon(s, "SELECT umur, catetan FROM wong WHERE jeneng = $1", ["Arin"])?
    nulis "arin=" + kothak(arin, 0, 0) + ",[" + kothak(arin, 0, 1) + "]"
    iki tutup_arin = layanan.pg_tutup_asil(arin)?
    iki jinising = layanan.pg_takon(s, "SELECT true, 42::bigint, $1::bigint + 1", ["41"])?
    nulis "jinising=" + kothak(jinising, 0, 0) + "," + kothak(jinising, 0, 1) + "," + kothak(jinising, 0, 2)
    iki tutup_j = layanan.pg_tutup_asil(jinising)?
    nulis "pindho=" + galate(layanan.pg_lakokake(s, "INSERT INTO wong (jeneng) VALUES ($1)", ["Arin"]))
    nulis "loro_prentah=" + ditolak(layanan.pg_takon(s, "SELECT 1; DROP TABLE wong", []))
    iki urip = etung(s, "SELECT count(*) FROM wong", [])?
    nulis "tabel_urip=" + urip
    iki w1 = layanan.pg_wiwit_rerembugan(s)?
    nulis "wiwit_maneh=" + ditolak(layanan.pg_wiwit_rerembugan(s))
    iki ib = layanan.pg_lakokake(s, "INSERT INTO wong (jeneng) VALUES ($1)", ["Batal"])?
    iki batal = layanan.pg_batalake_rerembugan(s)?
    iki sawise_batal = etung(s, "SELECT count(*) FROM wong WHERE jeneng = $1", ["Batal"])?
    nulis "rollback=" + sawise_batal
    iki w2 = layanan.pg_wiwit_rerembugan(s)?
    nulis "ing_rerembugan_galat=" + ditolak(layanan.pg_takon(s, "SELECT * FROM tabel_ora_ana_xyz", []))
    nulis "komit_rusak=" + ditolak(layanan.pg_rampungake_rerembugan(s))
    iki batal2 = layanan.pg_batalake_rerembugan(s)?
    iki w3 = layanan.pg_wiwit_rerembugan(s)?
    iki ik = layanan.pg_lakokake(s, "INSERT INTO wong (jeneng) VALUES ($1)", ["Rampung"])?
    iki komit = layanan.pg_rampungake_rerembugan(s)?
    iki sawise_komit = etung(s, "SELECT count(*) FROM wong WHERE jeneng = $1", ["Rampung"])?
    nulis "komit=" + sawise_komit
    nulis "komit_tanpa_rerembugan=" + ditolak(layanan.pg_rampungake_rerembugan(s))
    iki b = layanan.pg_jupuk_sambungan(pool)?
    iki pid = etung(s, "SELECT pg_backend_pid()", [])?
    iki dipateni = etung(b, "SELECT pg_terminate_backend($1::int)", [pid])?
    nulis "dipateni=" + dipateni
    nulis "sambungan_rusak=" + ditolak(layanan.pg_takon(s, "SELECT 1", []))
    iki dibalekake = layanan.pg_balekake_sambungan(s)?
    iki c = layanan.pg_jupuk_sambungan(pool)?
    iki anyar = etung(c, "SELECT 1", [])?
    nulis "rusak_dibuwang=" + dadi_tulisan(dibalekake) + ",anyar=" + anyar
    iki bali_b = layanan.pg_balekake_sambungan(b)?
    iki bali_c = layanan.pg_balekake_sambungan(c)?
    nulis "bali=" + dadi_tulisan(bali_b) + "," + dadi_tulisan(bali_c)
    iki tutup = layanan.pg_tutup_pool(pool)?
    nulis "tutup_pool=" + dadi_tulisan(tutup) + ",jupuk_sawise_tutup=" + ditolak(layanan.pg_jupuk_sambungan(pool))
    mbalekake Kasil(0)

cocogake mlaku():
    Kasil(n): nulis "rampung"
    Kliru(e): nulis "KLIRU " + e
'''


_CITHAKAN_LAWAS = hashlib.sha256(
    b"gawe_lawas\nCREATE TABLE lawas_wong (id bigint);").hexdigest()
LAWAS_MIGRASI = f'''
nganggo layanan

fungsi kothak(a: utuh, b: utuh, k: utuh) -> tulisan:
    cocogake layanan.pg_kothak(a, b, k):
        Ana(t): mbalekake t
        OraAna: mbalekake "<NULL>"

fungsi ditolak(a: asil<utuh, tulisan>) -> tulisan:
    cocogake a:
        Kasil(n): mbalekake "ditampa:" + dadi_tulisan(n)
        Kliru(e): mbalekake "ditolak"

fungsi etung(s: utuh, sql: &tulisan, isian: &dhaptar<tulisan>) -> asil<tulisan, tulisan>:
    iki a = layanan.pg_takon(s, sql, isian)?
    iki t = kothak(a, 0, 0)
    iki x = layanan.pg_tutup_asil(a)?
    mbalekake Kasil(t)

fungsi mlaku() -> asil<utuh, tulisan>:
    iki pool = layanan.pg_bukak_pool(1, 2000)?
    iki s = layanan.pg_jupuk_sambungan(pool)?
    iki a = layanan.pg_lakokake(s, "DROP SCHEMA IF EXISTS lawas_uji CASCADE", [])?
    iki b = layanan.pg_lakokake(s, "CREATE SCHEMA lawas_uji", [])?
    iki c = layanan.pg_lakokake(s, "SET search_path TO lawas_uji", [])?
    iki d = layanan.pg_lakokake(s, "CREATE TABLE wojo_migrasi (nomer bigint PRIMARY KEY, jeneng text NOT NULL, cithakan text NOT NULL, dilakokake timestamptz NOT NULL DEFAULT now())", [])?
    iki e = layanan.pg_lakokake(s, "INSERT INTO wojo_migrasi (nomer, jeneng, cithakan) VALUES ($1, $2, $3)", ["1", "gawe_lawas", "{_CITHAKAN_LAWAS}"])?
    iki m1 = layanan.pg_migrasi(s, 1, "gawe_lawas", "CREATE TABLE lawas_wong (id bigint);")?
    iki ana_jowo = etung(s, "SELECT to_regclass('jowo_migrasi')::text", [])?
    iki ana_wojo = etung(s, "SELECT to_regclass('wojo_migrasi')::text", [])?
    iki m2 = layanan.pg_migrasi(s, 2, "gawe_lawas_wong", "CREATE TABLE lawas_wong (id bigint);")?
    iki f = layanan.pg_lakokake(s, "CREATE TABLE wojo_migrasi (nomer bigint PRIMARY KEY, jeneng text NOT NULL, cithakan text NOT NULL, dilakokake timestamptz NOT NULL DEFAULT now())", [])?
    nulis "lawas_migrasi=" + dadi_tulisan(m1) + "," + dadi_tulisan(m2) + "," + ana_jowo + "," + ana_wojo + "," + ditolak(layanan.pg_migrasi(s, 3, "telu", "CREATE TABLE telu_lawas (id bigint);"))
    mbalekake Kasil(0)

cocogake mlaku():
    Kasil(n): nulis "rampung"
    Kliru(e): nulis "KLIRU " + e
'''

ULIR = '''
nganggo layanan

wangun Paket:
    pool: utuh
    nomer: utuh

fungsi siji(p: Paket) -> asil<utuh, tulisan>:
    iki s = layanan.pg_jupuk_sambungan(p.pool)?
    iki turu = layanan.pg_takon(s, "SELECT pg_sleep(0.05)", [])?
    iki tutup = layanan.pg_tutup_asil(turu)?
    iki n = layanan.pg_lakokake(s, "INSERT INTO ulir_uji (jeneng) VALUES ($1)", ["ulir" + dadi_tulisan(p.nomer)])?
    iki bali = layanan.pg_balekake_sambungan(s)?
    mbalekake Kasil(n)

fungsi gaweyan(p: Paket) -> utuh:
    cocogake siji(p):
        Kasil(n): mbalekake n
        Kliru(e):
            nulis "KLIRU_ULIR " + e
            mbalekake 0

fungsi mlaku() -> asil<utuh, tulisan>:
    iki pool = layanan.pg_bukak_pool(2, 5000)?
    iki s = layanan.pg_jupuk_sambungan(pool)?
    iki gawe = layanan.pg_lakokake(s, "CREATE TABLE IF NOT EXISTS ulir_uji (jeneng text NOT NULL UNIQUE)", [])?
    iki resiki = layanan.pg_lakokake(s, "DELETE FROM ulir_uji", [])?
    iki bali = layanan.pg_balekake_sambungan(s)?
    iki kabeh: dhaptar<ulir<utuh>> = []
    kanggo i ing 0 nganti 5:
        tambah(kabeh, wiwit_ulir_karo(Paket { pool: pool, nomer: i }, gaweyan))
    iki gunggung = 0
    kanggo i ing 0 nganti 5:
        cocogake gabung_ulir(kabeh[i]):
            Kasil(n): gunggung = gunggung + n
            Kliru(e): nulis "KLIRU_GABUNG " + e
    iki s2 = layanan.pg_jupuk_sambungan(pool)?
    iki a = layanan.pg_takon(s2, "SELECT count(*) FROM ulir_uji", [])?
    cocogake layanan.pg_kothak(a, 0, 0):
        Ana(t): nulis "ulir=" + t + ",gunggung=" + dadi_tulisan(gunggung)
        OraAna: nulis "ulir=<NULL>"
    iki tutup = layanan.pg_tutup_asil(a)?
    iki bali2 = layanan.pg_balekake_sambungan(s2)?
    iki tutup_pool = layanan.pg_tutup_pool(pool)?
    mbalekake Kasil(0)

cocogake mlaku():
    Kasil(n): nulis "rampung"
    Kliru(e): nulis "KLIRU " + e
'''

WATES = '''
nganggo layanan

fungsi mlaku() -> asil<utuh, tulisan>:
    iki pool = layanan.pg_bukak_pool(1, 400)?
    iki s = layanan.pg_jupuk_sambungan(pool)?
    cocogake layanan.pg_jupuk_sambungan(pool):
        Kasil(n): nulis "kebak=ditampa"
        Kliru(e): nulis "kebak=" + e
    iki bali = layanan.pg_balekake_sambungan(s)?
    iki s2 = layanan.pg_jupuk_sambungan(pool)?
    nulis "sawise_dibalekake=bisa"
    iki bali2 = layanan.pg_balekake_sambungan(s2)?
    iki tutup = layanan.pg_tutup_pool(pool)?
    mbalekake Kasil(0)

cocogake mlaku():
    Kasil(n): nulis "rampung"
    Kliru(e): nulis "KLIRU " + e
'''

GALAT = '''
nganggo layanan

cocogake layanan.pg_bukak_pool(1, 100):
    Kasil(n): nulis "ditampa"
    Kliru(e): nulis "GALAT " + e
'''


def kompile(wadhah, jeneng, isi):
    sumber = wadhah / f"{jeneng}.jowo"
    sumber.write_text(isi, encoding="utf-8")
    binari = wadhah / jeneng
    asil = subprocess.run([str(JOWO), str(sumber), "-o", str(binari)],
                          cwd=OYOD, env=ENV, capture_output=True, text=True)
    cek(f"kompile {jeneng}.jowo", asil.returncode == 0 and binari.exists(),
        asil.stdout + asil.stderr)
    return binari if asil.returncode == 0 else None


def lakokake(binari, lingkungan, wates=60):
    wiwit = time.monotonic()
    asil = subprocess.run([str(binari)], env=lingkungan, capture_output=True,
                          text=True, timeout=wates)
    return asil, time.monotonic() - wiwit


def golek_server():
    calon = []
    if os.environ.get("JOWO_UJI_POSTGRES_BIN"):
        calon.append(Path(os.environ["JOWO_UJI_POSTGRES_BIN"]))
    calon += sorted(Path("/usr/lib/postgresql").glob("*/bin"), reverse=True)
    initdb = shutil.which("initdb", path=ENV["PATH"])
    if initdb:
        calon.append(Path(initdb).parent)
    for wadhah in calon:
        if all((wadhah / alat).is_file() for alat in ("initdb", "pg_ctl", "postgres")):
            return wadhah
    return None


def golek_libpq(server):
    if os.environ.get("JOWO_LIBPQ"):
        dalan = Path(os.environ["JOWO_LIBPQ"])
        return dalan if dalan.is_file() else None
    calon = [Path(d) / "libpq.so.5" for d in (
        "/usr/lib/x86_64-linux-gnu", "/usr/lib/aarch64-linux-gnu",
        "/usr/lib64", "/usr/lib", "/lib/x86_64-linux-gnu",
        "/lib/aarch64-linux-gnu")]
    if server is not None:
        # Layout .deb sing diekstrak: .../usr/lib/postgresql/16/bin
        # lan .../usr/lib/<triple>/libpq.so.5.
        for oyod in server.parents:
            calon += list(oyod.glob("lib/*/libpq.so.5"))
            calon.append(oyod / "libpq.so.5")
    for dalan in calon:
        if dalan.is_file():
            return dalan
    try:
        weton = subprocess.run(["ldconfig", "-p"], capture_output=True,
                               text=True).stdout
        for baris in weton.splitlines():
            if baris.strip().startswith("libpq.so.5") and "=>" in baris:
                return Path(baris.rsplit("=>", 1)[1].strip())
    except OSError:
        pass
    return None


def main():
    # Binari utama adalah binari Jowo hasil bootstrap; suite tidak
    # membangun kompiler sendiri dan tidak memakai Cargo/rustc.
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, "
              "atau letakkan hasil bootstrap di asil/jowo)")
        return 1
    sementara = Path(tempfile.mkdtemp(prefix="postgres-e2e-"))
    cluster = None
    try:
        # --- Program lawas tanpa libpq: tansah diuji -----------------
        sqlite = kompile(sementara, "sqlite_lawas", SQLITE_LAWAS)
        if sqlite is None:
            return 1
        readelf = shutil.which("readelf")
        if readelf:
            butuh = subprocess.run([readelf, "-d", str(sqlite)],
                                   capture_output=True, text=True).stdout
            cek("libpq ora ing DT_NEEDED program layanan",
                "libpq" not in "\n".join(
                    b for b in butuh.splitlines() if "NEEDED" in b), butuh)
        else:
            print("LEWATI pamriksan DT_NEEDED: readelf ora ana")
        lingkungan = dict(ENV, JOWO_LIBPQ="/ora-ana/libpq.so.5")
        asil, _ = lakokake(sqlite, lingkungan)
        cek("SQLite lawas mlaku tanpa libpq",
            asil.returncode == 0 and "sqlite=Arin,1" in asil.stdout
            and "rampung" in asil.stdout, asil.stdout + asil.stderr)

        server = golek_server()
        libpq = golek_libpq(server)
        if server is None or libpq is None:
            sebab = []
            if server is None:
                sebab.append("server PostgreSQL (initdb/pg_ctl) ora ana")
            if libpq is None:
                sebab.append("libpq.so.5 ora ana")
            print(f"LEWATI PostgreSQL sungguhan: {'; '.join(sebab)} "
                  "(pasangen postgresql lan libpq5 kanggo nglakokake)")
            print(f"\npostgres_e2e: {CACAH - len(GAGAL)}/{CACAH} lulus, "
                  "bageyan PostgreSQL dilewati")
            return 1 if GAGAL else 0
        print(f"     server {server}, libpq {libpq}")

        utama = kompile(sementara, "utama", UTAMA)
        lawas_migrasi = kompile(sementara, "lawas_migrasi", LAWAS_MIGRASI)
        ulir = kompile(sementara, "ulir", ULIR)
        wates = kompile(sementara, "wates", WATES)
        galat = kompile(sementara, "galat", GALAT)
        if None in (utama, lawas_migrasi, ulir, wates, galat):
            return 1

        # --- Cluster sementara, 127.0.0.1 wae -----------------------
        sandi = secrets.token_urlsafe(24)
        RAHASIA.append(sandi)
        oyod_cluster = sementara / "cluster"
        data, soket = oyod_cluster / "data", oyod_cluster / "soket"
        soket.mkdir(parents=True)
        berkas_sandi = oyod_cluster / "sandi"
        berkas_sandi.write_text(sandi + "\n", encoding="utf-8")
        berkas_sandi.chmod(0o600)
        pangguna = None
        if os.geteuid() == 0:
            # initdb/postgres nolak mlaku minangka root.
            for jeneng in ("postgres", "nobody"):
                try:
                    pangguna = pwd.getpwnam(jeneng)
                    break
                except KeyError:
                    continue
            if pangguna is None:
                print("LEWATI PostgreSQL sungguhan: root tanpa pangguna postgres/nobody")
                return 1 if GAGAL else 0
            for dalan in (sementara, oyod_cluster, soket, berkas_sandi):
                os.chown(dalan, pangguna.pw_uid, pangguna.pw_gid)
        karo_lib = dict(ENV, JOWO_LIBPQ=str(libpq), LC_ALL="C.UTF-8",
                        LD_LIBRARY_PATH=str(libpq.parent)
                        + (":" + ENV["LD_LIBRARY_PATH"] if ENV.get("LD_LIBRARY_PATH") else ""))
        opsi_pangguna = ({"user": pangguna.pw_uid, "group": pangguna.pw_gid,
                          "extra_groups": []} if pangguna else {})
        asil = subprocess.run(
            [str(server / "initdb"), "-D", str(data), "-U", "jowo_uji",
             "-E", "UTF8", "--auth=scram-sha-256",
             f"--pwfile={berkas_sandi}"],
            env=karo_lib, capture_output=True, text=True, timeout=120,
            **opsi_pangguna)
        berkas_sandi.unlink(missing_ok=True)
        cek("initdb cluster sementara", asil.returncode == 0,
            asil.stdout[-2000:] + asil.stderr[-2000:])
        if asil.returncode != 0:
            return 1
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        asil = subprocess.run(
            [str(server / "pg_ctl"), "-D", str(data), "-l",
             str(oyod_cluster / "server.log"), "-w", "-t", "30",
             "-o", f"-p {port} -h 127.0.0.1 -k {soket}", "start"],
            env=karo_lib, capture_output=True, text=True, timeout=60,
            **opsi_pangguna)
        cek("server PostgreSQL sementara urip ing 127.0.0.1",
            asil.returncode == 0, asil.stdout + asil.stderr)
        if asil.returncode != 0:
            return 1
        cluster = (server, data, karo_lib, opsi_pangguna)
        dsn = (f"postgresql://jowo_uji:{sandi}@127.0.0.1:{port}/postgres"
               "?connect_timeout=5")
        RAHASIA.append(dsn)

        # --- Program utama ------------------------------------------
        asil, _ = lakokake(utama, dict(karo_lib, JOWO_DATABASE_URL=dsn))
        weton = asil.stdout
        print("     " + resiki("\n     ".join(weton.strip().splitlines())))
        cek("program utama rampung tanpa KLIRU",
            asil.returncode == 0 and "rampung" in weton and "KLIRU" not in weton,
            weton + asil.stderr)
        versi = re.search(r"^versi=(\d+)\.(\d+)", weton, re.M)
        cek("versi server sungguhan", bool(versi), weton)
        for jeneng, tandha in (
                ("migrasi 1+2 mlaku (akeh prentah ing siji migrasi)", "migrasi=1,1"),
                ("migrasi kaping pindho idempoten", "migrasi_maneh=0,0"),
                ("migrasi isi owah ditolak", "owah=ditolak"),
                ("migrasi keri ditolak", "papat=1,keri=ditolak"),
                ("migrasi gagal ditolak", "separo=ditolak"),
                ("migrasi gagal ora ninggal tabel", "separo_tabel=<NULL>"),
                ("lebokake berparameter + NULL", "lebokake=1,1"),
                ("baris/kolom/jeneng kolom", "jahat=1,3,jeneng,catetan"),
                ("injection mung dadi teks", "jahat_isi='); DROP TABLE wong; --|20|siji"),
                ("OR 1=1 ora ketemu apa-apa", "injection_ora_ketemu=0"),
                ("NULL kapisah saka tulisan kosong", "arin=<NULL>,[]"),
                ("jinising teks server + isian bigint", "jinising=t,42,42"),
                ("loro prentah ing takon ditolak", "loro_prentah=ditolak"),
                ("tabel tetep urip", "tabel_urip=2"),
                ("BEGIN pindho ditolak", "wiwit_maneh=ditolak"),
                ("rollback mbusak lebokake", "rollback=0"),
                ("galat ing rerembugan", "ing_rerembugan_galat=ditolak"),
                ("COMMIT rerembugan rusak ditolak", "komit_rusak=ditolak"),
                ("komit mlaku", "komit=1"),
                ("COMMIT tanpa rerembugan ditolak", "komit_tanpa_rerembugan=ditolak"),
                ("backend dipateni server", "dipateni=t"),
                ("sambungan rusak galat cetha", "sambungan_rusak=ditolak"),
                ("sambungan rusak dibuwang, anyar mlaku", "rusak_dibuwang=0,anyar=1"),
                ("sambungan sehat bali menyang pool", "bali=1,1"),
                ("pool tutup lan nolak jupuk maneh", "tutup_pool=1,jupuk_sawise_tutup=ditolak")):
            cek(jeneng, tandha in weton, weton)
        cek("SQLSTATE kunci pindho ing galat",
            "pindho=PostgreSQL [23505]:" in weton, weton)
        cek("sandi/DSN ora ing weton utama",
            sandi not in weton + asil.stderr and dsn not in weton + asil.stderr)

        # --- Tabel migrasi lawas + env lawas -------------------------
        # WOJO_DATABASE_URL mung fallback kompatibilitas; jeneng baku
        # JOWO_DATABASE_URL wis dienggo program utama ing ndhuwur.
        asil, _ = lakokake(lawas_migrasi, dict(karo_lib, WOJO_DATABASE_URL=dsn))
        cek("wojo_migrasi diganti jowo_migrasi, migrasi lawas ora mlaku maneh",
            asil.returncode == 0
            and "lawas_migrasi=0,1,jowo_migrasi,<NULL>,ditolak" in asil.stdout
            and "KLIRU" not in asil.stdout,
            asil.stdout + asil.stderr)
        cek("sandi/DSN ora ing weton migrasi lawas",
            sandi not in asil.stdout + asil.stderr
            and dsn not in asil.stdout + asil.stderr)

        # --- Pool bebarengan lan wates entuk ------------------------
        asil, _ = lakokake(ulir, dict(karo_lib, JOWO_DATABASE_URL=dsn))
        cek("enem ulir liwat pool loro sambungan",
            asil.returncode == 0 and "ulir=6,gunggung=6" in asil.stdout
            and "KLIRU" not in asil.stdout, asil.stdout + asil.stderr)
        # DATABASE_URL wae ing kene: cadangan jeneng sakubeng dibuktekake.
        asil, suwe = lakokake(wates, dict(karo_lib, DATABASE_URL=dsn))
        cek("pool kebak ditolak sawise wates entuk",
            asil.returncode == 0 and "kebak=pool PostgreSQL kebak" in asil.stdout
            and "400 ms" in asil.stdout and "sawise_dibalekake=bisa" in asil.stdout,
            asil.stdout + asil.stderr)
        cek("wates entuk tenan ngenteni (ora langsung, ora nggantung)",
            0.35 <= suwe < 10, f"{suwe:.2f} detik")

        # --- Galat tanpa rahasia ------------------------------------
        asil, _ = lakokake(galat, karo_lib)
        cek("tanpa sakubeng galat cetha",
            "JOWO_DATABASE_URL" in asil.stdout and "ditampa" not in asil.stdout,
            asil.stdout + asil.stderr)
        sandi_kliru = secrets.token_urlsafe(24)
        RAHASIA.append(sandi_kliru)
        kasus = (
            ("sandi kliru", dict(karo_lib, JOWO_DATABASE_URL=
             f"postgresql://jowo_uji:{sandi_kliru}@127.0.0.1:{port}/postgres?connect_timeout=5")),
            ("server ora ana", dict(karo_lib, JOWO_DATABASE_URL=
             f"postgresql://jowo_uji:{sandi_kliru}@127.0.0.1:1/postgres?connect_timeout=2")),
            ("DSN rusak", dict(karo_lib, JOWO_DATABASE_URL=
             f"postgresql://jowo_uji:{sandi_kliru}@127.0.0.1:{port}/postgres?sslmode=ora_ana_xyz")),
            ("tembung kunci rusak", dict(karo_lib, JOWO_DATABASE_URL=
             f"host=127.0.0.1 port=ora_angka password={sandi_kliru} dbname=postgres")),
            ("libpq ora ana", dict(karo_lib, JOWO_DATABASE_URL=dsn,
                                   JOWO_LIBPQ="/ora-ana/libpq.so.5")),
        )
        for jeneng, lingkungan in kasus:
            asil, _ = lakokake(galat, lingkungan)
            kabeh_weton = asil.stdout + asil.stderr
            cek(f"galat {jeneng} cetha tanpa sandi/DSN",
                "GALAT " in asil.stdout and "ditampa" not in asil.stdout
                and sandi_kliru not in kabeh_weton and sandi not in kabeh_weton
                and "postgresql://" not in kabeh_weton, kabeh_weton)
        cek("galat libpq nyebut paket runtime", "libpq5" in asil.stdout,
            asil.stdout + asil.stderr)

        print(f"\npostgres_e2e: {CACAH - len(GAGAL)}/{CACAH} lulus"
              + (f", gagal: {', '.join(GAGAL)}" if GAGAL else ""))
        return 1 if GAGAL else 0
    finally:
        if cluster is not None:
            server, data, karo_lib, opsi_pangguna = cluster
            subprocess.run([str(server / "pg_ctl"), "-D", str(data), "-w",
                            "-t", "30", "-m", "immediate", "stop"],
                           env=karo_lib, capture_output=True, text=True,
                           timeout=60, **opsi_pangguna)
        shutil.rmtree(sementara, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
