"""Build the browser payload with Python 3.10+ and Node 22+."""

import base64
import hashlib
import json
import re
import runpy
import subprocess
from pathlib import Path
from unicodedata import name as unicode_name

ROOT = Path(__file__).resolve().parents[1]
PLAY = ROOT / "docs/play"
Q = runpy.run_path(str(ROOT / "scripts/gen-v1max-site.py"))
Q["LAYERS"][:] = ["BASE", "FN", "NAV", "SYM", "OTHER", "NOMODS", "SPARE"]
Q["ALIASES"].update(CAPS_NM="LT(FN, KC_ESC)", SL_OTH="LT(OTHER, KC_SLSH)")
Q["META"]["BASE"] = ("Base", "Home-row mods; hold Fn or Caps for Function and Numpad, Space for Navigation, Z or slash for Other, or G/H for Symbols.", "#9aa4b2")
Q["META"]["FN"] = ("Function", "Hold Fn or Caps for keyboard controls and the numpad. Fn+Caps locks the layer; Caps unlocks it.", "#ffffff")
Q["BASIC"]["NUBS"] = "\\"
MOUSE_KEYS = "`P`, `[`, `]` and `-` keys"
MOUSE = {
    "MS_BTN1": ("Mouse 1", "Tap to invoke `MS_BTN1`, the left mouse button click. Hold to drag."),
    "MS_BTN2": ("Mouse 2", "Tap to invoke `MS_BTN2`, the right mouse button click."),
    "MS_UP": ("Mouse up", "Hold to move the mouse cursor up (`MS_UP`)."),
    "MS_DOWN": ("Mouse down", "Hold to move the mouse cursor down (`MS_DOWN`)."),
    "MS_LEFT": ("Mouse left", "Hold to move the mouse cursor left (`MS_LEFT`)."),
    "MS_RGHT": ("Mouse right", "Hold to move the mouse cursor right (`MS_RGHT`)."),
    "MS_WHLU": ("Wheel up", "Tap or hold to scroll up (`MS_WHLU`)."),
    "MS_WHLD": ("Wheel down", "Tap or hold to scroll down (`MS_WHLD`)."),
    "MS_WHLL": ("Wheel left", "Tap or hold to scroll left (`MS_WHLL`)."),
    "MS_WHLR": ("Wheel right", "Tap or hold to scroll right (`MS_WHLR`)."),
    **{f"MS_ACL{i}": (f"Mouse speed {i + 1}", f"Mouse cursor velocity (`MS_ACL{i}`, speed {i + 1}) for the mouse controls assigned to the {MOUSE_KEYS}.") for i in range(3)},
}
MOUSE_GLYPHS = {"MS_BTN1": "mouse-1", "MS_BTN2": "mouse-2", "MS_UP": "mouse-up", "MS_DOWN": "mouse-down",
                "MS_LEFT": "mouse-left", "MS_RGHT": "mouse-right", "MS_WHLU": "scroll-up",
                "MS_WHLD": "scroll-down", "MS_WHLL": "scroll-left", "MS_WHLR": "scroll-right"}
MODS_KC = {"KC_LCTL": "Left Control", "KC_RCTL": "Right Control", "KC_LSFT": "Left Shift", "KC_RSFT": "Right Shift",
           "KC_LALT": "Left Alt", "KC_RALT": "Right Alt/AltGr", "KC_LGUI": "Left GUI (Windows/Command)",
           "KC_RGUI": "Right GUI (Windows/Command)"}
MOD_PREFIX = {"LCTL": "KC_LCTL", "RCTL": "KC_RCTL", "LSFT": "KC_LSFT", "RSFT": "KC_RSFT",
              "LALT": "KC_LALT", "RALT": "KC_RALT", "LGUI": "KC_LGUI", "RGUI": "KC_RGUI"}
SYMBOL_DANCES = {
    "S_A": ("<", "Tap to type `<`. Hold Shift and tap to type `>`. Hold for Control.", "<>"),
    "S_S": ("[", "Tap to type `[`. Hold Shift and tap to type `]`. Hold for GUI.", "[]"),
    "S_D": ("{", "Tap to type `{`. Hold Shift and tap to type `}`. Hold for Alt.", "{}"),
    "S_F": ("(", "Tap to type `(`. Hold Shift and tap to type `)`. Hold for Shift.", "()"),
    "TDC_PAREN": (")", "Tap to type `)`.", "()"),
    "TDC_BRACE": ("}", "Tap to type `}`.", "{}"),
    "TDC_BRACK": ("]", "Tap to type `]`.", "[]"),
    "TDC_ANGLE": (">", "Tap to type `>`.", "<>"),
    "S_J": ("(", "Tap to type `(`. Hold Shift and tap to type `)`. Hold for Shift.", "()"),
    "S_K": ("{", "Tap to type `{`. Hold Shift and tap to type `}`. Hold for Alt.", "{}"),
    "S_L": ("[", "Tap to type `[`. Hold Shift and tap to type `]`. Hold for GUI.", "[]"),
    "S_SCLN": ("<", "Tap to type `<`. Hold Shift and tap to type `>`. Hold for Control.", "<>"),
    "TD_TAG": ("</", "Tap to type `</`. Hold Shift and tap to type `>`.", "</>"),
}


QUOTE_DANCE = dict(
    t="'", sh='"',
    n="Tap to type `'`. Hold Shift and tap to type `\"`. A single tap types after a 200 ms pause or when you press the next key.",
    doubleTap="Double-tap to type `''` then `←` so the cursor is ready for you to type between the two quotes. "
              "Hold Shift and double-tap to do the same with `\"\"`. Base layer only.",
)


def symbol_dance_details(code):
    tap, note, pair = SYMBOL_DANCES[code]
    keys_to_type = "".join(f"`{char}`" for char in pair)
    cell = dict(t=tap, n=note,
                doubleTap=f"Double-tap to type {keys_to_type} then `←` so the cursor is ready "
                          "for you to type what should be in between those encapsulating characters.")
    if code == "TD_TAG":
        cell["sh"] = ">"
    return cell


