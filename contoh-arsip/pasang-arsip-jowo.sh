#!/usr/bin/env bash
# Pasang Arsip Jowo dari source di folder skrip ini.
#
# Skrip mencari berkasnya sendiri dan kompiler jowo (di PATH,
# di samping skrip, atau di home). Aplikasi dikompile dan
# diuji diri dulu di folder sementara; pemasangan lama hanya
# ditukar sesudah uji lulus, jadi kompile yang gagal tidak
# merusak pemasangan yang sudah jalan.
#
# Hasil pasang: ~/arsip-jowo/arsip-jowo, ikon Arsip Jowo di
# Desktop dan di menu aplikasi (Exec absolut ke peluncur,
# Terminal=true karena ini aplikasi baris perintah).
set -u

TUJUAN="${HOME}/arsip-jowo"
DIR_SKrip="$(cd "$(dirname "$0")" 2>/dev/null && pwd)"

if [ -z "${DIR_SKrip}" ] || [ ! -f "${DIR_SKrip}/inti.jowo" ]; then
    echo "Galat: inti.jowo tidak ditemukan di samping skrip ini."
    echo "Jalankan skrip dari folder contoh-arsip yang utuh."
    exit 1
fi

cari_jowo() {
    if command -v jowo >/dev/null 2>&1; then
        command -v jowo
        return 0
    fi
    for calon in \
        "${DIR_SKrip}/jowo" \
        "${PWD}/jowo" \
        "${HOME}/jowo" \
        "${HOME}/.local/bin/jowo" \
        "${HOME}/jowo-lang/jowo"; do
        if [ -x "${calon}" ]; then
            echo "${calon}"
            return 0
        fi
    done
    return 1
}

JOWO="$(cari_jowo)" || {
    echo "Galat: kompiler jowo tidak ditemukan di PATH, samping skrip, atau home."
    echo "Pasang Jowo dulu (folder pustaka/ wajib tetap di samping binari jowo), lalu jalankan skrip ini lagi."
    exit 1
}
echo "Kompiler Jowo: ${JOWO}"
"${JOWO}" --version 2>/dev/null || true

SEMENTARA="$(mktemp -d)"
trap 'rm -rf "${SEMENTARA}"' EXIT

echo "Mengompile inti.jowo..."
if ! "${JOWO}" "${DIR_SKrip}/inti.jowo" -o "${SEMENTARA}/arsip-jowo"; then
    echo "Galat: kompile gagal. Arsip Jowo butuh kompiler Jowo yang sudah punya modul zstd dan layanan."
    echo "Pemasangan lama tidak diubah."
    exit 1
fi
chmod +x "${SEMENTARA}/arsip-jowo" 2>/dev/null || true

echo "Menguji binari hasil kompile sebelum dipasang..."
if ! "${SEMENTARA}/arsip-jowo" --uji-diri "${SEMENTARA}/folder-uji" | tail -n 1; then
    echo "Galat: binari hasil kompile gagal uji diri, jadi pemasangan lama tidak diubah."
    exit 1
fi

mkdir -p "${TUJUAN}"
cp "${SEMENTARA}/arsip-jowo" "${TUJUAN}/arsip-jowo"
chmod +x "${TUJUAN}/arsip-jowo" 2>/dev/null || true
cp "${DIR_SKrip}/inti.jowo" "${DIR_SKrip}/README.md" "${TUJUAN}/"
cp "${DIR_SKrip}/pasang-arsip-jowo.sh" "${DIR_SKrip}/uji-arsip-jowo.sh" "${TUJUAN}/" 2>/dev/null || true
cp "${DIR_SKrip}/arsip-jowo-luncur.sh" "${TUJUAN}/arsip-jowo-luncur"
chmod +x "${TUJUAN}/arsip-jowo-luncur" 2>/dev/null || true
echo "Aplikasi terpasang di ${TUJUAN}"

# Ikon di menu aplikasi dan di Desktop. Exec absolut ke
# peluncur supaya klik ikon tidak bergantung pada PATH sesi
# desktop, dan peluncur mencatat kegagalan ke log.
DIR_DESKTOP=""
if command -v xdg-user-dir >/dev/null 2>&1; then
    DIR_DESKTOP="$(xdg-user-dir DESKTOP 2>/dev/null || true)"
fi
if [ -z "${DIR_DESKTOP}" ]; then
    DIR_DESKTOP="${HOME}/Desktop"
fi
mkdir -p "${HOME}/.local/share/applications" "${DIR_DESKTOP}"

tulis_desktop() {
    cat > "$1" <<EOF
[Desktop Entry]
Type=Application
Name=Arsip Jowo
Comment=Arsip berkas terkompresi zstd, bisa bersandi
Exec=${TUJUAN}/arsip-jowo-luncur
Icon=application-x-archive
Terminal=true
Categories=Utility;Archiving;Compression;
EOF
    chmod +x "$1" 2>/dev/null || true
}

tulis_desktop "${HOME}/.local/share/applications/arsip-jowo.desktop"
echo "Pintasan menu dibuat: Arsip Jowo"
tulis_desktop "${DIR_DESKTOP}/arsip-jowo.desktop"
# GNOME menandai pintasan Desktop belum tepercaya sampai
# pengguna mengizinkannya; tandai tepercaya bila alatnya ada.
if command -v gio >/dev/null 2>&1; then
    gio set "${DIR_DESKTOP}/arsip-jowo.desktop" metadata::trusted true 2>/dev/null || true
fi
echo "Pintasan Desktop dibuat: ${DIR_DESKTOP}/arsip-jowo.desktop"

echo ""
echo "Selesai. Klik ikon Arsip Jowo di Desktop atau menu aplikasi,"
echo "atau dari terminal: ${TUJUAN}/arsip-jowo --bantuan"
