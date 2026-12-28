"""Install a local, root-managed camera profile on the Pi."""
import argparse
import subprocess
import os
from pathlib import Path


def run(*args):
    subprocess.run(args, check=True)


def install():
    parser = argparse.ArgumentParser()
    parser.add_argument('--remove', action='store_true')
    args = parser.parse_args()
    if os.geteuid():
        raise SystemExit('Run with sudo.')
    source = Path(__file__).resolve().parents[1] / 'modules/reolink'
    dest = Path('/opt/y-scores/reolink')
    unit = Path('/etc/systemd/system/y-scores-reolink.service')
    config = Path('/etc/y-scores-reolink.json')
    clock = unit.with_name('y-scores-reolink-clock.service')
    files = ('reolink_camera.py', 'camera.js', 'motion.py', 'clock_boot.py')
    if args.remove:
        if clock.exists():
            run('systemctl', 'disable', '--now', clock.name)
            clock.unlink()
        if unit.exists():
            run('systemctl', 'disable', '--now', unit.name)
        unit.unlink(missing_ok=True)
        run('systemctl', 'daemon-reload')
        for name in files:
            (dest / name).unlink(missing_ok=True)
        print('Removed Reolink. Service state and installer settings retained at /var/lib/y-scores-reolink and', config)
        return
    if not Path('/opt/y-scores/current/device_admin.py').is_file():
        raise SystemExit('Install Y-Scores first.')
    if not config.exists():
        with config.open('x') as profile:
            profile.write('{}')
    os.chown(config, 0, 0)
    config.chmod(0o600)
    run('install', '-d', '-m', '755', dest)
    for name in files:
        run('install', '-m', '644', source / name, dest / name)
    run('install', '-m', '644', source / unit.name, unit)
    run('install', '-m', '644', source / clock.name, clock)
    run('systemctl', 'daemon-reload')
    run('systemctl', 'enable', unit.name)
    run('systemctl', 'restart', unit.name)
    run('systemctl', 'is-active', '--quiet', unit.name)
    run('systemctl', 'enable', clock.name)
    run('systemctl', 'restart', clock.name)
    print('Reolink service installed. Reload the admin page.')


if __name__ == '__main__':
    install()
