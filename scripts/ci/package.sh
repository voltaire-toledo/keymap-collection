#!/usr/bin/env bash
# Package a built firmware for release.
#   usage: package.sh <board> <version> <guide_url> <build_dir> <dist_dir>
# Writes to <dist_dir>: the firmware file, SHA256SUMS, <board>-v<version>.zip, release-notes.md
set -euo pipefail
board=${1:?board}; ver=${2:?version}; guide=${3:?guide_url}; build=${4:?build_dir}; dist=${5:?dist_dir}
case "$board" in
  v1max) name="Keychron V1 Max (ANSI, knob): QMK + Vial (vial8)"; how="dfu-util (STM32 DFU, reset button under the spacebar)" ;;
  b1pro) name="Keychron B1 Pro (US): ZMK"; how="UF2 drag-and-drop (hold Fn + - for 3 s)" ;;
  *) echo "unknown board: $board" >&2; exit 2 ;;
esac

mkdir -p "$dist"
fw=$(ls "$build"/* | head -1)
cp "$fw" "$dist/"
f=$(basename "$fw")
(cd "$dist" && sha256sum "$f" > SHA256SUMS)
sha=$(cut -d' ' -f1 "$dist/SHA256SUMS")
size=$(stat -c %s "$fw")
commit=${GITHUB_SHA:-$(git rev-parse HEAD 2>/dev/null || echo unknown)}

cat > "$dist/release-notes.md" <<EOF
## $name, v$ver

| File | Size | SHA-256 |
|---|---|---|
| \`$f\` | $size B | \`$sha\` |

**How to flash:** $how. Step-by-step guide with pictures: $guide

Check the download before flashing:

- Windows: \`Get-FileHash $f -Algorithm SHA256\`
- macOS / Linux: \`shasum -a 256 -c SHA256SUMS\`

Built by CI from commit \`$commit\`.
EOF

# List what changed since this board's previous release (needs full history and tags)
prev=$(git tag -l "$board-v*" --sort=-v:refname 2>/dev/null | grep -vx "$board-v$ver" | head -1 || true)
if [ -n "$prev" ]; then
  changes=$(git log --no-merges --format='%B' "$prev..HEAD" | grep '^- ' | awk '!seen[$0]++' || true)
  [ -n "$changes" ] || changes=$(git log --no-merges --format='- %s' "$prev..HEAD")
  printf '\n### Changes since %s\n\n%s\n' "$prev" "$changes" >> "$dist/release-notes.md"
fi

stage=$(mktemp -d)/$board-v$ver
mkdir -p "$stage"
cp "$dist/$f" "$dist/SHA256SUMS" "$stage/"
cp "$dist/release-notes.md" "$stage/README.md"
(cd "$(dirname "$stage")" && python3 -c "import shutil,sys; shutil.make_archive(sys.argv[1], 'zip', '.', sys.argv[2])" "$dist/$board-v$ver" "$board-v$ver")
ls -l "$dist"
cat "$dist/release-notes.md"
