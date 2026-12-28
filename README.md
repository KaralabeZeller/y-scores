# Y-Scores

A portable Y-Sports scoreboard: three P2.5 64x64 RGB panels, a Raspberry Pi 5,
with Y-Sports management assignments and a local web page for setup and backup control.

[Video streaming, companion setup and upload guide](docs/video-streaming-and-upload.md)

## Source layout

| Location | Purpose |
| --- | --- |
| Root Python modules, `admin.html` and `admin.js` | Pi application and admin entry points |
| `assets/`, `fonts/` | Offline admin styles, help, Wi-Fi QR, OBS overlay and display assets |
| `tests/` | Pi application, installer and release tests |
| [receiver/](receiver/README.md) | Companion service, dashboard, Docker configuration and independent tests |
| `scripts/` | Installation, system services, rollback and release tooling |
| [Release checklist](docs/releasing.md) | Validation, packaging boundaries and upgrade order |

## Supported device

- Raspberry Pi **5**, current **64-bit Raspberry Pi OS (Python 3.13+)**.
- Working `/dev/pio0` kernel device. The installer checks this before changing anything.
- Adafruit Triple LED Matrix Bonnet / Active-3-compatible wiring and **three 64x64**
  HUB75 panels on independent ports or daisy-chained from port 1, arranged
  horizontally (192x64 logical pixels).
- Separate suitable 5 V power for the panels. HUB75 ribbon cables carry data, not
  the panels' main power. The Pi uses its own supply; signal grounds are shared.
- Network access to Y-Sports and the package repositories during installation.

Pi 3/4 and other geometries require a different driver/configuration;
they are not supported by this installer. It does not install kernels or alter boot overlays.
If `/dev/pio0` is missing, update the supported Raspberry Pi OS/kernel and reboot first.
The reference device uses kernel `6.18.34+rpt-rpi-2712`, Python 3.13 and Piomatter 1.0.0.

## Field deployment with two radios

From a trusted checkout including the reviewed public `update-trust/root.json`,
run `sudo bash scripts/install-field.sh HU --system-storage` once over SSH.
Replace HU with the operating country's two-letter code. The installer preserves
existing country settings and appends the country only if absent. Omit
`--system-storage` for a dedicated disk already mounted at `/mnt/y-scores-video`.
This provisions the scoreboard, network helper, verified updater and video service.
Pairing and a signed catalog are still required for platform updates. On system
storage recordings live in `/var/lib/y-scores-video/recordings` and capture pauses
below 10 GiB free. Verified files remain local. Archive them before changing disks.
Switch storage only while recording is off and the queue is empty, by rerunning
`scripts/install-video.sh` with the desired option. An absent external drive
never silently redirects recordings onto the OS disk.

1. Unlock Network and save the hotspot details and admin PIN privately.
   **Choose automatically at startup** checks for a USB Wi-Fi adapter at helper startup
   and when selected. With one installed it chooses **Hotspot only**,
   even if the adapter is disconnected. Configure USB Wi-Fi or attach Ethernet
   for uploads. Without one it chooses **Join a network + run a hotspot**. Hot-plugging does
   not switch modes during recording. Select a different mode then return to
   the hardware default to recheck, or restart the helper between recordings.
2. Select any mode manually to keep it across reboots and hardware changes.
   **Home network (no hotspot)** uses built-in Wi-Fi with automatic recovery. Use it to change the
   saved home network. **Join a network + run a hotspot** (experimental) joins saved Wi-Fi and
   opens a second interface, `ysap0`, on that same channel. Join and confirm
   Wi-Fi first if needed. Avoid a home subnet overlapping 192.168.4.0/24.
   Router channel changes can interrupt camera streams. Loss of home Wi-Fi
   closes the virtual hotspot and resumes automatic recovery until reconnection.
   If simultaneous operation fails, automatic recovery remains available.
   Reselect the mode or restart the helper to retry.
   **Hotspot only** disconnects the onboard radio from venue Wi-Fi.
   Join the displayed setup SSID and use `http://192.168.4.1:8080/` (default port).
   This mode persists across boots, permits local admin and RTMP on TCP 1935,
   and blocks forwarding by default. It uses the setup password. Use only trusted clients.
   Selecting **Home network (no hotspot)** restores NetworkManager autoconnect on the built-in
   radio. The recovery profile is excluded from automatic selection. Recovery
   opens after 90 seconds without any Ethernet or Wi-Fi link, including USB.
   Camera mode has no 15-minute inactivity timeout. For home Wi-Fi recording,
   change the RTMP push URL in Video and the camera server address to use
   the Pi's home IP. Switch both back to 192.168.4.1 for hotspot recording.
3. Use **Built-in Wi-Fi** and **USB Wi-Fi** in Network to switch between
   independent connection forms. Use **Change network** to edit a connection.
   The Pi uses the same hotspot name and password for camera and temporary
   setup access. Find both under **Pi hotspot**. Switching panels leaves the routes and active
   connections unchanged. The built-in panel owns the camera hotspot settings.
   **Share internet with hotspot clients** is off by default. The
   setting persists across restarts and applies to both camera modes. It never
   enables forwarding on the recovery hotspot. NetworkManager provides DNS
   and IPv4 NAT. The helper allows forwarding through Ethernet or Wi-Fi
   default routes and blocks private IPv4 destinations. Available uplinks
   indicate local routes, not verified internet connectivity. Allow up to
   one helper polling cycle for route changes. Internet use competes with
   recording uploads for bandwidth.
4. Network shows radio link rates and five-ping samples to the gateway or a
   hotspot client, preferring the active publisher. Missing replies can mean
   filtered ICMP. The optional speed test sends 2 MB of synthetic data and
   downloads 4 MB from Cloudflare via the selected IPv4 uplink. It does not
   change system routing. Ethernet and USB uploads use normal OS routes.
5. Save the device name, then finish local setup or pair. In Video → Camera input
   select RTMP push. Choose the Pi address on the camera's network. For a new
   address, select **Use this URL** and save. The saved address stays visible
   while previewing another one. For a single URL field use the full RTMP URL,
   e.g. `rtmp://192.168.4.1:1935/live/court2` on the hotspot. For separate
   fields in XbotGo or OBS use
   `rtmp://192.168.4.1:1935/live` and key `court2`. Stop capture with Off.
6. For **Windows shared folder (SMB)** enter the PC address, dedicated account,
   password and `Recordings/court-2` relative to the share. Pre-create the folder
   and grant list, write and read access. Test connection and upload before
   saving. Upload testing leaves a unique small text file for inspection. Keep
   credentials private; rclone password obscuring is reversible. Use trusted Wi-Fi.
   Saving redirects the entire pending queue. No PC share is created by the Pi.

Before rollback turn off camera hotspot mode and confirm the normal admin
address works. Stop capture, verify outstanding uploads and follow the recorder
rollback below. A scoreboard rollback alone does not revert fixed helpers.

## Install a new device

The repository is private. A release bundle lets you install without putting a
GitHub credential on the Pi.

Transfer a trusted source archive containing the updated installer to the Pi
and extract it, or use an authenticated checkout. From the project directory
run the following command. Replace HU with the actual country of operation.
Omit the flag if the OS already has the correct global Wi-Fi country.

```sh
sudo bash scripts/install.sh --wifi-country HU
```

The installer builds and tests a new virtual environment, creates a dedicated
unprivileged `yscores` service user, starts the display, checks readiness and enables
startup at boot. A failed activation attempts to restore the previous running release.
It prints the local admin URL and the device's generated six-digit PIN.

Open **http://YOUR_PI.local:8080/** from a phone or computer on the same network.
If `.local` does not resolve, use the Pi's LAN IP. Setup and the idle logo alternate
the `.local` hostname and numeric admin addresses with the actual configured port.
Addresses use larger bold text, wrapping long names without cutting them off, and
refresh after a network change. Network in the unlocked admin also lists numeric addresses. Active match and
manual displays keep their scoreboard layout. A fresh device shows the Y-Sports
logo at 8% intensity until assigned. Each device gets its own PIN and settings.

