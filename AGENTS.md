# MilkLinux

- Continue from docs/PROGRESS.md. Work in phase order. Record files, evidence, limits and the next action in every local phase commit. Never claim an untested target.
- Preserve the existing rootfs, accounts and homes. Never look for old backups, reinstall or replace this environment. Keep rootfs/, .local/ and dist/ out of Git. Use temporary directories for destructive tests. Check free space before large writes.
- Work inside the authorized project. No Android root, new kernel, global Termux changes, automatic network services, telemetry, force pushes or publication. Ask before destructive changes, risking existing data or publishing.
- Keep code small, use argv and validated paths, verify provenance, insist on package signatures, preserve upstream attribution. PRoot is not isolation.
- Maintain English and Brazilian Portuguese documentation. Run python3 -m unittest discover -s tests -v, ShellCheck on shell scripts and device probes when available. Keep real Android results separate from CI.
