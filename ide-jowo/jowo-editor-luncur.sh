#!/bin/sh
# Peluncur Jowo IDE untuk menu aplikasi (jowo-editor-luncur).
#
# Menu aplikasi meluncurkan editor dengan lingkungan yang jauh
# lebih terbatas daripada terminal: PATH bisa tanpa folder
# perintah pengguna, DISPLAY/XAUTHORITY bisa kosong atau
# menunjuk sesi lama, HOME bisa berbeda dari terminal, dan
# folder kerja bisa "/". Di terminal editor yang sama terbuka
# normal, tetapi dari menu ia bisa mati tanpa jejak karena
# keluaran galatnya tidak punya terminal.
#
# Peluncur ini menormalkan lingkungan seperlunya tanpa
# menimpa nilai sesi yang benar, mencatat setiap peluncuran
# ke ~/.cache/jowo/launcher.log, menjalankan editor
# sungguhan, dan bila editor gagal atau berhenti terlalu
# cepat menampilkan dialog galat bahasa Indonesia yang
# menyebut sebab dan jalur log. Editor tidak boleh hilang
# diam-diam lagi.
#
# Peluncur menemukan editor dari lokasi dirinya sendiri
# (relocatable): di /usr/bin pasangan editornya
# /usr/lib/jowo/editor_jowo, di ~/.local/bin pasangan
# editornya ~/.local/jowo/usr/lib/jowo/editor_jowo. Bila
# keduanya tidak ada, dicari juga pemasangan pengguna lain
# dan /usr/lib/jowo/editor_jowo, supaya launcher sistem yang
# tertinggal tetap menemukan pemasangan pengguna.

# --- Folder log: ~/.cache/jowo/launcher.log bila bisa. ---
LOG_DIR=""
LOG=""
siapke_log() {
    if [ -n "${XDG_CACHE_HOME:-}" ]; then
        LOG_DIR="$XDG_CACHE_HOME/jowo"
    elif [ -n "${HOME:-}" ]; then
        LOG_DIR="$HOME/.cache/jowo"
    else
        LOG_DIR="/tmp/jowo-luncur"
    fi
    if mkdir -p "$LOG_DIR" 2>/dev/null; then
        LOG="$LOG_DIR/launcher.log"
        # Pastikan berkas log benar-benar bisa ditulis; di
        # lingkungan proot izin bisa tampak berhasil padahal
        # tidak. Bila tidak bisa, jatuh ke /tmp supaya jejak
        # peluncuran tetap ada.
        if ! ( : >> "$LOG" ) 2>/dev/null; then
            LOG_DIR="/tmp/jowo-luncur"
            mkdir -p "$LOG_DIR" 2>/dev/null || true
            LOG="$LOG_DIR/launcher.log"
        fi
    else
        LOG_DIR="/tmp/jowo-luncur"
        mkdir -p "$LOG_DIR" 2>/dev/null || true
        LOG="$LOG_DIR/launcher.log"
    fi
}
siapke_log

catat() {
    printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S %z' 2>/dev/null || echo waktu-tidak-diketahui)" "$*" >> "$LOG" 2>/dev/null || true
}

# --- Temukan editor sungguhan dari lokasi peluncur. ---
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

EDITOR=""
coba_editor() {
    if [ -z "$EDITOR" ] && [ -n "$1" ] && [ -x "$1" ] && [ ! -d "$1" ]; then
        EDITOR="$1"
    fi
}
# Layout paket sistem / hasil ekstrak .deb: usr/bin -> usr/lib.
coba_editor "$DIR_SELF/../lib/jowo/editor_jowo"
# Layout pemasangan pengguna: ~/.local/bin -> ~/.local/jowo/usr/lib.
coba_editor "$DIR_SELF/../jowo/usr/lib/jowo/editor_jowo"
# Editor sejajar peluncur (salinan lepas).
coba_editor "$DIR_SELF/editor_jowo"
# Pemasangan pengguna dari HOME sesi ini.
if [ -n "${HOME:-}" ]; then
    coba_editor "$HOME/.local/jowo/usr/lib/jowo/editor_jowo"
