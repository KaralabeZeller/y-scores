# Y-Scores recording receiver

One Docker Compose project runs a paired upload service, a legacy SFTP inbox and an FFmpeg worker. The
dashboard at http://127.0.0.1:8787 is local to the Docker host. Use a Linux
container engine, including Docker Desktop on Windows. The Pi needs the video
service and rclone. The receiver has no dependency on the Windows host software.

[Complete video setup, workflow diagrams and troubleshooting](../docs/video-streaming-and-upload.md)

## Pair through the dashboard

For a new PC, set the PC LAN address and output folders as in step 3 below.
Start with `docker compose up -d --build`. Existing installations keep their
volumes and SFTP keys. Keep the hostkeys volume backed up privately. It stores
the Companion identity and paired device registry. The original paired segments
live under `RECORDINGS_DIR/paired`, outside the legacy SFTP jail.

Open [Connect scoreboards](http://127.0.0.1:8787/) and create an invitation.
Include the public IP or DNS name for away venues. The optional lookup asks
permission before contacting ipify. Share each code privately. Only the newest
invitation works, once, for ten minutes. Restarting cancels outstanding invitations.
On the Pi select **Video → Footage delivery → Y-Scores Companion** and paste
the code. Pair, test, then save. No SSH keys or rclone configuration are needed
for this method. Revoke a device from the same PC dashboard. Existing SFTP
authorizations remain independent and need separate removal if retiring a Pi.

## Legacy SFTP installation

1. On the Pi generate a dedicated key once. Keep the private key on the Pi.

       cd /var/lib
       sudo -u yscores ssh-keygen -t ed25519 -N '' -f /var/lib/y-scores-video/receiver_ed25519
       sudo cat /var/lib/y-scores-video/receiver_ed25519.pub

2. Place the single public key line in a plain UTF-8 file named
   `authorized_keys` beside compose.yaml on the PC. Use one trusted Pi per
   inbox. The upload account can read and write the inbox for verification.
   It has no shell or access to the output library.
3. In this directory create `.env` from the following example. Set the LAN IP
   to the address reachable from the Pi's uplink and reserve it on your router.
   Use an absolute folder with forward slashes, e.g. D:/Recordings on Windows.
   With no configuration both ports are loopback only.

       RECEIVER_BIND=192.168.0.95
       SFTP_PORT=22822
       DASHBOARD_PORT=8787
       RECORDINGS_DIR=/srv/y-scores-recordings

4. Run these commands from the receiver directory. Allow TCP 22822 from the
   Pi on the private network if the host blocks it. Do not forward the port
   on your router.

       docker compose up -d --build
       docker compose exec -T receiver cat /keys/host_ed25519.pub

5. Pin that exact public host key on the Pi. Create
   `/var/lib/y-scores-video/receiver_known_hosts` with the following line,
   substituting the PC address, port and public key printed above.

       [192.168.0.95]:22822 ssh-ed25519 REPLACE_WITH_BASE64_PUBLIC_KEY

   Add the following section to `/var/lib/y-scores-video/rclone.conf`. Preserve
   all other sections. Set both files to owner yscores and mode 0600.

       [ysreceiver]
       type = sftp
       host = 192.168.0.95
       port = 22822
       user = uploader
       key_file = /var/lib/y-scores-video/receiver_ed25519
       known_hosts_file = /var/lib/y-scores-video/receiver_known_hosts
       shell_type = none
       disable_hashcheck = true

6. In Video → Footage delivery select the configured rclone remote, enter
   `ysreceiver:/incoming`, test connection and upload, then save. This sends
   the entire pending queue. The recorder verifies uploaded files by reading
   them back. Previously verified segments remain on the Pi and are skipped.
   Monitor the verified count on the Pi and check the receiver dashboard.

## Output and timing

On the dashboard, expand **Assembly & output**. Complete, in-order parts
start a growing TS file by default. Download a snapshot while recording.
After five idle minutes FFmpeg exports a fast-start MP4 and the temporary
TS is removed. Later arrivals start another file. Set 1 to 1440 minutes
or disable immediate assembly for MP4-only output. Camera reconnects can
join the open file for the same court and match. Disable joining to keep
sessions separate. Missing parts block later sequence numbers.

Set optional GROWING_DIR and OUTPUT_DIR in .env to choose separate host
directories. Defaults are growing/ and library/ under RECORDINGS_DIR.
Dashboard subfolders apply to new files. Preserve the .receiver directory
inside the MP4 base, old JSON stamps and incoming originals during migration.
Allow space for incoming, preview and MP4 at the same time. Rebuild with
`docker compose up -d --build` when idle.

The receiver checks metadata identity and byte count. MP4 export retries
recognized audio errors with AAC repair and video packet checks. The Pi
verifies uploads separately. Check its queue before archiving footage.

## Maintenance and migration

- Check `docker compose ps` and `docker compose logs --tail 80`. Run the assembler
  tests with `python -m unittest discover -s receiver` from the repo root with
  FFmpeg and ffprobe on PATH.
- To pause, run `docker compose stop`. Run `docker compose start` to resume.
  A stopped PC leaves unverified uploads queued on the Pi.
- To migrate, pause delivery by choosing local storage on the Pi. Stop Compose,
  copy all three data folders (including hidden journals) and authorized_keys, set the new host paths and start
  Compose. Verify and pin the new host key, update the rclone host, test, then
  restore delivery. Keep the original data until the new computer is verified.
- To roll back, select local storage or the former destination on the Pi.
  Run `docker compose down` without removing volumes. This retains the host key
  and bind-mounted recordings. Restart from an earlier checkout with
  `docker compose up -d --build` if needed.
