#!/usr/bin/env python3
"""E2E framework Laras Jowo v0.24.0: program .jowo sungguhan.

Sing dibuktekake: rute deklaratif web/API + grup + jeneng rute +
dalan_kanggo + 404/405, gerbang otorisasi/CSRF/wates, ikatan
model 404, sumber CRUD + kaca + urut + karo, validasi 422 JSON
lan bali formulir mawa galat/isian lawas, model/ORM SQLite lan
PostgreSQL (relasi duweke/duwe_akeh/duwe_siji, eager anti-N+1
diitung query, pambangun takon, rerembugan, soft delete),
migrasi/seed saka binari aplikasi, auth Argon2/sesi/rotasi/
cabut/reset/MFA TOTP/lockout/peran, antrean job tundha/retry/
backoff/rante/kelompok/gagal katon, jadwal, alur checkpoint
tahan restart proses, cache, panyimpen aman, unggahan magic,
surat cathetan + HTTP, kedadeyan, siaran WebSocket, klien HTTP,
cithakan rangka/bageyan/komponen/csrf anti-XSS, Inertia-ala
JSON/cangkang/409, berkas ajeg ETag, CORS preflight, metrik/
sehat/siyap, pembantu uji, lan benchmark handler loopback.

Lakokake: python3 uji/laras_e2e.py [jalur-jowo]
JOWO_DALAN diarahake menyang pustaka repo supaya modul laras
ketemu sanajan durung kadhaptar ing kompiler.
"""
import base64
import hashlib
import hmac
import http.client
import json
import os
import pwd
import re
import secrets
import shutil
import socket
import sqlite3
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
    os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
ENV = dict(os.environ)
for _k in ("JOWO_DATABASE_URL", "DATABASE_URL", "LARAS_PORT", "LARAS_DB",
           "LARAS_DB_JINIS", "LARAS_KAHANAN", "LARAS_WORKER"):
    ENV.pop(_k, None)
ENV["JOWO_DALAN"] = str(OYOD / "pustaka")
GAGAL, CACAH = [], 0


def cek(jeneng, bener, rinci=""):
    global CACAH
    CACAH += 1
    if bener:
        print(f"  ok {jeneng}")
    else:
        GAGAL.append(jeneng)
        print(f"  GAGAL {jeneng}: {str(rinci)[:400]}")


def kompile(sumber, metu, wadah):
    dalan = wadah / (metu + ".jowo")
    dalan.write_text(sumber)
    asil = subprocess.run(
        [str(JOWO), str(dalan), "-o", str(wadah / metu), "--backend=asli"],
        capture_output=True, text=True, env=ENV, timeout=600, cwd=wadah)
    if asil.returncode != 0:
        raise RuntimeError(f"kompile {metu} gagal:\n{asil.stdout}\n{asil.stderr}")
    return wadah / metu


def lakokake(binari, argumen, wadah, env_tambahan=None, timeout=120):
    env = dict(ENV)
    if env_tambahan:
        env.update(env_tambahan)
    return subprocess.run([str(binari)] + argumen, capture_output=True,
                          text=True, env=env, timeout=timeout, cwd=wadah)


def port_bebas():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Klien:
    """Klien HTTP prasaja mawa kuki lan CSRF kanggo uji server."""

    def __init__(self, port):
        self.port = port
        self.kuki = {}
        self.csrf = ""
        self.csrf_tamu = ""

    def njaluk(self, cara, dalan, isi=None, sirah=None, json_isi=True):
        awak = b""
        sirah_kabeh = {}
        if isi is not None:
            if json_isi and isinstance(isi, (dict, list)):
                awak = json.dumps(isi).encode()
                sirah_kabeh["Content-Type"] = "application/json"
            elif isinstance(isi, dict):
                awak = urllib.parse.urlencode(isi).encode()
                sirah_kabeh["Content-Type"] = "application/x-www-form-urlencoded"
            else:
                awak = isi if isinstance(isi, bytes) else str(isi).encode()
        if self.kuki:
            sirah_kabeh["Cookie"] = "; ".join(
                f"{k}={v}" for k, v in self.kuki.items())
        if cara not in ("GET", "HEAD") and (self.csrf or self.csrf_tamu):
            sirah_kabeh["X-Tandha-CSRF"] = self.csrf or self.csrf_tamu
        sirah_kabeh.update(sirah or {})
        sambungan = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
        sambungan.request(cara, dalan, body=awak, headers=sirah_kabeh)
        wangsulan = sambungan.getresponse()
        data = wangsulan.read()
        sirah_wangsulan = {k.lower(): v for k, v in wangsulan.getheaders()}
        sambungan.close()
        for jeneng, nilai in wangsulan.getheaders():
            if jeneng.lower() == "set-cookie":
                pasangan = nilai.split(";")[0]
                if "=" in pasangan:
                    k, v = pasangan.split("=", 1)
                    if v:
                        self.kuki[k.strip()] = v.strip()
                    else:
                        self.kuki.pop(k.strip(), None)
        return wangsulan.status, sirah_wangsulan, data.decode("utf-8", "replace")

    def jupuk_csrf(self):
        kode, _, awak = self.njaluk("GET", "/laras/csrf")
        if kode == 200:
            self.csrf = json.loads(awak)["tandha_csrf"]
        return self.csrf

    def jupuk_csrf_tamu(self):
        # Kaca mlebu ngetokake titipan laras_csrf_tamu
        # (CSRF tamu double-submit v0.25.0).
        kode, _, awak = self.njaluk("GET", "/laras/mlebu")
        self.csrf_tamu = self.kuki.get("laras_csrf_tamu", "")
        return self.csrf_tamu


def ngenteni_server(port, proses, timeout=30):
    pungkasan = time.time() + timeout
    while time.time() < pungkasan:
        if proses.poll() is not None:
            metu, galat = proses.communicate()
            raise RuntimeError(f"server mati dhisik:\n{metu}\n{galat}")
        try:
            klien = Klien(port)
            kode, _, _ = klien.njaluk("GET", "/laras/sehat")
            if kode == 200:
                return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError("server ora siyap ing wektu")


