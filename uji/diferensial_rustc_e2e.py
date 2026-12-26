#!/usr/bin/env python3
"""Korpus diferensial besar Hansip Jowo lawan rustc — OPSIONAL.

Sejak v0.34.0 suite ini bukan prasyarat rilis dan tidak jalan
otomatis: ia hanya berjalan bila oracle arsip disediakan eksplisit
lewat $JOWO_ORACLE DAN rustc eksplisit lewat $RUSTC. Tanpa
keduanya suite mencetak LEWATI berlabel dan keluar 0 (bukan
lulus). Tidak ada deteksi otomatis oracle dari asil/jowo dan
rustc tidak dicari dari PATH/~/.cargo/bin, supaya PATH jebakan
kabeh.py tidak pernah dianggap rustc sungguhan.

Generator terstruktur: setiap kasus dibangun sekali sebagai AST kecil
(fungsi + pernyataan + ekspresi), lalu diemisi menjadi pasangan
program `.jowo` dan modul `.rs` yang setara dari konstruksi yang sama.
Label harapan (terima/tolak untuk Jowo dan untuk Rust) berasal dari
konstruksi/mutasi tunggal template-nya, BUKAN dari menjalankan oracle:
template yang sama dengan satu mutasi (mis. pinjaman kedua dibuat
`&owah`, atau pemilik dipakai sesudah dipindah) membalik labelnya.

Pemetaan subset: utuh->i64, pecahan->f64, bolean->bool,
tulisan->String, dhaptar<T>->Vec<T>, peta->HashMap, wangun->struct
Clone, pamilih->enum, mbokmenawa->Option, asil->Result,
&/&owah->&/&mut, lifetime 'a/'selawase/'_->'a/'static/'_,
fungsi/fungsi_owah/fungsi_siji->Fn/FnMut/FnOnce (snapshot
Rc<dyn Fn>, nyekel(&x/&owah y/pindhah z)->closure pinjam/move),
dinamis<'a, A>->Rc<RefCell<dyn A + 'a>>, tembe<'a, T>->Pin<Box<dyn
Future<Output=T> + 'a>>, watak Pungkasan/pungkasan(&owah awake)->
Drop/drop, pungkasi(x)->drop(x), kothak<T>->Cell<T> (skalar),
owah_njero<T>->RefCell<T> liwat karo_*, kunci_waca<T>->RwLock<T>
liwat karo_*_kunci, tandha_atom->AtomicBool, ganti_yen_atom/
ganti_yen_tandha_atom->compare_exchange SeqCst.

Perbedaan semantik Jowo yang disengaja dikodekan di emisi Rust agar
tidak menyamar jadi bug:
- baca perangan/indeks non-Copy Jowo adalah salinan -> `.clone()` Rust;
- tangkapan cekelan Jowo snapshot -> clone dulu, lalu closure move;
- `pindhah(u.perangan)` -> partial move `u.perangan` (dudu
  mem::take, supaya maca sakwise pindhah tetep ditolak rustc);
- iterasi `kanggo x ing d` snapshot -> iterasi `d.clone()`;
- argumen autoref Jowo (`owahi(x)` untuk parameter `&owah`) ->
  `&mut x` / reborrow `&mut *m` eksplisit di Rust;
- `dinamis<A>` adalah Rc<RefCell> -> `Rc<RefCell<dyn A>>`,
  `salinan` -> `.clone()`;
- `bareng<T>` -> Arc<Mutex<T>>, `atom_utuh` -> Arc<AtomicI64>,
  saluran -> mpsc, ulir -> thread::spawn (pemetaan riwayat korpus
  arsip; ulir sungguhan di Jowo dihapus berlabel migrasi async
  inti sejak v0.34.0, korpus Hansip ini tidak menghidupkannya).

Klasifikasi wajib tiap kasus, dihitung dari pasangan hasil nyata
(Hansip Jowo, rustc) terhadap pasangan label konstruksi:
- SEPAKAT: kedua sisi sama dengan label dan label kedua sisi sama.
- JOWO-LEBIH-KETAT-DISENGAJA: Jowo menolak, Rust menerima, karena
  pembatasan semantik yang disengaja/didokumentasikan (berkode alasan).
- JOWO-LEBIH-LONGGAR-DISENGAJA: Jowo menerima, Rust menolak, karena
  semantik Jowo memang lebih longgar (mis. FFI tanpa unsafe, gabung
  ulir kedua yang jadi Kliru runtime, callback cekelan yang diakar).
- DI-LUAR-SUBSET: fitur di luar subset korpus ini. Sesudah fitur
  v0.17.0 mendarat (lifetime bernama, holder wangun/pamilih, kelas
  cekelan Fn/FnMut/FnOnce + nyekel, async berpinjaman tembe<'a, T>,
  BisaKirim/BisaBareng + ulir lingkup, drop Pungkasan, mutasi
  interior) tidak ada lagi template yang memakai kelas ini; kelasnya
  dipertahankan untuk fitur masa depan dan tetap TIDAK masuk klaim
  kesepakatan bila dipakai.
- BUG: hasil nyata menyimpang dari label konstruksi (divergensi tanpa
  kelas, kelas berubah, atau Hansip binari utama beda dengan oracle
  Rust). Suite GAGAL bila BUG > 0. Label tidak dilonggarkan untuk
  menyembunyikan BUG: divergensi yang disengaja harus berkode alasan
  LEBIH-KETAT/LEBIH-LONGGAR, sisanya gagal jujur dengan reproduksi.

Divergensi disengaja yang dipertahankan (berkode alasan): snapshot
cekelan dan salinan pragmatis perangan/indeks/iterasi, elision loro
parameter tanpa jeneng butuh 'a, loro sumber &owah, lifetime ora
dienggo, anotasi silihan njero tanpa holder, cekelan nyilih ora oleh disimpen,
async parameter anonim/balen silihan, tembe ora BisaKirim nanging
bisa salinan, async backend asli ditolak (korpus iki mung Hansip,
dudu backend), FFI tanpa unsafe, callback cekelan diakar, gabung
ulir kapindho Kliru runtime, literal tulisan 'selawase, T ora oleh
silihan ing generik BisaKirim. Urutan peta lan trap-vs-panik drop
iku semantik runtime, dudu terima/tolak Hansip, mula ora diklaim
ing korpus iki.

Kinerja: rustc dibatch 50-100 kasus sebagai modul terpisah dalam satu
crate (`rustc --edition=2021 --crate-type lib --emit=metadata
--error-format=json --cap-lints allow`), program Rust benar-tipe
kecuali pelanggaran target supaya borrowck jalan; galat JSON dipetakan
ke kasus lewat rentang baris modulnya. Hansip dijalankan paralel
(worker), timeout pendek per kasus, cache hash isi + identitas binari
(dalam memori; berkas bila DIFERENSIAL_CACHE diset).

Cara jalan:
  python3 uji/diferensial_rustc_e2e.py [jalur-jowo]   # cepat, ~600
  python3 uji/diferensial_rustc_e2e.py --penuh        # 5.000+ kasus
  DIFERENSIAL_PENUH=1 python3 uji/diferensial_rustc_e2e.py
  python3 uji/diferensial_rustc_e2e.py --wiji 123 --cacah 1200
  DIFERENSIAL_MANIFEST=/tmp/manifest.jsonl python3 uji/...py
Binari Jowo dari argumen, $JOWO_BIN, $JOWO, atau asil/jowo.
Oracle Rust arsip (Hansip pembanding) HANYA dari $JOWO_ORACLE
eksplisit. rustc HANYA dari $RUSTC eksplisit. Bila oracle/rustc
tidak disediakan: LEWATI opsional berlabel (keluar 0), bukan
lulus dan bukan prasyarat rilis. Kasus gagal disimpan + diminimisasi (penghapusan
pernyataan/fungsi AST yang mempertahankan pasangan hasil) ke
direktori temp yang dicetak, lengkap dengan reproduksi.

Keterbatasannya: ini korpus subset terstruktur, bukan bukti Jowo setara
Rust mutlak. Hansip hanya diperiksa terima/tolaknya (bukan mutu
pesan, bukan runtime), dan kelas DI-LUAR-SUBSET menandai persis
bagian yang belum dibandingkan.
"""
import argparse
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent

SEPAKAT = "SEPAKAT"
LEBIH_KETAT = "JOWO-LEBIH-KETAT-DISENGAJA"
LEBIH_LONGGAR = "JOWO-LEBIH-LONGGAR-DISENGAJA"
DI_LUAR = "DI-LUAR-SUBSET"
BUG = "BUG"
TERIMA, TOLAK = "terima", "tolak"


# ---------------------------------------------------------------- AST
@dataclass(frozen=True)
class E:
    """Ekspresi. kind + argumen posisional; emisi ganda di bawah."""
    kind: str
    a: tuple = ()


def lit(v):
    return E("lit", (v,))


def var(n):
    return E("var", (n,))


def binop(op, x, y):
    return E("bin", (op, x, y))


def unop(op, x):
    return E("un", (op, x))


def deref(x):
    return E("deref", (x,))


def ref(x, mut=False):
    return E("ref", (x, mut))


def field_e(obj, name, salin=False):
    """Baca perangan. salin=True: non-Copy, Jowo menyalin -> clone."""
    return E("field", (obj, name, salin))


def index_e(obj, idx, salin=False, kunci_tulisan=False):
    return E("index", (obj, idx, salin, kunci_tulisan))


def pindhah_field(obj, name):
    return E("pindhah_field", (obj, name))


def call(name, *args, rust=None):
    """args: E atau (E, mode) mode nilai|pinjam|pinjam-owah|autoref|
    autoref-owah|reborrow|reborrow-owah. rust: templat emisi Rust
    dengan {0},{1}... untuk argumen (sudah termasuk mode)."""
    return E("call", (name, tuple(args), rust))


def method(obj, name, *args, rust=None):
    return E("method", (obj, name, tuple(args), rust))


def struct_lit(name, fields):
    return E("struct", (name, tuple(fields)))


def enum_lit(name, variant, args=()):
    return E("enum", (name, variant, tuple(args)))


def list_lit(items):
    return E("list", (tuple(items),))


def map_lit(pairs):
    return E("map", (tuple(pairs),))


def tuple_lit(items):
    return E("tuple", (tuple(items),))


def closure(params, ret, body, tangkapan=(), mode="rc"):
    """params: ((nama, jinising),...); body: tuple stmt (Return di
    akhir untuk nilai) atau E tunggal. tangkapan: ((nama, owah),...)
    snapshot: clone sebelum closure move. mode rc|fnmut."""
    if isinstance(body, E):
        body = (S("return", (body,)),)
    return E("closure", (tuple(params), ret, tuple(body),
                         tuple(tangkapan), mode))


def await_e(x, konsumsi=False):
    return E("await", (x, konsumsi))


def raw_e(jowo, rust):
    return E("raw", (jowo, rust))


@dataclass(frozen=True)
class S:
    kind: str
    a: tuple = ()


def iki(name, expr, ty=None):
    return S("let", (name, expr, ty))


def assign(place, expr):
    return S("assign", (place, expr))


def nulis(*exprs):
    return S("print", (tuple(exprs),))


def expr_stmt(e):
    return S("expr", (e,))


def mbalekake(e=None):
    return S("return", (e,))


def yen(cond, then, otherwise=()):
    return S("if", (cond, tuple(then), tuple(otherwise)))


def nalika(cond, body):
    return S("while", (cond, tuple(body)))


def kanggo_range(name, lo, hi, body):
    return S("for_range", (name, lo, hi, tuple(body)))


def kanggo_ing(name, coll, body, mode="salinan"):
    return S("for_each", (name, coll, tuple(body), mode))


def cocogake(scrut, arms):
    """arms: ((pola, stmts, guard|None),...); pola string Jowo,
    emisi Rust lewat pola_rust()."""
    return S("match", (scrut, tuple(arms)))


def raw_s(jowo, rust):
    return S("raw", (jowo, rust))


@dataclass(frozen=True)
class D:
    kind: str
    a: tuple = ()


def wangun(name, fields, generik=(), turunan=()):
    return D("struct", (name, tuple(fields), tuple(generik),
                        tuple(turunan)))


def pamilih(name, variants, generik=(), turunan=()):
    """variants: ((jeneng, (jinising,...)),...)"""
    return D("enum", (name, tuple(variants), tuple(generik),
                      tuple(turunan)))


def fungsi(name, params, ret, body, generik=(), async_=False):
    return D("fn", (name, tuple(params), ret, tuple(body),
                    tuple(generik), async_))


def watak(name, methods, generik=(), gandheng=()):
    """methods: D fn dengan receiver ('awake'|'&awake'|'&owah awake')
    sebagai param pertama bernama awake, body boleh kosong (tanda
    tangan). gandheng: ((jeneng, wates|None),...) jinising gandheng."""
    return D("trait", (name, tuple(methods), tuple(generik),
                       tuple(gandheng)))


def nglakoni(target, methods, watak_=None, generik=(), gandheng=()):
    """gandheng: ((jeneng, jinising),...) isian jinising gandheng."""
    return D("impl", (target, tuple(methods), watak_,
                      tuple(generik), tuple(gandheng)))


def raw_d(jowo, rust):
    return D("raw", (jowo, rust))


@dataclass
class Program:
    decls: tuple = ()
    body: tuple = ()
    berkas: dict = field(default_factory=dict)  # modul tambahan .jowo


@dataclass
class Kasus:
    kategori: str
    jeneng: str
    program: Program
    label_jowo: str
    label_rust: str
    kelas: str = SEPAKAT
    alasan: str = "-"
    mutasi: str = ""
    id: str = ""
    wiji: int = 0
    jowo: str = ""
    rust: str = ""
    hash: str = ""

    def rampungake(self):
        self.jowo = emisi_jowo(self.program)
        self.rust = emisi_rust_modul(self.program)
        bahan = self.jowo + "\0" + self.rust + "\0" + json.dumps(
            self.program.berkas, sort_keys=True)
        self.hash = hashlib.sha256(bahan.encode()).hexdigest()
        # Konsistensi konstruksi: kelas harus cocok pasangan label.
        if self.kelas == SEPAKAT:
            assert self.label_jowo == self.label_rust, self.jeneng
        elif self.kelas == LEBIH_KETAT:
            assert (self.label_jowo, self.label_rust) == (TOLAK, TERIMA), \
                self.jeneng
        elif self.kelas == LEBIH_LONGGAR:
            assert (self.label_jowo, self.label_rust) == (TERIMA, TOLAK), \
                self.jeneng
        elif self.kelas == DI_LUAR:
            assert self.alasan != "-", self.jeneng
        else:
            raise AssertionError(self.kelas)
        return self


# ------------------------------------------------------------- jinising
def jinising_rust(t):
    if t is None:
        return None
    t = t.strip()
    for awalan, watak in (("fungsi_owah(", "FnMut"),
                          ("fungsi_siji(", "FnOnce"),
                          ("fungsi(", "Fn")):
        if t.startswith(awalan):
            m = re.match(re.escape(awalan) + r"(.*)\)\s*->\s*(.+)$", t)
            params = [jinising_rust(p)
                      for p in _pisah_koma(m.group(1))] \
                if m.group(1).strip() else []
            # fungsi(&'a T) -> &'a T iku pengikat for<'a> ing Rust
            pengikat = "for<'a> " if "'a" in t else ""
            njero = (f"dyn {pengikat}{watak}({', '.join(params)})"
                     f" -> {jinising_rust(m.group(2))}")
            wadhah = "std::rc::Rc" if watak == "Fn" else "Box"
            return f"{wadhah}<{njero}>"
    t = t.replace("'selawase", "'static")
    if t.startswith("&owah "):
        m = re.match(r"&owah ('[a-z_]+)\s+(.+)$", t)
        if m:
            return f"&{m.group(1)} mut {jinising_rust(m.group(2))}"
        return "&mut " + jinising_rust(t[6:])
    if t.startswith("&"):
        m = re.match(r"&('[a-z_]+)\s+owah\s+(.+)$", t)
        if m:
            return f"&{m.group(1)} mut {jinising_rust(m.group(2))}"
        m = re.match(r"&('[a-z_]+)\s+(.+)$", t)
        if m:
            return f"&{m.group(1)} {jinising_rust(m.group(2))}"
        return "&" + jinising_rust(t[1:])
    ganti = [
        ("dhaptar<", "Vec<"), ("peta<", "std::collections::HashMap<"),
        ("mbokmenawa<", "Option<"), ("asil<", "Result<"),
        ("dinamis<", "std::rc::Rc<std::cell::RefCell<dyn "), ("bareng<", "std::sync::Arc<std::sync::Mutex<"),
        ("kothak<", "std::cell::Cell<"),
        ("owah_njero<", "std::cell::RefCell<"),
        ("kunci_waca<", "std::sync::RwLock<"),
        ("tembe<", "crate::Tembe<"), ("gaweyan<", "crate::Gaweyan<"),
        ("ulir<", "std::thread::JoinHandle<"),
        ("pangirim<", "std::sync::mpsc::Sender<"),
        ("panampa<", "std::sync::mpsc::Receiver<"),
    ]
    for a, b in ganti:
        if t.startswith(a) and t.endswith(">"):
            njero = t[len(a):-1]
            if a == "dinamis<":
                # dinamis<'a, A> -> Rc<RefCell<dyn A + 'a>>;
                # dinamis<A<Asil=utuh>> -> Rc<RefCell<dyn A<Asil=i64>>>
                bagean = _pisah_koma(njero)
                if bagean and bagean[0].startswith("'"):
                    umur = bagean[0].replace("'selawase", "'static")
                    return (b + _jinising_njero(", ".join(bagean[1:]))
                            + f" + {umur}>>")
                return b + _jinising_njero(njero) + ">>"
            if a == "tembe<":
                # tembe<'a, T> -> Pin<Box<dyn Future<Output=T> + 'a>>
                bagean = _pisah_koma(njero)
                if len(bagean) == 2 and bagean[0].startswith("'"):
                    umur = bagean[0].replace("'selawase", "'static")
                    return ("std::pin::Pin<Box<dyn "
                            "std::future::Future<Output="
                            + jinising_rust(bagean[1])
                            + f"> + {umur}>>")
                return b + _jinising_njero(njero) + ">"
            if a == "bareng<":
                return b + _jinising_njero(njero) + ">>"
            return b + _jinising_njero(njero) + ">"
    dhasar = {"utuh": "i64", "pecahan": "f64", "bolean": "bool",
              "tulisan": "String", "kosong": "()",
              "penunjuk": "*mut std::ffi::c_void", "utuh32": "i32",
              "pecahan32": "f32", "atom_utuh": "std::sync::Arc<std::sync::atomic::AtomicI64>",
              "tandha_atom": "std::sync::Arc<std::sync::atomic::AtomicBool>",
              "Awake": "Self"}
    if t in dhasar:
        return dhasar[t]
    if t.startswith("Awake."):
        return "Self::" + t[len("Awake."):]
    m = re.match(r"^([A-Za-z_][\w.]*)(<(.+)>)?$", t)
    if m:
        jeneng = m.group(1).replace(".", "::")
        if m.group(3):
            return f"{jeneng}<{_jinising_njero(m.group(3))}>"
        return jeneng
    return t


def _pisah_koma(s):
    hasil, jerone, saiki = [], 0, ""
    for c in s:
        if c in "<(":
            jerone += 1
        elif c in ">)":
            jerone -= 1
        if c == "," and jerone == 0:
            hasil.append(saiki.strip())
            saiki = ""
        else:
            saiki += c
    if saiki.strip():
        hasil.append(saiki.strip())
    return hasil


def _jinising_njero(s):
    bagean = []
    for p in _pisah_koma(s):
        if "=" in p and not p.startswith("&"):
            k, v = p.split("=", 1)
            bagean.append(f"{k.strip()}={jinising_rust(v)}")
        elif p.startswith("&owah ") and not p.startswith("&owah '"):
            bagean.append(jinising_rust("&owah '_ " + p[6:]))
        elif p.startswith("&") and not p.startswith("&'"):
            bagean.append(jinising_rust("&'_ " + p[1:]))
        elif " lan " in p:
            bagean.append(" + ".join(jinising_rust(x)
                                     for x in p.split(" lan ")))
        else:
            bagean.append(jinising_rust(p))
    return ", ".join(bagean)


def wates_rust(w):
    peta = {"BisaKirim": "Send", "BisaBareng": "Sync",
            "BisaSalin": "Clone", "BisaPadha": "PartialEq",
            "BisaUrut": "PartialOrd", "BisaKaton": "std::fmt::Debug"}
    return " + ".join(peta.get(x.strip(), jinising_rust(x.strip()))
                      for x in w.split(" lan "))


def generik_jowo(generik):
    if not generik:
        return ""
    return "<" + ", ".join(generik) + ">"


def generik_rust(generik):
    if not generik:
        return ""
    bagean = []
    for g in generik:
        if g.startswith("'"):
            if ":" in g:  # 'a: 'b outlives
                bagean.append(g)
            else:
                bagean.append(g)
        elif ":" in g:
            jeneng, wates = g.split(":", 1)
            bagean.append(f"{jeneng.strip()}: {wates_rust(wates)}")
        else:
            bagean.append(g)
    return "<" + ", ".join(bagean) + ">"


# --------------------------------------------------------------- emisi
def _lit_jowo(v):
    if isinstance(v, bool):
        return "bener" if v else "salah"
    if isinstance(v, str):
        return json.dumps(v)
    if isinstance(v, float):
        return repr(v)
    return str(v)


def _lit_rust(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, str):
        return f"String::from({json.dumps(v)})"
    if isinstance(v, float):
        return repr(v)
    return f"{v}i64"


def _arg(e, basa):
    if isinstance(e, tuple):
        expr, mode = e
    else:
        expr, mode = e, "nilai"
    s = emisi_expr(expr, basa)
    if basa == "jowo":
        if mode == "pinjam":
            return f"&{s}"
        if mode == "pinjam-owah":
            return f"&owah {s}"
        return s  # nilai/autoref/reborrow: Jowo autoref dhewe
    if mode in ("pinjam", "autoref"):
        return f"&{s}"
    if mode in ("pinjam-owah", "autoref-owah"):
        return f"&mut {s}"
    if mode == "reborrow":
        return f"&*{s}"
    if mode == "reborrow-owah":
        return f"&mut *{s}"
    return s


_RENAME = {}
_INDENT = [0]


