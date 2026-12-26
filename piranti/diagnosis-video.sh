#!/usr/bin/env bash
# Diagnosis Browser Jowo mati dhewe (force close) nalika muter video,
# ing Ubuntu/Debian ARM64 Andronix/proot utawa desktop.
#
# Tanpa sudo, ora masang lan ora ngowahi paket/setelan apa-apa.
# Jalanake saka folder sing isine ./browser_jowo (lan ./jowo yen ana):
#
#   bash piranti/diagnosis-video.sh --cek-wae
#   bash piranti/diagnosis-video.sh
#   bash piranti/diagnosis-video.sh 'https://www.youtube.com/watch?v=...'
#
# --cek-wae mung nyathet versi/paket/plugin/RAM/env, ORA mbukak GUI.
# Tanpa --cek-wae, browser dijalanke (URL opsional lumantar
# BROWSER_JOWO_URL, padha karo cara biasane) lan stdout+stderr-e
# dicekel kabeh. Muteren videone nganti mati dhewe; yen jendhelane
# isih ana nanging kaca kosong/ireng, tutupen jendhelane supaya
# skrip bisa nulis ringkesan pungkasan.
#
# Kabeh asil menyang terminal lan diagnosis-video.log ing folder saiki
# (berkas lawas ditimpa; ganti nganggo DIAGNOSIS_VIDEO_LOG=... yen
# arep nyimpen sawetara uji). Sandi ing alamat proxy/URL ditutupi
# sadurunge dicathet, kalebu yen metu ing stderr browser.
set -u

LOG="${DIAGNOSIS_VIDEO_LOG:-diagnosis-video.log}"
# Tanpa BROWSER_JOWO_BIN: goleki dhewe jeneng binari sing lumrah.
# BROWSER_WOJO_BIN lan ./browser_wojo mung alias kompatibilitas lawas.
BIN="${BROWSER_JOWO_BIN:-${BROWSER_WOJO_BIN:-}}"
if [ -z "$BIN" ]; then
  for calon in ./browser_jowo ./browser_jowo_debian ./binari/browser_jowo ./browser_wojo; do
    if [ -x "$calon" ]; then BIN="$calon"; break; fi
  done
  BIN="${BIN:-./browser_jowo}"
fi
CEK_WAE=0
URL=""

pituduh() {
  cat <<'PITUDUH'
Cara nganggo:
  bash piranti/diagnosis-video.sh [--cek-wae] [URL]

  --cek-wae   mung versi/paket/plugin/RAM/env; ora mbukak GUI
  URL         opsional, contone 'https://www.youtube.com/watch?v=...'
              (apit nganggo tanda petik supaya & ora dicekel shell)
  --help      pituduh iki

Asil: diagnosis-video.log ing folder saiki
      (utawa $DIAGNOSIS_VIDEO_LOG yen diset). Tanpa sudo.
PITUDUH
}

for arg in "$@"; do
  case "$arg" in
    --cek-wae) CEK_WAE=1 ;;
    --help|-h) pituduh; exit 0 ;;
    -*) printf 'Pilihan ora dikenal: %s\n\n' "$arg" >&2; pituduh >&2; exit 2 ;;
    *)
      if [ -n "$URL" ]; then
        printf 'URL mung oleh siji: %s lan %s\n' "$URL" "$arg" >&2; exit 2
      fi
      URL="$arg" ;;
  esac
done