UNIT = r'''
nganggo laras
nganggo web
nganggo data

iki konfig_unit = laras.konfig_saka_berkas("ora-ana.konfig")

fungsi mesthekake(kondisi: bolean, jeneng: tulisan):
    yen kondisi:
        nulis("ok " + jeneng)
    liyane:
        nulis("GAGAL " + jeneng)

fungsi pangolah_kerja(jeneng: tulisan, isi: tulisan) -> bolean:
    yen jeneng == "sapa-job":
        iki _simpen = laras.cache_simpen("job-sapa", isi, 60)
        mbalekake bener
    yen jeneng == "gagal-terus":
        mbalekake salah
    yen jeneng == "rante-siji" utawa jeneng == "rante-loro":
        cocogake laras.cache_jupuk("rante"):
            Ana(nilai):
                iki _simpen2 = laras.cache_simpen("rante", nilai + jeneng + ";", 60)
            OraAna:
                iki _simpen3 = laras.cache_simpen("rante", jeneng + ";", 60)
        mbalekake bener
    yen jeneng == "jadwal-job":
        iki _simpen4 = laras.cache_simpen("jadwal-mlaku", "iya", 60)
        mbalekake bener
    mbalekake salah

fungsi pangolah_kedadeyan(jeneng: tulisan, isi: tulisan) -> bolean:
    yen jeneng == "barang-digawe":
        iki _simpen = laras.cache_simpen("kedadeyan", isi, 60)
        mbalekake bener
    mbalekake salah

fungsi pangolah_seed(jeneng: tulisan) -> bolean:
    mbalekake jeneng == "dhasar"

fungsi pangolah_alur(jeneng: tulisan, langkah: tulisan, data_alur: tulisan) -> tulisan:
    yen langkah == "wiwit":
        mbalekake "langkah:tengah:" + data_alur
    yen langkah == "tengah":
        mbalekake "turu:1:cek"
    yen langkah == "cek":
        mbalekake "rampung"
    mbalekake "gagal:langkah ora dikenal"

fungsi wates_penanagn(klien: sambungan, p: panjaluk):
    yen ora laras.panjaluk_miwiti(klien, p):
        mbalekake
    laras.wangsul_teks(klien, 200, "oleh")

konfig_unit.cacah_takon = bener
konfig_unit.pangolah_kerja = pangolah_kerja
konfig_unit.pangolah_kedadeyan = pangolah_kedadeyan
konfig_unit.pangolah_seed = pangolah_seed
konfig_unit.pangolah_alur = pangolah_alur
yen dawa(sakubeng("LARAS_SURAT_URL_UJI")) > 0:
    konfig_unit.surat_cara = "http"
    konfig_unit.surat_url = sakubeng("LARAS_SURAT_URL_UJI")

fungsi unit(konfig: &laras.Konfig):
    iki _migrasi = laras.migrasi_lakokake()
    cocogake _migrasi:
        Kasil(cacah):
            mesthekake(cacah >= 0, "unit migrasi mlaku")
        Kliru(galat):
            mesthekake(salah, "unit migrasi mlaku: " + galat)
    # Model gawe/golek/owahi + jinising
    iki data_departemen = data.json_objek_kosong()
    iki _a = data.json_atur(&owah data_departemen, "jeneng", data.json_saka_tulisan("Teknik"))
    cocogake laras.model_gawe("departemen", data_departemen):
        Kasil(baris):
            mesthekake(laras.nilai_utuh(baris, "id") > 0, "model gawe id anyar")
            mesthekake(laras.nilai_teks(baris, "jeneng") == "Teknik", "model gawe jeneng")
        Kliru(galat2):
            mesthekake(salah, "model gawe: " + galat2)
    kanggo i ing 1 nganti 5:
        iki data_karyawan = data.json_objek_kosong()
        iki _b = data.json_atur(&owah data_karyawan, "jeneng", data.json_saka_tulisan("Karyawan " + i))
        iki _c = data.json_atur(&owah data_karyawan, "email", data.json_saka_tulisan("k" + i + "@contoh.id"))
        iki _d = data.json_atur(&owah data_karyawan, "departemen_id", data.json_saka_utuh(1))
        iki _e = data.json_atur(&owah data_karyawan, "gaji", data.json_saka_utuh(i * 1000))
        iki _gawe = laras.model_gawe("karyawan", data_karyawan)
    iki q_kabeh = laras.takon("karyawan")
    cocogake laras.takon_cacah(q_kabeh):
        Kasil(cacah2):
            mesthekake(cacah2 == 5, "model kabeh cacah 5")
        Kliru(galat3):
            mesthekake(salah, "takon cacah: " + galat3)
    # Eager anti-N+1: siji query utama + siji relasi
    laras.cacah_takon_resiki()
    iki q_eager = laras.takon("karyawan")
    laras.takon_karo(&owah q_eager, "departemen")
    cocogake laras.takon_lakokake(q_eager):
        Kasil(asil_eager):
            mesthekake(data.json_cacah(asil_eager) == 5, "eager cacah baris")
            mesthekake(laras.cacah_takon() == 2, "eager anti-N+1 query=2")
            cocogake data.json_jupuk_indeks(asil_eager, 0):
                Ana(baris_eager):
                    cocogake data.json_jupuk(baris_eager, "departemen"):
                        Ana(departemen):
                            mesthekake(laras.nilai_teks(departemen, "jeneng") == "Teknik", "eager relasi duweke")
                        OraAna:
                            mesthekake(salah, "eager relasi ana")
                OraAna:
                    mesthekake(salah, "eager baris kapisan")
        Kliru(galat4):
            mesthekake(salah, "eager: " + galat4)
    # Relasi duwe_akeh eager
    iki q_departemen = laras.takon("departemen")
    laras.takon_karo(&owah q_departemen, "karyawan")
    cocogake laras.takon_lakokake(q_departemen):
        Kasil(asil_departemen):
            cocogake data.json_jupuk_indeks(asil_departemen, 0):
                Ana(baris_departemen):
                    cocogake data.json_jupuk(baris_departemen, "karyawan"):
                        Ana(anak):
                            mesthekake(data.json_cacah(anak) == 5, "relasi duwe_akeh isi 5")
                        OraAna:
                            mesthekake(salah, "relasi duwe_akeh ana")
                OraAna:
                    mesthekake(salah, "departemen kapisan")
        Kliru(galat5):
            mesthekake(salah, "duwe_akeh: " + galat5)
    # Pambangun takon: ngendi/urut/wates/kaca/ing/kaya
    iki q_saring = laras.takon("karyawan")
    iki _ngendi = laras.takon_ngendi(&owah q_saring, "gaji", ">=", data.json_saka_utuh(3000))
    iki _urut = laras.takon_urut(&owah q_saring, "gaji", "mudhun")
    laras.takon_wates(&owah q_saring, 2, 0)
    cocogake laras.takon_lakokake(q_saring):
        Kasil(asil_saring):
            mesthekake(data.json_cacah(asil_saring) == 2, "takon ngendi+wates")
            cocogake data.json_jupuk_indeks(asil_saring, 0):
                Ana(baris_saring):
                    mesthekake(laras.nilai_pecahan(baris_saring, "gaji") == 5000.0, "takon urut mudhun")
                OraAna:
                    mesthekake(salah, "takon saring baris")
        Kliru(galat6):
            mesthekake(salah, "takon saring: " + galat6)
    iki q_kaca = laras.takon("karyawan")
    cocogake laras.takon_kaca(q_kaca, 2, 2):
        Kasil(kaca):
            mesthekake(laras.nilai_utuh(kaca, "gunggung") == 5, "takon kaca gunggung")
            mesthekake(laras.nilai_utuh(kaca, "kaca_pungkasan") == 3, "takon kaca pungkasan")
        Kliru(galat7):
            mesthekake(salah, "takon kaca: " + galat7)
    iki q_ing = laras.takon("karyawan")
    iki dhaptar_id = data.json_dhaptar_kosong()
    iki _t1 = data.json_tambah(&owah dhaptar_id, data.json_saka_utuh(1))
    iki _t2 = data.json_tambah(&owah dhaptar_id, data.json_saka_utuh(3))
    iki _ngendi_ing = laras.takon_ngendi(&owah q_ing, "id", "ing", dhaptar_id)
    cocogake laras.takon_cacah(q_ing):
        Kasil(cacah_ing):
            mesthekake(cacah_ing == 2, "takon operator ing")
        Kliru(galat8):
            mesthekake(salah, "takon ing: " + galat8)
    # Mass assignment ditolak, jinising kliru ditolak
    iki data_ala = data.json_objek_kosong()
    iki _f = data.json_atur(&owah data_ala, "id", data.json_saka_utuh(99))
    iki _g = data.json_atur(&owah data_ala, "jeneng", data.json_saka_tulisan("Ala"))
    cocogake laras.model_gawe("karyawan", data_ala):
        Kasil(baris_ala):
            mesthekake(salah, "mass assignment id ditolak")
        Kliru(galat9):
            mesthekake(bener, "mass assignment id ditolak")
    # Owahi + busak alus + balekake + busak tenanan
    iki owahan = data.json_objek_kosong()
    iki _h = data.json_atur(&owah owahan, "jeneng", data.json_saka_tulisan("Karyawan Siji Anyar"))
    cocogake laras.model_owahi("karyawan", 1, owahan):
        Kasil(baris_owahi):
            mesthekake(laras.nilai_teks(baris_owahi, "jeneng") == "Karyawan Siji Anyar", "model owahi")
        Kliru(galat10):
            mesthekake(salah, "model owahi: " + galat10)
    iki _busak = laras.model_busak("karyawan", 5)
    cocogake laras.model_golek("karyawan", 5):
        Kasil(baris_busak):
            cocogake baris_busak:
                Ana(isi_busak):
                    mesthekake(salah, "soft delete ora katon")
                OraAna:
                    mesthekake(bener, "soft delete ora katon")
        Kliru(galat11):
            mesthekake(salah, "soft delete: " + galat11)
    iki _balek = laras.model_balekake("karyawan", 5)
    mesthekake(laras.uji_mesthekake_model_ana("karyawan", 5, "soft delete balekake"), "pembantu uji model")
    iki _busak_tenanan = laras.model_busak_tenanan("karyawan", 5)
    # Rerembugan: batal ora nyimpen (SQLite utawa PostgreSQL)
    iki data_rerembugan = data.json_objek_kosong()
    iki _i = data.json_atur(&owah data_rerembugan, "jeneng", data.json_saka_tulisan("Batal"))
    iki _j = data.json_atur(&owah data_rerembugan, "email", data.json_saka_tulisan("batal@contoh.id"))
    iki _k = data.json_atur(&owah data_rerembugan, "departemen_id", data.json_saka_utuh(1))
    yen sakubeng("LARAS_DB_JINIS") == "postgres":
        cocogake laras.pg_bukak():
            Kasil(tandha_pg):
                iki _miwiti_pg = laras.rerembugan_pg_miwiti(tandha_pg)
                cocogake laras.model_gawe_pg(tandha_pg, "karyawan", data_rerembugan):
                    Kasil(id_pg):
                        mesthekake(id_pg > 0, "rerembugan pg gawe id")
                    Kliru(galat_pg):
                        mesthekake(salah, "rerembugan pg gawe: " + galat_pg)
                iki _batal_pg = laras.rerembugan_pg_batal(tandha_pg)
                iki _tutup_pg = laras.pg_tutup(tandha_pg)
            Kliru(galat12):
                mesthekake(salah, "rerembugan pg bukak: " + galat12)
    liyane:
        cocogake laras.db_bukak():
            Kasil(db):
                iki _miwiti = laras.rerembugan_miwiti(db)
                iki _gawe_r = laras.model_gawe_ing(db, "karyawan", data_rerembugan)
                iki _batal = laras.rerembugan_batal(db)
                iki _tutup = laras.db_tutup(db)
            Kliru(galat12b):
                mesthekake(salah, "rerembugan bukak: " + galat12b)
    iki q_batal = laras.takon("karyawan")
    iki _ngendi_batal = laras.takon_ngendi(&owah q_batal, "email", "=", data.json_saka_tulisan("batal@contoh.id"))
    cocogake laras.takon_cacah(q_batal):
        Kasil(cacah_batal):
            mesthekake(cacah_batal == 0, "rerembugan batal ora nyimpen")
        Kliru(galat13):
            mesthekake(salah, "rerembugan batal: " + galat13)
    # Dalan kanggo jeneng rute
    iki param = data.json_objek_kosong()
    iki _l = data.json_atur(&owah param, "id", data.json_saka_utuh(7))
    mesthekake(laras.dalan_kanggo("karyawan.tampil", param) == "/api/karyawan/7", "dalan_kanggo")
    mesthekake(laras.dalan_kanggo("ora-ana", param) == "", "dalan_kanggo ora ketemu")
    # Cache + eling
    iki _cache = laras.cache_simpen("kunci-uji", "nilai-uji", 60)
    cocogake laras.cache_jupuk("kunci-uji"):
        Ana(nilai_cache):
            mesthekake(nilai_cache == "nilai-uji", "cache simpen/jupuk")
        OraAna:
            mesthekake(salah, "cache ana")
    # Panyimpen aman
    cocogake laras.simpen_berkas("cathetan/uji.txt", "isi uji"):
        Kasil(dalan):
            cocogake laras.waca_simpen("cathetan/uji.txt"):
                Kasil(isi_berkas):
                    mesthekake(isi_berkas == "isi uji", "simpen berkas waca")
                Kliru(galat14):
                    mesthekake(salah, "simpen waca: " + galat14)
        Kliru(galat15):
            mesthekake(salah, "simpen berkas: " + galat15)
    cocogake laras.simpen_berkas("../metu.txt", "ala"):
        Kasil(dalan_ala):
            mesthekake(salah, "simpen traversal ditolak")
        Kliru(galat16):
            mesthekake(bener, "simpen traversal ditolak")
    # Surat cathetan
    cocogake laras.surat_kirim("sapa@contoh.id", "Judhul uji", "Isi surat uji"):
        Kasil(id_surat):
            mesthekake(laras.uji_mesthekake_surat("sapa@contoh.id", "surat cathetan"), "pembantu uji surat")
        Kliru(galat17):
            mesthekake(salah, "surat: " + galat17)
    # Auth dhaaftar duplikat + sandi cendhak
    cocogake laras.auth_dhaftar("uji", "uji@contoh.id", "sandi-uji-123", "panganggo"):
        Kasil(id_uji):
            mesthekake(id_uji > 0, "auth dhaaftar")
        Kliru(galat18):
            mesthekake(salah, "auth dhaaftar: " + galat18)
    cocogake laras.auth_dhaftar("uji", "uji2@contoh.id", "sandi-uji-123", "panganggo"):
        Kasil(id_duplikat):
            mesthekake(salah, "auth duplikat ditolak")
        Kliru(galat19):
            mesthekake(bener, "auth duplikat ditolak")
    cocogake laras.auth_dhaftar("cendhak", "cendhak@contoh.id", "123", "panganggo"):
        Kasil(id_cendhak):
            mesthekake(salah, "auth sandi cendhak ditolak")
        Kliru(galat20):
            mesthekake(bener, "auth sandi cendhak ditolak")
    # Kerja: kirim + proses, rante, kelompok, gagal pungkasan
    iki isi_job = data.json_objek_kosong()
    iki _m = data.json_atur(&owah isi_job, "pesen", data.json_saka_tulisan("halo job"))
    cocogake laras.kerja_kirim("sapa-job", isi_job):
        Kasil(id_job):
            mesthekake(laras.uji_mesthekake_kerja("sapa-job", "kerja kaantre"), "pembantu uji kerja")
        Kliru(galat21):
            mesthekake(salah, "kerja kirim: " + galat21)
    iki _proses1 = laras.kerja_lakokake_sapisan(konfig)
    cocogake laras.cache_jupuk("job-sapa"):
        Ana(isi_job_bali):
            mesthekake(bener, "kerja diproses worker")
        OraAna:
            mesthekake(salah, "kerja diproses worker")
    iki _rante = laras.kerja_rante(["rante-siji", "rante-loro"], isi_job)
    iki _proses2 = laras.kerja_lakokake_sapisan(konfig)
    iki _proses3 = laras.kerja_lakokake_sapisan(konfig)
    cocogake laras.cache_jupuk("rante"):
        Ana(nilai_rante):
            mesthekake(nilai_rante == "rante-siji;rante-loro;", "kerja rante urut")
        OraAna:
            mesthekake(salah, "kerja rante ana")
    iki isi_kelompok: dhaptar<json> = [salinan(isi_job), salinan(isi_job), salinan(isi_job)]
    cocogake laras.kerja_kelompok("sapa-job", isi_kelompok):
        Kasil(kelompok_id):
            iki _proses4 = laras.kerja_lakokake_sapisan(konfig)
            cocogake laras.kerja_kelompok_kahanan(kelompok_id):
                Kasil(kahanan_kelompok):
                    mesthekake(laras.nilai_utuh(kahanan_kelompok, "rampung") == 3, "kerja kelompok rampung 3")
                Kliru(galat22):
                    mesthekake(salah, "kelompok kahanan: " + galat22)
        Kliru(galat23):
            mesthekake(salah, "kerja kelompok: " + galat23)
    iki _gagal_job = laras.kerja_kirim("gagal-terus", isi_job)
    iki _proses5 = laras.kerja_lakokake_sapisan(konfig)
    iki _proses6 = laras.kerja_lakokake_sapisan(konfig)
    mesthekake(data.json_cacah(laras.kerja_gagal_dhaptar()) >= 1, "kerja gagal katon")
    # Kedadeyan liwat antrean
    iki _kedadeyan = laras.kedadeyan_kirim("barang-digawe", isi_job)
    iki _proses7 = laras.kerja_lakokake_sapisan(konfig)
    cocogake laras.cache_jupuk("kedadeyan"):
        Ana(nilai_kedadeyan):
            mesthekake(bener, "kedadeyan dirungokake worker")
        OraAna:
            mesthekake(salah, "kedadeyan dirungokake worker")
    # Jadwal: saben 1 detik, sapisan ngantre banjur diproses
    iki _jadwal = laras.jadwal_lakokake_sapisan()
    iki _proses8 = laras.kerja_lakokake_sapisan(konfig)
    cocogake laras.cache_jupuk("jadwal-mlaku"):
        Ana(nilai_jadwal):
            mesthekake(bener, "jadwal ngantre job")
        OraAna:
            mesthekake(salah, "jadwal ngantre job")
    # Siaran simpen/jupuk
    iki _siaran = laras.siaran_kirim("umum", "halo siaran")
    iki asil_siaran = laras.siaran_jupuk("umum", 0)
    cocogake data.json_jupuk(asil_siaran, "pesen"):
        Ana(pesen_siaran):
            mesthekake(data.json_cacah(pesen_siaran) >= 1, "siaran jupuk")
        OraAna:
            mesthekake(salah, "siaran ana")

laras.wiwit(konfig_unit)
iki _model1 = laras.model_dhaftar("departemen", "departemen", ["jeneng:teks:wajib:unik"])
iki _model2 = laras.model_dhaftar("karyawan", "karyawan", ["jeneng:teks:wajib", "email:teks:wajib:unik:email", "departemen_id:utuh:wajib", "gaji:pecahan", "aktif:bolean", "foto:teks"])
iki _relasi1 = laras.relasi_dhaftar("karyawan", "departemen", "duweke", "departemen", "departemen_id")
iki _relasi2 = laras.relasi_dhaftar("departemen", "karyawan", "duwe_akeh", "karyawan", "departemen_id")
iki _migrasi1 = laras.migrasi_dhaftar(1, "gawe_departemen", laras.migrasi_saka_model("departemen"), "DROP TABLE departemen")
iki _migrasi2 = laras.migrasi_dhaftar(2, "gawe_karyawan", laras.migrasi_saka_model("karyawan"), "DROP TABLE karyawan")
iki _seed = laras.seed_dhaftar("dhasar")
iki _kerja1 = laras.kerja_dhaftar("sapa-job", 3, 60)
iki _kerja2 = laras.kerja_dhaftar("gagal-terus", 1, 10)
iki _kerja3 = laras.kerja_dhaftar("rante-siji", 3, 60)
iki _kerja4 = laras.kerja_dhaftar("rante-loro", 3, 60)
iki _kerja5 = laras.kerja_dhaftar("jadwal-job", 3, 60)
iki _kedadeyan_d = laras.kedadeyan_dhaftar("barang-digawe")
iki _jadwal_d = laras.jadwal_dhaftar("jadwal-job", 1)
laras.grup_miwiti("/api", "sapa_wae")
iki _rute_wates = laras.rute_jupuk!("/wates", wates_penanagn)
iki _tengah_wates = laras.rute_tengah("GET", "/api/wates", "wates:3,60")
laras.grup_rampung()
iki _rute_sumber = laras.rute_sumber("/api/karyawan", "karyawan", "sapa_wae")
iki _jeneng_rute = laras.rute_jeneng("GET", "/api/karyawan/:id", "karyawan.tampil")

yen cacah_argumen() > 0 lan argumen(0) == "unit":
    unit(&konfig_unit)
    metu(0)
yen cacah_argumen() > 0 lan argumen(0) == "alur-gawe":
    iki data_alur = data.json_objek_kosong()
    iki _x = data.json_atur(&owah data_alur, "email", data.json_saka_tulisan("alur@contoh.id"))
    cocogake laras.alur_miwiti("onboarding", data_alur):
        Kasil(id_alur):
            nulis("alur_id=" + id_alur)
        Kliru(galat_alur):
            nulis_galat(galat_alur)
            metu(1)
    metu(0)
yen cacah_argumen() > 1 lan argumen(0) == "alur-kahanan":
    cocogake laras.alur_kahanan(tulisan_dadi_utuh(argumen(1))):
        Kasil(kahanan_alur):
            nulis("kahanan=" + laras.nilai_teks(kahanan_alur, "kahanan") + " langkah=" + laras.nilai_teks(kahanan_alur, "langkah"))
        Kliru(galat_alur2):
            nulis_galat(galat_alur2)
            metu(1)
    metu(0)
yen cacah_argumen() > 0 lan argumen(0) == "surat-http":
    cocogake laras.surat_kirim("http@contoh.id", "Surat HTTP", "Isi surat HTTP"):
        Kasil(id_surat_http):
            nulis("surat_http_id=" + id_surat_http)
        Kliru(galat_surat):
            nulis_galat(galat_surat)
            metu(1)
    metu(0)
yen cacah_argumen() > 1 lan argumen(0) == "uji-helper":
    cocogake laras.uji_panjaluk(tulisan_dadi_utuh(argumen(1)), "GET", "/api/halo", "", []):
        Kasil(wangsulan):
            iki a = laras.uji_mesthekake_kode(wangsulan, 200, "uji helper kode")
            iki b = laras.uji_mesthekake_ngandhut(wangsulan, "halo saka Laras", "uji helper isi")
            yen a lan b:
                metu(0)
            metu(1)
        Kliru(galat_helper):
            nulis_galat(galat_helper)
            metu(1)
iki kode_prentah = laras.prentah(konfig_unit)
yen kode_prentah >= 0:
    metu(kode_prentah)
laras.mlaku(konfig_unit)
'''


