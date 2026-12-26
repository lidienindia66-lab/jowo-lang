#!/usr/bin/env python3
"""Uji jowo serbaguna: impor akeh berkas, dhata, gambar_swara, pandeleng.

Pakai: python3 uji/serbaguna_e2e.py [jalur-jowo]
Gambar_swara butuh ffmpeg/ffprobe; pandeleng butuh Xvfb + GTK3 (dilewati jelas bila
tidak ada). Semua berkas sementara di folder temp.
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JOWO = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("JOWO_BIN") or os.environ.get("JOWO") or ROOT / "asil/jowo").resolve()
ENV = dict(os.environ, PATH=os.environ.get("PATH", ""))


def cek(nama, syarat, detail=""):
    if not syarat:
        raise AssertionError(f"{nama}: {detail}")
    print("OK", nama)


def kompile(sumber, keluar, *tambah):
    r = subprocess.run([str(JOWO), *tambah, str(sumber), "-o", str(keluar)],
                       cwd=ROOT, env=ENV, text=True, capture_output=True)
    if r.returncode != 0:
        raise AssertionError(f"kompile {sumber} gagal:\n{r.stdout}{r.stderr}")
    return keluar


def kompile_gagal(sumber, keluar, potong):
    r = subprocess.run([str(JOWO), str(sumber), "-o", str(keluar)],
                       cwd=ROOT, env=ENV, text=True, capture_output=True)
    cek(f"ditolak: {potong[:40]}", r.returncode != 0 and potong in (r.stdout + r.stderr),
        r.stdout + r.stderr)


def jalan(binari, env=None, timeout=30):
    r = subprocess.run([str(binari)], cwd=ROOT, env={**ENV, **(env or {})},
                       text=True, capture_output=True, timeout=timeout)
    if r.returncode != 0:
        raise AssertionError(f"{binari} gagal:\n{r.stdout}{r.stderr}")
    return r.stdout


def uji_modul(td):
    p = td / "proyek"
    (p / "modul").mkdir(parents=True)
    (p / "modul/inti.jowo").write_text('''iki SALAM = "halo"
iki PITU = 7

wangun Titik:
    x: utuh
    y: utuh

fungsi gunggung(t: &Titik) -> utuh:
    mbalekake t.x + t.y

fungsi jupuk(s: tulisan) -> tulisan:
    mbalekake s
''')
    (p / "modul/a.jowo").write_text('''nganggo "inti.jowo" dadi inti

fungsi isine() -> utuh:
    iki t = inti.Titik { x: 2, y: 3 }
    mbalekake inti.gunggung(t)
''')
    (p / "modul/b.jowo").write_text('''nganggo "inti.jowo" dadi inti

fungsi isine() -> utuh:
    mbalekake 10 + inti.PITU
''')
    (p / "utama.jowo").write_text('''nganggo "modul/a.jowo" dadi a
nganggo "modul/b.jowo" dadi b
nganggo "modul/inti.jowo" dadi inti

iki t = inti.Titik { x: 20, y: 22 }
nulis a.isine(), b.isine(), inti.SALAM, inti.gunggung(t)
''')
    keluar = jalan(kompile(p / "utama.jowo", td / "modul_bin"))
    cek("impor transitif+diamond+wangun+ajegan", keluar.strip() == "5 17 halo 42", keluar)

    (p / "siklus1.jowo").write_text('nganggo "siklus2.jowo" dadi loro\n\nfungsi siji() -> utuh:\n    mbalekake 1\n')
    (p / "siklus2.jowo").write_text('nganggo "siklus1.jowo" dadi siji\n\nfungsi loro() -> utuh:\n    mbalekake 2\n')
    kasus = {
        "siklus.jowo": ('nganggo "siklus1.jowo" dadi s\nnulis s.siji()\n', "puteran impor"),
        "hilang.jowo": ('nganggo "ora-ana.jowo" dadi x\nnulis 1\n', "ora ketemu"),
        "alias.jowo": ('nganggo "modul/a.jowo" dadi m\nnganggo "modul/b.jowo" dadi m\nnulis 1\n',
                       "dienggo kaping pindho"),
        "fungsi_ora_ana.jowo": ('nganggo "modul/a.jowo" dadi a\nnulis a.ora_ana()\n', "ora ana ing"),
        "pustaka_ora_ana.jowo": ('nganggo dhata\nnulis dhata.ora_ana()\n', "ora ana ing"),
        "borrow_modul.jowo": ('nganggo "modul/inti.jowo" dadi inti\niki jeneng = "Arin"\n'
                              'iki x = inti.jupuk(jeneng)\nnulis jeneng\n', "sawise dipindah"),
    }
    (p / "nakal.jowo").write_text('nulis "mlaku dhewe"\n')
    kasus["toplevel.jowo"] = ('nganggo "nakal.jowo" dadi n\nnulis 1\n', "mung oleh isi")
    for nama, (isi, potong) in kasus.items():
        (p / nama).write_text(isi)
        kompile_gagal(p / nama, td / "ora_oleh_ana", potong)


def uji_dhata(td):
    keluar = td / "laporan"
    out = jalan(kompile(ROOT / "uji/fixtures/contoh-lama/proyek_absensi/utama.jowo", td / "absensi"),
                {"ABSENSI_KELUAR": str(keluar)})
    for baris in ["Baris: 5", "Kolom: 5", "Gunggung lembur: 11", "Pukul rata: 2.2",
                  "Paling sithik: 0", "Paling akeh: 4", "Jam paling akeh: 12", "Upah gunggung: 220000"]:
        cek(f"dhata {baris}", baris in out, out)
    with open(keluar / "lembur.csv", newline="") as f:
        baris = list(csv.DictReader(f))
    cek("CSV saring+urut", [r["jam_lembur"] for r in baris] == ["4", "3.5", "2", "1.5"], baris)
    cek("CSV kutip koma", baris[1]["catatan"] == "lembur, penting", baris)
    cek("CSV kutip ganda", baris[3]["catatan"] == 'kata "halo"', baris)
    grup = json.loads((keluar / "ringkesan.json").read_text())
    cek("grombolake JSON (kunci runtime tetep)", grup[0] == {"nama": "Arin", "jumlah": 5.5, "rata_rata": 2.75,
                                       "paling_sithik": 2, "paling_akeh": 3.5, "etung": 2}, grup)

    (td / "masukan.json").write_text(json.dumps(
        [{"nama": "Arin", "jam": 3.5}, {"nama": "Budi", "jam": 2, "catatan": "a,b"}]))
    (td / "aneh.csv").write_text('nama,catatan\nArin,"baris\nloro"\nBudi,apik\n')
    (td / "dhata_uji.jowo").write_text(f'''nganggo dhata
iki j = dhata.waca_json("{td}/masukan.json")
nulis dhata.akeh_baris(j), dhata.akeh_kolom(j), dhata.gunggung(j, "jam"), dhata.kothak(j, 1, "catatan")
iki c = dhata.waca_csv("{td}/aneh.csv")
nulis dhata.akeh_baris(c), dhata.jeneng_kolom(c, 1)
nulis dhata.kothak(c, 0, "catatan")
iki rusak = dhata.saka_csv("a,b\\n1\\n")
nulis dhata.bener(rusak)
nulis dhata.galat(rusak)
''')
    out = jalan(kompile(td / "dhata_uji.jowo", td / "dhata_bin"))
    cek("JSON array objek", "2 3 5.5 a,b" in out, out)
    cek("CSV newline dalam kutip", "2 catatan" in out and "baris\nloro" in out, out)
    cek("CSV ragged galat", "\nfalse\n" in out, out)


def probe(jalur):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format",
                        "-of", "json", str(jalur)], text=True, capture_output=True)
    return json.loads(r.stdout)


def ukuran(jalur):
    s = next(s for s in probe(jalur)["streams"] if s["codec_type"] == "video")
    return s["width"], s["height"]


def durasi(jalur):
    return float(probe(jalur)["format"]["duration"])


def uji_gambar_swara(td):
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        print("LEWATI gambar_swara: ffmpeg/ffprobe ora ana")
        return
    saka, tujuan = td / "masukan", td / "keluaran"
    saka.mkdir()
    def ff(*args):
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", *args], check=True)
    ff("-f", "lavfi", "-i", "testsrc2=size=160x120:rate=1", "-frames:v", "1", str(saka / "foto.png"))
    ff("-f", "lavfi", "-i", "testsrc2=size=160x120:rate=1", "-frames:v", "1", str(saka / "foto.jpg"))
    ff("-f", "lavfi", "-i", "sine=frequency=440:duration=2", str(saka / "swara.wav"))
    ff("-f", "lavfi", "-i", "testsrc2=size=160x120:rate=10:duration=2",
       "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(saka / "video.mp4"))
    out = jalan(kompile(ROOT / "uji/fixtures/contoh-lama/olah_media/utama.jowo", td / "gambar_swara_bin"),
                {"MEDIA_SAKA": str(saka), "MEDIA_DADI": str(tujuan)}, timeout=120)
    cek("katrangan gambar", "Rupane foto: gambar" in out and "Ukuran foto: 160 x 120" in out, out)
    cek("gambar_swara rampung", "Gambar lan swara rampung" in out, out)
    cek("resize PNG", ukuran(tujuan / "foto-cilik.png") == (80, 60))
    cek("resize JPEG", ukuran(tujuan / "foto-cilik.jpg") == (64, 48))
    cek("crop", ukuran(tujuan / "foto-potong.png") == (50, 40))
    cek("grayscale ada", (tujuan / "foto-ireng.png").stat().st_size > 0)
    cek("putar 90", ukuran(tujuan / "foto-puter.png") == (120, 160))
    cek("konversi WebP", ukuran(tujuan / "foto.webp") == (160, 120))
    cek("potong audio", abs(durasi(tujuan / "swara-potong.wav") - 1) < 0.15,
        durasi(tujuan / "swara-potong.wav"))
    cek("potong video", abs(durasi(tujuan / "video-potong.mp4") - 1) < 0.25,
        durasi(tujuan / "video-potong.mp4"))
    jenis = [s["codec_type"] for s in probe(tujuan / "swara-video.wav")["streams"]]
    cek("ekstrak audio", jenis == ["audio"], jenis)
    cek("thumbnail", ukuran(tujuan / "sampul.png")[0] == 80, ukuran(tujuan / "sampul.png"))


def uji_pandeleng(td):
    if not shutil.which("xvfb-run"):
        print("LEWATI pandeleng: Xvfb ora ana")
        return
    binari = kompile(ROOT / "uji/gui_uji.jowo", td / "gui_bin")
    csv_jalur = td / "absensi-gui.csv"
    r = subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 1024x768x24", str(binari)],
                       cwd=ROOT, env={**ENV, "ABSENSI_GUI_CSV": str(csv_jalur)},
                       text=True, capture_output=True, timeout=30)
    cek("pandeleng Xvfb metu dhewe", r.returncode == 0, r.stdout + r.stderr)
    cek("pandeleng jendela mapped", "katon: true" in r.stdout, r.stdout)
    cek("pandeleng callback kahanan", "kahanan: Kasimpen: Arin, Cantik" in r.stdout, r.stdout)
    with open(csv_jalur, newline="") as f:
        baris = list(csv.DictReader(f))
    cek("pandeleng simpen CSV", baris == [{"nama": "Arin, Cantik", "jam_lembur": "3.5",
                                     "lembur": "ya"}], baris)
    # Pandeleng ora oleh dikompile silang menyang Android/musl.
    r = subprocess.run([str(JOWO), "--target", "aarch64-unknown-linux-musl",
                        str(ROOT / "uji/fixtures/contoh-lama/gui_absensi/utama.jowo"), "-o", str(td / "x")],
                       cwd=ROOT, env=ENV, text=True, capture_output=True)
    cek("pandeleng target ARM64 ditolak", r.returncode != 0 and "ora didhukung" in r.stderr, r.stderr)


def main():
    with tempfile.TemporaryDirectory() as t:
        td = Path(t)
        uji_modul(td)
        uji_dhata(td)
        uji_gambar_swara(td)
        uji_pandeleng(td)
    print("KABEH LULUS")


if __name__ == "__main__":
    main()
