#!/usr/bin/env bash
# Pasang Pemutar Musik Jowo v0.45.2-1.
# Skrip ini mencari berkas paketnya sendiri. Binari hasil
# ekstrak diuji dulu sebelum pemasangan lama ditukar, jadi
# paket rusak tidak merusak pemasangan yang sudah jalan.
# Tidak ada yang dipasang atau diunduh tanpa persetujuan:
# ffmpeg (berisi ffplay) lewat pengelola paket distro
# ditanyakan dulu.
set -u

VERSI="0.45.2-1"
NAMA_PAKET="pemutar-musik-jowo-v${VERSI}.tar.gz"
TUJUAN="${HOME}/pemutar-musik-jowo"

cari_paket() {
    local dir_skrip
    dir_skrip="$(cd "$(dirname "$0")" 2>/dev/null && pwd)"
    for calon in \
        "${dir_skrip}/${NAMA_PAKET}" \
        "${PWD}/${NAMA_PAKET}" \
        "${HOME}/${NAMA_PAKET}" \
        "${HOME}/Downloads/${NAMA_PAKET}" \
        "${HOME}/Unduhan/${NAMA_PAKET}"; do
        if [ -f "${calon}" ]; then
            echo "${calon}"
            return 0
        fi
    done
    return 1
}

tanya() {
    # tanya "pertanyaan" -> 0 bila ya
    local jawab=""
    printf '%s [y/N] ' "$1"
    read -r jawab || return 1
    case "${jawab}" in
        y|Y|ya|Ya|YA) return 0 ;;
        *) return 1 ;;
    esac
}

PAKET="$(cari_paket)" || {
    echo "Galat: berkas ${NAMA_PAKET} tidak ditemukan di samping skrip ini, folder saat ini, home, atau Downloads."
    echo "Letakkan skrip ini di folder yang sama dengan berkas paketnya, lalu jalankan lagi."
    exit 1
}
echo "Paket ditemukan: ${PAKET}"

ARSITEKTUR="$(uname -m)"
case "${ARSITEKTUR}" in
    aarch64|arm64) BINARI="pemutar-musik-jowo-aarch64" ;;
    x86_64|amd64) BINARI="pemutar-musik-jowo-amd64" ;;
    *)
        echo "Galat: arsitektur ${ARSITEKTUR} belum ada binarinya di paket ini (tersedia aarch64 dan amd64)."
        echo "Source tetap bisa dikompile sendiri dengan kompiler Jowo v0.45.2."
        exit 1
        ;;
esac

SEMENTARA="$(mktemp -d)"
trap 'rm -rf "${SEMENTARA}"' EXIT
tar -xzf "${PAKET}" -C "${SEMENTARA}" || {
    echo "Galat: paket tidak bisa dibuka. Berkasnya mungkin rusak atau belum terunduh penuh."
    exit 1
}
SUMBER="${SEMENTARA}/pemutar-musik-jowo-v${VERSI}"
if [ ! -f "${SUMBER}/bin/${BINARI}" ]; then
    echo "Galat: binari ${BINARI} tidak ada di dalam paket."
    exit 1
fi
chmod +x "${SUMBER}/bin/${BINARI}" 2>/dev/null || true

# Uji binari hasil ekstrak dulu sebelum menukar pemasangan
# lama: uji diri logika dan daftar contoh musik tanpa
# membuka jendela. Bila gagal, pemasangan lama tidak disentuh.
FOLDER_UJI_PASANG="$(mktemp -d)"
if ! "${SUMBER}/bin/${BINARI}" --uji-diri "${FOLDER_UJI_PASANG}" >/dev/null 2>&1; then
    echo "Galat: binari ${BINARI} dari paket gagal uji diri, jadi pemasangan lama tidak diubah."
    echo "Paketnya mungkin rusak atau belum terunduh penuh; unduh lagi lalu jalankan skrip ini lagi."
    rm -rf "${FOLDER_UJI_PASANG}"
    exit 1
fi
rm -rf "${FOLDER_UJI_PASANG}"
if ! "${SUMBER}/bin/${BINARI}" --daftar "${SUMBER}/contoh-musik" >/dev/null 2>&1; then
    echo "Galat: binari ${BINARI} dari paket gagal membaca contoh musik, jadi pemasangan lama tidak diubah."
    exit 1