def emisi_expr(e, basa):
    k, a = e.kind, e.a
    if k == "lit":
        return _lit_jowo(a[0]) if basa == "jowo" else _lit_rust(a[0])
    if k == "var":
        if basa == "rust":
            if a[0] == "awake":
                return "self"
            if a[0] in _RENAME:
                return _RENAME[a[0]]
            return a[0].replace(".", "::")
        return a[0]
    if k == "bin":
        op = a[0]
        if basa == "jowo":
            op = {"&&": "lan", "||": "utawa"}.get(op, op)
        return f"({emisi_expr(a[1], basa)} {op} {emisi_expr(a[2], basa)})"
    if k == "un":
        op = a[0]
        if basa == "jowo" and op == "!":
            return f"(ora {emisi_expr(a[1], basa)})"
        return f"({op}{emisi_expr(a[1], basa)})"
    if k == "deref":
        if basa == "rust" and isinstance(a[0], E) \
                and a[0].kind == "var" and a[0].a[0] == "awake":
            return "self.clone()"  # *awake Jowo = salinan
        return f"*{emisi_expr(a[0], basa)}"
    if k == "ref":
        if basa == "jowo":
            return f"&owah {emisi_expr(a[0], basa)}" if a[1] \
                else f"&{emisi_expr(a[0], basa)}"
        return f"&mut {emisi_expr(a[0], basa)}" if a[1] \
            else f"&{emisi_expr(a[0], basa)}"
    if k == "field":
        s = f"{emisi_expr(a[0], basa)}.{a[1]}"
        if basa == "rust" and a[2]:
            s += ".clone()"  # baca perangan non-Copy Jowo = salinan
        return s
    if k == "index":
        idx = emisi_expr(a[1], basa)
        if basa == "rust" and len(a) > 3 and a[3]:
            idx = f"&{idx}"
        elif basa == "rust" and isinstance(a[1], E) and a[1].kind == "lit" \
                and isinstance(a[1].a[0], int):
            idx = f"{a[1].a[0]}usize"
        elif basa == "rust" and isinstance(a[1], E) \
                and a[1].kind != "lit":
            idx = f"({idx} as usize)"
        s = f"{emisi_expr(a[0], basa)}[{idx}]"
        if basa == "rust" and a[2]:
            s += ".clone()"
        return s
    if k == "pindhah_field":
        if basa == "jowo":
            return f"pindhah({emisi_expr(a[0], basa)}.{a[1]})"
        return f"{emisi_expr(a[0], basa)}.{a[1]}"
    if k == "call":
        jeneng, args, rust = a
        arg_s = [_arg(x, basa) for x in args]
        if basa == "rust" and rust:
            return rust.format(*arg_s)
        if basa == "jowo":
            return f"{jeneng}({', '.join(arg_s)})"
        return f"{jeneng.replace('.', '::')}({', '.join(arg_s)})"
    if k == "method":
        obj, jeneng, args, rust = a
        arg_s = [_arg(x, basa) for x in args]
        if basa == "rust" and rust:
            return rust.format(emisi_expr(obj, basa), *arg_s)
        return f"{emisi_expr(obj, basa)}.{jeneng}({', '.join(arg_s)})"
    if k == "struct":
        jeneng, fields = a
        njero = ", ".join(f"{n}: {emisi_expr(v, basa)}"
                          for n, v in fields)
        if basa == "rust":
            jeneng = jeneng.replace(".", "::")
        return f"{jeneng} {{ {njero} }}"
    if k == "enum":
        jeneng, variant, args = a
        arg_s = ", ".join(emisi_expr(x, basa) for x in args)
        if basa == "jowo":
            if jeneng in ("mbokmenawa", "asil"):
                return variant + (f"({arg_s})" if args else "")
            return f"{jeneng}.{variant}" + (f"({arg_s})" if args else "")
        jeneng = jeneng.replace(".", "::")
        if jeneng in ("mbokmenawa", "Option"):
            jeneng = "Option"
        if jeneng in ("asil", "Result"):
            jeneng = "Result"
        variant = {"Ana": "Some", "OraAna": "None", "Kasil": "Ok",
                   "Kliru": "Err"}.get(variant, variant)
        if variant in ("Some", "None", "Ok", "Err"):
            return f"{variant}({arg_s})" if args else variant
        return f"{jeneng}::{variant}" + (f"({arg_s})" if args else "")
    if k == "list":
        njero = ", ".join(emisi_expr(x, basa) for x in a[0])
        return f"[{njero}]" if basa == "jowo" else f"vec![{njero}]"
    if k == "map":
        if basa == "jowo":
            njero = ", ".join(f"{emisi_expr(kk, basa)}: "
                              f"{emisi_expr(v, basa)}" for kk, v in a[0])
            return "{" + njero + "}"
        njero = ", ".join(f"({emisi_expr(kk, basa)}, "
                          f"{emisi_expr(v, basa)})" for kk, v in a[0])
        return f"std::collections::HashMap::from([{njero}])"
    if k == "tuple":
        njero = ", ".join(emisi_expr(x, basa) for x in a[0])
        return f"({njero})"
    if k == "closure":
        params, ret, body, tangkapan, mode = a
        if basa == "jowo":
            p = ", ".join(f"{n}: {t}" for n, t in params)
            if len(body) == 1 and body[0].kind == "return" \
                    and body[0].a[0] is not None:
                return (f"fungsi ({p}) -> {ret}: "
                        f"{emisi_expr(body[0].a[0], basa)}")
            baris = emisi_stmts(body, basa, _INDENT[0] + 1)
            return f"fungsi ({p}) -> {ret}:\n{baris}"
        p = ", ".join(f"{n}: {jinising_rust(t)}" for n, t in params)
        lawas = dict(_RENAME)
        for tangkapan_siji in tangkapan:
            jeneng = tangkapan_siji[0]
            if jeneng not in [n for n, _t in params]:
                _RENAME[jeneng] = f"cap_{jeneng}"
        awak = emisi_stmts(body, basa, 1)
        _RENAME.clear()
        _RENAME.update(lawas)
        njero = f"move |{p}| -> {jinising_rust(ret)} {{\n{awak}\n}}"
        if mode == "rc":
            return f"std::rc::Rc::new({njero})"
        return njero
    if k == "await":
        if basa == "jowo":
            return f"ngenteni {emisi_expr(a[0], basa)}"
        if a[1]:  # konsumsi: tembe dipindah, ora oleh dienteni kapindho
            return f"crate::enteni({emisi_expr(a[0], basa)}).await"
        return f"{emisi_expr(a[0], basa)}.await"
    if k == "raw":
        return a[0] if basa == "jowo" else a[1]
    raise AssertionError(k)


def _tangkapan_closures(e, metu):
    """Kumpulake closure ing ekspresi kanggo emisi clone tangkapan."""
    if isinstance(e, tuple):
        for x in e:
            _tangkapan_closures(x, metu)
        return
    if not isinstance(e, E):
        return
    if e.kind == "closure":
        metu.append(e)
        return  # tangkapan njero ditangani awak closure dhewe
    for x in e.a:
        _tangkapan_closures(x, metu)


def _prelude_tangkapan(stmt, basa, indent):
    """Snapshot cekelan: clone tangkapan sadurunge closure move.
    Ing Jowo snapshot iku semantik basa, ora ana emisi tambahan."""
    if basa != "rust":
        return []
    closures = []
    _tangkapan_closures(stmt.a, closures)
    baris = []
    pad = "    " * indent
    for c in closures:
        for tangkapan in c.a[3]:
            jeneng = tangkapan[0]
            silihan = len(tangkapan) > 2 and tangkapan[2]
            sumber = _RENAME.get(jeneng, jeneng)
            # clone &String iku String owned; tangkapan silihan kudu
            # nyalin referensine dhewe supaya umure tetep kaiket
            nilai = sumber if silihan else f"{sumber}.clone()"
            baris.append(f"{pad}let mut cap_{jeneng} = {nilai};")
    return baris


def pola_rust(pola):
    pola = pola.strip()
    if pola == "_":
        return "_"
    m = re.match(r"^(?:([A-Za-z_][\w.]*)\.)?([A-Za-z_]\w*)"
                 r"(?:\(([^)]*)\))?$", pola)
    if not m:
        return pola
    enum_, variant, binders = m.groups()
    variant_r = {"Ana": "Some", "OraAna": "None", "Kasil": "Ok",
                 "Kliru": "Err"}.get(variant, variant)
    if variant_r in ("Some", "None", "Ok", "Err"):
        return f"{variant_r}({binders})" if binders else variant_r
    if enum_:
        enum_ = enum_.replace(".", "::")
        return f"{enum_}::{variant}" + (f"({binders})" if binders else "")
    return variant + (f"({binders})" if binders else "")


def emisi_stmts(stmts, basa, indent):
    baris = []
    pad = "    " * indent
    for s in stmts:
        _INDENT[0] = indent
        baris.extend(_prelude_tangkapan(s, basa, indent))
        k, a = s.kind, s.a
        if k == "let":
            jeneng, expr, ty = a
            if basa == "jowo":
                anot = f": {ty}" if ty else ""
                baris.append(f"{pad}iki {jeneng}{anot} = "
                             f"{emisi_expr(expr, basa)}")
            else:
                anot = f": {jinising_rust(ty)}" if ty else ""
                baris.append(f"{pad}let mut {jeneng}{anot} = "
                             f"{emisi_expr(expr, basa)};")
        elif k == "assign":
            baris.append(f"{pad}{emisi_expr(a[0], basa)} = "
                         f"{emisi_expr(a[1], basa)}"
                         + (";" if basa == "rust" else ""))
        elif k == "print":
            for e in a[0]:
                if basa == "jowo":
                    baris.append(f"{pad}nulis {emisi_expr(e, basa)}")
                else:
                    # waca(&e): maca tanpa mindhah; njaga loan urip
                    baris.append(f"{pad}crate::waca(&{emisi_expr(e, basa)});")
        elif k == "expr":
            baris.append(f"{pad}{emisi_expr(a[0], basa)}"
                         + (";" if basa == "rust" else ""))
        elif k == "return":
            if basa == "jowo":
                baris.append(f"{pad}mbalekake"
                             + (f" {emisi_expr(a[0], basa)}"
                                if a[0] is not None else ""))
            else:
                baris.append(f"{pad}return"
                             + (f" {emisi_expr(a[0], basa)}"
                                if a[0] is not None else "") + ";")
        elif k == "if":
            cond, then, otherwise = a
            if basa == "jowo":
                baris.append(f"{pad}yen {emisi_expr(cond, basa)}:")
                baris.append(emisi_stmts(then, basa, indent + 1))
                if otherwise:
                    baris.append(f"{pad}liyane:")
                    baris.append(emisi_stmts(otherwise, basa, indent + 1))
            else:
                baris.append(f"{pad}if {emisi_expr(cond, basa)} {{")
                baris.append(emisi_stmts(then, basa, indent + 1))
                if otherwise:
                    baris.append(f"{pad}}} else {{")
                    baris.append(emisi_stmts(otherwise, basa, indent + 1))
                baris.append(f"{pad}}}")
        elif k == "while":
            cond, body = a
            if basa == "jowo":
                baris.append(f"{pad}nalika {emisi_expr(cond, basa)}:")
                baris.append(emisi_stmts(body, basa, indent + 1))
            else:
                baris.append(f"{pad}while {emisi_expr(cond, basa)} {{")
                baris.append(emisi_stmts(body, basa, indent + 1))
                baris.append(f"{pad}}}")
        elif k == "for_range":
            jeneng, lo, hi, body = a
            if basa == "jowo":
                baris.append(f"{pad}kanggo {jeneng} ing "
                             f"{emisi_expr(lo, basa)} nganti "
                             f"{emisi_expr(hi, basa)}:")
                baris.append(emisi_stmts(body, basa, indent + 1))
            else:
                baris.append(f"{pad}for {jeneng} in "
                             f"{emisi_expr(lo, basa)}..="
                             f"{emisi_expr(hi, basa)} {{")
                baris.append(emisi_stmts(body, basa, indent + 1))
                baris.append(f"{pad}}}")
        elif k == "for_each":
            jeneng, coll, body, mode = a
            if basa == "jowo":
                baris.append(f"{pad}kanggo {jeneng} ing "
                             f"{emisi_expr(coll, basa)}:")
                baris.append(emisi_stmts(body, basa, indent + 1))
            else:
                # snapshot Jowo: iterasi salinan, awak oleh ngowahi asline
                sumber = emisi_expr(coll, basa)
                if mode == "salinan":
                    sumber += ".clone()"
                baris.append(f"{pad}for {jeneng} in {sumber} {{")
                baris.append(emisi_stmts(body, basa, indent + 1))
                baris.append(f"{pad}}}")
        elif k == "match":
            scrut, arms = a
            if basa == "jowo":
                baris.append(f"{pad}cocogake {emisi_expr(scrut, basa)}:")
                for pola, awak, guard in arms:
                    g = f" yen {emisi_expr(guard, basa)}" if guard else ""
                    siji = emisi_stmts(awak, basa, 0).strip() \
                        if len(awak) == 1 else ""
                    if siji and "\n" not in siji and awak[0].kind in (
                            "print", "expr", "return", "assign"):
                        baris.append(f"{pad}    {pola}{g}: {siji}")
                    else:
                        baris.append(f"{pad}    {pola}{g}:")
                        baris.append(emisi_stmts(awak, basa, indent + 2))
            else:
                baris.append(f"{pad}match {emisi_expr(scrut, basa)} {{")
                for pola, awak, guard in arms:
                    g = f" if {emisi_expr(guard, basa)}" if guard else ""
                    baris.append(f"{pad}    {pola_rust(pola)}{g} => {{")
                    baris.append(emisi_stmts(awak, basa, indent + 2))
                    baris.append(f"{pad}    }}")
                baris.append(f"{pad}}}")
        elif k == "raw":
            teks = a[0] if basa == "jowo" else a[1]
            for l in teks.strip("\n").splitlines():
                baris.append(pad + l if l.strip() else l)
        else:
            raise AssertionError(k)
    return "\n".join(x for x in baris if x != "")


def _receiver(params):
    """Pisahake receiver awake saka parameter cara."""
    if params and params[0][0] == "awake":
        return params[0][1], params[1:]
    return None, params


def emisi_decl(d, basa, indent=0, ing_impl=False):
    pad = "    " * indent
    k, a = d.kind, d.a
    if k == "raw":
        teks = a[0] if basa == "jowo" else a[1]
        return "\n".join(pad + l if l.strip() else l
                         for l in teks.strip("\n").splitlines())
    if k == "struct":
        jeneng, fields, generik, turunan = a
        if basa == "rust" and any(t.startswith("&") and
                                  not t.startswith("&'")
                                  for _, t in fields) \
                and not any(g.startswith("'") for g in generik):
            generik = ("'a",) + tuple(generik)
            fields = tuple(
                (n, ("&owah 'a " + t[6:]) if t.startswith("&owah ")
                 else ("&'a " + t[1:]) if t.startswith("&")
                 and not t.startswith("&'") else t)
                for n, t in fields)
        if basa == "jowo":
            tur = f" turunan {', '.join(turunan)}" if turunan else ""
            baris = [f"{pad}wangun {jeneng}{generik_jowo(generik)}{tur}:"]
            baris += [f"{pad}    {n}: {t}" for n, t in fields]
            return "\n".join(baris)
        derive = []
        if not any("owah" in t.split("<")[0] or "tembe<" in t
                   or "gaweyan<" in t or "ulir<" in t
                   for _, t in fields):
            derive.append("Clone")
        if "BisaPadha" in turunan:
            derive.append("PartialEq")
        if "BisaUrut" in turunan:
            derive += ["PartialEq", "PartialOrd"]
        if "BisaKaton" in turunan:
            derive.append("Debug")
        baris = []
        if derive:
            baris.append(
                f"{pad}#[derive({', '.join(sorted(set(derive)))})]")
        baris.append(f"{pad}pub struct {jeneng}{generik_rust(generik)} {{")
        baris += [f"{pad}    pub {n}: {jinising_rust(t)},"
                  for n, t in fields]
        baris.append(f"{pad}}}")
        return "\n".join(baris)
    if k == "enum":
        jeneng, variants, generik, turunan = a
        if basa == "rust" and any(t.startswith("&") and
                                  not t.startswith("&'")
                                  for _, muatan in variants
                                  for t in muatan) \
                and not any(g.startswith("'") for g in generik):
            generik = ("'a",) + tuple(generik)
            variants = tuple(
                (n, tuple(("&owah 'a " + t[6:])
                          if t.startswith("&owah ")
                          else ("&'a " + t[1:]) if t.startswith("&")
                          and not t.startswith("&'") else t
                          for t in muatan))
                for n, muatan in variants)
        if basa == "jowo":
            tur = f" turunan {', '.join(turunan)}" if turunan else ""
            baris = [f"{pad}pamilih {jeneng}{generik_jowo(generik)}{tur}:"]
            for n, muatan in variants:
                baris.append(f"{pad}    {n}" + (
                    f"({', '.join(muatan)})" if muatan else ""))
            return "\n".join(baris)
        derive = ["Clone"]
        if "BisaPadha" in turunan:
            derive.append("PartialEq")
        if "BisaUrut" in turunan:
            derive += ["PartialEq", "PartialOrd"]
        baris = [f"{pad}#[derive({', '.join(sorted(set(derive)))})]",
                 f"{pad}pub enum {jeneng}{generik_rust(generik)} {{"]
        for n, muatan in variants:
            baris.append(f"{pad}    {n}" + (
                f"({', '.join(jinising_rust(t) for t in muatan)})"
                if muatan else "") + ",")
        baris.append(f"{pad}}}")
        return "\n".join(baris)
    if k == "fn":
        jeneng, params, ret, body, generik, async_ = a
        receiver, params = _receiver(params)
        if basa == "jowo":
            p_bagean = []
            if receiver:
                p_bagean.append(receiver if receiver != "awake"
                                else "awake")
            p_bagean += [f"{n}: {t}" for n, t in params]
            sirah = ("bebarengan fungsi " if async_ else "fungsi ")
            sirah += (f"{jeneng}{generik_jowo(generik)}"
                      f"({', '.join(p_bagean)})")
            if ret and ret != "kosong":
                sirah += f" -> {ret}"
            if not body:
                return f"{pad}{sirah}"
            return (f"{pad}{sirah}:\n"
                    + emisi_stmts(body, basa, indent + 1))
        # balen silihan karo >1 parameter silihan: elision Rust ora
        # cukup, wenehi 'a ing parameter silihan kapisan + balen
        generik_r = generik
        params_r = list(params)
        ret_r = ret
        silihan_idx = [i for i, (_n, t) in enumerate(params_r)
                       if t.startswith("&")]
        if ret and ret.startswith("&") and not ret.startswith("&'") \
                and len(silihan_idx) > 1 \
                and not any(g.startswith("'") for g in generik):
            generik_r = ("'a",) + tuple(generik)
            i0 = silihan_idx[0]
            n0, t0 = params_r[i0]
            params_r[i0] = (n0, ("&owah 'a " + t0[6:])
                            if t0.startswith("&owah ")
                            else ("&'a " + t0[1:]))
            ret_r = ("&owah 'a " + ret[6:]) if ret.startswith("&owah ") \
                else ("&'a " + ret[1:])
        p_bagean = []
        if receiver:
            if receiver == "&owah awake":
                p_bagean.append("&mut self")
            elif receiver.startswith("&'"):
                p_bagean.append(receiver.replace("awake", "self"))
            else:
                p_bagean.append("&self")
        p_bagean += [f"{n}: {jinising_rust(t)}" for n, t in params_r]
        pub = "" if ing_impl else "pub "
        sirah = (f"{pub}async fn " if async_ else f"{pub}fn ")
        sirah += (f"{jeneng}{generik_rust(generik_r)}"
                  f"({', '.join(p_bagean)})")
        if ret_r and ret_r != "kosong":
            sirah += f" -> {jinising_rust(ret_r)}"
        if not body:
            return f"{pad}{sirah};"
        return (f"{pad}{sirah} {{\n"
                + emisi_stmts(body, basa, indent + 1) + f"\n{pad}}}")
    if k == "trait":
        jeneng, methods, generik, gandheng = a
        if basa == "jowo":
            if not methods and not gandheng:
                return f"{pad}watak {jeneng}{generik_jowo(generik)}"
            baris = [f"{pad}watak {jeneng}{generik_jowo(generik)}:"]
            for n, w in gandheng:
                baris.append(f"{pad}    jinising {n}"
                             + (f": {w}" if w else ""))
            for m in methods:
                baris.append(emisi_decl(m, basa, indent + 1, ing_impl=True))
            return "\n".join(baris)
        baris = [f"{pad}pub trait {jeneng}{generik_rust(generik)} {{"]
        for n, w in gandheng:
            baris.append(f"{pad}    type {n}"
                         + (f": {wates_rust(w)}" if w else "") + ";")
        for m in methods:
            baris.append(emisi_decl(m, basa, indent + 1, ing_impl=True))
        baris.append(f"{pad}}}")
        return "\n".join(baris)
    if k == "impl":
        target, methods, watak_, generik, gandheng = a
        if basa == "jowo":
            if watak_:
                sirah = (f"nglakoni{generik_jowo(generik)} {watak_} "
                         f"kanggo {target}")
            else:
                sirah = f"nglakoni{generik_jowo(generik)} {target}"
            if not methods and not gandheng:
                return f"{pad}{sirah}"
            baris = [f"{pad}{sirah}:"]
            for n, t in gandheng:
                baris.append(f"{pad}    jinising {n} = {t}")
            for m in methods:
                baris.append(emisi_decl(m, basa, indent + 1, ing_impl=True))
            return "\n".join(baris)
        if watak_:
            sirah = (f"impl{generik_rust(generik)} "
                     f"{jinising_rust(watak_)} for {jinising_rust(target)}")
        else:
            sirah = (f"impl{generik_rust(generik)} "
                     f"{jinising_rust(target)}")
        baris = [f"{pad}{sirah} {{"]
        for n, t in gandheng:
            baris.append(f"{pad}    type {n} = {jinising_rust(t)};")
        for m in methods:
            baris.append(emisi_decl(m, basa, indent + 1, ing_impl=True))
        baris.append(f"{pad}}}")
        return "\n".join(baris)
    raise AssertionError(k)


def emisi_jowo(program):
    bagean = [emisi_decl(d, "jowo") for d in program.decls]
    if program.body:
        bagean.append(emisi_stmts(program.body, "jowo", 0))
    return "\n\n".join(b for b in bagean if b.strip()) + "\n"


def emisi_rust_modul(program):
    """Isi modul kasus (tanpa kurung mod); awak dadi fn utama()."""
    bagean = [emisi_decl(d, "rust", 1) for d in program.decls]
    awak = emisi_stmts(program.body, "rust", 2) if program.body else ""
    bagean.append("    pub fn utama() {\n" + awak + "\n    }")
    return "\n\n".join(b for b in bagean if b.strip()) + "\n"


PRELUDE_RUST = r'''
#![allow(dead_code, unused_mut, unused_variables, unused_assignments)]
use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll, Wake};
use std::sync::{Arc, Mutex};
use std::sync::atomic::{AtomicI64, Ordering};

pub fn waca<T>(_: &T) {}
pub fn ambil<T>(_: T) {}
pub trait Dawa { fn dawa(&self) -> i64; }
impl Dawa for String { fn dawa(&self) -> i64 { self.len() as i64 } }
impl<T> Dawa for Vec<T> { fn dawa(&self) -> i64 { self.len() as i64 } }
impl<K, V> Dawa for std::collections::HashMap<K, V> {
    fn dawa(&self) -> i64 { self.len() as i64 }
}
impl<T: Dawa> Dawa for &T { fn dawa(&self) -> i64 { (*self).dawa() } }
impl<T: Dawa> Dawa for &mut T { fn dawa(&self) -> i64 { (**self).dawa() } }
pub fn dawa<T: Dawa>(x: &T) -> i64 { x.dawa() }
pub fn butuh_kirim<T: Send>(_: T) {}
pub fn butuh_bareng<T: Sync>(_: &T) {}
pub async fn ngalah() {}
pub async fn turu() {}
pub struct Tembe<T>(Pin<Box<dyn Future<Output = T> + 'static>>);
impl<T> Future for Tembe<T> {
    type Output = T;
    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>)
        -> Poll<T> { self.0.as_mut().poll(cx) }
}
pub fn tembe<F: Future + 'static>(f: F) -> Tembe<F::Output> {
    Tembe(Box::pin(f))
}
pub async fn enteni<F: Future>(f: F) -> F::Output { f.await }
pub struct Gaweyan<T>(Tembe<Result<T, String>>);
impl<T> Future for Gaweyan<T> {
    type Output = Result<T, String>;
    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>)
        -> Poll<Self::Output> { Pin::new(&mut self.0).poll(cx) }
}
pub fn wiwit_gaweyan<F: Future + 'static>(f: F) -> Gaweyan<F::Output> {
    Gaweyan(tembe(async move { Ok(f.await) }))
}
struct Gugat;
impl Wake for Gugat { fn wake(self: Arc<Self>) {} }
pub fn blokir<F: Future>(f: F) -> F::Output {
    let mut f = Box::pin(f);
    let waker = Arc::new(Gugat).into();
    let mut cx = Context::from_waker(&waker);
    loop {
        if let Poll::Ready(v) = f.as_mut().poll(&mut cx) { return v; }
        std::thread::yield_now();
    }
}
pub fn daftar_bali(
    _: extern "C" fn(*mut std::ffi::c_void, *mut std::ffi::c_void) -> i32,
) -> (*mut std::ffi::c_void, i64) { (std::ptr::null_mut(), 0) }
pub fn bali_aktif(_: i64) -> bool { true }
pub fn waca_bareng<T: Clone>(b: &Arc<Mutex<T>>) -> T {
    b.lock().unwrap().clone()
}
pub fn owahi_bareng<T: Clone, F: FnMut(T) -> T>(b: &Arc<Mutex<T>>, mut f: F) {
    let mut g = b.lock().unwrap();
    let v = g.clone();
    *g = f(v);
}
pub fn waca_atom(a: &Arc<AtomicI64>) -> i64 { a.load(Ordering::SeqCst) }
pub fn tambah_atom(a: &Arc<AtomicI64>, n: i64) -> i64 {
    a.fetch_add(n, Ordering::SeqCst)
}
'''