def totp_kode(rahasia_base32, wektu=None):
    kunci = base64.b32decode(rahasia_base32.upper() + "=" * (-len(rahasia_base32) % 8))
    langkah = int((wektu or time.time()) // 30)
    pesen = struct.pack(">Q", langkah)
    cithakan = hmac.new(kunci, pesen, hashlib.sha1).digest()
    geser = cithakan[-1] & 0x0F
    kode = struct.unpack(">I", cithakan[geser:geser + 4])[0] & 0x7FFFFFFF
    return f"{kode % 1000000:06d}"


def uji_unit(wadah):
    print("== unit model/kerja/alur ==")
    unit = kompile(UNIT, "unit", wadah)
    env = {"LARAS_DB": str(wadah / "unit.db"),
           "LARAS_KAHANAN": str(wadah / "unit-kahanan.json")}
    asil = lakokake(unit, ["unit"], wadah, env, timeout=300)
    print(asil.stdout)
    if asil.stderr:
        print("stderr:", asil.stderr[:2000])
    for baris in asil.stdout.splitlines():
        if baris.startswith("ok "):
            cek("unit " + baris[3:], True)
        elif baris.startswith("GAGAL "):
            cek("unit " + baris[6:], False, baris)
    cek("unit metu 0", asil.returncode == 0, asil.stderr[:500])
    # Migrasi mundur + maneh liwat perintah binari unit
    asil = lakokake(unit, ["migrasi-mundur"], wadah, env)
    cek("migrasi mundur", asil.returncode == 0 and "mundur" in asil.stdout,
        asil.stdout + asil.stderr)
    asil = lakokake(unit, ["migrasi"], wadah, env)
    cek("migrasi maneh sawise mundur", asil.returncode == 0, asil.stdout + asil.stderr)
    asil = lakokake(unit, ["migrasi-kahanan"], wadah, env)
    cek("migrasi kahanan", "gawe_karyawan wis" in asil.stdout, asil.stdout)
    asil = lakokake(unit, ["seed"], wadah, env)
    cek("seed perintah", asil.returncode == 0, asil.stdout + asil.stderr)
    asil = lakokake(unit, ["kerja-gagal"], wadah, env)
    cek("kerja-gagal katon", "gagal-terus" in asil.stdout, asil.stdout)
    # Alur tahan restart: saben langkah proses anyar
    asil = lakokake(unit, ["alur-gawe"], wadah, env)
    cocog = re.search(r"alur_id=(\d+)", asil.stdout)
    cek("alur digawe", bool(cocog), asil.stdout + asil.stderr)
    if cocog:
        alur_id = cocog.group(1)
        lakokake(unit, ["alur-sapisan"], wadah, env)  # wiwit -> tengah
        lakokake(unit, ["alur-sapisan"], wadah, env)  # tengah -> turu
        asil = lakokake(unit, ["alur-kahanan", alur_id], wadah, env)
        cek("alur checkpoint turu", "langkah=cek" in asil.stdout, asil.stdout)
        time.sleep(1.2)
        lakokake(unit, ["alur-sapisan"], wadah, env)  # cek -> rampung
        asil = lakokake(unit, ["alur-kahanan", alur_id], wadah, env)
        cek("alur rampung sawise restart", "kahanan=rampung" in asil.stdout,
            asil.stdout)
    # Wates tengah (rate limit) ing server unit
    port = port_bebas()
    env_server = dict(env, LARAS_PORT=str(port))
    proses = subprocess.Popen([str(unit)], cwd=wadah,
                              env={**ENV, **env_server},
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              text=True)
    try:
        ngenteni_server(port, proses)
        klien = Klien(port)
        kode_kabeh = [klien.njaluk("GET", "/api/wates")[0] for _ in range(4)]
        cek("tengah wates 429", kode_kabeh[:3] == [200, 200, 200]
            and kode_kabeh[3] == 429, str(kode_kabeh))
    finally:
        proses.terminate()
        proses.wait(timeout=10)
    return unit, env


def uji_surat_http(unit, wadah, env):
    print("== surat http + klien http ==")
    ditampa = {}

    class Penangan(BaseHTTPRequestHandler):
        def do_POST(self):
            dawa = int(self.headers.get("Content-Length", 0))
            ditampa["awak"] = self.rfile.read(dawa).decode()
            ditampa["auth"] = self.headers.get("Authorization", "")
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"ok":true}')

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Penangan)
    utas = threading.Thread(target=server.serve_forever, daemon=True)
    utas.start()
    try:
        env_http = dict(env, LARAS_SURAT_URL_UJI=f"http://127.0.0.1:{server.server_port}/surat",
                        LARAS_SURAT_KUNCI="kunci-uji")
        asil = lakokake(unit, ["surat-http"], wadah, env_http)
        cek("surat http kakirim", asil.returncode == 0
            and "http@contoh.id" in ditampa.get("awak", "")
            and ditampa.get("auth") == "Bearer kunci-uji",
            asil.stdout + asil.stderr + str(ditampa))
    finally:
        server.shutdown()