fi
# Pemasangan sistem dan pemasangan pengguna lain: HOME sesi
# grafis bisa berbeda dari HOME terminal tempat pemasangan
# dilakukan. Pencarian cadangan ini bisa dimatikan untuk
# pengujian dengan JOWO_LUNCUR_TANPA_CADANGAN=1.
if [ "${JOWO_LUNCUR_TANPA_CADANGAN:-}" != "1" ]; then
    coba_editor "/usr/lib/jowo/editor_jowo"
    for rumah in /root /home/*; do
        [ -d "$rumah" ] || continue
        coba_editor "$rumah/.local/jowo/usr/lib/jowo/editor_jowo"
    done
fi
# Terakhir: perintah jowo-editor di samping peluncur, asal
# bukan peluncur itu sendiri.
if [ -z "$EDITOR" ] && [ -x "$DIR_SELF/jowo-editor" ] && [ "$DIR_SELF/jowo-editor" != "$SELF" ]; then
    EDITOR="$DIR_SELF/jowo-editor"
fi

# Jalur editor dikanonikkan supaya log menyebut jalur bersih
# tanpa unsur ".." dari pencarian relocatable.
if [ -n "$EDITOR" ] && command -v readlink >/dev/null 2>&1; then
    _editor_asli="$(readlink -f "$EDITOR" 2>/dev/null || echo "$EDITOR")"
    [ -n "$_editor_asli" ] && EDITOR="$_editor_asli"
fi

# --- Normalkan lingkungan menu, catat setiap perubahan. ---
catat "=== luncur Jowo IDE ==="
catat "peluncur=$SELF argv: $*"
catat "lingkungan awal: HOME=${HOME:-} DISPLAY=${DISPLAY:-} XAUTHORITY=${XAUTHORITY:-} PATH=${PATH:-} cwd=$(pwd 2>/dev/null) XDG_RUNTIME_DIR=${XDG_RUNTIME_DIR:-} DBUS_SESSION_BUS_ADDRESS=${DBUS_SESSION_BUS_ADDRESS:-} LANG=${LANG:-}"

# HOME kosong: turunkan dari lokasi editor pemasangan
# pengguna (.../.local/jowo/usr/lib/jowo/editor_jowo) atau
# basis data pengguna, supaya konfigurasi dan log editor
# tetap punya rumah.
if [ -z "${HOME:-}" ]; then
    case "$EDITOR" in
        */.local/jowo/usr/lib/jowo/editor_jowo)
            HOME="${EDITOR%/.local/jowo/usr/lib/jowo/editor_jowo}"
            ;;
    esac
    if [ -z "${HOME:-}" ] && command -v getent >/dev/null 2>&1; then
        HOME="$(getent passwd "$(id -u 2>/dev/null)" 2>/dev/null | cut -d: -f6)"
    fi
    if [ -n "${HOME:-}" ]; then
        export HOME
        catat "normalisasi: HOME kosong, diisi $HOME"
        siapke_log
        catat "log diteruskan ke $LOG"
    fi
fi

# PATH dasar: menu sering tanpa ~/.local/bin dan kadang
# tanpa /usr/bin. Nilai sesi yang ada dipertahankan, folder
# dasar hanya ditambahkan bila belum ada.
PATH_AWAL="${PATH:-}"
tambah_path() {
    case ":${PATH:-}:" in
        *":$1:"*) ;;
        *) PATH="${PATH:+$PATH:}$1" ;;
    esac
}
if [ -n "${HOME:-}" ]; then
    tambah_path "$HOME/.local/bin"
fi
tambah_path "/usr/local/bin"
tambah_path "/usr/bin"
tambah_path "/bin"
export PATH
if [ "$PATH" != "$PATH_AWAL" ]; then
    catat "normalisasi: PATH dilengkapi menjadi $PATH"
fi

# DISPLAY: hanya diisi/diubah bila kosong atau menunjuk
# soket X lokal yang tidak ada, sedangkan soket X lain
# benar-benar ada. Nilai sesi yang benar tidak ditimpa.
soket_x_ada() {
    # $1 = nomor tampilan; soket Unix X11 di /tmp/.X11-unix.
    [ -S "/tmp/.X11-unix/X$1" ]
}
nomor_display_lokal() {
    # Cetak nomor untuk DISPLAY lokal bentuk :N atau :N.M;
    # kosong untuk bentuk lain (host jauh dan sebagainya).
    case "$1" in
        :[0-9]*)
            _n="${1#:}"
            _n="${_n%%.*}"
            case "$_n" in
                ''|*[!0-9]*) ;;
                *) printf '%s' "$_n" ;;
            esac
            ;;
    esac
}
daftar_soket_x() {
    for s in /tmp/.X11-unix/X*; do
        [ -S "$s" ] || continue
        printf '%s\n' "${s##*/X}"
    done
}
if [ -z "${DISPLAY:-}" ]; then
    _soket="$(daftar_soket_x | head -n 1)"
    if [ -n "$_soket" ]; then
        DISPLAY=":$_soket"
        export DISPLAY
        catat "normalisasi: DISPLAY kosong, diisi $DISPLAY dari soket X yang ada"
    else
        catat "peringatan: DISPLAY kosong dan tidak ada soket X di /tmp/.X11-unix"
    fi