OTHER_CHARACTER_USES = {
    glyph: use
    for glyphs, use in (
        ("–", "Show a range in prose, such as v0.12–v0.14 or 9:00–17:00."),
        ("—", "Set off an aside or a change in thought, as in “The build passed — hardware testing is next.”"),
        ("…", "Show omitted words in a quotation or a trailing thought."),
        ("•", "Start an item in a plain-text list."),
        ("¶", "Mark or refer to a paragraph in editorial notes."),
        ("§", "Cite a numbered section, such as § 4.2 of a policy, contract, or specification."),
        ("░", "Represent a low fill level in a text progress bar or chart."),
        ("▒", "Represent a medium fill level in a text progress bar or chart."),
        ("▓", "Represent a high fill level in a text progress bar or chart."),
        ("█", "Draw a full cell in a text bar chart or pixel diagram."),
        ("▄", "Fill the bottom half of a cell in a text diagram."),
        ("▀", "Fill the top half of a cell in a text diagram."),
        ("▌", "Fill the left half of a cell in a text diagram."),
        ("▐", "Fill the right half of a cell in a text diagram."),
        ("©", "Mark copyright in a footer or attribution line, for example © 2026 Voltol."),
        ("®", "Identify a registered trademark when the mark’s owner uses that notation."),
        ("°", "Write temperatures or angles, such as 21 °C or 90°."),
        ("±", "Express a tolerance or either sign, such as 5 V ± 0.2 V."),
        ("×", "Write multiplication or dimensions, such as 3 × 4 or 1920 × 1080."),
        ("÷", "Write division in prose or a worksheet, such as 12 ÷ 3."),
        ("“", "Open a quotation in prose."),
        ("”", "Close a quotation in prose."),
        ("’", "Write a typographic apostrophe, as in it’s."),
        ("€", "Write a price in euros, such as €20."),
        ("£", "Write a price in pounds sterling, such as £20."),
        ("™", "Mark an unregistered trademark."),
        ("≤", "Express an inclusive upper bound, such as retries ≤ 3."),
        ("≥", "Express an inclusive lower bound, such as Python ≥ 3.10."),
        ("≠", "Say two values differ, such as expected ≠ actual."),
        ("⊞", "Represent the Windows key in keyboard shortcuts, such as ⊞ + E."),
        ("⌘", "Represent the macOS Command key in keyboard shortcuts, such as ⌘ + C."),
        ("✦", "Highlight something new."),
        ("←", "Point left or show a previous step or backward flow in a text diagram."),
        ("↓", "Point down or show flow to the next row in a text diagram."),
        ("↑", "Point up or show upward flow in a text diagram."),
        ("→", "Point right or show the next step or a transformation in a text diagram."),
        ("┌╔╭", "Start the top-left corner of a box in a plain-text diagram."),
        ("┐╗╮", "Finish the top-right corner of a box in a plain-text diagram."),
        ("└╚╰", "Start the bottom-left corner of a box in a plain-text diagram."),
        ("┘╝╯", "Finish the bottom-right corner of a box in a plain-text diagram."),
        ("─═", "Draw a horizontal border or connector in a plain-text diagram."),
        ("│║", "Draw a vertical border or connector in a plain-text diagram."),
        ("┬╦", "Branch downward from a horizontal border."),
        ("┴╩", "Join an upward branch to a horizontal border."),
        ("├╠", "Branch right from a vertical border."),
        ("┤╣", "Branch left from a vertical border."),
        ("┼╬", "Join horizontal and vertical lines at a four-way intersection."),
    )
    for glyph in glyphs
}
Q["FIXED"].update({
    "C(S(KC_TAB))": ("Prev Tab", "Ctrl+Shift+Tab"), "C(KC_TAB)": ("Next Tab", "Ctrl+Tab"),
    "M_VER": ("F/W Info", "Types keyboard identity, firmware and QMK versions, Vial settings, connection, battery when wireless, and uptime into the focused text field. The serial number is included."),
    "FN_LOCK": ("Fn lock", "Press Fn + Caps to lock this layer on; press Caps again to unlock it."),
    "BOOT_H": ("F/W Flash", "Hold Fn + minus for 3 seconds to enter the bootloader for flashing firmware."),
    "ESC_CAP": ("Esc", "Tap Escape; hold for 600 ms to toggle Caps Lock."),
    **{key: (label, note) for key, (label, note) in MOUSE.items()},
})
GUIDE = json.loads((ROOT / "scripts/keymap-guide.json").read_text(encoding="utf8"))
MAC_OTHER = ("Hold Z or slash for symbols and F13–F24. In Mac mode the box-drawing, block and arrow keys "
             "and × type nothing; the other characters need the U.S. input source.")
ZMK = ROOT / "firmware/zmk/b1_pro/B1PRO/releases/v0.24/v0.24-sync-layers.keymap"


# Download versions are pinned separately from the map under development.
DOWNLOADS = {
    "v1max": (
        "v0.7", ROOT / "firmware/qmk/v1_max_ansi_encoder/vial8/keychron_v1_max_ansi_encoder_vial8.bin",
        "186fae2727b5b3c1a24f43e5514711ebbf29c005bd22c8654a8e6bbcec56ab02",
    ),
    "b1pro": (
        "v0.24", ZMK.with_suffix(".uf2"),
        "9641b7660f258ac49cd420ffa64490ee35462bad0406427dbde42b2baefe476a",
    ),
}


def firmware_download(board_id):
    version, source, digest = DOWNLOADS[board_id]
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected firmware checksum for {source}")
    name = f"{source.stem}-{version}.bin" if board_id == "v1max" else source.name
    dest = PLAY / "downloads" / name
    dest.parent.mkdir(exist_ok=True)
    dest.write_bytes(data)
    return dict(version=version, filename=name, url=f"downloads/{name}", sha256=digest)


def references():
    # Reuse physical coordinates and annotated legends from the original reference.
    js = """
    import {GRID_B1PRO,} from './docs/js/config/grid_b1pro.js';
    import {GRID_V1MAX} from './docs/js/config/grid_v1max.js';
    import {B1PRO_MAC_LAYERS as macOS} from './docs/js/layers/b1pro_mac_layers.js';
    import {B1PRO_WIN_LAYERS as Windows} from './docs/js/layers/b1pro_win_layers.js';
    import {V1MAX} from './docs/v1max/data.js';
    import {KEYBOARD_CATALOG as catalog} from './docs/js/config/catalog.js';
    console.log(JSON.stringify({macOS,Windows,catalog,b1pro:GRID_B1PRO,v1max:GRID_V1MAX,geometry:V1MAX.geometry}));
    """
    return json.loads(
        subprocess.check_output(["node", "--input-type=module", "-e", js], cwd=ROOT)
    )