# -------------------------------------------------------- bantuan gawe
TEMPLATE = []  # (kategori, fungsi(rng) -> Kasus)


def template(kategori):
    def bungkus_fn(fn):
        TEMPLATE.append((kategori, fn))
        return fn
    return bungkus_fn


def gawe(kategori, jeneng, program, label_jowo, label_rust=None,
         kelas=SEPAKAT, alasan="-", mutasi="", bungkus=True, rng=None):
    if label_rust is None:
        label_rust = label_jowo
    if bungkus and rng is not None and program.body:
        pilihan = rng.choice(["polos", "polos", "cabang", "fungsi"])
        if pilihan == "cabang":
            program = Program(program.decls,
                              (yen(lit(True), program.body,
                                   (nulis(lit(0)),)),),
                              program.berkas)
        elif pilihan == "fungsi":
            decl = fungsi("uji_isi", (), "kosong", program.body)
            program = Program(program.decls + (decl,),
                              (expr_stmt(call("uji_isi")),),
                              program.berkas)
    return Kasus(kategori, jeneng, program, label_jowo, label_rust,
                 kelas, alasan, mutasi).rampungake()


def acak_nilai(rng, noncopy=True):
    """(ekspresi, jinising, copy) nilai dhasar kanggo variasi jinising."""
    if noncopy:
        pilihan = rng.choice(["tulisan", "dhaptar_utuh", "dhaptar_tulisan"])
        if pilihan == "tulisan":
            return lit(f"tembung{rng.randint(0, 999)}"), "tulisan", False
        if pilihan == "dhaptar_utuh":
            return list_lit([lit(rng.randint(0, 9)), lit(2)]), \
                "dhaptar<utuh>", False
        return list_lit([lit("a"), lit("b")]), "dhaptar<tulisan>", False
    pilihan = rng.choice(["utuh", "pecahan", "bolean"])
    if pilihan == "utuh":
        return lit(rng.randint(1, 99)), "utuh", True
    if pilihan == "pecahan":
        return lit(1.5), "pecahan", True
    return lit(True), "bolean", True


def dawa_e(x):
    return call("dawa", x, rust="crate::dawa(&{0})")


def tambah_s(d, x):
    return expr_stmt(call("tambah", d, x, rust="{0}.push({1})"))


def lebokake_s(m, k, v):
    return expr_stmt(call("lebokake", m, k, v,
                          rust="{0}.insert({1}, {2})"))


def busak_s(m, k):
    return expr_stmt(call("busak", m, k, rust="{0}.remove(&{1})"))


def salinan_e(x):
    return call("salinan", x, rust="({0}).clone()")


def tambah_tulisan(x, y):
    return raw_e(f"{emisi_expr(x, 'jowo')} + {emisi_expr(y, 'jowo')}",
                 f"{emisi_expr(x, 'rust')} + &{emisi_expr(y, 'rust')}")


W_DECL = wangun("W", (("s", "tulisan"), ("n", "utuh"), ("m", "utuh")))


def w_lit(rng):
    return struct_lit("W", (("s", lit(f"isi{rng.randint(0, 99)}")),
                            ("n", lit(rng.randint(1, 50))),
                            ("m", lit(rng.randint(51, 99)))))


def fn_ambil_tulisan():
    return fungsi("ambil_tulisan", (("s", "tulisan"),), "utuh",
                     (mbalekake(dawa_e(var("s"))),))


def fn_waca_silihan():
    return fungsi("waca_silihan", (("r", "&tulisan"),), "utuh",
                     (mbalekake(dawa_e(var("r"))),))


def fn_owahi_utuh():
    return fungsi("owahi_utuh", (("p", "&owah utuh"),), "kosong",
                     (assign(deref(var("p")),
                             binop("+", deref(var("p")), lit(1))),))


def fn_pilih_silihan():
    return fungsi("pilih_silihan", (("r", "&tulisan"),), "&tulisan",
                     (mbalekake(var("r")),))


# ------------------------------------------------------------- pindah
@template("pindah")
def _(rng):
    e, ty, _ = acak_nilai(rng)
    body = (iki("s", e), iki("t", var("s")), nulis(var("s")))
    return gawe("pindah", "pakai-sakwise-pindah", Program(body=body),
                TOLAK, mutasi="pakai pemilik sakwise dipindah", rng=rng)


@template("pindah")
def _(rng):
    e, ty, _ = acak_nilai(rng)
    e2 = {"tulisan": lit("anyar"),
          "dhaptar<utuh>": list_lit([lit(7)]),
          "dhaptar<tulisan>": list_lit([lit("anyar")])}[ty]
    body = (iki("s", e), iki("t", var("s")), assign(var("s"), e2),
            nulis(var("s"), var("t")))
    return gawe("pindah", "isi-maneh-sakwise-pindah", Program(body=body),
                TERIMA, mutasi="isi maneh sadurunge pakai", rng=rng)


@template("pindah")
def _(rng):
    e, ty, _ = acak_nilai(rng, noncopy=False)
    body = (iki("x", e), iki("y", var("x")), nulis(var("x"), var("y")))
    return gawe("pindah", "jinising-salin", Program(body=body), TERIMA,
                mutasi="jinising Copy ora dipindah", rng=rng)


@template("pindah")
def _(rng):
    body = (iki("s", lit("a")), nulis(call("ambil_tulisan", var("s"))),
            nulis(var("s")))
    return gawe("pindah", "pindah-menyang-fungsi",
                Program((fn_ambil_tulisan(),), body), TOLAK, rng=rng)


@template("pindah")
def _(rng):
    body = (iki("s", lit("a")), iki("t", salinan_e(var("s"))),
            iki("u", var("s")), nulis(var("t"), var("u")))
    return gawe("pindah", "salinan-sadurunge-pindah",
                Program(body=body), TERIMA, rng=rng)


@template("pindah")
def _(rng):
    body = (iki("k", enum_lit("mbokmenawa", "Ana", (lit("a"),)),
                "mbokmenawa<tulisan>"),
            cocogake(var("k"), (("Ana(v)", (nulis(var("v")),), None),
                                ("OraAna", (nulis(lit(0)),), None))),
            nulis(var("k")))
    return gawe("pindah", "cocogake-mindhah-mbokmenawa",
                Program(body=body), TOLAK, rng=rng)


@template("pindah")
def _(rng):
    body = (iki("k", enum_lit("mbokmenawa", "Ana", (lit(3),)),
                "mbokmenawa<utuh>"),
            cocogake(var("k"), (("Ana(v)", (nulis(var("v")),), None),
                                ("OraAna", (nulis(lit(0)),), None))),
            nulis(var("k")))
    return gawe("pindah", "cocogake-salin-mbokmenawa",
                Program(body=body), TERIMA, rng=rng)


@template("pindah")
def _(rng):
    decl = fungsi("jupuk", (("s", "tulisan"),), "tulisan",
                     (mbalekake(var("s")),))
    body = (iki("s", lit("a")), iki("t", call("jupuk", var("s"))),
            nulis(var("s"), var("t")))
    return gawe("pindah", "balen-pindahan", Program((decl,), body),
                TOLAK, rng=rng)


@template("pindah")
def _(rng):
    # baca indeks non-Copy = salinan Jowo -> clone Rust
    body = (iki("d", list_lit([lit("a"), lit("b")])),
            iki("s", index_e(var("d"), lit(0), salin=True)),
            nulis(var("s"), index_e(var("d"), lit(0), salin=True)))
    return gawe("pindah", "maca-indeks-salin", Program(body=body),
                TERIMA, mutasi="maca indeks disalin, dudu dipindah",
                rng=rng)


@template("pindah")
def _(rng):
    body = (iki("m", map_lit([(lit("a"), lit("x"))])),
            iki("s", index_e(var("m"), lit("a"), salin=True, kunci_tulisan=True)),
            nulis(var("s"), index_e(var("m"), lit("a"), salin=True, kunci_tulisan=True)))
    return gawe("pindah", "maca-peta-salin", Program(body=body),
                TERIMA, rng=rng)


@template("pindah")
def _(rng):
    decl = fungsi("proses", (("s", "tulisan"),), "utuh",
                     (iki("t", var("s")), nulis(var("s")),
                      mbalekake(lit(0))))
    body = (nulis(call("proses", lit("a"))),)
    return gawe("pindah", "parameter-dipindah-njero",
                Program((decl,), body), TOLAK, bungkus=False)


@template("pindah")
def _(rng):
    body = (iki("s", lit("a")),
            yen(lit(True), (iki("t", var("s")), nulis(var("t"))),
                (nulis(var("s")),)),
            nulis(var("s")))
    return gawe("pindah", "pindah-sakcabang-pakai-sakwise",
                Program(body=body), TOLAK, rng=rng)


# ------------------------------------------------------- konflik pinjam
@template("konflik-pinjam")
def _(rng):
    e, ty, copy = acak_nilai(rng, noncopy=rng.random() < 0.5)
    body = (iki("x", e), iki("a", ref(var("x"), mut=True)),
            iki("b", ref(var("x"), mut=True)),
            nulis(deref(var("a")), deref(var("b"))))
    return gawe("konflik-pinjam", "owah-loro", Program(body=body),
                TOLAK, mutasi="silihan &owah kapindho", rng=rng)


@template("konflik-pinjam")
def _(rng):
    body = (iki("x", lit(rng.randint(1, 9))),
            iki("a", ref(var("x"), mut=True)), iki("b", ref(var("x"))),
            nulis(deref(var("a")), deref(var("b"))))
    return gawe("konflik-pinjam", "owah-lan-biasa", Program(body=body),
                TOLAK, rng=rng)


@template("konflik-pinjam")
def _(rng):
    body = (iki("s", lit("a")), iki("a", ref(var("s"))),
            iki("b", ref(var("s"))),
            nulis(deref(var("a")), deref(var("b"))),
            assign(var("s"), lit("b")), nulis(var("s")))
    return gawe("konflik-pinjam", "biasa-loro-nll", Program(body=body),
                TERIMA, mutasi="owahi sakwise panganggone pungkasan",
                rng=rng)


@template("konflik-pinjam")
def _(rng):
    body = (iki("s", lit("a")), iki("r", ref(var("s"))),
            assign(var("s"), lit("b")), nulis(deref(var("r"))))
    return gawe("konflik-pinjam", "owahi-sakwise-biasa-urip",
                Program(body=body), TOLAK, rng=rng)


@template("konflik-pinjam")
def _(rng):
    body = (iki("x", lit(1)), iki("m", ref(var("x"), mut=True)),
            nulis(var("x")), nulis(deref(var("m"))))
    return gawe("konflik-pinjam", "maca-sakwise-owah-urip",
                Program(body=body), TOLAK, rng=rng)


@template("konflik-pinjam")
def _(rng):
    body = (iki("x", lit(1)), iki("m", ref(var("x"), mut=True)),
            assign(deref(var("m")), lit(2)), nulis(var("x")))
    return gawe("konflik-pinjam", "nll-rampung", Program(body=body),
                TERIMA, rng=rng)


@template("konflik-pinjam")
def _(rng):
    body = (iki("s", lit("a")), iki("r", ref(var("s"))),
            iki("t", var("s")), nulis(deref(var("r")), var("t")))
    return gawe("konflik-pinjam", "pindah-sakwise-biasa-urip",
                Program(body=body), TOLAK, rng=rng)


@template("konflik-pinjam")
def _(rng):
    decl = fungsi("f", (("a", "&owah utuh"), ("b", "&utuh")), "utuh",
                     (mbalekake(deref(var("b"))),))
    body = (iki("x", lit(1)),
            nulis(call("f", (var("x"), "pinjam-owah"),
                       (var("x"), "pinjam"))))
    return gawe("konflik-pinjam", "isian-tabrakan",
                Program((decl,), body), TOLAK, rng=rng)


@template("konflik-pinjam")
def _(rng):
    body = (iki("d", list_lit([lit(1)])), iki("r", ref(var("d"))),
            tambah_s(var("d"), lit(2)), nulis(dawa_e(var("r"))))
    return gawe("konflik-pinjam", "tambah-sakwise-biasa-urip",
                Program(body=body), TOLAK, rng=rng)


@template("konflik-pinjam")
def _(rng):
    body = (iki("s", lit("a")), iki("r", ref(var("s"))),
            assign(deref(var("r")), lit("b")))
    return gawe("konflik-pinjam", "owahi-liwat-biasa",
                Program(body=body), TOLAK, rng=rng)


@template("konflik-pinjam")
def _(rng):
    body = (iki("r", ref(lit("sauntara"))), nulis(deref(var("r"))))
    return gawe("konflik-pinjam", "pinjam-sauntara",
                Program(body=body), TERIMA,
                mutasi="umur sauntara dipanjangake blok", rng=rng)


@template("konflik-pinjam")
def _(rng):
    body = (iki("m", map_lit([(lit("a"), lit(1))])),
            iki("r", ref(var("m"))), busak_s(var("m"), lit("a")),
            nulis(dawa_e(var("r"))))
    return gawe("konflik-pinjam", "busak-sakwise-biasa-urip",
                Program(body=body), TOLAK, rng=rng)


# ------------------------------------------------------- perangan kapisah
@template("perangan-kapisah")
def _(rng):
    body = (iki("u", w_lit(rng)),
            iki("a", ref(field_e(var("u"), "n"), mut=True)),
            iki("b", ref(field_e(var("u"), "m"), mut=True)),
            assign(deref(var("a")), lit(21)),
            assign(deref(var("b")), lit(4)),
            nulis(field_e(var("u"), "n"), field_e(var("u"), "m")))
    return gawe("perangan-kapisah", "owah-perangan-beda",
                Program((W_DECL,), body), TERIMA, rng=rng)


@template("perangan-kapisah")
def _(rng):
    body = (iki("u", w_lit(rng)),
            iki("a", ref(field_e(var("u"), "n"), mut=True)),
            iki("b", ref(field_e(var("u"), "n"), mut=True)),
            nulis(deref(var("a")), deref(var("b"))))
    return gawe("perangan-kapisah", "owah-perangan-padha",
                Program((W_DECL,), body), TOLAK,
                mutasi="perangan padha, dudu beda", rng=rng)


@template("perangan-kapisah")
def _(rng):
    body = (iki("u", w_lit(rng)), iki("r", ref(field_e(var("u"), "s"))),
            assign(field_e(var("u"), "n"), lit(22)),
            nulis(deref(var("r")), field_e(var("u"), "n")))
    return gawe("perangan-kapisah", "biasa-lan-owahi-perangan-liya",
                Program((W_DECL,), body), TERIMA, rng=rng)


@template("perangan-kapisah")
def _(rng):
    body = (iki("u", w_lit(rng)),
            iki("a", ref(field_e(var("u"), "n"), mut=True)),
            nulis(field_e(var("u"), "s", salin=True)),
            nulis(var("u")), nulis(deref(var("a"))))
    return gawe("perangan-kapisah", "wutuh-sakwise-perangan-owah",
                Program((W_DECL,), body), TOLAK, rng=rng)


@template("perangan-kapisah")
def _(rng):
    body = (iki("u", w_lit(rng)), iki("r", ref(field_e(var("u"), "s"))),
            nulis(var("u")), nulis(deref(var("r"))))
    return gawe("perangan-kapisah", "wutuh-sakwise-perangan-biasa",
                Program((W_DECL,), body), TERIMA, rng=rng)


@template("perangan-kapisah")
def _(rng):
    alamat = wangun("Alamat", (("kutha", "tulisan"), ("nomer", "utuh")))
    wong = wangun("Wong", (("jeneng", "tulisan"),
                           ("alamat", "Alamat"), ("umur", "utuh")))
    isi = struct_lit("Wong", (
        ("jeneng", lit("Arin")),
        ("alamat", struct_lit("Alamat", (("kutha", lit("Solo")),
                                         ("nomer", lit(3))))),
        ("umur", lit(20))))
    body = (iki("u", isi),
            iki("a", ref(field_e(field_e(var("u"), "alamat"), "nomer"),
                         mut=True)),
            iki("b", ref(field_e(var("u"), "umur"), mut=True)),
            assign(deref(var("a")), lit(4)),
            assign(deref(var("b")), lit(21)),
            nulis(field_e(field_e(var("u"), "alamat"), "kutha",
                          salin=True)))
    return gawe("perangan-kapisah", "sarang-kapisah",
                Program((alamat, wong), body), TERIMA, rng=rng)


@template("perangan-kapisah")
def _(rng):
    body = (iki("t", tuple_lit([lit(1), lit(2)])),
            iki("a", ref(field_e(var("t"), "0"), mut=True)),
            iki("b", ref(field_e(var("t"), "1"), mut=True)),
            assign(deref(var("a")), lit(9)),
            assign(deref(var("b")), lit(8)),
            nulis(field_e(var("t"), "0"), field_e(var("t"), "1")))
    return gawe("perangan-kapisah", "tuple-kapisah",
                Program(body=body), TERIMA, rng=rng)


@template("perangan-kapisah")
def _(rng):
    impl = nglakoni("W", (fungsi(
        "nambah", (("awake", "&owah awake"), ("x", "utuh")), "kosong",
        (assign(field_e(var("awake"), "n"),
                binop("+", field_e(var("awake"), "n"), var("x"))),)),))
    body = (iki("u", w_lit(rng)), iki("r", ref(field_e(var("u"), "s"))),
            expr_stmt(method(var("u"), "nambah", lit(1))),
            nulis(deref(var("r"))))
    return gawe("perangan-kapisah", "cara-owah-sakwise-biasa",
                Program((W_DECL, impl), body), TOLAK, rng=rng)


@template("perangan-kapisah")
def _(rng):
    body = (iki("u", w_lit(rng)),
            iki("a", ref(field_e(var("u"), "s"), mut=True)),
            assign(field_e(var("u"), "s"), lit("b")),
            nulis(deref(var("a"))))
    return gawe("perangan-kapisah", "tetepake-perangan-disilih-owah",
                Program((W_DECL,), body), TOLAK, rng=rng)


# ------------------------------------------------------------ indeks buram
@template("indeks-buram")
def _(rng):
    body = (iki("d", list_lit([lit(1), lit(2)])),
            iki("a", ref(index_e(var("d"), lit(0)), mut=True)),
            iki("b", ref(index_e(var("d"), lit(1)), mut=True)),
            nulis(deref(var("a")), deref(var("b"))))
    return gawe("indeks-buram", "owah-indeks-loro",
                Program(body=body), TOLAK,
                mutasi="indeks buram ora kapisah", rng=rng)


@template("indeks-buram")
def _(rng):
    body = (iki("d", list_lit([lit(1), lit(2)])),
            iki("a", ref(index_e(var("d"), lit(0)))),
            iki("b", ref(index_e(var("d"), lit(1)))),
            nulis(deref(var("a")), deref(var("b"))))
    return gawe("indeks-buram", "biasa-indeks-loro",
                Program(body=body), TERIMA, rng=rng)


@template("indeks-buram")
def _(rng):
    body = (iki("d", list_lit([lit(1), lit(2)])), iki("i", lit(0)),
            iki("a", ref(index_e(var("d"), var("i")), mut=True)),
            nulis(index_e(var("d"), lit(1))), nulis(deref(var("a"))))
    return gawe("indeks-buram", "owah-indeks-variabel-maca",
                Program(body=body), TOLAK, rng=rng)


@template("indeks-buram")
def _(rng):
    body = (iki("d", list_lit([lit(1), lit(2)])),
            assign(index_e(var("d"), index_e(var("d"), lit(0))), lit(9)),
            nulis(var("d")))
    return gawe("indeks-buram", "indeks-tetepan-dhewe",
                Program(body=body), TOLAK,
                mutasi="indeks maca wadhah sing lagi diowahi ing "
                       "loro-lorone; simpenen dhisik", rng=rng)


@template("indeks-buram")
def _(rng):
    body = (iki("d", list_lit([lit(1), lit(2)])),
            iki("i", index_e(var("d"), lit(0))),
            assign(index_e(var("d"), var("i")), lit(9)),
            nulis(var("d")))
    return gawe("indeks-buram", "indeks-disimpen-dhisik",
                Program(body=body), TERIMA, rng=rng)


@template("indeks-buram")
def _(rng):
    body = (iki("m", map_lit([(lit("a"), lit(1)), (lit("b"), lit(2))])),
            iki("a", ref(index_e(var("m"), lit("a"), kunci_tulisan=True), mut=True)),
            iki("b", ref(index_e(var("m"), lit("b"), kunci_tulisan=True), mut=True)),
            nulis(deref(var("a")), deref(var("b"))))
    return gawe("indeks-buram", "owah-peta-loro-kunci",
                Program(body=body), TOLAK, rng=rng)


@template("indeks-buram")
def _(rng):
    body = (iki("d", list_lit([lit(1), lit(2)])),
            iki("r", ref(index_e(var("d"), lit(0)))),
            tambah_s(var("d"), lit(3)), nulis(deref(var("r"))))
    return gawe("indeks-buram", "tambah-sakwise-indeks-urip",
                Program(body=body), TOLAK, rng=rng)


@template("indeks-buram")
def _(rng):
    body = (iki("d", list_lit([lit(1), lit(2)])),
            kanggo_ing("n", var("d"), (tambah_s(var("d"), var("n")),)),
            nulis(var("d")))
    return gawe("indeks-buram", "kanggo-snapshot-tambah",
                Program(body=body), TERIMA,
                mutasi="iterasi snapshot; emisi Rust clone", rng=rng)


@template("indeks-buram")
def _(rng):
    body = (nulis(index_e(list_lit([lit(1), lit(2)]), lit(0))),)
    return gawe("indeks-buram", "indeks-sauntara", Program(body=body),
                TERIMA, rng=rng)


# ---------------------------------------------------------------- reborrow
@template("reborrow")
def _(rng):
    body = (iki("x", lit(1)), iki("m", ref(var("x"), mut=True)),
            iki("n", ref(deref(var("m")), mut=True)),
            assign(deref(var("n")), lit(2)),
            assign(deref(var("m")), lit(3)), nulis(var("x")))
    return gawe("reborrow", "owah-saka-owah-rampung",
                Program(body=body), TERIMA, rng=rng)


@template("reborrow")
def _(rng):
    body = (iki("x", lit(1)), iki("m", ref(var("x"), mut=True)),
            iki("n", ref(deref(var("m")), mut=True)),
            assign(deref(var("m")), lit(5)), nulis(deref(var("n"))))
    return gawe("reborrow", "indhuk-sakwise-anak-urip",
                Program(body=body), TOLAK, rng=rng)


@template("reborrow")
def _(rng):
    body = (iki("x", lit(1)), iki("r", ref(var("x"))),
            iki("m", ref(deref(var("r")), mut=True)),
            nulis(deref(var("m"))))
    return gawe("reborrow", "owah-saka-biasa", Program(body=body),
                TOLAK, rng=rng)


@template("reborrow")
def _(rng):
    body = (iki("x", lit(1)), iki("m", ref(var("x"), mut=True)),
            iki("s", ref(deref(var("m")))), nulis(deref(var("s"))),
            assign(deref(var("m")), lit(9)), nulis(var("x")))
    return gawe("reborrow", "biasa-saka-owah", Program(body=body),
                TERIMA, rng=rng)


@template("reborrow")
def _(rng):
    body = (iki("x", lit(1)), iki("m", ref(var("x"), mut=True)),
            expr_stmt(call("owahi_utuh", (var("m"), "reborrow-owah"))),
            expr_stmt(call("owahi_utuh", (var("m"), "reborrow-owah"))),
            nulis(var("x")))
    return gawe("reborrow", "isian-reborrow-pindho",
                Program((fn_owahi_utuh(),), body), TERIMA, rng=rng)


@template("reborrow")
def _(rng):
    decl = fungsi("waca_utuh", (("r", "&utuh"),), "utuh",
                     (mbalekake(deref(var("r"))),))
    body = (iki("x", lit(1)), iki("m", ref(var("x"), mut=True)),
            nulis(call("waca_utuh", (var("m"), "reborrow"))),
            assign(deref(var("m")), lit(2)), nulis(var("x")))
    return gawe("reborrow", "isian-biasa-saka-owah",
                Program((decl,), body), TERIMA, rng=rng)


@template("reborrow")
def _(rng):
    decl = fungsi("owahi", (("p", "&owah utuh"),), "kosong",
                     (iki("n", ref(deref(var("p")), mut=True)),
                      assign(deref(var("n")),
                             binop("+", deref(var("n")), lit(1))),
                      assign(deref(var("p")),
                             binop("+", deref(var("p")), lit(10)))))
    body = (iki("x", lit(1)), expr_stmt(call("owahi", (var("x"),
                                                       "autoref-owah"))),
            nulis(var("x")))
    return gawe("reborrow", "njero-fungsi", Program((decl,), body),
                TERIMA, rng=rng)


