#!/usr/bin/env python3
"""Uji ujung-ke-ujung LSP + autocomplete IDE Jowo v0.45.0.

Yang diuji perilaku nyata, bukan substring sumber:

- Klien JSON-RPC stdio sungguhan (bingkai Content-Length
  dengan CR LF asli) melawan `jowo lsp`: initialize dan
  capabilities, didOpen berkas salah menerbitkan
  publishDiagnostics Hansip pada posisi 0-based yang benar
  dengan pesan Bosok/Sebabe/Ndandani, didChange berentang
  yang memperbaiki mengosongkan diagnostik, didSave,
  didClose membersihkan.
- Completion: 57 kata kunci persis (umom pengubah, bukan
  kata ke-58), wadah umom/umom/tipe dengan label jujur,
  simbol berkas, dan anggota modul lokal sesudah titik.
- Hover kata kunci, umom, bolean, simbol; kata tak dikenal
  dijawab null, tidak dikarang.
- Definition simbol lokal, alias impor (kolom token alias,
  bukan substring di dalam dalan berkas), dan anggota
  modul lokal.
- Masukan rusak tidak membuat server ambruk: JSON rusak
  dijawab -32700 lalu server tetap menjawab, cara tak
  dikenal -32601, permintaan sebelum initialize -32002,
  shutdown/exit kode 0, exit tanpa shutdown kode 1,
  bingkai tanpa Content-Length sah dijawab -32700 lalu
  server berhenti kode 1 (aliran tidak bisa disinkronkan).
- Dua salinan modul data kata (kompiler dan IDE) sama
  persis byte, dan aset raster tertanam menyebut daftar
  autocomplete (div lengkap-wrap + pintasan data-pencet).
- Harness IDE Raster tanpa jendela: pangolah_raster
  menerima kejadian owah/pencet/klik persis seperti
  renderer mengirimnya; daftar saran muncul saat mengetik
  awalan, Ctrl+Panah memilih, Ctrl+Enter dan klik baris
  menyisipkan teks dan memindah caret, Esc menutup,
  Ctrl+Space menampilkan saran pada awalan kosong, dan
  anggota modul lokal muncul sesudah titik.

Keterbatasannya: diagnostik adalah galat pertama Hansip saja;
simbol dari pemindaian teks, bukan AST; anggota paket/
dhewe tidak dirampungake LSP; autocomplete IDE hanya
modul lokal sesudah titik (pustaka baku lewat LSP).
Bukti VM saja; HP/PC belum terbukti untuk v0.45.0.

Jalankan: JOWO=/jalur/jowo python3 uji/lsp_045_e2e.py
Binari jowo yang diuji harus hasil bangun source saat ini
(ada perintah `jowo lsp`) dan folder pustaka/ repo dipakai
lewat JOWO_PUSTAKA.
"""
import json
import os
import select
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO")
            or OYOD / "asil" / "jowo")
GAGAL = []
CACAH = 0

KATA57 = [
    "nulis", "iki", "yen", "liyane", "nalika", "kanggo", "ing",
    "nganti", "fungsi", "mbalekake", "bener", "salah", "lan",
    "utawa", "ora", "wangun", "pamilih", "cocogake", "owah",
    "nganggo", "dadi",
    "watak", "nglakoni", "awake", "Awake", "kosong", "wadah",
    "bebarengan", "ngenteni", "njero", "turunan", "jinising",
    "nyekel", "pindhah", "dinamis", "simbol", "variadic",
    "selawase", "mandheg", "terusake", "tetep", "publik",
    "modul", "makro", "bebaya", "njaba", "ngasilake", "coba",
    "gabungan", "paket", "gawan", "ngendi", "dhewe", "tandha",
    "abstrak", "warisan", "aman",
]

ISI_MODUL = (
    'fungsi salam_kanggo(jeneng: tulisan) -> tulisan:\n'
    '    mbalekake "salam " + jeneng\n'
    '\n'
    'tetep WATES: utuh = 10\n'
)

