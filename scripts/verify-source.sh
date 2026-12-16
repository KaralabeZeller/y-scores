#!/usr/bin/env bash
# Run from a checkout with the development dependencies and FFmpeg installed.
set -euo pipefail
cd "$(dirname -- "${BASH_SOURCE[0]}")/.."
for tool in ffmpeg ffprobe node; do command -v "$tool" >/dev/null; done
python -m unittest discover -s tests -t . -p 'test_*.py'
python -m unittest discover -s receiver -p 'test_*.py'
for script in admin.js assets/*.js assets/overlay/*.js; do node --check "$script"; done
for script in scripts/*.sh receiver/start.sh; do bash -n "$script"; done
git diff --check
git diff --cached --check