@template("reborrow")
def _(rng):
    decl = fungsi("tambah_umur", (("u", "&owah W"),), "kosong",
                     (iki("a", ref(field_e(var("u"), "n"),
                                   mut=True)),
                      iki("j", ref(field_e(var("u"), "s"))),
                      assign(deref(var("a")),
                             binop("+", deref(var("a")), lit(1))),
                      nulis(deref(var("j")), deref(var("a")))))
    body = (iki("u", w_lit(rng)),
            expr_stmt(call("tambah_umur", (var("u"), "autoref-owah"))),
            nulis(field_e(var("u"), "n")))
    return gawe("reborrow", "perangan-saka-owah",
                Program((W_DECL, decl), body), TERIMA, rng=rng)


@template("reborrow")
def _(rng):
    body = (iki("x", lit(1)), iki("m", ref(var("x"), mut=True)),
            iki("n", var("m")), nulis(deref(var("m")), deref(var("n"))))
    return gawe("reborrow", "owah-dipindah-pakai-indhuk",
                Program(body=body), TOLAK,
                mutasi="&owah dipindah, dudu direborrow", rng=rng)


@template("reborrow")
def _(rng):
    body = (iki("s", lit("a")), iki("r1", ref(var("s"))),
            iki("r2", var("r1")), nulis(deref(var("r1")),
                                        deref(var("r2"))))
    return gawe("reborrow", "biasa-disalin", Program(body=body),
                TERIMA, rng=rng)


# --------------------------------------------------------------- two-phase
@template("two-phase")
def _(rng):
    body = (iki("d", list_lit([lit(1), lit(2)])),
            tambah_s(var("d"), dawa_e(var("d"))), nulis(var("d")))
    return gawe("two-phase", "tambah-dawa-dhewe", Program(body=body),
                TERIMA, rng=rng)


@template("two-phase")
def _(rng):
    body = (iki("d", list_lit([lit(1), lit(2)])),
            tambah_s(var("d"), index_e(var("d"), lit(0))),
            nulis(var("d")))
    return gawe("two-phase", "tambah-indeks-dhewe", Program(body=body),
                TERIMA, rng=rng)


@template("two-phase")
def _(rng):
    body = (iki("m", map_lit([(lit("a"), lit(1))])),
            lebokake_s(var("m"), lit("n"), dawa_e(var("m"))),
            nulis(index_e(var("m"), lit("n"), kunci_tulisan=True)))
    return gawe("two-phase", "lebokake-dawa-dhewe", Program(body=body),
                TERIMA, rng=rng)


@template("two-phase")
def _(rng):
    impl = nglakoni("W", (fungsi(
        "nambah", (("awake", "&owah awake"), ("x", "utuh")), "kosong",
        (assign(field_e(var("awake"), "n"),
                binop("+", field_e(var("awake"), "n"), var("x"))),)),))
    body = (iki("u", w_lit(rng)),
            expr_stmt(method(var("u"), "nambah",
                             field_e(var("u"), "n"))),
            nulis(field_e(var("u"), "n")))
    return gawe("two-phase", "cara-isian-perangan-dhewe",
                Program((W_DECL, impl), body), TERIMA, rng=rng)


@template("two-phase")
def _(rng):
    decl = fungsi("owahi_dhaptar", (("d", "&owah dhaptar<utuh>"),),
                     "utuh", (mbalekake(lit(1)),))
    body = (iki("d", list_lit([lit(1)])),
            tambah_s(var("d"),
                     call("owahi_dhaptar", (var("d"), "autoref-owah"))))
    return gawe("two-phase", "tambah-owahi-njero",
                Program((decl,), body), TOLAK,
                mutasi="isian ngowahi, dudu mung maca", rng=rng)


@template("two-phase")
def _(rng):
    decl = fungsi("f", (("d", "&owah dhaptar<utuh>"), ("n", "utuh")),
                     "kosong", (tambah_s(var("d"), var("n")),))
    body = (iki("d", list_lit([lit(1)])),
            expr_stmt(call("f", (var("d"), "autoref-owah"),
                           dawa_e(var("d")))))
    return gawe("two-phase", "dudu-two-phase-fungsi-biasa",
                Program((decl,), body), TOLAK, rng=rng)


@template("two-phase")
def _(rng):
    decl = fungsi("f", (("a", "utuh"), ("b", "&owah utuh")), "utuh",
                     (mbalekake(binop("+", var("a"), deref(var("b")))),))
    body = (iki("x", lit(1)),
            nulis(call("f", var("x"), (var("x"), "pinjam-owah"))))
    return gawe("two-phase", "isian-urutan-maca-dhisik",
                Program((decl,), body), TERIMA,
                mutasi="urutan evaluasi kiwa-tengen", rng=rng)


@template("two-phase")
def _(rng):
    decl = fungsi("f", (("a", "&owah utuh"), ("b", "utuh")), "utuh",
                     (mbalekake(var("b")),))
    body = (iki("x", lit(1)),
            nulis(call("f", (var("x"), "autoref-owah"), var("x"))))
    return gawe("two-phase", "isian-owah-lan-maca",
                Program((decl,), body), TOLAK, rng=rng)


@template("two-phase")
def _(rng):
    body = (iki("d", list_lit([lit(1)])), iki("r", ref(var("d"))),
            tambah_s(var("d"), dawa_e(var("r"))),
            nulis(dawa_e(var("r"))))
    return gawe("two-phase", "tambah-sakwise-biasa-urip",
                Program(body=body), TOLAK, rng=rng)


# --------------------------------------------------------- partial move/init
@template("partial-move-init")
def _(rng):
    body = (iki("u", w_lit(rng)),
            iki("s", pindhah_field(var("u"), "s")),
            nulis(var("s"), field_e(var("u"), "n")))
    return gawe("partial-move-init", "pindhah-perangan-liya-urip",
                Program((W_DECL,), body), TERIMA, rng=rng)


@template("partial-move-init")
def _(rng):
    body = (iki("u", w_lit(rng)),
            iki("s", pindhah_field(var("u"), "s")),
            nulis(field_e(var("u"), "s", salin=True)))
    return gawe("partial-move-init", "pindhah-banjur-maca-perangan",
                Program((W_DECL,), body), TOLAK, rng=rng)


@template("partial-move-init")
def _(rng):
    body = (iki("u", w_lit(rng)),
            iki("s", pindhah_field(var("u"), "s")),
            assign(field_e(var("u"), "s"), lit("anyar")),
            nulis(var("s"), field_e(var("u"), "s", salin=True)))
    return gawe("partial-move-init", "pindhah-isi-maneh",
                Program((W_DECL,), body), TERIMA, rng=rng)


@template("partial-move-init")
def _(rng):
    body = (iki("u", w_lit(rng)),
            iki("s", pindhah_field(var("u"), "s")),
            iki("t", pindhah_field(var("u"), "s")),
            nulis(var("s"), var("t")))
    return gawe("partial-move-init", "pindhah-pindho",
                Program((W_DECL,), body), TOLAK, rng=rng)


@template("partial-move-init")
def _(rng):
    body = (iki("u", w_lit(rng)), iki("r", ref(field_e(var("u"), "s"))),
            iki("s", pindhah_field(var("u"), "s")),
            nulis(deref(var("r")), var("s")))
    return gawe("partial-move-init", "pindhah-sakwise-disilih",
                Program((W_DECL,), body), TOLAK, rng=rng)


@template("partial-move-init")
def _(rng):
    decl = fungsi("jupuk", (("u", "&owah W"),), "tulisan",
                     (raw_s("mbalekake pindhah(u.s)",
                            "return std::mem::take(&mut u.s);"),))
    body = (iki("u", w_lit(rng)),
            nulis(call("jupuk", (var("u"), "autoref-owah"))))
    return gawe("partial-move-init", "pindhah-saka-silihan",
                Program((W_DECL, decl), body), TOLAK, TERIMA, LEBIH_KETAT,
                "PINDHAH-SAKA-SILIHAN-DITOLAK",
                "Rust mem::take liwat &mut oleh; Jowo nolak", rng=rng)


@template("partial-move-init")
def _(rng):
    body = (iki("t", tuple_lit([lit("a"), lit("b")])),
            iki("a", pindhah_field(var("t"), "0")),
            nulis(var("a"), field_e(var("t"), "1", salin=True)),
            assign(field_e(var("t"), "0"), lit("c")),
            nulis(field_e(var("t"), "0", salin=True)))
    return gawe("partial-move-init", "tuple-partial-isi-maneh",
                Program(body=body), TERIMA, rng=rng)


@template("partial-move-init")
def _(rng):
    body = (iki("u", struct_lit("W", (("s", lit("a")),
                                       ("n", lit(1))))),
            nulis(field_e(var("u"), "n")))
    return gawe("partial-move-init", "wangun-kurang-perangan",
                Program((W_DECL,), body), TOLAK,
                mutasi="inisialisasi ora jangkep", rng=rng)


@template("partial-move-init")
def _(rng):
    decl = fungsi("f", (("c", "bolean"),), "utuh", (
        iki("s", lit("a")),
        yen(var("c"), (iki("t", var("s")), assign(var("s"), lit("b")),
                       nulis(var("t"))),
            (assign(var("s"), lit("c")),)),
        mbalekake(dawa_e(var("s")))))
    body = (nulis(call("f", lit(True))),)
    return gawe("partial-move-init", "cabang-pindah-isi-maneh-kabeh",
                Program((decl,), body), TERIMA, bungkus=False)


@template("partial-move-init")
def _(rng):
    body = (iki("u", w_lit(rng)),
            iki("s", pindhah_field(var("u"), "s")),
            assign(var("u"), w_lit(rng)),
            nulis(field_e(var("u"), "s", salin=True), var("s")))
    return gawe("partial-move-init", "tetepake-wutuh-sakwise-partial",
                Program((W_DECL,), body), TERIMA, rng=rng)


# ------------------------------------------------------- cabang/loop/return
@template("cabang-loop-return")
def _(rng):
    body = (iki("x", lit(1)), iki("m", ref(var("x"), mut=True)),
            yen(lit(True), (assign(var("x"), lit(5)),),
                (nulis(lit(0)),)),
            nulis(deref(var("m"))))
    return gawe("cabang-loop-return", "silihan-urip-liwat-cabang",
                Program(body=body), TOLAK, rng=rng)


@template("cabang-loop-return")
def _(rng):
    body = (iki("x", lit(1)), iki("m", ref(var("x"), mut=True)),
            yen(lit(True), (assign(deref(var("m")), lit(2)),),
                (assign(deref(var("m")), lit(3)),)),
            nulis(var("x")))
    return gawe("cabang-loop-return", "silihan-cabang-gabung",
                Program(body=body), TERIMA, rng=rng)


@template("cabang-loop-return")
def _(rng):
    body = (iki("s", lit("a")), iki("i", lit(0)),
            nalika(binop("<", var("i"), lit(2)),
                   (iki("t", var("s")),
                    assign(var("i"), binop("+", var("i"), lit(1))))),
            nulis(var("i")))
    return gawe("cabang-loop-return", "puteran-pindah-tanpa-isi",
                Program(body=body), TOLAK, rng=rng)


@template("cabang-loop-return")
def _(rng):
    body = (iki("s", lit("a")), iki("i", lit(0)),
            nalika(binop("<", var("i"), lit(2)),
                   (iki("t", var("s")), assign(var("s"), lit("b")),
                    nulis(var("t")),
                    assign(var("i"), binop("+", var("i"), lit(1))))),
            nulis(var("s")))
    return gawe("cabang-loop-return", "puteran-pindah-isi-maneh",
                Program(body=body), TERIMA, rng=rng)


@template("cabang-loop-return")
def _(rng):
    body = (iki("skor", lit(0)), iki("i", lit(0)),
            nalika(binop("<", var("i"), lit(3)),
                   (iki("m", ref(var("skor"), mut=True)),
                    assign(deref(var("m")),
                           binop("+", deref(var("m")), lit(10))),
                    nulis(var("skor")),
                    assign(var("i"), binop("+", var("i"), lit(1))))),
            nulis(var("skor")))
    return gawe("cabang-loop-return", "puteran-silihan-digawe-maneh",
                Program(body=body), TERIMA, rng=rng)


@template("cabang-loop-return")
def _(rng):
    body = (iki("x", lit(1)), iki("m", ref(var("x"), mut=True)),
            iki("i", lit(0)),
            nalika(binop("<", var("i"), lit(2)),
                   (assign(var("x"), lit(5)),
                    assign(deref(var("m")), lit(6)),
                    assign(var("i"), binop("+", var("i"), lit(1))))),
            nulis(var("x")))
    return gawe("cabang-loop-return", "puteran-silihan-urip-nyabrang",
                Program(body=body), TOLAK, rng=rng)


@template("cabang-loop-return")
def _(rng):
    decl = fungsi("f", (("c", "bolean"),), "utuh", (
        iki("x", lit(1)), iki("m", ref(var("x"), mut=True)),
        yen(var("c"), (mbalekake(deref(var("m"))),)),
        assign(deref(var("m")), lit(2)), mbalekake(var("x"))))
    body = (nulis(call("f", lit(True))),)
    return gawe("cabang-loop-return", "balen-awal-silihan",
                Program((decl,), body), TERIMA, bungkus=False)


@template("cabang-loop-return")
def _(rng):
    decl = fungsi("f", (("c", "bolean"),), "utuh", (
        iki("s", lit("a")),
        yen(var("c"), (iki("t", var("s")),
                       mbalekake(dawa_e(var("t"))))),
        mbalekake(dawa_e(var("s")))))
    body = (nulis(call("f", lit(False))),)
    return gawe("cabang-loop-return", "balen-awal-pindah-cabang",
                Program((decl,), body), TERIMA, bungkus=False)


@template("cabang-loop-return")
def _(rng):
    body = (iki("k", enum_lit("mbokmenawa", "Ana", (lit("a"),)),
                "mbokmenawa<tulisan>"),
            iki("s", lit("x")), iki("r", ref(var("s"))),
            cocogake(var("k"),
                     (("Ana(v)", (nulis(var("v"), deref(var("r"))),),
                       None),
                      ("OraAna", (nulis(lit(0)),), None))),
            assign(var("s"), lit("y")), nulis(var("s")))
    return gawe("cabang-loop-return", "cocogake-silihan-arm",
                Program(body=body), TERIMA, rng=rng)


@template("cabang-loop-return")
def _(rng):
    body = (iki("s", lit("a")),
            nalika(binop(">", dawa_e(var("s")), lit(0)),
                   (iki("t", var("s")), nulis(var("t")))),
            nulis(lit(0)))
    return gawe("cabang-loop-return", "kahanan-puteran-pindah",
                Program(body=body), TOLAK, rng=rng)


@template("cabang-loop-return")
def _(rng):
    body = (iki("x", lit(0)),
            kanggo_range("i", lit(1), lit(3),
                         (iki("m", ref(var("x"), mut=True)),
                          assign(deref(var("m")),
                                 binop("+", deref(var("m")), var("i"))),
                          nulis(var("x")))),
            nulis(var("x")))
    return gawe("cabang-loop-return", "kanggo-silihan-saben-puteran",
                Program(body=body), TERIMA, rng=rng)


# ------------------------------------------------------------ balen silihan
@template("balen-silihan")
def _(rng):
    body = (iki("s", lit("Arin")),
            iki("r", call("pilih_silihan", (var("s"), "pinjam"))),
            nulis(deref(var("r"))), assign(var("s"), lit("Dien")),
            nulis(var("s")))
    return gawe("balen-silihan", "siji-parameter",
                Program((fn_pilih_silihan(),), body), TERIMA, rng=rng)


@template("balen-silihan")
def _(rng):
    body = (iki("s", lit("a")),
            iki("r", call("pilih_silihan", (var("s"), "pinjam"))),
            assign(var("s"), lit("b")), nulis(deref(var("r"))))
    return gawe("balen-silihan", "owahi-sakwise-balen-urip",
                Program((fn_pilih_silihan(),), body), TOLAK, rng=rng)


@template("balen-silihan")
def _(rng):
    decl = fungsi("k", (("r", "&tulisan"),), "&tulisan",
                     (iki("lokal", lit("a")),
                      mbalekake(ref(var("lokal")))))
    body = (iki("s", lit("x")),
            nulis(deref(call("k", (var("s"), "pinjam")))),)
    return gawe("balen-silihan", "balen-lokal", Program((decl,), body),
                TOLAK, bungkus=False)


@template("balen-silihan")
def _(rng):
    decl = fungsi("k", (("r", "&tulisan"),), "&tulisan",
                     (mbalekake(ref(lit("a"))),))
    body = (iki("s", lit("x")),
            nulis(deref(call("k", (var("s"), "pinjam")))),)
    return gawe("balen-silihan", "balen-sauntara",
                Program((decl,), body), TOLAK, bungkus=False)


@template("balen-silihan")
def _(rng):
    decl = fungsi("k", (("u", "&W"),), "&tulisan",
                     (mbalekake(ref(field_e(var("u"), "s"))),))
    body = (iki("u", w_lit(rng)),
            iki("r", call("k", (var("u"), "pinjam"))),
            nulis(deref(var("r"))),
            assign(field_e(var("u"), "n"), lit(9)),
            nulis(field_e(var("u"), "n")))
    return gawe("balen-silihan", "balen-perangan-parameter",
                Program((W_DECL, decl), body), TERIMA, rng=rng)


@template("balen-silihan")
def _(rng):
    decl = fungsi("k", (("r", "&owah utuh"),), "&owah utuh",
                     (mbalekake(var("r")),))
    body = (iki("x", lit(1)),
            iki("m", call("k", (var("x"), "pinjam-owah"))),
            assign(deref(var("m")), lit(2)), nulis(var("x")))
    return gawe("balen-silihan", "balen-owah-siji",
                Program((decl,), body), TERIMA, rng=rng)


@template("balen-silihan")
def _(rng):
    decl = fungsi("pilih", (("a", "&tulisan"), ("b", "&tulisan")),
                     "&tulisan", (mbalekake(var("a")),))
    body = (iki("s", lit("a")), iki("t", lit("b")),
            nulis(deref(call("pilih", (var("s"), "pinjam"),
                             (var("t"), "pinjam")))))
    return gawe("balen-silihan", "loro-parameter-tanpa-jeneng",
                Program((decl,), body), TOLAK, TERIMA, LEBIH_KETAT,
                "ELISION-LORO-PARAMETER-BUTUH-JENENG",
                "Jowo butuh 'a cetha; emisi Rust nganggo 'a", bungkus=False)


@template("balen-silihan")
def _(rng):
    decl = fungsi("pilih", (("a", "&owah utuh"), ("b", "&owah utuh")),
                     "&owah utuh", (mbalekake(var("a")),))
    body = (iki("x", lit(1)), iki("y", lit(2)),
            iki("m", call("pilih", (var("x"), "pinjam-owah"),
                          (var("y"), "pinjam-owah"))),
            assign(deref(var("m")), lit(3)), nulis(var("x"), var("y")))
    return gawe("balen-silihan", "loro-owah-tanpa-jeneng",
                Program((decl,), body), TOLAK, TERIMA, LEBIH_KETAT,
                "LORO-SUMBER-OWAH-DITOLAK",
                "balen &owah kudu persis siji sumber &owah", bungkus=False)


@template("balen-silihan")
def _(rng):
    decl = fungsi("k", (("r", "&'a tulisan"),),
                     "mbokmenawa<&'a tulisan>",
                     (mbalekake(enum_lit("mbokmenawa", "Ana",
                                         (var("r"),))),),
                     generik=("'a",))
    body = (iki("s", lit("a")),
            cocogake(call("k", (var("s"), "pinjam")),
                     (("Ana(r)", (nulis(deref(var("r"))),), None),
                      ("OraAna", (nulis(lit(0)),), None))))
    return gawe("balen-silihan", "mbokmenawa-silihan-balen",
                Program((decl,), body), TERIMA, bungkus=False)


@template("balen-silihan")
def _(rng):
    decl = fungsi("k", (("r", "&'a tulisan"),),
                     "asil<&'a tulisan, tulisan>",
                     (mbalekake(enum_lit("asil", "Kasil", (var("r"),))),),
                     generik=("'a",))
    body = (iki("s", lit("a")),
            cocogake(call("k", (var("s"), "pinjam")),
                     (("Kasil(r)", (nulis(deref(var("r"))),), None),
                      ("Kliru(e)", (nulis(var("e")),), None))))
    return gawe("balen-silihan", "asil-silihan-balen",
                Program((decl,), body), TERIMA, bungkus=False)


@template("balen-silihan")
def _(rng):
    impl = nglakoni("W", (fungsi(
        "jupuk_s", (("awake", "&awake"),), "&tulisan",
        (mbalekake(ref(field_e(var("awake"), "s"))),)),))
    body = (iki("u", w_lit(rng)), nulis(deref(method(var("u"),
                                                      "jupuk_s"))))
    return gawe("balen-silihan", "cara-balen-silihan",
                Program((W_DECL, impl), body), TERIMA, rng=rng)


# ---------------------------------------------------------- lifetime bernama
@template("lifetime-bernama")
def _(rng):
    decl = fungsi("pilih", (("r", "&'a tulisan"),), "&'a tulisan",
                     (mbalekake(var("r")),), generik=("'a",))
    body = (iki("s", lit("a")),
            nulis(deref(call("pilih", (var("s"), "pinjam")))))
    return gawe("lifetime-bernama", "siji-jeneng",
                Program((decl,), body), TERIMA, bungkus=False)


@template("lifetime-bernama")
def _(rng):
    decl = fungsi("pilih", (("a", "&'a tulisan"),
                               ("b", "&'b tulisan")), "&'a tulisan",
                     (mbalekake(var("a")),), generik=("'a", "'b"))
    body = (iki("s", lit("a")), iki("t", lit("b")),
            iki("r", call("pilih", (var("s"), "pinjam"),
                          (var("t"), "pinjam"))),
            assign(var("t"), lit("c")), nulis(deref(var("r"))))
    return gawe("lifetime-bernama", "loro-jeneng-balen-a",
                Program((decl,), body), TERIMA, bungkus=False)


@template("lifetime-bernama")
def _(rng):
    # balen 'a nanging sing dibalekake b ('b): Rust nolak, Jowo sintaks
    decl = fungsi("pilih", (("a", "&'a tulisan"),
                               ("b", "&'b tulisan")), "&'a tulisan",
                     (mbalekake(var("b")),), generik=("'a", "'b"))
    body = (iki("s", lit("a")), iki("t", lit("b")),
            nulis(deref(call("pilih", (var("s"), "pinjam"),
                             (var("t"), "pinjam")))))
    return gawe("lifetime-bernama", "balen-jeneng-kliru",
                Program((decl,), body), TOLAK, bungkus=False)


@template("lifetime-bernama")
def _(rng):
    decl = fungsi("k", (("r", "&'a tulisan"),), "&'a tulisan",
                     (iki("lokal", lit("x")),
                      mbalekake(ref(var("lokal")))), generik=("'a",))
    body = (iki("s", lit("a")),
            nulis(deref(call("k", (var("s"), "pinjam")))),)
    return gawe("lifetime-bernama", "balen-lokal-jeneng",
                Program((decl,), body), TOLAK, bungkus=False)


@template("lifetime-bernama")
def _(rng):
    decl = fungsi("k", (("r", "&'a tulisan"),), "&'a tulisan",
                     (mbalekake(var("r")),), generik=("'a",))
    body = (iki("r", call("k", (lit("a"), "pinjam"))),
            nulis(deref(var("r"))))
    # &String::from sauntara: Rust nolak; literal tulisan Jowo
    # 'selawase, mula silihane oleh disimpen
    return gawe("lifetime-bernama", "silihan-cendhak-saka-karep",
                Program((decl,), body), TERIMA, TOLAK, LEBIH_LONGGAR,
                "LITERAL-TULISAN-SELAWASE",
                "literal tulisan Jowo urip 'selawase", bungkus=False)


