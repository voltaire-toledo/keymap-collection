"""Generate the B1 Pro keymap (v0.27+) from one table per layer.

Usage: python scripts/gen-keymap.py <version> <out.keymap>
Layer order and names match the V1 Max: 0 Base, 1 Fn (with numpad), 2 Nav, 3 Sym, 4 Other, 5 NoMods, 6 Spare.
Each layer is a dict {position: binding}; unset positions are &trans. A second dict per layer holds macOS overrides.
Positions: row0 0-13, row1 14-27, row2 28-41, row3 42-54, row4 55-66, row5 67-76, row6 77-81 (77 = OS switch).
"""
import datetime
import sys

VER, OUT = sys.argv[1], sys.argv[2]
ROWS = [14, 14, 14, 13, 12, 10, 5]
N = sum(ROWS)
assert N == 82
BUILT = datetime.datetime.now().strftime('%Y-%m-%d-%H:%M:%S')

behaviors = []  # extra devicetree nodes


def macro(name, binds, tap=20, wait=20):
    behaviors.append(
        f"    ZMK_MACRO({name}, wait-ms = <{wait}>; tap-ms = <{tap}>; bindings = <{' '.join(binds)}>;)"
    )
    return f"&{name}"


# --- Alt codes (Windows) and Option characters (macOS) for Other ---------------
def altcode(digits):
    name = f"ac_{digits}"
    if not any(f"ZMK_MACRO({name}," in b for b in behaviors):
        macro(name, ['&macro_press &uc LALT', '&macro_tap'] + [f'&kp KP_N{d}' for d in digits]
              + ['&macro_release &uc LALT'], tap=10, wait=10)
    return f"&{name}"


def morph(name, plain, shifted):
    behaviors.append(f"""    {name}: {name} {{
        compatible = "zmk,behavior-mod-morph";
        label = "{name.upper()}";
        #binding-cells = <0>;
        bindings = <{plain}>, <{shifted}>;
        mods = <(MOD_LSFT|MOD_RSFT)>;
    }};""")
    return f"&{name}"


def box(name, single, double):  # Shift = double line, like the V1 Max
    return morph(f"bx_{name}", altcode(single), altcode(double))


def symbol_dance(name, tap, pair):
    behaviors.append(f"""    {name}: {name} {{
        compatible = "zmk,behavior-tap-dance";
        label = "{name.upper()}";
        #binding-cells = <1>;
        tapping-term-ms = <275>;
        bindings = <{tap}>, <{pair}>;
    }};""")
    return f"&{name} 0"


# --- layers --------------------------------------------------------------------
L = {k: {} for k in ('BASE', 'FN', 'NAV', 'SYM', 'OTHER', 'NOMODS', 'SPARE')}
MAC = {k: {} for k in L}

# Base (Windows bindings; Mac swaps the F-row to media and the bottom-row Cmd/Option)
b = L['BASE']
b.update({0: '&esc_caps CLCK ESC', 13: '&kp DEL', 14: '&kp GRAVE', 25: '&kp MINUS', 26: '&kp EQUAL', 27: '&kp BSPC'})
for i in range(12):
    b[1 + i] = f'&kp F{i + 1}'
for i, d in enumerate('1234567890'):
    b[15 + i] = f'&kp N{d}'
b[28] = '&mt LC(LS(LG(LALT))) TAB'
for i, k in enumerate('QWERTYUIOP'):
    b[29 + i] = f'&kp {k}'
b.update({39: '&kp LBKT', 40: '&kp RBKT', 41: '&lt LYR_NAV BSLH'})
b.update({42: '&lt LYR_FN ESC', 43: '&lhm LCTRL A', 44: '&lhm LGUI S', 45: '&lhm LALT D', 46: '&lhm LSHFT F',
          47: '&lt LYR_SYM G', 48: '&lt LYR_SYM H', 49: '&rhm RSHFT J', 50: '&rhm RALT K', 51: '&rhm RGUI L',
          52: '&rhm RCTRL SEMI', 53: '&kp SQT', 54: '&kp RET'})
# Quote: tap = ' (Shift = "), double-tap = the pair with the cursor between them. 200 ms window.
# Each queued key masks physical Shift during its own press, like the Symbols pairs.
q_left = morph("q_key_left", "&kp LEFT", "&kp LEFT")


def quote_dance(name, key):
    k = morph(f"q_key_{name}", f"&kp {key}", f"&kp {key}")
    pair = macro(f"mcro_{name}_pair", [k, k, q_left])
    behaviors.append(f"""    td_{name}: td_{name} {{
        compatible = "zmk,behavior-tap-dance";
        label = "TD_{name.upper()}";
        #binding-cells = <1>;
        tapping-term-ms = <200>;
        bindings = <&kp {key}>, <{pair}>;
    }};""")
    return f"&td_{name} 0"


