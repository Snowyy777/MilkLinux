"""Prepare local files only. No publishing API."""
import json
import subprocess
from pathlib import Path
from builder.build import DIST, IMAGE
from builder.sources import LOCK
from core.runtime import BASE, VERSION, require, atomic
from installer.archive import digest

name = f'milklinux-{VERSION}-source.tar.gz'
require(not subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],cwd=BASE),
        'Commit tracked changes before staging release')
paths = subprocess.check_output(['git','ls-files'],cwd=BASE,text=True).splitlines()
require(not any(p.startswith(('rootfs/','.local/','dist/')) for p in paths),'Private files tracked')
require(json.loads((DIST/'build.json').read_text())['lock']==digest(LOCK),'Package lock mismatch')
subprocess.run(['git','archive','--format=tar.gz',f'--prefix=milklinux-{VERSION}/',
                '-o',str(DIST/name),'HEAD'],cwd=BASE,check=True)
atomic(DIST/'RELEASE.md',(BASE/'docs/RELEASE.md').read_bytes())
atomic(DIST/'REVISION',subprocess.check_output(['git','rev-parse','HEAD'],cwd=BASE))
atomic(DIST/'SHA256SUMS',''.join(f'{digest(DIST/f)}  {f}\n' for f in
       (IMAGE,'packages.tsv','build.json',name,'REVISION','RELEASE.md')))
subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=DIST,check=True)