Use a unique hostname such as `y-scores-5ea0` for each scoreboard. The app reads
the OS hostname; `pantracker` is not required. On the Pi, rename it with
`sudo raspi-config nonint do_hostname y-scores-5ea0`, then reboot. This is an
operator OS change; application updates and the installer do not rename devices.

The installer installs/enables Avahi for optional `.local` discovery. Client mDNS
support and local multicast forwarding are still required. Recovery hotspot isolation
intentionally blocks mDNS; use `http://192.168.4.1:PORT/` there. On normal Wi-Fi,
try the displayed numeric URL on another device first: if it works but `.local`
does not, check mDNS/client settings; if neither works, check guest Wi-Fi isolation,
VLANs or a client VPN. Sharing an SSID does not guarantee clients can reach each other.
`Y_SCORES_PORT` in `/etc/y-scores.env` is shared by the admin, network helper and updater;
the configured port must be free on the Pi, regardless of ports used on the client.

## Display control

The local admin has separate **Display**, **Manual controls**, **Video**, **Network**,
**Device**, **Y-Sports account** and **Software** pages. Choose System, Light or
Dark appearance in the header; appearance and language are saved in this browser
and do not modify display brightness or device configuration. First-time setup
guides the operator through Network → Device → optional account pairing, then
opens Display. Saving a name is required before the account step or completion.
If a new Wi-Fi connection needs confirmation, the Network page opens automatically.
The **Admin guide** shows page-specific help in English or Spanish. On narrow
screens expand it above the page. Video guidance follows the current input,
recording mode and destination. The [companion setup guide](docs/video-streaming-and-upload.md)
includes exact commands and host paths.

In **Network → Built-in Wi-Fi → Pi hotspot**, open **Show Wi-Fi QR and access
details**. The browser generates the QR locally from the authenticated setup
response, even without internet. Camera and temporary setup modes use the same
SSID and password. Scanning joins Wi-Fi only. Open the displayed address and
enter the separate admin PIN. Keep the QR private and close it when done.

Assign a match, follow a court or show a scoped schedule from Y-Sports management.
The local admin shows that assignment read-only; it has no platform match/court
pickers or match UUID fields. The local `/api/config` rejects cloud selection
modes and IDs, and catalog endpoints are removed. The device fetches central
assignments and content through its authenticated outbound connection.

Local backup modes are **Manual**, **Logo** and **Blank**. Selecting and saving one
takes local control. Reconnection never interrupts this choice; explicitly choose
**Display → Return control to Y-Sports** when ready. Returning pauses the local manual clock.
Saving brightness, team orientation or timezone alone does not take control, replace an assignment
or pause manual play. A new device defaults to the logo.

Saved legacy Match/Court/Schedule configurations remain on disk for rollback,
but the new runtime does not browse or resume them. It waits on the logo for a
fresh central assignment; identity, PIN, network configuration and manual state
are unchanged. Manual/Logo/Blank takeover persists across restart.

Unpaired, revoked, disabled or disconnected devices cannot display platform data.
Platform authorization expires after at most 35 seconds without successful status.
Manual backup remains independent, including on the recovery hotspot.

For a local friendly game, select **Manual** in Display and save. In **Manual
controls**, enable **Friendly game controls** on the scoring tablet. Each team
has goal controls and a **+ 2 min** button for a team suspension without a
shirt number. Use the minus goal button or remove the individual suspension to
correct an entry. Suspensions advance with playing time. Switching desks on
the tablet keeps the same game and clock.

To stream a manual game, open **Show OBS browser source URL** from the unlocked
manual desk and paste the complete URL into an OBS Browser Source on the same
LAN. Open the desk using the Pi address reachable from the OBS computer.
The link grants read-only access to the local score, period, clock and penalty
timers. The overlay clears when manual mode ends or its connection drops.
Keep the link private. The key is stored under the device state directory and
survives service restarts. These manual games are local only.

### Full display test

In the PIN-protected local admin, open **Display → Full display test** and choose
**Start display test**. The one-minute sequence identifies logical panels **1 (left),
2 (center), 3 (right)** individually, with a border and a TOP arrow to check orientation.
It then shows red, green, blue, cyan, magenta, yellow, white and black on all panels,
followed by matching hue sweeps and grayscale ramps, an alternating single-pixel
checkerboard, and moving rows and columns across the whole display.
Use the live preview and phase label to compare expected colors and panel positions.

The test uses the saved LED intensity and the configured panel order, rotations and
RGB/BGR pinout in both parallel and chain wiring. Numbers describe the intended
left-to-right display, not cable port numbers. Incorrect positions or orientation
indicate that the installation mapping needs adjustment; wrong primary colors can
indicate an incorrect pinout. Black checks for pixels stuck on, and the checkerboard
and moving lines help reveal missing pixels, rows, columns or panel seams.

**Stop test** ends it early; otherwise the current display returns after 60 seconds,
even if the browser closes. Match clocks and platform assignments continue while
the test is showing. Use it between games. It does not change saved settings or
take platform control, and a restart clears it. Software activation waits while the
test is active. No migration is needed; normal installation and rollback preserve
device settings, PINs and `/etc/y-scores.env` as before.

### Local handball control

Unlock with the existing device PIN, open **Display**, choose **Manual**, then
**Save display settings**. Open **Manual controls** and use **Basic setup** to
select Handball, name both teams, choose period duration
and count, count up/down, timeouts allowed per team per match, and timeout/penalty
duration. Defaults are two 30-minute periods, three timeouts per team, 60-second
timeouts and 120-second penalties. Saving setup preserves an existing score;
**Reset match** clears goals, penalties, timeout use and the clock, keeping setup.

**Match controls** offers goals +/−, start/pause, next period, team timeouts and
numbered player penalties. Penalties count down only during playing time and
carry across periods. A timeout pauses the clock and consumes one allowance;
expiry or End timeout leaves the clock paused until Start. Undo timeout count
corrects the allowance; End timeout separately ends an active countdown.
Remove a penalty with its × button. In Match controls, **Display time (mm:ss)**
sets the exact time shown on the board, in either count-up or countdown mode,
within the configured period length. Pause and end any timeout before editing.
Clock corrections do not change already-served penalty time. **Reset clock**
returns to the start of the current period while keeping goals, penalties and
timeout counts. **Reset match** clears match state while keeping its setup.
Both reset actions open a confirmation dialog with Cancel as the initial focus.
Pause and end any timeout before changing periods, setup or resetting.

Local games are stored in `/var/lib/y-scores/manual-match.sqlite3`. Both desks
use the same active game. Each scoring action commits the updated match and an
ordered event with a stable ID in one SQLite transaction before the Pi confirms
the action. **Reset match** archives the game and opens a new game with the
same settings. In **Manual controls**, open **Local match history** to see
active and archived scores. **Event record** opens the authenticated JSON
history, including the state after each action. Each page contains up to 50
events. Append `?after=<nextAfter>` to the game URL to read the next page.

The running clock checkpoints roughly every five seconds during normal display
operation. After a restart the clock is paused at its last saved position.
Active timeout countdowns are cleared, and scores, timeout use, and suspension
time are retained. The next control action requires the current match revision.

On first use the Pi imports any existing `manual-match.json` as the starting
snapshot. Earlier individual events cannot be reconstructed. After each commit
the service refreshes that JSON file for rollback to a version with Manual
support. A mirror-write error in the service log means the legacy file may
lag the database. On returning from an older release, a newer JSON revision
is imported as a separate game and the previous history is retained. Before
rolling back to a release without Manual support, apply Logo first.

