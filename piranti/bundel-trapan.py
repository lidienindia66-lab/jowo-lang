#!/usr/bin/env python3
"""Bundler folder aplikasi trapan Jowo (v0.18.0).

Menyatukan binari aplikasi trapan, folder aset lokalnya, dan (untuk
Windows) WebView2Loader.dll + lisensinya menjadi satu folder aplikasi
atau zip yang bisa dipindah. Aset BELUM ditanam ke binari: hasil
bundel adalah folder/zip aplikasi, bukan satu berkas.

Contoh:
  python3 piranti/bundel-trapan.py --binari absensi_desktop \
      --aset uji/fixtures/contoh-lama/absensi_desktop --metu bundel/absensi
  python3 piranti/bundel-trapan.py --binari absensi.exe \
      --aset uji/fixtures/contoh-lama/absensi_desktop --metu bundel/absensi.zip --zip

Aturan keamanan sama dengan runtime trapan: folder aset wajib berisi
index.html, berkas tersembunyi dan symlink yang keluar folder
ditolak, aset tunggal maksimum 32 MiB. Bundler tidak menimpa tujuan
yang sudah berisi tanpa --timpa.
"""
import argparse
import hashlib
import shutil
import sys
import zipfile
from pathlib import Path

WATES_ASET = 32 * 1024 * 1024
TETEP_TANGGAL = (2026, 12, 20, 0, 0, 0)


def gagal(pesen):
    print(f"bundel-trapan: galat: {pesen}", file=sys.stderr)
    return 1


def kumpul_aset(wadhah):
    """Daftar (dalan_relatif, dalan_sumber) aset sah, urut nama."""
    oyod = wadhah.resolve()
    if not (oyod / "index.html").is_file():
        raise ValueError(f"folder aset '{wadhah}' tidak berisi index.html")
    asil = []
    for dalan in sorted(oyod.rglob("*")):
        relatif = dalan.relative_to(oyod)
        if any(bageyan.startswith(".") for bageyan in relatif.parts):
            if dalan.is_file() or dalan.is_symlink():
                raise ValueError(f"berkas tersembunyi ditolak: {relatif}")
            continue
        if dalan.is_symlink():
            tujuan = dalan.resolve()
            if oyod not in tujuan.parents and tujuan != oyod:
                raise ValueError(f"symlink keluar folder aset ditolak: {relatif}")
        if dalan.is_dir():
            continue
        if not dalan.is_file():
            raise ValueError(f"bukan berkas biasa: {relatif}")
        if dalan.stat().st_size > WATES_ASET:
            raise ValueError(f"aset lebih dari 32 MiB ditolak: {relatif}")
        asil.append((relatif.as_posix(), dalan))
    return asil


def main():
    p = argparse.ArgumentParser(description="Bundler folder aplikasi trapan Jowo")
    p.add_argument("--binari", required=True, help="binari aplikasi hasil kompile")
    p.add_argument("--aset", required=True, help="folder aset (wajib index.html)")
    p.add_argument("--metu", required=True, help="folder tujuan, atau berkas .zip dengan --zip")
    p.add_argument("--zip", action="store_true", help="hasil zip, bukan folder")
    p.add_argument("--timpa", action="store_true", help="timpa tujuan yang sudah ada")
    args = p.parse_args()

    binari = Path(args.binari)
    if not binari.is_file():
        return gagal(f"binari '{binari}' tidak ada")
    try:
        aset = kumpul_aset(Path(args.aset))
    except ValueError as e:
        return gagal(str(e))

    # Loader WebView2: wajib ikut di samping .exe Windows bila ada di
    # samping binari sumber; lisensinya tidak boleh dipisahkan.
    pendamping = []
    if binari.suffix.lower() == ".exe":
        for jeneng in ("WebView2Loader.dll", "WebView2Loader-LICENSE.txt",
                       "WebView2Loader-NOTICE.txt"):
            sumber = binari.parent / jeneng
            if sumber.is_file():
                pendamping.append((jeneng, sumber))
        if not any(j == "WebView2Loader.dll" for j, _ in pendamping):
            return gagal("WebView2Loader.dll tidak ada di samping .exe; "
                         "kompile ulang dengan jowo supaya loader resmi "
                         "dan lisensinya tersalin, jangan pisahkan dari .exe")

    berkas = [(binari.name, binari)] + pendamping + aset
    jeneng_kabeh = [j for j, _ in berkas]
    if len(set(jeneng_kabeh)) != len(jeneng_kabeh):
        return gagal("nama berkas bentrok antara binari/loader dan aset")

    metu = Path(args.metu)
    if args.zip:
        if metu.exists() and not args.timpa:
            return gagal(f"tujuan '{metu}' sudah ada; pakai --timpa untuk menimpa")
        metu.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(metu, "w", zipfile.ZIP_DEFLATED) as z:
            for jeneng, sumber in berkas:
                info = zipfile.ZipInfo(jeneng, TETEP_TANGGAL)
                info.external_attr = (0o755 if jeneng == binari.name else 0o644) << 16
                z.writestr(info, sumber.read_bytes())
    else:
        if metu.exists() and any(metu.iterdir()) and not args.timpa:
            return gagal(f"folder tujuan '{metu}' sudah berisi; pakai --timpa untuk menimpa")
        metu.mkdir(parents=True, exist_ok=True)
        for jeneng, sumber in berkas:
            tujuan = metu / jeneng
            tujuan.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(sumber, tujuan)
            tujuan.chmod(0o755 if jeneng == binari.name else 0o644)

    total = sum(s.stat().st_size for _, s in berkas)
    print(f"bundel-trapan: {len(berkas)} berkas, {total} byte aset+binari -> {metu}")
    print("Catatan: aset folder di samping binari, belum ditanam ke binari; "
          "jangan pisahkan isi bundel ini.")
    if args.zip:
        cap = hashlib.sha256(metu.read_bytes()).hexdigest()
        print(f"SHA-256 {cap}  {metu.name} ({metu.stat().st_size} byte)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