def uji_contoh(wadah):
    print("== conto-laras server ==")
    conto = wadah / "conto-laras"
    shutil.copytree(OYOD / "contoh-laras", conto)
    # cithakan_kompile.jowo ing repo stub kosong; handler
    # bertipe conto butuh render/impl ModelBertipe hasil
    # generate, dadi priksa (generate) dhisik sadurunge
    # kompile inti.jowo langsung, kaya mlaku/bangun.
    asil = subprocess.run(
        [str(JOWO), "laras", "priksa", str(conto)],
        capture_output=True, text=True, env=ENV, timeout=600, cwd=conto)
    cek("contoh laras priksa generate cithakan_kompile",
        asil.returncode == 0, asil.stdout + asil.stderr)
    asil = subprocess.run(
        [str(JOWO), "inti.jowo", "-o", "conto-laras", "--backend=asli"],
        capture_output=True, text=True, env=ENV, timeout=600, cwd=conto)
    cek("contoh kompile", asil.returncode == 0, asil.stdout + asil.stderr)
    binari = conto / "conto-laras"
    port = port_bebas()
    env = {"LARAS_PORT": str(port), "LARAS_WORKER": "2",
           "LARAS_KUNCI_TOTP": base64.urlsafe_b64encode(bytes(range(32))).decode().rstrip("=")}
    asil = lakokake(binari, ["migrasi"], conto, env)
    cek("contoh migrasi", asil.returncode == 0 and "2 anyar" in asil.stdout,
        asil.stdout + asil.stderr)
    asil = lakokake(binari, ["seed"], conto, env)
    cek("contoh seed", asil.returncode == 0, asil.stdout + asil.stderr)
    asil = lakokake(binari, ["rute"], conto, env)
    cek("contoh rute dhaptar", "/api/karyawan" in asil.stdout, asil.stdout)
    proses = subprocess.Popen([str(binari)], cwd=conto, env={**ENV, **env},
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              text=True)
    try:
        ngenteni_server(port, proses)
        tamu = Klien(port)
        kode, sirah, awak = tamu.njaluk("GET", "/?jeneng=" +
                                        urllib.parse.quote("<script>alert(1)</script>"))
        cek("cithakan omah anti-XSS", kode == 200
            and "&lt;script&gt;" in awak and "<script>alert" not in awak, awak[:300])
        cek("cithakan rangka", "Sugeng rawuh" in awak
            and "Situs publik lan panel admin" in awak,
            awak[:300])
        kode, _, awak = tamu.njaluk("GET", "/api/halo")
        data_halo = json.loads(awak)
        cek("api halo + dalan_kanggo", kode == 200
            and data_halo["dalan_karyawan_1"] == "/api/karyawan/1", awak)
        kode, _, _ = tamu.njaluk("POST", "/api/halo", {})
        cek("405 cara ora diidini", kode == 405, str(kode))
        kode, _, awak = tamu.njaluk("GET", "/ora-ana-babar-blas")
        cek("404 kaca", kode == 404, str(kode))
        kode, _, awak = tamu.njaluk("GET", "/api/karyawan")
        cek("otorisasi mlebu 401", kode == 401, awak)
        kode, sirah, _ = tamu.njaluk("GET", "/karyawan")
        cek("kaca mlebu alih login", kode in (302, 303)
            and "/laras/mlebu" in sirah.get("location", ""), str(sirah))
        # CORS preflight: conto iki cors_asal kosong (mung asal
        # sing padha), dadi preflight saka asal njaba ditolak
        # tanpa Access-Control-Allow-Origin.
        kode, sirah, _ = tamu.njaluk("OPTIONS", "/api/halo", None, {
            "Origin": "https://contoh.id",
            "Access-Control-Request-Method": "GET"})
        cek("CORS preflight asal njaba ditolak", kode == 405
            and "access-control-allow-origin" not in sirah,
            f"{kode} {sirah}")
        # Berkas ajeg ETag
        kode, sirah, awak = tamu.njaluk("GET", "/ajeg/gaya.css")
        etag = sirah.get("etag", "")
        cek("ajeg gaya.css + ETag", kode == 200 and bool(etag), str(sirah))
        if etag:
            kode2, _, _ = tamu.njaluk("GET", "/ajeg/gaya.css", None,
                                      {"If-None-Match": etag})
            cek("ajeg ETag 304", kode2 == 304, str(kode2))
        # CSRF tamu: POST web tamu tanpa tandha ditolak,
        # tandha kliru ditolak, API stateless ora kena.
        kode, _, awak = tamu.njaluk("POST", "/laras/mlebu",
                                    {"jeneng": "admin", "sandi": "kliru"})
        cek("csrf tamu tanpa tandha 403", kode == 403, awak)
        tamu.jupuk_csrf_tamu()
        cek("csrf tamu titipan metu", bool(tamu.csrf_tamu))
        kode, _, awak = tamu.njaluk(
            "POST", "/laras/mlebu",
            {"jeneng": "admin", "sandi": "kliru"},
            {"X-Tandha-CSRF": "tandha-kliru-tandha-kliru"})
        cek("csrf tamu tandha kliru 403", kode == 403, awak)
        kode, _, _ = tamu.njaluk("POST", "/api/halo", {})
        cek("api stateless tanpa csrf tamu", kode == 405, str(kode))
        # Mlebu admin
        admin = Klien(port)
        admin.jupuk_csrf_tamu()
        kode, _, awak = admin.njaluk("POST", "/laras/mlebu",
                                     {"jeneng": "admin", "sandi": "kliru"})
        cek("mlebu sandi kliru 401", kode == 401, awak)
        kode, _, awak = admin.njaluk(
            "POST", "/laras/mlebu",
            {"jeneng": "admin", "sandi": "sandi-admin-contoh"})
        cek("mlebu admin", kode == 200 and "admin" in awak, awak)
        admin.jupuk_csrf()
        cek("csrf dijupuk", bool(admin.csrf))
        # Regresi bug HP v0.31: formulir Dhaftar 403 sebab asal
        # padahal dibuka dan dikirim dari alamat yang sama persis
        # (127.0.0.1 maupun localhost). Matriks Origin/Host di
        # bawah memakai POST sumber dengan data tidak sah: lolos
        # gerbang asal+CSRF berarti 422 validasi, ditolak asal
        # berarti 403 sebab asal. Token CSRF tetap wajib.
        kasus_asal = [
            ("persis 127.0.0.1", f"http://127.0.0.1:{port}",
             f"127.0.0.1:{port}", 422),
            ("localhost menyang 127", f"http://localhost:{port}",
             f"127.0.0.1:{port}", 422),
            ("127 menyang localhost", f"http://127.0.0.1:{port}",
             f"localhost:{port}", 422),
            ("[::1] menyang localhost", f"http://[::1]:{port}",
             f"localhost:{port}", 422),
            ("kapital inang", f"http://LOCALHOST:{port}",
             f"LocalHost:{port}", 422),
            ("titik pungkasan FQDN", f"http://localhost.:{port}",
             f"localhost:{port}", 422),
            ("garis miring pungkasan Origin",
             f"http://127.0.0.1:{port}/", f"127.0.0.1:{port}", 422),
            ("port gawan http", "http://localhost:80",
             "127.0.0.1", 422),
            ("port gawan https", "https://contoh.id",
             "contoh.id:443", 422),
            ("LAN persis", f"http://192.168.1.50:{port}",
             f"192.168.1.50:{port}", 422),
            ("port nol ngarep", f"http://localhost:0{port}",
             f"127.0.0.1:{port}", 422),
            ("cross-site", "https://ala.example",
             f"127.0.0.1:{port}", 403),
            # v0.41: Origin null + Host loopback + token CSRF sah
            # diterima (browser HP), jadi lanjut ke validasi 422;
            # cross-site/Host publik/token salah tetap 403.
            ("Origin null loopback", "null", f"127.0.0.1:{port}", 422),
            ("Origin file", "file://", f"127.0.0.1:{port}", 403),
            ("port beda", f"http://localhost:{port + 1}",
             f"127.0.0.1:{port}", 403),
            ("LAN beda", f"http://192.168.1.51:{port}",
             f"192.168.1.50:{port}", 403),
            ("userinfo", f"http://ala@localhost:{port}",
             f"localhost:{port}", 403),
            ("dalan ing Origin", f"http://localhost:{port}/kirim",
             f"localhost:{port}", 403),
            ("skema ftp", f"ftp://localhost:{port}",
             f"localhost:{port}", 403),
            ("tanpa skema", f"localhost:{port}",
             f"localhost:{port}", 403),
            ("port dudu angka", "http://localhost:abc",
             "localhost:abc", 403),
        ]
        for label_asal, asal_uji, inang_uji, pangarep in kasus_asal:
            kode, _, awak = admin.njaluk(
                "POST", "/api/karyawan",
                {"jeneng": "X", "email": "dudu-email"},
                {"Origin": asal_uji, "Host": inang_uji})
            cek(f"asal {label_asal} {pangarep}",
                kode == pangarep
                and (pangarep != 403 or "sebab: asal" in awak),
                f"kode={kode} awak={awak[:200]}")
        kode, _, awak = admin.njaluk(
            "POST", "/api/karyawan",
            {"jeneng": "X", "email": "dudu-email"},
            {"Origin": f"http://127.0.0.1:{port}",
             "Host": f"127.0.0.1:{port}",
             "X-Tandha-CSRF": "kliru-kliru-kliru-kliru"})
        cek("asal sah nanging tandha CSRF kliru tetep 403",
            kode == 403 and "sebab: csrf" in awak, awak[:200])
        # Persis laporan HP: GET lalu POST /laras/dhaftar pada
        # sambungan keep-alive yang sama, urutan dan kapitalisasi
        # header seperti Chrome Android, kedua alias loopback.
        def maca_mentah(sock):
            data = b""
            while b"\r\n\r\n" not in data:
                potong = sock.recv(65536)
                if not potong:
                    break
                data += potong
            sirah_b, _, awak_b = data.partition(b"\r\n\r\n")
            dawa_isi = 0
            for baris_b in sirah_b.split(b"\r\n")[1:]:
                if baris_b.lower().startswith(b"content-length:"):
                    dawa_isi = int(baris_b.split(b":", 1)[1])
            while len(awak_b) < dawa_isi:
                potong = sock.recv(65536)
                if not potong:
                    break
                awak_b += potong
            return (sirah_b.decode("utf-8", "replace"),
                    awak_b[:dawa_isi].decode("utf-8", "replace"))
        ua_android = ("Mozilla/5.0 (Linux; Android 14; Redmi A5) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/126.0.0.0 Mobile Safari/537.36")
        for inang_dhaftar in (f"127.0.0.1:{port}", f"localhost:{port}"):
            sock = socket.create_connection(("127.0.0.1", port),
                                            timeout=15)
            sock.sendall((
                f"GET /laras/dhaftar HTTP/1.1\r\nHost: {inang_dhaftar}\r\n"
                "Connection: keep-alive\r\nsec-ch-ua-mobile: ?1\r\n"
                "Upgrade-Insecure-Requests: 1\r\n"
                f"User-Agent: {ua_android}\r\nAccept: text/html\r\n"
                "Accept-Encoding: gzip, deflate\r\n"
                "Accept-Language: id-ID,id;q=0.9\r\n\r\n").encode())
            sirah_get, awak_get = maca_mentah(sock)
            kuki_tamu = re.search(r"laras_csrf_tamu=([^;]+)",
                                  sirah_get).group(1)
            tandha_form = re.search(
                r'name="tandha_csrf" value="([^"]*)"',
                awak_get).group(1)
            jeneng_dhaftar = "asal" + inang_dhaftar.split(":")[0].replace(".", "")
            awak_post = (
                f"tandha_csrf={tandha_form}&jeneng={jeneng_dhaftar}"
                f"&email={jeneng_dhaftar}%40contoh.id"
                "&sandi=sandi-uji-12345")
            sock.sendall((
                f"POST /laras/dhaftar HTTP/1.1\r\nHost: {inang_dhaftar}\r\n"
                "Connection: keep-alive\r\n"
                f"Content-Length: {len(awak_post)}\r\n"
                "Cache-Control: max-age=0\r\nsec-ch-ua-mobile: ?1\r\n"
                "Upgrade-Insecure-Requests: 1\r\n"
                f"Origin: http://{inang_dhaftar}\r\n"
                "Content-Type: application/x-www-form-urlencoded\r\n"
                f"User-Agent: {ua_android}\r\nAccept: text/html\r\n"
                f"Referer: http://{inang_dhaftar}/laras/dhaftar\r\n"
                "Accept-Encoding: gzip, deflate\r\n"
                "Accept-Language: id-ID,id;q=0.9\r\n"
                "Sec-Fetch-Site: same-origin\r\n"
                "Sec-Fetch-Mode: navigate\r\n"
                f"Cookie: laras_csrf_tamu={kuki_tamu}\r\n\r\n"
                + awak_post).encode())
            sirah_post, awak_wangsul = maca_mentah(sock)
            sock.close()
            cek(f"dhaftar browser-like {inang_dhaftar} 303",
                sirah_post.startswith("HTTP/1.1 303")
                and "sebab: asal" not in awak_wangsul,
                sirah_post.splitlines()[0] + " " + awak_wangsul[:200])
        kode, _, awak = admin.njaluk("GET", "/laras/sapa")
        cek("sapa admin peran", json.loads(awak)["peran"] == "admin", awak)
        kode, _, awak = admin.njaluk("GET", "/laras/metrik")
        cek("metrik prometheus admin", kode == 200 and "jowo_" in awak, awak[:200])
        kode, _, awak = admin.njaluk("GET", "/laras/siyap")
        cek("siyap", kode == 200, awak)
        # Sumber CRUD + karo + kaca
        kode, _, awak = admin.njaluk("GET", "/api/karyawan?karo=departemen&saben=1&kaca=2")
        data_kaca = json.loads(awak)
        cek("sumber dhaptar kaca+karo", kode == 200
            and data_kaca["gunggung"] == 2 and len(data_kaca["data"]) == 1
            and data_kaca["data"][0]["departemen"]["jeneng"] == "Teknik", awak)
        kode, _, awak = admin.njaluk("GET", "/api/karyawan/9999")
        cek("ikatan model 404", kode == 404, awak)
        kode, _, awak = admin.njaluk("GET", "/api/karyawan/abc")
        cek("ikatan model id ala 404", kode == 404, awak)
        # CSRF wajib
        tanpa_csrf = Klien(port)
        tanpa_csrf.kuki = dict(admin.kuki)
        kode, _, awak = tanpa_csrf.njaluk(
            "POST", "/api/karyawan",
            {"jeneng": "Citra", "email": "citra@contoh.id", "departemen_id": 1})
        cek("CSRF ditolak tanpa tandha", kode == 403, awak)
        kode, _, awak = admin.njaluk(
            "POST", "/api/karyawan",
            {"jeneng": "Citra", "email": "citra@contoh.id", "departemen_id": 1,
             "gaji": 5000000})
        citra = json.loads(awak)["data"] if kode == 201 else {}
        cek("sumber gawe 201", kode == 201 and citra.get("jeneng") == "Citra", awak)
        kode, _, awak = admin.njaluk(
            "POST", "/api/karyawan", {"jeneng": "X", "email": "dudu-email"})
        galat_validasi = json.loads(awak)
        cek("validasi 422 JSON", kode == 422
            and "email" in galat_validasi.get("isian", {})
            and "departemen_id" in galat_validasi.get("isian", {}), awak)
        kode, _, awak = admin.njaluk(
            "PUT", f"/api/karyawan/{citra['id']}", {"jeneng": "Citra Anyar"})
        cek("sumber owahi", kode == 200
            and json.loads(awak)["data"]["jeneng"] == "Citra Anyar", awak)
        # Kaca karyawan cithakan + komponen + formulir
        kode, _, awak = admin.njaluk("GET", "/karyawan")
        cek("cithakan karyawan komponen", kode == 200 and "Arin Sari" in awak
            and "Departemen: Teknik" in awak and "tandha_csrf" in awak, awak[:400])
        # Formulir ala: bali mawa galat + isian lawas
        kode, sirah, _ = admin.njaluk(
            "POST", "/karyawan",
            {"jeneng": "Ab", "email": "ala", "departemen_id": "1",
             "tandha_csrf": admin.csrf}, json_isi=False)
        cek("validasi bali formulir alih", kode in (302, 303), str(kode))
        kode, _, awak = admin.njaluk("GET", "/karyawan")
        cek("galat formulir katon", "galat" in awak and "email" in awak, awak[:600])
        # Formulir bener: tambah + kedadeyan kaantre
        kode, sirah, _ = admin.njaluk(
            "POST", "/karyawan",
            {"jeneng": "Dewi Lestari", "email": "dewi@contoh.id",
             "departemen_id": "1", "gaji": "7000000",
             "tandha_csrf": admin.csrf}, json_isi=False)
        cek("formulir tambah alih", kode in (302, 303), str(kode))
        kode, _, awak = admin.njaluk("GET", "/karyawan")
        cek("pesen sapisan + karyawan anyar", "Dewi Lestari" in awak
            and "wis ditambah" in awak, awak[:600])
        # Inertia-ala
        kode, _, awak = admin.njaluk("GET", "/inertia/karyawan")
        cek("inertia cangkang", kode == 200 and "laras-app" in awak
            and "data-props" in awak, awak[:300])
        kode, sirah, awak = admin.njaluk("GET", "/inertia/karyawan", None,
                                         {"X-Laras-Inertia": "1"})
        data_inertia = json.loads(awak)
        cek("inertia JSON", kode == 200
            and data_inertia["kaca"] == "Karyawan/Dhaptar"
            and len(data_inertia["props"]["karyawan_kabeh"]) >= 3, awak[:300])
        kode, sirah, _ = admin.njaluk("GET", "/inertia/karyawan", None,
                                      {"X-Laras-Inertia": "1",
                                       "X-Laras-Versi": "lawas"})
        cek("inertia versi 409", kode == 409
            and sirah.get("x-laras-lokasi") == "/inertia/karyawan", str(sirah))
        # Unggahan foto
        wates = "----larasuji"
        awak_txt = (f"--{wates}\r\nContent-Disposition: form-data; "
                    f"name=\"foto\"; filename=\"cathetan.txt\"\r\n"
                    f"Content-Type: text/plain\r\n\r\nisi foto txt\r\n"
                    f"--{wates}--\r\n").encode()
        kode, _, awak = admin.njaluk(
            "POST", f"/api/karyawan/{citra['id']}/foto", awak_txt,
            {"Content-Type": f"multipart/form-data; boundary={wates}"},
            json_isi=False)
        cek("unggahan txt kasil", kode == 200
            and "unggahan/" in json.loads(awak)["data"]["foto"], awak)
        awak_exe = (f"--{wates}\r\nContent-Disposition: form-data; "
                    f"name=\"foto\"; filename=\"ala.exe\"\r\n"
                    f"Content-Type: application/octet-stream\r\n\r\nMZala\r\n"
                    f"--{wates}--\r\n").encode()
        kode, _, awak = admin.njaluk(
            "POST", f"/api/karyawan/{citra['id']}/foto", awak_exe,
            {"Content-Type": f"multipart/form-data; boundary={wates}"},
            json_isi=False)
        cek("unggahan exe ditolak", kode == 422, awak)
        # Panganggo biasa: busak ditolak peran, admin oleh
        biasa = Klien(port)
        biasa.jupuk_csrf_tamu()
        kode, _, awak = biasa.njaluk(
            "POST", "/laras/dhaftar",
            {"jeneng": "biasa", "email": "biasa@contoh.id",
             "sandi": "sandi-biasa-123"})
        cek("dhaaftar panganggo biasa", kode == 200, awak)
        biasa.jupuk_csrf()
        kode, _, awak = biasa.njaluk("DELETE", f"/api/karyawan/{citra['id']}")
        cek("otorisasi peran busak 403", kode == 403, awak)
        kode, _, awak = biasa.njaluk("GET", "/laras/metrik")
        cek("metrik dudu admin 403", kode == 403, awak)
        kode, _, awak = admin.njaluk("DELETE", f"/api/karyawan/{citra['id']}")
        cek("admin busak karyawan", kode == 200, awak)
        kode, _, _ = admin.njaluk("GET", f"/api/karyawan/{citra['id']}")
        cek("karyawan dibusak 404", kode == 404, str(kode))
        db = sqlite3.connect(conto / "laras.db")
        baris = db.execute("SELECT dibusak FROM karyawan WHERE id=?",
                           (citra["id"],)).fetchone()
        cek("soft delete ing db", baris and baris[0] > 0, str(baris))
        # WebSocket siaran
        uji_websocket(port, admin)
        # Reset sandi liwat surat cathetan (tamu wis nduwe
        # tandha CSRF tamu saka uji ing ndhuwur)
        kode, _, awak = tamu.njaluk("POST", "/laras/setel-sandi",
                                    {"email": "biasa@contoh.id"})
        cek("setel sandi panjaluk", kode == 200, awak)
        baris = db.execute(
            "SELECT isi FROM laras_surat WHERE menyang=? ORDER BY id DESC",
            ("biasa@contoh.id",)).fetchone()
        tandha = None
        if baris:
            cocog = re.search(r"\n\n([A-Za-z0-9_\-]{20,})\n", baris[0])
            tandha = cocog.group(1) if cocog else None
        cek("tandha reset ing surat", bool(tandha), str(baris)[:200])
        if tandha:
            kode, _, awak = tamu.njaluk(
                "POST", "/laras/setel-sandi/tebus",
                {"tandha": tandha, "sandi_anyar": "sandi-anyar-456"})
            cek("tebus tandha reset", kode == 200, awak)
            kode, _, awak = tamu.njaluk(
                "POST", "/laras/setel-sandi/tebus",
                {"tandha": tandha, "sandi_anyar": "sandi-anyar-789"})
            cek("tandha reset ora bisa kaping pindho", kode == 422, awak)
            anyar = Klien(port)
            anyar.jupuk_csrf_tamu()
            kode, _, awak = anyar.njaluk(
                "POST", "/laras/mlebu",
                {"jeneng": "biasa", "sandi": "sandi-anyar-456"})
            cek("mlebu sandi anyar", kode == 200, awak)
        # MFA TOTP
        mfa = Klien(port)
        mfa.jupuk_csrf_tamu()
        kode, _, awak = mfa.njaluk(
            "POST", "/laras/dhaftar",
            {"jeneng": "mfauser", "email": "mfa@contoh.id",
             "sandi": "sandi-mfa-123"})
        mfa.jupuk_csrf()
        kode, _, awak = mfa.njaluk("POST", "/laras/mfa/dhaftar", {})
        data_mfa = json.loads(awak) if kode == 200 else {}
        cek("mfa dhaaftar rahasia+url", kode == 200
            and data_mfa.get("url", "").startswith("otpauth://"), awak)
        baris_totp = db.execute(
            "SELECT totp_rahasia FROM laras_panganggo WHERE jeneng='mfauser'"
        ).fetchone()
        cek("totp rahasia terenkripsi ing db",
            bool(baris_totp) and baris_totp[0].startswith("enk1:")
            and data_mfa.get("rahasia", "?") not in baris_totp[0],
            str(baris_totp)[:120])
        if data_mfa.get("rahasia"):
            kode_totp = totp_kode(data_mfa["rahasia"])
            kode, _, awak = mfa.njaluk("POST", "/laras/mfa/uripake",
                                       {"kode": kode_totp})
            cek("mfa uripake", kode == 200, awak)
            mfa2 = Klien(port)
            mfa2.jupuk_csrf_tamu()
            kode, _, awak = mfa2.njaluk(
                "POST", "/laras/mlebu",
                {"jeneng": "mfauser", "sandi": "sandi-mfa-123"})
            cek("mlebu tanpa totp ditolak", kode == 401, awak)
            kode, _, awak = mfa2.njaluk(
                "POST", "/laras/mlebu",
                {"jeneng": "mfauser", "sandi": "sandi-mfa-123",
                 "kode_totp": kode_totp})
            cek("mlebu mawa totp", kode == 200, awak)
            mfa3 = Klien(port)
            mfa3.jupuk_csrf_tamu()
            kode, _, awak = mfa3.njaluk(
                "POST", "/laras/mlebu",
                {"jeneng": "mfauser", "sandi": "sandi-mfa-123",
                 "kode_totp": kode_totp})
            cek("totp ora bisa dienggo maneh", kode == 401, awak)
        # Lockout: 5 gagal banjur sandi bener tetep dikunci
        korban = Klien(port)
        korban.jupuk_csrf_tamu()
        korban.njaluk("POST", "/laras/dhaftar",
                      {"jeneng": "korban", "email": "korban@contoh.id",
                       "sandi": "sandi-korban-1"})
        korban.jupuk_csrf()
        for _ in range(5):
            korban.njaluk("POST", "/laras/mlebu",
                          {"jeneng": "korban", "sandi": "kliru-terus"})
        kode, _, awak = korban.njaluk(
            "POST", "/laras/mlebu",
            {"jeneng": "korban", "sandi": "sandi-korban-1"})
        cek("lockout sandi bener ditolak", kode == 429, awak)
        # Metu + sesi cabut
        kode, _, awak = admin.njaluk("POST", "/laras/metu", {})
        cek("metu", kode == 200, awak)
        kode, _, _ = admin.njaluk("GET", "/laras/sapa")
        cek("sesi sawise metu 401", kode == 401, str(kode))
        return binari, conto, port, env
    finally:
        proses.terminate()
        try:
            proses.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proses.kill()


