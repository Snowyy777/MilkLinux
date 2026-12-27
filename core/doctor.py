import platform
import shutil
import os
import subprocess
from core import config
from core.runtime import ROOT, BASE, account, inside, launch, proot, require


def doctor(network=False):
    failures = []
    def probe(label, test, fix, optional=False):
        try:
            require(test(), 'unavailable')
        except (OSError, ValueError, subprocess.SubprocessError) as e:
            print('WARN' if optional else 'FAIL', label, '-', e, '→', fix)
            if not optional:
                failures.append(label)
        else:
            print('OK  ', label)
    probe('config', config.read, 'review .local/config.json')
    probe('profiles', config.profiles, 'review profiles/index.json')
    probe('ARM64', lambda: platform.machine() in ('aarch64','arm64'), 'use native ARM64')
    probe('Termux', lambda: os.environ.get('PREFIX'), 'run in Termux', True)
    for tool in ('curl','gpgv','tar'):
        probe(tool, lambda: shutil.which(tool), 'install dependency in Termux')
    probe('PRoot', proot, 'pkg install proot')
    probe('free space ≥512 MiB', lambda: shutil.disk_usage(BASE).free >= 512*1024**2, 'review milk clean')
    probe('account', lambda: account(ROOT, config.read()['user']), 'check passwd, group and home')
    for path in ('bin/bash','lib/ld-linux-aarch64.so.1','usr/bin/pacman','usr/bin/useradd'):
        probe(path, lambda: os.access(inside(ROOT, path), os.X_OK), 'check package and owner execute bit')
    probe('DNS', lambda: 'nameserver ' in inside(ROOT,'etc/resolv.conf').read_text(), 'milk config set dns termux')
    probe('Pacman lock', lambda: not (ROOT/'var/lib/pacman/db.lck').exists(), 'check running transactions and pacman.log')
    probe('signatures', lambda: 'SigLevel = Required' in inside(ROOT,'etc/pacman.conf').read_text()
          and (ROOT/'etc/pacman.d/gnupg/trustdb.gpg').exists(), 'verify config then milk keys')
    probe('Termux:X11', lambda: shutil.which('termux-x11') and (BASE/'rootfs/usr/bin/xdpyinfo').exists(),
          'install Termux:X11 and desktop profile', True)
    probe('startup', lambda: launch(ROOT, config.read(), ['/bin/bash','-c',':'], timeout=20)==0,
          'check loader and Bash')
    if network:
        probe('guest DNS/TCP', lambda: launch(ROOT, config.read(), ['bash','-c',
              'exec 3<>/dev/tcp/archlinuxarm.org/443'],timeout=20)==0, 'check DNS and connectivity')
        for line in (BASE/'configs/mirrorlist').read_text().splitlines():
            url = line.split()[-1].replace('$arch','aarch64').replace('$repo','core')+'/core.db'
            probe(url, lambda: subprocess.run(['curl','-fsSI','--max-time','15',url],
                  stdout=subprocess.DEVNULL).returncode==0, 'check TLS and mirror')
    return int(bool(failures))
