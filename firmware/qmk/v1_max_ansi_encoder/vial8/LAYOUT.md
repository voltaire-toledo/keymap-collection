# Keychron V1 Max: vial8 v0.8 layout

> Historical layout for v0.8. The current working source is v0.11 and has a combined Function/Numpad layer and different layer numbers. See the repository README and interactive keymap for the current preview.

Status: **built** (`keychron_v1_max_ansi_encoder_vial8-v0.8.bin`, see REPRODUCE.md for the hash). Not flashed yet.
Target OS: mostly Windows (layer 5 uses Alt codes). The Mac/Win switch swaps Alt/GUI and turns Ctrl shortcuts into Cmd.

**Repeating line (Other + P, Windows):** hold **Z**, then hold **P** to draw a horizontal line (─; hold Shift first for ═). After 400 ms it repeats about every 130 ms until you release P, press another key, or release Z. Other Alt-code keys type once.

## Legend

| Mark | Meaning |
|---|---|
| `A⌃` `S◆` `D⌥` `F⇧` | Home-row mod: tap gives the letter, hold gives Ctrl / GUI / Alt / Shift (CGAS, mirrored on the right) |
| `G•S` | Tap gives the letter, hold gives layer **S**ymbols |
| *(blank key)* | Transparent: falls through to the base layer |
| `■ HELD` | The key you are holding to reach this layer |
| `⇧ ╔` over `┌` | Shift gives the top character, plain tap gives the middle one |
| `✦` | Hyper (Ctrl+Shift+Alt+GUI) |
| `KC_RALT` | Right Alt (AltGr); replaces MEH in v0.1_b1 |

## Layer order (and why it looks this way)

| # | Layer | Source name | Entry | Type | Indicator color |
|---|---|---|---|---|---|
| 0 | Base | `BASE` | — | — | none |
| 1 | Fn | `FN` | hold **Fn** | hold | only the keys listed under Layer 1 |
| 2 | Numpad | `NUM` | hold **Caps** (Fn+Caps locks it, Esc unlocks) | hold / lock | green |
| 3 | Nav / selection | `NAV` | hold **Space** | hold | cyan |
| 4 | Symbols | `SYM` | hold **G** or **H** | hold | magenta |
| 5 | Other (box drawing, Alt codes) | `OTHER` | hold **Z** | hold | yellow |
| 6 | NoMods (gaming / plain typing) | `NOMODS` | **Fn+Esc** on, **Fn+Esc** off | stays on | red, Esc only |
| 7 | *spare* | `SPARE` | — | — | orange |

Why the numbers are what they are:

- **Fn must be layer 1 or 3.** Keychron's factory reset (Fn+J+Z) only recognises `MO(1)` or `MO(3)` as the Fn key, and that is fixed in Keychron's board config.
- **NoMods (6) sits above Fn (1).** QMK gives the *highest* active layer priority, so on its own NoMods would hide Fn+Esc. `layer_state_set_user` pauses NoMods while Fn is held; Fn+Esc then turns it off for good, otherwise releasing Fn resumes it.
- **Z is hold-to-use, not one-shot.** A one-shot `OSL` on Z would stop Z from typing "z". It is `LT(5, Z)`: tap gives z, hold opens the Other layer.

**Indicator:** on the active layer, every key that does something lights in that layer's color (Fn lights only its listed keys). Reactive lighting runs independently.

**Upgrading from v0.7 or older:** the first boot reloads the whole keymap from the firmware, because every layer moved. Edits made in Vial are lost; back them up first.

---

## Layer 0: Base

