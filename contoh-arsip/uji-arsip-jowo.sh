#!/usr/bin/env bash
# Uji Arsip Jowo yang sudah terpasang: berkas aplikasi,
# pintasan Desktop dan menu (Exec absolut), uji diri, dan
# alur perintah sungguhan (gawe, daftar, bukak, bersandi,
# sandi salah) di folder sementara.
set -u

TUJUAN="${HOME}/arsip-jowo"
APLIKASI="${TUJUAN}/arsip-jowo"
GAGAL=0

cek_berkas() {
    if [ -f "$1" ]; then
        echo "LULUS berkas ada: $1"
    else
        echo "GAGAL berkas tidak ada: $1"
        GAGAL=1
    fi
}

cek_berkas "${APLIKASI}"
cek_berkas "${TUJUAN}/arsip-jowo-luncur"
cek_berkas "${HOME}/.local/share/applications/arsip-jowo.desktop"

DIR_DESKTOP=""
if command -v xdg-user-dir >/dev/null 2>&1; then
    DIR_DESKTOP="$(xdg-user-dir DESKTOP 2>/dev/null || true)"
fi
[ -z "${DIR_DESKTOP}" ] && DIR_DESKTOP="${HOME}/Desktop"
cek_berkas "${DIR_DESKTOP}/arsip-jowo.desktop"

for berkas_desktop in \
    "${HOME}/.local/share/applications/arsip-jowo.desktop" \
    "${DIR_DESKTOP}/arsip-jowo.desktop"; do
    if [ -f "${berkas_desktop}" ]; then
        if grep -qx "Exec=${TUJUAN}/arsip-jowo-luncur" "${berkas_desktop}"; then
            echo "LULUS Exec absolut: ${berkas_desktop}"
        else
            echo "GAGAL Exec tidak absolut ke peluncur: ${berkas_desktop}"
            GAGAL=1
        fi
    fi
done

if [ ! -x "${APLIKASI}" ]; then
    echo "GAGAL binari tidak bisa dijalankan: ${APLIKASI}"
    echo "HASIL: ada uji yang gagal, lihat baris GAGAL di atas."
    exit 1
fi

KERJA="$(mktemp -d)"
trap 'rm -rf "${KERJA}"' EXIT

if "${APLIKASI}" --uji-diri "${KERJA}/folder-uji" | tail -n 1; then
    echo "LULUS uji diri"
else
    echo "GAGAL uji diri"
    GAGAL=1
fi

mkdir -p "${KERJA}/dok/sub"
printf 'isi satu\n' > "${KERJA}/dok/satu.txt"
printf 'isi dua\n' > "${KERJA}/dok/sub/dua.txt"

if "${APLIKASI}" gawe "${KERJA}/polos.jarsip" "${KERJA}/dok" >/dev/null \
    && "${APLIKASI}" daftar "${KERJA}/polos.jarsip" | grep -q "dok/satu.txt" \
    && "${APLIKASI}" bukak "${KERJA}/polos.jarsip" "${KERJA}/hasil" >/dev/null \
    && diff -r "${KERJA}/dok" "${KERJA}/hasil/dok" >/dev/null; then
    echo "LULUS alur gawe, daftar, bukak arsip polos"
else
    echo "GAGAL alur gawe, daftar, bukak arsip polos"
    GAGAL=1
fi

if printf 'sandi-uji-123\nsandi-uji-123\n' | "${APLIKASI}" gawe "${KERJA}/rahasia.jarsip" "${KERJA}/dok" --sandi >/dev/null \
    && ! grep -q "satu" "${KERJA}/rahasia.jarsip" \
    && printf 'sandi-uji-123\n' | "${APLIKASI}" bukak "${KERJA}/rahasia.jarsip" "${KERJA}/hasil2" --sandi >/dev/null \
    && diff -r "${KERJA}/dok" "${KERJA}/hasil2/dok" >/dev/null; then
    echo "LULUS alur arsip bersandi dan nama tidak terbaca"
else
    echo "GAGAL alur arsip bersandi"
    GAGAL=1
fi

if printf 'sandi-kliru-99\n' | "${APLIKASI}" daftar "${KERJA}/rahasia.jarsip" --sandi >/dev/null 2>&1; then
    echo "GAGAL sandi salah seharusnya ditolak"
    GAGAL=1
else
    echo "LULUS sandi salah ditolak"
fi

if [ "${GAGAL}" -eq 0 ]; then
    echo "HASIL: semua uji lulus. Buka dari ikon Desktop atau menu: Arsip Jowo"
else
    echo "HASIL: ada uji yang gagal, lihat baris GAGAL di atas."
fi
exit "${GAGAL}"
