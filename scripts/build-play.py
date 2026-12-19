"""Build the browser payload with Python 3.10+ and Node 22+."""

import base64
import hashlib
import json
import re
import runpy
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAY = ROOT / "docs/play"
Q = runpy.run_path(str(ROOT / "scripts/gen-v1max-site.py"))
Q["LAYERS"][:] = ["BASE", "FN", "NAV", "SYM", "OTHER", "NOMODS", "SPARE"]
Q["ALIASES"].update(CAPS_NM="LT(FN, KC_ESC)", SL_OTH="LT(OTHER, KC_SLSH)")
Q["META"]["BASE"] = ("Base", "Home-row mods; hold Fn or Caps for Function and Numpad, Space for Navigation, Z or slash for Other, or G/H for Symbols.", "#9aa4b2")
Q["META"]["FN"] = ("Function", "Hold Fn or Caps for keyboard controls and the numpad. Fn+Caps locks the layer; Caps unlocks it.", "#ffffff")
Q["FIXED"].update({
    "M_VER": ("F/W Info", "Types keyboard identity, firmware and QMK versions, Vial settings, connection, battery when wireless, and uptime into the focused text field. The serial number is included."),
    "FN_LOCK": ("Fn lock", "Lock the combined Function and Numpad layer; press Caps again to unlock."),
    "BOOT_H": ("Bootloader", "Hold Fn + minus for 3 seconds to enter the bootloader."),
    "ESC_CAP": ("Esc", "Tap Escape; hold for 600 ms to toggle Caps Lock."),
    "S_A": ("<", "Tap for <, hold Control; double-tap for <>."),
    "S_S": ("[", "Tap for [, hold GUI; double-tap for []."),
    "S_D": ("{", "Tap for {, hold Alt; double-tap for {}."),
    "S_F": ("(", "Tap for (, hold Shift; double-tap for ()."),
    **{key: (label, "Double-tap to type the pair with the cursor inside.") for key, label in {
        "TDC_PAREN": ")", "TDC_BRACE": "}", "TDC_BRACK": "]", "TDC_ANGLE": ">"}.items()},
    **{key: (label, "Mouse control on the Navigation layer.") for key, label in {
        "MS_WHLD": "Wheel down", "MS_WHLL": "Wheel left", "MS_WHLU": "Wheel up", "MS_WHLR": "Wheel right",
        "MS_BTN1": "Mouse 1", "MS_BTN2": "Mouse 2", "MS_UP": "Mouse up", "MS_DOWN": "Mouse down",
        "MS_LEFT": "Mouse left", "MS_RGHT": "Mouse right", "MS_ACL0": "Mouse speed 1", "MS_ACL1": "Mouse speed 2", "MS_ACL2": "Mouse speed 3"}.items()},
})
GUIDE = json.loads((ROOT / "scripts/keymap-guide.json").read_text(encoding="utf8"))
ZMK = ROOT / "keymaps/zmk/b1pro/B1PRO/releases/v0.24/v0.24-sync-layers.keymap"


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


B1_VERSION = "v0.26.0"
CANDIDATE = ZMK.parents[2] / "QC-IN_PROGRESS" / f"{B1_VERSION}-candidate.keymap"


def zmk_bindings(path, prefix):
    text = re.sub(r"//[^\n]*|/\*.*?\*/", "", path.read_text(encoding="utf8"), flags=re.S)
    blocks = re.findall(
        r"layer_" + prefix + r"_(\w+)\s*\{\s*bindings\s*=\s*<(.*?)>;", text, re.S
    )
    return {name: ["&" + " ".join(b.split()) for b in block.split("&")[1:]]
            for name, block in blocks}


B1_NAMES = dict(base="Base", nomods="NoMods", other="Other", nav1="Navigation",
                sym1="Symbols", num="Numpad", func="Function", spare="Spare")


def shared_bindings(mac):
    text = CANDIDATE.read_text(encoding="utf8")
    blocks = re.findall(r"layer_(\w+)\s*\{\s*bindings\s*=\s*<(.*?)>;", text, re.S)
    def split(block):
        return ["&" + " ".join(b.split()) for b in block.split("&")[1:]]
    layers = {name: split(block) for name, block in blocks}
    for i, (name, bindings) in enumerate(layers.items()):
        # This preview is pinned to v0.26.0; the working header may describe a
        # newer candidate with a different layer order.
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


