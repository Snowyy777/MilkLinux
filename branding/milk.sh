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