: > "$LOG" || { printf 'Ora bisa nulis %s\n' "$LOG" >&2; exit 1; }
catat() { printf '%s\n' "$*" | tee -a "$LOG"; }
# Tutupi userinfo ing skema://user:sandi@host, ing proxy tanpa skema
# (http_proxy=user:sandi@host), lan header Authorization yen tau metu.
tutupi() {
  sed -u -E \
    -e 's#(://)[^/@[:space:]]+@#\1***@#g' \
    -e 's#^([A-Za-z_]*[Pp][Rr][Oo][Xx][Yy]=)[^/@[:space:]]+@#\1***@#' \
    -e 's#(Authorization:[[:space:]]*(Basic|Bearer))[[:space:]]+[^[:space:]]+#\1 ***#gI'
}
lakokake() {
  catat ""
  catat "\$ $*"
  "$@" 2>&1 | tutupi | head -n 30 | tee -a "$LOG"
  catat "[metu: ${PIPESTATUS[0]}]"
}
ram() {
  catat "--- RAM ($1) ---"
  grep -E '^(MemTotal|MemAvailable|MemFree|SwapTotal|SwapFree|Cached):' /proc/meminfo 2>/dev/null | tee -a "$LOG"
  [ -r /proc/pressure/memory ] && { catat "/proc/pressure/memory:"; cat /proc/pressure/memory | tee -a "$LOG"; }
  command -v free >/dev/null && free -h 2>&1 | tee -a "$LOG"
}

catat "=== Diagnosis video Browser Jowo ==="
[ "$CEK_WAE" = 1 ] && catat "Mode: --cek-wae (ora mbukak GUI)" || catat "Mode: jalanake $BIN"
lakokake date -Is
lakokake uname -a
catat "folder: $PWD"
catat "CPU: $(nproc 2>/dev/null || echo '?') inti; $(grep -m1 -E '^(model name|Model|Hardware)' /proc/cpuinfo 2>/dev/null || echo 'model ora ketemu ing /proc/cpuinfo')"
catat "TracerPid (dudu 0 = pratandha proot): $(awk '/^TracerPid:/{print $2}' /proc/self/status 2>/dev/null)"
[ -r /etc/os-release ] && grep -E '^(PRETTY_NAME|VERSION_ID)=' /etc/os-release | tee -a "$LOG"
command -v df >/dev/null && df -h . 2>&1 | tee -a "$LOG"

catat ""
catat "--- versi jowo / binari browser ---"
if [ -x ./jowo ]; then lakokake ./jowo --version
elif command -v jowo >/dev/null; then lakokake jowo --version
else catat "jowo ora ketemu (./jowo ora ana, ing PATH uga ora)"; fi
if [ -x "$BIN" ]; then
  ls -l "$BIN" | tee -a "$LOG"
  command -v file >/dev/null && file "$BIN" 2>&1 | tee -a "$LOG"
  if command -v ldd >/dev/null; then
    catat "pustaka sing temenan dimuat $BIN (webkit/gtk/soup/gstreamer):"
    ldd "$BIN" 2>&1 | grep -iE 'webkit|javascriptcore|gtk-3|soup|gstreamer|not found' | tee -a "$LOG" || true
  fi
else
  catat "$BIN ORA ANA utawa ora bisa dieksekusi."
  catat "  Gawe dhisik: ./jowo uji/fixtures/contoh-lama/browser_jowo/utama.jowo -o browser_jowo"
fi

catat ""
catat "--- versi WebKit / GStreamer ---"
# dpkg tetep mangsuli sanajan gstreamer1.0-tools (gst-inspect) ora kepasang.
for paket in libwebkit2gtk-4.1-0 libjavascriptcoregtk-4.1-0 libgstreamer1.0-0; do
  asil="$(dpkg-query -W -f='${Package} ${Version} ${Status}' "$paket" 2>/dev/null)"
  case "$asil" in
    *"install ok installed") catat "${asil% install ok installed}" ;;
    *) catat "$paket: ora kepasang" ;;
  esac
