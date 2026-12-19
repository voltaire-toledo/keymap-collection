# VIA (last export) vs vial8

- **VIA source:** `keymaps/via/v1-max/keychron_v1_max_ansi_knob.layout.json` (2026-12-10, 4 layers)
- **vial8 source:** `vial8/keymap.c` (8 layers). The key-by-key tables below were written against v0.4; layer **numbers and names** are updated to v0.8 (Box is now **Other**, Gaming is now **NoMods**). For changes after v0.4 see `LAYOUT.md`.
- **Method:** compared position by position (row/col), with names normalised.
  - `MT(MOD_LCTL,KC_A)` is treated as `LCTL_T(KC_A)`, and `S(KC_1)` as `!`.
  - Keys that are the same in both are left out.

## Layer roles

| VIA | Role in VIA | vial8 v0.8 equivalent | How you reach it |
|---|---|---|---|
| L0 | Base | 0 Base | always |
| L1 | Fn + numpad + editing, all in one | split into 1 Fn, 2 Numpad, 3 Nav | VIA: hold Caps or **tap** Fn to toggle. vial8: hold Fn / hold Caps / hold Space |
| L2 | Symbols + F13–F24 | 4 Symbols (F13–F24 are on the Numpad F-row since v0.8) | hold G or H (both) |
| L3 | Nav + mouse | 3 Nav | hold Space (both) |
| none | n/a | 5 Other, 6 NoMods, 7 Spare | new |

**Biggest change:** in VIA, Fn was `TG(1)`, so tapping it toggled a layer. Every layer therefore needed `TO(0)` on Esc to get out. In vial8, Fn is momentary (hold only), so nothing gets stuck, and Fn+Esc is the NoMods toggle. The Numpad layer has `TO(0)` on Esc again (v0.8), because Fn+Caps can lock it on.

## Base layer (VIA L0 vs v0.3 0)

