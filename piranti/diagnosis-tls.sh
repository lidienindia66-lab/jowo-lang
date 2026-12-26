#!/usr/bin/env bash
# Diagnosis TLS Browser Jowo ing Ubuntu/Debian (Andronix/proot utawa desktop).
# Tanpa sudo, ora masang lan ora ngowahi apa-apa. Jalanake saka folder
# jowo-aarch64:  bash piranti/diagnosis-tls.sh
# Kabeh asil menyang terminal lan diagnosis-tls.log ing folder saiki.
# Sandi ing alamat proxy ditutupi sadurunge dicathet.
set -u
LOG="diagnosis-tls.log"
: > "$LOG"
catat() { printf '%s\n' "$*" | tee -a "$LOG"; }
lakokake() {
  catat ""
  catat "\$ $*"
  "$@" 2>&1 | head -n 25 | tee -a "$LOG"
  catat "[metu: ${PIPESTATUS[0]}]"
}
tutupi() { sed -E 's#(://)[^/@[:space:]]+@#\1***@#g'; }

catat "=== Diagnosis TLS Browser Jowo ==="
lakokake date -Is
lakokake date -u -Is
lakokake uname -a
[ -x ./jowo ] && lakokake ./jowo --version
catat "HOME=${HOME:-} XDG_DATA_HOME=${XDG_DATA_HOME:-} XDG_CACHE_HOME=${XDG_CACHE_HOME:-}"
catat "--- env proxy/SSL/GIO (sandi ditutupi) ---"
env | grep -iE '^(http|https|all|no)_proxy=|^(SSL_CERT|GIO_|GTLS|GNUTLS|P11_|WEBKIT_|JOWO_)' \
  | tutupi | tee -a "$LOG" || true

catat ""
catat "--- paket ---"
dpkg-query -W -f='${Package} ${Version} ${Status}\n' \
  ca-certificates glib-networking p11-kit p11-kit-modules libgnutls30t64 \
  libgnutls30 libwebkit2gtk-4.1-0 libsoup-3.0-0 2>&1 | tee -a "$LOG"

catat ""
catat "--- bundel CA ---"
ls -l /etc/ssl/certs/ca-certificates.crt /etc/ca-certificates.conf 2>&1 | tee -a "$LOG"
if [ -r /etc/ssl/certs/ca-certificates.crt ]; then
  catat "cacah sertifikat ing bundel: $(grep -c 'BEGIN CERTIFICATE' /etc/ssl/certs/ca-certificates.crt)"
fi
catat "symlink ing /etc/ssl/certs: $(find /etc/ssl/certs -maxdepth 1 -type l 2>/dev/null | wc -l)"
command -v trust >/dev/null && catat "trust list --filter=ca-anchors: $(trust list --filter=ca-anchors 2>/dev/null | grep -c '^pkcs11:')"
command -v p11-kit >/dev/null && lakokake p11-kit list-modules
ls /usr/lib/*/gio/modules/ /usr/lib/gio/modules/ 2>/dev/null | tee -a "$LOG"

# curl iku OpenSSL; WebKit iku libsoup/GIO/GnuTLS. Mula kalorone diuji
# yen gnutls-cli ana: curl bisa nanging GnuTLS gagal tegese rantai
# kapercayan GnuTLS/GIO, dudu jaringan lan dudu jowo.
for url in https://example.com/ https://www.youtube.com/; do
  catat ""
  catat "\$ curl -sSI --max-time 15 $url"
  curl -sSI --max-time 15 "$url" 2>&1 | head -n 6 | tee -a "$LOG"
  catat "[curl metu: ${PIPESTATUS[0]}]"
done
if command -v gnutls-cli >/dev/null; then
  for host in example.com www.youtube.com; do
    catat ""
    catat "\$ gnutls-cli -p 443 $host   (GnuTLS, tumpukan sing padha karo WebKit)"
    printf '' | timeout 20 gnutls-cli -p 443 "$host" 2>&1 | grep -iE 'status|trust|certificate|verify|error|handshake' | head -n 10 | tee -a "$LOG"
  done
else
  catat "gnutls-cli ora ana (opsional: sudo apt install gnutls-bin kanggo uji GnuTLS langsung)"
fi

catat ""
catat "=== Cara maca ==="
catat "Tanggal salah            -> dandani jam HP dhisik."
catat "curl lan GnuTLS gagal    -> jaringan/proxy/CA sistem."
catat "curl bisa, GnuTLS gagal  -> GnuTLS/GIO/p11-kit ing proot; coba:"
catat "  sudo apt install --reinstall ca-certificates glib-networking p11-kit-modules"
catat "  sudo update-ca-certificates -f"
catat "curl lan GnuTLS bisa     -> jalanake browser lan cathet pesen persise:"
catat "  BROWSER_JOWO_URL=https://example.com/ ./browser_jowo"
catat "  BROWSER_JOWO_URL=https://www.youtube.com/ ./browser_jowo"
catat "Kirim diagnosis-tls.log lan URL persis sing gagal."
