# Reproducing `vial8`: Vial firmware with 8 layers for the Keychron V1 Max (ANSI, knob)

> Historical build notes: layer counts, versions, hashes and validation results below refer to the revisions identified in each section. The current v0.11 working source has seven layers and must be built and checked separately.

Backlog: TASK-36 (and subtasks .1 to .5). Built and flashed 2026-12-12.

## 1. Target hardware

| Item | Value | How it was confirmed |
|---|---|---|
| Board | Keychron V1 Max, ANSI, rotary knob | USB ID match below |
| USB VID:PID (running) | `3434:0913` | `Get-PnpDevice` (Windows) |
| USB VID:PID (bootloader) | `0483:DF11` (STM32 ROM DFU) | `dfu-util -l` |
| MCU / flash | STM32F401, internal flash at `0x08000000` (4x16K + 64K + 128K sectors) | DFU alt 0 descriptor |
| QMK target | `keychron/v1_max/ansi_encoder` | product ID `0x0913` appears in this target's `keyboard.json` |

## 2. Source

| Item | Value |
|---|---|
| Repository | https://github.com/Tymon3310/vial-qmk (community fork, **not** official Vial or Keychron) |
| Branch | `vial-updated-keychron` |
| Commit | `ab64ffa3b40b7eaf75b6b5eb756f200b5e42ea68` |
| Base keymap | `keyboards/keychron/v1_max/ansi_encoder/keymaps/vial/` |

**Why this fork:**
- Official `vial-kb/vial-qmk` has the wired V1 (`keyboards/keychron/v1`) but not `v1_max`. It doesn't carry Keychron's wireless stack (Bluetooth/2.4G).
- This fork merges Keychron's wireless code with Vial, and its landing page (https://github.com/Tymon3310/keychron-vial) lists the V1 MAX as supported.
- Before using it, I confirmed that its `vial.json` declares `0x3434`/`0x0913` and that `rules.mk` includes `keyboards/keychron/common/wireless/wireless.mk`.

Submodule commits at build time:

```
lib/chibios          41e112ce20d85dd8be9362777fbf107586d1cbd2
lib/chibios-contrib  58047eb6b31eedc320b20720fea4b8273a7dd71e
lib/googletest       e2239ee6043f73722e7aa812a459f54a28552929
lib/lufa             549b97320d515bfca2f95c145a67bd13be968faa
lib/lvgl             e19410f8f8a256609da72cff549598e0df6fa4cf
lib/pico-sdk         d0c5cac430cc955b65efa0e899748853d9a80928
lib/printf           c2e3b4e10d281e7f0f694d3ecbd9f320977288cc
lib/vusb             819dbc1e5d5926b17e27e00ca6d3d2988adae04e
```

## 3. Changes: new keymap `vial8`

The new keymap was made by copying `keymaps/vial/` to `keymaps/vial8/`. **No board-level files were changed, and nothing was deleted.** The full diff is in `vial-to-vial8.patch` in this folder.