```text
╭─────────╮ ╭─────────┬─────────┬─────────┬─────────╮ ╭─────────┬─────────┬─────────┬─────────╮ ╭─────────┬─────────┬─────────┬─────────╮  ╭─────────╮  ╭───────╮
│         │ │         │         │         │         │ │         │         │         │         │ │         │         │         │         │  │         │ ╭╯ Mute  ╰╮
│   Esc   │ │    F1   │    F2   │    F3   │    F4   │ │   F5    │    F6   │    F7   │    F8   │ │    F9   │   F10   │   F11   │   F12   │  │   Del   │ │         │
│         │ │         │         │         │         │ │         │         │         │         │ │         │         │         │         │  │         │ ╰╮ Vol ± ╭╯
├─────────┼─┴───────┬─┴───────┬─┴───────┬─┴───────┬─┴─┴─────┬───┴─────┬───┴─────┬───┴─────┬───┴─┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴──┴─────────┤  ╰───────╯
│    ~    │    !    │    @    │    #    │    $    │    %    │    ^    │    &    │    *    │    (    │    )    │    _    │    +    │                  │ ╭─────────╮
│    `    │    1    │    2    │    3    │    4    │    5    │    6    │    7    │    8    │    9    │    0    │    -    │    =    │        BKSP      │ │  PrtSc  │
│         │         │         │         │         │         │         │         │         │         │         │         │         │                  │ │         │
├─────────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬─────────────┤ ├─────────┤
│   TAP: Tab   │         │         │         │         │         │         │         │         │         │         │    {    │    }    │      |      │ │         │
│              │    Q    │    W    │    E    │    R    │    T    │    Y    │    U    │    I    │    O    │    P    │    [    │    ]    │      \      │ │   Ins   │
│ HOLD: ✦HYPR  │         │         │         │         │         │         │         │         │         │         │         │         │             │ │         │
├──────────────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴─────────────┤ ├─────────┤
│     TAP: Esc    │  TAP=A  │  TAP=S  │  TAP=D  │  TAP=F  │  TAP=G  │  TAP=H  │  TAP=J  │  TAP=K  │  TAP=L  │ TAP=;/: │    "    │                    │ │         │
│                 │   HLD=  │   HLD=  │   HLD=  │   HLD=  │   HLD=  │   HLD=  │   HLD=  │   HLD=  │   HLD=  │   HLD=  │    '    │        RETURN      │ │   F17   │
│   HOLD: MO(2)   │  L_CTRL │  L_GUI  │  L_ALT  │ L_SHIFT │  MO(4)  │  MO(4)  │ R_SHIFT │  R_ALT  │  R_GUI  │  R_CTRL │         │                    │ ╰─────────╯
├─────────────────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───────────┬────────╯
│                     │  TAP=Z  │         │         │         │         │         │         │    <    │    >    │    ?    │                 │  ╭────────╮
│       L_SHIFT       │   HLD=  │    X    │    C    │    V    │    B    │    N    │    M    │    ,    │    .    │    /    │     R_SHIFT     │  │        │
│                     │  MO(5)  │         │         │         │         │         │         │         │         │         │                 │  │   ↑    │
├───────────┬─────────┴─┬───────┴───┬─────┴─────────┴─────────┴─────────┴─────────┴─────────┴───────┬─┴───────┬─┴───────┬─┴───────┬─────────╯  │        │
│           │           │           │                           TAP: SPACE                          │         │         │         │   ╭────────┼────────┼────────╮
│   L_CTRL  │   L_GUI   │   L_ALT   │                                                               │  R_ALT  │    Fn   │  R_CTRL │   │        │        │        │
│           │           │           │                        HOLD: MO(3) NAV                        │   ⌃⇧⌥   │  MO(1)  │         │   │   ←    │   ↓    │   →    │
╰───────────┴───────────┴───────────┴───────────────────────────────────────────────────────────────┴─────────┴─────────┴─────────╯   │        │        │        │
                                                                                                                                      ╰────────┴────────┴────────╯
