#!/usr/bin/env bash
# Uji pemasangan Pemutar MP3 Jowo v0.45.2-1 tanpa membuka jendela:
# uji diri logika, daftar contoh musik, dan prasyarat.
set -u

TUJUAN="${HOME}/pemutar-mp3-jowo"
BINARI="${TUJUAN}/pemutar-mp3-jowo"
if [ ! -x "${BINARI}" ]; then
    # Skrip juga bisa dijalankan dari folder paket hasil ekstrak.
    DIR_SKRIP="$(cd "$(dirname "$0")" && pwd)"
    case "$(uname -m)" in
        aarch64|arm64) BINARI="${DIR_SKRIP}/bin/pemutar-mp3-jowo-aarch64" ;;
        *) BINARI="${DIR_SKRIP}/bin/pemutar-mp3-jowo-amd64" ;;
    esac
    TUJUAN="${DIR_SKRIP}"
fi
if [ ! -x "${BINARI}" ]; then
    echo "Galat: aplikasi belum terpasang. Jalankan dulu: bash pasang-pemutar-mp3-jowo.sh"
    exit 1
fi
echo "Binari: ${BINARI}"
if [ -x "${TUJUAN}/pemutar-mp3-jowo-luncur" ]; then
    echo "Peluncur menu: ada (${TUJUAN}/pemutar-mp3-jowo-luncur, log di ~/.cache/pemutar-mp3-jowo/launcher.log)"
else
    echo "Peluncur menu: TIDAK ADA. Pasang ulang paket v0.45.2-1 supaya klik menu tidak hilang diam-diam."
fi

FOLDER_UJI="$(mktemp -d)"
trap 'rm -rf "${FOLDER_UJI}"' EXIT
echo ""
echo "== Uji diri logika =="
"${BINARI}" --uji-diri "${FOLDER_UJI}"
KODE_UJI=$?
echo ""
echo "== Daftar contoh musik =="
"${BINARI}" --daftar "${TUJUAN}/contoh-musik"
echo ""
echo "== Prasyarat =="
if command -v ffplay >/dev/null 2>&1; then
    echo "ffplay: ada ($(command -v ffplay))"
elif command -v mpv >/dev/null 2>&1; then
    echo "mpv: ada ($(command -v mpv)), ffplay tidak ada"
else
    echo "Pemutar: TIDAK ADA. Pasang ffmpeg (Ubuntu/Debian: sudo apt install ffmpeg, Fedora: sudo dnf install ffmpeg)."
fi
if [ -x "${TUJUAN}/whisper-cli" ] || command -v whisper-cli >/dev/null 2>&1 || command -v whisper-cpp >/dev/null 2>&1; then
    echo "whisper-cli: ada"
else
    echo "whisper-cli: belum ada (Gawe Lirik belum bisa; memutar lagu tetap bisa)."
fi
if [ -f "${TUJUAN}/model/ggml-tiny.bin" ] || [ -f "${TUJUAN}/model/ggml-base.bin" ]; then
    echo "Model suara: ada di ${TUJUAN}/model"
else
    echo "Model suara: belum ada (tiny sekitar 75 MB; aplikasi akan menanyakan sebelum mengunduh)."
fi
echo ""
if [ "${KODE_UJI}" -eq 0 ]; then
    echo "HASIL UJI: lulus. Buka aplikasi dari menu atau: ${BINARI} ${TUJUAN}/contoh-musik"
else
    echo "HASIL UJI: ada yang gagal, lihat baris GAGAL di atas."
fi
exit "${KODE_UJI}"
