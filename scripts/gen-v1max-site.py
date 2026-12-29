#!/usr/bin/env python3
"""Generate docs/v1max/data.js from the vial8 keymap.c.

Usage:
  python scripts/gen-v1max-site.py <layout.json> [board_dump.json]

layout.json : LAYOUT_ansi_82 "layout" array from keychron/v1_max/ansi_encoder/keyboard.json
board_dump  : {"keymap":[8][6][16], "encoder":[8][2]} read over raw HID after flashing.
              Used as the expected keycode values (hex) Vial shows.
"""
import json, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
KEYMAP = ROOT / "firmware/qmk/v1_max_ansi_encoder/vial8/keymap.c"
OUT = ROOT / "docs/v1max/data.js"
ENGINE_LAYERS = ROOT / "docs/js/layers/v1max_layers.js"
ENGINE_GRID = ROOT / "docs/js/config/grid_v1max.js"

LAYERS = ["BASE", "FN", "NUM", "NAV", "SYM", "OTHER", "NOMODS", "SPARE"]
META = {
    "BASE":  ("Base", "Always active. Home-row mods, Space=Nav, Caps=Numpad, Z=Box, G/H=Symbols.", "#9aa4b2"),
    "NOMODS": ("NoMods", "Fn+Esc toggles. Plain keys, no tap-hold. Only Esc lights red.", "#e5484d"),
    "SYM":   ("Symbols", "Hold G or H.", "#d946ef"),
    "FN":    ("Fn", "Hold Fn (right of MEH).", "#ffffff"),
    "NUM":   ("Numpad", "Hold Caps, or Fn+Caps to lock. Esc returns to Base.", "#30a46c"),
    "NAV":   ("Nav", "Hold Space.", "#06b6d4"),
    "OTHER": ("Other", "Hold Z. Shift = double-line box. Alt codes (Num Lock auto-on).", "#f5d90a"),
    "SPARE": ("Spare", "Empty, free to edit in Vial.", "#f76b15"),
}