def positions(grid):
    for r, row in enumerate(grid):
        for c, rect in enumerate(row):
            for bounds in rect if isinstance(rect[0], list) else [rect]:
                yield dict(
                    bounds=bounds,
                    caps=r == 3 and c == 0,
                    knob=r == 0 and c == 14,
                    esc=r == c == 0,
                    enter=r == 3 and c == 12,
                    space=r == 5 and c == 3,
                    mod=(c - 1) // 4 % 2 == 1
                    if not r
                    else c in (0, len(row) - 1) or r == 5,
                )


B1_VERSION = "v" + (ZMK.parents[3] / "VERSION").read_text(encoding="utf8").strip()
CANDIDATE = ZMK.parents[2] / "QC-IN_PROGRESS" / f"{B1_VERSION}-candidate.keymap"


def zmk_bindings(path, prefix):
    text = re.sub(r"//[^\n]*|/\*.*?\*/", "", path.read_text(encoding="utf8"), flags=re.S)
    blocks = re.findall(
        r"layer_" + prefix + r"_(\w+)\s*\{\s*bindings\s*=\s*<(.*?)>;", text, re.S
    )
    return {name: ["&" + " ".join(b.split()) for b in block.split("&")[1:]]
            for name, block in blocks}


B1_NAMES = dict(base="Base", fn="Function", nav="Navigation", sym="Symbols",
                other="Other", nomods="NoMods", spare="Spare")
B1_LEGACY_IDS = {"fn": "func", "nav": "nav1", "sym": "sym1"}


def shared_bindings(mac):
    text = CANDIDATE.read_text(encoding="utf8")
    blocks = re.findall(r'layer_(\w+)\s*\{\s*label\s*=\s*"[^"]+";\s*bindings\s*=\s*<(.*?)>;', text, re.S)
    def split(block):
        return ["&" + " ".join(b.split()) for b in block.split("&")[1:]]
    layers = {name: split(block) for name, block in blocks}
    for i, (name, bindings) in enumerate(layers.items()):
        if len(bindings) != 82 or i >= len(B1_NAMES) or name != list(B1_NAMES)[i]:
            raise ValueError(f"Check B1 layer {name} priority and size")
    if layers.keys() != B1_NAMES.keys():
        raise ValueError("Unexpected B1 layer set")
    if mac:
        overlay = text.split("mac_overrides:")[1]
        positions = re.findall(r"LYR_(\w+)\s+(\d+)", overlay)
        for (name, i), src in zip(positions, split(overlay.split("bindings = <")[1].split(">;")[0]), strict=True):
            layers[name.lower()][int(i)] = src
    return layers


