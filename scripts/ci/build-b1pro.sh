#!/usr/bin/env bash
# Build the Keychron B1 Pro ZMK firmware. Run inside zmkfirmware/zmk-build-arm:3.2.
#   usage: build-b1pro.sh <version> <outdir>
# Keymap: firmware/zmk/b1_pro/B1PRO/QC-IN_PROGRESS/v<version>-candidate.keymap
# Steps and pinned values follow firmware/zmk/b1_pro/ZMK-BUILD-PROCESS-B1PRO.adoc.
set -euo pipefail
ver=${1:?version}; out=$(mkdir -p "${2:?outdir}" && cd "$2" && pwd)
root=$(cd "$(dirname "$0")/../.." && pwd)
keymap=$root/firmware/zmk/b1_pro/B1PRO/QC-IN_PROGRESS/v$ver-candidate.keymap
[ -f "$keymap" ] || { echo "missing keymap for v$ver: $keymap" >&2; exit 1; }

work=$(mktemp -d)
git config --global --add safe.directory '*'
pin=9df42d4e2c6362cf04df41218155e7aef4f02d18
git clone -q --depth 1 -b b1-pro-v.0.25.X https://github.com/voltaire-toledo/submod-zmk.git "$work/zmk"
cd "$work/zmk"
if [ "$(git rev-parse HEAD)" != "$pin" ]; then
  git fetch -q --depth 1 origin "$pin" && git checkout -q "$pin"
fi
[ "$(git rev-parse HEAD)" = "$pin" ] || { echo "ZMK is not at the pinned commit $pin" >&2; exit 1; }
# Apply a patch once. Skip it if it is already applied. Stop if it fits neither way.
apply_once() {
  if git -C "$1" apply --check "$2" 2>/dev/null; then git -C "$1" apply "$2"
  elif git -C "$1" apply --check -R "$2" 2>/dev/null; then echo "already applied: $2"
  else echo "patch does not apply: $2" >&2; exit 1; fi
}
west init -l app
west update -n
west zephyr-export
apply_once "$work/zmk/zephyr" "$work/zmk/0001-esb-nrf-fix.patch"
apply_once "$work/zmk/zephyr" "$work/zmk/0002-zephyr-fix-clang-format-requirement.patch"
git apply --ignore-whitespace "$root/firmware/zmk/b1_pro/patches/0003-shared-layers.patch"
cp -f "$root/firmware/zmk/b1_pro/patches/tdfu_prv.h" app/src/dfu/tdfu_prv.h
cp -f "$root/firmware/zmk/b1_pro/patches/keychron,mac-overrides.yaml" app/dts/bindings/
cp -f "$root/firmware/zmk/b1_pro/b1_layers.h" app/include/
cp -f "$keymap" app/boards/shields/keychron/b1/us/keychron_b1_us.keymap

export SOURCE_DATE_EPOCH=1791108125
west build -s app -b keychron -d build/b1pro -p always -- -DSHIELD=keychron_b1_us -DBUILD_VERSION=c080d0853f98

cp build/b1pro/zephyr/zmk.uf2 "$out/keychron_b1_pro_zmk-v$ver.uf2"
ls -l "$out"