# Baris 0-based: 0 impor, 2 fungsi sapa, 5 fungsi angka,
# 6 mbalekake salah tipe, 8 wadah umom, 9 bolean,
# 10 pemakaian sapa, 12 pemakaian modulku.salam_kanggo.
ISI_ALA = (
    'nganggo "modulku.jowo" dadi modulku\n'
    '\n'
    'fungsi sapa(jeneng: tulisan) -> tulisan:\n'
    '    mbalekake "halo " + jeneng\n'
    '\n'
    'fungsi angka() -> utuh:\n'
    '    mbalekake "teks"\n'
    '\n'
    'wadah umom cacah: atom_utuh = gawe_atom(0)\n'
    'iki tandha: bolean = bener\n'
    'iki pesen = sapa("Arin")\n'
    'nulis pesen\n'
    'nulis modulku.salam_kanggo(pesen)\n'
)
ISI_BENER = ISI_ALA.replace('mbalekake "teks"', 'mbalekake 42')


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


class KlienLsp:
    """Klien LSP stdio minimal dengan bingkai Content-Length."""

    def __init__(self, env, cwd):
        self.proses = subprocess.Popen(
            [str(JOWO), "lsp"], stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            env=env, cwd=str(cwd))
        self.sisa = b""
        self.id_berikut = 0
        self.kabari = []

    def kirim_mentah(self, data):
        self.proses.stdin.write(data)
        self.proses.stdin.flush()

    def kirim(self, pesen):
        isi = json.dumps(pesen).encode()
        self.kirim_mentah(b"Content-Length: %d\r\n\r\n" % len(isi) + isi)

    def waca_siji(self, wates=30):
        pungkasan = time.time() + wates
        while True:
            pisah = self.sisa.find(b"\r\n\r\n")
            if pisah >= 0:
                sirah = self.sisa[:pisah].decode("ascii", "replace")
                dawa = None
                for baris in sirah.split("\r\n"):
                    if baris.lower().startswith("content-length:"):
                        dawa = int(baris.split(":", 1)[1].strip())
                if dawa is None:
                    raise AssertionError(f"sirah tanpa Content-Length: {sirah!r}")
                if len(self.sisa) >= pisah + 4 + dawa:
                    isi = self.sisa[pisah + 4:pisah + 4 + dawa]
                    self.sisa = self.sisa[pisah + 4 + dawa:]
                    return json.loads(isi.decode())
            turah = pungkasan - time.time()
            if turah <= 0:
                raise AssertionError("wates wektu ngenteni pesen LSP")
            siap, _, _ = select.select([self.proses.stdout], [], [], turah)
            if not siap:
                raise AssertionError("wates wektu ngenteni pesen LSP")
            potongan = os.read(self.proses.stdout.fileno(), 65536)
            if not potongan:
                raise AssertionError("server LSP nutup stdout durung wektune")
            self.sisa += potongan

    def panjaluk(self, cara, params):
        self.id_berikut += 1
        idku = self.id_berikut
        self.kirim({"jsonrpc": "2.0", "id": idku, "method": cara,
                    "params": params})
        while True:
            pesen = self.waca_siji()
            if pesen.get("id") == idku:
                return pesen
            self.kabari.append(pesen)

    def kabari_kirim(self, cara, params):
        self.kirim({"jsonrpc": "2.0", "method": cara, "params": params})

    def ngenteni_diagnostik(self, uri, wates=30):
        """Tunggu publishDiagnostics untuk uri; kabari lain disimpan."""
        for i, pesen in enumerate(self.kabari):
            if (pesen.get("method") == "textDocument/publishDiagnostics"
                    and pesen.get("params", {}).get("uri") == uri):
                return self.kabari.pop(i)["params"]["diagnostics"]
        pungkasan = time.time() + wates
        while time.time() < pungkasan:
            pesen = self.waca_siji(wates=max(1, pungkasan - time.time()))
            if (pesen.get("method") == "textDocument/publishDiagnostics"
                    and pesen.get("params", {}).get("uri") == uri):
                return pesen["params"]["diagnostics"]
            self.kabari.append(pesen)
        raise AssertionError(f"diagnostik kanggo {uri} ora teka")

    def rampung(self, wates=15):
        try:
            return self.proses.wait(timeout=wates)
        except subprocess.TimeoutExpired:
            self.proses.kill()
            raise AssertionError("server LSP ora metu")