For a consistent backup while scoring continues, use SQLite's backup command
on a Pi with the SQLite CLI installed, for example
`sudo sqlite3 /var/lib/y-scores/manual-match.sqlite3 ".backup '/mnt/backup/manual-match.sqlite3'"`
with your backup drive mounted at `/mnt/backup`. Store the copy privately.
The journal and JSON mirror on the Pi share a failure domain. An off-device
copy is needed to recover from loss of the Pi's storage. The local journal and prepared roster are stored separately.

### Prepare a fixed match roster

Install the updated Y-Sports backend and management app, then update the Pi.
In management assign **This match** and select **Save this match roster on the
device for offline use**. With the Pi online, even during local scoring,
the next heartbeat downloads its teams, player IDs, display names and shirt
numbers. Confirm both teams in **Manual controls > Prepared match roster**
before disconnecting from the venue network. The local admin PIN is required.

The Pi retains one roster in `/var/lib/y-scores/prepared-roster.json` across
outages and reboots. While the opt-in assignment is in place, heartbeats refresh
the saved participants when they change. The Pi removes the copy when it learns
the assignment or owner has changed, or when the operator disables the platform
connection. An offline device receives remote changes when it reconnects.
Older releases ignore the roster file during rollback.

### Upload a local match to Y-Sports

1. Install the backend with Flyway migration V69 and the matching management
   app, then update the Pi. On a fixed match assignment, enable both offline
   roster preparation and **Allow this Pi to upload the match protocol and
   final score**. Prepare it while the Y-Sports match operations stream is at
   revision zero. Use the Pi desk for scoring throughout this match.
2. On the Pi, open **Manual controls**, check both rosters and choose
   **Start match protocol**. Confirm local display control. This archives
   the previous local game, starts at 0-0 with the clock paused,
   pins the teams and roster, and keeps the configured local timing settings.
   The Pi can start with the downloaded permission while offline.
3. Score locally. Select a player on the team's panel to credit a goal or
   penalty. While connected, the Pi sends ordered batches from SQLite.
   In Y-Sports, the match's **Devices** tab shows the uploaded event history
   with the score and clock at each event. On the Pi, open **Local match
   history** to see how many events Y-Sports has acknowledged. If a response
   is lost, the Pi resends the same IDs. The server verifies duplicate contents
   and commits each batch atomically.
4. Pause the clock, end any timeout, check the score and select **Finish and
   upload final score**. The official result updates when Y-Sports receives
   the finish event. Competing cloud protocol changes cause a conflict that
   leaves the Pi recording available for review. During play the uploaded
   event history and the local OBS source show the Pi score.

Upload progress survives Pi restarts. A finished game can drain its queue
after the device moves to another fixture under the same ownership. Removing
upload permission on the same match stops further uploads. Ordinary manual
games and roster-only assignments stay local. Keep the SQLite database when
rolling back; older Pi versions do not process pending uploads. Finish any
active assigned recording and check its acknowledgements before rollback.

In **Display**, **Swap teams on the physical scoreboard** is enabled by default
for a board facing opposite the official. Disable it and choose **Save display
settings** if the installation needs the protocol order. Each team's name, colour,
score, timeout markers and penalties move together; text stays readable and the
centre clock stays in place. The device setting applies only to the Pi scoreboard
for live and manual matches, plus its local hardware preview. For live matches,
**Swap sides** on the protocol desk also flips the scoreboard and OBS stream order.
The scoreboard combines this shared match orientation with its saved device setting,
so an opposite-facing board retains that relationship after each desk swap. Team
identities and match data remain unchanged. Manual controls and schedule listings
retain their original order. The device choice does not change platform control.
Older servers without the shared orientation field retain the existing device order.
New and existing installations without a saved orientation default to swapped
sides. Explicitly saved choices are preserved. The installer needs
no new options. Orientation is saved in `state/display-layout.json`; preserve it
with the other device state. Older releases ignore this file during rollback and
show the original order; upgrading again restores the saved orientation.

The page includes a live preview, intensity control and schedule timezone. Settings
are saved when you choose **Save display settings**. Names, scores and timeout markers use
the effective match colours chosen on the protocol desk: Team A defaults to its
home kit and Team B to its away kit, falling back to home if no away colour exists.
Match-only colour overrides refresh every two seconds without interrupting the
clock feed; a failed refresh retains the last palette. Colours stay attached to
team identities when either the desk or the device swaps display sides. Older
servers providing only `home_color` keep that colour for each team. Schedule
listings remain unchanged. For near-black colours (all RGB channels below 60/255), names
and used timeout markers turn white, while scores keep their team colour with a
one-pixel white outline. Team colour data is unchanged. Three centred 6-by-2-pixel
timeout markers appear without a TO label, with two blank pixel rows before the
penalty area. Up to three penalty rows remain visible, cycling when there are more.
Each penalty row aligns the player number to the left and the timer to the right
of its team's panel.
The main clock uses a 60-by-28-pixel text area, keeping its top position at row 14.
Two-pixel-high period markers fit the configured regular period count (1–10);
the current period is white and the others are dim. Overtime
uses an OT1/OT2 label, and configurations above ten periods use a compact period
number. Long clock values are fitted to the same width within the centre panel.
Timeout seconds appear alone below the match clock in the requesting team's
colour, with a white outline for near-black colours. There is no TO label, arrow, team
name or progress bar. A missing timeout team uses neutral yellow instead of
guessing a side; incomplete event history hides the timeout. Manual mode passes
its configured period count and timeout owner to the same renderer.
Clock semantics are unchanged: elapsed match time still resets for the next
period. The planned cumulative-clock work for the server and Management is in
[the Y-Sports handover](docs/y-sports-cumulative-clock-handover.md).
Both penalty counters use the same yellow RGB value; physical
colour consistency still depends on the panels and pin mapping. Intensity is not a
hardware current limiter.

Platform court resolution happens on the server using typed scope and an operating
window. The Pi receives the effective match. Match snapshots poll at 200 ms;
network latency may cause small clock corrections. Timers freeze and show OFFLINE
after 15 seconds without a fresh snapshot. Driver refresh is measured independently
of the approximately 20 Hz content loop. The Pi never writes match data.
Each frame uses one match snapshot and one sampled age for its clock, penalties
and timeout countdown. Penalty digits sample their remaining time at the match
clock's whole-second boundaries, so all running timer digits tick together even
when penalties started at different fractions of a second. This display-only
sampling can lag the independently rounded countdown by less than one second;
expired penalties still disappear on the first frame at or after their exact
deadline. Scores, new penalties and corrections appear immediately. Pauses freeze
the match clock and penalties. Live penalty digits retain their displayed deadline
across feed refreshes, preventing timing jitter from adding extra ticks or making
an unchanged penalty count backwards. Expired rows stay hidden until a genuine
clock or penalty correction makes them active again. During a timeout,
only the timeout countdown continues. Manual displays use the same sampling for
count-up and countdown clocks, without changing stored deadlines, served penalty
time or control API values.

## Device configuration and operation

Long team names above the score scroll one pixel at a time at 12 pixels/second,
after a one-second pause for a newly displayed name. Each name is clipped to its
own 64-pixel panel; names that fit remain centered and stationary.
Dim team colours, including saturated deep blue, are lightened toward white
using a perceived-brightness floor for names, scores and timeout digits. This
preserves their hue and leaves saved team colours and panel brightness unchanged.
Near-black teams retain white labels and outlined scores for contrast.

For a direct development deployment, stage a separate `test-<UTC timestamp>`
directory under `/opt/y-scores/releases/`, retain the current runtime dependencies,
and run the display/platform tests before switching `current`. Keep the old
release as `previous` and verify `/healthz` after restarting `y-scores`. Preserve
`/var/lib/y-scores` and `/etc/y-scores.env`; do not publish the test build through
the official updater. A `TEST-BUILD.txt` marker identifies the direct test release;
its official release metadata is retained. Restore the prior code with
`sudo bash /opt/y-scores/current/scripts/rollback.sh` if necessary.