else
    _nomor="$(nomor_display_lokal "$DISPLAY")"
    if [ -n "$_nomor" ] && ! soket_x_ada "$_nomor"; then
        _daftar="$(daftar_soket_x)"
        _cacah="$(printf '%s\n' "$_daftar" | grep -c . 2>/dev/null || echo 0)"
        if [ "$_cacah" = "1" ]; then
            catat "normalisasi: DISPLAY=$DISPLAY tidak punya soket X, diganti :$_daftar (satu-satunya soket X yang ada)"
            DISPLAY=":$_daftar"
            export DISPLAY
        else
            catat "peringatan: DISPLAY=$DISPLAY tidak punya soket X dan soket X yang ada tidak tunggal; DISPLAY tidak diubah"
        fi
    fi
fi

# XAUTHORITY: isi dari ~/.Xauthority bila kosong, atau
# ganti bila berkas yang ditunjuk tidak ada sedangkan
# ~/.Xauthority ada. Cookie sesi lain di rumah pemasangan
# juga dicoba bila HOME sesi grafis berbeda.
if [ -z "${XAUTHORITY:-}" ] || [ ! -f "${XAUTHORITY:-}" ]; then
    _xauth_baru=""
    if [ -n "${HOME:-}" ] && [ -f "$HOME/.Xauthority" ]; then
        _xauth_baru="$HOME/.Xauthority"
    else
        case "$EDITOR" in
            */.local/jowo/usr/lib/jowo/editor_jowo)
                _rumah_editor="${EDITOR%/.local/jowo/usr/lib/jowo/editor_jowo}"
                if [ -f "$_rumah_editor/.Xauthority" ]; then
                    _xauth_baru="$_rumah_editor/.Xauthority"
                fi
                ;;
        esac
    fi
    if [ -n "$_xauth_baru" ] && [ "$_xauth_baru" != "${XAUTHORITY:-}" ]; then
        catat "normalisasi: XAUTHORITY=${XAUTHORITY:-} diganti $_xauth_baru"
        XAUTHORITY="$_xauth_baru"
        export XAUTHORITY
    fi
fi

# Folder runtime dan bus sesi: hanya diisi bila kosong dan
# jalurnya benar-benar ada.
if [ -z "${XDG_RUNTIME_DIR:-}" ]; then
    _runtime="/run/user/$(id -u 2>/dev/null)"
    if [ -d "$_runtime" ]; then
        XDG_RUNTIME_DIR="$_runtime"
        export XDG_RUNTIME_DIR
        catat "normalisasi: XDG_RUNTIME_DIR kosong, diisi $XDG_RUNTIME_DIR"
    fi
fi
if [ -z "${DBUS_SESSION_BUS_ADDRESS:-}" ] && [ -n "${XDG_RUNTIME_DIR:-}" ] && [ -S "$XDG_RUNTIME_DIR/bus" ]; then
    DBUS_SESSION_BUS_ADDRESS="unix:path=$XDG_RUNTIME_DIR/bus"
    export DBUS_SESSION_BUS_ADDRESS
    catat "normalisasi: DBUS_SESSION_BUS_ADDRESS kosong, diisi $DBUS_SESSION_BUS_ADDRESS"
fi
if [ -z "${LANG:-}" ]; then
    LANG="C.UTF-8"
    export LANG
    catat "normalisasi: LANG kosong, diisi $LANG"
fi

# Folder kerja menu sering "/" atau folder yang sudah
# hilang; editor memakai folder kerja sebagai akar awal,
# jadi pindah ke HOME pada keadaan itu saja. Argumen berkas
# dari menu selalu jalur absolut, jadi ini aman.
CWD_AWAL="$(pwd 2>/dev/null || echo '')"
if [ "$CWD_AWAL" = "/" ] || [ ! -d "$CWD_AWAL" ]; then
    if [ -n "${HOME:-}" ] && [ -d "$HOME" ] && cd "$HOME" 2>/dev/null; then
        catat "normalisasi: cwd $CWD_AWAL diganti HOME $HOME"
    fi
