#!/usr/bin/env bash
# Pasang Pemutar MP3 Jowo v0.45.2-1 (perbaikan crash aarch64).
# Skrip ini mencari berkas paketnya sendiri. Tidak ada yang
# dipasang atau diunduh tanpa persetujuan: ffmpeg/GTK3 lewat
# pengelola paket distro, model suara tiny sekitar 75 MB, dan
# pembangunan whisper.cpp semuanya ditanyakan dulu.
set -u

VERSI="0.45.2-1"
NAMA_PAKET="pemutar-mp3-jowo-v${VERSI}.tar.gz"
TUJUAN="${HOME}/pemutar-mp3-jowo"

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
    aarch64|arm64) BINARI="pemutar-mp3-jowo-aarch64" ;;
    x86_64|amd64) BINARI="pemutar-mp3-jowo-amd64" ;;
    *)
        echo "Galat: arsitektur ${ARSITEKTUR} belum ada binarinya di paket ini (tersedia aarch64 dan amd64)."
        echo "Source tetap bisa dikompile sendiri dengan kompiler Jowo v${VERSI}."
        exit 1
        ;;
esac

SEMENTARA="$(mktemp -d)"
trap 'rm -rf "${SEMENTARA}"' EXIT
tar -xzf "${PAKET}" -C "${SEMENTARA}" || {
    echo "Galat: paket tidak bisa dibuka. Berkasnya mungkin rusak atau belum terunduh penuh."
    exit 1
}
SUMBER="${SEMENTARA}/pemutar-mp3-jowo-v${VERSI}"
if [ ! -f "${SUMBER}/bin/${BINARI}" ]; then
    echo "Galat: binari ${BINARI} tidak ada di dalam paket."
    exit 1
fi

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
echo "Binari paket lulus uji diri sebelum dipasang."

# Model dan whisper yang sudah ada dipertahankan saat memasang
# ulang, supaya unduhan 75 MB tidak terulang.
mkdir -p "${TUJUAN}/model" "${TUJUAN}/contoh-musik" "${TUJUAN}/src"
cp "${SUMBER}/bin/${BINARI}" "${TUJUAN}/pemutar-mp3-jowo"
chmod +x "${TUJUAN}/pemutar-mp3-jowo" 2>/dev/null || true
cp "${SUMBER}/README.md" "${SUMBER}/inti.jowo" "${TUJUAN}/"
cp "${SUMBER}/src/logika.jowo" "${TUJUAN}/src/"
cp "${SUMBER}/contoh-musik/"* "${TUJUAN}/contoh-musik/" 2>/dev/null || true
cp "${SUMBER}/pasang-pemutar-mp3-jowo.sh" "${SUMBER}/uji-pemutar-mp3-jowo.sh" "${TUJUAN}/" 2>/dev/null || true
cp "${SUMBER}/pemutar-mp3-jowo-luncur.sh" "${TUJUAN}/pemutar-mp3-jowo-luncur"
chmod +x "${TUJUAN}/pemutar-mp3-jowo-luncur" 2>/dev/null || true
echo "Aplikasi terpasang di ${TUJUAN}"

# Pintasan menu aplikasi.
mkdir -p "${HOME}/.local/share/applications"
cat > "${HOME}/.local/share/applications/pemutar-mp3-jowo.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Pemutar MP3 Jowo
Comment=Pemutar lagu dan lirik .lrc
Exec=${TUJUAN}/pemutar-mp3-jowo-luncur
Icon=audio-x-generic
Terminal=false
Categories=AudioVideo;Audio;Player;
EOF
echo "Pintasan menu dibuat: Pemutar MP3 Jowo"

# Prasyarat pemutar dan jendela.
BUTUH=""
command -v ffplay >/dev/null 2>&1 || command -v mpv >/dev/null 2>&1 || BUTUH="${BUTUH} ffmpeg"
if command -v ldd >/dev/null 2>&1; then
    if ldd "${TUJUAN}/pemutar-mp3-jowo" 2>/dev/null | grep -q "not found"; then
        BUTUH="${BUTUH} gtk3"
    fi
fi
if [ -n "${BUTUH}" ]; then
    echo "Prasyarat yang belum ada:${BUTUH} (ffmpeg berisi ffplay untuk memutar suara, GTK3 untuk jendela)."
    if command -v apt >/dev/null 2>&1; then
        if tanya "Pasang sekarang dengan sudo apt install ffmpeg libgtk-3-0?"; then
            sudo apt install -y ffmpeg libgtk-3-0 || echo "Pemasangan prasyarat gagal; pasang manual lalu jalankan aplikasi lagi."
        fi
    elif command -v dnf >/dev/null 2>&1; then
        if tanya "Pasang sekarang dengan sudo dnf install ffmpeg gtk3?"; then
            sudo dnf install -y ffmpeg gtk3 || echo "Pemasangan prasyarat gagal; pasang manual lalu jalankan aplikasi lagi."
        fi
    else
        echo "Pengelola paket apt/dnf tidak ditemukan. Pasang ffmpeg dan GTK3 dengan cara distromu."
    fi
