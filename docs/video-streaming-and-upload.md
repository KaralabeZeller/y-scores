# Y-Scores video streaming, local recording and companion uploads

This guide covers a Raspberry Pi 5 running Y-Scores, an RTMP or RTSP camera, and the **Y-Scores Receiver** companion on a Windows or Linux computer. The Pi records locally while the receiver assembles a playable recording. A remote server can do overlays and advertisements later. This setup does not publish a public livestream.

**Already installed?** Open **Network** on the Pi to check its camera-facing IP. Open **Video** to set the camera and delivery destination. On the receiving computer, open [Recordings](http://127.0.0.1:8787/) → **Assembly & output** to choose immediate assembly, idle minutes and output folders. For a first run, follow sections 1–7 in order.

## 1. Choose how to connect

```mermaid
flowchart TD
    C["Camera or OBS"] -->|"RTMP push or RTSP / RTMP pull"| P["Pi 5 · FFmpeg"]
    P --> D["Local disk · closed TS parts and metadata"]
    D --> Q["Upload queue"]
    Q -->|"Companion TLS or SFTP · TCP 22822"| I["Companion inbox"]
    I -->|"Verify recording bytes"| Q
    I --> V["Check identity, sequence and length"]
    V -->|"Immediate mode"| T["Growing TS snapshot"]
    V -->|"After idle timeout"| M["FFmpeg · finished MP4"]
    T --> H["Receiver dashboard · port 8787"]
    M --> H
```

The camera sends video to the Pi. The Pi pushes complete files to the receiving computer. The companion does not need to connect back to the Pi. If the uplink fails, recording can continue as long as the camera link and local storage remain available.

| Situation | Built-in Wi-Fi mode | Camera connects to | Upload path |
|---|---|---|---|
| Home test | Home network (no hotspot) | Same router as Pi | Home network |
| Venue with Ethernet or USB Wi-Fi | Hotspot only | Pi hotspot | Ethernet or USB Wi-Fi |
| One radio, local hotspot and internet | Join a network + run a hotspot | Pi hotspot | Built-in Wi-Fi, same channel, experimental |
| Offline court | Hotspot only | Pi hotspot | Local queue until an uplink returns |

**Home network** lets the phone, Pi and companion share a router. Connect the phone to the same LAN as the Pi and the receiver PC. Avoid guest Wi-Fi with client isolation. In Video, select RTMP push and enable **Receive on all Pi networks** on trusted networks only. Save the settings. Any device that can reach the RTMP port can send video. The address selector now shows which URL to enter on the phone. Either reachable Pi IP works, even if the Pi uses a different adapter for internet access. If the IP changes, update the phone URL. Keep the receiver destination pointing to the PC. A working LAN is enough for recording and local delivery.

**Join a network + run a hotspot** starts the hotspot automatically once the built-in radio joins Wi-Fi. Allow up to 25 seconds for it to reconnect during startup. Check the hotspot status before connecting a phone. If startup fails, check the router channel and use **Retry hotspot**.

**Choose automatically at startup** selects hotspot only when a USB Wi-Fi adapter is detected and shared mode otherwise. Detection does not prove that USB has internet. A saved manual choice takes precedence. Selecting the built-in or USB panel changes which adapter you edit. The OS chooses the upload route.

- Save the hotspot name, password and admin address before changing modes. The Pi uses one hotspot for setup and camera operation. Temporary recovery after 90 seconds without any connection permits local setup only.
- **Share internet with hotspot clients** is optional for camera modes. Local RTMP works without it. It is off by default. A camera that needs a vendor service may need it on. Private LAN destinations remain filtered. Avoid a home subnet overlapping `192.168.4.0/24`.
- Shared mode needs a working built-in client connection. Join the venue network first. A router channel change or loss of association can interrupt the camera. For important matches, prefer a dedicated camera link.
- Two adapters can have different IP addresses. Use the IP reachable **from the camera** for RTMP. The SFTP destination is the IP of **the receiving computer**. Reserve these addresses on the router when practical.

| Example endpoint | Purpose |
|---|---|
| `http://192.168.0.20:8080/#network` | Pi admin on an example home LAN |
| `http://192.168.4.1:8080/` | Pi admin on its hotspot |
| `rtmp://192.168.4.1:1935/live/court2` | Camera publishing to the hotspot |
| `192.168.0.95:22822` | Example receiving PC reachable from Pi |
| `http://127.0.0.1:8787/` | Dashboard on the receiving PC itself |

Replace LAN addresses with your own. Use a trusted network. The admin interface uses HTTP and the camera listener has no authentication. Restrict the listener to trusted cameras. Keep SFTP on the private network or a managed private tunnel. Do not expose the admin UI, dashboard or RTMP listener to the public internet.

## 2. Prepare the Pi

Use a trusted checkout on the Pi. Existing installations with a healthy recorder can skip the installer. Preserve `/etc/y-scores.env`, PINs, device state and recording directories.

**New field unit.** From the repository root, confirm the reviewed trust root is present. Use the actual two-letter Wi-Fi country code. For a dedicated ext4 SSD, configure a persistent mount by UUID at `/mnt/y-scores-video` with `nofail`, then run the following. The field installer also installs the network helper and updater.

```bash
findmnt --mountpoint /mnt/y-scores-video
sudo bash scripts/install-field.sh HU
```

For an explicit system-disk installation instead, run `sudo bash scripts/install-field.sh HU --system-storage`. On an existing video-capable scoreboard that needs only the recorder, use `sudo bash scripts/install-video.sh` or add `--system-storage`. Do not switch disks during recording or with a pending queue.

```bash
systemctl is-active y-scores y-scores-network y-scores-video
ip -br -4 addr
ip -4 route get 192.168.0.95
df -h /mnt/y-scores-video /var/lib/y-scores-video
```

Check the chosen disk. The SSD uses `/mnt/y-scores-video/recordings` and a 2 GiB reserve. System storage uses `/var/lib/y-scores-video/recordings` and a 10 GiB reserve. Capture pauses below the reserve. An absent configured SSD does not silently redirect recordings to the system disk.

## 3. Install the companion on the receiving computer

Install Docker with Compose v2 and Linux containers. On Windows, start Docker Desktop. In a terminal, open the repository's `receiver` folder. The SFTP inbox and assembler run together. No separate Windows FFmpeg installation is required for Docker.

### Pair from the two admin screens

Install or rebuild the PC receiver using the drive and port settings below.
For native pairing skip the legacy SSH key and rclone steps. Each Pi needs
the updated app **and** video service. When upgrading the service, run
the original install-video.sh command from the new source with the same
storage option, between recordings.

1. On the PC open [Recordings](http://127.0.0.1:8787/) → **Connect scoreboards**.
   The local address and port come from Docker. Leave the external field blank
   on a LAN. For away games enter a public IPv4 or hostname. Detection is
   optional and sends a request to ipify after confirmation. Check the router
   WAN address and ensure your provider allows inbound connections.
2. Keep the dashboard and camera ports private. For direct remote delivery,
   forward only the selected upload TCP port (default 22822) to the same port
   on the PC and allow it through the PC firewall. Both paired TLS and legacy
   SFTP listen on this port. Keep the PC awake. Test from another network.
3. Create a one-time invitation. Copy the code, or scan the QR as text.
   On the Pi over a trusted network open **Video → Footage delivery**,
   select **Y-Scores Companion**, name the scoreboard and paste the code.
   Press **Pair with PC**. The invitation expires after ten minutes or one use.
   The Pi checks the receiver certificate before transmitting credentials.
4. Test connection and upload. The returned host shows the route used.
   The Pi tries the local address first, then the external address on a
   connection or identity failure. The probe verifies a small temporary file.
   Save to direct all pending footage to this receiver. Pairing alone leaves
   the current destination unchanged. When the WAN address changes, edit the
   external field on the Pi and retest. Use dynamic DNS for changing addresses.
5. The PC stores originals under `paired`. Each scoreboard gets separate
   recording identities. The PC reads the saved part and returns its SHA-256
   digest for verification. The Pi retries interrupted uploads from the part
   boundary. Use **Revoke** on the PC to block new uploads from one device.
   Previously authorized SFTP access is independent.

### Optional legacy SFTP pairing

On the Pi, use the existing dedicated key if present. Generate it only once. Copy only the single public line ending in the key comment, never the private file.

```bash
cd /var/lib
sudo -u yscores test -f /var/lib/y-scores-video/receiver_ed25519 || sudo -u yscores ssh-keygen -t ed25519 -N '' -f /var/lib/y-scores-video/receiver_ed25519
sudo cat /var/lib/y-scores-video/receiver_ed25519.pub
```

On the PC, save the public line as plain UTF-8 in `receiver/authorized_keys` without a `.txt` extension. Use one trusted Pi per inbox. The upload account can read and write incoming parts for verification. It cannot browse the finished library.

### Choose drives and ports

Create `receiver/.env` or edit the existing file. These are sample Windows paths. Use forward slashes and separate dedicated folders. For Linux, use paths such as `/srv/y-scores`. Make the directories available to Docker and ensure there is enough space on each drive.

```dotenv
RECEIVER_BIND=192.168.0.95
SFTP_PORT=22822
DASHBOARD_PORT=8787
RECORDINGS_DIR=D:/Recordings
GROWING_DIR=E:/VideoWork
OUTPUT_DIR=F:/Finished
```

| Data | Default host location | Override |
|---|---|---|
| Original uploaded parts | `RECORDINGS_DIR/incoming` | Change `RECORDINGS_DIR` |
| Growing previews | `RECORDINGS_DIR/growing` | `GROWING_DIR` plus dashboard subfolder |
| MP4s and receiver state | `RECORDINGS_DIR/library` | `OUTPUT_DIR` plus dashboard subfolder for MP4s |

Omit the last two variables to use defaults. With no `RECORDINGS_DIR`, the base is `receiver/data`. Never point a mount at a drive root, another mount or a folder of unrelated files. The container sets ownership of the mount directories on startup. See section 9 before moving existing footage.

```bash
docker compose config --quiet
docker compose up -d --build
docker compose ps
docker compose exec -T receiver cat /keys/host_ed25519.pub
```

Allow inbound TCP 22822 from the Pi's uplink on the PC firewall. Without `RECEIVER_BIND` the SFTP service listens on loopback only. The dashboard always binds to loopback. From the PC, open [the companion](http://127.0.0.1:8787/) and check **Receiver online**.

### Legacy SFTP only — pin the receiving computer on the Pi

Use the exact host public key printed by Docker. On the Pi, use `sudoedit /var/lib/y-scores-video/receiver_known_hosts` to add the matching line, replacing the example address, port and key.

```text
[192.168.0.95]:22822 ssh-ed25519 REPLACE_WITH_HOST_PUBLIC_KEY_BASE64
```

Use `sudoedit /var/lib/y-scores-video/rclone.conf`. Preserve other remotes. Add or update one section.

```ini
[ysreceiver]
type = sftp
host = 192.168.0.95
port = 22822
user = uploader
key_file = /var/lib/y-scores-video/receiver_ed25519
known_hosts_file = /var/lib/y-scores-video/receiver_known_hosts
shell_type = none
disable_hashcheck = true
```

```bash
sudo chown yscores:yscores /var/lib/y-scores-video/{receiver_known_hosts,rclone.conf}
sudo chmod 600 /var/lib/y-scores-video/{receiver_known_hosts,rclone.conf}
sudo -u yscores rclone --config /var/lib/y-scores-video/rclone.conf lsf ysreceiver:/incoming --max-depth 1
```

The last command may print nothing on a new inbox. It should exit successfully. Investigate host-key mismatches before changing the pinned key.

## 4. Set up assembly on the companion

Open **Recordings → Assembly & output**. Set these before sending the first part.

| Setting | Default | Effect |
|---|---|---|
| Append complete parts immediately | On | Append each accepted part once to a growing MPEG-TS file. Off delays file creation until MP4 export. |
| Close after idle minutes | 5 | Whole minutes from 1 to 1440 since the last accepted part. Applies to open recordings on the next scan. |
| Join camera reconnects | On | A new session starting at zero can continue an open recording for the same court and match. Turn off to keep reconnects separate. |
| Growing TS subfolder | Empty | Relative to the growing base. Example `League 2026/Court 2`. |
| Finished MP4 subfolder | Empty | Relative to the MP4 base. Example `League 2026/Day 1`. |

Select **Save settings**. Use relative folders with forward slashes. Empty means the base itself. Folder and preview choices are fixed when a recording starts. The dashboard cannot browse arbitrary PC drives. To change the browser's own download destination, use browser download preferences.

**Example.** With the drives above and these subfolders, the live copy is in `E:/VideoWork/League 2026/Court 2`. The MP4 goes to `F:/Finished/League 2026/Day 1`. The originals stay under `D:/Recordings/incoming`.

```mermaid
flowchart TD
    A["Scan inbox roughly every 4 seconds"] --> B{"Next part complete and in order?"}
    B -->|Yes| C["Validate part and select output"]
    C --> D{"Immediate assembly?"}
    D -->|On| E["Append to TS and reset clock"]
    D -->|Off| F["Log part and reset clock"]
    E --> G{"Idle limit reached?"}
    F --> G
    B -->|No| G
    G -->|No| A
    G -->|Yes| H["Close existing recording"]
    H --> I["Export MP4 from originals"]
    H --> J["Next accepted part starts a new file"]
```

A complete part needs a valid session ID, the next sequence number, matching metadata and the exact nonzero video byte count. Visibility in the companion and Pi read-back verification are separate milestones. A partial upload or missing number does not extend the clock. Later parts wait behind a gap. With no accepted parts yet there is no file to close.

| Receiver time | Arrival | Result with a five-minute timeout |
|---|---|---|
| 14:00 | Part 0 complete | Start A. TS snapshot available. |
| 14:01 | Part 1 complete | Append to A. Deadline 14:06. |
| 14:03 | Part 3 before part 2 | Wait for part 2. |
| 14:04 | Part 2 complete | Append 2 then 3. Deadline 14:09. |
| 14:09 | Still idle | Close A and queue MP4 export. |
| 14:11 | Part 4 complete | Start B. A remains unchanged. |

The clock measures receiver activity, not camera timestamps. A backlog drained quickly can look continuous. Keep a distinct court ID for each camera. Without match IDs, two unassigned sessions on the same court can join. Disable reconnect joining if games start close together. A context change inside one continuous camera session does not split it. Stop capture between games if separate files are required.

**Download TS snapshot** returns the committed prefix at download time. Open it in a transport-stream player such as VLC. It does not keep downloading as new parts arrive. The final MP4 is stream-copied from the ordered originals for clean timestamps. Recognized audio errors trigger AAC repair with video packet and audio checks. After successful export the temporary TS is removed. Original uploads remain. A failed export is retried and does not erase the originals.

## 5. Configure the Pi camera input

Unlock the Pi admin UI, open **Video → Camera input** and set a stable court ID such as `court-2`. Choose one direction.

| Camera capability | Pi selection | What to enter |
|---|---|---|
| XbotGo, OBS or camera publishes RTMP | RTMP push | Choose the Pi IP on the camera network, then **Use this URL**. |
| Camera provides RTSP | Pull | Camera URL such as `rtsp://192.168.0.50:554/stream1` |
| Existing RTMP source | Pull | Source URL such as `rtmp://192.168.0.50:1935/live/court2` |

For XbotGo, connect the camera and setup phone to the chosen network. In the streaming app choose the custom RTMP destination. For a single URL field use `rtmp://192.168.4.1:1935/live/court2` on the hotspot. For separate fields use these values.

| Field | Pi hotspot | Example home LAN |
|---|---|---|
| Server | `rtmp://192.168.4.1:1935/live` | `rtmp://192.168.0.20:1935/live` |
| Stream key | `court2` | `court2` |

Use H.264 video and AAC audio where available. Enable reconnect on the publisher. A consistent resolution, frame rate and audio layout help during reconnects. Switching the Pi between hotspot and LAN requires updating **both** the saved listener and the publisher URL. A preview in the UI is not a saved change.

## 6. Enable delivery and start recording

1. Under **Video → Footage delivery**, choose **Y-Scores Companion** for a paired PC. For legacy SFTP choose **Existing rclone remote** and enter `ysreceiver:/incoming`. Set a limit such as `1M`. Start with **Local storage only** instead if you need to test capture without sending existing footage.
2. Run **Test connection**, then **Test upload**. Only the legacy upload test leaves a probe file. Neither sends queued recordings. **Save video settings** can send the entire pending queue to the selected destination. Check the destination before confirming.
3. For the first test choose **Continuous** and **Apply mode**. For RTMP push, wait for the listener before starting the camera. For pull, the source must already be reachable.
4. Start publishing. Check **Recording**, increasing bytes and then a completed part. Parts target 60 seconds and close at video keyframes. Do not expect a downloadable recording in the first few seconds.
5. For normal events select **Automatic** to follow a selected match or started manual game, including breaks. **Off** stops capture. Pending transfers can continue.
6. Stop the publisher and set **Off**. Confirm that the last part is verified and the queue drains. Wait for the companion's idle countdown and export. Play the beginning, a join and the end of the MP4 and check audio.

```mermaid
sequenceDiagram
    participant C as Camera
    participant P as Pi
    participant R as Receiver
    P->>P: Start listener
    C->>P: Publish RTMP
    loop Closed parts
        P->>P: Save video and metadata
        P->>R: Upload immutable part
        R->>R: Append complete sequence
        R->>R: Read stored part
        R-->>P: Return digest or legacy read-back
        P->>P: Mark verified
    end
    C->>P: End stream
    P->>R: Send remaining closed parts
    R->>R: Finalize after idle timeout
```

Other Pi destinations include SMB and Google Cloud Storage. They do not automatically feed this companion. For automatic assembly, use the receiver inbox. Transferring ordinary MP4s to the inbox will not create entries.

## 7. Size storage and choose an idle timeout

Allow approximately **0.45 GB per hour per Mb/s** of combined audio and video before overhead. The Pi retains verified parts. The receiving PC can temporarily hold the original, a growing copy and the final MP4 simultaneously.

| Combined rate | One minute | One hour | Two hours | PC peak for two hours, immediate mode |
|---|---:|---:|---:|---:|
| 4 Mb/s | 30 MB | 1.8 GB | 3.6 GB | 10.8 GB |
| 8 Mb/s | 60 MB | 3.6 GB | 7.2 GB | 21.6 GB |
| 12 Mb/s | 90 MB | 5.4 GB | 10.8 GB | 32.4 GB |

The speed limit uses bytes per second. `1M` is about 1 MiB/s. At that cap an approximately 60 MB part takes about 57 seconds to send, plus read-back verification. A growing queue can be normal on a limited uplink. Measure the actual time between completed deliveries. Set the idle timeout above the longest normal interval you want to keep together. A 5-minute timeout can split a slow upload. Try 10–15 minutes on unreliable networks.

## 8. Troubleshoot by stage

| Observation | Check first |
|---|---|
| Camera keeps reconnecting | Confirm the Pi's listener IP, port, stream key and recording mode. Check wireless client isolation. |
| Bytes rise but no uploaded file | Wait for a closed part. Check free space and that delivery is not local only. |
| Connection test fails | Verify the PC IP, Docker service, firewall, Pi route, public key and pinned host key. |
| Parts exist but no snapshot | Check **Append complete parts immediately**, missing index zero, metadata and byte counts. Look in the growing folder. |
| Snapshot exists but no MP4 | Check remaining idle time, available output space, processing status and container logs. |
| Unexpected split | Check arrival gaps, reconnect setting, court and match identifiers. Increase idle minutes for future gaps. |
| An export fails repeatedly | Preserve the inbox and journal. Check logs, damaged media, permissions and free space. Do not rename numbered parts. |
| Dashboard appears offline | Open it on the receiving computer. Check the configured port and Compose health. |

On the Pi, inspect service status without printing credentials. Redact URLs, account names and private paths before sharing logs.

```bash
sudo systemctl status y-scores-video --no-pager
sudo journalctl -u y-scores-video -n 60 --no-pager
ss -lnt | grep 1935
ip -4 route get 192.168.0.95
```

On the receiving computer, from `receiver`, run the following.

```bash
docker compose ps
docker compose logs --tail 80 receiver
docker compose exec -T receiver df -h /jail/incoming /growing /library
```

## 9. Upgrade, relocate or roll back

1. Stop capture after the event. Drain the upload queue and wait for open exports. Switch delivery to local storage before maintenance. Record the current image version and back up the data, configuration and host keys.
2. For an existing installation, keep `RECORDINGS_DIR` and the current library location. Run `docker compose up -d --build` in `receiver`. Existing session MP4s with matching JSON stamps are imported without rebuilding. Unprocessed inbox parts are eligible immediately.
3. To change drives, stop Compose first. Copy the full affected directories including hidden `.receiver` journals, old JSON stamps and original segments. Update the host paths in `.env`, then run `docker compose up -d --build`. Changing a mount does not move files. Keep the original data until downloads and a test upload succeed.
4. For a new host, preserve the `hostkeys` volume or verify the new host public key before updating the Pi pin. Preserve `authorized_keys`. Never commit private keys, signed credentials or `.env`.
5. To roll back, stop delivery and Compose. Keep a snapshot of the new library and journals. Restore the earlier receiver image and its matching pre-upgrade data in separate folders. The older assembler does not understand split outputs. Do not run both workers on the same inbox. Avoid `docker compose down -v` because it removes the host-key volume.
6. Verify **Receiver online**, a successful test upload and one playable recording. Restore the saved destination only after checking the pending queue.

The receiver does not delete original uploads. Do not delete the Pi copy or incoming parts just because a preview is playable. Verify and back up the completed MP4 and retain the metadata required for later match overlays.