def uji_websocket(port, klien):
    kuki = "; ".join(f"{k}={v}" for k, v in klien.kuki.items())
    with socket.create_connection(("127.0.0.1", port), timeout=10) as s:
        kunci = base64.b64encode(os.urandom(16)).decode()
        s.sendall((f"GET /ws/siaran HTTP/1.1\r\nHost: 127.0.0.1\r\n"
                   f"Upgrade: websocket\r\nConnection: Upgrade\r\n"
                   f"Sec-WebSocket-Key: {kunci}\r\n"
                   f"Sec-WebSocket-Version: 13\r\nCookie: {kuki}\r\n\r\n").encode())
        wangsulan = s.recv(4096).decode(errors="replace")
        cek("websocket 101", "101" in wangsulan.splitlines()[0], wangsulan[:200])

        def kirim(teks):
            isi = teks.encode()
            topeng = os.urandom(4)
            sirah = bytes([0x81, 0x80 | len(isi)]) if len(isi) < 126 else \
                bytes([0x81, 0x80 | 126]) + struct.pack(">H", len(isi))
            s.sendall(sirah + topeng +
                      bytes(b ^ topeng[i % 4] for i, b in enumerate(isi)))

        # Buffer persisten: loro frame (push siaran + wangsulan
        # kasiaran) bisa teka ing siji paket TCP; tanpa buffer,
        # frame kapindho ing recv sing padha ilang lan cek
        # kasiaran gagal acak gumantung coalescing.
        sisa_buffer = bytearray()

        def waca():
            while True:
                if len(sisa_buffer) >= 2:
                    dawa = sisa_buffer[1] & 0x7F
                    wiwit = 2
                    if dawa == 126 and len(sisa_buffer) >= 4:
                        dawa = struct.unpack(
                            ">H", bytes(sisa_buffer[2:4]))[0]
                        wiwit = 4
                    elif dawa == 127 and len(sisa_buffer) >= 10:
                        dawa = struct.unpack(
                            ">Q", bytes(sisa_buffer[2:10]))[0]
                        wiwit = 10
                    if dawa < 126 or len(sisa_buffer) >= wiwit:
                        if len(sisa_buffer) >= wiwit + dawa:
                            isi = bytes(
                                sisa_buffer[wiwit:wiwit + dawa])
                            del sisa_buffer[:wiwit + dawa]
                            return isi.decode(errors="replace")
                data = s.recv(65536)
                if not data:
                    return ""
                sisa_buffer.extend(data)

        kirim(json.dumps({"kamar": "umum", "isi": "halo siaran uji"}))
        # Push v0.25.0: sambungan ing proses sing padha
        # nampa {"siaran":...} langsung tanpa polling;
        # pengirim dhewe uga kena, saliyane wangsulan
        # kasiaran. (Sambungan worker liya tetep polling.)
        kumpul = ""
        s.settimeout(5)
        try:
            while "kasiaran" not in kumpul or '"siaran"' not in kumpul:
                potongan = waca()
                if not potongan:
                    break
                kumpul += potongan
        except OSError:
            pass
        cek("websocket siaran kakirim", "kasiaran" in kumpul, kumpul[:300])
        cek("websocket push siaran", '"siaran"' in kumpul
            and "halo siaran uji" in kumpul, kumpul[:300])
        kirim(json.dumps({"jupuk": "umum", "sawise": 0}))
        cek("websocket siaran dijupuk", "halo siaran uji" in waca())
        kirim("teks polos")
        cek("websocket echo", "echo: teks polos" in waca())


