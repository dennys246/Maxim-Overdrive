#!/usr/bin/env bash
# Install the pinned Chrome headless shell (ci/chrome.env, O198) into <dest>, refusing a download whose SHA-256
# differs, and print the path of the binary. scripts/chrome.py (the gate's page step) needs it.
#
#   ci/install_chrome.sh <dest> [platform]   # the platform is detected; pass it only to override
#   ci/install_chrome.sh --platform          # print the detected platform and stop
#
# Platforms: linux-x86_64 (ubuntu runners), macos-arm64 (macos-latest, this Mac, the mini). Any other machine is
# refused: there is no pinned build for it. A session's machine installs it once where scripts/chrome.py looks by
# default: ci/install_chrome.sh "$HOME/.cache/maxim-overdrive/chrome/<CHROME_VERSION>".
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=chrome.env
. "$here/chrome.env"

detect() {
  case "$(uname -s)/$(uname -m)" in
    Linux/x86_64) echo linux-x86_64 ;;
    Darwin/arm64) echo macos-arm64 ;;
    *) echo "no pinned Chrome build for $(uname -s)/$(uname -m)" >&2; return 1 ;;
  esac
}

if [ "${1:-}" = "--platform" ]; then detect; exit; fi
dest="${1:?usage: $0 <dest> [platform]}"
platform="${2:-$(detect)}"
case "$platform" in
  linux-x86_64) zip="$CHROME_LINUX_X86_64_ZIP" sha="$CHROME_LINUX_X86_64_SHA256" bin="$CHROME_LINUX_X86_64_BIN" ;;
  macos-arm64) zip="$CHROME_MACOS_ARM64_ZIP" sha="$CHROME_MACOS_ARM64_SHA256" bin="$CHROME_MACOS_ARM64_BIN" ;;
  *) echo "unknown platform '$platform' (linux-x86_64 or macos-arm64)" >&2; exit 2 ;;
esac

mkdir -p "$dest"
local_zip="$dest/$(basename "$zip")"
# --proto =https: a redirect may never downgrade to plain http (the digest check below is the integrity guard).
if ! curl -sSfL --proto '=https' --retry 3 -o "$local_zip" "$CHROME_RELEASE_URL/$zip"; then
  rm -f "$local_zip"  # a partial download is never left where a later run might take it
  echo "the download of $CHROME_RELEASE_URL/$zip failed" >&2
  exit 1
fi
if command -v sha256sum >/dev/null 2>&1; then check=(sha256sum -c -); else check=(shasum -a 256 -c -); fi
if ! echo "$sha  $local_zip" | "${check[@]}" >&2; then
  rm -f "$local_zip"
  echo "the download's SHA-256 is not the pinned $sha; deleted it" >&2
  exit 1
fi
unzip -q -o "$local_zip" -d "$dest"
rm "$local_zip"
version="$("$dest/$bin" --version | tr -d '\r')"
[ "$version" = "Google Chrome for Testing $CHROME_VERSION" ] \
  || { echo "installed Chrome reports '$version', not $CHROME_VERSION" >&2; exit 1; }
echo "$dest/$bin"
