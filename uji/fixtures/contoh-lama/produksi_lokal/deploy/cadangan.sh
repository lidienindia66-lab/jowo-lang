#!/bin/sh
# Cadangan contoh v0.23.0. Tidak memasang apa pun, tidak menghapus
# cadangan lama (retensi keputusan operator), dan tidak mencetak
# rahasia. Cadangan yang belum pernah diuji pulih bukan cadangan —
# lihat README.md di folder ini.
#
# Pangaturan sakubeng (semua punya bawaan):
#   DATA_JOWO       folder data lokal      (bawaan /var/lib/jowo)
#   CADANGAN_JOWO   folder tujuan          (bawaan /var/backups/jowo)
#   SQLITE_JOWO     berkas SQLite bila ada (bawaan $DATA_JOWO/layanan.db)
#   PGDATABASE      bila diisi, pg_dump dijalankan; sambungan dari
#                   PGHOST/PGPORT/PGUSER/PGDATABASE dan sandi dari
#                   ~/.pgpass berizin 0600 — bukan dari argumen baris
#                   perintah, yang terlihat proses lain.
set -eu

# Jeneng *_WOJO mung alias kompatibilitas Wojo v0.1.x. Yen durung ana
# folder data Jowo nanging folder data Wojo lawas ana, cadhangake sing
# lawas iku; aja nggawe kesan data wis dicadhangake saka folder kosong.
DATA_JOWO=${DATA_JOWO:-${DATA_WOJO:-}}
if [ -z "$DATA_JOWO" ]; then
    if [ -d /var/lib/jowo ] || [ ! -d /var/lib/wojo ]; then
        DATA_JOWO=/var/lib/jowo
    else
        DATA_JOWO=/var/lib/wojo
    fi
fi
CADANGAN_JOWO=${CADANGAN_JOWO:-${CADANGAN_WOJO:-/var/backups/jowo}}
SQLITE_JOWO=${SQLITE_JOWO:-${SQLITE_WOJO:-$DATA_JOWO/layanan.db}}
TANDHA=$(date +%Y%m%d-%H%M%S)
TUJUAN="$CADANGAN_JOWO/$TANDHA"
mkdir -p "$TUJUAN"
chmod 0700 "$CADANGAN_JOWO" "$TUJUAN"

# Data berkas lokal (catatan.txt, unggahan/). Folder sauntara/ adalah
# berkas sementara unggahan yang sedang jalan: sengaja tidak ikut.
# Aplikasi yang sedang jalan bisa menambah catatan di tengah tar;
# untuk salinan yang persis, hentikan dulu (systemctl stop = SIGTERM,
# mandheg rapi) atau terima cadangan "kira-kira saat itu" ini.
if [ -d "$DATA_JOWO" ]; then
    tar --exclude='./sauntara' -C "$DATA_JOWO" -czf "$TUJUAN/data-lokal.tar.gz" .
    echo "data lokal: $TUJUAN/data-lokal.tar.gz"
fi

# SQLite: .backup konsisten walau aplikasi jalan; menyalin berkas .db
# mentah di tengah tulis tidak. Berkas tar di atas bisa memuat salinan
# .db yang tidak konsisten — yang dipakai pulih adalah yang ini.
if [ -f "$SQLITE_JOWO" ]; then
    if command -v sqlite3 >/dev/null 2>&1; then
        sqlite3 "$SQLITE_JOWO" ".backup '$TUJUAN/sqlite.db'"
        echo "sqlite: $TUJUAN/sqlite.db"
    else
        echo "LEWATI sqlite: alat sqlite3 tidak ada" >&2
    fi
fi

# PostgreSQL: format custom, bisa pg_restore selektif. Tanpa
# PGDATABASE bagian ini dilewati, bukan gagal.
if [ -n "${PGDATABASE:-}" ]; then
    pg_dump --format=custom --no-owner --file="$TUJUAN/postgres.dump"
    echo "postgres: $TUJUAN/postgres.dump"
fi

echo "Cadangan selesai: $TUJUAN"
