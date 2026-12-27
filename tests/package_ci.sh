#!/usr/bin/env bash
# Only inside the ephemeral, network-less Arch CI container.
set -euo pipefail
test -f /.dockerenv
test -d /input/pkg
mkdir /work
cp -R /input/pkg /input/pkg-themes /input/repository.sh /work/
cd /work
useradd --create-home builder
chown -R builder:builder /work
as_builder() { runuser -u builder -- env HOME=/home/builder "$@"; }
as_builder gpg --batch --pinentry-mode loopback --passphrase '' --quick-gen-key 'MilkLinux ephemeral QA' ed25519 sign 1d
key=$(as_builder gpg --with-colons --list-secret-keys | awk -F: '$1=="fpr"{print $10;exit}')
as_builder bash repository.sh beta "$key"
as_builder gpg --export "$key" > /tmp/qa.gpg
pacman-key --init
pacman-key --add /tmp/qa.gpg
pacman-key --lsign-key "$key"
for channel in beta nightly; do
    if [[ $channel == nightly ]]; then
        as_builder sed -i 's/^pkgrel=1$/pkgrel=2/' pkg/PKGBUILD pkg-themes/PKGBUILD
        as_builder bash repository.sh nightly "$key"
    fi
    printf '[options]\nArchitecture = auto\nSigLevel = Required\nLocalFileSigLevel = Required\n[milk-%s]\nServer = file:///work/repo/%s\n' "$channel" "$channel" >/tmp/milk.conf
    pacman --config /tmp/milk.conf -Sy --noconfirm milklinux-branding milklinux-themes
    pacman --config /tmp/milk.conf -Qk milklinux-branding milklinux-themes
done
pacman -Q milklinux-themes | grep -E -- '-2$'
pacman -R --noconfirm milklinux-branding milklinux-themes