def zmk_layers(ref, platform, alt_codes):
    mac = platform == "macOS"
    prefix = "m" if mac else "w"
    original = zmk_bindings(ZMK, prefix)
    legends = {
        **{"&kp F"+str(i): dict(t=f"F{i}") for i in range(1, 25)},
        **{"&kp "+code: dict(t=t) for code, t in zip(
            "DEL KP_NUM MINUS EQUAL PIPE COLON DQT SPACE QMARK LEFT UP DOWN RIGHT".split(),
            ["Del", "Num Lock", "-", "=", "|", ":", '"', "Space", "?", "\u2190", "\u2191", "\u2193", "\u2192"], strict=True)},
        **{f"&ht_bt_{i} 0 0": dict(t=f"BT {i+1}", n="Tap to reconnect. Hold for 4 seconds to pair.") for i in range(3)},
        "&out OUT_BAT": dict(t="Battery", glyph="battery", n="Hold to show the battery level."),
        "&uc LG(LC(LS(B)))": dict(t="Display", n="Send Win + Ctrl + Shift + B to restart the graphics driver."),
        "&quote_key": dict(QUOTE_DANCE),
        "&kp SQT": dict(t="'", sh='"'),
        "&sym_comma": dict(t="<", sh=">", n="Tap to type `<`. Hold Shift and tap to type `>`."),
        **{src: symbol_dance_details(code) for src, code in {
            "&sym_hold_angle_brackets LCTRL 0": "S_A",
            "&sym_hold_brackets LGUI 0": "S_S",
            "&sym_hold_braces LALT 0": "S_D",
            "&sym_hold_parens LSHFT 0": "S_F",
            "&sym_rhold_parens RSHFT 0": "S_J",
            "&sym_rhold_braces RALT 0": "S_K",
            "&sym_rhold_brackets RGUI 0": "S_L",
            "&sym_rhold_angle_brackets RCTRL 0": "S_SCLN",
            "&sym_period": "TD_TAG",
        }.items()},
    }
    legends.update({
        "&lt LYR_FN ESC": dict(t="Esc", h="→ Function", n="Tap for Escape. Hold for Function and Numpad."),
        "&lt LYR_NAV BSLH": dict(t="\\", h="→ Navigation", n="Tap for backslash. Hold for Navigation."),
        "&lt LYR_NAV SPACE": dict(t="Space", h="→ Navigation", n="Tap for space. Hold for Navigation."),
        "&lt LYR_OTHER Z": dict(t="Z", h="→ Other", n="Tap for Z. Hold for Other."),
        "&lt LYR_OTHER FSLH": dict(t="/", h="→ Other", n="Tap for slash. Hold for Other."),
        "&lt LYR_SYM G": dict(t="G", h="→ Symbols"),
        "&lt LYR_SYM H": dict(t="H", h="→ Symbols"),
        "&kp INS": dict(t="Ins", n="Send Insert."),
        "&uc LG(LS(X))": dict(t="Cmd+Shift+X" if mac else "Win+Shift+X"),
        "&uc LG(LS(Z))": dict(t="Redo", n="Send Command + Shift + Z."),
        "&uc LC(Y)": dict(t="Redo", n="Send Ctrl + Y."),
        "&vt_info": dict(t="F/W Info", n="Type the keyboard, firmware, connection, battery and uptime details."),
        "&ver_mac": dict(t="F/W Info", n="Type the firmware version and the rear switch position."),
        "&ver_win": dict(t="F/W Info", n="Type the firmware version and the rear switch position."),
        "&caps_word": dict(t="Caps Word", n="Capitalize a single word. Space, Enter, or punctuation such as a comma ends it."),
        "&long_press_fn_win 0 0": dict(t="Win Lock", n="Hold for 3 seconds to toggle Windows key lock."),
        "&to LYR_BASE": dict(t="Base", n="Return to Base."),
        **{"&kp "+k: dict(t=v) for k,v in {
            "ESC":"Esc", "TAB":"Tab", "BSLH":"\\", "FSLH":"/", "LBRC":"{", "RBRC":"}", "CLCK":"Caps Lock", "SEMI":";",
            "KP_DIVIDE":"/", "KP_MULTIPLY":"*", "KP_MINUS":"-", "KP_PLUS":"+",
            "KP_ENTER":"Enter", "KP_DOT":".", "COMMA":",", "LCTRL":"Ctrl",
            "LGUI":"Cmd" if mac else "Win", "LALT":"Option" if mac else "Alt",
            "LSHFT":"Shift"}.items()},
        **{f"&kp KP_N{i}": dict(t=str(i)) for i in range(10)},
        **{"&kp "+c: dict(t=c) for c in "ASDFGHJKLZ"},
        **{"&mcro_"+k: dict(t=v, n="Insert "+v+" with the cursor before the closing character.")
           for k,v in zip(["parens","braces","brackets","angle_brackets","angle_brackets_slash"],
                          ["()","{}","[]","<>","</>"], strict=True)},
    })
    for code, (single, shifted) in alt_codes.items():
        glyph, *variants = Q["ALT"][code]
        legends[f"&ac_{single}"] = dict(
            t=glyph, characters=[other_character(glyph, single)]
        )
        if shifted:
            variant, = variants
            legends["&bx_" + code.removeprefix("AC_BX_").lower()] = dict(
                t=glyph, variant=variant,
                characters=[other_character(glyph, single), other_character(variant, shifted)],
            )
    for key, glyph in {
        "MINUS": "–", "LS(MINUS)": "—", "SEMI": "…", "N8": "•", "N7": "¶", "N6": "§",
        "G": "©", "R": "®", "LS(N8)": "°", "LS(EQUAL)": "±", "FSLH": "÷",
        "LBKT": "“", "LS(LBKT)": "”", "LS(RBKT)": "’", "LS(N2)": "€", "N2": "™", "N3": "£",
    }.items():
        legends[f"&uc LA({key})"] = dict(
            t=glyph, n="Types this character with the U.S. macOS input source.",
            characters=[other_character(glyph, "")],
        )
    for i, glyph in enumerate("╭╮╰╯", 21):
        legends[f"&kp LS(F{i})"] = dict(
            t=f"⇧F{i}" if mac else glyph,
            n=f"Sends Shift+F{i}." if mac else f"Sends Shift+F{i} for the Windows AutoHotkey rounded-corner mapping.",
            characters=[] if mac else [other_character(glyph, "")],
        )
    shared = shared_bindings(mac)
    for name, title in B1_NAMES.items():
        bindings = shared[name]
        legacy_id = B1_LEGACY_IDS.get(name, name)
        layer = ref[platform].get(prefix + "_" + legacy_id, {"rows": [[{}]*77]})
        labels = [
            k or {}
            for row in layer["rows"]
            for cell in row
            for k in (cell if isinstance(cell, list) else [cell])
        ]
        keys = []
        for i, (src, cell) in enumerate(zip(bindings[:77], labels, strict=True)):
            if src in ("&trans", "&none"):
                cell = {"trans": True} if src == "&trans" else {}
            elif src == "&td_fn 0":
                cell = dict(t="Fn", h="\u2192 Function", n="Hold for Function. Tap once to toggle Function, twice for Symbols or three times for Navigation.")
            elif src == "&fn_esc_change 0 LYR_NOMODS":
                cell = dict(t="NoMods", n="Tap to toggle plain typing. Hold for 3 seconds to swap media and function keys.")
            elif match := re.fullmatch(r"&unicode_(?:mac|win)_([0-9a-f]{4})", src):
                glyph, _, note = Q["describe"](f"UC(0x{match[1]})")
                cell = dict(t=glyph, n=note + unicode_host_note(mac),
                            characters=[other_character(glyph, "")])
            elif (legacy_id not in original or src.startswith("&td_sym_") or
                  src != re.sub("LYR_[MW]_", "LYR_", original[legacy_id][i]).replace("_mac 0", " 0")):
                cell = legends[src]
            # The classic inspector's powers describe older behavior definitions.
            cell = dict(cell)
            cell.pop("powers", None)
            if name == "sym" and src == "&none" and shared["base"][i] in ("&lt LYR_SYM G", "&lt LYR_SYM H"):
                cell["heldKey"] = shared["base"][i][-1]
            if src == "&esc_caps CLCK ESC":
                cell["n"] = "Tap for Escape. Hold for 600 ms for Caps Lock. To enter the bootloader, hold Fn + minus for 3 seconds."
            if cell.get("icon") and re.fullmatch(r"F\d+", cell.get("sh") or ""):
                cell = dict(cell)
                cell["functionLegend"] = cell.pop("sh")
                if src == "&kp " + cell["functionLegend"]:
                    cell.update(t=cell["functionLegend"], n="Hold Fn for " + ("F17" if i == 5 else cell["t"]))
            if not mac and i in range(1, 13) and name in ("base", "fn"):
                # Windows has F-keys on Base and media on Function; the old
                # combined icon/legend implies both actions on the same key.
                cell.pop("icon", None)
                cell.pop("functionLegend", None)
            if m := re.fullmatch(r"&kp ([LR])(CTRL|SHFT|ALT|GUI)", src):
                names = {"CTRL": "Control", "SHFT": "Shift", "ALT": "Alt", "GUI": "GUI (Windows/Command)"}
                side = "Left" if m[1] == "L" else "Right"
                cell["n"] = f"Hold to use the {side} {names[m[2]]} (`{m[1]}{m[2]}`) modifier."
            keys.append(dict(cell, src=src))
        desc = GUIDE["b1LayerDescriptions"][name]
        if name == "other":
            if mac:
                desc = MAC_OTHER
                for cell in keys:
                    if cell["src"] == "&none":
                        cell["n"] = "Types nothing in Mac mode."
            else:
                desc += " Windows Num Lock must be on (Fn + 7) for the Alt-code characters."
                for cell in keys:
                    if cell["src"].startswith(("&ac_", "&bx_")):
                        cell["n"] = f"Tap to type `{cell['t']}` with a Windows Alt code. Num Lock must be on (Fn + 7)."
        yield dict(id=name, name=title, keys=keys, auxiliary=bindings[77:],
                   desc=desc, indicator=GUIDE["b1LayerIndicators"].get(name))