```

- **Tab:** tap gives Tab, hold gives ✦ Hyper.
- **Caps:** tap gives Esc, hold gives Numpad.
- **Space:** tap gives Space, hold gives Nav.
- **Z:** tap gives z, hold gives the Other layer.
- **Right column:** Del, PrtSc, Ins and F17 are kept from your current VIA map.
- **Knob:** turn for volume, press for mute.
- **Home-row mods:**
  - tapping term 200 ms, quick-tap 200 ms
  - Permissive Hold plus Chordal Hold: same-hand rolls stay letters
  - Flow Tap 150 ms: tap-hold keys typed mid-word stay letters
  - **No separate pinky term for A and ;.** Vial owns the tapping-term function, so a per-key term would mean patching Vial itself. Raise the global term in Vial if A still misfires.

## Layer 1: Fn (hold Fn)

```text
╭─────────╮ ╭─────────┬─────────┬─────────┬─────────╮ ╭─────────┬─────────┬─────────┬─────────╮ ╭─────────┬─────────┬─────────┬─────────╮  ╭─────────╮  ╭───────╮
│         │ │         │         │         │         │ │         │         │         │         │ │         │         │         │         │  │         │ ╭╯ RGB on╰╮
│  NoMods │ │ Bright- │ Bright+ │ TaskView│ Explorer│ │   RGB-  │   RGB+  │   Prev  │   Play  │ │   Next  │   Mute  │   Vol-  │   Vol+  │  │         │ │         │
│  TG(6)  │ │         │         │         │         │ │         │         │         │         │ │         │         │         │         │  │ ✱ blinks│ ╰╮ RGB ± ╭╯
├─────────┼─┴───────┬─┴───────┬─┴───────┬─┴───────┬─┴─┴─────┬───┴─────┬───┴─────┬───┴─────┬───┴─┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴──┴─────────┤  ╰───────╯
│         │ tap/hold│ tap/hold│ tap/hold│ tap/hold│         │         │         │         │         │         │         │         │                  │ ╭─────────╮
│         │   BT1   │   BT2   │   BT3   │   2.4G  │         │         │         │         │         │         │         │         │                  │ │         │
│         │         │         │         │         │         │         │         │         │         │         │         │         │                  │ │         │
├─────────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬─────────────┤ ├─────────┤
│              │         │         │         │         │         │         │         │         │         │         │         │         │             │ │         │
│              │   Mode  │   Hue+  │   Sat+  │   Spd+  │         │         │         │         │         │         │         │         │             │ │         │
│              │         │         │         │         │         │         │         │         │         │         │         │         │             │ │         │
├──────────────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴─────────────┤ ├─────────┤
│                 │         │         │         │         │         │         │         │         │         │         │         │                    │ │         │
│   🔒 Num Layer  │         │         │         │         │         │         │         │         │         │         │         │    GUI+Shift+X     │ │         │
│      TG(2)      │         │         │         │         │         │         │         │         │         │         │         │                    │ ╰─────────╯
├─────────────────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───────────┬────────╯
│                     │         │         │         │         │         │         │         │         │         │         │                 │  ╭────────╮
│                     │         │         │         │         │ Battery │         │         │         │         │         │                 │  │  PgUp  │
│                     │         │         │         │         │         │         │         │         │         │         │                 │  │        │
├───────────┬─────────┴─┬───────┴───┬─────┴─────────┴─────────┴─────────┴─────────┴─────────┴───────┬─┴───────┬─┴───────┬─┴───────┬─────────╯  │        │
│           │  HOLD 3s  │  HOLD 3s  │                                                               │         │         │         │   ╭────────┼────────┼────────╮
│           │    +ALT   │    +GUI   │                                                               │         │  ■ HELD │         │   │  Home  │  PgDn  │  End   │
│           │    SWAP   │    SWAP   │                                                               │         │         │         │   │        │        │        │
╰───────────┴───────────┴───────────┴───────────────────────────────────────────────────────────────┴─────────┴─────────┴─────────╯   │        │        │        │
                                                                                                                                      ╰────────┴────────┴────────╯
