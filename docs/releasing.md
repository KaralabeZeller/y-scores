# Preparing a Y-Scores release

## Validate the candidate

Use Python 3.13, Git, Bash, Node.js, FFmpeg and Docker Compose. Activate a disposable virtual environment from the repository root.

```sh
python -m pip install -r requirements.txt -r requirements-release.txt
bash scripts/verify-source.sh
docker compose -f receiver/compose.yaml config --quiet
git status --short
git diff --cached --stat
```

Check that the index contains all runtime files and tests. Exclude local settings, private keys, recordings, receiver data and build products. The builder reads Git-tracked files and requires a clean checkout at the requested commit. The installer uses a complete source checkout, including the test package.

## Publish from a reviewed commit

1. Choose an unused numeric tag higher than the last published version. Match the filename under `docs/releases/` to that tag. The workflow falls back to the commit subject if no notes exist.
2. Merge to `main` and wait for Verify. Review the Pi release environment and signing configuration. Pushing a version tag triggers publication, including immutable GitHub assets and the signed catalog.
3. Confirm the ARM64 job installed the offline wheels and loaded the extracted application. Verify the release checksums and catalog entry before offering the update to devices.

## Upgrade and rollback

| Component | Delivery |
| --- | --- |
| Pi application | Signed application archive with assets, fonts and offline wheels |
| Wi-Fi helper and system units | Trusted tagged checkout, using the [installer](../README.md) with the network helper enabled |
| Video service | Run `sudo bash scripts/install-video.sh` from the same checkout using the existing storage choice |
| Companion | Rebuild [receiver](../receiver/README.md) from that tag, preserving its environment, keys, volumes and output directories |

Schedule the upgrade between matches. Confirm the match upload queue and video queue have drained. Back up the device state and configuration securely. Check both radio panels, the camera URL, receiver connectivity and a test recording before the next game.

For an application rollback use `sudo bash scripts/rollback.sh` from a trusted checkout. Restore separately installed services from the previous compatible source if needed. Keep the match database, footage, PIN and pairing state intact. Older applications may leave queued uploads pending.
