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
export XDG_DATA_DIRS="/opt/milk-desktop/share:/usr/local/share:/usr/share"
export GTK_THEME="${MILK_THEME:-MilkDark}" QT_STYLE_OVERRIDE=Fusion
bg='#151515'
fg='#fafafa'
wall=milk
if [[ $GTK_THEME == MilkLight ]]; then bg='#fafafa'; fg='#151515'; wall=light; fi
size=12
case "${MILK_SCREEN:-balanced}" in
    phone) size=10; export QT_SCALE_FACTOR=0.9 ;;
    tv) size=18; export QT_SCALE_FACTOR=1.5 ;;
esac
if command -v setxkbmap >/dev/null; then setxkbmap "${MILK_LAYOUT:-us}" || echo 'Keymap unavailable' >&2; fi
if [[ ${MILK_POINTER:-right} == left ]]; then
    xinput set-button-map 'Virtual core pointer' 3 2 1 || echo 'Pointer mapping unavailable' >&2
fi
case "$1" in
    openbox)
        rsvg-convert "/opt/milk-desktop/$wall.svg" -o "$XDG_RUNTIME_DIR/wall.png"
        feh --no-fehbg --bg-fill "$XDG_RUNTIME_DIR/wall.png"
        rm -- "$XDG_RUNTIME_DIR/wall.png"
        xterm -fa "DejaVu Sans Mono" -fs "$size" -bg "$bg" -fg "$fg" -ls &
        if command -v tint2 >/dev/null; then tint2 -c /opt/milk-desktop/panel.conf & fi
        dbus-run-session -- openbox --config-file /opt/milk-desktop/rc.xml ;;
    xfce) dbus-run-session -- startxfce4 ;;
    lxqt) dbus-run-session -- startlxqt ;;
    mate) dbus-run-session -- mate-session ;;
    icewm) dbus-run-session -- icewm-session ;;
    fluxbox) dbus-run-session -- startfluxbox ;;
    i3) dbus-run-session -- i3 ;;
    *) exit 2 ;;
esac