done
command -v pkg-config >/dev/null && catat "pkg-config webkit2gtk-4.1: $(pkg-config --modversion webkit2gtk-4.1 2>/dev/null || echo 'ora ana (paket -dev ora wajib)')"
if command -v gst-inspect-1.0 >/dev/null; then lakokake gst-inspect-1.0 --version
else catat "gst-inspect-1.0 ora ana: paket gstreamer1.0-tools durung kepasang. Iki DURUNG mesthi tegese plugin-e ora ana; delengen dhaptar .so ing ngisor."; fi
catat "bwrap (sandbox WebKit): $(command -v bwrap || echo 'ora ana')"
ls /usr/lib/*/webkit2gtk-4.1/ 2>/dev/null | tee -a "$LOG" || true

catat ""
catat "--- paket ---"
for paket in libwebkit2gtk-4.1-0 libjavascriptcoregtk-4.1-0 libgtk-3-0t64 \
    libgtk-3-0 libsoup-3.0-0 glib-networking libgstreamer1.0-0 \
    libgstreamer-plugins-base1.0-0 gstreamer1.0-plugins-base \
    gstreamer1.0-plugins-good gstreamer1.0-plugins-bad \
    gstreamer1.0-plugins-ugly gstreamer1.0-libav gstreamer1.0-tools \
    gstreamer1.0-gl gstreamer1.0-alsa gstreamer1.0-pulseaudio \
    libgl1-mesa-dri libegl-mesa0 pulseaudio pipewire; do
  asil="$(dpkg-query -W -f='${Package} ${Version} ${Status}' "$paket" 2>/dev/null)"
  case "$asil" in
    *"install ok installed") catat "$asil" ;;
    *) catat "$paket: ORA KEPASANG" ;;
  esac
done

catat ""
catat "--- elemen GStreamer sing penting ---"
catat "Ora kabeh wajib: saben codec cukup siji decoder (tuladhane H.264"
catat "cukup avdec_h264 UTAWA openh264dec). Sing kerep gawe WebKit mati"
catat "yen ora ana: fakevideosink lan webvttenc (kalorone plugins-bad)."
if command -v gst-inspect-1.0 >/dev/null; then
  # Saben klompok: "jeneng-klompok: elemen elemen ..."
  while IFS= read -r baris; do
    catat "[${baris%%:*}]"
    for elemen in ${baris#*:}; do
      if command -v timeout >/dev/null; then timeout 20 gst-inspect-1.0 --exists "$elemen" >/dev/null 2>&1
      else gst-inspect-1.0 --exists "$elemen" >/dev/null 2>&1; fi
      kode=$?
      case "$kode" in
        0)   catat "  ANA        $elemen" ;;
        124) catat "  TIMEOUT    $elemen (gst-inspect ora rampung 20 dhetik)" ;;
        *)   catat "  ORA ANA    $elemen" ;;
      esac
    done
  done <<'ELEMEN'
inti WebKit: playbin decodebin appsrc appsink fakevideosink fakeaudiosink fakesink webvttenc souphttpsrc
demux lan parse: qtdemux matroskademux h264parse aacparse opusparse mpegaudioparse
video: avdec_h264 openh264dec vp9dec avdec_vp9 vp8dec av1dec videoconvert videoscale
audio: avdec_aac fdkaacdec faad opusdec vorbisdec mpg123audiodec audioconvert audioresample volume
swara metu: autoaudiosink pulsesink alsasink
ELEMEN
else
  catat "Tanpa gst-inspect, iki berkas plugin sing ana ing disk (dudu bukti"
  catat "elemen-e bisa dimuat; kanggo mesthekake: sudo apt install gstreamer1.0-tools):"
  for d in /usr/lib/*/gstreamer-1.0 /usr/lib/gstreamer-1.0; do
    [ -d "$d" ] || continue
    catat "$d: $(ls "$d" | wc -l) berkas"
    ls "$d" | grep -E '^libgst(coreelements|playback|app|soup|isomp4|matroska|videoparsersbad|audioparsers|libav|vpx|opus|vorbis|fdkaac|faad|openh264|webvtt|debug|pulseaudio|alsa|autodetect|audioconvert|audioresample|videoconvertscale|deinterlace|subparse)\.so$' \
      | sed 's/^/  /' | tee -a "$LOG" || true
  done
fi