def lighting(text):
    colors = {
        name: "#%02x%02x%02x" % tuple(map(int, rgb.split(",")))
        for name, rgb in re.findall(
            r"\[(\w+)\]\s*=\s*\{([0-9]+, *[0-9]+, *[0-9]+)\}", text
        )
    }
    overrides = {
        (name, int(r), int(c)): colors[color]
        for name, r, c, color in re.findall(r"\{(\w+), (\d+), (\d+), (C_\w+)\}", text)
    }
    return colors, overrides


mac_chars = set(re.findall(r"MC\((AC_\w+)\) =", Q["KEYMAP"].read_text(encoding="utf8")))


def unicode_host_note(mac):
    return (
        " Select the Unicode Hex Input source in macOS."
        if mac else " Use WinCompose with Right Alt as the Compose key."
    )


def platform_notes(layers, mac):
    # Mirror plat_kc and the physical Alt/GUI swap in vial8/keymap.c. The swap matches plain
    # GUI/Alt keycodes only, so home-row mod-taps (LGUI_T and so on) keep GUI and Alt on Mac.
    swapped = {"KC_LGUI": "Option", "KC_LALT": "Cmd", "KC_RGUI": "Option", "KC_RALT": "Cmd"}
    mod_taps = {"HM_S": "Cmd", "HM_L": "Cmd", "HM_D": "Option", "HM_K": "Option",
                "S_S": "Cmd", "S_L": "Cmd", "S_D": "Option", "S_K": "Option"}
    names = {"Cmd": "Command", "Option": "Option"}
    shortcuts = {
        "A(KC_F4)": "Cmd+Q",
        "C(KC_W)": "Cmd+W",
        "C(KC_Y)": "Cmd+Shift+Z",
        "G(KC_TAB)": "Cmd+Tab",
        "G(KC_E)": "Cmd+E",
        **{"C(KC_" + k + ")": "Cmd+" + k for k in "ZXCV"},
    }
    for layer in layers:
        if mac and layer["id"] == "BASE":
            layer["desc"] = (
                "Hold S or L for Command, D or K for Option. Caps opens Function and the numpad."
            )
        if mac and layer["id"] == "OTHER":
            layer["desc"] = MAC_OTHER
        if mac and layer["id"] in ("FN", "NAV"):
            layer["desc"] = layer["desc"].rstrip() + " The plain S and D modifiers here are Option and Command, the reverse of the Base home row."
        if mac and layer["id"] == "SYM":
            for d, label in zip(("ccw", "cw"), ("Cmd+−", "Cmd+=")):
                layer["encoder"][d]["label"] = label
        for key in layer["keys"]:
            src = key["src"]
            if src.startswith("UC("):
                key["n"] += unicode_host_note(mac)
            if src == "TG(NOMODS)":
                key["n"] = (key.get("n", "") + " Hold for 3 seconds to swap media and function keys, for both switch positions. Esc stays green while media keys come first.").strip()
            if src == "M_ANGLE":
                key["sh"] = ">"
            if layer["id"].upper() == "FN" and src in ("KC_P4", "KC_Z"):
                key["n"] = (key.get("n", "") + " Warning: holding Fn+J+Z for 3 seconds is a factory reset, not bootloader mode. It erases Vial key changes and macros and resets lighting and pairing. To flash firmware, hold Esc while plugging in.").strip()
            if mac and src.startswith("AC_"):
                if src not in mac_chars:
                    for field in ("sh", "h", "glyph", "icon", "variant", "variantNote", "characters", "capLegend"):
                        key.pop(field, None)
                    key.update(t="", n="Types nothing in Mac mode.")
                else:
                    key["n"] = f"Tap to type `{key['t']}`. Uses an Option shortcut, so select the U.S. input source."
            if mac and src.startswith("S(KC_F2"):
                number = src[len("S(KC_"):-1]
                key.pop("characters", None)
                key.update(t="⇧" + number, n=f"Sends Shift+{number}. The rounded corner is a Windows AutoHotkey mapping.")
            if mac and src in swapped:
                key["t"] = swapped[src]
                key["n"] = f"Hold for {names[swapped[src]]}. Mac mode swaps Alt and GUI on this key."
            if mac and src in mod_taps:
                mod = names[mod_taps[src]]
                if src.startswith("HM_"):
                    key["h"] = mod_taps[src]
                    key["n"] = f"Tap to type `{key['t']}`. Hold for {mod}. Mac mode leaves home-row mods unswapped."
                else:
                    key["n"] = re.sub(r"Hold for (GUI|Alt)\.", f"Hold for {mod}.", key["n"])
            if mac:
                if src in shortcuts:
                    key.update(t=shortcuts[src], n=f"Sends {shortcuts[src]}.")
                if "variant" in key:
                    key["variantNote"] = layer["desc"]
            if key.get("h") == "Hyper":
                key["n"] = (
                    "Tap to invoke the `KC_TAB` keycode. Hold for Hyper (`HYPR_T(KC_TAB)`): Ctrl + Shift + "
                    + ("Option + Command" if mac else "Alt + Windows")
                    + "."
                )


def kc_describe(src, cell, layer_names):
    """Describe a binding by its QMK keycode, as in the QMK keycode reference."""
    src = Q["ALIASES"].get(src, src)
    if src in MODS_KC:
        cell["n"] = f"Hold to use the {MODS_KC[src]} (`{src}`) modifier."
        return
    if src in ("KC_PAUS", "KC_SCRL"):
        cell["n"] = f"Tap to send {cell['t']} (`{src}`)."
        return
    if re.fullmatch(r"KC_\w+", src) and not cell.get("n"):
        cell["n"] = f"Tap to invoke the `{src}` keycode."
        return
    if m := re.fullmatch(r"(\w+)_T\((KC_\w+)\)", src):
        if m[1] in MOD_PREFIX:
            mod = MOD_PREFIX[m[1]]
            cell["n"] = f"Tap to invoke the `{m[2]}` keycode. Hold for the {MODS_KC[mod]} (`{mod}`) modifier."
        return
    if m := re.fullmatch(r"LT\((\w+), *(KC_\w+)\)", src):
        cell["n"] = f"Tap to invoke the `{m[2]}` keycode. Hold to activate the {layer_names[m[1]]} layer."
        return
    if re.fullmatch(r"[CSAG]\(.*\)", src) and cell.get("n") and src not in cell["n"]:
        cell["n"] = f"{cell['n'].rstrip('.')} (`{src}`)."


