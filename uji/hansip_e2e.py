#!/usr/bin/env python3
"""E2E Hansip Jowo v0.2.0 (Hansip wiwit Wojo v0.1.1): penjaga sadurunge kode dadi binari.

Sing dibuktekake:
- Saben jinising panolakan (sintaks, indentasi, jeneng ora ketemu,
  jinising, dipindah, &owah loro, silihan nggantung, impor ilang,
  puteran impor) metu ing stderr diwiwiti baris persis
  `Bosok! Kode mu bosok!` tanpa ater-ater `jowo:`, mawa
  `<dalan>:<baris>:<kolom>:` persis, cuplikan + ^, pesen asline,
  `Sebabe:` lan `Ndandani:`.
- Galat sakubeng ORA Bosok: berkas utama ilang, .jawa lawas,
  argumen perintah, flag lama --backend=rust/--rust sebagai
  galat migrasi, target tidak didukung, pustaka sistem hilang.
- `jowo hansip` (layang, proyek, stdin) mung mriksa: $RUSTC palsu
  sing nulis tandha ora tau ditimbali, ora ana binari, ora ana
  cache. Kompile kode bosok uga ora nggawe binari lan ora nimbali
  rustc.
- Gerbang sing padha kanggo -c, stdin, lakokake langsung, proyek,
  lan REPL.
- Peling bocor kanggo dhaptar/peta/tulisan/jembar sing tuwuh ing
  `nalika bener`, lan kontrol sah sing ora dipelingi (kanggo
  winates, wadhah njero puteran, priksa dawa + diresiki, kunci
  literal, dalan metu, etungan utuh, server tanpa wadhah).
- Jebakan rustc/cargo di awal PATH tidak pernah dipanggil saat
  kompile backend asli.
- Editor: menu Priksa Hansip ana lan nglakokake `jowo hansip`
  sawise nyimpen (klik menu tenan ana ing uji/editor_e2e.py).

Lakokake: python3 uji/hansip_e2e.py
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

OYOD = Path(__file__).resolve().parent.parent
JOWO = Path(os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or OYOD / "asil" / "jowo")
BOSOK = "Bosok! Kode mu bosok!"
GAGAL = []
CACAH = 0


def priksa(jeneng, kahanan, katerangan=""):
    global CACAH
    CACAH += 1
    print(("OK  " if kahanan else "GAGAL ") + jeneng +
          ("" if kahanan else f"  {katerangan}"))
    if not kahanan:
        GAGAL.append(jeneng)


class Uji:
    def __init__(self, w):
        self.w = w
        self.tandha = w / "rustc-ditimbali"
        palsu = w / "rustc-palsu"
        palsu.write_text(f"#!/bin/sh\ntouch {self.tandha}\nexit 99\n")
        palsu.chmod(0o755)
        self.env = dict(os.environ, RUSTC=str(palsu),
                        JOWO_CACHE=str(w / "cache"))

    def layang(self, jeneng, sumber, wadhah=None):
        p = (wadhah or self.w) / jeneng
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(sumber)
        return p

    def mlaku(self, *argumen, mlebu=None, wadhah=None, env=None):
        return subprocess.run(
            [str(JOWO), *(str(a) for a in argumen)], input=mlebu,
            capture_output=True, text=True, cwd=wadhah or self.w,
            env=env if env is not None else self.env, timeout=60)

    def bosok(self, jeneng, r, panggonan, jinising, bageyan):
        """Wangun panolakan kebak: Bosok persis ing baris kapisan
        stderr, jinisinge, panggonan persis, cuplikan + ^, pesen
        asline, Sebabe lan Ndandani, lan rustc ora ditimbali."""
        priksa(jeneng,
               r.returncode == 1
               and r.stderr.splitlines()[:1] == [BOSOK]
               and f"Hansip nolak kodene: {jinising}." in r.stderr
               and panggonan in r.stderr
               and "\n  |" in r.stderr and "^" in r.stderr
               and bageyan in r.stderr
               and "\nSebabe: " in r.stderr
               and "\nNdandani: " in r.stderr,
               f"rc={r.returncode} stdout={r.stdout!r} stderr={r.stderr!r}")

    def dudu_bosok(self, jeneng, r, bageyan):
        priksa(jeneng, r.returncode != 0 and BOSOK not in r.stderr
               and r.stderr.startswith("jowo: ") and bageyan in r.stderr,
               f"rc={r.returncode} stdout={r.stdout!r} stderr={r.stderr!r}")


def utama():
    with tempfile.TemporaryDirectory() as sauntara:
        w = Path(sauntara).resolve()
        u = Uji(w)

        # ---------- Saben jinising panolakan ----------
        kasus = [
            ("sintaks", "iki x =\n", "1:8", "sintakse salah",
             "galat: ekspresi ora sah"),
            ("indentasi", "yen bener:\n    nulis 1\n  nulis 2\n", "3:3",
             "sintakse salah", "mlebu baris (indentasi) ora ajeg"),
            ("jeneng-ora-ketemu", "nulis ora_ana_babar\n", "1:1",
             "jenenge ora ketemu", "variabel 'ora_ana_babar' ora dikenal"),
            ("fungsi-ora-ketemu", "nulis ora_ana_fungsi(1)\n", "1:1",
             "jenenge ora ketemu", "ora dikenal"),
            ("jinising", 'iki x: utuh = "halo"\nnulis x\n', "1:1",
             "jinisinge ora cocog", "mbutuhake utuh, diwenehi tulisan"),
            ("dipindah",
             "fungsi jupuk(s: tulisan) -> tulisan:\n    mbalekake s\n\n"
             'iki jeneng = "Arin"\niki pindhahan = jupuk(jeneng)\nnulis jeneng\n',
             "6:1", "memorine mbebayani",
             "variabel 'jeneng' dienggo sawise dipindah"),
            ("owah-loro",
             "iki skor = 10\niki m1 = &owah skor\niki m2 = &owah skor\nnulis *m1\n",
             "3:1", "memorine mbebayani",
             "ora bisa nyilih &owah 'skor' amarga lagi dienggo"),
            ("gantung",
             "fungsi k(r: &tulisan) -> &tulisan:\n"
             '    iki lokal = "a"\n    mbalekake &lokal\n\n'
             'iki x = "b"\nnulis *k(&x)\n',
             "3:5", "memorine mbebayani", "bakal nggantung"),
            ("gantung-tanpa-parameter",
             'fungsi k() -> &tulisan:\n    iki lokal = "a"\n'
             "    mbalekake &lokal\n\nnulis *k()\n",
             "1:1", "memorine mbebayani", "mbalekake silihan"),
            ("impor-ilang", "nganggo modul_ora_ana\nnulis 1\n", "1:1",
             "module utawa impore salah",
             "modul 'modul_ora_ana' ora ketemu"),
            ("impor-kutip-ilang",
             'nganggo "ora-ana.jowo" dadi x\nnulis 1\n', "1:1",
             "module utawa impore salah", "ora ketemu"),
            ("jeneng-ganda",
             "fungsi f() -> utuh:\n    mbalekake 1\n\n"
             "fungsi f() -> utuh:\n    mbalekake 2\n\nnulis f()\n",
             "4:1", "kodene ora sah", "ditegesi kaping pindho"),
        ]
        for jeneng, sumber, panggonan, jinising, bageyan in kasus:
            p = u.layang(f"{jeneng}.jowo", sumber)
            u.tandha.unlink(missing_ok=True)
            r = u.mlaku("hansip", p)
            u.bosok(f"hansip {jeneng}", r, f"{p}:{panggonan}:", jinising, bageyan)
            priksa(f"hansip {jeneng} tanpa rustc/binari/cache",
                   not u.tandha.exists() and not (w / jeneng).exists()
                   and not (w / "cache").exists())

        # Puteran impor: baris nganggo sing nutup puterane.
        d = w / "puteran"
        u.layang("a.jowo", "nganggo b\n\niki A = 1\n", d)
        b = u.layang("b.jowo", "nganggo a\n\niki B = 2\n", d)
        utama_layang = u.layang("utama.jowo", "nganggo a\n\nnulis a.A\n", d)
        u.bosok("hansip puteran impor", u.mlaku("hansip", utama_layang),
                f"{b}:1:1:", "module utawa impore salah", "puteran impor")

        # Galat ing modul sing diimpor nuduhake layang module.
        d = w / "modul-salah"
        alat = u.layang("alat.jowo",
                        "fungsi f() -> utuh:\n    mbalekake ora_ana\n", d)
        utama_layang = u.layang("utama.jowo", "nganggo alat\n\nnulis alat.f()\n", d)
        u.bosok("hansip galat ing modul impor", u.mlaku("hansip", utama_layang),
                f"{alat}:2:5:", "jenenge ora ketemu", "ora_ana")

        # ---------- Lolos: tanpa rustc, binari, cache ----------
        apik = u.layang("apik.jowo",
                        "fungsi tikel(n: utuh) -> utuh:\n"
                        "    mbalekake n * 2\n\nnulis tikel(21)\n")
        u.tandha.unlink(missing_ok=True)
        r = u.mlaku("hansip", apik)
        priksa("hansip aman persis",
               r.returncode == 0 and r.stderr == "" and r.stdout ==
               f"Hansip: aman. '{apik}' lolos sintaks, modul, jeneng, "
               "jinising, lan memori. Ora ana rustc sing dilakokake lan "
               "ora ana binari sing digawe.\n",
               f"{r.stdout!r} {r.stderr!r}")
        priksa("hansip aman tanpa rustc/binari/cache",
               not u.tandha.exists() and not (w / "apik").exists()
               and not (w / "cache").exists())
        # $RUSTC sing babar blas ora ana uga lolos.
        r = u.mlaku("hansip", apik,
                    env=dict(u.env, RUSTC="/ora/ana/rustc-iki"))
        priksa("hansip lolos sanajan rustc ora ana",
               r.returncode == 0 and r.stdout.startswith("Hansip: aman."),
               r.stdout + r.stderr)

        # Kompile kode bosok: ora ana binari, rustc ora ditimbali.
        bosok_layang = w / "dipindah.jowo"
        u.tandha.unlink(missing_ok=True)
        r = u.mlaku(bosok_layang, "-o", w / "dipindah-bin")
        u.bosok("kompile bosok", r, f"{bosok_layang}:6:1:",
                "memorine mbebayani", "sawise dipindah")
        priksa("kompile bosok tanpa binari/rustc",
               not (w / "dipindah-bin").exists() and not u.tandha.exists())

        # ---------- Gerbang sing padha: -c, stdin, langsung, REPL ----
        u.bosok("-c bosok", u.mlaku("-c", "nulis ora_ana_babar"),
                "<prentah>:1:1:", "jenenge ora ketemu", "ora_ana_babar")
        u.bosok("stdin bosok", u.mlaku("-", mlebu="iki x: utuh = \"a\"\n"),
                "<stdin>:1:1:", "jinisinge ora cocog", "mbutuhake utuh")
        u.bosok("hansip stdin bosok",
                u.mlaku("hansip", "-", mlebu="iki x =\n"),
                "<stdin>:1:8:", "sintakse salah", "ekspresi ora sah")
        r = u.mlaku("hansip", "-", mlebu="nulis 1\n")
        priksa("hansip stdin aman",
               r.returncode == 0 and r.stdout.startswith(
                   "Hansip: aman. '<stdin>'"), r.stdout + r.stderr)
        u.bosok("lakokake langsung bosok", u.mlaku(w / "jinising.jowo"),
                f"{w / 'jinising.jowo'}:1:1:", "jinisinge ora cocog",
                "mbutuhake utuh")
        r = u.mlaku("-i", mlebu="nulis ora_ana_babar\niki x =\nmetu\n")
        priksa("REPL bosok lan sesi tetep urip",
               r.returncode == 0 and r.stderr.count(BOSOK) == 2
               and "<repl>:1:1:" in r.stderr and "Sebabe: " in r.stderr
               and "jowo> " in r.stdout,
               f"stdout={r.stdout!r} stderr={r.stderr!r}")
        # Rapikake/peling: sintaks sing padha, dudu pesen kapindho.
        u.bosok("rapikake sintaks bosok",
                u.mlaku("rapikake", "-", mlebu="iki x =\n"),
                "<stdin>:1:8:", "sintakse salah", "ekspresi ora sah")

        # ---------- Proyek ----------
        d = w / "proyek"
        u.layang("jowo.proyek", "jeneng = coba\nutama = utama.jowo\n", d)
        u.layang("utama.jowo", "nulis ora_ana_babar\n", d)
        u.bosok("hansip proyek bosok", u.mlaku("hansip", wadhah=d),
                f"{d / 'utama.jowo'}:1:1:", "jenenge ora ketemu",
                "ora_ana_babar")
        priksa("hansip proyek tanpa asil/", not (d / "asil").exists())
        u.bosok("bangun proyek bosok", u.mlaku("bangun", wadhah=d),
                f"{d / 'utama.jowo'}:1:1:", "jenenge ora ketemu",
                "ora_ana_babar")
        (d / "utama.jowo").write_text("nulis 42\n")
        r = u.mlaku("hansip", wadhah=d)
        priksa("hansip proyek aman",
               r.returncode == 0 and r.stdout.startswith(
                   "Hansip: aman. 'utama.jowo'"), r.stdout + r.stderr)
        u.layang("uji/rusak.jowo", "nulis ora_ana_babar\n", d)
        r = u.mlaku("uji", wadhah=d)
        priksa("jowo uji: Bosok apa anane ing stderr",
               r.returncode == 1 and r.stderr.splitlines()[:1] == [BOSOK]
               and "GAGAL  uji/rusak.jowo" in r.stdout,
               f"stdout={r.stdout!r} stderr={r.stderr!r}")
        (d / "uji" / "rusak.jowo").unlink()
        u.dudu_bosok("hansip tanpa proyek dudu bosok",
                     u.mlaku("hansip", wadhah=w / "puteran"),
                     "ora ana jowo.proyek")

        # ---------- Galat sakubeng dudu Bosok ----------
        u.dudu_bosok("berkas utama ilang", u.mlaku("hansip", w / "ilang.jowo"),
                     "ora bisa maca")
        lawas = u.layang("lawas.jawa", "nulis 1\n")
        u.dudu_bosok(".jawa lawas migrasi", u.mlaku("hansip", lawas),
                     "layang .jawa lawas")
        u.dudu_bosok("argumen hansip kliru",
                     u.mlaku("hansip", apik, apik), "carane: jowo hansip")
        u.dudu_bosok("pilihan ora dikenal", u.mlaku("--acak"),
                     "pilihan ora dikenal")
        u.dudu_bosok("--backend=rust galat migrasi",
                     u.mlaku(apik, "-o", w / "apik-bin", "--backend=rust",
                             env=dict(u.env, RUSTC="/ora/ana/rustc-iki")),
                     "wis dibusak ing Jowo v0.34.0")
        u.dudu_bosok("--rust galat migrasi",
                     u.mlaku("--rust", apik),
                     "wis dibusak ing Jowo v0.34.0")
        u.dudu_bosok("target Windows ora didhukung",
                     u.mlaku(apik, "-o", w / "apik-bin",
                             "--target", "x86_64-pc-windows-msvc"),
                     "wis dibusak ing v0.34.0")
        # Pustaka baku ilang iku sakubeng, dudu kode bosok.
        nganggo_gui = u.layang("gui.jowo", "nganggo gui\nnulis 1\n")
        kosong = w / "pustaka-kosong"
        kosong.mkdir()
        u.dudu_bosok("pustaka baku ilang",
                     u.mlaku("hansip", nganggo_gui,
                             env=dict(u.env, JOWO_PUSTAKA=str(kosong))),
                     "berkas pustaka baku")

        # ---------- Peling bocor ----------
        bocor = u.layang("bocor.jowo", """wadah cathetan: dhaptar<tulisan> = []
