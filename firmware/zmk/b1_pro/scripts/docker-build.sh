#!/bin/bash
# Build the B1 Pro UF2 inside zmkfirmware/zmk-build-arm:3.2.
# Mounts: /keymaps = firmware/zmk/b1_pro (read-only), /west = reusable volume, /out = output dir.
# Usage (from PowerShell, repo root):
#   docker run --rm -v b1pro-west:/west -v "${PWD}\firmware\zmk\b1_pro:/keymaps:ro" -v "${PWD}\firmware\zmk\b1_pro\B1PRO\QC-IN_PROGRESS:/out" zmkfirmware/zmk-build-arm:3.2 bash /keymaps/scripts/docker-build.sh 0.27
set -eu
VER=$1
git config --global --add safe.directory '*'
cd /west
if [ ! -d zmk/.west ]; then
    rm -rf zmk
    git clone --depth 1 -b b1-pro-v.0.25.X https://github.com/voltaire-toledo/submod-zmk.git zmk
    cd zmk
    test "$(git rev-parse HEAD)" = 9df42d4e2c6362cf04df41218155e7aef4f02d18
    west init -l app
    west update -n -o=--depth=1
    git -C zephyr apply --ignore-whitespace ../0001-esb-nrf-fix.patch
    git -C zephyr apply --ignore-whitespace ../0002-zephyr-fix-clang-format-requirement.patch
else
    cd zmk
    git checkout -- app
    git clean -fdq app
fi
west zephyr-export >/dev/null
git apply --ignore-whitespace /keymaps/patches/0003-shared-layers.patch
cp /keymaps/patches/tdfu_prv.h app/src/dfu/
cp /keymaps/patches/keychron,mac-overrides.yaml app/dts/bindings/
cp /keymaps/b1_layers.h app/include/
cp /keymaps/B1PRO/QC-IN_PROGRESS/v$VER-candidate.keymap app/boards/shields/keychron/b1/us/keychron_b1_us.keymap
export SOURCE_DATE_EPOCH=1791108125
west build -p always -s app -b keychron -d build/b1pro -- -DSHIELD=keychron_b1_us -DBUILD_VERSION=c080d0853f98 > /tmp/build.log 2>&1 || { grep -B2 -A8 -i "error" /tmp/build.log | head -60; exit 1; }
grep -i "warning:" /tmp/build.log | grep -i keymap | head -5 || true
python3 /keymaps/scripts/test-shared.py
cp build/b1pro/zephyr/zmk.uf2 /out/v$VER-candidate.uf2
cd /out && sha256sum v$VER-candidate.uf2 | tee v$VER-candidate.uf2.sha256