def zmk_layers(ref, platform):
    mac = platform == "macOS"
    prefix = "m" if mac else "w"
    original = zmk_bindings(ZMK, prefix)
    legends = {
        **{"&kp F"+str(i): dict(t=f"F{i}") for i in range(1, 25)},
        **{"&kp "+code: dict(t=t) for code, t in zip(
            "DEL KP_NUM MINUS EQUAL PIPE COLON DQT SPACE QMARK LEFT UP DOWN RIGHT".split(),
            ["Del", "Num Lock", "-", "=", "|", ":", '"', "Space", "?", "\u2190", "\u2191", "\u2193", "\u2192"], strict=True)},
        **{f"&ht_bt_{i} 0 0": dict(t=f"BT {i+1}", n="Tap to reconnect. Hold for 4 seconds to pair.") for i in range(3)},
        "&out OUT_BAT": dict(t="Battery", glyph="battery", n="Show the battery level."),
        "&uc LG(LC(LS(B)))": dict(t="Display", n="Send Win + Ctrl + Shift + B to restart the graphics driver."),
        "&lhm LCTRL LT": dict(t="<", h="Ctrl"),
        "&lhm LGUI LBKT": dict(t="[", h="Cmd" if mac else "Win"),
        "&lhm LALT LBRC": dict(t="{", h="Option" if mac else "Alt"),
        "&lhm LSHFT LPAR": dict(t="(", h="Shift"),
        **{f"&td_sym_{code} 0": dict(t=t, n=f"Double-tap to insert {pair} with the cursor before the closing character.")
           for code, t, pair in zip(
               ["parens", "braces", "brackets", "angle_brackets_comma", "angle_brackets_period"],
               ")}]<>", ["()", "{}", "[]", "<>", "</>"], strict=True)},
    }
    legends.update({
        "&lt LYR_NUM ESC": dict(t="Esc", h="\u2192 Numpad", n="Tap for Escape. Hold for Numpad."),
        "&lt LYR_OTHER Z": dict(t="Z", h="\u2192 Other", n="Hold for arrows and paired delimiters."),
        "&tog LYR_NUM": dict(t="Num Layer", glyph="padlock", n="Toggle Numpad."),
        "&long_press_fn_win 0 0": dict(t="Win Lock", n="Hold for 3 seconds to toggle Windows key lock."),
        "&to LYR_BASE": dict(t="Base", n="Return to Base."),
        **{"&kp "+k: dict(t=v) for k,v in {
            "ESC":"Esc", "TAB":"Tab", "BSLH":"\\", "CLCK":"Caps Lock", "SEMI":";",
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
    shared = shared_bindings(mac)
    for name, title in B1_NAMES.items():
        bindings = shared[name]
        layer = ref[platform].get(prefix + "_" + name, {"rows": [[{}]*77]})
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
            elif (name not in original or src.startswith("&td_sym_") or
                  src != re.sub("LYR_[MW]_", "LYR_", original[name][i]).replace("_mac 0", " 0")):
                cell = legends[src]
            # The classic inspector's powers describe older behavior definitions.
            cell = dict(cell)
            cell.pop("powers", None)
            if src == "&esc_caps CLCK ESC":
                cell["n"] = "Tap for Escape. Hold for 600 ms for Caps Lock. To enter the bootloader, hold Fn + minus for 3 seconds."
            if cell.get("icon") and re.fullmatch(r"F\d+", cell.get("sh") or ""):
                cell = dict(cell)
                cell["functionLegend"] = cell.pop("sh")
                if src == "&kp " + cell["functionLegend"]:
                    cell.update(t=cell["functionLegend"], n="Hold Fn for " + cell["t"])
            if not mac and i in range(1, 13) and name in ("base", "func"):
                # Windows has F-keys on Base and media on Function; the old
                # combined icon/legend implies both actions on the same key.
                cell.pop("icon", None)
                cell.pop("functionLegend", None)
            keys.append(dict(cell, src=src))
        yield dict(id=name, name=title, keys=keys, auxiliary=bindings[77:],
                   desc=GUIDE["b1LayerDescriptions"][name], indicator=GUIDE["b1LayerIndicators"].get(name))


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


def platform_notes(layers, mac):
    # Mirror plat_kc and the physical Alt/GUI swap in vial8/keymap.c.
    mods = {"Win": "Option", "Alt": "Cmd", "AltGr": "Cmd"}
    shortcuts = {
        "A(KC_F4)": "Cmd+Q",
        "C(KC_W)": "Cmd+W",
        "C(KC_Y)": "Cmd+Shift+Z",
        **{"C(KC_" + k + ")": "Cmd+" + k for k in "ZXCV"},
    }
    for layer in layers:
        if mac and layer["id"] == "BASE":
            layer["desc"] = (
                "Hold S or L for Option, D or K for Command. Caps opens Function and the numpad."
            )
        if mac and layer["id"] == "OTHER":
            layer["desc"] = (
                "Hold Z or slash for box-drawing characters and symbols. Shift selects double lines."
            )
        if mac and layer["id"] in ("SYM", "NAV"):
            labels = (
                ("Cmd+−", "Cmd+=") if layer["id"] == "SYM" else ("Option+←", "Option+→")
            )
            for d, label in zip(("ccw", "cw"), labels):
                layer["encoder"][d]["label"] = label
        for key in layer["keys"]:
            src = key["src"]
            if mac:
                for field in ("t", "h"):
                    if key.get(field) in mods:
                        key[field] = mods[key[field]]
                        key["n"] = "Mac switch · " + key[field]
                if src in shortcuts:
                    key.update(t=shortcuts[src], n="Mac shortcut")
                if src in ("TD_COPY", "TD_PASTE"):
                    key["n"] = key["n"].replace("Ctrl", "Cmd").replace("Win", "Cmd")
                if "variant" in key:
                    key["variantNote"] = layer["desc"]
            if key.get("h") == "Hyper":
                key["n"] = (
                    "Tap Tab normally. Hold for Ctrl + Shift + "
                    + ("Option + Command" if mac else "Alt + Windows")
                    + "."
                )
            if key.get("t") == "MEH":
                key["n"] = (
                    "Hold for Ctrl + Shift + "
                    + ("Command" if mac else "Alt")
                    + " together."
                )


def qmk_layers(ref, text):
    layers, enc = Q["parse_layers"](text), Q["parse_encoders"](text)
    colors, overrides = lighting(text)
    geo = ref["geometry"]
    order = sorted(range(len(geo)), key=lambda i: (geo[i]["m"][0], geo[i]["x"]))
    for name in Q["LAYERS"]:
        label, desc, _ = Q["META"][name]
        label = GUIDE["vial8"]["names"].get(name, label)
        desc = desc.replace("Box", "Other")
        if name == "FN":
            desc = "Hold Fn or Caps for the combined Function and Numpad layer. Fn+Caps locks it; Caps unlocks it. Turn the knob for RGB brightness and press it to toggle lighting."
        if name == "OTHER":
            desc = "Hold Z or slash for box-drawing characters and symbols. Shift selects double lines."
        preview = GUIDE["previewLights"].get(name)
        if preview:
            light_by_code = {code: color for color, codes in preview.items() for code in codes}
        keys = []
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
                cell.update(t="Num Lock")
            elif src == "TG(NUM)":
                cell.update(
                    t="Num Layer",
                    glyph="padlock",
                    n="Tap to lock or unlock the numpad layer.",
                )
            elif src == "FN_LOCK":
                cell.update(glyph="padlock")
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
                cell.update(h="▸Other", n="Hold Z for drawing characters and symbols.")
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
                ):
                    cell["led"] = colors[name]
                if (name, r, c) in overrides:
                    cell["led"] = overrides[name, r, c]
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
        items.insert(0, dict(version="v0.25.8", badge="Previous candidate",
            notes="Earlier test build with separate platform layers.", changelog=["Fn tap dances and layer indicators."]))
        items.insert(0, dict(version=B1_VERSION, badge="Candidate",
            notes="Hardware checks pending. The download remains v0.24.",
            changelog=["Eight shared layers. The rear switch selects modifiers and shortcuts without changing layers.",
                       "Hold Caps for Numpad or Z for Other. Fn + Esc toggles NoMods.",
                       "Function-row preferences are saved separately for Mac and Windows."]))
    if meta["id"] == "v1max":
        items.insert(0, dict(
            version="v" + re.search(r'#define VIAL8_VERSION "([^"]+)"', Q["KEYMAP"].read_text(encoding="utf8"))[1], badge="Working source",
            notes="Preview of the working source; hardware checks are pending. The download remains v0.7.",
            changelog=["Function and Numpad share one layer, accessible with Fn or Caps.",
                       "Fn/Caps+V types firmware and keyboard information.",
                       "Navigation includes mouse controls; Other includes F13–F24."],
        ))
        items.insert(1, dict(
            version="v0.7", badge="Hardware checked",
            notes="This is the version available from the download button.",
            changelog=["The Mac position swaps Alt and Win and adapts firmware shortcuts for Command.",
                       "Layer indicators stay available in either position."],
        ))
    return items


def build():
    ref = references()
    # The site previews the current working firmware, separate from pinned downloads.
    text = Q["KEYMAP"].read_text(encoding="utf8")
    version = re.search(r'#define VIAL8_VERSION "([^"]+)"', text)[1]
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
                qmk_layers(ref, text) if id == "v1max" else zmk_layers(ref, profile)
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
                    guide[group] = [dict(item, layer=Q["LAYERS"].index(item["layer"])) for item in guide[group]]
                board["lighting"] = True
                platform_notes(layers, mac)
            else:
                guide = dict(guide)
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
                item["anchor"] = prefix + "_" + item["id"].lower()
            board["profiles"].append(
                dict(
                    name=profile,
                    layers=layers,
                    navigationLayer=Q["LAYERS"].index("NAV") if id == "v1max" else 3,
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
        html.replace('href="legacy.html"', 'href="../docs/legacy.html"')
        .replace('href="v1max/index.html"', 'href="../docs/v1max/index.html"'),
        encoding="utf8",
    )


if __name__ == "__main__":
    payload = build()
    (PLAY / "keymaps.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    write_preview(payload)