ALT = {  # custom keycode -> (glyph, alt code[, shift glyph])
    "AC_ENDASH": "–", "AC_EMDASH": "—", "AC_ELLIP": "…", "AC_BULLET": "•", "AC_PILCRW": "¶", "AC_SECT": "§",
    "AC_SHADE1": "░", "AC_SHADE2": "▒", "AC_SHADE3": "▓", "AC_FULL": "█", "AC_LOWBLK": "▄", "AC_UPBLK": "▀",
    "AC_COPYR": "©", "AC_REG": "®", "AC_DEG": "°", "AC_PLMN": "±", "AC_TIMES": "×", "AC_LBLK": "▌",
    "AC_ARR_L": "←", "AC_ARR_D": "↓", "AC_ARR_U": "↑", "AC_ARR_R": "→", "AC_DIV": "÷", "AC_RBLK": "▐",
    "AC_BX_TL": "┌╔", "AC_BX_TT": "┬╦", "AC_BX_TR": "┐╗", "AC_BX_H": "─═",
    "AC_BX_LT": "├╠", "AC_BX_X": "┼╬", "AC_BX_RT": "┤╣", "AC_BX_V": "│║",
    "AC_BX_BL": "└╚", "AC_BX_BT": "┴╩", "AC_BX_BR": "┘╝",
    "AC_LDQ": "“", "AC_RDQ": "”", "AC_EURO": "€", "AC_TM": "™", "AC_RSQ": "’", "AC_GBP": "£",
}
CUSTOM = {
    "TD_PAREN": ("( )", "Tap ( · Shift+tap ) · double-tap () with cursor inside"),
    "TD_BRACK": ("[ ]", "Tap [ · Shift+tap ] · double-tap [] with cursor inside"),
    "TD_BRACE": ("{ }", "Tap { · Shift+tap } · double-tap {} with cursor inside"),
    "TD_ANGLE": ("< >", "Tap < · Shift+tap > · double-tap <> with cursor inside"),
    "TD_TAG":   ("</ >", "Tap </ · Shift+tap > · double-tap </> with cursor before >"),
    "TD_COPY":  ("Copy", "Tap-dance: 1× Ctrl+C · 2× Ctrl+Shift+C"),
    "TD_PASTE": ("Paste", "Tap-dance: 1× Ctrl+V · 2× Ctrl+Shift+V · 3× Win+V"),
    "TD_QUOT":  ("'", "Tap ' · Shift+tap \" · double-tap '' or \"\" with cursor inside"),
    "M_ARROW":  ("=>", "Macro: types =>"),
    "M_ANGLE":  ("<", "Tap to type <. Hold Shift and tap to type >."),
}
ALIASES = {
    "TAB_HYP": "HYPR_T(KC_TAB)", "CAPS_NM": "LT(NUM, KC_ESC)", "SPC_NAV": "LT(NAV, KC_SPC)",
    "Z_OTH": "LT(OTHER, KC_Z)", "G_SYM": "LT(SYM, KC_G)", "H_SYM": "LT(SYM, KC_H)",
    "HM_A": "LCTL_T(KC_A)", "HM_S": "LGUI_T(KC_S)", "HM_D": "LALT_T(KC_D)", "HM_F": "LSFT_T(KC_F)",
    "HM_J": "RSFT_T(KC_J)", "HM_K": "RALT_T(KC_K)", "HM_L": "RGUI_T(KC_L)", "HM_SCLN": "RCTL_T(KC_SCLN)",
    "FN_KEY": "MO(FN)",
}
BASIC = {
    "ESC": "Esc", "GRV": "`", "MINS": "-", "EQL": "=", "BSPC": "Bksp", "TAB": "Tab", "LBRC": "[", "RBRC": "]",
    "BSLS": "\\", "CAPS": "Caps", "SCLN": ";", "QUOT": "'", "ENT": "Enter", "LSFT": "Shift", "RSFT": "Shift",
    "COMM": ",", "DOT": ".", "SLSH": "/", "LCTL": "Ctrl", "RCTL": "Ctrl", "LGUI": "Win", "RGUI": "Win",
    "LALT": "Alt", "RALT": "AltGr", "SPC": "Space", "UP": "↑", "DOWN": "↓", "LEFT": "←", "RGHT": "→",
    "DEL": "Del", "INS": "Ins", "HOME": "Home", "END": "End", "PGUP": "PgUp", "PGDN": "PgDn", "PSCR": "PrtSc",
    "PAUS": "Pause", "SCRL": "Scroll Lock",
    "MUTE": "Mute", "VOLU": "Vol+", "VOLD": "Vol−", "MPRV": "Prev", "MPLY": "Play", "MNXT": "Next",
    "BRID": "Bright−", "BRIU": "Bright+", "MEH": "MEH", "NUM": "NumLk", "PSLS": "/", "PAST": "*",
    "PMNS": "−", "PPLS": "+", "PENT": "Enter", "PDOT": ".", "NO": "✕", "EXLM": "!", "AT": "@", "HASH": "#",
    "DLR": "$", "PERC": "%", "CIRC": "^", "AMPR": "&", "ASTR": "*", "UNDS": "_", "PLUS": "+", "LCBR": "{",
    "RCBR": "}", "PIPE": "|", "TILD": "~",
}
MODS = {"LCTL": "Ctrl", "LGUI": "Win", "LALT": "Alt", "LSFT": "Shift",
        "RCTL": "Ctrl", "RGUI": "Win", "RALT": "AltGr", "RSFT": "Shift", "HYPR": "Hyper"}
FIXED = {
    "UG_TOGG": ("RGB on/off", ""), "UG_NEXT": ("RGB mode", ""), "UG_HUEU": ("Hue+", ""), "UG_SATU": ("Sat+", ""),
    "UG_SPDU": ("Speed+", ""), "UG_VALU": ("RGB+", ""), "UG_VALD": ("RGB−", ""),
    "BT_HST1": ("BT 1", "Long-press: pair"), "BT_HST2": ("BT 2", "Long-press: pair"),
    "BT_HST3": ("BT 3", "Long-press: pair"), "P2P4G": ("2.4G", "Long-press: pair dongle"),
    "BAT_LVL": ("Battery", "Shows battery level on the number row"),
    "CW_TOGG": ("Caps Word", "Tap to turn on Caps Word and type a word in uppercase, like USB. "
                "Caps Word turns off when you press Space, Enter, Tab, comma, or period."),
    "_______": ("", "Transparent: falls through to the layer below"),
    "A(KC_F4)": ("Alt+F4", "Close window"), "C(KC_W)": ("Ctrl+W", "Close tab"),
    "C(KC_Z)": ("Undo", "Ctrl+Z"), "C(KC_X)": ("Cut", "Ctrl+X"), "C(KC_C)": ("Copy", "Ctrl+C"),
    "C(KC_V)": ("Paste", "Ctrl+V"), "C(KC_Y)": ("Redo", "Ctrl+Y"),
    "C(S(KC_TAB))": ("Prev tab", "Ctrl+Shift+Tab"), "C(KC_TAB)": ("Next tab", "Ctrl+Tab"),
    "G(KC_TAB)": ("Task View", "Win+Tab"), "G(KC_E)": ("Explorer", "Win+E"),
    "S(KC_F21)": ("╭", "Shift+F21 → AutoHotkey ╭"), "S(KC_F22)": ("╮", "Shift+F22 → AutoHotkey ╮"),
    "S(KC_F23)": ("╰", "Shift+F23 → AutoHotkey ╰"), "S(KC_F24)": ("╯", "Shift+F24 → AutoHotkey ╯"),
    "S(KC_TAB)": ("Shift+Tab", "Previous spreadsheet cell"),
    "C(KC_0)": ("Reset zoom", "Ctrl+0"),
    "C(S(KC_RGHT))": ("Select word", "Extend selection to the next word boundary"),
    "C(KC_MINS)": ("Zoom−", "Ctrl+-"), "C(KC_EQL)": ("Zoom+", "Ctrl+="),
    "C(KC_LEFT)": ("Word←", "Ctrl+←"), "C(KC_RGHT)": ("Word→", "Ctrl+→"),
    "S(KC_LEFT)": ("Sel←", "Shift+←"), "S(KC_RGHT)": ("Sel→", "Shift+→"),
}


