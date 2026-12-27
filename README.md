# MilkLinux

**Development branch · 0.2.0-alpha.1** · [Candidate notes](docs/RELEASE.md) · [New installation and workflows](docs/NEXT.md) · [Commands](docs/COMMANDS.md) · [Android integration](docs/BRIDGE.md) · [Test matrix](docs/COMPATIBILITY.md)

The installation below uses the published tag. The newer branch adds a Tk control center, Pacman Store, editions, explicit service management and tested Openbox startup. Other desktops and physical input need device testing.

[Português](README.pt-BR.md) · **0.1.0-alpha · source pre-release · ARM64**

MilkLinux brings a small, configurable Arch Linux ARM userspace to Android developers using Termux and PRoot. Run a Bash shell, build software and select tools without unlocking the device. No Android root is required. This project is independent of Arch Linux ARM and Termux.

Arch Linux ARM supplies the signed packages and Pacman. MilkLinux supplies a versioned image recipe, a native Termux controller, health checks, profiles, update records and monochrome shell defaults. PRoot-Distro manages many Linux environments. This project uses PRoot directly and manages multiple named installations in one checkout, with its own installer and release process.

## Install on ARM64 Termux

This alpha ships as source. The builder downloads 114 pinned packages, verifies hashes and Arch Linux ARM signatures, and creates the rootfs on your phone. The [redistribution review](docs/REDISTRIBUTION.md) explains why no prebuilt rootfs is hosted.

Use aarch64 Termux with Python 3.11+ and private app storage. Start with at least 3 GiB free to leave room for the build, installation and cache. Check with `df -h .`. A rolling mirror can retire a pinned version. If verification fails, stop and report the package name.

```sh
pkg install git python proot curl gpgv tar gzip
git clone --branch v0.1.0-alpha https://github.com/Snowyy777/MilkLinux.git
cd MilkLinux
python3 -m builder.build && python3 -m scripts.check_image && ./milk install
./milk login --name full
```

Use `milk logout` in Bash. If you already built the matching image in dist/, run `./milk install` directly. The installer verifies SHA256SUMS and reuses an existing matching installation. The release checksum list covers public source assets. The builder generates a separate local list for the image.

## Manage installations

| Termux command | Effect |
|---|---|
| `./milk list` | List installations and mark the default |
| `./milk login` | Enter full if installed, otherwise the existing original tree |
| `./milk install --name lab --user dev` | Create lab with the Linux user dev |
| `./milk run --name lab id -u` | Run one command inside lab |
| `./milk doctor --name full --network` | Check dependencies, DNS and mirrors |
| `./milk update --name full` | Synchronize repositories and upgrade packages |
| `./milk login --name original` | Return to a pre-existing rootfs, if present |

## Published v0.1.0-alpha limitations

Local login selects a simulated identity without a password. PRoot shares the Termux application UID and offers no security isolation. Only run trusted software. Android supplies the kernel and controls background processes. No systemd boot. Device tests covered one API 35 phone with 4 KiB pages. Other Android versions, 16 KiB page devices, graphical sessions, GPU and audio remain unverified. The optional C# profile uses Mono.

## Project

- [Installation](docs/INSTALLATION.md) · [Commands](docs/COMMANDS.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [FAQ](docs/FAQ.md)
- [Development](docs/DEVELOPMENT.md) · [Architecture](docs/ARCHITECTURE.md) · [Compatibility](docs/COMPATIBILITY.md)
- [Building](docs/BUILDING.md) · [Packaging](docs/PACKAGING.md) · [Security](docs/SECURITY.md) · [Roadmap](docs/ROADMAP.md)
- [Contribute](CONTRIBUTING.md) by testing in a disposable checkout and sharing redacted diagnostics. See the [release notes](docs/RELEASE-0.1.md) and [status](docs/PROGRESS.md).

Original MilkLinux code and artwork use the [MIT license](LICENSE). Upstream software retains its licenses. Credits to [Arch Linux ARM](https://archlinuxarm.org/), [Termux](https://github.com/termux/termux-app), [PRoot](https://github.com/termux/proot), [Termux:X11](https://github.com/termux/termux-x11), GNU and the Linux community. This repository does not contain a personal rootfs.
