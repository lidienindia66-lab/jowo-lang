#!/usr/bin/env python3
"""Regresi IDE Raster v0.45.1: buka folder ala VS Code + kelancaran.

Yang diuji perilaku lewat harness pangolah_raster tanpa
jendela (pola uji/lsp_045_e2e.py), bukan substring saja:
- Dialog Buka Folder per tingkat tidak rekursif: tingkat
  oyod hanya folder+berkas tingkat itu, klik folder masuk,
  tombol Induk naik, ketik jalur lalu Buka Folder Ini.
- Folder terakhir (recent1..5 di berkas pengaturan): klik
  recent langsung membuka folder itu; tambah_recent
  membatasi lima, membuang duplikat, dan simpen_pengaturan
  tidak menghapusnya.
- Pohon lazy cache anak: expand pertama membaca folder itu
  (cacah_baca_wit naik satu), collapse dan expand ulang
  tanpa baca cakram lagi.
- Autocomplete berkas besar (>16.000 bita) tidak otomatis
  saat mengetik, tetapi Ctrl+Space tetap menampilkan saran;
  berkas kecil tetap otomatis.
- Ctrl+P mode cari berkas: daftar rekursif dari cache,
  kotak saring kejadian owah menyaring, klik membuka tab.
- Pintasan Ctrl+O/Ctrl+P diteruskan ke pangolah (tidak
  tertelan cabang pencet autocomplete).
- Judul sidebar nama folder huruf besar, jalur penuh tetap
  di oyod-label; versi IDE 0.45.1 di data dan aset.

Bukti VM saja; HP/Winlator belum terbukti untuk v0.45.1.

Jalankan: JOWO=/jalur/jowo python3 uji/ide_folder_0451_e2e.py
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
            or OYOD / "asil" / "jowo")
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def lingkungan(omah):
    pustaka = JOWO.parent / "pustaka"
    if not pustaka.is_dir():
        pustaka = OYOD / "pustaka"
    return dict(os.environ, HOME=str(omah),
                XDG_CONFIG_HOME=str(omah / ".config"),
                JOWO_TANPA_CACHE="1", JOWO_BIN=str(JOWO),
                JOWO_DALAN=str(pustaka))


def muatan_jowo(pesen):
    teks = json.dumps(pesen, ensure_ascii=False)
    return '"' + teks.replace("\\", "\\\\").replace('"', '\\"') + '"'


def uji_sumber():
    indeks = (OYOD / "ide-jowo/aset-raster/index.html").read_text()
    priksa("aset ana tombol Buka Folder Ctrl+O lan dialog folder/cari",
           'id="tombol-bukak-folder"' in indeks
           and "Buka Folder" in indeks and 'data-pencet="ctrl+o,ctrl+p"' in indeks
           and 'id="dialog-folder"' in indeks
           and 'id="daftar-folder"' in indeks
           and 'id="daftar-recent"' in indeks
           and 'id="dialog-cari"' in indeks
           and 'data-pencet="ctrl+n,ctrl+f,ctrl+w,ctrl+shift+s"' in indeks
           and 'id="sisih-judhul"' in indeks)
    priksa("versi IDE 0.47.0 ing aset raster lan html",
           "v0.47.0" in indeks
           and "v0.47.0" in (OYOD / "ide-jowo/aset/index.html").read_text())
    gaya = (OYOD / "ide-jowo/aset-raster/gaya.css").read_text()
    priksa("gaya ana daftar folder/recent/cari",
           "#daftar-folder" in gaya and "#daftar-recent" in gaya
           and "#daftar-cari" in gaya)
    tandur = (OYOD / "ide-jowo/src/aset_tandur.jowo").read_text()
    priksa("aset tertanam wis dianyari (dialog-folder, v0.47.0)",
           "dialog-folder" in tandur and "v0.47.0" in tandur)


def uji_recent_data(w):
    omah = w / "omah-recent"
    omah.mkdir(parents=True)
    baris = [
        f'nganggo "{OYOD}/ide-jowo/src/data.jowo" dadi data_editor',
        'nulis "versi", data_editor.versi()',
    ]
    for jeneng in ["a", "b", "c", "d", "e", "f"]:
        baris.append(
            f'iki _r{jeneng} = data_editor.tambah_recent("/folder/{jeneng}")')
    baris += [
        'iki recent = data_editor.muat_recent()',
        'nulis "cacah", dawa(recent), "kapisan", recent[0], '
        '"pungkasan", recent[dawa(recent) - 1]',
        'iki _rd = data_editor.tambah_recent("/folder/d")',
        'recent = data_editor.muat_recent()',
        'nulis "sawise-d", dawa(recent), recent[0], recent[1]',
        'data_editor.simpen_pengaturan("hitam-perak", "raster", '
        'bener, bener, "/folder/d", "/folder/d/inti.jowo", '
        '"linux-x86_64")',
        'recent = data_editor.muat_recent()',
        'nulis "sawise-simpen", dawa(recent), recent[0]',
        'iki pengaturan = data_editor.muat_pengaturan()',
        'nulis "proyek", pengaturan.4',
    ]
    harness = w / "harness_recent.jowo"
    harness.write_text("\n".join(baris) + "\n")
    asil = subprocess.run([str(JOWO), str(harness)], capture_output=True,
                          text=True, timeout=600,
                          env=lingkungan(omah), cwd=str(w))
    priksa("harness recent data mlaku", asil.returncode == 0,
           asil.stderr[-400:] + asil.stdout[-400:])
    metu = asil.stdout
    priksa("versi data 0.47.0", "versi 0.47.0" in metu, metu)
    priksa("recent diwatesi lima, paling anyar ing ngarep",
           "cacah 5 kapisan /folder/f pungkasan /folder/b" in metu, metu)
    priksa("recent duplikat pindhah ngarep tanpa dobel",
           "sawise-d 5 /folder/d /folder/f" in metu, metu)
    priksa("simpen_pengaturan ora mbusak recent",
           "sawise-simpen 5 /folder/d" in metu
           and "proyek /folder/d" in metu, metu)
    berkas = omah / ".config/jowo/editor-pengaturan.txt"
    isi = berkas.read_text() if berkas.exists() else ""
    priksa("berkas pengaturan ana recent1..recent5",
           "recent1=/folder/d" in isi and "recent5=/folder/b" in isi, isi)


def uji_harness_ide(w):
    proyek = w / "proyekku"
    sub = proyek / "sub"
    sub.mkdir(parents=True)
    isi_cilik = 'fungsi sapa():\n    mbalekake "halo"\n\nnulis sapa()\n'
    (proyek / "inti.jowo").write_text(isi_cilik)
    (sub / "berkas-jero.jowo").write_text('nulis "jero"\n')
    baris_gedhe = []
    for i in range(600):
        baris_gedhe.append(f"fungsi fungsi_{i}(x: utuh) -> utuh:")
        baris_gedhe.append(f"    mbalekake x + {i}")
    isi_gedhe = "\n".join(baris_gedhe) + "\n"
    assert len(isi_gedhe) > 16000
    (proyek / "gedhe.jowo").write_text(isi_gedhe)
    owah_cilik = isi_cilik + "sa"
    owah_gedhe = isi_gedhe + "sa"

    def klik(sumber, kode=owah_cilik, **liyane):
        pesen = {"_prentah": "ide-raster", "_kejadian": "klik",
                 "_sumber": sumber, "kode": kode}
        pesen.update(liyane)
        return pesen

    def baris_pilih(prentah, data, kode=owah_cilik):
        return {"_prentah": prentah, "_kejadian": "klik",
                "_sumber": "daftar", "_data": data, "kode": kode}

    langkah = [
        ("DIALOG_FOLDER", klik("tombol-bukak-folder")),
        ("MLEBU_SUB", baris_pilih("folder-pilih", str(sub))),
        ("INDUK", klik("tombol-folder-induk",
                       **{"folder-dalan": str(sub)})),
        ("KETIK_SUB", klik("tombol-folder-utama",
                           **{"folder-dalan": str(sub)})),
        ("BUKA_SUB", klik("tombol-folder-utama",
                          **{"folder-dalan": str(sub)})),
        ("DIALOG_MANeh", klik("tombol-bukak-folder")),
        ("RECENT_PROYEK", baris_pilih("recent-pilih", str(proyek))),
        ("WIT_EXPAND", baris_pilih("wit-pilih", str(sub))),
        ("WIT_COLLAPSE", baris_pilih("wit-pilih", str(sub))),
        ("WIT_EXPAND2", baris_pilih("wit-pilih", str(sub))),
        ("BUKA_GEDHE", baris_pilih("berkas-pilih",
                                   str(proyek / "gedhe.jowo"))),
        ("OWAH_GEDHE", {"_prentah": "ide-raster", "_kejadian": "owah",
                        "_sumber": "kode", "kode": owah_gedhe,
                        "_caret": str(len(owah_gedhe))}),
        ("CTRL_SPASI_GEDHE",
         {"_prentah": "ide-raster", "_kejadian": "pencet",
          "_sumber": "lengkap-wrap", "_pencet": "ctrl+spasi",
          "kode": owah_gedhe, "_caret": str(len(owah_gedhe))}),
        ("ESC", {"_prentah": "ide-raster", "_kejadian": "pencet",
                 "_sumber": "lengkap-wrap", "_pencet": "esc",
                 "kode": owah_gedhe, "_caret": str(len(owah_gedhe))}),
        ("BUKA_CILIK", baris_pilih("berkas-pilih",
                                   str(proyek / "inti.jowo"),
                                   kode=owah_gedhe)),
        ("OWAH_CILIK", {"_prentah": "ide-raster", "_kejadian": "owah",
                        "_sumber": "kode", "kode": owah_cilik,
                        "_caret": str(len(owah_cilik))}),
        ("CTRL_P", {"_prentah": "ide-raster", "_kejadian": "pencet",
                    "_sumber": "tombol-bukak-folder", "_pencet": "ctrl+p",
                    "kode": owah_cilik}),
        ("CARI_JERO", {"_prentah": "ide-raster", "_kejadian": "owah",
                       "_sumber": "cari-berkas", "cari-berkas": "jero",
                       "kode": owah_cilik}),
        ("CARI_PILIH", baris_pilih("cari-pilih",
                                   str(sub / "berkas-jero.jowo"))),
        ("CTRL_N", {"_prentah": "ide-raster", "_kejadian": "pencet",
                    "_sumber": "tombol-liyane", "_pencet": "ctrl+n",
                    "kode": 'nulis "jero"\n'}),
        ("SIMPEN_ANYAR", klik("lain-simpen-minangka",
                              kode='nulis "anyar"\n')),
        ("SIMPEN_UTAMA", klik("tombol-berkas-utama",
                              kode='nulis "anyar"\n',
                              dalan=str(proyek / "anyar-0451.jowo"))),
        ("CTRL_P2", {"_prentah": "ide-raster", "_kejadian": "pencet",
                     "_sumber": "tombol-bukak-folder",
                     "_pencet": "ctrl+p", "kode": 'nulis "anyar"\n'}),
        ("CARI_ANYAR", {"_prentah": "ide-raster", "_kejadian": "owah",
                        "_sumber": "cari-berkas",
                        "cari-berkas": "anyar-0451",
                        "kode": 'nulis "anyar"\n'}),
        ("CTRL_O", {"_prentah": "ide-raster", "_kejadian": "pencet",
                    "_sumber": "tombol-bukak-folder", "_pencet": "ctrl+o",
                    "kode": 'nulis "jero"\n'}),
    ]
    baris = [
        f'nganggo "{OYOD}/ide-jowo/src/raster.jowo" dadi raster',
        'raster.wiwit_kahanan_raster("hitam-perak", "raster", '
        f'"linux-x86_64", bener, bener, "{proyek}", "{proyek}", '
        f'"{proyek}/inti.jowo")',
        'nulis "BACA_AWAL:" + dadi_tulisan(raster.cacah_baca_wit())',
    ]
    for jeneng, pesen in langkah:
        baris.append(
            f'nulis "{jeneng}:" + raster.pangolah_raster('
            f'{muatan_jowo(pesen)})')
        baris.append(
            f'nulis "BACA_{jeneng}:" + '
            'dadi_tulisan(raster.cacah_baca_wit())')
    harness = w / "harness_folder.jowo"
    harness.write_text("\n".join(baris) + "\n")
    omah = w / "omah-ide"
    omah.mkdir(exist_ok=True)
    asil = subprocess.run([str(JOWO), str(harness)], capture_output=True,
                          text=True, timeout=600,
                          env=lingkungan(omah), cwd=str(proyek))
    priksa("harness IDE folder mlaku tanpa galat",
           asil.returncode == 0, asil.stderr[-500:] + asil.stdout[-500:])
    if asil.returncode != 0:
        return
    balasan, baca = {}, {}
    for baris_weton in asil.stdout.splitlines():
        if baris_weton.startswith("BACA_"):
            jeneng, _, nilai = baris_weton[5:].partition(":")
            baca[jeneng] = int(nilai)
            continue
        for jeneng, _ in langkah:
            if baris_weton.startswith(jeneng + ":"):
                try:
                    balasan[jeneng] = json.loads(
                        baris_weton[len(jeneng) + 1:])
                except json.JSONDecodeError:
                    balasan[jeneng] = {}

    def larik(jeneng, daftar):
        return balasan.get(jeneng, {}).get("dhaptar", {}).get(daftar, [])

    def teks_larik(jeneng, daftar):
        return [b.get("teks", "") for b in larik(jeneng, daftar)]

    def modal(jeneng, dialog):
        return balasan.get(jeneng, {}).get("modal", {}).get(dialog)

    # Dialog folder per tingkat, ora rekursif.
    folder_awal = teks_larik("DIALOG_FOLDER", "daftar-folder")
    priksa("dialog folder kabukak, isi siji tingkat wae",
           modal("DIALOG_FOLDER", "dialog-folder") == "bener"
           and "sub" in folder_awal and "inti.jowo" in folder_awal
           and "berkas-jero.jowo" not in folder_awal,
           repr(folder_awal))
    priksa("dialog folder ora maca wit/daftar rekursif",
           baca.get("DIALOG_FOLDER") == baca.get("AWAL")
           and baca.get("KETIK_SUB") == baca.get("AWAL"),
           repr(baca))
    priksa("klik folder mlebu siji tingkat",
           "berkas-jero.jowo" in teks_larik("MLEBU_SUB", "daftar-folder")
           and balasan.get("MLEBU_SUB", {}).get("nilai", {}).get(
               "folder-dalan") == str(sub),
           repr(teks_larik("MLEBU_SUB", "daftar-folder")))
    priksa("tombol Induk munggah menyang oyod",
           "inti.jowo" in teks_larik("INDUK", "daftar-folder")
           and "berkas-jero.jowo" not in teks_larik(
               "INDUK", "daftar-folder"))
    priksa("ketik dalan menyang folder iku dhisik",
           modal("KETIK_SUB", "dialog-folder") == "bener"
           and "berkas-jero.jowo" in teks_larik(
               "KETIK_SUB", "daftar-folder"))
    teks_buka = balasan.get("BUKA_SUB", {}).get("teks", {})
    priksa("Buka Folder Ini mbukak oyod, judhul sidebar gedhe",
           modal("BUKA_SUB", "dialog-folder") == "ora"
           and teks_buka.get("sisih-judhul") == "SUB"
           and teks_buka.get("oyod-label") == str(sub),
           repr(teks_buka))
    priksa("recent katon ing dialog, klik langsung mbukak",
           str(sub) in teks_larik("DIALOG_MANeh", "daftar-recent")
           and balasan.get("RECENT_PROYEK", {}).get("teks", {}).get(
               "oyod-label") == str(proyek)
           and balasan.get("RECENT_PROYEK", {}).get("teks", {}).get(
               "sisih-judhul") == "PROYEKKU",
           repr(teks_larik("DIALOG_MANeh", "daftar-recent")))
    berkas = omah / ".config/jowo/editor-pengaturan.txt"
    isi = berkas.read_text() if berkas.exists() else ""
    priksa("recent1..2 kasimpen ing pengaturan",
           f"recent1={proyek}" in isi and f"recent2={sub}" in isi, isi)

    # Pohon lazy cache anak.
    wit_expand = [b.get("teks", "") for b in
                  balasan.get("WIT_EXPAND", {}).get(
                      "dhaptar", {}).get("wit", {}).get("larik", [])]
    priksa("expand wit nampilake anak folder",
           "berkas-jero.jowo" in wit_expand, repr(wit_expand))
    priksa("expand sepisan maca siji folder, collapse/expand "
           "maneh tanpa maca",
           baca.get("WIT_EXPAND") == baca.get("RECENT_PROYEK", -1) + 1
           and baca.get("WIT_COLLAPSE") == baca.get("WIT_EXPAND")
           and baca.get("WIT_EXPAND2") == baca.get("WIT_EXPAND"),
           repr(baca))

    # Autocomplete berkas gedhe/cilik.
    lengkap_gedhe = balasan.get("OWAH_GEDHE", {}).get(
        "dhaptar", {}).get("lengkap", {}).get("larik", [])
    priksa("autocomplete berkas gedhe ora otomatis nalika ngetik",
           lengkap_gedhe == []
           or balasan.get("OWAH_GEDHE", {}).get(
               "kelas_tambah", {}).get("lengkap-wrap") == "didhelikake",
           repr(balasan.get("OWAH_GEDHE"))[:300])
    lengkap_spasi = [b.get("teks", "") for b in
                     balasan.get("CTRL_SPASI_GEDHE", {}).get(
                         "dhaptar", {}).get("lengkap", {}).get("larik", [])]
    priksa("Ctrl+Space berkas gedhe tetep nampilake saran",
           any(t.startswith("salah") for t in lengkap_spasi),
           repr(lengkap_spasi[:5]))
    lengkap_cilik = [b.get("teks", "") for b in
                     balasan.get("OWAH_CILIK", {}).get(
                         "dhaptar", {}).get("lengkap", {}).get("larik", [])]
    priksa("autocomplete berkas cilik tetep otomatis",
           any(t.startswith("sapa") for t in lengkap_cilik),
           repr(lengkap_cilik[:5]))

    # Ctrl+P cari berkas.
    cari_awal = teks_larik("CTRL_P", "daftar-cari")
    priksa("Ctrl+P mbukak dialog cari, daftar rekursif saka cache",
           modal("CTRL_P", "dialog-cari") == "bener"
           and "sub/berkas-jero.jowo" in cari_awal
           and "inti.jowo" in cari_awal, repr(cari_awal))
    cari_jero = teks_larik("CARI_JERO", "daftar-cari")
    priksa("kotak cari nyaring nalika ngetik (kejadian owah)",
           cari_jero == ["sub/berkas-jero.jowo"], repr(cari_jero))
    priksa("klik asil cari mbukak tab berkas iku",
           "berkas-jero.jowo" in balasan.get("CARI_PILIH", {}).get(
               "teks", {}).get("remah", ""),
           repr(balasan.get("CARI_PILIH", {}).get("teks", {})))
    tab_anyar = [b.get("teks", "") for b in
                 balasan.get("CTRL_N", {}).get(
                     "dhaptar", {}).get("tab-baris", {}).get("larik", [])]
    priksa("Ctrl+N gawe tab anyar (pintasan non-modal)",
           any("tanpa-jeneng" in t for t in tab_anyar), repr(tab_anyar))
    wit_simpen = [b.get("teks", "") for b in
                  balasan.get("SIMPEN_UTAMA", {}).get(
                      "dhaptar", {}).get("wit", {}).get("larik", [])]
    priksa("simpan berkas anyar langsung katon ing wit lan Ctrl+P",
           "anyar-0451.jowo" in wit_simpen
           and teks_larik("CARI_ANYAR", "daftar-cari")
           == ["anyar-0451.jowo"],
           repr(wit_simpen) + repr(
               teks_larik("CARI_ANYAR", "daftar-cari")))
    priksa("Ctrl+O mbukak dialog folder",
           modal("CTRL_O", "dialog-folder") == "bener")


def uji_asil_wit(w):
    """Sesudah Bangun Laras, asil/ + binarine katon ing wit
    tanpa Anyari (invalidasi cache oyod/asil wae)."""
    proyek = w / "proyek-asil"
    proyek.mkdir(parents=True)
    (proyek / "inti.jowo").write_text('nulis "halo"\n')
    (proyek / "laras.konfig").write_text("jeneng = asil\n")
    pesen = {"_prentah": "ide-raster", "_kejadian": "klik",
             "_sumber": "tombol-saring-resik", "kode": 'nulis "halo"\n'}
    baris = [
        f'nganggo "{OYOD}/ide-jowo/src/raster.jowo" dadi raster',
        'raster.wiwit_kahanan_raster("hitam-perak", "raster", '
        f'"linux-x86_64", bener, bener, "{proyek}", "{proyek}", '
        f'"{proyek}/inti.jowo")',
        # Tiru asil Bangun Laras: folder asil + binari anyar
        # digawe sawise wit sepisan dibangun.
        f'iki _a = nulis_berkas("{proyek}/asil/binari-asil", "binari")',
        f'raster.r_anyarake_wit_asil("{proyek}")',
        'nulis "BACA_ASIL:" + dadi_tulisan(raster.cacah_baca_wit())',
        f'nulis "WIT_ASIL:" + raster.pangolah_raster({muatan_jowo(pesen)})',
    ]
    harness = w / "harness_asil.jowo"
    harness.write_text("\n".join(baris) + "\n")
    omah = w / "omah-asil"
    omah.mkdir(exist_ok=True)
    asil = subprocess.run([str(JOWO), str(harness)], capture_output=True,
                          text=True, timeout=600,
                          env=lingkungan(omah), cwd=str(proyek))
    priksa("harness asil wit mlaku", asil.returncode == 0,
           asil.stderr[-400:] + asil.stdout[-400:])
    wit = []
    for baris_weton in asil.stdout.splitlines():
        if baris_weton.startswith("WIT_ASIL:"):
            try:
                data = json.loads(baris_weton[len("WIT_ASIL:"):])
                wit = [b.get("teks", "") for b in data.get(
                    "dhaptar", {}).get("wit", {}).get("larik", [])]
            except json.JSONDecodeError:
                wit = []
    priksa("asil/ lan binari katon ing wit sawise Bangun",
           "asil" in wit and "binari-asil" in wit, repr(wit))


def main():
    if not JOWO.is_file():
        print(f"GAGAL binari jowo ora ketemu: {JOWO} "
              "(setel JOWO=/jalur/jowo)")
        return 1
    uji_sumber()
    with tempfile.TemporaryDirectory(prefix="ide0451-") as w:
        w = Path(w)
        uji_recent_data(w)
        uji_harness_ide(w)
        uji_asil_wit(w)
    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("Gagal:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