```

- **NoMods** (`TG(6)`, on Esc): turns layer 6 (gaming / plain typing) on or off.
- **Num Layer** (on the Caps position): locks the Numpad layer on. Press it again, or Esc on the Numpad, to unlock.
- **Enter:** GUI+Shift+X (Win+Shift+X on Windows, Cmd+Shift+X on Mac).
- **Arrows:** ↑ PgUp, ← Home, ↓ PgDn, → End.
- **Tab** falls through to Base (RGB on/off is on the knob press).
- **Knob:** turn for RGB brightness, press to toggle RGB.
- **Right column below the knob (v0.1_b1):** Fn+PrtSc sends Pause and Fn+Ins sends Scroll Lock. On Base, those keys send Print Screen and Insert.
- **Lights:** white on Esc, Caps, B and the arrows; blue on 1–3; purple on Q W E R; red on J and Z. Nothing else lights.
- **Caps light (v0.1_b7):** the Caps key is green while Caps Lock or Caps Word (Symbols + Space) is on; Esc is also white for Caps Lock. This includes when the backlight is off.
- **Alt/GUI swap:** the Fn + GUI + Alt 3-second swap was removed in v0.1_b1. Use the rear Win/Mac switch.
- **BT1–3, 2.4G, Bat:** Keychron's own wireless keys, in the same positions as stock. 2.4G only does something in wireless mode with a Keychron 2.4 GHz receiver plugged in.
  - Tap to switch to that connection.
  - Hold to pair.
  - Bat shows the battery level.
- **F-row swap (v0.1_b5):** hold Fn+Esc for 3 seconds to put media keys first, and again to go back. F1–F12 blink three times (green = media first, blue = F-keys first) and Esc stays green while media keys are first. A tap of Fn+Esc still toggles NoMods. Applies to Mac and Win modes.
- **Keychron factory reset is unchanged:** hold Fn+J+Z. **Warning:** Fn+J+Z is a factory reset, not a way into bootloader mode. Holding it for 3 seconds erases your Vial key changes and macros, resets lighting and wireless pairing, and turns permissive hold and chordal hold off until you unplug and replug the keyboard. To flash firmware, hold Esc while plugging in the cable.

## Layer 2: Numpad (hold Caps; Fn+Caps locks it; Esc returns to Base)

```text
╭─────────╮ ╭─────────┬─────────┬─────────┬─────────╮ ╭─────────┬─────────┬─────────┬─────────╮ ╭─────────┬─────────┬─────────┬─────────╮  ╭─────────╮  ╭───────╮
│  → Base │ │   F13   │   F14   │   F15   │   F16   │ │   F17   │   F18   │   F19   │   F20   │ │   F21   │   F22   │   F23   │   F24   │  │         │ │         │
│  TO(0)  │ │         │         │         │         │ │         │         │         │         │ │         │         │         │         │  │         │ │         │
│         │ │         │         │         │         │ │         │         │         │         │ │         │         │         │         │  │         │ ╰╮ Word ±╭╯
├─────────┼─┴───────┬─┴───────┬─┴───────┬─┴───────┬─┴─┴─────┬───┴─────┬───┴─────┬───┴─────┬───┴─┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴──┴─────────┤  ╰───────╯
│         │         │         │         │         │         │         │         │         │         │         │         │         │                  │ ╭─────────╮
│         │         │         │         │         │         │         │  NumLk  │    /    │    *    │    -    │         │         │       BKSP       │ │         │
│         │         │         │         │         │         │         │         │         │         │         │         │         │                  │ │         │
├─────────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬─────────────┤ ├─────────┤
│              │         │         │         │         │         │         │         │         │         │         │         │         │             │ │         │
│              │         │         │         │         │         │         │    7    │    8    │    9    │    +    │         │         │             │ │         │
│              │         │         │         │         │         │         │         │         │         │         │         │         │             │ │         │
├──────────────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴─────────────┤ ├─────────┤
│                 │         │         │         │         │         │         │         │         │         │         │         │                    │ │         │
│      ■ HELD     │   CTRL  │   GUI   │   ALT   │  SHIFT  │         │   Tab   │    4    │    5    │    6    │    ,    │    =    │      KP ENTER      │ │         │
│                 │         │         │         │         │         │         │         │         │         │         │         │                    │ ╰─────────╯
├─────────────────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───────────┬────────╯
│                     │         │         │         │         │         │         │         │         │         │         │                 │  ╭────────╮
│                     │         │         │         │         │         │         │    1    │    2    │    3    │    .    │                 │  │        │
│                     │         │         │         │         │         │         │         │         │         │         │                 │  │        │
├───────────┬─────────┴─┬───────┴───┬─────┴─────────┴─────────┴─────────┴─────────┴─────────┴───────┬─┴───────┬─┴───────┬─┴───────┬─────────╯  │        │
│           │           │           │                                                               │         │         │         │   ╭────────┼────────┼────────╮
│           │           │           │                               0                               │         │         │         │   │        │        │        │
│           │           │           │                                                               │         │         │         │   │        │        │        │
╰───────────┴───────────┴───────────┴───────────────────────────────────────────────────────────────┴─────────┴─────────┴─────────╯   │        │        │        │
                                                                                                                                      ╰────────┴────────┴────────╯