def kc_label(kc):
    k = kc[3:] if kc.startswith("KC_") else kc
    if k in BASIC:
        return BASIC[k]
    if re.fullmatch(r"P\d", k):
        return k[1]
    return k  # A..Z, 0..9, F1..F24


def describe(src):
    """-> (tap label, hold label, note)"""
    src = ALIASES.get(src, src)
    if src in FIXED:
        t, n = FIXED[src]
        return t, "", n
    if src in ALT:
        g = ALT[src]
        return (g[0], "", f"Alt code; Shift → {g[1]}" if len(g) > 1 else "Alt code")
    if src in CUSTOM:
        t, n = CUSTOM[src]
        return t, "", n
    if match := re.fullmatch(r"UC\(0x([\da-fA-F]+)\)", src):
        codepoint = int(match[1], 16)
        glyph = chr(codepoint)
        return glyph, "", f"Tap to type `{glyph}` (Unicode U+{codepoint:04X})."
    m = re.fullmatch(r"(\w+)_T\((\w+)\)", src)
    if m:
        return kc_label(m[2]), MODS.get(m[1], m[1]), f"Tap {kc_label(m[2])}, hold {MODS.get(m[1], m[1])}"
    m = re.fullmatch(r"LT\((\w+), *(\w+)\)", src)
    if m:
        name = META[m[1]][0]
        return kc_label(m[2]), f"▸{name}", f"Tap {kc_label(m[2])}, hold → {name} layer"
    m = re.fullmatch(r"TO\((\w+)\)", src)
    if m:
        return f"→{META[m[1]][0]}", "", f"Back to {META[m[1]][0]} (turns other layers off)"
    m = re.fullmatch(r"(MO|TG)\((\w+)\)", src)
    if m:
        name = META[m[2]][0]
        if m[1] == "MO":
            return "Fn" if m[2] == "FN" else f"▸{name}", "", f"Hold → {name} layer"
        if m[2] == "NUM":  # rendered with a padlock glyph (see docs/v1max/app.js)
            return "Num Layer", "", "Lock / unlock the Numpad layer"
        return f"⇄{name}", "", f"Toggle {name} layer on/off"
    m = re.fullmatch(r"G\(S\((KC_\w+)\)\)", src)
    if m:
        return f"GUI⇧{kc_label(m[1])}", "", f"GUI+Shift+{kc_label(m[1])} (Cmd+Shift on Mac)"
    if src.startswith("KC_"):
        return kc_label(src), "", ""
    return src, "", ""


def parse_layers(text):
    out = {}
    for m in re.finditer(r"\[(\w+)\]\s*=\s*LAYOUT_ansi_82\((.*?)\)\s*,?\s*(?=\[|\n\};|/\*)", text, re.S):
        body = re.sub(r"//.*", "", m[2])
        toks, depth, cur = [], 0, ""
        for ch in body:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            if ch == "," and depth == 0:
                toks.append(cur.strip()); cur = ""
            else:
                cur += ch
        if cur.strip():
            toks.append(cur.strip())
        out[m[1]] = [re.sub(r"\s+", " ", t) for t in toks]
    return out


def parse_encoders(text):
    out = {}
    for m in re.finditer(r"\[(\w+)\]\s*=\s*\{ENCODER_CCW_CW\((.*?)\)\}", text):
        a, b = [s.strip() for s in re.split(r",(?![^(]*\))", m[2])]
        out[m[1]] = (a, b)
    return out