catat ""
catat "--- env render / tampilan / swara ---"
catat "Cathetan: ing proot, runtime masang render CPU dhewe ing njero"
catat "proses browser, mula env ing kene oleh kosong; buktine baris"
catat "'Browser Jowo: render CPU' ing stderr browser ing ngisor."
env | grep -E '^(DISPLAY|WAYLAND_DISPLAY|XDG_SESSION_TYPE|XDG_RUNTIME_DIR|DESKTOP_SESSION|NO_AT_BRIDGE|PULSE_SERVER|SDL_AUDIODRIVER)=|^(GDK|WEBKIT|JOWO|LIBGL|MESA|GST)_' \
  | sort | tutupi | tee -a "$LOG" || true
catat "jeneng env PROOT_* (isine ora dicathet): $(env | cut -d= -f1 | grep '^PROOT_' | tr '\n' ' ')"
catat "--- env proxy (sandi ditutupi) ---"
env | grep -iE '^(http|https|all|no)_proxy=' | tutupi | tee -a "$LOG" || true
if command -v pactl >/dev/null && command -v timeout >/dev/null; then
  lakokake timeout 3 pactl info
fi
catat ""
ram "sadurunge browser"

if [ "$CEK_WAE" = 1 ]; then
  catat ""
  catat "=== Rampung (--cek-wae, GUI ora dibukak) ==="
  catat "Sabanjure: bash piranti/diagnosis-video.sh 'URL-video-sing-mati'"
  catat "Kirim $LOG."
  exit 0
fi

if [ ! -x "$BIN" ]; then
  catat ""
  catat "=== Ora bisa nerusake: $BIN ora ana ==="
  catat "Kirim $LOG, utawa gawe browser-e dhisik banjur baleni."
  exit 1
fi
if [ -z "${DISPLAY:-}" ] && [ -z "${WAYLAND_DISPLAY:-}" ]; then
  catat ""
  catat "PÈNGET: DISPLAY lan WAYLAND_DISPLAY kosong; GTK mesthi gagal"
  catat "mbukak jendhela. Browser tetep dijalanke supaya galat persise kecathet."
fi

catat ""
catat "=== Browser dijalanke ==="
if [ -n "$URL" ]; then
  catat "URL: $(printf '%s' "$URL" | tutupi)"
else
  catat "URL: (ora diwenehi; kaca wiwitan, utawa BROWSER_JOWO_URL yen wis diset)"
fi
catat "Muteren videone saiki. Yen mati dhewe, aja ndemek apa-apa: skrip"
catat "nulis kode metu/sinyal dhewe. Yen kaca mung kosong/ireng nanging"
catat "jendhela isih ana, tutupen jendhelane. Ctrl+C uga kecathet."
catat "--- stdout+stderr browser wiwit ---"

SAWETARA="$(mktemp "${TMPDIR:-/tmp}/diagnosis-video.XXXXXX")" || SAWETARA=""
trap '[ -n "$SAWETARA" ] && rm -f "$SAWETARA"' EXIT
# Ctrl+C kudu mateni browser, dudu skrip iki sadurunge ringkesan ditulis.
# Trap (dudu ignore) ing shell: anak tetep nampa sinyal kanthi baku.
trap ':' INT TERM
WIWIT=$SECONDS
if [ -n "$URL" ]; then
  BROWSER_JOWO_URL="$URL" "$BIN" 2>&1 | tutupi | tee -a "$LOG" ${SAWETARA:+"$SAWETARA"}
else
  "$BIN" 2>&1 | tutupi | tee -a "$LOG" ${SAWETARA:+"$SAWETARA"}
fi
KODE=${PIPESTATUS[0]}
trap - INT TERM
SUWE=$((SECONDS - WIWIT))

catat "--- stdout+stderr browser rampung ---"
catat ""
catat "=== Ringkesan ==="
catat "suwe jalan: $SUWE dhetik"
if [ "$KODE" -gt 128 ] && [ "$KODE" -le 192 ]; then
  SINYAL=$((KODE - 128))
  JENENG="$(kill -l "$SINYAL" 2>/dev/null || echo '?')"
  catat "kode metu: $KODE = 128 + $SINYAL, tegese proses browser mati kena sinyal $SINYAL (SIG$JENENG)"