def qmk_alt_codes(text):
    keycodes = text.split("AC_FIRST = QK_USER,", 1)[1].split("AC_LAST =", 1)[0]
    names = re.findall(r"\b(AC_\w+)(?:\s*=\s*AC_FIRST)?\s*,", keycodes)
    table = text.split("static const char *const altcodes[][2] = {", 1)[1].split("};", 1)[0]
    codes = re.findall(r'\{"(\d+)",\s*(?:"(\d+)"|0)\}', table)
    return dict(zip(names, codes, strict=True))


def other_character(glyph, alt_code):
    point = ord(glyph)
    codes = [f"Unicode U+{point:04X}"]
    codes.append(f"ASCII 0x{point:02X}" if glyph.isascii() else "No ASCII value")
    try:
        ansi = glyph.encode("cp1252")[0]
    except UnicodeEncodeError:
        codes.append("No Windows-1252 value")
    else:
        codes.append(f"ANSI (Windows-1252) 0x{ansi:02X} ({ansi})")
    if alt_code:
        codes.append(f"Windows Alt+numpad {alt_code}")
    return dict(glyph=glyph, name=unicode_name(glyph).title(), use=OTHER_CHARACTER_USES[glyph], codes=codes)


def qmk_layers(ref, text):
    layers, enc = Q["parse_layers"](text), Q["parse_encoders"](text)
    colors, overrides = lighting(text)
    off_table = text.split("key_off[][3] = {", 1)[1].split("};", 1)[0]
    dark_keys = {(n, int(r), int(c)) for n, r, c in re.findall(r"\{(\w+), (\d+), (\d+)\}", off_table)}
    alt_codes = qmk_alt_codes(text)
    geo = ref["geometry"]
    order = sorted(range(len(geo)), key=lambda i: (geo[i]["m"][0], geo[i]["x"]))
    for name in Q["LAYERS"]:
        label, desc, _ = Q["META"][name]
        label = GUIDE["vial8"]["names"].get(name, label)
        desc = desc.replace("Box", "Other")
        if name == "FN":
            desc = "Hold Fn or Caps for the combined Function and Numpad layer. Fn+Caps locks it; Caps unlocks it. Turn the knob for RGB brightness and press it to toggle lighting."
        if name == "NOMODS":
            desc = ("Fn + Esc toggles plain typing: no home-row mods, and Space, G, H, Z, slash and Caps stop opening layers. "
                    "Fn still opens Function. Tab is plain Tab, Caps is Caps Lock and Esc is only Esc. Only Esc lights red.")
        if name == "SPARE":
            desc = "Empty. No key opens it until you assign one in Vial."
        if name == "OTHER":
            desc = "Hold Z or slash for box-drawing characters and symbols. Shift selects double lines."
        preview = GUIDE["previewLights"].get(name)
        if preview:
            light_by_code = {code: color for color, codes in preview.items() for code in codes}
        keys = []
        layer_names = {n: GUIDE["vial8"]["names"].get(n, Q["META"][n][0]) for n in Q["LAYERS"]}
        if len(layers[name]) != len(order):
            raise ValueError(name)
        for i in order:
            src = layers[name][i]
            t, h, n = Q["describe"](src)
            cell = (
                dict(src=src, trans=True)
                if src == "_______"
                else dict(src=src, t=t, h=h, n=n)
            )
            if src == "G(S(KC_X))":
                cell["n"] = "Send Win + Shift + X on Windows or Command + Shift + X on Mac."
            if src == "KC_NUM":
                cell.update(t="Num Lock", n="Toggle Num Lock. This key lights yellow when Num Lock is on and red when it is off.")
            elif src == "TG(NUM)":
                cell.update(
                    t="Num Layer",
                    glyph="padlock",
                    n="Tap to lock or unlock the numpad layer.",
                )
            elif src == "FN_LOCK":
                cell.update(glyph="padlock")
            elif src == "KC_NO":
                cell.update(n="Does nothing while Fn is held.")
            elif src.startswith("BT_HST"):
                cell.update(n="Tap to connect to this Bluetooth host; hold to pair. Set the rear switch to BT.")
            elif src == "BAT_LVL":
                cell.update(glyph="battery", n="Show remaining battery charge.")
            elif src == "P2P4G":
                cell["n"] = (
                    "Set the physical switch to 2.4 GHz, then hold Fn + 4 for over 2 seconds to pair the dongle."
                )
            elif src == "TG(NOMODS)":
                cell.update(
                    t="NoMods", n="Toggle plain typing without home-row modifiers."
                )
            elif src == "Z_OTH":
                cell.update(h="▸Other")
            elif src == "CAPS_NM":
                cell.update(n="Tap for Escape. Hold for Function and Numpad. Press Fn + Caps to lock the layer; press Caps again to unlock it.")
            elif src == "KC_F17" and name in ("BASE", "NOMODS"):
                cell.update(glyph="mic", n="Alias for F17 [`KC_F17`], a rarely used key that is safe to assign as the shortcut for many dictation apps.")
            elif src in MOUSE_GLYPHS:
                cell.update(glyph=MOUSE_GLYPHS[src])
            elif src in ("AC_COPYR", "AC_REG", "AC_DEG", "AC_PLMN", "AC_TIMES", "AC_DIV",
                         "AC_LDQ", "AC_RDQ", "AC_EURO", "AC_TM", "AC_RSQ", "AC_GBP"):
                cell["n"] = (f"Tap to type `{t}`. Windows uses an Alt code; macOS uses the U.S. input source."
                             if t != "×" else "Tap to type `×`. Windows only.")
            if src.startswith("AC_BX_"):
                cell.update(
                    variant=Q["ALT"][src][1],
                    variantNote="Box-drawing character; Num Lock turns on if needed.",
                )
                if src == "AC_BX_H":
                    cell["variantNote"] = "In Windows switch mode, hold P to repeat the line. Hold Shift first for a double line."
            elif t in ["╭", "╮", "╰", "╯"]:
                cell["n"] = (
                    "Rounded corners require AutoHotkey v2 to translate Shift + F21–F24."
                )
            elif not h and t in Q["SHIFTED"]:
                cell["sh"] = Q["SHIFTED"][t]
            if src in SYMBOL_DANCES:
                cell.update(symbol_dance_details(src))
            if src == "TD_QUOT":
                cell.update(QUOTE_DANCE)
            if name == "OTHER" and t in OTHER_CHARACTER_USES:
                tap_code, shift_code = alt_codes.get(src, ("", ""))
                cell["characters"] = [other_character(t, tap_code)]
                if variant := cell.get("variant"):
                    cell["characters"].append(other_character(variant, shift_code))
            r, c = geo[i]["m"]
            base_code = layers["BASE"][i]
            if held := GUIDE["heldKeys"].get(name, {}).get(base_code):
                cell["heldKey"] = held
            if preview:
                if src in light_by_code:
                    cell["led"] = light_by_code[src]
            elif name == "NOMODS" and (r, c) == (0, 0):
                cell["led"] = colors[name]
            elif name not in ("NOMODS", "BASE") and (r, c) != (0, 15):
                if src not in ("_______", "XXXXXXX", "KC_NO", "KC_TRNS") and not (
                    name == "FN" and (r, c) != (0, 0)
                ) and (name, r, c) not in dark_keys:
                    cell["led"] = colors[name]
                if (name, r, c) in overrides:
                    cell["led"] = overrides[name, r, c]
            if not cell.get("trans") and "glyph" not in cell and src not in MOUSE and src not in (
                    "KC_NUM", "P2P4G", "KC_NO", "TG(NOMODS)", "Z_OTH", "CAPS_NM", "FN_LOCK", "TG(NUM)"):
                kc_describe(src, cell, layer_names)
            keys.append(cell)
        encoder = {}
        for direction, src, base in zip(("ccw", "cw"), enc[name], enc["BASE"]):
            encoder[direction] = dict(
                src=src, label=Q["describe"](base if src == "_______" else src)[0]
            )
        left = enc[name][0]
        encoder["turn"] = GUIDE["knobTurns"][enc["BASE"][0] if left == "_______" else left]
        press = keys[14]["src"]
        encoder["press"] = GUIDE["knobPress"][layers["BASE"][14] if press == "_______" else press]
        if name == "FN":
            encoder["control"] = "brightness"
        yield dict(id=name, name=label, desc=desc, keys=keys, encoder=encoder)