def main():
    layout = json.loads(pathlib.Path(sys.argv[1]).read_text())
    dump = json.loads(pathlib.Path(sys.argv[2]).read_text()) if len(sys.argv) > 2 else None
    text = KEYMAP.read_text(encoding="utf-8")
    layers, encs = parse_layers(text), parse_encoders(text)
    assert set(layers) == set(LAYERS), sorted(layers)
    data = {"geometry": [{"m": k["matrix"], "x": k["x"], "y": k["y"], "w": k.get("w", 1), "h": k.get("h", 1)}
                         for k in layout], "layers": []}
    for idx, name in enumerate(LAYERS):
        toks = layers[name]
        assert len(toks) == len(layout), (name, len(toks))
        keys = []
        for tok, geo in zip(toks, layout):
            r, c = geo["matrix"]
            t, h, n = describe(tok)
            k = {"src": tok, "t": t, "h": h, "n": n}
            if tok == "TG(NUM)": k["icon"] = "lock"
            if dump:
                k["hex"] = dump["keymap"][idx][r][c]
            keys.append(k)
        ccw, cw = encs.get(name, ("_______", "_______"))
        enc = {"ccw": {"src": ccw, "t": describe(ccw)[0]}, "cw": {"src": cw, "t": describe(cw)[0]}}
        if dump:
            enc["ccw"]["hex"], enc["cw"]["hex"] = dump["encoder"][idx]
        label, desc, color = META[name]
        data["layers"].append({"num": idx, "id": name, "name": label, "desc": desc, "color": color,
                               "keys": keys, "encoder": enc})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("// Generated by scripts/gen-v1max-site.py from vial8/keymap.c. Do not edit.\n"
                   "export const V1MAX = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n",
                   encoding="utf-8")
    write_engine(data)
    print("wrote", OUT, ENGINE_LAYERS, ENGINE_GRID, "layers", len(data["layers"]), "keys", len(layout))


SHIFTED = {"`": "~", "1": "!", "2": "@", "3": "#", "4": "$", "5": "%", "6": "^", "7": "&", "8": "*", "9": "(",
           "0": ")", "-": "_", "=": "+", "[": "{", "]": "}", "\\": "|", ";": ":", "'": '"', ",": "<", ".": ">", "/": "?"}
KU, PLATE = 24.0, 8.0  # viewBox units per key, plate margin


def write_engine(data):
    """Docs engine format: grid[row][col] = [x0,y0,x1,y1]; layers{id: {platform,num,name,rows}}."""
    geo = data["geometry"]
    rows = sorted({g["m"][0] for g in geo})
    order = [sorted([i for i, g in enumerate(geo) if g["m"][0] == r], key=lambda i: geo[i]["x"]) for r in rows]
    pad = 1.2
    grid = [[[round(PLATE + geo[i]["x"] * KU + pad, 2), round(PLATE + geo[i]["y"] * KU + pad, 2),
              round(PLATE + (geo[i]["x"] + geo[i]["w"]) * KU - pad, 2), round(PLATE + (geo[i]["y"] + geo[i]["h"]) * KU - pad, 2)]
             for i in row] for row in order]
    vw = round(PLATE * 2 + max(g["x"] + g["w"] for g in geo) * KU, 2)
    vh = round(PLATE * 2 + max(g["y"] + g["h"] for g in geo) * KU, 2)
    layers = {}
    for L in data["layers"]:
        out_rows = []
        for row in order:
            cells = []
            for i in row:
                k = L["keys"][i]
                if k["src"] == "_______":
                    cells.append({"trans": True})
                    continue
                cell = {"t": k["t"], "h": k["h"], "sh": SHIFTED.get(k["t"], "") if not k["h"] else "",
                        "n": (k["n"] + " · " if k["n"] else "") + f"QMK {k['src']}" +
                             (f" · Vial 0x{k['hex']:04X}" if "hex" in k else "")}
                cells.append(cell)
            out_rows.append(cells)
        layers["v1_" + L["id"].lower()] = {"platform": "any", "num": L["num"], "name": L["name"],
                                            "desc": L["desc"], "color": L["color"], "rows": out_rows,
                                            "encoder": L["encoder"]}
    hdr = "// Generated by scripts/gen-v1max-site.py from vial8/keymap.c. Do not edit.\n"
    ENGINE_GRID.write_text(hdr + f'export const V1MAX_VIEWBOX = "0 0 {vw} {vh}";\n'
                           "export const GRID_V1MAX = " + json.dumps(grid) + ";\n", encoding="utf-8")
    ENGINE_LAYERS.write_text(hdr + "export const V1MAX_LAYERS = " + json.dumps(layers, ensure_ascii=False, indent=1) + ";\n",
                             encoding="utf-8")


if __name__ == "__main__":
    main()