@template("lifetime-bernama")
def _(rng):
    w = wangun("Panyimpen", (("r", "&'a tulisan"), ("n", "utuh")),
               generik=("'a",))
    body = (iki("s", lit("a")),
            iki("p", struct_lit("Panyimpen",
                                (("r", ref(var("s"))), ("n", lit(1))))),
            nulis(deref(field_e(var("p"), "r"))),
            assign(var("s"), lit("b")), nulis(var("s")))
    return gawe("lifetime-bernama", "wangun-isi-silihan-jeneng",
                Program((w,), body), TERIMA, rng=rng)


@template("lifetime-bernama")
def _(rng):
    decl = fungsi("k", (("x", "T"),), "utuh", (mbalekake(lit(1)),),
                     generik=("'a", "T: BisaSalin"))
    body = (nulis(call("k", lit("a"))),)
    return gawe("lifetime-bernama", "umum-wates-umur",
                Program((decl,), body), TOLAK, TERIMA, LEBIH_KETAT,
                "LIFETIME-ORA-DIENGGO-DITOLAK",
                "'a ora dienggo ing tandha tangan ditolak Hansip",
                bungkus=False)


@template("lifetime-bernama")
def _(rng):
    decl = fungsi("k", (("a", "&'a tulisan"), ("b", "&'b tulisan")),
                     "&'b tulisan", (mbalekake(var("b")),),
                     generik=("'a: 'b", "'b"))
    body = (iki("s", lit("a")), iki("t", lit("b")),
            nulis(deref(call("k", (var("s"), "pinjam"),
                             (var("t"), "pinjam")))))
    return gawe("lifetime-bernama", "outlives-jeneng",
                Program((decl,), body), TERIMA, bungkus=False)


@template("lifetime-bernama")
def _(rng):
    decls = (raw_d(
        "fungsi tetep(x: &'selawase tulisan) -> &'selawase tulisan:\n"
        "    mbalekake x",
        "pub fn tetep(x: &'static str) -> &'static str { x }"),)
    body = (raw_s('iki r = tetep("halo")\nnulis *r',
                  'let mut r = tetep("halo"); crate::waca(&r);'),)
    return gawe("lifetime-bernama", "selawase-literal",
                Program(decls, body), TERIMA, bungkus=False)


@template("lifetime-bernama")
def _(rng):
    decl = fungsi("pilih", (("a", "&'a tulisan"),
                               ("b", "&'a tulisan")), "&'a tulisan",
                     (mbalekake(var("a")),), generik=("'a",))
    body = (raw_s("iki s = \"a\"\nnulis *pilih<'_>(&s, &s)",
                  'let mut s = String::from("a"); '
                  "crate::waca(&*pilih(&s, &s));"),)
    return gawe("lifetime-bernama", "turbofish-anonim",
                Program((decl,), body), TERIMA,
                mutasi="turbofish '_ Jowo; Rust elision (late-bound "
                       "ora oleh turbofish)", bungkus=False)


# ------------------------------------------------ wangun/pamilih isi silihan
@template("wangun-pamilih-pinjaman")
def _(rng):
    w = wangun("Panyimpen", (("r", "&'a tulisan"), ("n", "utuh")),
               generik=("'a",))
    body = (iki("s", lit("a")),
            iki("p", struct_lit("Panyimpen",
                                (("r", ref(var("s"))), ("n", lit(1))))),
            nulis(deref(field_e(var("p"), "r"))))
    return gawe("wangun-pamilih-pinjaman", "wangun-silihan",
                Program((w,), body), TERIMA, rng=rng)


@template("wangun-pamilih-pinjaman")
def _(rng):
    w = wangun("Panyimpen", (("r", "&'a owah utuh"),),
               generik=("'a",))
    body = (iki("x", lit(1)),
            iki("p", struct_lit("Panyimpen",
                                (("r", ref(var("x"), mut=True)),))),
            assign(deref(field_e(var("p"), "r")), lit(2)),
            nulis(var("x")))
    return gawe("wangun-pamilih-pinjaman", "wangun-silihan-owah",
                Program((w,), body), TERIMA, rng=rng)


@template("wangun-pamilih-pinjaman")
def _(rng):
    p = pamilih("Pilihan", (("Ana", ("&'a tulisan",)), ("OraAna", ())),
                generik=("'a",))
    body = (iki("s", lit("a")),
            iki("p", enum_lit("Pilihan", "Ana", (ref(var("s")),))),
            cocogake(var("p"),
                     (("Pilihan.Ana(r)", (nulis(deref(var("r"))),), None),
                      ("Pilihan.OraAna", (nulis(lit(0)),), None))))
    return gawe("wangun-pamilih-pinjaman", "pamilih-silihan",
                Program((p,), body), TERIMA, rng=rng)


@template("wangun-pamilih-pinjaman")
def _(rng):
    body = (iki("s", lit("a")), iki("t", tuple_lit([ref(var("s")),
                                                    lit(1)])),
            nulis(deref(field_e(var("t"), "0"))),
            assign(var("s"), lit("b")), nulis(var("s")))
    return gawe("wangun-pamilih-pinjaman", "tuple-silihan-sepakat",
                Program(body=body), TERIMA, rng=rng)


@template("wangun-pamilih-pinjaman")
def _(rng):
    body = (iki("s", lit("a")), iki("d", list_lit([ref(var("s"))])),
            nulis(deref(index_e(var("d"), lit(0)))),
            assign(var("s"), lit("b")), nulis(var("s")))
    return gawe("wangun-pamilih-pinjaman", "dhaptar-silihan-sepakat",
                Program(body=body), TERIMA, rng=rng)


@template("wangun-pamilih-pinjaman")
def _(rng):
    body = (iki("s", lit("a")),
            iki("k", enum_lit("mbokmenawa", "Ana", (ref(var("s")),)),
                "mbokmenawa<&'_ tulisan>"),
            cocogake(var("k"),
                     (("Ana(r)", (nulis(deref(var("r"))),), None),
                      ("OraAna", (nulis(lit(0)),), None))))
    return gawe("wangun-pamilih-pinjaman", "mbokmenawa-silihan-anotasi",
                Program(body=body), TOLAK, TERIMA, LEBIH_KETAT,
                "ANOTASI-SILIHAN-NJERO-BUTUH-HOLDER",
                "silihan njero anotasi kudu liwat holder wangun<'a>",
                rng=rng)


@template("wangun-pamilih-pinjaman")
def _(rng):
    w = wangun("Wadhah", (("isi", "T"),), generik=("T",))
    body = (iki("s", lit("a")),
            iki("w", struct_lit("Wadhah", (("isi", ref(var("s"))),)),
                "Wadhah<&'_ tulisan>"),
            nulis(deref(field_e(var("w"), "isi"))))
    return gawe("wangun-pamilih-pinjaman", "umum-isi-silihan",
                Program((w,), body), TOLAK, TERIMA, LEBIH_KETAT,
                "ANOTASI-SILIHAN-NJERO-BUTUH-HOLDER",
                "T = &'_ ora oleh; enggo holder wangun<'a>", rng=rng)


@template("wangun-pamilih-pinjaman")
def _(rng):
    w = wangun("Panyimpen", (("r", "&'a tulisan"),), generik=("'a",))
    body = (iki("s", lit("a")),
            iki("p", struct_lit("Panyimpen", (("r", ref(var("s"))),))),
            assign(var("s"), lit("b")),
            nulis(deref(field_e(var("p"), "r"))))
    return gawe("wangun-pamilih-pinjaman", "wangun-silihan-owahi-indhuk",
                Program((w,), body), TOLAK, rng=rng)


@template("wangun-pamilih-pinjaman")
def _(rng):
    w = wangun("Panyekel", (("isi", "&'a tulisan"),), generik=("'a",))
    impl = nglakoni("Panyekel<'a>", (fungsi(
        "jupuk", (("awake", "&awake"),), "&'a tulisan",
        (mbalekake(field_e(var("awake"), "isi")),)),), generik=("'a",))
    body = (iki("s", lit("a")),
            iki("p", struct_lit("Panyekel",
                                (("isi", ref(var("s"))),))),
            nulis(deref(method(var("p"), "jupuk"))))
    return gawe("wangun-pamilih-pinjaman", "cara-holder-jeneng",
                Program((w, impl), body), TERIMA, rng=rng)


# ---------------------------------------------- generik/watak/dinamis
@template("generik-watak-dinamis")
def _(rng):
    decl = fungsi("k", (("r", "&T"),), "&T", (mbalekake(var("r")),),
                     generik=("T",))
    body = (iki("s", lit("a")),
            nulis(deref(call("k", (var("s"), "pinjam")))))
    return gawe("generik-watak-dinamis", "umum-silihan-balen",
                Program((decl,), body), TERIMA, bungkus=False)


@template("generik-watak-dinamis")
def _(rng):
    decl = fungsi("k", (("x", "T"),), "T", (mbalekake(var("x")),),
                     generik=("T",))
    body = (iki("s", lit("a")), nulis(call("k", var("s"))),
            nulis(var("s")))
    return gawe("generik-watak-dinamis", "umum-pindah",
                Program((decl,), body), TOLAK, bungkus=False)


@template("generik-watak-dinamis")
def _(rng):
    decl = fungsi("k", (("x", "T"),), "T",
                     (mbalekake(salinan_e(var("x"))),),
                     generik=("T: BisaSalin",))
    body = (iki("s", lit("a")), nulis(call("k", var("s"))),
            nulis(var("s")))
    # x dipindah mlebu k; salinan njero ora nylametake s ing njaba
    return gawe("generik-watak-dinamis", "umum-wates-salin-pindah",
                Program((decl,), body), TOLAK, bungkus=False)


@template("generik-watak-dinamis")
def _(rng):
    w = wangun("Wadhah", (("isi", "T"), ("n", "utuh")), generik=("T",))
    body = (iki("w", struct_lit("Wadhah", (("isi", lit("a")),
                                           ("n", lit(1))))),
            iki("a", ref(field_e(var("w"), "n"), mut=True)),
            nulis(field_e(var("w"), "isi", salin=True)),
            assign(deref(var("a")), lit(2)),
            nulis(field_e(var("w"), "n")))
    return gawe("generik-watak-dinamis", "umum-perangan-kapisah",
                Program((w,), body), TERIMA, rng=rng)


@template("generik-watak-dinamis")
def _(rng):
    trait = watak("Etung", (fungsi("cacah", (("awake", "awake"),),
                                      "utuh", ()),
                            fungsi("nambah",
                                      (("awake", "&owah awake"),),
                                      "kosong", ())))
    e = wangun("E", (("n", "utuh"),))
    impl = nglakoni("E", (
        fungsi("cacah", (("awake", "awake"),), "utuh",
                  (mbalekake(field_e(var("awake"), "n")),)),
        fungsi("nambah", (("awake", "&owah awake"),), "kosong",
                  (assign(field_e(var("awake"), "n"),
                          binop("+", field_e(var("awake"), "n"),
                                lit(1))),)),
    ), watak_="Etung")
    body = (iki("o", call("dinamis<Etung>",
                           struct_lit("E", (("n", lit(1)),)),
                           rust="std::rc::Rc::new(std::cell::RefCell::new({0})) as std::rc::Rc<std::cell::RefCell<dyn Etung>>"),
                "dinamis<Etung>"),
            expr_stmt(method(var("o"), "nambah",
                             rust="{0}.borrow_mut().nambah()")),
            nulis(method(var("o"), "cacah",
                         rust="{0}.borrow().cacah()")))
    return gawe("generik-watak-dinamis", "dinamis-cara-owah",
                Program((trait, e, impl), body), TERIMA, rng=rng)


@template("generik-watak-dinamis")
def _(rng):
    trait = watak("Etung", (fungsi("cacah", (("awake", "awake"),),
                                      "utuh", ()),))
    e = wangun("E", (("n", "utuh"),))
    impl = nglakoni("E", (fungsi(
        "cacah", (("awake", "awake"),), "utuh",
        (mbalekake(field_e(var("awake"), "n")),)),), watak_="Etung")
    gawe_o = iki("o", call(
        "dinamis<Etung>", struct_lit("E", (("n", lit(1)),)),
        rust="std::rc::Rc::new(std::cell::RefCell::new({0})) as std::rc::Rc<std::cell::RefCell<dyn Etung>>"),
        "dinamis<Etung>")
    if rng.random() < 0.5:
        body = (gawe_o, iki("q", var("o")),
                nulis(method(var("o"), "cacah",
                             rust="{0}.borrow().cacah()")))
        return gawe("generik-watak-dinamis", "dinamis-dipindah",
                    Program((trait, e, impl), body), TOLAK, rng=rng)
    body = (gawe_o, iki("q", salinan_e(var("o"))),
            nulis(method(var("o"), "cacah",
                         rust="{0}.borrow().cacah()"),
                  method(var("q"), "cacah",
                         rust="{0}.borrow().cacah()")))
    return gawe("generik-watak-dinamis", "dinamis-salinan-rc",
                Program((trait, e, impl), body), TERIMA,
                mutasi="dinamis Rc, salinan nambah refcount", rng=rng)


@template("generik-watak-dinamis")
def _(rng):
    trait = watak("A", (fungsi("a", (("awake", "awake"),), "utuh",
                                  ()),))
    e = wangun("E", (("n", "utuh"),))
    decl = fungsi("k", (("o", "&dinamis<A>"),), "utuh",
                     (mbalekake(method(var("o"), "a",
                                       rust="{0}.borrow().a()")),))
    impl = nglakoni("E", (fungsi(
        "a", (("awake", "awake"),), "utuh",
        (mbalekake(field_e(var("awake"), "n")),)),), watak_="A")
    body = (iki("o", call("dinamis<A>", struct_lit("E", (("n", lit(3)),)),
                          rust="std::rc::Rc::new(std::cell::RefCell::new({0})) as std::rc::Rc<std::cell::RefCell<dyn A>>"),
                "dinamis<A>"),
            nulis(call("k", (var("o"), "pinjam"))),
            nulis(method(var("o"), "a", rust="{0}.borrow().a()")))
    return gawe("generik-watak-dinamis", "silihan-dinamis",
                Program((trait, e, impl, decl), body), TERIMA,
                bungkus=False)


@template("generik-watak-dinamis")
def _(rng):
    trait = watak("A", (fungsi("a", (("awake", "awake"),), "Awake",
                                  ()),))
    e = wangun("E", (("n", "utuh"),))
    impl = nglakoni("E", (fungsi(
        "a", (("awake", "awake"),), "E", (mbalekake(deref(var("awake"))),)),
        ), watak_="A")
    body = (iki("o", call("dinamis<A>", struct_lit("E", (("n", lit(1)),)),
                          rust="std::rc::Rc::new(std::cell::RefCell::new({0})) as std::rc::Rc<std::cell::RefCell<dyn A>>"),
                "dinamis<A>"),
            nulis(lit(1)))
    return gawe("generik-watak-dinamis", "dinamis-awake-wuda",
                Program((trait, e, impl), body), TOLAK,
                mutasi="ora object-safe ing loro-lorone", rng=rng)


@template("generik-watak-dinamis")
def _(rng):
    w = wangun("W", (("x", "utuh"),), generik=("T",))
    body = (nulis(lit(1)),)
    return gawe("generik-watak-dinamis", "umum-ora-dienggo",
                Program((w,), body), TOLAK, rng=rng)


@template("generik-watak-dinamis")
def _(rng):
    trait = watak("Sumber", (fungsi("jupuk",
                                       (("awake", "&'a awake"),),
                                       "Awake.Asil", ()),),
                  generik=("'a",), gandheng=(("Asil", None),))
    e = wangun("E", (("s", "tulisan"),))
    impl = nglakoni("E", (fungsi(
        "jupuk", (("awake", "&'a awake"),), "&'a tulisan",
        (mbalekake(ref(field_e(var("awake"), "s"))),)),),
        watak_="Sumber<'a>", generik=("'a",),
        gandheng=(("Asil", "&'a tulisan"),))
    body = (iki("e", struct_lit("E", (("s", lit("a")),))),
            nulis(deref(method(var("e"), "jupuk"))))
    return gawe("generik-watak-dinamis", "gandheng-silihan",
                Program((trait, e, impl), body), TERIMA, rng=rng)


@template("generik-watak-dinamis")
def _(rng):
    decls = (raw_d(
        "watak Ringkes:\n"
        "    fungsi ringkes(&awake) -> tulisan\n"
        "wangun Wong:\n"
        "    jeneng: tulisan\n"
        "nglakoni Ringkes kanggo Wong:\n"
        "    fungsi ringkes(&awake) -> tulisan:\n"
        "        mbalekake awake.jeneng\n"
        "fungsi tampil<'a>(d: dinamis<'a, Ringkes>) -> tulisan:\n"
        "    mbalekake d.ringkes()",
        "pub trait Ringkes { fn ringkes(&self) -> String; }\n"
        "#[derive(Clone)] pub struct Wong { pub jeneng: String }\n"
        "impl Ringkes for Wong { fn ringkes(&self) -> String "
        "{ self.jeneng.clone() } }\n"
        "pub fn tampil<'a>(d: std::rc::Rc<std::cell::RefCell<"
        "dyn Ringkes + 'a>>) -> String { d.borrow().ringkes() }"),)
    body = (raw_s(
        'iki w = Wong { jeneng: "Arin" }\n'
        "nulis tampil(dinamis<'_, Ringkes>(w))",
        'let mut w = Wong { jeneng: String::from("Arin") }; '
        "crate::waca(&tampil(std::rc::Rc::new("
        "std::cell::RefCell::new(w))));"),)
    return gawe("generik-watak-dinamis", "dinamis-jeneng-parameter",
                Program(decls, body), TERIMA, bungkus=False)


# ----------------------------------------------------------------- cekelan
@template("cekelan")
def _(rng):
    body = (iki("x", lit(10)),
            iki("f", closure((), "utuh",
                             binop("+", var("x"), lit(1)),
                             tangkapan=(("x", False),))),
            assign(var("x"), lit(99)), nulis(call("f"), var("x")))
    return gawe("cekelan", "snapshot-maca", Program(body=body), TERIMA,
                mutasi="tangkapan snapshot, emisi clone+move", rng=rng)


@template("cekelan")
def _(rng):
    body = (iki("x", lit(0)),
            iki("f", closure((), "utuh",
                             (assign(var("x"),
                                     binop("+", var("x"), lit(1))),
                              mbalekake(var("x"))),
                             tangkapan=(("x", True),), mode="fnmut")),
            nulis(call("f"), call("f"), var("x")))
    return gawe("cekelan", "snapshot-owah-fnmut", Program(body=body),
                TERIMA, rng=rng)


@template("cekelan")
def _(rng):
    body = (iki("s", lit("a")),
            iki("f", closure((), "tulisan", salinan_e(var("s")),
                             tangkapan=(("s", False),))),
            nulis(call("f"), call("f"), var("s")))
    return gawe("cekelan", "balen-tangkapan-pindho",
                Program(body=body), TERIMA,
                mutasi="snapshot dibalekake salinane saben panggilan",
                rng=rng)


@template("cekelan")
def _(rng):
    body = (raw_s(
        'iki s = "a"\n'
        "iki f = fungsi nyekel(&s) () -> utuh: dawa(*s)\n"
        "nulis f()\nnulis s",
        'let mut s = String::from("a"); '
        "let mut f = || s.len() as i64; "
        "crate::waca(&f()); crate::waca(&s);"),)
    return gawe("cekelan", "nyekel-silihan-lokal", Program(body=body),
                TERIMA,
                mutasi="cekelan nyilih lokal, ora lolos lingkup",
                rng=rng)


@template("cekelan")
def _(rng):
    body = (raw_s(
        "iki x = 1\n"
        "iki d: dhaptar<fungsi() -> utuh> = "
        "[fungsi nyekel(&x) () -> utuh: *x]\n"
        "nulis d[0]()",
        "let mut x = 1i64; let mut d = vec![|| x]; "
        "crate::waca(&d[0]());"),)
    return gawe("cekelan", "nyilih-disimpen-dhaptar",
                Program(body=body), TOLAK, TERIMA, LEBIH_KETAT,
                "CEKELAN-NYILIH-ORA-OLEH-DISIMPEN",
                "cekelan berpinjaman mung lokal/parameter", rng=rng)


@template("cekelan")
def _(rng):
    body = (raw_s(
        "iki s = \"a\"\n"
        "iki r = &s\n"
        "iki f = fungsi () -> tulisan: salinan(*r)\n"
        "nulis f()",
        'let mut s = String::from("a"); let mut r = &s; '
        "let mut f = move || r.clone(); crate::waca(&f());"),)
    return gawe("cekelan", "snapshot-variabel-silihan",
                Program(body=body), TOLAK, TERIMA, LEBIH_KETAT,
                "CEKELAN-SNAPSHOT-SILIHAN-DITOLAK",
                "snapshot ora oleh nyekel variabel silihan; "
                "enggo nyekel(&s)", rng=rng)


@template("cekelan")
def _(rng):
    body = (iki("x", lit(1)), iki("m", ref(var("x"), mut=True)),
            iki("f", closure((), "utuh", var("x"),
                             tangkapan=(("x", False),))),
            nulis(deref(var("m")), call("f")))
    return gawe("cekelan", "tangkapan-sakwise-owah-urip",
                Program(body=body), TOLAK, rng=rng)


@template("cekelan")
def _(rng):
    body = (iki("s", lit("a")), iki("t", var("s")),
            iki("f", closure((), "tulisan", salinan_e(var("s")),
                             tangkapan=(("s", False),))),
            nulis(call("f"), var("t")))
    return gawe("cekelan", "tangkapan-dipindah", Program(body=body),
                TOLAK, rng=rng)


@template("cekelan")
def _(rng):
    body = (raw_s("iki f = fungsi (r: &tulisan) -> &tulisan: r",
                  "let mut f: fn(&String) -> &String = |r| r;"),
            iki("s", lit("a")),
            nulis(deref(call("f", (var("s"), "pinjam")))))
    return gawe("cekelan", "parameter-balen-silihan",
                Program(body=body), TERIMA, rng=rng)


@template("cekelan")
def _(rng):
    w = wangun("W", (("f", "fungsi(utuh) -> utuh"),))
    body = (iki("x", lit(10)),
            iki("w", struct_lit("W", (("f", closure(
                (("v", "utuh"),), "utuh", binop("+", var("v"), var("x")),
                tangkapan=(("x", False),))),))),
            assign(var("x"), lit(99)),
            nulis(call("w.f", lit(1)), var("x")))
    # w.f(...) ing Rust: (w.f)(1)
    body = body[:-1] + (raw_s("nulis w.f(1), x",
                              "crate::waca(&(w.f)(1i64)); "
                              "crate::waca(&x);"),)
    return gawe("cekelan", "disimpen-perangan",
                Program((w,), body), TERIMA, rng=rng)


@template("cekelan")
def _(rng):
    body = (iki("f", closure((("v", "utuh"),), "utuh",
                             binop("+", var("v"), lit(1)))),
            iki("g", salinan_e(var("f"))),
            nulis(call("f", lit(1)), call("g", lit(2))))
    return gawe("cekelan", "salinan-cekelan", Program(body=body),
                TERIMA, mutasi="cekelan Rc, salinan oleh", rng=rng)


@template("cekelan")
def _(rng):
    decl = fungsi("lakokake", (("f", "fungsi(utuh) -> utuh"),
                                  ("v", "utuh")), "utuh",
                     (mbalekake(call("f", var("v"))),))
    body = (iki("x", lit(10)),
            nulis(call("lakokake",
                       closure((("v", "utuh"),), "utuh",
                               binop("+", var("v"), var("x")),
                               tangkapan=(("x", False),)),
                       lit(1))),
            assign(var("x"), lit(99)), nulis(var("x")))
    return gawe("cekelan", "isian-fungsi", Program((decl,), body),
                TERIMA, bungkus=False)


@template("cekelan")
def _(rng):
    body = (iki("s", lit("a")),
            iki("f", closure((), "tulisan", salinan_e(var("s")),
                             tangkapan=(("s", False),))),
            iki("t", var("s")), nulis(call("f"), var("t")))
    return gawe("cekelan", "snapshot-banjur-pindah-asli",
                Program(body=body), TERIMA, rng=rng)