def release_history(meta):
    items = []
    for release in meta["releases"]:
        row = {k: release[k] for k in ("version", "badge", "notes", "changelog")}
        if release["id"] == "vial8-0.8":
            row.update(version="v0.8", notes="Hardware checks pending. The first boot reloads the keymap because layer numbers changed.")
            row["changelog"] = ["NoMods pauses while Function is held. Hold Z and P on Windows to repeat a horizontal line."] + [line for line in row["changelog"] if "SHA-256" not in line]
        if release["id"] == "v0.25.1":
            row.update(badge="Superseded", notes="Earlier test build.", changelog=[])
        if release["id"] == "v0.25":
            row["changelog"] = ["Recalled due to timing issues. Use v0.24."]
        items.append(row)
    if meta["id"] == "b1pro":
        items.insert(0, dict(version="v0.25.8", badge="Old numbering",
            notes="Earlier test build with separate platform layers.", changelog=["Fn tap dances and layer indicators."]))
        items.insert(0, dict(version="v0.26–v0.27", badge="Old numbering",
            notes="Earlier test builds. v0.27 was the last build before numbering restarted.", changelog=[]))
        items.insert(0, dict(version=B1_VERSION, badge="Candidate",
            notes="Hardware checks pending. Newer than the v0.24 download. Includes everything from the earlier v0.1 test builds.",
            changelog=["Function and Numpad share one layer, accessible with Fn or Caps.",
                       "Fn + Del sends Insert and Fn + X sends Win or Command + Shift + X.",
                       "Fn + V types keyboard and firmware details, including the serial number. It replaces the Windows graphics-driver shortcut.",
                       "A S D F and J K L ; type < [ { ( and ( { [ < (Shift closes, double-tap types the pair, hold is the modifier). Double-tap window 275 ms.",
                       "Other layer characters sit on the same keys as the V1 Max. Windows needs Num Lock on; box drawing, blocks, arrows and × type nothing on Mac.",
                       "Base layer: double-tap ' or Shift+' types the pair and puts the cursor between them. Double-tap window 200 ms; a single tap now types after that pause.",
                       "Function-row preferences are saved separately for Mac and Windows.",
                       "No Vial: changing keys means building new firmware."]))
    if meta["id"] == "v1max":
        for row in items:
            if row["version"] == "v0.8":
                row.update(badge="Old numbering", notes="Earlier test build with eight layers. Its changes are not all current.")
        items.insert(0, dict(
            version="v" + re.search(r'#define VIAL8_VERSION "([^"]+)"', Q["KEYMAP"].read_text(encoding="utf8"))[1], badge="Working source",
            notes="Hardware checks pending. Newer than the v0.7 download. Includes everything from the earlier v0.1 test builds.",
            changelog=["Seven layers. Function and Numpad share one, accessible with Fn or Caps; Fn + Caps locks it.",
                       "Hold Fn + Esc for 3 seconds to swap media and function keys. The choice survives new builds; a factory reset clears it.",
                       "Fn or Caps + V types firmware and keyboard information, including the serial number.",
                       "A S D F and J K L ; type brackets (Shift closes, double-tap types the pair). Double-tap window 275 ms.",
                       "Base layer: double-tap ' or Shift+' types the pair and puts the cursor between them. Double-tap window 200 ms; a single tap now types after that pause.",
                       "Fn + Del sends Insert, the key right of Space is AltGr, and Fn + PrtSc / Ins send Pause / Scroll Lock.",
                       "Other layer types common characters; in Mac mode box drawing, blocks, arrows and × type nothing.",
                       "The Fn + Win + Alt swap is gone; use the rear switch.",
                       "A newly installed build reloads the default keymap, replacing Vial edits. Save a .vil copy first."],
        ))
        items.insert(1, dict(
            version="v0.7", badge="Hardware checked",
            notes="This is the version available from the download button. It has eight layers and differs from this preview.",
            changelog=["The Mac position swaps Alt and Win and adapts firmware shortcuts for Command.",
                       "Layer indicators stay available in either position."],
        ))
    return items


