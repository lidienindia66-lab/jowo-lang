#!/usr/bin/env bash
# Uji Pemutar Musik Jowo yang sudah terpasang, tanpa membuka
# jendela: berkas aplikasi, tampilan, font, uji diri logika,
# daftar contoh musik, dan prasyarat pemutar suara.
set -u

TUJUAN="${HOME}/pemutar-musik-jowo"
GAGAL=0

cek_berkas() {
    if [ -f "$1" ]; then
        echo "LULUS berkas ada: $1"
    else
        echo "GAGAL berkas tidak ada: $1"
        GAGAL=1
    fi
}

cek_berkas "${TUJUAN}/pemutar-musik-jowo"
cek_berkas "${TUJUAN}/pemutar-musik-jowo-luncur"
cek_berkas "${TUJUAN}/tampilan/index.html"
cek_berkas "${TUJUAN}/tampilan/gaya.css"
cek_berkas "${TUJUAN}/pustaka/trapan/font/DejaVuSans-Jowo.ttf"
cek_berkas "${HOME}/.local/share/applications/pemutar-musik-jowo.desktop"

if [ -x "${TUJUAN}/pemutar-musik-jowo" ]; then
    FOLDER_UJI="$(mktemp -d)"
    if "${TUJUAN}/pemutar-musik-jowo" --uji-diri "${FOLDER_UJI}" | tail -n 1; then
        echo "LULUS uji diri logika"
    else
        echo "GAGAL uji diri logika"
        GAGAL=1
    fi
    rm -rf "${FOLDER_UJI}"
    echo "Daftar contoh musik:"
    if "${TUJUAN}/pemutar-musik-jowo" --daftar "${TUJUAN}/contoh-musik"; then
        echo "LULUS daftar contoh musik"
    else
        echo "GAGAL daftar contoh musik"
        GAGAL=1
    fi
else
    echo "GAGAL binari tidak bisa dijalankan: ${TUJUAN}/pemutar-musik-jowo"
    GAGAL=1
fi

if command -v ffplay >/dev/null 2>&1; then
    echo "LULUS pemutar suara: ffplay ($(command -v ffplay))"
elif command -v mpv >/dev/null 2>&1; then
    echo "LULUS pemutar suara: mpv ($(command -v mpv))"
else
    echo "GAGAL pemutar suara: ffplay dan mpv tidak ditemukan."
    echo "Pasang ffmpeg (Ubuntu/Debian: sudo apt install ffmpeg, Fedora: sudo dnf install ffmpeg)."
    GAGAL=1
fi

if command -v ffprobe >/dev/null 2>&1; then
    echo "LULUS pembaca durasi: ffprobe"
else
    echo "CATATAN ffprobe tidak ditemukan; durasi lagu tidak tampil dan garis posisi tidak bisa dilompati."
fi

if [ -n "${DISPLAY:-}" ] || [ -n "${WAYLAND_DISPLAY:-}" ]; then
    echo "LULUS layar desktop terdeteksi (DISPLAY=${DISPLAY:-} WAYLAND_DISPLAY=${WAYLAND_DISPLAY:-})"
else
    echo "CATATAN DISPLAY dan WAYLAND_DISPLAY kosong di terminal ini; jendela butuh desktop/X server berjalan."
fi

if [ "${GAGAL}" -eq 0 ]; then
    echo "HASIL: semua uji lulus. Buka dari menu aplikasi: Pemutar Musik Jowo"
else
    echo "HASIL: ada uji yang gagal, lihat baris GAGAL di atas."
fi
exit "${GAGAL}"
