#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
test -n "${PREFIX:-}"
test "$(uname -m)" = aarch64
./milk version
# These expressions must expand inside the guest Bash session.
# shellcheck disable=SC2016
{
  ./milk run bash -c 'test "$PWD" = "$HOME" && test "$UID" = "$(id -u)"'
  ./milk run bash -lc '. /etc/os-release && test "$ID" = milklinux'
  ./milk run bash -c 'test "$1" = "$2"' milk 'two words *' 'two words *'
}
printf 'Termux shell probes passed.\n'