| Location | Purpose |
|---|---|
| `/opt/y-scores/releases/` | Versioned code and isolated Python environments |
| `/opt/y-scores/current` | Active release symlink |
| `/opt/y-scores/previous` | Previous successful release |
| `/var/lib/y-scores/device-config.json` | Saved backup mode, intensity/timezone and preserved legacy selection |
| `/var/lib/y-scores/admin-pin.txt` | Device PIN; readable only by the service user/root |
| `/var/lib/y-scores/manual-match.json` | Legacy-compatible copy of the active manual game |
| `/var/lib/y-scores/manual-match.sqlite3` | Active and archived local games, committed scoring events and clock checkpoints |
| `/etc/y-scores.env` | Port, bind address, API URL, panel order/rotation/pinout |

The default port mapping preserves the prototype: port 1 = right rotated 180 degrees,
port 2 = centre, port 3 = left. Edit `/etc/y-scores.env` for another arrangement;
`Y_SCORES_ORDER` lists logical tiles 0/1/2 for each port and `Y_SCORES_ROTATE` lists
each port's rotation. Changes take effect on service restart. The installer leaves
this file and all saved state intact on subsequent runs.

```sh
sudo systemctl status y-scores
sudo journalctl -u y-scores -n 50 --no-pager
sudo systemctl restart y-scores
sudo cat /var/lib/y-scores/admin-pin.txt
```

The PIN protects local control, with limited login attempts and 12-hour sessions.
This HTTP admin is intended for a trusted LAN; do not expose it through router port
forwarding. Restarting the service invalidates browser sessions but preserves the PIN.

### Logo repeatedly returns / platform appears offline

First distinguish a device reboot from a platform reconnect:

```sh
uptime
systemctl show y-scores -p NRestarts -p ExecMainStartTimestamp
sudo journalctl -u y-scores -n 60 --no-pager
curl -fsS http://127.0.0.1:8080/healthz
```

If uptime and the service start time remain stable, inspect the connection error
in the unlocked local admin. A heartbeat conflict can leave older clients cycling
between the assigned display and the fallback logo. Restarting `y-scores` once
opens a fresh telemetry session; install the reconnect fix to prevent recurrence.
The fixed client retains increasing report sequences when reopening the same
session and only sends an applied acknowledgement consistent with its current
display report. It still falls back to the logo when platform access is lost.
Use the normal installer and rollback procedure; preserve device identity, PIN,
settings and `/etc/y-scores.env`. Do not unpair or delete state for this symptom.

## Optional Reolink controls

This is a separate systemd service. The normal install and video installer
do not install it. Other Pis need no camera profile, driver or extra daemon.
Install an admin release with the Reolink menu hook first. From a full
source checkout on the target Pi run:

```sh
sudo python3 scripts/install-reolink.py
systemctl status y-scores-reolink.service
```

Installation requires no camera connection or credentials. Open **Reolink**
in the admin on a trusted private network. The local admin uses HTTP, so use
a protected connection such as an SSH tunnel on untrusted networks. Enable
HTTPS CGI on the camera and enter its LAN IPv4 address, independently verified
SHA-256 certificate fingerprint, camera username and password. **Sign in and
save** verifies the camera over pinned HTTPS before replacing the stored login.
**Change camera login** updates what the Pi uses, without resetting the camera.
Show/hide applies only to a newly typed password. Existing passwords are never
sent back to the browser.

The Reolink page uses one live viewer at a time. Enable camera RTSP on port
554 and use the H.264 substream. FFmpeg on the Pi forwards video without audio
or transcoding. The browser needs Media Source Extensions with H.264 support.
If startup fails the page falls back to snapshots. Leaving the page stops
the preview. The separate Video preview still runs for ten seconds.

Under **Reolink → Motion**, draw minimum and maximum example boxes and
enable detection once. The Pi saves both guides and the switch across restarts.
On first setup, open the browser and address used for calibration to import
an existing valid pair of guides. Check the guides before enabling detection.
The Pi samples the camera substream five times per second even after logout.
Open pages draw live boxes over the video. A banner above the preview appears
after one second of sustained motion and clears after one quiet second.
Enable **Sound on motion** in each tab that should chime once per event.
Detection pauses when the gallery reaches 200 events. The Pi saves boxed
start and end JPEGs in the Reolink service state directory (motion.sqlite3).
The Pi holds about ten seconds of compressed main video in memory (16 MiB cap).
After a second of sustained motion, it saves the original start time and a
boxed preview. A background worker uses FFprobe and FFmpeg to replace each
start and end preview with the closest available main-stream image. Stream
timing can differ. If decoding fails or falls behind, the preview remains.
Tap an event to expand or collapse its images. Tap an image to open it in a
new tab. Older events keep their original resolution. Clearing the gallery
also discards the end of any event already in progress. Monitoring stays
enabled and video recordings are unaffected.
The optional `y-scores-reolink-clock.service` compares clocks on first contact
and after each successful internet time update. Every ten seconds it checks
the local synchronization marker and retries pending reads if the camera was
unavailable. Within one second it leaves both clocks alone. For larger
differences, a successful systemd-timesyncd sync this boot makes the Pi the
reference. Otherwise the camera sets the Pi's system clock. Keep the camera
in the same local time zone. A camera with the wrong date can affect all Pi
timestamps while offline. Internet synchronization stays enabled. Existing
events retain their saved timestamps. **Reolink → Motion** shows the source,
destination and applied local time for each verified automatic correction
of two seconds or more. The history survives service restarts in the current
boot and clears on reboot. Checks without a correction add no entry.
Check the service result with
`journalctl -b -u y-scores-reolink-clock`.

To upgrade, update the main installation and rerun the Reolink installer above.
Before rolling back to a version without clock support, use the current
Reolink installer's `--remove` option to remove the helper and its unit.
The main virtual environment supplies NumPy and Pillow. For rollback, restore
the previous main release and rerun its matching Reolink installer, preserving
the service state directory. Older releases require an open browser for detection.

The service stores the reusable login as plaintext in a private 0600 file
at /var/lib/y-scores-reolink/login.json in its systemd StateDirectory (0700).
Protect the Pi's storage and backups. Root policy lives in
/etc/y-scores-reolink.json (0600) and reaches the service via LoadCredential.
The admin forwards requests through /run/y-scores-reolink/control.sock.
The menu requires both the installed unit and panel script. If the service is
stopped, the menu stays visible but requests report unavailable.

Rerun the installer to upgrade without replacing the login. To uninstall run
`sudo python3 scripts/install-reolink.py --remove`, then refresh the page.
The login and policy remain for reinstallation. Remove both separately when
retiring the Pi. Reinstall from the previous checkout to roll back.
Run module tests with `python3 -m unittest discover -s modules/reolink`.

Reload the admin page. Reolink uses channel 0 on the configured camera, which
may differ from the Video source. While visible, the page requests successive
JPEG snapshots. Each Apply writes that section and reads it back. Depending on
firmware, available settings include infrared Auto/Off, spotlight state and
brightness, image adjustments and stitching. Use Reload to discard edits.

Light separates infrared Auto/Off from spotlight Off, On now, Smart night
and Timer. Times use the camera clock and can cross midnight. Storage shows
camera card usage separately from Pi recordings. In /etc/y-scores-reolink.json
set `"fingerprint"` to the camera's lowercase SHA-256 hex without colons for
device-specific overrides. Set `"schedule_mode": 2` only for firmware confirmed
to use 2 instead of the default 3. To permit **permanent erasure**
of the camera card, verify the single storage ID on a standalone camera first,
then add `"sd_id": 0` using its actual numeric ID. Never use an NVR. For Duo
firmware whose own web client uses the volume number as the format ID, also
set `"sd_use_number": true` after verifying that mapping. This requires a
single mounted volume of storage type 2 with a matching number and no conflicting
ID. The number identifies the slot, so verify the inserted card before erasing.
Remove both SD options to disable formatting. Typing FORMAT requests a full format.
Check the result in the camera before retrying. Pi recordings are separate.
Restart y-scores-reolink.service after editing this policy.

