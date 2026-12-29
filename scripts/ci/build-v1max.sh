#!/usr/bin/env bash
# Build the Keychron V1 Max vial8 firmware (QMK + Vial) on Ubuntu 24.04.
#   usage: build-v1max.sh <version> <outdir>
# Same toolchain and source pin as firmware/qmk/v1_max_ansi_encoder/vial8/BUILD-AND-FLASH.adoc,
# so a CI build should match a local WSL build.
set -euo pipefail
ver=${1:?version}; out=${2:?outdir}
mkdir -p "$out"
out=$(cd "$out" && pwd)
root=$(cd "$(dirname "$0")/../.." && pwd)
src=$root/firmware/qmk/v1_max_ansi_encoder/vial8
QMK_REPO=https://github.com/Tymon3310/vial-qmk.git
QMK_SHA=ab64ffa3b40b7eaf75b6b5eb756f200b5e42ea68

if ! command -v arm-none-eabi-gcc >/dev/null || ! command -v dfu-suffix >/dev/null; then
  sudo_=$(command -v sudo || true)
  $sudo_ apt-get update -qq
  DEBIAN_FRONTEND=noninteractive $sudo_ apt-get install -y -qq git make python3-pip python3-venv \
    gcc-arm-none-eabi binutils-arm-none-eabi libnewlib-arm-none-eabi dfu-util
fi
arm-none-eabi-gcc --version | head -1

work=$(mktemp -d)
git -C "$work" init -q qmk
cd "$work/qmk"
git remote add origin "$QMK_REPO"
git fetch -q --depth 1 origin "$QMK_SHA"
git checkout -q FETCH_HEAD
git submodule update -q --init --recursive --depth 1

python3 -m venv "$work/venv"
"$work/venv/bin/pip" install -q qmk -r requirements.txt
export PATH="$work/venv/bin:$PATH"
qmk config user.qmk_home="$PWD" >/dev/null

km=keyboards/keychron/v1_max/ansi_encoder/keymaps/vial8
mkdir -p "$km" users/vial8
cp "$src"/{config.h,keymap.c,rules.mk,vial.json} "$km"/
cp "$src/userspace/post_config.h" users/vial8/
make -j"$(nproc)" keychron/v1_max/ansi_encoder:vial8

mkdir -p "$out"
cp keychron_v1_max_ansi_encoder_vial8.bin "$out/keychron_v1_max_ansi_encoder_vial8-v$ver.bin"
ls -l "$out"