def build():
    ref = references()
    # The site previews the current working firmware, separate from pinned downloads.
    text = Q["KEYMAP"].read_text(encoding="utf8")
    version = re.search(r'#define VIAL8_VERSION "([^"]+)"', text)[1]
    v1_guide = GUIDE["vial8"]
    b1_button_order = [
        v1_guide["names"].get(layer, Q["META"][layer][0])
        for layer in v1_guide["displayOrder"]
    ]
    boards = []
    for id, firmware, size, profiles in [
        ("b1pro", "ZMK · " + B1_VERSION, [388, 173], ["macOS", "Windows"]),
        ("v1max", "QMK + Vial · v" + version, [406, 172], ["Windows", "macOS"]),
    ]:
        meta = next(m for m in ref["catalog"] if m["id"] == id)
        positions_list = list(positions(ref[id]))
        if id == "v1max":
            # Physical keycaps stay in place when the platform or layer changes.
            dark = {
                5,
                6,
                7,
                8,
                13,
                15,
                28,
                29,
                30,
                43,
                44,
                45,
                58,
                59,
                70,
                72,
                73,
                74,
                76,
                77,
                78,
            }
            for index, position in enumerate(positions_list):
                position["capTone"] = (
                    "red"
                    if position["esc"] or position["enter"]
                    else "dark"
                    if index in dark
                    else "light"
                )
        board = dict(
            id=id,
            name=meta["name"].removeprefix("Keychron "),
            source=meta["repoUrl"],
            firmware=firmware,
            download=firmware_download(id),
            flashGuide={"b1pro": "flash/b1-pro.html", "v1max": "flash/v1-max.html"}.get(id),
            releases=release_history(meta),
            rearSwitches=GUIDE["rearSwitches"].get(id, []),
            size=size,
            slim=id == "b1pro",
            positions=positions_list,
            profiles=[],
        )
        for profile in profiles:
            layers = list(
                qmk_layers(ref, text) if id == "v1max" else zmk_layers(ref, profile, qmk_alt_codes(text))
            )
            for layer in layers:
                for i, (pos, key) in enumerate(
                    zip(positions_list, layer["keys"], strict=True)
                ):
                    if layer is layers[0]:
                        pos["physical"] = (
                            "Caps" if pos["caps"] else layers[0]["keys"][i].get("t", "")
                        )
            mac = profile == "macOS"
            guide = GUIDE["vial8" if id == "v1max" else profile]
            if id == "v1max":
                guide = dict(guide)
                guide["displayOrder"] = [Q["LAYERS"].index(name) for name in guide["displayOrder"]]
                for group in ("demos", "combos"):
                    guide[group] = [dict(item, layer=Q["LAYERS"].index(item["layer"])) for item in guide[group]
                                    if not (mac and item.get("windowsOnly"))]
                board["lighting"] = True
                platform_notes(layers, mac)
            else:
                guide = dict(guide)
                guide["displayOrder"] = sorted(
                    range(len(layers)), key=lambda index: b1_button_order.index(layers[index]["name"])
                )
                for group in ("demos", "combos"):
                    guide[group] = [dict(item, layer=list(B1_NAMES).index(item["layer"])) for item in guide[group]]
                for layer in layers:
                    for key in layer["keys"]:
                        if key.get("h") == "Hyper":
                            key["n"] = (
                                "Tap Tab normally. Hold for Ctrl + Shift + "
                                + ("Option + Command" if mac else "Alt + Windows")
                                + "."
                            )
                        if key["src"].startswith("&uc LG(LS(") and not key.get("t"):
                            key["t"] = "Capture"
            # Preserve existing shared links to layers on both keyboards.
            prefix = ("v1_mac" if mac else "v1") if id == "v1max" else ("m" if mac else "w")
            for item in layers:
                anchor_id = item["id"].lower()
                item["anchor"] = prefix + "_" + B1_LEGACY_IDS.get(anchor_id, anchor_id)
            board["profiles"].append(
                dict(
                    name=profile,
                    layers=layers,
                    navigationLayer=Q["LAYERS"].index("NAV") if id == "v1max" else list(B1_NAMES).index("nav"),
                    **guide,
                )
            )
        boards.append(board)
    return dict(
        schemaVersion=1,
        defaultBoard="v1max",
        boards=boards,
        definitions=GUIDE["definitions"],
        short=GUIDE["short"],
        finishes=GUIDE["finishes"],
    )


def write_preview(payload):
    html = (PLAY.parent / "index.html").read_text(encoding="utf8")
    css = (PLAY / "style.css").read_text(encoding="utf8")
    licenses = []
    for family in ("noto-sans", "plus-jakarta-sans"):
        font = f"{family}/files/{family}-latin-wght-normal.woff2"
        css = css.replace(
            font,
            "data:font/woff2;base64,"
            + base64.b64encode((PLAY / font).read_bytes()).decode(),
        )
        licenses.append((PLAY / family / "LICENSE").read_text(encoding="utf8"))
    for plate in ("PI", "PSG", "PRetro"):
        asset = f"../assets/b1pro/KcB1Pro_ANSI_{plate}.svg"
        css = css.replace(
            asset,
            "data:image/svg+xml;base64,"
            + base64.b64encode((PLAY / asset).read_bytes()).decode(),
        )
    js = (PLAY / "app.js").read_text(encoding="utf8")
    license_text = "\n".join(licenses)
    html = html.replace(
        '<link rel="stylesheet" href="play/style.css" />',
        "<style>" + css + "</style><!--" + license_text + "-->",
    )
    for board in payload["boards"]:
        if board.get("flashGuide"):
            board["flashGuide"] = "../docs/" + board["flashGuide"]
        download = board["download"]
        binary = (PLAY / download["url"]).read_bytes()
        download["url"] = "data:application/octet-stream;base64," + base64.b64encode(binary).decode()
    switch = payload["definitions"]["topics"]["Mac/Win switch"]
    # The offline preview uses the matching Markdown file in the checkout.
    switch["guide"] = "../docs/" + switch["guide"].rsplit("/docs/", 1)[-1]
    data = json.dumps(payload, ensure_ascii=False).replace("<", r"\u003c")
    html = html.replace(
        '<script type="module" src="play/app.js"></script>',
        f'<script type="application/json" id="keymaps-data">{data}</script><script type="module">{js}</script>',
    )
    (ROOT / "design").mkdir(exist_ok=True)
    (ROOT / "design/preview.html").write_text(
        html,
        encoding="utf8",
    )


if __name__ == "__main__":
    payload = build()
    (PLAY / "keymaps.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    write_preview(payload)
