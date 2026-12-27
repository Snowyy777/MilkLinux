# shellcheck shell=bash
if [[ $- == *i* && -z ${MILK_WELCOME-} ]]; then
    export MILK_WELCOME=1
    umask 077
    if [[ -t 1 && -z ${NO_COLOR-} && $TERM != dumb ]]; then
        PS1='\[\e[1;37m\]milk\[\e[0;90m\] \w\[\e[0m\] \$ '
    else
        PS1='milk \w \$ '
    fi
    cat /usr/share/milk/logo.txt /etc/motd
fi
if [[ $- == *i* ]]; then
    milk() {
        case ${1-} in
            logout) exit ;;
            version) printf '%s\n' "$MILK_VERSION" ;;
            info) cat /etc/issue ;;
            *) printf 'Guest commands: milk info, milk version, milk logout. Other commands run in Termux.\n' ;;
        esac
    }
fi