```

- The right hand is a standard numpad layout. The thumb types 0.
- The left home row holds plain mods, for Ctrl+digit and Shift+digit.
- **Esc** (`TO(0)`) turns every other layer off and returns to Base, so it also clears a Fn+Caps lock.
- **F1–F12** send **F13–F24**, free for app or AutoHotkey shortcuts.

## Layer 3: Nav / selection (hold Space)

```text
╭─────────╮ ╭─────────┬─────────┬─────────┬─────────╮ ╭─────────┬─────────┬─────────┬─────────╮ ╭─────────┬─────────┬─────────┬─────────╮  ╭─────────╮  ╭───────╮
│         │ │         │         │         │         │ │         │         │         │         │ │         │         │         │         │  │         │ ╭╯       ╰╮
│         │ │         │         │         │         │ │         │         │         │         │ │         │         │         │         │  │         │ │         │
│         │ │         │         │         │         │ │         │         │         │         │ │         │         │         │         │  │         │ ╰╮ Sel ± ╭╯
├─────────┼─┴───────┬─┴───────┬─┴───────┬─┴───────┬─┴─┴─────┬───┴─────┬───┴─────┬───┴─────┬───┴─┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴──┴─────────┤  ╰───────╯
│         │         │         │         │         │         │         │         │         │         │         │         │         │                  │ ╭─────────╮
│         │         │         │         │         │         │         │         │         │         │         │         │         │                  │ │         │
│         │         │         │         │         │         │         │         │         │         │         │         │         │                  │ │         │
├─────────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬─────────────┤ ├─────────┤
│              │         │         │         │         │         │         │         │         │         │         │         │         │             │ │         │
│              │  Alt+F4 │  Ctrl+W │         │         │         │         │   Del   │    ↑    │   Bksp  │         │         │         │             │ │         │
│              │         │         │         │         │         │         │         │         │         │         │         │         │             │ │         │
├──────────────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴─────────────┤ ├─────────┤
│                 │         │         │         │         │         │         │         │         │         │         │         │                    │ │         │
│                 │   CTRL  │   GUI   │   ALT   │  SHIFT  │  Space  │   Home  │    ←    │    ↓    │    →    │   End   │         │                    │ │         │
│                 │         │         │         │         │         │         │         │         │         │         │         │                    │ ╰─────────╯
├─────────────────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───────────┬────────╯
│                     │         │         │         │         │         │         │         │         │         │         │                 │  ╭────────╮
│                     │   Undo  │   Cut   │   Copy  │  Paste  │   Redo  │   PgUp  │   PgDn  │  Tab ←  │  Tab →  │         │                 │  │        │
│                     │         │         │         │         │         │         │         │         │         │         │                 │  │        │
├───────────┬─────────┴─┬───────┴───┬─────┴─────────┴─────────┴─────────┴─────────┴─────────┴───────┬─┴───────┬─┴───────┬─┴───────┬─────────╯  │        │
│           │           │           │                                                               │         │         │         │   ╭────────┼────────┼────────╮
│           │           │           │                             ■ HELD                            │         │         │         │   │        │        │        │
│           │           │           │                                                               │         │         │         │   │        │        │        │
╰───────────┴───────────┴───────────┴───────────────────────────────────────────────────────────────┴─────────┴─────────┴─────────╯   │        │        │        │
                                                                                                                                      ╰────────┴────────┴────────╯
