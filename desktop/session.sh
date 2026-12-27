#!/bin/bash
set -eu
export XDG_RUNTIME_DIR
XDG_RUNTIME_DIR=$(mktemp -d /tmp/milk-runtime.XXXXXXXX)
trap 'rmdir "$XDG_RUNTIME_DIR" 2>/dev/null || printf "Runtime files remain in %s\n" "$XDG_RUNTIME_DIR" >&2' EXIT
if [[ ${2:-x11} == vnc ]]; then
    test -s "$HOME/.milk-vncpasswd" || { echo "Run milk desktop password first"; exit 1; }
    Xvnc "$DISPLAY" -localhost yes -nolisten tcp -SecurityTypes VncAuth -PasswordFile "$HOME/.milk-vncpasswd" -geometry "$MILK_RESOLUTION" -dpi "$MILK_DPI" &
    server=$!
    for _ in {1..50}; do
        kill -0 "$server"
        if xdpyinfo >/dev/null 2>&1; then break; fi
        sleep .2
    done
fi
xdpyinfo >/dev/null
xrandr --dpi "$MILK_DPI"
if ! xrandr --size "$MILK_RESOLUTION"; then
    printf 'Requested mode unavailable. Keeping current X11 mode.\n' >&2
fi
case "$1" in
    openbox) xterm -bg '#151515' -fg '#fafafa' &
             dbus-run-session -- openbox-session ;;
    xfce) dbus-run-session -- startxfce4 ;;
    lxqt) dbus-run-session -- startlxqt ;;
    mate) dbus-run-session -- mate-session ;;
    icewm) dbus-run-session -- icewm-session ;;
    fluxbox) dbus-run-session -- startfluxbox ;;
    i3) dbus-run-session -- i3 ;;
    *) exit 2 ;;
esac
