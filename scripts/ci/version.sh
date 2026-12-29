#!/usr/bin/env bash
# Print the firmware version and release tag for a board.
#   usage: version.sh v1max|b1pro
#   prints: VERSION=<v>  TAG=<board>-v<v>   (KEY=value lines, ready for $GITHUB_OUTPUT)
# v0.N is a public release; v0.N_bM is test build M towards it (never released). See VERSIONS.md.
set -euo pipefail
board=${1:?board}
root=$(cd "$(dirname "$0")/../.." && pwd)
case "$board" in
  v1max) v=$(sed -n 's/^#define VIAL8_VERSION "\([^"]*\)".*/\1/p' "$root/firmware/qmk/v1_max_ansi_encoder/vial8/keymap.c") ;;
  b1pro) v=$(tr -d ' \r\n' < "$root/firmware/zmk/b1_pro/VERSION") ;;
  *) echo "unknown board: $board" >&2; exit 2 ;;
esac
[[ "$v" =~ ^[0-9]+(\.[0-9]+)+(_b[0-9]+)?$ ]] || { echo "bad version '$v' for $board" >&2; exit 1; }
echo "VERSION=$v"
echo "TAG=$board-v$v"