```

- **Arrows:** an inverted T on I/J/K/L, with Home and End on either side.
- **Selecting text:** hold F (Shift) with the arrows to select. Add A (Ctrl) to select a word at a time.
- **Tab← / Tab→:** Ctrl+Shift+Tab and Ctrl+Tab, to switch browser and editor tabs.
- **Undo / Cut / Copy / Paste / Redo:** Ctrl+Z / X / C / V / Y.

## Layer 4: Symbols (hold G or H)

```text
╭─────────╮ ╭─────────┬─────────┬─────────┬─────────╮ ╭─────────┬─────────┬─────────┬─────────╮ ╭─────────┬─────────┬─────────┬─────────╮  ╭─────────╮  ╭───────╮
│         │ │         │         │         │         │ │         │         │         │         │ │         │         │         │         │  │         │ ╭╯       ╰╮
│         │ │         │         │         │         │ │         │         │         │         │ │         │         │         │         │  │         │ │         │
│         │ │         │         │         │         │ │         │         │         │         │ │         │         │         │         │  │         │ ╰╮ Zoom ±╭╯
├─────────┼─┴───────┬─┴───────┬─┴───────┬─┴───────┬─┴─┴─────┬───┴─────┬───┴─────┬───┴─────┬───┴─┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴──┴─────────┤  ╰───────╯
│         │         │         │         │         │         │         │         │         │         │         │         │         │                  │ ╭─────────╮
│         │         │         │         │         │         │         │         │         │         │         │         │         │                  │ │         │
│         │         │         │         │         │         │         │         │         │         │         │         │         │                  │ │         │
├─────────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬─────────────┤ ├─────────┤
│              │         │         │         │         │         │         │         │         │    _    │    +    │         │         │             │ │         │
│      `       │    !    │    @    │    #    │    $    │    %    │    ^    │    &    │    *    │    -    │    =    │    {    │    }    │      |      │ │         │
│              │         │         │         │         │         │         │         │         │         │         │         │         │             │ │         │
├──────────────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴─────────────┤ ├─────────┤
│                 │  TAP <  │  TAP [  │  TAP {  │  TAP (  │         │         │         │         │         │         │         │                    │ │         │
│        ~        │   CTRL  │   GUI   │   ALT   │  SHIFT  │  ■ HELD │  ■ HELD │  TAP )  │  TAP }  │  TAP ]  │  TAP >  │    '    │                    │ │         │
│                 │  2× <>  │  2× []  │  2× {}  │  2× ()  │         │         │  2× ()  │  2× {}  │  2× []  │  2× <>  │         │                    │ ╰─────────╯
├─────────────────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───────────┬────────╯
│                     │         │         │         │         │         │         │         │  TAP <  │  TAP </ │         │                 │  ╭────────╮
│                     │         │         │         │         │         │         │    M    │   ⇧ >   │   ⇧ >   │    \    │                 │  │        │
│                     │         │         │         │         │         │         │         │         │  2× </> │         │                 │  │        │
├───────────┬─────────┴─┬───────┴───┬─────┴─────────┴─────────┴─────────┴─────────┴─────────┴───────┬─┴───────┬─┴───────┬─┴───────┬─────────╯  │        │
│           │           │           │                                                               │         │         │         │   ╭────────┼────────┼────────╮
│           │           │           │                           CAPS WORD                           │         │         │         │   │        │        │        │
│           │           │           │                                                               │         │         │         │   │        │        │        │
╰───────────┴───────────┴───────────┴───────────────────────────────────────────────────────────────┴─────────┴─────────┴─────────╯   │        │        │        │
                                                                                                                                      ╰────────┴────────┴────────╯
```

- `■` is the key you are holding (G or H).
- **O / P** are `-` / `=` (Shift gives `_` / `+`).
- **A, S, D, F** and **J, K, L, ;** work the same way: tap types the opening bracket, Shift+tap the closing one, double-tap (275 ms) the pair with the cursor inside, and hold is the home-row modifier. A/; are `< >`, S/L are `[ ]`, D/K are `{ }`, F/J are `( )`.
- **Comma** taps for `<` and Shift+tap gives `>`. Use **;** to double-tap for the angle-bracket pair.
- **Period** taps for `</`, Shift+tap gives `>`, and double-tap gives `</>` with the cursor before `>`.
- **Quote and M** use their Base bindings.
- **Space:** Caps Word, which capitalises the current word for `CONSTANT_NAMES`.

## Layer 5: Other: box drawing and Alt-code characters (hold Z or /)

