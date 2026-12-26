#!/bin/sh
# Backup Conto Laras (SQLite): salinan konsisten lewat perintah
# .backup sqlite3 bila ada, selain itu salin berkas saat server
# berhenti. BELUM terverifikasi di VPS sungguhan.
# Pakai: sh deploy/backup-contoh.sh /var/lib/contoh-laras/laras.db /var/backups/contoh-laras
set -eu
DB="${1:-laras.db}"
TUJUAN="${2:-backup}"
mkdir -p "$TUJUAN"
CAP="$(date +%Y%m%d-%H%M%S)"
if command -v sqlite3 >/dev/null 2>&1; then
    sqlite3 "$DB" ".backup '$TUJUAN/laras-$CAP.db'"
else
    echo "sqlite3 tidak ada: hentikan server+worker dulu, lalu salin manual $DB" >&2
    exit 1
fi
# Folder unggahan ikut dibackup bila ada di samping proyek.
if [ -d simpen ]; then
    tar -czf "$TUJUAN/simpen-$CAP.tar.gz" simpen
fi
echo "backup selesai: $TUJUAN/laras-$CAP.db"
# Restore: hentikan server+worker, salin berkas backup menjadi
# db di laras.konfig, pulihkan simpen/, jalankan migrasi, nyalakan lagi.
# PostgreSQL: gunakan pg_dump/pg_restore dari server basis data.