fi
echo "Binari paket lulus uji diri sebelum dipasang."

# Pasang ke folder tujuan. Folder tampilan dan font trapan
# harus tetap bersama binari, jadi semuanya disalin utuh.
mkdir -p "${TUJUAN}/tampilan" "${TUJUAN}/pustaka/trapan/font" \
    "${TUJUAN}/contoh-musik" "${TUJUAN}/src"
cp "${SUMBER}/bin/${BINARI}" "${TUJUAN}/pemutar-musik-jowo"
chmod +x "${TUJUAN}/pemutar-musik-jowo" 2>/dev/null || true
cp "${SUMBER}/tampilan/index.html" "${SUMBER}/tampilan/gaya.css" "${TUJUAN}/tampilan/"
cp "${SUMBER}/pustaka/trapan/font/"* "${TUJUAN}/pustaka/trapan/font/"
cp "${SUMBER}/README.md" "${SUMBER}/inti.jowo" "${TUJUAN}/"
cp "${SUMBER}/src/logika.jowo" "${TUJUAN}/src/"
cp "${SUMBER}/contoh-musik/"* "${TUJUAN}/contoh-musik/" 2>/dev/null || true
cp "${SUMBER}/pasang-pemutar-musik-jowo.sh" "${SUMBER}/uji-pemutar-musik-jowo.sh" "${TUJUAN}/" 2>/dev/null || true
cp "${SUMBER}/pemutar-musik-jowo-luncur.sh" "${TUJUAN}/pemutar-musik-jowo-luncur"
chmod +x "${TUJUAN}/pemutar-musik-jowo-luncur" 2>/dev/null || true
echo "Aplikasi terpasang di ${TUJUAN}"

# Pintasan menu aplikasi lewat peluncur, supaya kegagalan
# membuka jendela tercatat di log dan ditampilkan sebagai
# dialog galat, tidak hilang diam-diam.
mkdir -p "${HOME}/.local/share/applications"
cat > "${HOME}/.local/share/applications/pemutar-musik-jowo.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Pemutar Musik Jowo
Comment=Pemutar lagu dan lirik .lrc
Exec=${TUJUAN}/pemutar-musik-jowo-luncur
Icon=audio-x-generic
Terminal=false
Categories=AudioVideo;Audio;Player;
EOF
echo "Pintasan menu dibuat: Pemutar Musik Jowo"

# Prasyarat pemutar suara: ffplay (paket ffmpeg) atau mpv.
# Jendela aplikasi sendiri tidak butuh GTK/WebKit, hanya
# layar X11/Wayland dari desktop yang sudah berjalan.
if ! command -v ffplay >/dev/null 2>&1 && ! command -v mpv >/dev/null 2>&1; then
    echo "Prasyarat yang belum ada: ffplay atau mpv untuk memutar suara."
    echo "Paket ffmpeg berisi ffplay dan ffprobe (ffprobe untuk membaca durasi lagu)."
    if command -v apt-get >/dev/null 2>&1; then
        if tanya "Pasang ffmpeg sekarang dengan sudo apt install ffmpeg?"; then
            sudo apt-get update && sudo apt-get install -y ffmpeg || \
                echo "Pemasangan ffmpeg gagal; pasang sendiri lalu buka lagi aplikasinya."
        else
            echo "Baik, ffmpeg tidak dipasang. Aplikasi tetap bisa dibuka, tetapi lagu belum bisa diputar."
        fi
    elif command -v dnf >/dev/null 2>&1; then
        if tanya "Pasang ffmpeg sekarang dengan sudo dnf install ffmpeg?"; then
            sudo dnf install -y ffmpeg || \
                echo "Pemasangan ffmpeg gagal; pasang sendiri lalu buka lagi aplikasinya."
        else
            echo "Baik, ffmpeg tidak dipasang. Aplikasi tetap bisa dibuka, tetapi lagu belum bisa diputar."
        fi
    else
        echo "Pasang ffmpeg lewat pengelola paket distromu, lalu buka lagi aplikasinya."
    fi
fi

echo ""
echo "Selesai. Buka dari menu aplikasi: Pemutar Musik Jowo"
echo "Atau dari terminal: ${TUJUAN}/pemutar-musik-jowo-luncur"
echo "Contoh musik ada di ${TUJUAN}/contoh-musik"