```text
╭─────────╮ ╭─────────┬─────────┬─────────┬─────────╮ ╭─────────┬─────────┬─────────┬─────────╮ ╭─────────┬─────────┬─────────┬─────────╮  ╭─────────╮  ╭───────╮
│         │ │         │         │         │         │ │         │         │         │         │ │         │         │         │         │  │         │ ╭╯       ╰╮
│         │ │         │         │         │         │ │         │         │         │         │ │         │         │         │         │  │         │ │         │
│         │ │         │         │         │         │ │         │         │         │         │ │         │         │         │         │  │         │ ╰╮       ╭╯
├─────────┼─┴───────┬─┴───────┬─┴───────┬─┴───────┬─┴─┴─────┬───┴─────┬───┴─────┬───┴─────┬───┴─┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴──┴─────────┤  ╰───────╯
│         │         │         │         │         │         │         │         │         │         │         │         │         │                  │ ╭─────────╮
│         │    –    │    —    │    …    │    •    │    ¶    │    §    │    ░    │    ▒    │    ▓    │    █    │    ▄    │    ▀    │                  │ │         │
│         │         │         │         │         │         │         │         │         │         │         │         │         │                  │ │         │
├─────────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬─────────────┤ ├─────────┤
│              │         │         │         │         │         │         │   ⇧ ╔   │   ⇧ ╦   │   ⇧ ╗   │   ⇧ ═   │ ⇧F21→AHK│ ⇧F22→AHK│             │ │         │
│              │    “    │    ”    │    €    │    ®    │    ™    │    ▌    │    ┌    │    ┬    │    ┐    │    ─    │    ╭    │    ╮    │             │ │         │
│              │         │         │         │         │         │         │         │         │         │         │         │         │             │ │         │
├──────────────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴─────────────┤ ├─────────┤
│                 │         │         │         │         │         │         │   ⇧ ╠   │   ⇧ ╬   │   ⇧ ╣   │   ⇧ ║   │ ⇧F23→AHK│      ⇧F24→AHK      │ │         │
│        ’        │    ←    │    ↓    │    ↑    │    →    │    £    │    ▐    │    ├    │    ┼    │    ┤    │    │    │    ╰    │         ╯          │ │         │
│                 │         │         │         │         │         │         │         │         │         │         │         │                    │ ╰─────────╯
├─────────────────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───────────┬────────╯
│                     │         │         │         │         │         │         │   ⇧ ╚   │   ⇧ ╩   │   ⇧ ╝   │         │                 │  ╭────────╮
│                     │  ■ HELD │    °    │    ©    │    ±    │    ÷    │    ×    │    └    │    ┴    │    ┘    │  ■ HELD │                 │  │        │
│                     │         │         │         │         │         │         │         │         │         │         │                 │  │        │
├───────────┬─────────┴─┬───────┴───┬─────┴─────────┴─────────┴─────────┴─────────┴─────────┴───────┬─┴───────┬─┴───────┬─┴───────┬─────────╯  │        │
│           │           │           │                                                               │         │         │         │   ╭────────┼────────┼────────╮
│           │           │           │                                                               │         │         │         │   │        │        │        │
│           │           │           │                                                               │         │         │         │   │        │        │        │
╰───────────┴───────────┴───────────┴───────────────────────────────────────────────────────────────┴─────────┴─────────┴─────────╯   │        │        │        │
                                                                                                                                      ╰────────┴────────┴────────╯
```

- The **box grid** on U I O / J K L / M , . is spatial: each key's position matches the corner or joint it draws.
- **Shift with any box key** gives the double-line version: `╔ ╦ ╗ ╠ ╬ ╣ ╚ ╩ ╝ ═ ║`.
- **Q, W, E** type “ ” €. **R, T** type ® ™. **Caps** types ’ and **G** types £.
- **X, C, V, B, N** type °, ©, ±, ÷, ×.
- **Windows** uses Alt codes; the firmware turns on Num Lock if needed. **Mac** mode uses the U.S. input source's Option shortcuts. × has no Mac shortcut, so it types nothing there.
- **Shift:** hold Left Shift and Z together with the left pinky (they are next to each other), or use Right Shift.
- **Rounded corners `╭ ╮ ╰ ╯`** on `[ ] ' Enter` are not in the Alt-code set. Instead, the keys send **Shift+F21 to Shift+F24**, and AutoHotkey v2 turns them into the corners:

  ```autohotkey
  +F21::SendText "╭"
  +F22::SendText "╮"
  +F23::SendText "╰"
  +F24::SendText "╯"
  ```

  Save the script as UTF-8. Because the characters live in AHK, you can change them without reflashing.

## Layer 6: NoMods: gaming / plain typing (Fn+Esc to enter and to exit)