@template("cekelan")
def _(rng):
    decls = (raw_d(
        "fungsi lakokake(f: fungsi_owah() -> utuh) -> utuh:\n"
        "    mbalekake f() + f()",
        "pub fn lakokake<F: FnMut() -> i64>(mut f: F) -> i64 "
        "{ f() + f() }"),)
    body = (raw_s(
        "iki etung = 0\n"
        "nulis lakokake(fungsi nyekel(&owah etung) () -> utuh:\n"
        "    *etung = *etung + 1\n"
        "    mbalekake *etung\n"
        ")\n"
        "nulis etung",
        "let mut etung = 0i64; "
        "crate::waca(&lakokake(|| { etung += 1; etung })); "
        "crate::waca(&etung);"),)
    return gawe("cekelan", "owah-jinising-parameter",
                Program(decls, body), TERIMA, bungkus=False)


@template("cekelan")
def _(rng):
    body = (raw_s(
        'iki jeneng = "Arin"\n'
        "iki f: fungsi_siji() -> tulisan = "
        "fungsi nyekel(pindhah jeneng) () -> tulisan: jeneng\n"
        "nulis f()\nnulis f()",
        'let mut jeneng = String::from("Arin"); '
        "let mut f: Box<dyn FnOnce() -> String> = "
        "Box::new(move || jeneng); "
        "crate::waca(&f()); crate::waca(&f());"),)
    return gawe("cekelan", "siji-kapindho-ditolak",
                Program(body=body), TOLAK, rng=rng)


@template("cekelan")
def _(rng):
    decls = (raw_d("wangun S:\n    a: utuh\n    b: utuh",
                   "#[derive(Clone)] pub struct S "
                   "{ pub a: i64, pub b: i64 }"),)
    body = (raw_s(
        "iki s = S { a: 1, b: 2 }\n"
        "iki f = fungsi nyekel(&owah s.a, &s.b) () -> utuh:\n"
        "    *a = *a + *b\n"
        "    mbalekake *a\n"
        "nulis f()\nnulis s.a\nnulis s.b",
        "let mut s = S { a: 1i64, b: 2i64 }; "
        "let mut f = || { s.a += s.b; s.a }; "
        "crate::waca(&f()); crate::waca(&s.a); "
        "crate::waca(&s.b);"),)
    return gawe("cekelan", "disjoint-perangan",
                Program(decls, body), TERIMA, rng=rng)


@template("cekelan")
def _(rng):
    body = (raw_s(
        "iki f: fungsi(&'a tulisan) -> &'a tulisan = "
        "fungsi (x: &tulisan) -> &tulisan:\n"
        "    mbalekake x\n"
        'iki s = "a"\nnulis *f(&s)',
        "let mut f: for<'a> fn(&'a String) -> &'a String = |r| r; "
        'let mut s = String::from("a"); crate::waca(&*f(&s));'),)
    return gawe("cekelan", "jinising-umur-pengikat",
                Program(body=body), TERIMA, rng=rng)


# -------------------------------------------------------------- async/tembe
def _async_decl(jeneng, params, ret, body):
    return fungsi(jeneng, params, ret, body, async_=True)


def _ngalah():
    return expr_stmt(await_e(call("ngalah_sedhela",
                                  rust="crate::ngalah()")))


@template("async-tembe")
def _(rng):
    decl = _async_decl("f", (), "utuh", (
        iki("s", lit("halo")), iki("r", ref(var("s"))), _ngalah(),
        mbalekake(dawa_e(var("r")))))
    body = (nulis(call("lakokake_bebarengan", call("f"),
                       rust="crate::blokir({0})")),)
    return gawe("async-tembe", "silihan-nyabrang-await",
                Program((decl,), body), TERIMA, bungkus=False)


@template("async-tembe")
def _(rng):
    decl = _async_decl("f", (), "utuh", (
        iki("s", lit("a")), iki("r", ref(var("s"))), _ngalah(),
        assign(var("s"), lit("b")), mbalekake(dawa_e(var("r")))))
    body = (nulis(call("lakokake_bebarengan", call("f"),
                       rust="crate::blokir({0})")),)
    return gawe("async-tembe", "owahi-sakwise-await-silihan-urip",
                Program((decl,), body), TOLAK, bungkus=False)


@template("async-tembe")
def _(rng):
    decl = _async_decl("f", (("r", "&tulisan"),), "utuh",
                       (_ngalah(), mbalekake(dawa_e(var("r")))))
    body = (iki("s", lit("a")),
            nulis(call("lakokake_bebarengan",
                       call("f", (var("s"), "pinjam")),
                       rust="crate::blokir({0})")))
    return gawe("async-tembe", "parameter-silihan-anonim",
                Program((decl,), body), TOLAK, TERIMA, LEBIH_KETAT,
                "ASYNC-PARAM-ANONIM-BUTUH-JENENG",
                "parameter silihan async kudu &'a cetha", bungkus=False)


@template("async-tembe")
def _(rng):
    decl = fungsi("f", (("r", "&'a tulisan"),), "utuh",
                     (_ngalah(), mbalekake(dawa_e(var("r")))),
                     generik=("'a",), async_=True)
    body = (iki("s", lit("a")),
            nulis(call("lakokake_bebarengan",
                       call("f", (var("s"), "pinjam")),
                       rust="crate::blokir({0})")))
    return gawe("async-tembe", "parameter-silihan-jeneng",
                Program((decl,), body), TERIMA, bungkus=False)


@template("async-tembe")
def _(rng):
    decl = fungsi("f", (("r", "&'a utuh"),), "&'a utuh",
                     (_ngalah(), mbalekake(var("r"))),
                     generik=("'a",), async_=True)
    body = (iki("x", lit(1)),
            nulis(call("lakokake_bebarengan",
                       call("f", (var("x"), "pinjam")),
                       rust="crate::blokir({0})")))
    return gawe("async-tembe", "balen-silihan",
                Program((decl,), body), TOLAK, TERIMA, LEBIH_KETAT,
                "ASYNC-BALEN-SILIHAN-DITOLAK",
                "asil tembe kudu diduweni dhewe utawa &'selawase",
                bungkus=False)


@template("async-tembe")
def _(rng):
    decl = _async_decl("f", (("s", "tulisan"),), "utuh",
                       (_ngalah(), mbalekake(dawa_e(var("s")))))
    body = (iki("s", lit("a")), iki("t", call("f", var("s"))),
            nulis(var("s")))
    return gawe("async-tembe", "tembe-mindhah-isian",
                Program((decl,), body), TOLAK, bungkus=False)


@template("async-tembe")
def _(rng):
    decl = _async_decl("f", (), "utuh", (
        iki("t", call("turu_milidhetik", lit(1), rust="crate::turu()")),
        expr_stmt(await_e(var("t"), konsumsi=True)),
        expr_stmt(await_e(var("t"), konsumsi=True)),
        mbalekake(lit(0))))
    body = (nulis(call("lakokake_bebarengan", call("f"),
                       rust="crate::blokir({0})")),)
    return gawe("async-tembe", "await-pindho", Program((decl,), body),
                TOLAK, mutasi="tembe dipindah ing await kapisan",
                bungkus=False)


@template("async-tembe")
def _(rng):
    decl = _async_decl("identitas", (("x", "utuh"),), "utuh",
                       (_ngalah(), mbalekake(var("x"))))
    utama = _async_decl("utama_async", (), "utuh", (
        iki("kasimpen", list_lit([call("identitas", lit(1)),
                                  call("identitas", lit(2))]),
            "dhaptar<tembe<utuh>>"),
        mbalekake(dawa_e(var("kasimpen")))))
    # emisi Rust dhaptar<tembe<>> butuh konversi saben unsur
    utama = _async_decl("utama_async", (), "utuh", (
        raw_s("iki kasimpen: dhaptar<tembe<utuh>> = "
              "[identitas(1), identitas(2)]",
              "let mut kasimpen: Vec<crate::Tembe<i64>> = "
              "vec![crate::tembe(identitas(1i64)), "
              "crate::tembe(identitas(2i64))];"),
        mbalekake(dawa_e(var("kasimpen")))))
    body = (nulis(call("lakokake_bebarengan", call("utama_async"),
                       rust="crate::blokir({0})")),)
    return gawe("async-tembe", "tembe-disimpen-dhaptar",
                Program((decl, utama), body), TERIMA, bungkus=False)


@template("async-tembe")
def _(rng):
    decl = _async_decl("f", (), "utuh", (_ngalah(), mbalekake(lit(1))))
    utama = _async_decl("utama_async", (), "utuh", (
        iki("g", call("wiwit_gaweyan", call("f"),
                      rust="crate::wiwit_gaweyan({0})")),
        cocogake(await_e(var("g"), konsumsi=True),
                 (("Kasil(n)", (mbalekake(var("n")),), None),
                  ("Kliru(e)", (mbalekake(lit(0)),), None)))))
    body = (nulis(call("lakokake_bebarengan", call("utama_async"),
                       rust="crate::blokir({0})")),)
    return gawe("async-tembe", "gaweyan-await", Program((decl, utama),
                                                        body),
                TERIMA, bungkus=False)


@template("async-tembe")
def _(rng):
    utama = _async_decl("utama_async", (), "utuh", (
        iki("x", lit(1)),
        iki("g", closure((), "utuh", var("x"),
                         tangkapan=(("x", False),))),
        _ngalah(), assign(var("x"), lit(2)),
        mbalekake(call("g"))))
    body = (nulis(call("lakokake_bebarengan", call("utama_async"),
                       rust="crate::blokir({0})")),)
    return gawe("async-tembe", "cekelan-snapshot-nyabrang-await",
                Program((utama,), body), TERIMA, bungkus=False)


@template("async-tembe")
def _(rng):
    decl = _async_decl("f", (), "utuh", (_ngalah(), mbalekake(lit(1))))
    body = (expr_stmt(call("kirim_umum", call("f"),
                           rust="crate::butuh_kirim({0})")),)
    kirim = fungsi("kirim_umum", (("x", "T"),), "utuh",
                      (mbalekake(lit(1)),), generik=("T: BisaKirim",))
    return gawe("async-tembe", "tembe-bisakirim",
                Program((decl, kirim), body), TOLAK, TERIMA, LEBIH_KETAT,
                "TEMBE-ORA-BISAKIRIM",
                "tembe Jowo ora BisaKirim sanajan future Rust Send",
                bungkus=False)


@template("async-tembe")
def _(rng):
    decl = fungsi("f", (("r", "&'a tulisan"),), "utuh",
                     (_ngalah(), mbalekake(dawa_e(var("r")))),
                     generik=("'a",), async_=True)
    body = (raw_s(
        'iki s = "a"\n'
        "iki g = wiwit_gaweyan(f(&s))\nnulis s",
        'let mut s = String::from("a"); '
        "let mut g = crate::wiwit_gaweyan(f(&s)); "
        "crate::waca(&s);"),)
    return gawe("async-tembe", "spawn-tembe-nyilih-ditolak",
                Program((decl,), body), TOLAK, bungkus=False)


@template("async-tembe")
def _(rng):
    decl = fungsi("f", (("r", "&'a tulisan"),), "utuh",
                     (_ngalah(), mbalekake(dawa_e(var("r")))),
                     generik=("'a",), async_=True)
    body = (raw_s(
        'iki s = "a"\n'
        "iki t: tembe<'_, utuh> = f(&s)\n"
        "nulis lakokake_bebarengan(t)",
        'let mut s = String::from("a"); '
        "let mut t: std::pin::Pin<Box<dyn "
        "std::future::Future<Output = i64> + '_>> = "
        "Box::pin(f(&s)); crate::waca(&crate::blokir(t));"),)
    return gawe("async-tembe", "tembe-jeneng-anotasi",
                Program((decl,), body), TERIMA, bungkus=False)


@template("async-tembe")
def _(rng):
    decl = _async_decl("f", (), "utuh", (_ngalah(), mbalekake(lit(1))))
    body = (raw_s(
        "iki t = f()\niki u = salinan(t)\n"
        "nulis lakokake_bebarengan(t)",
        "let mut t = crate::tembe(f()); let mut u = t.clone(); "
        "crate::waca(&crate::blokir(t));"),)
    return gawe("async-tembe", "tembe-salinan",
                Program((decl,), body), TERIMA, TOLAK, LEBIH_LONGGAR,
                "TEMBE-BISA-SALIN",
                "tembe Jowo BisaSalin; future Rust ora Clone",
                bungkus=False)


# ------------------------------------------------------- drop/urutan/pungkasan
@template("drop-pungkasan")
def _(rng):
    body = (iki("s", lit("a")),
            yen(lit(True), (iki("r", ref(var("s"))),
                            nulis(deref(var("r"))))),
            assign(var("s"), lit("b")), nulis(var("s")))
    return gawe("drop-pungkasan", "silihan-rampung-pungkasan-blok",
                Program(body=body), TERIMA, rng=rng)


@template("drop-pungkasan")
def _(rng):
    body = (iki("u", w_lit(rng)),
            iki("s", pindhah_field(var("u"), "s")),
            yen(lit(True), (nulis(var("s")),)),
            nulis(field_e(var("u"), "n")))
    return gawe("drop-pungkasan", "partial-move-rampung-blok",
                Program((W_DECL,), body), TERIMA, rng=rng)


@template("drop-pungkasan")
def _(rng):
    # watak bawaan Pungkasan; Rust impl Drop
    decls = (raw_d(
        "wangun W:\n    n: utuh\n"
        "nglakoni Pungkasan kanggo W:\n"
        "    fungsi pungkasan(&owah awake):\n"
        "        nulis awake.n",
        "#[derive(Clone)]\npub struct W { pub n: i64 }\n"
        "impl Drop for W {\n"
        "    fn drop(&mut self) { crate::waca(&self.n); }\n}"),)
    body = (iki("w", struct_lit("W", (("n", lit(1)),))),
            nulis(field_e(var("w"), "n")))
    return gawe("drop-pungkasan", "pungkasan-bawaan",
                Program(decls, body), TERIMA, rng=rng)


@template("drop-pungkasan")
def _(rng):
    # drop check: wangun isi silihan + Drop, indhuk diowahi sadurunge
    decls = (raw_d(
        "wangun Panyimpen<'a>:\n    r: &'a tulisan\n"
        "nglakoni<'a> Pungkasan kanggo Panyimpen<'a>:\n"
        "    fungsi pungkasan(&owah awake):\n"
        "        nulis *awake.r",
        "pub struct Panyimpen<'a> { pub r: &'a String }\n"
        "impl Drop for Panyimpen<'_> {\n"
        "    fn drop(&mut self) { crate::waca(self.r); }\n}"),)
    body = (iki("s", lit("a")),
            iki("p", struct_lit("Panyimpen", (("r", ref(var("s"))),))),
            assign(var("s"), lit("b")),
            nulis(deref(field_e(var("p"), "r"))))
    return gawe("drop-pungkasan", "drop-check-silihan",
                Program(decls, body), TOLAK, rng=rng)


@template("drop-pungkasan")
def _(rng):
    body = (iki("a", lit("a")), iki("b", lit("b")),
            iki("c", var("a")), nulis(var("b"), var("c")))
    return gawe("drop-pungkasan", "urutan-rampung-variabel",
                Program(body=body), TERIMA, rng=rng)


@template("drop-pungkasan")
def _(rng):
    body = (iki("f", closure((), "utuh", lit(1))),
            iki("g", var("f")), nulis(call("f"), call("g")))
    # cekelan dipindah menyang g; f ora oleh dienggo maneh
    return gawe("drop-pungkasan", "cekelan-dipindah-rampung",
                Program(body=body), TERIMA, TOLAK, LEBIH_LONGGAR,
                "CEKELAN-TETEPAN-NYALIN-RC",
                "tetepan cekelan nyalin Rc ing Jowo; "
                "Rust Rc dipindah", rng=rng)


@template("drop-pungkasan")
def _(rng):
    decl = _async_decl("f", (), "utuh", (_ngalah(), mbalekake(lit(1))))
    utama = _async_decl("utama_async", (), "utuh", (
        iki("t", call("f")), iki("u", var("t")),
        mbalekake(await_e(var("t"), konsumsi=True))))
    body = (nulis(call("lakokake_bebarengan", call("utama_async"),
                       rust="crate::blokir({0})")),)
    return gawe("drop-pungkasan", "tembe-dipindah-await-lawas",
                Program((decl, utama), body), TOLAK, bungkus=False)


@template("drop-pungkasan")
def _(rng):
    body = (iki("s", lit("a")), iki("t", salinan_e(var("s"))),
            iki("u", var("s")), nulis(var("t"), var("u")))
    return gawe("drop-pungkasan", "salinan-rampung-asli-dipindah",
                Program(body=body), TERIMA, rng=rng)


_BERKAS_ANA = raw_d(
    "wangun W:\n    n: utuh\n"
    "nglakoni Pungkasan kanggo W:\n"
    "    fungsi pungkasan(&owah awake):\n"
    "        nulis awake.n",
    "pub struct W { pub n: i64 }\n"
    "impl Drop for W { fn drop(&mut self) "
    "{ crate::waca(&self.n); } }")


@template("drop-pungkasan")
def _(rng):
    body = (raw_s(
        "iki w = W { n: 1 }\npungkasi(w)\nnulis w.n",
        "let mut w = W { n: 1i64 }; drop(w); "
        "crate::waca(&w.n);"),)
    return gawe("drop-pungkasan", "pungkasi-banjur-pakai",
                Program((_BERKAS_ANA,), body), TOLAK, rng=rng)


@template("drop-pungkasan")
def _(rng):
    decls = (_BERKAS_ANA, raw_d(
        "fungsi pungkasi_siji<T: Pungkasan>(x: T):\n"
        "    pungkasi(x)",
        "pub fn pungkasi_siji<T>(x: T) { drop(x); }"))
    body = (raw_s("pungkasi_siji(W { n: 1 })\nnulis \"rampung\"",
                  "pungkasi_siji(W { n: 1i64 }); "
                  "crate::waca(&1i64);"),)
    return gawe("drop-pungkasan", "wates-umum-pungkasan",
                Program(decls, body), TERIMA, rng=rng)


@template("drop-pungkasan")
def _(rng):
    body = (raw_s(
        "iki w = W { n: 1 }\niki v = salinan(w)\nnulis v.n",
        "let mut w = W { n: 1i64 }; let mut v = w.clone(); "
        "crate::waca(&v.n);"),)
    return gawe("drop-pungkasan", "salinan-ana-ditolak",
                Program((_BERKAS_ANA,), body), TOLAK, rng=rng)


# ---------------------------------------------------------- variansi/outlives
@template("variansi-outlives")
def _(rng):
    decl = fungsi("k", (("r", "&owah utuh"),), "utuh",
                     (mbalekake(deref(var("r"))),))
    body = (iki("x", lit(1)), iki("m", ref(var("x"), mut=True)),
            nulis(call("k", (var("m"), "reborrow-owah"))),
            assign(deref(var("m")), lit(2)), nulis(var("x")))
    return gawe("variansi-outlives", "reborrow-owah-cendhak",
                Program((decl,), body), TERIMA, rng=rng)


@template("variansi-outlives")
def _(rng):
    body = (iki("s", lit("a")), iki("r", ref(var("s"))),
            nulis(call("waca_silihan", var("r"))),
            assign(var("s"), lit("b")), nulis(var("s")))
    return gawe("variansi-outlives", "biasa-kovarian-isian",
                Program((fn_waca_silihan(),), body), TERIMA, rng=rng)


@template("variansi-outlives")
def _(rng):
    # &mut invariance: &mut &'a String ora oleh dadi &mut &'static
    decls = (raw_d(
        "fungsi k<'a>(r: &owah &'a tulisan) -> utuh:\n"
        "    mbalekake 1",
        "pub fn k<'a>(r: &mut &'a String) -> i64 { 1 }"),)
    body = (iki("s", lit("a")), iki("r", ref(var("s"))),
            nulis(call("k", (var("r"), "pinjam-owah"))),
            nulis(deref(var("r"))))
    return gawe("variansi-outlives", "sarang-owah-jeneng",
                Program(decls, body), TERIMA, bungkus=False)


@template("variansi-outlives")
def _(rng):
    decl = fungsi("k", (("x", "T"),), "utuh", (mbalekake(lit(1)),),
                     generik=("'a", "T: BisaSalin"))
    body = (nulis(call("k", lit("a"))),)
    return gawe("variansi-outlives", "umum-outlives-umur",
                Program((decl,), body), TOLAK, TERIMA, LEBIH_KETAT,
                "LIFETIME-ORA-DIENGGO-DITOLAK",
                "'a ora dienggo ing tandha tangan ditolak Hansip",
                bungkus=False)


@template("variansi-outlives")
def _(rng):
    trait = watak("A", (fungsi("a", (("awake", "awake"),), "utuh",
                                  ()),))
    e = wangun("E", (("n", "utuh"),))
    impl = nglakoni("E", (fungsi(
        "a", (("awake", "awake"),), "utuh",
        (mbalekake(field_e(var("awake"), "n")),)),), watak_="A")
    body = (raw_s("iki o: dinamis<'selawase, A> = "
                  "dinamis<'selawase, A>(E { n: 1 })",
                  "let mut o: std::rc::Rc<std::cell::RefCell<dyn A + 'static>> = "
                  "std::rc::Rc::new(std::cell::RefCell::new(E { n: 1 }));"),
            nulis(method(var("o"), "a", rust="{0}.borrow().a()")))
    return gawe("variansi-outlives", "dinamis-umur",
                Program((trait, e, impl), body), TERIMA, rng=rng)


@template("variansi-outlives")
def _(rng):
    decl = fungsi("pilih", (("a", "&'a tulisan"),
                               ("b", "&'b tulisan")), "&'a tulisan",
                     (mbalekake(var("a")),),
                     generik=("'a: 'b", "'b"))
    body = (iki("s", lit("a")), iki("t", lit("b")),
            iki("r", call("pilih", (var("s"), "pinjam"),
                          (var("t"), "pinjam"))),
            assign(var("t"), lit("c")), nulis(deref(var("r"))))
    return gawe("variansi-outlives", "outlives-loro-jeneng",
                Program((decl,), body), TERIMA, bungkus=False)


@template("variansi-outlives")
def _(rng):
    # elision cara: balen silihan saka awake
    impl = nglakoni("W", (fungsi(
        "jupuk_s", (("awake", "&awake"),), "&tulisan",
        (mbalekake(ref(field_e(var("awake"), "s"))),)),))
    body = (iki("u", w_lit(rng)),
            iki("r", method(var("u"), "jupuk_s")),
            nulis(deref(var("r"))),
            assign(field_e(var("u"), "n"), lit(9)),
            nulis(field_e(var("u"), "n")))
    return gawe("variansi-outlives", "elision-cara-awake",
                Program((W_DECL, impl), body), TERIMA, rng=rng)


@template("variansi-outlives")
def _(rng):
    # invarian &mut: nulis silihan cendhak menyang papan umur dawa
    decls = (raw_d(
        "fungsi tetepake<'a>(r: &owah &'a tulisan, s: &'a tulisan):\n"
        "    *r = s",
        "pub fn tetepake<'a>(r: &mut &'a String, s: &'a String) "
        "{ *r = s; }"),)
    body = (iki("dawa", lit("dawa")), iki("r", ref(var("dawa"))),
            yen(lit(True),
                (iki("cendhak", lit("cendhak")),
                 expr_stmt(call("tetepake", (var("r"), "pinjam-owah"),
                                (var("cendhak"), "pinjam"))))),
            nulis(deref(var("r"))))
    # &owah invarian isi: nulis silihan cendhak menyang papan
    # umur dawa kudu ditolak loro-lorone
    return gawe("variansi-outlives", "invarian-nulis-cendhak",
                Program(decls, body), TOLAK, bungkus=False)


# ----------------------------------------------------- BisaKirim/BisaBareng
def _ulir_stmt(cekelan_expr):
    return iki("u", call("wiwit_ulir", cekelan_expr,
                         rust="std::thread::spawn({0})"))


@template("bisakirim-bisabareng")
def _(rng):
    body = (iki("s", lit("a")),
            _ulir_stmt(closure((), "utuh", dawa_e(var("s")),
                               tangkapan=(("s", False),), mode="fnmut")),
            nulis(lit(1)))
    return gawe("bisakirim-bisabareng", "ulir-tangkapan-tulisan",
                Program(body=body), TERIMA,
                mutasi="snapshot String Send+'static", rng=rng)


@template("bisakirim-bisabareng")
def _(rng):
    body = (iki("s", lit("a")), iki("r", ref(var("s"))),
            _ulir_stmt(closure((), "utuh", dawa_e(var("r")),
                               tangkapan=(("r", False, True),), mode="fnmut")),
            nulis(lit(1)))
    return gawe("bisakirim-bisabareng", "ulir-tangkapan-silihan",
                Program(body=body), TOLAK, rng=rng)