b[53] = morph("quote_key", quote_dance("sqt", "SQT"), quote_dance("dqt", "DQT"))
b.update({55: '&kp LSHFT', 56: '&lt LYR_OTHER Z', 57: '&kp X', 58: '&kp C', 59: '&kp V', 60: '&kp B', 61: '&kp N',
          62: '&kp M', 63: '&kp COMMA', 64: '&kp DOT', 65: '&lt LYR_OTHER FSLH', 66: '&kp RSHFT'})
b.update({67: '&kp LCTRL', 68: '&uc LCMD', 69: '&uc LALT', 70: '&lt LYR_NAV SPACE', 71: '&uc RALT', 72: '&td_fn 0',
          73: '&kp LEFT', 74: '&kp UP', 75: '&kp DOWN', 76: '&kp RIGHT'})
b.update({77: '&none', 78: '&out OUT_BLE', 79: '&out OUT_24G', 80: '&out OUT_CHG', 81: '&out OUT_CHGD'})
MEDIA_MAC = ['&kp C_BRIGHTNESS_DEC', '&kp C_BRIGHTNESS_INC', '&kp C_AC_DESKTOP_SHOW_ALL_WINDOWS',
             '&kp C_AC_MAC_LAUNCH', '&kp F17', '&kp C_AL_LOCK', '&kp C_PREVIOUS', '&kp C_PLAY_PAUSE', '&kp C_NEXT',
             '&kp C_MUTE', '&kp C_VOLUME_DOWN', '&kp C_VOLUME_UP']
for i in range(12):
    MAC['BASE'][1 + i] = MEDIA_MAC[i]  # F5 = F17 (dictation) only in media mode
MAC['BASE'].update({68: '&uc LALT', 69: '&uc LCMD', 71: '&uc RCMD'})

# Fn + numpad (same keys as the V1 Max). Fn+J+Z held 3 s = factory reset (combo).
f = L['FN']
f[0] = '&fn_esc_change 0 LYR_NOMODS'  # tap: NoMods on/off; hold 3 s: swap F-row media/F-keys
MEDIA_WIN = ['&kp C_BRIGHTNESS_DEC', '&kp C_BRIGHTNESS_INC', '&uc LG(TAB)', '&uc LG(E)', '&kp F17', '&uc LG(L)',
             '&kp C_PREVIOUS', '&kp C_PLAY_PAUSE', '&kp C_NEXT', '&kp C_MUTE', '&kp C_VOLUME_DOWN', '&kp C_VOLUME_UP']
for i in range(12):
    f[1 + i] = MEDIA_WIN[i]
    MAC['FN'][1 + i] = f'&kp F{i + 1}'  # F5 stays F5 in F-key mode
f.update({13: '&kp INS', 15: '&ht_bt_0 0 0', 16: '&ht_bt_1 0 0', 17: '&ht_bt_2 0 0',
          21: '&kp KP_NUM', 22: '&kp KP_DIVIDE', 23: '&kp KP_MULTIPLY', 24: '&kp KP_MINUS',
          25: '&long_press_bootloader 0 0'})
f.update({35: '&kp KP_N7', 36: '&kp KP_N8', 37: '&kp KP_N9', 38: '&kp KP_PLUS', 41: '&uc LG(LS(S))'})
MAC['FN'][41] = '&uc LG(LS(N4))'
f.update({42: '&none', 43: '&kp LCTRL', 44: '&kp LGUI', 45: '&kp LALT', 46: '&kp LSHFT', 48: '&kp TAB',
          49: '&kp KP_N4', 50: '&kp KP_N5', 51: '&kp KP_N6', 52: '&kp COMMA', 53: '&kp EQUAL', 54: '&kp KP_ENTER'})
f.update({56: '&kp Z', 57: '&uc LG(LS(X))', 59: '&vt_info', 60: '&out OUT_BAT',
          62: '&kp KP_N1', 63: '&kp KP_N2', 64: '&kp KP_N3', 65: '&kp KP_DOT', 66: '&uc LG(DOT)'})
MAC['FN'].update({66: '&uc LC(LG(SPACE))'})
f.update({68: '&long_press_fn_win 0 0', 70: '&kp KP_N0', 73: '&kp HOME', 74: '&kp PG_UP', 75: '&kp PG_DN',
          76: '&kp END'})
MAC['FN'].update({68: '&trans', 71: '&kp RCTRL'})

# Nav (V1 Max layout; mouse keys on 0 - = P [ ] and 5 E R T)
n = L['NAV']
n.update({0: '&to LYR_BASE', 19: '&uc MOUSE_WHEEL_DOWN', 24: '&uc MOUSE_BUTTON_1', 25: '&uc MOUSE_UP',
          26: '&uc MOUSE_BUTTON_2'})
