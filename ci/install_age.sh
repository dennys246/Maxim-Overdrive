#!/usr/bin/env bash
# Install the pinned age (ci/age.env, B95) into <dest>, refusing a download whose SHA-256 differs, and print the path
# of the age binary (age-keygen is beside it). scripts/age_cli.py and the gate's sealed-set tests need it; set AGE to
# the printed path.
#
#   ci/install_age.sh <dest> [platform]   # the platform is detected; pass it only to override
#   ci/install_age.sh --platform          # print the detected platform and stop
#
# Platforms: linux-x86_64 (ubuntu runners), macos-arm64 (macos-latest, this Mac, the mini).
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=age.env
. "$here/age.env"

detect() {
  case "$(uname -s)/$(uname -m)" in
    Linux/x86_64) echo linux-x86_64 ;;
    Darwin/arm64) echo macos-arm64 ;;
    *) echo "no pinned age build for $(uname -s)/$(uname -m)" >&2; return 1 ;;
  esac
}

if [ "${1:-}" = "--platform" ]; then detect; exit; fi
dest="${1:?usage: $0 <dest> [platform]}"
platform="${2:-$(detect)}"
case "$platform" in
  linux-x86_64) tar="$AGE_LINUX_X86_64_TAR" sha="$AGE_LINUX_X86_64_SHA256" ;;
  macos-arm64) tar="$AGE_MACOS_ARM64_TAR" sha="$AGE_MACOS_ARM64_SHA256" ;;
  *) echo "unknown platform '$platform' (linux-x86_64 or macos-arm64)" >&2; exit 2 ;;
esac

mkdir -p "$dest"
local_tar="$dest/$tar"
# --proto =https: a redirect may never downgrade to plain http (the digest check below is the integrity guard).
if ! curl -sSfL --proto '=https' --retry 3 -o "$local_tar" "$AGE_RELEASE_URL/$tar"; then
  rm -f "$local_tar"  # a partial download is never left where a later run might take it
  echo "the download of $AGE_RELEASE_URL/$tar failed" >&2
  exit 1
fi
if command -v sha256sum >/dev/null 2>&1; then check=(sha256sum -c -); else check=(shasum -a 256 -c -); fi
if ! echo "$sha  $local_tar" | "${check[@]}" >&2; then
  rm -f "$local_tar"
  echo "the download's SHA-256 is not the pinned $sha; deleted it" >&2
  exit 1
fi
tar -xzf "$local_tar" -C "$dest"
rm "$local_tar"
version="$("$dest/age/age" --version)"
[ "$version" = "$AGE_VERSION" ] || { echo "installed age reports '$version', not $AGE_VERSION" >&2; exit 1; }
echo "$dest/age/age"