iki d: dhaptar<utuh> = []
iki p: peta<utuh, utuh> = {}
iki s = ""
iki i = 0
nalika bener:
    tambah(cathetan, "x")
    tambah(d, i)
    lebokake(p, i, i)
    s = s + "x"
    i = i + 1
""")
        r = u.mlaku("hansip", bocor)
        priksa("peling bocor papat wadhah, metu 0",
               r.returncode == 0
               and r.stderr.count("Peling Hansip (dudu galat)") == 4
               and BOSOK not in r.stderr
               and f"{bocor}:7:5:" in r.stderr
               and "dhaptar 'cathetan'" in r.stderr
               and "Iki wadah" in r.stderr
               and "peta 'p'" in r.stderr and "tulisan 's'" in r.stderr
               and "\nSebabe: " in r.stderr and "\nNdandani: " in r.stderr
               and r.stdout.startswith("Hansip: lolos, nanging ana peling bocor."),
               f"stdout={r.stdout!r} stderr={r.stderr!r}")
        # Kompile: peling sing padha ing stderr, binari tetep dadi.
        env_tenan = dict(os.environ, JOWO_CACHE=str(w / "cache"))
        r = u.mlaku(bocor, "-o", w / "bocor-bin", env=env_tenan)
        priksa("kompile mawa peling bocor tetep dadi",
               r.returncode == 0 and (w / "bocor-bin").exists()
               and r.stderr.count("Peling Hansip") == 4,
               r.stdout + r.stderr)

        kontrol = {
            "kanggo-winates": "iki d: dhaptar<utuh> = []\n"
                              "kanggo i ing 1 nganti 10:\n    tambah(d, i)\n"
                              "nulis dawa(d)\n",
            "wadhah-njero": "nalika bener:\n    iki d: dhaptar<utuh> = []\n"
                            "    tambah(d, 1)\n    nulis dawa(d)\n",
            "dawa-lan-resik": "iki d: dhaptar<utuh> = []\nnalika bener:\n"
                              "    yen dawa(d) >= 10:\n        d = []\n"
                              "    tambah(d, 1)\n",
            "kunci-literal": "iki p: peta<tulisan, utuh> = {}\nnalika bener:\n"
                             '    lebokake(p, "pungkasan", 1)\n',
            "peta-dibusak": "iki p: peta<utuh, utuh> = {}\niki i = 0\n"
                            "nalika bener:\n    lebokake(p, i, i)\n"
                            "    iki _l = busak(p, i - 1)\n    i = i + 1\n",
            "dalan-metu": "fungsi f() -> utuh:\n"
                          "    iki d: dhaptar<utuh> = []\n    nalika bener:\n"
                          "        tambah(d, 1)\n        yen dawa(d) > 3:\n"
                          "            mbalekake dawa(d)\n    mbalekake 0\n\nnulis f()\n",
            "etungan-utuh": "iki i = 0\nnalika bener:\n    i = i + 1\n",
            "server-tanpa-wadhah": "iki i = 0\nnalika bener:\n"
                                   "    nulis i\n    i = i + 1\n",
            "kahanan-liya": "iki d: dhaptar<utuh> = []\niki i = 0\n"
                            "nalika i < 100:\n    tambah(d, i)\n    i = i + 1\n"
                            "nulis dawa(d)\n",
        }
        for jeneng, sumber in kontrol.items():
            p = u.layang(f"kontrol-{jeneng}.jowo", sumber)
            r = u.mlaku("hansip", p)
            priksa(f"kontrol sah {jeneng} tanpa peling",
                   r.returncode == 0 and "Peling Hansip" not in r.stderr
                   and r.stdout.startswith("Hansip: aman."),
                   r.stdout + r.stderr)

        # ---------- Jebakan rustc/cargo ----------
        # Kompile biasa tidak boleh memanggil rustc/cargo sama
        # sekali: PATH diawali jebakan yang mencatat dan gagal.
        jebakan = w / "jebakan"
        jebakan.mkdir()
        cathetan = w / "jebakan.log"
        for jeneng in ("rustc", "cargo"):
            skrip = jebakan / jeneng
            skrip.write_text(
                f"#!/bin/sh\necho {jeneng} >> {cathetan}\nexit 99\n")
            skrip.chmod(0o755)
        env_jebakan = dict(u.env, PATH=f"{jebakan}:/usr/bin:/bin",
                           RUSTC=str(jebakan / "rustc"))
        r = u.mlaku(apik, "-o", w / "apik-bin", "--backend=asli",
                    env=env_jebakan)
        priksa("kompile backend asli tanpa rustc/cargo",
               r.returncode == 0 and (w / "apik-bin").exists()
               and not cathetan.exists(),
               r.stdout + r.stderr)

        # ---------- Bantuan, versi, editor ----------
        r = u.mlaku("--help")
        priksa("bantuan utama nyebut Hansip",
               "jowo hansip <layang.jowo>" in r.stdout
               and "Bosok! Kode mu bosok!" in r.stdout, r.stdout)
        r = u.mlaku("hansip", "--help")
        priksa("bantuan hansip",
               r.returncode == 0 and "Ora ana rustc sing dilakokake" in r.stdout,
               r.stdout + r.stderr)
        r = u.mlaku("--version")
        priksa("versi 0.47.0", r.stdout.startswith("jowo 0.47.0 "), r.stdout)
        oyod_editor = OYOD / "ide-jowo"
        editor = "\n".join(
            (oyod_editor / c).read_text() for c in
            ("inti.jowo", "tampilan.jowo", "src/data.jowo",
             "src/kahanan.jowo", "src/aksi.jowo", "src/logika.jowo"))
        priksa("editor menu Priksa Hansip nyimpen dhisik",
               '"Priksa Hansip", hansip_aksi' in editor
               and '["hansip", salinan(dalan_piranti)]' in editor
               and "Priksa Hansip dibatalake: berkas durung kasimpen" in editor
               and 'jinising_piranti == "hansip"' in editor)
        # Layang jenenge hansip.jowo tetep layang, dudu prentah.
        u.layang("hansip.jowo", 'nulis "hansip layang"\n')
        r = u.mlaku("hansip", "hansip.jowo")
        priksa("hansip.jowo tetep layang",
               r.returncode == 0 and "'hansip.jowo'" in r.stdout,
               r.stdout + r.stderr)

    print(f"\nhansip: {CACAH - len(GAGAL)}/{CACAH} lulus"
          + ("" if not GAGAL else f"; GAGAL: {', '.join(GAGAL)}"))
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(utama())
