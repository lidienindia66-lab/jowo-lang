#!/bin/sh
# Peluncur Arsip Jowo untuk ikon Desktop dan menu aplikasi.
#
# Arsip Jowo adalah aplikasi baris perintah, jadi ikonnya
# membuka terminal (Terminal=true di berkas .desktop) yang
# menjalankan peluncur ini. Tanpa argumen, bantuan perintah
# ditampilkan lalu terminal menunggu Enter supaya jendelanya
# tidak hilang sebelum sempat dibaca. Setiap peluncuran
# dicatat ke ~/.cache/arsip-jowo/launcher.log.

LOG_DIR="${XDG_CACHE_HOME:-${HOME:-/tmp}/.cache}/arsip-jowo"
if ! mkdir -p "$LOG_DIR" 2>/dev/null; then
    LOG_DIR="/tmp/arsip-jowo"
    mkdir -p "$LOG_DIR" 2>/dev/null || true
fi
LOG="$LOG_DIR/launcher.log"
if ! ( : >> "$LOG" ) 2>/dev/null; then
    LOG_DIR="/tmp/arsip-jowo"
    mkdir -p "$LOG_DIR" 2>/dev/null || true
    LOG="$LOG_DIR/launcher.log"
fi

catat() {
    printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S %z' 2>/dev/null || echo waktu-tidak-diketahui)" "$*" >> "$LOG" 2>/dev/null || true
}

SELF="$0"
case "$SELF" in
    */*) ;;
    *) SELF="$(command -v "$SELF" 2>/dev/null || echo "$SELF")" ;;
esac
if command -v readlink >/dev/null 2>&1; then
    ASLI="$(readlink -f "$SELF" 2>/dev/null || echo "$SELF")"
    [ -n "$ASLI" ] && SELF="$ASLI"
fi
DIR_SELF="$(dirname "$SELF")"
APLIKASI="$DIR_SELF/arsip-jowo"
if [ ! -x "$APLIKASI" ] && [ -n "${HOME:-}" ]; then
    APLIKASI="$HOME/arsip-jowo/arsip-jowo"
fi

catat "=== luncur Arsip Jowo ==="
catat "peluncur=$SELF aplikasi=$APLIKASI argv: $*"

if [ ! -x "$APLIKASI" ]; then
    PESAN="Galat: aplikasi Arsip Jowo tidak ditemukan di $APLIKASI. Pasang ulang dengan pasang-arsip-jowo.sh, lalu coba lagi. Catatan peluncuran ada di $LOG."
    echo "$PESAN"
    catat "GAGAL: aplikasi tidak ditemukan"
    printf 'Tekan Enter untuk menutup... '
    read -r _tunggu || true
    exit 127
fi

if [ "$#" -eq 0 ]; then
    "$APLIKASI" --bantuan
    KODE=$?
    echo ""
    echo "Contoh membuat arsip bersandi dari terminal:"
    echo "  $APLIKASI gawe rahasia.jarsip dokumen --sandi"
    catat "bantuan ditampilkan, kode_keluar=$KODE"
    printf 'Tekan Enter untuk menutup... '
    read -r _tunggu || true
    exit "$KODE"
fi

"$APLIKASI" "$@"
KODE=$?
catat "aplikasi selesai: kode_keluar=$KODE"
exit "$KODE"