else
  catat "kode metu: $KODE (metu dhewe, dudu kena sinyal)"
fi
case "$KODE" in
  0)   catat "Tegese: jendhela UI ditutup kanthi normal. Iki DURUNG bukti video"
       catat "sehat: proses WebKitWebProcess oleh mati dhewe nalika UI isih"
       catat "urip (kaca kosong). Delengen baris assertion/CRITICAL ing ngisor." ;;
  134) catat "Tegese: SIGABRT, kerep assertion WebKit/GStreamer (tuladhane"
       catat "elemen plugin ora ana). Baris assertion pungkasan iku kuncine." ;;
  137) catat "Tegese: SIGKILL. Sing kerep: RAM entek banjur dipateni Android/"
       catat "OOM killer, nanging iki durung bukti; bandhingake RAM ing log iki." ;;
  139) catat "Tegese: SIGSEGV ing kode natif (WebKit/GStreamer/Mesa). Delengen"
       catat "baris pungkasan sadurunge mati lan apa render CPU temenan aktif." ;;
  135) catat "Tegese: SIGBUS, kerep gegandhengan memori sing dienggo bareng"
       catat "(shared memory) ing proot utawa /dev/shm." ;;
  130) catat "Tegese: SIGINT, yaiku Ctrl+C saka sampeyan dhewe." ;;
  143) catat "Tegese: SIGTERM, dipateni saka njaba (sistem utawa sampeyan)." ;;
  *)   catat "Tegese: delengen stderr ing ndhuwur; kode iki dudu pola crash umum." ;;
esac
if [ -n "$SAWETARA" ] && [ -s "$SAWETARA" ]; then
  catat ""
  catat "--- baris sing paling gegandhengan (paling akeh 40 pungkasan) ---"
  COCOG="$(grep -iE 'render CPU|render GPU|assertion|CRITICAL|gstreamer|gst-|webvtt|fakevideosink|WebProcess|crash|segmentation|abort|Mesa|EGL|GLib-GObject|ERROR|warning|ora ana|missing|no such|failed' \
    "$SAWETARA" | tail -n 40)"
  if [ -n "$COCOG" ]; then printf '%s\n' "$COCOG" | tee -a "$LOG"
  else catat "(ora ana baris sing cocog)"; fi
  catat "cacah baris stdout+stderr browser: $(wc -l < "$SAWETARA")"
else
  catat "Browser ora nulis stdout/stderr babar pisan."
fi
catat ""
ram "sawuse browser"
catat ""
catat "=== Cara maca / sabanjure ==="
catat "fakevideosink utawa webvttenc ORA ANA -> plugins-bad durung lengkap:"
catat "  sudo apt install gstreamer1.0-plugins-bad gstreamer1.0-plugins-ugly gstreamer1.0-libav gstreamer1.0-tools"
catat "Ora ana decoder H.264/AAC babar pisan -> gstreamer1.0-libav sing kurang."
catat "Ora ana baris 'render CPU' ing proot -> baleni kanthi paksa:"
catat "  JOWO_WEBKIT_RENDER=cpu bash piranti/diagnosis-video.sh 'URL'"
catat "137 utawa MemAvailable sithik banget -> curiga RAM; coba video"
catat "  kualitas paling endhek lan tutup aplikasi liya, banjur bandhingake."
catat "Isih durung cetha -> uji kapindho kanthi log GStreamer (gedhe lan alon):"
catat "  GST_DEBUG=2 DIAGNOSIS_VIDEO_LOG=diagnosis-video-gst.log bash piranti/diagnosis-video.sh 'URL'"
catat "Kirim $LOG wutuh, aja mung potongan, lan sebutna: URL persis,"
catat "kualitas video, lan mati nalika mbukak kaca, mencet play, utawa"
catat "sawuse muter sawetara dhetik."
# Diagnosis rampung kanthi bener sanajan browser-e crash; kode crash
# ana ing log, mula skrip metu 0 supaya ora dianggep skrip-e sing rusak.
exit 0
