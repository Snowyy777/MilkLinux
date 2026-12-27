# MilkLinux

[Português](README.pt-BR.md) · **0.1.0-alpha · local candidate · ARM64**

MilkLinux brings a small, configurable Arch Linux ARM userspace to Android developers using Termux and PRoot. Run a Bash shell, build software and select tools without unlocking the device. No Android root is required. This project is independent of Arch Linux ARM and Termux.

Arch Linux ARM supplies the signed packages and Pacman. MilkLinux supplies a versioned image recipe, a native Termux controller, health checks, profiles, update records and monochrome shell defaults. PRoot-Distro manages many Linux environments. This project uses PRoot directly and maintains one MilkLinux tree per checkout, with its own installer and release process.

## Try it

Use a native aarch64 Termux installation with Python 3.11+, PRoot, curl, gpgv and GNU tar. Reserve at least 2 GiB in private app storage for installation, plus space for additional profiles. One Android API 35 device was tested. Other devices, particularly 16 KiB page configurations, need validation.

In a verified source checkout that already contains your tree, run the following in Termux.

```sh
./milk info
./milk doctor
./milk login
```

Type `milk logout` in Bash. For a fresh checkout, [verify the release inputs](docs/INSTALLATION.md) first. No public release is available yet.

```sh
./milk install "$IMAGE" --sha256 "$TRUSTED_SHA256" --name dev --profile minimal
./milk run id -u
./milk dev python
./milk profile show lowmem
```

Only use trusted software. Android controls the kernel, RAM and background processes. PRoot simulates users, shares the application UID and does not isolate secrets. Local login selects an identity without checking a password. No systemd boot, hardware acceleration guarantee or unattended server startup. Graphical sessions are experimental. The original minimal development tree lacks Pacman and a complete PAM stack. Fresh images include package management.

## Project

- [Installation](docs/INSTALLATION.md) · [Commands](docs/COMMANDS.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [FAQ](docs/FAQ.md)
- [Development](docs/DEVELOPMENT.md) · [Architecture](docs/ARCHITECTURE.md) · [Compatibility](docs/COMPATIBILITY.md)
- [Building](docs/BUILDING.md) · [Packaging](docs/PACKAGING.md) · [Security](docs/SECURITY.md) · [Roadmap](docs/ROADMAP.md)
- [Contribute](CONTRIBUTING.md) by testing in a disposable checkout and sharing redacted diagnostics. See the [release notes](docs/RELEASE.md) and [status](docs/PROGRESS.md).

Original MilkLinux code and artwork use the [MIT license](LICENSE). Upstream software retains its licenses. Credits to [Arch Linux ARM](https://archlinuxarm.org/), [Termux](https://github.com/termux/termux-app), [PRoot](https://github.com/termux/proot), [Termux:X11](https://github.com/termux/termux-x11), GNU and the Linux community. This repository does not contain a personal rootfs.