## Optional court video recorder (Pi 5, dedicated drive installation)

In **Video → Recorder status**, select **Preview video (10 seconds)** after saving the camera.
One signed-in viewer at a time can see silent, full-resolution JPEG frames at up to 4 fps.
Allow up to 12 seconds for the first frame. Stop the preview early with **Stop preview**
or leave Video. No preview files are saved or queued for delivery.

During capture the preview reads the ongoing recording, so it can lag behind live action
or wait for a keyframe. Otherwise it opens the saved USB or network input temporarily.
An idle RTMP listener needs the camera to publish during that window. Stop an idle preview
before starting a recording so the USB device or listening port is free. On upgrade install
the updated y-scores.service unit and restart the admin service for USB video group access.


The separate `y-scores-video.service` copies one encoded camera stream with FFmpeg.
Use H.264 with AAC or no audio, and a keyframe every 1–2 seconds. It keeps the
original picture without burning in the overlay. Scoring works independently.
Video is off by default. Allow about 3.6 GB/hour at 8 Mbit/s.

1. Install or update the scoreboard with `sudo bash scripts/install.sh` from
   this checkout first, including its systemd unit. Existing devices keep
   their settings, PIN and `/etc/y-scores.env`. Use a separate ext4 SSD
   mounted at `/mnt/y-scores-video`. Configure a persistent mount using the
   SSD's UUID in `/etc/fstab` with `nofail` so scoring can boot without it.
   Check `findmnt --mountpoint /mnt/y-scores-video` before proceeding.
2. Run `sudo bash scripts/install-video.sh` to install FFmpeg, rclone and
   the separate worker. No video environment file is required. Unlock the
   local admin and open **Video**. Use an isolated, trusted network for
   setup. The local admin uses HTTP, including for credential submission.
3. Under **Camera input**, enter the court ID and select one camera.
   For **Android phone via USB**, use one authorized phone with a compatible
   rear camera (camera 0, 1080p30 H.264, video only). Enable USB debugging,
   approve this trusted Pi and close other camera apps. Choose the Android
   input, save and test Preview. USB debugging grants the Pi broader device
   access. Revoke authorization on the phone when retiring the setup.
   The optional transport requires the updated admin and video worker.
   Install from the checkout with `sudo bash scripts/install-android.sh`.
   To roll back, first select another source, then run
   `sudo systemctl disable --now y-scores-android.service`. Keep the Python
   adapter installed with the matching recorder even when transport is off.

   For **USB camera**, connect a webcam or a compatible phone
   with a data cable. On the phone select Webcam in USB options. Charging,
   file transfer and USB tethering do not expose a UVC camera. Select the device
   in the refreshed list and save. No URL is needed. Keep the same USB
   port across restarts. On systems without stable by-path links, recheck
   the selected video number after reconnecting. The worker retries when
   the selected device returns. FFmpeg uses the default V4L2 capture mode
   and encodes video only with libx264. Check CPU usage and playback on
   the target Pi. Test with Continuous, then switch to Off.
   Existing installations must update both the admin and the separate
   video worker. Rerun the video installer with the same storage option
   as before so the worker gets the video group. To roll back, switch
   to a network source and save before restoring the previous worker
   and admin. The installer preserves the existing recording queue.

   For RTSP or RTMP pull, use the camera address, for example
   `rtsp://192.168.10.20:554/stream1`. For RTMP push, enter the Pi's
   dedicated LAN listener URL, for example `rtmp://192.168.10.5:1935/live/court`.
   Set OBS server to `rtmp://192.168.10.5:1935/live` and key to `court`.
   Start recording before publishing and enable publisher reconnect.
   The listener has no authentication. Restrict TCP 1935 to the camera.
   URLs are visible in local FFmpeg process arguments. Use a dedicated
   read-only camera account. Leave a saved URL blank to keep it.
4. Under **Footage delivery**, select **Local storage only** to keep files
   queued, or **Google Cloud Storage** to select a service account JSON
   key and enter an existing bucket and prefix such as `my-bucket/court-1`.
   Allow listing, writing and reading for verification. A saved key is
   retained when switching modes. For an existing **rclone** connection,
   enter a destination such as `archive:folder/court-1`. Custom remotes
   require one-time provisioning in `/var/lib/y-scores-video/rclone.conf`
   as `yscores`. Enable host-key checking for SFTP.
   Set the speed limit, then choose **Save video settings**. Changing the
   camera or court restarts capture. A transfer already underway finishes
   at its previous destination. **All queued footage** follows the new
   destination. The remote server handles scoreboard graphics, intros
   and commercials using the raw footage and separate match protocol.
5. Choose a recording mode and apply it. The dashboard refreshes every
   three seconds. Check session time and size, storage space, court and match,
   queued and verified segments, current transfer, speed, ETA when available,
   verification and retries. Verified counts cover files still on this SSD
   across destinations. A successful save does not test cloud access.
   **Continuous** captures until switched off, including after reboots.
   **Automatic** follows an effective platform match assignment, a prepared
   local game, or a friendly game once its clock starts. Pauses and halftime
   keep recording. Finish the assigned game, reset the friendly game, or leave
   the match display to end capture after a 30-second tail. A platform
   assignment alone may disappear during an outage. Use Continuous for
   uninterrupted court coverage or a local game for offline control.
   **Off** stops capture immediately and leaves uploads running.

### Docker receiver on a local PC

The [Docker receiver](receiver/README.md) accepts paired uploads and existing SFTP uploads.
On the PC open **Connect scoreboards**. Create a one-time invitation per Pi.
In **Video → Footage delivery** choose **Y-Scores Companion**, enter the
invitation, test the upload and save. This requires both the updated Pi
admin and video service. A scoreboard-only upgrade leaves the separate
recorder unchanged.
Its dashboard controls preview assembly, reconnect handling, the idle cutoff
(default five minutes) and output subfolders. See the [complete setup guide](docs/video-streaming-and-upload.md)
for camera settings, storage paths, diagrams, testing and migration. The Pi
can keep recording while the receiving computer is offline.

### Transfer, recovery and rollback

The SSD's `recordings/` directory holds approximately one-minute MPEG-TS
segments cut at keyframes. Each `.ready` directory contains `video.ts` and
`metadata.json` with session, sequence, media interval, court and observed
game identifiers. Times are Unix seconds from the Pi. First data and file
write times are approximate. Check camera delay and Pi clock before aligning
the match journal. A reconnect starts a new session. Interruptions can leave
gaps. Recovered partial files have `interrupted=true` and need review.

The worker retries failed segments after 30 seconds and rescans the queue
on restart. Each remote directory uses the segment name without the suffix.
For rclone, immutable copy followed by a full read-back check marks the local directory
`.verified`. This consumes download bandwidth as well as upload bandwidth.
`VIDEO_BWLIMIT=1M` limits rclone to 1 MiB/s. Allow for both passes or
expect a backlog. A failed transfer can restart from the segment boundary.
Nothing automatically deletes footage. After checking the archive, open
**Video → Free up recording storage** and keep **Verified uploads only**
selected. Review the eligible segment count and estimated size, then confirm
deletion from the Pi. **All (development use only)** requires a second confirmation and deletes local video including pending uploads, transfers and the current recording. Capture briefly closes and starts a new session if enabled. Data already sent cannot be recalled. Review this option before production use. If the list changes,
review the refreshed totals before retrying. The controls require the updated
admin and video worker (rerun the video installer with the original storage option).
Capture pauses below 2 GiB free on an SSD or 10 GiB on system storage. If the SSD
was missing at boot, mount it and restart the video service.