| Key | VIA | v0.4 | Note |
|---|---|---|---|
| Tab | tap Tab / hold Symbols | tap Tab / hold **Hyper** | Symbols is still on G/H |
| `\` | tap `\` / hold Symbols | plain `\` | hold removed |
| Caps | tap Esc / hold L1 (Fn+num) | tap Esc / hold **Numpad** | now numpad only |
| J | hold **Left** Shift | hold **Right** Shift | no practical difference |
| K / L / ; | `MOD_LALT\|MOD_RALT` etc. | `RALT_T` / `RGUI_T` / `RCTL_T` | VIA's combined mask already resolved to the right-hand mod, so these behave the same. K was already AltGr in VIA. |
| Z | plain Z | tap Z / hold **Other** | new |
| Right Alt | Right Alt | **MEH** (Ctrl+Shift+Alt) | |
| Fn | **TG(1)**, tap to toggle | **MO(Fn)**, hold | see above |
| Same in both | Esc, F-row, Del, Mute (knob press), PrtSc, Ins, F17, home-row CGAS on A/S/D/F, G/H to Symbols, Space to Nav, arrows | | |

## Fn / Numpad / editing (VIA L1 vs v0.3 3 Fn + 4 Numpad + 5 Nav)

| Key | VIA L1 | v0.4 | Note |
|---|---|---|---|
| Esc | `TO(0)` | Fn: **TG(NoMods)** | escape key no longer needed |
| F3 / F4 | Keychron Task View / File Explorer | Fn: Win+Tab / Win+E | same function |
| F7 | `LCA(F11)` | Fn: Prev track | **dropped:** Ctrl+Alt+F11 |
| F9 | `LCA(M)` | Fn: Next track | **dropped:** Ctrl+Alt+M |
| F8, F10–F12, brightness, RGB brightness | same | same | |
| Del | **Toggle Alt/GUI** (instant) | Fn: nothing. Swap is now Fn+Win+Alt held 3 s | Del now blinks to confirm |
| Knob press | Ctrl+0 (zoom reset) | Fn: RGB on/off | **dropped:** Ctrl+0 |
| 1–4 | Keychron BT1–3, 2.4G | Fn: BT1–3, 2.4G | same |
| Backspace | Del | Numpad: Bksp | |
| PrtSc column | RGB toggle | none | RGB toggle is on Fn+Tab and Fn+knob |
| Tab | RGB toggle | Fn: RGB toggle | same |
| Q / W | Alt+F4 / Ctrl+W | Nav: Alt+F4 / Ctrl+W | moved to Nav |
| E | Enter | Fn: Saturation+ | **dropped:** Enter |
| Y | Del | none | Del is on Nav U |
| Ins column | Pause | none | **dropped:** Pause |
| F (home row) | F17 | Numpad/Nav: Left Shift | F17 is still on base (right column) |
| ; | Backspace | Numpad: `,` | Bksp is on Numpad Backspace |
| ' | Keypad Enter | Numpad: `=` | KP Enter is on Numpad Enter |
| F17 column | Caps Lock | none | **dropped:** Caps Lock (Caps Word is on Symbols Space) |
| Z–V | Undo / Cut / Copy / Paste | Nav: same, plus **Redo** on B | |
| B | Battery level | Fn: Battery level (Nav: Redo) | same on Fn |
| N | `,` | Nav: PgUp | |
| / | Enter | Numpad: `.` | |
| Right Shift | `LSG(X)` (Win+Shift+X) | none | **dropped** |
| ↑ / ← ↓ → | PgUp / Home PgDn End | none | **dropped:** nav on the arrow cluster |
| MEH position | Keypad `.` | none | `.` is on Numpad `/` |
| Right Ctrl | **Toggle Ctrl/GUI** | none | **dropped** |
| Numpad block (U–P, J–L, M–.) | NumLock `/ * -`, 7 8 9 +, 4 5 6, 1 2 3, Space = 0 | Numpad: same | same, plus Numpad Enter on Enter and `=` |

## Symbols (VIA L2 vs v0.3 2)

| Key | VIA L2 | v0.4 | Note |
|---|---|---|---|
| Esc | `TO(0)` | transparent | |
| F1–F12 | **F13–F24** | transparent | **dropped:** F13–F24 |
| 1–4 | `! @ # $` | transparent | `! @ # $` are on the Q row |
| 5–= | **F17–F24** | transparent | **dropped** |
| Knob press | Ctrl+0 | transparent (Mute) | |
| Q row | `` ` ! @ # $ % ^ & * - = `` then `\|` | `` ` ! @ # $ % ^ & * `` **`-` `=`** `{ } \|` | O/P match VIA again (today's change). `[ ]` positions are now `{ }` |
| Caps | `~` | `~` | same |
| A–F | Ctrl Win Alt Shift | same | same |
| J | macro `()` + Left | tap `(`, Shift+tap `)`, double-tap `()` with cursor inside | |
| K | macro `{}` + Left | same pattern for `{ }` | |
| L | macro `[]` + Left | same pattern for `[ ]` | |
| ; | macro `''` + Left | `-` | **dropped:** auto-pair quotes |
| ' | macro `""` + Left | `=` | **dropped:** auto-pair quotes |
| Enter | Keypad `=` | transparent | |
| X | Alt 0169 © | transparent | © is on Other Q |
| C | Alt 0174 ® | Copy tap-dance | ® is on Other W |
| V | Alt 0176 ° | Paste tap-dance | ° is on Other E |
| M | transparent | `=>` | new |
| , | macro `<>` + Left | `<` / Shift `>` / double `<>` | moved from M in v0.3 |
| . | macro `</>` + Left | `</` / Shift `>` / double `</>` | |
| / | transparent | `\` | new |
| Space | F17 | **Caps Word** | |

## Nav (VIA L3 vs v0.3 5)

| Key | VIA L3 | v0.4 | Note |
|---|---|---|---|
| Esc | `TO(0)` | transparent | |
| F1–F10 | F13–F22 | transparent | **dropped** |
| F11 / F12 | `LAG(F11)` / `LAG(F12)` | transparent | **dropped** |
| Knob press | Mute | Mute (from base) | same |
| 3 | `#` | transparent | |
| 5 / E R T | Wheel down / wheel left, up, right | transparent | **dropped:** mouse wheel |
| 8 | Space | transparent | |
| 0 - = / P [ ] | Mouse btn1, ↑, btn2 / ←, ↓, → | transparent | **dropped:** mouse movement and buttons |
| Q / W | transparent | Alt+F4 / Ctrl+W | new |
| Y | Redo | transparent | Redo moved to B |
| U I O / H J K L ; | Del ↑ Bksp / Home ← ↓ → End, Space on G | same | same |
| Ins / F17 columns | `LCA(F10)` / `LCA(F11)` | transparent | **dropped** |
| Z X C V B | transparent | Undo Cut Copy Paste Redo | new (were on VIA L1) |
| N M , . | PgUp PgDn, prev tab, next tab | same | same |
| ↑ / ← ↓ → | PgUp / Home PgDn End | arrows | **dropped** |
| Ctrl Win Alt | Mouse accel 0/1/2 | transparent | **dropped** |
| Right Alt / Fn | `TG(1)` / `TG(2)` | transparent | |

