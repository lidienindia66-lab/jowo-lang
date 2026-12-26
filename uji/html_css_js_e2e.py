#!/usr/bin/env python3
"""E2E modul html/css/javascript v0.21.0 (bagian 1 framework situs).

Yang dibuktikan nyata, bukan hanya dibaca: program .jowo kecil yang
mengimpor ketiga modul baku dikompile dan dijalankan, halamannya
diurai dengan html.parser (satu <script>, tanpa atribut on..., formulir
dan tabel utuh), escaping XSS teks/atribut/URL diuji satu-satu
(javascript:, tab di tengah skema, data:text/html, data:image yang
resik, atribut style/srcdoc/onclick dibuang, unsur script ditolak),
CSS terang/gelap/otomatis/responsif tanpa CDN dan aturan sendiri yang
tervalidasi, lalu JavaScript HASILNYA dijalankan di Node dengan DOM
tiruan dan fetch tiruan: klik, ubah teks, tampil/sembunyi, saring
tabel, GET JSON, isi tabel JSON lewat textContent, POST JSON formulir
(termasuk sirah X-Tandha-CSRF dan centhang yang tidak dicentang),
galat HTTP jadi pesen, validasi formulir, dan confirm; fetch-nya juga
sekali ke server HTTP lokal sungguhan di 127.0.0.1 (GET dan POST).

Plus: nama baku dipesan (html.jowo lokal tidak menimpa), berkas
pustaka benar-benar dibaca dan cache berubah bila salinannya berubah,
alias `dadi js`, tipe salah dan fungsi yang tidak ada ditolak
sebelum rustc, rapikake --priksa dan peling --kenceng di ketiga berkas
pustaka. Node yang tidak ada dilewati dengan sebab tertulis.

Jalankan: python3 uji/html_css_js_e2e.py [jalur-jowo]
Tanpa argumen: bangun asil/jowo dulu, seperti rangkaian lain.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))
for _kunci in ("JOWO_DALAN", "JOWO_PUSTAKA", "JOWO_TANPA_CACHE",
               "WOJO_DALAN", "WOJO_PUSTAKA", "WOJO_TANPA_CACHE"):
    ENV.pop(_kunci, None)
GAGAL = []
LEWATI = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng
          + ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


def lewati(jeneng, sebab):
    LEWATI.append(jeneng)
    print(f"LEWATI {jeneng}: {sebab}")


def gawe(wadhah, relatif, isi):
    berkas = wadhah / relatif
    berkas.parent.mkdir(parents=True, exist_ok=True)
    berkas.write_text(isi, encoding="utf-8")
    return berkas


def lakokake(prentah, env=None, wates=120, cwd=None):
    return subprocess.run([str(p) for p in prentah], capture_output=True,
                          text=True, env=dict(ENV, **(env or {})),
                          timeout=wates, cwd=cwd)


def kompile_mlaku(sumber, env=None):
    binari = Path(sumber).with_suffix(".binari")
    asil = lakokake([JOWO, sumber, "-o", binari], env=env)
    if asil.returncode != 0:
        return None, asil.stdout + asil.stderr
    r = lakokake([binari], env=env, wates=30)
    return r, r.stdout + r.stderr


def ditolak(jeneng, sumber, bageyan=()):
    asil = lakokake([JOWO, sumber, "-o", Path(sumber).with_suffix(".binari")])
    weton = asil.stdout + asil.stderr
    priksa(jeneng, asil.returncode != 0 and all(b in weton for b in bageyan)
           and "rustc" not in weton,
           f"kode {asil.returncode}, bageyan {bageyan!r}\nweton:\n{weton}")


# Program uji utama. Dhata pangguna sing mbebayani sengaja dilebokake
# ing judhul, jeneng, isi isian, lan tautan.
UTAMA = r'''nganggo html
nganggo css
nganggo javascript dadi js

fungsi naskah_kaca() -> tulisan:
    iki bageyan: dhaptar<tulisan> = []
    tambah(bageyan, js.muat_json("/api/ringkesan", "ringkesan", "ringkesan", "status"))
    tambah(bageyan, js.isi_tabel_json("/api/absensi", "tabel-absensi", ["nama", "kahanan"], "Belum ada data.", "status"))
    tambah(bageyan, js.saring_tabel("golek", "tabel-absensi"))
    tambah(bageyan, js.nalika_klik("tombol-ganti", [js.ganti_katon("panel"), js.atur_tulisan("ringkesan", "Panel diganti </script>"), js.tambah_kelas("panel", "jowo-adoh")]))
    tambah(bageyan, js.kirim_formulir_json("formulir-absen", "/api/absensi", "status", "Absensi tersimpan.", salah))
    tambah(bageyan, js.kirim_json_klik("tombol-masuk", "/api/masuk", [("id", "7"), ("kahanan", "masuk")], "status", "Sudah masuk.", salah))
    tambah(bageyan, js.priksa_formulir("formulir-biyasa", "status", "Isian wajib belum diisi."))
    tambah(bageyan, js.mesthekake_formulir("formulir-busak", "Hapus catatan ini?"))
    mbalekake js.naskah(bageyan)

fungsi kaca_absensi() -> tulisan:
    iki awak: dhaptar<tulisan> = []
    tambah(awak, html.navigasi("Absensi", "/", [("/", "Beranda"), ("/dhata", "Data"), ("javascript:alert(1)", "Jahat")]))
    iki isi: dhaptar<tulisan> = []
    tambah(isi, html.judhul(1, "Absensi <script>alert(1)</script>"))
    tambah(isi, html.panggon_pesen("status"))
    tambah(isi, html.unsur("p", [("id", "ringkesan")], []))
    tambah(isi, html.isian("golek", "Cari nama", "search", "", "Ketik nama", salah))
    tambah(isi, html.tabel("tabel-absensi", ["Nama", "Status"], [["Arin <b>ꦧꦱ</b>", "Hadir"], ["Budi", "Telat"]], "Belum ada data."))
    tambah(isi, html.tombol_tumindak("tombol-ganti", "Tampilkan panel", "biyasa"))
    tambah(isi, html.unsur("div", [("id", "panel"), ("onclick", "alert(1)"), ("style", "color:red")], [html.paragraf("Isi panel")]))
    iki formulir: dhaptar<tulisan> = []
    tambah(formulir, html.isian_dhelik("tandha_csrf", "tandha-uji"))
    tambah(formulir, html.isian("nama", "Nama", "text", "\"><script>alert(2)</script>", "", bener))
    tambah(formulir, html.isian("tanggal", "Tanggal", "date", "2026-12-15", "", bener))
    tambah(formulir, html.pilihan("kahanan", "Status", [("hadir", "Hadir"), ("izin", "Izin <i>")], "izin", bener))
    tambah(formulir, html.centhang("lembur", "Lembur", "ya", salah))
    tambah(formulir, html.papan_tulisan("cathetan", "Catatan", "</textarea><script>", 3, salah))
    tambah(formulir, html.tombol("Simpan", "utama"))
    tambah(isi, html.kertu("Catat absensi", [html.formulir("formulir-absen", "/absensi", "POST", formulir)]))
    tambah(isi, html.tombol_tumindak("tombol-masuk", "Absen masuk", "utama"))
    tambah(isi, html.formulir("formulir-biyasa", "/biyasa", "POST", [html.isian("jeneng", "Nama", "text", "", "", bener), html.tombol("Kirim", "biyasa")]))
    tambah(isi, html.formulir("formulir-busak", "/busak", "POST", [html.tombol("Hapus", "mbebayani")]))
    tambah(awak, html.isi_utama(isi))
    tambah(awak, html.sikil("Absensi Jowo"))
    mbalekake html.kaca("Absensi <b>", "id", css.gaya("otomatis"), naskah_kaca(), awak)

nulis "===KACA==="
nulis kaca_absensi()
nulis "===AMAN==="
nulis "lolos=" + html.lolos("<a href=\"x\">&ꦧꦱ</a>")
nulis "atribut=" + html.lolos_atribut("\"'&<>")
nulis "js=" + html.alamat_aman("javascript:alert(1)")
nulis "js_gedhe=" + html.alamat_aman("  JaVaScRiPt:alert(1)  ")
nulis "js_tab=" + html.alamat_aman("java\tscript:alert(1)")
nulis "data_html=" + html.alamat_aman("data:text/html,<script>alert(1)</script>")
nulis "data_svg=" + html.alamat_aman("data:image/svg+xml;base64,PHN2Zz4=")
nulis "data_png=" + html.alamat_aman("data:image/png;base64,iVBORw0KGgo=")
nulis "data_png_rusak=" + html.alamat_aman("data:image/png;base64,abc\"onerror=")
nulis "vbscript=" + html.alamat_aman("vbscript:x")
nulis "berkas=" + html.alamat_aman("file:///etc/passwd")
nulis "relatif=" + html.alamat_aman("/absensi?dina=2026-12-15&kaca=2")
nulis "https=" + html.alamat_aman("https://contoh.id/a b")
nulis "mailto=" + html.alamat_aman("mailto:arin@contoh.id")
nulis "tel=" + html.alamat_aman("tel:+6281200000000")
nulis "kosong=" + html.alamat_aman("   ")
nulis "titik_loro_dalan=" + html.alamat_aman("/wektu/08:00")
nulis "unsur_script=[" + html.unsur("script", [], ["alert(1)"]) + "]"
nulis "unsur_iframe=[" + html.unsur("iframe", [("src", "https://contoh.id")], []) + "]"
nulis "atribut_on=[" + html.atribut("onclick", "alert(1)") + "]"
nulis "atribut_srcdoc=[" + html.atribut("srcdoc", "<b>") + "]"
nulis "atribut_rusak=[" + html.atribut("id\" onclick=\"x", "y") + "]"
nulis "atribut_href=" + html.atribut("href", "javascript:alert(1)")
nulis "kelas_suntik=" + html.wadhah("jowo-kertu\" onclick=\"alert(1)", [html.paragraf("x")])
nulis "judhul_jepit=" + html.judhul(9, "Cilik") + html.judhul(0, "Gedhe")
nulis "tabel_kosong=" + html.tabel("", ["Nama", "Status"], [], "Belum ada <data>.")
nulis "tabel_html=" + html.tabel_html("", ["Nama", "Status"], [[html.lolos("Arin <b>"), html.tandha_kahanan("Hadir", "sukses")]], "Kosong.")
nulis "gambar=" + html.gambar("/foto.png", "Foto \"Arin\"")
nulis "dhaptar=" + html.dhaptar_ora_urut(["<siji>", "loro"]) + html.dhaptar_urut(["siji"])
nulis "pesen=" + html.pesen("galat", "Galat <b>") + html.pesen("sukses", "Beres")
nulis "mentah=" + html.mentah_ora_aman("<b>dipercaya</b>")
nulis "basa_rusak=" + html.kaca("X", "id\" onclick=\"x", "", "", [])
nulis "tulisan_js=" + js.tulisan_js("</script>\";alert(1);// & ' \\ \t ꦧTANDHA-2028")
nulis "alih_jahat=" + js.alih("javascript:alert(1)")
nulis "===CSS==="
nulis "padhang_utama=" + css.gaya_warna("padhang", "#0b6e4f")
nulis "===CSS-PETENG==="
nulis css.gaya("peteng")
nulis "===CSS-ATURAN==="
nulis "sah=" + css.aturan(".cathetan > p", [("color", "#555555"), ("margin-top", "1rem"), ("--jowo-utama", "#0b6e4f")])
nulis "url_dibuwang=[" + css.aturan(".x", [("background", "url(https://jahat.id/x)")]) + "]"
nulis "sasaran_rusak=[" + css.aturan(".x{color:red}", [("color", "red")]) + "]"
nulis "isi_suntik=[" + css.aturan(".x", [("color", "red;}body{display:none")]) + "]"
nulis "layar=" + css.aturan_layar(600, [css.aturan(".cathetan", [("font-size", ".9rem")]), "@import 'jahat';"])
nulis "warna_rusak=" + css.gaya_warna("padhang", "red;}body{display:none")
'''

NODE_HARNESS = r'''
'use strict';
const fs = require('fs');
class El {
  constructor(tag) {
    this.tagName = tag; this.children = []; this.listeners = {};
    this._text = ''; this.hidden = false; this.value = ''; this.className = '';
    this.elements = []; this.tBodies = null; this.focused = false;
    const k = new Set();
    this.classList = { add: s => k.add(s), remove: s => k.delete(s), has: s => k.has(s) };
  }
  get textContent() { return this.children.length ? this.children.map(c => c.textContent).join('') : this._text; }
  set textContent(v) { this._text = String(v); if (v === '') this.children = []; }
  get rows() { return this.children; }
  appendChild(c) { this.children.push(c); return c; }
  addEventListener(t, f) { (this.listeners[t] = this.listeners[t] || []).push(f); }
  fire(t) { const e = { prevented: false, preventDefault() { this.prevented = true; } };
            (this.listeners[t] || []).forEach(f => f(e)); return e; }
  focus() { this.focused = true; }
}
const unsur = {};
function gawe(id, tag) { const e = new El(tag || 'div'); unsur[id] = e; return e; }
const status = gawe('status'); status.hidden = true;
const ringkesan = gawe('ringkesan', 'p');
const panel = gawe('panel');
const golek = gawe('golek', 'input');
const tabel = gawe('tabel-absensi', 'table'); tabel.tBodies = [new El('tbody')];
gawe('tombol-ganti', 'button'); gawe('tombol-masuk', 'button');
function isian(name, value, extra) { return Object.assign({ name, value, type: 'text', disabled: false }, extra || {}); }
const formulir = gawe('formulir-absen', 'form');
formulir.elements = [isian('tandha_csrf', 'tandha-uji', { type: 'hidden' }),
  isian('nama', 'Arin <b>'), isian('tanggal', '2026-12-15', { type: 'date' }),
  isian('kahanan', 'izin'), isian('lembur', 'ya', { type: 'checkbox', checked: false })];
formulir.checkValidity = () => true;
const biyasa = gawe('formulir-biyasa', 'form');
const jeneng = isian('jeneng', '   ', { required: true, focus() { this.focused = true; } });
biyasa.elements = [jeneng];
gawe('formulir-busak', 'form');
global.document = {
  getElementById: id => unsur[id] || null,
  createElement: tag => new El(tag),
  querySelector: s => s === 'input[name=tandha_csrf]' ? { value: 'tandha-uji' } : null,
};
global.location = { reload() { global.__momot = true; }, assign(u) { global.__alih = u; } };
let mesthi = false;
global.confirm = () => mesthi;
const panjaluk = [];
global.fetch = async (alamat, pilihan) => {
  panjaluk.push({ alamat, pilihan: pilihan || {} });
  const wangsul = (kode, dhata) => ({ ok: kode < 300, status: kode, text: async () => JSON.stringify(dhata) });
  if (alamat === '/api/ringkesan') return wangsul(200, { ringkesan: '3 hadir <b>saiki</b>' });
  if (alamat === '/api/absensi' && !(pilihan && pilihan.method))
    return wangsul(200, [{ nama: '<script>alert(1)</script>', kahanan: 'Hadir' },
                         { nama: 'Budi', kahanan: 'Telat' }]);
  if (alamat === '/api/absensi') return wangsul(201, { pesen: 'Tersimpan saka server.' });
  if (alamat === '/api/masuk') return wangsul(422, { galat: 'Sudah absen masuk.' });
  return wangsul(404, { galat: 'ora ketemu' });
};
const turu = () => new Promise(r => setTimeout(r, 20));
const asil = {};
(async () => {
  eval(fs.readFileSync(process.argv[2], 'utf8'));
  await turu();
  asil.ringkesan = ringkesan.textContent;
  asil.baris = tabel.tBodies[0].children.map(r => r.children.map(c => c.textContent));
  golek.value = 'budi'; golek.fire('input');
  asil.saring = tabel.tBodies[0].children.map(r => r.hidden);
  golek.value = ''; golek.fire('input');
  unsur['tombol-ganti'].fire('click');
  asil.panel_dhelik = panel.hidden;
  asil.panel_kelas = panel.classList.has('jowo-adoh');
  asil.ringkesan_klik = ringkesan.textContent;
  formulir.fire('submit'); await turu();
  asil.status_sukses = status.textContent;
  asil.status_kelas_sukses = status.className;
  unsur['tombol-masuk'].fire('click'); await turu();
  asil.status_galat = status.textContent;
  asil.status_kelas_galat = status.className;
  asil.priksa_dicegat = biyasa.fire('submit').prevented;
  asil.priksa_pesen = status.textContent;
  asil.priksa_fokus = !!jeneng.focused;
  asil.busak_dicegat = unsur['formulir-busak'].fire('submit').prevented;
  mesthi = true;
  asil.busak_oleh = !unsur['formulir-busak'].fire('submit').prevented;
  asil.panjaluk = panjaluk.map(p => ({ alamat: p.alamat, cara: p.pilihan.method || 'GET',
    sirah: p.pilihan.headers, awak: p.pilihan.body ? JSON.parse(p.pilihan.body) : null,
    kredensial: p.pilihan.credentials }));
  console.log(JSON.stringify(asil));
})().catch(e => { console.error(e && e.stack || e); process.exit(1); });
'''


NODE_HARNESS_LOKAL = r'''
'use strict';
const fs = require('fs');
class El {
  constructor() { this.listeners = {}; this.textContent = ''; this.hidden = false; this.className = ''; }
  addEventListener(t, f) { (this.listeners[t] = this.listeners[t] || []).push(f); }
  fire(t) { (this.listeners[t] || []).forEach(f => f({ preventDefault() {} })); }
}
const unsur = { status: new El(), ringkesan: new El(), tombol: new El() };
global.document = { getElementById: id => unsur[id] || null,
  createElement: () => new El(),
  querySelector: () => ({ value: 'tandha-uji' }) };
global.location = { reload() {}, assign() {} };
(async () => {
  eval(fs.readFileSync(process.argv[2], 'utf8'));
  await new Promise(r => setTimeout(r, 300));
  unsur.tombol.fire('click');
  await new Promise(r => setTimeout(r, 300));
  console.log(JSON.stringify({ ringkesan: unsur.ringkesan.textContent,
    status: unsur.status.textContent }));
})().catch(e => { console.error(e && e.stack || e); process.exit(1); });
'''


class Panggolek(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.unsur = []

    def handle_starttag(self, tag, attrs):
        self.unsur.append((tag, dict(attrs)))


def main():
    # Binari utama adalah binari Jowo hasil bootstrap; suite tidak
    # membangun kompiler sendiri dan tidak memakai Cargo/rustc.
    if not JOWO.is_file():
        print(f"binari Jowo bootstrap tidak ditemukan: {JOWO} "
              "(beri argumen jalur-jowo, setel JOWO_BIN/JOWO, "
              "atau letakkan hasil bootstrap di asil/jowo)")
        return 1
    w = Path(tempfile.mkdtemp(prefix="html-css-js-e2e-"))
    ENV["JOWO_CACHE"] = str(w / "cache")

    sumber = gawe(w / "utama", "utama.jowo", UTAMA.replace("TANDHA-2028", "\u2028"))
    r, weton = kompile_mlaku(sumber)
    priksa("program html+css+javascript kompile lan mlaku",
           r is not None and r.returncode == 0, weton[-3000:])
    if r is None or r.returncode != 0:
        print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus; gagal: {GAGAL}")
        return 1
    kaca = weton.split("===KACA===\n", 1)[1].split("\n===AMAN===\n", 1)[0]
    sisa = weton.split("\n===AMAN===\n", 1)[1]
    aman_teks, css_teks = sisa.split("\n===CSS===\n", 1)
    aman = {}
    for baris in aman_teks.splitlines():
        if "=" in baris and not baris.startswith("<"):
            kunci, isi = baris.split("=", 1)
            aman.setdefault(kunci, isi)

    # ---- Kaca: struktur, XSS, formulir --------------------------------
    p = Panggolek()
    p.feed(kaca)
    jeneng_unsur = [t for t, _ in p.unsur]
    priksa("kaca wutuh: doctype, basa id, viewport, siji script, siji style",
           kaca.startswith("<!doctype html>") and '<html lang="id">' in kaca
           and 'name="viewport"' in kaca and jeneng_unsur.count("script") == 1
           and jeneng_unsur.count("style") == 1 and "main" in jeneng_unsur,
           kaca[:600])
    priksa("XSS tulisan: judhul/jeneng/textarea dilolosake, Unicode utuh",
           "&lt;script&gt;alert(1)&lt;/script&gt;" in kaca
           and "<script>alert" not in kaca and "ꦧꦱ" in kaca
           and "&lt;/textarea&gt;&lt;script&gt;" in kaca, kaca)
    priksa("XSS atribut: isi isian ora bisa metu, tanpa on.../style",
           'value="&quot;&gt;&lt;script&gt;alert(2)&lt;/script&gt;"' in kaca
           and not any(a.startswith("on") or a == "style"
                       for _, attrs in p.unsur for a in attrs), kaca)
    priksa("tautan javascript: ing navigasi dadi #",
           '<a href="#">Jahat</a>' in kaca and "javascript:" not in kaca, kaca)
    formulir = [a for t, a in p.unsur if t == "form"]
    priksa("formulir: POST, CSRF ndhelik, required, selected, centhang",
           formulir[0].get("method") == "post"
           and formulir[0].get("action") == "/absensi"
           and 'type="hidden" name="tandha_csrf" value="tandha-uji"' in kaca
           and "required" in kaca and 'value="izin" selected' in kaca
           and 'type="checkbox"' in kaca and 'type="date"' in kaca, kaca)
    priksa("tabel lan komponen mawa kelas css sing cocog",
           all(k in kaca for k in ("jowo-navigasi", "jowo-utama", "jowo-kertu",
               "jowo-tabel-wadhah", "jowo-tabel", "jowo-formulir", "jowo-isian",
               "jowo-centhang", "jowo-tombol-utama", "jowo-tombol-mbebayani",
               "jowo-pesen", "jowo-sikil", 'id="tabel-absensi"')), kaca)

    # ---- Alamat lan lolos siji-siji ------------------------------------
    priksa("lolos tulisan/atribut persis",
           aman.get("lolos") == "&lt;a href=\"x\"&gt;&amp;ꦧꦱ&lt;/a&gt;"
           and aman.get("atribut") == "&quot;&#39;&amp;&lt;&gt;", str(aman))
    priksa("alamat mbebayani kabeh dadi #",
           all(aman.get(k) == "#" for k in ("js", "js_gedhe", "js_tab",
               "data_html", "data_svg", "data_png_rusak", "vbscript",
               "berkas", "kosong")), str(aman))
    priksa("alamat sah tetep: relatif, https, mailto, tel, data png, titik loro dalan",
           aman.get("relatif") == "/absensi?dina=2026-12-15&kaca=2"
           and aman.get("https") == "https://contoh.id/a%20b"
           and aman.get("mailto") == "mailto:arin@contoh.id"
           and aman.get("tel") == "tel:+6281200000000"
           and aman.get("data_png") == "data:image/png;base64,iVBORw0KGgo="
           and aman.get("titik_loro_dalan") == "/wektu/08:00", str(aman))
    priksa("unsur/atribut mbebayani dibuwang, href javascript dadi #",
           aman.get("unsur_script") == "[]" and aman.get("unsur_iframe") == "[]"
           and aman.get("atribut_on") == "[]" and aman.get("atribut_srcdoc") == "[]"
           and aman.get("atribut_rusak") == "[]"
           and aman.get("atribut_href") == ' href="#"'
           and "onclick" not in aman.get("kelas_suntik", "onclick"), str(aman))
    priksa("komponen: jepit judhul, tabel kosong/html, gambar, dhaptar, pesen",
           aman.get("judhul_jepit") == "<h6>Cilik</h6><h1>Gedhe</h1>"
           and 'colspan="2">Belum ada &lt;data&gt;.' in aman.get("tabel_kosong", "")
           and "jowo-tandha-sukses" in aman.get("tabel_html", "")
           and "&lt;b&gt;" in aman.get("tabel_html", "")
           and 'alt="Foto &quot;Arin&quot;"' in aman.get("gambar", "")
           and "<li>&lt;siji&gt;</li>" in aman.get("dhaptar", "")
           and 'role="alert"' in aman.get("pesen", ""), str(aman))
    priksa("mentah mung liwat mentah_ora_aman, basa rusak dadi id",
           aman.get("mentah") == "<b>dipercaya</b>"
           and 'lang="id"' in weton and 'onclick="x"' not in aman_teks, str(aman))

    # ---- CSS ------------------------------------------------------------
    gaya_kaca = kaca.split("<style>\n", 1)[1].split("\n</style>", 1)[0]
    priksa("css otomatis: padhang + prefers-color-scheme peteng, tanpa CDN",
           "color-scheme:light" in gaya_kaca
           and "@media (prefers-color-scheme:dark)" in gaya_kaca
           and "color-scheme:dark" in gaya_kaca
           and "http" not in gaya_kaca and "@import" not in gaya_kaca
           and "url(" not in gaya_kaca, gaya_kaca[:500])
    priksa("css kelas baku jowo-* mawa alias wojo/jawa/jawac",
           ":is(.jowo-kertu,.wojo-kertu,.jawa-kertu,.jawac-kertu)" in gaya_kaca
           and "--wojo-utama:var(--jowo-utama);" in gaya_kaca
           and "--jawa-utama:var(--jowo-utama);" in gaya_kaca
           and "--jawac-utama:var(--jowo-utama);" in gaya_kaca,
           gaya_kaca[:800])
    priksa("css responsif HP/desktop lan kelas komponen kabeh ana",
           "@media (max-width:40rem)" in gaya_kaca and "overflow-x:auto" in gaya_kaca
           and "max-width:68rem" in gaya_kaca
           and all(f".{k}" in gaya_kaca for k in ("jowo-utama", "jowo-navigasi",
               "jowo-kertu", "jowo-kothak", "jowo-baris", "jowo-tabel",
               "jowo-formulir", "jowo-isian", "jowo-tombol-utama", "jowo-pesen-galat",
               "jowo-tandha-sukses", "jowo-sikil")), gaya_kaca)
    peteng = css_teks.split("===CSS-PETENG===\n", 1)[1].split("\n===CSS-ATURAN===\n", 1)[0]
    aturan = css_teks.split("\n===CSS-ATURAN===\n", 1)[1]
    priksa("css peteng dhewe lan werna utama dhewe",
           peteng.startswith(":root{") and "color-scheme:dark" in peteng
           and "prefers-color-scheme" not in peteng
           and "--jowo-utama:#0b6e4f" in css_teks.split("===CSS-PETENG===")[0],
           peteng[:300])
    priksa("aturan dhewe sah; url/sasaran/isi suntik dibuwang; layar; werna rusak gawan",
           ".cathetan > p{color:#555555;margin-top:1rem;--jowo-utama:#0b6e4f;}" in aturan
           and "url_dibuwang=[]" in aturan and "sasaran_rusak=[]" in aturan
           and "isi_suntik=[]" in aturan
           and "@media (max-width:600px)" in aturan and "@import" not in aturan
           and "display:none" not in aturan.split("warna_rusak=", 1)[1].split("\n")[0]
           and "--jowo-utama:#175cd3" in aturan.split("warna_rusak=", 1)[1], aturan)

    # ---- JavaScript: encoding, banjur dilakokake tenan ing Node --------
    tulisan_js = aman.get("tulisan_js", "")
    try:
        bali = json.loads(tulisan_js)
    except ValueError:
        bali = None
    priksa("tulisan_js: JSON sah, bali persis, tanpa </script> mentah",
           bali == "</script>\";alert(1);// & ' \\ \t ꦧ\u2028"
           and "</script>" not in tulisan_js and "\\u003c" in tulisan_js
           and "\\u2028" in tulisan_js, tulisan_js)
    priksa("alih javascript: dadi #", aman.get("alih_jahat") == 'location.assign("#");',
           str(aman.get("alih_jahat")))
    naskah = kaca.split("<script>\n", 1)[1].split("\n</script>", 1)[0]
    priksa("naskah: tanpa innerHTML, tanpa </script> ing njero, CSRF sirah",
           "innerHTML" not in naskah and "</script>" not in naskah
           and "textContent" in naskah and "X-Tandha-CSRF" in naskah, naskah)
    node = shutil.which("node")
    if not node:
        lewati("JavaScript ing Node", "node ora ana ing PATH")
    else:
        berkas_js = gawe(w / "node", "naskah.js", naskah)
        harness = gawe(w / "node", "harness.js", NODE_HARNESS)
        r = lakokake([node, harness, berkas_js], wates=30)
        try:
            a = json.loads(r.stdout) if r.returncode == 0 else {}
        except ValueError:
            a = {}
        priksa("Node: naskah mlaku, GET JSON lan isi tabel textContent",
               a.get("ringkesan") == "3 hadir <b>saiki</b>"
               and a.get("baris") == [["<script>alert(1)</script>", "Hadir"],
                                       ["Budi", "Telat"]],
               r.stdout + r.stderr)
        priksa("Node: klik ndhelikake panel, ngowahi tulisan, nambah kelas; saring tabel",
               a.get("panel_dhelik") is True and a.get("panel_kelas") is True
               and a.get("ringkesan_klik") == "Panel diganti </script>"
               and a.get("saring") == [True, False], r.stdout + r.stderr)
        post = [x for x in a.get("panjaluk", []) if x["cara"] == "POST"]
        priksa("Node: POST JSON formulir + CSRF, centhang ora melu, pesen server",
               len(post) == 2 and post[0]["alamat"] == "/api/absensi"
               and post[0]["sirah"].get("X-Tandha-CSRF") == "tandha-uji"
               and post[0]["sirah"].get("Content-Type") == "application/json"
               and post[0]["kredensial"] == "same-origin"
               and post[0]["awak"].get("nama") == "Arin <b>"
               and "lembur" not in post[0]["awak"]
               and post[1]["awak"] == {"id": "7", "kahanan": "masuk"}
               and a.get("status_sukses") == "Tersimpan saka server."
               and "jowo-pesen-sukses" in a.get("status_kelas_sukses", ""),
               r.stdout + r.stderr)
        priksa("Node: galat 422 dadi pesen galat, validasi lan confirm nyegat",
               a.get("status_galat") == "Sudah absen masuk."
               and "jowo-pesen-galat" in a.get("status_kelas_galat", "")
               and a.get("priksa_dicegat") is True
               and a.get("priksa_pesen") == "Isian wajib belum diisi."
               and a.get("priksa_fokus") is True
               and a.get("busak_dicegat") is True and a.get("busak_oleh") is True,
               r.stdout + r.stderr)

    # ---- Fetch tenan menyang server lokal 127.0.0.1 ---------------------
    if node:
        ditampa = {}

        class Nangani(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _json(self, kode, dhata):
                awak = json.dumps(dhata).encode()
                self.send_response(kode)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(awak)))
                self.end_headers()
                self.wfile.write(awak)

            def do_GET(self):
                self._json(200, {"ringkesan": "saka server lokal"})

            def do_POST(self):
                dawa = int(self.headers.get("Content-Length", 0))
                ditampa["awak"] = json.loads(self.rfile.read(dawa))
                ditampa["csrf"] = self.headers.get("X-Tandha-CSRF")
                self._json(201, {"pesen": "ditampa server lokal"})

        server = ThreadingHTTPServer(("127.0.0.1", 0), Nangani)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        oyod = f"http://127.0.0.1:{server.server_address[1]}"
        isi = ("nganggo javascript dadi js\n\n"
               f'nulis js.naskah([js.muat_json("{oyod}/api/ringkesan", "ringkesan", '
               f'"ringkesan", "status"), js.kirim_json_klik("tombol", '
               f'"{oyod}/api/absensi", [("nama", "Arin")], "status", "Sukses.", salah)])\n')
        r, weton = kompile_mlaku(gawe(w / "lokal", "utama.jowo", isi))
        harness = gawe(w / "lokal", "harness.js", NODE_HARNESS_LOKAL)
        berkas_js = gawe(w / "lokal", "naskah.js", r.stdout if r else "")
        r2 = lakokake([node, harness, berkas_js], wates=30)
        server.shutdown()
        try:
            a = json.loads(r2.stdout) if r2.returncode == 0 else {}
        except ValueError:
            a = {}
        priksa("Node + server lokal tenan: GET lan POST JSON mawa CSRF",
               a.get("ringkesan") == "saka server lokal"
               and a.get("status") == "ditampa server lokal"
               and ditampa.get("awak") == {"nama": "Arin"}
               and ditampa.get("csrf") == "tandha-uji",
               (r2.stdout + r2.stderr) + str(ditampa) + weton[-500:])

    # ---- Jeneng dipesan, berkas diwaca, cache, alias -------------------
    d = w / "dipesan"
    gawe(d, "html.jowo", 'fungsi garis() -> tulisan:\n    mbalekake "LOKAL"\n')
    r, weton = kompile_mlaku(gawe(d, "utama.jowo",
                                  'nganggo html\n\nnulis html.garis()\n'))
    priksa("jeneng baku html dipesan: html.jowo lokal ora nimpa",
           r is not None and r.stdout.strip() == "<hr>", weton)

    salinan = w / "pustaka-salinan"
    shutil.copytree(OYOD / "pustaka", salinan)
    d = w / "cache"
    sumber = gawe(d, "utama.jowo",
                  'nganggo css\nnganggo javascript dadi js\n\n'
                  'nulis css.KELAS_KOTHAK, js.tulisan_js("x")\n')
    env = {"JOWO_PUSTAKA": str(salinan)}
    kapisan = lakokake([JOWO, sumber], env=env, wates=60)
    berkas_css = salinan / "web" / "css.jowo"  # v0.1.3: paket web
    berkas_css.write_text(berkas_css.read_text(encoding="utf-8").replace(
        'iki KELAS_KOTHAK = "jowo-kothak"', 'iki KELAS_KOTHAK = "kothak-salinan"'),
        encoding="utf-8")
    kapindho = lakokake([JOWO, sumber], env=env, wates=60)
    priksa("berkas pustaka diwaca tenan lan cache ora basi yen owah",
           kapisan.returncode == 0 and kapisan.stdout.strip() == 'jowo-kothak "x"'
           and kapindho.returncode == 0
           and kapindho.stdout.strip() == 'kothak-salinan "x"',
           f"kapisan {kapisan.stdout + kapisan.stderr!r} "
           f"kapindho {kapindho.stdout + kapindho.stderr!r}")

    r, weton = kompile_mlaku(gawe(w / "silih", "utama.jowo", '''nganggo html

iki jeneng = "Arin"
nulis html.judhul(1, jeneng) + html.paragraf(jeneng)
nulis jeneng
'''))
    priksa("parameter &tulisan: variabel ora dipindah, oleh dienggo maneh",
           r is not None and r.stdout == "<h1>Arin</h1><p>Arin</p>\nArin\n", weton)
    ditolak("silihan &owah sing isih urip ditolak liwat modul anyar",
            gawe(w / "silih", "tabrakan.jowo", '''nganggo html

iki jeneng = "Arin"
iki r = &owah jeneng
nulis html.paragraf(jeneng)
*r = "Budi"
nulis jeneng
'''), ["galat silihan"])

    # ---- Jinising kliru lan fungsi ilang, sadurunge rustc -----------
    kasus = [
        ("judhul tataran tulisan", 'nganggo html\n\niki x = html.judhul("siji", "X")\n'),
        ("tabel baris dudu dhaptar tulisan",
         'nganggo html\n\niki x = html.tabel("", ["Nama"], [[7]], "Kosong")\n'),
        ("pesen galat dudu bolean",
         'nganggo javascript\n\niki x = javascript.pesen("s", "X", "bener")\n'),
        ("aturan_layar jembar tulisan",
         'nganggo css\n\niki x = css.aturan_layar("600", [css.aturan(".a", [("color", "red")])])\n'),
        ("isian wajib dudu bolean",
         'nganggo html\n\niki x = html.isian("nama", "Nama", "text", "", "", 1)\n'),
    ]
    for i, (jeneng, isi) in enumerate(kasus):
        ditolak(f"jinising kliru ditolak: {jeneng}",
                gawe(w / "kliru", f"kasus{i}.jowo", isi))
    ditolak("fungsi sing ora ana ditolak cetha",
            gawe(w / "kliru", "ilang.jowo",
                 'nganggo html\n\niki x = html.ora_ana_iki()\n'),
            ["ora_ana_iki"])

    # ---- rapikake / peling berkas pustaka ------------------------------
    berkas = [OYOD / "pustaka" / "web" / f"{n}.jowo" for n in ("html", "css", "javascript")]
    r = lakokake([JOWO, "rapikake", "--priksa", *berkas])
    priksa("rapikake --priksa pustaka html/css/javascript",
           r.returncode == 0, r.stdout + r.stderr)
    r = lakokake([JOWO, "peling", "--kenceng", *berkas])
    priksa("peling --kenceng pustaka html/css/javascript tanpa peling",
           r.returncode == 0 and "ora ana peling" in r.stdout + r.stderr,
           r.stdout + r.stderr)

    print(f"\n{CACAH - len(GAGAL)}/{CACAH} lulus, {len(GAGAL)} gagal, "
          f"{len(LEWATI)} dilewati"
          + (f"; gagal: {GAGAL}" if GAGAL else "")
          + (f"; dilewati: {LEWATI}" if LEWATI else ""))
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