Before a tournament, check `systemctl status y-scores-video`, record through
a WAN outage, restore connectivity, play the remote copy and check panel
refresh, clock and scoring during transfers. For a desktop loopback test
with FFmpeg, ffprobe and rclone on PATH, run
`Y_SCORES_VIDEO_TEST=1 python -m unittest test_video_recorder`.

The worker is installed separately from application releases. Rerun
`scripts/install-video.sh` with sudo from the desired checkout to upgrade or
restore it between matches. When migrating, preserve the SSD, optional
`/etc/y-scores-video.env`, rclone configuration, and both `video-mode.json`
and `video-settings.json` in `/var/lib/y-scores/` privately. The latter
contains credentials in plaintext. Existing environment values supply defaults
until overridden in the UI. Older workers require the environment file and
ignore the UI settings. Check the old destination before restarting uploads.
Before rolling back to a release without video controls, switch video off
and run `sudo systemctl disable --now y-scores-video`, then use the normal
scoreboard rollback. Disabling the service retains the queue and credentials.

## Daisy-chain wiring

Power off the Pi and panel supply before changing ribbon connections. Connect
bonnet **port 1 → left panel IN → left OUT → centre IN → centre OUT → right IN**.
Leave bonnet ports 2/3 disconnected. Each panel still needs its own 5 V power feed;
HUB75 chaining does not distribute the panels' main power.

Set these values in `/etc/y-scores.env` and restart `y-scores.service`:

```sh
Y_SCORES_TOPOLOGY=chain
Y_SCORES_ORDER=2,1,0
Y_SCORES_ROTATE=180,180,180
```

These values correct the observed prototype chain: transmitted tiles appear in reverse physical order, and all three panels require 180-degree rotation. Order and rotation entries
refer to positions along the chain, starting at port 1. Parallel mode remains the
default for existing installations; its entries refer to bonnet ports instead.
The driver uses a 192x64 framebuffer and two RGB lanes in chain mode; parallel
uses a 64x192 framebuffer and six lanes. The logical preview remains 192x64.
Chaining offers less refresh headroom; verify flicker on the actual panels.

Both entry points accept `--topology chain --order 2,1,0 --rotate 180,180,180`.
To return to the original wiring, power down and restore the three separate ports,
then set topology `parallel`, order `2,1,0`, rotations `180,0,0`. Software rollback
alone does not restore wiring or environment settings; do both deliberately.

## Updates and rollback

Revoked account credentials cannot generate a pairing PIN. For account changes
use **Unpair device** in Y-Sports; **Revoke credential** is for lost/compromised
credentials and needs the recovery procedure below.

### Recover a revoked credential

1. An administrator opens **Management → All devices → the revoked device →
   Generate recovery code**. The twelve-digit code is bound to that device and
   valid for ten minutes; generating another invalidates the earlier code.
2. Unlock this Pi's local admin with its existing six-digit admin PIN and enter
   the code under **Recover a revoked credential**. Recovery replaces the
   platform secret and clears ownership, while preserving the locked device ID,
   name, local admin PIN, display/manual state, networking and audit history.
3. Choose **Generate pairing PIN**, then enter the new eight-digit PIN in
   Y-Sports **My devices → Add device** for the intended account.

The revoked secret stays invalid. A code alone is not the new platform secret;
the Pi generates a fresh random secret privately, saves a pending candidate
before transmission, and commits it only after server confirmation. If a
response is lost or the Pi restarts, it tests the candidate with an authenticated
status request before retrying. Neither persistent secret is returned to the
browser, and the recovery code is not saved on the Pi. A failed code preserves
the old identity and pending candidate for a safe retry. No reset by name/UUID
and no automatic reactivation of revoked credentials is supported.

This requires the Y-Sports backend/management recovery release (Flyway V58) as
well as the Pi update. Updating only the Pi cannot authorize recovery on an older
server. Keep both secrets' protected state during a rollback with recovery pending;
older software cannot complete the pending operation.

### Software updates

Download and extract a newer release into a fresh folder, then run its installer.
For a clean clone, `git pull --ff-only` followed by `sudo bash scripts/install.sh`
is also supported. Settings and the PIN remain in `/var/lib/y-scores`; an update
builds its environment before stopping the display. Previous releases are retained.

```sh
sudo bash scripts/rollback.sh
```

Rollback switches to the previous code/environment and checks readiness; it does not
rewind device settings. Compatible helper releases restart the helper after a
successful rollback; rolling back before the setup bridge disables the helper
while retaining network profiles/credentials. Re-enable it through a bridge
installer when returning to a compatible release. Back up `/var/lib/y-scores` and `/etc/y-scores.env` separately
if you need a complete device backup. Never put these files in Git.

## Migrate the original prototype

On the original device only:

```sh
sudo bash scripts/install.sh --migrate-from /home/zeller/scoreboard-test
```

This copies only the saved config and PIN if the new state files do not already
exist. After building and testing, it stops `scoreboard-device.service`, starts
`y-scores.service`, and disables the old service only after a successful health
check. Original prototype files remain available. A failed first activation restarts
the old service if it was running.

## Desktop preview and tests

```sh
python -m venv .venv
# Activate .venv using your shell's activation command.
python -m pip install -r requirements.txt -r requirements-release.txt
python -m unittest discover -p 'test_*.py'
python device_admin.py --no-hardware --bind 127.0.0.1
```

Bundled fonts/assets mean no separate emulator checkout is needed. Desktop state
is ignored under `state/`. Raspberry Pi dependencies are in `requirements-pi.txt`.
CI runs Python tests, JavaScript syntax and shell syntax checks; physical GPIO,
colours and network timing require device testing.

## Portable stand

Each P2.5 64x64 panel is 160x160 mm; three form a 480x160 mm display before the case.
The intended enclosure has three detachable sections, the Pi and bonnet behind the
centre section, removable side sections, and a separate power supply. Each side
needs its own power and data connection. Feet/kickstands should support upright or
slightly tilted desk placement. There are **no printable enclosure CAD/STL files yet**.

See `THIRD_PARTY_NOTICES.md` for font and brand-asset provenance.

## First-time setup and account pairing

New devices show paged local setup instructions and their unique six-digit admin
PIN on the physical panels until setup is completed. Open the local hostname/IP,
unlock, save a device name, optionally generate an eight-digit pairing PIN and
enter it in **My devices** in Y-Sports management. Then finish setup and choose
local display settings. There are no QR codes or public discovery directory.
The pairing PIN is temporary and separate from the local admin PIN. The first
signed-in account redeeming it becomes the owner. Restart or a lost claim response
requires a new PIN; the device secret is never sent to the local browser.

To change the local PIN, open **Device → Change admin PIN**, enter the
current PIN and repeat the new six-digit PIN. This signs out every browser
on the scoreboard. On a private computer you can use the browser password
manager if it offers to save the PIN for this address. The admin page
uses HTTP, so only use it on a trusted network.

In **Video**, the saved camera host and port are visible. **Show full URL
and credentials** reveals the path, query and any embedded password for
30 seconds. Choose **Replace URL** while it is visible to edit the existing
address, or start with an empty field while it is hidden. **Keep saved URL**
cancels the edit. Save video settings to apply changes. Windows share
passwords and Google private keys can be replaced without displaying them.

The advanced UUID field is editable until the first identity save, then locked.
Renaming changes the metadata revision. The protected, versioned
`/var/lib/y-scores/device-identity.json` stores identity and the random device
credential independently of the legacy display config. Bootstrap retries reuse
that credential. Never delete it to work around a registration conflict: contact
a platform administrator for assisted recovery. Registration and ownership are
separate. A bootstrap conflict stops this worker's outbound registration retries
until restart and reports operator recovery; a temporary connection failure still
retries with the same identity and credential. Do not repeatedly restart a board
to work around a conflict.
Existing devices keep their display settings and PIN and skip initial
credential disclosure; save a name in the setup panel before linking an account.

