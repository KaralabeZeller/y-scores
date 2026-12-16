set -eu
test -s /etc/receiver_keys
install -m 644 /etc/receiver_keys /etc/uploaders
mkdir -p /run/sshd /jail/incoming /library /growing
chown 10001:10001 /jail/incoming
chown 10002:10002 /library /growing
test -s /keys/host_ed25519 || ssh-keygen -q -t ed25519 -N '' -f /keys/host_ed25519
/usr/sbin/sshd -t -f /app/sshd_config
exec python receiver.py
