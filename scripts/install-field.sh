#!/usr/bin/env bash
# One-time provisioning from a trusted checkout.
set -Eeuo pipefail
cd "$(dirname -- "${BASH_SOURCE[0]}")/.."
[[ $EUID == 0 && ${1:-} =~ ^[A-Z]{2}$ && $1 != 00 ]] || {
  echo 'Usage: sudo bash scripts/install-field.sh COUNTRY [--system-storage]' >&2
  exit 2
}
country=$1
shift
[[ $# == 0 || ( $# == 1 && $1 == --system-storage ) ]] || exit 2
if [[ $# == 0 ]]; then
  mountpoint -q /mnt/y-scores-video || { echo 'Mount recording disk or explicitly select --system-storage'; exit 1; }
fi
grep -aq 'Raspberry Pi 5' /proc/device-tree/model && [[ -c /dev/pio0 ]] || exit 1
apt-get update
apt-get install -y nftables iw dnsmasq-base iproute2 iputils-ping
if [[ ! -e /etc/y-scores.env ]]; then
  install -m 644 scripts/y-scores.env.example /etc/y-scores.env
fi
if ! grep -Eq '^[[:space:]]*(export[[:space:]]+)?Y_SCORES_WIFI_COUNTRY=' /etc/y-scores.env; then
  printf '\nY_SCORES_WIFI_COUNTRY=%s\n' "$country" >> /etc/y-scores.env
fi
bash scripts/install.sh --enable-network-helper --enable-updater --trust-root update-trust/root.json
bash scripts/install-video.sh "$@"
systemctl is-active y-scores y-scores-network y-scores-video y-scores-updater