The account connection switch enables registration, pairing/status polling and
heartbeats. Display control remains **local** in this release. Turning the switch
off first cancels a pending claim; it keeps ownership. Server errors are reported
without secrets. HTTPS is required unless explicitly enabling local development
with `Y_SCORES_ALLOW_HTTP_PLATFORM=1`. Configure the trusted API base in
`Y_SCORES_PLATFORM_API`; credential-bearing requests never follow redirects.

## First setup and Wi-Fi repair

The standard installer enables Wi-Fi management on new installations. It
needs package access, which can use Wi-Fi provisioned in Raspberry Pi Imager.
It checks NetworkManager, the managed adapter and regulatory country. It
preserves the country in `/etc/y-scores.env` and only appends it if unset.
Use `--without-network-helper` for intentionally unmanaged new devices.
Plain upgrades preserve existing enablement. Use `--enable-network-helper`
to enable it during a full upgrade. Validate WPA hotspot and checkpoint
rollback on the target hardware before shipping.

1. Power on the provisioned scoreboard. If a saved network connects, use the
   displayed address from that network and select **Continue to device**.
2. With no connection, allow 90 seconds after the helper starts. Join the
   displayed setup Wi-Fi and stay connected even if the phone reports no
   internet. With a USB adapter the dedicated hotspot can start immediately.
   The panels show its password during isolated first setup.
3. Open the displayed address, enter the admin PIN and choose the adapter.
   Use USB Wi-Fi to keep a dedicated built-in hotspot or **Home network**
   to join using the built-in radio. Reconnect and confirm when prompted.

### Repair an existing device

If Wi-Fi settings are unavailable, continue onboarding over the current
connection. An installer with Pi access can restore the service separately
from the updated source directory. Run between events because the restart
can interrupt Wi-Fi. Replace HU with the operating country or omit the flag
if already configured. Missing packages require access to package repositories.

```sh
sudo bash scripts/install.sh --repair-network --wifi-country HU
```

Repair keeps the installed app, saved profiles, PIN and identity. Update the
app separately for new diagnostic messages. The installer checks the service
socket as `yscores` after activation. If that check fails, the app stays
installed and the installer reports failure. Check `nmcli device status` and
`sudo journalctl -u y-scores-network -n 40` before retrying.

Install the helper and UI together. Existing explicit Keep hotspot on/off
settings migrate to **Hotspot only** and **Home network (no hotspot)** respectively.
Devices without a saved selection use the hardware default. Before rolling
back to an older helper, select **Home network (no hotspot)** and verify that `ysap0`
has closed. Keep the network state, PINs and `/etc/y-scores.env` intact.
On a Pi 5, verify that both interfaces use the same channel with `iw dev`,
then test RTMP ingestion while uploading over home Wi-Fi before field use.

After 90 seconds without an Ethernet/Wi-Fi link, it opens a unique password-
protected `Y-Scores-Setup-XXXX` network at `http://192.168.4.1:8080/` (or the
configured admin port). New recovery passwords contain ten random uppercase
letters/digits in two groups of five separated by a hyphen, excluding confusing
characters. The hyphen is part of the password. The panels show the key in a larger,
bold font; existing longer passwords appear across consecutive lines, joined without
spaces. The alternate page shows the recovery admin address. Existing credentials
are preserved, including their letter case. The password and SSID survive updates in the root-only
`/var/lib/y-scores-network/network-state.json`. nftables allows DHCP and the local
admin page and blocks SSH, IPv6 and forwarding from/to the recovery interface;
clients cannot use the AP to reach the venue LAN. The network password grants
network access; the local admin PIN still protects settings. Cloud outages alone
never open the hotspot. Use Ethernet if recovery hardware is unavailable.

Wi-Fi changes create a new NetworkManager profile and checkpoint while retaining
saved profiles. Passwords are supplied through mode-0600 keyfiles, never process
arguments/logs. Only WPA passphrase networks are supported in this slice. Hidden
SSID entry is supported; enterprise/open networks require provisioning outside
this UI. After switching, join the new network, reopen the local address, unlock
if needed and **Confirm this network works** within 75 seconds (less if connection
setup exhausted the checkpoint window). Confirmation
checks the candidate Wi-Fi UUID and IPv4 address; Ethernet alone cannot pass it.
An unconfirmed/failed change rolls back and deletes only its trial profile.
NetworkManager has an independent 120-second checkpoint timeout if the helper
dies; the protected journal removes interrupted trials on helper restart/reboot.
The AP retries saved networks after fifteen minutes without an authenticated
local admin action, then reopens after the grace period if needed. Status polling
and unauthenticated clients do not extend this idle period. **Open recovery
hotspot** is a local PIN-protected action. Isolation stays enabled throughout
Wi-Fi checkpoint testing, including helper failure and NetworkManager's automatic
rollback to the AP. Only station DHCP and local admin remain available during
that window; normal station networking resumes after explicit confirmation.

First-run panel pages display hotspot credentials when recovery is active.
After setup, active recovery still shows the hotspot password/URL on the panels,
but never the saved admin PIN. The recovery password/URL is also available to the
PIN-protected admin UI; retain a per-unit label as a backup. Verifying the physical
recovery journey is a hardware-pilot gate.

The helper uses a root-owned service and a local Unix socket restricted by file
permissions and peer UID to `yscores`; the app has no sudo/arbitrary-shell access.
No inbound cloud access to the Pi is needed. The local web server validates its
hostname/port and Origin, and session CSRF tokens protect mutations. If using a
custom local hostname, explicitly add it to `Y_SCORES_ALLOWED_HOSTS`.

Back up `/var/lib/y-scores`, `/var/lib/y-scores-network`,
`/etc/NetworkManager/system-connections` and `/etc/y-scores.env` privately. Never
clone a provisioned SD card as a factory image: credentials must be unique.

## Platform integration follow-ups

See [the implementation handover](docs/platform-integration-handover.md) for device
identity, account pairing, platform assignments, management UI and backend/API work.
Identity, pairing, health telemetry, authorized cloud assignments and scoped
match/schedule feeds are implemented. The backend resolves automatic courts.
Signed remote software updates remain a future slice.

## Refresh tuning

The prototype chain uses `Y_SCORES_COLOR_PLANES=6` and
`Y_SCORES_TEMPORAL_PLANES=1` in `/etc/y-scores.env`: about 69 Hz measured by the
driver, versus 44.6 Hz with the original 10/2 settings. This favours steady refresh
over colour precision, without temporal dithering. Check actual team colours and
dim indicators on the hardware; this is not a measured universal panel maximum.
8/4 measured about 83 Hz, but distributes low colour bits across multiple refreshes
and can cause brightness variation. Existing installations default to 10/2 if these
variables are absent. Restart the service after changing settings.


## Match Center device health and remote selection

The `display-health-v1` and `remote-selection-v1` capabilities enable the
Match Center Device tab. Authenticated outbound heartbeats report bounded
health observations every 15 seconds. The server opens a boot-bound telemetry
session; increasing report sequences reject old or reordered reports. No inbound
Pi control port or SSH credential is required for remote match selection.

Devices also open an authenticated outbound SSE connection to
`/scoreboard-device/control-stream`. A `control` event invalidates the cached
assignment: the Pi fetches `/status` and applies the normal authorization and
local-takeover checks. Push covers fixed matches, court routing, schedules and
temporary overrides through the same control path. Blank/manual remain local
controls. Old feed requests finish in the background during a switch.
The server also schedules notifications for assignment windows and temporary
override deadlines; the heartbeat remains a fallback if the stream is unavailable.
Idle stream comments do not refresh authorization; successful authenticated
status/heartbeat responses still determine availability. Reconnection uses
backoff and jitter, and a new connection requests current status to recover
missed changes. Heartbeats remain the 15-second fallback. Servers without the
endpoint continue working; devices retry discovery every five minutes.
Paired devices no longer fetch pairing status on every heartbeat. Match snapshot
polling remains at 200 ms; this change reduces pairing traffic and avoids fast
assignment polling, but does not yet replace live-score polling.

