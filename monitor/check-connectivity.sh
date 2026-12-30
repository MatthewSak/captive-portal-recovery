#!/bin/sh
# Read-only WAN reachability check for OpenWrt or another POSIX system.
set -u

PROBE_URL=${PROBE_URL:-https://connectivitycheck.gstatic.com/generate_204}
PROBE_ATTEMPTS=${PROBE_ATTEMPTS:-3}
PROBE_DELAY=${PROBE_DELAY:-2}
LOCK_DIR=${LOCK_DIR:-/tmp/openwrt-connectivity-monitor.lock}

log() {
    printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*"
}

case $PROBE_URL in
    http://*|https://*) ;;
    *) log 'Configure an HTTP or HTTPS connectivity probe.' >&2; exit 2 ;;
esac
case $PROBE_ATTEMPTS in
    1|2|3) ;;
    *) log 'PROBE_ATTEMPTS must be 1, 2 or 3.' >&2; exit 2 ;;
esac
case $PROBE_DELAY in
    0|1|2|3|4|5) ;;
    *) log 'PROBE_DELAY must be an integer from 0 to 5.' >&2; exit 2 ;;
esac
case $LOCK_DIR in
    /*) ;;
    *) log 'Use an absolute path for LOCK_DIR.' >&2; exit 2 ;;
esac
if ! command -v curl >/dev/null 2>&1; then
    log 'curl is required for the connectivity probe.' >&2
    exit 2
fi

umask 077
if ! mkdir "$LOCK_DIR" 2>/dev/null; then
    if [ -d "$LOCK_DIR" ]; then
        log 'A connectivity check is already active.'
        exit 3
    fi
    log 'Could not create the connectivity lock.' >&2
    exit 2
fi
trap 'rmdir "$LOCK_DIR" 2>/dev/null || :' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

attempt=1
while [ "$attempt" -le "$PROBE_ATTEMPTS" ]; do
    status=$(curl --disable -4 --silent --noproxy '*' --proto '=http,https' \
        --connect-timeout 5 --max-time 10 --output /dev/null \
        --write-out '%{http_code}' --url "$PROBE_URL") || status=000

    if [ "$status" = 204 ]; then
        log "Upstream reachable (HTTP 204, attempt $attempt)."
        exit 0
    fi
    log "Upstream check failed (HTTP $status, attempt $attempt of $PROBE_ATTEMPTS)."
    attempt=$((attempt + 1))
    if [ "$attempt" -le "$PROBE_ATTEMPTS" ]; then
        sleep "$PROBE_DELAY"
    fi
done

log 'Upstream access could not be verified. Check the link or complete the authorized sign-in in a browser, then rerun the probe.' >&2
exit 1
