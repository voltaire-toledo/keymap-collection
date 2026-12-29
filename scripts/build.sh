#!/usr/bin/env bash
# Build the firmware for one keyboard inside Docker. Nothing is installed on your computer.
#   usage: bash scripts/build.sh v1max     Keychron V1 Max (QMK + Vial) -> .bin
#          bash scripts/build.sh b1pro     Keychron B1 Pro (ZMK)        -> .uf2
# The finished file and its SHA-256 checksum are written to build_output/.
# Step-by-step instructions for beginners: BUILDING.md
set -euo pipefail

die() { echo "ERROR: $*" >&2; exit 1; }

board=${1:-}
case "$board" in
  v1max) image=ubuntu:24.04 ;;
  b1pro) image=zmkfirmware/zmk-build-arm:3.2 ;;
  *) die "say which keyboard to build:  bash scripts/build.sh v1max   or   bash scripts/build.sh b1pro" ;;
esac

command -v docker >/dev/null || die "Docker is not installed. See BUILDING.md, step 2."
docker info >/dev/null 2>&1 || die "Docker is installed but not running. Start Docker Desktop, wait until it says the engine is running, then run this command again."

root=$(cd "$(dirname "$0")/.." && pwd)
eval "$(bash "$root/scripts/ci/version.sh" "$board")"   # sets VERSION and TAG
out=$root/build_output
mkdir -p "$out"

# Docker for Windows needs Windows-style paths when this runs in Git Bash.
if command -v cygpath >/dev/null; then
  export MSYS_NO_PATHCONV=1
  repo_mount=$(cygpath -m "$root"); out_mount=$(cygpath -m "$out")
else
  repo_mount=$root; out_mount=$out
fi

echo "Building $board v$VERSION in Docker ($image). The first build downloads a few hundred MB and takes 5 to 20 minutes."
docker run --rm -v "$repo_mount:/repo:ro" -v "$out_mount:/out" "$image" \
  bash "/repo/scripts/ci/build-$board.sh" "$VERSION" /out

case "$board" in
  v1max) file=$out/keychron_v1_max_ansi_encoder_vial8-v$VERSION.bin ;;
  b1pro) file=$out/keychron_b1_pro_zmk-v$VERSION.uf2 ;;
esac
[ -f "$file" ] || die "the build finished but $file was not created. Read the messages above for the first error."
(cd "$out" && sha256sum "$(basename "$file")" | tee "$(basename "$file").sha256")
echo
echo "Done. Your firmware is: build_output/$(basename "$file")"