## Knob

| Layer | VIA | v0.4 |
|---|---|---|
| Base | Volume | Volume |
| VIA L1 / v0.3 Fn | Zoom (Ctrl −/=) | RGB brightness |
| VIA L2 / v0.3 Symbols | Select ← → (Shift) | Zoom (Ctrl −/=) |
| VIA L3 / v0.3 Nav | Word ← → (Ctrl) | Select ← → (Shift) |
| v0.3 Numpad | n/a | Word ← → (Ctrl) |
| NoMods | n/a | Volume |

The knob actions moved: zoom used to be on L1, select on L2 and word-jump on L3.

## Features only in VIA (dropped)

1. **Mouse keys:** wheel, movement, buttons, acceleration (all on L3).
2. **F13–F24** on Symbols and Nav (F17 is still on base).
3. **Auto-paired quotes** `''` and `""` (macros 8 and 9).
4. **Instant toggles:** Alt/GUI on Fn+Del, now a 3 s hold instead. Ctrl/GUI on Fn+RCtl, gone.
5. **Hotkeys:**
   - Ctrl+Alt+F11 and Ctrl+Alt+M (Fn row)
   - Ctrl+Alt+F10 and Ctrl+Alt+F11 (Nav right column)
   - Alt+Win+F11 and Alt+Win+F12
   - Win+Shift+X
   - Ctrl+0 (zoom reset)
6. **Nav on the arrow cluster:** PgUp / Home / PgDn / End.
7. **Single keys:** Pause, Caps Lock (on a layer), Keypad `=`, and Enter on Fn+E.
8. **Hold-for-Symbols** on Tab and `\`.

## Features only in v0.4 (new)

1. **New layers:** NoMods (TG, Esc lit red), Other (35 Alt-code characters plus AutoHotkey rounded corners), Spare.
2. **Hold actions:** Hyper on Tab, MEH on Right Alt, Other on Z.
3. **Bracket tap-dances** with Shift for the closing bracket. Copy/Paste tap-dances (Ctrl+Shift+C/V, Win+V).
4. **Caps Word**, `=>`, and `\` on Symbols.
5. **Tap-hold tuning:** Chordal Hold, Flow Tap, Permissive Hold.
6. **Lighting:** layer indicator (on/off with the Mac/Win switch). Swap feedback: the new GUI key glows and Del blinks twice.
7. **Mac/Win switch** no longer doubles the layers.

If you want any of the dropped items back, the Spare layer (7) is empty. Mouse keys are already compiled in (`mousekey: true` in the board config), so they can be assigned in Vial with no firmware change.