def uji_worker_contoh(binari, conto, env):
    print("== worker conto ==")
    asil = lakokake(binari, ["kerja-sapisan"], conto, env, timeout=180)
    cek("worker proses kedadeyan", asil.returncode == 0,
        asil.stdout + asil.stderr)
    db = sqlite3.connect(conto / "laras.db")
    baris = db.execute(
        "SELECT COUNT(*) FROM laras_surat WHERE menyang='admin@contoh.id'"
    ).fetchone()
    cek("kedadeyan surat admin", baris and baris[0] >= 1, str(baris))
    baris = db.execute(
        "SELECT COUNT(*) FROM laras_siaran WHERE pesen LIKE '%Dewi%'"
    ).fetchone()
    cek("kedadeyan siaran", baris and baris[0] >= 1, str(baris))
    asil = lakokake(binari, ["panganggo-gawe", "operator",
                             "operator@contoh.id", "sandi-operator-1", "admin"],
                    conto, env)
    cek("perintah panganggo-gawe", asil.returncode == 0,
        asil.stdout + asil.stderr)
    asil = lakokake(binari, ["surat-pungkasan"], conto, env)
    cek("perintah surat-pungkasan", "menyang:" in asil.stdout, asil.stdout)


def uji_postgres(unit, wadah, env_unit):
    print("== postgresql ==")
    bin_wadah = None
    for calon in sorted(Path("/usr/lib/postgresql").glob("*/bin")):
        if (calon / "initdb").exists():
            bin_wadah = calon
    if bin_wadah is None and shutil.which("initdb"):
        bin_wadah = Path(shutil.which("initdb")).parent
    if bin_wadah is None:
        print("  DILEWATI postgresql: server uji ora kasedhiya")
        return
    data = wadah / "pgdata"
    sandi = secrets.token_urlsafe(24)
    berkas_sandi = wadah / "pg-sandi.txt"
    berkas_sandi.write_text(sandi)
    berkas_sandi.chmod(0o600)
    port = port_bebas()
    pangguna = None
    if os.geteuid() == 0:
        for jeneng in ("postgres", "nobody"):
            try:
                pangguna = pwd.getpwnam(jeneng)
                break
            except KeyError:
                continue
        if pangguna is None:
            print("  DILEWATI postgresql: root tanpa pangguna postgres/nobody")
            return
        for dalan in (wadah, berkas_sandi):
            os.chown(dalan, pangguna.pw_uid, pangguna.pw_gid)
    opsi = ({"user": pangguna.pw_uid, "group": pangguna.pw_gid,
             "extra_groups": []} if pangguna else {})
    asil = subprocess.run(
        [str(bin_wadah / "initdb"), "-D", str(data), "-U", "jowo",
         "--auth=scram-sha-256", f"--pwfile={berkas_sandi}"],
        capture_output=True, text=True, env=ENV, timeout=120, **opsi)
    if asil.returncode != 0:
        print("  DILEWATI postgresql: initdb gagal")
        return
    asil = subprocess.run(
        [str(bin_wadah / "pg_ctl"), "-D", str(data), "-l", str(wadah / "pg.log"),
         "-o", f"-p {port} -h 127.0.0.1 -k {wadah}", "-w", "start"],
        capture_output=True, text=True, env=ENV, timeout=120, **opsi)
    if asil.returncode != 0:
        print("  DILEWATI postgresql: pg_ctl start gagal")
        return
    try:
        dsn = f"host=127.0.0.1 port={port} dbname=postgres user=jowo password={sandi}"
        env_pg = {"LARAS_DB_JINIS": "postgres", "JOWO_DATABASE_URL": dsn,
                  "LARAS_KAHANAN": str(wadah / "pg-kahanan.json"),
                  "LARAS_DB": str(wadah / "pg-ora-dienggo.db")}
        asil = lakokake(unit, ["migrasi"], wadah, env_pg, timeout=180)
        cek("pg migrasi", asil.returncode == 0,
            (asil.stdout + asil.stderr).replace(sandi, "***"))
        asil = lakokake(unit, ["unit"], wadah, env_pg, timeout=300)
        metu = asil.stdout.replace(sandi, "***")
        print(metu)
        gagal_pg = [b for b in metu.splitlines() if b.startswith("GAGAL")]
        # Unit rerembugan SQLite ora mlaku ing mode postgres.
        cek("pg unit model/kerja", not gagal_pg and asil.returncode == 0,
            "; ".join(gagal_pg) + asil.stderr.replace(sandi, "***")[:500])
    finally:
        subprocess.run([str(bin_wadah / "pg_ctl"), "-D", str(data), "-m",
                        "immediate", "stop"], capture_output=True, env=ENV,
                       timeout=60, **opsi)