| File | Change | Why |
|---|---|---|
| `config.h` | **Added** `#define DYNAMIC_KEYMAP_LAYER_COUNT 8` | VIA/Vial default to 4 dynamic layers. This setting is the number Vial reads from the board (`0x11 get_layer_count`) and the number of layers it reserves in EEPROM. |
| `keymap.c` | **Added** enum entries `L4, L5, L6, L7` | The compiled `keymaps[]` array needs an entry for each layer to seed defaults. |
| `keymap.c` | **Added** 4 `LAYOUT_ansi_82(...)` blocks of 82 × `_______` | New layers start transparent, so they don't change how the board behaves until they're edited in Vial. |
| `keymap.c` | **Added** 4 `encoder_map` entries `ENCODER_CCW_CW(_______, _______)` | With `ENCODER_MAP_ENABLE`, the knob map must have one entry per layer. Transparent entries let the knob use the lower layer's mapping. |
| `config.h` | **Added** `ENABLE_RGB_MATRIX_SOLID_REACTIVE`, `_WIDE`, `_CROSS`, `_MULTICROSS`, `_NEXUS`, `ENABLE_RGB_MATRIX_MULTISPLASH`, `_SOLID_MULTISPLASH` (+ `RGB_MATRIX_KEYPRESSES` if missing) | Keychron's `info.json` only turns on 5 reactive effects (simple, multiwide, multinexus, splash, solid splash). VialRGB lists whatever effects the firmware reports, so turning these on is enough for them to appear in Vial's Lighting dropdown (and in the Fn+Q/Fn+A cycle). |
| `keymap.c` | **Added** `rgb_matrix_indicators_advanced_user()` + `layer_colors[]` | **Layer indicator.** When the highest active layer is above the current *default* layer, the key F*N* (matrix row 0, col *N*) lights for layer *N*: 1 red, 2 orange, 3 yellow, 4 green, 5 cyan, 6 blue, 7 magenta, scaled to the current brightness with a minimum of 96/255. It compares against the default layer because the Mac/Win switch sets the base to layer 0 or layer 2 (`v1_max.c` `dip_switch_update_kb`). It uses the F-row because Keychron's pairing indicator already uses keys 1–4. QMK's `_advanced_user` hook isn't used anywhere else in this keyboard's code (Keychron's own indicators use the `_kb`/`_user` hooks). It only shows while the RGB matrix is on. |
| `keymap.c` | **v0.3: replaced** the layer set with the plan in `LAYOUT.md` (0 Base, 1 Gaming, 2 Symbols, 3 Fn, 4 Numpad, 5 Nav, 6 Box, 7 spare) | Home-row mods (CGAS), Hyper on Tab, layer-taps on Caps/Space/G/H/Z, and one shared base instead of Mac/Win copies. Fn must be `MO(3)` because Keychron's `FN_KEY_1/2` are fixed to `MO(1)`/`MO(3)` in the board `config.h` (the keymap `config.h` is read first, so it cannot override them) and the Fn+J+Z factory reset depends on it. |
| `keymap.c` | **v0.3: added** `housekeeping_task_user()` default-layer lock, and the Mac/Win switch read from pin `A3` | The switch no longer picks a Mac or Win base layer; it turns the layer indicator on (Win) or off (Mac). |
| `keymap.c` | **v0.3: added** custom keycodes in `QK_USER` (Alt codes, tap-dances, `</` and `=>`), `process_record_user()` | Keychron's own keycodes fill `QK_KB`, so ours start at `QK_USER` (`0x7E40`). Vial's built-in tap dance only has single/double tap, so the 3-tap bracket dances are done in code. |
| `keymap.c` | **v0.3: added** Fn+GUI+Alt 3-second Alt/GUI swap with 5-second glow; active-key layer indicator | See `LAYOUT.md`. |
| `keymap.c` | **v0.3: added** `chordal_hold_handedness()` and a one-time write of Vial QMK Settings (tapping term 200, quick tap 200, Flow Tap 150, Permissive Hold, Chordal Hold) guarded by `eeconfig_read_user()` | Vial stores these settings in EEPROM and resets them to 0/off. The `#define`s in `config.h` are ignored for them. |
| `keymap.c` | **v0.8: renumbered** the layers to 0 Base, 1 Fn, 2 Numpad, 3 Nav, 4 Symbols, 5 Other (was Box), 6 NoMods (was Gaming), 7 Spare; added `layer_state_set_user` to pause NoMods while Fn is held; Numpad Esc = `TO(0)`, Numpad F1–F12 = F13–F24; Fn Enter = GUI+Shift+X; Nav Prev Tab uses left Ctrl; Other + P repeats while held (Windows); `V3_DEFAULTS_MAGIC` bumped to `0x56330004` | Code cleanliness. Fn stays at 1 (Keychron's factory reset needs `MO(1)` or `MO(3)`). The bump makes the first boot reload the keymap, because every stored layer moved. See `LAYOUT.md`. |
| `rules.mk` | **v0.3: added** `CAPS_WORD_ENABLE = yes` | For `CW_TOGG` on Symbols + Space. |
| `rules.mk` | (otherwise unchanged) | Already sets `VIA_ENABLE`, `VIAL_ENABLE`, `ENCODER_MAP_ENABLE`, `VIALRGB_ENABLE`. |
| `vial.json` | Unchanged | The layout and matrix (6×16) are the same. The layer count comes from the firmware, not this file. |
| `config.h` UID / unlock combo | Kept from `vial` | UID `55 4C D3 9D EE 0B C4 07` matches the shipped `vial.json`. The unlock combo is (0,0)+(3,13) = **Esc + Enter**. |

The existing layers 0–3 (Mac base, Mac Fn, Win base, Win Fn) are unchanged. The back Mac/Win switch selects between layer 0 and layer 2.

### Why no EEPROM/board change was needed

The Q1 Max 8-layer change ([PR #11](https://github.com/Tymon3310/vial-qmk/pull/11)) also raised `wear_leveling.logical_size` from 2048 to 3072. Here, `keyboards/keychron/v1_max/info.json` **already** has `logical_size: 3072` and `backing_size: 6144`:

- Keymap: 8 layers × 6 rows × 16 cols × 2 B = **1536 B**
- Encoder map: 8 × 1 encoder × 2 directions × 2 B = **32 B**

That leaves about 1.4 KB for Vial's macros, tap dance, combos and key overrides. The build reported no EEPROM size errors.

## 4. Build environment

The build ran in WSL `Ubuntu-24.04`, with the source tree in the Linux filesystem (`~/src/vial-qmk`).

```bash
sudo apt-get install -y git make python3-pip python3-venv \
  gcc-arm-none-eabi binutils-arm-none-eabi libnewlib-arm-none-eabi dfu-util
# arm-none-eabi-gcc 13.2.1 (15:13.2.rel1-2)

git clone -b vial-updated-keychron --recurse-submodules \
  https://github.com/Tymon3310/vial-qmk.git ~/src/vial-qmk
cd ~/src/vial-qmk && git checkout ab64ffa3b40b7eaf75b6b5eb756f200b5e42ea68 \
  && git submodule update --init --recursive

python3 -m venv ~/.venv-qmk
~/.venv-qmk/bin/pip install qmk -r requirements.txt
source ~/.venv-qmk/bin/activate
qmk config user.qmk_home=$PWD
```

**Network quirk on this machine:** inside WSL, connections to GitHub and PyPI fail TLS verification (the certificate isn't trusted, most likely because of TLS inspection on this network). Certificate checks were **not** turned off. Instead:

1. Clone on Windows with `git clone ... --depth 1 --recurse-submodules --shallow-submodules -c core.autocrlf=false`, then copy the tree into `~/src/`.
2. Download Linux wheels on Windows with:
   `pip download -d wheels -r requirements.txt qmk --only-binary=:all: --platform manylinux2014_x86_64 --platform manylinux_2_28_x86_64 --platform any --python-version 3.12`
3. Install them in WSL with `pip install --no-index --find-links wheels qmk -r requirements.txt`.

## 5. Build

```bash
cp -r <this folder>/{config.h,keymap.c,rules.mk,vial.json} \
  keyboards/keychron/v1_max/ansi_encoder/keymaps/vial8/
mkdir -p users/vial8 && cp <this folder>/userspace/post_config.h users/vial8/   # v0.6+
make -j8 keychron/v1_max/ansi_encoder:vial8
sha256sum keychron_v1_max_ansi_encoder_vial8.bin
```

Expected output:

| File | Size | SHA-256 |
|---|---|---|
| `keychron_v1_max_ansi_encoder_vial8-v0.8.bin` (**v0.8**: layers renumbered, NoMods/Other names, Numpad Esc + F13–F24, Fn revision; built, not flashed) | 122,840 B | `562faf97fea7b1106c9a0521af4de63925b70808c1fc0d082d9ff81e806c1bc3` |
| `keychron_v1_max_ansi_encoder_vial8.bin` (**v0.7**: Mac/Win switch picks platform: Alt/GUI swap + Ctrl→Cmd shortcuts) | 122,496 B | `186fae2727b5b3c1a24f43e5514711ebbf29c005bd22c8654a8e6bbcec56ab02` |
| v0.6 (removed Cycle/Digital Rain/Jellybean effects via `users/vial8/post_config.h`; default Solid Reactive Cross, teal, 60%/75%; built, not flashed) | 122,232 B | `8347f89902df1c17ab7053c9d59522c8d431a2424a54e5b8bc033fcb19465aaa` |
| v0.5 (per-key layer colours on Symbols/Fn/Numpad/Nav; flashed 2026-12-13) | 129,956 B | `10517e017390b8a3fbffd99df1331644adfc3cf7ec53556f665801f74ef1d34a` |
| v0.4 (bracket tap-dances, O/P = -/=, Del blinks on swap; flashed 2026-12-13) | 129,652 B | `3649b7f3af29f3b3ee7e967c8b166f47fa386d8fe274a90b065b66a9b3734ba4` |
| v0.3 (full layout, see `LAYOUT.md`; flashed 2026-12-13) | 129,500 B | `2156ce973a70a3f01b0456650ca7928cc936c4ed598fa759a6e4ab7e67847d7f` |
| v0.2 (+ reactive effects, F-key layer indicator; built, never flashed) | 127,964 B | `69e3dd5ff5816e28c3d1952628c2d355ebd805bc7101a82bd16e885972ba11a5` |
| v0.1 (8 layers only, superseded) | 127,336 B | `11c32e0cdeaf0ca8c1634f50889f1932cb380fa0a801c25cc7eca656aa3fc1b9` |

The build may not be byte-for-byte identical on other machines (different toolchain or build path), so compare functionally (section 7) as well as by hash.

### Version numbers

`vial8` versions have two parts, `v0.N`, and the version is `VIAL8_VERSION` in `keymap.c`. Each release adds 1 to N. The parts are compared as numbers, so v0.9 is followed by v0.10, not v1.0. There is no third (patch) number: a fix is a new release too. The major number stays 0 until the layout is declared stable.

Builds before 2026-12-13 were called v1, v2, v3, v3.1–v3.4; they are now v0.1–v0.7 in the same order. `V3_DEFAULTS_MAGIC` in `keymap.c` is an internal EEPROM reset value, not the version; changing it resets the stored keymap once.

For the step-by-step onboarding procedure, see `BUILD-AND-FLASH.md`.

## 6. Flash (Windows)

Install the flashing tool: `scoop install dfu-util` (0.11).

Put the board in bootloader mode:
1. Set the back toggle to **Cable**.
2. Hold **Esc** while unplugging the USB cable.
3. Keep **Esc** held as you plug the cable back into the PC directly.
4. Wait a few seconds, then release **Esc**.

The board stays dark and appears as `STM32 BOOTLOADER` (`0483:DF11`).

```powershell
dfu-util -l                                   # should list alt 0 "@Internal Flash /0x08000000"
# Back up the stock firmware first (256 KB read of the internal flash):
dfu-util -d 0483:df11 -a 0 -s 0x08000000:262144 -U stock-backup.bin
# Flash:
dfu-util -d 0483:df11 -a 0 -s 0x08000000:leave -D keychron_v1_max_ansi_encoder_vial8.bin
```

`dfu-util` may print `status(10) = Device's firmware is corrupt` when it first connects. That message is normal for a board sitting in the ROM bootloader and isn't an error.

Our stock backup: `../stock-backup.bin`, 262,144 B, SHA-256 `b5368f69cdabee0a5d0688033a573bd4a06824e249a8224d6119140497f91b61`. **To roll back**, flash it the same way with `-D ..\stock-backup.bin`, or use Keychron's official firmware.

## 7. Verify

After flashing, the board comes back as `3434:0913` with a USB serial starting **`VIAL:`** (here `VIAL:F64C2B3C`). That serial format is how the Vial app recognizes a Vial board.

To query it directly over raw HID (usage page `0xFF60`, usage `0x61`, 32-byte reports), using Python `hidapi`:

| Command | Expected |
|---|---|
| `0x01` (VIA protocol version) | `9` |
| `0xFE 0x00` (Vial get keyboard ID) | Vial protocol `6`, UID `554cd39dee0bc407` |
| `0x11` (dynamic keymap layer count) | **`8`** |
| `0x04 0 0 0` (layer 0, row 0, col 0) | `0x0029` (`KC_ESC`) |
| `0x04 7 0 0` (layer 7, row 0, col 0) | `0x0001` (`KC_TRNS`) |
| v0.3–v0.7: `0x04 3 0 0` (Fn layer, Esc position) | `0x5261` (`TG(1)`) |
| v0.8+: `0x04 1 0 0` (Fn layer, Esc position) | `0x5266` (`TG(6)`, NoMods) |
| v0.8+: `0x04 2 0 0` (Numpad, Esc position) | `0x5200` (`TO(0)`) |
| v0.3 only: `0x04 0 3 1` (layer 0, A) | `0x2104` (`LCTL_T(KC_A)`) |

The first five matched v0.1 on 2026-12-12. v0.3 has not been flashed yet.

Then check in the app at https://vial.rocks (or Vial desktop), **not VIA**:
- The board connects, and **Esc + Enter** unlocks editing.
- Layers 0–7 are shown.
- A remapped key keeps its change after unplugging and replugging.
- Lighting → Effect lists all 12 reactive effects (Solid Reactive, Simple, Wide, Multiwide, Cross, Multicross, Nexus, Multinexus, Splash, Multisplash, Solid Splash, Solid Multisplash).
- v0.3, switch in Win position: holding Fn lights the Fn-layer keys white; holding Space lights the nav keys cyan. Switch to Mac: no layer lights.
- v0.3: Fn+Esc turns gaming on (Esc glows red), Fn+Esc again turns it off.
- v0.3: hold Fn+GUI+Alt for 3 s; the key that now sends GUI glows amber for 5 s.
- v0.3: hold Z and tap I: `┬` appears (Windows). With Shift: `╦`.
- 2.4G and Bluetooth pairing still work (Fn+1/2/3 for BT hosts, Fn+4 for 2.4G).

## 8. Files in this folder

| File | Purpose |
|---|---|
| `config.h`, `keymap.c`, `rules.mk`, `vial.json` | The `vial8` keymap source |
| `vial-to-vial8.patch` | Exact diff from the fork's `vial` keymap |
| `keychron_v1_max_ansi_encoder_vial8.bin` | The flashed binary |
| `../stock-backup.bin` | The board's original firmware, read before flashing |
| `LAYOUT.md` | Diagrams of all 8 layers in v0.3 |
| `../../../../scripts/kbdraw-v1max.py` | Regenerates the diagrams in `LAYOUT.md` (`python scripts/kbdraw-v1max.py <path-to-LAYOUT.md>`) |