Roll out the server stream endpoint and its database migration before updating
devices, and disable proxy buffering for the stream. Existing installation and
rollback commands still apply: no device settings, PINs or `/etc/y-scores.env`
changes are required. Rolling back either side restores heartbeat-based switching.

The backend resolves fixed matches and typed court assignments. It returns an
effective match plus a separate control revision. The Pi acknowledges a revision
only after rendering that match (or the requested logo). Heartbeat visibility does
not prove that the LEDs, power or cabling are physically working. Frame age and
successful hardware-output age are distinct, and simulator output is explicit.
Unsupported CPU, system uptime and throttling probes remain unavailable. Health
reports exclude PINs, device secrets, network names, private addresses and logs.

Applying local Manual, Logo or Blank takes local control and cannot be interrupted
by a cloud assignment. Match/Court/Schedule selection is performed only in Y-Sports management. Legacy
selection settings are retained for rollback but no longer resume locally. Select **Return to platform
control** in the PIN-protected local admin to allow the next authenticated server
selection. The default logo on a new, unconfigured device does not block its first
assignment. Existing saved Manual/Logo/Blank settings migrate conservatively to
local takeover. Accepted control revision and takeover are kept separately in
`/var/lib/y-scores/device-control.json`; protect and back up this file along with
identity, PIN, display settings and manual-match state. Reboot does not resume a
cloud selection until a fresh authenticated server response authorizes it.

Upgrade the Y-Sports backend/management first, then the Pi with the existing
installer. Preserve all of `/var/lib/y-scores` and `/etc/y-scores.env`. An older
backend without telemetry sessions retains basic registration and pairing; newer
health and remote-selection features remain unavailable until it is upgraded.
The ordinary rollback script selects the previous release without removing new
state; older software ignores the extra control file. No network helper privileges
or configuration are changed by this feature.


Remote assignments fetch private match metadata, snapshots and operation events
through the scoped device-authenticated API. Each read rechecks the current desired
match and paired credential. Credentials remain bound to the configured HTTPS
platform origin and redirects are rejected. The standalone legacy public-match CLI keeps its anonymous transport; the
admin service uses authenticated platform content only. Capability changes on existing installations persist
a new metadata revision before transmission, so a lost upgrade response retries
the same revision without changing identity or device credentials.


### Remote schedule support

Court-follow assignments show an **UP NEXT** schedule between live matches within
their configured operating window. Finished/cancelled fixtures are omitted; a
live match automatically takes over. This requires the matching server change in
`y-sports-core` as well as the device update. Outside the operating window the
logo remains the fallback. Existing schedule freshness and assignment checks apply.
The logo screen displays numeric admin IP addresses only, never the optional
`.local` hostname (which remains available in the admin interface).

`remote-schedule-v1` adds an authenticated `GET /scoreboard-device/schedule`
feed. The server binds it to the effective typed scope, optional court and explicit
operating window, returns at most 100 fixtures, and supplies the control revision.
The Pi caps this response at 256 KiB, refreshes every five seconds, and accepts only
the current revision. It acknowledges SCHEDULE only after a fresh schedule frame
and successful physical output submission (simulator output remains explicit).
Schedule frames never infer a selected or rendered platform match from team names.
Schedule feed age is reported separately from frame and output age. Fetch failure
or data older than 15 seconds falls back to logo with unhealthy feed status. A
session, ownership or assignment change clears cached private fixtures. Temporary
MATCH overrides and Return to assignment preserve the server's base schedule.
Upgrade backend/management before installing this capability on the Pi.
# Verified remote application updates

Remote updating is an optional bootstrap component. Install it from a trusted
checkout on Raspberry Pi 5, aarch64, Raspberry Pi OS Trixie and Python 3.13:

```bash
sudo bash scripts/install.sh --enable-updater --trust-root /protected/root.json
```

The public root must come from the operator's reviewed TUF signing ceremony.
The installer checks its self-signatures, copies it once, and does not silently
replace an existing root. Signing private keys never belong on the Pi. Updates
remain unavailable until this real trust root, signed catalog and backend update
configuration are provisioned. The bootstrap installer can install dependencies;
remote jobs never invoke it, apt, a network pip install or release shell scripts.

Owners request approved Stable versions in Y-Sports; administrators manage
approvals, interruption and compatible downgrade. The Pi verifies signed TUF
metadata, expiration and rollback protections with `tuf==7.0.1`, and verifies
the exact archive length, hash, file manifest, platform and state format before
building an offline environment from hash-pinned binary wheels. Authenticated
downloads use only the configured Y-Sports proxy and never follow redirects or
send device credentials to GitHub. Archive links, devices, unsafe paths,
duplicates and oversized contents are rejected; free space is checked before
extraction. The persistent installed sequence prevents silent downgrade.

The updater runs independently from `/opt/y-scores/updater/`. The root network
helper also runs fixed bootstrap code in `/opt/y-scores/network-helper/`, so
application releases cannot replace either privileged service. The updater has
only `CAP_DAC_READ_SEARCH` to read the existing private device identity and PIN;
state permissions remain 0700/0600. Candidate renderer checks run as `yscores`
through systemd. Application activation and operator installers share
`/run/lock/y-scores-install.lock`.

Local admin shows update state and provides 1-hour/24-hour deferral and resume.
Manual, Logo and Blank takeover protects an intentional local event even when
the clock is paused. Active or unknown match state waits for idle; explicit
administrator NOW permission may interrupt that match, but cannot override a
local deferral or network operation. Immediately before stopping the display,
the updater reserves local controls and rechecks the current server lease,
ownership, cancellation, approval, exact installed version and activation
deadline. A disconnected authorization cannot activate an update.

Activation stops the sole hardware writer, switches the `current` symlink and
starts the new display. Success requires a minute of consecutive fresh renderer,
hardware output, authenticated admin and valid-state evidence within 90 seconds,
and unchanged device ID, credential, admin PIN and environment. Identity,
settings, manual state and network profiles stay outside releases. The installed
version and sequence are read from `app/release.json`; development installations
use `Y_SCORES_VERSION` only as a fallback.

The fsynced journal, TUF cache and safe public status live in
`/var/lib/y-scores-updater/`. Restart after power loss during stop, switch or health
checks conservatively restores the retained previous release before considering
another cloud job. Failed readiness automatically rolls back without depending
on the new app or cloud. `scripts/rollback.sh` remains an operator fallback and
keeps the fixed network helper. A rollback failure is retained as an explicit
failure; it is never reported as successful installation. Remote jobs update the
application only: OS/kernel, privileged helpers, services and TUF bootstrap
changes require an operator installation. Keep the last-good release and do not
manually delete updater journals or trusted metadata to bypass replay checks.

## Permanent application release publication

Numeric vMAJOR.MINOR.PATCH tags on main trigger the ARM64 release workflow.
Configure immutable GitHub releases, the pi-releases/pi-catalog environments,
three online TUF role secrets and the reviewed public update-trust/root.json
first. Keep the three root private keys offline and outside the checkout.

The workflow publishes the application archive, release.json and SHA256SUMS,
then commits signed metadata to updates-catalog. Daily metadata renewal does
not rebuild application files. If catalog publication fails after immutable
assets were published, use Recover immutable release catalog publication with
the existing tag; never replace published assets. Approve Pilot/Stable in
Y-Sports Management > Devices after catalog sync.

Operator tools: scripts/provision_update_trust.py provisions new trust;
scripts/renew_update_root.py performs threshold-signed expiry renewal with
unchanged keys. Both are offline ceremonies, never automatic Pi trust changes.
See the Y-Sports docs/scoreboard-software-updates.md runbook for the complete
production bootstrap, signing custody and Pilot hardware acceptance steps.