n.update({29: '&uc LA(F4)', 30: '&uc LC(W)', 31: '&uc MOUSE_WHEEL_LEFT', 32: '&uc MOUSE_WHEEL_UP',
          33: '&uc MOUSE_WHEEL_RIGHT', 35: '&kp DEL', 36: '&kp UP', 37: '&kp BSPC', 38: '&uc MOUSE_LEFT',
          39: '&uc MOUSE_DOWN', 40: '&uc MOUSE_RIGHT'})
n.update({43: '&kp LCTRL', 44: '&kp LGUI', 45: '&kp LALT', 46: '&kp LSHFT', 47: '&kp SPACE', 48: '&kp HOME',
          49: '&kp LEFT', 50: '&kp DOWN', 51: '&kp RIGHT', 52: '&kp END'})
n.update({56: '&uc LC(Z)', 57: '&uc LC(X)', 58: '&uc LC(C)', 59: '&uc LC(V)', 60: '&uc LC(Y)', 61: '&kp PG_UP',
          62: '&kp PG_DN', 63: '&uc LC(LS(TAB))', 64: '&uc LC(TAB)'})
n.update({67: '&uc MOUSE_SPEED_1', 68: '&uc MOUSE_SPEED_2', 69: '&uc MOUSE_SPEED_3'})
MAC['NAV'].update({29: '&uc LG(Q)', 30: '&uc LG(W)', 56: '&uc LG(Z)', 57: '&uc LG(X)', 58: '&td_nav_c 0',
                   59: '&td_nav_v 0', 60: '&uc LG(LS(Z))'})

# Symbols: use the V1 Max brackets and punctuation. Esc exits the B1's toggled layer.
s = L['SYM']
s[0] = '&to LYR_BASE'
for i, k in enumerate(['GRAVE', 'EXCL', 'AT', 'HASH', 'DLLR', 'PRCNT', 'CARET', 'AMPS', 'ASTERISK', 'MINUS', 'EQUAL',
                       'LBRC', 'RBRC', 'PIPE']):
    s[28 + i] = f'&kp {k}'
s.update({42: '&kp TILDE', 47: '&none', 48: '&none', 65: '&kp BSLH', 70: '&caps_word'})
# Each queued key masks physical Shift during its own press and release.
# A mask on the enclosing macro would end before its queue finishes.
symbol_key = {key: morph(f"sym_key_{key.lower()}", f"&kp {key}", f"&kp {key}")
              for key in ('LT', 'GT', 'LBKT', 'RBKT', 'LBRC', 'RBRC', 'LPAR', 'RPAR', 'FSLH', 'LEFT')}
for left_pos, right_pos, name, opening, closing, left_mod, right_mod in (
    (43, 52, 'angle_brackets', 'LT', 'GT', 'LCTRL', 'RCTRL'),
    (44, 51, 'brackets', 'LBKT', 'RBKT', 'LGUI', 'RGUI'),
    (45, 50, 'braces', 'LBRC', 'RBRC', 'LALT', 'RALT'),
    (46, 49, 'parens', 'LPAR', 'RPAR', 'LSHFT', 'RSHFT'),
):
    pair = macro(f"mcro_{name}", [symbol_key[opening], symbol_key[closing], symbol_key['LEFT']])
    open_tap = symbol_dance(f"td_sym_open_{name}", f"&kp {opening}", pair)
    tap = morph(f"sym_open_{name}", open_tap, f"&kp {closing}")
    # Both hands type the same pair; only the hold modifier and its timing differ.
    for side, position, modifier, prefix in (('LEFT', left_pos, left_mod, 'sym_hold'),
                                             ('RIGHT', right_pos, right_mod, 'sym_rhold')):
        hold = f"{prefix}_{name}"
        behaviors.append(f"""    {hold}: {hold} {{
        compatible = "zmk,behavior-hold-tap";
        label = "{hold.upper()}";
        #binding-cells = <2>;
        B1_{side}_HOMEROW_SETTINGS
        bindings = <&kp>, <{tap}>;
    }};""")
        s[position] = f"&{hold} {modifier} 0"
s[63] = morph("sym_comma", "&kp LT", "&kp GT")
tag = macro("mcro_tag_open", [symbol_key['LT'], symbol_key['FSLH']])
tag_pair = macro("mcro_angle_brackets_slash", [symbol_key[key] for key in ('LT', 'FSLH', 'GT', 'LEFT')])
tag_tap = symbol_dance("td_sym_tag", tag, tag_pair)
s[64] = morph("sym_period", tag_tap, "&kp GT")

