#!/usr/bin/env bash
# Run on Arch as an unprivileged builder inside a freshly staged workspace.
set -euo pipefail
cd "$(dirname "$0")"
channel=${1:?stable, beta or nightly}
case "$channel" in stable|beta|nightly) ;; *) exit 2 ;; esac
key=${2:?provide a signing key fingerprint}
[[ $key =~ ^[A-F0-9]{40}$ ]]
export SOURCE_DATE_EPOCH=${SOURCE_DATE_EPOCH:-0}
export PKGDEST="$PWD/repo/$channel"
mkdir -p "$PWD/repo"
mkdir "$PKGDEST"
for dir in pkg pkg-themes; do
    (cd "$dir" && makepkg --clean --noconfirm --sign --key "$key")
done
cd "$PKGDEST"
shopt -s nullglob
packages=(*.pkg.tar.xz *.pkg.tar.zst)
[[ ${#packages[@]} -eq 2 ]]
repo-add --sign --key "$key" --include-sigs "milk-$channel.db.tar.gz" "${packages[@]}"
for artifact in "${packages[@]}" "milk-$channel.db.tar.gz"; do
    gpg --batch --status-fd 1 --verify "$artifact.sig" "$artifact" |
        grep -F "[GNUPG:] VALIDSIG $key " >/dev/null
done
sha256sum -- *.pkg.tar.* *.db.tar.gz* *.files.tar.gz* > SHA256SUMS
sha256sum -c SHA256SUMS