@template("bisakirim-bisabareng")
def _(rng):
    body = (iki("f", closure((), "utuh", lit(1))),
            iki("u", call("wiwit_ulir", var("f"),
                          rust="std::thread::spawn({0})")),
            nulis(lit(1)))
    return gawe("bisakirim-bisabareng", "ulir-variabel-cekelan-rc",
                Program(body=body), TOLAK,
                mutasi="cekelan Rc ora Send ing loro-lorone", rng=rng)


@template("bisakirim-bisabareng")
def _(rng):
    body = (iki("b", call("gawe_bareng", lit(1),
                          rust="std::sync::Arc::new(std::sync::Mutex::new({0}))")),
            iki("u", call("wiwit_ulir_karo", salinan_e(var("b")),
                          closure((("x", "bareng<utuh>"),), "utuh",
                                  call("waca_bareng", var("x"),
                                       rust="crate::waca_bareng(&{0})"),
                                  mode="fnmut"),
                          rust="{{ let arg = {0}; std::thread::spawn(move || ({1})(arg)) }}")),
            nulis(call("waca_bareng", var("b"),
                       rust="crate::waca_bareng(&{0})")))
    return gawe("bisakirim-bisabareng", "ulir-bareng",
                Program(body=body), TERIMA, rng=rng)


@template("bisakirim-bisabareng")
def _(rng):
    body = (iki("a", call("gawe_atom", lit(1),
                          rust="std::sync::Arc::new(std::sync::atomic::AtomicI64::new({0}))")),
            iki("u", call("wiwit_ulir_karo", salinan_e(var("a")),
                          closure((("x", "atom_utuh"),), "utuh",
                                  call("waca_atom", var("x"),
                                       rust="crate::waca_atom(&{0})"),
                                  mode="fnmut"),
                          rust="{{ let arg = {0}; std::thread::spawn(move || ({1})(arg)) }}")),
            nulis(call("waca_atom", var("a"),
                       rust="crate::waca_atom(&{0})")))
    return gawe("bisakirim-bisabareng", "ulir-atom",
                Program(body=body), TERIMA, rng=rng)


@template("bisakirim-bisabareng")
def _(rng):
    decl = fungsi("k", (("x", "T"),), "utuh", (mbalekake(lit(1)),),
                     generik=("T: BisaKirim",))
    body = (iki("s", lit("a")),
            nulis(call("k", (var("s"), "pinjam"))))
    # emisi Rust: butuh_kirim(&s); &String iku Send amarga String Sync
    body = (iki("s", lit("a")),
            raw_s("nulis k(&s)", "crate::waca(&crate::butuh_kirim(&s));"))
    return gawe("bisakirim-bisabareng", "umum-bisakirim-silihan",
                Program((decl,), body), TOLAK, TERIMA, LEBIH_KETAT,
                "SILIHAN-UMUM-DITOLAK",
                "T ora oleh silihan ing Jowo; &String Send ing Rust",
                bungkus=False)


@template("bisakirim-bisabareng")
def _(rng):
    decl = fungsi("k", (("x", "&T"),), "utuh", (mbalekake(lit(1)),),
                     generik=("T: BisaBareng",))
    body = (iki("x", lit(1)),
            raw_s("nulis k(&x)", "crate::waca(&crate::butuh_bareng(&x));"))
    return gawe("bisakirim-bisabareng", "bisabareng-dhasar",
                Program((decl,), body), TERIMA, bungkus=False)


@template("bisakirim-bisabareng")
def _(rng):
    body = (iki("b", call("gawe_bareng", lit(1),
                          rust="std::sync::Arc::new(std::sync::Mutex::new({0}))")),
            raw_s("fungsi k<T: BisaBareng>(x: &T) -> utuh:\n"
                  "    mbalekake 1\nnulis k(&b)",
                  "crate::butuh_bareng(&b);"))
    return gawe("bisakirim-bisabareng", "bareng-bisabareng",
                Program(body=body), TERIMA, bungkus=False)


@template("bisakirim-bisabareng")
def _(rng):
    body = (iki("s", lit("a")),
            iki("u", call("wiwit_ulir_karo", (var("s"), "pinjam"),
                          closure((("x", "&tulisan"),), "utuh",
                                  dawa_e(var("x")), mode="fnmut"),
                          rust="{{ let arg = {0}; std::thread::spawn(move || ({1})(arg)) }}")),
            nulis(var("s")))
    return gawe("bisakirim-bisabareng", "ulir-isian-silihan",
                Program(body=body), TOLAK, rng=rng)


@template("bisakirim-bisabareng")
def _(rng):
    body = (iki("u", _ulir_stmt(closure((), "utuh", lit(1),
                                        mode="fnmut")).a[1]),
            iki("u2", salinan_e(var("u"))),
            cocogake(call("gabung_ulir", var("u"),
                          rust="{0}.join()"),
                     (("Kasil(n)", (nulis(var("n")),), None),
                      ("Kliru(e)", (nulis(var("e")),), None))),
            cocogake(call("gabung_ulir", var("u2"),
                          rust="{0}.join()"),
                     (("Kasil(n)", (nulis(var("n")),), None),
                      ("Kliru(e)", (nulis(var("e")),), None))))
    # cocogake gabung: pola Kasil/Kliru -> Ok/Err; Err muatan Box<dyn Any>
    return gawe("bisakirim-bisabareng", "gabung-ulir-pindho",
                Program(body=body), TERIMA, TOLAK, LEBIH_LONGGAR,
                "ULIR-GABUNG-RUNTIME",
                "gabung kapindho Kliru runtime ing Jowo; "
                "JoinHandle::join ngonsumsi ing Rust", rng=rng)


@template("bisakirim-bisabareng")
def _(rng):
    body = (raw_s(
        "iki x = 41\n"
        "iki asil = lakokake_ulir_lingkup("
        "fungsi nyekel(&x) () -> utuh: *x + 1)\n"
        "cocogake asil:\n"
        "    Kasil(n): nulis n\n"
        "    Kliru(p): nulis p",
        "let mut x = 41i64; "
        "let mut asil = std::thread::scope(|sc| "
        "sc.spawn(|| x + 1).join()); "
        "match asil { Ok(n) => { crate::waca(&n); } "
        "Err(_) => { crate::waca(&0i64); } }"),)
    return gawe("bisakirim-bisabareng", "lingkup-silihan",
                Program(body=body), TERIMA,
                mutasi="ulir lingkup sinkron nyekel &x", rng=rng)


@template("bisakirim-bisabareng")
def _(rng):
    body = (raw_s(
        'iki jeneng = "Jowo"\n'
        "iki u = wiwit_ulir(fungsi nyekel(pindhah jeneng) "
        "() -> tulisan: jeneng)\n"
        "cocogake gabung_ulir(u):\n"
        "    Kasil(s): nulis s\n"
        "    Kliru(p): nulis p",
        'let mut jeneng = String::from("Jowo"); '
        "let mut u = std::thread::spawn(move || jeneng); "
        "match u.join() { Ok(s) => { crate::waca(&s); } "
        "Err(_) => { crate::waca(&0i64); } }"),)
    return gawe("bisakirim-bisabareng", "wiwit-ulir-pindhah",
                Program(body=body), TERIMA, rng=rng)


@template("bisakirim-bisabareng")
def _(rng):
    decl = fungsi("k", (("x", "T"),), "utuh", (mbalekake(lit(1)),),
                     generik=("T: BisaBareng",))
    body = (raw_s(
        "iki f = fungsi (x: utuh) -> utuh: x\nnulis k(f)",
        "let mut f = |x: i64| x; crate::butuh_bareng(&f); "
        "crate::waca(&1i64);"),)
    return gawe("bisakirim-bisabareng", "bisabareng-cekelan-ditolak",
                Program((decl,), body), TOLAK, TERIMA, LEBIH_KETAT,
                "CEKELAN-ORA-BISABARENG",
                "cekelan Jowo ora BisaBareng; closure Rust Sync",
                bungkus=False)


# ---------------------------------------------------------- mutasi interior
@template("mutasi-interior")
def _(rng):
    body = (iki("b", call("gawe_bareng", lit(1),
                          rust="std::sync::Arc::new(std::sync::Mutex::new({0}))")),
            expr_stmt(call("owahi_bareng", var("b"),
                           closure((("x", "utuh"),), "utuh",
                                   binop("+", var("x"), lit(1)),
                                   mode="fnmut"),
                           rust="crate::owahi_bareng(&{0}, {1})")),
            nulis(call("waca_bareng", var("b"),
                       rust="crate::waca_bareng(&{0})")))
    return gawe("mutasi-interior", "bareng-owahi-waca",
                Program(body=body), TERIMA, rng=rng)


@template("mutasi-interior")
def _(rng):
    body = (iki("b", call("gawe_bareng", lit(1),
                          rust="std::sync::Arc::new(std::sync::Mutex::new({0}))")),
            iki("r", ref(var("b"))),
            expr_stmt(call("owahi_bareng", var("b"),
                           closure((("x", "utuh"),), "utuh",
                                   binop("+", var("x"), lit(1)),
                                   mode="fnmut"),
                           rust="crate::owahi_bareng(&{0}, {1})")),
            nulis(call("waca_bareng", deref(var("r")),
                       rust="crate::waca_bareng(&{0})")))
    return gawe("mutasi-interior", "bareng-sakwise-silihan-urip",
                Program(body=body), TERIMA,
                mutasi="mutasi interior liwat &bareng", rng=rng)


@template("mutasi-interior")
def _(rng):
    body = (iki("b", call("gawe_bareng", lit(1),
                          rust="std::sync::Arc::new(std::sync::Mutex::new({0}))")),
            iki("m", ref(var("b"), mut=True)),
            nulis(call("waca_bareng", var("b"),
                       rust="crate::waca_bareng(&{0})")),
            nulis(deref(var("m"))))
    return gawe("mutasi-interior", "bareng-sakwise-owah-urip",
                Program(body=body), TOLAK, rng=rng)


@template("mutasi-interior")
def _(rng):
    body = (iki("a", call("gawe_atom", lit(10),
                          rust="std::sync::Arc::new(std::sync::atomic::AtomicI64::new({0}))")),
            nulis(call("tambah_atom", var("a"), lit(5),
                       rust="crate::tambah_atom(&{0}, {1})"),
                  call("waca_atom", var("a"),
                       rust="crate::waca_atom(&{0})")))
    return gawe("mutasi-interior", "atom-tambah-waca",
                Program(body=body), TERIMA, rng=rng)


@template("mutasi-interior")
def _(rng):
    body = (iki("k", call("gawe_kothak", lit(1),
                          rust="std::cell::Cell::new({0})")),
            expr_stmt(call("pasang_kothak", var("k"), lit(2),
                           rust="{0}.set({1})")),
            nulis(call("waca_kothak", var("k"), rust="{0}.get()")),
            nulis(call("ganti_kothak", var("k"), lit(5),
                       rust="{0}.replace({1})")),
            nulis(call("jupuk_kothak", var("k"), rust="{0}.take()")))
    return gawe("mutasi-interior", "kothak-cell",
                Program(body=body), TERIMA, rng=rng)


@template("mutasi-interior")
def _(rng):
    body = (iki("k", call("gawe_kothak", lit("a"),
                          rust="std::cell::Cell::new({0})")),
            nulis(call("waca_kothak", var("k"), rust="{0}.get()")))
    return gawe("mutasi-interior", "kothak-tulisan-ditolak",
                Program(body=body), TOLAK,
                mutasi="kothak mung skalar; Cell<String>::get butuh Copy",
                rng=rng)


@template("mutasi-interior")
def _(rng):
    body = (raw_s(
        "iki o = gawe_owah_njero(1)\n"
        "nulis karo_waca_owah_njero(o, "
        "fungsi (r: &utuh) -> utuh: *r)\n"
        "nulis karo_owah_njero(o, fungsi (r: &owah utuh) -> utuh:\n"
        "    *r = *r + 1\n"
        "    mbalekake *r\n"
        ")",
        "let mut o = std::cell::RefCell::new(1i64); "
        "crate::waca(&*o.borrow()); "
        "{ let mut r = o.borrow_mut(); *r += 1; "
        "crate::waca(&*r); }"),)
    return gawe("mutasi-interior", "owah-njero-karo",
                Program(body=body), TERIMA, rng=rng)


@template("mutasi-interior")
def _(rng):
    body = (raw_s(
        "iki o = gawe_owah_njero(1)\n"
        "nulis karo_owah_njero(o, fungsi nyekel(&o) "
        "(r: &owah utuh) -> utuh:\n"
        "    mbalekake karo_owah_njero(o, "
        "fungsi (s: &owah utuh) -> utuh: *s)\n"
        ")",
        "let mut o = std::cell::RefCell::new(1i64); "
        "{ let mut a = o.borrow_mut(); "
        "let mut b = o.borrow_mut(); "
        "crate::waca(&*a); crate::waca(&*b); }"),)
    return gawe("mutasi-interior", "owah-njero-reentry-runtime",
                Program(body=body), TERIMA,
                mutasi="reentry ditolak runtime (trap/panik), "
                       "dudu Hansip/rustc", rng=rng)


@template("mutasi-interior")
def _(rng):
    body = (raw_s(
        "iki kunci = gawe_kunci_waca(5)\n"
        "nulis karo_waca_kunci(kunci, "
        "fungsi (x: &utuh) -> utuh: *x)\n"
        "nulis karo_owah_kunci(kunci, "
        "fungsi (x: &owah utuh) -> utuh:\n"
        "    *x = *x + 1\n"
        "    mbalekake *x\n"
        ")",
        "let mut kunci = std::sync::RwLock::new(5i64); "
        "crate::waca(&*kunci.read().unwrap()); "
        "{ let mut x = kunci.write().unwrap(); *x += 1; "
        "crate::waca(&*x); }"),)
    return gawe("mutasi-interior", "kunci-waca-karo",
                Program(body=body), TERIMA, rng=rng)


@template("mutasi-interior")
def _(rng):
    body = (raw_s(
        "iki tandha = gawe_tandha_atom(salah)\n"
        "nulis waca_tandha_atom(tandha)\n"
        "pasang_tandha_atom(tandha, bener)\n"
        "nulis ganti_tandha_atom(tandha, salah)\n"
        "cocogake ganti_yen_tandha_atom(tandha, salah, bener):\n"
        "    Kasil(v): nulis v\n"
        "    Kliru(v): nulis v",
        "let mut tandha = std::sync::atomic::AtomicBool::new(false); "
        "crate::waca(&tandha.load(std::sync::atomic::Ordering::SeqCst)); "
        "tandha.store(true, std::sync::atomic::Ordering::SeqCst); "
        "crate::waca(&tandha.swap(false, "
        "std::sync::atomic::Ordering::SeqCst)); "
        "match tandha.compare_exchange(false, true, "
        "std::sync::atomic::Ordering::SeqCst, "
        "std::sync::atomic::Ordering::SeqCst) "
        "{ Ok(v) => { crate::waca(&v); } "
        "Err(v) => { crate::waca(&v); } }"),)
    return gawe("mutasi-interior", "tandha-atom-cas",
                Program(body=body), TERIMA, rng=rng)


@template("mutasi-interior")
def _(rng):
    body = (raw_s(
        "iki atom = gawe_atom(10)\n"
        "cocogake ganti_yen_atom(atom, 10, 20):\n"
        "    Kasil(n): nulis n\n"
        "    Kliru(n): nulis n",
        "let mut atom = std::sync::Arc::new("
        "std::sync::atomic::AtomicI64::new(10i64)); "
        "match atom.compare_exchange(10i64, 20i64, "
        "std::sync::atomic::Ordering::SeqCst, "
        "std::sync::atomic::Ordering::SeqCst) "
        "{ Ok(n) => { crate::waca(&n); } "
        "Err(n) => { crate::waca(&n); } }"),)
    return gawe("mutasi-interior", "cas-atom-asil",
                Program(body=body), TERIMA, rng=rng)


@template("mutasi-interior")
def _(rng):
    body = (iki("b", call("gawe_bareng", lit("a"),
                          rust="std::sync::Arc::new(std::sync::Mutex::new({0}))")),
            iki("c", salinan_e(var("b"))),
            expr_stmt(call("owahi_bareng", var("c"),
                           closure((("x", "tulisan"),), "tulisan",
                                   tambah_tulisan(var("x"), lit("b")),
                                   mode="fnmut"),
                           rust="crate::owahi_bareng(&{0}, {1})")),
            nulis(call("waca_bareng", var("b"),
                       rust="crate::waca_bareng(&{0})")))
    return gawe("mutasi-interior", "bareng-salinan-bareng-isi",
                Program(body=body), TERIMA, rng=rng)


# ------------------------------------------------------------- FFI/callback
NJERO_STRLEN = raw_d(
    'njero "libc.so.6":\n'
    '    fungsi strlen_c(s: &tulisan) -> utuh simbol "strlen"',
    'extern "C" { fn strlen_c(s: *const std::ffi::c_char) -> usize; }')


@template("ffi-callback")
def _(rng):
    decls = (raw_d(
        'njero "libc.so.6":\n'
        '    fungsi abs_c(n: utuh32) -> utuh32 simbol "abs"',
        'extern "C" { fn abs_c(n: i32) -> i32; }'),)
    body = (raw_s("nulis abs_c(0 - 42)",
                  "crate::waca(&abs_c(-42i32));"),)
    return gawe("ffi-callback", "njero-tanpa-unsafe",
                Program(decls, body), TERIMA, TOLAK, LEBIH_LONGGAR,
                "FFI-TANPA-UNSAFE",
                "FFI akar dipercaya Jowo; Rust butuh unsafe", rng=rng)


@template("ffi-callback")
def _(rng):
    body = (iki("s", lit("halo")), iki("m", ref(var("s"), mut=True)),
            raw_s("nulis strlen_c(s), *m",
                  "crate::waca(&unsafe { strlen_c(s.as_ptr() "
                  "as *const std::ffi::c_char) }); "
                  "crate::waca(&*m);"))
    return gawe("ffi-callback", "njero-silihan-konflik",
                Program((NJERO_STRLEN,), body), TOLAK,
                mutasi="unsafe mung ngisolasi konflik silihan", rng=rng)


@template("ffi-callback")
def _(rng):
    body = (iki("s", lit("halo")),
            raw_s("nulis strlen_c(s), s",
                  "crate::waca(&unsafe { strlen_c(s.as_ptr() "
                  "as *const std::ffi::c_char) }); crate::waca(&s);"))
    return gawe("ffi-callback", "njero-silihan-autoref",
                Program((NJERO_STRLEN,), body), TERIMA, rng=rng)


@template("ffi-callback")
def _(rng):
    decls = (raw_d(
        'njero "libc.so.6":\n'
        '    fungsi strtol_c(s: &tulisan, p: &owah penunjuk, '
        'd: utuh32) -> utuh simbol "strtol"',
        'extern "C" { fn strtol_c(s: *const std::ffi::c_char, '
        'p: *mut *mut std::ffi::c_void, d: i32) -> i64; }'),)
    body = (iki("p", call("penunjuk_kosong",
                          rust="std::ptr::null_mut()"), "penunjuk"),
            raw_s('nulis strtol_c("12345", p, 10), penunjuk_ana(p)',
                  'crate::waca(&unsafe { strtol_c('
                  'b"12345\\0".as_ptr() as *const std::ffi::c_char, '
                  '&mut p, 10i32) }); crate::waca(&!p.is_null());'))
    return gawe("ffi-callback", "njero-owah-penunjuk",
                Program(decls, body), TERIMA, rng=rng)


@template("ffi-callback")
def _(rng):
    decl = fungsi("cb", (("w", "penunjuk"), ("k", "penunjuk")),
                     "utuh32",
                     (mbalekake(call("dadi_utuh32", lit(7),
                                     rust="{0} as i32")),))
    body = (raw_s("bebaya:\n"
                  "    iki pasangan = ffi_daftar_bali(cb)\n"
                  "    nulis penunjuk_ana(pasangan.0)",
                  "let pasangan = crate::daftar_bali(cb); "
                  "crate::waca(&!pasangan.0.is_null());"),)
    # cb Jowo (penunjuk,penunjuk)->utuh32; Rust extern fn item
    decl = raw_d(
        "fungsi cb(w: penunjuk, k: penunjuk) -> utuh32:\n"
        "    mbalekake dadi_utuh32(7)",
        'extern "C" fn cb(_w: *mut std::ffi::c_void, '
        '_k: *mut std::ffi::c_void) -> i32 { 7 }')
    return gawe("ffi-callback", "callback-fungsi-akar",
                Program((decl,), body), TERIMA, rng=rng)


@template("ffi-callback")
def _(rng):
    body = (iki("x", lit(1)),
            iki("f", closure((("w", "penunjuk"), ("k", "penunjuk")),
                             "utuh32",
                             call("dadi_utuh32", var("x"),
                                  rust="{0} as i32"),
                             tangkapan=(("x", False),), mode="fnmut")),
            raw_s("bebaya:\n"
                  "    iki pasangan = ffi_daftar_bali(f)\n"
                  "    nulis 1",
                  "let pasangan = crate::daftar_bali(f); "
                  "crate::waca(&1i64);"))
    return gawe("ffi-callback", "callback-cekelan-tangkapan",
                Program(body=body), TERIMA, TOLAK, LEBIH_LONGGAR,
                "CALLBACK-CEKELAN-DIAKAR",
                "cekelan callback diakar runtime Jowo; "
                "fn pointer Rust ora bisa nangkep", rng=rng)


@template("ffi-callback")
def _(rng):
    body = (iki("f", closure((("x", "utuh"),), "utuh", var("x"),
                             mode="fnmut")),
            iki("p", call("ffi_daftar_bali", var("f"),
                          rust="crate::daftar_bali({0})")),
            nulis(lit(1)))
    return gawe("ffi-callback", "callback-jinising-kliru",
                Program(body=body), TOLAK, rng=rng)


@template("ffi-callback")
def _(rng):
    decl = raw_d(
        "fungsi cb(w: penunjuk, k: penunjuk) -> utuh32:\n"
        "    mbalekake dadi_utuh32(7)",
        'extern "C" fn cb(_w: *mut std::ffi::c_void, '
        '_k: *mut std::ffi::c_void) -> i32 { 7 }')
    body = (raw_s("bebaya:\n"
                  "    iki pasangan = ffi_daftar_bali(cb)\n"
                  "    nulis ffi_bali_aktif(pasangan.1), "
                  "ffi_batal_bali(pasangan.1), "
                  "ffi_batal_bali(pasangan.1)",
                  "let pasangan = crate::daftar_bali(cb); "
                  "crate::waca(&crate::bali_aktif(pasangan.1));"),)
    return gawe("ffi-callback", "callback-batal-pindho-runtime",
                Program((decl,), body), TERIMA, rng=rng)


# --------------------------------------------------------------------- modul
ALAT_DHASAR = (
    "fungsi pilih(r: &tulisan) -> &tulisan:\n"
    "    mbalekake r\n"
    "fungsi tikel(n: utuh) -> utuh:\n"
    "    iki x = n\n"
    "    iki m = &owah x\n"
    "    *m = *m * 2\n"
    "    mbalekake x\n")
ALAT_RUST = (
    "pub mod alat {\n"
    "    pub fn pilih<'a>(r: &'a String) -> &'a String { r }\n"
    "    pub fn tikel(n: i64) -> i64 { let mut x = n; "
    "let m = &mut x; *m = *m * 2; x }\n"
    "}\n")


@template("modul")
def _(rng):
    decls = (raw_d("", ALAT_RUST),)
    body = (raw_s('nganggo "alat.jowo" dadi alat', ""),
            iki("s", lit("Arin")),
            iki("r", call("alat.pilih", (var("s"), "pinjam"))),
            nulis(deref(var("r"))), assign(var("s"), lit("Dien")),
            nulis(var("s"), call("alat.tikel", lit(21))))
    return gawe("modul", "balen-silihan-modul",
                Program(decls, body, {"alat.jowo": ALAT_DHASAR}),
                TERIMA, bungkus=False)


@template("modul")
def _(rng):
    decls = (raw_d("", ALAT_RUST),)
    body = (raw_s('nganggo "alat.jowo" dadi alat', ""),
            iki("s", lit("a")),
            iki("r", call("alat.pilih", (var("s"), "pinjam"))),
            assign(var("s"), lit("b")), nulis(deref(var("r"))))
    return gawe("modul", "owahi-sakwise-balen-modul",
                Program(decls, body, {"alat.jowo": ALAT_DHASAR}),
                TOLAK, bungkus=False)


