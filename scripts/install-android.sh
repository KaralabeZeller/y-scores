#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $EUID == 0 ]] && id yscores >/dev/null || { echo 'Run as root after installing Y-Scores.'; exit 1; }
apt-get install -y --no-install-recommends adb android-sdk-platform-tools-common curl
jar=$(mktemp)
trap 'rm -f "$jar"' EXIT
curl -fsSL https://github.com/Genymobile/scrcpy/releases/download/v5.0.1/scrcpy-server-v5.0.1 -o "$jar"
echo "764eb6f79811d5211fe9df341120882ba9994c7a61b897d7bf3fb662e53bc536  $jar" | sha256sum -c -
install -D -m644 "$jar" /opt/y-scores/android/scrcpy-server
install -m644 scripts/y-scores-android.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now y-scores-android.service
