#!/bin/sh
# Peluncur Pemutar Musik Jowo untuk menu aplikasi.
#
# Klik menu tidak punya terminal, jadi keluaran galat
# aplikasi bisa hilang tanpa jejak dan aplikasi tampak
# tidak terjadi apa-apa. Peluncur ini mencatat setiap
# peluncuran ke ~/.cache/pemutar-musik-jowo/launcher.log,
# menjalankan aplikasi sungguhan di sampingnya, dan bila
# aplikasi gagal atau berhenti terlalu cepat menampilkan
# dialog galat bahasa Indonesia yang menyebut sebab dan
# jalur log. Aplikasi tidak boleh hilang diam-diam.

LOG_DIR="${XDG_CACHE_HOME:-${HOME:-/tmp}/.cache}/pemutar-musik-jowo"
if ! mkdir -p "$LOG_DIR" 2>/dev/null; then
    LOG_DIR="/tmp/pemutar-musik-jowo"
    mkdir -p "$LOG_DIR" 2>/dev/null || true
fi
LOG="$LOG_DIR/launcher.log"
if ! ( : >> "$LOG" ) 2>/dev/null; then
    LOG_DIR="/tmp/pemutar-musik-jowo"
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
APLIKASI="$DIR_SELF/pemutar-musik-jowo"
if [ ! -x "$APLIKASI" ] && [ -n "${HOME:-}" ]; then
    APLIKASI="$HOME/pemutar-musik-jowo/pemutar-musik-jowo"
fi

# Lingkungan menu bisa lebih terbatas daripada terminal:
# lengkapi PATH dasar tanpa menimpa nilai sesi, dan isi
# DISPLAY dari soket X yang benar-benar ada bila kosong.
case ":${PATH:-}:" in
    *":/usr/bin:"*) ;;
    *) PATH="${PATH:+$PATH:}/usr/local/bin:/usr/bin:/bin"; export PATH ;;
esac
if [ -z "${DISPLAY:-}" ] && [ -z "${WAYLAND_DISPLAY:-}" ]; then
    for soket in /tmp/.X11-unix/X*; do
        if [ -S "$soket" ]; then
            DISPLAY=":${soket##*/X}"
            export DISPLAY
            break
        fi
    done
fi

catat "=== luncur Pemutar Musik Jowo ==="
catat "peluncur=$SELF aplikasi=$APLIKASI argv: $*"
catat "lingkungan: HOME=${HOME:-} DISPLAY=${DISPLAY:-} WAYLAND_DISPLAY=${WAYLAND_DISPLAY:-} PATH=${PATH:-} cwd=$(pwd 2>/dev/null)"

tampil_dialog_galat() {
    _pesan="$1"
    catat "dialog galat: $_pesan"
    if [ -z "${DISPLAY:-}" ] && [ -z "${WAYLAND_DISPLAY:-}" ]; then
        catat "dialog tidak ditampilkan: DISPLAY dan WAYLAND_DISPLAY kosong; sebab tertulis di log ini"
        return 0
    fi
    if command -v zenity >/dev/null 2>&1; then
        if zenity --error --title="Pemutar Musik Jowo gagal dibuka" --text="$_pesan" 2>>"$LOG"; then
            catat "dialog galat ditampilkan lewat zenity"
            return 0
        fi
    fi
    if command -v kdialog >/dev/null 2>&1; then
        if kdialog --title "Pemutar Musik Jowo gagal dibuka" --error "$_pesan" 2>>"$LOG"; then
            catat "dialog galat ditampilkan lewat kdialog"
            return 0
        fi
    fi
    if command -v xmessage >/dev/null 2>&1; then
        if xmessage -center "Pemutar Musik Jowo gagal dibuka. $_pesan" 2>>"$LOG"; then
            catat "dialog galat ditampilkan lewat xmessage"
            return 0
        fi
    fi
    catat "tidak ada alat dialog yang berhasil (zenity/kdialog/xmessage); sebab tertulis di log ini"
}

if [ ! -x "$APLIKASI" ]; then
    SEBAB="Aplikasi Pemutar Musik Jowo tidak ditemukan di $APLIKASI. Pasang ulang paket pemutar-musik-jowo-v0.45.2-1, lalu coba lagi. Catatan peluncuran ada di $LOG."
    catat "GAGAL: aplikasi tidak ditemukan"
    tampil_dialog_galat "$SEBAB"
    exit 127
fi

MULAI="$(date +%s 2>/dev/null || echo 0)"
"$APLIKASI" "$@" >> "$LOG" 2>&1
KODE=$?
SELESAI="$(date +%s 2>/dev/null || echo 0)"
DURASI=$((SELESAI - MULAI))
catat "aplikasi selesai: kode_keluar=$KODE durasi_detik=$DURASI"

if [ "$KODE" -ne 0 ] || [ "$DURASI" -lt 3 ]; then
    if [ "$KODE" -ne 0 ]; then
        SEBAB="Pemutar Musik Jowo berhenti dengan kode keluar $KODE sesudah $DURASI detik."
    else
        SEBAB="Pemutar Musik Jowo berhenti terlalu cepat, hanya $DURASI detik, jadi jendelanya kemungkinan gagal dibuka."
    fi
    if [ -z "${DISPLAY:-}" ] && [ -z "${WAYLAND_DISPLAY:-}" ]; then
        SEBAB="$SEBAB DISPLAY dan WAYLAND_DISPLAY kosong, jadi aplikasi tidak punya layar untuk membuka jendela."
    fi
    SEBAB="$SEBAB Aplikasi yang dijalankan: $APLIKASI. Catatan lengkap peluncuran ini, termasuk keluaran galat aplikasi, ada di $LOG."
    tampil_dialog_galat "$SEBAB"
fi
exit "$KODE"
