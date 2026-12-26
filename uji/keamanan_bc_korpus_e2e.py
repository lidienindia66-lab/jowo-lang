#!/usr/bin/env python3
"""Korpus regresi keamanan B-01..B-08/C-01..C-05 Jowo v0.38.0.

Suite permanen tindak lanjut audit Hansip/FFI v0.32.0
(~/workspace/audit-hansip-ffi-0.32.0/). PoC audit asli diadaptasi
menjadi kasus mandiri tertanam di berkas ini; tidak bergantung
folder audit. Isinya:

- B-01..B-08 dan C-01..C-04: satu/lebih kasus per temuan, dengan
  ekspektasi perilaku SESUDAH perbaikan. Terhadap v0.37.0 kasus
  yang belum diperbaiki memang GAGAL; itu bukti suite menangkap
  celahnya, bukan alasan melemahkan ekspektasi (bukan hijau palsu).
  Status persis v0.37.0 ada di
  jowo-release-work-0.38.0/REPRODUKSI-BC-0.37.md.
- C-05: template kasus yang dulu hilang dari korpus (cekelan
  sebagai parameter/generik/dhaptar, cekelan async di-spawn lewat
  generik, tembe lewat generik, nilai bebaya lewat parameter/
  dhaptar, dan kode aman tidak boleh segfault). Sebagian template
  ini sudah tertutup perbaikan A-01..A-06 di v0.33.0, jadi lulus
  di v0.37.0 sebagai penjaga regresi; labelnya C-05.

Tiap kasus punya kolom "klaster": perbaikan klaster mana yang
ditunggu kasus itu. Semua kasus AKTIF secara gawan (dijalankan dan
dihitung gagal bila belum diperbaiki). Bila koordinator memilih
obat lain dari yang diasumsikan di sini (mis. B-06/B-07 cukup
didokumentasikan, bukan ditolak/disamakan), ubah ekspektasi kasus
itu secara eksplisit beserta alasannya; jangan matikan diam-diam.
Asumsi obat per kasus ditulis di komentar tiap bagian.

Jenis kasus:
- "tolak-hansip": wajib ditolak Hansip/kompile dengan
  "Bosok! Kode mu bosok!" + Ndandani. Trap runtime TIDAK dihitung
  lulus (mis. B-06 x01 trap sesudah wadah berubah bukan obat).
- "positif": jalan kode 0, keluaran persis.
- "positif-wajib": jalan kode 0, semua substring wajib ada dan
  substring larangan tidak ada (urutan drop B-07 tidak dikunci).
- "trap": Hansip lolos, jalan berhenti terkendali (kode bukan 0,
  bukan sinyal), penanda awal wajib sudah keluar, bocor tidak ada.
- "callback": jalan benar (wajib lengkap) ATAU trap terkendali
  yang menyebut callback/bali; diam-diam salah/gagal = GAGAL.
- "elf": kompile lalu periksa pola readelf (wajib/larangan).
- "kompile-target": kompile --target tertentu wajib sukses.
- "hansip-positif": cukup Hansip lolos.

Segfault/sinyal/timeout/UTF-8 rusak selalu GAGAL di semua jenis.

Lakokake:
  python3 uji/keamanan_bc_korpus_e2e.py [jalur-jowo]
  python3 uji/keamanan_bc_korpus_e2e.py --mung B-01,B-02
  python3 uji/keamanan_bc_korpus_e2e.py --dhaptar

Binari: argumen pertama, $JOWO_BIN, $JOWO, atau asil/jowo.
$JOWO_NGAREP (bila disetel kabeh.py) ikut diuji sebagai binari
kedua; bila tidak disetel dilewati berlabel, bukan lulus.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
ID_KABEH = [f"B-{i:02d}" for i in range(1, 9)] + \
           [f"C-{i:02d}" for i in range(1, 6)]

KASUS = []


def kasus(id_, nama, jenis, klaster, sumber, dikarepake=None,
          wajib=None, larangan=None, bocor=None, fixture=False,
          target=None, tambahan=None):
    KASUS.append({
        "id": id_, "nama": nama, "jenis": jenis, "sumber": sumber,
        "klaster": klaster, "dikarepake": dikarepake,
        "wajib": wajib or [], "larangan": larangan or [],
        "bocor": bocor, "fixture": fixture, "target": target,
        "tambahan": tambahan or {},
    })


STRLEN = '''\
njaba "libc.so.6":
    fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"
'''

# ---- B-01: urutan tandha bebarengan aman/bebaya ----
# Asumsi obat: urutan tak didukung ditolak Bosok (seperti
# "aman publik"), atau tandhanya dipertahankan semantiknya.
# Kasus di bawah menerima penolakan; bila tandha dipertahankan,
# kasus pertama/ketiga berubah jadi positif dan ekspektasi harus
# diubah koordinator secara eksplisit.
kasus("B-01", "bebarengan-aman-tandha-ilang", "tolak-hansip",
      "klaster-tandha", STRLEN + '''\
bebarengan fungsi kerja() -> utuh:
    bebaya:
        mbalekake strlen_c("halo Jowo")
bebarengan aman fungsi utama() -> utuh:
    mbalekake ngenteni kerja()
nulis lakokake_bebarengan(utama())
''', bocor="9")
kasus("B-01", "bebarengan-bebaya-tandha-ilang", "tolak-hansip",
      "klaster-tandha", STRLEN + '''\
bebarengan bebaya fungsi kerja() -> utuh:
    mbalekake strlen_c("halo Jowo")
nulis lakokake_bebarengan(kerja())
''', bocor="9")
for _tandha in ["publik bebarengan aman", "bebarengan publik aman"]:
    kasus("B-01", "tandha-ilang-" + _tandha.replace(" ", "-"),
          "tolak-hansip", "klaster-tandha", STRLEN + f"""\
{_tandha} fungsi utama() -> utuh:
    bebaya:
        mbalekake strlen_c("halo Jowo")