```text
╭─────────╮ ╭─────────┬─────────┬─────────┬─────────╮ ╭─────────┬─────────┬─────────┬─────────╮ ╭─────────┬─────────┬─────────┬─────────╮  ╭─────────╮  ╭───────╮
│         │ │         │         │         │         │ │         │         │         │         │ │         │         │         │         │  │         │ ╭╯       ╰╮
│   Esc   │ │    F1   │    F2   │    F3   │    F4   │ │    F5   │    F6   │    F7   │    F8   │ │    F9   │   F10   │   F11   │   F12   │  │   Del   │M│         │
│  ● red  │ │         │         │         │         │ │         │         │         │         │ │         │         │         │         │  │         │ ╰╮ Vol ± ╭╯
├─────────┼─┴───────┬─┴───────┬─┴───────┬─┴───────┬─┴─┴─────┬───┴─────┬───┴─────┬───┴─────┬───┴─┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴──┴─────────┤  ╰───────╯
│    ~    │    !    │    @    │    #    │    $    │    %    │    ^    │    &    │    *    │    (    │    )    │    _    │    +    │                  │ ╭─────────╮
│    `    │    1    │    2    │    3    │    4    │    5    │    6    │    7    │    8    │    9    │    0    │    -    │    =    │       BKSP       │ │  PrtSc  │
│         │         │         │         │         │         │         │         │         │         │         │         │         │                  │ │         │
├─────────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬────┴────┬─────────────┤ ├─────────┤
│              │         │         │         │         │         │         │         │         │         │         │    {    │    }    │      |      │ │         │
│     Tab      │    Q    │    W    │    E    │    R    │    T    │    Y    │    U    │    I    │    O    │    P    │    [    │    ]    │      \      │ │   Ins   │
│              │         │         │         │         │         │         │         │         │         │         │         │         │             │ │         │
├──────────────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴──┬──────┴─────────────┤ ├─────────┤
│                 │         │         │         │         │         │         │         │         │         │    :    │    "    │                    │ │         │
│       Caps      │    A    │    S    │    D    │    F    │    G    │    H    │    J    │    K    │    L    │    ;    │    '    │       RETURN       │ │   F17   │
│                 │         │         │         │         │         │         │         │         │         │         │         │                    │ ╰─────────╯
├─────────────────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───┬─────┴───────────┬────────╯
│                     │         │         │         │         │         │         │         │    <    │    >    │    ?    │                 │  ╭────────╮
│       L_SHIFT       │    Z    │    X    │    C    │    V    │    B    │    N    │    M    │    ,    │    .    │    /    │     R_SHIFT     │  │        │
│                     │         │         │         │         │         │         │         │         │         │         │                 │  │   ↑    │
├───────────┬─────────┴─┬───────┴───┬─────┴─────────┴─────────┴─────────┴─────────┴─────────┴───────┬─┴───────┬─┴───────┬─┴───────┬─────────╯  │        │
│           │           │           │                                                               │         │         │         │   ╭────────┼────────┼────────╮
│   L_CTRL  │   L_GUI   │   L_ALT   │                             SPACE                             │  R_ALT  │    Fn   │  R_CTRL │   │        │        │        │
│           │           │           │                                                               │         │  MO(1)  │         │   │   ←    │   ↓    │   →    │
╰───────────┴───────────┴───────────┴───────────────────────────────────────────────────────────────┴─────────┴─────────┴─────────╯   │        │        │        │
                                                                                                                                      ╰────────┴────────┴────────╯
```

- Every key is a plain key: no home-row mods, no tap-hold, no layer keys. Fn is the only exception.
- `Esc*` glows red while this layer is on, so you can see that NoMods is active and where the exit is.

## Layer 7: spare

Left fully transparent. A candidate for app-specific keys later, such as media editing or a mouse-keys layer.

---

## Where each setting lives

| Item | Set in |
|---|---|
| Layer keys, home-row mods, bottom row, base map | `keymap.c` (factory default; still editable in Vial) |
| Alt/GUI 3-second hold, indicator lighting, Alt-code characters, double-line Shift | `keymap.c` (code only) |
| Bracket and clipboard tap-dances, `</` `=>` macros | `keymap.c` (code only). They show in Vial as raw hex keycodes (`0x7E..`); you can still move them. No `.vil` file is needed. |
| Timings: 200 ms term and quick-tap, Flow Tap 150 ms, Permissive Hold and Chordal Hold on | Written into Vial's QMK Settings **once**, on the first boot after the EEPROM reset. Change them freely in Vial afterwards. |

**First boot after flashing:** the new build resets Vial's stored keymap to this layout, which **erases any changes you made in Vial on the current firmware**.