def lingkungan(omah):
    return dict(os.environ, HOME=str(omah),
                JOWO_PUSTAKA=str(OYOD / "pustaka"),
                JOWO_BIN=str(JOWO))


def uji_lsp(w):
    proyek = w / "proyek"
    proyek.mkdir()
    (proyek / "modulku.jowo").write_text(ISI_MODUL)
    (proyek / "inti.jowo").write_text(ISI_ALA)
    uri = (proyek / "inti.jowo").as_uri()
    uri_modul = (proyek / "modulku.jowo").as_uri()
    env = lingkungan(w / "omah")

    # Permintaan sebelum initialize dijawab -32002, lalu
    # initialize yang sah tetap diterima sesudahnya.
    k = KlienLsp(env, proyek)
    try:
        wangsul = k.panjaluk("textDocument/hover", {
            "textDocument": {"uri": uri},
            "position": {"line": 0, "character": 0}})
        priksa("panjaluk sadurunge initialize -32002",
               wangsul.get("error", {}).get("code") == -32002,
               repr(wangsul))

        wangsul = k.panjaluk("initialize", {
            "processId": None, "rootUri": proyek.as_uri(),
            "capabilities": {}})
        asil = wangsul.get("result", {})
        kap = asil.get("capabilities", {})
        priksa("initialize capabilities jujur",
               kap.get("textDocumentSync", {}).get("openClose") is True
               and kap.get("textDocumentSync", {}).get("change") == 1
               and kap.get("completionProvider", {}).get(
                   "triggerCharacters") == ["."]
               and kap.get("hoverProvider") is True
               and kap.get("definitionProvider") is True
               and asil.get("serverInfo", {}).get("name") == "jowo-lsp",
               repr(asil))
        k.kabari_kirim("initialized", {})

        # didOpen berkas salah: diagnostik Hansip posisi benar.
        k.kabari_kirim("textDocument/didOpen", {"textDocument": {
            "uri": uri, "languageId": "jowo", "version": 1,
            "text": ISI_ALA}})
        diag = k.ngenteni_diagnostik(uri)
        priksa("didOpen salah -> siji diagnostik Hansip",
               len(diag) == 1 and diag[0].get("severity") == 1
               and diag[0].get("source") == "Hansip", repr(diag))
        if diag:
            rentang = diag[0].get("range", {})
            priksa("diagnostik posisi 0-based baris 6 kolom 4..13",
                   rentang.get("start") == {"line": 6, "character": 4}
                   and rentang.get("end") == {"line": 6, "character": 13},
                   repr(rentang))
            pesen = diag[0].get("message", "")
            priksa("diagnostik pesen Bosok+Sebabe+Ndandani",
                   "Bosok! Kode mu bosok!" in pesen
                   and "Sebabe:" in pesen and "Ndandani:" in pesen,
                   pesen[:200])

        # didChange berentang memperbaiki -> diagnostik kosong.
        k.kabari_kirim("textDocument/didChange", {
            "textDocument": {"uri": uri, "version": 2},
            "contentChanges": [{
                "range": {"start": {"line": 6, "character": 4},
                          "end": {"line": 6, "character": 20}},
                "text": "mbalekake 42"}]})
        diag = k.ngenteni_diagnostik(uri)
        priksa("didChange ndandani -> diagnostik kosong",
               diag == [], repr(diag))

        # didSave dengan teks salah lagi, lalu didChange penuh
        # membetulkan: dua jalur sinkron sama-sama didiagnosa.
        k.kabari_kirim("textDocument/didSave", {
            "textDocument": {"uri": uri}, "text": ISI_ALA})
        diag = k.ngenteni_diagnostik(uri)
        priksa("didSave teks salah -> diagnostik bali",
               len(diag) == 1, repr(diag))
        k.kabari_kirim("textDocument/didChange", {
            "textDocument": {"uri": uri, "version": 3},
            "contentChanges": [{"text": ISI_BENER}]})
        diag = k.ngenteni_diagnostik(uri)
        priksa("didChange wutuh ndandani -> diagnostik kosong",
               diag == [], repr(diag))

        # Completion awalan kosong di dokumen kosong: 57 persis.
        uri_kosong = (proyek / "kosong.jowo").as_uri()
        k.kabari_kirim("textDocument/didOpen", {"textDocument": {
            "uri": uri_kosong, "languageId": "jowo", "version": 1,
            "text": ""}})
        k.ngenteni_diagnostik(uri_kosong)
        wangsul = k.panjaluk("textDocument/completion", {
            "textDocument": {"uri": uri_kosong},
            "position": {"line": 0, "character": 0}})
        butir = wangsul.get("result", {}).get("items", [])
        kata = [b["label"] for b in butir
                if b.get("detail", "").startswith(
                    ("kata inti", "kata resmi", "kata kontekstual"))]
        priksa("completion 57 tembung kunci persis",
               sorted(kata) == sorted(KATA57) and len(KATA57) == 57,
               f"{len(kata)}: {sorted(set(KATA57) ^ set(kata))}")
        label = {b["label"]: b for b in butir}
        priksa("completion umom/wadah umom dudu kata ke-58",
               "umom" in label and "wadah umom" in label
               and "bukan kata" in label["umom"].get("detail", "")
               and "umom" not in kata, repr(sorted(label)[:5]))
        priksa("completion bolean jinising kanthi label jujur",
               "bolean" in label
               and "bukan kata kunci" in label["bolean"].get("detail", ""),
               repr(label.get("bolean")))

        # Completion awalan "sa": kata, tipe, simbol berkas.
        k.kabari_kirim("textDocument/didChange", {
            "textDocument": {"uri": uri, "version": 4},
            "contentChanges": [{"text": ISI_BENER + "sa\n"}]})
        k.ngenteni_diagnostik(uri)
        wangsul = k.panjaluk("textDocument/completion", {
            "textDocument": {"uri": uri},
            "position": {"line": 13, "character": 2}})
        butir = wangsul.get("result", {}).get("items", [])
        jeneng = [b["label"] for b in butir]
        priksa("completion awalan sa: salah+sambungan+sapa",
               jeneng == ["salah", "sambungan", "sapa"], repr(jeneng))
        priksa("completion textEdit ngganti awalan",
               bool(butir) and butir[0].get("textEdit", {}).get(
                   "range") == {"start": {"line": 13, "character": 0},
                                "end": {"line": 13, "character": 2}}
               and butir[0]["textEdit"].get("newText") == "salah",
               repr(butir[:1]))

        # Completion anggota modul lokal sesudah titik.
        k.kabari_kirim("textDocument/didChange", {
            "textDocument": {"uri": uri, "version": 5},
            "contentChanges": [{"text": ISI_BENER + "nulis modulku.\n"}]})
        k.ngenteni_diagnostik(uri)
        wangsul = k.panjaluk("textDocument/completion", {
            "textDocument": {"uri": uri},
            "position": {"line": 13, "character": 14}})
        jeneng = [b["label"] for b in
                  wangsul.get("result", {}).get("items", [])]
        priksa("completion anggota modul lokal sawise titik",
               "salam_kanggo" in jeneng and "WATES" in jeneng,
               repr(jeneng))

        # Kembalikan isi benar untuk hover/definition.
        k.kabari_kirim("textDocument/didChange", {
            "textDocument": {"uri": uri, "version": 6},
            "contentChanges": [{"text": ISI_BENER}]})
        k.ngenteni_diagnostik(uri)

        def hover(baris, kolom):
            w_ = k.panjaluk("textDocument/hover", {
                "textDocument": {"uri": uri},
                "position": {"line": baris, "character": kolom}})
            asil_ = w_.get("result")
            if not asil_:
                return ""
            return asil_.get("contents", {}).get("value", "")

        priksa("hover wadah kata resmi",
               "kata resmi tambahan" in hover(8, 2), hover(8, 2))
        teks_umom = hover(8, 8)
        priksa("hover umom pengubah dudu kata ke-58",
               "bukan kata kunci ke-58" in teks_umom, teks_umom)
        priksa("hover bolean jinising dudu kata kunci",
               "bukan kata kunci" in hover(9, 14), hover(9, 14))
        priksa("hover simbol sapa nuduhake definisi",
               "fungsi sapa" in hover(10, 13), hover(10, 13))
        priksa("hover tembung ora dikenal null",
               hover(10, 19) == "", repr(hover(10, 19)))

        def definition(baris, kolom):
            w_ = k.panjaluk("textDocument/definition", {
                "textDocument": {"uri": uri},
                "position": {"line": baris, "character": kolom}})
            return w_.get("result")

        lok = definition(10, 13)
        priksa("definition sapa menyang baris 2 kolom 7",
               lok == {"uri": uri, "range": {
                   "start": {"line": 2, "character": 7},
                   "end": {"line": 2, "character": 11}}}, repr(lok))
        lok = definition(12, 16)
        priksa("definition anggota modul menyang berkas modul",
               lok == {"uri": uri_modul, "range": {
                   "start": {"line": 0, "character": 7},
                   "end": {"line": 0, "character": 19}}}, repr(lok))
        lok = definition(12, 8)
        priksa("definition alias menyang token alias kolom 28",
               lok == {"uri": uri, "range": {
                   "start": {"line": 0, "character": 28},
                   "end": {"line": 0, "character": 35}}}, repr(lok))
        priksa("definition tembung ora dikenal null",
               definition(10, 19) is None, repr(definition(10, 19)))

        # Cara tak dikenal dan JSON rusak: server tetap hidup.
        wangsul = k.panjaluk("textDocument/references", {
            "textDocument": {"uri": uri},
            "position": {"line": 0, "character": 0}})
        priksa("cara ora dikenal -32601",
               wangsul.get("error", {}).get("code") == -32601,
               repr(wangsul))
        rusak = b"{iki dudu json"
        k.kirim_mentah(b"Content-Length: %d\r\n\r\n" % len(rusak) + rusak)
        pesen = k.waca_siji()
        priksa("JSON rusak -32700 id null",
               pesen.get("error", {}).get("code") == -32700
               and pesen.get("id") is None, repr(pesen))
        priksa("server isih urip sawise JSON rusak",
               "kata resmi" in hover(8, 2), hover(8, 2))

        # didClose membersihkan diagnostik dokumen itu.
        k.kabari_kirim("textDocument/didClose",
                       {"textDocument": {"uri": uri}})
        diag = k.ngenteni_diagnostik(uri)
        priksa("didClose ngresiki diagnostik", diag == [], repr(diag))

        wangsul = k.panjaluk("shutdown", None)
        priksa("shutdown wangsulan null",
               wangsul.get("result") is None and "error" not in wangsul,
               repr(wangsul))
        k.kabari_kirim("exit", None)
        priksa("exit sawise shutdown kode 0", k.rampung() == 0)
    finally:
        if k.proses.poll() is None:
            k.proses.kill()

    # Exit tanpa shutdown: kode 1.
    k = KlienLsp(env, proyek)
    try:
        k.panjaluk("initialize", {"capabilities": {}})
        k.kabari_kirim("exit", None)
        priksa("exit tanpa shutdown kode 1", k.rampung() == 1)
    finally:
        if k.proses.poll() is None:
            k.proses.kill()

    # Bingkai tanpa Content-Length sah: -32700 lalu berhenti 1.
    k = KlienLsp(env, proyek)
    try:
        k.kirim_mentah(b"Sirah-Aneh: 1\r\n\r\n{}")
        pesen = k.waca_siji()
        priksa("bingkai tanpa Content-Length -32700",
               pesen.get("error", {}).get("code") == -32700, repr(pesen))
        priksa("bingkai rusak server mandheg kode 1", k.rampung() == 1)
    finally:
        if k.proses.poll() is None:
            k.proses.kill()

    # Berkas sementara diagnostik tidak tertinggal di proyek.
    turah = sorted(p.name for p in proyek.iterdir())
    priksa("ora ana berkas sauntara LSP ketinggalan",
           turah == ["inti.jowo", "modulku.jowo"], repr(turah))


