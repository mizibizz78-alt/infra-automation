#!/usr/bin/env bash
set -euo pipefail
trap 'echo "Nginx setup failed at line $LINENO" >&2' ERR

if [[ ${1:-} != --confirmed ]]; then
    echo "Local Nginx setup skipped. No system changes made."
    exit 0
fi

if [[ $(uname -s) != Linux || $EUID -ne 0 ]]; then
    echo "Nginx setup requires root on the local Linux host." >&2
    exit 1
fi

export PATH=/usr/sbin:/usr/bin:/sbin:/bin
if command -v nginx >/dev/null; then
    echo "Nginx is already installed."
elif command -v apt-get >/dev/null; then
    echo "Installing Nginx with apt-get."
    apt-get update
    apt-get install -y nginx
elif command -v dnf >/dev/null; then
    echo "Installing Nginx with dnf."
    dnf install -y nginx
elif command -v yum >/dev/null; then
    echo "Installing Nginx with yum."
    yum install -y nginx
else
    echo "No supported package manager found." >&2
    exit 1
fi

echo "Checking the local Nginx configuration."
nginx -t
if [[ -d /run/systemd/system ]]; then
    systemctl start nginx
    systemctl is-active --quiet nginx
else
    service nginx status >/dev/null || service nginx start
    service nginx status >/dev/null
fi
echo "Nginx is running on the local Linux host."
