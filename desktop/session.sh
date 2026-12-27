#!/bin/bash
set -eu
xdpyinfo >/dev/null
xrandr --dpi "$MILK_DPI"
if ! xrandr --size "$MILK_RESOLUTION"; then
    printf 'Requested mode unavailable. Keeping current X11 mode.\n' >&2
fi
export XDG_RUNTIME_DIR
XDG_RUNTIME_DIR=$(mktemp -d /tmp/milk-runtime.XXXXXXXX)
trap 'rmdir "$XDG_RUNTIME_DIR" 2>/dev/null || printf "Runtime files remain in %s\n" "$XDG_RUNTIME_DIR" >&2' EXIT
case "$1" in
    openbox) feh --no-fehbg --bg-fill /usr/share/milk/wallpaper.svg
             xterm -bg '#151515' -fg '#fafafa' &
             dbus-run-session -- openbox-session ;;
    xfce) dbus-run-session -- startxfce4 ;;
    lxqt) dbus-run-session -- startlxqt ;;
    *) exit 2 ;;
esac
