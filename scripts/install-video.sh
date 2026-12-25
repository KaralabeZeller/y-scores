#!/usr/bin/env bash
# Optional, independent of the scoreboard installer and its release symlink.
set -Eeuo pipefail
cd "$(dirname -- "${BASH_SOURCE[0]}")/.."
[[ $EUID == 0 ]] && id yscores >/dev/null && [[ -f /opt/y-scores/current/video_recorder.py ]] || {
  echo 'Install the video-capable Y-Scores release first and run with sudo.' >&2
  exit 1
}
disk=/mnt/y-scores-video
if [[ ${1:-} == --system-storage ]]; then
  disk=/var/lib/y-scores-video
elif [[ $# != 0 ]]; then
  echo 'Usage: install-video.sh [--system-storage]' >&2
  exit 2
else
  mountpoint -q /mnt/y-scores-video || { echo 'Mount the recording SSD at /mnt/y-scores-video first.' >&2; exit 1; }
fi
apt-get update
apt-get install -y ffmpeg rclone
install -d -o yscores -g yscores -m 700 /var/lib/y-scores-video "$disk/recordings"
install -d -m 755 /opt/y-scores/video
install -m 644 companion.py /opt/y-scores/video/companion.py
install -m 644 android_camera.py /opt/y-scores/video/android_camera.py
install -m 644 video_recorder.py /opt/y-scores/video/video_recorder.py
sed "s|/mnt/y-scores-video|$disk|g" scripts/y-scores-video.service > /etc/systemd/system/y-scores-video.service
systemctl daemon-reload
systemctl enable y-scores-video.service
systemctl restart y-scores-video.service
