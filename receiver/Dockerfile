FROM python:3.12-slim
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends ffmpeg openssh-server openssl haproxy qrencode \
    && rm -rf /var/lib/apt/lists/* /etc/ssh/ssh_host_* \
    && useradd --uid 10001 --home-dir /incoming --shell /usr/sbin/nologin --password '*' uploader \
    && useradd --uid 10002 --home-dir /library --shell /usr/sbin/nologin editor
WORKDIR /app
COPY pairing.py haproxy.cfg sshd_config start.sh receiver.py rolling.py library.py dashboard.html ./
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
EXPOSE 2222 8080
ENTRYPOINT ["/bin/sh","/app/start.sh"]