# Other (V1 Max characters). Windows: Alt codes (Num Lock on). macOS: Option characters; box drawing is Windows-only.
o = L['OTHER']
for i in range(12):
    o[1 + i] = f'&kp F{13 + i}'
ROW1 = ['0150', '0151', '0133', '0149', '0182', '0167', '176', '177', '178', '219', '220', '223']
for i, d in enumerate(ROW1):
    o[15 + i] = altcode(d)
# Q W E are Unicode (below); R and T rows end with half blocks. G is unused, as on the V1 Max.
for position, d in {32: '0174', 34: '221', 43: '27', 44: '25', 45: '24', 46: '26', 48: '222',
                    57: '0176', 58: '0169', 59: '0177', 60: '0247', 61: '0215'}.items():
    o[position] = altcode(d)
o.update({35: box('tl', '218', '201'), 36: box('tt', '194', '203'), 37: box('tr', '191', '187'),
          38: box('h', '196', '205'), 39: '&kp LS(F21)', 40: '&kp LS(F22)'})
o.update({49: box('lt', '195', '204'), 50: box('x', '197', '206'), 51: box('rt', '180', '185'),
          52: box('v', '179', '186'), 53: '&kp LS(F23)', 54: '&kp LS(F24)'})
o.update({62: box('bl', '192', '200'), 63: box('bt', '193', '202'), 64: box('br', '217', '188')})
OPT = {15: 'LA(MINUS)', 16: 'LA(LS(MINUS))', 17: 'LA(SEMI)', 18: 'LA(N8)', 19: 'LA(N7)', 20: 'LA(N6)',
       32: 'LA(R)', 57: 'LA(LS(N8))', 58: 'LA(G)', 59: 'LA(LS(EQUAL))', 60: 'LA(FSLH)'}
for p in list(range(15, 27)) + [32, 34, 35, 36, 37, 38] + [43, 44, 45, 46, 48, 49, 50, 51, 52] + list(range(57, 65)):
    MAC['OTHER'][p] = f'&uc {OPT[p]}' if p in OPT else '&none'
# Frequently used characters. Alt codes on Windows, U.S. layout Option shortcuts on macOS; no input software needed.
for position, digits, option in ((29, '0147', 'LA(LBKT)'), (30, '0148', 'LA(LS(LBKT))'), (31, '0128', 'LA(LS(N2))'),
                                 (33, '0153', 'LA(N2)'), (42, '0146', 'LA(LS(RBKT))'), (47, '0163', 'LA(N3)')):
    o[position] = altcode(digits)
    MAC['OTHER'][position] = f'&uc {option}'
# N: macOS has no Option shortcut for the multiplication sign.
MAC['OTHER'][61] = '&none'

# NoMods: plain typing. Fn still works (the C patch skips NoMods while Fn is held).
m = L['NOMODS']
m.update({0: '&kp ESC', 28: '&kp TAB', 41: '&kp BSLH', 42: '&kp CLCK', 43: '&kp A', 44: '&kp S', 45: '&kp D',
          46: '&kp F', 47: '&kp G', 48: '&kp H', 49: '&kp J', 50: '&kp K', 51: '&kp L', 52: '&kp SEMI', 56: '&kp Z',
          53: '&kp SQT', 65: '&kp FSLH', 70: '&kp SPACE'})

# --- emit ----------------------------------------------------------------------
NAMES = {'BASE': 'Base', 'FN': 'Fn', 'NAV': 'Nav', 'SYM': 'Sym', 'OTHER': 'Other', 'NOMODS': 'NoMods',
         'SPARE': 'Spare'}


def rows(layer):
    out, p = [], 0
    for n_ in ROWS:
        out.append('                ' + '  '.join(layer.get(i, '&trans') for i in range(p, p + n_)))
        p += n_
    return '\n'.join(out)


layers = '\n'.join(f"""        layer_{k.lower()} {{
            label = "{NAMES[k]}";
            bindings = <
{rows(v)}
            >;
        }};""" for k, v in L.items())
ovr = [(k, p, v) for k in L for p, v in sorted(MAC[k].items())]
positions = '\n'.join(f'            LYR_{k} {p}' for k, p, _ in ovr)
bindings = '\n'.join(f'            {v}' for _, _, v in ovr)

tmpl = open(__file__.replace('gen-keymap.py', 'keymap-template.dtsi'), encoding='utf-8').read()
out = (tmpl.replace('@VER@', VER).replace('@BUILT@', BUILT).replace('@BEHAVIORS@', '\n'.join(behaviors)).replace('@LAYERS@', layers)
       .replace('@POSITIONS@', positions).replace('@BINDINGS@', bindings))
open(OUT, 'w', encoding='utf-8', newline='\n').write(out)
print(f"{OUT}: {len(L)} layers, {len(ovr)} macOS overrides, {len(behaviors)} generated behaviors")
