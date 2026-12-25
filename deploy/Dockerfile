# Image contoh server publik lanjutan Jowo v0.22.0.
# Belum terverifikasi jalan (docker tidak ada di VM
# pengembangan). Binari disiapkan dulu di konteks build:
#   cd contoh-server-publik-lanjutan
#   jowo utama.jowo -o server-lanjutan --backend=asli
#   docker build -f ../deploy/Dockerfile -t jowo-server-lanjutan .
#   docker run --rm -p 8766:8766 \
#     -e JOWO_SANDI_CONTOH=... -e JOWO_TOTP_RAHASIA=... \
#     -v jowo-data:/data jowo-server-lanjutan
# Basis data bersama di /data (volume) supaya sesi/cache/
# antrean awet melewati restart kontainer. Banyak kontainer
# satu mesin boleh berbagi volume SQLite WAL yang sama;
# beda mesin wajib PostgreSQL (bersama_postgres).

FROM debian:bookworm-slim

# Pustaka sistem yang di-dlopen runtime layanan saat dipakai:
# OpenSSL (TLS/ACME), SQLite (bersama), Argon2id (sandi),
# libpq (PostgreSQL). curl hanya untuk HEALTHCHECK.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      libssl3 libsqlite3-0 libargon2-1 libpq5 ca-certificates curl \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --system --home /data jowo \
 && mkdir -p /app /data \
 && chown jowo:jowo /data

WORKDIR /app
COPY server-lanjutan /app/server-lanjutan
COPY ajeg /app/ajeg
COPY konfig.contoh.txt /app/konfig.txt

# Di dalam kontainer dengar semua antarmuka; pintu publiknya
# tetap proxy/host. db diarahkan ke volume /data.
RUN sed -i 's|^db=.*|db=/data/bersama.db|' /app/konfig.txt \
 && chown -R jowo:jowo /app
USER jowo
ENV JOWO_ALAMAT=0.0.0.0 JOWO_PORT=8766
EXPOSE 8766
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD curl -fsS http://127.0.0.1:8766/sehat || exit 1
ENTRYPOINT ["/app/server-lanjutan"]
