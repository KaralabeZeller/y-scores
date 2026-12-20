set -eu
if test -f /etc/receiver_keys; then
  install -m 644 /etc/receiver_keys /etc/uploaders
else
  install -m 644 /dev/null /etc/uploaders
fi
install -d -o 10002 -g 10002 -m 700 /keys/companion
mkdir -p /paired
chown 10002:10002 /paired
if ! test -s /keys/companion/cert.pem; then
  openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -days 3650 -subj /CN=Y-Scores -keyout /keys/companion/key.pem -out /keys/companion/cert.pem
fi
chown 10002:10002 /keys/companion/*.pem
chmod 600 /keys/companion/key.pem
mkdir -p /run/sshd /jail/incoming /library /growing
chown 10001:10001 /jail/incoming
chown 10002:10002 /library /growing
test -s /keys/host_ed25519 || ssh-keygen -q -t ed25519 -N '' -f /keys/host_ed25519
/usr/sbin/sshd -t -f /app/sshd_config
exec python receiver.py
