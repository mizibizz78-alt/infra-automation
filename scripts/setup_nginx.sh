#!/usr/bin/env bash
set -Eeuo pipefail
log() { printf '%(%F %T)T %s\n' -1 "$*"; }
fail() { log "$*" >&2; exit 1; }
trap 'rc=$?; log "Failure at line $LINENO (exit $rc)" >&2; exit "$rc"' ERR
mode=${1:---dry-run}
[[ $# -le 1 && ( $mode == --dry-run || $mode == --apply ) ]] || exit 2
host=$(uname -s)
log "Local host $host $mode"
manager=""
for tool in apt-get dnf yum; do
    if command -v "$tool" >/dev/null; then manager=$tool; break; fi
done
if [[ $mode == --dry-run ]]; then
    if command -v nginx >/dev/null; then log "Would reuse installed Nginx"
    else log "Would install Nginx via ${manager:-a supported Linux package manager}"; fi
    log "Would validate with nginx -t, start if inactive and verify service status"
    exit 0
fi
[[ ${INFRA_LOCAL_CONFIRMED:-} == yes && $host == Linux ]] || fail "Use the Python CLI on Linux and confirm local installation"
(( EUID == 0 )) || fail "Local installation requires root"
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
if [[ -d /run/systemd/system ]] && command -v systemctl >/dev/null; then
    active() { systemctl is-active --quiet nginx; }
    start() { systemctl start nginx; }
elif command -v service >/dev/null; then
    active() { service nginx status >/dev/null; }
    start() { service nginx start; }
else fail "No supported service manager"; fi
if ! command -v nginx >/dev/null; then
    log "Installing Nginx"
    case $manager in
        apt-get) apt-get update; apt-get install -y nginx ;;
        dnf|yum) "$manager" install -y nginx ;;
        *) fail "No supported package manager" ;;
    esac
else log "Reusing existing Nginx"; fi
nginx -t
if ! active; then log "Starting Nginx"; start; fi
active || fail "Nginx inactive"
log "Nginx active"