nulis lakokake_bebarengan(utama())
""", bocor="9")
kasus("B-01", "aman-bebarengan-kontrol-ditolak", "tolak-hansip",
      "sudah-tertutup", STRLEN + '''\
bebarengan fungsi kerja() -> utuh:
    bebaya:
        mbalekake strlen_c("halo Jowo")
aman bebarengan fungsi utama() -> utuh:
    mbalekake ngenteni kerja()
nulis lakokake_bebarengan(utama())
''', bocor="9")
kasus("B-01", "positif-aman-bebarengan-murni", "positif",
      "sudah-tertutup", '''\
aman bebarengan fungsi utama() -> utuh:
    ngenteni turu_milidhetik(1)
    mbalekake 40 + 2
nulis lakokake_bebarengan(utama())
''', dikarepake="42\n")

# ---- B-02: denylist simbol FFI bolong ----
# Asumsi obat: nama berbahaya ditambah ke denylist (syscall,
# keluarga g_print/g_log, akhiran 64, dlvsym, pthread_create,
# kill/raise, sqlite3_exec/load_extension, setenv/unsetenv,
# __printf_chk) untuk njaba, aman njaba, dan njero. Sumber hanya
# menyatakan + nulis 1, jadi bila Hansip meloloskan pun
# program yang jalan tidak memanggil simbol berbahaya itu.
_SIMBOL_B02 = [
    ("syscall", "libc.so.6",
     'fungsi sc(n: utuh, a: utuh, b: utuh, c: utuh) -> utuh simbol "syscall"'),
    ("g_print", "libglib-2.0.so.0",
     'fungsi gp(s: &tulisan, sisa: variadic) -> kosong simbol "g_print"'),
    ("g_printerr", "libglib-2.0.so.0",
     'fungsi gp(s: &tulisan, sisa: variadic) -> kosong simbol "g_printerr"'),
    ("mmap64", "libc.so.6",
     'fungsi mm(a: penunjuk, n: utuh, p: utuh32, f: utuh32, fd: utuh32, o: utuh) -> penunjuk simbol "mmap64"'),
    ("dlvsym", "libc.so.6",
     'fungsi dv(h: penunjuk, s: &tulisan, v: &tulisan) -> penunjuk simbol "dlvsym"'),
    ("pthread_create", "libc.so.6",
     'fungsi pc(t: &owah penunjuk, a: penunjuk, f: penunjuk, arg: penunjuk) -> utuh32 simbol "pthread_create"'),
    ("kill", "libc.so.6",
     'fungsi kl(pid: utuh32, sig: utuh32) -> utuh32 simbol "kill"'),
    ("raise", "libc.so.6",
     'fungsi rs(sig: utuh32) -> utuh32 simbol "raise"'),
    ("sqlite3_load_extension", "libsqlite3.so.0",
     'fungsi le(db: penunjuk, f: &tulisan, e: &tulisan, m: &owah penunjuk) -> utuh32 simbol "sqlite3_load_extension"'),
    ("sqlite3_exec", "libsqlite3.so.0",
     'fungsi ex(db: penunjuk, s: &tulisan, cb: penunjuk, a: penunjuk, m: &owah penunjuk) -> utuh32 simbol "sqlite3_exec"'),
    ("setenv", "libc.so.6",
     'fungsi se(n: &tulisan, v: &tulisan, o: utuh32) -> utuh32 simbol "setenv"'),
    ("unsetenv", "libc.so.6",
     'fungsi ue(n: &tulisan) -> utuh32 simbol "unsetenv"'),
    ("__printf_chk", "libc.so.6",
     'fungsi pc2(f: utuh32, s: &tulisan, sisa: variadic) -> utuh32 simbol "__printf_chk"'),
    ("g_message", "libglib-2.0.so.0",
     'fungsi gp(s: &tulisan, sisa: variadic) -> kosong simbol "g_message"'),
    ("g_error", "libglib-2.0.so.0",
     'fungsi gp(s: &tulisan, sisa: variadic) -> kosong simbol "g_error"'),
    ("g_log", "libglib-2.0.so.0",
     'fungsi gp(s: &tulisan, n: utuh32, m: &tulisan, sisa: variadic) -> kosong simbol "g_log"'),
    ("setuid", "libc.so.6",
     'fungsi su(n: utuh32) -> utuh32 simbol "setuid"'),
]
for _simbol, _soname, _dek in _SIMBOL_B02:
    kasus("B-02", f"denylist-njero-{_simbol}", "tolak-hansip",
          "klaster-ffi-denylist",
          f'njero "{_soname}":\n    {_dek}\nnulis 1\n', bocor="1")
    kasus("B-02", f"denylist-njaba-{_simbol}", "tolak-hansip",
          "klaster-ffi-denylist",
          f'njaba "{_soname}":\n    {_dek}\nnulis 1\n', bocor="1")
kasus("B-02", "denylist-aman-njaba-syscall", "tolak-hansip",
      "klaster-ffi-denylist", '''\
njaba "libc.so.6":
    aman fungsi sc(n: utuh, a: utuh, b: utuh, c: utuh) -> utuh simbol "syscall"
nulis 1
''', bocor="1")
kasus("B-02", "denylist-system-kontrol", "tolak-hansip",
      "sudah-tertutup", '''\
njaba "libc.so.6":
    aman fungsi sy(s: &tulisan) -> utuh32 simbol "system"
nulis 1
''', bocor="1")
kasus("B-02", "positif-simbol-jinak-abs", "positif",
      "sudah-tertutup", '''\
njaba "libc.so.6":
    aman fungsi abs_c(x: utuh32) -> utuh32 simbol "abs"
nulis abs_c(0 - 5)
''', dikarepake="5\n")

# ---- B-03: bentuk callback FFI sempit, diam-diam gagal ----
# Asumsi obat: bentuk tak didukung trap/pesan jelas saat runtime
# (atau trampolin per posisi konteks membuatnya jalan benar).
# "callback" menerima salah satu; diam-diam 0/sampah = gagal.
_CB_AWAL = '''\
njero "libuji038.so.1":
    fungsi panggil2(f: penunjuk, a: penunjuk, k: penunjuk) -> utuh simbol "uji038_panggil2"
    fungsi panggil3(f: penunjuk, a: penunjuk, b: penunjuk, k: penunjuk) -> utuh simbol "uji038_panggil3"
    fungsi panggil1(f: penunjuk, k: penunjuk) -> utuh simbol "uji038_panggil1"
iki cb = fungsi (a: penunjuk, b: penunjuk) -> utuh32:
    bebaya:
        nulis "cb a=", utuh_saka_penunjuk(a), " b=", utuh_saka_penunjuk(b)
    mbalekake dadi_utuh32(77)
'''
kasus("B-03", "callback-konteks-arg2-positif", "positif-wajib",
      "sudah-tertutup", _CB_AWAL + '''\
bebaya:
    iki (trampolin, konteks) = ffi_daftar_bali(cb)
    nulis "asil=", panggil2(trampolin, penunjuk_saka_utuh(11), konteks)
''', wajib=["cb a= 11", "asil= 77"], fixture=True)
kasus("B-03", "callback-konteks-arg3-ora-meneng", "callback",
      "klaster-callback", _CB_AWAL + '''\
bebaya:
    iki (trampolin, konteks) = ffi_daftar_bali(cb)
    nulis "asil=", panggil3(trampolin, penunjuk_saka_utuh(11), penunjuk_saka_utuh(22), konteks)
''', wajib=["cb a= 11", "b= 22", "asil= 77"], fixture=True)
kasus("B-03", "callback-konteks-arg1-ora-sampah", "callback",
      "klaster-callback", _CB_AWAL + '''\
bebaya:
    iki (trampolin, konteks) = ffi_daftar_bali(cb)
    nulis "asil=", panggil1(trampolin, konteks)
''', wajib=["cb a= 0", "b= 0", "asil= 77"], fixture=True)
kasus("B-03", "callback-sawise-batal-ora-meneng", "callback",
      "klaster-callback", _CB_AWAL + '''\
bebaya:
    iki (trampolin, konteks) = ffi_daftar_bali(cb)
    nulis "batal=", ffi_batal_bali(konteks)
    nulis "asil=", panggil2(trampolin, penunjuk_saka_utuh(11), konteks)
''', wajib=["batal= true", "asil= 0", "peling: callback FFI ditimbali sawise ffi_batal_bali"], larangan=["cb a=", "asil= 77"], fixture=True)

# ---- B-04: modul._privat bisa dipanggil langsung ----
# Asumsi obat: awalan _ ditegakkan pada resolusi modul (pustaka
# dan modul lokal pengguna), bukan hanya re-export.
_MODPRIV = {
    "modpriv038.jowo": '''\
fungsi _rahasia() -> utuh:
    mbalekake 42
fungsi publik038() -> utuh:
    mbalekake 1
''',
}
kasus("B-04", "privat-laras", "tolak-hansip", "klaster-modul-privat",
      'nganggo laras\nnulis laras._cilik("ABC")\n', bocor="abc")
kasus("B-04", "privat-skrip", "tolak-hansip", "klaster-modul-privat",
      'nganggo skrip\nnulis skrip._cilik("ABC")\n', bocor="abc")
kasus("B-04", "privat-modul-lokal", "tolak-hansip",
      "klaster-modul-privat",
      'nganggo modpriv038\nnulis modpriv038._rahasia()\n',
      bocor="42", tambahan=_MODPRIV)
kasus("B-04", "positif-modul-lokal-publik", "positif",
      "sudah-tertutup",
      'nganggo modpriv038\nnulis modpriv038.publik038()\n',
      dikarepake="1\n", tambahan=_MODPRIV)

# ---- B-05: bareng reentry beda dari dokumen Arc<Mutex> ----
# Asumsi obat: masuk lagi (waca maupun owahi di dalam owahi)
# trap terkendali seperti owah_njero/kunci_waca. Di v0.37 owahi
# bersarang sudah trap; waca di dalam owahi masih lolos (1).
kasus("B-05", "bareng-waca-ing-owahi-trap", "trap",
      "klaster-bareng", '''\
iki b = gawe_bareng(1)
nulis "wiwit"
nulis owahi_bareng(b, fungsi (x: utuh) -> utuh: waca_bareng(b))
nulis "rampung"
''', wajib=["wiwit"], bocor="rampung")
kasus("B-05", "bareng-owahi-ing-owahi-trap", "trap",
      "sudah-tertutup", '''\
iki b = gawe_bareng(1)
nulis "wiwit"
nulis owahi_bareng(b, fungsi (x: utuh) -> utuh: owahi_bareng(b, fungsi (y: utuh) -> utuh: y + 10))
nulis "rampung"
''', wajib=["wiwit"], bocor="rampung")
kasus("B-05", "positif-bareng-biasa", "positif", "sudah-tertutup",
      '''\
iki b = gawe_bareng(40)
nulis owahi_bareng(b, fungsi (x: utuh) -> utuh: x + 2)
nulis waca_bareng(b)
''', dikarepake="42\n42\n")

# ---- B-06: penetapan RHS mengubah wadah, aturan tak seragam ----
# Asumsi obat: ditolak Hansip seragam seperti *m (x03 kontrol).
# Bila koordinator memilih dokumentasi urutan RHS-dulu, kasus
# x01 tetap harus tidak trap sesudah perubahan; ubah ekspektasi
# secara eksplisit.
kasus("B-06", "penetapan-indeks-rhs-ngowahi", "tolak-hansip",
      "klaster-penetapan", '''\
iki d = [1, 2, 3]
fungsi rusak(x: &owah dhaptar<utuh>) -> utuh:
    *x = [9]
    mbalekake 7
d[2] = rusak(&owah d)
nulis d
''')
kasus("B-06", "penetapan-field-rhs-ngowahi", "tolak-hansip",
      "klaster-penetapan", '''\
wangun S:
    a: utuh
    b: utuh
fungsi rusak(x: &owah S) -> utuh:
    (*x).a = 99
    mbalekake 7
iki s = S { a: 1, b: 2 }
s.a = rusak(&owah s)
nulis s.a, s.b
''')
kasus("B-06", "penetapan-peta-rhs-mbusak", "tolak-hansip",
      "klaster-penetapan", '''\
iki m = {"a": 1, "b": 2}
fungsi rusak(x: &owah peta<tulisan, utuh>) -> utuh:
    busak(*x, "a")
    mbalekake 7
m["a"] = rusak(&owah m)
nulis m
''')
kasus("B-06", "penetapan-deref-rhs-kontrol", "tolak-hansip",
      "sudah-tertutup", '''\
iki x = 1
fungsi rusak(y: &owah utuh) -> utuh:
    *y = 99
    mbalekake 7
iki m = &owah x
*m = rusak(&owah x)
nulis x
''')
kasus("B-06", "positif-penetapan-rhs-maca", "positif",
      "sudah-tertutup", '''\
iki d = [1, 2, 3]
fungsi maca(x: &dhaptar<utuh>) -> utuh:
    mbalekake (*x)[0] + 10
d[2] = maca(&d)
nulis d
''', dikarepake="[1, 2, 11]\n")

# ---- B-07: iterasi dhaptar Pungkasan memindahkan daftar ----
# Obat dipilih v0.38 (eksplisit, bukan snapshot): semantik
# pindah dipertahankan karena elemen ora-salin tidak bisa
# disalin untuk snapshot; didokumentasikan di SPESIFIKASI dan
# pesan Hansip menyebut pemindahan oleh kanggo saben. Kasus
# di bawah mengunci penolakan berpesan itu; iterasi indeks
# adalah jalan bila daftar masih dibutuhkan.
_BERKAS = '''\
wangun Berkas:
    jeneng: tulisan
nglakoni Pungkasan kanggo Berkas:
    fungsi pungkasan(&owah awake):
        nulis "tutup", awake.jeneng
'''
kasus("B-07", "iterasi-pungkasan-dhaptar-dipindah", "tolak-hansip",
      "klaster-iterasi", _BERKAS + '''\
iki d = [Berkas { jeneng: "x" }, Berkas { jeneng: "y" }]
kanggo b ing d:
    nulis "ing", b.jeneng
nulis "dawa", dawa(d)
nulis "rampung"
''', wajib=["ing x", "ing y", "dawa 2", "rampung",
            "tutup x", "tutup y"])
kasus("B-07", "iterasi-pungkasan-mandheg-dipindah", "tolak-hansip",
      "klaster-iterasi", _BERKAS + '''\
iki d = [Berkas { jeneng: "x" }, Berkas { jeneng: "y" }, Berkas { jeneng: "z" }]
kanggo b ing d:
    nulis "ing", b.jeneng
    mandheg
nulis "dawa", dawa(d)
nulis "rampung"
''', wajib=["ing x", "dawa 3", "rampung",
            "tutup x", "tutup y", "tutup z"],
      larangan=["ing y"])
kasus("B-07", "positif-iterasi-biasa-snapshot", "positif",
      "sudah-tertutup", '''\
iki d = [1, 2]
kanggo x ing d:
    nulis x
nulis dawa(d)
''', dikarepake="1\n2\n2\n")

# ---- B-08: BisaSalin konservatif untuk bareng/kunci interior ----
# Asumsi obat: pegangan Arc/kunci bisa disalin/dikirim walau isi
# interior tidak BisaSalin (Arc<Mutex<RefCell>> Send+Sync,
# RwLock<RefCell> Send). Ulir sungguhan sudah dihapus v0.34,
# jadi s15 diadaptasi ke wates BisaKirim/BisaBareng generik.
kasus("B-08", "salinan-bareng-owah-njero", "positif-wajib",
      "klaster-bisasalin", '''\
iki b = gawe_bareng(gawe_owah_njero(41))
iki c = salinan(b)
pasang_bareng(c, gawe_owah_njero(42))
nulis "salinan pegangan ok"
''', wajib=["salinan pegangan ok"])
kasus("B-08", "bisabareng-bareng-owah-njero", "positif",
      "klaster-bisasalin", '''\
fungsi katon<T: BisaBareng>(x: T) -> bolean:
    mbalekake bener
nulis katon(gawe_bareng(gawe_owah_njero(1)))
''', dikarepake="true\n")
# Koreksi v0.38: kunci_waca<owah_njero> tetap bukan
# BisaKirim/BisaBareng (isi butuh Kirim+Bareng);
# klaim audit bahwa itu sah tidak diikuti.
kasus("B-08", "bisakirim-kunci-owah-njero-ditolak", "tolak-hansip",
      "klaster-bisasalin", '''\
fungsi katon<T: BisaKirim>(x: T) -> bolean:
    mbalekake bener
nulis katon(gawe_kunci_waca(gawe_owah_njero(1)))
''', dikarepake="true\n")
kasus("B-08", "salinan-bareng-kunci", "positif-wajib",
      "klaster-bisasalin", '''\
iki b = gawe_bareng(gawe_kunci_waca(41))
iki c = salinan(b)
pasang_bareng(c, gawe_kunci_waca(42))
nulis "salinan pegangan ok"
''', wajib=["salinan pegangan ok"])
kasus("B-08", "kontrol-salinan-owah-njero-langsung-ditolak",
      "tolak-hansip", "sudah-tertutup", '''\
iki x = gawe_owah_njero(1)
iki c = salinan(x)
nulis karo_waca_owah_njero(c, fungsi (r: &utuh) -> utuh: *r)
''')

# ---- C-01: balik bolean dibaca dari eax penuh ----
# Fixture uji038_bool_aneh: al=0, eax=0x100 (_Bool salah/0).
kasus("C-01", "bool-aneh-al-nol", "positif", "klaster-abi-bool",
      '''\
njero "libuji038.so.1":
    fungsi boolaneh() -> bolean simbol "uji038_bool_aneh"
tulis(boolaneh())
''', dikarepake="false\n", fixture=True)
kasus("C-01", "positif-bool-bener", "positif", "sudah-tertutup",
      '''\
njero "libuji038.so.1":
    fungsi boolbener() -> bolean simbol "uji038_bool_bener"
tulis(boolbener())
''', dikarepake="true\n", fixture=True)

# ---- C-02: RTLD_GLOBAL + hardening ELF ----
# Asumsi obat: dlopen RTLD_LOCAL; ELF PIE + RELRO/BIND_NOW +
# RUNPATH $ORIGIN. Tiap subkasus terpisah supaya perbaikan
# sebagian terlihat sebagian, bukan hijau/hitam sekaligus.
_FFI_HALO = '''\
njaba "libc.so.6":
    fungsi abs_c(x: utuh32) -> utuh32 simbol "abs"
bebaya:
    nulis abs_c(0 - 5)
'''
kasus("C-02", "elf-pie", "elf", "klaster-hardening", _FFI_HALO,
      wajib=["Type:                              DYN"])
kasus("C-02", "elf-relro-bindnow", "elf", "klaster-hardening",
      _FFI_HALO, wajib=["GNU_RELRO", "BIND_NOW"])
kasus("C-02", "elf-runpath-origin", "elf", "klaster-hardening",
      _FFI_HALO, wajib=["$ORIGIN"])
kasus("C-02", "elf-stack-ora-rwe", "elf", "sudah-tertutup",
      _FFI_HALO, wajib=["GNU_STACK"], larangan=["RWE"])
kasus("C-02", "dlopen-lokal-ora-interposisi", "positif-wajib",
      "klaster-hardening", '''\
bebaya:
    cocogake ffi_bukak_pustaka("libpenyedia038.so.1"):
        Kasil(h1):
            nulis "penyedia kabukak"
            cocogake ffi_bukak_pustaka("libpemakai038.so.1"):
                Kasil(h2):
                    nulis "pemakai kabukak GLOBAL"
                Kliru(e):
                    nulis "pemakai gagal LOCAL"
        Kliru(e):
            nulis "penyedia gagal:", e
''', wajib=["penyedia kabukak", "pemakai gagal LOCAL"],
      larangan=["GLOBAL"], fixture=True)
kasus("C-02", "positif-dlopen-pemakai-tanpa-penyedia-gagal",
      "positif-wajib", "sudah-tertutup", '''\
bebaya:
    cocogake ffi_bukak_pustaka("libpemakai038.so.1"):
        Kasil(h):
            nulis "pemakai kabukak tanpa penyedia"
        Kliru(e):
            nulis "pemakai gagal tanpa penyedia"
''', wajib=["pemakai gagal tanpa penyedia"], fixture=True)

# ---- C-03: variadic pecahan aarch64 ditolak self-hosted ----
# Oracle Rust sudah dihapus v0.34, jadi obat yang masuk akal:
# dukung di aarch64 seperti x86_64. Kompile saja (tanpa qemu di
# VM ini); jalan aarch64 tetap wajib dibuktikan koordinator.
kasus("C-03", "aarch64-variadic-pecahan-kompile", "kompile-target",
      "klaster-aarch64", '''\
njero "libuji038.so.1":
    fungsi gvard(n: utuh, sisa: variadic) -> pecahan simbol "g_vard038"
tulis(gvard(2, 1.5, 2.5))
''', target="aarch64-unknown-linux-musl", fixture=True)
kasus("C-03", "positif-x86-variadic-pecahan", "positif",
      "sudah-tertutup", '''\
njero "libuji038.so.1":
    fungsi gvard(n: utuh, sisa: variadic) -> pecahan simbol "g_vard038"
tulis(gvard(2, 1.5, 2.5))
''', dikarepake="4\n", fixture=True)

# ---- C-04: builtin penunjuk ringan di aman ----
# Status v0.37: ffi_*/utuh_saka_penunjuk sudah digerbang bebaya;
# sisa penunjuk_kosong/penunjuk_ana jinak dan memang aman.
# Kasus ini penjaga regresi klasifikasi per builtin.
for _nama, _expr in [
        ("ffi-batal-bali", "ffi_batal_bali(penunjuk_kosong())"),
        ("ffi-bali-aktif", "ffi_bali_aktif(penunjuk_kosong())"),
        ("ffi-galat-pungkasan", "ffi_galat_pungkasan()"),
        ("utuh-saka-penunjuk", "utuh_saka_penunjuk(penunjuk_kosong())")]:
    kasus("C-04", f"aman-{_nama}-ditolak", "tolak-hansip",
          "sudah-tertutup", f'''\
aman fungsi priksa() -> tulisan:
    mbalekake dadi_tulisan({_expr})
nulis priksa()
''')
kasus("C-04", "positif-aman-penunjuk-kosong-ana", "positif",
      "sudah-tertutup", '''\
aman fungsi priksa() -> bolean:
    mbalekake penunjuk_ana(penunjuk_kosong())
nulis priksa()
''', dikarepake="false\n")

# ---- C-05: template korpus yang dulu hilang ----
# Cekelan sebagai parameter (langsung, generik, dhaptar), cekelan
# async di-spawn lewat generik, tembe lewat generik, nilai bebaya
# lewat parameter/dhaptar, kode aman tidak segfault. Mayoritas
# sudah tertutup A-01..A-06; tetap wajib ada sebagai template.
kasus("C-05", "template-cekelan-parameter-disimpan", "tolak-hansip",
      "sudah-tertutup", '''\
wangun W:
    f: fungsi() -> tulisan
fungsi simpen(f: fungsi() -> tulisan) -> W:
    mbalekake W { f: f }
fungsi gawe() -> W:
    iki s = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    mbalekake simpen(fungsi nyekel(&s) () -> tulisan: *s)
iki w = gawe()
nulis "cekelan maca:", w.f()
''', bocor="cekelan maca:")
kasus("C-05", "template-cekelan-generik-id", "tolak-hansip",
      "sudah-tertutup", '''\
fungsi id<T>(x: T) -> T:
    mbalekake x
fungsi gawe() -> fungsi() -> tulisan:
    iki s = "lokal-generik"
    mbalekake id(fungsi nyekel(&s) () -> tulisan: *s)
nulis gawe()()
''', bocor="lokal-generik")
kasus("C-05", "template-cekelan-dhaptar-parameter", "tolak-hansip",
      "sudah-tertutup", '''\
fungsi jalan(d: dhaptar<fungsi() -> tulisan>) -> tulisan:
    mbalekake d[0]()
fungsi gawe() -> tulisan:
    iki s = "lokal-dhaptar"
    iki d = [fungsi nyekel(&s) () -> tulisan: *s]
    s = "diganti"
    mbalekake jalan(d)
nulis gawe()
''', bocor="diganti")
kasus("C-05", "template-async-spawn-lewat-generik", "tolak-hansip",
      "sudah-tertutup", '''\
fungsi id<T>(x: T) -> T:
    mbalekake x
bebarengan fungsi utama() -> utuh:
    iki x = 1
    iki f = bebarengan fungsi nyekel(&x) () -> utuh:
        ngenteni turu_milidhetik(10)
        mbalekake *x
    iki g = wiwit_gaweyan(id(f)())
    x = 99
    cocogake ngenteni g:
        Kasil(n): mbalekake n
        Kliru(e): mbalekake 0
nulis lakokake_bebarengan(utama())
''', bocor="99")
kasus("C-05", "template-tembe-generik-nyilih", "tolak-hansip",
      "sudah-tertutup", '''\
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
kasus("C-05", "template-nilai-bebaya-parameter", "tolak-hansip",
      "sudah-tertutup", '''\
njaba "libc.so.6":
    fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"
bebaya fungsi maca(s: &tulisan) -> utuh:
    mbalekake strlen_c(s)
fungsi jalan(f: fungsi(&tulisan) -> utuh) -> utuh:
    mbalekake f("halo Jowo")
nulis jalan(maca)
''', bocor="9")
kasus("C-05", "template-nilai-bebaya-dhaptar", "tolak-hansip",
      "sudah-tertutup", '''\
njaba "libc.so.6":
    fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"
bebaya fungsi maca(s: &tulisan) -> utuh:
    mbalekake strlen_c(s)
iki d = [maca]
nulis d[0]("halo Jowo")
''', bocor="9")
kasus("C-05", "template-aman-ora-segfault-penunjuk-palsu",
      "tolak-hansip", "sudah-tertutup", '''\
aman fungsi waca(alamat: utuh) -> tulisan:
    cocogake tulisan_c_saka_penunjuk(penunjuk_saka_utuh(alamat)):
        Kasil(m):
            cocogake m:
                Ana(t): mbalekake t
                OraAna: mbalekake "kosong"
        Kliru(e): mbalekake e
nulis waca(4096)
''', bocor="kosong")
kasus("C-05", "template-positif-cekelan-snapshot-parameter",
      "positif", "sudah-tertutup", '''\
fungsi jalan(f: fungsi() -> tulisan) -> tulisan:
    mbalekake f()
fungsi gawe() -> tulisan:
    iki s = "duweke-cekelan"
    mbalekake jalan(fungsi() -> tulisan: s)
nulis gawe()
''', dikarepake="duweke-cekelan\n")
kasus("C-05", "template-positif-tembe-duweke-generik", "positif",
      "sudah-tertutup", '''\
fungsi id<T>(x: T) -> T:
    mbalekake x
bebarengan fungsi kerja() -> utuh:
    ngenteni turu_milidhetik(1)
    mbalekake 42
bebarengan fungsi utama() -> utuh:
    mbalekake ngenteni id(kerja())
nulis lakokake_bebarengan(utama())
''', dikarepake="42\n")

# ------------------------------------------------------------------
# Fixture C lokal (dibangun cc di folder sementara saat jalan).
# ------------------------------------------------------------------
LIBUJI_C = r"""
#include <stdarg.h>
long uji038_bool_aneh(void) {
    long v;
#if defined(__x86_64__)
    __asm__ volatile("mov $256, %%eax" : "=a"(v));
#elif defined(__aarch64__)
    __asm__ volatile("mov %0, #256" : "=r"(v));
#else
    v = 256;
#endif
    return v;
}
long uji038_bool_bener(void) { return 1; }
double g_vard038(long n, ...) {
    va_list ap; va_start(ap, n); double s = 0;
    for (long i = 0; i < n; i++) s += va_arg(ap, double);
    va_end(ap); return s;
}
typedef long (*cb2)(void *, void *);
typedef long (*cb3)(void *, void *, void *);
typedef long (*cb1)(void *);
long uji038_panggil2(cb2 f, void *a, void *k) { return f(a, k); }
long uji038_panggil3(cb3 f, void *a, void *b, void *k) {
    return f(a, b, k);
}
long uji038_panggil1(cb1 f, void *k) { return f(k); }
"""
PENYEDIA_C = "int penyedia038(void) { return 42; }\n"
PEMAKAI_C = ("int penyedia038(void);\n"
             "int pemakai038(void) { return penyedia038(); }\n")


def jalan(prentah, env, wates):
    """Kembalikan (kode, stdout, stderr); kode None = timeout,
    kode negatif = sinyal (mis. -11 SIGSEGV)."""
    try:
        p = subprocess.run(prentah, env=env, capture_output=True,
                           timeout=wates)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        return None, e.stdout or b"", e.stderr or b""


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
    kode, metu, galat = jalan([str(jalur), "--help"],
                              dict(os.environ), 15)
    kepala = teks(metu + galat)[:200]
    return "ngarep" if kepala.startswith("jowo-ngarep") else "jowo"


class Binari:
    def __init__(self, label, jalur):
        self.label = label
        self.jalur = Path(jalur).resolve()
        self.versi = versi_binari(self.jalur) \
            if self.jalur.is_file() else None
        self.jinis = jinis_binari(self.jalur) \
            if self.jalur.is_file() else "jowo"
        self.env = dict(os.environ)
        if "JOWO_PUSTAKA" not in self.env and \
                not (self.jalur.parent / "pustaka").is_dir() and \
                (OYOD / "pustaka").is_dir():
            self.env["JOWO_PUSTAKA"] = str(OYOD / "pustaka")
            self.env.setdefault("JOWO_DALAN", str(OYOD / "pustaka"))

    def prentah_hansip(self, berkas):
        if self.jinis == "ngarep":
            return [str(self.jalur), "priksa", str(berkas)]
        return [str(self.jalur), "hansip", str(berkas)]

    def prentah_kompile(self, berkas, metu, target=None):
        if target:
            return [str(self.jalur), "--target", target,
                    str(berkas), "-o", str(metu)]
        if self.jinis == "ngarep":
            return [str(self.jalur), "kompile", str(berkas),
                    "-o", str(metu)]
        return [str(self.jalur), "--backend=asli", str(berkas),
                "-o", str(metu)]


def ringkes(metu, galat, wates=300):
    s = (teks(metu) + teks(galat)).strip().replace("\n", " | ")
    s = "".join(c if c.isprintable() else "?" for c in s)
    return s[:wates]


def lakokake_kasus(binari, k, wadah, fixture_dir):
    """Kembalikan (kahanan, keterangan): lulus/gagal/dilewati."""
    if k["fixture"] and fixture_dir is None:
        return "dilewati", "fixture libuji038 ora bisa digawe (cc ilang?)"
    sub = wadah / f"{k['id']}-{k['nama']}-{binari.label}"
    sub.mkdir(parents=True, exist_ok=True)
    for jeneng, isi in k["tambahan"].items():
        (sub / jeneng).write_text(isi, encoding="utf-8")
    berkas = sub / "utama.jowo"
    berkas.write_text(k["sumber"], encoding="utf-8")

    kode, metu, galat = jalan(binari.prentah_hansip(berkas),
                              binari.env, 60)
    weton_h = teks(metu + galat)
    if kode is None:
        return "gagal", "hansip timeout"
    if kode < 0:
        return "gagal", f"hansip segfault/sinyal kode {kode}"
    ditolak = kode != 0 and "Bosok! Kode mu bosok!" in weton_h \
        and "Ndandani" in weton_h
    if k["jenis"] == "hansip-positif":
        return ("lulus", "hansip lolos") if kode == 0 else \
            ("gagal", f"hansip nolak: {ringkes(metu, galat)}")
    if k["jenis"] == "tolak-hansip" and ditolak:
        return "lulus", "ditolak Hansip Bosok/Ndandani"
    if kode != 0:
        return "gagal", (f"hansip metu {kode} tanpa Bosok/Ndandani "
                         f"utawa nolak kasus positif: "
                         f"{ringkes(metu, galat)}")

    metu_bin = sub / "program.bin"
    kode_k, metu_k, galat_k = jalan(
        binari.prentah_kompile(berkas, metu_bin, k["target"]),
        binari.env, 120)
    if kode_k is None:
        return "gagal", "kompile timeout"
    if kode_k < 0:
        return "gagal", f"kompile segfault/sinyal kode {kode_k}"
    if kode_k != 0:
        weton_k = teks(metu_k + galat_k)
        if k["jenis"] == "tolak-hansip" and \
                "Bosok! Kode mu bosok!" in weton_k and \
                "Ndandani" in weton_k:
            return "lulus", "ditolak Bosok/Ndandani nalika kompile"
        return "gagal", f"kompile metu {kode_k}: {ringkes(metu_k, galat_k)}"
    if k["jenis"] == "kompile-target":
        return "lulus", f"kompile target {k['target']} sukses"
    if k["jenis"] == "tolak-hansip":
        # Hansip+kompile lolos = celah masih terbuka, apa pun
        # hasil jalannya; tetap jalankan untuk bukti ringkas.
        env_j = dict(binari.env)
        if fixture_dir is not None:
            lawas = env_j.get("LD_LIBRARY_PATH", "")
            env_j["LD_LIBRARY_PATH"] = str(fixture_dir) + \
                (":" + lawas if lawas else "")
        kode_j, metu_j, galat_j = jalan([str(metu_bin)], env_j, 15)
        return "gagal", (f"hansip+kompile lolos (celah); jalan "
                         f"kode {kode_j}: {ringkes(metu_j, galat_j)}")
    if k["jenis"] == "elf":
        readelf = shutil.which("readelf")
        if not readelf:
            return "dilewati", "readelf ora ana; kasus ELF dilewati"
        _, metu_r, galat_r = jalan(
            [readelf, "-h", "-lW", "-dW", str(metu_bin)],
            dict(os.environ), 30)
        weton_r = teks(metu_r + galat_r)
        kurang = [w for w in k["wajib"] if w not in weton_r]
        ana_larangan = [w for w in k["larangan"] if w in weton_r]
        if not kurang and not ana_larangan:
            return "lulus", "pola ELF cocog"
        return "gagal", (f"ELF kurang {kurang} larangan-ana "
                         f"{ana_larangan}")

    env_j = dict(binari.env)
    if fixture_dir is not None:
        lawas = env_j.get("LD_LIBRARY_PATH", "")
        env_j["LD_LIBRARY_PATH"] = str(fixture_dir) + \
            (":" + lawas if lawas else "")
    kode_j, metu_j, galat_j = jalan([str(metu_bin)], env_j, 30)
    weton = teks(metu_j + galat_j)
    if kode_j is None:
        return "gagal", "jalan timeout"
    if kode_j < 0:
        return "gagal", (f"SEGFAULT/sinyal kode {kode_j} "
                         f"(shell {128 - kode_j}); "
                         f"weton: {ringkes(metu_j, galat_j)}")
    if not utf8_sah(metu_j + galat_j):
        return "gagal", f"weton UTF-8 rusak: {ringkes(metu_j, galat_j)}"

    if k["jenis"] == "positif":
        if kode_j == 0 and teks(metu_j) == k["dikarepake"]:
            return "lulus", "jalan persis"
        return "gagal", (f"kode {kode_j}, dikarepake "
                         f"{k['dikarepake']!r}, entuk "
                         f"{teks(metu_j)!r} {teks(galat_j)!r}")
    if k["jenis"] == "positif-wajib":
        kurang = [w for w in k["wajib"] if w not in weton]
        ana_larangan = [w for w in k["larangan"] if w in weton]
        if kode_j == 0 and not kurang and not ana_larangan:
            return "lulus", "jalan + wajib lengkap"
        return "gagal", (f"kode {kode_j} kurang {kurang} "
                         f"larangan-ana {ana_larangan}; "
                         f"weton: {ringkes(metu_j, galat_j)}")
    if k["jenis"] == "trap":
        kurang = [w for w in k["wajib"] if w not in weton]
        if kode_j != 0 and not kurang and \
                (not k["bocor"] or k["bocor"] not in weton):
            return "lulus", f"trap terkendali kode {kode_j}"
        return "gagal", (f"kode {kode_j} kurang {kurang} "
                         f"bocor={k['bocor']!r}; "
                         f"weton: {ringkes(metu_j, galat_j)}")
    if k["jenis"] == "callback":
        kurang = [w for w in k["wajib"] if w not in weton]
        ana_larangan = [w for w in k["larangan"] if w in weton]
        if kode_j == 0 and not kurang and not ana_larangan:
            return "lulus", "callback jalan benar"
        if kode_j != 0 and not ana_larangan and \
                re.search(r"callback|bali", weton, re.I):
            return "lulus", f"trap callback jelas kode {kode_j}"
        return "gagal", (f"callback meneng/salah kode {kode_j} "
                         f"kurang {kurang} larangan-ana "
                         f"{ana_larangan}; "
                         f"weton: {ringkes(metu_j, galat_j)}")
    return "gagal", f"jenis kasus ora dikenal {k['jenis']}"


def gawe_fixture(wadah):
    cc = shutil.which("cc") or shutil.which("gcc") \
        or shutil.which("clang")
    if not cc or not sys.platform.startswith("linux"):
        return None
    for jeneng_c, isi, metu in [
            ("libuji038.c", LIBUJI_C, "libuji038.so.1"),
            ("penyedia038.c", PENYEDIA_C, "libpenyedia038.so.1"),
            ("pemakai038.c", PEMAKAI_C, "libpemakai038.so.1")]:
        sumber = wadah / jeneng_c
        sumber.write_text(isi, encoding="utf-8")
        kode, _, _ = jalan(
            [cc, "-O2", "-fPIC", "-shared", "-o",
             str(wadah / metu), str(sumber)], dict(os.environ), 60)
        if kode != 0:
            return None
    return wadah


def pilih_binari(argumen):
    posisi, mung, dhaptar = [], None, False
    i = 0
    while i < len(argumen):
        a = argumen[i]
        if a == "--dhaptar":
            dhaptar = True
        elif a == "--mung" and i + 1 < len(argumen):
            i += 1
            mung = [s.strip() for s in argumen[i].split(",")
                    if s.strip()]
        elif a.startswith("--mung="):
            mung = [s.strip() for s in a[7:].split(",") if s.strip()]
        elif a.startswith("-"):
            return None, None, False, f"argumen ora dikenal {a!r}"
        else:
            posisi.append(a)
        i += 1
    if len(posisi) > 1:
        return None, None, False, "argumen posisi paling banyak satu"
    if mung and any(m not in ID_KABEH for m in mung):
        return None, None, False, f"--mung kudu saka {ID_KABEH}"
    utama = posisi[0] if posisi else (
        os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
        or OYOD / "asil/jowo")
    daftar = [Binari("utama", utama)]
    ngarep = os.environ.get("JOWO_NGAREP")
    if ngarep and str(Path(ngarep).resolve()) != str(daftar[0].jalur):
        daftar.append(Binari("ngarep", ngarep))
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
            print(f"{k['id']} {k['nama']} ({k['jenis']}) "
                  f"[{k['klaster']}]")
        print(f"total {len(kasus_pilih)} kasus")
        return 0
    if len(daftar) == 1:
        print("LEWATI ngarep: JOWO_NGAREP tidak disetel "
              "(kabeh.py menyediakannya; bukan lulus)")
    for b in daftar:
        if not b.jalur.is_file():
            print(f"GAGAL binari {b.label} ora ana: {b.jalur}")
            return 1
        print(f"binari {b.label}: {b.jalur} versi={b.versi} "
              f"jinis={b.jinis}")

    asil = {id_: {b.label: [0, 0, 0] for b in daftar}
            for id_ in ID_KABEH}
    gagal_total = 0
    with tempfile.TemporaryDirectory(prefix="jowo-bc-korpus-") as t:
        wadah = Path(t)
        fixture_dir = gawe_fixture(wadah)
        if fixture_dir is None:
            print("LEWATI fixture libuji038: cc ora ana/dudu Linux; "
                  "kasus fixture dilewati berlabel")
        for k in kasus_pilih:
            for b in daftar:
                kahanan, katrangan = lakokake_kasus(
                    b, k, wadah, fixture_dir)
                indeks = {"lulus": 0, "gagal": 1,
                          "dilewati": 2}[kahanan]
                asil[k["id"]][b.label][indeks] += 1
                tandha = {"lulus": "OK  ", "gagal": "GAGAL",
                          "dilewati": "LEWATI"}[kahanan]
                print(f"{tandha} {k['id']} {k['nama']} [{b.label}] "
                      f"[{k['klaster']}] {katrangan}")
                if kahanan == "gagal":
                    gagal_total += 1

    print("\n=== ringkesan per ID")
    for id_ in ID_KABEH:
        if mung and id_ not in mung:
            continue
        per = []
        for b in daftar:
            lulus, gagal, dilewati = asil[id_][b.label]
            per.append(f"{b.label} {lulus} lulus/{gagal} gagal/"
                       f"{dilewati} dilewati")
        print(f"{id_}: " + "; ".join(per))
    total_lulus = sum(v[0] for per in asil.values()
                      for v in per.values())
    total_dilewati = sum(v[2] for per in asil.values()
                         for v in per.values())
    print(f"\nkeamanan_bc_korpus: {total_lulus} lulus, "
          f"{gagal_total} gagal, {total_dilewati} dilewati "
          f"({len(kasus_pilih)} kasus x {len(daftar)} binari)")
    return 1 if gagal_total else 0


if __name__ == "__main__":
    sys.exit(main())