def uji_sumber():
    a = (OYOD / "kompiler/kata_kunci_data.jowo").read_bytes()
    b = (OYOD / "ide-jowo/src/kata_kunci.jowo").read_bytes()
    priksa("loro salinan modul data kata padha persis byte", a == b)
    indeks = (OYOD / "ide-jowo/aset-raster/index.html").read_text()
    priksa("aset raster ana lengkap-wrap lan pintasan",
           'id="lengkap-wrap"' in indeks
           and "ctrl+spasi" in indeks and "ctrl+enter" in indeks
           and 'id="lengkap"' in indeks)
    gaya = (OYOD / "ide-jowo/aset-raster/gaya.css").read_text()
    priksa("gaya raster ana kelas lengkap-baris",
           ".lengkap-baris" in gaya)


def muatan_jowo(pesen):
    """JSON muatan sebagai literal tulisan Jowo yang aman."""
    teks = json.dumps(pesen, ensure_ascii=False)
    return '"' + teks.replace("\\", "\\\\").replace('"', '\\"') + '"'


def uji_harness_ide(w):
    proyek = w / "proyek-ide"
    proyek.mkdir()
    (proyek / "modulku.jowo").write_text(ISI_MODUL)
    (proyek / "inti.jowo").write_text(ISI_BENER)
    isi_sa = ISI_BENER + "sa"
    isi_titik = ISI_BENER + "nulis modulku."
    isi_kosong_awalan = ISI_BENER + "\n"

    def owah(isi):
        return {"_prentah": "ide-raster", "_kejadian": "owah",
                "_sumber": "kode", "kode": isi,
                "_caret": str(len(isi))}

    def pencet(jeneng, isi):
        return {"_prentah": "ide-raster", "_kejadian": "pencet",
                "_sumber": "lengkap-wrap", "_pencet": jeneng,
                "kode": isi, "_caret": str(len(isi))}

    langkah = [
        ("OWAH_SA", owah(isi_sa)),
        ("PANAH1", pencet("ctrl+panah-ngisor", isi_sa)),
        ("PANAH2", pencet("ctrl+panah-ngisor", isi_sa)),
        ("ENTER", pencet("ctrl+enter", isi_sa)),
        ("OWAH_TITIK", owah(isi_titik)),
        ("KLIK", {"_prentah": "lengkap-pilih", "_kejadian": "klik",
                  "_sumber": "lengkap", "_data": "0",
                  "kode": isi_titik, "_caret": str(len(isi_titik))}),
        ("OWAH_SA2", owah(isi_sa)),
        ("ESC", pencet("esc", isi_sa)),
        ("OWAH_KOSONG", owah(isi_kosong_awalan)),
        ("CTRL_SPASI", pencet("ctrl+spasi", isi_kosong_awalan)),
    ]
    baris = [
        f'nganggo "{OYOD}/ide-jowo/src/raster.jowo" dadi raster',
        'raster.wiwit_kahanan_raster("hitam-perak", "raster", '
        f'"linux-x86_64", bener, bener, "{proyek}", "{proyek}", '
        f'"{proyek}/inti.jowo")',
    ]
    for jeneng, pesen in langkah:
        baris.append(
            f'nulis "{jeneng}:" + raster.pangolah_raster({muatan_jowo(pesen)})')
    harness = w / "harness_lengkap.jowo"
    harness.write_text("\n".join(baris) + "\n")
    env = lingkungan(w / "omah-ide")
    (w / "omah-ide").mkdir(exist_ok=True)
    asil = subprocess.run([str(JOWO), str(harness)],
                          capture_output=True, text=True, timeout=600,
                          env=env, cwd=str(proyek))
    priksa("harness IDE Raster mlaku tanpa galat",
           asil.returncode == 0, asil.stderr[-500:] + asil.stdout[-500:])
    balasan = {}
    for baris_weton in asil.stdout.splitlines():
        for jeneng, _ in langkah:
            if baris_weton.startswith(jeneng + ":"):
                try:
                    balasan[jeneng] = json.loads(
                        baris_weton[len(jeneng) + 1:])
                except json.JSONDecodeError:
                    balasan[jeneng] = {}
    if asil.returncode != 0:
        return

    def larik(jeneng):
        return balasan.get(jeneng, {}).get("dhaptar", {}).get(
            "lengkap", {}).get("larik", [])

    def teks_larik(jeneng):
        return [b.get("teks", "") for b in larik(jeneng)]

    priksa("IDE owah awalan sa nampilake saran",
           any(t.startswith("sapa") for t in teks_larik("OWAH_SA"))
           and any(t.startswith("salah") for t in teks_larik("OWAH_SA"))
           and balasan.get("OWAH_SA", {}).get("kelas_copot", {}).get(
               "lengkap-wrap") == "didhelikake",
           repr(teks_larik("OWAH_SA")))
    priksa("IDE Ctrl+Panah milih baris sabanjure",
           balasan.get("PANAH1", {}).get("dhaptar", {}).get(
               "lengkap", {}).get("kapilih") == 1
           and balasan.get("PANAH2", {}).get("dhaptar", {}).get(
               "lengkap", {}).get("kapilih") == 2,
           repr(balasan.get("PANAH2"))[:300])
    kode_enter = balasan.get("ENTER", {}).get("nilai", {}).get("kode", "")
    priksa("IDE Ctrl+Enter nyisipake sapa lan caret pindhah",
           kode_enter == ISI_BENER + "sapa"
           and balasan.get("ENTER", {}).get("kursor", {}).get("kode")
           == [len(kode_enter), len(kode_enter)],
           repr(kode_enter[-40:]))
    priksa("IDE anggota modul lokal sawise titik",
           any(t.startswith("salam_kanggo")
               for t in teks_larik("OWAH_TITIK"))
           and any(t.startswith("WATES") for t in teks_larik("OWAH_TITIK")),
           repr(teks_larik("OWAH_TITIK")))
    kode_klik = balasan.get("KLIK", {}).get("nilai", {}).get("kode", "")
    priksa("IDE klik baris nyisipake anggota modul",
           kode_klik == isi_titik + "salam_kanggo",
           repr(kode_klik[-40:]))
    priksa("IDE Esc nutup daftar saran",
           balasan.get("ESC", {}).get("kelas_tambah", {}).get(
               "lengkap-wrap") == "didhelikake"
           and larik("ESC") == [], repr(balasan.get("ESC"))[:300])
    teks_spasi = teks_larik("CTRL_SPASI")
    priksa("IDE Ctrl+Space awalan kosong nampilake 57+",
           len(teks_spasi) >= 57
           and any(t.startswith("nulis") for t in teks_spasi)
           and any(t.startswith("wadah umom") for t in teks_spasi)
           and any(t.startswith("umom") for t in teks_spasi),
           f"{len(teks_spasi)} larik")


def main():
    if not JOWO.is_file():
        print(f"GAGAL binari jowo ora ketemu: {JOWO} "
              "(setel JOWO=/jalur/jowo)")
        return 1
    priksa("dhaptar kata uji cacah 57", len(KATA57) == 57)
    uji_sumber()
    with tempfile.TemporaryDirectory(prefix="lsp045-") as w:
        w = Path(w)
        (w / "omah").mkdir()
        uji_lsp(w)
        uji_harness_ide(w)
    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus")
    if GAGAL:
        print("Gagal:", ", ".join(GAGAL))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
