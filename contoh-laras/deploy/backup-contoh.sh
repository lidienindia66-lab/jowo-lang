#!/bin/sh
# Backup Conto Laras (Pedaringan): salin berkas .pdn nalika
# server+worker mandheg, supaya salinan konsisten. WAL
# (-wal) uga disalin yen ana lan ora kosong.
# Pakai: sh deploy/backup-contoh.sh /var/lib/contoh-laras/laras.pdn /var/backups/contoh-laras
set -eu
DB="${1:-laras.pdn}"
TUJUAN="${2:-backup}"
case "$DB" in
  *.pdn) ;;
  *) echo "berkas kudu Pedaringan .pdn: $DB" >&2; exit 1 ;;
esac
[ -f "$DB" ] || { echo "berkas ora ana: $DB" >&2; exit 1; }
mkdir -p "$TUJUAN"
CAP="$(date +%Y%m%d-%H%M%S)"
cp "$DB" "$TUJUAN/laras-$CAP.pdn"
if [ -s "$DB-wal" ]; then
    cp "$DB-wal" "$TUJUAN/laras-$CAP.pdn-wal"
fi
if [ -d simpen ]; then
    tar -czf "$TUJUAN/simpen-$CAP.tar.gz" simpen
fi
echo "backup selesai: $TUJUAN/laras-$CAP.pdn"
# Restore: hentikan server+worker, salin berkas backup menjadi
# db ing laras.konfig, pulihkan simpen/, jalankan migrasi, nyalakan lagi.