def benchmark(binari, conto, env_dhasar):
    print("== benchmark loopback (worker 4, 20 sambungan) ==")
    port = port_bebas()
    env = dict(env_dhasar, LARAS_PORT=str(port), LARAS_WORKER="4")
    proses = subprocess.Popen([str(binari)], cwd=conto, env={**ENV, **env},
                              stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL)
    try:
        ngenteni_server(port, proses)
        admin = Klien(port)
        admin.jupuk_csrf_tamu()
        admin.njaluk("POST", "/laras/mlebu",
                     {"jeneng": "admin", "sandi": "sandi-admin-contoh"})
        admin.jupuk_csrf()
        kuki = "; ".join(f"{k}={v}" for k, v in admin.kuki.items())

        def waca_wangsulan(soket, sisa):
            while b"\r\n\r\n" not in sisa:
                data = soket.recv(65536)
                if not data:
                    raise OSError("sambungan tutup")
                sisa += data
            sirah, sisa = sisa.split(b"\r\n\r\n", 1)
            dawa = 0
            chunked = False
            for baris in sirah.split(b"\r\n")[1:]:
                if b":" in baris:
                    kunci_h, nilai_h = baris.split(b":", 1)
                    kunci_h = kunci_h.strip().lower()
                    nilai_h = nilai_h.strip()
                    if kunci_h == b"content-length":
                        dawa = int(nilai_h)
                    if kunci_h == b"transfer-encoding" and b"chunked" in nilai_h.lower():
                        chunked = True
            if chunked:
                while True:
                    while b"\r\n" not in sisa:
                        data = soket.recv(65536)
                        if not data:
                            raise OSError("sambungan tutup")
                        sisa += data
                    ukuran_teks, sisa = sisa.split(b"\r\n", 1)
                    ukuran = int(ukuran_teks.split(b";")[0], 16)
                    if ukuran == 0:
                        while not sisa.startswith(b"\r\n"):
                            if b"\r\n" in sisa:
                                _, sisa = sisa.split(b"\r\n", 1)
                            else:
                                data = soket.recv(65536)
                                if not data:
                                    break
                                sisa += data
                        return sisa[2:] if sisa.startswith(b"\r\n") else sisa
                    while len(sisa) < ukuran + 2:
                        data = soket.recv(65536)
                        if not data:
                            raise OSError("sambungan tutup")
                        sisa += data
                    sisa = sisa[ukuran + 2:]
            while len(sisa) < dawa:
                data = soket.recv(65536)
                if not data:
                    raise OSError("sambungan tutup")
                sisa += data
            return sisa[dawa:]

        def beban(jeneng, gawe_panjaluk, suwene=4.0, panas=1.0):
            # Klien soket mentah supaya GIL klien ora dadi wates;
            # panas ora diitung.
            wektu_kabeh = []
            kunci = threading.Lock()
            wiwit_ukur = time.time() + panas
            mandheg = wiwit_ukur + suwene

            def utas(nomer):
                soket = socket.create_connection(("127.0.0.1", port),
                                                 timeout=15)
                sisa = b""
                lokal = []
                cacah = 0
                while time.time() < mandheg:
                    panjaluk = gawe_panjaluk(nomer, cacah)
                    wiwit = time.perf_counter()
                    try:
                        soket.sendall(panjaluk)
                        sisa = waca_wangsulan(soket, sisa)
                    except (OSError, ValueError):
                        try:
                            soket.close()
                        except OSError:
                            pass
                        soket = socket.create_connection(
                            ("127.0.0.1", port), timeout=15)
                        sisa = b""
                        continue
                    if time.time() >= wiwit_ukur:
                        lokal.append((time.perf_counter() - wiwit) * 1000)
                    cacah += 1
                soket.close()
                with kunci:
                    wektu_kabeh.extend(lokal)

            utas_kabeh = [threading.Thread(target=utas, args=(i,))
                          for i in range(20)]
            for t in utas_kabeh:
                t.start()
            for t in utas_kabeh:
                t.join()
            wektu_kabeh.sort()
            cacah = len(wektu_kabeh)
            p50 = wektu_kabeh[cacah // 2] if cacah else 0
            p95 = wektu_kabeh[min(cacah - 1, int(cacah * 0.95))] if cacah else 0
            rps = cacah / suwene if suwene else 0
            print(f"  {jeneng}: {cacah} panjaluk, {rps:.0f} rps, "
                  f"p50 {p50:.2f} ms, p95 {p95:.2f} ms")
            cek(f"benchmark {jeneng} mlaku", cacah > 100, str(cacah))
            return rps, p50, p95

        beban("halo JSON tamu", lambda n, c:
              b"GET /api/halo HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
        beban("info cache", lambda n, c:
              b"GET /api/info HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
        beban("CRUD waca karyawan", lambda n, c: (
            f"GET /api/karyawan/1 HTTP/1.1\r\nHost: 127.0.0.1\r\n"
            f"Cookie: {kuki}\r\n\r\n").encode())

        def gawe_karyawan(n, c):
            awak = json.dumps(
                {"jeneng": f"Beban {n}-{c}",
                 "email": f"beban-{n}-{c}-{time.time_ns()}@contoh.id",
                 "departemen_id": 1}).encode()
            return (f"POST /api/karyawan HTTP/1.1\r\nHost: 127.0.0.1\r\n"
                    f"Cookie: {kuki}\r\nContent-Type: application/json\r\n"
                    f"X-Tandha-CSRF: {admin.csrf}\r\n"
                    f"Content-Length: {len(awak)}\r\n\r\n").encode() + awak

        beban("CRUD gawe karyawan", gawe_karyawan)
    finally:
        proses.terminate()
        try:
            proses.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proses.kill()


def main():
    if not JOWO.exists():
        print(f"jowo ora ketemu: {JOWO}")
        return 1
    with tempfile.TemporaryDirectory(prefix="laras-e2e-") as sementara:
        wadah = Path(sementara)
        unit, env_unit = uji_unit(wadah)
        uji_surat_http(unit, wadah, env_unit)
        binari, conto, port, env = uji_contoh(wadah)
        # Pembantu uji saka program Jowo menyang server conto sing
        # diuripake maneh sedhela.
        proses = subprocess.Popen([str(binari)], cwd=conto,
                                  env={**ENV, **env},
                                  stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, text=True)
        try:
            ngenteni_server(port, proses)
            asil = lakokake(unit, ["uji-helper", str(port)], wadah, env_unit)
            cek("pembantu uji panjaluk", asil.returncode == 0,
                asil.stdout + asil.stderr)
        finally:
            proses.terminate()
            proses.wait(timeout=10)
        uji_worker_contoh(binari, conto, env)
        uji_postgres(unit, wadah, env_unit)
        benchmark(binari, conto, env)
    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("GAGAL:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
