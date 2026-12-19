#!/usr/bin/env bash
# Let the pinned Chrome headless shell (O198) start its sandbox on a Linux whose AppArmor restricts unprivileged user
# namespaces (Ubuntu 23.10 and later, the ubuntu-26.04 runners among them). Chrome's sandbox needs a user namespace;
# without one it exits at start (exit -5, "No usable sandbox"). Chromium's own fix is an AppArmor profile that grants
# `userns` to the one binary, so the restriction stays on for every other program on the machine
# (https://chromium.googlesource.com/chromium/src/+/main/docs/security/apparmor-userns-restrictions.md). Neither the
# machine-wide sysctl nor --no-sandbox: the first lifts the protection for everything, the second drops Chrome's.
#
#   ci/chrome_apparmor.sh profile <binary>   # print the profile for this binary
#   ci/chrome_apparmor.sh install <binary>   # load it (sudo) where the restriction is on; elsewhere nothing to do
#
# CI runs `install` after ci/install_chrome.sh in every job that runs the gate. Any other Linux machine that runs the
# gate runs it once for its installed binary.
set -euo pipefail

usage() { echo "usage: $0 profile|install <binary>" >&2; exit 2; }
[ "$#" -eq 2 ] || usage
binary="$2"
case "$binary" in
  /*) ;;
  *) echo "the binary must be an absolute path: $binary" >&2; exit 2 ;;
esac
case "$binary" in
  *'"'* | *$'\n'*) echo "the binary's path can't be written into a profile: $binary" >&2; exit 2 ;;
esac

profile() {
  cat <<EOF
abi <abi/4.0>,
include <tunables/global>

profile overdrive-chrome "$binary" flags=(unconfined) {
  userns,
}
EOF
}

restricted="${CHROME_APPARMOR_SYSCTL:-/proc/sys/kernel/apparmor_restrict_unprivileged_userns}"
case "$1" in
  profile) profile ;;
  install)
    if [ ! -r "$restricted" ] || [ "$(cat "$restricted")" != "1" ]; then
      echo "no AppArmor user-namespace restriction here: nothing to do"
      exit 0
    fi
    [ -x "$binary" ] || { echo "not an executable: $binary" >&2; exit 2; }
    target="${CHROME_APPARMOR_DIR:-/etc/apparmor.d}/overdrive-chrome"
    profile | sudo tee "$target" >/dev/null
    sudo apparmor_parser -r "$target"
    echo "loaded $target for $binary"
    ;;
  *) usage ;;
esac
