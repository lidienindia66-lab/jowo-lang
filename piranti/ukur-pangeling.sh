#!/usr/bin/env bash
# Ukur RAM Browser Jowo tanpa sudo: RSS + PSS saben proses
# (UI, WebKitWebProcess, WebKitNetworkProcess, lan anak liyane),
# sadurunge, saben 5 dhetik nalika jalan, lan sawise ditutup.
#
#   bash piranti/ukur-pangeling.sh
#   bash piranti/ukur-pangeling.sh 'https://www.youtube.com/'
#
# Bukaken kaca/video sing arep diukur, enteni paling ora 30 dhetik,
# banjur tutupen jendhela. Asil: ukur-pangeling.log.
# PSS iku angka sing adil: RSS total ngetung pustaka bareng bola-bali.
set -u
LOG="${UKUR_PANGELING_LOG:-ukur-pangeling.log}"
# BROWSER_WOJO_BIN mung alias kompatibilitas Wojo v0.1.x.
BIN="${BROWSER_JOWO_BIN:-${BROWSER_WOJO_BIN:-./browser_jowo}}"
URL="${1:-}"
: > "$LOG" || exit 1
catat() { printf '%s\n' "$*" | tee -a "$LOG"; }
ram_sistem() {
  catat "--- RAM sistem ($1) ---"
  grep -E '^(MemTotal|MemAvailable|MemFree|SwapTotal|SwapFree|Cached):' /proc/meminfo | tee -a "$LOG"
}
anak_turun() { # kabeh pid ing wit $1, saka /proc
  local oyot="$1" d pid ppid
  printf '%s\n' "$oyot"
  for d in /proc/[0-9]*; do
    pid="${d#/proc/}"
    ppid=$(awk '{print $4}' "$d/stat" 2>/dev/null) || continue
    [ "$ppid" = "$oyot" ] && anak_turun "$pid"
  done
}
sampel() {
  local total_rss=0 total_pss=0 pid jeneng rss pss
  catat "--- sampel $(date +%H:%M:%S) ---"
  for pid in $(anak_turun "$PID" | sort -u); do
    [ -r "/proc/$pid/smaps_rollup" ] || continue
    jeneng=$(tr '\0' ' ' < "/proc/$pid/cmdline" 2>/dev/null | sed 's#.*/##; s/ .*//')
    rss=$(awk '/^Rss:/{print $2}' "/proc/$pid/smaps_rollup")
    pss=$(awk '/^Pss:/{print $2}' "/proc/$pid/smaps_rollup")
    [ -n "${rss:-}" ] || continue
    total_rss=$((total_rss + rss)); total_pss=$((total_pss + ${pss:-0}))
    catat "$(printf '%-28s pid %-7s RSS %7.1f MiB  PSS %7.1f MiB' "${jeneng:-?}" "$pid" "$(awk "BEGIN{print $rss/1024}")" "$(awk "BEGIN{print ${pss:-0}/1024}")")"
  done
  catat "$(printf 'TOTAL                                       RSS %7.1f MiB  PSS %7.1f MiB' "$(awk "BEGIN{print $total_rss/1024}")" "$(awk "BEGIN{print $total_pss/1024}")")"
}
[ -x "$BIN" ] || { catat "$BIN ora ana. Gawe dhisik: ./jowo uji/fixtures/contoh-lama/browser_jowo/utama.jowo -o browser_jowo"; exit 1; }
catat "=== Ukur pangeling Browser Jowo ==="
[ -x ./jowo ] && ./jowo --version 2>&1 | tee -a "$LOG"
catat "pangaturan: $(cat "${XDG_CONFIG_HOME:-$HOME/.config}/browser-jowo/pangaturan" 2>/dev/null | grep -E '^pangeling=' || echo 'pangeling durung disimpen (gawan: irit ing proot/CPU)')"
ram_sistem "sadurunge"
if [ -n "$URL" ]; then BROWSER_JOWO_URL="$URL" "$BIN" >>"$LOG" 2>&1 & else "$BIN" >>"$LOG" 2>&1 & fi
PID=$!
trap 'kill "$PID" 2>/dev/null' INT TERM
while kill -0 "$PID" 2>/dev/null; do sleep 5; kill -0 "$PID" 2>/dev/null && sampel; done
wait "$PID"; catat "browser metu: kode $?"
ram_sistem "sawise"
catat "Rampung. Kirimen $LOG."