fi

catat "lingkungan akhir: HOME=${HOME:-} DISPLAY=${DISPLAY:-} XAUTHORITY=${XAUTHORITY:-} PATH=$PATH cwd=$(pwd 2>/dev/null) XDG_RUNTIME_DIR=${XDG_RUNTIME_DIR:-} DBUS_SESSION_BUS_ADDRESS=${DBUS_SESSION_BUS_ADDRESS:-} LANG=${LANG:-}"
catat "editor=$EDITOR"

# --- Dialog galat bahasa Indonesia, tidak hilang diam-diam. ---
tampil_dialog_galat() {
    _pesan="$1"
    catat "dialog galat: $_pesan"
    if [ -z "${DISPLAY:-}" ] && [ -z "${WAYLAND_DISPLAY:-}" ]; then
        catat "dialog tidak ditampilkan: DISPLAY dan WAYLAND_DISPLAY kosong; sebab tertulis di log ini"
        return 0
    fi
    if command -v zenity >/dev/null 2>&1; then
        if zenity --error --title="Jowo IDE gagal dibuka" --text="$_pesan" 2>>"$LOG"; then
            catat "dialog galat ditampilkan lewat zenity"
            return 0
        fi
        catat "zenity gagal menampilkan dialog, mencoba cara lain"
    fi
    if command -v kdialog >/dev/null 2>&1; then
        if kdialog --title "Jowo IDE gagal dibuka" --error "$_pesan" 2>>"$LOG"; then
            catat "dialog galat ditampilkan lewat kdialog"
            return 0
        fi
        catat "kdialog gagal menampilkan dialog, mencoba cara lain"
    fi
    if command -v xmessage >/dev/null 2>&1; then
        if xmessage -center "Jowo IDE gagal dibuka. $_pesan" 2>>"$LOG"; then
            catat "dialog galat ditampilkan lewat xmessage"
            return 0
        fi
        catat "xmessage gagal menampilkan dialog"
    fi
    catat "tidak ada alat dialog yang berhasil (zenity/kdialog/xmessage); sebab tertulis di log ini"
}

if [ -z "$EDITOR" ]; then
    SEBAB="Editor Jowo tidak ditemukan. Peluncur ini ada di $SELF, tetapi editor_jowo tidak ada di sampingnya, di ~/.local/jowo, maupun di /usr/lib/jowo. Pasang ulang Jowo, lalu coba lagi. Catatan peluncuran ada di $LOG."
    catat "GAGAL: editor tidak ditemukan"
    tampil_dialog_galat "$SEBAB"
    exit 127
fi

# --- Jalankan editor; keluaran dan kode keluar dicatat. ---
MULAI="$(date +%s 2>/dev/null || echo 0)"
"$EDITOR" "$@" >> "$LOG" 2>&1
KODE=$?
SELESAI="$(date +%s 2>/dev/null || echo 0)"
DURASI=$((SELESAI - MULAI))
catat "editor selesai: kode_keluar=$KODE durasi_detik=$DURASI"

# Gagal berarti kode keluar bukan nol, atau editor berhenti
# terlalu cepat untuk sempat dipakai (jendela gagal dibuat
# atau sambungan layar pedhot sesaat sesudah dibuka, yang
# dulu tampak seperti tidak terjadi apa-apa dari menu).
if [ "$KODE" -ne 0 ] || [ "$DURASI" -lt 3 ]; then
    if [ "$KODE" -ne 0 ]; then
        SEBAB="Jowo IDE berhenti dengan kode keluar $KODE sesudah $DURASI detik."
    else
        SEBAB="Jowo IDE berhenti terlalu cepat, hanya $DURASI detik, jadi jendelanya kemungkinan gagal dibuka."
    fi
    if [ -z "${DISPLAY:-}" ]; then
        SEBAB="$SEBAB DISPLAY kosong dan tidak ada soket X yang bisa dipakai, jadi editor tidak punya layar untuk membuka jendela."
    fi
    SEBAB="$SEBAB Editor yang dijalankan: $EDITOR. Catatan lengkap peluncuran ini, termasuk keluaran galat editor, ada di $LOG. Log startup editor juga ada di ~/.config/jowo/editor-startup.log."
    tampil_dialog_galat "$SEBAB"
fi
exit "$KODE"