@template("modul")
def _(rng):
    alat = ("wangun W:\n    s: tulisan\n    n: utuh\n    m: utuh\n")
    decls = (raw_d("", "pub mod alat {\n"
                    "    #[derive(Clone)]\n"
                    "    pub struct W { pub s: String, pub n: i64, "
                    "pub m: i64 }\n}\n"),)
    body = (raw_s('nganggo "alat.jowo" dadi alat', ""),
            iki("u", struct_lit("alat.W", (("s", lit("a")),
                                           ("n", lit(1)),
                                           ("m", lit(2))))),
            iki("a", ref(field_e(var("u"), "n"), mut=True)),
            iki("b", ref(field_e(var("u"), "m"), mut=True)),
            assign(deref(var("a")), lit(3)),
            assign(deref(var("b")), lit(4)),
            nulis(field_e(var("u"), "n"), field_e(var("u"), "m")))
    return gawe("modul", "perangan-kapisah-modul",
                Program(decls, body, {"alat.jowo": alat}), TERIMA,
                bungkus=False)


@template("modul")
def _(rng):
    alat = ("fungsi ambil(s: tulisan) -> utuh:\n"
            "    mbalekake dawa(s)\n")
    decls = (raw_d("", "pub mod alat {\n"
                    "    pub fn ambil(s: String) -> i64 { "
                    "s.len() as i64 }\n}\n"),)
    body = (raw_s('nganggo "alat.jowo" dadi alat', ""),
            iki("s", lit("a")), nulis(call("alat.ambil", var("s"))),
            nulis(var("s")))
    return gawe("modul", "pindah-menyang-modul",
                Program(decls, body, {"alat.jowo": alat}), TOLAK,
                bungkus=False)


@template("modul")
def _(rng):
    alat = ("bebarengan fungsi turu_banjur(suwene: utuh, "
            "nilai: utuh) -> utuh:\n"
            "    ngenteni turu_milidhetik(suwene)\n"
            "    mbalekake nilai\n")
    decls = (raw_d("", "pub mod alat {\n"
                    "    pub async fn turu_banjur(_s: i64, nilai: i64)"
                    " -> i64 { crate::turu().await; nilai }\n}\n"),)
    utama = _async_decl("utama_async", (), "utuh", (
        mbalekake(await_e(call("alat.turu_banjur", lit(1), lit(5)),
                          konsumsi=True)),))
    body = (raw_s('nganggo "alat.jowo" dadi alat', ""),
            nulis(call("lakokake_bebarengan", call("utama_async"),
                       rust="crate::blokir({0})")))
    return gawe("modul", "async-modul",
                Program(decls + (utama,), body, {"alat.jowo": alat}),
                TERIMA, bungkus=False)


@template("modul")
def _(rng):
    alat = ("fungsi pilih<'a>(r: &'a tulisan) -> &'a tulisan:\n"
            "    mbalekake r\n")
    decls = (raw_d("", ALAT_RUST),)
    body = (raw_s('nganggo "alat.jowo" dadi alat', ""),
            iki("s", lit("a")),
            nulis(deref(call("alat.pilih", (var("s"), "pinjam")))))
    return gawe("modul", "lifetime-modul",
                Program(decls, body, {"alat.jowo": alat}), TERIMA,
                bungkus=False)


@template("modul")
def _(rng):
    alat = ("watak Owahi<T>:\n"
            "    fungsi owahi(awake, x: T) -> T\n"
            "wangun Wadhah<T>:\n"
            "    isi: T\n"
            "nglakoni<T> Wadhah<T>:\n"
            "    fungsi jupuk(awake) -> T:\n"
            "        mbalekake awake.isi\n")
    decls = (raw_d("", "pub mod alat {\n"
                    "    pub trait Owahi<T> { fn owahi(&self, x: T)"
                    " -> T; }\n"
                    "    #[derive(Clone)]\n"
                    "    pub struct Wadhah<T> { pub isi: T }\n"
                    "    impl<T: Clone> Wadhah<T> {\n"
                    "        pub fn jupuk(&self) -> T { "
                    "self.isi.clone() }\n    }\n}\n"),)
    body = (raw_s('nganggo "alat.jowo" dadi alat', ""),
            iki("w", struct_lit("alat.Wadhah",
                                (("isi", list_lit([lit(1), lit(2)])),))),
            nulis(method(var("w"), "jupuk")),
            nulis(field_e(var("w"), "isi", salin=True)))
    return gawe("modul", "umum-watak-modul",
                Program(decls, body, {"alat.jowo": alat}), TERIMA,
                bungkus=False)


# ------------------------------------------------------------- generator
KATEGORI = []
for _kat, _fn in TEMPLATE:
    if _kat not in KATEGORI:
        KATEGORI.append(_kat)


def _variasi_tandha(kasus, nomer):
    """Variasi permukaan pungkasan kanggo template tetep: variabel
    tandha bebas ing pungkasan awak. Ora ngowahi label (jinising
    salin, ora ana silihan/pindah sing ndemek), mung njaga korpus
    gedhe ora entek amarga dedup. Variasi struktural tetep saka
    template dhewe (jinising, bungkus, literal, urutan)."""
    jeneng = f"tandha{nomer}"
    prog = Program(kasus.program.decls,
                   kasus.program.body + (iki(jeneng, lit(nomer)),
                                         nulis(var(jeneng))),
                   kasus.program.berkas)
    anyar = Kasus(kasus.kategori, kasus.jeneng, prog,
                  kasus.label_jowo, kasus.label_rust, kasus.kelas,
                  kasus.alasan, kasus.mutasi).rampungake()
    return anyar


def gawe_korpus(cacah, wiji):
    """Kuota saben kategori, siklus template, wiji per kasus, dedup
    hash AST (hash emisi pasangan + berkas modul)."""
    per_kat = {k: [f for kk, f in TEMPLATE if kk == k] for k in KATEGORI}
    kasus, katon = [], set()
    dhasar, sisa = divmod(cacah, len(KATEGORI))
    for kat_idx, kat in enumerate(KATEGORI):
        kuota = dhasar + (1 if kat_idx < sisa else 0)
        templates = per_kat[kat]
        idx = 0
        entuk = 0
        while entuk < kuota and idx < kuota * 40:
            wiji_kasus = wiji * 1_000_003 + kat_idx * 100_003 + idx * 97
            rng = random.Random(wiji_kasus)
            k = templates[idx % len(templates)](rng)
            idx += 1
            if k.hash in katon:
                k = _variasi_tandha(k, idx)
                if k.hash in katon:
                    continue
            katon.add(k.hash)
            k.wiji = wiji_kasus
            k.id = f"{kat}/{k.jeneng}#{len(kasus):05d}"
            kasus.append(k)
            entuk += 1
    return kasus


def priksa_minimum(kasus, cacah_target):
    """Assert minimum per kategori x terima/tolak (label Rust)."""
    masalah = []
    skala = max(1, cacah_target // 600)
    for kat in KATEGORI:
        sub = [k for k in kasus if k.kategori == kat]
        terima = sum(1 for k in sub if k.label_rust == TERIMA)
        tolak = sum(1 for k in sub if k.label_rust == TOLAK)
        if len(sub) < 10 * skala or terima < 3 * skala \
                or tolak < 3 * skala:
            masalah.append(f"{kat}: total={len(sub)} "
                           f"rust-terima={terima} rust-tolak={tolak}")
    return masalah


# ---------------------------------------------------------------- runner
def golek_rustc():
    # Hanya $RUSTC eksplisit: PATH jebakan kabeh.py dan
    # ~/.cargo/bin tidak boleh dianggap rustc sungguhan.
    calon = os.environ.get("RUSTC")
    if calon and Path(calon).is_file() and os.access(calon, os.X_OK):
        return Path(calon)
    return None


def identitas_binari(p):
    try:
        st = p.stat()
        return f"{p}:{st.st_size}:{st.st_mtime_ns}"
    except OSError:
        return str(p)


class CacheHansip:
    def __init__(self, berkas=None):
        self.berkas = Path(berkas) if berkas else None
        self.data = {}
        if self.berkas and self.berkas.is_file():
            try:
                self.data = json.loads(self.berkas.read_text())
            except (OSError, ValueError):
                self.data = {}

    def kunci(self, binari, kasus):
        bahan = identitas_binari(binari) + "\0" + kasus.hash
        return hashlib.sha256(bahan.encode()).hexdigest()

    def simpen(self):
        if self.berkas:
            self.berkas.parent.mkdir(parents=True, exist_ok=True)
            self.berkas.write_text(json.dumps(self.data))


def hansip_siji(binari, kasus, wadhah, env, timeout):
    """-> (TERIMA|TOLAK|galat-..., katerangan)"""
    try:
        if kasus.program.berkas:
            d = Path(wadhah) / kasus.id.replace("/", "_")
            d.mkdir(parents=True, exist_ok=True)
            for jeneng, isi in kasus.program.berkas.items():
                (d / jeneng).write_text(isi)
            utama = d / "utama.jowo"
            utama.write_text(kasus.jowo)
            r = subprocess.run([str(binari), "hansip", str(utama)],
                               capture_output=True, text=True, cwd=d,
                               env=env, timeout=timeout)
        else:
            r = subprocess.run([str(binari), "hansip", "-"],
                               input=kasus.jowo, capture_output=True,
                               text=True, cwd=wadhah, env=env,
                               timeout=timeout)
    except subprocess.TimeoutExpired:
        return "galat-timeout", f"hansip > {timeout}s"
    except OSError as e:
        return "galat-lakokake", str(e)
    weton = r.stdout + r.stderr
    if r.returncode == 0 and r.stdout.startswith("Hansip:"):
        return TERIMA, weton.strip().splitlines()[0][:200]
    if r.returncode != 0 and "Bosok! Kode mu bosok!" in r.stderr:
        baris = [l for l in r.stderr.splitlines() if "galat" in l]
        return TOLAK, (baris[0][:200] if baris else "bosok")
    return "galat-ora-dikira", f"rc={r.returncode} {weton[:300]!r}"


def lakokake_hansip(binari, kasus, wadhah, env, timeout, worker, cache):
    asil = {}
    perlu = []
    for k in kasus:
        kunci = cache.kunci(binari, k)
        if kunci in cache.data:
            asil[k.id] = tuple(cache.data[kunci])
        else:
            perlu.append((k, kunci))
    with ThreadPoolExecutor(max_workers=worker) as pool:
        futures = {pool.submit(hansip_siji, binari, k, wadhah, env,
                               timeout): (k, kunci)
                   for k, kunci in perlu}
        for fut, (k, kunci) in futures.items():
            asil[k.id] = fut.result()
            cache.data[kunci] = list(asil[k.id])
    cache.simpen()
    return asil


def lakokake_rustc(rustc, kasus, wadhah, ukuran_batch=75, timeout=300):
    """Batch modul: siji crate, saben kasus mod dhewe. Galat JSON
    dipetakan menyang kasus liwat rentang baris module."""
    asil = {}
    galat_emisi = []
    for wiwit in range(0, len(kasus), ukuran_batch):
        batch = kasus[wiwit:wiwit + ukuran_batch]
        baris = PRELUDE_RUST.strip("\n").splitlines()
        rentang = {}
        for i, k in enumerate(batch):
            wiwit_baris = len(baris) + 1  # 1-based
            baris.append(f"pub mod kasus_{i} {{")
            baris.extend(k.rust.rstrip("\n").splitlines())
            baris.append("}")
            rentang[k.id] = (wiwit_baris, len(baris))
            asil[k.id] = [TERIMA, ""]
        berkas = Path(wadhah) / f"batch_{wiwit}.rs"
        berkas.write_text("\n".join(baris) + "\n")
        prentah = [str(rustc), "--edition=2021", "--crate-type", "lib",
                   "--emit=metadata", "-o",
                   str(Path(wadhah) / f"batch_{wiwit}.rmeta"),
                   "--error-format=json", "--cap-lints", "allow",
                   str(berkas)]
        try:
            r = subprocess.run(prentah, capture_output=True, text=True,
                               timeout=timeout)
        except subprocess.TimeoutExpired:
            for k in batch:
                asil[k.id] = ["galat-timeout", f"rustc > {timeout}s"]
            continue
        cacah_galat_batch = 0
        for l in r.stderr.splitlines():
            try:
                d = json.loads(l)
            except ValueError:
                continue
            if d.get("level") != "error" or d.get(
                    "message", "").startswith("aborting due to"):
                continue
            cacah_galat_batch += 1
            spans = [s for s in d.get("spans", [])
                     if s.get("file_name") == str(berkas)]
            if not spans:
                galat_emisi.append(d.get("message", "")[:200])
                continue
            baris_galat = spans[0]["line_start"]
            pemilik = None
            for k in batch:
                a, b = rentang[k.id]
                if a <= baris_galat <= b:
                    pemilik = k
                    break
            if pemilik is None:
                galat_emisi.append(
                    f"baris {baris_galat}: {d.get('message', '')[:200]}")
            elif asil[pemilik.id][0] == TERIMA:
                kode = (d.get("code") or {}).get("code", "")
                asil[pemilik.id] = [TOLAK,
                                    f"{kode} {d.get('message', '')}"[:200]]
        if r.returncode != 0 and cacah_galat_batch == 0:
            for k in batch:
                asil[k.id] = ["galat-rustc",
                              f"rustc rc={r.returncode} tanpa "
                              f"diagnostik JSON: {r.stderr[:200]!r}"]
    return {k: tuple(v) for k, v in asil.items()}, galat_emisi


def kelas_nyata(kasus, hansip, rustc_asil):
    if hansip == kasus.label_jowo and rustc_asil == kasus.label_rust:
        return kasus.kelas
    return BUG


# ------------------------------------------------------------ minimisasi
def minimisasi(kasus, binari, rustc, wadhah, env, timeout,
               pasangan_dikarepake, maks=25):
    """Greedy: busak pernyataan awak / fungsi siji-siji anggere
    pasangan (hansip, rustc) tetep. Bounded; mung kanggo kasus BUG."""
    saiki = kasus
    nyoba = 0

    def pasangan(k):
        h, _ = hansip_siji(binari, k, wadhah, env, timeout)
        r, _ = lakokake_rustc(rustc, [k], wadhah, ukuran_batch=1,
                              timeout=120)
        return h, r[k.id][0]

    owah = True
    while owah and nyoba < maks:
        owah = False
        for bagean in ("body", "decls"):
            dhaptar = list(getattr(saiki.program, bagean))
            for i in range(len(dhaptar)):
                if nyoba >= maks:
                    break
                anyar = dhaptar[:i] + dhaptar[i + 1:]
                prog = Program(
                    tuple(anyar) if bagean == "decls"
                    else saiki.program.decls,
                    tuple(anyar) if bagean == "body"
                    else saiki.program.body,
                    saiki.program.berkas)
                calon = Kasus(saiki.kategori, saiki.jeneng, prog,
                              saiki.label_jowo, saiki.label_rust,
                              saiki.kelas, saiki.alasan,
                              saiki.mutasi).rampungake()
                calon.id = saiki.id + "-min"
                nyoba += 1
                if pasangan(calon) == pasangan_dikarepake:
                    saiki = calon
                    owah = True
                    break
            if owah:
                break
    return saiki


# ------------------------------------------------------------------ utama
def utama(argv=None):
    parser = argparse.ArgumentParser(
        description="Korpus diferensial Hansip Jowo lawan rustc")
    parser.add_argument("jowo", nargs="?", default=None,
                        help="jalur binari Jowo (utawa $JOWO/$JOWO_BIN)")
    parser.add_argument("--penuh", action="store_true",
                        help="mode penuh 5.000+ kasus")
    parser.add_argument("--cacah", type=int, default=None,
                        help="cacah kasus persis")
    parser.add_argument("--wiji", type=int,
                        default=int(os.environ.get("DIFERENSIAL_WIJI",
                                                   "1701")),
                        help="wiji generator (gawan 1701)")
    parser.add_argument("--manifest", default=os.environ.get(
        "DIFERENSIAL_MANIFEST"), help="jalur manifest jsonl")
    parser.add_argument("--kategori", default=None,
                        help="saringan kategori, pisah koma")
    parser.add_argument("--worker", type=int, default=int(
        os.environ.get("DIFERENSIAL_WORKER",
                       str(min(8, os.cpu_count() or 4)))))
    parser.add_argument("--timeout", type=float, default=float(
        os.environ.get("DIFERENSIAL_TIMEOUT", "10")))
    arg = parser.parse_args(argv)

    jowo = Path(arg.jowo or os.environ.get("JOWO_BIN")
                or os.environ.get("JOWO")
                or OYOD / "asil" / "jowo")
    if not jowo.is_file() or not os.access(jowo, os.X_OK):
        print(f"LEWATI diferensial rustc opsional: binari Jowo "
              f"bootstrap tidak ada di {jowo} (bukan lulus)")
        return 0
    oracle_env = os.environ.get("JOWO_ORACLE")
    rustc = golek_rustc()
    if not oracle_env or rustc is None:
        print("LEWATI diferensial rustc opsional: oracle/rustc tidak "
              "disediakan eksplisit lewat JOWO_ORACLE dan RUSTC "
              "(bukan prasyarat rilis, bukan lulus)")
        return 0
    oracle = Path(oracle_env)
    if not oracle.is_file() or not os.access(oracle, os.X_OK):
        print(f"LEWATI diferensial rustc opsional: oracle eksplisit "
              f"tidak dapat dieksekusi: {oracle} (bukan lulus)")
        return 0
    oracle_beda = oracle.resolve() != jowo.resolve()

    penuh = arg.penuh or os.environ.get("DIFERENSIAL_PENUH") == "1"
    cacah = arg.cacah or int(os.environ.get("DIFERENSIAL_CACAH",
                                            "0")) or (5200 if penuh
                                                      else 600)
    wiwit_wektu = time.monotonic()
    kasus = gawe_korpus(cacah, arg.wiji)
    if arg.kategori:
        pengen = {x.strip() for x in arg.kategori.split(",")}
        kasus = [k for k in kasus if k.kategori in pengen]
    masalah_min = priksa_minimum(kasus, cacah) \
        if not arg.kategori and cacah >= 600 else []
    if len(kasus) < cacah and not arg.kategori:
        masalah_min.append(f"generator mung entuk {len(kasus)}/"
                           f"{cacah} kasus unik (dedup)")

    env = dict(os.environ)
    if (OYOD / "pustaka").is_dir():
        env.setdefault("JOWO_PUSTAKA", str(OYOD / "pustaka"))
    cache = CacheHansip(os.environ.get("DIFERENSIAL_CACHE"))

    with tempfile.TemporaryDirectory(
            prefix="jowo-diferensial-") as sauntara:
        wadhah = Path(sauntara)
        env["JOWO_CACHE"] = str(wadhah / "cache")
        hansip = lakokake_hansip(jowo, kasus, wadhah, env,
                                 arg.timeout, arg.worker, cache)
        if oracle_beda:
            hansip_oracle = lakokake_hansip(
                oracle, kasus, wadhah, env, arg.timeout, arg.worker,
                cache)
        else:
            hansip_oracle = hansip
        rustc_asil, galat_emisi = lakokake_rustc(rustc, kasus, wadhah)

        baris_manifest = []
        cacah_kelas = {}
        gagal = []
        for k in kasus:
            h, h_kat = hansip[k.id]
            ho, _ = hansip_oracle[k.id]
            r, r_kat = rustc_asil[k.id]
            kelas = kelas_nyata(k, h, r)
            if oracle_beda and ho != h:
                kelas = BUG
            cacah_kelas[kelas] = cacah_kelas.get(kelas, 0) + 1
            baris_manifest.append({
                "id": k.id, "kategori": k.kategori, "wiji": k.wiji,
                "label_jowo": k.label_jowo, "label_rust": k.label_rust,
                "kelas_dikarepake": k.kelas, "kelas": kelas,
                "alasan": k.alasan, "mutasi": k.mutasi,
                "hansip_jowo": h, "hansip_rust": ho, "rustc": r,
                "hansip_katerangan": h_kat, "rustc_katerangan": r_kat,
                "hash": k.hash})
            if kelas == BUG:
                gagal.append(k)
        if arg.manifest:
            jalur = Path(arg.manifest)
            jalur.parent.mkdir(parents=True, exist_ok=True)
            with jalur.open("w") as f:
                for b in baris_manifest:
                    f.write(json.dumps(b, ensure_ascii=False) + "\n")

        suwene = time.monotonic() - wiwit_wektu
        mode = "penuh" if penuh else "cepat"
        print(f"diferensial-rustc mode={mode} wiji={arg.wiji} "
              f"kasus={len(kasus)} wektu={suwene:.1f}s "
              f"jowo={jowo} rustc={rustc}"
              + (f" oracle={oracle}" if oracle_beda
                 else " oracle=sama-karo-jowo"))
        for kat in KATEGORI:
            sub = [b for b in baris_manifest if b["kategori"] == kat]
            if not sub:
                continue
            terima = sum(1 for b in sub if b["label_rust"] == TERIMA)
            print(f"  {kat}: {len(sub)} kasus "
                  f"(rust terima {terima}, tolak {len(sub) - terima}; "
                  f"jowo terima "
                  f"{sum(1 for b in sub if b['label_jowo'] == TERIMA)})")
        print("kelas: " + ", ".join(
            f"{k}={cacah_kelas.get(k, 0)}"
            for k in (SEPAKAT, LEBIH_KETAT, LEBIH_LONGGAR, DI_LUAR, BUG)))
        sepakat = cacah_kelas.get(SEPAKAT, 0)
        ing_subset = len(kasus) - cacah_kelas.get(DI_LUAR, 0)
        print(f"kesepakatan ing subset: {sepakat}/{ing_subset} SEPAKAT; "
              f"{cacah_kelas.get(DI_LUAR, 0)} DI-LUAR-SUBSET ora "
              f"diitung klaim")
        if arg.manifest:
            print(f"manifest: {arg.manifest}")
        for m in masalah_min:
            print(f"GAGAL minimum kategori: {m}")
        for g in galat_emisi[:10]:
            print(f"GAGAL emisi Rust ing njaba kasus: {g}")

        if gagal:
            simpen = Path(tempfile.mkdtemp(
                prefix="jowo-diferensial-gagal-"))
            print(f"\n{len(gagal)} kasus BUG; reproduksi ing {simpen}")
            for k in gagal[:20]:
                h, h_kat = hansip[k.id]
                r, r_kat = rustc_asil[k.id]
                print(f"\nBUG {k.id} label=({k.label_jowo},"
                      f"{k.label_rust}) kelas_dikarepake={k.kelas} "
                      f"alasan={k.alasan} nyata=({h},{r})")
                print(f"  hansip: {h_kat}\n  rustc: {r_kat}")
                diminimisasi = len(gagal) <= 5
                cilik = minimisasi(k, jowo, rustc, wadhah, env,
                                   arg.timeout, (h, r)) \
                    if diminimisasi else k
                tandha_min = " (minimal)" if diminimisasi else ""
                d = simpen / k.id.replace("/", "_")
                d.mkdir(parents=True, exist_ok=True)
                (d / "utama.jowo").write_text(cilik.jowo)
                (d / "kasus.rs").write_text(
                    PRELUDE_RUST + "\npub mod kasus {\n" + cilik.rust
                    + "}\n")
                for jeneng, isi in cilik.program.berkas.items():
                    (d / jeneng).write_text(isi)
                print(f"  reproduksi: {jowo} hansip {d}/utama.jowo")
                print(f"  --- .jowo{tandha_min} ---")
                print("\n".join("  " + l
                                for l in cilik.jowo.splitlines()))
                print(f"  --- .rs modul{tandha_min} ---")
                print("\n".join("  " + l
                                for l in cilik.rust.splitlines()))
            if len(gagal) > 20:
                print(f"... lan {len(gagal) - 20} BUG liyane "
                      f"(delengen manifest)")
        if gagal or masalah_min or galat_emisi:
            print(f"\nGAGAL diferensial-rustc: BUG={len(gagal)}")
            return 1
        print(f"\nLULUS diferensial-rustc: {len(kasus)} kasus, "
              f"BUG=0, {suwene:.1f}s")
        return 0


if __name__ == "__main__":
    sys.exit(utama())