else
    echo "Prasyarat pemutar dan jendela sudah ada."
fi

# Model suara untuk Gawe Lirik, hanya dengan persetujuan.
if [ -f "${TUJUAN}/model/ggml-tiny.bin" ] || [ -f "${TUJUAN}/model/ggml-base.bin" ]; then
    echo "Model suara sudah ada di ${TUJUAN}/model, tidak diunduh lagi."
elif tanya "Unduh model suara tiny sekitar 75 MB untuk Gawe Lirik sekarang?"; then
    URL_MODEL="https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-tiny.bin"
    if command -v curl >/dev/null 2>&1; then
        curl -L --fail -o "${TUJUAN}/model/ggml-tiny.bin.part" "${URL_MODEL}" \
            && mv "${TUJUAN}/model/ggml-tiny.bin.part" "${TUJUAN}/model/ggml-tiny.bin" \
            && echo "Model tiny terunduh." \
            || echo "Unduhan model gagal; bisa dicoba lagi dari tombol Gawe Lirik di aplikasi."
    elif command -v wget >/dev/null 2>&1; then
        wget -O "${TUJUAN}/model/ggml-tiny.bin.part" "${URL_MODEL}" \
            && mv "${TUJUAN}/model/ggml-tiny.bin.part" "${TUJUAN}/model/ggml-tiny.bin" \
            && echo "Model tiny terunduh." \
            || echo "Unduhan model gagal; bisa dicoba lagi dari tombol Gawe Lirik di aplikasi."
    else
        echo "curl dan wget tidak ada, model tidak bisa diunduh dari skrip ini."
    fi
else
    echo "Model tidak diunduh. Gawe Lirik akan menanyakannya lagi nanti; memutar lagu dan lirik yang sudah ada tetap bisa."
fi

# whisper-cli untuk Gawe Lirik, hanya dengan persetujuan.
if [ -x "${TUJUAN}/whisper-cli" ] || command -v whisper-cli >/dev/null 2>&1 || command -v whisper-cpp >/dev/null 2>&1; then
    echo "whisper-cli sudah ada."
elif tanya "Bangun whisper.cpp dari source sekarang? Butuh git, cmake, g++, internet, dan waktu beberapa menit di HP."; then
    if command -v git >/dev/null 2>&1 && command -v cmake >/dev/null 2>&1 && command -v g++ >/dev/null 2>&1; then
        BANGUN="$(mktemp -d)"
        if git clone --depth 1 https://github.com/ggml-org/whisper.cpp "${BANGUN}/whisper.cpp" \
            && cmake -S "${BANGUN}/whisper.cpp" -B "${BANGUN}/whisper.cpp/build" -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF \
            && cmake --build "${BANGUN}/whisper.cpp/build" -j2 --target whisper-cli; then
            cp "${BANGUN}/whisper.cpp/build/bin/whisper-cli" "${TUJUAN}/whisper-cli"
            chmod +x "${TUJUAN}/whisper-cli" 2>/dev/null || true
            echo "whisper-cli terpasang di ${TUJUAN}/whisper-cli"
        else
            echo "Pembangunan whisper.cpp gagal. Memutar lagu tetap bisa; Gawe Lirik menunggu whisper-cli terpasang."
        fi
        rm -rf "${BANGUN}"
    else
        echo "git, cmake, atau g++ belum ada, jadi whisper.cpp tidak bisa dibangun dari skrip ini."
        echo "Pasang ketiganya lewat pengelola paket distro, lalu jalankan skrip ini lagi."
    fi
else
    echo "whisper-cli tidak dibangun. Gawe Lirik belum bisa dipakai sampai whisper-cli ada; fitur lain tetap jalan."
fi

echo ""
echo "Selesai. Jalankan dari menu aplikasi (Pemutar MP3 Jowo) atau:"
echo "  ${TUJUAN}/pemutar-mp3-jowo-luncur ${TUJUAN}/contoh-musik"
echo "Bila dari menu gagal dibuka, catatannya ada di ~/.cache/pemutar-mp3-jowo/launcher.log"
echo "Uji pemasangan:"
echo "  bash ${TUJUAN}/uji-pemutar-mp3-jowo.sh"
