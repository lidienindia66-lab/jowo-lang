#!/usr/bin/env python3
"""E2E Tahap 3A Jowo v0.6.0: data/papan, JSON bertipe, tanggal,
Unicode pindah ke pustaka .jowo untuk backend asli.

Program yang sama dikompile dan dijalankan backend asli dua kali
di folder terpisah, lalu stdout/stderr/kode keluar/berkas keluaran
dibandingkan persis (determinisme). Kompile memakai PATH jebakan
rustc/cc/gcc/clang/as/ld untuk membuktikan tidak ada alat luar yang
dipanggil; pustaka/ tetap ditemukan lewat JOWO_PUSTAKA eksplisit di
suite ini (paket terpasang menemukannya di samping binari).
Contoh uji/fixtures/contoh-lama/tahap3a_data juga diuji, dan bila Wine/qemu-aarch64 ada,
contoh yang sama dikompile PE/aarch64 dan dijalankan di sana.
Tanpa Wine/qemu bagian itu dilewati dengan sebab, bukan lulus diam.

Jalankan: python3 uji/tahap3a_e2e.py [jalur-jowo]
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
GAGAL, LEWATI, CACAH = [], [], 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng + ("" if kahanan else f"  {str(katerangan)[:1200]}"))
    if not kahanan:
        GAGAL.append(jeneng)


def lewati(jeneng, sebab):
    LEWATI.append(jeneng)
    print(f"LEWATI {jeneng}: {sebab}")


def lakokake(prentah, cwd, env, wektu=120):
    return subprocess.run([str(p) for p in prentah], cwd=cwd, env=env,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=wektu)


KASUS = {
    "papan-dhasar": '''
nganggo data
nganggo dhata

iki p = data.saka_csv("jeneng,kutha,biji\\n\\"Sari, A.\\",Solo,90\\nBudi,Yogya,75\\nCitra,Solo,90\\n")
nulis p
nulis data.bener(p), data.galat(p), data.akeh_baris(p), data.akeh_kolom(p)
nulis data.jeneng_kolom(p, 0), data.jeneng_kolom(p, 2), data.jeneng_kolom(p, 9)
nulis data.kolom_ana(p, "biji"), data.kolom_ana(p, "ora")
nulis data.kothak(p, 0, "jeneng"), data.kothak(p, 1.0, "kutha"), data.kothak(p, 9, "jeneng")
nulis data.kothak_pecahan(p, 0, "biji"), data.kothak_utuh(p, 1, "biji")
nulis dhata.sel(p, 2, "jeneng"), dhata.sel_angka(p, 2, "biji"), dhata.jumlah(p, "biji")
nulis data.gunggung(p, "biji"), data.pukul_rata(p, "biji")
nulis data.paling_sithik(p, "biji"), data.paling_akeh(p, "biji"), data.etung(p, "kutha")
iki solo = data.saring(p, "kutha", "=", "Solo")
nulis data.dadi_csv(solo)
nulis data.dadi_json(solo)
iki urut = data.urutake(p, "biji", bener)
nulis data.kothak(urut, 0, "jeneng"), data.kothak(urut, 1, "jeneng"), data.kothak(urut, 2, "jeneng")
iki grup = data.grombolake(p, "kutha", "biji")
nulis data.dadi_csv(grup)
iki anyar = data.nambah_baris(p, "Dedi,Solo,80")
nulis data.akeh_baris(anyar), data.kothak(anyar, 3, "jeneng"), data.akeh_baris(p)
nulis data.kothak_csv("a,b"), data.kothak_csv("a\\"b"), data.kothak_csv("biasa")
''',
    "papan-galat-wates": '''
nganggo data

fungsi tuduh(p: papan):
    nulis data.bener(p), data.galat(p), data.akeh_baris(p), data.akeh_kolom(p)

tuduh(data.saka_csv(""))
tuduh(data.saka_csv("a,a\\n1,2\\n"))
tuduh(data.saka_csv("a, \\n1,2\\n"))
tuduh(data.saka_csv("a,b\\n1\\n"))
tuduh(data.saka_csv("a,b\\n\\"1,2\\n"))
tuduh(data.saka_csv("a,b\\n1x\\"y,2\\n"))
tuduh(data.saka_csv("a,b\\r1,2\\n"))
tuduh(data.saka_csv("\\ufeffa,b\\n1,2\\n"))
tuduh(data.saka_csv("a\\n\\n1\\n"))
tuduh(data.saka_csv("a\\n\\"\\"\\n"))
iki p = data.saka_csv("a,b\\n1,x\\n,2\\n3,4\\n")
nulis data.gunggung(p, "b"), data.pukul_rata(p, "b"), data.etung(p, "b")
nulis data.gunggung(p, "ora"), data.kothak(p, 0.5, "a"), data.kothak_utuh(p, 0, "b")
nulis data.dadi_csv(data.saring(p, "a", "ora", "1"))
nulis data.galat(data.saring(p, "a", "ora", "1"))
nulis data.galat(data.saring(p, "ora", "=", "1"))
nulis data.galat(data.grombolake(p, "a", "b"))
nulis data.galat(data.nambah_baris(p, "1,2\\n3,4"))
nulis data.galat(data.nambah_baris(p, "1"))
iki gedhe = data.saka_csv("a\\n1e308\\n1e308\\n")
nulis data.pukul_rata(gedhe, "a"), data.gunggung(gedhe, "a")
iki nol = data.saka_csv("a\\n-0\\n0.30000000000000004\\n")
nulis data.dadi_csv(nol)
nulis data.dadi_json(nol)
''',
    "papan-json-berkas": '''
nganggo data

iki p = data.waca_json("ora-ana-tahap3a.json")
nulis data.bener(p), data.galat(p)
iki q = data.waca_csv("ora-ana-tahap3a.csv")
nulis data.bener(q), data.galat(q)
iki isi = "[{\\"jeneng\\":\\"Sari\\",\\"biji\\":90,\\"lulus\\":true},{\\"jeneng\\":\\"Budi\\",\\"cathetan\\":null,\\"biji\\":75.5}]"
nulis nulis_berkas("papan.json", isi)
iki r = data.waca_json("papan.json")
nulis r
nulis data.dadi_csv(r)
nulis data.dadi_json(r)
nulis data.nulis_csv(r, "metu/papan.csv"), data.nulis_json(r, "metu/papan.json")
nulis waca_berkas("metu/papan.csv")
nulis waca_berkas("metu/papan.json")
iki rusak = data.saka_csv("a,a\\n1,2\\n")
nulis data.nulis_csv(rusak, "metu/rusak.csv"), berkas_ana("metu/rusak.csv")
nulis nulis_berkas("ora-sah.json", "[{\\"a\\":{\\"b\\":1}}]")
nulis data.galat(data.waca_json("ora-sah.json"))
nulis nulis_berkas("kosong.json", "[]")
nulis data.galat(data.waca_json("kosong.json"))
nulis nulis_berkas("duplikat.json", "[{\\"a\\":1,\\"b\\":2,\\"a\\":3}]")
iki d = data.waca_json("duplikat.json")
nulis data.dadi_csv(d)
''',
    "json-dhasar": '''
nganggo data
nganggo json

nulis data.json_urai("{\\"id\\":9007199254740993,\\"x\\":[1.0,true,null,\\"a\\\\u00e9\\\\ud83d\\\\ude00\\"],\\"y\\":{\\"z\\":-0.0}}")
nulis json.urai("[1,2.5,\\"telu\\",false,null]")
nulis data.json_urai("1e2"), data.json_urai("-0"), data.json_urai("1e-999")
nulis data.json_urai("9223372036854775808")
nulis data.json_urai("1e999")
nulis data.json_urai("1234567890123456789.0")
cocogake data.json_urai("1.7976931348623157e308"):
    Kasil(j): nulis data.json_dadi_tulisan(j)
    Kliru(e): nulis e
nulis data.json_urai("{\\"a\\":1,\\"a\\":2}")
nulis data.json_urai("[1,]")
nulis data.json_urai("\\"\\\\ud800\\"")
nulis data.json_urai("\\"\\\\x\\"")
nulis data.json_urai("tru")
nulis data.json_urai("")
nulis data.json_urai("1 2")
iki v = data.json_objek_kosong()
nulis data.json_atur(v, "b", data.json_saka_utuh(2))
nulis data.json_atur(v, "a", data.json_saka_tulisan("siji"))
iki pecahan25 = data.json_nul()
cocogake data.json_saka_pecahan(2.5):
    Kasil(x): pecahan25 = x
    Kliru(e): nulis e
nulis data.json_atur(v, "b", pecahan25)
nulis data.json_kunci_kabeh(v), data.json_cacah(v), data.json_ana_kunci(v, "a")
nulis data.json_jupuk(v, "a"), data.json_jupuk(v, "ora")
nulis data.json_dadi_tulisan(v)
nulis data.json_dadi_tulisan_rapi(v, 2)
nulis data.json_dadi_tulisan_rapi(v, 0)
nulis data.json_dadi_tulisan_rapi(v, 9)
iki d = data.json_dhaptar_kosong()
nulis data.json_tambah(d, data.json_saka_utuh(1))
nulis data.json_tambah(d, data.json_saka_bolean(bener))
nulis data.json_atur_indeks(d, 0, data.json_saka_tulisan("ganti"))
nulis data.json_busak_indeks(d, 1), data.json_busak_indeks(d, 9)
nulis data.json_busak(v, "a"), data.json_busak(v, "a")
nulis data.json_jinising(v), data.json_jinising(d), data.json_jinising(data.json_nul())
nulis data.json_isine_utuh(data.json_saka_utuh(7)), data.json_isine_pecahan(data.json_saka_utuh(7))
nulis data.json_padha(data.json_saka_utuh(1), data.json_saka_utuh(1))
iki siji = data.json_nul()
cocogake data.json_saka_pecahan(1.0):
    Kasil(x): siji = x
    Kliru(e): nulis e
nulis data.json_padha(data.json_saka_utuh(1), siji)
nulis data.json_saka_pecahan(1.0 / 0.0)
nulis json.tulisan_kosong(), data.json_tulisan_kosong()
''',
    "json-owah-panggonan": '''
nganggo data

wangun Wadhah:
    isi: json
    jeneng: tulisan

fungsi owahi_json(v: &owah json):
    iki a = data.json_atur(v, "saka", data.json_saka_tulisan("fungsi"))
    nulis a

iki v = data.json_objek_kosong()
owahi_json(v)
nulis data.json_dadi_tulisan(v)
iki w = Wadhah { isi: data.json_dhaptar_kosong(), jeneng: "w" }
nulis data.json_tambah(w.isi, data.json_saka_utuh(42))
nulis w
iki dhaptar: dhaptar<json> = [data.json_objek_kosong()]
nulis data.json_atur(dhaptar[0], "ing", data.json_saka_bolean(bener))
nulis dhaptar
iki peta: peta<tulisan, json> = {"siji": data.json_saka_utuh(1)}
nulis peta
iki salin = salinan(v)
nulis data.json_atur(salin, "anyar", data.json_saka_utuh(9))
nulis data.json_dadi_tulisan(v), data.json_dadi_tulisan(salin)
iki akeh = data.json_dhaptar_kosong()
kanggo i ing 0 nganti 7999:
    iki r = data.json_tambah(&owah akeh, data.json_saka_utuh(i))
nulis data.json_cacah(akeh), data.json_jupuk_indeks(akeh, 7999)
''',
    "tanggal": '''
nganggo sistem
nganggo tanggal

fungsi tuduh(t: tanggal):
    nulis t, sistem.wektu_dadi_iso(t), sistem.wektu_jeneng_dina(t)
    nulis sistem.wektu_taun(t), sistem.wektu_sasi(t), sistem.wektu_dina(t)
    nulis sistem.wektu_jam(t), sistem.wektu_menit(t), sistem.wektu_dhetik(t), sistem.wektu_milidhetik(t)
    nulis sistem.wektu_epoch_dhetik(t), sistem.wektu_epoch_milidhetik(t), sistem.wektu_geser_dhetik(t)
    nulis sistem.wektu_format(t, "%Y-%m-%d %H:%M:%S.%f %z %A %%")

cocogake sistem.wektu_urai("2024-02-29T12:00:00.250+07:00"):
    Kasil(t):
        tuduh(t)
        nulis sistem.wektu_tambah_dina(t, 1), sistem.wektu_tambah_jam(t, -12)
        nulis sistem.wektu_ing_utc(t), sistem.wektu_ing_geser(t, -330)
    Kliru(e): nulis e
nulis sistem.wektu_urai("2024-02-29")
nulis sistem.wektu_urai("2024-02-29 23:59:60Z")
nulis sistem.wektu_urai("2023-02-29")
nulis sistem.wektu_urai("2024-01-01T00:00:00+07")
nulis sistem.wektu_urai("2024-01-01T00:00:00+0700")
nulis sistem.wektu_urai("2024-01-01T00:00:00+07:00:30")
nulis sistem.wektu_urai("2024-01-01T00:00:00,5Z")
nulis sistem.wektu_urai("2024-01-01T00:00:00.123456789Z")
nulis sistem.wektu_urai("2024-01-01turahan")
nulis sistem.wektu_saka_komponen(1900, 2, 29, 0, 0, 0, 0)
nulis sistem.wektu_saka_komponen(2000, 2, 29, 0, 0, 0, 420)
nulis sistem.wektu_saka_komponen(2024, 13, 1, 0, 0, 0, 0)
nulis sistem.wektu_saka_komponen(2024, 1, 1, 24, 0, 0, 0)
nulis sistem.wektu_saka_komponen(2024, 1, 1, 0, 0, 0, 1440)
nulis sistem.wektu_taun_kabisat(1900), sistem.wektu_taun_kabisat(2000), sistem.wektu_taun_kabisat(2100)
nulis sistem.wektu_cacah_dina_sasi(2024, 2), sistem.wektu_cacah_dina_sasi(2024, 13)
nulis sistem.wektu_saka_epoch_dhetik(-1), sistem.wektu_saka_epoch_milidhetik(-1500)
nulis sistem.wektu_saka_epoch_dhetik(9223372036854775807)
cocogake tanggal.urai("0001-01-01T00:00:00Z"):
    Kasil(t):
        tuduh(t)
        nulis tanggal.tambah_dina(t, -1)
    Kliru(e): nulis e
cocogake tanggal.urai("9999-12-31T23:59:59.999Z"):
    Kasil(t):
        tuduh(t)
        nulis tanggal.tambah_dhetik(t, 1)
    Kliru(e): nulis e
cocogake sistem.wektu_urai("2024-03-01T00:30:00+07:00"):
    Kasil(a):
        cocogake sistem.wektu_urai("2024-02-29T23:30:00Z"):
            Kasil(b):
                nulis sistem.wektu_selisih_dhetik(a, b), sistem.wektu_selisih_milidhetik(a, b), sistem.wektu_selisih_dina(a, b)
            Kliru(e): nulis e
    Kliru(e): nulis e
cocogake sistem.wektu_saka_epoch_dhetik(0):
    Kasil(t): nulis sistem.wektu_format(t, "%é"), sistem.wektu_format(t, "%")
    Kliru(e): nulis e
nulis sistem.wektu_MENIT_SADINA, tanggal.MENIT_SADINA
''',
    "unicode": '''
nganggo data
nganggo unicode

nulis data.aksara_cacah_aksara("ꦱꦫꦶ"), dawa("ꦱꦫꦶ")
nulis data.aksara_dhaptar_aksara("aꦱ😀")
nulis data.aksara_aksara_ka("aꦱ😀", 1), data.aksara_kode_aksara("aꦱ😀", 2), data.aksara_aksara_ka("a", 9)
nulis data.aksara_saka_kode(65), data.aksara_saka_kode(128512), data.aksara_saka_kode(55296), data.aksara_saka_kode(-1), data.aksara_saka_kode(1114112)
nulis data.aksara_potong("Toko ꦧꦱꦗꦮ", 5, 9), data.aksara_potong("abc", 2, 1), data.aksara_potong("abc", -5, 99)
nulis data.aksara_walik("aꦱ😀")
nulis data.aksara_gedhe("straße ﬀ ﬁ ﬂ ﬃ ﬄ ﬅ ﬆ")
nulis data.aksara_cilik("İSTANBUL ΣΣ ΑΣ ΑΣΑ")
nulis data.aksara_gedhe("αβγ ß"), data.aksara_cilik("ΑΒΓ ẞ")
nulis data.aksara_resik("\\u00a0\\u2003halo\\u202f"), data.aksara_cacah_aksara(data.aksara_resik("\\u00a0halo\\u00a0"))
nulis unicode.resik_wiwit("  halo  "), unicode.resik_pungkasan("  halo  ")
nulis data.aksara_golek("Toko ꦧꦱꦗꦮ", "ꦱ"), data.aksara_golek("abc", ""), data.aksara_golek("abc", "z")
nulis unicode.kosong(""), unicode.kosong("a"), data.aksara_kosong("")
nulis unicode.cacah_aksara("e\\u0301"), unicode.gedhe("e\\u0301")
''',
    "jinising-tanpa-impor": '''
iki v: json = data.json_nul()
nulis v
''',
}


def env_dhasar(wadhah, cache):
    env = dict(os.environ)
    env["JOWO_PUSTAKA"] = str(OYOD / "pustaka")
    env["JOWO_CACHE"] = str(cache)
    for k in ("JOWO_DALAN", "JOWO_TANPA_CACHE", "WOJO_DALAN", "WOJO_PUSTAKA", "WOJO_TANPA_CACHE"):
        env.pop(k, None)
    return env


def main():
    if not JOWO.is_file():
        print(f"GAGAL binari jowo ora ana: {JOWO}")
        return 1
    w = Path(tempfile.mkdtemp(prefix="tahap3a-e2e-"))
    env = env_dhasar(w, w / "cache")
    # Jebakan alat luar kanggo kompile backend asli.
    jebakan = w / "jebakan"
    jebakan.mkdir()
    cathetan = w / "jebakan.log"
    for jeneng in ("rustc", "cargo", "cc", "gcc", "clang", "as", "ld", "link"):
        skrip = jebakan / jeneng
        skrip.write_text(f'#!/bin/sh\necho "{jeneng} $@" >> "{cathetan}"\nexit 99\n')
        skrip.chmod(0o755)
    env_asli = dict(env, PATH=str(jebakan))

    for jeneng, isi in KASUS.items():
        if jeneng == "jinising-tanpa-impor":
            # Anotasi json tanpa nganggo data ora oleh: Hansip
            # menolaknya (jinising ora dikenal).
            sumber = w / jeneng / "utama.jowo"
            sumber.parent.mkdir(parents=True)
            sumber.write_text("iki v: json\n", encoding="utf-8")
            r1 = lakokake([JOWO, "hansip", sumber], sumber.parent, env)
            priksa("jinising json tanpa impor ditolak Hansip",
                   r1.returncode != 0, r1.stdout + r1.stderr)
            continue
        asil = {}
        for jalan in ("siji", "loro"):
            d = w / jeneng / jalan
            d.mkdir(parents=True)
            sumber = d / "utama.jowo"
            sumber.write_text(isi, encoding="utf-8")
            binari = d / "app"
            r = lakokake([JOWO, "--backend=asli", "-o", binari, sumber], d, env_asli)
            if r.returncode != 0:
                asil[jalan] = (r.returncode, r.stdout, r.stderr)
            else:
                r2 = lakokake([binari], d, dict(env, PATH=str(jebakan)))
                asil[jalan] = (r2.returncode, r2.stdout, r2.stderr)
            berkas = {}
            for f in sorted(d.rglob("*")):
                if f.is_file() and f.name not in ("utama.jowo", "app"):
                    berkas[str(f.relative_to(d))] = f.read_bytes()
            asil[jalan] += (berkas,)
        priksa(f"backend asli {jeneng} deterministik kaping pindho",
               asil["siji"][0] == 0 and asil["siji"] == asil["loro"],
               f"siji={asil['siji']!r}\nloro={asil['loro']!r}")
    priksa("backend asli ora ngundang rustc/cc/as/ld",
           not cathetan.exists() or cathetan.read_text() == "",
           cathetan.read_text() if cathetan.exists() else "")

    # Contoh Tahap 3A: Hansip + jalan asli + PE/Wine + aarch64/qemu.
    contoh = OYOD / "uji" / "fixtures" / "contoh-lama" / "tahap3a_data" / "utama.jowo"
    r = lakokake([JOWO, "hansip", contoh], w, env)
    priksa("hansip contoh tahap3a_data", r.returncode == 0 and b"Hansip: aman" in r.stdout,
           r.stdout + r.stderr)
    d = w / "contoh"
    d.mkdir()
    binari = d / "tahap3a"
    r_kompile = lakokake([JOWO, "--backend=asli", "-o", binari, contoh], d, env_asli)
    r_asli = lakokake([binari], d, env) if r_kompile.returncode == 0 else r_kompile
    priksa("contoh tahap3a_data jalan backend asli",
           r_asli.returncode == 0 and r_asli.stdout != b"",
           f"asli={r_asli.stdout!r} {r_asli.stderr!r}")

    wine = shutil.which("wine")
    if not wine:
        lewati("contoh tahap3a_data PE/Wine", "wine ora ana")
    else:
        exe = d / "tahap3a.exe"
        r = lakokake([JOWO, "--backend=asli", "--target", "x86_64-pc-windows-gnu",
                      "-o", exe, contoh], d, env_asli)
        prefix = Path(os.environ.get("JOWO_PE_WINEPREFIX",
                      Path.home() / ".cache" / "jowo-pe-uji" / "wineprefix"))
        env_wine = dict(env, WINEPREFIX=str(prefix), WINEDEBUG="-all")
        r2 = lakokake([wine, exe], d, env_wine, wektu=180) if r.returncode == 0 else r
        priksa("contoh tahap3a_data PE ing Wine padha asli",
               r.returncode == 0 and r2.returncode == 0 and r2.stdout == r_asli.stdout,
               f"kompile={r.stdout!r} {r.stderr!r}\nwine={r2.stdout!r} {r2.stderr!r}")
    qemu = shutil.which("qemu-aarch64") or shutil.which("qemu-aarch64-static")
    if not qemu:
        lewati("contoh tahap3a_data aarch64/qemu", "qemu-aarch64 ora ana")
    else:
        binari64 = d / "tahap3a-aarch64"
        r = lakokake([JOWO, "--backend=asli", "--target", "aarch64-unknown-linux-gnu",
                      "-o", binari64, contoh], d, env_asli)
        r2 = lakokake([qemu, binari64], d, env, wektu=180) if r.returncode == 0 else r
        priksa("contoh tahap3a_data aarch64 ing qemu padha asli",
               r.returncode == 0 and r2.returncode == 0 and r2.stdout == r_asli.stdout,
               f"kompile={r.stdout!r} {r.stderr!r}\nqemu={r2.stdout!r} {r2.stderr!r}")

    # Pustaka asli ilang: galat cetha nyebut dalan, dudu fallback meneng.
    salinan = w / "pustaka-ilang"
    shutil.copytree(OYOD / "pustaka", salinan)
    (salinan / "data" / "asli.jowo").unlink()
    sumber = w / "ilang" / "utama.jowo"
    sumber.parent.mkdir()
    sumber.write_text('nganggo data\nnulis data.json_nul()\n', encoding="utf-8")
    r = lakokake([JOWO, "--backend=asli", "-o", w / "ilang" / "app", sumber],
                 sumber.parent, dict(env_asli, JOWO_PUSTAKA=str(salinan)))
    weton = (r.stdout + r.stderr).decode("utf-8", "replace")
    priksa("data/asli.jowo ilang gagal cetha nyebut dalan",
           r.returncode != 0 and "data/asli.jowo" in weton, weton)

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus, {len(GAGAL)} gagal, {len(LEWATI)} dilewati"
          + (f"; gagal: {GAGAL}" if GAGAL else "")
          + (f"; dilewati: {LEWATI}" if LEWATI else ""))
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
